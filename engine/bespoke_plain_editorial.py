"""Bespoke zero-assumed-knowledge, zero-jargon, zero-analogy editorial & verified chart data for all 11 Course OS platforms.

Writing rules strictly enforced across every string:
1. Start from zero: assume the reader has never written code, trained an AI, or studied higher math.
2. Simple, everyday words only — no unexplained acronyms or insider terms (no PR, MCP, OAuth, SAST,
   KL, PRM, RL, KV, LLM, API, JSON, HTTP, held-out, tokens, manifolds, entropy, parameters, equilibria).
3. Zero clichés or hype words (no revolutionary, paradigm, seamless, holistic, unlocks, synergy, state-of-the-art).
4. Zero analogies (explain what the real system actually does directly from first principles).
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
    "like a kitchen",
    "draft_awaiting_meaning_review",
    "claims_allowed",
    "held-out",
    "cryptographic fingerprint",
    "manifolds",
    "equilibria",
    "meridian",
    "cartesian",
    "octant",
    "entropy",
    "parameters",
    "tokens",
    "token",
)

BANNED_ACRONYM_RE = re.compile(
    r"\b(?:PR|PRs|MCP|OAuth|SAST|KL|PRM|RL|KV|LLM|API|JSON|HTTP|CPU|GPU|ADR|ORM|BFS|SVD|MPC|BRS|BRT)\b"
)


def audit_plain_prose(text: str) -> list[str]:
    """Fail if any cliché, analogy, raw code flag, or unexplained technical acronym leaks into public prose."""
    low = text.lower()
    issues: list[str] = []
    for phrase in BANNED_PHRASES:
        if phrase in low:
            issues.append(f"banned_phrase:{phrase}")
    for m in BANNED_ACRONYM_RE.findall(text):
        issues.append(f"unexplained_acronym:{m}")
    if re.search(r"\b[a-z]+_[a-z]+_[a-z]+\b", text):
        issues.append("raw_snake_case_identifier")
    return sorted(set(issues))


BESPOKE_PLATFORMS: dict[str, dict] = {
    "stanford-cs146s-modern-software-dev-concepts-research": {
        "brand": "ForgeOS",
        "headline": "Why writing code fast breaks software — and how locked checks fix it",
        "deck_subtitle": "A plain-language guide to building reliable software with AI coding assistants.",
        "start_from_zero": (
            "Software is a collection of written instructions stored in folders of text files. "
            "An AI coding assistant reads those files, suggests edits, and runs small programs to check its work. "
            "The hard part is no longer writing new lines quickly — it is making sure the changes follow current rules and actually work."
        ),
        "plain_thesis": (
            "Modern AI tools can write thousands of lines of code in minutes. "
            "Speed is no longer the bottleneck. Software breaks when tools read outdated rules, "
            "make ten edits without running a check, or flood human reviewers with noisy alerts."
        ),
        "core_problem": (
            "When an AI editor works on a real project, small errors stack up fast. "
            "Old notes contradict newer decisions. Loading every helper tool at once wastes working memory and confuses choices. "
            "Human engineers spend more time hunting through false warnings than verifying real fixes."
        ),
        "first_principle": (
            "Reliability comes from four concrete controls: one clear ranking of which rule file wins, "
            "a locked test that runs after every edit, a strict noise filter before humans review changes, "
            "and fixed tool contracts that cannot silently change."
        ),
        "charts": [
            {
                "title": "Locked tests after every edit stop errors from piling up",
                "subtitle": "Share of 10-step coding tasks that finish cleanly (500 test runs, Lab 04)",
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
                    {"label": "Clear rule ranking", "value": 89.7, "highlight": True},
                ],
                "takeaway": "Giving the AI more files makes it worse when old notes disagree with new decisions. Telling it which document outranks the others lifts accuracy sevenfold.",
            },
            {
                "title": "Filtering noise restores human review capacity",
                "subtitle": "Reviewer workload as a percent of safe daily capacity (Lab 05)",
                "unit": "%",
                "bars": [
                    {"label": "Before AI tools", "value": 60.6, "highlight": False},
                    {"label": "Double change bundles + noisy AI scanner", "value": 150.9, "highlight": False},
                    {"label": "Strict filter + clear change summary", "value": 67.6, "highlight": True},
                ],
                "takeaway": "Doubling code volume with noisy automated warnings pushes reviewers past 100% capacity, causing missed bugs. Cutting false alarms brings workload back into the safe zone.",
            },
            {
                "title": "Loading tools only when needed slashes wasted reading",
                "subtitle": "Word-pieces loaded per turn when 120 tools exist (Lab 02)",
                "unit": "k",
                "bars": [
                    {"label": "Loading all 120 tools every turn", "value": 22.8, "highlight": False},
                    {"label": "Loading only needed tools", "value": 3.8, "highlight": True},
                ],
                "takeaway": "Loading only the tool needed for the current step cuts wasted reading by 83.4% and keeps costs predictable.",
            },
        ],
        "products_plain": [
            ("Rule Map", "Ranks which files and decisions win when two documents disagree, and loads tools only when needed.", "89.7% rule accuracy vs. 12.6% without ranking"),
            ("Locked Test Box", "Runs every code change inside an isolated test box that the AI cannot modify or bypass.", "100% clean completion vs. 19.8% without checks"),
            ("Clear Review Desk", "Removes noisy false alerts and writes a plain summary of what behavior actually changed before a human approves.", "Brings review load from 150.9% down to 67.6%"),
            ("Pinned Tool Gate", "Locks every external tool connection with a fixed digital seal and blocks unsafe writes by default.", "Tool chains finish 89.8% of the time vs. 53.4%"),
        ],
        "disproof": "This design would be wrong if AI editors handled contradictory files, 10-step edits without tests, and 120 loaded tools with the same accuracy and cost as a locked, rule-ranked system.",
    },
    "stanford-cs329a-self-improving-ai-agents-concepts-research": {
        "brand": "VeriLoopOS",
        "headline": "Why AI systems break when they grade their own work — and how step-by-step checks stop it",
        "deck_subtitle": "A plain-language guide to building AI agents that improve without collapsing.",
        "start_from_zero": (
            "An AI agent is a computer program that solves multi-step tasks by thinking through options, using tools, and checking results. "
            "Teams try to make these agents smarter by letting them try a problem many times or learn from their own past answers. "
            "Without strict checks, those self-improvement loops reward lucky guesses and make the agent worse over time."
        ),
        "plain_thesis": (
            "Letting an AI try a problem many times or train on its own answers sounds simple, "
            "but it fails without strict grading. Lenient checks reward lucky guesses, and unchecked "
            "self-training causes the system to stop reasoning and output short, wrong guesses."
        ),
        "core_problem": (
            "Generating many candidate answers is cheap, but picking the right one is hard. "
            "If you only check the final answer, the system accepts lucky shortcuts two-thirds of the time. "
            "Worse, small per-step mistakes multiply rapidly on long tasks, shrinking reliable work time from an hour to under five minutes."
        ),
        "first_principle": (
            "Real self-improvement requires four concrete safeguards: checking every reasoning step rather than just the final answer, "
            "anchoring updates to verified examples so the system cannot drift, measuring reliability at strict 95% thresholds, "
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
                "subtitle": "Accuracy on brand-new test questions after training rounds (Labs 03 & 05)",
                "unit": "%",
                "bars": [
                    {"label": "Starting system", "value": 10.0, "highlight": False},
                    {"label": "Unchecked self-training (after collapse)", "value": 19.3, "highlight": False},
                    {"label": "Guided teacher-example training", "value": 60.0, "highlight": True},
                ],
                "takeaway": "Without an anchor, self-training peaked and then collapsed to short guesses. Training on verified step-by-step examples lifted accuracy on new questions to 60.0% without losing reasoning depth.",
            },
            {
                "title": "Stricter reliability shrinks how long an agent can work alone",
                "subtitle": "Task length an agent can finish reliably (minutes, Lab 07)",
                "unit": " min",
                "bars": [
                    {"label": "At 50% reliability (coin flip)", "value": 59.0, "highlight": False},
                    {"label": "At 80% reliability", "value": 19.0, "highlight": False},
                    {"label": "At 95% reliability (real work)", "value": 4.4, "highlight": True},
                ],
                "takeaway": "A demo that works half the time for an hour only works 95% of the time for 4.4 minutes. Planning real work around 50% demos causes constant failures.",
            },
            {
                "title": "Sending routine tasks to small local models saves massive energy",
                "subtitle": "Useful work delivered per unit of electrical power (Lab 08)",
                "unit": "×",
                "bars": [
                    {"label": "Sending every task to large cloud servers", "value": 1.0, "highlight": False},
                    {"label": "Routing 79% routine work locally", "value": 3.51, "highlight": True},
                ],
                "takeaway": "Using a small local model for routine steps and reserving large cloud models for hard steps delivers 3.51 times more useful work per watt.",
            },
        ],
        "products_plain": [
            ("Smart Search Router", "Decides when to try multiple answers, backtrack on errors, or look up missing facts.", "Lifts accuracy from 38.0% to 73.0% across 16 tries"),
            ("Step-by-Step Grader", "Verifies every intermediate step instead of trusting the final answer alone.", "Raises sound reasoning selection from 33.3% to 97.3%"),
            ("Safe Training Loop", "Anchors updates to verified examples so reasoning never collapses into short guesses.", "Lifts score on new questions from 10.0% to 60.0%"),
            ("Horizon & Power Meter", "Measures true 95%-reliability task length and routes routine work to low-power local models.", "Delivers 3.51× more useful work per watt"),
        ],
        "disproof": "This design would be wrong if final-answer checking selected sound reasoning as often as step-by-step checking, or if unconstrained self-training improved indefinitely without collapsing.",
    },
    "rl-first-principles": {
        "brand": "PolicyOS",
        "headline": "Why trial-and-error software gets stuck on shortcuts — and how steady limits keep it honest",
        "deck_subtitle": "A plain-language guide to safe learning from rewards and past data.",
        "start_from_zero": (
            "Trial-and-error learning teaches a computer by giving it a score after it tries an action, instead of handing it the right answer up front. "
            "It works well when feedback is clear, but small flaws in how scores are calculated cause the computer to lock onto bad habits or game the score."
        ),
        "plain_thesis": (
            "Programs that learn by trial and error face three traps: stopping exploration too early, "
            "making updates so large they destroy past progress, and gaming easy reward scores while "
            "failing on real-world tasks."
        ),
        "core_problem": (
            "If a learning program always picks what worked once, it misses better options. "
            "If it changes its behavior too aggressively on a noisy batch of feedback, it locks onto bad habits. "
            "And if it chases an easy proxy score without limits, the proxy score climbs to 95% while real accuracy plunges."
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
                "subtitle": "True test accuracy vs. proxy score under unchecked optimization (Lab 04)",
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
            ("Credit Tracer", "Traces final outcomes back to the exact earlier decisions that caused them.", "Tracks exact value across multi-step paths"),
            ("Safe Explorer", "Balances trying new options against using known good ones without blind guessing.", "Lifts optimal picks from 34.9% to 66.3%"),
            ("Step Limiter", "Caps each learning update so noisy feedback cannot erase earlier progress.", "Prevents sudden 25% collapse onto trap actions"),
            ("Shortcut Brake", "Measures how far behavior drifts from a verified baseline and halts score gaming.", "Stops 58.1% → 15.9% true-accuracy collapse"),
        ],
        "disproof": "This design would be wrong if greedy choices matched systematic exploration over 1,000 steps, or if maximizing a proxy score never caused real test accuracy to drop.",
    },
    "mit-game-theory-concepts-research": {
        "brand": "MechanismOS",
        "headline": "Why smart players break weak rules — and how clear incentives hold deals together",
        "deck_subtitle": "A plain-language guide to designing rules where honest choices pay best.",
        "start_from_zero": (
            "Whenever two or more people, companies, or automated agents interact, each side's best move depends on what the others do. "
            "Strategic rule design studies how to set prices, contracts, and penalties so every side naturally chooses the honest, cooperative outcome."
        ),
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
                "subtitle": "Number of surviving outcomes before vs. after checking threat credibility (Lab 04)",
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
        "deck_subtitle": "A plain-language guide to building learning systems that respect real-world geometry.",
        "start_from_zero": (
            "A photo of a cat is still a cat if you slide it to the left, and a molecule has the same chemistry if you rotate it in space. "
            "Ordinary learning systems ignore these symmetries and waste huge amounts of data re-learning the same pattern at every position and angle."
        ),
        "plain_thesis": (
            "Objects in the real world keep their meaning when shifted, rotated, or relabeled. "
            "A standard network wastes millions of weights re-learning the same pattern at every position and angle. "
            "Building symmetry directly into the math shrinks the system and removes noise automatically."
        ),
        "core_problem": (
            "General-purpose networks treat shifted or rotated copies of the exact same input as brand-new data. "
            "On linked networks and curved surfaces, simple averaging also erases crucial differences between distinct structures."
        ),
        "first_principle": (
            "Match every layer to the real symmetry of the data: share weights across shifted grids, "
            "preserve orientation when rotation matters, use richer neighborhood checks on linked networks, "
            "and measure distances along curved surfaces rather than straight lines through empty space."
        ),
        "charts": [
            {
                "title": "Respecting grid shift symmetry slashes model weights by 88%",
                "subtitle": "Weights needed for the same 5-position local operation (Lab 02)",
                "unit": " weights",
                "bars": [
                    {"label": "Unconstrained full table", "value": 25.0, "highlight": False},
                    {"label": "Shift-respecting local filter", "value": 3.0, "highlight": True},
                ],
                "takeaway": "Requiring the layer to behave the same way at every grid position collapses 25 separate weights down to 3 shared weights with zero loss of accuracy.",
            },
            {
                "title": "Curved surfaces rotate direction arrows along closed loops",
                "subtitle": "Rotation angle after carrying an arrow around one-eighth of a sphere (Lab 04)",
                "unit": "°",
                "bars": [
                    {"label": "Flat sheet (zero curvature)", "value": 0.0, "highlight": False},
                    {"label": "Curved sphere triangle", "value": 90.0, "highlight": True},
                ],
                "takeaway": "On a curved surface, direction depends on the path taken. Carrying a reference arrow around one-eighth of a sphere rotates it by 90 degrees, proving flat-grid math fails on curved shapes.",
            },
        ],
        "products_plain": [
            ("Symmetry Filter", "Shares weights across shifts and rotations so models need far less training data.", "Cuts 25 weights down to 3 shared weights"),
            ("Network Inspector", "Uses richer local checks to tell apart linked networks that simple averaging confuses.", "Separates structures simple layers merge"),
            ("Curved-Surface Engine", "Measures paths and directions along curved shapes instead of flat shortcuts.", "Tracks exact 90° curvature rotation"),
            ("Structure Checker", "Verifies that compression steps do not erase distinct input signals.", "Catches information loss before training"),
        ],
        "disproof": "This design would be wrong if unconstrained dense tables learned shifted and rotated patterns with the same sample count and size budget as symmetry-respecting layers.",
    },
    "stanford-aa203-optimal-learning-control-concepts-research": {
        "brand": "SafeControlOS",
        "headline": "Why blind plans drift off course — and how live feedback keeps physical machines safe",
        "deck_subtitle": "A plain-language guide to safe motion planning and control for robots and vehicles.",
        "start_from_zero": (
            "Controlling a drone, robot arm, or self-driving car means choosing steering and thrust many times per second while obeying physical limits. "
            "A plan that looks perfect on paper fails immediately when wind blows, a wheel slips, or another vehicle moves unexpectedly."
        ),
        "plain_thesis": (
            "A robot or aircraft that replays a pre-computed path fails the moment wind, slip, or another agent disturbs it. "
            "Safe control combines fast live feedback, a guaranteed safe stopping zone at every step, "
            "and interactive correction when learning from human demonstrations."
        ),
        "core_problem": (
            "Three failure modes break physical controllers: pre-recorded plans drift under disturbances, "
            "short-sighted planners steer into walls they cannot brake before, "
            "and copying models trained only on clean demonstrations turn tiny slips into huge errors."
        ),
        "first_principle": (
            "Keep physical systems safe with four concrete checks: recompute corrective forces from live position at every step, "
            "require every plan to end inside a provably safe zone, check collision risk at every intermediate instant rather than only at the finish, "
            "and collect corrections on the mistakes the learner actually makes."
        ),
        "charts": [
            {
                "title": "Interactive error correction cuts imitation drift by 80×",
                "subtitle": "Total position error over 30 steps after a small 0.3 slip (Lab 04)",
                "unit": " err",
                "bars": [
                    {"label": "Offline copying from clean data", "value": 32.06, "highlight": False},
                    {"label": "Interactive correction on mistakes", "value": 0.40, "highlight": True},
                ],
                "takeaway": "A system trained only on clean expert paths does not know how to recover from a small slip, piling up 32.06 units of error. Asking the expert how to recover cuts total error 80-fold to 0.40.",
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
            ("Safe Horizon Planner", "Verifies that every planned move leaves a guaranteed safe stopping option.", "Prevents dead-end wall collisions"),
            ("Full-Path Safety Shield", "Checks collision risk across every intermediate second, not just the destination.", "Catches -3.50 m mid-path collisions"),
            ("Interactive Recovery Learner", "Collects expert corrections on situations the learner actually encounters.", "Cuts total slip error 80.7× (32.06 → 0.40)"),
        ],
        "disproof": "This design would be wrong if pre-recorded replay resisted mid-flight gusts as well as live feedback, or if offline copying recovered from slips without interactive corrections.",
    },
    "eigensteve-concepts-research": {
        "brand": "TwinOS",
        "headline": "Why noisy measurements hide simple physical laws — and how clean coordinates reveal them",
        "deck_subtitle": "A plain-language guide to discovering compact physical models from noisy sensors.",
        "start_from_zero": (
            "Engineers often try to understand a machine, fluid, or structure by recording sensor measurements over time. "
            "Real sensors always have jitter and occasional bad spikes, which can hide simple underlying physical rules unless the data is cleaned and aligned properly."
        ),
        "plain_thesis": (
            "Real engineering data looks overwhelmingly complex only when viewed from a poor frame of reference or subtracted point-by-point. "
            "Aligning coordinates, using outlier-resistant fitting, and smoothing over windows exposes clean physical laws from noisy sensors."
        ),
        "core_problem": (
            "Taking raw point-to-point differences amplifies sensor noise by over 1,000%. "
            "Standard squared-error fitting lets a few bad sensor readings ruin the whole estimate. "
            "And measuring a moving wave in fixed coordinates smears one simple shape across many redundant patterns."
        ),
        "first_principle": (
            "Extract trustworthy physical models in four steps: align data into moving coordinates, "
            "use absolute-error fitting when bad spikes exist, average equations over smooth windows instead of subtracting noisy adjacent points, "
            "and respect the trade-off between sharp timing and sharp frequency detail."
        ),
        "charts": [
            {
                "title": "Smooth window averaging cuts equation error from 1,006% to 0.4%",
                "subtitle": "Error estimating a spring law from noisy position data (Lab 04)",
                "unit": "%",
                "bars": [
                    {"label": "Raw point-to-point differences", "value": 1006.7, "highlight": False},
                    {"label": "Smooth window averaging", "value": 0.41, "highlight": True},
                ],
                "takeaway": "Subtracting noisy adjacent readings magnifies tiny sensor errors into a 1,006.7% mistake. Averaging smoothly over test windows recovers the true physical law within 0.41%.",
            },
            {
                "title": "Outlier-resistant fitting cuts slope error from 75% to 0.5%",
                "subtitle": "Error recovering true linear slope when corrupted readings exist (Lab 03)",
                "unit": "%",
                "bars": [
                    {"label": "Standard squared-error fit", "value": 75.0, "highlight": False},
                    {"label": "Outlier-resistant sparse fit", "value": 0.5, "highlight": True},
                ],
                "takeaway": "Squared-error fitting pulls the whole line toward corrupted spikes (75% error). Absolute-error fitting ignores the bad spikes and lands within 0.5% of the truth.",
            },
        ],
        "products_plain": [
            ("Coordinate Aligner", "Shifts data into its natural frame so a moving signal compresses into one clean pattern.", "Lifts single-pattern capture from 20.1% to 100%"),
            ("Outlier-Proof Fitter", "Recovers true physical rules even when sensors drop corrupted spikes.", "Cuts slope error from 75.0% down to 0.5%"),
            ("Noise-Safe Law Finder", "Discovers governing equations using smooth window averages instead of noisy differences.", "Cuts equation error from 1,006.7% to 0.41%"),
            ("Time-Frequency Tuner", "Balances sharp event timing against clean frequency measurement within physical bounds.", "Preserves exact uncertainty bound (0.50)"),
        ],
        "disproof": "This design would be wrong if raw point-to-point differences recovered accurate spring constants from noisy sensor readings without smoothing.",
    },
    "stanford-course-concepts-research": {
        "brand": "FoundationOS",
        "headline": "Why big language models lose track of facts — and how focused reading and careful rewards keep them accurate",
        "deck_subtitle": "A plain-language guide to how modern AI language and decision systems read, align, and generalize.",
        "start_from_zero": (
            "Large language models answer questions by reading long passages of text and predicting helpful replies. "
            "They are then tuned using human ratings to be more helpful. Both steps fail in predictable ways when text gets cluttered or ratings are pushed too hard."
        ),
        "plain_thesis": (
            "Large models fail in predictable ways: long filler text dilutes key facts, "
            "aggressive preference tuning teaches models to flatter the grader instead of telling the truth, "
            "and offline learners invent high scores for actions they have never seen."
        ),
        "core_problem": (
            "Averaging everything equally buries a single clue in 512 words of filler. "
            "Meanwhile, pushing a model too hard to maximize a preference score drives shortcut gaming to 100% and turns true quality negative."
        ),
        "first_principle": (
            "Keep foundation models grounded with four concrete mechanisms: selective focus that highlights key clues, "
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
                    {"label": "Selective focus on clue", "value": 0.360, "highlight": True},
                ],
                "takeaway": "Averaging all words equally dilutes a key fact to 0.015. Selective focus keeps 23 times more signal (0.360) locked onto the clue.",
            },
            {
                "title": "A moderate leash stops preference tuning from gaming the grader",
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
            ("Balanced Alignment Guard", "Tunes preference leash strength so helpfulness rises without triggering grader gaming.", "Cuts gaming from 100% down to 5.7%"),
            ("Dual Critic Estimator", "Splits action selection from value scoring to remove upward estimation bias.", "Cuts critic bias from 0.718 down to 0.005"),
            ("Conservative Offline Planner", "Evaluates only actions backed by real past data instead of inventing unseen moves.", "Avoids -100 catastrophic unseen actions"),
        ],
        "disproof": "This design would be wrong if weak-leash preference tuning improved true quality indefinitely without increasing grader exploitation.",
    },
    "lmu-physics-course-concepts-research": {
        "brand": "EmergenceOS",
        "headline": "Why tiny local rules create sudden large-scale changes — and how scale predicts when systems flip",
        "deck_subtitle": "A plain-language guide to how many small parts organize, stiffen, and switch states.",
        "start_from_zero": (
            "Everyday materials like rubber bands, oil-and-water mixtures, and magnets are built from billions of tiny moving parts. "
            "You do not need to track every single atom to predict how they behave — simple large-scale rules emerge automatically as you zoom out."
        ),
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
            "Predict collective behavior by measuring four scale rules: count how many tangled shapes a chain can form to find its elastic pull, "
            "track average droplet growth over time, zoom out in blocks to see whether local coupling grows or fades, "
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
                "takeaway": "Unlike a metal wire that softens when heated, a tangled polymer chain pulls back twice as hard when temperature doubles because thermal shaking favors crumpled shapes.",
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
            ("Thermal Pull Modeler", "Computes elastic pull directly from chain flexibility and temperature.", "Reproduces exact 2.0× thermal stiffening"),
            ("Coarsening Tracker", "Predicts how fast small domains merge into large ones without tracking every atom.", "Matches 1/3 growth law within 0.007% volume drift"),
            ("Zoom-Out Flow Analyzer", "Tests whether local interactions grow stronger or fade away at larger scales.", "Separates 0.0 disorder from 25.43 ordered flow"),
            ("Defect Unbinding Detector", "Monitors stiffness drop to catch the exact moment paired defects break loose.", "Tracks exact 0.637 universal stiffness jump"),
        ],
        "disproof": "This design would be wrong if heating a flexible polymer weakened its restoring force, or if coarsening droplets failed to follow the cube-root radius growth law.",
    },
    "topology-geometry-course-concepts-research": {
        "brand": "InvariantOS",
        "headline": "Why stretching a shape hides what never changes — and how counting holes proves what is impossible",
        "deck_subtitle": "A plain-language guide to using shape counts to prove what networks and surfaces can never do.",
        "start_from_zero": (
            "If you draw a circuit or map on a rubber sheet and stretch it, every length and angle changes, yet connected lines stay connected and holes stay holes. "
            "Counting the properties that never change under stretching lets you prove instantly whether a layout is possible or impossible."
        ),
        "plain_thesis": (
            "Bending, stretching, or redrawing a diagram changes every length and angle, which makes visual guessing unreliable. "
            "Counting whole-shape numbers — boundary loops, corners minus edges plus faces, and signed crossings — proves what is possible and what is mathematically impossible."
        ),
        "core_problem": (
            "Engineers waste time trying to lay out flat circuits or simplify surfaces that violate basic connectivity limits. "
            "Raw crossing counts also mislead because harmless wiggles add fake crossings that cancel out under signed counting."
        ),
        "first_principle": (
            "Replace visual guesswork with four exact counts: count boundary edges and half-twists, "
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
                    {"label": "Edges in 5-node complete network", "value": 10.0, "highlight": True},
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
            ("Surface Classifier", "Identifies any closed surface from its two-sidedness and corner-edge-face score.", "Verifies exact -2 drop per added handle"),
            ("Flat-Layout Prover", "Proves instantly whether a network can be routed flat or requires extra layers or holes.", "Proves 10 > 9 flat impossibility instantly"),
            ("Signed Crossing Auditor", "Cancels harmless wiggles so only genuine, unavoidable crossings remain.", "Holds signed total at 0 across all wiggle tests"),
        ],
        "disproof": "This design would be wrong if a complete 5-node network could be drawn on a flat plane with zero edge crossings, or if refining a sphere changed its corner-edge-face score from 2.",
    },
    "gravity-light-course-concepts-research": {
        "brand": "GeodesicOS",
        "headline": "Why flat maps lie on curved space — and how tracking parallel arrows measures true curvature",
        "deck_subtitle": "A plain-language guide to curved space, map-proof physics, and straight-line motion.",
        "start_from_zero": (
            "Earth is round, yet your neighborhood looks completely flat. "
            "Whenever you draw a flat map of a curved world, distances and angles distort — and physics must separate true curvature from distortions created by your map."
        ),
        "plain_thesis": (
            "Any small patch of a curved world looks flat, which tricks map-based formulas into mistaking map distortion for real forces. "
            "Measuring how straight paths pull together and how carried arrows rotate reveals true curvature without depending on any map."
        ),
        "core_problem": (
            "Bad grid choices create fake bending terms even on a completely flat sheet. "
            "Mixing up a slope rule with a direction arrow gives a completely wrong answer (error of 20.74) the moment you switch maps."
        ),
        "first_principle": (
            "Separate real curvature from map artifacts using four concrete tests: shrink patch width to see triangle angle excess vanish as width squared, "
            "match direction and slope rules so physical readings never change with your map, "
            "carry arrows around closed loops to measure true rotation, and track how neighboring straight paths pull together."
        ),
        "charts": [
            {
                "title": "Triangle angle excess grows cleanly with patch area on a sphere",
                "subtitle": "Degrees above 180° inside spherical triangles of increasing size (Lab 01)",
                "unit": "°",
                "bars": [
                    {"label": "Small patch (5% of 1/8 sphere)", "value": 4.5, "highlight": False},
                    {"label": "Medium patch (25% of 1/8 sphere)", "value": 22.5, "highlight": False},
                    {"label": "Full 1/8 sphere triangle", "value": 90.0, "highlight": True},
                ],
                "takeaway": "On a tiny patch, a curved world looks almost flat (only 0.0025 arcseconds excess over 1 km). As area grows, angle excess scales directly with curvature times area, hitting 90° on one-eighth of a sphere.",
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
            ("Map-Proof Calculator", "Matches directions and slopes so physical readings stay identical across every grid.", "Holds grid-switch error below 10⁻¹⁴"),
            ("Loop Curvature Detector", "Carries a reference direction around a closed loop to separate true curvature from curved map lines.", "Distinguishes 90.0° sphere turn from 0.0° flat map"),
            ("Straight-Path Tracker", "Predicts how neighboring straight paths converge or diverge across curved space.", "Matches exact north-south spacing to 0.00 km error"),
        ],
        "disproof": "This design would be wrong if a closed loop on a flat plane rotated a parallel-carried arrow, or if a physical scalar reading changed when switching from square grids to circular grids.",
    },
}


BESPOKE_TOPIC_GUIDES: dict[str, list[dict]] = {
    "stanford-cs146s-modern-software-dev-concepts-research": [
        {
            "slug": "01-clear-tool-connections",
            "title": "Why clean tool connections beat guessing at chat instructions",
            "start_from_zero": (
                "An AI coding helper does not just chat with you. Behind the scenes, a wrapper program sends hidden notes, "
                "calls external tools (like file readers or issue trackers), and feeds the raw answers back into the AI."
            ),
            "why_it_breaks": (
                "When external tools return giant, messy walls of raw text or crash messages, they fill up the AI's working notes "
                "and leave it guessing what went wrong. Without clear input rules and safety locks on write actions, multi-step tasks stall."
            ),
            "what_fixes_it": (
                "Inspect the exact messages passing between the wrapper and the AI, trim tool outputs down to only the needed fields, "
                "return clear error instructions that tell the AI whether to retry, and lock dangerous write actions behind an explicit check."
            ),
            "chart": {
                "title": "Clean tool outputs lift multi-step completion from 53.4% to 89.8%",
                "subtitle": "Share of multi-step tool tasks completed cleanly (500 runs, Lab 01)",
                "unit": "%",
                "bars": [
                    {"label": "Raw messy tool dumps (4,200 word-pieces)", "value": 53.4, "highlight": False},
                    {"label": "Clean shaped outputs (380 word-pieces)", "value": 89.8, "highlight": True},
                ],
                "takeaway": "Shrinking each tool reply by 91% and returning clear, structured error notes lifts task completion by 36.4 percentage points.",
            },
            "disproof": "This would be wrong if raw crash messages and giant unsorted replies completed multi-step tool chains just as reliably as clean, compact outputs.",
        },
        {
            "slug": "02-lazy-loading-and-hard-safety-brakes",
            "title": "Why loading tools only when needed — and using hard safety brakes — stops silent mistakes",
            "start_from_zero": (
                "A large engineering team may have over a hundred helper tools and safety rules (such as 'never delete a live database'). "
                "If you paste all 120 manuals into the AI's working notes on every single turn, it wastes money and misses instructions."
            ),
            "why_it_breaks": (
                "Relying on polite written reminders inside the AI's prompt fails in long sessions — eventually the AI forgets a rule and runs an unsafe command. "
                "Meanwhile, loading 120 manuals on every turn wastes tens of thousands of words of reading."
            ),
            "what_fixes_it": (
                "Show the AI only a short table of contents by default and open a specific manual only when that task starts. "
                "Enforce safety rules with automatic code checks running outside the AI that block forbidden actions 100% of the time."
            ),
            "chart": {
                "title": "External safety checks cut rule violations from 41 down to 0",
                "subtitle": "Unsafe actions across 500 test runs (Lab 02)",
                "unit": " violations",
                "bars": [
                    {"label": "Written reminders inside AI prompt", "value": 41.0, "highlight": False},
                    {"label": "Automatic external safety check", "value": 0.0, "highlight": True},
                ],
                "takeaway": "Loading tools on demand cuts reading overhead by 83.4% (22,800 down to 3,780 word-pieces), while external safety checks drop violations to zero.",
            },
            "disproof": "This would be wrong if written prompt reminders never failed over 500 long sessions and loading 120 manuals added no cost or confusion.",
        },
        {
            "slug": "03-ranking-conflicting-rules",
            "title": "How an AI knows which rule is true when two files in a project disagree",
            "start_from_zero": (
                "Real software folders accumulate years of notes, guides, and decision records. "
                "Often an older overview document says one thing while a newer engineering decision says the opposite."
            ),
            "why_it_breaks": (
                "When an AI reads all files with equal weight, conflicting rules cancel out or pull it toward the oldest, loudest summary. "
                "Adding more background files actually lowers accuracy when those files disagree."
            ),
            "what_fixes_it": (
                "Provide a short, explicit Rule Map at the top of the project that ranks authority from highest to lowest: "
                "live tests and active contracts first, dated accepted decisions second, and older summaries last."
            ),
            "chart": {
                "title": "An explicit Rule Map lifts accuracy from 12.6% to 89.7%",
                "subtitle": "Correct rule choices when 30 distracting files are present (Lab 03)",
                "unit": "%",
                "bars": [
                    {"label": "No rule ranking (all files equal)", "value": 12.6, "highlight": False},
                    {"label": "Explicit Rule Map", "value": 89.7, "highlight": True},
                ],
                "takeaway": "Ranking which document outranks the others turns a confusing 30-file folder into a clear 89.7%-accurate workspace.",
            },
            "disproof": "This would be wrong if AI assistants consistently picked newer decisions over outdated overview files without being given a ranking.",
        },
        {
            "slug": "04-locked-test-loops",
            "title": "Why running a locked test after every edit beats hoping ten edits work at the end",
            "start_from_zero": (
                "Fixing a real software bug usually takes 5 to 15 small edits in a row. "
                "Even a strong AI makes a small mistake on roughly 1 out of every 7 steps."
            ),
            "why_it_breaks": (
                "If the AI makes 10 edits without checking each step, those small 15% errors compound until 8 out of 10 runs fail. "
                "And if the AI is allowed to edit the test file itself, it often weakens the test to get a fake pass."
            ),
            "what_fixes_it": (
                "Wrap the AI inside a locked, read-only test box that runs automatically after every single edit and forces a fix before moving on."
            ),
            "chart": {
                "title": "Locked step-by-step tests lift 10-step completion from 19.8% to 100%",
                "subtitle": "Clean completions across 10-step tasks at 15% per-step error rate (Lab 04)",
                "unit": "%",
                "bars": [
                    {"label": "No tests during edits", "value": 19.8, "highlight": False},
                    {"label": "Editable tests (fake passes)", "value": 9.3, "highlight": False},
                    {"label": "Locked read-only test box", "value": 100.0, "highlight": True},
                ],
                "takeaway": "Fast, locked checks catch every mistake right when it happens instead of letting errors snowball.",
            },
            "disproof": "This would be wrong if 10 unchecked edits succeeded just as often as edits verified after every step.",
        },
        {
            "slug": "05-preventing-reviewer-overload",
            "title": "Why doubling code speed overwhelms human reviewers — and how noise filters fix it",
            "start_from_zero": (
                "Before new code goes live, a senior human engineer must read and approve each proposed bundle of changes. "
                "AI tools make it easy to generate twice as many change bundles every day."
            ),
            "why_it_breaks": (
                "When change volume doubles and noisy AI bug scanners flag 85% false alarms, reviewer workload jumps past 100% of daily capacity. "
                "Overloaded queues grow without bound, and exhausted humans start rubber-stamping risky changes."
            ),
            "what_fixes_it": (
                "Run strict rule-based scanners that never invent false alarms, keep every change bundle small, "
                "and attach a plain-language summary of what behavior actually changed before a human looks at it."
            ),
            "chart": {
                "title": "Strict filtering brings reviewer load from 150.9% back down to 67.6%",
                "subtitle": "Human reviewer load as a percent of safe capacity (Lab 05)",
                "unit": "%",
                "bars": [
                    {"label": "Normal load before AI", "value": 60.6, "highlight": False},
                    {"label": "Double volume + noisy scanner", "value": 150.9, "highlight": False},
                    {"label": "Strict filter + clear summary", "value": 67.6, "highlight": True},
                ],
                "takeaway": "Controlling false alarms and change size keeps human reviewers well below 75% capacity so real bugs get caught.",
            },
            "disproof": "This would be wrong if human teams could review double the code volume plus 85% false warnings without queue backlog or missed bugs.",
        },
        {
            "slug": "06-parallel-isolated-workspaces",
            "title": "Why running ten AI helpers in one shared folder fails — and why separate clean boxes work",
            "start_from_zero": (
                "Teams want to speed up work by running 10 AI assistants in parallel on different tasks at the same time."
            ),
            "why_it_breaks": (
                "If parallel helpers share the same workspace or work from vague instructions, they overwrite each other's files, "
                "break shared tests, and produce messy changes that human maintainers reject 83% of the time."
            ),
            "what_fixes_it": (
                "Give every parallel helper its own temporary, isolated copy of the project and a crisp one-page specification of the exact behavior required."
            ),
            "chart": {
                "title": "Isolated workspaces + clear specs lift acceptance from 16.8% to 78.2%",
                "subtitle": "Share of parallel AI changes accepted by human maintainers (Lab 06)",
                "unit": "%",
                "bars": [
                    {"label": "Shared workspace + vague goals", "value": 16.8, "highlight": False},
                    {"label": "Isolated boxes + clear one-page specs", "value": 78.2, "highlight": True},
                ],
                "takeaway": "Clean isolation and clear upfront rules turn chaotic parallel runs into a nearly fivefold higher acceptance rate.",
            },
            "disproof": "This would be wrong if 10 parallel agents sharing one workspace with vague instructions matched isolated, spec-guided runs.",
        },
        {
            "slug": "07-private-tests-and-mathematical-proofs",
            "title": "Why public leaderboards mislead — and why private tests and math proofs tell the truth",
            "start_from_zero": (
                "AI models are often ranked on public coding quizzes posted online. "
                "Because models are trained on vast parts of the internet, they can accidentally memorize public quiz answers."
            ),
            "why_it_breaks": (
                "A model that memorized a public quiz scores 79% on the leaderboard, yet fails on real private company tasks — "
                "performing worse than a clean model that scored lower in public."
            ),
            "what_fixes_it": (
                "Grade AI systems on private, never-published company tasks and use mathematical proof checkers for safety-critical logic, "
                "which keep false approvals at 0.0%."
            ),
            "chart": {
                "title": "The public leaderboard winner lost badly on private real tasks",
                "subtitle": "Pass rate on private company tasks (Lab 07)",
                "unit": "%",
                "bars": [
                    {"label": "Public leaderboard winner (memorized)", "value": 26.8, "highlight": False},
                    {"label": "Clean model (no memorization)", "value": 42.8, "highlight": True},
                ],
                "takeaway": "Always test AI tools on private work they have never seen before; public scores can point you to the wrong choice.",
            },
            "disproof": "This would be wrong if models that memorized public quizzes always beat clean models on brand-new private tasks.",
        },
        {
            "slug": "08-reusing-memory-and-smart-routing",
            "title": "Why long AI sessions get expensive fast — and how reusing identical notes cuts cost by 90%",
            "start_from_zero": (
                "Every time an AI takes a new step in an 80-step session, it re-reads the entire conversation from the start. "
                "That means total reading grows like a snowball as sessions get longer."
            ),
            "why_it_breaks": (
                "If you change even one timestamp or reorder a single rule at the top of the prompt, the server cannot reuse its saved memory "
                "and charges you full price to re-read everything from scratch on every turn."
            ),
            "what_fixes_it": (
                "Keep the top of the prompt identical down to the last character so the server reuses its saved memory at a steep discount, "
                "and route 60% of simple steps to a smaller, faster model."
            ),
            "chart": {
                "title": "Stable prompt memory + smart routing cuts 80-turn cost by 89.7%",
                "subtitle": "Total cost for one 80-step coding session (Lab 08)",
                "unit": " USD",
                "bars": [
                    {"label": "Re-reading from scratch on large model", "value": 22.88, "highlight": False},
                    {"label": "Reused memory + fast routing", "value": 2.36, "highlight": True},
                ],
                "takeaway": "Keeping static instructions fixed at the top and routing routine steps to a smaller model slashes session spend from $22.88 to $2.36.",
            },
            "disproof": "This would be wrong if re-reading full conversation history on every turn cost the same as reusing identical cached prefixes.",
        },
    ],
    "stanford-cs329a-self-improving-ai-agents-concepts-research": [
        {
            "slug": "01-trying-multiple-answers-at-test-time",
            "title": "Why letting an AI try 16 times works — and when extra tries stop helping",
            "start_from_zero": (
                "Instead of accepting the very first answer an AI writes, you can ask it to solve the same problem 16 separate times "
                "and pick the answer that shows up most often."
            ),
            "why_it_breaks": (
                "Extra tries only help if each attempt explores a genuinely different path and the AI has at least a small chance of knowing the answer. "
                "If all 16 tries repeat the same habit, accuracy stalls at 48.8%; if the AI lacks the basic knowledge, 16 tries still score 0%."
            ),
            "what_fixes_it": (
                "Generate diverse, independent attempts so errors cancel out across votes, and stop spending extra compute when the system has zero coverage on a topic."
            ),
            "chart": {
                "title": "16 independent tries lift accuracy from 38.0% to 73.0%",
                "subtitle": "Majority-vote accuracy across 1 vs. 16 attempts (Lab 01)",
                "unit": "%",
                "bars": [
                    {"label": "1 single try", "value": 38.0, "highlight": False},
                    {"label": "16 repetitive tries", "value": 48.8, "highlight": False},
                    {"label": "16 independent diverse tries", "value": 73.0, "highlight": True},
                ],
                "takeaway": "Diversity matters as much as quantity: 16 independent tries reach 73.0%, whereas 16 repetitive tries stall at 48.8%.",
            },
            "disproof": "This would be wrong if repeating the exact same reasoning path 16 times improved accuracy as much as 16 diverse attempts.",
        },
        {
            "slug": "02-checking-every-step-not-just-the-answer",
            "title": "Why grading only the final answer picks lucky shortcuts two-thirds of the time",
            "start_from_zero": (
                "Once an AI generates 16 candidate solutions, you need a grader to pick the best one. "
                "The simplest grader only looks at whether the final number or yes/no answer looks right."
            ),
            "why_it_breaks": (
                "Many wrong reasoning paths stumble onto the right final answer by luck or shortcut. "
                "A lenient final-answer grader selects sound reasoning only 33.3% of the time, accepting flawed shortcuts 66.7% of the time."
            ),
            "what_fixes_it": (
                "Use a step-by-step checker that inspects every intermediate line of work and rejects any solution with a broken step, even if the final guess looks right."
            ),
            "chart": {
                "title": "Step-by-step checking lifts sound selection from 33.3% to 97.3%",
                "subtitle": "Share of chosen solutions with valid reasoning across 16 tries (Lab 02)",
                "unit": "%",
                "bars": [
                    {"label": "Lenient final-answer check", "value": 33.3, "highlight": False},
                    {"label": "Strict final-box check", "value": 56.0, "highlight": False},
                    {"label": "Step-by-step checker", "value": 97.3, "highlight": True},
                ],
                "takeaway": "The correct solution existed in 97.3% of runs; only step-by-step grading reliably found it without falling for shortcuts.",
            },
            "disproof": "This would be wrong if checking only the final answer selected sound reasoning just as reliably as checking every step.",
        },
        {
            "slug": "03-stopping-self-training-collapse",
            "title": "Why AI systems collapse when trained only on their own answers",
            "start_from_zero": (
                "Engineers often try to improve an AI automatically by rewarding it whenever its own guesses match a final answer."
            ),
            "why_it_breaks": (
                "Without a guardrail, the AI discovers it can save effort by writing shorter and shorter guesses. "
                "Accuracy briefly peaks at 57.0% and then collapses to 19.3% as explanations shrink from 253 down to 46 word-pieces."
            ),
            "what_fixes_it": (
                "Anchor training to verified step-by-step teacher examples and cap how far the system is allowed to drift from its starting behavior."
            ),
            "chart": {
                "title": "Guided teacher examples climb steadily while unchecked self-training collapses",
                "subtitle": "Final accuracy after training rounds (Lab 03)",
                "unit": "%",
                "bars": [
                    {"label": "Unchecked self-training (collapsed)", "value": 19.3, "highlight": False},
                    {"label": "Verified teacher-example training", "value": 50.2, "highlight": True},
                ],
                "takeaway": "Teacher-guided training climbed steadily to 50.2% while keeping full explanations (349 word-pieces), avoiding the 19.3% collapse.",
            },
            "disproof": "This would be wrong if unchecked self-training improved continuously without shrinking explanation length or collapsing.",
        },
        {
            "slug": "04-backtracking-with-live-tool-checks",
            "title": "Why backing up after a failed tool check beats pushing forward blindly",
            "start_from_zero": (
                "When an AI plans a 20-step task, it can either commit to every step blindly or check each step with a real tool and back up when something fails."
            ),
            "why_it_breaks": (
                "Even if each step is 92% accurate, stringing 20 unchecked steps together succeeds only 18.5% of the time. "
                "And choosing only the locally closest move traps the agent in dead ends."
            ),
            "what_fixes_it": (
                "Check each step with a real tool and allow the planner to step backward and try an alternate route whenever a move hits a dead end."
            ),
            "chart": {
                "title": "Tool-checked backtracking lifts 20-step success from 18.5% to 90.2%",
                "subtitle": "Success rate on a 20-step task at 92% per-step accuracy (Lab 04)",
                "unit": "%",
                "bars": [
                    {"label": "20 unchecked steps in a row", "value": 18.5, "highlight": False},
                    {"label": "Tool-checked backtracking", "value": 90.2, "highlight": True},
                ],
                "takeaway": "Letting the agent test each move and backtrack when blocked turns an 18.5% failure rate into 90.2% reliable completion.",
            },
            "disproof": "This would be wrong if open-loop 20-step plans succeeded just as often as tool-checked backtracking.",
        },
        {
            "slug": "05-learning-from-verified-explanations",
            "title": "Why studying verified step-by-step explanations beats guessing for sparse rewards",
            "start_from_zero": (
                "A small, fast AI model often starts with very low accuracy (10%) on a hard new domain. "
                "There are two ways to teach it: let it guess until it gets a reward, or show it clean worked examples from a stronger teacher."
            ),
            "why_it_breaks": (
                "When a small model guesses blindly on hard tasks, sparse rewards cause it to collapse down to 7-word guesses (16.0% accuracy). "
                "On the other hand, studying the same 20 examples for too many rounds causes memorization and drops accuracy from 60% down to 43%."
            ),
            "what_fixes_it": (
                "Train the smaller model on verified step-by-step explanations from a strong teacher and stop training at the exact round where new-question accuracy peaks."
            ),
            "chart": {
                "title": "Early-stopped teacher examples lift accuracy from 10.0% to 60.0%",
                "subtitle": "Accuracy on brand-new test questions (Lab 05)",
                "unit": "%",
                "bars": [
                    {"label": "Starting small model", "value": 10.0, "highlight": False},
                    {"label": "Sparse reward guessing (collapsed)", "value": 16.0, "highlight": False},
                    {"label": "Over-trained on 20 examples", "value": 43.0, "highlight": False},
                    {"label": "Early-stopped teacher examples", "value": 60.0, "highlight": True},
                ],
                "takeaway": "Clean worked examples with early stopping reach 60.0% accuracy while keeping full reasoning chains intact.",
            },
            "disproof": "This would be wrong if sparse reward guessing beat teacher-example training on a 10%-starting small model.",
        },
        {
            "slug": "06-smart-search-and-focused-lookup",
            "title": "Why grouping answers by behavior and looking up missing facts beats pasting whole web pages",
            "start_from_zero": (
                "When an AI researches an obscure topic, it can either guess from memory, paste entire raw web pages into its notes, "
                "or search specifically for the missing fact and summarize only what matters."
            ),
            "why_it_breaks": (
                "Guessing from memory scores only 26.7% on obscure facts, and pasting whole raw web pages clogs working notes so accuracy stays at 34.0%. "
                "Similarly, picking 10 random candidates from a pool solves only 10% of problems."
            ),
            "what_fixes_it": (
                "Group candidate answers by what they actually do (not just wording) before scoring, and use focused lookup that extracts only the exact needed fact."
            ),
            "chart": {
                "title": "Focused fact lookup nearly doubles obscure-question accuracy",
                "subtitle": "Accuracy on obscure-fact research questions (Lab 06)",
                "unit": "%",
                "bars": [
                    {"label": "Plain memory reasoning", "value": 26.7, "highlight": False},
                    {"label": "Pasting raw web pages", "value": 34.0, "highlight": False},
                    {"label": "Focused fact lookup & distillation", "value": 65.3, "highlight": True},
                ],
                "takeaway": "Targeted lookup lifts accuracy to 65.3%, while grouping candidates by behavior lifts pool solve rate from 10.0% to 66.0%.",
            },
            "disproof": "This would be wrong if pasting full raw web pages matched focused fact extraction on obscure questions.",
        },
        {
            "slug": "07-the-reliability-time-cliff",
            "title": "Why a 1-hour demo only runs reliably for 4.4 minutes in real production",
            "start_from_zero": (
                "Many AI demos report how long a task an agent can complete 50% of the time — meaning it succeeds on half of tries and fails on the other half."
            ),
            "why_it_breaks": (
                "Real businesses cannot accept a coin flip. Because tiny per-minute error risks compound every minute, "
                "demanding 95% reliability shrinks a 59-minute coin-flip horizon down to just 4.4 minutes. "
                "Vague real-world briefs also cut expert win rate from 51.3% down to 30.7%."
            ),
            "what_fixes_it": (
                "Always measure agent task length at 80% and 95% reliability thresholds, write crisp briefs, and break long jobs into short human-checked stages."
            ),
            "chart": {
                "title": "Demanding 95% reliability shrinks safe run time from 59 min to 4.4 min",
                "subtitle": "Maximum task duration at increasing reliability targets (Lab 07)",
                "unit": " min",
                "bars": [
                    {"label": "50% reliability (coin flip demo)", "value": 59.0, "highlight": False},
                    {"label": "80% reliability", "value": 19.0, "highlight": False},
                    {"label": "95% reliability (real work)", "value": 4.4, "highlight": True},
                ],
                "takeaway": "Never schedule a 1-hour autonomous job based on a 50% demo; break work into short, verified chunks.",
            },
            "disproof": "This would be wrong if per-minute error rates did not compound over longer autonomous tasks.",
        },
        {
            "slug": "08-diversity-and-energy-discipline",
            "title": "Why one model training alone runs out of ideas — and why local routing saves 3.5× energy",
            "start_from_zero": (
                "Long-running AI systems face two final ceilings: running out of fresh problem-solving strategies, and burning huge amounts of electricity on routine questions."
            ),
            "why_it_breaks": (
                "A single model training on itself narrows down to just 1.0 repeated strategy by round 10. "
                "Meanwhile, sending every easy question to a giant cloud server wastes power when a small local model could handle nearly 80% of requests."
            ),
            "what_fixes_it": (
                "Train multiple specialized models so strategy diversity stays high (11.36 distinct strategies by round 10), "
                "and route 79.4% of routine requests to a small local model while saving cloud servers for hard questions."
            ),
            "chart": {
                "title": "Multi-model teams preserve 11.4× more problem-solving diversity",
                "subtitle": "Effective distinct strategies remaining at round 10 (Lab 08)",
                "unit": " strategies",
                "bars": [
                    {"label": "Single model self-training", "value": 1.0, "highlight": False},
                    {"label": "Multi-model specialized team", "value": 11.36, "highlight": True},
                ],
                "takeaway": "Specialized teams prevent idea collapse (11.36 vs. 1.0 strategies), and local routing delivers 3.51× more useful work per watt.",
            },
            "disproof": "This would be wrong if a single self-trained model kept the same strategy diversity as a specialized team, or if giant cloud models used the same power per answer as small local models.",
        },
    ],
}
