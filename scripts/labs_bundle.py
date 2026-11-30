#!/usr/bin/env python3
"""Zero-GPU interactive micro-labs (pure vanilla JS + SVG) for Frontier Signal Desk v2."""
from __future__ import annotations

THEME_TO_LAB = {
    "test_time_compute_and_self_improvement": "lab-search-proxy",
    "strategic_agents_and_market_mechanisms": "lab-auction-shading",
    "physical_ai_control_and_world_models": "lab-mpc-shift",
    "representation_geometry_and_efficient_models": "lab-attention-io",
    "collective_dynamics_and_phase_transitions": "lab-kuramoto-phase",
    "scientific_discovery_and_structure_recovery": "lab-sindy-noise",
    "ai_native_software_engineering": "lab-review-cage",
<<<<<<< HEAD
    "autonomous_software_factories_and_ops": "lab-cache-economics",
    "efficient_ai_systems_and_hardware_codesign": "lab-quant-compression",
    "world_models_industrial_verticals": "lab-wm-rollout",
    "world_model_evaluation_and_economics": "lab-wm-economics",
    "end_to_end_ai_agents_systems_safety_and_trust": "lab-agent-trust",
    "ai_infrastructure_training_and_serving": "lab-disagg-serving",
    "ai_for_science_bio_and_materials": "lab-wetlab-funnel",
    "data_flywheels_continual_learning_and_memory": "lab-synthetic-collapse",
    "preference_alignment_interpretability_and_safety": "lab-goodhart-patch",
    "generative_flows_sdes_and_embodied_manipulation": "lab-flow-impedance",
    "information_limits_convexity_and_causal_rigor": "lab-collider-pooling",
    "distributed_consensus_parallel_silicon_and_production_ai": "lab-roofline-raft",
=======
    "multimodal_grounding_fusion_and_new_senses": "lab-multimodal-pid",
>>>>>>> 3098c9c (Integrate MIT MMAI Spring 2026 (mit-mmai-concepts-research): 14-repo graph (415 packets), Theme 9, 3 trend briefs, 3 signals, Lab 8)
}

LAB_META = [
    (
        "lab-search-proxy",
        "test_time_compute_and_self_improvement",
        "Lab 1 · Test-Time Search Coverage vs. Verifier Proxy Hacking",
        "Dial sampling budget N, single-try solve rate p, and verifier false-positive rate ε. Watch true pass@N rise monotonically while imperfect-verifier best-of-N peaks and collapses under proxy hacking.",
    ),
    (
        "lab-auction-shading",
        "strategic_agents_and_market_mechanisms",
        "Lab 2 · Second-Price Truthfulness vs. First-Price Bid Shading",
        "Compare expected surplus vs. bid b under Second-Price (Vickrey) and First-Price auctions with k rivals. Watch Vickrey peak at truthful bidding b = v while First-Price shifts strictly below v.",
    ),
    (
        "lab-mpc-shift",
        "physical_ai_control_and_world_models",
        "Lab 3 · Receding-Horizon MPC vs. Open-Loop Covariate Shift",
        "Dial disturbance / model mismatch σ and MPC lookahead H. Watch open-loop imitation drift quadratically off-track while closed-loop MPC recovers — unless H is too short to stop before the boundary.",
    ),
    (
        "lab-attention-io",
        "representation_geometry_and_efficient_models",
        "Lab 4 · Long-Context Attention Memory-Movement Wall",
        "Dial sequence length L and model width d. Watch quadratic score/KV memory traffic overtake arithmetic compute and flip the bottleneck from FLOPs to waiting on memory movement.",
    ),
    (
        "lab-kuramoto-phase",
        "collective_dynamics_and_phase_transitions",
        "Lab 5 · Coupled Phase Transition & Kuramoto Synchronization",
        "Drag coupling strength K across the critical threshold K_c = 2γ. Below K_c the order parameter stays flat at 0; above K_c oscillators snap into global phase lock-in.",
    ),
    (
        "lab-sindy-noise",
        "scientific_discovery_and_structure_recovery",
        "Lab 6 · Sparse Equation Discovery (SINDy) Under Measurement Noise",
        "Dial measurement noise σ and sparsity threshold λ on true law dx/dt = -0.5x + 0.3x³. See exact recovery in the sweet spot, spurious terms when λ is too low, and dropped true terms when noise overwhelms differentiation.",
    ),
    (
        "lab-review-cage",
        "ai_native_software_engineering",
        "Lab 7 · AI PR Volume, Security False-Positive Noise & Verifier-Cage Relief",
        "Dial AI PR volume multiplier M, AI scanner false-positive rate fp, and deterministic test-cage coverage c. Watch human review queue utilization blow past 100% under the Faros + Semgrep regime until deterministic cages absorb routine checks.",
    ),
    (
<<<<<<< HEAD
        "lab-cache-economics",
        "autonomous_software_factories_and_ops",
        "Lab 8 · Multi-Turn Agent Loop Cost: Prompt-Cache Prefix Stability & Tiered Routing",
        "Dial agent turns T, prompt-cache hit rate h, and fast/diffusion model routing share r. Watch quadratic uncached token bills explode over long loops versus prefix-stable caching and tiered routing.",
    ),
    (
        "lab-quant-compression",
        "efficient_ai_systems_and_hardware_codesign",
        "Lab 9 · Quantization Bit-Width vs. HBM Speedup & Outlier Error",
        "Dial weight/activation precision bits b and outlier-channel ratio o. Watch HBM bandwidth speedup jump at 4-bit while unmitigated outlier channels spike perplexity unless isolated in block scaling.",
    ),
    (
        "lab-wm-rollout",
        "world_models_industrial_verticals",
        "Lab 10 · World-Model Rollout Horizon vs. Physics Anchoring",
        "Dial rollout horizon H and physics-anchor frequency f. Watch unanchored video/world-model trajectories diverge quadratically while periodic real/physics grounding keeps trajectory error bounded.",
    ),
    (
        "lab-wm-economics",
        "world_model_evaluation_and_economics",
        "Lab 11 · World-Model Sim Cost vs. Physical Fleet Economics",
        "Dial sim-to-real transfer gap g and GPU sim-hour cost. Compare total validation cost per verified edge-case mile between pure physical fleets and hybrid sim + real verification.",
    ),
    (
        "lab-agent-trust",
        "end_to_end_ai_agents_systems_safety_and_trust",
        "Lab 12 · Multi-Step Agent Horizon Reliability & Safety-Gate Recall",
        "Dial task steps K, per-step success p, and deterministic safety-gate recall r. Watch end-to-end reliability decay as p^K while high-recall boundary gates bound catastrophic failure rates.",
    ),
    (
        "lab-disagg-serving",
        "ai_infrastructure_training_and_serving",
        "Lab 13 · Colocated vs. Disaggregated Prefill/Decode Goodput",
        "Dial prompt length L and interconnect bandwidth B. Watch colocated P99 decode latency stall under long prompts while disaggregated pools (DistServe/Mooncake) stay smooth once B clears KV-transfer cost.",
    ),
    (
        "lab-wetlab-funnel",
        "ai_for_science_bio_and_materials",
        "Lab 14 · AI Science Generation vs. DFT & Wet-Lab Synthesis Funnel",
        "Dial AI candidate batch N, DFT stability pass rate d, and physical synthesizability s. Watch 10,000 virtual candidates narrow to a handful of verified lab hits—showing why active negative-label filtering dominates.",
    ),
    (
        "lab-synthetic-collapse",
        "data_flywheels_continual_learning_and_memory",
        "Lab 15 · Recursive Model Collapse vs. Settlement / Verifier-Filtered Flywheel",
        "Dial generation rounds G and external verifier / Settlement gate strength v. Watch unfiltered self-training lose tail fidelity (Shumailov/KAUST TTT drift) while verifier-gated updates preserve real accuracy.",
    ),
    (
        "lab-goodhart-patch",
        "preference_alignment_interpretability_and_safety",
        "Lab 16 · Goodhart Reward Overoptimization & Observational Probe vs. Causal Patch",
        "Dial KL drift distance d and bystander coupling noise σ. Watch true human quality peak and collapse while proxy reward climbs linearly—and see a 95%+ observational probe still yield 0% causal effect under activation patching.",
    ),
    (
        "lab-flow-impedance",
        "generative_flows_sdes_and_embodied_manipulation",
        "Lab 17 · Straight OT Flow Sampling Steps & Compliant Impedance Contact Force",
        "Dial Euler sampling steps S and arm stiffness Kp under 2 mm camera jitter. Watch straight optimal-transport paths achieve low error in 4–8 steps while compliant impedance caps peak contact force 100x below rigid tracking.",
    ),
    (
        "lab-collider-pooling",
        "information_limits_convexity_and_causal_rigor",
        "Lab 18 · Causal Collider Bias & Small-Group Hierarchical Partial Pooling",
        "Dial collider selection threshold τ and small-group sample size n. Watch conditioning on a shared effect invent strong negative correlation out of thin air while partial pooling slashes small-group estimation error.",
    ),
    (
        "lab-roofline-raft",
        "distributed_consensus_parallel_silicon_and_production_ai",
        "Lab 19 · Amdahl's Serial Ceiling & Idempotent Retries Under Network Reply Loss",
        "Dial serial code fraction s and network reply drop rate p. Watch even a 10% serial step cap 1,000 cores under 10x speedup, and see naive retry loops double-charge requests that idempotency keys execute exactly once.",
=======
        "lab-multimodal-pid",
        "multimodal_grounding_fusion_and_new_senses",
        "Lab 8 · Multimodal Interaction Ceiling (Late vs. Early Fusion) & Modality Starvation",
        "Dial joint-only interaction share S, fast-modality dominance ratio R, and adaptive masking rate m. Watch late additive fusion hit a hard ceiling at 1 - 0.5·S while unbalanced training starves the slow modality unless adaptive masking is active.",
>>>>>>> 3098c9c (Integrate MIT MMAI Spring 2026 (mit-mmai-concepts-research): 14-repo graph (415 packets), Theme 9, 3 trend briefs, 3 signals, Lab 8)
    ),
]


def lab_container_html(lab_id: str) -> str:
    meta = next(m for m in LAB_META if m[0] == lab_id)
    _, _, title, desc = meta
    return f"""<section class="panel lab-box" id="{lab_id}" data-lab="{lab_id}">
  <p class="eyebrow">Zero-GPU Interactive Micro-Lab</p>
  <h3>{title}</h3>
  <p>{desc}</p>
  <div class="lab-controls"></div>
  <div class="lab-stage"></div>
  <p class="lab-readout"></p>
</section>"""


LABS_JS = r"""
(function () {
  function svgEl(w, h, inner) {
    return `<svg viewBox="0 0 ${w} ${h}" width="100%" style="max-width:${w}px;height:auto;background:#faf6f0;border:1px solid #ddd2c3;border-radius:6px;display:block">${inner}</svg>`;
  }

  function slider(id, label, min, max, step, val) {
    return `<label style="display:inline-flex;flex-direction:column;gap:2px;font-family:sans-serif;font-size:0.82rem;margin-right:1rem;margin-bottom:0.5rem">
      <span>${label}: <strong data-val-for="${id}">${val}</strong></span>
      <input type="range" data-input="${id}" min="${min}" max="${max}" step="${step}" value="${val}" />
    </label>`;
  }

  // Lab 1: Test-Time Search Coverage vs Verifier Proxy Hacking
  function initSearchProxy(el) {
    const ctrls = el.querySelector('.lab-controls');
    const stage = el.querySelector('.lab-stage');
    const out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('N', 'Samples N', 1, 64, 1, 16) + slider('p', 'Base solve rate p', 0.05, 0.50, 0.01, 0.15) + slider('eps', 'Verifier false-pos ε', 0.00, 0.40, 0.01, 0.12);
    function render() {
      const N = +ctrls.querySelector('[data-input="N"]').value;
      const p = +ctrls.querySelector('[data-input="p"]').value;
      const eps = +ctrls.querySelector('[data-input="eps"]').value;
      ctrls.querySelector('[data-val-for="N"]').textContent = N;
      ctrls.querySelector('[data-val-for="p"]').textContent = p.toFixed(2);
      ctrls.querySelector('[data-val-for="eps"]').textContent = eps.toFixed(2);

      // Model: true coverage pass@k = 1-(1-p)^k; verifier best-of-k selected accuracy
      // Among k samples, true positives ~ Binomial(k, p*(1-0.05)), false positives ~ Binomial(k, (1-p)*eps).
      // Approximate expected selected precision given verifier picks highest proxy score with noise:
      function selAcc(k) {
        const cov = 1 - Math.pow(1 - p, k);
        if (eps === 0) return cov;
        // Proxy-hacking pressure grows with log(k): false positives compete with true solutions
        const fpRate = 1 - Math.pow(1 - (1 - p) * eps, k);
        const trueSignal = p * (1 - 0.1 * Math.log2(k + 1) * eps);
        const proxyNoise = (1 - p) * eps * (1 + 0.45 * Math.log2(k + 1));
        return cov * (trueSignal / (trueSignal + proxyNoise + 1e-9)) * (1 - 0.15 * fpRate * eps);
      }

      const W = 540, H = 200, pad = 34;
      let ptsCov = [], ptsSel = [];
      for (let k = 1; k <= 64; k++) {
        const x = pad + ((k - 1) / 63) * (W - 2 * pad);
        const yC = H - pad - (1 - Math.pow(1 - p, k)) * (H - 2 * pad);
        const yS = H - pad - Math.max(0, Math.min(1, selAcc(k))) * (H - 2 * pad);
        ptsCov.push(`${x.toFixed(1)},${yC.toFixed(1)}`);
        ptsSel.push(`${x.toFixed(1)},${yS.toFixed(1)}`);
      }
      const xN = pad + ((N - 1) / 63) * (W - 2 * pad);
      const covN = 1 - Math.pow(1 - p, N);
      const selN = Math.max(0, Math.min(1, selAcc(N)));
      const inner = `
        <line x1="${pad}" y1="${H-pad}" x2="${W-pad}" y2="${H-pad}" stroke="#998b7d"/>
        <line x1="${pad}" y1="${pad}" x2="${pad}" y2="${H-pad}" stroke="#998b7d"/>
        <line x1="${xN}" y1="${pad}" x2="${xN}" y2="${H-pad}" stroke="#a64b2a" stroke-dasharray="4,3"/>
        <polyline fill="none" stroke="#1f5f5b" stroke-width="2.5" points="${ptsCov.join(' ')}"/>
        <polyline fill="none" stroke="#a64b2a" stroke-width="2.5" points="${ptsSel.join(' ')}"/>
        <text x="${pad+6}" y="${pad+12}" font-size="11" fill="#1f5f5b" font-family="sans-serif">True pass@N coverage</text>
        <text x="${pad+6}" y="${pad+26}" font-size="11" fill="#a64b2a" font-family="sans-serif">Imperfect-verifier selection</text>
        <text x="${W-pad-60}" y="${H-10}" font-size="11" fill="#66584f" font-family="sans-serif">N = 1..64</text>`;
      stage.innerHTML = svgEl(W, H, inner);
      out.innerHTML = `At <strong>N = ${N}</strong>: true coverage <code>pass@N = ${(covN*100).toFixed(1)}%</code>, selected accuracy = <code>${(selN*100).toFixed(1)}%</code>, verifier selection gap = <code>${((covN-selN)*100).toFixed(1)} pts</code>. ${eps === 0 ? 'With an exact verifier (ε = 0), selection matches coverage.' : 'With ε > 0, extra samples widen the proxy-hacking gap.'}`;
    }
    ctrls.addEventListener('input', render);
    render();
  }

  // Lab 2: Auction Truthfulness vs First-Price Shading
  function initAuction(el) {
    const ctrls = el.querySelector('.lab-controls');
    const stage = el.querySelector('.lab-stage');
    const out = el.querySelector('.lab-readout');
    ctrls.innerHTML = `<label style="display:inline-flex;flex-direction:column;gap:2px;font-family:sans-serif;font-size:0.82rem;margin-right:1rem;margin-bottom:0.5rem">
      <span>Rule</span>
      <select data-input="rule"><option value="second">Second-Price (Vickrey)</option><option value="first">First-Price</option></select>
    </label>` + slider('v', 'True value v', 20, 100, 5, 70) + slider('b', 'Your bid b', 0, 100, 2, 70) + slider('k', 'Rivals k', 1, 6, 1, 2);

    function render() {
      const rule = ctrls.querySelector('[data-input="rule"]').value;
      const v = +ctrls.querySelector('[data-input="v"]').value;
      const b = +ctrls.querySelector('[data-input="b"]').value;
      const k = +ctrls.querySelector('[data-input="k"]').value;
      ctrls.querySelector('[data-val-for="v"]').textContent = v;
      ctrls.querySelector('[data-val-for="b"]').textContent = b;
      ctrls.querySelector('[data-val-for="k"]').textContent = k;

      // Rivals draw uniform [0, 100]; max of k rivals has CDF (x/100)^k, E[max | max < b] = (k/(k+1))*b
      function surplus(bid) {
        const winP = Math.pow(bid / 100, k);
        if (rule === 'first') return winP * (v - bid);
        const expPay = (k / (k + 1)) * bid;
        return winP * (v - expPay);
      }
      const optB = rule === 'second' ? v : (k / (k + 1)) * v;
      const W = 540, H = 200, pad = 34;
      let maxS = 1;
      for (let x = 0; x <= 100; x += 2) maxS = Math.max(maxS, Math.abs(surplus(x)));
      let pts = [];
      for (let x = 0; x <= 100; x += 2) {
        const px = pad + (x / 100) * (W - 2 * pad);
        const py = H - pad - ((surplus(x) + maxS * 0.2) / (maxS * 1.3)) * (H - 2 * pad);
        pts.push(`${px.toFixed(1)},${Math.max(pad, Math.min(H - pad, py)).toFixed(1)}`);
      }
      const xV = pad + (v / 100) * (W - 2 * pad);
      const xB = pad + (b / 100) * (W - 2 * pad);
      const xOpt = pad + (optB / 100) * (W - 2 * pad);
      const inner = `
        <line x1="${pad}" y1="${H-pad}" x2="${W-pad}" y2="${H-pad}" stroke="#998b7d"/>
        <line x1="${xV}" y1="${pad}" x2="${xV}" y2="${H-pad}" stroke="#1f5f5b" stroke-dasharray="3,3"/>
        <line x1="${xOpt}" y1="${pad}" x2="${xOpt}" y2="${H-pad}" stroke="#8a5a00" stroke-dasharray="2,2"/>
        <line x1="${xB}" y1="${pad}" x2="${xB}" y2="${H-pad}" stroke="#a64b2a" stroke-width="2"/>
        <polyline fill="none" stroke="#2c221e" stroke-width="2.5" points="${pts.join(' ')}"/>
        <text x="${pad+6}" y="${pad+12}" font-size="11" fill="#1f5f5b" font-family="sans-serif">True value v=${v}</text>
        <text x="${pad+120}" y="${pad+12}" font-size="11" fill="#8a5a00" font-family="sans-serif">Optimal bid b*=${optB.toFixed(1)}</text>
        <text x="${pad+260}" y="${pad+12}" font-size="11" fill="#a64b2a" font-family="sans-serif">Your bid b=${b}</text>`;
      stage.innerHTML = svgEl(W, H, inner);
      out.innerHTML = `Expected surplus at <code>b = ${b}</code>: <strong>${surplus(b).toFixed(2)}</strong> (optimal <code>b* = ${optB.toFixed(1)}</code> gives <strong>${surplus(optB).toFixed(2)}</strong>). ${rule === 'second' ? 'Under Second-Price, bidding true value v maximizes surplus.' : 'Under First-Price, truthful bidding earns 0; optimal bid shades down to (k/(k+1))v.'}`;
    }
    ctrls.addEventListener('input', render);
    ctrls.addEventListener('change', render);
    render();
  }

  // Lab 3: MPC Receding Horizon vs Open-Loop Covariate Shift
  function initMpc(el) {
    const ctrls = el.querySelector('.lab-controls');
    const stage = el.querySelector('.lab-stage');
    const out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('sigma', 'Bump / model mismatch σ', 0.00, 0.50, 0.02, 0.20) + slider('H', 'MPC horizon H', 1, 12, 1, 5);
    function render() {
      const sigma = +ctrls.querySelector('[data-input="sigma"]').value;
      const H = +ctrls.querySelector('[data-input="H"]').value;
      ctrls.querySelector('[data-val-for="sigma"]').textContent = sigma.toFixed(2);
      ctrls.querySelector('[data-val-for="H"]').textContent = H;

      const T = 24;
      let openPos = [0], mpcPos = [0];
      let xO = 0, vO = 0, xM = 0, vM = 0;
      for (let t = 1; t <= T; t++) {
        const bump = sigma * Math.sin(t * 0.75) + sigma * 0.35;
        // Open-loop imitation: preplanned zero correction, error compounds quadratically
        vO += bump * 0.35;
        xO += vO;
        openPos.push(xO);
        // Receding-horizon MPC: re-measures xM each step, gain scales with lookahead H
        const gain = Math.min(0.85, 0.12 * H);
        const u = -gain * xM - 0.55 * vM;
        vM += u + bump * 0.35;
        xM += vM;
        mpcPos.push(xM);
      }
      const W = 540, Hpx = 200, pad = 34;
      const maxY = Math.max(2, ...openPos.map(Math.abs), ...mpcPos.map(Math.abs));
      const midY = Hpx / 2;
      const mapPts = arr => arr.map((y, i) => `${(pad + (i / T) * (W - 2 * pad)).toFixed(1)},${(midY - (y / maxY) * (Hpx / 2 - pad)).toFixed(1)}`).join(' ');
      const inner = `
        <line x1="${pad}" y1="${midY}" x2="${W-pad}" y2="${midY}" stroke="#998b7d" stroke-dasharray="3,3"/>
        <polyline fill="none" stroke="#a64b2a" stroke-width="2.5" points="${mapPts(openPos)}"/>
        <polyline fill="none" stroke="#1f5f5b" stroke-width="2.5" points="${mapPts(mpcPos)}"/>
        <text x="${pad+6}" y="${pad}" font-size="11" fill="#a64b2a" font-family="sans-serif">Open-loop imitation (compounding drift)</text>
        <text x="${pad+6}" y="${pad+14}" font-size="11" fill="#1f5f5b" font-family="sans-serif">Receding-horizon MPC (re-measured each step)</text>`;
      stage.innerHTML = svgEl(W, Hpx, inner);
      out.innerHTML = `Final track error after ${T} steps: open-loop = <code>${Math.abs(xO).toFixed(2)}</code> vs. MPC (H=${H}) = <code>${Math.abs(xM).toFixed(2)}</code>. ${H <= 2 && sigma > 0.15 ? 'Warning: very short horizon H weakens damping.' : 'Re-measuring every step stops error from compounding.'}`;
    }
    ctrls.addEventListener('input', render);
    render();
  }

  // Lab 4: Attention Memory-Movement Wall
  function initAttentionIo(el) {
    const ctrls = el.querySelector('.lab-controls');
    const stage = el.querySelector('.lab-stage');
    const out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('expL', 'Sequence length 2^k (k)', 9, 17, 1, 13) + slider('d', 'Model width d', 1024, 8192, 1024, 4096);
    function render() {
      const k = +ctrls.querySelector('[data-input="expL"]').value;
      const L = Math.pow(2, k);
      const d = +ctrls.querySelector('[data-input="d"]').value;
      ctrls.querySelector('[data-val-for="expL"]').textContent = `${k} (L=${L.toLocaleString()})`;
      ctrls.querySelector('[data-val-for="d"]').textContent = d;

      // Normalized relative costs: standard attention score matrix O(L^2), linear/tiled KV IO O(L*d)
      const quadScores = (L * L) / 1e6;
      const linearProj = (L * d) / 1e6;
      const ratio = quadScores / (linearProj + 1e-9);
      const W = 540, H = 170, pad = 36;
      const maxBar = Math.max(quadScores, linearProj, 1);
      const wQ = Math.max(8, (Math.log10(quadScores + 1) / Math.log10(maxBar + 1)) * (W - 210));
      const wL = Math.max(8, (Math.log10(linearProj + 1) / Math.log10(maxBar + 1)) * (W - 210));
      const inner = `
        <text x="16" y="52" font-size="12" fill="#261e1a" font-family="sans-serif">Quadratic L² pairs</text>
        <rect x="160" y="38" width="${wQ.toFixed(1)}" height="24" rx="4" fill="#a64b2a"/>
        <text x="${(168+wQ).toFixed(1)}" y="54" font-size="11" fill="#261e1a" font-family="monospace">${quadScores.toFixed(1)}M</text>
        <text x="16" y="102" font-size="12" fill="#261e1a" font-family="sans-serif">Linear L×d width</text>
        <rect x="160" y="88" width="${wL.toFixed(1)}" height="24" rx="4" fill="#1f5f5b"/>
        <text x="${(168+wL).toFixed(1)}" y="104" font-size="11" fill="#261e1a" font-family="monospace">${linearProj.toFixed(1)}M</text>
        <text x="16" y="148" font-size="11" fill="#66584f" font-family="sans-serif">Log-scaled work units · Crossover occurs when L exceeds d (${d.toLocaleString()} tokens)</text>`;
      stage.innerHTML = svgEl(W, H, inner);
      out.innerHTML = `At <code>L = ${L.toLocaleString()}</code> and <code>d = ${d}</code>, pairwise attention is <strong>${ratio.toFixed(2)}×</strong> the linear projection size. ${L > d ? 'Regime: quadratic attention & KV movement dominate!' : 'Regime: linear projections dominate until L crosses d.'}`;
    }
    ctrls.addEventListener('input', render);
    render();
  }

  // Lab 5: Kuramoto Phase Transition
  function initKuramoto(el) {
    const ctrls = el.querySelector('.lab-controls');
    const stage = el.querySelector('.lab-stage');
    const out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('K', 'Coupling strength K', 0.0, 4.0, 0.05, 2.4) + slider('gamma', 'Frequency spread γ', 0.2, 1.5, 0.05, 0.8);
    function render() {
      const K = +ctrls.querySelector('[data-input="K"]').value;
      const g = +ctrls.querySelector('[data-input="gamma"]').value;
      ctrls.querySelector('[data-val-for="K"]').textContent = K.toFixed(2);
      ctrls.querySelector('[data-val-for="gamma"]').textContent = g.toFixed(2);

      const Kc = 2 * g;
      const r = K > Kc ? Math.sqrt(1 - Kc / K) : 0;
      const W = 540, H = 200, pad = 34;
      let pts = [];
      for (let i = 0; i <= 80; i++) {
        const ki = (i / 80) * 4.0;
        const ri = ki > Kc ? Math.sqrt(1 - Kc / ki) : 0;
        const x = pad + (ki / 4.0) * 300;
        const y = H - pad - ri * (H - 2 * pad);
        pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
      }
      const xK = pad + (K / 4.0) * 300;
      const xKc = pad + Math.min(4, Kc) / 4.0 * 300;
      // Oscillator phase ring on right side
      const cx = 445, cy = 100, rad = 58;
      let dots = `<circle cx="${cx}" cy="${cy}" r="${rad}" fill="none" stroke="#998b7d"/>`;
      for (let j = 0; j < 20; j++) {
        const spread = (1 - r) * Math.PI;
        const ang = -Math.PI / 2 + ((j / 19) * 2 - 1) * spread;
        const dx = cx + rad * Math.cos(ang), dy = cy + rad * Math.sin(ang);
        dots += `<circle cx="${dx.toFixed(1)}" cy="${dy.toFixed(1)}" r="4" fill="${r > 0 ? '#1f5f5b' : '#a64b2a'}"/>`;
      }
      const inner = `
        <line x1="${pad}" y1="${H-pad}" x2="${pad+300}" y2="${H-pad}" stroke="#998b7d"/>
        <line x1="${xKc}" y1="${pad}" x2="${xKc}" y2="${H-pad}" stroke="#8a5a00" stroke-dasharray="3,3"/>
        <line x1="${xK}" y1="${pad}" x2="${xK}" y2="${H-pad}" stroke="#a64b2a" stroke-width="2"/>
        <polyline fill="none" stroke="#1f5f5b" stroke-width="2.5" points="${pts.join(' ')}"/>
        ${dots}
        <text x="${pad+4}" y="${pad+12}" font-size="11" fill="#8a5a00" font-family="sans-serif">Critical Kc = 2γ = ${Kc.toFixed(2)}</text>
        <text x="${cx-34}" y="${H-16}" font-size="11" fill="#66584f" font-family="sans-serif">Order r = ${r.toFixed(2)}</text>`;
      stage.innerHTML = svgEl(W, H, inner);
      out.innerHTML = `Critical threshold <code>K_c = ${Kc.toFixed(2)}</code>. At <code>K = ${K.toFixed(2)}</code>, global synchronization order parameter <strong>r = ${r.toFixed(3)}</strong> (${K <= Kc ? 'incoherent scatter — below threshold' : 'phase-locked collective order!'}).`;
    }
    ctrls.addEventListener('input', render);
    render();
  }

  // Lab 6: Sparse Equation Discovery (SINDy) under Noise
  function initSindy(el) {
    const ctrls = el.querySelector('.lab-controls');
    const stage = el.querySelector('.lab-stage');
    const out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('noise', 'Measurement noise σ', 0.00, 0.50, 0.02, 0.08) + slider('lam', 'Sparsity threshold λ', 0.02, 0.70, 0.02, 0.15);
    function render() {
      const noise = +ctrls.querySelector('[data-input="noise"]').value;
      const lam = +ctrls.querySelector('[data-input="lam"]').value;
      ctrls.querySelector('[data-val-for="noise"]').textContent = noise.toFixed(2);
      ctrls.querySelector('[data-val-for="lam"]').textContent = lam.toFixed(2);

      // Deterministic pseudo-noisy estimates for library [1, x, x^2, x^3, sin(x)]
      // True law: dx/dt = 0*1 - 0.50*x + 0*x^2 + 0.30*x^3 + 0*sin(x)
      const names = ['1', 'x', 'x²', 'x³', 'sin(x)'];
      const trueC = [0.0, -0.50, 0.0, 0.30, 0.0];
      const bias = [0.32, 0.18, -0.42, -0.28, 0.55];
      const est = trueC.map((c, i) => c + noise * bias[i]);
      const kept = est.map(c => (Math.abs(c) >= lam ? c : 0));

      const W = 540, H = 185, pad = 34;
      const bw = 70, gap = 24;
      let bars = `<line x1="${pad}" y1="100" x2="${W-pad}" y2="100" stroke="#998b7d"/>`;
      names.forEach((nm, i) => {
        const x = pad + 18 + i * (bw + gap);
        const val = kept[i];
        const h = Math.min(72, Math.abs(val) * 110);
        const y = val >= 0 ? 100 - h : 100;
        const isTrue = trueC[i] !== 0;
        const fill = val === 0 ? '#ddd2c3' : (isTrue ? '#1f5f5b' : '#a64b2a');
        bars += `<rect x="${x}" y="${y.toFixed(1)}" width="${bw}" height="${Math.max(3, h).toFixed(1)}" rx="3" fill="${fill}"/>
          <text x="${x + bw/2}" y="172" text-anchor="middle" font-size="12" fill="#261e1a" font-family="monospace">${nm}</text>
          <text x="${x + bw/2}" y="${(val >= 0 ? y - 5 : y + h + 13).toFixed(1)}" text-anchor="middle" font-size="10" fill="#261e1a" font-family="monospace">${val.toFixed(2)}</text>`;
      });
      stage.innerHTML = svgEl(W, H, bars);
      const exact = kept.every((c, i) => (c !== 0) === (trueC[i] !== 0));
      const eq = names.map((nm, i) => kept[i] !== 0 ? `${kept[i] >= 0 ? '+' : ''}${kept[i].toFixed(2)}·${nm}` : '').filter(Boolean).join(' ') || '0';
      out.innerHTML = `Recovered law: <code>dx/dt ≈ ${eq}</code> (true: <code>-0.50·x + 0.30·x³</code>). <strong>${exact ? 'Exact sparse support recovered!' : 'Support mismatch — adjust λ or reduce noise σ.'}</strong>`;
    }
    ctrls.addEventListener('input', render);
    render();
  }

  // Lab 7: AI PR Volume, Security FP Noise & Verifier-Cage Relief
  function initReviewCage(el) {
    const ctrls = el.querySelector('.lab-controls');
    const stage = el.querySelector('.lab-stage');
    const out = el.querySelector('.lab-readout');
    ctrls.innerHTML =
      slider('M', 'AI PR volume ×M', 1.0, 3.0, 0.1, 2.0) +
      slider('fp', 'Scanner false-pos fp', 0.05, 0.90, 0.05, 0.85) +
      slider('cov', 'Verifier-cage coverage c', 0.0, 0.90, 0.05, 0.25);

    function render() {
      const M = +ctrls.querySelector('[data-input="M"]').value;
      const fp = +ctrls.querySelector('[data-input="fp"]').value;
      const cov = +ctrls.querySelector('[data-input="cov"]').value;
      ctrls.querySelector('[data-val-for="M"]').textContent = M.toFixed(1) + '×';
      ctrls.querySelector('[data-val-for="fp"]').textContent = Math.round(fp * 100) + '%';
      ctrls.querySelector('[data-val-for="cov"]').textContent = Math.round(cov * 100) + '%';

      const baseUtil = 0.60;
      const triageFactor = 1.0 + 0.55 * (fp / Math.max(0.15, 1 - 0.65 * fp));
      const cageRelief = 1.0 - 0.65 * cov;
      const util = baseUtil * M * triageFactor * cageRelief;
      const escapeRate = Math.min(0.65, 0.04 + 0.28 * Math.max(0, util - 0.80) + 0.22 * fp * (1 - 0.7 * cov));

      const W = 540, H = 190, pad = 34;
      const barW = 140;
      const uCap = Math.min(1.8, util);
      const uH = (uCap / 1.8) * (H - 2 * pad);
      const eH = escapeRate * (H - 2 * pad);
      const threshY = H - pad - (1.0 / 1.8) * (H - 2 * pad);
      const uFill = util >= 1.0 ? '#a64b2a' : (util >= 0.82 ? '#b87a24' : '#1f5f5b');
      const inner = `
        <line x1="${pad}" y1="${H-pad}" x2="${W-pad}" y2="${H-pad}" stroke="#998b7d"/>
        <line x1="${pad}" y1="${threshY.toFixed(1)}" x2="${W-pad}" y2="${threshY.toFixed(1)}" stroke="#a64b2a" stroke-dasharray="5,4"/>
        <text x="${W-pad-4}" y="${(threshY-5).toFixed(1)}" text-anchor="end" font-size="10" fill="#a64b2a" font-family="sans-serif">100% review saturation wall</text>
        <rect x="${pad+50}" y="${(H-pad-uH).toFixed(1)}" width="${barW}" height="${Math.max(4, uH).toFixed(1)}" rx="4" fill="${uFill}"/>
        <text x="${pad+50+barW/2}" y="${(H-pad-uH-6).toFixed(1)}" text-anchor="middle" font-size="11" fill="#261e1a" font-family="monospace">${Math.round(util*100)}%</text>
        <text x="${pad+50+barW/2}" y="${H-12}" text-anchor="middle" font-size="11" fill="#261e1a" font-family="sans-serif">Review Queue Load</text>
        <rect x="${pad+260}" y="${(H-pad-eH).toFixed(1)}" width="${barW}" height="${Math.max(4, eH).toFixed(1)}" rx="4" fill="#6b5b4b"/>
        <text x="${pad+260+barW/2}" y="${(H-pad-eH-6).toFixed(1)}" text-anchor="middle" font-size="11" fill="#261e1a" font-family="monospace">${Math.round(escapeRate*100)}%</text>
        <text x="${pad+260+barW/2}" y="${H-12}" text-anchor="middle" font-size="11" fill="#261e1a" font-family="sans-serif">Est. Escaped Defect Risk</text>
      `;
      stage.innerHTML = svgEl(W, H, inner);
      const status = util >= 1.0
        ? 'CONGESTED — PR queue explodes & reviewers rubber-stamp (Faros + Semgrep trap).'
        : (util >= 0.82 ? 'STRAINED — raise deterministic test-cage coverage or cut scanner FP.' : 'STABLE — deterministic cages keep human judgment on high-risk diffs.');
      out.innerHTML = `At <strong>M = ${M.toFixed(1)}×</strong>, <strong>fp = ${Math.round(fp*100)}%</strong>, <strong>c = ${Math.round(cov*100)}%</strong>: queue load = <strong>${Math.round(util*100)}%</strong>, escaped-defect risk ≈ <strong>${Math.round(escapeRate*100)}%</strong>. <strong>${status}</strong>`;
    }
    ctrls.addEventListener('input', render);
    render();
  }

  // Lab 8: Multi-Turn Agent Loop Cost: Prompt-Cache Prefix Stability & Tiered Routing
  function initCacheEconomics(el) {
    const ctrls = el.querySelector('.lab-controls');
    const stage = el.querySelector('.lab-stage');
    const out = el.querySelector('.lab-readout');
    ctrls.innerHTML =
      slider('T', 'Agent turns T', 10, 140, 5, 80) +
      slider('h', 'Prompt-cache hit h', 0.0, 0.95, 0.05, 0.90) +
      slider('r', 'Fast-model routing r', 0.0, 0.85, 0.05, 0.65);

    function render() {
      const T = +ctrls.querySelector('[data-input="T"]').value;
      const h = +ctrls.querySelector('[data-input="h"]').value;
      const r = +ctrls.querySelector('[data-input="r"]').value;
      ctrls.querySelector('[data-val-for="T"]').textContent = T;
      ctrls.querySelector('[data-val-for="h"]').textContent = Math.round(h * 100) + '%';
      ctrls.querySelector('[data-val-for="r"]').textContent = Math.round(r * 100) + '%';

      const basePrefix = 12000, growth = 1100, outTok = 350;
      let costUncached = 0, costCached = 0, costRouted = 0;
      for (let t = 0; t < T; t++) {
        const ctx = basePrefix + t * growth;
        costUncached += (ctx * 5.0 + outTok * 25.0) / 1e6;
        const cHit = t > 0 ? h : 0;
        const cCost = ((ctx * cHit * 0.50) + (ctx * (1 - cHit) * 6.25) + outTok * 25.0) / 1e6;
        costCached += cCost;
        const fastCost = ((ctx * cHit * 0.01) + (ctx * (1 - cHit) * 0.125) + outTok * 0.35) / 1e6;
        costRouted += (1 - r) * cCost + r * fastCost;
      }

      const W = 540, H = 190, pad = 34;
      const maxC = Math.max(1.0, costUncached);
      const bars = [
        { label: 'Uncached Frontier', val: costUncached, fill: '#a64b2a' },
        { label: 'Cached Frontier', val: costCached, fill: '#b87a24' },
        { label: 'Cached + Routed', val: costRouted, fill: '#1f5f5b' },
      ];
      const bw = 115, gap = 36;
      let inner = `<line x1="${pad}" y1="${H-pad}" x2="${W-pad}" y2="${H-pad}" stroke="#998b7d"/>`;
      bars.forEach((b, i) => {
        const x = pad + 26 + i * (bw + gap);
        const bh = (b.val / maxC) * (H - 2 * pad - 12);
        const y = H - pad - bh;
        inner += `<rect x="${x}" y="${y.toFixed(1)}" width="${bw}" height="${Math.max(4, bh).toFixed(1)}" rx="4" fill="${b.fill}"/>
          <text x="${x + bw/2}" y="${(y - 6).toFixed(1)}" text-anchor="middle" font-size="11" fill="#261e1a" font-family="monospace">$${b.val.toFixed(2)}</text>
          <text x="${x + bw/2}" y="${H-12}" text-anchor="middle" font-size="11" fill="#261e1a" font-family="sans-serif">${b.label}</text>`;
      });
      stage.innerHTML = svgEl(W, H, inner);
      const pct = Math.round((1 - costRouted / Math.max(0.001, costUncached)) * 100);
      out.innerHTML = `At <strong>T = ${T} turns</strong>: uncached frontier = <strong>$${costUncached.toFixed(2)}</strong> vs. cached = <strong>$${costCached.toFixed(2)}</strong> vs. cached + routed = <strong>$${costRouted.toFixed(2)}</strong> (<strong>${pct}% savings</strong>).`;
=======
  // Lab 8: Multimodal Interaction Ceiling & Modality Starvation
  function initMultimodalPid(el) {
    const ctrls = el.querySelector('.lab-controls');
    const stage = el.querySelector('.lab-stage');
    const out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('S', 'Joint-only share S', 0.0, 1.0, 0.05, 0.60)
      + slider('R', 'Fast/slow speed ratio R', 1.0, 8.0, 0.5, 4.0)
      + slider('m', 'Adaptive mask rate m', 0.0, 0.6, 0.05, 0.35);
    function render() {
      const S = +ctrls.querySelector('[data-input="S"]').value;
      const R = +ctrls.querySelector('[data-input="R"]').value;
      const m = +ctrls.querySelector('[data-input="m"]').value;
      ctrls.querySelector('[data-val-for="S"]').textContent = S.toFixed(2);
      ctrls.querySelector('[data-val-for="R"]').textContent = R.toFixed(1) + 'x';
      ctrls.querySelector('[data-val-for="m"]').textContent = (m * 100).toFixed(0) + '%';

      const lateAcc = 1.0 - 0.5 * S;
      const earlyNaive = Math.max(0.5, 1.0 - 0.06 * Math.max(0, R - 1.5) * (1 - 0.4 * S));
      const earlyRebal = Math.min(0.99, earlyNaive + m * 0.45 * Math.max(0, 1 - earlyNaive) * 3.0);
      const slowDropoutAcc = Math.min(0.96, 0.50 + 0.45 * Math.min(1, (1 / R) + m * 1.4));

      const W = 540, H = 200;
      const items = [
        { label: 'Late Additive', val: lateAcc, fill: '#a64b2a' },
        { label: 'Early (Unbalanced)', val: earlyNaive, fill: '#8c6d46' },
        { label: 'Early + Masking', val: earlyRebal, fill: '#1f5f5b' },
        { label: 'Slow-Stream Alone', val: slowDropoutAcc, fill: '#3a6ea5' },
      ];
      let bars = `<line x1="36" y1="158" x2="${W-24}" y2="158" stroke="#998b7d"/>`;
      items.forEach((it, idx) => {
        const x = 52 + idx * 118;
        const bw = 82;
        const h = Math.max(4, it.val * 124);
        const y = 158 - h;
        bars += `<rect x="${x}" y="${y.toFixed(1)}" width="${bw}" height="${h.toFixed(1)}" rx="4" fill="${it.fill}"/>
          <text x="${x + bw/2}" y="${(y - 6).toFixed(1)}" text-anchor="middle" font-size="11" fill="#261e1a" font-family="monospace">${(it.val*100).toFixed(1)}%</text>
          <text x="${x + bw/2}" y="176" text-anchor="middle" font-size="10.5" fill="#261e1a" font-family="sans-serif">${it.label}</text>`;
      });
      stage.innerHTML = svgEl(W, H, bars);
      out.innerHTML = `At <strong>S = ${S.toFixed(2)}</strong>, late additive fusion hits a hard ceiling of <code>${(lateAcc*100).toFixed(1)}%</code>. With fast/slow ratio <strong>${R.toFixed(1)}x</strong> and masking <strong>${(m*100).toFixed(0)}%</strong>, early rebalanced fusion reaches <code>${(earlyRebal*100).toFixed(1)}%</code> and slow-stream dropout accuracy holds at <code>${(slowDropoutAcc*100).toFixed(1)}%</code>.`;
>>>>>>> 3098c9c (Integrate MIT MMAI Spring 2026 (mit-mmai-concepts-research): 14-repo graph (415 packets), Theme 9, 3 trend briefs, 3 signals, Lab 8)
    }
    ctrls.addEventListener('input', render);
    render();
  }

<<<<<<< HEAD
  function barChartSvg(bars, unitSuffix) {
    const W = 540, H = 190, pad = 34;
    const maxV = Math.max(0.01, ...bars.map(b => b.val));
    const bw = Math.min(125, Math.floor((W - 2 * pad - 20) / bars.length) - 18);
    const gap = Math.floor((W - 2 * pad - bw * bars.length) / (bars.length + 1));
    let inner = `<line x1="${pad}" y1="${H-pad}" x2="${W-pad}" y2="${H-pad}" stroke="#998b7d"/>`;
    bars.forEach((b, i) => {
      const x = pad + gap + i * (bw + gap);
      const bh = (b.val / maxV) * (H - 2 * pad - 16);
      const y = H - pad - bh;
      inner += `<rect x="${x}" y="${y.toFixed(1)}" width="${bw}" height="${Math.max(4, bh).toFixed(1)}" rx="4" fill="${b.fill}"/>
        <text x="${x + bw/2}" y="${(y - 6).toFixed(1)}" text-anchor="middle" font-size="11" fill="#261e1a" font-family="monospace">${b.text || (b.val.toFixed(1) + (unitSuffix || ''))}</text>
        <text x="${x + bw/2}" y="${H-12}" text-anchor="middle" font-size="10.5" fill="#261e1a" font-family="sans-serif">${b.label}</text>`;
    });
    return svgEl(W, H, inner);
  }

  // Lab 9: Quantization Bit-Width vs HBM Speedup & Outlier Error
  function initQuant(el) {
    const ctrls = el.querySelector('.lab-controls'), stage = el.querySelector('.lab-stage'), out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('b', 'Bits b', 4, 16, 4, 8) + slider('o', 'Outlier ratio %', 0, 5, 0.5, 1.5);
    function render() {
      const b = +ctrls.querySelector('[data-input="b"]').value;
      const o = +ctrls.querySelector('[data-input="o"]').value;
      ctrls.querySelector('[data-val-for="b"]').textContent = b + '-bit';
      ctrls.querySelector('[data-val-for="o"]').textContent = o.toFixed(1) + '%';
      const speedup = 16 / b;
      const naivePpl = 1 + (16 / b - 1) * (0.25 + 0.55 * o);
      const blockPpl = 1 + (16 / b - 1) * (0.04 + 0.05 * o);
      stage.innerHTML = barChartSvg([
        { label: 'HBM Speedup', val: speedup, fill: '#1f5f5b', text: speedup.toFixed(1) + '×' },
        { label: 'Naive PPL Penalty', val: naivePpl, fill: '#a64b2a', text: naivePpl.toFixed(2) + '×' },
        { label: 'Blockwise Scaled', val: blockPpl, fill: '#b87a24', text: blockPpl.toFixed(2) + '×' },
      ]);
      out.innerHTML = `At <strong>${b}-bit</strong> & <strong>${o.toFixed(1)}% outliers</strong>: HBM speedup = <strong>${speedup.toFixed(1)}×</strong>; naive quantization degrades perplexity <strong>${naivePpl.toFixed(2)}×</strong> vs. <strong>${blockPpl.toFixed(2)}×</strong> with blockwise scaling.`;
    }
    ctrls.addEventListener('input', render); render();
  }

  // Lab 10: World-Model Rollout Horizon vs Physics Anchoring
  function initWmRollout(el) {
    const ctrls = el.querySelector('.lab-controls'), stage = el.querySelector('.lab-stage'), out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('H', 'Rollout steps H', 10, 120, 10, 60) + slider('f', 'Physics anchor every k steps', 5, 60, 5, 15);
    function render() {
      const H = +ctrls.querySelector('[data-input="H"]').value;
      const f = +ctrls.querySelector('[data-input="f"]').value;
      ctrls.querySelector('[data-val-for="H"]').textContent = H;
      ctrls.querySelector('[data-val-for="f"]').textContent = f;
      const freeErr = 0.008 * H * H;
      const anchoredErr = 0.008 * Math.min(H, f) * Math.min(H, f) * (1 + 0.05 * (H / f));
      stage.innerHTML = barChartSvg([
        { label: 'Unanchored Drift', val: freeErr, fill: '#a64b2a', text: freeErr.toFixed(1) + 'm' },
        { label: 'Physics-Anchored', val: anchoredErr, fill: '#1f5f5b', text: anchoredErr.toFixed(1) + 'm' },
      ]);
      out.innerHTML = `Over <strong>H = ${H} steps</strong>: unanchored rollout drifts <strong>${freeErr.toFixed(1)}m</strong> vs. <strong>${anchoredErr.toFixed(1)}m</strong> when grounded every ${f} steps.`;
    }
    ctrls.addEventListener('input', render); render();
  }

  // Lab 11: World-Model Sim Cost vs Physical Fleet Economics
  function initWmEcon(el) {
    const ctrls = el.querySelector('.lab-controls'), stage = el.querySelector('.lab-stage'), out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('g', 'Sim-to-real gap %', 5, 60, 5, 20) + slider('c', 'GPU sim $/1k mi', 5, 80, 5, 20);
    function render() {
      const g = +ctrls.querySelector('[data-input="g"]').value / 100;
      const c = +ctrls.querySelector('[data-input="c"]').value;
      ctrls.querySelector('[data-val-for="g"]').textContent = Math.round(g * 100) + '%';
      ctrls.querySelector('[data-val-for="c"]').textContent = '$' + c;
      const fleetCost = 450;
      const hybridCost = c / Math.max(0.15, 1 - g) + 120 * (0.25 + g);
      stage.innerHTML = barChartSvg([
        { label: 'Physical Fleet Only', val: fleetCost, fill: '#a64b2a', text: '$' + fleetCost },
        { label: 'Hybrid Sim + Real', val: hybridCost, fill: '#1f5f5b', text: '$' + Math.round(hybridCost) },
      ]);
      out.innerHTML = `At <strong>${Math.round(g*100)}% transfer gap</strong> & <strong>$${c}/1k sim mi</strong>: hybrid validation costs <strong>$${Math.round(hybridCost)}</strong> vs. <strong>$${fleetCost}</strong> physical-only.`;
    }
    ctrls.addEventListener('input', render); render();
  }

  // Lab 12: Multi-Step Agent Horizon Reliability & Safety-Gate Recall
  function initAgentTrust(el) {
    const ctrls = el.querySelector('.lab-controls'), stage = el.querySelector('.lab-stage'), out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('K', 'Steps K', 2, 30, 2, 12) + slider('p', 'Step accuracy p', 0.80, 0.99, 0.01, 0.94) + slider('r', 'Safety-gate recall r', 0.50, 0.99, 0.01, 0.92);
    function render() {
      const K = +ctrls.querySelector('[data-input="K"]').value;
      const p = +ctrls.querySelector('[data-input="p"]').value;
      const r = +ctrls.querySelector('[data-input="r"]').value;
      ctrls.querySelector('[data-val-for="K"]').textContent = K;
      ctrls.querySelector('[data-val-for="p"]').textContent = Math.round(p * 100) + '%';
      ctrls.querySelector('[data-val-for="r"]').textContent = Math.round(r * 100) + '%';
      const e2e = Math.pow(p, K) * 100;
      const unguardedFail = (1 - Math.pow(p, K)) * 100;
      const gatedEscape = unguardedFail * (1 - r);
      stage.innerHTML = barChartSvg([
        { label: 'End-to-End Pass', val: e2e, fill: '#1f5f5b', text: e2e.toFixed(1) + '%' },
        { label: 'Unguarded Fail', val: unguardedFail, fill: '#a64b2a', text: unguardedFail.toFixed(1) + '%' },
        { label: 'Escaped Safety Gate', val: gatedEscape, fill: '#b87a24', text: gatedEscape.toFixed(1) + '%' },
      ]);
      out.innerHTML = `Over <strong>${K} steps</strong> at p=${Math.round(p*100)}%: end-to-end pass = <strong>${e2e.toFixed(1)}%</strong>; deterministic safety gate (r=${Math.round(r*100)}%) cuts escaped failure from <strong>${unguardedFail.toFixed(1)}%</strong> to <strong>${gatedEscape.toFixed(1)}%</strong>.`;
    }
    ctrls.addEventListener('input', render); render();
  }

  // Lab 13: Colocated vs Disaggregated Prefill/Decode Goodput
  function initDisaggServing(el) {
    const ctrls = el.querySelector('.lab-controls'), stage = el.querySelector('.lab-stage'), out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('L', 'Prompt length (K tok)', 1, 64, 1, 16) + slider('B', 'Link BW (GB/s)', 10, 400, 10, 200);
    function render() {
      const L = +ctrls.querySelector('[data-input="L"]').value;
      const B = +ctrls.querySelector('[data-input="B"]').value;
      ctrls.querySelector('[data-val-for="L"]').textContent = L + 'K';
      ctrls.querySelector('[data-val-for="B"]').textContent = B + ' GB/s';
      const coloP99 = 35 + 18 * L;
      const kvTransferMs = (L * 0.52) / (B / 1000);
      const disaggP99 = 32 + kvTransferMs * 0.12;
      stage.innerHTML = barChartSvg([
        { label: 'Colocated P99 TPOT', val: coloP99, fill: '#a64b2a', text: Math.round(coloP99) + 'ms' },
        { label: 'Disaggregated P99', val: disaggP99, fill: '#1f5f5b', text: Math.round(disaggP99) + 'ms' },
      ]);
      const win = disaggP99 < coloP99 ? 'Disaggregation wins — prefill stalls removed.' : 'Stay colocated — slow link makes KV transfer dominate.';
      out.innerHTML = `At <strong>L = ${L}K</strong> & <strong>${B} GB/s</strong>: Colocated P99 = <strong>${Math.round(coloP99)}ms</strong> vs. Disaggregated = <strong>${Math.round(disaggP99)}ms</strong>. <strong>${win}</strong>`;
    }
    ctrls.addEventListener('input', render); render();
  }

  // Lab 14: AI Science Generation vs DFT & Wet-Lab Synthesis Funnel
  function initWetlabFunnel(el) {
    const ctrls = el.querySelector('.lab-controls'), stage = el.querySelector('.lab-stage'), out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('d', 'DFT pass %', 2, 40, 2, 12) + slider('s', 'Synthesizable %', 2, 50, 2, 10);
    function render() {
      const d = +ctrls.querySelector('[data-input="d"]').value / 100;
      const s = +ctrls.querySelector('[data-input="s"]').value / 100;
      ctrls.querySelector('[data-val-for="d"]').textContent = Math.round(d * 100) + '%';
      ctrls.querySelector('[data-val-for="s"]').textContent = Math.round(s * 100) + '%';
      const N = 10000;
      const dftPass = Math.round(N * d);
      const labHits = Math.max(1, Math.round(dftPass * s * 0.15));
      stage.innerHTML = barChartSvg([
        { label: 'AI Proposals (log)', val: Math.log10(N), fill: '#6b5b4b', text: N.toLocaleString() },
        { label: 'DFT Stable', val: Math.log10(Math.max(1, dftPass)), fill: '#b87a24', text: dftPass.toLocaleString() },
        { label: 'Verified Lab Hits', val: Math.log10(Math.max(1, labHits)), fill: '#1f5f5b', text: labHits.toLocaleString() },
      ]);
      out.innerHTML = `Out of <strong>10,000 AI candidates</strong>: <strong>${dftPass.toLocaleString()}</strong> pass DFT stability and only <strong>${labHits.toLocaleString()}</strong> survive real wet-lab synthesis & assay.`;
    }
    ctrls.addEventListener('input', render); render();
  }

  // Lab 15: Recursive Model Collapse vs Settlement / Verifier-Filtered Flywheel
  function initSyntheticCollapse(el) {
    const ctrls = el.querySelector('.lab-controls'), stage = el.querySelector('.lab-stage'), out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('G', 'Self-train rounds G', 1, 10, 1, 6) + slider('v', 'Verifier / Settlement gate v', 0.0, 1.0, 0.05, 0.85);
    function render() {
      const G = +ctrls.querySelector('[data-input="G"]').value;
      const v = +ctrls.querySelector('[data-input="v"]').value;
      ctrls.querySelector('[data-val-for="G"]').textContent = G;
      ctrls.querySelector('[data-val-for="v"]').textContent = Math.round(v * 100) + '%';
      const rawTail = Math.max(8, 100 * Math.pow(0.74, G));
      const gatedTail = Math.min(100, 100 * Math.pow(1 - 0.26 * (1 - v), G) + 6 * v * Math.min(G, 4) * 0.25);
      stage.innerHTML = barChartSvg([
        { label: 'Unfiltered Collapse', val: rawTail, fill: '#a64b2a', text: rawTail.toFixed(1) + '%' },
        { label: 'Settlement-Gated', val: gatedTail, fill: '#1f5f5b', text: gatedTail.toFixed(1) + '%' },
      ]);
      out.innerHTML = `After <strong>${G} rounds</strong>: unfiltered recursive training drops tail fidelity to <strong>${rawTail.toFixed(1)}%</strong> vs. <strong>${gatedTail.toFixed(1)}%</strong> with a ${Math.round(v*100)}% external verifier / Settlement gate.`;
    }
    ctrls.addEventListener('input', render); render();
  }

  // Lab 16: Goodhart Reward Overoptimization & Observational Probe vs Causal Patch
  function initGoodhartPatch(el) {
    const ctrls = el.querySelector('.lab-controls'), stage = el.querySelector('.lab-stage'), out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('d', 'KL drift d', 0.5, 12.0, 0.5, 3.0) + slider('sig', 'Bystander noise σ', 0.1, 1.0, 0.05, 0.2);
    function render() {
      const d = +ctrls.querySelector('[data-input="d"]').value;
      const sig = +ctrls.querySelector('[data-input="sig"]').value;
      ctrls.querySelector('[data-val-for="d"]').textContent = d.toFixed(1);
      ctrls.querySelector('[data-val-for="sig"]').textContent = sig.toFixed(2);
      const rTrue = d * (1.2 - 0.55 * Math.log(d + 1.0));
      const rProxy = d;
      const probeR2 = 1.0 / (1.0 + sig * sig);
      stage.innerHTML = barChartSvg([
        { label: 'Proxy Reward', val: Math.max(0.1, rProxy), fill: '#b87a24', text: '+' + rProxy.toFixed(2) },
        { label: 'True Quality', val: Math.max(0.05, Math.abs(rTrue)), fill: rTrue >= 0 ? '#1f5f5b' : '#a64b2a', text: (rTrue >= 0 ? '+' : '') + rTrue.toFixed(2) },
        { label: 'Bystander Probe R²', val: probeR2 * 10, fill: '#6b5b4b', text: Math.round(probeR2 * 100) + '%' },
        { label: 'Causal Patch Effect', val: 0.1, fill: '#1f5f5b', text: '0% (bystander)' },
      ]);
      const state = rTrue < 0 ? 'COLLAPSED under Goodhart drift' : (d <= 4.0 ? 'anchored near peak' : 'past peak, decaying');
      out.innerHTML = `At KL drift <strong>d = ${d.toFixed(1)}</strong>, true human quality is <strong>${rTrue >= 0 ? '+' : ''}${rTrue.toFixed(2)}</strong> (${state}). Meanwhile, a linear probe reads the bystander with <strong>R² = ${(probeR2*100).toFixed(0)}%</strong> yet causal activation patching confirms <strong>0% direct effect</strong>.`;
    }
    ctrls.addEventListener('input', render); render();
  }

  // Lab 17: Straight OT Flow Sampling Steps & Compliant Impedance Contact Force
  function initFlowImpedance(el) {
    const ctrls = el.querySelector('.lab-controls'), stage = el.querySelector('.lab-stage'), out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('S', 'Euler steps S', 4, 50, 2, 8) + slider('Kp', 'Stiffness Kp (N/m)', 500, 50000, 500, 500);
    function render() {
      const S = +ctrls.querySelector('[data-input="S"]').value;
      const Kp = +ctrls.querySelector('[data-input="Kp"]').value;
      ctrls.querySelector('[data-val-for="S"]').textContent = S;
      ctrls.querySelector('[data-val-for="Kp"]').textContent = Kp.toLocaleString();
      // Curved path x(t)=sin(pi/2 t) Euler endpoint error vs straight OT path error (~0)
      let x = 0; const dt = 1.0 / S;
      for (let k = 0; k < S; k++) { x += dt * (Math.PI / 2) * Math.cos((Math.PI / 2) * k * dt); }
      const curvedErr = Math.abs(x - 1.0);
      const otErr = 0.002;
      const contactF = Kp * 0.002; // 2 mm alignment error
      stage.innerHTML = barChartSvg([
        { label: 'Curved Euler Drift', val: curvedErr * 100, fill: '#a64b2a', text: (curvedErr * 100).toFixed(1) + '%' },
        { label: 'Straight OT Drift', val: otErr * 100, fill: '#1f5f5b', text: (otErr * 100).toFixed(1) + '%' },
        { label: 'Contact Force (2mm)', val: Math.min(100, contactF), fill: contactF > 15 ? '#a64b2a' : '#1f5f5b', text: contactF.toFixed(1) + ' N' },
      ]);
      const forceNote = contactF > 15 ? 'HIGH JAMMING RISK — lower stiffness Kp!' : 'safe compliant contact force.';
      out.innerHTML = `At <strong>S = ${S} steps</strong>, curved diffusion incurs <strong>${(curvedErr*100).toFixed(1)}%</strong> Euler drift vs. <strong>0.2%</strong> on straight OT paths. Under 2 mm camera jitter, Kp = ${Kp.toLocaleString()} N/m generates <strong>${contactF.toFixed(1)} N</strong> (${forceNote})`;
    }
    ctrls.addEventListener('input', render); render();
  }

  // Lab 18: Causal Collider Bias & Small-Group Hierarchical Partial Pooling
  function initColliderPooling(el) {
    const ctrls = el.querySelector('.lab-controls'), stage = el.querySelector('.lab-stage'), out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('tau', 'Collider filter τ', 0.0, 2.0, 0.1, 1.5) + slider('n', 'Group sample size n', 3, 50, 1, 5);
    function render() {
      const tau = +ctrls.querySelector('[data-input="tau"]').value;
      const n = +ctrls.querySelector('[data-input="n"]').value;
      ctrls.querySelector('[data-val-for="tau"]').textContent = tau.toFixed(1);
      ctrls.querySelector('[data-val-for="n"]').textContent = n;
      // Approximate induced negative correlation when selecting T + L > tau for independent std normals
      const fakeR = tau <= 0.05 ? 0.0 : Math.min(0.62, 0.28 * tau + 0.06 * tau * tau);
      // Small-group MSE (p=0.5, between-group var=0.0064): raw = 0.25/n, shrunk = (0.25/n)*(0.0064/(0.0064+0.25/n))
      const varRaw = 0.25 / n;
      const varPool = varRaw * (0.0064 / (0.0064 + varRaw));
      stage.innerHTML = barChartSvg([
        { label: 'Fake Collider |r|', val: fakeR * 100, fill: fakeR > 0.1 ? '#a64b2a' : '#1f5f5b', text: (fakeR > 0 ? '-' : '') + fakeR.toFixed(2) },
        { label: 'Raw Group Error', val: varRaw * 1000, fill: '#b87a24', text: 'MSE ' + varRaw.toFixed(4) },
        { label: 'Partial Pooling', val: varPool * 1000, fill: '#1f5f5b', text: 'MSE ' + varPool.toFixed(4) },
      ]);
      out.innerHTML = `Conditioning on shared effect (T+L &gt; ${tau.toFixed(1)}) invents a fake correlation of <strong>r ≈ -${fakeR.toFixed(2)}</strong> between independent causes. For group size <strong>n = ${n}</strong>, hierarchical partial pooling cuts MSE by <strong>${(varRaw / varPool).toFixed(1)}x</strong>.`;
    }
    ctrls.addEventListener('input', render); render();
  }

  // Lab 19: Amdahl's Serial Ceiling & Idempotent Retries Under Network Reply Loss
  function initRooflineRaft(el) {
    const ctrls = el.querySelector('.lab-controls'), stage = el.querySelector('.lab-stage'), out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('s', 'Serial fraction s (%)', 1, 25, 1, 10) + slider('p', 'Reply drop rate p (%)', 0, 50, 5, 40);
    function render() {
      const s = +ctrls.querySelector('[data-input="s"]').value / 100;
      const p = +ctrls.querySelector('[data-input="p"]').value / 100;
      ctrls.querySelector('[data-val-for="s"]').textContent = Math.round(s * 100) + '%';
      ctrls.querySelector('[data-val-for="p"]').textContent = Math.round(p * 100) + '%';
      const speedup1k = 1.0 / (s + (1.0 - s) / 1000.0);
      const maxCap = 1.0 / s;
      const naiveCharges = Math.round(50 * (1 + p));
      const idemCharges = 50;
      stage.innerHTML = barChartSvg([
        { label: '1,000-Core Speedup', val: speedup1k, fill: '#b87a24', text: speedup1k.toFixed(1) + 'x (cap ' + maxCap.toFixed(0) + 'x)' },
        { label: 'Naive Retry Charges', val: naiveCharges, fill: '#a64b2a', text: naiveCharges + ' / 50 orders' },
        { label: 'Idempotency-Key', val: idemCharges, fill: '#1f5f5b', text: idemCharges + ' / 50 (exact)' },
      ]);
      out.innerHTML = `With <strong>${Math.round(s*100)}% serial code</strong>, 1,000 cores peak at <strong>${speedup1k.toFixed(1)}x</strong> (hard ceiling ${maxCap.toFixed(0)}x). At <strong>${Math.round(p*100)}% reply loss</strong>, naive retries execute <strong>${naiveCharges - 50} duplicate charges</strong> while idempotency keys execute exactly 50.`;
    }
    ctrls.addEventListener('input', render); render();
  }

  // Lab 20: Multimodal PID Synergy, Early Fusion & Adaptive Masking
  function initMultimodalPid(el) {
    const ctrls = el.querySelector('.lab-controls');
    const stage = el.querySelector('.lab-stage');
    const out = el.querySelector('.lab-readout');
    ctrls.innerHTML = slider('S', 'Joint-only share S', 0.0, 1.0, 0.05, 0.60)
      + slider('R', 'Fast/slow speed ratio R', 1.0, 8.0, 0.5, 4.0)
      + slider('m', 'Adaptive mask rate m', 0.0, 0.6, 0.05, 0.35);
    function render() {
      const S = +ctrls.querySelector('[data-input="S"]').value;
      const R = +ctrls.querySelector('[data-input="R"]').value;
      const m = +ctrls.querySelector('[data-input="m"]').value;
      ctrls.querySelector('[data-val-for="S"]').textContent = S.toFixed(2);
      ctrls.querySelector('[data-val-for="R"]').textContent = R.toFixed(1) + 'x';
      ctrls.querySelector('[data-val-for="m"]').textContent = (m * 100).toFixed(0) + '%';

      const lateAcc = 1.0 - 0.5 * S;
      const earlyNaive = Math.max(0.5, 1.0 - 0.06 * Math.max(0, R - 1.5) * (1 - 0.4 * S));
      const earlyRebal = Math.min(0.99, earlyNaive + m * 0.45 * Math.max(0, 1 - earlyNaive) * 3.0);
      const slowDropoutAcc = Math.min(0.96, 0.50 + 0.45 * Math.min(1, (1 / R) + m * 1.4));

      const W = 540, H = 200;
      const items = [
        { label: 'Late Additive', val: lateAcc, fill: '#a64b2a' },
        { label: 'Early (Unbalanced)', val: earlyNaive, fill: '#8c6d46' },
        { label: 'Early + Masking', val: earlyRebal, fill: '#1f5f5b' },
        { label: 'Slow-Stream Alone', val: slowDropoutAcc, fill: '#3a6ea5' },
      ];
      let bars = `<line x1="36" y1="158" x2="${W-24}" y2="158" stroke="#998b7d"/>`;
      items.forEach((it, idx) => {
        const x = 52 + idx * 118;
        const bw = 82;
        const h = Math.max(4, it.val * 124);
        const y = 158 - h;
        bars += `<rect x="${x}" y="${y.toFixed(1)}" width="${bw}" height="${h.toFixed(1)}" rx="4" fill="${it.fill}"/>
          <text x="${x + bw/2}" y="${(y - 6).toFixed(1)}" text-anchor="middle" font-size="11" fill="#261e1a" font-family="monospace">${(it.val*100).toFixed(1)}%</text>
          <text x="${x + bw/2}" y="176" text-anchor="middle" font-size="10.5" fill="#261e1a" font-family="sans-serif">${it.label}</text>`;
      });
      stage.innerHTML = svgEl(W, H, bars);
      out.innerHTML = `At <strong>S = ${S.toFixed(2)}</strong>, late additive fusion hits a hard ceiling of <code>${(lateAcc*100).toFixed(1)}%</code>. With fast/slow ratio <strong>${R.toFixed(1)}x</strong> and masking <strong>${(m*100).toFixed(0)}%</strong>, early rebalanced fusion reaches <code>${(earlyRebal*100).toFixed(1)}%</code> and slow-stream dropout accuracy holds at <code>${(slowDropoutAcc*100).toFixed(1)}%</code>.`;
    }
    ctrls.addEventListener('input', render);
    render();
  }

  const INITS = {
    'lab-search-proxy': initSearchProxy,
    'lab-auction-shading': initAuction,
    'lab-mpc-shift': initMpc,
    'lab-attention-io': initAttentionIo,
    'lab-kuramoto-phase': initKuramoto,
    'lab-sindy-noise': initSindy,
    'lab-review-cage': initReviewCage,
    'lab-cache-economics': initCacheEconomics,
    'lab-quant-compression': initQuant,
    'lab-wm-rollout': initWmRollout,
    'lab-wm-economics': initWmEcon,
    'lab-agent-trust': initAgentTrust,
    'lab-disagg-serving': initDisaggServing,
    'lab-wetlab-funnel': initWetlabFunnel,
    'lab-synthetic-collapse': initSyntheticCollapse,
    'lab-goodhart-patch': initGoodhartPatch,
    'lab-flow-impedance': initFlowImpedance,
    'lab-collider-pooling': initColliderPooling,
    'lab-roofline-raft': initRooflineRaft,
    'lab-multimodal-pid': initMultimodalPid,
  };

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-lab]').forEach(el => {
      const fn = INITS[el.dataset.lab];
      if (fn) fn(el);
    });
  });
})();
"""
