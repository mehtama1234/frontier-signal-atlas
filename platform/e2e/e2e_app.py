"""Isolated E2E FastAPI app with shared deterministic local KPI adapters."""

import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND / "tests"))

from app import main  # noqa: E402
from app.routers import local_kpis  # noqa: E402
from app.services import local_benchmark  # noqa: E402
from local_kpi_replan_fixture import deterministic_local_benchmark  # noqa: E402

# AgentOS plan runs use stable local timings; the reviewed Fabric replan lane uses
# an even smaller deterministic sample so its same-rule KPI result can resolve.
local_benchmark.benchmark_plan_evaluation = deterministic_local_benchmark(20.0)
local_kpis.benchmark_plan_evaluation = deterministic_local_benchmark(
    1e-3, fallback=deterministic_local_benchmark(1e-6)
)

app = main.app
