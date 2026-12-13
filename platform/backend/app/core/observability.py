"""Lightweight thread-safe in-process Prometheus/OpenMetrics telemetry for Signal-Desk."""
from __future__ import annotations

from collections import Counter
from threading import Lock

_LOCK = Lock()
_REQUEST_COUNTS: Counter[tuple[str, str, int]] = Counter()
_DURATION_SUM_MS: dict[tuple[str, str], float] = {}
_DURATION_COUNT: Counter[tuple[str, str]] = Counter()


def record_request(method: str, route: str, status: int, duration_ms: float) -> None:
    with _LOCK:
        _REQUEST_COUNTS[(method, route, status)] += 1
        key = (method, route)
        _DURATION_SUM_MS[key] = _DURATION_SUM_MS.get(key, 0.0) + max(0.0, duration_ms)
        _DURATION_COUNT[key] += 1


def _esc(val: str) -> str:
    return val.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def render_prometheus(
    *,
    db_up: bool,
    lab_queued: int = 0,
    lab_running: int = 0,
    agent_running: int = 0,
) -> str:
    lines: list[str] = [
        "# HELP signal_desk_db_up 1 if the primary database responds to SELECT 1, else 0.",
        "# TYPE signal_desk_db_up gauge",
        f"signal_desk_db_up {1 if db_up else 0}",
        "# HELP signal_desk_lab_jobs_queued Number of queued lab execution jobs.",
        "# TYPE signal_desk_lab_jobs_queued gauge",
        f"signal_desk_lab_jobs_queued {lab_queued}",
        "# HELP signal_desk_lab_jobs_running Number of currently running lab execution jobs.",
        "# TYPE signal_desk_lab_jobs_running gauge",
        f"signal_desk_lab_jobs_running {lab_running}",
        "# HELP signal_desk_agent_runs_running Number of currently running AgentOS runs.",
        "# TYPE signal_desk_agent_runs_running gauge",
        f"signal_desk_agent_runs_running {agent_running}",
        "# HELP signal_desk_http_requests_total Total HTTP API requests processed.",
        "# TYPE signal_desk_http_requests_total counter",
    ]
    with _LOCK:
        for (method, route, status), count in sorted(_REQUEST_COUNTS.items()):
            lines.append(
                f'signal_desk_http_requests_total{{method="{_esc(method)}",route="{_esc(route)}",status="{status}"}} {count}'
            )
        lines.extend([
            "# HELP signal_desk_http_request_duration_ms_sum Cumulative HTTP request duration in ms.",
            "# TYPE signal_desk_http_request_duration_ms_sum counter",
        ])
        for (method, route), total_ms in sorted(_DURATION_SUM_MS.items()):
            lines.append(
                f'signal_desk_http_request_duration_ms_sum{{method="{_esc(method)}",route="{_esc(route)}"}} {total_ms:.3f}'
            )
        lines.extend([
            "# HELP signal_desk_http_request_duration_ms_count Total timed HTTP requests.",
            "# TYPE signal_desk_http_request_duration_ms_count counter",
        ])
        for (method, route), cnt in sorted(_DURATION_COUNT.items()):
            lines.append(
                f'signal_desk_http_request_duration_ms_count{{method="{_esc(method)}",route="{_esc(route)}"}} {cnt}'
            )
    return "\n".join(lines) + "\n"
