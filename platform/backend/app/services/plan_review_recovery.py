"""Narrow automatic recovery for expired deterministic plan-review runs."""

import asyncio
import logging
import os
import time

from sqlalchemy import or_, select

from ..db.models import DepartmentRun
from ..db.session import Session
from .agent_dag import advance

logger = logging.getLogger(__name__)


def scan_expired_plan_reviews_once(*, session_factory=Session, advance_fn=advance) -> int:
    """Resume eligible plan reviews; the worker lease arbitrates concurrent scanners."""
    now = time.time()
    with session_factory() as db:
        run_ids = list(db.scalars(select(DepartmentRun.id).where(
            DepartmentRun.blueprint_id == "roofline-plan-review",
            DepartmentRun.status == "running",
            DepartmentRun.recovery_input_json.is_not(None),
            DepartmentRun.recovery_input_sha256.is_not(None),
            or_(
                DepartmentRun.worker_lease_expires_at_epoch.is_(None),
                DepartmentRun.worker_lease_expires_at_epoch <= now,
            ),
        ).order_by(DepartmentRun.created_at.asc()).limit(25)))
    resumed = 0
    for run_id in run_ids:
        # advance() verifies the durable input hash and atomically takes the lease.
        advance_fn(run_id, recovery_origin="startup_scanner")
        resumed += 1
    return resumed


async def recovery_loop(*, interval_seconds: float | None = None, session_factory=Session) -> None:
    """Periodically resume only expired local plan reviews after process startup."""
    if interval_seconds is None:
        try:
            interval_seconds = float(os.getenv("AGENTOS_PLAN_REVIEW_RECOVERY_INTERVAL_SECONDS", "5"))
        except ValueError:
            interval_seconds = 5
    interval_seconds = min(300.0, max(1.0, interval_seconds))
    while True:
        await asyncio.sleep(interval_seconds)
        try:
            await asyncio.to_thread(scan_expired_plan_reviews_once, session_factory=session_factory)
        except Exception:
            logger.exception("Automatic plan-review recovery scan failed; it will retry after the next interval")
