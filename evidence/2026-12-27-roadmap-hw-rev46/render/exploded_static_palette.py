#!/usr/bin/env python3
"""Static picture of the exploded view: reduce the raw canvas picture of exploded_static.js to a 128 colour PNG.

  python3 exploded_static_palette.py RAW.png docs/assets/roadmap/model/exploded-static.png
"""
import sys

from PIL import Image

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
im = im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
im.save(out, optimize=True)
print(out, im.size)
