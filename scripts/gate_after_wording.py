#!/usr/bin/env python3
"""14 Dec 2026 (main, for Mohamed): run the site's own quality gate on the CURRENT data before committing.

Why: commit 10b0b2e0 rewrote «غير متاح» to «غير متاح في المصدر» across the data. The data was fine, but
update_and_build.run_quality_gate compares that literal, so it treated every placeholder SWIFT code as
invalid and the FX workflow stopped at the gate on every dispatch. A wording change has to pass the gates
that read the wording, not only the data.

Usage: python3 scripts/gate_after_wording.py [--fix-hint]
Exit 0 = the gate is clean; 1 = the gate would block the next publish (errors printed).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def main():
    os.chdir(ROOT)
    import update_and_build as u
    errs = []
    for path in ("data/knowledge_base.json", "preview/knowledge_base.json"):
        if not os.path.exists(path):
            continue
        data = json.load(open(path, encoding="utf-8"))
        for e in u.run_quality_gate(data):
            errs.append("%s: %s" % (path, e))
    if errs:
        print("GATE WOULD BLOCK (%d):" % len(errs))
        for e in errs[:20]:
            print("  -", e)
        return 1
    print("gate clean on the current data")
    return 0


if __name__ == "__main__":
    sys.exit(main())
