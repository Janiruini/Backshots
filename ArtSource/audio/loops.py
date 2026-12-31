from lib import *
def hum(n,f0,amps,spread=.12,ch=1):
    """periodic hum: each harmonic is a narrow cluster of FFT bins => slow beating, perfect loop"""
    out=[]
    for c in range(ch):
        X=np.zeros(n//2+1,complex); d=n/SR
        for k,a in enumerate(amps,1):
            b=round(k*f0*d)
            if b>=n//2-9 or a==0: continue
            X[b]+=a*np.exp(1j*U(0,PI2))
            for j in range(-6,7):
                if j: X[b+j]+=a*.45*np.exp(-(j/d/spread/(1+k*.02))**2)*(R.standard_normal()+1j*R.standard_normal())*.6
        out.append(np.fft.irfft(X,n)*n/2)
    return out[0] if ch==1 else np.stack(out)
def tube(n,det=0.,bright=1.):
    """one magnetic-ballast fluorescent fixture: 120 Hz family + arc sizzle gated by the mains"""
    k=np.arange(1,75); f=120*k
    a=k**-.75*(1+1.6*np.exp(-((f-1100)/500.)**2)+1.3*bright*np.exp(-((f-2900)/900.)**2))*np.exp(R.normal(0,.55,len(k)))
    a[0]=1.4; a[1]=1.; a[2]=max(a[2],.55); a*=1/(1+(f/6500)**4)
    y=hum(n,120+det,a,.1)
    ph=np.round((120+det)*n/SR)*np.arange(n)/n
    gate=np.abs(np.cos(np.pi*ph))**10
    y+=.55*bright*bp(noise(n)*gate,2300,9500,2,True)*(1+.25*rc(n,.6))
    return y
@snd('l0_amb',loop=True,rms=-17)
def l0_amb():
    n=N(24); o=np.zeros((2,n))
    for i in range(6): o+=pan(tube(n,(i-2.5)/24*1.01*2,U(.6,1.2)),(i-2.5)/2.9)*U(.55,1)*(1+.13*rc(n,.25))
    o=unit(o); h=ir(.9,.5,.006,2,size=.02)
    o=rev(o,h,.45,.8,True)
    air=np.stack([bp(pink(n),60,420,2,True)*(1+.2*rc(n,.3)) for _ in 'ab'])+.35*np.stack([bp(pink(n),400,2500,1,True) for _ in 'ab'])
    duct=hum(n,29.5,[.6,1,.4,.25],.2)
    return unit(o)+.42*unit(air)+.22*unit(duct)
def drip(f=None,wet=1.):
    f=f or U(650,1500); n=N(.16); t=T(n); y=np.zeros(n)
    add(y,burst(.03,1500,8000,.006),0,.35)
    fr=f*(1+U(.25,.7)*np.minimum(t/.05,1)**1.5); y+=np.sin(PI2*np.cumsum(fr)/SR)*dec(n,U(.05,.1),.002)
    if U(0,1)<.6: add(y,strike([f*1.9],[.03],[.4],.05),U(.02,.05))
    return y
def groan(d=4.,f=70,mb=190,rough=1.):
    """stick-slip friction exciting big inharmonic steel modes"""
    n=N(d); f0=f*np.exp(.35*rc(n,.9)+.12*rc(n,5)*rough)
    s=glot(f0,.75,.05*rough,.3)*np.clip(.55+.5*rc(n,2.5),0,2)+.25*noise(n)
    y=resbank(s,metal(mb,11,.1),32,[1,.9,.9,.8,.7,.6,.5,.4,.35,.3,.2])
    return fade(unit(y)*env(n,(0,0),(d*.3,1),(d*.6,.7),(d,0)),.01,.1)
def pipeknock(b=None,t60=.5):
    b=b or U(140,260); r=(2*np.arange(1,9)+1)**2/9.; r=r[b*r<9000]
    y=strike(b*r*(1+U(-.02,.02,len(r))),t60*(1+np.arange(len(r)))**-.55,(1+np.arange(len(r)))**-.7,t60*1.3)
    return add(y,burst(.05,120,2500,.02),0,.8)
@snd('l1_amb',loop=True,rms=-18)
def l1_amb():
    n=N(30); hall=ir(5.5,.22,.05,2,size=.12)
    rum=np.stack([unit(bp(brown(n),22,95,2,True))*(1+.3*rc(n,.2)) for _ in 'ab'])
    airy=np.stack([unit(bp(pink(n),120,900,1,True))*(1+.25*rc(n,.25)) for _ in 'ab'])
    wetbus=np.zeros((2,n))
    for i in range(13): 
        q=drip(); t=U(0,30); p=U(-.9,.9); add(wetbus,pan(q,p),t,U(.5,1.7),True)
        if U(0,1)<.3: add(wetbus,pan(drip(),p),t+U(.2,.5),.6,True)
    for t in (4.5,16,24.5): add(wetbus,pan(bp(groan(U(3.5,5),U(38,60),U(120,190),.7),60,1100),U(-.8,.8)),t,.10,True)
    for t in (9.7,21.2): add(wetbus,pan(bp(pipeknock(U(60,90),.9),40,500),U(-.8,.8)),t,.8,True)
    m=hum(n,50,[1,.9,.5,.6,.35,.3,.2,.2,.12,.1,.1,.08],.25)*(1+.25*rc(n,.3))+.3*unit(bp(noise(n),180,420,2,True))*(1+.3*lfo(n,30*7))
    wetbus+=pan(bp(unit(m),40,700,2,True),.45)*.10
    w=conv(wetbus,hall,True)
    return .55*rum+.24*airy+1.05*w/np.sqrt(np.mean(w*w))
@snd('l2_amb',loop=True,rms=-16)
def l2_amb():
    n=N(28); tun=ir(2.4,.35,.02,2,size=.05)
    roar=unit(bp(brown(n),28,150,2,True)*(1+.28*rc(n,7)+.2*rc(n,.4)))
    boil=resbank(noise(n)*(1+.4*rc(n,12)),[62,96,143,211,318],[6,7,8,9,9],[1,.9,.7,.5,.3],True)
    o=np.stack([roar+.0,np.roll(roar,N(3.17))])*.5+pan(unit(boil),-.2)*.5
    for p,lo,hi,g in((-.8,2600,9000,.17),(.7,1700,6500,.15),(.1,4500,12000,.08)):
        s=unit(bp(noise(n),lo,hi,2,True))*(1+.1*rc(n,30))*np.exp(.28*rc(n,.35)); s+=.25*unit(reso(noise(n),U(2800,4200),22,True))*np.exp(.7*rc(n,.3))
        o+=pan(s,p)*g*1.25
    wet=np.zeros((2,n))
    for _ in range(9):
        t=U(0,28); iv=U(.05,.12); p=U(-.9,.9); f=U(1900,4800)
        for j in range(R.integers(4,16)):
            add(wet,pan(strike(f*np.array([1,1.47,2.31])*U(.98,1.02),[.03,.02,.012],[1,.6,.4],.05),p),t,U(.2,.8)*.65,True); t+=iv; iv*=U(1.05,1.3)
    for t,k in((3.1,3),(12.4,2),(19.2,1),(24.8,4)):
        b=U(130,210); p=U(-.8,.8)
        for j in range(k): add(wet,pan(bp(pipeknock(b,.7),70,1600),p),t+j*U(.33,.42),U(.5,.9),True)
    for t in (7.5,21.5):
        for j in range(22): 
            f=U(180,420); add(wet,pan(strike([f],[.09],[1],.12,.004,glide=f*.7),-.4),t+j*.075+U(0,.05),.22*np.sin(np.pi*(j+.5)/22),True)
    o+=rev(wet,tun,1.5,.8,True)*1.7
    return rev(o,tun,.2,.9,True)
def mid(m): return 440*2**((m-69)/12)
@snd('menu_music',loop=True,rms=-17)
def menu_music():
    D=60; n=N(D); pad=np.zeros((2,n)); keys=np.zeros((2,n)); C=7.5
    ch=[[38,57,60,64,65],[34,58,62,65,69],[41,57,60,64,67],[36,55,62,64,67],[43,58,62,65,69],[39,55,58,62,69],[45,55,60,62,64],[45,57,61,63,67]]
    for i,c in enumerate(ch):
        L=C+3.6; m=N(L); e=env(m,(0,0),(2.6,1),(C-.3,.85),(L,0))
        for j,nt in enumerate(c):
            for v in range(3):
                f=mid(nt)*(1+(v-1)*.0032+U(-.0008,.0008)); f0=np.full(m,f)*(1+.0015*np.sin(PI2*(U(.15,.4)*T(m)+U(0,1))))
                y=glot(f0,1.45 if j else 1.7,0,0,kmax=18 if j else 8); y=bp(y,None,U(700,1100) if j else 330,1)
                add(pad,pan(y*e,(v-1)*.75*(1 if j else .25)),i*C,(.55 if j else .5),True)
    # original sparse melody: (beat-time s, midi, vel)
    mel=[(1.2,76,.8),(2.6,74,.6),(3.5,69,.7),(5.8,72,.5),(8.9,74,.8),(10.2,77,.7),(11.4,76,.5),(12.3,69,.6),(16.1,79,.8),(17.3,76,.6),(18.4,72,.6),(20.9,71,.5),
         (23.6,72,.7),(24.9,67,.6),(26.3,74,.7),(31.2,77,.8),(32.5,74,.6),(33.4,70,.6),(35.6,69,.5),(38.6,74,.7),(39.8,70,.6),(41.3,67,.7),(43.2,69,.4),
         (46.3,72,.7),(47.6,74,.6),(49.,76,.8),(51.2,67,.5),(53.7,73,.7),(55.3,75,.6),(57.1,69,.5)]
    for t,m_,v in mel:
        f=mid(m_); L=N(3.2); tt=T(L)
        y=np.sin(PI2*f*tt+1.4*np.exp(-tt/.25)*np.sin(PI2*f*2*tt))*dec(L,3.,.006)+.35*np.sin(PI2*f*1.004*tt)*dec(L,2.4,.01)+.12*np.sin(PI2*f*3.93*tt)*dec(L,.35)
        y=fade(add(y,burst(.02,400,2500,.012),0,.12),.001,.3)
        add(keys,pan(y,U(-.45,.45)),t+U(-.03,.03),v,True)
        add(keys,pan(bp(y,None,1300,1),U(-.8,.8)),t+.9,v*.3,True)
    hall=ir(5,.25,.03,2,size=.07)
    x=rev(unit(pad),hall,.55,.75,True)+.85*rev(unit(keys),hall,.7,.6,True)
    dr=unit(hum(n,36.71,[1,.7,.35,.2,.12],.12))*(.6+.25*lfo(n,2)); x+=.32*dr
    # rising wrongness: far cluster in the second half
    cl=sum(hum(n,mid(q),[1,.3,.1],.35) for q in (81,82,87)); x+=.10*rev(pan(unit(cl)*np.clip(np.sin(np.pi*(T(n)/D*1.6-.6)),0,1)**2,.3),hall,1,0,True)
    off=(.0021*lfo(n,31)+.0012*rc(n,.7)+.00016*lfo(n,60*7)+.00006*rc(n,14))*SR
    x=warp(x,off,True)*(1+.04*rc(n,1.2)); x=bp(sat(x*.45,1.2,.12),45,4300,1,True)
    his=np.stack([bp(noise(n),900,9000,1,True) for _ in 'ab'])*.012
    cr=np.stack([grains(D,7,700,7000,.0012,circ=True,pw=5) for _ in 'ab'])*.05
    return unit(x)+unit(his)*.035+cr/np.abs(cr).max()*.35
@snd('chase_music',loop=True,rms=-14)
def chase():
    D=24; n=N(D); s=D/256; dr=np.zeros((2,n)); mt=np.zeros((2,n))
    def drum(f,l,nz=.5):
        m=N(l); t=T(m); y=np.sin(PI2*np.cumsum(f*(1+1.6*np.exp(-t/.018)+.25*np.exp(-t/.09)))/SR)*dec(m,l*.95,.001)
        y+=.35*np.sin(PI2*np.cumsum(f*1.59*(1+.5*np.exp(-t/.02)))/SR)*dec(m,l*.45)
        return fade(sat(add(y,burst(.06,150,3500,.035),0,nz),1.8),.0005,.03)
    K=[drum(47,.7),drum(45,.7)]; TM=[drum(f,.42,.7) for f in (78,92,69,110)]; big=drum(36,1.5,.9)
    base=[1,0,0,.5, 0,0,.8,0, 1,0,.45,0, .7,0,.6,.4]
    for b in range(16):
        inten=.72+.28*((b%8)/7)
        for k in range(16):
            t=(b*16+k)*s
            if base[k]: add(dr,pan(K[k%2],0),t,base[k]*inten,True)
            if (k in(3,6,7,11,14)) and U(0,1)<.35+.6*inten*(b%4>0): add(dr,pan(TM[R.integers(4)],U(-.7,.7)),t,U(.35,.7)*inten,True)
            if b%8==7 and k>=8: add(dr,pan(TM[(k//2)%4],(k-12)/5),t,.4+.07*(k-8),True)
            if k%2==0: add(mt,pan(burst(.05,3800,11000,.022 if k%4 else .04),(-1)**k*.3+.2),t,.16*inten*U(.6,1),True)
            if k in(4,12): add(mt,pan(strike(metal(310,10,.08),.22,np.linspace(1,.4,10),.35),-.3)+pan(burst(.35,700,6000,.16),.15)*1.2,t,.30*inten,True)
        if b%4==0: add(dr,pan(big,0),b*16*s,1.1,True)
    # ostinato bass, distorted
    bs=np.zeros(n); pat=[38,38,39,38,38,41,39,38]
    for k in range(128):
        q=pat[k%8]+(1 if (k//32)%2 and k%8>3 else 0)-12*(k%8==0)*0
        m=N(s*1.9); y=glot(np.full(m,mid(q-12)),.8,.002,0,kmax=40)*env(m,(0,0),(.006,1),(s*1.2,.6),(s*1.9,0)); add(bs,y,k*2*s,U(.8,1),True)
    bs=sat(bp(unit(bs),35,1100,2,True)*.9,2.2)*.5
    # dissonant bowed clusters with 4-bar risers
    st=np.zeros((2,n))
    for sec in range(4):
        L=6.; m=N(L)
        for j,q in enumerate((62,63,68,69,74,75)):
            up=(12 if sec%2 else 5)+U(-1,1); g=mid(q)*2**(up/12*(T(m)/L)**2.2)
            y=glot(g*(1+.006*np.sin(PI2*(5.5+j*.2)*T(m)+j)),.95,.006,.1,kmax=45)
            trem=.55+.45*np.abs(np.sin(np.pi*T(m)/s/1.0+j*.02))**.7
            y=resbank(y,[480,900,1500,2700,3900],[4,4,5,5,5],[1,.9,.8,.6,.4])*trem*env(m,(0,0),(.4,.35),(L*.7,.6),(L-.05,1.15),(L,0))
            add(st,pan(unit(y)*env(m,(0,0),(.4,.3),(L*.97,1),(L,0)),(j-2.5)/3),sec*6,.35,True)
        nz=bp(noise(m),700,None,1)*env(m,(0,0),(L*.5,.08),(L-.03,1),(L,0))**1.5; add(st,np.stack([nz,np.roll(nz,900)]),sec*6,.13,True)
    room=ir(1.6,.4,.012,2,size=.04)
    x=rev(dr,room,.22,1,True)*1.05+rev(mt,room,.3,1,True)*1.3+np.stack([bs,bs])*.85+rev(st,room,.5,.8,True)*.62
    return bp(sat(x*.5,1.5),30,None,2,True)
@snd('lamp_buzz',loop=True,rms=-18)
def lamp_buzz():
    n=N(12); y=unit(tube(n,0,1.6)); f=np.zeros(n)
    for _ in range(7): add(f,grains(U(.08,.3),220,1800,9000,.0015),U(0,12),U(.5,1),True)
    y=y*(1+.12*rc(n,3)-.25*np.clip(rc(n,5)-1.6,0,1))+.5*f/np.abs(f).max()*2
    return bp(rev(y,ir(.35,.5,.003),.25,1,True),90,None,1,True)
@snd('breaker_hum',loop=True,rms=-17)
def breaker_hum():
    n=N(12); a=np.array([.45,1.3,.3,.8,.25,.5,.15,.35,.12,.3,.1,.22,.08,.18,.06,.12,.05,.1,.05,.08,.04,.07,.03,.06,.03,.05])
    y=hum(n,60,a,.1); y=unit(y+.35*reso(y,240,9,True)); lam=bp(sat(y,2.5),500,3500,1,True)*(.6+.3*rc(n,1.3)) # rattling panel laminations
    c=np.zeros(n)
    for _ in range(5): add(c,grains(U(.03,.12),300,1500,9000,.001),U(0,12),1,True)
    return y+.35*unit(lam)*.8+.25*c/np.abs(c).max()*3+.05*unit(bp(noise(n),300,4000,1,True))
@snd('noclip_hum',loop=True,rms=-16)
def noclip_hum():
    n=N(16); t=T(n); src=np.zeros(n)
    for f,g in((55,1),(58.25,.7),(82.5,.6),(116.5,.5),(174.6,.35),(233.9,.3)):
        src+=g*glot(np.round(f*(1)*16/6)*6/16*np.ones(n)*(1+.012*lfo(n,R.integers(2,7))),.7,.002,.05,circ=True,kmax=60)
    src=unit(src)+.5*unit(bp(noise(n),300,7000,1,True))
    d1=(.0032+.0029*lfo(n,3))*SR; d2=(.0061+.0055*lfo(n,5))*SR
    y=src+.85*warp(src,-d1,True)-.75*warp(src,-d2,True); y=y+.5*warp(y,-(.0105+.004*lfo(n,2))*SR,True)
    y=unit(y)*(1+.3*rc(n,.6))
    # granular stutters: frozen, decimated grains
    g=np.zeros(n)
    for _ in range(26):
        L=N(U(.018,.055)); i=R.integers(0,n-L); h=R.integers(5,22); q=np.repeat(y[i:i+L:h],h)[:L]; q=fade(q,.001,.001); k=R.integers(4,16)
        t0=U(0,16); p=U(.8,1.25)
        for j in range(k): add(g,q,t0+j*L/SR,np.sin(np.pi*(j+.5)/k),True)
    # endless falling shepard tones
    sh=np.zeros(n)
    po=0.
    for j in range(8):
        u=(t/16+j)/8; f=6000*2**(-8*u); w=np.sin(np.pi*u)**2; ph=po+np.cumsum(f)/SR; po=ph[-1]; sh+=w*np.sin(PI2*ph)   # amplitude ~0 at ends; neighbour voices hand over
    k=N(.25); r=np.linspace(0,1,k); 
    sh=sat(sh*(.7+.3*np.sign(lfo(n,16*9,0))*0+.3*lfo(n,16*31,0)),1.2)
    sub=np.sin(PI2*np.round(41*16)*t/16)*(.7+.3*lfo(n,11))
    x=y+.7*bp(g,200,8000,1,True)+.35*unit(sh)+.75*sub
    m=n; x[:k]*=1
    return rev(x,ir(2.2,.6,.01),.4,.8,True)
@snd('steam_loop',loop=True,rms=-17)
def steam():
    n=N(12); a=noise(n); y=unit(bp(a,1600,11000,1,True))*(1+.12*rc(n,40)+.12*rc(n,3))
    y+=.35*unit(resbank(noise(n),[2350,3480,5200,7100],[14,18,16,14],[.8,1,.8,.6],True))*(1+.3*rc(n,8))
    y+=.4*unit(bp(brown(n),90,500,1,True))*(1+.4*rc(n,18)); sp=grains(12,60,1500,9000,.003,circ=True,pw=3)
    return rev(y+.35*unit(sp),ir(.7,.5,.005),.25,1,True)
@snd('generator_loop',loop=True,rms=-15)
def gen_loop():
    n=N(12); y=unit(engine(np.full(n,38.)*(1+.012*rc(n,1.5)),True))
    h=hum(n,60,[.5,1,.3,.6,.2,.3,.1,.25,.1,.2,.1,.15],.15); w=hum(n,741.3,[1,.4,.3],.9)*(1+.2*rc(n,4))
    fan=unit(bp(pink(n),250,3500,1,True))*(1+.2*lfo(n,12*19)); rt=grains(12,110,1500,6000,.003,circ=True,pw=3)
    return rev(y+.3*unit(h)+.09*unit(w)+.22*fan+.10*unit(rt),ir(.8,.4,.006),.28,1,True)
@snd('elevator_loop',loop=True,rms=-17)
def elev():
    n=N(14); m=unit(hum(n,58,[1,.8,.7,.35,.3,.25,.2,.12,.1,.1],.3))*(1+.08*rc(n,3))
    g=unit(hum(n,372,[1,.55,.35,.25,.12],1.6))*(1+.25*lfo(n,14*9)+.15*rc(n,5)); wi=unit(bp(pink(n),80,700,1,True))*(1+.25*rc(n,.7))
    c=np.zeros(n)
    for k in range(14):
        for o,a in((0,1),(.11,.65)): add(c,strike(metal(U(150,165),8,.03),.12,np.linspace(1,.2,8),.25)+np.pad(burst(.06,90,900,.03),(0,N(.25)-N(.06))),k+.2+o+U(-.01,.01),a*U(.6,1),True)
    rt=grains(14,70,900,4500,.004,circ=True,pw=3)*(1+.5*rc(n,2)); sq=np.zeros(n)
    for tt in (5.3,11.1): add(sq,groan(1.3,120,420,.5),tt,.12,True)
    return rev(.8*m+.16*g+.5*wi+.42*c+.09*unit(rt)+sq,ir(.6,.35,.004),.35,1,True)
@snd('heartbeat_loop',loop=True,rms=-17)
def heart():
    n=N(12); y=np.zeros(n)
    def th(f,l,g):
        m=N(l); t=T(m); x=np.sin(PI2*np.cumsum(f*(.75+.7*np.exp(-t/.035)))/SR)*np.minimum(1,t/.008)*np.exp(-t/(l*.22))
        x+=.8*np.sin(PI2*np.cumsum(f*2.1*(.8+.5*np.exp(-t/.03)))/SR)*np.minimum(1,t/.006)*np.exp(-t/(l*.12))
        x+=1.1*bp(noise(m),90,420,2)*np.exp(-t/(l*.13)); return fade(sat(x*g,1.7),.002,.05)
    for k in range(14):
        t=k*12/14; add(y,th(U(57,61),.42,1.),t+.03,U(.93,1),True); add(y,th(U(70,75),.3,.75),t+.03+.29,U(.62,.72),True)
    bl=np.zeros(n)
    for k in range(14): add(bl,fade(bp(noise(N(.5)),90,420,2)*env(N(.5),(0,0),(.12,1),(.5,0))),k*12/14+.06,.10,True)
    y=y+bl; return bp(rev(y+1.2*bp(y,110,None,1,True),ir(.35,.2,.004),.25,1,True),None,800,1,True)
@snd('breath_tired_loop',loop=True,rms=-18)
def breath():
    n=N(13.2); y=np.zeros(n); c=2.2
    for k in range(6):
        d=U(.8,.9); m=N(d); a=fade(noise(m)*env(m,(0,0),(.12,.55),(d*.6,1),(d,0))*(1+.12*rc(m,25)))
        i=formant(a,[np.linspace(620,820,m),np.linspace(1500,1900,m),2700],(260,320,420,500,500))
        add(y,unit(i)*env(m,(0,0),(d*.5,1),(d,0)),k*c+.05+U(0,.03),.7*U(.9,1.1),True)
        d2=U(1.,1.12); m=N(d2); a=noise(m)*(1+.25*rc(m,30)); vo=glot(env(m,(0,125),(d2,88)),1.4,.03,.2)*.05
        e=formant(a*.6+vo*env(m,(0,1),(.4,.3),(d2,0)),[np.linspace(520,390,m),np.linspace(1150,950,m),2300],(200,260,380,500,500))
        add(y,unit(e)*env(m,(0,0),(.07,1),(.35,.65),(d2,0)),k*c+1.02+U(0,.03),1.*U(.9,1.1),True)
        for t,g in((.02,.5),(.99,.8)): # rubber exhale/inhale valve flap
            add(y,strike([310,690,1240],[.05,.03,.02],[1,.7,.4],.08)+np.pad(burst(.03,600,3500,.012),(0,N(.08)-N(.03))),k*c+t,g*.9,True)
    y=y+.55*reso(y,430,4,True)+.35*reso(y,1080,5,True)
    return rev(bp(y,130,2600,1,True),ir(.12,.4,.001,size=.004),.45,1,True)
def babble(d,rate=1.,whisper=True,f0=110,scale=1.):
    seg=[]; t=0; V=list('aeiouxA'); C=list('ssSfhtkplmnrwyv')
    while t<d:
        for _ in range(R.integers(2,7)):
            for q,l in((C[R.integers(len(C))],U(.05,.12)),(V[R.integers(len(V))],U(.07,.18))): seg.append((q,l/rate,U(.6,1))); t+=l/rate
        l=U(.12,.45); seg.append(('_',l,0)); t+=l
    n=sum(s[1] for s in seg)
    f=[(k*.35,f0*U(.85,1.2)) for k in range(int(n/.35)+2)]
    return speak(seg,f,whisper=whisper,scale=scale,bwm=1.)
@snd('whisper_loop',loop=True,rms=-19)
def whisper():
    n=N(20); y=np.zeros(n)
    for v in range(5):
        t=U(0,20); near=v<2
        for _ in range(3):
            q=babble(U(3,5),U(.85,1.25),scale=U(.9,1.22)); 
            if v%3==2: q=q[::-1].copy()
            q=fade(q,.2,.3); q=q if near else bp(q,300,3000,1)
            add(y,q,t,(.9 if near else .5)*U(.7,1),True); t+=20/3*U(.9,1.1)
    y=bp(y,250,None,2,True); h=ir(2.8,.5,.02)
    pre=np.roll(conv(y[::-1].copy(),h,True)[::-1],0)  # reversed-reverb swell before syllables
    return y+.32*conv(y,h,True)+.22*pre
def wetclick():
    f=U(500,1900); m=N(U(.02,.05)); t=T(m); y=np.sin(PI2*np.cumsum(f*(1+U(.4,1.4)*t/t[-1]))/SR)*dec(m,U(.012,.035),.0006)
    return fade(y+.7*bp(noise(m)*dec(m,.01),900,6500),.0002,.004)
@snd('bacteria_idle_loop',loop=True,rms=-17)
def bact():
    n=N(18); k=np.zeros(n); t=0
    while t<17.5:
        c=R.integers(5,26); iv=U(.02,.07)
        for j in range(c): add(k,wetclick(),t,U(.25,1)*(1-.4*j/c),True); t+=iv*U(.5,1.5); iv*=U(.96,1.1)
        t+=U(.2,1.)
    w=np.zeros(n)
    for tt in np.arange(0,18,2.6):
        d=U(1.6,3.2); m=N(d); s=glot(np.exp(np.log(U(18,42))+.55*rc(m,1.5)),.35,.12,.5,fmax=9000,kmax=120)
        q=resbank(s,metal(U(330,620),10,.1),40,np.linspace(1,.4,10)); add(w,unit(q)*env(m,(0,0),(d*.35,1),(d*.7,.6),(d,0)),tt+U(0,.8),U(.4,.9),True)
    f=62*np.exp(.12*rc(n,.5)+.03*rc(n,5)); mo=glot(f,1.05,.03,.25,.7,True)+.35*noise(n)
    mo=formant(mo,[400+110*rc(n,.4),850+180*rc(n,.35),2300],(110,140,220,300,380),True,.86)*np.clip(.7+.5*rc(n,.35),.12,2)
    mo2=formant(glot(f*1.06*np.round(1),1.1,.03,.2,.5,True),[330,720,2200],circ=True,scale=.8)*np.clip(.4+.5*rc(n,.3),0,2)
    y=.75*k/np.sqrt(np.mean(k*k))*.85+.55*w+.6*unit(sat(unit(mo)*.6,1.6))+.35*unit(mo2)
    return rev(y,ir(1.1,.4,.008),.35,1,True)
def chatter(d,r=14):
    y=np.zeros(N(d)); t=0
    while t<d-.03:
        f=U(.93,1.07); add(y,strike(np.array([1450,2380,3650,5400])*f,[.018,.013,.009,.006],[1,.9,.6,.4],.03,.0002)+np.pad(burst(.012,2000,9000,.005),(0,N(.03)-N(.012))),t,U(.4,1)); t+=U(.75,1.25)/r
    return y
@snd('smiler_loop',loop=True,rms=-18)
def smiler():
    n=N(16); y=np.zeros(n)
    for f,g in((1180,1),(1252,.8),(1874,.5),(2650,.3)):
        ph=PI2*(round(f*16)*np.arange(n)/n)+f*.0035*rc(n,1.2)+1.6*lfo(n,16*5)+.8*rc(n,20)
        e=np.clip(.6+.4*rc(n,.4),0,2); y+=g*e*(.35*np.sin(ph)+.75*unit(bp(noise(n),None,45,2,True))*np.sin(ph)*1.)
    y=unit(y); br=np.zeros(n)
    for k in range(5):
        for off,d,s in((0,1.5,1.25),(1.65,1.4,.95)):
            m=N(d); q=formant(noise(m),[600*s,2300*s,3300*s],(200,260,300,400,400)); add(br,unit(bp(q,900,None,1))*env(m,(0,0),(d*.6 if s>1 else .3,1),(d,0)),k*3.2+off,U(.6,.9),True)
    c=np.zeros(n)
    for tt in (.9,3.4,4.1,7.6,9.2,12.2,13.1): add(c,chatter(U(.4,1.1),U(11,18)),tt,U(.5,1),True)
    low=unit(bp(brown(n),60,220,2,True))*(.5+.2*rc(n,.4))
    return rev(.55*y+.6*br+1.1*c/np.abs(c).max()*1.6+.3*low,ir(1.6,.7,.01),.45,.9,True)
@snd('moth_loop',loop=True,rms=-17)
def moth():
    n=N(12); r=21*(1+.09*rc(n,.7)+.03*rc(n,4)); ph=np.cumsum(r)/SR; ph*=round(ph[-1])/ph[-1]
    dn=np.clip(np.cos(PI2*ph),0,1)**3; up=np.clip(np.cos(PI2*ph+2.7),0,1)**5; amp=np.clip(.85+.25*rc(n,1.2),.3,1.5)
    y=1.*unit(bp(noise(n)*dn,70,650,1,True))+.4*unit(bp(noise(n)*up,350,1900,1,True))+.22*unit(bp(noise(n)*(dn+up)**2,2000,7500,1,True))
    y+=.75*unit(bp(dn-dn.mean(),18,120,2,True)); pw=grains(12,240,2500,9000,.0016,e=.15+dn,circ=True,pw=2)
    y=(y+.2*unit(pw))*amp+.07*unit(bp(glot(np.full(n,168.)*(1+.05*rc(n,2)),.6,.03,.3,circ=True),200,3000,1,True))*np.clip(rc(n,.5),0,2)
    return rev(y,ir(.6,.3,.006),.22,1,True)
