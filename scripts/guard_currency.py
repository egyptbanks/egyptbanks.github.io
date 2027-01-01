#!/usr/bin/env python3
"""A product's currency must agree with what its own card says.

1 Jan 2027: usd-midb-cd-3y and usd-midb-cd-5y (MIDBANK's USD certificates) shipped with
currency "EGP" - the id said USD, the bank page said USD, the card label said EGP, so the USD
listing showed them as EGP cards. Nothing in the build compared the two. The same sweep found
three BM Kenana USD accounts, ABE's multi-currency savings account and Arab Bank's DPU in the
same state. This guard reads the published list and fails the build when:
  - the LAST currency token in an id (usd-/eur-/gbp-/sar-) disagrees with the currency field, unless
    the card declares several currencies and carries that field in its list, or
  - the Arabic card text names one foreign currency while the currency field says another.
Exit 1 with the offending ids; publish.py and mk_pages.py run it before writing.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFIX = {"usd": "USD", "eur": "EUR", "gbp": "GBP", "sar": "SAR"}
NAMES = {"USD": ("دولار",), "EUR": ("يورو",), "GBP": ("إسترليني", "استرليني"), "SAR": ("ريال",)}

def load(path):
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        return []
    if isinstance(d, list):
        return d
    return d.get("products", []) or []

def main():
    products = load(os.path.join(ROOT, "data", "products.json"))
    if not products:
        print("currency guard: data/products.json missing or empty")
        return 1
    bad = []
    for p in products:
        pid = p.get("id") or ""
        cur = (p.get("currency") or "").upper()
        toks = [t for t in pid.split("-") if t in PREFIX]
        want = PREFIX[toks[-1]] if toks else None
        multi = [c.upper() for c in (p.get("currencies") or [])]
        if want and cur and cur != want and not (len(multi) > 1 and cur in multi):
            bad.append((pid, cur, "id prefix says %s, currency field says %s" % (want, cur)))
            continue
        text = (p.get("rateDisplay") or "") + " " + (p.get("name") or "")
        if cur and cur in NAMES:
            for other, words in NAMES.items():
                if other == cur:
                    continue
                if any(w in text for w in words) and not any(w in text for w in NAMES[cur]):
                    bad.append((pid, cur, "card text names %s while currency is %s" % (other, cur)))
                    break
    if bad:
        print("currency guard FAILED: %d product(s)" % len(bad))
        for pid, cur, why in bad:
            print("  %-34s currency=%-4s %s" % (pid, cur, why))
        return 1
    print("currency guard OK: %d products, every id prefix and card currency agrees" % len(products))
    return 0

if __name__ == "__main__":
    sys.exit(main())
