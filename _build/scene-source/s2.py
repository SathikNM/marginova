from lib import *
S = {}
def scene(name, bg='ice', **k):
    def d(f): S[name] = (f, bg, k); return f
    return d
R = random.Random(4)
@scene('read', 'cream')
def _():
    paper((-.3, .3, .1), (-8, 0, -6), 1.25, kind='table'); glass((.95, -.9, 1.75), (0, 0, 6), .92)
@scene('grid', 'ice')
def _():
    g = grp((.1, .3, 2.0), (48, 0, -14), .92); grid((0, 0, 0), par=g, cols=5, rows=5, hot=(3, 2)); ball(.16, (1.0, 0, .75), 'white', g); box((5.2, 5.2, .14), (0, 0, -.08), 'sky', .06, par=g)
@scene('gridbot', 'white')
def _():
    g = grp((-.9, .4, 1.25), (58, 0, -10), .74); grid((0, .6, 0), par=g, cols=5, rows=4, hot=(3, 1)); box((5.2, 4.2, .14), (0, .6, -.08), 'sky', .06, par=g); robot((1.75, -.3, 0), (0, 0, 22), .92, wave=True)
@scene('calendar', 'gold')
def _():
    g = grp((.1, .2, 0), (-8, 0, -10), 1.05); box((3.7, .3, 3.1), (0, 0, 1.6), 'white', .12, par=g); box((3.7, .34, .75), (0, 0, 2.85), 'blue', .1, par=g)
    for x in (-1.1, 1.1): torus(.2, .06, (x, -.02, 3.25), 'grey', (0, 90, 0), g)
    for r_ in range(3):
        for c in range(4): box((.62, .12, .5), (-1.17 + c * .78, -.17, 2.05 - r_ * .66), 'gold' if (r_, c) == (1, 2) else 'ice', .05, par=g)
    coins((2.35, -.7, 0), 6, .4); coins((1.65, -1.4, 0), 3, .4, seed=3)
@scene('threeroads', 'mint')
def _():
    for pts, c in (([(-2.6, -1.2, .1), (-1, -.9, .2), (.6, -.3, 1.3), (2.0, .6, 3.0)], 'gold'), ([(-2.6, -1.5, .1), (-.8, -1.4, .15), (.8, -1.3, .75), (2.1, -1.0, 1.35)], 'blue'), ([(-2.6, -1.8, .1), (-.8, -2.0, .1), (1.0, -2.1, .1), (1.9, -2.2, .1)], 'sky')):
        tube(pts, .17, c); p, q = Vector(pts[-2]), Vector(pts[-1]); d = (q - p).normalized(); o = cyl(.42, .75, q + d * .25, c, .03, r2=.02); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    person((-2.5, -1.5, .12), 'white', .85, skin='cream')
@scene('runway', 'sky')
def _():
    box((2.3, 9, .06), (.4, 1.5, .03), 'grey', .02)
    for i in range(6): box((.16, .85, .04), (.4, -2.4 + i * 1.45, .08), 'white', .01)
    for s in (-1, 1):
        for i in range(6): ball(.1, (.4 + s * 1.25, -2.4 + i * 1.3, .1), 'gold')
    g = grp((.4, -.4, 2.1), (14, -8, 180 - 24), .95); cyl(.42, 3.1, (0, 0, 0), 'white', .2, (90, 0, 0), g); ball(.42, (0, 1.5, 0), 'white', g, (1, 1.5, 1)); cyl(.42, 1.1, (0, -2.0, .08), 'white', .02, (90, 0, 0), g, r2=.12)
    slab([(0, .55), (2.4, -.45), (2.4, -.95), (0, -.55), (-2.4, -.95), (-2.4, -.45)], .1, (0, .1, -.12), 'blue', (0, 0, 0), g); slab([(0, .3), (.95, -.15), (.95, -.42), (0, -.25), (-.95, -.42), (-.95, -.15)], .08, (0, -2.2, .15), 'blue', (0, 0, 0), g)
    slab([(0, 0), (.75, 0), (.95, .95), (.6, .95)], .1, (0, -1.75, .3), 'gold', (90, 0, -90), g)
    for s in (-1, 1): cyl(.17, .6, (s * 1.0, .35, -.32), 'gold', .05, (90, 0, 0), g)
    ball(.3, (0, 1.75, .17), 'ink', g, (1, 1.1, .7))
@scene('magnet', 'white')
def _():
    g = grp((-1.0, 0, 2.0), (0, 0, 0), 1.0)
    out = [(1.25 * math.cos(math.radians(a)), 1.25 * math.sin(math.radians(a))) for a in range(90, 271, 6)]; inn = [(.55 * math.cos(math.radians(a)), .55 * math.sin(math.radians(a))) for a in range(270, 89, -6)]
    slab([(.7, 1.25)] + out + [(.7, -1.25), (.7, -.55)] + inn + [(.7, .55)], .6, (0, 0, 0), 'blue', par=g)
    for z in (.9, -.9): box((.55, .72, .72), (.98, 0, z), 'white', .04, par=g)
    for i, (x, z) in enumerate([(1.0, 3.1), (1.0, .95), (1.75, 2.35), (1.6, 1.5), (2.5, 2.8), (2.4, 1.1)]): person((x, -.1, z - .55), 'gold' if i % 2 else 'sky', .55, (0, -14, 0))

@scene('table', 'cream')
def _():
    cyl(2.3, .2, (.2, .2, 1.35), 'white', .06); cyl(.3, 1.3, (.2, .2, .65), 'sky', .05); cyl(1.0, .12, (.2, .2, .06), 'sky', .04)
    for a, c in ((25, 'blue'), (65, 'sky'), (115, 'gold'), (155, 'blue')): person((.2 + 2.75 * math.cos(math.radians(a)), .2 + 2.1 * math.sin(math.radians(a)), .75), c, 1.0, skin='cream')
    g = grp((.2, -.35, 1.46), (-78, 0, 0), .72); paper((0, 0, -1.4), par=g, kind='bars')
    for x in (-1.5, 1.8): box((.55, .75, .03), (x, .05, 1.47), 'ice', .01, (0, 0, 14 * x))
@scene('scale', 'sky')
def _():
    cyl(.9, .2, (.1, 0, .1), 'white', .06); cyl(.11, 3.1, (.1, 0, 1.6), 'white', .03); ball(.22, (.1, 0, 3.25), 'gold'); g = grp((.1, 0, 3.05), (0, 9, 0)); cyl(.09, 4.0, (0, 0, 0), 'blue', .03, (0, 90, 0), g)
    for s, zz, h in ((-1, 3.36, 1.75), (1, 2.74, 1.15)):
        x = .1 + s * 1.95
        for k in (-1, 1): tube([(x, 0, zz), (x + k * .8, 0, h)], .025, 'grey', smooth=False)
        cyl(.55, .16, (x, 0, h), 'blue', .05, r2=.92)
    coins((2.05, 0, 1.22), 6, .38); box((.6, .6, .6), (-1.85, 0, 2.13), 'coral', .08, (0, 0, 20))
@scene('target', 'gold')
def _():
    g = grp((.2, .3, 1.9), (0, 0, -20), .98)
    for r_, c, y in ((1.75, 'blue', 0), (1.35, 'white', -.05), (.95, 'blue', -.1), (.55, 'white', -.15), (.25, 'coral', -.2)): cyl(r_, .3, (0, y, 0), c, .03, (90, 0, 0), g)
    a0, a1 = Vector((.1, .1, 1.9)), Vector((-1.75, -1.7, 3.0)); d = grp(tuple(a0)); d.rotation_euler = (a1 - a0).to_track_quat('Z', 'Y').to_euler(); cyl(.07, 2.2, (0, 0, 1.1), 'ink', .02, par=d); cyl(.02, .3, (0, 0, .05), 'grey', .005, r2=.12, par=d)
    for a in (0, 90, 45): box((.85 if a != 45 else .1, .05 if a != 45 else .1, .7), (0, 0, 2.15), 'gold', .02, (0, 0, a), d)
    cyl(.1, 1.0, (.1, .4, .3), 'white', .02)
@scene('stack', 'ice')
def _():
    for i in range(24): box((1.75, 2.0, .11), (-1.05 + R.uniform(-.1, .1), .3, .07 + i * .125), ('white', 'pale', 'ice')[i % 3], .02, (0, 0, R.uniform(-9, 9)))
    for i in range(3): box((1.75, 2.0, .11), (1.75, -.2, .07 + i * .125), 'white', .02, (0, 0, 3 - i * 2))
    g = grp((1.75, -.2, .45), (0, 0, 0)); 
    for i, h in enumerate((.35, .6, .95)): box((.34, .34, h), (-.48 + i * .48, 0, h / 2), ('blue', 'sky', 'gold')[i], .04, par=g)
@scene('people', 'mint')
def _():
    for i, (x, y) in enumerate([(-1.6, 0), (-.7, .75), (.2, 0), (-1.2, -1.15), (-.2, -1.2)]): person((x, y, 0), ('blue', 'sky', 'blue', 'sky', 'blue')[i], 1.15, skin='cream')
    person((2.1, -.7, .16), 'gold', 1.3, skin='cream'); cyl(.8, .16, (2.1, -.7, .08), 'white', .05)
@scene('tagbox', 'coral')
def _():
    for x, y, z, s in ((-1.1, .3, 0, 1.45), (.45, .6, 0, 1.45), (-.4, .5, 1.45, 1.3)): box((s, s, s), (x, y, z + s / 2), 'cream', .06, (0, 0, 6)); box((.24, s + .03, s + .03), (x, y, z + s / 2), 'gold', .02, (0, 0, 6))
    g = grp((1.75, -.8, 1.35), (0, 18, -8), 1.0); slab([(-.75, -1.15), (.75, -1.15), (.75, .65), (.3, 1.2), (-.3, 1.2), (-.75, .65)], .16, (0, 0, 0), 'blue', par=g, holes=[[(p[0], p[1] + .75) for p in ring(24, .15)][::-1]]); text('%', 1.15, (0, -.14, -.35), 'white', par=g); tube([(0, -.05, .75), (.1, -.4, 1.35), (-.4, -.1, 1.9)], .035, 'gold', g)
@scene('bubbles', 'ice')
def _():
    person((-1.35, 0, 0), 'blue', 1.25, skin='cream'); person((1.75, 0, 0), 'gold', 1.25, skin='cream'); bubble((-.5, .2, 3.2), 1.9, 1.0, 'white', -1)
    text('?', .85, (-.5, -.05, 3.2), 'blue'); bubble((1.5, -.3, 2.75), 1.5, .85, 'blue', 1); 
    for i, h in enumerate((.2, .34, .5)): box((.17, .1, h), (1.2 + i * .3, -.5, 2.5 + h / 2), 'gold' if i == 2 else 'white', .02)
@scene('database', 'sky')
def _():
    for i, c in enumerate(('blue', 'white', 'blue')): cyl(1.3, .8, (-.5, .3, .45 + i * .95), c, .12); 
    for i in range(3): ball(.08, (.0, -1.0, .45 + i * .95), 'gold'); ball(.08, (.28, -.95, .45 + i * .95), 'mint')
    glass((1.2, -1.2, 1.75), (0, 0, 10), .85)
@scene('snake', 'gold')
def _():
    for i, h in enumerate((1.0, 1.6, 2.3)): box((.75, .75, h), (-1.0 + i * 1.15, .2, h / 2), ('sky', 'white', 'sky')[i], .07)
    tube([(-2.2, -1.1, .22), (-1.2, -1.0, .22), (-.3, -.75, .3), (.4, -.6, .9), (.9, -.25, 1.5), (1.35, .75, 2.0), (.9, 1.05, 2.5), (.35, .2, 2.95), (.3, -.5, 3.05)], .22, 'blue')
    g = grp((.3, -.85, 3.05), (0, 0, 0)); ball(.36, (0, 0, 0), 'blue', g, (1, 1.3, .8))
    for s in (-1, 1): ball(.1, (s * .2, -.27, .2), 'white', g); ball(.05, (s * .21, -.35, .22), 'ink', g)
    tube([(0, -.4, -.05), (0, -.75, -.08)], .03, 'coral', g)
@scene('gauges', 'white')
def _():
    g = grp((.2, .3, 1.7), (-10, 0, -8)); box((4.7, .35, 2.9), (0, .1, 0), 'white', .25, par=g)
    for x, z, r_, a, c in ((-1.15, .15, .95, 40, 'blue'), (1.05, .5, .62, -30, 'gold'), ):
        cyl(r_, .16, (x, -.12, z), 'pale', .03, (90, 0, 0), g); torus(r_, .08, (x, -.2, z), c, (90, 0, 0), g); q = grp((x, -.24, z), (0, a, 0), 1, g); box((.09, .06, r_ * .75), (0, 0, r_ * .33), 'coral', .02, par=q); cyl(.13, .12, (x, -.24, z), 'ink', .03, (90, 0, 0), g)
    for i, h in enumerate((.25, .45, .35, .65)): box((.26, .14, h), (.5 + i * .37, -.14, -1.1 + h / 2), 'gold' if i == 3 else 'sky', .03, par=g)
@scene('tower', 'cream')
def _():
    slab([(-.95, 0), (.95, 0), (.95, 2.1), (-.95, 2.1)], 1.5, (-.75, .3, .1), 'blue')
    for r_ in range(3):
        for c in range(3): box((.32, .1, .36), (-1.27 + c * .52, -.52, .55 + r_ * .6), 'gold' if (r_ + c) % 3 == 1 else 'ice', .03)
    slab([(-1.2, 0), (1.2, 0), (0, .85)], 1.7, (-.75, .3, 2.25), 'sky'); g = grp((1.65, -.8, 1.6), (0, 14, -6), .95); slab([(-.75, -1.15), (.75, -1.15), (.75, .65), (.3, 1.2), (-.3, 1.2), (-.75, .65)], .16, (0, 0, 0), 'gold', par=g, holes=[[(p[0], p[1] + .75) for p in ring(24, .15)][::-1]]); text('?', 1.25, (0, -.14, -.3), 'white', par=g)
@scene('plant', 'mint')
def _():
    cyl(.75, 1.15, (.1, 0, .6), 'blue', .08, r2=1.02); torus(1.0, .12, (.1, 0, 1.15), 'sky'); cyl(.92, .1, (.1, 0, 1.13), 'ink', .02); tube([(.1, 0, 1.1), (.15, 0, 1.9), (.05, 0, 2.7), (.1, 0, 3.3)], .09, 'mint')
    for x, z, a, s in ((.75, 2.0, 35, 1), (-.6, 2.35, -35, 1), (.65, 2.85, 40, .8)): ball(.5 * s, (x, 0, z), 'mint', sc=(1, .25, .45)).rotation_euler = (0, math.radians(-a), 0)
    coin((.1, -.05, 3.55), (90, 0, 0), .55); coins((1.75, -.8, 0), 5, .38); coins((2.5, -.4, 0), 3, .38, seed=5)
@scene('rocket', 'sky')
def _():
    g = grp((.4, 0, 1.75), (0, 20, 0), 1.0); prof = [(0, 1.9), (.28, 1.55), (.52, 1.0), (.62, .35), (.58, -.3), (.42, -.85)]
    me = bpy.data.meshes.new('r'); n = 48; me.from_pydata([(r_ * math.cos(2 * math.pi * j / n), r_ * math.sin(2 * math.pi * j / n), z) for r_, z in prof for j in range(n)], [], [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(len(prof) - 1) for j in range(n)]); o = bpy.data.objects.new('r', me); bpy.context.collection.objects.link(o); fin(o, 'white'); sb = o.modifiers.new('s', 'SUBSURF'); sb.render_levels = 2; o.parent = g
    ball(.3, (0, -.42, .55), 'blue', g, (1, .7, 1)); torus(.31, .07, (0, -.55, .55), 'gold', (90, 0, 0), g); cyl(.36, .25, (0, 0, -.95), 'ink', .04, par=g)
    for s in (-1, 1): slab([(0, .3), (s * .75, -.55), (s * .75, -1.0), (0, -.6)], .14, (s * .45, 0, -.1), 'blue', par=g)
    ball(.33, (0, 0, -1.45), 'gold', g, (.9, .9, 1.7), glow=.6)
    for x, y, r_ in ((-.9, 0, .5), (-.3, -.3, .6), (-1.5, .1, .4), (.4, 0, .45), (-.8, -.6, .4), (1.0, .1, .3)): ball(r_, (x - .1, y, r_ * .7), 'white')
@scene('puzzle', 'ice')
def _():
    def pc(tab):
        p = [(-1, -1), (1, -1)]
        if tab: p += [(1, -.3)] + [(1.2 + .38 * math.cos(math.radians(a)), .38 * math.sin(math.radians(a))) for a in range(-128, 129, 16)] + [(1, .3)]
        p += [(1, 1), (-1, 1)]
        if not tab: p += [(-1, .3)] + [(-.8 + .41 * math.cos(math.radians(a)), .41 * math.sin(math.radians(a))) for a in range(128, -129, -16)] + [(-1, -.3)]
        return p
    slab(pc(True), .5, (-1.3, 0, 1.5), 'blue', (90, 6, 0)); slab(pc(False), .5, (1.65, 0, 1.75), 'gold', (90, -8, 0))
@scene('cart', 'coral')
def _():
    g = grp((.1, 0, .2), (0, 0, -14), 1.0); slab([(-1.3, 2.1), (1.5, 2.1), (1.15, .85), (-1.0, .85)], 1.5, (0, 0, 0), 'blue', par=g); tube([(-1.25, 0, 2.05), (-1.75, 0, 2.55), (-2.35, 0, 2.6)], .1, 'white', g)
    for x in (-.8, 1.0):
        for y in (-.6, .6): torus(.2, .1, (x, y, .3), 'ink', (90, 0, 0), g)
    tube([(-.95, -.6, .85), (-.95, -.6, .55), (1.1, -.6, .55)], .07, 'white', g)
    for x, s, c in ((-.65, 1.0, 'cream'), (.55, 1.2, 'gold')): box((s, 1.0, s), (x, 0, 2.1 + s / 2), c, .06, (0, 0, 8), g)
    box((.2, 1.05, 1.03), (-.65, 0, 2.6), 'coral', .02, (0, 0, 8), g)
@scene('toolbox', 'gold')
def _():
    box((3.5, 1.5, 1.3), (.1, 0, .7), 'blue', .12); box((3.6, 1.6, .22), (.1, 0, 1.38), 'sky', .06); tube([(-.6, 0, 1.4), (-.6, 0, 2.05), (.8, 0, 2.05), (.8, 0, 1.4)], .1, 'white', smooth=False); box((.5, .12, .4), (.1, -.8, 1.2), 'gold', .05)
    paper((-1.05, .35, 1.0), (0, -10, 0), .72, kind='bars'); 
    g = grp((1.35, .3, 2.15), (0, 16, 0), .9); cyl(.11, 1.5, (0, 0, 0), 'gold', .03, par=g); torus(.32, .12, (0, 0, .95), 'gold', (90, 0, 0), g)
    coins((2.2, -1.2, 0), 4, .36)
@scene('briefcase', 'sky')
def _():
    g = grp((.3, 0, .05), (0, 0, -12), 1.12); box((3.1, 1.0, 2.1), (0, 0, 1.05), 'blue', .18, par=g); box((3.16, 1.06, .16), (0, 0, 1.3), 'sky', .04, par=g); box((.55, .2, .5), (0, -.52, 1.25), 'gold', .06, par=g); tube([(-.6, 0, 2.1), (-.6, 0, 2.6), (.6, 0, 2.6), (.6, 0, 2.1)], .11, 'ink', g, smooth=False)
    g = grp((1.9, -1.2, .55), (0, 0, -10), .55); cyl(.8, .22, (0, 0, 0), 'gold', .05, (90, 0, 0), g); slab([(1.0 * math.cos(math.radians(a)) * (.5 if i % 2 == 0 else .22), 1.0 * math.sin(math.radians(a)) * (.5 if i % 2 == 0 else .22)) for i, a in enumerate(range(90, 450, 36))], .08, (0, -.15, 0), 'white', par=g, bev=.01)
@scene('funnel', 'ice')
def _():
    cyl(.32, 1.3, (0, 0, 2.35), 'blue', .04, r2=1.55); cyl(.3, .6, (0, 0, 1.45), 'blue', .04); torus(1.55, .1, (0, 0, 3.0), 'sky')
    for i in range(12): box((.38, .38, .38), (R.uniform(-1.0, 1.0), R.uniform(-.8, .4), 3.15 + R.uniform(0, .75)), ('coral', 'gold', 'sky', 'white')[i % 4], .05, (R.uniform(0, 90), R.uniform(0, 90), 0))
    for i in range(9): box((.44, .44, .44), (.15 + (i % 3) * .5 - .55 + (0 if 1 else 0), -.9 + 0 * i, .24 + (i // 3) * 0 ), 'gold', .05) if i < 3 else None
    for i in range(3): box((.44, .44, .44), (1.35 + i * .5, -.9, .24), ('gold', 'white', 'blue')[i], .05)
@scene('twocursors', 'white')
def _():
    g = grp((.1, .3, 1.75), (50, 0, -12), .95); grid((0, 0, 0), par=g, cols=5, rows=4, hot=(1, 1), head='mint'); box((5.2, 4.2, .14), (0, 0, -.08), 'grey', .06, par=g)
    for x, y, c in ((.35, -.2, 'blue'), (1.9, .9, 'coral')): slab([(0, 0), (0, -1.0), (.27, -.76), (.45, -1.15), (.62, -1.07), (.45, -.69), (.8, -.69)], .12, (x, y, .75), c, (0, 0, 0), g)
