Held-out extraction experiment

The frozen plan contains six commit-pinned source packets. The source links, file hashes, numbered lines, questions, expected selections and grading rule are in preregistration.json. Models received the four-line packet and question only. Prior briefs and results are preserved separately under extraction-routing-review.

To reproduce the decision evidence from the saved calls, use Python 3.11+ from this experiment directory:
  python score.py ../../../../extraction-span-review/raw-trials.json replay-output --repositories ../../../..
The scorer also accepts the directory written by run.py. It verifies the plan digest, model hashes in the trial metadata and exact prompts. results.json lists every score and measured cost. desk-replay.json is the request body for POST /api/v1/decisions/extraction/runs on a running Signal-Desk backend. Importing creates an unsigned comparison.

To repeat inference on Windows, put the two supplied model JSON manifests in a models directory. Download the named Q4_K_M files at each exact Hugging Face repository revision into that directory. Place the Windows CPU build of llama.cpp b12931, including its DLLs, under models/runtime. The server executable SHA-256 used in the original run was 835b31cc8db0ef451e2bd697539da20288fb9de06cc917452b75a2a5e31a2aab. Run:
  python run.py --models models --output new-trials
  python score.py new-trials replay-output
Use a new trials directory for an independent repetition. The runner resumes completed calls in an existing directory.

CPU is the inference server's process user and kernel time during each request. Elapsed time includes loopback request overhead. Shared calls appear in multiple replay policies. The sums model marginal inference on resident weights. Model loading, electricity and hardware allocation are excluded. No paid model API or timed human correction session was used.

Follow-up monitoring is available on a recorded decision. Record a shadow audit with its evidence reference and counts, or identify that the signed reopening condition occurred. Production observations require a signed team pilot. The original receipt remains available when an observation triggers re-review.
