#!/bin/sh
# Smoke-test a running site after the cutover (or after any deploy). Read-only unless --signup is given.
#
#   scripts/cutover_smoke.sh https://aptoraprep.com
#   scripts/cutover_smoke.sh https://aptoraprep.com --signup you+cutover@yourdomain.com
#   scripts/cutover_smoke.sh https://aptoraprep.com --xff-probe
#
# --signup EMAIL   also joins the waitlist with EMAIL (a real row: delete it in /admin afterwards).
# --xff-probe      sends one failed ops sign-in with a forged "X-Forwarded-For: 1.2.3.4". The audit log
#                  must record your real IP, not 1.2.3.4 (see docs/cutover-runbook.md, "Proxy check").
set -u

BASE=${1:?usage: $0 BASE_URL [--signup EMAIL] [--xff-probe]}
BASE=${BASE%/}
shift
SIGNUP=""
XFF=0
while [ "$#" -gt 0 ]; do
  case "$1" in
    --signup) SIGNUP=${2:?--signup needs an email}; shift 2 ;;
    --xff-probe) XFF=1; shift ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
done

FAIL=0
check() {  # check NAME EXPECTED_STATUS METHOD PATH [BODY]
  name=$1 want=$2 method=$3 path=$4 body=${5:-}
  if [ -n "$body" ]; then
    got=$(curl -s -o /tmp/aptora-smoke.out -w '%{http_code}' -X "$method" -H 'Content-Type: application/json' \
      --data "$body" "$BASE$path")
  else
    got=$(curl -s -o /tmp/aptora-smoke.out -w '%{http_code}' -X "$method" "$BASE$path")
  fi
  if [ "$got" = "$want" ]; then
    echo "PASS  $name ($got)"
  else
    echo "FAIL  $name: expected $want, got $got: $(head -c 300 /tmp/aptora-smoke.out)"
    FAIL=1
  fi
}

check "health check" 200 GET /healthz
check "status endpoint" 200 GET /api/status/
if grep -q '"maintenance": *true' /tmp/aptora-smoke.out; then
  echo "FAIL  site is still in maintenance mode"; FAIL=1
fi
check "home page (waitlist)" 200 GET /
check "Actillion page" 200 GET /actillion
check "Actillion today" 200 GET /api/actillion/today
echo "      today: $(grep -o '"number": *[0-9]*' /tmp/aptora-smoke.out | head -1)"
check "Actillion leaderboards" 200 GET /api/actillion/leaderboards
check "app sign-in page" 200 GET /login
check "learning API is closed when signed out" 403 GET /api/learning/summary/

if [ -n "$SIGNUP" ]; then
  check "waitlist signup" 200 POST /api/waitlist/ \
    "{\"first_name\": \"Cutover check\", \"email\": \"$SIGNUP\", \"role\": \"student\"}"
fi

if [ "$XFF" = 1 ]; then
  curl -s -o /dev/null -H 'Content-Type: application/json' -H 'X-Forwarded-For: 1.2.3.4' \
    --data '{"email": "xff-probe@example.invalid", "password": "not-a-password"}' "$BASE/api/ops/auth/login/"
  echo "INFO  sent the X-Forwarded-For probe. Now run the 'Proxy check' command from the runbook."
fi

rm -f /tmp/aptora-smoke.out
[ "$FAIL" = 0 ] && echo "All checks passed." || echo "Some checks FAILED."
exit "$FAIL"
