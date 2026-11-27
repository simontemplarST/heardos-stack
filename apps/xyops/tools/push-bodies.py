#!/usr/bin/env python3
"""push-bodies.py [TITLE...] — (re)write the script body of xyOps events from build/bodies (runs ON CT 109).
Only params.script changes; everything else on the event stays as it is in xyOps. No args = every mapped event."""
import json, os, sys
sys.path.insert(0, "/root"); from xy import call
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "bodies")
MAP = {"hortusfox-cron": "hortusfox-cron.sh",
       "Calendar feed sync": "calendar-feed-sync.py",
       "lan-cert-renew": "lan-cert-renew.sh",
       "Stack updates": "stack-updates.py",
       "Certificates": "certificates.sh",
       "Containers overview": "containers-overview.sh",
       "Disk space": "disk-space.sh",
       "Documents (OpenCloud) status": "opencloud-status.sh",
       "Nebula overlay": "nebula-overlay.sh",
       "Pending OS updates": "os-updates.sh",
       "Recent system errors": "system-errors.sh",
       "Wikipedia download status": "kiwix-status.sh",
       "Verify the Wikipedia file": "kiwix-verify.sh",
       "Reboot the apps host": "reboot-host.sh",
       "Remove unused docker data": "docker-prune.sh",
       "Restart Traefik (the web front door)": "traefik-restart.sh",
       "paperless-gpt status": "pgpt-status.py",
       "Container control": "container-control.sh",
       "Refresh container list": "container-list-refresh.sh",
       "DNS - add a name": "dns-add.py",
       "DNS - delete a name": "dns-delete.py",
       "DNS - repoint every A record": "dns-repoint.py",
       "DNS - set a TXT record": "dns-txt.py",
       "Music: fetch lyrics": "navidrome-lyrics.py"}
evs = {e["title"]: e for e in call("get_events")["rows"]}
for title in (sys.argv[1:] or MAP):
    body = open(os.path.join(B, MAP[title])).read()
    if "{{" in body: sys.exit(f"{title}: body contains {{{{ (xyOps would expand it)")
    e = evs[title]
    if e["params"].get("script") == body: print("same", title); continue
    r = call("update_event", {"id": e["id"], "params": dict(e["params"], script=body)})
    print("ok  " if r.get("code") == 0 else f"FAIL {r}", title)
