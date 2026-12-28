# Draws the 3D scenes with Blender's Python module (pip install bpy). Usage: python run.py s1,s2,s3 [scene names]. FONT must be a bold .ttf.
import os
FONT = os.environ.get('FONT', '/tmp/th/outfit700.ttf')
import bpy, math, random, sys
from mathutils import Vector
C = dict(blue='#2158D9', sky='#6E97F2', ice='#C9D9FD', pale='#E9EFFD', white='#FFFFFF', gold='#F0AE1B', cream='#FFE9B0', ink='#16264F', coral='#F2644B', mint='#3FBF9B', grey='#AAB6D3')
def lin(h):
    h = C.get(h, h).lstrip('#'); v = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v) + (1,)
_m = {}
def mat(c, rough=.38, metal=0, glass=0, glow=0):
    k = (c, rough, metal, glass, glow)
    if k in _m: return _m[k]
    m = bpy.data.materials.new(str(k)); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(c); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = glass
    if glass: b.inputs['IOR'].default_value = 1.2
    if glow: b.inputs['Emission Color'].default_value = lin(c); b.inputs['Emission Strength'].default_value = glow
    if not glass and not metal: b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .2
    _m[k] = m; return m
def clear(c='white', a=.22):
    m = mat(c, .08); m = m.copy(); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; return m
def fin(o, c, bev=0, smooth=True, seg=4, **k):
    o.data.materials.append(mat(c, **k) if isinstance(c, str) else c)
    if bev:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = seg; md.limit_method = 'ANGLE'; md.angle_limit = .6
    if smooth and o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
        if bev: md = o.modifiers.new('w', 'WEIGHTED_NORMAL')
    return o
def place(o, loc, rot=(0, 0, 0), sc=None, par=None):
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    if sc: o.scale = sc
    if par: o.parent = par
    return o
def grp(loc=(0, 0, 0), rot=(0, 0, 0), s=1, par=None):
    o = bpy.data.objects.new('g', None); bpy.context.collection.objects.link(o); return place(o, loc, rot, (s, s, s), par)
def box(size, loc, c='blue', bev=.08, rot=(0, 0, 0), par=None, **k):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return place(fin(o, c, bev, **k), loc, rot, None, par)
def cyl(r, h, loc, c='blue', bev=.05, rot=(0, 0, 0), par=None, v=72, r2=None, **k):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, vertices=v)
    return place(fin(bpy.context.object, c, bev, **k), loc, rot, None, par)
def ball(r, loc, c='gold', par=None, sc=None, **k):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24); return place(fin(bpy.context.object, c, 0, **k), loc, (0, 0, 0), sc, par)
def torus(R, r, loc, c='gold', rot=(0, 0, 0), par=None, **k):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=80, minor_segments=20); return place(fin(bpy.context.object, c, 0, **k), loc, rot, None, par)
def tube(pts, r, c='blue', par=None, cyclic=False, smooth=True, **k):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 8; cu.use_fill_caps = True; cu.resolution_u = 16
    s = cu.splines.new('BEZIER' if smooth else 'POLY')
    if smooth:
        s.bezier_points.add(len(pts) - 1)
        for p, q in zip(s.bezier_points, pts): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
    else:
        s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_cyclic_u = cyclic; o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); cu.materials.append(mat(c, **k)); o.parent = par; return o
def slab(pts, depth, loc, c='blue', rot=(90, 0, 0), par=None, bev=.05, holes=(), **k):
    cu = bpy.data.curves.new('s', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth / 2; cu.bevel_depth = bev; cu.bevel_resolution = 4
    for ps in [pts, *holes]:
        s = cu.splines.new('POLY'); s.points.add(len(ps) - 1); s.use_cyclic_u = True
        for p, q in zip(s.points, ps): p.co = (q[0], q[1], 0, 1)
    o = bpy.data.objects.new('s', cu); bpy.context.collection.objects.link(o); cu.materials.append(mat(c, **k)); return place(o, loc, rot, None, par)
_f = None
def text(s, size, loc, c='white', rot=(90, 0, 0), par=None, ex=.04, al='CENTER', **k):
    global _f
    _f = _f or bpy.data.fonts.load(FONT)
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = s; cu.font = _f; cu.size = size; cu.extrude = ex; cu.bevel_depth = .012; cu.align_x = al; cu.align_y = 'CENTER'
    o = bpy.data.objects.new('x', cu); bpy.context.collection.objects.link(o); cu.materials.append(mat(c, **k)); return place(o, loc, rot, None, par)
def ring(n, R, a0=0, a1=360): return [(R * math.cos(math.radians(a0 + (a1 - a0) * i / n)), R * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n)]

# ---- things used in several scenes
def coin(loc, rot=(0, 0, 0), r=.42, par=None, c='gold'):
    g = grp(loc, rot, 1, par); cyl(r, .13, (0, 0, 0), c, .03, par=g, metal=.35, rough=.28); torus(r * .8, .022, (0, 0, .066), c, par=g, metal=.35, rough=.28); return g
def coins(loc, n, r=.42, par=None, seed=1):
    random.seed(seed)
    for i in range(n): coin((loc[0] + random.uniform(-.04, .04), loc[1] + random.uniform(-.04, .04), loc[2] + .07 + i * .14), (0, 0, random.uniform(0, 90)), r, par)
def paper(loc, rot=(0, 0, 0), s=1, par=None, kind='bars', head='blue', bg='white'):
    """A sheet that faces the camera (stands in XZ)."""
    g = grp(loc, rot, s, par); box((2.1, .07, 2.8), (0, 0, 1.4), bg, .03, par=g); box((1.1, .03, .17), (-.35, -.05, 2.5), head, .015, par=g)
    if kind == 'bars':
        for i, h in enumerate((.45, .7, .55, 1.0)): box((.28, .06, h), (-.63 + i * .42, -.06, .95 + h / 2), 'gold' if i == 3 else ('blue', 'sky', 'blue')[i], .02, par=g)
        for i in range(2): box((1.6 - i * .5, .03, .09), (-.05 - i * .25, -.05, .6 - i * .24), 'ice', .01, par=g)
    elif kind == 'lines':
        for i in range(7): box(((1.6, 1.45, 1.6, 1.2, 1.55, 1.4, .9)[i], .03, .1), ((1.6, 1.45, 1.6, 1.2, 1.55, 1.4, .9)[i] / 2 - .82, -.05, 2.1 - i * .28), 'gold' if i == 3 else 'ice', .01, par=g)
    elif kind == 'table':
        for i in range(6): box((.8, .03, .1), (-.42, -.05, 2.08 - i * .32), 'grey' if i % 2 else 'sky', .01, par=g); box((.4, .03, .1), (.6, -.05, 2.08 - i * .32), 'gold' if i == 5 else 'blue', .01, par=g)
    return g
def person(loc, c='blue', s=1, rot=(0, 0, 0), par=None, skin=None):
    g = grp(loc, rot, s, par); cyl(.44, 1.05, (0, 0, .55), c, .12, r2=.27, par=g); ball(.33, (0, 0, 1.4), skin or c, g); return g
def robot(loc, rot=(0, 0, 0), s=1, par=None, wave=False):
    g = grp(loc, rot, s, par); w = dict(par=g)
    box((1.5, 1.15, 1.15), (0, 0, 2.15), 'white', .28, **w); box((1.16, .12, .72), (0, -.56, 2.15), 'ink', .16, **w)
    for x in (-.28, .28): cyl(.13, .06, (x, -.64, 2.2), 'gold', .02, (90, 0, 0), glow=1.2, **w)
    cyl(.05, .35, (0, 0, 2.9), 'sky', .01, **w); ball(.14, (0, 0, 3.12), 'gold', **w); cyl(.22, .2, (0, 0, 1.5), 'sky', .03, **w)
    box((1.25, .95, 1.15), (0, 0, .88), 'blue', .26, **w); box((.6, .08, .4), (0, -.47, .98), 'ice', .06, **w)
    for x in (-1, 1):
        cyl(.17, .16, (x * .82, 0, 2.15), 'sky', .04, (0, 90, 0), **w)
        up = wave and x > 0
        tube([(x * .6, 0, 1.2), (x * .95, -.1, 1.15 if not up else 1.35), (x * 1.05, -.35, .75 if not up else 1.95)], .13, 'sky', g); ball(.2, (x * 1.05, -.35, .72 if not up else 2.02), 'white', g)
        cyl(.2, .35, (x * .32, 0, .16), 'sky', .06, **w)
    return g
def glass(loc, rot=(0, 0, 0), s=1, par=None, c='gold'):
    """Magnifier facing the camera."""
    g = grp(loc, rot, s, par); torus(.95, .13, (0, 0, 0), c, (90, 0, 0), g); cyl(.9, .06, (0, 0, 0), clear('ice', .2), .01, (90, 0, 0), g); cyl(.14, 1.35, (1.18, 0, -1.18), 'blue', .05, (0, -45, 0), g); return g
def gear(loc, r, c, rot=(90, 0, 0), teeth=12, par=None, d=.5, turn=0):
    ps = []
    for i in range(teeth):
        a = 360 / teeth
        for f, R in ((-.30, r * .84), (-.19, r * 1.04), (.19, r * 1.04), (.30, r * .84)): t = math.radians(turn + a * (i + f)); ps.append((R * math.cos(t), R * math.sin(t)))
    return slab(ps, d, loc, c, rot, par, .05, [ring(40, r * .3)[::-1]])
def bubble(loc, w, h, c, tail=-1, par=None, rot=(0, 0, 0)):
    g = grp(loc, rot, 1, par); box((w, .3, h), (0, 0, 0), c, .14, par=g); slab([(0, .1), (.5, .1), (.05 if tail < 0 else .45, -.45)], .2, (tail * w * .32 - .25, 0, -h / 2), c, par=g, bev=.04); return g
def monitor(loc, rot=(0, 0, 0), s=1, par=None, scr='pale'):
    g = grp(loc, rot, s, par); box((3.3, .2, 2.1), (0, 0, 1.85), 'white', .1, par=g); box((3.0, .06, 1.8), (0, -.1, 1.85), scr, .05, par=g); box((.4, .15, .8), (0, .08, .5), 'grey', .04, par=g); box((1.3, .8, .1), (0, .05, .05), 'grey', .04, par=g); return g
def grid(loc, rot=(0, 0, 0), s=1, par=None, cols=5, rows=4, hot=(2, 1), head='blue', tall=0):
    g = grp(loc, rot, s, par)
    for c in range(cols):
        for r_ in range(rows):
            col = 'gold' if (c, r_) == hot else head if r_ == rows - 1 else 'ice' if c == 0 else 'white'; up = .35 if (c, r_) == hot else 0
            box((.92, .92, .3 + up), ((c - (cols - 1) / 2), r_ - (rows - 1) / 2, .15 + up / 2), col, .07, par=g)
    return g

BG = dict(ice=('#D5E1FE', '#D5E1FE'), sky=('#BFD2FE', '#BFD2FE'), gold=('#FFD982', '#FFD982'), cream=('#FFEFC9', '#FFEFC9'), white=('#EEF3FF', '#EEF3FF'), coral=('#FFD5CB', '#FFD5CB'), mint=('#CDEFE4', '#CDEFE4'))
def reset(bg='ice', cam=(0, -13, 4.6), look=(0, 0, 1.75), lens=48, shift=-.15):
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); global _f; _f = None
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.max_bounces = 5; sc.cycles.use_adaptive_sampling = True
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.9, .94, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    # seamless backdrop
    pr = [(-9, 0)] + [(6 + 4 * math.sin(math.radians(a)), 4 - 4 * math.cos(math.radians(a))) for a in range(0, 91, 6)] + [(10, 20)]
    vs = [(x, y, z) for x in (-40, 40) for y, z in [(-20, 0)] + pr]; n = len(vs) // 2
    me = bpy.data.meshes.new('bg'); me.from_pydata(vs, [], [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)]); o = bpy.data.objects.new('bg', me); bpy.context.collection.objects.link(o)
    m = mat(BG[bg][0], rough=.9); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 0; m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .1; fin(o, m)
    def area(loc, e, size, col=(1, 1, 1)):
        l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = col; q = bpy.data.objects.new('a', l); bpy.context.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-6, -7, 10), 950, 4, (1, .97, .92)); area((8, -6, 5), 260, 6, (.9, .95, 1)); area((3, 6, 9), 380, 5)
    c = bpy.data.cameras.new('c'); c.lens = lens; c.shift_x = shift; q = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(q); q.location = cam; q.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = q
SPP, RES = 32, (1120, 700)
def shoot(path): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
