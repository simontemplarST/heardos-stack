#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Read-only report: every container, then the ones that are not running.
docker ps -a --format 'table {''{.Names}}\t{''{.Status}}\t{''{.Image}}' | sort -k1,1 | sed '1!{/^NAMES/d}'
echo; echo "not running:"
docker ps -a --filter status=exited --filter status=dead --filter status=restarting --format '  {''{.Names}}  {''{.Status}}' | grep . || echo "  (none)"
