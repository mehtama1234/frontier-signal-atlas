# Train-Only Plug-in Visual Experts for Driving World-Action Models (DriveMoT)

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `emerging` · **Fundamental Limit**: `sample_support`

## Provenance

- **Trend ID**: `trend:train-only-plugin-visual-experts-wam`
- **Theme**: `physical_ai_control_and_world_models`
- **Primary Anchor Source**: `frontier-signal-atlas/sources/drivemot-arXiv-2612.12541.md` (`sha256: d2d2b278c03c4cbe...`, `selected_sections_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: DriveMoT (arXiv:2612.12541, Dec 2026) pairs a Mixture-of-Transformers (MoT) driving World Action Model that jointly denoises future video latents and ego trajectories with a train-only plug-in visual expert supervised by a frozen teacher (DINOv3 features or metric depth), shaping future planning representations without the backbone ever reading the expert.
- **Industrial Lab Signal**: On NAVSIM navhard, DriveMoT-DINO reaches 41.0 EPDMS (+7.6% above the strongest compared driving WAM), and scaling to 1,000 additional hours of driving videos without human annotations or trajectory supervision raises navhard EPDMS by +7.1% to 43.9 while omitting the visual expert at inference for zero added planning latency; the work also evaluates zero-shot planning on nuScenes, closed-loop HUGSIM driving, and robustness under visual corruptions.
- **Industry Deployment Signal**: Autonomous driving teams face scarce labeled trajectory logs alongside strict onboard planning latency budgets, creating a sharp design split between train-only representation supervision (DriveMoT, which drops the visual expert at inference) and live inference-time geometric checks (such as ReCoSplat in online-render-and-compare-3d-kv-compression, which pays continuous closed-loop render-and-compare compute to correct unposed drift).
- **Gap Diagnosis**: Train-only visual experts absorb semantic and depth priors into weights at zero test-time cost and scale with unlabeled driving video, but unlike inference-time geometric loops such as ReCoSplat (online-render-and-compare-3d-kv-compression), dropping the expert at inference leaves no live external geometric verifier when closed-loop driving encounters severe distribution shift or novel visual corruptions.

## 5-Rung Why-Ladder

1. **What changed**: DriveMoT adds a plug-in visual expert alongside a Mixture-of-Transformers (MoT) driving World Action Model that jointly denoises future video latents and ego trajectories; the expert aligns future planning representations with a frozen DINOv3 or metric-depth teacher during training and is removed at inference because the backbone never reads it.
2. **Why it helps**: Supervising future planning tokens against frozen DINOv3 semantics or metric depth injects dense geometric and object structure directly into the MoT backbone weights, letting 1,000 additional hours of unlabeled driving video without trajectory labels lift NAVSIM navhard EPDMS from 41.0 to 43.9 (+7.1%) while keeping test-time planning latency unchanged because the visual expert is omitted at deployment.
3. **Why that matters** (`sample_support`): It loosens the sample_support limit in driving World Action Models: labeled ego-trajectory demonstrations are costly to collect and cover only a narrow slice of road scenes, whereas train-only frozen-teacher supervision converts raw unlabeled driving video into structured future planning representations without paying an inference-time compute penalty.
4. **Simple picture**: Imagine a student driver practicing with an instructor who calls out distances and hazards during lessons so the student builds steady road habits, then steps out of the car on exam day so the student drives alone with no extra reaction delay.
5. **Disproof test**: If removing the train-only plug-in visual expert while keeping the same MoT backbone and 1,000 additional hours of unlabeled driving video still raises NAVSIM navhard EPDMS from 41.0 to 43.9, or if zero-shot nuScenes and closed-loop HUGSIM planning fail to hold up under visual corruptions without keeping an inference-time geometric checker like ReCoSplat active, then train-only visual supervision is not the active mechanism.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `coach`, `path`, `video`, `delay`, `habit`

**Question & purpose**: How can a driving planner learn sharper road sense from raw video without adding extra delay on the road?

**Plain answer**: A planner trained only on human driving logs runs out of labeled examples quickly. Watching raw road video gives far more scenes, yet predicting bare pixels does not teach which shapes and distances matter for a safe path. Adding a teacher network at test time slows the car down. Instead, a side coach checks the planner's future road picture during practice and shapes its internal habit. Because the planner never asks the coach for advice while driving, the coach stays home at test time with zero added delay.

**What flips the answer**: This shortcut fails if the offline coach misses rare road hazards or if test scenes drift far from training video.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A soccer goalkeeper trains with a video coach who freezes film to mark angles and spacing until the keeper reads plays by habit, then plays Sunday matches alone without pausing to consult the coach.

**What the analogy does not preserve**: A human player can still pause and reason explicitly during an unusual play, whereas omitting the plug-in visual expert at inference means the deployed MoT backbone relies strictly on baked-in weights and has no live geometric render-and-compare check like ReCoSplat to catch novel drift on the fly.

**Transfer puzzle**: A warehouse robot planner has limited teleoperated trajectory logs, thousands of hours of unlabeled floor video, and a strict onboard latency cap that blocks running a heavy depth or vision foundation model during control. Compare using a train-only plug-in visual expert against an inference-time render-and-compare 3D loop (like ReCoSplat), and state when each design is needed.

- **Strong**: Uses a train-only plug-in visual expert supervised by a frozen visual or depth teacher so the control backbone absorbs geometric and semantic priors from unlabeled video with zero added inference latency (matching DriveMoT), and reserves inference-time render-and-compare geometric checks (like ReCoSplat) for regimes where live pose or map drift cannot be solved by baked-in weights alone.
- **Partial**: Recommends distilling a frozen vision teacher into the planner to avoid test-time latency, but overlooks how unlabeled video scales sample support or when live inference-time geometric verification becomes necessary.
- **Misconception**: Assumes the robot must either run the frozen vision teacher inside the live control loop or abandon unlabeled video because it lacks human trajectory labels.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Mixture-of-Transformers (MoT) Driving WAM` | A shared planner that imagines the next road scene and its own path together | Jointly denoises future video latents and ego trajectories within a single driving World Action Model backbone. |
| `Train-Only Plug-in Visual Expert` | A side coach that shapes the planner's internal habit during practice and stays home at test time | Explicitly supervises future planning representations using a frozen visual teacher (DINOv3 features or metric depth) during training while remaining unread by the backbone so it is omitted at inference with zero added planning latency. |
| `Unlabeled Video Scaling` | Learning sharper road habits from raw road video without human path labels | Expands training with 1,000 additional hours of driving videos without human annotations or trajectory supervision, lifting NAVSIM navhard EPDMS by +7.1% from 41.0 to 43.9. |

**Course-Repo Anchors**:
- `upenn-cis6280-world-models-concepts-research` — `analysis/why-ladder/l18-robotics-vla-world-action-models.json`: Covers World-Action Models (WAMs) that decouple or amortize visual world prediction against real-time control latency.
- `stanford-aa203-optimal-learning-control-concepts-research` — `analysis/lectures/15.md`: Grounds sample-support limits and covariate shift when imitation policies lack broad labeled state-action coverage.
- `frontier-signal-atlas` — `analysis/trends/online-render-and-compare-3d-kv-compression.json`: Contrasts DriveMoT's zero-latency train-only visual supervision with ReCoSplat's live inference-time render-and-compare geometric feedback loop.

**Scope limits**: All empirical numbers come strictly from DriveMoT (arXiv:2612.12541, Dec 2026): DriveMoT-DINO reaches 41.0 EPDMS on NAVSIM navhard (+7.6% above the strongest compared driving WAM), scaling to 1,000 additional hours of driving videos without human annotations or trajectory supervision raises navhard EPDMS by +7.1% to 43.9, and the visual expert is omitted at inference with zero added planning latency; the paper also evaluates zero-shot planning on nuScenes, closed-loop HUGSIM driving, and robustness under visual corruptions. Absolute hardware millisecond timings, exact nuScenes/HUGSIM numerical scores, and behavior beyond driving are not claimed here.
