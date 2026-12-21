#!/usr/bin/env python3
"""Guards for the publish step (20 Dec 2026, after the Arab Bank correction reached the live tree stale).

--pre   refuses to publish when the staged tree is not self-consistent: for every product, the row the
        site actually reads (products.json, both trees) must carry the same rate the source of truth
        (egp_extra / usd / fx) carries, and data/ must equal preview/ for the source files.
--post  reads the live site back (data/products.json) and compares it with the local source row.
Usage: python3 scripts/publish_guard.py --pre
       python3 scripts/publish_guard.py --post arab-digital-td [more ids...]
"""
import json, sys, urllib.request


def load(path):
    d = json.load(open(path, encoding="utf-8"))
    ps = d.get("products") if isinstance(d, dict) else d
    return {p["id"]: p for p in ps if isinstance(p, dict) and "id" in p}


def sig(p):
    return (p.get("headlineRate"), p.get("rateDisplay"),
            tuple((t.get("label"), t.get("rate")) for t in (p.get("tiers") or [])))


def pre():
    bad = []
    for src, derived in (("data/egp_extra.json", "data/products.json"),
                         ("preview/egp_extra.json", "preview/data/products.json"),
                         ("data/usd.json", "data/products.json"),
                         ("data/fx.json", "data/products.json")):
        try:
            S, D = load(src), load(derived)
        except FileNotFoundError:
            continue
        for pid, row in S.items():
            if pid in D and sig(row) != sig(D[pid]):
                bad.append("%s: %s carries %r but %s carries %r" %
                           (pid, src, row.get("rateDisplay"), derived, D[pid].get("rateDisplay")))
    for a, b in (("data/egp_extra.json", "preview/egp_extra.json"),
                 ("data/knowledge_base.json", "preview/data/knowledge_base.json"),
                 ("data/usd.json", "preview/usd.json"), ("data/fx.json", "preview/fx.json")):
        try:
            A, B = load(a), load(b)
        except FileNotFoundError:
            continue
        for pid in A:
            if pid in B and sig(A[pid]) != sig(B[pid]):
                bad.append("%s: %s and %s disagree" % (pid, a, b))
    # 20 Dec 2026 (Mohamed): a new fund price in data/bm_funds.json must never reach the live site
    # without the funds page built from it - that is exactly how /funds/ spent a day showing the old price.
    # The page renders a subset of the BM funds, so the check is: the page must carry the snapshot's own
    # date and the flagship fund's latest price, and at least one price from this snapshot.
    try:
        bm = json.load(open("data/bm_funds.json", encoding="utf-8"))
    except FileNotFoundError:
        bm = {}
    if bm and bm.get("pageDate"):
        months = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
                  "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
        try:
            y, m, d = [int(x) for x in str(bm["pageDate"]).split("-")]
            ar_date = "%d %s %d" % (d, months[m - 1], y)
        except Exception:
            ar_date = ""
        hist = bm.get("history") or {}
        flag = hist.get("Fund_04") or []
        flag_price = str(flag[-1].get("price") or "") if flag else ""
        all_prices = [str(r[-1].get("price") or "") for r in hist.values() if r]
        for tree in ("", "preview/"):
            page = tree + "funds/index.html"
            try:
                html = open(page, encoding="utf-8").read()
            except FileNotFoundError:
                continue
            problems = []
            if ar_date and ar_date not in html:
                problems.append("page date %s" % ar_date)
            if flag_price and flag_price not in html:
                problems.append("Fund_04 %s" % flag_price)
            if all_prices and not any(pr and pr in html for pr in all_prices):
                problems.append("no price from the %s snapshot" % bm.get("pageDate"))
            if problems:
                bad.append("%s is behind data/bm_funds.json (%s) - rebuild the funds page "
                           "(python3 scripts/mk_pages.py --prod, then publish)" % (page, ", ".join(problems)))
    if bad:
        print("publish guard: %d staged rows disagree - publish stopped" % len(bad))
        for line in bad[:20]:
            print("  " + line)
        print("  fix: correct the row in data/ AND preview/, run scripts/mk_llms.py and "
              "scripts/mk_llms.py --tree data so products.json is rebuilt, then publish again")
        return 1
    print("publish guard: staged tree consistent")
    # 21 Dec 2026 (main): an override keyed to an id no product carries is read by nobody - the card silently
    # loses its amount bands, payout picker or source label. Refuse the publish instead.
    try:
        import check_overrides as _ov
        _ov.assert_ok(True)
    except SystemExit:
        return 1
    return 0


def load_url(url):
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "Pragma": "no-cache"})
    data = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
    ps = data.get("products") if isinstance(data, dict) else data
    return {p["id"]: p for p in ps if isinstance(p, dict) and "id" in p}


def post(ids):
    live = load_url("https://egyptbanks.github.io/data/products.json")
    src = load("data/egp_extra.json")
    bad = []
    for pid in ids:
        if pid not in src:
            print("%s: not in egp_extra, skipped" % pid)
            continue
        want = sig(src[pid])
        got = sig(live[pid]) if pid in live else None
        if want != got:
            bad.append("%s: live products.json shows %r, local %r" % (pid, got and got[1], want[1]))
        else:
            print("%s: live products.json matches the local row (%s)" % (pid, want[1]))
    if bad:
        print("post-publish check FAILED")
        for line in bad:
            print("  " + line)
        return 1
    print("post-publish check: live rows match")
    return 0


if __name__ == "__main__":
    if "--pre" in sys.argv:
        sys.exit(pre())
    if "--post" in sys.argv:
        i = sys.argv.index("--post")
        sys.exit(post(sys.argv[i + 1:]))
    print(__doc__)
    sys.exit(2)
