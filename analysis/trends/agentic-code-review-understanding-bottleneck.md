# Agentic Code Review, Security Noise & The Understanding Bottleneck

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `bottlenecked` · **Fundamental Limit**: `incentive_or_proxy_gap`

## Provenance

- **Trend ID**: `trend:agentic-code-review-understanding-bottleneck`
- **Theme**: `ai_native_software_engineering`
- **Primary Anchor Source**: `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/ai-security-scanning-false-positive-trap.json` (`sha256: 47f2d39a4ff38f17...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: CS146S Weeks 6–7 and CS329A's verifier-selection-gap work show that generating plausible diffs is now cheap while accurate, low-noise verification and human comprehension remain the hard limits.
- **Industrial Lab Signal**: Tool builders (Semgrep, Cognition, Graphite) pair deterministic SAST/SCA with adversarial second-agent critics and comprehension workflows like Geoffrey Litt's explain-diff to filter AI-authored patches before humans read them.
- **Industry Deployment Signal**: Empirical production data from Faros shows high-AI-adoption teams merged 98% more PRs while PR review time rose 91%, and Semgrep's 11-repo study found Claude Code caught 46 real vulnerabilities alongside an 82–86% false-positive rate and non-determinism.
- **Gap Diagnosis**: Industry buys coding agents expecting linear delivery speedups, then hits a wall: doubling PR volume into a fixed human review queue while adding an ~85% false-positive AI scanner saturates reviewer capacity and induces rubber-stamping—proving that raw generation throughput without deterministic verification gates breaks trust.

## 5-Rung Why-Ladder

1. **What changed**: AI-native review pipelines split verification into deterministic low-noise gates (SAST/SCA + locked tests), targeted adversarial AI critique filtered by evidence, and active human comprehension checks (`explain-diff`) instead of raw blocking LLM scanners.
2. **Why it helps**: Removing 80%+ false-alarm noise from the blocking path prevents alert fatigue, shrinking diffs relieves human queue congestion, and behavioral walkthrough quizzes expose uncomprehended side effects before merge.
3. **Why that matters** (`incentive_or_proxy_gap`): It confronts the incentive_or_proxy_gap directly: neat AI syntax and noisy proxy scanners create an illusion of safety that collapses under production incidents unless verified by deterministic rules and genuine human ownership.
4. **Simple picture**: A smoke alarm that catches real fires early yet screams five times a day over burnt toast gets unplugged by the whole house—and a factory that doubles assembly speed without adding inspectors ends up shipping unchecked boxes.
5. **Disproof test**: If uncalibrated LLM security scanners ran deterministically with under 5% false positives and doubling AI PR volume did not increase human review wait times or escaped defects, verification and understanding would not be the bottleneck.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `queue`, `alarms`, `skim`, `proof`, `trust`

**Question & purpose**: If AI writes clean-looking code twice as fast, why do reviews take nearly twice as long and still miss bugs?

**Plain answer**: Sending twice as many changes into the same review queue makes work pile up. Noisy AI security tools raise too many false alarms, which breaks trust and pushes tired people to skim neat diffs. Steady rule checks and short proof quizzes keep real flaws from slipping through.

**What flips the answer**: If a change is isolated behind complete automated checks that prove every real behavior, humans do not need to read every line by hand.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: An airport security checkpoint doubles the number of bags arriving per minute while setting the X-ray scanner so sensitively that four out of five bags trigger a false beep; lines stall and guards start waving bags through.

**What the analogy does not preserve**: An X-ray machine beeps consistently on the same object, whereas an LLM reviewer is non-deterministic and can flag different lines on identical code across reruns.

**Transfer puzzle**: A team adopts coding agents (PR volume doubles) and adds an LLM PR-blocker for security. Within two weeks PR merge time doubles, 80% of security alerts are false positives, and engineers start adding bypass flags. How should they rebuild the gate?

- **Strong**: Moves deterministic SAST/SCA and locked tests to the blocking CI gate, downgrades non-deterministic LLM review to evidence-gated advisory triage, enforces smaller atomic diffs, and adds an explain-diff comprehension check for high-risk patches.
- **Partial**: Makes the LLM scanner non-blocking to stop bypasses, but misses deterministic baseline gates or review-queue congestion from oversized diffs.
- **Misconception**: Assumes telling the LLM scanner to 'be stricter' will eliminate non-determinism and false positives.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Faros Review-Time Paradox` | Double the changes entering a fixed human review queue | Empirical finding (+98% merged PRs, +91% PR review time) quantifying human review congestion under high AI adoption. |
| `Semgrep 82–86% AI False-Positive Noise Floor` | Four out of five security alarms being false on real code | 11-repo study finding 46 real flaws alongside 82–86% false positives and non-determinism, motivating hybrid deterministic SAST + evidence-gated LLM triage. |

**Course-Repo Anchors**:
- `stanford-cs146s-modern-software-dev-concepts-research` — `analysis/why-ladder/ai-security-scanning-false-positive-trap.json`: Pins Semgrep's 11-repo study and SAST/SCA vs. LLM triage boundary.
- `stanford-cs329a-self-improving-ai-agents-concepts-research` — `analysis/deep/verifier_selection_gap.json`: Connects noisy code-review proxies to the general verifier selection gap.

**Scope limits**: Semgrep (11 repos, 46 flaws, 82–86% FP) and Faros (+98% PRs, +91% review time) figures come from CS146S public study citations; queue saturation dynamics are demonstrated in Lab 7.
