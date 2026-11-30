# Physics Adherence, Control-Systems Probing & Counterfactual Evaluation

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `bottlenecked` · **Fundamental Limit**: `incentive_or_proxy_gap`

## Provenance

- **Trend ID**: `trend:physics-and-counterfactual-wm-evaluation`
- **Theme**: `world_model_evaluation_and_economics`
- **Primary Anchor Source**: `frontier-signal-atlas/data/sources/world-models/worldmark-2604.21686.txt` (`sha256: 7e12f9cb3e2ff54c...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: New 2025–2026 evaluation suites expose a sharp split between visual realism and physical understanding: WorldModelBench (67K human labels across 14 models) flags mass-conservation violations missed by video-quality scores, WorldScore (3,000 test cases) unifies 3D/4D/video controllability, Physics-IQ Verified (refining 57.6% of samples) shifts model rankings (Kendall's tau = 0.46), and WorldMark (500 standardized cases across 10 models) probes interactive response latency, direction purity, and world memory through a control-systems lens.
- **Industrial Lab Signal**: Labs still market video world models primarily with cherry-picked visual demos and aesthetic leaderboards, yet internal safety and robotics teams increasingly rely on closed-loop downstream task success and bespoke controlled physical-experiment recordings to choose backbones.
- **Industry Deployment Signal**: Autonomous-driving and robotics engineering teams cannot deploy a simulator into safety sign-off or policy training based on visual polish alone, because a single unphysical teleporting object or delayed response to a command switch invalidates closed-loop testing.
- **Gap Diagnosis**: Visual fidelity scores act as a weak and easily gamed proxy for world-model competence, while building standardized, action-adapted, human-verified physical benchmarks remains expensive and slow to keep pace with heterogeneous model interfaces.

## 5-Rung Why-Ladder

1. **What changed**: Instead of ranking world models by visual sharpness or single collapsed path errors, new evaluation suites map heterogeneous models into a shared action vocabulary (WorldMark) and test physical conservation, per-axis command response latency, direction purity, and world memory against controlled real-world recordings (Physics-IQ Verified, WorldModelBench, WorldScore).
2. **Why it helps**: Separating action responsiveness, object persistence, and physical conservation from visual polish reveals exact failure modes—such as shrinking objects, sluggish command switches, or forgotten rooms—that aesthetic video scores hide.
3. **Why that matters** (`incentive_or_proxy_gap`): Optimizing models against visual-quality proxies creates a classic proxy gap where generators look photorealistic to human eyes while violating basic physical laws required for planning and control.
4. **Simple picture**: Picture buying a bridge by judging how glossy the paint looks in a brochure instead of driving a heavy truck across it and measuring how much the deck sags.
5. **Disproof test**: If models ranked highest on visual-realism leaderboards consistently rank highest on controlled real-world physics tests, per-axis command purity, and closed-loop robot success without bespoke physics benchmarks, then the visual-proxy gap is overstated.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `pretty`, `score`, `obey`, `command`, `memory`, `test`

**Question & purpose**: Why can a video simulator win every beauty contest yet still fail simple real-world physics tests?

**Plain answer**: Most video tests grade how pretty and smooth a clip looks, not whether objects obey real physical rules. A model can earn a top pretty score while a rolling ball quietly shrinks or a hidden chair vanishes when the camera turns back. New world-model tests replace beauty grades with hands-on checks. They send the same steering command to every model, time how fast the scene reacts, check whether shapes keep their size, and test memory when you revisit a room.

**What flips the answer**: Even strict physics tests stop telling the full story if every model cheats on fixed public test clips instead of facing fresh unseen physical setups.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Testing a flight simulator by checking whether the plane actually stalls when you pull the nose up too steep, rather than only admiring how crisp the clouds look out the window.

**What the analogy does not preserve**: Every flight simulator shares standard cockpit controls (yoke, throttle, rudder), whereas interactive neural world models use incompatible control formats (text captions, camera poses, discrete keys, continuous torques) requiring per-model adapters like WorldMark.

**Transfer puzzle**: A robotics startup chooses between two candidate video world models to evaluate warehouse grasping policies. Model A scores highest on a public video-aesthetics leaderboard; Model B looks slightly grainier but passes controlled mass-conservation, command-switch latency, and 3D object-permanence checks. Explain why selecting Model A risks broken warehouse deployment.

- **Strong**: Identifies the visual-quality proxy gap: aesthetic scores do not measure physical conservation, command responsiveness, or object permanence, so Model A can hallucinate impossible grasps or disappear occluded boxes while looking sharp; Model B's physics and control-systems probes directly test what closed-loop policy evaluation requires.
- **Partial**: Correctly selects Model B for better physics checks, but does not articulate why visual-quality metrics systematically diverge from physical and control competence.
- **Misconception**: Assumes the sharper-looking video model must have learned better underlying physics because photorealistic frames look physically plausible.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Control-Systems World-Model Probing (WorldMark)` | Sending the same steering command to every model and timing how cleanly the scene reacts | Uses per-model adapters across 500 standardized cases to score direction accuracy, direction purity, response latency, motion stability, and world memory. |
| `Controlled Physical-Experiment Ground Truth (Physics-IQ Verified)` | Comparing generated clips against real filmed physics experiments instead of beauty scores | Refines 57.6% of samples and 34.8% of prompts in Physics-IQ, exposing Kendall's tau = 0.46 ranking shifts when confounding factors are removed. |
| `Conservation-Violation Auditing (WorldModelBench & WorldScore)` | Catching shrinking objects and broken layout rules across thousands of test scenes | WorldModelBench (67K human labels) flags mass-conservation errors while WorldScore (3,000 scenes) unifies 3D, 4D, and video controllability. |

**Course-Repo Anchors**:
- `upenn-cis6280-world-models-concepts-research` — `analysis/survey/syllabus-and-resources-survey.md`: Highlights CIS 6280's TBD capstone topic (Evaluating World Models: Utility, Robustness, and Open Problems) as the field's central proxy gap.
- `stanford-cs329a-self-improving-ai-agents-concepts-research` — `analysis/deep/verifier_selection_gap.json`: Formalizes how proxy-metric selection gaps invert true rankings once systems optimize hard against imperfect judges.

**Scope limits**: Pinned abstracts of WorldMark (arXiv:2604.21686), Physics-IQ Verified (arXiv:2606.18943), WorldModelBench (arXiv:2502.20694), and WorldScore (arXiv:2504.00983) verify benchmark sizes and ranking-shift findings, while full long-horizon closed-loop robot transfer correlation remains an active research frontier.
