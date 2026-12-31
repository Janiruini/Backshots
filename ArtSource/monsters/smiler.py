import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mlib import *
reset(); rng=np.random.default_rng(5)
# ---- smoke mass
S=Vol((-.42,-.2,-.52),(.42,.4,.5),.004)
S.ell((0,.09,.0),(.30,.13,.235),.05,mat=1)
for i in range(46):
    a=rng.uniform(0,6.28); r=rng.uniform(.55,1.0); S.ell((np.cos(a)*.27*r,.1+rng.uniform(-.06,.1),np.sin(a)*.21*r),rng.uniform(.045,.105,3),.045,mat=1)
for i in range(84):   # torn smoke tatters streaming up, out and back
    a=rng.uniform(-.5,3.64) if i%2 else rng.uniform(3.4,6.0); r0=rng.uniform(.6,.98); p=V(np.cos(a)*.29*r0,.05+rng.uniform(0,.11),np.sin(a)*.225*r0); d=V(np.cos(a)*.45+rng.uniform(-.2,.2),rng.uniform(.0,.7),np.sin(a)*.75+(.15 if np.sin(a)>0 else -.35)); d/=np.linalg.norm(d); L=rng.uniform(.08,.21); q=rng.normal(size=(3,3))*.022
    P=spline([p,p+d*L*.35+q[0],p+d*L*.7+q[1],p+d*L+q[2]],12); P[:,0]=np.clip(P[:,0],-.365,.365); S.curve(P,np.linspace(rng.uniform(.018,.034),.0015,12),.03,mat=1)
arcy=lambda x:-.075+.75*x*x
mid=lambda x:-.150+1.35*x*x+.16*x+.35*np.maximum(x,0)**2      # crooked: one corner climbs higher
gap=lambda x:.074*np.sqrt(np.clip(1-(np.abs(x)/.325)**2.2,0,1))+.008
for up in(1,-1):      # ragged lips carry the tooth roots all the way round
    xx=np.linspace(-.335,.335,34); L_=np.stack([xx,arcy(xx)+.028,mid(xx)+up*(gap(xx)+.018)],1)+np.stack([noise(np.stack([xx*14,xx*0+up*3,xx*0+j],1),1,j) for j in range(3)],1)*.012; S.curve(L_,.018+.008*np.sin(xx*40+up),.045,mat=1); S.curve(L_+V(0,.075,0),.05,.06,mat=1)
for x_ in(-.33,.33): S.ell((x_,.05,float(mid(x_))),(.03,.06,.05),.05,mat=1)
X=np.linspace(-.315,.315,30)
for z_ in(.5,0,-.5): S.curve(np.stack([X,arcy(X)+.03,mid(X)+gap(X)*z_],1),gap(X)*.62,.02,'sub',2)
for s,r in((1,.038),(-1,.049)): (S.ell((s*.155,.03,.15+s*.012),(r*1.7,.05,r*1.6),.05,mat=1),S.ell((s*.155,-.022,.15+s*.012),(r*1.05,.05,r*1.05),.03,'sub',2))
base=S.mesh("base"); low=dup(base,"low"); smooth(low,6); decimate(low,3700)
# ---- teeth
g=Geo();gh=Geo()
def tooth(p,d,out,L,w,tw,sh,sd):
    d=d/np.linalg.norm(d); t=np.cross(d,out); t/=np.linalg.norm(t); o=np.cross(t,d); t2=t*np.cos(tw)+o*np.sin(tw); o2=np.cross(t2,d)*-1
    def build(G,nr,ns,hi):
        v=[];col=[]
        for i in range(nr):
            u=i/(nr-1); W=w*np.interp(u,[0,.25,.6,.85,1],[.72,.95,1,.86 if not sh else .5,.42 if not sh else .06]); D=w*np.interp(u,[0,.5,1],[.75,.62,.2]); c=p+d*L*u+o*(np.sin(u*np.pi)*.006)+t*np.sin(u*2.5+sd)*.004
            for j in range(ns):
                a=2*np.pi*j/ns; ca,sa=np.cos(a),np.sin(a); ex=.7; x=np.sign(ca)*abs(ca)**ex*W*.5; y=np.sign(sa)*abs(sa)**ex*D*.5; v.append(c+t2*x+o2*y); col.append((u,(ca+1)/2,sd%1,1 if sh else 0))
        f=[(i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j) for i in range(nr-1) for j in range(ns)]; fl=[2000+G.k*2+(2*j>=ns) for i in range(nr-1) for j in range(ns)]; f.append(tuple(range((nr-1)*ns,nr*ns))); fl.append(2000+G.k*2)
        G.add(v,f,np.array(col),fl=fl)
    build(g,5,6,False); build(gh,40,28,True)
for up in(1,-1):
    x=-.318
    while x<.318:
        w=rng.choice([.014,.02,.025,.032])*rng.uniform(.85,1.15)*(1-.45*(abs(x)/.32)**2); xc=x+w/2; h=float(gap(xc)); y=float(arcy(xc)); sh=rng.random()<.42; L=(h*rng.uniform(.62,1.38)+.012); sl=1.35*2*xc*.8
        p=V(xc,y+rng.uniform(-.006,.008),float(mid(xc))+up*(h+.012)); d=V(-sl*.35*-up*-1+rng.uniform(-.13,.13),rng.uniform(-.08,.06),-up); out=V(-1.5*xc*-1*-1,-1,0); tooth(p,d,V(1.5*xc,-1,0)/1.1,L,w*1.02,rng.uniform(-.35,.35),sh,rng.uniform(0,99)); x+=w*rng.uniform(.93,1.06)+(.013 if rng.random()<.05 else 0)
for i in range(13):   # second row behind
    xc=-.24+i*.04+rng.uniform(-.01,.01); up=1 if i%2 else -1; tooth(V(xc,arcy(xc)+.022,mid(xc)+up*(gap(xc)+.008)),V(rng.uniform(-.2,.2),0,-up),V(1.5*xc,-1,0),float(gap(xc))*rng.uniform(.8,1.2),.019,rng.uniform(-.5,.5),True,rng.uniform(0,99))
TL=g.obj("tl"); TH=gh.obj("th"); shade(TH); k=np.concatenate(gh.c); P=co(TH); N=nrm(TH); sd=k[:,2]*50
st=noise(np.stack([k[:,1]*9,k[:,0]*1.2,sd],1),1,1); cr=ridged(np.stack([k[:,1]*3.5,k[:,0]*2.2,sd],1),1,3,4); crk=ss(.8,.95,cr); setco(TH,P+N*(st*.0007-crk*.0011+fbm(P,160,2,2)*.0004)[:,None]); u=k[:,0]
c=mix(srgb('dce9ec'),srgb('a9b8b6'),ss(-.4,.5,fbm(P,38,3,3))); c=mix(c,srgb('7f7350'),np.clip(ss(.62,.08,u)*.85+ss(.0,.5,fbm(P,26,4,8))*.6,0,1)); c=mix(c,srgb('3b2f1f'),ss(.1,.6,fbm(np.stack([k[:,1]*6,u*2,sd],1),1,4,12))*.6); c=mix(c,srgb('1a120c'),crk*.75); fade=ss(.0,.24,u+.09*fbm(P,60,2,5)); c=mix(srgb('050404'),c,fade); em=np.clip(c.mean(1)*1.15,0,1)*fade; z=np.zeros(len(P)); setcol(TH,"ALB",c); setcol(TH,"DAT",np.stack([z,.4+.6*fade,em,.35+.3*fade],1))
# ---- eyes: shallow lenses, unequal
def eye(G,c,r,nu,nv):
    v=[];f=[]
    for i in range(nv):
        a=i/(nv-1)*np.pi*.5; 
        for j in range(nu): b=2*np.pi*j/nu; v.append(c+V(np.cos(b)*np.cos(a)*r,-np.sin(a)*r*.6,np.sin(b)*np.cos(a)*r) if i<nv-1 else c+V(np.cos(b)*r*.03,-r*.6,np.sin(b)*r*.03))
    for i in range(nv-1):
        for j in range(nu): f.append((i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j))
    f.append(tuple((nv-1)*nu+j for j in range(nu))); G.add(v,f,(0,0,0,0),fl=[3000+G.k]*len(f))
ge=Geo();gE=Geo(); EY=[(V(.155,.006,.160),.030),(V(-.155,.0,.138),.040)]
for c_,r in EY: eye(ge,c_,r,22,6); eye(gE,c_,r,160,60)
EL=ge.obj("el"); EH=gE.obj("eh"); shade(EH); P=co(EH); c=np.zeros((len(P),3)); em=np.zeros(len(P))
for i,(e,r) in enumerate(EY):
    m=np.linalg.norm(P-e,axis=1)<r*1.1; q=(P[m]-e)/r; off=V(.05,0,-.07); rr=np.hypot(q[:,0]-off[0],q[:,2]-off[2]); R=np.hypot(q[:,0],q[:,2]); an=np.arctan2(q[:,2],q[:,0]); vn=ridged(np.stack([np.cos(an)*3,np.sin(an)*3,R*1.1+i*9],1)+fbm(q*3,1,3,2)[:,None]*.25,1.3,3,7); x=mix(srgb('dfeef1'),srgb('a5b9ba'),ss(-.3,.5,fbm(q,3,4,5+i))); x=mix(x,srgb('4c4038'),ss(.74,.93,vn)*ss(.35,.9,R)*.7); x=mix(x,srgb('9aa6a4'),np.exp(-((rr-.27)/.035)**2)*.7); 
    pu=ss(.17,.12,rr+.012*np.sin(an*3+i)); x=mix(x,srgb('010101'),pu); ed=ss(1.0,.86,R+.05*fbm(q,5,2,3)); x=mix(srgb('040404'),x,ed); c[m]=x; em[m]=np.clip(x.mean(1)*1.2,0,1)*ed*(1-pu)
z=np.zeros(len(P)); setcol(EH,"ALB",c); setcol(EH,"DAT",np.stack([z,z+1,em,z+.85],1))
# ---- body detail
modapply(base,'SUBSURF',levels=1); P=co(base);N=nrm(base); w=fbm(P+fbm(P,7,3,1)[:,None]*.05,11,6,3); r=ridged(P+fbm(P,9,3,2)[:,None]*.06,(16,16,9),4,6); setco(base,P+N*(w*.015+(r-.5)*.017)[:,None]); shade(base); c=mix(srgb('020202'),srgb('0b0a0c'),ss(.3,.9,r)*ss(-.3,.4,w)); z=np.zeros(len(P)); setcol(base,"ALB",np.clip(c,.0003,1)); setcol(base,"DAT",np.stack([z,z+1,z,.04+.1*ss(.5,1,r)],1))
setlab(low,axislabels(low)); mb=bpy.data.materials.new("SmilerBody"); mg=bpy.data.materials.new("SmilerGlow"); low.data.materials.append(mb); 
for o in(TL,EL): o.data.materials.append(mg)
low=join([low,TL,EL],"Smiler"); clean(low); shade(low); c=co(low); log("dims",c.min(0),c.max(0),tris(low))
# keep scale to 0.75 m width, centred
unwrap(low,label=getlab(low),margin=.003,scale={**{i:.55 for i in range(6)},3000:1.5,3001:1.5},minisl=5)
bake(low,[base,TH,EH],"Smiler",2048,extrude=.012,maxdist=.04,ao_dist=.1)
for o in(base,TH,EH): bpy.data.objects.remove(o)
gamemat("SmilerBody","Smiler"); gamemat("SmilerGlow","Smiler",3.0); export("Smiler",low); verify("Smiler"); savetmp("Smiler")
