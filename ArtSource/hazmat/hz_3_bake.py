"""Stage 3: bake hi->low (normal, AO, colour, roughness) and write Unity texture sets."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hz_common import *
import zlib,struct
OUT=r"C:\Users\jan22\Desktop\backrooms game\Backshots\Assets\Art\Characters\Hazmat"
bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK,'s2.blend'))
sc=bpy.context.scene; sc.render.engine='CYCLES'; gpu(); sc.cycles.use_denoising=False
if not sc.world: sc.world=bpy.data.worlds.new('W')
sc.world.light_settings.distance=.16
low=[o for o in bpy.data.objects if 'hz_low' in o]
def himat(name,bump):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; b=n['Principled BSDF']; out=n['Material Output']
    c=n.new('ShaderNodeAttribute'); c.attribute_name='Col'; r=n.new('ShaderNodeAttribute'); r.attribute_name='Rgh'
    geo=n.new('ShaderNodeNewGeometry'); prev=None
    for sc_,st,det in bump:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc_; t.inputs['Detail'].default_value=det; nt.links.new(geo.outputs['Position'],t.inputs['Vector'])
        bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=st; nt.links.new(t.outputs[0],bp.inputs['Height'])
        if prev: nt.links.new(prev.outputs[0],bp.inputs['Normal'])
        prev=bp
    nt.links.new(prev.outputs[0],b.inputs['Normal']); e=n.new('ShaderNodeEmission'); m['e']=e.name; m['c']=c.name; m['r']=r.name; return m
def mode(m,w):
    nt=m.node_tree; n=nt.nodes; out=n['Material Output']
    if w=='bsdf': nt.links.new(n['Principled BSDF'].outputs[0],out.inputs[0]); return
    e=n[m['e']]; a=n[m[w]]; nt.links.new(a.outputs['Color' if w=='c' else 'Fac'],e.inputs[0]); nt.links.new(e.outputs[0],out.inputs[0])
HM={0:himat('HiSuit',[(1300,.00022,2),(170,.0007,3),(38,.0014,3)]),1:himat('HiBlack',[(1500,.00015,2),(220,.0004,3)])}
def join(obs,name):
    d=[]
    for o in obs: c=o.copy(); c.data=o.data.copy(); sc.collection.objects.link(c); c.vertex_groups.clear(); d.append(c)
    act(d[0],*d[1:]); 
    if len(d)>1: bpy.ops.object.join()
    d[0].name=name; return d[0]
def png(path,a):
    a=(np.clip(a,0,1)*255+.5).astype(np.uint8)[::-1]; h,w,c=a.shape; raw=np.empty((h,w*c+1),np.uint8); raw[:,0]=0; raw[:,1:]=a.reshape(h,-1)
    # Up filter for size
    f=raw.copy(); f[1:,1:]=raw[1:,1:]-raw[:-1,1:]; f[:,0]=2
    k=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+k(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{3:2,4:6}[c],0,0,0))+k(b'IDAT',zlib.compress(f.tobytes(),6))+k(b'IEND',b''))
srgb=lambda x: np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055)
def dilate(a,m,it):
    a=a.copy(); m=m.copy()
    for _ in range(it):
        s=np.zeros_like(a); c=np.zeros(m.shape)
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)): r=np.roll(m,(dy,dx),(0,1)); s+=np.roll(a,(dy,dx),(0,1))*r[...,None]; c+=r
        n=(~m)&(c>0); a[n]=s[n]/c[n][:,None]; m|=n
    a[~m]=a[m].mean(0); return a
def blur(a,k):
    for _ in range(k): a=(a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/5
    return a
for o in bpy.data.objects:
    if o.type=='MESH': o.hide_render=True
for mi,res,nm in((0,2048,'Suit'),(1,1024,'Black')):
    L=[o for o in low if o['hz_mat']==mi]; byhi={}
    plain=[o for o in L if not o['hz_hi']]; groups=[]
    for o in L:
        if o['hz_hi']: groups.append(([o],[bpy.data.objects[o['hz_hi']]],.012,.03))
    groups.append((plain,plain,.0012,.004))
    # visible occluders = all hi / plain parts
    for o in bpy.data.objects: 
        if o.type=='MESH': o.hide_render=not(('hz_low' in o and not o['hz_hi']) or '_hi' in o.name)
    acc={k:np.zeros((res,res,4),np.float32) for k in 'nacr'}; mask=np.zeros((res,res),bool)
    for lo,hs,ext,ray in groups:
        a=join(lo,'BLOW'); h=join(hs,'BHI'); 
        for o in lo+hs: o.hide_render=True
        a.data.materials.clear(); bm=bpy.data.materials.new('T'); bm.use_nodes=True; a.data.materials.append(bm); a.data.polygons.foreach_set('material_index',np.zeros(len(a.data.polygons),np.int32))
        h.data.materials.clear(); h.data.materials.append(HM[mi]); h.data.polygons.foreach_set('material_index',np.zeros(len(h.data.polygons),np.int32)); h.hide_render=False; a.hide_render=False
        a.visible_camera=a.visible_diffuse=a.visible_glossy=a.visible_transmission=a.visible_shadow=a.visible_volume_scatter=False   # target must not occlude its own source
        act(a); m=a.modifiers.new('t','TRIANGULATE'); 
        for k,ty,sp in(('n','NORMAL',4),('a','AO',96),('c','EMIT',4),('r','EMIT',4)):
            mode(HM[mi],{'n':'bsdf','a':'bsdf','c':'c','r':'r'}[k]); im=bpy.data.images.new('b',res,res,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.generated_color=(0,0,0,0)
            t=bm.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; bm.node_tree.nodes.active=t; sc.cycles.samples=sp
            act(a,h); bpy.context.view_layer.objects.active=a
            B=lambda: bpy.ops.object.bake(type=ty,use_selected_to_active=True,cage_extrusion=ext,max_ray_distance=ray,margin=0,use_clear=False,normal_space='TANGENT',target='IMAGE_TEXTURES')
            try: B()
            except RuntimeError as e: print('bake GPU failed -> CPU',e); sc.cycles.device='CPU'; B()
            px=np.empty(res*res*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(res,res,4); w=(px[...,3]>.5)&(px[...,:3].sum(-1)>.05) if k=='n' else w; acc[k][w]=px[w]
            if k=='n': mask|=w
            bpy.data.images.remove(im)
        bpy.data.objects.remove(a); bpy.data.objects.remove(h)
        for o in hs: o.hide_render=False
    n=dilate(acc['n'][...,:3],mask,12); ao=dilate(acc['a'][...,:3],mask,12)[...,:1]; c=dilate(acc['c'][...,:3],mask,12); r=dilate(acc['r'][...,:3],mask,12)[...,:1]
    v=n*2-1; v/=np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-5); n=v*.5+.5
    rg=np.random.default_rng(1); gr=blur(rg.random((res,res,1)),1)*2-1
    cav=np.clip(1-ao,0,1)
    if mi==0: c=c*(1-.55*cav**1.3)*(1-.25*cav*np.array([.0,.35,1.])) ; r=np.clip(r+.18*cav,0,1)
    else: c=c*(1-.45*cav)
    c=c*(1+.05*gr)
    png(os.path.join(OUT,nm+'_Albedo.png'),srgb(c)); png(os.path.join(OUT,nm+'_Normal.png'),n)
    png(os.path.join(OUT,nm+'_Mask.png'),np.concatenate([np.zeros_like(ao),ao,np.zeros_like(ao),1-np.clip(r,0,1)],-1)); print(nm,'coverage',mask.mean(),'ao',ao.mean())
