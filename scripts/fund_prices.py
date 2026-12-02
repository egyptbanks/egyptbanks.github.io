"""Daily capture of Banque Misr investment-fund unit prices from the bank's official page.
Source: https://www.banquemisr.com/ar-EG/CAPITAL-MARKETS/Mutual-Funds (static HTML table, page date shown at the top).
History is kept in data/bm_funds.json (one entry per page date). Nothing is estimated: the previous price is only ever a price this script
captured from the page (or the two seed values reviewed on 28 Nov 2026), and the comparison is "not available" until one exists.
Usage: python3 scripts/fund_prices.py [--file saved.html]"""
import json, re, sys, urllib.request, datetime
URL = "https://www.banquemisr.com/ar-EG/CAPITAL-MARKETS/Mutual-Funds"
OUT = "data/bm_funds.json"
NAMES = {  # slug -> (ar short, en short)
 "Fund_01": ("الأول (دخل دوري ربع سنوي)", "Fund I (quarterly income)"),
 "Fund_02": ("الثاني (نمو رأسمالي)", "Fund II (capital growth)"),
 "Fund_03": ("العمر (تأمين وضمان رأس المال)", "Al Omr (life cover, capital guarantee)"),
 "Fund_04": ("يوم بيوم (نقدي بالجنيه)", "Day by Day (EGP money market)"),
 "Fund_05": ("الحصن (الرابع، شريعة)", "Al Hisn (Fund IV, Sharia)"),
 "Fund_06": ("الثالث (عائد تراكمي وتوزيع دوري)", "Fund III (accumulating with periodic payout)"),
 "Fund_07": ("يوم بيوم دولار", "Day by Day USD"),
 "Fund_08": ("يوم بيوم يورو", "Day by Day EUR"),
 "Fund_19": ("سي آي للدخل الثابت (توزيع شهري)", "CI Fixed Income (monthly distributions)"),
 "Fund_20": ("الرياضة المصري", "Egyptian Sports Fund"),
 "Fund_24": ("مصر اليومي (سي آي النقدي)", "Misr Daily (CI money market)"),
 "gold": ("جولد مصر (ذهب، شريعة)", "Gold Misr (gold, Sharia)")}
CUR = {"جم": ("جم", "EGP"), "دولار": ("دولار", "USD"), "يورو": ("يورو", "EUR")}
SEED = {"Fund_04": ("2026-11-28", "119.56192"), "Fund_24": ("2026-11-28", "20.28532")}  # official BM page reviewed 28 Nov 2026 (knowledge_base.json)
def fetch(path=None):
    if path: return open(path, encoding="utf-8").read()
    r = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(r, timeout=30).read().decode("utf-8")
def parse(html):
    m = re.search(r'generic-details-title">\s*<p>\s*(\d{4}-\d{2}-\d{2})\s*</p>', html)
    assert m, "page date not found"
    date = m.group(1); rows = []
    for tr in re.findall(r"<tr>(.*?)</tr>", html, re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) != 3 or not re.fullmatch(r"\s*\d+\s*", tds[0]): continue
        href = re.search(r'href="([^"]+)"', tds[1]); slug = href.group(1).rstrip("/").split("/")[-1] if href else ""
        if "Gold" in slug: slug = "gold"
        pm = re.search(r"([\d.,]+)\s*(جم|دولار|يورو)", re.sub(r"<[^>]+>", " ", tds[2]))
        if not pm or slug not in NAMES: raise SystemExit("unrecognised row: " + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", tr))[:120])
        rows.append((slug, pm.group(1).replace(",", ""), pm.group(2)))
    assert len(rows) >= 10, "too few rows"
    splits = []  # unit-split notices printed on the page: "بنهاية يوم عمل D/M/YYYY" (split events break comparability)
    for dd, mm, yy in re.findall(r"بنهاية يوم عمل\s*(\d{1,2})/(\d{1,2})/(\d{4})", html): splits.append("%s-%02d-%02d" % (yy, int(mm), int(dd)))
    return date, rows, sorted(set(splits))
def main():
    f = sys.argv[sys.argv.index("--file") + 1] if "--file" in sys.argv else None
    date, rows, splits = parse(fetch(f))
    try: d = json.load(open(OUT, encoding="utf-8"))
    except FileNotFoundError: d = {"history": {}}
    if d.get("pageDate") and date < d["pageDate"]:  # an older cached page never overwrites a newer verified snapshot
        print("stale page", date, "< stored", d["pageDate"], "- not written"); return
    h = d.setdefault("history", {})
    for k, (sd, sp) in SEED.items(): h.setdefault(k, [{"date": sd, "price": sp, "seed": True}])
    funds = []
    for slug, price, cur in rows:
        e = h.setdefault(slug, [])
        if e and e[-1]["date"] == date: e[-1]["price"] = price
        elif not e or e[-1]["date"] < date: e.append({"date": date, "price": price})
        del e[:-60]
        prev = next((x for x in reversed(e) if x["date"] < date and float(x["price"]) != float(price)), None)  # last DIFFERENT recorded price: indicator holds until the next real change
        a, en = NAMES[slug]; c = CUR[cur]
        nc = None
        if prev:
            if any(prev["date"] < sd <= date for sd in splits): nc = ("تجزئة وثائق بين التاريخين", "unit split between the two dates")
            else:
                r = float(price) / float(prev["price"]) if float(prev["price"]) else 0
                if r > 3 or r < 0.33: nc = ("تغير غير معتاد قد يعني تجزئة أو حدثاً غير قابل للمقارنة", "unusual jump, possibly a split or non-comparable event")
        funds.append({"id": slug, "ar": a, "en": en, "cur": c[0], "curEn": c[1], "price": price,
                      "prevPrice": prev["price"] if prev else None, "prevDate": prev["date"] if prev else None,
                      "noCmp": nc[0] if nc else None, "noCmpEn": nc[1] if nc else None})
    funds.sort(key=lambda x: (0 if x["id"]=="Fund_04" else 3 if x["id"]=="gold" else 2 if x["id"] in ("Fund_07","Fund_08") else 1))  # يوم بيوم first, جولد مصر last (user, 2 Dec)
    d.update({"source": "بنك مصر، صفحة صناديق الاستثمار", "sourceEn": "Banque Misr investment funds page", "sourceUrl": URL, "pageDate": date,
              "splitNotices": splits, "capturedAt": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), "funds": funds})
    json.dump(d, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("bm_funds", date, len(funds), sum(1 for x in funds if x["prevPrice"]))
main()
