from lib import *
S = {}
def scene(name, bg='ice', **k):
    def d(f): S[name] = (f, bg, k); return f
    return d
R = random.Random(7)
@scene('claude', 'cream')
def _():
    monitor((-.4, .4, 0), (0, 0, -8), 1.15)
    g = grp((-.4, .4, 0), (0, 0, -8), 1.15)
    for i, h in enumerate((.5, .85, .65, 1.2)): box((.38, .12, h), (-.95 + i * .55, -.18, 1.12 + h / 2), 'gold' if i == 3 else ('blue', 'sky', 'blue')[i], .03, par=g)
    bubble((1.75, -.9, 2.75), 1.75, 1.0, 'blue', -1); 
    for i in range(3): box((1.2 - (i == 2) * .5, .08, .13), (1.75 - (i == 2) * .25, -1.08, 3.02 - i * .27), 'white', .03)
    person((2.2, -1.0, 0), 'gold', .95, skin='cream')
@scene('clipboard', 'ice')
def _():
    g = grp((.0, .2, .05), (-10, 0, -8), 1.15); box((2.5, .18, 3.1), (0, .1, 1.55), 'blue', .12, par=g); paper((0, -.05, .1), par=g, kind='bars'); box((1.0, .22, .3), (0, -.05, 3.0), 'gold', .06, par=g)
    g = grp((1.9, -.9, .95), (0, 28, 0), 1); cyl(.14, 1.7, (0, 0, .2), 'gold', .02, v=6, par=g, smooth=False); cyl(.14, .35, (0, 0, -.82), 'cream', .01, r2=.02, rot=(180, 0, 0), v=6, par=g, smooth=False)
@scene('tag', 'gold')
def _():
    for i, (x, c, a) in enumerate(((-.75, 'sky', -16), (.85, 'blue', 10))):
        g = grp((x, .5 - i * .7, 1.75), (0, a, -6), 1.25); slab([(-.75, -1.15), (.75, -1.15), (.75, .65), (.3, 1.2), (-.3, 1.2), (-.75, .65)], .18, (0, 0, 0), c, par=g, holes=[[(p[0], p[1] + .75) for p in ring(24, .15)][::-1]]); text('%' if i else '', 1.2, (0, -.15, -.35), 'white', par=g); tube([(0, -.05, .75), (.15, -.4, 1.3), (-.3, -.1, 1.75)], .035, 'white', g)
    coins((2.15, -1.0, 0), 5, .4); coins((-1.9, -1.0, 0), 2, .4)
@scene('hourglass', 'sky')
def _():
    for z in (.15, 3.35): cyl(1.15, .25, (.1, 0, z), 'blue', .07)
    for a in (40, 140, 270): cyl(.07, 3.1, (.1 + 1.0 * math.cos(math.radians(a)), 1.0 * math.sin(math.radians(a)), 1.75), 'white', .02)
    def cone(r1, r2, h, z, c, **k): cyl(r1, h, (.1, 0, z), c, 0, r2=r2, **k)
    gl = clear('ice', .3); cone(.85, .14, 1.45, 1.0, gl); cone(.14, .85, 1.45, 2.48, gl); cone(.7, .1, .75, .66, 'gold'); cone(.1, .5, .7, 2.12, 'gold'); cyl(.035, 1.0, (.1, 0, 1.35), 'gold', 0)
    coins((1.9, -.8, 0), 6, .4); coins((2.6, -.2, 0), 3, .4, seed=8)
@scene('levers', 'mint')
def _():
    box((4.2, 1.5, .6), (.1, 0, .3), 'white', .14)
    for i, (x, a, c) in enumerate(((-1.2, -24, 'blue'), (.1, 22, 'gold'), (1.4, -10, 'sky'))):
        box((.3, 1.0, .06), (x, 0, .62), 'ink', .02); g = grp((x, 0, .6), (a, 0, 0), 1); cyl(.09, 1.7, (0, 0, .85), 'grey', .02, par=g); ball(.34, (0, 0, 1.85), c, g)
    for i, h in enumerate((.8, 1.2, 1.9)): box((.5, .5, h), (-.9 + i * 1.0, 1.9, h / 2 + .0), ('sky', 'blue', 'gold')[i], .05)
@scene('blocks', 'coral')
def _():
    for i in range(9):
        off = .16 * math.sin(i * 1.3) * (i / 5)
        for j in range(3):
            if (i, j) in ((3, 0), (5, 2), (6, 0)): continue
            s = (1.98, .62, .3) if i % 2 else (.62, 1.98, .3); p = ((off, (j - 1) * .66) if i % 2 else (off + (j - 1) * .66, 0))
            box(s, (.0 + p[0], .2 + p[1], .16 + i * .31), 'blue' if (i + j) % 4 == 0 else 'gold' if (i + j) % 4 == 2 else 'cream', .05)
    box((1.98, .62, .3), (2.1, -.9, .16), 'blue', .05, (0, 0, 24))
@scene('robotcheck', 'white')
def _():
    robot((-.5, .5, 0), (0, 0, 8), 1.12); glass((.95, -1.1, 2.15), (0, 0, 8), .95)
@scene('chess', 'cream')
def _():
    g = grp((.2, .4, 0), (0, 0, 18))
    for i in range(4):
        for j in range(4): box((1.05, 1.05, .2), ((i - 1.5) * 1.05, (j - 1.5) * 1.05, .1), 'white' if (i + j) % 2 else 'sky', .02, par=g)
    def king(x, y, c, s=1):
        k = grp((x, y, .2), (0, 0, 0), s); cyl(.48, .22, (0, 0, .11), c, .06, par=k); cyl(.36, 1.3, (0, 0, .85), c, .03, r2=.2, par=k); cyl(.34, .12, (0, 0, 1.5), c, .04, par=k); cyl(.22, .5, (0, 0, 1.8), c, .04, r2=.36, par=k); ball(.2, (0, 0, 2.1), c, k); box((.12, .1, .5), (0, 0, 2.45), c, .01, par=k); box((.36, .14, .13), (0, 0, 2.5), c, .01, par=k)
    king(.25, -.3, 'gold', 1.25)
    for x, y in ((-1.2, .5), (1.6, .9), (1.75, -.7), (-.9, -1.0)): k = grp((x, y, .2), (0, 0, 0), .95); cyl(.36, .18, (0, 0, .09), 'blue', .05, par=k); cyl(.27, .75, (0, 0, .5), 'blue', .03, r2=.13, par=k); ball(.26, (0, 0, 1.0), 'blue', k)
@scene('storm', 'sky')
def _():
    for i, h in enumerate((2.1, 1.7, 1.25, .7)): box((.8, .8, h), (-1.6 + i * 1.05, .2, h / 2), 'coral' if i == 3 else ('blue', 'sky', 'blue')[i], .07)
    for x, y, z, r_ in ((.9, 0, 3.0, .6), (1.55, -.1, 3.25, .75), (2.25, 0, 3.0, .6), (1.5, -.3, 2.85, .55)): ball(r_, (x, y, z), 'white')
    slab([(.1, 0), (.5, 0), (.28, -.42), (.55, -.42), (-.05, -1.25), (.12, -.62), (-.15, -.62)], .14, (1.45, -.2, 2.45), 'gold')
@scene('bug', 'coral')
def _():
    gear((-.7, .3, 1.8), 1.55, 'blue', turn=0); gear((1.75, .35, 2.45), .98, 'sky', teeth=9, turn=8)
    def bug(x, y, z, s, a):
        g = grp((x, y, z), (0, a, 0), s); ball(.42, (0, 0, 0), 'coral', g, (1, .6, 1.25)); ball(.24, (0, -.05, .58), 'ink', g); box((.04, .1, .95), (0, -.22, 0), 'ink', .01, par=g)
        for k in (-1, 1):
            for z2 in (-.3, 0, .3): tube([(k * .3, 0, z2), (k * .62, -.05, z2 + .08), (k * .72, -.05, z2 - .14)], .04, 'ink', g)
            for z2, x2 in ((.18, .2), (-.18, .22)): ball(.08, (k * x2, -.22, z2), 'ink', g)
            tube([(k * .1, -.1, .78), (k * .22, -.1, 1.0)], .025, 'ink', g)
    bug(-.1, -.25, 2.55, .8, -30); bug(1.4, -.8, .75, .9, 55); bug(-1.35, -.2, 1.05, .62, 20)
@scene('thirteen', 'mint')
def _():
    hs = [2.6, 2.45, 2.7, 2.4, 1.9, 2.05, 2.2, 1.85, 1.25, 1.6, 1.9, 2.1, 2.35]
    for i, h in enumerate(hs): box((.29, .6, h), (-2.35 + i * .39, .3, h / 2), 'gold' if i == 8 else 'blue' if i % 2 == 0 else 'sky', .05)
    box((5.4, 1.1, .05), (0, .25, 1.0), 'coral', .02); g = grp((.8, -.2, 1.55), (0, 0, 0), 1); cyl(.16, .4, (0, -.3, .35), 'coral', .01, r2=.01, rot=(180, 0, 0), par=g)
@scene('doors', 'gold')
def _():
    for i, (x, c) in enumerate(((-1.7, 'sky'), (.1, 'blue'), (1.9, 'white'))):
        box((1.5, .25, 2.9), (x, .4, 1.45), 'cream', .05); box((1.2, .2, 2.6), (x, .3, 1.32), 'ink', .02); g = grp((x - .6, .2, 0), (0, 0, -38 if i == 1 else -12)); box((1.2, .12, 2.6), (.6, 0, 1.32), c, .04, par=g); ball(.09, (1.05, -.12, 1.3), 'gold' if c != 'white' else 'blue', g)
    person((-.1, -1.9, 0), 'coral', .95, skin='cream')
@scene('onepage', 'sky')
def _():
    cyl(1.6, .3, (.1, .2, .15), 'white', .08); cyl(1.2, .3, (.1, .2, .45), 'ice', .08); paper((.1, .2, .62), (0, 0, -8), 1.08, kind='bars')
    for a in range(5): box((.09, .09, .5), (.1 + 2.0 * math.cos(math.radians(20 + a * 35)), .4, 2.1 + 1.75 * math.sin(math.radians(20 + a * 35))), 'gold', .03, (0, 90 - (20 + a * 35), 0))
@scene('desk', 'cream')
def _():
    box((4.6, 1.9, .16), (.1, 0, 1.15), 'white', .06)
    for x in (-1.9, 2.1): box((.2, 1.5, 1.1), (x, 0, .55), 'sky', .05)
    person((.0, 1.5, .55), 'blue', 1.35, skin='cream'); g = grp((.0, .1, 1.25), (0, 0, 180)); box((1.7, 1.1, .08), (0, -.1, .03), 'grey', .03, par=g); q = grp((0, .45, .06), (-15, 0, 0), 1, g); 
    box((1.7, .07, 1.1), (0, 0, .55), 'grey', .05, par=q); 
    cyl(.17, .36, (1.55, -.2, 1.42), 'gold', .04); paper((-1.55, .1, 1.23), (-10, 0, -16), .42, kind='bars'); box((.6, .8, .12), (1.45, .4, 1.3), 'blue', .03, (0, 0, 12)); box((.6, .8, .12), (1.45, .4, 1.42), 'sky', .03, (0, 0, 4))
@scene('flag', 'mint')
def _():
    tube([(-2.7, -1.6, .08), (-1.6, -1.9, .08), (-.6, -1.2, .08), (.4, -1.3, .08), (.9, -.5, .08)], .12, 'white'); person((-1.55, -1.1, 0), 'blue', .95, skin='cream')
    cyl(.09, 3.5, (.95, 0, 1.75), 'grey', .02); g = grp((1.02, 0, 2.2), (0, 0, 0)); 
    for i in range(6):
        for j in range(4): box((.31, .1, .31), (.17 + i * .3, .06 * math.sin(i * 1.1), .15 + j * .3), 'ink' if (i + j) % 2 else 'white', .01, par=g)
    cyl(.7, .2, (.95, 0, .1), 'gold', .05)
    for i, (x, h) in enumerate(((-.75, .5), (0, .9))): box((.6, .6, h), (x, .8, h / 2), 'sky', .05)
@scene('books', 'sky')
def _():
    for i, (c, w, a) in enumerate((('blue', 3.0, 4), ('gold', 2.7, -6), ('white', 2.8, 3))): box((w, 1.9, .5), (.1, 0, .27 + i * .54), c, .06, (0, 0, a)); box((w - .2, 1.75, .34), (.17, -.12, .27 + i * .54), 'cream', .02, (0, 0, a))
    g = grp((.1, 0, 1.75), (8, -4, 12), 1.05); cyl(.72, .5, (0, 0, .25), 'ink', .05, r2=.66, par=g); box((2.3, 2.3, .12), (0, 0, .56), 'ink', .03, (0, 0, 45), g); ball(.1, (0, 0, .65), 'gold', g); tube([(0, 0, .64), (.8, -.55, .66), (1.1, -.75, .5), (1.12, -.77, -.1)], .035, 'gold', g); cyl(.06, .35, (1.12, -.77, -.25), 'gold', .02, r2=.12, rot=(180, 0, 0), par=g)
@scene('umbrella', 'cream')
def _():
    coins((-.6, 0, 0), 7, .42); coins((.35, -.3, 0), 10, .42, seed=2); coins((1.2, .1, 0), 5, .42, seed=4)
    n = 48; pr = [(.02, 1.0), (.6, .94), (1.2, .72), (1.75, .35), (2.1, 0)]; me = bpy.data.meshes.new('u'); me.from_pydata([(r_ * math.cos(2 * math.pi * j / n), r_ * math.sin(2 * math.pi * j / n), z) for r_, z in pr for j in range(n)], [], [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(4) for j in range(n)]); o = bpy.data.objects.new('u', me); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat('blue')); o.data.materials.append(mat('white'))
    for i, p in enumerate(o.data.polygons): p.material_index = (i % n) // 6 % 2; p.use_smooth = True
    m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .06; place(o, (.3, 0, 2.75), (0, 12, 0)); cyl(.06, 2.9, (.45, .3, 2.1), 'gold', .02, (0, 12, 0)); ball(.1, (.52, 0, 3.8), 'gold')
@scene('stairs', 'ice')
def _():
    for i in range(5): box((.95, 1.7, .5 + i * .5), (-1.75 + i * .95, .3, .25 + i * .25), ('blue', 'sky', 'blue', 'sky', 'gold')[i], .06)
    person((-.8, .1, 1.0), 'white', .85, skin='cream'); cyl(.05, 1.3, (2.05, .3, 3.1), 'white', .01); slab([(0, 0), (.95, .3), (0, .6)], .06, (2.08, .3, 3.12), 'coral', bev=.02)
@scene('play', 'coral')
def _():
    monitor((-.1, .3, 0), (0, 0, -8), 1.25, scr='blue'); g = grp((-.1, .3, 0), (0, 0, -8), 1.25); cyl(.62, .16, (0, -.22, 1.9), 'white', .04, (90, 0, 0), g); slab([(-.2, -.3), (.34, 0), (-.2, .3)], .1, (0, -.36, 1.9), 'gold', par=g, bev=.04)
    box((2.3, .08, .09), (0, -.16, 1.15), 'ice', .02, par=g); box((1.0, .1, .1), (-.65, -.18, 1.15), 'gold', .02, par=g)
@scene('checklist', 'mint')
def _():
    g = grp((.1, .2, .05), (-10, 0, -8), 1.15); box((2.5, .18, 3.1), (0, .1, 1.55), 'blue', .12, par=g); box((2.15, .1, 2.7), (0, -.03, 1.45), 'white', .04, par=g); box((1.0, .22, .3), (0, -.05, 3.0), 'gold', .06, par=g)
    for i in range(4):
        z = 2.4 - i * .6; box((.4, .1, .4), (-.72, -.12, z), 'mint' if i < 3 else 'ice', .05, par=g); box(((1.2, .95, 1.1, .8)[i], .06, .13), (-.35 + (1.2, .95, 1.1, .8)[i] / 2, -.1, z), 'ice', .02, par=g)
        if i < 3: tube([(-.83, -.2, z), (-.75, -.2, z - .1), (-.58, -.2, z + .12)], .035, 'white', g, smooth=False)
