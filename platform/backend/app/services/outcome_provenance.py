import hashlib
import json


def agent_verifier_origin_snapshot(alert: dict, decision_run_id: str) -> dict:
    """Return the canonical identity and digest for a linked verifier alert."""
    reference = alert["origin_observation"]
    material = {
        "kind": reference["kind"],
        "id": reference["id"],
        "decision_run_id": decision_run_id,
        "agent_run_id": reference["agent_run_id"],
        "node_id": reference["node_id"],
        "attempt": reference["attempt"],
        "role": alert["role"],
        "gate_type": alert["gate_type"],
        "reason": alert["reason"],
    }
    digest = hashlib.sha256(
        json.dumps(material, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    return {**reference, "sha256": digest}
