#!/usr/bin/env python3
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
"""Delete the A record(s) of NAME.example.com (field 'name', space separated). By default only records pointing
at the lighthouse are deleted; tick 'any target' to delete every A record of the name (e.g. a dangling host)."""
import json, os, sys, urllib.request
ZONE, TOKEN = os.environ["CF_ZONE_ID"], os.environ["CF_API_TOKEN"]   # Secret Vault "Cloudflare DNS"


def cf(method, path, body=None):
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/zones/" + ZONE + path, method=method,
                               data=json.dumps(body).encode() if body else None,
                               headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0 heardos"})
    with urllib.request.urlopen(r, timeout=30) as x:
        return json.load(x)


fq = lambda n: n if n.endswith(".example.com") or n == "example.com" else n + ".example.com"

if os.environ.get("confirm") not in ("true", "1"): sys.exit("Not confirmed: tick \"I'm sure\" and run again.")
names = os.environ.get("name", "").split()
if not names: sys.exit("enter at least one name")
only_lighthouse = os.environ.get("any_target") not in ("true", "1")
LH = cf("GET", "/dns_records?name=books.example.com&type=A")["result"][0]["content"]
for n in names:
    name = fq(n)
    for rec in cf("GET", f"/dns_records?name={name}&type=A")["result"]:
        if only_lighthouse and rec["content"] != LH:
            print(f"{name}: kept A {rec['content']} (not the lighthouse; tick 'any target' to delete it)"); continue
        print(f"{name}: delete A {rec['content']}", cf("DELETE", f"/dns_records/{rec['id']}")["success"])
    print(name, "remaining:", [(r["type"], r["content"]) for r in cf("GET", f"/dns_records?name={name}")["result"]])
