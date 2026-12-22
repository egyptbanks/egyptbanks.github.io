#!/usr/bin/env python3
"""Holds a published row that turns back into «غير متاح في المصدر».

23 Dec 2026 (Mohamed, via main): the corpus log for SAIB's «أهلًا» deposit showed the same row flipping from
«غير متاح في المصدر» to a rate and back more than once in one evening, without the bank changing its table.
The existing rate_consistency_gate only catches the impossible pair (unavailable + a full tier table); it
cannot see a row that goes unavailable *and* drops its tiers at the same time, which is exactly how a bad
read slips through.

This gate compares every row against the last state that actually published (data/rate_snapshot.json). A row
that was available and is now unavailable stops the build, unless the row itself carries a confirmation of a
real official read: `naConfirmedAt` (ISO timestamp) newer than the snapshot for that row. The snapshot is
written after a successful publish, so "last verified" always means "what the site is actually serving".

Usage:  python3 scripts/rate_snapshot_gate.py            # check (exit 1 stops the publish)
        python3 scripts/rate_snapshot_gate.py --snapshot # record the current state (publish succeeded)
"""
import json
import os
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = os.path.join(ROOT, "data/rate_snapshot.json")
NA = "غير متاح في المصدر"
FILES = ("data/products.json", "data/egp_extra.json")


def rows(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    p = d.get("products") or []
    return p if isinstance(p, list) else list(p.values())


def state_of(p):
    disp = str(p.get("rateDisplay") or "")
    tiers = p.get("tiers") or []
    with_rate = sum(1 for t in tiers if "%" in str(t.get("rate") or ""))
    return {
        "available": NA not in disp,
        "tiers": with_rate,
        "rateDisplay": disp[:120],
    }


def parse_ts(s):
    s = str(s or "").strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(s[: len(fmt) + 2].strip(), fmt)
        except ValueError:
            continue
    return None


def load_snapshot():
    if not os.path.exists(SNAP):
        return {}
    try:
        with open(SNAP, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def current_rows():
    seen = {}
    for rel in FILES:
        for p in rows(os.path.join(ROOT, rel)):
            pid = p.get("id")
            if pid:
                seen[pid] = p
    return seen


def check():
    snap = load_snapshot()
    if not snap:
        print("rate snapshot gate: no snapshot yet - first run records one")
        return 0
    flips = []
    for pid, p in current_rows().items():
        prev = snap.get(pid)
        if not prev or not prev.get("available"):
            continue
        now = state_of(p)
        if now["available"]:
            continue
        confirmed = parse_ts(p.get("naConfirmedAt"))
        saved = parse_ts(prev.get("savedAt"))
        if confirmed and (saved is None or confirmed > saved):
            continue  # a real read of the official page says the rate is gone
        flips.append((pid, prev.get("rateDisplay", "")[:70], now["rateDisplay"][:70], now["tiers"]))
    if flips:
        print("rate snapshot gate STOP: %d row(s) turned back to «غير متاح في المصدر» without a confirmed read" % len(flips))
        for pid, was, now, tiers in flips[:10]:
            print("   %s: was «%s» -> now «%s» (tiers %d)" % (pid, was, now, tiers))
        print("   to publish it, read the bank's official page and set naConfirmedAt on the row")
        return 1
    print("rate snapshot gate OK: %d rows compared, no unconfirmed availability flip" % len(snap))
    return 0


def write_snapshot():
    now = datetime.now().replace(microsecond=0).isoformat()
    out = {}
    for pid, p in current_rows().items():
        st = state_of(p)
        st["savedAt"] = now
        out[pid] = st
    os.makedirs(os.path.dirname(SNAP), exist_ok=True)
    with open(SNAP, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=0, sort_keys=True)
    print("rate snapshot written: %d rows at %s" % (len(out), now))
    return 0


def main():
    if "--snapshot" in sys.argv:
        return write_snapshot()
    return check()


if __name__ == "__main__":
    sys.exit(main())
