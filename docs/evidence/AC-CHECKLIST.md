# Acceptance criteria checklist

This file records, per acceptance criterion, the entry point, the operation,
the expected result, the measured result and the evidence file.

## AC1 - both the lint job and the test job are green

| Item | Content |
| --- | --- |
| Entry / input | The pipeline file `.github/workflows/backend-ci.yml` and the repository tree |
| Operation | `bash backend/scripts/run_local_ci.sh`, which executes the six pipeline steps in the same order and with the same commands as the workflow |
| Expected result | Every step exits 0; the script prints `RESULT: all pipeline steps passed` and exits 0 |
| Measured result | `ruff check backend` exit 0 "All checks passed!"; `ruff format --check backend` exit 0 "18 files already formatted"; service check exit 0 (PostgreSQL 16.16, Redis ping=True); `alembic upgrade head` exit 0; `pytest` exit 0 "10 passed"; coverage gate exit 0 "PASS: the measured coverage 93.75% meets COV_MIN 80.00%"; script exit 0 |
| Evidence | `docs/evidence/local-ci-pass.log` |

## AC2 - an injected ruff violation fails the lint job

| Item | Content |
| --- | --- |
| Entry / input | `backend/scripts/inject_ruff_violation.py` writes `backend/app/_negative_control.py` |
| Operation | `ruff check backend` |
| Expected result | The lint job fails: ruff reports the findings and exits non-zero |
| Measured result | exit 1, "Found 3 errors." - two F401 (`os` imported but unused, `sys` imported but unused) and one F841 (`unused_local` is assigned to but never used) |
| Evidence | `docs/evidence/ac2-lint-fails-on-ruff-violation.log` |

## AC3 - a coverage below COV_MIN fails the test job

| Item | Content |
| --- | --- |
| Entry / input | `backend/scripts/inject_coverage_drop.py module` writes `backend/app/_coverage_sink.py` with 120 never called functions |
| Operation | `pytest -q --cov=app --cov-report=xml --junitxml=report.xml` followed by `python scripts/check_coverage.py coverage.xml` |
| Expected result | The test job fails at the coverage gate step because the measured coverage is below COV_MIN |
| Measured result | pytest exit 0 "10 passed"; the gate prints "COV_MIN=80.00 measured=26.79 report=coverage.xml" and "FAIL: the measured coverage 26.79% is below COV_MIN 80.00%" and exits 1 |
| Evidence | `docs/evidence/ac3-test-fails-on-low-coverage.log` |

## AC4 - pinned actions and least privilege

| Item | Content |
| --- | --- |
| Entry / input | `.github/workflows/backend-ci.yml` |
| Operation | Parse every `uses:` line, measure the length of the pinned commit SHA, and read the workflow level `permissions` block |
| Expected result | All third-party actions pinned to a 40 character commit SHA; permissions grant only `contents: read` |
| Measured result | 7 of 7 `uses:` steps pinned to a 40 character SHA; `permissions: {"contents": "read"}` |
| Evidence | `docs/evidence/workflow-pins-and-permissions.log`, `docs/evidence/workflow-yaml-validation.log` |
