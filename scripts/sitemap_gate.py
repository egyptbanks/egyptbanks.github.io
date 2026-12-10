# -*- coding: utf-8 -*-
"""Sitemap gate - 10 Dec 2026 (Mohamed, relayed by main 16:20: «طبقها»).

Three rules, all enforced here before anything is pushed:
  1. the index (sitemap.xml) and its four children always ship in the same commit;
  2. every <loc> in the index must answer 200 - one that does not stops the publish;
  3. the file set is pinned at four children (sitemap-pages.xml + sitemap-products-1..3.xml).

A <loc> that 404s is how Google lost the product pages, so a failure here is a hard stop, not a warning.
Called by publish.py as a pre-flight (before anything is promoted) and by daily-sync.yml after `git add`,
where it also proves each child is staged in the same commit as the index.
"""
import os, re, subprocess, sys, time, urllib.error, urllib.request

PINNED = ["sitemap-pages.xml", "sitemap-products-1.xml", "sitemap-products-2.xml", "sitemap-products-3.xml"]
UA = "Mozilla/5.0 (compatible; egyptbanks-sitemap-gate/1.0)"


def index_locs(path="sitemap.xml"):
    body = open(path, encoding="utf-8").read()
    return re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", body)


def _fetch(url, tries=3):
    """Return (status_code, first bytes of the body) or (None, reason). 4xx is not retried."""
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.getcode(), r.read(4096).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            last = "HTTP %s" % e.code
            if 400 <= e.code < 500:
                break
        except Exception as e:  # timeouts, DNS, TLS
            last = "%s: %s" % (type(e).__name__, e)
        time.sleep(1.5 * (i + 1))
    return None, last or "no response"


def _commit_state(name):
    """`git status --porcelain` for one path: '' = clean and committed, 'M '/'A ' = staged for this commit,
    ' M' = changed after staging (the commit would not carry it), '??' = never added, 'MM' = both."""
    return subprocess.run(["git", "status", "--porcelain", "--", name],
                          capture_output=True, text=True).stdout.rstrip("\n")


def _carried_by_commit(name):
    """True when the file the index points at is exactly what the commit about to be pushed carries."""
    st = _commit_state(name)
    return st == "" or (len(st) >= 2 and st[0] in "MARC" and st[1] == " ")


def assert_ok(require_staged=False, verbose=True):
    problems = []
    try:
        locs = index_locs()
    except FileNotFoundError:
        raise SystemExit("sitemap gate FAILED: sitemap.xml is missing")
    names = [u.rsplit("/", 1)[-1] for u in locs]
    if sorted(names) != sorted(PINNED):
        problems.append("file set is not the pinned four: %s" % sorted(names))
    for url, name in zip(locs, names):
        if not os.path.exists(name):
            problems.append("%s: not on disk" % name)
            continue
        if "</urlset>" not in open(name, encoding="utf-8").read():
            problems.append("%s: not a urlset" % name)
        if require_staged and not _carried_by_commit(name):
            problems.append("%s: not carried by this commit (%s) - the index would point at a file the push does not ship"
                            % (name, _commit_state(name) or "clean"))
        code, detail = _fetch(url)
        ok = code == 200 and "<urlset" in (detail or "")
        if verbose:
            print("  %-26s %s" % (name, code if code else "FAIL %s" % str(detail)[:70]))
        if not ok:
            problems.append("%s: %s, not 200" % (name, code or detail))
    if problems:
        print("sitemap gate FAILED:")
        for p in problems:
            print("  -", p)
        raise SystemExit(1)
    print("sitemap gate OK: %d children, all 200%s" % (len(locs), ", all staged with the index" if require_staged else ""))
    return True


def stage_and_check(paths=None):
    """Stage the index and its children, then run the pre-push gate (10 Dec 2026, Mohamed relayed 21:58).

    publish.py calls this as its last step, so the publish path enforces the same rule as daily-sync.yml:
    a commit that would carry an index pointing at a child the push does not ship stops here, before the push.
    """
    files = [p for p in (paths or ["sitemap.xml"] + PINNED) if os.path.exists(p)]
    if not os.path.isdir(".git"):
        raise SystemExit("sitemap gate FAILED: publish must run inside the git repo so the index and its "
                         "children are staged in the same commit")
    subprocess.run(["git", "add", "--"] + files, check=True)
    return assert_ok(True)


if __name__ == "__main__":
    assert_ok("--pre-push" in sys.argv)
