# Linux & Nginx Load-Balanced Stack Lab

A multi-container Linux networking and load-balancing lab built with **Docker Compose**, **Nginx**, **Python**, and **Bash** to practice reverse proxying, failover, log analysis, packet diagnostics, and root-cause analysis (RCA).

## Quickstart
```bash
docker compose up -d --build
./scripts/health_check.sh
```

## Verify Load Balancing
Run `curl -s http://localhost:8080` multiple times—responses alternate between `app1` and `app2`.

## Practice Incident Troubleshooting
Follow the 3 simulated failure scenarios (502 Bad Gateway, Port Conflict, 504 Timeout + `tcpdump`/`ss`/`dig` diagnostics) in [`TROUBLESHOOTING_RUNBOOK.md`](./TROUBLESHOOTING_RUNBOOK.md).

## Cleanup
```bash
docker compose down
```
