#!/usr/bin/env python3
"""xy.py — tiny xyOps API client for the 2026-11-27 script move (runs on CT 109 as root).
usage: xy.py API_NAME [JSON-or-@file]   -> POST /api/app/API_NAME/v1 (GET when no body). Key: /root/.xyops-api-key. Prints JSON."""
import json, subprocess, sys, urllib.request
ip = subprocess.run(["docker", "inspect", "xyops", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}"],
                    capture_output=True, text=True).stdout.split()[0]
key = open("/root/.xyops-api-key").read().strip()
def call(name, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request((f"http://{ip}:5522/api/app/{name}" if "/" in name else f"http://{ip}:5522/api/app/{name}/v1"), data=data,
                                 headers={"X-API-Key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=900) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {"code": e.code, "description": e.read().decode()[:500]}
def secret(title):
    """Decrypted variables of a Secret Vault entry, by title (admin key; each read is logged by xyOps as secret_access)."""
    sid = next(x["id"] for x in call("get_secrets")["rows"] if x["title"] == title)
    return {f["name"]: f["value"] for f in call("decrypt_secret", {"id": sid})["fields"]}


if __name__ == "__main__":
    body = None
    if len(sys.argv) > 2:
        a = sys.argv[2]; body = json.load(open(a[1:])) if a.startswith("@") else json.loads(a)
    print(json.dumps(call(sys.argv[1], body), indent=1))
