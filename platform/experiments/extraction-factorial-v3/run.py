"""Run or resume the frozen factorial on a Windows CPU with pinned llama.cpp."""
import argparse
import hashlib
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "extraction-span-v2"))
from run import call, cpu_seconds, digest  # resolved below when invoked as a script

PLAN_HASH = "095711a53c4964b606e12eca4513496d5ec052b01bab7bf0fc65dc188ffe66c4"
RUNTIME_HASH = "835b31cc8db0ef451e2bd697539da20288fb9de06cc917452b75a2a5e31a2aab"

def main(models, output, sizes):
    plan_path = HERE / "preregistration.json"
    if digest(plan_path) != PLAN_HASH:
        raise ValueError("Frozen plan digest mismatch")
    plan = json.loads(plan_path.read_bytes())
    output.mkdir(parents=True, exist_ok=True)
    exe = next((models / "runtime").rglob("llama-server.exe"))
    if digest(exe) != RUNTIME_HASH:
        raise ValueError("Runtime digest mismatch")
    questions = [(c, q) for c in plan["corpus"] for q in c["questions"]]
    for size in sizes:
        model = json.loads((models / (size + ".json")).read_bytes())
        manifests = HERE if size == "7B" else HERE.parent / "extraction-span-v1"
        if model != json.loads((manifests / (size + ".json")).read_bytes()):
            raise ValueError(f"Unexpected {size} model manifest")
        parts = model.get("parts") or [model]
        for part in parts:
            if digest(models / part["file"]) != part["sha256"]:
                raise ValueError("Model part digest mismatch")
        jobs = []
        ordered = list(reversed(questions)) if size == "1.5B" else questions
        for idx, (c, q) in enumerate(ordered):
            arms = [("P0","free")] if size == "7B" else [
                ("P0","free"),("P1","grammar"),("P1","free"),("P0","grammar")]
            arms = arms[idx % len(arms):] + arms[:idx % len(arms)]
            for prompt, mode in arms:
                path = output / f"{size}-{q['id']}-{prompt}-{mode}.json"
                if path.exists():
                    old = json.loads(path.read_bytes())
                    if old["plan_sha256"] != PLAN_HASH or old["model"] != model:
                        raise ValueError(f"Stale checkpoint {path}")
                else:
                    jobs.append((c,q,prompt,mode,path))
        if not jobs:
            continue
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        url=f"http://127.0.0.1:{port}"
        args=[str(exe),"--model",str(models/model["file"]),"--host","127.0.0.1","--port",str(port),
              "--ctx-size","2048","--threads","4","--threads-batch","4","--parallel","1","--n-gpu-layers","0"]
        with (output / (size+".log")).open("a",encoding="utf8") as log:
            proc=subprocess.Popen(args,cwd=exe.parent,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                deadline=time.monotonic()+600
                while time.monotonic()<deadline and proc.poll() is None:
                    try:
                        if call(url+"/health")["status"]=="ok": break
                    except OSError: pass
                    time.sleep(1)
                else: raise RuntimeError("Model startup failed")
                for c,q,prompt,mode,path in jobs:
                    passage="\n".join(s["label"]+" "+s["text"] for s in c["packet"])
                    user=f"Source [{q['id']}]\n{passage}\n\nQuestion: {q['question']}"
                    chat=f"<|im_start|>system\n{plan['prompts'][prompt]}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n"
                    req=dict(prompt=chat,n_predict=120,seed=42,temperature=0,cache_prompt=False,stop=["<|im_end|>","<|im_start|>"])
                    if mode=="grammar":
                        req["grammar"]="root ::= "+" | ".join(map(json.dumps,[s["label"] for s in c["packet"]]+["ABSENT"]))
                    start=time.perf_counter()
                    cpu=cpu_seconds(proc)
                    response=call(url+"/completion",req,900)
                    elapsed=time.perf_counter()-start
                    result=dict(case=q["id"],prompt_id=prompt,mode=mode,size=size,model=model,plan_sha256=PLAN_HASH,
                        runtime_sha256=RUNTIME_HASH,request=req,response=response,elapsed_s=elapsed,cpu_s=cpu_seconds(proc)-cpu,
                        provider_charge_usd=0)
                    tmp=path.with_suffix(".tmp")
                    tmp.write_text(json.dumps(result,ensure_ascii=False),encoding="utf8")
                    tmp.replace(path)
                    print(path.name,flush=True)
            finally:
                proc.terminate()
                proc.wait(timeout=60)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--models",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--sizes",nargs="+",choices=["0.5B","1.5B","7B"],default=["0.5B","1.5B","7B"])
    args=parser.parse_args()
    main(args.models.resolve(),args.output.resolve(),args.sizes)
