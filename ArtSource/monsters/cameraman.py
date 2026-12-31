"""The cameramen of Level 4 (The Video Shoot): crew in black, headset and cap, and where a face should be there is a lens.
   The shoulder camera is a prop of its own (env/props_studio.py ShoulderCam).   -- quick = preview bake"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import boss; from mlib import *
QUICK=boss.setup("Cameraman"); reset(); rng=np.random.default_rng(44); prof=boss.prof; ring=boss.ring
A=np.radians(50); D=V(np.cos(A),0,-np.sin(A))
SH=V(.185,.03,1.44); EL=SH+D*.29+V(0,.02,0); WR=EL+D*.26+V(0,-.03,0); HE=WR+D*.085
HP=V(.092,.01,.93); KN=V(.108,-.02,.5); AN=V(.115,.035,.09); TO=V(.13,-.16,.03)
HC=V(0,-.015,1.68)
SPI=spline([V(0,.02,.9),V(0,.02,1.05),V(0,.03,1.2),V(0,.04,1.36),V(0,.035,1.48),V(0,.01,1.56),V(0,-.005,1.63)],40)
bones={'Hips':(V(0,.02,.92),V(0,.02,1.06),None),'Spine':(V(0,.02,1.06),V(0,.035,1.23),'Hips'),'Chest':(V(0,.035,1.23),V(0,.035,1.5),'Spine'),'Neck':(V(0,.035,1.5),V(0,.0,1.59),'Chest'),'Head':(V(0,.0,1.59),V(0,-.015,1.82),'Neck')}
for s,n in((1,'_L'),(-1,'_R')):
    m=V(s,1,1); bones['UpperArm'+n]=(SH*m,EL*m,'Chest');bones['LowerArm'+n]=(EL*m,WR*m,'UpperArm'+n);bones['Hand'+n]=(WR*m,(HE+D*.08)*m,'LowerArm'+n)
    bones['UpperLeg'+n]=(HP*m,KN*m,'Hips');bones['LowerLeg'+n]=(KN*m,AN*m,'UpperLeg'+n);bones['Foot'+n]=(AN*m,TO*m,'LowerLeg'+n)
# 1 skin 2 black hoodie 3 cargo trousers 4 boots/rubber 5 plastic 6 pass 7 lanyard 8 glass 9 red light 10 tape
X=Vol((-.8,-.36,-.02),(.8,.34,1.92),.0046 if QUICK else .003)
X.curve(SPI,prof(40,(0,.12),(.3,.105),(.55,.12),(.75,.115),(.88,.055),(1,.05)),.04,mat=2,flat=((0,1,0),.82))
X.ell((0,.01,1.33),(.165,.115,.15),.05,mat=2); X.ell((0,.03,.98),(.155,.115,.09),.05,mat=3); X.ell((0,-.035,1.12),(.125,.085,.10),.05,mat=2)
th=np.linspace(0,2*np.pi,40); X.curve(np.stack([np.cos(th)*.150,.02+np.sin(th)*.118,1.0+.008*np.sin(th*3)],1),.017,.012,mat=2); X.curve(np.stack([np.cos(th)*.158,.022+np.sin(th)*.126,.965+0*th],1),.015,.004,mat=4,flat=((0,0,1),1.7))
for s in(1,-1):
    m=V(s,1,1)
    X.curve(spline([V(.03,.04,1.5),V(.11,.035,1.48),SH],10)*m,prof(10,(0,.055),(1,.066)),.04,mat=2)
    X.curve(spline([SH,(SH+EL)/2,EL],14)*m,prof(14,(0,.068),(.5,.055),(1,.048)),.03,mat=2); X.curve(spline([EL,(EL+WR)/2,WR-D*.015],14)*m,prof(14,(0,.05),(.4,.05),(1,.034)),.02,mat=2)
    for i in range(4): ring(X,((EL-D*.05)*(1-i*.3)+(EL+D*.10)*i*.3)*m,D*m,.047,.007,.014,2,rng)
    for i in range(3): ring(X,(WR-D*(.03+i*.04))*m,D*m,.036+.004*i,.007,.012,2,rng)
    for i in range(3): ring(X,(SH+D*(.07+i*.06))*m,D*m,.059-.003*i,.006,.014,2,rng)
    X.curve(spline([HP+V(0,0,.05),HP,(HP+KN)/2,KN],16)*m,prof(16,(0,.09),(.3,.092),(.7,.074),(1,.064)),.03,mat=3); X.curve(spline([KN,(KN+AN)/2+V(0,.02,0),AN+V(0,0,.03)],14)*m,prof(14,(0,.064),(.4,.066),(1,.056)),.02,mat=3)
    for i in range(6): t=i/5; ring(X,((KN+V(0,0,.04))*(1-t)+(AN+V(0,0,.07))*t)*m,(0,0,-1),.058-.004*t+(.006 if i>3 else 0),.008,.014,3,rng)
    X.func(np.minimum(V(.13,-.09,.56)*m,V(.24,.1,.76)*m),np.maximum(V(.13,-.09,.56)*m,V(.24,.1,.76)*m),lambda x,y,z,s=s:np.maximum(np.maximum(np.abs(x-s*.175)-.022,np.abs(y-.005)-.062),np.abs(z-.66)-.075)-.006,.01,mat=3)   # cargo pocket
    X.func(np.minimum(V(.13,-.09,.68)*m,V(.24,.1,.78)*m),np.maximum(V(.13,-.09,.68)*m,V(.24,.1,.78)*m),lambda x,y,z,s=s:np.maximum(np.maximum(np.abs(x-s*.178)-.024,np.abs(y-.005)-.066),np.abs(z-.725)-.018)-.004,.003,mat=3)
    X.curve(np.array([AN+V(0,.01,.05),AN+V(0,.015,-.02),AN+V(0,.03,-.045)])*m,[.056,.052,.046],.018,mat=4); X.curve(np.array([AN+V(0,.015,-.035),AN+V(.005,-.09,-.035),TO+V(.003,0,.02)])*m,[.048,.05,.046],.022,mat=4)
    X.func(np.array([min(s*.05,s*.2),-.24,-.02]),np.array([max(s*.05,s*.2),.13,.02]),lambda x,y,z,s=s:np.maximum(np.sqrt(((x-s*.123)/.057)**2+((y+.05)/.155)**2)*.055-.055,np.abs(z-.010)-.012),.002,mat=4)
    # hands: black fingerless grip gloves
    X.cap(WR*m,HE*m,.028,.040,.012,mat=4,flat=((.7,0,.7),.6)); X.cap((WR-D*.02)*m,(WR+D*.005)*m,.027,.027,.004,mat=1)
FI=[]
for s in(1,-1):
    m=V(s,1,1)
    for i,(sp,l) in enumerate([(-.030,.075),(-.010,.088),(.011,.083),(.031,.066)]):
        b=HE+V(0,sp,0); d=D+V(0,sp*1.5,0); d/=np.linalg.norm(d); n=V(-.75,0,-.6); P=spline([p*m for p in(b-d*.01,b+d*l*.45+n*.003,b+d*l*.8+n*.012,b+d*l+n*.022)],14)
        X.curve(P[:8],prof(8,(0,.0125),(1,.0112)),.004,mat=4); X.curve(P[7:],prof(7,(0,.0095),(.8,.0085),(1,.0065)),.002,mat=1); FI.append((P,s))
    b=WR+D*.03+V(0,-.026,0); d=D*.75+V(0,-.65,0); d/=np.linalg.norm(d); P=spline([p*m for p in(b,b+d*.035,b+d*.065+D*.006,b+d*.088+D*.018)],12); X.curve(P[:7],.0135,.005,mat=4); X.curve(P[6:],prof(6,(0,.011),(1,.0075)),.002,mat=1); FI.append((P,s))
# hoodie: hood lying on the back, collar, pocket, a roll of tape and a radio on the belt
X.curve(spline([V(.095,-.045,1.485),V(.125,.05,1.52),V(.09,.13,1.5),V(0,.16,1.47),V(-.09,.13,1.5),V(-.125,.05,1.52),V(-.095,-.045,1.485)],30),prof(30,(0,.018),(.5,.042),(1,.018)),.03,mat=2)
X.func((-.14,-.16,1.0),(.14,-.02,1.2),lambda x,y,z:np.maximum(np.maximum(np.abs(x)-(.10-.25*np.clip(z-1.09,0,1)),np.abs(z-1.09)-.055),np.abs(y+.108+.55*x*x)-.012),.012,mat=2)
def tape(x,y,z): u=x-.175;w=z-.90; r=np.sqrt((y-.05)**2+w*w); return np.maximum(np.maximum(r-.05,.030-r),np.abs(u)-.020)
X.func((.13,-.02,.83),(.22,.12,.97),tape,.002,mat=10); X.cap((.165,.05,.955),(.175,.05,.925),.008,mat=4)
X.func((-.24,-.04,.86),(-.13,.09,1.06),lambda x,y,z:np.maximum(np.maximum(np.abs(x+.185)-.018,np.abs(y-.02)-.028),np.abs(z-.945)-.06)-.004,.002,mat=5); X.cap((-.187,.034,1.0),(-.19,.036,1.10),.0055,.004,.001,mat=5)
# lanyard and crew pass
for s in(1,-1): X.curve(spline([V(s*.07,-.035,1.49),V(s*.075,-.105,1.42),V(s*.045,-.135,1.32),V(0,-.142,1.235)],18),.0055,.002,mat=7,flat=((1,0,0),1.5))
X.func((-.06,-.18,1.10),(.06,-.10,1.25),lambda x,y,z:np.maximum(np.maximum(np.abs(x-.004)-.036,np.abs(z-1.178)-.05),np.abs(y+.143)-.0045)-.002,.0015,mat=6)
# head: an even egg of skin with a lens barrel sunk into it
X.curve([V(0,.012,1.53),V(0,.0,1.62)],[.052,.05],.02,mat=1); X.ell(HC+V(0,.012,.02),(.074,.093,.098),.0,mat=1); X.ell(HC+V(0,-.022,-.055),(.052,.062,.058),.05,mat=1)
for s in(1,-1): X.ell(HC+V(s*.072,.018,-.012),(.012,.022,.032),.012,mat=1)
LC=HC+V(0,-.07,-.012)
X.cap(LC+V(0,.03,0),LC+V(0,-.012,0),.057,.053,.008,mat=5); X.cap(LC+V(0,-.012,0),LC+V(0,-.034,0),.046,.046,.002,mat=5)
def bar(x,y,z): r=np.sqrt((x-LC[0])**2+(z-LC[2])**2); return np.maximum(np.abs(r-.044)-.0045,np.abs(y-(LC[1]-.048))-.020)
X.func(LC-V(.07,.1,.07),LC+V(.07,.03,.07),bar,.001,mat=5)
for q in np.linspace(0,2*np.pi,28)[:-1]: X.cap(LC+V(np.cos(q)*.0485,-.050,np.sin(q)*.0485),LC+V(np.cos(q)*.0485,-.062,np.sin(q)*.0485),.0022,mat=5)
X.ell(LC+V(0,-.03,0),(.041,.022,.041),.0,mat=8); X.ell(LC+V(.036,-.012,.052),(.0075,.0075,.0075),.0,mat=9)
# cap, turned backwards, and a headset over it
X.func(HC-V(.1,.12,0),HC+V(.1,.14,.16),lambda x,y,z:np.maximum(np.sqrt(((x)/.083)**2+((y-HC[1]-.012)/.103)**2+((z-HC[2]-.025)/.098)**2)*.09-.09,HC[2]+.045-z),.004,mat=2)
X.curve([V(np.cos(q)*.081,HC[1]+.012+np.sin(q)*.101,HC[2]+.05) for q in np.linspace(0,2*np.pi,36)],.0075,.004,mat=2); X.ell(HC+V(0,.012,.125),(.009,.009,.006),.002,mat=2)
X.func(HC+V(-.1,.06,0),HC+V(.1,.2,.09),lambda x,y,z:np.maximum(np.sqrt((x/.07)**2+((y-HC[1]-.10)/.07)**2)*.07-.07,np.abs(z-(HC[2]+.05-.25*(y-HC[1]-.1)-3*x*x))-.0045),.004,mat=2)
for s in(1,-1): X.cap(HC+V(s*.075,.012,-.008),HC+V(s*.100,.012,-.008),.040,.036,.006,mat=5); X.cap(HC+V(s*.068,.012,-.008),HC+V(s*.082,.012,-.008),.044,.044,.004,mat=4)
X.curve([HC+V(np.cos(q)*.098,.012,.02+np.sin(q)*.112) for q in np.linspace(0,np.pi,24)],.0085,.002,mat=5,flat=((0,1,0),1.7))
X.curve(spline([HC+V(.098,-.005,-.02),HC+V(.095,-.06,-.06),HC+V(.06,-.115,-.085)],12),.0035,.001,mat=5); X.ell(HC+V(.052,-.12,-.086),(.013,.010,.010),.002,mat=4)
base=X.mesh("base",minfrac=.0008); smooth(base,1)
low=dup(base,"low"); P=co(low); w=ss(.24,.15,np.linalg.norm(P-HC,axis=1))*.95
for s in(1,-1): w=np.maximum(w,.7*ss(.16,.11,np.linalg.norm(P-(HE+D*.03)*V(s,1,1),axis=1)))
decimate(low,15000,w)
P=co(base);N=nrm(base); mt=X.sample(P-N*.0015,True); g={k:lap(base,(mt==k).astype(np.float32),1) for k in range(1,11)}
cloth=g[2]+g[3]; fold=ridged(P*V(1,1,.7),16,2,5); weave=np.sin(P[:,2]*2600)*.5+np.sin((P[:,0]+P[:,1])*2600)*.5; gr=ss(-.1,.6,fbm(P,9,4,12)); fine=fbm(P,240,2,6)
P2=P+N*(cloth*((fold-.5)*.0022*ss(0,.3,fbm(P,7,2,3)+.2)+fine*.0002)+g[4]*(ridged(P,60,2,9)-.5)*.0010+g[1]*fbm(P,60,3,8)*.0006)[:,None]; setco(base,P2); shade(base)
cur=lap(base,co(base),7); cv=((co(base)-cur)*N).sum(1); cav=ss(0,-.0022,cv); rdg=ss(0,.002,cv)
C_={1:'9c8274',2:'101013',3:'24231f',4:'0b0b0c',5:'151517',6:'d8b010',7:'8c1414',8:'020306',9:'ff2010',10:'9a9a96'}
c=sum(srgb(C_[k])*g[k][:,None] for k in g); c=c*(1+.14*fbm(P,50,2,4))[:,None]
c=mix(c,srgb('4a453c'),gr*.16*cloth*ss(.9,.1,P[:,2])); c=mix(c,srgb('6b3b34'),ss(.1,.5,fbm(P,22,3,17))*g[1]*.35); seam=ss(.055,.075,np.sqrt(P[:,0]**2+(P[:,2]-LC[2])**2)); c=mix(c,srgb('5a1f1c'),g[1]*(1-seam)*ss(-.05,-.07,P[:,1])*.7)
# white print across the back and on the pass
pb=(np.abs(P[:,2]-1.178)<.05)&(np.abs(P[:,0]-.004)<.034)&(P[:,1]<-.14); band=((P[:,2]>1.195)&(P[:,2]<1.215))|((np.abs((P[:,2]-1.135)%.014-.007)<.003)&(P[:,2]>1.135)&(P[:,2]<1.185)); c=mix(c,srgb('151515'),(pb&band)*g[6])
c=mix(c,srgb('030303'),cav*.5*(1-g[9])); c=c*(1+rdg*.35)[:,None]; rr=np.sqrt(P[:,0]**2+(P[:,2]-LC[2])**2); iris=g[8]*np.exp(-((rr-.017)/.005)**2)
c=mix(c,srgb('3a0a60'),g[8]*ss(.012,.034,rr)*.35); c=np.clip(c,.0006,1); em=np.clip(g[9]+iris*.30,0,1); c=mix(c,srgb('ff2010'),np.clip(g[9]+iris,0,1))
setcol(base,"ALB",c); setcol(base,"DAT",np.stack([np.zeros(len(P)),1-cav*.35,em,np.clip(cloth*(.12+.08*rdg)+g[1]*.42+g[4]*.36+g[5]*.55+g[6]*.6+g[7]*.3+g[8]*.97+g[9]*.6+g[10]*.35,.05,.97)],1)); log("high",tris(base))
names=list(bones); BL=[(bones[n][0],bones[n][1],{'Chest':.15,'Hips':.13,'Spine':.12,'Head':.12,'Neck':.055}.get(n,.05)) for n in names]; setlab(low,bonelabels(low,BL,[(0,-1,0)]*len(names))); hl=names.index('Head')*2; low.data.materials.append(bpy.data.materials.new("Cameraman")); shade(low)
unwrap(low,label=getlab(low),margin=.0025,scale={hl:1.6,hl+1:1.5},minisl=16)
segs=[(n,a,b,{'Hips':.12,'Spine':.11,'Chest':.14,'Neck':.05,'Head':.11}.get(n,.05)) for n,(a,b,p) in bones.items()]
for s,n in((1,'_L'),(-1,'_R')): segs+=[('Chest',V(s*.05,.03,1.42),V(s*.12,.03,1.45),.07),('Hips',V(s*.03,.02,.98),V(s*.11,.03,.97),.08)]
for P_,s in FI: segs.append(('Hand_L' if s>0 else 'Hand_R',P_[2],P_[-1],.013))
nm,W=weights(co(low),segs,.016); W=lap(low,W,3); hd=nm.index('Head'); Q=co(low); W=np.array(W); hm=Q[:,2]>1.605; W[hm]=0; W[hm,hd]=1; rig=armature(bones); setweights(low,nm,W,rig)
boss.finish("Cameraman",low,[base],rig,5,[(500,.25,.0005,'n')],HC,(0,0,.93),4.6,QUICK)
