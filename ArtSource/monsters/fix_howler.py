import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mlib import *
T=r"C:\Users\jan22\AppData\Local\Temp\claude\s\088500242616\scratchpad\monsters\Howler.blend"
bpy.ops.wm.open_mainfile(filepath=T); ob=[o for o in bpy.data.objects if o.type=='MESH'][0]; rig=bpy.data.objects["Rig"]
names=[g.name for g in ob.vertex_groups]; W=np.zeros((len(ob.data.vertices),len(names)),np.float32)
for v in ob.data.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
W=rigid_strands(ob,W)
for m in list(ob.modifiers): ob.modifiers.remove(m)
setweights(ob,names,W,rig); export("Howler",ob,rig); verify("Howler"); savetmp("Howler")
