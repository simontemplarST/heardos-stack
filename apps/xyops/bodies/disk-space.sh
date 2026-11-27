#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Read-only report: filesystems, the biggest app data folders and Docker's own usage.
# (Live disk/CPU/memory graphs for this host are on the xyOps Servers page: runtipi.)
df -h -x tmpfs -x devtmpfs -x overlay 2>/dev/null | sed '1!{/^Filesystem/d}'
echo; echo "biggest app data folders:"
du -sh /opt/heardos/data/* /root/runtipi/media/data 2>/dev/null | sort -rh | head -12 | sed 's/^/  /'
echo; docker system df 2>/dev/null
