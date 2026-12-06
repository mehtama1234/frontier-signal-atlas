# Bend 122 — Download a digest-verifiable lab audit

## Outcome

Operations lets an authorized tenant download a JSON archive of recent lab attempts, lifecycle events, available deterministic results, replay lineage, and final dispositions.

## Contract

- `operations.read` is required. The export includes only the authenticated tenant's records.
- At most 500 newest execution jobs are included. The manifest reports included and total execution, event, and disposition counts and marks the export truncated if any of those record classes are omitted.
- Every event, execution entry, entries collection, payload, and manifest has a SHA-256 digest. Digests use UTF-8 JSON with recursively sorted keys, compact separators, no ASCII escaping, and non-finite numbers rejected (`utf8-json-sort-keys-compact-v1`). Consumers can recompute each digest after excluding its own digest field.
- A stable payload digest determines the download filename. The generated timestamp is outside the payload digest.
- The payload labels results `deterministic_local_lab_simulation`. It does not claim measured hardware performance or prove unknown external side effects.

## Validation

SQLite API tests verify tenant isolation, result/disposition inclusion, each digest layer, content type/filename, and truncation reporting. The browser flow downloads a synthetic fixture and recomputes the payload digest; it is UI and serialization coverage, not execution evidence. Validation passed: focused backend suite (48 passed, 1 host-dependent sandbox test deselected), frontend production build, `make -C platform validate`, Compose config, Python compilation, whitespace check, and all seven E2E surfaces with zero console, page, or HTTP errors.

## Next step

Add a tenant export verifier that checks the manifest and each nested digest offline, reports exactly which records fail validation, and preserves the evidence class when importing the archive into a review packet.
