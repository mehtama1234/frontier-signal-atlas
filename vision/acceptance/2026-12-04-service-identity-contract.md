# Cross-plane service identity contract

## Decision

The platform authorization boundary now specifies cross-plane service credentials as short-lived, receiver-audience tokens issued by a deployment workload-identity provider or its trusted token exchange. Repository services verify these tokens and do not mint service bearer tokens or fall back to a static shared token. The receiver maps verified workload identity to route-specific scopes; a service principal is not a human approver. See the [RooflineOS/FabricOS authorization contract](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/blob/a0b3c1c8baf9b344c7af32382c9d128ebff8da91/vision/platform-authorization-boundary.md#service-token-decision).

## Paired checkout evidence

The contract and this Atlas roadmap reference were checked in clean local clones at:

- RooflineOS / FabricOS: `a0b3c1c8baf9b344c7af32382c9d128ebff8da91`
- Frontier Signal Atlas: `8860d03ecdb5f606969f329bf6acc45f16d24a33`

Checks run from those clean checkouts:

- RooflineOS `python scripts/verify_site.py`: passed, 8 files, 0 broken links, 0 CDN leaks, 0 clichés.
- Atlas `python scripts/validate_all.py`: passed; 90/90 trend packets, 111 signals, 23/23 collision bet memos, generated site with 103 HTML files and 0 internal-link errors. Deterministic bet fixtures produced 19 `PROCEED`, 1 `WATCH`, 0 `KILL`; signal audit produced 0 candidates.
- Both worktrees remained clean after validation.

## Evidence boundary and remaining work

This is architecture and documentation evidence only. It does not establish that either repository is connected to a workload-identity provider, that a cross-plane token exchange or service call exists, or that production identity, tenant propagation, workload-token issuance/rotation, human approval, target identity, or write authorization works. API verifiers now support an operator-configured JWKS endpoint, but the existing paired application smoke still uses local test principals and report signatures. Production writes stay disabled. The next implementation gate is to select and bind a real deployment workload-identity provider, then prove distinct receiver audiences, route scopes, tenant propagation, audit records, rejection cases, and safe retry/recovery in a fresh paired checkout.
