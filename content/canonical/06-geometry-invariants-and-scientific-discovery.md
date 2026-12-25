---
code: WP-06
pillar_slug: geometry-invariants-and-scientific-discovery
fundamental_limit: sample_support
review_status: draft_awaiting_meaning_review
claims_allowed: false
---

# Why Baking Physical Laws Into Models Beats Blindly Scraping More Data

> Models trained only on public wins fail in real labs; building rotation and conservation laws directly into the model and logging failed experiments cuts wasted bench runs.

## Public Papers Hide Failures — And Physical Laws Never Change
<!-- section:core -->
*Real lab discovery fails when models guess outside seen recipes and ignore 3D symmetry and energy balance.*

**The Question:** Why do computer-designed drugs, battery crystals, and catalysts look so promising on a screen yet fail to form when chemists actually try to make them in a real lab?

Scientific journals almost exclusively publish experiments that worked, leaving thousands of failed mixtures, collapsed crystals, and toxic dead ends sitting unrecorded in lab notebooks. When a generic AI trains only on published winners, it has no map of the failure zones and proposes recipes that cannot be synthesized in real furnaces or glassware. At the same time, real molecules and materials obey exact 3D laws — rotating a molecule in space does not change its energy, and energy is always conserved. Building those physical rules straight into the model and recording every failed lab run alongside every success turns limited physical bench budgets into real discoveries.

## Survivor Bias and Broken Physics Waste Expensive Lab Runs
<!-- section:diagnosis -->
*Why scraping more public papers cannot substitute for physical laws and private failure logs.*

- **Why It Is a Problem:** Teams generate millions of candidate crystals or molecules on computers, only to spend months and millions of dollars in wet labs discovering that most candidates cannot actually be made.
- **Why It Is Hard:** Physical experiments are slow and expensive, so training data in real chemistry and materials is tiny compared with internet text. Worse, public data suffers from severe survivor bias because failed recipes are almost never published.
- **What Works Today:** Building 3D rotation and shift symmetry plus energy-conservation checks directly into the model, pre-screening candidates with fast physics stability tests, and coupling models to automated labs that log every failed synthesis run back into training.

## Five Whys: Tracing Lab Discovery Stalls Down to Missing Sample Support
<!-- section:whys -->
*Five direct cause-and-effect steps from glowing screen predictions to failed lab syntheses.*

1. **Why do AI-proposed molecules and crystals so often fall apart or fail to form in real labs?**
   Because the models were trained almost entirely on published successes and have never seen which chemical paths collapse, clump, or poison themselves in real lab vessels.
2. **Why does scraping more published scientific papers not fix this blind spot?**
   Published journals filter out negative results, so adding more papers only piles up more survivors while leaving the dangerous failure boundaries completely blank.
3. **Why does a generic neural network need far more lab examples than a physics-aware model?**
   A generic model treats a molecule rotated thirty degrees in space as a brand-new object and has to relearn basic 3D geometry from scratch using scarce lab data.
4. **Why do built-in 3D symmetry rules plus private failure logs lift real lab hit rates so dramatically?**
   Built-in symmetry rules eliminate impossible shapes mathematically before a single chemical is mixed, and logging failed runs maps out the exact dead ends so the lab stops repeating them.
5. **What hard limit sits at the bottom?**
   Sample support: a statistical model cannot reliably predict real-world synthesis boundaries in regions where real positive and negative physical examples were never measured.

## Where Built-In Physics Stops Helping — and What Would Disprove This
<!-- section:boundary -->
*The exact boundary between physics-guided pre-screening and unavoidable real-world experimentation.*

- **What Changed:** Leading scientific discovery teams moved from open-loop generative models trained on public databases to 3D symmetry-preserving models coupled directly to closed-loop robotic labs that record both passes and failures.
- **Direct Cause:** Encoding exact 3D geometry shrinks the search space of invalid structures, while feeding failed lab runs back into the model teaches it real-world synthesis traps that public papers omit.
- **Why That Matters:** Scarce furnace, catalyst, and wet-lab budgets produce far more real, physically verified materials per hundred experiments instead of burning cash on paper illusions.
- **Physical Reality:** Atoms obey strict 3D geometry and energy balance regardless of how polished a computer guess looks, and real lab chemistry contains hidden side reactions that only real experiments reveal.
- **Where This Rule Stops:** When a discovery problem is already governed by a fast, exact, well-known equation — or when millions of cheap, unbiased positive and negative measurements already exist — standard data-driven models work without custom closed-loop failure logging.
- **What Would Prove This Wrong:** If an open-loop model trained strictly on published positive papers with no 3D symmetry rules and no failure logs consistently achieved over 80% first-attempt synthesis on novel materials, this sample-support diagnosis would be proved wrong.

## 2026–2031: Closed-Loop Self-Driving Labs Own the Real Scientific Moat
<!-- section:outlook -->
*Open-weight molecule generators commoditize while automated labs owning private pass-and-fail data pull ahead.*

- **What Changes First (2027–2028):** Pharma, battery, and specialty-material labs standardize on physics pre-screeners and automated failure logging before committing bench time to any generated candidate.
- **Next Bottleneck (2028–2030):** As prediction models get faster and cheaper, physical lab throughput — automated synthesis, purification, and measurement — becomes the main bottleneck on discovery speed.
- **What Stays Hard Through 2031:** Complex biological interactions inside living cells and messy multi-step crystal growth will still surprise every computer simulator and require physical confirmation.
- **Everyday 2031 Picture:** Research teams run tight weekly loops where physics-checked models propose ten high-value tests, robotic benches run all ten, and every pass and failure immediately sharpens next week's batch.

## Who Pays: Industrial R&D Teams Pay for Verified Hits, Not Screen Candidates
<!-- section:commercial -->
*Chemical, pharma, and energy companies pay to cut years off real physical development cycles.*

- **Who Buys:** Pharmaceutical drug-discovery teams, battery and semiconductor material makers, catalyst and climate-tech companies, and specialty chemical manufacturers.
- **Winning Product Categories:** Closed-loop self-driving synthesis labs, physics-checked screening engines, and private pass-and-fail experimental data platforms tied to real patent filings.
- **Lasting Advantage vs. Commodity:** Pure software molecule generators trained on public data quickly turn into free commodities; lasting advantage belongs to teams owning private failure records and physically verified composition patents.
- **How Buyers Measure Value:** Buyers measure real first-attempt lab synthesis rates, months saved to a verified working material, and defensible patent ownership on real physical compounds.

*Draft under human review.*
