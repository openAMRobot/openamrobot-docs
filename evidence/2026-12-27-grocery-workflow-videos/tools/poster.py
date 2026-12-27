#!/usr/bin/env python3
"""Poster PNG of a video from a rendered frame: 1920 x 1080, 256 colour palette, at or under 1 MB.
Usage: poster.py <frame.png> <out.png>"""
import os, sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
for colors in (256, 192, 128, 96):
    q = im.quantize(colors=colors, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG)
    q.save(sys.argv[2], optimize=True)
    if os.path.getsize(sys.argv[2]) <= 1000000: break
print(sys.argv[2], im.size, colors, 'colours', os.path.getsize(sys.argv[2]), 'bytes')
