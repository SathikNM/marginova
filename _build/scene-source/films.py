# The moving cards. Usage: python films.py analyst|runner|student all 32 960x540, then join the frames into _build/films/<name>.mp4 at 24 frames a second.
from rig import *
TAU = 2 * math.pi
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def wave(t, k=1, p=0): return math.sin(TAU * (t * k + p))
def blinkat(t, *at): return max(math.exp(-((t - a) / .016) ** 2) for a in at)
def glasspanel(w, h, loc, rot, par=None, c='#EAF1FF'):
    g = grp(loc, rot, 1, par); box((w, .06, h), (0, 0, 0), pbr('panel' + c, c, .12, alpha=.62, coat=1), .05, par=g); 
    for a in ((w, .075, .035, 0, h / 2), (w, .075, .035, 0, -h / 2)): box(a[:3], (a[3], 0, a[4]), gloss('white'), .012, par=g)
    return g
def analyst():
    shot_setup('cream', focus=(.6, -.2, 2.3), cam=(0, -12.0, 4.2), look=(0, 0, 1.72), shift=-.138)
    wood = pbr('wood', '#C98A55', .38, coat=.35, wood='#A96C3C'); pale = gloss('white', .3)
    box((4.5, 1.75, .14), (.55, -.05, 1.12), wood, .06); box((4.3, 1.5, .2), (.55, .02, .98), pbr('wood2', '#B87843', .4, wood='#965C30'), .03)
    for x in (-1.4, 2.5):
        for y in (-.65, .6): cyl(.055, 1.0, (x, y, .47), gloss('white'), .02, r2=.09)
    # chair and analyst
    box((1.15, .25, 1.35), (1.0, 1.45, 1.75), cloth('blue'), .2); P = grp((1.0, .85, .72), (0, 0, -20), 1.08); k = skin('a'); shirt = cloth('#F7F9FF'); knit = cloth('#2158D9')
    T = grp((0, 0, 0), (0, 0, 0), 1, P); loft([(.0, .4, .27, 0), (.35, .4, .27, 0), (.8, .47, .28, 0), (1.05, .46, .26, .01), (1.2, .33, .2, .03), (1.3, .17, .15, .03)], knit, T)
    cyl(.14, .3, (0, .03, 1.36), k, .02, par=T); slab([(-.15, .02), (0, -.24), (.15, .02)], .02, (0, -.165, 1.25), shirt, (72, 0, 0), T, .012)
    for x in (-1, 1): slab([(0, 0), (x * .2, .1), (x * .2, .02), (x * .07, -.14)], .025, (x * .015, -.2, 1.22), shirt, (66, 0, x * 12), T, .015)
    slab([(-.045, 0), (.045, 0), (.03, -.07), (.075, -.3), (0, -.36), (-.075, -.3), (-.03, -.07)], .03, (0, -.225, 1.2), cloth('gold'), (74, 0, 0), T, .01)
    h = Head(T, (0, -.02, 1.86), 'a', '#4A2A18', 'short', glasses='ink')
    arms = [Limb([(0, 0, 0)] * 4, (.13, .13, .105, .085), knit, P) for _ in (0, 1)]; cuffs = [torus(.075, .03, (0, 0, 0), shirt, (90, 0, 0), P) for _ in (0, 1)]; hands = [hand(k, P, s, .7) for s in (1, -1)]
    # laptop, back towards us
    L = grp((.62, -.12, 1.2), (0, 0, -20), 1.0); metal = pbr('alu', '#C9D3E6', .28, metal=.75); box((1.15, .78, .045), (0, .1, .03), metal, .02, par=L); s = grp((0, -.3, .05), (-16, 0, 0), 1, L); box((1.15, .045, .74), (0, 0, .37), metal, .03, par=s); [box((.05, .02, hh), (-.08 + i * .08, -.028, .29 + hh / 2), pbr('lg', '#FFFFFF', .3, glow=1.4), .008, par=s) for i, hh in enumerate((.1, .16, .24))]
    # floating dashboards
    A = glasspanel(1.75, 1.35, (-.78, .35, 2.62), (0, 0, 14)); bars = [box((.2, .14, 1), (-.56 + i * .28, -.08, 0), gloss(('blue', 'sky', 'blue', 'sky', 'gold')[i], .2), .03, par=A) for i in range(5)]; box((.7, .03, .07), (-.42, -.05, .52), gloss('ink'), .01, par=A)
    tr = Limb([(-.6, -.2, -.1), (-.25, -.2, .1), (.1, -.2, 0), (.56, -.2, .3)], (.022,) * 4, gloss('coral'), A); dot = ball(.06, (.56, -.2, .3), gloss('coral'), A)
    B = grp((2.4, .3, 3.12), (0, 0, -16), .92); donut = grp((0, 0, 0), (0, 0, 0), 1, B)
    for a0, a1, c in ((4, 146, 'blue'), (154, 246, 'gold'), (254, 356, 'sky')): slab(ring(40, .5, a0, a1) + ring(40, .27, a0, a1)[::-1], .16, (0, 0, 0), gloss(c, .2), (90, 0, 0), donut, .025)
    # desk things
    mug = grp((-.35, -.5, 1.19), (0, 0, 20)); cyl(.13, .27, (0, 0, .14), gloss('coral'), .03, par=mug); cyl(.108, .02, (0, 0, .268), pbr('coffee', '#4A2616', .15), 0, par=mug); torus(.08, .023, (-.16, 0, .14), gloss('coral'), (90, 0, 0), mug)
    steam = [ell((.05, .05, .07), (0, 0, 0), pbr('steam', '#FFFFFF', 1, alpha=.28), None, seg=16) for _ in range(5)]
    for i in range(3): box((.62, .8, .05), (2.05, -.28, 1.215 + i * .055), pale if i != 1 else gloss('sky'), .012, (0, 0, 8 - i * 9))
    coins((2.05, -.3, 1.35), 5, .2); pot = grp((-1.32, .15, 1.19)); cyl(.2, .34, (0, 0, .17), gloss('white'), .03, r2=.26, par=pot); leaf = []
    for i in range(9):
        a = i * 40; q = grp((0, 0, .34), (0, 0, a), 1, pot); e = ell((.09, .02, .27), (.17 + (i % 2) * .05, 0, .2), pbr('leaf', '#2FA37C', .4, coat=.3), q, (0, 38 + (i % 3) * 9, 0), seg=20); leaf.append((q, i))
    lamp = grp((2.55, .42, 1.19), (0, 0, 0)); cyl(.2, .05, (0, 0, .03), gloss('ink'), .02, par=lamp); Limb([(0, 0, .04), (.16, 0, .5), (-.1, 0, .95)], (.028, .028, .028), gloss('ink'), lamp); cyl(.28, .26, (-.2, -.03, .95), gloss('gold'), .03, (0, 28, 0), lamp, r2=.1); ball(.1, (-.26, -.03, .84), pbr('bulb', '#FFF1C4', .3, glow=9), lamp)
    def up(t):
        br = wave(t) * .012; T.location.z = br; h.g.rotation_euler = (math.radians(5 + 3 * wave(t, 1, .1)), math.radians(3 * wave(t, 1, .3)), math.radians(9 * wave(t, 1, .55))); h.blink(blinkat(t, .22, .74), (.5 * wave(t, 1, .5), -.35))
        for i, x in enumerate((-1, 1)):
            ty = abs(wave(t, 5, i * .25)) * .05; w = V((x * .23, -.86, .62 + ty)); arms[i].set([(x * .4, .01, 1.06 + br), (x * .56, -.12, .78), (x * .5, -.42, .56 + ty * .3), w + V((0, .13, .01))]); cuffs[i].location = w + V((0, .12, .01)); hands[i].location = w + V((0, .05, .02)); hands[i].rotation_euler = (math.radians(-74 + ty * 260), 0, math.radians(-x * 8))
        A.location.z = 2.62 + .05 * wave(t, 1, .2); B.location.z = 3.12 + .06 * wave(t, 1, .6); donut.rotation_euler = (0, math.radians(360 * t), 0)
        hs = [(.24 + i * .105) * (1 + .24 * wave(t, 1, -.12 * i)) for i in range(5)]
        for b, q in zip(bars, hs): b.scale.z = q; b.location.z = -.55 + q / 2
        pts = [(-.56 + i * .373, -.2, -.42 + hs[j] + .12) for i, j in enumerate((0, 1, 3, 4))]; tr.set(pts); dot.location = pts[3]
        for i, e in enumerate(steam): u = (t * 2 + i / 5) % 1; e.location = (-.35 + .05 * math.sin(u * 7 + i), -.5, 1.48 + u * .6); e.scale = (.02 + .05 * math.sin(math.pi * u),) * 2 + (.03 + .06 * math.sin(math.pi * u),)
        for q, i in leaf: q.rotation_euler = (0, math.radians(3 * wave(t, 1, i / 9)), math.radians(i * 40))
    return up
def runner():
    shot_setup('mint', focus=(.7, -.2, 1.9), cam=(0, -14.3, 3.9), look=(0, 0, 2.12), key=(1, .97, .9)); STEP = 24
    R = 6.0; W = grp((.7, .3, -R + .42), (0, 0, 0)); cyl(R, 3.2, (0, 0, 0), pbr('grass', '#56C596', .8, sheen=.3, bump=.5, bscale=14), .12, (90, 0, 0), W, v=240); cyl(R + .02, 1.35, (0, -.45, 0), pbr('road', '#5B6B94', .7, bump=.25, bscale=40), .03, (90, 0, 0), W, v=240)
    for i in range(360 // 12): q = grp((0, 0, 0), (0, i * 12, 0), 1, W); box((.55, .1, .04), (0, -.45, R + .02), gloss('white'), .012, par=q)
    for y in (-1.1, .2): cyl(R + .035, .07, (0, y, 0), gloss('white'), .01, (90, 0, 0), W, v=240)
    props = []
    for i in range(360 // STEP):
        h_ = grp((0, 0, 0), (0, i * STEP, 0), 1, W); q = grp((0, 0, R), (0, 0, 0), 1, h_); props.append((q, i * STEP)); cyl(.05, .4, (0, .95, .15), pbr('trunk', '#8A5A38', .7), .01, par=q)
        for z, r_ in ((.42, .36), (.68, .28), (.92, .19)): cyl(r_, .42, (0, .95, z), pbr('pine', '#2E9E78', .55, coat=.2), .03, par=q, r2=.02)
        h_ = grp((0, 0, 0), (0, i * STEP + 12, 0), 1, W); q = grp((0, 0, R), (0, 0, 0), 1, h_); props.append((q, i * STEP + 12)); ell((.24, .2, .17), (0, 1.0, .08), pbr('bush', '#7ED9AE', .6), q, seg=20); ell((.16, .15, .13), (.22, .9, .06), pbr('bush', '#7ED9AE', .6), q, seg=20)
        cyl(.14, .3, (.35, -1.28, .14), gloss('coral'), .015, par=q, r2=.025); cyl(.105, .06, (.35, -1.28, .17), gloss('white'), .005, par=q, r2=.085); box((.3, .3, .03), (.35, -1.28, 0), gloss('coral'), .01, par=q)
    # giant stopwatch
    S = grp((1.25, 2.3, 2.75), (0, 0, -8), 1.0); cyl(1.5, .4, (0, 0, 0), gloss('blue'), .1, (90, 0, 0), S); torus(1.42, .13, (0, -.2, 0), pbr('gold2', '#F3B52E', .22, metal=.6, coat=.6), (90, 0, 0), S); cyl(1.3, .1, (0, -.18, 0), pbr('face', '#FDFEFF', .25, coat=.6), .02, (90, 0, 0), S); cyl(.16, .35, (0, 0, 1.68), gloss('gold'), .04, par=S); cyl(.26, .2, (0, 0, 1.92), gloss('gold'), .05, par=S)
    for i in range(12): q = grp((0, -.25, 0), (0, i * 30, 0), 1, S); box((.07, .04, .24 if i % 3 == 0 else .13), (0, 0, 1.12), gloss('ink' if i % 3 == 0 else 'sky'), .01, par=q)
    sec = grp((0, -.3, 0), (0, 0, 0), 1, S); box((.07, .04, 1.15), (0, 0, .42), gloss('coral'), .02, par=sec); cyl(.12, .09, (0, -.31, 0), gloss('coral'), .02, (90, 0, 0), S)
    # runner
    P = grp((.75, -.15, .5), (0, 0, 62), 1.08); k = skin('b'); shirt = cloth('#F7F9FF'); trou = cloth('#233E8B'); vest = cloth('#2158D9'); shoe = gloss('coral')
    B = grp((0, 0, .98), (0, 0, 0), 1, P); loft([(-.1, .27, .2, 0), (.1, .3, .21, 0), (.45, .37, .23, 0), (.68, .38, .22, 0), (.82, .26, .17, .02), (.9, .14, .13, .02)], vest, B); loft([(-.2, .24, .19, 0), (-.08, .29, .215, 0), (.03, .28, .21, 0)], trou, B)
    cyl(.115, .26, (0, .02, .96), k, .02, par=B)
    for x in (-1, 1): slab([(0, 0), (x * .17, .09), (x * .17, .01), (x * .06, -.12)], .025, (x * .015, -.165, .84), shirt, (66, 0, x * 12), B, .014)
    tie = Limb([(0, 0, 0)] * 4, (.045, .055, .06, .035), cloth('gold'), B); H = Head(B, (0, -.03, 1.38), 'b', '#1D1512', 'curly', iris='#3A2213')
    legs = [Limb([(0, 0, 0)] * 4, (.15, .125, .1, .085), trou, P) for _ in (0, 1)]; feet = [grp((0, 0, 0), (0, 0, 0), 1, P) for _ in (0, 1)]
    for f in feet: ell((.095, .19, .085), (0, -.07, .0), shoe, f, seg=28); box((.17, .36, .05), (0, -.07, -.065), gloss('white'), .022, par=f); ell((.075, .075, .07), (0, .03, .06), shirt, f, seg=16)
    arms = [Limb([(0, 0, 0)] * 4, (.115, .1, .085, .07), shirt, B) for _ in (0, 1)]; hands = [hand(k, B, s, .95) for s in (1, -1)]
    F = grp((0, 0, 0), (0, 0, 0), 1, None); cyl(.028, 1.75, (0, 0, .5), pbr('pole', '#E8EDF8', .25, metal=.5), .01, par=F); ball(.055, (0, 0, 1.4), gloss('gold'), F); NX, NZ = 28, 20; me = bpy.data.meshes.new('flag'); me.from_pydata([(0, 0, 0)] * ((NX + 1) * (NZ + 1)), [], [(a * (NZ + 1) + b, (a + 1) * (NZ + 1) + b, (a + 1) * (NZ + 1) + b + 1, a * (NZ + 1) + b + 1) for a in range(NX) for b in range(NZ)]); FL = bpy.data.objects.new('flag', me); bpy.context.collection.objects.link(FL); FL.parent = F; me.materials.append(cloth('#FFFFFF')); me.materials.append(cloth('#1B2A57'))
    for p in me.polygons: a, b = p.index // NZ, p.index % NZ; p.material_index = (a // 4 + b // 4) % 2; p.use_smooth = True
    d = FL.modifiers.new('t', 'SOLIDIFY'); d.thickness = .015
    conf = [(box((.09, .02, .06), (0, 0, 0), gloss(('gold', 'coral', 'blue', 'white')[i % 4]), .005), random.Random(i).random(), random.Random(i + 50).random(), random.Random(i + 99).random()) for i in range(26)]
    def up(t):
        W.rotation_euler = (0, math.radians(-STEP * t), 0)
        for q, a in props: an_ = abs((a - STEP * t + 180) % 360 - 180); z = ease((21.5 - an_) / 5); q.scale = (z, z, z); q.hide_render = z < .02
        sec.rotation_euler = (0, math.radians(360 * t), 0); S.location.z = 2.75 + .03 * wave(t); n = 2
        bob = abs(math.sin(TAU * n * t + .5)) * .13; B.location.z = .98 + bob; B.rotation_euler = (math.radians(13), 0, math.radians(7 * wave(t, n))); H.g.rotation_euler = (math.radians(-9 + 3 * wave(t, 2 * n)), 0, math.radians(-30 - 5 * wave(t, n))); H.blink(blinkat(t, .4), (-.3, .1))
        for i, x in enumerate((-1, 1)):
            ph = TAU * (n * t + i * .5); th = math.radians(8 + 46 * math.sin(ph)); kn = math.radians(18 + 78 * max(0, math.cos(ph - .35)) ** 1.0) if True else 0; hip = V((x * .14, 0, .86 + bob)); d = lambda a: V((0, -math.sin(a), -math.cos(a))); knee = hip + d(th) * .44; an = knee + d(th - kn) * .42
            legs[i].set([hip, hip.lerp(knee, .55), knee.lerp(an, .12), an]); feet[i].location = an + V((0, 0, -.06)); feet[i].rotation_euler = (min(.35, -(th - kn) * .8 - .1), 0, 0)
        # pumping arm (left) and flag arm (right)
        s = math.sin(TAU * n * t); sh = V((.38, 0, .7)); a = math.radians(-10 - 45 * s); el = sh + V((.13, -math.sin(a) * .34, -math.cos(a) * .34)); wr = el + V((-.1, -math.cos(a) * .3, .12 + .1 * max(0, -s))); arms[1].set([sh, sh.lerp(el, .6), el, wr]); hands[1].location = wr; hands[1].rotation_euler = (math.radians(-120), 0, 0)
        sh = V((-.38, 0, .72)); el = sh + V((-.2, -.05, .24)); wr = sh + V((-.2, -.08, .6 + .02 * s)); arms[0].set([sh, sh.lerp(el, .6), el, wr]); hands[0].location = wr; hands[0].rotation_euler = (math.radians(180), 0, 0)
        tie.set([(0, -.2, .8), (.02, -.27, .62), (.1 + .03 * s, -.27, .48), (.24, -.2 + .04 * wave(t, 2 * n), .42 + .05 * wave(t, 2 * n, .2))])
        bpy.context.view_layer.update(); F.location = B.matrix_world @ (wr + V((0, 0, .1))); F.rotation_euler = (0, math.radians(8 + 3 * s), 0)
        for a in range(NX + 1):
            i = a / 4
            for b in range(NZ + 1): me.vertices[a * (NZ + 1) + b].co = (-.02 - i * .165, .17 * (i / 7) ** .7 * math.sin(TAU * 2 * t - i * .85), .52 + b * .0415 - .01 * i + .035 * (i / 7) * math.sin(TAU * 2 * t - i * .85 - .6))
        me.update()
        for o, a, b, c in conf: u = (a + t) % 1; o.location = (3.6 - u * 5.4, 1.2 - b * 2.2, .9 + c * 2.9 + .25 * math.sin(TAU * (t + a))); o.rotation_euler = (TAU * (t + a), TAU * (2 * t + b), c * 6); z = min(1, 6 * u, 6 * (1 - u)); o.scale = (z, z, z)
    return up
def student():
    shot_setup('ice', focus=(.9, -.3, 2.1), cam=(0, -12.5, 4.0), look=(0, 0, 1.85)); k = skin('c')
    page = pbr('page', '#FFF6E0', .8, bump=.5, bscale=30)
    for i, (c, w, a, h) in enumerate((('blue', 2.5, 5, .4), ('gold', 2.25, -7, .36), ('coral', 2.35, 4, .34))):
        z = (0, .41, .78)[i]; g = grp((1.0, .1, z), (0, 0, a)); 
        for zz in (.03, h - .03): box((w, 1.65, .06), (0, 0, zz), gloss(c, .35), .025, par=g)
        box((.09, 1.65, h), (-w / 2 + .03, 0, h / 2), gloss(c, .35), .03, par=g); box((w - .16, 1.52, h - .1), (.02, 0, h / 2), page, .01, par=g)
    P = grp((1.05, .2, 1.13), (0, 0, -10), 1.1); hood = cloth('#F0AE1B'); jean = cloth('#2B4FA8'); T = grp((0, 0, 0), (0, 0, 0), 1, P)
    loft([(.0, .37, .28, 0), (.2, .41, .3, 0), (.55, .41, .28, 0), (.82, .42, .25, .01), (.98, .28, .19, .03), (1.05, .17, .15, .03)], hood, T); torus(.2, .085, (0, .05, 1.0), hood, (14, 0, 0), T); cyl(.12, .25, (0, .02, 1.08), k, .02, par=T)
    for x in (-1, 1): Limb([(x * .07, -.22, .96), (x * .09, -.29, .84), (x * .08, -.3, .7)], (.013,) * 3, gloss('white'), T); 
    H = Head(T, (0, -.03, 1.5), 'c', '#6B3A20', 'long', iris='#2E6E8E'); capm = pbr('cap', '#1E3A8A', .55, sheen=.4); cap = grp((0, .05, .42), (-7, 4, 0), .9, H.g); cyl(.4, .26, (0, 0, .02), capm, .03, r2=.36, par=cap); box((1.05, 1.05, .055), (0, 0, .17), capm, .02, (0, 0, 40), cap); cyl(.045, .04, (0, 0, .21), gloss('gold'), .01, par=cap); tas = Limb([(0, 0, .21)] * 4, (.013, .013, .013, .013), gloss('gold'), cap); tb = cyl(.045, .2, (0, 0, 0), gloss('gold'), .01, r2=.02, par=cap)
    for x in (-1, 1): cyl(.115, .08, (x * .5, .02, -.02), gloss('white'), .03, (0, 90, 0), H.g); torus(.085, .035, (x * .47, .02, -.02), gloss('blue'), (0, 90, 0), H.g)
    legs = [Limb([(0, 0, 0)] * 4, (.17, .15, .12, .1), jean, P) for _ in (0, 1)]; feet = [grp((0, 0, 0), (0, 0, 0), 1, P) for _ in (0, 1)]
    for f in feet: ell((.105, .2, .095), (0, -.09, 0), gloss('white'), f, seg=28); box((.19, .38, .05), (0, -.08, -.075), gloss('blue'), .022, par=f); box((.12, .06, .02), (0, -.12, .085), gloss('blue'), .01, (18, 0, 0), f)
    L = grp((0, -.62, .3), (0, 0, 0), .92, P); metal = pbr('alu', '#C9D3E6', .28, metal=.75); box((1.0, .68, .045), (0, .06, 0), metal, .02, par=L); q = grp((0, -.28, .02), (-20, 0, 0), 1, L); box((1.0, .045, .64), (0, 0, .32), metal, .03, par=q); slab([(-.05, -.07), (.08, 0), (-.05, .07)], .02, (0, -.035, .34), pbr('lg', '#FFFFFF', .3, glow=1.4), par=q, bev=.012)
    arms = [Limb([(0, 0, 0)] * 4, (.13, .12, .1, .085), hood, P) for _ in (0, 1)]; hands = [hand(k, P, s, .7) for s in (1, -1)]
    # robot tutor
    B = grp((-.95, -.35, 2.0), (0, 0, 16), .98); wh = gloss('white', .18); bl = gloss('blue', .22); w = dict(par=B)
    box((.98, .82, .74), (0, 0, .62), wh, .27, seg=8, **w); box((.78, .1, .5), (0, -.39, .62), pbr('visor', '#0F1B45', .08, coat=1), .16, seg=8, **w); eyes = [cyl(.075, .04, (x * .19, -.45, .66), pbr('eye', '#6FE3FF', .3, glow=3.2), .01, (90, 0, 0), **w) for x in (-1, 1)]; Limb([(-.1, -.455, .5), (0, -.465, .465), (.1, -.455, .5)], (.017, .02, .017), pbr('eye', '#6FE3FF', .3, glow=3.2), B)
    for x in (-1, 1): cyl(.14, .12, (x * .52, 0, .62), bl, .04, (0, 90, 0), **w)
    cyl(.025, .25, (0, 0, 1.08), wh, .005, **w); tip = ball(.075, (0, 0, 1.24), pbr('tip', '#FFC43D', .3, glow=2), B); cyl(.13, .14, (0, 0, .2), gloss('sky'), .03, **w); loft([(-.5, .1, .1, 0), (-.4, .25, .22, 0), (-.12, .36, .3, 0), (.08, .32, .27, 0), (.15, .2, .18, 0)], wh, B); cyl(.11, .05, (0, -.29, -.1), pbr('core', '#6FE3FF', .3, glow=2.4), .01, (90, 0, 0), **w); torus(.12, .025, (0, -.3, -.1), bl, (90, 0, 0), B)
    ra = [Limb([(0, 0, 0)] * 3, (.075, .065, .06), bl, B) for _ in (0, 1)]; rh = [ell((.11, .1, .11), (0, 0, 0), wh, B, seg=24) for _ in (0, 1)]; halo = torus(.2, .025, (0, 0, -.62), pbr('jet', '#6FE3FF', .3, glow=3), par=B)
    # what they learn, drifting around
    it = []; g = grp(); cyl(.32, .12, (0, 0, 0), gloss('coral', .2), .04, (90, 0, 0), g); slab([(-.09, -.14), (.15, 0), (-.09, .14)], .06, (0, -.08, 0), gloss('white'), par=g, bev=.02); it.append((g, (2.65, .1, 2.95), 0))
    g = grp(); [box((.15, .15, h), (-.2 + i * .2, 0, h / 2 - .25), gloss(c, .2), .03, par=g) for i, (h, c) in enumerate(((.26, 'blue'), (.42, 'sky'), (.62, 'gold')))]; it.append((g, (-.12, .9, 3.5), .35)); g = grp(); coin((0, 0, 0), (90, 0, 0), .27, g); it.append((g, (2.75, -.3, 1.75), .6))
    g = grp(); ell((.2, .2, .22), (0, 0, .06), pbr('lb', '#FFD75A', .15, glow=1.3), g); cyl(.1, .14, (0, 0, -.2), pbr('alu2', '#B8C4DC', .3, metal=.7), .02, par=g); it.append((g, (2.25, .9, 3.62), .8))
    def up(t):
        br = wave(t) * .012; T.location.z = br; H.g.rotation_euler = (math.radians(3 + 3 * wave(t, 2)), math.radians(4 * wave(t, 1, .2)), math.radians(-14 + 10 * wave(t, 1, .4))); H.blink(blinkat(t, .3, .8), (-.4 + .4 * wave(t, 1, .4), 0)); sw = .05 * wave(t, 1, .1)
        for (l, x, j, y) in H.locks: l.set([(x * .38, y, .2), (x * .47, y + .02, -.1), (x * (.47 - j * .015) + sw * .5, y, -.4), (x * (.38 - j * .02) + sw, y - .08, -.66)])
        tas.set([(0, 0, .21), (.25, -.24, .215), (.42, -.4, .12), (.43 + sw, -.41, -.08)]); tb.location = (.43 + sw * 1.3, -.41, -.17)
        for i, x in enumerate((-1, 1)):
            s = .16 * wave(t, 1, i * .5); hip = V((x * .19, -.05, .12)); kn = V((x * .27, -.86, .1)); an = V((x * .27, -.98 - s, -.5)); legs[i].set([hip, hip.lerp(kn, .55), kn, an]); feet[i].location = an + V((0, -.03, -.08)); feet[i].rotation_euler = (-s * 1.2 - .05, 0, 0)
            ty = abs(wave(t, 4, i * .25)) * .04; wr = V((x * .26, -.6, .42 + ty)); arms[i].set([(x * .37, .01, .82 + br), (x * .54, -.1, .55), (x * .5, -.36, .4), wr + V((0, .1, 0))]); hands[i].location = wr + V((0, .02, .01)); hands[i].rotation_euler = (math.radians(-78), 0, math.radians(-x * 10))
        B.location.z = 2.0 + .09 * wave(t, 1, .3); B.rotation_euler = (0, math.radians(4 * wave(t, 1, .1)), math.radians(16 + 6 * wave(t, 1, .5))); wv = math.radians(18 * wave(t, 3)); ra[0].set([(-.34, 0, 0), (-.58, -.05, .08), (-.62 - math.sin(wv) * .4, -.12, .45)]); rh[0].location = (-.62 - math.sin(wv) * .45, -.12, .52); ra[1].set([(.34, 0, 0), (.52, -.12, -.15), (.66, -.32, -.08 + .03 * wave(t, 2))]); rh[1].location = (.7, -.36, -.07 + .03 * wave(t, 2))
        bl_ = max(.1, 1 - blinkat(t, .15, .6)); [setattr(e, 'scale', (1, bl_, 1)) for e in eyes]; halo.location.z = -.62 - .04 * wave(t, 4); halo.scale = (1 + .12 * wave(t, 4),) * 2 + (1,)
        for g, p, ph in it: g.location = (p[0], p[1], p[2] + .12 * wave(t, 1, ph)); g.rotation_euler = (0, math.radians(8 * wave(t, 1, ph + .2)), math.radians(28 * wave(t, 1, ph)))
    return up
FILMS = dict(analyst=(analyst, 96), runner=(runner, 60), student=(student, 96))
if __name__ == '__main__':
    import time, os
    n = sys.argv[1]; f, N = FILMS[n]; lib.SPP = int(sys.argv[3]); lib.RES = tuple(map(int, sys.argv[4].split('x'))); up = f(); sc = bpy.context.scene; fr = range(N) if sys.argv[2] == 'all' else [int(x) for x in sys.argv[2].split(',')]; os.makedirs(f'/tmp/films/{n}', exist_ok=True)
    for i in fr:
        p = f'/tmp/films/{n}/{i:03d}.png'
        if sys.argv[2] == 'all' and os.path.exists(p): continue
        t0 = time.time(); up(i / N); shoot(p); print('OK', n, i, round(time.time() - t0, 1), flush=True)
