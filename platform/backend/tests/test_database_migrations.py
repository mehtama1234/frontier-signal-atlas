import json

import pytest
from alembic import command
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import sessionmaker

from app.db.migrations import MIGRATED_TABLES, NEW_TABLES, _config, stamp_existing_baseline, upgrade_database
from app.db.models import AgentJobCoordinatorRecord, AgentRunEventRecord, AgentRunJobRecord, AgentSchedulerStateRecord, AgentTenantJobCoordinatorRecord, Base, DepartmentRun, verified_agent_run_events
from app.services.agent_jobs import ensure_agent_job_coordinator_slots


def _engine(path):
    return create_engine("sqlite:///" + str(path), connect_args={"check_same_thread": False})


def test_fresh_database_upgrade_is_complete_and_idempotent(tmp_path):
    engine = _engine(tmp_path / "fresh.db")
    try:
        upgrade_database(engine)
        upgrade_database(engine)
        tables = set(inspect(engine).get_table_names())
        assert "alembic_version" in tables
        assert NEW_TABLES <= tables
        assert set(Base.metadata.tables) <= tables
        job_columns = {column["name"] for column in inspect(engine).get_columns("agent_run_jobs")}
        assert {"active_started_at", "active_wall_time_seconds"} <= job_columns
        scheduler_columns = {column["name"] for column in inspect(engine).get_columns("agent_scheduler_state")}
        assert "tenant_concurrency_limit" in scheduler_columns
        with engine.connect() as connection:
            assert connection.scalar(text("SELECT lock_id FROM agent_job_coordinator")) == 1
        with pytest.raises(RuntimeError, match="append-only|audit boundary|audit record|audit records|operational history"):
            command.downgrade(_config(engine), "base")
        assert NEW_TABLES <= set(inspect(engine).get_table_names())
    finally:
        engine.dispose()


def test_existing_baseline_is_verified_stamped_and_upgraded_without_losing_rows(tmp_path):
    engine = _engine(tmp_path / "existing.db")
    baseline_tables = [table for name, table in Base.metadata.tables.items() if name not in MIGRATED_TABLES]
    try:
        Base.metadata.create_all(engine, tables=baseline_tables)
        with engine.begin() as connection:
            connection.execute(text("INSERT INTO repo_sources (id, title, repo_url, theme_count, lab_count, mml_count) VALUES ('kept', 'Kept row', 'https://example.invalid', 0, 0, 0)"))
        stamp_existing_baseline(engine)
        assert inspect(engine).has_table("provider_call_attempts")
        assert inspect(engine).has_table("agent_run_jobs")
        assert inspect(engine).has_table("agent_job_coordinator")
        with engine.connect() as connection:
            assert connection.scalar(text("SELECT title FROM repo_sources WHERE id = 'kept'")) == "Kept row"
    finally:
        engine.dispose()


def test_agent_run_event_ledger_is_append_only_and_rejects_tampered_history(tmp_path):
    engine = _engine(tmp_path / "agent-run-ledger.db")
    upgrade_database(engine)
    Session = sessionmaker(bind=engine)
    try:
        with Session.begin() as db:
            run = DepartmentRun(id="run-ledger", tenant_id="tenant-ledger", created_by="operator",
                                name="ledger", blueprint_id="demo", status="queued",
                                events=[{"event_type": "created"}])
            db.add(run)
        with Session.begin() as db:
            run = db.get(DepartmentRun, "run-ledger")
            run.events = [*run.events, {"event_type": "started"}]
        with Session() as db:
            rows = db.query(AgentRunEventRecord).filter_by(run_id="run-ledger").order_by(AgentRunEventRecord.sequence).all()
            assert [row.sequence for row in rows] == [0, 1]
            assert [row.event_json for row in rows] == [{"event_type": "created"}, {"event_type": "started"}]
            with pytest.raises(ValueError, match="append-only"):
                rows[0].event_json = {"event_type": "rewritten"}
                db.flush()
            db.rollback()
        with Session() as db:
            run = db.get(DepartmentRun, "run-ledger")
            run.tenant_id = "different-tenant"
            with pytest.raises(ValueError, match="tenant ownership is immutable"):
                db.flush()
            db.rollback()
        with engine.begin() as connection:
            with pytest.raises(DBAPIError, match="append-only"):
                connection.execute(text("UPDATE agent_run_events SET event_json = '{\"event_type\":\"forged\"}' WHERE run_id = 'run-ledger' AND sequence = 0"))
        with engine.begin() as connection:
            with pytest.raises(DBAPIError, match="append-only"):
                connection.execute(text("DELETE FROM agent_run_events WHERE run_id = 'run-ledger' AND sequence = 0"))
        with engine.begin() as connection:
            connection.execute(text("UPDATE department_runs SET events = '[{\"event_type\":\"forged\"},{\"event_type\":\"started\"}]' WHERE id = 'run-ledger'"))
        with Session.begin() as db:
            run = db.get(DepartmentRun, "run-ledger")
            run.events = [*run.events, {"event_type": "must_fail"}]
            with pytest.raises(ValueError, match="verification failed"):
                db.flush()
    finally:
        engine.dispose()


def test_agent_run_event_migration_backfills_legacy_timeline_in_order(tmp_path):
    engine = _engine(tmp_path / "legacy-agent-run-ledger.db")
    try:
        command.upgrade(_config(engine), "0035_platform_contract_actor")
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO department_runs (id, tenant_id, created_by, name, blueprint_id, status,
                    total_tokens_used, tokens_saved_by_routing, created_at, events)
                VALUES ('legacy-ledger-run', 'legacy-tenant', NULL, 'legacy', 'demo', 'completed', 0, 0,
                    '2026-01-01T00:00:00+00:00', '[{"event_type":"queued"},{"event_type":"completed"}]')
            """))
        command.upgrade(_config(engine), "head")
        with engine.connect() as connection:
            rows = connection.execute(text("SELECT tenant_id, sequence, event_json FROM agent_run_events WHERE run_id='legacy-ledger-run' ORDER BY sequence")).all()
            assert [(row.tenant_id, row.sequence) for row in rows] == [("legacy-tenant", 0), ("legacy-tenant", 1)]
            assert [json.loads(row.event_json) if isinstance(row.event_json, str) else row.event_json for row in rows] == [
                {"event_type": "queued"}, {"event_type": "completed"}
            ]
    finally:
        engine.dispose()


def test_stale_compatibility_timeline_is_repaired_from_verified_event_ledger(tmp_path):
    engine = _engine(tmp_path / "stale-agent-run-ledger.db")
    upgrade_database(engine)
    Session = sessionmaker(bind=engine)
    try:
        with Session.begin() as db:
            db.add(DepartmentRun(id="stale-ledger-run", tenant_id="tenant-ledger", created_by="operator",
                                 name="ledger", blueprint_id="demo", status="queued",
                                 events=[{"event_type": "created"}]))
        with Session.begin() as db:
            run = db.get(DepartmentRun, "stale-ledger-run")
            run.events = [*run.events, {"event_type": "recorded"}]
        with engine.begin() as connection:
            connection.execute(text("UPDATE department_runs SET events='[{\"event_type\":\"created\"}]' WHERE id='stale-ledger-run'"))
        with Session.begin() as db:
            run = db.get(DepartmentRun, "stale-ledger-run")
            assert verified_agent_run_events(db, run) == [
                {"event_type": "created"}, {"event_type": "recorded"}
            ]
            run.events = [*run.events, {"event_type": "new_append"}]
        with Session() as db:
            run = db.get(DepartmentRun, "stale-ledger-run")
            expected = [
                {"event_type": "created"}, {"event_type": "recorded"}, {"event_type": "new_append"}
            ]
            assert verified_agent_run_events(db, run) == expected
            rows = db.query(AgentRunEventRecord).filter_by(run_id=run.id).order_by(AgentRunEventRecord.sequence).all()
            assert [row.event_json for row in rows] == expected
    finally:
        engine.dispose()


def test_publication_event_actor_migration_preserves_unknown_legacy_actor(tmp_path):
    engine = _engine(tmp_path / "publication-event-actor.db")
    try:
        command.upgrade(_config(engine), "0025_decision_review_ledger")
        columns = {column["name"] for column in inspect(engine).get_columns("publication_delivery_events")}
        assert "recorded_by" not in columns
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO publication_delivery_events
                    (id, tenant_id, proposal_type, proposal_id, report_key, event_sha256, event_json, created_at)
                VALUES ('legacy-publication-event', 'tenant-a', 'review_ledger', 'legacy-proposal',
                    'legacy-report', 'digest', '{}', '2026-01-01T00:00:00+00:00')
            """))
        command.upgrade(_config(engine), "head")
        columns = {column["name"] for column in inspect(engine).get_columns("publication_delivery_events")}
        assert "recorded_by" in columns
        with engine.connect() as connection:
            assert connection.scalar(text(
                "SELECT recorded_by FROM publication_delivery_events WHERE id = 'legacy-publication-event'"
            )) is None
        upgrade_database(engine)
    finally:
        engine.dispose()


def test_watchlist_proposal_actor_migration_preserves_unknown_legacy_creator(tmp_path):
    engine = _engine(tmp_path / "watchlist-proposal-actor.db")
    try:
        command.upgrade(_config(engine), "0026_publication_actor")
        columns = {column["name"] for column in inspect(engine).get_columns("watchlist_publication_outbox")}
        assert "created_by" not in columns
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO watchlist_publication_outbox
                    (id, tenant_id, request_key, snapshot_sha256, payload_sha256, record_sha256,
                     base_revision, observation_ids, payload_json, status, created_at)
                VALUES ('legacy-watchlist-proposal', 'tenant-a', 'legacy-key', 'snapshot', 'payload', 'record',
                    'base', '[]', '{}', 'queued_for_local_pr', '2026-01-01T00:00:00+00:00')
            """))
        command.upgrade(_config(engine), "head")
        columns = {column["name"] for column in inspect(engine).get_columns("watchlist_publication_outbox")}
        assert "created_by" in columns
        with engine.connect() as connection:
            assert connection.scalar(text(
                "SELECT created_by FROM watchlist_publication_outbox WHERE id = 'legacy-watchlist-proposal'"
            )) is None
        upgrade_database(engine)
    finally:
        engine.dispose()


def test_shared_atlas_actor_migration_preserves_legacy_rows_as_unknown(tmp_path):
    engine = _engine(tmp_path / "shared-atlas-actor.db")
    try:
        command.upgrade(_config(engine), "0027_watchlist_proposal_actor")
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO repo_sources (id, title, source_type, repo_url, theme_count, lab_count, mml_count)
                VALUES ('actor-fixture', 'Fixture', 'test', 'https://example.invalid', 1, 0, 1)
            """))
            connection.execute(text("""
                INSERT INTO themes (id, repo_id, slug, title, wave, fundamental_limit, academia_signal,
                    industrial_lab_signal, industry_signal, gap_diagnosis, mml_json, deep_survey_md)
                VALUES ('actor-theme', 'actor-fixture', 'actor-theme', 'Actor Theme', NULL, NULL,
                    NULL, NULL, NULL, NULL, '{}', NULL)
            """))
            connection.execute(text("""
                INSERT INTO meaning_reviews
                    (id, theme_id, decision, reviewer, rationale, disproof_verified, review_status,
                     claims_allowed, review_ledger_entry_json, created_at)
                VALUES ('legacy-review', 'actor-theme', 'accept', 'old-label', 'legacy', 1,
                    'accepted_after_meaning_review', 1, '{}', '2026-01-01T00:00:00+00:00')
            """))
            connection.execute(text("""
                INSERT INTO publication_outbox
                    (id, request_key, snapshot_sha256, payload_sha256, record_sha256, base_revision,
                     review_ids, payload_json, status, created_at)
                VALUES ('legacy-proposal', 'legacy-key', 'legacy-snapshot', 'payload', 'record',
                    'base', '["legacy-review"]', '{}', 'queued_for_local_pr', '2026-01-01T00:00:00+00:00')
            """))
        command.upgrade(_config(engine), "head")
        with engine.connect() as connection:
            assert connection.execute(text("SELECT created_by FROM meaning_reviews WHERE id='legacy-review'")).scalar_one() is None
            assert connection.execute(text("SELECT created_by FROM publication_outbox WHERE id='legacy-proposal'")).scalar_one() is None
        upgrade_database(engine)
    finally:
        engine.dispose()


def test_blind_session_ownership_migration_binds_parent_tenant_and_keeps_actor_unknown(tmp_path):
    engine = _engine(tmp_path / "blind-session-ownership.db")
    try:
        command.upgrade(_config(engine), "0032_outcome_evidence_actors")
        columns = {column["name"] for column in inspect(engine).get_columns("extraction_blind_sessions")}
        assert "tenant_id" not in columns
        assert "authenticated_reviewer_id" not in columns
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO extraction_decision_runs
                    (id, tenant_id, created_by, created_at, evidence, review)
                VALUES ('legacy-blind-run', 'tenant-a', NULL, '2026-01-01T00:00:00Z', '{}', NULL)
            """))
            connection.execute(text("""
                INSERT INTO extraction_blind_sessions
                    (id, run_id, reviewer, items, answers, cursor)
                VALUES ('legacy-blind-session', 'legacy-blind-run', 'historical-label', '[]', '[]', 0)
            """))
        command.upgrade(_config(engine), "head")
        columns = {column["name"] for column in inspect(engine).get_columns("extraction_blind_sessions")}
        assert {"tenant_id", "authenticated_reviewer_id"} <= columns
        with engine.connect() as connection:
            row = connection.execute(text("""
                SELECT tenant_id, authenticated_reviewer_id, reviewer
                FROM extraction_blind_sessions WHERE id = 'legacy-blind-session'
            """)).one()
            assert tuple(row) == ("tenant-a", None, "historical-label")
        upgrade_database(engine)
    finally:
        engine.dispose()


def test_agent_plan_review_actor_migration_keeps_historical_reviewer_unknown(tmp_path):
    engine = _engine(tmp_path / "agent-plan-review-actor.db")
    try:
        command.upgrade(_config(engine), "0033_blind_session_ownership")
        assert "reviewed_by_actor" not in {
            column["name"] for column in inspect(engine).get_columns("agent_plan_review_decisions")
        }
        legacy_payload = {"reviewer_id": "historical-reviewer-label", "decision": "accept_for_local_simulation"}
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO department_runs
                    (id, tenant_id, created_by, name, blueprint_id, status, total_tokens_used,
                     tokens_saved_by_routing, created_at, events)
                VALUES ('legacy-agent-plan-run', 'tenant-a', NULL, 'legacy', 'roofline-plan-review',
                    'completed', 0, 0, '2026-01-01T00:00:00+00:00', '[]')
            """))
            connection.execute(text("""
                INSERT INTO agent_plan_review_decisions (id, run_id, tenant_id, created_at, payload)
                VALUES ('legacy-agent-plan-decision', 'legacy-agent-plan-run', 'tenant-a',
                    '2026-01-02T00:00:00+00:00', :payload)
            """), {"payload": json.dumps(legacy_payload)})
        command.upgrade(_config(engine), "head")
        with engine.connect() as connection:
            row = connection.execute(text("""
                SELECT reviewed_by_actor, payload FROM agent_plan_review_decisions
                WHERE id = 'legacy-agent-plan-decision'
            """)).one()
            assert row.reviewed_by_actor is None
            assert json.loads(row.payload) == legacy_payload
        upgrade_database(engine)
    finally:
        engine.dispose()


def test_platform_contract_actor_migration_preserves_legacy_unknown_identity(tmp_path):
    engine = _engine(tmp_path / "platform-contract-actor.db")
    try:
        command.upgrade(_config(engine), "0034_agent_plan_review_actor")
        assert "authenticated_actor_id" not in {
            column["name"] for column in inspect(engine).get_columns("platform_contract_records")
        }
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO department_runs
                    (id, tenant_id, created_by, name, blueprint_id, status, total_tokens_used,
                     tokens_saved_by_routing, created_at, events)
                VALUES ('legacy-contract-run', 'tenant-a', NULL, 'legacy', 'fixture',
                    'completed', 0, 0, '2026-01-01T00:00:00+00:00', '[]')
            """))
            connection.execute(text("""
                INSERT INTO platform_contract_records
                    (id, run_id, tenant_id, contract_type, sha256, contract_json, created_at)
                VALUES ('legacy-contract', 'legacy-contract-run', 'tenant-a',
                    'AgentLocalKpiReplanFabricPlanReview', 'digest',
                    '{"reviewer_id":"historical-label"}', '2026-01-02T00:00:00+00:00')
            """))
            connection.execute(text("""
                INSERT INTO platform_contract_records
                    (id, run_id, tenant_id, contract_type, sha256, contract_json, created_at)
                VALUES ('legacy-replan-decision', 'legacy-contract-run', 'tenant-a',
                    'AgentLocalKpiOutcomeReplanDecision', 'digest',
                    '{"reviewer_id":"historical-replan-label"}', '2026-01-03T00:00:00+00:00')
            """))
        command.upgrade(_config(engine), "head")
        with engine.connect() as connection:
            assert connection.scalar(text(
                "SELECT authenticated_actor_id FROM platform_contract_records WHERE id='legacy-contract'"
            )) is None
            assert connection.scalar(text(
                "SELECT authenticated_actor_id FROM platform_contract_records WHERE id='legacy-replan-decision'"
            )) is None
        upgrade_database(engine)
    finally:
        engine.dispose()


def test_local_kpi_outcome_actor_migration_keeps_existing_actor_unknown(tmp_path):
    engine = _engine(tmp_path / "local-kpi-outcome-actor.db")
    try:
        command.upgrade(_config(engine), "0030_tenant_capacity_policy")
        columns = {column["name"] for column in inspect(engine).get_columns("local_kpi_outcomes")}
        assert "evaluated_by" not in columns
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO local_kpi_outcomes
                    (id, tenant_id, rule_id, benchmark_id, request_key, created_at, outcome_sha256, payload)
                VALUES ('legacy-kpi-outcome', 'tenant-a', 'rule-a', 'benchmark-a', 'request-a',
                    '2026-01-01T00:00:00+00:00', 'digest', '{"evaluator":"old-display-label"}')
            """))
        command.upgrade(_config(engine), "head")
        with engine.connect() as connection:
            assert connection.scalar(text(
                "SELECT evaluated_by FROM local_kpi_outcomes WHERE id='legacy-kpi-outcome'"
            )) is None
        upgrade_database(engine)
    finally:
        engine.dispose()


def test_outcome_evidence_actor_migration_keeps_existing_actors_unknown(tmp_path):
    engine = _engine(tmp_path / "outcome-evidence-actors.db")
    try:
        command.upgrade(_config(engine), "0031_local_kpi_outcome_actor")
        pin_columns = {column["name"] for column in inspect(engine).get_columns("extraction_outcome_evidence_pins")}
        review_columns = {column["name"] for column in inspect(engine).get_columns("extraction_outcome_evidence_reviews")}
        assert "submitted_by_actor" not in pin_columns
        assert "reviewed_by_actor" not in review_columns
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO extraction_outcome_evidence_pins
                    (id, run_id, opening_sample_id, tenant_id, created_at, payload)
                VALUES ('legacy-pin', 'legacy-run', 'opening', 'tenant-a',
                    '2026-01-01T00:00:00+00:00', '{"submitted_by":"old-submit-label"}')
            """))
            connection.execute(text("""
                INSERT INTO extraction_outcome_evidence_reviews
                    (id, evidence_pin_id, run_id, opening_sample_id, tenant_id, created_at, payload)
                VALUES ('legacy-pin-review', 'legacy-pin', 'legacy-run', 'opening', 'tenant-a',
                    '2026-01-02T00:00:00+00:00', '{"reviewer_id":"old-review-label"}')
            """))
        command.upgrade(_config(engine), "head")
        with engine.connect() as connection:
            assert connection.scalar(text(
                "SELECT submitted_by_actor FROM extraction_outcome_evidence_pins WHERE id='legacy-pin'"
            )) is None
            assert connection.scalar(text(
                "SELECT reviewed_by_actor FROM extraction_outcome_evidence_reviews WHERE id='legacy-pin-review'"
            )) is None
        upgrade_database(engine)
    finally:
        engine.dispose()


def test_configured_agent_job_slots_are_provisioned_idempotently(tmp_path, monkeypatch):
    from app.config import settings

    engine = _engine(tmp_path / "coordinator-slots.db")
    try:
        upgrade_database(engine)
        monkeypatch.setattr(settings, "agentos_global_concurrency_limit", 3)
        ensure_agent_job_coordinator_slots(engine)
        ensure_agent_job_coordinator_slots(engine)
        with engine.connect() as connection:
            slot_ids = connection.scalars(
                text("SELECT lock_id FROM agent_job_coordinator ORDER BY lock_id")
            ).all()
        assert slot_ids == [1, 2, 3]
        Session = sessionmaker(engine)
        with Session() as db:
            db.add(DepartmentRun(
                id="tenant-cap-migration-fixture", tenant_id="tenant-cap-fixture",
                name="fixture", blueprint_id="2027-watchlist-audit", status="halted", events=[],
            ))
            db.flush()
            db.add(AgentRunJobRecord(
                run_id="tenant-cap-migration-fixture", tenant_id="tenant-cap-fixture",
                status="completed", execution_context_json={}, context_sha256="fixture",
                attempts=1, lease_expires_at=None, updated_at=1.0,
            ))
            db.commit()
        monkeypatch.setattr(settings, "agentos_tenant_concurrency_limit", 2)
        ensure_agent_job_coordinator_slots(engine)
        with engine.connect() as connection:
            tenant_slots = connection.scalars(text(
                "SELECT lock_id FROM agent_tenant_job_coordinator WHERE tenant_id='tenant-cap-fixture' ORDER BY lock_id"
            )).all()
        assert tenant_slots == [1, 2]
        monkeypatch.setattr(settings, "agentos_tenant_concurrency_limit", 1)
        ensure_agent_job_coordinator_slots(engine)
        with Session() as db:
            assert db.get(AgentSchedulerStateRecord, 1).tenant_concurrency_limit == 1
        with engine.connect() as connection:
            tenant_slots = connection.scalars(text(
                "SELECT lock_id FROM agent_tenant_job_coordinator WHERE tenant_id='tenant-cap-fixture' ORDER BY lock_id"
            )).all()
        assert tenant_slots == [1]
        # A lower limit reconciles excess rows away, including after a prior
        # deployment had already provisioned a larger capacity.
        monkeypatch.setattr(settings, "agentos_global_concurrency_limit", 1)
        ensure_agent_job_coordinator_slots(engine)
        ensure_agent_job_coordinator_slots(engine)
        with engine.connect() as connection:
            slot_ids = connection.scalars(
                text("SELECT lock_id FROM agent_job_coordinator ORDER BY lock_id")
            ).all()
        assert slot_ids == [1]
        assert AgentJobCoordinatorRecord.__tablename__ == "agent_job_coordinator"
        assert AgentTenantJobCoordinatorRecord.__tablename__ == "agent_tenant_job_coordinator"
        assert "agent_tenant_job_coordinator" in inspect(engine).get_table_names()
    finally:
        engine.dispose()


def test_existing_baseline_refuses_a_column_mismatch(tmp_path):
    engine = _engine(tmp_path / "mismatch.db")
    try:
        Base.metadata.create_all(engine, tables=[Base.metadata.tables["repo_sources"]])
        try:
            stamp_existing_baseline(engine)
        except RuntimeError as exc:
            assert "table set does not match baseline" in str(exc)
        else:
            raise AssertionError("partial legacy database was unexpectedly stamped")
    finally:
        engine.dispose()


def test_agentos_tenant_migration_backfills_owned_records_to_legacy(tmp_path):
    engine = _engine(tmp_path / "agentos-tenant-backfill.db")
    try:
        command.upgrade(_config(engine), "0010_atlas_tenant_isolation")
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO department_runs (id, name, blueprint_id, status, total_tokens_used,
                    tokens_saved_by_routing, created_at, events)
                VALUES ('legacy-agent-run', 'fixture', 'fixture', 'running', 0, 0,
                    '2026-01-01 00:00:00', '[]')
            """))
            connection.execute(text("""
                INSERT INTO agent_run_jobs (run_id, status, execution_context_json, context_sha256,
                    attempts, lease_expires_at, updated_at, last_error)
                VALUES ('legacy-agent-run', 'queued', '{}', 'digest', 0, NULL, 1.0, NULL)
            """))
            connection.execute(text("""
                INSERT INTO work_nodes (id, run_id, step_order, role, reasoning_mode, depends_on_json,
                    gate_type, gate_spec, status, retries, max_retries, output_json, gate_log)
                VALUES ('legacy-agent-run:node', 'legacy-agent-run', 0, 'fixture', 'no_think', '[]',
                    'ast_check', 'fixture', 'pending', 0, 1, '{}', '')
            """))
            connection.execute(text("""
                INSERT INTO platform_contract_records (id, run_id, contract_type, sha256, contract_json, created_at)
                VALUES ('legacy-contract', 'legacy-agent-run', 'Fixture', 'digest', '{}', '2026-01-01 00:00:00')
            """))
            connection.execute(text("""
                INSERT INTO provider_call_attempts (id, run_id, budget_contract_sha256, attempt_index, created_at)
                VALUES ('legacy-attempt', 'legacy-agent-run', 'digest', 1, '2026-01-01 00:00:00')
            """))
            connection.execute(text("""
                INSERT INTO provider_call_results (attempt_id, run_id, status, duration_seconds, duration_source, created_at)
                VALUES ('legacy-attempt', 'legacy-agent-run', 'returned', 0.1, 'fixture', '2026-01-01 00:00:00')
            """))
            connection.execute(text("""
                INSERT INTO agent_run_cancellation_requests (run_id, requested_at)
                VALUES ('legacy-agent-run', '2026-01-01T00:00:00+00:00')
            """))
        command.upgrade(_config(engine), "head")
        with engine.connect() as connection:
            for table in (
                "department_runs", "agent_run_jobs", "work_nodes", "platform_contract_records",
                "provider_call_attempts", "provider_call_results", "agent_run_cancellation_requests",
            ):
                assert connection.scalar(text(f"SELECT tenant_id FROM {table} LIMIT 1")) == "legacy"
            assert connection.scalar(text("SELECT last_tenant_id FROM agent_scheduler_state WHERE id = 1")) is None
            assert connection.scalar(text("SELECT created_by FROM department_runs WHERE id = 'legacy-agent-run'")) is None
            assert connection.scalar(text("SELECT requested_by FROM agent_run_cancellation_requests WHERE run_id = 'legacy-agent-run'")) is None
    finally:
        engine.dispose()


def test_decision_run_tenant_migration_backfills_legacy_history(tmp_path):
    engine = _engine(tmp_path / "decision-tenant-backfill.db")
    try:
        command.upgrade(_config(engine), "0014_outcome_resolution_events")
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO extraction_decision_runs (id, created_at, evidence, review)
                VALUES ('legacy-decision', '2026-01-01T00:00:00+00:00', '{}', NULL)
            """))
        command.upgrade(_config(engine), "head")
        with engine.connect() as connection:
            assert connection.scalar(text(
                "SELECT tenant_id FROM extraction_decision_runs WHERE id = 'legacy-decision'"
            )) == "legacy"
            assert connection.scalar(text(
                "SELECT created_by FROM extraction_decision_runs WHERE id = 'legacy-decision'"
            )) is None
        columns = {column["name"] for column in inspect(engine).get_columns("extraction_decision_runs")}
        assert {"tenant_id", "created_by"}.issubset(columns)
    finally:
        engine.dispose()


def test_outcome_actor_migration_backfills_tenant_and_keeps_unknown_actor_unknown(tmp_path):
    engine = _engine(tmp_path / "outcome-actor-ledger.db")
    try:
        command.upgrade(_config(engine), "0014_outcome_resolution_events")
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO extraction_decision_runs (id, created_at, evidence, review)
                VALUES ('legacy-outcome-run', '2026-01-01T00:00:00+00:00', '{}', NULL)
            """))
            connection.execute(text("""
                INSERT INTO extraction_outcome_observations (
                    run_id, sample_id, recorded_at, payload, reopen, resolves_sample_id
                ) VALUES ('legacy-outcome-run', 'legacy-sample', '2026-01-01T00:00:00+00:00',
                    '{"note":"preserved"}', 0, NULL)
            """))
        command.upgrade(_config(engine), "head")
        with engine.connect() as connection:
            row = connection.execute(text("""
                SELECT tenant_id, recorded_by, payload
                FROM extraction_outcome_observations
                WHERE run_id = 'legacy-outcome-run' AND sample_id = 'legacy-sample'
            """)).one()
        assert row.tenant_id == "legacy"
        assert row.recorded_by is None
        assert json.loads(row.payload)["note"] == "preserved"
        columns = {column["name"] for column in inspect(engine).get_columns("extraction_outcome_observations")}
        assert {"tenant_id", "recorded_by"}.issubset(columns)
    finally:
        engine.dispose()


def test_decision_review_ledger_migration_preserves_signoff_but_keeps_actor_unknown(tmp_path):
    engine = _engine(tmp_path / "decision-review-ledger.db")
    legacy_review = {
        "action": "hold", "reviewer": "legacy-label",
        "at": "2026-01-02T00:00:00+00:00", "rationale": "Preserve this sign-off.",
    }
    try:
        command.upgrade(_config(engine), "0024_outcome_actor_ledger")
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO extraction_decision_runs (
                    id, tenant_id, created_by, created_at, evidence, review
                ) VALUES ('signed-history', 'tenant-archive', NULL,
                    '2026-01-01T00:00:00+00:00', '{}', :review)
            """), {"review": json.dumps(legacy_review)})
        command.upgrade(_config(engine), "head")
        with engine.connect() as connection:
            row = connection.execute(text("""
                SELECT tenant_id, reviewed_by, review_sha256, payload
                FROM extraction_decision_review_records WHERE run_id = 'signed-history'
            """)).one()
        assert row.tenant_id == "tenant-archive"
        assert row.reviewed_by is None
        assert json.loads(row.payload) == legacy_review
        canonical = json.dumps(legacy_review, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        assert row.review_sha256 == __import__("hashlib").sha256(canonical.encode()).hexdigest()
    finally:
        engine.dispose()


def test_decision_review_migration_stops_on_malformed_legacy_signoff(tmp_path):
    engine = _engine(tmp_path / "malformed-decision-review.db")
    try:
        command.upgrade(_config(engine), "0024_outcome_actor_ledger")
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO extraction_decision_runs (
                    id, tenant_id, created_by, created_at, evidence, review
                ) VALUES ('malformed-signoff', 'tenant-a', NULL,
                    '2026-01-01T00:00:00+00:00', '{}', '[]')
            """))
        with pytest.raises(RuntimeError, match="non-object legacy review"):
            command.upgrade(_config(engine), "head")
    finally:
        engine.dispose()


def test_watchlist_status_migration_keeps_legacy_scope_unknown(tmp_path):
    engine = _engine(tmp_path / "watchlist-status-tenant.db")
    try:
        command.upgrade(_config(engine), "0022_agent_run_actor_attribution")
        with engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO watchlist_signals (
                    id, theme_slug, kpi, baseline_dec_2026, bull_confirmation_2027,
                    bear_disproof_2027, cadence, status
                ) VALUES ('legacy-status-signal', 'fixture', 'fixture', 'unknown',
                    'confirm', 'disprove', 'test', 'watch')
            """))
            connection.execute(text("""
                INSERT INTO watchlist_status_reviews (
                    id, signal_id, previous_status, new_status, reviewer, created_at
                ) VALUES ('legacy-status-review', 'legacy-status-signal', 'watch',
                    'on_track', 'unknown-reviewer', '2026-01-01T00:00:00+00:00')
            """))
        command.upgrade(_config(engine), "head")
        with engine.connect() as connection:
            assert connection.scalar(text(
                "SELECT tenant_id FROM watchlist_status_reviews WHERE id = 'legacy-status-review'"
            )) is None
        assert "tenant_id" in {
            column["name"] for column in inspect(engine).get_columns("watchlist_status_reviews")
        }
    finally:
        engine.dispose()
