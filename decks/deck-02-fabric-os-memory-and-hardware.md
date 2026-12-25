# DECK-02: FabricOS: Cutting the Wait on Memory in Live AI

> **Moving stored numbers takes more time than the math. Smaller numbers and serving users in groups cut that wait.**
>
> This talk explains why AI chips spend most of their time waiting for data when they write answers one word at a time. It is for systems, hardware and infrastructure teams, and for anyone who pays for AI serving. You will learn what the chip waits on, which changes cut the wait, and where those changes stop helping.
>
> **For:** Systems, Hardware & Infrastructure Teams · **Length:** about 25 minutes, 11 slides · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` (no claim is approved until a person finishes the Meaning Review)

---
## Slide 1: FabricOS: Cutting the Wait on Memory in Live AI
*Track talk · DECK-02 · about 2.0 minutes*

**Smaller numbers and grouped users cut the chip's wait for data.**

- Fundamental limit: waiting for data to move. The chip must wait for numbers to travel from memory before it can do the math.
- This talk covers 2 topics (Measured) and 16 trends with pinned evidence (Measured).
- A laptop lab, `lab02_memory_bandwidth_roofline`, tests the main idea. The talk also draws on 6 pinned papers (Measured).
- Every claim here is still a draft awaiting human review: `draft_awaiting_meaning_review`, `claims_allowed = false`.

> **Speaker Notes:** Introduce FabricOS to systems, hardware and infrastructure teams. FabricOS is this project's platform plan for serving AI answers. Start with the plain question: why does a fast chip still answer one person slowly? Pinned evidence means each claim names its source file and a fingerprint code. The code shows that the file has not changed since someone read it.

---
## Slide 2: Chips Wait on Memory
*The problem · about 2.5 minutes*

**Why do fast computer chips spend most of their time waiting when they write one word at a time?**

- Problem: most of the chip's math circuits sit idle. They wait for numbers to arrive from memory.
- Why it is hard: faster math circuits do not help a chip that spends its time waiting for data on the wires.
- Everyday words for this talk: wires, memory, trip, batch, wait.

> **Speaker Notes:** Chips can multiply billions of numbers in a split second. Yet answering one person still feels slow and costly. To write each new word, the chip pulls billions of stored numbers across narrow wires from main memory. It also pulls the saved notes from the conversation so far. While those numbers travel, the math circuits wait. A batch is a group of users whose next words the chip writes in one step.

---
## Slide 3: Five Whys: Why Moving Bytes Caps Live Answer Speed
*Root cause, step by step · about 3.0 minutes*

**Five cause-and-effect steps, each one leading to the next.**

- First cause: to pick one word, the chip must haul the full set of stored numbers from main memory.
- Second cause: sending signals over wires between memory and processor takes far more time and power than multiplying numbers inside the processor.
- Third cause: each earlier word leaves saved notes in memory. The chip must fetch those notes again for every new word.
- Fourth cause: reading a long question ties up the chip. Users waiting for their next word queue for the memory wires.

> **Speaker Notes:** The fifth why names the limit at the bottom: waiting on data movement. The speed of moving bytes over wires caps live answers, not raw math speed. A byte is a small unit of stored data. The cap stays until you shrink the bytes moved for each word.

---
## Slide 4: Smaller Numbers Cut Memory Traffic
*How the fix works · about 3.0 minutes*

**Once fewer bytes cross the wire for each math step, the math circuits stay busy.**

- What changed: serving software now merges memory-heavy steps and stores the model's numbers with fewer bits.
- It splits reading the question from writing words. It reuses saved notes for prompts that share an opening.
- Direct cause: merged steps keep middle results in fast memory on the chip. Shared saved notes stop the chip from reading the same long prompt again for each worker.
- Underlying rule: hauling billions of stored numbers from main memory takes far longer than multiplying them. So fast math circuits sit idle during single-word replies.

> **Speaker Notes:** Walk across the diagram from left to right. First, store numbers with fewer digits. Second, pack the saved conversation notes tightly. Third, separate reading a question from writing one word at a time. Fourth, group many users into each step. Each of these cuts the bytes moved per word. Once fewer bytes cross the wire for each math step, the chip's math circuits stay busy.

---
## Slide 5: Memory: Theory vs. Live Use
*Three views: universities, research labs, companies · about 3.0 minutes*

**Main gaps across the 16 pinned trends in this area (Measured).**

- Outlier-Aware Low-Bit Quantization (AWQ, SmoothQuant & SVDQuant): storing numbers with few bits while protecting rare large values. Status: in use at companies. Limit: information lost in rounding.
- Paged Saved Prompt Memory, Attention Sinks & Unified Long-Context Serving: storing conversation notes in small fixed blocks. Status: growing fast. Limit: waiting for data to move.
- Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen: designing software and chip hardware together for small devices. Status: in use at companies. Limit: fixed hardware boundaries.
- Kernel Compilers, CUDA Graphs & IO-Aware Hardware Execution: tools that arrange chip steps to cut data movement. Status: in use at companies. Limit: waiting for data to move.

> **Speaker Notes:** Gap for low-bit quantization (`sha256:54ab8998`). Storing weights with few bits cuts memory traffic. Weights are the model's stored numbers. But careless rounding can quietly harm reasoning and rare code cases. This happens unless the few channels with large values are smoothed or handled apart. Gap for paged prompt memory (`sha256:c05ddee7`). Paging stores notes in small blocks and removes wasted empty slots. But agent records of a million tokens still outgrow the fast memory of one GPU. A token is a word piece, and a GPU is the graphics chip most AI runs on. Fixing that needs separate retrieval, without losing recall of single facts in long text.

---
## Slide 6: Simulated Check: 4-Bit Numbers Cut Single-User Wait Time 4.0x
*Lab results (Simulated) · about 2.5 minutes*

**Writing for one user waits on memory (Simulated). Compact 4-bit numbers cut the wait about 4x, and serving 32 users together gives about 32x the output (Simulated).**

- 1 user, standard 16-bit numbers: 41.79 milliseconds per word (Simulated).
- 1 user, compact 4-bit numbers: 10.45 milliseconds per word (Simulated).
- 32 users served together, 16-bit numbers: 41.79 milliseconds per step (Simulated). Each step writes one word for every user in the group.
- Speed-up from 4-bit numbers for one user: 4.0x (Simulated).

> **Speaker Notes:** Every number on this slide comes from a small laptop simulation of a chip. It is not a measurement of real hardware. Rerun it with `python3 labs/run_all_labs.py`; it gives the same numbers each time. The bit count says how much storage each stored number uses. Fewer bits mean fewer bytes to move for each word. The group of users shares one trip of the stored numbers per step, so the step time stays the same.

---
## Slide 7: FabricOS: Serving Built Around Memory
*Platform plan · about 2.5 minutes*

**FabricOS plans AI serving around memory speed. It splits question reading from word writing, shares prompt notes, stores small numbers and routes each request by traffic. It keeps shared records with Raft, so agent fleets grow without stalls or repeated actions.**

- Live workspaces: `/fabric`, `/labs`, `/operations`.
- Failure it avoids: buying faster math while single-user writing still waits on the wires to memory off the chip.
- Next 2-week target (Planning estimate): test traffic-aware routing, shared prompt notes and safe majority-vote handoffs in the Fabric planner.

> **Speaker Notes:** FabricOS is this project's platform plan for serving AI answers. Traffic-aware routing picks a serving setup that suits the current traffic pattern. Raft is a method that lets several computers agree on shared records by majority vote. The plan also asks that a repeated request has the same effect as one request. So a retried tool call does not run its side effect twice.

---
## Slide 8: Where This Rule Holds, and Where It Stops
*Exact boundary · about 2.0 minutes*

**The direct cause and its limits, with no shortcuts.**

- Where the rule stops: with large enough user groups, or long questions read at once, the math units fill up first. Then smaller numbers stop speeding things up.
- Limit behind this boundary: waiting for data to move.
- Linked stress tests: 4 benchmarks recorded in this repo (Measured).

> **Speaker Notes:** The rule holds while the chip waits on memory. Large user groups and long questions give the math units enough work to fill them. From that point the math units set the pace. Shrinking the stored numbers then no longer speeds up the work.

---
## Slide 9: What Would Prove This Wrong?
*Disproof test and stop rules · about 2.5 minutes*

**Double the math speed and keep memory speed fixed. If single-user time per word then falls by nearly half, memory movement is not what the chip waits on.**

- Stop rule: drop traffic-based switching if moving saved notes adds more than 15 ms (Planning estimate).
- Also drop it if it fails to beat the best fixed setup by at least 20% in useful output (Planning estimate).
- Review status: `draft_awaiting_meaning_review` (`claims_allowed = false`). No claim here is approved yet.

> **Speaker Notes:** The disproof test changes only the math speed. If the time per word falls by nearly half, the chip was waiting on math, not on memory. Then this talk's main claim is wrong. In the stop rule, ms means milliseconds. Useful output counts the requests that finish within their time targets.

---
## Slide 10: Memory Hardware Outlook (2026–2031)
*Forecast, 2026–2031 · about 2.5 minutes*

**Forecast: by 2031, AI serving may route each request to the smallest, fastest pool of chips. It may also reuse shared context across thousands of users at once.**

- Forecast for 2027–2028: serving clusters may make three habits standard. They would split question reading from word writing, share saved prompt notes, and use compact 4-bit numbers by default (Planning estimate).
- Forecast for 2028–2030, the next limit: as chip math speeds up, wires between chips, rack cooling and grid power may cap total serving capacity.
- Likely buyers: cloud providers, AI app companies with heavy daily traffic, device makers, and company platform teams that want lower monthly GPU bills.
- Market view: renting raw, untuned GPU time may become a low-margin commodity.

> **Speaker Notes:** Say plainly that this slide is a forecast and a market view, not a result. Possible products are routers that know memory limits, shared prompt-memory systems, automatic compilers for new chips, and compact runtimes for phones, cars and laptops. A GPU is the graphics chip most AI serving runs on.

---
## Slide 11: Practical Checks Before Adopting Serving and Hardware Systems
*Next steps · about 2.0 minutes*

**Full whitepaper: `whitepapers/wp-02-memory-bandwidth-serving-and-hardware-codesign.md`.**

- Read WP-02: Why Moving Data Costs More Time Than Doing the Math on Modern Chips.
- Open all 16 trend packets (Measured) and the 6 pinned papers (Measured). A trend packet is the record file for one trend.
- Run the laptop lab `lab02_memory_bandwidth_roofline` on your own machine. It needs no graphics card.
- Before anyone publishes a claim, complete human Meaning Review in the Workbench.

> **Speaker Notes:** Close with one concrete step. First, run `python3 labs/run_all_labs.py` and check that the lab numbers from this talk come back. Then pick one trend packet and complete its Meaning Review in the Workbench. Meaning Review is a person checking what a claim means before anyone may publish it. Take questions about real serving problems where the chip waits on memory.
