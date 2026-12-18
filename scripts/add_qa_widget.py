# -*- coding: utf-8 -*-
"""19 Dec 2026 (Mohamed, via main): the assistant ships on every page, so put the block there.

mk_pages' shell now carries scripts/qa_widget.html for every bank, product and landing page it builds.
This script does the two things a build alone would not cover today:
  1. rewrites the homepage's copy in scripts/base_index.html from the same file, so the home page and the
     rest of the site can never drift apart (build_preview.py / publish.py carry it from there);
  2. adds the block to every page already built in both trees, so nothing waits for a full rebuild.
Idempotent: a page that already carries id="qa-fab" is left alone, so running it again changes nothing.

Usage: python3 scripts/add_qa_widget.py [--check]
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qa_widget  # noqa: E402
from mk_pages import tr  # noqa: E402  the pages' own translator

OLD_START = "<!-- qa-widget:preview-only:start -->"
OLD_END = "<!-- qa-widget:preview-only:end -->"
# a mock page, the two /en/ redirect stubs, and the home pages (base_index.html carries those)
SKIP = {"preview/seal/index.html", "en/index.html", "preview/en/index.html", "preview/index.html", "index.html"}


def lang_of(path):
    p = path.replace(os.sep, "/")
    return "en" if p.startswith("en/") or p.startswith("preview/en/") else "ar"


def insert(path, blk):
    t = open(path, encoding="utf-8").read()
    i = t.rfind("</body>")
    if i < 0:
        return False
    open(path, "w", encoding="utf-8").write(t[:i] + blk + "\n" + t[i:])
    return True


def main():
    check = "--check" in sys.argv
    ar_blk, en_blk = qa_widget.block("ar"), qa_widget.block("en", tr)

    # 1. the home page's copy
    src = open("scripts/base_index.html", encoding="utf-8").read()
    if OLD_START in src:
        i = src.index(OLD_START)
        j = src.index(OLD_END) + len(OLD_END)
        src = src[:i] + ar_blk + src[j:]
    elif qa_widget.MARK_START in src:
        i = src.index(qa_widget.MARK_START)
        j = src.index(qa_widget.MARK_END) + len(qa_widget.MARK_END)
        src = src[:i] + ar_blk + src[j:]
    else:
        raise SystemExit("base_index.html has no qa-widget block to replace")
    if not check:
        open("scripts/base_index.html", "w", encoding="utf-8").write(src)
    print("base_index.html: block %s (%d bytes)" % ("checked" if check else "rewritten", len(ar_blk)))

    # 2. every page already built
    done = {"ar": 0, "en": 0}
    had = {"ar": 0, "en": 0}
    skipped = []
    for path in sorted(glob.glob("**/index.html", recursive=True)):
        rel = path.replace(os.sep, "/")
        if rel in SKIP:
            skipped.append(rel)
            continue
        lang = lang_of(rel)
        t = open(path, encoding="utf-8").read()
        blk = ar_blk if lang == "ar" else en_blk
        # a page that already carries the block gets the current one, so a change to the widget
        # (19 Dec: the engine behind it) reaches every page without a full rebuild
        if qa_widget.MARK_START in t and qa_widget.MARK_END in t:
            i = t.index(qa_widget.MARK_START)
            j = t.index(qa_widget.MARK_END) + len(qa_widget.MARK_END)
            if t[i:j] == blk:
                had[lang] += 1
                continue
            if check:
                done[lang] += 1
                continue
            open(path, "w", encoding="utf-8").write(t[:i] + blk + t[j:])
            done[lang] += 1
            continue
        if 'id="qa-fab"' in t:
            had[lang] += 1
            continue
        if check:
            done[lang] += 1
            continue
        if insert(path, blk):
            done[lang] += 1
        else:
            skipped.append(rel + " (no </body>)")
    print("pages written with the current widget: ar %d, en %d" % (done["ar"], done["en"]))
    print("pages already current: ar %d, en %d" % (had["ar"], had["en"]))
    print("skipped:", ", ".join(skipped) if skipped else "none")


if __name__ == "__main__":
    main()
