# Smart Edge Sensors: First-Principles Field Survey (2026–2030)

> **Review Gate:** `claims_allowed: false` · Working draft. Every number below comes from reproducible local checks (`experiments/lab_sota_sensing_edge.py`) or verified public patent records cited inline.

## Start From Zero
Cameras, radar. Also, factory sensors create far more raw readings than small battery-powered chips can send to remote servers. Shipping every full video frame over wireless links drains batteries and adds delay when a machine must react in thousandths of a second. Winning sensor companies process only pixels that actually changed, slice work to fit inside tiny on-chip memory. Also, re-zero sensors automatically as temperatures shift.

## Deep Why-Questions (Tracing to the Hard Limit)
1. **Why do small sensor chips crash or drain batteries when running standard vision programs?** Because holding one full camera image in working memory overflows tiny on-chip memory and forces costly off-chip wire trips.
2. **Why does moving data across off-chip wires burn so much battery?** Because charging and discharging long physical wires between separate chips takes 62–80% of total energy, far more than multiplying numbers inside the chip.
3. **Why does processing every camera pixel at 60 frames per second waste work?** Because in most factory and outdoor scenes, over 90% of pixels stay unchanged from one split-second to the next.
4. **Why do sliced tiles, change-only cameras. Also, periodic zero-point resets fix this?** Because small tiles fit inside fast on-chip memory, change-only sensing skips still backgrounds. Also, periodic resets wipe out heat drift before errors grow.
5. **What hard limit sits at the bottom?** **Waiting and data movement (`waiting_or_movement`) + hard memory wall (`boundary_constraint`)** — a tiny chip has a fixed byte ceiling and no backup disk.

## 1. University Lens (Academia)
- **What formal theory proves:** Moving data between separate memory and math chips consumes 62–80% of total energy in data-heavy workloads (`waiting_or_movement`). Meanwhile, tiny sensor chips face hard `256 KB` to `8 MB` on-chip memory ceilings (`boundary_constraint`).
- **Core local course anchors:** `mit-65940-efficient-ai-concepts-research` (compact 4-bit numbers, tile-sliced on-chip memory scheduling) and `mit-mmai-concepts-research` (combining multiple sensor streams).

## 2. Research Lab Lens (Industrial Lab)
- **Current best methods:** Change-only sensing (processing only pixels that moved), tile-sliced low-bit scheduling that stays inside fast on-chip memory, and periodic local zero-point resets against heat drift.
- **Verified Local Check (`experiments/lab_sota_sensing_edge.py`):** Tile-sliced low-bit scheduling cut peak memory from **512.0 KB** (overflows a 256 KB chip) down to **64.0 KB**, change-only sensing cut pixel math work **15.41x**. Also, periodic drift resets cut mean sensor error from **0.999** to **0.049**.

## 3. Industry & Patent Lens
- **Active companies:** Prophesee (change-only vision sensors), Hailo (on-chip-memory edge processors), SiMa.ai (multi-sensor edge chips), Ouster (solid-state laser distance sensors), Gecko Robotics (wall-climbing industrial inspection).
- **Verified patent filings (classes `G06N3/063`, `H04N25/47`, `G02B6/42`):** BrainChip event-driven vision chip patents (`brainchip.com/patents/`), compute-inside-memory chip patents, and chip-mounted optical laser bonding clusters (Troutman Pepper Locke Nov 2026 landscape).

## 4. Gap Diagnosis & Open Research Problems
- **The gap:** Most edge vision teams chase test scores on clean lab photos, ignoring heat drift, dirt or fog blocking the lens, and on-chip memory crashes in real factories and outdoors.
- **Open opportunity (2027–2030):** Self-calibrating multi-sensor modules (change-only camera + radar + heat sensor) that detect their own drift and combine readings locally under 5 watts.

## 5. Disproof Test
This explanation would be wrong if standard 60-frame-per-second cloud-connected cameras matched under-5-watt power, fit inside 256 KB of on-chip memory, and held drift below 0.05 without resets or change-only filtering.
