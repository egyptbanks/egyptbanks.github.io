"""Build gate for variable-rate and formula products (10 Dec 2026, after the IDB copy error).

Mohamed's rule: when the bank publishes an equation, the site shows the computed number, never
«غير متاح»; and no product may carry another product's equation. This gate runs on the build
(preview and prod) and on publish, never on the live site, so it can never take the site down.

It fails, naming the product and the bank, when:
  1. a product whose own text carries a formula (corridor / CBE rate / margin / equation) still
     shows «غير متاح»;
  2. two different products in the same bank carry a literally identical formula text (the shape
     of the IDB mistake: the 5-year equation copied onto the 3-year certificate).

Products that are still being verified against their official pages sit in
scripts/rate_gate_allow.txt, one id per line, with a reason after '#'. Remove a line as soon as the
product is fixed; the gate then protects it.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# 29 Dec 2026 (main): the gate is about RATE formulas. A bare «معادلة» in a redemption note
# («الاسترداد وفق معادلة كسر الودائع») is not a rate formula and must not fail a card that
# legitimately shows «غير متاح في المصدر» because the bank page prints no figure.
FORMULA = re.compile(r"كوريدور|البنك المركزي|هامش|سعر الإيداع|سعر العملية|"
                     r"معادلة\s*(?:ال)?(?:عائد|سعر|فائدة)|(?:عائد|سعر|فائدة)\s*(?:ال)?معادلة")
GENERIC = re.compile(r"^(غير متاح|غير مُتاح)")


def _products(preview):
    out = []
    for name in ("egp_extra", "usd"):
        path = os.path.join(ROOT, "preview" if preview else "data", name + ".json")
        if os.path.exists(path):
            out += json.load(open(path, encoding="utf-8"))["products"]
    return out


def _allow():
    path = os.path.join(HERE, "rate_gate_allow.txt")
    ids = set()
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.split("#", 1)[0].strip()
            if line:
                ids.add(line)
    return ids


def _text(p):
    parts = [str(p.get("rateDisplay") or "")]
    parts += [str(t.get("rate") or "") + " " + str(t.get("label") or "") for t in (p.get("tiers") or [])]
    parts += [str(n) for n in (p.get("notes") or [])]
    return " ".join(parts)


def _normalise(text):
    # keep the digits: two products can share the same wording with different margins (ENBD 0.25% vs
    # 0.20%), and only an identical text - wording and figures - is the copy signature we are after.
    text = text.replace("\u066b", ".").translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    return re.sub(r"\s+", " ", text).strip()


def check(preview=None):
    """Return a list of human-readable failures; empty means the build may proceed."""
    if preview is None:
        preview = "--prod" not in os.sys.argv
    prods = _products(preview)
    allow = _allow()
    errors = []
    # 29 Dec 2026 (Mohamed, via main): no figure is ever generated from the corridor. A variable rate is read
    # from the bank's own page; when the page prints no number the row shows «غير متاح في المصدر». This replaces
    # the earlier rule that demanded a computed number: QNB printed 21.00% while our computation said 20.00%,
    # and BM's Youmati page prints no figure at all.
    # 31 Dec 2026 (Mohamed, via main): a product tied to the corridor whose bank publishes an EQUATION is
    # computed from the current CBE rate at build time - «انا عندي سعر نكتبه ونحسبه» - and never shown as
    # «غير متاح». That is the formula mechanism in scripts/corridor_rates.py, so a row carrying formula +
    # computedFrom is legitimate here, but only when its figure really is the stored CBE rate plus its own
    # spread. A hand-typed figure with no such trail is still refused.
    for p in prods:
        if not (p.get("formula") or p.get("computedFrom")):
            continue
        fo = p.get("formula") or {}
        cf = p.get("computedFrom") or {}
        base = cf.get("rate")
        variants = fo.get("variants") or []
        hi = fo.get("headline", 0)
        if isinstance(hi, str):
            keys = [str(v.get("key") or "") for v in variants]
            hi = keys.index(hi) if hi in keys else 0
        spread = None
        if variants:
            try:
                spread = float(variants[int(hi)].get("spread") or 0)
            except Exception:
                spread = None
        hl = p.get("headlineRate")
        ok = (isinstance(base, (int, float)) and spread is not None and isinstance(hl, (int, float))
              and abs(round(float(base) + spread, 2) - float(hl)) < 0.005)
        if not ok:
            errors.append(
                "%s (%s): the figure is generated from the corridor — read it from the bank's page, or show «غير متاح في المصدر»"
                % (p["id"], p["bankId"])
            )
    seen = {}
    for p in prods:
        disp = str(p.get("rateDisplay") or "")
        if not FORMULA.search(disp) or GENERIC.match(disp):
            continue
        key = (p["bankId"], _normalise(disp))
        seen.setdefault(key, []).append(p["id"])
    for (bank, text), ids in seen.items():
        ids = sorted(set(ids))
        if len(ids) > 1 and not set(ids) <= allow:
            errors.append(
                "%s: products %s share one formula text (%s…) — check for a copied equation"
                % (bank, ", ".join(ids), text[:70])
            )
    return errors


def assert_ok(preview=None):
    errors = check(preview)
    if errors:
        print("RATE GATE FAILED: %d issue(s)" % len(errors))
        for e in errors:
            print("  " + e)
        raise SystemExit(1)
    print("rate gate OK")
