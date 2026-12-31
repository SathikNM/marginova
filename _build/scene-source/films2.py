# The moving cards. Usage: python films2.py analyst|runner|student all 20 1280x720 <output folder>, then join the frames into _build/films/<name>.mp4 at 30 frames a second.
from films import *
import films, os
ZERO = [(0, 0, 0)] * 4
def cl(x): return max(0, min(1, x))
def span(t, a, b): return ease((t - a) / (b - a))
def hold(t, a, b, c, d): return span(t, a, b) * (1 - span(t, c, d))
def pop(x):
    """0 to 1 with a small bounce past the end"""
    x = cl(x); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2
def mix(A, B, k): return [V(a).lerp(V(b), k) for a, b in zip(A, B)]
def sc3(o, k): k = max(k, .0001); o.scale = (k, k, k); o.hide_render = k < .01
def glow(c, e): return pbr('glow' + c + str(e), C.get(c, c), .3, glow=e)
def star2(r, c='gold', d=.1, par=None): return slab([((r if i % 2 == 0 else r * .5) * math.sin(math.radians(i * 36)), (r if i % 2 == 0 else r * .5) * math.cos(math.radians(i * 36))) for i in range(10)], d, (0, 0, 0), gloss(c, .2), (90, 0, 0), par, .03)
def tick(s, par, loc, c='white'): return Limb([V(loc) + V(p) * s for p in ((-.5, 0, .02), (-.16, 0, -.34), (.52, 0, .4))], (.13 * s,) * 3, gloss(c), par)
class Burst:
    def __init__(s, n, at, R=1, seed=2, par=None, dy=(-.7, .1)):
        q = random.Random(seed); s.p = []; s.at = V(at); s.R = R
        for i in range(n):
            a = TAU * (i + q.uniform(-.25, .25)) / n; d = V((math.cos(a), q.uniform(*dy), math.sin(a))); c = ('gold', 'coral', 'blue', 'white', 'mint')[i % 5]
            o = star2(.085, c, .03) if i % 3 == 0 else box((.1, .025, .065), (0, 0, 0), gloss(c), .006) if i % 3 == 1 else ball(.045, (0, 0, 0), gloss(c))
            o.parent = par; s.p.append((o, d, q.uniform(.6, 1.15), q.uniform(0, 6), q.uniform(.7, 1.2)))
    def up(s, t, a, b, at=None):
        u = (t - a) / (b - a); at = V(at) if at else s.at
        for o, d, r, ph, z in s.p:
            if not 0 < u < 1: sc3(o, 0); continue
            e = 1 - (1 - u) ** 3; o.location = at + d * r * s.R * e + V((0, 0, -.75 * s.R * u * u)); o.rotation_euler = (ph + 7 * u, ph * 2 + 5 * u, ph); sc3(o, z * min(1, u * 9) * min(1, 3.2 * (1 - u)))
def combed(o):
    """melts the separate strands at the sides and back into one soft shape; the fringe keeps its detail"""
    g = o.vertex_groups.new(name='c')
    for v in o.data.vertices: g.add([v.index], ease((v.co.y + .24) / .2), 'REPLACE')
    d = o.modifiers.new('s', 'SMOOTH'); d.factor = .7; d.iterations = 70; d.vertex_group = 'c'; bpy.context.view_layer.update()
    n = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = n
    for p in n.polygons: p.use_smooth = True
class Head2(Head):
    def __init__(s, par, loc, size=1.2, **k):
        had = set(bpy.data.objects); super().__init__(par, loc, **k); s.g.scale = (size,) * 3; new = [o for o in bpy.data.objects if o not in had]; s.skull = max((o for o in new if o.type == 'MESH' and o.parent == s.g and o.data.materials[0] == skin(k.get('tone', 'a'))), key=lambda o: len(o.data.vertices))
        for b, x in zip(s.brows, (-1, 1)): b.set([(lambda q: q[1] + q[2] * .012)(s.skull.closest_point_on_mesh(V(p))) for p in ((x * .078, -.5, .235), (x * .165, -.48, .262), (x * .255, -.42, .222))])
        for i, o in enumerate(o for o in s.mouth.children if o.type == 'MESH'): d = o.modifiers.new('w', 'SHRINKWRAP'); d.target = s.skull; d.wrap_method = 'NEAREST_SURFACEPOINT'; d.wrap_mode = 'ABOVE_SURFACE'; d.offset = (.004, .009, .007)[i]
        lip = next(o for o in s.mouth.children if o.type == 'CURVE'); bpy.context.view_layer.update()
        for p in lip.data.splines[0].bezier_points: q = s.skull.closest_point_on_mesh(V((p.co.x, p.co.y, p.co.z - .175)))[1]; p.co.y = q.y - .008
        s.hair = None
        if s.locks:
            H = s.locks[0][0].o.data.materials[0]; hair = next(o for o in new if o.name.startswith('hair'))
            for l, x, j, y in s.locks:
                l.set([(x * .3, y * .85, .2), (x * .455, y + .01, -.08), (x * (.475 - j * .012), y, -.38), (x * (.4 - j * .02), y - .06, -.62)])
                for bp, rr in zip(l.sp.bezier_points, (.08, .12, .12, .05)): bp.radius = rr
            bpy.context.view_layer.update(); s.hair = melt([hair] + [l[0].o for l in s.locks], H, s.g, .015); combed(s.hair); s.h0 = [v.co.copy() for v in s.hair.data.vertices]; s.locks = []
        for e, x in zip(s.eyes, (-1, 1)): e.location = (x * .163, -.35, .05)
        s.b0 = [b.o for b in s.brows]
    def sway(s, sw):
        for v, c in zip(s.hair.data.vertices, s.h0):
            k = ease((.05 - c.z) / .75); v.co = (c.x + sw * 1.4 * k, c.y - abs(sw) * .3 * k, c.z)
        s.hair.data.update()
    def face(s, blink=0, look=(0, 0), joy=0, brow=0, talk=0):
        k = max(.07, (1 - blink) * (1 - .3 * joy))
        for e in s.eyes: e.scale = (1.2, 1.12, 1.2 * k)
        for i, x in zip(s.iris, (-1, 1)): i.location = (-x * .006 + look[0] * .028, -.028, -.004 + look[1] * .026); i.scale = (1.08,) * 3
        for b in s.b0: b.location = (0, -.012 * brow, .03 + .045 * brow)
        s.mouth.scale = (1 + .16 * joy, 1.01, .72 + .75 * joy + talk)
def torso(rings, m, par): return loft(rings, m, par)
def light():
    """softer key, cleaner whites, stronger edge light"""
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= .74 if o.location.y < 0 else 1.6
    def strip(loc, tgt, e, sx, sy, col):
        l = bpy.data.lights.new('s', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = e; l.color = col; q = bpy.data.objects.new('s', l); bpy.context.collection.objects.link(q); q.location = loc; q.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.data.objects['bg'].data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .3
    strip((-2.5, -6, 6.5), (.8, 0, 1.8), 70, .7, 5, (1, .98, .95)); strip((6.2, 1.5, 3.5), (.8, 0, 1.8), 210, .8, 4, (1, .96, .9))
class Cam:
    def __init__(s, look, sway=.5): s.c = bpy.context.scene.camera; s.p = s.c.location.copy(); s.l = V(look); s.w = sway
    def up(s, t):
        p = s.p + V((s.w * wave(t), .35 * wave(t, 1, .25), .16 * wave(t, 1, .4))); s.c.location = p; s.c.rotation_euler = (s.l - p).to_track_quat('-Z', 'Y').to_euler(); s.c.data.dof.focus_distance = (V((.8, -.3, 2.1)) - p).length
def fist(m, par, side):
    g = grp((0, 0, 0), (0, 0, 0), 1, par); ell((.088, .08, .085), (0, 0, -.07), m, g, seg=28)
    for i in range(4): ell((.026, .034, .036), (-.06 + i * .04, -.062, -.1), m, g, seg=16); ell((.025, .03, .03), (-.06 + i * .04, -.03, -.145), m, g, seg=16)
    ell((.03, .035, .062), (side * .05, -.085, -.055), m, g, (0, side * 50, 0), seg=16); return g
def shoulders(par, x, z, r, m): return [ell((r, r * .92, r), (s * x, .01, z), m, par, seg=28) for s in (-1, 1)]

def analyst():
    lk = (0, 0, 1.98); shot_setup('cream', focus=(.8, -.2, 2.3), cam=(0, -11.3, 4.0), look=lk, shift=-.145); light(); cam = Cam(lk)
    wood = pbr('wood', '#C98A55', .34, coat=.45, wood='#A96C3C')
    box((4.1, 1.75, .15), (.72, -.05, 1.12), wood, .06); box((3.8, 1.45, .2), (.72, .02, .98), pbr('wood2', '#B87843', .4, wood='#965C30'), .03)
    for x in (-1.0, 2.44):
        for y in (-.65, .6): cyl(.055, 1.0, (x, y, .47), gloss('white'), .02, r2=.09)
    chair = grp((1.02, 1.5, 0), (0, 0, -8)); box((1.3, .24, 1.45), (0, 0, 1.85), cloth('blue'), .24, par=chair, seg=8); box((1.0, .1, 1.1), (0, -.13, 1.85), cloth('sky'), .2, par=chair, seg=8)
    P = grp((1.0, .82, .66), (0, 0, -12), 1.22); k = skin('a'); shirt = cloth('#EEF2FF'); knit = cloth('#2158D9'); T = grp((0, 0, 0), (0, 0, 0), 1, P)
    torso([(.0, .37, .27, 0), (.3, .38, .28, 0), (.7, .43, .29, 0), (.98, .43, .27, .01), (1.14, .33, .22, .02), (1.24, .19, .16, .03)], knit, T); shoulders(T, .37, .95, .155, knit); cyl(.14, .3, (0, .03, 1.28), k, .02, par=T)
    for x in (-1, 1): slab([(0, 0), (x * .2, .1), (x * .21, .0), (x * .08, -.15)], .03, (x * .012, -.215, 1.17), shirt, (68, 0, x * 12), T, .016)
    slab([(-.05, 0), (.05, 0), (.035, -.08), (.085, -.34), (0, -.41), (-.085, -.34), (-.035, -.08)], .035, (0, -.245, 1.14), cloth('gold'), (78, 0, 0), T, .012)
    h = Head2(T, (0, -.04, 1.72), 1.22, tone='a', hair='#4A2A18', style='short', glasses='ink')
    arms = [Limb(ZERO, (.145, .14, .115, .09), knit, P) for _ in (0, 1)]; cuffs = [torus(.078, .034, (0, 0, 0), shirt, (0, 0, 0), P) for _ in (0, 1)]; hands = [hand(k, P, s, .85) for s in (1, -1)]
    for q in hands: q.scale = (1.18,) * 3
    L = grp((.72, -.16, 1.2), (0, 0, -12), 1.0); metal = pbr('alu', '#C9D3E6', .26, metal=.8); box((1.15, .78, .045), (0, .1, .03), metal, .02, par=L); s = grp((0, -.3, .05), (-20, 0, 0), 1, L); box((1.15, .045, .72), (0, 0, .36), metal, .03, par=s, seg=6)
    M = grp((0, -.03, .37), (0, 0, 0), .3, s); mlogo(M)
    # the live report: a big board behind the desk
    A = grp((-.74, .75, 2.72), (0, 0, 13)); box((1.86, .1, 1.62), (0, 0, 0), gloss('#FBFCFF', .22), .1, par=A, seg=8); box((1.7, .03, .24), (0, -.06, .64), gloss('blue', .3), .05, par=A); [ell((.032, .02, .032), (-.74 + i * .1, -.085, .64), gloss(c), A, seg=14) for i, c in enumerate(('coral', 'gold', 'mint'))]
    for i in range(3): box((1.56, .012, .012), (0, -.055, -.42 + i * .3), gloss('ice', .5), .003, par=A)
    bars = [box((.2, .13, 1), (-.58 + i * .29, -.12, 0), gloss(('blue', 'sky', 'blue', 'sky', 'gold')[i], .18), .035, par=A) for i in range(5)]; box((1.62, .05, .035), (0, -.08, -.66), gloss('ink'), .01, par=A)
    tr = Limb([(0, 0, 0)] * 5, (.026,) * 5, gloss('coral'), A); dot = ball(.065, (0, 0, 0), gloss('coral'), A)
    bd = grp((-.84, -.2, .74), (0, 0, 0), 1, A); cyl(.27, .1, (0, 0, 0), gloss('mint', .2), .035, (90, 0, 0), bd); tick(.27, bd, (0, -.08, 0)); bA = Burst(24, (.2, 1.3, 3.3), 1.75, dy=(-.1, .3))
    # profit ring
    B = grp((2.5, .5, 3.3), (0, 0, -16), .98); donut = grp((0, 0, 0), (0, 0, 0), 1, B)
    for a0, a1, c in ((4, 146, 'blue'), (154, 246, 'gold'), (254, 356, 'sky')): slab(ring(40, .5, a0, a1) + ring(40, .27, a0, a1)[::-1], .2, (0, 0, 0), gloss(c, .18), (90, 0, 0), donut, .04)
    mug = grp((-.12, -.55, 1.2), (0, 0, 20), 1.12); cyl(.13, .27, (0, 0, .14), gloss('coral'), .03, par=mug); cyl(.108, .02, (0, 0, .268), pbr('coffee', '#4A2616', .15), 0, par=mug); torus(.08, .023, (-.16, 0, .14), gloss('coral'), (90, 0, 0), mug)
    steam = [ell((.05, .05, .07), (0, 0, 0), pbr('steam', '#FFFFFF', 1, alpha=.2), None, seg=16) for _ in range(6)]
    pot = grp((-.88, .05, 1.2), (0, 0, 0), 1.1); cyl(.2, .34, (0, 0, .17), gloss('white'), .03, r2=.26, par=pot); cyl(.235, .02, (0, 0, .335), pbr('soil', '#5B3A28', .9), 0, par=pot); leaf = []
    for i in range(11): q = grp((0, 0, .34), (0, 0, i * 33), 1, pot); ell((.09, .02, .27), (.15 + (i % 2) * .06, 0, .2 + (i % 3) * .03), pbr('leaf' + str(i % 2), ('#2FA37C', '#3DBB8C')[i % 2], .35, coat=.4), q, (0, 34 + (i % 3) * 10, 0), seg=20); leaf.append((q, i))
    for i in range(3): box((.66, .84, .06), (2.12, -.3, 1.225 + i * .062), gloss('white', .3) if i != 1 else gloss('sky'), .014, (0, 0, 8 - i * 9))
    gm = pbr('coin', '#F6B42A', .2, metal=.75, coat=.6); stack = []
    for i in range(9):
        g = grp((0, 0, 0), (0, 0, i * 25)); cyl(.235, .085, (0, 0, 0), gm, .022, par=g); torus(.18, .014, (0, 0, .043), gm, par=g); stack.append((g, 2.1 + .025 * math.sin(i * 2.3), -.32 + .02 * math.cos(i * 3.1), 1.425 + i * .088))
    def up(t):
        cam.up(t); win = hold(t, .46, .54, .78, .9); br = wave(t, 2) * .01; hop = .06 * abs(math.sin(TAU * 1.5 * (t - .5) / .3)) * hold(t, .5, .53, .72, .8); T.location.z = br + hop; T.rotation_euler = (math.radians(4 - 7 * win), 0, math.radians(-5 * win)); seeb = hold(t, .3, .4, .55, .62)
        h.g.rotation_euler = (math.radians(9 - 13 * win - 5 * seeb + 1.6 * wave(t, 6) * (1 - win)), math.radians(4 * wave(t, 2) + 7 * win), math.radians(5 * wave(t, 1, .1) - 24 * seeb + 6 * win)); h.face(blinkat(t, .12, .31, .84), (.35 * wave(t, 2) * (1 - win) - .7 * seeb, -.55 * (1 - win) + .5 * seeb), .38 + .62 * win, .2 * seeb + win, .05 * wave(t, 5))
        for i, x in enumerate((-1, 1)):
            ty = max(0, wave(t, 12, i * .5)) * .055 * (1 - win); sl = .05 * wave(t, 3, i * .3) * (1 - win); w = V((x * .23 + sl, -.8, .72 + ty)); sh = V((x * .38, .01, .95 + br + hop))
            a = [sh, (x * .56, -.12, .72), (x * .5, -.42, .64 + ty * .3), w + V((0, .13, .01))]; r = V((-1.29 + ty * 4, 0, -x * .14))
            pump = .09 * wave((t - .5) * 5 / 1.0) * win
            b = [sh, (x * .66, -.1, .98 + hop), (x * .86, -.2, 1.16 + pump), V((x * .93, -.26, 1.58 + pump))]; f = win if i == 0 else win * .96; p = mix(a, b, f); arms[i].set(p); d = (p[3] - p[2]).normalized(); c = p[3] - d * .01; cuffs[i].location = c; cuffs[i].rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
            hands[i].location = p[3] + d * .02; hands[i].rotation_euler = (d.to_track_quat('-Z', 'Y').to_euler() if False else V((-1.29 + ty * 4, 0, -x * .14)).lerp(V((-math.pi + .15, x * -.2, 0)), f))
        A.location.z = 2.72 + .04 * wave(t, 1, .2); A.rotation_euler = (0, 0, math.radians(13 + 3 * wave(t, 1, .4))); B.location.z = 3.3 + .06 * wave(t, 1, .6); donut.rotation_euler = (0, math.radians(120 * span(t, .1, .3) + 120 * span(t, .42, .6) + 120 * span(t, .75, .95)), 0); sc3(donut, 1 + .14 * hold(t, .46, .52, .54, .62))
        end = (.3, .46, .62, .8, 1.06); back = 1 - span(t, .88, 1.0); hs = [.12 + (e - .12) * pop((t - .06 - i * .085) / .13) * back for i, e in enumerate(end)]
        for b, q in zip(bars, hs): b.scale.z = q; b.location.z = -.64 + q / 2
        pts = [V((-.58 + i * .29, -.23, -.64 + q + .1)) for i, q in enumerate(hs)]; tr.set(pts); dot.location = pts[-1]; sc3(dot, 1 + .5 * hold(t, .46, .52, .54, .62)); sc3(bd, pop((t - .5) / .08) * (1 - span(t, .86, .92))); bd.rotation_euler = (0, math.radians(14 * wave(t, 3)), 0); bA.up(t, .5, .8)
        for i, e in enumerate(steam): u = (t * 2 + i / 6) % 1; e.location = (-.12 + .05 * math.sin(u * 7 + i), -.55, 1.54 + u * .55); e.scale = (.015 + .045 * math.sin(math.pi * u),) * 2 + (.025 + .06 * math.sin(math.pi * u),)
        for q, i in leaf: q.rotation_euler = (0, math.radians(4 * wave(t, 2, i / 11)), math.radians(i * 33))
        for i, (g, x, y, z) in enumerate(stack):
            if i < 4: g.location = (x, y, z); continue
            u = cl((t - .42 - (i - 4) * .055) / .085); fall = 1 - u * u; gone = 1 - span(t, .88 + (8 - i) * .014, .93 + (8 - i) * .014); bn = .06 * math.sin(math.pi * cl((t - .505 - (i - 4) * .055) / .04)); g.location = (x, y, z + 1.5 * fall + bn); g.rotation_euler = (fall * 2.4, fall * 1.5, i * .4); sc3(g, gone * min(1, u * 8))
    return up

def mlogo(g):
    """the Marginova mark, one unit high, facing the camera"""
    b, k, y = gloss('#1D4FD0', .25), gloss('sky', .25), gloss('gold', .25)
    slab([(-.55, -.45), (-.33, -.45), (-.33, .32), (-.55, .32)], .08, (0, 0, 0), b, par=g, bev=.012); slab([(.33, -.45), (.55, -.45), (.55, .5), (.33, .5)], .08, (0, 0, 0), b, par=g, bev=.012); slab([(-.29, .3), (-.02, -.05), (-.02, -.4), (-.29, -.05)], .08, (0, 0, 0), k, par=g, bev=.012); slab([(.29, .46), (.02, -.05), (.02, -.4), (.29, .08)], .08, (0, 0, 0), y, par=g, bev=.012)

def runner():
    lk = (0, 0, 2.2); shot_setup('mint', focus=(.8, -.2, 2.1), cam=(0, -11.8, 3.3), look=lk, shift=-.145, key=(1, .97, .9)); light(); cam = Cam(lk, .4); STEP = 90
    R = 6.0; W = grp((.86, .3, -R + .5), (0, 0, 0)); cyl(R, 3.0, (0, 0, 0), pbr('grass', '#4FC08F', .8, sheen=.4, bump=.6, bscale=14), .12, (90, 0, 0), W, v=240); cyl(R + .02, 1.35, (0, -.45, 0), pbr('road', '#4E5F8C', .6, bump=.25, bscale=40), .03, (90, 0, 0), W, v=240)
    for i in range(30): q = grp((0, 0, 0), (0, i * 12, 0), 1, W); box((.55, .1, .04), (0, -.45, R + .02), gloss('white'), .012, par=q)
    for y in (-1.1, .2): cyl(R + .035, .07, (0, y, 0), gloss('white'), .01, (90, 0, 0), W, v=240)
    props = []
    def spot(a): h_ = grp((0, 0, 0), (0, a, 0), 1, W); q = grp((0, 0, R), (0, 0, 0), 1, h_); props.append((q, a)); return q
    signs = []; flags = []; hur = []
    for n in range(4):
        o = n * 90
        for a, y, z0 in ((8, .95, 1.1), (20, 1.0, .8), (41, .9, 1.25), (54, 1.0, .85), (66, .95, 1.1), (82, .98, .9)):
            q = spot(o + a); g = grp((0, y, 0), (0, 0, 0), z0, q); cyl(.05, .4, (0, 0, .15), pbr('trunk', '#8A5A38', .7), .01, par=g)
            for z, r_ in ((.42, .36), (.68, .28), (.92, .19)): cyl(r_, .42, (0, 0, z), pbr('pine', '#279A73', .5, coat=.25), .035, par=g, r2=.02)
        for a in (3, 14, 28, 49, 60, 75): q = spot(o + a); ell((.24, .2, .17), (0, .75, .06), pbr('bush', '#7EDDB0', .6), q, seg=20); ell((.16, .15, .13), (.22, .7, .05), pbr('bush', '#7EDDB0', .6), q, seg=20)
        for j, a in enumerate((12, 33, 70)):   # steps of the project, ticked off as the runner passes
            q = spot(o + a); g = grp((0, .62, 0), (0, 0, 0), 1, q); cyl(.035, .95, (0, 0, .47), gloss('white'), .01, par=g); f = grp((0, -.02, 1.12), (0, 0, 0), 1, g); cyl(.3, .1, (0, 0, 0), gloss('blue', .2), .04, (90, 0, 0), f); torus(.29, .03, (0, -.02, 0), gloss('white'), (90, 0, 0), f); text('123'[j], .34, (0, -.07, 0), gloss('white'), par=f, ex=.02); r_ = grp((0, 0, 0), (0, 0, 180), 1, f); cyl(.29, .04, (0, -.045, 0), gloss('gold', .2), .015, (90, 0, 0), r_); tick(.3, r_, (0, -.09, 0)); signs.append((f, o + a))
        q = spot(o + 45); hur.append(q)
        for y in (-.98, .08): cyl(.035, .62, (0, y, .3), gloss('white'), .01, par=q); box((.34, .09, .05), (.1, y, .02), gloss('white'), .015, par=q)
        for j in range(5): box((.06, .222, .17), (0, -.45 + (j - 2) * .222, .55), gloss('coral' if j % 2 == 0 else 'white'), .012, par=q)
        F = grp((0, .85, 0), (0, 0, 0), 1, q); cyl(.032, 2.05, (0, 0, 1.0), pbr('pole', '#E8EDF8', .25, metal=.5), .01, par=F); ball(.06, (0, 0, 2.05), gloss('gold'), F)
        NX, NZ = 28, 20; me = bpy.data.meshes.new('flag'); me.from_pydata([(0, 0, 0)] * ((NX + 1) * (NZ + 1)), [], [(a * (NZ + 1) + b, (a + 1) * (NZ + 1) + b, (a + 1) * (NZ + 1) + b + 1, a * (NZ + 1) + b + 1) for a in range(NX) for b in range(NZ)]); FL = bpy.data.objects.new('flag', me); bpy.context.collection.objects.link(FL); FL.parent = F; me.materials.append(cloth('#FFFFFF')); me.materials.append(cloth('#1B2A57'))
        for p in me.polygons: a, b = p.index // NZ, p.index % NZ; p.material_index = (a // 4 + b // 4) % 2; p.use_smooth = True
        d = FL.modifiers.new('t', 'SOLIDIFY'); d.thickness = .015; flags.append(me)
    S = grp((1.45, 2.5, 2.72), (0, 0, -8), 1.06); gold2 = pbr('gold2', '#F3B52E', .2, metal=.7, coat=.6); cyl(1.5, .4, (0, 0, 0), gloss('blue'), .1, (90, 0, 0), S, v=120); torus(1.42, .13, (0, -.2, 0), gold2, (90, 0, 0), S); cyl(1.3, .1, (0, -.18, 0), pbr('face', '#F6F9FF', .25, coat=.6), .02, (90, 0, 0), S, v=120); cyl(.16, .35, (0, 0, 1.68), gold2, .04, par=S); knob = cyl(.26, .2, (0, 0, 1.92), gold2, .05, par=S); q = grp((0, 0, 0), (0, 38, 0), 1, S); cyl(.1, .25, (0, 0, 1.66), gold2, .03, par=q); cyl(.17, .14, (0, 0, 1.82), gold2, .04, par=q)
    for i in range(12): q = grp((0, -.25, 0), (0, i * 30, 0), 1, S); box((.07, .04, .24 if i % 3 == 0 else .13), (0, 0, 1.12), gloss('ink' if i % 3 == 0 else 'sky'), .01, par=q)
    wed = [slab([(0, 0), (1.0 * math.sin(math.radians(a)), 1.0 * math.cos(math.radians(a))), (1.0 * math.sin(math.radians(a + 10.4)), 1.0 * math.cos(math.radians(a + 10.4)))], .02, (0, -.24, 0), pbr('wed', '#BFD2FE', .4), par=S, bev=0) for a in range(0, 360, 10)]
    sec = grp((0, -.3, 0), (0, 0, 0), 1, S); box((.075, .04, 1.2), (0, 0, .42), gloss('coral'), .02, par=sec); cyl(.12, .09, (0, -.31, 0), gloss('coral'), .02, (90, 0, 0), S)
    # runner
    P = grp((.72, -.15, .54), (0, 0, 52), 1.12); k = skin('b'); shirt = cloth('#EEF2FF'); trou = cloth('#233E8B'); vest = cloth('#2158D9'); shoe = gloss('coral')
    B = grp((0, 0, .84), (0, 0, 0), 1, P); torso([(-.1, .26, .2, 0), (.1, .29, .21, 0), (.4, .36, .235, 0), (.6, .36, .23, 0), (.73, .27, .185, .01), (.81, .15, .14, .02)], vest, B); torso([(-.2, .24, .2, 0), (-.08, .285, .22, 0), (.03, .28, .215, 0)], trou, B); shoulders(B, .325, .6, .125, shirt); cyl(.115, .26, (0, .02, .86), k, .02, par=B)
    for x in (-1, 1): slab([(0, 0), (x * .17, .09), (x * .18, .0), (x * .07, -.13)], .028, (x * .012, -.185, .76), shirt, (68, 0, x * 12), B, .014)
    tie = Limb(ZERO, (.045, .06, .07, .035), cloth('gold'), B); H = Head2(B, (0, -.04, 1.29), 1.2, tone='b', hair='#1D1512', style='curly', iris='#3A2213')
    legs = [Limb(ZERO, (.155, .13, .105, .085), trou, P) for _ in (0, 1)]; feet = [grp((0, 0, 0), (0, 0, 0), 1.12, P) for _ in (0, 1)]
    for f in feet: ell((.095, .19, .085), (0, -.07, .0), shoe, f, seg=28); box((.17, .36, .05), (0, -.07, -.065), gloss('white'), .022, par=f); ell((.075, .075, .07), (0, .03, .06), shirt, f, seg=16); [box((.12, .025, .02), (0, -.11 - i * .045, .078 - i * .012), gloss('white'), .008, (20, 0, 0), f) for i in (0, 1)]
    arms = [Limb(ZERO, (.125, .115, .095, .075), shirt, B) for _ in (0, 1)]; hands = [fist(k, B, s) for s in (1, -1)]
    for q in hands: q.scale = (1.15,) * 3
    puffs = [(ball(.1, (0, 0, 0), pbr('puff', '#FFFFFF', 1, alpha=.5)), i) for i in range(12)]; bur = Burst(38, (.8, 1.1, 2.3), 2.1, seed=5, dy=(-.25, .3))
    N = 7
    def up(t):
        cam.up(t); roll = STEP * (t - .5) + 45; W.rotation_euler = (0, math.radians(-roll), 0); rel = lambda a: (a - roll + 180) % 360 - 180
        for q, a in props: z = pop(cl((20.5 - abs(rel(a))) / 5)) if rel(a) > 0 else ease((20.5 + rel(a)) / 5); sc3(q, z)
        for f, a in signs: u = cl((2.5 - rel(a)) / 5.5); f.rotation_euler = (0, 0, math.pi * ease(u)); f.scale = (1 + .3 * math.sin(math.pi * u),) * 3
        a = math.radians(360 * t); sec.rotation_euler = (0, a, 0); S.location.z = 2.72 + .03 * wave(t); S.rotation_euler = (0, math.radians(1.6 * wave(t, 6)), math.radians(-8)); knob.location.z = 1.92 - .05 * max(0, wave(t, 6))
        for i, w_ in enumerate(wed): w_.hide_render = (i + 1) / 36 > t
        # one big jump at the half-way point
        ju = cl((t - .415) / .17); air = math.sin(math.pi * ju); J = ease(min(1, 4 * ju, 4 * (1 - ju))); crouch = math.exp(-((t - .405) / .02) ** 2) + math.exp(-((t - .6) / .022) ** 2); joy = hold(t, .42, .5, .75, .9)
        bob = (abs(math.sin(TAU * N * t + .5)) * .13) * (1 - J) - .1 * crouch; hz = bob + .62 * air; B.location.z = .84 + hz; B.rotation_euler = (math.radians(15 - 9 * J + 8 * crouch), 0, math.radians(9 * wave(t, N) * (1 - J)))
        H.g.rotation_euler = (math.radians(-9 + 3 * wave(t, 2 * N) - 6 * joy), math.radians(4 * wave(t, 2)), math.radians(-24 - 6 * wave(t, N) - 8 * joy)); H.face(blinkat(t, .2, .72), (-.2 - .3 * joy, .1), .4 + .6 * joy, .1 + .3 * joy)
        for i, x in enumerate((-1, 1)):
            ph = TAU * (N * t + i * .5); th = 10 + 48 * math.sin(ph); kn = 16 + 88 * max(0, math.cos(ph - .35)); th = math.radians(th + ((74 if i else -48) - th) * J); kn = math.radians(kn + ((38 if i else 34) - kn) * J)
            hip = V((x * .135, 0, .74 + hz)); d = lambda a: V((0, -math.sin(a), -math.cos(a))); knee = hip + d(th) * .39; an = knee + d(th - kn) * .37; legs[i].set([hip, hip.lerp(knee, .55), knee.lerp(an, .12), an]); feet[i].location = an + V((0, 0, -.055)); feet[i].rotation_euler = (min(.5, -(th - kn) * .85 - .05), 0, 0)
            s = -math.sin(ph); sh = V((x * .33, 0, .61)); a = math.radians(-14 + 50 * s); fa = a + math.radians(98 + 12 * s); up_ = V((x * .1, -math.sin(a) * .29, -math.cos(a) * .29)); el = sh + up_; wr = el + V((-x * .1, -math.sin(fa) * .27, -math.cos(fa) * .27))
            p = [sh, sh.lerp(el, .6), el, wr]; b = [sh, sh + V((x * .2, -.02, .06)), sh + V((x * .36, -.05, .17)), sh + V((x * .5, -.1, .46))]; p = mix(p, b, J if i == 0 else J * .97); arms[i].set(p); hd = (p[3] - p[2]).normalized(); hands[i].location = p[3]; hands[i].rotation_euler = hd.to_track_quat('-Z', 'Y').to_euler()
        fl = .07 * wave(t, 2 * N); tie.set([(0, -.215, .72), (.02, -.3, .56), (.12 + fl * .5, -.3, .44 + .12 * J), (.28, -.2 + fl, .42 + fl + .25 * J)])
        for me in flags:
            for a in range(29):
                i = a / 4; k_ = TAU * 8 * t - i * .85
                for b in range(21): me.vertices[a * 21 + b].co = (-.02 - i * .15, .16 * (i / 7) ** .7 * math.sin(k_), 1.2 + b * .039 - .012 * i + .035 * (i / 7) * math.sin(k_ - .6))
            me.update()
        for o, i in puffs:
            u = (t * 5 + i / 12) % 1; land = cl((t - .59) / .1)
            if i % 2 and 0 < land < 1: o.location = (.75 + (i - 6) * .13 * land ** .5 * 1.2, -.6, .6 + .25 * land); sc3(o, .13 * math.sin(math.pi * land ** .6) * 9)
            else: o.location = (.45 - u * .95, -.55 + .1 * math.sin(i * 5), .6 + u * .28 - u * u * .2); sc3(o, (1 - J) * .75 * math.sin(math.pi * u ** .6) * (.55 + .1 * (i % 4)))
        bur.up(t, .47, .8)
    return up

class Bot:
    """The Marginova robot from the top of the home page."""
    def __init__(s, loc, rot, size):
        B = s.g = grp(loc, rot, size); wh = gloss('#F4F6FC', .2); bl = gloss('#1D4FD0', .22); sk = gloss('sky', .25); gd = gloss('gold', .22); eye = glow('#8CD0FF', 1.6); w = dict(par=B)
        H = s.h = grp((0, 0, .18), (0, 0, 0), 1, B); hw = dict(par=H); box((1.12, .86, .84), (0, 0, .52), wh, .3, seg=10, **hw); box((.92, .12, .6), (0, -.4, .52), pbr('visor', '#07113A', .06, coat=1), .14, seg=10, **hw)
        s.eyes = []; s.arcs = []
        for x in (-1, 1):
            e = grp((x * .2, -.47, .56), (0, 0, 0), 1, H); ell((.068, .02, .1), (0, 0, 0), eye, e, seg=28); ell((.022, .012, .026), (.022, -.018, .045), glow('#FFFFFF', 2), e, seg=14); s.eyes.append(e); a = grp((x * .2, -.475, .55), (0, 0, 0), 1, H); Limb([(-.085, 0, -.02), (0, 0, .06), (.085, 0, -.02)], (.021, .024, .021), eye, a); s.arcs.append(a)
            cyl(.18, .13, (x * .6, 0, .52), bl, .04, (0, 90, 0), **hw); torus(.13, .03, (x * .665, 0, .52), gd, (0, 90, 0), H)
        s.smile = Limb([(-.085, -.47, .37), (0, -.475, .325), (.085, -.47, .37)], (.015, .019, .015), eye, H); s.laugh = grp((0, -.465, .37), (0, 0, 0), 1, H); slab([(.1 * math.cos(math.radians(a)), .1 * math.sin(math.radians(a))) for a in range(180, 361, 12)], .02, (0, 0, 0), eye, par=s.laugh, bev=.008)
        cyl(.03, .22, (0, 0, 1.02), sk, .006, **hw); s.tip = ball(.09, (0, 0, 1.17), glow('gold', .5), H); cyl(.14, .16, (0, 0, .13), sk, .03, **w)
        loft([(-.62, .12, .11, 0), (-.54, .28, .25, 0), (-.3, .41, .34, 0), (-.05, .4, .33, 0), (.08, .28, .24, 0), (.13, .16, .15, 0)], wh, B); o = torus(.4, .035, (0, 0, -.33), bl, par=B); o.scale = (1.02, .86, 1); mlogo(grp((0, -.345, -.1), (8, 0, 0), .3, B))
        s.arm = [Limb([(0, 0, 0)] * 3, (.08, .075, .07), wh, B) for _ in (0, 1)]; [ell((.13, .12, .13), (x * .41, 0, 0), bl, B, seg=24) for x in (-1, 1)]; s.elb = [ell((.085,) * 3, (0, 0, 0), sk, B, seg=20) for _ in (0, 1)]; s.hand = [grp((0, 0, 0), (0, 0, 0), 1, B) for _ in (0, 1)]
        for h, x in zip(s.hand, (-1, 1)): ell((.125, .1, .135), (0, 0, 0), bl, h, seg=28); ell((.05, .05, .075), (-x * .1, -.04, .06), bl, h, (0, -x * 35, 0), seg=18)
        s.leg = []
        for x in (-1, 1): q = grp((x * .17, 0, -.55), (0, 0, 0), 1, B); cyl(.095, .3, (0, 0, -.12), sk, .02, par=q); ell((.13, .17, .1), (0, -.04, -.3), bl, q, seg=24); s.leg.append(q)
        s.jet = [torus(.13, .02, (0, 0, 0), glow('#8CD0FF', 2.6), par=B) for _ in (0, 1)]
    def pose(s, i, hand, bend):
        x = (-1, 1)[i]; sh = V((x * .43, 0, 0)); h = V(hand); el = sh.lerp(h, .5) + V(bend); d = (h - el).normalized(); s.arm[i].set([sh, el, h - d * .06]); s.arm[i].sp.bezier_points[1].handle_left_type = s.arm[i].sp.bezier_points[1].handle_right_type = 'VECTOR'; s.elb[i].location = el; s.hand[i].location = h; s.hand[i].rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    def sway(s, sw):
        for v, c in zip(s.hair.data.vertices, s.h0):
            k = ease((.05 - c.z) / .75); v.co = (c.x + sw * 1.4 * k, c.y - abs(sw) * .3 * k, c.z)
        s.hair.data.update()
    def face(s, joy, blink):
        for e in s.eyes: e.scale = (1, 1, max(.08, 1 - blink)); e.hide_render = joy > .5; [setattr(c, 'hide_render', joy > .5) for c in e.children]
        for a in s.arcs: [setattr(c, 'hide_render', joy <= .5) for c in a.children]
        s.smile.o.hide_render = joy > .5; [setattr(c, 'hide_render', joy <= .5) for c in s.laugh.children]

def student():
    lk = (0, 0, 2.02); shot_setup('ice', focus=(.9, -.3, 2.1), cam=(0, -11.3, 3.7), look=lk, shift=-.145); light(); cam = Cam(lk); k = skin('c'); page = pbr('page', '#FFF6E0', .8, bump=.5, bscale=30)
    for i, (c, w, a, h) in enumerate((('blue', 2.5, 5, .42), ('gold', 2.25, -7, .38), ('coral', 2.35, 4, .36))):
        z = (0, .43, .82)[i]; g = grp((1.25, .1, z), (0, 0, a))
        for zz in (.03, h - .03): box((w, 1.65, .06), (0, 0, zz), gloss(c, .3), .025, par=g)
        box((.09, 1.65, h), (-w / 2 + .03, 0, h / 2), gloss(c, .3), .03, par=g); box((w - .16, 1.52, h - .1), (.02, 0, h / 2), page, .01, par=g); box((.3, .02, .16), (.5, -.775, h / 2), gloss('white'), .01, par=g)
    P = grp((1.32, .2, 1.18), (0, 0, -14), 1.2); hood = cloth('#F0AE1B'); jean = cloth('#2B4FA8'); T = grp((0, 0, 0), (0, 0, 0), 1, P)
    torso([(.0, .36, .28, 0), (.2, .4, .3, 0), (.5, .41, .29, 0), (.76, .4, .26, .01), (.92, .29, .2, .02), (.99, .18, .16, .03)], hood, T); shoulders(T, .35, .74, .15, hood); torus(.21, .09, (0, .05, .93), hood, (14, 0, 0), T); cyl(.12, .25, (0, .02, 1.0), k, .02, par=T); mlogo(grp((0, -.292, .52), (-3, 0, 0), .24, T))
    for x in (-1, 1): Limb([(x * .07, -.24, .9), (x * .1, -.31, .79), (x * .09, -.315, .67)], (.014,) * 3, gloss('white'), T)
    H = Head2(T, (0, -.05, 1.4), 1.2, tone='c', hair='#6B3A20', style='long', iris='#2E6E8E'); capm = pbr('cap', '#1E3A8A', .5, sheen=.5); cap = grp((0, .05, .42), (-7, 4, 0), .9, H.g); cyl(.4, .26, (0, 0, .02), capm, .03, r2=.36, par=cap); box((1.05, 1.05, .055), (0, 0, .17), capm, .02, (0, 0, 40), cap); cyl(.045, .04, (0, 0, .21), gloss('gold'), .01, par=cap); tas = Limb(ZERO, (.014,) * 4, gloss('gold'), cap); tb = cyl(.05, .22, (0, 0, 0), gloss('gold'), .01, r2=.02, par=cap)
    legs = [Limb(ZERO, (.17, .155, .125, .1), jean, P) for _ in (0, 1)]; feet = [grp((0, 0, 0), (0, 0, 0), 1.1, P) for _ in (0, 1)]
    for f in feet: ell((.105, .2, .095), (0, -.09, 0), gloss('white'), f, seg=28); box((.19, .38, .05), (0, -.08, -.075), gloss('blue'), .022, par=f); [box((.12, .028, .02), (0, -.12 - i * .05, .088 - i * .012), gloss('blue'), .008, (18, 0, 0), f) for i in (0, 1)]
    L = grp((.02, -.6, .3), (0, 0, 0), .9, P); metal = pbr('alu', '#C9D3E6', .26, metal=.8); box((1.0, .68, .045), (0, .06, 0), metal, .02, par=L); q = grp((0, -.28, .02), (-26, 0, 0), 1, L); box((1.0, .045, .6), (0, 0, .3), metal, .03, par=q, seg=6); mlogo(grp((0, -.03, .31), (0, 0, 0), .25, q))
    arms = [Limb(ZERO, (.145, .135, .11, .09), hood, P) for _ in (0, 1)]; hands = [hand(k, P, 1, .15), hand(k, P, -1, .7)]
    for q in hands: q.scale = (1.15,) * 3
    bot = Bot((-.78, -.25, 1.82), (0, 0, 16), .92)
    # the lesson on a light screen that fills up as they learn
    A = grp((-.78, 1.0, 3.62), (0, 0, 10), .86); box((1.5, .07, .98), (0, 0, 0), pbr('holo', '#DDE8FF', .1, alpha=.8, coat=1), .1, par=A, seg=8); hb = [box((.17, .1, 1), (-.45 + i * .25, -.08, 0), gloss(c, .2), .03, par=A) for i, c in enumerate(('blue', 'sky', 'blue', 'gold'))]; pl = grp((.52, -.09, .1), (0, 0, 0), 1, A); cyl(.17, .06, (0, 0, 0), gloss('coral', .2), .02, (90, 0, 0), pl); slab([(-.05, -.08), (.09, 0), (-.05, .08)], .03, (0, -.05, 0), gloss('white'), par=pl, bev=.012); box((1.24, .03, .06), (0, -.05, -.38), gloss('white'), .02, par=A); prog = box((1, .045, .066), (0, -.055, -.38), gloss('mint', .2), .02, par=A)
    it = []; bulb = grp((2.55, .7, 3.55), (0, 0, 0), 1.15); lbm = pbr('lb', '#FFD75A', .12, glow=.2, coat=1); ell((.22, .22, .24), (0, 0, .06), lbm, bulb); cyl(.11, .16, (0, 0, -.21), pbr('alu2', '#B8C4DC', .3, metal=.7), .02, par=bulb); rays = [(grp((0, 0, .06), (0, -75 + i * 37.5, 0), 1, bulb), i) for i in range(5)]
    for r_, i in rays: box((.045, .045, .16), (0, 0, .42), glow('gold', 1), .02, par=r_)
    c1 = grp((2.72, -.1, 2.35)); gm = pbr('coin', '#F6B42A', .2, metal=.75, coat=.6); cyl(.25, .1, (0, 0, 0), gm, .025, (90, 0, 0), c1); mlogo(grp((0, -.06, 0), (0, 0, 0), .24, c1)); torus(.21, .018, (0, -.05, 0), gm, (90, 0, 0), c1); star = star2(.2, 'gold', .1); star.parent = None
    M = .52; tgt = V((.2, -.62, 2.5)); bur = Burst(26, (.2, .3, 2.6), 1.35, seed=9, dy=(-.1, .5))
    def up(t):
        cam.up(t); hi = hold(t, .4, .5, .56, .66); joy = hold(t, .42, .5, .76, .88); wind = hold(t, .34, .41, .43, .48); hop = .05 * abs(math.sin(TAU * 1.5 * (t - .52) / .24)) * hold(t, .52, .55, .7, .76)
        br = wave(t, 2) * .01; T.location.z = br + hop; T.rotation_euler = (math.radians(3 - 4 * joy), math.radians(-6 * hi), math.radians(-10 * hi)); see = hold(t, .3, .4, .64, .78)
        H.g.rotation_euler = (math.radians(9 - 13 * joy + 1.5 * wave(t, 5) * (1 - joy)), math.radians(4 * wave(t, 2, .2) + 6 * joy), math.radians(-4 + 5 * wave(t, 1, .4) - 14 * see)); H.face(blinkat(t, .15, .33, .86), (-.5 * see + .3 * wave(t, 2) * (1 - see), -.5 * (1 - see) + .15 * see), .38 + .62 * joy, .75 + .25 * joy, .06 * wave(t, 4) * joy)
        sw = .05 * wave(t, 1, .1) + .07 * math.sin(TAU * 4 * (t - .5)) * hold(t, .48, .54, .6, .85)
        H.sway(sw)
        tas.set([(0, 0, .21), (.3, -.28, .215), (.55, -.51, .12), (.57 + sw * 1.6, -.53, -.08)]); tb.location = (.57 + sw * 2, -.53, -.18); tb.rotation_euler = (0, -sw * 2, 0)
        bpy.context.view_layer.update(); Pi = P.matrix_world.inverted()
        for i, x in enumerate((-1, 1)):
            s = .16 * wave(t, 2, i * .5); hip = V((x * .19, -.05, .12)); kn = V((x * .27, -.84, .1)); an = V((x * .27, -.96 - s, -.46 + abs(s) * .15)); legs[i].set([hip, hip.lerp(kn, .55), kn, an]); feet[i].location = an + V((0, -.03, -.08)); feet[i].rotation_euler = (-s * 1.2 - .05, 0, 0)
            f = hi if i == 0 else joy; ty = max(0, wave(t, 11, i * .5)) * .045 * (1 - f); wr = V((x * .25 + .04 * wave(t, 3, i * .3) * (1 - f), -.58, .42 + ty)); sh = V((x * .36, .01, .75 + br + hop)); a = [sh, V((x * .53, -.1, .5)), V((x * .49, -.36, .4)), wr + V((0, .1, 0))]
            if i == 0: h_ = Pi @ (tgt + V((.12 + .22 * wind, -.0, -.1 - .1 * wind))); b = [sh, sh.lerp(h_, .3) + V((-.05, -.05, -.08)), sh.lerp(h_, .6) + V((-.05, -.05, -.07)), h_]
            else: b = [sh, sh + V((.2, -.08, -.02)), sh + V((.34, -.16, .16)), sh + V((.27, -.2, .5 + .06 * wave(t, 6)))]
            p = mix(a, b, f); w0, w1 = V(a[3]), V(b[3]); sf = math.sin(math.pi * f); p[3] = V((w0.x + (w1.x - w0.x) * f + x * .2 * sf, w0.y + (w1.y - w0.y) * f ** 3 + .1 * sf, w0.z + (w1.z - w0.z) * f ** .55)); p[2] += V((x * .1, .06, 0)) * sf; arms[i].set(p); d = (p[3] - p[2]).normalized(); hands[i].location = p[3] + d * .01
            e1 = V((-1.36, 0, -x * .17)); e2 = V((-math.pi + .1, -.25, .3)) if i == 0 else V((-math.pi + .1, .2, 0)); hands[i].rotation_euler = e1.lerp(e2, f ** .25)
        g = bot.g; g.location = (-.78 + .06 * hi - .06 * wind, -.25, 1.82 + .07 * wave(t, 2, .3) * (1 - hi) + .1 * joy); g.rotation_euler = (0, math.radians(3 * wave(t, 2, .1) + 4 * hi - 5 * wind), math.radians(14 + 5 * wave(t, 1, .5) + 14 * see)); bot.h.rotation_euler = (math.radians(3 * wave(t, 2, .2) - 5 * joy), math.radians(6 * wave(t, 2, .4) * (1 - hi) + 3 * hi), math.radians(12 * wave(t, 1, .1) * (1 - see) + 12 * see))
        bpy.context.view_layer.update(); Gi = g.matrix_world.inverted(); point = V((.72, -.22, .42 + .06 * wave(t, 4))); five = Gi @ (tgt + V((-.1 - .24 * wind, 0, -.06 * wind))); hr = point.lerp(five, hi); bot.pose(1, hr, V((.06, -.02, -.16)))
        wv = .12 * wave(t, 5); cheer = V((-.72 + wv * .5, -.15, .52)); rest = V((-.66, -.22, -.3 + .05 * wave(t, 2))); bot.pose(0, rest.lerp(cheer, max(joy, 1 - span(t, .1, .2) if t < .5 else span(t, .94, 1)) if False else joy), V((-.12, .02, -.06))); bot.face(joy, blinkat(t, .1, .27, .9))
        for i, q in enumerate(bot.leg): q.rotation_euler = (math.radians(12 * wave(t, 2, i * .3) - 8), math.radians((-1, 1)[i] * 10 * joy), 0)
        for i, j_ in enumerate(bot.jet): u = (t * 6 + i * .5) % 1; j_.location = (0, 0, -1.0 - .25 * u); sc3(j_, (.5 + .9 * u) * (1 - u ** 4))
        A.location.z = 3.62 + .05 * wave(t, 1, .2); A.rotation_euler = (0, 0, math.radians(10 + 5 * wave(t, 1, .6))); back = 1 - span(t, .9, 1)
        for i, (b, e) in enumerate(zip(hb, (.28, .42, .52, .72))): q = .08 + (e - .08) * pop((t - .05 - i * .09) / .13) * back; b.scale.z = q; b.location.z = -.3 + q / 2
        w = .06 + 1.16 * span(t, .03, .47) * back; prog.scale.x = w; prog.location.x = -.61 + w / 2; sc3(pl, 1 + .1 * wave(t, 4))
        on = hold(t, .47, .51, .82, .92); lbm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .15 + 1.0 * on; bulb.location.z = 3.55 + .07 * wave(t, 1, .8); bulb.rotation_euler = (0, math.radians(10 * wave(t, 2)), 0); sc3(bulb, 1.05 + .25 * hold(t, .47, .52, .54, .62))
        for r_, i in rays: k_ = on * (.85 + .15 * wave(t, 6, i * .3)); [setattr(c, 'scale', (max(k_, .001),) * 3) or setattr(c, 'hide_render', k_ < .02) for c in r_.children]
        c1.location.z = 2.35 + .1 * wave(t, 1, .5); c1.rotation_euler = (0, 0, TAU * (span(t, .5, .8)) + math.radians(20 * wave(t, 1, .3))); bur.up(t, .5, .82); star.location = (-.02, -.4, 2.75 + .5 * span(t, .5, .64)); sc3(star, 1.2 * pop((t - .49) / .07) * (1 - span(t, .68, .76))); star.rotation_euler = (math.pi / 2, 0, .4 * wave(t, 3))
    return up
FILMS = dict(analyst=(analyst, 144), runner=(runner, 144), student=(student, 144))
if __name__ == '__main__':
    import time
    n = sys.argv[1]; f, N = FILMS[n]; lib.SPP = int(sys.argv[3]); lib.RES = tuple(map(int, sys.argv[4].split('x'))); out = sys.argv[5]; up = f(); sc = bpy.context.scene; sc.cycles.adaptive_threshold = .03
    a = sys.argv[2]; fr = list(range(N)) if a == 'all' else [int(x) for x in a.split(',')]; os.makedirs(f'{out}/{n}', exist_ok=True)
    for i in fr:
        p = f'{out}/{n}/{i:03d}.png'
        if a == 'all' and os.path.exists(p): continue
        t0 = time.time(); up(i / N); shoot(p); print('OK', n, i, round(time.time() - t0, 1), flush=True)
