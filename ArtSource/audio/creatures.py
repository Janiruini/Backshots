from lib import *
from loops import wetclick,groan,chatter,babble
from foley import thump,cloth,burst,mk,click
def cry(d,f,F,sub=.6,jit=.03,shim=.2,scale=.85,nz=.35,drive=2.,ring=0.,tl=.85,rough=0,rf=60):
    n=N(d); f=env(n,*f)*np.exp(.02*rc(n,7)); s=glot(f,tl,jit,shim,sub)
    if rough: s=s*(1+rough*np.sin(PI2*np.cumsum(rf*(1+.25*rc(n,8)))/SR))
    s=unit(s)+nz*noise(n); y=unit(formant(s,[env(n,*q) for q in F],(110,130,190,280,350),scale=scale))
    if ring: y=y*(1-ring)+ring*y*np.sin(PI2*np.cumsum(37*(1+.2*rc(n,2)))/SR)*1.4
    return unit(sat(y*.6,drive))
@snd('bacteria_howl',-1,variants=3)
def howl(i):
    d=(3.1,3.9,2.6)[i-1]; k=(1,.8,1.22)[i-1]; n=N(d)
    f={1:[(0,95),(.5,170),(1.2,315),(2.1,290),(3.1,95)],2:[(0,70),(.9,205),(1.5,180),(2.4,370),(3.1,250),(3.9,75)],3:[(0,240),(.3,390),(.9,330),(1.4,410),(2.6,85)]}[i]
    F=[[(0,340),(d*.35,760),(d*.65,820),(d,360)],[(0,760),(d*.35,1150),(d*.6,1650),(d,800)],[(0,2300),(d*.5,2700),(d,2250)]]
    E=env(n,(0,0),(.22,.75),(d*.4,1),(d*.75,.9),(d,0))
    a=cry(d,f,F,.55,.03,.25,.84,.3,2.4,0,rough=.45,rf=47); b=cry(d,[(t,v*1.414) for t,v in f],F,.3,.045,.3,1.02,.5,2.2,.25); c=cry(d,[(t,v*.5) for t,v in f],F,.9,.05,.4,.7,.4,3.,0)
    wire=unit(resbank(a+.6*b,metal(410*k,12,.12),60,np.ones(12))); scr=unit(bp(noise(n)*(1+rc(n,70)),1500,7500,1))*np.clip(rc(n,3)*.5+.4,0,1.5)
    y=E*(.9*a+.55*np.roll(b,N(.03))+.7*c+.45*wire+.16*scr); y=sat(y*.6,1.4)
    for j in range(14): add(y,wetclick(),d-U(.05,.7),.25)
    return rev(y,ir(2.8,.35,.03,size=.07),.38)
@snd('bacteria_attack',-1)
def batt():
    y=mk(1.3); f=[(0,190),(.12,480),(.45,390),(.95,110)]; F=[[(0,500),(.12,900),(.95,480)],[(0,1200),(.2,1700),(.95,1000)],[(0,2600),(.95,2500)]]; n=N(.95); E=env(n,(0,0),(.05,1),(.5,.9),(.95,0))
    add(y,E*(cry(.95,f,F,.5,.05,.3,.95,.6,3.5,0,rough=.7,rf=72)+.8*cry(.95,[(t,v*.52) for t,v in f],F,.9,.05,.4,.7,.5,3.5)+.5*cry(.95,[(t,v*1.48) for t,v in f],F,.3,.05,.3,1.1,.8,2.5,.3)),.03,.6)
    m=N(.25); add(y,burst(.25,300,5000,.15,.05,1),0,.7); add(y,thump(58,.35,1.1,700),.2,1.6)
    for j in range(26): add(y,wetclick(),.15+U(0,.55),.6)
    add(y,grains(.3,500,500,5000,.005),.2,.5); return rev(y,ir(1.1,.35,.01),.22)
def growlv(d,f,sc=.95,am=26,nz=.5):
    n=N(d); g=glot(env(n,*f)*np.exp(.06*rc(n,5)),.75,.07,.4,.9); ph=np.cumsum(am*(1+.25*rc(n,5)))/SR; g=unit(g)*(.45+.55*np.abs(np.cos(np.pi*ph))**3)*1.5+nz*noise(n)*(.3+.7*np.abs(np.cos(np.pi*ph))**4)
    y=formant(g,[480+110*rc(n,1.5),1150+220*rc(n,1.3),2350],(130,170,240,330,400),scale=sc); return unit(sat(unit(y)*.6,2.6))
@snd('hound_growl',-3,variants=3)
def growl(i):
    d=(2.1,1.7,2.6)[i-1]; n=N(d); y=growlv(d,[(0,58),(d*.4,72+9*i),(d*.7,64),(d,48)],(.95,1.05,.88)[i-1],(27,33,22)[i-1])*env(n,(0,0),(.25,.8),(d*.55,1),(d,0))
    y+=.35*growlv(d,[(0,112),(d*.5,150),(d,96)],1.1,31)*env(n,(0,0),(d*.5,1),(d,0)); q=mk(d); add(q,unit(formant(noise(N(.5)),[700,1700,2700],(200,250,300,400,400)))*env(N(.5),(0,0),(.38,1),(.5,0)),0,.25)
    return rev(y+q,ir(.7,.35,.006),.16)
def bark(k=1.,d=.34):
    f=[(0,150*k),(.05,345*k),(.14,290*k),(d,105*k)]; F=[[(0,420),(.05,880),(.18,760),(d,430)],[(0,950),(.05,1420),(d,900)],[(0,2400),(d,2350)]]; n=N(d)
    y=(cry(d,f,F,.7,.04,.3,.95,.55,3.2,0,rough=.6,rf=85)+.6*cry(d,[(t,v*.5) for t,v in f],F,.8,.05,.4,.75,.4,3.))*env(n,(0,0),(.018,1),(.15,.8),(d,0)); add(y,burst(.06,300,4000,.03),0,1.2); add(y,thump(80,.15,.5,400),.01,1.2); return y
@snd('hound_bark',-1,variants=2)
def bk(i):
    y=mk(1.1); add(y,bark(1 if i==1 else .85),0); 
    if i==2: add(y,bark(.98,.28),.4,.9)
    n=N(.3); add(y,growlv(.3,[(0,85),(.3,55)])*env(n,(0,.6),(.3,0)),.27 if i==1 else .64,.45); return rev(y,ir(1.3,.35,.012,size=.04),.26)
@snd('hound_attack',-1)
def hat():
    y=mk(1.5); add(y,growlv(.4,[(0,70),(.4,170)])*env(N(.4),(0,.2),(.36,1),(.4,0)),0,.9); add(y,bark(1.15,.42),.33,1.1); add(y,bark(1.3,.3),.66,.9)
    for t in(.38,.72): add(y,click(1100,.02,1.4),t,1.3); add(y,strike([820,1650,2900],[.03,.02,.012],[1,.8,.5],.05),t+.004,1.)
    add(y,thump(62,.25,1,600),.4,1.2); add(y,grains(.35,700,900,7000,.004,e=env(N(.35),(0,1),(.35,0))),.75,.6)
    for _ in range(12): add(y,wetclick(),U(.4,1),.4)
    return rev(y,ir(.9,.35,.008),.2)
@snd('skin_mimic',-4,variants=3)
def mimic(i):
    if i==1: s=[('h',.09,1),('e',.13,1),('l',.09,1),('o',.2,1),('u',.34,.9)]; f=[(0,118),(.2,128),(.4,150),(.75,238),(.95,205)]
    if i==2: s=[('i',.2,.9),('s',.13,1),('_',.05,0),('e',.11,1),('n',.09,1),('i',.12,1),('b',.0,0) if 0 else ('p',.06,.6),('a',.14,1),('t',.07,.4),('i',.36,.9)]; f=[(0,132),(.3,120),(.6,140),(.95,175),(1.5,262)]
    if i==3: s=[('h',.09,1),('e',.14,1),('l',.09,1),('p',.09,1),('_',.07,0),('m',.14,1),('i',.45,1),('i',.3,.6)]; f=[(0,165),(.35,190),(.6,150),(1.0,128),(1.45,92)]
    v=speak(s,f,1.,.2,sub=.12,scale=1.04,jit=.022,shim=.15,sm=.03); v2=speak(s,[(t,q*.5) for t,q in f],.9,.3,sub=.6,scale=.84,jit=.05,shim=.3,sm=.045)
    n=len(v); y=v+.28*v2[:n]
    y=warp(y,(.012*rc(n,2.5)+.004*rc(n,9))*SR)             # wrong timing / pitch
    y=y*(1+.35*np.sin(PI2*np.cumsum(58*(1+.2*rc(n,3)))/SR)*np.clip(rc(n,3),0,1))
    q=np.concatenate([np.zeros(N(.02)),y,np.zeros(N(.15))])
    j=N(.02)+int(n*.42); L=N(.055); st=fade(q[j:j+L],.004,.004)   # throat stutter
    q=np.concatenate([q[:j],st*.9,st,q[j:]]); q=sat(q*.45,1.7)
    for _ in range(9): add(q,wetclick(),U(0,len(q)/SR-.1),.10)
    return rev(bp(q,110,5200,1),ir(1.3,.4,.02,size=.05),.2)
@snd('skin_scream',-1)
def sscr():
    d=2.1; n=N(d); f=[(0,310),(.12,620),(.6,880),(1.3,760),(1.7,820),(d,330)]; F=[[(0,600),(.2,1050),(1.6,980),(d,600)],[(0,1500),(.2,1850),(d,1500)],[(0,2700),(.3,3100),(d,2700)]]
    a=cry(d,f,F,.5,.035,.3,1.05,.4,2.8,0,rough=.8,rf=88,tl=.6); b=cry(d,[(t,v*1.06) for t,v in f],F,.4,.05,.3,1.15,.7,2.4,.35,rough=.5,rf=61,tl=.6); c=cry(d,[(t,v*.37) for t,v in f],F,.8,.05,.4,.8,.6,3)
    y=(a+.6*b+.55*c)*env(n,(0,0),(.06,1),(1.5,.95),(d,0)); y=bp(y,130,9000,1); return rev(sat(y*.5,1.5),ir(2.,.45,.02,size=.05),.32)
@snd('smiler_attack',-1)
def satt():
    y=mk(1.7); n=N(.75); e=env(n,(0,0),(.62,1),(.68,1),(.75,0))**2; add(y,unit(formant(noise(n),[env(n,(0,700),(.75,1500)),env(n,(0,2000),(.75,3400)),4200],(200,250,300,400,400)))*e,0,.6)
    m=N(1.); t0=.55; f=[(0,900),(.08,1650),(.5,1480),(1.,700)]; g=[[(0,900),(1.,1100)],[(0,2300),(1.,2000)],[(0,3400),(1.,3200)]]
    add(y,cry(1.,f,g,.5,.05,.35,1.1,1.,2.6,.3,rough=.8,rf=70,tl=.5)*env(m,(0,0),(.03,1),(.5,.8),(1.,0)),t0,.7); add(y,cry(1.,[(t,v*.11) for t,v in f],g,.9,.05,.4,.7,.7,3.5)*env(m,(0,0),(.02,1),(.6,.6),(1.,0)),t0,.6)
    add(y,chatter(.8,24),t0+.1,1.3); add(y,thump(50,.4,1.2,500),t0,1.7); return rev(y,ir(1.6,.5,.012,size=.04),.28)
@snd('faceling_murmur',-10,variants=2)
def face(i):
    y=babble(2.4,.8,False,(118,205)[i-1],(.95,1.12)[i-1]); n=len(y); m=[]
    # speech through skin: no mouth => heavy low-pass, nasal poles
    y=bp(y,90,620,2)+.5*reso(y,270,5)+.18*reso(y,980,7)+.03*unit(noise(n))*np.clip(rc(n,3),0,1)
    return rev(fade(unit(y),.08,.3),ir(1.1,.3,.01),.25)
def mask(x): 
    y=bp(x,120,1900,1); y=y+.7*reso(y,430,4)+.5*reso(y,1050,5); return rev(y,ir(.12,.4,.001,size=.004),.4)
def valve(): y=mk(.09); add(y,strike([310,690,1240],[.05,.03,.02],[1,.7,.4],.08),0); add(y,burst(.03,600,3500,.012),0,.8); return y
def puff(d,g=1.,s=1.): n=N(d); return unit(formant(noise(n),[560*s,1300*s,2500],(220,280,380,500,500)))*env(n,(0,0),(.05,1),(d,0))*g
@snd('player_hurt',-4,variants=3)
def hurt(i):
    s,f=[([('x',.09,1),('a',.2,1)],[(0,150),(.07,215),(.3,115)]),([('m',.06,.8),('A',.13,1),('x',.2,.8)],[(0,135),(.1,185),(.4,98)]),([('a',.3,1),('h',.12,.6)],[(0,170),(.06,245),(.25,165),(.42,120)])][i-1]
    v=speak(s,f,.85,.35,sub=.25,jit=.03,shim=.2,sm=.016); y=mk(.95); add(y,sat(v*.5,2.),0,1.); add(y,puff(.32),len(v)/SR-.06,.22); add(y,valve(),len(v)/SR+.02,.4); add(y,thump(90,.12,.8,500),0,.35); return mask(y)
@snd('player_down',-3)
def pdown():
    y=mk(2.4); v=speak([('A',.3,1),('x',.35,.8),('h',.3,.7)],[(0,190),(.12,205),(.6,105),(1.,78)],.9,.4,sub=.4,jit=.04,shim=.3); add(y,sat(v*.5,1.8),0,.9); b=mk(2.4); add(b,thump(66,.25,1,400),.62,1.3); add(b,cloth(.4),.55,1.2); add(b,thump(52,.35,1,350),.86,1.7); add(b,click(700,.03,1.5),.9,.3)
    for t in(1.25,1.75): add(y,puff(.4,1,1.3 if t<1.5 else .9),t,.3); add(y,valve(),t-.03,.35)
    r=mask(y); add(r,b,0,.8); return rev(r,ir(.8,.3,.008),.12)
@snd('player_death',-2)
def pdeath():
    y=mk(3.4); v=speak([('a',.45,1),('A',.4,.9),('x',.6,.6)],[(0,240),(.15,290),(.5,170),(1.5,62)],.8,.5,sub=.7,jit=.06,shim=.4); add(y,sat(v*.5,2.4),0,1.)
    for k in range(34): f=U(140,420); add(y,strike([f],[.07],[1],.1,.003,glide=f*.6),.5+R.beta(2,2.4)*1.6,.3)   # wet gurgle
    n=N(1.5); add(y,puff(1.5,1,.8)*(1+.3*rc(n,14)),1.45,.35); add(y,valve(),2.95,.5); r=mask(y); add(r,thump(46,.6,.8,250),.02,1.2); add(r,thump(55,.4,1,350),1.3,1.1)
    m=N(2.4); dr=glot(env(m,(0,98),(2.4,32)),.8,.004,.05,kmax=30); add(r,unit(bp(dr,30,900,1))*env(m,(0,0),(.4,1),(2.4,0)),.5,.28); return rev(r,ir(2.8,.25,.02,size=.06),.3)
@snd('revive',-4)
def revive():
    y=mk(2.6); n=N(.75); g=formant(noise(n)+.25*glot(env(n,(0,260),(.75,340)),1.,.03,.2),[env(n,(0,600),(.75,900)),env(n,(0,1500),(.75,2100)),2900],(200,240,320,400,400)); add(y,unit(g)*env(n,(0,0),(.55,1),(.68,.9),(.75,0)),.35,.75); add(y,puff(.8,1,.85),1.2,.5); add(y,valve(),1.15,.5); r=mask(y)
    for t,g in((0,1),(.27,.7),(.95,1),(1.22,.7)): add(r,thump(58,.25,.3,200),t,1.1*g)
    w=mk(2.6)
    for k,m in enumerate((57,64,69,73)): L=N(2.2-.12*k); q=glot(np.full(L,440*2**((m-69)/12))*(1+.003*np.sin(PI2*5*T(L))),1.7,.001,.02,kmax=10)*env(L,(0,0),(.7,1),(len(q) if 0 else L/SR,0)); add(w,q,.3+.12*k,.16)
    return rev(r[:len(w)]+w[:len(r)],ir(1.6,.4,.01),.25)
@snd('distant',-9,variants=6)
def distant(i):
    if i==1: y=mk(2); add(y,thump(50,.5,1.2,500),0,1.5); add(y,strike(metal(95,11),.9,np.linspace(1,.3,11),1.3),0,.6); add(y,thump(60,.3,1,500),.9,.5); return far(y,650,5.)
    if i==2:
        y=mk(3.6)
        for t,d in((0,1.1),(1.35,.8),(2.4,1.1)): n=N(d); add(y,unit(bp(noise(n)*(1+.8*rc(n,28)),90,1600,1))*env(n,(0,0),(.12,1),(d*.8,.7),(d,0)),t,.5); add(y,groan(d,34,230,1.3),t,.35); add(y,thump(80,.15,1,500),t+d-.05,.7)
        return far(y,1000,3.6)
    if i==3: return far(groan(4.2,46,135,1.2)+.5*groan(4.2,69,205,.8),1100,5.5)
    if i==4: y=mk(1.4); add(y,groan(.5,90,420),0,.12); add(y,thump(55,.4,1.3,900),.5,1.7); add(y,burst(.2,150,3500,.09),.5,1.3); add(y,strike(metal(140,10),.5,np.linspace(1,.3,10),.8),.5,.5); add(y,click(900,.04,1.5),.58,.6); return far(y,1300,5.)
    if i==5:
        s=[]; 
        for k in range(8): s+=[('h',.055,1),('a' if k%3 else 'e',.10,1-.07*k)]
        y=mk(2.); 
        for q,t in((1.,0),(1.13,.16)): add(y,speak(s,[(0,390*q),(.15,470*q),(.6,420*q),(1.3,300*q)],1.2,.35,scale=1.32,jit=.02,sm=.014),t,.6)
        h=ir(3.2,.35,.01,size=.06); return bp(rev(y,h,.8,.35)[::-1].copy(),250,2300,1)
    y=mk(3.8); t=0; k=0
    while t<3.4: g=np.exp(-t/1.5); q=mk(.25); add(q,thump(U(85,105),.11,.9,700),0,1); add(q,burst(.05,300,2800,.025),0,.9); add(y,bp(q,None,2600-600*t,1),t,g*U(.8,1)); t+=.255+U(-.015,.02)
    return far(y,1200,3.4,.3)
