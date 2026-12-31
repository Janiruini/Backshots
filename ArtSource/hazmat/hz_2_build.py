"""Stage 2: hi-res suit detailing, low-poly, gear, UVs, rig, weights.  -> s2.blend"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hz_common import *
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
SRC=os.environ.get('SRC','s1.blend')
bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK,SRC))
for o in list(bpy.data.objects):
    if o.name!='Suit': bpy.data.objects.remove(o)
suit=bpy.data.objects['Suit']; suit.vertex_groups.clear()
SUIT,BLACK,VISOR,ACC,METAL=range(5)
MN=['Suit','Black','Visor','Accent','Metal']
mats=[mat('Suit',(.68,.44,.02)),mat('Black',(.02,.02,.022),.45),mat('Visor',(.012,.014,.017),.06),mat('Accent',(.75,.16,.03),.55),mat('Metal',(.55,.56,.58),.32,1)]
LOW=[]   # dicts: ob, mat, bone (str or None=transfer), hi
def setcol(ob,c,r):
    n=len(ob.data.vertices)
    c=np.broadcast_to(np.asarray(c,float),(n,3)); r=np.broadcast_to(np.asarray(r,float),(n,))
    for nm in('Col','Rgh'):
        if nm in ob.data.attributes: ob.data.attributes.remove(ob.data.attributes[nm])
    a=ob.data.attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(n)].astype(np.float32).ravel())
    b=ob.data.attributes.new('Rgh','FLOAT','POINT'); b.data.foreach_set('value',r.astype(np.float32))
def add(ob,m,bone,col=(.02,.02,.022),rough=.5,hi=None,sharp=40,uv=1.0,tag=''):
    ob.data.materials.clear(); ob.data.materials.append(mats[m])
    if sharp: ob.data.set_sharp_from_angle(angle=math.radians(sharp))
    if col is not None: setcol(ob,col,rough)
    LOW.append(dict(ob=ob,mat=m,bone=bone,hi=hi,uv=uv,tag=tag)); return ob
def dup(ob,name):
    o=ob.copy(); o.data=ob.data.copy(); o.name=name; bpy.context.scene.collection.objects.link(o); return o
def decim(ob,tris):
    ob.data.calc_loop_triangles(); m=ob.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/len(ob.data.loop_triangles)); apply(ob)
def fixn(ob):
    bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return ob
def frame(d,up=(0,0,1)):
    d=nrm(d); u=np.asarray(up,float); 
    if abs(d@u)>.95: u=V(0,1,0)
    a=nrm(np.cross(u,d)); b=np.cross(d,a); return a,b,d
def lathe(name,c,d,prof,n=16,up=(0,0,1),close=True):
    """prof: list (radius, height along d)"""
    a,b,d=frame(d,up); v=[];f=[]
    for r,h in prof:
        for i in range(n):
            t=2*math.pi*i/n; v.append(c+d*h+(a*math.cos(t)+b*math.sin(t))*max(r,1e-5))
    m=len(prof)
    for j in range(m-1):
        for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    if close: f.append(tuple(range(n))[::-1]); f.append(tuple((m-1)*n+i for i in range(n)))
    ob=mk(name,np.array(v),f)
    bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    ob.data.polygons.foreach_set('use_smooth',np.ones(len(ob.data.polygons),bool)); return ob
def rbox(name,c,size,axes=None,bev=.006,seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1); ob=bpy.context.object; ob.name=name
    v=co(ob)*np.array(size); setco(ob,v); 
    if bev: m=ob.modifiers.new('b','BEVEL'); m.width=bev; m.segments=seg; apply(ob)
    R=np.eye(3) if axes is None else np.array(axes).T
    setco(ob,co(ob)@R.T+np.asarray(c)); ob.data.polygons.foreach_set('use_smooth',np.ones(len(ob.data.polygons),bool)); return fixn(ob)
def sweep(name,P,rad,n=10,caps=True):
    P=np.asarray(P,float); T=np.gradient(P,axis=0); v=[];f=[]; a,b,_=frame(T[0])
    for p,t,r in zip(P,T,rad):
        t=nrm(t); a=nrm(a-t*(a@t)); b=np.cross(t,a)
        v+=[p+(a*math.cos(x)+b*math.sin(x))*r for x in np.arange(n)*2*math.pi/n]
    for j in range(len(P)-1):
        for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    if caps: f.append(tuple(range(n))[::-1]); f.append(tuple((len(P)-1)*n+i for i in range(n)))
    return fixn(mk(name,np.array(v),f))
def spline(P,n):
    P=np.asarray(P,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; x=np.linspace(0,t[-1],n)
    return np.stack([smooth_interp(x,t,P[:,i]) for i in range(3)],1)
def smooth1(a,it,cyc=False):
    a=np.array(a,float)
    for _ in range(it):
        if cyc: a=.5*a+.25*(np.roll(a,1,0)+np.roll(a,-1,0))
        else: b=a.copy(); b[1:-1]=.5*a[1:-1]+.25*(a[:-2]+a[2:]); a=b
    return a
YEL=V(.690,.445,.020); DC=V(.115,.075,.032); PRESS=[]
# ------------------------------------------------ hi-res suit
suit.data.name='SuitSim'
heatsrc=dup(suit,'heatsrc')
m=suit.modifiers.new('s','SUBSURF'); m.levels=1; apply(suit)
# ---- large directional folds layered over the cloth result (whiskers, knee breaks, stacking)
def folds(ob):
    P=co(ob); Nm=normals(ob); D=np.zeros(len(P)); rg=np.random.default_rng(11)
    def stamp(c,dr,n,L,w,a,curv):
        nonlocal D
        dr=nrm(dr-n*(dr@n)); W=np.cross(n,dr); q=P-c; al=q@dr; ac=q@W+curv*al*al; face=ss(-.1,.35,Nm@n)*(np.linalg.norm(q,axis=1)<.24)
        k=np.exp(-np.abs(al/L)**3)*face*np.exp(-((q@n)/.09)**4)
        D+=a*k*(np.exp(-(ac/w)**2)-.55*np.exp(-((ac-1.75*w)/(1.1*w))**2)-.25*np.exp(-((ac+1.9*w)/(1.2*w))**2))
    def limbp(z,az):   # point on leg surface at height z, azimuth (0=front)
        return (HIP+(KN-HIP)*(HIP[2]-z)/(HIP[2]-KN[2]) if z>KN[2] else KN+(AN-KN)*(KN[2]-z)/(KN[2]-AN[2])), V(math.sin(az),-math.cos(az),0)
    for sg in(1,-1):
        S_=V(sg,1,1)
        def leg(z,az,ang,L,w,a,cv=0.):
            c,n=limbp(z,math.radians(az)); t=np.cross((0,0,1),n); dr=t*math.cos(math.radians(ang))+V(0,0,math.sin(math.radians(ang))); stamp((c+n*.095)*S_,dr*S_,n*S_,L,w,a,cv)
        j=lambda s: rg.normal()*s
        # whiskers fanning from the crotch, front and back
        for ang,z in((12,.865),(30,.835),(48,.80),(-14,.79)): leg(z+j(.008),-18+j(6),ang+j(5),.075+j(.008),.0115,.0075+j(.001),j(.8))
        for ang,z in((160,.86),(140,.825),(120,.785),(172,.755)): leg(z+j(.008),196+j(8),ang+j(5),.080,.012,.0070,j(.8))
        # thigh drag lines
        for _ in range(4): leg(.70+j(.05),rg.uniform(-70,250),rg.choice([-1,1])*rg.uniform(20,60),.070,.012,.0055,j(1))
        # knee breaks: V pattern front, stacked creases in the knee pit
        for z,a in((.575,24),(.545,-20),(.500,18),(.465,-26),(.435,22)): leg(z+j(.006),j(30),a+j(6),.062,.0105,.0070+j(.001),j(1.2))
        for z in(.565,.535,.508,.480,.450): leg(z+j(.005),180+j(18),j(12),.070,.0095,.0080,j(1))
        # calf stacking above the boot
        for z in(.385,.350,.318,.292): 
            for _ in range(3): leg(z+j(.010),rg.uniform(0,360),j(16),.060,.0095,.0072,j(1.5))
        # elbow: compression inside (front), diagonal drags outside
        for t_,a in((-.045,14),(-.020,-10),(.004,8),(.028,-14),(.055,12)):
            n=nrm(V(0,-1,0)*.9+PN*.45*rg.normal()); c=EL+(DF if t_>0 else DIR)*t_+n*.070; t=np.cross(DIR,n); stamp(c*S_,(t+DIR*math.tan(math.radians(a+j(5))))*S_,n*S_,.055,.0090,.0070,j(1))
        for _ in range(8):
            u=rg.uniform(.05,.42); th=rg.uniform(0,6.28); n=TH*math.cos(th)+PN*math.sin(th); c=(SH+DIR*u if u<.285 else EL+DF*(u-.285))+n*.072; t=np.cross(DIR,n); stamp(c*S_,(t+DIR*rg.choice([-1,1])*rg.uniform(.4,1.4))*S_,n*S_,.055,.0095,.0048,j(1.2))
        # chest / armpit drags and blousing over the belt
        for x,z,dx,dz in((.15,1.34,.5,.9),(.13,1.29,.35,1),(.16,1.24,.8,.6),(.10,1.14,1,.25),(.05,1.125,1,-.2),(.15,1.12,1,.1)):
            for yy in(-1,1): n=nrm(V(x*1.6,yy*.26,0)); stamp(V(x+j(.01),yy*.115,z+j(.01))*S_,V(dx,0,dz)*S_,n*S_,.060,.0115,.0058,j(1))
    pinz=np.exp(-((P[:,2]-1.062)/.022)**4); mask=(1-pinz)*ss(1.50,1.44,P[:,2])*ss(.262,.285,P[:,2]); aq=P*np.c_[np.sign(P[:,0]),np.ones(len(P)),np.ones(len(P))]; mask*=1-((aq[:,0]>.3)*ss(.150,.175,(aq-EL)@DF))
    setco(ob,P+Nm*(np.clip(D,-.010,.012)*mask)[:,None])
folds(suit)
m=suit.modifiers.new('sm','SMOOTH'); m.factor=.4; m.iterations=1; apply(suit)
bvh=BVHTree.FromObject(suit,bpy.context.evaluated_depsgraph_get())
def hit(o,d,dist=.6):
    r=bvh.ray_cast(Vector(o),Vector(nrm(d)),dist); return None if r[0] is None else np.array(r[0])
# ------------------------------------------------ conformal strips
def loop_radii(c,d,n,start=.4,up=(0,0,1),lim=None):   # start must stay clear of neighbouring limbs
    a,b,d=frame(d,up); D=[a*math.cos(t)+b*math.sin(t) for t in np.arange(n)*2*math.pi/n]; R=[]
    for q in D:
        h=hit(c+q*start,-q,start); R.append(np.linalg.norm(h-c) if h is not None else np.nan)
    R=np.array(R); R[np.isnan(R)]=np.nanmedian(R); R=np.minimum(R,np.median(R)*(1.22 if start<.3 else 9)); return np.array(D),R
def ring(name,c,d,w,n=24,off=.003,th=.003,start=.2,sm=2,rows=3,up=(0,0,1),jit=0,seed=0):
    """band wrapped around the suit. rows across the width, rolled edges"""
    d=nrm(d); hs=np.linspace(-.5,.5,rows)*w; V_=[];f=[]
    rad=[]; 
    for h in hs: D,R=loop_radii(c+d*h,d,n,start,up); rad.append(R)
    mx=smooth1(np.max(rad,0),sm,True); rg=np.random.default_rng(seed)
    reg_c=[c+D[i%n]*(mx[i%n]+off) for i in range(n+1)]; reg(reg_c,[D[i%n] for i in range(n+1)],[d*w]*(n+1),.0)
    prof=[(-.5*w,-.004)]+[(h,off+th) for h in hs]+[(.5*w,-.004)]
    for j,(h,o) in enumerate(prof):
        rr=mx if j in(0,len(prof)-1) else .35*rad[min(max(j-1,0),rows-1)]+.65*mx
        rr=np.maximum(smooth1(rr,1,True),mx-.0025)
        for i in range(n): V_.append(c+d*(h+jit*rg.normal())+D[i]*(rr[i]+o+jit*.4*rg.normal()))
    for j in range(len(prof)-1):
        for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    return fixn(mk(name,np.array(V_),f))
def reg(C,Nn,W,off):
    C=np.asarray(C); n=len(C); t=np.linspace(0,n-1,n*6); f_=lambda A: np.stack([np.interp(t,np.arange(n),np.asarray(A)[:,i]) for i in range(3)],1)
    w=float(np.linalg.norm(W[n//2])); un=lambda A: A/np.linalg.norm(A,axis=1,keepdims=True); PRESS.append((f_(C),un(f_(Nn)),un(f_(W)),w,off,.040 if off==0 else .018))
def strip(name,C,Nn,W,off=.004,th=.003,cols=3,conform=None):
    reg(C,Nn,W,off)
    """ribbon following centre pts C with normals Nn and width dirs W (already * width)"""
    v=[];f=[]; us=np.linspace(-.5,.5,cols); k=cols+2
    for c,n,w in zip(C,Nn,W):
        v.append(c-w*.5-n*.004)
        for u in us: v.append(c+w*u+n*(off+th))
        v.append(c+w*.5-n*.004)
    m=len(C)
    for j in range(m-1):
        for i in range(k-1): f.append((j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i))
    f.append(tuple(range(k))); f.append(tuple((m-1)*k+i for i in range(k)))
    ob=mk(name,np.array(v),f)
    # orient outward
    bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.faces.ensure_lookup_table(); fc=bm.faces[(m//2)*(k-1)+1]
    if np.array(fc.normal)@Nn[m//2]<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(ob.data); bm.free(); return ob
# storm flap (front, slightly over centre) + zip
def front(xs,zs,sm=3,y0=-.6):
    Y=np.zeros((len(zs),len(xs)))
    for i,z in enumerate(zs):
        for j,x in enumerate(xs): h=hit((x,y0,z),(0,1,0),.6); Y[i,j]=h[1]
    for j in range(len(xs)): Y[:,j]=smooth1(Y[:,j],sm)
    return Y
def vstrip(name,xc,w,z0,z1,n,off,th=.003,cols=3,sm=7):
    zs=np.linspace(z0,z1,n); xs=[xc-w/2,xc,xc+w/2]; Y=front(xs,zs,sm); y=np.minimum(Y.min(1)*.6+Y[:,1]*.4,Y[:,1])
    C=np.c_[np.full(n,xc),y,zs]; T=np.gradient(C,axis=0); Nn=np.array([nrm(np.cross(t,(1,0,0))) for t in T]); Nn*=np.where(Nn[:,1:2]>0,-1,1)
    W=np.c_[np.full(n,w),(Y[:,2]-Y[:,0]),np.zeros(n)]
    return strip(name,C,Nn,W,off,th,cols)
flap=vstrip('Flap',.004,.056,.885,1.488,30,.004,.003,4); add(flap,SUIT,None,YEL*.93,.5,sharp=50)
q=co(flap); d_=(np.clip(.5*ss(1.15,.9,q[:,2]),0,1)*.4)[:,None]; setcol(flap,(YEL*.93)*(1-d_)+DC*d_,.5)
zipb=vstrip('ZipTape',.040,.020,.90,1.485,28,.0015,.001,2); add(zipb,BLACK,None,(.03,.03,.032),.75,sharp=50)
zipm=vstrip('Zip',.040,.0062,.90,1.485,28,.0035,.0015,2); add(zipm,METAL,None,(.4,.4,.4),.4,sharp=50)
zq=co(zipm); top=zq[np.argmax(zq[:,2])]
add(rbox('ZipPull',V(.040,top[1]-.004,1.452),(.009,.007,.018),bev=.002,seg=1),METAL,None)
add(rbox('ZipTag',V(.040,top[1]-.007,1.428),(.012,.004,.034),bev=.0018,seg=1),BLACK,None,(.05,.05,.05),.6)
# snaps on the flap
for z in (.945,1.12,1.21,1.30,1.39,1.47):
    h=np.argmin(np.abs(q[:,2]-z)+9*np.abs(q[:,0]+.012)); 
    add(lathe('Snap',q[h],(0,-1,.0),[(.0058,-.002),(.0058,.0015),(.004,.0028),(0,.003)],8),METAL,None)
# belt
BZ=1.062; belt=ring('Belt',V(0,.005,BZ),(0,0,1),.046,40,.008,.003,.4,4,3,up=(0,1,0)); add(belt,BLACK,'Hips',(.026,.026,.028),.7,uv=1.0)
bq=co(belt)
def on(obco,x,front=True,z=BZ):
    s_=obco[(obco[:,1]<0) if front else (obco[:,1]>0)]; s_=s_[np.abs(s_[:,2]-z)<.025]; o=np.argsort(np.abs(s_[:,0]-x)); yy=s_[o[:6],1]; return yy.min() if front else yy.max()
yb=on(bq,0)
add(rbox('Buckle',V(.0,yb-.006,BZ),(.066,.012,.056),bev=.004,seg=2),METAL,None)
add(rbox('BuckleIn',V(.0,yb-.0125,BZ),(.040,.006,.032),bev=.002,seg=1),BLACK,None,(.02,.02,.02),.5)
def beltbox(name,ang,size,z,m,col,rough,bone,out=.0,bev=.008,seg=2):
    """box hugging the belt at azimuth ang (0=front, + = character left)"""
    d=V(math.sin(ang),-math.cos(ang),0); h=hit(V(0,.005,z)+d*.5,-d,.5); h2=hit(V(0,.005,z-size[2]*.45)+d*.5,-d,.5)
    R=max(np.linalg.norm((h-V(0,.005,z))),0) if h is not None else .17
    if h2 is not None and abs(h2[0])>.02: R=max(R,np.linalg.norm((h2-V(0,.005,z-size[2]*.45)))-.004)
    cdir=np.linalg.norm((bq[np.argmin(np.abs((bq-V(0,.005,BZ))@np.cross(d,(0,0,1)))+9*((bq-V(0,.005,BZ))@d<0))]-V(0,.005,BZ))[:2])
    R=max(R,cdir)
    a=np.cross((0,0,1),d); cc=V(0,.005,z)+d*(R+size[1]/2-.004+out)
    return add(rbox(name,cc,size,(a,d,(0,0,1)),bev,seg),m,bone,col,rough),cc,a,d
for nm,ang,sz in(('PouchL',math.radians(52),(.092,.046,.115)),('PouchR',math.radians(-66),(.078,.042,.098))):
    ob,cc,a,d=beltbox(nm,ang,sz,BZ-.036,BLACK,(.034,.033,.031),.82,'Hips')
    R3=(a,d,(0,0,1)); ztop=cc[2]+sz[2]/2
    add(rbox(nm+'Flap',V(cc[0],cc[1],ztop-.022)+d*.003,(sz[0]+.007,sz[1]+.007,.050),R3,.006,2),BLACK,'Hips',(.040,.039,.036),.8)
    add(rbox(nm+'Tab',V(cc[0],cc[1],ztop-.050)+d*(sz[1]/2+.005),(.020,.005,.036),R3,.002,1),BLACK,'Hips',(.02,.02,.02),.6)
    add(lathe(nm+'Snap',V(cc[0],cc[1],ztop-.058)+d*(sz[1]/2+.007),d,[(.006,-.002),(.006,.0015),(.003,.003),(0,.003)],8),METAL,'Hips')
# small gas detector clipped at the right front
ob,cc,a,d=beltbox('Meter',math.radians(-30),(.044,.024,.074),BZ-.006,BLACK,(.05,.05,.052),.45,'Hips',.002,.005,2)
R3=(a,d,(0,0,1)); add(rbox('MeterFace',cc+d*.012+V(0,0,.014),(.030,.004,.024),R3,.0015,1),VISOR,'Hips',(.01,.01,.01),.1)
add(rbox('MeterBtn',cc+d*.012+V(0,0,-.016),(.026,.005,.010),R3,.0015,1),ACC,'Hips')
# tape rings, arm bands
for sd,sx in(('L',V(1,1,1)),('R',MIR)):
    d=DF*sx; add(ring('TapeW'+sd,(EL+DF*.196)*sx,d,.050,22,.0035,.0015,.105,1,5,jit=.0007,seed=1+len(sd)),BLACK,'LowerArm_'+sd,(.125,.127,.13),.38,tag='arm'+sd)
    d=nrm(AN-KN)*sx; add(ring('TapeA'+sd,(KN+(AN-KN)*.655)*sx,d,.058,24,.0045,.0015,.105,1,5,jit=.0008,seed=5),BLACK,None,(.125,.127,.13),.38)
    add(ring('Band'+sd,(SH+DIR*.158)*sx,DIR*sx,.064,28,.0030,.002,.125,2,4),ACC,None,(.7,.7,.7),.6,tag='arm'+sd)
# name patch (left chest)
def patch(name,x,z,w,h,m,off,col,rough,seg=5):
    zs=np.linspace(z-h/2,z+h/2,3); C=[];Nn=[];W=[]; xs=np.linspace(x-w/2,x+w/2,seg); Y=np.array([[hit((a,-.6,b),(0,1,0))[1] for a in xs] for b in zs]); y=smooth1(np.minimum(Y.min(0),Y.mean(0)-.002),2)
    C=np.c_[xs,y,np.full(seg,z)]; T=np.gradient(C,axis=0); Nn=np.array([nrm(np.cross(t,(0,0,1))) for t in T]); Nn*=np.where(Nn[:,1:2]>0,-1,1)
    return add(strip(name,C,Nn,np.tile([0,0,h],(seg,1)),off,.002,2),m,None,col,rough,sharp=50)
patch('PatchBack',.082,1.300,.076,.046,BLACK,.002,(.03,.03,.03),.7); patch('Patch',.082,1.300,.066,.036,ACC,.0038,(.7,.7,.7),.6)
# ------------------------------------------------ harness + tank
def surf_path(P,Wd,w,n,off,name,m=BLACK,col=(.028,.028,.030),sm=6):
    P=spline(P,n); ax=V(0,.01,0); C=[]
    for q in P:
        # ray toward the inner spine curve
        inn=V(q[0]*.72,.012,min(q[2]-.0,1.36)); d=nrm(inn-q); h=[hit(q+np.array([dx,0,0])*w-d*.25,d,.6) for dx in((-.4,0,.4) if Wd[0] else (0,))]; h=[k for k in h if k is not None]
        C.append(h[len(h)//2]-d*max(0,max((-(k-h[len(h)//2])@d) for k in h))*.6 if h else q)
    C=smooth1(C,sm); T=np.gradient(C,axis=0); Wv=np.asarray(Wd,float); Nn=[];W=[]
    for c,t in zip(C,T):
        t=nrm(t); ww=nrm(Wv-t*(Wv@t)); nn=np.cross(t,ww); inn=V(c[0]*.6,.012,min(c[2],1.34)); nn=nn if nn@(c-inn)>0 else -nn; Nn.append(nn); W.append(ww*w)
    return add(strip(name,C,smooth1(Nn,2),W,off,.003,3),m,None,col,.75,sharp=50),C
for sx,sd in((1,'L'),(-1,'R')):
    surf_path([(sx*.060,.19,1.30),(sx*.072,.17,1.40),(sx*.100,.10,1.49),(sx*.118,.02,1.50),(sx*.128,-.08,1.44),(sx*.135,-.15,1.34),(sx*.138,-.16,1.22),(sx*.136,-.14,1.09)],(1,0,0),.040,30,.005,'Strap'+sd)
cs,C=surf_path([(x,-.18,1.232) for x in np.linspace(-.135,.135,9)],(0,0,1),.026,15,.011,'ChestStrap')
mid=C[len(C)//2]; add(rbox('ChestBuckle',mid+V(0,-.017,0),(.044,.012,.036),bev=.003,seg=2),BLACK,None,(.015,.015,.015),.4)
for sx in(1,-1):
    k=[o for o in LOW if o['ob'].name.startswith('Strap'+('L' if sx>0 else 'R'))][0]; kq=co(k['ob']); j=kq[np.argmin(np.abs(kq[:,2]-1.19)+5*(kq[:,1]>0)+np.abs(kq[:,0]-sx*.137))]
    add(rbox('StrapAdj',V(sx*.137,j[1]-.004,1.185),(.050,.010,.026),bev=.003,seg=1),METAL,None)
yb=max(hit((x,.6,z),(0,-1,0))[1] for x in(-.05,0,.05) for z in(1.15,1.25,1.35,1.42))+.004
add(rbox('BackPlate',V(0,yb+.008,1.27),(.215,.024,.37),bev=.010,seg=2),BLACK,'Chest',(.03,.03,.032),.6)
add(rbox('BackPad',V(0,yb-.008,1.08),(.24,.03,.07),bev=.012,seg=2),BLACK,'Chest',(.03,.03,.03),.85)
tc=V(0,yb+.020+.064,1.09)
tank=lathe('Tank',tc,(0,0,1),[(.020,-.012),(.024,0),(.045,.008),(.058,.024),(.064,.05),(.064,.32),(.058,.348),(.045,.366),(.024,.376),(.018,.385)],24); add(tank,METAL,'Chest',(.5,.5,.5),.35)
for z,m,w in((1.17,BLACK,.030),(1.36,BLACK,.030),(1.265,ACC,.052)):
    add(lathe('TankBand',V(tc[0],tc[1],z),(0,0,1),[(.0635,-w/2),(.0672,-w/2),(.0672,w/2),(.0635,w/2)],24,close=False),m,'Chest',(.03,.03,.03),.6)
for z in(1.17,1.36): add(rbox('BandClip',V(.0,tc[1]+.068,z),(.030,.010,.022),bev=.002,seg=1),METAL,'Chest')
add(lathe('Valve',V(0,tc[1],1.47),(0,0,1),[(.020,0),(.022,.004),(.022,.026),(.016,.032),(.010,.036)],12),METAL,'Chest')
add(lathe('Knob',V(.020,tc[1],1.486),(1,0,0),[(.008,0),(.008,.010),(.017,.012),(.018,.026),(.014,.030)],10),BLACK,'Chest',(.02,.02,.02),.5)
add(rbox('Reg',V(-.045,tc[1]-.004,1.484),(.050,.036,.032),bev=.005,seg=2),BLACK,'Chest',(.03,.03,.03),.45)
add(lathe('Gauge',V(-.045,tc[1]+.014,1.484),(0,1,0),[(.013,0),(.013,.008),(.011,.010)],12),METAL,'Chest')
# breathing hose  tank -> hood
hp=hit((-.5,.055,1.600),(1,0,0),.6); hn=V(-1,.25,-.1); port=hp
add(lathe('Port',port-nrm(hn)*.006,hn,[(.030,0),(.030,.007),(.024,.010),(.0215,.012),(.0215,.024)],16),BLACK,'Head',(.02,.02,.022),.45)
n=54; HP=spline([(-.066,tc[1]-.004,1.484),(-.098,tc[1]-.004,1.490),(-.150,tc[1]-.045,1.515),(-.185,.13,1.555),(-.172,.080,1.590),port+nrm(hn)*.014],n)
hose=sweep('Hose',HP,[.0165 if i%2 else .0130 for i in range(n)],9); add(hose,BLACK,'HOSE',(.022,.022,.024),.5,sharp=None)
# ---- press the cloth down under straps / belt / flap so nothing pokes through
def press(ob):
    P=co(ob); 
    for C,Nn,Wd,w,off,fd in PRESS:
        C=np.asarray(C); i=np.empty(len(P),int)
        for k in range(0,len(P),20000): i[k:k+20000]=np.argmin(((P[k:k+20000,None]-C[None])**2).sum(-1),1)
        q=P-C[i]; n=(q*Nn[i]).sum(1); x=np.abs((q*Wd[i]).sum(1)); lo=np.abs(np.linalg.norm(q,axis=1))<w*.5+fd+.02
        k=ss(w*.5+fd,w*.5+.003,x)*lo*(n>-.05)*ss(*((.036,.024) if fd>.03 else (.075,.055)),n); ex=np.maximum(n-(off-.0025),0); P-=Nn[i]*(ex*k)[:,None]
    setco(ob,P)
press(suit)
_e=np.array([e.vertices[:] for e in suit.data.edges]); _p=co(suit); _l=np.linalg.norm(_p[_e[:,0]]-_p[_e[:,1]],axis=1); print('longest suit edge after press %.4f (median %.4f)'%(_l.max(),np.median(_l)))
hi=dup(suit,'Suit_hi'); 
bm=bmesh.new(); bm.from_mesh(hi.data)
def hid2(q):
    a=q*V(1 if q[0]>=0 else -1,1,1); return (a[0]>.3 and (a-EL)@DF>.216) or q[2]<.212
bmesh.ops.delete(bm,geom=[f for f in bm.faces if hid2(np.array(f.calc_center_median()))],context='FACES'); bm.to_mesh(hi.data); bm.free()
m=hi.modifiers.new('s','SUBSURF'); m.levels=2; apply(hi)
print('hi verts',len(hi.data.vertices))
p=co(hi); N=normals(hi); s=np.where(p[:,0]>=0,1.,-1.); ap=p*np.c_[s,np.ones(len(p)),np.ones(len(p))]
rng=np.random.default_rng(3)
# finer secondary creases near joints (small ridged noise), masked
te,re_=seg_t(ap,SH,EL); tf,rf=seg_t(ap,EL,WR); tk,rk=seg_t(ap,KN,AN); th,rh=seg_t(ap,HIP,KN)
isarm=(ap[:,0]>.23)&(p[:,2]>1.0); isleg=p[:,2]<.80
def ridg(q,seed,sc): return np.exp(-(noise3(q,seed,2,sc)/.16)**2)
armq=np.c_[tf*2.2, (ap-SH)@TH*.7, (ap-SH)@PN*.7]; legq=np.c_[p[:,0]*.7,p[:,1]*.7,p[:,2]*2.2]
em=np.where(isarm,np.exp(-((tf)/.075)**2)+.45*np.exp(-((tf-.16)/.03)**2),0); km=np.where(isleg,.8*np.exp(-((p[:,2]-KN[2])/.09)**2)+.8*np.exp(-((p[:,2]-.29)/.045)**2),0)
wm=np.where(~isarm&~isleg,.7*np.exp(-((p[:,2]-1.062)/.05)**2)+.6*np.exp(-((p[:,2]-.86)/.05)**2)+.5*np.exp(-((p[:,2]-1.5)/.03)**2),0)
disp=.0022*em*ridg(armq,11,42)+.0024*km*ridg(legq,12,38)+.0022*wm*ridg(legq,13,38)
disp+=.0006*noise3(p,5,2,60)
# seam tapes: (distance to seam surface) -> raised 0.8mm strip 24mm wide, stitched/welded edge
def band(d,w=.012,e=.0012): return 1-ss(w-e,w+e,np.abs(d))
tors=~isarm&(p[:,2]>.80); hood=p[:,2]>1.535
tape=np.zeros(len(p))
tarm=(ap-SH)@DIR
tape=np.maximum(tape,band(tarm-.035)*((ap[:,0]>.12)&(p[:,2]>1.28)&(re_<.16)))             # armhole
tape=np.maximum(tape,band((ap-SH)@TH+.004)*((ap-SH)@PN>0)*(tarm>.035)*isarm)               # under-sleeve seam
tape=np.maximum(tape,band(p[:,1]-.012)*(ap[:,0]>.08)*tors*(p[:,2]<1.36)*(p[:,2]>.80))       # side seam
tape=np.maximum(tape,band(p[:,1]-(.004+.01*0))*isleg*(ap[:,0]>KN[0]))                        # outseam
tape=np.maximum(tape,band(p[:,1]-(.004))*isleg*(ap[:,0]<KN[0]))                              # inseam
tape=np.maximum(tape,band(p[:,0])*(p[:,1]>.0)*(p[:,2]>.82))                                  # centre back + crown
tape=np.maximum(tape,band(p[:,2]-(1.505-.10*(p[:,1]+.02)),.011)*(ap[:,0]<.16))               # neck seam
tape=np.maximum(tape,band(ap[:,0]-.075-.02*ss(1.6,1.8,p[:,2]))*hood*(p[:,1]>-.02)*0)
# contrast panels: shoulder yoke, elbow + knee patches, seat
def edge(d,e=.0012): return ss(-e,e,d)
yz=1.352+.05*np.abs(p[:,0])/.2
yoke=edge(p[:,2]-yz)*(p[:,2]<1.505-.10*(p[:,1]+.02))*(tarm<.035)*tors
yoke=np.where(isarm|(tarm>.035),0,yoke)
kn=edge(.095-np.maximum(np.abs(p[:,2]-KN[2]+.005),0))*edge(-(p[:,1]+.012))*isleg*edge(.072-np.abs(ap[:,0]-KN[0]))
elb=edge(.075-np.abs(tf+.005))*isarm*edge((ap-EL)@(-DF*0-V(0,-1,0)*1.0)-.012)
panel=np.clip(yoke+kn+elb,0,1)
disp+=.0010*np.maximum(tape,panel*.9)
# weld line along the tape borders
hi_p=p+N*disp[:,None]; setco(hi,hi_p)
np.savez(os.path.join(WORK,'hi_masks.npz'),tape=tape,panel=panel)
TAPE=YEL*V(.70,.66,.62); CHAR=V(.040,.042,.046)
c=YEL[None]*(1+.07*noise3(p,21,3,7))[:,None]
c=c*(1-tape[:,None])+TAPE*tape[:,None]; c=c*(1-panel[:,None])+CHAR*panel[:,None]
# dirt: legs, seat, forearms, under pouches + random grime
g1=noise3(p,31,4,9)*.5+.5; g2=noise3(p,32,4,28)*.5+.5
dirt=.75*ss(.75,.22,p[:,2])*g1+.35*np.where(isarm,ss(.05,.2,tf),0)*g2+.35*ss(.62,.95,g1)+.3*kn*g2
dirt=np.clip(dirt,0,1)[:,None]*.62; DC=V(.115,.075,.032)
c=c*(1-dirt)+DC*dirt
r=.50+.10*noise3(p,41,3,14)-.05*tape+.12*panel+.22*dirt[:,0]
setcol(hi,c,np.clip(r,.2,.95)); hi.data.materials.clear(); hi.data.materials.append(mats[0])
# ------------------------------------------------ low suit
low=dup(suit,'Suit_low')
bm=bmesh.new(); bm.from_mesh(low.data)
def hidden(q):
    a=q*V(1 if q[0]>=0 else -1,1,1)
    if a[0]>.3 and (a-EL)@DF>.212: return True
    if q[2]<.218: return True
    return False
bmesh.ops.delete(bm,geom=[f for f in bm.faces if hidden(np.array(f.calc_center_median()))],context='FACES')
bm.to_mesh(low.data); bm.free()
decim(low,int(os.environ.get('SUITTRIS','10700')))
add(low,SUIT,'HEAT',None,sharp=None,hi=hi)
# ------------------------------------------------ visor
def hoodS(u,z,o=0):
    """point on the (slightly straightened) hood front at azimuth u, height z"""
    dz=abs(z-1.672)/.152; k=(1-min(.97,dz*.93)**2.25)**(1/2.25); a=HR[0]*k+o; b=HR[1]*k+o; e=2/2.25
    return V(a*np.sign(math.sin(u))*abs(math.sin(u))**e, HC[1]-b*abs(math.cos(u))**e*np.sign(math.cos(u)), z)
def hoodN(u,z):
    e=1e-3; t1=hoodS(u+e,z)-hoodS(u-e,z); t2=hoodS(u,z+e)-hoodS(u,z-e); n=nrm(np.cross(t1,t2)); return n if n@(hoodS(u,z)-V(0,.02,1.668))>0 else -n
ZC=1.683
def outline(f,g=1.0,dx=0):
    e=2/3.0; cu=np.sign(math.cos(f))*abs(math.cos(f))**e; sv=np.sign(math.sin(f))*abs(math.sin(f))**e
    U=math.radians(69); H=.071 if sv>0 else .069
    # brow slightly arched, lower corners sweeping down
    return cu*U*g, ZC+sv*H*g-.012*abs(cu)**2*g*(1 if sv<0 else .55)
NS=44; v=[];f=[]
prof=[(1.115,-.004),(1.13,.008),(1.09,.0165),(1.02,.0185),(.965,.0155),(.945,.009),(.94,.002)]
for g_,o in prof:
    for i in range(NS):
        u,z=outline(2*math.pi*i/NS,1); u0,z0=u,z
        ex=(g_-1)*.105   # metric width of the frame
        # offset outline in metric space
        u2,z2=outline(2*math.pi*(i+.01)/NS,1); u1,z1=outline(2*math.pi*(i-.01)/NS,1)
        t=nrm([ (u2-u1)*.14, z2-z1]); nn=np.array([t[1],-t[0]]); 
        uu=u+nn[0]*ex/.14; zz=z+nn[1]*ex; v.append(hoodS(uu,zz)+hoodN(uu,zz)*o)
P_=len(prof)
for j in range(P_-1):
    for i in range(NS): k=(i+1)%NS; f.append((j*NS+i,j*NS+k,(j+1)*NS+k,(j+1)*NS+i))
fr=fixn(mk('VisorFrame',np.array(v),f)); add(fr,BLACK,'Head',(.018,.018,.020),.42,sharp=60)
v=[];f=[]; rings=[.95,.80,.60,.38,.16]
for g_ in rings:
    for i in range(NS):
        u,z=outline(2*math.pi*i/NS,1); u=u*g_; z=ZC+(z-ZC)*g_ 
        v.append(hoodS(u,z)+hoodN(u,z)*(.0085+.004*(1-g_)))
v.append(hoodS(0,ZC)+hoodN(0,ZC)*.0125)
for j in range(len(rings)-1):
    for i in range(NS): k=(i+1)%NS; f.append((j*NS+i,j*NS+k,(j+1)*NS+k,(j+1)*NS+i))
for i in range(NS): f.append(((len(rings)-1)*NS+i,(len(rings)-1)*NS+(i+1)%NS,len(v)-1))
gl=mk('Glass',np.array(v),f); fixn(gl)
if normals(gl)[-1][1]>0: gl.data.flip_normals()
add(gl,VISOR,'Head',(.01,.01,.012),.06,sharp=None)
for a_ in (28,62,90,118,152,208,332):   # studs on the frame
    u,z=outline(math.radians(a_)); d=hoodN(u,z); add(lathe('Stud',hoodS(u,z)+d*.0165,d,[(.0048,-.002),(.0048,.0028),(.003,.0042),(0,.0042)],7),METAL,'Head')
# ------------------------------------------------ respirator
g=Grid([-.10,-.25,1.50],[.10,-.05,1.66],.0022)
MC=V(0,-.150,1.578)
g.ell(MC,(.054,.040,.046),0,2.3); g.tube([(0,-.165,1.578),(0,-.196,1.570)],[.034,.027],.014)
g.tube([(0,-.150,1.618),(0,-.166,1.600)],[.020,.026],.02)
for sx in(1,-1): g.tube([(sx*.028,-.168,1.572),(sx*.064,-.180,1.560)],[.027,.022],.012)
rh=g.mesh('Resp_hi',2); rl=dup(rh,'Resp'); decim(rl,1100); setcol(rh,(.02,.02,.022),.5); add(rl,BLACK,'Head',None,sharp=None,hi=rh,uv=1.2)
add(lathe('Exhale',V(0,-.196,1.569),(0,-1,-.18),[(.026,0),(.027,.012),(.024,.017),(.019,.017),(.018,.012),(.008,.012),(.007,.017),(0,.0175)],18),BLACK,'Head',(.03,.03,.033),.45)
for sx,sd in((1,'L'),(-1,'R')):
    d=nrm(V(sx*.80,-.62,-.22)); c0=V(sx*.060,-.178,1.561)
    add(lathe('Can'+sd,c0,d,[(.021,0),(.021,.014),(.036,.017),(.0425,.021),(.0425,.027),(.0405,.029),(.0405,.032),(.0425,.034),(.0425,.050),(.0395,.054),(.0355,.054),(.034,.050),(.012,.050),(.010,.054),(0,.0545)],24),BLACK,'Head',(.045,.047,.048),.5,uv=1.1)
    add(lathe('CanBand'+sd,c0+d*.038,d,[(.0425,0),(.0435,.001),(.0435,.009),(.0425,.010)],24,close=False),ACC,'Head')
    a,b,_=frame(d)
    for k in range(8):
        t=2*math.pi*(k+.5)/8; q=a*math.cos(t)+b*math.sin(t); add(rbox('Grill',c0+d*.0505+q*.0225,(.0225,.005,.004),(q,np.cross(d,q),d),0,1),BLACK,'Head',(.03,.03,.032),.5)
# ------------------------------------------------ gloves
def glove():
    g=Grid(WR-V(.13,.10,.20)+V(0,0,0),WR+V(.19,.10,.12),.0017)
    J=lambda a,t,n: WR+DF*a+TH*t+PN*n
    # gauntlet cuff + wrist
    g.tube([J(-.058,0,0),J(-.045,0,0),J(-.02,0,0),J(.0,0,0),J(.022,0,0)],[.0505,.0495,.0425,.0375,.033],.006,flat=None)
    g.tube([J(-.063,0,0),J(-.056,0,0)],[.0530,.0530],.002)
    for t,l in((.0335,.096),(.0118,.099),(-.0108,.096),(-.032,.088)): g.tube([J(.018,t*.62,.002),J(l*.6,t*.95,.001),J(l,t,0)],[.0190,.0182,.0158],.016)
    g.tube([J(.02,.018,.008),J(.045,.036,.012)],[.021,.019],.014)          # thumb root
    g.tube([J(.03,-.026,.010),J(.065,-.029,.008)],[.016,.015],.012)
    F={'i':(.0340,.098,(.046,.028,.021),(16,26,16),.0132,.09),'m':(.0118,.101,(.050,.032,.022),(20,30,18),.0135,.015),'r':(-.0108,.098,(.047,.029,.021),(25,33,20),.0131,-.06),'p':(-.0325,.090,(.037,.022,.019),(31,34,20),.0120,-.15)}
    joints=[]
    for t,l,seg,ang,r,sp in F.values():
        q=J(l,t,0); a=0; pts=[q-DF*.012]; rr=[r*1.08]; 
        pts.append(q); rr.append(r*1.08)
        for s_,an in zip(seg,ang):
            a+=math.radians(an); d=nrm(DF*math.cos(a)+PN*math.sin(a)+TH*sp); 
            pts.append(q+d*s_*.5); rr.append(r*.97); q=q+d*s_; pts.append(q); rr.append(r*1.03)
            joints.append((q,d,r))
        rr[-1]=r*.92; g.tube(pts,rr,.0025)
    pts=[J(.040,.034,.012),J(.060,.054,.022),J(.088,.069,.032),J(.112,.076,.040)]; g.tube(pts,[.0195,.0175,.0163,.0140],.010)
    # wrinkle rings around finger joints and wrist
    X,Y,Z=g.coords(); 
    t=(X-WR[0])*DF[0]+(Y-WR[1])*DF[1]+(Z-WR[2])*DF[2]
    g.f=g.f+(.0011*np.sin(t/.0068*6.28/2+3*np.sin(Y*70))*np.exp(-((t+.008)/.018)**2)).astype(np.float32)
    for q,d,r in joints:
        dd=np.sqrt((X-q[0])**2+(Y-q[1])**2+(Z-q[2])**2); tt=(X-q[0])*d[0]+(Y-q[1])*d[1]+(Z-q[2])*d[2]
        g.f=g.f+(.0007*np.cos(tt*1500)*np.exp(-(dd/.015)**4)).astype(np.float32)
    # grip ridges on palm side
    pn=(X-WR[0])*PN[0]+(Y-WR[1])*PN[1]+(Z-WR[2])*PN[2]; th_=(X-WR[0])*TH[0]+(Y-WR[1])*TH[1]+(Z-WR[2])*TH[2]
    pal=ss(.008,.016,pn)*ss(.02,.03,t)*ss(.10,.085,t)*ss(.045,.03,np.abs(th_))
    g.f=g.f+(.0005*np.cos((t+th_)*1250)*pal).astype(np.float32)
    return g.mesh('Glove_hi_L',1)
gh=glove()
def mirror(ob,name):
    o=dup(ob,name); setco(o,co(o)*MIR); o.data.flip_normals(); return o
print('glove verts',len(gh.data.vertices))
gp=co(gh); w_=.5+.5*noise3(gp,9,3,45); setcol(gh,(np.array([.016,.016,.018])[None]*(1+.5*w_[:,None]))+np.array([.05,.038,.022])[None]*(.35*ss(.6,1,w_))[:,None],np.clip(.44+.14*w_,0,1))
gll=dup(gh,'Glove_L'); decim(gll,2100)
add(gll,BLACK,'HAND_L',None,sharp=None,hi=gh,uv=1.45,tag='armL'); ghR=mirror(gh,'Glove_hi_R'); add(mirror(gll,'Glove_R'),BLACK,'HAND_R',None,sharp=None,hi=ghR,uv=1.45,tag='armR')
# ------------------------------------------------ boots
def boot():
    g=Grid([.02,-.27,.0],[.24,.14,.30],.0027)
    c=lambda z: KN+(AN-KN)*((KN[2]-z)/(KN[2]-AN[2]))
    g.tube([c(.240),c(.20),c(.14),V(.129,.022,.095)],[.0660,.0665,.062,.058],0)
    g.tube([V(.129,.026,.075),V(.129,.040,.055)],[.055,.049],.02)
    fx=V(.13,-.99,0); 
    g.tube([V(.130,.0,.085),V(.134,-.055,.068),V(.139,-.115,.052),V(.143,-.165,.046)],[.055,.050,.049,.046],.025,flat=(V(1,0,0),1.0))
    g.ell((.143,-.165,.040),(.052,.056,.044),.018,2.4)     # toe cap
    g.tube([c(.240),c(.234)],[.0675,.0675],.003)
    X,Y,Z=g.coords()
    zz=(Z-.115)+.55*(Y-.02)*.6
    g.f=g.f+(.0024*np.sin(zz*210+2.*np.sin(X*42)+.8*np.sin(Y*35))*np.exp(-((zz-.012)/.036)**2)*ss(-.12,-.04,Y)).astype(np.float32)
    # moulded rib lines: toe cap + heel counter
    g.f=g.f-(.0022*np.exp(-(((Y+.118)+.25*(Z-.05))/.0035)**2)).astype(np.float32)
    g.f=g.f-(.0018*np.exp(-((Z-.205)/.004)**2)).astype(np.float32)
    g.f=np.maximum(g.f,(.026-Z)*np.ones_like(g.f)).astype(np.float32)
    return g.mesh('Boot_hi_L',2)
bh=boot(); bp=co(bh); w_=.5+.5*noise3(bp,19,4,25); mud=np.clip(ss(.12,.03,bp[:,2])*.8*w_+.15*ss(.6,.95,w_),0,1)[:,None]*.75
setcol(bh,np.array([.018,.018,.019])*(1-mud)+np.array([.10,.072,.042])*mud,np.clip(.40+.12*w_+.35*mud[:,0],0,1))
bl=dup(bh,'Boot_L'); decim(bl,1000); print('boot verts',len(bh.data.vertices))
add(bl,BLACK,'FOOT_L',None,sharp=None,hi=bh,uv=.9); add(mirror(bl,'Boot_R'),BLACK,'FOOT_R',None,sharp=None,hi=mirror(bh,'Boot_hi_R'),uv=.9)
def sole():
    # outline control pts (y, half-left, half-right) relative to the foot axis
    n=36; ys=np.array([-.226,-.205,-.165,-.11,-.04,.03,.07,.092]); hw=np.array([.012,.036,.0545,.0555,.046,.0435,.037,.010]); cx=np.array([.140,.1415,.1425,.1395,.133,.129,.129,.129])
    s_=np.linspace(0,1,n//2+1); yy=ys[0]+(ys[-1]-ys[0])*(.5-.5*np.cos(math.pi*s_)); w=np.interp(yy,ys,hw); w=smooth1(w,1); c=np.interp(yy,ys,cx)
    out=[(c[i]+w[i],yy[i]) for i in range(len(yy))]+[(c[i]-w[i],yy[i]) for i in range(len(yy)-2,0,-1)]; out=np.array(out); m=len(out); cen=V(.136,-.06)
    v=[];f=[]
    arch=lambda y: .007*np.exp(-((y-.005)/.022)**2)   # raised arch / heel break
    for (z,g_,lug) in((.0,.93,1),(.004,1.0,1),(.020,1.02,1),(.0225,.985,0),(.027,.985,0),(.029,1.03,0),(.042,1.02,0),(.046,.93,0)):
        for i,q in enumerate(out):
            d=q-cen; gg=g_*(1-(.045 if (lug and (i//1)%2) else 0)); v.append((cen[0]+d[0]*gg,cen[1]+d[1]*(gg if g_>=1 else 1-(1-gg)*.5),z+(arch(q[1]) if z<.01 else 0)))
    for j in range(7):
        for i in range(m): k=(i+1)%m; f.append((j*m+i,j*m+k,(j+1)*m+k,(j+1)*m+i))
    # bottom: strips across
    for i in range(1,m//2): 
        a=i;b=i+1;c_=(m-i-1)%m;d_=(m-i)%m
        f.append((a,b,c_,d_) if b!=c_ else (a,b,d_))
    f.append((0,1,m-1))
    return fixn(mk('Sole_L',np.array(v),f))
so=sole(); sp=co(so); mu=(.5+.5*noise3(sp,3,2,40))[:,None]*.6; sc_=np.array([.022,.021,.021])*(1-mu)+np.array([.095,.07,.042])*mu
add(so,BLACK,'FOOT_L',sc_,.75,sharp=35,uv=.6); o=mirror(so,'Sole_R'); add(o,BLACK,'FOOT_R',sc_,.75,sharp=35,uv=.6)
for o in bpy.data.objects:
    if o.type=='MESH' and len(o.data.materials)==0: o.data.materials.append(mats[1])
# drop hood faces hidden behind the visor / inner frame
bm=bmesh.new(); bm.from_mesh(low.data); dl=[]
for f_ in bm.faces:
    ok=True
    for vv in f_.verts:
        q=np.array(vv.co)
        if q[1]>-.02 or q[2]<1.58: ok=False;break
        u=math.atan2(q[0]/HR[0],-(q[1]-HC[1])/HR[1])
        if (abs(u)/(math.radians(69)*.93))**3+(abs(q[2]-(ZC-.012*(abs(u)/1.2)**2))/.066)**3>1: ok=False;break
    if ok: dl.append(f_)
bmesh.ops.delete(bm,geom=dl,context='FACES'); bm.to_mesh(low.data); bm.free(); print('visor hole faces',len(dl))
# dark liner behind the glass
v=[];f=[]; rings=[1.0,.55]
for g_ in rings:
    for i in range(22):
        u,z=outline(2*math.pi*i/22,1); v.append(hoodS(u*g_,ZC+(z-ZC)*g_)-hoodN(u*g_,ZC+(z-ZC)*g_)*(.002+.03*(1-g_)))
v.append(hoodS(0,ZC)+V(0,.022,0))
for i in range(22): k=(i+1)%22; f.append((i,k,22+k,22+i)); f.append((22+i,22+k,44))
li=mk('Liner',np.array(v),f); fixn(li)
if normals(li)[-1][1]>0: li.data.flip_normals()
add(li,BLACK,'Head',(.008,.008,.009),.9,uv=.35,sharp=None)
# ------------------------------------------------ rig
arm=bpy.data.armatures.new('Rig'); rig=bpy.data.objects.new('Rig',arm); bpy.context.scene.collection.objects.link(rig); act(rig); bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,par=None,con=False,roll=None):
    b=arm.edit_bones.new(n); b.head=Vector(h); b.tail=Vector(t); b.use_connect=con
    if par: b.parent=arm.edit_bones[par]
    if roll is not None: b.align_roll(Vector(roll))
    return b
bone('Hips',(0,.005,.955),(0,.005,1.075),None,roll=(0,-1,0)); bone('Spine',(0,.005,1.075),(0,.008,1.225),'Hips',roll=(0,-1,0)); bone('Chest',(0,.008,1.225),(0,.012,1.475),'Spine',roll=(0,-1,0))
bone('Neck',(0,.012,1.475),(0,.010,1.565),'Chest',roll=(0,-1,0)); bone('Head',(0,.010,1.565),(0,.010,1.82),'Neck',roll=(0,-1,0))
J=lambda a,t,n: WR+DF*a+TH*t+PN*n
for sd,m_ in(('L',V(1,1,1)),('R',MIR)):
    B=lambda n,h,t,par,roll: bone(n+'_'+sd,h*m_,t*m_,par if par in('Chest','Hips') else par+'_'+sd,roll=roll*m_)
    B('Shoulder',V(.035,.012,1.425),SH,'Chest',V(0,-1,0)); B('UpperArm',SH,EL,'Shoulder',V(0,-1,0)); B('LowerArm',EL,WR,'UpperArm',V(0,-1,0)); B('Hand',WR,J(.098,0,0),'LowerArm',V(0,-1,0))
    B('Fingers',J(.098,0,0),J(.185,0,.045),'Hand',V(0,-1,0)); B('Thumb',J(.040,.034,.012),J(.112,.076,.040),'Hand',PN)
    B('UpperLeg',HIP,KN,'Hips',V(0,-1,0)); B('LowerLeg',KN,AN,'UpperLeg',V(0,-1,0)); B('Foot',AN,TOE,'LowerLeg',V(0,0,1))
bpy.ops.object.mode_set(mode='OBJECT')
BN=[b.name for b in arm.bones]; BI={n:i for i,n in enumerate(BN)}
def setw(ob,W):
    ob.vertex_groups.clear(); W=W.copy(); idx=np.argsort(-W,1); 
    for i in range(len(W)): W[i,idx[i,4:]]=0
    W[W<.01]=0; W/=W.sum(1,keepdims=True)
    for j,n in enumerate(BN):
        nz=np.nonzero(W[:,j])[0]
        if len(nz)==0: continue
        vg=ob.vertex_groups.new(name=n)
        for i in nz: vg.add([int(i)],float(W[i,j]),'REPLACE')
    ob['_w']=1; return W
# suit weights: bone heat on the closed sim mesh -> smooth -> clean head/feet
hs=dup(heatsrc,'heat'); 
for b in arm.bones: b.use_deform=not b.name.startswith(('Fingers','Thumb'))
act(rig,hs); bpy.context.view_layer.objects.active=rig; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
W=np.zeros((len(hs.data.vertices),len(BN))); gi={g.index:BI[g.name] for g in hs.vertex_groups if g.name in BI}
for v_ in hs.data.vertices:
    for g_ in v_.groups: W[v_.index,gi[g_.group]]=g_.weight
print('unweighted',(W.sum(1)<.01).sum())
ed=np.empty(len(hs.data.edges)*2,int); hs.data.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
deg=np.bincount(ed.ravel(),minlength=len(W))[:,None]
def smw(W,it):
    for _ in range(it):
        A_=np.zeros_like(W); np.add.at(A_,ed[:,0],W[ed[:,1]]); np.add.at(A_,ed[:,1],W[ed[:,0]]); W=.5*W+.5*A_/deg
    return W
W=smw(W,8 if len(W)<30000 else 24); hp_=co(hs)
h=ss(1.535,1.590,hp_[:,2]); nk=ss(1.445,1.525,hp_[:,2])*(np.abs(hp_[:,0])<.16)
T=W.copy(); T[:,BI['Head']]=0; T[:,BI['Neck']]=0; T/=np.maximum(T.sum(1,keepdims=True),1e-6)
W=T*(1-nk)[:,None]; W[:,BI['Neck']]+=nk*(1-h); W[:,BI['Head']]+=nk*h
# waist: belt line rigid on Hips, thighs only take over below it
lg=[BI[n+s_] for n in('UpperLeg','LowerLeg','Foot') for s_ in('_L','_R')]; k=ss(.90,1.015,hp_[:,2])*(np.abs(hp_[:,0])<.26); mv=W[:,lg]*k[:,None]; W[:,lg]-=mv; W[:,BI['Hips']]+=mv.sum(1)
up=[BI['Spine'],BI['Chest']]; k=ss(1.17,1.095,hp_[:,2])*(np.abs(hp_[:,0])<.26); mv=W[:,up]*k[:,None]; W[:,up]-=mv; W[:,BI['Hips']]+=mv.sum(1)
# lower ends rigid under the tapes
ah=hp_*np.c_[np.sign(hp_[:,0]),np.ones(len(hp_)),np.ones(len(hp_))]; tt=(ah-EL)@DF
for sd,sg in(('L',1),('R',-1)):
    k=(np.abs(hp_[:,0])>.3)&(hp_[:,0]*sg>0); a=(ss(.10,.16,tt)*k)[:,None]; o=np.zeros(len(BN)); o[BI['LowerArm_'+sd]]=1; W=W*(1-a)+o*a
    k=(hp_[:,0]*sg>0); a=(ss(.36,.29,hp_[:,2])*k)[:,None]; o=np.zeros(len(BN)); o[BI['LowerLeg_'+sd]]=1; W=W*(1-a)+o*a
W/=W.sum(1,keepdims=True)
hb=BVHTree.FromObject(hs,bpy.context.evaluated_depsgraph_get()); tri=[list(p_.vertices) for p_ in hs.data.polygons]
def transfer(P):
    out=np.zeros((len(P),len(BN)))
    for i,q in enumerate(P):
        l,n_,fi,d=hb.find_nearest(Vector(q)); vs=tri[fi]; dd=np.linalg.norm(hp_[vs]-np.array(l),axis=1); k=1/(dd+1e-4)**1.5; k/=k.sum(); out[i]=k@W[vs]
    return out
for L in LOW:
    ob=L['ob']; P=co(ob); b=L['bone']; w=np.zeros((len(P),len(BN)))
    if b in('HEAT',None): w=transfer(P)
    elif b=='HOSE':
        t=np.clip(np.linspace(0,1,len(P)),0,1); t=np.repeat(np.linspace(0,1,54),9)[:len(P)]; a=ss(.15,.95,t); w[:,BI['Chest']]=1-a; w[:,BI['Head']]=a
    elif b.startswith('HAND_'):
        sd=b[-1]; q=P*(V(1,1,1) if sd=='L' else MIR)-WR; a=q@DF; t=q@TH; n_=q@PN
        lo=1-ss(-.022,.018,a); th_=ss(-.004,.016,(q-(DF*.046+TH*.040+PN*.014))@nrm(DF*.55+TH*.65+PN*.3))*(a<.135)*ss(.036,.046,t+.25*n_)
        # exclude the index finger: thumb sits outside the finger row
        th_*=1-ss(.092,.100,a)*(t<.0535); fg=ss(.086,.108,a)*(1-th_)
        w[:,BI['LowerArm_'+sd]]=lo; w[:,BI['Fingers_'+sd]]=(1-lo)*fg; w[:,BI['Thumb_'+sd]]=(1-lo)*th_; w[:,BI['Hand_'+sd]]=np.clip(1-lo-(1-lo)*(fg+th_),0,1)
    elif b.startswith('FOOT_'):
        sd=b[-1]; a=ss(.165,.085,P[:,2]); a=np.where(P[:,1]<-.05,1,a); w[:,BI['Foot_'+sd]]=a; w[:,BI['LowerLeg_'+sd]]=1-a
    else: w[:,BI[b]]=1
    # hard gear without explicit bone: single averaged weight so it stays rigid
    if b is None and ob.name.split('.')[0] in('Buckle','BuckleIn','Snap','ZipPull','ZipTag','ChestBuckle','StrapAdj'): w[:]=w.mean(0)
    L['w']=setw(ob,w)
for b in arm.bones: b.use_deform=True
# ------------------------------------------------ UVs
def label_uv(ob,W):
    """suit islands: hood L/R, torso F/B, each limb split in two halves"""
    me=ob.data; P=co(ob); F=[list(p_.vertices) for p_ in me.polygons]; lab=np.zeros(len(F),int); fc=np.array([P[f_].mean(0) for f_ in F]); fw=np.array([W[f_].sum(0) for f_ in F])
    A_=lambda n: fw[:,[BI[n+'_L'],BI[n+'_R']]].sum(1)
    armw=A_('UpperArm')+A_('LowerArm')+A_('Hand'); legw=A_('UpperLeg')+A_('LowerLeg')+A_('Foot'); hd=fw[:,BI['Head']]+fw[:,BI['Neck']]; tw=fw[:,BI['Hips']]+fw[:,BI['Spine']]+fw[:,BI['Chest']]+A_('Shoulder')
    k=np.argmax(np.c_[tw,armw,legw,hd],1); sx=(fc[:,0]>0).astype(int); a=fc*np.c_[np.where(sx,1,-1),np.ones(len(fc)),np.ones(len(fc))]
    lab=np.where(k==0,0+(fc[:,1]>.012),np.where(k==1,10+2*sx+((a-SH)@TH>-.004),np.where(k==2,20+2*sx+(fc[:,1]>.004),30+sx)))
    # clean speckles: majority filter over neighbours
    e2f={}
    for i,f_ in enumerate(F):
        for a_,b_ in zip(f_,f_[1:]+f_[:1]): e2f.setdefault((min(a_,b_),max(a_,b_)),[]).append(i)
    nb=[[] for _ in F]
    for fs in e2f.values():
        if len(fs)==2: nb[fs[0]].append(fs[1]); nb[fs[1]].append(fs[0])
    for _ in range(6):
        n2=lab.copy()
        for i,l in enumerate(nb):
            c_=[lab[j] for j in l]
            for x in set(c_):
                if x!=lab[i] and c_.count(x)>=2: n2[i]=x
        lab=n2
    for e in me.edges:
        fs=e2f.get((min(e.vertices),max(e.vertices)),[]); e.use_seam=bool(len(fs)!=2 or lab[fs[0]]!=lab[fs[1]])
for L in LOW:
    ob=L['ob']; 
    if not ob.data.uv_layers: ob.data.uv_layers.new(name='UVMap')
    act(ob)
    if ob is low:
        label_uv(ob,L['w']); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.002); bpy.ops.object.mode_set(mode='OBJECT')
    else:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        if ob.name.startswith('Hose'):
            for e in ob.data.edges: pass
        bpy.ops.uv.smart_project(angle_limit=math.radians(70 if L['hi'] else 62),island_margin=.0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
for m_ in range(5):
    obs=[L['ob'] for L in LOW if L['mat']==m_]; act(*obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for L in LOW:
        if L['mat']==m_ and L['uv']!=1:
            u=L['ob'].data.uv_layers[0].data; a=np.empty(len(u)*2,np.float32); u.foreach_get('uv',a); u.foreach_set('uv',a*L['uv'])
    act(*obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0025 if m_==0 else .003,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    ar=0
    for o in obs:
        me=o.data; u=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); u=u.reshape(-1,2)
        for p_ in me.polygons: q=u[p_.loop_start:p_.loop_start+p_.loop_total]; ar+=abs(np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]))/2
    print(MN[m_],'objs',len(obs),'uv fill %.2f'%ar)
bpy.data.objects.remove(hs)
tot={}
for L in LOW:
    o=L['ob']; o.data.calc_loop_triangles(); t=len(o.data.loop_triangles); k=o.name.split('.')[0]; tot[k]=tot.get(k,0)+t
    o['hz_low']=1; o['hz_mat']=L['mat']; o['hz_hi']=L['hi'].name if L['hi'] else ''; o['hz_tag']=L['tag']
print('TRIS',sum(tot.values()),sorted(tot.items(),key=lambda x:-x[1])[:14])
suit.hide_render=True
for o in bpy.data.objects:
    if o.type=='MESH' and 'hz_low' not in o: o.hide_render=True
z=[co(L['ob'])[:,2] for L in LOW]; print('z range',min(a.min() for a in z),max(a.max() for a in z))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK,'s2.blend'))
if os.environ.get('PREV','0')=='1':
    m0=mats[0].node_tree; a=m0.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'
    hi.hide_render=False; low.hide_render=True; flap=bpy.data.objects['Flap']
    for mm in(0,1): 
        nt=mats[mm].node_tree; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'; nt.links.new(a.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
    simple_render(os.path.join(WORK,'s2_f.png'),cam=((-1.5,-4.2,1.25),(0,0,.92)),lens=70,res=(900,1200))
    simple_render(os.path.join(WORK,'s2_b.png'),cam=((1.6,4.2,1.35),(0,0,.92)),lens=70,res=(900,1200))
    simple_render(os.path.join(WORK,'s2_h.png'),cam=((-.55,-1.35,1.62),(0,0,1.56)),lens=65,res=(1000,1000))
