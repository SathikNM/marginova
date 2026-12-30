from lib import *
S = {}
def scene(name, bg='ice', **k):
    def d(f): S[name] = (f, bg, k); return f
    return d
def star(r, loc, c='gold', d=.2, rot=(90, 0, 0), par=None): return slab([((r if i % 2 == 0 else r * .45) * math.sin(math.radians(i * 36)), (r if i % 2 == 0 else r * .45) * math.cos(math.radians(i * 36))) for i in range(10)], d, loc, c, rot, par, .05, metal=.3 if c == 'gold' else 0, rough=.28)
def confetti(n, seed=3, x=(-2.4, 2.6), z=(1.6, 4.0)):
    q = random.Random(seed)
    for i in range(n): box((.16, .05, .1), (q.uniform(*x), q.uniform(-.6, 1.2), q.uniform(*z)), q.choice(['coral', 'sky', 'mint', 'white', 'blue']), .015, [q.uniform(0, 90) for _ in range(3)])
def cup(loc, s=1):
    g = grp(loc, (0, 0, -8), s); k = dict(metal=.45, rough=.24)
    box((1.7, 1.3, .5), (0, 0, .25), 'blue', .08, par=g); box((1.3, 1.0, .3), (0, 0, .64), 'sky', .06, par=g); star(.17, (0, -.68, .27), 'gold', .04, par=g)
    cyl(.45, .16, (0, 0, .86), 'gold', .05, par=g, **k); cyl(.32, .7, (0, 0, 1.2), 'gold', .04, par=g, r2=.14, **k); ball(.22, (0, 0, 1.55), 'gold', g, **k)
    # the bowl is a turned outline
    ps = [(.0, 1.62), (.35, 1.68), (.68, 1.95), (.88, 2.4), (.96, 3.05), (1.03, 3.1), (.96, 3.14), (.86, 3.08), (.78, 2.45), (.55, 2.05), (0, 1.9)]; n = 72
    vs = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for i in range(n) for r, z in ps]; m = len(ps)
    me = bpy.data.meshes.new('cup'); me.from_pydata(vs, [], [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1) for i in range(n) for j in range(m - 1)]); o = bpy.data.objects.new('cup', me); bpy.context.collection.objects.link(o); fin(o, 'gold', 0, **k); o.parent = g; sb = o.modifiers.new('s', 'SUBSURF'); sb.render_levels = 1
    for x in (-1, 1): tube([(x * .88, 0, 2.85), (x * 1.4, 0, 2.85), (x * 1.42, 0, 2.3), (x * .72, 0, 2.02)], .085, 'gold', g, **k)
    star(.36, (0, -.96, 2.6), 'white', .1, (84, 0, 0), g); return g
TAU = 2 * math.pi
@scene('trophy', 'ice')
def _(): cup((.1, 0, 0), 1.12); confetti(26); coins((1.9, -.7, 0), 3, .34); coins((-1.75, -.6, 0), 2, .34, seed=5)
@scene('podium', 'cream')
def _():
    for x, h, c, n, p in ((-1.45, 1.0, 'sky', '2', 'sky'), (0, 1.55, 'blue', '1', 'gold'), (1.45, .7, 'sky', '3', 'coral')):
        box((1.4, 1.3, h), (x, 0, h / 2), c, .07); text(n, .62, (x, -.68, h / 2), 'white'); person((x, 0, h), p, .8, skin='cream')
    star(.3, (0, 0, 3.55)); confetti(20, 8, z=(2.4, 4.2))
@scene('labbench', 'mint')
def _():
    box((4.8, 1.8, .18), (0, 0, .95), 'white', .06)
    for x in (-2.1, 2.1): box((.2, 1.4, .9), (x, 0, .45), 'white', .05)
    cyl(.72, 1.15, (-1.2, 0, 1.68), clear('sky', .25), .04, r2=.2); cyl(.2, .6, (-1.2, 0, 2.5), clear('sky', .25), .02); torus(.21, .05, (-1.2, 0, 2.8), 'sky')
    cyl(.66, .55, (-1.2, 0, 1.36), 'gold', .04, r2=.44)
    for p, r in (((-1.35, -.1, 1.8), .09), ((-1.1, 0, 2.05), .07), ((-1.2, 0, 2.4), .08), ((-1.05, 0, 3.1), .11), ((-1.35, 0, 3.4), .08)): ball(r, p, 'gold')
    for i, h in enumerate((.6, .95, .8, 1.35)): box((.36, .4, h), (.25 + i * .47, 0, 1.04 + h / 2), 'coral' if i == 3 else ('blue', 'sky', 'blue')[i], .04)
    gear((2.0, .2, 3.05), .42, 'blue', teeth=9, d=.22)
@scene('livecall', 'sky')
def _():
    g = grp((0, .2, 0), (0, 0, -8), 1.12); monitor((0, 0, 0), par=g, s=1.05)
    for i in range(4):
        x, z = -.74 + (i % 2) * 1.48, 1.5 + (1 - i // 2) * .86
        box((1.36, .06, .76), (x, -.16, z), ('gold', 'mint', 'coral', 'sky')[i], .05, par=g); cyl(.26, .1, (x, -.24, z - .27), 'white', .03, (0, 0, 0), g, r2=.15); ball(.16, (x, -.26, z + .04), 'cream', g)
    b = grp((1.75, -.35, 3.35), (0, 0, -8)); box((1.15, .22, .46), (0, 0, 0), 'coral', .12, par=b); ball(.1, (-.36, -.13, 0), 'white', b); text('LIVE', .27, (.12, -.13, 0), 'white', par=b, ex=.01)
    person((1.95, -1.0, 0), 'gold', .8, skin='cream')
@scene('starwall', 'gold')
def _():
    g = grp((0, .4, .25), (0, 0, -9), 1); box((4.0, .22, 3.1), (0, 0, 1.6), 'white', .1, par=g)
    for i in range(6):
        x, z = -1.2 + (i % 3) * 1.2, 2.3 - (i // 3) * 1.4; box((1.0, .1, 1.2), (x, -.14, z), 'blue' if i == 1 else ('pale' if i % 2 else 'ice'), .05, par=g)
        if i == 1: star(.34, (x, -.24, z + .1), 'gold', .1, par=g)
        else: cyl(.24, .32, (x, -.22, z - .22), 'sky', .04, par=g, r2=.14); ball(.19, (x, -.22, z + .1), 'cream', g)
    person((1.9, -1.0, 0), 'coral', .85, skin='cream')
@scene('factory', 'cream')
def _():
    box((3.2, 1.8, 1.5), (-.2, .2, .75), 'blue', .05)
    for i in range(3): slab([(0, 0), (1.05, 0), (1.05, .15), (0, .75)], 1.7, (-1.78 + i * 1.06, .2, 1.5), 'sky', bev=.03)
    for i in range(3): box((.6, .08, .5), (-1.2 + i * 1.0, -.72, .85), 'gold' if i == 1 else 'white', .04)
    for x, h in ((1.0, 2.7), (1.62, 2.2)):
        cyl(.24, h, (x + .35, .5, h / 2), 'white', .04, r2=.18); cyl(.21, .16, (x + .35, .5, h - .3), 'coral', .02)
    for p, r in (((1.45, .5, 3.1), .26), ((1.7, .5, 3.45), .34), ((2.05, .5, 3.8), .27)): ball(r, p, 'white')
    for i in range(3): box((.55, .55, .5), ((.6, 1.3, .95)[i], -1.5, (.25, .25, .75)[i]), 'gold', .05); box((.12, .57, .52), ((.6, 1.3, .95)[i], -1.5, (.25, .25, .75)[i]), 'cream', .03)
@scene('clinic', 'mint')
def _():
    box((3.0, 1.6, 2.4), (-.2, .3, 1.2), 'white', .08); box((3.2, 1.8, .2), (-.2, .3, 2.45), 'blue', .06); box((.8, .1, 1.1), (-.2, -.52, .56), 'sky', .05)
    for x in (-1.25, .85): box((.65, .08, .6), (x, -.52, 1.0), 'ice', .04)
    slab([(-.14, .45), (.14, .45), (.14, .14), (.45, .14), (.45, -.14), (.14, -.14), (.14, -.45), (-.14, -.45), (-.14, -.14), (-.45, -.14), (-.45, .14), (-.14, .14)], .12, (-.2, -.58, 1.8), 'gold', bev=.03)
    person((1.75, -.9, 0), 'blue', .85, skin='cream'); person((2.4, -.3, 0), 'gold', .75, skin='cream')
@scene('phonebill', 'coral')
def _():
    paper((-.45, .3, .1), (-8, 0, -8), 1.2, kind='table', head='coral'); g = grp((1.4, -.7, .1), (-8, 0, 12), 1); box((1.15, .18, 2.2), (0, 0, 1.15), 'ink', .16, par=g); box((1.0, .06, 1.95), (0, -.09, 1.15), 'pale', .1, par=g); cyl(.3, .1, (0, -.14, 1.35), 'gold', .02, (90, 0, 0), g); box((.6, .05, .14), (0, -.13, .75), 'blue', .03, par=g); ball(.2, (.55, -.1, 2.2), 'coral', g)
@scene('twoshops', 'ice')
def _():
    for x, c, s in ((-1.25, 'blue', .85), (1.15, 'gold', 1.1)):
        g = grp((x, 0, 0), (0, 0, 0), s); box((1.7, 1.3, 1.6), (0, 0, .8), 'white', .06, par=g); box((.5, .1, .95), (-.38, -.66, .48), c, .04, par=g); box((.75, .08, .6), (.4, -.66, .75), 'ice', .04, par=g)
        for i in range(5): box((.38, .7, .1), (-.76 + i * .38, -.8, 1.55), c if i % 2 == 0 else 'white', .04, (18, 0, 0), g)
        box((1.2, .16, .34), (0, -.5, 1.98), c, .05, par=g)
    person((0, -1.6, 0), 'coral', .75, skin='cream')
