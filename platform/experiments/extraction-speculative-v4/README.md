# Reproducible paired hardware measurements

`measure_hardware.py` compares `llama-cli` with `llama-speculative` using the
same target model, prompt examples, decoding limits, and alternating run order.
It retains raw model output, hashes inputs and outputs, reports per-example
quality checks and timing spread, and records GPU temperature/power point
samples when `nvidia-smi` can provide them. Missing sensors remain marked
unavailable. The samples are context only; they are not sustained thermal or
energy measurements.

## Quality corpus

Use a version-controlled JSON file with one expected literal fragment per
example. Keep the corpus fixed across compared runs and review its inclusion,
exclusion, and acceptance rules before treating quality results as meaningful.

```json
{
  "schema_version": "signal-desk-quality-corpus-v2",
  "selection_protocol": {
    "selection_method": "criterion-based sample",
    "inclusion_criteria": ["Each example has a verifiable expected fact"],
    "exclusion_criteria": ["Exclude examples without permitted source material"],
    "review_status": "unreviewed",
    "reviewer_ref": null,
    "reviewed_at_utc": null,
    "review_record_sha256": null
  },
  "examples": [
    {
      "id": "extract-date-001",
      "prompt": "Extract the date from: The agreement was signed on 2026-11-30.",
      "expected_output": "2026-11-30",
      "ground_truth": {
        "kind": "synthetic",
        "generation_method": "authored deterministic example"
      }
    },
    {
      "id": "extract-party-001",
      "prompt": "Extract the buyer from: Northwind LLC acquired the division.",
      "expected_output": "Northwind LLC",
      "ground_truth": {
        "kind": "synthetic",
        "generation_method": "authored deterministic example"
      }
    }
  ]
}
```

The harness requires selection method, inclusion/exclusion criteria, and an
explicit review state. Reviewed corpora also require an opaque reviewer
reference, UTC review timestamp, and SHA-256 of the retained review record.
Those values are operator attestations, not authenticated identity or proof of
independent review. The run manifest copies this protocol beside the corpus
hash; unreviewed status remains visible in the artifact and marks literal
quality counts descriptive only until the selection is independently reviewed.
A recorded review remains an attestation; verify the retained review record and
reviewer independence before making quality claims.

Schema v2 also records each expected answer's basis. Use `source_pinned` with
an opaque source reference, source SHA-256, and locator, or use `synthetic` with
the generation method (and seed when applicable). The manifest includes these
references and answer hashes, never source text. The harness validates metadata
shape but does not fetch or adjudicate source content. Older v1 corpora must be
updated before the harness accepts them.

Run it with:

```sh
python platform/experiments/extraction-speculative-v4/measure_hardware.py \
  --target-gguf /models/target.gguf \
  --draft-gguf /models/draft.gguf \
  --quality-corpus /workloads/extraction-v1.json \
  --workload-id extraction-v1 \
  --output-dir /measurements/run-001 \
  --warmups 1 --repeats 5
```

The harness stores hashes of the corpus source, each prompt, and each expected
answer in `manifest.json`; it does not copy prompt text or expected answers into
the manifest. `measurements.json` reports every measured attempt and per-example
quality counts. A missing or failed expected fragment makes the command return
non-zero. Keep the exact corpus file alongside the run artifacts so the hashes
can be independently checked. The legacy `--prompt-file` plus optional
`--expected-output` mode remains available for a single example.

The default host attestation is `unknown`. `--host-kind physical` is an operator
attestation and only classifies a run as `hardware_measurement` when the source
worktree is clean. Synthetic fixtures and virtual machines remain test inputs,
not hardware evidence.

## Verify a collected bundle

The read-only verifier checks package schemas, run ID links, safe relative paths,
artifact coverage, file sizes and hashes, and the raw stdout/stderr hashes copied
into every measurement row. It does not execute bundle contents or prove host
identity, corpus review, hardware presence, or scientific validity.

```sh
python platform/experiments/extraction-speculative-v4/verify_hardware_bundle.py \
  /measurements/run-001 \
  --report /measurements/run-001-verification.json
```

An `integrity_valid` report means the supplied package is internally consistent.
The report preserves the bundle's evidence label and marks it as requiring
independent review. `unknown` remains unknown; `hardware_measurement` remains an
operator claim until a person independently reviews the host, protocol, source,
and raw artifacts. Keep the report outside the immutable input bundle.

## Authenticated Atlas intake

After installing the backend dependencies and starting Studio, upload the zip
bytes to `POST /api/v1/atlas/hardware-evidence` with a provisioned reviewer
bearer token and `Content-Type: application/zip`. The API re-extracts the bounded
archive in temporary storage, reruns the verifier, and stores the original zip,
bundle digest, report digest, and report in the append-only database. Uploads are
limited to 32 MiB compressed and 128 MiB expanded. Invalid bundles are rejected
without creating an evidence row. Authenticated `GET` routes return evidence
metadata and the retained archive.

Record a review with `POST /api/v1/atlas/hardware-evidence/{bundle_id}/reviews`.
The reviewer must submit the exact stored `bundle_sha256` and
`verification_report_sha256`; a different provisioned reviewer credential from
the uploader is required. Decisions and rationales are append-only. An accepted
measurement review does not allow claims, change watchlist status, or assert a
verified natural-person identity; it only records the reviewer token's mapped
ID against those exact bytes.

To propose a watchlist candidate after an accepted measurement review, call
`POST /api/v1/atlas/hardware-evidence/{bundle_id}/watchlist-candidates` with a
`signal_id`, `proposed_status`, `condition` (`baseline` or `speculative`), a
supported summary `metric`, and a rationale. The value is read from the stored
measurement summary; clients cannot substitute a different number. The new
candidate remains unverified and does not change the canonical signal status.
Candidate requests support an idempotency key; reusing one for different
candidate content returns a conflict.
Freeze it through `POST /api/v1/atlas/watchlist/observations/proposals` to create
a version 1.2 proposal. That payload contains the bundle, archive, verification
report, and accepted review digests. The draft publisher validates the complete
payload and regenerates `site/watchlist.html`; it never merges or promotes a
candidate.
