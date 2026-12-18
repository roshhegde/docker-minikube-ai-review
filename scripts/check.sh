#!/usr/bin/env bash
# The checks every change must pass before a pull request.
# CI runs this same script (the "Checks" job), and so does the Claude Code
# Stop hook, so "it passed locally" and "it passed in CI" mean the same thing.
#
# Kept fast (a few seconds) on purpose. Slow or network-bound checks
# (pip-audit, gitleaks, Trivy, CodeQL) stay as separate CI jobs.
#
# Setup once: pip install -r requirements-dev.txt
set -euo pipefail

cd "$(dirname "$0")/.."

# `python -m` uses the ruff and pytest pinned in requirements-dev.txt,
# not whatever other version happens to be first on PATH.
PY="${PYTHON:-python3}"

for mod in ruff pytest; do
  if ! "$PY" -c "import $mod" 2>/dev/null; then
    echo "check.sh: $mod is not installed. Run: pip install -r requirements-dev.txt" >&2
    exit 1
  fi
done

echo "==> ruff check (lint)"
"$PY" -m ruff check .

echo "==> ruff format --check (formatting)"
"$PY" -m ruff format --check .

echo "==> pytest (unit tests)"
"$PY" -m pytest -q

echo "check.sh: all checks passed"
