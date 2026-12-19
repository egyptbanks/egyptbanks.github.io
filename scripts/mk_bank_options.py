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
SEL2 = re.compile(r'(<select id="cb-bank"[^>]*>)(.*?)(</select>)', re.S)
OPT = re.compile(r'<option value="([^"]*)"([^>]*)>(.*?)</option>', re.S)


def counts():
    """Products per bank, counted the way the page ends up with them: an id that appears in egp_extra
    replaces the knowledge_base row instead of adding a second one."""
    seen = {}
    for path in (EXTRA, KB):
        try:
            d = json.load(open(path, encoding="utf-8"))
        except Exception:
            continue
        for p in (d.get("products") or []):
            pid, b = p.get("id"), p.get("bankId")
            if b and pid not in seen:
                seen[pid] = b
    c = {}
    for b in seen.values():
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
        page2, calc_changed = fill_calculator(page, ordered, cnt)
        if calc_changed:
            io.open(PAGE, "w", encoding="utf-8").write(page2)
        print("picker options already prerendered:", len(ordered), "| calculator picker:", "written" if calc_changed else "already current")
        return
    page = page[:m.start(2)] + new_body + page[m.end(2):]
    page, calc_changed = fill_calculator(page, ordered, cnt)
    io.open(PAGE, "w", encoding="utf-8").write(page)
    print("picker options prerendered:", len(ordered), "| calculator picker:", "written" if calc_changed else "already current",
          "| order:", ", ".join("%s(%d)" % (v, cnt.get(v, 0)) for v, _, _ in ordered[:6]), "...")


def fill_calculator(page, ordered, cnt):
    """The calculator has its own bank picker and it was empty in the markup, so a visitor who opened it
    before the data files arrived saw only the banks knowledge_base knows (14 of 36). It now ships with the
    same list the grid filter ships with: title, «جميع البنوك», then the banks that carry products."""
    m = SEL2.search(page)
    if not m:
        return page, False
    head, body, tail = m.group(1), m.group(2), m.group(3)
    banks = [o for o in ordered if o[0] not in ("", "ALL") and cnt.get(o[0], 0) > 0]
    title = [o for o in ordered if o[0] == ""] or [("", "", "اختر البنك من هنا")]
    allopt = [o for o in ordered if o[0] == "ALL"]
    final = title + allopt + banks
    new_body = "\n" + "".join('                            <option value="%s"%s>%s</option>\n' % (v, a, t) for v, a, t in final) + "                        "
    if new_body == body:
        return page, False
    return page[:m.start(2)] + new_body + page[m.end(2):], True


if __name__ == "__main__":
    main()
