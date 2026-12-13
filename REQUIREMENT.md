# REQUIREMENT snapshot - pid 3149

Source of truth: `delivery/work/3149/problem.json` (fetched from the platform).

## Ticket

| Field | Value |
| --- | --- |
| Title | 【S2-INFRA-012】Member Space Platform · GitHub Actions Backend CI: ruff Check and pytest Service Container |
| Platform id | 3149 |
| Category | devops |
| Difficulty | medium |
| Award amount | 5850 |
| Assignment deadline | 2026-12-16T13:14Z |
| Delivery channel | platform_only |
| Repo visibility | public (the repository is read by the platform) |
| Review mode | self |
Rework rounds left | 3 |

## Acceptance criteria (verbatim snapshot)

1. On the PR, both the lint and test jobs are green (attach a run link or screenshot)
2. When a ruff violation is intentionally introduced, the lint job fails
3. When coverage is intentionally kept below COV_MIN, the test job fails
4. All third-party `uses` in the workflow use 40-character commit SHAs, and permissions are limited to `contents: read`

## Scope of the ticket (summary of the description)

* Write `.github/workflows/backend-ci.yml`.
* Trigger: `pull_request` and `push` to `main`, path filter `backend/**`.
* Job `lint`: Python 3.11, install dependencies with a pip cache keyed by the
  hash of `requirements*.txt` or `uv.lock`, run `ruff check backend` and
  `ruff format --check backend`.
* Job `test`: services `pgvector/pgvector:pg16` and `redis:7`, both with
  health checks, steps run only after the health checks pass.
* Environment variables `DATABASE_URL`, `REDIS_URL`, `APP_ENV=ci` in the
  workflow `env` block, CI-only test credentials.
* Run `alembic upgrade head` first, then
  `pytest -q --cov=app --cov-report=xml --junitxml=report.xml`.
* Fail when the coverage is below the variable `COV_MIN` (default 80).
* Keep the JUnit and coverage reports as artifacts for 14 days.
* Concurrency control: a new commit on the same branch cancels the running
  job (`concurrency` + `cancel-in-progress`).
* All third-party actions pinned to 40 character commit SHAs; `permissions`
  grants only `contents: read`.
* Ship a minimal sample backend: a `/healthz` endpoint, one Alembic
  migration and one test, to prove the pipeline works.

## Unified technical conventions that apply to this ticket

* Backend stack: Python 3.11+, FastAPI, SQLAlchemy 2, Alembic,
  PostgreSQL 16 (pgvector), Redis.
* Business tables carry `id` (UUID), `org_id`, `site_id`, `created_at`,
  `created_by`, `updated_at`, `deleted_at` (soft delete).
* Configuration and secrets are read from environment variables only.
* No third-party SDK that sends data to an overseas endpoint.
* Fictional test data only; no real personal or enterprise information.
* The client name must not appear in the deliverables.
* Integration points with the other tickets are stubbed and documented in
  the README.

## Mapping: acceptance criterion -> implementation -> evidence

| AC | Implementation | Evidence file |
| --- | --- | --- |
| AC1 both jobs green | `.github/workflows/backend-ci.yml` job `lint` (ruff check + ruff format --check) and job `test` (service containers, alembic, pytest, coverage gate). Local full-pipeline run reproduces every step in order. | `docs/evidence/local-ci-pass.log` |
| AC2 ruff violation fails the lint job | `backend/scripts/inject_ruff_violation.py` creates a module with F401/F841 findings; `ruff check backend` then exits 1. | `docs/evidence/ac2-lint-fails-on-ruff-violation.log` |
| AC3 coverage below COV_MIN fails the test job | `backend/scripts/inject_coverage_drop.py module` adds an uncovered module; `backend/scripts/check_coverage.py` reads the Cobertura `line-rate` and exits 1 below `COV_MIN`. | `docs/evidence/ac3-test-fails-on-low-coverage.log` |
| AC4 40 character SHAs and `contents: read` only | Every `uses:` line in `.github/workflows/backend-ci.yml` is pinned to a full 40 character commit SHA with the release tag in a trailing comment; the workflow level `permissions:` block grants only `contents: read`. | `docs/evidence/workflow-pins-and-permissions.log`, `docs/evidence/ac4-pinned-actions-and-permissions.md` |

## Deliverables required by the ticket

| Deliverable | Where it is |
| --- | --- |
| `backend-ci.yml` | `.github/workflows/backend-ci.yml` |
| Minimal sample backend and test | `backend/app/`, `backend/alembic/`, `backend/tests/` |
| One successful and two intentionally failed runs | `docs/evidence/local-ci-pass.log`, `docs/evidence/ac2-lint-fails-on-ruff-violation.log`, `docs/evidence/ac3-test-fails-on-low-coverage.log` |
| README | `README.md` |

## Known environment limitation (recorded honestly)

The build host cannot reach the Docker Hub registry (the DNS answer for
`registry-1.docker.io` resolves to an unrelated address and the connection
times out), so the `pgvector/pgvector:pg16` and `redis:7` images could not
be pulled locally and the service containers could not be started on this
host. The equivalent services were provided by a PostgreSQL 16.16 instance
with pgvector 0.8.7 and a local Redis server, and every other pipeline step
is byte for byte the same command the hosted runner executes. The hosted
runner resolves the images from Docker Hub directly. This is documented in
the delivery text and in `docs/evidence/local-ci-pass.log`.
