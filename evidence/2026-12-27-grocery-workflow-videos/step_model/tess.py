import sys, time, csv, pickle, numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString, TCollection_AsciiString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorSurf, XCAFDoc_ColorGen
from OCP.TDF import TDF_Label, TDF_Tool
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence, IndexedMap_TopoDS_Shape as TopTools_IndexedMapOfShape
from OCP.TDataStd import TDataStd_Name
from OCP.Quantity import Quantity_Color
from OCP.TopLoc import TopLoc_Location
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED, TopAbs_SOLID
from OCP.BRep import BRep_Tool
from OCP.TopoDS import TopoDS
step, csvp, outp = sys.argv[1:4]
LIN=float(sys.argv[4]) if len(sys.argv)>4 else 0.25
ANG=float(sys.argv[5]) if len(sys.argv)>5 else 0.30
t0=time.time()
def log(*a): print('[%7.1f]'%(time.time()-t0), *a, flush=True)
rows=list(csv.DictReader(open(csvp,encoding='utf-8-sig')))
bodies=[r for r in rows if r['body']!='']
SKIP={'fastener or standard part','cable or harness segment'}
doc=TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
rd=STEPCAFControl_Reader(); rd.SetColorMode(True); rd.SetNameMode(True)
st=rd.ReadFile(step); log('read',st)
rd.Transfer(doc); log('transferred')
stool=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ctool=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
def nm(l):
    n=TDataStd_Name()
    return n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), n) else ''
def ent(l):
    s=TCollection_AsciiString(); TDF_Tool.Entry_s(l,s); return s.ToCString()
def col(l):
    q=Quantity_Color()
    for t in (XCAFDoc_ColorSurf, XCAFDoc_ColorGen):
        if ctool.GetColor_s(l,t,q): return (q.Red(),q.Green(),q.Blue())
    return None
def mat(loc):
    t=loc.Transformation(); return np.array([[t.Value(r,c) for c in range(1,5)] for r in range(1,4)])
protos={}
def proto(label):
    e=ent(label)
    if e in protos: return protos[e]
    shape=stool.GetShape_s(label)
    base=col(label)
    fmap=TopTools_IndexedMapOfShape(); fcols={}
    subs=TDF_LabelSequence(); stool.GetSubShapes_s(label,subs)
    solids=[];
    for i in range(1,subs.Length()+1):
        sl=subs.Value(i); c=col(sl)
        if c is None: continue
        ss=stool.GetShape_s(sl)
        if ss.ShapeType()==TopAbs_FACE:
            k=fmap.Add(ss.Located(TopLoc_Location())); fcols[k]=c
        else: solids.append((ss,c))
    for ss,c in solids:
        ex=TopExp_Explorer(ss,TopAbs_FACE)
        while ex.More():
            f=ex.Current().Located(TopLoc_Location())
            if fmap.FindIndex(f)==0:
                k=fmap.Add(f); fcols[k]=c
            ex.Next()
    BRepMesh_IncrementalMesh(shape,LIN,False,ANG,True)
    V=[];F=[];C=[];pal=[];pidx={};off=0
    ex=TopExp_Explorer(shape,TopAbs_FACE)
    while ex.More():
        f=TopoDS.Face(ex.Current()); loc=TopLoc_Location()
        tri=BRep_Tool.Triangulation_s(f,loc)
        if tri is not None and tri.NbTriangles()>0:
            n=tri.NbNodes()
            P=np.array([(p.X(),p.Y(),p.Z()) for p in (tri.Node(i) for i in range(1,n+1))])
            M=mat(loc); P=P@M[:,:3].T+M[:,3]
            T=np.array([tri.Triangle(i).Get() for i in range(1,tri.NbTriangles()+1)],dtype=np.int64)-1
            if f.Orientation()==TopAbs_REVERSED: T=T[:,::-1]
            k=fmap.FindIndex(f.Located(TopLoc_Location()))
            c=fcols.get(k) if k else None
            if c is None: c=base
            if c not in pidx: pidx[c]=len(pal); pal.append(c)
            V.append(P.astype(np.float32)); F.append(T+off); C.append(np.full(len(T),pidx[c],np.uint8)); off+=n
        ex.Next()
    if V: r=(np.concatenate(V),np.concatenate(F).astype(np.int32),np.concatenate(C),pal)
    else: r=(np.zeros((0,3),np.float32),np.zeros((0,3),np.int32),np.zeros(0,np.uint8),[])
    protos[e]=r; return r
out=[]; cnt=[0]; mism=[0]
def walk(label,loc,path,names,inst):
    if stool.IsAssembly_s(label):
        comps=TDF_LabelSequence(); stool.GetComponents_s(label,comps,False)
        for i in range(1,comps.Length()+1):
            c=comps.Value(i); ref=TDF_Label()
            if stool.IsReference_s(c) and stool.GetReferredShape_s(c,ref):
                walk(ref,loc.Multiplied(stool.GetLocation_s(c)),path+[ent(c)],names+[nm(ref)],c)
    else:
        i=cnt[0]; cnt[0]+=1
        iname=nm(inst) if inst is not None else nm(label)
        row=bodies[i] if i<len(bodies) else None
        cls=row['class'] if row else ''
        if row is None or row['name']!=iname:
            mism[0]+=1
            if mism[0]<20: log('MISMATCH',i,iname,'|',row and row['name'])
        b=dict(i=i,name=iname,pname=nm(label),path=path,parents=names,proto=ent(label),cls=cls,csv=row,M=mat(loc))
        if cls not in SKIP:
            V,F,C,pal=proto(label)
            b['nv']=len(V); b['nf']=len(F)
            if len(V):
                W=V@b['M'][:,:3].T+b['M'][:,3]; b['bb']=(W.min(0).tolist(),W.max(0).tolist())
        out.append(b)
        if i%200==0: log('body',i,iname[:50],sum(len(p[1]) for p in protos.values()))
free=TDF_LabelSequence(); stool.GetFreeShapes(free); log('free',free.Length())
for i in range(1,free.Length()+1):
    l=free.Value(i); walk(l,TopLoc_Location(),[ent(l)],[nm(l)],None)
log('bodies',cnt[0],'mismatch',mism[0],'protos',len(protos),'tris',sum(len(p[1]) for p in protos.values()))
pickle.dump(dict(bodies=out,protos=protos),open(outp,'wb'),protocol=4); log('saved')
