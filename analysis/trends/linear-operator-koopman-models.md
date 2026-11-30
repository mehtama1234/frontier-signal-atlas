# Operator Lifting & State-Space Linearization of Nonlinear Systems

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `emerging` · **Fundamental Limit**: `boundary_constraint`

## Provenance

- **Trend ID**: `trend:linear-operator-koopman-models`
- **Theme**: `representation_geometry_and_efficient_models`
- **Primary Anchor Source**: `eigensteve-concepts-research/analysis/deep/koopman-operator.json` (`sha256: cc62eb7ebcab8ab1...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Koopman operator theory proves that nonlinear state dynamics act linearly on an infinite-dimensional space of measured observable functions, motivating dynamic mode decomposition and learned lifting dictionaries so global linear control tools can replace brittle local tangent approximations.
- **Industrial Lab Signal**: Control and scientific-ML labs train neural autoencoders and structured state-space lifts to discover compact finite-dimensional coordinates where nonlinear fluid flows, soft robots, and physical simulators advance by fixed linear updates.
- **Industry Deployment Signal**: Real-world adoption remains exploratory in robotics and fluid-control pilots because engineers must verify that a finite dictionary stays closed and stable across operating regimes rather than blowing up when payloads or friction shift.
- **Gap Diagnosis**: The exact linear operator lives in an infinite-dimensional function space, whereas computers must truncate to a finite list of observables; finding a small finite dictionary that closes accurately across the whole operating region remains the central unsolved boundary.

## 5-Rung Why-Ladder

1. **What changed**: Instead of linearizing a bending nonlinear system only near one operating point, the model lifts the raw state into a richer list of derived measurements—such as squares, products, or learned features—and fits a fixed linear step-ahead rule on that lifted list.
2. **Why it helps**: Tracking derived combinations alongside raw variables absorbs the bending interaction terms into the lifted coordinates, allowing global linear prediction, filtering, and control tools to operate across a wide region rather than failing the moment the state moves away from one point.
3. **Why that matters** (`boundary_constraint`): Exact closure of the linear operator requires an infinite function space, so any finite computer model faces a hard truncation boundary where missing observables leak approximation error or instability back into long-horizon rollouts.
4. **Simple picture**: Picture a curved roller-coaster track painted on a flat sheet of paper: if you lift the sheet into three dimensions and tilt it just right, the curving path can look like a straight ruler line, but only if you added enough extra dimensions to capture every twist.
5. **Disproof test**: If expanding the lifted coordinate dictionary fails to reduce multi-step rollout error or causes fitted linear updates to diverge outside the narrow training trajectory, then the chosen finite subspace does not approximately close under the dynamics.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `bend`, `lift`, `list`, `weight`, `close`, `cutoff`

**Question & purpose**: Can you turn a bending, hard-to-predict system into a simple straight-line rule just by tracking a smarter list of measurements?

**Plain answer**: Most real systems bend, so doubling a push does not double the result. Straight-line rules are much easier because every next value is a fixed weighted sum of current ones. By lifting the problem—tracking extra derived quantities like squares and products alongside raw readings—the bend can get absorbed into the longer list. If every item in that list advances by fixed weights of the others, the list closes and straight-line tools work globally.

**What flips the answer**: A real computer must pick a finite cutoff for the list; if the bending rule never closes inside that cutoff, or if the system's mass or friction changes, the straight-line fit drifts.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Tracking a spinning Ferris wheel car: its height alone bobs up and down along a curved wave, yet tracking both height and sideways position turns the next step into a fixed steady rotation rule.

**What the analogy does not preserve**: A simple circle closes cleanly with just two coordinates, whereas general nonlinear systems like turbulent fluids or slipping robots rarely have an exact small finite-dimensional closed list and require tested approximations.

**Transfer puzzle**: A soft-robotics team fits a lifted linear predictor using 20 polynomial features of joint angles and velocities. One-step predictions look sharp on the lab bench, but when the arm picks up a heavier bottle, multi-step forecasts drift wildly. Explain what broke and how to diagnose it.

- **Strong**: Explains that the 20-feature dictionary only approximated closure under the unloaded dynamics; changing the payload altered the underlying physics so the old finite cutoff no longer closes, requiring validation of rollout error and either adaptive/control-aware observables or a wider operating-regime dataset.
- **Partial**: Notes that the heavier bottle changed the dynamics so the learned linear model stopped matching, without connecting it to finite dictionary closure and the region of validity.
- **Misconception**: Assumes any nonlinear system can be made exactly linear forever with a fixed 20-term polynomial list once enough bench data is collected, ignoring the infinite-dimensional truncation boundary.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Koopman Operator` | A fixed weighted-sum rule acting on measured functions of the state | Infinite-dimensional linear operator advancing scalar observable functions g(x) forward in time via (K g)(x) = g(F(x)) even when the state map F is nonlinear. |
| `Finite-Dimensional Closure Boundary` | Whether a finite cutoff list of measurements stays self-contained at the next step | A finite dictionary spans a Koopman-invariant subspace only when the next-step image of every observable remains a linear combination of the dictionary; otherwise truncation error accumulates. |
| `Dynamic Mode Decomposition (DMD)` | Fitting a lifted straight-line step rule directly from snapshot data | Data-driven regression approximating Koopman spectral structure from time-series snapshots, subject to dictionary choice, rank, and sampling limits. |

**Course-Repo Anchors**:
- `eigensteve-concepts-research` — `analysis/deep/koopman-operator.json`: Contrasts raw linear fits against lifted [x, y, x^2] coordinates (0.0004 vs 0.000000 toy fitting error), explains infinite-dimensional exactness versus finite cutoff limits, and links Koopman lifting to DMD and LQR control.

**Scope limits**: Anchor koopman-operator.json demonstrates exact finite closure on a controlled toy system ([x, y, x^2], error 0.0004 dropping to 0.000000 in EXP6) and explicitly cautions that real flows and robots require larger approximate dictionaries plus region-of-validity checks.
