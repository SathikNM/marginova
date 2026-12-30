import bpy,sys,math,random
from mathutils import Vector
a=sys.argv; W=int(a[1]); S=int(a[2]); OUT=a[3]
L1,L2="FP&A","FOUNDATIONS"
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
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=rot); o=bpy.context.object
    o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return link(o,m,bev)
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
def text(s,width,y,z,front,side,ext=.28):
    c=bpy.data.curves.new(s,'FONT'); c.body=s; c.font=font; c.align_x='CENTER'; c.size=1; c.space_character=1.03
    c.extrude=ext; c.bevel_depth=.022; c.bevel_resolution=4; c.resolution_u=16
    o=bpy.data.objects.new(s,c); sc.collection.objects.link(o); bpy.context.view_layer.update()
    k=width/o.dimensions.x; c.size=k
    o.rotation_euler=(math.pi/2,0,0); o.location=(0,y,z)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o=bpy.context.object
    o.data.materials.clear(); o.data.materials.append(front); o.data.materials.append(side)
    for p in o.data.polygons: p.material_index=0 if p.normal.z>.5 else 1
    o.select_set(False); return o
# title
text(L2,8.7,-5,.42,WHITE,SIDEB)
text(L1,5.0,-5,1.5,GOLD,SIDEG,.34)
box(0,-4.9,.12,8.7,.1,.045,EG,0)
# floor
box(0,8,-.5,40,44,.4,FLOOR,0)
for i in range(-6,7):
    box(i*1.6,8,-.295,.018,44,.01,HL if i%3==0 else HULL2,0)
# octagon portals
def octo(y,rx,rz,cz,w,d,m,strip):
    def ring(r1x,r1z,r0x,r0z,y0,dep,mm):
        A=[math.pi/8+i*math.pi/4 for i in range(8)]
        for i in range(8):
            p=[(r1x*math.cos(A[i]),cz+r1z*math.sin(A[i])),(r1x*math.cos(A[(i+1)%8]),cz+r1z*math.sin(A[(i+1)%8])),
               (r0x*math.cos(A[(i+1)%8]),cz+r0z*math.sin(A[(i+1)%8])),(r0x*math.cos(A[i]),cz+r0z*math.sin(A[i]))]
            poly(p,y0,dep,mm,.04 if mm in(HULL,HULL2) else 0)
    ring(rx+w,rz+w,rx,rz,y,d,m)
    ring(rx+w*.62,rz+w*.62,rx+w*.36,rz+w*.36,y-.12,.14,HULL2)
    ring(rx+.05,rz+.05,rx,rz,y-.05,.06,strip)
octo(-3.2,8.0,5.3,3.6,2.2,1.2,HULL,EG)
octo(2,8.3,5.6,3.7,2.0,1.0,HULL,EB)
octo(7,8.5,5.8,3.8,2.0,1.0,HULL,EB)
octo(12,8.7,6.0,3.9,2.4,1.0,HULL,EG)
# wall greebles
for s in(-1,1):
    for k in range(26):
        y=random.uniform(-2,12); z=random.uniform(.2,6.8)
        box(s*(9.6+random.random()*.3),y,z,.5,random.uniform(.5,1.8),random.uniform(.1,.7),random.choice([HULL,HULL2]),.03)
    for z in(1.2,3.8,6.0): box(s*9.35,5,z,.05,15,.05,EB if z!=3.8 else EG,0)
# dais
cyl(0,1.5,.6,4.6,1.8,HULL); cyl(0,1.5,1.5,4.62,.03,EB,0); cyl(0,1.5,1.75,4.0,.55,HULL2); cyl(0,1.5,2.04,3.96,.05,EG,0); cyl(0,1.5,2.12,3.8,.14,FLOOR)
# bars
B=2.19; hs=[1.7,2.25,2.85,3.5,4.3]; xs=[-2.5,-1.25,0,1.25,2.5]
for i,(x,h) in enumerate(zip(xs,hs)):
    m=GOLDB if i==4 else (BLUE2 if i%2 else BLUE)
    box(x,1.5,B+h/2,.92,.92,h,m,.07)
    box(x,1.5,B+.03,1.04,1.04,.05,EG if i==4 else EB,0)
# growth arrow
P=[Vector((-3.7,.75,4.0)),Vector((-2.2,.75,4.85)),Vector((-.9,.75,4.6)),Vector((.7,.75,5.95)),Vector((1.7,.75,5.8)),Vector((3.55,.75,7.35))]
c=bpy.data.curves.new('ar','CURVE'); c.dimensions='3D'; c.bevel_depth=.085; c.bevel_resolution=8
sp=c.splines.new('POLY'); sp.points.add(len(P)-1)
for q,p in zip(sp.points,P): q.co=(*p,1)
o=bpy.data.objects.new('ar',c); sc.collection.objects.link(o); GL=mat('gl',(1,.6,.12),1,.2,(1,.42,.03),.7); c.materials.append(GL)
for p in P[:-1]:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.17,location=p,segments=48,ring_count=24); link(bpy.context.object,WHITE); bpy.ops.object.shade_smooth()
d=(P[-1]-P[-2]).normalized()
bpy.ops.mesh.primitive_cone_add(radius1=.34,depth=.75,location=P[-1]+d*.3,vertices=64); o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); link(o,GL,.03)
# three statement holograms
def holo(x,y,z,rz,kind):
    e=bpy.data.objects.new('h',None); sc.collection.objects.link(e); e.location=(x,y,z); e.rotation_euler=(0,0,rz)
    def b(px,pz,w,h,m,dy=-.05):
        o=box(px,dy,pz,w,.02,h,m,0); o.parent=e
    w,h=2.5,3.0
    b(0,0,w,h,HOLO,0)
    for s in(-1,1): b(s*w/2,0,.035,h,HL); b(0,s*h/2,w,.035,HL)
    b(-.45,1.15,1.2,.13,HG)
    if kind=='rows':
        for i in range(6):
            q=.75-i*.38; g=i in(2,5)
            b(-.55,q,1.0 if not g else 1.1,.08,HG if g else HL); b(.75,q,.5,.08,HG if g else HL)
    if kind=='bars':
        for i,v in enumerate([.7,1.1,.9,1.5,1.9]): b(-.88+i*.44,-1.2+v/2,.27,v,HG if i==4 else HL)
        b(0,-1.24,2.1,.03,HL)
holo(-5.6,.6,4.4,math.radians(24),'rows'); holo(5.75,.6,4.2,math.radians(-24),'bars')
# planet
bpy.ops.mesh.primitive_uv_sphere_add(radius=60,location=(0,118,-38),segments=256,ring_count=128); pl=bpy.context.object; bpy.ops.object.shade_smooth()
m=bpy.data.materials.new('pl'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; Lk=nt.links.new
out=N('ShaderNodeOutputMaterial'); em=N('ShaderNodeEmission'); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5
r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.55; e[0].color=(.002,.006,.03,1); e[1].position=1; e[1].color=(.5,.8,1,1); q=e.new(.86); q.color=(.01,.10,.55,1)
Lk(lw.outputs['Facing'],r.inputs[0]); Lk(r.outputs[0],em.inputs[0]); em.inputs[1].default_value=3; Lk(em.outputs[0],out.inputs[0]); pl.data.materials.append(m)
# stars
for i in range(320):
    x,z=random.uniform(-90,90),random.uniform(-10,70)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.choice([.04,.05,.07,.12]),location=(x,130+0,z),subdivisions=1); link(bpy.context.object,STAR)
# floating dust
for i in range(26):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(.008,.028),location=(random.uniform(-6,6),random.uniform(-6,0),random.uniform(.5,7)),subdivisions=2); link(bpy.context.object,HG)
# world nebula
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
tc=nt.nodes.new('ShaderNodeTexCoord'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3.2; no.inputs['Detail'].default_value=8
r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.42; e[0].color=(.002,.004,.018,1); e[1].position=.75; e[1].color=(.09,.06,.32,1)
nt.links.new(tc.outputs['Generated'],no.inputs['Vector']); nt.links.new(no.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1
# lights
def area(loc,tgt,size,pw,col):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=pw; l.color=col; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
area((-5,-13,8),(0,-4,1.5),4,900,(1,.95,.88)); area((6,-12,3),(0,-4,1.5),3,350,(.55,.72,1))
area((0,-3,9.5),(0,1.5,3),4,900,(.85,.92,1)); area((-7,6,7),(0,1,4),3,1100,(.25,.5,1)); area((7,6,7),(0,1,4),3,1000,(1,.6,.25))
area((0,-15,5.5),(0,-5,2),7,500,(1,.93,.82))
cam=bpy.data.cameras.new('c'); cam.lens=35; o=bpy.data.objects.new('c',cam); sc.collection.objects.link(o); o.location=(0,-16,3.2); o.rotation_euler=(math.pi/2,0,0); sc.camera=o
cam.dof.use_dof=True; cam.dof.focus_distance=12.5; cam.dof.aperture_fstop=1.6
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=S; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.max_bounces=6; cy.sample_clamp_indirect=6
sc.render.resolution_x=W; sc.render.resolution_y=W*9//16; sc.view_settings.view_transform='Khronos PBR Neutral'
try: sc.view_settings.look='None'
except Exception as x: print(x)
sc.render.filepath=OUT; sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
