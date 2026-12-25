# Marginal-Evidence Occam's Razor & Sensor Attenuation Correction

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `emerging` · **Fundamental Limit**: `sample_support`

## Provenance

- **Trend ID**: `trend:bayesian-occams-razor-and-measurement-error`
- **Theme**: `information_limits_convexity_and_causal_rigor`
- **Primary Anchor Source**: `david-mackay-information-theory-concepts-research/analysis/why-ladder/bayesian-occams-razor.json` (`sha256: 3d23388eea9064c8...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: David MacKay (Ch. 28) and Statistical Rethinking 2026 (Lecture 17) prove that marginal likelihood automatically penalizes over-flexible models by probability conservation, while ignoring noisy predictor sensors systematically flattens real slopes toward zero.
- **Industrial Lab Signal**: Scientific-ML and probabilistic-programming labs combine marginal-evidence model selection with compact internal measurement-error submodels so noisy instruments neither overfit nor understate physical laws.
- **Industry Deployment Signal**: Applied teams relying on raw self-reported surveys or uncalibrated IoT sensors routinely underestimate true business and clinical effects even on millions of rows, because input noise bias does not average out with N.
- **Gap Diagnosis**: Teams assume 'more rows fix noisy sensors' and 'cross-validation alone picks complexity,' missing that predictor measurement error attenuates slopes permanently at infinite N unless modeled explicitly.

## 5-Rung Why-Ladder

1. **What changed**: Probabilistic model evaluation integrates likelihood over all plausible parameter settings (marginal evidence) and models noisy inputs as measurements of hidden true variables.
2. **Why it helps**: Probability conservation automatically penalizes vague overly flexible models, while explicit sensor-error modeling restores slopes flattened by input noise.
3. **Why that matters** (`sample_support`): With finite data, peak-fit scoring overfits; and with noisy sensors, even infinite rows yield a systematically shrunk slope unless measurement error is modeled.
4. **Simple picture**: Reading a blurry ruler makes tall and short bars look closer together than they are, flattening the real trend no matter how many bars you measure.
5. **Disproof test**: If predictor measurement noise is tiny compared to true population variation, naive regression and compact internal error modeling give virtually identical slopes.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `blur`, `ruler`, `flat`, `simple`, `credit`

**Question & purpose**: Why do noisy measuring tools shrink real trends toward zero even when you collect millions of readings?

**Plain answer**: Random blur on an input ruler makes high readings look too high and low readings too low, tilting the fitted trend flat toward zero no matter how many rows you collect. Meanwhile, overly flexible models spread their total credit too thin to beat a simple explanation that predicts the data cleanly.

**What flips the answer**: When instrument blur is tiny relative to real spread—or when data clearly breaks a simple model—naive slopes stay sharp and richer models earn higher credit.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Betting $100 on one horse pays far more when it wins than spreading $1 across all hundred horses; and guessing runners' ages by eye smears the speed-versus-age curve flat.

**What the analogy does not preserve**: Latent measurement-error models require calibration data or known sensor error variance to separate true variation from instrument noise.

**Transfer puzzle**: A fitness app correlates noisy wrist-sensor calorie estimates against weight loss across 200,000 users and concludes calories barely matter. Why didn't 200,000 users average out the sensor noise?

- **Strong**: Identifies predictor measurement-error attenuation bias (regression dilution), which does not vanish as N grows, and recommends calibrating sensor error inside a latent measurement model.
- **Partial**: Says the wrist sensor is inaccurate without explaining why N=200,000 fails to remove the downward slope bias.
- **Misconception**: Believes random zero-mean sensor error always averages out in large samples.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Attenuation bias (regression dilution)` | Systematic flattening of a real slope caused by random noise in the input measurement | Persists even at infinite sample size unless modeled explicitly. |
| `Bayesian Occam's razor` | Automatic penalty on overly flexible models because total predictive probability must sum to one | Prevents memorizing training examples without ad-hoc complexity penalties. |

**Course-Repo Anchors**:
- `david-mackay-information-theory-concepts-research` — `analysis/why-ladder/bayesian-occams-razor.json`: Pins MacKay marginal-evidence Occam's razor lab.
- `statistical-rethinking-2026-concepts-research` — `analysis/why-ladder/measurement-error-attenuation.json`: Pins Statistical Rethinking 2026 attenuation-bias lab (slope 2.00 -> 1.01 despite N=3,000).

**Scope limits**: Grounded in MacKay Ch. 28 and Statistical Rethinking 2026 Lecture 17; latent error correction requires an estimate of sensor noise variance.
