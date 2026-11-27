#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
[ "${confirm:-false}" = "true" ] || [ "${confirm:-0}" = "1" ] || { echo "Not confirmed: tick \"I'm sure\" and run again."; exit 1; }
# Reboots the CT 109 host in 5 seconds (every app goes down for a few minutes).
systemd-run --on-active=5 systemctl reboot && echo "rebooting in 5 s"
