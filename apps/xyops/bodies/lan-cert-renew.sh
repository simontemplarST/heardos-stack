#!/usr/bin/env bash
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Renews the HeardOS LAN wildcard (step CA) once fewer than 30 days remain, then rewrites Traefik's dynamic TLS file
# (the timestamp changes the content, so Traefik reloads the renewed cert). Exits 0 without renewing while not due.
set -euo pipefail
CRT=/root/runtipi/traefik/tls/heardos-lan.crt; KEY=/root/runtipi/traefik/tls/heardos-lan.key
if /usr/bin/step ca renew --force --expires-in 720h --ca-url https://ca.192-168-10-53.sslip.io \
     --root /root/runtipi/traefik/shared/heardos-lan-root.crt "$CRT" "$KEY"; then
  cat > /root/runtipi/traefik/dynamic/tls-lan.yml <<Y
# HeardOS LAN CA wildcard, renewed by the xyOps event lan-cert-renew - written $(date -u +%FT%TZ)
tls:
  stores:
    default:
      defaultCertificate:
        certFile: /etc/traefik/tls/heardos-lan.crt
        keyFile: /etc/traefik/tls/heardos-lan.key
  certificates:
    - certFile: /etc/traefik/tls/heardos-lan.crt
      keyFile: /etc/traefik/tls/heardos-lan.key
Y
  echo "renewed; Traefik TLS file rewritten"
fi
step certificate inspect --short "$CRT" | grep -E "Valid|Subject" | head -3
