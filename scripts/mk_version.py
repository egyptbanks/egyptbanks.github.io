#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""30 Dec 2026 (Mohamed, via main): the site bot has to answer from the commit that is live, not from a copy
it refreshed on its own schedule. Every build writes version.json - the commit it was built from, when, and
how many products and RAG chunks it carries - so the bot's /version can be compared with the live site and a
mismatch makes the bot say the data is updating instead of quoting an old figure.

Run after the pages and the RAG corpus are built, before the commit: python scripts/mk_version.py
"""
import json
import os
import subprocess
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _count(path, key=None):
    try:
        with open(os.path.join(REPO, path), encoding="utf-8") as fh:
            d = json.load(fh)
        return len(d.get(key, []) if key else d)
    except Exception:
        return 0


def _commit():
    env = os.environ.get("GITHUB_SHA") or ""
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return env


def main():
    v = {
        "commit": _commit(),
        "built_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "chunks": _count("rag/chunks.json", "chunks") or _count("rag/chunks.json"),
        "products": _count("data/products.json", "products"),
    }
    out = os.path.join(REPO, "version.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(v, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("version.json", v["commit"][:12], "chunks", v["chunks"], "products", v["products"])


if __name__ == "__main__":
    main()
