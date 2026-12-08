# Rewrites two nodes of docs/assets/roadmap/model/base_glb.js (rear_panel, tof_mount_rear) from the CAD bodies with the switch
# seat on the centre line (solids.py); every other node is copied byte for byte. Node ids, materials and extras are kept;
# extras.source is extended and extras.moved is added.
import base64, json, struct, sys, hashlib, numpy as np
RS = '/work/rear_switch'; sys.path.insert(0, RS)
import glb as G, loops as LP
SRC = RS + '/before_files/docs/assets/roadmap/model/base_glb.js'
OUT = '/work/openamrobot-docs/docs/assets/roadmap/model/base_glb.js'
BLZ = 0.098
C2F = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
pre, old, doc, b0 = G.load(SRC)
def weld(v, f):
    q = np.round(v / 1e-5).astype(np.int64)
    u, inv = np.unique(q, axis=0, return_inverse=True)
    f2 = inv.reshape(-1)[f]
    ok = (f2[:, 0] != f2[:, 1]) & (f2[:, 1] != f2[:, 2]) & (f2[:, 0] != f2[:, 2])
    return u * 1e-5, f2[ok]
def geom(name):   # definition frame mm (placement of both bodies is the identity) -> base_link frame m
    d = np.load(RS + '/mesh/' + name + '.npz'); v = (d['v'].astype(float) @ C2F.T) / 1000.0; v[:, 2] -= BLZ
    return weld(v, d['f'])
def clip(v, f, planes):
    """Exact cut of a triangle mesh by half-spaces [(origin, normal of the kept side)], no caps (numpy; the import used the
    VTK clip filter for the same cut, which does not load in this environment)."""
    tris = [v[t] for t in f]
    for o, n in planes:
        o = np.asarray(o, float); n = np.asarray(n, float); out = []
        for t in tris:
            d = (t - o) @ n
            if (d >= 0).all(): out.append(t); continue
            if (d < 0).all(): continue
            poly = []
            for i in range(3):
                a, b, da, db = t[i], t[(i + 1) % 3], d[i], d[(i + 1) % 3]
                if da >= 0: poly.append(a)
                if (da >= 0) != (db >= 0): poly.append(a + (b - a) * (da / (da - db)))
            for k in range(1, len(poly) - 1): out.append(np.array([poly[0], poly[k], poly[k + 1]]))
        tris = out
    vv = np.array(tris).reshape(-1, 3); ff = np.arange(len(vv)).reshape(-1, 3)
    return weld(vv, ff)
YC = 0.095
MOVED = ('switch opening and its four screw bosses drawn on the centre line (y 0), 167.1 mm above the floor: owner statement of 8 Dec 2026; '
         'the CAD of 6 Dec 2026 has them 26.0 mm to the left of the centre line (y +26.0 mm)')
plan = {'rear_panel': (geom('panel_moved'), '; the 57 mm switch opening is drawn on the centre line, the CAD has it 26.0 mm to the left (see moved)'),
        'tof_mount_rear': (clip(*geom('insert_moved'), [((0, YC, 0), (0, -1, 0)), ((0, -YC, 0), (0, 1, 0))]), '; the switch seat (57 mm opening, four screw bosses on a 55 x 55 mm pattern) is drawn on the centre line, the CAD has it 26.0 mm to the left (see moved)')}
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
meshes = []; nodes = []; rec = []
for n in doc['nodes']:
    if 'mesh' not in n: nodes.append(dict(n)); continue
    m = doc['meshes'][n['mesh']]; ex = dict(n.get('extras', {})); nid = ex.get('id', n['name'])
    if nid in plan:
        (v, f), add = plan[nid]; mat = m['primitives'][0]['material']
        assert len(m['primitives']) == 1
        ov, of = G.prim(old, doc, b0, m['primitives'][0])
        prims = [add_prim(v, f, mat)]
        if 'see moved' not in ex['source']: ex['source'] = ex['source'] + add
        ex['moved'] = MOVED
        rec.append(dict(node=nid, triangles_old=int(len(of)), triangles_new=int(len(f)), box_old_mm=[(ov.min(0) * 1000).round(1).tolist(), (ov.max(0) * 1000).round(1).tolist()], box_new_mm=[(v.min(0) * 1000).round(1).tolist(), (v.max(0) * 1000).round(1).tolist()]))
    else:
        prims = []
        for p in m['primitives']:
            v, f = G.prim(old, doc, b0, p); prims.append(add_prim(v, f, p['material']))
    meshes.append({'name': m['name'], 'primitives': prims})
    nn = {k: v for k, v in n.items() if k not in ('mesh', 'extras')}; nn['mesh'] = len(meshes) - 1; nn['extras'] = ex; nodes.append(nn)
while len(bin_) % 4: bin_.append(0)
out = {'asset': doc['asset'], 'scene': doc.get('scene', 0), 'scenes': doc['scenes'], 'nodes': nodes, 'meshes': meshes, 'materials': doc['materials'],
       'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(bin_)}]}
js = json.dumps(out, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
glb = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(bin_)) + struct.pack('<I', len(js)) + b'JSON' + js + struct.pack('<I', len(bin_)) + b'BIN\x00' + bytes(bin_)
b64 = base64.b64encode(glb).decode()
txt = 'window.BASE_GLB="' + '.'.join(b64[i:i + 16] for i in range(0, len(b64), 16)) + '";\n'
open(OUT, 'w', encoding='utf-8', newline='').write(pre + txt)
h0, h1 = G.node_hashes(SRC), G.node_hashes(OUT)
changed = sorted(k for k in h0 if h0[k] != h1.get(k)); same = sorted(k for k in h0 if h0[k] == h1.get(k))
print('glb bytes', len(old), '->', len(glb), '| js bytes', len(open(SRC, encoding='utf-8').read()), '->', len(pre + txt))
print('nodes', len(h0), len(h1), 'same', len(same), 'changed', changed, 'keys equal', sorted(h0) == sorted(h1))
json.dump({'changed': {k: [h0[k], h1[k]] for k in changed}, 'unchanged': {k: h0[k] for k in same}, 'rebuilt': rec,
           'glb_bytes': [len(old), len(glb)]}, open(RS + '/node_hashes.json', 'w'), indent=1)
for r in rec: print(r)
