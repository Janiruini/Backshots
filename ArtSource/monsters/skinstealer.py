import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mlib import *
reset(); rng=np.random.default_rng(11)
A=np.radians(46); D=V(np.cos(A),0,-np.sin(A))
SH=V(.178,.025,1.665); EL=SH+D*.35+V(0,.02,0); WR=EL+D*.35+V(0,-.045,0); HE=WR+D*.09+V(0,-.01,0)
HP=V(.088,.005,1.06); KN=V(.115,-.03,.575); AN=V(.125,.035,.095); TO=V(.15,-.19,.018)
HC=V(.0,-.075,1.925); HR=(np.radians(4),np.radians(-5),np.radians(3)); HM=eul(HR); h2w=lambda p:HC+HM@np.asarray(p,float)
SPI=spline([V(0,.02,1.03),V(0,.03,1.18),V(0,.03,1.34),V(0,.055,1.52),V(0,.05,1.68),V(0,.0,1.78),V(0,-.035,1.86)],40)
bones={'Hips':(V(0,.02,1.03),V(0,.03,1.18),None),'Spine':(V(0,.03,1.18),V(0,.035,1.38),'Hips'),'Chest':(V(0,.035,1.38),V(0,.05,1.69),'Spine'),'Neck':(V(0,.05,1.69),V(0,-.035,1.84),'Chest'),'Head':(V(0,-.035,1.84),V(0,-.05,2.09),'Neck'),'Jaw':(h2w((0,.0,-.07)),h2w((0,-.07,-.175)),'Head')}
for s,n in((1,'_L'),(-1,'_R')):
    m=V(s,1,1); bones['UpperArm'+n]=(SH*m,EL*m,'Chest');bones['LowerArm'+n]=(EL*m,WR*m,'UpperArm'+n);bones['Hand'+n]=(WR*m,(HE+D*.1)*m,'LowerArm'+n)
    bones['UpperLeg'+n]=(HP*m,KN*m,'Hips');bones['LowerLeg'+n]=(KN*m,AN*m,'UpperLeg'+n);bones['Foot'+n]=(AN*m,TO*m,'LowerLeg'+n)
def fingers(s):
    out=[];m=V(s,1,1)
    for i,(sp,l) in enumerate([(-.033,.2),(-.011,.245),(.012,.235),(.034,.19)]):
        b=HE+V(0,sp,0); d=D+V(0,sp*2.2,0)+V(.03,0,.05*(i%2)); d/=np.linalg.norm(d); n=V(-.7,0,-.7)
        out.append([p*m for p in (b,b+d*l*.36-n*.008,b+d*l*.68+n*.008,b+d*l*.86+n*.026,b+d*l*1.02+n*.055)])
    b=WR+D*.025+V(0,-.022,0); d=D*.7+V(0,-.75,0)+V(-.08,0,-.1); d/=np.linalg.norm(d); out.append([p*m for p in(b,b+d*.06,b+d*.115,b+d*.145+V(-.008,0,-.012),b+d*.175+V(-.02,0,-.03))]); return out
prof=lambda n,*p: np.interp(np.linspace(0,1,n),[q[0] for q in p],[q[1] for q in p])
lo,hi_=(-.96,-.34,-.02),(.96,.26,2.14); vx=.003
U=Vol(lo,hi_,vx); M=5   # ---------------- dark underlayer body (mat 5)
U.curve(SPI,prof(40,(0,.05),(.3,.042),(.6,.05),(.8,.034),(1,.04)),.03,mat=M)
U.ell((0,.03,1.5),(.125,.085,.165),.05,mat=M); U.ell((0,.01,1.23),(.07,.05,.13),.05,mat=M); U.ell((0,.02,1.085),(.095,.058,.06),.05,mat=M); U.ell((0,.0,1.6),(.12,.055,.075),.05,mat=M)
for s in(1,-1):
    m=V(s,1,1)
    U.curve(spline([V(.01,-.045,1.665),V(.09,-.045,1.68),V(.175,.01,1.69)],8)*m,.012,.02,mat=M); U.ell(V(.085,-.03,1.6)*m,(.075,.035,.055),.04,mat=M,rot=(0,s*.3,0)); U.curve([SH*m,V(.11,.03,1.52)*m],[.045,.02],.05,mat=M); U.ell(V(.09,.095,1.56)*m,(.05,.02,.085),.03,mat=M,rot=(0,s*.2,0)); U.curve([V(.03,.06,1.74)*m,V(.17,.04,1.68)*m],[.03,.024],.04,mat=M)
    for i in range(8):
        z=1.63-i*.04;w=.1+.035*np.sin((i+1)/8*2.2); P=spline([V(.02,.1,z+.02),V(w*.9,.075,z),V(w*1.05,.0,z-.03),V(w*.6,-.062-.012*np.sin(i/7*3),z-.06),V(.015+.007*i,-.066,z-.045)],16); U.curve(P*m,.0085,.012,mat=M)
    U.curve(spline([V(.02,-.04,1.15),V(.08,-.055,1.145),V(.115,.0,1.135)],8)*m,.016,.025,mat=M)
    U.curve(np.array([SH,SH*.6+EL*.4+V(0,0,0),EL])*m,[.043,.036,.027],.03,mat=M); U.curve(np.array([EL,EL*.7+WR*.3,WR,HE])*m,[.028,.033,.019,.024],.02,mat=M); U.cap((WR+D*.02)*m,HE*m,.02,.034,.02,mat=M,flat=((.7,0,.7),.55))
    U.curve(np.array([HP+V(.01,.01,.02),HP*.6+KN*.4+V(.012,0,0),KN])*m,[.054,.045,.034],.035,mat=M); U.ell((KN+V(0,-.012,0))*m,(.036,.034,.042),.02,mat=M); U.curve(np.array([KN,KN*.7+AN*.3+V(0,.022,0),AN])*m,[.034,.038,.02],.02,mat=M)
    U.curve([(AN+V(0,.02,-.06))*m,(AN+V(.004,-.09,-.045))*m],[.026,.022],.03,mat=M)
    for j,(dx,L) in enumerate([(-.026,.12),(-.008,.13),(.01,.115),(.026,.1),(.04,.08)]):
        P=spline([AN+V(dx*.5,-.06,-.045),AN+V(dx,-.1,-.05),AN+V(dx*1.3,-.1-L*.55,-.062),AN+V(dx*1.5,-.1-L,-.083)],10)*m; U.curve(P,prof(10,(0,.015),(.45,.0105),(.6,.012),(.8,.008),(1,.002)),.01,mat=M)
    FI=fingers(s)
    for F in FI:
        P=spline([WR*m]+F,30); U.curve(P,prof(30,(0,.011),(.2,.0125),(.4,.0085),(.45,.0105),(.62,.0078),(.67,.0095),(.8,.0065),(.86,.0068),(1,.001)),.007,mat=M)
def hh(vol,c,r,k,op='add',mat=1,rot=(0,0,0)): vol.ell(h2w(c),r,k,op,mat,tuple(Matrix(HM@eul(rot)).to_euler('XYZ')))
hh(U,(0,.012,.055),(.068,.088,.088),.01,mat=M); hh(U,(0,-.03,-.05),(.05,.06,.12),.03,mat=M); hh(U,(0,-.045,-.145),(.036,.043,.045),.02,mat=M)
# ---------------- loose skin: offset + folds
S=Vol(lo,hi_,vx); S.d[:]=U.d-.0085
X=S
def ring(a,b,t,R,r,tilt,s,k=.016,sag=.5,arc=(0,2*np.pi)):
    c=a+(b-a)*t; d=(b-a)/np.linalg.norm(b-a); u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);w=np.cross(d,u); th=np.linspace(*arc,20); g=np.array([0,0,-1.]); g=g-d*(g@d); gl=np.linalg.norm(g); g=g/gl if gl>.25 else V(0,-1,0)
    P=c+(np.cos(th)*R)[:,None]*u+(np.sin(th)*R)[:,None]*w; dn=np.clip(((P-c)@g)/R,0,1); P=P+d*(np.cos(th+tilt)*R*.55)[:,None]+g*(dn*sag*R)[:,None]; P+=np.stack([noise(P*22,1,i+int(t*99)) for i in range(3)],1)*.009; X.curve(P,r*(1+.35*np.sin(th*2+tilt)),k,mat=1)
for s in(1,-1):
    m=V(s,1,1); a,b,c,d=SH*m,EL*m,WR*m,HE*m
    for i in range(5): ring(b,c,[.15,.38,.62,.78,.9][i]+rng.uniform(-.03,.03),.034-.0024*i,rng.uniform(.004,.008),rng.uniform(0,6),s,sag=.55)
    for i in range(4): ring(a,b,.35+i*.17,.038,.008,rng.uniform(0,6),s,sag=.7)
    h,k_,an=HP*m,KN*m,AN*m
    for i in range(3): ring(h,k_,.42+i*.2+rng.uniform(-.05,.05),.046-.004*i,rng.uniform(.004,.009),rng.uniform(0,6),s,sag=.0)
    for i in range(6): ring(k_,an,[.12,.3,.55,.72,.83,.93][i]+rng.uniform(-.03,.03),.041-.0015*i,rng.uniform(.0035,.0095),rng.uniform(0,6),s,sag=0)
    for j in range(5):    # long gravity drapes down the leg
        a0=rng.uniform(0,6.28); o=lambda q,t:(h*(1-t)+k_*t)+V(np.cos(a0+q)*.05,np.sin(a0+q)*.05,0); X.curve(spline([o(0,.15),o(.25,.45),o(.1,.75),o(.5,1.0)],14),prof(14,(0,.003),(.6,.0085),(1,.004)),.014,mat=1)
        o2=lambda q,t:(k_*(1-t)+an*t)+V(np.cos(a0+q)*.036,.012+np.sin(a0+q)*.036,0); X.curve(spline([o2(0,.08),o2(.3,.35),o2(.0,.6)],12),prof(12,(0,.003),(.7,.007),(1,.003)),.012,mat=1)
    ring(k_,an,.97,.04,.012,1,s,sag=0)
    for i in range(3): P=spline([V(.035+.03*i,-.082+.012*i,1.47-.05*i),V(.02+.055*i,-.08+.01*i,1.38-.06*i),V(.005+.05*i,-.066+.012*i,1.31-.035*i)],10)*m; X.curve(P,[.004,.006,.008,.009,.010,.010,.009,.007,.005,.003],.016,mat=1)
def sheet_(a,b,drop,th,amp,sd,k=.012,mat=1):
    """hanging skin sheet between a-b, gravity down, wavy"""
    a=np.array(a,float);b=np.array(b,float);L=np.linalg.norm((b-a)[:2]); e=np.append((b-a)[:2]/L,0); n=V(-e[1],e[0],0); mn=np.minimum(a,b)-V(.05,.05,drop+.04);mx=np.maximum(a,b)+.05
    def fn(x,y,z):
        px=x-a[0];py=y-a[1]; u=(px*e[0]+py*e[1])/L; zt=a[2]+(b[2]-a[2])*np.clip(u,0,1); q=zt-z; rag=noise(np.stack([u.ravel()*4.5,u.ravel()*0+sd,u.ravel()*0],1),1,sd).reshape(u.shape); h=drop*(np.sin(np.clip(u,0,1)*np.pi)**.6)*(1+.5*rag)
        w=px*n[0]+py*n[1]-amp*np.sin(u*13+sd+q*9)*np.clip(q/drop,0,1.2)
        return np.maximum(np.maximum(np.abs(w)-th*(1+.5*np.clip(q/drop,0,1)),(q-h)*.7),np.maximum(-q-.01,np.maximum(-u,u-1)*L))
    X.func(mn,mx,fn,k,mat=mat)
for s in(1,-1):
    m=V(s,1,1); sheet_((SH+D*.03+V(0,.01,-.02))*m,(EL+V(0,.0,-.012))*m,.085,.0042,.012,3+s); sheet_((EL+D*.02+V(0,0,-.01))*m,(WR+V(0,0,-.012))*m,.06 if s>0 else .095,.0038,.01,9+s)
    sheet_(V(.125,.015,1.15)*m,V(.02,-.068,1.12)*m,.13 if s<0 else .09,.0042,.014,15+s,.01)
sheet_(V(.085,.075,1.12),V(-.085,.075,1.12),.17,.0042,.014,21,.01)     # rear skirt of slack skin (goes behind pelvis)
for i in range(4): z=1.215-i*.03; P=spline([V(-.09,-.02,z+.03),V(-.045,-.07-.006*i,z),V(.01,-.082-.008*i,z-.012*(i%2)),V(.055,-.066-.006*i,z+.004),V(.092,-.015,z+.028)],16); X.curve(P,prof(16,(0,.006),(.5,.0135),(1,.006)),.014,mat=1)
for i in range(5): z=1.80-i*.026; w=.043+.006*i; P=spline([V(-w,.012,z+.02),V(-w*.7,-.052+.006*i,z),V(0,-.07+.012*i,z-.02),V(w*.7,-.05+.006*i,z-.002),V(w,.014,z+.02)],14); X.curve(P,.0075,.012,mat=1)
# ---- face
hh(X,(0,.012,.055),(.0765,.097,.097),.01); hh(X,(0,-.032,-.05),(.056,.067,.128),.03); hh(X,(.003,-.05,-.15),(.041,.048,.05),.025)
c=lambda pts,r,k=.012,op='add',mat=1: X.curve([h2w(p) for p in spline(pts,14)],prof(14,(0,r*.45),(.5,r),(1,r*.45)),k,op,mat)
for s in(1,-1):
    dz=.006 if s>0 else -.007
    c([(s*.006,-.082,.04),(s*.032,-.078,.047+dz),(s*.058,-.05,.03+dz)],.0062,.02); c([(s*.022,-.082,-.035),(s*.045,-.068,-.028+dz),(s*.064,-.022,-.008)],.007,.022)
    hh(X,(s*.058,-.055,-.088),(.017,.035,.045),.025,'sub',1,(0,s*.15,0)); hh(X,(s*.075,-.03,.055),(.007,.035,.03),.025,'sub',1)
    hh(X,(s*.031,-.108,.01+dz),(.019,.05,.0215+.003*s),.014,'sub',4,(0,s*-.35,0)); hh(X,(s*.031,-.075,.008+dz),(.02,.03,.024),.006,'sub',4)
    for j in range(3): c([(s*.012,-.09+.002*j,-.018-.009*j+dz),(s*.032,-.084+.004*j,-.029-.012*j+dz),(s*.052,-.064,-.012-.011*j+dz)],.0042,.006)
    c([(s*.014,-.104,-.055),(s*.03,-.094,-.09),(s*.034,-.08,-.14),(s*.028,-.075,-.175)],.0062,.01); c([(s*.05,-.055,-.07),(s*.05,-.052,-.12),(s*.044,-.048,-.175),(s*.034,-.05,-.205)],.0085,.014); c([(s*.06,-.02,-.06),(s*.056,-.01,-.12),(s*.047,-.008,-.18)],.007,.012)
    hh(X,(s*.078,.022,.0),(.008,.02,.032),.01,'add',1,(.2,0,s*.3)); hh(X,(s*.084,.016,.0),(.006,.011,.02),.006,'sub',1)
c([(.0,-.088,.03),(.002,-.102,-.005),(.006,-.11,-.045),(.007,-.102,-.056)],.0065,.016)
for s in(1,-1): hh(X,(.006+s*.0085,-.117,-.056),(.0052,.012,.007),.004,'sub',4); hh(X,(.006+s*.013,-.106,-.05),(.008,.012,.009),.008)
hh(X,(.004,-.1,-.112),(.0215,.06,.034),.009,'sub',4,(0,.12,0)); hh(X,(.004,-.075,-.115),(.024,.035,.036),.004,'sub',4)
th=np.linspace(0,2*np.pi,24); X.curve([h2w((.004+np.cos(t)*.0265,-.0965+.006*abs(np.cos(t))+.01*(np.sin(t)<0)*-np.sin(t),-.112+np.sin(t)*.0385)) for t in th],.0046,.006,mat=1)
# ---- tears / holes exposing the underlayer
H=Vol(lo,hi_,vx)
def tear(pts,r,rg=.35):
    P=spline(pts,26); q=np.stack([np.linspace(0,7,26)+P[0][0]*50,np.zeros(26),np.zeros(26)],1); H.curve(P,np.array(prof(26,(0,.003),(.5,r),(1,.003)))*(1+rg*noise(q,1.3,5)),.004)
tear([V(.014,-.095,1.665),V(-.01,-.092,1.56),V(.018,-.088,1.46),V(-.008,-.075,1.36),V(.012,-.06,1.27)],.047)           # sternum split
tear([V(-.14,-.03,1.5),V(-.13,-.06,1.43),V(-.115,-.06,1.36)],.02); tear([V(.1,.1,1.6),V(.06,.12,1.5),V(.075,.1,1.38)],.026); tear([V(-.02,.12,1.45),V(-.03,.1,1.32),V(-.05,.09,1.22)],.018)
for s in(1,-1):
    m=V(s,1,1); H.ell(EL*m+V(s*.012,-.02*s+.012,.03),(.03,.034,.03),.01); H.ell(KN*m+V(0,-.042,.0),(.026,.022,.04 if s>0 else .025),.01)
    tear(np.array([HP*.75+KN*.25+V(.055,-.02,0),HP*.5+KN*.5+V(.05,-.035,0),HP*.3+KN*.7+V(.03,-.045,0)])*m,.02 if s<0 else .012); tear(np.array([SH*.8+EL*.2+V(0,-.04,.02),SH*.5+EL*.5+V(.01,-.035,.02),SH*.25+EL*.75+V(0,-.03,.02)])*m,.014)
    # torn glove & sock cuffs
    a=HE*m+D*m*.012; H.func(a-V(.3,.16,.3),a+V(.3,.16,.3),lambda x,y,z,a=a,m=m,s=s:-(((x-a[0])*D[0]*s+(z-a[2])*D[2])-.012*np.sin(y*150+s)-.008*np.sin(y*330)),0)
    a=AN*m; H.func(a-V(.12,.32,.12),a+V(.12,.12,.03),lambda x,y,z,a=a:(z-a[2])+.012+.01*np.sin((x-a[0])*90+y*60)+.006*np.sin(x*210-y*120),0)
for i in range(13):    # skin ligaments still bridging the chest split
    z=1.63-i*.027; s_=1 if i%2 else -1; H.curve(spline([V(-.05*s_,-.085,z+.012),V(0,-.09,z-.004),V(.05*s_,-.085,z-.016)],9),prof(9,(0,.006),(.5,.0022),(1,.006)),.004,'sub')
cut=np.maximum(X.d,-H.d); h=np.maximum(.006-np.abs(X.d+H.d),0)/.006; cut=cut+h*h*.0015
F=Vol(lo,hi_,vx); F.d=np.minimum(cut,U.d); isU=U.d<cut-.0004; 
F.m=np.where(isU,5,np.where(X.m==5,1,np.maximum(X.m,1))).astype(np.uint8); lip=np.abs(H.d)
for s in(1,-1): hh(F,(s*.031,-.092,.01+(.006 if s>0 else -.007)),(.017,.055,.0205),.005,'sub',4); hh(F,(s*.030,-.06,.008),(.016,.03,.018),.004,'sub',4)
hh(F,(.004,-.075,-.112),(.0225,.065,.035),.005,'sub',4); hh(F,(.004,-.05,-.113),(.026,.045,.04),.005,'sub',4)
lip   # distance to tear edge
base=F.mesh("base",minfrac=.01); smooth(base,2)
low=dup(base,"low"); P=co(low); w=ss(.24,.17,np.linalg.norm(P-HC,axis=1))
for s in(1,-1): w=np.maximum(w,.75*ss(.3,.2,np.linalg.norm(P-(HE+D*.08)*V(s,1,1),axis=1)))
decimate(low,17300,w)
# teeth: thin crooked needles sitting inside the slack mouth
g=Geo()
for up in(1,-1):
    for i in range(9):
        a=np.radians(-68+17*i+rng.uniform(-4,4)); p=np.array([.004+np.sin(a)*.021,-.062-np.cos(a)*.019,-.112+up*.031]); L=rng.uniform(.011,.02); q=p+V(rng.uniform(-.003,.003),-.002,-up*L); g.tube([h2w(p+V(0,0,up*.006)),h2w((p+q)/2),h2w(q)],[.0031,.0025,.0004],4,(up,0,0,rng.random()),cap=False)
TE=g.obj("teeth"); TC=np.concatenate(g.c); clean(TE)
# ---------------- high detail
modapply(base,'SUBSURF',levels=1); P=co(base);N=nrm(base); m=F.sample(P-N*.001,True); und=(m==5).astype(np.float32); und=lap(base,und,2); pit=lap(base,(m==4).astype(np.float32),2); edge=F.sample(P,arr=lip)
Hx=(P-HC)@HM; face=ss(.21,.15,np.linalg.norm(Hx-V(0,-.02,-.03),axis=1))
f1,f2=worley(P,190,1); pores=ss(.32,.05,f1); wr=ridged(P,(34,34,75),3,5); wr2=ridged(P+fbm(P,20,2,1)[:,None]*.01,(60,60,16),3,8); fine=fbm(P,260,2,6); cre=ridged(P,130,2,31)
sk=(wr-.55)*.0017*(1-.5*face)+(wr2-.5)*.0011+fine*.0004-pores*.0005+(cre-.5)*.0011
fw=face*ss(.05,.075,Hx[:,2])*ss(-.03,-.07,Hx[:,1]); sk+=fw*np.sin(Hx[:,2]*720+fbm(P,45,2,3)*4)*.0009
mus=ridged(P,(75,75,17),3,12); um=(mus-.5)*.0032+fbm(P,60,2,2)*.0012
P=P+N*(sk*(1-und)+um*und+np.exp(-(edge/.004)**2)*(1-und)*.0022)[:,None]
setco(base,P); shade(base); cur=lap(base,co(base),8); cv=((co(base)-cur)*N).sum(1); cav=ss(0,-.0022,cv); rdg=ss(0,.002,cv)
a=srgb('a8957f'); 
c=mix(srgb('a39482'),srgb('7b7064'),ss(-.4,.5,fbm(P,9,4,2))); c=mix(c,srgb('74494a'),ss(.0,.55,fbm(P,11,5,13))*.6); c=mix(c,srgb('62685c'),ss(.05,.55,fbm(P,7,4,23))*.6)
v=ridged(P+fbm(P,14,3,5)[:,None]*.03,26,2,40); c=mix(c,srgb('3f4152'),ss(.8,.96,v)*.6*ss(-.2,.3,fbm(P,5,2,9))); c=mix(c,srgb('4a3830'),cav*.62); c=mix(c,srgb('cbbba4'),rdg*.3); c=c*(1+.16*fbm(P,120,2,4))[:,None]
c=mix(c,srgb('3b2019'),np.exp(-(edge/.011)**2)*(.75+.25*fbm(P,60,2,1))); c=mix(c,srgb('2f271f'),ss(.0,.5,fbm(P,8,5,77)+ss(.5,.0,P[:,2])*.5-.12)*.75*ss(-.3,.3,fbm(P,20,3,3)))
er=np.zeros(len(P)); 
for s in(1,-1): er=np.maximum(er,ss(.05,.024,np.linalg.norm((Hx-V(s*.031,-.095,.008))*V(1,.5,1),axis=1)))
er=np.maximum(er,ss(.05,.028,np.linalg.norm((Hx-V(.004,-.09,-.112))*V(1.1,.5,.85),axis=1))*.8); c=mix(c,srgb('2c1a1a'),er*.85)
blk=mix(srgb('0c090b'),srgb('231417'),mus*.8); c=mix(c,blk,und); c=mix(c,srgb('020202'),pit); c=np.clip(c,.0005,1)
sm=mix(np.full((len(P),1),.0),np.full((len(P),1),1.),und)[:,0]; smo=(.27+.2*er+.12*rdg-.1*cav)*(1-und)+(.74+.14*fbm(P,40,2,7))*und; smo=smo*(1-pit)+.15*pit
z=np.zeros(len(P)); setcol(base,"ALB",c); setcol(base,"DAT",np.stack([z,1-pit*.6-cav*.15,z,smo],1))
# stitches: seams with black thread (high-only tubes)
st=Geo(); from mathutils.bvhtree import BVHTree
bv=BVHTree.FromPolygons([tuple(x) for x in co(base)],[tuple(p.vertices) for p in base.data.polygons])
def stitch(pts,n,dirv,seed):
    P=spline(pts,n*4); Q=[]
    for p in P:
        dv=Vector(dirv(p)); h=bv.ray_cast(Vector(p)+dv*.2,-dv,.4); Q.append((h[0],h[1]) if h[0] else None)
    q=[np.array(a[0])+np.array(a[1])*.0008 for a in Q if a]; 
    if len(q)<6: return
    st.tube(q,.0016,5,(0,0,0,1)); 
    for i in range(0,len(q)-2,3):
        t=q[i+1]-q[i]; nn=np.array(Q[i][1]) if Q[i] else V(0,-1,0); b=np.cross(t,nn); b/=np.linalg.norm(b)+1e-9; L=rng.uniform(.006,.011); sl=t/np.linalg.norm(t)*rng.uniform(-.004,.004); st.tube([q[i]-b*L-nn*.002+sl,q[i]-b*L*.6+nn*.0012,q[i]+nn*.0022,q[i]+b*L*.6+nn*.0012,q[i]+b*L-nn*.002-sl],.0011,5,(0,0,0,0))
fr=lambda p:(0,-1,0); bk=lambda p:(0,1,0)
stitch([h2w((.012,-.1,.06)),h2w((.02,-.05,.14)),h2w((.028,.03,.16))],16,lambda p:tuple((p-(HC+V(0,.02,-.02)))/np.linalg.norm(p-(HC+V(0,.02,-.02)))),1)
stitch([h2w((-.036,-.1,-.1)),h2w((-.062,-.06,-.07)),h2w((-.075,-.01,-.03))],13,lambda p:(-.6,-.8,0),2)
for s in(1,-1):
    m=V(s,1,1); stitch(np.array([V(.04,0,1.665),V(.1,0,1.64),V(.155,0,1.6)])*m,14,fr,3); stitch(np.array([V(.13,0,1.6),V(.12,0,1.45),V(.08,0,1.3),V(.09,0,1.18)])*m,34,fr,4); stitch(np.array([V(.075,0,.95),V(.09,0,.8),V(.1,0,.66)])*m,26,fr,5); stitch(np.array([V(.11,0,.5),V(.115,0,.35),V(.12,0,.2)])*m,26,fr,6)
    stitch(np.array([SH+D*.08,EL-D*.05])*m,22,fr,7); stitch(np.array([EL+D*.06,WR-D*.03])*m,24,fr,8); stitch(np.array([V(.02,0,1.68),V(.03,0,1.5),V(.02,0,1.25)])*m,36,bk,9)
STO=st.obj("st"); shade(STO); k=np.concatenate(st.c); setcol(STO,"ALB",mix(srgb('17110f'),srgb('2a1511'),k[:,3])); z=np.zeros(len(k)); setcol(STO,"DAT",np.stack([z,z+1,z,z+.35],1))
TH=dup(TE,"teethhi"); shade(TH); q=(co(TH)-HC)@HM; t=ss(.012,.03,np.abs(q[:,2]+.112)); setcol(TH,"ALB",mix(srgb('8c8066'),srgb('2c1b12'),t)); z=np.zeros(len(q)); setcol(TH,"DAT",np.stack([z,z+.9,z,z+.6],1))
log("high",tris(base))
# ---------------- uv, rig, bake
BL=[(bones[n][0],bones[n][1],{'Chest':.13,'Hips':.1,'Spine':.08,'Head':.08,'Neck':.045}.get(n,.035)) for n in bones if n!='Jaw']; fd=[]
for n in bones:
    if n=='Jaw': continue
    fd.append((0,-1,0) if n!='Head' else (0,-1,-.15))
L=bonelabels(low,BL,fd); setlab(low,L); nm=[n for n in bones if n!='Jaw']; hl=nm.index('Head')*2
low=join([low,TE],"SkinStealer"); clean(low); shade(low); q=(co(low)-HC)@HM; 
unwrap(low,label=getlab(low),margin=.003,scale={hl+1:1.75,hl:1.0},minisl=20)
segs=[]
for n,(a,b,p) in bones.items():
    if n=='Jaw': continue
    segs.append((n,a,b,{'Hips':.1,'Spine':.075,'Chest':.115,'Neck':.045,'Head':.08}.get(n,.035)))
for s,n in((1,'_L'),(-1,'_R')):
    m=V(s,1,1); segs+=[('Chest',V(s*.06,.03,1.6),V(s*.11,.03,1.6),.075),('Hips',V(s*.02,.01,1.08),V(s*.07,.01,1.1),.07),('Head',h2w((0,-.03,-.16)),h2w((0,-.04,.06)),.055)]
    for f in fingers(s): segs.append(('Hand'+n,f[0],f[-1],.012))
names,W=weights(co(low),segs,.02); W=lap(low,W,5); names=names+['Jaw']; P=co(low); q=(P-HC)@HM
j=ss(-.105,-.135,q[:,2]+.35*(q[:,1]+.09))*ss(.0,-.03,q[:,1])*ss(.075,.055,np.abs(q[:,0])); hd=W[:,names.index('Head')]+W[:,names.index('Neck')]*ss(-.2,-.15,q[:,2])
teeth=np.zeros(len(P),bool); nt=len(TC); 
isl=islands(len(P),edges(low)); cn=np.bincount(isl); teeth=cn[isl]<20; j=np.where(teeth,(q[:,2]<-.112).astype(float),j); 
lowt=teeth&(np.array([q[isl==i,2].mean() for i in range(isl.max()+1)])[isl]<-.112); j=np.where(teeth,lowt.astype(float),j); hd=np.where(teeth,1,hd)
W=np.concatenate([W*(1-(j*hd))[:,None],(j*hd)[:,None]],1); 
if teeth.any(): W[teeth]=0; W[teeth&lowt,-1]=1; W[teeth&~lowt,names.index('Head')]=1
rig=armature(bones); low.data.materials.append(bpy.data.materials.new("SkinStealer")); setweights(low,names,W,rig)
bake(low,[base,STO,TH],"SkinStealer",2048,extrude=.006,maxdist=.02,bump=[(900,.25,.0006,'n')],ao_dist=.16)
for o in(base,STO,TH): bpy.data.objects.remove(o)
gamemat("SkinStealer"); export("SkinStealer",low,rig); verify("SkinStealer"); savetmp("SkinStealer")
