"""Sounds of Level 3 (Electrical Station, the Lineman) and Level 5 (Terror Hotel, the Beast)."""
from lib import *
from loops import wetclick,groan,hum,tube,drip,mid
from foley import thump,burst,mk,click
from creatures import cry,growlv
MAINS=[.5,1.3,.35,.8,.3,.55,.2,.4,.15,.3,.12,.22,.1,.18,.07,.12,.06,.1]
def crackle(d,rate=260,lo=1200,hi=11000,e=None,circ=False):
    y=grains(d,rate,lo,hi,.0012,e,circ,3.)+.6*grains(d,rate*.2,500,6000,.006,e,circ,3.); return y/np.abs(y).max()
def arc(d,f=100,e=None):
    """a standing arc: noise and saw gated at twice the mains frequency"""
    n=N(d); ph=np.cumsum(f*(1+.03*rc(n,14)))/SR; g=np.clip(np.abs(np.sin(np.pi*ph))*1.6-.35,0,1)**2; y=bp(noise(n),700,12000,1)*g+.7*sat(np.sin(PI2*ph)+.5*np.sin(PI2*ph*3+1),3)*g+.5*bp(noise(n)*g,90,600,1); y=unit(y)*np.exp(.35*rc(n,18)); return y*(1 if e is None else e)
@snd('l3_amb',loop=True,rms=-18)
def l3():
    n=N(28); h=ir(1.9,.35,.015,2,size=.05); o=np.stack([hum(n,50,MAINS,.15)*(1+.2*rc(n,.25)) for _ in 'ab']); o=unit(o)+.5*pan(unit(hum(n,60,MAINS[::-1],.2)*(1+.4*rc(n,.2))),.6)*.6; air=np.stack([unit(bp(pink(n),70,700,2,True))*(1+.2*rc(n,.3)) for _ in 'ab']); w=np.zeros((2,n))
    for _ in range(8): p=U(-.9,.9); d=U(.08,.5); add(w,pan(arc(d,100,env(N(d),(0,0),(.01,1),(d*.7,.6),(d,0))),p),U(0,27),U(.1,.35),True); add(w,pan(crackle(.5),p),U(0,27),.6,True)
    for t in(5.5,13.2,22): add(w,pan(thump(48,.5,1.4,900)+0,U(-.7,.7)),t,1.6,True); add(w,pan(strike(metal(U(190,300),8,.1),.35,1/np.arange(1,9),.6),U(-.7,.7)),t+.02,.5,True)
    fan=unit(bp(noise(n),120,900,2,True)*(1+.35*lfo(n,28*11))); w=conv(w,h,True); return .75*o+.4*air+.22*np.stack([fan,np.roll(fan,900)])+.55*w/np.sqrt(np.mean(w*w))*.6
WALTZ=[(0,69,1.),(2,72,.8),(3,71,1.),(5,69,.7),(6,68,1.),(8,71,.7),(9,69,1.2),(12,64,.9),(14,69,.7),(15,72,1.),(17,74,.7),(18,71,1.),(20,68,.7),(21,69,1.2),(24,77,1.),(26,76,.7),(27,74,1.),(29,72,.7),(30,71,1.),(32,74,.7),(33,72,1.),(36,71,.9),(38,69,.7),(39,68,1.),(41,71,.7),(42,69,1.3)]
BASS=[(45,52,57),(45,52,57),(40,56,59),(45,52,60),(45,52,57),(41,57,60),(40,56,62),(45,52,60),(50,57,65),(50,57,65),(45,57,60),(45,57,60),(40,56,62),(40,56,62),(45,52,60),(45,52,57)]
def ballroom(D,beat):
    """an original slow waltz for a small dance band, as an old record a few rooms away"""
    n=N(D); y=np.zeros(n)
    def reed(m,l,g,t,vib=5.2,tl=1.15): k=N(l); f=mid(m)*(1+.008*np.sin(PI2*vib*T(k)+U(0,6))*np.minimum(1,T(k)/.3)); add(y,bp(glot(f,tl,.002,.03,kmax=24),150,3200,1)*env(k,(0,0),(.06,1),(l*.7,.8),(l,0)),t,g,True)
    def pno(m,g,t): add(y,strike(mid(m)*np.arange(1,8)*(1+.0004*np.arange(1,8)**2),1.4/np.arange(1,8)**.5,1/np.arange(1,8)**1.3,1.5,.002),t,g,True)
    for b,m,l in WALTZ: d=l*beat*1.9; reed(m,d,.25,b*beat); reed(m-12,d,.1,b*beat+.02,4.6)
    for i,(a,c,e) in enumerate(BASS): pno(a-12,.8,i*3*beat); pno(a,.3,i*3*beat); [pno(q,.28,(i*3+j)*beat+U(0,.02)) for j in(1,2) for q in(c,e)]
    t=T(n); y=warp(y,SR*(.0016*np.sin(PI2*t*round(D*.55)/D)+.0004*np.sin(PI2*t*round(D*6)/D)),True); return y
@snd('l5_amb',loop=True,rms=-19)
def l5():
    bt=.68; D=48*bt; n=N(D); h=ir(3.2,.2,.05,2,size=.1); m=unit(bp(ballroom(D,bt),220,1500,2,True)); m=conv(np.stack([m,np.roll(m,N(.011))]),h,True); m/=np.sqrt(np.mean(m*m)); m*=np.clip(.75+.35*rc(n,.12),.25,1.3)
    scr=unit(grains(D,30,900,6000,.0006,None,True,4.)); rm=np.stack([unit(bp(brown(n),28,140,2,True))*(1+.3*rc(n,.2)) for _ in 'ab']); wind=unit(resbank(noise(n)*(1+.5*rc(n,.3)),[210,317,433],[14,16,18],[1,.7,.5],True))*np.exp(.5*rc(n,.25)); w=np.zeros((2,n))
    for t in(4.,11.5,19.,26.4): add(w,pan(bp(groan(U(1.2,2.4),U(120,210),U(300,420),1.2),180,1700),U(-.8,.8)),t,.35,True)      # floorboards
    for t in(8.2,23.): p=U(-.8,.8); [add(w,pan(thump(U(80,95),.16,1.2,900),p),t+i*.62,.5,True) for i in range(5)]             # steps upstairs
    w=conv(w,h,True); return .62*m+.05*scr+.42*rm+.13*np.stack([wind,np.roll(wind,N(5))])+.5*w/np.sqrt(np.mean(w*w))*.55
@snd('lineman_loop',loop=True,rms=-17)
def ll():
    n=N(10); y=unit(hum(n,50,MAINS,.3)); y=unit(sat(y*(1+.5*rc(n,2.5)),1.8)); c=crackle(10,90,900,9000,None,True)*3; b=unit(arc(10,100))*np.clip(rc(n,1.6)-.6,0,2); k=N(.3); r=fade(b,.3,.3); br=unit(formant(noise(n)*np.clip(lfo(n,4),0,1)+.4*glot(np.full(n,50.),1.,.02,.3,circ=True),[480,1300,2400],(200,250,300,400,400),True)); return y+.9*c+.45*r+.35*br
@snd('lineman_scream',-1,variants=2)
def ls(i):
    d=(2.6,2.1)[i-1]; n=N(d); f=[(0,60),(.18,410),(d*.45,520 if i==1 else 330),(d*.8,240),(d,55)]; F=[[(0,400),(d*.3,850),(d,420)],[(0,1000),(d*.4,1700),(d,900)],[(0,2500),(d,2400)]]; v=cry(d,f,F,.6,.04,.3,.8,.6,3.4,.4,rough=.9,rf=100); sq=np.sign(np.sin(PI2*np.cumsum(env(n,*[(a,b*.5) for a,b in f]))/SR)); E=env(n,(0,0),(.05,1),(d*.7,.85),(d,0)); y=E*(v+.35*unit(bp(sq,300,5000,1))+.7*unit(arc(d,100))+.3*unit(resbank(v,metal(520,10,.1),50,np.ones(10)))); add(y,burst(.05,400,9000,.03),0,2); return rev(sat(y*.5,1.6),ir(1.8,.4,.02,size=.05),.3)
@snd('lineman_attack',-1)
def la():
    y=mk(1.2); add(y,E_(.5)*cry(.5,[(0,180),(.08,620),(.5,140)],[[(0,500),(.1,950),(.5,500)],[(0,1200),(.5,1100)],[(0,2600),(.5,2400)]],.5,.05,.3,.85,.7,3.6,.3,rough=.8,rf=100),0,.6); add(y,zapv(.55),.1,1.1); add(y,thump(62,.3,1.2,800),.1,1.5); return rev(y,ir(.9,.4,.01),.2)
def E_(d): return env(N(d),(0,0),(.03,1),(d*.6,.8),(d,0))
def zapv(d):
    n=N(d); y=1.2*unit(arc(d,110))*env(n,(0,1),(d*.5,.7),(d,0)); add(y,burst(.04,800,14000,.02),0,5); return y+crackle(d,900,1500,14000,env(n,(0,1),(d,.1)))*2
@snd('zap',-1)
def zap():
    y=mk(2.4); add(y,burst(.09,60,14000,.07),0,5); add(y,thump(42,.9,1.4,600),0,3); add(y,zapv(1.15),.01,1.4)
    for t in(.18,.41,.62,.95): add(y,burst(.03,900,14000,.018),t,U(1.5,3)); add(y,zapv(.18),t,.9)
    add(y,crackle(1.2,120)*env(N(1.2),(0,1),(1.2,0)),1.1,.9); return rev(sat(y*.35,1.5),ir(2.2,.45,.015,size=.07),.35)
@snd('trap_charge',-3)
def tc():
    d=1.3; n=N(d); f=env(n,(0,90),(.9,1500),(d,2600)); y=np.sin(PI2*np.cumsum(f)/SR)+.5*np.sin(PI2*np.cumsum(f*1.5)/SR)+.25*np.sin(PI2*np.cumsum(f*2.02)/SR); y=sat(y*(1+.4*np.sin(PI2*100*T(n))),1.6)*env(n,(0,.05),(1.1,1),(d,.3)); add(y,strike(metal(260,8,.1),.25,1/np.arange(1,9),.4),0,1.4); add(y,thump(90,.2,1,1500),0,1.8); return rev(y+unit(hum(n,50,MAINS,.1))*.4*env(n,(0,0),(d,1)),ir(.8,.4,.01),.15)
@snd('siren_horn',-2)
def sh():
    d=3.2; n=N(d); f=env(n,(0,110),(.9,430),(2.2,445),(d,120)); y=unit(sat(glot(f,.9,.003,.03,kmax=40),1.6)); y=bp(y,350,4200,2)*env(n,(0,0),(.4,.9),(2.3,1),(d,0)); return rev(y,ir(3.,.35,.03,2,size=.1).mean(0),.45)
@snd('beast_loop',loop=True,rms=-17)
def bl():
    n=N(12); y=np.zeros(n)
    for k in range(3):
        for off,d,s in((0,1.7,1.),(1.9,1.9,.78)): m=N(d); q=.8*unit(growlv(d,[(0,34),(d*.5,44 if s==1 else 38),(d,31)],.72*s,17,.8))+.7*unit(formant(noise(m),[330*s,900*s,2100],(160,220,300,400,400))); add(y,q*env(m,(0,0),(d*.45,1),(d,0)),k*4+off,1,True)
    for _ in range(60): add(y,wetclick(),U(0,12),U(.3,1.1),True)
    for _ in range(7): add(y,bp(drip(U(180,420)),80,2500),U(0,12),1.6,True)
    return y
@snd('beast_roar',-1,variants=2)
def bro(i):
    d=(3.4,2.8)[i-1]; n=N(d); f=[(0,38),(.4,92),(d*.45,118 if i==1 else 84),(d*.8,70),(d,30)]; F=[[(0,260),(d*.35,620),(d,260)],[(0,600),(d*.4,1050),(d,560)],[(0,2100),(d,2000)]]; E=env(n,(0,0),(.25,.9),(d*.55,1),(d,0)); y=E*(cry(d,f,F,.9,.05,.4,.62,.45,3.2,0,rough=.7,rf=23)+.7*cry(d,[(t,v*.5) for t,v in f],F,.9,.05,.4,.5,.4,3.5)+.4*cry(d,[(t,v*4.02) for t,v in f],F,.4,.03,.2,1.1,.3,2.,.3))
    wh=np.zeros(n); g=np.cumsum(env(n,(0,520),(d*.5,310),(d,190))*(1+.03*rc(n,4)))/SR; wh=np.sin(PI2*g)+.4*np.sin(PI2*g*2.01); y+=.35*E*wh; [add(y,wetclick(),U(.1,d-.2),.7) for _ in range(40)]; add(y,thump(34,.9,1,300),.1,2.); return rev(sat(y*.5,1.4),ir(3.6,.3,.03,size=.09),.42)
@snd('beast_attack',-1)
def ba():
    y=mk(1.3); add(y,burst(.22,250,4000,.14,.05,1),0,1.); add(y,E_(.8)*cry(.8,[(0,60),(.1,170),(.8,45)],[[(0,350),(.12,760),(.8,320)],[(0,900),(.8,800)],[(0,2300),(.8,2100)]],.9,.05,.4,.65,.6,3.6,0,rough=.8,rf=31),.03,.9); add(y,thump(52,.35,1.3,700),.2,2.); [add(y,wetclick(),.15+U(0,.6),1.) for _ in range(34)]; return rev(y,ir(1.2,.35,.01),.22)
@snd('beast_warp',-2)
def bw():
    d=2.2; n=N(d); y=np.zeros(n)
    for f,g in((55,1),(61.7,.8),(92.5,.6),(130.8,.6),(185,.4),(277,.3)): ph=np.cumsum(f*env(n,(0,.6),(1.2,1.5),(d,.5)))/SR; y+=g*np.sin(PI2*ph+2*np.sin(PI2*ph*.503))
    y=unit(y)*env(n,(0,0),(1.15,1),(1.25,.25),(d,0)); y+=unit(bp(noise(n),200,3500,1))*env(n,(0,0),(1.15,.7),(1.22,.05),(d,0)); add(y,thump(38,.8,1,300),1.15,3); return rev(y,ir(2.6,.3,.02,size=.08),.4)
def fire(d,circ=False): n=N(d); return .7*unit(bp(brown(n),40,420,2,True)*np.exp(.3*rc(n,6)))+.3*unit(bp(noise(n),500,5000,1,True))*np.exp(.3*rc(n,9))+4*crackle(d,14,700,8000,None,circ)
@snd('fire_loop',loop=True,rms=-18)
def fl(): return fire(12,True)
@snd('fire_ignite',-2)
def fi():
    y=mk(2.2); m=N(.4); add(y,bp(noise(m),2500,9000,1)*env(m,(0,0),(.05,1),(.4,0)),0,.5); add(y,unit(bp(noise(N(1.7)),45,900,1))*env(N(1.7),(0,0),(.22,1),(.6,.55),(1.7,0)),.3,1.); add(y,fire(1.8)*env(N(1.8),(0,0),(.5,1),(1.8,0)),.35,.7); return rev(y,ir(.8,.35,.01),.15)
@snd('key_pickup',-3)
def kp():
    y=mk(1.)
    for t,f in((0,2900),(.05,3700),(.12,2500),(.19,4300),(.3,3300)): add(y,strike(f*np.array([1,1.51,2.27,3.1]),[.3,.2,.12,.08],[1,.6,.4,.2],.5),t,U(.5,1))
    return rev(y,ir(.6,.5,.01),.12)
