"""One slice per bank for the first visit.

The daily file data/egp_extra.json (about 1.16 MB) is what «جميع البنوك» needs, but a visitor who has
already picked a bank needs only that bank's rows to see cards. This writes data/egp_extra/<BANK>.json:
the same products in the same order, the overrides that belong to them, and the small parts the page
needs whatever the bank (bank labels, funds, SWIFT overrides) so nothing on screen depends on the rest.

Run it after any change to data/egp_extra.json. publish.py calls it, so a publish can never leave a
slice behind the full file.
"""
import collections
import json
import os

SRC = "data/egp_extra.json"
OUT_DIR = "data/egp_extra"
PREV_DIR = "preview/egp_extra"


def _kb_bank_of():
    """id -> bankId for the products that live in knowledge_base.json (the slice needs their overrides)."""
    try:
        kb = json.load(open("data/knowledge_base.json", encoding="utf-8"))
    except Exception:
        return {}
    return {p.get("id"): p.get("bankId") for p in (kb.get("products") or []) if p.get("id")}


def main():
    d = json.load(open(SRC, encoding="utf-8"))
    # 21 Dec 2026: the preview tree stages corrections in preview/egp_extra.json, so its slices are cut from
    # that file - otherwise a bank's slice rebuilt from the published file put the old rows back on the preview.
    _prev_src = os.path.join(os.path.dirname(PREV_DIR.rstrip("/")) or ".", "egp_extra.json")
    d_prev = json.load(open(_prev_src, encoding="utf-8")) if os.path.exists(_prev_src) else d
    products = d.get("products") or []
    overrides = d.get("overrides") or {}
    funds = d.get("funds") or []
    banks = d.get("banks") or {}
    meta = d.get("meta") or {}

    by_bank = collections.OrderedDict()
    for p in products:
        b = p.get("bankId")
        if not b:
            continue
        by_bank.setdefault(b, []).append(p)

    kb_bank = _kb_bank_of()
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)

    written = []
    for bank, rows in by_bank.items():
        own = {p.get("id") for p in rows}
        own_overrides = {k: v for k, v in overrides.items() if k in own or kb_bank.get(k) == bank}
        payload = {
            "meta": dict(meta, sliceOf="egp_extra", bank=bank, productCount=len(rows)),
            "bank": bank,
            "products": rows,
            "overrides": own_overrides,
            # everything below is bank-independent on purpose: the page draws the picker labels, the funds
            # section and the SWIFT table from these, and a slice must never change what they show.
            "funds": funds,
            "banks": banks,
            "swiftOverrides": d.get("swiftOverrides") or {},
            "swiftExtra": d.get("swiftExtra") or [],
        }
        text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        for folder in (OUT_DIR,):
            path = os.path.join(folder, "%s.json" % bank)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        written.append((bank, len(rows), len(text)))
    # the preview tree is cut from the staged file (preview/egp_extra.json), so a preview-only correction
    # cannot be undone by a build that reads the published one
    if d_prev is not d:
        _by = collections.OrderedDict()
        for p_ in (d_prev.get("products") or []):
            b_ = p_.get("bankId")
            if b_: _by.setdefault(b_, []).append(p_)
        _ov = d_prev.get("overrides") or {}
        for bank, rows in _by.items():
            own = {p_.get("id") for p_ in rows}
            payload = {
                "meta": dict(d_prev.get("meta") or {}, sliceOf="egp_extra", bank=bank, productCount=len(rows)),
                "bank": bank, "products": rows,
                "overrides": {k: v for k, v in _ov.items() if k in own or kb_bank.get(k) == bank},
                "funds": d_prev.get("funds") or [], "banks": d_prev.get("banks") or {},
                "swiftOverrides": d_prev.get("swiftOverrides") or {}, "swiftExtra": d_prev.get("swiftExtra") or [],
            }
            with open(os.path.join(PREV_DIR, "%s.json" % bank), "w", encoding="utf-8") as fh:
                fh.write(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))

    written.sort(key=lambda r: -r[1])
    total = sum(r[2] for r in written)
    print("bank slices: %d files, %d products, %.1f KB total (largest: %s %d products %.1f KB)"
          % (len(written), sum(r[1] for r in written), total / 1024.0,
             written[0][0] if written else "-", written[0][1] if written else 0,
             written[0][2] / 1024.0 if written else 0))
    full = os.path.getsize(SRC)
    print("full file: %.1f KB | a first visit now reads one slice instead of the full file" % (full / 1024.0))
    return written


if __name__ == "__main__":
    main()
