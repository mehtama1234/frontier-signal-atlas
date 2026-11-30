# Synthesizability-Gated Active-Learning Funnel for Generative Materials & Protein Design

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `feedback_or_delay` × `sample_support`

**Hypothesis**: Inserting a cheap synthesizability + precursor-cost filter trained on logged negative wet-lab failures between generative crystal/protein proposals and DFT/bench assays triples realized lab hit rate per furnace-week.

**Why this is white space**: Generative science papers optimize virtual thermodynamic/structure metrics while discarding failed synthesis attempts, leaving physical labs flooded with unsynthesizable top-ranked candidates.

**Course mechanisms bounding the bet**:
- `frontier-signal-atlas` — **GNoME 2.4M virtual predictions vs. wet-lab synthesis funnel**: Physical assay throughput is 10^4–10^6× slower than neural generation, making false-positive filtering decisive.
- `ammi-geometric-deep-learning-2022` — **Equivariant molecular priors under sparse experimental labels**: Geometric symmetries improve sample efficiency but cannot infer missing experimental failure modes without negative labels.

**2-Week Falsifiable Prototype**: Simulate a 10,000-candidate materials funnel with realistic DFT cost and 15% physical synthesizability, comparing (A) stability-only ranking vs. (B) active-learning synthesizability filter updated on both pass and fail lab outcomes.

**Kill Criteria (Disproof Test)**: Kill the bet if negative-label logging adds <1.5× improvement in realized physical hits per 100 furnace runs.
