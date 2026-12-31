import json
import os
import re
import shutil
import datetime
import urllib.request
import ssl

DATA_FILE = "data/knowledge_base.json"
BACKUP_DIR = "backups"
LOG_FILE = "data/audit_log.jsonl"

FORBIDDEN_STRINGS = ["TODO", "FIXME", "placeholder", "مقارنة الأوعية", "API_KEY", "SECRET"]

ARABIC_MONTHS = {
    1: "يناير", 2: "فبراير", 3: "مارس", 4: "أبريل",
    5: "مايو", 6: "يونيو", 7: "يوليو", 8: "أغسطس",
    9: "سبتمبر", 10: "أكتوبر", 11: "نوفمبر", 12: "ديسمبر"
}
ARABIC_DAYS = {
    0: "الاثنين", 1: "الثلاثاء", 2: "الأربعاء", 3: "الخميس",
    4: "الجمعة", 5: "السبت", 6: "الأحد"
}

def format_arabic_date(dt: datetime.datetime) -> str:
    day_name = ARABIC_DAYS[dt.weekday()]
    month_name = ARABIC_MONTHS[dt.month]
    return f"{day_name} {dt.day} {month_name} {dt.year}"

def _norm_ar(t: str) -> str:
    t = t.replace("\u0640", "")
    for x in "أإآ":
        t = t.replace(x, "ا")
    t = t.replace("ى", "ي")
    return re.sub(r"\s+", " ", t).strip()

FX_KEYS = {
    "USD": "دولار امريكي", "EUR": "يورو", "GBP": "استرليني", "SAR": "ريال سعودي",
    "AED": "درهم امارات|درهم الامارات", "KWD": "دينار كويتي", "CAD": "دولار كندي",
    "DKK": "كرون دانمرك|كرون دنمارك", "NOK": "كرون نرويجي", "SEK": "كرون سويدي|كرونا سويدي",
    "CHF": "فرنك سويسري", "JPY": "ين ياباني", "AUD": "دولار استرالي",
    "BHD": "دينار بحرين|دينار البحرين", "OMR": "ريال عماني", "QAR": "ريال قطري",
    "JOD": "دينار اردني", "CNY": "يوان صيني|اليوان الصيني", "INR": "روبيه هندي|روبية هندي",
}

def _norm_fx(t: str) -> str:
    t = re.sub(r"[\u200e\u200f\u0640\u064b-\u0652]", "", t)
    t = _norm_ar(t)
    return t.replace("ة", "ه")

def _fx_code(name: str):
    n = _norm_fx(name)
    for code, keys in FX_KEYS.items():
        if any(_norm_fx(k) in n for k in keys.split("|")):
            return code
    return None

NA = "غير متاح"
FX_OK = {}
FX_STATUS_FILE = "data/fx_status.json"

def _fx_val(s: str) -> str:
    """20 Dec 2026 (Mohamed, via main): a value the bank prints appears on the site exactly as printed - a
    published 0 stays 0. Never swap it for «غير متاح» and never correct it here. Only the leading-dot form
    (.584187) is completed to 0.584187 so the number stays readable."""
    s = s.strip()
    if s.startswith("."):
        s = "0" + s
    return s

# 31 Dec 2026: a printed 0 in an FX cell is stored as «غير متاح في المصدر» (main's rule), so the old
# value can be that string too - it is "no figure", not a number to compare against.
_NA_VALUES = (NA, "غير متاح في المصدر")


def _fx_ok(new: str, old: str) -> bool:
    """قيمة جديدة مقبولة إذا كانت غير متاح أو فرقها عن القديمة أقل من 15%. الصفر المنشور قيمة صحيحة."""
    if new in _NA_VALUES:
        return True
    try:
        n = float(new)
    except (TypeError, ValueError):
        return False
    if n < 0:
        return False
    if old in _NA_VALUES:
        return True
    try:
        o = float(old)
    except (TypeError, ValueError):
        return True
    if o == 0:  # a published 0 has no percentage base: any later printed value replaces it
        return True
    return abs(n - o) / o < 0.15

def _fx_get(url: str, label: str):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ar,en;q=0.8",
    })
    try:
        with urllib.request.urlopen(req, timeout=25, context=ssl.create_default_context()) as resp:
            return resp.read().decode("utf-8", errors="ignore")
    except Exception as e:
        print(f"[WARN] تعذر الاتصال بموقع {label}: {e}")
        return None

def _table_rows(html: str):
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.DOTALL):
        cells = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.DOTALL)]
        out.append(cells)
    return out

def fetch_cbe_fx_rates(existing_cbe: dict, cairo_time: datetime.datetime) -> tuple[dict, bool]:
    """أسعار البنك المركزي: كل العملات المنشورة في صفحته الرسمية (شراء/بيع). لا تغيير عند أي خطأ."""
    html = _fx_get("https://www.cbe.org.eg/ar/economic-research/statistics/cbe-exchange-rates", "البنك المركزي")
    if html is None:
        FX_OK["CBE"] = False
        return existing_cbe, False
    rows = {}
    for cells in _table_rows(html):
        if len(cells) == 3 and re.fullmatch(r"\d+\.?\d*", cells[1]) and re.fullmatch(r"\d+\.?\d*", cells[2]):
            code = _fx_code(cells[0])
            if code:
                rows[code] = (_fx_val(cells[1]), _fx_val(cells[2]))
    if not rows:
        print("[WARN] لم يتم العثور على جدول الأسعار في صفحة البنك المركزي (حظر أو تغيير هيكل).")
        FX_OK["CBE"] = False
        return existing_cbe, False
    FX_OK["CBE"] = True
    date_match = re.search(r"(\d{2}/\d{2}/\d{4})", _norm_ar(re.sub(r"<[^>]+>", " ", html)).split("لتاريخ")[-1][:40]) if "لتاريخ" in html else None
    bulletin_date = date_match.group(1) if date_match else None
    changed = False
    out = []
    for curr in existing_cbe.get("currencies", []):
        c = dict(curr)
        hit = rows.get(curr["code"])
        if hit:
            b, s_ = hit
            if _fx_ok(b, curr["buy"]) and _fx_ok(s_, curr["sell"]) and (b, s_) != (curr["buy"], curr["sell"]):
                c["buy"], c["sell"] = b, s_
                changed = True
        out.append(c)
    if changed:
        new_cbe = dict(existing_cbe)
        new_cbe["currencies"] = out
        stamp = f"نشرة {bulletin_date} (CBE)" if bulletin_date else f"{format_arabic_date(cairo_time)} - {cairo_time.strftime('%H:%M')} (CBE)"
        new_cbe["timestamp"] = f"توقيت المصدر: {stamp}"
        return new_cbe, True
    return existing_cbe, False

AR_MONTHS = {1: "يناير", 2: "فبراير", 3: "مارس", 4: "أبريل", 5: "مايو", 6: "يونيو", 7: "يوليو", 8: "أغسطس", 9: "سبتمبر", 10: "أكتوبر", 11: "نوفمبر", 12: "ديسمبر"}

def fetch_bm_fx_rates(existing_bm: dict) -> tuple[dict, bool]:
    """أسعار بنك مصر (بنكنوت وتحويل) من صفحة النشرة الرسمية. لا تغيير عند أي خطأ."""
    html = _fx_get("https://www.banquemisr.com/ar-EG/CAPITAL-MARKETS/Exchange-Rates-and-Currencies", "بنك مصر")
    if html is None:
        FX_OK["BM"] = False
        return existing_bm, False
    m_no = re.search(r"رقم النشرة:\s*(\d{10})", html)
    m_dt = re.search(r"(\d{2})-(\d{2})-(\d{4})\s+(\d{2}):(\d{2}):\d{2}", html)
    rows = {}
    for cells in _table_rows(html):
        if len(cells) == 5 and all(re.fullmatch(r"\d*\.?\d+", c) for c in cells[1:]):
            code = _fx_code(cells[0])
            if code:
                rows[code] = {"cash": (_fx_val(cells[1]), _fx_val(cells[2])), "transfer": (_fx_val(cells[3]), _fx_val(cells[4]))}
    if not (m_no and m_dt and rows):
        print("[WARN] لم يتم العثور على نشرة بنك مصر (حظر أو تغيير هيكل).")
        FX_OK["BM"] = False
        return existing_bm, False
    FX_OK["BM"] = True
    out, changed = [], False
    for curr in existing_bm.get("currencies", []):
        c = dict(curr)
        hit = rows.get(curr["code"])
        if hit:
            for col in ("cash", "transfer"):
                old = curr.get(col, {"buy": NA, "sell": NA})
                b, s_ = hit[col]
                if _fx_ok(b, old["buy"]) and _fx_ok(s_, old["sell"]) and (b, s_) != (old["buy"], old["sell"]):
                    if col == "cash":  # keep the last DIFFERENT recorded rate for the ticker arrows (previous official value only)
                        pv = {k: v for k, v in dict(curr.get("prev", {}).get("cash", {})).items()}
                        if b != old["buy"] and old["buy"] != NA: pv["buy"] = old["buy"]
                        if s_ != old["sell"] and old["sell"] != NA: pv["sell"] = old["sell"]
                        c["prev"] = {"cash": pv}
                    c[col] = {"buy": b, "sell": s_}
                    changed = True
        out.append(c)
    d, mo, y, hh, mm = m_dt.groups()
    stamp = f"توقيت المصدر: نشرة {m_no.group(1)} ({int(d)} {AR_MONTHS[int(mo)]} {y} - {hh}:{mm})"
    if changed or stamp != existing_bm.get("timestamp"):
        new_bm = dict(existing_bm)
        new_bm["currencies"] = out
        new_bm["timestamp"] = stamp
        return new_bm, True
    return existing_bm, False

def _cairo_now():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Africa/Cairo")).replace(microsecond=0)
    except Exception:
        return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=2)).replace(microsecond=0)


def bm_throttled():
    """31 Dec 2026 (Mohamed, via main): banquemisr.com blocks a caller that asks too often, and every failed
    attempt lengthens the block. BM is read at most once every 30 minutes while it is blocking us, and once an
    hour if the block has already lasted an hour. The data is untouched either way - a throttled cycle simply
    does not ask."""
    try:
        st = json.load(open(FX_STATUS_FILE, encoding="utf-8"))
    except Exception:
        return False
    e = st.get("BM") or {}
    now = _cairo_now()
    last = e.get("lastAttemptAt")
    if last:
        try:
            gap = (now - datetime.datetime.fromisoformat(last)).total_seconds() / 60.0
        except Exception:
            gap = 1e9
        since_read = None
        if e.get("readAt"):
            try:
                since_read = (now - datetime.datetime.fromisoformat(e["readAt"])).total_seconds() / 60.0
            except Exception:
                since_read = None
        window = 60 if (since_read is not None and since_read >= 60) else 30
        if int(e.get("failStreak", 0)) > 0 and gap < window:
            print(f"[BM] متخطى: آخر محاولة قبل {int(gap)} دقيقة (نافذة {window} دقيقة بسبب الحجب)")
            return True
    return False


def write_fx_status(data: dict):
    """Heartbeat: when each auto-read FX source was last read successfully (the site hides prices when it is too old)."""
    try:
        from zoneinfo import ZoneInfo
        now = datetime.datetime.now(ZoneInfo("Africa/Cairo")).replace(microsecond=0).isoformat()
    except Exception:
        now = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=2)).replace(microsecond=0, tzinfo=None).isoformat() + "+02:00"
    try:
        st = json.load(open(FX_STATUS_FILE, encoding="utf-8"))
    except Exception:
        st = {}
    st.setdefault("NBE", {"readAt": "2026-11-29T14:29:00+02:00", "auto": False})
    st.setdefault("CIB", {"readAt": "2026-11-29T12:00:00+02:00", "auto": False, "dateOnly": True})
    st.setdefault("QNB", {"readAt": "2026-11-29T12:00:00+02:00", "auto": False, "dateOnly": True})
    for k in ("BM", "CBE"):
        e = st.setdefault(k, {"auto": True, "failStreak": 0})
        e["auto"] = True
        if FX_OK.get(k) == "skip":
            continue  # throttled cycle: not an attempt, so neither the heartbeat nor the streak moves
        e["lastAttemptAt"] = now
        if FX_OK.get(k):
            e["readAt"] = now
            e["failStreak"] = 0
        else:
            e["failStreak"] = int(e.get("failStreak", 0)) + 1
        ts = (data.get("fxRates", {}).get(k, {}) or {}).get("timestamp", "")
        if e.get("bulletin") != ts:
            e["bulletin"] = ts
            e["bulletinSince"] = now
    with open(FX_STATUS_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1, sort_keys=True)

def run_quality_gate(data: dict) -> list:
    errors = []

    raw_text = json.dumps(data, ensure_ascii=False)
    for bad in FORBIDDEN_STRINGS:
        if bad in raw_text:
            errors.append(f"تم اكتشاف نص ممنوع: {bad}")

    for p in data.get("products", []):
        if not p.get("sourceUrl") or not p["sourceUrl"].startswith("http"):
            errors.append(f"المنتج {p.get('id')} بدون رابط مصدر رسمي.")
        if not p.get("reviewedDate"):
            errors.append(f"المنتج {p.get('id')} بدون تاريخ مراجعة.")
        rate = p.get("headlineRate", 0)
        # A product the bank publishes without a rate is in scope: the row carries
        # «غير متاح» in rateDisplay instead of a number (decision, 13 Dec 2026).
        if rate is None or rate == 0:
            rd = p.get("rateDisplay") or ""
            # 14 Dec 2026 (main's decision): a rate the bank publishes only as a corridor
            # formula is shown as the formula, never as a computed number, and stays out of
            # the ranking (headlineRate null). Such a display is valid without «غير متاح».
            formula = ("الكوريدور" in rd) or ("سعر إيداع" in rd)
            if "غير متاح" not in rd and "غير معلن" not in rd and not formula:
                errors.append(f"المنتج {p.get('id')} بدون عائد ولازم rateDisplay يقول غير متاح.")
        elif rate < 0 or rate > 40:
            errors.append(f"عائد غير منطقي ({rate}) في {p.get('id')}.")

    # BM: a row must never cite an older price bulletin than the edition in
    # scripts/bm_bulletin.py (parent instruction, 13 Dec 2026). Bump that
    # constant when the bank reissues, then fix the rows it flags.
    try:
        from bm_bulletin import BM_BULLETIN_DATE
        for p in data.get("products", []):
            if p.get("bankId") != "BM":
                continue
            u = p.get("sourceUrl") or ""
            if "nterest-rates-AR" not in u or "Islamic" in u:
                continue
            if BM_BULLETIN_DATE not in (p.get("sourceLabel") or ""):
                errors.append(f"صف بنك مصر {p.get('id')} بينسب نشرة أقدم من {BM_BULLETIN_DATE}.")
    except ImportError:
        pass

    swift_list = data.get("swiftEntities", [])
    if len(swift_list) != 38:
        errors.append(f"عدد جهات SWIFT هو {len(swift_list)} والمطلوب 38 بالضبط.")

    # 14 Dec 2026: 10b0b2e0 unified the "no figure" wording to «غير متاح في المصدر» across the data, which
    # turned every placeholder SWIFT code into an "invalid code" here and stopped the FX workflow at this gate
    # on every dispatch. Both sentinels mean "the source publishes no code", so both are accepted.
    NO_CODE = ("غير متاح", "غير متاح في المصدر")
    for entity in swift_list:
        code = entity.get("swift", "")
        if code not in NO_CODE and len(code) not in (8, 11):
            errors.append(f"كود SWIFT غير صالح ({code}) للجهة {entity.get('nameAr')}.")

    return errors

def append_log(entry: dict):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def main():
    # 29 Dec 2026: rows linked to the CBE corridor print a figure generated from cbeRates, never a hand-typed
    # one, so a CBE move can never leave them behind. Runs first: the gate and the write below see final numbers.
    import corridor_rates as _corridor_rates
    _corridor_rates.apply()
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    cairo_time = now_utc + datetime.timedelta(hours=2)
    run_id = cairo_time.strftime("%Y%m%d-%H%M")

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 31 Dec 2026 (main): a printed 0 is not a price. Any fetch that returns 0 for a cell is turned into
    # «غير متاح في المصدر» before the file is written, so the page can never show 0.00 next to a currency.
    import fx_zero_na as _fx_zero
    _fx_zero.zero_to_na(data)

    cbe_data = data.get("fxRates", {}).get("CBE", {})
    updated_cbe, cbe_changed = fetch_cbe_fx_rates(cbe_data, cairo_time)
    bm_data = data.get("fxRates", {}).get("BM", {})
    if bm_throttled():
        FX_OK["BM"] = "skip"
        updated_bm, bm_changed = bm_data, False
    else:
        updated_bm, bm_changed = fetch_bm_fx_rates(bm_data)
    fx_changed = cbe_changed or bm_changed
    # 23 Dec 2026 (main): the heartbeat has to reach the site on every successful read, not only
    # when a rate changes. It used to be written to disk and then dropped by the early return, so
    # once the last commit carrying it was 30 minutes old the panel hid fresh prices as «غير متاح».
    try:
        with open(FX_STATUS_FILE, encoding="utf-8") as f:
            _status_before = f.read()
    except Exception:
        _status_before = None
    write_fx_status({"fxRates": {"BM": updated_bm, "CBE": updated_cbe}})
    try:
        with open(FX_STATUS_FILE, encoding="utf-8") as f:
            _status_after = f.read()
    except Exception:
        _status_after = None
    if os.environ.get("FX_ONLY") == "1" and not fx_changed and _status_before == _status_after:
        print("لا تغيير في نشرة البنك المركزي، لا شيء يُنشر.")
        return
    os.makedirs(BACKUP_DIR, exist_ok=True)
    if os.path.exists(DATA_FILE):
        shutil.copy2(DATA_FILE, f"{BACKUP_DIR}/kb_{run_id}.json")
        backups = sorted(os.listdir(BACKUP_DIR))
        for old_b in backups[:-10]:
            os.remove(os.path.join(BACKUP_DIR, old_b))

    if fx_changed:
        if cbe_changed:
            data["fxRates"]["CBE"] = updated_cbe
        if bm_changed:
            data["fxRates"]["BM"] = updated_bm
        data["meta"]["lastUpdated"] = format_arabic_date(cairo_time)

    gate_errors = run_quality_gate(data)
    if gate_errors:
        append_log({
            "run_id": run_id,
            "timestamp": cairo_time.isoformat(),
            "status": "FAILED_GATE",
            "errors": gate_errors
        })
        raise SystemExit(f"فشلت بوابة الفحوصات وتم إيقاف النشر: {gate_errors}")

    data["meta"]["buildMarker"] = f"EGYPT_BANKS_V2_{cairo_time.strftime('%Y_%m_%d_%H%M')}_VERIFIED"

    # 7 Dec 2026 (review): one indent for this file everywhere. The build scripts write it with indent=1,
    # so writing indent=2 here made every sync rewrite all ~3,600 lines and hid the real change in the diff.
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    append_log({
        "run_id": run_id,
        "timestamp": cairo_time.isoformat(),
        "status": "PASSED",
        "fx_changed": fx_changed,
        "marker": data["meta"]["buildMarker"]
    })
    print(f"تم التشغيل بنجاح | تغير أسعار العملات: {fx_changed} | العلامة: {data['meta']['buildMarker']}")

if __name__ == "__main__":
    main()
