# Power Grids & Storage Control: First-Principles Field Survey (2026–2030)

> **Review Gate:** `claims_allowed: false` · Working draft. Every number below comes from reproducible local checks (`experiments/lab_sota_energy_grid.py`) or verified public filings and patents cited inline.

## Start From Zero
Electric grids must keep power supply and power demand balanced every single second, or transformers overheat and lines shut off. Solar panels, wind turbines, batteries. Also, large computing centers change power flow much faster than older utility rules were designed to handle. Modern energy companies pair multi-day storage hardware with look-ahead control software that obeys hard voltage and transformer caps.

## Deep Why-Questions (Tracing to the Hard Limit)
1. **Why do power lines still overload even when a grid owns large batteries?** Because simple price rules charge batteries when power is cheap and wait until demand spikes before discharging, reacting too late once lines are already hot.
2. **Why does reacting after demand spikes fail?** Because a 15-minute meter delay hides local street-level congestion until current has already crossed the wire's heat limit.
3. **Why cannot a bigger price-forecast model fix that delay alone?** Because predicting tomorrow's average price does not enforce the second-by-second amp cap on each physical transformer.
4. **Why does look-ahead control with a hard safety cap work?** Because it pre-charges batteries during spare midday headroom and clamps every battery command inside the transformer's safe power envelope before switching hardware.
5. **What hard limit sits at the bottom?** **Hard physical boundary (`boundary_constraint`) + delayed feedback (`feedback_or_delay`)** — copper wires and transformers physically melt past their rated load. Also, late readings arrive after the limit is broken.

## 1. University Lens (Academia)
- **What formal theory proves:** Safe grid control is a constrained planning problem (`boundary_constraint` + `feedback_or_delay`). Open-loop price guessing fails whenever 15-minute meter delays hide local line congestion.
- **Core local course anchors:** `stanford-aa203-optimal-learning-control-concepts-research` (constrained control & safety filters) and `apmonitor-interactive-control-engineering-concepts-research` (step-by-step look-ahead look-ahead control).

## 2. Research Lab Lens (Industrial Lab)
- **Current best methods:** Look-ahead control paired with hard safety filters that clamp every proposed battery charge or discharge command inside the safe transformer and voltage envelope before switching hardware.
- **Verified Local Check (`experiments/lab_sota_energy_grid.py`):** On a 24-hour solar-and-evening-peak feeder with a hard `10.0 MW` transformer cap, a simple price rule broke the cap **4 times** (peak **10.35 MW**). Meanwhile, look-ahead constrained control pre-charged within headroom and held overloads to **0** (peak **10.00 MW**).

## 3. Industry & Patent Lens
- **Active companies & proof points:** Form Energy (100-hour iron-air storage. 12 GWh US supply agreement with Crusoe for computing centers in March 2026), Span.IO (circuit-level hard amp limits), AutoGrid/Uplight (coordinated power networks), Gridware (pole-mounted fault sensing), Emerald AI (flexible computing-center load shaping).
- **Verified patent filings (classes `H02J3/00`, `H02J3/32`):** `US9960637B2` (renewable integrated storage), `US11387654B2` (grid-tie battery storage control), `US10536007B2` (battery cell balancing), `US20230294544A1` (constant active power grid cap control).

## 4. Gap Diagnosis & Open Research Problems
- **The gap:** Most software-only energy companies forecast electricity prices well, but lack direct hardware-verified control loops inside utility substations or home breaker panels.
- **Open opportunity (2027–2030):** Guaranteed sub-second computing-center load flexibility coupled to multi-day storage so utilities can approve grid connections in months instead of 5–7 years.

## 5. Disproof Test
This explanation would be wrong if simple price-threshold battery controllers without look-ahead headroom planning achieved zero transformer and voltage overloads across high-solar, evening-spike feeders.
