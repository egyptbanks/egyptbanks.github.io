# -*- coding: utf-8 -*-
"""Every key in data/egp_extra.json's overrides must be a live product id.

21 Dec 2026 (main, on the 23-row review): ten overrides were still keyed to ids that had been re-carded
(bm-qemma-monthly, dep-scb-td-standard, ...), so the calculator read them by id, found nothing, and the
amount bands / payout picker / source label they carry were silently dropped. This refuses a publish that
would ship such an entry again.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def dead_keys():
    ex = json.load(open(os.path.join(ROOT, "data/egp_extra.json"), encoding="utf-8"))
    pr = json.load(open(os.path.join(ROOT, "data/products.json"), encoding="utf-8"))
    ps = pr["products"] if isinstance(pr, dict) else pr
    ids = {p["id"] for p in ps}
    ov = ex.get("overrides") or {}
    return [k for k in ov if k not in ids]


def assert_ok(verbose=True):
    dead = dead_keys()
    if dead:
        print("OVERRIDE GATE STOP: %d override(s) keyed to ids that no product carries:" % len(dead))
        for k in dead:
            print("   ", k)
        sys.exit(1)
    if verbose:
        print("override gate OK: every override key is a live product id")


if __name__ == "__main__":
    assert_ok()
