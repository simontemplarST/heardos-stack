#!/usr/bin/env python3
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
"""Usage: navidrome-lyrics.py [--limit N] [--dry-run]
Reads tracks from Navidrome's DB (read-only), skips tracks with an .lrc next to them or embedded lyrics, asks LRCLIB
(/api/get, then /api/search) and writes <track>.lrc owned like the audio file. Report: cronmaster/data/navidrome-lyrics.json
(misses/instrumentals are remembered so reruns skip them for 30 days)."""
import json, os, shutil, sqlite3, sys, time, urllib.error, urllib.parse, urllib.request
DB = "/opt/heardos/data/navidrome/navidrome.db"; ROOT = "/opt/heardos/media/music"
REPORT = "navidrome-lyrics.json"   # job dir; bucket "Job state" (fetched at start, stored on success)
print('{"xy":1,"files":["navidrome-lyrics.json"]}', flush=True)   # hand the state file back to xyOps (bucket "Job state", stored on success)
if os.environ.get("dry_run") in ("true", "1"): sys.argv.append("--dry-run")
if (os.environ.get("limit") or "0") not in ("", "0"): sys.argv += ["--limit", os.environ["limit"]]
UA = {"User-Agent": "heardos-lyrics/1.0 (+example.com)"}
TOL, PAUSE, RETRY_DAYS = 3.0, 1.0, 30
dry = "--dry-run" in sys.argv
limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None

def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)

def api(path, params):
    url = "https://lrclib.net/api/" + path + "?" + urllib.parse.urlencode(params)
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code in (429, 500, 502, 503, 504) and i < 5: time.sleep(5 * (i + 1)); continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if i < 5: time.sleep(5 * (i + 1)); continue
            raise

def pick(cands, dur):
    ok = [c for c in cands or [] if c and abs((c.get("duration") or 0) - dur) <= TOL]
    ok.sort(key=lambda c: (not c.get("instrumental"), bool(c.get("syncedLyrics")), bool(c.get("plainLyrics"))), reverse=True)
    for c in ok:
        if c.get("syncedLyrics") or c.get("plainLyrics"): return c
    return ok[0] if ok else None   # instrumental-only matches

def find(t):
    artist = t["artist"] or t["album_artist"]
    c = api("get", {"artist_name": artist, "track_name": t["title"], "album_name": t["album"], "duration": round(t["duration"])})
    best = pick([c], t["duration"])
    if best and (best.get("syncedLyrics") or best.get("plainLyrics")): return best
    time.sleep(PAUSE)
    return pick(api("search", {"artist_name": artist, "track_name": t["title"]}), t["duration"]) or best

rep = json.load(open(REPORT)) if os.path.exists(REPORT) else {}
seen = rep.setdefault("tried", {})
db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
rows = [dict(zip(("path", "title", "artist", "album_artist", "album", "duration", "lyrics"), r)) for r in db.execute(
    "select path,title,artist,album_artist,album,duration,lyrics from media_file where missing=0 order by path")]
c = dict(total=len(rows), have=0, embedded=0, skipped_recent=0, synced=0, plain=0, instrumental=0, nomatch=0, error=0)
done = 0
for t in rows:
    audio = os.path.join(ROOT, t["path"]); lrc = os.path.splitext(audio)[0] + ".lrc"
    if os.path.exists(lrc): c["have"] += 1; continue
    if t["lyrics"] not in (None, "", "[]"): c["embedded"] += 1; continue
    prev = seen.get(t["path"])
    if prev and time.time() - prev["at"] < RETRY_DAYS * 86400: c["skipped_recent"] += 1; continue
    if limit is not None and done >= limit: break
    done += 1
    try: m = find(t)
    except Exception as e:
        c["error"] += 1; log("ERROR", t["path"], type(e).__name__); time.sleep(PAUSE); continue
    if not m: c["nomatch"] += 1; seen[t["path"]] = {"at": time.time(), "result": "nomatch"}
    elif m.get("instrumental") and not (m.get("syncedLyrics") or m.get("plainLyrics")):
        c["instrumental"] += 1; seen[t["path"]] = {"at": time.time(), "result": "instrumental"}
    else:
        body = m.get("syncedLyrics") or m.get("plainLyrics"); kind = "synced" if m.get("syncedLyrics") else "plain"
        if not dry and os.path.exists(audio):
            tmp = lrc + ".tmp"; open(tmp, "w", encoding="utf-8").write(body.rstrip("\n") + "\n")
            st = os.stat(audio); os.chown(tmp, st.st_uid, st.st_gid); os.chmod(tmp, 0o664); os.replace(tmp, lrc)
        c[kind] += 1; seen.pop(t["path"], None)
    if done % 100 == 0:
        log("progress", done, json.dumps(c)); rep["last"] = c
        if not dry: json.dump(rep, open(REPORT, "w"))
    time.sleep(PAUSE)
rep["last"] = c; rep["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
if not dry: json.dump(rep, open(REPORT, "w"))
log("done", json.dumps(c))
