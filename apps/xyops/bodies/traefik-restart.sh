#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
[ "${confirm:-false}" = "true" ] || [ "${confirm:-0}" = "1" ] || { echo "Not confirmed: tick \"I'm sure\" and run again."; exit 1; }
# Restarts Traefik (the web front door); every site blips for a few seconds.
docker restart traefik && sleep 3 && docker ps --filter name=traefik
