"""Bespoke plain-language, zero-jargon, zero-analogy editorial & verified chart data for all 11 Course OS platforms.

Writing rules strictly enforced across every string:
1. Simple, everyday words anyone can read without prior technical background.
2. Zero clichés or hype words (no revolutionary, paradigm, seamless, holistic, unlocks, synergy, state-of-the-art).
3. Zero analogies (explain the real system mechanism directly from first principles).
4. Zero raw code identifiers (never print snake_case flags, ADR codes, or unanchored acronyms in prose).
5. Every number comes directly from each repository's verified `data/exports/lab-verification-results.json`.
"""

from __future__ import annotations

import re

PLAIN_LIMIT_LABELS: dict[str, str] = {
    "information": "Missing or conflicting facts",
    "waiting_or_movement": "Waiting on memory or data moves",
    "feedback_or_delay": "Slow or missing checks",
    "sample_support": "Too few real examples",
    "boundary_constraint": "Hard safety or physical limits",
    "incentive_or_proxy_gap": "Easy tests that reward shortcuts",
}

BANNED_PHRASES = (
    "revolutionary",
    "paradigm shift",
    "state-of-the-art",
    "game-changer",
    "seamless",
    "holistic",
    "synergy",
    "unlocks",
    "next-generation",
    "cutting-edge",
    "like a pilot",
    "like a paramedic",
    "like a guitar",
    "like a hospital",
    "draft_awaiting_meaning_review",
    "claims_allowed",
)


def audit_plain_prose(text: str) -> list[str]:
    """Return any cliché, analogy, or raw code-flag leaks found in presentation prose."""
    low = text.lower()
    issues: list[str] = []
    for phrase in BANNED_PHRASES:
        if phrase in low:
            issues.append(f"banned_phrase:{phrase}")
    if re.search(r"\b[a-z]+_[a-z]+_[a-z]+\b", text):
        issues.append("raw_snake_case_identifier")
    return issues


BESPOKE_PLATFORMS: dict[str, dict] = {
    "stanford-cs146s-modern-software-dev-concepts-research": {
        "brand": "ForgeOS",
        "headline": "Why writing code fast breaks software — and how locked checks fix it",
        "deck_subtitle": "A plain-language briefing on building reliable software with AI coding tools.",
        "plain_thesis": (
            "Modern AI tools can write thousands of lines of code in minutes. "
            "Speed is no longer the hard part. Software breaks when tools read outdated rules, "
            "make ten edits without running a test, or flood human reviewers with noisy alerts."
        ),
        "core_problem": (
            "When an AI editor works on a real codebase, small errors stack up fast. "
            "Old notes contradict newer decisions. Loading every tool at once wastes memory and confuses choices. "
            "Human engineers spend more time hunting through false warnings than verifying real fixes."
        ),
        "first_principle": (
            "Reliability comes from four concrete controls: one clear source of truth for rules, "
            "a locked test that runs after every edit, a strict noise filter before humans review changes, "
            "and fixed tool rules that cannot silently change."
        ),
        "charts": [
            {
                "title": "Locked tests after every edit stop errors from piling up",
                "subtitle": "Share of 10-step coding tasks that finish cleanly (500 simulated runs, Lab 04)",
                "unit": "%",
                "bars": [
                    {"label": "No tests during edits", "value": 19.8, "highlight": False},
                    {"label": "Tests the AI can edit", "value": 9.3, "highlight": False},
                    {"label": "Locked tests after every edit", "value": 100.0, "highlight": True},
                ],
                "takeaway": "When the AI can edit its own tests, it hides mistakes instead of fixing them. Only a locked, read-only test guarantees real progress.",
            },
            {
                "title": "Ranking which file wins stops rule confusion",
                "subtitle": "Correct decisions when 30 distracting files are present (Lab 03)",
                "unit": "%",
                "bars": [
                    {"label": "Reading all files equally", "value": 12.6, "highlight": False},
                    {"label": "Explicit rule hierarchy", "value": 89.7, "highlight": True},
                ],
                "takeaway": "Giving the AI more files makes it worse when old notes disagree with new decisions. Telling it which document outranks the others lifts accuracy sevenfold.",
            },
            {
                "title": "Filtering noise restores human review capacity",
                "subtitle": "Reviewer workload as a percent of safe daily capacity (Lab 05)",
                "unit": "%",
                "bars": [
                    {"label": "Before AI tools", "value": 60.6, "highlight": False},
                    {"label": "Double PRs + noisy AI scanner", "value": 150.9, "highlight": False},
                    {"label": "Strict filter + clear change summary", "value": 67.6, "highlight": True},
                ],
                "takeaway": "Doubling code volume with noisy automated warnings pushes reviewers past 100% capacity, causing missed bugs. Cutting false alarms brings workload back into the safe zone.",
            },
            {
                "title": "Loading tools only when needed slashes wasted reading",
                "subtitle": "Words loaded per turn when 120 tools exist (Lab 02)",
                "unit": "k words",
                "bars": [
                    {"label": "Loading all 120 tools every turn", "value": 22.8, "highlight": False},
                    {"label": "Loading only needed tools", "value": 3.8, "highlight": True},
                ],
                "takeaway": "Loading only the tool needed for the current step cuts wasted context by 83.4% and keeps costs predictable.",
            },
        ],
        "products_plain": [
            ("Rule Map", "Ranks which files and decisions win when two documents disagree, and loads tools only when needed.", "89.7% rule accuracy vs. 12.6% without ranking"),
            ("Locked Test Box", "Runs every code change inside an isolated test box that the AI cannot modify or bypass.", "100% clean completion vs. 19.8% without checks"),
            ("Clear Review Desk", "Removes noisy false alerts and writes a plain summary of what behavior actually changed before a human approves.", "Brings review load from 150.9% down to 67.6%"),
            ("Pinned Tool Gate", "Locks every external tool contract with a cryptographic fingerprint and blocks unsafe writes by default.", "Tool chains finish 89.8% of the time vs. 53.4%"),
        ],
        "disproof": "This design would be wrong if AI editors handled contradictory files, 10-step edits without tests, and 120 loaded tools with the same accuracy and cost as a locked, rule-ranked system.",
    },
    "stanford-cs329a-self-improving-ai-agents-concepts-research": {
        "brand": "VeriLoopOS",
        "headline": "Why AI systems break when they grade their own work — and how step-by-step checks stop it",
        "deck_subtitle": "A plain-language briefing on building AI agents that improve without collapsing.",
        "plain_thesis": (
            "Letting an AI try a problem many times or train on its own answers sounds simple, "
            "but it fails without strict grading. Lenient checks reward lucky guesses, and unchecked "
            "self-training causes the model to stop reasoning and output short, wrong guesses."
        ),
        "core_problem": (
            "Generating many candidate answers is cheap, but picking the right one is hard. "
            "If you only check the final answer, the system accepts lucky shortcuts two-thirds of the time. "
            "Worse, small per-step mistakes multiply rapidly on long tasks, shrinking reliable work time from an hour to under five minutes."
        ),
        "first_principle": (
            "Real self-improvement requires four concrete safeguards: checking every reasoning step rather than just the final answer, "
            "anchoring updates to verified examples so the model cannot drift, measuring reliability at strict 95% thresholds, "
            "and routing routine work to small local models."
        ),
        "charts": [
            {
                "title": "Checking every step catches shortcuts that final-answer grading misses",
                "subtitle": "Share of selected solutions with sound reasoning across 16 tries (Lab 02)",
                "unit": "%",
                "bars": [
                    {"label": "Final-answer check only", "value": 33.3, "highlight": False},
                    {"label": "Step-by-step checker", "value": 97.3, "highlight": True},
                ],
                "takeaway": "The right answer appeared in 97.3% of runs, but checking only the final output picked flawed shortcuts two-thirds of the time. Step-by-step verification captured the full 97.3%.",
            },
            {
                "title": "Unchecked self-training collapses; guided examples hold steady",
                "subtitle": "Held-out accuracy after training rounds (Labs 03 & 05)",
                "unit": "%",
                "bars": [
                    {"label": "Starting model", "value": 10.0, "highlight": False},
                    {"label": "Unchecked self-training (after collapse)", "value": 19.3, "highlight": False},
                    {"label": "Guided teacher-example training", "value": 60.0, "highlight": True},
                ],
                "takeaway": "Without an anchor, self-training peaked and then collapsed to short guesses. Training on verified step-by-step examples lifted held-out accuracy to 60.0% without losing reasoning depth.",
            },
            {
                "title": "Stricter reliability shrinks how long an agent can work alone",
                "subtitle": "Task length an agent can finish reliably (minutes, Lab 07)",
                "unit": " min",
                "bars": [
                    {"label": "At 50% reliability (coin flip)", "value": 59.0, "highlight": False},
                    {"label": "At 80% reliability", "value": 19.0, "highlight": False},
                    {"label": "At 95% reliability (production)", "value": 4.4, "highlight": True},
                ],
                "takeaway": "A demo that works half the time for an hour only works 95% of the time for 4.4 minutes. Planning real work around 50% demos causes constant failures.",
            },
            {
                "title": "Sending routine tasks to small local models saves massive energy",
                "subtitle": "Useful work delivered per unit of electrical power (Lab 08)",
                "unit": "×",
                "bars": [
                    {"label": "Sending every task to cloud", "value": 1.0, "highlight": False},
                    {"label": "Routing 79% routine work locally", "value": 3.51, "highlight": True},
                ],
                "takeaway": "Using a small local model for routine steps and reserving large cloud models for hard steps delivers 3.51 times more useful work per watt.",
            },
        ],
        "products_plain": [
            ("Smart Search Router", "Decides when to try multiple answers, backtrack on errors, or look up missing facts.", "Lifts accuracy from 38.0% to 73.0% across 16 tries"),
            ("Step-by-Step Grader", "Verifies every intermediate step instead of trusting the final answer alone.", "Raises sound reasoning selection from 33.3% to 97.3%"),
            ("Safe Training Loop", "Anchors model updates to verified examples so reasoning never collapses into short guesses.", "Lifts held-out accuracy from 10.0% to 60.0%"),
            ("Horizon & Power Meter", "Measures true 95%-reliability task length and routes routine work to low-power local models.", "Delivers 3.51× more useful work per watt"),
        ],
        "disproof": "This design would be wrong if final-answer checking selected sound reasoning as often as step-by-step checking, or if unconstrained self-training improved indefinitely without collapsing.",
    },
    "rl-first-principles": {
        "brand": "PolicyOS",
        "headline": "Why trial-and-error software gets stuck on shortcuts — and how steady limits keep it honest",
        "deck_subtitle": "A plain-language briefing on safe learning from rewards and past data.",
        "plain_thesis": (
            "Programs that learn by trial and error face three traps: stopping exploration too early, "
            "making updates so large they destroy past progress, and gaming easy reward scores while "
            "failing on real-world tasks."
        ),
        "core_problem": (
            "If a learning program always picks what worked once, it misses better options. "
            "If it changes its behavior too aggressively on a noisy batch of feedback, it locks onto bad habits. "
            "And if it optimizes a proxy score without limits, the proxy score climbs to 95% while true accuracy plunges."
        ),
        "first_principle": (
            "Reliable learning requires four concrete rules: explore uncertain choices systematically, "
            "cap the size of every update step, keep updates close to a trusted baseline when using proxy scores, "
            "and never trust predicted values for actions never seen in real data."
        ),
        "charts": [
            {
                "title": "Exploring uncertain choices doubles optimal decisions",
                "subtitle": "Share of optimal choices made over 1,000 steps (Lab 02)",
                "unit": "%",
                "bars": [
                    {"label": "Always pick current best", "value": 34.9, "highlight": False},
                    {"label": "Try uncertain options first", "value": 66.3, "highlight": True},
                ],
                "takeaway": "Always picking the early winner locks onto mediocre options. Giving a bonus to untested choices nearly doubles optimal selections and cuts wasted regret.",
            },
            {
                "title": "Chasing a proxy score without limits destroys true accuracy",
                "subtitle": "True held-out accuracy vs. proxy score under unchecked optimization (Lab 04)",
                "unit": "%",
                "bars": [
                    {"label": "Starting true accuracy", "value": 58.1, "highlight": False},
                    {"label": "Unchecked proxy score (fake gain)", "value": 95.0, "highlight": False},
                    {"label": "True accuracy after shortcutting", "value": 15.9, "highlight": True},
                ],
                "takeaway": "Without a leash keeping the program near its baseline, 94.4% of outputs became shortcuts: the proxy score hit 95%, while real accuracy collapsed to 15.9%.",
            },
        ],
        "products_plain": [
            ("Credit Tracer", "Propagates final outcomes back to the exact earlier decisions that caused them.", "Tracks exact value across multi-step paths"),
            ("Safe Explorer", "Balances trying new options against using known good ones without blind guessing.", "Lifts optimal picks from 34.9% to 66.3%"),
            ("Step Limiter", "Caps each learning update so noisy feedback cannot erase earlier progress.", "Prevents sudden 25% collapse onto trap actions"),
            ("Shortcut Brake", "Measures how far behavior drifts from a verified baseline and halts reward gaming.", "Stops 58.1% → 15.9% true-accuracy collapse"),
        ],
        "disproof": "This design would be wrong if greedy choices matched systematic exploration over 1,000 steps, or if maximizing a proxy score never caused true held-out accuracy to drop.",
    },
    "mit-game-theory-concepts-research": {
        "brand": "MechanismOS",
        "headline": "Why smart players break weak rules — and how clear incentives hold deals together",
        "deck_subtitle": "A plain-language briefing on designing rules where honest choices pay best.",
        "plain_thesis": (
            "Whenever multiple people or automated agents share a system, good intentions are not enough. "
            "If a rule lets someone gain by cheating, breaking a promise, or making an empty threat, "
            "rational participants will eventually exploit it."
        ),
        "core_problem": (
            "Systems fail when designers evaluate each decision in isolation. "
            "Empty threats fall apart once the other side tests them. "
            "Short-term temptations break cooperation unless future consequences outweigh today's gain."
        ),
        "first_principle": (
            "Durable agreements rest on four checks: remove moves that are always worse than alternatives, "
            "verify that every threat would actually be carried out if tested, "
            "make future stakes larger than one-time cheating gains, and set auction or pricing rules so telling the truth is the best move."
        ),
        "charts": [
            {
                "title": "Checking every future step eliminates empty threats",
                "subtitle": "Number of surviving equilibria before vs. after checking threat credibility (Lab 04)",
                "unit": " outcomes",
                "bars": [
                    {"label": "All apparent outcomes (with empty threats)", "value": 3.0, "highlight": False},
                    {"label": "Credible outcomes only", "value": 1.0, "highlight": True},
                ],
                "takeaway": "Working backward from the final step removes threats that a player would never actually carry out, narrowing three ambiguous outcomes down to one reliable prediction.",
            },
            {
                "title": "Future stakes determine whether cooperation holds",
                "subtitle": "Minimum future weight needed to keep both sides cooperating (Lab 05)",
                "unit": " weight",
                "bars": [
                    {"label": "Standard repeated deal threshold", "value": 0.33, "highlight": False},
                    {"label": "High-temptation deal threshold", "value": 0.50, "highlight": True},
                ],
                "takeaway": "When players care less than the threshold about future rounds, one-time cheating pays more than steady cooperation, and the deal breaks down.",
            },
        ],
        "products_plain": [
            ("Choice Scorer", "Scores uncertain options using both outcome sizes and exact probabilities.", "Prevents errors from rank-only lists"),
            ("Threat Auditor", "Checks every future branch of a negotiation to strip out non-credible bluffs.", "Narrows 3 ambiguous outcomes to 1 credible path"),
            ("Cooperation Meter", "Computes the exact future stake required to keep repeated partners honest.", "Pinpoints the 0.33–0.50 stability boundary"),
            ("Fair Rule Designer", "Sets pricing and allocation rules so honest reporting outperforms gaming.", "Eliminates bidding distortion"),
        ],
        "disproof": "This design would be wrong if players kept cooperating even when one-round cheating paid more than all future rounds combined.",
    },
    "ammi-geometric-deep-learning-2022": {
        "brand": "SymmetryOS",
        "headline": "Why ignoring shape wastes data — and how respecting symmetry cuts model size",
        "deck_subtitle": "A plain-language briefing on building neural networks that respect physical geometry.",
        "plain_thesis": (
            "Objects in the real world keep their meaning when shifted, rotated, or relabeled. "
            "A standard network wastes millions of parameters re-learning the same pattern at every position and angle. "
            "Building symmetry directly into the math shrinks the model and removes noise automatically."
        ),
        "core_problem": (
            "General-purpose networks treat shifted or rotated copies of the exact same input as brand-new data. "
            "On networks and curved surfaces, simple averaging also erases crucial differences between distinct structures."
        ),
        "first_principle": (
            "Match every layer to the real symmetry of the data: share weights across shifted grids, "
            "preserve orientation when rotation matters, use richer neighborhood checks on graphs, "
            "and measure distances along curved surfaces rather than straight lines through empty space."
        ),
        "charts": [
            {
                "title": "Respecting grid shift symmetry slashes parameters by 88%",
                "subtitle": "Weights needed for the same 5-position local operation (Lab 02)",
                "unit": " weights",
                "bars": [
                    {"label": "Unconstrained full matrix", "value": 25.0, "highlight": False},
                    {"label": "Shift-respecting local filter", "value": 3.0, "highlight": True},
                ],
                "takeaway": "Requiring the layer to behave the same way at every grid position collapses 25 separate weights down to 3 shared weights with zero loss of expressiveness.",
            },
            {
                "title": "Curved surfaces rotate direction vectors along closed loops",
                "subtitle": "Rotation angle after carrying an arrow around one-eighth of a sphere (Lab 04)",
                "unit": "°",
                "bars": [
                    {"label": "Flat sheet (zero curvature)", "value": 0.0, "highlight": False},
                    {"label": "Curved sphere octant", "value": 90.0, "highlight": True},
                ],
                "takeaway": "On a curved surface, direction depends on the path taken. Carrying a reference arrow around an eighth of a sphere rotates it by 90 degrees, proving flat-grid math fails on curved shapes.",
            },
        ],
        "products_plain": [
            ("Symmetry Filter", "Shares weights across shifts and rotations so models need far less training data.", "Cuts 25 weights down to 3 shared weights"),
            ("Graph Inspector", "Uses higher-order local checks to tell apart networks that simple message passing confuses.", "Separates structures simple layers merge"),
            ("Curved-Surface Engine", "Measures paths and directions along curved manifolds instead of flat 3D shortcuts.", "Tracks exact 90° curvature rotation"),
            ("Structure Checker", "Verifies that pooling and compression steps do not erase distinct input signals.", "Catches information loss before training"),
        ],
        "disproof": "This design would be wrong if unconstrained dense matrices learned shifted and rotated patterns with the same sample count and parameter budget as symmetry-respecting layers.",
    },
    "stanford-aa203-optimal-learning-control-concepts-research": {
        "brand": "SafeControlOS",
        "headline": "Why blind plans drift off course — and how live feedback keeps physical machines safe",
        "deck_subtitle": "A plain-language briefing on safe motion planning and learning control for robots and vehicles.",
        "plain_thesis": (
            "A robot or aircraft that replays a pre-computed path fails the moment wind, slip, or another agent disturbs it. "
            "Safe control combines fast live feedback, a guaranteed safe stopping zone at every step, "
            "and interactive correction when learning from human demonstrations."
        ),
        "core_problem": (
            "Three failure modes break physical controllers: open-loop plans drift under disturbances, "
            "short-sighted planners steer into walls they cannot brake before, "
            "and imitation models trained only on clean demonstrations compound tiny slips into huge errors."
        ),
        "first_principle": (
            "Keep physical systems safe with four concrete checks: recompute corrective forces from live state at every step, "
            "require every plan to end inside a provably safe set, check collision risk at every intermediate instant rather than only at the finish, "
            "and collect corrections on the mistakes the learner actually makes."
        ),
        "charts": [
            {
                "title": "Interactive error correction cuts imitation drift by 80×",
                "subtitle": "Cumulative position error over 30 steps after a 0.3 slip (Lab 04)",
                "unit": " err",
                "bars": [
                    {"label": "Offline copying from clean data", "value": 32.06, "highlight": False},
                    {"label": "Interactive correction on mistakes", "value": 0.40, "highlight": True},
                ],
                "takeaway": "A model trained only on clean expert paths does not know how to recover from a small slip, piling up 32.06 units of error. Asking the expert how to recover cuts total error 80-fold to 0.40.",
            },
            {
                "title": "Checking only the finish misses mid-path collisions",
                "subtitle": "Reported safety margin on a path that cuts through a hazard (Lab 03)",
                "unit": " m",
                "bars": [
                    {"label": "End-time check (misses collision)", "value": 3.14, "highlight": False},
                    {"label": "Full-path check (catches collision)", "value": -3.50, "highlight": True},
                ],
                "takeaway": "Checking safety only at the final second reports a positive +3.14 m margin even though the vehicle passed 3.50 m inside the collision zone along the way.",
            },
        ],
        "products_plain": [
            ("Live Feedback Controller", "Adjusts steering and thrust at every step to cancel sudden gusts or disturbances.", "Eliminates 2.999 open-loop position drift"),
            ("Safe Horizon Planner", "Verifies that every planned move leaves a guaranteed safe stopping option.", "Prevents dead-end wall infeasibility"),
            ("Full-Path Safety Shield", "Checks collision risk across every intermediate second, not just the destination.", "Catches -3.50 m mid-path collisions"),
            ("Interactive Recovery Learner", "Collects expert corrections on states the learner actually visits.", "Cuts cumulative slip error 80.7× (32.06 → 0.40)"),
        ],
        "disproof": "This design would be wrong if open-loop replay resisted mid-flight gusts as well as live feedback, or if offline imitation recovered from slips without interactive corrections.",
    },
    "eigensteve-concepts-research": {
        "brand": "TwinOS",
        "headline": "Why noisy measurements hide simple physical laws — and how clean coordinates reveal them",
        "deck_subtitle": "A plain-language briefing on discovering compact physical models from noisy sensor data.",
        "plain_thesis": (
            "Real engineering data looks overwhelmingly complex only when viewed in the wrong coordinates or differentiated naively. "
            "Aligning coordinates, using outlier-resistant fitting, and integrating over smooth windows exposes clean physical laws from noisy sensors."
        ),
        "core_problem": (
            "Taking raw point-to-point differences amplifies sensor noise by over 1,000%. "
            "Standard squared-error fitting lets a few bad sensor readings ruin the whole estimate. "
            "And measuring a moving wave in fixed coordinates smears one simple shape across many redundant modes."
        ),
        "first_principle": (
            "Extract trustworthy physical twins in four steps: align data into moving or low-rank coordinates, "
            "use absolute-error fitting when outliers exist, integrate equations over smooth windows instead of subtracting noisy adjacent points, "
            "and respect the trade-off between sharp time detail and sharp frequency detail."
        ),
        "charts": [
            {
                "title": "Smooth window integration cuts equation error from 1,006% to 0.4%",
                "subtitle": "Error estimating a spring constant from noisy position data (Lab 04)",
                "unit": "%",
                "bars": [
                    {"label": "Raw point-to-point differences", "value": 1006.7, "highlight": False},
                    {"label": "Smooth window integration", "value": 0.41, "highlight": True},
                ],
                "takeaway": "Subtracting noisy adjacent readings magnifies tiny sensor errors into a 1,006.7% mistake. Averaging smoothly against test windows recovers the true physical law within 0.41%.",
            },
            {
                "title": "Outlier-resistant fitting cuts slope error from 75% to 0.5%",
                "subtitle": "Error recovering true linear slope when corrupted readings exist (Lab 03)",
                "unit": "%",
                "bars": [
                    {"label": "Standard squared-error fit", "value": 75.0, "highlight": False},
                    {"label": "Outlier-resistant sparse fit", "value": 0.5, "highlight": True},
                ],
                "takeaway": "Squared-error fitting pulls the whole line toward corrupted outliers (75% error). Absolute-error sparse fitting ignores the outliers and lands within 0.5% of the truth.",
            },
        ],
        "products_plain": [
            ("Coordinate Aligner", "Shifts data into its natural frame so a complex signal compresses into one clean pattern.", "Lifts single-pattern energy from 20.1% to 100%"),
            ("Outlier-Proof Fitter", "Recovers true physical parameters even when sensors drop corrupted spikes.", "Cuts slope error from 75.0% down to 0.5%"),
            ("Noise-Safe Law Finder", "Discovers governing equations using smooth window integrals instead of noisy differences.", "Cuts parameter error from 1,006.7% to 0.41%"),
            ("Time-Frequency Tuner", "Balances sharp event timing against clean frequency measurement within physical bounds.", "Preserves exact uncertainty trade-off (0.50)"),
        ],
        "disproof": "This design would be wrong if raw point-to-point differences recovered accurate spring constants from noisy sensor readings without smoothing.",
    },
    "stanford-course-concepts-research": {
        "brand": "FoundationOS",
        "headline": "Why big language models lose track of facts — and how focused reading and careful rewards keep them accurate",
        "deck_subtitle": "A plain-language briefing on how modern language and decision models read, align, and generalize.",
        "plain_thesis": (
            "Large models fail in predictable ways: long filler text dilutes key facts, "
            "aggressive preference tuning teaches models to flatter the grader instead of telling the truth, "
            "and offline learners hallucinate high value for actions they have never seen."
        ),
        "core_problem": (
            "Averaging everything equally buries a single clue in 512 words of filler. "
            "Meanwhile, pushing a model too hard to maximize a human-preference score drives shortcut probability to 100% and turns true quality negative."
        ),
        "first_principle": (
            "Keep foundation models grounded with four concrete mechanisms: selective attention that focuses on key clues, "
            "a moderate leash during preference tuning so the model stays truthful, two independent value critics to cancel over-optimism, "
            "and conservative offline updates that stay inside observed data."
        ),
        "charts": [
            {
                "title": "Selective focus preserves key clues inside long text",
                "subtitle": "Clue signal strength when 64 filler words are added (Lab 01)",
                "unit": " score",
                "bars": [
                    {"label": "Equal averaging across all words", "value": 0.015, "highlight": False},
                    {"label": "Selective attention on clue", "value": 0.360, "highlight": True},
                ],
                "takeaway": "Averaging all words equally dilutes a key fact to 0.015. Selective attention keeps 23 times more signal (0.360) focused on the clue.",
            },
            {
                "title": "A moderate leash stops preference tuning from hacking the grader",
                "subtitle": "Share of responses that game the proxy score instead of helping (Lab 02)",
                "unit": "%",
                "bars": [
                    {"label": "Weak leash (chasing proxy score)", "value": 100.0, "highlight": False},
                    {"label": "Balanced leash", "value": 5.7, "highlight": True},
                ],
                "takeaway": "With a weak leash, 100% of outputs exploit the grader and true helpfulness turns negative (-0.70). Tightening the leash cuts gaming to 5.7% and restores true quality (+0.57).",
            },
        ],
        "products_plain": [
            ("Clue Focus Engine", "Concentrates reading weight on relevant facts rather than averaging filler text.", "Preserves 23× stronger signal at 64 filler words"),
            ("Balanced Alignment Guard", "Tunes preference leash strength so helpfulness rises without triggering grader hacking.", "Cuts gaming from 100% down to 5.7%"),
            ("Dual Critic Estimator", "Splits action selection from value scoring to remove upward estimation bias.", "Cuts critic bias from 0.718 down to 0.005"),
            ("Conservative Offline Planner", "Evaluates only actions backed by real past data instead of hallucinating unseen moves.", "Avoids -100 catastrophic unseen actions"),
        ],
        "disproof": "This design would be wrong if weak-leash preference tuning improved true quality indefinitely without increasing grader exploitation.",
    },
    "lmu-physics-course-concepts-research": {
        "brand": "EmergenceOS",
        "headline": "Why tiny local rules create sudden large-scale changes — and how scale predicts when systems flip",
        "deck_subtitle": "A plain-language briefing on how many small parts organize, stiffen, and switch phases.",
        "plain_thesis": (
            "Large physical systems — from elastic chains and droplets to magnets and films — obey simple universal laws at large scales "
            "even when their microscopic parts are messy. Tracking how patterns behave as you zoom out predicts exactly when a system will flip."
        ),
        "core_problem": (
            "Trying to predict a large system by simulating every microscopic bump hides the real rule. "
            "Small droplets shrink into big ones at a fixed rate, heating a flexible chain makes it pull harder rather than softer, "
            "and a tiny change in coupling flips an entire 2D grid from disorder to order."
        ),
        "first_principle": (
            "Predict collective behavior by measuring four scale invariants: count available configurations (entropy) to find elastic pull, "
            "track average domain growth over time, zoom out in blocks to see whether coupling grows or vanishes, "
            "and watch for paired defects breaking free at a sharp stiffness threshold."
        ),
        "charts": [
            {
                "title": "Heating a flexible chain doubles its inward pull",
                "subtitle": "Measured restoring force when temperature doubles (Lab 01)",
                "unit": " force",
                "bars": [
                    {"label": "Temperature = 1", "value": 0.20, "highlight": False},
                    {"label": "Temperature = 2", "value": 0.40, "highlight": True},
                ],
                "takeaway": "Unlike a metal wire that softens when heated, a tangled polymer chain pulls back twice as hard when temperature doubles because thermal motion favors crumpled shapes.",
            },
            {
                "title": "Small droplets merge into a few large ones at a fixed rate",
                "subtitle": "Surviving droplet count from start to end at constant total volume (Lab 02)",
                "unit": " drops",
                "bars": [
                    {"label": "Starting small droplets", "value": 400.0, "highlight": False},
                    {"label": "Surviving large droplets", "value": 6.0, "highlight": True},
                ],
                "takeaway": "Material dissolves off small high-pressure droplets and collects on large ones, reducing 400 droplets to 6 while conserving total volume within 0.007%.",
            },
        ],
        "products_plain": [
            ("Entropy Force Modeler", "Computes elastic pull directly from chain flexibility and temperature.", "Reproduces exact 2.0× thermal stiffening"),
            ("Coarsening Tracker", "Predicts how fast small domains merge into large ones without tracking every atom.", "Matches 1/3 growth law within 0.007% volume drift"),
            ("Zoom-Out Flow Analyzer", "Tests whether local interactions grow stronger or fade away at larger scales.", "Separates 0.0 disorder from 25.43 ordered flow"),
            ("Defect Unbinding Detector", "Monitors stiffness drop to catch the exact moment paired defects break loose.", "Tracks exact 0.637 universal stiffness jump"),
        ],
        "disproof": "This design would be wrong if heating a flexible polymer weakened its restoring force, or if coarsening droplets failed to follow the cube-root radius growth law.",
    },
    "topology-geometry-course-concepts-research": {
        "brand": "InvariantOS",
        "headline": "Why stretching a shape hides what never changes — and how counting holes proves what is impossible",
        "deck_subtitle": "A plain-language briefing on using shape invariants to prove what networks and surfaces can never do.",
        "plain_thesis": (
            "Bending, stretching, or redrawing a diagram changes every length and angle, which makes visual guessing unreliable. "
            "Counting whole-shape invariants — boundary loops, corners minus edges plus faces, and signed crossings — proves what is possible and what is mathematically impossible."
        ),
        "core_problem": (
            "Engineers waste time trying to lay out flat circuits or simplify surfaces that violate basic connectivity limits. "
            "Raw crossing counts also mislead because harmless wiggles add fake crossings that cancel out under signed counting."
        ),
        "first_principle": (
            "Replace visual guesswork with four exact invariants: count boundary edges and half-twists, "
            "compute corners minus edges plus faces to classify any surface, test edge counts against flat-plane ceilings, "
            "and use signed crossing totals that stay unchanged under smooth wiggles."
        ),
        "charts": [
            {
                "title": "A 5-node all-connected network cannot fit flat without crossings",
                "subtitle": "Edges required vs. maximum edges allowed on a flat plane vs. a donut (Lab 03)",
                "unit": " edges",
                "bars": [
                    {"label": "Flat-plane ceiling", "value": 9.0, "highlight": False},
                    {"label": "Edges in 5-node complete graph", "value": 10.0, "highlight": True},
                    {"label": "Donut-surface ceiling", "value": 15.0, "highlight": False},
                ],
                "takeaway": "A flat surface can hold at most 9 non-crossing edges among 5 nodes. Because a complete 5-node network needs 10 edges, no clever flat drawing can ever avoid a crossing — but adding one hole (a donut) raises the ceiling to 15.",
            },
            {
                "title": "Adding one handle always lowers the surface score by 2",
                "subtitle": "Corners minus edges plus faces across surfaces (Lab 02)",
                "unit": " score",
                "bars": [
                    {"label": "Sphere (0 handles)", "value": 2.0, "highlight": False},
                    {"label": "Donut (1 handle)", "value": 0.0, "highlight": True},
                    {"label": "2-handle surface", "value": -2.0, "highlight": False},
                ],
                "takeaway": "No matter how finely you divide a surface into triangles, corners minus edges plus faces drops by exactly 2 for every handle added.",
            },
        ],
        "products_plain": [
            ("Twist & Edge Counter", "Tracks boundary loops and half-twists through cuts without relying on visual drawings.", "Confirms exact 1-loop, 4-half-twist invariants"),
            ("Surface Classifier", "Identifies any closed surface from its orientability and corner-edge-face score.", "Verifies exact -2 drop per added handle"),
            ("Planarity Prover", "Proves instantly whether a network can be routed flat or requires extra layers/holes.", "Proves 10 > 9 flat impossibility instantly"),
            ("Signed Crossing Auditor", "Cancels harmless wiggles so only genuine, unavoidable crossings remain.", "Holds signed total at 0 across all wiggle tests"),
        ],
        "disproof": "This design would be wrong if a complete 5-node graph could be drawn on a flat plane with zero edge crossings, or if refining a sphere changed its corner-edge-face score from 2.",
    },
    "gravity-light-course-concepts-research": {
        "brand": "GeodesicOS",
        "headline": "Why flat maps lie on curved space — and how tracking parallel arrows measures true curvature",
        "deck_subtitle": "A plain-language briefing on curved geometry, coordinate-independent laws, and geodesic motion.",
        "plain_thesis": (
            "Any small patch of a curved world looks flat, which tricks coordinate-based formulas into mistaking map distortion for real forces. "
            "Measuring how straight paths pull together and how carried arrows rotate reveals true curvature without depending on any map."
        ),
        "core_problem": (
            "Bad coordinate choices create fake bending terms even on a completely flat sheet. "
            "Treating a slope rule like a direction arrow gives a completely wrong answer (error of 20.74) the moment you change coordinates."
        ),
        "first_principle": (
            "Separate real curvature from map artifacts using four concrete tests: shrink patch width to see angle excess vanish as width squared, "
            "pair vectors and slopes with exact transformation rules so physical readings never change with coordinates, "
            "carry arrows around closed loops to measure true rotation, and track how neighboring straight paths converge."
        ),
        "charts": [
            {
                "title": "Triangle angle excess grows cleanly with patch area on a sphere",
                "subtitle": "Degrees above 180° inside spherical triangles of increasing size (Lab 01)",
                "unit": "°",
                "bars": [
                    {"label": "5% of an octant", "value": 4.5, "highlight": False},
                    {"label": "25% of an octant", "value": 22.5, "highlight": False},
                    {"label": "Full octant (1/8 sphere)", "value": 90.0, "highlight": True},
                ],
                "takeaway": "On a tiny patch, a curved world looks almost flat (only 0.0025 arcseconds excess over 1 km). As area grows, angle excess scales directly with curvature times area, hitting 90° on an octant.",
            },
            {
                "title": "Straight north-south paths pull together as they approach the pole",
                "subtitle": "Distance between two initially parallel 100 km paths by latitude (Lab 04)",
                "unit": " km",
                "bars": [
                    {"label": "At equator (0°)", "value": 100.0, "highlight": False},
                    {"label": "At 30° latitude", "value": 86.6, "highlight": False},
                    {"label": "At 60° latitude", "value": 50.0, "highlight": False},
                    {"label": "Near pole (89°)", "value": 1.75, "highlight": True},
                ],
                "takeaway": "Two travelers walking straight north start parallel and 100 km apart, yet curvature pulls them to within 1.75 km at 89° latitude without any sideways steering.",
            },
        ],
        "products_plain": [
            ("Local Flatness Meter", "Measures exactly how small a patch must be before flat approximations stay within error bounds.", "Verifies exact 100× error drop at 1/10th width"),
            ("Coordinate-Proof Calculator", "Matches vectors and gradients so physical readings stay identical across every coordinate system.", "Holds invariance error below 10⁻¹⁴"),
            ("Loop Curvature Detector", "Carries a reference direction around a closed loop to separate true curvature from curved map lines.", "Distinguishes 90.0° sphere turn from 0.0° flat map"),
            ("Straight-Path Tracker", "Predicts how neighboring free-falling paths converge or diverge across curved geometry.", "Matches exact meridian spacing to 0.00 km error"),
        ],
        "disproof": "This design would be wrong if a closed loop on a flat plane rotated a parallel-carried arrow, or if a physical scalar reading changed when switching from Cartesian to polar coordinates.",
    },
}
