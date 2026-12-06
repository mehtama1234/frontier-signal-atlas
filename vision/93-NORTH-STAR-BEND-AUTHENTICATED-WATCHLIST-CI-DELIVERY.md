# North Star Bend 93: Authenticated Watchlist CI delivery

## Outcome

Atlas proposal history now renders both operator-submitted publisher reports and authenticated GitHub Actions `workflow_run` events. The two sources remain distinct: operator reports retain their mapped recorder, while signed CI events are labeled as GitHub-authenticated and link to the exact workflow run. This closes the operator inspection path from a frozen tenant-owned Watchlist proposal through a recorded publication report and independently authenticated CI result.

The browser fixture configures an isolated HMAC secret, records synthetic publication coordinates, signs a deterministic local webhook payload, and exercises backend matching against repository, PR number, PR head, frozen snapshot, and commit. It then reopens the tenant proposal in Atlas and verifies the separate event digests and CI result. A second tenant remains denied.

## Boundaries

The CI event proves only that the local webhook verifier accepted the configured test secret and a payload matching the test proposal. The fixture's commit, pull request, repository, and workflow are synthetic; they do not attest a real GitHub run or publication. Live webhook secret provisioning, real repository delivery, merge review, external identity, and public Atlas claims remain separate gates. The publisher never merges.

## Acceptance

- Delivery history can render operator reports and webhook events without treating their schemas or attribution as interchangeable.
- GitHub HMAC-authenticated events show a workflow link and authenticated source label, with event integrity digest.
- Tenant isolation still hides proposal history from another tenant.
- `make -C platform e2e` exercises the complete local proposal → publisher report → signed CI event → operator inspection path.
- External evidence remains labeled unverified and the long-term platform goal stays active.
