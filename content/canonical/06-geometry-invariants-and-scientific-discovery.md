---
code: WP-06
pillar_slug: geometry-invariants-and-scientific-discovery
fundamental_limit: sample_support
review_status: draft_awaiting_meaning_review
claims_allowed: false
---

# Why Baking Physical Laws Into Models Beats Blindly Scraping More Data

> Models trained only on public wins fail in real labs; building physical laws into the model and logging failed experiments cuts wasted furnace and bench runs.

## Real Lab Measurements Are Too Scarce to Learn Physics by Brute Force
<!-- section:core -->
*Standard predictors treat a rotated molecule as a brand-new puzzle and drift into physically impossible answers outside past data.*

**The Question:** Why do general AI models trained on millions of research papers still propose materials and drugs that fail when tested in a real furnace or wet lab?

The number of possible molecular shapes, crystal structures, and temperatures is astronomically larger than the experiments humanity has ever run. Worse, published papers report mostly successful experiments while hiding thousands of failed lab runs. Standard models memorize raw coordinates and only see past wins, so they break basic conservation laws and repeat dead-end recipes. Building known physical laws — such as rotation symmetry and conservation of energy — directly into the model and logging every failed lab run cuts wasted experiments dramatically.

**Worked Example:** Suppose a lab has budget for 100 furnace runs. A model trained only on public wins proposes 100 recipes, 85 of which fail for known instability reasons that were never published — yielding 15 working materials. When the lab logs every failed run and enforces rotation and energy laws inside the model, dead-end regions are ruled out early, lifting real working materials from 15 to over 35 in the exact same 100 furnace runs.

**Careful:** Built-in physical symmetry never replaces wet-lab testing; real impurities, container effects, and side reactions still have to be verified on real hardware.

## Unconstrained Predictors Violate Basic Conservation Laws Outside Seen Data
<!-- section:diagnosis -->
*Why scraping public papers alone hits a hard wall at the real laboratory bench.*

- **Why It Is a Problem:** Models that ignore physical symmetry and lack records of failed experiments send expensive wet labs and furnaces chasing impossible or unstable candidates.
- **Why It Is Hard:** Real physical experiments take hours, chemicals, and costly instruments, so teams can never run enough lab trials to teach a model every angle, shift, and temperature by brute force.
- **What Works Today:** Encoding exact 3D rotation symmetry and energy conservation directly into the model architecture, pairing predictions with automated lab benches, and saving every failed run turns sparse measurements into reliable discovery.

## Five Whys: From Failed Lab Recipes Down to Sparse Physical Examples
<!-- section:whys -->
*Five direct steps showing why built-in physical laws and failed-run records outperform blind data scraping.*

1. **Why do standard AI predictors fail on new molecules or unseen physical conditions?**
   They memorize raw coordinates instead of the physical laws that stay identical when an object rotates or moves in space.
2. **Why can teams not simply run enough lab tests to cover every possible case?**
   Possible combinations of atoms, pressures, and temperatures grow explosively while real lab tests cost real time and money.
3. **Why do unconstrained physics predictors blow up over long simulations?**
   Tiny violations of energy or mass conservation accumulate at every step until the predicted numbers diverge into nonsense.
4. **Why does building symmetry directly into the model save huge amounts of lab data?**
   One real measurement automatically teaches the model every rotated and shifted version of that exact same physical object.
5. **What hard limit sits at the bottom?**
   Too Few Examples: real-world laboratory measurements are scarce, so built-in physical laws and logged failed runs must guide every new experiment.

## Where Built-In Physics Wins — and Where Real Lab Benches Remain Essential
<!-- section:boundary -->
*The exact test that would prove symmetry rules and failed-run logs unnecessary.*

- **What Changed:** Leading science and biology models bake 3D physical symmetries and conservation laws directly into their structure and train continuously on both successful and failed lab experiments.
- **Direct Cause:** Built-in symmetry prevents the model from wasting capacity re-learning rotated copies of the same molecule, and failed-run logs mark exact regions of chemistry that do not work in real hardware.
- **Why That Matters:** Labs spend far fewer furnace cycles and chemical batches per real working discovery.
- **Physical Reality:** Physical laws such as rotational invariance and energy conservation hold identically everywhere in 3D space; violating them guarantees errors outside the training set.
- **Where This Rule Stops:** Symmetry and conservation alone do not capture messy real-world impurities, synthesis equipment quirks, or unexpected side reactions — direct wet-lab validation remains mandatory.
- **What Would Prove This Wrong:** If an unconstrained model trained only on public papers matched the real-world lab hit rate of a symmetry-constrained, failed-run-trained model across 1,000 novel syntheses, this limit would not bind.

## 2026–2031: From Paper-Trained Predictors to Closed-Loop Discovery Labs
<!-- section:outlook -->
*Automated synthesis benches and private failed-run databases become the decisive advantage in bio and materials.*

- **What Changes First (2027–2028):** Rotation-safe molecular and crystal predictors become standard tools across pharmaceutical, battery, and catalyst research teams.
- **Next Bottleneck (2028–2030):** Wet-lab bench throughput, automated sample handling, and clean capture of failed synthesis conditions become the primary bottlenecks.
- **What Stays Hard Through 2031:** Physical chemistry and biology still require real-world testing under real impurities, temperatures, and biological complexity.
- **Everyday 2031 Picture:** Discovery labs run tight automated loops where physics-grounded models propose candidates, robotic benches test them, and every pass and failure feeds directly back into the next round.

## Who Pays: Pharma, Materials, Battery, and Chemical R&D Leaders
<!-- section:commercial -->
*Science teams pay for higher real-world hit rates per 100 lab runs, not glossy paper benchmarks.*

- **Who Buys:** Drug discovery teams, battery and semiconductor materials labs, specialty chemical makers, and energy-catalyst researchers.
- **Winning Product Categories:** Physics-grounded molecular and materials predictors, closed-loop automated bench software, and structured failed-experiment data platforms.
- **Lasting Advantage vs. Easy-to-Copy Tools:** Models trained only on free public papers are easy to copy; private databases of failed physical experiments and patented sensor-lab loops compound in value every month.
- **How Buyers Measure Value:** Measured directly in real working molecules or materials found per 100 physical bench or furnace runs and months shaved off discovery cycles.

*Draft under human review.*
