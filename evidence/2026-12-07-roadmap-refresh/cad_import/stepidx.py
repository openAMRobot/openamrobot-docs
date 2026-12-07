# Text index of a large AP214 STEP: entity offsets, assembly tree, placements. No OCC needed.
import re, sys, pickle, time
import numpy as np
STEP = '/work/input/OAMR2_full_robot_2026-12-06.step'
REF = re.compile(rb'#(\d+)')

class Idx:
    def __init__(self, path=STEP):
        t0 = time.time()
        self.d = open(path, 'rb').read()
        ids, starts = [], []
        for m in re.finditer(rb'^#(\d+)\s*=', self.d, re.M):
            ids.append(int(m.group(1))); starts.append(m.start())
        self.ids = np.array(ids, dtype=np.int64); self.starts = np.array(starts, dtype=np.int64)
        end = self.d.rfind(b'ENDSEC')
        self.ends = np.append(self.starts[1:], end)
        self.pos = np.full(self.ids.max() + 2, -1, dtype=np.int32)
        self.pos[self.ids] = np.arange(len(self.ids), dtype=np.int32)
        print('indexed', len(ids), 'entities in', round(time.time() - t0, 1), 's', file=sys.stderr)
    def raw(self, i):
        k = self.pos[i]
        return self.d[self.starts[k]:self.ends[k]]
    def body(self, i):
        r = self.raw(i); return r[r.index(b'=') + 1:].strip()
    def refs(self, i):
        return [int(x) for x in REF.findall(self.body(i))]
    def find(self, typ):
        out = []
        pat = re.compile(rb'^#(\d+)\s*=\s*' + typ + rb'\s*\(', re.M)
        for m in pat.finditer(self.d):
            out.append(int(m.group(1)))
        return out
    def find_complex(self, typ):
        out = []
        pat = re.compile(rb'^#(\d+)\s*=\s*\([^;]*?' + typ, re.M)
        for m in pat.finditer(self.d):
            out.append(int(m.group(1)))
        return out

def strs(b):
    return [s.decode('latin1') for s in re.findall(rb"'((?:[^']|'')*)'", b)]

def axis(ix, i):
    # AXIS2_PLACEMENT_3D('',#loc,#axis,#refdir) -> 4x4
    r = ix.refs(i)
    def vec(k):
        b = ix.body(k); nums = re.findall(rb'\(\s*([-+0-9.Ee]+)\s*,\s*([-+0-9.Ee]+)\s*,\s*([-+0-9.Ee]+)\s*\)', b)[0]
        return np.array([float(x) for x in nums])
    o = vec(r[0]); z = vec(r[1]) if len(r) > 1 else np.array([0, 0, 1.]); x = vec(r[2]) if len(r) > 2 else np.array([1., 0, 0])
    z = z / np.linalg.norm(z); x = x - z * (x @ z); x = x / np.linalg.norm(x); y = np.cross(z, x)
    M = np.eye(4); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = z; M[:3, 3] = o
    return M

def build(ix):
    prod = {}      # product id -> name
    for i in ix.find(rb'PRODUCT'):
        prod[i] = strs(ix.body(i))[0]
    pdf = {}       # formation -> product
    for typ in (rb'PRODUCT_DEFINITION_FORMATION', rb'PRODUCT_DEFINITION_FORMATION_WITH_SPECIFIED_SOURCE'):
        for i in ix.find(typ):
            pdf[i] = ix.refs(i)[0]
    pd = {}        # product_definition -> product name
    for i in ix.find(rb'PRODUCT_DEFINITION'):
        pd[i] = prod.get(pdf.get(ix.refs(i)[0]))
    pds = {}       # product_definition_shape -> target (pd or nauo)
    for i in ix.find(rb'PRODUCT_DEFINITION_SHAPE'):
        pds[i] = ix.refs(i)[0]
    sdr = {}       # pd -> shape representation
    for i in ix.find(rb'SHAPE_DEFINITION_REPRESENTATION'):
        a, b = ix.refs(i)[:2]
        if pds.get(a) in pd: sdr[pds[a]] = b
    srr = {}       # shape rep -> brep reps
    for i in ix.find(rb'SHAPE_REPRESENTATION_RELATIONSHIP'):
        a, b = ix.refs(i)[:2]
        srr.setdefault(a, []).append(b); srr.setdefault(b, []).append(a)
    nauo = {}      # nauo -> (name, parent pd, child pd)
    for i in ix.find(rb'NEXT_ASSEMBLY_USAGE_OCCURRENCE'):
        s = strs(ix.body(i)); r = ix.refs(i)
        nauo[i] = (s[1] if len(s) > 1 else s[0], r[0], r[1])
    place = {}     # nauo -> 4x4
    for i in ix.find(rb'CONTEXT_DEPENDENT_SHAPE_REPRESENTATION'):
        rr, p = ix.refs(i)[:2]
        n = pds.get(p)
        if n not in nauo: continue
        rb_ = ix.body(rr)
        m = re.search(rb'REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION\s*\(\s*#(\d+)', rb_)
        idt = int(m.group(1)); a1, a2 = ix.refs(idt)[:2]
        m2 = re.search(rb'REPRESENTATION_RELATIONSHIP\s*\(([^)]*)\)', rb_)
        reps = [int(x) for x in REF.findall(m2.group(1))]
        child_rep = sdr.get(nauo[n][2])
        M1, M2 = axis(ix, a1), axis(ix, a2)
        # item 1 lies in reps[0]; if reps[0] is the child rep, child placement = M2 * inv(M1)
        place[n] = (M2 @ np.linalg.inv(M1)) if reps[0] == child_rep else (M1 @ np.linalg.inv(M2))
    children = {}
    for n, (nm, par, ch) in nauo.items():
        children.setdefault(par, []).append(n)
    kids = set(v[2] for v in nauo.values())
    roots = [p for p in pd if p not in kids and p in children]
    brep = {}      # pd -> list of brep rep ids
    for p, sr in sdr.items():
        b = [x for x in srr.get(sr, []) if ix.body(x).startswith(b'ADVANCED_BREP_SHAPE_REPRESENTATION') or ix.body(x).startswith(b'MANIFOLD_SURFACE_SHAPE_REPRESENTATION')]
        if ix.body(sr).startswith(b'ADVANCED_BREP_SHAPE_REPRESENTATION'): b.append(sr)
        if b: brep[p] = b
    return dict(pd=pd, nauo=nauo, place=place, children=children, roots=roots, brep=brep, sdr=sdr)

if __name__ == '__main__':
    ix = Idx()
    T = build(ix)
    pickle.dump(T, open('/work/cad/tree.pkl', 'wb'))
    print('pd', len(T['pd']), 'nauo', len(T['nauo']), 'place', len(T['place']), 'roots', [(r, T['pd'][r]) for r in T['roots']], 'brep defs', len(T['brep']))
    # header
    print(ix.d[:1500].decode('latin1'))
    # walk
    out = []
    def walk(p, M, path, depth):
        nb = len(T['brep'].get(p, []))
        for n in T['children'].get(p, []):
            nm, par, ch = T['nauo'][n]
            Mc = M @ T['place'].get(n, np.eye(4))
            out.append((depth, nm, T['pd'][ch], ch, n, len(T['brep'].get(ch, [])), len(T['children'].get(ch, [])), Mc[:3, 3].round(1).tolist()))
            walk(ch, Mc, path + [nm], depth + 1)
    for r in T['roots']: walk(r, np.eye(4), [], 0)
    with open('/work/cad/tree.txt', 'w') as f:
        for o in out: f.write('  ' * o[0] + f'{o[1]} | prod={o[2]} | pd={o[3]} nauo={o[4]} breps={o[5]} kids={o[6]} t={o[7]}\n')
    print('occurrences', len(out), 'leaf with brep', sum(1 for o in out if o[5]))
