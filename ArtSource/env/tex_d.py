import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from texlib import *
C=lambda *a: np.array(a,F32)
def out(n,rgb,a): png(os.path.join(OUT,n+".png"),np.concatenate([rgb,np.clip(a,0,1)[...,None]*255],-1))
def path(t,D,pts,w):
    for p,q in zip(pts[:-1],pts[1:]): t.seg(D,p,q,w,pad=.09,wrap=False)
def spray(t,D,seed,soft=.012,drip=None):
    """spray paint coverage from stroke distance field"""
    n=t.n(seed,40,512,0); m=t.n(seed+1,6,60,.8)
    core=1-ss(-.012,soft,D+m*.0012); halo=np.exp(-np.maximum(D,0)/.020)*.40
    sp=(n>1.3+np.maximum(D,0)*22)*np.exp(-np.maximum(D,0)/.05)*.8
    F,_,I,_,_=t.cells(70,int(70*t.hm/t.wm),seed+2); dots=(1-ss(.5,1.1,F/(.0008+.0035*(I*5%1)**3)))*(I<np.exp(-np.maximum(D,0)/.045)*.5)
    a=np.maximum.reduce([core*(.90+.05*m),halo*(.6+.35*n),sp*.6,dots])
    return np.clip(a,0,1)
def dripping(t,D,r,pts,w):
    for p in pts:
        L=r.uniform(.03,.13); t.seg(D,p,(p[0]+r.normal(0,.002),p[1]-L),w*r.uniform(.8,1.2),w*.6,pad=.02,wrap=False)
        t.seg(D,(p[0],p[1]-L),(p[0],p[1]-L-.004),w*1.35,pad=.02,wrap=False)
def border(t,m=.03): 
    e=np.minimum(np.minimum(t.x,t.wm-t.x),np.minimum(t.y,t.hm-t.y)); return ss(0,m,e)
def Decal_Arrow():
    t=T(1.0,W=1024); D=t.full(1); r=rng(1)
    path(t,D,[(.13,.47),(.35,.505),(.60,.50),(.84,.515)],.030); path(t,D,[(.64,.72),(.76,.60),(.865,.515),(.74,.41),(.655,.30)],.029)
    a=spray(t,D,10); E=t.full(1); dripping(t,E,r,[(.30,.485),(.55,.48),(.70,.36),(.79,.46)],.0036)
    a=np.maximum(a,(1-ss(-.001,.0015,E))*.93)*border(t); out("Decal_Arrow",t.rgb((24,22,22))*(1+.1*t.n(5,4,60,1))[...,None],a)
def hand(t,cx,cy,rot,s,mir,seed):
    D=t.full(1); r=rng(seed); c,q=np.cos(rot),np.sin(rot)
    f=lambda x,y:(cx+s*((x*mir)*c-y*q),cy+s*((x*mir)*q+y*c))
    def cap(a,b,w0,w1): t.seg(D,f(*a),f(*b),w0*s,w1*s,pad=.03,wrap=False)
    cap((-.020,-.022),(-.022,.026),.020,.019);cap((.004,-.020),(.004,.030),.019,.018);cap((.024,-.012),(.024,.024),.017,.016)
    cap((-.024,-.030),(.014,-.032),.017,.016); cap((-.036,-.012),(-.053,.022),.0125,.011); cap((-.059,.034),(-.066,.050),.0098,.0085)
    for x,ang,L in((-.026,.20,.98),(-.005,.05,1.09),(.015,-.07,1.02),(.034,-.24,.82)):
        dx,dy=-np.sin(ang),np.cos(ang); y=.050
        for a0,a1,w in((.006,.022,.0088),(.031,.044,.0083),(.053,.064,.0078)):
            cap((x+dx*a0*L,y+dy*a0*L),(x+dx*a1*L,y+dy*a1*L),w,w*.96)
    return D
def Decal_Handprints():
    t=T(.8,W=1024); A=t.full(0); r=rng(3)
    P=[(.24,.56,.22,1.12,1,1.0),(.50,.60,-.18,1.12,-1,.9),(.60,.25,-.42,1.08,-1,.65),(.20,.22,.35,1.05,1,.5)]
    for i,(x,y,ro,s,m,op) in enumerate(P):
        D=hand(t,x,y,ro,s,m,i); n=t.n(20+i,15,300,.7); n2=t.n(30+i,150,640,0)
        a=(1-ss(-.003,.002,D+n*.0009))*np.clip(.62+.30*n+.16*n2+.35*np.exp(-(D/.0035)**2),0,1)
        # downward smear
        sm=sum(np.roll(1-ss(-.002,.003,D),-k*14,0)*(1-k/14)**1.6 for k in range(1,14))/7
        a=np.maximum(a,np.clip(sm,0,1)*ss(-.6,1.8,t.n(40+i,12,250,.5,ay=22))*.75); A=np.maximum(A,a*op)
    out("Decal_Handprints",lerp(C(52,20,15),C(88,36,26),ss(-1,1.5,t.n(50,5,80,1))),A*border(t))
def Decal_Mold():
    t=T(1.0,W=1024); rr=np.sqrt((t.x-.5)**2+(t.y-.5)**2); f=t.n(1,2,60,1.2)*.35+1.0-rr*2.9
    c=ss(-.1,.9,f); sp=t.n(2,22,380,.7); F,_,I,_,_=t.cells(46,46,3); dots=(1-ss(.5,1.05,F/(.0012+.010*(I*7%1)**2)))*(I<.75)
    a=np.maximum(ss(.5,1.8,sp+c*2.0-1.0)*c,dots*ss(-.25,.35,f)*.9); a=np.maximum(a,c*.42)*ss(.49,.36,rr)
    out("Decal_Mold",lerp(C(66,68,46),C(24,25,19),ss(0,1.5,sp+c)),a*.94)
def Decal_Scratches():
    t=T(.7,W=1024); D=t.full(1); r=rng(4); A=t.full(0)
    for g,(x,y,L,an) in enumerate([(.13,.60,.40,-.95),(.36,.62,.46,-1.25),(.28,.30,.22,-.8)]):
        for i in range(4):
            a=an+r.normal(0,.03); p=np.array([x+i*.034,y+[-.02,.012,.016,-.008][i]]); n=16; l=L*r.uniform(.8,1.05)
            for j in range(n):
                a+=r.normal(0,.03); q=p+l/n*C(np.cos(a),np.sin(a)); tt=j/n; w=.0030*np.sin(np.pi*min(1,(tt+.06)*.95))**.6; t.seg(D,p,q,max(w,.0004),pad=.02,wrap=False); p=q
    n=t.n(5,60,700,.4); core=1-ss(-.0002,.0013,D+n*.0006); burr=np.exp(-((D-.0022)/.0012)**2)*ss(-.3,1,n)
    col=lerp(C(196,184,158),C(34,28,22),core); out("Decal_Scratches",col,np.maximum(core*.94,burr*.65)*border(t))
def Decal_Leak():
    t=T(1.5,W=1024); x=t.x/1.5; y=t.y/1.5; env=np.exp(-((x-.5)/.23)**4)*ss(1.0,.95,y)
    f=env*1.5*(y**.8)+t.n(1,1.5,12,1,ay=6)*.22+t.n(2,8,120,.7,ay=35)*.20-.62; w=ss(-.05,.7,f)*env; e=np.exp(-((f-.02)/.05)**2)*env
    run=ss(.4,2,t.n(3,8,150,.6,ay=50))*env*ss(-.3,.5,f)
    a=np.maximum.reduce([w*.62,e*.60,run*.8])*border(t,.05); out("Decal_Leak",lerp(C(112,78,42),C(52,36,22),np.clip(run+.4*w,0,1)),a)
def Decal_Digits():
    t=T(2.5,1.0,2048,1024); t2=t; D=t.full(1); r=rng(6); arc=lambda cx,cy,rx,ry,a0,a1,n=18:[(cx+rx*np.cos(a),cy+ry*np.sin(a)) for a in np.linspace(np.radians(a0),np.radians(a1),n)]
    G={0:[arc(0,0,.10,.155,95,458)],1:[[(-.075,.085),(.01,.155),(.005,-.155)],[(-.07,-.155),(.08,-.152)]],2:[arc(0,.07,.095,.085,165,-35)+[(-.095,-.150),(.10,-.150)]],
    3:[arc(-.01,.078,.088,.076,150,-80)+arc(-.01,-.075,.098,.080,82,-150)],4:[[(.03,.16),(-.105,-.045),(.11,-.04)],[(.045,.05),(.04,-.16)]],5:[[(.09,.152),(-.075,.150),(-.085,.015)]+arc(-.005,-.055,.098,.095,125,-150)],
    6:[[(.06,.155),(-.05,.06)]+arc(0,-.065,.092,.088,150,510)],7:[[(-.095,.150),(.10,.152),(-.02,-.158)]],8:[arc(0,.082,.074,.072,-90,270)+arc(0,-.075,.094,.084,90,-272)],9:[arc(0,.068,.090,.086,-20,340)+[(.085,.05),(.03,-.158)]]}
    E=t.full(1)
    for d,S in G.items():
        cx=.25+.5*(d%5); cy=.75-.5*(d//5)+.012
        for s in S:
            pts=[(cx+x*1.05,cy+y*1.02) for x,y in s]; path(t,D,pts,.0205)
        lo=sorted(pts,key=lambda p:p[1])[:3]; dripping(t,E,r,[(cx+(.043 if d==4 else r.uniform(-.03,.05)),min(p[1] for p in pts)+.004)],.003) if d in(1,2,4,6,0) else None
    a=np.maximum(spray(t,D,60,.009),(1-ss(-.001,.0015,E))*.95)
    cellx=np.minimum(t.x%.5,.5-t.x%.5); celly=np.minimum(t.y%.5,.5-t.y%.5); a*=ss(.004,.03,np.minimum(cellx,celly)); out("Decal_Digits",t.rgb((255,255,255))*(1-.04*np.clip(t.n(7,5,60,1),0,2))[...,None],a)
if __name__=="__main__":
    for n in sys.argv[1:]: globals()[n]()
