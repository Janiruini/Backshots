from lib import *
from loops import drip,groan,pipeknock,wetclick,hum,tube
def mk(d): return np.zeros(N(d))
def cloth(d,g=1.,lo=350,hi=4500,pk=.3):
    n=N(d); e=env(n,(0,0),(d*pk,1),(d*.65,.45),(d,0)); y=bp(noise(n),lo,hi*.6,1)*e*(1+.35*rc(n,45))
    return fade(unit(y)*.3+bp(unit(grains(d,500,700,4500,.003,e=e)),None,2800,1)*.12,.003,.03)*g
def click(f=2200,t60=.012,body=.5,g=1.):
    y=strike(f*np.array([1,1.63,2.41,3.7])*U(.95,1.05),[t60,t60*.7,t60*.5,t60*.35],[1,.8,.6,.4],max(.03,t60*1.6),.00015)
    add(y,burst(.02,1200,12000,.004,.0002),0,.8); q=mk(.08); add(q,y,0); add(q,strike([f*.17,f*.29],[.03,.02],[1,.6],.05),0,body); return q*g
def thump(f=70,l=.18,nz=.6,hi=500): 
    n=N(l); t=T(n); y=np.sin(PI2*np.cumsum(f*(1+.9*np.exp(-t/.012)))/SR)*dec(n,l*.8,.0015)
    return fade(y+nz*bp(noise(n)*dec(n,l*.4,.001),50,hi)*2,.0005,.02)
def step(mat,i,force=1.,ball=True):
    L={'carpet':.45,'concrete':.5,'wet':.75,'metal':1.1}[mat]; y=mk(L); gap=U(.075,.12); f=U(.88,1.12)
    for t,g in ((.002,1.),(gap,U(.45,.65))) if ball else ((.002,1.),):
        g*=force
        if mat=='carpet':
            add(y,thump(72*f,.13,.7,260),t,.8*g); add(y,burst(.09,250,1500,.05,.003,1),t,.55*g); n=N(.14)
            add(y,grains(.14,700,900,5000,.003,e=env(n,(0,0),(.02,1),(.14,0))),t,.22*g)
            if U(0,1)<.6: add(y,wetclick(),t+U(.03,.08),.05*g)   # damp carpet
        elif mat=='concrete':
            add(y,thump(88*f,.09,.6,400),t,.75*g); add(y,burst(.05,300,3800,.022,.0004,1),t,1.2*g); add(y,strike(np.array([210,465,890,1420])*f,[.05,.04,.03,.02],[.5,.5,.4,.25],.08),t,.5*g)
            n=N(.16); add(y,grains(.16,420,2200,9500,.0015,e=env(n,(0,.3),(.03,1),(.16,0)),pw=3),t+.004,.35*g)
        elif mat=='wet':
            add(y,thump(80*f,.1,.6,350),t,.6*g); n=N(.32); s=bp(noise(n)*env(n,(0,0),(.012,1),(.07,.4),(.32,0))*(1+.5*rc(n,60)),300,2600,1)
            add(y,s,t,.6*g); 
            for _ in range(int(U(9,16))): 
                fr=U(500,2600); m=N(.05); q=strike([fr],[U(.02,.05)],[1],.05,.001,glide=fr*.35); add(y,q,t+R.exponential(.07),U(.05,.28)*g)
            add(y,grains(.35,260,1800,6000,.002,e=env(N(.35),(0,1),(.35,0)),pw=3),t+.02,.13*g)
        else:
            m=metal(U(175,205),12,.05); add(y,strike(m,U(.35,.6)*(1+np.arange(12)*.18)**-1.,np.r_[.6,1,.9,.8,.7,.6,.5,.4,.35,.3,.2,.15],.95),t,.42*g)
            add(y,burst(.04,400,5000,.014),t,.8*g); add(y,thump(95*f,.09,.5,400),t,.6*g)
            for _ in range(4): add(y,strike(m[3:9]*U(1,1.03),.06,.5,.1),t+U(.02,.12),U(.05,.18)*g)
    if mat in('concrete','metal') and i%3==0: # rubber chirp
        n=N(.07); q=reso(glot(env(n,(0,820*f),(.07,1150*f)),.6,.02,.2,kmax=8),1700,5)*env(n,(0,0),(.02,1),(.07,0)); add(y,unit(q)*.05*env(n,(0,0),(.03,1),(.07,0)),gap+.05)
    h=dict(carpet=ir(.25,.3,.002,size=.008),concrete=ir(1.1,.35,.008,size=.03),wet=ir(.9,.45,.006,size=.025),metal=ir(.8,.4,.006,size=.02))[mat]
    return rev(y,h,dict(carpet=.10,concrete=.16,wet=.15,metal=.15)[mat])
snd('step_carpet',-9,variants=6)(lambda i:step('carpet',i)); snd('step_concrete',-7,variants=6)(lambda i:step('concrete',i))
snd('step_wet',-7,variants=6)(lambda i:step('wet',i)); snd('step_metal',-6,variants=4)(lambda i:step('metal',i))
@snd('land',-3)
def land():
    y=mk(.9); add(y,thump(55,.3,.9,350),0,1.3); add(y,step('concrete',1,.8,False),0,.8); add(y,step('concrete',2,.8,False),.035,.7)
    add(y,cloth(.35),.01,1.); add(y,strike([640,1130,1900],[.05,.04,.03],[1,.7,.5],.1),.05,.08); return rev(y,ir(.6,.3,.005),.12)
@snd('jump_cloth',-12)
def jc():
    y=mk(.5); add(y,cloth(.32,1.,300,3800,.35),0); add(y,burst(.08,250,2500,.04,.004,1),.02,.25); add(y,cloth(.14,.5,900,6000,.4),.25); return y
@snd('flashlight_on',-7)
def fon():
    y=mk(.25); add(y,click(1900,.01,.6),0,.5); add(y,click(2700,.016,.8),.034,1); add(y,strike([4300],[.09],[.04],.12),.036); return rev(y,ir(.15,.5,.001,size=.004),.15)
@snd('flashlight_off',-8)
def foff():
    y=mk(.25); add(y,click(2300,.009,.6),0,.6); add(y,click(1550,.014,.9),.045,1); return rev(y,ir(.15,.5,.001,size=.004),.15)
@snd('pickup',-7)
def pickup():
    y=mk(.5); add(y,cloth(.3,1,400,5000,.25),0,1.); add(y,click(900,.03,1.2),.05,.55); add(y,click(1300,.02,.8),.13,.35); add(y,cloth(.16,.6,600,6000),.24); return rev(y,ir(.2,.4,.002),.1)
@snd('drink',-7)
def drink():
    y=mk(2.7); add(y,click(1700,.02,.3),0,.35); add(y,grains(.12,300,1500,8000,.002),.02,.15); t=.35
    for k in range(6):
        f=175+17*k+U(-22,22)
        for j in range(3): # each glug = gulp of several bubbles
            m=N(.16-.03*j); tt=T(m); fr=f*(1+.5*j)*(1+.38*(tt/tt[-1])**1.6); q=np.sin(PI2*np.cumsum(fr)/SR)*np.sin(np.pi*tt/tt[-1])**.7*np.exp(-tt/.09)
            add(y,q,t+.035*j,(1,.5,.35)[j]*(1+.3*rc(m,60)))
        add(y,burst(.12,300,2600,.07,.01,1),t+.01,.4); th=N(.09); add(y,thump(85,.1,.3,250),t+.15,.45); add(y,wetclick(),t+.17,.12); t+=U(.28,.33)
    n=N(.45); add(y,unit(formant(noise(n),[650,1350,2600],(200,250,300,400,400)))*env(n,(0,0),(.1,1),(.45,0)),t+.03,.09)
    y=y+.3*reso(y,520,6); return rev(y,ir(.2,.4,.002),.12)
@snd('battery_insert',-6)
def bat():
    y=mk(.9); n=N(.28); s=bp(noise(n)*env(n,(0,0),(.05,.7),(.24,1),(.28,0))*(1+.5*rc(n,90)),900,6500,1); add(y,s,.05,.35); add(y,grains(.28,350,1800,8000,.001),.05,.15)
    add(y,strike([1240,1890,2710,3520],[.18,.14,.1,.07],[.6,1,.7,.5],.25),.31,.16); add(y,click(1300,.02,1.2),.34,.9); add(y,click(2400,.015,.9),.6,.8); add(y,click(1700,.018,1),.625,1); return rev(y,ir(.18,.5,.001),.12)
@snd('bandage',-9)
def band():
    y=mk(1.9); n=N(.5); add(y,grains(.5,1500,700,7000,.0015,e=env(n,(0,.2),(.08,1),(.42,.8),(.5,0)),pw=1.5),0,.8)
    for t in(.62,.98,1.3): add(y,cloth(.34,1.,300,3200,.5),t,.8)
    add(y,burst(.06,200,2200,.03),1.68,.6); add(y,thump(120,.08,.4,500),1.68,.3); return y
@snd('glowstick_crack',-4)
def glow():
    y=mk(1.4)
    for t,g in((0,1),(.055,.7),(.3,.55)):
        add(y,burst(.03,900,12000,.008,.0001),t,1.4*g); add(y,strike(np.array([2350,3720,5180,7900])*U(.9,1.1),[.05,.04,.03,.02],[1,.9,.7,.5],.08,.0001),t,.7*g); add(y,strike([310,560],[.04,.03],[1,.6],.07),t,.5*g)
    n=N(.8); add(y,grains(.8,160,3500,12000,.0012,e=env(n,(0,.2),(.1,1),(.8,0)),pw=3),.4,.2)
    for k in range(7): add(y,wetclick(),.5+k*.09+U(0,.03),.09)
    return rev(y,ir(.25,.6,.002),.12)
@snd('throw',-8)
def throw():
    n=N(.48); e=env(n,(0,0),(.17,1),(.48,0))**1.5; f=env(n,(0,420),(.17,1500),(.48,380))
    y=tvf(noise(n),lambda c,q:1/(1+((q[None]-f[c][:,None])/(f[c][:,None]*.45))**2))*e; return unit(y)+unit(cloth(.48,1,300,3000,.3))*.35
def creak(d,f0,f1,m0,g=1.):
    n=N(d); f=env(n,(0,f0),(d*.6,f1),(d,f0*.8))*np.exp(.22*rc(n,6)); s=glot(f,.5,.07,.4,fmax=9000)*np.clip(.6+.6*rc(n,7),0,2)
    y=resbank(s,m0*np.array([1,1.42,1.9,2.6,3.3,4.7]),[14,16,18,20,20,20],[1,.8,.9,.6,.5,.3]); return unit(fade(y*env(n,(0,0),(.08,1),(d*.7,.8),(d,0)),.005,.04))*g
def latch(g=1.): 
    y=mk(.25); add(y,click(1050,.035,1.2),0,.8); add(y,strike(metal(620,7),.07,np.linspace(1,.3,7),.12),.002,.35); add(y,click(1500,.02,.9),.075,.7); return y*g
@snd('door_open',-4)
def dopen():
    y=mk(1.9); add(y,latch(),0,.8); add(y,burst(.12,80,900,.07,.004),.17,.8); add(y,creak(1.25,32,75,430),.22,.16); add(y,bp(noise(N(1.2)),90,700,1)*env(N(1.2),(0,0),(.35,1),(1.2,0)),.2,.22); return rev(y,ir(1.1,.35,.01),.22)
@snd('door_locked',-4)
def dlock():
    y=mk(1.1)
    for t,g in((0,1),(.17,.7),(.38,1.05),(.52,.75)): add(y,latch(),t,.6*g); add(y,thump(105,.14,.9,700),t+.045,.75*g); add(y,strike(metal(190,8),.12,np.linspace(1,.3,8),.2),t+.045,.25*g)
    return rev(y,ir(.9,.35,.008),.18)
@snd('door_close',-2)
def dclose():
    y=mk(1.2); add(y,creak(.3,60,38,460),0,.09); add(y,bp(noise(N(.32)),90,900,1)*env(N(.32),(0,0),(.27,1),(.32,0)),0,.3)
    add(y,thump(62,.32,1.1,600),.32,1.5); add(y,burst(.12,150,3500,.05),.32,1.1); add(y,strike(metal(128,10),.28,np.linspace(1,.25,10),.4),.32,.4); add(y,latch(),.36,.7); return rev(y,ir(1.6,.3,.012,size=.04),.32)
def speaker(x,h=ir): return rev(sat(resbank(x,[900,1900,3100],[2.2,2.5,3],[.6,1,.8]),1.5),ir(.12,.5,.001,size=.004),.2)
def tone(fs,d,shape=1.6): 
    n=N(d); y=sum(glot(np.full(n,float(f)),shape,.0006,.01,kmax=7) for f in fs); return y*env(n,(0,0),(.006,1),(d-.012,.85),(d,0))
@snd('keypad_press',-10)
def kp(): y=mk(.2); add(y,click(1250,.012,1.),0,.9); add(y,speaker(tone([1336],.06)),.012,.12); add(y,click(1700,.01,.6),.095,.35); return y
@snd('keypad_ok',-7)
def kok():
    y=mk(.95); add(y,speaker(tone([988],.09)),0,.5); add(y,speaker(tone([1319],.2)),.11,.5); add(y,click(700,.04,1.6),.42,1.1); add(y,thump(120,.12,.8,900),.425,.8); add(y,hum(N(.18),120,[1,.8,.6,.5,.4,.3])*env(N(.18),(0,1),(.15,.8),(.18,0)),.42,.16); return rev(y,ir(.5,.4,.005),.12)
@snd('keypad_fail',-6)
def kf():
    y=mk(.8); 
    for t in(0,.2): add(y,speaker(tone([196,207],.15,.8)),t,.8)
    add(y,thump(130,.1,.6,700),.42,.4); return rev(y,ir(.4,.4,.005),.12)
def zap(d,rate=120):
    n=N(d); e=env(n,(0,1),(d*.25,.5),(d,0)); g=np.abs(np.sin(np.pi*rate*T(n)))**6*(R.random(n//400+1)>.35).repeat(400)[:n]
    y=bp(noise(n)*g,500,5000,1)*e+.5*grains(d,260,1200,8000,.0012,e=e,pw=2); return fade(sat(unit(y)*.7,2.),.0005,.02)
@snd('fuse_insert',-2)
def fuse():
    y=mk(2.8); n=N(.16); add(y,bp(noise(n)*env(n,(0,0),(.13,1),(.16,0)),600,5000,1),0,.3); add(y,latch(),.16,1.1); add(y,thump(82,.22,1,600),.165,1.2); add(y,strike(metal(240,9),.25,np.linspace(1,.3,9),.35),.165,.35); add(y,zap(.38),.2,.85); add(y,zap(.12),.68,.4)
    m=N(2.3); h=glot(env(m,(0,38),(.9,120),(2.3,120)),.75,.002,.03,kmax=45); h=bp(h,60,3500,1)*env(m,(0,0),(1.,1),(1.6,.9),(2.3,0)); add(y,unit(h),.4,.24); return rev(y,ir(1.3,.35,.01),.2)
@snd('breaker_on',-1.5)
def bron():
    y=mk(1.6); add(y,creak(.12,45,90,700),0,.1); add(y,thump(66,.3,1.2,800),.12,1.5); add(y,burst(.06,300,7000,.016,.0002),.12,1.4); add(y,strike(metal(205,11),.4,np.linspace(1,.3,11),.6),.12,.5); add(y,strike(metal(480,8),.12,1,.2),.165,.3); add(y,zap(.14),.13,.3)
    m=N(1.2); add(y,unit(bp(glot(np.full(m,120.),.8,.001,.02,kmax=30),60,2500,1))*env(m,(0,0),(.05,1),(.5,.4),(1.2,0)),.15,.2); return rev(y,ir(1.8,.3,.012,size=.04),.3)
@snd('valve_turn',-4)
def valve():
    y=mk(2.15)
    for t,d,a,b,m in((0,.75,46,120,640),(.72,.62,60,150,690),(1.32,.7,40,105,600)):
        n=N(d); sq=glot(env(n,(0,430*m/640),(d*.5,610*m/640),(d,390*m/640))*np.exp(.03*rc(n,14)),.7,.02,.3,kmax=16)
        sq=resbank(sq,[1250,1900,2700,3900],10,[1,.9,.8,.5])*np.clip(rc(n,8)*.6+.4,0,1.5)*env(n,(0,0),(d*.4,1),(d,0)); add(y,unit(sq),t,.18)
        add(y,creak(d,a,b,m*.5),t,.42); add(y,bp(grains(d,600,200,3500,.004,e=env(n,(0,0),(d*.4,1),(d,0))),100,3500),t,.25); add(y,pipeknock(170,.4),t+.03,.22)
    return rev(y,ir(1.5,.35,.01),.25)
@snd('generator_start',-1)
def gstart():
    from lib import engine
    y=mk(4.6); t=0
    for d in(.72,.62,.85):
        n=N(d); cr=env(n,(0,5),(.12,11),(d*.8,9 if d<.8 else 13),(d,5)); ph=np.cumsum(cr)/SR; co=.5+.5*np.cos(PI2*ph)
        w=glot(cr*22*(1-.12*co)+30,.75,.02,.1,kmax=30); w=bp(w,200,4500,1)*(.5+.6*co); s=unit(w)*.35+unit(bp(noise(n)*co**3,60,900,1))*.6
        add(y,s*env(n,(0,0),(.03,1),(d-.1,1),(d,0)),t,.6); add(y,latch(),t,.7)
        for k in range(R.integers(1,3)): add(y,thump(60,.2,1.2,700),t+d*.55+k*.17,.9)
        t+=d+.14
    t-=.2; m=N(4.6-t); r=env(m,(0,14),(.35,24),(.7,52),(1.1,41),(1.6,38),(4.6-t+.1,38)); e=engine(r)
    add(y,unit(e)*env(m,(0,.5),(.4,1.1),(.7,1.4),(1.2,1),(4.6-t-.35,.9),(4.6-t,0)),t,.62); add(y,burst(.3,60,1400,.2),t+.2,1.6); return rev(y,ir(1.,.35,.008),.2)
@snd('elevator_ding',-7)
def ding():
    y=strike([1046,1052,2093*1.003,2826,4240,5710],[2.2,2.1,1.1,.7,.35,.2],[1,.5,.4,.3,.16,.1],2.4,.0008); add(y,burst(.015,1500,9000,.006),0,.35); add(y,strike([260,410],[.08,.06],[1,.6],.12),0,.15)
    return rev(y,ir(1.6,.45,.012),.18)
@snd('crate_open',-3)
def crate():
    y=mk(1.6); add(y,creak(.55,28,95,310),0,.35)
    for t,g in((.42,.6),(.5,.8),(.58,1.2)): add(y,burst(.05,350,7000,.018,.0002),t,g); add(y,strike(np.array([290,520,810,1340])*U(.9,1.1),[.07,.05,.04,.03],[1,.8,.7,.4],.1),t,.8*g)
    add(y,grains(.3,300,800,6000,.003,e=env(N(.3),(0,1),(.3,0))),.58,.3); add(y,thump(98,.18,1,900),.95,1.1); add(y,strike([175,322,488,760],[.1,.08,.06,.04],[1,.8,.6,.4],.15),.95,.8); add(y,strike([205,350,560],[.08,.06,.04],[1,.7,.5],.12),1.07,.4); return rev(y,ir(1.,.35,.008),.2)
@snd('lights_out',-1)
def lout():
    y=mk(3.6); add(y,thump(44,.7,1.1,350),0,2.); add(y,burst(.12,120,5000,.05),0,1.2); add(y,strike(metal(118,11),.7,np.linspace(1,.25,11),1.1),0,.5); add(y,thump(60,.4,.8,350),.16,.8)
    m=N(2.6); f=env(m,(0,120),(.4,104),(1.4,52),(2.6,21)); h=glot(f,.6,.003,.05,kmax=70); add(y,unit(bp(h,50,6000,1))*env(m,(0,1),(.8,.65),(2.6,0)),.02,.42)
    w=sum(np.sin(PI2*np.cumsum(f*q)/SR)*a for q,a in((23.3,1),(31.7,.6),(47.1,.3))); add(y,unit(w)*env(m,(0,0),(.05,1),(1.2,.4),(2.4,0),(2.6,0)),.02,.09)
    return rev(y,ir(4.,.25,.03,size=.08),.45)
def ping(f=None): 
    f=f or U(2300,4200); return strike(f*np.array([1,1.51,2.13,2.9]),[.22,.14,.09,.05],[1,.6,.4,.25],.3,.0002)
def tubefire(d,g=1.):
    n=N(d); y=glot(np.full(n,120.),.45,.002,.05,kmax=60); y=bp(y,150,7000,1)+.6*bp(noise(n)*np.abs(np.cos(np.pi*120*T(n)))**8,2500,10000)*3; return unit(y)*g
@snd('lights_on',-3)
def lon():
    y=mk(3.); t=0
    for k in range(6):
        add(y,click(U(700,1000),.03,2.2),t,1.1*U(.7,1)); add(y,thump(U(95,125),.12,.8,900),t,.8); add(y,ping(),t+.05,.28)
        for q in range(R.integers(2,5)): s=t+.06+q*U(.05,.09); add(y,fade(tubefire(U(.02,.05)),.001,.006),s,.22); add(y,ping(),s,.12*U(.4,1))
        t+=U(.2,.34)-.02*k
    n=N(2.4); add(y,tubefire(2.4)*env(n,(0,0),(.9,.7),(1.5,1),(2.4,0)),.6,.2); return rev(y,ir(1.8,.4,.012,size=.04),.3)
@snd('lamp_flicker',-9,variants=3)
def flick(i):
    d=(.5,.8,1.15)[i-1]; y=mk(d+.2); t=0
    while t<d-.06: l=U(.015,.11); add(y,fade(tubefire(l),.0008,.004),t,U(.3,.8)); add(y,ping(),t,U(.05,.25)); add(y,click(3200,.006,.4),t,.4*U(.3,1)); t+=l+U(.02,.13)
    return rev(y,ir(.7,.5,.006),.18)
