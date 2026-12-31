#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Put one withdrawn card back, exactly as it was.

  python3 scripts/restore_card.py <card-id>            # show what would come back
  python3 scripts/restore_card.py <card-id> --apply    # write it into its data file

The card is read from the last commit in which it still existed (git history is the backup), so every
field comes back unchanged: name, nameEn, rate, rateDisplay, tiers, duration, minAmount, currency,
sourceUrl, notes, vf. Nothing is re-typed by hand.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FILES = ('knowledge_base.json', 'egp_extra.json', 'usd.json', 'fx.json')


def git(*a):
    return subprocess.run(['git', '-C', REPO] + list(a), capture_output=True, text=True)


def find_card(cid):
    """Newest commit that still carries the id, and the file it lived in."""
    out = git('log', '--all', '--format=%H %ad', '--date=short', '-S', f'"id": "{cid}"', '--', 'data/').stdout.split('\n')
    for line in out:
        if not line.strip():
            continue
        sha = line.split()[0]
        for f in FILES:
            r = git('show', f'{sha}:data/{f}')
            if r.returncode != 0:
                continue
            try:
                doc = json.loads(r.stdout)
            except Exception:
                continue
            for p in doc.get('products') or []:
                if p.get('id') == cid:
                    return sha, f, p
    return None, None, None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    cid = sys.argv[1]
    apply_ = '--apply' in sys.argv
    sha, f, card = find_card(cid)
    if not card:
        print(f'{cid}: not found in any commit under data/ - check the id')
        return 1
    print(f'{cid}: last seen in {sha[:10]} inside data/{f}')
    print(json.dumps(card, ensure_ascii=False, indent=1)[:1200])
    if not apply_:
        print('\ndry run - re-run with --apply to put it back')
        return 0
    path = os.path.join(REPO, 'data', f)
    doc = json.load(open(path, encoding='utf-8'))
    ids = {p['id'] for p in doc.get('products') or []}
    if cid in ids:
        print(f'{cid} is already in data/{f} - nothing to do')
        return 0
    doc['products'].append(card)
    if isinstance(doc.get('meta'), dict) and 'productCount' in doc['meta']:
        doc['meta']['productCount'] = len(doc['products'])
    json.dump(doc, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    wpath = os.path.join(REPO, 'data', 'withdrawn.json')
    w = json.load(open(wpath, encoding='utf-8'))
    w['products'] = [e for e in w['products'] if e.get('id') != cid]
    json.dump(w, open(wpath, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{cid} restored into data/{f} and taken out of data/withdrawn.json - rebuild and publish next')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
