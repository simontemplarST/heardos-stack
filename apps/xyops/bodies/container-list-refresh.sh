#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Writes the current container names into the bucket "Hearth containers" (Store Bucket action, data) so the
# "Container control" menu is always current.
printf '{"xy":1,"data":{"containers":%s,"refreshed":"%s"}}\n' \
  "$(docker ps -a --format '{''{.Names}}' | sort | python3 -c 'import json,sys; print(json.dumps([l.strip() for l in sys.stdin if l.strip()]))')" \
  "$(date -u +%FT%TZ)"
echo "$(docker ps -aq | wc -l) containers listed"
