import bpy,sys,math,random
from mathutils import Vector
a=sys.argv; W=int(a[1]); S=int(a[2]); OUT=a[3]
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(n,col,metal=0,rough=.3,em=None,es=0,trans=0,alpha=1):
    m=bpy.data.materials.new(n); m.use_nodes=True
    b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); i=b.inputs
    i['Base Color'].default_value=(*col,1); i['Metallic'].default_value=metal; i['Roughness'].default_value=rough
    i['Transmission Weight'].default_value=trans; i['Alpha'].default_value=alpha
    if em: i['Emission Color'].default_value=(*em,1); i['Emission Strength'].default_value=es
    return m
GOLD=mat('gold',(1,.58,.09),.75,.24,(1,.42,.02),.42)
GOLDB=mat('goldbar',(1,.55,.08),1,.22,(1,.42,.03),.35)
WHITE=mat('white',(.96,.97,1),0,.25,(.9,.95,1),.45)
SIDEB=mat('sideb',(.03,.13,.62),.7,.25,(.02,.12,.8),.35)
SIDEG=mat('sideg',(.55,.22,.02),1,.3)
HULL=mat('hull',(.045,.055,.09),.85,.38)
HULL2=mat('hull2',(.09,.11,.17),.9,.3)
FLOOR=mat('floor',(.02,.026,.05),.7,.16)
BLUE=mat('blue',(.015,.09,.70),.35,.2,(.01,.09,1),.35)
BLUE2=mat('blue2',(.05,.22,.95),.35,.2,(.02,.18,1),.4)
EB=mat('eb',(0,0,0),0,1,(.05,.28,1),7)
EG=mat('eg',(0,0,0),0,1,(1,.40,.03),6)
HOLO=mat('holo',(.02,.10,.4),0,.1,(.03,.2,1),.35,0,.42)
HL=mat('hl',(0,0,0),0,1,(.25,.6,1),2.2)
HG=mat('hg',(0,0,0),0,1,(1,.45,.04),2.6)
STAR=mat('star',(0,0,0),0,1,(.85,.92,1),9)
def link(o,m,bev=0,seg=3):
    o.data.materials.clear(); o.data.materials.append(m)
    if bev:
        d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=seg
        for p in o.data.polygons:p.use_smooth=True
        d.harden_normals=True
    return o
def box(x,y,z,sx,sy,sz,m,bev=.03,rot=(0,0,0)):
    me=bpy.data.meshes.new('b'); X,Y,Z=sx/2,sy/2,sz/2
    me.from_pydata([(-X,-Y,-Z),(X,-Y,-Z),(X,Y,-Z),(-X,Y,-Z),(-X,-Y,Z),(X,-Y,Z),(X,Y,Z),(-X,Y,Z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    o=bpy.data.objects.new('b',me); sc.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=rot
    return link(o,m,min(bev,.49*min(sx,sy,sz)) if bev else 0)
def cyl(x,y,z,r,h,m,bev=.04,v=128):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(x,y,z),vertices=v); return link(bpy.context.object,m,bev)
def poly(pts,y,depth,m,bev=.03):
    me=bpy.data.meshes.new('p'); n=len(pts)
    v=[(x,y,z) for x,z in pts]+[(x,y+depth,z) for x,z in pts]
    me.from_pydata(v,[],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
    me.validate(); o=bpy.data.objects.new('p',me); sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent();bpy.ops.object.mode_set(mode='OBJECT');o.select_set(False)
    return link(o,m,bev)
font=bpy.data.fonts.load(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'outfit800.ttf'))
def text(s,width,y,z,front,side,ext=.28,x=0,align='CENTER'):
    c=bpy.data.curves.new(s,'FONT'); c.body=s; c.font=font; c.align_x=align; c.size=1; c.space_character=1.03
    c.extrude=ext; c.bevel_depth=.022; c.bevel_resolution=4; c.resolution_u=16
    o=bpy.data.objects.new(s,c); sc.collection.objects.link(o); bpy.context.view_layer.update()
    k=width/o.dimensions.x; c.size=k
    o.rotation_euler=(math.pi/2,0,0); o.location=(x,y,z)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o=bpy.context.object
    o.data.materials.clear(); o.data.materials.append(front); o.data.materials.append(side)
    for p in o.data.polygons: p.material_index=0 if p.normal.z>.5 else 1
    o.select_set(False); return o

def E(n,c,s): return mat(n,(0,0,0),0,1,c,s)
def smooth(o):
    for p in o.data.polygons:p.use_smooth=True
    return o
def ball(x,y,z,r,m,sc3=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=(x,y,z),segments=48,ring_count=24); o=bpy.context.object; o.scale=sc3; link(o,m); return smooth(o)
def tube(pts,r,m,cyclic=False):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; c.use_fill_caps=True
    sp=c.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=cyclic
    for q,p in zip(sp.points,pts): q.co=(*p,1)
    o=bpy.data.objects.new('t',c); sc.collection.objects.link(o); c.materials.append(m); sp.use_smooth=True; return o
def disc(x,y,z,r,h,m,bev=.04): # faces the camera
    o=cyl(x,y,z,r,h,m,bev,160); o.rotation_euler=(math.pi/2,0,0); return o
def group(objs,loc,rot):
    e=bpy.data.objects.new('g',None); sc.collection.objects.link(e)
    for o in objs:o.parent=e
    e.location=loc; e.rotation_euler=rot; return e
def dust(n,m,seed=1,box3=(6,6,7)):
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(.008,.03),location=(random.uniform(-6,6),random.uniform(-5,1),random.uniform(.3,7)),subdivisions=2); link(bpy.context.object,m)
def world(c0,c1,s=1):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
    tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    e[0].position=0; e[0].color=(*c0,1); e[1].position=.42; e[1].color=(*c1,1)
    nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=s
def area(loc,tgt,size,pw,col):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=pw; l.color=col; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
def finish():
    cam=bpy.data.cameras.new('c'); cam.lens=35; o=bpy.data.objects.new('c',cam); sc.collection.objects.link(o); o.location=(0,-16,3.2); o.rotation_euler=(math.pi/2,0,0); sc.camera=o
    cam.dof.use_dof=True; cam.dof.focus_distance=12.5; cam.dof.aperture_fstop=1.8
    sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=S; sc.render.threads_mode='FIXED'; sc.render.threads=int(__import__('os').environ.get('TH','1')); cy.use_adaptive_sampling=True; cy.adaptive_threshold=.04; cy.use_denoising=True; cy.max_bounces=5; cy.sample_clamp_indirect=5
    sc.render.resolution_x=W; sc.render.resolution_y=W*9//16; sc.view_settings.view_transform='Khronos PBR Neutral'
    sc.render.filepath=OUT; sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
