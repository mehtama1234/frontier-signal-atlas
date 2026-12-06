ROOT := $(abspath $(CURDIR)/..)
REPOS_ROOT ?= $(abspath $(CURDIR)/../..)
BACKEND_DIR := $(CURDIR)/backend
FRONTEND_DIR := $(CURDIR)/frontend
E2E_SCRIPT := $(CURDIR)/e2e/test_studio_v4_e2e.py
DATABASE_URL ?= sqlite:///$(BACKEND_DIR)/signal_desk.db
PYTHON ?= python3
NPM ?= npm

.PHONY: help install init-local verify-local-compose-auth dev dev-docker seed test build e2e north-star-e2e restore-rehearsal postgres-restore-rehearsal validate clean

help:
	@echo "Signal-Desk Studio targets:"
	@echo "  install     Install backend (editable) and frontend dependencies"
	@echo "  init-local  Generate ignored dev-only credentials for Compose"
	@echo "  verify-local-compose-auth Verify both generated principals against a running API"
	@echo "  dev         Launch local backend (:8000) + frontend (:3000) together"
	@echo "  dev-docker  Launch full stack (Postgres, Redis, backend, frontend) via Docker Compose"
	@echo "  seed        Seed database from $(REPOS_ROOT) via Docker Compose"
	@echo "  test        Run backend and experiment pytest suites"
	@echo "  build       Build production Next.js frontend"
	@echo "  e2e         Build frontend and run live Playwright full-stack E2E suite"
	@echo "  north-star-e2e Run synthetic source-to-review-to-proposal integration flow"
	@echo "  restore-rehearsal Verify a local SQLite backup and restore drill"
	@echo "  postgres-restore-rehearsal Verify a PostgreSQL backup and temporary restore drill"
	@echo "  validate    Validate CI workflow and Docker Compose YAML syntax"
	@echo "  clean       Remove build and test caches"

install:
	$(PYTHON) -m pip install -e "$(BACKEND_DIR)"
	$(NPM) --prefix "$(FRONTEND_DIR)" ci

init-local:
	$(PYTHON) "$(CURDIR)/scripts/bootstrap_local_compose.py"

verify-local-compose-auth:
	$(PYTHON) "$(CURDIR)/scripts/check_local_compose_auth.py"

dev:
	@echo "Starting Signal-Desk Studio (REPOS_ROOT=$(REPOS_ROOT), DATABASE_URL=$(DATABASE_URL))..."
	@bash -c ' \
		set -euo pipefail; \
		trap "kill 0" EXIT INT TERM; \
		PYTHONPATH="$(BACKEND_DIR)" REPOS_ROOT="$(REPOS_ROOT)" DATABASE_URL="$(DATABASE_URL)" \
			$(PYTHON) -m uvicorn app.main:app --app-dir "$(BACKEND_DIR)" --reload --host 127.0.0.1 --port 8000 & \
		API_ORIGIN="http://127.0.0.1:8000" $(NPM) --prefix "$(FRONTEND_DIR)" run dev & \
		wait \
	'

dev-docker:
	REPOS_ROOT="$(REPOS_ROOT)" docker compose -f "$(CURDIR)/docker-compose.yml" up --build

seed:
	REPOS_ROOT="$(REPOS_ROOT)" docker compose -f "$(CURDIR)/docker-compose.yml" run --rm backend $(PYTHON) -m app.db.seed_from_repos

test:
	PYTHONPATH="$(ROOT):$(BACKEND_DIR)" REPOS_ROOT="$(REPOS_ROOT)" \
		$(PYTHON) -m pytest -q "$(BACKEND_DIR)/tests" "$(CURDIR)/experiments/extraction-factorial-v3"

build:
	$(NPM) --prefix "$(FRONTEND_DIR)" run build

e2e: build
	REPOS_ROOT="$(REPOS_ROOT)" $(PYTHON) "$(E2E_SCRIPT)"

north-star-e2e:
	PYTHONPATH="$(BACKEND_DIR)" REPOS_ROOT="$(REPOS_ROOT)" \
		$(PYTHON) -m pytest -q "$(BACKEND_DIR)/tests/test_north_star_end_to_end.py"

restore-rehearsal:
	DATABASE_URL="$(DATABASE_URL)" PYTHONPATH="$(BACKEND_DIR)" \
		$(PYTHON) -m app.db.backups rehearse

postgres-restore-rehearsal:
	DATABASE_URL="$(DATABASE_URL)" PYTHONPATH="$(BACKEND_DIR)" \
		$(PYTHON) -m app.db.backups rehearse --database-type postgresql

validate:
	$(PYTHON) -c 'import yaml; yaml.safe_load(open("$(ROOT)/.github/workflows/studio.yml")); compose = yaml.safe_load(open("$(CURDIR)/docker-compose.yml")); required = {"ATLAS_ACCESS_POLICY_JSON", "REVIEWER_TOKENS_JSON", "AGENTOS_OPERATOR_TOKEN", "AGENTOS_GLOBAL_CONCURRENCY_LIMIT", "AGENTOS_TENANT_CONCURRENCY_LIMIT", "FABRIC_AGENT_BUDGET_HMAC_SECRET", "GITHUB_WEBHOOK_SECRET", "GITHUB_WEBHOOK_REPOSITORY", "OPENAI_COMPAT_BASE_URL", "OPENAI_COMPAT_API_KEY", "LLAMACPP_URL", "SIGNAL_DESK_BACKUP_KEY", "SIGNAL_DESK_BACKUP_KEYRING_JSON", "SIGNAL_DESK_BACKUP_ACTIVE_KEY_ID", "LAB_WORKER_URL", "LAB_WORKER_TOKEN", "LAB_EXECUTION_CONCURRENCY_LIMIT", "PLATFORM_AUTH_ISSUER", "PLATFORM_AUTH_AUDIENCE", "PLATFORM_AUTH_PUBLIC_KEY_PEM", "PLATFORM_AUTH_PUBLIC_KEYS_JSON", "PLATFORM_AUTH_JWKS_URL", "PLATFORM_AUTH_JWKS_CACHE_SECONDS", "PLATFORM_AUTH_SERVICE_POLICIES_JSON", "PLATFORM_AUTH_PUBLIC_ORIGIN", "PLATFORM_AUTH_CSRF_SECRET"}; exposed = set(compose["services"]["backend"]["environment"]); missing = sorted(required - exposed); assert not missing, f"backend runtime settings are not forwarded by Compose: {missing}"; worker = compose["services"]["lab-worker"]; worker_required = {"LAB_WORKER_TOKEN", "REPOS_ROOT", "LAB_EXECUTION_CONCURRENCY_LIMIT"}; worker_exposed = set(worker["environment"]); assert not (worker_required - worker_exposed), f"worker runtime settings are missing: {sorted(worker_required - worker_exposed)}"; assert worker.get("pids_limit") == 40, "isolated worker must retain its kernel-enforced process ceiling"; print("workflow and Compose YAML valid; runtime settings forwarded and worker pids ceiling fixed at 40")'

clean:
	rm -rf "$(FRONTEND_DIR)/.next" "$(BACKEND_DIR)/.pytest_cache" "$(CURDIR)/.pytest_cache"
	find "$(BACKEND_DIR)" -name "__pycache__" -type d -exec rm -rf {} +
