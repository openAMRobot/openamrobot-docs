# Tessellate every body definition of the STEP into npz (verts mm in the definition frame, faces). Resumable.
import os, sys, re, pickle, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stepidx as S
OUT = '/work/cad/mesh'
os.makedirs(OUT, exist_ok=True)
LIN, ANG = float(os.environ.get('LIN', '0.6')), float(os.environ.get('ANG', '0.7'))
BUDGET = float(os.environ.get('BUDGET', '540'))
t0 = time.time()
ix = S.Idx()
T = pickle.load(open('/work/cad/tree.pkl', 'rb'))
sdr_ent, srr_ent = {}, {}
pds = {i: ix.refs(i)[0] for i in ix.find(rb'PRODUCT_DEFINITION_SHAPE')}
for i in ix.find(rb'SHAPE_DEFINITION_REPRESENTATION'):
    a, b = ix.refs(i)[:2]
    if pds.get(a) in T['pd']: sdr_ent[pds[a]] = i
for i in ix.find(rb'SHAPE_REPRESENTATION_RELATIONSHIP'):
    a, b = ix.refs(i)[:2]
    srr_ent.setdefault(a, []).append(i); srr_ent.setdefault(b, []).append(i)
HEAD = b"ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('mini'),'2;1');\nFILE_NAME('mini','2026-12-07',(''),(''),'','','');\nFILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 3 1 1 }'));\nENDSEC;\nDATA;\n"

def closure(seeds):
    seen = set(); stack = list(seeds)
    pos = ix.pos
    while stack:
        i = stack.pop()
        if i in seen or i >= len(pos) or pos[i] < 0: continue
        seen.add(i)
        for r in S.REF.findall(ix.body(i)):
            r = int(r)
            if r not in seen: stack.append(r)
    return seen

from OCP.STEPControl import STEPControl_Reader
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.Message import Message
try:
    from OCP.Message import Message_Gravity
    for p in Message.DefaultMessenger_s().Printers(): p.SetTraceLevel(Message_Gravity.Message_Fail)
except Exception as e: pass

def mesh_shape(shape):
    BRepMesh_IncrementalMesh(shape, LIN, False, ANG, True)
    V, F, off = [], [], 0
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face_s(ex.Current()); loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f, loc)
        if tri is not None:
            tr = loc.Transformation(); n = tri.NbNodes()
            pts = np.empty((n, 3))
            for k in range(1, n + 1):
                p = tri.Node(k).Transformed(tr); pts[k - 1] = (p.X(), p.Y(), p.Z())
            m = tri.NbTriangles(); fs = np.empty((m, 3), dtype=np.int32)
            rev = f.Orientation() == TopAbs_REVERSED
            for k in range(1, m + 1):
                a, b, c = tri.Triangle(k).Get()
                fs[k - 1] = (a - 1, c - 1, b - 1) if rev else (a - 1, b - 1, c - 1)
            V.append(pts); F.append(fs + off); off += n
        ex.Next()
    if not V: return np.zeros((0, 3), np.float32), np.zeros((0, 3), np.int32)
    return np.vstack(V).astype(np.float32), np.vstack(F)

done = fail = 0
pdl = sorted(T['brep'])
part = int(os.environ.get('PART', '0')); nparts = int(os.environ.get('NPARTS', '1'))
for k, pd in enumerate(pdl):
    if k % nparts != part: continue
    out = f'{OUT}/{pd}.npz'
    if os.path.exists(out): continue
    if time.time() - t0 > BUDGET: print('budget reached'); break
    sr = T['sdr'][pd]
    seeds = [sdr_ent[pd]] + [e for e in srr_ent.get(sr, [])]
    ents = sorted(closure(seeds))
    tmp = f'/dev/shm/mini_{part}.step'
    with open(tmp, 'wb') as f:
        f.write(HEAD)
        for i in ents: f.write(ix.raw(i))
        f.write(b"ENDSEC;\nEND-ISO-10303-21;\n")
    try:
        r = STEPControl_Reader()
        st = r.ReadFile(tmp); r.TransferRoots(); shp = r.OneShape()
        v, fc = mesh_shape(shp)
        np.savez_compressed(out, v=v, f=fc)
        done += 1
        if len(fc) == 0: print('EMPTY', pd, T['pd'][pd][:50])
    except Exception as e:
        fail += 1; print('FAIL', pd, T['pd'][pd][:50], str(e)[:100])
    os.remove(tmp)
print('part', part, 'done', done, 'fail', fail, 'elapsed', round(time.time() - t0), 's')
