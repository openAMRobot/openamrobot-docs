# Export the placed CAD bodies (base_footprint, m) as flat float32 triangle soups per colour group, for the direct render.
import pickle, re, numpy as np, sys, json
sys.path.insert(0, '/work/cad')
import occ as O
occ = pickle.load(open('/work/cad/occ.pkl', 'rb'))
fast = re.compile(r'Screw|Nut |Nut_|Washer|DIN \d|ISO \d|GOST|screw|washer|T-nut|Senkschraube', re.I)
def group(o):
    p0 = o['path'][0]; full = ' / '.join(o['path'])
    if 'OpenArm' in full or 'openarm' in full: return 'arms'
    if p0.startswith('MMP.01') or 'COV-01' in full: return 'cover'
    if 'ZLLG80' in p0 or 'LPA-VSTH' in p0 or 'tire' in p0: return 'wheels'
    if 'electronics layout RH4' in p0 or 'ZLAC' in p0 or '8S1P' in p0 or 'DALY' in p0 or 'mb1367' in p0 or 'CAN Trans' in p0 or 'WAGO' in p0 or 'board envelopes' in p0: return 'electronics'
    if p0.startswith('UPPER BODY') or 'UPR-' in full or 'MEC-0' in full or 'ARM-01' in full or 'UI-00' in full or 'igus' in p0 or 'MEC-024' in full or 'MEC-025' in full or 'cable bundles' in p0: return 'upper'
    if 'Gemini' in full or 's3_continue' in p0 or 'MaxSonar' in p0 or 'TF-Luna' in full or 'LED' in full or 'LANBOO' in p0 or 'Anderson' in p0 or 'Locking Key' in full or 'Sticker' in p0: return 'sensors'
    return 'chassis'
G = {}; n = 0; skipped = 0
for o in occ:
    if not o['ntri']: continue
    if fast.search(o['path'][-1]) or np.linalg.norm(o['hi'] - o['lo']) < 0.012: skipped += 1; continue
    v, f = O.world(o)
    G.setdefault(group(o), []).append(v[f].reshape(-1, 3).astype('<f4')); n += len(f)
meta = {}
for k, parts in G.items():
    a = np.vstack(parts); a.tofile(f'/work/cad/direct/{k}.bin'); meta[k] = int(len(a) // 3)
json.dump(meta, open('/work/cad/direct/meta.json', 'w'))
print('triangles', n, 'bodies skipped (fasteners or under 12 mm)', skipped, meta)
