#!/usr/bin/env python3
"""Ask Bing and other IndexNow search engines to recrawl changed pages.

Usage:
  python3 tools/indexnow_ping.py --all            # every URL in sitemap.xml
  python3 tools/indexnow_ping.py FILE [FILE ...]   # only these site files

The key file at the site root proves the site owns the key. Runs in GitHub
Actions after each push (see .github/workflows/indexnow.yml).
"""
import json
import re
import sys
import urllib.request

HOST = "buzzriding.github.io"
KEY = "fd08f6baeb4d0efac616a2464e503953"
BASE = f"https://{HOST}/"


def urls_from_files(files):
    out = []
    for f in files:
        f = f.strip()
        if not f.endswith(".html") or f.startswith(("kit/", ".")) or f == "post-template.html":
            continue
        out.append(BASE if f == "index.html" else BASE + f)
    return out


def main():
    args = sys.argv[1:]
    if not args:
        print("indexnow: nothing to ping.")
        return
    if args == ["--all"]:
        urls = re.findall(r"<loc>([^<]+)</loc>", open("sitemap.xml", encoding="utf-8").read())
    else:
        urls = urls_from_files(args)
    urls = sorted(set(urls))[:10000]
    if not urls:
        print("indexnow: no public pages changed.")
        return
    body = json.dumps({
        "host": HOST,
        "key": KEY,
        "keyLocation": f"{BASE}{KEY}.txt",
        "urlList": urls,
    }).encode()
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=body,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"indexnow: sent {len(urls)} URL(s), HTTP {r.status}.")


if __name__ == "__main__":
    main()
