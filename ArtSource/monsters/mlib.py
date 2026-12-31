"""Shared SDF-sculpt / unwrap / bake / skin / export toolkit for the monster scripts."""
import bpy, bmesh, numpy as np, math, os, time, sys
import openvdb
from mathutils import Vector, Matrix
SRC=os.path.dirname(os.path.abspath(__file__))
PREV=os.path.join(SRC,"previews")
OUT=os.path.normpath(os.path.join(SRC,"..","..","Backshots","Assets","Art","Monsters"))
T0=time.time()
def log(*a): print("[%6.1f]"%(time.time()-T0),*a,flush=True)
V=lambda *a: np.array(a,dtype=np.float64)

# ---------------------------------------------------------------- noise
def _h(ix,iy,iz,s):
    n=(ix.astype(np.uint32)*np.uint32(374761393)+iy.astype(np.uint32)*np.uint32(668265263)+iz.astype(np.uint32)*np.uint32(2147483647)+np.uint32((s*1274126177)&0xffffffff))
    n=(n^(n>>np.uint32(13)))*np.uint32(1274126177); n^=n>>np.uint32(16)
    n=n*np.uint32(2654435761); return n^(n>>np.uint32(15))
def noise(P,f=1.0,seed=0):
    """gradient noise ~[-1,1]; f scalar or 3-vector"""
    p=np.asarray(P,dtype=np.float32)*np.asarray(f,dtype=np.float32)+np.float32(1000.37+seed*7.13)
    i=np.floor(p).astype(np.int64); r=(p-i).astype(np.float32); u=r*r*r*(r*(r*6-15)+10)
    out=0
    for dx in (0,1):
        wx=u[:,0] if dx else 1-u[:,0]
        for dy in (0,1):
            wy=u[:,1] if dy else 1-u[:,1]
            for dz in (0,1):
                wz=u[:,2] if dz else 1-u[:,2]
                h=_h(i[:,0]+dx,i[:,1]+dy,i[:,2]+dz,seed)
                gx=(h&1023).astype(np.float32)/511.5-1; gy=((h>>10)&1023).astype(np.float32)/511.5-1; gz=((h>>20)&1023).astype(np.float32)/511.5-1
                out=out+wx*wy*wz*(gx*(r[:,0]-dx)+gy*(r[:,1]-dy)+gz*(r[:,2]-dz))
    return out*1.4
def fbm(P,f=1.0,o=4,seed=0,gain=.5):
    a=1;t=0;n=0;f=np.asarray(f,dtype=np.float32)
    for k in range(o): t=t+a*noise(P,f*2**k,seed+k*17); n+=a; a*=gain
    return t/n*1.5
def ridged(P,f=1.0,o=3,seed=0):
    a=1;t=0;n=0;f=np.asarray(f,dtype=np.float32)
    for k in range(o): t=t+a*(1-np.abs(noise(P,f*2**k,seed+k*17))*2.2); n+=a; a*=.5
    return np.clip(t/n,0,1)
def worley(P,f=1.0,seed=0):
    """F1,F2"""
    p=np.asarray(P,dtype=np.float32)*np.asarray(f,dtype=np.float32)+1000.0
    i=np.floor(p).astype(np.int64); r=(p-i).astype(np.float32)
    a=np.full(len(p),9,np.float32); b=a.copy()
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            for dz in (-1,0,1):
                h=_h(i[:,0]+dx,i[:,1]+dy,i[:,2]+dz,seed)
                q=((h&1023)/1023.+dx-r[:,0])**2+(((h>>10)&1023)/1023.+dy-r[:,1])**2+(((h>>20)&1023)/1023.+dz-r[:,2])**2
                b=np.where(q<a,a,np.minimum(b,q)); a=np.minimum(a,q)
    return np.sqrt(a),np.sqrt(b)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t):
    t=np.asarray(t)[:,None] if np.ndim(t)==1 else t
    return np.asarray(a)*(1-t)+np.asarray(b)*t
def srgb(h):
    c=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)

# ---------------------------------------------------------------- SDF volume
def seg_dist(P,a,b):
    ab=b-a; t=np.clip(((P-a)@ab)/max(ab@ab,1e-12),0,1); d=P-a-t[...,None]*ab
    return np.sqrt((d*d).sum(-1)),t
class Vol:
    def __init__(s,lo,hi,vx):
        s.lo=np.array(lo,float); s.vx=vx; s.n=np.ceil((np.array(hi)-s.lo)/vx).astype(int)+1
        s.d=np.full(s.n,.08,np.float32); s.m=np.zeros(s.n,np.uint8); log("vol",s.n,"%.0fM"%(s.n.prod()/1e6))
    def box(s,lo,hi):
        a=np.maximum(np.floor((np.array(lo)-s.lo)/s.vx).astype(int),0); b=np.minimum(np.ceil((np.array(hi)-s.lo)/s.vx).astype(int)+1,s.n)
        if (b<=a).any(): return None,None
        sl=tuple(slice(x,y) for x,y in zip(a,b))
        g=[(np.arange(x,y)*s.vx+l).astype(np.float32) for x,y,l in zip(a,b,s.lo)]
        return sl,g
    def apply(s,sl,dn,k,op,mat):
        a=s.d[sl]
        if op=='sub':
            dn=-dn
            if k>0:
                h=np.maximum(k-np.abs(a-dn),0)/k; r=np.maximum(a,dn)+h*h*k*.25
            else: r=np.maximum(a,dn)
            if mat is not None: s.m[sl]=np.where(dn>a-k*.3,mat,s.m[sl])
        else:
            if k>0:
                h=np.maximum(k-np.abs(a-dn),0)/k; r=np.minimum(a,dn)-h*h*k*.25
            else: r=np.minimum(a,dn)
            if mat is not None: s.m[sl]=np.where(dn<a,mat,s.m[sl])
        s.d[sl]=r
    def cap(s,a,b,ra,rb=None,k=.01,op='add',mat=None,flat=None):
        """tapered capsule. flat=(axis vec, factor) squashes radius along an axis"""
        a=np.array(a,float);b=np.array(b,float); rb=ra if rb is None else rb; R=max(ra,rb)*(1.0 if flat is None else max(1,flat[1]))+k+4*s.vx
        sl,g=s.box(np.minimum(a,b)-R,np.maximum(a,b)+R)
        if sl is None: return
        X=g[0][:,None,None];Y=g[1][None,:,None];Z=g[2][None,None,:]; ab=(b-a).astype(np.float32); L=max(float(ab@ab),1e-12)
        t=np.clip(((X-a[0])*ab[0]+(Y-a[1])*ab[1]+(Z-a[2])*ab[2])/L,0,1)
        dx=X-a[0]-t*ab[0];dy=Y-a[1]-t*ab[1];dz=Z-a[2]-t*ab[2]
        if flat is not None:
            f=np.array(flat[0],float);f/=np.linalg.norm(f); q=(dx*f[0]+dy*f[1]+dz*f[2])*(1/flat[1]-1)
            dx=dx+q*f[0];dy=dy+q*f[1];dz=dz+q*f[2]
        dn=np.sqrt(dx*dx+dy*dy+dz*dz)-(ra+(rb-ra)*t)
        if flat is not None and flat[1]<1: dn=dn*max(flat[1],.5)
        s.apply(sl,dn.astype(np.float32),k,op,mat)
    def curve(s,pts,r,k=.01,op='add',mat=None,flat=None):
        pts=np.asarray(pts,float); r=np.broadcast_to(np.asarray(r,float),(len(pts),))
        for i in range(len(pts)-1): s.cap(pts[i],pts[i+1],r[i],r[i+1],k,op,mat,flat)
    def ell(s,c,rad,k=.01,op='add',mat=None,rot=None):
        c=np.array(c,float);rad=np.array(rad,float); R=rad.max()+k+4*s.vx; ext=np.full(3,R)
        sl,g=s.box(c-ext,c+ext)
        if sl is None: return
        X=g[0][:,None,None]-c[0];Y=g[1][None,:,None]-c[1];Z=g[2][None,None,:]-c[2]
        if rot is not None:
            M=eul(rot).T; X,Y,Z=[M[i,0]*X+M[i,1]*Y+M[i,2]*Z for i in range(3)]
        k0=np.sqrt((X/rad[0])**2+(Y/rad[1])**2+(Z/rad[2])**2); k1=np.sqrt((X/rad[0]**2)**2+(Y/rad[1]**2)**2+(Z/rad[2]**2)**2)
        dn=np.where(k0<1e-3,-rad.min(),k0*(k0-1)/np.maximum(k1,1e-6))
        s.apply(sl,np.broadcast_to(dn,s.d[sl].shape).astype(np.float32),k,op,mat)
    def func(s,lo,hi,fn,k=.005,op='add',mat=None):
        sl,g=s.box(lo,hi)
        if sl is None: return
        X,Y,Z=np.meshgrid(*g,indexing='ij'); s.apply(sl,fn(X,Y,Z).astype(np.float32),k,op,mat)
    def sample(s,P,nearest=False,arr=None):
        q=(np.asarray(P)-s.lo)/s.vx
        if nearest:
            i=np.clip(np.rint(q).astype(int),0,s.n-1); return (s.m if arr is None else arr)[i[:,0],i[:,1],i[:,2]]
        i=np.clip(np.floor(q).astype(int),0,s.n-2); f=(q-i); A=s.d if arr is None else arr; o=0
        for x in (0,1):
            for y in (0,1):
                for z in (0,1): o=o+A[i[:,0]+x,i[:,1]+y,i[:,2]+z]*(f[:,0] if x else 1-f[:,0])*(f[:,1] if y else 1-f[:,1])*(f[:,2] if z else 1-f[:,2])
        return o
    def mesh(s,name,keep=1,minfrac=.002,iso=0.0):
        g=openvdb.FloatGrid(.08); g.copyFromArray(np.clip(s.d,-.08,.08)); g.transform=openvdb.createLinearTransform(s.vx)
        r=g.convertToPolygons(isovalue=iso,adaptivity=0) if False else g.convertToQuads(iso)
        pts,quads=r; pts=np.array(pts,float)+s.lo
        ob=mkmesh(name,pts,np.array(quads)[:,::-1]); 
        # drop tiny islands
        n=len(pts); q=np.array(quads); lab=islands(n,np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]]]))
        cnt=np.bincount(lab); bad=cnt[lab]<n*minfrac
        if bad.any(): delverts(ob,bad)
        fixnormals(ob); log("meshed",name,len(ob.data.vertices)); return ob
def eul(r):
    return np.array(Matrix.Rotation(r[2],3,'Z')@Matrix.Rotation(r[1],3,'Y')@Matrix.Rotation(r[0],3,'X'))
def islands(n,e):
    lab=np.arange(n)
    while True:
        m=np.minimum(lab[e[:,0]],lab[e[:,1]]); new=lab.copy(); np.minimum.at(new,e[:,0],m); np.minimum.at(new,e[:,1],m); new=new[new]; new=new[new]
        if (new==lab).all(): break
        lab=new
    return np.unique(lab,return_inverse=True)[1]
def mkmesh(name,v,f,link=True):
    me=bpy.data.meshes.new(name); v=np.asarray(v,np.float32)
    if isinstance(f,np.ndarray):
        k=f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set("co",v.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index",f.astype(np.int32).ravel())
        me.polygons.add(len(f)); me.polygons.foreach_set("loop_start",np.arange(0,f.size,k,dtype=np.int32)); me.update(calc_edges=True); me.validate()
    else: me.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(int(i) for i in x) for x in f]); me.update()
    ob=bpy.data.objects.new(name,me)
    if link: bpy.context.collection.objects.link(ob)
    return ob
def co(ob):
    a=np.empty(len(ob.data.vertices)*3,np.float32); ob.data.vertices.foreach_get("co",a); return a.reshape(-1,3)
def setco(ob,a): ob.data.vertices.foreach_set("co",np.asarray(a,np.float32).ravel()); ob.data.update()
def nrm(ob):
    a=np.empty(len(ob.data.vertices)*3,np.float32); ob.data.vertex_normals.foreach_get("vector",a); return a.reshape(-1,3)
def edges(ob):
    a=np.empty(len(ob.data.edges)*2,np.int32); ob.data.edges.foreach_get("vertices",a); return a.reshape(-1,2)
def fixnormals(ob):
    bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); 
    if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
def delverts(ob,mask):
    bm=bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(mask)[0]],context='VERTS'); bm.to_mesh(ob.data); bm.free(); ob.data.update()
def lap(ob,x,it,lam=.5,e=None):
    e=edges(ob) if e is None else e; n=len(x); deg=np.bincount(e.ravel(),minlength=n).astype(np.float32); x=np.array(x,np.float32); flat=x.ndim==1
    if flat: x=x[:,None]
    for _ in range(it):
        a=np.stack([np.bincount(e[:,0],x[e[:,1],c],n)+np.bincount(e[:,1],x[e[:,0],c],n) for c in range(x.shape[1])],1); x=x+lam*(a/np.maximum(deg,1)[:,None]-x)
    return x[:,0] if flat else x.astype(np.float32)
def smooth(ob,it,lam=.5):
    e=edges(ob); x=co(ob)
    for _ in range(it): x=lap(ob,x,1,lam,e); x=lap(ob,x,1,-lam*1.04,e)
    setco(ob,x)
def only(ob,*sel):
    if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    for o in (ob,)+sel: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active=ob
def modapply(ob,typ,**kw):
    only(ob); m=ob.modifiers.new("m",typ)
    for a,b in kw.items(): setattr(m,a,b)
    bpy.ops.object.modifier_apply(modifier=m.name)
def dup(ob,name):
    o=ob.copy(); o.data=ob.data.copy(); o.name=name; o.data.name=name; bpy.context.collection.objects.link(o); return o
def tris(ob): return sum(len(p.vertices)-2 for p in ob.data.polygons)
def decimate(ob,target,pre=None):
    """pre: optional per-vertex weight 0..1 (1 = keep detail)"""
    r=target/tris(ob)
    if pre is not None:
        vg=ob.vertex_groups.new(name="dec"); q=np.round(np.clip(pre,0,1)*8).astype(int)
        for i in range(11):
            ix=np.nonzero(q==i)[0]
            if len(ix): vg.add(ix.tolist(),i/10,'REPLACE')
        modapply(ob,'DECIMATE',ratio=r,vertex_group="dec",invert_vertex_group=True,vertex_group_factor=1.0,use_collapse_triangulate=True); ob.vertex_groups.clear()
    else: modapply(ob,'DECIMATE',ratio=r,use_collapse_triangulate=True)
    if tris(ob)>target*1.04: log('second pass from',tris(ob)); modapply(ob,'DECIMATE',ratio=target/tris(ob),use_collapse_triangulate=True)
    clean(ob); log("decimated",ob.name,tris(ob))
def clean(ob):
    bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-5); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS'); bm.to_mesh(ob.data); bm.free(); ob.data.update()
def join(obs,name):
    only(obs[0],*obs[1:]); bpy.ops.object.join(); o=bpy.context.object; o.name=name; o.data.name=name; return o
def tagjoin(obs,name):
    '''join and return (object, order) with order[i] = index of vertex i in the concatenated input'''
    o0=0
    for o in obs:
        n=len(o.data.vertices); a=o.data.attributes.new("wid",'INT','POINT'); a.data.foreach_set("value",np.arange(o0,o0+n,dtype=np.int32)); o0+=n
    o=join(obs,name); r=np.empty(len(o.data.vertices),np.int32); o.data.attributes["wid"].data.foreach_get("value",r); o.data.attributes.remove(o.data.attributes["wid"]); return o,r
def setcol(ob,name,c):
    c=np.asarray(c,np.float32); n=len(ob.data.vertices); c=np.broadcast_to(c,(n,c.shape[-1]))
    if c.shape[1]==3: c=np.concatenate([c,np.ones((n,1),np.float32)],1)
    a=ob.data.color_attributes.get(name) or ob.data.color_attributes.new(name,'FLOAT_COLOR','POINT'); a.data.foreach_set("color",np.ascontiguousarray(c,np.float32).ravel())
def getcol(ob,name):
    a=np.empty(len(ob.data.vertices)*4,np.float32); ob.data.color_attributes[name].data.foreach_get("color",a); return a.reshape(-1,4)
def shade(ob,s=True): ob.data.polygons.foreach_set("use_smooth",np.full(len(ob.data.polygons),s)); ob.data.update()

# ---------------------------------------------------------------- tubes
def frames(P):
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12
    u=np.cross(T[0],[0,0,1.]); 
    if np.linalg.norm(u)<.1: u=np.cross(T[0],[1.,0,0])
    u/=np.linalg.norm(u); U=[u]
    for i in range(1,len(P)): u=U[-1]-T[i]*(U[-1]@T[i]); u/=np.linalg.norm(u)+1e-12; U.append(u)
    U=np.array(U); return T,U,np.cross(T,U)
class Geo:
    """accumulates raw geometry with per-vertex colour/data"""
    def __init__(s): s.v=[];s.f=[];s.c=[];s.n=0;s.l=[];s.fl=[];s.k=0
    def add(s,v,f,c=None,lab=0,fl=None):
        v=np.asarray(v,float); s.v.append(v); s.f+=[tuple(i+s.n for i in q) for q in f]; s.c.append(np.broadcast_to(np.zeros(4) if c is None else np.asarray(c,float),(len(v),4))); s.l.append(np.full(len(v),lab)); s.n+=len(v); s.fl+=list(fl if fl is not None else [1000+s.k*2]*len(f)); s.k+=1
    def tube(s,P,r,sides=4,c=None,lab=0,flat=1.0,cap=True,twist=0,up=None):
        P=np.asarray(P,float); m=len(P); r=np.broadcast_to(np.asarray(r,float),(m,)); T,U,W=frames(P)
        if up is not None:
            U=np.cross(T,up); U/=np.linalg.norm(U,axis=1)[:,None]+1e-9; W=np.cross(T,U)
        a=np.arange(sides)*2*np.pi/sides; a=a[None,:]+np.linspace(0,twist,m)[:,None]
        v=P[:,None]+(np.cos(a)*r[:,None])[...,None]*U[:,None]+(np.sin(a)*r[:,None]*flat)[...,None]*W[:,None]
        f=[(i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j) for i in range(m-1) for j in range(sides)]
        v=v.reshape(-1,3)
        if cap:
            f.append(tuple(range(sides))[::-1]); f.append(tuple(range((m-1)*sides,m*sides)))
        if c is not None and np.ndim(c)==2: c=np.repeat(np.asarray(c),sides,0)
        s.add(v,f,c,lab,[1000+s.k*2+(j*2>=sides) for i in range(m-1) for j in range(sides)]+([1000+s.k*2]*2 if cap else []))
    def obj(s,name):
        o=mkmesh(name,np.concatenate(s.v),s.f); setlab(o,s.fl); return o
def spline(ctrl,n):
    """catmull-rom through ctrl"""
    c=np.asarray(ctrl,float); c=np.vstack([2*c[0]-c[1],c,2*c[-1]-c[-2]]); t=np.linspace(0,len(c)-3-1e-6,n); i=t.astype(int); f=(t-i)[:,None]
    a,b,d,e=c[i],c[i+1],c[i+2],c[i+3]
    return .5*((2*b)+(-a+d)*f+(2*a-5*b+4*d-e)*f*f+(-a+3*b-3*d+e)*f**3)

# ---------------------------------------------------------------- unwrap
def setlab(ob,L):
    a=ob.data.attributes.get("lab") or ob.data.attributes.new("lab",'INT','FACE'); a.data.foreach_set("value",np.asarray(L,np.int32))
def getlab(ob):
    a=np.empty(len(ob.data.polygons),np.int32); ob.data.attributes["lab"].data.foreach_get("value",a); return a
def axislabels(ob):
    n=len(ob.data.polygons); nn=np.empty(n*3,np.float32); ob.data.polygons.foreach_get("normal",nn); nn=nn.reshape(-1,3); return np.argmax(np.concatenate([nn,-nn],1)*np.array([1,1.15,.7,1,1.15,.7]),1)
def unwrap(ob,label=None,bones=None,margin=.004,scale=None,smart=False,angle=60,minisl=9):
    """bones: list of (a,b,updir) -> two half shells per nearest bone; islands are SLIM unwrapped, overlap repaired by smart project"""
    me=ob.data
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    only(ob); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if smart or label is None: bpy.ops.uv.smart_project(angle_limit=math.radians(angle),island_margin=margin,area_weight=.3,correct_aspect=True,scale_to_bounds=False)
    else:
        bm=bmesh.from_edit_mesh(me); bm.faces.ensure_lookup_table(); L=[int(v) for v in label]
        nb=[[e2.index for e in f.edges for e2 in e.link_faces if e2 is not f] for f in bm.faces]
        for _ in range(6):   # majority filter
            N=list(L)
            for i,x in enumerate(nb):
                a=[L[j] for j in x]
                if a and a.count(L[i])*2<len(a): N[i]=max(set(a),key=a.count)
            L=N
        for _ in range(4):   # absorb tiny islands
            seen=set(); ch=0
            for i in range(len(L)):
                if i in seen: continue
                st=[i]; isl=[]; seen.add(i); nbl=[]
                while st:
                    g=st.pop(); isl.append(g)
                    for j in nb[g]:
                        if L[j]==L[i]:
                            if j not in seen: seen.add(j); st.append(j)
                        else: nbl.append(L[j])
                if len(isl)<minisl and nbl:
                    t=max(set(nbl),key=nbl.count); ch+=1
                    for g in isl: L[g]=t
            if not ch: break
        for e in bm.edges: e.seam=bool(len(e.link_faces)!=2 or L[e.link_faces[0].index]!=L[e.link_faces[1].index])
        # split non-disc islands (euler != 1) via smart re-labelling by normal
        for f in bm.faces: f.tag=False
        k=0; redo=[]
        for f in bm.faces:
            if f.tag: continue
            st=[f]; f.tag=True; isl=[]
            while st:
                g=st.pop(); isl.append(g)
                for e in g.edges:
                    if e.seam: continue
                    for h in e.link_faces:
                        if not h.tag: h.tag=True; st.append(h)
            vs={v for g in isl for v in g.verts}; es={e for g in isl for e in g.edges}; chi=len(vs)-len(es)+len(isl)
            if chi!=1: redo.append(isl)
        for isl in redo:  # cut by dominant normal axis
            d={g:int(np.argmax([g.normal[0],-g.normal[0],g.normal[1],-g.normal[1],g.normal[2],-g.normal[2]])) for g in isl}
            for _ in range(4):
                for g in isl:
                    a=[d[h] for e in g.edges for h in e.link_faces if h in d and h is not g and not e.seam]
                    if a and a.count(d[g])*2<len(a): d[g]=max(set(a),key=a.count)
            for g in isl:
                for e in g.edges:
                    if len(e.link_faces)==2 and all(h in d for h in e.link_faces) and d[e.link_faces[0]]!=d[e.link_faces[1]]: e.seam=True
        bmesh.update_edit_mesh(me); log("islands non-disc:",len(redo))
        def finish():
            bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
            bm=bmesh.from_edit_mesh(me); uv=bm.loops.layers.uv.active; bm.faces.ensure_lookup_table()
            if scale is not None:
                for f in bm.faces:
                    k=float(scale.get(L[f.index],1))
                    for l in f.loops: l[uv].uv=l[uv].uv*k
                bmesh.update_edit_mesh(me)
            bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=margin,shape_method='CONCAVE')
            bpy.ops.object.mode_set(mode='OBJECT'); c=uvstat(ob); bpy.ops.object.mode_set(mode='EDIT'); return (c>0).mean(),(c>1).mean()
        bpy.ops.uv.unwrap(method='ANGLE_BASED',fill_holes=True,correct_aspect=True,margin=margin); r=finish(); log("abf",r)
        # islands that fold over themselves are re-cut by normal direction
        for attempt in range(3):
            bad=selfoverlap(ob); 
            if not bad: break
            log("re-cut islands",len(bad)); bpy.ops.object.mode_set(mode='EDIT'); bm=bmesh.from_edit_mesh(me); bm.faces.ensure_lookup_table()
            for isl in bad:
                S_=set(isl); d={}
                nr=[bm.faces[i].normal for i in isl]; mean=sum(nr,Vector()).normalized(); ax=max(((Vector(v)-mean*mean.dot(Vector(v))) for v in((1,0,0),(0,1,0),(0,0,1))),key=lambda v:v.length).normalized(); ay=mean.cross(ax)
                c0=sum((bm.faces[i].calc_center_median() for i in isl),Vector())/len(isl)
                for i in isl:
                    f=bm.faces[i]; n=f.normal; d[i]=(0 if n.dot(mean)>(.35 if attempt==0 else .1) else (1 if n.dot(ax)>0 else 2)) if attempt<2 else ((f.calc_center_median()-c0).dot(ax)>0)*2+((f.calc_center_median()-c0).dot(ay)>0)
                for _ in range(4):
                    for i in isl:
                        q=[d[j] for j in nb[i] if j in S_]
                        if q and q.count(d[i])*2<len(q): d[i]=max(set(q),key=q.count)
                for i in isl:
                    for e in bm.faces[i].edges:
                        if len(e.link_faces)==2:
                            x,y=e.link_faces[0].index,e.link_faces[1].index
                            if x in d and y in d and d[x]!=d[y]: e.seam=True
            bmesh.update_edit_mesh(me); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED',fill_holes=True,correct_aspect=True,margin=margin); r=finish()
    bpy.ops.object.mode_set(mode='OBJECT'); log("unwrapped")
    if smart or label is None: uvstat(ob)
def selfoverlap(ob,R=2048):
    """UV islands (seam-delimited) that overlap themselves by >0.4% of their texels"""
    if ob.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    me=ob.data; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); uv=bm.loops.layers.uv.active; seen=set(); out=[]; 
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; seen.add(f.index); isl=[]
        while st:
            g=st.pop(); isl.append(g.index)
            for e in g.edges:
                if e.seam: continue
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        if len(isl)<3: continue
        T=np.array([[l[uv].uv[:] for l in bm.faces[i].loops][:3] for i in isl])*R; lo=np.floor(T.reshape(-1,2).min(0)).astype(int); hi=np.ceil(T.reshape(-1,2).max(0)).astype(int)+1; w,h=hi-lo
        if w*h>R*R*2 or w<2 or h<2: continue
        C=np.zeros((h,w),np.int16)
        for q in T-lo:
            a=np.floor(q.min(0)).astype(int);b=np.ceil(q.max(0)).astype(int)
            x,y=np.meshgrid(np.arange(a[0],b[0])+.5,np.arange(a[1],b[1])+.5); e_=lambda p,r:(r[0]-p[0])*(y-p[1])-(r[1]-p[1])*(x-p[0]); u0,u1,u2=e_(q[0],q[1]),e_(q[1],q[2]),e_(q[2],q[0]); C[a[1]:b[1],a[0]:b[0]]+=((u0>0)&(u1>0)&(u2>0))|((u0<0)&(u1<0)&(u2<0))
        if (C>1).sum()>max(4,(C>0).sum()*.004): out.append(isl)
    bm.free(); return out
def uvstat(ob,R=1024):
    me=ob.data; me.calc_loop_triangles(); n=len(me.loop_triangles); lt=np.empty(n*3,np.int32); me.loop_triangles.foreach_get("loops",lt); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get("uv",uv)
    t=uv.reshape(-1,2)[lt].reshape(-1,3,2)*R; cnt=np.zeros((R,R),np.int16)
    for q in t:
        lo=np.maximum(np.floor(q.min(0)).astype(int),0);hi=np.minimum(np.ceil(q.max(0)).astype(int),R)
        if (hi<=lo).any(): continue
        x,y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5); a,b,c=q
        e=lambda p,r:(r[0]-p[0])*(y-p[1])-(r[1]-p[1])*(x-p[0]); w0,w1,w2=e(a,b),e(b,c),e(c,a)
        m=((w0>1e-3)&(w1>1e-3)&(w2>1e-3))|((w0<-1e-3)&(w1<-1e-3)&(w2<-1e-3)); cnt[lo[1]:hi[1],lo[0]:hi[0]]+=m
    log("UV fill %.1f%% overlap %.2f%% range %.3f..%.3f"%((cnt>0).mean()*100,(cnt>1).mean()*100,uv.min(),uv.max())); return cnt
def bonelabels(ob,bones,fdir):
    """per-face label = nearest bone*2 + side; fdir[bone]=split direction vector"""
    n=len(ob.data.polygons); c=np.empty(n*3,np.float32); ob.data.polygons.foreach_get("center",c); c=c.reshape(-1,3); nn=np.empty(n*3,np.float32); ob.data.polygons.foreach_get("normal",nn); nn=nn.reshape(-1,3)
    D=[];S=[]
    for (a,b,r),f in zip(bones,fdir):
        a=np.array(a,float);b=np.array(b,float); d,t=seg_dist(c,a,b); D.append(d-r); q=c-(a+t[:,None]*(b-a)); S.append(((q/(np.linalg.norm(q,axis=1)[:,None]+1e-6)*.35+nn*.65)@np.array(f,float))>0)
    k=np.argmin(D,0); return k*2+np.array(S)[k,np.arange(n)].astype(int)

# ---------------------------------------------------------------- materials & baking
def nodemat(name): 
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); return m,m.node_tree.nodes,m.node_tree.links
def himat(name,bump=None):
    """emission from attribute 'ACT'; optional bump list [(scale,strength,dist,type)]"""
    m,N,L=nodemat(name); o=N.new("ShaderNodeOutputMaterial"); e=N.new("ShaderNodeEmission"); a=N.new("ShaderNodeVertexColor"); a.layer_name="ACT"; L.new(a.outputs[0],e.inputs[0]); L.new(e.outputs[0],o.inputs[0]); m["emit"]=1
    d,N2,L2=nodemat(name+"_N"); o=N2.new("ShaderNodeOutputMaterial"); b=N2.new("ShaderNodeBsdfDiffuse"); L2.new(b.outputs[0],o.inputs[0]); prev=None; tc=N2.new("ShaderNodeTexCoord")
    for sc,st,di,ty in bump or []:
        t=N2.new("ShaderNodeTexNoise" if ty=='n' else "ShaderNodeTexVoronoi"); t.inputs["Scale"].default_value=sc
        if ty=='n': t.inputs["Detail"].default_value=3
        L2.new(tc.outputs["Object"],t.inputs["Vector"]); u=N2.new("ShaderNodeBump"); u.inputs["Strength"].default_value=st; u.inputs["Distance"].default_value=di; L2.new(t.outputs[0],u.inputs["Height"])
        if prev: L2.new(prev.outputs[0],u.inputs["Normal"])
        prev=u
    if prev: L2.new(prev.outputs[0],b.inputs["Normal"])
    return m,d
def cycles(samples=32):
    import addon_utils; addon_utils.enable("cycles"); sc=bpy.context.scene; sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type='HIP'; p.get_devices()
        for d in p.devices: d.use=d.type=='HIP'
        sc.cycles.device='GPU'
    except Exception as e: log("cpu",e)
    sc.cycles.samples=samples; sc.cycles.use_denoising=False; return sc
def bake(low,highs,name,size,extrude=.01,maxdist=.0,bump=None,ao_dist=.25,aosamples=48,mats=None,post=None,normal_self=False):
    """highs carry attributes ALB (rgb linear) & DAT (r=metal,g=ao mult,b=emission,a=smoothness)."""
    sc=cycles(1); hm,hn=himat("hi_"+name,bump); 
    img=bpy.data.images.new("bk_"+name,size,size,alpha=False,float_buffer=True,is_data=True)
    slots=[m.name for m in low.data.materials] or [name]
    keepm=list(low.data.materials); bm_,N,L=nodemat("bk_low"); t=N.new("ShaderNodeTexImage"); t.image=img; N.active=t; t.select=True; o=N.new("ShaderNodeOutputMaterial"); b=N.new("ShaderNodeBsdfDiffuse"); L.new(b.outputs[0],o.inputs[0])
    if not low.data.materials: low.data.materials.append(None); keepm=[None]
    for i in range(len(low.data.materials)): low.data.materials[i]=bm_
    for h in highs:
        h.data.materials.clear(); h.data.materials.append(hm); h.hide_render=False
        for p in ("ACT",): 
            if not h.data.color_attributes.get(p): h.data.color_attributes.new(p,'FLOAT_COLOR','POINT')
    for o_ in bpy.data.objects:
        if o_ is not low and o_ not in highs: o_.hide_render=True
    low.hide_render=False
    def run(typ,s=1,**kw):
        sc.cycles.samples=s; only(low,*highs); bpy.context.view_layer.objects.active=low
        bpy.ops.object.bake(type=typ,use_selected_to_active=True,cage_extrusion=extrude,max_ray_distance=maxdist,margin=12,margin_type='EXTEND',use_clear=True,**kw)
        a=np.empty(size*size*4,np.float32); img.pixels.foreach_get(a); return a.reshape(size,size,4)[...,:3].copy()
    def act(fn):
        for h in highs: setcol(h,"ACT",fn(h))
    act(lambda h:getcol(h,"ALB")[:,:3]); alb=run('EMIT',4); log("albedo baked")
    act(lambda h:getcol(h,"DAT")[:,[1,2,3]]); dat=run('EMIT',4)
    act(lambda h:np.stack([getcol(h,"DAT")[:,0]]*3,1)); met=run('EMIT')[...,0]
    for h in highs: h.data.materials[0]=hn
    nor=run('NORMAL',8,normal_space='TANGENT'); log("normal baked")
    w=sc.world or bpy.data.worlds.new("w"); sc.world=w; w.light_settings.distance=ao_dist; ao=run('AO',aosamples)[...,0]; log("ao baked")
    ao=blur(ao,1)*np.clip(dat[...,0],0,1)
    if post: alb,dat,nor,ao=post(alb,dat,nor,ao)
    save(os.path.join(OUT,name+"_Albedo.png"),tosrgb(np.clip(alb,0,1)))
    save(os.path.join(OUT,name+"_Normal.png"),nor)
    save(os.path.join(OUT,name+"_Mask.png"),np.stack([met,ao,np.clip(dat[...,1],0,1)],-1),np.clip(dat[...,2],0,1))
    for i,m in enumerate(keepm): 
        if m: low.data.materials[i]=m
    if keepm==[None]: low.data.materials.clear()
    bpy.data.images.remove(img); log("textures saved",name)
def blur(a,r):
    for _ in range(r): a=(a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/5
    return a
def tosrgb(c): return np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-8)**(1/2.4)-.055)
def save(path,rgb,alpha=None):
    h,w=rgb.shape[:2]; im=bpy.data.images.new("sv",w,h,alpha=alpha is not None,is_data=True); im.alpha_mode='CHANNEL_PACKED'; a=np.ones((h,w,4),np.float32); a[...,:3]=rgb
    if alpha is not None: a[...,3]=alpha
    im.pixels.foreach_set(a.ravel()); im.filepath_raw=path; im.file_format='PNG'; im.save(); bpy.data.images.remove(im)
def gamemat(name,tex=None,emis=0,emcol=(1,1,1)):
    tex=tex or name; m,N,L=nodemat(name); o=N.new("ShaderNodeOutputMaterial"); b=N.new("ShaderNodeBsdfPrincipled"); L.new(b.outputs[0],o.inputs[0]); m.use_backface_culling=False
    def im(s,data):
        p=os.path.join(OUT,tex+"_"+s+".png"); t=N.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(p,check_existing=False); 
        t.image.alpha_mode='CHANNEL_PACKED'; t.image.colorspace_settings.name='Non-Color' if data else 'sRGB'; return t
    a=im("Albedo",0); n=im("Normal",1); k=im("Mask",1); s=N.new("ShaderNodeSeparateColor"); L.new(k.outputs[0],s.inputs[0])
    mx=N.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.75; L.new(a.outputs[0],mx.inputs[6]); L.new(s.outputs[1],mx.inputs[7]); L.new(mx.outputs[2],b.inputs["Base Color"])
    nm=N.new("ShaderNodeNormalMap"); L.new(n.outputs[0],nm.inputs[1]); L.new(nm.outputs[0],b.inputs["Normal"]); L.new(s.outputs[0],b.inputs["Metallic"])
    iv=N.new("ShaderNodeMath"); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; L.new(k.outputs[1],iv.inputs[1]); L.new(iv.outputs[0],b.inputs["Roughness"])
    if emis:
        ml=N.new("ShaderNodeMath"); ml.operation='MULTIPLY'; ml.inputs[1].default_value=emis; L.new(s.outputs[2],ml.inputs[0]); L.new(ml.outputs[0],b.inputs["Emission Strength"]); L.new(a.outputs[0],b.inputs["Emission Color"])
    return m

# ---------------------------------------------------------------- rig
def armature(bones):
    """bones: dict name->(head,tail,parent)"""
    ar=bpy.data.armatures.new("Rig"); ob=bpy.data.objects.new("Rig",ar); bpy.context.collection.objects.link(ob); only(ob); bpy.ops.object.mode_set(mode='EDIT')
    for n,(h,t,p) in bones.items():
        b=ar.edit_bones.new(n); b.head=[float(x) for x in h]; b.tail=[float(x) for x in t]
        if p: b.parent=ar.edit_bones[p]; b.use_connect=False
    for b in ar.edit_bones: b.roll=0
    bpy.ops.object.mode_set(mode='OBJECT'); return ob
def weights(P,segs,k,extra=None):
    """segs: list (bone,a,b,r[,k]); returns names,W via softmin of (dist-r)"""
    names=list(dict.fromkeys(s[0] for s in segs)); D=np.full((len(P),len(names)),1e3,np.float32); K=np.full(len(names),k,np.float32)
    for s in segs:
        i=names.index(s[0]); d,_=seg_dist(P,np.array(s[1],float),np.array(s[2],float)); D[:,i]=np.minimum(D[:,i],d-s[3])
        if len(s)>4: K[i]=s[4]
    m=D.min(1,keepdims=True); W=np.exp(-(D-m)/K[None]); return names,W/W.sum(1,keepdims=True)
def finish_weights(W):
    W=np.array(W,np.float32); o=np.argsort(-W,1); 
    M=np.zeros_like(W); r=np.arange(len(W))[:,None]; M[r,o[:,:4]]=1; W=W*M; W[W<.02]=0; W/=W.sum(1,keepdims=True); return W
def setweights(ob,names,W,rig):
    ob.vertex_groups.clear(); W=finish_weights(W)
    for j,n in enumerate(names):
        vg=ob.vertex_groups.new(name=n)
        for i in np.nonzero(W[:,j]>0)[0]: vg.add([int(i)],float(W[i,j]),'REPLACE')
    ob.parent=rig; m=ob.modifiers.new("Armature",'ARMATURE'); m.object=rig
def export(name,ob,rig=None):
    ob.name=name; ob.data.name=name; only(ob,*([rig] if rig else [])); p=os.path.join(OUT,name+".fbx")
    bpy.ops.export_scene.fbx(filepath=p,use_selection=True,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',add_leaf_bones=False,bake_anim=False,use_armature_deform_only=True,mesh_smooth_type='FACE',use_tspace=True,object_types={'ARMATURE','MESH'})
    log("exported",p); return p
def verify(name):
    before=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(OUT,name+".fbx")); new=[o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type=='MESH':
            c=np.array([o.matrix_world@v.co for v in o.data.vertices]); mx=max((sum(g.weight>0 for g in v.groups) for v in o.data.vertices),default=0); un=sum(1 for v in o.data.vertices if o.vertex_groups and not v.groups)
            log("VERIFY",o.name,"tris",tris(o),"verts",len(c),"dims",np.round(c.max(0)-c.min(0),3),"min",np.round(c.min(0),3),"max",np.round(c.max(0),3),"mats",[m.name for m in o.data.materials],"maxinf",mx,"unweighted",un,"uv",[u.name for u in o.data.uv_layers])
        else: log("VERIFY",o.type,o.name,"scale",tuple(round(x,3) for x in o.scale),[b.name for b in o.data.bones] if o.type=='ARMATURE' else "")
    for o in new: bpy.data.objects.remove(o)
def pose(rig,rot):
    """rot: bone->(x,y,z) degrees in armature/world axes"""
    for b in rig.pose.bones: b.matrix_basis=Matrix()
    for n,(x,y,z) in rot.items():
        b=rig.pose.bones[n]; R=(Matrix.Rotation(math.radians(z),3,'Z')@Matrix.Rotation(math.radians(y),3,'Y')@Matrix.Rotation(math.radians(x),3,'X')); m=b.bone.matrix_local.to_3x3(); b.matrix_basis=(m.inverted()@R@m).to_4x4()
    bpy.context.view_layer.update()

# ---------------------------------------------------------------- preview
def setup_view():
    sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=24
    try: sc.eevee.use_raytracing=False; sc.eevee.use_shadows=True
    except Exception: pass
    sc.view_settings.view_transform='AgX'; sc.render.image_settings.file_format='PNG'
def light(kind,loc,target,energy,color=(1,1,1),size=1.):
    l=bpy.data.lights.new("L",kind); l.energy=energy; l.color=color; o=bpy.data.objects.new("L",l); bpy.context.collection.objects.link(o); o.location=loc
    if kind=='AREA': l.size=size
    if kind=='SPOT': l.spot_size=1.0; l.shadow_soft_size=.05
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def clearlights():
    for o in list(bpy.data.objects):
        if o.type=='LIGHT': bpy.data.objects.remove(o)
def lit(mode,c,h):
    clearlights(); sc=bpy.context.scene; w=sc.world or bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get("Background")
    if bg is None: w.node_tree.nodes.clear(); bg=w.node_tree.nodes.new("ShaderNodeBackground"); o=w.node_tree.nodes.new("ShaderNodeOutputWorld"); w.node_tree.links.new(bg.outputs[0],o.inputs[0])
    c=Vector(c)
    if mode=='neutral':
        bg.inputs[0].default_value=(.32,.33,.35,1); bg.inputs[1].default_value=1
        light('AREA',c+Vector((-h,-h*1.4,h*1.1)),c,60*h*h,size=h*.8); light('AREA',c+Vector((h*1.3,-h*.4,h*.4)),c,18*h*h,(.8,.88,1),h); light('AREA',c+Vector((h*.4,h*1.4,h)),c,40*h*h,size=h*.6)
    else:
        bg.inputs[0].default_value=(.05,.045,.02,1); bg.inputs[1].default_value=.5
        light('SPOT',c+Vector((-h*.25,-h*2.0,h*.1)),c,60*h*h,(1,.93,.8)); light('AREA',c+Vector((h*.8,h*.9,h*.9)),c,14*h*h,(.95,.8,.35),h*.4)
def shot(name,target,dist,az=0,el=5,lens=60,res=(700,1000)):
    sc=bpy.context.scene; cam=sc.camera
    if cam is None: d=bpy.data.cameras.new("C"); cam=bpy.data.objects.new("C",d); bpy.context.collection.objects.link(cam); sc.camera=cam
    cam.data.lens=lens; cam.data.clip_start=.01; a=math.radians(az);e=math.radians(el); t=Vector(target); cam.location=t+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist
    cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=res; p=os.path.join(PREV,"_tmp_%s.png"%name); sc.render.filepath=p; bpy.ops.render.render(write_still=True); return p
def sheet(out,paths,cols):
    ims=[]
    for p in paths:
        i=bpy.data.images.load(p,check_existing=False); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); ims.append(a.reshape(h,w,4)); bpy.data.images.remove(i); os.remove(p)
    H=max(i.shape[0] for i in ims); rows=[]
    ims=[np.pad(i,((0,H-i.shape[0]),(0,0),(0,0))) for i in ims]; W=max(i.shape[1] for i in ims); ims=[np.pad(i,((0,0),(0,W-i.shape[1]),(0,0))) for i in ims]
    while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
    rows=[np.concatenate(ims[r:r+cols],1) for r in range(0,len(ims),cols)]; a=np.concatenate(rows[::-1],0); save(os.path.join(PREV,out),a[...,:3]); log("sheet",out)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def savetmp(name):
    p=os.path.join(r"C:\Users\jan22\AppData\Local\Temp\claude\s\088500242616\scratchpad\monsters",name+".blend"); bpy.ops.wm.save_as_mainfile(filepath=p)
def rigid_strands(ob,W,maxv=60):
    """every small loose island follows the weights of its topmost (root) vertex, so hanging wires never stretch"""
    P=co(ob); isl=islands(len(P),edges(ob)); n=np.bincount(isl); W=W.copy()
    for i in np.nonzero(n<maxv)[0]:
        ix=np.nonzero(isl==i)[0]; W[ix]=W[ix[np.argmax(P[ix,2])]]
    return W
