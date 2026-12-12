#!/usr/bin/env python3
"""Give every hand-written static page the same share and icon tags the generated pages carry.
Idempotent: only adds what is missing, and never rewrites og:title/description that already exist."""
import glob, re
from pathlib import Path

ROOT = 'https://egyptbanks.github.io'
ICONS = ('<link rel="manifest" href="' + ROOT + '/manifest-v3.webmanifest">'
         '<link rel="icon" type="image/png" sizes="16x16" href="' + ROOT + '/assets/icons/v3/icon-16.png">'
         '<link rel="icon" type="image/png" sizes="32x32" href="' + ROOT + '/assets/icons/v3/icon-32.png">'
         '<link rel="icon" type="image/png" sizes="48x48" href="' + ROOT + '/assets/icons/v3/icon-48.png">'
         '<link rel="apple-touch-icon" sizes="180x180" href="' + ROOT + '/assets/icons/v3/apple-touch-icon.png">'
         '<link rel="icon" type="image/x-icon" href="' + ROOT + '/assets/icons/v3/favicon.ico">')

PAGES = [p for p in glob.glob('*/index.html') + ['index.html']
         if not p.startswith(('preview/', 'banks/', 'en/banks/', 'node_modules'))]

def title_of(t):
    m = re.search(r'<meta property="og:title" content="([^"]*)"', t) or re.search(r'<title>(.*?)</title>', t, re.S)
    return (m.group(1) if m else 'البنوك في مصر').replace('"', '&quot;')[:110]

changed = 0
for f in PAGES:
    p = Path(f); t = p.read_text(encoding='utf-8'); o = t
    if 'og:image' not in t:
        blk = (f'<meta property="og:type" content="website"><meta property="og:title" content="{title_of(t)}">'
               f'<meta property="og:image" content="{ROOT}/assets/og-v3.png">'
               '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
               f'<meta property="og:image:alt" content="{title_of(t)}">')
        t = t.replace('</title>', '</title>' + blk, 1) if '</title>' in t else blk + t
    if 'og:image:width' not in t:
        t = re.sub(r'(<meta property="og:image" content="[^"]*">)',
                   r'\1<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">', t, count=1)
    if 'twitter:card' not in t:
        tw = (f'<meta name="twitter:card" content="summary_large_image">'
              f'<meta name="twitter:title" content="{title_of(t)}">'
              f'<meta name="twitter:image" content="{ROOT}/assets/og-v3.png">')
        t = t.replace('</title>', '</title>' + tw, 1) if '</title>' in t else tw + t
    if 'assets/icons/v3/' not in t:
        t = t.replace('</title>', '</title>' + ICONS, 1) if '</title>' in t else ICONS + t
    if t != o:
        p.write_text(t, encoding='utf-8'); changed += 1
print('static pages updated:', changed, 'of', len(PAGES))
