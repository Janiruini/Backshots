"""Shared start and end of the boss scripts: where files go, previews, bake, export."""
import sys,os,tempfile
import mlib; from mlib import *
TMP=os.path.join(tempfile.gettempdir(),"backshots_boss"); GAME=mlib.OUT
def setup(name):
    q="quick" in sys.argv; os.makedirs(TMP,exist_ok=True)
    mlib.OUT=TMP          # the game folder is only filled by "install"
    return q
prof=lambda n,*p: np.interp(np.linspace(0,1,n),[q[0] for q in p],[q[1] for q in p])
def ring(X,c,d,R,r,k,mat,rng):
    """a soft crease around a limb"""
    d=np.asarray(d,float)/np.linalg.norm(d); u=np.cross(d,[0,1.,0]); u/=np.linalg.norm(u); w=np.cross(d,u); th=np.linspace(0,2*np.pi,18); t=rng.uniform(0,6)
    P=np.asarray(c)+(np.cos(th)*R)[:,None]*u+(np.sin(th)*R)[:,None]*w+d*(np.cos(th+t)*R*.5)[:,None]; X.curve(P,r*(1+.5*np.sin(th*2+t)),k,mat=mat)
def region(X,fn):
    g=[(np.arange(n)*X.vx+l).astype(np.float32) for n,l in zip(X.n,X.lo)]; return fn(g[0][:,None,None],g[1][None,:,None],g[2][None,None,:])<0
POSES=[dict(UpperArm_L=(-35,30,0),LowerArm_L=(-60,0,0),UpperArm_R=(25,-40,0),LowerArm_R=(-45,0,0),UpperLeg_L=(-35,0,0),LowerLeg_L=(45,0,0),UpperLeg_R=(25,0,0),LowerLeg_R=(20,0,0),Head=(8,0,20),Spine=(10,0,8)),
 dict(UpperArm_L=(-95,0,-10),LowerArm_L=(-25,0,0),UpperArm_R=(-80,0,15),LowerArm_R=(-50,0,0),UpperLeg_L=(-50,0,0),LowerLeg_L=(65,0,0),Chest=(15,0,0))]
def finish(name,low,highs,rig,emis,bump,face,mid,dist,quick):
    bake(low,highs,name,1024 if quick else 2048,extrude=.009,maxdist=.022,bump=bump,ao_dist=.18)
    for o in highs: bpy.data.objects.remove(o)
    gamemat(name,None,emis); export(name,low,rig); verify(name); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(TMP,name+".blend"))
    setup_view(); rig.hide_render=True; pose(rig,{}); ps=[]
    lit("neutral",mid,1.3); ps=[shot("a%d"%a,mid,dist,a,5,60,(620,900)) for a in(0,40,90,180)]
    for i,p in enumerate(POSES):
        p=dict(p); p.update({b.name:((-6,14,0) if int(b.name[-1])>1 else (-10,0,0)) for b in rig.pose.bones if b.name.startswith("Tent")}); pose(rig,{k:v for k,v in p.items() if k in rig.pose.bones}); ps.append(shot("p%d"%i,mid,dist,30-i*20,6,60,(620,900)))
    pose(rig,{}); lit("neutral",face,.5); ps.append(shot("f0",face,1.35,0,2,60,(620,900))); lit("dark",face,.5); ps.append(shot("f1",face,1.35,35,2,60,(620,900))); sheet(name+("_quick" if quick else "_v1")+".png",ps,4)
