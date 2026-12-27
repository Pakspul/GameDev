"""The UFO for Unscrew: the aliens are bringing the cow back. She was too much work.

A flying saucer on three legs in a meadow at night. Klara the cow lived in it for a while and has redecorated: VILLA KLARA 7 has cow patches, curtains,
geraniums, a stove pipe and clogs under its feet. At the foot of the stairs she refuses to get out, two aliens push, and the farmer has to sign for her.
In the wheat it says SORRY. On the left a club has been waiting for a UFO for years, with its telescope the wrong way round; on the right the
hitchhiker from the Mars rover waits for the bus home, and the neighbours' cow has packed her suitcase as well. Behind, a sheep has a trial flight.
Under the glass dome is her living room, under the hull are the cabins and under their floor a cheese cellar. In the soil rabbits throw saucers,
and in the middle sits an alien who has waited there for the breakdown service since 1937. Nothing is static.

Builds the scene from scratch, saves blender/unscrew/ufo.blend and exports games/unscrew/real/ufo.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/ufo.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, or outwards and away from the middle, or down under the foundation: the bowl of the saucer hangs on
screws in its upright rim, above everything that stands under it.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
import bmesh  # noqa: E402
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
import unscrew_rooms as R  # noqa: E402
from unscrew_kit import Fine, Shape, at_, bx, decal, facing, into  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(77)
PI, GAP, D2R = math.pi, 0.007, math.pi / 180
V, X, Y, Z = R.V, R.X, R.Y, R.Z
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'hull': ('#dfe9e2', 0.4, 0.1), 'ring': ('#ef7f9c', 0.5), 'trim': ('#f6c24a', 0.45), 'patch': ('#7a4d3c', 0.7), 'cloth': ('#e8566f', 0.85), 'cloth_b': ('#fff3de', 0.85), 'paperwall': ('#f3b8b6', 0.9), 'floor': ('#c98d5a', 0.8), 'alien': ('#8fd06a', 0.55), 'alien_b': ('#5fb8a8', 0.55), 'beam': ('#b9f59a', 0.3, 0, 0.35, 0.2),
    'grass': ('#5f9e63', 0.95), 'grass_b': ('#477f56', 0.95), 'grass_c': ('#86b86a', 0.95), 'wheat': ('#e9c56a', 0.95), 'wheat_b': ('#c99a48', 0.95), 'soil': ('#8a5f4a', 0.98), 'soil_b': ('#704a3b', 0.98), 'soil_c': ('#a0745a', 0.98), 'rock': ('#b9b0ac', 0.85), 'rock_b': ('#978f92', 0.85), 'foundation': ('#7f8796', 0.9), 'road': ('#6b6f7d', 0.95),
    'cow': ('#fbf3e6', 0.85), 'hide': ('#5a3a30', 0.85), 'hide_b': ('#c0693a', 0.85), 'muzzle': ('#f1b0a6', 0.7), 'horn': ('#e9dcb8', 0.6), 'lens': ('#241f33', 0.15), 'lamp': ('#ffdf94', 0.4, 0, 1.3), 'glow': ('#d8ff7a', 0.4, 0, 1.6), 'glass': ('#d5f3f0', 0.06, 0, 0, 0.16),
    'white': ('#fbf8ef', 0.7), 'black': ('#26252d', 0.5), 'dark': ('#4d4a55', 0.7), 'rubber': ('#4a4650', 0.8), 'steel': ('#c3ccd2', 0.32, 0.45), 'iron': ('#7a828b', 0.5, 0.2), 'gold': ('#f0bb3d', 0.4), 'clog': ('#f5c033', 0.6),
    'wood': ('#c99a62', 0.85), 'wood_b': ('#8f6242', 0.85), 'paper': ('#fdf6e3', 0.9), 'cream': ('#f7e8c8', 0.85), 'red': ('#d8433b', 0.6), 'yellow': ('#fbd04a', 0.6), 'green': ('#58a45c', 0.8), 'blue': ('#3f7fc1', 0.6), 'teal': ('#2f9c95', 0.7), 'plum': ('#87508f', 0.8), 'pink': ('#f3a4ad', 0.75), 'navy': ('#2f3f66', 0.8), 'denim': ('#4d6d9a', 0.85), 'orange': ('#f58a2c', 0.6), 'tin': ('#dfe6ea', 0.2, 0.6), 'cheese': ('#f7c948', 0.6), 'cheese_b': ('#d9503f', 0.55),
    'skin': ('#f1c09a', 0.75), 'skin_b': ('#a5704e', 0.75), 'hair': ('#7a4a2c', 0.9), 'grey': ('#d5d0c8', 0.9), 'mars': ('#e98a4f', 0.7), 'barn': ('#b5483e', 0.85), 'thatch': ('#c9a35a', 0.95), 'wool': ('#fbf4e4', 0.95), 'pale': ('#f6ead6', 0.9),
    'cat': ('#e39a4e', 0.9), 'mouse': ('#b3adab', 0.9), 'mole': ('#5d5560', 0.95), 'rabbit': ('#dccab3', 0.9), 'dog': ('#b98452', 0.9), 'hedgehog': ('#c99a6c', 0.9), 'spine': ('#6e4f3a', 0.9), 'raccoon': ('#9b9aa4', 0.9), 'mask': ('#4a4148', 0.9), 'piglet': ('#f0b3ac', 0.85), 'bear': ('#a8714a', 0.9), 'frog': ('#7dbb52', 0.7), 'bird': ('#8d86a8', 0.8), 'beak': ('#f7a531', 0.5), 'duck': ('#ffd43c', 0.35), 'worm': ('#d9857b', 0.7), 'snail': ('#e8c79a', 0.8), 'shell': ('#c9774a', 0.7), 'car_b': ('#8a4a2e', 0.8), 'china': ('#f4f6f7', 0.25), 'china_b': ('#4a7fc0', 0.4),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
GRAIN = {'grass': ((9, 9, 9), 0.12), 'soil': ((4, 4, 8), 0.16), 'wood': ((9, 9, 2), 0.12), 'wood_b': ((9, 9, 2), 0.12), 'thatch': ((9, 9, 3), 0.14), 'foundation': ((4, 4, 4), 0.1), 'road': ((9, 9, 9), 0.08)}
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
K.letters = lambda sh, text, fr, height, depth=0.03, fat=0.0, spacing=1.0, slant=0.0, curve=2: flat_letters(sh, text, fr, height, depth, fat, spacing, slant, min(curve, 3 if height > 0.19 else 2 if height > 0.068 else 1))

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
    return K.thing(B, name, m, c, half, h, look, None if name in LOOSE else host, turn, **k)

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

def hd(d, m, fn, paint=False):
    """Something on the head of a pet() or a birdie()."""
    return d(m, lambda q: into(q, fn, d.head), paint)

def num(p, c, turn, s, o, h=0.1, m='black', n=-Y):
    """A number or a word on something that stands at c, turned by turn degrees; o is its place there."""
    g = at_(c, turn)
    r = g.to_3x3()
    return words(p, m, s, g @ Vector(o), r @ Vector(n), h)

def fine(q, *b, step=0.3, bev=0.0):
    """A box for a look, cut into a grid for the shading."""
    t = bx(*b, step)
    t.px.bm.free()
    q.bm.from_mesh(mesh_of(t))
    return q

def lighter(ratio=0.45, face=0.0026):
    """Fewer triangles on small round things (heads, frogs, tubes, cushions): nobody sees them. Per loose piece of a mesh: only the ones
    that are smooth all over and finer than need be. Lettering, boxes and big faces stay as they are."""
    n0 = n1 = 0
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or 'proxy' in o.name:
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
# -y is the front, z is up. The saucer stands in the middle and a little back; what is on it is drawn in its own frame U, around its axis and from the
# grass up: angles a go round from the right (0) by the back (90 degrees) and the left to the front (-90). The road is on the right.
GX, GY = 4.75, 3.7                                      # half the ground
G0, G1, GR, GZ = 0.2, 0.45, 1.76, 1.95                  # the foundation, its top, the top of the soil, the top of the grass
YA, YB = -1.25, 1.25                                    # the seams of the ground
XA, XB = -1.6, 1.6
DX = 3.2                                                # the road begins here
U = at_(V(0.0, 0.42, GZ))
U3 = U.to_3x3()
UY = 0.42
SOIL, GROUND, HOLES, FOUND, PARTS = {}, {}, {}, {}, {}
LOOSE = set()                                           # these hide no screw, so that there are some left for the bottom

def ground(x, y):
    return R.host_at(GROUND, x, y)

def stand(name, m, x, y, half, h, look, turn=0.0, host=0, z=GZ, **k):
    """A thing in the meadow."""
    return on(ground(x, y) if host == 0 else host, name, m, V(x, y, z + GAP), half, h, look, turn, **k)

def up(name, m, px, look, mc=0.0, bev=0.0, fr=None):
    """A part of the tricycle: px are its boxes for the screws (x0, x1, y0, y1, z0, z1) or a function(shape), look(shape) draws it, both in U."""
    fr = fr or U
    f = Fine()
    if callable(px):
        into(f.px, px, fr)
    else:
        for x0, x1, y0, y1, z0, z1 in px:
            f.px.box(V(x0, y0, z0), V(x1, y1, z1), 0, fr)
    f.look(lambda q: into(q, look or (lambda s: boxes(s, *px, bev=0.03)), fr))
    p = part(name, m, f, mc, bev=bev)
    PARTS[name] = p

    def d(m2, fn, paint=False):
        o = deco(p, m2, into(Shape(), fn, fr))
        return decal(o) if paint else o
    d.fr = fr
    return p, d

def wall(name, m, *b, look=None, **k):
    """A part that isn't on the tricycle: like up(), but in the world."""
    return up(name, m, [b] if not isinstance(b[0], tuple) else list(b), look, fr=Matrix.Identity(4), **k)

def tb(q, pts, r, n=3, seg=6):
    """A soft line through points."""
    P, rr = K.flowing([V(*p) for p in pts], r, n)
    return rope(q, P, rr, seg)

def being(name, m, c, turn, k, host, look, bits, top, half=(0.17, 0.165), at=None, n=Z, base=0.0, mc=0.0, more=()):
    """Somebody drawn by look(shape) in the part's own colour and by bits(d) for the rest, around the feet at size 1 and looking to -y."""
    M = Matrix.Translation((0, 0, base)) @ Matrix.Scale(k, 4)
    p, d = on(host, name, m, V(*c), (half[0] * k, half[1] * k), base + top * k, lambda q: into(q, look, M), turn, mc=mc,
              at=at if at is not None else (0, 0, base + top * k), n=n, more=more)

    def dk(m2, fn, paint=False, raw=False):
        return d(m2, fn if raw else (lambda q: into(q, fn, M)), paint)
    bits(dk)
    dk.M = M
    return p, dk

def man(name, coat, legs, x, y, turn, h, hair, style, arms, extra=None, host=0, z=GZ, mc=0.0, c=None):
    """Somebody who stands in the meadow. extra(d) dresses them: d(m, fn) draws around their feet at h = 0.72."""
    c = V(x, y, z + GAP)
    h_ = ground(x, y) if host == 0 else host

    def more(p, k):
        def d(m, fn, paint=False):
            o = deco(p, m, into(Shape(), fn, Matrix.Scale(k, 4)))
            return decal(o) if paint else o
        extra(d)
    if h_ is not None and name not in LOOSE:
        anchor(h_, c - Z * GAP, Z)
    return K.folk(B, name, coat, legs, c, turn, h, hair, style, arms, more if extra else None, mc)

def nook(i, name, m, u, half, h, look, turn=0, deep=0.42, **k):
    """A thing in burrow i of the sand: u along it, deep from its back wall. Its screw is in front."""
    fr, v0, t0 = HOLES[i]
    c = fr @ V(u, 0, deep)
    c.z = v0 + GAP + k.pop('z', 0.0)
    t = t0 + turn
    k.setdefault('at', (0, -half[1], 0.18))
    k.setdefault('n', -Y)
    p, d = on(None, name, m, c, half, h, look, t, **k)
    d.w = lambda m2, s, o, sz, **kw: words(p, m2, s, at_(c, t) @ Vector(o), at_(V(0, 0, 0), t).to_3x3() @ -Y, sz, **kw)
    d.c, d.t = c, t
    return p, d

def nook_being(i, name, m, u, look, bits, k=0.8, turn=0, deep=0.42, h=0.31, half=(0.18, 0.165), at=None, n=-Y, z=0.0):
    """Somebody in a burrow, drawn by look and bits around the feet at size 1."""
    M = Matrix.Scale(k, 4)
    p, d = nook(i, name, m, u, (half[0] * k, half[1] * k), h * k, lambda q: into(q, look, M), turn, deep, z=z, at=at or (0, -half[1] * k, 0.18), n=n)
    dk = lambda m2, fn, paint=False: d(m2, lambda q: into(q, fn, M), paint)  # noqa: E731
    bits(dk)
    dk.w, dk.c, dk.t, dk.raw = d.w, d.c, d.t, d
    return p, dk

def lights(p, fr, hu):
    """Lamps along the back wall of a burrow, and shells in its roof."""
    P, _ = K.flowing([V(u, 0.36 - 0.06 * math.cos(3 * PI * u / hu), 0.06) for u in K.span(-hu * 0.72, hu * 0.72, 7)], 0.01, 2)
    deco(p, 'dark', into(Shape(), lambda q: q.tube(P, [0.008] * len(P), seg=4), fr))
    deco(p, 'lamp', into(Shape(), lambda q: [q.blob(V(u, 0.3 - 0.06 * math.cos(3 * PI * u / hu), 0.08), (0.028, 0.04, 0.028), seg=8, rings=6) for u in K.span(-hu * 0.6, hu * 0.6, 5)], fr))

def worm(d, pts, r=0.05, look=(0, -1), m='worm'):
    """A lugworm along a line; the last point is its head, looking along look (x, y)."""
    P, _ = K.flowing([V(*p) for p in pts], r, 5)
    n = len(P)
    d(m, lambda q: q.tube(P, [r * (0.45 if i == 0 else 0.8 if i == 1 else 1.0) * (1.0 if i % 2 else 0.84) for i in range(n)], seg=8).blob(P[-1], (r * 1.35, r * 1.3, r * 1.35), seg=11, rings=8))
    H = Matrix.Translation(P[-1]) @ Matrix.Rotation(math.atan2(look[0], -look[1]), 4, 'Z') @ Matrix.Scale(r / 0.05, 4)
    d('white', lambda q: into(q, lambda s: [s.blob(V(e * 0.025, -0.052, 0.022), (0.021, 0.014, 0.023), seg=8, rings=5) for e in (-1, 1)], H))
    d('black', lambda q: into(q, lambda s: [s.blob(V(e * 0.023, -0.065, 0.02), (0.01, 0.006, 0.012), seg=6, rings=4) for e in (-1, 1)], H))
    return lambda m2, fn: d(m2, lambda q: into(q, fn, H))

# ===================================================================== who's in the meadow =====================================================================
def alien(arms=((-0.2, -0.06, 0.2), (0.2, -0.06, 0.2)), eyes=2, turn=0.0, nod=0.0, legs=True, mouth='smile', lid=None):
    """An alien on three legs, 0.62 high without its feeler, looking to -y: look(shape), bits(d) and the frame of its head."""
    H = Matrix.Translation(V(0, -0.005, 0.44)) @ Matrix.Rotation(turn * D2R, 4, 'Z') @ Matrix.Rotation(nod * D2R, 4, 'X')

    def look(q):
        K.blend(q, [(V(0, 0.01, 0.21), (0.098, 0.088, 0.12)), (V(0, 0, 0.3), (0.06, 0.055, 0.07))], 0.036)
        into(q, lambda s: K.blend(s, [(V(0, 0, 0.015), (0.155, 0.125, 0.11)), (V(0, -0.01, -0.05), (0.1, 0.09, 0.065))], 0.036), H)
        for e, a in zip((-1, 1), arms):
            u, v = V(e * 0.075, 0, 0.29), Vector(a)
            q.tube([u, u.lerp(v, 0.5) + V(e * 0.025, 0, -0.015), v], [0.026, 0.021, 0.02], seg=6).blob(v, (0.034,) * 3, seg=7, rings=5)
        if legs:
            for a in (-50, -130, 90):
                w = V(math.cos(a * D2R), math.sin(a * D2R), 0)
                q.tube([V(0, 0.01, 0.14) + w * 0.04, w * 0.1 + V(0, 0.01, 0.06), w * 0.115 + V(0, 0.01, 0.02)], [0.034, 0.024, 0.022], seg=6).blob(w * 0.13 + V(0, 0.0, 0.017), (0.042, 0.05, 0.018), seg=7, rings=4)

    def bits(d):
        h = lambda m, fn, *a: d(m, lambda q: into(q, fn, H), *a)  # noqa: E731
        d('dark', lambda q: into(q, lambda s: s.tube([V(0, 0.0, 0.11), V(0.01, 0.01, 0.17), V(0.035, 0, 0.215)], [0.009] * 3, seg=5), H))
        h('glow', lambda q: q.blob(V(0.04, 0, 0.23), (0.026,) * 3, seg=8, rings=6))
        if eyes == 'shut':
            h('black', lambda q: [q.tube([V(e * 0.032, -0.122, 0.004), V(e * 0.062, -0.12, -0.012), V(e * 0.092, -0.105, 0.002)], [0.006] * 3, seg=4) for e in (-1, 1)])
        else:
            at = {1: ((0, 0.02, 0.062),), 2: ((-0.062, 0.012, 0.046), (0.062, 0.012, 0.046)), 3: ((-0.086, 0.0, 0.036), (0, 0.032, 0.042), (0.086, 0.0, 0.036))}[eyes]
            y = lambda x: -0.123 * math.sqrt(max(0.05, 1 - (x / 0.16) ** 2))  # noqa: E731
            h('white', lambda q: [q.blob(V(x, y(x) + 0.018, z), (r, r * 0.7, r * 1.08), seg=11, rings=8) for x, z, r in at])
            h('black', lambda q: [q.blob(V(x * 0.94, y(x) + 0.018 - r * 0.6, z - r * 0.04), (r * 0.5, r * 0.18, r * 0.58), seg=8, rings=5) for x, z, r in at])
            if lid:
                h(lid, lambda q: [q.blob(V(x, y(x) + 0.016, z + r * 0.5), (r * 1.1, r * 0.8, r * 0.7), seg=9, rings=6) for x, z, r in at])
        if mouth == 'smile':
            h('black', lambda q: q.tube([V(-0.035, -0.092, -0.056), V(0, -0.1, -0.072), V(0.035, -0.092, -0.056)], [0.006] * 3, seg=4))
        elif mouth == 'o':
            h('black', lambda q: q.blob(V(0, -0.096, -0.066), (0.02, 0.01, 0.024), seg=7, rings=5))
        else:
            h('black', lambda q: q.tube([V(-0.035, -0.09, -0.072), V(0, -0.1, -0.058), V(0.035, -0.09, -0.072)], [0.006] * 3, seg=4))
    return look, bits, H

def ali(name, c, turn=0.0, k=1.0, host=None, m='alien', at=None, n=Z, half=(0.17, 0.165), look_=0.0, mc=0.0, **kw):
    """An alien as a part. Its screw is on its head, beside the feeler: or at at."""
    kw['turn'] = look_
    look, bits, H = alien(**kw)
    p, d = being(name, m, c, turn, k, host, look, bits, 0.56, half, at if at is not None else (0, -0.02, 0.56 * k), n, 0.0, mc)
    d.head = H
    return p, d

def more_alien(d, M, m='alien', **kw):
    """Another alien on a part, drawn in the frame M."""
    look, bits, H = alien(**kw)
    d(m, lambda q: into(q, look, M))
    bits(lambda m2, fn, *a: d(m2, lambda q: into(q, fn, M)))
    return lambda m2, fn: d(m2, lambda q: into(q, lambda s: into(s, fn, H), M))

def pet(name, kind, c, turn=0.0, k=1.0, host=None, **kw):
    if name in LOOSE:
        host = None
    base = kw.get('base', 0.0)
    p, d = R.pet(B, name, kind, c, turn, k, host, **kw)
    d.M = Matrix.Translation((0, 0, base)) @ Matrix.Scale(k, 4)
    return p, d

def cow(brace=False, spot='hide', seed=1, tail=0.0):
    """A cow on four legs, 1.2 high and 1.5 long, looking to -y. brace: she won't go a step further."""
    fy = -0.62 if brace else -0.3
    HD = Matrix.Translation(V(0, -0.72, 1.02)) @ Matrix.Rotation((-14 if brace else 0) * D2R, 4, 'X')

    def look(q):
        K.blend(q, [(V(0, 0.32, 0.72), (0.27, 0.32, 0.26)), (V(0, -0.12, 0.71), (0.265, 0.36, 0.265)), (V(0, -0.45, 0.83), (0.17, 0.2, 0.21)), (V(0, -0.6, 0.94), (0.13, 0.16, 0.16))], 0.055)
        into(q, lambda s: K.blend(s, [(V(0, 0.0, 0.05), (0.15, 0.15, 0.15)), (V(0, -0.13, -0.03), (0.115, 0.13, 0.105))], 0.045), HD)
        for e in (-1, 1):
            q.tube([V(e * 0.16, -0.27, 0.62), V(e * 0.18, (fy - 0.27) / 2, 0.36), V(e * 0.18, fy, 0.08)], [0.105, 0.07, 0.06], seg=9)
            q.tube([V(e * 0.17, 0.42, 0.66), V(e * 0.185, 0.5, 0.36), V(e * 0.18, 0.44 - 0.14 * brace, 0.08)], [0.125, 0.072, 0.06], seg=9)
            into(q, lambda s: s.blob(V(e * 0.215, 0.05, 0.09), (0.1, 0.03, 0.05), seg=9, rings=6), HD)  # noqa: B023
        q.tube([V(0, 0.62, 0.85), V(0.03, 0.72, 0.72), V(0.06 + tail, 0.72, 0.42)], [0.03, 0.022, 0.018], seg=6)

    def bits(d):
        h = lambda m, fn, *a: d(m, lambda q: into(q, fn, HD), *a)  # noqa: E731
        h('muzzle', lambda q: K.blend(q, [(V(0, -0.215, -0.045), (0.125, 0.085, 0.09))], 0.04))
        h('black', lambda q: [q.blob(V(e * 0.05, -0.295, -0.02), (0.018, 0.012, 0.024), seg=7, rings=5) for e in (-1, 1)] and q.tube([V(-0.07, -0.268, -0.095), V(0, -0.29, -0.085 if brace else -0.11), V(0.07, -0.268, -0.095)], [0.008] * 3, seg=4))
        h('horn', lambda q: [q.tube([V(e * 0.08, 0.02, 0.175), V(e * 0.135, 0.01, 0.23), V(e * 0.13, -0.01, 0.3)], [0.032, 0.025, 0.006], seg=7) for e in (-1, 1)])
        r = random.Random(seed)
        ps = [(0.24, 0.3, 0.84, 0.1, 0.2, 0.16), (-0.25, -0.05, 0.76, 0.1, 0.22, 0.17), (0.22, -0.28, 0.68, 0.11, 0.14, 0.15), (-0.2, 0.46, 0.68, 0.14, 0.17, 0.17), (0.06, 0.1, 0.955, 0.17, 0.2, 0.06), (0.13, -0.52, 0.92, 0.09, 0.12, 0.13)]
        d(spot, lambda q: [q.blob(V(x, y, z), (a * r.uniform(0.9, 1.1), b * r.uniform(0.9, 1.1), c), seg=12, rings=7) for x, y, z, a, b, c in ps])
        h(spot, lambda q: q.blob(V(0.075, -0.02, 0.09), (0.095, 0.115, 0.1), seg=12, rings=8) and [q.blob(V(e * 0.24, 0.045, 0.085), (0.085, 0.026, 0.038), seg=8, rings=5) for e in (-1, 1)])
        d('hide', lambda q: [q.cyl(V(e * 0.18, y, 0.045), 0.078, 0.09, seg=12) for e in (-1, 1) for y in (fy, 0.44 - 0.14 * brace)] and q.blob(V(0.06 + tail, 0.72, 0.36), (0.045, 0.045, 0.09), seg=8, rings=6))
        d('muzzle', lambda q: q.blob(V(0, 0.25, 0.48), (0.14, 0.15, 0.09), seg=12, rings=7) and [q.cyl(V(a * 0.07, 0.25 + b * 0.07, 0.385), 0.018, 0.07, seg=6) for a in (-1, 1) for b in (-1, 1)])
    return look, bits, HD

def cow_eyes(h, lid=None):
    h('white', lambda q: [q.blob(V(e * 0.075, -0.115, 0.09), (0.047, 0.035, 0.055), seg=10, rings=7) for e in (-1, 1)])
    h('black', lambda q: [q.blob(V(e * 0.073, -0.145, 0.085), (0.022, 0.012, 0.03), seg=8, rings=5) for e in (-1, 1)])
    if lid:
        h(lid, lambda q: [q.blob(V(e * 0.075, -0.117, 0.115), (0.052, 0.042, 0.04), seg=10, rings=6) for e in (-1, 1)])

def cowly(name, c, turn, k, host, mc=0.0, **kw):
    """A cow as a part, with a screw on her back; her head has a box of its own."""
    look, bits, HD = cow(**kw)
    M = Matrix.Scale(k, 4)
    g = at_(c, turn)
    r = g.to_3x3()
    f = Fine()
    f.px.box(V(-0.27, -0.6, 0) * k, V(0.27, 0.62, 0.985) * k, 0, g).box(V(-0.22, -1.03, 0.85) * k, V(0.22, -0.55, 1.25) * k, 0, g)
    f.look(lambda q: into(q, look, g @ M))
    p = part(name, 'cow', f, mc)
    d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, g @ M)))  # noqa: E731
    bits(d)
    d2 = lambda m, fn, paint=False: d(m, lambda q: into(q, fn, HD), paint)  # noqa: E731
    scr(p, g @ (V(0, 0.2, 0.985) * k), Z, True, mc)
    if host is not None:
        anchor(host, V(c[0], c[1], c[2] - GAP), Z)
    return p, d, d2, g @ M, r

def suitcase(q, w, h, t, o=(0, 0, 0), fr=None):
    """A suitcase that stands on its long side."""
    x, y, z = o
    m = (fr or Matrix.Identity(4)) @ Matrix.Translation(V(x, y, z))
    into(q, lambda s: s.box(V(-w / 2, -t / 2, 0.01), V(w / 2, t / 2, h), 0.025), m)

def case_bits(d, w, h, t, o=(0, 0, 0), fr=None, strap='gold'):
    m = (fr or Matrix.Identity(4)) @ Matrix.Translation(V(*o))
    d(strap, lambda q: into(q, lambda s: [s.box(V(e * w * 0.28 - 0.018, -t / 2 - 0.008, 0.004), V(e * w * 0.28 + 0.018, t / 2 + 0.008, h + 0.008)) for e in (-1, 1)], m))
    d('dark', lambda q: into(q, lambda s: tb(s, [(-0.05, 0, h), (-0.04, 0, h + 0.04), (0.04, 0, h + 0.04), (0.05, 0, h)], 0.01, 2, 5), m))

def flowers(d, spots, ms=('red',), r=0.03, stem='green'):
    """Little round flowers on stalks at spots."""
    for i, m in enumerate(ms):
        d(m, lambda q: [q.blob(V(*s), (r, r, r * 0.8), seg=7, rings=5) for s in spots[i::len(ms)]])  # noqa: B023

def label(d, s, o, n, w, h, size, m='paper', ink='black', t=0.012):
    """A card with lettering on it, flat against something."""
    fr = facing(V(*o), n)
    d(m, lambda q: into(q, lambda b: b.box(V(-w / 2, -h / 2, -0.004), V(w / 2, h / 2, t), 0.004), fr))
    ls = s.split('\n')
    for i, l in enumerate(ls):
        d(ink, lambda q: K.letters(q, l, fr @ Matrix.Translation(V(0, ((len(ls) - 1) / 2 - i) * size * 1.4, t)), size, 0.008, 0.002, 1.05), True)  # noqa: B023

# ===================================================================== the meadow =====================================================================
E = 0.004
XS, YS = (-GX, XA, XB, GX), (-GY, YA, YB, GY)
V0, V1, DP = 0.63, 1.6, 0.84                            # the burrows: from here to there, so deep
BUSY = []
FREE = {                                                # where the screws of the grass are in sight
    (0, 0): ((-4.4, -1.6, 0), (-3.1, -1.5, 0.1)), (1, 0): ((1.25, -1.55, 0), (-0.45, -1.5, 0.05), (0.6, -3.5, 0.15)), (2, 0): ((1.95, -2.65, 0.1), (3.0, -2.7, 0), (1.9, -1.48, 0.2)), (3, 0): ((3.45, -3.45, 0), (4.45, -3.3, 0.1), (3.5, -2.3, 0.2)),
    (0, 1): ((-2.5, 0.3, 0), (-3.0, -0.8, 0.1), (-2.7, 1.0, 0.2)), (1, 1): ((-1.1, 0.6, 0), (1.1, 0.6, 0.05), (-1.1, -0.9, 0.1), (1.1, -0.9, 0.15), (0.0, 0.2, 0.2)), (2, 1): ((2.0, 0.3, 0), (2.85, 0.1, 0.1)), (3, 1): ((3.5, 0.1, 0), (4.5, -0.1, 0.1), (3.5, 1.0, 0.2)),
    (0, 2): ((-2.9, 1.6, 0), (-2.9, 2.55, 0.1), (-2.05, 1.65, 0.2)), (1, 2): ((-0.8, 1.7, 0), (0.8, 1.8, 0.1), (1.38, 2.5, 0.2)), (2, 2): ((2.2, 1.7, 0), (2.95, 3.3, 0.1), (2.9, 1.75, 0.2)), (3, 2): ((4.4, 1.42, 0), (3.6, 3.5, 0.1)),
}
STARS = ((-2.6, 0.5), (-1.7, 1.15), (0.6, 1.1), (1.75, 0.95), (2.45, 1.45), (3.0, 1.35), (3.35, 0.75), (2.75, 0.5), (2.2, 0.35), (1.5, -0.22), (1.55, -1.35), (1.05, -0.24), (-0.9, -0.25), (-1.3, -0.35), (-1.35, -1.45), (-1.95, 0.2))     # the Great Cow

def earth():
    for (x0, x1, y0, y1), p in R.slabs(B, 'foundation', (-GX, 0.0, GX), (-GY, 0.0, GY), G0, G1).items():
        FOUND[x0, x1, y0, y1] = p
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        for u, w in ((1.62, 1.15), (1.62, -1.15), (-1.62, 1.2)):
            scr(p, V(xm + u, ym + w, G0), -Z, True)
        for s in p.children:
            if s.name.startswith('screw'):
                s['force'] = 1
        # seen from below: the sky, with the Great Cow in it
        zz = G0 - 0.05
        inside = lambda a: x0 + 0.12 < a[0] < x1 - 0.12 and y0 + 0.12 < a[1] < y1 - 0.12  # noqa: B023,E731
        q, r = Shape(), Shape()
        for i, a in enumerate(STARS):
            b = STARS[(i + 1) % len(STARS)]
            if inside(a):
                into(q, lambda s: s.prism([V(math.cos(t), math.sin(t), 0) * (0.17 if k % 2 == 0 else 0.07) for k, t in ((k, PI / 5 * k) for k in range(10))], Z * 0.02), Matrix.Translation(V(a[0], a[1], zz - 0.02)))
            n = 13
            for k in range(n):
                u, w = V(*a, zz).lerp(V(*b, zz), k / n), V(*a, zz).lerp(V(*b, zz), (k + 0.55) / n)
                if inside(u) and inside(w) and 0.2 < (u - V(*a, zz)).length and (w - V(*b, zz)).length > 0.2:
                    K.bar(r, u, w, 0.03, 0.014)
        rr = random.Random(int(xm * 10 + ym))
        for _ in range(11):
            a = V(rr.uniform(x0 + 0.3, x1 - 0.3), rr.uniform(y0 + 0.3, y1 - 0.3), zz)
            r.cyl(a, rr.choice((0.02, 0.03, 0.04)), 0.014, seg=5)
        deco(p, 'yellow', q)
        deco(p, 'cream', r)
        for s, o, h in (('GROTE KOE', V(1.7, -2.55, zz), 0.34), ('U BENT HIER', V(-2.6, 2.75, zz), 0.26)):
            if inside(o):
                decal(deco(p, 'cream', K.letters(Shape(), s, K.frame(o, X, -Y, -Z), h, 0.02, 0.003, 1.05, curve=2)))
        if inside((-2.6, 2.75)):
            deco(p, 'red', Shape().prism([V(-2.6 + a, 2.35 + b, zz - 0.02) for a, b in ((0, -0.45), (0.17, -0.12), (0.06, -0.12), (0.06, 0.18), (-0.06, 0.18), (-0.06, -0.12), (-0.17, -0.12))], Z * 0.02))
    lo = G1 + 0.006
    for j in range(3):
        for i in range(3):
            if i == j == 1:
                continue
            a, b, c, d = XS[i] + E * (i > 0), XS[i + 1] - E * (i < 2), YS[j] + E * (j > 0), YS[j + 1] - E * (j < 2)
            f = Fine()
            side = {0: 0, 2: 2}.get(j, 3 if i == 0 else 1)
            L = (b - a) if side in (0, 2) else (d - c)
            fr = K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], side, lo, GR, 0.3, L - 0.3, V0, V1, DP, step=0.1, even=True)
            smooth_burrow(f, fr, (L - 0.6) / 2, (V1 - V0) / 2, DP)
            p = part('soil', 'soil', f)
            SOIL[i, j] = p
            HOLES[i, j] = (fr, V0, {0: 0, 1: 90, 2: 180, 3: -90}[side])
            for s2, o, ex, ln, n in ((0, V(a, c, 0), X, b - a, -Y), (1, V(b, c, 0), Y, d - c, X), (2, V(b, d, 0), -X, b - a, Y), (3, V(a, d, 0), -Y, d - c, -X)):
                if not {0: j == 0, 1: i == 2, 2: j == 2, 3: i == 0}[s2]:
                    continue
                sk = (lambda u, z, ln=ln: 0.2 < u < ln - 0.2) if s2 == side else None
                K.soil_face(B, p, o, ex, ln, n, lo, GR, RND, sk)
                if s2 != side:
                    for u, z, mc in ((0.7, 1.25, 0), (ln - 0.7, 0.95, 0.1)):
                        scr(p, o + ex * u + V(0, 0, z), n, not mc, mc)
                    buried(p, K.frame(o + ex * ln / 2 + V(0, 0, 1.12), ex, Z, ex.cross(Z)), (i, j))
                else:
                    for s in (-1, 1):           # beside the mouth of the burrow
                        o2 = fr @ V(s * (L / 2 - 0.16), 0, DP)
                        scr(p, V(o2.x, o2.y, 0.64 if s < 0 else 1.6), n, s < 0, 0.0 if s < 0 else 0.1)
            lights(p, fr, (L - 0.6) / 2)
            anchor(p, V((a + b) / 2 + (0.5 if i == 0 else -0.65 if i == 2 else 0), (c + d) / 2 + (0.35 if j < 2 else -0.35), GR), Z)
            h = R.host_at(FOUND, (a + b) / 2 + 0.3, (c + d) / 2 + 0.3)
            anchor(h, V((a + b) / 2 + 0.3, (c + d) / 2 + 0.3, G1), Z, 0.1)
    for j in range(3):
        cut = (-GX, XA, XB, DX, GX)
        for i, (x0, x1) in enumerate(zip(cut, cut[1:])):
            a, b, c, d = x0 + E * (i > 0), x1 - E * (i < 3), YS[j] + E * (j > 0), YS[j + 1] - E * (j < 2)
            road = i == 3 and j < 2
            z1 = GZ
            f = bx(a, b, c, d, GR + GAP, z1, 0.3)
            if not road:                        # soft, but flat enough to stand on
                for v in f.bm.verts:
                    if v.co.z > z1 - 0.01:
                        v.co.z -= 0.012 * (0.5 + 0.5 * math.sin(v.co.x * 5.1 + v.co.y * 2.3))
            p = part('road' if road else 'ground', 'road' if road else 'grass', f, bev=0.02)
            GROUND[x0, x1, YS[j], YS[j + 1]] = p
            if road:
                deco(p, 'cream', boxes(Shape(), *[(3.93, 4.02, y, y + 0.42, z1 - 0.004, z1 + 0.006) for y in K.span(-3.55, 0.65, 6) if c < y and y + 0.42 < d]))
                deco(p, 'rock', boxes(Shape(), (a, a + 0.09, c, d, z1 - 0.05, z1 + 0.035), bev=0.012))
            else:                               # the edge of the turf hangs over
                q = Shape()
                rr = random.Random(i * 7 + j)
                for o, ex, ln, n, yes in ((V(a, c, 0), X, b - a, -Y, j == 0), (V(b, d, 0), -X, b - a, Y, j == 2), (V(a, d, 0), -Y, d - c, -X, i == 0), (V(b, c, 0), Y, d - c, X, i == 3)):
                    if yes:
                        pts = [o + ex * ln * t / 26 + Z * (GR + (0.05 if t % 2 else -0.06 - rr.uniform(0, 0.07))) for t in range(27)]
                        q.prism([o + Z * (z1 - 0.02) + ex * 0.01] + pts + [o + ex * (ln - 0.01) + Z * (z1 - 0.02)], n * 0.018)
                if q.bm.verts:
                    deco(p, 'grass_b', q)
            for u, w, mc in FREE.get((i, j), ()):
                scr(p, V(u, w, z1), Z, not mc, mc)
                busy((u, w, 0.12))

def buried(p, fr, key):
    """What the soil keeps, on a face without a burrow: fr has x along the face, y up and z out."""
    d = lambda m, fn: deco(p, m, into(Shape(), fn, fr))  # noqa: E731
    if key == (0, 0):                           # saucers that missed
        for x, y, t, r in ((-0.62, 0.12, 0.3, 0.2), (0.1, -0.2, -0.5, 0.17), (0.7, 0.14, 0.9, 0.19)):
            f2 = Matrix.Translation(V(x, y, 0)) @ Matrix.Rotation(t, 4, 'Z') @ Matrix.Rotation(0.25, 4, 'X')
            d('china', lambda q: into(q, lambda s: s.lathe([(r * 0.5, -0.02), (r, 0.03), (r, 0.042), (r * 0.5, 0.0)], seg=22), f2))  # noqa: B023
            d('china_b', lambda q: into(q, lambda s: K.torus(s, V(0, 0, 0.036), r * 0.9, 0.012, seg=22) and s.cyl(V(0, 0, 0.0), r * 0.32, 0.012, seg=14), f2))  # noqa: B023
        d('china', lambda q: [q.prism([V(x, y, 0), V(x + 0.09, y + 0.02, 0), V(x + 0.05, y + 0.1, 0)], Z * 0.02) for x, y in ((-0.2, 0.25), (0.35, 0.3), (-0.95, -0.25), (0.45, -0.3))])
    elif key == (0, 2):                         # an antenna that somebody lost, and a worm who listens to it
        d('steel', lambda q: K.bar(q, V(-0.7, -0.35, 0), V(0.35, 0.3, 0), 0.04, 0.04, side=Z) and [K.bar(q, V(-0.7 + 1.05 * t, -0.35 + 0.65 * t, 0) + V(-0.12, 0.2, 0) * k, V(-0.7 + 1.05 * t, -0.35 + 0.65 * t, 0) - V(-0.12, 0.2, 0) * k, 0.025, 0.025, side=Z) for t, k in ((0.35, 1.3), (0.6, 1.1), (0.8, 0.9), (0.97, 0.7))])
        d('worm', lambda q: tb(q, [(0.35, -0.32, 0.0), (0.5, -0.2, 0.05), (0.66, -0.3, 0.05), (0.78, -0.12, 0.05), (0.72, 0.06, 0.07)], 0.05, 4, 8) and q.blob(V(0.71, 0.1, 0.075), (0.07, 0.07, 0.06), seg=11, rings=8))
        d('white', lambda q: [q.blob(V(0.71 + e * 0.028, 0.12, 0.125), (0.022, 0.024, 0.014), seg=8, rings=5) for e in (-1, 1)])
        d('black', lambda q: [q.blob(V(0.71 + e * 0.025, 0.125, 0.138), (0.01, 0.012, 0.007), seg=6, rings=4) for e in (-1, 1)] and K.torus(q, V(0.71, 0.1, 0.07), 0.085, 0.012, axis=Z, seg=16, a0=0, a1=180) and [q.blob(V(0.71 + e * 0.085, 0.1, 0.075), (0.025, 0.035, 0.03), seg=7, rings=5) for e in (-1, 1)])
    elif key == (2, 0):                         # a bone, much too big, and the cow bell she lost as a calf
        d('cream', lambda q: tb(q, [(-0.7, -0.15, 0), (-0.2, -0.08, 0.02), (0.3, 0.05, 0)], 0.075, 4, 9) and [q.blob(V(x, y, 0), (0.12, 0.11, 0.07), seg=11, rings=7) for x, y in ((-0.78, -0.08), (-0.74, -0.26), (0.36, 0.15), (0.41, -0.01))])
        d('gold', lambda q: into(q, lambda s: s.lathe([(0.12, 0.0), (0.115, 0.03), (0.085, 0.14), (0.05, 0.19), (0.0, 0.2)], seg=16), Matrix.Translation(V(0.7, 0.2, -0.02)) @ Matrix.Rotation(2.4, 4, 'Z') @ Matrix.Rotation(-PI / 2, 4, 'X')))
        d('rock', lambda q: [q.blob(V(x, y, 0), (0.06, 0.045, 0.04), seg=8, rings=5) for x, y in ((0.1, 0.32), (0.75, -0.3), (-0.4, 0.28))])
    else:                                       # carrots, from below, and who pulls at them
        for x, h in ((-0.75, 0.5), (-0.45, 0.62), (-0.1, 0.42), (0.3, 0.55)):
            d('orange', lambda q: q.cyl(V(x, 0.62 - h / 2, 0.0), 0.012, h, r2=0.075, seg=10))  # noqa: B023
            d('soil_b', lambda q: [K.torus(q, V(x, 0.62 - h * t, 0.0), 0.075 - 0.063 * t, 0.007, seg=10) for t in (0.2, 0.45, 0.7)])  # noqa: B023
        look, bits, _ = R.critter('mouse', ((-0.06, -0.1, 0.62), (0.06, -0.1, 0.62)), True, 'open', 'pale')
        M = Matrix.Translation(V(-0.1, -0.52, 0.0)) @ K.frame(V(0, 0, 0), X, -Z, Y) @ Matrix.Scale(0.85, 4)
        d('mouse', lambda q: into(q, look, M))
        bits(lambda m, fn: d(m, lambda q: into(q, fn, M)))
        d('cream', lambda q: [tb(q, [(0.55, 0.55, 0), (0.6 + 0.06 * k, 0.2, 0.01), (0.55 + 0.13 * k, -0.15 - 0.1 * k, 0)], [0.025, 0.015, 0.004], 3, 5) for k in range(3)])

def busy(*spots):
    BUSY.extend(spots)

def meadow():
    """Tufts, flowers and fireflies wherever nothing stands."""
    r = random.Random(17)
    free = lambda x, y, s: all((x - a) ** 2 + (y - b) ** 2 > (c + s) ** 2 for a, b, c in BUSY)  # noqa: E731
    S = {}
    for _ in range(1500):
        x, y = r.uniform(-GX + 0.12, GX - 0.12), r.uniform(-GY + 0.12, GY - 0.12)
        if (x > DX - 0.1 and y < YB + 0.05) or not free(x, y, 0.04) or min(abs(x - a) for a in (XA, XB, DX)) < 0.06 or min(abs(y - a) for a in (YA, YB)) < 0.06:
            continue
        S.setdefault(ground(x, y), []).append(V(x, y, GZ - 0.01))
    for p, s in S.items():
        s = s[:26]
        deco(p, 'grass_c', K.tufts(Shape(), s[::2], r, (0.09, 0.2), 5, 0.014, 0.05))
        deco(p, 'grass_b', K.tufts(Shape(), s[1::2], r, (0.09, 0.18), 5, 0.014, 0.05))
        st, w, y, g = Shape(), Shape(), Shape(), Shape()
        for k, o in enumerate(s[:11]):
            o = o + V(r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05), 0)
            h = r.uniform(0.12, 0.22)
            if k % 4 == 3:                      # a firefly on its stalk
                h *= 1.9
                st.cyl(o + Z * h / 2, 0.006, h, seg=4)
                g.blob(o + Z * (h + 0.02), (0.022, 0.022, 0.03), seg=7, rings=5)
                continue
            st.cyl(o + Z * h / 2, 0.006, h, seg=4)
            w.blob(o + Z * h, (0.036, 0.036, 0.012), seg=7, rings=4)
            y.blob(o + Z * (h + 0.01), (0.015, 0.015, 0.012), seg=6, rings=4)
        for m, q in (('grass_b', st), ('white' if r.random() < 0.6 else 'pink', w), ('yellow', y), ('glow', g)):
            if q.bm.verts:
                deco(p, m, q)

# ===================================================================== the saucer =====================================================================
RIM, ZR0, ZR1, ZT, RI = 3.02, 2.13, 2.55, 3.262, 1.66   # the ring's radius, its bottom and top, the top of the hull, the hull's inner edge
ZD = 2.12                                               # the floor of the cabins
RD, ZC = 1.46, 3.27                                     # the glass dome

def zt(r):
    """The height of the hull at radius r."""
    return ZT - (ZT - ZR1 - 0.006) * min(max((r - RI) / (2.92 - RI), 0.0), 1.0) ** 1.7

def zb(r):
    """The height of the bowl's outside at radius r."""
    return 1.28 + 0.52 * min(max((r - 0.42) / 2.3, 0.0), 1.0) ** 1.8

def pt(a, r, z):
    return U @ V(r * math.cos(a), r * math.sin(a), z)

def out(a):
    return V(math.cos(a), math.sin(a), 0)

def HF(a, r, d=0.0):
    """The hull: angle and radius -> point, normal."""
    s = (zt(r + 0.004) - zt(r - 0.004)) / 0.008
    n = (out(a) * -s + Z).normalized()
    return pt(a, r, zt(r)) + n * d, n

def BF(a, r, d=0.0):
    """The same for the underside of the bowl."""
    s = (zb(r + 0.004) - zb(r - 0.004)) / 0.008
    n = (out(a) * s - Z).normalized()
    return pt(a, r, zb(r)) + n * d, n

def sector(name, m, loop, a0, a1, px=None, mc=0.0, bev=0.0, st=0.24, pst=0.26):
    f = Fine()
    K.sweep(f, loop, a0 + 0.0018, a1 - 0.0018, pt, st, None, px, pst)
    p = part(name, m, f, mc, bev=bev)
    return p, (lambda m2, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m2, into(Shape(), fn, U))))

def blotch(d, m, F, a, r, s, seed, lift=0.007):
    """A cow patch painted on a surface F(angle, radius), about s big."""
    rr = random.Random(seed)
    k = [rr.uniform(0, 2 * PI) for _ in range(3)]
    R_ = lambda t: s * (1 + 0.22 * math.sin(2 * t + k[0]) + 0.15 * math.sin(3 * t + k[1]) + 0.07 * math.sin(5 * t + k[2]))  # noqa: E731
    d(m, lambda q: into(q, lambda b: K.skin(b, lambda u, t: F(a + u * R_(t) * math.cos(t) / r, r + u * R_(t) * math.sin(t) * 0.8), (0.004, 1.0), (0, 2 * PI), (2, 20 if s > 0.2 else 14), lift), U.inverted()), True)

def swing(d, m, s, a, r, z, h, depth=0.03):
    """Lettering round the ring."""
    t = K.letters(Shape(), s, Matrix.Identity(4), h, depth, 0.004, 1.06)
    K.bend(t, lambda v: V((r + v.z) * math.cos(a + v.x / r), (r + v.z) * math.sin(a + v.x / r), z + v.y))
    d(m, lambda q: q.bm.from_mesh(mesh_of(t)), True)

def legs():
    for k, A in enumerate((-150, -30, 90)):
        a = A * D2R
        L = U @ Matrix.Rotation(a, 4, 'Z')
        f = Fine()
        into(f.px, lambda q: K.bar(q, V(2.04, 0, 1.4), V(2.42, 0, 0.16), 0.24, 0.24) and q.box(V(2.2, -0.19, 0), V(2.86, 0.19, 0.2), 0), L)

        def look(q):
            q.tube([V(2.0, 0, 1.44), V(2.2, 0, 0.8), V(2.42, 0, 0.12)], [0.1, 0.085, 0.075], seg=14)
            q.cyl(V(2.02, 0, 1.4), 0.17, 0.12, axis=V(-0.3, 0, 1), seg=18, bev=0.02)
        f.look(lambda q: into(q, look, L))
        p = part('leg', 'steel', f)
        d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, L)))  # noqa: B023,E731
        at = lambda t: V(2.0, 0, 1.44).lerp(V(2.42, 0, 0.12), t)  # noqa: E731
        ax = V(0.42, 0, -1.32).normalized()
        for m, e in (('cloth', 0), ('cloth_b', 1)):   # she knitted leg warmers
            d(m, lambda q: [q.cyl(at(0.42 + 0.075 * j), 0.13 + 0.012 * math.sin(j), 0.098, axis=ax, seg=14, bev=0.0) for j in range(e, 6, 2)])  # noqa: B023
        d('cloth', lambda q: K.torus(q, at(0.38), 0.13, 0.03, axis=ax, seg=16) and K.torus(q, at(0.83), 0.135, 0.03, axis=ax, seg=16))
        # and a clog for its foot
        d('clog', lambda q: K.blend(q, [(V(2.4, 0, 0.1), (0.2, 0.15, 0.11)), (V(2.62, 0, 0.09), (0.16, 0.14, 0.09)), (V(2.79, 0, 0.13), (0.07, 0.05, 0.06))], 0.045))
        d('red', lambda q: q.blob(V(2.63, 0, 0.165), (0.05, 0.05, 0.025), seg=9, rings=5) and [q.blob(V(2.63 + 0.06 * math.cos(t), 0.075 * math.sin(t), 0.152), (0.022, 0.022, 0.02), seg=6, rings=4) for t in K.span(0, 2 * PI, 6)[:-1]])
        d('wood_b', lambda q: K.torus(q, V(2.42, 0, 0.18), 0.115, 0.016, axis=V(0.1, 0, 1), seg=16))
        n = V(1.32, 0, 0.42).normalized()
        r3 = L.to_3x3()
        scr(p, L @ (at(0.24) + n * 0.12), r3 @ n, True)
        c = L @ V(2.5, 0, 0)
        anchor(ground(c.x, c.y), V(c.x, c.y, GZ), Z)
        busy((c.x, c.y, 0.42))
        PARTS['leg%d' % k] = p

def bowl():
    f = Fine()
    f.px.cyl(U @ V(0, 0, 1.36), 0.408, 0.24, seg=20)
    f.look(lambda q: into(q, lambda s: s.lathe([(0.0, 1.2), (0.3, 1.2), (0.408, 1.27), (0.408, 1.47), (0.36, 1.48), (0.0, 1.48)], seg=36), U))
    p = part('hub', 'trim', f)
    d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, U)))  # noqa: E731
    d('glow', lambda q: q.lathe([(0.0, 1.14), (0.18, 1.155), (0.26, 1.2), (0.0, 1.22)], seg=26))
    d('dark', lambda q: K.torus(q, V(0, 0, 1.2), 0.27, 0.03, seg=28))
    scr(p, U @ V(0.0, 0.2, 1.48), Z, True)
    PARTS['hub'] = p
    rs = K.span(0.414, 2.72, 9)
    loop = [(r, zb(r)) for r in rs] + [(2.72, 2.12), (2.58, 2.12), (2.58, 1.95)] + [(r - 0.02, zb(r) + 0.14) for r in reversed(rs[1:-1])] + [(0.414, 1.42)]
    ps = [rs[0], rs[3], rs[6], rs[9]]
    px = [(r, zb(r)) for r in ps] + [(2.72, 2.12), (2.58, 2.12), (2.58, 1.95)] + [(r - 0.02, zb(r) + 0.14) for r in reversed(ps[1:-1])] + [(0.414, 1.42)]
    for k, A in enumerate((-90, 30, 150)):
        a = A * D2R
        p, d = sector('bowl', 'hull', loop, a - PI / 3, a + PI / 3, px)
        PARTS['bowl%d' % k] = p
        for e, mc in ((-1, 0), (1, 0.1)):
            scr(p, pt(a + e * 0.62, 2.72, 1.955), out(a + e * 0.62), not mc, mc)
        anchor(p, pt(a, 2.655, 2.12), Z)
        anchor(p, pt(a + 0.8, 2.655, 2.12), Z, 0.2)
        d('trim', lambda q: rope(q, [V(2.745 * math.cos(t), 2.745 * math.sin(t), 1.82) for t in K.span(a - PI / 3 + 0.02, a + PI / 3 - 0.02, 20)], 0.028, 6))  # noqa: B023
        for i, (u, r, s) in enumerate(((-0.72, 1.75, 0.3), (0.55, 2.25, 0.32), (0.1, 2.35, 0.2), (-0.35, 1.1, 0.16), (0.8, 1.35, 0.2))):
            if k == 0 and abs(u) < 0.36 * 2.0 / r:
                continue
            blotch(d, 'patch', BF, a + u, r, s, k * 10 + i)
        if k == 0:                              # the door
            d('dark', lambda q: into(q, lambda b: K.skin(b, lambda x, r: BF(a + x / r, r), (-0.42, 0.42), (1.12, 2.22), (3, 4), 0.012), U.inverted()))
            d('lamp', lambda q: into(q, lambda b: K.skin(b, lambda x, r: BF(a + x / r, r), (-0.34, 0.34), (1.2, 2.14), (3, 4), 0.02), U.inverted()))
        else:                                   # pipes, and an exhaust she put in a net of flowers
            d('steel', lambda q: [q.cyl(V(1.5 * math.cos(a + u), 1.5 * math.sin(a + u), zb(1.5) - 0.02), 0.15, 0.1, r2=0.11, seg=18) for u in (-0.32, 0.32)])  # noqa: B023
            d('dark', lambda q: [q.cyl(V(1.5 * math.cos(a + u), 1.5 * math.sin(a + u), zb(1.5) - 0.066), 0.115, 0.012, seg=16) for u in (-0.32, 0.32)])  # noqa: B023

def stairs():
    a, b = V(0, -1.56, 1.28), V(0, -2.86, 0.04)
    t = (b - a).normalized()
    n = V(0, t.z, -t.y)
    f = Fine()
    into(f.px, lambda q: K.bar(q, a, b, 0.72, 0.13, side=X), U)

    def look(q):
        for e in (-1, 1):
            K.bar(q, a + X * e * 0.34, b + X * e * 0.34, 0.05, 0.17, side=X)
        for j in range(8):
            c = a.lerp(b, (j + 0.6) / 8.2)
            boxes(q, (-0.33, 0.33, c.y - 0.1, c.y + 0.1, c.z - 0.02, c.z + 0.02), bev=0.008)
    f.look(lambda q: into(q, look, U))
    p = part('stairs', 'steel', f)
    d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, U)))  # noqa: E731
    d('cloth', lambda q: [boxes(q, (-0.22, 0.22, c.y - 0.105, c.y + 0.1, c.z + 0.02, c.z + 0.034)) for c in (a.lerp(b, (j + 0.6) / 8.2) for j in range(8))])
    d('trim', lambda q: [tb(q, [V(e * 0.36, 0, 0) + a + n * 0.05, V(e * 0.36, 0, 0) + a.lerp(b, 0.12) + Z * 0.42, V(e * 0.36, 0, 0) + a.lerp(b, 0.86) + Z * 0.42, V(e * 0.36, 0, 0) + b + n * 0.05], 0.022, 4, 7) for e in (-1, 1)] and [q.cyl(V(e * 0.36, 0, 0.2) + a.lerp(b, u), 0.014, 0.42, seg=6) for e in (-1, 1) for u in (0.35, 0.6)])
    flowers(d, [V(e * 0.4, 0.0, 0.42) + a.lerp(b, u) for e in (-1, 1) for u in K.span(0.16, 0.84, 6)], ('red', 'yellow', 'white'), 0.036)
    scr(p, U @ (a.lerp(b, 0.62) + n * 0.065), U3 @ n, True)
    busy((0, -2.3, 0.45))

def cabins_floor():
    loop = [(0.4, 1.99), (2.44, 1.99), (2.44, ZD), (0.4, ZD)]
    for k, A in enumerate((-30, 90, 210)):
        a = A * D2R
        p, d = sector('deck', 'floor', loop, a - PI / 3, a + PI / 3, bev=0.012)
        PARTS['deck%d' % k] = p
        d('wood_b', lambda q: [K.bar(q, V(r0 * math.cos(t), r0 * math.sin(t), ZD + 0.001), V(2.42 * math.cos(t), 2.42 * math.sin(t), ZD + 0.001), 0.012, 0.006) for j, t in enumerate(K.span(a - PI / 3, a + PI / 3, 14)[1:-1]) for r0 in (0.9 if j % 2 else 1.5,)])  # noqa: B023
        d('wood_b', lambda q: rope(q, [V(1.62 * math.cos(t), 1.62 * math.sin(t), ZD) for t in K.span(a - PI / 3 + 0.01, a + PI / 3 - 0.01, 18)], 0.007, 4))  # noqa: B023
        for e, mc in ((-0.42 if k == 0 else -0.55, 0.0), (0.55, 0.2)):
            scr(p, pt(a + e, 2.28, ZD), Z, not mc, mc)

def ring():
    loop = [(2.48, ZR0), (2.88, ZR0), (3.0, ZR0 + 0.05), (RIM, ZR0 + 0.12), (RIM, ZR1 - 0.12), (3.0, ZR1 - 0.04), (2.94, ZR1), (2.48, ZR1)]
    px = [(2.48, ZR0), (RIM, ZR0), (RIM, ZR1), (2.48, ZR1)]
    WORDS = {-90: ('VILLA KLARA 7', 0.25), -30: ('PAS OP: KOE', 0.23), 30: ('MELK ERIN', 0.22), 90: ('LEERLING', 0.25), 150: ('NIET ALLEEN', 0.23), -150: ('OP BEZOEK', 0.23)}
    for A, (s, h) in WORDS.items():
        a = A * D2R
        p, d = sector('ring', 'ring', loop, a - PI / 6, a + PI / 6, px, bev=0.012)
        PARTS['ring%d' % A] = p
        swing(d, 'cream', s, a, RIM - 0.006, (ZR0 + ZR1) / 2 - 0.035, h * 0.92)
        for e, mc in ((-1, 0), (1, 0.05)):
            scr(p, pt(a + e * 0.415, RIM, (ZR0 + ZR1) / 2 - 0.035), out(a + e * 0.415), not mc, mc)
        for m, j0 in (('lamp', 0), ('glow', 1)):
            d(m, lambda q: [q.blob(V(2.9 * math.cos(t), 2.9 * math.sin(t), ZR0 - 0.005), (0.06, 0.06, 0.05), seg=10, rings=6) for t in K.span(a - PI / 6 + 0.06, a + PI / 6 - 0.06, 7)[j0::2]])  # noqa: B023
        # lace along the edge
        d('cloth_b', lambda q: [q.cyl(V((RIM + 0.004) * math.cos(t), (RIM + 0.004) * math.sin(t), ZR1 - 0.03), 0.055, 0.014, axis=out(t), seg=9) for t in K.span(a - PI / 6 + 0.045, a + PI / 6 - 0.045, 13)])  # noqa: B023

def porthole(d, a, r=2.36):
    """A round window with curtains, and geraniums under it."""
    o, n = HF(a, r)
    f = K.frame(o, V(-math.sin(a), math.cos(a), 0), n.cross(V(-math.sin(a), math.cos(a), 0)), n)
    g = U.inverted() @ f
    e = lambda m, fn: d(m, lambda q: into(q, fn, g))  # noqa: E731
    e('trim', lambda q: K.torus(q, V(0, 0, 0.03), 0.235, 0.042, seg=22, ring=6))
    e('lamp', lambda q: q.cyl(V(0, 0, 0.018), 0.225, 0.03, seg=24))
    for s in (-1, 1):
        e('cloth', lambda q: q.prism([V(s * 0.21, 0.1, 0.034), V(s * 0.12, 0.2, 0.034), V(0, 0.225, 0.034), V(s * 0.04, 0.15, 0.034), V(s * 0.12, 0.05, 0.034), V(s * 0.18, -0.12, 0.034), V(s * 0.225, -0.03, 0.034)], Z * 0.016))  # noqa: B023
    e('wood_b', lambda q: boxes(q, (-0.012, 0.012, -0.22, 0.2, 0.03, 0.04), (-0.2, 0.2, -0.05, -0.027, 0.03, 0.04)))
    c = V((r + 0.31) * math.cos(a), (r + 0.31) * math.sin(a), zt(r + 0.31))
    b = Matrix.Translation(c) @ Matrix.Rotation(a + PI / 2, 4, 'Z')
    w = lambda m, fn: d(m, lambda q: into(q, fn, b))  # noqa: E731
    w('cloth_b', lambda q: boxes(q, (-0.27, 0.27, -0.09, 0.09, -0.05, 0.14), bev=0.012))
    rr = random.Random(int(a * 100))
    P = [V(rr.uniform(-0.25, 0.25), rr.uniform(-0.09, 0.09), rr.uniform(0.17, 0.27)) for _ in range(15)]
    w('green', lambda q: [q.blob(V(x, 0, 0.16), (0.075, 0.09, 0.05), seg=8, rings=5) for x in (-0.2, -0.07, 0.07, 0.2)])
    w('red', lambda q: [q.blob(v, (0.036, 0.036, 0.032), seg=7, rings=5) for v in P[::2]])
    w('pink' if a > 0 else 'white', lambda q: [q.blob(v, (0.034, 0.034, 0.03), seg=7, rings=5) for v in P[1::2]])

HULL = {}

def hull():
    rs = K.span(RI, 2.92, 8)

    def inner(r):
        s = (zt(r + 0.004) - zt(r - 0.004)) / 0.008
        k = 0.13 / math.sqrt(1 + s * s)
        return r + s * k, zt(r) - k
    I = [inner(r) for r in rs]
    I = [(max(r, RI), z) for r, z in I if z > ZR1 + 0.03]
    loop = [(r, zt(r)) for r in rs] + [(2.78, ZR1 + 0.006)] + list(reversed(I))
    px = [(r, zt(r)) for r in rs[::2]] + [(2.78, ZR1 + 0.006)] + list(reversed(I[::2]))
    for A in (-120, -60, 0, 60, 120, 180):
        a = A * D2R
        p, d = sector('hull', 'hull', loop, a - PI / 6, a + PI / 6, px)
        HULL[A] = (p, d)
        PARTS['hull%d' % A] = p
        porthole(d, a)
        for u, r, s in ((-0.34, 2.12, 0.29), (0.34, 2.5, 0.3), (0.3, 1.94, 0.17), (-0.36, 2.72, 0.15), (0.05, 1.86, 0.13)):
            if A == -120 and u > 0 and r > 2.3:   # this one is being scrubbed off
                continue
            blotch(d, 'patch', HF, a + u * (1 if (A // 60) % 2 else -1), r, s, A + int(r * 10))
        for e, mc in ((-1, 0), (1, 0.15)):
            o, n = HF(a + e * (0.36 if A or e > 0 else 0.4), 2.2) if (A, e) != (0, 1) else HF(0.19, 2.12)
            scr(p, o, n, not mc, mc)
        anchor(p, pt(a, 1.725, zt(1.725)), Z, 0.05)
    # the floor of the living room, and what it hangs in
    for e in (-1, 1):
        f = Fine()
        P = [V(1.65 * math.cos(t), 1.65 * math.sin(t), 3.13) for t in K.span(PI / 2 * (1 - e) - PI / 2 + 0.003, PI / 2 * (1 - e) + PI / 2 - 0.003, 14)]
        into(f.px, lambda q: q.prism(P[::2], Z * 0.132), U)  # noqa: B023
        f.look(lambda q: into(q, lambda s: s.prism(P, Z * 0.132, 0.012), U))  # noqa: B023
        p = part('salon', 'floor', f)
        PARTS['salon%d' % e] = p
        d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, U)))  # noqa: B023,E731
        # a rug she crocheted
        for i, (m, r) in enumerate((('cloth', 0.98), ('cloth_b', 0.82), ('cloth', 0.62), ('cloth_b', 0.42), ('cloth', 0.24))):
            d(m, lambda q: into(q, lambda s: s.prism([V(e * (0.004 + r * math.sin(t)), -r * math.cos(t), 0) for t in K.span(0.0, PI, 16)], Z * 0.006), Matrix.Translation(V(0, 0, 3.262 + 0.0015 * i))), True)  # noqa: B023
        scr(p, U @ (V(-0.2, 1.1, 3.262) if e < 0 else V(0.35, -1.1, 3.262)), Z, False, 0.1)
        scr(p, U @ (V(-0.76, -0.55, 3.262) if e < 0 else V(0.95, -0.35, 3.262)), Z, False, 0.2)
    # the collar
    loop = [(1.5, 3.268), (1.74, 3.268), (1.9, 3.235), (1.93, 3.33), (1.88, 3.44), (1.8, 3.47), (1.5, 3.47)]
    px = [(1.5, 3.268), (1.76, 3.268), (1.92, 3.235), (1.92, 3.47), (1.5, 3.47)]
    for k, A in enumerate((-90, 30, 150)):
        a = A * D2R
        p, d = sector('collar', 'trim', loop, a - PI / 3, a + PI / 3, px, bev=0.012)
        for e, mc in ((-1, 0), (1, 0.1)):
            scr(p, pt(a + e * 0.75, 1.7, 3.47), Z, not mc, mc)
        d('cloth_b', lambda q: [q.blob(V(1.93 * math.cos(t), 1.93 * math.sin(t), 3.31), (0.05, 0.05, 0.05), seg=9, rings=6) for t in K.span(a - PI / 3 + 0.06, a + PI / 3 - 0.06, 14)])  # noqa: B023
        d('cloth', lambda q: rope(q, [V(1.905 * math.cos(t), 1.905 * math.sin(t), 3.4 - 0.035 * abs(math.sin(t * 9))) for t in K.span(a - PI / 3 + 0.02, a + PI / 3 - 0.02, 44)], 0.014, 5))  # noqa: B023

def dome():
    ph = K.span(0.0, 74 * D2R, 9)
    prof = lambda k, d: ((RD - d) * math.cos(k), ZC + (1.42 - d) * math.sin(k))  # noqa: E731
    loop = [prof(k, 0) for k in ph] + [prof(k, 0.05) for k in reversed(ph)]
    px = [prof(k, 0) for k in ph[::3]] + [prof(k, 0.05) for k in reversed(ph[::3])]
    for A in (-135, -45, 45, 135):
        a = A * D2R
        p, d = sector('dome', 'glass', loop, a - PI / 4, a + PI / 4, px, st=0.2, pst=0.3)
        d('trim', lambda q: [rope(q, [V((prof(k, -0.012)[0]) * math.cos(a + e * (PI / 4 - 0.022)), prof(k, -0.012)[0] * math.sin(a + e * (PI / 4 - 0.022)), prof(k, -0.012)[1]) for k in ph], 0.026, 6) for e in (-1, 1)] and rope(q, [V(1.475 * math.cos(t), 1.475 * math.sin(t), 3.5) for t in K.span(a - PI / 4 + 0.02, a + PI / 4 - 0.02, 12)], 0.026, 6))  # noqa: B023
        for e, mc in ((-1, 0), (1, 0.1)):
            k = 0.4
            t = a + e * 0.52
            r, z = prof(k, 0)
            n = (out(t) * math.cos(k) + Z * math.sin(k)).normalized()
            o = pt(t, r, z)
            deco(p, 'trim', Shape().cyl(o + n * 0.004, 0.12, 0.04, axis=n, seg=16))
            scr(p, o + n * 0.024, n, not mc, mc)
    f = Fine()
    f.px.cyl(U @ V(0, 0, 4.71), 0.47, 0.14, seg=18)
    f.look(lambda q: into(q, lambda s: s.lathe([(0.0, 4.64), (0.4, 4.625), (0.47, 4.64), (0.47, 4.69), (0.4, 4.74), (0.2, 4.78), (0.0, 4.79)], seg=36), U))
    p = part('lid', 'ring', f)
    d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, U)))  # noqa: E731
    d('trim', lambda q: K.torus(q, V(0, 0, 4.66), 0.475, 0.03, seg=36))
    d('dark', lambda q: q.cyl(V(0, 0.05, 5.0), 0.02, 0.5, seg=8).blob(V(0, 0.05, 4.8), (0.07, 0.07, 0.05), seg=10, rings=6))
    d('gold', lambda q: K.bar(q, V(-0.42, 0.05, 5.1), V(0.42, 0.05, 5.1), 0.022, 0.022) and q.prism([V(0.42, 0.04, 5.17), V(0.42, 0.04, 5.03), V(0.55, 0.04, 5.1)], Y * 0.02))
    W = [(-0.3, 5.42), (-0.22, 5.46), (0.2, 5.47), (0.24, 5.56), (0.27, 5.5), (0.36, 5.49), (0.45, 5.38), (0.42, 5.32), (0.3, 5.36), (0.22, 5.3), (0.2, 5.12), (0.14, 5.12), (0.13, 5.24), (-0.15, 5.24), (-0.17, 5.12), (-0.23, 5.12), (-0.25, 5.3), (-0.33, 5.2), (-0.31, 5.38)]
    d('gold', lambda q: q.prism([V(x, 0.035, z) for x, z in W], Y * 0.03, 0.006))
    scr(p, U @ V(0.0, -0.26, 4.78), Z, True)
    return p

def onhull():
    """Who and what is on the roof."""
    def spot(a, r):
        o, n = HF(a * D2R, r)
        return o, n

    def perch(name, m, a, r, half, h, look, turn, **k):
        """A thing on the slope, on a little level step."""
        o, n = spot(a, r)
        c = o + Z * 0.02
        f = Fine()
        g = at_(c, turn)
        f.px.box(V(-half[0], -half[1], 0.03), V(half[0], half[1], h), 0, g)
        f.look(lambda q: into(q, look, g))
        p = part(name, m, f)
        d = lambda m2, fn, paint=False: (lambda x: decal(x) if paint else x)(deco(p, m2, into(Shape(), fn, g)))  # noqa: E731
        d.g = g
        scr(p, g @ Vector(k.get('at') or (0, 0, h)), g.to_3x3() @ Vector(k.get('n') or Z), True)
        return p, d
    # the stove pipe
    p, d = perch('stovepipe', 'iron', 152, 2.0, (0.16, 0.16), 0.93, lambda q: q.cyl(V(0, 0, 0.36), 0.085, 0.85, seg=16).lathe([(0.17, 0.74), (0.06, 0.92), (0.0, 0.93)], seg=16).cyl(V(0, 0, 0.0), 0.14, 0.08, seg=16), 0, at=(0, 0, 0.93))
    d('white', lambda q: [q.blob(V(-0.12 * j ** 1.2 - 0.1, 0.05 * j, 0.86 + 0.17 * j), (0.09 + 0.035 * j,) * 3, seg=11, rings=7) for j in range(1, 4)])
    # one scrubs her patches off
    look, bits, H = alien(((-0.16, -0.24, 0.12), (0.12, -0.26, 0.1)), 1, 0, 12, mouth='flat')
    p, d = perch('scrubber', 'alien_b', -108, 2.44, (0.17, 0.17), 0.585, look, -12, at=(0, -0.02, 0.56))
    bits(d)
    d('wood', lambda q: boxes(q, (-0.24, -0.06, -0.33, -0.22, 0.07, 0.11), bev=0.01))
    d('white', lambda q: [q.blob(V(*v), (r,) * 3, seg=8, rings=5) for v, r in (((-0.25, -0.3, 0.06), 0.05), ((-0.12, -0.36, 0.03), 0.06), ((-0.3, -0.2, 0.1), 0.035), ((0.0, -0.36, 0.05), 0.04), ((-0.2, -0.38, 0.0), 0.04))])
    d('steel', lambda q: q.lathe([(0.075, 0.03), (0.1, 0.2), (0.09, 0.2), (0.06, 0.06)], V(0.3, 0.02, -0.02), 14))
    d('white', lambda q: [q.blob(V(0.3 + 0.04 * a, 0.02 + 0.04 * b, 0.2), (0.045, 0.045, 0.035), seg=7, rings=5) for a, b in ((-1, 0), (1, 0.5), (0, -1))])
    # another has grown fond of the geraniums
    look, bits, H = alien(((-0.12, -0.24, 0.34), (0.17, -0.05, 0.2)), 3)
    p, d = perch('gardener', 'alien', -11, 2.1, (0.17, 0.17), 0.7, look, 70, at=(0, 0, 0.7))
    bits(d)
    d('wheat', lambda q: into(q, lambda s: s.cyl(V(0, 0, 0.11), 0.21, 0.016, seg=18).lathe([(0.12, 0.115), (0.1, 0.22), (0.0, 0.25)], seg=14), H))
    d('cloth', lambda q: into(q, lambda s: K.torus(s, V(0, 0, 0.135), 0.118, 0.018, seg=16), H))
    d('teal', lambda q: q.cyl(V(-0.12, -0.3, 0.33), 0.065, 0.12, seg=12) and tb(q, [(-0.12, -0.36, 0.3), (-0.12, -0.46, 0.36), (-0.12, -0.5, 0.42)], 0.014, 3, 6) and K.torus(q, V(-0.12, -0.24, 0.36), 0.05, 0.01, axis=X, seg=12))
    # the dish has been taken
    look = lambda q: q.cyl(V(0, 0, 0.2), 0.03, 0.42, seg=8) and into(q, lambda s: s.lathe([(0.03, 0.0), (0.2, 0.05), (0.33, 0.16), (0.32, 0.17), (0.19, 0.07), (0.02, 0.03)], seg=26), Matrix.Translation(V(0, 0, 0.36)))  # noqa: E731
    p, d = perch('dish', 'steel', 62, 2.15, (0.2, 0.2), 0.45, look, 0, at=(0, 0.0, 0.62))
    d('wood_b', lambda q: [q.tube([V(0.2 * math.cos(t), 0.2 * math.sin(t), 0.49), V(0.23 * math.cos(t + 0.5), 0.23 * math.sin(t + 0.5), 0.54), V(0.2 * math.cos(t + 1.0), 0.2 * math.sin(t + 1.0), 0.5)], [0.014] * 3, seg=4) for t in K.span(0, 2 * PI, 14)[:-1]])
    d('bird', lambda q: K.blend(q, [(V(0, 0.02, 0.55), (0.13, 0.16, 0.09)), (V(0, 0.02, 0.56), (0.1, 0.1, 0.07))], 0.03) and q.blob(V(0.0, -0.13, 0.66), (0.06, 0.065, 0.06), seg=10, rings=7).prism([V(0.0, 0.14, 0.55), V(-0.05, 0.28, 0.6), V(0.05, 0.28, 0.6)], Z * 0.015))
    d('beak', lambda q: q.cyl(V(0, -0.21, 0.655), 0.018, 0.06, axis=-Y, r2=0.002, seg=6))
    d('black', lambda q: [q.box(V(e * 0.042 - 0.012, -0.186, 0.668), V(e * 0.042 + 0.012, -0.176, 0.674)) for e in (-1, 1)])
    # washing: hers has four legs, theirs three
    o, n = spot(24, 2.05)
    g = at_(o, 24)
    f = Fine()
    f.px.box(V(-0.16, -0.16, 0.05), V(0.16, 0.16, 0.18), 0, g).box(V(-0.03, -0.03, 0.18), V(0.03, 0.03, 1.5), 0, g)
    f.look(lambda q: into(q, lambda s: s.cyl(V(0, 0, 0.72), 0.024, 1.6, seg=8).lathe([(0.16, -0.05), (0.16, 0.13), (0.1, 0.18), (0.0, 0.18)], seg=16), g))
    p = part('washing', 'wood', f)
    scr(p, g @ V(0.1, 0.0, 0.18), Z, True)
    tip = g @ V(0, 0, 1.46)
    end = pt(-22 * D2R, 2.55, zt(2.55) + 0.55)
    line = [tip.lerp(end, t) - Z * 0.16 * math.sin(PI * t) for t in K.span(0, 1, 14)]
    q = Shape()
    rope(q, line, 0.008, 4)
    q.cyl(end - Z * 0.24, 0.02, 0.62, seg=7)
    deco(p, 'wood', q)
    dirn = (end - tip)
    dirn.z = 0
    dirn.normalize()
    for t, m, lg in ((0.2, 'cloth_b', 4), (0.53, 'cloth', 3), (0.82, 'yellow', 2)):
        c = tip.lerp(end, t) - Z * 0.16 * math.sin(PI * t)
        fr = K.frame(c, dirn, Z, dirn.cross(Z))
        w = 0.075 * lg
        q = Shape()
        into(q, lambda s: s.box(V(-w / 2 - 0.03, -0.16, -0.012), V(w / 2 + 0.03, 0.0, 0.012), 0.008) and [s.box(V(-w / 2 - 0.03 + (w + 0.06) * i / lg + 0.01, -0.36, -0.011), V(-w / 2 - 0.03 + (w + 0.06) * (i + 1) / lg - 0.01, -0.14, 0.011), 0.006) for i in range(lg)], fr)  # noqa: B023
        deco(p, m, q)
        q = Shape()
        into(q, lambda s: [s.box(V(e * w * 0.36 - 0.01, -0.03, -0.02), V(e * w * 0.36 + 0.01, 0.035, 0.02)) for e in (-1, 1)], fr)  # noqa: B023
        deco(p, 'wood_b', q)

# ===================================================================== at home with Klara =====================================================================
def inn(a, r, z=ZD):
    """A place in the saucer: angle in degrees, radius, floor."""
    return pt(a * D2R, r, z + GAP)

def deck_at(a):
    return PARTS['deck%d' % min(range(3), key=lambda k: abs((a - (-30, 90, 210)[k] + 180) % 360 - 180))]

def cabin(name, m, a, r, half, h, look, turn=0, **k):
    """A thing on the lower floor. It looks outwards, turned by turn degrees."""
    c = inn(a, r)
    p, d = on(deck_at(a), name, m, c, half, h, look, a + 90 + turn, **k)
    d.lab = lambda s, o, sz, m2='black', n=-Y: num(p, c, a + 90 + turn, s, o, sz, m2, n)
    return p, d

def cabin_alien(name, a, r, turn=0, k=0.86, **kw):
    return ali(name, inn(a, r), a + 90 + turn, k, deck_at(a), **kw)

def lower_deck():
    # the engine runs on milk
    f = Fine()
    f.px.cyl(U @ V(0, 0, ZD + GAP + 0.38), 0.38, 0.76, seg=16)
    f.look(lambda q: into(q, lambda s: s.lathe([(0.38, 0.0), (0.38, 0.1), (0.3, 0.14), (0.3, 0.5), (0.36, 0.55), (0.36, 0.62), (0.2, 0.74), (0.0, 0.76)], seg=30), U @ Matrix.Translation(V(0, 0, ZD + GAP))))
    p = part('engine', 'steel', f)
    d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, U @ Matrix.Translation(V(0, 0, ZD + GAP)))))  # noqa: E731
    d('glow', lambda q: [q.cyl(V(0.29 * math.cos(t), 0.29 * math.sin(t), 0.31), 0.045, 0.3, seg=9) for t in K.span(0, 2 * PI, 10)[:-1]])
    d('trim', lambda q: K.torus(q, V(0, 0, 0.12), 0.35, 0.03, seg=28) and K.torus(q, V(0, 0, 0.53), 0.34, 0.026, seg=28))
    d('white', lambda q: q.lathe([(0.07, 0.72), (0.075, 0.88), (0.035, 0.93), (0.035, 0.97), (0.0, 0.97)], V(-0.12, 0, 0), 14).lathe([(0.07, 0.72), (0.075, 0.88), (0.035, 0.93), (0.035, 0.97), (0.0, 0.97)], V(0.12, 0.08, 0), 14))
    scr(p, U @ V(0.0, -0.2, ZD + GAP + 0.755), Z, True)
    # wallpaper with flowers
    for i, a in enumerate((-30, 90, 210)):
        t = a * D2R
        fr = U @ Matrix.Translation(V(0, 0, ZD + GAP)) @ Matrix.Rotation(t, 4, 'Z')
        f = Fine()
        f.px.box(V(0.5, -0.17, 0), V(2.3, 0.17, 0.14), 0, fr).box(V(0.5, -0.045, 0.125), V(2.05, 0.045, 0.8), 0, fr)
        f.look(lambda q: into(q, lambda s: fine(s, 0.5, 2.05, -0.045, 0.045, 0.1, 0.8) and boxes(s, (0.5, 2.3, -0.17, 0.17, 0, 0.1), bev=0.015), fr))  # noqa: B023
        p = part('cabinwall', 'paperwall', f)
        d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, fr)))  # noqa: B023,E731
        d('trim', lambda q: boxes(q, (0.48, 2.07, -0.06, 0.06, 0.79, 0.84), (0.48, 2.07, -0.055, 0.055, 0.1, 0.15), bev=0.008))
        d('cloth', lambda q: [q.cyl(V(x, e * 0.047, z), 0.028, 0.008, axis=Y, seg=8) for e in (-1, 1) for j, z in enumerate((0.24, 0.4, 0.56, 0.72)) for x in K.span(0.62 + 0.11 * (j % 2), 1.72 + 0.11 * (j % 2), 5)])
        d('gold', lambda q: [boxes(q, (0.95, 1.4, e * 0.05 - 0.018, e * 0.05 + 0.018, 0.3, 0.68), bev=0.01) for e in (-1, 1)])
        d('paper', lambda q: [boxes(q, (0.98, 1.37, e * 0.058 - 0.014, e * 0.058 + 0.014, 0.33, 0.65)) for e in (-1, 1)])
        for e in (-1, 1):                       # portraits, all of the same lady
            d('cow', lambda q: q.blob(V(1.175, e * 0.072, 0.48), (0.1, 0.014, 0.1), seg=12, rings=8).blob(V(1.175, e * 0.074, 0.42), (0.075, 0.018, 0.05), seg=10, rings=6))  # noqa: B023
            d('hide', lambda q: [q.blob(V(1.175 + u * 0.115, e * 0.074, 0.52), (0.045, 0.01, 0.02), seg=7, rings=4) for u in (-1, 1)] and q.blob(V(1.215, e * 0.082, 0.51), (0.04, 0.008, 0.045), seg=8, rings=5) and [q.blob(V(1.175 + u * 0.035, e * 0.09, 0.495), (0.011, 0.006, 0.014), seg=6, rings=4) for u in (-1, 1)])  # noqa: B023
        scr(p, fr @ V(0.75, 0, 0.8), Z, True)
        scr(p, fr @ V(1.75, 0, 0.8), Z, False, 0.2)
        anchor(deck_at(a), pt(t, 1.95, ZD), Z, 0.0)
    # in front: her wardrobe, and the house rules
    p, d = cabin('wardrobe', 'wood', -118, 1.5, (0.42, 0.18), 0.74, lambda q: boxes(q, (-0.42, 0.42, -0.14, 0.16, 0, 0.06), (-0.42, 0.42, -0.02, 0.16, 0.7, 0.74), (-0.42, -0.38, -0.02, 0.16, 0.06, 0.7), (0.38, 0.42, -0.02, 0.16, 0.06, 0.7), bev=0.01))
    for j, m in enumerate(('cloth', 'yellow', 'plum', 'teal', 'pink')):
        x = -0.28 + 0.14 * j
        d(m, lambda q: q.prism([V(x - 0.05, 0.0, 0.6), V(x + 0.05, 0.0, 0.6), V(x + 0.085, 0.0, 0.22), V(x - 0.085, 0.0, 0.22)], Y * 0.05, 0.012))  # noqa: B023
        d('red', lambda q: [q.prism([V(x + e * 0.03, -0.12, 0.06), V(x + e * 0.03, -0.03, 0.06), V(x + e * 0.03, -0.03, 0.13), V(x + e * 0.03, -0.12, 0.08)], X * 0.03) for e in (-1.2, 0.2)] if x < 0.1 else None)  # noqa: B023
    p, d = cabin_alien('dressup', -101, 2.02, 10, m='alien_b', eyes=2, arms=((-0.24, -0.04, 0.3), (0.13, -0.12, 0.42)))
    hd(d, 'wheat', lambda q: q.cyl(V(0, 0, 0.1), 0.24, 0.016, seg=18).lathe([(0.12, 0.1), (0.1, 0.19), (0.0, 0.2)], seg=14))
    hd(d, 'red', lambda q: [q.blob(V(0.12 * math.cos(t), 0.12 * math.sin(t), 0.13), (0.035,) * 3, seg=7, rings=5) for t in (3.6, 4.3, 5.0)])
    d('white', lambda q: [K.torus(q, V(0, -0.0, 0.31 - 0.03 * j), 0.075 + 0.012 * j, 0.014, seg=14) for j in range(3)])
    p, d = cabin('rules', 'wood_b', -72, 1.42, (0.3, 0.165), 0.84, lambda q: boxes(q, (-0.3, 0.3, -0.02, 0.03, 0.1, 0.84), (-0.27, -0.22, -0.15, 0.16, 0, 0.12), (0.22, 0.27, -0.15, 0.16, 0, 0.12), bev=0.012))
    d('paper', lambda q: K.sb(q, -0.26, 0.26, -0.032, -0.018, 0.14, 0.8, 0.004))
    for s, z, h, m in (('REGELS', 0.71, 0.1, 'red'), ('1 STILTE', 0.56, 0.066, 'black'), ('2 MEER GRAS', 0.45, 0.053, 'black'), ('3 T/M 77:', 0.34, 0.066, 'black'), ('ZIE BOEK', 0.23, 0.066, 'black')):
        d.lab(s, (0, -0.033, z), h, m)
    p, d = cabin_alien('sweeper', -66, 1.98, -30, m='alien', eyes=1, lid='alien', mouth='flat', arms=((-0.05, -0.18, 0.34), (0.08, -0.18, 0.24)))
    d('wood', lambda q: q.cyl(V(0.02, -0.2, 0.33), 0.012, 0.6, axis=V(0.12, 0, 1), seg=6))
    d('wheat', lambda q: q.cyl(V(-0.02, -0.2, 0.05), 0.05, 0.1, r2=0.025, seg=9))
    d('cloth_b', lambda q: K.sheet(q, [[V(-0.08 + 0.16 * i, -0.105 - 0.01 * j, 0.28 - 0.045 * j) for j in range(5)] for i in range(2)], 0.01))
    # on the right: the kitchen. There's grass
    p, d = cabin('stove', 'cloth_b', 0, 1.35, (0.3, 0.2), 0.5, lambda q: boxes(q, (-0.3, 0.3, -0.18, 0.2, 0.03, 0.42), (-0.32, 0.32, -0.2, 0.22, 0.42, 0.46), bev=0.018), at=(0.22, -0.1, 0.46))
    d('dark', lambda q: boxes(q, (-0.18, 0.18, -0.19, -0.17, 0.1, 0.32), bev=0.01) and q.cyl(V(-0.1, 0.02, 0.465), 0.11, 0.02, seg=16))
    d('lamp', lambda q: boxes(q, (-0.15, 0.15, -0.196, -0.18, 0.13, 0.27)))
    d('steel', lambda q: q.lathe([(0.12, 0.475), (0.125, 0.62), (0.135, 0.63), (0.11, 0.63), (0.1, 0.52)], V(-0.1, 0.02, 0), 18))
    d('green', lambda q: q.cyl(V(-0.1, 0.02, 0.6), 0.112, 0.015, seg=16) and K.tufts(q, [V(-0.1 + 0.05 * i, 0.02 + 0.05 * j, 0.6) for i in (-1, 0, 1) for j in (-1, 0, 1)], random.Random(3), (0.08, 0.14), 5, 0.012, 0.03))
    p, d = cabin_alien('cook', -6, 1.95, 155, m='alien', eyes=3, mouth='flat', arms=((-0.16, -0.2, 0.36), (0.19, -0.05, 0.18)))
    hd(d, 'white', lambda q: q.cyl(V(0, 0, 0.13), 0.085, 0.07, seg=14).blob(V(0, 0, 0.2), (0.12, 0.12, 0.055), seg=14, rings=7))
    d('wood', lambda q: q.cyl(V(-0.16, -0.27, 0.35), 0.012, 0.3, axis=V(0, -1, -0.4), seg=6))
    p, d = cabin('dinner', 'wood', 32, 1.95, (0.33, 0.24), 0.36, lambda q: q.cyl(V(0, 0, 0.33), 0.3, 0.035, seg=24, bev=0.01).cyl(V(0, 0, 0.17), 0.04, 0.3, seg=10).cyl(V(0, 0, 0.02), 0.15, 0.035, seg=16), at=(0.0, -0.12, 0.35))
    d('china', lambda q: [q.lathe([(0.04, 0.35), (0.09, 0.362), (0.09, 0.368), (0.03, 0.358)], V(e * 0.17, 0.05, 0), 14) for e in (-1, 1)])
    d('grass_c', lambda q: K.tufts(q, [V(e * 0.17 + 0.02 * a, 0.05 + 0.02 * b, 0.36) for e in (-1, 1) for a in (-1, 1) for b in (-1, 1)], random.Random(4), (0.07, 0.12), 5, 0.012, 0.03))
    d('white', lambda q: q.lathe([(0.03, 0.35), (0.035, 0.44), (0.017, 0.47), (0.017, 0.5), (0.0, 0.5)], V(0.0, 0.08, 0), 10))
    p, d = cabin_alien('guest', 50, 2.0, -100, m='alien_b', eyes=2, mouth='flat', arms=((-0.1, -0.2, 0.36), (0.14, -0.17, 0.32)))
    d('steel', lambda q: q.cyl(V(-0.1, -0.23, 0.4), 0.006, 0.14, axis=V(0, -0.5, 1), seg=5))
    d('cloth_b', lambda q: q.prism([V(-0.07, -0.1, 0.31), V(0.07, -0.1, 0.31), V(0.0, -0.125, 0.19)], Y * 0.012))
    p, d = cabin('fridge', 'teal', 62, 1.36, (0.22, 0.19), 0.8, lambda q: q.box(V(-0.21, -0.18, 0.03), V(0.21, 0.18, 0.8), 0.05))
    d('steel', lambda q: boxes(q, (0.13, 0.16, -0.21, -0.18, 0.4, 0.65), bev=0.006))
    d.lab('GRAS', (0, -0.182, 0.7), 0.075, 'cream')
    d.lab('OOK GRAS', (0, -0.182, 0.22), 0.055, 'cream')
    # on the left: her bed, a bath of milk
    p, d = cabin('haybed', 'wood_b', 172, 1.55, (0.36, 0.42), 0.4, lambda q: boxes(q, (-0.36, 0.36, 0.36, 0.42, 0, 0.62), (-0.36, 0.36, -0.42, -0.37, 0, 0.3), (-0.36, 0.36, -0.4, 0.4, 0.05, 0.12), bev=0.015), at=(0.24, -0.32, 0.27))
    d('wheat', lambda q: K.blend(q, [(V(0, 0, 0.17), (0.33, 0.37, 0.11))], 0.06) and K.tufts(q, [V(0.3 * math.cos(t), 0.33 * math.sin(t), 0.17) for t in K.span(0, 2 * PI, 14)], random.Random(5), (0.06, 0.12), 4, 0.012, 0.09))
    more_alien(d, Matrix.Translation(V(-0.06, -0.22, 0.31)) @ Matrix.Rotation(-PI / 2, 4, 'X') @ Matrix.Scale(0.85, 4), 'alien_b', eyes='shut', arms=((-0.26, 0.0, 0.42), (0.26, 0, 0.42)))
    d('cloth', lambda q: K.blend(q, [(V(-0.06, -0.08, 0.3), (0.24, 0.2, 0.09))], 0.05))
    d.lab('KLARA', (0, 0.358, 0.52), 0.1, 'cream')
    p, d = cabin('bath', 'trim', 126, 1.9, (0.4, 0.25), 0.34, lambda q: K.looped(q, [[V(s * 0.38 * math.cos(t), s2 * 0.23 * math.sin(t), z) for s, s2, z in ((0.8, 0.8, 0.04), (1, 1, 0.18), (1.05, 1.06, 0.33), (0.95, 0.94, 0.33), (0.9, 0.9, 0.2))] for t in K.span(0, 2 * PI, 26)[:-1]], True), at=(0.3, 0.0, 0.34))
    d('white', lambda q: q.prism([V(0.36 * math.cos(t), 0.215 * math.sin(t), 0.24) for t in K.span(0, 2 * PI, 22)[:-1]], Z * 0.02) and [q.blob(V(0.1 + 0.07 * i, 0.03 * (-1) ** i, 0.27), (0.05, 0.05, 0.04), seg=8, rings=5) for i in range(3)])
    d('gold', lambda q: [q.blob(V(a * 0.25, b * 0.14, 0.03), (0.05, 0.05, 0.035), seg=8, rings=5) for a in (-1, 1) for b in (-1, 1)])
    H = more_alien(d, Matrix.Translation(V(-0.16, 0, 0.0)) @ Matrix.Rotation(0.3, 4, 'Z') @ Matrix.Scale(0.88, 4), 'alien', legs=False, eyes=1, lid='alien', arms=((-0.2, -0.08, 0.36), (0.22, -0.06, 0.36)))
    H('cloth', lambda q: q.lathe([(0.15, 0.05), (0.165, 0.065), (0.13, 0.14), (0.06, 0.17), (0.0, 0.17)], seg=18))
    p, d = cabin('towels', 'steel', 143, 1.35, (0.2, 0.17), 0.66, lambda q: boxes(q, (-0.19, 0.19, -0.14, 0.14, 0, 0.03), (-0.19, -0.165, -0.02, 0.02, 0, 0.66), (0.165, 0.19, -0.02, 0.02, 0, 0.66), (-0.19, 0.19, -0.02, 0.02, 0.635, 0.66), bev=0.0))
    for j, (m, z) in enumerate((('cloth_b', 0.5), ('cloth', 0.27))):
        d(m, lambda q: boxes(q, (-0.15, 0.15, -0.035, 0.035, z - 0.16, z + 0.14), bev=0.014))  # noqa: B023
    d.lab('HAAR', (0, -0.037, 0.5), 0.07, 'red')
    d.lab('HAAR', (0, -0.037, 0.27), 0.07, 'cream')

def cellar():
    """Between the floor and the bowl: 77 cheeses. She was bored."""
    for i, (a, r) in enumerate(((55, 1.35), (150, 1.35), (-20, 1.4), (-155, 1.35))):
        c = pt(a * D2R, r, zb(r + 0.24) + 0.145)
        m = ('cheese', 'cheese_b')[i % 2]
        p, d = on(None, 'cheese', m, c, (0.24, 0.24), 0.22, lambda q: q.lathe([(0.17, 0.0), (0.235, 0.05), (0.235, 0.13), (0.17, 0.18), (0.0, 0.18)], seg=24), 40 * i)
        d('cheese' if i % 2 else 'cheese_b', lambda q: q.lathe([(0.1, 0.18), (0.13, 0.205), (0.13, 0.235), (0.1, 0.26), (0.0, 0.26)], V(0.05, 0.02, 0), 16) if i != 2 else q.prism([V(0, 0, 0.18), V(0.13, 0.05, 0.18), V(0.13, -0.05, 0.18)], Z * 0.07))  # noqa: B023
        d('paper', lambda q: q.cyl(V(-0.09, -0.06, 0.183), 0.065, 0.008, seg=14), True)
    p, d = pet('stowaway', 'mouse', U @ V(0.0, 0.2, 1.48 + GAP), 10, 0.6, PARTS['hub'], arms=((-0.12, -0.14, 0.3), (0.12, -0.14, 0.3)), eyes='shut')
    d('cheese', lambda q: q.prism([V(-0.1, -0.2, 0.2), V(0.1, -0.2, 0.2), V(0.0, -0.2, 0.34)], Y * 0.07))

def salon():
    """Her living room, under the dome."""
    F0 = 3.262
    host = lambda x: PARTS['salon%d' % (1 if x > 0 else -1)]  # noqa: E731
    at = lambda x, y: U @ V(x, y, F0 + GAP)  # noqa: E731
    p, d = on(host(0.4), 'sofa', 'cloth', at(0.42, 0.72), (0.4, 0.2), 0.4, lambda q: boxes(q, (-0.4, 0.4, -0.18, 0.2, 0.05, 0.2), (-0.4, 0.4, 0.1, 0.22, 0.1, 0.46), (-0.46, -0.36, -0.18, 0.2, 0.05, 0.31), (0.36, 0.46, -0.18, 0.2, 0.05, 0.31), bev=0.04), -28, at=(-0.24, -0.06, 0.21))
    d('cloth_b', lambda q: [q.cyl(V(x, y, z), 0.035, 0.008, axis=a, seg=7) for x, y, z, a in [(-0.3 + 0.12 * j, -0.184, 0.1 + 0.05 * (j % 2), Y) for j in range(6)] + [(-0.25 + 0.13 * j, 0.096, 0.28 + 0.09 * (j % 2), Y) for j in range(5)]])
    H = more_alien(d, Matrix.Translation(V(0.12, -0.02, 0.27)) @ Matrix.Scale(0.8, 4), 'alien_b', eyes=2, arms=((-0.24, -0.04, 0.52), (0.24, -0.04, 0.52)), mouth='o')
    d('wood_b', lambda q: [q.cyl(V(a * 0.36, b * 0.14, 0.03), 0.025, 0.06, seg=7) for a in (-1, 1) for b in (-1, 1)])
    # the controls, under a doily
    p, d = on(host(-0.1), 'controls', 'hull', at(-0.24, -0.98), (0.34, 0.17), 0.4, lambda q: q.prism([V(-0.34, -0.15, 0), V(-0.34, 0.15, 0), V(-0.34, 0.15, 0.32), V(-0.34, -0.15, 0.42)], X * 0.68, 0.02), -4, at=(0.05, 0.04, 0.36))
    d('cloth_b', lambda q: q.cyl(V(-0.2, 0.0, 0.375), 0.13, 0.01, axis=V(0, 0.32, 1), seg=14) and [q.cyl(V(-0.2 + 0.13 * math.cos(t), 0.0 + 0.125 * math.sin(t), 0.372 - 0.04 * math.sin(t)), 0.03, 0.01, axis=V(0, 0.32, 1), seg=8) for t in K.span(0, 2 * PI, 11)[:-1]])
    d('green', lambda q: [K.leaf(q, V(-0.2, 0, 0.5), V(0.13 * math.cos(t), 0.13 * math.sin(t), 0.06), V(-math.sin(t), math.cos(t), 0) * 0.03, 0.02) for t in K.span(0, 2 * PI, 8)[:-1]] and q.blob(V(-0.2, 0, 0.5), (0.03,) * 3, seg=7, rings=5))
    d('orange', lambda q: q.lathe([(0.045, 0.37), (0.06, 0.46), (0.05, 0.465), (0.0, 0.45)], V(-0.2, 0, 0), 12))
    d('glow', lambda q: [q.cyl(V(0.17 + 0.06 * i, 0.05 - 0.08 * j, 0.36 + 0.028 * j), 0.022, 0.02, axis=V(0, 0.32, 1), seg=8) for i in range(3) for j in range(2)])
    d('lamp', lambda q: boxes(q, (-0.27, 0.27, -0.158, -0.148, 0.1, 0.3)))
    num(p, at(-0.24, -0.98), -4, 'STAL 7', (0, -0.159, 0.2), 0.11, 'black')
    p, d = ali('pilot', at(-0.24, -0.5), -2, 0.95, host(-0.2), m='alien', eyes=1, arms=((-0.12, -0.27, 0.42), (0.12, -0.27, 0.42)))
    d('cloth', lambda q: K.torus(q, V(0, -0.27, 0.42), 0.13, 0.026, axis=V(0, -1, 0.7), seg=22, ring=6))
    d('cloth_b', lambda q: [K.torus(q, V(0, -0.27, 0.42) + (V(math.cos(t), 0, 0) + V(0, 0.573, 0.819) * math.sin(t)) * 0.13, 0.027, 0.008, axis=V(-math.sin(t), 0, 0) + V(0, 0.573, 0.819) * math.cos(t), seg=8) for t in K.span(0, 2 * PI, 12)[:-1]])
    hd(d, 'navy', lambda q: q.lathe([(0.125, 0.08), (0.14, 0.13), (0.12, 0.17), (0.0, 0.18)], seg=16).box(V(-0.09, -0.21, 0.08), V(0.09, -0.09, 0.095), 0.004))
    hd(d, 'gold', lambda q: q.cyl(V(0, -0.135, 0.13), 0.028, 0.012, axis=-Y, seg=8))
    # one of them will miss her
    p, d = ali('softy', at(0.62, -0.78), 32, 0.9, host(0.6), m='alien_b', eyes=2, lid='alien_b', mouth='flat', arms=((-0.24, -0.1, 0.52), (0.1, -0.15, 0.36)))
    d('white', lambda q: K.sheet(q, [[V(-0.25 - 0.05 * i, -0.12 - 0.01 * j, 0.55 + 0.05 * j - 0.03 * i + 0.012 * (-1) ** (i + j)) for j in range(4)] for i in range(4)], 0.008))
    d('white', lambda q: [q.blob(V(e * 0.07, -0.16, 0.39 - 0.05 * j), (0.014, 0.012, 0.02), seg=6, rings=5) for e in (-1, 1) for j in range(2)])
    # one hoovers, for the first time in weeks
    p, d = ali('cleaner', at(-0.85, 0.02), -80, 0.92, host(-0.8), m='alien', eyes=3, arms=((-0.08, -0.2, 0.3), (0.12, -0.18, 0.26)))
    d('red', lambda q: q.blob(V(0.3, 0.02, 0.1), (0.13, 0.17, 0.1), seg=14, rings=8))
    d('dark', lambda q: tb(q, [(0.28, -0.12, 0.14), (0.2, -0.24, 0.3), (0.04, -0.22, 0.3), (-0.03, -0.3, 0.12), (-0.04, -0.36, 0.03)], 0.018, 4, 6) and boxes(q, (-0.15, 0.07, -0.4, -0.33, 0.0, 0.03)))
    hd(d, 'cloth', lambda q: q.lathe([(0.155, 0.03), (0.15, 0.08), (0.1, 0.13), (0.0, 0.14)], seg=16) and [q.blob(V(e * 0.05, -0.1, 0.13), (0.04, 0.02, 0.03), seg=7, rings=5) for e in (-1, 1)])
    p, d = on(host(-0.6), 'lamppost', 'wood_b', at(-0.5, 0.62), (0.17, 0.165), 0.86, lambda q: q.cyl(V(0, 0, 0.02), 0.13, 0.04, seg=16).cyl(V(0, 0, 0.36), 0.016, 0.7, seg=7), 0)
    d('cloth_b', lambda q: q.lathe([(0.2, 0.6), (0.11, 0.85), (0.1, 0.85), (0.19, 0.6)], seg=18) and q.cyl(V(0, 0, 0.845), 0.11, 0.012, seg=14))
    d('lamp', lambda q: q.lathe([(0.19, 0.61), (0.105, 0.835), (0.0, 0.835)], seg=16))
    d('cloth', lambda q: [q.cyl(V(0.2 * math.cos(t), 0.2 * math.sin(t), 0.575), 0.012, 0.06, r2=0.018, seg=5) for t in K.span(0, 2 * PI, 16)[:-1]])
    p, d = on(host(0.9), 'clock', 'wood', at(0.8, 0.1), (0.17, 0.165), 0.84, lambda q: boxes(q, (-0.13, 0.13, -0.09, 0.11, 0.0, 0.16), (-0.1, 0.1, -0.07, 0.1, 0.16, 0.56), (-0.14, 0.14, -0.1, 0.12, 0.56, 0.84), bev=0.014), -98)
    d('paper', lambda q: q.cyl(V(0, -0.102, 0.7), 0.105, 0.012, axis=-Y, seg=20))
    d('black', lambda q: K.bar(q, V(0, -0.113, 0.7), V(0, -0.113, 0.78), 0.012, 0.008) and K.bar(q, V(0, -0.113, 0.7), V(0.055, -0.113, 0.7), 0.014, 0.008) and [q.box(V(0.088 * math.sin(t) - 0.006, -0.114, 0.7 + 0.088 * math.cos(t) - 0.006), V(0.088 * math.sin(t) + 0.006, -0.108, 0.7 + 0.088 * math.cos(t) + 0.006)) for t in K.span(0, 2 * PI, 12)[:-1]])
    d('gold', lambda q: q.cyl(V(0.03, -0.075, 0.3), 0.05, 0.02, axis=-Y, seg=14).cyl(V(0.015, -0.074, 0.42), 0.008, 0.2, axis=V(-0.12, 0, 1), seg=5))
    d('horn', lambda q: [q.tube([V(e * 0.05, 0, 0.84), V(e * 0.12, 0, 0.88), V(e * 0.13, 0, 0.95)], [0.025, 0.02, 0.005], seg=6) for e in (-1, 1)])
    # the cat came along, and stays
    K.cat(B, 'cat', at(0.28, 0.12), 150, pose='curl', size=1.15)
    anchor(host(0.28), U @ V(0.28, 0.12, F0), Z)

# ===================================================================== in front: she doesn't want to =====================================================================
def G(x, y):
    return V(x, y, GZ + GAP)

FONT = {'S': '01111 10000 10000 01110 00001 00001 11110', 'O': '01110 10001 10001 10001 10001 10001 01110', 'R': '11110 10001 10001 11110 10100 10010 10001', 'Y': '10001 10001 01010 00100 00100 00100 00100'}

def klara():
    p, d, h, M, r = cowly('klara', G(-0.08, -3.0), -72, 0.95, ground(-0.08, -3.0), brace=True)
    cow_eyes(h, 'cow')
    h('black', lambda q: [q.tube([V(e * 0.045, -0.165, 0.185), V(e * 0.11, -0.145, 0.155)], [0.012, 0.012], seg=5) for e in (-1, 1)])
    h('wheat', lambda q: q.cyl(V(0, 0.02, 0.215), 0.25, 0.018, axis=V(0, -0.15, 1), seg=20).lathe([(0.13, 0.21), (0.115, 0.32), (0.0, 0.34)], V(0, 0.02, 0), 16))
    h('cloth', lambda q: K.torus(q, V(0, 0.02, 0.235), 0.13, 0.022, seg=18))
    h('red', lambda q: [q.blob(V(0.12 * math.cos(t), 0.02 + 0.13 * math.sin(t), 0.27), (0.045,) * 3, seg=8, rings=6) for t in (3.7, 4.4, 5.1)])
    h('yellow', lambda q: [q.blob(V(0.13 * math.cos(t), 0.02 + 0.145 * math.sin(t), 0.285), (0.02,) * 3, seg=6, rings=5) for t in (3.7, 4.4, 5.1)])
    d('white', lambda q: [q.blob(V(0.185 * math.cos(t), -0.53 + 0.09 * math.sin(t), 0.8 + 0.2 * math.sin(t)), (0.03,) * 3, seg=7, rings=5) for t in K.span(0, 2 * PI, 18)[:-1]])
    d('gold', lambda q: q.lathe([(0.085, 0.0), (0.08, 0.025), (0.06, 0.09), (0.03, 0.125), (0.0, 0.13)], V(0, -0.68, 0.49), 14))
    # a bow round her, and the form
    d('cloth', lambda q: K.looped(q, [[V((0.285 + s) * math.cos(t), 0.12 + y, 0.71 + (0.285 + s) * math.sin(t)) for s, y in ((-0.02, -0.05), (0.012, -0.05), (0.012, 0.05), (-0.02, 0.05))] for t in K.span(0, 2 * PI, 26)[:-1]]))
    d('cloth', lambda q: [q.blob(V(e * 0.1, 0.0, 1.05), (0.1, 0.045, 0.055), seg=10, rings=7) for e in (-1, 1)] and q.blob(V(0, 0.0, 1.03), (0.04,) * 3, seg=8, rings=6))
    label(d, 'RETOUR', (-0.312, 0.05, 0.62), (-1, 0, 0), 0.44, 0.19, 0.1, 'yellow', 'black', 0.08)
    label(d, 'RETOUR', (0.312, 0.05, 0.62), (1, 0, 0), 0.44, 0.19, 0.1, 'yellow', 'black', 0.08)
    busy((-0.4, -3.05, 0.5), (0.25, -2.9, 0.5))
    # two who push
    for nm, x, y, k, m, e, t in (('pusher', 1.0, -3.0, 1.05, 'alien', 1, -76), ('pusher', 0.86, -2.42, 1.0, 'alien_b', 3, -62)):
        p, d = ali(nm, G(x, y), t, k, ground(x, y), m=m, eyes=e, mouth='flat' if e == 1 else 'o', arms=((-0.12, -0.29, 0.42), (0.12, -0.29, 0.36)), nod=10)
        hd(d, 'white', lambda q: [q.blob(V(*v), (0.013, 0.013, 0.02), seg=6, rings=5) for v in ((-0.2, 0.0, 0.1), (0.21, 0.02, 0.07), (-0.17, 0.03, 0.17))])
        busy((x, y, 0.2))

def stripes(p, m, zs):
    """Stripes round somebody's clothes, at the heights zs: they follow the body, whatever its shape."""
    M = p.matrix_world
    tree = BVHTree.FromPolygons([v.co for v in p.data.vertices], [f.vertices for f in p.data.polygons])
    q = Shape()
    for z in zs:
        pts = []
        for t in K.span(0, 2 * PI, 32)[:-1]:
            n = V(math.cos(t), math.sin(t), 0)
            r = 0.0                             # the outermost skin: there is more inside
            for _ in range(6):
                hit = tree.ray_cast(V(0, 0, z) + n * (r + 0.001), n, 0.205 - r)[0]
                r = (hit - V(0, 0, z)).length if hit else r
            pts.append(M @ (V(0, 0, z) + n * (r + 0.005)))
        rope(q, pts + pts[:1], 0.011, 5)
    deco(p, m, q)

def crew():
    # the farmer had been asleep
    def farmer(d):
        d('blue', lambda q: q.lathe([(0.093, 0.68), (0.08, 0.74), (0.05, 0.8)], seg=12).cyl(V(0.06, 0.05, 0.8), 0.045, 0.17, axis=V(0.8, 0.5, -0.1), r2=0.008, seg=9))
        d('white', lambda q: q.blob(V(0.14, 0.09, 0.79), (0.03,) * 3, seg=7, rings=5))
        d('hair', lambda q: q.blob(V(0, -0.088, 0.6), (0.05, 0.02, 0.018), seg=8, rings=5))
        d('dark', lambda q: q.cyl(V(-0.22, -0.2, 0.31), 0.045, 0.02, seg=10).cyl(V(-0.22, -0.2, 0.46), 0.045, 0.02, seg=10) and K.torus(q, V(-0.22, -0.2, 0.48), 0.035, 0.007, axis=Y, seg=10))
        d('lamp', lambda q: q.cyl(V(-0.22, -0.2, 0.385), 0.038, 0.13, seg=10))
    stripes(man('farmer', 'blue', 'blue', -1.22, -2.32, 62, 1.0, 'hair', 'short', ((-0.22, -0.2, 0.5), (0.17, -0.05, 0.62)), farmer), 'cloth_b', (0.36, 0.43, 0.5, 0.57))
    busy((-1.22, -2.32, 0.25), (-0.9, -1.85, 0.25), (-1.18, -3.28, 0.25))

    def wife(d):
        d('pink', lambda q: q.lathe([(0.19, 0.07), (0.13, 0.36), (0.1, 0.44)], seg=16))
        d('cloth', lambda q: [q.cyl(V(x, y, z), 0.024, 0.08, axis=X, seg=7) for x, y, z in ((0, -0.05, 0.725), (0, 0.02, 0.735), (0.0, 0.075, 0.69), (-0.07, 0.0, 0.7), (0.07, 0.0, 0.7))])
        d('red', lambda q: q.blob(V(0, -0.09, 0.565), (0.02, 0.012, 0.022), seg=7, rings=5))
    man('wife', 'pink', 'skin', -0.88, -1.86, 38, 0.94, 'grey', 'short', ((-0.24, -0.08, 0.74), (0.24, -0.08, 0.74)), wife)
    # and here's the form
    p, d = ali('clerk', G(-1.2, -3.3), 152, 1.05, ground(-1.2, -3.3), m='alien_b', eyes=2, lid='alien_b', mouth='flat', arms=((-0.13, -0.2, 0.36), (0.2, -0.1, 0.4)))
    hd(d, 'navy', lambda q: q.lathe([(0.125, 0.08), (0.14, 0.13), (0.12, 0.17), (0.0, 0.18)], seg=16).box(V(-0.09, -0.21, 0.08), V(0.09, -0.09, 0.095), 0.004))
    d('wood', lambda q: into(q, lambda s: s.box(V(-0.13, -0.17, -0.012), V(0.13, 0.17, 0.0), 0.006), Matrix.Translation(V(-0.1, -0.24, 0.42)) @ Matrix.Rotation(0.9, 4, 'X')))
    d('paper', lambda q: into(q, lambda s: s.box(V(-0.11, -0.15, 0.0), V(0.11, 0.13, 0.008)), Matrix.Translation(V(-0.1, -0.24, 0.42)) @ Matrix.Rotation(0.9, 4, 'X')))
    d('black', lambda q: into(q, lambda s: [s.box(V(-0.08, 0.08 - 0.045 * j, 0.008), V(0.08 - 0.03 * (j % 2), 0.092 - 0.045 * j, 0.011)) for j in range(4)], Matrix.Translation(V(-0.1, -0.24, 0.42)) @ Matrix.Rotation(0.9, 4, 'X')), True)
    d('red', lambda q: q.cyl(V(0.2, -0.12, 0.46), 0.009, 0.16, axis=V(0.2, 0.3, 1), seg=6))
    label(d, 'HIER\nTEKENEN', (0, 0.092, 0.24), (0, 1, 0), 0.26, 0.15, 0.042)

def luggage():
    """Seven suitcases, and what didn't fit."""
    busy((1.75, -2.05, 0.45), (2.4, -2.25, 0.42), (1.55, -3.05, 0.35), (2.45, -3.15, 0.3))
    c, t = G(1.72, -2.02), 14
    p, d = on(ground(c.x, c.y), 'luggage', 'cloth', c, (0.34, 0.2), 0.92, lambda q: suitcase(q, 0.66, 0.42, 0.26, (0, 0, 0)), t, at=(0.12, 0, 0.885))
    case_bits(d, 0.66, 0.42, 0.26)
    d('teal', lambda q: suitcase(q, 0.54, 0.28, 0.22, (0.03, 0.0, 0.42)))
    case_bits(d, 0.54, 0.28, 0.22, (0.03, 0, 0.42))
    d('yellow', lambda q: q.cyl(V(-0.0, 0.0, 0.8), 0.17, 0.16, seg=20))
    d('cloth_b', lambda q: K.torus(q, V(0, 0, 0.86), 0.175, 0.014, seg=22))
    label(d, 'KLARA', (0, -0.133, 0.22), -Y, 0.34, 0.14, 0.09)
    c, t = G(2.38, -2.25), -16
    p, d = on(ground(c.x, c.y), 'luggage', 'plum', c, (0.3, 0.19), 0.6, lambda q: suitcase(q, 0.58, 0.5, 0.24), t, at=(-0.12, 0, 0.5))
    case_bits(d, 0.58, 0.5, 0.24)
    label(d, 'KLARA', (0, -0.123, 0.36), -Y, 0.36, 0.13, 0.082)
    d('green', lambda q: [K.leaf(q, V(0.17, 0, 0.6), V(0.16 * math.cos(a), 0.16 * math.sin(a), 0.12 + 0.05 * (i % 2)), V(-math.sin(a), math.cos(a), 0) * 0.04, 0.02) for i, a in enumerate(K.span(0, 2 * PI, 9)[:-1])])
    d('orange', lambda q: q.lathe([(0.05, 0.51), (0.075, 0.61), (0.06, 0.61), (0.0, 0.59)], V(0.17, 0, 0), 14))
    d('trim', lambda q: suitcase(q, 0.34, 0.24, 0.2, (0.02, -0.27, 0.0)))
    # the heaviest one
    p, d = ali('porter', G(1.55, -3.05), -48, 1.0, ground(1.55, -3.05), m='alien', eyes=2, mouth='o', arms=((-0.25, -0.05, 0.63), (0.25, -0.05, 0.63)), at=(0.0, 0.0, 0.98))
    d('red', lambda q: suitcase(q, 0.72, 0.36, 0.28, (0, 0, 0.62)), raw=True)
    case_bits(lambda m, fn: d(m, fn, raw=True), 0.72, 0.36, 0.28, (0, 0, 0.62))
    label(lambda m, fn, paint=False: d(m, fn, paint, raw=True), 'SCHOENEN', (0, -0.143, 0.8), -Y, 0.5, 0.13, 0.075)
    # a churn for the road, and hay
    c, t = G(2.45, -3.12), 24
    p, d = on(ground(c.x, c.y), 'hay', 'wheat', c, (0.32, 0.2), 0.36, lambda q: fine(q, -0.32, 0.32, -0.2, 0.2, 0, 0.36, step=0.12, bev=0.02), t)
    r = random.Random(4)
    d('wheat_b', lambda q: [K.bar(q, V(x, y, z), V(x + r.uniform(-0.1, 0.1), y + sy * 0.012, z + r.uniform(-0.05, 0.05)), 0.01, 0.01) for x, y, z, sy in ((r.uniform(-0.25, 0.25), s * 0.203, r.uniform(0.06, 0.32), s) for s in (-1, 1) for _ in range(12))])
    d('red', lambda q: [boxes(q, (e * 0.16 - 0.01, e * 0.16 + 0.01, -0.206, 0.206, -0.003, 0.366)) for e in (-1, 1)])
    label(d, 'PROVIAND', (0, -0.203, 0.18), -Y, 0.44, 0.13, 0.075)

def crop():
    """Not a circle, but it had to be said: everything lies flat, but for the word."""
    x0, y0, cw, ch = -4.62, -3.58, 0.0925, 0.165
    nx, ny = 31, 9
    w, h = nx * cw, ny * ch
    c = G(x0 + w / 2, y0 + h / 2)
    rows = {}
    for i, s in enumerate('SORRY'):
        for j, line in enumerate(FONT[s].split()):
            for k, b in enumerate(line):
                if b == '1':
                    rows[1 + i * 6 + k, ny - 2 - j] = 1
    r = random.Random(6)
    f = Fine()
    f.px.box(c + V(-w / 2, -h / 2, 0), c + V(w / 2, h / 2, 0.16), 0)
    at = lambda i, j: c + V(-w / 2 + (i + 0.5) * cw, -h / 2 + (j + 0.5) * ch, 0)  # noqa: E731

    def look(q):
        for (i, j) in rows:
            if (i - 1, j) not in rows:          # a run of stalks, thick as a hedge
                e = i
                while (e + 1, j) in rows:
                    e += 1
                q.box(at(i, j) - V(cw * 0.46, ch * 0.44, 0), at(e, j) + V(cw * 0.46, ch * 0.44, 0.125))
            for k in (0, 3) if (i + j) % 2 else (1, 2):
                hh = r.uniform(0.15, 0.18)
                full_cyl(q, at(i, j) + V((k % 2 - 0.5) * cw * 0.5, (k // 2 - 0.5) * ch * 0.5, hh * 0.5), 0.026, hh, V(r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12), 1), 4, 0.044, False, 0.0)
    f.look(look)
    p = part('wheat', 'wheat', f)
    q, e = Shape(), Shape()
    q.box(c + V(-w / 2 - 0.02, -h / 2 - 0.02, 0), c + V(w / 2 + 0.02, h / 2 + 0.02, 0.018))
    for i in range(nx):                         # flattened, all the same way
        for j in range(ny):
            if (i, j) not in rows and (i + j) % 2:
                e.box(V(-0.07, -0.012, -0.004), V(0.07, 0.012, 0.006), 0, Matrix.Translation(at(i, j) + Z * 0.022) @ Matrix.Rotation(0.5 + r.uniform(-0.25, 0.25), 4, 'Z'))
    deco(p, 'soil_b', q)
    deco(p, 'wheat_b', e)
    q = Shape()
    for k in range(16):                         # poppies round it
        t = k / 16 * 4
        o = c + (V(-w / 2 + w * (t % 1), -h / 2, 0) if t < 1 else V(w / 2, -h / 2 + h * (t % 1), 0) if t < 2 else V(w / 2 - w * (t % 1), h / 2, 0) if t < 3 else V(-w / 2, h / 2 - h * (t % 1), 0))
        q.blob(o + Z * r.uniform(0.07, 0.13), (0.032, 0.032, 0.02), seg=7, rings=4)
    deco(p, 'red', q)
    for u, v, mc in ((1.3, -0.62, 0), (-1.3, -0.62, 0.2), (1.3, 0.64, 0.1)):
        scr(p, c + V(u, v, 0.16), Z, not mc, mc)
        deco(p, 'wood', Shape().cyl(c + V(u, v, 0.08), 0.1, 0.158, seg=12))
    for u in (-0.8, 0.8):
        anchor(ground(c.x, c.y), V(c.x + u, c.y, GZ), Z, 0.1 if u > 0 else 0)
    busy(*[(x, y, 0.3) for x in K.span(x0 + 0.15, x0 + w - 0.15, 9) for y in K.span(y0 + 0.2, y0 + h - 0.2, 4)])
    # the one who wrote it, with a board under its feet, and somebody who misses three loaves
    x, y = -3.72, -1.78
    p, d = ali('writer', G(x, y), 12, 1.0, ground(x, y), m='alien', eyes=3, arms=((-0.2, -0.16, 0.42), (0.2, -0.16, 0.42)))
    d('wood', lambda q: boxes(q, (-0.42, 0.42, -0.23, -0.13, 0.03, 0.06), bev=0.008))
    d('wheat_b', lambda q: [q.tube([V(e * 0.2, -0.17, 0.42), V(e * 0.3, -0.18, 0.24), V(e * 0.36, -0.18, 0.06)], [0.008] * 3, seg=4) for e in (-1, 1)])
    x2, y2 = -2.55, -1.72
    p, d = pet('baker', 'mouse', G(x2, y2), -22, 0.95, ground(x2, y2), arms=((-0.17, -0.02, 0.19), (0.17, -0.02, 0.19)))
    hd(d, 'white', lambda q: q.cyl(V(0, 0.01, 0.12), 0.07, 0.07, seg=12).blob(V(0, 0.01, 0.18), (0.1, 0.1, 0.05), seg=12, rings=6))
    hd(d, 'black', lambda q: [q.tube([V(e * 0.07, -0.1, 0.075), V(e * 0.02, -0.112, 0.055)], [0.008, 0.008], seg=4) for e in (-1, 1)])
    d('white', lambda q: into(q, lambda s: s.blob(V(0, -0.055, 0.17), (0.085, 0.07, 0.11), seg=11, rings=7), d.M))
    busy((x, y, 0.3), (x2, y2, 0.22))

# ===================================================================== on the left: the club =====================================================================
def club():
    """They've been here every night since 1987. Nothing yet."""
    # the tent
    x, y, t = -3.95, 2.5, -62
    f = Fine()
    g = at_(G(x, y), t)
    into(f.px, lambda q: q.prism([V(-0.62, -0.66, 0.0), V(0.62, -0.66, 0.0), V(0.62, -0.66, 0.1), V(0.06, -0.66, 0.98), V(-0.06, -0.66, 0.98), V(-0.62, -0.66, 0.1)], Y * 1.3), g)

    def look(q):
        for e in (-1, 1):
            K.sheet(q, [[V(e * (0.62 - 0.6 * v - 0.05 * math.sin(PI * v)), -0.66 + 1.3 * u, 0.98 * v) for v in K.span(0, 1, 6)] for u in K.span(0, 1, 4)], 0.022)
        q.prism([V(-0.6, 0.6, 0.0), V(0.6, 0.6, 0.0), V(0.0, 0.6, 0.96)], Y * 0.02)
    f.look(lambda q: into(q, look, g))
    p = part('tent', 'teal', f)
    d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, g)))  # noqa: E731
    d('wood', lambda q: [q.cyl(V(0, yy, 0.52), 0.02, 1.08, seg=7) for yy in (-0.64, 0.6)] and q.cyl(V(0, -0.02, 1.0), 0.02, 1.34, axis=Y, seg=7))
    d('cream', lambda q: [tb(q, [(e * 0.55, yy, 0.12), (e * 0.85, yy * 1.05, 0.0)], 0.008, 1, 4) for e in (-1, 1) for yy in (-0.6, 0.0, 0.58)])
    d('dark', lambda q: q.prism([V(-0.5, 0.585, 0.02), V(0.5, 0.585, 0.02), V(0, 0.585, 0.82)], Y * 0.01) and boxes(q, (-0.55, 0.55, -0.6, 0.6, 0, 0.014)))
    d('orange', lambda q: K.blend(q, [(V(0.12, 0.1, 0.12), (0.19, 0.42, 0.11)), (V(0.12, -0.3, 0.12), (0.17, 0.18, 0.09))], 0.05))
    d('skin', lambda q: q.blob(V(0.12, -0.5, 0.17), (0.1, 0.1, 0.095), seg=12, rings=8))
    d('hair', lambda q: q.blob(V(0.12, -0.47, 0.22), (0.105, 0.1, 0.075), seg=11, rings=7))
    d('black', lambda q: [q.box(V(0.12 + e * 0.04 - 0.016, -0.6, 0.165), V(0.12 + e * 0.04 + 0.016, -0.59, 0.172)) for e in (-1, 1)])
    fr = facing(V(-0.36, -0.12, 0.45), V(-0.85, 0, 0.53))
    d('cream', lambda q: K.letters(q, 'UFO-CLUB', fr, 0.19, 0.01, 0.003, 1.05), True)
    fr2 = facing(V(0.36, 0.0, 0.45), V(0.85, 0, 0.53))
    d('cream', lambda q: K.letters(q, 'SINDS 1987', fr2, 0.15, 0.01, 0.003, 1.05), True)
    for e, n in ((-1, V(-0.82, 0, 0.55)), (1, V(0.82, 0, 0.55))):
        scr(p, g @ V(e * 0.36, 0.42 if e < 0 else -0.45, 0.5), g.to_3x3() @ n, e < 0, 0.0 if e < 0 else 0.1)
    anchor(ground(x, y), V(x, y, GZ), Z)
    busy((x, y, 0.85))
    # the telescope looks at the other side of the sky
    x, y, t = -4.02, 0.72, -98
    k = V(0, -0.86, 0.5).normalized()
    c = V(0, 0, 0.72)
    p, d = on(ground(x, y), 'telescope', 'cloth_b', G(x, y), (0.2, 0.2), 0.94, lambda q: q.cyl(c + k * 0.08, 0.085, 0.62, axis=k, seg=16, bev=0.0).cyl(c + k * 0.43, 0.105, 0.12, axis=k, seg=16).cyl(c - k * 0.29, 0.05, 0.14, axis=k, seg=12), t, at=(0, 0.0, 0.82))
    d('dark', lambda q: q.cyl(c + k * 0.49, 0.085, 0.012, axis=k, seg=16).cyl(c - k * 0.37, 0.04, 0.05, axis=k, seg=12))
    d('trim', lambda q: [q.cyl(c + k * u, 0.092, 0.03, axis=k, seg=16) for u in (-0.2, 0.12, 0.35)])
    d('wood', lambda q: [K.bar(q, V(0, 0, 0.66), V(0.3 * math.cos(a), 0.3 * math.sin(a), 0.0), 0.035, 0.035) for a in (PI / 2, PI / 2 + 2.1, PI / 2 - 2.1)] and q.cyl(V(0, 0, 0.64), 0.055, 0.06, seg=10))

    def watcher(d):
        d('cloth', lambda q: K.torus(q, V(0, 0, 0.5), 0.085, 0.032, seg=16) and tb(q, [(0.05, 0.07, 0.5), (0.1, 0.13, 0.4), (0.09, 0.15, 0.26)], 0.03, 3, 6))
        d('orange', lambda q: q.lathe([(0.094, 0.67), (0.09, 0.73), (0.0, 0.775)], seg=14).blob(V(0, 0.01, 0.785), (0.03,) * 3, seg=8, rings=5))
        d('wood_b', lambda q: K.pillow(q, V(0, 0.13, 0.36), (0.2, 0.24, 0.11), K.frame(V(0, 0.13, 0.36), X, Z, -Y), 6))
    man('watcher', 'green', 'denim', -3.5, 0.62, -100, 0.95, 'hair', 'short', ((-0.1, -0.2, 0.56), (0.14, -0.14, 0.46)), watcher)

    def girl(d):
        d('yellow', lambda q: q.lathe([(0.17, 0.1), (0.12, 0.38), (0.09, 0.44)], seg=14))
        d('black', lambda q: q.blob(V(0, -0.086, 0.59), (0.022, 0.01, 0.026), seg=7, rings=5))
    man('girl', 'yellow', 'red', -3.55, -0.12, 72, 0.7, 'hair', 'tails', ((-0.12, -0.26, 0.72), (0.2, -0.1, 0.36)), girl)
    x, y, t = -4.38, -0.62, -58
    p, d = on(ground(x, y), 'clubsign', 'wood', G(x, y), (0.36, 0.165), 0.72, lambda q: boxes(q, (-0.36, 0.36, -0.03, 0.0, 0.3, 0.72), bev=0.012), t, at=(0.08, -0.036, 0.46), n=-Y)
    d('paper', lambda q: K.sb(q, -0.33, 0.33, -0.036, -0.026, 0.33, 0.69, 0.004))
    d('wood_b', lambda q: [q.cyl(V(e * 0.26, 0.012, 0.35), 0.02, 0.7, seg=7) for e in (-1, 1)])
    for s, z, h, m in (('GEZIEN:', 0.6, 0.075, 'navy'), ('0', 0.46, 0.12, 'red')):
        num(p, G(x, y), t, s, (0 if s != '0' else -0.2, -0.037, z), h, m)
    num(p, G(x, y), t, 'NOG NIETS', (0, 0.001, 0.52), 0.09, 'cream', Y)
    # hot chocolate, and fireflies for a lamp
    x, y, t = -4.3, 1.45, -70
    p, d = on(ground(x, y), 'jar', 'wood_b', G(x, y), (0.24, 0.17), 0.24, lambda q: boxes(q, (-0.24, 0.24, -0.16, 0.16, 0.17, 0.21), (-0.2, -0.15, -0.13, 0.13, 0, 0.17), (0.15, 0.2, -0.13, 0.13, 0, 0.17), bev=0.01), t, at=(0.12, -0.04, 0.21))
    d('glass', lambda q: q.lathe([(0.07, 0.21), (0.085, 0.24), (0.085, 0.4), (0.055, 0.44), (0.055, 0.47)], V(-0.12, 0.02, 0), 16))
    d('glow', lambda q: [q.blob(V(-0.12 + 0.035 * math.cos(2.4 * j), 0.02 + 0.035 * math.sin(2.4 * j), 0.25 + 0.035 * j), (0.016, 0.016, 0.02), seg=6, rings=5) for j in range(6)])
    d('red', lambda q: q.cyl(V(-0.12, 0.02, 0.475), 0.06, 0.03, seg=14))
    d('cloth', lambda q: q.lathe([(0.03, 0.21), (0.038, 0.28), (0.03, 0.28), (0.0, 0.265)], V(0.13, 0.1, 0), 10))
    busy((-4.02, 0.72, 0.38), (-3.5, 0.62, 0.25), (-3.55, -0.12, 0.22), (-4.38, -0.62, 0.36), (-4.3, 1.45, 0.27))

# ===================================================================== on the right: the road =====================================================================
def road():
    x, y, t = 4.42, -2.35, -28
    p, d = on(ground(x, y), 'busstop', 'yellow', G(x, y), (0.17, 0.165), 1.52, lambda q: q.cyl(V(0, 0, 0.72), 0.028, 1.44, seg=9).cyl(V(0, 0, 0.03), 0.15, 0.06, seg=18, bev=0.01).box(V(-0.24, -0.03, 1.02), V(0.24, 0.03, 1.5), 0.02), t, at=(0, 0, 1.5))
    d('paper', lambda q: boxes(q, (-0.21, 0.21, -0.036, 0.036, 1.05, 1.3)) and boxes(q, (-0.13, 0.13, -0.04, -0.026, 0.62, 0.94), bev=0.004))
    for n, yy in ((-Y, -0.037), (Y, 0.037)):
        num(p, G(x, y), t, 'LIJN 7', (0, yy * 0.86, 1.405), 0.105, 'black', n)
        num(p, G(x, y), t, 'MARS', (0, yy, 1.175), 0.135, 'red', n)
    for j, s in enumerate(('1 X PER', '7 JAAR')):
        num(p, G(x, y), t, s, (0, -0.041, 0.83 - 0.1 * j), 0.052)
    # the hitchhiker from the rover: with a towel, of course
    p, d = ali('hitchhiker', G(3.85, -2.95), -8, 1.08, ground(3.85, -2.95), m='mars', eyes=2, lid='mars', arms=((-0.17, -0.18, 0.3), (0.27, -0.12, 0.4)))
    d('mars', lambda q: q.cyl(V(0.275, -0.125, 0.45), 0.013, 0.07, seg=7))
    d('white', lambda q: q.lathe([(0.0, 0.31), (0.035, 0.3), (0.042, 0.38), (0.034, 0.38), (0.0, 0.33)], V(-0.17, -0.21, 0), 12))
    d('blue', lambda q: K.torus(q, V(0, 0, 0.19), 0.115, 0.034, seg=20, ring=6))
    d('cream', lambda q: K.torus(q, V(0, 0, 0.19), 0.146, 0.008, seg=20, ring=4))
    label(d, 'MARS\nA.U.B.', (0.0, 0.16, 0.24), (0, 1, 0), 0.24, 0.18, 0.062)
    # the neighbours' cow has heard about it
    p, d, h, M, r = cowly('neighbour', G(4.02, -1.0), -14, 0.9, ground(4.02, -1.0), spot='hide_b', seed=4)
    cow_eyes(h)
    h('black', lambda q: [q.blob(V(e * 0.08, -0.13, 0.185), (0.065, 0.02, 0.045), seg=10, rings=6) for e in (-1, 1)] and q.box(V(-0.15, -0.14, 0.195), V(0.15, -0.125, 0.212)))
    h('yellow', lambda q: q.cyl(V(0, 0.05, 0.215), 0.2, 0.016, axis=V(0, 0.3, 1), seg=18).lathe([(0.12, 0.21), (0.1, 0.3), (0.0, 0.32)], V(0, 0.06, 0), 14))
    d('cream', lambda q: [tb(q, [(e * 0.14, -0.62, 0.95), (e * 0.17, -0.72, 0.75), (e * 0.17, -0.74, 0.68)], 0.008, 2, 4) for e in (-1, 1)])
    label(d, 'IK OOK', (0, -0.77, 0.56), -Y, 0.44, 0.22, 0.125, 'yellow', 'black')
    c, t = G(3.5, -1.72), 24
    p, d = on(ground(c.x, c.y), 'packed', 'hide_b', c, (0.27, 0.17), 0.42, lambda q: suitcase(q, 0.52, 0.38, 0.22), t, at=(-0.13, 0, 0.38))
    case_bits(d, 0.52, 0.38, 0.22)
    label(d, 'ZON', (0, -0.113, 0.2), -Y, 0.22, 0.13, 0.085)
    d('yellow', lambda q: q.cyl(V(0.12, 0.0, 0.41), 0.05, 0.16, axis=X, seg=10))
    # a taxi, at its own speed
    c, t = G(4.1, 0.62), 196
    p, d = on(ground(c.x, c.y), 'taxi', 'shell', c, (0.2, 0.28), 0.6, lambda q: K.torus(q, V(0, 0.07, 0.28), 0.12, 0.105, axis=X, seg=20, ring=10) and q.blob(V(0, 0.07, 0.28), (0.13, 0.13, 0.13), seg=14, rings=9), t, at=(0.0, 0.1, 0.59))
    d('snail', lambda q: K.blend(q, [(V(0, 0.1, 0.05), (0.1, 0.32, 0.05)), (V(0, -0.26, 0.12), (0.085, 0.1, 0.12)), (V(0, -0.31, 0.24), (0.085, 0.085, 0.08))], 0.04) and [q.cyl(V(e * 0.045, -0.33, 0.35), 0.013, 0.13, axis=V(e * 0.15, 0, 1), seg=6).blob(V(e * 0.055, -0.33, 0.42), (0.03,) * 3, seg=8, rings=6) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.056, -0.357, 0.422), (0.013, 0.008, 0.015), seg=6, rings=4) for e in (-1, 1)] and q.tube([V(-0.03, -0.39, 0.225), V(0, -0.398, 0.212), V(0.03, -0.39, 0.225)], [0.006] * 3, seg=4))
    d('yellow', lambda q: boxes(q, (-0.15, 0.15, 0.03, 0.11, 0.49, 0.6), bev=0.012))
    for n, yy in ((-Y, 0.029), (Y, 0.111)):
        num(p, c, t, 'TAXI', (0, yy, 0.545), 0.075, 'black', n)
    # you may stand here for seven minutes
    x, y, t = 2.72, 0.98, 20
    p, d = on(ground(x, y), 'parking', 'steel', G(x, y), (0.17, 0.165), 1.2, lambda q: q.cyl(V(0, 0.02, 0.58), 0.022, 1.16, seg=8).cyl(V(0, 0, 0.02), 0.13, 0.05, seg=16), t, at=(0, -0.03, 0.62), n=-Y)
    d('blue', lambda q: boxes(q, (-0.19, 0.19, -0.03, 0.0, 0.8, 1.18), bev=0.02))
    d('cream', lambda q: boxes(q, (-0.19, 0.19, -0.03, 0.0, 0.52, 0.76), bev=0.01))
    num(p, G(x, y), t, 'P', (0, -0.031, 0.99), 0.24, 'white')
    num(p, G(x, y), t, '7 MIN', (0, -0.031, 0.7), 0.075)
    x2, y2 = 2.72, -1.3
    p, d = pet('warden', 'hedgehog', G(x2, y2), -122, 1.0, ground(x2, y2), arms=((-0.08, -0.17, 0.32), (0.14, -0.17, 0.36)))
    hd(d, 'navy', lambda q: q.lathe([(0.1, 0.06), (0.125, 0.11), (0.11, 0.15), (0.0, 0.16)], seg=14).box(V(-0.075, -0.17, 0.06), V(0.075, -0.07, 0.074), 0.004))
    d('paper', lambda q: q.box(V(-0.14, -0.23, 0.3), V(-0.0, -0.2, 0.42)))
    d('yellow', lambda q: q.cyl(V(0.12, -0.21, 0.4), 0.008, 0.12, axis=V(-0.5, 0, 1), seg=5))
    p = PARTS['leg1']                           # the ticket
    c = pt(-30 * D2R, 2.47, 0.42)
    q = Shape()
    fr = facing(c, out(-30 * D2R) + Z * 0.25)
    into(q, lambda b: b.box(V(-0.085, -0.12, 0), V(0.085, 0.12, 0.012)), fr)
    deco(p, 'paper', q)
    decal(deco(p, 'red', K.letters(Shape(), 'BON', fr @ Matrix.Translation(V(0, 0.05, 0.012)), 0.07, 0.006, 0.002)))
    busy((4.42, -2.35, 0.2), (2.72, 0.98, 0.22), (2.72, -1.3, 0.25))

# ===================================================================== behind: a trial flight, milk, and her old stall =====================================================================
def sheep(q, wool):
    r = random.Random(3)
    for a in K.span(0, 2 * PI, 9)[:-1]:
        for z, rr, s in ((0.25, 0.13, 0.085), (0.34, 0.14, 0.09), (0.42, 0.09, 0.085)):
            wool.append((V(math.cos(a + z * 3) * rr, 0.05 + math.sin(a + z * 3) * rr * 1.35, z), s * r.uniform(0.9, 1.1)))

def sheep_bits(d, M, sign_=None):
    W = []
    sheep(None, W)
    d('wool', lambda q: into(q, lambda s: [s.blob(o, (k,) * 3, seg=9, rings=6) for o, k in W] and s.blob(V(0, -0.17, 0.53), (0.07, 0.06, 0.05), seg=9, rings=6), M))
    d('dark', lambda q: into(q, lambda s: K.blend(s, [(V(0, -0.23, 0.44), (0.07, 0.1, 0.085))], 0.035) and [s.blob(V(e * 0.1, -0.19, 0.46), (0.05, 0.02, 0.028), seg=8, rings=5) for e in (-1, 1)] and [s.cyl(V(e * 0.08, y, 0.09), 0.026, 0.18, seg=7) for e in (-1, 1) for y in (-0.06, 0.16)], M))
    d('white', lambda q: into(q, lambda s: [s.blob(V(e * 0.033, -0.31, 0.47), (0.025, 0.016, 0.03), seg=8, rings=5) for e in (-1, 1)], M))
    d('black', lambda q: into(q, lambda s: [s.blob(V(e * 0.031, -0.325, 0.468), (0.011, 0.006, 0.014), seg=6, rings=4) for e in (-1, 1)], M))

def beam():
    x, y = -2.12, 2.68
    c = G(x, y)
    n = V(x, y - UY, 0).normalized()
    f = Fine()
    prof = [(0.46, 0.0), (0.46, 0.14), (0.25, 1.98), (0.21, 1.98), (0.41, 0.14), (0.41, 0.0)]
    K.looped(f.px, [[c + V(r * math.cos(a), r * math.sin(a), z) for r, z in prof] for a in K.span(0, 2 * PI, 14)[:-1]])
    f.look(lambda q: K.looped(q, [[c + V(r * math.cos(a), r * math.sin(a), z) for r, z in [(0.44, 0.1), (0.25, 1.98), (0.235, 1.98), (0.425, 0.1)]] for a in K.span(0, 2 * PI, 30)[:-1]], True))
    p = part('beam', 'beam', f)
    q = Shape()
    K.looped(q, [[c + V(r * math.cos(a), r * math.sin(a), z) for r, z in ((0.4, 0.0), (0.5, 0.0), (0.5, 0.07), (0.45, 0.12), (0.4, 0.12))] for a in K.span(0, 2 * PI, 30)[:-1]], True)
    deco(p, 'trim', q)
    deco(p, 'glow', K.torus(Shape(), c + Z * 1.98, 0.25, 0.02, seg=24))
    deco(p, 'glow', Shape().cyl(c + Z * 0.012, 0.39, 0.02, seg=22))
    nn = (n + Z * 0.114).normalized()
    for a, mc in ((0.0, 0), (2.4, 0.1), (-2.4, 0.2)):
        w = Matrix.Rotation(a, 3, 'Z') @ nn
        o = c + V(w.x, w.y, 0).normalized() * 0.405 + Z * 0.62
        deco(p, 'trim', Shape().cyl(o, 0.1, 0.05, axis=w, seg=14))
        scr(p, o + w * 0.025, w, not mc, mc)
    M = Matrix.Identity(4)
    c2, t = c + Z * 0.72, 150
    p, d = on(None, 'sheep', 'wool', c2, (0.18, 0.24), 0.5, lambda q: q.blob(V(0, 0.05, 0.33), (0.17, 0.24, 0.16), seg=14, rings=9), t, at=(0, 0.06, 0.5))
    sheep_bits(d, M)
    d('hide_b', lambda q: q.lathe([(0.085, 0.5), (0.08, 0.55), (0.0, 0.585)], V(0, -0.2, 0), 12))
    d('steel', lambda q: [K.torus(q, V(e * 0.036, -0.29, 0.53), 0.03, 0.01, axis=Y, seg=12) for e in (-1, 1)])
    busy((x, y, 0.6))
    # who presses the button, and who's next
    x, y = -2.95, 3.22
    p, d = ali('operator', G(x, y), 112, 1.0, ground(x, y), m='alien', eyes=3, arms=((-0.1, -0.19, 0.33), (0.2, -0.2, 0.58)))
    d('dark', lambda q: q.box(V(-0.17, -0.26, 0.3), V(-0.02, -0.17, 0.36), 0.01))
    d('red', lambda q: q.blob(V(-0.095, -0.215, 0.37), (0.03, 0.03, 0.022), seg=9, rings=5))
    label(d, 'GRATIS\nPROEFRIT', (0, 0.092, 0.24), (0, 1, 0), 0.24, 0.15, 0.043)
    x2, y2 = -1.05, 3.28
    p, d = on(ground(x2, y2), 'nextsheep', 'wool', G(x2, y2), (0.18, 0.24), 0.5, lambda q: q.blob(V(0, 0.05, 0.33), (0.17, 0.24, 0.16), seg=14, rings=9), -78, at=(0, 0.06, 0.5))
    sheep_bits(d, M)
    label(d, 'NR 8', (-0.235, 0.06, 0.33), (-1, 0, 0), 0.2, 0.12, 0.07)
    label(d, 'NR 8', (0.235, 0.06, 0.33), (1, 0, 0), 0.2, 0.12, 0.07)
    # a duck pond with a duck who has understood it
    x3, y3 = 0.85, 3.25
    p, d = on(ground(x3, y3), 'pond', 'china_b', G(x3, y3), (0.42, 0.28), 0.14, lambda q: q.prism([V(0.42 * math.cos(a) * (1 + 0.07 * math.sin(3 * a)), 0.3 * math.sin(a) * (1 + 0.1 * math.sin(2 * a)), 0.0) for a in K.span(0, 2 * PI, 26)[:-1]], Z * 0.03), 0, at=(-0.27, 0.12, 0.5))
    d('wood', lambda q: q.cyl(V(-0.27, 0.12, 0.24), 0.045, 0.5, seg=10))
    label(d, 'PAS OP\nDIEP', (-0.27, 0.165, 0.32), Y, 0.3, 0.2, 0.06)
    d('rock', lambda q: [q.blob(V(0.44 * math.cos(a), 0.31 * math.sin(a), 0.02), (0.07, 0.05, 0.045), seg=8, rings=5) for a in K.span(0.2, 2 * PI, 13)])
    d('green', lambda q: [q.cyl(V(-0.1 + 0.3 * i, 0.17 - 0.3 * i, 0.034), 0.06, 0.008, seg=10) for i in (0, 1)] and [K.leaf(q, V(0.38, 0.14, 0.0), V(0.05 * j, 0.02, 0.36 + 0.05 * j), V(0.02, 0, 0), 0.01) for j in (-1, 0, 1)])
    d('duck', lambda q: K.blend(q, [(V(0.1, -0.02, 0.1), (0.15, 0.11, 0.09)), (V(0.01, -0.02, 0.24), (0.08, 0.075, 0.078)), (V(0.22, -0.02, 0.17), (0.05, 0.04, 0.05))], 0.036))
    d('beak', lambda q: q.blob(V(-0.075, -0.02, 0.23), (0.045, 0.04, 0.016), seg=8, rings=5))
    d('black', lambda q: [q.blob(V(-0.045, -0.02 + e * 0.045, 0.262), (0.012, 0.01, 0.014), seg=6, rings=4) for e in (-1, 1)] and [q.cyl(V(0.01 + e * 0.0, -0.02 + e * 0.04, 0.35), 0.006, 0.12, axis=V(0, e * 0.4, 1), seg=5) for e in (-1, 1)])
    d('glow', lambda q: [q.blob(V(0.01, -0.02 + e * 0.065, 0.415), (0.022,) * 3, seg=7, rings=5) for e in (-1, 1)])
    busy((x, y, 0.25), (x2, y2, 0.32), (x3, y3, 0.6))

def milk():
    """They fill up."""
    a = 38 * D2R
    L = U @ Matrix.Rotation(a, 4, 'Z')
    f = Fine()
    into(f.px, lambda q: K.bar(q, V(3.38, 0, 0.17), V(3.12, 0, 2.02), 0.44, 0.09, side=Y) and q.box(V(3.2, -0.22, 0), V(3.62, 0.22, 0.2), 0), L)
    f.look(lambda q: into(q, lambda s: [K.bar(s, V(3.42, e * 0.19, 0.0), V(3.1, e * 0.19, 2.3), 0.05, 0.05, side=Y) for e in (-1, 1)] and [K.bar(s, V(3.42 - 0.32 * t, -0.19, 2.3 * t), V(3.42 - 0.32 * t, 0.19, 2.3 * t), 0.035, 0.035) for t in K.span(0.08, 0.94, 8)], L))
    p = part('ladder', 'wood', f)
    d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, L)))  # noqa: E731
    o = V(3.27, 0, 1.0)
    n = V(0.99, 0, 0.145).normalized()
    M = Matrix.Translation(V(3.34, 0.0, 1.5)) @ Matrix.Rotation(-PI / 2, 4, 'Z')
    H = more_alien(d, M, 'alien_b', eyes=1, arms=((-0.17, -0.2, 0.44), (0.15, -0.22, 0.5)), mouth='smile', turn=20)
    H('red', lambda q: q.lathe([(0.12, 0.085), (0.135, 0.12), (0.1, 0.17), (0.0, 0.18)], seg=14).box(V(-0.08, -0.2, 0.085), V(0.08, -0.09, 0.1), 0.004))
    d('tin', lambda q: into(q, lambda s: s.lathe([(0.0, -0.18), (0.1, -0.18), (0.1, 0.06), (0.055, 0.12), (0.055, 0.17), (0.075, 0.18)], seg=16), Matrix.Translation(V(3.06, 0.0, 2.02)) @ Matrix.Rotation(-1.85, 4, 'Y')))
    d('white', lambda q: q.blob(V(3.03, 0.0, 2.02), (0.05, 0.05, 0.05), seg=8, rings=5))
    scr(p, L @ (o + n * 0.06), L.to_3x3() @ n, True)
    c = L @ V(3.4, 0, 0)
    anchor(ground(c.x, c.y), V(c.x, c.y, GZ), Z)
    busy((c.x, c.y, 0.32))
    c, t = G(1.95, 3.2), 200
    p, d = on(ground(c.x, c.y), 'churns', 'tin', c, (0.34, 0.2), 0.52, lambda q: [q.lathe([(0.0, 0.0), (0.13, 0.0), (0.13, 0.3), (0.07, 0.38), (0.07, 0.44), (0.1, 0.45), (0.1, 0.48), (0.03, 0.5), (0.0, 0.5)], V(x, yy, 0), 20) for x, yy in ((-0.2, 0.02), (0.1, 0.06))], t, at=(-0.2, 0.02, 0.5))
    d('white', lambda q: q.prism([V(0.12 + 0.22 * math.cos(a) * (1 + 0.2 * math.sin(3 * a)), -0.18 + 0.12 * math.sin(a), 0) for a in K.span(0, 2 * PI, 16)[:-1]], Z * 0.012))
    d.lab = None
    num(p, c, t, 'MELK', (-0.2, -0.112, 0.17), 0.062, 'navy')
    K.cat(B, 'pusscat', G(1.98, 2.52), 150, m='cat', pose='sit', size=1.1)
    busy((c.x, c.y, 0.42), (1.98, 2.52, 0.3))

def stall():
    """Klara's old place. It was let within the hour."""
    x, y = 4.0, 2.45
    c = G(x, y)
    host = ground(x, y)
    hx, hy = 0.62, 0.78
    fl = part('stallfloor', 'wood_b', bx(x - hx - 0.06, x + hx + 0.06, y - hy - 0.06, y + hy + 0.06, GZ + GAP, GZ + GAP + 0.135, 0.3), bev=0.012)
    for s in (-0.45, 0.45):
        anchor(host, V(x - 0.1, y + s, GZ), Z, 0.1 if s > 0 else 0)
    scr(fl, V(x + 0.42, y, GZ + GAP + 0.135), Z, True)
    scr(fl, V(x - 0.2, y - 0.4, GZ + GAP + 0.135), Z, False, 0.2)
    z0 = GZ + GAP + 0.135 + GAP
    h, g = 0.98, 0.42
    # three walls; the front is open to the road side
    for nm, b, n, scs in (('stallback', (x - hx, x - hx + 0.13, y - hy, y + hy, z0, z0 + h), -X, ((-0.45, 0.3), (0.45, 0.7))),
                          ('stallside', (x - hx + 0.137, x + hx, y - hy, y - hy + 0.13, z0, z0 + h), -Y, ((-0.28, 0.75), (0.05, 0.25))),
                          ('stallside', (x - hx + 0.137, x + hx, y + hy - 0.13, y + hy, z0, z0 + h), Y, ((-0.28, 0.75), (0.05, 0.25)))):
        f = Fine()
        f.px.box(V(b[0], b[2], b[4]), V(b[1], b[3], b[5]))
        side = n.x == 0

        def look(q):
            u0, u1 = (b[0], b[1]) if side else (b[2], b[3])  # noqa: B023
            k = max(3, round((u1 - u0) / 0.16))
            for i in range(k):
                a, e = u0 + (u1 - u0) * i / k + 0.004, u0 + (u1 - u0) * (i + 1) / k - 0.004
                if side:  # noqa: B023
                    K.sb(q, a, e, b[2], b[3], b[4], b[5], 0.012)  # noqa: B023
                else:
                    K.sb(q, b[0], b[1], a, e, b[4], b[5], 0.012)  # noqa: B023
        f.look(look)
        p = part(nm, 'barn', f)
        q = Shape()
        if side:
            yy = b[2] if n.y < 0 else b[3]
            for zz in (0.08, h - 0.08):
                K.bar(q, V(b[0], yy + n.y * 0.012, z0 + zz), V(b[1], yy + n.y * 0.012, z0 + zz), 0.07, 0.03, side=Z)
            K.bar(q, V(b[0] + 0.05, yy + n.y * 0.012, z0 + 0.1), V(b[1] - 0.05, yy + n.y * 0.012, z0 + h - 0.1), 0.06, 0.028, side=Z)
        else:
            for yy in (-0.5, 0.0, 0.5):
                K.bar(q, V(b[0] - 0.012, y + yy, z0), V(b[0] - 0.012, y + yy, z0 + h), 0.03, 0.07, side=X)
        deco(p, 'cream', q)
        for u, w in scs:
            o = V(x + u, b[2] if n.y < 0 else b[3], z0 + w) if side else V(b[0], y + u, z0 + w)
            scr(p, o, n, u < 0, 0.0 if u < 0 else 0.2)
    # the roof, thatched
    for e in (-1, 1):
        f = Fine()
        a = V(x + e * 0.0, y - hy - 0.12, z0 + h + g)
        dv = V(e * (hx + 0.16), 0, -g - 0.05)
        up_ = V(e * (g + 0.05), 0, hx + 0.16).normalized()
        a = a + V(e * 0.004, 0, 0)
        P = [a, a + dv, a + dv + up_ * 0.13, a + V(0, 0, 0.13 / up_.z)]
        f.px.prism(P, Y * (2 * hy + 0.24))

        def roof(q):
            for j in range(5):
                t0, t1 = j / 5, (j + 1) / 5 + 0.03
                q.prism([a + dv * t0, a + dv * min(t1, 1.0), a + dv * min(t1, 1.0) + up_ * 0.13, a + dv * t0 + up_ * 0.095], Y * (2 * hy + 0.24), 0.012)  # noqa: B023
        f.look(roof)
        p = part('stallroof', 'thatch', f)
        n = up_
        scr(p, a + dv * 0.5 + up_ * 0.13 + Y * (hy + 0.12 - 0.5), n, True)
        scr(p, a + dv * 0.5 + up_ * 0.13 + Y * (hy + 0.12 + 0.5), n, False, 0.1)
        if e > 0:
            fr = facing(a + dv * 0.96 + Y * (hy + 0.12) - Z * 0.02 + X * 0.03, X)
            dd = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, fr)))  # noqa: B023,E731
            label(dd, 'B&B DE EGEL', (0, -0.12, 0.0), Z, 1.05, 0.2, 0.125, 'paper', 'black', 0.03)
        else:
            deco(p, 'thatch', Shape().cyl(V(x, y, z0 + h + g + 0.13), 0.09, 2 * hy + 0.26, axis=Y, seg=10))
            fr = facing(a + dv * 0.96 + Y * (hy + 0.12) - Z * 0.02 - X * 0.03, -X)
            dd = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, fr)))  # noqa: B023,E731
            label(dd, 'STAL 7', (0, -0.12, 0.0), Z, 0.6, 0.18, 0.115, 'wood', 'cream', 0.03)
    # the new tenants
    zf = GZ + GAP + 0.135 + GAP
    p, d = pet('landlady', 'hedgehog', V(x + 0.42, y - 0.42, zf), 78, 0.86, fl, arms=((-0.18, -0.08, 0.42), (0.12, -0.13, 0.26)))
    d('cloth', lambda q: into(q, lambda s: s.blob(V(0, -0.055, 0.17), (0.09, 0.075, 0.12), seg=12, rings=8), d.M))
    hd(d, 'white', lambda q: q.lathe([(0.1, 0.06), (0.12, 0.1), (0.08, 0.15), (0.0, 0.16)], seg=14))
    c2 = V(x - 0.14, y + 0.24, zf)
    p, d = on(fl, 'bunk', 'wood', c2, (0.24, 0.36), 0.7, lambda q: [boxes(q, (-0.22, 0.22, -0.35, 0.35, zz, zz + 0.04), bev=0.008) for zz in (0.1, 0.44)] and [q.cyl(V(a_ * 0.21, b_ * 0.34, 0.36), 0.022, 0.72, seg=7) for a_ in (-1, 1) for b_ in (-1, 1)], 0, at=(0, -0.24, 0.66))
    for zz, m in ((0.14, 'cloth'), (0.48, 'yellow')):
        look, bits, H2 = R.critter('hedgehog', legs=False, eyes='shut')
        M2 = Matrix.Translation(V(0.0, 0.3, zz + 0.09)) @ Matrix.Rotation(PI / 2, 4, 'X') @ Matrix.Scale(0.72, 4)
        d('hedgehog', lambda q: into(q, lambda s: s.blob(V(0, 0, 0.47), (0.12, 0.11, 0.11), seg=12, rings=8).blob(V(0, 0.08, 0.45), (0.04, 0.06, 0.04), seg=8, rings=5), M2))  # noqa: B023
        d('spine', lambda q: into(q, lambda s: [s.cyl(V(0.1 * math.cos(t), -0.02 + 0.09 * math.sin(t), 0.53), 0.013, 0.08, axis=V(math.cos(t), math.sin(t) - 0.2, 0.8), r2=0.002, seg=4) for t in K.span(0, 2 * PI, 16)], M2))  # noqa: B023
        d('black', lambda q: into(q, lambda s: s.blob(V(0, 0.14, 0.45), (0.018,) * 3, seg=6, rings=5), M2))  # noqa: B023
        d(m, lambda q: K.blend(q, [(V(0, 0.12, zz + 0.1), (0.2, 0.22, 0.09))], 0.05))  # noqa: B023
    c3 = V(x + 0.42, y + 0.44, zf)
    p, d = on(fl, 'reception', 'wood_b', c3, (0.165, 0.2), 0.34, lambda q: boxes(q, (-0.15, 0.15, -0.2, 0.2, 0, 0.3), (-0.17, 0.17, -0.22, 0.22, 0.3, 0.34), bev=0.012), 0)
    label(d, 'VOL', (0.151, 0, 0.17), X, 0.28, 0.15, 0.1, 'paper', 'red')
    busy(*[(x + a_ * 0.4, y + b_ * 0.45, 0.5) for a_ in (-1, 1) for b_ in (-1, 1)])

# ===================================================================== under the meadow =====================================================================
def wallsign(key, m, s, u, v, w, h, size, ink='black'):
    """A board on the back wall of a burrow. s may have several lines."""
    fr, _, _ = HOLES[key]
    p = SOIL[key]
    deco(p, m, into(Shape(), lambda q: K.sb(q, u - w / 2, u + w / 2, v - h / 2, v + h / 2, 0.0, 0.17, 0.008), fr))
    ls = s.split('\n')
    for i, t in enumerate(ls):
        decal(deco(p, ink, K.letters(Shape(), t, fr @ Matrix.Translation(V(u, v + ((len(ls) - 1) / 2 - i) * size * 1.4, 0.17)), size, 0.008, 0.002, 1.05, curve=2)))

def saucer(d, c, r=0.13, tilt=None, m='china', b='china_b', cup=False):
    """A saucer at c, and perhaps the cup that belongs on it."""
    M = Matrix.Translation(V(*c)) @ (tilt or Matrix.Identity(4))
    d(m, lambda q: into(q, lambda s: s.lathe([(r * 0.45, 0.0), (r, 0.03), (r, 0.042), (r * 0.45, 0.014), (0.0, 0.014)], seg=16), M))
    d(b, lambda q: into(q, lambda s: K.torus(s, V(0, 0, 0.036), r * 0.88, 0.009, seg=16, ring=4), M))
    if cup:
        d(m, lambda q: into(q, lambda s: s.lathe([(r * 0.3, 0.014), (r * 0.52, 0.05), (r * 0.56, 0.12), (r * 0.48, 0.12), (0.0, 0.09)], seg=12) and K.torus(s, V(r * 0.68, 0, 0.07), 0.026, 0.008, axis=Y, seg=8, ring=4), M))

def burrows():
    wd = lambda key, m, fn: deco(SOIL[key], m, into(Shape(), fn, HOLES[key][0]))  # noqa: E731
    who = lambda key, name, kind, u, arms, k=0.95, t=0, deep=0.4, eyes='open', **kw: nook_being(key, name, kind, u, *R.critter(kind, arms, True, eyes, 'pale')[:2], k, t, deep, 0.585, **kw)  # noqa: E731
    HD = Matrix.Translation(V(0, -0.01, 0.47))
    # in front: the world championship of throwing saucers, from the left to the right
    a, b, c = (0, 0), (1, 0), (2, 0)
    wallsign(a, 'paper', 'SCHOTEL\nWERPEN', -0.1, 0.07, 0.86, 0.42, 0.14, 'red')
    p, d = who(a, 'thrower', 'rabbit', 0.62, ((0.02, -0.14, 0.38), (0.36, -0.12, 0.42)), 1.0, 20, 0.44)
    d('red', lambda q: q.lathe([(0.128, 0.1), (0.13, 0.2), (0.105, 0.3)], seg=14))
    d.w('cream', '7', (0, -0.135, 0.21), 0.11)
    d('yellow', lambda q: into(q, lambda s: K.torus(s, V(0, 0, 0.055), 0.098, 0.014, seg=14, ring=5), HD))
    saucer(d, (0.42, -0.14, 0.4), 0.12, Matrix.Rotation(-0.35, 4, 'Y'))
    p, d = nook(a, 'plates', 'china', -0.82, (0.19, 0.17), 0.42, lambda q: [q.lathe([(0.08, 0.05 * j), (0.165, 0.05 * j + 0.03), (0.165, 0.05 * j + 0.042), (0.0, 0.05 * j + 0.02)], V(0.012 * math.sin(j * 2.1), 0.012 * math.cos(j * 1.7), 0), 16) for j in range(8)], 0, 0.4)
    d('china_b', lambda q: [K.torus(q, V(0.012 * math.sin(j * 2.1), 0.012 * math.cos(j * 1.7), 0.05 * j + 0.036), 0.155, 0.01, seg=16, ring=4) for j in range(8)])
    wallsign(b, 'paper', 'FINALE', 0.22, 0.17, 0.72, 0.2, 0.12, 'red')
    for u, v, w, t in ((-0.88, 0.12, 0.42, 0.3), (-0.35, 0.02, 0.5, -0.2), (0.85, 0.12, 0.46, 0.4)):
        saucer(lambda m, fn: wd(b, m, fn), (u, v, w), 0.13, Matrix.Rotation(-PI / 2 + 0.35, 4, 'X') @ Matrix.Rotation(t, 4, 'Y'))  # noqa: B023
        wd(b, 'cream', lambda q: [tb(q, [(u - 0.12, v + 0.05 * e, w), (u - 0.22, v + 0.05 * e - 0.02, w - 0.15), (u - 0.26, v + 0.06 * e - 0.03, 0.05)], [0.007, 0.006, 0.004], 3, 4) for e in (-1, 0, 1)])  # noqa: B023
    for nm, kind, u, m in (('fan', 'mole', -0.62, 'cloth'), ('fan', 'mouse', 0.02, 'yellow'), ('fan', 'hedgehog', 0.6, 'teal')):
        p, d = who(b, nm, kind, u, ((-0.12, -0.15, 0.3), (0.2, -0.12, 0.34)), 0.74, 0, 0.52, z=0.0)
        saucer(d, (0.02, -0.19, 0.24), 0.1, None, 'china', 'china_b', True)
        d(m, lambda q: K.torus(q, V(0, 0, 0.375), 0.085, 0.026, seg=14, ring=5))  # noqa: B023
        if kind == 'hedgehog':
            d('spine', lambda q: [q.cyl(V(0.12 * math.cos(t), 0.05 + 0.07 * math.sin(t) * 0.8, z), 0.018, 0.1, axis=V(math.cos(t), 0.8, 0.3), r2=0.002, seg=4) for z in (0.18, 0.4) for t in K.span(0.2, PI - 0.2, 5)])
    wallsign(c, 'paper', 'STAND\n0 - 77', 0.24, 0.08, 0.62, 0.38, 0.12, 'black')
    p, d = who(c, 'catcher', 'rabbit', -0.55, ((-0.3, -0.12, 0.54), (0.26, -0.14, 0.5)), 1.0, -16, 0.42)
    d('blue', lambda q: q.lathe([(0.128, 0.1), (0.13, 0.2), (0.105, 0.3)], seg=14))
    d('wood_b', lambda q: [q.blob(V(x, y, z), (0.07, 0.045, 0.075), seg=9, rings=6) for x, y, z in ((-0.31, -0.13, 0.57), (0.27, -0.15, 0.53))])
    p, d = nook(c, 'shards', 'china', 0.66, (0.3, 0.17), 0.26, lambda q: [into(q, lambda s_: s_.prism([V(-0.06, -0.04, 0), V(0.07, -0.05, 0), V(0.02, 0.08, 0)], Z * 0.018), Matrix.Translation(V(x, y, z)) @ Matrix.Rotation(t, 4, 'Z') @ Matrix.Rotation(t * 1.7, 4, 'X')) for x, y, z, t in ((r.uniform(-0.26, 0.26) * (1 - z / 0.3), r.uniform(-0.13, 0.13), z, r.uniform(0, 6)) for r in (random.Random(5),) for z in K.span(0.03, 0.22, 26))] and q.blob(V(0, 0, 0.0), (0.27, 0.14, 0.12), seg=12, rings=6), 0, 0.42)
    d('china_b', lambda q: [q.cyl(V(x, y, z), 0.05, 0.012, axis=V(x, y - 0.2, 0.6), seg=8) for x, y, z in ((-0.12, -0.1, 0.11), (0.14, -0.08, 0.1), (0.02, -0.12, 0.05))])
    d('wood', lambda q: q.cyl(V(0.2, 0.06, 0.36), 0.013, 0.66, axis=V(0.15, 0.1, 1), seg=6))
    # on the left: where the saucers come from
    s = (0, 1)
    wallsign(s, 'yellow', 'SCHOTELS OP', -0.12, 0.2, 0.9, 0.16, 0.11)
    wd(s, 'wood_b', lambda q: boxes(q, *[(-0.72, 0.42, v, v + 0.035, 0.0, 0.26) for v in (-0.42, -0.17)]))
    for v in (-0.385, -0.135):
        for i in range(5):
            u = -0.6 + 0.22 * i
            wd(s, 'china', lambda q: into(q, lambda b_: b_.lathe([(0.04, 0.0), (0.075, 0.05), (0.08, 0.13), (0.068, 0.13), (0.0, 0.1)], seg=12) and K.torus(b_, V(0.1, 0, 0.07), 0.034, 0.01, axis=Y, seg=8, ring=4), Matrix.Translation(V(u, v, 0.15)) @ Matrix.Rotation(-PI / 2, 4, 'X')))  # noqa: B023
    p, d = who(s, 'chinashop', 'mole', 0.72, ((-0.22, -0.08, 0.44), (0.22, -0.08, 0.44)), 0.98, -12, 0.42)
    d('cloth_b', lambda q: K.sheet(q, [[V(-0.09 + 0.18 * i, -0.115 - 0.01 * j, 0.32 - 0.06 * j) for j in range(5)] for i in range(2)], 0.012))
    p, d = nook(s, 'counter', 'wood', -0.12, (0.42, 0.17), 0.34, lambda q: boxes(q, (-0.4, 0.4, -0.14, 0.16, 0, 0.3), (-0.43, 0.43, -0.17, 0.18, 0.3, 0.34), bev=0.012), 0, 0.5, at=(-0.3, 0, 0.34), n=Z)
    d('gold', lambda q: q.lathe([(0.05, 0.34), (0.05, 0.355), (0.035, 0.385), (0.0, 0.39)], V(0.3, -0.03, 0), 12))
    label(d, 'WEL KOPJES', (0, -0.141, 0.16), -Y, 0.66, 0.15, 0.095)
    # on the right: fireflies are charged
    s = (2, 1)
    wallsign(s, 'paper', 'OPLADEN\n7 CENT', -0.3, 0.09, 0.6, 0.38, 0.115, 'navy')
    for i in range(6):
        u = 0.14 + 0.14 * i
        wd(s, 'white', lambda q: boxes(q, (u - 0.05, u + 0.05, 0.04, 0.16, 0.0, 0.1), bev=0.01))  # noqa: B023
        if i != 3:
            wd(s, 'dark', lambda q: tb(q, [(u, 0.09, 0.1), (u, -0.04, 0.2), (u + 0.02, -0.12 - 0.05 * (i % 2), 0.2)], 0.008, 3, 4) and into(q, lambda b_: b_.blob(V(0, 0.03, 0), (0.03, 0.045, 0.03), seg=8, rings=5), Matrix.Translation(V(u + 0.02, -0.15 - 0.05 * (i % 2), 0.2))))  # noqa: B023
            wd(s, 'glow', lambda q: q.blob(V(u + 0.02, -0.2 - 0.05 * (i % 2), 0.2), (0.036, 0.045, 0.036), seg=9, rings=6))  # noqa: B023
            wd(s, 'white', lambda q: [q.blob(V(u + 0.02 + e * 0.045, -0.13 - 0.05 * (i % 2), 0.17), (0.04, 0.02, 0.008), seg=7, rings=4) for e in (-1, 1)])  # noqa: B023
    p, d = who(s, 'electrician', 'hedgehog', -0.62, ((-0.18, -0.1, 0.2), (0.2, -0.17, 0.44)), 0.95, 24, 0.44)
    d('spine', lambda q: [q.cyl(V(0.12 * math.cos(t), 0.05 + 0.07 * math.sin(t) * 0.8, z), 0.018, 0.1, axis=V(math.cos(t), 0.8, 0.3), r2=0.002, seg=4) for z in (0.14, 0.3, 0.46) for t in K.span(0.2, PI - 0.2, 5)])
    d('orange', lambda q: into(q, lambda s_: s_.lathe([(0.115, 0.04), (0.11, 0.1), (0.06, 0.15), (0.0, 0.16)], seg=14), HD))
    d('dark', lambda q: q.cyl(V(0.2, -0.2, 0.47), 0.022, 0.09, axis=Y, seg=8))
    p, d = nook(s, 'dynamo', 'steel', 0.42, (0.3, 0.17), 0.36, lambda q: q.cyl(V(-0.08, 0, 0.17), 0.15, 0.26, axis=Y, seg=18, bev=0.015).box(V(-0.26, -0.13, 0), V(0.28, 0.13, 0.05), 0.01), 0, 0.44)
    d('red', lambda q: K.torus(q, V(-0.08, -0.135, 0.17), 0.105, 0.016, axis=Y, seg=16, ring=5))
    d('wood', lambda q: K.bar(q, V(-0.08, -0.15, 0.17), V(0.08, -0.15, 0.3), 0.03, 0.02) and q.cyl(V(0.08, -0.17, 0.3), 0.02, 0.07, axis=Y, seg=7))
    d('lamp', lambda q: q.cyl(V(0.2, 0, 0.11), 0.03, 0.12, seg=9).blob(V(0.2, 0, 0.21), (0.05, 0.05, 0.06), seg=10, rings=7))
    # behind: a treasure hunter, the pictures, and mice who know
    s = (0, 2)
    wallsign(s, 'wood_b', 'SCHATGRAVEN', 0.1, 0.18, 0.98, 0.18, 0.115, 'cream')
    p, d = who(s, 'digger', 'mole', -0.42, ((-0.16, -0.14, 0.26), (0.18, -0.17, 0.3)), 1.0, 22, 0.42)
    d('dark', lambda q: K.torus(q, HD @ V(0, 0, 0.0), 0.115, 0.012, axis=Y, seg=16, ring=4, a0=0, a1=180) and [q.blob(HD @ V(e * 0.115, 0, 0), (0.028, 0.045, 0.045), seg=8, rings=5) for e in (-1, 1)] and q.cyl(V(0.24, -0.23, 0.22), 0.012, 0.42, axis=V(0.3, -0.25, -0.9), seg=6))
    d('red', lambda q: K.torus(q, V(0.32, -0.3, 0.025), 0.085, 0.018, seg=16, ring=5))
    p, d = nook(s, 'treasure', 'soil_c', 0.5, (0.32, 0.17), 0.24, lambda q: q.blob(V(0, 0, 0.0), (0.3, 0.16, 0.16), seg=14, rings=7), 0, 0.42)
    d('tin', lambda q: q.cyl(V(-0.06, -0.06, 0.17), 0.065, 0.14, axis=V(-0.4, -0.2, 1), seg=14))
    d('cloth', lambda q: q.cyl(V(-0.06, -0.06, 0.17), 0.067, 0.07, axis=V(-0.4, -0.2, 1), seg=14))
    d('gold', lambda q: q.lathe([(0.07, 0.12), (0.066, 0.14), (0.045, 0.21), (0.0, 0.225)], V(0.14, 0.0, 0), 12))
    d('steel', lambda q: K.torus(q, V(0.02, -0.14, 0.12), 0.05, 0.016, axis=V(0.2, -1, 0.3), seg=12, ring=5, a0=0, a1=250))
    s = (1, 2)
    sc = lambda m, fn: deco(SOIL[s], m, into(Shape(), fn, HOLES[s][0] @ Matrix.Translation(V(0, -0.11, 0))))  # noqa: E731
    sc('cloth_b', lambda q: K.sb(q, -0.62, 0.62, -0.2, 0.42, 0.0, 0.15, 0.008))
    sc('navy', lambda q: K.sb(q, -0.58, 0.58, -0.16, 0.38, 0.15, 0.158, 0.0))
    sc('yellow', lambda q: q.prism([V(-0.08, 0.21, 0.158), V(0.08, 0.21, 0.158), V(0.17, -0.16, 0.158), V(-0.17, -0.16, 0.158)], Z * 0.004))
    sc('steel', lambda q: q.blob(V(0, 0.22, 0.16), (0.2, 0.045, 0.01), seg=14, rings=4).blob(V(0, 0.26, 0.16), (0.09, 0.05, 0.01), seg=12, rings=4))
    sc('cow', lambda q: q.box(V(-0.08, 0.02, 0.162), V(0.07, 0.11, 0.172), 0.0).box(V(-0.13, 0.08, 0.162), V(-0.06, 0.15, 0.172)) and [q.box(V(x, -0.04, 0.162), V(x + 0.022, 0.04, 0.172)) for x in (-0.08, -0.045, 0.02, 0.048)])
    sc('hide', lambda q: q.box(V(-0.02, 0.05, 0.172), V(0.04, 0.1, 0.176)).box(V(-0.08, 0.11, 0.172), V(-0.06, 0.14, 0.176)))
    decal(sc('yellow', lambda q: [K.letters(q, t, Matrix.Translation(V(u, v, 0.158)), 0.085, 0.006, 0.002, 1.05, curve=2) for t, u, v in (('DE KOE', -0.38, 0.28), ('DEEL 7', 0.38, 0.28))]))
    for u, m, eyes in ((-0.5, 'mole', 'open'), (0.06, 'mole', 'open'), (0.62, 'mouse', 'shut')):
        # they sit with their backs to the way out
        p, d = who(s, 'viewer', m, u, ((-0.12, -0.14, 0.27), (0.14, -0.14, 0.3)), 0.8, 180, 0.58, eyes, at=(0, 0.165 * 0.8, 0.18), n=Y)
        d('wood', lambda q: q.cyl(V(0, 0.0, 0.03), 0.13, 0.05, seg=12))
        if u < 0.3:
            d('red', lambda q: q.lathe([(0.05, 0.2), (0.07, 0.31), (0.0, 0.31)], V(0.0, -0.18, 0), 10))
            d('cream', lambda q: [q.blob(V(0.035 * math.cos(t), -0.18 + 0.035 * math.sin(t), 0.33), (0.028,) * 3, seg=6, rings=4) for t in K.span(0, 2 * PI, 6)[:-1]])
        else:
            label(d, 'ZZZ', (0, 0.115, 0.22), Y, 0.17, 0.1, 0.06)
    s = (2, 2)
    wallsign(s, 'paper', 'ZIJ ZIJN ER', 0.0, 0.16, 0.86, 0.19, 0.115, 'red')
    for nm, u, t, arms in (('believer', -0.66, 14, ((-0.24, -0.1, 0.52), (0.24, -0.1, 0.52))), ('believer', 0.66, -14, ((-0.2, -0.05, 0.24), (0.04, -0.17, 0.42)))):
        p, d = who(s, nm, 'mouse', u, arms, 0.98, t, 0.42)
        d('tin', lambda q: into(q, lambda s_: s_.lathe([(0.12, 0.045), (0.105, 0.09), (0.03, 0.25), (0.0, 0.26)], seg=9), HD))
        d('steel', lambda q: into(q, lambda s_: s_.tube([V(0, 0, 0.25), V(0.02, 0, 0.3), V(-0.01, 0, 0.34)], [0.008] * 3, seg=4).blob(V(-0.01, 0, 0.35), (0.018,) * 3, seg=6, rings=5), HD))
    p, d = nook(s, 'radio', 'cloth', 0.0, (0.26, 0.17), 0.36, lambda q: q.box(V(-0.24, -0.13, 0.02), V(0.24, 0.13, 0.32), 0.04), 0, 0.44, at=(0.0, 0.0, 0.32), n=Z)
    d('cream', lambda q: q.cyl(V(-0.11, -0.132, 0.17), 0.09, 0.012, axis=Y, seg=16))
    d('glow', lambda q: boxes(q, (0.03, 0.2, -0.137, -0.125, 0.19, 0.27)))
    d('dark', lambda q: [q.cyl(V(x, -0.138, 0.11), 0.026, 0.02, axis=Y, seg=9) for x in (0.06, 0.16)] and [q.cyl(V(e * 0.12, 0.05, 0.42), 0.006, 0.26, axis=V(e * 0.5, 0, 1), seg=4) for e in (-1, 1)])

def vault():
    """In the middle of it all: an earlier visit."""
    z = G1 + 0.006
    fl = part('vaultfloor', 'soil_c', bx(-1.59, 1.59, -1.24, 1.24, z, 0.58, 0.4), bev=0.015)
    for x, y, mc in ((-0.35, -0.95, 0), (1.25, 0.95, 0.1)):
        scr(fl, V(x, y, 0.58), Z, not mc, mc)
    for (x0, x1, y0, y1), h in FOUND.items():
        anchor(h, V((-1 if x0 < 0 else 1) * 1.22, (-1 if y0 < 0 else 1) * 0.3, G1), Z, 0.1)
    for x0, x1, y0, y1, n in ((-1.596, 1.596, -1.246, -1.1, -Y), (-1.596, 1.596, 1.1, 1.246, Y), (-1.596, -1.45, -1.093, 1.093, -X), (1.45, 1.596, -1.093, 1.093, X)):
        side = n.x == 0

        def look(q):
            a0, a1 = (x0, x1) if side else (y0, y1)  # noqa: B023
            k = 9 if side else 6  # noqa: B023
            for j in range(k):
                u, v = a0 + (a1 - a0) * j / k + 0.004, a0 + (a1 - a0) * (j + 1) / k - 0.004
                w = 0.006 * (j % 3)
                if side:  # noqa: B023
                    K.sb(q, u, v, y0 + w, y1 - w, 0.587, 1.745 - 0.02 * (j % 2), 0.014)  # noqa: B023
                else:
                    K.sb(q, x0 + w, x1 - w, u, v, 0.587, 1.745 - 0.02 * (j % 2), 0.014)  # noqa: B023
        f = Fine()
        f.px.box(V(x0, y0, 0.587), V(x1, y1, 1.745), 0)
        f.look(look)
        p = part('shaft', 'wood_b', f)
        if n.y > 0:
            back = p
        c = V((x0 + x1) / 2, (y0 + y1) / 2, 1.15) + n * 0.073
        t = X if side else Y
        for s in (-1, 1):
            scr(p, c + t * s * (0.8 if side else 0.6), n, s < 0, 0.0 if s < 0 else 0.1)
    F0 = lambda x, y: V(x, y, 0.58 + GAP)  # noqa: E731
    # their first saucer, on its nose since 1937
    c = F0(-0.72, 0.42)
    M = Matrix.Translation(V(0, 0, 0.36)) @ Matrix.Rotation(0.42, 4, 'Y') @ Matrix.Rotation(-0.25, 4, 'X')
    p, d = on(fl, 'wreck', 'tin', c, (0.46, 0.42), 0.6, lambda q: into(q, lambda s: s.lathe([(0.0, -0.13), (0.3, -0.1), (0.56, 0.0), (0.56, 0.03), (0.26, 0.13), (0.0, 0.15)], seg=28), M), 0, at=(-0.2, -0.27, 0.62))
    d('trim', lambda q: into(q, lambda s: K.torus(s, V(0, 0, 0.015), 0.565, 0.025, seg=28, ring=5), M))
    d('teal', lambda q: into(q, lambda s: s.lathe([(0.24, 0.13), (0.21, 0.27), (0.12, 0.35), (0.0, 0.375)], seg=18), M))
    d('cloth', lambda q: into(q, lambda s: [s.box(V(0.36 - 0.1, -0.035 + 0.0, 0.085), V(0.36 + 0.1, 0.035, 0.105), 0.008, Matrix.Translation(V(0.36, -0.2, 0.09)) @ Matrix.Rotation(t, 4, 'Z') @ Matrix.Translation(V(-0.36, 0, -0.09))) for t in (0.5, 2.1)], M))
    d('soil', lambda q: q.blob(V(0.3, 0.05, 0.0), (0.3, 0.36, 0.14), seg=14, rings=6))
    decal(d('navy', lambda q: into(q, lambda s: K.bend(K.letters(s, '1937', Matrix.Identity(4), 0.12, 0.01, 0.002, 1.1, curve=2), lambda v: V(v.x, -0.42 + v.y * 0.95 + 0.0, 0.085 + v.z + 0.02 + v.y * 0.32)), M)))
    # he's waiting for the breakdown service
    p, d = on(fl, 'grandpa', 'cloth', F0(0.72, 0.32), (0.3, 0.27), 0.66, lambda q: boxes(q, (-0.28, 0.28, -0.22, 0.2, 0.05, 0.22), (-0.27, 0.27, 0.12, 0.27, 0.1, 0.66), (-0.33, -0.22, -0.24, 0.2, 0.05, 0.36), (0.22, 0.33, -0.24, 0.2, 0.05, 0.36), bev=0.04), -34, at=(0.0, 0.19, 0.66))
    H = more_alien(d, Matrix.Translation(V(0, -0.05, 0.21)) @ Matrix.Scale(0.86, 4), 'alien', legs=False, eyes=2, lid='alien', arms=((-0.2, -0.2, 0.2), (0.17, -0.22, 0.26)))
    H('white', lambda q: q.blob(V(0, -0.1, -0.12), (0.07, 0.04, 0.11), seg=10, rings=7) and [q.blob(V(e * 0.04, -0.125, -0.05), (0.045, 0.02, 0.018), seg=8, rings=5) for e in (-1, 1)])
    H('steel', lambda q: [K.torus(q, V(e * 0.062, -0.155, 0.045), 0.05, 0.008, axis=Y, seg=14, ring=4) for e in (-1, 1)])
    d('alien', lambda q: [tb(q, [(e * 0.07, -0.08, 0.26), (e * 0.1, -0.28, 0.25), (e * 0.1, -0.3, 0.05)], 0.035, 3, 6) for e in (-1, 1)])
    d('red', lambda q: [q.blob(V(e * 0.1, -0.35, 0.035), (0.05, 0.09, 0.035), seg=9, rings=5) for e in (-1, 1)])
    saucer(d, (0.16, -0.26, 0.42), 0.075, None, 'china', 'china_b', True)
    # and has had the same opponent all that time
    p, d = pet('cardplayer', 'mole', F0(0.32, -0.62), 150, 0.94, fl, arms=((-0.1, -0.19, 0.32), (0.12, -0.18, 0.34)))
    d('paper', lambda q: [q.box(V(-0.04, -0.004, 0), V(0.04, 0.004, 0.12), 0, Matrix.Translation(V(-0.02, -0.22, 0.31)) @ Matrix.Rotation(t, 4, 'Y')) for t in (-0.5, -0.15, 0.2, 0.55)])
    hd(d, 'green', lambda q: q.box(V(-0.1, -0.2, 0.03), V(0.1, -0.06, 0.04), 0.004) and K.torus(q, V(0, 0, 0.035), 0.108, 0.012, seg=14, ring=4))
    p, d = on(fl, 'cardtable', 'wood', F0(0.98, -0.5), (0.22, 0.2), 0.36, lambda q: q.cyl(V(0, 0, 0.34), 0.22, 0.035, seg=18).cyl(V(0, 0, 0.17), 0.035, 0.32, seg=8).cyl(V(0, 0, 0.015), 0.12, 0.03, seg=12), 20, at=(0.0, -0.1, 0.357))
    d('paper', lambda q: [q.box(V(x - 0.032, y - 0.045, 0.357), V(x + 0.032, y + 0.045, 0.363), 0) for x, y in ((-0.12, 0.05), (0.13, 0.04))])
    d('glow', lambda q: q.lathe([(0.04, 0.36), (0.05, 0.42), (0.03, 0.48), (0.0, 0.48)], V(0.02, 0.09, 0), 12))
    p, d = on(fl, 'pech', 'red', F0(-0.95, -0.55), (0.24, 0.165), 0.62, lambda q: q.prism([V(-0.27, -0.02, 0.18), V(0.27, -0.02, 0.18), V(0.0, -0.02, 0.64)], Y * 0.04, 0.012) and boxes(q, (-0.22, 0.22, -0.13, 0.13, 0, 0.04), (-0.02, 0.02, -0.02, 0.02, 0.02, 0.2), bev=0.008), -12, at=(0.0, 0.0, 0.64))
    d('paper', lambda q: q.prism([V(-0.17, -0.026, 0.235), V(0.17, -0.026, 0.235), V(0.0, -0.026, 0.525)], Y * 0.052))
    num(p, F0(-0.95, -0.55), -12, 'PECH', (0, -0.027, 0.275), 0.06)
    label(lambda m, fn, paint=False: (decal(deco(back, m, fn(Shape()))) if paint else deco(back, m, fn(Shape()))), 'DIE KOMEN ZO', (0.55, 1.1, 1.42), -Y, 1.3, 0.22, 0.12, 'paper', 'black', 0.04)

STEPS = [earth, vault, burrows, legs, bowl, stairs, cellar, cabins_floor, lower_deck, ring, hull, salon, dome, onhull, klara, crew, luggage, crop, club, road, beam, milk, stall, meadow]

# ===================================================================== put it together =====================================================================
for step in STEPS:
    step()

K.fewer_shades(K.FAMILIES + (('white', 'paper'), ('mask', 'dark'), ('gold', 'beak'), ('cream', 'pale'), ('cloth_b', 'cream')))
B.join()
print('faces nobody sees:', K.cull_hidden(), 'and too many:', lighter(0.38, 0.0025))
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.64, edge=0.13, grime=0.08, base=0.95, decal_ao=0.35, grain=GRAIN)
    print('meshes saved:', K.mix_colours(ROOT, 'ufo'))
B.save(ROOT, 'ufo')
