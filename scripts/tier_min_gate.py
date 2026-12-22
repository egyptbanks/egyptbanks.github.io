"""Fails the build when a card publishes a minimum inside its rows but not in its own «الحد الأدنى».

23 Dec 2026 (Mohamed, via main): FABMISR's «شهادة الوكالة» printed «غير متاح في المصدر» in the minimum field
while its own tier rows published «(حد أدنى 100,000 جم)», so the calculator could not place the amount and
answered «غير متاح لهذه الشريحة في المصدر». The minimum a card's rows publish is the minimum the card has.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ("data/products.json", "preview/data/products.json", "data/egp_extra.json",
         "preview/egp_extra.json", "preview/egp_extra.json")
NA = "غير متاح في المصدر"
MIN = re.compile(r"حد\s*أدنى\s*([\d,]{3,})")


def rows(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    p = d.get("products") or []
    return p if isinstance(p, list) else list(p.values())


def main():
    problems = []
    seen = set()
    for rel in FILES:
        for p in rows(os.path.join(ROOT, rel)):
            pid = p.get("id")
            if not pid or pid in seen:
                continue
            seen.add(pid)
            mins = set()
            for t in (p.get("tiers") or []):
                m = MIN.search(str(t.get("label") or ""))
                if m:
                    mins.add(int(m.group(1).replace(",", "")))
            if not mins:
                continue
            declared = str(p.get("minAmount") or "")
            if not declared.strip() or NA in declared:
                problems.append((rel, pid, sorted(mins), declared))
    if problems:
        print("tier minimum gate STOP: %d card(s) publish a minimum in their rows but not in their own field" % len(problems))
        for rel, pid, mins, declared in problems[:15]:
            print("   %s %s: rows publish %s, card says «%s»" % (os.path.basename(rel), pid, mins, declared))
        return 1
    print("tier minimum gate OK: every card's minimum matches what its rows publish (%d products)" % len(seen))
    return 0


if __name__ == "__main__":
    sys.exit(main())
