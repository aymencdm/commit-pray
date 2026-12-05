#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8080}"

echo "Smoke test (Phase 0 stub) against ${BASE_URL}"
curl -fsS "${BASE_URL}/api/health"
echo
echo "Full smoke test is implemented in Phase 5."
