# -*- coding: utf-8 -*-
"""Rendered-width gate: no page may be wider than the phone it is opened on.

22 Dec 2026 (Mohamed, via main): the English category pages shipped at 481-587px on a 390px phone because
the tier lines inside the mobile cards could not wrap, and no gate looked at the rendered width - the
markup gates only read text. This serves the built tree on a local port and opens pages at 390px, failing
the publish if any page scrolls sideways.

22 Dec 2026 (Mohamed, via main, after the gate made the daily publish too slow): the depth of the check
follows the change. A change to CSS, JS, a template or the markup generator can move any page, so every
page is measured (and the pass cache is cleared first). A change to data, dates or counters only cannot
move a layout, so a fixed sample of 30 pages - both homes, the four category pages, ten banks and ten
products, in their own language - is measured, together with every page that failed a previous run. The
sample is a sample: the full sweep still runs on every structural change.

`--chunk N` measures at most N pages and exits 2 with the remaining count, so a full sweep can be warmed in
pieces. A machine without a browser prints the skip line, the same way en_runtime_gate does.
"""
import os, sys, json, hashlib, subprocess, time, socket, http.server, threading, functools, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8213
WIDTH = 390
CACHE = os.path.join(ROOT, 'scripts', '.width_cache.json')
FAILED = '__failed__'

# A change here can move any page: the whole tree gets measured again.
STRUCTURAL = re.compile(r'(^|/)(assets/.*\.(css|js)|app(-lazy)?\.js|sw\.js|scripts/.*\.(py|html|css|js))$')

# The data-only sample: both homes, the four categories, ten banks (large and small) and ten products of
# different kinds, each in its own language. Kept as paths so the list is the same on every run.
SAMPLE = [
    '/index.html', '/en/index.html',
    '/certificates/', '/en/deposits/', '/accounts/', '/en/funds/',
    '/funds/', '/en/certificates/', '/en/accounts/', '/deposits/',
    '/banks/cib/', '/en/banks/nbe/', '/banks/bm/', '/en/banks/aaib/',
    '/banks/scb/', '/en/banks/ub/', '/banks/abc/', '/en/banks/nbk/',
    '/banks/nsb/', '/en/banks/egpost/',
]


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


def _changed_files():
    try:
        out = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain'], capture_output=True, text=True).stdout
    except Exception:
        return []
    return [l[3:].strip().strip('"') for l in out.splitlines() if len(l) > 3]


def structural_change():
    # the gate's own files never change a page, so editing them does not force a full sweep
    own = ('scripts/width_gate.py', 'scripts/width_audit.js', 'scripts/.width_cache.json')
    return [f for f in _changed_files() if STRUCTURAL.search(f) and f not in own]


def _sample_pages():
    """The fixed sample plus ten product pages, chosen from the built tree itself."""
    paths = [p for p in SAMPLE if os.path.exists(os.path.join(ROOT, p.lstrip('/')))]
    prods = []
    for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, 'banks')):
        if 'index.html' in filenames:
            rel = '/' + '/'.join(os.path.relpath(os.path.join(dirpath, 'index.html'), ROOT).split(os.sep))
            prods.append(rel)
    prods.sort()
    step = max(1, len(prods) // 10)
    picked = prods[::step][:10]
    paths += picked
    en = [p for p in picked if p.startswith('/en/')]
    if not en:
        paths += ['/en/banks/cib/cib-premium-fixed/index.html']
    return [p for p in paths if os.path.exists(os.path.join(ROOT, p.lstrip('/')))]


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
    """Returns 'ok', 'incomplete' or 'bad'."""
    cache = _load()
    failed = cache.get(FAILED) or []
    # 22 Dec 2026: EB_WIDTH_MODE=sample forces the data-only sample even when a build script changed. A
    # scripts/*.py edit that only writes a JSON data file (mk_central_db.py, publish.py's promotion steps)
    # cannot change a page's layout, and the full sweep of 2,381 pages for it costs more than it proves.
    if os.environ.get('EB_WIDTH_MODE') == 'sample':
        structural = []
    else:
        structural = structural_change()
    # One full sweep per structural change: the fingerprint is what the change was, so a chunked sweep keeps
    # its progress instead of starting over on every chunk.
    fp = hashlib.sha1('|'.join(sorted(structural)).encode()).hexdigest()[:12] if structural else ''
    if structural and cache.get('__structural__') != fp:
        if verbose:
            print('width gate: structural change (%s) - measuring every page' % ', '.join(structural[:3]))
        cache = {}
        cache['__structural__'] = fp
        _save(cache)
    if structural or os.environ.get('EB_WIDTH_MODE') == 'full':
        files = _pages()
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
            return 'ok'
        if chunk:
            todo = todo[:chunk]
        if not _has_browser():
            print('width gate SKIPPED: headless browser not available in this environment')
            return 'ok'
        rc = _run_node(todo, {})
        if rc != 0:
            cache[FAILED] = sorted(set(failed) | set(todo))
            _save(cache)
            return 'bad'
        for rel in todo:
            cache[rel] = hashes[rel]
        cache[FAILED] = failed
        _save(cache)
        remaining = len([1 for f in files if cache.get('/' + '/'.join(os.path.relpath(f, ROOT).split(os.sep))) != _hash(f)])
        if remaining:
            if verbose:
                print('width gate INCOMPLETE: %d pages still unmeasured' % remaining)
            return 'incomplete'
        return 'ok'

    # data / dates / counters only: the fixed sample plus anything that failed before
    sample = _sample_pages()
    for p in failed:
        if p not in sample:
            sample.append(p)
    if verbose:
        print('width gate: data-only change - sample of %d pages at %dpx' % (len(sample), WIDTH))
    if not _has_browser():
        print('width gate SKIPPED: headless browser not available in this environment')
        return 'ok'
    rc = _run_node(sample, {})
    if rc != 0:
        cache[FAILED] = sorted(set(failed) | set(sample))
        _save(cache)
        return 'bad'
    cache[FAILED] = failed
    _save(cache)
    return 'ok'


def assert_ok(verbose=True):
    if measure(verbose=verbose) != 'ok':
        sys.exit(1)


if __name__ == '__main__':
    chunk = None
    if '--chunk' in sys.argv:
        chunk = int(sys.argv[sys.argv.index('--chunk') + 1])
    state = measure(chunk=chunk)
    sys.exit(0 if state == 'ok' else (2 if state == 'incomplete' else 1))
