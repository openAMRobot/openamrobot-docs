#!/usr/bin/env python3
"""Frames for the review pass of one scene: one frame per second plus one frame inside every on-screen text interval
(title card, chips, overlays, lower thirds, notes, panels, ticks, detection frames, roadmap card) that no per-second frame hits,
plus the first and the last frame of every shot.  Usage: review_frames.py shots_x.md  ->  JSON {frames: [...], why: {frame: [..]}}"""
import json, re, sys
fps = 24
rows = [l for l in open(sys.argv[1]).read().split('\n') if re.match(r'^\| \d+ \|', l)]
total = int(re.search(r'Frames: (\d+)', open(sys.argv[1]).read()).group(1))
why = {}
def add(f, w):
    f = max(0, min(total - 1, f)); why.setdefault(f, []).append(w)
sec = list(range(12, total, fps))
for f in sec: add(f, '1 per second')
def frame_at(t): return int(round(t * fps - .5))
for r in rows:
    c = [x.strip() for x in r.strip().strip('|').split('|')]
    a, b = [float(x) for x in re.match(r'([\d.]+) to ([\d.]+)', c[2]).groups()]
    add(frame_at(a) + 1, 'first frame of shot ' + c[0]); add(frame_at(b) - 1, 'last frame of shot ' + c[0])
    for kind, text, x, y in re.findall(r'([a-z ]+): "(.*?)" \(([\d.]+) to ([\d.]+)\)', c[6]):
        x, y = float(x), float(y)
        if any(x + .3 <= (f + .5) / fps <= y - .3 for f in sec): continue
        add(frame_at((x + y) / 2), kind.strip() + ': ' + text[:60])
print(json.dumps({'total': total, 'frames': sorted(why), 'why': {str(k): v for k, v in sorted(why.items())}}))
