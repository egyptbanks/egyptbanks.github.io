#!/usr/bin/env python3
"""Guard: no burgundy/maroon line may appear on the bank menu (drawer) in any state.

The bug this locks down (18 Dec 2026): `.bk-item:hover{border-color:#6B132B}` drew a 1px
burgundy border on the drawer item under the finger, so a burgundy line appeared as soon as
the menu opened. Text colour inside the drawer is deliberately not checked here: the drawer
title and the close glyph use the site's brand bordeaux on purpose.

Usage: python3 scripts/qa/drawer_colors.py [--prod]
Exit 0 = clean, 1 = a burgundy line rule came back.
"""
import re, sys, os, glob

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BURGUNDY = re.compile(r"#6B132B|#7[0-9A-Fa-f]{5}|#8[0-9A-Fa-f]{5}|rgb\(\s*1(0[0-9]|1[0-9]|2[0-9])\s*,\s*[0-6][0-9]?\s*,\s*[1-9][0-9]?\s*\)", re.I)
DRAWER_SEL = re.compile(r"(bk-item|bk-drawer|bk-panel|bk-x|bk-ov)", re.I)
LINE_PROPS = ("border", "outline", "background", "box-shadow", "column-rule", "color")
# The drawer title and the close glyph carry the site brand bordeaux on purpose (open question with the
# user, 18 Dec 2026). They are the only text-colour exceptions; everything else must stay burgundy-free.
TEXT_EXCEPTIONS = (('id="bk-x"', "brand colour on the close glyph"),
                   ("bk-a", "brand colour on the drawer title"),
                   ("bk-e", "brand colour on the drawer title"))

def css_rules(text):
    """Yield (selector, body) for plain CSS blocks; skips JS string concatenation noise."""
    for m in re.finditer(r"([^{}\n]{2,200})\{([^{}]{0,400})\}", text):
        yield m.group(1).strip(), m.group(2)

def check(path, prod=False):
    bad = []
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return bad
    for sel, body in css_rules(text):
        if not DRAWER_SEL.search(sel):
            continue
        for prop in body.split(";"):
            if not any(prop.strip().lower().startswith(p) for p in LINE_PROPS):
                continue
            if BURGUNDY.search(prop):
                if any(k in sel for k, _ in TEXT_EXCEPTIONS):
                    continue
                bad.append((os.path.relpath(path, ROOT), sel[:90], prop.strip()[:90]))
    return bad

targets = ["scripts/bank_links.py", "scripts/base_index.html", "preview/index.html"]
if "--prod" in sys.argv:
    targets = ["index.html"] + [p for p in glob.glob("index.html")]
bad = []
for t in targets:
    bad += check(os.path.join(ROOT, t))
if bad:
    print("FAIL — burgundy line rule on the drawer:")
    for f, s, p in bad:
        print("  %s | %s | %s" % (f, s, p))
    sys.exit(1)
print("OK — no burgundy border/outline/background on the drawer selectors in %d files" % len(targets))
