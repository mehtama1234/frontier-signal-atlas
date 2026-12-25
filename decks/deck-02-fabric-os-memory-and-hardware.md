# FabricOS: Cutting the Wait on Memory in Live AI

> Moving stored numbers takes more time than doing the math; smaller numbers and serving users in groups cut that wait.
>
> **Review Gate:** `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`
>
> This talk explains why AI chips spend most of their time waiting for data when writing answers one word at a time. It is written for systems, hardware, and infrastructure teams, with or without a chip-design background.

---
## 1. Smaller Numbers and Grouped Users Cut the Chip's Wait for Data
*FabricOS Architecture Brief*

**Why does a computer chip that can multiply billions of numbers in a split second still answer one person slowly?**

Because fetching stored numbers across wires from main memory takes far longer than multiplying them on the chip, so the math circuits sit idle waiting for data on every single word.

- Binding limit: waiting for data to move across wires from memory to the math circuits.
- This synthesis covers 2 core topics, 16 evidence-pinned trends, and 6 pinned research papers.
- A exact, repeatable laptop simulation tests 16-bit versus 4-bit numbers and single-user versus 32-user serving.
- Every claim stays at `review_status: draft_awaiting_meaning_review` and `claims_allowed: false` until a human completes Meaning Review.

> **Speaker Notes:** Introduce FabricOS to systems, hardware, and infrastructure teams. FabricOS is this project's platform plan for serving AI answers around memory limits. Pinned evidence means each claim names its source file and a SHA-256 fingerprint that changes if the file changes.

---
## 2. Why Faster Math Circuits Sit Idle During Single-User Replies
*The Memory-Wire speed Slowest step*

**Why do faster math circuits fail to speed up single-user text generation?**

When generating one word at a time for a single user, the chip spends almost all its time waiting for model numbers and conversation notes to cross the memory wires, leaving faster math units sitting idle.

- Most of the chip's math circuits wait idle while numbers travel from main memory.
- Buying faster math circuits does not help a chip whose slowest step sits on the memory wires.
- Shrinking the size of each stored number or sharing one memory trip across a group of users directly cuts the wait.

> **Speaker Notes:** Explain that to write each new word, the chip pulls billions of stored numbers from main memory plus the saved notes from the conversation so far. A batch is simply a group of users whose next words the chip computes in a single shared memory trip.

---
## 3. Five Causal Steps From Stored Weights to Idle Math Units
*Root Cause Chain*

**Why does writing one word at a time force a chip to reread billions of numbers over and over?**

1. **Why must the chip read the whole model just to pick one word?**
   Picking a single next word multiplies the current conversation state against every layer's stored numbers.
2. **Why does reading those numbers take longer than multiplying them?**
   Sending electrical signals across wires between main memory and the processor takes far more time and energy than multiplying numbers already inside the processor.
3. **Why does a longer conversation slow every new word further?**
   Each earlier word leaves saved notes in memory that the chip must also fetch again for every new word.
4. **Why does one user's long prompt delay other users?**
   Reading a long question ties up the chip's memory wires, forcing other users waiting for their next word to queue behind it.
5. **Why does this hit a hard physical limit?**
   The speed of moving bytes over wires caps live answer speed, not raw math speed, until you shrink the bytes moved per word.

> **Speaker Notes:** Highlight the fifth step: waiting on data movement. A byte is a small unit of stored data. That physical cap stays in place until you reduce the bytes moved for each word.

---
## 4. Shrinking Bytes Moved Per Math Step Keeps Circuits Busy
*How Modern Serving Fixes Work*

**Why do compact numbers, fused steps, and shared prompt notes speed up live serving together?**

Each change reduces how many bytes must cross the slow memory wires for each math operation, keeping intermediate results inside fast on-chip memory and reusing work across users.

- Serving software merges memory-heavy steps so intermediate results stay in fast on-chip memory instead of bouncing back to main memory.
- Models store numbers using fewer bits while protecting the few channels that carry unusually large values.
- Systems separate reading the initial question from writing words one by one, and reuse saved notes whenever prompts share the same opening.

> **Speaker Notes:** Walk through the four levers: store numbers with fewer digits, pack saved conversation notes tightly, separate question reading from word writing, and group many users into each step. Once fewer bytes cross the wire per math step, the math circuits stay busy.

---
## 5. Where Universities, Research Labs, and Companies Diverge on Serving
*Three-Angle Reality Across field findings*

**Why do low-bit rounding and paged memory still break on real production workloads?**

- Outlier-Aware Low-Bit Number Packing (AWQ, scale-balancing rounding & SVDQuant): storing numbers with few bits while protecting rare large values. Status: in use at companies. Limit: information lost in rounding.
- Paged Saved Prompt Memory, Attention Sinks & Unified Long-Context Serving: storing conversation notes in small fixed blocks. Status: growing fast. Limit: waiting for data to move.
- Hardware-Co-Designed Edge Search, Patch fast on-chip memory & Ahead-of-Time Codegen: designing software and chip hardware together for small devices. Status: in use at companies. Limit: fixed hardware boundaries.
- Chip-Program Compilers, chip-level math code Graphs & IO-Aware Hardware Execution: tools that arrange chip steps to cut data movement. Status: in use at companies. Limit: waiting for data to move.

- **Outlier-aware low-bit numbers:** Storing numbers with few bits while protecting rare large values is in company use, bounded by information lost in rounding.
- **Paged saved prompt memory:** Storing conversation notes in small fixed blocks removes wasted slots, though million-word agent logs still hit memory movement limits.
- **Hardware-software co-design for edge devices:** Designing software and chip memory together for small devices is in company use, bounded by fixed hardware limits.
- **Chip-step compilers and graph capture:** Tools that arrange chip steps to cut data movement are in company use, still bounded by memory wire speed.

> **Speaker Notes:** Point out the practical gaps. Low-bit numbers cut memory traffic, yet careless rounding quietly hurts reasoning unless rare large-value channels are handled carefully. Similarly, paged prompt memory removes empty-slot waste, yet huge agent histories still outgrow one GPU's fast memory.

---
## 6. Four-Bit Numbers Cut Single-User Wait 4x and Batching Lifts Output 32x
*Laptop Simulation Results*

**Why does batching 32 users take the exact same step time as serving 1 user in the simulation?**

Because the chip spends that 41.79 milliseconds hauling the model's stored numbers from memory, and once those numbers arrive on the chip, multiplying them for 32 users instead of 1 fits inside the same trip.

- 1 user with standard 16-bit numbers: 41.79 milliseconds per word.
- 1 user with compact 4-bit numbers: 10.45 milliseconds per word—a 4.0x speedup.
- 32 users served together with 16-bit numbers: 41.79 milliseconds per step, writing one word for every user in the group for 32.0x total output.

> **Speaker Notes:** State clearly that every number here comes from a small laptop simulation of a chip, not a measurement of live data-center hardware. Anyone can rerun `python3 labs/run_all_labs.py` to reproduce these exact numbers.

---
## 7. FabricOS Schedules Serving Around Memory Speed and Safe Logs
*Platform System design*

**Why does FabricOS combine traffic-aware routing with majority-vote state logs?**

Splitting question reading from word writing, sharing prompt notes, and routing by traffic only hold up under load if shared routing records stay consistent via majority-vote consensus and one-time action IDs.

- Live workspace views cover the fabric planner, laptop labs, and production operations.
- This avoids buying faster math chips while single-user writing still stalls on memory wires.
- Near-term engineering plan: test traffic-aware routing, shared prompt notes, and safe majority-vote handoffs in the Fabric planner within two weeks.

> **Speaker Notes:** Explain that traffic-aware routing picks the serving setup suited to the current workload, while Raft consensus lets multiple servers agree on shared records by majority vote so retried calls never execute twice.

---
## 8. Where Shrinking Numbers Stops Speeding Up Serving
*Exact Causal Boundary*

**Why do 4-bit numbers stop making serving faster once user groups grow large enough?**

When a batch of users or a long prompt gives the math circuits enough multiplications to stay completely busy, the math units—not the memory wires—become the slowest step, so shrinking stored numbers no longer helps.

- With large enough user groups or long questions read all at once, math units fill up first.
- From that point on, raw math speed sets the pace rather than memory wire speed.
- Four stress-test benchmarks in this repository record where this crossover happens.

> **Speaker Notes:** Be crisp on the crossover: compact numbers only speed up work while the chip is waiting on memory. Once the math circuits are 100% busy, shrinking numbers further stops helping speed.

---
## 9. How to Disprove This Memory-Wall Thesis
*Disproof Test and Stop Rules*

**Why would doubling math speed while holding memory speed fixed test whether memory is truly the slowest step?**

If you double raw math speed without changing memory wire speed and single-user time per word still drops by nearly half, then the chip was waiting on math, not on memory—disproving the claim.

- Disproof test: double math speed while keeping memory speed fixed; if single-user time per word falls by nearly half, memory movement is not the slowest step.
- Operational stop rule: drop traffic-based switching if moving saved notes adds over 15 milliseconds, or fails to beat the best fixed setup by 20% within time targets.
- All findings remain `review_status: draft_awaiting_meaning_review` with `claims_allowed: false` until human sign-off.

> **Speaker Notes:** Explain that the disproof test isolates math speed alone. If time per word falls by half when only math speeds up, this talk's main claim is wrong. Also note that useful output counts only requests finishing within their wait time targets.

---
## 10. How AI Serving Infrastructure Evolves From 2026 to 2031
*Five-Year Forecast*

**Why will raw GPU rental make cheap to copy while memory-aware routers and compilers gain lasting value?**

As compact number formats and separated reading-and-writing pools become standard, the durable advantage shifts to software that packs memory tightly and routes each request to the smallest pool that meets its wait time target.

- **2027–2028:** Splitting question reading from word writing, sharing saved prompt notes, and defaulting to compact 4-bit numbers become standard practice.
- **2028–2030:** As single-chip math speeds up, wires between chips, rack cooling, and electrical grid power become the next capacity ceiling.
- **Likely buyers:** Cloud providers, high-traffic AI app companies, device makers, and company platform teams cutting monthly GPU bills.
- **Market structure:** Untuned GPU rental makes cheap to copy, while memory-aware routers, shared context engines, and chip compilers hold value.

> **Speaker Notes:** State plainly that this slide is a forecast and market view, not a measured result. Clarify that a GPU is the graphics chip most AI serving runs on today.

---
## 11. Reproducing the Memory Simulation and Checking Your Workload
*Practical Next Steps*

**Why should infrastructure teams test whether their own serving jobs are memory-bound or math-bound before buying hardware?**

Running a quick chip speed ceiling check tells a team immediately whether it needs smaller number formats and batching—or more raw math capacity.

- Read the companion whitepaper on memory wire speed, serving, and hardware co-design.
- Inspect the tracked failure modes packets and primary papers findings.
- Run the memory-traffic laptop simulation on your own machine with no graphics card needed.
- Complete Meaning Review in the checklist before publishing or citing any claim.

> **Speaker Notes:** Close with one concrete action: run `python3 labs/run_all_labs.py` to reproduce the exact simulation numbers, then complete Meaning Review on one trend packet in the Workbench.

---

*Draft under human review (`review_status: draft_awaiting_meaning_review`, `claims_allowed: false`).*
