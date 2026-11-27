#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Read-only report: apt packages that can be upgraded (container images are handled by "Stack updates").
apt-get -s upgrade 2>/dev/null | grep -E '^Inst' | awk '{print "  " $2 "  " $3 " -> " $4}' | head -40 || true
echo; echo "$(apt-get -s upgrade 2>/dev/null | grep -c '^Inst') packages can be upgraded (apt)"
