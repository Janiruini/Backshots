"""Playable lizard. blender --background --factory-startup --python lizard.py [-- quick]   (quick = shape and colour preview only)"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,"..","monsters"))
import mlib; from mlib import *
mlib.OUT=os.path.normpath(os.path.join(H,"..","..","Backshots","Assets","Art","Characters","Lizard")); mlib.PREV=os.path.join(H,"previews"); os.makedirs(mlib.OUT,exist_ok=True); os.makedirs(mlib.PREV,exist_ok=True)
QUICK="quick" in sys.argv
reset(); rng=np.random.default_rng(7)
prof=lambda n,*p: np.interp(np.linspace(0,1,n),[q[0] for q in p],[q[1] for q in p])
SH=V(.095,-.27,.265); EL=V(.235,-.205,.245); WR=V(.262,-.315,.055); FI=V(.285,-.44,.012)
HP=V(.08,.27,.25); KN=V(.24,.15,.25); AN=V(.262,.315,.058); TO=V(.30,.18,.012)
SPI=[V(0,-.52,.375),V(0,-.40,.335),V(0,-.25,.292),V(0,-.05,.27),V(0,.13,.268),V(0,.30,.26)]
TAIL=[V(0,.30,.26),V(0,.52,.215),V(0,.75,.145),V(0,.98,.085),V(0,1.2,.05),V(0,1.44,.03)]
bones={'Hips':(V(0,.30,.26),V(0,.12,.268),None),'Spine':(V(0,.12,.268),V(0,-.08,.272),'Hips'),'Chest':(V(0,-.08,.272),V(0,-.32,.31),'Spine'),'Neck':(V(0,-.32,.31),V(0,-.52,.375),'Chest'),'Head':(V(0,-.52,.375),V(0,-.80,.365),'Neck'),
 'Jaw':(V(0,-.545,.345),V(0,-.79,.335),'Head'),'Tongue':(V(0,-.66,.347),V(0,-.78,.347),'Head')}
for i in range(5): bones['Tail%d'%(i+1)]=(TAIL[i],TAIL[i+1],'Hips' if i==0 else 'Tail%d'%i)
for s,n in((1,'_L'),(-1,'_R')):
    m=V(s,1,1); bones['UpperArm'+n]=(SH*m,EL*m,'Chest');bones['LowerArm'+n]=(EL*m,WR*m,'UpperArm'+n);bones['Hand'+n]=(WR*m,FI*m,'LowerArm'+n)
    bones['UpperLeg'+n]=(HP*m,KN*m,'Hips');bones['LowerLeg'+n]=(KN*m,AN*m,'UpperLeg'+n);bones['Foot'+n]=(AN*m,TO*m,'LowerLeg'+n)
vx=.0055 if QUICK else .0027; S=Vol((-.40,-.90,-.015),(.40,1.5,.5),vx)
# ---- body: broad and low, tail flattened from side to side
P=spline(SPI,50); S.curve(P,prof(50,(0,.058),(.2,.062),(.42,.09),(.62,.112),(.8,.108),(1,.078)),.02,mat=1,flat=((0,0,1),.82))
P=spline(TAIL,70); S.curve(P,prof(70,(0,.078),(.12,.066),(.35,.044),(.65,.024),(1,.006)),.02,mat=1,flat=((1,0,0),.82))
S.ell((0,-.44,.305),(.05,.10,.045),.04,mat=1)                       # throat pouch
S.curve(spline([V(0,-.47,.40),V(0,-.25,.362),V(0,.0,.355),V(0,.3,.325),V(0,.6,.225)],40),.012,.03,mat=1)   # spine ridge
for s in(1,-1):
    m=V(s,1,1)
    S.ell(V(.075,-.255,.285)*m,(.055,.075,.055),.04,mat=1); S.ell(V(.065,.275,.262)*m,(.06,.07,.055),.04,mat=1)
    S.curve(np.array([SH,SH*.5+EL*.5+V(0,-.004,.008),EL])*m,[.05,.042,.031],.03,mat=1); S.ell((EL+V(.004,.012,.004))*m,(.027,.03,.029),.015,mat=1)
    S.curve(np.array([EL,EL*.68+WR*.32+V(.01,0,.0),WR])*m,[.031,.035,.021],.02,mat=1)
    S.curve(np.array([HP,HP*.5+KN*.5+V(0,.006,.01),KN])*m,[.06,.053,.036],.035,mat=1); S.ell((KN+V(.004,-.008,.002))*m,(.031,.032,.033),.015,mat=1)
    S.curve(np.array([KN,KN*.66+AN*.34+V(.008,.012,.0),AN])*m,[.035,.039,.022],.022,mat=1)
    for A,B,dirs in((WR,V(.27,-.355,.022),[(-62,.075),(-30,.098),(0,.11),(28,.098),(66,.07)]),(AN,V(.272,.262,.022),[(-52,.07),(-24,.098),(2,.122),(24,.135),(58,.085)])):
        S.cap(A*m,B*m,.022,.027,.02,mat=1,flat=((0,0,1),.75))
        for a,L in dirs:
            a=np.radians(a); d=V(np.sin(a),-np.cos(a),0); b=B+d*.012; Q=spline([B+V(0,0,.004),b+d*L*.3+V(0,0,.010),b+d*L*.65+V(0,0,.003),b+d*L+V(0,0,-.008)],16)*m
            S.curve(Q,prof(16,(0,.013),(.35,.0125),(.5,.0105),(.62,.0122),(.8,.0098),(1,.0075)),.009,mat=1); e=Q[-1]; dm=d*m
            S.curve(np.array([e-dm*.002+V(0,0,.003),e+dm*.016+V(0,0,.005),e+dm*.032+V(0,0,-.006)]),[.0064,.005,.0016],.002,mat=7)
# ---- head
S.ell((0,-.60,.385),(.068,.10,.05),.02,mat=1); S.cap((0,-.62,.378),(0,-.765,.365),.055,.036,.025,mat=1,flat=((0,0,1),.72)); S.ell((0,-.775,.364),(.031,.029,.024),.012,mat=1)
S.cap((0,-.56,.34),(0,-.765,.335),.053,.031,.015,mat=1,flat=((0,0,1),.5))
for s in(1,-1):
    S.ell((s*.048,-.565,.355),(.034,.055,.04),.022,mat=1)            # jaw muscle
    S.curve(spline([V(s*.03,-.74,.385),V(s*.046,-.68,.412),V(s*.054,-.63,.416),V(s*.052,-.57,.408)],12),[.006]*3+[.0115]*6+[.008]*3,.012,mat=1)   # brow
    S.ell((s*.062,-.652,.392),(.018,.0235,.0205),.006,'sub',4); S.ell((s*.0535,-.652,.392),(.0205,.0205,.0205),0,mat=6)
    for z in(1,-1): S.curve(spline([V(s*.056,-.678,.392),V(s*.0665,-.652,.392+z*.0185),V(s*.060,-.626,.392)],12),.0036,.004,mat=1)
    S.ell((s*.024,-.792,.375),(.006,.007,.005),.003,'sub',4); S.ell((s*.066,-.553,.372),(.012,.013,.015),.006,'sub',4)
mz=lambda Y:.3485+.009*np.sin((Y+.80)*22)*ss(-.80,-.6,Y)
S.func((-.10,-.86,.31),(.10,-.57,.39),lambda X,Y,Z:np.maximum(np.abs(Z-mz(Y))-(.0040 if QUICK else .0023),Y+.592),.002,'sub',5)
base=S.mesh("base",minfrac=.01); smooth(base,2)
# ---- spines: a crest from the nape to the tail, short rows on cheeks and flanks
g=Geo(); gh=Geo(); SP=[]
def spike(p,d,L,r,flat=.45,side=V(1,0,0)):
    d=d/np.linalg.norm(d); q=[p-d*.008,p+d*L*.4,p+d*L*.8+V(0,L*.12,0),p+d*L+V(0,L*.3,0)]; rr=[r,r*.8,r*.35,.0006]; g.tube(q,rr,4,(0,0,0,0),flat=flat,cap=False,up=side); gh.tube(spline(q,10),np.interp(np.linspace(0,1,10),[0,.33,.67,1],rr),8,np.stack([np.linspace(0,1,10)]*4,1),flat=flat,up=side); SP.append((p,16))
def surf(p,d):
    for _ in range(80): 
        v=float(S.sample(p[None])[0]); p=p+d*max(v*-1,.0004)*.8 if v<0 else p
        if v>=0: break
    return p
line=spline(SPI+TAIL[1:],400); al=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]); t=.03
while t<1.25:
    p=np.array([np.interp(t,al,line[:,k]) for k in range(3)]); L=float(np.interp(t,[0,.12,.35,.8,1.25],[.026,.046,.034,.026,.009])); spike(surf(p,V(0,0,1)),V(0,.45,1),L,L*.36,.4); t+=L*.62+.004
for s in(1,-1):
    for i in range(7): f=i/6; p=surf(V(s*.03,-.60+f*.17,.352-.012*f),V(s,0,-.15)/np.linalg.norm(V(s,0,-.15))); spike(p,V(s*1.,.8,-.1),.024+.008*np.sin(f*np.pi),.007,.8,V(0,0,1))
    for i in range(11): f=i/10; p=surf(V(s*.03,-.17+f*.36,.262),V(s,0,0)); spike(p,V(s*1.,.9,.1),.012,.0055,.8,V(0,0,1))
TE=g.obj("te"); TH=gh.obj("th"); shade(TH); k=np.concatenate(gh.c)[:,0]; c=mix(srgb('6b5426'),srgb('d8c48a'),ss(.1,.8,k)); setcol(TH,"ALB",c); z=np.zeros(len(k)); setcol(TH,"DAT",np.stack([z,.6+.4*k,z,z+.42],1))
# forked tongue, hidden in the closed mouth until the bone slides it out
tg=Geo(); th=Geo()
for G,n,sd in((tg,1,4),(th,6,8)):
    for q,r in(([V(0,-.63,.3485),V(0,-.675,.3485),V(0,-.73,.3485)],[.006,.0052,.0042]),*[([V(0,-.725,.3485),V(s*.004,-.745,.3485),V(s*.0095,-.765,.3490)],[.0036,.0026,.0008]) for s in(1,-1)]):
        G.tube(spline(q,len(q)*n),np.interp(np.linspace(0,1,len(q)*n),np.linspace(0,1,len(q)),r),sd,(0,0,0,0),flat=.32,cap=False,up=V(1,0,0))
TG=tg.obj("tg"); GH=th.obj("gh"); shade(GH); q=co(GH); setcol(GH,"ALB",mix(srgb('b0455a'),srgb('3a2340'),ss(-.70,-.745,q[:,1]))); z=np.zeros(len(q)); setcol(GH,"DAT",np.stack([z,z+1,z,z+.8],1))
if not QUICK:
    low=dup(base,"low"); P=co(low); w=np.maximum(ss(-.46,-.54,P[:,1]),.6*ss(.06,.035,P[:,2])*(np.abs(P[:,0])>.18)); decimate(low,14000,w); modapply(base,'SUBSURF',levels=1)
# ---- scales and colour
P=co(base);N=nrm(base); m=S.sample(P-N*.0012,True); sm=lambda i:lap(base,(m==i).astype(np.float32),1 if QUICK else 2); hole,mou,eye,nail=sm(4),sm(5),sm(6),sm(7)
head=ss(-.50,-.56,P[:,1]); belly=ss(-.25,-.75,N[:,2])*ss(.3,.22,P[:,2]); f1,f2=worley(P,(88,70,88),1); g1,g2=worley(P,175,5); e1=ss(.0,.22,f2-f1); e2=ss(.0,.22,g2-g1); sc=mix(e1[:,None],e2[:,None],np.maximum(head,ss(.12,.05,P[:,2]))[:,None])[:,0]
soft=(1-eye)*(1-nail)*(1-mou); 
if not QUICK: P=P+N*(((sc-.6)*.0017+fbm(P,34,3,2)*.0013)*soft)[:,None]; setco(base,P); shade(base)
y=P[:,1]+.035*fbm(P,9,3,4); ang=np.abs(P[:,0]); band=ss(.10,.55,np.sin(y*30+ang*5)+.35*fbm(P,14,3,8)); cell,_=worley(P,(17,17,17),11); oc=ss(.34,.24,cell)*ss(.16,.24,cell)
c=mix(srgb('c79f3c'),srgb('a8842f'),ss(-.4,.5,fbm(P,8,4,2))); c=mix(c,srgb('4a3416'),band*.86*(1-belly)); c=mix(c,srgb('e3c767'),oc*.55*(1-belly)); c=mix(c,srgb('dccb98'),belly*.9)
hs=ss(.018,.006,np.abs(P[:,2]-(.392+.12*(P[:,1]+.652)))) *ss(-.62,-.60,P[:,1])*ss(-.44,-.5,P[:,1]); c=mix(c,srgb('2e1f10'),hs*.85)          # dark stripe behind the eye
c=mix(c,srgb('5a4320'),(1-sc)*.5); f3,_=worley(P,88,1); c=c*(.86+.24*sc+.12*fbm(P,120,2,4))[:,None]
c=mix(c,srgb('120c08'),hole); c=mix(c,srgb('4b2022'),mou)
ec=np.tile(srgb('d98a1c'),(len(P),1))
for s in(1,-1):
    X=P-V(s*.0535,-.652,.392); r=np.linalg.norm(X[:,1:],axis=1); ec=mix(ec,srgb('ffd45a'),ss(.010,.005,r)*.8*(X[:,0]*s>0)); ec=mix(ec,srgb('080605'),np.maximum(ss(.0036,.0024,np.sqrt(X[:,1]**2+(X[:,2]*.32)**2)),ss(.0150,.0170,r))*(X[:,0]*s>0))
c=mix(c,ec,eye); c=mix(c,srgb('1d1712'),nail); c=np.clip(c,.0006,1); z=np.zeros(len(P))
smo=.30+.16*sc+.06*fbm(P,20,2,3); smo=smo*(1-eye)+.95*eye; smo=smo*(1-nail)+.55*nail; smo=smo*(1-mou)+.75*mou; setcol(base,"ALB",c); setcol(base,"DAT",np.stack([z,.72+.28*sc*(1-hole*.6),z,np.clip(smo,.05,.96)],1)); log("high",tris(base))
# ---- harness and head lamp: plain geometry with its own materials, the accent takes the colour of the player
def ring(name,mat,c0,ax_u,ax_v,half,off,thick,n=28,seg=None):
    """band around the body at c0; ax_u x ax_v span its plane, half = half width along the body"""
    ax=np.cross(ax_u,ax_v); ax/=np.linalg.norm(ax); v=[];f=[]
    for i in range(n):
        a=2*np.pi*i/n; d=np.cos(a)*ax_u+np.sin(a)*ax_v
        for w in(-half,half): 
            p=surf(c0+ax*w,d); v+= [p+d*(off-.004),p+d*(off+thick)]
    v=np.array(v); v=v.reshape(n,4,3)
    for _ in range(2): v=v*.5+.25*(np.roll(v,1,0)+np.roll(v,-1,0))
    v=v.reshape(-1,3)
    for i in range(n):
        a=i*4;b=((i+1)%n)*4; f+=[(a+1,b+1,b+3,a+3),(a,b,b+1,a+1),(a+3,b+3,b+2,a+2)]
    o=mkmesh(name,v,f); fixnormals(o); o.data.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat)); shade(o,False); return o
X_,Z_=V(1,0,0),V(0,0,1); gear=[]
gear.append((ring("g1","Accent",V(0,-.13,.27),X_,Z_,.020,.004,.006),'Chest')); gear.append((ring("g2","Accent",V(0,-.365,.322),X_,V(0,.3,.95),.014,.004,.006),'Neck')); gear.append((ring("g3","BlackRubber",V(0,-.583,.375),X_,Z_,.008,.0025,.004),'Head'))
def tubeobj(name,mat,pts,r,sides=16,cap=True):
    q=Geo(); q.tube(pts,r,sides,cap=cap); o=q.obj(name); fixnormals(o); o.data.attributes.remove(o.data.attributes["lab"]); o.data.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat)); return o
top=surf(V(0,-.583,.385),Z_); lc=top+V(0,-.012,.020)
gear.append((tubeobj("g4","DarkMetal",[lc+V(0,.026,0),lc+V(0,.022,0),lc+V(0,-.018,0),lc+V(0,-.024,0),lc+V(0,-.024,0)],[.012,.017,.017,.0205,.0175]),'Head')); gear.append((tubeobj("g5","EmissiveWhite",[lc+V(0,-.020,0),lc+V(0,-.0235,0)],[.0168,.0168]),'Head')); gear.append((tubeobj("g6","BlackRubber",[top+V(0,-.008,-.004),top+V(0,-.010,.010)],[.016,.013],10),'Head'))
# pack on the back: a small orange box with a strap
bpy.ops.mesh.primitive_cube_add(size=1); bx=bpy.context.object; tp=surf(V(0,-.13,.30),Z_)
bx.dimensions=(.075,.052,.026); bx.location=tuple(tp+V(0,.0,.016)); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); modapply(bx,'BEVEL',width=.006,segments=2); bx.data.materials.append(bpy.data.materials["BlackRubber"]); gear.append((bx,'Chest'))
log("gear",sum(tris(o) for o,_ in gear))
def views(tag,rig=None,poses=()):
    setup_view(); lit("neutral",(0,.1,.2),.8); t=(0,.25,.2); ps=[shot("a",(0,-.2,.22),2.6,25,14,60,(900,600)),shot("b",t,3.9,90,6,60,(900,600)),shot("c",t,4.3,180,55,60,(900,600)),shot("d",(0,-.64,.375),.75,62,10,70,(900,600)),shot("e",(0,-.6,.36),.9,3,8,70,(900,600)),shot("f",(0,.0,.25),2.7,150,25,60,(900,600))]; sheet("lizard_%s.png"%tag,ps,3)
    ps=[]
    for i,p in enumerate(poses): pose(rig,p); ps.append(shot("p%d"%i,(0,.15,.2),3.4,[40,0,90][i%3],[12,60,8][i%3],60,(900,600)))
    if ps: sheet("lizard_%s_pose.png"%tag,ps,3)
if QUICK:
    m_,N_,L_=nodemat("q"); o=N_.new("ShaderNodeOutputMaterial"); b=N_.new("ShaderNodeBsdfPrincipled"); a=N_.new("ShaderNodeVertexColor"); a.layer_name="ALB"; b.inputs["Roughness"].default_value=.6; L_.new(a.outputs[0],b.inputs[0]); L_.new(b.outputs[0],o.inputs[0])
    for o in(base,TH,GH): o.data.materials.clear(); o.data.materials.append(m_); shade(o)
    TE.hide_render=TG.hide_render=True; bpy.data.materials["Accent"].diffuse_color=(1,.4,.05,1)
    for n,c in(("Accent",(.9,.35,.05,1)),("BlackRubber",(.02,.02,.02,1)),("DarkMetal",(.1,.1,.1,1)),("EmissiveWhite",(1,1,.9,1))): mm=bpy.data.materials[n]; mm.use_nodes=True; mm.node_tree.nodes["Principled BSDF"].inputs[0].default_value=c
    views("quick"); sys.exit()
# ---- weights, unwrap, bake
rad={'Hips':.09,'Spine':.1,'Chest':.1,'Neck':.06,'Head':.06,'Tail1':.07,'Tail2':.045,'Tail3':.03,'Tail4':.018,'Tail5':.008}
segs=[(n,a,b,rad.get(n,.036)) for n,(a,b,p) in bones.items() if n not in('Jaw','Tongue')]
names,W=weights(co(low),segs,.02); W=lap(low,W,6); q=co(low); names+=['Jaw','Tongue']; h=W[:,names.index('Head')]
j=ss(.003,-.003,q[:,2]-mz(q[:,1]))*ss(-.555,-.60,q[:,1])*(h>.3); W=np.concatenate([W*(1-j)[:,None],j[:,None],np.zeros((len(W),1))],1)
sw=[]
for p,k in SP:
    i=int(np.argmin(np.linalg.norm(q-p,axis=1))); sw.append(np.repeat(W[i][None],k,0))
tw=np.zeros((len(TG.data.vertices),len(names))); tw[:,names.index('Tongue')]=1
BN=[n for n in bones if n not in('Jaw','Tongue')]; fd=[(1,0,0) if not n.endswith(('_L','_R')) else (0,0,1) for n in BN]
L=bonelabels(low,[(bones[n][0],bones[n][1],rad.get(n,.036)) for n in BN],fd); X=axislabels(low); cen=np.empty(len(L)*3,np.float32); low.data.polygons.foreach_get("center",cen); ih=cen.reshape(-1,3)[:,1]<-.54; L[ih]=500+X[ih]; setlab(low,L)
for o in(TE,TG): modapply(o,'TRIANGULATE')
low,order=tagjoin([low,TE,TG],"Lizard"); W=np.concatenate([W]+sw+[tw])[order]; shade(low); log("low",tris(low))
unwrap(low,label=getlab(low),margin=.003,scale={500+i:1.8 for i in range(6)},minisl=7)
rig=armature(bones); low.data.materials.append(bpy.data.materials.new("Lizard")); setweights(low,names,W,rig)
for o,_ in gear: o.hide_render=True
bake(low,[base,TH,GH],"Lizard",2048,extrude=.005,maxdist=.02,bump=[(900,.2,.0004,'n')],ao_dist=.12)
for o in(base,TH,GH): bpy.data.objects.remove(o)
for o,b in gear:
    if not o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
    o.data.uv_layers[0].name="UVMap"
    if o.name.startswith("g") and b in('Chest','Neck'):      # bands bend with the skin below them
        q=co(low); vg={g_.index:g_.name for g_ in low.vertex_groups}; G={}
        for i,p in enumerate(co(o)):
            k=int(np.argmin(np.linalg.norm(q-p,axis=1)))
            for e in low.data.vertices[k].groups:
                n=vg[e.group]
                if n.startswith(('UpperArm','LowerArm')): n='Chest'
                G.setdefault(n,o.vertex_groups.new(name=n) if n not in G else None) if n not in G else None
                G[n].add([i],e.weight,'ADD')
    else: o.vertex_groups.new(name=b).add(list(range(len(o.data.vertices))),1,'REPLACE')
low=join([low]+[o for o,_ in gear],"Lizard"); gamemat("Lizard")
for n,c in(("Accent",(.9,.35,.05,1)),("BlackRubber",(.02,.02,.02,1)),("DarkMetal",(.1,.1,.1,1)),("EmissiveWhite",(1,1,.9,1))): mm=bpy.data.materials[n]; mm.use_nodes=True; mm.node_tree.nodes["Principled BSDF"].inputs[0].default_value=c
export("Lizard",low,rig); verify("Lizard"); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,"lizard.blend"))
rig.hide_render=True; low.hide_render=False
views("final",rig,[dict(Spine=(0,0,14),Chest=(0,0,-18),Neck=(0,0,-10),Tail1=(0,0,14),Tail2=(0,0,18),Tail3=(0,0,-14),Tail4=(0,0,-25),Jaw=(14,0,0)),dict(Spine=(0,0,-14),Chest=(0,0,18),Tail1=(0,0,-14),Tail2=(0,0,-18),Tail3=(0,0,14),UpperArm_L=(0,0,-30),UpperLeg_R=(0,0,-30)),dict(Neck=(-20,0,0),Head=(-10,0,0),Jaw=(20,0,0),Tail2=(-10,0,0))])
