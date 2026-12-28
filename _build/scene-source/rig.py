from lib import *
import lib
V = Vector
SKIN = {'a': '#E8A87C', 'b': '#B9764E', 'c': '#F2C09A'}
_mm = {}
def pbr(name, c, rough=.5, sheen=0, sub=0, coat=0, metal=0, bump=0, bscale=60, spec=.5, glow=0, alpha=1, wood=None):
    if name in _mm:
        try: _mm[name].name; return _mm[name]
        except ReferenceError: pass
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = lin(c); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = .4
    I['Subsurface Weight'].default_value = sub; I['Subsurface Radius'].default_value = (.12, .05, .03); I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .15; I['Specular IOR Level'].default_value = spec; I['Alpha'].default_value = alpha
    if glow: I['Emission Color'].default_value = lin(c); I['Emission Strength'].default_value = glow
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bscale; n.inputs['Detail'].default_value = 3; t = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(t.outputs['Object'], n.inputs['Vector']); q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .01; nt.links.new(n.outputs[0], q.inputs['Height']); nt.links.new(q.outputs[0], I['Normal'])
    if wood:
        t = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 9, 9); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 6; n.inputs['Distortion'].default_value = .8; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = lin(c); r.color_ramp.elements[1].color = lin(wood); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68
        nt.links.new(t.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs['Vector']); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], I['Base Color'])
    _mm[name] = m; return m
def skin(k): return pbr('skin' + k, SKIN[k], .42, sub=.22, coat=.08, spec=.4)
def cloth(c): return pbr('cloth' + c, C.get(c, c), .75, sheen=.35, bump=.35, bscale=90, spec=.25)
def hairm(c): return pbr('hair' + c, c, .36, coat=.25, spec=.6)
def gloss(c, r=.25): return pbr('gl' + c, C.get(c, c), r, coat=.5)
def ell(sc, loc, m, par=None, rot=(0, 0, 0), seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=seg, ring_count=seg // 2); o = bpy.context.object; o.data.materials.append(m if not isinstance(m, str) else gloss(m))
    for p in o.data.polygons: p.use_smooth = True
    return place(o, loc, rot, sc, par)
class Limb:
    """A tapered soft tube that can be re-posed each frame."""
    def __init__(s, pts, rad, m, par=None, order=3):
        cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = 8; cu.resolution_u = 14; cu.use_fill_caps = True; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1); s.sp = sp
        for p, r in zip(sp.bezier_points, rad): p.handle_left_type = p.handle_right_type = 'AUTO'; p.radius = r
        o = bpy.data.objects.new('l', cu); bpy.context.collection.objects.link(o); cu.materials.append(m); o.parent = par; s.o = o; s.set(pts)
    def set(s, pts):
        for p, q in zip(s.sp.bezier_points, pts): p.co = q
def lock(pts, r, m, par): return Limb(pts, [r * f for f in ((.55, 1, .8, .08) if len(pts) == 4 else (.7, 1, .08))], m, par)
def loft(rings, m, par=None, n=32):
    """rings: (z, rx, ry, yoff) -> smooth body"""
    vs = []; fs = []
    for z, rx, ry, yo in rings: vs += [(rx * math.copysign(abs(math.cos(a)) ** .85, math.cos(a)), yo + ry * math.copysign(abs(math.sin(a)) ** .85, math.sin(a)), z) for a in (2 * math.pi * i / n for i in range(n))]
    for k in range(len(rings) - 1): fs += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    fs += [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]
    me = bpy.data.meshes.new('b'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('b', me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 1; o.parent = par; return o
def hand(m, par, side=1, grip=.5):
    g = grp((0, 0, 0), (0, 0, 0), 1, par); ell((.085, .05, .1), (0, 0, -.06), m, g, seg=24)
    for i in range(4):
        x = -.056 + i * .037; L = (.1, .12, .115, .09)[i]; c = grip * .1
        Limb([(x, 0, -.12), (x * 1.1, -c * .7, -.12 - L * .55), (x * 1.1, -c * 1.7, -.12 - L * (1 - grip * .5))], (.024, .023, .019), m, g)
    Limb([(side * .06, -.01, -.03), (side * .115, -.04, -.08), (side * .11, -.07, -.135)], (.03, .027, .021), m, g); return g
def headshape(m, par, s=1.0, f=None, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=seg, ring_count=seg // 2); o = bpy.context.object
    for v in o.data.vertices:
        x, y, z = v.co; k = max(0, -z)
        x *= (1 - .2 * k ** 1.6) * (1 + .035 * math.exp(-((z + .25) / .3) ** 2)); y *= 1 - .16 * k ** 1.5
        if y < 0: y *= 1 - .05 * math.exp(-((z - .1) / .25) ** 2)
        v.co = (x * .42 * s, y * .42 * s, z * .46 * s)
    if f:
        import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not f(v.co)], context='VERTS'); bm.to_mesh(o.data); bm.free(); d = o.modifiers.new('t', 'SOLIDIFY'); d.thickness = .05; d.offset = 1; d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 1
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    o.parent = par; return o
def melt(objs, m, par, vox=.013):
    dg = bpy.context.evaluated_depsgraph_get(); vs, fs = [], []
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); M = o.matrix_local; b = len(vs); vs += [tuple(M @ v.co) for v in me.vertices]; fs += [tuple(i + b for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    for o in objs: bpy.data.objects.remove(o)
    me = bpy.data.meshes.new('hair'); me.from_pydata(vs, [], fs); q = bpy.data.objects.new('hair', me); bpy.context.collection.objects.link(q); me.materials.append(m)
    d = q.modifiers.new('r', 'REMESH'); d.mode = 'VOXEL'; d.voxel_size = vox; d.use_smooth_shade = True; d = q.modifiers.new('s', 'SMOOTH'); d.factor = .6; d.iterations = 5
    bpy.context.view_layer.update(); e = q.evaluated_get(bpy.context.evaluated_depsgraph_get()); n = bpy.data.meshes.new_from_object(e); q.modifiers.clear(); q.data = n
    for p in n.polygons: p.use_smooth = True
    q.parent = par; return q
class Head:
    def __init__(s, par, loc, tone='a', hair='#3A2418', style='short', iris='#5A3A1E', glasses=None, brow=None, smile=1):
        s.g = grp(loc, (0, 0, 0), 1, par); g = s.g; k = skin(tone); H = hairm(hair); dark = pbr('dk', '#1A1420', .3)
        headshape(k, g)
        for x in (-1, 1): ell((.05, .075, .1), (x * .42, .02, -.02), k, g, seg=20); ell((.03, .035, .055), (x * .445, -.03, -.02), pbr('ear' + tone, SKIN[tone], .6, sub=.3), g, seg=16)
        ell((.055, .06, .05), (0, -.43, -.055), k, g, seg=24)
        s.eyes = []; s.iris = []
        for x in (-1, 1):
            e = grp((x * .155, -.352, .055), (0, 0, x * 13), 1, g); s.eyes.append(e); ell((.082, .045, .098), (0, 0, 0), pbr('eyew', '#FBFBFF', .12, coat=1), e, seg=28); i = grp((-x * .008, -.028, -.004), (0, 0, 0), 1, e); s.iris.append(i)
            ell((.052, .022, .058), (0, 0, 0), pbr('iris' + iris, iris, .2, coat=1), i, seg=24); ell((.03, .014, .034), (0, -.013, 0), pbr('pup', '#0B0B12', .1, coat=1), i, seg=20); ell((.014, .006, .016), (.018, -.026, .024), pbr('hl', '#FFFFFF', .2, glow=1.5), i, seg=12)
            Limb([(-.078, -.012, .062), (0, -.036, .102), (.078, -.012, .062)], (.008, .013, .008), dark, e)
        s.brows = [Limb([(x * .075, -.41, .2), (x * .16, -.4, .235), (x * .245, -.345, .2)], (.014, .021, .009), H, g) for x in (-1, 1)]
        for x in (-1, 1): ell((.06, .012, .036), (x * .235, -.335, -.105), pbr('blush', '#F0866E', .7, alpha=.33), g, (0, 0, x * 34), seg=20)
        s.mouth = grp((0, 0, -.175), (0, 0, 0), 1, g); w = .118 * smile
        def patch(f, m, off, nx=18, nz=6):
            vs = []
            for a in range(nx + 1):
                u = -1 + 2 * a / nx; lo, hi = f(u)
                for b in range(nz + 1): x = u * w; z = lo + (hi - lo) * b / nz; vs.append((x, -math.sqrt(max(0, 1 - (x / .37) ** 2)) * (.405 + z * .28) - off, z))
            q = nz + 1; me = bpy.data.meshes.new('m'); me.from_pydata(vs, [], [(a * q + b, (a + 1) * q + b, (a + 1) * q + b + 1, a * q + b + 1) for a in range(nx) for b in range(nz)]); o = bpy.data.objects.new('m', me); bpy.context.collection.objects.link(o); me.materials.append(m); o.parent = s.mouth
            for p in me.polygons: p.use_smooth = True
        top = lambda u: .022 * u * u + .004; bot = lambda u: top(u) - .1 * math.sqrt(max(0, 1 - u * u)) * smile
        patch(lambda u: (bot(u), top(u)), pbr('mouth', '#6E1826', .5), .004); patch(lambda u: (max(bot(u), top(u) - .034), top(u) - .003), pbr('teeth', '#FFFFFF', .3), .009); patch(lambda u: (bot(u) + .004, max(bot(u) + .004, min(top(u) - .04, -.088 + .03 * (1 - (u / .6) ** 2)))), pbr('tong', '#E0606A', .5), .008)
        Limb([(x * w * 1.04, -math.sqrt(1 - (x * w / .37) ** 2) * (.405 + top(x) * .28) - .004, top(x)) for x in (-1, -.5, 0, .5, 1)], (.006, .009, .01, .009, .006), k, s.mouth)
        s.locks = []
        before = set(bpy.data.objects); rr = random.Random(5); J = lambda k: rr.uniform(-k, k)
        if style == 'short':
            headshape(H, g, 1.035, lambda c: c.z > (.17 if c.y < -.2 else -.02 if c.y < .02 else -.24) )
            for i in range(8):
                a = -.33 + i * .092; h = .1 * math.sin(math.pi * (i + 1.2) / 9); lock([(a * .8 - .06, .0, .43), (a * .95 - .02 + J(.02), -.24, .5 + h), (a * 1.05 + .06, -.42 + J(.015), .42 + h), (a * 1.05 + .17, -.4 + J(.02), .29 + h * .5)], .092 + J(.012), H, g)
            for i in range(6): lock([(-.3 + i * .12, .0, .44), (-.27 + i * .12 + J(.02), .2, .48), (-.24 + i * .11, .38, .3), (-.2 + i * .09, .42, .1)], .1 + J(.01), H, g)
            for x in (-1, 1): lock([(x * .38, -.12, .24), (x * .435, -.1, .1), (x * .42, -.1, -.06)], .05, H, g)
        if style == 'long':
            headshape(H, g, 1.05, lambda c: c.z > (.2 if c.y < -.22 else -.05 if c.y < -.02 else -.36))
            for i in range(9):
                t = i / 8; x = .1 - t * .5; lock([(.12, -.2, .47), (x * .7 + .06, -.36, .42), (x, -.41, .28 - t * .03), (x - .05, -.33, .1 - t * .2)], .075, H, g)
            for i in range(5): t = i / 4; lock([(.12, -.2, .47), (.22 + t * .05, -.33, .38), (.34 + t * .06, -.27 + t * .1, .2), (.41, -.2 + t * .1, -.05 - t * .1)], .075, H, g)
            for x in (-1, 1):
                for j in range(6): y = -.13 + j * .09; s.locks.append((lock([(x * .38, y, .2), (x * .47, y + .02, -.1), (x * (.47 - j * .015), y, -.4), (x * (.38 - j * .02), y - .08, -.66)], .085, H, g), x, j, y))
            for j in range(7): x = -.33 + j * .11; lock([(x, .3, .25), (x * 1.15, .42, -.1), (x * 1.1, .4, -.45), (x, .33, -.75)], .1, H, g)
        if style == 'curly':
            headshape(H, g, 1.04, lambda c: c.z > (.18 if c.y < -.2 else 0 if c.y < .02 else -.26)); rr = random.Random(3)
            for i in range(95):
                a = rr.uniform(0, 6.283); u = rr.uniform(-.2, 1); q = math.sqrt(max(0, 1 - u * u)); p = V((q * math.cos(a) * .47, q * math.sin(a) * .47, u * .52))
                if p.y < -.15 and p.z < .27: continue
                if p.y < .1 and p.z < .05: continue
                ell((.095,) * 3, p, H, g, seg=14)
        if style != 'curly': bpy.context.view_layer.update(); keep = {l[0].o for l in s.locks}; melt([o for o in set(bpy.data.objects) - before if o not in keep], H, g)
        if glasses:
            m = gloss(glasses)
            for x in (-1, 1): torus(.125, .014, (x * .16, -.425, .045), m, (90, 0, x * 8), g); Limb([(x * .285, -.4, .07), (x * .42, -.2, .08), (x * .44, .02, .04)], (.012, .012, .01), m, g)
            Limb([(-.04, -.455, .06), (0, -.47, .075), (.04, -.455, .06)], (.012, .012, .012), m, g)
    def blink(s, k, look=(0, 0)):
        for e in s.eyes: e.scale = (1, 1, max(.07, 1 - k))
        for i, x in zip(s.iris, (-1, 1)): i.location = (-x * .008 + look[0] * .025, -.028, -.004 + look[1] * .025)
FLOOR = dict(cream=('#FFDFA0', '#FFC36B'), mint=('#B4EEDA', '#74D8C0'), ice=('#BCD0FF', '#7FA2FB'))
def shot_setup(bg, key=(1, .95, .88), rim=(.75, .85, 1), focus=None, cam=(0, -13, 4.2), look=(0, 0, 1.75), lens=48, shift=-.15):
    lib.reset(bg, cam=cam, look=look, lens=lens, shift=shift); sc = bpy.context.scene; _mm.clear()
    for l in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
    def area(loc, e, size, col, tgt=(.3, 0, 1.7)):
        l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = col; q = bpy.data.objects.new('a', l); bpy.context.collection.objects.link(q); q.location = loc; q.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return q
    area((-5, -7, 8), 560, 3.2, key); area((7, -6, 3.5), 170, 5, (.85, .92, 1)); area((4.5, 3.2, 6), 230, 1.6, rim); area((-3.5, 3.4, 5.5), 120, 1.6, rim)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = .42; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12; sc.render.use_persistent_data = True
    m = bpy.data.objects['bg'].data.materials[0]; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeNewGeometry'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 7; mx = nt.nodes.new('ShaderNodeValToRGB'); mx.color_ramp.elements[0].color = lin(FLOOR[bg][0]); mx.color_ramp.elements[1].color = lin(FLOOR[bg][1])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .35; nt.links.new(t.outputs['Position'], x.inputs[0]); nt.links.new(x.outputs[0], ad.inputs[0]); nt.links.new(x.outputs[2], ad.inputs[2]); nt.links.new(ad.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[0], b.inputs['Base Color']); nt.links.new(mx.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .42
    if focus: c = sc.camera.data; c.dof.use_dof = True; c.dof.focus_distance = (V(focus) - V(cam)).length; c.dof.aperture_fstop = .9
    sc.view_settings.look = 'None'; return area
