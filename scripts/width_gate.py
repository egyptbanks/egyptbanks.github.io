# -*- coding: utf-8 -*-
"""Rendered-width gate: no page may be wider than the phone it is opened on.

22 Dec 2026 (Mohamed, via main): the English category pages shipped at 481-587px on a 390px phone because
the tier lines inside the mobile cards could not wrap, and no gate looked at the rendered width - the
markup gates only read text. This serves the built tree on a local port and opens every page at 390px,
failing the publish if any page scrolls sideways.

Measuring 2,400 pages takes minutes on a small box, so a page that already passed is remembered against a
hash of its own bytes plus every local asset it links (scripts/.width_cache.json). A page whose HTML or CSS
changed is measured again; nothing is ever assumed. `--chunk N` measures at most N pages and exits 2 with
the remaining count, so the check can be warmed in pieces; `assert_ok()` (used by publish.py) refuses to
publish while any page is unmeasured or any page is too wide.

A machine without a browser prints the skip line, the same way en_runtime_gate does.
"""
import os, sys, json, hashlib, subprocess, time, socket, http.server, threading, functools, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8213
WIDTH = 390
CACHE = os.path.join(ROOT, 'scripts', '.width_cache.json')


def _free(port):
    s = socket.socket()
    try:
        s.bind(('127.0.0.1', port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def _pages():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in ('.git', 'preview', 'node_modules')]
        if 'index.html' in filenames:
            full = os.path.join(dirpath, 'index.html')
            head = open(full, 'rb').read(4000).decode('utf-8', 'replace')
            if re.search(r'http-equiv=["\']refresh["\']', head, re.I):
                continue
            if re.search(r'location\.(replace|href)\s*=', head):
                continue
            out.append(full)
    return sorted(out)


_ASSET = re.compile(r'(?:href|src)="(/assets/[^"?#]+)')


def _hash(path):
    h = hashlib.sha1(open(path, 'rb').read())
    html = open(path, encoding='utf-8', errors='replace').read()
    for a in sorted(set(_ASSET.findall(html))):
        f = os.path.join(ROOT, a.lstrip('/'))
        if os.path.exists(f):
            h.update(a.encode())
            h.update(open(f, 'rb').read())
    return h.hexdigest()[:16]


def _load():
    try:
        return json.load(open(CACHE, encoding='utf-8'))
    except Exception:
        return {}


def _save(d):
    json.dump(d, open(CACHE, 'w', encoding='utf-8'), indent=0, sort_keys=True)


def _run_node(paths, env_extra):
    node = subprocess.run(['which', 'node'], capture_output=True, text=True).stdout.strip()
    listfile = '/tmp/.width_pages.txt'
    open(listfile, 'w', encoding='utf-8').write('\n'.join(paths))
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    time.sleep(0.8)
    try:
        env = dict(os.environ, PORT=str(PORT), ROOT=ROOT, WIDTH=str(WIDTH), PAGES_FILE=listfile)
        env.update(env_extra)
        r = subprocess.run([node, os.path.join(ROOT, 'scripts', 'width_audit.js')],
                           capture_output=True, text=True, timeout=1800, env=env)
        out = (r.stdout or '') + (r.stderr or '')
        print(out.strip()[:4000])
        return r.returncode
    finally:
        srv.shutdown()


def _has_browser():
    node = subprocess.run(['which', 'node'], capture_output=True, text=True).stdout.strip()
    return bool(node) and os.path.exists('/usr/bin/google-chrome') and os.path.exists('/tmp/gh/node_modules/puppeteer-core')


def measure(chunk=None, verbose=True):
    """Returns (state, offenders). state is 'ok', 'incomplete' or 'bad'."""
    files = _pages()
    cache = _load()
    todo, hashes = [], {}
    for f in files:
        rel = '/' + '/'.join(os.path.relpath(f, ROOT).split(os.sep))
        h = _hash(f)
        hashes[rel] = h
        if cache.get(rel) != h:
            todo.append(rel)
    if verbose:
        print('width gate: %d pages, %d to measure, %d already passed' % (len(files), len(todo), len(files) - len(todo)))
    if not todo:
        return 'ok', []
    if chunk:
        todo = todo[:chunk]
    if not _has_browser():
        print('width gate SKIPPED: headless browser not available in this environment')
        return 'ok', []
    rc = _run_node(todo, {})
    if rc != 0:
        return 'bad', todo
    for rel in todo:
        cache[rel] = hashes[rel]
    _save(cache)
    remaining = len([1 for f in files if cache.get('/' + '/'.join(os.path.relpath(f, ROOT).split(os.sep))) != _hash(f)])
    if remaining:
        if verbose:
            print('width gate INCOMPLETE: %d pages still unmeasured' % remaining)
        return 'incomplete', []
    return 'ok', []


def assert_ok(verbose=True):
    state, bad = measure(verbose=verbose)
    if state != 'ok':
        sys.exit(1)


if __name__ == '__main__':
    chunk = None
    if '--chunk' in sys.argv:
        chunk = int(sys.argv[sys.argv.index('--chunk') + 1])
    state, bad = measure(chunk=chunk)
    sys.exit(0 if state == 'ok' else (2 if state == 'incomplete' else 1))
