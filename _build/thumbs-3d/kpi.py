from lib3d import *
RED=mat('red',(.85,.03,.02),.1,.25,(1,.02,.01),.12); WH=mat('wh',(.95,.9,.85),.05,.3); DKR=mat('dkr',(.16,.02,.02),.4,.35)
ORT=mat('ort',(1,.40,.03),.5,.24,(1,.25,.01),.5); SD=mat('sd',(.42,.03,.01),.5,.3); SUN=E('sun',(1,.27,.02),1.25)
SAND=mat('sand',(.11,.018,.02),.0,.6); OR=E('or',(1,.32,.02),3)
world((.60,.07,.015),(.045,.006,.045),.6)
# ground, sun and mountains
box(0,20,-.5,120,80,.4,SAND,0)
s=disc(4.6,75,17,13,.1,SUN,0)
for y,h,col in((62,13,(.30,.035,.03)),(44,8.5,(.13,.014,.03)),(28,4.6,(.05,.006,.02))):
    m=mat('m%d'%y,col,0,.8); x=-60; pts=[(-60,-2)]
    while x<60: pts.append((x,h*random.uniform(.35,1)*(1.0 if x<0 else .72))); x+=random.uniform(3,7)*y/45
    pts.append((60,-2)); poly(pts,y,1,m,0)
# target, stepped rings
o=[]; R=[3.0,2.42,1.84,1.26,.68]; Ms=[RED,WH,RED,WH,GOLDB]
o.append(disc(0,.25,0,3.16,.35,DKR,.08))
for i,(r,m) in enumerate(zip(R,Ms)): o.append(disc(0,-.05-.13*i,0,r,.3,m,.05))
# hero arrow into the bullseye
def arrow(tip,d,L,k=1):
    d=Vector(d).normalized(); t=Vector(tip); tail=t+d*L; out=[tube([t,tail],.085*k,DKR)]
    out.append(tube([t+d*(L*.62),t+d*(L*.66)],.12*k,GOLD))
    q=d.to_track_quat('Z','Y')
    for a in range(3):
        w=poly([(0,0),(.52*k,.35*k),(.52*k,1.25*k),(0,.95*k)],0,.05*k,ORT,.012)
        w.rotation_mode='QUATERNION'
        from mathutils import Quaternion,Matrix
        w.rotation_quaternion=q@Quaternion((0,0,1),a*2*math.pi/3+.5); w.location=t+d*(L-1.35*k); out.append(w)
    bpy.ops.mesh.primitive_cone_add(radius1=.0,radius2=.2*k,depth=.5*k,location=t+d*.12,vertices=48); c=bpy.context.object; c.rotation_mode='QUATERNION'; c.rotation_quaternion=q; link(c,GOLD); out.append(c)
    return out
o+=arrow((0,-.75,0),(-.62,-1,.55),4.0)
o+=arrow((1.75,-.35,-1.5),(-.3,-1,.5),2.3,.62)
group(o,(-3.3,-.4,3.05),(math.radians(-4),0,math.radians(22)))
# stand
for x in(-5.2,-1.9): tube([(x,1.6,-.3),(-3.3+(x+3.55)*.3,.9,3.0)],.14,DKR)
# gold shards bursting out of the bullseye
for i in range(34):
    a=random.uniform(0,6.28); r=random.uniform(.8,3.4); k=random.uniform(.05,.17)
    box(-2.9+r*math.cos(a),-2.6-random.random()*1.6,3.05+r*math.sin(a),k,k,k*1.5,GOLDB,.01,(random.random()*3,random.random()*3,random.random()*3))
X=.55
text("KPIs",4.65,-5,2.72,WHITE,SD,.34,X,'LEFT'); text("THAT",2.3,-5,1.72,GOLD,SD,.2,X,'LEFT'); text("MATTER",4.65,-5,.62,GOLD,SD,.28,X,'LEFT')
box(X+2.32,-5,.32,4.6,.1,.05,OR,0)
dust(40,OR)
area((-2,-14,8),(-2,-2,3),5,800,(1,.9,.8)); area((5,-13,5),(3,-5,2),4,420,(1,.9,.82)); area((6,6,7),(-2,-1,3),4,1100,(1,.4,.1)); area((-9,2,7),(-3,-1,3),4,900,(1,.15,.25))
finish()
