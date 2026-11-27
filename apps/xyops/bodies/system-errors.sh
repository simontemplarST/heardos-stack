#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Read-only report: the last 40 error-level journal lines on the host.
journalctl -p err -n 40 --no-pager -o short 2>/dev/null
