"""Stage 1: suit base volumes -> cloth simulation for real folds; gloves and boots high-res."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hz_common import *
import time
T0=time.time()
def limbs(g,off,k,suit):
    for s in (V(1,1,1),MIR):
        # arm: shoulder -> wrist
        P=[V(0.10,.012,1.405),V(0.15,.012,1.425),SH+DIR*.03,SH+DIR*.12,SH+DIR*.22,EL,EL+DF*.07,EL+DF*.13,EL+DF*.185,EL+DF*.205,WR+DF*.02]
        R=[.082,.086,.087,.084,.080,.077,.077,.072,.056,.046,.044] if suit else [.060,.060,.056,.050,.045,.042,.044,.041,.036,.034,.032]
        g.tube(np.array(P)*s,np.array(R),k)
        P=[HIP+V(0,0,-.01),HIP+(KN-HIP)*.3,HIP+(KN-HIP)*.65,KN,KN+(AN-KN)*.2,KN+(AN-KN)*.45,KN+(AN-KN)*.58,KN+(AN-KN)*.66,AN+V(0,0,.03)]
        R=[.110,.107,.098,.091,.091,.089,.080,.066,.061] if suit else [.092,.086,.072,.060,.058,.058,.054,.050,.046]
        g.tube(np.array(P)*s,np.array(R),k)
def base(suit,vx):
    g=Grid([-.80,-.30,.02],[.80,.30,1.88],vx)
    o=0 if suit else -.022
    prof=[(.83,.11,.095,.01),(.88,.165,.125,.01),(.96,.190,.142,.012),(1.03,.166,.124,.008),(1.065,.158,.117,.005),(1.10,.178,.133,.002),(1.18,.198,.146,.002),(1.28,.206,.148,.005),(1.37,.204,.142,.012),(1.43,.170,.118,.016),(1.475,.125,.10,.012),(1.52,.095,.09,.008)]
    prof=[(z,a+o*(0 if .99<z<1.08 and 0 else 1),b+o,c) for z,a,b,c in prof]
    g.loft(prof); limbs(g,o,.045 if suit else .03,suit)
    # hood: bulging shell enclosing the head, draping down to the shoulders
    if suit:
        g.ell(HC,HR,.05,2.25)
        g.tube([(0,.014,1.60),(0,.016,1.50),(0,.018,1.44)],[.102,.095,.120],.05)
    else:
        g.ell((0,.004,1.67),(.105,.125,.125),.03)
        g.tube([(0,.01,1.60),(0,.012,1.45)],[.085,.09],.03)
    return g
reset()
g=base(True,float(os.environ.get('VX','.0118'))); suit=g.mesh('Suit',smooth=6); del g
g=base(False,.012); body=g.mesh('Body',smooth=3); del g
print('meshes',len(suit.data.vertices),len(body.data.vertices),time.time()-T0)

p=co(suit); ax=p*V(1,1,1); ax[:,0]=np.abs(ax[:,0])
tf,rf=seg_t(ax,EL,WR); tl,rl=seg_t(ax,KN,AN)
arm=(ax[:,0]>.24)&(ax[:,2]>1.0); leg=ax[:,2]<.8
pin=np.zeros(len(p))
pin=np.maximum(pin,np.where(arm,ss(.178,.205,tf),0))            # wrist
pin=np.maximum(pin,np.where(leg,ss(.255,.232,p[:,2]),0))         # boot top
pin=np.maximum(pin,np.where(~arm&(ax[:,0]<.25),np.exp(-((p[:,2]-1.062)/.013)**2),0)) # belt
front=(p[:,1]<-.05)&(p[:,2]>1.55)
pin=np.maximum(pin,ss(.0,-.09,p[:,1])*ss(1.555,1.59,p[:,2]))       # hood face plate is stiff
pin=np.maximum(pin,.25*ss(1.60,1.70,p[:,2]))
# tack points: cloth catches on the body (knee pit, crotch, elbow, waist sides) and breaks into folds
def tack(c,r,a):
    global pin
    pin=np.maximum(pin,a*np.exp(-(np.linalg.norm(ax-c,axis=1)/r)**2))
tack(KN+V(0,.088,.0),.035,.5); tack(KN+V(.05,-.06,.075),.022,.35); tack(KN+V(-.06,-.05,-.03),.022,.35); tack(V(.05,-.10,.86),.03,.4); tack(V(.07,.12,.85),.03,.4)
tack(KN+V(.0,-.075,-.11),.022,.35); tack(HIP+V(.09,.02,-.16),.025,.35); tack(EL+PN*.0+V(0,-.07,0),.028,.5); tack(SH+DIR*.12+PN*.07,.025,.4); tack(V(.15,-.06,1.18),.025,.4); tack(V(.09,-.13,1.30),.02,.3); tack(V(.13,.10,1.22),.03,.4)
pin[pin<.02]=0
vg=suit.vertex_groups.new(name='pin'); gr=suit.vertex_groups.new(name='grow')
# excess cloth: more in sleeves/legs, less in torso and hood
grow=np.full(len(p),.55); grow[arm]=1; 
grow=np.where(leg,1.,grow); grow=np.where(p[:,2]>1.52,.30,grow)
grow=np.clip(grow*(1+.55*noise3(p,77,2,17)),0,1)
for i,(a,b) in enumerate(zip(pin,grow)):
    if a>0: vg.add([i],float(a),'REPLACE')
    gr.add([i],float(b),'REPLACE')
c=body.modifiers.new('col','COLLISION'); body.collision.thickness_outer=.004; body.collision.cloth_friction=25
m=suit.modifiers.new('cloth','CLOTH'); s=m.settings
s.quality=10; s.mass=.35; s.tension_stiffness=30; s.compression_stiffness=30; s.shear_stiffness=12; s.bending_stiffness=float(os.environ.get('BEND','4'))
s.tension_damping=8; s.compression_damping=8; s.shear_damping=8; s.bending_damping=1.0; s.air_damping=2
s.vertex_group_mass='pin'; s.pin_stiffness=8
s.vertex_group_shrink='grow'; s.shrink_min=0; s.shrink_max=float(os.environ.get('GROW','-.2'))
s.use_pressure=True; s.uniform_pressure_force=float(os.environ.get('PRES','.6'))
m.collision_settings.distance_min=.004; m.collision_settings.use_self_collision=True; m.collision_settings.self_distance_min=.003; m.collision_settings.collision_quality=3
N=int(os.environ.get('FR','70')); m.point_cache.frame_end=N
sc=bpy.context.scene; sc.render.fps=24
for f in range(1,N+1): sc.frame_set(f)
print('sim',time.time()-T0)
dg=bpy.context.evaluated_depsgraph_get(); ev=suit.evaluated_get(dg); a=np.empty(len(ev.data.vertices)*3,np.float32); ev.data.vertices.foreach_get('co',a)
suit.modifiers.clear(); body.modifiers.clear(); setco(suit,a.reshape(-1,3)); sc.frame_set(1)
print('nan',np.isnan(a).sum(),'maxmove',np.abs(a.reshape(-1,3)-p).max())
suit.data.materials.append(mat('Suit',(.70,.44,.012),.5))
body.hide_render=True; TAG=os.environ.get('TAG','')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK,'s1%s.blend'%TAG))
su=suit.modifiers.new('ss','SUBSURF'); su.render_levels=2
simple_render(os.path.join(WORK,'s1%s_f.png'%TAG),cam=((-1.6,-4,1.3),(0,0,.95)))
simple_render(os.path.join(WORK,'s1%s_b.png'%TAG),cam=((1.6,4,1.3),(0,0,.95)))
print('done',time.time()-T0)
