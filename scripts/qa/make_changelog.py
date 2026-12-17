#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني data/qa_changelog.json — سجل تحديثات بيانات الموقع — من كوميتات git نفسها.

التشغيل: python3 scripts/qa/make_changelog.py [--days 30]
بيتجاهل كوميتات «chore: verified data sync» لأنها مزامنة آلية مش تغيير محتوى.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "data", "qa_changelog.json")
NOISE = re.compile(r"^(chore|ci|build)[:(]", re.I)
WATCH = ("data/", "docs/")


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=ROOT, capture_output=True, text=True, check=False).stdout


def main():
    days = 30
    if "--days" in sys.argv:
        days = int(sys.argv[sys.argv.index("--days") + 1])
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    raw = git("log", "--since=" + since, "--date=short", "--pretty=%ad%x1f%s", "--", *WATCH)
    days_map = {}
    for line in raw.splitlines():
        if "\x1f" not in line:
            continue
        date, subject = line.split("\x1f", 1)
        subject = subject.strip()
        if not subject or NOISE.match(subject):
            continue
        days_map.setdefault(date, [])
        if subject not in days_map[date]:
            days_map[date].append(subject)
    out = {
        "note": "سجل تحديثات بيانات الموقع، مبني من كوميتات المستودع نفسه. يتجدد بـ scripts/qa/make_changelog.py.",
        "generated": datetime.now().strftime("%Y-%m-%d"),
        "days": [{"date": d, "items": days_map[d][:8]} for d in sorted(days_map, reverse=True)],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("wrote", OUT, "days:", len(out["days"]))


if __name__ == "__main__":
    main()
