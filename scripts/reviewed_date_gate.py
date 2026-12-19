# -*- coding: utf-8 -*-
"""19 Dec 2026 (Mohamed, via main): a publish may never move a product's reviewedDate backwards.

What happened: publish.py copied preview/{en,usd,egp_extra,news_en,fx}.json over data/ blindly. The daily
reading stamps reviewedDate in data/, the preview copies keep the date they were staged with, so the next
publish overwrote today's date with the older staged one. Seen on 19 Dec: data/usd.json and data/fx.json
went back from 19 December to 16 and 9 December.

Rule now: the promoted file is the preview copy, except that each product keeps the newer of the two
reviewedDates. The merged result is written to BOTH trees, so data/ and preview/ can never disagree, and
the guard below fails the publish loudly if any product's date in data/ ends up older than it was.

Date order uses merge_rule.date_key, the same parser the page build uses for Arabic dates.
"""
import json
import os
import re

import merge_rule

FILES = ("en", "usd", "egp_extra", "news_en", "fx")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _products(doc):
    return doc.get("products") if isinstance(doc, dict) else None


def dates(path):
    """{product id: reviewedDate} for a data file, {} when the file carries no product list."""
    if not os.path.exists(path):
        return {}
    try:
        doc = _load(path)
    except Exception:
        return {}
    ps = _products(doc)
    if not ps:
        return {}
    return {p.get("id"): p.get("reviewedDate") for p in ps if isinstance(p, dict) and p.get("id")}


def snapshot(files=FILES):
    return {f: dates(os.path.join(REPO, "data", "%s.json" % f)) for f in files}


STYLES = ((dict(indent=1), ""), (dict(separators=(",", ":")), ""), (dict(indent=2), "\n"),
          (dict(indent=2), ""), (dict(indent=4), "\n"), (dict(indent=4), ""), (dict(), ""))


def _style(text, doc):
    """The json.dump arguments that reproduce this file exactly, or None when it is hand-formatted."""
    for kw, nl in STYLES:
        if json.dumps(doc, ensure_ascii=False, **kw) + nl == text:
            return kw, nl
    return None


def promote(name, quiet=False):
    """Copy preview/<name>.json to data/<name>.json, keeping the newer reviewedDate per product in both.

    The document is re-dumped with the exact style the file already uses (egp_extra is compact, usd is
    indent 1, fx is indent 2 with a trailing newline), so the only lines that change are the dates. If a
    future file stops round-tripping, the dates are patched inside the text instead and the run says so.
    """
    src = os.path.join(REPO, "preview", "%s.json" % name)
    dst = os.path.join(REPO, "data", "%s.json" % name)
    if not os.path.exists(src):
        raise SystemExit("reviewed_date_gate: missing %s" % src)
    with open(src, encoding="utf-8") as f:
        text = f.read()
    doc = json.loads(text)
    ps = _products(doc)
    if not ps:
        # no products (en.json, news_en.json): a plain copy is the whole step
        for path in (dst, src):
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        return [], []
    live = {}
    if os.path.exists(dst):
        try:
            with open(dst, encoding="utf-8") as f:
                live = {p.get("id"): p for p in (_products(json.load(f)) or []) if isinstance(p, dict)}
        except Exception:
            live = {}
    kept = []
    for p in ps:
        if not isinstance(p, dict):
            continue
        old = live.get(p.get("id"))
        if old and merge_rule.date_key(old) > merge_rule.date_key(p):
            p["reviewedDate"] = old.get("reviewedDate")
            kept.append(p.get("id"))
    st = _style(text, json.loads(text))
    if st is not None:
        kw, nl = st
        out = json.dumps(doc, ensure_ascii=False, **kw) + nl
    else:
        out = text
        for pid in kept:
            m = re.search(r'"id"\s*:\s*"' + re.escape(pid) + r'"', out)
            if not m:
                continue
            m2 = re.compile(r'("reviewedDate"\s*:\s*")([^"]*)(")').search(out, m.end())
            if m2:
                out = out[:m2.start(2)] + str(live[pid].get("reviewedDate")) + out[m2.end(2):]
        print("promote %s: no known dump style, dates patched in the text" % name)
    for path in (dst, src):
        with open(path, "w", encoding="utf-8") as f:
            f.write(out)
    if not quiet:
        print("promote %-10s products %4d | kept the newer date on %d" % (name, len(ps), len(kept)))
    return kept, sorted(live)


def assert_no_backwards(before, files=FILES):
    """Fail the publish if any product's reviewedDate in data/ is older than it was before the promote."""
    bad = []
    for f in files:
        after = dates(os.path.join(REPO, "data", "%s.json" % f))
        for pid, old_date in (before.get(f) or {}).items():
            new_date = after.get(pid)
            if new_date is None:
                continue                      # the product left the listings; not a backwards move
            if merge_rule.date_key({"reviewedDate": new_date}) < merge_rule.date_key({"reviewedDate": old_date}):
                bad.append((f, pid, old_date, new_date))
    if bad:
        lines = ["REVIEWED DATE GATE FAILED: a publish would move reviewedDate backwards."]
        for f, pid, o, n in bad[:12]:
            lines.append("  %s.json  %s  %s -> %s" % (f, pid, o, n))
        if len(bad) > 12:
            lines.append("  ... and %d more" % (len(bad) - 12))
        raise SystemExit("\n".join(lines))
    return True


def count_today(today, files=FILES):
    """How many products carry `today` in data/ and in preview/, per file."""
    out = {}
    for f in files:
        d = dates(os.path.join(REPO, "data", "%s.json" % f))
        p = dates(os.path.join(REPO, "preview", "%s.json" % f))
        out[f] = (sum(1 for v in d.values() if v == today), sum(1 for v in p.values() if v == today))
    return out
