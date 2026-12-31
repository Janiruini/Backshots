"""The Lineman, boss of Level 3: a dead electrician the grid has pulled itself through. Bundles of cable for flesh,
   porcelain insulators for joints, a cracked glass insulator with an arc inside for a head.   -- quick = preview bake"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import boss; from mlib import *
QUICK=boss.setup("Lineman"); reset(); rng=np.random.default_rng(21); prof=boss.prof
A=np.radians(50); D=V(np.cos(A),0,-np.sin(A))
SH=V(.27,.04,1.86); EL=SH+D*.5+V(0,.03,0); WR=EL+D*.5+V(0,-.05,0); HE=WR+D*.12
HP=V(.115,.01,1.14); KN=V(.15,-.05,.6); AN=V(.165,.03,.1); TO=V(.18,-.19,.025)
HC=V(0,-.17,2.03)
SPI=spline([V(0,.02,1.12),V(0,.05,1.3),V(0,.08,1.5),V(0,.1,1.72),V(0,.05,1.9),V(0,-.06,1.97),V(0,-.13,2.0)],50)
bones={'Hips':(V(0,.02,1.12),V(0,.05,1.3),None),'Spine':(V(0,.05,1.3),V(0,.08,1.52),'Hips'),'Chest':(V(0,.08,1.52),V(0,.06,1.9),'Spine'),'Neck':(V(0,.06,1.9),V(0,-.11,1.99),'Chest'),'Head':(V(0,-.11,1.99),V(0,-.19,2.2),'Neck')}
for s,n in((1,'_L'),(-1,'_R')):
    m=V(s,1,1); bones['UpperArm'+n]=(SH*m,EL*m,'Chest');bones['LowerArm'+n]=(EL*m,WR*m,'UpperArm'+n);bones['Hand'+n]=(WR*m,(HE+D*.14)*m,'LowerArm'+n)
    bones['UpperLeg'+n]=(HP*m,KN*m,'Hips');bones['LowerLeg'+n]=(KN*m,AN*m,'UpperLeg'+n);bones['Foot'+n]=(AN*m,TO*m,'LowerLeg'+n)
# materials: 1 black rubber 2 red 3 yellow 4 grey 5 porcelain 6 copper 7 steel 8 arc 9 boot 10 green/earth
vx=.0048 if QUICK else .0034; X=Vol((-1.2,-.42,-.02),(1.2,.36,2.34),vx)
COLS=[1,1,1,4,1,2,1,1,3,1,1,4]
def wind(axis,R,ph,turns,sd,sq=(1,1)):
    T,U,W=frames(axis); n=len(axis); t=np.linspace(0,1,n); a=ph+turns*2*np.pi*t+noise(np.stack([t*4+sd*3.1,np.full(n,sd*1.7),t*0],1),1.,sd)*.9; r=R*(1+.12*noise(np.stack([t*5+sd,t*0,t*0],1),1.,sd+5))
    return axis+(np.cos(a)*r*sq[0])[:,None]*U+(np.sin(a)*r*sq[1])[:,None]*W
def bundle(axis,R,N,r,turns,sq=(1,1),core=True,off=0):
    if core: X.curve(axis,np.asarray(R)*min(sq)*.9,.01,mat=1)
    for i in range(N): X.curve(wind(axis,np.asarray(R),i*2*np.pi/N+rng.uniform(-.2,.2),turns*rng.uniform(.8,1.15),int(rng.integers(1e4)),sq),r*rng.uniform(.75,1.2),.0025,mat=COLS[(i+off)%12])
def straps(axis,ts,R,w=.012):
    T,_,_=frames(axis)
    for t in ts: i=int(t*(len(axis)-1)); X.cap(axis[i]-T[i]*w,axis[i]+T[i]*w,R(t),R(t),.002,mat=7)
def insul(a,b,R,n,mat=5):
    """porcelain: a stem with skirts"""
    a=np.asarray(a);b=np.asarray(b); X.cap(a,b,R*.55,R*.55,.004,mat=mat); d=(b-a)
    for i in range(n):
        c=a+d*(i+.5)/n; h=d/n*.2; X.cap(c-h,c+h*.2,R,R*.72,.004,mat=mat)
# spine as a stack of insulators, chest of copper bus bars, cables wrapped over
bundle(SPI[:40],prof(40,(0,.105),(.3,.07),(.62,.115),(.85,.13),(1,.09)),15,.0165,.55,(1.15,.85))
for i in range(5): c=SPI[5+i*5]+V(0,.095,0); insul(c-V(0,0,.028),c+V(0,0,.028),.043,2)
for s in(1,-1):
    m=V(s,1,1)
    for i in range(5):
        z=1.86-i*.075; w=.17+.05*np.sin((i+1)/5*2.3); P=spline([V(.02,.17,z+.02),V(w*.85,.13,z),V(w,-.0,z-.04),V(w*.62,-.105,z-.08),V(.035,-.125-.01*i,z-.075)],22); X.curve(P*m,.0125,.003,mat=6,flat=((0,0,1),1.5))
    X.curve(spline([V(0,.05,1.93),V(.13,.04,1.95),SH+V(0,0,.0)],10)*m,.04,.03,mat=1); insul(SH*m-D*m*.035+V(0,0,.02),SH*m+D*m*.075,.088,3)
    arm=spline([SH+D*.05,(SH+EL)/2,EL],26)*m; fo=spline([EL,(EL+WR)/2,WR,WR+D*.03],26)*m
    bundle(arm,prof(26,(0,.05),(.5,.038),(1,.033)),8,.0135,1.3*s,off=3); insul(EL*m-D*m*.045,EL*m+D*m*.045,.057,3); bundle(fo,prof(26,(0,.036),(.4,.046),(1,.03)),9,.012,-1.5*s,off=6); straps(arm,[.3,.75],lambda t:.054,.01); straps(fo,[.35,.8],lambda t:.056 if t<.5 else .046,.009)
    leg=spline([V(.07,.02,1.24),HP,(HP+KN)/2,KN],28)*m; lo_=spline([KN,(KN+AN)/2+V(0,.03,0),AN],26)*m
    bundle(leg,prof(28,(0,.08),(.4,.062),(1,.045)),10,.0165,1.1*s,off=1); insul((KN+V(0,0,.05))*m,(KN-V(0,0,.05))*m,.068,3); bundle(lo_,prof(26,(0,.042),(.35,.055),(1,.038)),9,.0145,-1.3*s,off=5); straps(leg,[.45,.85],lambda t:.078 if t<.6 else .064,.011); straps(lo_,[.3,.7],lambda t:.07,.01)
    # the lineman's work boots
    X.curve(np.array([AN+V(0,.02,.07),AN+V(0,.03,-.02),AN+V(0,.05,-.055)])*m,[.062,.056,.05],.02,mat=9); X.curve(np.array([AN+V(0,.03,-.045),AN+V(.005,-.1,-.045),TO+V(.003,0,.03)])*m,[.05,.052,.05],.025,mat=9)
    X.func(np.array([min(s*.09,s*.27),-.28,-.02]),np.array([max(s*.09,s*.27),.14,.02]),lambda x,y,z,s=s:np.maximum(np.sqrt(((x-s*.175)/.062)**2+((y+.055)/.165)**2)*.06-.06,np.abs(z-.008)-.012),.002,mat=1)
# work belt with pouches and a lamp
th=np.linspace(0,2*np.pi,40); X.curve(np.stack([np.cos(th)*.168,.03+np.sin(th)*.135,1.2+.012*np.sin(th*2)],1),.017,.004,mat=9,flat=((0,0,1),1.9))
for a in(2.2,2.9,.3,4.0): c=V(np.cos(a)*.19,.03+np.sin(a)*.155,1.16); X.ell(c,(.045,.04,.06),.012,mat=9)
# hands: steel claw hooks between bare copper strands
FI=[]
for s in(1,-1):
    m=V(s,1,1); X.cap(WR*m,(HE+D*.01)*m,.034,.05,.012,mat=1,flat=((.7,0,.7),.62)); straps(np.array([WR-D*.03,WR,WR+D*.03])*m,[.5],lambda t:.045,.014)
    for i,(sp,l) in enumerate([(-.052,.25),(-.018,.31),(.018,.3),(.052,.24)]):
        b=HE+V(0,sp,0); d=D+V(0,sp*2.6,0)+V(.03,0,.05*(i%2)); d/=np.linalg.norm(d); n=V(-.75,0,-.6); P=spline([p*m for p in(WR+V(0,sp*.5,0),b,b+d*l*.4-n*.01,b+d*l*.7+n*.012,b+d*l+n*.08)],26)
        for j in range(3): X.curve(wind(P,.0085,j*2.1,1.6,j+i*7+(s>0)*50),prof(26,(0,.009),(.7,.0075),(1,.002)),.002,mat=6)
        X.cap(P[8]-.0*P[8],P[9],.017,.017,.002,mat=7); X.curve(P[-9:],prof(9,(0,.012),(.5,.009),(1,.0015)),.002,mat=7); FI.append((P,s))
    d=D*.6+V(0,-.8,0); d/=np.linalg.norm(d); b=WR+D*.04+V(0,-.03,0); P=spline([p*m for p in(b,b+d*.08,b+d*.15,b+d*.21+V(-.03,0,-.03))],18)
    for j in range(3): X.curve(wind(P,.008,j*2.1,1.,j+90+s),prof(18,(0,.009),(1,.002)),.002,mat=6)
    FI.append((P,s))
# head: suspended glass insulator bell, open at the front, an arc burning between two electrodes inside a cage
UPV=V(0,-.28,.96); h=lambda x,y,z: HC+V(x,0,0)+y*V(0,.96,.28)+z*UPV
X.curve([SPI[-6],SPI[-1],h(0,.03,-.07)],[.06,.05,.05],.02,mat=1); nk=np.vstack([SPI[34:],h(0,.04,-.05)]); bundle(nk,.052,9,.0135,.5,core=False)
def bell(x,y,z):
    px=x-HC[0];py=y-HC[1];pz=z-HC[2]; u=py*.96+pz*.28; w=py*-.28+pz*.96; r=np.sqrt(px*px+u*u); R=.128*np.sqrt(np.clip(1-((w-.0)/.2)**2,0,1))+.006*np.cos(w*110); sh=np.abs(r-R)-.011; sh=np.maximum(sh,np.maximum(w-.185,-.085-w)); an=np.arctan2(px,-u); hole=np.maximum(np.abs(an)*R-.082*np.sqrt(np.clip(1-((w-.03)/.085)**2,0,1)),np.abs(w-.03)-.085); return np.maximum(sh,-hole)
X.func(HC-V(.18,.2,.2),HC+V(.18,.22,.26),bell,.003,mat=5)
for z,r in((.17,.075),(.2,.055),(.225,.036)): X.cap(h(0,0,z-.006),h(0,0,z+.006),r,r*.9,.004,mat=5)
X.cap(h(0,0,.22),h(0,0,.275),.017,.013,.002,mat=7)
X.curve([h(np.sin(a)*.125,-np.cos(a)*.125,-.082) for a in np.linspace(0,6.283,26)],.011,.002,mat=7)
X.ell(h(-.035,-.02,.03),(.026,.026,.03),.0,mat=8); X.ell(h(.042,-.02,.045),(.018,.018,.02),.0,mat=8); X.curve(spline([h(-.05,-.01,.03),h(-.015,-.03,.045),h(.012,-.015,.03),h(.05,-.01,.045)],16),.0065,.001,mat=8)
X.curve([h(-.1,.0,.03),h(-.05,-.015,.03)],[.011,.008],.0,mat=6); X.curve([h(.1,.0,.045),h(.055,-.015,.045)],[.011,.008],.0,mat=6); X.ell(h(0,.05,.03),(.1,.05,.1),.0,mat=1)
for i in range(4):
    a=-.42+i*.28; X.curve(spline([h(np.sin(a)*.12,-np.cos(a)*.12,-.075),h(np.sin(a)*.15,-np.cos(a)*.15,.03),h(np.sin(a)*.115,-np.cos(a)*.11,.125)],14),.0052,.001,mat=7)
for z in(-.01,.075): X.curve([h(np.sin(a)*.147,-np.cos(a)*.147,z) for a in np.linspace(-.6,.6,12)],.0045,.001,mat=7)
# torn cables that stand out of the back like quills
QU=[]
for i in range(11):
    s=1 if i%2 else -1; a=SPI[14+i*2]+V(s*rng.uniform(.03,.12),.1,0); L=rng.uniform(.18,.42); P=spline([a,a+V(s*.06,.1,.07),a+V(s*(.1+L*.3),.12+L*.25,.05+L*.1),a+V(s*(.12+L*.45),.12+L*.3,-L*.55)],18); X.curve(P,prof(18,(0,.0125),(1,.0105)),.003,mat=COLS[i]); X.curve(P[-3:]+0,.0055,.0,mat=6); q=P[-1]; X.curve([q,q+(P[-1]-P[-4])*.9],[.006,.003],.0,mat=6); QU.append(P)
base=X.mesh("base",minfrac=.002); smooth(base,1)
low=dup(base,"low"); P=co(low); w=ss(.34,.22,np.linalg.norm(P-HC,axis=1))*.95
for s in(1,-1): w=np.maximum(w,.75*ss(.36,.26,np.linalg.norm(P-(HE+D*.12)*V(s,1,1),axis=1)))
decimate(low,21000,w)
if not QUICK: modapply(base,'SUBSURF',levels=1)
P=co(base);N=nrm(base); mt=X.sample(P-N*.0015,True); G=lambda k:lap(base,(mt==k).astype(np.float32),1); g={k:G(k) for k in range(1,11)}
fine=fbm(P,220,2,6); scr=ridged(P,(30,30,140),3,4); gr=ss(-.1,.55,fbm(P,10,4,12)); pit=ss(.3,.05,worley(P,120,3)[0]); rubber=g[1]+g[2]+g[3]+g[4]+g[10]
crack=ridged(P+fbm(P,12,2,8)[:,None]*.03,9,2,33); crk=ss(.9,.985,crack)*g[5]
P=P+N*(rubber*((scr-.5)*.0009+fine*.0004-ss(.93,1,scr)*.001)+g[9]*(ridged(P,40,3,9)-.5)*.003+(g[7]+g[6])*(-pit*.0009+fine*.0003)-crk*.0025)[:,None]; setco(base,P); shade(base)
cur=lap(base,co(base),7); cv=((co(base)-cur)*N).sum(1); cav=ss(0,-.0025,cv); rdg=ss(0,.002,cv)
C_={1:'0b0b0c',2:'3a0b08',3:'5a3c08',4:'242629',5:'8d8570',6:'5c2c14',7:'3a3a3b',8:'cfe9ff',9:'2c1d12',10:'122c16'}
c=sum(srgb(C_[k])*g[k][:,None] for k in g); c=c*(1+.18*fbm(P,60,2,4))[:,None]
c=mix(c,srgb('2a221a'),gr*.62*(1-g[8])*(1-.3*g[5])); c=mix(c,srgb('3f1f0e'),ss(.1,.5,fbm(P,14,4,17))*(g[7]*.8+g[5]*.3)); c=mix(c,srgb('1f5a4a'),ss(.15,.5,fbm(P,20,3,19))*g[6]*.85); c=mix(c,srgb('120d09'),crk); burn=ss(.32,.12,np.linalg.norm(P-HC+V(0,.02,.0),axis=1))*ss(.0,.4,fbm(P,16,3,29))*g[5]; c=mix(c,srgb('15100c'),burn*.8)
c=mix(c,srgb('040404'),cav*.6*(1-g[8])); c=c*(1+rdg*.5)[:,None]; c=mix(c,srgb('cfe9ff'),g[8]); c=np.clip(c,.0006,1)
# light leaks from the head onto the inside of the bell and out of the chest between the bars
ins=ss(.105,.04,np.linalg.norm((P-(HC+V(0,-.02,.03))),axis=1))*(1-g[8])*(N[:,1]<.2); em=np.clip(g[8]+ins*.45,0,1); z=np.zeros(len(P)); setcol(base,"ALB",mix(c,srgb('8fc4ff'),ins*.5))
setcol(base,"DAT",np.stack([np.clip(g[6]+g[7],0,1)*(1-gr*.5),1-cav*.35,em,np.clip(rubber*(.42+.2*rdg-gr*.2)+g[5]*(.74-burn*.4-gr*.2)+(g[6]+g[7])*(.55-gr*.25)+g[9]*.25+g[8]*.5,.05,.95)],1)); log("high",tris(base))
names=list(bones); BL=[(bones[n][0],bones[n][1],{'Chest':.17,'Hips':.13,'Spine':.12,'Head':.13,'Neck':.07}.get(n,.055)) for n in names]; setlab(low,bonelabels(low,BL,[(0,-1,0)]*len(names))); hl=names.index('Head')*2; low.data.materials.append(bpy.data.materials.new("Lineman")); shade(low)
unwrap(low,label=getlab(low),margin=.0025,scale={hl:1.5,hl+1:1.6},minisl=16)
segs=[(n,a,b,{'Hips':.12,'Spine':.1,'Chest':.15,'Neck':.055,'Head':.11}.get(n,.05)) for n,(a,b,p) in bones.items()]
for s,n in((1,'_L'),(-1,'_R')): segs+=[('Chest',V(s*.08,.04,1.85),V(s*.16,.04,1.88),.08),('Hips',V(s*.03,.02,1.2),V(s*.12,.03,1.2),.08)]
for P_,s in FI: segs.append(('Hand_L' if s>0 else 'Hand_R',P_[4],P_[-1],.015))
for P_ in QU: segs+=[('Chest' if P_[0][2]>1.5 else 'Spine',P_[i],P_[i+3],.02) for i in range(0,15,3)]
nm,W=weights(co(low),segs,.016); W=lap(low,W,3); rig=armature(bones); setweights(low,nm,W,rig)
boss.finish("Lineman",low,[base],rig,6,[(400,.35,.0008,'n')],HC+V(0,0,.03),(0,0,1.15),5.6,QUICK)
