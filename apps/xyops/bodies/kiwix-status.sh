#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Read-only report: is a Wikipedia download running, which ZIM files are on disk, is the kiwix container up.
if pgrep -a aria2c >/dev/null; then echo "download running (event: Wikipedia - download):"; pgrep -a aria2c | cut -c1-160; else echo "no download running"; fi
echo; ls -lh /root/apps/kiwix/data/*.zim* 2>/dev/null | awk '{print "  " $5 "  " $9}'
echo; docker ps --filter name=kiwix --format '  kiwix container: {''{.Status}}'
