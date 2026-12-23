"""Nook & Cranny's Blender style sheet: what every object in a scene shares (docs/HIDDEN-OBJECTS.md, "The kit").

- 1 Blender unit is about a metre, in toy proportions. An object stands on z = 0 with its middle at the origin.
- One camera for everything: orthographic, from the front (-Y), looking down at ELEV degrees. So any two
  sprites fit in the same picture, and a scene is made by putting sprites next to each other.
- Light from the upper left, a little from the front; the shade is violet-blue.
- Ink lines, added after rendering: a thicker one round the shape, thinner ones where two parts meet or a
  surface bends sharply. Ink is a dark version of the colour next to it, which is what makes it look drawn.
- Living things are sculpted, not stacked: sculpt() melts simple shapes into one skin, and details (a wing's
  feathers, a cat's stripes) are painted on it. Parts that each keep an outline look like a pile of parts.
- Leaves are leaves (leaves()), wood has a grain, walls have bricks: something to look at up close, and busy
  enough to hide things in.
- Rendered at PX pixels per unit: about three times what a phone shows with the whole scene in view.
- The shadow on the ground is a picture of its own (soft, small). The game paints all shadows first, so no
  shadow ever falls over the object behind it.

render_sprite() gives (picture, anchor), render_shadow() the shadow. Both crop to what is there.
"""
import math
import os
import tempfile

import bpy  # first: bmesh comes with it
import bmesh  # noqa: E402
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageFilter

PX = 160
SHADOW_PX = 40
ELEV = math.radians(42)
SIN, COS = math.sin(ELEV), math.cos(ELEV)     # a unit of depth / of height, in units on the screen
SUN = Vector((-0.62, -0.42, 1.0)).normalized()
OUTER, INNER = 5.2, 2.8                       # line widths in pixels at PX
INK = np.array([0x2b, 0x1f, 0x3d]) / 255
SAMPLES = 20
SHADE = 105                                   # how dark a shadow is on the ground, of 255
THREADS = 0                                   # 0 = all of them; art.py gives each of its workers one
TMP = tempfile.mkdtemp(prefix='nook-')


# ---- Scene ------------------------------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 2
    sc.view_settings.view_transform = 'Standard'
    sc.render.film_transparent = True
    if THREADS:
        sc.render.threads_mode, sc.render.threads = 'FIXED', THREADS
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy = 2.75
    sun.data.color = (1.0, 0.95, 0.84)
    sun.data.angle = math.radians(5)
    sun.rotation_euler = SUN.to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.66, 0.66, 1.0, 1)
    bg.inputs['Strength'].default_value = 0.85
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'
    cam.data.clip_end = 400
    sc.camera = cam
    return sc


def lin(c):
    c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


_mats = {}


def mat(color, kind='matte'):
    """matte | gloss (paint, metal) | glass (a window: a pale streak across) | wall (bricks, seen from the front) |
    rooftile | grain-x, -y, -z (wood, with its grain along that axis) | paint (colours from the mesh) | the ground's"""
    key = (color, kind)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(color + kind)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(color), 1)
    b.inputs['Roughness'].default_value = {'gloss': 0.28, 'glass': 0.2}.get(kind, 0.85)
    b.inputs['Specular IOR Level'].default_value = {'gloss': 0.5, 'glass': 0.4}.get(kind, 0.12)
    if kind == 'paint':                          # the colours are in the mesh: sculpt(), leaves()
        at = nt.nodes.new('ShaderNodeAttribute')
        at.attribute_name = 'Col'
        nt.links.new(at.outputs['Color'], b.inputs['Base Color'])
    if kind in ('grain-x', 'grain-y', 'grain-z', 'wall', 'rooftile'):
        pattern_mat(nt, b, color, kind)
    if kind in ('brick', 'tiles', 'plank', 'water', 'grass', 'sand', 'ice'):
        ground_mat(nt, b, color, kind)
    if kind == 'glass':
        tc = nt.nodes.new('ShaderNodeTexCoord')
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        base = lin(color)
        lite = tuple(min(1, x + 0.28) for x in base)
        ramp.color_ramp.elements[0].color = (*base, 1)
        ramp.color_ramp.elements[1].color = (*lite, 1)
        t = nt.nodes.new('ShaderNodeTexWave')
        t.bands_direction = 'DIAGONAL'
        t.inputs['Scale'].default_value = 0.75
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.66, 0.7
        nt.links.new(tc.outputs['Object'], t.inputs['Vector'])
        nt.links.new(t.outputs['Fac'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    _mats[key] = m
    return m


def pattern_mat(nt, b, color, kind):
    """Wood with a grain, a brick wall, a tiled roof."""
    link, new = nt.links.new, nt.nodes.new
    base = lin(color)
    dim = lambda k: (*[min(1, x * k) for x in base], 1)
    tc = new('ShaderNodeTexCoord')
    if kind.startswith('grain'):
        mp, t, ramp = new('ShaderNodeMapping'), new('ShaderNodeTexNoise'), new('ShaderNodeValToRGB')
        mp.inputs['Scale'].default_value = [1.3 if a == kind[-1] else 15 for a in 'xyz']
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 1, 1.5
        e = ramp.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = 0.38, dim(0.70), 0.46, dim(1)
        x = e.new(0.62)
        x.color = dim(1.12)
        link(tc.outputs['Object'], mp.inputs['Vector'])
        link(mp.outputs['Vector'], t.inputs['Vector'])
        link(t.outputs['Fac'], ramp.inputs['Fac'])
        link(ramp.outputs['Color'], b.inputs['Base Color'])
        return
    sep, com, t = new('ShaderNodeSeparateXYZ'), new('ShaderNodeCombineXYZ'), new('ShaderNodeTexBrick')
    link(tc.outputs['Object'], sep.inputs[0])
    link(sep.outputs['X' if kind == 'wall' else 'Y'], com.inputs[0])
    link(sep.outputs['Z'], com.inputs[1])
    t.inputs['Scale'].default_value = 1
    t.inputs['Brick Width'].default_value, t.inputs['Row Height'].default_value = (0.34, 0.13) if kind == 'wall' else (0.3, 0.22)
    t.inputs['Mortar Size'].default_value, t.inputs['Mortar Smooth'].default_value = 0.011, 0.3
    t.inputs['Color1'].default_value, t.inputs['Color2'].default_value = dim(1.10), dim(0.88)
    t.inputs['Mortar'].default_value = (*[x * 0.75 + 0.14 for x in base], 1) if kind == 'wall' else dim(0.5)
    link(com.outputs[0], t.inputs['Vector'])
    link(t.outputs['Color'], b.inputs['Base Color'])


def ground_mat(nt, b, color, kind):
    """What a scene stands on: brick streets, paving tiles, water with strokes of light, mown grass."""
    link, new = nt.links.new, nt.nodes.new
    base = lin(color)
    dim = lambda k: (*[min(1, x * k) for x in base], 1)
    tc = new('ShaderNodeTexCoord')
    if kind in ('brick', 'tiles', 'plank'):
        t = new('ShaderNodeTexBrick')
        t.inputs['Scale'].default_value = 1
        t.inputs['Brick Width'].default_value, t.inputs['Row Height'].default_value = {'brick': (0.5, 0.26), 'tiles': (0.95, 0.95), 'plank': (2.6, 0.42)}[kind]
        t.inputs['Mortar Size'].default_value = 0.014 if kind == 'brick' else 0.016
        t.inputs['Mortar Smooth'].default_value = 0.2
        t.inputs['Bias'].default_value = -0.2
        k = {'brick': 0.09, 'tiles': 0.045, 'plank': 0.12}[kind]
        t.inputs['Color1'].default_value, t.inputs['Color2'].default_value = dim(1 + k), dim(1 - k)
        t.inputs['Mortar'].default_value = dim({'brick': 0.72, 'tiles': 0.76, 'plank': 0.55}[kind])
        link(tc.outputs['Object'], t.inputs['Vector'])
        link(t.outputs['Color'], b.inputs['Base Color'])
        return
    ramp = new('ShaderNodeValToRGB')
    mp = new('ShaderNodeMapping')
    t = new('ShaderNodeTexNoise')
    t.inputs['Detail'].default_value = 0.5
    e = ramp.color_ramp.elements
    if kind == 'water':
        mp.inputs['Scale'].default_value = (0.45, 2.4, 1)
        t.inputs['Scale'].default_value = 1.6
        e[0].position, e[0].color, e[1].position, e[1].color = 0.60, dim(1), 0.625, dim(1.55)
        x = e.new(0.37)
        x.color = dim(1)
        x = e.new(0.35)
        x.color = dim(0.8)
    elif kind == 'ice':                          # long pale streaks, where skates went
        mp.inputs['Scale'].default_value = (0.5, 1.6, 1)
        mp.inputs['Rotation'].default_value = (0, 0, 0.35)
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 1.5, 3
        e[0].position, e[0].color, e[1].position, e[1].color = 0.49, dim(1), 0.5, dim(1.35)
        x = e.new(0.512)
        x.color = dim(1.35)
        x = e.new(0.52)
        x.color = dim(1.04)
    elif kind == 'sand':
        t.inputs['Scale'].default_value = 1.1
        e[0].position, e[0].color, e[1].position, e[1].color = 0.44, dim(0.95), 0.56, dim(1.04)
    else:
        t.inputs['Scale'].default_value = 0.9
        e[0].position, e[0].color, e[1].position, e[1].color = 0.48, dim(1), 0.52, dim(1.13)
    link(tc.outputs['Object'], mp.inputs['Vector'])
    link(mp.outputs['Vector'], t.inputs['Vector'])
    link(t.outputs['Fac'], ramp.inputs['Fac'])
    link(ramp.outputs['Color'], b.inputs['Base Color'])


# ---- Parts ------------------------------------------------------------------------------------------------
def obj(bm, m, bevel=0.0, smooth=False, at=(0, 0, 0), rot=(0, 0, 0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('p')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('p', me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m if not isinstance(m, str) else mat(m))
    for p in me.polygons:
        p.use_smooth = smooth
    if bevel:
        mod = o.modifiers.new('b', 'BEVEL')
        mod.width, mod.segments, mod.limit_method, mod.angle_limit = bevel, 3, 'ANGLE', math.radians(40)
    o.location = at
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


WOODS = set()          # colours that are wood: a box in one of them gets a grain along its longest side


def box(at, size, m, bevel=0.03, rot=(0, 0, 0)):
    """A box; `at` is the middle of its bottom."""
    if m in WOODS:
        m = mat(m, 'grain-' + 'xyz'[max(range(3), key=lambda i: size[i])])
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], (v.co.z + 0.5) * size[2]))
    return obj(bm, m, min(bevel, min(size) * 0.45), False, at, rot)


def cyl(at, r, h, m, r2=None, seg=28, bevel=0.0, rot=(0, 0, 0)):
    """A standing cylinder (a cone with r2), `at` the middle of its bottom."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    for v in bm.verts:
        v.co.z += h / 2
    o = obj(bm, m, bevel, True, at, rot)
    for p in o.data.polygons:
        if len(p.vertices) > 4 or abs(p.normal.z) > 0.98:
            p.use_smooth = False
    if seg <= 8:
        for p in o.data.polygons:
            p.use_smooth = False
    return o


def rod(a, b, r, m, r2=None, seg=12):
    """A bar from point a to point b."""
    a, b = Vector(a), Vector(b)
    o = cyl(a, r, (b - a).length, m, r2, seg)
    o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return o


def ball(at, r, m, seg=28, rot=(0, 0, 0)):
    """A ball, or an ellipsoid with r = (rx, ry, rz); `at` is its middle."""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
    return obj(bm, m, 0, True, at, rot)


def lump(at, r, m, seed=0, rough=0.16, freq=3.4):
    """A ball of puffs with creases between them: earth, a chef's hat, a lettuce."""
    from mathutils import noise
    r = (r, r, r) if isinstance(r, (int, float)) else r
    bm = bmesh.new()
    size = max(r)
    bmesh.ops.create_icosphere(bm, subdivisions=2 if size < 0.16 else 3 if size < 0.4 else 4, radius=1)
    for v in bm.verts:
        n = v.co.normalized()
        k = 1 - rough + rough * 3.2 * abs(noise.noise(n * freq + Vector((seed * 7.3, seed * 1.7, 0))))
        v.co = Vector((n.x * r[0] * k, n.y * r[1] * k, n.z * r[2] * k))
    return obj(bm, m, 0, True, at)


def painted(verts, faces, colors, kind='paint', smooth=True):
    """A mesh with a colour at every corner point."""
    me = bpy.data.meshes.new('p')
    me.from_pydata([], [], [])
    faces = np.asarray(faces, np.int32)
    me.vertices.add(len(verts))
    me.vertices.foreach_set('co', np.asarray(verts, np.float32).ravel())
    n = faces.shape[1]
    me.loops.add(faces.size)
    me.loops.foreach_set('vertex_index', faces.ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set('loop_start', np.arange(0, faces.size, n, dtype=np.int32))
    me.update(calc_edges=True)
    col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    col.data.foreach_set('color', np.hstack([colors, np.ones((len(colors), 1))]).astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth', np.full(len(faces), smooth))
    o = bpy.data.objects.new('p', me)
    bpy.context.scene.collection.objects.link(o)
    m = mat('#ffffff', 'paint')
    if kind == 'gloss':
        m = mat('#fefefe', 'paint')
        m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.3
        m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.45
    me.materials.append(m)
    return o


def leaves(at, r, c, seed=0, size=None):
    """A puff of leaves: folded little blades all over a dark core, lighter towards the sun, no ink inside."""
    r = np.array((r, r, r) if isinstance(r, (int, float)) else r, float)
    g = np.random.default_rng(seed * 101 + 7)
    big = r.max()
    L = size or float(np.clip(0.085 + 0.075 * big, 0.075, 0.165))
    n = int(4 * math.pi * (r.prod() ** (1 / 3)) ** 2 / (L * L) * 1.5) + 12
    i = np.arange(n) + 0.5
    ph, th = np.arccos(1 - 2 * i / n), math.pi * (1 + 5 ** 0.5) * i
    d = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) + g.normal(0, 0.09, (n, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    d = d[d @ np.array([0, -COS, SIN]) > -0.35]
    n = len(d)
    clump = 0.93 + 0.10 * np.sin(d @ np.array([5.1, 2.3, 3.7]) + seed) * np.sin(d @ np.array([-2.2, 4.4, 5.3]) + seed * 2)
    p = d * r * (clump * g.uniform(0.92, 1.08, n))[:, None]
    nr = d + g.normal(0, 0.38, (n, 3))
    nr /= np.linalg.norm(nr, axis=1, keepdims=True)
    down = np.array([0, 0, -1.0]) + g.normal(0, 0.55, (n, 3))      # they hang, more or less
    t = down - nr * (down * nr).sum(1, keepdims=True)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    b = np.cross(nr, t)
    l = (L * g.uniform(0.75, 1.25, n))[:, None]
    w = l * 0.42
    v = np.stack([p - t * l * 0.7, p - t * l * 0.1 + b * w + nr * l * 0.12, p + t * l * 0.8 - nr * l * 0.05, p - t * l * 0.1 - b * w + nr * l * 0.12, p + nr * l * 0.02], 1)
    k = np.arange(n)[:, None] * 5
    f = np.concatenate([k + q for q in ([0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4])])
    base = np.array(lin(c))
    sun = np.clip(d @ np.array(SUN), -0.4, 1)
    tone = (0.80 + 0.42 * sun) * g.uniform(0.84, 1.16, n)
    warm = np.clip(sun, 0, 1)[:, None] * np.array([0.10, 0.07, 0.0])
    col = np.clip(base * tone[:, None] + warm * base.max(), 0, 1)
    o = painted(v.reshape(-1, 3), f, np.repeat(col, 5, 0), smooth=False)
    core = ball((0, 0, 0), tuple(r * 0.88), '#' + ''.join(f'{int(int(c[q:q + 2], 16) * 0.64):02x}' for q in (1, 3, 5)))
    for x in (o, core):
        x.location = at
        x['noink'] = True
    return o


# Shapes to sculpt with. Each is (kind, numbers, colour, k): k is how softly it melts into what is already there.
def E(at, r, c=None, k=0.05, rot=(0, 0, 0)):
    """An egg shape."""
    return ('E', (np.array(at, float), np.array((r, r, r) if isinstance(r, (int, float)) else r, float), rot), c, k)


def T(pts, rs, c=None, k=0.05):
    """A bendy, tapering limb through points, with a thickness at each."""
    p, rs = np.array(pts, float), np.array(rs if isinstance(rs, (list, tuple)) else [rs] * len(pts), float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out, ro = [], []
    for i in range(1, len(q) - 2):
        for u in np.linspace(0, 1, 7)[: 6 if i < len(q) - 3 else 7]:
            a, b_, c_, d = q[i - 1:i + 3]
            out.append(0.5 * (2 * b_ + (c_ - a) * u + (2 * a - 5 * b_ + 4 * c_ - d) * u ** 2 + (3 * b_ - a - 3 * c_ + d) * u ** 3))
            ro.append(rs[i - 1] + (rs[i] - rs[i - 1]) * u)
    return ('T', (np.array(out), np.array(ro)), c, k)


def S(pts, r, c, k=0.0):
    """A brush stroke on the front, along points (x, z). Only to paint with."""
    s = T([(x, 0, z) for x, z in pts], r, c, k)
    return ('S', s[1], c, k)


def dist(shape, P):
    """How far each point is outside a shape (negative: inside)."""
    kind, a = shape[0], shape[1]
    if kind == 'E':
        at, r, rot = a
        q = P - at
        if any(rot):
            q = q @ np.array((Matrix.Rotation(math.radians(rot[2]), 3, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 3, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 3, 'X')))
        k0, k1 = np.linalg.norm(q / r, axis=1), np.linalg.norm(q / (r * r), axis=1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
    pts, rs = a
    if kind == 'S':
        P = P * [1, 0, 1]
    d = np.full(len(P), 9.0)
    for i in range(len(pts) - 1):
        ab = pts[i + 1] - pts[i]
        t = np.clip((P - pts[i]) @ ab / max(ab @ ab, 1e-9), 0, 1)
        d = np.minimum(d, np.linalg.norm(P - pts[i] - t[:, None] * ab, axis=1) - (rs[i] + (rs[i + 1] - rs[i]) * t))
    return d


def sculpt(shapes, paint=(), cut=(), kind='paint', step=0.011, at=(0, 0, 0)):
    """Shapes melted into one skin, like clay. `cut` takes shapes away, `paint` colours what lies inside a shape."""
    from skimage.measure import marching_cubes
    lo, hi = np.full(3, 9.0), np.full(3, -9.0)
    for q in shapes:
        a = q[1]
        m, r = (a[0], a[1].max()) if q[0] == 'E' else (a[0], a[1].max())
        lo, hi = np.minimum(lo, (m - r).min(0) if m.ndim > 1 else m - r), np.maximum(hi, (m + r).max(0) if m.ndim > 1 else m + r)
    lo, hi = lo - 0.05, hi + 0.05
    n = np.ceil((hi - lo) / step).astype(int) + 1
    ax = [lo[i] + step * np.arange(n[i]) for i in range(3)]
    def field(P):
        d = None
        for q in shapes:
            e = dist(q, P)
            if d is None:
                d = e
            else:
                k = max(q[3], 1e-4)
                h = np.maximum(k - np.abs(d - e), 0) / k
                d = np.minimum(d, e) - h * h * k / 4
        for q in cut:
            d = np.maximum(d, -dist(q, P))
        return d
    # coarse first; the fine steps only where the skin is
    c = 4
    cx = [q[::c] for q in (np.append(q, q[-1] + step * np.arange(1, c + 1)) for q in ax)]
    rough = field(np.stack(np.meshgrid(*cx, indexing='ij'), -1).reshape(-1, 3)).reshape([len(q) for q in cx])
    full = rough.repeat(c, 0).repeat(c, 1).repeat(c, 2)[:n[0], :n[1], :n[2]].copy()
    near = np.argwhere(np.abs(full) < step * c * 2.2)
    full[tuple(near.T)] = field(lo + near * step)
    v, f, nrm, _ = marching_cubes(full, 0.0, spacing=(step,) * 3)
    v = v + lo
    nrm = nrm * np.sign(field(v + nrm * step).mean())        # pointing out
    ds = np.stack([dist(q, v) for q in shapes], 1)
    w = np.exp(-(ds - ds.min(1, keepdims=True)) / 0.006)
    col = (w[..., None] * np.array([lin(q[2]) for q in shapes])).sum(1) / w.sum(1, keepdims=True)
    for q in paint:
        d = dist(q, v)
        if q[0] == 'S':
            d = np.where(nrm[:, 1] < -0.12, d, 9)        # the front only
        a = np.clip(0.5 - d / 0.012, 0, 1)[:, None]
        col = col * (1 - a) + np.array(lin(q[2])) * a
    o = painted(v, f[:, ::-1], col, kind)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.location = at
    return o


def ring(at, r, t, m, rot=(0, 0, 0), arc=360, seg=40):
    """A torus (a wheel's tyre, a handle), lying flat unless turned; `arc` for a part of one, from +X on."""
    n = seg if arc == 360 else max(3, int(seg * arc / 360))
    return tube([(r * math.cos(math.radians(arc) * i / n), r * math.sin(math.radians(arc) * i / n), 0)
                 for i in range(n if arc == 360 else n + 1)], t, m, closed=arc == 360, at=at, rot=rot)


def tube(pts, r, m, closed=False, at=(0, 0, 0), rot=(0, 0, 0)):
    """A round bar along points."""
    cu = bpy.data.curves.new('t', 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', r, 4, True
    s = cu.splines.new('POLY')
    s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts):
        p.co = (*q, 1)
    s.use_cyclic_u = closed
    s.use_smooth = True
    o = bpy.data.objects.new('t', cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m if not isinstance(m, str) else mat(m))
    o.location = at
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def prism(outline, depth, m, at=(0, 0, 0), rot=(0, 0, 0), bevel=0.03):
    """An outline in the front plane (x, z), `depth` deep to the back from y = 0."""
    bm = bmesh.new()
    a = [bm.verts.new((x, 0, z)) for x, z in outline]
    b = [bm.verts.new((x, depth, z)) for x, z in outline]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(len(a)):
        j = (i + 1) % len(a)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    return obj(bm, m, bevel, False, at, rot)


def quad(pts, m, thick=0.04):
    """A flat sheet through 3 or more points, a little thick."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(p) for p in pts])
    f.normal_update()
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]:
        v.co -= f.normal * thick
    return obj(bm, m)


def text(s, at, size, m, rot=(90, 0, 0), depth=0.02):
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, depth, 'CENTER', 'CENTER'
    cu.offset = size * 0.02
    o = bpy.data.objects.new('t', cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m if not isinstance(m, str) else mat(m))
    o.location = at
    o.rotation_euler = [math.radians(a) for a in rot]
    o['noink'] = True
    return o


class group:
    """`with group(at, rot, scale):` everything made inside is moved together."""
    def __init__(self, at=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
        s = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
        self.m = (Matrix.Translation(at) @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y')
                  @ Matrix.Rotation(math.radians(rot[0]), 4, 'X') @ Matrix.Diagonal((*s, 1)))

    def __enter__(self):
        self.before = set(bpy.data.objects)

    def __exit__(self, *a):
        bpy.context.view_layer.update()
        for o in set(bpy.data.objects) - self.before:
            o.matrix_world = self.m @ o.matrix_world
        bpy.context.view_layer.update()


# ---- Rendering --------------------------------------------------------------------------------------------
def parts():
    return [o for o in bpy.context.scene.objects if o.type in ('MESH', 'CURVE', 'FONT')]


def screen_box():
    """What the objects cover on the screen, in units: x0, y0, x1, y1 with y down and the origin at (0, 0)."""
    dg = bpy.context.evaluated_depsgraph_get()
    xs, ys = [], []
    for o in parts():
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        if len(me.vertices):
            co = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get('co', co)
            co = co.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
            xs += [co[:, 0].min(), co[:, 0].max()]
            sy = -(co[:, 1] * SIN + co[:, 2] * COS)
            ys += [sy.min(), sy.max()]
        e.to_mesh_clear()
    return min(xs), min(ys), max(xs), max(ys)


def aim(b, px):
    """Point the camera at a screen box and set the picture's size; returns (w, h)."""
    sc = bpy.context.scene
    w, h = math.ceil((b[2] - b[0]) * px), math.ceil((b[3] - b[1]) * px)
    cam = sc.camera
    cx, cy = b[0] + w / px / 2, b[1] + h / px / 2
    back = Vector((0, -COS, SIN))           # from the scene to the camera
    up = Vector((0, SIN, COS))
    cam.location = Vector((cx, 0, 0)) - up * cy + back * 150
    cam.rotation_euler = (math.pi / 2 - ELEV, 0, 0)
    cam.data.ortho_scale = max(w, h) / px
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    return w, h


def shot(name, exr=False):
    sc = bpy.context.scene
    sc.render.image_settings.file_format = 'OPEN_EXR' if exr else 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '32' if exr else '8'
    p = os.path.join(TMP, name + ('.exr' if exr else '.png'))
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    if not exr:
        return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32) / 255
    im = bpy.data.images.load(p)
    im.colorspace_settings.name = 'Non-Color'
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[::-1]
    bpy.data.images.remove(im)
    return a


def data_mat(what):
    m = bpy.data.materials.new('data-' + what)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, em = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeEmission')
    nt.links.new(em.outputs[0], out.inputs[0])
    if what == 'normal':
        g = nt.nodes.new('ShaderNodeNewGeometry')
        mul = nt.nodes.new('ShaderNodeVectorMath')
        mul.operation = 'MULTIPLY_ADD'
        mul.inputs[1].default_value = mul.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt.links.new(g.outputs['Normal'], mul.inputs[0])
        nt.links.new(mul.outputs[0], em.inputs['Color'])
    else:
        inf, cd, c = nt.nodes.new('ShaderNodeObjectInfo'), nt.nodes.new('ShaderNodeCameraData'), nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(inf.outputs['Object Index'], c.inputs[0])
        nt.links.new(cd.outputs['View Z Depth'], c.inputs[1])
        nt.links.new(c.outputs[0], em.inputs['Color'])
    return m


def shifts(r):
    """Pixel offsets on a circle of radius r."""
    n = 8 if r < 2.5 else 16
    return sorted({(round(r * math.cos(math.tau * i / n)), round(r * math.sin(math.tau * i / n))) for i in range(n)})


def shift(a, dx, dy):
    """a moved by whole pixels, edges repeated."""
    h, w = a.shape[:2]
    return a[np.clip(np.arange(h) + dy, 0, h - 1)][:, np.clip(np.arange(w) + dx, 0, w - 1)]


def grow(m, r):
    """A mask grown by r pixels, soft-edged (box-free: a true disc through a blur-free distance)."""
    out = m.copy()
    for k in np.arange(1, r + 0.01, 1):
        for dx, dy in shifts(k):
            out = np.maximum(out, shift(m, dx, dy))
    return out


MASK = None             # of the last picture, h x w x 2: where snow settles, and what is lit at night


def lit(o):
    """How much a part glows after dark: a lamp, most windows (some people are out), whatever has `glow` set."""
    if 'glow' in o:
        return float(o['glow'])
    m = o.data.materials[0].name if o.data.materials else ''
    if m.startswith('#ffe58a'):
        return 1.0
    if 'glass' in m:
        x, _, z = o.matrix_world.translation
        return [0.95, 0.75, 0.9, 0.0][int(abs(x * 7.3 + z * 3.1)) % 4]
    return 0.0


def render_flat(b, px=PX, samples=SAMPLES, crease=0.62, outer=OUTER, inner=INNER):
    """The objects as a drawn picture: RGBA floats, plus the ink. b = the screen box."""
    sc = bpy.context.scene
    vl = bpy.context.view_layer
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.filter_width = 1.5
    sc.view_settings.view_transform = 'Standard'
    aim(b, px)
    col = shot('col')
    # What is where, at twice the size: part number and depth, and which way the surface faces.
    noink, glows = [], {}
    for i, o in enumerate(parts()):
        o.pass_index = 1000 + o['same'] if 'same' in o else i + 1       # `same`: parts that are one surface
        if o.get('noink'):
            noink.append(o.pass_index)
        if lit(o):
            glows[o.pass_index] = lit(o)
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.filter_width = 1, False, 0.01
    sc.view_settings.view_transform = 'Raw'
    sc.render.resolution_x, sc.render.resolution_y = col.shape[1] * 2, col.shape[0] * 2
    vl.material_override = data_mat('id')
    a = shot('id', True)
    vl.material_override = data_mat('normal')
    n = shot('nrm', True)[..., :3] * 2 - 1
    vl.material_override = None
    ids, z, alpha = np.round(a[..., 0]).astype(np.int32), a[..., 1], (a[..., 3] > 0.5).astype(np.float32)
    ids[alpha == 0] = 0
    quiet = np.isin(ids, noink)
    line = np.zeros_like(alpha)
    r = inner * px / PX / 2 * 2 / 2          # half a line, measured at twice the size, seen from both sides
    for dx, dy in shifts(max(1, r)):
        i2, n2, z2, q2 = shift(ids, dx, dy), shift(n, dx, dy), shift(z, dx, dy), shift(quiet, dx, dy)
        both = (ids > 0) & (i2 > 0) & ~quiet & ~q2
        e = both & ((ids != i2) | ((n * n2).sum(-1) < crease) | (np.abs(z - z2) > 0.13))
        line = np.maximum(line, e)
    edge = grow(alpha, outer * px / PX)      # half in, half out, at twice the size
    core = 1 - grow(1 - alpha, max(1, outer * px / PX * 0.4))
    big = lambda x: np.asarray(Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).resize((x.shape[1] * 2, x.shape[0] * 2), Image.BICUBIC)).astype(np.float32) / 255
    rgb = big(np.dstack([col[..., :3], col[..., 3]]))
    c, ca = rgb[..., :3], rgb[..., 3:4]
    c = grade(np.clip(c, 0, 1))
    # The ink takes the colour round it, much darker, mixed with violet-black.
    small = Image.fromarray((np.dstack([c * ca, ca[..., 0]]) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6 * px / PX))
    s = np.asarray(small).astype(np.float32) / 255
    near = s[..., :3] / np.maximum(s[..., 3:4], 0.02)
    ink = np.clip(near * 0.20 + INK * 0.62, 0, 1)
    k = np.maximum(line * 0.88, 1 - core)[..., None]
    out = c * (1 - k) + ink * k
    rgba = np.dstack([out * edge[..., None], edge])
    h, w = col.shape[:2]
    global MASK
    g = np.random.default_rng(5)
    wavy = np.asarray(Image.fromarray((g.random((h // 9 + 2, w // 9 + 2)) * 255).astype(np.uint8)).resize((w * 2, h * 2), Image.BICUBIC)).astype(np.float32) / 255
    snow = ((n[..., 2] > np.where(quiet, 0.42, 0.52) + 0.22 * (wavy - 0.5)) & (ids > 0)).astype(np.float32)
    glow = np.zeros_like(alpha)
    for i, q in glows.items():
        glow[ids == i] = q
    MASK = np.dstack([snow, glow]) * (1 - k)
    MASK = MASK.reshape(h, 2, w, 2, 2).mean((1, 3))
    rgba = rgba.reshape(h, 2, w, 2, 4).mean((1, 3))
    rgba[..., :3] /= np.maximum(rgba[..., 3:4], 1e-3)
    return np.clip(rgba, 0, 1)


def grade(c):
    """A bit more colour and lighter mid tones: toy paint, not a photo."""
    g = (c * [0.3, 0.59, 0.11]).sum(-1, keepdims=True)
    return np.clip(g + (c - g) * 1.18, 0, 1) ** 0.9


def render_sprite(px=PX, samples=SAMPLES, fine=1.0):
    """(PIL picture, anchor x, anchor y, PIL mask with snow in red and glow in green): the anchor is the object's origin, in pixels in the picture.
    `fine` below 1 draws thinner lines, for things as thin as grass."""
    b = screen_box()
    m = 8 / px
    b = (b[0] - m, b[1] - m, b[2] + m, b[3] + m)
    a = render_flat(b, px, samples, outer=OUTER * fine, inner=INNER * fine)
    ys, xs = np.where(a[..., 3] > 0.02)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    im = Image.fromarray((a[y0:y1, x0:x1] * 255 + 0.5).astype(np.uint8))
    m = MASK[y0:y1, x0:x1]
    m = Image.fromarray((np.dstack([m, np.zeros_like(m[..., :1])]) * 255 + 0.5).astype(np.uint8))
    return im, -b[0] * px - x0, -b[1] * px - y0, m


def render_shadow(px=SHADOW_PX):
    """The shadow on the ground alone: (PIL 'L' picture, anchor x, anchor y). Not rendered but worked out: every
    face slides down the sun's rays to the ground and is filled in there, then the edge is softened."""
    from PIL import ImageDraw
    dg = bpy.context.evaluated_depsgraph_get()
    faces = []
    for o in parts():
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
        z = np.maximum(co[:, 2], 0)
        p2 = np.stack([co[:, 0] - SUN.x / SUN.z * z, -(co[:, 1] - SUN.y / SUN.z * z) * SIN], 1)
        faces += [p2[list(f.vertices)] for f in me.polygons]
        e.to_mesh_clear()
    lo = np.min([f.min(0) for f in faces], 0) - 0.3
    hi = np.max([f.max(0) for f in faces], 0) + 0.3
    k = px * 2
    im = Image.new('L', tuple(int(v) + 1 for v in (hi - lo) * k))
    d = ImageDraw.Draw(im)
    for f in faces:
        d.polygon([tuple(v) for v in (f - lo) * k], fill=SHADE)
    im = im.filter(ImageFilter.GaussianBlur(k * 0.045)).resize((im.width // 2, im.height // 2), Image.BOX)
    return im, -lo[0] * px, -lo[1] * px
