#!/usr/bin/env python3
"""Builds assets/logos/v2/*.png: trimmed, transparent, recoloured for a white tile. Originals untouched."""
import os, subprocess, glob
from PIL import Image
SRC = "assets/logos"; OUT = SRC + "/v2"
RECOLOR = {"alex":"#00417A","bdc":"#3B3B3B","enbd":"#0A2A5E","cib":"#0B4F9E","aib_sw":"#1F3A68","fabmisr_sw":"#0A2A5E","ebank_sw":"#4B4F58","ealb_sw":"#1B4F72","cbe_sw":"#5E4B16"}
# symbol-only versions cut from the official high-res logo files (x-range of the symbol, then trimmed)
SYMBOL = {"abk_sw": (SRC + "/abk_sw.png", 636, None)}   # ABK compact lockup (Arabic short name + ABK + symbol) from the official long logo
os.makedirs(OUT, exist_ok=True)
for f in sorted(glob.glob(SRC + "/*.*")):
    if os.path.isdir(f): continue
    b = os.path.splitext(os.path.basename(f))[0]
    if b == "cbe_full": continue
    o = f"{OUT}/{b}.png"
    svg = f.endswith(".svg")
    dens = "300"
    if svg:
        w = int(subprocess.run(["magick", "-background", "none", "-density", "96", f + "[0]", "-format", "%w", "info:"], capture_output=True, text=True).stdout or 100)
        dens = str(int(min(4000, 96 * max(1, 800 / max(w, 1)))))
    subprocess.run(["magick", "-background", "none", "-density", dens, f + "[0]", "-resize", "800x300>", "-fuzz", "7%", "-trim", "+repage", "PNG32:" + o], check=True, stderr=subprocess.DEVNULL)
    im = Image.open(o).convert("RGBA")
    if b in RECOLOR:
        c = RECOLOR[b].lstrip("#"); rgb = tuple(int(c[i:i+2], 16) for i in (0, 2, 4))
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, bl, a = px[x, y]
                if a and min(r, g, bl) >= 190:
                    px[x, y] = rgb + (a,)
    else:
        # opaque white backgrounds: make near-white transparent only at the border handled by trim; leave as is
        pass
    if b in SYMBOL:
        src, x0, x1 = SYMBOL[b]
        t = Image.open(src).convert("RGBA"); t = t.crop((x0, 0, x1 or t.width, t.height))
        t = t.crop(t.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
        im = t
    im.save(o, optimize=True)
    print(b, im.size)
