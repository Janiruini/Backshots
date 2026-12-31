import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from texlib import *
C=lambda *a: np.array(a,F32)
def edge(x,p): return np.abs((x+p/2)%p-p/2)     # distance to lines at multiples of p
def pores(t,n,seed,rmin,rmax,keep):
    F,_,I,_,_=t.cells(n,int(n*t.hm/t.wm),seed); r=rmin+(rmax-rmin)*((I/keep)%1)**3
    return (1-ss(.7,1.05,F/r))*(I<keep)
def drips(t,seed,lo=5,hi=90,ay=40): return ss(.5,2.4,t.n(seed,lo,hi,.7,ay=ay)+.7*t.n(seed+1,1,8,1,ay=3))
def Concrete():
    t=T(4.0)
    px=np.floor(t.x/2).astype(int)%2; py=np.floor(t.y/2).astype(int)%2; pid=px+2*py
    e=t.n(1,3,60,1)*.0012; lx=edge(t.x+e,2.0); ly=edge(t.y+e,2.0); lh=edge(t.y+e,1.0)
    low=t.n(2,.6,6,1.4); mid=t.n(3,3,90,1.1); fine=t.n(4,60,256,.2); cl=t.n(5,1.2,40,1.5)
    A=t.rgb((141,139,132))*(1+C(.02,-.022,-.012,.016)[pid])[...,None]
    A*=(1+.030*low+.035*mid+.024*fine)[...,None]
    A=lerp(A,A*C(1.12,1.115,1.10),ss(.2,1.8,cl)*.6); A=lerp(A,A*C(.84,.84,.83),ss(.3,1.9,-cl)*.6)
    pr=np.maximum(pores(t,60,6,.001,.0065,.5),pores(t,150,7,.001,.003,.45))*ss(-1.2,.8,t.n(8,1,9,1))
    A=lerp(A,C(74,72,67),pr*.72)
    line=np.maximum(1-ss(.0015,.0050,lx),1-ss(.0015,.0050,ly)); 
    fin=line*ss(-.2,.8,t.n(9,2,20,1))
    A=lerp(A,C(88,86,80),line*.62); A=lerp(A,A*.90,np.maximum(np.exp(-(lx/.03)**2),np.exp(-(ly/.03)**2))*ss(-1,1,mid)*.8)
    # tie holes: 0.5 m from panel borders
    hx=(t.x-.5)%1.0; hx=np.minimum(hx,1-hx); hy=(t.y-.5)%1.0; hy=np.minimum(hy,1-hy); hr=np.sqrt(hx**2+hy**2)
    hole=1-ss(.0105,.0125,hr); ring=np.exp(-((hr-.021)/.006)**2); cone=1-ss(.012,.024,hr)
    A=lerp(A,C(40,38,35),hole*.92); A=lerp(A,A*.80,cone*.6)
    # streaks below holes and joints (y grows up)
    below=((.5+0-t.y)%1.0); st=np.exp(-(hx/(.008+.012*below))**2)*np.exp(-below*2.6)*ss(-.8,1.2,t.n(10,4,90,.8,ay=20))
    A=lerp(A,C(96,82,62),st*.55)
    bj=(-t.y)%2.0; d=drips(t,11); A=lerp(A,C(92,88,78),d*np.exp(-bj*1.3)*.62)
    A=lerp(A,C(178,177,170),drips(t,15,7,110,45)*ss(.3,1.4,t.n(16,.7,5,1))*.42)
    D=t.full(1); r=rng(17)
    for i in range(5): t.crack(D,r,r.random(2)*4,r.choice([1.57,-1.57,.4]),r.uniform(.5,1.4),.0005,.012,branch=.02)
    cr=1-ss(0,.0022,D); A=lerp(A,C(70,68,62),cr*.7)
    h=low*.0012+mid*.0005+fine*.00014-pr*.0030-line*.0015+fin*.0022-hole*.012-cone*.004-cr*.002+C(0,.0012,.0006,-.0006)[pid]
    t.save("Concrete",A,h,0,.20+.02*mid+.10*d*np.exp(-bj)-.1*pr)
def ConcreteFloor():
    t=T(4.0)
    low=t.n(1,.5,5,1.5); mid=t.n(2,3,120,1.0); fine=t.n(3,70,256,.2); sw=t.warp(t.n(4,3,60,.9,ax=5),t.n(5,.5,2,1)*.3,t.n(6,.5,2,1)*.3)
    A=t.rgb((124,122,116))*(1+.030*low+.030*mid+.020*fine+.022*sw)[...,None]
    A=lerp(A,A*C(1.13,1.12,1.10),ss(.2,1.9,t.n(7,.8,30,1.6))*.6)
    agg=pores(t,190,8,.0015,.006,.5)*ss(-.3,1.3,t.n(9,.9,9,1)); A=lerp(A,A*(1+(t.cells(190,190,8)[2][...,None]-.25)*1.1),agg*.5)
    # tyre marks: pairs of curved bands with tread bars
    tyre=t.full(0)
    for (x0,am,ph,sg,w,s) in((.75,.16,.3,1,.085,1.0),(2.35,.22,2.1,1,.085,.8),(3.35,.10,4.0,1,.07,.55)):
        cx=x0+am*np.sin(2*np.pi*t.y/4+ph)
        for o in(-.24,.24):
            dd=np.abs((t.x-cx-o+2)%4-2); b=1-ss(w*.75,w,dd)
            tr=.62+.38*ss(-.25,.25,np.sin(2*np.pi*(t.y*20+dd*14)))
            tyre=np.maximum(tyre,b*tr*s*ss(-.7,1.2,t.n(12+int(x0*10),.7,14,1,ay=2.5)))
    tyre*=ss(-1.6,.6,mid); A=lerp(A,C(48,47,45),tyre*.46)
    # oil
    o=t.n(20,.7,18,1.8); oil=ss(1.75,2.5,o); halo=ss(1.0,2.0,o)
    spl=pores(t,34,21,.004,.022,.3)*ss(.8,1.8,o)
    A=lerp(A,A*C(.80,.77,.71),halo*.6); oil=np.maximum(oil,spl); A=lerp(A,C(46,42,36),oil*.62)
    D=t.full(1); r=rng(22)
    for i in range(6): t.crack(D,r,r.random(2)*4,r.random()*6.28,r.uniform(1.0,2.6),.0007,.014,wander=.34,branch=.018)
    cr=1-ss(0,.0028,D); ch=np.exp(-(np.maximum(D,0)/.010)**2)
    A=lerp(A,A*.86,ch*.7); A=lerp(A,C(42,40,37),cr*.85)
    # saw cut joint each 4 m
    j=np.minimum(edge(t.x,4),edge(t.y,4)); sj=1-ss(.0025,.0042,j); A=lerp(A,C(46,44,41),sj*.88); A=lerp(A,A*.92,np.exp(-(j/.03)**2)*.6)
    sc=t.full(1)
    for i in range(70):
        p=r.random(2)*4; a=r.normal(1.57,.6); L=r.uniform(.05,.5); t.seg(sc,p,p+L*C(np.cos(a),np.sin(a)),.0004,.0002,pad=.006)
    s=1-ss(0,.0022,sc); A=lerp(A,A*1.18,s*.45)
    h=low*.0010+mid*.00022+fine*.00007-cr*.003-sj*.004+agg*.0003-s*.0002
    t.save("ConcreteFloor",A,h,0,np.clip(.40+.05*mid+.05*sw+.28*oil-.10*halo*(1-oil)-.12*tyre-.2*cr-.1*ss(.3,1.8,-low),0,1))
def woodtone(t,seed,off=0,ax=22):
    """grain running along x; off = per-board random field to decorrelate boards"""
    y=t.y+off*7.3; 
    g=t.n(seed,14,240,.55,ax=ax); w=t.n(seed+1,1.2,9,1.4,ax=4)
    ring=np.sin((y*70+w*2.6+off*40)*2*np.pi*.35)
    pore=ss(1.1,2.3,t.n(seed+2,90,900,0,ax=40))
    return g,ring,pore
def ConcreteCeiling():
    t=T(4.0); bw=.125
    r=rng(3); k=np.floor(t.y/bw).astype(int)%32; off=r.random(32)[k]*4; bi=np.floor(((t.x+off)%4)/2).astype(int)
    R=r.random((32,2)).astype(F32)[k,bi]; R2=r.random((32,2)).astype(F32)[k,bi]
    g,ring,pore=woodtone(t,4,0)
    e=t.n(8,3,60,1)*.0007; ly=edge(t.y+e,bw); lx=edge(t.x+off+e,2.0)
    ln=np.maximum(1-ss(.0012,.0042,ly),(1-ss(.0012,.0036,lx)))
    fin=ln*ss(-.1,.7,t.n(9,1.2,18,1,ax=3))
    low=t.n(10,.6,6,1.4); mid=t.n(11,3,90,1.1); fine=t.n(12,60,256,.2)
    A=t.rgb((122,119,111))*(1+(R-.5)*.17+.030*low+.035*mid+.022*fine+.040*g+.018*ring)[...,None]
    A=lerp(A,C(120,104,80),ss(.55,1,R2)*.28)
    A=lerp(A,C(70,68,62),(ln*(1-fin))*.75); A=lerp(A,C(150,148,140),fin*.5)
    pr=np.maximum(pores(t,60,13,.001,.007,.5),pores(t,140,14,.001,.003,.5)); A=lerp(A,C(66,64,58),pr*.72)
    F,_,I,vx,vy=t.cells(9,16,15); kn=np.sqrt((vx*.7)**2+vy**2); kn=(I<.4)*(1-ss(.012,.017,kn)); A=lerp(A,A*.80,kn*.8)
    st=np.clip(tide(t.n(16,.6,20,1.8),1.0,.12),0,1); A=lerp(A,A*C(.74,.69,.60),st*.7)
    A=lerp(A,C(172,170,160),ss(1.2,2.2,t.n(17,1.4,60,1.2))*.45)
    h=(R-.5)*.0032+g*.00030+ring*.00022+mid*.0004+fine*.00012-ln*.0022+fin*.0052-pr*.003-kn*.0008
    t.save("ConcreteCeiling",A,h,0,.16+.12*st)
def PuddleMask():
    t=T(8.0,W=1024); f=t.n(3,.12,1.6,1.5)+.10*t.n(4,1,6,1.2)
    q=np.quantile(f,.75); m=ss(q-.16,q+.16,f); print("puddle coverage",(m>.5).mean(),m.mean()); png(os.path.join(OUT,"PuddleMask.png"),m*255)
def TunnelConcrete():
    t=T(3.0)
    low=t.n(1,.7,7,1.4); mid=t.n(2,4,110,1.0); fine=t.n(3,70,340,.2)
    sp=t.n(4,.9,60,1.45)+.25*t.n(5,8,120,.9); sm=ss(.62,.86,sp); lip=np.exp(-((sp-.70)/.10)**2)
    A=t.rgb((139,123,102))*(1+.045*low+.050*mid+.035*fine)[...,None]
    A=lerp(A,C(172,162,144),ss(.1,1.7,t.n(6,1.4,80,1.2)+.35*fine)*.50)      # chalky bloom
    # exposed aggregate in spalls
    F,F2,I,_,_=t.cells(150,150,7,.95,mid*.0012,fine*.0005); peb=np.sqrt(np.clip(1-(F/.0105)**2,0,1))*(I>.25)
    F_,_,I_,_,_=t.cells(340,340,8,.95); p2=np.sqrt(np.clip(1-(F_/.0042)**2,0,1))
    B=t.rgb((98,82,64))*(1+.10*mid+.07*fine)[...,None]
    B=lerp(B,lerp(C(94,84,72),C(150,136,116),((I*13.7)%1)),ss(.15,.5,peb)*.7); B=B*(.78+.3*np.maximum(peb,p2*.6))[...,None]
    A=lerp(A,A*1.10,lip*(1-sm)*.8); A=lerp(A,B,sm)
    pr=np.maximum(pores(t,70,9,.001,.007,.5),pores(t,170,10,.001,.003,.5)); A=lerp(A,C(70,58,44),pr*.7*(1-sm))
    D=t.full(1); r=rng(11)
    for i in range(9): t.crack(D,r,r.random(2)*3,r.random()*6.28,r.uniform(.6,1.8),.0008,.012,wander=.36,branch=.02)
    cr=1-ss(0,.0026,D); A=lerp(A,C(52,42,32),cr*.85)
    damp=ss(.1,1.3,t.n(12,.5,14,1.5,ay=2.2)+.5*t.n(13,3,60,.8,ay=16)); A=lerp(A,A*C(.60,.57,.52),damp*.75)
    A=lerp(A,C(196,190,176),drips(t,14,6,100,40)*ss(.2,1.3,t.n(18,.7,5,1))*.48)
    A=lerp(A,C(112,72,38),drips(t,20,6,80,40)*ss(.5,1.5,t.n(22,.7,5,1))*.5)
    h=low*.0022+mid*.0009+fine*.00022-sm*.0085+sm*(peb*.0050+p2*.0013)-pr*.003-cr*.003
    t.save("TunnelConcrete",A,h,0,.11+.42*damp*(1-.4*sm)-.03*sm,ns=.85)
def Brick():
    t=T(2.0); bw=.25; bh=2/24; m=.0055
    wx=t.n(1,4,70,1)*.0011; wy=t.n(2,4,70,1)*.0011; X=t.x+wx; Y=t.y+wy
    r=np.floor(Y/bh).astype(int)%24; X=X+(r%2)*bw/2; c=np.floor(X/bw).astype(int)%8
    R=rng(3).random((5,24,8)).astype(F32)[:,r,c]
    fx=np.abs((X%bw)-bw/2)-(bw/2-m-.003)-(R[3]-.5)*.003; fy=np.abs((Y%bh)-bh/2)-(bh/2-m-.003)
    d=np.sqrt(np.maximum(fx,0)**2+np.maximum(fy,0)**2)+np.minimum(np.maximum(fx,fy),0)-.003
    chip=t.n(4,10,120,1.0); d=d+np.maximum(0,chip-1.0)*.0040
    b=1-ss(-.0012,.0010,d); rnd=np.clip(-d/.006,0,1)
    low=t.n(5,.8,7,1.3); mid=t.n(6,6,150,1.0); fine=t.n(7,90,512,.2); lam=t.n(8,20,300,.6,ax=5)
    base=lerp(C(74,50,40),C(44,36,33),R[0]); base=lerp(base,C(98,62,46),(R[1]>.86)*.8); base=lerp(base,C(28,26,26),(R[2]>.78)*.85)
    A=base*(1+.13*mid+.08*fine+.05*lam)[...,None]
    A=lerp(A,A*1.35,np.exp(-((d+.003)/.0022)**2)*.45)
    pr=np.maximum(pores(t,150,9,.0007,.0035,.55),pores(t,60,10,.001,.005,.4)); A=lerp(A,C(22,19,18),pr*b*.7)
    M=t.rgb((94,87,76))*(1+.10*mid+.10*fine)[...,None]; M=lerp(M,C(46,41,36),ss(-.4,1.6,t.n(11,2,60,1.1))*.75)
    A=lerp(M,A,b)
    A=lerp(A,C(24,22,21),ss(.1,1.9,t.n(12,1,40,1.3))*.55)
    A=lerp(A,C(150,144,132),ss(1.0,2.4,t.n(13,2,140,.9)+.3*fine)*.34); A=lerp(A,C(138,132,120),drips(t,14,8,120,40)*ss(.4,1.5,low)*.4)
    damp=ss(.4,1.5,t.n(15,.7,14,1.4,ay=2)); A=lerp(A,A*.66,damp*.6)
    h=b*(.0062*np.sqrt(rnd)+(R[4]-.5)*.0030)+mid*.00045+fine*.00020+lam*.00018-pr*.0014*b+(1-b)*fine*.0002
    t.save("Brick",A,h,0,.17+.32*damp-.06*(1-b))
def TunnelFloor():
    t=T(3.0)
    low=t.n(1,.7,7,1.4); mid=t.n(2,4,110,1.0); fine=t.n(3,80,340,.2)
    A=t.rgb((104,93,79))*(1+.05*low+.055*mid+.035*fine)[...,None]
    A=lerp(A,C(60,50,39),ss(-.2,1.8,t.n(4,1,80,1.25))*.6); A=lerp(A,C(140,130,112),ss(.7,2.0,t.n(5,1.4,90,1.1))*.38)
    F,_,I,_,_=t.cells(120,120,6,.95); gr=np.sqrt(np.clip(1-(F/(.0025+.0045*((I*9)%1)))**2,0,1))*(I<.34)*ss(-.1,1.0,t.n(7,1.2,18,1.2))
    A=lerp(A,lerp(C(70,62,52),C(146,134,116),(I*31)%1),ss(.05,.4,gr)*.85)
    A*=(1-.35*np.clip(t.blur(gr,.003)-gr,0,1)*2)[...,None]
    pr=np.maximum(pores(t,90,8,.0012,.008,.4),pores(t,170,9,.001,.003,.5)); A=lerp(A,C(50,42,33),pr*.7)
    D=t.full(1); r=rng(10)
    for i in range(7): t.crack(D,r,r.random(2)*3,r.random()*6.28,r.uniform(.8,2.2),.0009,.012,wander=.36,branch=.02)
    cr=1-ss(0,.003,D); A=lerp(A,C(34,28,22),cr*.88)
    dn=t.n(11,.6,16,1.6); damp=ss(-.2,1.7,dn); A=lerp(A,A*C(.60,.57,.53),damp*.75); A=lerp(A,A*C(1.12,1.1,1.05),np.exp(-((dn+.05)/.12)**2)*.10)
    h=low*.0018+mid*.0007*(1-.5*damp)+fine*.0002*(1-.6*damp)+gr*.0045-pr*.0022-cr*.0035-damp*.0012
    t.save("TunnelFloor",A,h,0,np.clip(.16+.50*damp-.15*gr,0,1),ns=.85)
if __name__=="__main__":
    for n in sys.argv[1:]: globals()[n]()
