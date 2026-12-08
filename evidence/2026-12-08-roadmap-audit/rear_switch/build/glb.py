import base64, json, struct, hashlib, re, numpy as np
def load(js_path):
    t = open(js_path, encoding='utf-8').read()
    i = t.index('window.BASE_GLB="'); pre = t[:i]
    b64 = t[i + len('window.BASE_GLB="'):t.rindex('"')].replace('.', '')
    glb = base64.b64decode(b64)
    jl = struct.unpack('<I', glb[12:16])[0]
    doc = json.loads(glb[20:20 + jl]); b0 = 28 + jl
    return pre, glb, doc, b0
def prim(glb, doc, b0, p):
    a = doc['accessors'][p['attributes']['POSITION']]; bv = doc['bufferViews'][a['bufferView']]
    o = b0 + bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    v = np.frombuffer(glb[o:o + a['count'] * 12], dtype='<f4').reshape(-1, 3)
    ia = doc['accessors'][p['indices']]; ibv = doc['bufferViews'][ia['bufferView']]
    dt = '<u2' if ia['componentType'] == 5123 else '<u4'
    o2 = b0 + ibv.get('byteOffset', 0) + ia.get('byteOffset', 0)
    idx = np.frombuffer(glb[o2:o2 + ia['count'] * np.dtype(dt).itemsize], dtype=dt)
    return v, idx.reshape(-1, 3)
def node_hashes(js_path):
    pre, glb, doc, b0 = load(js_path); out = {}
    for n in doc['nodes']:
        if 'mesh' not in n: 
            out['(group) ' + n.get('name', '?')] = hashlib.sha256(json.dumps(n, sort_keys=True).encode()).hexdigest()[:16]; continue
        m = doc['meshes'][n['mesh']]; h = hashlib.sha256()
        h.update(json.dumps({k: v for k, v in n.items() if k != 'mesh'}, sort_keys=True).encode())
        h.update(m['name'].encode())
        for p in m['primitives']:
            v, f = prim(glb, doc, b0, p); h.update(v.tobytes()); h.update(f.astype('<u4').tobytes()); h.update(str(p['material']).encode())
        out[n.get('extras', {}).get('id', n['name'])] = h.hexdigest()[:16]
    return out
