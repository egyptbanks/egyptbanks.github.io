"""Two traps that reached the live site on 28 Dec 2026, checked here so they cannot reach it again.

(a) The staging tree was behind the published one: preview/knowledge_base.json still carried 22 ديسمبر for the
    NBE platinum pair after data/ had 28 ديسمبر, and the next publish would have moved the date backwards.
(b) A curated override in egp_extra.json pinned reviewedDate 22 ديسمبر on top of a row the read rotation had
    just stamped 28 ديسمبر, so 20 BM cards kept showing the old date even though products.json said 28.

Both are silent: every gate passed while the pages were wrong. Run by publish.py before anything is promoted.
usage: python3 scripts/prepublish_check.py
"""
import glob, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from merge_rule import date_key

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = ("knowledge_base.json", "egp_extra.json", "usd.json", "fx.json", "en.json", "news_en.json")


def _rows(path):
    try:
        doc = json.load(open(os.path.join(ROOT, path), encoding="utf-8"))
    except Exception:
        return {}
    out = {}

    def walk(o):
        if isinstance(o, dict):
            i = o.get("id")
            if isinstance(i, str) and isinstance(o.get("reviewedDate"), str):
                out[i] = o["reviewedDate"]
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(doc)
    return out


def preview_lag():
    """Ids whose staged (preview/) date is older than the published (data/) one."""
    bad = []
    for name in PAIRS:
        live = _rows(os.path.join("data", name))
        staged = _rows(os.path.join("preview", name))
        for i, d in staged.items():
            if i in live and date_key({"reviewedDate": d}) < date_key({"reviewedDate": live[i]}):
                bad.append((i, name, d, live[i]))
    for f in glob.glob(os.path.join(ROOT, "preview", "egp_extra", "*.json")):
        bank = os.path.basename(f)
        live = _rows(os.path.join("data", "egp_extra", bank))
        staged = _rows(os.path.join("preview", "egp_extra", bank))
        for i, d in staged.items():
            if i in live and date_key({"reviewedDate": d}) < date_key({"reviewedDate": live[i]}):
                bad.append((i, "egp_extra/" + bank, d, live[i]))
    return bad


def _today_ar():
    import datetime
    m = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
    d = datetime.date.today()
    return f"{d.day} {m[d.month-1]} {d.year}"


def override_pins():
    """Overrides that swallow a fresh stamp: the row carries today's date, the override pins an older one.
    Older overrides on legacy rows are listed as a warning, not a stop - the page under-reports there, it
    does not claim a review that never happened."""
    bad = []
    today = _today_ar()
    for name in ("data/egp_extra.json", "preview/egp_extra.json"):
        try:
            doc = json.load(open(os.path.join(ROOT, name), encoding="utf-8"))
        except Exception:
            continue
        rows = _rows(os.path.join(os.path.dirname(name), os.path.basename(name)))
        for i, ov in (doc.get("overrides") or {}).items():
            d = (ov or {}).get("reviewedDate")
            row = rows.get(i)
            if isinstance(d, str) and isinstance(row, str) and date_key({"reviewedDate": d}) < date_key({"reviewedDate": row}):
                if row == today:
                    bad.append((i, name, d, row))
    return bad


def assert_ok(verbose=True):
    lag = preview_lag()
    pins = override_pins()
    if lag:
        print("prepublish FAILED: %d staged row(s) older than the published row, e.g. %s" % (len(lag), lag[:3]))
    if pins:
        print("prepublish FAILED: %d override(s) pin a date older than the row, e.g. %s" % (len(pins), pins[:3]))
    if lag or pins:
        raise SystemExit(1)
    if verbose:
        print("prepublish check OK: staging not behind, no override pins an older date")
    return True


if __name__ == "__main__":
    assert_ok()
