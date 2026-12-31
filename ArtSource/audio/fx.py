from lib import *
from foley import *
from creatures import cry
from loops import mid
def chord(ms,d,tl=1.3,lp=1800,det=.004,att=.02,kmax=24):
    n=N(d); y=np.zeros((2,n))
    for m in ms:
        for v in(-1,0,1): y+=pan(glot(np.full(n,mid(m)*(1+v*det+U(-.0006,.0006))),tl,.001,.01,kmax=kmax),v*.6)
    return bp(y,None,lp,1)*env(n,(0,0),(att,1),(d*.4,.6),(d,0))
def st(d): return np.zeros((2,N(d)))
def mono(x): return x.mean(0)
@snd('noclip_whoosh',-2)
def nw():
    d=1.9; n=N(d); f=env(n,(0,250),(.75,3800),(1.05,900),(d,120)); e=env(n,(0,0),(.7,1),(.95,.7),(d,0)); s=noise(n)
    y=unit(tvf(s,lambda c,q:1/(1+((q[None]-f[c][:,None])/(f[c][:,None]*.4))**2))*e); y=y+.8*warp(y,-(.004+.0035*np.sin(PI2*1.3*T(n)))*SR)-.6*warp(y,-(.009+.006*np.sin(PI2*.9*T(n)))*SR)
    g=glot(env(n,(0,60),(.8,420),(1.05,110),(d,35)),.6,.02,.1,.4,kmax=60)*e; y=unit(y)+.6*unit(g)
    q=y.copy(); h=14; k=n//h*h; dq=np.repeat(q[:k:h],h); mk_=np.repeat(R.random(k//1400+1)>.55,1400)[:k]; q[:k]=np.where(mk_,dq,q[:k]); y=.6*y+.5*bp(q,80,9000,1)
    for j in range(9): L=N(.03); a=N(.8)+j*L; y[a:a+L]=y[a:a+L]*.4+.6*fade(y[N(.77):N(.77)+L],.001,.001)
    add(y,thump(40,.7,.8,300),.85,3.2); return rev(sat(y*.4,1.4),ir(1.8,.45,.01),.3)
@snd('stinger',-1,variants=3)
def sting(i):
    d=(2.6,3.,2.2)[i-1]; y=mk(d); a=.32 if i==2 else .0
    if a: n=N(a); add(y,bp(noise(n),400,None,1)*env(n,(0,0),(a-.01,1),(a,0))**2,0,.8)
    add(y,thump(41,1.,1.2,500),a,2.6); add(y,burst(.25,200,9000,.12,.0003),a,1.8); add(y,strike(metal((92,71,130)[i-1],12,.1),1.3,np.linspace(1,.5,12),1.8),a,.55)
    m=N(d-a); e=env(m,(0,0),(.006,1),(.35,.65),(d-a,0))**1.3
    for j,q in enumerate(((62,63,69,75,80,81,86),(50,56,57,68,74,75,87),(74,75,80,81,86,87,93))[i-1]):
        f=mid(q)*(1+(.02,-.05,.06)[i-1]*T(m)/(d-a))*(1+.012*np.sin(PI2*(6+j*.3)*T(m)+j)); s=glot(f,.7,.01,.15,kmax=45); s=resbank(s,[480,900,1600,2800,4200],4,[1,.9,.9,.8,.5]); add(y,unit(s)*e,a,.30)
    v=cry(.8,[(0,700),(.1,1250),(.8,500)],[[(0,900),(.8,900)],[(0,1900),(.8,1500)],[(0,3000),(.8,2800)]],.4,.05,.3,1.1,.7,2.5,.3,rough=.7); add(y,v*env(N(.8),(0,0),(.01,1),(.8,0)),a,.45)
    return rev(sat(y*.4,1.6),ir(2.4,.4,.012,size=.05),.35)
def bell(f,d,g=1.): return strike(f*np.array([1,2.004,3.01,4.2]),[d,d*.55,d*.3,d*.15],[1,.35,.18,.08],d*1.05,.003)*g
@snd('ping',-8)
def png():
    y=mk(1.); add(y,bell(784,.6),0,.7); add(y,bell(1175,.7),.075,.7); add(y,burst(.02,1000,5000,.008),0,.12); return bp(rev(y,ir(.7,.4,.01),.25),None,5000,1)
@snd('ui_hover',-18)
def uh(): y=mk(.09); add(y,strike([520,1180,2100],[.03,.018,.01],[1,.5,.3],.05,.001),0); add(y,burst(.02,1200,6000,.006),0,.25); return y
@snd('ui_click',-10)
def uc(): y=mk(.22); add(y,click(1150,.016,1.3),0); add(y,thump(130,.09,.4,500),.001,.6); add(y,click(1700,.01,.5),.06,.35); return rev(y,ir(.25,.4,.003),.12)
@snd('chat_blip',-14)
def cb(): # squelchy walkie-talkie tick
    y=mk(.22); add(y,bp(noise(N(.05)),700,3200,2)*env(N(.05),(0,0),(.004,1),(.05,0)),0,.7); add(y,bell(660,.12),.02,.5); add(y,bell(880,.14),.06,.45); return bp(y,300,3400,1)
@snd('objective_done',-5)
def od():
    y=st(3.2); add(y,pan(mk(3.2)+0,0),0)
    add(y,chord((50,57,62,66),2.8,1.5,1500,.004,.12),0,.2)
    for t,m,g in((0,69,.8),(.17,74,.8),(.34,78,1.)): add(y,pan(bell(mid(m),1.8),(-.3,0,.3)[int(t/.17+.5)]),t,.5*g)
    add(y,pan(thump(55,.5,.4,250),0),0,.9); n=y.shape[1]; y=warp(y,(.0009*np.sin(PI2*2.2*T(n)))*SR); return bp(rev(y,ir(2.6,.35,.02,2),.35),None,6000,1)
@snd('level_intro',-1.5)
def li():
    d=5.; y=st(d); b=mk(d); add(b,thump(33,2.6,.7,180),.25,2.4); add(b,thump(52,1.2,.9,400),.25,1.2); add(b,strike(metal(58,11,.08),2.6,np.linspace(1,.2,11),3.2),.25,.4); y+=pan(b,0)*1.3
    n=N(4.4); q=st(4.4)
    for m in(26,33,38,39): 
        for v in(-1,1): q+=pan(glot(np.full(n,mid(m)*(1+v*.004))*(1-.03*T(n)/4.4),1.1,.003,.03,kmax=30),v*.6)
    add(y,bp(q,None,500,1)*env(n,(0,0),(.05,1),(1.5,.6),(4.4,0)),.25,.3)
    s=N(.3); add(y,pan(sat(noise(s),1.)*env(s,(0,.3),(.22,1),(.3,0)),0),0,.22); h=np.stack([bp(noise(N(d)),1200,8000,1) for _ in 'ab'])*env(N(d),(0,.4),(.3,1),(2,.4),(d,0)); y+=h*.035
    n=y.shape[1]; y=warp(y,(.0022*np.sin(PI2*.8*T(n))+.0004*np.sin(PI2*6.5*T(n)))*SR); return rev(sat(y*.4,1.5,.1),ir(4.5,.22,.03,2,size=.09),.4)
@snd('win',-3)
def win():
    d=7.; y=st(d); seq=[(0,(43,59,62,66,69)),(1.7,(45,57,61,64,69)),(3.4,(38,57,62,66,69,76))]
    for t,c in seq: add(y,chord(c,2.6 if t<3 else 3.6,1.35,1900,.004,.35),t,.24)
    for t,m in((.2,74),(.75,78),(1.3,81),(1.9,76),(2.5,81),(3.45,86),(4.1,81),(4.7,78)): add(y,pan(bell(mid(m),2.4),U(-.5,.5)),t,.42)
    n=N(3.4); add(y,np.stack([bp(noise(n),1500,9000,1) for _ in 'ab'])*env(n,(0,0),(3.3,1),(3.4,0))**2,0,.06); add(y,pan(thump(48,1.2,.4,300),0),3.4,1.6)
    n=y.shape[1]; y=warp(y,(.001*np.sin(PI2*.7*T(n))+.00015*np.sin(PI2*6*T(n)))*SR); return rev(sat(y*.4,1.2),ir(4.,.35,.03,2,size=.07),.4)
@snd('lose',-2)
def lose():
    d=6.; y=st(d)
    for t,c in((0,(38,57,60,65)),(1.5,(37,56,60,64)),(3.,(34,53,58,61,64,65))): add(y,chord(c,2.4 if t<3 else 3.,1.25,1200,.007,.15),t,.26)
    for t,m in((.1,77),(.8,76),(1.6,72),(2.4,68),(3.2,65)): add(y,pan(bell(mid(m),1.8),U(-.4,.4)),t,.35)
    for t in(0,1.5,3.): add(y,pan(thump(40,1.1,.6,250),0),t,1.7)
    n=y.shape[1]; u=T(n); o=.0014*np.sin(PI2*.9*u); s=np.clip(u-3.2,0,None); y=warp(y,(o-.11*s**2)*SR)   # tape machine dying
    y*=env(n,(0,1),(5.2,1),(6,0)); return rev(sat(y*.4,1.6,.1),ir(4.,.22,.03,2,size=.08),.4)
@snd('vhs_static',-6)
def vs():
    n=N(1.); y=bp(noise(n),500,11000,1)*(1+.25*rc(n,50)); l=.5+.5*np.sign(np.sin(PI2*59.94*T(n))); y*=.75+.4*(l*0+np.abs(np.sin(np.pi*59.94*T(n)))**12)
    y+=1.6*grains(1.,90,900,10000,.002,pw=4)/.6*.5; tr=tvf(noise(n),lambda c,q:np.exp(-((q[None]-(2600+1700*np.sin(PI2*2.3*c/SR))[:,None])/500)**2)); y+=.8*tr; y+=.25*glot(np.full(n,60.),.5,.002,.02,kmax=40)/3; return sat(y*.5,1.5)*env(n,(0,0),(.01,1),(.97,1),(1,0))
