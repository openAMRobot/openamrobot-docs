# Rear panel rev H and rear insert SNS-R01 rev L of the CAD of 6 Dec 2026 with the switch seat moved from 26 mm left of the
# centre line to the centre line (owner statement of 8 Dec 2026). OpenCascade booleans on the CAD bodies, then
# the tessellation of the import (0.6 mm chord height, 0.7 rad). Output: npz meshes in the definition frame (mm).
import os, sys, pickle, re, numpy as np
W = '/work/env'; RS = '/work/rear_switch'
sys.path.insert(0, W + '/cad')
import stepidx as S
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED, TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
LIN, ANG = 0.6, 0.7
ix = S.Idx(); T = pickle.load(open(W + '/cad/tree.pkl', 'rb'))
pds = {i: ix.refs(i)[0] for i in ix.find(rb'PRODUCT_DEFINITION_SHAPE')}
sdr_ent, srr_ent = {}, {}
for i in ix.find(rb'SHAPE_DEFINITION_REPRESENTATION'):
    a, b = ix.refs(i)[:2]
    if pds.get(a) in T['pd']: sdr_ent[pds[a]] = i
for i in ix.find(rb'SHAPE_REPRESENTATION_RELATIONSHIP'):
    a, b = ix.refs(i)[:2]
    srr_ent.setdefault(a, []).append(i); srr_ent.setdefault(b, []).append(i)
HEAD = b"ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('mini'),'2;1');\nFILE_NAME('mini','2026-12-08',(''),(''),'','','');\nFILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 3 1 1 }'));\nENDSEC;\nDATA;\n"
def closure(seeds):
    seen = set(); stack = list(seeds); pos = ix.pos
    while stack:
        i = stack.pop()
        if i in seen or i >= len(pos) or pos[i] < 0: continue
        seen.add(i)
        for r in S.REF.findall(ix.body(i)):
            r = int(r)
            if r not in seen: stack.append(r)
    return seen
def load(pd):
    sr = T['sdr'][pd]; ents = sorted(closure([sdr_ent[pd]] + list(srr_ent.get(sr, []))))
    tmp = '/dev/shm/mini_rs_%d.step' % pd
    with open(tmp, 'wb') as f:
        f.write(HEAD)
        for i in ents: f.write(ix.raw(i))
        f.write(b"ENDSEC;\nEND-ISO-10303-21;\n")
    r = STEPControl_Reader(); r.ReadFile(tmp); r.TransferRoots(); shp = r.OneShape(); os.remove(tmp)
    return shp
def mesh_shape(shape):
    BRepMesh_IncrementalMesh(shape, LIN, False, ANG, True)
    V, F, off = [], [], 0
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face_s(ex.Current()); loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f, loc)
        if tri is not None:
            tr = loc.Transformation(); n = tri.NbNodes(); pts = np.empty((n, 3))
            for k in range(1, n + 1):
                p = tri.Node(k).Transformed(tr); pts[k - 1] = (p.X(), p.Y(), p.Z())
            m = tri.NbTriangles(); fs = np.empty((m, 3), dtype=np.int32); rev = f.Orientation() == TopAbs_REVERSED
            for k in range(1, m + 1):
                a, b, c = tri.Triangle(k).Get(); fs[k - 1] = (a - 1, c - 1, b - 1) if rev else (a - 1, b - 1, c - 1)
            V.append(pts); F.append(fs + off); off += n
        ex.Next()
    return np.vstack(V).astype(np.float32), np.vstack(F)
def cylinders(shape):
    out = []; ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        s = BRepAdaptor_Surface(TopoDS.Face_s(ex.Current()))
        if s.GetType() == GeomAbs_Cylinder:
            c = s.Cylinder(); l = c.Location(); d = c.Axis().Direction()
            out.append((round(c.Radius(), 4), round(l.Y(), 4), round(l.Z(), 4), round(abs(d.X()), 3), round(s.FirstVParameter(), 3), round(s.LastVParameter(), 3), round(l.X(), 3)))
        ex.Next()
    return out
def vol(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); return g.Mass()
def cyl(x0, x1, y, z, r):   # axis along +x of the definition frame (CAD: x forward, y up, z right)
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x0, y, z), gp_Dir(1, 0, 0)), r, x1 - x0).Shape()
def fuse(a, b):
    o = BRepAlgoAPI_Fuse(a, b); o.Build(); assert o.IsDone(); return o.Shape()
def cut(a, b):
    o = BRepAlgoAPI_Cut(a, b); o.Build(); assert o.IsDone(); return o.Shape()
def unify(s):
    u = ShapeUpgrade_UnifySameDomain(s, True, True, True); u.Build(); return u.Shape()
def nsolids(s):
    n = 0; ex = TopExp_Explorer(s, TopAbs_SOLID)
    while ex.More(): n += 1; ex.Next()
    return n
facts = {}
# ---- rear panel
panel = load(3025512)
big = sorted(set(c for c in cylinders(panel) if c[0] > 20))
print('panel cylinders r > 20 (r, y_up, z_right, |dx|):', big)
r, yc, zc = big[0][0], big[0][1], big[0][2]
facts['panel_hole'] = dict(d=2 * r, height_mm=yc, lateral_left_mm=-zc)
v0 = vol(panel)
p2 = fuse(panel, cyl(-390.0, -388.0, yc, zc, r + 0.5))
p2 = cut(p2, cyl(-391.0, -387.0, yc, 0.0, r))
p2 = unify(p2)
print('panel volume before', round(v0, 1), 'after', round(vol(p2), 1), 'solids', nsolids(panel), nsolids(p2))
v, f = mesh_shape(p2); np.savez_compressed(RS + '/mesh/panel_moved.npz', v=v, f=f); print('panel moved tris', len(f))
# ---- rear insert
ins = load(3025521)
cs = sorted(set(c for c in cylinders(ins) if abs(c[1] - yc) < 40 and abs(c[2] - zc) < 40))
print('insert cylinders near the seat:', cs)
v0 = vol(ins)
old = [(yc + a, zc + b) for a in (-27.5, 27.5) for b in (-27.5, 27.5)]
new = [(yc + a, 0.0 + b) for a in (-27.5, 27.5) for b in (-27.5, 27.5)]
facts['insert_seat'] = dict(old_pattern=old, new_pattern=new)
s = ins
for (y, z) in old: s = cut(s, cyl(-378.0, -369.0, y, z, 7.0))         # old bosses off
for (y, z) in old: s = fuse(s, cyl(-382.5, -378.0, y, z, 3.4))        # old pilot holes closed
s = fuse(s, cyl(-388.0, -378.0, yc, zc, r + 0.5))                     # old opening closed
s = cut(s, cyl(-389.0, -377.0, yc, 0.0, r))                            # opening on the centre line
for (y, z) in new: s = fuse(s, cyl(-378.0, -370.0, y, z, 6.0))        # bosses
for (y, z) in new: s = cut(s, cyl(-379.0, -369.0, y, z, 2.8))         # pilot holes
s = unify(s)
print('insert volume before', round(v0, 1), 'after', round(vol(s), 1), 'solids', nsolids(ins), nsolids(s))
v, f = mesh_shape(s); np.savez_compressed(RS + '/mesh/insert_moved.npz', v=v, f=f); print('insert moved tris', len(f))
import json; json.dump(facts, open(RS + '/solids_facts.json', 'w'), indent=1)
