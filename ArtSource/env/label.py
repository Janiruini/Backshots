import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from proplib import *
clear(); sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.view_settings.view_transform='Standard'; W,H=2.86,1.0
def em(c):
    m=bpy.data.materials.new("e"); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); e=n.nodes.new('ShaderNodeEmission'); o=n.nodes.new('ShaderNodeOutputMaterial'); lin=[x/255/12.92 if x/255<.04045 else((x/255+.055)/1.055)**2.4 for x in c]; e.inputs[0].default_value=(*lin,1); n.links.new(e.outputs[0],o.inputs[0]); return m
CR,TE,OC,DK=em((236,228,206)),em((38,84,92)),em((206,120,66)),em((28,44,50))
z=[0]
def poly(P,m): z[0]+=.001; me=bpy.data.meshes.new("p"); me.from_pydata([(x,y,z[0]) for x,y in P],[],[list(range(len(P)))]); me.materials.append(m); o=bpy.data.objects.new("p",me); sc.collection.objects.link(o)
def rc(x,y,w,h,m): poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],m)
def tx(s,x,y,sz,m,al='CENTER',sp=1): z[0]+=.001; c=bpy.data.curves.new("t",'FONT'); c.body=s;c.size=sz;c.align_x=al;c.align_y='CENTER';c.space_character=sp;c.offset=.002; c.materials.append(m); o=bpy.data.objects.new("t",c); o.location=(x,y,z[0]); sc.collection.objects.link(o)
rc(0,0,W,H,CR); rc(0,0,W,.16,TE); rc(0,.17,W,.012,OC); rc(0,.95,W,.05,TE)
for k in range(2):
    x=W*(.25+.5*k)
    if k==0:
        poly([(x+.30*math.cos(a),.655+.235*math.sin(a)) for a in[2*math.pi*i/60 for i in range(60)]],TE)
        for i in range(-2,3):   # stylised hill + three seed shapes, own mark
            poly([(x+i*.085+.032*math.cos(t)*(1-.45*math.sin(t)),.70-abs(i)*.022+.075*math.sin(t)) for t in[2*math.pi*j/30 for j in range(30)]],CR if i%2==0 else OC)
        poly([(x-.235+.47*j/30,.515+.05*math.sin(math.pi*j/30)) for j in range(31)]+[(x+.18,.47),(x+.10,.445),(x-.10,.445),(x-.18,.47)],CR)
        tx("ALMOND WATER",x,.345,.135,DK,sp=1.06); tx("STILL   SLIGHTLY SWEET",x,.235,.068,OC,sp=1.1); tx("500 ml",x,.085,.066,CR,sp=1.1)
    else:
        tx("ALMOND WATER",x-.45,.84,.10,DK,'LEFT',1.1)
        for i,s in enumerate(("Spring water, sweet almond,","a pinch of salt.","Shake gently. Serve cool.","Keep out of direct light.")): tx(s,x-.45,.72-i*.075,.052,DK,'LEFT')
        import random; r=random.Random(4); bx=x+.22; rc(bx-.02,.40,.40,.24,em((250,248,240)))
        while bx<x+.56: w=r.choice((.006,.006,.012,.018)); rc(bx,.42,w,.20,DK); bx+=w+r.choice((.006,.010,.014))
        rc(x-.45,.30,1.03,.006,TE); tx("BATCH 07 / STORE UPRIGHT",x-.45,.25,.048,OC,'LEFT',1.1)
cd=bpy.data.cameras.new("c");cd.type='ORTHO';cd.ortho_scale=W; c=bpy.data.objects.new("c",cd);c.location=(W/2,H/2,5);sc.collection.objects.link(c);sc.camera=c
sc.render.resolution_x=1430;sc.render.resolution_y=500; sc.render.resolution_x=2048;sc.render.resolution_y=716; sc.render.filepath=OUTP+r"\AlmondLabel.png"; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; bpy.ops.render.render(write_still=True)
