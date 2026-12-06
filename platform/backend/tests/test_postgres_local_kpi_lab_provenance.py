"""PostgreSQL trigger coverage for immutable KPI/lab provenance links."""
from __future__ import annotations

import os
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app import main
from app.db.migrations import upgrade_database
from app.db.models import (
    DepartmentRun,
    LabAuditReviewDecisionRecord,
    LabAuditReviewPacketRecord,
    PlatformContractRecord,
)
from app.routers.local_kpis import (
    LocalKpiLabProvenanceLinkRecord,
    LocalKpiOutcomeRecord,
    LocalKpiOutcomeReviewRecord,
    LocalKpiRuleRecord,
)

pytestmark = pytest.mark.skipif(
    not os.environ.get("TEST_POSTGRES_URL"),
    reason="TEST_POSTGRES_URL must point to a disposable PostgreSQL database",
)


def test_postgres_local_kpi_lab_provenance_trigger_rejects_mutation():
    if main.engine.url.get_backend_name() != "postgresql":
        pytest.fail("TEST_POSTGRES_URL is set, but DATABASE_URL is not PostgreSQL")
    upgrade_database(main.engine)
    tenant = "provenance-test-" + uuid4().hex
    suffix = uuid4().hex
    run_id = "provenance-run-" + suffix
    rule_id = "provenance-rule-" + suffix
    outcome_id = "provenance-outcome-" + suffix
    benchmark_id = "provenance-benchmark-" + suffix
    packet_id = "provenance-packet-" + suffix
    packet_review_id = "provenance-packet-review-" + suffix
    outcome_review_id = "provenance-outcome-review-" + suffix
    link_id = "provenance-link-" + suffix

    with main.Session.begin() as db:
        db.add(DepartmentRun(
            id=run_id, tenant_id=tenant, created_by="evaluator", name="trigger fixture",
            blueprint_id="fixture", status="completed",
        ))
        db.flush()
        db.add(PlatformContractRecord(
            id=benchmark_id, run_id=run_id, tenant_id=tenant, authenticated_actor_id="evaluator",
            contract_type="LocalBenchmarkRun", sha256="a" * 64, contract_json={},
        ))
        db.add(LocalKpiRuleRecord(
            id=rule_id, tenant_id=tenant, authored_by="author", created_at="2026-12-06T00:00:00Z",
            rule_sha256="b" * 64, payload={},
        ))
        db.flush()
        db.add(LocalKpiOutcomeRecord(
            id=outcome_id, tenant_id=tenant, rule_id=rule_id, benchmark_id=benchmark_id,
            evaluated_by="evaluator", request_key=suffix, created_at="2026-12-06T00:00:00Z",
            outcome_sha256="c" * 64, payload={"tenant_id": tenant, "evaluator": "evaluator"},
        ))
        db.flush()
        db.add(LocalKpiOutcomeReviewRecord(
            id=outcome_review_id, outcome_id=outcome_id, tenant_id=tenant, outcome_sha256="c" * 64,
            decision="accept_for_internal_followup", reviewer="outcome-reviewer", rationale="accepted",
            created_at="2026-12-06T00:00:00Z",
        ))
        db.add(LabAuditReviewPacketRecord(
            id=packet_id, tenant_id=tenant, uploaded_by="packet-author", created_at="2026-12-06T00:00:00Z",
            archive_sha256="d" * 64, payload_sha256="e" * 64, manifest_sha256="f" * 64,
            evidence_class="deterministic_local_lab_simulation", report_json={"valid": True},
            report_sha256="1" * 64, archive_json="{}", entry_count=0, truncated=False,
        ))
        # This test uses independent ORM models without relationships, so make the
        # packet row visible before inserting its review foreign key on PostgreSQL.
        db.flush()
        db.add(LabAuditReviewDecisionRecord(
            id=packet_review_id, packet_id=packet_id, tenant_id=tenant, reviewer="packet-reviewer",
            decision="accept_for_internal_review", rationale="accepted", packet_sha256="d" * 64,
            report_sha256="1" * 64, created_at="2026-12-06T00:00:00Z",
        ))
        db.flush()
        db.add(LocalKpiLabProvenanceLinkRecord(
            id=link_id, tenant_id=tenant, outcome_id=outcome_id, packet_id=packet_id,
            packet_sha256="d" * 64, report_sha256="1" * 64,
            packet_review_id=packet_review_id, packet_review_sha256="2" * 64,
            outcome_sha256="c" * 64, outcome_review_id=outcome_review_id,
            outcome_review_sha256="3" * 64, linked_by="link-operator",
            created_at="2026-12-06T00:00:00Z", link_sha256="4" * 64,
        ))

    with main.engine.begin() as connection:
        with pytest.raises(DBAPIError, match="append-only"):
            connection.execute(text(
                "UPDATE local_kpi_lab_provenance_links SET linked_by = 'tampered' WHERE id = :id"
            ), {"id": link_id})
    with main.engine.begin() as connection:
        with pytest.raises(DBAPIError, match="append-only"):
            connection.execute(text(
                "DELETE FROM local_kpi_lab_provenance_links WHERE id = :id"
            ), {"id": link_id})
