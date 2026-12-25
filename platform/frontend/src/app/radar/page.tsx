import fs from "node:fs";
import path from "node:path";
import RadarHub, { type FleetRepo, type RadarOpportunity, type UnifiedRecord } from "./RadarHub";

export const metadata = {
  title: "2027–2031 Opportunity Radar & Cross-Course Master Search · Frontier Signal Atlas",
  description:
    "Explore cross-domain 2027–2031 commercial bets anchored to hard physical limits and disproof tests, search across flagship courses, and launch any sibling course site.",
};

const OPPORTUNITIES: RadarOpportunity[] = [
  {
    id: "ai4sys-migration",
    course: "AI for Systems",
    horizon: "2027-2029",
    limit: "incentive_or_proxy_gap",
    title: "Verification & Fleet Migration Factories",
    thesis:
      "Turnkey static-analysis playbooks, Rust borrow-checker workflows, and isolated cheat-proof sandboxes that cut enterprise cloud bills while keeping review precision above 90%.",
    disproof:
      "Run the migration factory on 500 unseen legacy services and verify >90% first-pass human merge rate with zero wait time regression.",
    href: "https://mehtama1234.github.io/ai-for-systems-unified-concepts-research/whitepaper.html",
  },
  {
    id: "ai4sys-800vdc",
    course: "AI for Systems",
    horizon: "2028-2030",
    limit: "boundary_constraint",
    title: "Weather-Coupled 800 VDC Data-Center Control",
    thesis:
      "Site-specific thermal sizing, closed-loop cooling, and 800 VDC power-rack orchestration cutting cooling build costs 15% to 20% under utility wait queues.",
    disproof:
      "Simulate 15-year local heatwaves and verify outage risk stays below 0.001 SLA while cutting cooling capital spend >15%.",
    href: "https://mehtama1234.github.io/ai-for-systems-unified-concepts-research/",
  },
  {
    id: "oxford-sandbagging",
    course: "Oxford AICS",
    horizon: "2027-2029",
    limit: "feedback_or_delay",
    title: "Mandatory Pre-Deployment Sandbagging & Misalignment Audits",
    thesis:
      "Third-party red-team firms running weight-noise probes and emergent-misalignment suites as procurement gates for regulated industries.",
    disproof:
      "Inject a known sandbagging trigger into a candidate model and verify >90% catch rate within 72 hours.",
    href: "https://mehtama1234.github.io/oxford-aics-ai-cognition-society-concepts-research/atlas.html",
  },
  {
    id: "oxford-socratic",
    course: "Oxford AICS",
    horizon: "2027-2030",
    limit: "incentive_or_proxy_gap",
    title: "Socratic Learning & Socioaffective Safety Live Readings",
    thesis:
      "Classroom and enterprise tutors verified on closed-book retention alongside sycophancy meters that protect offline human wellbeing.",
    disproof:
      "Run a 4-week randomized trial proving closed-book transfer exam gains >5 points over no-AI control and zero belief-accuracy drop.",
    href: "https://mehtama1234.github.io/oxford-aics-ai-cognition-society-concepts-research/whitepaper.html",
  },
  {
    id: "rl-verifiers",
    course: "RL First Principles",
    horizon: "2027-2029",
    limit: "incentive_or_proxy_gap",
    title: "Domain-Specific Verifier Factories (RLVR + DAPO)",
    thesis:
      "Building repeatable test harnesses and asynchronous container rollout pools for coding, CAD, finance, and science workflows.",
    disproof:
      "Measure held-out pass@1 gain and 0% verifier shortcut rate on newly generated hidden fuzz tests.",
    href: "https://mehtama1234.github.io/rl-first-principles/atlas.html",
  },
  {
    id: "llm-sparse-reasoning",
    course: "LLM Architecture",
    horizon: "2027-2029",
    limit: "waiting_or_movement",
    title: "Hardware-Matched Sparse Reasoning Stacks",
    thesis:
      "Pairing MLA/GQA KV-cache compression, auxiliary-loss-free MoE, and distilled small reasoning models to slash serving dollar cost.",
    disproof:
      "Benchmark words-per-dollar on held-out reasoning suites against dense baselines at identical p99 wait time.",
    href: "https://mehtama1234.github.io/llm-architecture-and-reasoning-concepts-research/",
  },
  {
    id: "mit-w4a4-nvfp4",
    course: "MIT 6.5940 Efficient AI",
    horizon: "2027-2029",
    limit: "boundary_constraint",
    title: "Native W4A4 NVFP4 & Causal Video Distillation Runtimes",
    thesis:
      "Hardware-aligned 4-bit floating-point compression and streaming causal video cutting serving wattage and wait time 3x to 8x.",
    disproof:
      "Verify <1% accuracy drop on held-out calibration sets while hitting >2x measured GPU speedup.",
    href: "https://mehtama1234.github.io/mit-65940-efficient-ai-concepts-research/",
  },
  {
    id: "agentic-contractguard",
    course: "Multi-Step Automated Engineering",
    horizon: "2027-2029",
    limit: "feedback_or_delay",
    title: "Repeatable ContractGuard & Rollback Control Planes",
    thesis:
      "Least-privilege container sandboxes, filesystem snapshots, and sub-2-second fallback watchdogs required for enterprise agent sign-off.",
    disproof:
      "Trigger 100 injected tool faults and verify 100% clean state rollback with zero leaked credentials.",
    href: "https://mehtama1234.github.io/agentic-engineering-and-harness-verification-concepts-research/",
  },
  {
    id: "bio-wetlab",
    course: "AI for Biology",
    horizon: "2028-2031",
    limit: "sample_support",
    title: "Closed-Loop Wet-Lab Binder & Virtual Cell Triage",
    thesis:
      "Combining explicit-water co-folding, de novo binder design, and robotic assay loops to compress hit-to-lead discovery cycles.",
    disproof:
      "Validate top-50 designed binders in physical assays on unseen targets and measure hit rate versus random screening.",
    href: "https://mehtama1234.github.io/ai-for-biology-virtual-cells-and-drug-discovery-concepts-research/",
  },
  {
    id: "upenn-hybrid-sim",
    course: "UPenn World Models",
    horizon: "2028-2031",
    limit: "boundary_constraint",
    title: "Hybrid Neural-Physics Simulators for Autonomous Robotics & Driving",
    thesis:
      "Pairing exact rigid-body contact engines with V-JEPA 2 / Cosmos neural renders for zero-shot sim-to-real transfer.",
    disproof:
      "Measure real-robot grasp success and closed-course driving calibration against pure video-only world models.",
    href: "https://mehtama1234.github.io/upenn-cis6280-world-models-concepts-research/atlas.html",
  },
];

function readJson<T>(fileName: string, fallback: T): T {
  try {
    const filePath = path.join(process.cwd(), "src", "data", fileName);
    return JSON.parse(fs.readFileSync(filePath, "utf-8")) as T;
  } catch {
    return fallback;
  }
}

export default function RadarPage() {
  const unified = readJson<{
    counts?: { courses?: number; records?: number; arxiv_papers?: number; labs?: number; packets?: number };
    courses?: { slug: string; short: string; record_count?: number }[];
    records?: UnifiedRecord[];
  }>("unified-knowledge-index.json", {});

  const fleet = readJson<{ repos?: FleetRepo[] }>("fleet-launcher.json", {});

  return (
    <RadarHub
      opportunities={OPPORTUNITIES}
      records={unified.records ?? []}
      courses={unified.courses ?? []}
      fleetRepos={fleet.repos ?? []}
      counts={unified.counts ?? {}}
    />
  );
}
