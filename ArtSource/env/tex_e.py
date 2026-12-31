"""Textures of the Terror Hotel and the Electrical Station. First argument may be out=DIR"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import texlib; from texlib import *
import tex_a
C=lambda *a: np.array(a,F32)
def edge(x,p): return np.abs((x+p/2)%p-p/2)
def WallpaperHotel(): tex_a.wallpaper("WallpaperHotel",(44,66,58),(30,46,41),(150,120,62),(16,20,16),False,1.3)
def CarpetHotel():
    """burgundy runner with gold art-deco fans"""
    t=T(2.0); wx=t.n(1,2,18,1.2)*.002; wy=t.n(2,2,18,1.2)*.002; mt=ss(-.2,1.5,t.n(3,1.5,30,1.35)); F1,F2,I,_,_=t.cells(400,400,4,.6,wx,wy); r=np.clip(F1/.0034,0,1); H=np.sqrt(1-r*r)*(.7+.5*I)*(1-.35*mt)+t.n(5,200,700,0)*.06
    x=t.x+wx; y=t.y+wy; best=t.full(1e3); k=t.full(0)
    R=.25                                  # overlapping scales, each filled with rings and rays
    for j in range(-1,18):
        cy=j*R/2; cx=(R if j%2 else 0); dx=(x-cx+R)%(2*R)-R; dy=(y-cy+1.0)%2.0-1.0; d=np.sqrt(dx*dx+dy*dy); m=(d<R)&(dy>=0)&(dy<best); best=np.where(m,dy,best); k=np.where(m,d/R+10*np.floor((np.arctan2(dx,dy)/np.pi+.5)*12)+1000,k)
    q=k-1000; ray=np.floor(q/10+.001); d=q-10*ray; g=np.maximum(1-ss(.012,.02,np.abs(d-.965)),1-ss(.012,.02,np.abs(d-.62))); fan=((ray%2)==0)*ss(.60,.62,d)*0+((ray%2)==0)*(d<.6)*(d>.16)
    base=t.rgb((86,16,20)); A=lerp(base,C(48,9,14),fan*.9); A=lerp(A,C(150,108,46),g); A=lerp(A,C(24,26,34),(d<.16)*1.); A=lerp(A,C(150,108,46),1-ss(.012,.02,np.abs(d-.165)))
    I2=(I*17.31)%1; A*=((1+(I2-.5)*.3)*(.5+.62*np.clip(H,0,1.1)))[...,None]; dirt=ss(.3,1.8,t.n(10,1.5,60,1.35)); A=lerp(A,A*C(.55,.52,.5),dirt*.5); A=lerp(A,A.mean(-1,keepdims=True)*C(1.05,.95,.85),mt*.28)
    damp=ss(.6,1.4,t.n(11,1.,22,1.7)); A=lerp(A,A*.6,damp*.5); h=H*.0015+t.n(8,1,7,1.2)*.0003; t.save("CarpetHotel",A,h,0,.08+.25*damp,ns=.85,ao=np.clip(.4+.7*H,0,1))
def MarbleFloor():
    """black and cream checker, 0.5 m tiles, worn"""
    t=T(2.0); ix=np.floor(t.x/.5).astype(int); iy=np.floor(t.y/.5).astype(int); blk=((ix+iy)%2).astype(F32); idn=(ix%4)+(iy%4)*4; off=rng(3).random((16,2))*2
    n0=t.n(1,1,60,1.25); wv=t.n(2,1.5,40,1.3); wv2=t.n(3,2,60,1.2); v=1-ss(0,.10,np.abs(wv+.35*n0+(idn%5-2)*.35)); v2=1-ss(0,.05,np.abs(wv2+(idn%3-1)*.5))
    cr=t.rgb((178,166,140))*(1+.05*n0)[...,None]; cr=lerp(cr,C(112,92,70),v*.45+v2*.25); bk=t.rgb((22,22,24))*(1+.12*n0)[...,None]; bk=lerp(bk,C(140,132,120),v2*.5+v*.18); A=lerp(cr,bk,blk)
    e=np.minimum(edge(t.x,.5),edge(t.y,.5)); gr=1-ss(.0012,.0028,e); A=lerp(A,C(38,33,27),gr*.9); D=t.full(1); g=rng(8)
    for i in range(7): t.crack(D,g,g.random(2)*2,g.random()*6.28,g.uniform(.25,.7),.0011)
    ck=1-ss(0,.0016,D); A=lerp(A,C(26,22,18),ck*.9); dirt=ss(-.2,1.8,t.n(9,1.2,80,1.3)); A=lerp(A,A*C(.62,.56,.46),dirt*.55); sc=ss(1.2,2.6,t.n(10,20,300,.4,ax=.3)); h=-gr*.0012-ck*.0012+t.n(12,2,20,1.2)*.00012+blk*.0001
    t.save("MarbleFloor",A,h,0,np.clip(.72-.34*dirt-.5*gr-.5*ck-.1*sc,.05,.9),ns=1.2)
def PlasterCeiling():
    """coffered stucco, 1.2 m panels with a rosette"""
    t=T(2.4); P=1.2; ex=edge(t.x,P); ey=edge(t.y,P); e=np.minimum(ex,ey); px=(t.x%P)-P/2; py=(t.y%P)-P/2; r=np.sqrt(px*px+py*py); an=np.arctan2(py,px)
    h=ss(.05,.0,e)*.03+np.exp(-((e-.085)/.014)**2)*.014+np.exp(-((e-.13)/.007)**2)*.008; dent=np.exp(-((e-.108)/.008)**2)*(np.where(ex<ey,np.sin(t.y*2*np.pi/.04),np.sin(t.x*2*np.pi/.04))>0)*.008; h+=t.blur(dent.astype(F32),.0015)
    pet=.12*(.72+.28*np.abs(np.cos(an*4))); h+=ss(0,.05,pet-r)*.02*(.6+.4*np.abs(np.cos(an*4)))+ss(.032,.015,r)*.014+np.exp(-((r-.155)/.008)**2)*.009
    n=t.n(1,2,60,1.2); f=t.n(2,40,300,.4); st=t.n(3,.8,30,1.6); s=tide(st,1.0,.2); A=t.rgb((168,157,132))*(1+.03*n+.02*f)[...,None]; A=lerp(A,A*C(.66,.52,.34),np.clip(s,0,1)*.8); D=t.full(1); g=rng(5)
    for i in range(9): t.crack(D,g,g.random(2)*2.4,g.random()*6.28,g.uniform(.4,1.2),.0014)
    ck=1-ss(0,.002,D); A=lerp(A,C(50,42,32),ck*.8); peel=ss(1.0,1.25,t.n(6,2,40,1.3)+.5*st*0); A=lerp(A,C(118,108,92),peel*.7); A=lerp(A,A*.55,ss(.3,2.2,t.n(7,3,90,1.1))*.35); h=h-ck*.0018-peel*.0012+f*.00015+n*.0004; t.save("PlasterCeiling",A,h,0,.16-.06*peel,ns=1.0,aorad=(.006,.02))
def TreadPlate():
    t=T(1.0); p=.05; u=(t.x+t.y)/2**.5; ix=np.floor(t.x/p); iy=np.floor(t.y/p); fx=(t.x/p-ix-.5)*p; fy=(t.y/p-iy-.5)*p; s=np.where((ix+iy)%2==0,1,-1); a=(fx+s*fy)*.7071; b=(fx-s*fy)*.7071; d=np.sqrt((a/.021)**2+(b/.0058)**2); L=ss(1.1,.55,d); h=L*.0018
    n=t.n(1,3,120,1.0); w=ss(-.2,.9,t.n(2,1,12,1.2)); rust=ss(.35,1.4,t.n(3,2,90,1.2)); A=t.rgb((82,82,80))*(1+.06*n)[...,None]; A=lerp(A,C(150,150,146),L*w*.6); A=lerp(A,C(88,50,28),rust*.7*(1-L*w*.6)); A=lerp(A,C(26,23,20),ss(.2,1.8,t.n(4,3,60,1.2))*.6*(1-L)); D=t.full(1); g=rng(4)
    for i in range(60): q=g.random(2); an=g.random()*6.28; ln=g.uniform(.03,.2); t.seg(D,q,q+ln*np.array([np.cos(an),np.sin(an)]),.0002,pad=.003)
    sc=1-ss(0,.0009,D); A=lerp(A,C(160,160,156),sc*.35); h=h+n*.00004+rust*t.n(5,60,300,.3)*.00008; t.save("TreadPlate",A,h,.85*(1-rust*.8),.52+.14*L*w-.32*rust,ns=1.2)
def Portrait():
    """oil portrait of the owner. Something is wrong with the head."""
    t=T(.8,1.0,1024,1280); x=t.x-.4; y=t.y; n=t.n(1,3,60,1.2); br=t.n(2,20,260,.5,ax=.6,ay=1.2); vg=np.sqrt((x/.42)**2+((y-.56)/.58)**2); A=t.rgb((74,56,34)); A=lerp(A,C(20,16,14),ss(.25,1.1,vg+.08*n)); A=A*(1+.10*n+.06*br)[...,None]
    def blob(cx,cy,rx,ry,s=.02): return ss(s,-s,(np.sqrt(((x-cx)/rx)**2+((y-cy)/ry)**2)-1)*min(rx,ry)+.004*n)
    sh=ss(.012,-.012,np.abs(x)-(.30-.55*np.clip(y-.22,0,.3)**1.0)+.004*n)*(y<.46); A=lerp(A,C(17,16,20),sh); V_=ss(.006,-.006,np.abs(x)-.085*np.clip((y-.2)/.25,0,1))*(y<.45); A=lerp(A,C(150,138,112),V_*.9); A=lerp(A,C(12,11,14),np.maximum(blob(-.032,.425,.032,.018,.005),blob(.032,.425,.032,.018,.005)))
    hd=np.maximum(blob(0,.72,.125,.165),blob(0,.60,.10,.10)); lit=ss(-.12,.10,-x+.4*(y-.62)+.02*n); fc=lerp(C(16,24,42),C(62,86,122),lit*(.7+.2*br)); A=lerp(A,fc,hd)
    for i,(a,b,l) in enumerate([(-.08,-.10,.16),(-.05,-.055,.21),(-.02,-.03,.17),(.01,.02,.24),(.04,.05,.18),(.07,.10,.2)]):
        s=np.clip((.60-y)/l,0,1); cx=a+(b-a)*s*1.6+.012*np.sin(s*7+i*2); tw=.021*(1-s*.8); m=ss(.004,-.004,np.abs(x-cx)-tw)*(y<.6)*(y>.6-l); A=lerp(A,lerp(C(14,20,36),C(70,92,126),ss(tw,-tw,x-cx)*.8),m)
    for s in(-1,1): A=lerp(A,C(10,8,20),blob(s*.058,.655,.034,.026,.006)); A=lerp(A,C(168,104,226),blob(s*.058,.655,.019,.015,.004)); A=lerp(A,C(12,4,20),blob(s*.058,.655,.013,.0035,.002)); A=lerp(A,C(236,214,250),blob(s*.058-.007,.661,.003,.003,.001))
    F1,F2,_,_,_=t.cells(46,58,9,1); ck=ss(.0011,.0002,F2-F1)*ss(-.6,.6,t.n(5,2,20,1)); A=lerp(A,A*.45,ck*.7); A=lerp(A,A*C(1.02,.88,.62),.45); h=br*.00012-ck*.0003+t.n(7,150,400,0)*.00003; t.save("Portrait",A,h,0,.5+.05*br-.2*ck,ns=1)
if __name__=="__main__":
    a=sys.argv[1:]; o=[v[4:] for v in a if v.startswith("out=")]; a=[v for v in a if not v.startswith("out=")]
    if o: texlib.OUT=o[0]
    for v in a: globals()[v]()
