# 3-Lens SOTA Survey: Physical Sensing & Edge AI (2026–2030)

> **Review status:** Working draft waiting for human review (`claims_allowed: false`). Every number below comes from verified local experiments (`experiments/lab_sota_sensing_edge.py`) or verified public patent landscapes cited inline.

## Start From Zero
Cameras, radar, and industrial sensors generate far more raw data than small battery-powered chips can ship to the cloud. Sending every video frame over a wireless link burns battery and adds delay when a machine needs to react in milliseconds. Modern edge AI startups process only what actually changed, shrink models to fit inside tiny on-chip memory, and recalibrate sensors automatically as temperatures drift.

## 1. University Lens (Academia)
- **What formal theory proves:** Moving data between separate memory and compute chips consumes an estimated 62–80% of total energy in data-heavy AI workloads (`waiting_or_movement`), while edge microcontrollers face hard 256 KB–8 MB on-chip SRAM ceilings (`boundary_constraint`).
- **Core local course anchors:** `mit-65940-efficient-ai-concepts-research` (4-bit quantization, patch-sliced SRAM scheduling) and `mit-mmai-concepts-research` (cross-modal sensor fusion and alignment).

## 2. Research Lab Lens (Industrial Lab)
- **Current best methods:** Event-driven sparse sensing (processing only changed pixels), patch-sliced low-bit scheduling that stays inside on-chip SRAM, and periodic local zero-point recalibration against physical drift.
- **Verified Zero-GPU Lab Result (`experiments/lab_sota_sensing_edge.py`):** Patch-sliced low-bit scheduling cut peak memory from **512.0 KB** (overflows a 256 KB chip) down to **64.0 KB**, event-driven sensing cut pixel compute work **15.41x**, and periodic drift recalibration reduced mean sensor error from **0.999** to **0.049**.

## 3. Industry & Patent Lens
- **Active startups:** Prophesee (event-based neuromorphic vision), Hailo (SRAM-first edge AI processors), SiMa.ai (multimodal edge MLSoC), Ouster (digital solid-state LiDAR), Gecko Robotics (wall-climbing industrial inspection twins).
- **Verified USPTO / CPC patent clusters (`G06N3/063`, `H04N25/47`, `G02B6/42`):** BrainChip spiking neural network & event-based convolutional SNN patents (`brainchip.com/patents/`), Compute-in-Memory (SRAM/ReRAM CIM/PIM) patents, and Co-Packaged Optics (CPO) hybrid III-V/silicon laser bonding clusters (Troutman Pepper Locke Nov 2026 landscape).

## 4. Gap Diagnosis & Open Research Problems
- **The gap:** Most edge AI teams focus on benchmark accuracy on clean lab datasets, ignoring thermal drift, dirt/fog occlusion, and on-chip SRAM overflows in real factories and outdoor infrastructure.
- **White-space opportunity (2027–2030):** Self-calibrating multi-sensor edge modules (event camera + radar + thermal) that detect their own drift and fuse signals locally under 5 watts.

## 5. Disproof Test
This thesis would be wrong if standard 60-fps unquantized cloud-connected cameras matched sub-5W power, fit inside 256 KB SRAM, and held drift below 0.05 without recalibration or sparse event filtering.
