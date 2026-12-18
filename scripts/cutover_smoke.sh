#!/bin/sh
# Smoke-test a running site after the cutover (or after any deploy). Read-only unless --signup is given.
#
#   scripts/cutover_smoke.sh https://aptoraprep.com
#   scripts/cutover_smoke.sh https://aptoraprep.com --signup you+cutover@yourdomain.com
#   scripts/cutover_smoke.sh https://aptoraprep.com --xff-probe
#   scripts/cutover_smoke.sh https://aptoraprep.com --signups closed
#
# --signup EMAIL   also joins the waitlist with EMAIL (a real row: delete it in /admin afterwards).
# --xff-probe      sends one failed ops sign-in with a forged "X-Forwarded-For: 1.2.3.4". The audit log
#                  must record your real IP, not 1.2.3.4 (see docs/cutover-runbook.md, "Proxy check").
# --signups closed|open   checks the app sign-up switch (ops "New sign-ups"). It posts an empty sign-up,
#                  which never creates an account: closed must answer "paused", open must answer 400.
set -u

BASE=${1:?usage: $0 BASE_URL [--signup EMAIL] [--xff-probe] [--signups closed|open]}
BASE=${BASE%/}
shift
SIGNUP=""
XFF=0
SIGNUPS=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --signup) SIGNUP=${2:?--signup needs an email}; shift 2 ;;
    --xff-probe) XFF=1; shift ;;
    --signups) SIGNUPS=${2:?--signups needs closed or open}; shift 2
      case "$SIGNUPS" in closed|open) ;; *) echo "--signups needs closed or open" >&2; exit 2 ;; esac ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
done

FAIL=0
OUT=$(mktemp)
JAR=$(mktemp)
trap 'rm -f "$OUT" "$JAR"' EXIT

# POST with a CSRF token, like the app does: auth endpoints check CSRF even when signed out.
csrf_post() {  # csrf_post PATH BODY [extra curl args...]  -> prints the status code, body in $OUT
  path=$1 body=$2; shift 2
  curl -s -o /dev/null -D "$JAR" "$BASE/api/auth/me/"   # read Set-Cookie directly (the cookie is Secure)
  token=$(sed -n 's/^[Ss]et-[Cc]ookie: csrftoken=\([^;]*\).*/\1/p' "$JAR" | tail -1)
  curl -s -o "$OUT" -w '%{http_code}' -X POST -H 'Content-Type: application/json' \
    -H "X-CSRFToken: $token" -H "Cookie: csrftoken=$token" -H "Referer: $BASE/" -H "Origin: $BASE" \
    "$@" --data "$body" "$BASE$path"
}
check() {  # check NAME EXPECTED_STATUS METHOD PATH [BODY]
  name=$1 want=$2 method=$3 path=$4 body=${5:-}
  if [ -n "$body" ]; then
    got=$(curl -s -o "$OUT" -w '%{http_code}' -X "$method" -H 'Content-Type: application/json' \
      --data "$body" "$BASE$path")
  else
    got=$(curl -s -o "$OUT" -w '%{http_code}' -X "$method" "$BASE$path")
  fi
  if [ "$got" = "$want" ]; then
    echo "PASS  $name ($got)"
  else
    echo "FAIL  $name: expected $want, got $got: $(head -c 300 "$OUT")"
    FAIL=1
  fi
}

check "health check" 200 GET /healthz
check "status endpoint" 200 GET /api/status/
if grep -q '"maintenance": *true' "$OUT"; then
  echo "FAIL  site is still in maintenance mode"; FAIL=1
fi
check "home page (waitlist)" 200 GET /
check "Actillion page" 200 GET /actillion
check "Actillion today" 200 GET /api/actillion/today
echo "      today: $(grep -o '"number": *[0-9]*' "$OUT" | head -1)"
check "Actillion leaderboards" 200 GET /api/actillion/leaderboards
check "app sign-in page" 200 GET /login
check "learning API is closed when signed out" 403 GET /api/learning/summary/

if [ -n "$SIGNUP" ]; then
  check "waitlist signup" 200 POST /api/waitlist/ \
    "{\"first_name\": \"Cutover check\", \"email\": \"$SIGNUP\", \"role\": \"student\"}"
fi

if [ "$XFF" = 1 ]; then
  got=$(csrf_post /api/ops/auth/login/ '{"email": "xff-probe@example.invalid", "password": "not-a-password"}' \
    -H 'X-Forwarded-For: 1.2.3.4')
  if grep -q "CSRF" "$OUT"; then
    echo "FAIL  X-Forwarded-For probe was refused by the CSRF check ($got): $(head -c 200 "$OUT")"; FAIL=1
  fi
  echo "INFO  sent the X-Forwarded-For probe. Now run the 'Proxy check' command from the runbook."
fi

if [ -n "$SIGNUPS" ]; then
  got=$(csrf_post /api/auth/signup/ '{}')
  if [ "$SIGNUPS" = closed ] && [ "$got" = 403 ] && grep -q paused "$OUT"; then
    echo "PASS  app sign-ups are closed ($got)"
  elif [ "$SIGNUPS" = open ] && [ "$got" = 400 ]; then
    echo "PASS  app sign-ups are open ($got: the empty form is rejected, nothing created)"
  else
    echo "FAIL  app sign-ups should be $SIGNUPS: got $got: $(head -c 200 "$OUT")"; FAIL=1
  fi
fi

[ "$FAIL" = 0 ] && echo "All checks passed." || echo "Some checks FAILED."
exit "$FAIL"
