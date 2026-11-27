#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Read-only report: the LAN wildcard certificate and how the public sites answer from here.
step certificate inspect --short /root/runtipi/traefik/tls/heardos-lan.crt 2>/dev/null \
  || openssl x509 -in /root/runtipi/traefik/tls/heardos-lan.crt -noout -subject -dates
echo; echo "public sites (from here):"
for h in auth photos glance; do printf '  %-8s ' "$h"; curl -s -o /dev/null -m 8 -w '%{http_code} %{ssl_verify_result}\n' "https://$h.example.com/" || echo "unreachable"; done
