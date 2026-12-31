import glob; from sheet import *
bad=0
for p in sorted(glob.glob(OUT+"/*.png")):
    a=load(p); n=os.path.basename(p)
    if n.startswith("Decal"): print(n,a.shape); continue
    r=[]
    for ax in(0,1):
        d=np.abs(np.diff(a,axis=ax)).mean(2); d=d.mean(1-ax); w=np.abs(np.take(a,0,ax)-np.take(a,-1,ax)).mean(); r.append((w/d.max(),))
    f=max(x[0] for x in r); print(n,a.shape,"wrap/max-inner %.2f"%f,"<<<" if f>1.05 else "")
