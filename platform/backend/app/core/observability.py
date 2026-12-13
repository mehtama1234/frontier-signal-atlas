"""Lightweight thread-safe in-process Prometheus/OpenMetrics telemetry for Signal-Desk & Atlas."""
from __future__ import annotations

from collections import Counter
import re
from threading import Lock

MAX_TRACKED_PATHS = 256
OVERFLOW_PATH = "/:other"

_UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
_NUMERIC_ID_RE = re.compile(r"^\d+$")
_HEX_TOKEN_RE = re.compile(r"^[0-9a-fA-F]{16,}$")

_LOCK = Lock()
_TRACKED_PATHS: set[str] = set()
_REQUEST_COUNTS: Counter[tuple[str, str, int]] = Counter()
_DURATION_SUM_MS: dict[tuple[str, str], float] = {}
_DURATION_COUNT: Counter[tuple[str, str]] = Counter()


def normalize_path(path: str) -> str:
    """Normalize dynamic path segments (numeric IDs, UUIDs, 16+ hex tokens) to :id."""
    raw = (path or "").split("?", 1)[0].strip()
    if not raw or raw == "/":
        return "/"
    segments: list[str] = []
    for segment in raw.split("/"):
        if not segment:
            continue
        if (
            _NUMERIC_ID_RE.fullmatch(segment)
            or _UUID_RE.fullmatch(segment)
            or _HEX_TOKEN_RE.fullmatch(segment)
        ):
            segments.append(":id")
        else:
            segments.append(segment)
    return "/" + "/".join(segments) if segments else "/"


def _bound_path(normalized_path: str) -> str:
    """Map normalized paths into at most MAX_TRACKED_PATHS distinct groups plus /:other."""
    if normalized_path == OVERFLOW_PATH:
        return OVERFLOW_PATH
    if normalized_path in _TRACKED_PATHS:
        return normalized_path
    if len(_TRACKED_PATHS) >= MAX_TRACKED_PATHS:
        return OVERFLOW_PATH
    _TRACKED_PATHS.add(normalized_path)
    return normalized_path


def record_request(method: str, route: str, status: int, duration_ms: float) -> str:
    """Record a bounded-cardinality HTTP RED sample and return the tracked path label."""
    normalized_method = (method or "UNKNOWN").upper()
    normalized_route = normalize_path(route)
    duration = max(0.0, float(duration_ms))
    with _LOCK:
        tracked_route = _bound_path(normalized_route)
        _REQUEST_COUNTS[(normalized_method, tracked_route, int(status))] += 1
        key = (normalized_method, tracked_route)
        _DURATION_SUM_MS[key] = _DURATION_SUM_MS.get(key, 0.0) + duration
        _DURATION_COUNT[key] += 1
    return tracked_route


def tracked_path_count() -> int:
    """Return the number of distinct non-overflow tracked path groups."""
    with _LOCK:
        return len(_TRACKED_PATHS)


def reset_metrics() -> None:
    """Reset in-process HTTP RED metric state (intended for unit tests)."""
    with _LOCK:
        _TRACKED_PATHS.clear()
        _REQUEST_COUNTS.clear()
        _DURATION_SUM_MS.clear()
        _DURATION_COUNT.clear()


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
        sorted_counts = sorted(_REQUEST_COUNTS.items())
        sorted_duration_sum = sorted(_DURATION_SUM_MS.items())
        sorted_duration_count = sorted(_DURATION_COUNT.items())

    for (method, route, status), count in sorted_counts:
        lines.append(
            f'signal_desk_http_requests_total{{method="{_esc(method)}",route="{_esc(route)}",status="{status}"}} {count}'
        )
    lines.extend([
        "# HELP signal_desk_http_request_duration_ms_sum Cumulative HTTP request duration in ms.",
        "# TYPE signal_desk_http_request_duration_ms_sum counter",
    ])
    for (method, route), total_ms in sorted_duration_sum:
        lines.append(
            f'signal_desk_http_request_duration_ms_sum{{method="{_esc(method)}",route="{_esc(route)}"}} {total_ms:.3f}'
        )
    lines.extend([
        "# HELP signal_desk_http_request_duration_ms_count Total timed HTTP requests.",
        "# TYPE signal_desk_http_request_duration_ms_count counter",
    ])
    for (method, route), cnt in sorted_duration_count:
        lines.append(
            f'signal_desk_http_request_duration_ms_count{{method="{_esc(method)}",route="{_esc(route)}"}} {cnt}'
        )

    lines.extend([
        "# HELP atlas_http_requests_total Total Atlas HTTP API requests processed (bounded cardinality).",
        "# TYPE atlas_http_requests_total counter",
    ])
    for (method, route, status), count in sorted_counts:
        lines.append(
            f'atlas_http_requests_total{{method="{_esc(method)}",path="{_esc(route)}",status="{status}"}} {count}'
        )
    lines.extend([
        "# HELP atlas_http_request_duration_ms_sum Cumulative Atlas HTTP request duration in ms (bounded cardinality).",
        "# TYPE atlas_http_request_duration_ms_sum counter",
    ])
    for (method, route), total_ms in sorted_duration_sum:
        lines.append(
            f'atlas_http_request_duration_ms_sum{{method="{_esc(method)}",path="{_esc(route)}"}} {total_ms:.3f}'
        )
    lines.extend([
        "# HELP atlas_http_request_duration_ms_count Total timed Atlas HTTP requests (bounded cardinality).",
        "# TYPE atlas_http_request_duration_ms_count counter",
    ])
    for (method, route), cnt in sorted_duration_count:
        lines.append(
            f'atlas_http_request_duration_ms_count{{method="{_esc(method)}",path="{_esc(route)}"}} {cnt}'
        )
    return "\n".join(lines) + "\n"

