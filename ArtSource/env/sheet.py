"""contact sheets. args: out name... ; each row: full tile | 1:1 crop | normal | mask | lit 3x3"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from texlib import *
def load(p):
    d=open(p,'rb').read(); i=8; z=b''
    while i<len(d):
        n=struct.unpack('>I',d[i:i+4])[0]; t=d[i+4:i+8]; b=d[i+8:i+8+n]; i+=12+n
        if t==b'IHDR': w,h,bd,ct=struct.unpack('>IIBB',b[:10])
        if t==b'IDAT': z+=b
    c={0:1,2:3,6:4}[ct]; r=np.frombuffer(zlib.decompress(z),np.uint8).reshape(h,w*c+1)[:,1:]
    return np.cumsum(r,0,dtype=np.uint8).reshape(h,w,c)[::-1].astype(F32)
def rs(a,s):
    k=a.shape[0]//s; return a[:s*k,:].reshape(s,k,-1,a.shape[2]).mean(1) if False else a[:s*k,:(a.shape[1]//k)*k].reshape(s,k,a.shape[1]//k,k,a.shape[2]).mean((1,3))
def main(out,names,S=512):
    rows=[]
    for n in names:
        a,nr,m=[load(os.path.join(OUT,n+"_"+k+".png")) for k in("Albedo","Normal","Mask")]
        N=nr/127.5-1; L=np.array([-.55,.5,.67])
        lit=((a/255)**2.2*np.clip((N@L)/.67,0,2)[...,None]*(m[...,1:2]/255))
        litf=lit; lit=np.clip(lit,0,1)**(1/2.2)*255
        h=a.shape[0]; q=h//2-S//2; w0=max(0,a.shape[1]//2-S//2)
        small=rs(np.tile(np.clip(litf,0,1),(3,3 if a.shape[1]==h else 6,1)),S)**(1/2.2)*255
        def fit(z):
            z=z[...,:3] if z.shape[2]>=3 else z.repeat(3,2)
            o=np.zeros((S,S,3),F32); o[:min(S,z.shape[0]),:min(S,z.shape[1])]=z[:S,:S]; return o
        rows.append(np.concatenate([fit(rs(a,S)),fit(lit[:S,:S]),fit(np.stack([rs(m,S)[...,i] for i in(3,1,2)],-1)),fit(small)],1))
    png(out,np.concatenate(rows[::-1],0))
if __name__=="__main__": main(sys.argv[1],sys.argv[2:])
