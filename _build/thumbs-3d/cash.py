from lib3d import *
EM=E('em',(.03,1,.35),4.5); GL=E('gl',(1,.50,.06),2.4); IN=mat('in',(.05,.02,.003),.3,.5,(1,.30,.02),.10); STEEL=mat('steel',(.32,.42,.40),.95,.24); STEEL2=mat('steel2',(.10,.19,.17),.9,.3)
GW=mat('gw',(.012,.085,.06),.5,.38); GW2=mat('gw2',(.02,.14,.09),.5,.32); FL=mat('fl',(.008,.05,.035),.6,.13)
SG=mat('sg',(.01,.30,.14),.6,.28,(.01,.45,.2),.3); COIN=mat('coin',(1,.60,.10),1,.2,(1,.42,.02),.12)
world((.003,.02,.012),(.006,.05,.03))
box(0,8,-.5,40,44,.4,FL,0)
# safe deposit wall, with a round opening for the vault
VX,VZ,VR=0,2.0,3.25
for i in range(-11,12):
    for k in range(9):
        x,z=i*1.12,k*.95+.1
        if math.hypot(x-VX,z-VZ)<VR+.55: continue
        d=random.uniform(0,.12); box(x,5-d,z,1.05,.8,.88,random.choice([GW,GW,GW2]),.05); box(x+.3,4.56-d,z,.12,.06,.26,GOLD,.02)
def ring(r,t,y,m): tube([(VX+r*math.cos(a*math.pi/90),y,VZ+r*math.sin(a*math.pi/90)) for a in range(180)],t,m,True)
ring(3.6,.42,4.3,STEEL2); ring(3.24,.13,4.0,STEEL); ring(3.95,.05,3.95,EM)
for a in range(24):
    t=a*math.pi/12; ball(VX+3.6*math.cos(t),3.86,VZ+3.6*math.sin(t),.11,GOLD)
disc(VX,11,VZ,4.2,.1,IN,0)
for k in range(5):
    for i in range(7-k): box((i-(6-k)/2)*1.0,8.2,k*.52+.1,.92,1.6,.46,COIN,.08)
# open door swung to the right
o=[disc(0,0,0,3.05,.75,STEEL2,.1),disc(0,-.42,0,2.65,.2,STEEL,.08),disc(0,-.56,0,1.9,.2,STEEL2,.06),disc(0,-.72,0,.42,.35,GOLD,.06)]
for a in range(12):
    t=a*math.pi/6; o.append(ball(2.28*math.cos(t),-.52,2.28*math.sin(t),.13,GOLD))
for a in range(5):
    t=a*2*math.pi/5+.3; p=(1.35*math.cos(t),-.95,1.35*math.sin(t)); o.append(tube([(0,-.9,0),p],.085,GOLD)); o.append(ball(*p,.17,GOLD))
group(o,(6.5,2.2,1.9),(0,0,math.radians(-52)))
# coins
cyl(0,0,-50,.62,.17,COIN,.03,96); base=bpy.context.object
bpy.context.view_layer.objects.active=base; base.select_set(True); bpy.ops.object.modifier_apply(modifier='b'); base.select_set(False)
bpy.ops.mesh.primitive_torus_add(major_radius=.47,minor_radius=.028,location=(0,0,-50.0),major_segments=72); 
tr=bpy.context.object; link(tr,COIN); smooth(tr); tr.location.z=-50+.085
tr2=tr.copy(); tr2.data=tr.data; sc.collection.objects.link(tr2); tr2.location.z=-50-.085
for q in(tr,tr2): q.select_set(True)
base.select_set(True); bpy.context.view_layer.objects.active=base; bpy.ops.object.join(); base.select_set(False)
def coin(x,y,z,rot=(0,0,0),k=1):
    c=base.copy(); sc.collection.objects.link(c); c.location=(x,y,z); c.rotation_euler=rot; c.scale=(k,k,k)
# 7 rising stacks = weeks of cash
ns=[4,6,5,8,10,9,13]
for i,n in enumerate(ns):
    for j in range(n): coin(-4.65+i*1.55+random.uniform(-.03,.03),-3.4+random.uniform(-.03,.03),-.2+j*.18)
for i in range(60):
    x=random.uniform(-6.4,6.4); coin(x,random.uniform(-2.2,3.2),-.19,(random.uniform(-.12,.12),random.uniform(-.12,.12),0),random.uniform(.8,1))
for i in range(6): coin(random.uniform(-6,6),random.uniform(-5.6,-4.8),-.2,(0,0,0),.8)
for x,y,z,a,b in((-4.6,-2,4.6,.9,.5),(-5.2,-3,2.7,1.3,-.5),(4.9,-3.4,4.9,1.2,.7),(-3.6,-1,2.4,.6,1),(5.0,-4,3.1,.8,-.6)): coin(x,y,z,(a,b,0),.85)
text("CASH FLOW",6.7,-5,4.42,WHITE,SG,.32); text("& RUNWAY",6.7,-5,3.2,GOLD,SIDEG,.26)
dust(24,GL)
area((-3,-14,8),(0,-5,4),5,900,(1,.98,.92)); area((4,-13,3),(0,-4,1.5),4,500,(1,.9,.75)); area((0,5.5,4.6),(0,9,.5),2,420,(1,.75,.35)); area((0,4,3),(0,-2,1),3,500,(1,.7,.25)); area((-8,0,7),(-2,-2,2),4,900,(.15,1,.5)); area((5,-6,8),(5,2,3),3,900,(.8,1,.9)); area((0,-2,10),(0,5,3),8,700,(.4,1,.7))
finish()
