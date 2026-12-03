# Factorial extraction review

This study tests whether the effect of changing the prompt depends on grammar-constrained decoding. The primary comparison routes routine questions to Qwen2.5-0.5B and compares that policy with Qwen2.5-1.5B on every question. A separate 7B reference uses the original wording and free decoding. The 20 briefs contribute three related questions each. The source set does not establish the prevalence of these questions in deployment.

## Reproduce the measurements

Use the Windows llama.cpp runtime and 0.5B/1.5B manifests described in the v1 experiment. The 7B manifest names the first Q4_K_M shard and contains a parts list with the filename and SHA-256 of each shard. Put all weights, their manifests and the runtime under the model directory. The runner checks the frozen plan before loading a model. It records a complete request, response and per-call process measurements before advancing to the next case.

```sh
python run.py --models MODEL_DIRECTORY --output TRIAL_DIRECTORY
python score.py TRIAL_DIRECTORY results.json --repositories DIRECTORY_OF_REPO_CHECKOUTS
python export_replay.py results.json desk-replay.json
```

The scorer requires all 540 responses. It checks request text and decoding settings, reports each slice separately and groups paired gains and losses by source brief. The replay selects the revised instruction and constrained decoding as specified before inference. Import its JSON body using the studio endpoint `POST /api/v1/decisions/extraction/runs`.

## Inspect the two deployment models

The 480 normalized measurements in `deployment-calls.jsonl` were published before the 7B reference finished. Each line contains the output, frozen case and arm, grade, CPU and elapsed seconds, token counts, provider charge, and original trial digest.

Run `python deployment_calls.py deployment-calls.jsonl` to re-grade both models on every question and reproduce the primary policy totals. Add `--capture-from TRIAL_DIRECTORY` to reproduce the file from original calls, or `--compare-with results.json` to verify that the final report preserves every measurement. The 7B control and human economics are evaluated separately.

## Collect human timing

Give a reviewer the studio URL `/blind?run=RUN_ID`. Each session randomly assigns one policy output per question, balances the two policies within each slice, and shuffles the review order. The reviewer sees the question, packet and extractor selection. The masked API omits model, route, machine verdict, answer key and cost.

Reviewers start verification before the packet becomes visible. They can record a correction, start escalation or leave the item unresolved. Pausing hides the packet. Switching windows pauses timing and requires an explicit resume. A successful submission persists the decision and phase durations, then advances the session. The receipt reveals assignments after the session is complete.

```sh
python review_cost.py run.json receipt.json --hourly-wage DOCUMENTED_USD_PER_HOUR --cpu-hour-price DOCUMENTED_USD_PER_CPU_HOUR
```

The denominator counts distinct human-accepted answerable items with a sufficient final selection. Time spent on missing-evidence cases and unresolved items still enters the numerator. Missing rates, absent accepted answers, and unmetered fallback work leave total unit cost unknown. A browser test signature or synthetic timing sample is never evidence of human review for deployment.

Run `python verify_results.py path/to/results.json` to re-grade all 540 published outputs and recalculate the policy metrics, paired contrasts and decision gates from the frozen corpus. To verify measured timings and recorded prompts against original trial files, run `score.py` on the checkpoint directory.

Run `python server_starts.py TRIAL_DIRECTORY server-starts.json` to extract each server startup and count completed server responses per session. Model load-to-ready seconds are reported separately from the warm call totals. Run `python report.py results.json decision.md` to render the policy comparison and each failed question with its pinned evidence.

After the decision is signed, select **Download signed review and evidence**. With the backend dependencies installed, run `python verify_review.py results.json decision-receipt.json` to replay the recorded judgments, unit costs and signoff in a temporary in-memory database. Reviewer names and event times are recorded attribution.

To reopen the signed decision on a fresh installation, add `--restore-new path/to/review.db` to the verification command, then start the backend with `DATABASE_URL` pointing to that SQLite file. Decision history retains the original reviewer, timestamps and frozen evidence. The destination must be a new file.
