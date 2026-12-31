"""Stage 4: join, materials, export FBX, verify by re-import, render previews and poses."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hz_common import *
import bmesh
from mathutils import Quaternion, Vector
OUT=r"C:\Users\jan22\Desktop\backrooms game\Backshots\Assets\Art\Characters\Hazmat"; HERE=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK,'s2.blend'))
sc=bpy.context.scene; MN=['Suit','Black','Visor','Accent','Metal']
rig=bpy.data.objects['Rig']; low=[o for o in bpy.data.objects if 'hz_low' in o]
for o in low:
    n=len(o.data.vertices); a=o.data.attributes.new('ArmT','FLOAT','POINT'); q=co(o); t=np.ones(n)*(1 if o['hz_tag'].startswith('arm') else 0)
    if o.name=='Suit_low':
        aq=q*np.c_[np.sign(q[:,0]),np.ones(n),np.ones(n)]; t=((aq-SH)@DIR>.105)&(np.abs(q[:,0])>.24)&(q[:,2]>1.0)
    a.data.foreach_set('value',t.astype(np.float32))
    for at in('Col','Rgh'):
        if at in o.data.attributes: o.data.attributes.remove(o.data.attributes[at])
    o.data.polygons.foreach_set('material_index',np.full(len(o.data.polygons),o['hz_mat'],np.int32)); m0=o.data.materials[0]
    o.data.materials.clear()
    for m in MN: o.data.materials.append(bpy.data.materials[m])
    o.data.polygons.foreach_set('material_index',np.full(len(o.data.polygons),o['hz_mat'],np.int32)); o.hide_render=False
for o in list(bpy.data.objects):
    if o.type=='MESH' and 'hz_low' not in o: bpy.data.objects.remove(o)
act(low[0],*low[1:]); bpy.ops.object.join(); body=low[0]; body.name='HazmatBody'; body.data.name='HazmatBody'
for k in list(body.keys()): del body[k]
while len(body.data.uv_layers)>1: body.data.uv_layers.remove(body.data.uv_layers[-1])
m=body.modifiers.new('t','TRIANGULATE'); m.keep_custom_normals=True; apply(body)
# reorder groups to bone order, attach
for m in [m for m in body.modifiers]: body.modifiers.remove(m)
def attach(o,r): o.parent=r; md=o.modifiers.new('Armature','ARMATURE'); md.object=r
attach(body,rig)
def texmat(nm):
    mt=bpy.data.materials[nm]; mt.use_nodes=True; nt=mt.node_tree; nt.nodes.clear(); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0])
    def im(k,cs): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(OUT,f'{nm}_{k}.png')); t.image.colorspace_settings.name=cs; t.image.alpha_mode='CHANNEL_PACKED'; return t
    a=im('Albedo','sRGB'); n=im('Normal','Non-Color'); k=im('Mask','Non-Color'); nt.links.new(a.outputs[0],b.inputs['Base Color'])
    nn=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs[0],nn.inputs['Color']); nt.links.new(nn.outputs[0],b.inputs['Normal'])
    iv=nt.nodes.new('ShaderNodeInvert'); nt.links.new(k.outputs['Alpha'],iv.inputs['Color']); nt.links.new(iv.outputs[0],b.inputs['Roughness'])
texmat('Suit'); texmat('Black')
arms=body.copy(); arms.data=body.data.copy(); arms.name='HazmatArms'; arms.data.name='HazmatArms'; sc.collection.objects.link(arms)
bm=bmesh.new(); bm.from_mesh(arms.data); la=bm.verts.layers.float['ArmT']; bmesh.ops.delete(bm,geom=[f for f in bm.faces if min(v[la] for v in f.verts)<.5],context='FACES'); bm.to_mesh(arms.data); bm.free()
for o in(body,arms): o.data.attributes.remove(o.data.attributes['ArmT'])
def export(o,fn):
    act(rig,o); bpy.context.view_layer.objects.active=rig
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,fn),use_selection=True,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',add_leaf_bones=False,bake_anim=False,use_armature_deform_only=True,mesh_smooth_type='FACE',use_tspace=True,object_types={'ARMATURE','MESH'})
export(body,'Hazmat.fbx'); export(arms,'HazmatArms.fbx')
arms.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK,'s4.blend'))
# ---------------- verify from the FBX itself
def imp(fn):
    b0=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(OUT,fn)); return [o for o in bpy.data.objects if o not in b0]
for fn in('HazmatArms.fbx','Hazmat.fbx'):
    new=imp(fn); me=[o for o in new if o.type=='MESH'][0]; ar=[o for o in new if o.type=='ARMATURE'][0]; bpy.context.view_layer.update()
    P=np.array([me.matrix_world@v.co for v in me.data.vertices]); me.data.calc_loop_triangles(); nw=np.array([len(v.groups) for v in me.data.vertices]); sw=np.array([sum(g.weight for g in v.groups) for v in me.data.vertices])
    print(fn,me.name,ar.name,'tris',len(me.data.loop_triangles),'verts',len(P),'min',P.min(0).round(3),'max',P.max(0).round(3),'mats',[m.name for m in me.data.materials],'maxinf',nw.max(),'zero',(nw==0).sum(),'wsum',sw.min().round(3),sw.max().round(3),'scale',tuple(round(x,3) for x in me.matrix_world.to_scale()))
    print(' bones',len(ar.data.bones),[b.name for b in ar.data.bones]); hb=ar.matrix_world@ar.data.bones['LowerArm_L'].head_local; print(' LowerArm_L',tuple(round(x,3) for x in hb))
    mi=np.array([p.material_index for p in me.data.polygons]); print(' per mat',np.bincount(mi,minlength=5))
    if fn!='Hazmat.fbx' :
        for o in new: bpy.data.objects.remove(o)
# use the re-imported mesh for rendering, with the good materials
body.hide_render=True; me.data.materials.clear()
for m in MN: me.data.materials.append(bpy.data.materials[m])
me.data.polygons.foreach_set('material_index',mi.astype(np.int32))
def pose(d):
    """d: bone -> (world axis, degrees) list, applied in rest/world space"""
    for b in ar.pose.bones: b.rotation_mode='QUATERNION'; b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0)
    for n,v in d.items():
        b=ar.pose.bones[n]
        if n=='_loc': continue
        R=(ar.matrix_world.to_quaternion()@b.bone.matrix_local.to_quaternion()); q=Quaternion((1,0,0,0))
        for ax,ang in v: q=Quaternion(Vector(ax),math.radians(ang))@q
        b.rotation_quaternion=R.inverted()@q@R
    bpy.context.view_layer.update()
X=(1,0,0);Y=(0,1,0);Z=(0,0,1)
only=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else None
def shot(n,**k):
    if only and n not in only: return
    simple_render(os.path.join(HERE,'preview_'+n+'.png'),samples=48,**k)
S=dict(res=(900,1250),lens=75)
pose({})
shot('front',cam=((0,-4.6,1.05),(0,0,.92)),**S); shot('34',cam=((-2.5,-3.9,1.35),(0,0,.92)),**S); shot('side',cam=((-4.6,0,1.05),(0,0,.92)),**S); shot('back',cam=((1.5,4.4,1.35),(0,0,.92)),**S)
shot('head',cam=((-.5,-1.25,1.68),(0,-.02,1.60)),lens=70,res=(1100,1100)); shot('hand',cam=((1.15,-.55,1.55),(.66,-.01,1.04)),lens=80,res=(1000,900)); shot('torso',cam=((.5,-1.7,1.3),(0,0,1.18)),lens=60,res=(1000,1100))
dn=lambda s,a=38: [(Y,s*a)]
# relaxed idle; aiming a torch; crouch
idle={'UpperArm_L':dn(1),'UpperArm_R':dn(-1),'LowerArm_L':[(X,-14)],'LowerArm_R':[(X,-14)]}
pose(idle); shot('idle',cam=((-2.2,-4.0,1.45),(0,0,.92)),**S)
reach={'UpperArm_L':[(Y,42),(X,-88)],'LowerArm_L':[],'UpperArm_R':[(Y,-38)],'LowerArm_R':[(X,-90)],'UpperLeg_L':[(X,-80)],'LowerLeg_L':[(X,90)]}
pose(reach); shot('pose_reach',cam=((-2.6,-3.8,1.3),(0,-.1,.95)),**S); shot('pose_reach2',cam=((3.4,-3.0,1.3),(0,-.1,.95)),**S)
cr={'Spine':[(X,-14)],'Chest':[(X,-10)],'UpperLeg_L':[(X,-95)],'UpperLeg_R':[(X,-85)],'LowerLeg_L':[(X,112)],'LowerLeg_R':[(X,105)],'Foot_L':[(X,-18)],'Foot_R':[(X,-20)],'Head':[(X,12)],'UpperArm_L':[(Y,38),(X,-35)],'UpperArm_R':[(Y,-38),(X,-35)],'LowerArm_L':[(X,-60)],'LowerArm_R':[(X,-60)]}
pose(cr); shot('pose_crouch',cam=((-3.4,-3.0,1.5),(0,-.1,.95)),**S)
