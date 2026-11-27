#!/usr/bin/env python3
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
"""paperless-gpt: counts of its tags, plus the latest 'count' documents it processed."""
import json, os, subprocess, urllib.request
tok = subprocess.check_output(["docker", "exec", "paperless-gpt", "printenv", "PAPERLESS_API_TOKEN"]).decode().strip()
ip = subprocess.check_output(["docker", "inspect", "paperless-webserver", "--format", "{" "{.NetworkSettings.Networks.proxy.IPAddress}}"]).decode().strip()
B, H = f"http://{ip}:8000/api", {"Host": "paperless-webserver", "Authorization": "Token " + tok, "Accept": "application/json; version=9"}
get = lambda p: json.load(urllib.request.urlopen(urllib.request.Request(B + p, headers=H), timeout=60))
tags = {t["name"]: t["id"] for t in get("/tags/?page_size=500")["results"]}
counts = {n: get(f"/documents/?tags__id__all={tags[n]}&page_size=1")["count"] for n in ("paperless-gpt-auto", "paperless-gpt-auto-complete", "paperless-gpt-failed")}
print(json.dumps(counts))
print(json.dumps({"xy": 1, "data": counts}))
n = int(os.environ.get("count") or 0)
if n:
    corr = {c["id"]: c["name"] for c in get("/correspondents/?page_size=500")["results"]}
    dt = {d["id"]: d["name"] for d in get("/document_types/?page_size=500")["results"]}; tn = {v: k for k, v in tags.items()}
    for d in get(f"/documents/?tags__id__all={tags['paperless-gpt-auto-complete']}&ordering=-modified&page_size={n}")["results"]:
        print("-", d["title"][:60], "|", corr.get(d["correspondent"]), "|", dt.get(d["document_type"]), "|", d["created"], "|",
              [tn.get(t, "#%s" % t) for t in d["tags"] if not tn.get(t, "").startswith("paperless-gpt")][:5])
