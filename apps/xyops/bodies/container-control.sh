#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Logs / restart / stop / start one container. The menu is the bucket "Hearth containers" (data.containers),
# refreshed every 10 minutes by the event "Refresh container list".
set -u
[ -n "${container:-}" ] || { echo "pick a container"; exit 2; }
docker inspect "$container" >/dev/null 2>&1 || { echo "no such container: $container"; exit 2; }
case "${action:-logs}" in
  logs) docker logs --tail 150 "$container" 2>&1 ;;
  restart|stop|start) docker "$action" "$container" && echo "$action: $container" ;;
  *) echo "unknown action: $action"; exit 2 ;;
esac
