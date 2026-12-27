# Decimate the visible bodies of the rev 4.6 issue 6 A1 STEP and write one GLB with rigid groups.
import pickle, json, re, struct, sys, hashlib, numpy as np, fast_simplification, collections
TARGET=int(sys.argv[1]) if len(sys.argv)>1 else 545000
OUT=sys.argv[2] if len(sys.argv)>2 else 'out/oamr2_rev46_issue6_A1.glb'
d=pickle.load(open('out/tess.pkl','rb')); B={b['i']:b for b in d['bodies']}; P=d['protos']
meta=json.load(open('vis/meta.json')); res=json.load(open('vis/res.json')); best=res['best']
MINPX=12
R=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)*1e-3
def srgb(l): l=np.clip(np.array(l,float),0,1); return np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)
def lin(s): s=np.array(s,float); return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
def hexlin(h): return lin([int(h[i:i+2],16)/255 for i in (1,3,5)]).tolist()
# RAL 2004 base colour for the page's filmic tone mapping: the STEP value (#f54512) renders red there, this value renders
# as the orange of the package renders (09_Renders)
RAL2004='#E8660F'
def material(b,c):
    """glTF material key for a body and one of its STEP colours (linear rgb)."""
    n=b['name']; cls=b['cls']; col=b['csv']['colour']; par=' / '.join(b['parents'])
    c=tuple(c) if c else (.5,.5,.5); s=srgb(c); grey=max(s)-min(s)<.06
    if col=='RAL 9006': return ('RAL 9006 satin (cover, front and rear panels, base, corner supports)','satin_coated_steel',hexlin('#A6A8A7'),.42,.35)
    if col=='RAL 9005' and cls=='side panel': return ('RAL 9005 satin (side panels)','powder_coated_steel',hexlin('#17181A'),.42,0)
    if col=='RAL 9005': return ('RAL 9005 black, printed','printed_petg',hexlin('#1A1A1D'),.6,0)
    if col=='RAL 2004' and 'printed' in cls: return ('RAL 2004 orange, printed','printed_petg',hexlin(RAL2004),.6,0)
    if col=='RAL 2004': return ('RAL 2004 satin (inner sheet metal)','powder_coated_steel',hexlin(RAL2004),.45,0)
    if col=='E-stop red': return ('E-stop red','plastic',list(c),.35,0)
    if col=='RESET blue': return ('RESET blue','plastic',list(c),.35,0)
    if 'EZ00647' in n or 'EZ00140' in n: return ('Lift profile, anodised aluminium','satin_aluminium',hexlin('#C9CDD2'),.4,.8)
    if cls.startswith('aluminium plate'): return ('Aluminium plate or profile','satin_aluminium',list(c),.4,.8)
    if 'tyre' in n.lower() or re.search(r'VSTH_35|wheel tread',n): return ('Rubber','rubber',hexlin('#161616'),.9,0)
    if re.search(r'LENS|S3_FILM|window|glass',n,re.I) or ('Gemini' in n and '0002_2_1' in n): return ('Sensor window','sensor_glass',hexlin('#050608'),.05,0)
    if 'igus' in par: return ('Energy chain, black plastic','plastic',hexlin('#18181A'),.5,0)
    if re.search(r'board \(PCB\)|PCB|shield board|real board|adapter NAV',n) and c[1]>c[0] and c[1]>c[2]: return ('PCB','pcb',list(c),.4,0)
    if grey and .25<s[0]<.9 and 'purchased' in cls: return ('Metal %02x'%int(s[0]*255),'satin_aluminium',list(c),.45,.8)
    q=[round(float(v)*16)/16 for v in s]
    return ('Plastic #%02x%02x%02x'%tuple(int(v*255) for v in q),'plastic',lin(q).tolist(),.55,0)
def weld(V,F):
    k=np.round(V/5e-6).astype(np.int64); u,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel()
    Vw=np.zeros((len(u),3)); Vw[inv]=V; F=inv[F]
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    return Vw,F
def simplify(V,F,target):
    if len(F)<=max(target,8): return V,F
    try:
        v,f=fast_simplification.simplify(V.astype(np.float32),F.astype(np.int32),target_count=int(max(target,8)),agg=5)
        if len(f)>=4: return v.astype(float),f.astype(np.int64)
    except Exception as e: print('simplify failed',e)
    return V,F
def cluster(V,F,target):
    a=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1).sum()/2
    cell=max(np.sqrt(a/max(target,4))*.6,1e-5); best=(V,F)
    for it in range(40):
        k=np.floor(V/cell).astype(np.int64); u,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel()
        cnt=np.bincount(inv,minlength=len(u)); Vn=np.stack([np.bincount(inv,V[:,c],len(u))/cnt for c in range(3)],1)
        Fn=inv[F]; Fn=Fn[(Fn[:,0]!=Fn[:,1])&(Fn[:,1]!=Fn[:,2])&(Fn[:,0]!=Fn[:,2])]
        if len(Fn):
            _,ui=np.unique(np.sort(Fn,1),axis=0,return_index=True); Fn=Fn[np.sort(ui)]
        if len(Fn)>=4: best=(Vn,Fn)
        if len(Fn)<=target*1.1: break
        cell*=1.2
    return best
def crease(V,F,ang=32):
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); a=np.linalg.norm(fn,axis=1); ok=a>1e-14; F=F[ok]; fn=fn[ok]; a=a[ok]
    fu=fn/a[:,None]; vn=np.zeros_like(V)
    for k in range(3): np.add.at(vn,F[:,k],fn)
    vn/=np.maximum(np.linalg.norm(vn,axis=1),1e-20)[:,None]
    cn=vn[F]                                   # per corner
    sharp=(np.einsum('fkc,fc->fk',cn,fu)<np.cos(np.radians(ang)))
    cn[sharp]=np.repeat(fu[:,None,:],3,1)[sharp]
    q=np.round(cn*127).astype(np.int8).reshape(-1,3)
    key=np.concatenate([F.reshape(-1,1).astype(np.int64),q.astype(np.int64)],1)
    u,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
    return V[u[:,0]],q[first],inv.reshape(-1,3)
# ---- weights and budgets
CLOSE=re.compile(r'Gemini|Emergency stop|RESET|UPR-J01|UPR-F01|ARM-01[12]|RPLIDAR|MEC-024|UI-00[34]|FRONT-PANEL|REAR-PANEL|SNS-[FR]01|Battery switch|Anderson|MaxSonar|push button|pilot|Sticker|UPR-J0[234]|Cover|Side panel|LFS-0')
kept=[m for m in meta if best[m['k']]>=MINPX]
def weight(m):
    b=B[m['i']]; s=m['name']+' / '+' / '.join(b['parents'][1:])
    if m['grp']=='chain': return None
    if CLOSE.search(s): return 5.0
    if m['grp'] in('lift','head'): return 3.0
    return 1.0 if best[m['k']]>=800 else .5
def budget(c): 
    t=0; out={}
    for m in kept:
        w=weight(m)
        n=m['nf'] if w is None else int(min(m['nf'],max(16,c*w*best[m['k']]**.8)))
        out[m['k']]=n; t+=n
    return t,out
CHAIN_TRIS=sum(m['nf'] for m in kept if m['grp']=='chain')
lo,hi=.01,200
for _ in range(50):
    c=(lo+hi)/2; t,bud=budget(c)
    if t>TARGET: hi=c
    else: lo=c
t,bud=budget(lo); print('budget c=%.3f total=%d kept=%d chain=%d'%(lo,t,len(kept),CHAIN_TRIS))
# ---- groups
LINK_PROTO=(1859,1860,1861); LINK_C=np.array([-166.5,593.5,69.0])   # centre of the prototype link (CAD mm): fixed run, 4th link from the top
def node_of(m):
    b=B[m['i']]; n=m['name']
    if m['grp']=='chain':
        if m['i'] in LINK_PROTO: return 'chain_link'
        if m['i']==1922: return 'base'          # fixed end piece
        if m['i']==1921: return 'lift_stage'    # moving end piece
        return None                              # the other 23 links are instances of the prototype
    if n.startswith('Hub motor turning part'): return 'wheel_left' if (b['bb'][0][2]+b['bb'][1][2])<0 else 'wheel_right'
    return {'base':'base','lift':'lift_stage','head':'head'}[m['grp']]
prim=collections.defaultdict(lambda:[[],[],[],0]); mats={}; bodies_out=[]; wheel={}
for m in kept:
    node=node_of(m)
    if node is None: continue
    b=B[m['i']]; v,f,ci,pal=P[b['proto']]
    W=v.astype(float)@b['M'][:,:3].T+b['M'][:,3]
    if np.linalg.det(b['M'][:,:3])<0: f=f[:,::-1]
    if node.startswith('wheel'): wheel.setdefault(node,[]).append((W.min(0),W.max(0)))
    if node=='chain_link': W=W-LINK_C
    W=W@R.T; nb=0
    for j,c in enumerate(pal):
        sel=f[ci==j]
        if not len(sel): continue
        mk=material(b,c); mats.setdefault(mk[0],mk)
        Vw,Fw=weld(W,sel)
        tgt=bud[m['k']]*len(sel)/len(f)
        Vs,Fs=simplify(Vw,Fw,tgt)
        if len(Fs)>1.3*max(tgt,8) and len(Fs)>60: Vs,Fs=cluster(Vs,Fs,max(tgt,8))
        if len(Fs)==0: continue
        Vc,Nc,Fc=crease(Vs,Fs)
        e=prim[(node,mk[0])]; e[0].append(Vc); e[1].append(Nc); e[2].append(Fc+e[3]); e[3]+=len(Vc); nb+=len(Fc)
    bodies_out.append(dict(body=m['i'],name=m['name'],node=node,triangles_step=m['nf'],triangles_glb=nb,visible_px=best[m['k']]))
wc={}
for k,v in wheel.items():
    mn=np.min([a for a,_ in v],0); mx=np.max([b for _,b in v],0); wc[k]=(((mn+mx)/2)@R.T).tolist(); print(k,'centre',wc[k],'dia',(mx-mn)[:2])
# ---- write GLB
bin_=bytearray(); views=[]; accs=[]; meshes={}; matl=list(mats.values()); mi={m[0]:i for i,m in enumerate(matl)}
def view(data,target,stride=None):
    while len(bin_)%4: bin_.append(0)
    v=dict(buffer=0,byteOffset=len(bin_),byteLength=len(data),target=target)
    if stride: v['byteStride']=stride
    bin_.extend(data); views.append(v); return len(views)-1
total=0; nodes_prims=collections.defaultdict(list)
for (node,mname),(Vl,Nl,Fl,_) in prim.items():
    V=np.concatenate(Vl).astype(np.float32); N=np.concatenate(Nl); F=np.concatenate(Fl).astype(np.uint32)
    if node.startswith('wheel'): V=V-np.array(wc[node],np.float32)
    total+=len(F)
    n4=np.zeros((len(N),4),np.int8); n4[:,:3]=N
    accs.append(dict(bufferView=view(V.tobytes(),34962),componentType=5126,count=len(V),type='VEC3',min=V.min(0).tolist(),max=V.max(0).tolist())); ap=len(accs)-1
    accs.append(dict(bufferView=view(n4.tobytes(),34962,4),componentType=5120,normalized=True,count=len(N),type='VEC3')); an=len(accs)-1
    accs.append(dict(bufferView=view(F.tobytes(),34963),componentType=5125,count=F.size,type='SCALAR')); ai=len(accs)-1
    nodes_prims[node].append(dict(attributes=dict(POSITION=ap,NORMAL=an),indices=ai,material=mi[mname]))
names=['base','wheel_left','wheel_right','lift_stage','head','chain_link']
gmesh=[dict(name=n,primitives=nodes_prims[n]) for n in names]
link_tris=sum(accs[p['indices']]['count']//3 for p in nodes_prims['chain_link'])
chain=dict(about='igus 1500.068.075.0 energy chain: the mesh of node chain_link is one link, centred, in the pose of the fixed run; the page places 24 instances along the U path for the lift position h (page frame, metres)',
  links=24,pitch=.0333333,first=.0305,radius=.075,x=LINK_C[0]/1000,y_fixed=-.069,y_moving=.081,z_fixed_top=.724,z_bend_centre_down=.473,z_moving_top_down=.814)
nodes=[dict(name='oamr2_rev46_issue6_A1',children=[1,2,3,4,6])]
nodes.append(dict(name='base',mesh=0))
nodes.append(dict(name='wheel_left',mesh=1,translation=wc['wheel_left']))
nodes.append(dict(name='wheel_right',mesh=2,translation=wc['wheel_right']))
nodes.append(dict(name='lift_stage',mesh=3,children=[5],extras=dict(about='moves along +z with the lift, 0 to 0.350 m')))
nodes.append(dict(name='head',mesh=4,extras=dict(about='camera yoke, cradle and rear frame; rigid on the lift stage')))
nodes.append(dict(name='chain_link',mesh=5,extras=chain))
gl=dict(asset=dict(version='2.0',generator='openamrobot-docs evidence/2026-12-27-grocery-workflow-videos/step_model/build_glb.py',
   extras=dict(source='openamr-platform-hw hw/rev4.6-issue6 da6e9a1c843e06b7111940610bf7c381933be1f8 mechanical/cad/OpenAMRobot_2.0_rev4.6/01_Full_assembly/MMP_00_00_00_000_full_assembly_rev24_A1.step.zip',
     sha256_zip='e8c3fef35090167647f5086fada917490ee5107db4291acdd139a771c2c9acf4',frame='x forward, y left, z up, metres, floor at z = 0 (CAD X, -Z, Y)',configuration='A1',
     triangles=int(total+link_tris*23),note='Visualization mesh for the grocery workflow videos; arms (OpenArm 2.0), fasteners, cables and bodies not visible from outside are not included')),
  extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=[0])],nodes=nodes,meshes=gmesh,
  materials=[dict(name=m[0],pbrMetallicRoughness=dict(baseColorFactor=list(map(float,m[2]))+[1.0],roughnessFactor=m[3],metallicFactor=m[4]),extras=dict(cls=m[1])) for m in matl],
  accessors=accs,bufferViews=views,buffers=[dict(byteLength=len(bin_))])
while len(bin_)%4: bin_.append(0)
gl['buffers'][0]['byteLength']=len(bin_)
js=json.dumps(gl,separators=(',',':')).encode(); js+=b' '*((4-len(js)%4)%4)
with open(OUT,'wb') as f:
    f.write(struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(bin_))); f.write(struct.pack('<I4s',len(js),b'JSON')); f.write(js); f.write(struct.pack('<I4s',len(bin_),b'BIN\0')); f.write(bin_)
allV=np.concatenate([np.concatenate(v[0])+ (0 if not k[0].startswith('wheel') else 0) for k,v in prim.items() if k[0]!='chain_link'])
print('triangles in file',total,'rendered with 24 links',total+link_tris*23,'bytes',12+8+len(js)+8+len(bin_),'materials',len(matl))
print('extent m',allV.min(0),allV.max(0),(allV.max(0)-allV.min(0))*1000)
json.dump(dict(target=TARGET,bodies_step=len(d['bodies']),bodies_tessellated=len(meta)+sum(1 for b in d['bodies'] if 'OpenArm 2.0' in b['parents'] and b.get('nf')),bodies_visible=len(kept),min_visible_px=MINPX,views=res['views'],px_mm=res['px']*1000,
  triangles_file=int(total),triangles_rendered=int(total+link_tris*23),materials=[m[0] for m in matl],bodies=bodies_out,extent_mm=((allV.max(0)-allV.min(0))*1000).round(2).tolist()),open(OUT.replace('.glb','_report.json'),'w'),indent=1)
