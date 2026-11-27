#!/usr/bin/env python3
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
"""Create or update unproxied A records NAME.example.com (field 'name', space separated) pointing at the
lighthouse (same address as books.example.com) or at the 'ip' field (e.g. another Beacon edge)."""
import json, os, sys, urllib.request
ZONE, TOKEN = os.environ["CF_ZONE_ID"], os.environ["CF_API_TOKEN"]   # Secret Vault "Cloudflare DNS"


def cf(method, path, body=None):
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/zones/" + ZONE + path, method=method,
                               data=json.dumps(body).encode() if body else None,
                               headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0 heardos"})
    with urllib.request.urlopen(r, timeout=30) as x:
        return json.load(x)


fq = lambda n: n if n.endswith(".example.com") or n == "example.com" else n + ".example.com"

import ipaddress
names = os.environ.get("name", "").split()
if not names: sys.exit("enter at least one name")
comment = os.environ.get("comment") or "heardos (Authentik-gated)"
ip = str(ipaddress.IPv4Address(os.environ["ip"])) if os.environ.get("ip") else cf("GET", "/dns_records?name=books.example.com&type=A")["result"][0]["content"]
for h in names:
    name = fq(h)
    existing = cf("GET", f"/dns_records?name={name}&type=A")["result"]
    body = {"type": "A", "name": name, "content": ip, "ttl": 300, "proxied": False, "comment": comment}
    if existing:
        cf("PUT", f"/dns_records/{existing[0]['id']}", body); print(f"updated {name} -> {ip}")
    else:
        cf("POST", "/dns_records", body); print(f"created {name} -> {ip}")
