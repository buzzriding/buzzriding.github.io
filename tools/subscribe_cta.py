#!/usr/bin/env python3
"""
Give every post a real reason to subscribe, in the same place, every run.

Until 2026-12-11 the posts ended with a generic "Get The Buzz every Tuesday"
strip, eight posts had no sign-up at all, and the newsletter it promised had
never been sent. This script makes the sign-up path consistent:

  1. an inline offer box inside the article (before the second section
     heading), linking to the newsletter page, and
  2. one standard sign-up block (beehiiv form + the subscriber kit offer)
     just above the footer, replacing any older nl-strip.

Both blocks are wrapped in marker comments, so re-running replaces them and
never stacks copies. Edit the copy here, push, and CI updates every post.

Run: python3 tools/subscribe_cta.py [--check]
"""

import glob
import os
import re
import sys

FORM = "https://subscribe-forms.beehiiv.com/94bede40-6aee-45ce-8ddc-36b0f283b97d"
KIT_NAME = "Claude Projects Starter Kit"

INLINE = (
    '<!-- br-inline-cta:start -->'
    '<aside style="background:rgba(42,173,160,0.07);border:1px solid rgba(42,173,160,0.25);'
    'border-radius:10px;padding:20px 24px;margin:32px 0;">'
    '<p style="font-family:\'Poppins\',sans-serif;font-size:11px;letter-spacing:0.12em;'
    'text-transform:uppercase;color:#2AADA0;margin:0 0 8px;">Free for subscribers</p>'
    '<p style="font-size:16px;color:#FAFAF7;margin:0 0 12px;line-height:1.6;">'
    f'The {KIT_NAME}: ten ready-to-paste Claude Project setups for marketing work '
    '(brand voice, campaign briefs, repurposing, reporting and more), plus one practical '
    'AI workflow by email every Tuesday.</p>'
    '<a href="/newsletter.html#signup" style="display:inline-block;font-family:\'Poppins\',sans-serif;'
    'font-size:13px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;background:#2AADA0;'
    'color:#141418;padding:10px 18px;border-radius:8px;text-decoration:none;">Get the free kit →</a>'
    '</aside>'
    '<!-- br-inline-cta:end -->'
)

BOTTOM = (
    '<!-- br-subscribe:start -->'
    '<div class="container"><section id="subscribe" style="background:#1C2128;'
    'border:1px solid rgba(42,173,160,0.25);border-radius:14px;padding:36px 32px;margin:0 0 72px;'
    'display:flex;flex-wrap:wrap;gap:28px;align-items:center;justify-content:space-between;">'
    '<div style="flex:1 1 300px;min-width:260px;">'
    '<p style="font-family:\'Poppins\',sans-serif;font-size:11px;letter-spacing:0.12em;'
    'text-transform:uppercase;color:#2AADA0;margin:0 0 10px;">The Buzz · every Tuesday</p>'
    '<h3 style="font-family:\'Poppins\',sans-serif;font-size:24px;line-height:1.25;color:#FAFAF7;'
    f'margin:0 0 12px;">Get the {KIT_NAME}, free</h3>'
    '<p style="font-size:16px;color:#8A8A8A;line-height:1.65;margin:0;">Ten Claude Project setups '
    'you can paste in today, then one email every Tuesday: a workflow you can copy and a short take on '
    'what changed in AI marketing tools. No spam, unsubscribe any time.</p></div>'
    '<div style="flex:1 1 320px;max-width:460px;">'
    f'<iframe src="{FORM}" class="beehiiv-embed" data-test-id="beehiiv-embed" frameborder="0" '
    'scrolling="no" title="Subscribe to The Buzz" style="width:100%;height:207px;margin:0;'
    'border-radius:0;background-color:transparent;box-shadow:0 0 #0000;max-width:100%;"></iframe>'
    '</div></section></div>'
    '<!-- br-subscribe:end -->\n'
)


def remove_block(doc: str, start: str, end: str) -> str:
    return re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\n?", "", doc, flags=re.S)


def remove_div(doc: str, open_idx: int) -> str:
    """Remove the <div ...> starting at open_idx together with its matching </div>."""
    depth = 0
    for m in re.finditer(r"<div\b|</div>", doc[open_idx:]):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            return doc[:open_idx] + doc[open_idx + m.end():]
    return doc


def strip_old_strip(doc: str) -> str:
    while True:
        i = doc.find('<div class="nl-strip"')
        if i < 0:
            return doc
        doc = remove_div(doc, i)


def apply(doc: str) -> str:
    doc = remove_block(doc, "<!-- br-inline-cta:start -->", "<!-- br-inline-cta:end -->")
    doc = remove_block(doc, "<!-- br-subscribe:start -->", "<!-- br-subscribe:end -->")
    doc = strip_old_strip(doc)
    # Old strips sat inside <div class="container"> after the related section;
    # removing them can leave an empty container behind.
    doc = re.sub(r'<div class="container">\s*</div>', "", doc)

    # Inline offer: before the 2nd <h2> inside the article body.
    a = doc.find('<article class="article-body"')
    b = doc.find("</article>", a)
    if a >= 0 and b > a:
        body = doc[a:b]
        heads = [m.start() for m in re.finditer(r"<h2\b", body)]
        if len(heads) >= 2:
            pos = heads[1]
        elif heads:
            pos = heads[0]
        else:
            pos = len(body) - len("</div>") if body.endswith("</div>") else len(body)
        body = body[:pos] + INLINE + body[pos:]
        doc = doc[:a] + body + doc[b:]

    f = doc.rfind("<footer")
    if f >= 0:
        doc = doc[:f] + BOTTOM + doc[f:]
    return doc


def main() -> int:
    check = "--check" in sys.argv
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    touched = 0
    for path in sorted(glob.glob(os.path.join(root, "blog", "*.html"))):
        original = open(path, encoding="utf-8").read()
        updated = apply(original)
        if updated != original:
            touched += 1
            if not check:
                open(path, "w", encoding="utf-8").write(updated)
    print(f"subscribe_cta: {touched} post(s) {'would be ' if check else ''}updated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
