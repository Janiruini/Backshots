import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mlib import *
name=sys.argv[sys.argv.index("--")+1]; tag=(sys.argv+["",""])[sys.argv.index("--")+2] or "v"
bpy.ops.wm.open_mainfile(filepath=os.path.join(r"C:\Users\jan22\AppData\Local\Temp\claude\s\088500242616\scratchpad\monsters",name+".blend")); setup_view()
rig=bpy.data.objects.get("Rig")
if rig: rig.hide_render=True
for o in bpy.data.objects:
    if o.type=='MESH': o.hide_render=False
humA=dict(UpperArm_L=(-35,30,0),LowerArm_L=(-60,0,0),Hand_L=(-20,0,0),UpperArm_R=(25,-40,0),LowerArm_R=(-45,0,0),UpperLeg_L=(-40,0,0),LowerLeg_L=(50,0,0),UpperLeg_R=(25,0,0),LowerLeg_R=(20,0,0),Head=(10,0,25),Spine=(10,0,8))
humB=dict(UpperArm_L=(0,45,0),UpperArm_R=(0,-45,0),LowerArm_L=(-15,0,0),LowerArm_R=(-15,0,0),Chest=(12,0,0),Neck=(-15,0,0))
humC=dict(UpperArm_L=(-95,0,-10),LowerArm_L=(-25,0,0),UpperArm_R=(-80,0,15),LowerArm_R=(-70,0,0),UpperLeg_L=(-70,0,0),LowerLeg_L=(85,0,0),Jaw=(22,0,0),Chest=(15,0,0))
C=dict(Howler=dict(t=(0,0,1.28),d=5.2,face=(.035,-.09,2.38),fd=.85,poses=[humA,humB,humC],h=1.3),
 SkinStealer=dict(t=(0,0,1.05),d=4.0,face=(0,-.08,1.93),fd=.85,poses=[humA,humB,humC],h=1.1),
 Hound=dict(t=(0,0,.52),d=3.4,face=(0,-.85,.9),fd=.95,h=.8,poses=[dict(UpperArm_L=(-35,0,0),LowerArm_L=(-25,0,0),UpperArm_R=(30,0,0),LowerArm_R=(10,0,0),UpperLeg_L=(30,0,0),LowerLeg_L=(-20,0,0),UpperLeg_R=(-35,0,0),LowerLeg_R=(25,0,0),Jaw=(25,0,0),Neck=(-10,0,15)),dict(Jaw=(30,0,0),Head=(-15,0,0),Neck=(-10,0,0),Spine=(8,0,0),Chest=(-10,0,12)),dict(UpperArm_L=(-70,0,0),UpperArm_R=(-60,0,0),UpperLeg_L=(45,0,0),UpperLeg_R=(50,0,0),LowerArm_L=(20,0,0),LowerArm_R=(20,0,0),Jaw=(28,0,0))]),
 Smiler=dict(t=(0,0,0),d=2.0,face=(0,-.1,-.08),fd=.85,poses=[],h=.7),
 Moth=dict(t=(0,0,0),d=2.6,face=(0,-.17,.01),fd=.75,h=.6,poses=[dict(Wing_L=(0,-40,0),Wing_R=(0,40,0)),dict(Wing_L=(0,35,0),Wing_R=(0,-35,0)),dict(Wing_L=(0,-70,0),Wing_R=(0,70,0))]))[name]
if rig: pose(rig,{})
wide=name in("Hound","Moth","Smiler"); R=(900,700) if wide else (860,900)
views=[("a",0,4),("b",38,8),("c",90,3),("d",180,8)] if name!="Moth" else [("a",0,50),("b",38,25),("c",0,88),("d",180,40)]
for md in ("neutral","dark"):
    lit(md,C['t'],C['h']); ps=[shot(k,C['t'],C['d'],az,el,60,R) for k,az,el in views]; sheet("%s_%s_%s.png"%(name,tag,md),ps,2 if wide else 4)
ps=[]
for md in("neutral","dark"):
    lit(md,C['face'],.45); ps+=[shot("f%d%s"%(az,md[0]),C['face'],C['fd'],az,3,70,(700,700)) for az in ((0,40) if name!="Moth" else (15,60))]
sheet("%s_%s_face.png"%(name,tag),ps,2)
if C['poses']:
    lit("neutral",C['t'],C['h']); ps=[]
    for i,p in enumerate(C['poses']): pose(rig,{k:v for k,v in p.items() if k in rig.pose.bones}); ps.append(shot("p%d"%i,C['t'],C['d']*1.05,[30,0,60][i] if name!="Moth" else 10,6 if name!="Moth" else 15,60,R))
    sheet("%s_%s_pose.png"%(name,tag),ps,3)
