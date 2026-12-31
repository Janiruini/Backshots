"""three level mock-ups at real scale; own layouts"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from proplib import *
HERE=os.path.dirname(os.path.abspath(__file__)); sc=bpy.context.scene
SZ={"Wallpaper":2,"WallpaperStained":2,"WallpaperRed":2,"Carpet":1.5,"CeilingTile":1.2,"Concrete":4,"ConcreteFloor":4,"ConcreteCeiling":4,"TunnelConcrete":3,"Brick":2,"TunnelFloor":3}
def quad(P,U,m):
    me=bpy.data.meshes.new("q"); me.from_pydata([V(p) for p in P],[],[(0,1,2,3)]); u=me.uv_layers.new(); t=SZ[m]
    for i,q in enumerate(U): u.data[i].uv=(q[0]/t,q[1]/t)
    me.materials.append(mat(m)); o=bpy.data.objects.new("q",me); sc.collection.objects.link(o)
def wall(x0,y0,x1,y1,h,m):  # visible from the left side of travel p0->p1 reversed; two-sided via mat setting
    l=math.hypot(x1-x0,y1-y0); a=x0+y0; quad([(x0,y0,0),(x1,y1,0),(x1,y1,h),(x0,y0,h)],(lambda o:[(a,o),(a+l,o),(a+l,h+o),(a,h+o)])((-h)%2 if m=="WallpaperStained" else 0),m)
def block(x0,y0,x1,y1,h,m):
    for q in((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)): wall(*q,h,m)
def slab(x0,y0,x1,y1,z,m,up): P=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]; quad(P if up else P[::-1],[(p[0],p[1]) for p in(P if up else P[::-1])],m)
C={}
def prop(n,loc,rot=0,rx=0):
    if n not in C:
        b=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(OUTP,n+".fbx")); new=[o for o in bpy.data.objects if o not in b]
        for o in new:
            for s in o.material_slots: s.material=mat(s.material.name.split(".")[0])
        C[n]=[(o.data,o.matrix_world.copy()) for o in new if o.type=='MESH']; [bpy.data.objects.remove(o) for o in new]
    M=L(*loc)@R(rx,0,rot)
    for me,mw in C[n]: o=bpy.data.objects.new(n,me); o.matrix_world=M@mw; sc.collection.objects.link(o)
def light(loc,sx,sy,e,c,d=(0,0,-1)): l=bpy.data.lights.new("l",'AREA'); l.shape='RECTANGLE'; l.size=sx;l.size_y=sy;l.energy=e;l.color=c; o=bpy.data.objects.new("l",l); o.location=loc; o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
def cam(p,t,f,name,exp=0):
    cd=bpy.data.cameras.new("c"); cd.lens_unit='FOV'; cd.angle=math.radians(f); o=bpy.data.objects.new("c",cd); o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o
    sc.view_settings.exposure=exp; sc.render.filepath=os.path.join(HERE,"previews",name+".png"); bpy.ops.render.render(write_still=True)
def world(c,s): w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s
sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='HIP'; pr.get_devices()
for d in pr.devices: d.use=True
sc.cycles.device='GPU'; sc.cycles.samples=160; sc.cycles.use_denoising=True; sc.cycles.max_bounces=8; sc.render.resolution_x=1280;sc.render.resolution_y=720; sc.view_settings.view_transform='AgX'
def L0():
    clear();C.clear();world((.8,.8,.7),.02); h=2.7
    slab(-9,-3,9,21,0,"Carpet",1); slab(-9,-3,9,21,h,"CeilingTile",0)
    block(-9,-3,9,21,h,"Wallpaper"); block(-4.2,2.4,-1.5,2.7,h,"Wallpaper"); block(1.8,.6,2.1,5.4,h,"Wallpaper"); block(-2.4,6.6,.6,6.9,h,"WallpaperStained"); block(3.9,7.8,6.0,8.1,h,"Wallpaper"); block(-5.4,9,-5.1,14,h,"Wallpaper"); block(-1.2,11.4,2.4,11.7,h,"WallpaperRed"); block(3.6,12.6,3.9,18,h,"Wallpaper"); block(.0,8.7,.3,9.0,h,"Wallpaper")
    for x in(-6,-3.6,-1.2,1.2,3.6,6):
        for y in(0,2.4,4.8,7.2,9.6,12,15.6,18):
            if (int(x*5)+int(y*5))%7==3: continue
            prop("LampPanel",(x+.3,y+.6,h)); light((x+.3,y+.6,h-.03),.5,1.1,26,(1,.96,.82))
    prop("Outlet",(1.8,2.1,.35),-90); prop("OfficeChair",(-1.9,4.7,0),30); prop("Vent",(1.8,3.7,2.35),-90); prop("AlmondWater",(-.5,3.1,0)); prop("ExitSign",(-.4,6.6,2.4)); prop("CardboardBox",(1.35,4.7,0),20)
    cam((.15,-1.3,1.6),(-.35,6,1.42),76,"room0",-.2)
def L1():
    clear();C.clear();world((.6,.7,.8),.01); h=4.2
    slab(-12,-4,12,32,0,"ConcreteFloor",1); slab(-12,-4,12,32,h,"ConcreteCeiling",0); block(-12,-4,12,32,h,"Concrete")
    for x in(-6,0,6):
        for y in(5,11,17,23): block(x-.3,y-.3,x+.3,y+.3,h,"Concrete")
    for x in(-3,3,9,-9):
        for y in(3,8,14,20,26): prop("LampTube",(x,y,h),90); light((x,y,h-.5),.2,1.2,65,(.86,.95,1))
    prop("Crate",(1.6,4.4,0),12);prop("Crate",(1.5,5.5,0),-4);prop("Crate",(1.6,5.0,.9),30);prop("Pallet",(-2.4,4.6,0),8);prop("CardboardBox",(-2.5,4.4,.145),10);prop("CardboardBox",(-2.3,4.95,.145),80);prop("Barrel",(-1.1,6.4,0));prop("Barrel",(-1.75,6.7,0),60)
    prop("MetalShelf",(4.2,7.5,0),-90);prop("Trolley",(.2,8.6,0),160);prop("Generator",(-4.6,7.6,0),40);prop("ElevatorDoor",(2.6,31.8,0))
    cam((-.5,-1.2,1.65),(.1,8,1.45),74,"room1",.5)
def L2():
    clear();C.clear();world((.5,.4,.3),.01); w,h=1.35,2.6
    slab(-w,-2,w,26,0,"TunnelFloor",1); slab(-w,-2,w,26,h,"ConcreteCeiling",0); wall(-w,26,-w,-2,h,"TunnelConcrete"); wall(w,-2,w,9,h,"Brick"); wall(w,9,w,26,h,"TunnelConcrete"); wall(w,26,-w,26,h,"TunnelConcrete")
    for i in range(5):
        for x,z in((-1.12,2.33),(-1.12,1.98),(1.14,2.34)): prop("Pipe_Straight",(x,-2+5*i,z)); prop("Pipe_Flange",(x,-2+5*i,z))
    prop("Valve",(1.35,4.2,1.25),-90);prop("Gauge",(1.35,3.3,1.55),-90);prop("SteelDoor",(-1.32,7.2,0),90);prop("FuseBox",(-1.35,4.6,1.35),90);prop("Toolbox",(-.95,3.6,0),60)
    for y in(2.2,8.6,15,21): prop("CageLamp",(1.35,y,1.95),-90); light((1.05,y,1.95),.12,.12,38,(1,.72,.42),(-1,0,-.3))
    cam((.15,-.9,1.6),(-.05,6,1.35),74,"room2",.7)
a=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["L0","L1","L2"]
for f in a: globals()[f]()
