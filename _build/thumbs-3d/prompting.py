from lib3d import *
CY=E('cy',(.03,.75,1),6); MG=E('mg',(.75,.04,1),6); CYs=E('cys',(.1,.8,1),3)
SHELL=mat('shell',(.9,.92,1),.05,.16); DK=mat('dk',(.01,.008,.03),.3,.08); JO=mat('jo',(.12,.09,.25),.9,.3)
WALL=mat('wall',(.06,.03,.16),.6,.35); WALL2=mat('wall2',(.10,.04,.28),.6,.3); FL=mat('fl',(.03,.015,.08),.6,.14)
SV=mat('sv',(.30,.03,.75),.6,.28,(.3,.02,.9),.4); CYT=mat('cyt',(.05,.75,1),.2,.22,(.02,.6,1),.6)
world((.01,.004,.04),(.03,.01,.12))
box(0,8,-.5,40,44,.4,FL,0)
# wall of server blocks
for i in range(-13,14):
    for k in range(8):
        d=random.uniform(0,.9); box(i*1.05,7-d,k*1.2+.2,.98,1.6,1.12,random.choice([WALL,WALL,WALL2]),.06)
        if random.random()<.33: box(i*1.05,6.18-d,k*1.2+random.uniform(-.1,.5),random.choice([.3,.6]),.03,.05,random.choice([CY,MG]),0)
# halo ring behind the robot
rx=3.35
for r,m,t in((2.6,MG,.055),(2.86,JO,.14),(3.1,CY,.035)):
    tube([(rx+.75+r*math.cos(a*math.pi/60),2.2,3.9+r*math.sin(a*math.pi/60)) for a in range(120)],t,m,True)
# robot (front faces -y)
o=[]
o.append(box(0,0,5.0,2.75,2.0,2.05,SHELL,.62)); o[-1].modifiers['b'].segments=14
v=box(0,-.86,4.98,2.2,.5,1.42,DK,.24); v.modifiers['b'].segments=10; o.append(v)
for s in(-1,1):
    o.append(ball(s*.52,-1.12,5.12,.25,CYs,(.85,.25,1.2)))
    e=cyl(s*1.42,0,5.0,.45,.3,SV,.08); e.rotation_euler=(0,math.pi/2,0); o.append(e)
    e=cyl(s*1.56,0,5.0,.28,.1,CY,.02); e.rotation_euler=(0,math.pi/2,0); o.append(e)
o.append(tube([(.34*math.cos(a),-1.14,4.72+.2*math.sin(a)) for a in [math.pi+i*math.pi/16 for i in range(17)]],.04,CYs))
o.append(tube([(0,0,5.9),(0,0,6.45)],.05,JO)); o.append(ball(0,0,6.55,.17,MG))
o.append(cyl(0,0,3.9,.42,.4,JO,.05))
b=box(0,0,2.75,2.3,1.6,2.1,SHELL,.55); b.modifiers['b'].segments=14; o.append(b)
g=group(o,(rx,-2.2,-.55),(0,0,math.radians(-14)))
# Marginova M on the chest
NB=mat('nb',(.01,.05,.42),.3,.25)
def M(px): return [((x-100)/200*1.15,(100-z)/200*1.15+2.8) for x,z in px]
for px,m in(([(10,43),(48,43),(48,187),(10,187)],NB),([(152,13),(190,13),(190,187),(152,187)],NB),([(54,43),(97,95),(97,153),(54,101)],BLUE2),([(103,95),(146,13),(146,89),(103,153)],GOLDB)):
    q=poly(M(px),-.88,.12,m,.012); q.parent=g
# arms
def arm(p,parent): 
    a=tube(p,.2,JO); a.parent=parent; h=ball(*p[-1],.36,SHELL); h.parent=parent; s=ball(*p[0],.36,SV); s.parent=parent
arm([(-1.25,0,3.35),(-1.75,-.5,2.75),(-1.75,-1.3,3.05)],g); arm([(1.25,0,3.35),(1.8,-.4,3.6),(1.9,-.9,4.4)],g)
c=disc(1.9,-1.0,5.15,.48,.14,GOLDB,.04); c.parent=g; c.rotation_euler=(math.pi/2,0,.3)
# title
X=-5.05
text("PROMPT",5.3,-5,3.62,WHITE,SV,.26,X,'LEFT'); text("WRITING",5.3,-5,2.42,CYT,SV,.26,X,'LEFT')
text("FOR FINANCE",5.3,-5,1.62,WHITE,SV,.14,X,'LEFT')
# prompt bar
p=box(X+2.65,-5,.95,5.3,.22,.72,DK,.1); p.modifiers['b'].segments=8
for z in(.585,1.315): box(X+2.65,-5.05,z,5.1,.05,.03,CY,0)
tube([(X+.32,-5.16,1.13),(X+.52,-5.16,.95),(X+.32,-5.16,.77)],.035,CYs)
for a,w in((.95,1.0),(2.1,.6),(2.85,1.25)): box(X+a+w/2,-5.13,.95,w,.05,.1,WHITE,.02)
box(X+4.3,-5.13,.95,.05,.05,.42,MG,0)
dust(24,CY)
area((-4,-14,6),(-2,-5,3),6,1000,(.95,.95,1)); area((2,-13,7),(3,-2,4),4,900,(.85,.9,1)); area((8,1,6),(3,-2,4),3,900,(.9,.15,1)); area((-1,1,7),(3,-2,4),3,700,(.1,.6,1)); area((0,2,10),(0,7,3),8,900,(.45,.2,1))
finish()
