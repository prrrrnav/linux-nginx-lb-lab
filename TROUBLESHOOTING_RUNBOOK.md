# Troubleshooting & Root-Cause Analysis (RCA) Runbook

## Architecture Overview
Client -> `localhost:8080` -> `nginx-lb` (Nginx Reverse Proxy / Round-Robin Load Balancer) -> `backend-app1:5000` & `backend-app2:5000` (Docker bridge network `lab_net`).

---

## Incident 1: Backend Container Crash (Failover & 502 Bad Gateway)
- **Simulation:**
  - Single-node failure: `docker stop backend-app1`
  - Full outage: `docker stop backend-app1 backend-app2`
- **Symptoms:**
  - Single-node failure: Brief connection error logged in Nginx, then traffic automatically fails over to `app2` (`200 OK`).
  - Full outage: Clients receive `HTTP 502 Bad Gateway`.
- **Diagnostic Commands:**
  1. `docker ps -a` (check container state / `Exited` status)
  2. `curl -i http://localhost:8080/` (confirm HTTP status and headers)
  3. `docker logs --tail 25 nginx-lb` (look for `connect() failed (111: Connection refused)` or `no live upstreams`)
- **Workaround & Resolution:**
  - Restart stopped containers: `docker start backend-app1 backend-app2`
  - Verify recovery: `./scripts/health_check.sh`
- **Root Cause:** Backend process terminated, leaving Nginx with no healthy upstream targets after `max_fails=2`.

---

## Incident 2: Port Conflict on Host (Bind Error)
- **Simulation:** Start another process on port 8080 (e.g., `python3 -m http.server 8080 &`) before `docker compose up -d`.
- **Symptoms:** Docker fails to start `nginx-lb` with `Bind for 0.0.0.0:8080 failed: port is already allocated`.
- **Diagnostic Commands:**
  1. `ss -tulnp | grep :8080` (or `sudo netstat -tulnp | grep :8080`)
  2. Identify the PID and process name holding port `8080`.
- **Resolution:** Stop the conflicting process (`kill <PID>`) or remap the host port in `docker-compose.yml` (`8081:80`).

---

## Incident 3: Upstream Timeout (504 Gateway Timeout) & Packet Capture
- **Simulation:** Hit the intentionally slow endpoint: `curl -i http://localhost:8080/slow` (sleeps 5s, while Nginx `proxy_read_timeout` is 4s).
- **Symptoms:** Client receives `HTTP 504 Gateway Timeout`; Nginx logs `upstream timed out (110: Operation timed out)`.
- **Diagnostic Commands:**
  1. `docker logs --tail 20 nginx-lb` (check `upstream_status=504` and `upstream_time=4.00x`)
  2. `sudo tcpdump -i any port 8080 -nn -c 20` (verify TCP 3-way handshake, HTTP GET, and 4s delay before 504 response)
  3. Internal DNS check inside Nginx container: `docker exec nginx-lb getent hosts app1 app2` (or `dig` on host for external DNS checks)
- **Resolution:** Optimize slow backend handler or increase `proxy_read_timeout` in `nginx/nginx.conf`, then reload with `docker exec nginx-lb nginx -s reload`.
