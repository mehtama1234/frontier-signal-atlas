# Meaning Review authorization and identity — 2026-12-04

## Outcome

Atlas Meaning Review can promote a shared claim only through a signed principal with the `atlas_curator` role and `atlas:meaning-review:record` scope. The API ignores caller-supplied reviewer labels and stores the verified subject and tenant on each immutable review row. Read/export and proposal operations require their own curator scopes. Unsigned legacy rows are hidden from review listings and ledger snapshots; they cannot authorize EvidenceBundle claims. Startup migration resets cached `claims_allowed=true` flags to draft where no attributed acceptance exists.

The UI asks for a substantive rationale, takes reviewer identity from the authenticated session, and does not submit a fabricated reviewer name or fallback rationale. MeaningReview ORM update/delete attempts fail. The HTTP proposal path only creates an integrity-checked outbox record; local Git publication and human PR review remain separate.

## Verification

- Backend tests: `92 passed` (including missing/invalid identity, insufficient curator role, forged reviewer label, signed identity persistence, and append-only behavior).
- Atlas validator: 90/90 trend packets; 111 signals; 23/23 bet memos; 103 HTML pages validated.
- Frontend `npm ci && npm run build`: passed.
- Signal Desk five-surface E2E: all five passed with zero console, page, or HTTP errors.
- Cross-repository plan-review journey: passed with five simulated plan candidates, seven AgentOS verifiers, `claims_allowed=false`, and `execution_authorized=false`.

## Limits

This is an application authorization boundary. Signed tokens are verified against configured keys, but the code does not prove that a token subject is a specific natural person. The ORM append-only hook is not a database tamper-proof ledger. Shared Atlas claim promotion is intentionally global to curator-authorized source packets; tenant fields provide attribution, not per-tenant content isolation. No production write or production readiness is authorized by this acceptance.

## Reproducible commit evidence

- AtlasOS implementation commit: `c97e3def9c243ea63766467d3e1c922793550100`.
- Paired RooflineOS/FabricOS commit: `f03f4cd720a8fcc712a9d14e7cee61870b4d1ab7`.
- Both were checked from detached fresh Git worktrees under `/tmp/atlas-review-pair/`.
- In the Atlas fresh checkout, backend tests passed (92), `scripts/validate_all.py` passed, the frontend clean install/build passed, and `platform/e2e/test_studio_v4_e2e.py` passed all five surfaces with zero console/page/HTTP errors.
- In the paired RooflineOS fresh checkout, `platform/e2e/verify_cross_repo_plan_review.py` passed: five simulated plan candidates, ten synthetic task cases, seven AgentOS verifiers, a hold receipt, `claims_allowed=false`, and `execution_authorized=false`.
- Source pin used by the paired journey: `frontier-signal-atlas/mml/ai-native-software-factories-and-vericoding.json`, SHA256 `49a7113dabd49d93838607e5b0325383707d058c2a973cc616b39091c0e3d05b`.
