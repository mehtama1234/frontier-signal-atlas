"""Pluggable ModelRouter with zero-gold-label VerifierGate escalation."""

from __future__ import annotations

import os
import re
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable

import httpx

STOPWORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "can",
        "did",
        "do",
        "does",
        "for",
        "from",
        "how",
        "in",
        "into",
        "is",
        "it",
        "its",
        "many",
        "of",
        "on",
        "or",
        "that",
        "the",
        "their",
        "these",
        "this",
        "to",
        "under",
        "what",
        "when",
        "where",
        "which",
        "who",
        "why",
        "with",
        "within",
    }
)

SMALL_CPU_S = 0.42
LARGE_CPU_S = 1.85
SUPPORTED_MODES = ("local_replay", "llamacpp_http", "openai_compat")
MAX_PROVIDER_CALLS_PER_EXTRACTION = 2
MAX_PROVIDER_CALLS_PER_RUN = 4
MAX_EXTERNAL_PROMPT_CHARS = 32 * 1024
EXTRACTION_QUESTION = "What is the primary technical finding, mechanism, or limit?"


class ProviderCallBudgetExceeded(RuntimeError):
    """Raised when verification would require a provider call beyond the cap."""

    def __init__(self, message: str, *, provider_calls: int = 0) -> None:
        super().__init__(message)
        self.provider_calls = provider_calls


class ProviderCallAuditError(RuntimeError):
    """Raised when provider-call provenance cannot be recorded."""


class ProviderCallCancelled(RuntimeError):
    """Raised after terminating a local provider transport on durable cancellation."""


class _ProviderProcessResponse:
    def __init__(self, status_code: int, body: str) -> None:
        self.status_code = status_code
        self._body = body

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise RuntimeError(f"provider returned HTTP {self.status_code}")

    def json(self) -> Any:
        return json.loads(self._body)


def cancellable_http_post(cancel_check: Callable[[], bool]) -> Callable[..., Any]:
    """Run a provider request in a killable local process while polling cancellation."""
    worker = Path(__file__).with_name("provider_call_worker.py")

    def post(url: str, **kwargs: Any) -> _ProviderProcessResponse:
        request = json.dumps({"url": url, "kwargs": kwargs}, separators=(",", ":")).encode("utf-8")
        process = subprocess.Popen(
            [sys.executable, str(worker)], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )
        pending_input: bytes | None = request
        while True:
            try:
                output, _ = process.communicate(input=pending_input, timeout=0.1)
                break
            except subprocess.TimeoutExpired:
                pending_input = None
                try:
                    cancelled = cancel_check()
                except Exception as exc:
                    process.terminate()
                    try:
                        process.communicate(timeout=1.0)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.communicate()
                    raise ProviderCallAuditError("Could not check durable provider cancellation") from exc
                if cancelled:
                    process.terminate()
                    try:
                        process.communicate(timeout=1.0)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.communicate()
                    raise ProviderCallCancelled(
                        "Local provider transport terminated; remote completion remains unknown"
                    )
        if process.returncode != 0:
            raise RuntimeError("provider transport worker exited without a response")
        result = json.loads(output.decode("utf-8"))
        if result.get("error"):
            raise RuntimeError(str(result["error"]))
        return _ProviderProcessResponse(int(result["status_code"]), str(result["body"]))

    return post


def content_tokens(text: str) -> set[str]:
    return {
        tok
        for tok in re.findall(r"[a-z0-9]+", text.lower())
        if len(tok) >= 3 and tok not in STOPWORDS
    }


class VerifierGate:
    """Deterministic, zero-gold-label-peeking AgentOS gate for extractive span citations."""

    @staticmethod
    def evaluate(
        question: str, output: str, packet_lines: dict[str, str]
    ) -> tuple[bool, str, dict[str, int]]:
        stripped = output.strip()
        if stripped != "ABSENT" and stripped not in packet_lines:
            return (
                True,
                "invalid_format",
                {"cited_overlap": 0, "best_overlap": 0, "question_tokens": 0},
            )

        q_toks = content_tokens(question)
        overlaps = {
            label: len(q_toks & content_tokens(text))
            for label, text in packet_lines.items()
        }
        best_overlap = max(overlaps.values(), default=0)

        if stripped == "ABSENT":
            ratio = best_overlap / len(q_toks) if q_toks else 0.0
            if best_overlap >= 4 and ratio >= 0.75:
                return (
                    True,
                    "implausible_abstention",
                    {
                        "cited_overlap": 0,
                        "best_overlap": best_overlap,
                        "question_tokens": len(q_toks),
                    },
                )
            return (
                False,
                "abstention_plausible",
                {
                    "cited_overlap": 0,
                    "best_overlap": best_overlap,
                    "question_tokens": len(q_toks),
                },
            )

        cited_overlap = overlaps[stripped]
        meta = {
            "cited_overlap": cited_overlap,
            "best_overlap": best_overlap,
            "question_tokens": len(q_toks),
        }
        if q_toks and cited_overlap == 0:
            return True, "zero_lexical_support", meta
        if best_overlap >= cited_overlap + 2:
            return True, "stronger_alternative_in_packet", meta
        return False, "supported_citation", meta


def _build_prompt(question: str, packet_lines: dict[str, str]) -> str:
    lines = "\n".join(f"{label}: {text}" for label, text in packet_lines.items())
    return (
        "Select the single most relevant span label from the packet below, "
        "or reply ABSENT if none answers the question. Reply with only the label.\n\n"
        f"Question: {question}\n\nPacket:\n{lines}"
    )


def prompt_char_count(question: str, packet_lines: dict[str, str]) -> int:
    return len(_build_prompt(question, packet_lines))


def _deterministic_small_guess(
    question: str, packet_lines: dict[str, str]
) -> str:
    if not packet_lines:
        return "ABSENT"
    # Fast 1.5B heuristic: picks the first available span label.
    return next(iter(packet_lines))


def _deterministic_large_guess(
    question: str, packet_lines: dict[str, str]
) -> str:
    if not packet_lines:
        return "ABSENT"
    q_toks = content_tokens(question)
    if not q_toks:
        return next(iter(packet_lines))
    best_label = "ABSENT"
    best_score = 0
    for label, text in packet_lines.items():
        score = len(q_toks & content_tokens(text))
        if score > best_score:
            best_score = score
            best_label = label
    return best_label


class ModelRouter:
    """Routes extractive tasks across 1.5B -> VerifierGate -> 7B with pluggable backends."""

    def __init__(
        self,
        llamacpp_url: str | None = None,
        openai_base_url: str | None = None,
        openai_api_key: str | None = None,
        small_model: str = "qwen2.5-1.5b-instruct",
        large_model: str = "qwen2.5-7b-instruct",
        timeout_s: float = 10.0,
    ) -> None:
        self.llamacpp_url = (
            llamacpp_url or os.getenv("LLAMACPP_URL", "http://127.0.0.1:8080")
        ).rstrip("/")
        self.openai_base_url = (
            openai_base_url
            or os.getenv("OPENAI_COMPAT_BASE_URL", "https://api.openai.com/v1")
        ).rstrip("/")
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_COMPAT_API_KEY")
        self.small_model = small_model
        self.large_model = large_model
        self.timeout_s = timeout_s

    def _call_llamacpp(
        self,
        model: str,
        prompt: str,
        http_post: Callable[..., Any] | None = None,
    ) -> str | None:
        url = f"{self.llamacpp_url}/completion"
        payload = {
            "model": model,
            "prompt": prompt,
            "n_predict": 24,
            "temperature": 0.0,
        }
        post = http_post or httpx.post
        try:
            resp = post(url, json=payload, timeout=self.timeout_s)
            if hasattr(resp, "raise_for_status"):
                resp.raise_for_status()
            data = resp.json() if hasattr(resp, "json") else resp
            text = data.get("content") or data.get("text") or ""
            return str(text).strip() or None
        except ProviderCallBudgetExceeded:
            raise
        except ProviderCallAuditError:
            raise
        except ProviderCallCancelled:
            raise
        except Exception:
            return None

    def _call_openai_compat(
        self,
        model: str,
        prompt: str,
        http_post: Callable[..., Any] | None = None,
    ) -> str | None:
        url = f"{self.openai_base_url}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if self.openai_api_key:
            headers["Authorization"] = f"Bearer {self.openai_api_key}"
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a precise extractive citation assistant. Reply only with the span label or ABSENT.",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.0,
            "max_tokens": 24,
        }
        post = http_post or httpx.post
        try:
            resp = post(url, json=payload, headers=headers, timeout=self.timeout_s)
            if hasattr(resp, "raise_for_status"):
                resp.raise_for_status()
            data = resp.json() if hasattr(resp, "json") else resp
            choices = data.get("choices") or []
            if not choices:
                return None
            msg = choices[0].get("message") or {}
            text = msg.get("content") or choices[0].get("text") or ""
            return str(text).strip() or None
        except ProviderCallBudgetExceeded:
            raise
        except ProviderCallAuditError:
            raise
        except ProviderCallCancelled:
            raise
        except Exception:
            return None

    def _infer(
        self,
        model: str,
        is_large: bool,
        question: str,
        packet_lines: dict[str, str],
        mode: str,
        override_response: str | None,
        http_post: Callable[..., Any] | None,
    ) -> tuple[str, bool]:
        if override_response is not None:
            return override_response, False

        prompt = _build_prompt(question, packet_lines)
        fallback_used = False

        if mode == "local_replay":
            out = (
                _deterministic_large_guess(question, packet_lines)
                if is_large
                else _deterministic_small_guess(question, packet_lines)
            )
            return out, False

        if mode == "llamacpp_http":
            raw = self._call_llamacpp(model, prompt, http_post=http_post)
        elif mode == "openai_compat":
            raw = self._call_openai_compat(model, prompt, http_post=http_post)
        else:
            raise ValueError(f"Unsupported router mode: {mode}")

        if raw is None:
            fallback_used = True
            raw = (
                _deterministic_large_guess(question, packet_lines)
                if is_large
                else _deterministic_small_guess(question, packet_lines)
            )
        return raw, fallback_used

    def route_extraction(
        self,
        question: str,
        packet_lines: dict[str, str],
        mode: str = "local_replay",
        small_response: str | None = None,
        large_response: str | None = None,
        http_post: Callable[..., Any] | None = None,
        max_provider_calls: int = MAX_PROVIDER_CALLS_PER_EXTRACTION,
        before_provider_call: Callable[[], None] | None = None,
        after_provider_call: Callable[[float, str], None] | None = None,
        cancel_check: Callable[[], bool] | None = None,
    ) -> dict[str, Any]:
        if mode not in SUPPORTED_MODES:
            raise ValueError(f"Unsupported router mode: {mode}")
        if not 0 <= max_provider_calls <= MAX_PROVIDER_CALLS_PER_EXTRACTION:
            raise ValueError(f"max_provider_calls must be between 0 and {MAX_PROVIDER_CALLS_PER_EXTRACTION}")
        prompt_chars = prompt_char_count(question, packet_lines)
        if mode != "local_replay" and prompt_chars > MAX_EXTERNAL_PROMPT_CHARS:
            raise ValueError(f"External model prompt exceeds the {MAX_EXTERNAL_PROMPT_CHARS}-character budget")

        provider_calls = 0
        budget_exhausted = False
        post = http_post or (cancellable_http_post(cancel_check) if cancel_check else httpx.post)

        def bounded_post(*args, **kwargs):
            nonlocal provider_calls, budget_exhausted
            if provider_calls >= max_provider_calls:
                budget_exhausted = True
                raise ProviderCallBudgetExceeded("provider-call budget exhausted", provider_calls=provider_calls)
            if before_provider_call is not None:
                try:
                    before_provider_call()
                except ProviderCallBudgetExceeded:
                    raise
                except Exception as exc:
                    raise ProviderCallAuditError("provider call attempt could not be persisted") from exc
            provider_calls += 1
            started = time.monotonic()
            status = "returned"
            try:
                return post(*args, **kwargs)
            except ProviderCallCancelled:
                status = "cancelled_local_transport_terminated_remote_outcome_unknown"
                raise
            except Exception:
                status = "raised"
                raise
            finally:
                if after_provider_call is not None:
                    try:
                        after_provider_call(max(0.0, time.monotonic() - started), status)
                    except Exception as exc:
                        raise ProviderCallAuditError("provider call result could not be persisted") from exc

        small_out, small_fallback = self._infer(
            self.small_model,
            is_large=False,
            question=question,
            packet_lines=packet_lines,
            mode=mode,
            override_response=small_response,
            http_post=bounded_post,
        )
        if budget_exhausted:
            raise ProviderCallBudgetExceeded("provider-call budget exhausted before large-model escalation")

        escalated, reason, gate_meta = VerifierGate.evaluate(
            question, small_out, packet_lines
        )

        if not escalated:
            final_reason = f"{reason}_fallback" if small_fallback else reason
            return {
                "model_used": self.small_model,
                "escalated": False,
                "escalation_reason": final_reason,
                "answer": small_out.strip(),
                "estimated_cpu_s": SMALL_CPU_S,
                "gate_meta": gate_meta,
                "mode": mode,
                "provider_calls": provider_calls,
                "prompt_chars": prompt_chars,
            }

        large_out, large_fallback = self._infer(
            self.large_model,
            is_large=True,
            question=question,
            packet_lines=packet_lines,
            mode=mode,
            override_response=large_response,
            http_post=bounded_post,
        )
        if budget_exhausted:
            raise ProviderCallBudgetExceeded("provider-call budget exhausted during large-model escalation")
        final_reason = (
            f"{reason}_fallback" if (small_fallback or large_fallback) else reason
        )
        return {
            "model_used": self.large_model,
            "escalated": True,
            "escalation_reason": final_reason,
            "answer": large_out.strip(),
            "estimated_cpu_s": round(SMALL_CPU_S + LARGE_CPU_S, 4),
            "gate_meta": gate_meta,
            "mode": mode,
            "provider_calls": provider_calls,
            "prompt_chars": prompt_chars,
        }


def route_extraction(
    question: str,
    packet_lines: dict[str, str],
    mode: str = "local_replay",
    **kwargs: Any,
) -> dict[str, Any]:
    return ModelRouter().route_extraction(
        question=question,
        packet_lines=packet_lines,
        mode=mode,
        **kwargs,
    )
