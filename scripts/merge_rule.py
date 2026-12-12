"""One rule for duplicate product ids across the data files: the row with the newest reviewedDate wins.
Found 12 Dec 2026: 699 ids lived in more than one file and 25 of them carried a different rateDisplay, with
the winner decided by file order (kb -> egp_extra -> usd -> fx), so a stale copy could win on one page and
the fresh copy on another. Dates are Arabic month names, e.g. '10 ديسمبر 2026'."""
import re
_AR_MONTHS = {"يناير": 1, "فبراير": 2, "مارس": 3, "أبريل": 4, "ابريل": 4, "مايو": 5, "يونيو": 6,
              "يوليو": 7, "أغسطس": 8, "اغسطس": 8, "سبتمبر": 9, "أكتوبر": 10, "اكتوبر": 10,
              "نوفمبر": 11, "ديسمبر": 12}

def date_key(p):
    """(year, month, day) from reviewedDate; (0,0,0) when the row carries no usable date."""
    s = str((p or {}).get("reviewedDate") or "")
    m = re.search(r"(\d{1,2})\s+(\S+)\s+(\d{4})", s)
    if m and m.group(2) in _AR_MONTHS:
        return (int(m.group(3)), _AR_MONTHS[m.group(2)], int(m.group(1)))
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return (int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return (0, 0, 0)

def merge_newest(rows):
    """Keep one row per id: the newest reviewedDate. Ties keep the later row (file order)."""
    by = {}
    for p in rows:
        if not isinstance(p, dict) or not p.get("id"):
            continue
        cur = by.get(p["id"])
        if cur is None or date_key(p) >= date_key(cur):
            by[p["id"]] = p
    return by

def conflicts(rows):
    """Ids where two rows disagree on rateDisplay and neither is clearly newer: same (or missing) date."""
    seen = {}
    for p in rows:
        if not isinstance(p, dict) or not p.get("id"):
            continue
        seen.setdefault(p["id"], []).append(p)
    out = []
    for pid, group in seen.items():
        vals = {str(p.get("rateDisplay")) for p in group}
        if len(vals) < 2:
            continue
        dates = [date_key(p) for p in group]
        newest = max(dates)
        tops = [p for p, d in zip(group, dates) if d == newest]
        if len({str(p.get("rateDisplay")) for p in tops}) > 1:
            out.append((pid, newest, [(str(p.get("rateDisplay"))[:60], p.get("reviewedDate")) for p in tops]))
    return out
