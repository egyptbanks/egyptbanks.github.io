#!/usr/bin/env python3
"""Fail the build when an inline <script> in a generated page does not parse.

13 Dec 2026: a hand patch to production index.html dropped the closing brace of a
CURRENCIES entry. The page still returned 200 and the string was still in the HTML,
so a text check passed while the whole inline app script threw SyntaxError and the
currency selector, calculator and filters were dead for every visitor. A 200 and a
grep are not proof that the page works; this parses every inline script instead.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_TYPES = ("application/ld+json", "application/json", "text/template")

SCRIPT_RE = re.compile(r'<script(?P<attrs>[^>]*)>(?P<body>.*?)</script>', re.S)


def inline_scripts(path):
    html = path.read_text(encoding="utf-8")
    for m in SCRIPT_RE.finditer(html):
        attrs = m.group("attrs").lower()
        if "src=" in attrs:
            continue
        if any(t in attrs for t in SKIP_TYPES):
            continue
        body = m.group("body")
        if len(body) >= MIN_SCRIPT:
            yield body


def check(path):
    failures = []
    for i, body in enumerate(inline_scripts(path)):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
            fh.write(body)
            tmp = fh.name
        r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
        Path(tmp).unlink(missing_ok=True)
        if r.returncode != 0:
            first = (r.stderr or "").strip().splitlines()
            detail = " ".join(first[:4])
            failures.append(f"{path.relative_to(ROOT)} inline script #{i}: {detail}")
    return failures


# Only the app-bearing pages carry a large inline script. Product pages carry a few
# hundred bytes of markup helpers, so they are skipped to keep the gate fast.
SHELL_PAGES = ("index.html", "preview/index.html")
MIN_SCRIPT = 5000


def main():
    targets = [ROOT / p for p in SHELL_PAGES if (ROOT / p).exists()]
    failures = []
    for p in targets:
        failures.extend(check(p))
    for f in failures:
        print("SYNTAX FAIL:", f)
    print(f"checked {len(targets)} html files, {len(failures)} inline-script failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
