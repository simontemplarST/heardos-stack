#!/usr/bin/env python3
"""xy-test.py 'Event title' [JSON params] — run an xyOps event now (waits), print result + log tail."""
import json, subprocess, sys
sys.path.insert(0, "/root"); from xy import call
title = sys.argv[1]; params = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
ev = None if title.startswith("job:") else next(e for e in call("get_events")["rows"] if e["title"] == title)
import time
if title.startswith("job:"): jid = title[4:]
else:
    r = call("run_event", {"id": ev["id"], "params": params}); jid = r.get("id") or r.get("ids", [None])[0]
while True:   # /wait drops after ~30 s, so poll
    j = call(f"get_job/v1?id={jid}").get("job", {})
    if j.get("completed"): break
    time.sleep(3)
key = open("/root/.xyops-api-key").read().strip()
log = subprocess.run(["curl", "-s", "-H", f"X-API-Key: {key}", f"http://xyops:5522/api/app/get_job_log/v1?id={j.get('id')}"], capture_output=True, text=True).stdout
tail = [l for l in log.splitlines() if l.strip()][-int(sys.argv[3]) if len(sys.argv) > 3 else -8:]
print(f"=== {title} {params} -> code={j.get('code')} server={j.get('server')} {str(j.get('description') or '')[:160]}")
print("    data:", json.dumps(j.get("data") or {})[:200], "files:", [f.get("filename") for f in j.get("files") or []], "tags:", j.get("tags"))
for l in tail: print("   |", l[:220])
