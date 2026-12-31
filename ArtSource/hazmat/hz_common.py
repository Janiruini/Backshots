"""Shared helpers + body layout for the hazmat character generator."""
import bpy, numpy as np, math, os, openvdb
WORK=os.environ.get('HZ_WORK', r"C:\Users\jan22\AppData\Local\Temp\claude\s\088500242616\scratchpad\hazmat")
V=lambda *a: np.array(a,dtype=np.float64)
def nrm(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)

# ---- skeleton (character left = +X, facing -Y) ----
A=math.radians(40)
DIR=V(math.cos(A),0,-math.sin(A))
SH=V(0.185,0.012,1.435); EL=SH+DIR*0.285
DF=nrm(DIR+V(-0.05,-0.13,0)); WR=EL+DF*0.262
HIP=V(0.098,0.0,0.935); KN=V(0.118,-0.008,0.515); AN=V(0.128,0.022,0.105); TOE=V(0.142,-0.155,0.035)
# hand frame
PN=nrm(np.cross(V(0,-1,0),DF)); PN=PN if PN[0]<0 else -PN   # palm normal (medial/down)
TH=nrm(np.cross(DF,PN)); TH=TH if TH[1]<0 else -TH          # towards thumb (forward)
MIR=V(-1,1,1)
HC=V(0,.006,1.671); HR=V(.127,.152,.149)   # hood ellipsoid

def smin(a,b,k):
    h=np.clip(0.5+0.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)

class Grid:
    """Sparse-evaluated dense SDF grid."""
    def __init__(s,lo,hi,vx):
        s.lo=np.array(lo,float); s.vx=vx; s.n=np.ceil((np.array(hi)-s.lo)/vx).astype(int)+1
        s.f=np.full(s.n,0.2,np.float32)
    def sub(s,lo,hi,pad=0.07):
        i0=np.clip(np.floor((np.asarray(lo)-pad-s.lo)/s.vx).astype(int),0,s.n); i1=np.clip(np.ceil((np.asarray(hi)+pad-s.lo)/s.vx).astype(int)+1,0,s.n)
        ax=[(s.lo[k]+np.arange(i0[k],i1[k])*s.vx).astype(np.float32) for k in range(3)]
        return tuple(slice(i0[k],i1[k]) for k in range(3)), np.meshgrid(*ax,indexing='ij')
    def tube(s,pts,rad,k=0.0,flat=None,pad=0.07):
        """chain of round cones. flat=(dir,scale): squash distances along dir"""
        pts=np.asarray(pts,float); rad=np.asarray(rad,float); m=rad.max()
        sl,(X,Y,Z)=s.sub(pts.min(0)-m,pts.max(0)+m,pad)
        d=np.full(X.shape,9,np.float32)
        for a,b,ra,rb in zip(pts[:-1],pts[1:],rad[:-1],rad[1:]):
            ab=b-a; L=max(ab@ab,1e-12)
            px,py,pz=X-a[0],Y-a[1],Z-a[2]
            t=np.clip((px*ab[0]+py*ab[1]+pz*ab[2])/L,0,1)
            qx,qy,qz=px-t*ab[0],py-t*ab[1],pz-t*ab[2]
            if flat is not None:
                n,sc=flat; dn=(qx*n[0]+qy*n[1]+qz*n[2])*(sc-1)
                qx=qx+dn*n[0]; qy=qy+dn*n[1]; qz=qz+dn*n[2]
            np.minimum(d,np.sqrt(qx*qx+qy*qy+qz*qz)-(ra+(rb-ra)*t),out=d)
        s.put(sl,d,k)
    def ell(s,c,r,k=0.0,p=2.0,rot=None,pad=0.07):
        c=np.asarray(c,float); r=np.asarray(r,float); R=r.max()
        sl,(X,Y,Z)=s.sub(c-R,c+R,pad)
        P=[X-c[0],Y-c[1],Z-c[2]]
        if rot is not None: P=[P[0]*rot[i][0]+P[1]*rot[i][1]+P[2]*rot[i][2] for i in range(3)]
        q=sum(np.abs(P[i]/r[i])**p for i in range(3))**(1/p)
        s.put(sl,((q-1)*r.min()*1.0).astype(np.float32),k)
    def loft(s,prof,k=0.0,p=2.3):
        """prof rows: z, halfwidth x, halfdepth y, y centre"""
        prof=np.array(prof,float); z=prof[:,0]
        sl,(X,Y,Z)=s.sub([-prof[:,1].max(),(prof[:,3]-prof[:,2]).min(),z[0]],[prof[:,1].max(),(prof[:,3]+prof[:,2]).max(),z[-1]])
        zz=Z[0,0,:].astype(float); a,b,c=[smooth_interp(zz,z,prof[:,i]).astype(np.float32) for i in(1,2,3)]
        q=(np.abs(X/a)**p+np.abs((Y-c)/b)**p)**(1/p)
        d=(q-1)*np.minimum(a,b)
        cap=np.maximum(z[0]-Z,Z-z[-1]); d=np.maximum(d,cap)
        s.put(sl,d.astype(np.float32),k)
    def put(s,sl,d,k):
        s.f[sl]=np.minimum(s.f[sl],d) if k<=0 else smin(s.f[sl],d,k)
    def coords(s): return np.meshgrid(*[(s.lo[k]+np.arange(s.n[k])*s.vx).astype(np.float32) for k in range(3)],indexing='ij',sparse=True)
    def mesh(s,name,smooth=0,iso=0.0):
        g=openvdb.FloatGrid(0.2); g.copyFromArray(s.f)
        p,q=g.convertToQuads(iso); p=p*s.vx+s.lo
        ob=mk(name,p,q[:,::-1]); 
        import bmesh
        bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
        if smooth: 
            m=ob.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=smooth; apply(ob)
        return ob

def smooth_interp(x,xp,fp):
    """monotone-ish cubic (Catmull-Rom hermite)"""
    m=np.gradient(fp,xp); i=np.clip(np.searchsorted(xp,x)-1,0,len(xp)-2)
    h=xp[i+1]-xp[i]; t=np.clip((x-xp[i])/h,0,1)
    return (2*t**3-3*t**2+1)*fp[i]+(t**3-2*t**2+t)*h*m[i]+(-2*t**3+3*t**2)*fp[i+1]+(t**3-t**2)*h*m[i+1]

def mk(name,v,f):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist() if hasattr(v,'tolist') else v,[],[list(map(int,x)) for x in f]); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); return ob
def act(ob,*sel):
    bpy.ops.object.select_all(action='DESELECT')
    for o in (ob,)+sel: o.select_set(True)
    bpy.context.view_layer.objects.active=ob
def apply(ob):
    act(ob)
    for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def co(ob):
    a=np.empty(len(ob.data.vertices)*3,np.float32); ob.data.vertices.foreach_get('co',a); return a.reshape(-1,3).astype(np.float64)
def setco(ob,v): ob.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); ob.data.update()
def normals(ob):
    a=np.empty(len(ob.data.vertices)*3,np.float32); ob.data.vertices.foreach_get('normal',a); return a.reshape(-1,3).astype(np.float64)
def seg_t(p,a,b):
    """(unclamped t in metres along a->b, radial distance)"""
    d=b-a; L=np.linalg.norm(d); d=d/L; t=(p-a)@d; return t, np.linalg.norm(p-a-t[:,None]*d,axis=1)
def noise3(p,seed,oct=1,scale=1.0):
    """cheap smooth pseudo noise from sums of sines, range ~[-1,1]"""
    r=np.random.default_rng(seed); out=np.zeros(len(p)); amp=1
    for o in range(oct):
        for _ in range(7):
            k=nrm(r.normal(size=3))*scale*(2**o)*r.uniform(.6,1.5); out+=amp*np.sin(p@k+r.uniform(0,6.28))/3.2
        amp*=.5
    return out
def simple_render(path,objs=None,cam=((0,-4,1.0),(0,0,.92)),lens=60,res=(700,1000),samples=24):
    """quick cycles render used while iterating"""
    from mathutils import Vector
    sc=bpy.context.scene; sc.render.engine='CYCLES'; gpu()
    c=bpy.data.objects.get('PCam') or bpy.data.objects.new('PCam',bpy.data.cameras.new('PCam'))
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    c.location=cam[0]; c.rotation_euler=(Vector(cam[1])-Vector(cam[0])).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; sc.camera=c
    if not bpy.data.objects.get('PKey'):
        for n,loc,e,s in(('PKey',(-2.2,-2.6,3.2),110,.7),('PFill',(3,-2,1.4),30,2),('PRim',(1.2,3,2.6),90,1)):
            l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.size=s; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o)
            o.location=loc; o.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.33,.35,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    sc.view_settings.view_transform='AgX'
    sc.render.resolution_x,sc.render.resolution_y=res; sc.cycles.samples=samples; sc.cycles.use_denoising=True
    sc.render.filepath=path
    try: bpy.ops.render.render(write_still=True)
    except RuntimeError as e: print('GPU failed -> CPU',e); sc.cycles.device='CPU'; bpy.ops.render.render(write_still=True)
def gpu():
    p=bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type='HIP'; p.get_devices()
        for d in p.devices: d.use=d.type=='HIP'
        bpy.context.scene.cycles.device='GPU'
    except Exception as e: print('gpu',e)
def mat(name,col,rough=.5,metal=0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    return m
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
