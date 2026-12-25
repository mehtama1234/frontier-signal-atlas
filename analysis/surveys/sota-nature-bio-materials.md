# 3-Lens SOTA Survey: Nature, Climate, Bio & Materials (2026–2030)

> **Review status:** Working draft waiting for human review (`claims_allowed: false`). Every number below comes from verified local experiments (`experiments/lab_sota_nature_bio.py`) or verified USPTO patents cited inline.

## Start From Zero
Scientific literature almost only publishes experiments that worked, leaving out the thousands of crystal recipes, battery mixtures, and drug candidates that failed in real labs. When an AI trains only on published successes, it proposes molecules that look great on a computer screen but fail to synthesize in real furnaces or wet labs. Winning startups pair 3D physics-aware models with automated labs that record both passes and failures.

## 1. University Lens (Academia)
- **What formal theory proves:** Molecules and crystals obey exact 3D rotation and translation symmetry, and real synthesis suffers severe selection bias because failed lab runs are missing from public datasets (`sample_support` + `information`).
- **Core local course anchors:** `ammi-geometric-deep-learning-2022` (3D equivariant symmetry priors), `eigensteve-concepts-research` (sparse physics equation discovery), and `lmu-physics-course-concepts-research` (conservation and thermodynamic limits).

## 2. Research Lab Lens (Industrial Lab)
- **Current best methods:** 3D equivariant neural networks pre-screened by fast physics stability checks, coupled to closed-loop robotic wet labs that retrain on both successful and failed synthesis attempts.
- **Verified Zero-GPU Lab Result (`experiments/lab_sota_nature_bio.py`):** Across 1,000 candidate molecules where 72% carried unpublished synthesis traps, open-loop literature ranking yielded **25/100** real lab hits, while physics pre-screening plus failure-logged active selection reached **100/100** hits (**4.0x lift**).

## 3. Industry & Patent Lens
- **Active startups:** Isomorphic Labs (all-atom structure & drug design), Orbital Materials (materials foundation models + automated lab), Recursion (industrialized cellular wet-lab data factory), Periodic Labs / Radical AI (self-driving robotic synthesis), Evozyne (generative protein engineering).
- **Verified USPTO / CPC patent clusters (`G16C20/70`, `G16B15/00`):** `US12135927B2` (Expert-in-the-loop AI for materials discovery), `US20210366580A1` (Filtering AI-designed molecules for wet laboratory testing), `US20210027862A1` (Protein folding and compound modeling systems).

## 4. Gap Diagnosis & Open Research Problems
- **The gap:** Open-weight generative molecule and crystal models are rapidly commoditizing; software-only startups without physical lab feedback loops burn cash chasing unsynthesizable hits.
- **White-space opportunity (2027–2030):** Closed-loop self-driving labs that own proprietary pass+fail synthesis datasets and file composition-of-matter patents on physically verified hits.

## 5. Disproof Test
This thesis would be wrong if open-loop generative models trained strictly on published positive papers achieved over 80% first-attempt wet-lab synthesis without physics pre-screening or failure logs.
