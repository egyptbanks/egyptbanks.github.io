#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""news_number_gate - a news-ticker item may not carry a figure from a non-official source.

23 Dec 2026 (Mohamed, via main): the ticker went live with «بنك ناصر يرفع عائد الشهادة التراكمية إلى 21.5%»
while the bank's own page still printed 20.5%. The cards already refuse a number without an official read;
the ticker had no such rule. This gate applies the same rule to data/news.json (and its preview copy).

An item passes when
  * it carries no figure at all, or
  * its own `url` points at an official host (a bank's own site, the central bank, the Fed, any .gov.eg), or
  * it declares `"official": true` and `"officialSource": "<url>"` on such a host.

Dates and years are not figures: «17 ديسمبر 2026» or «آخر اجتماعات 2026» do not count.
A figure is a percentage, an amount with a currency word, or basis points.
"""
import json
import os
import re
import sys
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEWS = [os.path.join(ROOT, "data", "news.json"), os.path.join(ROOT, "preview", "news.json")]
PRODUCTS = os.path.join(ROOT, "data", "products.json")

CORE_HOSTS = {
    "cbe.org.eg", "www.cbe.org.eg",
    "federalreserve.gov", "www.federalreserve.gov",
    "ecb.europa.eu", "www.ecb.europa.eu",
    "imf.org", "www.imf.org",
}

MONTHS = "يناير|فبراير|مارس|أبريل|ابريل|مايو|يونيو|يوليو|أغسطس|اغسطس|سبتمبر|أكتوبر|اكتوبر|نوفمبر|ديسمبر"

# a figure the reader would take as a fact
FIGURES = [
    re.compile(r"\d+(?:[.,]\d+)?\s*(?:%|٪|بالمئة|في المئة)"),
    re.compile(r"\d[\d.,]*\s*(?:جنيه|جم|دولار|يورو|ريال|درهم|دينار|ألف|آلاف|مليون|مليارات|مليار)"),
    re.compile(r"\d+(?:[.,]\d+)?\s*نقطة\s*أساس"),
    re.compile(r"(?:فائدة|عائد|سعر)\s*\d+(?:[.,]\d+)?"),
]


def strip_dates(text):
    t = str(text or "")
    t = re.sub(r"\b(19|20)\d{2}\b", " ", t)                       # years
    t = re.sub(r"\d{1,2}\s*(?:%s)" % MONTHS, " ", t)               # 17 ديسمبر
    t = re.sub(r"(?:%s)\s*\d{1,2}" % MONTHS, " ", t)               # ديسمبر 17
    t = re.sub(r"\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b", " ", t)  # 17/12/2026
    return t


def figures_in(text):
    t = strip_dates(text)
    hits = []
    for rx in FIGURES:
        for m in rx.finditer(t):
            s = m.group(0).strip()
            if s and s not in hits:
                hits.append(s)
    return hits


def official_hosts():
    hosts = set(CORE_HOSTS)
    try:
        with open(PRODUCTS, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return hosts

    def walk(o):
        if isinstance(o, dict):
            u = o.get("sourceUrl") or o.get("url")
            if isinstance(u, str) and u.startswith("http"):
                h = urlparse(u).hostname or ""
                if h:
                    hosts.add(h)
                    hosts.add(h[4:] if h.startswith("www.") else "www." + h)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(data)
    return hosts


def is_official(url, hosts):
    if not isinstance(url, str) or not url.startswith("http"):
        return False
    h = (urlparse(url).hostname or "").lower()
    if not h:
        return False
    if h in hosts:
        return True
    if h.endswith(".gov.eg") or h.endswith(".gov"):
        return True
    # a subdomain of an official host (e.g. www.nsb.gov.eg vs nsb.gov.eg)
    for x in hosts:
        if h.endswith("." + x) or x.endswith("." + h):
            return True
    return False


def check_file(path, hosts):
    problems = []
    if not os.path.exists(path):
        return problems
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except Exception as e:
        return ["%s: cannot read (%s)" % (os.path.relpath(path, ROOT), e)]
    items = doc.get("items") or []
    for i, it in enumerate(items):
        title = it.get("title", "")
        src = it.get("source", "")
        figs = figures_in(title) + figures_in(src)
        if not figs:
            continue
        url = it.get("url", "")
        if is_official(url, hosts):
            continue
        if it.get("official") is True and is_official(it.get("officialSource", ""), hosts):
            continue
        problems.append(
            "%s item %d: figure %s from a non-official source\n    title : %s\n    source: %s\n    url   : %s"
            % (os.path.relpath(path, ROOT), i + 1, ", ".join(figs[:4]), title, src, url)
        )
    return problems


def check():
    hosts = official_hosts()
    problems = []
    for p in NEWS:
        problems += check_file(p, hosts)
    if problems:
        print("news_number_gate: STOP - a ticker item carries a figure without an official source")
        for p in problems:
            print("  " + p)
        print("  rule: the figure must come from the bank's own page / the central bank / the Fed."
              "\n        Remove the figure, or point the item at the official page, or set"
              ' "official": true with "officialSource": "<official url>".')
        return 1
    print("news_number_gate: every ticker figure has an official source")
    return 0


def main():
    return check()


if __name__ == "__main__":
    sys.exit(main())
