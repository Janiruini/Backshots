"""Textures of The Video Shoot (Level 4): black leather and acoustic foam."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import texlib; from texlib import *
C=lambda *a: np.array(a,F32)
def Leather():
    """black couch leather, 1 m: pebbled grain, soft creases, worn grey where people sat"""
    t=T(1.0); wx=t.n(1,4,40,1.1)*.0012; wy=t.n(2,4,40,1.1)*.0012; F1,F2,I,_,_=t.cells(230,230,3,.95,wx,wy); g=ss(0,.0013,F2-F1)
    cr=t.n(4,2,26,1.25,ax=.6); cr2=t.n(5,5,60,1.2,ay=.6); c=(1-ss(0,.07,np.abs(cr)))*ss(-.2,.8,t.n(6,1,8,1.2))+.6*(1-ss(0,.05,np.abs(cr2)))*ss(0,1,t.n(7,1,10,1.2))
    c=np.clip(c,0,1); wear=ss(.2,1.7,t.n(8,1,24,1.3)); A=t.rgb((21,20,21))*(1+.10*(I-.5))[...,None]; A=lerp(A,C(52,49,47),wear*g*.42); A=lerp(A,C(9,8,8),(1-g)*.6+c*.35)
    h=g*.00016+t.n(9,3,30,1.2)*.00025-c*.0007; t.save("Leather",A,h,0,np.clip(.66-.20*wear-.16*(1-g)-.12*c+.03*t.n(10,20,200,.5),.15,.9),ns=1.2)
def FoamWall():
    """charcoal acoustic wedges, 0.5 m tiles turned against each other, 2 m"""
    t=T(2.0); P=.5; ix=np.floor(t.x/P).astype(int); iy=np.floor(t.y/P).astype(int); u=np.where((ix+iy)%2==0,t.x,t.y); w=.0625; v=np.abs((u%w)/w-.5)*2; pro=1-v
    e=np.minimum(np.abs((t.x+P/2)%P-P/2),np.abs((t.y+P/2)%P-P/2)); gap=1-ss(.001,.004,e); idn=rng(5).random((4,4)).astype(F32)[iy%4,ix%4]
    po=t.n(2,150,500,.1); A=t.rgb((43,43,47))*(.72+.5*pro+.18*(idn-.5)+.05*po)[...,None]; A=lerp(A,C(10,10,11),gap); dust=ss(.3,1.8,t.n(3,1,40,1.3)); A=lerp(A,C(84,79,70),dust*.16*pro); torn=ss(1.75,1.95,t.n(4,2,30,1.3)); A=lerp(A,C(116,96,58),torn*.8)
    h=(pro*.022+.004*(idn-.5))*(1-torn*.7)-gap*.006+po*.0002; t.save("FoamWall",A,h,0,.10,ns=.8,ao=np.clip(.38+.66*pro,0,1)*(1-gap*.6))
if __name__=="__main__":
    for v in sys.argv[sys.argv.index("--")+1:]: globals()[v]()
