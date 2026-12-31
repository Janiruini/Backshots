"""The Beast of Level 5: a two and a half metre hotelier in a rotten tailcoat with the head of a dark blue octopus.
   -- quick   small bake into the temp folder; without it the game files are written"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import boss; from mlib import *
QUICK=boss.setup("Beast"); reset(); rng=np.random.default_rng(5)
A=np.radians(52); D=V(np.cos(A),0,-np.sin(A))
SH=V(.235,.03,1.98); EL=SH+D*.44+V(0,.02,0); WR=EL+D*.43+V(0,-.05,0); HE=WR+D*.1+V(0,-.01,0)
HP=V(.105,.005,1.22); KN=V(.125,-.03,.66); AN=V(.135,.035,.11); TO=V(.155,-.2,.03)
HC=V(0,-.05,2.3)
SPI=spline([V(0,.02,1.2),V(0,.03,1.4),V(0,.03,1.6),V(0,.05,1.82),V(0,.04,2.0),V(0,.0,2.1),V(0,-.02,2.2)],40)
bones={'Hips':(V(0,.02,1.2),V(0,.03,1.4),None),'Spine':(V(0,.03,1.4),V(0,.035,1.62),'Hips'),'Chest':(V(0,.035,1.62),V(0,.045,2.0),'Spine'),'Neck':(V(0,.045,2.0),V(0,-.01,2.17),'Chest'),'Head':(V(0,-.01,2.17),V(0,.05,2.6),'Neck')}
for s,n in((1,'_L'),(-1,'_R')):
    m=V(s,1,1); bones['UpperArm'+n]=(SH*m,EL*m,'Chest');bones['LowerArm'+n]=(EL*m,WR*m,'UpperArm'+n);bones['Hand'+n]=(WR*m,(HE+D*.1)*m,'LowerArm'+n)
    bones['UpperLeg'+n]=(HP*m,KN*m,'Hips');bones['LowerLeg'+n]=(KN*m,AN*m,'UpperLeg'+n);bones['Foot'+n]=(AN*m,TO*m,'LowerLeg'+n)
prof=boss.prof
# ---- eight tentacles hang from the mouth like a beard; each one gets three bones
TEN=[]
for i,(x,y,l,o) in enumerate([(-.105,-.06,.62,-.16),(-.075,-.115,.74,-.07),(-.035,-.14,.6,-.02),(.012,-.15,.82,.02),(.05,-.135,.64,.05),(.085,-.1,.76,.1),(.112,-.05,.58,.17),(-.12,.0,.5,-.2),(.125,.01,.52,.2)]):
    a=V(x,y-.02,2.225); c=[a+V(0,.04,.05),a,V(x*1.35+o*.25,y-.085,2.225-l*.28),V(x*1.2+o*.6,y-.105,2.225-l*.58),V(x*1.1+o*1.05,y-.09+.02*(i%3),2.225-l*.84),V(x+o*1.25+(-.05 if i%2 else .05),y-.13,2.225-l)]
    P=spline(c,44); TEN.append((P,.037 if l>.6 else .031))
    k=[P[4],P[17],P[30],P[43]]
    for j in range(3): bones['Tent%d_%d'%(i,j+1)]=(k[j],k[j+1],'Head' if j==0 else 'Tent%d_%d'%(i,j))
# ------------------------------------------------ volume      1 cloth  2 shirt  3 octopus skin  4 eye  5 shoe  6 brass
vx=.0052 if QUICK else .0036; U=Vol((-1.05,-.42,-.02),(1.05,.36,2.72),vx)
U.curve(SPI,prof(40,(0,.09),(.5,.085),(.85,.08),(1,.07)),.04,mat=1)
U.ell((0,.03,1.83),(.185,.125,.22),.07,mat=1); U.ell((0,.02,1.5),(.125,.095,.18),.08,mat=1); U.ell((0,.02,1.26),(.145,.1,.12),.07,mat=1)
for s in(1,-1):
    m=V(s,1,1)
    U.curve(np.array([V(.05,.04,2.03),V(.15,.035,2.03),SH+V(.005,0,-.005)])*m,[.06,.07,.075],.05,mat=1)
    U.curve(np.array([SH,SH*.55+EL*.45,EL])*m,[.072,.058,.05],.03,mat=1); U.curve(np.array([EL,EL*.6+WR*.4,WR+D*-.012])*m,[.05,.047,.046],.02,mat=1); U.cap((WR-D*.05)*m,(WR-D*.012)*m,.053,.054,.004,mat=1)
    U.cap((WR-D*.03)*m,(WR+D*.012)*m,.04,.041,.002,mat=2)
    U.curve(np.array([HP+V(-.005,.01,.03),HP*.5+KN*.5,KN])*m,[.092,.075,.062],.04,mat=1); U.curve(np.array([KN,KN*.5+AN*.5+V(0,.015,0),AN+V(0,.0,.0)])*m,[.062,.06,.066],.02,mat=1)
    U.curve(np.array([AN+V(0,.05,-.055),AN+V(.005,-.08,-.055),TO+V(.004,-.03,.02)])*m,[.045,.047,.04],.03,mat=5)
    for i in range(7): t=.12+i*.12; c=(SH*(1-t)+EL*t)*m; boss.ring(U,c,D*m,.062-.012*t,.007,.014,1,rng)
    for i in range(6): t=.1+i*.14; c=(EL*(1-t)+WR*t)*m; boss.ring(U,c,D*m,.05,.006,.012,1,rng)
    for i in range(7): t=.15+i*.13; c=(KN*(1-t)+AN*t)*m; boss.ring(U,c,V(0,0,-1),.06,.008,.016,1,rng)
# tailcoat: open front, long tails; a shell around the pelvis cut away in front
def coat(x,y,z):
    q=np.clip((1.48-z)/.78,0,1); rx=.136+.114*q; ry=.106+.069*q; cx=0; cy=.02+.03*q
    an=np.arctan2(x-cx,(y-cy)); r=np.sqrt(((x-cx)/rx)**2+((y-cy)/ry)**2); d=(r-1)*ry; d=d-.012*q*np.sin(an*9+z*5)-.006*np.sin(an*21+2)
    sh=np.abs(d)-.0085; front=(np.abs(an)-(2.5-1.35*q**.6))*ry; slit=.012*q-np.abs(x)*1.0+(q<.35)*-.1
    hem=(.74+.05*np.sin(an*4)+.03*np.sin(an*17+1)+.03*np.sin(an*31))-z
    return np.maximum(np.maximum(np.maximum(sh,front),slit),np.maximum(hem*.7,(z-1.5)))
U.func((-.32,-.24,.62),(.32,.3,1.52),coat,.02,mat=1)
# shirt front, waistcoat, lapels, bow tie, buttons
def shirt(x,y,z):
    w=.075*np.clip((z-1.5)/.5,0.05,1); return np.maximum(np.maximum(np.abs(x)-w,y),np.maximum(1.5-z,z-2.08))
U.m[:]=np.where((U.m==1)&boss.region(U,shirt),2,U.m)
for s in(1,-1):
    m=V(s,1,1); f=lambda x,z:-.1-.028*np.sin(np.clip((z-1.45)/.55,0,1)*np.pi)+.35*x*x*1.6
    P=spline([V(.055,f(.055,2.06)+.02,2.075),V(.1,f(.1,1.95)-.006,1.95),V(.088,f(.088,1.8)-.012,1.8),V(.035,f(.035,1.56)-.008,1.56)],22)*m; U.curve(P,prof(22,(0,.02),(.25,.034),(.6,.028),(1,.008)),.006,mat=1,flat=((0,1,0),.32))
    U.ell((s*.036,-.112,2.055),(.034,.013,.021),.004,mat=1)
    U.cap((s*.055,-.02,2.06),(s*.03,-.085,2.075),.019,.017,.004,mat=2)
U.ell((0,-.118,2.055),(.011,.012,.012),.002,mat=1)
for z in(1.92,1.82,1.72,1.62): U.ell((0,-.128+.0*(z),z),(.009,.012,.009),.0,mat=6)
for s in(1,-1):
    for z in(1.62,1.54): U.ell((s*.085,-.098,z),(.011,.012,.011),.0,mat=6)
U.curve(spline([V(.03,-.135,1.63),V(.055,-.135,1.585),V(.1,-.115,1.6)],12),.0032,.0,mat=6)      # watch chain

# hands: four long fingers with sucker pads, dark skin
FI=[]
for s in(1,-1):
    m=V(s,1,1); U.cap((WR-D*.01)*m,(HE+D*.015)*m,.028,.043,.016,mat=3,flat=((.7,0,.7),.6))
    for i,(sp,l) in enumerate([(-.042,.2),(-.015,.25),(.014,.24),(.042,.19)]):
        b=HE+V(0,sp,0); d=D+V(0,sp*2.4,0)+V(.03,0,.04*(i%2)); d/=np.linalg.norm(d); n=V(-.75,0,-.6)
        P=spline([p*m for p in(WR+V(0,sp*.4,0),b,b+d*l*.36-n*.006,b+d*l*.68+n*.01,b+d*l*1.0+n*.05)],24); U.curve(P,prof(24,(0,.016),(.3,.0185),(.5,.0135),(.55,.0155),(.78,.0115),(1,.003)),.009,mat=3); FI.append((P,s))
    d=D*.65+V(0,-.8,0); d/=np.linalg.norm(d); b=WR+D*.03+V(0,-.024,0); P=spline([p*m for p in(b,b+d*.07,b+d*.13,b+d*.18+V(-.02,0,-.03))],16); U.curve(P,prof(16,(0,.017),(.5,.0145),(1,.003)),.01,mat=3); FI.append((P,s))
# octopus head: a bulbous mantle leaning back, brow ridges, bulging eyes
M=3; U.ell((0,.075,2.47),(.158,.2,.2),.02,mat=M,rot=(np.radians(-24),0,0)); U.ell((0,.16,2.53),(.13,.16,.14),.06,mat=M); U.ell((0,-.035,2.31),(.125,.12,.125),.06,mat=M); U.ell((0,.0,2.19),(.1,.09,.09),.05,mat=M)
for s in(1,-1):
    m=V(s,1,1); U.ell(V(.098,-.075,2.345)*m,(.058,.058,.052),.035,mat=M); U.curve(spline([V(.03,-.135,2.395),V(.09,-.15,2.41),V(.15,-.075,2.375)],10)*m,prof(10,(0,.012),(.5,.023),(1,.012)),.018,mat=M)
    U.curve(spline([V(.05,-.145,2.285),V(.105,-.135,2.285),V(.15,-.06,2.305)],10)*m,.013,.016,mat=M)
    U.ell(V(.106,-.112,2.342)*m,(.032,.034,.03),.002,mat=4)
    U.curve(spline([V(.13,.02,2.3),V(.155,.05,2.24),V(.12,.06,2.17)],10)*m,.024,.03,mat=M)          # gill fold
for i in range(16):  # folds of the slack mantle
    a=rng.uniform(-.8,.8); z=rng.uniform(2.40,2.52); P=[]
    for t in np.linspace(-1,1,12): an=a+t*.35; P.append(V(np.sin(an)*.158,.09+.0*np.cos(an)+np.cos(an)*.17,z-.05*t*t+.02*t))
    U.curve(P,prof(12,(0,.003),(.5,.009),(1,.003)),.014,mat=M)
for P,r in TEN: U.curve(P,prof(44,(0,r*1.15),(.35,r*.85),(.7,r*.5),(1,r*.14)),.014,mat=M)
base=U.mesh("base",minfrac=.003); mt0=U; smooth(base,2)
low=dup(base,"low"); P=co(low); w=ss(.42,.3,np.linalg.norm(P-HC,axis=1))*.9
for s in(1,-1): w=np.maximum(w,.6*ss(.32,.22,np.linalg.norm(P-(HE+D*.08)*V(s,1,1),axis=1)))
decimate(low,19000,w)
# ------------------------------------------------ high detail + colour
if not QUICK: modapply(base,'SUBSURF',levels=1)
P=co(base);N=nrm(base); m=U.sample(P-N*.0015,True); F_=lambda k: lap(base,(m==k).astype(np.float32),2)
oc,ey,sht,sho,bra=F_(3),F_(4),F_(2),F_(5),F_(6); cl=np.clip(1-oc-ey-sht-sho-bra,0,1)
f1,_=worley(P,95,1); wart=ss(.42,.1,f1); fine=fbm(P,240,2,6); wr=ridged(P,(40,40,60),3,5); weave=np.sin(P[:,2]*2600+P[:,0]*900)*np.sin(P[:,0]*2600)
fold=ridged(P+fbm(P,5,2,2)[:,None]*.05,(9,9,4),3,8)
# suckers along the inside (rear) of every tentacle and finger
suck=np.zeros(len(P)); rim=np.zeros(len(P))
for (Q,r0) in [(q,r) for q,r in TEN]:
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]); n_=int(L[-1]/.024)
    for i in range(3,n_):
        l=i*.024; c=np.array([np.interp(l,L,Q[:,k]) for k in range(3)]); rr=np.interp(l/L[-1],[0,.35,.7,1],[r0*1.15,r0*.85,r0*.5,r0*.14]); sg=1 if i%2 else -1
        for bk in(-1,1): q=c+V(sg*rr*.55,bk*rr*.8,0); d=np.linalg.norm(P-q,axis=1)/(rr*.42+.0015); suck=np.maximum(suck,ss(.75,.35,d)); rim=np.maximum(rim,np.exp(-((d-.9)/.22)**2))
P=P+N*(oc*(wart*.0026+(wr-.5)*.0018+fine*.0004+rim*.0028-suck*.003)+cl*(weave*.00018+(fold-.5)*.004+fine*.0003)+sht*((fold-.5)*.003))[:,None]; setco(base,P); shade(base)
cur=lap(base,co(base),8); cv=((co(base)-cur)*N).sum(1); cav=ss(0,-.003,cv); rdg=ss(0,.0025,cv)
c=mix(srgb('16243f'),srgb('0c1428'),ss(-.4,.5,fbm(P,9,4,2))); c=mix(c,srgb('2c3f63'),ss(.1,.6,fbm(P,14,4,9))*.7); c=mix(c,srgb('4a3a6b'),ss(.2,.6,fbm(P,6,3,14))*.6); c=mix(c,srgb('5d6c8c'),wart*.35); c=mix(c,srgb('8f86a0'),rim*.8); c=mix(c,srgb('2b2036'),suck*.8); c=mix(c,srgb('050812'),cav*.7); c=mix(c,srgb('5a7296'),rdg*.25)
k=mix(srgb('17151a'),srgb('0b0a0d'),ss(-.4,.4,fbm(P,12,4,31))); k=mix(k,srgb('3a3328'),ss(.05,.5,fbm(P,5,4,33)+ss(.95,.55,P[:,2])*.4-.1)*.55); k=mix(k,srgb('272a22'),ss(.2,.6,fbm(P,18,4,35))*.5); k=k*(1+.25*weave*.5)[:,None]; k=mix(k,srgb('45404a'),rdg*.3)
sh=mix(srgb('9c9076'),srgb('5e5138'),ss(-.2,.5,fbm(P,11,4,41))); sh=mix(sh,srgb('2a1a14'),ss(.15,.6,fbm(P,7,4,44)+ss(1.9,2.1,P[:,2])*.35)*.8)
c=c*.72*oc[:,None]+k*cl[:,None]+sh*sht[:,None]+srgb('0c0a09')*sho[:,None]+srgb('8a6424')*bra[:,None]
# violet eye with a horizontal octopus pupil
em=np.zeros(len(P))
for s in(1,-1):
    e=V(s*.106,-.112,2.342); q=(P-e)/.033; w=(ey>.4)&(np.linalg.norm(q,axis=1)<1.5); dirv=V(s*.45,-.89,0); u=np.cross([0,0,1.],dirv); u/=np.linalg.norm(u); x=q@u; y=q[:,2]; r=np.hypot(x,y); an=np.arctan2(y,x)
    iris=mix(srgb('d9a0ff'),srgb('5a12c8'),ss(.15,.8,r)); iris=mix(iris,srgb('f4dcff'),np.clip(noise(np.stack([np.cos(an)*6,np.sin(an)*6,r*2+s],1),1.4,3),0,1)*.6); pu=ss(.05,-.02,np.maximum(np.abs(x)-.7,np.abs(y)-.2-.08*np.abs(x))); iris=mix(iris,srgb('020104'),pu); ed=ss(1.02,.85,r)
    c[w]=mix(srgb('08060c'),iris,ed)[w]; em[w]=(ed*(1-pu)*.95)[w]
c=np.clip(c,.0005,1); z=np.zeros(len(P)); setcol(base,"ALB",c)
setcol(base,"DAT",np.stack([bra*.9,1-cav*.2-suck*.4,em,np.clip(oc*(.62+.14*fbm(P,40,2,7)-.15*cav)+ey*.9+cl*(.16+.1*rdg)+sht*.2+sho*.62+bra*.6,.03,.95)],1)); log("high",tris(base))
# ------------------------------------------------ uv, rig, bake
names=list(bones); BL=[(bones[n][0],bones[n][1],{'Chest':.17,'Hips':.13,'Spine':.12,'Head':.16,'Neck':.06}.get(n,.03 if n.startswith('Tent') else .055)) for n in names]; fd=[(1,0,0) if n.startswith('Tent') else (0,-1,0) for n in names]
setlab(low,bonelabels(low,BL,fd)); hl=names.index('Head')*2; low.data.materials.append(bpy.data.materials.new("Beast")); shade(low)
unwrap(low,label=getlab(low),margin=.0028,scale={hl:1.7,hl+1:1.0},minisl=20)
segs=[(n,a,b,{'Hips':.12,'Spine':.105,'Chest':.15,'Neck':.06,'Head':.13}.get(n,.03 if n.startswith('Tent') else .055)) for n,(a,b,p) in bones.items()]
for s,n in((1,'_L'),(-1,'_R')):
    m=V(s,1,1); segs+=[('Chest',V(s*.08,.03,1.92),V(s*.14,.03,1.95),.09),('Hips',V(s*.02,.01,1.27),V(s*.09,.02,1.28),.08),('Hips',V(s*.1,.12,1.2),V(s*.12,.17,.85),.07),('Head',V(s*.1,-.09,2.34),V(s*.05,.1,2.5),.1)]
for P,s in FI: segs.append(('Hand_L' if s>0 else 'Hand_R',P[4],P[-1],.015))
nm,W=weights(co(low),segs,.02); P=co(low); W=lap(low,W,4)
# the beard may only follow the head and its own bones, the skull never follows a tentacle
ten=np.array([n.startswith('Tent') for n in nm]); hd=nm.index('Head'); dT=np.min([seg_dist(P,q[i],q[i+1])[0] for q,_ in TEN for i in range(3,43)],0); isT=(dT<.05)&(P[:,2]<2.2)&(P[:,1]<-.03+.06*(np.abs(P[:,0])>.1))
W[isT]=np.where(ten|(np.arange(len(nm))==hd),W[isT],0); W[isT]+=1e-6*ten; top=ss(2.24,2.19,P[:,2]); W[:,ten]*=top[:,None]; none=W.sum(1)<1e-4; W[none,hd]=1; W/=W.sum(1,keepdims=True)
rig=armature(bones); setweights(low,nm,W,rig)
boss.finish("Beast",low,[base],rig,2.6,[(700,.25,.0008,'n')],(0,-.08,2.27),(0,0,1.32),6.0,QUICK)
