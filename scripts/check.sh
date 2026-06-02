#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

mkdir -p docs/reports

echo "=== pytest ==="
pytest -v --cov=gateway --cov-report=term-missing --cov-report=html:docs/reports/coverage 2>&1 | tee docs/reports/pytest.log

echo ""
echo "=== bandit (SAST) ==="
bandit -r gateway services -c pyproject.toml -f txt -o docs/reports/bandit.txt || true
cat docs/reports/bandit.txt

echo ""
echo "=== pip-audit (SCA) ==="
pip-audit -r requirements.txt --cache-dir .pip-audit-cache 2>&1 | tee docs/reports/pip-audit.txt || true

echo ""
echo "Reports saved to docs/reports/"
