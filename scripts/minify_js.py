"""Minifies the two published page scripts. The readable sources stay app.js and app-lazy.js; the pages load
app.min.js and app-lazy.min.js, which this writes next to them (and into preview/ for the preview tree).

22 Dec 2026 (Mohamed, via main): Lighthouse counted 37 KB of comments and long names in the two scripts. The
build minifies the published copies only - terser keeps the behaviour, and the sources stay readable for the
next change.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TERSER = '/tmp/twbuild/node_modules/.bin/terser'


def minify(src_path, out_path):
    if not os.path.exists(TERSER):
        # no minifier in this sandbox: ship the readable file rather than nothing
        data = open(src_path, encoding='utf-8').read()
        open(out_path, 'w', encoding='utf-8').write(data)
        return len(data), len(data)
    before = os.path.getsize(src_path)
    # 1 Jan 2027 (Mohamed, via main): terser's name mangling renamed a local in app-lazy.js to `S` (then to `_`),
    # and both are the page's own globals borrowed from app.js - every call in that scope threw a TDZ error and
    # the home grid painted nothing. Two publishes in a row died on a name. Mangling is off for the page scripts
    # until the reserved list can be computed from app.js and checked after the fact; compression alone keeps
    # most of the saving (comments and whitespace) and cannot rename anything.
    cmd = [TERSER, src_path, '-c', 'passes=2', '--comments', 'false', '-o', out_path]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print('terser failed on %s: %s' % (src_path, (r.stderr or '')[:400]))
        sys.exit(1)
    return before, os.path.getsize(out_path)


def main():
    pairs = [('app.js', 'app.min.js'), ('app-lazy.js', 'app-lazy.min.js')]
    for src, out in pairs:
        a, b = minify(os.path.join(ROOT, src), os.path.join(ROOT, out))
        print('%-14s %7d -> %7d bytes (-%d%%)' % (src, a, b, round(100 * (a - b) / a)))


if __name__ == '__main__':
    main()
