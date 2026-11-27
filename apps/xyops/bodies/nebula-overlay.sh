#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Read-only report: the Nebula service, this host's overlay address, and whether the lighthouse and laptop answer.
systemctl status nebula --no-pager 2>/dev/null | sed -n '1,4p'; echo
ip -4 addr show nebula 2>/dev/null | grep inet | sed 's/^/  /'
rc=0
for h in 10.42.0.1 10.42.0.10; do printf '  %-12s ' "$h"; if ping -c 2 -W 2 "$h" >/dev/null 2>&1; then echo reachable; else echo "NO ANSWER"; [ "$h" = 10.42.0.1 ] && rc=1; fi; done
exit $rc   # the lighthouse not answering fails the job
