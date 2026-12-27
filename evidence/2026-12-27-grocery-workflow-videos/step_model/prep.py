# select bodies, assign groups, write the ID-render input
import pickle, numpy as np, json, re
d=pickle.load(open('out/tess.pkl','rb')); B=d['bodies']; P=d['protos']
R=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)*1e-3   # CAD mm (X fwd, Y up, Z right) -> page m (x fwd, y left, z up)
sel=[]
for b in B:
    if b.get('nf',0)==0: continue
    p=b['parents']; n=b['name']
    if 'OpenArm 2.0' in p: b['grp']='drop:openarm'; continue
    if re.search(r'FOV|field of view|scan plane|keep-out|keep out|envelope of the stroke|swept', n+' '.join(p), re.I) and not re.search('with FOV',' '.join(p[:-1])+' ' ) : pass
    b['grp']='base'
    if p[1].startswith('MMP.20'):
        y0=b['bb'][0][1]
        if p[2].startswith('igus'):
            b['grp']='chain'
        elif (y0>=780 and 'EZ00199' not in n and 'Taptite' not in n) or 'EZ00140' in n or n.startswith('UPR-J02'):
            b['grp']='lift'
            if re.match(r'ARM-011', n) or 'ZED' in n or 'ZED' in ' '.join(p): b['grp']='head'
    sel.append(b)
print(len(sel), sum(b['nf'] for b in sel))
import collections; print(collections.Counter(b['grp'] for b in sel))
for b in B:
    if re.search(r'FOV|ZED|Gemini|cone|frustum|ray', b['name']+' | '+' / '.join(b['parents'][2:]), re.I) and b.get('nf',0): print(b['i'],b['grp'],b['nf'],b['name'][:60],'|',' / '.join(b['parents'][2:])[:90], [round(v) for v in b['bb'][0]+b['bb'][1]])
V=[];F=[];ID=[];meta=[];off=0
for k,b in enumerate(sel):
    v,f,c,pal=P[b['proto']]
    w=(v.astype(float)@b['M'][:,:3].T+b['M'][:,3])@R.T
    if np.linalg.det(b['M'][:,:3])<0: f=f[:,::-1]
    V.append(w.astype(np.float32)); F.append(f+off); off+=len(v)
    ID.append(np.full(len(v),k+1,np.uint32)); meta.append(dict(k=k+1,i=b['i'],grp=b['grp'],nf=int(b['nf']),name=b['name']))
V=np.concatenate(V);F=np.concatenate(F).astype(np.uint32);ID=np.concatenate(ID)
col=np.stack([ID&255,(ID>>8)&255,(ID>>16)&255,np.full(len(ID),255)],1).astype(np.uint8)
V.tofile('vis/pos.bin');F.tofile('vis/idx.bin');col.tofile('vis/col.bin')
mov=np.array([m['grp'] in('lift','head') for m in meta])[ID-1].astype(np.uint8); mov.tofile('vis/mov.bin')
json.dump(meta,open('vis/meta.json','w'))
pickle.dump([b['i'] for b in sel],open('vis/sel.pkl','wb'))
print(V.shape,F.shape,V.min(0),V.max(0))
