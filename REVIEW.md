# REVIEW.md - delivery-3149 (Halcyon / pid 3149)

Ticket: 【S2-INFRA-012】Member Space Platform · GitHub Actions Backend CI: ruff Check and pytest Service Container
Hand-back target: main session review (A.0 gate). **This subagent did not submit.**

## 1. Delivery text

| Item | Value |
| --- | --- |
| Path | `delivery/solutions/Halcyon/3149-v1.md` |
| Characters (measured) | **7570** (constraint: < 10000) |
| Lines | 91 |
| AC markers detected | AC1, AC2, AC3, AC4 (4) |
| github.com URL present | yes |
| `delivery-lint.mjs --require-github-url` | **EXIT 0**, "风险项: 无" |
| `solution.mjs 3149 draft` | **HTTP 200**, `{"problem_id":3149,"draft":true,"version":1}` |
| `solution.mjs ... precheck` | **not run** (main session runs it after review, per the brief) |

Character count command:

```
node .dsh/skills/clawhunt-bidding/scripts/delivery-lint.mjs \
  --text delivery/solutions/Halcyon/3149-v1.md --require-github-url
# -> 字符数: 7570 （唯一约束：正文字符 < 10000）  行数: 91
# -> 风险项: 无   EXIT 0
```

## 2. AC coverage table

| AC | Requirement | Implementation | Reproduction | Measured | Evidence |
| --- | --- | --- | --- | --- | --- |
| AC1 | PR 上 lint 与 test 两个 job 全绿 | `.github/workflows/backend-ci.yml`: job `lint` (ruff check + ruff format --check), job `test` (2 service containers, alembic, pytest, coverage gate, artifact) | `bash backend/scripts/run_local_ci.sh` runs the six steps in workflow order | all six steps EXIT 0; script EXIT 0; "RESULT: all pipeline steps passed" | `docs/evidence/local-ci-pass.log`, `docs/evidence/workflow-yaml-validation.log` |
| AC2 | 注入 ruff 违规时 lint job 必须失败 | `backend/scripts/inject_ruff_violation.py` writes `backend/app/_negative_control.py` | `ruff check backend` | EXIT 1, "Found 3 errors." = F401×2 + F841×1; after restore EXIT 0 | `docs/evidence/ac2-lint-fails-on-ruff-violation.log` |
| AC3 | 覆盖率低于 COV_MIN 时 test job 失败 | `backend/scripts/inject_coverage_drop.py module` writes `backend/app/_coverage_sink.py` (120 uncalled functions); `backend/scripts/check_coverage.py` is the gate | pytest then `check_coverage.py coverage.xml` | pytest EXIT 0 "10 passed"; gate "measured=26.79" → EXIT 1 FAIL; after restore 93.75 → EXIT 0 PASS | `docs/evidence/ac3-test-fails-on-low-coverage.log` |
| AC4 | 所有第三方 uses 固定 40 位 commit SHA，permissions 仅 contents: read | workflow pins 7 uses steps; workflow-level `permissions: contents: read` | parse every `uses:` line, measure SHA length, read permissions | 7/7 SHA length = 40; `permissions: {"contents":"read"}` | `docs/evidence/workflow-pins-and-permissions.log`, `docs/evidence/ticket-requirement-check.log` (22 checks, 0 failures), `docs/evidence/ac-states.log` |

Additional machine-readable state table: `docs/evidence/ac-states.log` and `docs/evidence/AC-CHECKLIST.md`.

## 3. Every command and its real exit code

All commands were run on this host. `DATABASE_URL` pointed at the PostgreSQL 16.16 + pgvector 0.8.7 instance, `REDIS_URL` at the local Redis server, `APP_ENV=ci`, `COV_MIN=80`.

| # | Command | EXIT |
| --- | --- | --- |
| 1 | `python -m ruff check backend` (clean tree) | **0** — "All checks passed!" |
| 2 | `python -m ruff format --check backend` (clean tree) | **0** — "18 files already formatted" |
| 3 | `python backend/scripts/check_services.py` | **0** — "postgres: PostgreSQL 16.16 …" / "redis: … ping=True" |
| 4 | `python -m alembic upgrade head` (cwd `backend`) | **0** |
| 5 | `python -m pytest -q --cov=app --cov-report=xml --junitxml=report.xml` | **0** — "10 passed" |
| 6 | `python scripts/check_coverage.py coverage.xml` | **0** — "measured=93.75 … PASS" |
| 7 | `bash backend/scripts/run_local_ci.sh` (steps 1-6 in order) | **0** — "RESULT: all pipeline steps passed" |
| 8 | `python backend/scripts/inject_ruff_violation.py backend/app/_negative_control.py` | **0** (injector succeeded) |
| 9 | `python -m ruff check backend` (with the injected module) | **1** — "Found 3 errors." |
| 10 | `python -m ruff format --check backend` (with the injected module) | **0** (module is already formatted; ruff check is the gate that fires) |
| 11 | `python -m ruff check backend` (after `rm` the injected module) | **0** — "All checks passed!" |
| 12 | `python backend/scripts/inject_coverage_drop.py module backend/app/_coverage_sink.py 120` | **0** |
| 13 | `python -m pytest -q --cov=app …` (with the injected module) | **0** — "10 passed" (suite still healthy) |
| 14 | `python scripts/check_coverage.py coverage.xml` (with the injected module) | **1** — "FAIL: the measured coverage 26.79% is below COV_MIN 80.00%" |
| 15 | `python -m pytest -q …` (after `rm` the injected module) | **0** — "10 passed" |
| 16 | `python scripts/check_coverage.py coverage.xml` (restored) | **0** — "measured=93.75 … PASS" |
| 17 | workflow YAML parse (`yaml.safe_load`) | **0** — 2 jobs, 2 service containers, retention 14 |
| 18 | ticket requirement regex check (22 assertions) | **0** — 22 PASS, 0 FAIL |

Step 10 is worth flagging for the reviewer: the injected module is format-clean, so `ruff format --check` stays green while `ruff check` turns red. That is the correct behaviour - `ruff check` is the first command in the lint job and its non-zero exit fails the job before the format step is reached.

## 4. Repository

| Item | Value |
| --- | --- |
| Queue request id | `rq-mxlykcnt-gnx23q` |
| Repo name | `clawhunt-3149-backend-ci-ruff-pytest` |
| repo_url | **REMOTE_URL_PLACEHOLDER** |
| commit_sha | **REMOTE_SHA_PLACEHOLDER** |
| push_method | **REMOTE_METHOD_PLACEHOLDER** |
| anon read check | **REMOTE_ANON_PLACEHOLDER** |

The queue request was enqueued once only. It was polled, never re-enqueued, and `run --once` was never executed. At the time this file was written the request was still `pending` behind a backlog of other identities' requests, with `last_error` showing GitHub's secondary rate limit on content creation. See section 8 for the honest status.

## 5. Files in the delivery project

```
.github/workflows/backend-ci.yml                     the pipeline
backend/app/{__init__,config,db,models,schemas,cache,main}.py
backend/app/api/{__init__,routes}.py
backend/alembic.ini
backend/alembic/env.py
backend/alembic/script.py.mako
backend/alembic/versions/20240101_0001_create_membership_spaces.py
backend/tests/{conftest,test_healthz,test_spaces}.py
backend/scripts/{check_services,check_coverage,inject_ruff_violation,inject_coverage_drop}.py
backend/scripts/run_local_ci.sh
backend/{requirements.txt,pyproject.toml,pytest.ini}
README.md
REQUIREMENT.md
docs/evidence/*.log + AC-CHECKLIST.md
.gitignore
```

34 files, 65,357 bytes. `.venv/` and generated `coverage.xml` / `report.xml` are excluded by `.gitignore`; `docs/evidence/*.log` are deliberately tracked because they are the delivery evidence.

## 6. Evidence file list

| File | Contents |
| --- | --- |
| `docs/evidence/local-ci-pass.log` | The full green run: six steps with their exit codes, end-to-end EXIT 0 |
| `docs/evidence/ac2-lint-fails-on-ruff-violation.log` | AC2 negative control: inject → `ruff check` EXIT 1 with F401/F841 → restore → EXIT 0 |
| `docs/evidence/ac3-test-fails-on-low-coverage.log` | AC3 negative control: green → inject uncovered module → pytest still green but gate EXIT 1 at 26.79% → restore → gate EXIT 0 at 93.75% |
| `docs/evidence/workflow-pins-and-permissions.log` | AC4: every `uses:` line with its SHA length, the permissions block, the trigger/concurrency/service/retention settings |
| `docs/evidence/workflow-yaml-validation.log` | YAML parse output: top-level keys, triggers, permissions, concurrency, env, both jobs, both service images with health checks, every uses step |
| `docs/evidence/ticket-requirement-check.log` | 22 assertions mapping the ticket scope onto the workflow file, 0 failures |
| `docs/evidence/ac-states.log` | Machine-readable AC × expected × measured × evidence table |
| `docs/evidence/AC-CHECKLIST.md` | Per-AC entry → operation → expected → measured → evidence narrative |

## 7. Security hygiene

| Check | Result |
| --- | --- |
| `cph_` platform key in the tree | 0 hits (the platform key is never written to any file) |
| `gho_` / `ghp_` token in the tree | 0 hits |
| `Authorization: Bearer` in the tree | 0 hits |
| Middleware password in the tree | 0 hits (verified by scanning every file for the literal) |
| Real enterprise or personal data | none; fixtures use invented names only |
| Client name in deliverables | absent |
| Local `localhost` / loopback address / bare IP in the delivery text | 0 hits (delivery-lint EXIT 0) |
| 40-character commit SHA in the delivery text | 0 hits; SHAs live only in the workflow file (as AC4 requires) and the text says "40 character commit identifier" |

Note on the workflow's own `DATABASE_URL`: it necessarily contains a loopback host and a CI-only container password, because a service container is only reachable on the runner's own loopback interface. That string lives in the workflow file and is quoted in the delivery text only descriptively; the delivery text does not reproduce the literal URL, so `delivery-lint` reports no risk. The credential is an ephemeral container password, not a secret of any deployed environment.

## 8. Known gaps and risks (read this before submitting)

1. **No hosted run link.** The repository had not been created when this text was finalised, so AC1 is evidenced by a complete local run of the identical step sequence plus a validated workflow file rather than by a hosted run URL. The delivery text says this explicitly and does not claim a run link. If the queue completes before submission, re-check whether the Actions run can be captured and, if so, add the run URL; if not, the text as written stands.

2. **Service containers were not started as containers on this host.** The Docker Hub registry is unreachable from this host (its DNS answer resolves to an unrelated address and connections time out), so `pgvector/pgvector:pg16` and `redis:7` could not be pulled. The equivalent was a real PostgreSQL 16.16 + pgvector 0.8.7 server and a real Redis server, and every other step is the exact command the runner executes. This limitation is stated in the delivery text rather than hidden.

3. **Repository push is still queued.** `rq-mxlykcnt-gnx23q` is `pending` at `attempts=5`; the queue is serial and has a backlog from other identities. GitHub also temporarily rate limited content creation on this account. The lead was notified; no re-enqueue was attempted.

4. **`ruff format --check` does not fail on the AC2 injection.** Only `ruff check` fires (F401/F841). This is by design: `ruff check` is the first lint command, so the job fails there. If a reviewer prefers the format step to also be exercised as a negative control, that would need a separate injection case; the AC only asks that the lint job fail, which it provably does.

5. **The sample backend is intentionally minimal.** It exists to prove the pipeline; it is not a full member-space implementation. Integration points (CRM member model, auth/permission layer, vector search) are stubbed and documented in the README's integration-points section, as the ticket's dependency note allows.
