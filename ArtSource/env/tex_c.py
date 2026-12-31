import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from texlib import *
from tex_b import C,edge,pores,drips,woodtone
def rustcol(t,s):
    a=t.n(s,3,90,1.0); b=t.n(s+1,30,700,.55); c=t.n(s+2,6,220,.8)
    R=lerp(C(84,50,34),C(122,74,44),ss(-1,1.3,a)); R=lerp(R,C(58,34,25),ss(.2,1.6,c)*.75); R=lerp(R,C(152,100,62),ss(1.0,2.2,b+.4*a)*.55)
    return R*(1+.12*b)[...,None], b*.00016+c*.00022
def painted(name,col,dark,seed,thr,smooth,primer,chips=1.0,rough=1.0):
    t=T(1.0)
    f=t.n(seed,1.6,80,1.35)+.30*t.n(seed+1,18,400,.8)
    rust=ss(thr,thr+.10,f); blis=ss(thr-.45,thr,f)*(1-rust)
    F,_,I,_,_=t.cells(34,34,seed+2,1,t.n(seed+3,20,200,.7)*.0028,t.n(seed+4,20,200,.7)*.0028)
    ch=(1-ss(.85,1.0,F/(.0012+.0085*((I*7)%1)**2.5)))*(I<.42*chips)
    low=t.n(seed+5,1,9,1.2); mid=t.n(seed+6,8,200,.8); peel=t.n(seed+7,70,300,.3)
    A=t.rgb(col)*(1+.022*low+.022*mid+.010*peel)[...,None]
    A=lerp(A,C(*dark),ss(.1,2.2,t.n(seed+8,2,130,1.1))*.42); A=lerp(A,C(*dark)*.8,drips(t,seed+9,8,160,30)*.35)
    D=t.full(1); r=rng(seed+11)
    for i in range(60):
        p=r.random(2); a=r.random()*6.28; L=r.uniform(.01,.10); t.seg(D,p,p+L*C(np.cos(a),np.sin(a)),.00015,.00005,pad=.002)
    s=1-ss(0,.0005,D); A=lerp(A,A*1.35+8,s*.5)
    R,hr=rustcol(t,seed+20)
    cedge=np.exp(-((F-(.0012+.0085*((I*7)%1)**2.5)*1.15)/.0008)**2)*(I<.42*chips)
    A=lerp(A,C(*primer),ch*.0+cedge*.55); A=lerp(A,R*.72,ch)
    A=lerp(A,C(120,72,40),blis*.40); A=lerp(A,R,rust)
    below=t.warp(np.maximum(rust,ch),0,.012)+t.warp(rust,0,.03); A=lerp(A,C(118,70,38),np.clip(t.blur(below,.0012,.014),0,1)*(1-rust)*.35)
    bare=np.maximum(rust,ch)
    h=(1-bare)*(.00028+blis*.00035*(1+.5*mid))+bare*hr*rough+peel*.000012+low*.00025-s*.00004
    t.save(name,A,h,.12*ch*(1-rust),smooth*(1-bare)+.14*bare+.03*mid-.12*blis,aorad=(.002,.006))
def PipeMetal(): painted("PipeMetal",(122,121,112),(70,62,50),100,1.45,.42,(150,146,136),1.0)
def PaintedGreen(): painted("PaintedGreen",(70,97,78),(38,42,32),200,1.55,.46,(150,148,132),1.5)
def RustMetal():
    t=T(1.0); R,h=rustcol(t,300); f=t.n(305,1.5,120,1.2)
    A=lerp(R,C(66,60,56),ss(1.0,1.5,f)*.75); A=lerp(A,C(46,28,22),ss(.4,1.8,t.n(306,2,60,1.2))*.6); A=lerp(A,C(168,96,46),drips(t,307,6,120,25)*.45)
    fl=t.n(309,8,90,1.0); fk=ss(.4,.65,fl); pit=pores(t,130,310,.0008,.0034,.5)
    A=lerp(A,A*.55,np.exp(-((fl-.42)/.09)**2)*.6); A=lerp(A,C(36,22,18),pit*.7)
    t.save("RustMetal",A,h*1.6+fk*.0005-pit*.0008,.35*ss(1.0,1.5,f),.16+.16*ss(1.0,1.5,f),aorad=(.002,.006))
def DarkMetal():
    t=T(1.0); br=t.n(400,30,1024,.25,ax=60); b2=t.n(401,8,400,.6,ax=25); low=t.n(402,1.2,10,1.2); mid=t.n(403,5,200,.9)
    A=t.rgb((92,91,90))*(1+.055*br+.040*b2+.030*low+.03*mid)[...,None]
    dirt=ss(.2,2.0,t.n(404,1.6,140,1.15)); A=lerp(A,C(48,43,37),dirt*.62)
    ru=ss(1.8,2.3,t.n(405,3,200,.9)); A=lerp(A,C(104,64,40),ru*.7)
    D=t.full(1); r=rng(406)
    for i in range(90):
        p=r.random(2); a=r.normal(0,.5)+r.choice([0,0,1.2]); L=r.uniform(.02,.2); t.seg(D,p,p+L*C(np.cos(a),np.sin(a)),.00015,.00005,pad=.002)
    s=1-ss(0,.0005,D); A=lerp(A,C(138,137,134),s*.5)
    t.save("DarkMetal",A,br*.000009+b2*.00001+low*.0002-s*.00004+ru*mid*.00006,np.clip(.92-.55*dirt-.8*ru,0,1),np.clip(.52+.03*br+.05*low-.26*dirt-.3*ru,0,1),aorad=(.002,.006))
def Insulation():
    t=T(1.0); wx=t.n(500,2,30,1.2); wy=t.n(501,2,30,1.2); n=300
    X=t.x+wx*.0012;Y=t.y+wy*.0012
    cx=np.sin(2*np.pi*X*n);cy=np.sin(2*np.pi*Y*n); chk=np.sign(np.sin(np.pi*X*n)*np.sin(np.pi*Y*n))
    wv=np.where(chk>0,np.abs(np.sin(np.pi*Y*n)),np.abs(np.sin(np.pi*X*n)))
    low=t.n(502,1.2,10,1.2);mid=t.n(503,6,150,.9);fine=t.n(504,150,1000,0)
    # spiral lap of the canvas wrap, one turn per 0.25 m
    lap=((t.y-.25*t.x+wy*.003)%.25); lh=ss(0,.003,lap)*(1-ss(.0,.25,lap)); ll=1-ss(0,.0025,np.minimum(lap,.25-lap))
    wr=t.n(505,5,40,1.0,ax=5)
    A=t.rgb((176,166,142))*(1+.10*(wv-.6)+.03*low+.035*mid+.03*fine+.025*wr)[...,None]
    A=lerp(A,C(118,98,68),ss(.1,2,t.n(506,1.3,90,1.3))*.50); A=lerp(A,C(78,64,46),ll*.55); A=lerp(A,C(96,70,42),np.clip(tide(t.n(507,1.2,40,1.7),1.2,.12),0,1)*.45)
    band=np.minimum(np.abs(t.y+wy*.002-.25),np.abs(t.y+wy*.002-.75)); bm=1-ss(.0245,.0255,band)
    B=t.rgb((150,150,146))*(1+.05*mid+.05*wr+.03*t.n(508,20,500,.4,ax=20))[...,None]; B=lerp(B,C(92,80,62),ss(.1,2,t.n(509,3,150,1))*.55)
    A=lerp(A,B,bm); A=lerp(A,C(70,58,42),np.exp(-((band-.0262)/.0016)**2)*.6)
    h=wv*.00035*(1-.8*bm)+fine*.00003+wr*.0008+low*.0010+lh*.0016*(1-bm)+bm*.0008
    t.save("Insulation",A,h,0,.10+.30*bm,aorad=(.002,.006))
def WoodCrate():
    t=T(1.0); bw=.2; k=np.floor(t.y/bw).astype(int)%5; r=rng(600); R=r.random((4,5)).astype(F32)[:,k]; Y=t.y%bw
    wob=t.n(601,1,20,1.2)*.0009; e=np.minimum(Y,bw-Y)+wob
    # knots as warp centres
    kx=[];ty=t.y*1.0; w=t.n(602,.9,8,1.4,ax=3)*.012+t.n(611,4,40,1.2,ax=5)*.0025; K=t.full(0)
    for i in range(7):
        cx,cy=r.random(),(i%5)*bw+r.uniform(.05,.15); dx=(t.x-cx+.5)%1-.5; dy=t.y-cy; q=np.exp(-((dx/.05)**2+(dy/.022)**2)); s=np.exp(-((dx/.011)**2+(dy/.009)**2)*1.0)
        same=(k==i%5); w=w+np.where(same,q*np.sign(dy+1e-6)*.014*(1-np.exp(-(dy/.006)**2)),0); K=np.maximum(K,np.where(same,s,0))
    yy=t.y+w+R[0]*3; fr=60+30*R[1]; ph=(yy*fr)%1; ring=ph**2.2*(1-ss(.92,1,ph))
    g=t.n(603,25,700,.45,ax=30); g2=t.n(604,10,200,.8,ax=14); pore=ss(1.2,2.4,t.n(605,120,1000,0,ax=45)); mid=t.n(606,3,120,1.0)
    A=lerp(C(182,146,98),C(134,95,56),ring*.75)*(.86+.24*R[2])[...,None]; A=lerp(A,A*C(.95,.97,1.0),R[3])
    A*=(1+.05*g+.04*g2+.02*mid)[...,None]; A=lerp(A,C(92,62,36),pore*.35); A=lerp(A,C(70,40,22),ss(.25,.8,K)*.85)
    A=lerp(A,C(94,84,68),ss(-.1,2,t.n(607,1.2,90,1.2))*.48); 
    gap=1-ss(.0012,.0026,e); A=lerp(A,A*.62,(1-ss(.0026,.010,e))*.5); A=lerp(A,C(26,19,13),gap*.95)
    # nails at both plank ends (0.03 from u=0/1)
    nx=np.abs(edge(t.x,1.0)-.035); ny=np.abs(np.abs(Y-bw/2)-.055); nr=np.sqrt(nx**2+ny**2); nl=1-ss(.0030,.0036,nr); A=lerp(A,C(58,46,38),np.exp(-(nr/.007)**2)*.6); A=lerp(A,C(92,84,76),nl)
    D=t.full(1)
    for i in range(16):
        p=np.array([r.random(),r.integers(0,5)*bw+r.uniform(.03,.17)])
        for j in range(8): q=p+C(.018,r.normal(0,.0012)); t.seg(D,p,q,.0005*(1-j/9),pad=.003); p=q
    sp=1-ss(0,.0008,D); A=lerp(A,C(48,32,20),sp*.8)
    h=-ring*.00022+g*.00010+g2*.00012-pore*.00012-gap*.006-sp*.0012+(R[2]-.5)*.0012-nl*.0006+np.clip(e/.006,0,1)*.0010+K*.0004
    t.save("WoodCrate",A,h,nl*.6,.22+.04*g2+.15*nl-.1*gap,aorad=(.002,.006))
def BlackRubber():
    t=T(1.0,W=512); m=t.n(700,5,120,.9); f=t.n(701,60,256,0); d=ss(.0,2,t.n(702,1.4,60,1.2))
    A=t.rgb((31,31,32))*(1+.05*m+.06*f)[...,None]; A=lerp(A,C(74,70,63),d*.35); t.save("BlackRubber",A,f*.00016+m*.0001,0,.30-.12*d+.02*m,aorad=(.006,))
def WhitePlastic():
    t=T(1.0,W=512); m=t.n(710,3,60,1); f=t.n(711,60,256,0); d=ss(.2,2,t.n(712,1.4,90,1.1))
    A=t.rgb((214,206,180))*(1+.012*m+.010*f)[...,None]; A=lerp(A,C(176,158,116),d*.45); t.save("WhitePlastic",A,f*.00005+m*.00008,0,.48-.14*d,aorad=(.006,))
def DoorWood():
    t=T(1.0,2.0,1024,2048)
    # cathedral veneer, grain along y: two book-matched leaves
    xm=np.abs(t.x-.5); lf=(t.x>.5)
    w=t.n(800,.7,5,1.5,ay=4); w=np.where(lf,w,w[:,::-1]); g=t.n(801,20,500,.5,ay=35); g2=t.n(802,8,120,.9,ay=16); pore=ss(1.0,2.3,t.n(803,60,512,0,ay=30))
    yc=np.cos(2*np.pi*t.y/2); d=np.sqrt((xm-.24)**2*30+(.22*yc+.5)**2)+w*.035
    ph=(d*17)%1; ring=ph**1.8*(1-ss(.9,1,ph))
    A=lerp(C(132,88,54),C(92,56,32),ring*.7)*(1+.055*g+.045*g2+.02*t.n(804,1,20,1.1))[...,None]; A=lerp(A,C(54,32,19),pore*.42)
    A=lerp(A,C(70,45,28),(1-ss(.0004,.0014,np.abs(t.x-.5)))*.6)
    A=lerp(A,A*C(.70,.68,.64),ss(.3,2.2,t.n(805,1,60,1.2))*.5)
    kick=1-ss(.02,.45,np.minimum(t.y,2-t.y)+.05*t.n(806,2,40,1)); A=lerp(A,A*.72,kick*.5)
    D=t.full(1); r=rng(807)
    for i in range(70):
        p=np.array([r.random(),r.random()*2]); a=r.normal(1.57,.7); L=r.uniform(.02,.16); t.seg(D,p,p+L*C(np.cos(a),np.sin(a)),.0003,.0001,pad=.004)
    s=1-ss(0,.0011,D); A=lerp(A,C(158,118,80),s*.4)
    t.save("DoorWood",A,-pore*.00010+g*.00003-ring*.00003-s*.00006,0,.46+.03*g2-.16*kick-.10*s,aorad=(.003,))
def Noise():
    ch=[]
    for i in range(4):
        t=T(1.0,W=512); a=sum(t.n(900+i*10+o,3*2**o,5*2**o,0)*.5**o for o in range(6)); s=np.argsort(np.argsort(a,None)).reshape(a.shape)/a.size
        z=a/a.std(); ch.append(np.clip(.5+z*.19,0,1))
    png(os.path.join(OUT,"Noise.png"),np.stack(ch,-1)*255)
    t=T(1.0,W=512); g=t.n(950,40,400,0)*.75+t.n(951,150,900,0)*.45; png(os.path.join(OUT,"Grain.png"),127.5+g/g.std()*34)
def Cardboard():
    t=T(1.0,W=1024); fl=np.sin(2*np.pi*t.y*150+t.n(1,2,10,1)*.3); low=t.n(2,1.2,12,1.2); mid=t.n(3,5,200,.9); f=t.n(4,60,512,.2,ax=3); d=ss(.4,2.2,t.n(5,1.4,90,1.2))
    A=t.rgb((166,128,84))*(1+.020*fl+.025*low+.03*mid+.035*f)[...,None]; A=lerp(A,C(110,82,54),d*.5); A=lerp(A,A*C(.7,.65,.6),np.clip(tide(t.n(6,1.2,40,1.7),1.3,.12),0,1)*.5)
    wr=t.n(7,4,60,1.1); t.save("Cardboard",A,fl*.00005+wr*.0005+f*.00003,0,.16,aorad=(.004,))
if __name__=="__main__":
    for n in sys.argv[1:]: globals()[n]()
