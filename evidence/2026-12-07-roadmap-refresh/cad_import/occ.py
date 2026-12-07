# Placed bodies in base_footprint (m): list of dicts(path, pd, M (4x4 mm CAD world), lo, hi, ntri)
import pickle, numpy as np, re, os
W = '/work/cad'
T = pickle.load(open(f'{W}/tree.pkl', 'rb'))
def clean(s): return re.sub(r'\s*[\r\n]+\s*', '', s)
C2F = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)  # CAD (x fwd, y up, z right) mm -> footprint (x fwd, y left, z up)
_cache = {}
def mesh(pd):
    if pd not in _cache:
        d = np.load(f'{W}/mesh/{pd}.npz'); _cache[pd] = (d['v'].astype(float), d['f'])
    return _cache[pd]
def world(o):
    v, f = mesh(o['pd'])
    w = v @ o['M'][:3, :3].T + o['M'][:3, 3]
    if np.linalg.det(o['M'][:3, :3]) < 0: f = f[:, ::-1]
    return (w @ C2F.T) / 1000.0, f
def occurrences():
    out = []
    def walk(p, M, path):
        for n in T['children'].get(p, []):
            nm, par, ch = T['nauo'][n]
            Mc = M @ T['place'].get(n, np.eye(4))
            pth = path + [clean(nm)]
            if ch in T['brep']:
                out.append(dict(path=pth, pd=ch, M=Mc, prod=clean(T['pd'][ch] or '')))
            walk(ch, Mc, pth)
    for r in T['roots']: walk(r, np.eye(4), [])
    for o in out:
        v, f = world(o)
        o['ntri'] = len(f)
        if len(v): o['lo'], o['hi'] = v.min(0), v.max(0)
        else: o['lo'] = o['hi'] = np.zeros(3)
    return out
if __name__ == '__main__':
    occ = occurrences()
    pickle.dump(occ, open(f'{W}/occ.pkl', 'wb'))
    print('placed bodies', len(occ), 'tris', sum(o['ntri'] for o in occ))
    lo = np.min([o['lo'] for o in occ if o['ntri']], 0); hi = np.max([o['hi'] for o in occ if o['ntri']], 0)
    print('overall footprint-frame bbox m', lo.round(4), hi.round(4), 'size', (hi - lo).round(4))
    g = {}
    for o in occ:
        if not o['ntri']: continue
        k = o['path'][0]
        e = g.setdefault(k, dict(n=0, t=0, lo=o['lo'].copy(), hi=o['hi'].copy()))
        e['n'] += 1; e['t'] += o['ntri']; e['lo'] = np.minimum(e['lo'], o['lo']); e['hi'] = np.maximum(e['hi'], o['hi'])
    for k, e in g.items():
        print(f"{k[:70]:70s} n={e['n']:4d} tri={e['t']:7d} lo={(e['lo']*1000).round(0).astype(int).tolist()} hi={(e['hi']*1000).round(0).astype(int).tolist()}")
