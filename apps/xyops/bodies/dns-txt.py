#!/usr/bin/env python3
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
"""Create a TXT record in example.com, or replace the existing TXT record of the same kind (v=spf1, v=DMARC1, ...)."""
import json, os, sys, urllib.request
ZONE, TOKEN = os.environ["CF_ZONE_ID"], os.environ["CF_API_TOKEN"]   # Secret Vault "Cloudflare DNS"


def cf(method, path, body=None):
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/zones/" + ZONE + path, method=method,
                               data=json.dumps(body).encode() if body else None,
                               headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0 heardos"})
    with urllib.request.urlopen(r, timeout=30) as x:
        return json.load(x)


fq = lambda n: n if n.endswith(".example.com") or n == "example.com" else n + ".example.com"

name, content = fq(os.environ.get("name", "").strip()), os.environ.get("content", "")
if not content: sys.exit("enter the TXT content")
ex = cf("GET", f"/dns_records?name={name}&type=TXT")["result"]
if any(r["content"].strip('"') == content for r in ex): print(name, "TXT already present"); sys.exit(0)
key = lambda c: c.strip('"').split(";")[0].split("=")[0].strip().lower()   # same kind of record (v=spf1, v=DMARC1, ...)
for r in ex:
    if key(r["content"]) == key(content):
        print(name, "replacing", r["content"][:40], cf("PUT", f"/dns_records/{r['id']}", {"type": "TXT", "name": name, "content": content, "ttl": 300})["success"]); break
else:
    print(name, "created:", cf("POST", "/dns_records", {"type": "TXT", "name": name, "content": content, "ttl": 300})["success"])
