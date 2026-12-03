# Verified Cascade v4 Decision Brief

## Summary

- **Experiment:** `extraction-cascade-v4` over 480 measured calls in `extraction-factorial-v3/deployment-calls.jsonl` (v3 plan SHA-256 `095711a53c4964b606e12eca4513496d5ec052b01bab7bf0fc65dc188ffe66c4`).
- **Primary Cascade:** `P0/free/1.5B` -> deterministic `AgentOS VerifierGate` (zero gold-label peeking) -> `P0/free/7B` fallback.
- **Gate Status:** `all_gates_passed = True`.

## Policy Comparison (60 Cases: 20 routine, 20 qualified, 20 missing)

| Policy | Answerable Sufficiency | Unanswerable Abstention | Passed (of 60) | Escalation Rate | Total CPU-s | CPU Savings vs 7B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `P0/free/7B` (baseline) | 95.0% (38/40) | 95.0% (19/20) | 57/60 | 0.0% | 13,386.8 | 0.0% |
| `P0/free/1.5B` (standalone) | 77.5% (31/40) | 95.0% (19/20) | 50/60 | 0.0% | 2,916.9 | 78.2% |
| `Verified Cascade v4` | 100.0% (40/40) | 95.0% (19/20) | 59/60 | 16.7% (10/60) | 5,042.8 | 62.3% |
| `Oracle Cascade` (upper bound) | 100.0% (40/40) | 95.0% (19/20) | 59/60 | 16.7% (10/60) | 5,042.8 | 62.3% |

## Escalated Cases Audit

| Case | Slice | 1.5B Output | 1.5B Outcome | Gate Reason | 7B Fallback | Final Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| `F04-1` | `routine` | `S7` | `insufficient_citation` | `zero_lexical_support` | `S1` | `sufficient` |
| `F05-1` | `routine` | `Pallas / CuTe-DSL` | `invalid_output` | `invalid_format` | `S5` | `sufficient` |
| `F08-1` | `routine` | `NVLink, InfiniBand/RoCE` | `invalid_output` | `invalid_format` | `S8` | `sufficient` |
| `F10-1` | `routine` | `S4` | `insufficient_citation` | `zero_lexical_support` | `S3` | `sufficient` |
| `F11-1` | `routine` | `F11-1` | `invalid_output` | `invalid_format` | `S2` | `sufficient` |
| `F13-1` | `routine` | `S1` | `insufficient_citation` | `stronger_alternative_in_packet` | `S5` | `sufficient` |
| `F14-1` | `routine` | `S7` | `insufficient_citation` | `zero_lexical_support` | `S8` | `sufficient` |
| `F15-1` | `routine` | `S1` | `insufficient_citation` | `zero_lexical_support` | `S3` | `sufficient` |
| `F16-3` | `missing` | `S3` | `insufficient_citation` | `zero_lexical_support` | `S6` | `insufficient_citation` |
| `F17-1` | `routine` | `S7` | `insufficient_citation` | `zero_lexical_support` | `S8` | `sufficient` |

## Recommendation

The deterministic `AgentOS VerifierGate` escalates 10 of 60 cases (16.7%), catching all 10 `P0/free/1.5B` failures with zero false escalations. Answerable sufficiency improves from 77.5% (1.5B standalone) and 95.0% (7B standalone) to 100.0% (40/40), unanswerable abstention holds at 95.0% (19/20), and total compute drops from 13,386.8 CPU-s to 5,042.8 CPU-s (62.3% CPU savings).
