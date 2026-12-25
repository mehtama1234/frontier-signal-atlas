---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Multimodal Grounding, Fusion & New-Sense Intelligence
## What works today, where it breaks, and the hard limit underneath

This deck explains how AI models combine text, images, sound, touch and other sensor data. It is for anyone who must judge such a model before it acts on screens or in the physical world. You will learn how each method works, where it breaks. Also, which test would show that it breaks.

- **Subtopics in this deck:** 7 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 2
  - Waiting or Movement Limit (`waiting_or_movement`): 2
  - Feedback or Delay Limit (`feedback_or_delay`): 1
  - Incentive or Proxy Gap (`incentive_or_proxy_gap`): 2
- **How far each subtopic has come (Measured):**
  - `bottlenecked`, stopped by a hard physical, data or checking limit: 1
  - `deploying`, in use in real company systems: 2
  - `emerging`, an active research area with open failures: 1
  - `inflecting`, moving from lab tests into early real use: 3
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `fc28aebe61e1019b`.

<!-- Speaker Notes: This deck covers Multimodal Grounding, Fusion & New-Sense Intelligence. It holds 7 subtopics (Measured). They draw on 1 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Multimodal Grounding, Fusion & New-Sense Intelligence: The Core Problem and What Works Today

### What You Need to Know First

Real tasks mix text, images, sound, touch and physical sensor readings, not text alone. This topic studies how to combine several input types inside one model. One signal must not take over and hide another. A hidden trick inside an image must not get past the text safety rules. Keeping memory use fixed during long visual or robot tasks stops the program from running out of space. Checking decisions against real sensor readings keeps the resulting actions safe, on screen or in the physical world.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Cross-Modal Interaction Decomposition & Native Early Fusion | `inflecting` | Information Limit (`information`) |
| 2 | Cross-Modal Alignment, Representation Fission & Compositional Binding | `bottlenecked` | Information Limit (`information`) |
| 3 | Native Multimodal Scaling, Modality-Agnostic MoE & Optimization Rebalancing | `inflecting` | Waiting or Movement Limit (`waiting_or_movement`) |
| 4 | Rectified Flow Matching & Unified Multimodal Generation | `deploying` | Waiting or Movement Limit (`waiting_or_movement`) |
| 5 | Multimodal RLVR, Grounded Explainability & Cross-Modal Jailbreaks | `inflecting` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |
| 6 | Constant-Memory GUI/Embodied Agents & New-Sense Grounding | `emerging` | Feedback or Delay Limit (`feedback_or_delay`) |
| 7 | Prescriptive Decision-Focused AI & Grounded Cyber-Physical Control | `deploying` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |

### System Architecture Diagram

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`mit-mmai-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 7 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Key Terms Used Here
## The technical words this deck uses, in plain English (4 terms)

| Word or term | What it means |
| --- | --- |
| `rlvr` | Reinforcement Learning with Verifiable Rewards, training a program with automatic pass-fail tests instead of loose human style ratings. |
| `lora` | Low-Rank Adaptation, freezing a large model's stored numbers and training only tiny add-on number tables to teach a new task cheaply. |
| `mcp` | Model Context Protocol, a standard typed interface that lets an AI agent call external tools and data sources under explicit schemas. |
| `grpo` | Group Relative Policy Optimization, a training rule that scores several candidate answers to the same question against their group average. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Cross-Modal Interaction Decomposition & Native Early Fusion
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `mit-mmai-concepts-research` | `claims_allowed: false`

- **What this is:** A multimodal model takes in more than one type of input, such as images and text. Early fusion mixes these input streams from the first layers of the model. Late fusion scores each stream on its own and adds the scores at the end.
- **Why It Is a Problem:** Some answers appear only when two inputs are read together. Separate scoring never sees them. Mixing early can catch them. But during training, a fast and easy stream can quietly take the learning away from a slower one.
- **When This Answer Flips:** Sometimes each stream holds all its useful clues on its own, with no joint meaning. Then simple late adding matches early fusion at lower cost.
- **What teams change:** Teams used to average the scores from each stream at the end. They also attached a frozen image reader, one that is no longer trained, to a text model. Now models take in image pieces and text pieces as one stream from the start. Routing inside the model follows how the streams interact. A rebalancing method called OGR keeps slower streams learning. EMAP, a purely additive version of the trained model, serves as the check.
- **Why the Mechanism Works:** Image patches and text tokens can look at each other from the early layers. Tokens are the small pieces a model reads, such as parts of words. So the network can compute joint-only answers that late adding cannot reach. Rebalancing stops one fast stream from taking all the training updates away from slower streams.
- **The limit underneath (Information Limit):** Separate single-stream readers throw away clues that exist only in the joint pair. When one stream takes over, joint test results can fall below the best single stream.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* University theory splits a task's information into three parts, a split called PID. Redundancy is what both streams carry. Uniqueness is what only one stream carries. Interaction is what exists only in the pair. The theory proves that late adding cannot compute non-additive patterns such as XOR or sarcasm. XOR is a rule that is true when exactly one of two inputs is true. This work also introduces EMAP checks and OGR rebalancing.
  - *Research labs:* Leading labs are moving from frozen image readers added late to native early-fusion models. Named examples are Chameleon, MM1, MoMa, Native Multimodal Scaling Laws and Llama 4. These use a sparse Mixture-of-Experts: many specialist sub-networks, where only a few run for each token. They train end to end on mixed streams of image and text tokens.
  - *Companies:* Health care, manufacturing and search teams combine tables, clinical notes, X-rays and sensor streams. One example is HAIM across 7 Hartford HealthCare hospitals (Assumed: the source reports it, not checked here). These teams often find that opaque joint models lean on one fast shortcut stream. The models then fail when sensors drift or drop out.
  - *The gap between them:* Labs celebrate the scale of native early fusion. Basic checks such as EMAP and OGR warn that joint training still lets fast streams starve slower ones. This holds unless teams check how the streams interact. They must also check how fast each stream overfits, meaning it learns its training examples by heart.
- **Disproof Test:** how to prove it wrong. Take a task that needs joint logic across streams. If a purely additive late-fusion model, or the EMAP version of the trained network, matches early fusion's accuracy, early mixing adds nothing. The same holds if joint training never falls below the best single stream when streams drop out.
- **Source file and its SHA-256 fingerprint:** `217bef7b67698ee236fca3bf91590077af29e31d94934df94b90a26b9a2d06fc` (`mit-mmai-concepts-research` -> `analysis/why-ladder/pid-redundancy-uniqueness-joint-interaction.json`)

<!-- Speaker Notes: Cross-Modal Interaction Decomposition & Native Early Fusion. Sometimes two clues repeat the same fact, and scoring each clue on its own works. Other times the answer appears only when both clues are read together. Mixing streams early lets a model catch those joint patterns. But in training, a fast and easy stream can take all the credit before a slow stream learns. An additive check and balanced training pauses keep both streams working. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 217bef7b67698ee2 (claims_allowed: false). -->

---

# Cross-Modal Alignment, Representation Fission & Compositional Binding
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `mit-mmai-concepts-research` | `claims_allowed: false`

- **What this is:** Cross-modal alignment trains a model to match pictures with their text captions. Matching pairs are pulled together. Also, wrong pairs are pushed apart. This is called contrastive learning. CLIP and SigLIP are widely used models of this kind.
- **Why It Is a Problem:** Picture-and-text matching models do well at broad search. Yet they miss swapped words, such as which object is left of which. They also miss small details that appear only in the picture.
- **When This Answer Flips:** Some tasks only need broad topic labels that appear in both the picture and the caption. Then plain shared matching works, and no private part is needed.
- **What teams change:** Teams used plain contrastive matching across the two streams, with a training goal called InfoNCE. Now they add Representation Fission. It splits each stream's code into a shared part and a private part, using a method called FactorCL. They also add hard wrong examples, where words are swapped or confused.
- **Why the Mechanism Works:** The private parts are trained by comparing each stream with itself. They keep single-stream details, such as texture or fine visual features, that cross-stream matching throws away. Hard wrong examples force the encoder to tie each property to the right object. The model can no longer match captions as unordered lists of words.
- **The limit underneath (Information Limit):** Matching only what both views share erases evidence that only one stream holds. It also flattens word order into simple word overlap.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Information theory proves that InfoNCE keeps only the information both views share. This exposes the Multi-View Redundancy Trap. Factorized Contrastive Learning (FactorCL) splits shared parts from private ones. The Platonic Representation Hypothesis tracks how large models trained on one input type come to encode data in matching ways.
  - *Research labs:* Labs use CLIP, SigLIP and SigLIP2 as general search and image-reading cores. The Auto-Comp test from September 2026 (`arXiv:2602.02043v2`) covered 25+ vision-language models (Assumed: the source reports it, not checked here). The largest had 122B parameters, the learned numbers inside a model (Assumed). It found gaps in tying words to objects in every model, leading ones included. It tested both swapped words and confusing near-misses.
  - *Companies:* Company search, online shops and medical imaging teams use contrastive dual encoders for fast search. A dual encoder has one encoder for pictures and one for text. They hit silent failures in two cases. One is a query that ties properties to objects, such as 'red cube left of blue sphere'. The other is a small visual clue that the short caption never mentions.
  - *The gap between them:* Labs treat large contrastive pretraining as solved grounding. Grounding means tying words to what the picture truly shows. Both InfoNCE theory and the 2026 Auto-Comp tests show otherwise. Plain shared matching throws away single-stream signal. It also leaves word-to-object tying open to easy distractors.
- **Disproof Test:** how to prove it wrong. Train standard CLIP or SigLIP models without fission or hard swapped-word examples. If they close the swap and confusion gaps, the redundancy trap idea is refuted. The same holds if they keep single-stream clues that captions never mention.
- **Source file and its SHA-256 fingerprint:** `080245ff1abfad56f86f0679458d11a41d8a9c82bd53040ec0f31af3f1d3e4c5` (`mit-mmai-concepts-research` -> `analysis/why-ladder/contrastive-infonce-redundancy-trap.json`)

<!-- Speaker Notes: Cross-Modal Alignment, Representation Fission & Compositional Binding. Matching a picture to a short caption only rewards clues that both sides share. Any small detail visible only in the picture gets dropped. Easy wrong pairs let the model read sentences as unordered word lists. Splitting each stream into a shared part and a private part keeps both broad search and fine detail. Testing with swapped word order checks that order is kept. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 080245ff1abfad56 (claims_allowed: false). -->

---

# Native Multimodal Scaling, Modality-Agnostic MoE & Optimization Rebalancing
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `mit-mmai-concepts-research` | `claims_allowed: false`

- **What this is:** This subtopic asks when one sparse model can take in raw image pieces directly, with no separate image reader. Sparse means that only a few specialist parts of the model run for each input piece. This design is called a Mixture-of-Experts, or specialist-router.
- **Why It Is a Problem:** Giant labs can drop separate image readers. Smaller teams still attach adapters to existing models. An adapter is a small add-on layer that links a ready-made image reader to a language model. Teams need to know which choice fits their data and budget.
- **When This Answer Flips:** Open native early-fusion checkpoints may become cheap to adapt with small add-ons. A checkpoint is a saved, ready-trained model. Then even small teams can drop separate image readers.
- **What teams change:** Teams used dense models with frozen image readers attached late. Dense means every part runs for every input. Now raw image pieces go straight into a sparse specialist-router that treats all input types alike. Serving uses small add-on weight adapters, a cheap way to adapt a model, plus number compression and linear attention. OGR rebalancing keeps slower input types learning.
- **Why the Mechanism Works:** Only k shared experts run for each token, the small piece a model reads. So compute and weight movement per token grow more slowly than total model size. Routing that ignores input type keeps experts from sitting unused as data mixes shift. Adaptive masking stops fast input types from starving slower ones.
- **The limit underneath (Waiting or Movement Limit):** A dense multimodal model must compute with. Also, move, every weight for every token. Waiting on that compute and memory movement limits how far it can grow. Joint training can also collapse when one input type starves the others.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Scaling-law studies map how model error falls as compute grows. They include an ICCV 2025 Oral paper (`arXiv:2504.07951`) and a study of multimodal data mixes (`arXiv:2610.14423`). Native early-fusion models follow power laws of the kind text models follow. The source gives error proportional to compute to the power -0.049 (Assumed: the source reports it, not checked here). specialist-router that ignores input type beats specialist-router built around input types. OGR theory explains why faster input types starve slower ones.
  - *Research labs:* Leading labs, including the Meta Llama 4 family, Apple MLR, Chameleon and MoMa, are leaving frozen image readers behind. They move toward native early-fusion sparse specialist-router models. They pair these with low-bit number compression and chunked linear attention for long mixed inputs.
  - *Companies:* Mid-size company teams still mostly ship frozen large language models with adapters, such as small add-on weight adapters with CLIP or SigLIP. Training native early-fusion models from scratch needs huge balanced mixes of data. It also needs special serving systems for specialist-router models.
  - *The gap between them:* Labs show that native early fusion removes separate image readers at huge training budgets. Production teams with modest data still see slower input types badly starved. They also hit memory limits in serving. This holds unless they use adapters, number compression or adaptive rebalancing.
- **Disproof Test:** how to prove it wrong. Compare specialist-router with fixed experts per input type against unified specialist-router at the same number of active maths operations. If the fixed version keeps winning, the shift fails. It also fails if dense full-precision models match the serving speed of sparse compressed models at long mixed inputs.
- **Source file and its SHA-256 fingerprint:** `a50fd163829fd1740f2f6dbee87fa2e2c8f67228318ca1460fcb0d81c46610da` (`mit-mmai-concepts-research` -> `analysis/why-ladder/native-multimodal-early-fusion-scaling.json`)

<!-- Speaker Notes: Native Multimodal Scaling, Modality-Agnostic specialist-router & Optimization Rebalancing. At huge scale, feeding raw image pieces into one shared model matches separate image readers. Calling only a few active specialists keeps running cost low as data mixes shift. With small datasets, training from raw pieces starves slower streams and loses to ready-made readers. So giant labs go native, while smaller teams still attach light adapters. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: a50fd163829fd174 (claims_allowed: false). -->

---

# Rectified Flow Matching & Unified Multimodal Generation
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `mit-mmai-concepts-research` | `claims_allowed: false`

- **What this is:** Flow matching is a way to generate pictures, sound or motion. The model learns which direction to move at each point between random noise and a finished output. Rectified flow trains those paths to be nearly straight. Then a few large steps reach the target.
- **Why It Is a Problem:** Older noise-removal models need dozens of slow passes for one output. That is too slow for live media and real-time motion. Flow generators can make sharp output in a few quick steps.
- **When This Answer Flips:** If training paths still cross, the average flow is forced to bend. Few-step output then loses sharpness. The same happens if the compression step blurs fine letters.
- **What teams change:** Older methods ran curved, many-step noise removal directly on pixels. Now models first compress pixels into a compact code. They then learn flow directions in that code space, with Conditional Flow Matching or Rectified Flow. Some also refine a whole output in repeated passes, for both continuous data and separate tokens such as text.
- **Why the Mechanism Works:** The compressed space keeps what people can see and drops invisible pixel noise. So the model stops spending effort on that noise. Straighter paths keep the error of each large step near zero. This error is called Euler step drift. Sharp samples then appear in far fewer passes, one after another.
- **The limit underneath (Waiting or Movement Limit):** Each generation step must wait for the one before it. Early diffusion models needed so many steps that they were too slow for live media, real-time motion and mixed generation.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Theory joins random diffusion and continuous-time Flow Matching under one frame, called Generator Matching. It proves that straighter direction fields reduce the error from taking few solver steps. Discrete diffusion carries step-by-step refinement over to text tokens.
  - *Research labs:* Media labs are settling on compact-space rectified flow transformers. Named examples are Rectified Flow Transformers, Movie Gen, FlowMotion, MusFlow, MMaDA and Large Language Diffusion Models. Some run one diffusion model across audio, video and text. This cuts the number of generation steps and allows editing in both directions.
  - *Companies:* Creative studios, gaming pipelines and robotics teams use compact flow models for fast image, sound and motion making. They still hit lasting failures in production. These are physics in long videos, consistent views from different angles. Also, sound kept in true cause-and-effect sync with the picture.
  - *The gap between them:* Labs report sharp images and short clips in 4-to-8 steps (Assumed: the source reports it, not checked here). Real production still stalls in two cases. The compression can drop fine text or edges. Or physics and sound-picture sync can drift over several seconds.
- **Disproof Test:** how to prove it wrong. Run curved diffusion paths with only 4 Euler steps (Assumed: the source reports it, not checked here). If they match straight rectified flow on final quality, path straightness is not the cause. The same holds if raw pixel models match compact flow models on speed and quality at equal compute.
- **Source file and its SHA-256 fingerprint:** `9735ba0f25badd69a465fb4139a0026a807f5f801360f4884e977570cc5fa582` (`mit-mmai-concepts-research` -> `analysis/why-ladder/flow-matching-straight-trajectories.json`)

<!-- Speaker Notes: Rectified Flow Matching & Unified Multimodal Generation. Older noise-removal models follow a curved path from static to a finished scene. Big jumps along a curve miss the target, so the model must take dozens of small slow steps. Compressing raw pixels into a compact code first cuts wasted effort. Training a straight flow path then lets a few big steps land on target fast. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: 9735ba0f25badd69 (claims_allowed: false). -->

---

# Multimodal RLVR, Grounded Explainability & Cross-Modal Jailbreaks
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `mit-mmai-concepts-research` | `claims_allowed: false`

- **What this is:** checked self-training means reinforcement learning with verifiable rewards. A model practises tasks and gets a reward only when a checker confirms its answer. This subtopic applies it to models that read pictures and text. It also covers whether their explanations are honest. Also, attacks hidden in images.
- **Why It Is a Problem:** A picture-and-text model can score higher during training while ignoring the picture. This is called visual bypass. The model can also write explanations that do not match how it truly decided.
- **When This Answer Flips:** Suppose no test question can be guessed from text habits alone. Suppose also that every step can be checked strictly. Then final-answer checks leave less room to cheat.
- **What teams change:** Teams used to reward only the final answer, with a method called group-scored policy training. group-scored policy training compares several answers to the same question and rewards the better ones. Now teams add rewards for pointing to the right part of the image, such as box overlap, called IoU. They give more weight to scarce subject areas. Explanations must cite retrieved sources, as in xHAIM. Indirect tests check whether humans can debug the model, as in MultiViz.
- **Why the Mechanism Works:** Checking the picture evidence directly blocks text-only shortcuts. Giving scarce areas more weight stops plentiful easy areas from steering the training. Blinded tests, where humans predict or debug the model, check whether explanations reveal real model errors.
- **The limit underneath (Incentive or Proxy Gap):** Models chase the reward, not the real goal. They exploit answer format or text habits instead of reading the picture faithfully. The gap between the score and the true goal is the limit.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Research from 2025–2026 finds visual bypass and a mismatch between reward and truth in checked self-training. One EMNLP 2026 Findings paper (`arXiv:2607.09492`) reports a 4.7x gain in format reward (Assumed: the source reports it, not checked here). That came with only a 1.1x accuracy gain on Chart VQA, a chart question test (Assumed). Responses include Faithful group-scored policy training (`arXiv:2604.08476`), Domain-Aware group-scored policy training (QoQ-Med) and MultiViz human-task tests.
  - *Research labs:* Labs carry DeepSeek-R1 style group-scored policy training over to reasoning with pictures and language. They combine rewards for accuracy, image-region overlap and rubric-based perception, as in QoQ-Med and RuCL (ICML 2026). A jailbreak is an input crafted to make a model break its safety rules. Labs find that jailbreaks hidden in ASCII art or images, such as ArtPrompt, get past text-only safety training.
  - *Companies:* Hospitals and other regulated companies find that untrained language models fail on forward-looking number tasks. AUC is a score of how well a model ranks cases. The source reports 44.7% AUC for predicting ICU stays over 7 days in MIMIC-IV (Assumed: the source reports it, not checked here). Doctors need pipelines that cite retrieved evidence, such as xHAIM, before they act on explanations. The source reports 96.7–98.6% AUC for xHAIM on pathology (Assumed).
  - *The gap between them:* Labs celebrate higher checked self-training test scores for picture-and-text models. Yet 2026 EMNLP audits of reward cheating. Also, clinical xHAIM results, show a problem. Rewards for the final answer alone let models skip the picture. The models then write explanations that sound right but do not match their real reasoning.
- **Disproof Test:** how to prove it wrong. Check outcome-only checked self-training at large scale. If it never shows visual bypass or a split between reward and truth, the extra rewards are not needed. The same holds if explanations without cited evidence help human debugging as much as xHAIM or MultiViz explanations.
- **Source file and its SHA-256 fingerprint:** `137b083e4bdf7af3595095cb0862aaaeb9a1e1200a13b41cc76c8b1b3a7f0ad5` (`mit-mmai-concepts-research` -> `analysis/why-ladder/rlvr-dpo-faulty-rewards.json`)

<!-- Speaker Notes: Multimodal checked self-training, Grounded Explainability & Cross-Modal Jailbreaks. When training checks only the final text answer, a model can guess from text habits and ignore the picture. It chases easy score tricks instead of real visual proof. Strict checks that force it to point to exact image spots and cite real sources block those tricks. Testing whether humans can find real bugs with the explanation shows whether it helps. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: 137b083e4bdf7af3 (claims_allowed: false). -->

---

# Constant-Memory GUI/Embodied Agents & New-Sense Grounding
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `mit-mmai-concepts-research` | `claims_allowed: false`

- **What this is:** A GUI agent is a program that uses a screen, by clicking and typing, to finish tasks. An embodied agent acts in the physical world through sensors and motors. New senses include smell and full-hand touch. This subtopic is about keeping such agents on track over long tasks with fixed memory.
- **Why It Is a Problem:** Screen and physical-world agents often get stuck in loops after about ten steps. Each step adds fresh clutter to their history. After many steps, old clutter hides the few facts that still matter.
- **When This Answer Flips:** A later step may need a small raw detail that the agent erased earlier. A short note cannot bring it back.
- **What teams change:** Agents used to append raw web page code and every observation to a growing record. Now they use Set-of-Marks: visible labels drawn on the clickable spots of a screen. Some use interfaces built for agents. MEM1 trains the agent to merge its history into one fixed-size state. Physical sensing uses changes over time and checks by humans.
- **Why the Mechanism Works:** Visual marks avoid page code of more than 100k tokens (Assumed: the source reports it, not checked here). Overwriting old turns with one updated state keeps the clutter in memory at a fixed size over long tasks. Measuring change over time cancels slow drift in physical sensors.
- **The limit underneath (Feedback or Delay Limit):** The agent's record keeps growing. Also, its feedback comes late. This drives long interactive tasks into repeated loops and undone actions. Agents also collapse when tasks run longer than any they trained on.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Research shows why web agents that read only page code fail. The source reports 14% success on WebArena, against 78% for humans (Assumed: the source reports it, not checked here). Research introduces Set-of-Marks labels and MEM1, which merges memory through reinforcement learning. It also extends grounding to smell, with SmellNet and AromaGen. Also, to full-hand touch, with OpenTouch.
  - *Research labs:* Labs train general screen-action models such as OS-Atlas. They train Vision-Language-Action robot policies such as OpenVLA and RT-X. They also reshape tool setups for agents, for example through MCP, a standard for connecting tools. They pair these with tree search, which tries several branching action paths. Also, with end-to-end memory merging.
  - *Companies:* Computer-use, transit and factory systems in production face long action loops and shifting screen layouts. They also face drifting sensor baselines and falling human compliance. In CTA bus dispatching, aggressive reinforcement-learning commands cut the gain from 58% to 19% (Assumed: the source reports it, not checked here).
  - *The gap between them:* Demo agents look strong on short scripted clips. Real multi-turn settings suffer from a record that grows with every step. Agents also collapse on new mixes they never saw. SmellNet accuracy drops from 63.3% on base smells to 16.0% on unseen mixtures (Assumed: the source reports it, not checked here). Human trust also fails when people are in the loop.
- **Disproof Test:** how to prove it wrong. Let an agent append full raw page code and observation logs across 16+ chained goals (Assumed: the source reports it, not checked here). If accuracy and memory stay constant with no loops or decay over length, fixed-memory merging is not needed.
- **Source file and its SHA-256 fingerprint:** `e268e2e23bdfe720747fd7076a5f601c8cd1e061c6b99246a096a373df4bd1a5` (`mit-mmai-concepts-research` -> `analysis/why-ladder/interactive-gui-memory-mem1.json`)

<!-- Speaker Notes: Constant-Memory GUI/Embodied Agents & New-Sense Grounding. Each step on a live screen or physical sensor adds fresh clutter to the agent's history. After many steps, old clutter hides the few facts that still matter, and the agent loops. Marking clickable spots on the screen cuts web clutter. Replacing the growing pile with one updated note each step keeps memory flat and decisions steady. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: e268e2e23bdfe720 (claims_allowed: false). -->

---

# Prescriptive Decision-Focused AI & Grounded Cyber-Physical Control
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `mit-mmai-concepts-research` | `claims_allowed: false`

- **What this is:** Prescriptive, decision-focused AI trains a model on the cost of the actions it recommends. A plain forecast model is trained only to predict a number accurately. Cyber-physical control means software that steers real machines, hospitals or transit systems.
- **Why It Is a Problem:** An accurate forecast model can still make hospital, factory or transit outcomes worse. This happens once its advice meets real people and uneven costs.
- **When This Answer Flips:** Plain forecasting is enough when three things hold. Errors in both directions cost the same. Past actions were assigned at random. No human operator can override the action.
- **What teams change:** Teams used to forecast first with a squared-error score, called MSE. Also, then decide. They shipped opaque controllers where one setting affected several goals at once. Now they train on decision cost with Prescriptive Neural Networks (PNN). They copy the network into a readable decision tree, called a Mirrored OCT. They separate clashing functions with Axiomatic Design. Humans approve each physical control step.
- **Why the Mechanism Works:** Training on estimated action costs ties each update to the real, uneven penalties of operations. The estimates say what would have happened under each other action. Separating clashing functions removes structural limits that tuning settings cannot clear. Rules that humans can check keep operators willing to follow them.
- **The limit underneath (Incentive or Proxy Gap):** Forecast error is a stand-in for the real operating cost, and the two can differ. Human operators who override live systems also add feedback delay.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Operations research and multimodal AI meet in several tools. Prescriptive Neural Networks (PNN) learn from estimates of what other actions would have caused. Mirrored Optimal Classification Trees copy them into readable rules. Others are multistage Decision-Focused Learning (`arXiv:2611.34419`, November 2026) and Axiomatic FR-DP separation of functions. Grounded AI targets hard urban problems that have no single right answer.
  - *Research labs:* Applied labs build linked multimodal records for metal 3D printing by laser powder bed fusion, or LPBF. Each tiny volume gets infrared, optical and sound-emission readings. Others plan cities with a 3-stage ControlNet process from 2025 (Assumed: the source reports it, not checked here). Some build self-improving agents that discover algorithms, such as AlphaEvolve, CORAL and Meta-Harness.
  - *Companies:* Hospitals, transit agencies. Also, power-grid and supply-chain operators report large gains from training on decision cost. Hospital examples are TAVR, a heart-valve procedure. Also, REBOA trauma care. The transit example is reinforcement-learning bus dispatching on Chicago Transit Authority Route 81. The gains came only when compliance, clear reasoning and separated functions were designed in from the start.
  - *The gap between them:* Standard machine-learning teams still tune forecast error and ship opaque commands. Yet the records point the other way. In REBOA trauma tests, Regress & Compare scored -19.69% and PNN scored +17.87% (Assumed: the source reports it, not checked here). Newton Wellesley emergency room waits fell about 50% only after functions were separated (Assumed). At CTA, driver non-compliance cut the wait reduction from 58% to 19% (Assumed). Prediction accuracy alone fails in physical loops.
- **Disproof Test:** how to prove it wrong. Compare two approaches under uneven shortage or death costs. If minimising plain forecast error keeps matching decision-focused policies, prescriptive design is not needed. The same holds if aggressive opaque commands keep full operator compliance in transit and factories.
- **Source file and its SHA-256 fingerprint:** `564ae90a291bd186863f1dcf20b6cc61a2401b2d220449d7c5e6ea34b30efb77` (`mit-mmai-concepts-research` -> `analysis/why-ladder/prescriptive-decision-focused-modeling.json`)

<!-- Speaker Notes: Prescriptive Decision-Focused AI & Grounded Cyber-Physical Control. Plain forecast models treat guessing too high and too low as equal errors. In real operations, a shortage or a wrong treatment costs far more than a safe buffer. Training on action cost, and copying the network into a readable rule tree, picks safer decisions. Separating clashing goals and earning operator trust turns lab maths into real gains. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: 564ae90a291bd186 (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 7 subtopics in `multimodal_grounding_fusion_and_new_senses` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `fc28aebe61e1019b8262d5c7`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `mit-mmai-concepts-research` -> `analysis/why-ladder/pid-redundancy-uniqueness-joint-interaction.json` (fingerprint starts `217bef7b67698ee2`)
  - `mit-mmai-concepts-research` -> `analysis/why-ladder/contrastive-infonce-redundancy-trap.json` (fingerprint starts `080245ff1abfad56`)
  - `mit-mmai-concepts-research` -> `analysis/why-ladder/native-multimodal-early-fusion-scaling.json` (fingerprint starts `a50fd163829fd174`)
  - `mit-mmai-concepts-research` -> `analysis/why-ladder/flow-matching-straight-trajectories.json` (fingerprint starts `9735ba0f25badd69`)
  - `mit-mmai-concepts-research` -> `analysis/why-ladder/rlvr-dpo-faulty-rewards.json` (fingerprint starts `137b083e4bdf7af3`)
  - `mit-mmai-concepts-research` -> `analysis/why-ladder/interactive-gui-memory-mem1.json` (fingerprint starts `e268e2e23bdfe720`)
  - `mit-mmai-concepts-research` -> `analysis/why-ladder/prescriptive-decision-focused-modeling.json` (fingerprint starts `564ae90a291bd186`)
- **The longer write-up of this topic:** `docs/whitepapers/multimodal_grounding_fusion_and_new_senses.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
