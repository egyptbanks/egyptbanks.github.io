"""The 36 picker options, prerendered into the page at build time in the order the page itself uses.

Today the <select> ships in a fixed hand-written order and applyCurrency() re-sorts it on every load: the
title option, «جميع البنوك», then the banks by how many products they carry. That re-sort is what the
visitor's finger can land in the middle of. This writes the final order into the page, so the list the
visitor sees before any script runs is the list they see after it.

The order must match applyCurrency() exactly: sort by product count descending, ties keeping the order
the options already have (Array.prototype.sort is stable).
"""
import io
import json
import re

PAGE = "scripts/base_index.html"
KB = "data/knowledge_base.json"
EXTRA = "data/egp_extra.json"
SEL = re.compile(r'(<select id="bank-select"[^>]*>)(.*?)(</select>)', re.S)
OPT = re.compile(r'<option value="([^"]*)"([^>]*)>(.*?)</option>', re.S)


def counts():
    c = {}
    for path in (KB, EXTRA):
        try:
            d = json.load(open(path, encoding="utf-8"))
        except Exception:
            continue
        for p in (d.get("products") or []):
            b = p.get("bankId")
            if b:
                c[b] = c.get(b, 0) + 1
    return c


def main():
    page = io.open(PAGE, encoding="utf-8").read()
    m = SEL.search(page)
    assert m, "no bank-select in the page"
    head, body, tail = m.group(1), m.group(2), m.group(3)
    opts = OPT.findall(body)
    assert opts, "no options"
    cnt = counts()
    title = [o for o in opts if o[0] == ""]
    allopt = [o for o in opts if o[0] == "ALL"]
    banks = [o for o in opts if o[0] not in ("", "ALL")]
    assert len(title) <= 1 and len(allopt) == 1, (len(title), len(allopt))
    # stable sort by count, descending - the same thing the page does at runtime
    banks.sort(key=lambda o: -cnt.get(o[0], 0))
    ordered = title + allopt + banks
    new_body = "\n" + "".join('                            <option value="%s"%s>%s</option>\n' % (v, a, t) for v, a, t in ordered) + "                        "
    if new_body == body:
        print("picker options already prerendered:", len(ordered))
        return
    page = page[:m.start(2)] + new_body + page[m.end(2):]
    io.open(PAGE, "w", encoding="utf-8").write(page)
    print("picker options prerendered:", len(ordered), "| order:", ", ".join("%s(%d)" % (v, cnt.get(v, 0)) for v, _, _ in ordered[:6]), "...")


if __name__ == "__main__":
    main()
