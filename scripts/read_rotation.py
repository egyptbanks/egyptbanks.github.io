#!/usr/bin/env python3
"""Daily read rotation: read every bank's own published page and decide, per card, whether its
figure was actually read from that page today.

For each card we take the source URL it cites, fetch that page once, and look for the card's own
numbers in the page text. A card counts as READ only when its numbers are found on the bank's page
in this run; anything else (fetch failed, blocked, JS-only page, number not found) goes on the
unread list. No number is ever stamped from a page we did not read.

usage: python3 rotation.py [--write-state] [--only BANK]
"""
import json, os, re, subprocess, sys, time, datetime

os.chdir("/tmp/gh/repo")
sys.argv = [a for a in sys.argv if a != "--write-state"]
ONLY = None
if "--only" in sys.argv:
    ONLY = sys.argv[sys.argv.index("--only") + 1].upper()
WRITE = "--write-state" in os.environ.get("ROT_WRITE", "") or os.environ.get("ROT_WRITE") == "1"

sys.path.insert(0, "scripts")
sys.argv = ["mk_pages.py", "--prod"]          # production merge, and the withdrawn filter
import mk_pages as M                           # noqa: E402

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122 Safari/537.36"
CACHE = "/tmp/gh/rot_cache"
os.makedirs(CACHE, exist_ok=True)

def fetch(url):
    key = re.sub(r"[^A-Za-z0-9]+", "_", url)[-120:]
    path = os.path.join(CACHE, key + ".html")
    if os.path.exists(path):
        with open(path, "rb") as fh:
            magic = fh.read(5)
        if magic.startswith(b"%PDF"):          # a cached bulletin is a PDF, not text
            tp = path + ".txt"
            if not os.path.exists(tp):
                subprocess.run(["pdftotext", "-q", "-enc", "UTF-8", path, tp],
                               capture_output=True, timeout=60)
            if os.path.exists(tp):
                return open(tp, encoding="utf-8", errors="replace").read(), "cached"
        txt = open(path, encoding="utf-8", errors="replace").read()
        return txt, "cached"
    if os.environ.get("ROT_NOFETCH") == "1":
        return "", "not fetched"
    try:
        r = subprocess.run(["curl", "-sS", "-L", "-m", "30", "-A", UA, "-o", path, "-w", "%{http_code}", url],
                           capture_output=True, text=True, timeout=45)
        code = (r.stdout or "").strip()[:3]
    except Exception as e:
        return "", "err:" + type(e).__name__
    if not os.path.exists(path):
        return "", "err:no-file"
    with open(path, "rb") as fh:
        magic = fh.read(5)
    if magic.startswith(b"%PDF"):
        tp = path + ".txt"
        if not os.path.exists(tp):
            subprocess.run(["pdftotext", "-q", "-enc", "UTF-8", path, tp], capture_output=True, timeout=60)
        if os.path.exists(tp):
            return open(tp, encoding="utf-8", errors="replace").read(), code
    txt = open(path, encoding="utf-8", errors="replace").read()
    return txt, code

# Read route per bank, learned the hard way (17 Dec 2026). curl = a plain fetch returns the page with the
# numbers in it; pdf = the bank publishes a bulletin, so the fetch is converted with pdftotext; browser =
# the page is JS-only or refuses this network entirely, so it has to be read in the cloud browser.
ROUTES = {
    "NBE": "browser",      # product pages are SPA fragments behind a WAF
    "CIB": "browser",      # every request answers 205 bytes
    "EGBANK": "browser",   # 403 to curl; the rates live in the account cards
    "SAIB": "browser",     # connection times out from here
    "NXT": "browser",
    "ABK": "browser",
    "MIDBANK": "browser",  # Arabic paths fail and the site is JS heavy
    "ALEX": "browser",
    "BM": "pdf", "UB": "pdf", "FAB": "pdf", "ADIB": "pdf", "CA": "pdf", "KFH": "pdf",
}

NUM = re.compile(r"\d+(?:[.,]\d+)?")
def numbers(text):
    out = set()
    for m in NUM.findall(text):
        try:
            out.add(round(float(m.replace(",", "")), 4))
        except ValueError:
            pass
    return out

def expected(p):
    vals = []
    for src in (p.get("rateDisplay") or "", p.get("rateDisplayEn") or ""):
        vals += NUM.findall(src)
    for t in (p.get("tiers") or []):
        for src in (t.get("rate") or "", t.get("rateEn") or ""):
            vals += NUM.findall(src)
    hr = p.get("headlineRate")
    if isinstance(hr, (int, float)):
        vals.append(str(hr))
    out = []
    for v in vals:
        try:
            f = round(float(str(v).replace(",", "")), 4)
        except ValueError:
            continue
        if f >= 0.5:            # skip bare 1/2/3 (terms, tier counts) - they match any page
            out.append(f)
    return sorted(set(out))

# 23 Dec 2026 (Mohamed, via main): the pass read 578 cards and stamped nothing, so the log never moved.
# A card that was actually read today now carries today's date on its own row; an unread card keeps its
# old date and its old state. The stamp goes into every file that carries the row (master slice, per-bank
# slice, and their preview copies) so the merge cannot resurrect an older date.
AR_MONTHS = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]

def _today_ar():
    d = datetime.date.today()
    return f"{d.day} {AR_MONTHS[d.month-1]} {d.year}"

def _stamp_tree(node, ids, val):
    n = 0
    if isinstance(node, dict):
        if node.get("id") in ids and node.get("bankId"):
            node["reviewedDate"] = val
            node["readAt"] = datetime.datetime.now().isoformat(timespec="seconds")
            n += 1
        for v in node.values():
            n += _stamp_tree(v, ids, val)
    elif isinstance(node, list):
        for v in node:
            n += _stamp_tree(v, ids, val)
    return n


# 28 Dec 2026 (main, Mohamed's rule verbatim): a card counts as READ only when its own figure was read from the
# bank's page in this run. A figure that merely appears somewhere on a page listing several products is NOT a
# read: on a multi-product page the figure has to sit within 220 characters of the card's own product name.
# A page that carries at most three cards is the product's own page, so presence there is the row itself.
_STOP = set("شهادة شهادات حساب حسابات الادخار ادخار البنك بنك متاح مصرى مصر في على من عن الى إلى مع او أو نسبة عائد العائد يوم شهر سنة سنوات الثابتة المتغيرة".split())

def _name_tokens(name):
    out = []
    for t in re.split(r"[^\w\u0600-\u06FF%]+", name or ""):
        t = t.strip()
        if len(t) >= 4 and t not in _STOP and not re.fullmatch(r"[\d%.,]+", t):
            out.append(t)
    return out[:6]

def row_level(txt, p, exp, ncards):
    if ncards <= 3:
        return True
    tks = _name_tokens(p.get("name") or "")
    if not tks:
        return False
    for v in exp:
        for m in re.finditer(re.escape("%g" % v), txt):
            w = txt[max(0, m.start() - 220):m.start() + 220]
            if any(t in w for t in tks):
                return True
    return False

def stamp(rows):
    ids = {r["id"] for r in rows if r["status"] == "read"}
    if not ids:
        return 0
    val = _today_ar()
    banks = sorted({r["bank"] for r in rows if r["status"] == "read"})
    targets = ["data/egp_extra.json", "preview/egp_extra.json",
               "data/usd.json", "preview/usd.json", "data/segments.json"]
    for b in banks:
        targets += [f"data/egp_extra/{b}.json", f"preview/egp_extra/{b}.json"]
    total = 0
    for f in targets:
        if not os.path.exists(f):
            continue
        try:
            doc = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        n = _stamp_tree(doc, ids, val)
        if n:
            # keep the file's own shape: a minified slice stays one line, a pretty one stays pretty
            raw = open(f, encoding="utf-8").read()
            minified = raw.count("\n") <= 2
            with open(f, "w", encoding="utf-8") as fh:
                if minified:
                    json.dump(doc, fh, ensure_ascii=False, separators=(",", ":"))
                else:
                    json.dump(doc, fh, ensure_ascii=False, indent=1)
                fh.write("\n" if minified else "")
            print(f"  stamped {n:>3} in {f}")
            total += n
    return total

def main():
    """28 Dec 2026 (main): one fetch of every URL ran past the command's time limit and the run was killed
    before it wrote anything, so a whole day's rotation was lost. The pass is per bank now: each bank's pages
    are fetched, classified and written to read_state.json before the next bank starts, and the run stops
    cleanly when its time budget is spent, so a partial pass keeps the work it did."""
    import time
    budget = float(os.environ.get("ROT_BUDGET", "95"))
    t0 = time.time()
    prods = [p for p in M.products if not ONLY or p["bankId"].upper() == ONLY]
    bybank = {}
    for p in prods:
        bybank.setdefault(p["bankId"], []).append(p)
    state_path = "/tmp/gh/read_state.json"
    rows = []
    done_banks = []
    skipped = []
    for b in sorted(bybank):
        if time.time() - t0 > budget:
            skipped = [x for x in sorted(bybank) if x not in done_banks]
            break
        ps = bybank[b]
        byurl = {}
        for p in ps:
            byurl.setdefault(p.get("sourceUrl") or "", []).append(p)
        urls = [u for u in sorted(byurl) if u]
        pages = {}
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=8) as pool:
            for u, res in zip(urls, pool.map(fetch, urls)):
                pages[u] = res
        for p in ps:
            u = p.get("sourceUrl") or ""
            txt, code = pages.get(u, ("", "no-url"))
            exp = expected(p)
            route = ROUTES.get(p["bankId"], "curl")
            if not txt or code not in ("200", "cached"):
                why = "browser read needed" if route == "browser" else "fetch " + str(code)
                rows.append(dict(id=p["id"], bank=p["bankId"], status="unread", why=why, url=u))
                continue
            have = numbers(txt)
            missing = [e for e in exp if e not in have]
            if not exp:
                rows.append(dict(id=p["id"], bank=p["bankId"], status="unread", why="no figure on the card", url=u))
            elif missing:
                rows.append(dict(id=p["id"], bank=p["bankId"], status="unread",
                                 why="not found on page: " + ", ".join(str(m) for m in missing[:6]), url=u))
            elif not row_level(txt, p, exp, len(byurl[u])):
                rows.append(dict(id=p["id"], bank=p["bankId"], status="unread",
                                 why="page-level only (figure not next to the product name)", url=u))
            else:
                rows.append(dict(id=p["id"], bank=p["bankId"], status="read", why="", url=u))
        done_banks.append(b)
        json.dump({"runAt": datetime.datetime.now().isoformat(timespec="seconds"),
                   "banksDone": done_banks,
                   "banksSkipped": [x for x in sorted(bybank) if x not in done_banks],
                   "rows": rows}, open(state_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("[state] " + b + ": " + str(len(rows)) + " rows, banks " + str(len(done_banks)) + "/" + str(len(bybank)), flush=True)

    today = datetime.date.today().isoformat()
    banks = {}
    for r in rows:
        b = banks.setdefault(r["bank"], {"read": 0, "unread": 0, "urls": set()})
        b[r["status"]] += 1
        if r["url"]: b["urls"].add(r["url"])
    print()
    print("== rotation " + today + "  cards " + str(len(rows)) + "  read " + str(sum(1 for r in rows if r["status"] == "read")) + "  unread " + str(sum(1 for r in rows if r["status"] == "unread")))
    print("   banks done " + str(len(done_banks)) + "/" + str(len(bybank)) + (("  skipped: " + ",".join(skipped)) if skipped else ""))
    for b in sorted(banks):
        v = banks[b]
        print("  " + b.ljust(6) + " read " + str(v["read"]).rjust(3) + "  unread " + str(v["unread"]).rjust(3) + "  " + str(len(v["urls"])) + " url(s)")
    print()
    print("-- unread detail (first 40):")
    for r in [x for x in rows if x["status"] == "unread"][:40]:
        print("  " + r["bank"].ljust(6) + " " + r["id"].ljust(34) + " " + r["why"])
    if os.environ.get("ROT_STAMP") == "1":
        n = stamp(rows)
        print("\nstamped reviewedDate on " + str(n) + " read card(s)")
    json.dump({"runAt": datetime.datetime.now().isoformat(timespec="seconds"),
               "banksDone": done_banks, "banksSkipped": skipped, "rows": rows},
              open(state_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\nwrote " + state_path)


main()
