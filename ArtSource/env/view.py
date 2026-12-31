"""re-imports exported FBX and renders each (args: names) -> previews/p_<name>.png"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from proplib import *
import props
HERE=os.path.dirname(os.path.abspath(__file__))
a=sys.argv[sys.argv.index("--")+1:]; names=a or props.ALL
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=sc.render.resolution_y=512; sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.57,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
VD={"LampPanel":(.5,-.9,-1.1),"LampTube":(.5,-1,-.45),"Pipe_Straight":(1,-.6,.5),"Pipe_Elbow":(.3,-1,.9),"Flashlight":(.8,-1,.55),"FuseBox":(.45,-1,.12),"Generator":(.35,-1,.35),"MetalShelf":(.55,-1,.25)}
for n in names:
    clear()
    for l in list(bpy.data.lights): bpy.data.lights.remove(l)
    bpy.ops.import_scene.fbx(filepath=os.path.join(OUTP,n+".fbx"))
    ob=[o for o in bpy.data.objects if o.type=='MESH']; bpy.context.view_layer.update()
    for o in ob:
        for s in o.material_slots:
            b=s.material.name.split(".")[0].replace("imp_",""); bad=s.material
            if bad.name in bpy.data.materials and not bad.get("ok"): bad.name="imp_"+b
            s.material=mat(b); s.material["ok"]=1
    P=[o.matrix_world@V(c) for o in ob for c in o.bound_box]; lo=V([min(p[i] for p in P) for i in range(3)]);hi=V([max(p[i] for p in P) for i in range(3)]); c=(lo+hi)/2; r=(hi-lo).length/2
    print("BB",n,[round(x,3) for x in lo],[round(x,3) for x in hi],{o.name:([round(x,3) for x in o.matrix_world.translation],[round(x,2) for x in o.matrix_world.to_euler()],[round(x,2) for x in o.scale]) for o in ob},flush=True)
    d=V(VD.get(n,(.6,-1,.5)))
    if os.environ.get("BACK"): d=V((-d.x,-d.y,-d.z*.6))
    d.normalize()
    cd=bpy.data.cameras.new("c"); cd.angle=math.radians(28); cam=bpy.data.objects.new("c",cd); cam.location=c+d*r/math.sin(math.radians(14))*.92; cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler(); cd.clip_start=.001; sc.collection.objects.link(cam); sc.camera=cam
    for q,e,sz in(((-.9,-1,1.2),55,1.2),((1.2,-.3,.6),16,1.5),((.3,1,.9),30,1)):
        l=bpy.data.lights.new("l",'AREA'); l.energy=e*r*r*1.6; l.size=sz*r*1.2; o=bpy.data.objects.new("l",l); q=V(q)
        if d.z<0: q.z=-abs(q.z)
        o.location=c+q*r*2.2; o.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    sc.render.filepath=os.path.join(HERE,"previews","p_"+n+".png"); bpy.ops.render.render(write_still=True)
