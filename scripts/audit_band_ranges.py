#!/usr/bin/env python3
"""13 Dec 2026 (Mohamed, via main): every published tier band must come out the right way round.

The calculator reads an amount band from the bank's own tier label. One label - «من 500 إلى مليون جنيه»
on the nine Banque Misr term deposits - parsed to 500,000,000 to 1,000,000, so every amount up to a
million fell outside every band and the card said the amount was not in any published band. The build
now walks every tier of every product and refuses a band that ends below where it starts, or a label
that reads like a money range but cannot be parsed at all.
"""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "preview", "index.html")
DATA = ["preview/egp_extra.json", "preview/usd.json"]

def band_block(html):
    i = html.find("bandNorm = function")
    j = html.find("bandFromText = function", i)
    k = html.find("\n        };", j)
    if i < 0 or j < 0 or k < 0:
        sys.exit("band reader not found in %s" % HTML)
    return html[i:k + len("\n        };")]

def products():
    out = []
    for rel in DATA:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            continue
        d = json.load(open(p, encoding="utf-8"))
        for item in d.get("products") or []:
            for t in item.get("tiers") or []:
                out.append((item.get("id") or "?", str(t.get("label") or "")))
    return out

def main():
    html = open(HTML, encoding="utf-8").read()
    rows = products()
    labels = sorted({l for _, l in rows})
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
        js = fh.name
        fh.write("const fs=require('fs');\nlet bandNorm, amtNum, bandRange, bandFromText;\n")
        fh.write(band_block(html))
        fh.write("\nconst labels=JSON.parse(fs.readFileSync('%s','utf8'));\n" % "/tmp/_band_labels.json")
        fh.write("const out={};\nfor(const l of labels){try{out[l]=bandRange(l);}catch(e){out[l]='ERR '+e.message;}}\n")
        fh.write("console.log(JSON.stringify(out));\n")
    json.dump(labels, open("/tmp/_band_labels.json", "w", encoding="utf-8"), ensure_ascii=False)
    res = subprocess.run(["node", js], capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit("band probe failed: " + res.stderr.strip()[:400])
    parsed = json.loads(res.stdout)

    DUR = re.compile(r"شهر|سنة|سنوات|أسبوع|يوم|شهور|سنين")
    MONEY = re.compile(r"جم|جنيه|دولار|ألف|مليون|شريحة")
    RANGEY = re.compile(r"^(من|فوق|أكثر من|زيادة عن|أقل من|حتى|لغاية|شريحة)\b")

    inverted, unparsed = [], []
    for label in labels:
        r = parsed.get(label)
        if isinstance(r, str):
            unparsed.append((label, r)); continue
        if not r:
            if RANGEY.match(label) and re.search(r"\d", label) and not (DUR.search(label) and not MONEY.search(label)):
                unparsed.append((label, "no band"))
            continue
        lo, hi = r.get("lo"), r.get("hi")
        if isinstance(lo, (int, float)) and isinstance(hi, (int, float)) and hi != float("inf") and lo > hi:
            ids = sorted({i for i, l in rows if l == label})
            inverted.append((label, lo, hi, ids))

    for label, lo, hi, ids in inverted:
        print("INVERTED  %s -> lo=%s hi=%s  (%s)" % (label, lo, hi, ", ".join(ids[:4])))
    for label, why in unparsed:
        print("UNPARSED  %s  (%s)" % (label, why))
    print("bands: %d labels over %d tiers | inverted %d | unparsed %d" % (len(labels), len(rows), len(inverted), len(unparsed)))
    return 1 if (inverted or unparsed) else 0

if __name__ == "__main__":
    sys.exit(main())
