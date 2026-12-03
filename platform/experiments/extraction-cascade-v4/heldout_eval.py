"""Deterministic held-out evaluation of VerifierGate on 12 fresh commit-pinned cases."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS_PATH = HERE / "heldout-corpus.json"


def _load_verifier_gate():
    spec = importlib.util.spec_from_file_location("run_cascade_v4", HERE / "run_cascade.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module.VerifierGate


def load_heldout_corpus(path: Path = CORPUS_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf8"))


def evaluate_heldout(corpus_path: Path = CORPUS_PATH) -> dict:
    VerifierGate = _load_verifier_gate()
    data = load_heldout_corpus(corpus_path)

    rows = []
    for brief in data["corpus"]:
        packet_lines = {s["label"]: s["text"] for s in brief["packet"]}
        for q in brief["questions"]:
            gold = q["sufficient_labels"][0] if q["sufficient_labels"] else "ABSENT"
            esc, reason, meta = VerifierGate.evaluate(q["question"], gold, packet_lines)
            rows.append(
                {
                    "id": q["id"],
                    "repo": brief["repo"],
                    "kind": q["kind"],
                    "gold": gold,
                    "escalated": esc,
                    "gate_reason": reason,
                    "meta": meta,
                }
            )

    return {
        "version": data["version"],
        "total_cases": len(rows),
        "briefs": len(data["corpus"]),
        "gold_escalations": sum(1 for r in rows if r["escalated"]),
        "rows": rows,
    }


if __name__ == "__main__":
    print(json.dumps(evaluate_heldout(), indent=2))
