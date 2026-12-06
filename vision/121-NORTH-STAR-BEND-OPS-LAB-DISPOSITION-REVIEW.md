# Bend 121 — Review lab replay dispositions in Operations

## Outcome

Operations now gives the authenticated tenant a bounded view of uncertain lab replay pairs and the operator's disposition state, with links to inspect the source and replay together in Labs.

## Contract

- The summary derives its records only from jobs and disposition receipts owned by the requesting tenant.
- Each unknown-outcome source is classified as awaiting replay, awaiting replay completion, awaiting disposition, or recorded.
- Recorded rows expose the replay outcome, mapped operator, rationale, timestamp, and available source/replay metric digests.
- Review links navigate to the source execution's Labs comparison. The append-only disposition record remains the decision authority.
- The projection is capped at the ten most recently updated source jobs; it is an operational view, not a complete audit export.

## Validation

SQLite Operations tests exercise pending and recorded states, receipt details, deep links, and cross-tenant privacy. The seven-surface browser fixture checks the Operations review panel and is explicitly synthetic. The focused backend suite, frontend build, platform checks, and full E2E provide local validation.

## Next step

Add a bounded downloadable tenant audit export for lab attempt histories and replay disposition receipts, with stable digest verification and a manifest that preserves the synthetic evidence class.
