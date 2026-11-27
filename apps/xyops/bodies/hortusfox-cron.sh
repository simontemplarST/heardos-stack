#!/bin/sh
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# HortusFox cron endpoints (recurring tasks, reminders). The cron password comes from the Secret Vault
# ("HortusFox cron" -> HORTUS_CRON_PW); the endpoints are the "endpoints" field (space separated).
set -u
rc=0
for ep in ${endpoints:-tasks/recurring calendar/reminder}; do
  if docker exec hortusfox curl -fsS -m 60 -X POST -d "cronpw=$HORTUS_CRON_PW" "http://127.0.0.1/cronjob/$ep" >/dev/null; then echo "ok: $ep"
  else echo "hortusfox cron $ep failed"; rc=1; fi
done
exit $rc
