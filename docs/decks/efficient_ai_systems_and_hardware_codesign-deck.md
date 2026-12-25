---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Efficient AI Systems, Compression & Hardware Co-Design
## What works today, where it breaks, and the hard limit underneath

This deck explains how engineers make AI programs run faster and cheaper on real chips. It is for anyone who pays for, plans or judges AI systems, with or without a technical background. Across 10 subtopics (Measured), you will learn what each method changes, which limit it meets. Also, which test would show that it fails.

- **Subtopics in this deck:** 10 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 2
  - Boundary Constraint (`boundary_constraint`): 2
  - Waiting or Movement Limit (`waiting_or_movement`): 4
  - Feedback or Delay Limit (`feedback_or_delay`): 1
  - Incentive or Proxy Gap (`incentive_or_proxy_gap`): 1
- **How far each subtopic has come (Measured):**
  - `bottlenecked`, stopped by a hard physical, data or checking limit: 1
  - `deploying`, in use in real company systems: 5
  - `inflecting`, moving from lab tests into early real use: 4
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `fc28aebe61e1019b`.

<!-- Speaker Notes: This deck covers Efficient AI Systems, Compression & Hardware Co-Design. It holds 10 subtopics (Measured). They draw on 2 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Efficient AI Systems, Compression & Hardware Co-Design: The Core Problem and What Works Today

### What You Need to Know First

Running modern AI programs costs a lot of time and electricity. Most of that cost comes from chips moving stored numbers out of memory, not from the multiplication itself. This topic studies four ways to cut that cost. Engineers store numbers in fewer bits. They reuse calculations that many requests share. They skip entries that are zero. They also shape software loops to fit the exact layout of the chip. Every speed trick gives up something: precision, memory space or extra routing work. A speedup helps in real use only when it removes the exact wire or memory wait that slows the chip now.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Outlier-Aware Low-Bit Quantization (AWQ, SmoothQuant & SVDQuant) | `deploying` | Information Limit (`information`) |
| 2 | Paged Saved Prompt Memory, Attention Sinks & Unified Long-Context Serving | `inflecting` | Waiting or Movement Limit (`waiting_or_movement`) |
| 3 | Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen | `deploying` | Boundary Constraint (`boundary_constraint`) |
| 4 | Kernel Compilers, CUDA Graphs & IO-Aware Hardware Execution | `deploying` | Waiting or Movement Limit (`waiting_or_movement`) |
| 5 | Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning | `bottlenecked` | Waiting or Movement Limit (`waiting_or_movement`) |
| 6 | Sparse Mixture-of-Experts Routing & All-to-All Expert Parallelism | `deploying` | Waiting or Movement Limit (`waiting_or_movement`) |
| 7 | 3D/4D Distributed Parallelism & Native FP8/FP4 Pretraining | `inflecting` | Feedback or Delay Limit (`feedback_or_delay`) |
| 8 | Speculative Decoding, Prefill/Decode Disaggregation & Serving Goodput | `deploying` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |
| 9 | Efficient Multimodal, Video & Diffusion Generation (DC-AE, SANA & Radial Attention) | `inflecting` | Information Limit (`information`) |
| 10 | Matrix-Orthogonalized Optimization (Muon & Spectral Steepest Descent) | `inflecting` | Boundary Constraint (`boundary_constraint`) |

### System Architecture Diagram

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`mit-65940-efficient-ai-concepts-research`, `d2l-dive-into-deep-learning-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 10 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Key Terms Used Here
## The technical words this deck uses, in plain English (13 terms)

| Word or term | What it means |
| --- | --- |
| `perplexity` | A surprise score measuring how uncertain a language program is when guessing the next word-piece; lower numbers mean less surprise. |
| `quantization` | Storing model numbers with fewer binary digits to shrink memory size and speed up reads, at the cost of small rounding error. |
| `kv cache` / `kv-cache` | A saved memory table of past key and value numbers from earlier words so the program does not recompute the whole prompt on every new word. |
| `fp8` | An 8-bit floating-point number format that halves memory transfers compared with 16-bit formats while keeping wide numeric range. |
| `fp4` | A 4-bit floating-point number format that cuts stored weight size roughly fourfold compared with 16-bit formats at higher rounding risk. |
| `int4` | A 4-bit whole-number storage format that packs eight stored model numbers into a single 32-bit memory slot. |
| `sram` | Static Random-Access Memory, tiny ultra-fast memory sitting directly inside the chip right next to the math units. |
| `nvlink` | A high-speed direct wire link between AI chips that lets them share numbers far faster than standard server network cables. |
| `prefill` | The first serving stage that reads an entire user prompt in parallel across the chip to build the initial saved prompt memory. |
| `decode` | The second serving stage that writes one output word-piece at a time, spending most of its time reading stored weights from memory. |
| `tensor parallelism` | Splitting each single math layer across multiple chips so they compute parts of one answer at the same time. |
| `all-reduce` | A group communication step where multiple chips combine their partial numbers and share the exact summed result back to every chip. |
| `speculative` | Using a small fast draft model to guess several upcoming word-pieces at once and having the main model verify them in one parallel check. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Outlier-Aware Low-Bit Quantization (AWQ, SmoothQuant & SVDQuant)
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **What this is:** Quantization means storing a model's numbers with fewer bits, so each number takes less memory. A bit is one on-off digit. This subtopic covers three methods that keep answers intact at 4 or 8 bits: SmoothQuant, spike-protecting rounding and side-list spike rounding.
- **Why It Is a Problem:** A large language model is a program trained on huge amounts of text to predict the next word. Plain 4-bit rounding of its numbers ruins its answers. The question is why. Also, how moving scale between inputs and weights prevents it. Weights are the fixed numbers the model learned in training.
- **When This Answer Flips:** An input channel is one position in the list of numbers fed into a layer. If no input channel in a layer has large spikes, plain even rounding works. Then no scale shifting is needed.
- **What teams change:** Teams used to round every number onto one shared even scale. Now they use three fixes. SmoothQuant moves part of the scale from inputs onto the matching weights, without changing the result. spike-protecting rounding uses the inputs to find the most important weights and protects them. side-list spike rounding moves the extreme values into a small side path kept at 16 bits.
- **Why the Mechanism Works:** Each input number is multiplied by a matching weight. Step one: divide a spiky input channel by a scale factor. Step two: multiply the matching weights by the same factor. The products stay exactly the same. But the inputs now span a narrower range. So the few levels of a 4-bit or 8-bit number can still tell small values apart.
- **The limit underneath (Information Limit):** A low-bit whole number has only a few possible levels. If 1% of channels set the shared scale, the other 99% lose detail (Assumed: the source reports it, not checked here). Their small values all round to the same level. Also, that information is gone.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Course analyses in `MIT 6.5940` study where the extreme values sit. Large language models and image-making models (diffusion models) hold a few extreme values called outliers. These sit in a small fixed set of input channels. They are 50x to 100x larger than typical values (Assumed: the source reports it, not checked here). An even low-bit scale then wastes nearly all its levels.
  - *Research labs:* Research labs use three tricks. SmoothQuant moves scale difficulty between inputs and weights without changing the result. spike-protecting rounding protects the 1% of weight channels that line up with the largest inputs (Assumed: the source reports it, not checked here). side-list spike rounding compact 4-bit moves extreme spikes in image-making models into a small 16-bit side path. compact 4-bit means 4-bit weights and 4-bit inputs.
  - *Companies:* A GPU is a chip built to do many multiplications at once. Companies already serve models with 4-bit weights on cloud GPUs and laptops. Named formats include compact 4-bit stored numbers, compact 4-bit weight and memory (QServe), 8-bit and 4-bit whole-number. The model writes its answer one word-piece at a time. These formats cut the memory traffic for each new word-piece by 2x to 4x (Assumed: the source reports it, not checked here).
  - *The gap between them:* Low-bit weights cut memory traffic. But careless rounding, or cutting off large input values, quietly harms reasoning and rare code cases. This happens unless the outlier channels are smoothed out or moved aside.
- **Disproof Test:** how to prove it wrong. Round a whole layer to 4 bits with one shared scale, called plain 4-bit whole-number. Compare it with SmoothQuant or spike-protecting rounding on a 7B+ model with strong outlier channels (Assumed: the source reports it, not checked here). Measure perplexity, a score of how surprised the model is by real text. If plain rounding scores the same, outliers are not what causes the damage.
- **Source file and its SHA-256 fingerprint:** `54ab899867daa4673a4a55d603876b3a1aaf0f71c9b4fc7123e04f42f8c02813` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/llm-outlier-quantization-awq-smoothquant.json`)

<!-- Speaker Notes: Outlier-Aware Low-Bit Quantization (spike-protecting rounding, SmoothQuant & side-list spike rounding). Large models have a few huge input spikes. These spikes stretch the rounding scale, so quiet numbers round to zero. Each input multiplies a matching weight. So part of the spike can move onto the weight, and the product stays exact. After that balance, small whole numbers can carry the meaning. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 54ab899867daa467 (claims_allowed: false). -->

---

# Paged Saved Prompt Memory, Attention Sinks & Unified Long-Context Serving
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **What this is:** A serving system is the software that runs a trained model and answers many users at once. While it writes, the model keeps saved notes on every earlier word, called the saved-memory cache. This subtopic is about storing those notes in small blocks. Also, skipping notes that most parts of the model never read.
- **Why It Is a Problem:** Users now send book-length chats. The saved-memory cache for each chat grows with every word. A GPU is a chip built to do many multiplications at once. The question is how to serve many such chats without running out of GPU memory.
- **When This Answer Flips:** An attention head is one of many parallel parts of the model that each choose which earlier words to read. Suppose every chat is short and of fixed length. Suppose also that every head must check every earlier word. Then plain fixed memory slots work, with no paging and no skipping.
- **What teams change:** Old systems reserved one unbroken memory strip per chat, sized for the longest possible answer. Every attention head read every saved note. New systems store the notes in small separate blocks, called pages. Chats that start with the same text share those blocks until one of them changes. Most heads keep only the first few words and the most recent words. A few retrieval heads still keep the full history. These ideas come from DuoAttention and LServe.
- **Why the Mechanism Works:** Nobody knows in advance how long an answer will be. Small blocks are handed out only as the answer grows. So no reserved space sits empty. Most heads read only the first few words plus a recent window. So far fewer saved bytes move out of memory for each new word.
- **The limit underneath (Waiting or Movement Limit):** The model writes one word-piece at a time. For every word-piece, it must move the whole live saved-memory cache from GPU memory to the arithmetic units. So memory size and memory speed set hard caps on how many users it serves at once. Also, how fast it writes.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Long-context studies in `MIT 6.5940` report two findings. Attention is the step that chooses which earlier words to read. First, attention places its unused share on the first few words, called attention sinks (StreamingLLM). Second, heads split into a small set of retrieval heads and many local streaming heads (DuoAttention). Retrieval heads look up far-back words. Streaming heads read only nearby recent words.
  - *Research labs:* Labs combine PagedAttention block tables and shared prompt starts with LServe. LServe pages the saved-memory cache in levels and skips blocks it does not need. This cuts memory traffic both when reading the prompt and when writing the answer. A token is a word or a piece of a word. It applies to windows of 100k+ tokens (Assumed: the source reports it, not checked here).
  - *Companies:* Production engines store the saved-memory cache in paged blocks. They also add and remove requests at every step, called continuous batching. Together these remove 60%+ of memory lost to unusable gaps (Assumed: the source reports it, not checked here). An agent is a program that takes many steps on its own. Skipping notes per head is starting to appear in long-context agent serving.
  - *The gap between them:* Paging removes empty reserved slots. But agent work logs of a million tokens still outgrow the fast memory of one GPU. That stays true unless retrieval and streaming heads are split. The split must not hurt recall in a test called needle-in-a-haystack. That test checks whether the model finds one fact hidden in a long text.
- **Disproof Test:** how to prove it wrong. Keep the full history in the retrieval heads. Cut the streaming heads down to the first few words plus a recent window. Then test recall of one fact hidden in a long text. If recall collapses, the roles of heads cannot be separated.
- **Source file and its SHA-256 fingerprint:** `c05ddee7d5215fc0e036bd130733b2af802a7db4b401920101a4e3d575692507` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/long-context-sparse-attention-lserve.json`)

<!-- Speaker Notes: Paged Saved Prompt Memory, Attention Sinks & Unified Long-Context Serving. Reserving one large empty strip per chat wastes most of the GPU memory. Small blocks fill the gaps, and chats with the same start can share them. In long texts, most heads need only the first few words and the latest ones. So they can skip the older middle words. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: c05ddee7d5215fc0 (claims_allowed: false). -->

---

# Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **What this is:** A microcontroller is a tiny cheap chip found in watches, sensors and appliances. This subtopic is about running image models on such chips. It combines three parts. One is a search for a model shape that fits the chip. The others are running images in small patches. Also, code compiled for one model ahead of time.
- **Why It Is a Problem:** Weights are the fixed numbers a model learned. A small model's weights can fit easily in the chip's flash storage. The model can still crash when it runs. The question is why.
- **When This Answer Flips:** Working memory (fast on-chip memory) is the small fast memory that holds values while the chip computes. Suppose the chip has megabytes of spare working memory. Or suppose the input images are tiny and low in resolution. Then plain layer-by-layer running fits, with no patch slicing.
- **What teams change:** An interpreter is a general program that reads a model's description and runs it step by step. Teams used to run models with an interpreter, one layer at a time. Now they design three parts together. Once-for-All and TinyNAS train one large shared network, then search it for the part that fits each chip. MCUNetV2 runs the early image layers one patch at a time. TinyEngine compiles code for that one model ahead of time and reuses memory buffers in place.
- **Why the Mechanism Works:** Early image layers produce large in-between results at full image size. Slicing them into patches cuts the peak working memory in use by 4x to 8x (Assumed: the source reports it, not checked here). Code compiled ahead of time drops the interpreter's extra description data. It also removes duplicate buffers for in-between results.
- **The limit underneath (Boundary Constraint):** Microcontrollers have a fixed amount of on-chip working memory. They have no larger memory to spill into. If even one layer needs more than that fixed amount, the whole run crashes.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* TinyML means machine learning on tiny chips. TinyML work in `MIT 6.5940` shows what decides whether a model can run on a microcontroller. It is the peak working memory of the early layers, not the number of weights in flash storage. The same work shows that Once-for-All networks separate training from the search for each device.
  - *Research labs:* An edge chip is a chip inside a device, not in a data center. Edge labs combine a two-step search that respects memory limits (TinyNAS) with patch-by-patch scheduling (MCUNetV2). They add model-specific code compiled ahead of time (TinyEngine). They also search for the model and a chip accelerator together (NAAS).
  - *Companies:* A runtime is the program that runs the model on the device. Wearables, smart cameras, robot controllers and car chips ship fixed compiled runtimes. They also ship quantized subnetworks, which store numbers in fewer bits. Their aim is to answer within milliseconds under tight limits on power and kilobytes.
  - *The gap between them:* Pruning means deleting weights. Many edge teams still prune by counting stored weights. They ignore the peak working memory used during a run. Also, the interpreter's extra cost. So models that fit in storage still crash or answer too slowly on the device.
- **Disproof Test:** how to prove it wrong. Run a high-resolution vision network with a standard layer-by-layer interpreter inside 256 KB of working memory (Assumed: the source reports it, not checked here). Use no patch slicing and no buffer planning ahead of time. If it runs, peak working memory and interpreter cost are not the binding limit.
- **Source file and its SHA-256 fingerprint:** `81f1a2dac23065fab05dcc68126ec5224470c007e1de0f3f88a24526d2668438` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/mcunet-sram-peak-activation-budgeting.json`)

<!-- Speaker Notes: Hardware-Co-Designed Edge Search, Patch fast on-chip memory & Ahead-of-Time Codegen. A tiny chip has more flash storage for weights than working memory for in-between results. Early image layers make large in-between results that overflow working memory and crash the run. Running one small patch at a time with custom compiled code lowers the peak, so it fits. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: 81f1a2dac23065fa (claims_allowed: false). -->

---

# Kernel Compilers, CUDA Graphs & IO-Aware Hardware Execution
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **What this is:** A GPU is a chip built to do many multiplications at once. A kernel is one small program that the GPU runs for one math step. This subtopic is about tools that merge kernels, keep data in fast on-chip memory. Also, cut waiting between kernel launches.
- **Why It Is a Problem:** Two programs can do exactly the same math on the same chip and finish at different speeds. The question is why, and how to remove the difference.
- **When This Answer Flips:** Tiling means cutting data into small blocks that fit in fast memory. Suppose every math step is large enough to hide the pause before it starts. Suppose its data also fits in fast on-chip memory. Then extra merging and tiling add little speed.
- **What teams change:** The old way launches each small step as its own kernel. Each step writes its in-between table out to the GPU's main memory. fast on-chip memory is the small fast memory next to the arithmetic units. The new way merges steps into one kernel that works on tiles kept in fast on-chip memory. FlashAttention and Triton do this. vendor chip code Graphs record a fixed series of launches once and replay it.
- **Why the Mechanism Works:** Keeping in-between blocks in fast on-chip memory removes repeated trips to off-chip memory. The main processor (CPU) must tell the GPU to start each step. Recording launches with vendor chip code Graphs removes that pause before each tiny step. With fewer trips and fewer pauses, the arithmetic units wait less.
- **The limit underneath (Waiting or Movement Limit):** The speed of off-chip memory has grown far slower than the chip's arithmetic speed. So the arithmetic units sit idle whenever in-between results spill out to main memory and must be fetched back.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Roofline analysis and methods designed around data movement, such as FlashAttention, show where time goes (`MIT 6.5940 Lab 1`). Roofline analysis compares how much math a step does per byte moved with what the chip can supply. When a step does little math per byte, memory trips and launch gaps take most of the time. The math itself does not.
  - *Research labs:* Labs write kernels that keep working tiles in fast on-chip memory and give groups of threads separate jobs. Examples are FlashAttention-3, CUTLASS/CuTe and DeepSeek TileKernels. A compiler turns program code into instructions the chip runs. Compilers such as Triton and TorchInductor merge simple per-element steps automatically.
  - *Companies:* Production inference servers record each fixed answer-writing step as a vendor chip code Graph. Attention is the step where the model picks which earlier words to read. Servers ship merged kernels that round numbers to fewer bits and run attention together. The aim is that GPUs spend time computing, not waiting on Python, the CPU or memory trips.
  - *The gap between them:* Each new chip generation adds arithmetic speed faster than memory speed. So kernels designed around data movement matter more than cutting the number of weights. These kernels are written by hand or merged by compilers.
- **Disproof Test:** how to prove it wrong. Merge per-element steps into fast on-chip memory tiles and record fixed vendor chip code Graphs. A profiler is a tool that logs what the chip does over time. Measure a GPU trace with it. Suppose bytes moved to and from memory do not drop. Also, idle gaps do not shrink. Then memory trips and launch pauses were not what slowed it.
- **Source file and its SHA-256 fingerprint:** `28a9d58729716b9ef2b83f468eb4503e80d6c6e9bd337261e437c3cb89a90055` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/gpu-profiling-cuda-graphs-flashattention.json`)

<!-- Speaker Notes: Kernel Compilers, vendor chip code Graphs & IO-Aware Hardware Execution. The same math runs slowly if the chip pauses before every tiny step. It also runs slowly if it keeps fetching data from distant memory. Keeping small blocks in fast local memory lets the chip finish a whole group of steps before writing back. Fewer pauses and fewer trips make the same math run faster. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: 28a9d58729716b9e (claims_allowed: false). -->

---

# Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **What this is:** Weights are the fixed numbers a model learned. Pruning means deleting some weights by setting them to zero. This subtopic is about deleting them in a fixed pattern that chips can skip fast. The main pattern is called 2:4: in every group of four numbers, two are kept and two are zero.
- **Why It Is a Problem:** Deleting half the weights should halve the work. On a real chip, it often brings no speed gain. The question is why.
- **When This Answer Flips:** Sparse hardware is built for data that is mostly zeros. Random deletion can pay off in two cases. One is custom sparse hardware that reads compressed columns directly. The other is extreme deletion above 90% (Assumed: the source reports it, not checked here).
- **What teams change:** The old way set any single weight to zero, wherever it sat. The new way follows a pattern the hardware supports. One option is 2:4 sparsity, which keeps two non-zero numbers in each group of four. Another is removing whole channels or layers. Both use special sparse matrix instructions on the chip.
- **Why the Mechanism Works:** A fixed two-in-four pattern stores the kept numbers side by side. A tiny 2-bit mask records which two positions they held. NVIDIA Sparse Tensor Cores are chip units built to skip those zeros. The chip reads whole rows in order and feeds them to these units. It never has to follow pointers to find scattered numbers.
- **The limit underneath (Waiting or Movement Limit):** Scattered zeros break two things a chip relies on. One is reading neighbouring memory in one go. The other is running many identical operations in lockstep. Dense means all numbers are kept. So 50% random pruning often runs slower than a plain dense multiply (Assumed: the source reports it, not checked here).
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* `MIT 6.5940 Lectures 3 and 4` cover random fine-grained pruning. It reaches a high share of zeros. But it needs bulky index lists (CSC/CSR formats) that record where each kept number sits. These lists and scattered memory reads cancel the speed gain on standard chips.
  - *Research labs:* Labs pair 2:4 sparsity with one-shot pruning of large language models. One-shot means pruning once, without long retraining. They also prune whole widths and depths, as in Minitron. These patterns let models use NVIDIA Sparse Tensor Cores, chip units built to skip zeros.
  - *Companies:* In production serving of large language models, pruning lags behind storing numbers in 4 or 8 bits. Examples of those formats are spike-protecting rounding, 8-bit and block-scaled 4-bit. The reason is that 2:4 pruning often needs costly extra training before it matches their quality.
  - *The gap between them:* Deleting weights speeds up real run time only when the zero pattern fits how the hardware reads memory and feeds its matrix units. Otherwise, dense numbers stored in fewer bits give a cleaner balance of speed and quality.
- **Disproof Test:** how to prove it wrong. Take a standard GPU without custom sparse hardware. Run a matrix with 50% of its entries deleted at random (Assumed: the source reports it, not checked here). Run a 2:4 structured matrix of the same size. If the random one runs faster, scattered indexing is not what slows the chip.
- **Source file and its SHA-256 fingerprint:** `49d45d0a82fbba59ccc95a753ab84b67dfb50394a26232d471d4859cc143dd73` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/structured-nm-pruning-sparse-hardware.json`)

<!-- Speaker Notes: Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning. Deleting weights at random leaves zeros scattered across every row. To skip them, the chip must read a bulky map of where each kept number sits. That breaks fast row reads. A neat repeating pattern lets the hardware skip zeros cleanly and stay fast. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: 49d45d0a82fbba59 (claims_allowed: false). -->

---

# Sparse Mixture-of-Experts Routing & All-to-All Expert Parallelism
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **What this is:** A mixture-of-experts model splits part of its network into many small blocks called experts. A router sends each word-piece to only a few experts. Weights are the fixed numbers the model learned. So the model holds many weights but uses a small share for each word-piece.
- **Why It Is a Problem:** Such a model can hold hundreds of billions of weights. Yet each word-piece needs only the math of a much smaller model. The question is how this works. Also, what slows it down.
- **When This Answer Flips:** Suppose all experts fit inside one fast chip, and traffic spreads evenly across them. Then no word-piece has to travel between chips. The math per word-piece stays small.
- **What teams change:** The old dense layer used 100% of its weights for every word-piece (Assumed: the source reports it, not checked here). The new layer routes each word-piece to a few experts. GPUs are chips built for many multiplications at once. Experts are spread across GPUs, called expert parallelism. Word-pieces move in an all-to-all exchange, where every GPU sends to every other. DeepEP overlaps this exchange with the experts' math.
- **Why the Mechanism Works:** Each word-piece uses only a few experts. So the arithmetic per word-piece drops. Meanwhile, the total stored knowledge stays large. A kernel is a small program the GPU runs for one step. Dedicated all-to-all kernels send word-pieces out while local experts compute. So the sending and the math happen at the same time.
- **The limit underneath (Waiting or Movement Limit):** The active math shrinks. But every GPU must still hold large idle expert weights in its fast memory. Word-pieces must also travel across links whenever their experts sit on different chips. Moving data takes time even when the math is fast.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Theory of conditional computation looks at using only the top few experts (top-k) per word-piece. This separates the total number of weights from the math per word-piece. The same theory shows a failure. Uneven routing piles the work onto a few busy experts.
  - *Research labs:* Frontier labs build such models: DeepSeek-V3/V4, Qwen3-specialist-router, Llama-4 and gpt-oss-120b. They balance load across experts without adding an extra penalty to training. They use dedicated all-to-all kernels (DeepEP). They store expert weights natively in 8-bit or MXFP4, which are 8-bit and 4-bit number formats.
  - *Companies:* Large serving stacks push many word-pieces per second through these models. An H100 is a type of NVIDIA GPU. One example runs SGLang with expert parallelism on 96 H100s (Assumed: the source reports it, not checked here). vLLM and TensorRT-AI language model are other examples. But small batches for a single user still suffer. All expert weights must sit in fast memory even when few are active.
  - *The gap between them:* Mixture-of-experts models cut active math per word-piece. But the slow part moves elsewhere. It becomes fast-memory space for idle experts. It also becomes network traffic to send word-pieces to experts on other GPUs and gather the results.
- **Disproof Test:** how to prove it wrong. Double the number of routed experts and spread them across machines. Watch the all-to-all sending time and the memory use for a single user. If sending time stays negligible and memory use stays flat, expert movement and memory space are not the binding limits.
- **Source file and its SHA-256 fingerprint:** `551788f7f4ea695893415ace1acdaeeb48d0bcc601661f5f84787a9b40f7b72b` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json`)

<!-- Speaker Notes: Sparse Mixture-of-Experts Routing & All-to-All Expert Parallelism. A sparse expert model sends each word-piece to a few small specialist blocks. It does not run every weight. Active math drops sharply. But all inactive experts still take memory. If too many word-pieces crowd one expert, or travel across chips to reach it, the whole step must wait. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: 551788f7f4ea6958 (claims_allowed: false). -->

---

# 3D/4D Distributed Parallelism & Native FP8/FP4 Pretraining
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **What this is:** Training a large model runs on thousands of GPUs at once. GPUs are chips built for many multiplications at once. This subtopic covers how the work is split across chips, along three or four directions. It also covers training with numbers stored in 8 or 4 bits (8-bit and 4-bit).
- **Why It Is a Problem:** Giant training clusters split work across thousands of chips. They also shrink training numbers to 8 or 4 bits. The question is how to do both without stalls and without breaking the math.
- **When This Answer Flips:** If the whole model and its training state fit on one GPU, splitting across chips only adds waiting on wires. It gives no gain.
- **What teams change:** Teams combine several ways to split the work. Tensor parallelism splits each layer's math across GPUs joined by fast fast chip-to-chip wire links. Pipeline parallelism gives each GPU a slice of layers and feeds it small batches in turn. ZeRO and FSDP split the stored training state across GPUs. Ring and recursive-halving all-reduce add up results from all GPUs. Teams also train selected parts in 8-bit with a scale per block. Also, test block-scaled 4-bit.
- **Why the Mechanism Works:** Each way of splitting is matched to the speed of the link it uses. Splits that talk often stay on short fast links inside one machine. This shrinks stalls on wires and idle gaps in the pipeline. Each small block of numbers also gets its own scale. The blocks hold 128x128 numbers in 8-bit and 16 numbers in block-scaled 4-bit (Assumed: the source reports it, not checked here). A gradient is the direction each weight should move to cut error. Block scales keep gradients precise with 2x to 4x fewer bits per number (Assumed).
- **The limit underneath (Feedback or Delay Limit):** At the scale of a thousand GPUs, chips wait on each other over slow links before each step. Low-bit rounding can also be biased, pushing errors one way. A token is a word or a piece of a word. Both problems waste GPU-hours and force millions of extra training tokens.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* `MIT 6.5940 Lecture 19` and microscaling research show two things. First, the idle share of a pipeline is bounded by (p-1)/(m+p-1) (Assumed: the source reports it, not checked here). Here p is the number of pipeline stages and m is the number of small batches. Second, 4-bit training needs a scale per block and stochastic rounding to avoid biased gradients. Stochastic rounding rounds up or down at random, so errors cancel on average.
  - *Research labs:* Pretraining is the first long training run on broad data. DeepSeek-V3 showed that selective 8-bit pretraining works. It used 128x128 weight blocks and 128x1 input tiles (Assumed: the source reports it, not checked here). It kept a few sensitive parts in higher precision, including the optimizer, the rule that updates weights. NVIDIA Blackwell pushes block-scaled 4-bit, with 16-element blocks and 8-bit scales (Assumed). The source reports a loss gap near 1.5% for block-scaled 4-bit, against 2.5% for MXFP4 (Assumed).
  - *Companies:* Frontier clusters run 8-bit training in production. They combine it with ZeRO/FSDP state splitting and tensor parallelism over fast chip-to-chip wire inside each machine. Native 4-bit pretraining was still at research stage in 2026. Small numerical instability can waste millions of dollars in extra training tokens.
  - *The gap between them:* Halving the bits per number doubles the raw arithmetic the chip can do. That makes other delays the real limit. These are network delay between machines, idle pipeline gaps and subtle rounding bias. The bias sits in the backward pass, the step that computes how each weight should change.
- **Disproof Test:** how to prove it wrong. Loss is the training error score. Run two setups. One uses unscaled 4-bit with one scale per tensor, or tensor parallelism over Ethernet between machines. The other uses block-scaled 8-bit or block-scaled 4-bit, with tensor parallelism over fast chip-to-chip wire inside a machine. If both reach the same final loss in the same clock time, delay and block-scale bias are not binding.
- **Source file and its SHA-256 fingerprint:** `551788f7f4ea695893415ace1acdaeeb48d0bcc601661f5f84787a9b40f7b72b` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json`)

<!-- Speaker Notes: 3D/4D Distributed Parallelism & Native compact 8-bit and 4-bit Pretraining. Splitting a huge training run across chips means every chip must send updates over wires before the next step. Sending a steady stream of small batches shrinks idle waits. Keeping the splits that exchange data most often on short local wires cuts delay. Giving each small block of numbers its own scale keeps 8-bit and 4-bit math accurate. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: 551788f7f4ea6958 (claims_allowed: false). -->

---

# Speculative Decoding, Prefill/Decode Disaggregation & Serving Goodput
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **What this is:** A serving system runs a trained model and answers many users. This subtopic covers two methods. One puts prompt reading and answer writing on separate groups of GPUs. The other lets a small helper guess several next words, which the main model checks in one pass.
- **Why It Is a Problem:** A serving setup can show high average speed and still feel slow to users. The question is why, and how splitting the work and guessing ahead fix it.
- **When This Answer Flips:** A batch is a group of requests run together. Suppose many users already keep the chip's math units busy, with large batches. Then guessing extra words wastes work on wrong guesses. It slows replies down.
- **What teams change:** Prefill is reading the whole prompt, which needs heavy math. Decode is writing the answer one word-piece at a time, which mostly waits on memory. The new way puts prefill and decode on separate pools of GPUs. It also drafts several candidate word-pieces per memory fetch. The main model checks them all at once. Examples are MTP, EAGLE-3 and DFlash.
- **Why the Mechanism Works:** On its own pool, prefill cannot stall users who are mid-reply. During decode with small batches, much arithmetic sits idle. Checking several drafted word-pieces in one pass uses that idle arithmetic. Each accepted guess adds a word-piece. Also, the final output stays exactly the same.
- **The limit underneath (Incentive or Proxy Gap):** Production serving is judged on two time targets at once. One is time to the first word-piece (TTFT). The other is time per later word-piece (TPOT). The rate of requests that meet both is called goodput. A plain average throughput score hides failures on these targets.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Prefill reads the prompt and decode writes the answer. DistServe (OSDI 2024) and DuetServe (ICML 2026) explain why sharing chips between them causes severe delays for the slowest requests. EAGLE-3 (NeurIPS 2025) and DFlash (ICML 2026) prove that draft-and-check speeds up writing without changing the output.
  - *Research labs:* Labs ship built-in Multi-Token Prediction (MTP) heads, as in DeepSeek and Qwen3. These are extra outputs that guess several word-pieces ahead. Labs also ship EAGLE-3 drafters, block-diffusion drafters (DFlash) and split serving stacks. Examples of split stacks are NVIDIA Dynamo and DeepSeek's prefill/decode design.
  - *Companies:* Production engines such as SGLang, vLLM, TensorRT-AI language model and llama.cpp split prefill from decode. They use MTP or EAGLE-3 to meet strict TTFT and TPOT targets. They turn guessing off at high load, with batches of 32 or more (Assumed: the source reports it, not checked here). There, wasted checking drops speed below 1x, meaning slower than no guessing (Assumed).
  - *The gap between them:* Tuning for raw word-pieces per second hides delay spikes for the slowest replies (P99 latency) and drops in goodput. Splitting prefill from decode. Also, guessing ahead, help only under certain traffic and batch sizes.
- **Disproof Test:** how to prove it wrong. Turn on guessing and prefill/decode splitting. Test a heavily batched decode server, with 32 or more requests at once (Assumed: the source reports it, not checked here). Also test a small cluster with one copy of the model. If goodput falls or decode slows, rejected guesses or network transfers of saved prompt notes cost more than they save.
- **Source file and its SHA-256 fingerprint:** `ef9bf9292b18dfcaa7c2556d28ce5e8fdee4f23bf9043a0cc72a82ad3767f267` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/paged-kv-cache-and-serving-memory.json`)

<!-- Speaker Notes: Speculative Decoding, Prefill/Decode Disaggregation & Serving Goodput. Reading a long prompt uses heavy math, while writing each reply word mostly waits on memory. Mixing both on one chip makes big prompts pause every live reply, even when average speed looks fine. Splitting those jobs keeps replies quick. So does letting a small helper guess several words for one quick check. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: ef9bf9292b18dfca (claims_allowed: false). -->

---

# Efficient Multimodal, Video & Diffusion Generation (DC-AE, SANA & Radial Attention)
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **What this is:** This subtopic covers making pictures and video with AI on ordinary hardware. A token is one small patch of an image that the model handles as a unit. DC-AE compresses each frame into far fewer tokens. SANA and Radial Attention look mainly at nearby positions. side-list spike rounding stores numbers in 4 bits with a small 16-bit side path.
- **Why It Is a Problem:** High-resolution image and video models can take minutes on a data-center GPU. The question is how to make them run in seconds on a laptop.
- **When This Answer Flips:** If a scene is full of tiny text or fine wiring across the whole frame, heavy compression can blur those small details.
- **What teams change:** An autoencoder is a network that packs an image into a small code and unpacks it again. The old way used autoencoders that shrink by 8x (Assumed: the source reports it, not checked here). Attention is the step where each token checks other tokens. In the old way, every token checked every other token, so work grew with the square of the token count. The new way uses Deep Compression Autoencoders that shrink by 32x-64x (Assumed). It uses linear or radial sparse attention (SANA, Sparse VideoGen). It stores weights and inputs in 4 bits with a 16-bit side path (side-list spike rounding compact 4-bit).
- **Why the Mechanism Works:** Shrinking the grid of tokens by 64x leaves far fewer tokens to process (Assumed: the source reports it, not checked here). Attention then looks only at nearby positions in space and time. This removes the growth with the square of the token count. A small side path holds the extreme values. So 4-bit math still keeps fine edges.
- **The limit underneath (Information Limit):** Each clean-up step removes some noise from the picture. Making images or video multiplies tens of thousands of tokens by dozens of clean-up steps. Without first compressing repeated pixel information, this overloads compute and memory.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* `MIT 6.5940 Lectures 16-18` show the cost problem. High-resolution images and long videos make the cost of full attention grow enormously across dozens of clean-up steps. The fix is heavy token compression (DC-AE 32x-64x) plus attention that is linear or local (Assumed: the source reports it, not checked here).
  - *Research labs:* MIT HAN Lab and frontier media labs ship several systems. SANA makes 4K images with linear attention, whose cost grows in step with the token count. Others are SANA-Video, Sparse VideoGen and Radial Attention for long video. Diffusion builds an image from noise step by step. HART mixes word-by-word style generation with diffusion. compact 4-bit side-list spike rounding stores weights and inputs in 4 bits.
  - *Companies:* Distilled means trained to copy a slower model's output in fewer steps. Real-time image and video apps use denoisers distilled down to a few steps. They also use linear or sparse attention and 4-bit weights on consumer GPUs and laptops. A vision encoder is the part that turns images into tokens. Some multimodal serving now runs vision encoders separately (EPDServe).
  - *The gap between them:* Compressing tokens 64x and skipping distant attention pairs makes real-time video possible (Assumed: the source reports it, not checked here). But heavy compression still risks blurring small text. It also risks losing exact shapes from frame to frame.
- **Disproof Test:** how to prove it wrong. Compare compression of 32x-64x, or Radial Attention, with dense 8x compression (Assumed: the source reports it, not checked here). Check whether small text stays readable. Check whether objects stay the same over several seconds. If either gets visibly worse, too much spatial information was thrown away.
- **Source file and its SHA-256 fingerprint:** `03ea66e1f07a414d1ed47c3f632b97b2412ccb3f274b2a445346139ac7e69160` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/efficient-vit-and-diffusion-acceleration.json`)

<!-- Speaker Notes: Efficient Multimodal, Video & Diffusion Generation (DC-AE, SANA & Radial Attention). High-resolution pictures and video frames create huge grids of tokens, which add work at every step. Deep compression packs each frame into fewer tokens. Sparse attention focuses on nearby motion, not distant pixels. One small exact side path keeps sharp detail, so 4-bit math stays fast. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 03ea66e1f07a414d (claims_allowed: false). -->

---

# Matrix-Orthogonalized Optimization (Muon & Spectral Steepest Descent)
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `d2l-dive-into-deep-learning-concepts-research` | `claims_allowed: false`

- **What this is:** Weights are the numbers a model learns. An optimizer is the rule that updates the weights after each training step. Muon is an optimizer that updates each whole table of weights together. For those tables, it replaces AdamW, which scales each number on its own.
- **Why It Is a Problem:** AdamW tunes each weight one by one. Muon reshapes the whole table of updates at once. The question is why reshaping the whole table needs fewer training steps.
- **When This Answer Flips:** If the weight table is tiny, the extra math can cancel the step savings. The same happens if slow network sharing stalls the cluster.
- **What teams change:** AdamW rescales each number of the update on its own. Muon instead treats each 2D weight table as one matrix, a grid of numbers. It orthogonalizes the update with fast Newton-Schulz steps. Orthogonalizing gives every direction in the update the same size. Muon also matches the typical size of each update. Also, shrinks weights through a separate weight decay step.
- **Why the Mechanism Works:** Each update can be split into independent directions, each with its own strength. These strengths are called singular values. Muon pushes all nonzero strengths toward one. So weights move equally along rare, gently curved directions. Strong noisy directions no longer dominate every step.
- **The limit underneath (Boundary Constraint):** In linked 2D layers, the error surface curves steeply in some directions and gently in others. A per-number optimizer must then take tiny steps along the flat directions. The source says this doubles total training math.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Optimization theory, summarised in the D2L textbook and in spectral steepest-descent work, explains the difference. Per-number methods such as AdamW miss curvature that links different weights in a table. Momentum is a running average of recent updates. Orthogonalizing the momentum matrix evens out progress across all directions.
  - *Research labs:* Moonlight is a mixture-of-experts model sized 3B/16B, trained on 5.7T tokens (Assumed: the source reports it, not checked here). A token is a word or a piece of a word. Moonlight and Berkeley EE290 Frontier Source 04 (MARS/Muon) report about 2x savings in training math over AdamW (Assumed). They use fast Newton-Schulz steps with separate weight decay.
  - *Companies:* Embeddings are the tables that turn words into numbers. Production pretraining setups that adopt Muon still keep AdamW for 1D parts, such as norms and embeddings. Teams must split the momentum state across machines with care. An all-gather step collects pieces from every GPU. Otherwise the Newton-Schulz all-gather can stall clusters of many machines.
  - *The gap between them:* Teams treat optimizers as drop-in rules for single numbers. They overlook a trade. Orthogonalizing adds local matrix math and network traffic in exchange for half the total training steps.
- **Disproof Test:** how to prove it wrong. Build a matrix regression task whose singular values span 1000x, which makes it hard to optimise (Assumed: the source reports it, not checked here). Train it with AdamW and with Newton-Schulz Muon at the same step budget. If Muon fails to even out progress on the small directions, the explanation is wrong.
- **Source file and its SHA-256 fingerprint:** `25b22b3d2073dcf503900b5d097ac3cfbd7af451758757415a83117314a880d1` (`d2l-dive-into-deep-learning-concepts-research` -> `mml/modern-optimization-from-sgd-to-muon.json`)

<!-- Speaker Notes: Matrix-Orthogonalized Optimization (Muon & Spectral Steepest Descent). Training adjusts weights step by step. In weight tables, some directions of change are steep and others are flat. Tuning each number alone lets strong directions overwhelm weak ones. The update then swings back and forth along the steep directions. Reshaping the whole update table gives every direction the same size. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: 25b22b3d2073dcf5 (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 10 subtopics in `efficient_ai_systems_and_hardware_codesign` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `fc28aebe61e1019b8262d5c7`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/llm-outlier-quantization-awq-smoothquant.json` (fingerprint starts `54ab899867daa467`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/long-context-sparse-attention-lserve.json` (fingerprint starts `c05ddee7d5215fc0`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/mcunet-sram-peak-activation-budgeting.json` (fingerprint starts `81f1a2dac23065fa`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/gpu-profiling-cuda-graphs-flashattention.json` (fingerprint starts `28a9d58729716b9e`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/structured-nm-pruning-sparse-hardware.json` (fingerprint starts `49d45d0a82fbba59`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` (fingerprint starts `551788f7f4ea6958`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` (fingerprint starts `551788f7f4ea6958`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/paged-kv-cache-and-serving-memory.json` (fingerprint starts `ef9bf9292b18dfca`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/efficient-vit-and-diffusion-acceleration.json` (fingerprint starts `03ea66e1f07a414d`)
  - `d2l-dive-into-deep-learning-concepts-research` -> `mml/modern-optimization-from-sgd-to-muon.json` (fingerprint starts `25b22b3d2073dcf5`)
- **The longer write-up of this topic:** `docs/whitepapers/efficient_ai_systems_and_hardware_codesign.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
