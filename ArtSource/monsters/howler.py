import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mlib import *
reset(); rng=np.random.default_rng(7)
A=np.radians(40); D=V(np.cos(A),0,-np.sin(A)); mir=V(-1,1,1)
SH=V(.215,.02,2.03); EL=SH+D*.62+V(0,.03,0); WR=EL+D*.64+V(0,-.05,0); HE=WR+D*.13
HP=V(.095,.0,1.27); KN=V(.135,-.045,.69); AN=V(.15,.03,.085); TO=V(.165,-.17,.02)
SPI=spline([V(0,.01,1.24),V(0,.03,1.42),V(0,.045,1.62),V(0,.06,1.84),V(0,.045,2.04),V(0,0,2.17),V(.012,-.055,2.27)],50)
HC=V(.035,-.085,2.41); HR=(np.radians(8),np.radians(17),np.radians(-6)); HM=eul(HR)
h2w=lambda p: HC+HM@np.asarray(p,float)
bones={'Hips':(V(0,.01,1.24),V(0,.03,1.42),None),'Spine':(V(0,.03,1.42),V(0,.05,1.66),'Hips'),'Chest':(V(0,.05,1.66),V(0,.045,2.06),'Spine'),'Neck':(V(0,.045,2.06),V(.012,-.055,2.27),'Chest'),'Head':(V(.012,-.055,2.27),h2w((0,0,.15)),'Neck')}
FN=[]  # fingers
def fingers(s):
    out=[]; m=V(s,1,1)
    for i,(sp,l,cv) in enumerate([(-.055,.27,.02),(-.022,.33,.035),(.012,.345,.03),(.045,.29,.015)]):
        b=HE+V(0,sp,0)+D*.0; d=D+V(0,sp*3.2,0)+V(.05,0,.12*(i%2)); d/=np.linalg.norm(d); n=V(-.64,0,-.77)
        L=l*(1.1 if s<0 and i==1 else 1); P=[b,b+d*L*.38+n*-.012,b+d*L*.7+n*.02,b+d*L+n*(.02+cv*1.6)]; out.append([p*m for p in P])
    b=WR+D*.03+V(0,-.03,0); d=D*.6+V(0,-.8,0)+V(-.1,0,-.1); d/=np.linalg.norm(d); out.append([p*m for p in (b,b+d*.09,b+d*.17+V(-.01,0,-.02),b+d*.23+V(-.02,0,-.05))])
    return out
for s,n in ((1,'_L'),(-1,'_R')):
    m=V(s,1,1)
    bones['UpperArm'+n]=(SH*m,EL*m,'Chest'); bones['LowerArm'+n]=(EL*m,WR*m,'UpperArm'+n); bones['Hand'+n]=(WR*m,(HE+D*.2)*m,'LowerArm'+n)
    bones['UpperLeg'+n]=(HP*m,KN*m,'Hips'); bones['LowerLeg'+n]=(KN*m,AN*m,'UpperLeg'+n); bones['Foot'+n]=(AN*m,TO*m,'LowerLeg'+n)
# ------------------------------------------------ volume: thin bones + twisted cables
vx=.0038; vol=Vol((-1.62,-.34,-.02),(1.62,.3,2.62),vx)
hi=Geo(); COL=dict(n=0)
def wind(axis,R,phase,turns,jit=.25,seed=0,sq=(1,1)):
    T,U,W=frames(axis); n=len(axis); t=np.linspace(0,1,n); q=np.stack([t*5+seed*3.1,np.full(n,seed*1.7),np.zeros(n)],1)
    ph=phase+turns*2*np.pi*t+noise(q,1.0,seed)*1.6; r=R*(1+noise(q,1.7,seed+5)*jit)
    return axis+(np.cos(ph)*r*sq[0])[:,None]*U+(np.sin(ph)*r*sq[1])[:,None]*W
def strands(axis,R,N,rr=(.0014,.0036),turns=(-1.6,1.6),sq=(1,1),jit=.22,cut=True,off=.0):
    for i in range(N):
        a,b=0,1
        if cut: a=rng.uniform(0,.55); b=min(1,a+rng.uniform(.25,.8))
        k0,k1=int(a*(len(axis)-1)),max(int(b*(len(axis)-1)),int(a*(len(axis)-1))+4); 
        if k1>=len(axis): k0=len(axis)-6;k1=len(axis)-1
        P=wind(axis,R*rng.uniform(.92,1.12)+off,rng.uniform(0,6.28),rng.uniform(*turns),jit,int(rng.integers(1e5)),sq)[k0:k1+1]
        if len(P)<4: continue
        r=rng.uniform(*rr); p=np.sin(np.linspace(.12,np.pi-.12,len(P)))**.4*r; kind=rng.random()
        c=(0,0,0,kind); hi.tube(P,p,5,c)
def cables(axis,R,N,r,turns,k=.006,mat=1,sq=(1,1)):
    for i in range(N):
        P=wind(axis,R,i*2*np.pi/N+rng.uniform(-.3,.3),turns*rng.uniform(.7,1.2),.3,int(rng.integers(1e5)),sq); rr=r*(1+.35*np.sin(np.linspace(0,rng.uniform(6,16),len(P))+rng.uniform(0,6)))
        vol.curve(P,rr,k,mat=mat)
prof=lambda n,*p: np.interp(np.linspace(0,1,n),[q[0] for q in p],[q[1] for q in p])
# torso: spine, pelvis, open ribcage
vol.curve(SPI,prof(50,(0,.028),(.5,.02),(1,.017)),.02,mat=1)
for i in range(4,46,2): p=SPI[i]; vol.ell(p+V(0,.026,0),(.012,.022,.012),.01,mat=1)
for s in (1,-1):
    m=V(s,1,1)
    vol.curve(spline([V(.01,.06,1.36),V(.1,.05,1.37),V(.135,-.0,1.33),V(.09,-.06,1.26),V(.0,-.07,1.235)],14)*m,.017,.02,mat=1)
    vol.ell(HP*m,(.04,.04,.045),.03,mat=1)
    vol.curve(spline([V(0,-.055,2.06),V(.09,-.05,2.075),V(.2,.0,2.055)],9)*m,.011,.02,mat=1)        # clavicle
    vol.curve(spline([V(.2,.02,2.04),V(.13,.1,1.98),V(.09,.115,1.8)],9)*m,prof(9,(0,.016),(1,.009)),.02,mat=1)
    for i in range(8):                                                      # ribs, some broken
        z=2.02-i*.052; w=.105+.055*np.sin((i+1)/8*np.pi*.75); fr=-.085-.02*np.sin(i/7*np.pi)
        P=spline([V(.005,.07,z+.01),V(w*.8,.075,z),V(w,-.005,z-.04),V(w*.68,fr*.85,z-.085),V(.03+.012*i,fr,z-.075)],22)
        if s<0 and i in(3,): P=P[:14]
        if s>0 and i in(5,): P=P[:16]
        P=P+np.stack([noise(P*8,1,i+s*9)]*3,1)*.012; vol.curve(P*m,prof(len(P),(0,.011),(.6,.0095),(1,.006)),.012,mat=1)
vol.curve([V(0,-.08,2.03),V(.004,-.115,1.84),V(-.004,-.112,1.72)],.012,.02,mat=1)
for i in range(16):      # hip wrappings hide the bare pelvis
    a0=rng.uniform(0,6.28); th=np.linspace(a0,a0+rng.uniform(2,5),26); z0=rng.uniform(1.2,1.36); P=np.stack([np.cos(th)*rng.uniform(.115,.145),.0+np.sin(th)*rng.uniform(.06,.085),z0+rng.uniform(-.05,.05)*np.sin(th*1.3)+noise(np.stack([th*2,th*0+i,th*0],1),1,3)*.03],1); vol.curve(P,rng.uniform(.004,.009)*(1+.3*np.sin(th*5)),.007,mat=1); strands(P,np.full(26,.009),5,(.001,.0024),(-1,1))
for i in range(12):      # ragged root skirt
    x=rng.uniform(-.13,.13); y=rng.choice([-.06,.07]); L_=rng.uniform(.16,.42); P=spline([V(x,y,1.26),V(x*1.1,y*1.15,1.26-L_*.4),V(x*1.05+rng.uniform(-.02,.02),y*1.1,1.26-L_*.75),V(x+rng.uniform(-.03,.03),y,1.26-L_)],16); vol.curve(P,prof(16,(0,.010),(.6,.006),(1,.0015)),.006,mat=1)
bel=SPI[4:26]; cables(bel,prof(22,(0,.075),(.45,.036),(1,.075)),7,.0125,.8,sq=(1.15,.8))
for i in range(30):
    s=1 if i%2 else -1; fr=i%5<3; x0=rng.uniform(.03,.17)*s; y=lambda x,z:(-.125 if fr else .125)*np.sqrt(max(0,1-(x/.2)**2))*np.interp(z,[1.35,1.6,1.9,2.05],[.45,.8,1,.6])+.01
    x1=x0*rng.uniform(-.4,.9); x2=x0*rng.uniform(.2,.9); zz=[2.06-rng.uniform(0,.06),1.92-rng.uniform(0,.06),1.72,1.5+rng.uniform(-.1,.1)]; xs=[x0,x0*1.05,x1,x2*.5]; P=spline([V(a,y(a,b),b) for a,b in zip(xs,zz)],26); P=P+np.stack([noise(P*7,1,i),noise(P*7,1,i+50)*.6,P[:,0]*0],1)*.025
    vol.curve(P,rng.uniform(.004,.0085)*(1+.3*np.sin(np.linspace(0,12,26)+i)),.006,mat=1); strands(P,np.full(26,.008),4,(.001,.0022),(-1,1))
for c,r in [((.03,.03,1.8),(.06,.045,.1)),((-.04,.02,1.68),(.05,.05,.08)),((.0,.05,1.93),(.09,.04,.06))]: vol.ell(c,r,.03,mat=2)
nk=np.vstack([SPI[34:],h2w((0,.02,.02))]); cables(nk,prof(len(nk),(0,.085),(.5,.03),(1,.035)),7,.0095,.7)
for s in (1,-1):
    m=V(s,1,1)
    arm=np.vstack([spline([V(.05,.03,1.95),V(.13,.02,2.01),SH,(SH+EL)/2,EL],40),spline([EL,(EL+WR)/2,WR,HE],34)[1:]])*m
    Ra=prof(len(arm),(0,.06),(.16,.04),(.33,.028),(.5,.022),(.545,.032),(.62,.026),(.9,.016),(1,.024))
    vol.curve(arm,.0095,.01,mat=1); cables(arm,Ra,5,.0095,2.6 if s>0 else -2.2); vol.ell(EL*m,(.026,.026,.026),.02,mat=1)
    leg=np.vstack([spline([V(.05,.02,1.36),HP,(HP+KN)/2+V(.012,-.01,0),KN],38),spline([KN,(KN+AN)/2+V(0,.03,0),AN],30)[1:]])*m
    Rl=prof(len(leg),(0,.06),(.12,.055),(.35,.042),(.53,.03),(.57,.04),(.68,.036),(1,.02))
    vol.curve(leg,.013,.01,mat=1); cables(leg,Rl,6,.0115,-2.4 if s>0 else 2.0); vol.ell((KN+V(0,-.012,0))*m,(.032,.032,.036),.02,mat=1)
    # foot: root-like splayed toes
    vol.curve([AN*m,(AN+V(.0,.012,-.05))*m],[.022,.02],.03,mat=1); vol.curve([(AN+V(0,-.02,-.02))*m,(AN+V(0,-.08,-.045))*m],[.026,.02],.025,mat=1)
    for j,(dx,L) in enumerate([(-.055,.17),(-.02,.22),(.02,.2),(.062,.15)]):
        P=spline([AN,AN+V(dx*.5,-.06,-.03),AN+V(dx*.9,-.12,-.05),AN+V(dx*1.4,-.06-L,-.074)],10)*m; vol.curve(P,prof(10,(0,.017),(.6,.012),(1,.005)),.014,mat=1); 
        strands(P[3:],prof(7,(0,.012),(1,.005)),9,(.001,.002),cut=False)
    # hand
    for F in fingers(s):
        P=spline([WR*m]+F,26); r=prof(26,(0,.012),(.3,.0125),(.33,.0135),(.55,.0085),(.6,.0105),(.78,.0075),(.82,.0088),(1,.0022)); vol.curve(P,r,.009,mat=1); strands(P,r*.95,15,(.0008,.0017),(-1,1),cut=True); FN.append(P)
        j=P[-1]
    strands(arm,Ra+.004,420,(.0012,.0034),(-2.5,2.5)); strands(leg,Rl+.005,460,(.0012,.0036),(-2.5,2.5))
    strands(arm[:22],Ra[:22]+.018,60); 
strands(SPI[2:30],prof(28,(0,.09),(.45,.052),(1,.1)),380,(.0014,.004),(-.7,.7),(1.15,.8)); strands(nk,prof(len(nk),(0,.09),(.5,.04),(1,.045)),240,(.0012,.0032),(-.8,.8))
strands(SPI[20:44],prof(24,(0,.1),(.5,.13),(1,.11)),170,(.0012,.0036),(-.6,.6),(1.1,.85),.12)
# asymmetrical knots / mould masses
knots=[(V(.19,.03,2.07),.075),(V(-.235,.045,2.0),.05),(V(-.13,.09,1.92),.07),(V(.05,.1,1.72),.055),(V(-.075,-.05,1.45),.045),(V(.12,-.02,1.2),.05),(EL*V(-1,1,1)+V(0,.015,0),.042),(SH+D*.36,.036),(V(-.14,-.03,.93),.042),(V(.15,.0,.4),.036),(WR*V(1,1,1)-D*.12,.03)]
for c,r in knots:
    for j in range(7): o=rng.normal(size=3)*r*.42; vol.ell(c+o,r*rng.uniform(.3,.6,3),.018,mat=2)
    for j in range(26):
        a=rng.normal(size=3);a/=np.linalg.norm(a);b=np.cross(a,rng.normal(size=3));b/=np.linalg.norm(b); th=np.linspace(0,rng.uniform(3,9),24); rr=r*(.92+.2*np.sin(th*1.7+j)); hi.tube(c+(np.cos(th)*rr)[:,None]*a+(np.sin(th)*rr)[:,None]*b,rng.uniform(.0014,.003),5,(0,0,0,rng.random()))
# head: narrow husk split by a vertical torn void
E_=lambda c,r,k,op='add',mat=1,rot=(0,0,0): vol.ell(h2w(c),r,k,op,mat,tuple(Matrix(HM@eul(rot)).to_euler('XYZ')))
E_((0,.012,.02),(.068,.088,.115),.01); E_((0,-.03,-.075),(.043,.055,.075),.03); E_((.03,.05,.05),(.05,.05,.06),.03,mat=2)
for s in(1,-1): E_((s*.043,-.045,.0),(.016,.022,.07),.025)
def hcord(a0,a1,t0,t1,n=20,R=1.0):
    th=np.linspace(t0,t1,n); a=np.linspace(a0,a1,n)+noise(np.stack([th*1.5,th*0+a0*9,th*0],1),1,2)*.25; q=np.stack([np.sin(a)*np.sin(th)*.071,.012-np.cos(a)*np.sin(th)*.09,.02+np.cos(th)*.122],1)*R; lo=q[:,2]<-.03; q[lo,0]*=np.interp(q[lo,2],[-.12,-.03],[.72,1]); return np.array([h2w(x) for x in q])
for i in range(24):
    a=.5+(2*np.pi-1.0)*(i+.5)/24; P=hcord(a+rng.uniform(-.3,.3),a,rng.uniform(.05,.5),rng.uniform(2.3,2.9)); 
    if rng.random()<.62:     # continue as a root into the shoulders
        g=V(-np.sin(a)*-.13+rng.uniform(-.03,.03),.05-np.cos(a)*.07,2.05+rng.uniform(-.04,.03)); P=np.vstack([P,spline([P[-1],(P[-1]*.6+g*.4)*V(.8,1,1)+V(0,.01,0),g],12)[1:]])
    vol.curve(P,rng.uniform(.0055,.0095)*(1+.25*np.sin(np.linspace(0,9,len(P))+i)),.005,mat=1); strands(P,np.full(len(P),.009),5,(.0009,.0018),(-1,1))
E_((.0,-.075,-.022),(.0225,.085,.118),.012,'sub',3); E_((.002,-.05,-.075),(.03,.062,.055),.012,'sub',3); E_((0,-.02,-.01),(.028,.05,.075),.01,'sub',3)
for i in range(11):   # torn edge spikes
    s=1 if i%2 else -1; z=.075-i*.017+rng.uniform(-.004,.004); y=-.078+.1*(z/.13)**2*.35; vol.cap(h2w((s*.032,y+.012,z)),h2w((s*rng.uniform(.004,.013),y-.004+rng.uniform(-.006,.004),z+rng.uniform(-.012,.008))),.0062,.0012,.006,mat=1)
for i in range(5):    # sinews bridging the void
    z=.06-i*.034+rng.uniform(-.01,.01); P=spline([h2w((-.034,-.062,z)),h2w((-.005,-.066+rng.uniform(-.008,.01),z-rng.uniform(.0,.02))),h2w((.034,-.06,z+rng.uniform(-.025,.02)))],9); vol.curve(P,prof(9,(0,.0042),(.5,.0018),(1,.0042)),.004,mat=1)
for i in range(330):  # head strands running crown->neck avoiding the mouth
    a=rng.uniform(.42,2*np.pi-.42); th=np.linspace(rng.uniform(.05,.8),rng.uniform(1.8,3.0),22); a2=a+noise(np.stack([th*1.3,th*0+i,th*0],1),1,i)*.5; a2=np.clip(a2,.33,2*np.pi-.33)
    P=np.stack([np.sin(a2)*np.sin(th)*.07,.012-np.cos(a2)*np.sin(th)*.089,.02+np.cos(th)*.122],1); lo=P[:,2]<-.03; P[lo,0]*=np.interp(P[lo,2],[-.12,-.03],[.75,1]); hi.tube(np.array([h2w(p) for p in P]),rng.uniform(.001,.0024),5,(0,0,0,rng.random()))
base=vol.mesh("base",minfrac=.004); d=vol.m
# ------------------------------------------------ low mesh: envelope
smooth(base,3); low=dup(base,"low"); setco(low,co(low)+nrm(low)*.0025)
P=co(low); hw=ss(.2,.13,np.linalg.norm(P-HC,axis=1)); hw=np.maximum(hw,ss(1.0,1.15,np.abs(P[:,0]))*.7); decimate(low,16000,hw*.9)
# loose wire loops (real geometry, both in low & high)
lg=Geo(); hg=[]
def loop(a,b,sag,r,swing=None,n=11):
    a=np.asarray(a);b=np.asarray(b); sw=rng.normal(size=3)*.35*sag if swing is None else np.asarray(swing); c=[a,a*.75+b*.25+V(0,0,-sag*.75)+sw*.7,(a+b)/2+V(0,0,-sag)+sw,a*.25+b*.75+V(0,0,-sag*.7)+sw*.6,b]; P=spline(c,n)
    lg.tube(P,r*1.15,3,cap=False); P2=spline(c,n*4); hi.tube(P2,r*(1+.18*noise(P2,60,3)),7,(1,0,0,rng.random()))
def dangle(a,L,r,n=9):
    a=np.asarray(a); d=V(0,0,-1)+rng.normal(size=3)*.22; c=[a,a+d*L*.35+rng.normal(size=3)*L*.08,a+d*L*.7+rng.normal(size=3)*L*.12,a+V(0,0,-L)+rng.normal(size=3)*L*.16]; P=spline(c,n)
    lg.tube(P,prof(n,(0,r*1.2),(.8,r),(1,r*.1)),3,cap=False); hi.tube(spline(c,n*4),prof(n*4,(0,r),(.8,r*.85),(1,r*.2)),7,(1,0,0,rng.random()))
for s in (1,-1):
    m=V(s,1,1); full=lambda t:(SH+(EL-SH)*t)*m; fo=lambda t:(EL+(WR-EL)*t)*m
    for i in range(9 if s>0 else 6): t=rng.uniform(.02,.7); loop(full(t),full(min(1,t+rng.uniform(.15,.4))),rng.uniform(.05,.17),rng.uniform(.0025,.0042))
    for i in range(6): dangle(full(rng.uniform(.0,1)),rng.uniform(.1,.34),rng.uniform(.0025,.004))
    for i in range(5): t=rng.uniform(0,.6); loop(fo(t),fo(t+rng.uniform(.15,.35)),rng.uniform(.03,.09),.0028)
    for i in range(4): dangle(fo(rng.uniform(.0,.9)),rng.uniform(.06,.2),.0025)
    for i in range(5): a=V(rng.uniform(.04,.12)*s,rng.choice([-.05,.05]),1.3); dangle(a,rng.uniform(.15,.45),rng.uniform(.003,.0045))
    for i in range(3): t=rng.uniform(.1,.7); a=(HP+(KN-HP)*t)*m; loop(a,a+(KN-HP)*m*.25,.05,.003,(s*.05,rng.uniform(-.05,.05),0))
for i in range(9): a=rng.uniform(-1,1); loop(V(a*.13,-.1,rng.uniform(1.75,1.95)),V(-a*.1+rng.uniform(-.05,.05),-.1,rng.uniform(1.65,1.9)),rng.uniform(.04,.15),rng.uniform(.0025,.004),(0,-.03,0))
for i in range(22): x=rng.uniform(-.2,.24); dangle(V(x,rng.choice([-.09,.1,.11]),rng.uniform(1.75,2.06)),rng.uniform(.15,.62),rng.uniform(.0025,.004))
for i in range(5): a=rng.uniform(1.2,5.1); p=h2w((np.sin(a)*.06,.012-np.cos(a)*.08,rng.uniform(-.03,.05))); loop(p,h2w((np.sin(a+.6)*.05,.012-np.cos(a+.6)*.07,-.08)),rng.uniform(.03,.08),.002,(0,.02,0))
L=axislabels(low); ce=np.empty(len(L)*3,np.float32); low.data.polygons.foreach_get('center',ce); L[np.linalg.norm(ce.reshape(-1,3)-HC,axis=1)<.16]+=50; setlab(low,L); lo2=lg.obj("lowloops"); clean(lo2); log("loops",tris(lo2)); low=join([low,lo2],"Howler"); clean(low); shade(low)
# ------------------------------------------------ high detail + colour
modapply(base,'SUBSURF',levels=1,subdivision_type='CATMULL_CLARK'); P=co(base); N=nrm(base); mt=vol.sample(P,True); curv=vol.sample(P-N*.006)+.006
wire=ridged(P,(95,95,30),3,3); lump=fbm(P,38,3,9); w1,w2=worley(P,150,2); mould=ss(.1,.55,fbm(P,9,4,21)+(mt==2)*.35)
P=P+N*((wire-.5)*.0035+lump*.0035+mould*(.35-w1)*.004)[:,None]; setco(base,P); shade(base)
K=srgb('0d0b0a'); B=srgb('261d17'); O=srgb('5c573e'); R=srgb('3a1f12'); G=srgb('857f68')
c=mix(K,B,ss(-.3,.6,fbm(P,14,4,5))); c=mix(c,O,mould*.55*ss(.2,.5,.6-w1)); c=mix(c,R,ss(.35,.7,fbm(P,6,3,44))*.45); c=mix(c,G,ss(.55,.8,fbm(P,48,2,8))*mould*.5); void=(mt==3)|((np.linalg.norm((P-HC)@HM/V(.03,.075,.105)-V(0,-.3,-.2),axis=1)<1)); c=mix(c,srgb('030202'),void*.95)
setcol(base,"ALB",c); z=np.zeros(len(P)); setcol(base,"DAT",np.stack([z,1-void*.75,z,.2+.18*ss(0,.5,fbm(P,20,2,77))*(1-mould)+void*.25],1))
H=hi.obj("strands"); shade(H); k=np.concatenate(hi.c); Q=co(H); t=k[:,3]; wr=k[:,0]; c=mix(K,B,t); c=mix(c,srgb('2b2320'),ss(.8,.95,t)); c=mix(c,R*1.3,ss(.93,.95,t)*.8); c=c*(1+.5*fbm(Q,60,2,4))[:,None]; md=ss(.15,.6,fbm(Q,9,4,21)); c=mix(c,O,md*.45*ss(0,.4,noise(Q,130,6))); c=np.clip(c,.0006,1)
setcol(H,"ALB",c); z=np.zeros(len(Q)); setcol(H,"DAT",np.stack([z,z+1,z,.3+.2*t*(1-md)+wr*.08],1)); log("high",tris(base),tris(H))
P=co(low); print("height",P[:,2].min(),P[:,2].max())
unwrap(low,label=getlab(low),margin=.0018,scale={50+i:2.1 for i in range(6)},minisl=14)
segs=[]
for n,(a,b,p) in bones.items():
    r={'Hips':.1,'Spine':.06,'Chest':.12,'Neck':.05,'Head':.08}.get(n,.035); segs.append((n,a,b if not n.startswith('Hand') else a+(b-a)*1.7,r))
for s,n in((1,'_L'),(-1,'_R')): segs.append(('Chest',V(s*.05,.03,1.98),V(s*.15,.03,2.02),.05)); segs.append(('Hips',V(s*.03,.02,1.3),V(s*.08,.01,1.32),.05))
for F,s in zip(FN,[1]*5+[-1]*5): segs.append(('Hand_L' if s>0 else 'Hand_R',F[8],F[-1],.012))
rig=armature(bones); names,W=weights(co(low),segs,.018); W=rigid_strands(low,lap(low,W,6))
low.data.materials.append(bpy.data.materials.new("Howler")); setweights(low,names,W,rig)
bake(low,[base,H],"Howler",2048,extrude=.007,maxdist=.03,bump=[(260,.5,.001,'n')],ao_dist=.18)
for o in (base,H): bpy.data.objects.remove(o)
gamemat("Howler"); export("Howler",low,rig); verify("Howler"); savetmp("Howler")
