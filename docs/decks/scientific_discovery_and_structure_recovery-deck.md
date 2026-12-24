---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Scientific Discovery & Structure Recovery
## A plain-words slide deck on one frontier topic (`scientific_discovery_and_structure_recovery`)

This deck explains how computer programs recover exact laws and hidden structure from scientific measurements. It is for anyone who wants to judge such a claimed discovery, with or without a math background. You will learn what each method finds, when it fails, and which test would show that it fails.

- **Subtopics in this deck:** 3 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 2
  - Boundary Constraint (`boundary_constraint`): 1
- **How far each subtopic has come (Measured):**
  - `deploying`, in use in real company systems: 1
  - `emerging`, an active research area with open failures: 1
  - `inflecting`, moving from lab tests into early real use: 1
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `22bdcbe6939f3132`.

<!-- Speaker Notes: This deck covers Scientific Discovery & Structure Recovery. It holds 3 subtopics (Measured). They draw on 3 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Plain-Language Big Picture: Scientific Discovery & Structure Recovery

### Plain-English Topic Primer (Zero Background Needed)

Scientists want more than a guess from a program whose workings they cannot see. They want short, exact equations that hold in new experiments and in different units of measurement. This topic studies how programs pull clean physical laws out of noisy sensor readings. The laws must respect rules that stay true however you rotate or measure the system. A program can check that a proposed formula stays the same when the coordinates change. This stops it from memorizing sensor noise. Every proposed law still needs an experiment that could prove it wrong.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Sparse Symbolic & Equation Discovery from Noisy Measurements | `deploying` | Information Limit (`information`) |
| 2 | Coordinate-Free Geometric Invariants in Physics & Scientific ML | `emerging` | Information Limit (`information`) |
| 3 | Topological Bookkeeping & Formal Invariant Verification | `inflecting` | Boundary Constraint (`boundary_constraint`) |

### 2.5D Isometric Cutaway Specification

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`eigensteve-concepts-research`, `gravity-light-course-concepts-research`, `topology-geometry-course-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 3 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Words Defined Before You Read
## The technical words this deck uses, in plain English (1 terms)

| Word or term | What it means |
| --- | --- |
| `topological` | Describing global shape properties—such as holes or disconnected loops—that stay unchanged even when you stretch or bend coordinates smoothly. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Subtopic 1 of 3: Sparse Symbolic & Equation Discovery from Noisy Measurements
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `eigensteve-concepts-research` | `claims_allowed: false`

- **What this is:** Sparse equation discovery finds a short, readable equation for how a system changes over time. The best-known method is called SINDy. It picks a few terms from a fixed list of simple candidate terms and drops the rest.
- **Why It Is a Problem:** Scientists want a short physical rule they can read and check. A predictor whose inner workings cannot be inspected gives answers but hides its rule. The question is how to pull the short rule out of raw measurements.
- **When This Answer Flips:** If the true term is missing from the candidate list, the method can never find it. If measurements are too noisy, or taken too seldom to judge rates of change, false terms creep into the rule.
- **What teams change:** Teams used to fit large next-step predictors whose inner workings cannot be inspected. Now they use sparse regression over a chosen list of candidate terms. Sparse regression is a fitting method that charges a penalty for every term it keeps. It fits the equation for each quantity's rate of change.
- **Why the Mechanism Works:** First, the method estimates how fast each measured quantity changes over time. Next, it fits that rate using the candidate terms. The penalty stops the fit from turning measurement noise into false terms. What remains is the small set of terms that actually drive each change.
- **The limit underneath (Information Limit):** This is an information limit. Raw measurements carry only a limited amount of signal compared with noise. Rates estimated from noisy or slow samples can hide the true law. So can a candidate list that lacks the true term. Then the law cannot be pinned down.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Research on data-driven dynamical systems pairs fixed lists of candidate terms with sparse regression, in the method called SINDy. Extensions include SINDYc, which handles control inputs. Weak-form versions fit sums over time, called integrals, instead of noisy rates. All of them recover short governing equations from measured paths without neural-network weights.
  - *Research labs:* Scientific machine-learning and control labs test sparse equation discovery side by side with physics-informed neural networks (PINNs). PINNs are networks trained to obey known physics equations. The labs test whether weak forms and repeated pruning across many data samples survive three problems. These are sensor noise, slow sampling and hidden control inputs.
  - *Companies:* Engineering teams use short discovered equations in fluid flow, chemical reactors, structural vibration and model-based control. They need equations people can read for safety inspection, parameter studies and planning motion paths.
  - *The gap between them:* Clean simulated runs, such as the Lorenz system, give back the exact equations. The Lorenz system is a classic chaotic test model. Real factory sensor data is harder. Noisy rate estimates, missing candidate terms and unmeasured outside controls easily add false terms to the fit.
- **Disproof Test:** how to prove it wrong. Add realistic sensor noise, or remove a needed nonlinear term from the candidate list. Suppose the fit then drops true terms or picks false ones, even while training error stays small. Then sparse recovery fails without cleaner rate estimates or a better list.
- **Source file and its SHA-256 fingerprint:** `ab9814673dc6f37f3bf0e6095499b1409b149fc6fca0945e8f50fb4d20d69e91` (`eigensteve-concepts-research` -> `analysis/deep/sindy.json`)

<!-- Speaker Notes: Sparse Symbolic & Equation Discovery from Noisy Measurements. First measure how fast each quantity changes over time. Then write a fixed list of simple candidate terms, and charge a penalty for every term you keep. Real physical rules tend to be short. So the penalty strips away noise and leaves the true rule. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: ab9814673dc6f37f (claims_allowed: false). -->

---

# Subtopic 2 of 3: Coordinate-Free Geometric Invariants in Physics & Scientific ML
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `gravity-light-course-concepts-research` | `claims_allowed: false`

- **What this is:** Curvature describes how a surface or a space bends. A coordinate-free invariant is a measurement that gives the same answer whatever grid of coordinates you use. This subtopic covers measuring curvature from inside a space, and building such measures into scientific AI models.
- **Why It Is a Problem:** Can you tell whether the space you live in is curved without stepping outside to look at it? Physics says yes. The question is what to measure.
- **When This Answer Flips:** In a tiny patch, the gap between two paths does not change, so the space looks flat. A uniform pull that moves everything alike also leaves the gap unchanged. The paths need enough distance or travel time for the gap to change.
- **What teams change:** Instead of tracking one path, or reading positions off an outside grid, teams measure two nearby paths. Each path goes as straight as the space allows. Such a path is called a geodesic. They then watch whether the gap between the two paths shrinks or grows.
- **Why the Mechanism Works:** A uniform pull, or a speeding-up frame of reference, shifts every nearby object together. In free fall, that effect vanishes. The changing gap between two separate free-fall paths does not vanish. It isolates true curvature, which no change of coordinates can remove.
- **The limit underneath (Information Limit):** This is an information limit. At a single point, or in a tiny patch, the space looks flat and hides its curvature. Measuring curvature needs a real distance between the paths, or long enough travel for the gap to change.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Differential geometry and general relativity measure curvature directly through geodesic deviation. The source writes it as `D^2 X / dt^2 = -K X`, where X is the gap and K is the curvature. Tidal acceleration is the stretching or squeezing pull between nearby free-falling objects. It does not depend on coordinates, and it can be observed without leaving the space.
  - *Research labs:* Scientific machine-learning and geometric deep-learning researchers build coordinate-free measures into learned physics simulators. They also build in measures of the separation between paths. Then models do not mistake an arbitrary coordinate grid for a real physical field.
  - *Companies:* Precision sensing systems rely on differences measured across a real distance, because a single point looks flat. Gravitational-wave detectors measure tiny changes in the distance between mirrors. Satellite gravity-gradient sensors and self-guided navigation systems also measure such differences.
  - *The gap between them:* Physics defines coordinate-free curvature cleanly through the Riemann tidal terms. Yet many scientific machine-learning pipelines still train on raw coordinate grids. These pipelines mix up a uniformly speeding-up frame with true curvature.
- **Disproof Test:** how to prove it wrong. On a curved sphere, two nearby straightest paths might keep a constant gap at every latitude. Or a uniform field might make side-by-side falling objects drift together. Either result would prove the geodesic-deviation measure of curvature wrong.
- **Source file and its SHA-256 fingerprint:** `21034f6b72b0935fec5d5319653bdd41da60093b737aa150ca965c88b812f4ed` (`gravity-light-course-concepts-research` -> `analysis/deep/curvature-geodesic-deviation.json`)

<!-- Speaker Notes: Coordinate-Free Geometric Invariants in Physics & Scientific ML. Send two paths side by side, each going straight ahead without turning. On a flat surface, the gap between them stays fixed. On a curved surface, the gap shrinks or grows by itself. That change measures the curve from inside. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 21034f6b72b0935f (claims_allowed: false). -->

---

# Subtopic 3 of 3: Topological Bookkeeping & Formal Invariant Verification
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `topology-geometry-course-concepts-research` | `claims_allowed: false`

- **What this is:** A topological invariant is a whole number fixed by a shape's overall form, such as whether it has holes. This subtopic uses such numbers as automatic checks. They can prove that some patterns are impossible before anyone searches for them.
- **Why It Is a Problem:** Give every point on a globe a smooth arrow, such as wind direction over the Earth. You can move a swirl of arrows around. But you can never cover the whole globe with no calm spot, where the arrow shrinks to nothing. This subtopic asks why, and how to use that fact.
- **When This Answer Flips:** On a donut-shaped surface, called a torus, the fixed count drops to zero. There a smooth pattern with no calm spot is possible. Also, the fixed count never tells you where on the globe a calm spot sits.
- **What teams change:** Teams used to search by brute force for a smooth flow with no defects over the whole surface. Now they keep whole-number counts around each isolated calm spot. Each count is a signed winding number: how many times the arrows turn around that spot. They add the counts and compare the sum with the surface's Euler characteristic, a number fixed by its shape.
- **Why the Mechanism Works:** Any smooth bending of the pattern keeps the total of the signed counts the same. So checking whether the Euler characteristic is nonzero settles the question at once. If it is nonzero, a pattern with no calm spot is impossible. No specific formula needs testing.
- **The limit underneath (Boundary Constraint):** This is a boundary limit. The closed overall shape fixes the sum of all local counts to one whole number. That number is 2 on a sphere and 0 on a torus. So when the number is nonzero, no local change can remove the last calm spot.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Algebraic and differential topology use whole-number conservation laws, such as the Poincare-Hopf theorem. These fix the total of local defect counts to the surface's Euler characteristic. That is 2 for a sphere and 0 for a torus. This gives exact proofs of impossibility that hold under any smooth bending.
  - *Research labs:* Formal-verification and AI-for-math groups pair symbolic provers with these counting checks. A symbolic prover is a program that checks proofs step by step. Programs that propose new conjectures must first meet the whole-number rules. This stops them from spending search computing on impossible constructions.
  - *Companies:* Mesh generation, graphics shading, fluid simulation and liquid-crystal modelling tools use defect counting as an automatic check. It catches singularities, points where the pattern breaks, that cannot exist physically. It also catches broken edge conditions, without inspecting every cell.
  - *The gap between them:* Overall topological counts give firm checks of impossibility and of total counts. But they never show where a defect sits. They also cannot check messy real measurements that break the ideal of a smooth field.
- **Disproof Test:** how to prove it wrong. Find a smooth arrow pattern on a closed sphere with no calm spots anywhere. Or find signed counts around all isolated calm spots that add to any number other than 2. Either result would prove the Poincare-Hopf counting law wrong.
- **Source file and its SHA-256 fingerprint:** `e7cdb820926e3bcd4aed4390abdd0b99aaad040990dc8b99b0070d5fdbcb526a` (`topology-geometry-course-concepts-research` -> `analysis/deep/poincare-hopf.json`)

<!-- Speaker Notes: Topological Bookkeeping & Formal Invariant Verification. Trace a small circle around each calm spot and count how many times the arrows turn. Add every such count across a closed shape, and the shape itself fixes the total. A sphere fixes that total at 2, so a pattern with no calm spot cannot exist. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: e7cdb820926e3bcd (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 3 subtopics in `scientific_discovery_and_structure_recovery` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `22bdcbe6939f3132248f463f`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `eigensteve-concepts-research` -> `analysis/deep/sindy.json` (fingerprint starts `ab9814673dc6f37f`)
  - `gravity-light-course-concepts-research` -> `analysis/deep/curvature-geodesic-deviation.json` (fingerprint starts `21034f6b72b0935f`)
  - `topology-geometry-course-concepts-research` -> `analysis/deep/poincare-hopf.json` (fingerprint starts `e7cdb820926e3bcd`)
- **The longer write-up of this topic:** `docs/whitepapers/scientific_discovery_and_structure_recovery.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
