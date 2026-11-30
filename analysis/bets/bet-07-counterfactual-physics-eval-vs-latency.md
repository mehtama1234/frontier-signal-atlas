# Asynchronous Physics-Conservation Probes for Real-Time World-Action Models

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `incentive_or_proxy_gap` × `waiting_or_movement`

**Hypothesis**: Pairing a direct-action World-Action Model (running under 200 ms) with an asynchronous lightweight physics-conservation and exact-likelihood verifier (checking object permanence, mass consistency, and out-of-distribution drift on sampled keyframes) will catch hallucinated contact plans before execution without re-introducing 800 ms synchronous video-imagination lag.

**Why this is white space**: Robotics labs optimize fast direct-action WAM decoding (Fast-WAM, LingBot-VA) while evaluation researchers build offline post-hoc physics suites (Physics-IQ Verified, WorldModelBench, WorldMark); almost nobody wires lightweight control-systems and conservation probes directly into the live WAM safety loop asynchronously.

**Course mechanisms bounding the bet**:
- `upenn-cis6280-world-models-concepts-research` — **Training-vs-Deployment Latency Split (L18 Fast-WAM 190 ms vs 810 ms) & Self Forcing (L14)**: Synchronous full-frame imagination violates real-time robot control clocks, so physical verification must run asynchronously or on compressed 3D/latent state.
- `stanford-aa203-optimal-learning-control-concepts-research` — **Control-Invariant Safe Sets & Receding-Horizon Fallback (L11)**: An asynchronous verifier only guarantees safety if the fast inner controller remains inside a control-invariant buffer long enough for the slower probe to trigger a safe fallback.

**2-Week Falsifiable Prototype**: Run a PushT / simulated tabletop gripper with a fast 190 ms action policy plus an asynchronous 2 Hz latent/3D conservation probe (checking object area/mass constancy and exact flow likelihood); inject synthetic visual distractors and contact-hallucination perturbations and measure unsafe-grasp interception rate vs. end-to-end latency.

**Kill Criteria (Disproof Test)**: Kill if the asynchronous probe catches fewer than 70% of injected contact/permanence violations before collision, or if false-positive fallback triggers degrade nominal task throughput by more than 15%.
