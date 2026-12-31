import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sheet import *
def loadb(p):
    import subprocess
    d=open(p,'rb').read(); i=8; z=b''
    while i<len(d):
        n=struct.unpack('>I',d[i:i+4])[0]; t=d[i+4:i+8]; b=d[i+8:i+8+n]; i+=12+n
        if t==b'IHDR': w,h,bd,ct=struct.unpack('>IIBB',b[:10])
        if t==b'IDAT': z+=b
    c={0:1,2:3,6:4}[ct]; r=np.frombuffer(zlib.decompress(z),np.uint8).reshape(h,w*c+1); o=np.zeros((h,w*c),np.int32); pr=np.zeros(w*c,np.int32)
    for y in range(h):
        f=r[y,0]; x=r[y,1:].astype(np.int32)
        if f==1: x=np.cumsum(x.reshape(w,c),0).reshape(-1)&255
        elif f==2: x=(x+pr)&255
        elif f in(3,4):
            L=x.tolist(); U=pr.tolist()
            for k in range(w*c):
                a=L[k-c] if k>=c else 0
                if f==3: L[k]=(L[k]+(a+U[k])//2)&255
                else:
                    q=U[k-c] if k>=c else 0; e=a+U[k]-q; pa,pb,pc=abs(e-a),abs(e-U[k]),abs(e-q); L[k]=(L[k]+(a if pa<=pb and pa<=pc else U[k] if pb<=pc else q))&255
            x=np.array(L)
        o[y]=x;pr=x
    return o.reshape(h,w,c)[::-1,:,:3].astype(F32)
out=sys.argv[1];nm=sys.argv[2:];im=[loadb("previews/p_"+n+".png") for n in nm]
while len(im)%4: im.append(np.zeros_like(im[0]))
png(out,np.concatenate([np.concatenate(im[i:i+4],1) for i in range(0,len(im),4)][::-1],0))
