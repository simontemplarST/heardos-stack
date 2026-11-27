#!/usr/bin/env python3
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
"""Repoint IN PLACE every example.com A record whose content is old_ip to new_ip (never deletes: the LAN resolver
caches NXDOMAIN for 30 min). Preview unless 'apply' and 'I'm sure' are both ticked."""
import json, os, sys, urllib.request
ZONE, TOKEN = os.environ["CF_ZONE_ID"], os.environ["CF_API_TOKEN"]   # Secret Vault "Cloudflare DNS"


def cf(method, path, body=None):
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/zones/" + ZONE + path, method=method,
                               data=json.dumps(body).encode() if body else None,
                               headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0 heardos"})
    with urllib.request.urlopen(r, timeout=30) as x:
        return json.load(x)


fq = lambda n: n if n.endswith(".example.com") or n == "example.com" else n + ".example.com"

old, new, apply = os.environ.get("old_ip", "").strip(), os.environ.get("new_ip", "").strip(), os.environ.get("apply") in ("true", "1")
if not old or not new: sys.exit("enter both the old and the new address")
if apply and os.environ.get("confirm") not in ("true", "1"): sys.exit("Not confirmed: tick \"I'm sure\" to apply.")
recs = cf("GET", f"/dns_records?type=A&content={old}&per_page=500")["result"]
for r in sorted(recs, key=lambda r: r["name"]):
    if apply:
        ok = cf("PATCH", f"/dns_records/{r['id']}", {"content": new})["success"]
        print(f"{r['name']}: {old} -> {new} {'ok' if ok else 'FAILED'}")
    else:
        print(f"would repoint {r['name']} ({old} -> {new})")
print(f"{len(recs)} record(s){'' if apply else ' (preview: tick apply + I am sure to change them)'}")
