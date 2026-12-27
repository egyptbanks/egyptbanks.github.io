#!/usr/bin/env python3
"""Site-wide consistency audit (read-only). Compares what the site displays against its data files and flags undated, stale or mismatched values.
Prints 'ISSUE <class>: ...' lines for hard problems and 'WARN <class>: ...' lines for review items; final line 'AUDIT OK' only when there are no ISSUE lines.
Usage: python3 scripts/consistency_audit.py [--warn]   (--warn also prints WARN lines)"""
import json, re, sys, datetime, subprocess
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date()
MON = {"يناير":1,"فبراير":2,"مارس":3,"أبريل":4,"مايو":5,"يونيو":6,"يوليو":7,"أغسطس":8,"سبتمبر":9,"أكتوبر":10,"نوفمبر":11,"ديسمبر":12}
def pdate(s):
    m = re.search(r"(\d{1,2})\s+(\S+)\s+(\d{4})", str(s or ""))
    if m and m.group(2) in MON: return datetime.date(int(m.group(3)), MON[m.group(2)], int(m.group(1)))
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(s or ""))
    return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None
def working_days_between(a, b):  # Sun-Thu working days in Egypt
    n = 0; d = a
    while d < b:
        d += datetime.timedelta(days=1)
        if d.weekday() not in (4, 5): n += 1
    return n
J = lambda p: json.load(open(p, encoding="utf-8"))
kb = J("data/knowledge_base.json"); ex = J("data/egp_extra.json"); us = J("data/usd.json"); bm = J("data/bm_funds.json")
issues = []; warns = []
def I(c, m): issues.append(f"ISSUE {c}: {m}")
def W(c, m): warns.append(f"WARN {c}: {m}")
# merged products exactly like the site
xids = {p["id"] for p in ex["products"]}
P = [p for p in kb["products"] if p["id"] not in xids] + ex["products"]
for p in P:
    o = ex.get("overrides", {}).get(p["id"])
    if o: p.update(o)
P += us["products"]
# 1. every product dated; stale review dates
ages = []
for p in P:
    d = pdate(p.get("reviewedDate"))
    if not d: I("undated-product", f'{p["id"]} has no valid reviewedDate'); continue
    ages.append((TODAY - d).days)
    if (TODAY - d).days > 30: I("stale-product", f'{p["id"]} reviewed {p["reviewedDate"]} ({(TODAY-d).days} days)')
    elif (TODAY - d).days > 7: W("aging-product", f'{p["id"]} reviewed {p["reviewedDate"]} ({(TODAY-d).days} days)')
    # 27 Dec 2026 (Mohamed, via main): a row whose product page the bank removed is deliberately
    # "not available in the source" - naConfirmedAt records that decision, so it is not a missing source.
    if not p.get("sourceUrl") and not p.get("naConfirmedAt"): I("no-source", p["id"])
# 2. displayed rate vs numeric headline rate
for p in P:
    hr = p.get("headlineRate"); rd = p.get("rateDisplay") or ""
    if isinstance(hr, (int, float)):
        nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?(?=\s*%)", rd.replace(",", ""))]
        tier_nums = [float(x) for t in (p.get("tiers") or []) for x in re.findall(r"\d+(?:\.\d+)?(?=\s*%)", str(t.get("rate", "")).replace(",", ""))]
        if nums and not any(abs(n - hr) < 0.006 for n in nums + tier_nums): I("rate-mismatch", f'{p["id"]}: headlineRate {hr} vs display "{rd[:60]}"')
        if not nums and "غير متاح" not in rd: W("rate-format", f'{p["id"]}: display "{rd[:50]}" has no % figure but headlineRate {hr}')
    elif "غير متاح" not in rd and rd.strip() and not p.get("calcNA"): W("rate-no-headline", f'{p["id"]}: display "{rd[:50]}" but no numeric headlineRate')
# 3. funds: every numeric NAV has a valuation date/period; BM funds vs latest official snapshot
BM = {"bm-day-by-day": "Fund_04", "bm-misr-daily-ci": "Fund_24", "bm-first": "Fund_01", "bm-second": "Fund_02", "bm-third": "Fund_06", "bm-fourth-hassn": "Fund_05", "bm-omr": "Fund_03"}
funds = list(kb["funds"]) + [f for f in ex.get("funds", []) if f["id"] not in {x["id"] for x in kb["funds"]}]
page = open("funds/index.html", encoding="utf-8").read() if __import__("os").path.exists("funds/index.html") else ""
for f in funds:
    nav = f.get("navPrice") or ""
    if re.search(r"\d", nav) and (not f.get("performancePeriod") or f["performancePeriod"].startswith("غير متاح")): I("undated-nav", f'{f["id"]} NAV "{nav}" has no valuation period')
    slug = BM.get(f["id"])
    if slug:
        last = bm["history"][slug][-1]
        if last["price"] not in page: I("funds-page-stale", f'{f["id"]}: funds/index.html lacks latest official price {last["price"]} ({last["date"]})')
        if re.sub(r"[^\d.]", "", nav.split("جم")[0]) != last["price"]: W("kb-nav-historical", f'{f["id"]}: knowledge_base NAV {nav} vs latest {last["price"]} ({last["date"]}); shown as historical on the site')
# 4. fund snapshot freshness (Banque Misr page, Sun-Thu)
pd = pdate(bm.get("pageDate"))
if not pd or working_days_between(pd, TODAY) > 1: I("bm-funds-stale", f'bm_funds pageDate {bm.get("pageDate")} is {working_days_between(pd, TODAY) if pd else "?"} working days old')
for k, h in bm["history"].items():
    if not h or any(not pdate(x.get("date")) for x in h): I("bm-funds-undated", k)
# 5. FX and other dated feeds
for b, v in kb["fxRates"].items():
    ts = v.get("timestamp") if isinstance(v, dict) else None
    d = pdate(ts)
    if not d: W("fx-undated", f"{b}: timestamp '{ts}'")
    elif working_days_between(d, TODAY) > 2: (I if b in ("BM", "CBE") else W)("fx-stale", f"{b}: {ts} ({working_days_between(d, TODAY)} working days; {'auto-fed bank' if b in ('BM','CBE') else 'manual/sweep-fed bank'})")
# 5b. FX heartbeat (data/fx_status.json, written by the Action every run): alerts for stale reads, repeated failures, frozen BM bulletin
try:
    import json as _j, datetime as _dt
    from zoneinfo import ZoneInfo as _Z
    _now = _dt.datetime.now(_Z("Africa/Cairo")); _m = _now.hour * 60 + _now.minute
    _hours = _now.weekday() in (6, 0, 1, 2, 3) and 8 * 60 + 30 <= _m <= 16 * 60 + 45
    _st = _j.load(open("data/fx_status.json", encoding="utf-8"))
    for _k in ("BM", "CBE"):
        _e = _st.get(_k) or {}
        if int(_e.get("failStreak", 0)) >= 2: I("fx-source-failing", f"{_k}: {_e.get('failStreak')} failed reads in a row")
        if _hours and _e.get("readAt") and (_now - _dt.datetime.fromisoformat(_e["readAt"])).total_seconds() > 45 * 60: I("fx-read-stale", f"{_k}: last read {_e['readAt']} (>45 min in banking hours)")
    _b = _st.get("BM") or {}
    if _hours and _b.get("bulletinSince") and (_now - _dt.datetime.fromisoformat(_b["bulletinSince"])).total_seconds() > 3 * 3600: I("bm-bulletin-frozen", f"BM bulletin unchanged since {_b['bulletinSince']} (>3 h in banking hours)")
except FileNotFoundError:
    I("fx-status-missing", "data/fx_status.json not found")
except Exception as _ex:
    W("fx-status-unreadable", str(_ex)[:120])
of = kb.get("otherFunds", {}); d = pdate(of.get("asOf"))
if not d: I("eima-undated", "otherFunds.asOf")
elif (TODAY - d).days > 45: W("eima-aging", f'EIMA data as of {of.get("asOf")} ({(TODAY-d).days} days)')
# 6. generated pages equal to data (stale pages)
r = subprocess.run([sys.executable, "scripts/mk_pages.py", "--check", "--prod"], capture_output=True, text=True)
if r.returncode != 0: I("pages-stale", r.stdout.strip().splitlines()[-1][:200])
# 7. homepage has the fund-price override and category links
home = open("index.html", encoding="utf-8").read()
if "data-fid" not in home or "bm_funds.json" not in home: I("home-fund-cards", "homepage lacks the live BM unit-price override")
for l in ("certificates/", "deposits/", "accounts/", "funds/"):
    if f'href="{l}"' not in home: I("home-links", f"homepage lacks static link {l}")
print("\n".join(issues)); 
if "--warn" in sys.argv: print("\n".join(warns))
print(f"products {len(P)} funds {len(funds)} oldest review {max(ages)}d warns {len(warns)} issues {len(issues)}")
print("AUDIT OK" if not issues else "AUDIT ISSUES")
sys.exit(1 if issues else 0)
