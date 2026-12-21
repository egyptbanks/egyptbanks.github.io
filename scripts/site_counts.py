"""Site-wide counts, computed from the data - never typed by hand.

The homepage head (title, description, og:*, twitter:*, JSON-LD) carried the bank count as a literal:
«في 36 بنك» and «across 36 banks». That is true today and silently wrong the day a bank is added or
removed, exactly like the alt text that still said «335 منتج في 32 بنك» (19 Dec 2026). These helpers
count what the page itself counts - every published product across every currency, a bank counted when
at least one of its products is published - and rewrite the head to match at build time.
"""
import json
import os
import re

SOURCES = ("data/knowledge_base.json", "data/egp_extra.json", "data/usd.json", "data/fx.json")


def _products():
    seen = {}
    for path in SOURCES:
        if not os.path.exists(path):
            continue
        try:
            d = json.load(open(path, encoding="utf-8"))
        except Exception:
            continue
        for p in d.get("products") or []:
            pid = p.get("id")
            if pid and not p.get("unverified") and not p.get("discontinued"):
                seen[pid] = p
    return seen


def counts():
    p = _products()
    return {"products": len(p), "banks": len({x.get("bankId") for x in p.values() if x.get("bankId")})}


def normalize_head_counts(html):
    """Rewrite the bank count in the head to the computed one. Only the phrases that carry the site-wide
    count are touched; «أفضل 6 بنوك» and the rest of the body are left alone."""
    n = counts()["banks"]
    head_end = html.find("</head>")
    if head_end < 0:
        return html
    head, rest = html[:head_end], html[head_end:]
    before = head
    head = re.sub(r"في\s+\d+\s+بنك(?=\s*(?:<|\"|،|$))", "في %d بنك" % n, head)
    head = re.sub(r"across\s+\d+\s+banks", "across %d banks" % n, head)
    # 21 Dec 2026 (correction 20): the homepage description was 176 characters, over the 160 search
    # engines show. The head is trimmed here, where the head is already being rewritten.
    def _cut(m):
        tag, val = m.group(1), m.group(2)
        if len(val) <= 160:
            return m.group(0)
        cut = val[:159]
        if " " in cut:
            cut = cut[:cut.rfind(" ")]
        return tag + cut.rstrip(" -|،,.:;") + "…" + '"'
    head = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")([^"]*)"', _cut, head)
    if head != before:
        print("head bank count normalised to", n)
    return head + rest


if __name__ == "__main__":
    print(counts())
