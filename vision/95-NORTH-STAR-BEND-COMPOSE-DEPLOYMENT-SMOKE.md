# North Star Bend 95: Exercise the Compose deployment in hosted CI

## North-star connection

Bend 94 made runtime settings configurable and added manifest validation, but it did not build or boot the configured container stack. A locally runnable platform needs a deployment-mode check that covers the real backend and frontend images, database startup, health endpoint, and teardown from a clean hosted checkout.

## Shipped

- The Studio workflow now has a Compose smoke job after backend tests.
- The job builds and starts PostgreSQL, Redis, backend, and frontend services using the checked-in Compose file.
- It waits for the database-backed API health endpoint and verifies the frontend responds, then removes the test services and database volume.
- Failure logs collect the Compose service output before cleanup.

## Validation and limits

The Cloud workspace can parse and normalize the Compose manifest, but its Docker build cannot verify the TLS chain for pip through the environment's intercepting proxy. That CA is not copied into the image or committed. The new hosted runner smoke is the clean-network validation path for image build and service startup; its outcome is pending. This smoke uses no provider, webhook, or reviewer secrets and does not establish production readiness or real external evidence.

## Acceptance

- A fresh hosted checkout builds both application images from Dockerfiles.
- Backend reaches its database-backed health state and the frontend serves HTTP.
- Test services and volumes are torn down even if verification fails.
- Local deterministic flows continue to require no external credentials; the persistent goal remains active.
