#!/usr/bin/env python3
"""Blog "git" mode: serve a site that was built elsewhere (a CI job pushes the rendered HTML to a branch).

Polls the Gitea API for the head of BLOG_GIT_BRANCH of BLOG_GIT_REPO; when it moves, downloads that commit's
tar.gz archive, unpacks it next to the live copy and swaps it in, so nginx never serves a half-written site.
The repository must be readable without a token (anonymous read) from this host. Stdlib only.

Env: BLOG_GIT_API (e.g. http://192.168.10.60:3000/api/v1), BLOG_GIT_REPO (owner/name), BLOG_GIT_BRANCH (default public),
OUT (default /site). Prints one line per change; keeps the current site on any error.
"""
import io
import json
import os
import shutil
import sys
import tarfile
import urllib.request
from pathlib import Path

API = os.environ["BLOG_GIT_API"].rstrip("/")
REPO = os.environ["BLOG_GIT_REPO"]
BRANCH = os.environ.get("BLOG_GIT_BRANCH", "public")
OUT = Path(os.environ.get("OUT", "/site"))
STAMP = OUT / ".git-sha"


def get(url: str, limit: int) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "heardos-blog-sync"}), timeout=60) as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise RuntimeError(f"{url}: response larger than {limit} bytes")
    return data


def main() -> int:
    try:
        sha = json.loads(get(f"{API}/repos/{REPO}/branches/{BRANCH}", 1 << 20))["commit"]["id"]
    except Exception as e:  # noqa: BLE001 - network/API trouble: keep serving what we have
        print(f"branch lookup failed, keeping current site: {e}", file=sys.stderr)
        return 1
    if STAMP.exists() and STAMP.read_text().strip() == sha and (OUT / "current" / "index.html").exists():
        return 0
    try:
        blob = get(f"{API}/repos/{REPO}/archive/{sha}.tar.gz", 512 << 20)
        tmp = OUT / ".new"
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir()
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
            tar.extractall(tmp, filter="data")
        tops = [p for p in tmp.iterdir()]
        root = tops[0] if len(tops) == 1 and tops[0].is_dir() else tmp   # Gitea wraps the tree in "<repo>/"
        if not (root / "index.html").exists():
            raise RuntimeError("archive has no index.html")
        shutil.rmtree(root / ".git", ignore_errors=True)
    except Exception as e:  # noqa: BLE001
        print(f"download of {sha[:12]} failed, keeping current site: {e}", file=sys.stderr)
        return 1
    cur, old = OUT / "current", OUT / ".old"
    shutil.rmtree(old, ignore_errors=True)
    if cur.exists():
        cur.rename(old)
    root.rename(cur)
    shutil.rmtree(old, ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)
    STAMP.write_text(sha + "\n")
    print(f"site updated to {sha[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
