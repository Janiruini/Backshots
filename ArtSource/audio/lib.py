import numpy as np, wave, os, zlib, re
SR=44100
OUT=r"C:\Users\jan22\Desktop\backrooms game\Backshots\Assets\Resources\Audio"
PI2=2*np.pi
class _R:
    g=np.random.default_rng(0)
    def __getattr__(s,k): return getattr(_R.g,k)
R=_R()
REG={}
def snd(name,peak=-1.,loop=False,rms=-16.,variants=0):
    def d(fn):
        for i in (range(1,variants+1) if variants else [None]):
            nm=name if i is None else f"{name}_{i}"
            REG[nm]=dict(fn=fn,i=i,peak=peak,loop=loop,rms=rms)
        return fn
    return d
def N(s): return int(round(s*SR))
def U(a,b,n=None): return R.uniform(a,b,n)
def T(n): return np.arange(n)/SR
def db(x): return 10**(x/20)
def nrm(x): return x/(np.max(np.abs(x))+1e-12)
def unit(x): return x/(np.sqrt(np.mean(x*x))+1e-12)
def noise(n): return R.standard_normal(n)
def _spec(x,H,circ,tail=.6):
    n=x.shape[-1]; M=n if circ else 1<<int(np.ceil(np.log2(n+N(tail))))
    f=np.fft.rfftfreq(M,1/SR); f[0]=1e-3
    return np.fft.irfft(np.fft.rfft(x,M)*H(f),M)[...,:n]
def _bw(s,o):
    H=1
    for k in range(1,o+1): H=H/(s-np.exp(1j*np.pi*(2*k+o-1)/(2*o)))
    return H
def bp(x,lo=None,hi=None,o=2,circ=False):
    """causal Butterworth response applied in the frequency domain (periodic when circ)"""
    def H(f):
        h=np.ones(len(f),complex)
        if hi: h=h*_bw(1j*f/hi,o)
        if lo: h=h*_bw(-1j*lo/f,o)
        return h
    return _spec(x,H,circ)
def reso(x,f0,Q,circ=False):
    def H(f):
        s=1j*f/f0; return (s/Q)/(s*s+s/Q+1)
    return _spec(x,H,circ)
def resbank(x,fs,Qs,am,circ=False):
    def H(f):
        h=0
        for a,b,c in zip(fs,np.broadcast_to(Qs,len(fs)),am):
            s=1j*f/a; h=h+c*(s/b)/(s*s+s/b+1)
        return h
    return _spec(x,H,circ,1.5)
def tilt(x,p,circ=False): return _spec(x,lambda f:(np.maximum(f,20)/1000.)**p,circ)
def pink(n): return unit(tilt(noise(n),-.5,True))
def brown(n): return unit(tilt(noise(n),-1.,True))
def rc(n,rate):
    """smooth random curve, periodic over n, ~unit variance"""
    m=max(4,int(round(n/SR*rate))); p=R.standard_normal(m)
    u=np.arange(n)*m/n; i=u.astype(int); t=u-i
    a,b,c,d=p[(i-1)%m],p[i%m],p[(i+1)%m],p[(i+2)%m]
    return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
def lfo(n,cycles,ph=None):
    return np.sin(PI2*(cycles*np.arange(n)/n+(U(0,1) if ph is None else ph)))
def env(n,*pts):
    """piecewise env, points (sec,val), smoothstep interpolated"""
    t=T(n); ts=[p[0] for p in pts]; vs=np.array([p[1] for p in pts],float)
    u=np.interp(t,ts,np.arange(len(ts))); i=np.minimum(u.astype(int),len(ts)-2); f=u-i; f=f*f*(3-2*f)
    return vs[i]*(1-f)+vs[i+1]*f
def dec(n,t60,att=.001):
    t=T(n); return np.exp(-6.91*t/t60)*np.minimum(1,t/att)
def add(b,x,t,g=1.,circ=False):
    i=N(t); n=b.shape[-1]; L=x.shape[-1]
    if circ:
        if L>n: raise ValueError
        i%=n; k=min(L,n-i); b[...,i:i+k]+=g*x[...,:k]
        if k<L: b[...,:L-k]+=g*x[...,k:]
    else:
        k=min(L,n-i)
        if k>0: b[...,i:i+k]+=g*x[...,:k]
    return b
def fade(x,a=.002,b=.02):
    x=x.copy(); n=x.shape[-1]; a=min(N(a),n//2); b=min(N(b),n//2)
    x[...,:a]*=.5-.5*np.cos(np.pi*np.arange(a)/a); x[...,n-b:]*=.5+.5*np.cos(np.pi*(np.arange(b)+1)/b)
    return x
def sat(x,d=1.,bias=0.):
    """4x oversampled tanh"""
    n=x.shape[-1]; X=np.fft.rfft(x); M=4*n; Y=np.zeros(x.shape[:-1]+(M//2+1,),complex); Y[...,:X.shape[-1]]=X
    y=np.tanh(np.fft.irfft(Y,M)*4*d+bias)-np.tanh(bias)
    return np.fft.irfft(np.fft.rfft(y)[...,:n//2+1],n)/4
def pan(x,p):
    a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)])
def ir(t60=2.,hf=.35,pre=.01,ch=1,early=8,size=.03):
    """synthetic room: band-wise exponentially decaying noise + sparse early reflections"""
    n=N(t60*1.05+pre); out=[]
    for c in range(ch):
        y=np.zeros(n); edges=[None,160,400,1000,2500,6000,None]
        w=noise(n)
        for b in range(6):
            tt=t60*(1-(1-hf)*(b/5.)**.8)*(.85 if b==0 else 1)
            y+=bp(w,edges[b],edges[b+1],2)*np.exp(-6.91*T(n)/tt)*(1-.09*b)
        y*=np.minimum(1,T(n)/(.4*size+.001)); y/=np.sqrt(np.sum(y*y))
        z=np.zeros(n); z[N(pre):]=y[:n-N(pre)]
        for k in range(early):
            i=N(pre*.5+U(.1,1)*size); 
            if i<n: z[i]+=U(-1,1)*.35/(1+k*.4)
        out.append(fade(z,.0002,.05))
    return out[0] if ch==1 else np.stack(out)
def conv(x,h,circ=False):
    n=x.shape[-1]; m=h.shape[-1]
    if circ:
        if m>n: h=h[...,:n]
        return np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(h,n),n)
    L=n+m; M=1<<int(np.ceil(np.log2(L)))
    return np.fft.irfft(np.fft.rfft(x,M)*np.fft.rfft(h,M),M)[...,:L]
def rev(x,h,wet=.3,dry=1.,circ=False):
    y=wet*conv(x,h,circ)
    y[...,:x.shape[-1]]+=dry*x
    return y
def strike(fs,t60,am,dur,att=.0004,glide=0.):
    n=N(dur); t=T(n); y=np.zeros(n); g=glide*np.exp(-t/.02)
    for f,d,a in zip(fs,np.broadcast_to(t60,len(fs)),np.broadcast_to(am,len(fs))):
        if f<18000: y+=a*np.exp(-6.91*t/d)*np.sin(PI2*f*(t+(0 if not glide else np.cumsum(g)/SR)))
    return fade(y*np.minimum(1,t/att),.0001,.01)
def metal(base,k=9,sp=.06):
    r=np.array([1,1.58,2.24,2.92,3.61,4.46,5.43,6.79,8.21,9.7,11.6,13.9])[:k]
    return base*r*(1+U(-sp,sp,k))
def burst(dur,lo,hi,t60,att=.0005,o=2):
    n=N(dur); return fade(bp(noise(n)*dec(n,t60,att),lo,hi,o),.0002,.01)
def grains(dur,rate,lo,hi,gl=.004,e=None,circ=False,pw=2.):
    """granular crackle / grit: Poisson impulses w. heavy-tailed levels, convolved with a noise grain"""
    n=N(dur); p=np.zeros(n); k=R.poisson(rate*dur); i=R.integers(0,n,k)
    np.add.at(p,i,R.uniform(0,1,k)**pw*R.choice([-1,1],k))
    if e is not None: p*=e
    y=0
    for j in range(3):
        q=p if j==0 else p*(R.random(n)<.6)
        g=noise(N(gl*3))*np.exp(-T(N(gl*3))/(gl*.45*U(.6,1.5)))
        y=y+conv(q,g,circ)[...,:n]
    return bp(y,lo,hi,2,circ)
def warp(x,off,circ=False):
    """read x at time+off(samples) with cubic interpolation"""
    n=x.shape[-1]; u=np.arange(n)+off; i=np.floor(u).astype(int); t=u-i
    g=(lambda j:x[...,j%n]) if circ else (lambda j:np.where((j>=0)&(j<n),x[...,np.clip(j,0,n-1)],0))
    a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
    return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
def glot(f0,tl=1.1,jit=.012,shim=.06,sub=0.,circ=False,div=1,kmax=170,fmax=15000):
    """band-limited voiced source with jitter, shimmer and period-doubling sub-harmonics"""
    n=len(f0); f=f0*(1+jit*rc(n,45)+jit*.7*rc(n,9)); ph=np.cumsum(f)/SR
    if circ:
        q=6*div; k=max(q,q*round(ph[-1]/q)); f=f*k/ph[-1]; ph=np.cumsum(f)/SR
    y=np.zeros(n); K=min(kmax,int(fmax/f.min()))
    for k in range(1,K+1):
        m=np.clip((fmax-k*f)/800.,0,1)
        y+=k**-tl*m*np.cos(PI2*k*ph+.35*np.sin(k*1.7))
    y*=1+shim*rc(n,50)
    if sub: y*=1+sub*np.cos(PI2*ph/2)+sub*.6*np.cos(PI2*ph/3+1)
    return y
def tvf(x,mask,circ=False,W=1008,H=252):
    n=len(x); xp=np.concatenate([x[-W:],x,x[:W+H]]) if circ else np.concatenate([np.zeros(W),x,np.zeros(W+H)])
    nf=(len(xp)-W)//H+1; w=np.sqrt(.5-.5*np.cos(PI2*np.arange(W)/W)); f=np.fft.rfftfreq(W,1/SR)
    c=np.arange(nf)*H-W+W//2; c=c%n if circ else np.clip(c,0,n-1)
    fr=xp[np.arange(nf)[:,None]*H+np.arange(W)]*w
    Y=np.fft.irfft(np.fft.rfft(fr)*mask(c,f),W)*w; out=np.zeros(len(xp))
    for i in range(nf): out[i*H:i*H+W]+=Y[i]
    return out[W:W+n]/2
def formant(x,F,bw=(80,100,150,260,380),circ=False,scale=1.,hi=(3500,4600)):
    """cascade formant filter; F = list of tracks (arrays len n)"""
    n=len(x); tr=[np.broadcast_to(np.asarray(a,float),n) for a in F]+[np.full(n,float(h)) for h in hi]
    def m(c,f):
        f=np.maximum(f,30)[None]; H=1.
        for a,b in zip(tr,bw):
            q=(a[c]*scale)[:,None]; H=H*q*q/np.sqrt((q*q-f*f)**2+(f*b)**2)
        return H
    return tvf(x,m,circ)
PH=dict(a=(740,1150,2440,1,.1),A=(660,1700,2400,1,.1),e=(530,1840,2480,1,.1),i=(280,2250,3000,.8,.1),o=(520,860,2400,1,.1),
 u=(310,870,2240,.8,.1),x=(500,1450,2500,.9,.1),l=(360,1250,2700,.6,.03),m=(250,1050,2200,.35,.0),n=(260,1500,2500,.35,.0),
 r=(420,1200,1650,.6,.04),w=(300,640,2150,.6,.05),y=(280,2100,2900,.6,.05),h=(560,1500,2500,.03,.9),v=(280,1100,2300,.4,.15),
 p=(400,900,2300,0,0),t=(400,1700,2600,0,0),k=(350,1900,2500,0,0),s=(350,1700,2600,0,0),S=(350,1800,2500,0,0),f=(340,1100,2300,0,0))
PH['_']=(500,1500,2500,0,0)
FR=dict(s=(4500,10000,.5),S=(2000,6500,.55),f=(1400,9000,.2),t=(2500,8000,.5),k=(1300,3500,.5),p=(300,1800,.35),v=(1500,6000,.08))
def speak(segs,f0,tl=1.1,breath=.12,whisper=False,scale=1.,jit=.012,shim=.06,sub=0.,sm=.022,bwm=1.):
    """tiny articulatory-ish speech synth. segs=[(phoneme,dur,amp)], f0=[(t,Hz)...]"""
    n=N(sum(s[1] for s in segs)+.08); F=np.zeros((3,n)); V=np.zeros(n); A=np.zeros(n); fr=np.zeros(n); p=N(.03)
    F[:]=np.array(PH[segs[0][0]][:3])[:,None]
    for j,(q,d,a) in enumerate(segs):
        L=N(d); P=PH[q]
        if q=='h' and j+1<len(segs): P=PH[segs[j+1][0]][:3]+(.03,.9)
        F[:,p:]=np.array(P[:3])[:,None]; V[p:p+L]=P[3]*a; A[p:p+L]=P[4]*a
        if q in FR:
            lo,hi,g=FR[q]; z=noise(L)
            if q in 'ptk':
                e=np.zeros(L); h=int(L*.55); e[h:]=dec(L-h,.05); z*=e
            else: z*=np.sin(np.pi*np.arange(L)/L)**.6
            fr[p:p+L]+=bp(z,lo,hi,2)*g*a
        p+=L
    k=np.hanning(N(sm*2)); k/=k.sum(); pad=len(k)
    S=lambda z:np.convolve(np.pad(z,pad,mode='edge'),k,'same')[pad:-pad]
    F=[S(z)*(1+.02*rc(n,6)) for z in F]; V=S(V); A=S(A)
    f=env(n,*f0) if not np.isscalar(f0) else np.full(n,float(f0))
    src=noise(n)*(A+V)*.6 if whisper else glot(f,tl,jit,shim,sub)*V+noise(n)*(A*.7+V*breath)
    y=formant(src,F,tuple(b*bwm*(1.5 if whisper else 1) for b in (80,100,150,260,380)),scale=scale)
    return fade(unit(y)+unit(fr)*np.sqrt(np.mean(fr**2))*6 if np.any(fr) else unit(y),.005,.02)
def far(x,lp=900,t60=3.5,dry=.15,o=2): return bp(rev(bp(x,60,lp,o),ir(t60,.2,.03,size=.09),1.,dry),40,lp*1.6,2)
def engine(rate,circ=False,load=1.):
    """multi-cylinder combustion engine; rate=firing freq curve (Hz)"""
    n=len(rate); ph=np.cumsum(rate)/SR
    if circ: k=4*round(ph[-1]/4); ph=ph*k/ph[-1]
    ev=np.searchsorted(ph,np.arange(0,int(np.floor(ph[-1]+1e-6)))); y=np.zeros(n); c=np.zeros(n)
    K=[]
    for i in range(4):
        q=strike([58*U(.95,1.05),112*U(.95,1.05),187*U(.9,1.1),331*U(.9,1.1)],[.16,.1,.07,.05],[1,.8,.5,.3],.2,.002)
        K.append(q+.9*burst(.2,70,1300,.075,.001)*1.2)
    pat=[1,.78,.92,.7]
    for j,e in enumerate(ev):
        add(y,K[j%4],e/SR,pat[j%4]*U(.85,1.1),circ)
        add(c,burst(.02,1800,6500,.012),(e+U(200,420))/SR,.3*U(.4,1),circ)
        add(c,burst(.012,2600,7500,.008),(e+U(600,760))/SR,.2*U(.4,1),circ)
    y=y+.35*reso(y,146,5,circ)+.25*reso(y,420,6,circ)
    return sat(y*.8*load,1.2,.15)+c*.55
DRIVE=dict(step_concrete=3.2,step_metal=2.2,step_wet=1.8,step_carpet=1.6,land=2,flashlight_on=2.2,flashlight_off=2.2,battery_insert=2.5,glowstick_crack=2.5,lamp_flicker=3.5,keypad_press=2,keypad_ok=2.2,crate_open=2.2,door_open=2.2,door_close=2,door_locked=1.6,breaker_on=1.8,lights_on=2.4,lights_out=1.6,ui_click=2,stinger=1.8,elevator_ding=1.3,valve_turn=1.5,distant=1.3,hound_attack=1.6,smiler_attack=1.6)
def finalize(o,x,name=''):
    circ=o['loop']; x=np.asarray(x,float)
    x=bp(x,18,None,2,circ)
    if circ:
        x=x-x.mean(-1,keepdims=True); tgt=db(o['rms'])
        for _ in range(12):
            x=x*tgt/np.sqrt(np.mean(x*x)); a=np.abs(x); k=.55; c=.88
            x=np.where(a>k,np.sign(x)*(k+(c-k)*np.tanh((a-k)/(c-k))),x)
        return x-x.mean(-1,keepdims=True)
    k=DRIVE.get(re.sub(r'_\d$','',name),0)
    if k: x=bp(sat(x/np.abs(x).max(),k),18,None,2)
    a=np.abs(x) if x.ndim==1 else np.abs(x).max(0); a=np.sqrt(np.maximum(np.convolve(a*a,np.ones(441)/441,'same'),0)); i=np.nonzero(a>a.max()*db(-54))[0]
    x=x[...,(0 if i[0]<900 else i[0]):i[-1]+1]; n=x.shape[-1]; x=fade(x,.0008,min(.04,n/SR*.2))
    w=np.hanning(n); x=x-w*(x.mean(-1,keepdims=True)/w.mean())
    return x/np.abs(x).max()*db(o['peak'])
def save(name,x):
    y=np.atleast_2d(x); d=np.clip(np.round(y*32767),-32767,32767).astype('<i2').T
    with wave.open(os.path.join(OUT,name+'.wav'),'wb') as w:
        w.setnchannels(d.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
def render(names):
    import time
    for nm in names:
        o=REG[nm]; _R.g=np.random.default_rng(zlib.crc32(nm.encode())); t=time.time()
        x=o['fn']() if o['i'] is None else o['fn'](o['i'])
        save(nm,finalize(o,x,nm)); print('ok',nm,round(time.time()-t,1),'s',flush=True)
