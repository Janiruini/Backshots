import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mlib import *
reset(); rng=np.random.default_rng(3)
prof=lambda n,*p: np.interp(np.linspace(0,1,n),[q[0] for q in p],[q[1] for q in p])
# ---- body
S=Vol((-.13,-.31,-.12),(.13,.31,.13),.002)
S.ell((0,-.07,.012),(.066,.092,.062),.02,mat=1); S.ell((0,-.12,.01),(.052,.05,.05),.02,mat=1); S.ell((0,-.185,.0),(.036,.034,.034),.018,mat=2)
for i in range(8): t=i/7; S.ell((0,.03+t*.185,.0-.018*t*t),(.052*(1-.72*t**1.5),.028,.047*(1-.72*t**1.5)),.007,mat=3)
for s in(1,-1): S.curve(spline([V(s*.014,-.2,-.018),V(s*.018,-.222,-.02),V(s*.016,-.238,-.002)],8),[.006,.0075,.008,.0075,.007,.006,.0045,.003],.006,mat=2); S.ell((s*.03,-.192,.003),(.0235,.024,.026),0,mat=4); S.ell((s*.055,-.07,.03),(.025,.06,.018),.02,mat=1)
S.curve(spline([V(0,-.215,-.022),V(0,-.225,-.045),V(0,-.21,-.056),V(0,-.202,-.045)],10),.0032,.003,mat=5)
base=S.mesh("body"); low=dup(base,"low"); setco(low,co(low)+nrm(low)*(.004*(S.sample(co(low),True)!=4))[:,None]); decimate(low,1500)
hi=Geo(); P=co(base);N=nrm(base); m=S.sample(P-N*.001,True)
pick=rng.choice(len(P),42000); BACK=V(0,.8,-.05)
fc=[];Lh=[]
for i in pick:
    if m[i] in(4,5): continue
    p=P[i];n=N[i]; L={1:.034,2:.015,3:.017}[int(m[i])]*rng.uniform(.5,1.2); d=n*.55+BACK+rng.normal(size=3)*.2; d/=np.linalg.norm(d); q=[p-n*.002,p+d*L*.5+n*.002,p+d*L+V(0,0,-L*.15)]; hi.tube(q,[.0009,.0008,.0002],3,(p[0],p[1],p[2],rng.random()),cap=False)
def skullmask(x,y):
    """original broken-mask motif seen from above, forehead to the rear; u right, v toward the head"""
    u=x/.05; v=-(y+.075)/.062; w=.05*np.sin(v*9)+.03*np.sin(u*13); u=u+w
    dome=ss(1.0,.88,np.hypot(u/.78,(v+.25)/.72)); jaw=ss(1.0,.85,np.hypot(u/.46,(v-.45)/.5)); sk=np.maximum(dome,jaw)
    ey=np.maximum(ss(1.15,.8,np.hypot((u-.34)/.25,(v+.1-.12*u)/.2)),ss(1.15,.8,np.hypot((u+.34)/.21,(v+.05+.2*u)/.27))); no=ss(1.2,.7,np.hypot(u/.1,(v-.24)/.13)); te=ss(.35,.8,np.sin(u*24))*ss(.42,.5,v)*ss(.9,.8,v); ck=ss(.05,.02,np.abs(u-.18-.12*np.sin(v*7)))*ss(-.3,-.45,v)
    return sk*(1-np.clip(ey+no+te*.8+ck,0,1)),np.clip(ey+no,0,1)*sk
def fur(P,t):
    c=mix(srgb('4b3f33'),srgb('80725f'),ss(-.4,.5,fbm(P,24,3,2))*.6+t*.35); bd=ss(.2,.8,np.sin((P[:,1]-.02)*2*np.pi/.052))*ss(.02,.04,P[:,1]); c=mix(c,srgb('1f1813'),bd*.75)
    sk,ey=skullmask(P[:,0],P[:,1]); top=ss(.012,.03,P[:,2]); c=mix(c,srgb('2a2019'),ss(.1,.05,np.abs(P[:,1]+.075))*top*.75); c=mix(c,srgb('c9b792'),sk*top*.95); c=mix(c,srgb('0c0806'),ey*top*.95); return c
H=hi.obj("fur"); shade(H); k=np.concatenate(hi.c); c=fur(k[:,:3],k[:,3])*(.55+.7*k[:,3])[:,None]; setcol(H,"ALB",np.clip(c,.001,1)); z=np.zeros(len(k)); setcol(H,"DAT",np.stack([z,z+1,z,z+.18],1))
eye=lap(base,(m==4).astype(np.float32),1); setcol(base,"ALB",mix(fur(P,np.zeros(len(P))+.2)*.5,srgb('3b0f08'),eye)); z=np.zeros(len(P)); setcol(base,"DAT",np.stack([z,.75+.25*eye,z,.15+.7*eye],1))
# compound eyes with facets
gE=Geo();gL=Geo()
def ball(G,c,r,nu,nv,lab):
    v=[c+r*V(np.cos(b)*np.sin(a),np.sin(b)*np.sin(a),np.cos(a)) for a in np.linspace(.03,np.pi-.03,nv) for b in np.linspace(0,2*np.pi,nu,endpoint=False)]; f=[(i*nu+j,(i+1)*nu+j,(i+1)*nu+(j+1)%nu,i*nu+(j+1)%nu) for i in range(nv-1) for j in range(nu)]; f+=[tuple(range(nu)),tuple(range((nv-1)*nu,nv*nu))[::-1]]; G.add(v,f,fl=[lab]*len(f))
for s in(1,-1): ball(gE,V(s*.0315,-.194,.0035),V(.0235,.0245,.0265),260,130,0); ball(gL,V(s*.0315,-.194,.0035),V(.0238,.0248,.0268),12,8,0)
EH=gE.obj("eh"); shade(EH); Q=co(EH);Nn=nrm(EH); f1,f2=worley(Q,340,4); fac=ss(.02,.2,f2-f1); setco(EH,Q+Nn*(fac*.0005)[:,None]); c=mix(srgb('2a0805'),srgb('8c2b14'),fac*ss(-.5,.5,fbm(Q,60,2,3)+Nn[:,2]*.4)); setcol(EH,"ALB",c); z=np.zeros(len(Q)); setcol(EH,"DAT",np.stack([z,.4+.6*fac,.25*fac,z+.9],1))
# ---- wings (thin solids)
def wing2d(x,y):
    """signed 2D distance-ish of tattered wing outline (x = span outward)"""
    P=np.stack([x.ravel(),y.ravel(),np.zeros(x.size)],1); a=np.arctan2(y,x-.02); r=np.hypot(x-.02,y)
    ta=np.radians([-75,-52,-40,-30,-18,-5,5,13,20,30,42,55,68,80,92]); rf=1.045*np.interp(a,ta,[.05,.3,.56,.675,.63,.55,.5,.44,.40,.455,.47,.45,.41,.3,.05])
    n=(fbm(P,13,3,2)*.028+np.abs(noise(P,34,5))*-.016).reshape(x.shape); slits=ss(.75,.95,ridged(np.stack([a.ravel()*7,r.ravel()*1.2,P[:,2]],1),1,2,9).reshape(x.shape))*ss(.27,.5,r)*.09
    d=r-rf-n+slits; h=ss(.62,.8,fbm(P,17,2,31)).reshape(x.shape)*ss(.2,.3,r); return np.maximum(d,(h-.5)*.02)
camb=lambda x,y:.02+.02*np.sin(np.clip(x,0,.7)/.65*np.pi*.9)+.012*np.sin(y*9+x*4)*ss(.05,.4,x)
wl=[];wh=[]
for s in(1,-1):
    Wv=Vol((0.0,-.55,-.03),(.72,.52,.09),.0026); Wv.func((0.02,-.55,-.03),(.72,.52,.09),lambda x,y,z:np.maximum(wing2d(x,y+0*s),np.abs(z-camb(x,y))-.0033-.0035*ss(.25,.02,np.hypot(x,y))),0,mat=1)
    b=Wv.mesh("w%d"%s,minfrac=.02); smooth(b,2); c=co(b)
    if s<0: c=c*V(-1,1,1); 
    setco(b,c)
    if s<0: fixnormals(b)
    l=dup(b,"wl"); decimate(l,840); n=len(l.data.polygons); nn=np.empty(n*3,np.float32); l.data.polygons.foreach_get("normal",nn); setlab(l,(nn.reshape(-1,3)[:,2]>0)+(10 if s>0 else 20)); wl.append(l)
    modapply(b,'SUBSURF',levels=1); P=co(b);N=nrm(b); x=np.abs(P[:,0]);y=P[:,1]; a=np.arctan2(y,x-.02);r=np.hypot(x-.02,y); up=N[:,2]>0
    va=np.concatenate([np.radians([-50,-43,-36,-28,-19,-9,1]),np.radians([14,27,39,51,63,76])]); dv=np.min(np.abs((a[:,None]-va[None]-.05*np.sin(r[:,None]*9+va[None]*5))*r[:,None]),1); vein=np.exp(-(dv/.0024)**2); cost=np.exp(-((a+.93-.28*ss(.1,.6,r))*r/.012)**2)*ss(.6,.3,r)
    ed=-wing2d(x,y); scl=fbm(np.stack([a*60,r*22,P[:,2]*0],1),1,3,4); setco(b,P+N*(vein*.0016+cost*.002+scl*.0003)[:,None])
    c=mix(srgb('453a30'),srgb('6f6252'),ss(-.4,.5,fbm(P,11,4,6))); fw=a<.17
    bands=np.sin((r+.03*np.sin(a*9)+.02*fbm(P,12,2,3))*np.where(fw,46,40)); c=mix(c,srgb('2b221b'),ss(.35,.9,bands)*.65); c=mix(c,srgb('a89472'),ss(.6,.95,-bands)*.35); c=mix(c,srgb('1c1511'),ss(.05,.0,ed+.012*fbm(P,30,2,1))*.8)
    for (ex,ey,R) in((.40,-.215,.072),(.27,.21,.062)):
        q=np.hypot((x-ex)*1.0,(y-ey)*1.15)/R*(1+.2*fbm(P,20,3,9)); c=mix(c,srgb('17100c'),ss(1.15,.9,q)); c=mix(c,srgb('8a7450'),ss(.92,.74,q)*(.55+.45*ss(-.3,.3,fbm(P,40,3,12)))); c=mix(c,srgb('4a2318'),ss(.72,.62,q)); c=mix(c,srgb('0a0706'),ss(.5,.42,q)); c=mix(c,srgb('9a9078'),ss(.06,.02,np.abs(np.hypot((x-ex)/R,(y-ey)/R)-.27))*ss(.0,.2,(x-ex)/R)*.8)
    c=mix(c,srgb('241b15'),vein*.55); c=mix(c,srgb('4b3f33'),ss(.13,.05,r)*.8); wear=ss(.05,.6,fbm(P,16,4,51)); c=mix(c,srgb('93897b'),wear*.24); c=np.where(up[:,None],c,mix(c,srgb('6c6152'),.45)); c=c*(1+.35*scl)[:,None]
    setcol(b,"ALB",np.clip(c,.002,1)); z=np.zeros(len(P)); setcol(b,"DAT",np.stack([z,z+1,z,.2+.1*wear],1)); shade(b); wh.append(b)
# ---- legs & antennae
g=Geo();gg=Geo()
for s in(1,-1):
    for i,(y,dy) in enumerate([(-.125,-.13),(-.085,.02),(-.045,.15)]):
        L=1+.12*i; c=[V(s*.03,y,-.03),V(s*.075*L,y+dy*.3,-.045),V(s*.125*L,y+dy*.65,-.012),V(s*.165*L,y+dy*1.05,-.09),V(s*.18*L,y+dy*1.35,-.135),V(s*.195*L,y+dy*1.6,-.14)]; P=np.vstack([np.array(c)]); n=len(P); P=spline(c,10); r=prof(10,(0,.0075),(.25,.006),(.4,.0055),(.6,.0038),(1,.0014)); g.tube(P,r*1.1,4,cap=False); P2=spline(c,50); gg.tube(P2,np.interp(np.linspace(0,1,50),np.linspace(0,1,10),r),10,(0,0,0,.2))
        for j in range(150): k=rng.integers(2,48); d=rng.normal(size=3)+V(0,0,-.4);d/=np.linalg.norm(d); gg.tube([P2[k],P2[k]+d*rng.uniform(.004,.009)],[.0005,.0001],3,(0,0,0,.7),cap=False)
    c=[V(s*.014,-.208,.024),V(s*.05,-.255,.06),V(s*.105,-.29,.078),V(s*.165,-.295,.07)]; P=spline(c,9); g.tube(P,prof(9,(0,.0036),(1,.0012)),3,cap=False); gg.tube(spline(c,40),prof(40,(0,.0032),(1,.001)),8,(0,0,0,.4)); T,_,_=frames(spline(c,19)); Q=spline(c,19)
    for j in range(2,19):
        Lb=.036*np.sin(np.clip(j/18*1.05,0,1)*np.pi*.92+.12)**.7
        for sd in(1,-1):
            n_=np.cross(T[j],[0,0,1.]);n_/=np.linalg.norm(n_); d=n_*sd+T[j]*.55+V(0,0,-.12); d/=np.linalg.norm(d); g.tube([Q[j],Q[j]+d*Lb*.55+V(0,0,.002),Q[j]+d*Lb],[.0022,.002,.0004],3,cap=False,flat=.6); gg.tube(spline([Q[j],Q[j]+d*Lb*.55+V(0,0,.002),Q[j]+d*Lb],12),prof(12,(0,.0017),(1,.0004)),6,(0,0,0,.6))
GL=g.obj("gl"); GH=gg.obj("gh"); shade(GH); k=np.concatenate(gg.c)[:,3]; setcol(GH,"ALB",mix(srgb('1d1511'),srgb('6d5a44'),k)); z=np.zeros(len(k)); setcol(GH,"DAT",np.stack([z,z+1,z,.45-.25*k],1))
ELo=gL.obj("elo"); 
# fur tufts for the silhouette
gt=Geo()
for i in range(105):
    a=rng.uniform(-2.2,2.2); y=rng.uniform(-.165,.012); p=V(np.sin(a)*.058,y,.012+np.cos(a)*.054); n=V(np.sin(a),0,np.cos(a)); d=n*.65+V(0,.8,0); d/=np.linalg.norm(d); L=rng.uniform(.026,.05); gt.tube([p-n*.006,p+d*L*.5,p+d*L],[.0075,.006,.0006],3,(p[0],p[1],p[2],.6),cap=False,flat=.5,up=n)
TL=gt.obj("tl"); X=axislabels(low); setlab(low,X)
setlab(ELo,np.arange(len(ELo.data.polygons))*0+[600+int(v) for v in axislabels(ELo)])
parts=[low,ELo,TL,GL]+wl; 
for o in parts: modapply(o,'TRIANGULATE')
nv=[len(o.data.vertices) for o in parts]; low,order=tagjoin(parts,"Moth"); shade(low); W=np.zeros((sum(nv),3)); o0=sum(nv[:4]); W[:o0,0]=1; W[o0:o0+nv[4],1]=1; W[o0+nv[4]:,2]=1; iw=(np.arange(sum(nv))>=o0)[order]; W=W[order]
P=co(low); r=np.abs(P[:,0]); t=ss(.075,.04,r)*iw*.8; W[:,0]+=t; W[:,1:]*=(1-t)[:,None]; log("dims",P.min(0),P.max(0),tris(low))
unwrap(low,label=getlab(low),margin=.004,scale={**{i:1.9 for i in range(6)},**{600+i:1.6 for i in range(6)}},minisl=3)
rig=armature({'Body':(V(0,.12,0),V(0,-.18,0),None),'Wing_L':(V(.04,-.02,.022),V(.6,-.02,.03),'Body'),'Wing_R':(V(-.04,-.02,.022),V(-.6,-.02,.03),'Body')}); low.data.materials.append(bpy.data.materials.new("Moth")); setweights(low,['Body','Wing_L','Wing_R'],W,rig)
TH=dup(H,"x"); bpy.data.objects.remove(TH)
bake(low,[base,H,EH,GH]+wh,"Moth",1024,extrude=.004,maxdist=.016,ao_dist=.06)
for o in[base,H,EH,GH]+wh: bpy.data.objects.remove(o)
gamemat("Moth"); export("Moth",low,rig); verify("Moth"); savetmp("Moth")
