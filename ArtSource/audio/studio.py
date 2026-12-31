"""Sounds of Level 4 (The Video Shoot)."""
from lib import *
from loops import hum,mid
from foley import thump,burst,mk,click,cloth
@snd('l4_amb',loop=True,rms=-20)
def l4():
    """dead quiet stage: air conditioning, dimmer buzz, an elevator tune two rooms away"""
    n=N(32); air=np.stack([unit(bp(pink(n),60,900,1,True))*(1+.15*rc(n,.2)) for _ in 'ab']); b=unit(hum(n,50,[.2,1.,.3,.7,.2,.5,.15,.35,.1,.2],.12))*(1+.3*rc(n,.3)); y=np.zeros(n); q=32/64
    ch=[(57,60,64,67),(62,65,69,72),(55,59,62,65),(60,64,67,71)]
    for bar in range(8):
        c=ch[bar%4]
        for k in range(8):
            t=bar*4+k*.5; m=(c[k%4]+(12 if k in(2,5,7) else 0)); d=N(1.4); f=mid(m); z=(np.sin(PI2*f*T(d))+.35*np.sin(PI2*2*f*T(d))*np.exp(-T(d)*5))*np.exp(-T(d)*2.6)*np.minimum(1,T(d)/.006); add(y,z,t+U(0,.012),(1. if k%2==0 else .6),True)
        add(y,np.sin(PI2*mid(c[0]-12)*T(N(1.9)))*np.exp(-T(N(1.9))*1.4)*np.minimum(1,T(N(1.9))/.01),bar*4,1.2,True); add(y,np.sin(PI2*mid(c[0]-5)*T(N(1.5)))*np.exp(-T(N(1.5))*1.8)*np.minimum(1,T(N(1.5))/.01),bar*4+2,.9,True)
    w=conv(bp(warp(y,20*np.sin(PI2*np.arange(n)/n*9),True),180,1500,2,True),ir(1.3,.3,.03,2,size=.06),True); return .8*air+.20*np.stack([b,np.roll(b,1200)])+.42*w/np.sqrt(np.mean(w*w))
@snd('camera_loop',loop=True,rms=-20)
def cl():
    """film transport: 24 claws a second and a small motor"""
    n=N(4); y=np.zeros(n)
    for i in range(96): add(y,burst(.016,900,7000,.006,.0002),i/24+U(-.0008,.0008),(1 if i%2 else .7)*U(.8,1.1),True); add(y,strike(np.array([1450,2300])*U(.98,1.02),[.012,.008],[.5,.4],.02,.0002),i/24+.012,.5,True)
    return unit(y)+.5*unit(hum(n,96,[1,.6,.8,.3,.5,.2,.3],.4))+.12*unit(bp(noise(n),2500,8000,1,True))
@snd('rec_beep',-8)
def rb():
    y=mk(.75)
    for t,f in((0,1870),(.17,1870),(.34,2490)): d=N(.09 if f<2000 else .2); add(y,(np.sin(PI2*f*T(d))+.2*np.sin(PI2*3*f*T(d)))*env(d,(0,0),(.004,1),(d/SR-.01,.9),(d/SR,0)),t,.6)
    return rev(y,ir(.35,.4,.004),.12)
@snd('camera_snap',-2)
def cs():
    """shutter, flash bulb, and the capacitor whining up again"""
    y=mk(1.5); add(y,click(2400,.012,1.),0,1.); add(y,burst(.05,500,9000,.02,.0002),.004,1.3); add(y,click(1500,.018,1.2),.07,1.); add(y,thump(90,.12,.8,900),.002,.8); n=N(1.3); f=env(n,(0,2100),(1.3,6900)); add(y,np.sin(PI2*np.cumsum(f)/SR)*env(n,(0,0),(.1,.5),(1.,.35),(1.3,0)),.12,.10); return rev(y,ir(.5,.4,.005),.2)
@snd('kiss',-2,variants=3)
def kiss(i):
    """a cartoon smack: puckered hum, suction, wet pop, happy sigh"""
    y=mk(1.3); a=(.20,.32,.14)[i-1]; p=(330,390,290)[i-1]
    add(y,speak([('m',a,.9),('w',.05,.8)],[(0,p*.85),(a,p*1.12)],1.2,.08,scale=1.12),0,.22)
    t=a+.06; n=N(.085); f=env(n,(0,520),(.05,1500+200*i),(.085,2300)); s=np.sin(PI2*np.cumsum(f)/SR)*env(n,(0,0),(.012,.35),(.07,1),(.085,0)); add(y,s,t,.55); add(y,bp(noise(n),900,5200,1)*env(n,(0,0),(.06,.7),(.085,0)),t,.35)
    q=t+.082; add(y,strike(np.array([720,1310,2150,3300])*(1+.06*i),[.05,.035,.02,.012],[1,.8,.5,.3],.09,.0002,glide=500),q,1.); add(y,burst(.03,900,9000,.008,.0001),q,.9); add(y,burst(.05,1500,6000,.02,.001),q+.02,.22)
    add(y,speak([('a',.20,1),('h',.10,.4)],[(0,p*1.35),(.2,p*.95)],1.3,.25,scale=1.12),q+.03,.24); return rev(y,ir(.3,.4,.004),.14)
@snd('clapper',-3)
def cp():
    y=mk(.8); add(y,burst(.05,400,8000,.016,.0001),0,1.5); add(y,strike(np.array([610,1180,1930,2900]),[.05,.04,.03,.02],[1,.9,.6,.4],.09,.0001),0,1.1); add(y,click(1800,.012,.5),.045,.25); return rev(y,ir(.7,.4,.01,size=.04),.3)
