from lib3d import *
def lin(h): 
    h=h.lstrip('#'); return tuple((int(h[i:i+2],16)/255)**2.2 for i in(0,2,4))
# wall, wall2, floor, glow A, glow B, letter sides, object main, object second, world low, world high, accent letters
PAL={
 'blue':  ('#1b2140','#2c3a6e','#0d1226',(.05,.28,1),(1,.40,.03),'#1b4fd0','#1746d8','#5b93ff','#04060f','#0b1030','gold'),
 'purple':('#3b2470','#4b2a92','#1c1040',(.03,.75,1),(.75,.04,1),'#8a2be0','#6a2be0','#33d6ff','#0a0618','#170c30','cyan'),
 'teal':  ('#0b3a4a','#11566a','#062530',(.03,.85,.85),(.35,1,.25),'#0a7c92','#0a8fa8','#5cf0d8','#020d12','#062430','lime'),
 'green': ('#0f4a38','#17604a','#0a3a2c',(.03,1,.35),(1,.50,.06),'#14a05c','#1c5fe0','#8fe8b8','#02100a','#06281c','gold'),
 'sunset':('#7a2412','#a83a18','#3a0e14',(1,.25,.02),(1,.50,.08),'#a83414','#e2351c','#3f8cf0','#8a3216','#280814','gold'),
 'city':  ('#141c44','#24306e','#0a0f2a',(.20,.35,1),(1,.50,.07),'#3a48c8','#3344d0','#8ea2ff','#200c40','#05081c','gold'),
 'crimson':('#4a1022','#6a1830','#260812',(1,.05,.12),(1,.45,.10),'#b01838','#2a52d8','#ffc9c9','#0e0206','#240812','gold'),
 'pink':  ('#5a1650','#7c1f66','#300a34',(1,.08,.45),(1,.50,.15),'#b0207c','#5a35d8','#ffa3cf','#12030f','#300a2a','gold'),
}
def mats(name):
    w1,w2,fl,ga,gb,sd,m1,m2,k0,k1,ac=PAL[name]; G={}
    G['w1']=mat('w1',lin(w1),.6,.36); G['w2']=mat('w2',lin(w2),.6,.3); G['fl']=mat('fl_',lin(fl),.6,.14)
    G['ga']=E('ga',ga,5); G['gb']=E('gb',gb,4.5); G['gs']=E('gs',ga,2.2); G['side']=mat('sd_',lin(sd),.5,.28,lin(sd),.35)
    G['a']=mat('a_',lin(m1),.25,.2,lin(m1),.22); G['b']=mat('b_',lin(m2),.15,.22,lin(m2),.22)
    G['g']=GOLDB; G['w']=mat('w_',(.92,.94,1),.02,.22,(.9,.95,1),.08); G['d']=mat('d_',(.02,.02,.045),.4,.12); G['s']=mat('s_',(.45,.50,.60),.95,.24)
    G['r']=mat('r_',(.85,.03,.03),.15,.22,(1,.03,.02),.25); G['n']=mat('n_',(.02,.60,.18),.15,.22,(.02,.8,.2),.25)
    G['gl']=mat('gl_',(.75,.88,1),0,.03,(.4,.7,1),.10,0,.20); G['ink']=mat('ink',lin('#1a2a66'),.1,.35); G['pale']=mat('pale',lin('#a9bdf2'),.1,.35)
    G['acc']={'gold':GOLD,'cyan':mat('acy',(.05,.75,1),.2,.22,(.02,.6,1),.6),'lime':mat('ali',(.35,1,.35),.2,.22,(.15,.95,.2),.45)}[ac]
    G['name']=name; G['wc']=(k0,k1); G['rim']=(ga,gb); return G
def env(kind,G,hx):
    k0,k1=G['wc']; world(lin(k0),lin(k1),1); ga,gb=G['ga'],G['gb']; w1,w2=G['w1'],G['w2']
    if kind!='sunset': box(0,8,-.5,44,44,.4,G['fl'],0)
    if kind=='portal':
        def octo(y,rx,rz,cz,w,d,strip):
            A=[math.pi/8+i*math.pi/4 for i in range(8)]
            def ring(r1,z1,r0,z0,y0,dep,mm,bv):
                for i in range(8):
                    j=(i+1)%8; poly([(r1*math.cos(A[i]),cz+z1*math.sin(A[i])),(r1*math.cos(A[j]),cz+z1*math.sin(A[j])),(r0*math.cos(A[j]),cz+z0*math.sin(A[j])),(r0*math.cos(A[i]),cz+z0*math.sin(A[i]))],y0,dep,mm,bv)
            ring(rx+w,rz+w,rx,rz,y,d,w1,.04); ring(rx+w*.62,rz+w*.62,rx+w*.36,rz+w*.36,y-.12,.14,w2,.04); ring(rx+.05,rz+.05,rx,rz,y-.05,.06,strip,0)
        for y,rx,rz,cz,w,st in((-3.2,8,5.3,3.6,2.2,gb),(2,8.3,5.6,3.7,2,ga),(7,8.5,5.8,3.8,2,ga),(12,8.7,6,3.9,2.4,gb)): octo(y,rx,rz,cz,w,1.1,st)
        for s in(-1,1):
            for z in(1.2,6): box(s*9.35,5,z,.05,15,.05,ga,0)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=60,location=(0,118,-38),segments=200,ring_count=100); pl=bpy.context.object; smooth(pl)
        m=bpy.data.materials.new('pl'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; Lk=nt.links.new
        out=N('ShaderNodeOutputMaterial'); em=N('ShaderNodeEmission'); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5
        r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; c=G['rim'][0]; e[0].position=.55; e[0].color=(c[0]*.02,c[1]*.02,c[2]*.03,1); e[1].position=1; e[1].color=(min(1,c[0]+.4),min(1,c[1]+.5),min(1,c[2]+.4),1); q=e.new(.86); q.color=(c[0]*.5,c[1]*.35,c[2]*.55,1)
        Lk(lw.outputs['Facing'],r.inputs[0]); Lk(r.outputs[0],em.inputs[0]); em.inputs[1].default_value=2.4; Lk(em.outputs[0],out.inputs[0]); pl.data.materials.append(m)
        for i in range(140):
            bpy.ops.mesh.primitive_ico_sphere_add(radius=random.choice([.05,.07,.12]),location=(random.uniform(-60,60),130,random.uniform(10,60)),subdivisions=1); link(bpy.context.object,STAR)
    if kind=='blocks':
        for i in range(-13,14):
            for k in range(8):
                d=random.uniform(0,.9); box(i*1.05,7-d,k*1.2+.2,.98,1.6,1.12,random.choice([w1,w1,w2]),.06)
                if random.random()<.3: box(i*1.05,6.18-d,k*1.2+random.uniform(-.1,.5),random.choice([.3,.6]),.03,.05,random.choice([ga,gb]),0)
        halo(hx,G)
    if kind=='sunset':
        box(0,20,-.5,120,80,.4,G['fl'],0); disc(4.6 if hx<0 else -4.5,75,17,13,.1,E('sun',(1,.27,.02),1.25),0)
        for y,h,col in((62,13,(.30,.035,.03)),(44,8.5,(.13,.014,.03)),(28,4.6,(.05,.006,.02))):
            m=mat('m%d'%y,col,0,.8); x=-60; pts=[(-60,-2)]
            while x<60: pts.append((x,h*random.uniform(.35,1)*.85)); x+=random.uniform(3,7)*y/45
            pts.append((60,-2)); poly(pts,y,1,m,0)
    if kind=='vault':
        for i in range(-11,12):
            for k in range(9):
                d=random.uniform(0,.12); x,z=i*1.12,k*.95+.1; box(x,5-d,z,1.05,.8,.88,random.choice([w1,w1,w2]),.05); box(x+.3,4.56-d,z,.12,.06,.26,GOLD,.02)
        for r,m,t in((2.9,G['s'],.16),(3.15,ga,.04)): tube([(hx+r*math.cos(a*math.pi/60),4.2,3.1+r*math.sin(a*math.pi/60)) for a in range(120)],t,m,True)
        for i in range(26): coin(random.uniform(-6.5,6.5),random.uniform(-3.5,3),-.21,(random.uniform(-.1,.1),0,0),random.uniform(.6,.8))
    if kind=='city':
        lit=[E('l1',(1,.55,.15),2.2),E('l2',(.35,.55,1),2)]
        for i in range(70):
            x=random.uniform(-22,22); y=random.uniform(9,24); h=random.uniform(2.5,8.5)*(1.15 if y>16 else .8); w=random.uniform(1.3,2.4); box(x,y,h/2-.4,w,w,h,random.choice([w1,w1,w2]),.03)
            n=int(w/.36)
            for r in range(int(h/.5)):
                for c in range(n):
                    if random.random()<.30: box(x-w/2+.2+c*.36,y-w/2-.012,r*.5,.17,.02,.24,random.choice(lit[:1]*2+lit[1:]),0)
        for i in range(-6,7): box(i*2.2,4,-.295,.03,34,.01,ga if i%2 else gb,0)
        disc(-hx*1.1,60,21,4.2,.1,E('moon',(.75,.82,1),1.1),0)
    if kind=='arches':
        for j in range(6):
            r=3.9+j*1.05; y=1.5+j*1.3
            pts=[(hx+(r+.8)*math.cos(a*math.pi/40),-.3+(r*.55+3.4)*0+ (r+.8)*math.sin(a*math.pi/40)) for a in range(41)]+[(hx+r*math.cos(a*math.pi/40),-.3+r*math.sin(a*math.pi/40)) for a in range(40,-1,-1)]
            poly(pts,y,1.0,w1 if j%2 else w2,.05)
            tube([(hx+(r+.02)*math.cos(a*math.pi/60),y-.03,-.3+(r+.02)*math.sin(a*math.pi/60)) for a in range(61)],.035,ga if j%2 else gb)
        disc(hx,12,3,30,.1,mat('bk',lin(PAL[G['name']][0]),0,.95),0)
def halo(hx,G):
    for r,m,t in((2.75,G['gb'],.05),(3.0,G['d'],.13),(3.25,G['ga'],.035)): tube([(hx+(.4 if hx>0 else -.4)+r*math.cos(a*math.pi/60),3.2,3.2+r*math.sin(a*math.pi/60)) for a in range(120)],t,m,True)
COIN0=[None]
def coin(x,y,z,rot=(0,0,0),k=1):
    if COIN0[0] is None:
        cyl(0,0,-50,.62,.17,mat('coin',(1,.60,.10),1,.2,(1,.42,.02),.16),.03,72); b=bpy.context.object; b.select_set(True); bpy.ops.object.modifier_apply(modifier='b')
        t=[]
        for s in(-1,1):
            bpy.ops.mesh.primitive_torus_add(major_radius=.47,minor_radius=.028,location=(0,0,-50+s*.085),major_segments=60); q=bpy.context.object; link(q,b.data.materials[0]); smooth(q); t.append(q)
        for q in t+[b]: q.select_set(True)
        bpy.context.view_layer.objects.active=b; bpy.ops.object.join(); b.select_set(False); COIN0[0]=b
    c=COIN0[0].copy(); sc.collection.objects.link(c); c.location=(x,y,z); c.rotation_euler=rot; c.scale=(k,k,k); return c
def dais(hx,y,z,G,k=1):
    cyl(hx,y,z/2-.35,2.9*k,z+.1,G['w1'],.05); cyl(hx,y,z-.30,2.92*k,.045,G['ga'],0); cyl(hx,y,z-.15,2.6*k,.3,G['w2'],.05); cyl(hx,y,z-.02,2.62*k,.03,G['gb'],0)
def spark(x,y,z,k,m):
    p=[]
    for i in range(8):
        r=1 if i%2==0 else .24; a=i*math.pi/4; p.append((r*math.cos(a)*.8,r*math.sin(a)))
    o=poly([(x+u*k,z+v*k) for u,v in p],y,.14*k+.04,m,.012); return o
