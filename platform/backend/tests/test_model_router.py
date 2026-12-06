from __future__ import annotations

import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

import pytest

from app.services.model_router import (
    ModelRouter, ProviderCallAuditError, ProviderCallBudgetExceeded,
    ProviderCallCancelled,
)


def test_model_router_escalates_on_weak_or_invalid_15b_responses():
    router = ModelRouter()
    packet = {
        "S1": "Unrelated boilerplate header with no metrics.",
        "S2": "Verified cascade routes 1.5B drafts through VerifierGate to 7B fallback.",
    }
    question = "How does verified cascade route 1.5B drafts to 7B fallback?"

    # 1. Invalid format (hallucinated span label)
    res_invalid = router.route_extraction(
        question=question,
        packet_lines=packet,
        mode="local_replay",
        small_response="S99",
    )
    assert res_invalid["escalated"] is True
    assert res_invalid["escalation_reason"] == "invalid_format"
    assert res_invalid["model_used"] == router.large_model
    assert res_invalid["answer"] == "S2"
    assert res_invalid["estimated_cpu_s"] > 0.42

    # 2. Zero lexical support (cites S1 which has 0 overlap with question)
    res_zero = router.route_extraction(
        question=question,
        packet_lines=packet,
        mode="local_replay",
        small_response="S1",
    )
    assert res_zero["escalated"] is True
    assert res_zero["escalation_reason"] == "zero_lexical_support"
    assert res_zero["model_used"] == router.large_model
    assert res_zero["answer"] == "S2"


def test_model_router_no_escalation_on_strong_15b_response():
    router = ModelRouter()
    packet = {
        "S1": "Verified cascade routes 1.5B drafts through VerifierGate to 7B fallback.",
        "S2": "Unrelated appendix note.",
    }
    question = "How does verified cascade route 1.5B drafts?"

    res = router.route_extraction(
        question=question,
        packet_lines=packet,
        mode="local_replay",
        small_response="S1",
    )
    assert res["escalated"] is False
    assert res["escalation_reason"] == "supported_citation"
    assert res["model_used"] == router.small_model
    assert res["answer"] == "S1"
    assert res["estimated_cpu_s"] == 0.42


def test_model_router_openai_compat_payload_formatting_and_fallback():
    captured: list[dict] = []
    observed_calls: list[tuple[float, str]] = []

    def fake_post(url, json=None, headers=None, timeout=None):
        captured.append({"url": url, "json": json, "headers": headers, "timeout": timeout})
        return SimpleNamespace(
            raise_for_status=lambda: None,
            json=lambda: {"choices": [{"message": {"content": "S2"}}]},
        )

    router = ModelRouter(
        openai_base_url="https://mock.local/v1",
        openai_api_key="test-key",
        timeout_s=5.0,
    )
    packet = {
        "S1": "Introductory background.",
        "S2": "Speculative decoding reduces memory bandwidth waiting time.",
    }
    res = router.route_extraction(
        question="What reduces memory bandwidth waiting time?",
        packet_lines=packet,
        mode="openai_compat",
        http_post=fake_post,
        after_provider_call=lambda duration, status: observed_calls.append((duration, status)),
    )

    assert len(captured) == 1
    req = captured[0]
    assert req["url"] == "https://mock.local/v1/chat/completions"
    assert req["headers"]["Authorization"] == "Bearer test-key"
    assert req["timeout"] == 5.0
    assert req["json"]["model"] == router.small_model
    assert req["json"]["temperature"] == 0.0
    assert len(req["json"]["messages"]) == 2
    assert req["json"]["messages"][1]["role"] == "user"
    assert res["escalated"] is False
    assert res["answer"] == "S2"
    assert res["provider_calls"] == 1
    assert len(observed_calls) == 1
    assert observed_calls[0][0] >= 0 and observed_calls[0][1] == "returned"

    # Clean timeout fallback without raising
    def failing_post(url, json=None, headers=None, timeout=None):
        raise TimeoutError("simulated timeout")

    res_fallback = router.route_extraction(
        question="What reduces memory bandwidth waiting time?",
        packet_lines=packet,
        mode="openai_compat",
        http_post=failing_post,
        after_provider_call=lambda duration, status: observed_calls.append((duration, status)),
    )
    assert res_fallback["escalated"] is True
    assert res_fallback["answer"] == "S2"
    assert res_fallback["escalation_reason"].endswith("_fallback")
    assert len(observed_calls) == 3
    assert all(duration >= 0 and status == "raised" for duration, status in observed_calls[1:])


def test_provider_transport_process_is_terminated_when_cancelled():
    received = threading.Event()

    class SlowProvider(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length", "0")))
            received.set()
            time.sleep(5)
            try:
                body = b'{"choices":[{"message":{"content":"S1"}}]}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def log_message(self, *_args):
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), SlowProvider)
    server.daemon_threads = True
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    started = time.monotonic()
    try:
        router = ModelRouter(openai_base_url=f"http://127.0.0.1:{server.server_port}/v1")
        with pytest.raises(ProviderCallCancelled, match="remote completion remains unknown"):
            router.route_extraction(
                question="What technical finding is supported?",
                packet_lines={"S1": "A supported technical finding is documented here."},
                mode="openai_compat", max_provider_calls=1,
                cancel_check=lambda: received.is_set(),
            )
        assert received.is_set()
        assert time.monotonic() - started < 3
    finally:
        server.shutdown()
        server.server_close()
def test_model_router_does_not_swallow_provider_audit_failures():
    router = ModelRouter(openai_base_url="https://mock.local/v1", timeout_s=1)
    packet = {"S1": "The verified model cascade routes weak drafts to a larger model."}

    def fake_post(url, json=None, headers=None, timeout=None):
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"choices": [{"message": {"content": "S1"}}]})

    def fail_audit(*_args):
        raise RuntimeError("audit persistence failed")

    for callbacks in (
        {"before_provider_call": fail_audit},
        {"after_provider_call": fail_audit},
    ):
        try:
            router.route_extraction(
                question="Which sentence describes the model cascade?",
                packet_lines=packet,
                mode="openai_compat",
                http_post=fake_post,
                **callbacks,
            )
        except ProviderCallAuditError:
            pass
        else:
            raise AssertionError("Provider audit failure was swallowed as a model fallback")


def test_model_router_stops_when_escalation_would_exceed_provider_call_budget():
    captured = []

    def fake_post(url, json=None, headers=None, timeout=None):
        captured.append(url)
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"choices": [{"message": {"content": "S1"}}]})

    router = ModelRouter(openai_base_url="https://mock.local/v1", timeout_s=1)
    try:
        router.route_extraction(
            question="Which sentence explains the verified model cascade?",
            packet_lines={"S1": "Unrelated placeholder.", "S2": "The verified model cascade routes weak drafts to a larger model."},
            mode="openai_compat", http_post=fake_post, max_provider_calls=1,
        )
    except ProviderCallBudgetExceeded:
        pass
    else:
        raise AssertionError("Router exceeded the explicit provider-call budget")
    assert len(captured) == 1


def test_model_router_propagates_per_run_budget_exhaustion_without_fallback():
    captured = []
    provider_calls = 0

    def enforce_run_budget():
        nonlocal provider_calls
        if provider_calls >= 1:
            raise ProviderCallBudgetExceeded("per-run provider-call budget exhausted")
        provider_calls += 1

    def fake_post(url, json=None, headers=None, timeout=None):
        captured.append(url)
        return SimpleNamespace(
            raise_for_status=lambda: None,
            json=lambda: {"choices": [{"message": {"content": "S1"}}]},
        )

    router = ModelRouter(openai_base_url="https://mock.local/v1", timeout_s=1)
    try:
        router.route_extraction(
            question="Which sentence explains the verified model cascade?",
            packet_lines={"S1": "Unrelated placeholder.", "S2": "The verified model cascade routes weak drafts to a larger model."},
            mode="openai_compat",
            http_post=fake_post,
            before_provider_call=enforce_run_budget,
        )
    except ProviderCallBudgetExceeded as exc:
        assert "per-run" in str(exc)
    else:
        raise AssertionError("ModelRouter swallowed per-run budget exhaustion as a provider fallback")
    assert provider_calls == 1
    assert len(captured) == 1


def test_research_paper_to_mml_live_source_text_halts_at_meaning_review(client, agent_auth):
    path = "/api/v1/departments/runs"
    live_text = (
        "Background section without quantitative results.\n"
        "Primary finding: speculative decoding cuts memory waiting latency by 2.4x under batch=1.\n"
        "Appendix with acknowledgments.\n"
    )
    resp = client.post(
        path,
        json={
            "blueprint_id": "research-paper-to-mml",
            "source_text": live_text,
            "router_mode": "local_replay",
        },
    )
    assert resp.status_code == 201
    rid = resp.json()["id"]

    state = client.get(f"{path}/{rid}").json()
    assert state["status"] == "halted"
    roles_statuses = [(n["role"], n["status"]) for n in state["nodes"]]
    assert roles_statuses == [
        ("ingest", "passed"),
        ("extract", "passed"),
        ("why_ladder", "passed"),
        ("lab_check", "passed"),
        ("meaning_review", "verifying"),
        ("publish", "pending"),
    ]
    extract_node = state["nodes"][1]["output_json"]
    assert extract_node["live_source"] is True
    assert extract_node["extraction"]["model_used"]
    assert extract_node["sha256"] == extract_node["source_sha256"]

    # Approving meaning_review completes the run
    reviewer = agent_auth(subject="user:human-reviewer", roles=["reviewer"], scopes=["agent:approve"])
    assert client.post(
        f"{path}/{rid}/gates/meaning_review/approve",
        headers={"Authorization": f"Bearer {reviewer}"},
    ).status_code == 200
    completed = client.get(f"{path}/{rid}").json()
    assert completed["status"] == "completed"
    assert completed["nodes"][-1]["status"] == "passed"
