import json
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

from ..schemas.labs import Sweep
from ..services import phase_reference as ref

MAX_LAB_PROCESSES = 32


def _apply_resource_limits(pid: int) -> None:
    if (
        os.name != "posix"
        or resource is None
        or not hasattr(resource, "prlimit")
    ):
        raise RuntimeError("OS resource limits are unavailable on this platform")
    resource.prlimit(pid, resource.RLIMIT_CPU, (5, 6))
    resource.prlimit(pid, resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
    resource.prlimit(pid, resource.RLIMIT_FSIZE, (16 * 1024 * 1024, 16 * 1024 * 1024))
    resource.prlimit(pid, resource.RLIMIT_NOFILE, (64, 64))
    resource.prlimit(pid, resource.RLIMIT_CORE, (0, 0))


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
        bwrap, "--die-with-parent", "--unshare-user", "--uid", "65534", "--gid", "65534",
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
        "--setenv", "PYTHONIOENCODING", "utf-8",
        python, "-I", "-S",
        "-c",
        f"import resource,runpy,json,sys; resource.setrlimit(resource.RLIMIT_NPROC, ({MAX_LAB_PROCESSES}, {MAX_LAB_PROCESSES})); print('ready',flush=True); input(); print(json.dumps(runpy.run_path(sys.argv[1])['simulate']()))",
        "/tmp/lab-work/lab.py",
    ])
    return command


def execute(path, max_wall_time_s: float = 5.0):
    if max_wall_time_s <= 0:
        raise HTTPException(504, "Lab worker has no execution time remaining")
    started = monotonic()
    with tempfile.TemporaryDirectory() as cwd:
        try:
            Path(cwd, "lab.py").touch()
            command = _sandbox_command(path, cwd)
            with subprocess.Popen(
                command,
                cwd=cwd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env={"PATH": "/usr/bin:/bin", "HOME": cwd, "PYTHONIOENCODING": "utf-8"},
                start_new_session=True,
            ) as proc:
                with ThreadPoolExecutor(max_workers=1) as pool:
                    try:
                        ready = pool.submit(proc.stdout.readline).result(
                            timeout=min(5.0, max_wall_time_s)
                        ).strip()
                        if ready != "ready":
                            _kill_worker_group(proc)
                            raise HTTPException(503, "Isolated lab worker could not start")
                        _apply_resource_limits(proc.pid)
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
