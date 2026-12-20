#!/usr/bin/env python3
"""Build preview/calculator/engine.js - the return calculator's calculation engine.

20 Dec 2026 (Mohamed, via main): the return calculator must never re-derive a bank's number by hand. It uses
the site's own calculation code, so the figure a visitor sees here is the figure the homepage card shows.

This script copies the calculation functions out of preview/app.js verbatim (same text, same order), plus the
5 Dec band-parsing overrides that replace some of them at load, and wraps them in a module that the calculator
page loads. Nothing is rewritten; if app.js changes, run this again and the page follows.

    python3 scripts/build_calc_engine.py

Prints the extracted function count and, when node is available, a syntax check.
"""
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "preview", "app.js")
OUT = os.path.join(ROOT, "preview", "calculator", "engine.js")

# the functions the calculator needs, plus everything they call
ROOTS = [
    "expectedReturn", "termMatch", "termOk", "termUnknown", "termHit", "termHitRate", "termParse",
    "termSpecHit", "termTierSpecs", "termLabel", "payoutInfo", "termMonths", "termMonthsWide",
    "termTierCount", "termExtra", "productMinimum", "payOptions", "paySel", "payDefault", "payRateMap",
    "payTableRate", "payCodeOfRow", "bandList", "bandRange", "pickBand", "inBand", "singleRate",
    "tierRates", "tierKind", "segSelIdx", "segTier", "segFloor", "segName", "segRowsOf", "flatOverTerm",
    "excessOf", "investStep", "selTier", "fmtEgp", "parseAmount", "arDigits", "wordsMinimum", "amtNum",
    "rate0", "corridorOf", "rateFromText", "fmtRate", "durFrac", "prodCur", "isFxProduct",
]

CONSTS = '''        const PAY_CODE = { "يومي": "d", "شهري": "m", "ربع سنوي": "q", "نصف سنوي": "s", "سنوي": "y" };
        const PAY_AR = { d: "يومي", m: "شهري", q: "ربع سنوي", s: "نصف سنوي", y: "سنوي" };
        const PAY_ENW = { d: "Daily", m: "Monthly", q: "Quarterly", s: "Semi-annual", y: "Annual" };
        const PAY_ORDER = ["d", "m", "q", "s", "y"];
        const MIN_UNIT = { "مليون": 1000000, "ملايين": 1000000, "ألف": 1000, "آلاف": 1000 };
        const TERM_PARSE_CACHE = new Map();
        const TERM_STAT = { unk: 0 };
        const TIER_SEL = {}, TIER_OPEN = {};
        const PAY_SEL = {};
        let TERM_M = 0, TERM_CHG = false;
        var state_currency = "egp";
        const state = { selectedType: "all", selectedRate: "all", selectedBank: "ALL", selectedMode: "all", amount: 0 };
        let KNOWLEDGE_BASE = { products: [], banks: {}, funds: [] };
        let bandNorm, bandFromText;
        function isEN() { return false; }
        function S(k) { return ""; }
        function segBullet() { return ""; }
'''

EPILOGUE = '''
        root.CALC = {
            setProducts: function (list) { KNOWLEDGE_BASE.products = list; },
            setAmount: function (a) { state.amount = a; },
            setTerm: function (m) { TERM_M = m; },
            setTier: function (id, i) { if (i === undefined || i === null) delete TIER_SEL[id]; else TIER_SEL[id] = i; },
            setPay: function (id, code) { if (!code) delete PAY_SEL[id]; else PAY_SEL[id] = code; },
            clearSel: function () {
                Object.keys(TIER_SEL).forEach(function (k) { delete TIER_SEL[k]; });
                Object.keys(PAY_SEL).forEach(function (k) { delete PAY_SEL[k]; });
            },
            expectedReturn: expectedReturn, termMatch: termMatch, termOk: termOk, termUnknown: termUnknown,
            termHit: termHit, termHitRate: termHitRate, termParse: termParse, termSpecHit: termSpecHit,
            termTierSpecs: termTierSpecs, termLabel: termLabel, productMinimum: productMinimum,
            payOptions: payOptions, payDefault: payDefault, paySel: paySel, payTableRate: payTableRate,
            payoutInfo: payoutInfo, termMonths: termMonths, termMonthsWide: termMonthsWide,
            termExtra: termExtra, bandList: bandList, singleRate: singleRate, tierRates: tierRates,
            tierKind: tierKind, segSelIdx: segSelIdx, flatOverTerm: flatOverTerm, fmtEgp: fmtEgp,
            parseAmount: parseAmount, investStep: investStep, arDigits: arDigits,
            PAY_AR: PAY_AR, PAY_ENW: PAY_ENW, PAY_CODE: PAY_CODE, PAY_ORDER: PAY_ORDER,
            getTerm: function () { return TERM_M; }
        };
})(typeof window !== "undefined" ? window : globalThis);
'''


def main():
    lines = open(SRC, encoding="utf-8").read().split("\n")
    funcs = {}
    i = 0
    while i < len(lines):
        m = re.match(r"^ {8}function (\w+)\s*\(", lines[i])
        if m:
            name = m.group(1)
            depth = 0
            j = i
            started = False
            while j < len(lines):
                for ch in lines[j]:
                    if ch == "{":
                        depth += 1
                        started = True
                    elif ch == "}":
                        depth -= 1
                if started and depth == 0:
                    break
                j += 1
            funcs[name] = (i, j)
            i = j + 1
        else:
            i += 1

    missing = [r for r in ROOTS if r not in funcs]
    if missing:
        sys.exit("missing functions in app.js: %s" % ", ".join(missing))

    need = set()
    stack = list(ROOTS)
    while stack:
        n = stack.pop()
        if n in need or n not in funcs:
            continue
        need.add(n)
        body = "\n".join(lines[funcs[n][0]:funcs[n][1] + 1])
        for m in re.finditer(r"\b([A-Za-z_]\w*)\s*\(", body):
            c = m.group(1)
            if c in funcs and c not in need:
                stack.append(c)

    chunks = []
    for n in sorted(need, key=lambda x: funcs[x][0]):
        a, b = funcs[n]
        chunks.append("\n".join(lines[a:b + 1]))

    # the 5 Dec band-parsing overrides (bandNorm / amtNum / bandRange / bandFromText) replace the
    # definitions above when app.js loads, so the copy must carry them too, in the same order.
    ov_start = bft = ov_end = None
    for idx, line in enumerate(lines):
        if ov_start is None and re.match(r"^ {8}bandNorm = function", line):
            ov_start = idx
        if ov_start is not None and bft is None and re.match(r"^ {8}bandFromText = function", line):
            bft = idx
        if bft is not None and idx > bft and re.match(r"^ {8}\};", line):
            ov_end = idx
            break
    if ov_start is None or ov_end is None:
        sys.exit("could not find the band-parsing override block in app.js")
    overrides = "\n".join(lines[ov_start:ov_end + 1])
    for need_name in ("bandNorm = function", "bandRange = function", "bandFromText = function", "amtNum = function"):
        if need_name not in overrides:
            sys.exit("override block is incomplete: %s" % need_name)

    header = (
        "/* Return calculator engine - generated by scripts/build_calc_engine.py from preview/app.js.\n"
        "   Do not edit by hand: every function below is a verbatim copy of the site's own calculation code\n"
        "   (%d functions + the 5 Dec band-parsing overrides), so the calculator and the product cards can\n"
        "   never disagree about a bank's published figure. */\n" % len(need)
    )
    src = header + "(function (root) {\n" + CONSTS + "\n" + "\n".join(chunks) + "\n\n" + overrides + "\n" + EPILOGUE
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(src)
    print("engine.js: %d functions, %d bytes" % (len(need), len(src.encode("utf-8"))))

    node = shutil.which("node")
    if node:
        r = subprocess.run([node, "--check", OUT], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit("syntax check failed:\n" + r.stderr)
        print("syntax check: ok")


if __name__ == "__main__":
    main()
