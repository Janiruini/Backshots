import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sheet import *
def comp(n,bg):
    a=load(os.path.join(OUT,n+".png")); k=a[...,3:]/255; c=a[...,:3]
    if "Digits" in n: c=c*C(.75,.1,.08)
    return rs(np.array(bg)*(1-k)+c*k,512)
C=lambda *a: np.array(a,F32)
r1=[comp(n,(170,168,140)) for n in("Decal_Arrow","Decal_Handprints","Decal_Mold")]; r2=[comp(n,(170,168,140)) for n in("Decal_Scratches","Decal_Leak")]
nz=load(os.path.join(OUT,"Noise.png")); r2+=[np.concatenate([np.concatenate([nz[:256,:256,i:i+1].repeat(3,2) for i in(0,1)],1),np.concatenate([load(os.path.join(OUT,"Grain.png"))[:256,:256].repeat(3,2),rs(load(os.path.join(OUT,"PuddleMask.png")),256).repeat(3,2)],1)],0)]
d=comp("Decal_Digits",(150,150,140)); d=np.concatenate([d,np.zeros((512,512,3))],1)
png(sys.argv[1],np.concatenate([d,np.concatenate(r2,1),np.concatenate(r1,1)],0))
