#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Read-only report: OpenCloud version, status endpoint, containers and the error count of the last 24 h.
docker exec opencloud opencloud version 2>/dev/null | head -3; curl -s http://127.0.0.1:9201/status.php; echo
docker ps -a --filter name=opencloud --format 'table {''{.Names}}\t{''{.Status}}'
docker logs --since 24h opencloud 2>&1 | grep -c '"level":"error"' | sed 's/^/errors in the last 24 h: /'
