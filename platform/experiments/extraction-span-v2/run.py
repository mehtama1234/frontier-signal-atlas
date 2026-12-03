"""Run the frozen Windows CPU experiment with local llama.cpp and both verified GGUFs."""

import argparse
import ctypes
import hashlib
import json
import socket
import subprocess
import time
from ctypes import wintypes
from pathlib import Path
from urllib.request import Request, urlopen

PLAN = Path(__file__).with_name("preregistration.json")
PINS = {
    "0.5B": "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db",
    "1.5B": "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e",
}


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def cpu_seconds(proc):
    counters = [wintypes.FILETIME() for _ in range(4)]
    if not ctypes.windll.kernel32.GetProcessTimes(
        wintypes.HANDLE(int(proc._handle)), *[ctypes.byref(x) for x in counters]
    ):
        raise ctypes.WinError()
    return sum((x.dwHighDateTime << 32) + x.dwLowDateTime for x in counters[2:]) / 1e7


def call(url, data=None, timeout=5):
    request = Request(
        url,
        data=json.dumps(data).encode() if data else None,
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=timeout) as response:
        return json.load(response)


def run(models, output):
    output.mkdir(parents=True, exist_ok=True)
    plan = json.loads(PLAN.read_bytes())
    fingerprint = digest(PLAN)
    exe = next((models / "runtime").rglob("llama-server.exe"))
    if digest(exe) != "835b31cc8db0ef451e2bd697539da20288fb9de06cc917452b75a2a5e31a2aab":
        raise ValueError("Runtime digest mismatch")
    for index, size in enumerate(plan["models"]):
        model = json.loads((models / (size + ".json")).read_bytes())
        weights = models / model["file"]
        if model["sha256"] != PINS[size] or digest(weights) != PINS[size]:
            raise ValueError("Model digest mismatch")
        cases = list(enumerate(plan["cases"]))
        jobs = []
        for i, case in reversed(cases) if index else cases:
            for arm in reversed(plan["arms"]) if (index + i) % 2 else plan["arms"]:
                path = output / f"{size}-{case['id']}-{arm}.json"
                if path.exists():
                    old = json.loads(path.read_bytes())
                    if (
                        old["plan_sha256"] != fingerprint
                        or old["model"]["sha256"] != PINS[size]
                    ):
                        raise ValueError(
                            "Existing trial belongs to a different experiment"
                        )
                    continue
                jobs.append((case, arm, path))
        if not jobs:
            continue
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        url = f"http://127.0.0.1:{port}"
        args = [
            str(exe),
            "--model",
            str(weights),
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--ctx-size",
            "2048",
            "--threads",
            "4",
            "--threads-batch",
            "4",
            "--parallel",
            "1",
            "--n-gpu-layers",
            "0",
        ]
        with (output / f"{size}.log").open("a", encoding="utf8") as log:
            proc = subprocess.Popen(
                args,
                cwd=exe.parent,
                stdout=log,
                stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            try:
                deadline = time.monotonic() + 600
                while time.monotonic() < deadline:
                    if proc.poll() is not None:
                        raise RuntimeError("Model process exited")
                    try:
                        if call(url + "/health")["status"] == "ok":
                            break
                    except OSError:
                        pass
                    time.sleep(1)
                else:
                    raise TimeoutError("Model did not load")
                for case, arm, path in jobs:
                    passage = "\n".join(
                        f"L{s['line']} {s['text']}" for s in case["spans"]
                    )
                    user = f"Source [{case['id']}]\n{passage}\n\nQuestion: {case['question']}"
                    prompt = f"<|im_start|>system\n{plan['control_prompt' if arm == 'previous' else 'revised_prompt']}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n"
                    body = dict(
                        prompt=prompt,
                        n_predict=120,
                        temperature=0,
                        seed=42,
                        cache_prompt=False,
                        stop=["<|im_end|>", "<|im_start|>"],
                    )
                    if arm == "revised":
                        choices = [f"L{s['line']}" for s in case["spans"]] + ["ABSENT"]
                        body["grammar"] = "root ::= " + " | ".join(map(json.dumps, choices))
                    start = time.perf_counter()
                    cpu = cpu_seconds(proc)
                    response = call(url + "/completion", body, 900)
                    elapsed = time.perf_counter() - start
                    cpu = cpu_seconds(proc) - cpu
                    result = dict(
                        case=case["id"],
                        arm=arm,
                        model=model,
                        plan_sha256=fingerprint,
                        runtime_sha256=digest(exe),
                        request=body,
                        response=response,
                        elapsed_s=elapsed,
                        cpu_s=cpu,
                        provider_charge_usd=0,
                    )
                    tmp = path.with_suffix(".tmp")
                    tmp.write_text(
                        json.dumps(result, ensure_ascii=False), encoding="utf8"
                    )
                    tmp.replace(path)
                    print(
                        path.name,
                        round(elapsed, 2),
                        repr(response["content"][:90]),
                        flush=True,
                    )
            finally:
                proc.terminate()
                proc.wait(timeout=60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.models.resolve(), args.output.resolve())
