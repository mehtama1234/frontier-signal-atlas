# Superposition, Sparse Autoencoders & Causal Activation Patching

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `emerging` · **Fundamental Limit**: `information`

## Provenance

- **Trend ID**: `trend:superposition-saes-and-causal-patching`
- **Theme**: `preference_alignment_interpretability_and_safety`
- **Primary Anchor Source**: `ai-safety-mechanistic-interp-concepts-research/analysis/why-ladder/causal-activation-patching.json` (`sha256: 0bebfa68c7ba036a...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Harvard CS 2881 (Fall 2026) and Stanford CS221M establish why single-neuron inspection fails under sparse superposition and why observational linear probes must be validated by counterfactual activation patching.
- **Industrial Lab Signal**: Interpretability teams scale overcomplete Sparse Autoencoders (SAEs) and transcoders across frontier models to unmix polysemantic activations and steer refusal, deception, and domain features.
- **Industry Deployment Signal**: Applied safety teams still struggle to deploy SAE monitors in production because reconstruction residuals drop subtle signals and causal circuit tracing remains expensive at serving scale.
- **Gap Diagnosis**: Labs showcase dramatic human-readable SAE feature dashboards, while causal patching theory warns that high probe correlation proves presence rather than causal use—and backup circuits can hide true drivers.

## 5-Rung Why-Ladder

1. **What changed**: Internal-circuit auditing combines overcomplete sparse feature unmixing (SAEs) with counterfactual activation patching instead of inspecting raw neurons or observational probes alone.
2. **Why it helps**: Unmixing sparse near-orthogonal directions surfaces hidden concepts, while swapping internal states between clean and corrupted runs proves which features actually drive the output.
3. **Why that matters** (`information`): Observational probes routinely score 95%+ on passive bystander features that have zero causal effect on model decisions.
4. **Simple picture**: Flipping individual circuit breakers to prove which switch actually turns off the prep room light instead of merely checking which breakers feel warm.
5. **Disproof test**: If ablating a top SAE feature leaves model output unchanged while a backup circuit compensates, the isolated feature is neither necessary nor sufficient on its own.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `wire`, `swap`, `flip`, `driver`, `bystander`

**Question & purpose**: How can auditors tell whether a pattern spotted inside a model actually drives its decision?

**Plain answer**: Because many rare ideas share the same internal wires, looking at one wire alone looks messy. Unmixing those wires into clean signals still only shows what is present, not what controls the answer. Swapping one signal between two contrasting runs and watching whether the answer flips separates a real driver from a passive bystander.

**What flips the answer**: If a hidden backup path computes the exact same answer in parallel, swapping only one path hides its role until both paths are tested together.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Swapping a suspected faulty spark plug from a working car into a stalling car to confirm it is the true cause.

**What the analogy does not preserve**: Car parts are cleanly modular, whereas patching neural activations across unrelated prompts can push downstream layers off-distribution.

**Transfer puzzle**: A compliance auditor trains a linear classifier on hidden activations and predicts customer gender with 94% accuracy, then flags the model for illegal bias. What causal test must run before concluding discrimination?

- **Strong**: Distinguishes observational probe accuracy from causal effect and runs counterfactual activation patching/ablation on the gender subspace while checking for backup paths.
- **Partial**: Says correlation is not causation without specifying counterfactual internal patching.
- **Misconception**: Treats 94% probe accuracy as proof that the model bases its decision on that attribute.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Superposition & SAE` | Packing many sparse ideas into fewer wires, then unmixing them into a wide sparse switchboard | Exposes monosemantic directions invisible to single-neuron inspection. |
| `Activation patching` | Counterfactual swapping of internal states to test whether the output flips | Separates causal decision drivers from correlated bystanders. |

**Course-Repo Anchors**:
- `ai-safety-mechanistic-interp-concepts-research` — `analysis/why-ladder/causal-activation-patching.json`: Pins causal patching vs observational probing lab (96% probe R^2 vs 0% causal effect).
- `ai-safety-mechanistic-interp-concepts-research` — `analysis/why-ladder/superposition-and-polysemanticity.json`: Pins sparse superposition packing geometry.

**Scope limits**: Grounded in Harvard CS 2881 / Stanford CS221M; SAE reconstruction residuals mean current dictionaries do not yet capture 100% of frontier model computation.
