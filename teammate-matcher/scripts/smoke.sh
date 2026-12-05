#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8080}"
TMP_FILE="$(mktemp)"
trap 'rm -f "$TMP_FILE"' EXIT

checks=0

check() {
  local method="$1"
  local path="$2"
  local expected="$3"
  shift 3

  local code
  code="$(curl -sS -o "$TMP_FILE" -w '%{http_code}' -X "$method" "$BASE_URL$path" "$@")"

  if [[ "$code" != "$expected" ]]; then
    echo "FAIL  $method $path -> $code (expected $expected)"
    cat "$TMP_FILE"
    echo
    exit 1
  fi

  echo "ok    $method $path -> $code"
  checks=$((checks + 1))
}

echo "Smoke test against $BASE_URL"
check GET /api/health 200

LOGIN_RESPONSE="$(curl -sS -X POST "$BASE_URL/api/auth/login" \
  -H 'content-type: application/json' \
  -d '{"identifier":"demo@otc.dev","password":"demo1234"}')"

TOKEN="$(printf '%s' "$LOGIN_RESPONSE" | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')"
if [[ -z "$TOKEN" ]]; then
  echo "FAIL  demo login returned no token"
  exit 1
fi
echo "ok    POST /api/auth/login (demo@otc.dev by email)"
checks=$((checks + 1))

AUTH=(-H "Authorization: Bearer $TOKEN")

check GET /api/auth/me 200 "${AUTH[@]}"
check GET /api/skills 200 "${AUTH[@]}"
check GET /api/projects 200 "${AUTH[@]}"
check GET /api/projects/mine 200 "${AUTH[@]}"
check GET /api/projects/201 200 "${AUTH[@]}"
check GET /api/matches/recommended 200 "${AUTH[@]}"
check GET /api/applications/mine 200 "${AUTH[@]}"
check GET /api/skill-categories 200 "${AUTH[@]}"

ADMIN_RESPONSE="$(curl -sS -X POST "$BASE_URL/api/auth/login" \
  -H 'content-type: application/json' \
  -d '{"identifier":"admin","password":"admin1234"}')"
ADMIN_TOKEN="$(printf '%s' "$ADMIN_RESPONSE" | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')"
if [[ -z "$ADMIN_TOKEN" ]]; then
  echo "FAIL  admin login returned no token"
  exit 1
fi
echo "ok    POST /api/auth/login (admin by username)"
checks=$((checks + 1))
check GET /api/admin/users 200 -H "Authorization: Bearer $ADMIN_TOKEN"

check GET /api/docs 200
check GET /docs 302

echo
echo "Smoke test passed: $checks checks."
