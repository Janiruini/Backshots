import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mlib import *
reset(); rng=np.random.default_rng(23)
prof=lambda n,*p: np.interp(np.linspace(0,1,n),[q[0] for q in p],[q[1] for q in p])
SH=V(.135,-.40,.80); EL=V(.205,-.315,.465); WR=V(.175,-.43,.085); FI=V(.185,-.6,.012)
HP=V(.105,.42,.765); KN=V(.2,.19,.475); AN=V(.145,.52,.15); TO=V(.155,.38,.018)
HC=V(0,-.80,.875); HM=eul((np.radians(6),np.radians(7),np.radians(-4))); h2w=lambda p:HC+HM@np.asarray(p,float)
SPI=spline([V(0,.5,.775),V(0,.40,.86),V(0,.22,.885),V(0,.02,.875),V(0,-.2,.895),V(0,-.38,.905),V(0,-.52,.87),V(0,-.66,.87),V(0,-.75,.885)],60)
bones={'Hips':(V(0,.43,.82),V(0,.22,.85),None),'Spine':(V(0,.22,.85),V(0,-.06,.84),'Hips'),'Chest':(V(0,-.06,.84),V(0,-.42,.85),'Spine'),'Neck':(V(0,-.42,.85),V(0,-.7,.87),'Chest'),'Head':(V(0,-.7,.87),h2w((0,-.2,-.02)),'Neck'),'Jaw':(h2w((0,.025,-.03)),h2w((0,-.15,-.095)),'Head')}
for s,n in((1,'_L'),(-1,'_R')):
    m=V(s,1,1); bones['UpperArm'+n]=(SH*m,EL*m,'Chest');bones['LowerArm'+n]=(EL*m,WR*m,'UpperArm'+n);bones['Hand'+n]=(WR*m,FI*m,'LowerArm'+n)
    bones['UpperLeg'+n]=(HP*m,KN*m,'Hips');bones['LowerLeg'+n]=(KN*m,AN*m,'UpperLeg'+n);bones['Foot'+n]=(AN*m,TO*m,'LowerLeg'+n)
vx=.0026; S=Vol((-.34,-1.06,-.015),(.34,.64,1.03),vx)
# ---- torso
S.curve(SPI,prof(60,(0,.045),(.2,.05),(.5,.052),(.7,.05),(1,.042)),.03,mat=1)
S.ell((0,-.24,.79),(.115,.2,.135),.05,mat=1); S.ell((0,.1,.835),(.075,.2,.07),.05,mat=1); S.ell((0,.4,.79),(.105,.1,.085),.05,mat=1); S.ell((0,-.05,.76),(.1,.12,.09),.06,mat=1)
for i in range(2,50,3):
    p=SPI[i]; r=.013+.004*np.sin(i/50*np.pi); S.ell(p+V(rng.uniform(-.004,.004),0,.055),(r*.9,r*1.15,r*1.3),.016,mat=1)
    if i<44:
        for s in(1,-1): S.curve([p+V(0,0,.03),p+V(s*.035,.004,.025)],[.008,.005],.014,mat=1)
for s in(1,-1):
    m=V(s,1,1)
    for i in range(9):
        y=-.36+i*.047; w=.098+.03*np.sin((i+2)/10*np.pi); b=.655+.0*i+.012*max(0,i-3)**1.35
        P=spline([V(.02,y-.012,.90),V(w*.85,y+.0,.865),V(w*1.08,y+.03,.775),V(w*.75,y+.055,b+.03),V(.02,y+.045,b)] if i<7 else [V(.02,y-.012,.90),V(w*.8,y,.865),V(w*1.0,y+.035,.79),V(w*.86,y+.06,.755)],18); S.curve(P*m,prof(18,(0,.008),(.5,.0095),(1,.006)),.013,mat=1)
    S.curve(spline([V(.028,-.30,.925),V(.055,-.36,.955),V(.1,-.42,.93),SH+V(0,0,.03)],12)*m,prof(12,(0,.01),(.4,.016),(1,.02)),.022,mat=1); S.ell(V(.075,-.31,.89)*m,(.045,.075,.035),.03,mat=1,rot=(0,s*.6,0)); S.curve([V(.055,-.35,.95)*m,V(.085,-.2,.86)*m],[.012,.009],.02,mat=1)
    S.curve(spline([V(.02,-.46,.72),V(.08,-.46,.755),SH+V(0,-.03,.0)],8)*m,.013,.02,mat=1)
    S.curve(spline([V(.02,.33,.865),V(.08,.36,.87),V(.115,.42,.815),V(.07,.5,.77)],10)*m,prof(10,(0,.012),(.5,.02),(1,.02)),.025,mat=1); S.ell(V(.06,.46,.765)*m,(.05,.055,.065),.04,mat=1)
    # front limb (human arm)
    S.ell(SH*m,(.043,.05,.055),.03,mat=1); S.curve(np.array([SH,SH*.6+EL*.4+V(.006,.012,0),EL])*m,[.036,.035,.024],.03,mat=1); S.curve(np.array([SH+V(-.02,.04,.02),SH*.45+EL*.55+V(0,.03,0),EL+V(0,.018,.02)])*m,[.022,.02,.012],.02,mat=1)
    S.ell((EL+V(.002,.02,0))*m,(.02,.022,.026),.015,mat=1); S.curve(np.array([EL,EL*.72+WR*.28+V(.006,.0,0),EL*.3+WR*.7,WR])*m,[.026,.032,.021,.018],.02,mat=1); S.curve(np.array([EL+V(.01,.01,0),WR+V(.014,.005,.02)])*m,[.012,.009],.012,mat=1); S.ell((WR+V(.016,.006,.02))*m,(.011,.011,.012),.01,mat=1)
    pc=V(.18,-.485,.04); S.cap(WR*m,pc*m,.02,.034,.02,mat=1,flat=((0,.45,1),.5))
    for i,(dx,L,ax) in enumerate([(-.042,.125,-.22),(-.014,.15,-.06),(.014,.145,.1),(.042,.115,.28)]):
        b=V(.18+dx*.8,-.505+abs(dx)*.25,.036); d=V(ax*(1),-1,0);d/=np.linalg.norm(d); P=spline([(WR*.5+pc*.5+V(dx*.4,0,.012)),b+V(0,0,.004),b+d*L*.42+V(0,0,.012),b+d*L*.75+V(0,0,-.008),b+d*L+V(0,0,-.027)],20)*m
        S.curve(P,prof(20,(0,.007),(.28,.0128),(.4,.0095),(.55,.0115),(.68,.0085),(.78,.0098),(1,.0062)),.008,mat=1); e=P[-1]; S.cap(e+d*m*-.006+V(0,0,.003),e+d*m*.018+V(0,0,-.003),.0056,.0014,.003,mat=7,flat=((0,0,1),.6))
    b=WR+V(-.018,-.03,-.03); d=V(-.75,-.65,0);d/=np.linalg.norm(d); P=spline([WR+V(-.005,-.01,-.01),b,b+d*.05+V(0,0,-.012),b+d*.09+V(0,0,-.03)],12)*m; S.curve(P,prof(12,(0,.014),(.5,.0125),(.7,.0135),(1,.007)),.012,mat=1); S.cap(P[-1],P[-1]+d*m*.014,.0055,.0014,.003,mat=7,flat=((0,0,1),.6))
    # hind limb
    S.ell(HP*m,(.05,.06,.06),.03,mat=1); S.curve(np.array([HP,HP*.55+KN*.45+V(.006,.0,.012),KN])*m,[.055,.046,.031],.035,mat=1); S.curve(np.array([HP+V(0,.045,-.03),HP*.45+KN*.55+V(0,.045,-.02),KN+V(0,.03,-.01)])*m,[.034,.026,.014],.03,mat=1); S.ell((KN+V(.0,-.016,.004))*m,(.028,.027,.032),.015,mat=1)
    S.curve(np.array([KN,KN*.68+AN*.32+V(0,.0,-.0),AN])*m,[.029,.028,.017],.02,mat=1); S.curve(np.array([KN+V(0,.035,-.015),KN*.6+AN*.4+V(0,.03,.0),AN+V(0,.03,.02)])*m,[.017,.028,.0085],.022,mat=1)
    S.ell((AN+V(0,.028,-.004))*m,(.02,.024,.024),.018,mat=1); [S.ell((AN+V(q,.0,.004))*m,(.01,.012,.012),.01,mat=1) for q in(.017,-.017)]
    bl=V(.152,.425,.03); S.cap(AN*m,bl*m,.022,.031,.022,mat=1,flat=((0,.3,1),.6))
    for i,(dx,L) in enumerate([(-.03,.075),(-.01,.07),(.007,.065),(.022,.056),(.036,.045)]):
        r=.0135 if i==0 else .0095; b=bl+V(dx,-.012+abs(dx)*.2,-.006); P=spline([bl*.6+AN*.4+V(dx*.4,-.01,.01),b,b+V(dx*.25,-L*.55,.006),b+V(dx*.3,-L,-.024+r+.002)],12)*m; S.curve(P,prof(12,(0,.007),(.4,r),(.7,r*.8),(.85,r*.95),(1,r*.7)),.009,mat=1); e=P[-1]; S.cap(e+V(0,.002,.004),e+V(0,-.013,.001),r*.6,.0015,.003,mat=7,flat=((0,0,1),.6))
    for y0,x0 in((-.45,.05),(-.48,.028)): S.curve(spline([V(x0+.02,y0+.02,.80),V(x0+.012,-.58,.82),h2w((x0*.9,.06,-.03))],10)*m,.0085,.014,mat=1)
S.curve(spline([V(0,-.45,.74),V(0,-.57,.795),h2w((0,.05,-.055))],10),[.018]*10,.03,mat=1); S.ell((0,-.575,.79),(.014,.018,.016),.012,mat=1)
# belly wrinkles
for i in range(5): y=.16+i*.028; S.curve(spline([V(-.07,y,.8),V(-.03,y-.01,.772-.002*i),V(.03,y+.006,.77),V(.07,y-.005,.8)],10),.006,.012,mat=1)
# ---- head: human skull pulled into a wide gape
hr=lambda rot:tuple(Matrix(HM@eul(rot)).to_euler('XYZ'))
E_=lambda c,r,k,op='add',mat=1,rot=(0,0,0):S.ell(h2w(c),r,k,op,mat,hr(rot)); C_=lambda pts,r,k=.01,op='add',mat=1,n=16:S.curve([h2w(p) for p in spline(pts,n)],np.interp(np.linspace(0,1,n),np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r)),k,op,mat)
E_((0,.02,.045),(.072,.092,.078),.02); E_((0,-.05,.012),(.055,.07,.056),.03); E_((0,-.082,-.004),(.047,.042,.03),.02)
arcU=lambda a:V(np.sin(a)*.058,-.035-np.cos(a)*.088,-.018+.006*np.cos(a)); arcL=lambda a:V(np.sin(a)*.053,-.03-np.cos(a)*.084,-.086-.024*np.cos(a))
aa=np.radians(np.linspace(-95,95,22)); C_([arcU(a) for a in aa],.0135,.012,n=30)
C_([(-.064,.028,-.012),(-.062,.0,-.05)]+[arcL(a)+V(0,0,-.012) for a in np.radians([-80,-45,0,45,80])]+[(.062,.0,-.05),(.064,.028,-.012)],[.012,.013,.0135,.0135,.013,.0135,.0135,.013,.012],.014,n=34)
E_((0,-.03,-.085),(.044,.075,.013),.02)      # mouth floor
E_((0,.03,-.045),(.05,.04,.035),.03)         # throat plug
for s in(1,-1):
    C_([(s*.008,-.098,.056),(s*.034,-.1,.06),(s*.062,-.055,.046)],[.004,.007,.004],.022); C_([(s*.022,-.104,.006),(s*.05,-.082,.01),(s*.073,-.02,.012),(s*.072,.02,.005)],[.004,.0085,.0095,.006],.02)
    E_((s*.034,-.106,.036),(.0205,.03,.0165),.012,'sub',1,(0,s*.25,0)); E_((s*.0335,-.0835,.0355),(.0098,.0098,.0098),.0,'add',6)
    C_([(s*.022,-.09,.038),(s*.034,-.0945,.0435),(s*.046,-.086,.038)],[.002,.0034,.002],.004); C_([(s*.022,-.09,.033),(s*.034,-.0945,.0275),(s*.046,-.086,.032)],[.002,.0034,.002],.004)
    for j in range(3): C_([(s*.014,-.113,.02-.009*j),(s*.034,-.108,.016-.010*j),(s*.056,-.085,.006-.008*j)],[.001,.0032,.001],.005)
    E_((s*.062,-.03,-.03),(.012,.03,.022),.016,'sub',1); E_((s*.075,.035,.01),(.007,.017,.022),.008,'add',1,(0,0,s*.4))
    for j in range(4): C_([(s*.06,-.045+.022*j,-.01),(s*(.059-.002*(j%2)),-.035+.018*j,-.042),(s*.056,-.03+.016*j,-.082)],[.0065,.0022+.001*j,.0065],.007)   # torn cheek tendons
    E_((s*.0075,-.128,.006),(.0036,.016,.010),.004,'sub',4,(0,s*.35,0))
C_([(0,-.098,.05),(.002,-.112,.028),(.003,-.12,.01)],[.004,.0065,.0065],.014)
E_((0,-.075,-.05),(.0445,.085,.026),.008,'sub',5); E_((0,-.1,-.05),(.043,.05,.034),.008,'sub',5)
C_([(0,.01,-.07),(.004,-.05,-.066),(-.004,-.1,-.074)],[.022,.018,.008],.008,mat=5)      # tongue
C_([arcU(a)+V(0,0,-.008) for a in aa],.0075,.006,mat=5,n=30); C_([arcL(a)+V(0,0,.0) for a in aa],.0075,.006,mat=5,n=30)
base=S.mesh("base",minfrac=.01); smooth(base,2); low=dup(base,"low"); P=co(low); w=ss(.24,.17,np.linalg.norm(P-HC,axis=1)); w=np.maximum(w,.7*ss(.09,.05,P[:,2])); decimate(low,12000,w)
# ---- teeth (real geometry)
g=Geo();gh=Geo(); TW=[]
for up,arc,N in((1,arcU,27),(0,arcL,25)):
    for row in(0,1):
        for i in range(N if row==0 else 11):
            a=np.radians(np.interp(i+(.5 if row else 0),[0,N-1 if row==0 else 11],[-88,88])+rng.uniform(-2,2)); p=arc(a)+V(0,0,-.007 if up else .001); inn=V(-np.sin(a),np.cos(a),0); tan=V(np.cos(a),np.sin(a),0)
            if row: p=p+inn*.011
            sharp=rng.random()<.62; L=rng.uniform(.016,.03) if sharp else rng.uniform(.01,.016); L*=(1.2 if abs(abs(np.degrees(a))-38)<12 else 1)*(.75 if row else 1); r=rng.uniform(.0036,.005) if not sharp else rng.uniform(.0032,.0046)
            d=V(0,0,-1 if up else 1)+tan*rng.uniform(-.28,.28)-inn*rng.uniform(-.05,.3); d/=np.linalg.norm(d); q=[p-d*.005,p+d*L*.35-inn*.0015,p+d*L*.72-inn*.0005,p+d*L+inn*.003]; rr=[r*.95,r,r*.68,.0005] if sharp else [r*.8,r*1.05,r*1.1,r*.75]
            g.tube([h2w(x) for x in q],rr,4,(up,0,0,rng.random()),flat=.7,cap=False,up=HM@inn); TW.append(np.full(16,up)); 
            q2=spline(q,12); gh.tube([h2w(x) for x in q2],np.interp(np.linspace(0,1,12),[0,.33,.67,1],rr),10,np.stack([np.full(12,up),np.linspace(0,1,12),np.full(12,sharp),np.full(12,rng.random())],1),flat=.7,up=HM@inn)
TE=g.obj("te"); TH=gh.obj("th"); shade(TH); k=np.concatenate(gh.c); q=co(TH); c=mix(srgb('b3a27a'),srgb('8a744c'),k[:,3]); c=mix(srgb('3a1f17'),c,ss(.1,.5,k[:,1])); c=mix(c,srgb('4a3520'),ss(.1,.5,fbm(q,140,3,3))*.6); setcol(TH,"ALB",c); z=np.zeros(len(q)); setcol(TH,"DAT",np.stack([z,.55+.45*ss(0,.5,k[:,1]),z,z+.62],1))
# ---- hair: matted clumps settled over the body with the SDF
def grad(p,e=.004): I=np.eye(3)*e; q=np.concatenate([p+I,p-I]); v=S.sample(q); d=v[:3]-v[3:]; return d/(np.linalg.norm(d)+1e-9)
hl=Geo();hhg=Geo(); HW=[]
roots=[]
for i in range(84): a=rng.uniform(-2.0,2.0); t=rng.uniform(-.045,.1); roots.append((h2w((np.sin(a)*.075,t,.03+np.cos(a)*.075)),'h',a))
for i in range(50): t=rng.uniform(0,1); a=rng.uniform(-1.5,1.5); c=SPI[int(47-t*13)]; roots.append((c+V(np.sin(a)*.05,0,np.cos(a)*.05),'n',a))
for p,kind,a in roots:
    for _ in range(12):
        d_=float(S.sample(p[None])[0]); p=p-grad(p)*(d_+.001)
    n=9; L=rng.uniform(.2,.46) if kind=='h' else rng.uniform(.14,.36); st=L/(n-1); v=grad(p)*.16+V(rng.uniform(-.25,.25),rng.uniform(.25,.9) if kind=='h' else rng.uniform(-.1,.6),0); 
    if kind=='h' and rng.random()<.33: v=v+V(np.sign(a)*.9,-.8,0)
    P=[p-grad(p)*.004]; q=p.copy()
    for j in range(n-1):
        v=v/np.linalg.norm(v)*.75+V(0,0,-.42)+rng.normal(size=3)*.09; v/=np.linalg.norm(v); q=q+v*st
        for _ in range(3):
            d_=float(S.sample(q[None])[0]); r_=.007
            if d_<r_: q=q+grad(q)*(r_-d_)
        P.append(q.copy())
    P=np.array(P); w0=rng.uniform(.006,.0145); up=np.array([grad(x) for x in P]); up=lap_=np.array([up[max(0,i-1):i+2].mean(0) for i in range(n)]); 
    rr=prof(n,(0,w0*.7),(.3,w0),(.75,w0*.7),(1,.0012)); hl.tube(P,rr,3,(0,0,0,1),flat=.42,cap=False,up=up); HW.append((p,n*3,kind)); 
    P2=spline(P,30); U2=spline(up,30); hhg.tube(P2,np.interp(np.linspace(0,1,30),np.linspace(0,1,n),rr)*.8,6,(0,0,0,0),flat=.4,up=U2)
    T=np.gradient(P2,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; W_=np.cross(T,U2); W_/=np.linalg.norm(W_,axis=1)[:,None]; R2=np.interp(np.linspace(0,1,30),np.linspace(0,1,n),rr)
    for k in range(20):
        ph=rng.uniform(0,6.28); q0=rng.uniform(.5,1.08); tt=np.linspace(0,1,30); ph2=ph+noise(np.stack([tt*3,tt*0+k*3.3,tt*0+p[0]*90],1),1,k)*1.4; P3=P2+(np.cos(ph2)*R2*q0)[:,None]*W_+(np.sin(ph2)*R2*q0*.42)[:,None]*U2; hhg.tube(P3,prof(30,(0,.0011),(.8,.0009),(1,.0003)),4,(0,0,0,.3+.7*rng.random()))
HL=hl.obj("hl"); HH=hhg.obj("hh"); shade(HH); k=np.concatenate(hhg.c)[:,3]; q=co(HH); c=mix(srgb('060505'),srgb('221b18'),k*(.6+.4*fbm(q,40,2,2))); c=mix(c,srgb('4d4238'),ss(.3,.7,fbm(q,30,3,9))*.35*k); setcol(HH,"ALB",np.clip(c,.0006,1)); z=np.zeros(len(q)); setcol(HH,"DAT",np.stack([z,.55+.45*k,z,.2+.2*k],1))
# ---- skin detail
modapply(base,'SUBSURF',levels=1); P=co(base);N=nrm(base); m=S.sample(P-N*.001,True); X=(P-HC)@HM; hd=ss(.2,.14,np.linalg.norm(X,axis=1))
sm=lambda i:lap(base,(m==i).astype(np.float32),2); pit,mou,eye,nail=sm(4),sm(5),sm(6),sm(7); f1,f2=worley(P,210,1); wr=ridged(P+fbm(P,18,2,1)[:,None]*.012,(42,60,42),3,5); w2=ridged(P,130,2,8); ten=ridged(P,(70,70,16),2,14)*ss(.62,.45,P[:,2]); vn=ridged(P+fbm(P,16,3,5)[:,None]*.03,24,2,40); vv=ss(.86,.97,vn)
skn=(wr-.5)*.0021+(w2-.5)*.0008-ss(.32,.05,f1)*.00045+fbm(P,240,2,6)*.0004+(ten-.5)*.0016+vv*.0009+fbm(P,30,3,2)*.0014
skn=skn-ss(.02,.05,np.abs(P[:,0]))*0; P=P+N*(skn*(1-eye)*(1-nail)*(1-mou*.5))[:,None]; setco(base,P); shade(base); cv=((co(base)-lap(base,co(base),8))*N).sum(1); cav=ss(0,-.0018,cv);rdg=ss(0,.0018,cv)
c=mix(srgb('b5a39c'),srgb('8d8380'),ss(-.4,.5,fbm(P,7,4,2))); c=mix(c,srgb('7a4a49'),ss(.0,.55,fbm(P,10,5,13))*.5); c=mix(c,srgb('464654'),vv*.6); c=mix(c,srgb('b9a69b'),rdg*.35); c=mix(c,srgb('2c1f1c'),cav*.75)
dirt=ss(.42,.0,P[:,2]+.12*fbm(P,16,3,3)); c=mix(c,srgb('352b23'),dirt*.72); c=mix(c,srgb('332b25'),ss(.0,.5,fbm(P,9,6,33))*.45); c=c*(1+.18*fbm(P,110,2,4))[:,None]
c=mix(c,srgb('3a1f1f'),hd*ss(.02,-.03,X[:,2])*ss(-.0,-.05,X[:,1])*.6); c=mix(c,srgb('160c0b'),pit); c=mix(c,mix(srgb('3d1512'),srgb('5a241d'),ss(-.3,.4,fbm(P,50,2,2)))*np.clip(1.1+X[:,1:2]*-3.5-.35,.1,1),mou)
ec=mix(srgb('b9bdb4'),srgb('8d958f'),ss(-.3,.4,fbm(P,190,2,4))); 
for s in(1,-1): r=np.linalg.norm(X-V(s*.034,-.0935,.0352),axis=1); ec=mix(ec,srgb('6f7a78'),ss(.0058,.0045,r)*.7); ec=mix(ec,srgb('3b4344'),ss(.0022,.0014,r)*.75)
c=mix(c,ec,eye); c=mix(c,mix(srgb('4b3e2c'),srgb('221a14'),ss(-.2,.4,fbm(P,150,2,4))),nail); es=np.minimum(*[np.linalg.norm((X-V(s_*.034,-.092,.035))*V(1,.7,1.15),axis=1) for s_ in(1,-1)]); c=mix(c,srgb('1b0f10'),ss(.034,.013,es)*(1-eye)*.88); c=np.clip(c,.0006,1)
smo=.3+.1*rdg-.12*dirt+.14*fbm(P,14,2,9); smo=smo*(1-mou)+.8*mou; smo=smo*(1-eye)+.93*eye; smo=smo*(1-nail)+.5*nail; z=np.zeros(len(P)); setcol(base,"ALB",c); setcol(base,"DAT",np.stack([z,1-cav*.2-pit*.2,z,np.clip(smo,.05,.95)],1)); log("high",tris(base),tris(HH))
# ---- weights per part, join, uv
segs=[]
for n,(a,b,p) in bones.items():
    if n!='Jaw': segs.append((n,a,b,{'Hips':.1,'Spine':.085,'Chest':.13,'Neck':.05,'Head':.07}.get(n,.035)))
for s,n in((1,'_L'),(-1,'_R')):
    m_=V(s,1,1); segs+=[('Chest',V(s*.07,-.36,.86),V(s*.07,-.15,.8),.075),('Hips',V(s*.05,.42,.8),V(s*.05,.4,.84),.075),('Hand'+n,WR*m_+V(0,-.05,-.04),V(s*.14,-.62,.01),.03),('Hand'+n,WR*m_+V(0,-.05,-.04),V(s*.225,-.6,.01),.03)]
names,W=weights(co(low),segs,.022); W=lap(low,W,5); names+=['Jaw']; q=(co(low)-HC)@HM
pl=-.045-.0*q[:,1]; j=ss(.006,-.012,q[:,2]-pl-np.clip(q[:,1]+.0,-.0,.05)*-.4)*ss(.035,.0,q[:,1])*ss(.1,.085,np.abs(q[:,0])); h=W[:,names.index('Head')]; W=np.concatenate([W*(1-j*(h>.3))[:,None],(j*(h>.3))[:,None]],1); W=np.concatenate([lap(low,W,2)],1)
tw=np.zeros((sum(map(len,TW)),len(names))); t=np.concatenate(TW); tw[t==1,names.index('Head')]=1; tw[t==0,names.index('Jaw')]=1
hw=[]
for p,k,kind in HW:
    r=np.zeros(len(names)); y=ss(-.62,-.72,p[1]) if kind=='n' else 1.; r[names.index('Head')]=y; c_=ss(-.52,-.42,p[1])*(kind=='n'); r[names.index('Neck')]=(1-y)*(1-c_); r[names.index('Chest')]=(1-y)*c_
    rows=np.repeat(r[None],k,0); f=np.repeat(np.linspace(0,1,k//3),3)*.45; rows=rows*(1-f)[:,None]; rows[:,names.index('Neck')]+=f; hw.append(rows)
BN=[n for n in bones if n!='Jaw']; BL=[(bones[n][0],bones[n][1],{'Chest':.13,'Hips':.1,'Spine':.08,'Head':.08,'Neck':.045}.get(n,.035)) for n in BN]; fd=[(1,0,0) if n in('Hips','Spine','Chest','Neck','Head') else ((1,0,0) if n.endswith('_L') else (-1,0,0)) if not n.startswith(('Hand','Foot')) else (0,0,1) for n in BN]
L=bonelabels(low,BL,fd); X_=axislabels(low); cen=np.empty(len(L)*3,np.float32); low.data.polygons.foreach_get("center",cen); ih=np.linalg.norm(cen.reshape(-1,3)-HC,axis=1)<.17; L[ih]=500+X_[ih]; setlab(low,L)
nv=[len(o.data.vertices) for o in(low,TE,HL)]
for o in(TE,HL): modapply(o,'TRIANGULATE')
low,order=tagjoin([low,TE,HL],"Hound"); assert len(low.data.vertices)==sum(nv); W=np.concatenate([W,tw]+hw)[order]; shade(low); print("line dims",co(low).min(0),co(low).max(0),tris(low))
unwrap(low,label=getlab(low),margin=.003,scale={500+i:1.7 for i in range(6)},minisl=7)
rig=armature(bones); low.data.materials.append(bpy.data.materials.new("Hound")); setweights(low,names,W,rig)
bake(low,[base,TH,HH],"Hound",2048,extrude=.005,maxdist=.02,bump=[(1000,.25,.0005,'n')],ao_dist=.14)
for o in(base,TH,HH): bpy.data.objects.remove(o)
gamemat("Hound"); export("Hound",low,rig); verify("Hound"); savetmp("Hound")
