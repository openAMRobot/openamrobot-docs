# Rebuild docs/assets/roadmap/model/base_glb.js: chassis nodes from the full-robot CAD of 6 Dec 2026, other nodes kept.
import base64, json, struct, pickle, sys, os, re, hashlib
import numpy as np
W = '/work/cad'
sys.path.insert(0, W)
import occ as O
REPO = '/work/openamrobot-docs'
OUTJS = REPO + '/docs/assets/roadmap/model/base_glb.js'
BLZ = 0.098
CAD = 'full-robot CAD of 6 Dec 2026 (STEP assembly MMP.00.00.00.000 rev2, v173)'
old = open(W + '/base_old.glb', 'rb').read()
jl = struct.unpack('<I', old[12:16])[0]
doc = json.loads(old[20:20 + jl]); b0 = 28 + jl
occ = pickle.load(open(W + '/occ.pkl', 'rb'))

def find(pred):
    return [o for o in occ if pred(o) and o['ntri']]
def by_last(sub):
    return find(lambda o: sub in o['path'][-1])
def weld(v, f):
    q = np.round(v / 1e-5).astype(np.int64)
    u, inv = np.unique(q, axis=0, return_inverse=True)
    f2 = inv[f]
    ok = (f2[:, 0] != f2[:, 1]) & (f2[:, 1] != f2[:, 2]) & (f2[:, 0] != f2[:, 2])
    return u * 1e-5, f2[ok]
def geom(os_):
    V, F, off = [], [], 0
    for o in os_:
        v, f = O.world(o); V.append(v); F.append(f + off); off += len(v)
    v = np.vstack(V); f = np.vstack(F); v = v.copy(); v[:, 2] -= BLZ
    return weld(v, f)
def clip(v, f, planes):
    """Exact cut of a triangle mesh by half-spaces [(origin, normal kept side)] with VTK (no caps)."""
    from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray, vtkPlane
    from vtkmodules.vtkCommonCore import vtkPoints
    from vtkmodules.vtkFiltersCore import vtkClipPolyData, vtkTriangleFilter
    from vtkmodules.util.numpy_support import numpy_to_vtk, vtk_to_numpy, numpy_to_vtkIdTypeArray
    pd = vtkPolyData(); pts = vtkPoints(); pts.SetData(numpy_to_vtk(np.ascontiguousarray(v, dtype=np.float64), deep=True)); pd.SetPoints(pts)
    cells = vtkCellArray(); conn = np.hstack([np.full((len(f), 1), 3), f]).astype(np.int64).ravel()
    cells.SetCells(len(f), numpy_to_vtkIdTypeArray(conn, deep=True)); pd.SetPolys(cells)
    cur = pd
    for o, n in planes:
        pl = vtkPlane(); pl.SetOrigin(*o); pl.SetNormal(*n)
        c = vtkClipPolyData(); c.SetInputData(cur); c.SetClipFunction(pl); c.SetValue(0.0); c.Update(); cur = c.GetOutput()
    t = vtkTriangleFilter(); t.SetInputData(cur); t.Update(); o = t.GetOutput()
    vv = vtk_to_numpy(o.GetPoints().GetData()).astype(float); ff = vtk_to_numpy(o.GetPolys().GetConnectivityArray()).reshape(-1, 3)
    return weld(vv, ff)
YC, ZC = 0.095, 0.115 - BLZ
plan = {}   # node id -> list of (label, v, f)
def one(nid, sub, label=None):
    os_ = by_last(sub); assert os_, sub
    v, f = geom(os_); plan.setdefault(nid, []).append((label or os_[0]['path'][-1], v, f)); return os_
one('base_plate', 'MMP.02.00.00.001 Base')
one('front_panel', 'MMP_front_panel_revF')
one('rear_panel', 'MMP_rear_panel_revH')
for o in by_last('MMP.00.00.00.003 Side panel'):
    v, f = geom([o]); plan['side_panel_left' if v[:, 1].mean() > 0 else 'side_panel_right'] = [(o['path'][-1], v, f)]
for o in find(lambda o: 'MMP.05.00.00.001 Support' in o['path'][-1]):
    v, f = geom([o]); c = v.mean(0)
    plan['support_%s_%s' % ('front' if c[0] > 0 else 'rear', 'left' if c[1] > 0 else 'right')] = [(o['path'][-1], v, f)]
one('centre_bracket', 'OAMR2-ARCH-01_Center_bracket_arch_R3')
one('centre_bracket', 'OAMR2-ARCH-02_Lift_support_post')
one('centre_bracket', 'MEC-022_arch_backing_plate_revC')
one('cover', 'OAMR2-COV-01 Cover rev R2')
for o in by_last('MMP.01.00.00.002 Cover flange'):
    v, f = geom([o]); plan['cover_flange_front' if v[:, 0].mean() > 0 else 'cover_flange_rear'] = [(o['path'][-1], v, f)]
one('lidar_support', 'OAMR2-LDR-01_LiDAR_support_revR2')
one('lidar_spacer', 'OAMR2-LDR-02_LiDAR_spacer_revR2')
fo = by_last('SNS-F01_front_panel_insert_revD'); v, f = geom(fo)
F01 = 'SNS-F01 front panel insert rev D (one printed part; '
plan['ultrasonic_mount_front_left'] = [(F01 + 'its region y > 95 mm)',) + clip(v, f, [((0, YC, 0), (0, 1, 0))])]
plan['ultrasonic_mount_front_right'] = [(F01 + 'its region y < -95 mm)',) + clip(v, f, [((0, -YC, 0), (0, -1, 0))])]
plan['tof_mount_front'] = [(F01 + 'its centre region below z 115 mm)',) + clip(v, f, [((0, YC, 0), (0, -1, 0)), ((0, -YC, 0), (0, 1, 0)), ((0, 0, ZC), (0, 0, -1))])]
plan['camera_mount'] = [(F01 + 'its centre region above z 115 mm)',) + clip(v, f, [((0, YC, 0), (0, -1, 0)), ((0, -YC, 0), (0, 1, 0)), ((0, 0, ZC), (0, 0, 1))])]
ro = by_last('SNS-R01_rear_panel_insert_revL'); v, f = geom(ro)
R01 = 'SNS-R01 rear panel insert rev L (one printed part; '
plan['ultrasonic_mount_rear_left'] = [(R01 + 'its region y > 95 mm)',) + clip(v, f, [((0, YC, 0), (0, 1, 0))])]
plan['ultrasonic_mount_rear_right'] = [(R01 + 'its region y < -95 mm)',) + clip(v, f, [((0, -YC, 0), (0, -1, 0))])]
plan['tof_mount_rear'] = [(R01 + 'its centre region)',) + clip(v, f, [((0, YC, 0), (0, -1, 0)), ((0, -YC, 0), (0, 1, 0))])]

# ---- write the new GLB
bin_ = bytearray(); acc = []; views = []
def add_view(data, target):
    while len(bin_) % 4: bin_.append(0)
    views.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(data), 'target': target}); bin_.extend(data); return len(views) - 1
def add_prim(v, f, mat):
    v32 = np.asarray(v, dtype='<f4'); n = len(v32)
    a = {'bufferView': add_view(v32.tobytes(), 34962), 'componentType': 5126, 'count': n, 'type': 'VEC3', 'max': [float(x) for x in v32.max(0)], 'min': [float(x) for x in v32.min(0)]}
    acc.append(a); pa = len(acc) - 1
    idx = np.asarray(f, dtype='<u2' if n < 65536 else '<u4').reshape(-1)
    acc.append({'bufferView': add_view(idx.tobytes(), 34963), 'componentType': 5123 if n < 65536 else 5125, 'count': int(len(idx)), 'type': 'SCALAR'})
    return {'attributes': {'POSITION': pa}, 'indices': len(acc) - 1, 'material': mat}
def old_prim(p):
    a = doc['accessors'][p['attributes']['POSITION']]; bv = doc['bufferViews'][a['bufferView']]
    v = np.frombuffer(old[b0 + bv.get('byteOffset', 0): b0 + bv.get('byteOffset', 0) + bv['byteLength']], dtype='<f4').reshape(-1, 3)
    ia = doc['accessors'][p['indices']]; ibv = doc['bufferViews'][ia['bufferView']]
    idx = np.frombuffer(old[b0 + ibv.get('byteOffset', 0): b0 + ibv.get('byteOffset', 0) + ibv['byteLength']], dtype='<u2' if ia['componentType'] == 5123 else '<u4')
    return v, idx.reshape(-1, 3)
meshes = []; nodes = []; prov = []
for n in doc['nodes']:
    if 'mesh' not in n:
        nn = dict(n); nodes.append(nn); continue
    m = doc['meshes'][n['mesh']]; ex = dict(n.get('extras', {})); nid = ex.get('id', n['name'])
    oldv = np.vstack([old_prim(p)[0] for p in m['primitives']]); oldt = sum(len(old_prim(p)[1]) for p in m['primitives'])
    if nid in plan:
        mat = m['primitives'][0]['material']
        prims = [add_prim(v, f, mat) for (_, v, f) in plan[nid]]
        labels = [l for (l, _, _) in plan[nid]]
        ex['source'] = 'Part ' + '; '.join(labels) + ' of the ' + CAD + '; tessellated at 0.6 mm chord height'
        ex['cad'] = '2026-12-06'
        newv = np.vstack([v for (_, v, f) in plan[nid]]); newt = sum(len(f) for (_, v, f) in plan[nid])
        prov.append({'node': nid, 'cad_parts': labels, 'triangles_old': int(oldt), 'triangles_new': int(newt),
                     'box_old_mm': [(oldv.min(0) * 1000).round(1).tolist(), (oldv.max(0) * 1000).round(1).tolist()],
                     'box_new_mm': [(newv.min(0) * 1000).round(1).tolist(), (newv.max(0) * 1000).round(1).tolist()]})
    else:
        prims = []
        for p in m['primitives']:
            v, f = old_prim(p); prims.append(add_prim(v, f, p['material']))
        prov.append({'node': nid, 'cad_parts': None, 'kept': 'unchanged from the 9 Nov 2026 asset', 'triangles_old': int(oldt), 'triangles_new': int(oldt)})
    meshes.append({'name': m['name'], 'primitives': prims})
    if nid.startswith('ultrasonic_') and 'mount' not in nid: ex['placeholder'] = True  # MB7060 outline kept; BOM 7.17-F SNS-002 is the MB1240 (registry label)
    nn = {k: v for k, v in n.items() if k not in ('mesh', 'extras')}; nn['mesh'] = len(meshes) - 1; nn['extras'] = ex; nodes.append(nn)
root = nodes[doc['scenes'][0]['nodes'][0]]
rx = dict(root.get('extras', {})); rx['cad_update'] = 'chassis nodes with extras.cad = 2026-12-06 are re-derived from the ' + CAD + '; the other nodes are unchanged'
root['extras'] = rx
while len(bin_) % 4: bin_.append(0)
out = {'asset': doc['asset'], 'scene': doc.get('scene', 0), 'scenes': doc['scenes'], 'nodes': nodes, 'meshes': meshes, 'materials': doc['materials'],
       'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(bin_)}]}
js = json.dumps(out, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
glb = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(bin_)) + struct.pack('<I', len(js)) + b'JSON' + js + struct.pack('<I', len(bin_)) + b'BIN\x00' + bytes(bin_)
open(W + '/base_new.glb', 'wb').write(glb)
b64 = base64.b64encode(glb).decode()
txt = 'window.BASE_GLB="' + '.'.join(b64[i:i + 16] for i in range(0, len(b64), 16)) + '";\n'
head = open(W + '/base_glb_old.js', encoding='utf-8').read()
pre = head[:head.index('window.BASE_GLB=')]
open(OUTJS, 'w', encoding='utf-8').write(pre + txt)
json.dump({'cad': CAD, 'nodes': prov}, open(W + '/glb_provenance.json', 'w'), indent=1)
print('glb bytes', len(glb), 'js bytes', len(pre + txt), 'tris', sum(p['triangles_new'] for p in prov), 'pre', repr(pre[:80]))
for p in prov:
    if p['cad_parts']: print(p['node'], p['triangles_old'], '->', p['triangles_new'], p['box_old_mm'], p['box_new_mm'])
