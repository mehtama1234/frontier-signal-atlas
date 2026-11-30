# Critical-Slowing-Down Monitors for Coupled Multi-Agent & Algorithmic Market Cascades

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `boundary_constraint` × `feedback_or_delay`

**Hypothesis**: Tracking rising autocorrelation and cross-agent phase alignment (order-parameter variance) provides earlier warning of sudden algorithmic herding or flash cascades than monitoring mean price or average error alone.

**Why this is white space**: Platform monitoring tracks aggregate averages that look calm right up to a critical coupling threshold, whereas statistical physics shows variance and recovery time spike before the flip.

**Course mechanisms bounding the bet**:
- `lmu-physics-course-concepts-research` — **Ising critical susceptibility & Kuramoto synchronization threshold K_c**: Coupled systems stay macroscopically quiet below K_c and lock globally once coupling crosses the threshold.
- `mit-game-theory-concepts-research` — **Repeated-game trigger thresholds**: Small changes in monitoring delay or discount factor can flip a whole population between competitive and collusive regimes.

**2-Week Falsifiable Prototype**: Simulate a 100-agent coupled pricing/recommendation loop with slowly increasing cross-agent imitation weight; test whether lag-1 autocorrelation and order-parameter variance cross an alert threshold before the macroscopic cascade occurs.

**Kill Criteria (Disproof Test)**: Kill the bet if false-alarm rates exceed 30% under normal exogenous demand shocks or lead time is too short to intervene before lock-in.
