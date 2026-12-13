#!/usr/bin/env bash
# Run the backend CI pipeline locally against a running PostgreSQL and Redis.
#
# Usage (from the repository root):
#   DATABASE_URL=... REDIS_URL=... APP_ENV=ci COV_MIN=80 \
#     bash backend/scripts/run_local_ci.sh
#
# The script mirrors the steps of .github/workflows/backend-ci.yml one by one
# and prints the exit code of each step, so a local run can be compared
# against a hosted runner run step by step.
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PY="${PYTHON:-python}"

if [ -x "$ROOT/.venv/bin/python" ]; then
  PY="$ROOT/.venv/bin/python"
elif [ -x "$ROOT/.venv/Scripts/python.exe" ]; then
  PY="$ROOT/.venv/Scripts/python.exe"
fi

export APP_ENV="${APP_ENV:-ci}"
export COV_MIN="${COV_MIN:-80}"

FAILED=0

step() {
  local name="$1"; shift
  echo ""
  echo "===== $name ====="
  echo "$ $*"
  "$@"
  local code=$?
  echo "----- exit code: $code -----"
  if [ "$code" -ne 0 ]; then FAILED=1; fi
  return 0
}

step "ruff check backend"        "$PY" -m ruff check "$ROOT/backend"
step "ruff format --check"      "$PY" -m ruff format --check "$ROOT/backend"
step "service container check"  "$PY" "$ROOT/backend/scripts/check_services.py"

echo ""
echo "===== alembic upgrade head ====="
( cd "$ROOT/backend" && "$PY" -m alembic upgrade head )
code=$?
echo "----- exit code: $code -----"
if [ "$code" -ne 0 ]; then FAILED=1; fi

echo ""
echo "===== pytest ====="
( cd "$ROOT/backend" && "$PY" -m pytest -q --cov=app --cov-report=xml --junitxml=report.xml )
code=$?
echo "----- exit code: $code -----"
if [ "$code" -ne 0 ]; then FAILED=1; fi

echo ""
echo "===== coverage gate ====="
( cd "$ROOT/backend" && "$PY" scripts/check_coverage.py coverage.xml )
code=$?
echo "----- exit code: $code -----"
if [ "$code" -ne 0 ]; then FAILED=1; fi

echo ""
if [ "$FAILED" -eq 0 ]; then
  echo "RESULT: all pipeline steps passed"
else
  echo "RESULT: at least one pipeline step failed"
fi
exit "$FAILED"
