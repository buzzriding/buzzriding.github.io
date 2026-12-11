#!/usr/bin/env python3
"""Rebuild the "Keep reading" block on every post so no post is orphaned.

Each post links to three others: its first hand-picked related post (if it
had one), then the next posts in the same topic, taken in a fixed circular
order. Every post therefore receives at least two links from other posts in
its topic, which helps search engines find and index it.

The block is wrapped in <!-- br-related:start/end --> markers, so the script
is idempotent and safe to run on every build. Run with --check to only count.
"""
import glob
import html
import re
import sys

ROOT_POSTS = sorted(glob.glob("blog/*.html"))
OLD_BLOCK = re.compile(r'<div class="container"><section class="related">(?:(?!<!--|<footer).)*?</section></div>', re.S)
NEW_BLOCK = re.compile(r"<!-- br-related:start -->.*?<!-- br-related:end -->", re.S)


def meta(path):
    s = open(path, encoding="utf-8").read()
    if re.search(r'<meta name="robots" content="[^"]*noindex', s):
        return None
    h1 = re.search(r"<h1>(.*?)</h1>", s, re.S)
    tag = re.search(r'<span class="post-tag">(.*?)</span>', s)
    rt = re.search(r'<span class="post-read-time">(.*?)</span>', s)
    date = re.search(r'"datePublished":\s*"([0-9-]+)"', s)
    if not h1:
        return None
    tag_txt = html.unescape(tag.group(1)) if tag else "Articles"
    first = None
    block = NEW_BLOCK.search(s) or OLD_BLOCK.search(s)
    if block:
        hrefs = re.findall(r'href="/(blog/[^"]+\.html)"', block.group(0))
        hrefs = [h for h in hrefs if h != path]
        first = hrefs[0] if hrefs else None
    return {
        "title": re.sub(r"<[^>]+>", "", h1.group(1)).strip(),
        "tag": tag_txt,
        "read": rt.group(1) if rt else "",
        "date": date.group(1) if date else "",
        "first": first,
    }


def card(path, m):
    return (
        f'<a href="/{path}" style="display:block;background:#1C2128;border:1px solid rgba(255,255,255,0.05);'
        f'border-radius:10px;padding:24px;text-decoration:none;">'
        f'<p style="font-family:\'Poppins\',sans-serif;font-size:10px;letter-spacing:0.1em;text-transform:uppercase;'
        f'color:#2AADA0;margin:0 0 10px;">{html.escape(m["tag"])}</p>'
        f'<p style="font-family:\'Poppins\',sans-serif;font-size:15px;color:#FAFAF7;line-height:1.35;margin:0 0 10px;">'
        f'{html.escape(m["title"])}</p>'
        f'<p style="font-size:12px;color:#8A8A8A;margin:0;">{html.escape(m["read"] or "Read")} →</p></a>'
    )


def block(cards):
    return (
        '<!-- br-related:start --><div style="width:100%;max-width:1120px;margin:0 auto;padding:0 24px;">'
        '<section class="related" style="padding:0 0 64px;"><h2 style="font-family:\'Poppins\',sans-serif;'
        'font-size:22px;color:#FAFAF7;margin:0 0 28px;">Keep reading</h2>'
        '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px;">'
        + "".join(cards)
        + "</div></section></div><!-- br-related:end -->"
    )


def main():
    check = "--check" in sys.argv
    posts = {}
    for p in ROOT_POSTS:
        m = meta(p)
        if m:
            posts[p] = m
    by_topic = {}
    for p, m in posts.items():
        key = re.sub(r"[^a-z]", "", m["tag"].lower())
        by_topic.setdefault(key, []).append(p)
    changed = 0
    for key, group in by_topic.items():
        group.sort(key=lambda p: (posts[p]["date"], p))
        n = len(group)
        for i, p in enumerate(group):
            picks = []
            first = posts[p]["first"]
            if first in posts and first != p:
                picks.append(first)
            step = 1
            while len(picks) < 3 and step < n:
                cand = group[(i + step) % n]
                if cand not in picks and cand != p:
                    picks.append(cand)
                step += 1
            # small topics: fill from any post
            for cand in posts:
                if len(picks) >= 3:
                    break
                if cand not in picks and cand != p:
                    picks.append(cand)
            new = block([card(c, posts[c]) for c in picks])
            s = open(p, encoding="utf-8").read()
            if NEW_BLOCK.search(s):
                out = NEW_BLOCK.sub(lambda _: new, s, count=1)
            elif OLD_BLOCK.search(s):
                out = OLD_BLOCK.sub(lambda _: new, s, count=1)
            elif "<!-- br-subscribe:start -->" in s:
                out = s.replace("<!-- br-subscribe:start -->", new + "<!-- br-subscribe:start -->", 1)
            else:
                out = s.replace("<footer", new + "<footer", 1)
            if out != s:
                changed += 1
                if not check:
                    open(p, "w", encoding="utf-8").write(out)
    verb = "would be updated" if check else "updated"
    print(f"related_links: {changed} post(s) {verb}.")


if __name__ == "__main__":
    main()
