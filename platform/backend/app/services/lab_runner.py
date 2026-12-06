import json
import logging
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path
from functools import lru_cache
from time import monotonic
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as StartupTimeout

try:
    import resource
except ImportError:  # pragma: no cover - non-POSIX platforms fail closed below
    resource = None

from fastapi import HTTPException
import httpx

from ..config import settings
from ..schemas.labs import Sweep
from ..services import phase_reference as ref

MAX_LAB_PROCESSES = 32
logger = logging.getLogger(__name__)
_SANDBOX_LAUNCHER = """
import ctypes, errno, json, os, resource, runpy, sys
status = open("/proc/self/status").read().splitlines()
fields = {line.split(":", 1)[0]: line.split(":", 1)[1].strip() for line in status if line.startswith(("Uid:", "Gid:", "CapEff:", "CapPrm:", "CapBnd:", "NoNewPrivs:"))}
fields["UidMap"] = open("/proc/self/uid_map").read().strip().replace(chr(10), "|")
fields["GidMap"] = open("/proc/self/gid_map").read().strip().replace(chr(10), "|")
print("Sandbox pre-drop credentials: " + "; ".join(f"{key}={value}" for key, value in fields.items()), file=sys.stderr, flush=True)
libc = ctypes.CDLL(None, use_errno=True)
bounding = int(fields["CapBnd"], 16)
for number in range(int(open("/proc/sys/kernel/cap_last_cap").read()) + 1):
    if not bounding & (1 << number):
        continue
    if libc.prctl(24, number, 0, 0, 0) != 0:
        error = ctypes.get_errno()
        if error == errno.EPERM:
            print(f"Sandbox retained inherited capability bounding bits under NoNewPrivs: capability={number} CapBnd={fields['CapBnd']}", file=sys.stderr, flush=True)
            break
        if error != errno.EINVAL:
            raise OSError(error, os.strerror(error), f"PR_CAPBSET_DROP capability={number} CapEff={fields['CapEff']} CapBnd={fields['CapBnd']} NoNewPrivs={fields['NoNewPrivs']}")
os.setgroups([])
os.setresgid(65534, 65534, 65534)
os.setresuid(65534, 65534, 65534)
class Header(ctypes.Structure):
    _fields_ = [("version", ctypes.c_uint32), ("pid", ctypes.c_int)]
class Capability(ctypes.Structure):
    _fields_ = [("effective", ctypes.c_uint32), ("permitted", ctypes.c_uint32), ("inheritable", ctypes.c_uint32)]
header = Header(0x20080522, 0)
capabilities = (Capability * 2)()
if libc.capset(ctypes.byref(header), ctypes.byref(capabilities)) != 0:
    error = ctypes.get_errno()
    raise OSError(error, os.strerror(error), "capset")
if libc.prctl(38, 1, 0, 0, 0) != 0:
    error = ctypes.get_errno()
    raise OSError(error, os.strerror(error), "PR_SET_NO_NEW_PRIVS")
final_status = {line.split(":", 1)[0]: line.split(":", 1)[1].strip() for line in open("/proc/self/status").read().splitlines() if line.startswith(("CapEff:", "CapPrm:", "CapInh:", "NoNewPrivs:"))}
if any(int(final_status[key], 16) != 0 for key in ("CapEff", "CapPrm", "CapInh")) or final_status["NoNewPrivs"] != "1":
    raise RuntimeError("Sandbox privilege-drop invariant failed: " + "; ".join(f"{key}={value}" for key, value in final_status.items()))
resource.setrlimit(resource.RLIMIT_NPROC, (32, 32))
print("ready", flush=True)
input()
print(json.dumps(runpy.run_path("/tmp/lab-work/lab.py")["simulate"]()))
"""


def _set_resource_limits() -> None:
    """Apply limits before bubblewrap drops to the per-job nobody UID."""
    if os.name != "posix" or resource is None:
        raise RuntimeError("OS resource limits are unavailable on this platform")
    resource.setrlimit(resource.RLIMIT_CPU, (5, 6))
    resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024, 16 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def _kill_worker_group(proc: subprocess.Popen) -> None:
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    proc.wait()


@lru_cache(maxsize=1)
def _python_runtime_mounts(python: str, python_prefix: str) -> tuple[tuple[str, str], ...]:
    ldd = shutil.which("ldd")
    if not ldd:
        raise RuntimeError("ldd is required to construct the isolated Python runtime")
    runtime_objects = [python, *Path(python_prefix).glob("lib/python*/lib-dynload/*.so")]
    mounts = {python_prefix: python_prefix}
    for runtime_object in runtime_objects:
        result = subprocess.run(
            [ldd, str(runtime_object)], capture_output=True, text=True, timeout=5
        )
        output = result.stdout + result.stderr
        for library in re.findall(
            r"(?:=>\s+|^\s*)(/\S+?)\s+\(", output, re.MULTILINE
        ):
            destination = os.path.normpath(library)
            if os.path.commonpath([python_prefix, destination]) == python_prefix:
                continue
            mounts[destination] = os.path.realpath(destination)
    return tuple(sorted(mounts.items()))


def _sandbox_command(path, cwd: str) -> list[str]:
    """Build a fail-closed bwrap command with a minimal runtime and scratch dir."""
    bwrap = shutil.which("bwrap")
    if not bwrap:
        raise RuntimeError("bubblewrap (bwrap) is required for isolated lab execution")
    source = os.path.realpath(path)
    if not os.path.isfile(source):
        raise RuntimeError("Lab source file is unavailable")
    python = os.path.realpath(getattr(sys, "_base_executable", sys.executable))
    python_prefix = os.path.dirname(os.path.dirname(python))
    runtime_mounts = _python_runtime_mounts(python, python_prefix)
    command = [
        bwrap, "--die-with-parent",
        "--unshare-net", "--unshare-pid", "--unshare-ipc", "--unshare-uts",
        "--tmpfs", "/", "--dir", "/dev", "--dir", "/usr", "--dev", "/dev",
        "--dir", "/proc", "--proc", "/proc",
    ]
    directories = set()
    for destination, _ in runtime_mounts:
        parent = os.path.dirname(destination)
        while parent and parent != "/":
            directories.add(parent)
            parent = os.path.dirname(parent)
    for directory in sorted(directories, key=lambda item: (item.count("/"), item)):
        command.extend(["--dir", directory])
    for destination, mount_source in runtime_mounts:
        command.extend(["--ro-bind", mount_source, destination])
    command.extend([
        "--dir", "/tmp",
        "--tmpfs", "/tmp",
        "--dir", "/tmp/lab-work",
        "--remount-ro", "/tmp",
        "--bind", cwd, "/tmp/lab-work",
        "--ro-bind", source, "/tmp/lab-work/lab.py",
        "--remount-ro", "/",
        "--chdir", "/tmp/lab-work",
        "--setenv", "HOME", "/tmp/lab-work",
        "--setenv", "PATH", "/usr/bin:/bin",
        "--setenv", "LD_LIBRARY_PATH", "/opt/postgres-client/lib",
        "--setenv", "PYTHONIOENCODING", "utf-8",
        "--cap-add", "CAP_SETUID", "--cap-add", "CAP_SETGID", "--cap-add", "CAP_SETPCAP",
        python, "-I", "-S", "-c", _SANDBOX_LAUNCHER,
    ])
    return command


def execute(path, max_wall_time_s: float = 5.0):
    if max_wall_time_s <= 0:
        raise HTTPException(504, "Lab worker has no execution time remaining")
    if settings.lab_worker_url:
        if not settings.lab_worker_token:
            raise HTTPException(503, "Isolated lab worker is not configured")
        try:
            response = httpx.post(
                settings.lab_worker_url.rstrip("/") + "/internal/run",
                json={"source_path": str(Path(path).resolve()), "max_wall_time_s": min(max_wall_time_s, 5.0)},
                headers={"Authorization": f"Bearer {settings.lab_worker_token}"},
                timeout=max_wall_time_s + 5.0,
                trust_env=False,
            )
        except httpx.HTTPError as exc:
            connection_not_established = isinstance(exc, (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout))
            recovery_class = "connection_failed" if connection_not_established else "worker_response_lost"
            detail = (
                "Isolated lab worker connection failed before execution was confirmed"
                if connection_not_established
                else "Lab worker response was lost; execution outcome is unknown"
            )
            raise HTTPException(503, detail, headers={"X-Lab-Recovery-Class": recovery_class}) from exc
        if response.status_code >= 400:
            status = response.status_code if response.status_code in {422, 429, 504} else 503
            headers = {"Retry-After": response.headers["Retry-After"]} if status == 429 and "Retry-After" in response.headers else None
            if status == 503:
                headers = {**(headers or {}), "X-Lab-Recovery-Class": "worker_error_response"}
            raise HTTPException(status, "Isolated lab execution failed", headers=headers)
        try:
            result = response.json()
        except ValueError as exc:
            raise HTTPException(
                503, "Lab worker returned an unreadable response; execution outcome is unknown",
                headers={"X-Lab-Recovery-Class": "invalid_success_response"},
            ) from exc
        if not isinstance(result, dict) or not isinstance(result.get("metrics"), dict):
            raise HTTPException(
                503, "Lab worker returned an invalid result; execution outcome is unknown",
                headers={"X-Lab-Recovery-Class": "invalid_success_response"},
            )
        return result
    started = monotonic()
    with tempfile.TemporaryDirectory() as cwd:
        try:
            staged_source = Path(cwd, "lab.py")
            shutil.copyfile(path, staged_source)
            staged_source.chmod(0o644)
            os.chmod(cwd, 0o777)
            command = _sandbox_command(staged_source, cwd)
            with subprocess.Popen(
                command,
                cwd=cwd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env={"PATH": "/usr/bin:/bin", "HOME": cwd, "PYTHONIOENCODING": "utf-8"},
                start_new_session=True,
                preexec_fn=_set_resource_limits,
            ) as proc:
                with ThreadPoolExecutor(max_workers=1) as pool:
                    try:
                        ready = pool.submit(proc.stdout.readline).result(
                            timeout=min(5.0, max_wall_time_s)
                        ).strip()
                        if ready != "ready":
                            _kill_worker_group(proc)
                            startup_stderr = (proc.stderr.read() or "").strip()
                            if startup_stderr:
                                logger.warning(
                                    "Bubblewrap lab worker failed before startup: %s",
                                    startup_stderr[-500:],
                                )
                            raise HTTPException(503, "Isolated lab worker could not start")
                        remaining_s = max_wall_time_s - (monotonic() - started)
                        if remaining_s <= 0:
                            _kill_worker_group(proc)
                            raise HTTPException(504, "Lab worker timed out")
                        stdout, stderr = proc.communicate("\n", timeout=remaining_s)
                    except (StartupTimeout, subprocess.TimeoutExpired):
                        _kill_worker_group(proc)
                        raise HTTPException(504, "Lab worker timed out")
                    except (RuntimeError, OSError) as exc:
                        _kill_worker_group(proc)
                        raise HTTPException(503, f"Could not apply worker limits: {exc}")
                if proc.returncode:
                    raise ValueError(stderr[-1000:])
                return json.loads(stdout)
        except subprocess.TimeoutExpired:
            raise HTTPException(504, "Lab exceeded its execution time budget")
        except RuntimeError as e:
            raise HTTPException(503, f"Could not start isolated lab worker: {e}")
        except OSError as e:
            raise HTTPException(503, f"Could not launch isolated lab worker: {e}")
        except (subprocess.CalledProcessError, ValueError) as e:
            raise HTTPException(422, f"Lab verification failed: {e}")


MODELS = {
    "rsi": (
        ref._rsi_speedup,
        "Physical experiment share",
        "Algorithmic speedup",
        "Loop speedup ×",
        3,
    ),
    "hpma": (
        ref._hpma_reliability,
        "Handoffs",
        "Verifier catch probability",
        "Completion probability",
        0.8,
    ),
    "spot_compute": (
        ref._spot_price_y3,
        "Annual demand growth",
        "Annual supply growth",
        "Year 3 price $/hr",
        25,
    ),
    "kelly_survival": (
        ref._survival_rate,
        "Leverage",
        "Annual volatility",
        "10-year survival %",
        95,
    ),
}


def sweep(body: Sweep):
    model = body.model
    fn, x_label, y_label, z_label, threshold = MODELS[model]
    for x in body.x_values:
        if (
            x < 0
            or x > 1000
            or (model == "rsi" and x > 1)
            or (model == "hpma" and not x.is_integer())
        ):
            raise HTTPException(422, "Invalid x coordinate")
    for y in body.y_values:
        if (
            y < 0
            or y > 1000
            or (model == "hpma" and y > 1)
            or (model in ("rsi", "spot_compute") and y < 0.000001)
        ):
            raise HTTPException(422, "Invalid y coordinate")
    limits = {
        "rsi": {"cog_speedup": (0.000001, 10000)},
        "hpma": {"p_step": (0, 1)},
        "spot_compute": {"repl": (0, 10000), "cap": (0, 10000)},
        "kelly_survival": {"mu": (-1, 2)},
    }[model]
    if any(
        k not in limits or not limits[k][0] <= v <= limits[k][1]
        for k, v in body.fixed_params.items()
    ):
        raise HTTPException(422, "Invalid fixed parameter")
    if model == "kelly_survival" and len(body.x_values) * len(body.y_values) > 225:
        raise HTTPException(422, "Survival grid exceeds 225 cells")
    return dict(
        x_label=x_label,
        y_label=y_label,
        z_label=z_label,
        threshold=threshold,
        matrix=[
            [fn(x, y, **body.fixed_params) for x in body.x_values]
            for y in body.y_values
        ],
    )
