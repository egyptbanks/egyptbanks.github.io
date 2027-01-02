#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2 Jan 2027 (Mohamed, via main): the minified copies must be minified, and must be the minified program.

An environment rebuild removed the terser install, and minify_js.py's fallback shipped the readable
app.js as app.min.js in silence - 248 KB where the page carries 132 KB (error register row 74). A publish
that cannot minify has to stop, and a publish must also stop if what it is about to ship is not the
minified form of the source it ships next to it.

Checks, all hard:
  1. size: app.min.js under 160 KB, app-lazy.min.js under 110 KB.
  2. the minified file is not the readable source (whitespace-stripped content must differ).
  3. fingerprint: re-minify the source with the pinned terser and require the shipped file's
     whitespace-stripped content to be identical to it, ignoring the ?v= cache stamp asset_ver writes into
     the lazy-loader literal. This is the check that catches a file swapped in by hand, left over from
     another source, or never rebuilt for the preview tree.
  4. both trees: the preview copies are checked the same way, because the preview page loads them.

Usage:
  python3 scripts/guard_min_js.py
Exit 0 = clean, 1 = the shipped minified copy is not what the source minifies to.
"""
import hashlib
import os
import re
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = (("app.js", "app.min.js", 160 * 1024), ("app-lazy.js", "app-lazy.min.js", 110 * 1024),
         ("app.js", "preview/app.min.js", 160 * 1024), ("app-lazy.js", "preview/app-lazy.min.js", 110 * 1024))
# asset_ver.py writes the lazy loader's ?v=<8 hex> stamp into the minified file, so the shipped bytes are the
# minified program plus one stamp. The fingerprint ignores that stamp and nothing else.
STAMP = re.compile(r'app-lazy\.min\.js\?v=[0-9a-f]{8}')


def _norm(path):
    try:
        s = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return None, 0
    s = STAMP.sub("app-lazy.min.js", s)
    s = re.sub(r"\s+", "", s)
    return hashlib.sha256(s.encode()).hexdigest(), len(s)


def _terser():
    import minify_js
    return minify_js.TERSER


def report():
    bad = []
    terser = _terser()
    for src, out, limit in PAIRS:
        sp, op = os.path.join(REPO, src), os.path.join(REPO, out)
        if not os.path.exists(op):
            bad.append("%s is missing" % out)
            continue
        size = os.path.getsize(op)
        if size >= limit:
            bad.append("%s is %d bytes (limit %d) - the readable file shipped instead of the minified one"
                       % (out, size, limit))
        sh, _ = _norm(op)
        srch, _ = _norm(sp)
        if sh == srch:
            bad.append("%s is the readable source, not a minified copy" % out)
            continue
        if not os.path.exists(terser):
            bad.append("no minifier at %s - cannot fingerprint %s" % (terser, out))
            continue
        tmp = tempfile.mktemp(suffix=".min.js")
        r = subprocess.run([terser, sp, "-c", "passes=2", "--comments", "false", "-o", tmp],
                           capture_output=True, text=True)
        if r.returncode != 0:
            bad.append("terser failed on %s: %s" % (src, (r.stderr or "")[:200]))
            continue
        th, _ = _norm(tmp)
        os.unlink(tmp)
        if sh != th:
            bad.append("%s does not match the minified form of %s (fingerprint %s vs %s)"
                       % (out, src, (sh or "")[:12], (th or "")[:12]))
    if bad:
        print("MIN JS GUARD FAIL: %d problem(s):" % len(bad))
        for b in bad:
            print("   " + b)
        print("   fix: run python3 scripts/minify_js.py (terser lives in /workspace/tools/jsmin) and rebuild")
        return 1
    print("MIN JS GUARD OK: %s" % ", ".join("%s %d KB" % (o, os.path.getsize(os.path.join(REPO, o)) // 1024)
                                            for _, o, _ in PAIRS))
    return 0


def assert_ok():
    if report() != 0:
        raise SystemExit("stopped by the min js guard: the shipped minified copy is not the minified program")


if __name__ == "__main__":
    sys.exit(report())
