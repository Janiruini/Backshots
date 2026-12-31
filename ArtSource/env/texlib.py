"""Procedural tileable texture toolkit (numpy only). Row 0 = bottom (v up). Heights in metres."""
import numpy as np, zlib, struct, os
OUT=r"C:\Users\jan22\Desktop\backrooms game\Backshots\Assets\Art\Env\Textures"
F32=np.float32
def rng(s): return np.random.default_rng(s)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lerp(a,b,m):
    m=np.asarray(m,F32)
    a=np.asarray(a,F32); b=np.asarray(b,F32)
    if a.ndim==3 or b.ndim==3 or a.shape==(3,): 
        if m.ndim==2: m=m[...,None]
    return a+(b-a)*m
def png(path,arr):
    a=np.clip(np.asarray(arr)+0.5,0,255).astype(np.uint8)[::-1]
    if a.ndim==2:a=a[...,None]
    h,w,c=a.shape
    ct={1:0,3:2,4:6}[c]
    row=a.reshape(h,w*c)
    up=row.copy(); up[1:]-=row[:-1]
    raw=np.empty((h,w*c+1),np.uint8); raw[:,0]=2; raw[:,1:]=up
    def ch(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    with open(path,'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,ct,0,0,0))+ch(b'IDAT',zlib.compress(raw.tobytes(),6))+ch(b'IEND',b''))
class T:
    def __init__(s,wm,hm=None,W=2048,H=None):
        s.wm=wm; s.hm=hm or wm; s.W=W; s.H=H or W
        s.fx=(np.fft.rfftfreq(s.W)*s.W/s.wm).astype(F32)[None,:]   # cycles per metre
        s.fy=(np.fft.fftfreq(s.H)*s.H/s.hm).astype(F32)[:,None]
        s.x=((np.arange(s.W)+.5)*s.wm/s.W).astype(F32)[None,:].repeat(s.H,0)
        s.y=((np.arange(s.H)+.5)*s.hm/s.H).astype(F32)[:,None].repeat(s.W,1)
        s.px=s.wm/s.W
    def full(s,v): return np.full((s.H,s.W),v,F32)
    def rgb(s,c): return np.broadcast_to(np.array(c,F32),(s.H,s.W,3)).copy()
    # band limited fractal noise, unit std. lo/hi cycles per metre; ax/ay stretch along x / y
    def n(s,seed,lo,hi,beta=1.0,ax=1,ay=1):
        w=rng(seed).standard_normal((s.H,s.W),dtype=F32)
        F=np.fft.rfft2(w)
        f=np.sqrt((s.fx*ax)**2+(s.fy*ay)**2)+1e-6
        F*=f**(-beta-0.0)*np.exp(-(f/hi)**4)*(1-np.exp(-(f/lo)**4))
        F[0,0]=0
        r=np.fft.irfft2(F,s=(s.H,s.W)).astype(F32)
        return r/(r.std()+1e-9)
    def blur(s,a,sig,sigy=None):  # sigma in metres
        sigy=sig if sigy is None else sigy
        g=np.exp(-2*np.pi**2*((s.fx*sig)**2+(s.fy*sigy)**2))
        return np.fft.irfft2(np.fft.rfft2(a)*g,s=(s.H,s.W)).astype(F32)
    def warp(s,a,dx,dy):  # offsets in metres
        X=(np.arange(s.W)[None,:]+dx/s.wm*s.W); Y=(np.arange(s.H)[:,None]+dy/s.hm*s.H)
        x0=np.floor(X).astype(np.int32); y0=np.floor(Y).astype(np.int32)
        tx=(X-x0).astype(F32); ty=(Y-y0).astype(F32)
        if a.ndim==3: tx=tx[...,None]; ty=ty[...,None]
        x1=(x0+1)%s.W; y1=(y0+1)%s.H; x0%=s.W; y0%=s.H
        return (a[y0,x0]*(1-tx)+a[y0,x1]*tx)*(1-ty)+(a[y1,x0]*(1-tx)+a[y1,x1]*tx)*ty
    # tileable worley: returns F1,F2 (metres), id rand (0..1), offset vec to nearest(m)
    def cells(s,cx,cy,seed,jit=1.0,dx=0,dy=0,sel=None):
        r=rng(seed); jx=(r.random((cy,cx),dtype=F32)-.5)*jit+.5; jy=(r.random((cy,cx),dtype=F32)-.5)*jit+.5
        rid=r.random((cy,cx),dtype=F32)
        if sel is not None: jx=np.where(rid<sel,jx,99)
        X=(s.x+dx)/s.wm*cx; Y=(s.y+dy)/s.hm*cy
        ix=np.floor(X).astype(np.int32); iy=np.floor(Y).astype(np.int32)
        fx=(X-ix).astype(F32); fy=(Y-iy).astype(F32)
        sx=s.wm/cx; sy=s.hm/cy
        F1=s.full(1e9);F2=s.full(1e9);I=s.full(0);VX=s.full(0);VY=s.full(0)
        for oy in(-1,0,1):
            for ox in(-1,0,1):
                a=(iy+oy)%cy; b=(ix+ox)%cx
                vx=(ox+jx[a,b]-fx)*sx; vy=(oy+jy[a,b]-fy)*sy
                d=vx*vx+vy*vy
                m=d<F1
                F2=np.where(m,F1,np.minimum(F2,d)); F1=np.where(m,d,F1)
                I=np.where(m,rid[a,b],I);VX=np.where(m,vx,VX);VY=np.where(m,vy,VY)
        return np.sqrt(F1),np.sqrt(F2),I,VX,VY
    # stroke distance field: D=min(dist-halfwidth) in metres, wraps
    def seg(s,D,p,q,w0,w1=None,pad=.01,wrap=True):
        w1=w0 if w1 is None else w1
        R=max(w0,w1)+pad
        sx=s.W/s.wm; sy=s.H/s.hm
        x0=int((min(p[0],q[0])-R)*sx);x1=int((max(p[0],q[0])+R)*sx)+1
        y0=int((min(p[1],q[1])-R)*sy);y1=int((max(p[1],q[1])+R)*sy)+1
        if not wrap: x0=max(x0,0);y0=max(y0,0);x1=min(x1,s.W);y1=min(y1,s.H)
        if x1<=x0 or y1<=y0: return
        xs=(np.arange(x0,x1)+.5)/sx; ys=(np.arange(y0,y1)+.5)/sy
        X=xs[None,:]-p[0];Y=ys[:,None]-p[1]
        dx=q[0]-p[0];dy=q[1]-p[1];L=dx*dx+dy*dy+1e-12
        t=np.clip((X*dx+Y*dy)/L,0,1)
        d=np.sqrt((X-t*dx)**2+(Y-t*dy)**2)-(w0+(w1-w0)*t)
        ix=np.ix_(np.arange(y0,y1)%s.H,np.arange(x0,x1)%s.W)
        D[ix]=np.minimum(D[ix],d)
    def crack(s,D,r,p,ang,L,w,step=.02,wander=.35,branch=.06,depth=0):
        n=max(2,int(L/step)); a=ang; p=np.array(p,float)
        for i in range(n):
            a+=r.normal(0,wander); a+=(ang-a)*.15
            q=p+step*r.uniform(.5,1.4)*np.array([np.cos(a),np.sin(a)])
            t=1-i/n
            s.seg(D,p,q,w*(.35+.65*t)*r.uniform(.6,1.2),None,pad=.012)
            p=q
            if depth<2 and r.random()<branch: s.crack(D,r,p,a+r.choice([-1,1])*r.uniform(.5,1.2),L*t*r.uniform(.2,.5),w*.6,step,wander,branch,depth+1)
    def ao(s,h,rad=(.003,.012),k=1.0):
        o=s.full(1)
        for q in rad:
            o*=1/(1+k*np.maximum(0,s.blur(h,q)-h)/q*2.0)
        return o
    def save(s,name,alb,h,metal,smooth,ao=None,ns=1.0,aok=1.0,aorad=(.003,.012)):
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*s.wm/s.W)*ns
        gy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*s.hm/s.H)*ns
        l=1/np.sqrt(gx*gx+gy*gy+1)
        nrm=np.stack([-gx*l,-gy*l,l],-1)*127.5+127.5
        if ao is None: ao=s.ao(h,aorad,aok)
        lo,hi=np.percentile(h[::4,::4],[.3,99.7]); H=(h-lo)/(hi-lo+1e-9)
        m=np.stack([np.broadcast_to(np.asarray(v,F32),h.shape) for v in(metal,ao,H,smooth)],-1)
        d=rng(7).random(h.shape,dtype=F32)[...,None]-.5
        png(os.path.join(OUT,name+"_Albedo.png"),alb+d*.6)
        png(os.path.join(OUT,name+"_Normal.png"),nrm)
        png(os.path.join(OUT,name+"_Mask.png"),np.clip(m,0,1)*255)
        print("saved",name,"mean",alb.mean((0,1)).round(),flush=True)
def tide(v,t,w):
    """water-stain: soft interior plus darker tide edge around level set t"""
    return ss(t-w,t+w,v)*.55+np.exp(-((v-t)/(w*.8))**2)*.45
