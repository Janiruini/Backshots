"""Gloved right hands, one per thing they hold. Every finger is closed joint by joint until it touches the real shape,
then palm, fingers and thumb are blended as one distance field and meshed. Nothing is skinned, so nothing can fold.
Hand space: a = towards the fingertips, t = towards the thumb, n = out of the palm; the origin is the wrist.
Blender (n,-a,t) becomes Unity (-n,t,a).   blender -b -P hands.py -- [name ...]"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','hazmat'))
from hz_common import *
import mathutils
OUT=os.path.join(HERE,'..','..','Backshots','Assets','Art','Characters','Hands'); PRV=os.path.join(HERE,'..','..','Captures','upd'); os.makedirs(OUT,exist_ok=True)
B=lambda p: V(p[2],-p[0],p[1])          # (a,t,n) -> Blender
rad=math.radians
# ---- shapes to hold, as distance fields in hand space
def cyl(c,ax,r,h0=-9,h1=9):
    c=V(*c); ax=nrm(ax)
    def f(p):
        q=p-c; h=q@ax; rr=np.linalg.norm(q-h*ax); d=rr-r; e=max(h0-h,h-h1)
        return max(d,e) if d<0 or e<0 else math.hypot(d,e)
    return f
def slab(c,ax,wide,half,r,h0,h1):       # two cells side by side: a capsule section pulled along ax
    c=V(*c); ax=nrm(ax); w=nrm(V(*wide)-ax*(V(*wide)@ax))
    def f(p):
        q=p-c; h=q@ax; q=q-h*ax; u=np.clip(q@w,-half,half); d=np.linalg.norm(q-u*w)-r; e=max(h0-h,h-h1)
        return max(d,e) if d<0 or e<0 else math.hypot(d,e)
    return f
diag=lambda D: V(math.sin(rad(D)),math.cos(rad(D)),0)     # axis in the palm plane, D degrees towards the fingers
FN={'i':(.0325,.096,(.046,.028,.023),.0128,.05),'m':(.0112,.100,(.050,.032,.024),.0131,.01),'r':(-.0108,.097,(.047,.029,.023),.0127,-.03),'p':(-.0315,.089,(.037,.023,.021),.0115,-.08)}
def finger(f,sdf,rest,lim=(88,104,78)):
    t,l,seg,r,sp=FN[f]; q=V(l,t,0); pts=[q-V(.016,0,0),q]; a=0; R=[]
    for k,s in enumerate(seg):
        best=None
        for g in range(0,lim[k]+1,1):
            an=a+rad(g); d=nrm(V(math.cos(an),sp,math.sin(an))); m=min(sdf(q+d*s*u) for u in(.35,.55,.75,1.0)) if sdf else 9
            if m<r*.93: best=max(g-1,0); break
        g=rest[k] if best is None else best; a+=rad(g); d=nrm(V(math.cos(a),sp,math.sin(a))); q=q+d*s; pts.append(q); R.append(round(g))
    return pts,r,R
def drape(p,dirs,seg,r,sdf):
    """thumb: follows the wanted directions but stays on the surface"""
    pts=[V(*p)]
    for d,s in zip(dirs,seg):
        a=pts[-1]; q=a+nrm(d)*s
        if sdf:
            for _ in range(40):
                g=V(*[(sdf(q+e)-sdf(q-e))/.002 for e in np.eye(3)*.001]); q=q+g*(r*.95-sdf(q))*.6; q=a+nrm(q-a)*s
        pts.append(q)
    return pts
def hand(sdf,rest,thumb,tseg=(.040,.034,.030),carve=True):
    vx=.0012; g=Grid((-.07,-.21,-.09),(.13,.06,.12),vx)
    T=lambda pts,rr,k,**w: g.tube([B(p) for p in pts],rr,k,**w)
    T([(-.050,0,0),(-.02,0,0),(.0,0,0),(.022,0,0)],[.0345,.0345,.0335,.0310],.006)
    for f,(t,l,seg,r,sp) in FN.items(): T([(.016,t*.62,.001),(l*.55,t*.95,-.001),(l-.004,t,-.001)],[.0180,.0165,.0145],.014)
    T([(.03,-.024,.009),(.066,-.028,.006)],[.0155,.014],.012); T([(.055,.026,-.002),(.085,.026,.0)],[.0145,.0135],.010)
    J=[]
    for f in FN:
        pts,r,R=finger(f,sdf,rest); print(f,R); q=[pts[0]]; rr=[r*1.02]
        for i in range(1,len(pts)):
            if i>1: q.append((pts[i-1]+pts[i])/2); rr.append(r*(.96 if i<4 else .95))
            q.append(pts[i]); rr.append(r*(1.05 if i<4 else .86))
        T(q,rr,.0022); J+=[(B(pts[i]),r) for i in(1,2,3)]
    tp=drape((.026,.026,.008),thumb,tseg,.0142,sdf); print('thumb',[p.round(3).tolist() for p in tp])
    T([(.012,.012,.006),tp[0],(tp[0]+tp[1])/2],[.0215,.0205,.0190],.014); T([tp[0],tp[1],(tp[1]+tp[2])/2,tp[2],(tp[2]+tp[3])/2,tp[3]],[.0195,.0160,.0147,.0152,.0148,.0124],.006); J.append((B(tp[2]),.015))
    # seams and creases of a rubber glove
    X,Y,Z=g.coords(); a=-Y
    g.f=g.f+(.0010*np.sin(a/.0052*3.14+2.2*np.sin(Z*75))*np.exp(-((a+.012)/.020)**2)).astype(np.float32)
    for q,r in J:
        d2=(X-q[0])**2+(Y-q[1])**2+(Z-q[2])**2; g.f=g.f+(.0006*np.cos(np.sqrt(d2)*1500)*np.exp(-(d2/(r*1.05)**2)**2)).astype(np.float32)
    return g.mesh('Hand',2)
def finish(ob,name,tris=7000):
    m=ob.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/2/len(ob.data.polygons)); apply(ob); ob.name=name; ob.data.name=name
    act(ob); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=rad(66),island_margin=.004,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    ob.data.materials.clear(); ob.data.materials.append(mat('BlackRubber',(.028,.028,.032),.42))
    act(ob); bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,name+'.fbx'),use_selection=True,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',bake_space_transform=True,bake_anim=False,mesh_smooth_type='FACE',use_tspace=True,object_types={'MESH'})
    print(name,'tris',sum(len(p.vertices)-2 for p in ob.data.polygons))
# ---- the poses. item = centre and axis in hand space, the game places the model with the same numbers
P={}
def pose(n,sdf,rest,thumb,show=None,**k): P[n]=(sdf,rest,thumb,show,k)
A=diag(21); c=(.080,.0,.0375); pose('HandTorch',cyl(c,A,.0186),(40,60,40),[(.55,.75,.35),(.75,.60,.40),(.85,.55,.2)],(c,A,.0186,-.10,.09))
A=diag(8); c=(.080,.004,.0525); pose('HandBottle',cyl(c,A,.0345,-.10,.10),(30,40,30),[(.40,.55,.75),(.45,.25,.85),(.65,.1,.75)],(c,A,.0345,-.10,.05))
A=diag(14); c=(.082,.0,.0265); pose('HandStick',cyl(c,A,.0086),(60,90,60),[(.55,.65,.45),(.75,.15,.65),(.6,-.35,.3)],(c,A,.0086,-.05,.09))
A=diag(14); c=(.078,.0,.0375); pose('HandFuse',cyl(c,A,.0190),(50,70,50),[(.50,.65,.55),(.65,.25,.75),(.75,-.1,.6)],(c,A,.0190,-.075,.075))
A=diag(6); c=(.079,.004,.0365); pose('HandBattery',slab(c,A,(1,0,.25),.0172,.0174,-.031,.031),(40,60,40),[(.35,.62,.68),(.45,.35,.80),(.80,.1,.5)],(c,A,.0174,-.031,.031))
A=diag(3); c=(.092,.0,.0265); pose('HandCarry',cyl(c,A,.0085),(70,95,60),[(.60,.60,.45),(.80,.10,.62),(.6,-.4,.3)],(c,A,.0085,-.06,.06))
pose('HandOpen',None,(16,20,14),[(.62,.70,.32),(.80,.52,.32),(.90,.32,.30)])
want=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n in(want or P):
    reset(); sdf,rest,th,show,k=P[n]; ob=hand(sdf,rest,th,**k); finish(ob,n)
    if show:
        c,ax,r,h0,h1=show; a=B(V(*c)+ax*h0); b=B(V(*c)+ax*h1); d=mathutils.Vector(b-a); bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler(),vertices=32); bpy.context.object.data.materials.append(mat('It',(.6,.35,.1),.4))
    for i,cam in enumerate((((.55,-.35,.25),(.02,-.08,.0)),((-.45,-.45,.30),(.02,-.08,.0)))):
        simple_render(os.path.join(PRV,f'h_{n}_{i}.png'),cam=cam,lens=85,res=(960,540),samples=12)
