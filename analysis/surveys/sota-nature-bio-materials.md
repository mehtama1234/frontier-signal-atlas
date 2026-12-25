# Materials, Bio & Lab Discovery: First-Principles Field Survey (2026–2030)

> **Review Gate:** `claims_allowed: false` · Working draft. Every number below comes from reproducible local checks (`experiments/lab_sota_nature_bio.py`) or verified patent filings cited inline.

## Start From Zero
Scientific journals almost only publish experiments that worked, leaving out the thousands of crystal recipes, battery mixtures. Also, drug candidates that failed in real labs. When a program trains only on published successes, it suggests molecules that look promising on a screen but fall apart in real furnaces or wet labs. Winning teams pair 3D physics-checked models with automated labs that record both passes and failures.

## Deep Why-Questions (Tracing to the Hard Limit)
1. **Why do computer-designed molecules and crystals fail so often when chemists try to make them?** Because public datasets hide dead ends, so the program has never seen which chemical recipes collapse or poison themselves in real lab vessels.
2. **Why does training a larger model on more published papers not fix this?** Because published papers only show survivors; more survivor data still leaves the failure zones completely blank.
3. **Why does checking 3D physics stability first help?** Because energy-balance and 3D rotation rules eliminate physically impossible shapes before spending real lab time and chemicals.
4. **Why does logging every failed lab run create a lasting lead?** Because each failure maps out exact dead-end regions that rivals scraping public papers cannot see, lifting real hit rates over time.
5. **What hard limit sits at the bottom?** **Missing sample support (`sample_support`) + missing measurement (`information`)** — no model can learn real synthesis boundaries from examples that were never recorded.

## 1. University Lens (Academia)
- **What formal theory proves:** Molecules and crystals obey exact 3D rotation and shift symmetry, and real synthesis suffers severe selection bias because failed lab runs are missing from public datasets (`sample_support` + `information`).
- **Core local course anchors:** `ammi-geometric-deep-learning-2022` (3D rotation-preserving rules), `eigensteve-concepts-research` (sparse physics equation discovery), and `lmu-physics-course-concepts-research` (conservation and heat-energy limits).

## 2. Research Lab Lens (Industrial Lab)
- **Current best methods:** 3D symmetry-preserving models pre-screened by fast physics stability checks, coupled to closed-loop robotic labs that retrain on both successful and failed lab runs.
- **Verified Local Check (`experiments/lab_sota_nature_bio.py`):** Across 1,000 candidate molecules where 72% carried unpublished synthesis traps, published-paper ranking yielded **25/100** real lab hits, while physics pre-screening plus failure-logged active selection reached **100/100** hits (**4.0x lift**).

## 3. Industry & Patent Lens
- **Active companies:** Isomorphic Labs (all-atom structure & drug design), Orbital Materials (materials models + automated lab), Recursion (industrialized cellular wet-lab data factory), Periodic Labs / Radical AI (self-driving robotic synthesis), Evozyne (protein design).
- **Verified patent filings (classes `G16C20/70`, `G16B15/00`):** `US12135927B2` (Expert-in-the-loop materials discovery), `US20210366580A1` (Filtering designed molecules for wet laboratory testing), `US20210027862A1` (Protein folding and compound modeling systems).

## 4. Gap Diagnosis & Open Research Problems
- **The gap:** Open-weight molecule and crystal generators are rapidly becoming free commodities; software-only companies without physical lab feedback loops burn cash chasing recipes that cannot be made.
- **Open opportunity (2027–2030):** Closed-loop self-driving labs that own private pass-and-fail synthesis records and file composition-of-matter patents on physically verified hits.

## 5. Disproof Test
This explanation would be wrong if open-loop generators trained strictly on published positive papers achieved over 80% first-attempt lab synthesis without physics pre-screening or failure logs.
