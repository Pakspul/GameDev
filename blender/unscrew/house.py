"""The medieval house for Unscrew: it's bath day at De Ooievaar (the stork), once a year. The whole street is queueing with towels, and the first one
has been in for three hours.

A crooked timber-framed house with its gable to the street. The knight sits in the tub in the open bay on the first floor, the dragon from the castle
heats the water next door, and the queue goes all the way round. Inside: the hall, the bathroom with who hammers on its door, and the attic, where a child
hides from the bath. The water runs down one pipe, through the cellar, to the shrews: they have a bathhouse of thimbles, and never a queue.
Nothing is static. This is a remake: until December 2026 it was a bigger puzzle (223 parts) without a story.

Builds the scene from scratch, saves blender/unscrew/house.blend and exports games/unscrew/real/house.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/house.py   (docs/UNSCREW-BLENDER.md)

It's built straight, and bend() makes it crooked at the end: one soft curve for everything that belongs to the house, screws and collision shapes too,
so what touches keeps touching. No deadlocks, because every screw points up, outwards, or down from the foundation:
  * stork > chimney > ridge > tiles > boards > the attic and its gables > the bathroom > the hall > the cellar > the shrews;
  * who stands in the street hides a screw of the street, and nothing in the street points at the house.
"""
import math
import os
import random
import re
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
import unscrew_rooms as R  # noqa: E402
from unscrew_kit import Fine, Shape, at_, bx, decal, facing, into  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(7)
PI, GAP, D2R = math.pi, 0.007, math.pi / 180
V, X, Y, Z = R.V, R.X, R.Y, R.Z
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'plaster': ('#f3e6c8', 0.9), 'timber': ('#6a452e', 0.85), 'timber_b': ('#835a3c', 0.85), 'roof': ('#c8573c', 0.75), 'roof_b': ('#dd7350', 0.75), 'roof_c': ('#9f4230', 0.8), 'shutter': ('#3f8468', 0.7),
    'stone': ('#cabfab', 0.92), 'stone_b': ('#b3a791', 0.92), 'mortar': ('#a89c86', 0.95), 'cobble': ('#b9ae9c', 0.92), 'cobble_b': ('#a2978a', 0.92), 'cobble_c': ('#cdc3b1', 0.92), 'street': ('#8f8576', 0.95), 'trim': ('#f1e2c4', 0.7),
    'soil': ('#8c6547', 0.98), 'soil_b': ('#75523a', 0.98), 'soil_c': ('#a57d58', 0.98), 'rock': ('#b3aca2', 0.95), 'rock_b': ('#95908c', 0.95), 'foundation': ('#8e979c', 0.9), 'brick': ('#b4694d', 0.9), 'brick_b': ('#9c5540', 0.9),
    'leaf': ('#7fae4e', 0.9), 'leaf_b': ('#9cc45f', 0.9), 'leaf_c': ('#638f41', 0.9), 'bark': ('#7d6450', 0.95), 'bloom': ('#f08aa0', 0.7), 'fruit': ('#d8432f', 0.5), 'grass_b': ('#6d9c49', 0.95),
    'floor': ('#c08d5c', 0.8), 'wood': ('#cf9f68', 0.85), 'wood_b': ('#98683f', 0.85), 'inside': ('#ecdcb9', 0.9), 'tile': ('#e3ebe4', 0.6), 'tile_b': ('#a9c6c8', 0.7), 'copper': ('#cf7f4a', 0.35, 0.45), 'brass': ('#e2ae48', 0.32, 0.5),
    'dragon': ('#4f9a6a', 0.6), 'dragon_b': ('#e6cf8a', 0.65), 'wing': ('#37755a', 0.7), 'horn': ('#f0e6cf', 0.6), 'fire': ('#ff6a1c', 0.5, 0, 0.75), 'fire_b': ('#ffcf45', 0.5, 0, 1.0), 'lamp': ('#ffe2a0', 0.4, 0, 1.2), 'coal': ('#3a3438', 0.9),
    'water': ('#86c8dc', 0.15), 'foam': ('#fbfcfa', 0.75), 'foam_b': ('#dfeef2', 0.75), 'glass': ('#bfe0e2', 0.12, 0.1), 'white': ('#fbf8ef', 0.75), 'paper': ('#fdf6e3', 0.9), 'cream': ('#f4e5c4', 0.85), 'black': ('#26252d', 0.5), 'dark': ('#4b4a55', 0.7),
    'steel': ('#c9d0d6', 0.3, 0.5), 'iron': ('#626a75', 0.5, 0.2), 'gold': ('#f0bb3d', 0.4, 0.2), 'red': ('#d0453b', 0.7), 'yellow': ('#f4c84a', 0.65), 'green': ('#5a9a5e', 0.8), 'blue': ('#4379b4', 0.75), 'teal': ('#3a9a92', 0.75), 'plum': ('#87508f', 0.8),
    'pink': ('#f3a4ad', 0.75), 'orange': ('#ea8a40', 0.7), 'navy': ('#34436b', 0.85), 'brown': ('#8a6244', 0.9), 'towel': ('#f0776a', 0.95), 'towel_b': ('#6fb1cf', 0.95), 'towel_c': ('#f6d272', 0.95), 'rope': ('#d3b98a', 0.95), 'straw': ('#e8cd78', 0.95),
    'skin': ('#f1c09a', 0.75), 'skin_b': ('#a5704e', 0.75), 'hair': ('#6a4630', 0.9), 'blond': ('#eec863', 0.9), 'grey': ('#d5d0c8', 0.9), 'ginger': ('#d3743a', 0.9), 'ghost': ('#eef3f6', 0.8), 'wool': ('#f6f0e2', 0.98), 'sheepface': ('#4a4148', 0.9),
    'duck': ('#ffd43c', 0.35), 'beak': ('#f28a2b', 0.5), 'frog': ('#7dbb52', 0.7), 'mole': ('#4f4854', 0.95), 'rabbit': ('#d9c7b0', 0.9), 'mouse': ('#a9a4a0', 0.9), 'hedgehog': ('#c99a6c', 0.9), 'spine': ('#6e4f3a', 0.9), 'cat': ('#e39a4e', 0.9), 'pale': ('#f6ead6', 0.9),
    'terra': ('#cf6448', 0.85), 'horse': ('#a8683c', 0.85), 'mane': ('#f3e3c2', 0.95), 'mask': ('#4a4148', 0.9), 'piglet': ('#f0a9a4', 0.85), 'shrew': ('#a87c5a', 0.95), 'raccoon': ('#8f8a8c', 0.9), 'hen': ('#f7efe0', 0.9), 'snail': ('#e8c79a', 0.8), 'shell': ('#c9774a', 0.7),
})
R.KINDS['shrew'] = ('shrew', 'small', (0.026, 0.075, 0.024), 'long')
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
GRAIN = {'soil': ((4, 4, 8), 0.16), 'wood': ((9, 9, 2), 0.12), 'wood_b': ((9, 9, 2), 0.12), 'floor': ((1.2, 12, 9), 0.16), 'timber': ((5, 5, 5), 0.14), 'plaster': ((3, 3, 3), 0.07), 'bark': ((14, 14, 2), 0.25), 'foundation': ((4, 4, 4), 0.1), 'stone': ((5, 5, 5), 0.1)}


def quick_parent(obj, parent):
    """K.link_parent() without a scene update for each piece. Everything here stands loose until it gets its parent."""
    if obj.parent or parent.parent:
        return slow_parent(obj, parent)
    m = obj.matrix_basis.copy()
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_basis.inverted()
    obj.matrix_basis = m
    return obj


def round_as(r):
    """How many sides something round needs at radius r."""
    return 6 if r < 0.025 else 8 if r < 0.06 else 10 if r < 0.1 else 14 if r < 0.2 else 18 if r < 0.35 else 99


def fewer_faces(sh, center, radii, seg=16, rings=8, shape=None):
    """Shape.blob() with no more faces than its size needs: there are a thousand little ones."""
    r = max(radii)
    seg = min(seg, 6 if r < 0.03 else 8 if r < 0.06 else 10 if r < 0.12 else 14 if r < 0.2 else 24)
    return full_blob(sh, center, radii, seg, min(rings, max(4, round(seg * 0.6))), shape)


def fewer_sides(sh, center, r, h, axis=(0, 0, 1), seg=16, r2=None, smooth=True, bev=0.0):
    return full_cyl(sh, center, r, h, axis, min(seg, round_as(max(r, r2 or 0))), r2, smooth, bev if r > 0.12 else 0.0)


def fewer_turns(sh, profile, center=(0, 0, 0), seg=20, smooth=True):
    return full_lathe(sh, profile, center, min(seg, round_as(max(p[0] for p in profile)) + 2), smooth)


def fewer_rings(sh, center, R_, r, axis=(0, 0, 1), seg=28, ring=8, a0=0.0, a1=360.0, wobble=None):
    return full_torus(sh, center, R_, r, axis, min(seg, round_as(R_) + 2), min(ring, 4 if r < 0.018 else 5 if r < 0.028 else 6), a0, a1, wobble)


slow_parent, K.link_parent = K.link_parent, quick_parent
full_cyl, Shape.cyl = Shape.cyl, fewer_sides
full_lathe, Shape.lathe = Shape.lathe, fewer_turns
full_torus, K.torus = K.torus, fewer_rings
full_blob, Shape.blob = Shape.blob, fewer_faces
flat_letters, plain_box = K.letters, Shape.box


def fewer_bevels(sh, lo, hi, bev=0.0, *a, **k):
    """No bevel on a small box: nobody sees it."""
    d = Vector(hi) - Vector(lo)
    return plain_box(sh, lo, hi, 0.0 if bev and bev < 0.0125 and max(abs(d.x), abs(d.y), abs(d.z)) < 0.75 else bev, *a, **k)


Shape.box = fewer_bevels
K.letters = lambda sh, text, fr, height, depth=0.03, fat=0.0, spacing=1.0, slant=0.0, curve=2: flat_letters(sh, text, fr, height, depth, fat, spacing, slant, min(curve, 3 if height > 0.19 else 2))


def rope(sh, pts, rad, seg=8, closed=False):
    """A smooth tube through pts that doesn't twist: Shape.tube() turns its rings where the line changes direction. rad: one radius or a list."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    rad = rad if isinstance(rad, (list, tuple)) else [rad] * n
    rings, a = [], None
    for i, p in enumerate(pts):
        t = ((pts[(i + 1) % n] - pts[i - 1]) if closed else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])).normalized()
        a = t.orthogonal() if a is None else a - t * a.dot(t)
        a.normalize()
        b = t.cross(a)
        rings.append([sh.bm.verts.new(p + (a * math.cos(2 * PI * k / seg) + b * math.sin(2 * PI * k / seg)) * rad[i]) for k in range(seg)])
    for i in range(n if closed else n - 1):
        u, v = rings[i], rings[(i + 1) % n]
        o = 0
        if closed and i == n - 1:                 # the last ring meets the first one turned a little: the nearest corners
            o = min(range(seg), key=lambda k: (v[k].co - u[0].co).length)
        for k in range(seg):
            sh.bm.faces.new((u[k], u[(k + 1) % seg], v[(k + 1 + o) % seg], v[(k + o) % seg])).smooth = True
    if not closed:
        sh.bm.faces.new(list(reversed(rings[0])))
        sh.bm.faces.new(rings[-1])
    return sh


def mesh_of(q):
    me = bpy.data.meshes.new('tmp')
    q.bm.to_mesh(me)
    q.bm.free()
    return me


def on(host, name, m, c, half, h, look, turn=0.0, **k):
    k.setdefault('gap', GAP)
    p, d = K.thing(B, name, m, c, half, h, look, None if name in LOOSE else host, turn, **k)
    d.g = K.at_(c, turn)
    return p, d


def boxes(q, *bs, bev=0.0, fr=None):
    for b in bs:
        K.sb(q, *b, bev, fr)
    return q


def words(p, m, s, o, n, h, tilt=0.0, depth=0.012, fat=0.003, spacing=1.05, curve=2):
    return R.words(B, p, m, s, Vector(o), Vector(n), h, depth, fat, spacing, tilt, curve)


def plaque(host, name, m, c, n, w, h, d, look, screws=((0, 0),), at=None, force=True, mc=0.0, tilt=0.0):
    """Something flat that hangs on an upright face through c that looks along n: w wide, h high and d thick, drawn by look(shape) in its own
    frame (x right, y up, z out). screws: their places (x, y) on its front. It hides a screw of host behind its middle, or at at=(x, y)."""
    fr = facing(Vector(c) + Vector(n) * GAP, n) @ Matrix.Rotation(tilt * D2R, 4, 'Z')
    f = Fine()
    f.px.box(V(-w / 2, -h / 2, 0), V(w / 2, h / 2, d), 0, fr)
    f.look(lambda q: into(q, look, fr))
    p = part(name, m, f, mc)
    for i, (x, y) in enumerate(screws):
        scr(p, fr @ V(x, y, d), n, i == 0, mc if i == 0 else mc + 0.2)
    if host is not None and at is not False:
        a = at or (0, 0)
        anchor(host, fr @ V(a[0], a[1], -GAP), n, mc)

    def d2(m2, fn, paint=False):
        o = deco(p, m2, into(Shape(), fn, fr))
        return decal(o) if paint else o
    d2.fr = fr
    return p, d2


def smooth_burrow(f, fr, hu, hv, depth):
    """The walls of a K.hollow() on one smooth curve, without the steps of its grid (as in dinosaur.py). fr is the frame it returned."""
    inv = fr.inverted()
    at = {v: inv @ v.co for v in f.bm.verts}
    q_of = lambda v: (abs(at[v].x / hu) ** 3 + abs(at[v].y / hv) ** 3) ** (1 / 3)  # noqa: E731
    deep = [v for v, p in at.items() if -0.03 < p.z < depth - 0.01]

    def move(v, p):
        at[v], v.co = p, fr @ p
    for v in deep:                             # where the rim crosses an edge of the grid, the nearest end goes onto it
        for w in [h.other_vert(v) for h in v.link_edges]:
            if q_of(w) > 1.002 and q_of(v) < 0.998:
                o = v if 1 - q_of(v) < q_of(w) - 1 else w
                k = 1 / q_of(o)
                move(o, V(at[o].x * k, at[o].y * k, at[o].z))
    for v in deep:
        move(v, V(at[v].x, at[v].y, depth - depth * 1.01 * (1 - max(0.0, 1 - max(0.0, 1 - q_of(v)) / 0.24) ** 3)))
    rim = lambda v: abs(q_of(v) - 1) < 0.004  # noqa: E731
    for h in {h for v in deep for h in v.link_faces if len(h.verts) == 4}:
        o = list(h.verts)
        for e in (0, 1):                       # folded along the rim, not across it
            if rim(o[e]) and rim(o[e + 2]) and not (rim(o[1 - e]) or rim(o[3 - e])):
                bmesh.utils.face_split(h, o[e], o[e + 2])
                break
    for h in {h for v in deep for h in v.link_faces}:
        h.smooth = min((inv @ v.co).z for v in h.verts) < depth - 0.005         # what lies in the front stays flat


def pet(name, kind, c, turn=0.0, k=1.0, host=None, **kw):
    if name in LOOSE:
        host = None
    base = kw.get('base', 0.0)
    p, d = R.pet(B, name, kind, c, turn, k, host, **kw)
    d.M = Matrix.Translation((0, 0, base)) @ Matrix.Scale(k, 4)
    return p, d


def hd(d, m, fn, paint=False):
    """Something on the head of a pet() or a birdie()."""
    return d(m, lambda q: into(q, fn, d.head), paint)


def fine(q, *b, step=0.3, bev=0.0):
    """A box for a look, cut into a grid for the shading."""
    t = bx(*b, step)
    t.px.bm.free()
    q.bm.from_mesh(mesh_of(t))
    return q


def lighter(ratio=0.36, face=0.0026):
    """Fewer triangles on small round things (heads, frogs, tubes, cushions): nobody sees them. Per loose piece of a mesh: only the ones
    that are smooth all over and finer than need be. Lettering, boxes and big faces stay as they are."""
    n0 = n1 = 0
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or 'proxy' in o.name or 'foam' in o.name:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        seen, fine = set(), []
        for f0 in bm.faces:
            if f0 in seen:
                continue
            seen.add(f0)
            isle, todo = [], [f0]
            while todo:
                f = todo.pop()
                isle.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in seen:
                            seen.add(g)
                            todo.append(g)
            if len(isle) > 22 and sum(f.smooth for f in isle) > 0.8 * len(isle) and sum(f.calc_area() for f in isle) < face * len(isle):
                fine += isle
        if len(fine) > 60:
            bits, tris = bm.copy(), lambda b: sum(len(f.verts) - 2 for f in b.faces)  # noqa: E731
            bm.faces.ensure_lookup_table()
            bits.faces.ensure_lookup_table()
            ids = {f.index for f in fine}
            bmesh.ops.delete(bits, geom=[f for f in bits.faces if f.index not in ids], context='FACES')
            bmesh.ops.delete(bm, geom=fine, context='FACES')
            a = tris(bits)
            me = bpy.data.meshes.new('tmp')
            bits.to_mesh(me)
            t = bpy.data.objects.new('tmp', me)
            bpy.context.scene.collection.objects.link(t)
            m = t.modifiers.new('lighter', 'DECIMATE')
            m.ratio = ratio
            new = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            for f in new.polygons:
                f.use_smooth = True
            n0, n1 = n0 + a, n1 + sum(len(f.vertices) - 2 for f in new.polygons)
            bm.from_mesh(new)
            bm.to_mesh(o.data)
            bpy.data.objects.remove(t)
            bits.free()
        bm.free()
    print('small round things:', n0, '->', n1, 'triangles')
    return n0 - n1


# ===================================================================== the plan =====================================================================
# -y is the street, z is up. The house stands in the middle, its gable to the street; the dragon lives on its left, and the queue goes round it.
GX, GY = 4.7, 3.5                                       # half the ground
G0, G1, LO = 0.2, 0.45, 0.456                           # the foundation, and the bottom of the soil
ST, SZ = 2.066, 2.3                                     # the street: its underside and its top
CX, CY0, CY1 = 2.94, -1.64, 2.24                        # the cellar: x -CX..CX, y CY0..CY1
VZ, CZ = 0.58, 1.24                                     # the floor of the shrews, and of the cellar over them
XC = 0.3                                                # the middle of the house
HX0, HX1, HY0, HY1 = -1.7, 2.3, -1.5, 2.1               # the ground floor
F1, F2 = 3.8, 5.2                                       # the floors of the bathroom and of the attic
SL, RU, EH = 1.04, 7.7, 2.5                             # the roof: its slope, the underside of its ridge, half its width at the eaves
RA = math.atan(SL)
RY0, RY1 = -2.2, 2.6                                    # the roof from front to back
E = 0.004
SOIL, GROUND, HOLES, FOUND, FLOOR, WALL, ROOF, PARTS = {}, {}, {}, {}, {}, {}, {}, {}
INNER = []                                              # the insides of the walls, with the way they look
LOOSE = set()                                           # these hide no screw
STREET = set()                                          # what bend() leaves alone


def ground(x, y):
    return R.host_at(GROUND, x, y)


def street(name, m, x, y, half, h, look, turn=0.0, host=0, z=SZ, **k):
    """A thing in the street."""
    return on(ground(x, y) if host == 0 else host, name, m, V(x, y, z + GAP), half, h, look, turn, **k)


def indoors(f, name, m, x, y, half, h, look, turn=0.0, **k):
    """A thing on a floor: f is 'h' (the hall), 'b' (the bathroom), 'a' (the attic), 'c' (the cellar) or 's' (the shrews)."""
    z = {'h': SZ, 'b': F1, 'a': F2, 'c': CZ, 's': VZ}[f]
    return on(room(f, x), name, m, V(x, y, z + GAP), half, h, look, turn, **k)


def room(f, x):
    return FLOOR[f, 0 if x < (XC if f in 'hba' else 0.0) else 1]


def guest(f, name, coat, legs, x, y, turn, h, hair, style, arms, extra=None):
    z = {'h': SZ, 'b': F1, 'a': F2, 'c': CZ}[f]
    return man(name, coat, legs, x, y, turn, h, hair, style, arms, extra, host=room(f, x), z=z)


def up(name, m, px, look, mc=0.0, bev=0.0, fr=None):
    """A part: px are its boxes for the screws (x0, x1, y0, y1, z0, z1) or a function(shape), look(shape) draws it, both in the world or in fr."""
    fr = fr or Matrix.Identity(4)
    f = Fine()
    if callable(px):
        into(f.px, px, fr)
    else:
        for x0, x1, y0, y1, z0, z1 in px:
            f.px.box(V(x0, y0, z0), V(x1, y1, z1), 0, fr)
    f.look(lambda q: into(q, look or (lambda s: boxes(s, *px, bev=0.03)), fr))
    p = part(name, m, f, mc, bev=bev)

    def d(m2, fn, paint=False):
        o = deco(p, m2, into(Shape(), fn, fr))
        return decal(o) if paint else o
    d.fr = fr
    return p, d


def txt(d, m, s, o, n, h, depth=0.008, fat=0.003, sp=1.05, tilt=0.0):
    """Lettering on something drawn with a deco(): through o, looking along n."""
    fr = facing(V(*o), n) @ Matrix.Rotation(tilt * D2R, 4, 'Z')
    return d(m, lambda q: K.letters(q, s, fr, h, depth, fat, sp), True)


def tb(q, pts, r, n=3, seg=6):
    """A soft line through points."""
    P, rr = K.flowing([V(*p) for p in pts], r, n)
    return rope(q, P, rr, seg)


def man(name, coat, legs, x, y, turn, h, hair, style, arms, extra=None, host=0, z=SZ, mc=0.0, c=None):
    """Somebody in the street or in the house. extra(d) dresses them: d(m, fn) draws around their feet at h = 0.72."""
    c = V(x, y, z + GAP) if c is None else c
    h_ = ground(x, y) if host == 0 else host

    def more(p, k):
        def d(m, fn, paint=False):
            o = deco(p, m, into(Shape(), fn, Matrix.Scale(k, 4)))
            return decal(o) if paint else o
        extra(d)
    if h_ is not None and name not in LOOSE:
        anchor(h_, c - Z * GAP, Z)
    return K.folk(B, name, coat, legs, c, turn, h, hair, style, arms, more if extra else None, mc)


def quad(q, pts):
    return q.bm.faces.new([q.bm.verts.new(p) for p in pts])


def spread(a, b, holes):
    """The pieces of a..b outside the holes [(c, d), ...]."""
    out = [(a, b)]
    for c, d in holes:
        out = [r for p, q in out for r in ((p, min(q, c)), (max(p, d), q)) if r[1] - r[0] > 1e-4]
    return out


def wall(name, m, o, n, w, h, t=0.13, ops=(), rise=None, tiles=None, inner='inside', base=None, size=0.17, step=0.4, mc=0.0):
    """An upright wall whose outer face looks along n; o is the middle of that face's foot. To the screws it is a plain slab. ops: openings
    (u, sill, half width, height, kind), measured from o: kind 'w<cols>x<rows>' is a window, 'hole' stays open, 'door' gets a door.
    rise: the top above h, as [(u, height), ...] from left to right: a gable, a slope. tiles: the colour of some of its boards. Returns the part and its frame (x to the right as you
    look at it, y up, z out)."""
    fr = facing(V(*o), n)
    f = Fine()
    top = rise or [(-w / 2, 0), (w / 2, 0)]
    f.px.prism([fr @ V(-w / 2, 0, -t), fr @ V(w / 2, 0, -t)] + [fr @ V(u, h + v, -t) for u, v in reversed(top)], fr.to_3x3() @ (Z * t))
    P = lambda u, v, z: fr @ V(u, cap(u, v), z)
    us, vs = {-w / 2, w / 2}, {0.0, h}
    for u, sill, hw, hh, _ in ops:
        us |= {u - hw, u + hw}
        vs |= {sill, sill + hh}

    def cut(ts):
        ts = sorted(ts)
        r = []
        for a, b in zip(ts, ts[1:]):
            r += K.span(a, b, max(1, math.ceil((b - a) / step - 0.2)))[:-1]
        return r + [ts[-1]]
    if rise:
        us |= {u for u, _ in rise}
        vs |= {h + max(v for _, v in rise)}

    def cap(u, v):
        """v, or the top of the wall at u if that is lower."""
        for (a, x), (b, y) in zip(top, top[1:]):
            if a <= u <= b:
                return min(v, h + x + (y - x) * (u - a) / (b - a))
        return v
    us, vs = cut(us), cut(vs)
    full = lambda i, j: 0 <= i < len(us) - 1 and 0 <= j < len(vs) - 1 and not any(u - hw - 1e-6 < us[i] and us[i + 1] < u + hw + 1e-6 and s - 1e-6 < vs[j] and vs[j + 1] < s + hh + 1e-6 for u, s, hw, hh, _ in ops)

    def look(q):
        for i in range(len(us) - 1):
            for j in range(len(vs) - 1):
                if not full(i, j):
                    continue
                a, b, c, d = us[i], us[i + 1], vs[j], vs[j + 1]
                quad(q, [P(a, c, 0), P(b, c, 0), P(b, d, 0), P(a, d, 0)])
                quad(q, [P(b, c, -t), P(a, c, -t), P(a, d, -t), P(b, d, -t)])
                for (di, dj), (p, r) in (((-1, 0), ((a, d), (a, c))), ((1, 0), ((b, c), (b, d))), ((0, -1), ((a, c), (b, c))), ((0, 1), ((b, d), (a, d)))):
                    if not full(i + di, j + dj):
                        quad(q, [P(*p, 0), P(*p, -t), P(*r, -t), P(*r, 0)])
        bmesh.ops.remove_doubles(q.bm, verts=q.bm.verts, dist=1e-5)
    f.look(look)
    p = part(name, m, f, mc)
    line = lambda q, a, b, c, d, z=0.0026: quad(q, [P(a, c, z), P(b, c, z), P(b, d, z), P(a, d, z)])
    def slope(u):
        for (a, c), (b, d) in zip(top, top[1:]):
            if a <= u <= b:
                return h + c + (d - c) * (u - a) / (b - a)
        return h
    if tiles:                  # upright boards, some of them in another shade
        q, g = Shape(), 0.006
        cols = max(2, round(w / size))
        for i in range(cols):
            a, b = -w / 2 + i * w / cols, -w / 2 + (i + 1) * w / cols
            wide = i % 3 == 1 or i % 7 == 4
            u0, u1 = (a + g, b - g) if wide else (b - g, b + g)
            if not wide and i == cols - 1:
                continue
            cuts = [(s, s + hh) for x, s, hw, hh, _ in ops if x - hw < u1 and u0 < x + hw]
            hi = min(slope(u0), slope(u1))
            for c, d in spread(0, hi, cuts):
                line(q, u0, u1, c, d)
        decal(deco(p, tiles, q))
    if base:
        bm, bh = base
        q = Shape()
        for a, b in spread(-w / 2, w / 2, [(u - hw, u + hw) for u, s, hw, hh, _ in ops if s < bh]):
            q.box(V(a, 0, -0.01), V(b, bh, 0.016), 0, fr)
        deco(p, bm, q)
    if inner:
        q = Shape()
        for i in range(len(us) - 1):
            for j in range(len(vs) - 1):
                if full(i, j):
                    quad(q, [P(us[i + 1], vs[j], -t - 0.006), P(us[i], vs[j], -t - 0.006), P(us[i], vs[j + 1], -t - 0.006), P(us[i + 1], vs[j + 1], -t - 0.006)])
        INNER.append((decal(deco(p, inner, q)), -(fr.to_3x3() @ Z)))
    wf, gl, dr = Shape(), Shape(), Shape()
    for u, s, hw, hh, kind in ops:
        if kind == 'hole':
            continue
        e = 0.035
        lo = s if kind != 'door' else 0.0
        for a, b, c, d in ((u - hw, u - hw + e, lo, s + hh), (u + hw - e, u + hw, lo, s + hh), (u - hw, u + hw, s + hh - e, s + hh)) + (((u - hw, u + hw, s, s + e),) if kind != 'door' else ()):
            wf.box(V(a, c, -t * 0.75), V(b, d, 0.012), 0, fr)
        if kind == 'door':
            dr.box(V(u - hw + e, 0.01, -t * 0.55), V(u + hw - e, s + hh - e, -t * 0.25), 0, fr)
            gl.box(V(u - hw * 0.5, s + hh * 0.55, -t * 0.26), V(u + hw * 0.5, s + hh * 0.86, -t * 0.2), 0, fr)
            continue
        nc, nr = (int(x) for x in kind[1:].split('x'))
        for k in range(1, nc):
            a = u - hw + 2 * hw * k / nc
            wf.box(V(a - 0.011, s + e, -t * 0.62), V(a + 0.011, s + hh - e, -t * 0.3), 0, fr)
        for k in range(1, nr):
            a = s + hh * k / nr
            wf.box(V(u - hw + e, a - 0.011, -t * 0.62), V(u + hw - e, a + 0.011, -t * 0.3), 0, fr)
        gl.box(V(u - hw + 0.02, s + 0.02, -t * 0.5), V(u + hw - 0.02, s + hh - 0.02, -t * 0.42), 0, fr)
        wf.box(V(u - hw - 0.03, s - 0.035, -t * 0.4), V(u + hw + 0.03, s + 0.004, 0.045), 0, fr)
    for m2, q in (('trim', wf), ('glass', gl), ('wood_b', dr)):
        if q.bm.faces:
            deco(p, m2, q)
        else:
            q.bm.free()
    return p, fr


def dug(key, outline, side, z0, z1, u0, u1, v0, v1, dp=0.84, step=0.1):
    """A block of soil with a burrow in the face over its edge number side."""
    f = Fine()
    fr = K.hollow(f, outline, side, z0, z1, u0, u1, v0, v1, dp, step=step, even=True)
    smooth_burrow(f, fr, (u1 - u0) / 2, (v1 - v0) / 2, dp)
    p = part('soil', 'soil', f)
    SOIL[key] = p
    a, b = (V(*outline[side], 0), V(*outline[(side + 1) % 4], 0))
    n = (b - a).normalized().cross(Z)
    HOLES[key] = (fr, v0, {(0, -1): 0, (1, 0): 90, (0, 1): 180, (-1, 0): -90}[round(n.x), round(n.y)], dp)
    ln = (b - a).length
    ex = (b - a).normalized()
    K.soil_face(B, p, a, ex, ln, n, z0, z1, RND, lambda u, z: u0 - 0.1 < u < u1 + 0.1 and v0 - 0.1 < z < v1 + 0.1)
    return p, fr


def nook(i, name, m, u, half, h, look, turn=0, deep=0.42, **k):
    """A thing in burrow i of the soil: u along it, deep from its back wall. Its screw is in front."""
    fr, v0, t0, _ = HOLES[i]
    c = fr @ V(u, 0, deep)
    c.z = v0 + GAP + k.pop('z', 0.0)
    t = t0 + turn
    k.setdefault('at', (0, -half[1], 0.18))
    k.setdefault('n', -Y)
    p, d = on(None, name, m, c, half, h, look, t, **k)
    d.w = lambda m2, s, o, sz, **kw: words(p, m2, s, at_(c, t) @ Vector(o), at_(V(0, 0, 0), t).to_3x3() @ -Y, sz, **kw)
    d.g = at_(c, t)
    return p, d


def dweller(i, name, kind, u, k=0.75, turn=0, deep=0.42, **kw):
    """An animal in a burrow, with the screw on its belly."""
    body_, bits, H = R.critter(kind, **kw)
    S = Matrix.Scale(k, 4)
    p, d = nook(i, name, R.KINDS[kind][0], u, (0.17, 0.165), 0.58 * k, lambda q: into(q, body_, S), turn, deep)
    dk = lambda m2, fn, paint=False: d(m2, lambda q: into(q, fn, S), paint)  # noqa: E731
    bits(dk)
    dk.head, dk.raw, dk.w = H, d, d.w
    return p, dk


def hole(key):
    """The wall of a burrow to draw on: x to the right, y up, z out; and half its width."""
    fr = HOLES[key][0]
    return lambda m, fn, paint=False: (decal if paint else (lambda o: o))(deco(SOIL[key], m, into(Shape(), fn, fr))), fr


def wallboard(key, m, ink, s, u, v, w, h, size):
    """A sign on the back wall of a burrow, standing forward so that the light finds it."""
    d, fr = hole(key)
    d(m, lambda q: q.box(V(u - w / 2, v - h / 2, 0.14), V(u + w / 2, v + h / 2, 0.165), 0.006))
    d('wood_b', lambda q: [q.cyl(V(u + e * w * 0.38, v, 0.07), 0.012, 0.15, axis=Z, seg=6) for e in (-1, 1)])
    ls = s.split('\n')
    for i, t in enumerate(ls):
        decal(deco(SOIL[key], ink, K.letters(Shape(), t, fr @ Matrix.Translation(V(u, v + ((len(ls) - 1) / 2 - i) * size * 1.35, 0.166)), size, 0.01, 0.003, 1.05, curve=2)))


def cosy(key, hu, hv, seed):
    """Roots through the roof, and what stands on the shelf."""
    d, _ = hole(key)
    r = random.Random(seed)
    d('soil_c', lambda q: [tb(q, [(u, hv + 0.02, 0.2), (u + r.uniform(-0.05, 0.05), hv * 0.75, 0.24), (u + r.uniform(-0.08, 0.08), hv * r.uniform(0.35, 0.6), 0.2)], [0.03, 0.02, 0.005], 3, 5) for u in (-hu * 0.82, -hu * 0.68, hu * 0.7, hu * 0.84)])
    if hv > 0.5:
        for e in (-1, 1):
            u = e * hu * 0.72
            d('wood_b', lambda q: q.box(V(u - 0.17, 0.12, 0.05), V(u + 0.17, 0.145, 0.2), 0.004))  # noqa: B023
            for j in range(3):
                m = r.choice(('red', 'teal', 'yellow', 'white', 'blue', 'cream'))
                d(m, lambda q: q.cyl(V(u - 0.1 + 0.1 * j, 0.145 + 0.045, 0.13), 0.034, 0.09, axis=Y, seg=9) if (j + seed) % 2 else q.box(V(u - 0.135 + 0.1 * j, 0.145, 0.09), V(u - 0.075 + 0.1 * j, 0.27, 0.17), 0.004))  # noqa: B023


# ----- what everybody has with them today
def towel(d, m='towel', side=1, m2='white'):
    """A towel over a shoulder, for man()'s extra()."""
    x0, x1 = (0.045 * side, 0.125 * side)
    row = [(-0.125, 0.3), (-0.128, 0.42), (-0.1, 0.545), (0.0, 0.59), (0.09, 0.545), (0.125, 0.42), (0.13, 0.34)]
    d(m, lambda q: K.sheet(q, [[V(x, y, z) for y, z in row] for x in ((x0, x1) if side > 0 else (x1, x0))], 0.022))
    d(m2, lambda q: K.sb(q, min(x0, x1) - 0.004, max(x0, x1) + 0.004, -0.143, -0.12, 0.33, 0.355) and K.sb(q, min(x0, x1) - 0.004, max(x0, x1) + 0.004, -0.143, -0.12, 0.38, 0.39))


def rolled(d, m='towel_b', o=(0, -0.2, 0.33)):
    """A towel rolled up in two arms."""
    d(m, lambda q: q.cyl(V(*o), 0.06, 0.3, axis=X, seg=12))
    d('white', lambda q: [q.cyl(V(o[0] + e * 0.1, o[1], o[2]), 0.0625, 0.022, axis=X, seg=12) for e in (-1, 1)])


def brush(d, a, b):
    """A back brush from a to b."""
    hold(d, 'wood', a, b, 0.011)
    d('wood_b', lambda q: q.blob(V(*b), (0.04, 0.03, 0.055), seg=9, rings=6))
    d('white', lambda q: q.box(V(*b) + V(-0.028, -0.055, -0.04), V(*b) + V(0.028, -0.02, 0.04), 0.004))


hold = R.hold


def suds(q, o, r, n, k=1.0, seed=1):
    """A heap of foam round o, r = (x, y, z) wide."""
    g = random.Random(seed)
    q.blob(V(*o), (r[0] * 0.8, r[1] * 0.8, r[2] * 0.75), seg=16, rings=9)
    for _ in range(n):
        v = V(g.gauss(0, 1), g.gauss(0, 1), g.gauss(0.2, 0.9)).normalized()
        a = g.uniform(0.07, 0.15) * k
        q.blob(V(o[0] + v.x * r[0] * 0.8, o[1] + v.y * r[1] * 0.8, o[2] + v.z * r[2] * 0.78), (a, a, a * 0.9), seg=9, rings=6)
    return q


def quack(d, o, k=0.5, turn=0.0):
    K.duck(d, k, o, turn=turn)


# ===================================================================== in the soil =====================================================================
def cut_face(p, a, b, z0, z1, screws=(), skip=None):
    a, b = V(*a, 0), V(*b, 0)
    ex = (b - a).normalized()
    n = ex.cross(Z)
    K.soil_face(B, p, a, ex, (b - a).length, n, z0, z1, RND, skip)
    for i, (u, z) in enumerate(screws):
        scr(p, a + ex * u + Z * z, n, i == 0, 0.1 * i)


def under(x, y):
    anchor(R.host_at(FOUND, x, y), V(x, y, G1), Z, 0.1)


def earth():
    for (x0, x1, y0, y1), p in R.slabs(B, 'foundation', (-GX, 0.0, GX), (-GY, 0.0, GY), G0, G1).items():
        FOUND[x0, x1, y0, y1] = p
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        for u, w in ((1.62, 1.15), (1.62, -1.15), (-1.62, 1.2)):
            scr(p, V(xm + u, ym + w, G0), -Z, True)
        for s in p.children:
            if s.name.startswith('screw'):
                s['force'] = 1
        # the last of the bath water, for who looks underneath
        fr = Matrix.Translation(V(xm, ym, G0)) @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1))).to_4x4()
        if y0 < 0:
            decal(deco(p, 'yellow', K.letters(Shape(), 'NIET' if x0 < 0 else 'DRINKEN', fr @ Matrix.Translation(V(0.86, 0.35, -0.035) if x0 < 0 else V(0.86, -0.38, -0.035)), 0.34, 0.1, 0.004, 1.05, curve=2)))
        else:
            deco(p, 'water', into(Shape(), lambda q: [q.blob(V(-0.64 + 0.28 * k, -0.05 + 0.16 * math.sin(k * 2.2), 0.0), (0.12 - 0.012 * k, 0.09, 0.05), seg=12, rings=7) for k in range(6)], fr))
            deco(p, 'copper', into(Shape(), lambda q: q.cyl(V(-0.98, -0.05, 0.03), 0.15, 0.16, seg=18), fr))
            quack(lambda m, fn: deco(p, m, into(Shape(), fn, fr @ Matrix.Translation(V(0.95, 0.05, -0.02)))), (0, 0, 0), 1.0, 60)  # noqa: B023
    top = ST - 0.006
    cut = (-GX, -1.6, 1.6, GX)
    for i, (x0, x1) in enumerate(zip(cut, cut[1:])):
        a, b = x0 + E * (i > 0), x1 - E * (i < 2)
        L = b - a
        for k, (y0, y1, side) in enumerate(((-GY, CY0 - E, 0), (CY1 + E, GY, 2))):
            key = 'FB'[k], i
            p, fr = dug(key, [(a, y0), (b, y0), (b, y1), (a, y1)], side, LO, top, 0.4, L - 0.4, 0.7, 1.72, step=0.085)
            n, y = (-Y, y0) if k == 0 else (Y, y1)
            for u, z, mc in ((0.19, 0.72 + 0.2 * (i == 1), 0), (L - 0.19, 1.8 - 0.2 * (i == 1), 0.1)):
                scr(p, V(a + u if k == 0 else b - u, y, z), n, not mc, mc)
            if i != 1:
                s = -1 if i == 0 else 1
                q = [(s * GX, y0), (s * GX, y1)]
                cut_face(p, *(q if s > 0 else q[::-1]), LO, top, ((0.62, 1.2),))
            anchor(p, V((a + b) / 2 + 0.2, (y0 + y1) / 2 - 0.5 * (1 if k == 0 else 0) + (0.05 if k else 0), top), Z)
            under((a + b) / 2 + (0.5 if i == 1 else 0), -2.6 if k == 0 else 2.9)
    for i, s in enumerate((-1, 1)):
        c, d = CY0 + E, CY1 - E
        L = d - c
        pts = [(-GX, c), (-CX - E, c), (-CX - E, d), (-GX, d)] if s < 0 else [(CX + E, c), (GX, c), (GX, d), (CX + E, d)]
        p, fr = dug(('LR'[i], 0), pts, 3 if s < 0 else 1, LO, top, 0.6, L - 0.6, 0.7, 1.72, step=0.085)
        scr(p, V(s * GX, c + 0.3, 0.8), X * s, True)
        scr(p, V(s * GX, d - 0.3, 1.75), X * s, False, 0.1)
        anchor(p, V(s * 3.8, 0.9, top), Z)
        under(s * 3.6, 0.6)


def burrows():
    H = [(('F', 0), 1.05, 0.5), (('F', 1), 1.1, 0.5), (('F', 2), 1.05, 0.5), (('B', 0), 1.05, 0.5), (('B', 1), 1.1, 0.5), (('B', 2), 1.05, 0.5), (('L', 0), 1.25, 0.5), (('R', 0), 1.25, 0.5)]
    for i, (k, hu, hv) in enumerate(H):
        cosy(k, hu, hv, i)
    arms_up = ((-0.14, -0.14, 0.26), (0.14, -0.14, 0.26))
    drape = lambda d, m: d(m, lambda q: K.sheet(q, [[V(x, y, z) for y, z in ((-0.13, 0.2), (-0.125, 0.33), (-0.02, 0.4), (0.1, 0.33), (0.13, 0.22))] for x in (0.02, 0.12)], 0.02))  # noqa: E731
    cap_ = lambda d, m: hd(d, m, lambda q: q.blob(V(0, 0.01, 0.05), (0.118, 0.11, 0.085), seg=12, rings=7) and K.torus(q, V(0, 0.0, 0.03), 0.112, 0.016, seg=14))  # noqa: E731
    # ----- front left: the moles queue too, from below
    k = ('F', 0)
    wallboard(k, 'white', 'red', 'NOG 3 UUR', 0.05, 0.27, 1.06, 0.22, 0.13)
    for u, s_, t, m in ((-0.72, 1.0, -78, 'towel'), (-0.05, 0.86, -84, 'towel_c'), (0.62, 1.08, -70, 'towel_b')):
        p, d = dweller(k, 'molequeue', 'mole', u, s_, t, 0.42, eyes='shades', arms=arms_up)
        drape(d, m)
        if s_ == 0.86:
            cap_(d, 'pink')
    # ----- front, in the middle: scrubbed by an expert
    k = ('F', 1)
    wallboard(k, 'wood', 'white', 'SCHROBBER', 0.0, 0.28, 1.14, 0.22, 0.125)
    p, d = nook(k, 'scrubtub', 'wood_b', 0.38, (0.36, 0.24), 0.62, lambda q: q.lathe([(0.27, 0.0), (0.31, 0.3), (0.325, 0.305), (0.325, 0.33), (0.28, 0.33), (0.26, 0.2)], seg=22), 0, 0.46, at=(0, -0.29, 0.17))
    d('iron', lambda q: [K.torus(q, V(0, 0, z), r_, 0.012, seg=22) for z, r_ in ((0.07, 0.287), (0.24, 0.307))])
    d('foam', lambda q: suds(q, (0, 0, 0.3), (0.3, 0.29, 0.1), 16, 0.55, 3))
    body_, bits, H_ = R.critter('pig', legs=False, eyes='shut', arms=((-0.17, -0.12, 0.27), (0.17, -0.12, 0.27)), turn=-24)
    M = Matrix.Translation(V(0, 0, 0.14)) @ Matrix.Scale(0.85, 4)
    d('piglet', lambda q: into(q, body_, M))
    bits(lambda m2, fn, paint=False: d(m2, lambda q: into(q, fn, M), paint))
    p, d = dweller(k, 'scrubber', 'hedgehog', -0.36, 1.15, 122, 0.42, arms=((-0.1, -0.16, 0.26), (0.1, -0.16, 0.26)))
    d('foam', lambda q: [q.blob(V(*v), (0.05,) * 3, seg=7, rings=5) for v in ((0.03, 0.19, 0.27), (-0.05, 0.18, 0.2), (0.06, 0.17, 0.15))])
    # ----- front right: one has to look good for it
    k = ('F', 2)
    wallboard(k, 'plum', 'white', 'KAPPER', -0.3, 0.27, 0.86, 0.22, 0.14)
    p, d = dweller(k, 'curlers', 'rabbit', 0.1, 1.0, -14, 0.42, eyes='shut', arms=((-0.14, -0.12, 0.2), (0.14, -0.12, 0.2)))
    d('towel_b', lambda q: q.lathe([(0.1, 0.4), (0.15, 0.24), (0.155, 0.08)], seg=14))
    hd(d, 'pink', lambda q: [q.cyl(V(e * (0.04 + 0.011 * j), 0.0, 0.1 + 0.07 * j), 0.032, 0.09, axis=X, seg=9) for e in (-1, 1) for j in range(3)])
    p, d = dweller(k, 'hairdresser', 'raccoon', 0.68, 0.95, 48, 0.44, arms=((-0.08, -0.18, 0.4), (0.14, -0.12, 0.28)))
    d('steel', lambda q: [q.tube([V(-0.08, -0.2, 0.41), V(-0.08 + e * 0.03, -0.29, 0.45)], [0.008, 0.004], seg=5) for e in (-1, 1)])
    p, d = nook(k, 'mirror', 'gold', -0.6, (0.22, 0.17), 0.62, lambda q: K.torus(q, V(0, 0, 0.42), 0.17, 0.028, axis=Y, seg=24) and boxes(q, (-0.17, 0.17, -0.13, 0.12, 0.0, 0.05), (-0.025, 0.025, -0.02, 0.02, 0.04, 0.26), bev=0.01), 16, 0.42, at=(0, -0.13, 0.17))
    d('gold', lambda q: q.cyl(V(0, -0.1, 0.17), 0.13, 0.06, axis=Y, seg=16))
    d('glass', lambda q: q.cyl(V(0, 0, 0.42), 0.16, 0.012, axis=Y, seg=24))
    # ----- left, under the dragon: who thinks that it's them
    k = ('L', 0)
    wallboard(k, 'yellow', 'black', 'STOKERS', -0.1, 0.27, 1.0, 0.22, 0.14)
    p, d = nook(k, 'coalcart', 'wood_b', 0.72, (0.32, 0.22), 0.42, lambda q: boxes(q, (-0.3, 0.3, -0.19, 0.19, 0.12, 0.17), (-0.3, 0.3, -0.19, -0.15, 0.12, 0.32), (-0.3, 0.3, 0.15, 0.19, 0.12, 0.32), (-0.3, -0.26, -0.19, 0.19, 0.12, 0.32), (0.26, 0.3, -0.19, 0.19, 0.12, 0.32), bev=0.008), 0, 0.44)
    d('iron', lambda q: [q.cyl(V(x, y, 0.09), 0.085, 0.035, axis=Y, seg=14) for x in (-0.17, 0.17) for y in (-0.2, 0.2)])
    d('coal', lambda q: [q.blob(V(-0.2 + 0.1 * (j % 5), -0.1 + 0.1 * (j // 5), 0.32 + 0.03 * (j % 2)), (0.075, 0.065, 0.055), seg=6, rings=4) for j in range(15)])
    p, d = dweller(k, 'stoker', 'mole', 0.02, 1.08, 72, 0.42, eyes='shades', arms=((-0.05, -0.2, 0.3), (0.12, -0.17, 0.2)))
    hold(d, 'wood', (0.16, 0.02, 0.12), (-0.06, -0.38, 0.34))
    d('iron', lambda q: q.box(V(-0.15, -0.52, 0.33), V(0.01, -0.36, 0.355), 0.005))
    p, d = dweller(k, 'stoker', 'mouse', -0.72, 1.0, -30, 0.42, arms=((-0.17, -0.1, 0.42), (0.12, -0.14, 0.24)))
    cap_(d, 'red')
    d('white', lambda q: q.cyl(V(-0.17, -0.12, 0.45), 0.012, 0.16, axis=Y, seg=6))
    # ----- right: what happens to bath water
    k = ('R', 0)
    wallboard(k, 'white', 'green', 'KRUIDENTHEE', 0.0, 0.28, 1.34, 0.22, 0.125)
    p, d = nook(k, 'teakettle', 'copper', 0.66, (0.24, 0.2), 0.56, lambda q: q.lathe([(0.1, 0.12), (0.2, 0.18), (0.21, 0.32), (0.13, 0.44), (0.05, 0.46), (0.03, 0.52), (0.0, 0.53)], seg=20).tube([V(-0.17, 0, 0.26), V(-0.28, 0, 0.32), V(-0.31, 0, 0.42)], [0.04, 0.03, 0.022], seg=8), 0, 0.44, at=(0, -0.2, 0.28))
    d('copper', lambda q: q.cyl(V(0, -0.17, 0.28), 0.13, 0.08, axis=Y, seg=16))
    d('fire', lambda q: [q.blob(V(0.09 * math.cos(a), 0.07 * math.sin(a), 0.07), (0.04, 0.04, 0.075), seg=7, rings=5) for a in (0, 1.3, 2.6, 3.9, 5.2)])
    d('bark', lambda q: [q.cyl(V(0, 0, 0.03), 0.03, 0.4, axis=V(math.cos(a), math.sin(a), 0), seg=7) for a in (0.4, 1.5, 2.6)])
    for u, t, kd in ((-0.72, 38, 'mouse'), (-0.05, 24, 'frog')):
        p, d = dweller(k, 'teaguest', kd, u, 1.02, t, 0.42, arms=((-0.05, -0.17, 0.33), (0.12, -0.16, 0.3)), eyes='shut' if kd == 'mouse' else 'open')
        d('white', lambda q: q.lathe([(0.03, 0.31), (0.06, 0.33), (0.065, 0.4), (0.055, 0.4), (0.05, 0.36)], center=V(0.02, -0.2, 0), seg=12))
    # ----- behind left: swimming lessons, in the dry
    k = ('B', 0)
    wallboard(k, 'blue', 'white', 'ZWEMLES', -0.1, 0.27, 1.04, 0.22, 0.14)
    p, d = dweller(k, 'swimteacher', 'frog', 0.72, 1.12, 34, 0.42, arms=((-0.17, -0.1, 0.42), (0.14, -0.1, 0.26)))
    d('red', lambda q: q.lathe([(0.123, 0.2), (0.125, 0.12), (0.08, 0.06)], seg=14))
    d('steel', lambda q: q.cyl(V(0.0, -0.13, 0.32), 0.025, 0.03, axis=X, seg=8))
    for u, h_ in ((-0.62, 0.0), (0.05, 0.0)):
        p, d = nook(k, 'pupil', 'mouse' if u < -0.3 else 'mole', u, (0.27, 0.2), 0.4, lambda q: K.blend(q, [(V(0, 0, 0.27), (0.17, 0.085, 0.085)), (V(-0.2, 0, 0.3), (0.085, 0.08, 0.08)), (V(-0.29, 0, 0.29), (0.045, 0.035, 0.03))], 0.034) and [q.tube([V(-0.1, s * 0.07, 0.27), V(-0.17, s * 0.2, 0.28), V(-0.27, s * 0.24, 0.27)], [0.032, 0.028, 0.03], seg=7) for s in (-1, 1)] and [q.tube([V(0.13, s * 0.04, 0.26), V(0.26, s * 0.13, 0.27), V(0.33, s * 0.1, 0.27)], [0.036, 0.03, 0.034], seg=7) for s in (-1, 1)], 0, 0.42)  # noqa: B023
        d('wood', lambda q: q.cyl(V(0, 0, 0.09), 0.13, 0.18, seg=12))
        d('orange', lambda q: K.torus(q, V(0.02, 0, 0.27), 0.095, 0.035, axis=X, seg=16))
        d('black', lambda q: [q.blob(V(-0.265, e * 0.045, 0.325), (0.012,) * 3, seg=6, rings=4) for e in (-1, 1)] and q.blob(V(-0.335, 0, 0.292), (0.013,) * 3, seg=6, rings=4))
    # ----- behind, in the middle: the socks of the whole street
    k = ('B', 1)
    wallboard(k, 'white', 'plum', 'WASDAG', -0.1, 0.28, 0.94, 0.2, 0.13)
    p, d = nook(k, 'sockline', 'wood', -0.42, (0.62, 0.17), 0.66, lambda q: boxes(q, (-0.6, -0.55, -0.03, 0.03, 0, 0.62), (0.55, 0.6, -0.03, 0.03, 0, 0.62), (-0.66, -0.49, -0.14, 0.14, 0, 0.04), (0.49, 0.66, -0.14, 0.14, 0, 0.04), bev=0.008), 0, 0.42, at=(0.575, -0.03, 0.3))
    d('wood', lambda q: q.cyl(V(0.575, 0.0, 0.3), 0.13, 0.06, axis=Y, seg=14))
    d('rope', lambda q: tb(q, [(-0.57, 0, 0.6), (0, 0, 0.54), (0.57, 0, 0.6)], 0.009, 4, 5))
    for j, m in enumerate(('red', 'towel_b', 'yellow', 'plum', 'green')):
        x = -0.42 + 0.17 * j
        d(m, lambda q: tb(q, [(x, 0, 0.56 - 0.02 * (j in (1, 2, 3))), (x, 0, 0.42), (x + 0.015, -0.0, 0.37), (x + 0.075, 0, 0.35)], [0.034, 0.034, 0.038, 0.028], 3, 7))  # noqa: B023
    p, d = dweller(k, 'washer', 'mouse', 0.68, 1.1, 24, 0.42, arms=((-0.17, -0.13, 0.4), (0.1, -0.16, 0.24)))
    d('white', lambda q: q.lathe([(0.122, 0.3), (0.13, 0.2), (0.12, 0.1)], seg=14))
    d('orange', lambda q: tb(q, [(-0.17, -0.15, 0.42), (-0.17, -0.15, 0.3), (-0.2, -0.17, 0.24)], [0.03, 0.03, 0.022], 3, 7))
    # ----- behind right: the winter sleeper has a booking
    k = ('B', 2)
    wallboard(k, 'cream', 'dark', 'BAD IN MEI', 0.0, 0.28, 1.12, 0.2, 0.125)
    p, d = nook(k, 'winterbed', 'wood_b', 0.0, (0.56, 0.22), 0.4, lambda q: boxes(q, (-0.56, -0.5, -0.2, 0.2, 0, 0.42), (0.5, 0.56, -0.2, 0.2, 0, 0.3), (-0.52, 0.52, -0.2, 0.2, 0.07, 0.14), bev=0.012), 0, 0.44, at=(0.2, -0.2, 0.19))
    d('white', lambda q: q.blob(V(-0.34, 0, 0.2), (0.15, 0.17, 0.07), seg=12, rings=7))
    d('towel_c', lambda q: q.blob(V(0.13, -0.005, 0.2), (0.36, 0.21, 0.13), seg=18, rings=10))
    d('hedgehog', lambda q: q.blob(V(-0.32, -0.02, 0.3), (0.095, 0.085, 0.08), seg=12, rings=8).blob(V(-0.33, -0.11, 0.285), (0.03, 0.045, 0.027), seg=8, rings=5))
    d('spine', lambda q: [q.cyl(V(-0.32, 0.01, 0.31) + V(math.cos(a) * 0.09, abs(math.sin(a * 1.7)) * 0.06, math.sin(a) * 0.075), 0.013, 0.07, axis=V(math.cos(a), 0.4, abs(math.sin(a)) + 0.2), r2=0.001, seg=4) for a in K.span(0.0, PI, 14)])
    d('black', lambda q: [q.tube([V(-0.32 + e * 0.035 - 0.014, -0.098, 0.315), V(-0.32 + e * 0.035, -0.104, 0.306), V(-0.32 + e * 0.035 + 0.014, -0.098, 0.315)], [0.004] * 3, seg=4) for e in (-1, 1)] and q.blob(V(-0.335, -0.155, 0.29), (0.012,) * 3, seg=6, rings=4))
    quack(d, (0.42, 0, 0.29), 0.4, 40)


# ===================================================================== deepest of all =====================================================================
def shrews():
    """Under the cellar: the bath water of the whole street ends here, still warm. Nobody up there knows, and there's no queue."""
    for i, (a, b) in enumerate(((-CX + E, -E), (E, CX - E))):
        p = part('vaultfloor', 'tile', bx(a, b, CY0 + E, CY1 - E, LO, VZ, 0.4), bev=0.015)
        FLOOR['s', i] = p
        q = Shape()
        for x in K.span(a + 0.2, b - 0.2, 7):
            q.box(V(x - 0.006, CY0 + 0.05, VZ - 0.002), V(x + 0.006, CY1 - 0.05, VZ + 0.002))
        for y in K.span(-1.3, 1.9, 9):
            q.box(V(a + 0.03, y - 0.006, VZ - 0.002), V(b - 0.03, y + 0.006, VZ + 0.002))
        decal(deco(p, 'tile_b', q))
        for u, w, mc in (((a + b) / 2, -1.3, 0), ((a + b) / 2, 2.0, 0.1)):
            scr(p, V(u, w, VZ), Z, not mc, mc)
        under((a + b) / 2 + 0.3, 1.2)
        under((a + b) / 2 - 0.4, -0.7)
    sh = lambda *a, **k: indoors('s', *a, **k)  # noqa: E731
    H = 1.1 - 0.008 - VZ - GAP

    def shrew(d, o, turn, k=0.56, eyes='shut', **kw):
        body_, bits, H_ = R.critter('shrew', legs=False, eyes=eyes, **kw)
        M = at_(V(*o), turn, k)
        d('shrew', lambda q: into(q, body_, M))
        bits(lambda m2, fn, paint=False: d(m2, lambda q: into(q, fn, M), paint))
        return M @ H_

    def dimples(q, r0, r1, z0, z1):
        for j in range(4):
            z = z0 + (z1 - z0) * (j + 0.5) / 4
            r_ = r0 + (r1 - r0) * (j + 0.5) / 4
            for i in range(16):
                a = 2 * PI * (i + 0.5 * (j % 2)) / 16
                n_, t_ = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
                o_ = n_ * r_ + Z * z
                R_ = [q.bm.verts.new(o_ + v) for v in (t_ * 0.02, Z * 0.022, t_ * -0.02, Z * -0.022)]
                tip = q.bm.verts.new(o_ + n_ * 0.013)
                for i_ in range(4):
                    q.bm.faces.new((R_[i_], R_[(i_ + 1) % 4], tip)).smooth = True
    # ----- three thimbles, and who is in them
    for i, (x, y, t, m, eyes) in enumerate(((-0.62, -0.35, 18, 'steel', 'shut'), (0.5, -0.45, -14, 'gold', 'open'), (-0.42, 0.72, 6, 'copper', 'shut'))):
        p, d = sh('thimble', m, x, y, (0.27, 0.27), H, lambda q: q.lathe([(0.2, 0.0), (0.25, 0.24), (0.27, 0.245), (0.27, 0.275), (0.23, 0.275), (0.2, 0.18)], seg=24), t, at=(0.0, 0.17, H), n=Z)
        d('dark', lambda q: dimples(q, 0.203, 0.24, 0.03, 0.22))
        d('foam', lambda q: suds(q, (0, 0, 0.255), (0.24, 0.24, 0.07), 14, 0.5, i + 3))  # noqa: B023
        F_ = shrew(d, (0, -0.03, 0.17), 0, 0.6, eyes, arms=((-0.19, -0.1, 0.24), (0.19, -0.1, 0.24)), nod=-8)  # noqa: B023
        d(('towel', 'towel_b', 'towel_c')[i], lambda q: into(q, lambda s: s.blob(V(0, 0.01, 0.06), (0.115, 0.108, 0.075), seg=12, rings=7), F_))  # noqa: B023
        d('wood', lambda q: K.sb(q, -0.13, 0.13, 0.14, 0.2, 0.2, 0.505, 0.01))
    # ----- the end of the pipe, a brass tap as tall as they are
    p, d = sh('tap', 'copper', 1.55, 0.95, (0.3, 0.24), H, lambda q: rope(q, *K.flowing([V(0.2, 0.05, 0.0), V(0.2, 0.05, 0.3), V(0.12, 0.05, 0.42), V(-0.12, 0.05, 0.42), V(-0.2, 0.05, 0.36), V(-0.2, 0.05, 0.28)], [0.075] * 6, 4), 14), 0, at=(0.0, 0.05, H))
    d('brass', lambda q: [K.torus(q, V(0.2, 0.05, z), 0.078, 0.02, seg=16) for z in (0.06, 0.24)] and q.cyl(V(0.0, 0.05, 0.48), 0.14, 0.06, seg=18))
    d('water', lambda q: tb(q, [(-0.2, 0.05, 0.28), (-0.2, 0.05, 0.02)], [0.045, 0.06], 3, 8) and q.cyl(V(-0.2, 0.05, 0.012), 0.2, 0.02, seg=20))
    # ----- the desk: always a place
    p, d = sh('shrewdesk', 'wood', -1.75, -0.55, (0.42, 0.2), H, lambda q: boxes(q, (-0.4, 0.4, -0.16, 0.12, 0, 0.27), (-0.43, 0.43, -0.19, 0.15, 0.27, 0.3), bev=0.015), 14, at=(0.24, 0.1, H))
    d('white', lambda q: q.box(V(-0.37, -0.175, 0.04), V(0.37, -0.155, 0.24), 0.005))
    txt(d, 'green', 'PLAATS VRIJ', (0, -0.176, 0.14), -Y, 0.09, 0.012)
    shrew(d, (-0.12, 0.12, 0.13), 0, 0.62, 'open', arms=((-0.17, -0.14, 0.28), (0.2, -0.1, 0.42)))
    d('wood_b', lambda q: K.sb(q, 0.11, 0.37, 0.06, 0.13, 0.28, 0.505, 0.01))
    d('gold', lambda q: [q.cyl(V(0.17 + 0.07 * j, 0.05, 0.42), 0.012, 0.02, axis=Y, seg=6) for j in range(3)])
    # ----- a matchbox is a fine sauna
    p, d = sh('sauna', 'yellow', 2.1, -0.65, (0.46, 0.3), H, lambda q: boxes(q, (-0.46, 0.46, 0.26, 0.29, 0, 0.5), (-0.46, -0.43, -0.24, 0.27, 0, 0.5), (0.43, 0.46, -0.24, 0.27, 0, 0.5), (-0.46, 0.46, -0.24, 0.29, 0.47, 0.5), (-0.46, 0.46, -0.24, 0.29, 0, 0.03), bev=0.004), -16)
    d('brown', lambda q: K.sb(q, -0.462, 0.462, -0.245, -0.24, 0.0, 0.03) and K.sb(q, 0.459, 0.464, -0.2, 0.25, 0.1, 0.4))
    d('red', lambda q: K.sb(q, -0.36, 0.36, -0.262, -0.24, 0.39, 0.5, 0.004))
    txt(d, 'white', 'SAUNA', (0, -0.263, 0.445), -Y, 0.08, 0.012)
    d('wood', lambda q: K.sb(q, -0.4, 0.1, 0.05, 0.24, 0.1, 0.13, 0.006) and [q.cyl(V(0.22 + 0.05 * j, 0.1, 0.05), 0.016, 0.34, axis=Y, seg=5) for j in range(4)])
    d('fire', lambda q: [q.blob(V(0.22 + 0.05 * j, -0.08, 0.055), (0.024,) * 3, seg=7, rings=5) for j in range(4)])
    for x, tw in ((-0.27, 'towel_b'), (-0.05, 'towel')):
        shrew(d, (x, 0.12, 0.08), 0, 0.5, 'shut', arms=((-0.12, -0.13, 0.2), (0.12, -0.13, 0.2)), nod=10)
        d(tw, lambda q: q.lathe([(0.065, 0.2), (0.075, 0.15), (0.07, 0.1)], center=V(x, 0.12, 0), seg=12))  # noqa: B023
    # ----- clean towels: postage stamps
    p, d = sh('stamps', 'wood_b', -2.35, 0.65, (0.32, 0.19), H, lambda q: boxes(q, (-0.32, -0.28, -0.17, 0.17, 0, 0.5), (0.28, 0.32, -0.17, 0.17, 0, 0.5), (-0.3, 0.3, -0.17, 0.17, 0.05, 0.08), (-0.3, 0.3, -0.17, 0.17, 0.26, 0.29), (-0.32, 0.32, -0.17, 0.17, 0.47, 0.505), bev=0.006), 24)
    for j, m in enumerate(('towel', 'towel_b', 'towel_c', 'green', 'pink', 'towel')):
        d(m, lambda q: [q.box(V(-0.25 + 0.18 * (j % 3), -0.15, (0.08 if j < 3 else 0.29) + 0.035 * i), V(-0.11 + 0.18 * (j % 3), 0.12, (0.108 if j < 3 else 0.318) + 0.035 * i)) for i in range(4)])  # noqa: B023
    # ----- an attendant with a cotton bud, who has nothing to do
    p, d = sh('towelshrew', 'shrew', -1.2, 1.45, (0.17, 0.17), H, lambda q: q.cyl(V(0, 0, 0.01), 0.03, 0.02, seg=6), 20)
    F_ = shrew(d, (0, 0, 0), 0, 0.8, 'shut', arms=((-0.14, -0.12, 0.26), (0.12, -0.14, 0.3)))
    d('blue', lambda q: into(q, lambda s: s.lathe([(0.11, 0.07), (0.115, 0.1), (0.05, 0.11), (0.0, 0.11)], seg=14), F_))
    d('white', lambda q: q.lathe([(0.1, 0.27), (0.105, 0.16), (0.09, 0.08)], seg=12).blob(V(-0.115, -0.13, 0.03), (0.035, 0.035, 0.05), seg=8, rings=6).blob(V(-0.115, -0.13, 0.47), (0.03, 0.03, 0.045), seg=8, rings=6))
    hold(d, 'towel_b', (-0.115, -0.13, 0.04), (-0.115, -0.13, 0.45), 0.01)


# ===================================================================== the cellar =====================================================================
def cellar():
    for i, (a, b) in enumerate(((-CX + E, -E), (E, CX - E))):
        p = part('cellarfloor', 'stone_b', bx(a, b, CY0 + E, CY1 - E, 1.1, CZ, 0.4), bev=0.015)
        FLOOR['c', i] = p
        q = Shape()
        for j, y in enumerate(K.span(CY0 + 0.05, CY1 - 0.05, 7)[:-1]):
            for k in range(5):
                x = a + 0.05 + (k + 0.5 * (j % 2)) * 0.58
                x1 = min(x + 0.55, b - 0.04)
                if x1 - x > 0.1:
                    q.box(V(x, y + 0.02, CZ - 0.002), V(x1, y + 0.52, CZ + 0.004))
        decal(deco(p, 'stone', q))
        for u, w, mc in (((a + b) / 2, -1.35, 0), ((a + b) / 2 + 0.1, 0.35, 0.1)):
            scr(p, V(u, w, CZ), Z, not mc, mc)
    c = lambda *a, **k: indoors('c', *a, **k)  # noqa: E731
    T = ST - CZ - GAP - 0.008
    # ----- the soap of 1347, and more of it
    for i, (x, y, t) in enumerate(((-2.35, 1.6, 0), (-1.55, 1.65, 0), (1.57, 1.63, 0))):
        p, d = c('barrel', 'wood', x, y, (0.34, 0.34), T, lambda q: q.lathe([(0.26, 0.0), (0.33, 0.2), (0.345, 0.38), (0.33, 0.56), (0.27, 0.74), (0.24, 0.74), (0.24, 0.7), (0.0, 0.7)], seg=24), t, at=(0, 0, T))
        d('iron', lambda q: [K.torus(q, V(0, 0, z), r_, 0.014, seg=24) for z, r_ in ((0.1, 0.298), (0.26, 0.338), (0.5, 0.338), (0.66, 0.298))])
        d('wood_b', lambda q: q.cyl(V(0, 0, T / 2 + 0.35), 0.17, T - 0.7, seg=18))
        txt(d, ('blue', 'red', 'plum')[i], ('ZEEP', '1347', 'ZEEP')[i], (0, -0.347, 0.38), -Y, 0.15, 0.014)
    # ----- the night watch is on duty
    p, d = c('nightwatch', 'wood_b', 0.75, -0.45, (0.62, 0.24), 0.6, lambda q: boxes(q, (-0.6, 0.6, -0.2, 0.2, 0.14, 0.2), *[(x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0, 0.16) for x in (-0.5, 0.5) for y in (-0.14, 0.14)], bev=0.01), 12, at=(0.32, 0.0, 0.6))
    H_ = K.human(B, p, d.g @ Matrix.Translation(V(0.06, 0, 0.25)) @ Matrix.Rotation(PI / 2, 4, 'Z') @ Matrix.Rotation(-80 * D2R, 4, 'X'), 'navy', legs=None, hair='grey', arms=((-0.06, -0.14, 0.16), (0.07, -0.14, 0.14)))
    d('towel_c', lambda q: q.blob(V(0.3, 0, 0.28), (0.34, 0.2, 0.12), seg=16, rings=9))
    d('wood_b', lambda q: q.cyl(V(0.32, 0, 0.49), 0.14, 0.22, seg=14))
    d('black', lambda q: q.blob(V(0.66, 0, 0.33), (0.05, 0.12, 0.07), seg=9, rings=6))
    p, d = c('lantern', 'iron', -0.35, -0.85, (0.19, 0.19), 0.6, lambda q: boxes(q, (-0.15, 0.15, -0.15, 0.15, 0, 0.05), (-0.16, 0.16, -0.16, 0.16, 0.42, 0.47), *[(x - 0.014, x + 0.014, y - 0.014, y + 0.014, 0.04, 0.44) for x in (-0.12, 0.12) for y in (-0.12, 0.12)], bev=0.004).cyl(V(0, 0, 0.535), 0.13, 0.13, r2=0.12, seg=14), 18)
    d('lamp', lambda q: q.lathe([(0.04, 0.05), (0.045, 0.2), (0.02, 0.27), (0.0, 0.36)], seg=10))
    # ----- the drain: it isn't on any plan
    p, d = c('drain', 'copper', 1.35, 0.55, (0.2, 0.2), T, lambda q: q.cyl(V(0, 0, T / 2), 0.12, T, seg=20), 0)
    d('brass', lambda q: [K.torus(q, V(0, 0, z), 0.125, 0.026, seg=20) for z in (0.05, 0.4, 0.72)])
    d('paper', lambda q: q.box(V(-0.23, -0.155, 0.47), V(0.23, -0.14, 0.6), 0.003))
    txt(d, 'dark', 'WAARHEEN?', (0, -0.156, 0.535), -Y, 0.052, 0.012)
    d('water', lambda q: [q.blob(V(0.13, -0.05, 0.3 - 0.11 * j), (0.016, 0.016, 0.024), seg=7, rings=5) for j in range(3)] and q.cyl(V(0.12, -0.06, 0.005), 0.17, 0.008, seg=16))
    # ----- a mouse with a snorkel, for when it goes wrong
    p, d = pet('diver', 'mouse', V(2.25, 0.1, CZ + GAP), 20, 0.95, room('c', 2.0), arms=((-0.17, -0.1, 0.34), (0.15, -0.12, 0.26)))
    hd(d, 'towel_b', lambda q: q.box(V(-0.08, -0.115, -0.005), V(0.08, -0.08, 0.06), 0.012))
    hd(d, 'orange', lambda q: q.tube([V(0.03, -0.13, -0.05), V(0.12, -0.1, -0.03), V(0.13, -0.02, 0.16)], [0.014] * 3, seg=7))
    d('orange', lambda q: [q.box(V(e * 0.08 - 0.055, -0.2, 0.0), V(e * 0.08 + 0.055, 0.03, 0.028), 0.008) for e in (-1, 1)])
    # ----- jars of leeches, for the barber next door
    p, d = c('leeches', 'wood_b', -1.42, 0.35, (0.5, 0.2), T, lambda q: boxes(q, (-0.5, -0.45, -0.18, 0.18, 0, 0.72), (0.45, 0.5, -0.18, 0.18, 0, 0.72), (-0.47, 0.47, -0.18, 0.18, 0.06, 0.1), (-0.47, 0.47, -0.18, 0.18, 0.37, 0.41), (-0.5, 0.5, -0.18, 0.18, 0.68, 0.72), bev=0.008).cyl(V(0, 0, T / 2 + 0.36), 0.14, T - 0.72, seg=14), 8)
    for j, m in enumerate(('towel_b', 'towel', 'green', 'towel_c', 'plum', 'teal')):
        d(m, lambda q: q.lathe([(0.09, 0.0), (0.1, 0.12), (0.045, 0.18), (0.045, 0.22), (0.0, 0.22)], center=V(-0.29 + 0.29 * (j % 3), 0.0, 0.1 if j < 3 else 0.41), seg=12))  # noqa: B023
    d('wood', lambda q: [q.cyl(V(-0.29 + 0.29 * (j % 3), 0.0, (0.34 if j < 3 else 0.65)), 0.036, 0.05, seg=8) for j in range(6)])


# ===================================================================== the street =====================================================================
FREE = {('F', 0): ((-3.0, -3.15, 0),), ('F', 1): ((0.75, -3.15, 0), (-0.6, -3.2, 0.1)), ('F', 2): ((2.3, -3.2, 0),), ('B', 0): ((-0.45, 3.15, 0),), ('B', 1): ((4.35, 3.15, 0),), ('L', 0): ((-2.1, -0.1, 0),), ('L', 1): ((-2.15, 1.75, 0),),
        ('R', 0): ((2.8, -1.1, 0),), ('R', 1): ((2.75, 1.7, 0),)}


def pavement():
    hx0, hx1, hy0, hy1 = HX0 - 0.05, HX1 + 0.05, HY0 - 0.05, HY1 + 0.05
    slabs = {('F', 0): (-GX, -1.6, -GY, hy0), ('F', 1): (-1.6, 1.6, -GY, hy0), ('F', 2): (1.6, GX, -GY, hy0), ('B', 0): (-GX, 0.0, hy1, GY), ('B', 1): (0.0, GX, hy1, GY),
             ('L', 0): (-GX, hx0, hy0, 0.3), ('L', 1): (-GX, hx0, 0.3, hy1), ('R', 0): (hx1, GX, hy0, 0.3), ('R', 1): (hx1, GX, 0.3, hy1)}
    rr = random.Random(12)
    for key, (x0, x1, y0, y1) in slabs.items():
        a, b, c, d = x0 + E * (x0 > -GX), x1 - E * (x1 < GX), y0 + E * (y0 > -GY), y1 - E * (y1 < GY)
        p = part('street', 'street', bx(a, b, c, d, ST, SZ - 0.02, 0.4), bev=0.012)
        GROUND[x0, x1, y0, y1] = p
        free = FREE.get(key, ())
        # the cobbles: a low stone each, in rows that aren't quite straight; round a screw lies one big flagstone
        qs = [Shape(), Shape(), Shape()]
        row, y = 0, c + 0.015
        while y < d - 0.08:
            h = 0.212
            y2 = min(y + h, d - 0.012)
            x = a + 0.015 - (0.15 if row % 2 else 0.0)
            while x < b - 0.02:
                w = rr.uniform(0.25, 0.36)
                u0, u1 = max(x, a + 0.012), min(x + w, b - 0.012)
                x += w
                if u1 - u0 < 0.06 or any(abs((u0 + u1) / 2 - u) < 0.32 and abs((y + y2) / 2 - v) < 0.27 for u, v, _ in free):
                    continue
                q = rr.choices(qs, (0.6, 0.25, 0.15))[0]
                z = SZ + rr.uniform(-0.006, 0.006)
                g = 0.011
                vs = [V(u0 + g, y + g, SZ - 0.022), V(u1 - g, y + g, SZ - 0.022), V(u1 - g, y2 - g, SZ - 0.022), V(u0 + g, y2 - g, SZ - 0.022)]
                m = 0.018
                ts = [V(u0 + g + m, y + g + m, z), V(u1 - g - m, y + g + m, z), V(u1 - g - m, y2 - g - m, z), V(u0 + g + m, y2 - g - m, z)]
                lo, hi = [q.bm.verts.new(v) for v in vs], [q.bm.verts.new(v) for v in ts]
                q.bm.faces.new(hi).smooth = True
                for i in range(4):
                    q.bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i])).smooth = True
            y = y2
            row += 1
        for m, q in zip(('cobble', 'cobble_b', 'cobble_c'), qs):
            decal(deco(p, m, q))
        for u, v, mc in free:
            deco(p, 'stone', Shape().box(V(u - 0.24, v - 0.22, SZ - 0.03), V(u + 0.24, v + 0.22, SZ), 0.012))
            scr(p, V(u, v, SZ), Z, not mc, mc)


# ===================================================================== the house =====================================================================
def floors():
    """Every floor lies on the walls below it and sticks out over them, as they did then."""
    for f, m, (x0, x1, y0, y1), z0, z1 in (('h', 'stone', (HX0 - 0.05, HX1 + 0.05, HY0 - 0.05, HY1 + 0.05), ST, SZ), ('b', 'floor', (HX0 - 0.25, HX1 + 0.25, HY0 - 0.32, HY1 + 0.15), 3.606, F1), ('a', 'floor', (XC - 2.3, XC + 2.3, -1.77, 2.35), 5.006, F2)):
        for i, (a, b) in enumerate(((x0 + E, XC - E), (XC + E, x1 - E))):
            p = part({'h': 'hallfloor', 'b': 'bathfloor', 'a': 'atticfloor'}[f], m, bx(a, b, y0 + E, y1 - E, z0, z1, 0.35), bev=0.012)
            FLOOR[f, i] = p
            if f == 'h':
                q, w = Shape(), Shape()
                for j, y in enumerate(K.span(HY0 + 0.22, HY1 - 0.22, 6)[:-1]):
                    for k, x in enumerate(K.span(a + 0.2, b - 0.2, 3)[:-1]):
                        (q if (j + k) % 2 else w).box(V(x + 0.01, y + 0.01, SZ - 0.002), V(x + (b - a - 0.4) / 3 - 0.01, y + (HY1 - HY0 - 0.44) / 6 - 0.01, SZ + 0.004))
                decal(deco(p, 'terra', q))
                decal(deco(p, 'cream', w))
            else:
                R.planks(B, p, (a + 0.03, b - 0.03, y0 + 0.2, y1 - 0.2), z1, ('wood', 'wood_b'), w=0.24, seed=3 + i)
                # the beam ends that carry what sticks out
                q = Shape()
                for x in K.span(a + 0.12, b - 0.12, 5):
                    for y, s in ((y0, -1), (y1, 1)):
                        q.box(V(x - 0.06, y - 0.035 if s < 0 else y - 0.05, z0 + 0.03), V(x + 0.06, y + 0.05 if s < 0 else y + 0.035, z1 - 0.03))
                s = -1 if i == 0 else 1
                xe = a if i == 0 else b
                for y in K.span(y0 + 0.3, y1 - 0.3, 7):
                    q.box(V(min(xe, xe + s * 0.035) - (0.03 if s > 0 else 0), y - 0.06, z0 + 0.03), V(max(xe, xe + s * 0.035) + (0.03 if s < 0 else 0), y + 0.06, z1 - 0.03))
                deco(p, 'timber', q)
                t = Shape()
                for zz in (z0 + 0.004, z1 - 0.03):
                    t.box(V(a - 0.012 * (i == 0), y0 - 0.012, zz), V(b + 0.012 * (i == 1), y0 + 0.03, zz + 0.026)).box(V(a - 0.012 * (i == 0), y1 - 0.03, zz), V(b + 0.012 * (i == 1), y1 + 0.012, zz + 0.026))
                    t.box(V(min(xe, xe - s * 0.03) - 0.012 * (i == 0), y0, zz), V(max(xe, xe - s * 0.03) + 0.012 * (i == 1), y1, zz + 0.026))
                deco(p, 'timber_b', t)
            for u, w, mc in {'h': ((0.42, 1.74, 0) if i == 0 else (0.5, 0.94, 0), (0.5, -1.0, 0.1)), 'b': ((0.62, 1.75, 0), (0.62, -0.1, 0.1)), 'a': ((0.38, 1.75, 0), (0.35, -0.3, 0.1))}[f]:
                scr(p, V(x0 + u if i == 0 else x1 - u, w, z1), Z, not mc, mc)


def beams(p, fr, lines, m='timber', w=0.12, d=0.035):
    """The frame of a timber-framed wall: lines are (u0, v0, u1, v1[, width]) on its face, a little crooked by hand."""
    q = Shape()
    for ln in lines:
        u0, v0, u1, v1 = ln[:4]
        ww = ln[4] if len(ln) > 4 else w
        a, b = V(u0, v0, 0), V(u1, v1, 0)
        e = (b - a).normalized()
        n = V(-e.y, e.x, 0) * ww / 2
        q.prism([fr @ (a - n + V(0, 0, -0.01)), fr @ (b - n * 0.92 + V(0, 0, -0.01)), fr @ (b + n * 0.92 + V(0, 0, -0.01)), fr @ (a + n + V(0, 0, -0.01))], fr.to_3x3() @ (Z * (d + 0.01)), 0.008)
    return deco(p, m, q)


def shutters(p, fr, u, v, hw, hh, m='shutter', box=None, heart=True):
    """A pair of shutters beside a window, and a box of flowers under it."""
    q, h = Shape(), Shape()
    for s in (-1, 1):
        a, b = sorted((u + s * (hw + 0.035), u + s * (hw + 0.035 + hw * 0.92)))
        q.box(V(a, v - 0.02, 0.0), V(b, v + hh + 0.02, 0.035), 0.008, fr)
        if heart:
            K.heart(h, fr @ Matrix.Translation(V((a + b) / 2, v + hh * 0.68, 0.034)), 0.045, 0.008)
        h.box(V(a + 0.02, v + 0.05, 0.034), V(b - 0.02, v + 0.075, 0.042), 0, fr).box(V(a + 0.02, v + hh * 0.4, 0.034), V(b - 0.02, v + hh * 0.4 + 0.025, 0.042), 0, fr)
    deco(p, m, q)
    decal(deco(p, 'trim', h))
    if box:
        rr = random.Random(int(u * 100) + 7)
        deco(p, 'timber_b', Shape().box(V(u - hw - 0.04, v - 0.15, 0.02), V(u + hw + 0.04, v - 0.03, 0.16), 0.01, fr))
        g, f = Shape(), Shape()
        for _ in range(int(hw * 30)):
            c = fr @ V(u + rr.uniform(-hw, hw), v - 0.02 + rr.uniform(-0.02, 0.05), 0.09 + rr.uniform(-0.05, 0.08))
            g.blob(c, (0.06, 0.055, 0.05), seg=6, rings=4)
            if rr.random() < 0.6:
                f.blob(c + V(0, 0, 0.045) + fr.to_3x3() @ V(0, 0, 0.02), (0.035, 0.035, 0.028), seg=6, rings=4)
        deco(p, 'leaf_c', g)
        deco(p, box, f)


def stonework(p, fr, w, h, ops, seed):
    """Loose stones in the wall of the ground floor, round its door and windows."""
    n = fr.to_3x3() @ Z
    o = fr @ V(-w / 2, 0, 0.0)

    def skip(a, z):
        return any(abs(a - w / 2 - u) < hw + 0.16 and s - 0.12 < z - fr.translation.z < s + hh + 0.1 for u, s, hw, hh, _ in ops)
    R.masonry(B, p, V(o.x, o.y, 0), fr.to_3x3() @ X, w, n, fr.translation.z + 0.02, fr.translation.z + h - 0.02, 0.3, 0.16, ('stone_b', 'trim'), 'mortar', 0.4, skip, 0.012, seed)


def hall_walls():
    h, t, z = 3.6 - SZ - 0.006, 0.18, SZ + 0.006
    W = lambda name, o, n, w, ops, **k: wall(name, 'stone', o, n, w, h, t, ops, inner='inside', **k)  # noqa: E731
    top = lambda p, x, y: anchor(p, V(x, y, 3.6), Z, 0.1)  # noqa: E731
    # the front: the door stands open, with a mat of wet footprints
    a, b = HX0, XC - E
    ops = [(-0.12, 0.0, 0.3, 0.98, 'hole'), (0.68, 0.45, 0.17, 0.45, 'w2x2')]
    p, fr = W('frontwall', ((a + b) / 2, HY0, z), -Y, b - a, ops)
    WALL['f', 0] = p
    stonework(p, fr, b - a, h, ops, 1)
    deco(p, 'timber', into(Shape(), lambda q: boxes(q, (-0.49, -0.42, 0, 1.06, 0.0, 0.05), (0.18, 0.25, 0, 1.06, 0.0, 0.05), (-0.52, 0.28, 0.97, 1.09, 0.0, 0.07), bev=0.01), fr))
    g = fr @ Matrix.Translation(V(-0.42, 0, 0.0)) @ Matrix.Rotation(-112 * D2R, 4, 'Y')
    deco(p, 'shutter', into(Shape(), lambda q: q.box(V(0.0, 0.015, 0.0), V(0.58, 0.95, 0.05), 0.012), g))
    deco(p, 'iron', into(Shape(), lambda q: [q.box(V(0.02, v, 0.05), V(0.44, v + 0.05, 0.062), 0.0) for v in (0.18, 0.72)] and [q.box(V(0.02, v, -0.012), V(0.44, v + 0.05, 0.0), 0.0) for v in (0.18, 0.72)] and K.torus(q, V(0.49, 0.47, 0.07), 0.045, 0.011, seg=12), g))
    words(p, 'cream', 'DE OOIEVAAR', fr @ V(-0.12, 1.03, 0.071), -Y, 0.066)
    for u, v, mc in ((-0.76, 0.35, 0), (0.5, 1.12, 0.1)):
        scr(p, fr @ V(u, v, 0), -Y, not mc, mc)
    top(p, -0.6, HY0 + t / 2)
    a, b = XC + E, HX1
    ops = [(0.0, 0.42, 0.42, 0.55, 'w3x2')]
    p, fr = W('frontwall', ((a + b) / 2, HY0, z), -Y, b - a, ops)
    WALL['f', 1] = p
    stonework(p, fr, b - a, h, ops, 2)
    shutters(p, fr, 0, 0.42, 0.42, 0.55, box='bloom')
    for u, v, mc in ((-0.84, 1.1, 0), (0.86, 0.2, 0.1)):
        scr(p, fr @ V(u, v, 0), -Y, not mc, mc)
    top(p, 1.4, HY0 + t / 2)
    # the back: a door for who has had enough
    for i, (a, b, ops) in enumerate(((HX0, XC - E, [(0.35, 0.0, 0.29, 0.95, 'door')]), (XC + E, HX1, [(0.0, 0.45, 0.32, 0.5, 'w2x2')]))):
        p, fr = W('backwall', ((a + b) / 2, HY1, z), Y, b - a, ops)
        WALL['b', i] = p
        stonework(p, fr, b - a, h, ops, 3 + i)
        if i:
            shutters(p, fr, 0, 0.45, 0.32, 0.5)
        for u, v, mc in ((-0.72, 0.4, 0), (0.82, 1.12, 0.1)):
            scr(p, fr @ V(u, v, 0), Y, not mc, mc)
        top(p, (a + b) / 2 - 0.3, HY1 - t / 2)
    L = HY1 - HY0 - 2 * t - 0.01
    for s in (-1, 1):
        ops = [(-0.75, 0.45, 0.3, 0.5, 'w2x2'), (0.75, 0.45, 0.3, 0.5, 'w2x2')] if s > 0 else [(-0.95, 0.45, 0.28, 0.5, 'w2x2')]
        p, fr = W('sidewall', (HX1 if s > 0 else HX0, (HY0 + HY1) / 2, z), X * s, L, ops)
        WALL['s', s] = p
        stonework(p, fr, L, h, ops, 6 + s)
        for u, v, hw, hh, _ in ops:
            shutters(p, fr, u, v, hw, hh, box='bloom' if s > 0 and u < 0 else None)
        for u, v, mc in ((0.0, 0.62, 0), (1.42, 1.12, 0.1)):
            scr(p, fr @ V(u, v, 0), X * s, not mc, mc)
        top(p, HX1 - t / 2 if s > 0 else HX0 + t / 2, 0.8)
        # hooks inside, with what everybody has left there
        g = fr @ Matrix.Translation(V(0, 0, -t - 0.006)) @ Matrix.Rotation(PI, 4, 'Y')
        us_ = (-0.95, -0.7, -0.45, -0.2) if s < 0 else (-0.2, 0.0, 0.2)
        deco(p, 'wood_b', into(Shape(), lambda q: q.box(V(us_[0] - 0.1, 0.94, 0), V(us_[-1] + 0.1, 1.0, 0.03), 0.006), g))  # noqa: B023
        for i, u in enumerate(us_):
            deco(p, ('navy', 'towel_c', 'green', 'plum')[(i + (s > 0)) % 4], into(Shape(), lambda q: K.blend(q, [(V(u, 0.86, 0.05), (0.05, 0.09, 0.035)), (V(u, 0.68, 0.05), (0.085, 0.16, 0.035))], 0.03), g))  # noqa: B023


def bath_walls():
    z, h, t = F1 + 0.006, 5.0 - F1 - 0.006, 0.16
    x0, x1, y0, y1 = HX0 - 0.1, HX1 + 0.1, HY0 - 0.15, HY1 + 0.05
    W = lambda name, o, n, w, ops: wall(name, 'plaster', o, n, w, h, t, ops, inner='inside')  # noqa: E731
    top = lambda p, x, y: anchor(p, V(x, y, 5.0), Z, 0.1)  # noqa: E731
    # ----- the front: a wide bay without a shutter, so that everybody can see what's keeping them
    a, b = -0.86, 1.46
    for i, (c, d) in enumerate(((x0, a - E), (b + E, x1))):
        w = d - c
        ops = [(0.0, 0.4, 0.19, 0.5, 'w1x2')]
        p, fr = W('bathfront', ((c + d) / 2, y0, z), -Y, w, ops)
        WALL['bf', i] = p
        beams(p, fr, [(-w / 2 + 0.06, 0, -w / 2 + 0.06, h), (w / 2 - 0.06, 0, w / 2 - 0.06, h), (-w / 2, h - 0.06, w / 2, h - 0.05), (-w / 2, 0.06, w / 2, 0.055), (-w / 2, 0.3, w / 2, 0.31, 0.07), (-w / 2 + 0.1, 0.1, -0.05, 0.27, 0.07), (w / 2 - 0.1, 0.1, 0.05, 0.27, 0.07)])
        scr(p, fr @ V(0.33 if i else -0.33, 0.97, 0), -Y, True)
        top(p, (c + d) / 2, y0 + t / 2)
    p, fr = W('bay', ((a + b) / 2, y0, z), -Y, b - a, [(0, 0.4, 1.0, 0.68, 'hole')])
    WALL['bay'] = p
    w = b - a
    beams(p, fr, [(-w / 2 + 0.06, 0, -w / 2 + 0.06, h), (w / 2 - 0.06, 0, w / 2 - 0.06, h), (-w / 2, h - 0.06, w / 2, h - 0.06), (-w / 2, 0.06, w / 2, 0.06), (-0.4, 0.1, -0.4, 0.36, 0.08), (0.4, 0.1, 0.4, 0.36, 0.08), (-1.0, 0.1, -0.46, 0.34, 0.07), (1.0, 0.1, 0.46, 0.34, 0.07)])
    deco(p, 'timber_b', into(Shape(), lambda q: q.box(V(-1.06, 0.34, -0.1), V(1.06, 0.405, 0.12), 0.012), fr))
    for u, mc in ((-0.88, 0), (-0.22, 0.1)):
        scr(p, fr @ V(u, 0.21, 0), -Y, not mc, mc)
    top(p, 0.8, y0 + t / 2)
    # ----- the sides and the back
    L = y1 - y0 - 2 * t - 0.01
    for s in (-1, 1):
        ops = [(-0.85, 0.4, 0.27, 0.52, 'w2x2'), (0.85, 0.4, 0.27, 0.52, 'w2x2')] if s > 0 else [(-0.6, 0.4, 0.27, 0.52, 'w2x2')]
        p, fr = W('bathside', (x1 if s > 0 else x0, (y0 + y1) / 2, z), X * s, L, ops)
        WALL['bs', s] = p
        posts = (-L / 2 + 0.06, -0.02, L / 2 - 0.06)
        beams(p, fr, [(u, 0, u + 0.02, h) for u in posts] + [(-L / 2, h - 0.06, L / 2, h - 0.055), (-L / 2, 0.06, L / 2, 0.06), (-L / 2, 0.31, L / 2, 0.3, 0.07), (-1.6, 0.36, -1.24, 1.08, 0.09), (1.62, 0.36, 1.26, 1.08, 0.09), (-0.08, 0.36, -0.28 if s > 0 else 0.6, 1.08, 0.09), (0.06, 0.36, 0.44, 1.08, 0.09)] if s > 0 else
              [(u, 0, u + 0.02, h) for u in posts] + [(-L / 2, h - 0.06, L / 2, h - 0.055), (-L / 2, 0.06, L / 2, 0.06), (-L / 2, 0.31, L / 2, 0.3, 0.07), (-1.6, 0.36, -1.02, 1.08, 0.09), (0.1, 0.36, 0.8, 1.08, 0.09)])
        for u, v, hw, hh, _ in ops:
            shutters(p, fr, u, v, hw, hh, box='bloom' if u * s > 0 else None)
        for u, v, mc in ((0.22, 0.98 if s > 0 else 0.18, 0), (-1.36, 0.18, 0.1)):
            scr(p, fr @ V(u, v, 0), X * s, not mc, mc)
        top(p, x1 - t / 2 if s > 0 else x0 + t / 2, 0.7)
    for i, (c, d) in enumerate(((x0, XC - E), (XC + E, x1))):
        w = d - c
        ops = [(0.0, 0.4, 0.3, 0.52, 'w2x2')]
        p, fr = W('bathback', ((c + d) / 2, y1, z), Y, w, ops)
        WALL['bb', i] = p
        beams(p, fr, [(-w / 2 + 0.06, 0, -w / 2 + 0.06, h), (w / 2 - 0.06, 0, w / 2 - 0.07, h), (-w / 2, h - 0.06, w / 2, h - 0.06), (-w / 2, 0.06, w / 2, 0.06), (-w / 2, 0.31, w / 2, 0.31, 0.07), (-w / 2 + 0.1, 1.08, -0.68, 0.36, 0.09), (w / 2 - 0.1, 1.08, 0.7, 0.36, 0.09)])
        shutters(p, fr, 0, 0.4, 0.3, 0.52, box=None if i else 'bloom')
        for u, v, mc in ((-0.78, 0.18, 0), (0.78, 0.18, 0.1)):
            scr(p, fr @ V(u, v, 0), Y, not mc, mc)
        top(p, (c + d) / 2, y1 - t / 2)


def gables():
    z, t = F2 + 0.006, 0.16
    w = 4.36
    he = RU - SL * (w / 2) - z - 0.012
    rise = [(-w / 2, 0), (0, SL * w / 2), (w / 2, 0)]
    for k, (y, n) in enumerate(((-1.68, -Y), (2.25, Y))):
        ops = [(0.0, 0.62, 0.34, 0.66, 'w2x3')] if k == 0 else [(-0.55, 0.42, 0.25, 0.55, 'w2x2'), (0.55, 0.42, 0.25, 0.55, 'w2x2')]
        p, fr = wall('gable', 'plaster', (XC, y, z), n, w, he, t, ops, rise=rise, inner='inside')
        WALL['g', k] = p
        T = he + SL * w / 2
        sl = lambda u: he + SL * (w / 2 - abs(u))  # noqa: E731
        bars = [(-w / 2 + 0.05, 0.06, w / 2 - 0.05, 0.06), (-w / 2 + 0.12, sl(w / 2 - 0.12) - 0.06, 0, T - 0.09, 0.13), (w / 2 - 0.12, sl(w / 2 - 0.12) - 0.06, 0, T - 0.09, 0.13), (-1.08, 1.33, 1.08, 1.34)]
        bars += [(-0.42, 0.1, -0.42, 1.3), (0.42, 0.1, 0.42, 1.3), (-1.12, 0.1, -1.1, 1.3), (1.1, 0.1, 1.12, 1.3), (0, 1.38, 0.01, T - 0.16)] if k == 0 else [(-0.9, 0.1, -0.9, 1.3), (0.9, 0.1, 0.9, 1.3), (0, 0.1, 0, T - 0.16)]
        bars += [(-1.06, 0.14, -0.48, 1.26, 0.09), (1.06, 0.14, 0.48, 1.26, 0.09), (-1.75, 0.14, -1.16, 0.75, 0.09), (1.75, 0.14, 1.16, 0.75, 0.09), (-0.62, 1.4, -0.08, 1.95, 0.08), (0.62, 1.4, 0.08, 1.95, 0.08)] if k == 0 else [(-1.75, 0.14, -0.96, 0.95, 0.09), (1.75, 0.14, 0.96, 0.95, 0.09), (-0.62, 1.4, -0.08, 1.95, 0.08), (0.62, 1.4, 0.08, 1.95, 0.08)]
        beams(p, fr, bars)
        for u, v, hw, hh, _ in ops:
            shutters(p, fr, u, v, hw, hh, box='bloom' if k == 0 else None) if k == 0 else None
        for u, v, mc in ((-1.4, 0.62, 0), (0.28, 1.62, 0)) if k == 0 else ((-0.3, 1.62, 0), (0.0, 0.22, 0.1)):
            scr(p, fr @ V(u, v, 0), n, not mc, mc)
        if k == 0:       # the sign: the house, the day, and how often
            q, d = plaque(p, 'signboard', 'white', V(XC, y - 0.036, z + 0.31), -Y, 2.5, 0.42, 0.14, lambda s: s.box(V(-1.25, -0.21, 0), V(1.25, 0.21, 0.14), 0.012), screws=((-1.1, 0.0), (1.1, 0.0)), at=(0.9, 0.0))
            d('timber_b', lambda s: boxes(s, (-1.28, 1.28, 0.19, 0.235, -0.0, 0.165), (-1.28, 1.28, -0.235, -0.19, 0.0, 0.165), bev=0.008))
            deco(p, 'timber_b', Shape().cyl(V(XC + 0.9, y - 0.015, z + 0.31), 0.13, 0.042, axis=Y, seg=14))
            d('shutter', lambda s: K.letters(s, 'BADHUIS', Matrix.Translation(V(0, 0.035, 0.14)), 0.2, 0.014, 0.006, 1.08, curve=3), True)
            d('red', lambda s: K.letters(s, 'ÉÉN KEER PER JAAR', Matrix.Translation(V(0, -0.125, 0.14)), 0.086, 0.012, 0.003, 1.05, curve=1), True)


def slope(s):
    """The frame of one side of the roof: x along the ridge, y up the slope, z out of it; its origin is the ridge, at y = 0 in the world."""
    u, n = V(-s * math.cos(RA), 0, math.sin(RA)), V(s * math.sin(RA), 0, math.cos(RA))
    return K.frame(V(XC, 0, RU), u.cross(n), u, n)


def rooftop(x, lift=0.0):
    """How high the tiles are at x."""
    return RU + (0.28 + lift) / math.cos(RA) - SL * abs(x - XC)


def roof():
    L = EH / math.cos(RA)
    for s in (-1, 1):
        fr = slope(s)
        span_ = lambda a, b: (a, b) if s > 0 else (-b, -a)  # noqa: E731,B023
        for i, (a, b) in enumerate(((RY0 + 0.06, 0.2 - E), (0.2 + E, RY1 - 0.06))):
            u0, u1 = span_(a, b)
            p, d = up('roofboards', 'wood_b', [(u0, u1, -L + 0.05, -0.01, 0.006, 0.12)], None, fr=fr)
            ROOF['b', s, i] = p
            d('timber', lambda q: [q.box(V(u, -L + 0.0, -0.07), V(u + 0.09, -0.12, 0.004), 0) for u in K.span(u0 + 0.1, u1 - 0.2, 3)])  # noqa: B023
            ue = (u0, -1) if (i == 0) == (s > 0) else (u1, 1)
            d('timber', lambda q: q.box(V(min(ue[0], ue[0] + 0.05 * ue[1]), -L + 0.02, -0.16), V(max(ue[0], ue[0] + 0.05 * ue[1]), -0.03, 0.12), 0.012))  # noqa: B023
        rows = K.span(-L, -0.02, 3)
        for j, (v0, v1) in enumerate(zip(rows, rows[1:])):
            for i, (y0, y1) in enumerate(((RY0, 0.2 - E), (0.2 + E, RY1))):
                u0, u1 = span_(y0, y1)
                a, b = v0 + 0.004, v1 - 0.004
                p, d = up('tiles', 'roof_c', [(u0, u1, a, b, 0.122, 0.28)], lambda q: K.sb(q, u0, u1, a, b, 0.122, 0.27), fr=fr)  # noqa: B023
                ROOF['t', s, j, i] = p
                qs = [Shape(), Shape(), Shape()]
                n = fr.to_3x3() @ Z
                um = (u0 + u1) / 2
                K.slates(qs, lambda u, v: (fr @ V(u + um, v, 0.268), n), lambda v: (u1 - u0) / 2 - 0.004, a - 0.03, b, 0.31, 0.232, 0.012, 0.022, (0.55, 0.28, 0.17), random.Random(j * 7 + s + 40 * i), None, 0.5, 0.03)  # noqa: B023
                for m, q in zip(('roof', 'roof_b', 'roof_c'), qs):
                    deco(p, m, q)
                sp = (((-1.75, 0), (-0.2, 0.1)), ((2.2, 0), (0.6, 0.1))), (((-1.85, 0), (-0.25, 0.1)), ((2.25, 0), (0.45 if s > 0 else 1.6, 0.1))), (((-1.6, 0), (-0.3, 0.1)), ((2.2, 0), (0.55, 0.1)))
                for yy, mc in sp[j][i]:
                    scr(p, fr @ V(yy * s, (a + b) / 2, 0.28), n, not mc, mc)
            if j != 1:
                for i, yy in enumerate((-1.1, 1.2)):
                    anchor(ROOF['b', s, i], fr @ V(yy * s, (a + b) / 2 + 0.07 * (j == 0), 0.12), n, 0.1 * (j == 2))
    # ----- the ridge, in two halves
    k = 0.012
    for i, (a, b) in enumerate(((RY0 - 0.03, 0.2 - E), (0.2 + E, RY1 + 0.03))):
        w = 0.46
        zu, zo = rooftop(XC, 0.002), rooftop(XC, 0.18)
        pts = [(-w, zu - SL * w), (0, zu), (w, zu - SL * w), (w, zo - SL * w), (0.07, zo - SL * 0.07), (-0.07, zo - SL * 0.07), (-w, zo - SL * w)]
        f = Fine()
        f.px.prism([V(XC + x, a, z) for x, z in pts], Y * (b - a))
        f.look(lambda q: [q.prism([V(XC + x, y0, z + 0.012 * (j % 2)) for x, z in pts], Y * (y1 - y0 - 0.012), 0.012) for j, (y0, y1) in enumerate(zip(K.span(a, b, 6), K.span(a, b, 6)[1:]))])  # noqa: B023
        p = part('ridge', 'roof_b', f)
        ROOF['r', i] = p
        n = slope(1).to_3x3() @ Z
        for s in (-1, 1):
            n = slope(s).to_3x3() @ Z
            y = a + (0.32 if s > 0 else 1.3)
            scr(p, V(XC + s * 0.24, y, rooftop(XC + 0.24, 0.18)), n, s > 0, 0.0 if s > 0 else 0.1)
            anchor(ROOF['t', s, 2, i], V(XC + s * 0.225, (a + b) / 2, rooftop(XC + 0.225)), n, 0.0 if i == 0 else 0.1)
    # ----- a dormer on each side; on the right somebody looks whether it's safe to come down
    for s, y, who in ((1, -0.95, True), (-1, 0.75, False)):
        X_ = lambda u: XC + s * u  # noqa: E731,B023
        u1, zt = 1.75, rooftop(XC + 1.75) + 0.95
        u0 = (RU + 0.292 / math.cos(RA) - zt) / SL + 0.02
        f = Fine()
        prof = [(u0, rooftop(XC + u0, 0.002)), (u1, rooftop(XC + u1, 0.002)), (u1, zt), (u0, zt)]
        f.px.prism([V(X_(u), y - 0.42, z) for u, z in prof], Y * 0.84)
        f.look(lambda q: q.prism([V(X_(u), y - 0.38, z) for u, z in prof[:2] + [(u1, zt - 0.1), (u0, zt - 0.1)]], Y * 0.76))  # noqa: B023
        p = part('dormer', 'plaster', f)
        PARTS['dormer', s] = p
        d = lambda m, fn, p=p: deco(p, m, fn(Shape()))  # noqa: E731
        g = facing(V(X_(u1), y, rooftop(XC + u1, 0.002)), X * s)
        dd = lambda m, fn, p=p, g=g: deco(p, m, into(Shape(), fn, g))  # noqa: E731
        dd('timber', lambda q: boxes(q, (-0.4, -0.31, 0, 0.88, -0.02, 0.03), (0.31, 0.4, 0, 0.88, -0.02, 0.03), (-0.4, 0.4, 0.0, 0.09, -0.02, 0.05), (-0.42, 0.42, 0.79, 0.88, -0.02, 0.04), bev=0.008))
        dd('coal' if who else 'glass', lambda q: q.box(V(-0.3, 0.1, 0.0), V(0.3, 0.78, 0.012)))  # noqa: B023
        if who:
            dd('skin', lambda q: q.blob(V(0.02, 0.24, 0.05), (0.13, 0.13, 0.1), seg=14, rings=9).blob(V(0.02, 0.22, 0.15), (0.025,) * 3, seg=7, rings=5) and [q.blob(V(0.02 + e * 0.19, 0.115, 0.06), (0.05, 0.035, 0.04), seg=8, rings=5) for e in (-1, 1)])
            dd('ginger', lambda q: q.blob(V(0.02, 0.31, 0.03), (0.145, 0.1, 0.1), seg=12, rings=7) and [q.blob(V(0.02 + 0.05 * j, 0.41 + 0.01 * (j % 2), 0.04), (0.02, 0.05, 0.02), seg=6, rings=4) for j in (-1, 0, 1)])
            dd('black', lambda q: [q.blob(V(0.02 + e * 0.045, 0.265, 0.143), (0.014, 0.018, 0.01), seg=7, rings=5) for e in (-1, 1)])
            dd('trim', lambda q: boxes(q, (-0.3, -0.27, 0.1, 0.78, 0.0, 0.03), (0.27, 0.3, 0.1, 0.78, 0.0, 0.03)))
        else:
            dd('trim', lambda q: boxes(q, (-0.3, -0.26, 0.1, 0.78, 0.0, 0.03), (0.26, 0.3, 0.1, 0.78, 0.0, 0.03), (-0.015, 0.015, 0.1, 0.78, 0.0, 0.03), (-0.3, 0.3, 0.42, 0.45, 0.0, 0.03)))
        # its own little roof
        f2 = lambda q: [q.prism([V(X_(u0 - 0.35), y, zt + 0.32), V(X_(u1 + 0.14), y, zt + 0.32), V(X_(u1 + 0.14), y + e * 0.52, zt - 0.12), V(X_(u0 + 0.1), y + e * 0.52, zt - 0.12)], V(0, e * 0.03, 0.07), 0.01) for e in (-1, 1)]  # noqa: E731,B023
        d('roof', lambda q: (f2(q), q)[1])
        d('plaster', lambda q: q.prism([V(X_(u1 - 0.02), y - 0.4, zt - 0.1), V(X_(u1 - 0.02), y + 0.4, zt - 0.1), V(X_(u1 - 0.02), y, zt + 0.27)], X * s * 0.03))  # noqa: B023
        nz = zt - 0.0
        scr(p, V(X_(u1), y + 0.0, rooftop(XC + u1, 0.002) + (0.6 if not who else 0.62)), X * s, True)
        nn = slope(s).to_3x3() @ Z
        anchor(ROOF['t', s, 1, int(y > 0.2)], V(X_(1.3), y, rooftop(XC + 1.3)), nn, 0.1)


def chimney():
    """The stack, and the stork, who doesn't wait for anybody."""
    x0, x1, y0, y1 = 1.05, 1.6, 0.85, 1.4
    zt = 8.42
    f = Fine()
    prof = [(x0, rooftop(x0, 0.002)), (x1, rooftop(x1, 0.002)), (x1, zt), (x0, zt)]
    f.px.prism([V(x, y0, z) for x, z in prof], Y * (y1 - y0))
    f.look(lambda q: q.prism([V(x, y0 + 0.01, z) for x, z in prof], Y * (y1 - y0 - 0.02)))
    p = part('chimney', 'brick_b', f)
    lo = rooftop(x1) - 0.05
    for o, ex, n, ln, s in ((V(x0, y0 + 0.01, 0), X, -Y, x1 - x0, 1), (V(x1, y1 - 0.01, 0), -X, Y, x1 - x0, 2), (V(x0, y1, 0), -Y, -X, y1 - y0, 3), (V(x1, y0, 0), Y, X, y1 - y0, 4)):
        R.masonry(B, p, o, ex, ln, n, lo, zt, 0.19, 0.09, ('brick', 'brick_b'), 'mortar', 0.55, None, 0.01, s)
    scr(p, V(x1, (y0 + y1) / 2, 7.95), X, True)
    scr(p, V((x0 + x1) / 2, y0 + 0.0, 7.95), -Y, False, 0.1)
    anchor(ROOF['t', 1, 1, 1], V(1.32, 1.12, rooftop(1.32)), slope(1).to_3x3() @ Z, 0.1)
    c = V((x0 + x1) / 2, (y0 + y1) / 2, zt + GAP)
    s, d = on(p, 'chimneycap', 'stone', c, (0.38, 0.38), 0.16, lambda q: q.box(V(-0.38, -0.38, 0), V(0.38, 0.38, 0.16), 0.02), 0, at=False)
    n, d = on(s, 'nesttub', 'wood', c + Z * (0.16 + GAP), (0.32, 0.32), 0.3, lambda q: q.lathe([(0.24, 0.0), (0.3, 0.24), (0.315, 0.245), (0.315, 0.27), (0.27, 0.27), (0.25, 0.16)], seg=22), 0, at=False)
    d('bark', lambda q: [q.cyl(V(0.3 * math.cos(a), 0.3 * math.sin(a), 0.05 + 0.04 * (j % 3)), 0.011, 0.3, axis=V(-math.sin(a), math.cos(a), 0.25 * (-1) ** j), seg=4, smooth=False) for j, a in enumerate(K.span(0, 2 * PI, 26))])
    d('foam', lambda q: suds(q, (0, 0, 0.26), (0.29, 0.29, 0.1), 18, 0.55, 5))
    p, d = on(n, 'stork', 'white', c + Z * (0.16 + 0.3 + 2 * GAP), (0.18, 0.2), 0.62, lambda q: K.blend(q, [(V(0, 0.05, 0.12), (0.12, 0.19, 0.11)), (V(0, -0.09, 0.25), (0.055, 0.06, 0.09)), (V(0, -0.12, 0.38), (0.038, 0.04, 0.1)), (V(0, -0.14, 0.51), (0.066, 0.07, 0.062))], 0.034), -34, at=(0, 0.12, 0.24), n=(0, 0.2, 1))
    d('black', lambda q: q.blob(V(0, 0.24, 0.13), (0.08, 0.13, 0.05), seg=12, rings=7) and [q.blob(V(e * 0.046, -0.19, 0.53), (0.011,) * 3, seg=6, rings=4) for e in (-1, 1)])
    d('red', lambda q: q.cyl(V(0, -0.33, 0.49), 0.028, 0.28, axis=V(0, -1, -0.12), r2=0.004, seg=8))
    d('towel_b', lambda q: q.blob(V(0, -0.125, 0.56), (0.08, 0.08, 0.06), seg=12, rings=7) and K.torus(q, V(0, -0.13, 0.535), 0.074, 0.012, seg=14))
    PARTS['cap'] = s


# ===================================================================== inside =====================================================================
def bathroom():
    # ----- the knight. Three hours, and the book has two more chapters
    x, y = 0.3, -1.05
    p, d = indoors('b', 'bathtub', 'wood', x, y, (0.86, 0.42), 0.5, lambda q: into(q, lambda s: s.lathe([(0.36, 0.0), (0.4, 0.38), (0.425, 0.39), (0.425, 0.44), (0.36, 0.44), (0.34, 0.3)], seg=30), Matrix.Diagonal((2.0, 1.0, 1.0, 1.0))), 0, at=False)
    d('copper', lambda q: [into(q, lambda s: K.torus(s, V(0, 0, z), r_, 0.014, seg=30), Matrix.Diagonal((2.0, 1.0, 1.0, 1.0))) for z, r_ in ((0.1, 0.375), (0.3, 0.398))])  # noqa: B023
    d('foam', lambda q: suds(q, (0, 0, 0.41), (0.8, 0.38, 0.12), 46, 0.8, 8))
    tub = p
    p, d = on(tub, 'knight', 'steel', V(x - 0.16, y, F1 + 0.5 + 2 * GAP), (0.22, 0.2), 0.46, lambda q: q.lathe([(0.095, 0.17), (0.105, 0.24), (0.105, 0.33), (0.08, 0.41), (0.02, 0.43)], seg=16).lathe([(0.12, 0.13), (0.1, 0.18), (0.09, 0.2)], seg=16), 0, at=(0, 0.02, 0.46))
    K.human(B, p, d.g @ Matrix.Translation(V(0, 0.02, -0.16)) @ Matrix.Scale(0.98, 4), 'skin', legs=None, hair=None, arms=((-0.1, -0.2, 0.27), (0.1, -0.2, 0.27)))
    d('black', lambda q: q.box(V(-0.07, -0.108, 0.255), V(0.07, -0.09, 0.275)) and [q.box(V(-0.04 + 0.022 * j, -0.108, 0.19), V(-0.03 + 0.022 * j, -0.09, 0.235)) for j in range(4)])
    d('red', lambda q: tb(q, [(0, 0.02, 0.42), (0, 0.07, 0.5), (0, 0.16, 0.47), (0, 0.2, 0.36)], [0.03, 0.045, 0.04, 0.012], 4, 8))
    d('navy', lambda q: q.prism([V(-0.13, -0.29, 0.05), V(0, -0.255, 0.05), V(0.13, -0.29, 0.05), V(0.13, -0.3, 0.05), V(0, -0.268, 0.05), V(-0.13, -0.3, 0.05)], V(0, -0.05, 0.19)))
    d('paper', lambda q: q.prism([V(-0.12, -0.28, 0.06), V(0, -0.248, 0.06), V(0.12, -0.28, 0.06)], V(0, -0.046, 0.175)))
    p, d = on(tub, 'rubberduck', 'duck', V(x + 0.52, y - 0.02, F1 + 0.5 + 2 * GAP), (0.19, 0.17), 0.36, lambda q: q.blob(V(0, 0, 0.05), (0.05,) * 3, seg=8, rings=5), -60, at=(0, 0.02, 0.36))
    quack(d, (0, 0, -0.04), 1.1)
    # ----- what comes out of the window
    zf, yf = F1 + 0.42, HY0 - 0.15 - 0.16
    f = Fine()
    f.px.box(V(0.42, yf - 0.24, F1 + 0.03), V(1.32, HY0 - 0.15 - GAP, zf + 0.12), 0)
    f.px.box(V(0.45, yf - 0.23, zf - 0.72), V(1.29, yf - 0.06, F1 + 0.08), 0)

    def spill(q):
        rr = random.Random(9)
        for _ in range(64):
            v = rr.random()
            a = rr.uniform(0.09, 0.19) * (1.0 - 0.25 * v)
            q.blob(V(0.87 + rr.uniform(-0.45, 0.45) * (1 - 0.45 * v), yf - 0.06 - rr.uniform(0, 0.1), zf + 0.1 - 0.8 * v), (a, a * 0.85, a), seg=9, rings=6)
        q.blob(V(0.87, yf - 0.02, zf - 0.1), (0.42, 0.14, 0.24), seg=14, rings=8)
    f.look(spill)
    p = part('foam', 'foam', f)
    quack(lambda m, fn: deco(p, m, into(Shape(), fn, at_(V(1.12, yf - 0.16, zf + 0.12), -20))), (0, 0, 0), 0.62)
    scr(p, V(0.72, yf - 0.24, zf - 0.22), -Y, True)
    anchor(WALL['bay'], V(0.86, HY0 - 0.15, zf - 0.2), -Y)
    deco(p, 'foam', Shape().cyl(V(0.72, yf - 0.16, zf - 0.22), 0.14, 0.16, axis=Y, seg=14))
    # ----- its suit of armour waits too
    p, d = indoors('b', 'armour', 'steel', 1.75, -0.95, (0.22, 0.18), 0.8, lambda q: K.blend(q, [(V(0, 0, 0.52), (0.14, 0.1, 0.13)), (V(0, 0, 0.38), (0.1, 0.08, 0.1))], 0.04).lathe([(0.12, 0.36), (0.16, 0.22), (0.15, 0.22)], seg=14) and [q.blob(V(e * 0.17, 0, 0.6), (0.075, 0.075, 0.065), seg=10, rings=7).tube([V(e * 0.19, 0, 0.56), V(e * 0.2, -0.02, 0.34)], [0.045, 0.04], seg=8) for e in (-1, 1)] and [q.tube([V(e * 0.07, 0, 0.24), V(e * 0.075, 0, 0.03)], [0.05, 0.045], seg=8).blob(V(e * 0.075, -0.05, 0.03), (0.05, 0.09, 0.03), seg=8, rings=5) for e in (-1, 1)] and q, -16, at=(0, 0, 0.8))
    d('wood', lambda q: q.cyl(V(0, 0, 0.72), 0.05, 0.15, seg=10))
    d('towel', lambda q: K.sheet(q, [[V(x_, y_, z_) for y_, z_ in ((-0.13, 0.36), (-0.12, 0.52), (0, 0.66), (0.12, 0.5))] for x_ in (-0.05, 0.07)], 0.018))
    # ----- the bath attendant has gone to sleep on the hourglass
    guest('b', 'attendant', 'teal', 'brown', -1.25, -1.1, 40, 0.68, 'blond', 'bun', ((-0.13, -0.18, 0.44), (0.13, -0.18, 0.44)), lambda d: (rolled(d, 'towel_c', (0, -0.2, 0.47)), d('white', lambda q: q.lathe([(0.125, 0.4), (0.15, 0.22), (0.155, 0.1)], seg=14))))
    # ----- a wall, a door, and those behind it
    p, d = up('partition', 'plaster', [(HX0 + 0.12, HX1 - 0.12, 0.2, 0.34, F1 + GAP, 4.95)], lambda q: K.sb(q, HX0 + 0.12, HX1 - 0.12, 0.21, 0.33, F1 + GAP, 4.95, 0.006))
    d('timber', lambda q: boxes(q, (HX0 + 0.12, HX1 - 0.12, 0.19, 0.35, F1 + 0.01, F1 + 0.1), (HX0 + 0.12, HX1 - 0.12, 0.19, 0.35, 4.85, 4.95), *[(x_ - 0.05, x_ + 0.05, 0.19, 0.35, F1 + 0.05, 4.9) for x_ in (-1.53, -0.25, 0.65, 2.13)], bev=0.008))
    d('wood_b', lambda q: K.sb(q, -0.18, 0.58, 0.2, 0.37, F1 + 0.1, 4.78, 0.012))
    d('iron', lambda q: [K.sb(q, -0.17, 0.4, 0.37, 0.385, z_, z_ + 0.05) for z_ in (4.05, 4.55)] and K.torus(q, V(0.48, 0.39, 4.3), 0.04, 0.012, axis=Y, seg=12))
    d('white', lambda q: K.sb(q, 0.0, 0.42, 0.385, 0.4, 4.34, 4.5))
    txt(d, 'red', 'BEZET', (0.21, 0.401, 4.42), Y, 0.09, 0.012)
    d('white', lambda q: [K.sb(q, 1.0 + 0.06 * j, 1.012 + 0.06 * j, 0.186, 0.21, 4.3 - 0.0, 4.46) for j in range(4)] and K.bar(q, V(0.98, 0.195, 4.33), V(1.22, 0.195, 4.44), 0.012, 0.02, side=Y))
    scr(p, V(-0.9, 0.34, 4.5), Y, True)
    scr(p, V(1.4, 0.34, 4.5), Y, False, 0.1)
    guest('b', 'hammerer', 'red', 'brown', 0.3, 0.86, 0, 0.72, 'ginger', 'short', ((-0.09, -0.2, 0.6), (0.12, -0.22, 0.52)), lambda d: towel(d, 'towel_b'))
    guest('b', 'crosslegs', 'yellow', 'plum', 1.05, 1.2, 28, 0.68, 'hair', 'tails', ((-0.06, -0.14, 0.24), (0.06, -0.14, 0.22)), lambda d: towel(d, 'towel', -1))
    p, d = indoors('b', 'sleeper', 'wood_b', -0.75, 1.3, (0.32, 0.24), 0.72, lambda q: boxes(q, (-0.32, 0.32, -0.16, 0.16, 0.22, 0.27), (-0.3, -0.24, -0.14, 0.14, 0, 0.23), (0.24, 0.3, -0.14, 0.14, 0, 0.23), bev=0.01), -8)
    H_ = K.human(B, p, d.g @ Matrix.Translation(V(0, 0.02, 0.27)), 'green', trousers='brown', hair='grey', arms=((-0.06, -0.15, 0.12), (0.06, -0.15, 0.12)), nod=24)
    deco(p, 'grey', into(Shape(), lambda q: K.blend(q, [(V(0, -0.08, 0.33), (0.06, 0.045, 0.08)), (V(0, -0.13, 0.2), (0.05, 0.04, 0.11)), (V(0, -0.19, 0.06), (0.035, 0.035, 0.09))], 0.03), H_))
    d('foam_b', lambda q: [q.tube([V(0.0, 0.0, 0.7), V(0.3 * math.cos(a), 0.2 * math.sin(a), 0.3)], [0.0035] * 2, seg=3) for a in (0.2, 0.9, 2.3, 3.0)])


def hall():
    # ----- the stairs, with who is nearly there
    f = Fine()
    g = at_(V(1.27, 1.5, SZ + GAP), 0)
    prof = [V(-0.78, -0.28, 0), V(0.72, -0.28, 0)] + [v for k in reversed(range(6)) for v in (V(-0.53 + 0.25 * k, -0.28, 0.17 * (k + 1)), V(-0.78 + 0.25 * k, -0.28, 0.17 * (k + 1)))]
    f.px.prism([g @ v for v in prof], Y * 0.56)
    f.look(lambda q: into(q, lambda s: [K.sb(s, -0.78 + 0.25 * k, -0.78 + 0.25 * (k + 1) + 0.02, -0.28, 0.28, 0, 0.17 * (k + 1), 0.01) for k in range(6)], g))
    p = part('stairs', 'wood', f)
    PARTS['stairs'] = p
    deco(p, 'wood_b', into(Shape(), lambda q: [K.sb(q, -0.79 + 0.25 * k, -0.54 + 0.25 * k, -0.29, 0.29, 0.17 * (k + 1) - 0.022, 0.17 * (k + 1) + 0.006, 0.006) for k in range(6)], g))
    scr(p, g @ V(0.58, 0, 1.026), Z, True)
    anchor(room('h', 1.4), V(1.27, 1.47, SZ), Z)
    man('stairman', 'plum', 'navy', 0, 0, 78, 0.5, 'hair', 'short', ((-0.13, -0.18, 0.4), (0.13, -0.18, 0.4)), lambda d: rolled(d, 'towel_b', (0, -0.2, 0.42)), host=p, c=g @ V(-0.4, 0, 0.346))
    # ----- the buckets that did it, until the dragon came
    p, d = indoors('h', 'buckets', 'wood', -1.12, 1.2, (0.34, 0.3), 0.86, lambda q: [q.lathe([(0.13, 0.0), (0.17, 0.25), (0.15, 0.25), (0.13, 0.05)], center=V(*c_), seg=16) for c_ in ((-0.17, 0, 0), (0.17, 0.02, 0), (0.0, 0.0, 0.27), (0.0, 0.0, 0.54))], 10, at=(0, 0, 0.86))
    d('iron', lambda q: [K.torus(q, V(*c_) + Z * 0.15, 0.158, 0.009, seg=16) for c_ in ((-0.17, 0, 0), (0.17, 0.02, 0), (0.0, 0.0, 0.27), (0.0, 0.0, 0.54))])
    d('wood_b', lambda q: q.cyl(V(0, 0, 0.8), 0.14, 0.1, seg=16))
    # ----- soup, because it can take a while
    p, d = indoors('h', 'stove', 'brick', 1.9, 0.25, (0.24, 0.42), 0.78, lambda q: boxes(q, (-0.22, 0.22, -0.4, 0.4, 0, 0.46), (-0.25, 0.25, -0.43, 0.43, 0.44, 0.5), bev=0.015), 0, at=(0, 0, 0.78))
    d('coal', lambda q: K.sb(q, -0.23, -0.2, -0.2, 0.2, 0.08, 0.34))
    d('fire', lambda q: [q.blob(V(-0.235, y_, 0.16), (0.02, 0.05, 0.09), seg=8, rings=5) for y_ in (-0.1, 0.0, 0.1)])
    d('iron', lambda q: q.lathe([(0.1, 0.5), (0.19, 0.56), (0.2, 0.68), (0.18, 0.7), (0.16, 0.62)], seg=18).cyl(V(0, 0, 0.745), 0.13, 0.07, seg=14))
    d('green', lambda q: q.cyl(V(0, 0, 0.675), 0.17, 0.012, seg=16))
    guest('h', 'cook', 'orange', 'brown', 1.12, -0.05, 82, 0.7, 'grey', 'bun', ((-0.09, -0.24, 0.44), (0.12, -0.18, 0.3)), lambda d: (d('white', lambda q: q.lathe([(0.122, 0.42), (0.15, 0.24), (0.155, 0.12)], seg=14)), hold(d, 'wood', (-0.09, -0.26, 0.38), (-0.07, -0.36, 0.62))))
    # ----- the shoes of everybody who is upstairs, and the pig, who has done its feet already
    p, d = indoors('h', 'shoerack', 'wood_b', -1.15, 0.35, (0.24, 0.42), 0.62, lambda q: boxes(q, (-0.22, 0.2, -0.42, -0.38, 0, 0.62), (-0.22, 0.2, 0.38, 0.42, 0, 0.62), (-0.2, 0.2, -0.4, 0.4, 0.08, 0.12), (-0.2, 0.2, -0.4, 0.4, 0.33, 0.37), (-0.22, 0.2, -0.42, 0.42, 0.58, 0.62), bev=0.008), 0)
    for j, m in enumerate(('red', 'navy', 'brown', 'yellow', 'green', 'plum')):
        d(m, lambda q: [q.blob(V(0.06, -0.27 + 0.27 * (j % 3) + e * 0.05, (0.15 if j < 3 else 0.4)), (0.1, 0.038, 0.035), seg=9, rings=5).cyl(V(-0.0, -0.27 + 0.27 * (j % 3) + e * 0.05, (0.19 if j < 3 else 0.44)), 0.034, 0.09, seg=8) for e in (-1, 1)])  # noqa: B023
    p, d = indoors('h', 'footbath', 'copper', 0.3 - 0.42, -0.75, (0.3, 0.26), 0.64, lambda q: q.lathe([(0.2, 0.0), (0.26, 0.14), (0.28, 0.15), (0.24, 0.16), (0.2, 0.06)], seg=22), 24, at=(0, 0, 0.64))
    d('foam', lambda q: suds(q, (0, 0, 0.13), (0.22, 0.22, 0.05), 12, 0.45, 2))
    body_, bits, H2 = R.critter('pig', legs=False, arms=((-0.16, -0.1, 0.2), (0.16, -0.1, 0.42)))
    M = Matrix.Translation(V(0, 0, 0.07)) @ Matrix.Scale(0.96, 4)
    d('piglet', lambda q: into(q, body_, M))
    bits(lambda m2, fn, paint=False: d(m2, lambda q: into(q, fn, M), paint))
    d('towel_c', lambda q: into(q, lambda s: s.blob(V(0, 0.01, 0.06), (0.112, 0.105, 0.06), seg=12, rings=6), M @ H2))


def attic():
    for r_, m in ((0.5, 'towel'), (0.41, 'cream'), (0.32, 'towel_b'), (0.2, 'cream')):
        decal(deco(FLOOR['a', 0], m, Shape().cyl(V(-0.42, 0.05, F2 + 0.004 + 0.002 * (0.5 - r_) * 10), r_, 0.004, seg=26)))
    # ----- who hides from the bath, and who has known for a while where
    p, d = indoors('a', 'bed', 'wood_b', 1.15, 0.85, (0.44, 0.62), 0.62, lambda q: boxes(q, (-0.42, 0.42, 0.56, 0.62, 0, 0.66), (-0.42, 0.42, -0.62, -0.56, 0.26, 0.44), (-0.42, -0.35, -0.62, -0.56, 0, 0.3), (0.35, 0.42, -0.62, -0.56, 0, 0.3), (-0.42, -0.36, -0.58, 0.58, 0.24, 0.32), (0.36, 0.42, -0.58, 0.58, 0.24, 0.32), (-0.38, 0.38, -0.58, 0.58, 0.24, 0.28), bev=0.012), 0, at=(0.0, 0.1, 0.62))
    d('white', lambda q: K.pillow(q, V(0, 0.4, 0.4), (0.56, 0.3, 0.14)) or q)
    d('towel_b', lambda q: q.box(V(-0.4, -0.54, 0.3), V(0.4, 0.26, 0.42), 0.04))
    d('towel_c', lambda q: [K.sb(q, -0.405, 0.405, -0.4 + 0.24 * j, -0.32 + 0.24 * j, 0.299, 0.424, 0.02) for j in range(3)])
    d('wood_b', lambda q: q.cyl(V(0, 0.1, 0.51), 0.14, 0.21, seg=14))
    d('skin', lambda q: q.blob(V(-0.06, -0.55, 0.125), (0.105, 0.1, 0.1), seg=12, rings=8).blob(V(-0.06, -0.655, 0.12), (0.018,) * 3, seg=6, rings=4) and [q.blob(V(-0.06 + e * 0.15, -0.6, 0.03), (0.04, 0.055, 0.03), seg=8, rings=5) for e in (-1, 1)])
    d('blond', lambda q: q.blob(V(-0.06, -0.525, 0.17), (0.112, 0.1, 0.075), seg=12, rings=7))
    d('black', lambda q: [q.blob(V(-0.06 + e * 0.04, -0.642, 0.145), (0.013, 0.008, 0.017), seg=6, rings=4) for e in (-1, 1)])
    guest('a', 'mother', 'blue', 'plum', 0.62, -0.65, -18, 0.72, 'hair', 'long', ((-0.17, -0.12, 0.28), (0.18, -0.12, 0.44)), lambda d: (d('white', lambda q: q.lathe([(0.122, 0.42), (0.15, 0.24), (0.155, 0.12)], seg=14)), brush(d, (0.18, -0.14, 0.38), (0.2, -0.2, 0.68)), towel(d, 'towel_c', -1)))
    # ----- the ghost has been waiting since 1213
    p, d = indoors('a', 'ghost', 'ghost', -0.75, 0.75, (0.22, 0.2), 0.82, lambda q: q.lathe([(0.2, 0.1), (0.17, 0.2), (0.13, 0.42), (0.125, 0.55), (0.1, 0.68), (0.03, 0.74), (0.0, 0.745)], seg=18) and [q.blob(V(0.17 * math.cos(a), 0.17 * math.sin(a), 0.11), (0.055, 0.055, 0.075), seg=8, rings=5) for a in K.span(0, 2 * PI, 9)[:-1]] and [q.tube([V(e * 0.1, -0.02, 0.48), V(e * 0.2, -0.1, 0.44), V(e * 0.16, -0.19, 0.42)], [0.05, 0.045, 0.035], seg=8) for e in (-1, 1)] and q, 10, at=(0, 0.0, 0.82))
    d('black', lambda q: [q.blob(V(e * 0.045, -0.115, 0.6), (0.02, 0.012, 0.03), seg=8, rings=6) for e in (-1, 1)] and q.blob(V(0, -0.125, 0.52), (0.022, 0.01, 0.018), seg=8, rings=5))
    d('pink', lambda q: q.blob(V(0, 0.01, 0.71), (0.125, 0.12, 0.085), seg=12, rings=7).blob(V(0, 0.0, 0.79), (0.03,) * 3, seg=7, rings=5) and K.torus(q, V(0, 0.0, 0.67), 0.115, 0.018, seg=14))
    d('towel', lambda q: K.sheet(q, [[V(x_, -0.2 - 0.01 * (j % 2), 0.44 - 0.09 * j) for j in range(4)] for x_ in K.span(-0.17, 0.17, 4)], 0.018))
    # ----- up here the washing is always dry
    p, d = indoors('a', 'bathtowels', 'wood', -0.9, -0.75, (0.52, 0.19), 0.86, lambda q: boxes(q, (-0.52, -0.46, -0.03, 0.03, 0, 0.84), (0.46, 0.52, -0.03, 0.03, 0, 0.84), (-0.55, -0.43, -0.18, 0.18, 0, 0.05), (0.43, 0.55, -0.18, 0.18, 0, 0.05), (-0.52, 0.52, -0.025, 0.025, 0.78, 0.83), bev=0.008).cyl(V(0, 0, 0.84), 0.13, 0.04, seg=14), 0, at=(0, 0, 0.86))
    for x_, m in ((-0.28, 'towel'), (0.02, 'white'), (0.29, 'towel_b')):
        d(m, lambda q: K.sheet(q, [[V(x_ + u, y_, z_) for y_, z_ in ((-0.05, 0.3), (-0.045, 0.6), (-0.02, 0.83), (0.03, 0.83), (0.05, 0.5))] for u in (-0.12, 0.12)], 0.016))  # noqa: B023
    # ----- a trunk of rubber ducks, for the other 364 days
    p, d = indoors('a', 'duckchest', 'wood_b', 0.0, 1.65, (0.4, 0.24), 0.52, lambda q: boxes(q, (-0.38, 0.38, -0.22, 0.22, 0, 0.3), bev=0.012).prism([V(-0.38, 0.19, 0.3), V(-0.38, 0.23, 0.32), V(-0.38, 0.23, 0.58), V(-0.38, 0.19, 0.58)], X * 0.76), 0, at=(-0.26, -0.05, 0.52))
    d('iron', lambda q: [K.sb(q, x_ - 0.025, x_ + 0.025, -0.226, 0.226, 0, 0.305) for x_ in (-0.25, 0.25)])
    d('wood_b', lambda q: q.cyl(V(-0.26, -0.05, 0.4), 0.13, 0.24, seg=12))
    for x_, y_, t_, k_ in ((0.24, -0.05, 20, 0.6), (0.02, 0.05, -50, 0.55), (0.1, -0.12, 80, 0.5)):
        quack(d, (x_, y_, 0.28), k_, t_)
    # ----- last year's water. You never know
    p, d = indoors('a', 'oldwater', 'wood', 1.5, -0.75, (0.36, 0.3), 0.72, lambda q: q.cyl(V(0, 0, 0.36), 0.29, 0.56, axis=Y, seg=20) and boxes(q, (-0.3, -0.18, -0.24, 0.24, 0, 0.14), (0.18, 0.3, -0.24, 0.24, 0, 0.14), bev=0.01), 24, at=(0, 0, 0.72))
    d('iron', lambda q: [K.torus(q, V(0, y_, 0.36), 0.292, 0.014, axis=Y, seg=20) for y_ in (-0.2, 0.2)])
    d('wood', lambda q: q.cyl(V(0, 0, 0.67), 0.13, 0.1, seg=14))
    d('paper', lambda q: q.box(V(-0.22, -0.295, 0.32), V(0.22, -0.282, 0.54), 0.004))
    txt(d, 'blue', 'WATER', (0, -0.296, 0.475), -Y, 0.085, 0.012)
    txt(d, 'red', '1346', (0, -0.296, 0.375), -Y, 0.075, 0.012)
    d('brass', lambda q: q.cyl(V(0, -0.33, 0.2), 0.02, 0.1, axis=Y, seg=8).cyl(V(0, -0.35, 0.235), 0.012, 0.06, seg=6))
    # ----- a hen has moved in
    p, d = indoors('a', 'broodhen', 'straw', -0.95, 1.6, (0.3, 0.26), 0.5, lambda q: K.blend(q, [(V(0, 0, 0.14), (0.28, 0.22, 0.15)), (V(0.05, 0, 0.28), (0.18, 0.15, 0.1))], 0.05), 0, at=(0, 0, 0.5))
    d('wood', lambda q: q.cyl(V(0, 0, 0.43), 0.12, 0.14, seg=12))
    d('hen', lambda q: K.blend(q, [(V(0.16, -0.1, 0.36), (0.09, 0.12, 0.085)), (V(0.16, -0.21, 0.46), (0.045, 0.045, 0.055))], 0.03))
    d('red', lambda q: q.blob(V(0.16, -0.21, 0.525), (0.012, 0.035, 0.025), seg=7, rings=5))
    d('beak', lambda q: q.cyl(V(0.16, -0.27, 0.455), 0.014, 0.05, axis=-Y, r2=0.002, seg=5))


# ===================================================================== round the house =====================================================================
def dragon():
    """The dragon of the castle, on loan. It blows, the boiler hums, and the pipe goes up to the bathroom."""
    c = V(-3.78, -0.98, SZ + GAP)
    T = 78                                        # it looks to the boiler, on its right
    spine = [(V(0.86, 0.36, 0.09), 0.03), (V(0.8, 0.62, 0.1), 0.06), (V(0.56, 0.78, 0.13), 0.1), (V(0.24, 0.68, 0.2), 0.16), (V(0.06, 0.46, 0.3), 0.24), (V(0, 0.18, 0.42), 0.31), (V(0, -0.06, 0.6), 0.27), (V(0, -0.12, 0.84), 0.17), (V(0, -0.1, 1.05), 0.135), (V(0, -0.16, 1.2), 0.135)]
    P, rr = K.flowing([p for p, _ in spine], [r_ for _, r_ in spine], 4)
    balls = [(p, r_) for p, r_ in zip(P, rr)]
    balls += [(V(0, -0.26, 1.2), (0.15, 0.15, 0.125)), (V(0, -0.39, 1.09), (0.105, 0.115, 0.095)), (V(0, -0.48, 1.0), (0.09, 0.07, 0.075))]
    for s in (-1, 1):
        balls += [(V(s * 0.25, 0.2, 0.24), (0.15, 0.24, 0.23)), (V(s * 0.27, 0.0, 0.07), (0.1, 0.18, 0.07)), (V(s * 0.17, -0.22, 0.48), (0.08, 0.09, 0.12)), (V(s * 0.17, -0.3, 0.3), (0.06, 0.06, 0.12)), (V(s * 0.17, -0.34, 0.1), (0.07, 0.1, 0.09))]
    p, d = on(ground(c.x, c.y), 'dragon', 'dragon', c, (0.42, 0.52), 1.05, lambda q: K.blend(q, balls, 0.055), T, at=(0, 0.3, 1.05))
    f = lambda t: P[int(t * (len(P) - 1))]  # noqa: E731
    # the block that carries its screw: a rolled towel on its back
    d('towel', lambda q: K.sheet(q, [[V(x_, 0.3 + y_, z_) for x_, z_ in ((-0.36, 0.42), (-0.33, 0.62), (-0.16, 0.78), (0.16, 0.78), (0.33, 0.62), (0.36, 0.42))] for y_ in (0.14, -0.14)], 0.03))
    d('white', lambda q: [K.sheet(q, [[V(x_ * 1.02, 0.3 + y_, z_ + 0.008) for x_, z_ in ((-0.36, 0.42), (-0.33, 0.62), (-0.16, 0.78), (0.16, 0.78), (0.33, 0.62), (0.36, 0.42))] for y_ in (y0 + 0.02, y0 - 0.02)], 0.03) for y0 in (-0.09, 0.09)])
    d('towel_c', lambda q: q.cyl(V(0, 0.3, 0.92), 0.14, 0.25, seg=16))
    d('dragon_b', lambda q: [q.blob(V(0, -0.2 - 0.02 * abs(j - 2), 0.4 + 0.13 * j), (0.13 - 0.012 * j, 0.14, 0.055), seg=12, rings=6) for j in range(6)])
    pr = [(P[i], rr[i], (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()) for i in range(3, len(P) - 1, 2)]

    def spikes(q):
        for o, r_, e in pr:
            n = V(0, e.z, -e.y).normalized() if abs(e.z) > 0.3 else Z
            n = n if n.z > 0 or n.y > 0 else -n
            if (o - V(0, 0.3, 0.6)).length < 0.36:
                continue
            q.cyl(o + n * (r_ + 0.03), 0.045 + r_ * 0.1, 0.13, axis=n, r2=0.004, seg=5, smooth=False)
        q.prism([V(0.86, 0.4, 0.08), V(0.74, 0.26, 0.08), V(0.88, 0.12, 0.08), V(1.0, 0.26, 0.08)], Z * 0.03, 0.01)
    d('wing', spikes)
    # the head looks down at the hearth: drawn level, round its own middle, and tipped
    hf = Matrix.Translation(V(0, -0.26, 1.2)) @ Matrix.Rotation(36 * D2R, 4, 'X')
    dh = lambda m, fn: d(m, lambda q: into(q, fn, hf))  # noqa: E731
    dh('horn', lambda q: [q.tube([V(e * 0.08, 0.08, 0.09), V(e * 0.12, 0.19, 0.18), V(e * 0.11, 0.3, 0.22)], [0.034, 0.024, 0.006], seg=8) for e in (-1, 1)])
    d('horn', lambda q: [q.cyl(V(e * (0.2 + 0.06 * j), -0.19, 0.045), 0.022, 0.08, axis=V(0, -1, -0.2), r2=0.004, seg=6) for e in (-1, 1) for j in range(3)])
    dh('white', lambda q: [q.blob(V(e * 0.1, -0.055, 0.075), (0.042, 0.05, 0.05), seg=11, rings=7) for e in (-1, 1)])
    dh('black', lambda q: [q.blob(V(e * 0.126, -0.08, 0.075), (0.018, 0.024, 0.028), seg=8, rings=6) for e in (-1, 1)] and [q.blob(V(e * 0.045, -0.32, 0.03), (0.016, 0.012, 0.012), seg=6, rings=4) for e in (-1, 1)])
    dh('wing', lambda q: [q.blob(V(e * 0.102, -0.045, 0.122), (0.05, 0.055, 0.018), seg=9, rings=5) for e in (-1, 1)])

    def wings(q):
        for e in (-1, 1):
            root = V(e * 0.2, 0.06, 0.74)
            el = V(e * 0.34, 0.3, 1.12)
            tips = [V(e * 0.36, 0.78, 1.16), V(e * 0.38, 0.86, 0.84), V(e * 0.38, 0.74, 0.58)]
            q.tube([root, el], [0.045, 0.034], seg=7)
            for t in tips:
                q.tube([el, el.lerp(t, 0.5) + V(e * 0.03, 0, 0.03), t], [0.028, 0.02, 0.006], seg=6)
            for t0, t1 in list(zip(tips, tips[1:])) + [(tips[-1], root)]:
                K.sheet(q, [[el.lerp(t0, u), el.lerp((t0 + t1) / 2, u * 0.86), el.lerp(t1, u)] for u in (0.03, 0.35, 0.7, 1.0)], 0.012)
    d('wing', wings)

    # its breath: thin and yellow out of its mouth, wide and orange where it meets the hearth
    m0, m1 = V(0.0, -0.6, 0.93), V(0.17, -0.93, 0.2)

    def breath(q):
        for k, (dx, dz, r_) in enumerate(((0, 0, 0.1), (-0.13, 0.08, 0.07), (0.13, 0.05, 0.075), (-0.05, 0.2, 0.06), (0.08, 0.2, 0.055), (0.0, -0.09, 0.07))):
            a_ = m0.lerp(m1, 0.38)
            e = m1 + V(dx, 0.02 * k - 0.03, dz)
            P_ = [a_, a_.lerp(e, 0.5) + V(dx * 0.5, 0, 0.0), e, e + V(dx * 0.7, -0.02, 0.1 + 0.03 * (k % 3))]
            rope(q, *K.flowing(P_, [r_ * 0.6, r_, r_ * 0.95, 0.006], 4), 9)
        return q
    d('fire', breath)
    d('fire_b', lambda q: rope(q, *K.flowing([m0 + V(0, 0.08, 0.02), m0.lerp(m1, 0.2), m0.lerp(m1, 0.45), m0.lerp(m1, 0.75) + V(0, -0.075, 0.03)], [0.028, 0.05, 0.075, 0.01], 4), 10) and [q.blob(m1 + V(x_, 0.0, z_), (0.05, 0.05, 0.075), seg=8, rings=6) for x_, z_ in ((-0.1, 0.0), (0.09, -0.02), (0.0, 0.1))])
    # ----- the boiler: the biggest kettle of the castle on a ring of bricks
    b = V(-2.42, -0.92, SZ + GAP)
    q_, d = on(ground(b.x, b.y), 'hearth', 'brick', b, (0.42, 0.42), 0.4, lambda q: q.lathe([(0.44, 0.0), (0.44, 0.38), (0.3, 0.38), (0.3, 0.05), (0.0, 0.05)], seg=26), 0, at=False)
    d('brick_b', lambda q: [q.box(V(-0.07, 0.425, 0.02 + 0.095 * j), V(0.07, 0.452, 0.1 + 0.095 * j), 0.006, Matrix.Rotation(a + 0.13 * (j % 2), 4, 'Z')) for j in range(4) for a in K.span(0.75, 2 * PI - 1.1, 13)])
    d('coal', lambda q: q.box(V(-0.46, -0.16, 0.03), V(-0.38, 0.16, 0.3), 0.0))
    d('fire', lambda q: [q.blob(V(-0.44, 0.09 * j, 0.12 + 0.02 * (j % 2)), (0.05, 0.05, 0.11), seg=8, rings=6) for j in (-1, 0, 1)])
    p, d = on(q_, 'boiler', 'copper', b + Z * (0.4 + GAP), (0.4, 0.4), 0.92, lambda q: q.lathe([(0.3, 0.0), (0.4, 0.08), (0.42, 0.3), (0.42, 0.52), (0.34, 0.7), (0.16, 0.8), (0.12, 0.84), (0.12, 0.92), (0.0, 0.92)], seg=30), 0, at=(0, -0.42, 0.42), n=-Y)
    d('brass', lambda q: [K.torus(q, V(0, 0, z), r_, 0.02, seg=28) for z, r_ in ((0.1, 0.405), (0.54, 0.418))] and K.bolts(q, [V(0.43 * math.cos(a), 0.43 * math.sin(a), 0.54) for a in K.span(0, 2 * PI, 14)[:-1]], Z, 0.02, 0.03))
    d('copper', lambda q: q.cyl(V(0, -0.38, 0.42), 0.15, 0.08, axis=Y, seg=18))
    d('white', lambda q: q.cyl(V(-0.3, -0.31, 0.42), 0.085, 0.03, axis=V(-0.7, -0.72, 0), seg=16))
    d('red', lambda q: K.bar(q, V(-0.31, -0.33, 0.42), V(-0.335, -0.29, 0.48), 0.014, 0.014, side=Z))
    # ----- the pipe, up and in through the wall
    e = bent(V(HX0 - 0.1, b.y, 4.42))
    zp, xe = e.z, e.x - 0.03
    f = Fine()
    f.px.box(V(b.x - 0.135, b.y - 0.13, b.z + 1.334), V(b.x + 0.14, b.y + 0.145, zp + 0.13), 0)
    f.px.box(V(b.x - 0.1, b.y - 0.12, zp - 0.13), V(xe, b.y + 0.13, zp + 0.12), 0)
    f.look(lambda q: rope(q, *K.flowing([V(b.x, b.y, b.z + 1.334), V(b.x, b.y, zp - 0.25), V(b.x + 0.05, b.y, zp - 0.05), V(b.x + 0.25, b.y, zp), V(xe + 0.03, b.y, zp)], [0.085] * 5, 5), 14))
    p = part('hotpipe', 'copper', f)
    PARTS['hotpipe'] = p
    deco(p, 'brass', K.torus(K.torus(Shape(), V(b.x, b.y, b.z + 1.42), 0.09, 0.022, seg=18), V(xe - 0.03, b.y, zp), 0.095, 0.03, axis=X, seg=18))
    deco(p, 'copper', Shape().cyl(V(b.x, b.y - 0.1, 4.0), 0.14, 0.06, axis=Y, seg=18))
    scr(p, V(b.x, b.y - 0.13, 4.0), -Y, True)
    deco(p, 'foam_b', suds(Shape(), (b.x - 0.02, b.y, zp + 0.28), (0.14, 0.13, 0.15), 8, 0.6, 4))


def queue():
    """Everybody. They look at who is before them, more or less."""
    q = lambda *a, **k: man(*a, **k)  # noqa: E731
    carry = ((-0.14, -0.19, 0.33), (0.14, -0.19, 0.33))
    # ----- the doorman, with the list
    def lists(d):
        d('navy', lambda s: s.lathe([(0.086, 0.67), (0.1, 0.71), (0.1, 0.742), (0.02, 0.744)], seg=14))
        d('gold', lambda s: s.blob(V(0, -0.1, 0.705), (0.022, 0.012, 0.02), seg=7, rings=5) and [s.blob(V(0, -0.122, 0.3 + 0.07 * j), (0.014,) * 3, seg=6, rings=4) for j in range(4)])
        d('paper', lambda s: K.sheet(s, [[V(x_, -0.27, 0.5 - 0.12 * j) if j < 4 else V(x_, -0.27 - 0.09 * (j - 3), 0.012 + 0.01 * (j % 2)) for j in range(8)] for x_ in (-0.09, 0.09)], 0.008))
        d('dark', lambda s: [K.sb(s, -0.065, 0.02 + 0.02 * (j % 3), -0.279, -0.275, 0.46 - 0.05 * j, 0.468 - 0.05 * j) for j in range(7)])
    q('doorman', 'red', 'navy', -0.2, -1.98, 28, 0.76, 'hair', 'short', ((-0.09, -0.25, 0.47), (0.09, -0.25, 0.47)), lists)
    # ----- in front: the baker, a nun, somebody in a barrel, the king who hopes that nobody knows him
    def baker(d):
        d('white', lambda s: s.lathe([(0.08, 0.665), (0.085, 0.71), (0.02, 0.72)], seg=14) and [s.blob(V(0.06 * math.cos(a), 0.06 * math.sin(a), 0.742), (0.055, 0.055, 0.045), seg=9, rings=6) for a in K.span(0, 2 * PI, 6)[:-1]] and s.lathe([(0.122, 0.42), (0.15, 0.24), (0.155, 0.1)], seg=14))
        towel(d, 'towel_b')
        quack(d, (0.0, -0.22, 0.32), 0.62)
    q('baker', 'cream', 'brown', 0.62, -2.35, -76, 0.76, 'ginger', 'short', carry, baker)

    def nun(d):
        d('black', lambda s: s.lathe([(0.17, 0.02), (0.13, 0.3), (0.12, 0.45), (0.06, 0.52)], seg=16).blob(V(0, 0.035, 0.63), (0.1, 0.09, 0.11), seg=12, rings=8).blob(V(0, 0.09, 0.52), (0.1, 0.05, 0.12), seg=10, rings=7))
        d('white', lambda s: K.torus(s, V(0, -0.035, 0.635), 0.078, 0.014, axis=V(0, -1, 0.1), seg=16) and s.blob(V(0, -0.075, 0.5), (0.08, 0.045, 0.04), seg=10, rings=6))
        rolled(d, 'white', (0, -0.21, 0.34))
        d('pink', lambda s: s.blob(V(0, 0.02, 0.72), (0.09, 0.085, 0.045), seg=12, rings=6))
    q('nun', 'black', 'black', 1.28, -2.5, -82, 0.76, 'dark', 'short', carry, nun)

    def barrel(s):
        s.lathe([(0.19, 0.12), (0.225, 0.28), (0.2, 0.46), (0.18, 0.46), (0.18, 0.4)], seg=20)
    p, d = street('barrelman', 'wood', 1.95, -2.38, (0.23, 0.22), 0.86, barrel, -70, at=(0, 0, 0.86))
    d('iron', lambda s: [K.torus(s, V(0, 0, z), r_, 0.012, seg=20) for z, r_ in ((0.17, 0.205), (0.41, 0.21))])
    H_ = K.human(B, p, d.g @ Matrix.Translation(V(0, 0, 0.32)), 'skin', legs=None, hair='black', arms=((-0.2, -0.13, 0.17), (0.2, -0.1, 0.17)))
    d('skin', lambda s: [s.tube([V(e * 0.07, 0, 0.16), V(e * 0.075, 0, 0.03)], [0.045, 0.035], seg=8).blob(V(e * 0.075, -0.05, 0.025), (0.04, 0.08, 0.025), seg=8, rings=5) for e in (-1, 1)])
    d('rope', lambda s: [s.tube([V(e * 0.1, -0.19, 0.44), V(e * 0.12, -0.05, 0.6), V(e * 0.12, 0.08, 0.58), V(e * 0.1, 0.18, 0.44)], [0.013] * 4, seg=6) for e in (-1, 1)])

    def king(d):
        d('gold', lambda s: s.lathe([(0.082, 0.7), (0.09, 0.755), (0.084, 0.755), (0.078, 0.7)], seg=14) and [s.cyl(V(0.086 * math.cos(a), 0.086 * math.sin(a), 0.775), 0.02, 0.05, r2=0.003, seg=5) for a in K.span(0, 2 * PI, 8)[:-1]])
        d('red', lambda s: K.sheet(s, [[V(math.sin(a) * (0.12 + 0.1 * v), math.cos(a) * (0.1 + 0.12 * v), 0.52 - 0.5 * v) for v in (0, 0.35, 0.7, 1.0)] for a in K.span(-1.9, 1.9, 9)], 0.014))
        d('wool', lambda s: [s.blob(V(math.sin(a) * 0.225, math.cos(a) * 0.225, 0.03), (0.04, 0.04, 0.032), seg=7, rings=5) for a in K.span(-1.9, 1.9, 14)] and K.torus(s, V(0, 0.0, 0.52), 0.1, 0.034, seg=16))
        d('black', lambda s: s.box(V(-0.075, -0.1, 0.625), V(0.075, -0.075, 0.665), 0.008).tube([V(-0.05, -0.1, 0.59), V(0, -0.108, 0.6), V(0.05, -0.1, 0.59)], [0.008, 0.016, 0.008], seg=6))
        rolled(d, 'towel_c', (0, -0.21, 0.34))
    q('king', 'white', 'white', 2.75, -2.55, -84, 0.8, 'grey', 'long', carry, king)
    # ----- round the corner, on the right
    def doctor(d):
        d('black', lambda s: s.lathe([(0.17, 0.02), (0.14, 0.28), (0.13, 0.45), (0.05, 0.54)], seg=16).lathe([(0.17, 0.69), (0.172, 0.7), (0.085, 0.71), (0.08, 0.8), (0.0, 0.8)], seg=18))
        d('cream', lambda s: s.blob(V(0, -0.01, 0.63), (0.086, 0.09, 0.085), seg=12, rings=8).cyl(V(0, -0.2, 0.585), 0.05, 0.27, axis=V(0, -1, -0.35), r2=0.006, seg=9))
        d('dark', lambda s: [s.cyl(V(e * 0.04, -0.09, 0.645), 0.026, 0.02, axis=Y, seg=10) for e in (-1, 1)])
        d('orange', lambda s: K.torus(s, V(0, 0, 0.33), 0.155, 0.045, seg=20))
    q('doctor', 'black', 'black', 3.45, -2.05, -30, 0.8, 'black', 'short', ((-0.17, -0.1, 0.3), (0.17, -0.1, 0.3)), doctor)

    def sheep(s):
        K.blend(s, [(V(0, 0.08, 0.36), (0.17, 0.25, 0.16)), (V(0, -0.14, 0.42), (0.12, 0.1, 0.12))], 0.04)
        r_ = random.Random(3)
        for _ in range(34):
            v = V(r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0.25, 0.8)).normalized()
            s.blob(V(v.x * 0.165, 0.07 + v.y * 0.24, 0.37 + v.z * 0.15), (0.065,) * 3, seg=7, rings=4)
    for i, (x, y, t) in enumerate(((3.35, -1.2, 6), (3.3, -0.35, -4))):
        p, d = street('sheep', 'wool', x, y, (0.2, 0.34), 0.64, sheep, t, at=(0, 0.08, 0.64))
        d('sheepface', lambda s: s.blob(V(0, -0.3, 0.47), (0.075, 0.1, 0.09), seg=12, rings=8) and [s.blob(V(e * 0.1, -0.25, 0.5), (0.05, 0.022, 0.025), seg=8, rings=5) for e in (-1, 1)] and [s.tube([V(a, b, 0.26), V(a, b, 0.0)], [0.032, 0.03], seg=7) for a in (-0.08, 0.08) for b in (-0.08, 0.22)])
        d('white', lambda s: [s.blob(V(e * 0.04, -0.375, 0.5), (0.02, 0.016, 0.022), seg=8, rings=5) for e in (-1, 1)])
        d('black', lambda s: [s.blob(V(e * 0.042, -0.388, 0.5), (0.009,) * 3, seg=6, rings=4) for e in (-1, 1)])
        d('towel' if i else 'towel_b', lambda s: s.blob(V(0, -0.27, 0.56), (0.1, 0.1, 0.07), seg=12, rings=7) and K.torus(s, V(0, -0.27, 0.53), 0.095, 0.014, seg=14))  # noqa: B023
        d('wool', lambda s: s.cyl(V(0, 0.08, 0.57), 0.13, 0.13, seg=14))

    def musician(d):
        d('green', lambda s: s.lathe([(0.1, 0.68), (0.13, 0.7), (0.08, 0.72), (0.05, 0.76), (0.0, 0.78)], seg=14))
        d('red', lambda s: tb(s, [(0.06, 0.03, 0.72), (0.12, 0.1, 0.8), (0.12, 0.2, 0.8)], [0.012, 0.022, 0.004], 3, 6))
        d('wood', lambda s: s.blob(V(0.04, -0.19, 0.33), (0.12, 0.07, 0.1), seg=14, rings=8))
        d('wood_b', lambda s: s.cyl(V(-0.17, -0.18, 0.43), 0.018, 0.34, axis=V(-1, 0, 0.45), seg=7).cyl(V(0.04, -0.26, 0.33), 0.035, 0.01, axis=Y, seg=12))
        towel(d, 'towel')
    q('musician', 'plum', 'yellow', 3.4, 0.85, 4, 0.76, 'hair', 'long', ((-0.2, -0.17, 0.43), (0.08, -0.24, 0.33)), musician)

    def granny(d):
        d('white', lambda s: s.blob(V(0, 0.02, 0.67), (0.1, 0.092, 0.08), seg=12, rings=7))
        d('wood', lambda s: s.cyl(V(-0.17, -0.18, 0.2), 0.014, 0.42, seg=6))
        d('plum', lambda s: K.sheet(s, [[V(math.sin(a) * (0.11 + 0.06 * v), math.cos(a) * (0.09 + 0.05 * v), 0.52 - 0.22 * v) for v in (0, 0.5, 1.0)] for a in K.span(-2.4, 2.4, 9)], 0.014))
        d('towel_c', lambda s: s.box(V(0.1, -0.2, 0.18), V(0.24, -0.08, 0.32), 0.02))
    q('granny', 'teal', 'dark', 3.1, 1.75, 14, 0.66, 'grey', 'bun', ((-0.16, -0.18, 0.4), (0.16, -0.12, 0.34)), granny)
    # ----- behind: a queue that has lost its beginning. Five people round a tree, and each of them is next
    cx, cy = -3.35, 2.15
    ring = [('miller', 'cream', 'brown', 'ginger', 'short', 'towel'), ('girl', 'yellow', 'red', 'blond', 'tails', 'towel_b'), ('monk', 'brown', 'brown', 'hair', 'short', 'white'), ('smith', 'navy', 'dark', 'black', 'short', 'towel_c'), ('lady', 'pink', 'plum', 'blond', 'long', 'towel_b')]
    for i, (nm, coat, legs, hair, style, tw) in enumerate(ring):
        a = 2 * PI * i / 5 + 0.35
        x, y = cx + 1.02 * math.cos(a), cy + 1.0 * math.sin(a)
        turn = a / D2R + 180                     # along the circle
        extra = lambda d, nm=nm, tw=tw: (towel(d, tw, -1 if nm in ('girl', 'smith') else 1),  # noqa: E731
                                         d('skin', lambda s: s.blob(V(0, 0.01, 0.735), (0.055, 0.055, 0.02), seg=10, rings=5)) if nm == 'monk' else None,
                                         d('rope', lambda s: K.torus(s, V(0, 0, 0.27), 0.12, 0.014, seg=16)) if nm == 'monk' else None,
                                         d('white', lambda s: s.lathe([(0.088, 0.66), (0.1, 0.72), (0.06, 0.76), (0.0, 0.76)], seg=14)) if nm == 'miller' else None,
                                         d('brown', lambda s: s.lathe([(0.124, 0.42), (0.15, 0.26), (0.155, 0.1)], seg=14)) if nm == 'smith' else None,
                                         d('plum', lambda s: s.cyl(V(0, 0.03, 0.86), 0.075, 0.3, r2=0.005, seg=14)) if nm == 'lady' else None)
        q(nm, coat, legs, x, y, turn, (0.78, 0.56, 0.76, 0.82, 0.76)[i], hair, style, ((-0.13, -0.17, 0.3), (0.13, -0.17, 0.3)), extra)
    # ----- the tree in the middle, that has seen it all before
    c = V(cx, cy, SZ + GAP)
    f = Fine()
    f.px.cyl(c + Z * 0.75, 0.2, 1.5, seg=10)
    f.look(lambda s: rope(s, *K.flowing([c, c + V(0.02, 0, 0.35), c + V(-0.04, 0.02, 0.9), c + V(0.03, 0, 1.5)], [0.26, 0.17, 0.15, 0.17], 4), 11))
    t = part('treetrunk', 'bark', f)
    scr(t, c + V(0, 0.2, 0.95), Y, True)
    anchor(ground(cx, cy), c - Z * GAP, Z)
    deco(t, 'bark', Shape().cyl(c + V(0, 0.14, 0.95), 0.13, 0.12, axis=Y, seg=12))
    deco(t, 'white', Shape().box(c + V(-0.24, -0.215, 0.92), c + V(0.24, -0.195, 1.2), 0.005))
    words(t, 'red', 'EINDE', c + V(0, -0.216, 1.12), -Y, 0.1)
    words(t, 'red', 'VAN DE RIJ', c + V(0, -0.216, 0.99), -Y, 0.062)
    sh = (Shape(), Shape(), Shape())
    o = c + V(0.02, 0, 2.0)
    fc = Fine()
    fc.px.box(o + V(-0.6, -0.55, -0.49), o + V(0.6, 0.55, 0.62), 0)
    core = fc.look
    rr = random.Random(5)
    bl_ = [(o, (0.72, 0.68, 0.6)), (o + V(-0.42, 0.1, -0.1), (0.42, 0.42, 0.36)), (o + V(0.42, -0.12, -0.05), (0.42, 0.4, 0.36)), (o + V(0.08, 0.05, 0.42), (0.42, 0.4, 0.34))]
    core(lambda s: K.blend(s, [(p_, V(*r_) * 0.9) for p_, r_ in bl_], 0.09))
    p = part('crown', 'leaf_c', fc)
    K.foliage(sh, bl_, 720, 0.13, rr, (0.45, 0.35, 0.2))
    for m, s in zip(('leaf', 'leaf_b', 'leaf_c'), sh):
        decal(deco(p, m, s))
    fr = Shape()
    for a, b_ in ((0.3, 0.1), (1.5, -0.2), (2.7, 0.2), (3.9, -0.1), (5.2, 0.15), (4.5, 0.5), (0.9, 0.55)):
        fr.blob(o + V(math.cos(a) * 0.72 * math.cos(b_), math.sin(a) * 0.68 * math.cos(b_), math.sin(b_) * 0.62), (0.065,) * 3, seg=9, rings=6)
    deco(p, 'fruit', fr)
    n = V(-0.75, 0.3, 0.45).normalized()
    deco(p, 'leaf_c', Shape().cyl(o + n * 0.68, 0.15, 0.14, axis=n, seg=14))
    scr(p, o + V(-0.6, 0.1, 0.05), -X, True)
    deco(p, 'leaf_c', Shape().cyl(o + V(-0.62, 0.1, 0.05), 0.15, 0.2, axis=X, seg=14))
    anchor(t, c + V(0.0, 0, 1.5), Z)


def round_about():
    # ----- the soap stall
    x, y = 4.12, -0.05
    p, d = street('soapstall', 'wood', x, y, (0.56, 0.28), 0.62, lambda q: boxes(q, (-0.54, 0.54, -0.22, 0.22, 0, 0.5), (-0.6, 0.6, -0.28, 0.28, 0.5, 0.56), bev=0.015).cyl(V(0, -0.24, 0.34), 0.14, 0.08, axis=Y, seg=16), 90, at=(0, -0.28, 0.34), n=-Y)
    d('shutter', lambda q: [K.sb(q, -0.5 + 0.2 * j, -0.4 + 0.2 * j, -0.228, -0.21, 0.02, 0.48) for j in range(6)])
    for j, m in enumerate(('pink', 'towel_b', 'yellow', 'green', 'white', 'plum')):
        d(m, lambda q: [q.box(V(-0.5 + 0.17 * j, -0.2 + 0.0, 0.56 + 0.065 * i), V(-0.37 + 0.17 * j, -0.02, 0.62 + 0.065 * i), 0.012) for i in range(3 - j % 2)])  # noqa: B023
    st = p
    f = Fine()
    g = at_(V(x, y, SZ + GAP), 90)
    for e in (-1, 1):
        f.px.box(V(e * 0.56 - 0.05, 0.12, 0.62 + GAP), V(e * 0.56 + 0.05, 0.28, 1.36), 0, g)
    f.px.box(V(-0.66, -0.42, 1.32), V(0.66, 0.36, 1.52), 0, g)
    f.look(lambda q: into(q, lambda s: K.sheet(s, [[V(u, -0.44 + 0.8 * v, 1.34 + 0.2 * v) for v in (0, 0.5, 1)] for u in (-0.68, 0.68)], 0.025), g))
    p = part('awning', 'towel', f)
    dd = lambda m, fn: deco(p, m, into(Shape(), fn, g))  # noqa: E731
    dd('white', lambda q: [K.sheet(q, [[V(u + w_, -0.445 + 0.81 * v, 1.342 + 0.2 * v) for v in (0, 0.5, 1)] for w_ in (0, 0.136)], 0.034) for u in K.span(-0.68, 0.68, 5)[:-1]])
    dd('white', lambda q: q.box(V(-0.5, -0.47, 1.14), V(0.5, -0.445, 1.35), 0.006))
    dd('blue', lambda q: K.letters(q, 'ZEEP', facing(V(0, -0.471, 1.245), -Y), 0.16, 0.012, 0.005, 1.1))
    dd('wood_b', lambda q: [q.cyl(V(e * 0.56, 0.2, 1.0), 0.024, 0.78, seg=7) for e in (-1, 1)] and [q.cyl(V(e * 0.56, -0.24, 0.95), 0.02, 0.8, seg=7) for e in (-1, 1)])
    scr(p, g @ V(0.35, -0.05, 1.52), Z, True)
    man('soapseller', 'green', 'brown', 4.02, 1.02, 32, 0.76, 'black', 'bun', ((-0.2, -0.12, 0.5), (0.13, -0.18, 0.34)), lambda d: (d('white', lambda q: q.lathe([(0.122, 0.42), (0.15, 0.24), (0.155, 0.1)], seg=14)), d('pink', lambda q: q.box(V(-0.28, -0.2, 0.49), V(-0.15, -0.08, 0.56), 0.02)),
        d('foam_b', lambda q: [q.blob(V(*v), (r_,) * 3, seg=8, rings=6) for *v, r_ in ((-0.24, -0.16, 0.65, 0.04), (-0.17, -0.12, 0.73, 0.03), (-0.27, -0.09, 0.78, 0.025))])))
    # ----- the knight's horse. The first hour was free
    c = V(-3.15, -2.52, SZ + GAP)

    def horse(q):
        K.blend(q, [(V(0, 0.2, 0.52), (0.17, 0.2, 0.18)), (V(0, 0.0, 0.5), (0.16, 0.22, 0.16)), (V(0, -0.2, 0.53), (0.155, 0.17, 0.18)), (V(0, -0.33, 0.7), (0.09, 0.11, 0.15)), (V(0, -0.41, 0.86), (0.075, 0.09, 0.11)), (V(0, -0.5, 0.93), (0.075, 0.1, 0.075)), (V(0, -0.62, 0.86), (0.06, 0.075, 0.06))], 0.05)
        for a, b_ in ((-0.09, -0.24), (0.09, -0.24), (-0.09, 0.27), (0.09, 0.27)):
            tb(q, [(a, b_, 0.45), (a * 1.05, b_ + 0.01, 0.24), (a * 1.05, b_, 0.05)], [0.07, 0.042, 0.04], 3, 8)
        for e in (-1, 1):
            q.cyl(V(e * 0.045, -0.43, 1.02), 0.026, 0.09, axis=V(e * 0.2, 0.1, 1), r2=0.004, seg=6)
    p, d = on(ground(c.x, c.y), 'horse', 'horse', c, (0.19, 0.5), 0.84, horse, 82, at=(0, 0.06, 0.84))
    d('mane', lambda q: tb(q, [(0, -0.38, 1.0), (0, -0.3, 0.88), (0, -0.23, 0.74)], [0.03, 0.045, 0.03], 5, 7) and tb(q, [(0, 0.38, 0.62), (0, 0.49, 0.52), (0.02, 0.5, 0.3), (0.02, 0.47, 0.16)], [0.03, 0.05, 0.055, 0.012], 5, 8) and [q.cyl(V(a, b_, 0.045), 0.056, 0.09, r2=0.045, seg=10) for a in (-0.095, 0.095) for b_ in (-0.24, 0.27)])
    d('blue', lambda q: K.sheet(q, [[V(x_, y_, z_) for x_, z_ in ((-0.185, 0.38), (-0.18, 0.55), (-0.1, 0.69), (0.1, 0.69), (0.18, 0.55), (0.185, 0.38))] for y_ in (0.24, -0.16)], 0.02))
    d('gold', lambda q: [K.sheet(q, [[V(x_ * 1.03, y_, z_ + 0.004) for x_, z_ in ((-0.185, 0.38), (-0.18, 0.55), (-0.1, 0.69), (0.1, 0.69), (0.18, 0.55), (0.185, 0.38))] for y_ in (y0 + 0.02, y0 - 0.02)], 0.022) for y0 in (-0.13, 0.21)])
    d('brown', lambda q: q.blob(V(0, 0.05, 0.72), (0.11, 0.17, 0.05), seg=14, rings=7).cyl(V(0, 0.06, 0.77), 0.13, 0.14, seg=14))
    d('towel_c', lambda q: q.blob(V(0, -0.45, 1.005), (0.085, 0.09, 0.055), seg=12, rings=7) and K.torus(q, V(0, -0.455, 0.985), 0.083, 0.012, axis=V(0, 0.25, 1), seg=16))
    d('white', lambda q: [q.blob(V(e * 0.066, -0.53, 0.955), (0.018, 0.024, 0.026), seg=8, rings=6) for e in (-1, 1)] and q.box(V(0.186, -0.08, 0.36), V(0.2, 0.1, 0.56), 0.0).box(V(-0.2, -0.08, 0.36), V(-0.186, 0.1, 0.56), 0.0))
    d('black', lambda q: [q.blob(V(e * 0.08, -0.54, 0.955), (0.009, 0.013, 0.016), seg=7, rings=5) for e in (-1, 1)] and [q.blob(V(e * 0.025, -0.692, 0.865), (0.011, 0.009, 0.011), seg=6, rings=4) for e in (-1, 1)])
    for e in (-1, 1):
        txt(d, 'red', 'BOETE', (e * 0.201, 0.01, 0.5), X * e, 0.05, 0.01)
        d('dark', lambda q: [K.sb(q, *sorted((e * 0.2, e * 0.206)), -0.05, 0.07 - 0.03 * (j % 2), 0.45 - 0.03 * j, 0.458 - 0.03 * j) for j in range(3)])  # noqa: B023
    p, d = street('parksign', 'wood_b', -4.25, -2.75, (0.17, 0.17), 1.3, lambda q: q.cyl(V(0, 0, 0.62), 0.032, 1.24, seg=9).cyl(V(0, 0, 0.03), 0.13, 0.06, seg=14), 24, at=(0, 0, 1.3))
    d('blue', lambda q: q.box(V(-0.24, -0.06, 0.72), V(0.24, -0.03, 1.22), 0.012))
    d('white', lambda q: K.sb(q, -0.215, 0.215, -0.066, -0.058, 0.745, 0.94, 0.0))
    d('wood_b', lambda q: q.cyl(V(0, 0, 1.27), 0.13, 0.06, seg=14))
    txt(d, 'white', 'P', (0, -0.061, 1.08), -Y, 0.2, 0.014, 0.012)
    txt(d, 'red', 'MAX 1 UUR', (0, -0.067, 0.845), -Y, 0.062, 0.012)
    d('rope', lambda q: tb(q, [(0.03, 0.0, 0.62), (0.3, 0.02, 0.5), (0.52, 0.05, 0.62)], 0.012, 5, 6))
    # ----- behind the house the queue goes on
    def jester(d):
        d('yellow', lambda q: [tb(q, [(0, 0.01, 0.68), (e * 0.1, 0.01, 0.78), (e * 0.19, 0.0, 0.7)], [0.075, 0.05, 0.012], 4, 8) for e in (-1, 1)])
        d('red', lambda q: tb(q, [(0, 0.03, 0.7), (0, 0.08, 0.82), (0, 0.17, 0.76)], [0.07, 0.045, 0.012], 4, 8))
        d('gold', lambda q: [q.blob(V(*v), (0.026,) * 3, seg=8, rings=6) for v in ((0.19, 0, 0.69), (-0.19, 0, 0.69), (0, 0.17, 0.75))])
        towel(d, 'towel_c')
        quack(d, (0.0, -0.2, 0.3), 0.6)
    q = lambda *a, **k: man(*a, **k)  # noqa: E731
    q('jester', 'red', 'yellow', 2.08, 2.92, 96, 0.76, 'ginger', 'short', ((-0.12, -0.18, 0.31), (0.12, -0.18, 0.31)), jester)
    q('traveller', 'blue', 'brown', -1.72, 2.78, 84, 0.78, 'hair', 'long', ((-0.17, -0.16, 0.42), (0.13, -0.17, 0.32)), lambda d: (d('leaf_c', lambda s: s.lathe([(0.15, 0.69), (0.155, 0.7), (0.085, 0.715), (0.07, 0.78), (0.0, 0.79)], seg=16)), hold(d, 'wood', (-0.17, -0.18, 0.01), (-0.17, -0.17, 0.86)), d('brown', lambda s: s.box(V(-0.12, 0.1, 0.24), V(0.12, 0.23, 0.5), 0.04)), d('towel', lambda s: s.cyl(V(0, 0.16, 0.55), 0.055, 0.32, axis=X, seg=12))))
    # ----- the cat wants nothing to do with it, and sits as high as it can
    cz = rooftop(XC, 0.18) - SL * 0.07
    p = K.cat(B, 'cat', V(XC, -1.72, cz + GAP), 20, pose='sit', size=1.05)
    PARTS['cat'] = p
    anchor(ROOF['r', 0], V(XC, -1.72, cz), Z)
    # ----- behind the house: the washing line, the hens, and somebody who has given up
    p, d = street('washline', 'wood', 0.55, 2.95, (0.98, 0.18), 1.06, lambda q: [q.cyl(V(e * 0.94, 0, 0.52), 0.03, 1.04, seg=8) for e in (-1, 1)] and boxes(q, (-1.06, -0.82, -0.17, 0.17, 0, 0.05), (0.82, 1.06, -0.17, 0.17, 0, 0.05), bev=0.008).cyl(V(0.94, 0, 1.03), 0.13, 0.05, seg=14), 0, at=(0.94, 0, 1.055))
    d('rope', lambda q: tb(q, [(-0.94, 0, 1.0), (0, 0, 0.92), (0.94, 0, 1.0)], 0.01, 5, 5))
    for j, (u, m, w_, h_) in enumerate(((-0.66, 'towel', 0.3, 0.52), (-0.28, 'white', 0.26, 0.4), (0.08, 'towel_b', 0.3, 0.56), (0.42, 'towel_c', 0.26, 0.36), (0.7, 'white', 0.2, 0.46))):
        z_ = 0.93 + 0.07 * (abs(u) / 0.94) ** 2
        d(m, lambda q: K.sheet(q, [[V(u + w_ * (a - 0.5), 0.02 * math.sin(a * 7 + v * 4), z_ - h_ * v) for v in (0, 0.33, 0.66, 1)] for a in K.span(0, 1, 5)], 0.014))  # noqa: B023
        d('red' if m == 'white' else 'white', lambda q: K.sheet(q, [[V(u + w_ * (a - 0.5), 0.02 * math.sin(a * 7 + v * 4), z_ - h_ * v) for v in (0.74, 0.86)] for a in K.span(0, 1, 5)], 0.02))  # noqa: B023

    p, d = street('henhouse', 'wood_b', 3.0, 2.85, (0.42, 0.36), 0.72, lambda q: boxes(q, (-0.4, 0.4, -0.3, 0.3, 0.16, 0.5), *[(a - 0.03, a + 0.03, b - 0.03, b + 0.03, 0, 0.2) for a in (-0.34, 0.34) for b in (-0.24, 0.24)], bev=0.01).prism([V(-0.4, -0.3, 0.5), V(-0.4, 0.3, 0.5), V(-0.4, 0, 0.7)], X * 0.8), 184, at=(0.0, 0, 0.735))
    d('roof', lambda q: [q.prism([V(-0.47, e * 0.4, 0.45), V(-0.47, 0, 0.71), V(-0.47, 0, 0.76), V(-0.47, e * 0.4, 0.5)], X * 0.94, 0.008) for e in (-1, 1)])
    d('coal', lambda q: q.cyl(V(-0.1, -0.302, 0.31), 0.1, 0.012, axis=Y, seg=16))
    d('hen', lambda q: K.blend(q, [(V(-0.1, -0.33, 0.29), (0.06, 0.07, 0.065)), (V(-0.1, -0.38, 0.35), (0.04, 0.04, 0.05))], 0.025))
    d('red', lambda q: q.blob(V(-0.1, -0.38, 0.405), (0.012, 0.03, 0.02), seg=7, rings=5))
    d('beak', lambda q: q.cyl(V(-0.1, -0.43, 0.345), 0.012, 0.04, axis=-Y, r2=0.002, seg=5))
    d('wood', lambda q: K.bar(q, V(-0.1, -0.31, 0.2), V(-0.1, -0.66, 0.0), 0.16, 0.02, side=X))
    d('white', lambda q: q.box(V(0.1, -0.32, 0.24), V(0.36, -0.3, 0.4), 0.004))
    txt(d, 'red', 'NIET NAT', (0.23, -0.321, 0.355), -Y, 0.044, 0.01)
    txt(d, 'red', 'MAKEN', (0.23, -0.321, 0.29), -Y, 0.044, 0.01)

    def washes(d):
        d('towel_b', lambda q: q.blob(V(0, 0.012, 0.685), (0.1, 0.095, 0.075), seg=12, rings=7))
        brush(d, (0.17, -0.02, 0.5), (0.1, 0.14, 0.62))
    p, d = street('rainbarrel', 'wood', -1.0, 2.75, (0.32, 0.3), 1.02, lambda q: q.lathe([(0.25, 0.0), (0.31, 0.22), (0.3, 0.5), (0.27, 0.5), (0.27, 0.42)], seg=22), 186, at=(0, 0, 1.02))
    d('iron', lambda q: [K.torus(q, V(0, 0, z), r_, 0.013, seg=22) for z, r_ in ((0.1, 0.282), (0.4, 0.312))])
    d('water', lambda q: q.cyl(V(0, 0, 0.455), 0.268, 0.02, seg=22))
    H_ = K.human(B, p, d.g @ Matrix.Translation(V(0, 0, 0.44)), 'skin_b', legs=None, skin='skin_b', hair=None, arms=((-0.2, -0.16, 0.12), (0.12, -0.05, 0.5)))
    deco(p, 'pink', into(Shape(), lambda q: q.blob(V(0, 0.012, 0.44), (0.1, 0.095, 0.07), seg=12, rings=7), H_))
    d('white', lambda q: [q.blob(V(*v), (0.04,) * 3, seg=7, rings=5) for v in ((0.12, -0.06, 0.98), (0.07, -0.08, 0.95), (-0.12, 0.02, 0.7))])
    # ----- in front: a bench of shoes, a hanging sign, and a frog who sells numbers
    p, d = street('numbers', 'frog', -1.35, -2.55, (0.18, 0.18), 0.62, lambda q: q.cyl(V(0, 0, 0.01), 0.03, 0.02, seg=6), 24, at=(0, 0, 0.62))
    body_, bits, H2 = R.critter('frog', arms=((-0.16, -0.13, 0.32), (0.14, -0.14, 0.28)))
    M = Matrix.Scale(1.05, 4)
    d('frog', lambda q: into(q, body_, M))
    bits(lambda m2, fn, paint=False: d(m2, lambda q: into(q, fn, M), paint))
    d('white', lambda q: q.box(V(-0.36, -0.22, 0.26), V(-0.08, -0.2, 0.5), 0.006))
    txt(d, 'red', '1347', (-0.22, -0.221, 0.41), -Y, 0.085, 0.012)
    txt(d, 'dark', 'NU: 1', (-0.22, -0.221, 0.31), -Y, 0.055, 0.01)
    p, d = plaque(WALL['f', 0], 'storksign', 'iron', V(HX0 + 0.24, HY0 - 0.02, 3.2), -Y, 0.42, 0.42, 0.14, lambda q: q.cyl(V(0, 0, 0.07), 0.15, 0.14, axis=Z, seg=16) and boxes(q, (-0.02, 0.02, -0.02, 0.02, 0.1, 0.72), (-0.02, 0.02, -0.13, 0.0, 0.3, 0.33), (-0.02, 0.02, -0.13, 0.0, 0.62, 0.65)))
    d('gold', lambda q: q.box(V(-0.022, -0.5, 0.2), V(0.022, -0.12, 0.74), 0.01))
    d('white', lambda q: [q.blob(V(e * 0.022, -0.3, 0.45), (0.014, 0.075, 0.12), seg=12, rings=7).tube([V(e * 0.022, -0.27, 0.54), V(e * 0.022, -0.2, 0.58), V(e * 0.022, -0.17, 0.6)], [0.02, 0.018, 0.028], seg=7) for e in (-1, 1)])
    d('red', lambda q: [q.box(V(e * 0.024 - 0.006, -0.185, 0.61), V(e * 0.024 + 0.006, -0.165, 0.71)).box(V(e * 0.024 - 0.006, -0.47, 0.44), V(e * 0.024 + 0.006, -0.37, 0.455)) for e in (-1, 1)])


# ===================================================================== crooked =====================================================================
HOUSE = ('frontwall', 'backwall', 'sidewall', 'bathfront', 'bay', 'bathside', 'bathback', 'gable', 'signboard', 'storksign', 'chimneycap', 'bathfloor', 'atticfloor', 'roofboards', 'tiles', 'ridge', 'dormer', 'chimney', 'nesttub', 'stork', 'bathtub', 'knight', 'rubberduck', 'foam',
         'armour', 'attendant', 'partition', 'hammerer', 'crosslegs', 'sleeper', 'stairs', 'stairman', 'buckets', 'stove', 'cook', 'shoerack', 'footbath', 'bed', 'mother', 'ghost', 'bathtowels', 'duckchest', 'broodhen', 'oldwater', 'cat')


def bent(v):
    """Where a point of the straight house ends up: it leans to the left, thinks better of it on the way up, and its ridge has sagged."""
    s = max(0.0, v.z - SZ)
    th = 0.115 * math.sin(1.15 * s)
    sag = 0.15 * max(0.0, min(1.0, (v.z - 6.2) / 2.25)) * (1 - ((v.y - 0.2) / 2.5) ** 2)
    return V(v.x - 0.1 * (1 - math.cos(1.15 * s)), v.y, v.z + th * (v.x - XC) - sag)


def bent_frame(m):
    """The same for a screw: its place, and its axis square to the bent face."""
    o, r, h = m.translation, m.to_3x3(), 0.01
    x, y = ((bent(o + r @ e * h) - bent(o - r @ e * h)).normalized() for e in (X, Y))
    z = x.cross(y).normalized()
    f = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    f.translation = bent(o)
    return f


def bend():
    """Bends all that belongs to the house, after cutting it finely enough to follow the curve."""
    bpy.context.view_layer.update()
    for o, n in INNER:                                      # loose faces, and some of them came out back to front: they'd shade themselves
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if (o.matrix_world.to_3x3() @ f.normal).dot(n) < 0])
        bm.to_mesh(o.data)
        bm.free()
    done, names = set(), set(HOUSE)
    for p in [o for o in bpy.data.objects if o.parent is None and o.type == 'MESH' and re.sub(r'(?<=[a-z])[0-9.]+$', '', o.name) in names]:
        names.add('*' + re.sub(r'(?<=[a-z])[0-9.]+$', '', p.name))
        todo = [p] + list(p.children_recursive)
        old = {o: o.matrix_world.copy() for o in todo}
        for o in todo:
            m = old[o]
            if o.type == 'EMPTY':
                o.matrix_world = bent_frame(m)
            elif o.type == 'MESH' and o.data.name not in done:
                done.add(o.data.name)
                bm, mi = bmesh.new(), m.inverted()
                bm.from_mesh(o.data)
                bm.transform(m)
                high = max(v.co.z for v in bm.verts) > 6.3
                for ax in (Z, Y) if high else (Z,):             # everywhere at the same heights: paint and what it's on stay together
                    t = [v.co.dot(ax) for v in bm.verts]
                    for k in range(math.ceil(min(t) / 0.42), math.ceil(max(t) / 0.42)):
                        c = k * 0.42 + 0.0137
                        cut_ = [e for e in bm.edges if (e.verts[0].co.dot(ax) - c) * (e.verts[1].co.dot(ax) - c) < 0 and abs((e.verts[0].co - e.verts[1].co).dot(ax)) > 0.24]
                        geom = {f for e in cut_ for f in e.link_faces}
                        geom |= {v for f in geom for v in f.verts} | {e for f in geom for e in f.edges}
                        if geom:
                            bmesh.ops.bisect_plane(bm, geom=list(geom), dist=1e-5, plane_co=ax * c, plane_no=ax)
                for v in bm.verts:
                    v.co = bent(v.co)
                bm.transform(mi)
                bm.to_mesh(o.data)
                bm.free()
                o.data.update()
    missed = sorted(n for n in HOUSE if '*' + n not in names)
    if missed:
        print('not bent, no such part:', missed)


def loosen():
    """Every thing on a floor hides a screw there. If all of those had to be used, none would be left for the foundation: one in three has to."""
    n = 0
    for p in sorted((o for o in bpy.data.objects if o.parent is None and re.match('street|hallfloor|bathfloor|atticfloor|cellarfloor|vaultfloor', o.name)), key=lambda o: o.name):
        for s in sorted((c for c in p.children if c.name.startswith('screw') and c.get('force')), key=lambda c: c.name):
            n += 1
            if n % 3:
                del s['force']


STEPS = [earth, shrews, cellar, pavement, floors, hall_walls, bath_walls, gables, roof, chimney, bathroom, hall, attic, dragon, queue, round_about, burrows, loosen, bend]


# ===================================================================== put it together =====================================================================
for step in STEPS:
    step()

K.fewer_shades(K.FAMILIES + (('white', 'paper'), ('gold', 'beak')))
B.join()
print('faces nobody sees:', K.cull_hidden(), 'and too many:', lighter())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.14, grime=0.09, base=0.95, decal_ao=0.35, grain=GRAIN)
    print('meshes saved:', K.mix_colours(ROOT, 'house'))
B.save(ROOT, 'house')
