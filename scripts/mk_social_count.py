#!/usr/bin/env python3
"""Build the home-page social image from the same approved product set as the site.

When counts change the PNG gets a new URL. Cairo is bundled with the site; Pillow
with RAQM and fontTools with WOFF2 support are used only at build time.
"""
from io import BytesIO
from pathlib import Path
import re
import sys

BASE = 'https://egyptbanks.github.io/'
ARABIC_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
META_RX = re.compile(r'(<meta\s+(?:property="og:image"|name="twitter:image")\s+content=")[^"]+("[^>]*>)')


def card_counts(tree):
    from index_gate import live_products
    rows = live_products(tree)
    return len(rows), len({row['bankId'] for row in rows})


def render_pixels(root, count, banks):
    from PIL import Image, ImageDraw, ImageFont, features
    from fontTools.ttLib import TTFont
    if not features.check('raqm'):
        raise RuntimeError('Social image text requires Pillow with RAQM Arabic shaping')
    im = Image.open(root / 'assets/og-v3.png').convert('RGB')
    if im.size != (1200, 630):
        raise ValueError(f'Unexpected OG source size: {im.size}')
    # The approved image is immutable. Remove its old subtitle only: use the
    # clean background immediately above/below each affected column and keep
    # the gold descenders from the headline wherever the bounding boxes meet.
    p = im.load()
    for x in range(418, 1140):
        a = 292
        while a > 260 and max(p[x, a]) > 65:
            a -= 1
        b = 349
        while b < 360 and max(p[x, b]) > 65:
            b += 1
        for y in range(295, 347):
            r, g, bl = p[x, y]
            bg = tuple(round((s * (b - y) + t * (y - a)) / (b - a)) for s, t in zip(p[x, a], p[x, b]))
            if max(r-bg[0], g-bg[1], bl-bg[2]) > 3 and not (r-bl > 43 and r-g > 20):
                p[x, y] = bg
    font_source = TTFont(root / 'assets/fonts/cairo-arabic.woff2')
    font_source.flavor = None
    buf = BytesIO()
    font_source.save(buf)
    data = buf.getvalue()
    # 19 Dec 2026: the bundled font is an Arabic subset - it carries ٠-٩ and no Latin digits, so the
    # 'Latin digits everywhere' label drew nothing and the live card read «استكشف ▢ منتجًا في ▢ بنكًا».
    # The digits go through ARABIC_DIGITS, which this file already defines for exactly this reason.
    label = f'استكشف {count} منتجًا في {banks} بنكًا'.translate(ARABIC_DIGITS)
    draw = ImageDraw.Draw(im)
    for size in range(36, 23, -1):
        font = ImageFont.truetype(BytesIO(data), size, layout_engine=ImageFont.Layout.RAQM)
        font.set_variation_by_axes([800])
        box = draw.textbbox((1128, 338), label, font=font, anchor='rs', direction='rtl', language='ar')
        if box[0] >= 421:
            break
    draw.text((1128, 338), label, font=font, anchor='rs', direction='rtl', language='ar', fill=(239, 236, 230))
    return im, label


def build(tree='data'):
    root = Path.cwd()
    n, banks = card_counts(tree)
    # 19 Dec 2026: the -v2 suffix is deliberate. The digits fix landed in the bytes at the same URL, and a
    # shared link's cached card would have kept showing the blank-number version for days. The count stays
    # in the name so the next count change still refreshes the card; v2 forces this one refresh.
    # 31 Dec 2026 (Mohamed, via main): the name carried the counts, so every count change minted a NEW url
    # and the old one 404'd - the live card had og:image pointing at a file that was never committed, which
    # is why WhatsApp and Facebook showed the link with no picture at all. One stable name, committed once.
    name = 'og-home.png'
    relative = ('preview/assets/' if tree == 'preview' else 'assets/') + name
    path = root / relative
    im, label = render_pixels(root, n, banks)
    path.parent.mkdir(parents=True, exist_ok=True)
    blob = BytesIO()
    im.save(blob, format='PNG', optimize=True)
    if not path.exists() or path.read_bytes() != blob.getvalue():
        path.write_bytes(blob.getvalue())
    print('social image:', relative, '|', label)
    return BASE + relative


def sync_home(html, tree='data'):
    url = build(tree)
    updated, changed = META_RX.subn(lambda m: m[1] + url + m[2], html)
    if changed != 2:
        raise ValueError('Expected exactly one OG image tag and one Twitter image tag')
    return updated


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'data')
