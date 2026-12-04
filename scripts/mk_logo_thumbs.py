#!/usr/bin/env python3
"""assets/logos/t/*.webp: small (<=220x110) copies of the v2 logos (and cbe_full) for fast loading on slow connections. Originals untouched."""
import os, glob
from PIL import Image
OUT = "assets/logos/t"; os.makedirs(OUT, exist_ok=True)
files = sorted(glob.glob("assets/logos/v2/*.png")) + ["assets/logos/cbe_full.png"]
tot = 0
for f in files:
    b = os.path.splitext(os.path.basename(f))[0]
    im = Image.open(f).convert("RGBA"); im.thumbnail((220, 110), Image.LANCZOS)
    o = f"{OUT}/{b}.webp"; im.save(o, "WEBP", quality=88, method=6); tot += os.path.getsize(o)
print(len(files), "thumbs", tot // 1024, "KB total")
