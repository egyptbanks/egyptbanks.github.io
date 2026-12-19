"""19 Dec 2026 (Mohamed, via main): the Fed item is a permanent fixture of the news ticker.

Mohamed asked for it to stay in the bar "for good", not just for its ten days. A ticker
run rewrites data/news.json from scratch every morning, so the rule has to live in the
build, not in someone's memory: this module keeps the item - matched by its url, the only
stable identity an item has - in every copy of the news list, strips any "until" (it must
never expire) and any dateFlip field (it no longer holds the date cell), and puts it back
if a rewrite dropped it. It runs at the top of build_preview.py and publish.py, so no
ticker run, by hand or by an agent, can remove it without the next build restoring it.

data/news.json is the live list; preview/news.json is the preview-only list (build_preview
copies data/news.json over preview/data/news.json, so pinning the live file covers both).
"""

import json
import os

URL = "https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm"
KEY = "federalreserve.gov/newsevents/pressreleases/monetary20261209a"
ITEM = {
    "title": "الفيدرالي يرفع الفائدة 25 نقطة أساس إلى نطاق 4.00%–4.25%",
    "source": "الاحتياطي الفيدرالي الأمريكي — بيان رسمي",
    "url": "https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm"
}
DROP = ("until", "dateFlip", "dateFlipEn", "dateFlipLines", "dateFlipLinesEn")
FILES = ("data/news.json", "preview/data/news.json", "preview/news.json")


def pin(path):
    """Returns "ok", "fixed", "added" or "missing" for one news file; leaves it untouched when it is already right."""
    try:
        raw = open(path, encoding="utf-8").read()
        doc = json.loads(raw)
    except (OSError, ValueError):
        return "missing"
    items = doc.get("items") or []
    hit = [i for i in items if isinstance(i, dict) and KEY in (i.get("url") or "")]
    state = "ok"
    if not hit:
        items.append(dict(ITEM))
        state = "added"
    for it in hit:
        for k in DROP:
            if k in it:
                del it[k]
                if state == "ok":
                    state = "fixed"
    if state == "ok":
        return "ok"
    doc["items"] = items
    out = json.dumps(doc, ensure_ascii=False, indent=1)
    if out == raw:
        return "ok"
    with open(path, "w", encoding="utf-8") as f:
        f.write(out)
    return state


def main():
    seen = 0
    for f in FILES:
        if not os.path.exists(f):
            continue
        st = pin(f)
        seen += 1
        if st == "added":
            print("news pin: %s -> the Fed item was missing, put back" % f)
        elif st == "fixed":
            print("news pin: %s -> the Fed item had an expiry/flip field, cleaned" % f)
    print("news pin: the Fed item is in %d news files, without until" % seen)


if __name__ == "__main__":
    main()
