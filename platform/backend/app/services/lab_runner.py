import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as StartupTimeout

from fastapi import HTTPException

from ..schemas.labs import Sweep
from ..services import phase_reference as ref


def execute(path):
    with tempfile.TemporaryDirectory() as cwd:
        try:
            # Start a clean interpreter before beginning the lab's five-second budget.
            worker = "import runpy,json,sys; print('ready',flush=True); input(); print(json.dumps(runpy.run_path(sys.argv[1])['simulate']()))"
            with subprocess.Popen(
                [
                    getattr(sys, "_base_executable", sys.executable),
                    "-I",
                    "-S",
                    "-c",
                    worker,
                    str(path),
                ],
                cwd=cwd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            ) as proc:
                with ThreadPoolExecutor(max_workers=1) as pool:
                    try:
                        if (
                            pool.submit(proc.stdout.readline).result(timeout=60).strip()
                            != "ready"
                        ):
                            raise ValueError("Lab interpreter did not start")
                        stdout, stderr = proc.communicate("\n", timeout=5)
                    except (StartupTimeout, subprocess.TimeoutExpired):
                        proc.kill()
                        proc.wait()
                        raise HTTPException(504, "Lab worker timed out")
                if proc.returncode:
                    raise ValueError(stderr[-1000:])
                return json.loads(stdout)
        except subprocess.TimeoutExpired:
            raise HTTPException(504, "Lab exceeded five seconds")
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
