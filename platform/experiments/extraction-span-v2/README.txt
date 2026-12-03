Constrained source selection v2

The source plan and answer key were frozen before inference. Six fresh repository briefs cover routine extraction, qualification and abstention. The controls use the exact source-selection instruction from v1. The revision adds a sufficiency instruction and grammar-constrained output. Both models see the same packet in both arms. A raw response is graded exactly once against the frozen key.

From this directory with Python 3.11+ and Git:
  python score.py ../../../../extraction-span-v2-review/raw-trials.json replay-output --repositories ../../../..

This verifies all 24 calls, model and runtime fingerprints, prompt content, allowed labels, committed source lines and the preregistration digest. The results include CPU time, request duration, output tokens and provider fees. CPU measurements include grammar-processing overhead and exclude model loading. Absolute times depend on the host. Case selection was purposive. No timed human correction data was collected.

To repeat inference on Windows, use the pinned GGUF model manifests and llama.cpp runtime specified in ../extraction-span-v1/README.txt.
  python run.py --models PATH_TO_MODELS --output new-trials
  python score.py new-trials new-scores --repositories ../../../..
Use a fresh trials directory for an independent repetition. Completed calls in the same directory are reused after the plan and model pins match.

With Signal-Desk running, POST the produced desk-replay.json to /api/v1/decisions/extraction/runs as application/json. Save the response as unsigned-run.json beside results.json and run:
  python report.py replay-output

The home screen shows the recommendation, counterexample, source evidence and fees-only cost scope. Human review records a signed disposition and reopening condition. Outcome monitoring allows a follow-up shadow sample after review. The new comparison does not replace the earlier rejected decision.

For review from a fresh clone, the compact desk-replay.json and results.json are included here. POST desk-replay.json to /api/v1/decisions/extraction/runs to create a fresh unsigned review in your own database. evidence-manifest.json identifies the original run and hashes of its evidence files. The backend regression test tests/test_frozen_replay.py replays N01 from this fixture.
