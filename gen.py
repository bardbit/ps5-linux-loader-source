#!/usr/bin/env python3
"""Writes repo.json, a Payload Manager source that follows the Linux loader build
attached to abrocoma/PS5-CachyOS releases. The file itself is never copied: the
entry links to the author's release asset and carries its sha256."""
import json
import os
import re
import sys
import urllib.request

UPSTREAM = "abrocoma/PS5-CachyOS"
ASSET = re.compile(r"^ps5-linux-loader-([0-9A-Za-z._]+)\.elf$")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "repo.json")


def releases():
    req = urllib.request.Request(
        f"https://api.github.com/repos/{UPSTREAM}/releases?per_page=100",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "loader-source"},
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def loader_assets(rels):
    """One row per release that carries a loader build, newest release first."""
    rows = []
    for rel in rels:
        if rel.get("draft") or rel.get("prerelease"):
            continue
        for a in rel.get("assets", []):
            m = ASSET.match(a["name"])
            digest = a.get("digest") or ""
            if m and digest.startswith("sha256:") and a.get("state") == "uploaded":
                rows.append({
                    "build": m.group(1),
                    "name": a["name"],
                    "url": a["browser_download_url"],
                    "sha256": digest[7:].lower(),
                    "size": a["size"],
                    "published": rel["published_at"],
                    "tag": rel["tag_name"],
                })
    rows.sort(key=lambda r: r["published"], reverse=True)
    return rows


def build(rows):
    if not rows:
        raise SystemExit("no release with a ps5-linux-loader-*.elf asset and a sha256 digest")
    new = rows[0]
    # The same build is attached to several image releases. Date it by the first
    # release that carried these exact bytes, so a new image alone is no update.
    first = min(r["published"] for r in rows if r["sha256"] == new["sha256"])
    return {
        "name": "PS5 Linux loader (CachyOS build)",
        "payloads": [{
            "id": "ps5-linux-loader-cachyos",
            "name": "ps5-linux-loader (CachyOS build)",
            "filename": new["name"],
            "url": new["url"],
            "description": "Official ps5-linux-loader built from main by the PS5-CachyOS author "
                           "(firmware 3.00-13.60). Taken from release " + new["tag"] + ".",
            "version": new["build"],
            "last_update": first[:10],
            "category": "Loaders",
            "checksum": new["sha256"],
            "author": "ps5-linux team, build by abrocoma",
            "details_url": f"https://raw.githubusercontent.com/{UPSTREAM}/main/README.md",
            "source": f"https://github.com/{UPSTREAM}/releases",
        }],
    }


def main():
    doc = build(loader_assets(releases()))
    text = json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    old = open(OUT).read() if os.path.exists(OUT) else ""
    if "--check" in sys.argv:
        print(text, end="")
        return
    if text != old:
        with open(OUT, "w") as f:
            f.write(text)
        print("repo.json updated:", doc["payloads"][0]["version"], doc["payloads"][0]["checksum"][:16])
    else:
        print("repo.json unchanged:", doc["payloads"][0]["version"])


if __name__ == "__main__":
    main()
