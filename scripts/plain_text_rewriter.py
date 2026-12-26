#!/usr/bin/env python3
"""Shared plain-language rewriter for Frontier Signal Atlas generators.

Replaces banned clichés/vague words and unexplained technical jargon/acronyms
with everyday plain-language equivalents while preserving URLs, file paths,
and code identifiers when used in structured JSON/HTML pipelines.
"""
from __future__ import annotations

import re
from typing import Any

# Ordered longest/most-specific first to avoid partial matches.
_PHRASE_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    # Clean up redundant parentheticals before acronym replacement
    (r"\bhigh-bandwidth memory \(HBM4?\)", "high-speed stacked memory"),
    (r"\bhigh-wire speed memory \(high-speed stacked memory\)", "high-speed stacked memory"),
    (r"\bon-chip memory \(SRAM\)", "fast on-chip memory"),
    (r"\bkey-value \(KV\)", "saved prompt memory"),
    (r"\bKV cache\b", "saved prompt memory"),
    (r"\bKV-cache\b", "saved-prompt-memory"),
    (r"\bKV caches\b", "saved prompt memories"),
    # Brand & multi-word phrases first
    (r"\bFrontier Signal Atlas\b", "Signal-Desk Research Atlas"),
    (r"\bfrontier-signal-atlas\b", "Signal-Desk Research Atlas"),
    (r"\bcross-entropy\b", "prediction-error loss"),
    (r"\bblack box\b", "opaque system"),
    (r"\bbucket brigade\b", "hand-off chain"),
    (r"\bwar room\b", "command desk"),
    (r"\bstate-of-the-art\b", "top-performing"),
    (r"\bnext-generation\b", "upcoming"),
    (r"\bcutting-edge\b", "modern"),
    (r"\bmission-critical\b", "essential"),
    (r"\bdeep-tech\b", "hard-science"),
    (r"\bgame-changer\b", "major shift"),
    (r"\bend-to-end\b", "full-loop"),
    (r"\bdeep dive\b", "closer look"),
    (r"\bfine-tuning\b", "follow-up tuning"),
    (r"\bfine-tuned\b", "follow-up tuned"),
    # Case-insensitive clichés & jargon (aligned with audit_plain_english_deep.py)
    (r"\bfrontier\b", "leading-edge"),
    (r"\brevolutionary\b", "major"),
    (r"\bSOTA\b", "top-performing"),
    (r"\bsota\b", "top-performing"),
    (r"\bscalability\b", "growth capacity"),
    (r"\bscalable\b", "large-scale"),
    (r"\brobust\b", "dependable"),
    (r"\bseamlessly\b", "smoothly"),
    (r"\bseamless\b", "smooth"),
    (r"\bholistic\b", "whole-system"),
    (r"\bsynergy\b", "combined gain"),
    (r"\bepistemic\b", "knowledge-based"),
    (r"\becosystem\b", "network"),
    (r"\bunlocking\b", "opening up"),
    (r"\bunlocks\b", "opens up"),
    (r"\bunlock\b", "open up"),
    (r"\btransformative\b", "major"),
    (r"\btransform\b", "reshape"),
    (r"\bparadigm\b", "model"),
    (r"\bleveraging\b", "using"),
    (r"\bleveraged\b", "used"),
    (r"\bleverage\b", "use"),
    (r"\bempower\b", "enable"),
    (r"\bstreamline\b", "simplify"),
    (r"\bactionable\b", "practical"),
    (r"\bcomprehensive\b", "complete"),
    (r"\brigorous\b", "strict"),
    (r"\bprincipled\b", "grounded"),
    (r"\bmoats\b", "lasting edges"),
    (r"\bmoat\b", "lasting edge"),
    (r"\bplumbing\b", "core wiring"),
    (r"\bcompounding\b", "snowballing"),
    (r"\bflywheel\b", "self-reinforcing loop"),
    (r"\bwrappers\b", "thin shells"),
    (r"\bwrapper\b", "thin shell"),
    (r"\bnovel\b", "new"),
    (r"\boptimization\b", "tuning"),
    (r"\boptimizing\b", "tuning"),
    (r"\boptimizes\b", "tunes"),
    (r"\boptimize\b", "tune"),
    (r"\bmultimodal\b", "multi-format"),
    (r"\bunimodal\b", "single-format"),
    (r"\bcompositional\b", "part-combining"),
    (r"\bdisaggregated\b", "split-role"),
    (r"\bdisaggregating\b", "splitting"),
    (r"\bsurrogates\b", "stand-in models"),
    (r"\bsurrogate\b", "stand-in model"),
    (r"\binvariants\b", "unchanging rules"),
    (r"\binvariant\b", "unchanging rule"),
    (r"\bentropy\b", "uncertainty spread"),
    (r"\bsemantic\b", "meaning-based"),
    (r"\bregressions\b", "quality setbacks"),
    (r"\bregression\b", "single-value prediction"),
    (r"\bsycophancy\b", "blind agreement"),
    (r"\bsycophantic\b", "yes-man"),
    (r"\bsandbagging\b", "deliberate underperforming"),
    (r"\btrajectories\b", "step-by-step paths"),
    (r"\btrajectory\b", "step-by-step path"),
    (r"\bperturbations\b", "test shifts"),
    (r"\bperturbation\b", "test shift"),
    (r"\bsparsity\b", "zero-skipping"),
    (r"\bprobabilistic\b", "chance-based"),
    (r"\bdeterministic\b", "exact repeatable"),
    (r"\binterventional\b", "cause-and-effect"),
    (r"\bsharded\b", "split-across-chips"),
    (r"\bsharding\b", "splitting across chips"),
    (r"\bcolocating\b", "co-running"),
    (r"\bcolocated\b", "co-running"),
    (r"\bschemas\b", "data formats"),
    (r"\bschema\b", "data format"),
    (r"\blineage\b", "source trail"),
    (r"\bprovenance\b", "source tracking"),
    (r"\bmanifolds\b", "curved surfaces"),
    (r"\bmanifold\b", "curved surface"),
    (r"\baliasing\b", "signal folding"),
    (r"\baliased\b", "signal-folded"),
    (r"\btensors\b", "number grids"),
    (r"\btensor\b", "number grid"),
    (r"\bkernels\b", "chip programs"),
    (r"\bkernel\b", "chip program"),
    (r"\bnotebook\b", "live session"),
    (r"\bmicroscope\b", "inspection tool"),
    (r"\bdreaming\b", "offline replay"),
    (r"\bheuristics\b", "rules of thumb"),
    (r"\bheuristic\b", "rule of thumb"),
    (r"\bpreemptions\b", "forced pauses"),
    (r"\bpreemption\b", "forced pause"),
    (r"\bbootstrapping\b", "self-starting"),
    (r"\btelemetry\b", "live measurements"),
    (r"\bconfounded\b", "mixed-up"),
    (r"\bconfounding\b", "mix-shift"),
    (r"\bablations\b", "part-removal tests"),
    (r"\bablation\b", "part-removal test"),
    (r"\bexfiltrates\b", "leaks out"),
    (r"\bexfiltrate\b", "leak out"),
    (r"\bin-situ\b", "on-site"),
    (r"\btomograms\b", "3D slice scans"),
    (r"\btomogram\b", "3D slice scan"),
    (r"\btacit\b", "unwritten"),
    (r"\bmonotonically\b", "steadily"),
    (r"\bmonotonic\b", "one-way"),
    (r"\bmyopia\b", "short-sightedness"),
    (r"\bmyopic\b", "short-sighted"),
    (r"\blatent\b", "hidden"),
    (r"\bconformational\b", "3D-shape"),
    (r"\bconformation\b", "3D shape"),
    (r"\bthermodynamics\b", "heat-and-energy physics"),
    (r"\bthermodynamic\b", "heat-and-energy"),
    (r"\binterpolation\b", "in-between estimate"),
    (r"\bproximal\b", "step-bounded"),
    (r"\bdivergence\b", "drift"),
    (r"\bthroughput\b", "work rate"),
    (r"\blatency\b", "wait time"),
    (r"\bprovisioning\b", "setup"),
    (r"\bassimilation\b", "live data blending"),
    (r"\bbackpressure\b", "queue pushback"),
    (r"\bnon-contiguous\b", "scattered"),
    (r"\bfragmentation\b", "memory gaps"),
    (r"\bmicrobatches\b", "mini-batches"),
    (r"\bmicrobatch\b", "mini-batch"),
    (r"\bidempotent\b", "safe-to-retry"),
    (r"\bsubagents\b", "helper agents"),
    (r"\bsubagent\b", "helper agent"),
    (r"\binteratomic\b", "between-atom"),
    (r"\breprojection\b", "view re-alignment"),
)

_CASE_SENSITIVE_JARGON: tuple[tuple[str, str], ...] = (
    (r"\bHBM4\b", "next-gen high-speed stacked memory"),
    (r"\bHBM\b", "high-speed stacked memory"),
    (r"\bSRAM\b", "fast on-chip memory"),
    (r"\bKV\b", "saved prompt memory"),
    (r"\bMoE\b", "routed-specialist"),
    (r"\bMFU\b", "chip-math utilization"),
    (r"\bTFLOP\b", "trillion math ops per second"),
    (r"\bHSDP\b", "hybrid split-chip data parallelism"),
    (r"\bRLVR\b", "check-based trial learning"),
    (r"\bGRPO\b", "group-scored trial learning"),
    (r"\bDPO\b", "direct preference tuning"),
    (r"\bSFT\b", "example-based tuning"),
    (r"\bPPO\b", "clipped policy tuning"),
    (r"\bKL\b", "distribution-drift"),
    (r"\bMDP\b", "step-by-step decision process"),
    (r"\bJEPA\b", "joint-summary predictor"),
    (r"\bSmoothQuant\b", "scale-balancing rounding"),
    (r"\bFlashAttention\b", "tiled fast-memory attention"),
    (r"\bSINDy\b", "sparse equation search"),
    (r"\bDEIM\b", "discrete sensor-point selection"),
    (r"\bDMDc\b", "control-aware mode decomposition"),
    (r"\bPINN\b", "physics-guided network"),
    (r"\bDSCR\b", "debt-service coverage ratio"),
    (r"\bLTV\b", "loan-to-value ratio"),
    (r"\bSPV\b", "special-purpose vehicle"),
    (r"\bBDP\b", "bandwidth-delay product"),
    (r"\bRTO\b", "recovery time objective"),
    (r"\bRTT\b", "round-trip time"),
    (r"\blogits\b", "raw choice scores"),
    (r"\blogit\b", "raw choice score"),
    (r"\bautoregressive\b", "one-step-at-a-time"),
    (r"\bquantization\b", "low-bit number packing"),
    (r"\bquantized\b", "low-bit packed"),
    (r"\bheuristic\b", "rule-of-thumb"),
    (r"\bstochastic\b", "random-step"),
    (r"\btensor\b", "number grid"),
    (r"\btransformer\b", "attention-based sequence model"),
    (r"\btokenization\b", "splitting text into word pieces"),
    (r"\btokenizer\b", "word-piece splitter"),
    (r"\btokens\b", "word pieces"),
    (r"\btoken\b", "word piece"),
    (r"\bkernels\b", "chip programs"),
    (r"\bkernel\b", "chip program"),
    (r"\bdistillation\b", "teacher-to-student copying"),
    (r"\bimpedance\b", "force-yielding spring-damper"),
    (r"\beigenvalue\b", "stretch factor"),
    (r"\beigenvector\b", "principal axis"),
    (r"\bJacobian\b", "local slope table"),
    (r"\bHessian\b", "curvature table"),
    (r"\bLagrangian\b", "energy-balance rule"),
    (r"\bHamiltonian\b", "total-energy rule"),
    (r"\bmanifold\b", "curved surface"),
    (r"\bisometry\b", "distance-preserving map"),
)

_COMPILED_CI = [(re.compile(pat, re.I), repl) for pat, repl in _PHRASE_REPLACEMENTS]
_COMPILED_CS = [(re.compile(pat), repl) for pat, repl in _CASE_SENSITIVE_JARGON]

# Preserve URLs, file paths, and code tokens when rewriting prose
_URL_OR_PATH_RE = re.compile(
    r"(https?://[^\s<>\"')]+|[a-zA-Z0-9_.-]+/[a-zA-Z0-9_./-]+\.(?:html|json|md|py|ts|tsx|css|js))"
)

DEFAULT_SKIP_KEYS = frozenset({
    "id", "slug", "url", "href", "src", "path", "source", "source_path",
    "source_repo", "repo", "sha256", "source_sha256", "lab", "lab_id",
    "theme_id", "trend_id", "bet_id", "paper_id", "pillar_id", "kind",
    "status", "review_status", "fundamental_limit", "maturity",
})


def _match_case(orig: str, repl: str) -> str:
    if orig.isupper() and len(orig) > 1 and repl.islower():
        return repl.upper()
    if orig and orig[0].isupper() and repl and repl[0].islower():
        return repl[0].upper() + repl[1:]
    return repl


def rewrite_plain_text(text: str, preserve_paths: bool = True) -> str:
    """Rewrite banned clichés and unexplained jargon in plain prose."""
    if not text:
        return text

    placeholders: list[str] = []

    def _save_path(m: re.Match[str]) -> str:
        idx = len(placeholders)
        placeholders.append(m.group(0))
        return f"\x00PATH{idx}\x00"

    s = _URL_OR_PATH_RE.sub(_save_path, str(text)) if preserve_paths else str(text)

    for rx, repl in _COMPILED_CI:
        s = rx.sub(lambda m, r=repl: _match_case(m.group(0), r), s)

    for rx, repl in _COMPILED_CS:
        s = rx.sub(lambda m, r=repl: _match_case(m.group(0), r), s)

    if preserve_paths:
        for idx, val in enumerate(placeholders):
            s = s.replace(f"\x00PATH{idx}\x00", val)
    return s


def rewrite_json_strings(
    obj: Any,
    skip_keys: frozenset[str] = DEFAULT_SKIP_KEYS,
    current_key: str = "",
) -> Any:
    """Recursively rewrite string values in JSON-serializable structures."""
    if isinstance(obj, dict):
        return {
            k: (v if k in skip_keys else rewrite_json_strings(v, skip_keys, k))
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [rewrite_json_strings(item, skip_keys, current_key) for item in obj]
    if isinstance(obj, str):
        if current_key in skip_keys:
            return obj
        return rewrite_plain_text(obj, preserve_paths=True)
    return obj


def rewrite_html_visible(html_text: str) -> str:
    """Rewrite visible HTML text nodes without touching tags, attributes, <style>, or <script>."""
    parts = re.split(r"(<(?:script|style)\b[^>]*>.*?</(?:script|style)>|<[^>]+>)", html_text, flags=re.S | re.I)
    out: list[str] = []
    for part in parts:
        if not part:
            continue
        if part.startswith("<"):
            out.append(part)
        else:
            out.append(rewrite_plain_text(part, preserve_paths=True))
    return "".join(out)
