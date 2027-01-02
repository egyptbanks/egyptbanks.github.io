#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2 Jan 2027 (Mohamed, via main): one sitemap index, and no retired sitemap files on the site.

robots.txt listed the same index twice (sitemap.xml and a byte-identical sitemap-index.xml), and three older
split files from an earlier build - sitemap-core.xml, sitemap-products-ar.xml, sitemap-products-en.xml, 1148
urls each - were still published and fetchable. None of them was linked, but a search engine that read one
before keeps it attached to the property.

Hard checks:
  1. robots.txt carries exactly one Sitemap line, and it is /sitemap.xml.
  2. none of the four retired files exists in the site root.
  3. sitemap.xml is a sitemapindex with exactly four children (pages + products-1..3), and every child exists.
Usage: python3 scripts/sitemap_clean_gate.py
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RETIRED = ("sitemap-index.xml", "sitemap-core.xml", "sitemap-products-ar.xml", "sitemap-products-en.xml")
CHILDREN = ("sitemap-pages.xml", "sitemap-products-1.xml", "sitemap-products-2.xml", "sitemap-products-3.xml")


def report():
    bad = []
    robots = os.path.join(REPO, "robots.txt")
    try:
        lines = [l.strip() for l in open(robots, encoding="utf-8").read().splitlines()]
    except OSError:
        lines = []
        bad.append("robots.txt is missing")
    sm = [l for l in lines if l.lower().startswith("sitemap:")]
    if len(sm) != 1:
        bad.append("robots.txt carries %d Sitemap lines: %s" % (len(sm), sm))
    elif not sm[0].rstrip("/").endswith("/sitemap.xml"):
        bad.append("robots.txt points at %s, not /sitemap.xml" % sm[0])
    for f in RETIRED:
        if os.path.exists(os.path.join(REPO, f)):
            bad.append("%s is still in the site root" % f)
    try:
        idx = open(os.path.join(REPO, "sitemap.xml"), encoding="utf-8").read()
    except OSError:
        idx = ""
        bad.append("sitemap.xml is missing")
    if idx:
        if "<sitemapindex" not in idx:
            bad.append("sitemap.xml is not a sitemapindex")
        locs = re.findall(r"<loc>([^<]+)</loc>", idx)
        names = tuple(l.rsplit("/", 1)[-1] for l in locs)
        if names != CHILDREN:
            bad.append("sitemap.xml lists %s, expected %s" % (list(names), list(CHILDREN)))
        for c in CHILDREN:
            if not os.path.exists(os.path.join(REPO, c)):
                bad.append("%s is missing from the root" % c)
    if bad:
        print("SITEMAP CLEAN GATE FAIL: %d problem(s):" % len(bad))
        for b in bad:
            print("   " + b)
        print("   fix: run python3 scripts/mk_pages.py --sitemap --prod (it writes sitemap.xml and removes the "
              "retired files), and keep one Sitemap line in robots.txt")
        return 1
    n = 0
    for c in CHILDREN:
        n += len(re.findall(r"<loc>", open(os.path.join(REPO, c), encoding="utf-8").read()))
    print("SITEMAP CLEAN GATE OK: one index, 4 children, %d urls, no retired sitemap files" % n)
    return 0


def assert_ok():
    if report() != 0:
        raise SystemExit("stopped by the sitemap clean gate: a retired or duplicate sitemap would ship")


if __name__ == "__main__":
    sys.exit(report())
