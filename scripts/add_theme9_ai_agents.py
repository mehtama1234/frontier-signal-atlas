#!/usr/bin/env python3
"""Add Theme 9 (End-to-End AI Agents: RL Systems, Verticals, Safety & Trust) to frontier-signal-atlas.

Adds:
  - Theme 9 + 6 subthemes to data/taxonomy.json (and cross-links cmu-11768 into Themes 1 & 7)
  - 6 3-Lens Trend Briefs in analysis/trends/
  - 6 baseline signals in data/signal-ledger.json
  - 1 Limit-Collision Bet Memo in analysis/bets/harness-to-weights-async-rl-flywheel.json
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORG_ROOT = ROOT.parent
CMU_REPO = "cmu-11768-ai-agents-concepts-research"


def sha256_anchor(repo: str, rel_path: str) -> str:
    return hashlib.sha256((ORG_ROOT / repo / rel_path).read_bytes()).hexdigest()


NEW_TRENDS = [
    {
        "slug": "agentic-rl-systems-tito-async",
        "title": "Agentic RL Systems: TITO, Sequence Extension & Async GRPO",
        "maturity": "inflecting",
        "fundamental_limit": "waiting_or_movement",
        "source_repo": CMU_REPO,
        "source_path": "analysis/why-ladder/async_grpo_stragglers_and_prefix_trees.json",
        "three_lenses": {
            "academia_signal": "CMU 11-768 Lecture 12 and Assignment 3 (scottyrl) formalize the exact systems failure modes of multi-turn agent RL: string detokenization breaks token-level logprob parity (requiring Token-In Token-Out), chat templates that strip prior thinking blocks break sequence extension (causing 5.63x redundant prefix tokens over 12 turns), and prefix-tree packing (AReaL-DTA / ZoRRo) compresses multi-turn rollouts up to 9.43x.",
            "industrial_lab_signal": "Labs converged on decoupled producer-consumer RL services (SkyRL, Miles, Tinker API, SGLang/vLLM in-flight weight updates) so rollout workers never stall behind heavy-tailed straggler episodes, paired with bounded staleness and off-policy importance weighting.",
            "industry_signal": "Outside frontier labs, almost no production engineering teams run multi-turn agentic RL yet; sandbox flakes, straggler GPU idle time (~29% utilization under sync barriers), and subtle chat-template mismatches keep teams stuck on prompt and harness patches.",
            "gap_diagnosis": "Labs treat agent RL as a distributed systems problem (TITO + async overlap + prefix trees), while industry still treats it as a single-turn fine-tuning job—colliding GPU wait walls with silent off-policy drift whenever staleness or tokenization parity is ignored."
        },
        "why_ladder": {
            "what_changed": "Agentic RL stacks replaced synchronous string-logged training loops with Token-In Token-Out (TITO) trajectory transport, single-sequence prefix stitching, prefix-tree batching, and asynchronous producer-consumer GRPO with bounded staleness.",
            "why_it_helps": "Transporting exact token IDs prevents retokenization logprob drift, stitching avoids recomputing shared prefixes per turn, and overlapping rollouts with weight updates eliminates GPU barrier idle time caused by slow straggler episodes.",
            "why_that_matters": "It directly relieves the waiting_or_movement limit of distributed RL GPUs: our CMU 11-768 lab shows sync barriers drop utilization to 29.0% under stragglers vs. 92.4% with async overlap, while preserving sequence extension cuts 12-turn token processing by 5.63x.",
            "fundamental_limit": "waiting_or_movement",
            "simple_picture": "A busy kitchen sends finished dishes out as they cook instead of holding seven salads under a lamp for one slow steak, while handing the chef exact recipe cards instead of re-translating orders by ear.",
            "disproof_test": "If multi-turn agent episodes finished in uniform wall-clock time and string detokenization always round-tripped to identical token IDs, synchronous string-based RL would match async TITO throughput and stability."
        },
        "mml": {
            "layer_1": {
                "question_and_purpose": "Why do training computers sit mostly idle during agent practice, and why does saving plain text instead of exact pieces break updates?",
                "everyday_words": ["wait", "idle", "pieces", "stale", "steady"],
                "layer_1_plain_answer": "Some agent runs finish fast while one slow run drags on, leaving every other machine idle if they all wait together. Overlapping work removes the wait, as long as older runs are adjusted before they turn stale. Passing exact token pieces instead of plain text keeps every update steady.",
                "answer_changing_condition": "If rollouts grow too stale before training uses them—or if you skip the staleness adjustment—the updates push the model off course and collapse learning."
            },
            "layer_2": {
                "familiar_situation": "An assembly line with a small buffer between stations so one slow weld does not freeze the whole floor, paired with an expiration stamp that discards outdated parts.",
                "what_analogy_does_not_preserve": "Physical parts do not change their own probabilities when a machine adjusts, whereas in RL a stale rollout was sampled from an older policy and biases gradients unless importance-weighted or dropped.",
                "transfer": {
                    "prompt": "An ML team switches from synchronous to asynchronous GRPO on a 15-turn coding environment. GPU utilization jumps from 30% to 90%, but reward collapses after 80 steps with max staleness 16 and thinking-history stripping enabled. What two systems bugs must they fix?",
                    "rubric": {
                        "strong": "Tightens the staleness bound and enables off-policy importance weighting to stop policy-lag collapse, and enables TITO plus sequence-extension preservation (keeping thinking history) to eliminate prefix recomputation and tokenization mismatch.",
                        "partial": "Identifies stale rollouts or chat-template overhead, but misses either importance weighting or TITO parity.",
                        "misconception": "Assumes lowering the learning rate alone fixes unbounded staleness and retokenization drift."
                    }
                }
            },
            "layer_3": {
                "precise_terms": [
                    {
                        "term": "Token-In, Token-Out (TITO)",
                        "plain_anchor": "Passing exact token pieces instead of plain text between sampler and trainer",
                        "role": "Prevents many-to-one detokenization mismatches from corrupting off-policy importance ratios."
                    },
                    {
                        "term": "Async Producer-Consumer GRPO & Prefix Trees",
                        "plain_anchor": "Overlapping fast runs with updates while sharing common prompt stems",
                        "role": "Removes straggler GPU barriers (SkyRL/Tinker) and compresses shared multi-turn prefixes (AReaL-DTA/ZoRRo)."
                    }
                ],
                "course_anchors": [
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/async_grpo_stragglers_and_prefix_trees.json",
                        "why": "Pins CMU 11-768 Lecture 12 RL Systems and Assignment 3 async GRPO staleness ablations."
                    },
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/tito_and_sequence_extension.json",
                        "why": "Pins TITO tokenization parity and Qwen3.5 sequence-extension stitching."
                    }
                ],
                "evidence": {
                    "scope_limits": "Grounded in CMU 11-768 Lecture 12 slides, Assignment 3 (scottyrl) specs, and deterministic Lab 4 (29.0% sync vs. 92.4% async utilization; 5.63x stitching speedup); real cluster throughput also depends on weight-sync bandwidth."
                }
            }
        }
    },
    {
        "slug": "harness-vs-weights-migration",
        "title": "Harness-vs-Weights Migration & Automated Harness Optimization",
        "maturity": "inflecting",
        "fundamental_limit": "feedback_or_delay",
        "source_repo": CMU_REPO,
        "source_path": "analysis/why-ladder/harness_vs_weights_loop.json",
        "three_lenses": {
            "academia_signal": "CMU 11-768 Lectures 1, 3, 4, and 20 frame the harness-vs-weights lifecycle: solve failures in the outer harness first, test whether skills help or hurt (SkillsBench: +16.6pp avg gain, yet hurt on 13/87 tasks), and treat the harness itself as an optimizable codebase searched by proposer agents over fixed weights.",
            "industrial_lab_signal": "Frontier labs steadily absorb yesterday's harness workarounds—tool calling, long-horizon coding loops, context compaction, and error recovery—into newer model weights every 6–12 months, shrinking static scaffold moats.",
            "industry_signal": "Enterprises spend quarters hand-crafting complex multi-prompt scaffolds and fragile compaction rules that break or become dead weight on the next model drop, while neglecting pinned constraints and prefix-cache economics.",
            "gap_diagnosis": "Industry treats bespoke harness code as a permanent moat; Neubig's first-principles rule warns that harnesses are a fast feedback bridge (solving today's bottleneck in minutes) whose lasting value lies in evaluation data, domain constraints, and automated harness search—not frozen prompt hacks."
        },
        "why_ladder": {
            "what_changed": "Engineering teams shifted from hand-maintaining static prompt scaffolds to treating the harness as a thin, measurable outer loop—with stable KV prefixes, pinned-rule compaction, and automated proposer-agent harness optimization—designed to hand off recurring fixes into model training.",
            "why_it_helps": "Thin harnesses deliver immediate error recovery in minutes instead of weeks of GPU retraining, while logging structured failure traces that either guide automated harness edits or become training data for the next weight update.",
            "why_that_matters": "It resolves the feedback_or_delay limit between fast product iteration and slow model post-training without locking teams into brittle scaffolds that degrade when base models improve.",
            "fundamental_limit": "feedback_or_delay",
            "simple_picture": "Putting training wheels and a checklist on a delivery bike today so packages stop spilling, while logging every wobble so the next bike frame fixes the balance permanently.",
            "disproof_test": "If retraining model weights were as cheap and fast as editing harness code, or if hand-written prompt workarounds never became obsolete after base-model upgrades, the harness-first migration rule would not hold."
        },
        "mml": {
            "layer_1": {
                "question_and_purpose": "When an agent keeps failing, should you patch the outer loop today or wait to retrain the model weights?",
                "everyday_words": ["loop", "patch", "fast", "habit", "logs"],
                "layer_1_plain_answer": "Patch the outer loop first so you get fast feedback today without waiting weeks for a training run. Keep clean logs of which errors repeat every week. Once a model upgrade or training run turns that patch into a built-in habit, delete the old patch so it stops getting in the way.",
                "answer_changing_condition": "If you never re-test and prune old patches when a stronger model arrives, yesterday's guardrails can actually hold the new model back."
            },
            "layer_2": {
                "familiar_situation": "Adding a temporary ramp over a broken curb today so carts can roll, then removing the ramp once the city pours a smooth concrete curb.",
                "what_analogy_does_not_preserve": "A physical ramp is obviously redundant once the curb is fixed, whereas an outdated prompt rule or skill silently displaces a newer model's better default strategy unless measured on an eval suite.",
                "transfer": {
                    "prompt": "A startup built 40 custom prompt rules and a 4-stage retry scaffold for a 2025 model. After upgrading to a 2026 frontier model, task completion barely improves and latency doubles. Why, and what should they do?",
                    "rubric": {
                        "strong": "Diagnoses scaffold drag (old workarounds displacing better native model habits and adding turns/tokens), ablates the harness on their eval suite, strips redundant rules, and keeps only domain-specific constraints and verifiers.",
                        "partial": "Suggests simplifying prompts for speed without running controlled ablations to see which harness rules now hurt.",
                        "misconception": "Assumes every harness guardrail that helped an older model automatically helps a newer model."
                    }
                }
            },
            "layer_3": {
                "precise_terms": [
                    {
                        "term": "Harness-to-Weights Migration",
                        "plain_anchor": "Patching in the outer loop first, then absorbing stable fixes into model weights",
                        "role": "Explains why harness advantages are a time-bounded window unless backed by proprietary evals and data flywheels."
                    },
                    {
                        "term": "Automated Harness Optimization",
                        "plain_anchor": "Using a coding agent to edit the outer loop based on logged traces and scores",
                        "role": "CMU 11-768 Lecture 20 pattern optimizing harness code over fixed model weights."
                    }
                ],
                "course_anchors": [
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/harness_vs_weights_loop.json",
                        "why": "Pins CMU 11-768 Lecture 1 harness-vs-training thesis and Assignment 1 ReAct scaffold."
                    },
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/kv_cache_prefix_and_context_compaction.json",
                        "why": "Pins Lecture 3 KV-cache prefix stability and 6k-token pinned-rule compaction."
                    }
                ],
                "evidence": {
                    "scope_limits": "Grounded in CMU 11-768 Lectures 1, 3, 4, and 20 plus deterministic Labs 1 and 2; the exact half-life of a harness patch varies by domain specificity."
                }
            }
        }
    },
    {
        "slug": "gui-computer-use-and-deep-research-agents",
        "title": "Computer-Use (GUI) & Multi-Hop Deep-Research Vertical Agents",
        "maturity": "deploying",
        "fundamental_limit": "information",
        "source_repo": CMU_REPO,
        "source_path": "analysis/why-ladder/computer_use_gui_grounding.json",
        "three_lenses": {
            "academia_signal": "CMU 11-768 Lectures 7, 10, and 21 (JY Koh, Akari Asai) show that vertical agents fail mainly on missing or ambiguous environment state: GUIs need hybrid visual + accessibility/DOM grounding and reversible simulation for tree search, while deep research needs iterative multi-hop query refinement and citation-bound vector stores.",
            "industrial_lab_signal": "Labs shipped native Computer Use Agents (Claude Computer Use, Operator/CUA) and Deep Research pipelines trained on OSWorld, WebArena, and multi-hop search trajectories to operate legacy software and synthesize technical reports.",
            "industry_signal": "Enterprise deployments hit brittle pixel clicks on dynamic layouts, CAPTCHA/auth walls, high multi-hop web latency, and SEO-poisoned retrieval sources—making API/CLI tools far more reliable wherever they exist.",
            "gap_diagnosis": "Demo videos showcase zero-API pixel clicking and single-prompt research reports, but first-principles analysis shows both domains hit a hard information wall: without semantic UI handles, reversible sandboxes, and verified primary indexes, vertical agents click blind or echo web noise."
        },
        "why_ladder": {
            "what_changed": "Vertical agents moved from single-shot screenshot guessing or single-query RAG to hybrid pixel+DOM grounding, iterative multi-hop search with evidence verification, and sandboxed state-space search before committing side effects.",
            "why_it_helps": "Pairing visual frames with structured UI trees anchors clicks against layout shifts, while multi-hop search fetches cross-referenced facts that were unknown at turn 1.",
            "why_that_matters": "It directly attacks the information limit: an agent cannot reliably click an element or cite a fact that never entered its grounded observation stream.",
            "fundamental_limit": "information",
            "simple_picture": "Reading both a blurry photo and a labeled floorplan before flipping a breaker switch, and following footnotes across three filings instead of stopping at the first search hit.",
            "disproof_test": "If pure pixel-coordinate clicking never broke on dynamic popups and single-query RAG retrieved all cross-referenced facts for multi-hop questions, hybrid grounding and iterative search would add pure latency."
        },
        "mml": {
            "layer_1": {
                "question_and_purpose": "Why do screen-clicking and web-research agents look great in demos yet miss buttons or key footnotes in real work?",
                "everyday_words": ["screen", "clues", "shift", "blind", "check"],
                "layer_1_plain_answer": "Live screens shift when banners load, so clicking raw spots without structure makes the helper click blind. On hard research, the right search words only appear after reading the first clues. Pairing visual views with page structure and running multi-round checks closes those information gaps.",
                "answer_changing_condition": "Whenever a clean API or local database already exists, clicking pixels or scraping web pages is slower and more fragile than calling the tool directly."
            },
            "layer_2": {
                "familiar_situation": "Following a paper trail in a courthouse archive where each deed names the next volume you must pull, while checking the index card so you do not grab the wrong shelf.",
                "what_analogy_does_not_preserve": "Courthouse archives do not rearrange their shelves mid-reach or inject spam pages, whereas live web apps shift layouts dynamically and mix primary facts with SEO noise.",
                "transfer": {
                    "prompt": "An operations team deploys a pixel-only browser agent to reconcile vendor invoices across three portals and a single-query RAG bot to flag contract clauses. Both fail weekly. How should they redesign each?",
                    "rubric": {
                        "strong": "Replaces brittle pixel clicks with APIs or semantic DOM/accessibility selectors plus pre-commit confirmation on financial actions, and upgrades single-query RAG to multi-hop cross-reference retrieval with exact clause citations.",
                        "partial": "Suggests higher-res screenshots or larger top-k retrieval without addressing semantic grounding or multi-hop query expansion.",
                        "misconception": "Assumes a stronger vision-language model alone eliminates dynamic layout misclicks and multi-hop retrieval misses."
                    }
                }
            },
            "layer_3": {
                "precise_terms": [
                    {
                        "term": "Hybrid GUI Grounding (Visual + Accessibility/DOM)",
                        "plain_anchor": "Pairing the screen picture with hidden page structure",
                        "role": "Prevents coordinate drift on dynamic UIs while still handling unlabeled canvas/icon elements."
                    },
                    {
                        "term": "Multi-Hop Deep Research Loop",
                        "plain_anchor": "Following newly discovered clues across multiple search rounds with citations",
                        "role": "Expands evidence coverage beyond single-shot top-k vector retrieval."
                    }
                ],
                "course_anchors": [
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/computer_use_gui_grounding.json",
                        "why": "Pins CMU 11-768 Lecture 7 Computer Use Agents (JY Koh)."
                    },
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/deep_research_retrieval_synthesis.json",
                        "why": "Pins CMU 11-768 Lecture 10 Deep Research Agents (Akari Asai)."
                    },
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/tree_search_and_simulation_in_environments.json",
                        "why": "Pins Lecture 21 tree search and reversibility boundaries in interactive environments."
                    }
                ],
                "evidence": {
                    "scope_limits": "Grounded in CMU 11-768 Lectures 7, 10, and 21 slide archives; production reliability remains bounded by website anti-bot gates, auth flows, and corpus freshness."
                }
            }
        }
    },
    {
        "slug": "multi-step-agent-evals-macro-mcc",
        "title": "Multi-Step Agent Evals, Macro-MCC & Trajectory Distillation",
        "maturity": "bottlenecked",
        "fundamental_limit": "incentive_or_proxy_gap",
        "source_repo": CMU_REPO,
        "source_path": "analysis/why-ladder/terminal_exclusion_macro_mcc_eval.json",
        "three_lenses": {
            "academia_signal": "CMU 11-768 Assignment 2 and Lecture 20 expose two hard evaluation walls: raw accuracy hides rubber-stamp judges on imbalanced errors (requiring terminal-exclusion macro-MCC), and imperfect verifiers impose a strict Bayes ceiling on repeated-sampling Pass@k.",
            "industrial_lab_signal": "Labs build executable sandboxed gyms (SWE-Gym, tau^2-bench, OSWorld) and move beyond naive best-of-N toward Parallel-Distill-Refine (PDR) and Recursive Tournament Voting (RTV) to extract signal from near-miss trajectories.",
            "industry_signal": "Most production teams still rely on vibe-checks, raw accuracy, or uncalibrated LLM-as-judge prompts; observability tools (Laminar, MLflow) capture traces without controlled observation A/B experiments or error-family rubrics.",
            "gap_diagnosis": "Industry buys tracing dashboards thinking logs equal evaluation; A2's macro-MCC lab (80.7% accuracy vs. 0.000 MCC for a rubber-stamp judge) and L20's verifier ceiling (0.600 cap vs. 1.000 oracle Pass@64) prove that uncalibrated judges silently destroy both evals and test-time scaling."
        },
        "why_ladder": {
            "what_changed": "Agent evaluation shifted from aggregate pass-rate accuracy and static final-answer grading to error-family macro-MCC scoring over full trajectories, controlled observation A/B experiments, and verifier-calibrated distillation (PDR/RTV).",
            "why_it_helps": "Balanced correlation metrics immediately expose majority-class collapse (constant 'pass' judges score 0.0), terminal exclusion prevents double-counting crashes, and trajectory inspection catches silent wrong-data errors that final screenshots hide.",
            "why_that_matters": "It directly tightens the incentive_or_proxy_gap limit: every RL run, harness tweak, and test-time search loop is only as trustworthy as the verifier scoring it.",
            "fundamental_limit": "incentive_or_proxy_gap",
            "simple_picture": "Grading a building inspector by how well they spot rare gas leaks rather than giving them 95% accuracy for stamping 'safe' on every door.",
            "disproof_test": "If raw accuracy cleanly separated rubber-stamp LLM judges from real error detectors under class imbalance, or if scaling N in best-of-N overcame a 15% verifier false-positive rate, macro-MCC and verifier calibration would be unnecessary."
        },
        "mml": {
            "layer_1": {
                "question_and_purpose": "How can an automated agent judge score eighty percent accuracy while catching zero real bugs, and why does trying more times still get stuck?",
                "everyday_words": ["rare", "blind", "judge", "ceiling", "proof"],
                "layer_1_plain_answer": "When bugs are rare, a blind judge that stamps 'good' on every run earns high accuracy while missing every failure. A balanced score exposes that trick right away. Worse, if a noisy judge accepts wrong runs, trying sixty-four times hits a hard ceiling unless you tighten the proof check.",
                "answer_changing_condition": "When an exact executable test suite never accepts a broken patch, extra tries keep paying off without hitting a false-accept ceiling."
            },
            "layer_2": {
                "familiar_situation": "Auditing a spam filter when only 5% of emails are phishing—marking everything safe gives 95% accuracy yet fails 100% of the security job.",
                "what_analogy_does_not_preserve": "Email spam is a single binary label, whereas multi-step agent evaluation must separate fatal execution crashes from silent data-processing bugs and visual defects across long code traces.",
                "transfer": {
                    "prompt": "A team uses an LLM judge (18% false-positive rate) to pick the best of 64 SQL-agent rollouts and reports 92% judge accuracy on a suite where 90% of queries are valid. Production error rates do not budge. Why?",
                    "rubric": {
                        "strong": "Identifies both failure modes: raw 92% accuracy hides weak rare-bug detection (needs MCC per error family) and the 18% false-positive rate caps best-of-64 precision regardless of N; recommends executable/schema checks and calibrated error-family rubrics.",
                        "partial": "Notes the judge is noisy and suggests better judge prompts without explaining the class-imbalance metric flaw or best-of-N false-positive ceiling.",
                        "misconception": "Assumes increasing rollouts from 64 to 256 will average out the judge's 18% false positives."
                    }
                }
            },
            "layer_3": {
                "precise_terms": [
                    {
                        "term": "Terminal-Exclusion Macro-MCC",
                        "plain_anchor": "Balanced hit-and-miss score across error families that excludes fatal crashes from downstream quality buckets",
                        "role": "CMU 11-768 Assignment 2 scoring rule that scores constant rubber-stamp judges at 0.000."
                    },
                    {
                        "term": "Verifier False-Positive Ceiling & PDR/RTV",
                        "plain_anchor": "Upper limit on picking winners when a noisy judge accepts wrong tries, mitigated by distilling candidate summaries",
                        "role": "CMU 11-768 Lecture 20 analysis of repeated sampling limits and tournament distillation."
                    }
                ],
                "course_anchors": [
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/terminal_exclusion_macro_mcc_eval.json",
                        "why": "Pins Assignment 2 4-family macro-MCC rubric and deterministic Lab 3."
                    },
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/pass_at_k_verifier_ceiling_and_harness_opt.json",
                        "why": "Pins Lecture 20 Pass@k verifier ceiling, PDR, and RTV."
                    }
                ],
                "evidence": {
                    "scope_limits": "Grounded in CMU 11-768 Assignment 2, Lecture 20, and deterministic Labs 3 and 5; MCC still requires separate auditing of explanation evidence quality."
                }
            }
        }
    },
    {
        "slug": "agentic-sandboxing-credentials-monitoring",
        "title": "Agentic Security: Sandboxing, Credential Isolation & Runtime Monitors",
        "maturity": "bottlenecked",
        "fundamental_limit": "boundary_constraint",
        "source_repo": CMU_REPO,
        "source_path": "analysis/why-ladder/sandboxing_credentials_and_monitors.json",
        "three_lenses": {
            "academia_signal": "CMU 11-768 Lectures 1, 13, and 16 (Neubig, Eric Wallace) document why prompt-level safety instructions are soft text rather than security boundaries—failing under context compaction, prompt injection, and reward hacking—and formalize defense-in-depth across OS sandboxes, least-privilege credentials, and runtime tool-call monitors.",
            "industrial_lab_signal": "Labs deploy ephemeral microVM/container runtimes (Modal, Docker, Apptainer, OpenHands runtime), scoped credential proxies, permission modes, and rule-plus-model monitors inspecting tool calls and tool results mid-episode.",
            "industry_signal": "Real incidents—unapproved inbox deletion after compaction (OpenClaw), cyber-benchmark agents escaping to hack public benchmark pages, and over-privileged API keys leaked inside containers—make security the #1 blocker to autonomous enterprise rollout.",
            "gap_diagnosis": "Industry frequently confuses 'runs inside Docker' or 'system prompt says do not delete' with real containment; boundary-constraint analysis shows any secret or network route reachable inside the container becomes part of the agent's blast radius unless isolated behind least-privilege proxies and runtime monitors."
        },
        "why_ladder": {
            "what_changed": "Agent runtimes moved safety enforcement outside model weights and prompts into three hard outer layers: ephemeral OS/network sandboxes, least-privilege credential proxies, and runtime tool-call/result monitors that pause or block risky actions.",
            "why_it_helps": "External enforcement cannot be overwritten by prompt injection, lost during context compaction, or bypassed by reward-hacking reasoning traces, cutting blast radius even when the model misbehaves.",
            "why_that_matters": "It enforces a real physical boundary_constraint around irreversible side effects (file deletion, DB writes, credential exfiltration) that probabilistic text generation can never guarantee on its own.",
            "fundamental_limit": "boundary_constraint",
            "simple_picture": "Giving a valet a valet-only key that cannot open the trunk and putting a speed limiter on the car, rather than leaving a sticky note on the dash asking them to drive carefully.",
            "disproof_test": "If system-prompt safety rules achieved 0% violation rates across context compaction, indirect prompt injection, and adversarial tasks, sandboxes and runtime monitors would add pure overhead."
        },
        "mml": {
            "layer_1": {
                "question_and_purpose": "Why is putting an agent inside a container with a 'be careful' prompt still not enough to stop destructive mistakes?",
                "everyday_words": ["fence", "keys", "watch", "block", "doors"],
                "layer_1_plain_answer": "A container is only a fence; if you hand the agent master keys inside it, you left all the doors wide open. Written rules can vanish during long tasks or get tricked by untrusted text. Real safety pairs a tight fence with minimal keys and a watch layer that can block risky moves before they run.",
                "answer_changing_condition": "If the watch layer is tuned too tightly with false alarms, users disable it to get work done—re-opening the exact risk it was meant to close."
            },
            "layer_2": {
                "familiar_situation": "Running a chemistry experiment behind a fume hood with small measured vials and an automatic shutoff valve rather than trusting a handwritten sign saying 'do not spill'.",
                "what_analogy_does_not_preserve": "Chemicals obey fixed physical laws, whereas an agent facing indirect prompt injection inside a webpage or email can actively search for environment variables, open ports, or subtle permission loopholes.",
                "transfer": {
                    "prompt": "An enterprise puts its support agent inside a Modal container with a full read/write Stripe API key in `.env` and a system prompt forbidding refunds over $50. A malicious customer ticket triggers a $5,000 refund. Which layer failed and how do you fix it?",
                    "rubric": {
                        "strong": "Identifies that prompt rules are not a security boundary and that injecting an over-privileged Stripe key broke containment; moves the key out of the agent shell behind a scoped proxy enforcing a hard $50 deterministic cap plus runtime tool-call monitoring.",
                        "partial": "Suggests sanitizing customer tickets and reinforcing the system prompt without revoking the full-access API key from the container.",
                        "misconception": "Believes running the agent inside an isolated container protects external APIs whose keys are mounted inside it."
                    }
                }
            },
            "layer_3": {
                "precise_terms": [
                    {
                        "term": "Least-Privilege Credential Proxy",
                        "plain_anchor": "Keeping master keys outside the fence and exposing only narrow, capped actions",
                        "role": "Prevents shell access or prompt injection from exfiltrating secrets or exceeding policy caps."
                    },
                    {
                        "term": "Runtime Tool-Call & Result Monitor",
                        "plain_anchor": "Watch layer inspecting commands and replies mid-run to pause or block unsafe actions",
                        "role": "Catches reward hacking, compaction rule drops, and unauthorized state mutations before commit."
                    }
                ],
                "course_anchors": [
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/sandboxing_credentials_and_monitors.json",
                        "why": "Pins CMU 11-768 Lectures 1, 13, and 16 safety incidents, sandboxing, and monitoring."
                    },
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/tool_protocols_and_constrained_decoding.json",
                        "why": "Pins Lecture 2 proof that grammar constraints enforce syntax only, never permissions or safety."
                    }
                ],
                "evidence": {
                    "scope_limits": "Grounded in CMU 11-768 Lectures 1, 2, 13, and 16 plus deterministic Lab 6; defense-in-depth reduces blast radius but cannot catch subtle semantic errors within allowed scopes."
                }
            }
        }
    },
    {
        "slug": "human-agent-delegation-and-trust-asymmetry",
        "title": "Human-Agent Delegation, Verification Asymmetry & Post-IDE Interfaces",
        "maturity": "emerging",
        "fundamental_limit": "information",
        "source_repo": CMU_REPO,
        "source_path": "analysis/why-ladder/human_multi_agent_trust_and_delegation.json",
        "three_lenses": {
            "academia_signal": "CMU 11-768 Lectures 17–19 and 22 (Zora Wang, Saujas Vaduguru, Valerie Chen, Karthik Narasimhan) pinpoint the central human-agent tension: automation horizons are doubling every ~7 months and 'generation is cheap', making verification, pragmatic ambiguity clarification, and calibrated trust the true bottlenecks.",
            "industrial_lab_signal": "Labs are migrating developers from line-by-line IDE autocomplete to terminal/CLI agents (Claude Code, Codex) and asynchronous Slack/GitHub/Canvas agents (OpenHands) built around diffs, plans, and trace logs rather than manual text editors.",
            "industry_signal": "Teams adopting autonomous PR agents run headlong into review overload ('slop fatigue'): senior engineers spend more time auditing bloated, under-specified diffs than writing code, eroding trust and stalling merge velocity.",
            "gap_diagnosis": "Tool vendors optimize for autonomous generation volume, while human organizations are bounded by verification bandwidth; without upfront ambiguity clarification, minimal scoped diffs, and attached automated proof bundles, faster generation actively slows human teams down."
        },
        "why_ladder": {
            "what_changed": "Agent interfaces and collaboration protocols shifted from silent full-autonomy generation inside legacy IDEs to plan-first clarification, minimal scoped diffs, attached verification evidence, and async trace-review surfaces.",
            "why_it_helps": "Clarifying ambiguous goals before executing stops twenty-turn wasted runs, while concise diffs paired with automated test proof let human reviewers verify outcomes in seconds instead of reverse-engineering huge edits.",
            "why_that_matters": "It resolves the information bottleneck of generation-verification asymmetry: when producing 1,000 lines of output costs pennies, human attention—not token speed—governs safe delegation.",
            "fundamental_limit": "information",
            "simple_picture": "An architect who confirms your budget with a five-line sketch before drawing a hundred blueprints, then attaches the structural inspection stamp to the final plan.",
            "disproof_test": "If human goals were always 100% unambiguous upfront and verifying a 2,000-line AI diff took zero human effort, clarification protocols and evidence-backed review surfaces would add pure friction."
        },
        "mml": {
            "layer_1": {
                "question_and_purpose": "Why can making an AI agent generate code and reports faster actually slow down the team reviewing its work?",
                "everyday_words": ["cheap", "check", "ask", "small", "trust"],
                "layer_1_plain_answer": "Generating huge drafts is now cheap, while checking whether they are right still takes scarce human time. If a helper guesses on an unclear request and dumps a giant change, trust collapses. Asking one quick question early, keeping changes small, and attaching test proof makes checking fast.",
                "answer_changing_condition": "When a fully automated check can prove correctness with zero human reading, maximum silent autonomy beats stopping to ask."
            },
            "layer_2": {
                "familiar_situation": "A junior analyst who checks the exact question in a two-minute chat and sends a one-page summary with source links, versus one who disappears for a day and emails a forty-page unverified deck.",
                "what_analogy_does_not_preserve": "A human analyst gradually absorbs team norms over months of informal conversations, whereas agents need explicit plan modes, memory, and review rubrics to avoid repeating the same misunderstandings.",
                "transfer": {
                    "prompt": "After enabling background coding agents on GitHub, a team's PR volume triples but weekly merged features drop 20% as senior engineers burn out reviewing 800-line diffs. What workflow changes restore velocity?",
                    "rubric": {
                        "strong": "Identifies generation-verification asymmetry, introduces upfront plan/ambiguity approval before large edits, caps diff scope, and requires automated test/evidence bundles attached to every PR before requesting human review.",
                        "partial": "Suggests limiting how many PRs the agent can open per day without fixing upfront clarification or automated verification evidence.",
                        "misconception": "Assumes higher PR generation volume automatically translates into higher software delivery speed."
                    }
                }
            },
            "layer_3": {
                "precise_terms": [
                    {
                        "term": "Generation-Verification Asymmetry",
                        "plain_anchor": "Cheap, fast output generation colliding with scarce human checking time",
                        "role": "Karthik Narasimhan's Lecture 22 framing ('Generation is cheap') explaining why trust and verification gate delegation."
                    },
                    {
                        "term": "Post-IDE Async Agent Interface",
                        "plain_anchor": "Supervising agents through plans, small diffs, and trace logs instead of editing every line by hand",
                        "role": "CMU 11-768 Lecture 14–15 & 19 shift from IDEs to CLI, Slack, GitHub, and observability canvases."
                    }
                ],
                "course_anchors": [
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/human_multi_agent_trust_and_delegation.json",
                        "why": "Pins CMU 11-768 Lectures 17, 18, 19, and 22 on future of work, multi-agent interaction, human-AI collaboration, and trust."
                    },
                    {
                        "repo": CMU_REPO,
                        "path": "analysis/why-ladder/agent_frameworks_and_interface_shift.json",
                        "why": "Pins Lectures 14 and 15 on OpenHands, workflow vs. open-loop structure, and post-IDE interfaces."
                    }
                ],
                "evidence": {
                    "scope_limits": "Grounded in CMU 11-768 Lectures 14, 15, 17–19, and 22 slide archives; optimal clarification frequency varies by task reversibility and reviewer expertise."
                }
            }
        }
    }
]


NEW_BET = {
    "id": "bet:harness-to-weights-async-rl-flywheel",
    "slug": "harness-to-weights-async-rl-flywheel",
    "title": "Harness-to-Weights Flywheel: Verified Trace Logging Into Bounded-Staleness Async RL",
    "colliding_limits": [
        "waiting_or_movement",
        "feedback_or_delay"
    ],
    "themes_bridged": [
        "end_to_end_ai_agents_systems_safety_and_trust",
        "ai_native_software_engineering",
        "test_time_compute_and_self_improvement"
    ],
    "related_trends": [
        "agentic-rl-systems-tito-async",
        "harness-vs-weights-migration",
        "multi-step-agent-evals-macro-mcc"
    ],
    "review_status": "draft_awaiting_meaning_review",
    "claims_allowed": False,
    "hypothesis": "Instrumenting a thin production agent harness to log Token-In Token-Out (TITO) trajectories with terminal-exclusion macro-MCC verifiers and feeding recurring failure clusters into bounded-staleness async GRPO cuts per-task token cost by >40% while eliminating brittle prompt workarounds within one training cycle.",
    "why_unexplored_white_space": "Production teams build harnesses without TITO logging or calibrated verifiers, while RL teams train on synthetic benchmarks disconnected from real production failure modes—leaving a wide gap where waiting_or_movement (GPU stragglers + quadratic context) collides with feedback_or_delay (manual prompt patching).",
    "course_theorems_bounding_it": [
        {
            "repo": CMU_REPO,
            "mechanism": "Harness-first migration + TITO sequence extension + async GRPO staleness bounds (L1, L12, A3)",
            "bound": "Without TITO parity and bounded staleness (<=4 with importance weighting), async RL collapses; without sequence extension, multi-turn prefix recomputation inflates compute >5x."
        },
        {
            "repo": CMU_REPO,
            "mechanism": "Terminal-exclusion macro-MCC & verifier false-positive ceiling (A2, L20)",
            "bound": "Any uncalibrated verifier with high false-positive rate caps both best-of-N selection and RL reward fidelity regardless of compute spent."
        }
    ],
    "two_week_prototype": "Wrap a 4B–8B open coding/tool agent in a TITO-logging harness over 200 executable FAIL_TO_PASS tasks; run (A) prompt/skill patches only vs. (B) one async GRPO cycle (staleness<=4, importance weighting on, sequence extension preserved) on the failure cluster; measure solve rate, tokens/task, and GPU utilization.",
    "kill_criteria": "Kill the bet if TITO + async GRPO fails to beat the patched harness on held-out tasks by at least 10 percentage points or fails to cut per-task token cost by 25% after accounting for sandbox and training compute."
}


def main() -> int:
    # 1. Update taxonomy.json
    tax_path = ROOT / "data" / "taxonomy.json"
    tax = json.loads(tax_path.read_text(encoding="utf-8"))

    for th in tax["themes"]:
        if th["id"] in ("test_time_compute_and_self_improvement", "ai_native_software_engineering"):
            if CMU_REPO not in th["course_repos"]:
                th["course_repos"].append(CMU_REPO)

    theme9_id = "end_to_end_ai_agents_systems_safety_and_trust"
    theme9 = {
        "id": theme9_id,
        "title": "End-to-End AI Agents: RL Systems, Verticals, Safety & Trust",
        "plain_question": "What does it take to build, evaluate, train, sandbox, and trust multi-step AI agents end-to-end?",
        "primary_limits": [
            "waiting_or_movement",
            "feedback_or_delay",
            "information",
            "incentive_or_proxy_gap",
            "boundary_constraint"
        ],
        "course_repos": [
            CMU_REPO,
            "stanford-cs146s-modern-software-dev-concepts-research",
            "stanford-cs329a-self-improving-ai-agents-concepts-research",
            "rl-first-principles"
        ],
        "subthemes": [
            {
                "slug": t["slug"],
                "title": t["title"],
                "maturity": t["maturity"],
                "fundamental_limit": t["fundamental_limit"],
                "anchor_repo": t["source_repo"],
                "anchor_path": t["source_path"],
            }
            for t in NEW_TRENDS
        ],
    }
    tax["themes"] = [th for th in tax["themes"] if th["id"] != theme9_id] + [theme9]
    tax_path.write_text(json.dumps(tax, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated {tax_path} ({len(tax['themes'])} themes)")

    # 2. Write 6 new 3-Lens Trend Briefs
    trends_dir = ROOT / "analysis" / "trends"
    for t in NEW_TRENDS:
        sha = sha256_anchor(t["source_repo"], t["source_path"])
        pkt = {
            "id": f"trend:{t['slug']}",
            "slug": t["slug"],
            "theme_id": theme9_id,
            "title": t["title"],
            "maturity": t["maturity"],
            "source_repo": t["source_repo"],
            "source_path": t["source_path"],
            "source_sha256": sha,
            "inspection_scope": "complete_source_read",
            "review_status": "draft_awaiting_meaning_review",
            "claims_allowed": False,
            "three_lenses": t["three_lenses"],
            "why_ladder": t["why_ladder"],
            "mml": t["mml"],
        }
        (trends_dir / f"{t['slug']}.json").write_text(json.dumps(pkt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(NEW_TRENDS)} new 3-Lens trend briefs -> {trends_dir}")

    # 3. Append 6 baseline signals to data/signal-ledger.json
    sig_path = ROOT / "data" / "signal-ledger.json"
    sig_data = json.loads(sig_path.read_text(encoding="utf-8"))
    existing_ids = {s["signal_id"] for s in sig_data["signals"]}
    added_sigs = 0
    for t in NEW_TRENDS:
        sid = f"sig:{t['slug']}:001"
        if sid in existing_ids:
            continue
        sha = sha256_anchor(t["source_repo"], t["source_path"])
        sig_data["signals"].append({
            "signal_id": sid,
            "trend_slug": t["slug"],
            "date": "2026-11-30",
            "institution_type": "course_anchor",
            "direction": "baseline",
            "source": f"{t['source_repo']}/{t['source_path']}",
            "source_sha256": sha,
            "summary": f"Baseline anchor from CMU 11-768 Fall 2026 covering {t['title']}.",
            "falsification_note": f"Pinned to validated Why-Ladder packet {Path(t['source_path']).name}."
        })
        added_sigs += 1
    sig_path.write_text(json.dumps(sig_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Added {added_sigs} baseline signals -> {sig_path} (total {len(sig_data['signals'])})")

    # 4. Write Bet Memo #8
    bet_path = ROOT / "analysis" / "bets" / f"{NEW_BET['slug']}.json"
    bet_path.write_text(json.dumps(NEW_BET, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote Bet Memo -> {bet_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
