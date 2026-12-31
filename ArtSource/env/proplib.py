import bpy, math, random, os
from mathutils import Vector as V, Matrix as Mx, Euler
ROOT=r"C:\Users\jan22\Desktop\backrooms game"
TEX=ROOT+r"\Backshots\Assets\Art\Env\Textures"; OUTP=ROOT+r"\Backshots\Assets\Art\Env\Props"
TILE={"Concrete":(4,4),"DoorWood":(1,2),"Label":(1,1)}
PLAIN={"Glass":((.80,.86,.84),.05,0),"EmissiveWhite":((1,.97,.88),.4,0),"EmissiveRed":((1,.08,.05),.4,0),"EmissiveGreen":((.15,1,.35),.4,0),
 "PaintYellow":((.62,.42,.05),.42,0),"PaintRed":((.40,.035,.025),.38,0),"PaintBlack":((.022,.022,.024),.45,0),"Label":((1,1,1),.4,0)}
def mat(n):
    m=bpy.data.materials.get(n)
    if m: return m
    m=bpy.data.materials.new(n); m.use_backface_culling=True
    try: m.use_nodes=True
    except Exception: pass
    nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
    def img(f,nc):
        t=nt.nodes.new('ShaderNodeTexImage'); p=os.path.join(TEX,f); alt=os.path.join(os.environ.get('BS_TEX',''),f); t.image=bpy.data.images.load(p if os.path.exists(p) else alt,check_existing=True)
        if nc: t.image.colorspace_settings.name='Non-Color'
        return t
    if n in PLAIN:
        c,r,me=PLAIN[n]; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
        if n.startswith("Emissive"): b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=5
        if n=="Glass": b.inputs['Transmission Weight'].default_value=1; b.inputs['Alpha'].default_value=.35; b.inputs['IOR'].default_value=1.2
        if n=="Label":
            t=nt.nodes.new('ShaderNodeTexImage'); p=OUTP+r"\AlmondLabel.png"
            if os.path.exists(p): t.image=bpy.data.images.load(p,check_existing=True); nt.links.new(t.outputs[0],b.inputs['Base Color'])
    else:
        a=img(n+"_Albedo.png",0); nm=img(n+"_Normal.png",1); k=img(n+"_Mask.png",1)
        nt.links.new(a.outputs[0],b.inputs['Base Color'])
        q=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(nm.outputs[0],q.inputs['Color']); nt.links.new(q.outputs[0],b.inputs['Normal'])
        s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(k.outputs[0],s.inputs[0]); nt.links.new(s.outputs[0],b.inputs['Metallic'])
        i=nt.nodes.new('ShaderNodeMath'); i.operation='SUBTRACT'; i.inputs[0].default_value=1; nt.links.new(k.outputs[1],i.inputs[1]); nt.links.new(i.outputs[0],b.inputs['Roughness'])
    return m
AX={'Z':Mx.Identity(4),'X':Euler((0,math.pi/2,0)).to_matrix().to_4x4(),'Y':Euler((-math.pi/2,0,0)).to_matrix().to_4x4(),'-Y':Euler((math.pi/2,0,0)).to_matrix().to_4x4(),'-X':Euler((0,-math.pi/2,0)).to_matrix().to_4x4(),'-Z':Euler((math.pi,0,0)).to_matrix().to_4x4()}
def R(x=0,y=0,z=0): return Euler([math.radians(a) for a in(x,y,z)]).to_matrix().to_4x4()
def L(x,y=None,z=None): return Mx.Translation(V((x,y,z)) if y is not None else V(x))
class Part:
    """mesh accumulator. Geometry is given in PROP space; origin = pivot"""
    def __init__(s,name,org=(0,0,0)):
        s.name=name;s.org=V(org);s.v=[];s.f=[];s.uv=[];s.m=[];s.mats=[];s.M=Mx.Identity(4);s.rnd=random.Random(name);s.sharp=38
    def add(s,vs,fs,uvs,mt):
        if mt not in s.mats: s.mats.append(mt)
        o=len(s.v); flip=s.M.determinant()<0
        s.v+=[s.M@V(p) for p in vs]
        for f,u in zip(fs,uvs):
            if flip: f=f[::-1];u=u[::-1]
            s.f.append([o+i for i in f]);s.uv.append(u);s.m.append(s.mats.index(mt))
    def box(s,size,c,mt,b=.003,M=None,uv=None,off=None):
        """bevelled box; uv='plank' maps one board of WoodCrate, uv='u:Z' puts that axis along u"""
        h=[a/2 for a in size]; b=min(b,min(h)*.8); vs=[];ix={}
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    for a in range(3 if b>0 else 1):
                        p=[sx*h[0],sy*h[1],sz*h[2]]
                        if b>0:
                            for k in range(3):
                                if k!=a: p[k]-=(sx,sy,sz)[k]*b
                        ix[sx,sy,sz,a]=len(vs); vs.append(p)
        g=lambda x,y,z,a: ix[x,y,z,a if b>0 else 0]
        fs=[]
        for a in range(3):
            i,j=[(1,2),(2,0),(0,1)][a]
            for sg in(-1,1):
                q=[]
                for (p,r) in((-1,-1),(1,-1),(1,1),(-1,1)):
                    k=[0,0,0];k[a]=sg;k[i]=p;k[j]=r;q.append(g(*k,a))
                fs.append(q if sg>0 else q[::-1])
        if b>0:
            for a in range(3):
                i,j=[(1,2),(2,0),(0,1)][a]
                for p in(-1,1):
                    for r in(-1,1):
                        k0=[0,0,0];k0[i]=p;k0[j]=r;k0[a]=-1;k1=k0[:];k1[a]=1
                        fs.append([g(*k0,i),g(*k0,j),g(*k1,j),g(*k1,i)])
            for x in(-1,1):
                for y in(-1,1):
                    for z in(-1,1): fs.append([g(x,y,z,0),g(x,y,z,1),g(x,y,z,2)])
            for n,f in enumerate(fs):   # orient outward
                P=[V(vs[i]) for i in f]; nn=(P[1]-P[0]).cross(P[2]-P[0]); ce=sum(P,V())/len(P)
                if nn.dot(ce)<0: fs[n]=f[::-1]
        tw,th=TILE.get(mt,(1,1)); T=(L(c) if not isinstance(c,Mx) else c)@(M or Mx.Identity(4))
        ou,ov=off if off else(s.rnd.random(),s.rnd.random())
        ws=[T@V(p) for p in vs]; uvs=[]; ln=max(range(3),key=lambda k:size[k]); k0=s.rnd.randrange(5)
        rest=sorted([k for k in range(3) if k!=ln],key=lambda k:-size[k])
        for f in fs:
            P=[V(vs[i]) for i in f]; n=(P[1]-P[0]).cross(P[2]-P[0]); a=max(range(3),key=lambda k:abs(n[k])); sg=1 if n[a]>0 else -1
            U=[]
            for p in P:
                if uv=='plank':
                    cr=[k for k in rest if k!=a] or [rest[0]]; w=max(size[cr[0]],1e-3) if a!=ln else size[rest[0]]
                    t=(p[cr[0]]/w if a!=ln else p[rest[0]]/w); vv=(k0*.2+.1+t*min(.188,w))
                    uu=(p[ln]/max(size[ln],1e-6)+.5) if size[ln]>.7 else p[ln]+.5+ (ou-.5)*(.9-size[ln])
                    if a==ln: uu=ou+p[rest[1]]
                    U.append((uu,vv))
                else:
                    if a==0:u_,v_=p[1]*sg,p[2]
                    elif a==1:u_,v_=-p[0]*sg,p[2]
                    else:u_,v_=p[0],p[1]*sg
                    if uv=='rot': u_,v_=v_,-u_
                    if uv=='fit': U.append((u_/tw+.5+0,v_/th+.5))
                    else: U.append((u_/tw+ou,v_/th+ov))
            uvs.append(U)
        s.add(ws,fs,uvs,mt)
    def lathe(s,prof,c,mt,axis='Z',seg=20,M=None,uvfit=False,closed=False,ph=0):
        """prof: [(r,z)]; r==0 closes with a fan"""
        T=(c if isinstance(c,Mx) else L(c))@(M or AX[axis]); vs=[];rows=[]
        rm=max(p[0] for p in prof); tw,th=TILE.get(mt,(1,1)); rep=2*math.pi*rm/tw; rep=max(1,round(rep)) if rep>.6 else rep
        if uvfit: rep=1
        ou,ov=(0,0) if uvfit else(s.rnd.random(),s.rnd.random())
        d=[0]
        for p,q in zip(prof[:-1],prof[1:]): d.append(d[-1]+math.hypot(p[0]-q[0],p[1]-q[1]))
        for r,z in prof:
            if r<1e-7: rows.append([len(vs)]*seg); vs.append(T@V((0,0,z)))
            else:
                rows.append(list(range(len(vs),len(vs)+seg)))
                for i in range(seg): a=2*math.pi*i/seg+ph; vs.append(T@V((r*math.cos(a),r*math.sin(a),z)))
        fs=[];uvs=[]; n=len(prof); 
        for j in range(n-1 if not closed else n):
            k=(j+1)%n; A,B=rows[j],rows[k]
            for i in range(seg):
                e=(i+1)%seg; u0,u1=i/seg*rep+ou,(i+1)/seg*rep+ou; v0,v1=d[j]/th+ov,(d[k] if k else d[-1]+.01)/th+ov
                if uvfit: v0,v1=j/(n-1),(j+1)/(n-1)
                f=[A[i],A[e],B[e],B[i]];u=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
                if prof[j][0]<1e-7 or prof[k][0]<1e-7 or abs(prof[j][1]-prof[k][1])<1e-6:
                    # flat cap: planar uv
                    def pl(rr,ii): a=2*math.pi*ii/seg; return(rr*math.cos(a)/tw+ou,rr*math.sin(a)/th+ov)
                    u=[pl(prof[j][0],i),pl(prof[j][0],i+1),pl(prof[k][0],i+1),pl(prof[k][0],i)]
                if prof[j][0]<1e-7: f=[f[0],f[2],f[3]];u=[u[0],u[2],u[3]]
                elif prof[k][0]<1e-7: f=f[:3];u=u[:3]
                fs.append(f);uvs.append(u)
        s.add(vs,fs,uvs,mt)
    def cyl(s,r,h,c,mt,axis='Z',seg=16,b=.002,M=None,ph=0):
        """cylinder centred at c along axis"""
        b=min(b,r*.6,h*.4); s.lathe([(0,-h/2),(r-b,-h/2),(r,-h/2+b),(r,h/2-b),(r-b,h/2),(0,h/2)] if b>0 else [(0,-h/2),(r,-h/2),(r,h/2),(0,h/2)],c,mt,axis,seg,M,ph=ph)
    def torus(s,R_,r,c,mt,axis='Z',seg=28,ss=8,M=None):
        s.lathe([(R_+r*math.cos(2*math.pi*k/ss),r*math.sin(2*math.pi*k/ss)) for k in range(ss)],c,mt,axis,seg,M,closed=True)
    def tube(s,pts,r,mt,seg=10,cap=True,closed=False,rf=None):
        pts=[V(p) for p in pts]; n=len(pts); tw,th=TILE.get(mt,(1,1)); vs=[];fs=[];uvs=[]; ou,ov=s.rnd.random(),s.rnd.random(); rep=2*math.pi*r/tw; rep=max(1,round(rep)) if rep>.6 else rep
        tan=[]
        for i in range(n):
            a=pts[(i-1)%n] if(i>0 or closed) else pts[i]; b=pts[(i+1)%n] if(i<n-1 or closed) else pts[i]
            d1=(pts[i]-a).normalized() if a!=pts[i] else V(); d2=(b-pts[i]).normalized() if b!=pts[i] else V(); tan.append((d1+d2).normalized())
        up=V((0,0,1)) if abs(tan[0].z)<.9 else V((1,0,0)); x=tan[0].cross(up).normalized(); L_=0
        for i in range(n):
            x=(x-tan[i]*x.dot(tan[i])).normalized(); y=tan[i].cross(x); q=1
            if 0<i<n-1: 
                c=(pts[i]-pts[i-1]).normalized().dot(tan[i]); q=1/max(c,.6)
            for k in range(seg):
                a=2*math.pi*k/seg; rr=rf[i] if rf else r; vs.append(pts[i]+(x*math.cos(a)+y*math.sin(a))*rr)
        d=[0]
        for i in range(1,n+1): d.append(d[-1]+(pts[i%n]-pts[i-1]).length)
        for i in range(n if closed else n-1):
            o=i*seg;p=((i+1)%n)*seg
            for k in range(seg):
                e=(k+1)%seg; fs.append([o+k,o+e,p+e,p+k]); u0,u1=k/seg*rep+ou,(k+1)/seg*rep+ou
                uvs.append([(u0,d[i]/th+ov),(u1,d[i]/th+ov),(u1,d[i+1]/th+ov),(u0,d[i+1]/th+ov)])
        if cap and not closed:
            C=[(r*math.cos(2*math.pi*k/seg)+ou,r*math.sin(2*math.pi*k/seg)+ov) for k in range(seg)]
            fs.append(list(range(seg))[::-1]);uvs.append(C[::-1]); fs.append(list(range((n-1)*seg,n*seg)));uvs.append(C)
        s.add(vs,fs,uvs,mt)
    def prism(s,poly,depth,T,mt,b=0):
        """2D polygon (ccw, xy) extruded +z by depth, then matrix T"""
        if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))<0: poly=poly[::-1]
        if depth is None:
            s.add([T@V((x,y,0)) for x,y in poly],[list(range(len(poly)))],[list(poly)],mt); return
        n=len(poly);tw,th=TILE.get(mt,(1,1));ou,ov=s.rnd.random(),s.rnd.random()
        vs=[T@V((x,y,0)) for x,y in poly]+[T@V((x,y,depth)) for x,y in poly]
        fs=[list(range(n))[::-1],[n+i for i in range(n)]]; U=[(x/tw+ou,y/th+ov) for x,y in poly]; uvs=[U[::-1],U]; d=0
        for i in range(n):
            j=(i+1)%n; l=math.hypot(poly[i][0]-poly[j][0],poly[i][1]-poly[j][1]); fs.append([i,j,n+j,n+i])
            uvs.append([(ou+d/tw,ov),(ou+(d+l)/tw,ov),(ou+(d+l)/tw,ov+depth/th),(ou+d/tw,ov+depth/th)]); d+=l
        s.add(vs,fs,uvs,mt)
    def cushion(s,size,r,c,mt,n=5,M=None,puff=0):
        T=L(c)@(M or Mx.Identity(4)); h=[a/2 for a in size]; ou,ov=s.rnd.random(),s.rnd.random()
        for a in range(3):
            i,j=[(1,2),(2,0),(0,1)][a]
            for sg in(-1,1):
                vs=[];
                def co(k,H): 
                    e=[-H,-H+r*.45,-H+r]; m=[-H+r+(2*H-2*r)*q/(n-3) for q in range(1,n-3)]; return (e+m+[H-r,H-r*.45,H])
                A,B=co(0,h[i]),co(0,h[j]); w=len(A);w2=len(B)
                for x in A:
                    for y in B:
                        p=[0,0,0];p[a]=sg*h[a];p[i]=x;p[j]=y; q=[max(-h[k]+r,min(h[k]-r,p[k])) for k in range(3)]; d=V(p)-V(q); z=V(q)+d.normalized()*r
                        z[2]+=puff*(1 if z[2]>0 else 0)*max(0,1-(z[0]/h[0])**2)*max(0,1-(z[1]/h[1])**2); vs.append(z)
                fs=[];uv=[]
                for x in range(w-1):
                    for y in range(w2-1):
                        f=[x*w2+y,(x+1)*w2+y,(x+1)*w2+y+1,x*w2+y+1]; f=f if sg>0 else f[::-1]; fs.append(f); uv.append([(vs[k][i]+ou,vs[k][j]+ov) for k in f])
                s.add([T@z for z in vs],fs,uv,mt)
    def text(s,body,size,T,mt):
        cu=bpy.data.curves.new("t",'FONT');cu.body=body;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=2
        o=bpy.data.objects.new("t",cu);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=o.evaluated_get(dg).to_mesh()
        vs=[T@v.co for v in me.vertices];fs=[list(p.vertices) for p in me.polygons]; s.add(vs,fs,[[(me.vertices[i].co.x,me.vertices[i].co.y) for i in f] for f in fs],mt)
        o.to_mesh_clear();bpy.data.objects.remove(o)
    def bolt(s,c,r=.006,h=.004,mt="DarkMetal",axis='-Y'): s.cyl(r,h,c,mt,axis,6,0)
    def build(s,parent=None):
        me=bpy.data.meshes.new(s.name); me.from_pydata([v-s.org for v in s.v],[],s.f)
        ul=me.uv_layers.new(name="UVMap"); k=0; data=[c for u in s.uv for p in u for c in p]; ul.data.foreach_set("uv",data)
        for n in s.mats: me.materials.append(mat(n))
        me.polygons.foreach_set("material_index",s.m); me.polygons.foreach_set("use_smooth",[True]*len(s.f))
        o=bpy.data.objects.new(s.name,me); bpy.context.scene.collection.objects.link(o)
        import bmesh
        b=bmesh.new();b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-6)
        for e in b.edges: e.smooth=not(len(e.link_faces)!=2 or e.calc_face_angle(0)>math.radians(s.sharp if True else 0) or e.link_faces[0].material_index!=e.link_faces[1].material_index)
        bmesh.ops.triangulate(b,faces=b.faces); 
        dead=[f for f in b.faces if f.calc_area()<1e-12]; bmesh.ops.delete(b,geom=dead,context='FACES_ONLY')
        b.to_mesh(me);b.free()
        if parent: o.parent=parent; 
        o.location=s.org-(V(parent["org"]) if parent else V()) if parent else (0,0,0)
        o["org"]=list(s.org)
        bpy.context.view_layer.objects.active=o; w=o.modifiers.new("w",'WEIGHTED_NORMAL'); w.keep_sharp=True; w.weight=60; w.mode='FACE_AREA'
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True); bpy.ops.object.modifier_apply(modifier="w")
        return o
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
def export(root,name):
    bpy.ops.object.select_all(action='DESELECT'); objs=[root]+list(root.children_recursive)
    for o in objs:
        if "org" in o: del o["org"]
        o.select_set(True)
    bpy.context.view_layer.objects.active=root
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUTP,name+".fbx"),use_selection=True,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',bake_space_transform=True,bake_anim=False,mesh_smooth_type='FACE',use_tspace=True,use_custom_props=False)
    t={o.name:len(o.data.polygons) for o in objs}; print("PROP",name,"tris",sum(t.values()),t,"slots",{o.name:[m.name for m in o.data.materials] for o in objs},flush=True)
    return objs
