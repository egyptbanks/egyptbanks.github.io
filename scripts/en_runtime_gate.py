# -*- coding: utf-8 -*-
"""Runs the headless English check against the staged site.

21 Dec 2026 (review team, via main): en_gate reads the pages the build writes, but the cards and the bank
list are built in the browser by app.js, so a string missing from the translation map reached an English page
without any gate noticing. This serves preview/ on a local port and fails when Arabic shows up there.
"""
import os, subprocess, sys, time, socket, http.server, threading, functools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8211


def _free(port):
    s = socket.socket()
    try:
        s.bind(('127.0.0.1', port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def assert_ok(verbose=True):
    node = subprocess.run(['which', 'node'], capture_output=True, text=True).stdout.strip()
    chrome = os.path.exists('/usr/bin/google-chrome')
    if not node or not chrome or not os.path.exists('/tmp/gh/node_modules/puppeteer-core'):
        if verbose:
            print('en runtime gate SKIPPED: headless browser not available in this environment')
        return
    if not _free(PORT):
        if verbose:
            print('en runtime gate SKIPPED: port %d busy' % PORT)
        return
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), handler)
    srv.daemon_threads = True
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    time.sleep(1.0)
    try:
        _allow = os.path.join(ROOT, 'scripts', 'en_runtime_allow.txt')
        env = dict(os.environ, PORT=str(PORT), EN_RUNTIME_ALLOW=_allow if os.path.exists(_allow) else '')
        r = subprocess.run([node, os.path.join(ROOT, 'scripts', 'en_runtime_audit.js')],
                           capture_output=True, text=True, timeout=240, env=env)
        out = (r.stdout or '') + (r.stderr or '')
        print(out.strip()[:2000])
        if r.returncode != 0:
            sys.exit(1)
    finally:
        srv.shutdown()


if __name__ == '__main__':
    assert_ok()
