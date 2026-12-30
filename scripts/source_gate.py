#!/usr/bin/env python3
"""31 Dec 2026 (Mohamed, via main): the only allowed source is the bank's own page.

Two things stop the build here:
  1. a card whose sourceUrl is not on its bank's own domain (data/official_domains.json), so nothing can be
     published with a link that leads somewhere other than the bank;
  2. the words «السجل المركزي» anywhere in a file the site serves - a label that names an internal register
     instead of the bank's page. The register is not a source and must not appear on the site at all.

Usage: python3 scripts/source_gate.py     # exit 1 stops the publish
"""
import json
import os
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAD_WORDS = "السجل المركزي"
# what the site actually serves (Jekyll excludes docs/, scripts/, backups/)
SKIP_DIRS = {"docs", "scripts", "backups", ".git", "node_modules", "preview/curtest"}
SCAN_EXT = (".json", ".html", ".txt", ".js", ".xml", ".webmanifest")


def load(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)


def rows():
    out = []
    for f in ("data/products.json",):
        d = load(f)
        out += d.get("products") or []
    return out


def domain_problems():
    dom = load("data/official_domains.json")["banks"]
    bad = []
    for p in rows():
        u = p.get("sourceUrl") or ""
        host = urllib.parse.urlparse(u).netloc.lower()
        allowed = dom.get(p.get("bankId")) or []
        if not host or host not in allowed:
            bad.append((p.get("id"), p.get("bankId"), u[:90]))
    return bad


def word_problems():
    hits = []
    for base, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(base, ROOT)
        if rel == ".":
            rel = ""
        if any(rel == s or rel.startswith(s + os.sep) for s in SKIP_DIRS):
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules")]
        for name in files:
            if not name.endswith(SCAN_EXT):
                continue
            path = os.path.join(base, name)
            try:
                with open(path, encoding="utf-8", errors="ignore") as f:
                    if BAD_WORDS in f.read():
                        hits.append(os.path.relpath(path, ROOT))
            except OSError:
                continue
    return hits


def check(verbose=True):
    dp = domain_problems()
    wp = word_problems()
    if verbose:
        if dp:
            print(f"source gate FAILED: {len(dp)} cards carry a source outside their bank's own domain")
            for i, b, u in dp[:10]:
                print("  ", i, b, u)
        if wp:
            print(f"source gate FAILED: «{BAD_WORDS}» still appears in {len(wp)} published files")
            for f in wp[:10]:
                print("  ", f)
        if not dp and not wp:
            print(f"source gate OK: {len(rows())} cards all point at their bank's own domain, no internal register label on the site")
    return not dp and not wp


def assert_ok(verbose=True):
    if not check(verbose):
        raise SystemExit(1)


if __name__ == "__main__":
    sys.exit(0 if check(True) else 1)
