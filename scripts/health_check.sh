#!/usr/bin/env bash
set -euo pipefail

URL="${1:-http://localhost:8080}"
TIMEOUT=3

echo "=== Linux & Nginx Stack Health Check ($(date -u '+%Y-%m-%d %H:%M:%S UTC')) ==="

# 1. Check local listening socket on port 8080
if command -v ss >/dev/null 2>&1; then
    if ss -tln | grep -q ':8080 '; then
        echo "[OK] Port 8080 is listening"
    else
        echo "[FAIL] Nothing listening on port 8080"
        exit 1
    fi
fi

# 2. Check Nginx endpoint
HTTP_CODE=$(curl -s -o /tmp/lb_resp.json -w "%{http_code}" --max-time "$TIMEOUT" "$URL" || echo "000")
if [ "$HTTP_CODE" -eq 200 ]; then
    echo "[OK] HTTP $HTTP_CODE from $URL -> $(cat /tmp/lb_resp.json)"
else
    echo "[ALERT] Unhealthy HTTP status $HTTP_CODE from $URL"
    echo "--- Recent Nginx Error Logs ---"
    docker logs --tail 15 nginx-lb 2>&1 || true
    exit 2
fi

# 3. Verify round-robin distribution across 4 requests
echo "--- Load Balancing Distribution Check (4 requests) ---"
for i in 1 2 3 4; do
    RESP=$(curl -s --max-time "$TIMEOUT" "$URL")
    echo "Req $i: $RESP"
done
