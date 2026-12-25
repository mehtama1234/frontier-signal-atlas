# Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `deploying` · **Fundamental Limit**: `boundary_constraint`

## Provenance

- **Trend ID**: `trend:hardware-codesigned-tinyml-and-edge-search`
- **Theme**: `efficient_ai_systems_and_hardware_codesign`
- **Primary Anchor Source**: `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/mcunet-sram-peak-activation-budgeting.json` (`sha256: 81f1a2dac23065fa...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: TinyML co-design in MIT 6.5940 proves that peak early-layer activation SRAM—not Flash weight count—is the hard feasibility boundary on microcontrollers, and that Once-for-All supernets decouple training from per-device search.
- **Industrial Lab Signal**: Edge labs combine two-stage memory-aware search (TinyNAS), patch-based spatial scheduling (MCUNetV2), and ahead-of-time model-specific codegen (TinyEngine) with joint neural-accelerator search (NAAS).
- **Industry Deployment Signal**: Wearables, smart cameras, robotics controllers, and automotive edge chips deploy compiled static runtimes and quantized subnetworks to hit millisecond budgets under tight watt and kilobyte caps.
- **Gap Diagnosis**: Many edge teams still prune static weight count while ignoring peak live activation buffers and runtime interpreter overhead, causing models that fit in storage to crash or miss latency targets on-device.

## 5-Rung Why-Ladder

1. **What changed**: Co-designing weight-sharing architecture search (OFA / TinyNAS), patch-based early-layer inference (MCUNetV2), and ahead-of-time model-specific codegen with in-place buffers (TinyEngine).
2. **Why it helps**: Slicing early high-resolution feature maps into patches cuts peak live SRAM by 4x to 8x, while ahead-of-time codegen strips generic interpreter metadata and eliminates duplicate activation buffers.
3. **Why that matters** (`boundary_constraint`): Microcontrollers and tight edge chips have fixed on-chip SRAM walls with no DRAM swap; exceeding the ceiling on even one layer crashes execution completely.
4. **Simple picture**: Picture painting a giant mural on a tiny desk by unrolling one small square patch at a time with custom stencils instead of spreading the whole canvas and a 200-page generic manual across the floor.
5. **Disproof test**: If a standard layer-by-layer interpreter executes a high-resolution vision network inside 256 KB SRAM without patch slicing or ahead-of-time buffer scheduling, then peak activation memory and interpreter overhead are not the binding boundary.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `shelf`, `desk`, `peak`, `patch`, `custom`, `fit`

**Question & purpose**: Why does a tiny model that fits easily in a chip storage shelf still crash when it tries to run?

**Plain answer**: A tiny chip has a larger storage shelf for weights but a tiny working desk for live sketches. Early image layers draw huge temporary sketches that overflow the desk and crash the run. Running one small patch at a time with custom compiled code shrinks the peak sketch so it can fit.

**What flips the answer**: If the chip has megabytes of spare working memory or processes tiny low-resolution inputs, standard layer-by-layer execution fits without patch slicing.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Editing a huge panoramic photo on an old phone by filtering one cropped strip at a time instead of loading the entire uncompressed canvas into RAM.

**What the analogy does not preserve**: Convolutional chip math steps overlap across patch borders, so patch-based inference must either recompute border pixels or redistribute receptive fields during architecture search.

**Transfer puzzle**: An IoT camera chip has 1 MB Flash and 256 KB SRAM. A quantized model takes 280 KB in Flash yet crashes on layer 2. Why did shrinking weights further not fix it, and what two co-design changes make it run?

- **Strong**: Separates Flash (weights) from SRAM (peak live activations), identifies early-layer activation overflow, and recommends patch-based inference (MCUNetV2) plus ahead-of-time codegen with in-place buffers (TinyEngine) / memory-aware TinyNAS.
- **Partial**: Notes that intermediate activations exceed SRAM even though weights fit in Flash, without naming patch-based execution or compiler codegen.
- **Misconception**: Tries to quantize or prune weights below 200 KB assuming Flash weight size controls the layer-2 SRAM crash.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Peak Activation SRAM Wall` | The largest live temporary sketch that must fit on the chip working desk at once | Hard feasibility ceiling on microcontrollers without external DRAM. |
| `MCUNetV2 Patch-Based Inference` | Running early layers on one small spatial patch at a time to shrink the peak sketch | Cuts early-layer peak SRAM footprint by 4x to 8x while preserving input resolution. |
| `TinyEngine Ahead-of-Time Codegen` | Compiling custom model-specific code that removes the generic runtime rulebook | Eliminates runtime graph interpreter overhead and enables in-place depthwise buffer reuse. |

**Course-Repo Anchors**:
- `mit-65940-efficient-ai-concepts-research` — `analysis/why-ladder/mcunet-sram-peak-activation-budgeting.json`: Pins MIT 6.5940 Lectures 8, 10, and 11 on OFA, TinyNAS, MCUNetV2, and TinyEngine.

**Scope limits**: Anchored to MIT 6.5940 Fall 2026 Lectures 8, 10, and 11; exact SRAM savings depend on chip math step receptive field and MCU instruction set.
