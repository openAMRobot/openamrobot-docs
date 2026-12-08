# openings of a plate mesh: boundary loops of the triangles lying in the plane x = X (footprint frame, mm)
import numpy as np
from collections import defaultdict
def weld(v, f, tol=1e-3):
    q = np.round(v / tol).astype(np.int64)
    u, inv = np.unique(q, axis=0, return_inverse=True)
    f2 = inv.reshape(-1)[f]
    ok = (f2[:, 0] != f2[:, 1]) & (f2[:, 1] != f2[:, 2]) & (f2[:, 0] != f2[:, 2])
    return u * tol, f2[ok]
def plane_loops(v, f, X, tol=0.02, axis=0):
    v, f = weld(v, f)
    on = np.abs(v[:, axis] - X) < tol
    tf = f[on[f].all(1)]
    cnt = defaultdict(int)
    for t in tf:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            cnt[(min(a, b), max(a, b))] += 1
    be = [e for e, c in cnt.items() if c == 1]
    adj = defaultdict(list)
    for a, b in be: adj[a].append(b); adj[b].append(a)
    seen = set(); loops = []
    for s in adj:
        if s in seen: continue
        loop = [s]; seen.add(s); cur = s
        while True:
            nx = [n for n in adj[cur] if n not in seen]
            if not nx: break
            cur = nx[0]; seen.add(cur); loop.append(cur)
        loops.append(v[loop])
    area = 0.0
    for t in tf:
        a, b, c = v[t]; area += 0.5 * np.linalg.norm(np.cross(b - a, c - a))
    return loops, len(tf), area
def describe(L, axes=(1, 2)):
    p = L[:, list(axes)]
    lo, hi = p.min(0), p.max(0); c = (lo + hi) / 2; size = hi - lo
    # polygon area (shoelace) for ordered loop
    x, y = p[:, 0], p[:, 1]
    ar = 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
    r = np.linalg.norm(p - c, axis=1)
    circ = (r.max() - r.min()) < 0.05 and abs(size[0] - size[1]) < 0.05
    box_fill = ar / max(size[0] * size[1], 1e-9)
    if circ: shape = 'circle d %.2f' % (2 * r.mean())
    elif box_fill > 0.985: shape = 'rectangle %.1f x %.1f' % (size[0], size[1])
    elif box_fill > 0.9: shape = 'rounded rectangle or slot %.1f x %.1f (fill %.3f)' % (size[0], size[1], box_fill)
    else: shape = 'other %.1f x %.1f (fill %.3f)' % (size[0], size[1], box_fill)
    return dict(c=c.round(2).tolist(), size=size.round(2).tolist(), n=len(L), area=round(float(ar), 1), shape=shape, rspread=round(float(r.max() - r.min()), 3))
