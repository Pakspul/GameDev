"""The submarine for Unscrew: the Aalscholver 7 (a cormorant) is looking for the ocean, and has been lost in the village pond of Klein Water for a week.

It's far too big for the pond: the bow is stuck in one bank and the stern hangs over the other. The crew hasn't noticed, because nobody has the heart to
tell them. The village plays the ocean for them, with a cardboard whale, a sheet for the waves, a herring cart for the smell and a man who salts the pond.
The front of the pond is cut open: on its bed the sticklebacks have a fleet of their own. In the soil live those who help, and the eels, who do know the way.
Nothing is static.

Builds the scene from scratch, saves blender/unscrew/submarine.blend and exports games/unscrew/real/submarine.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/submarine.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, outwards, or down from the foundation:
  * the skin of the submarine comes off outwards, the parts under water have a bolt that sticks out level;
  * what stands on the water, the banks or the deck hides a screw of what it stands on, and nothing on the banks points at the submarine;
  * under water the clear front comes off first, and whoever is on the bed has the screw on top.
"""
import math
import os
import random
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
    'hull': ('#df5a3c', 0.46, 0.1), 'name': ('#fdf1d8', 0.6), 'hull_b': ('#f6ead2', 0.5, 0.05), 'keel': ('#33505c', 0.55, 0.1), 'deck': ('#c79763', 0.8), 'brass': ('#e2ae48', 0.32, 0.5),
    'pond': ('#5f9f86', 0.34, 0.02), 'pond_b': ('#8fc3a2', 0.3), 'deep': ('#6fb59a', 0.06, 0, 0, 0.15), 'foam': ('#f2f7ec', 0.7), 'mud': ('#8f7a5c', 0.98), 'mud_b': ('#7a664b', 0.98),
    'grass': ('#86b45a', 0.95), 'grass_b': ('#6d9c49', 0.95), 'soil': ('#8c6547', 0.98), 'soil_b': ('#75523a', 0.98), 'soil_c': ('#a57d58', 0.98), 'rock': ('#b3aca2', 0.95), 'rock_b': ('#95908c', 0.95), 'foundation': ('#8e979c', 0.9),
    'leaf': ('#7fae4e', 0.9), 'leaf_b': ('#9cc45f', 0.9), 'leaf_c': ('#638f41', 0.9), 'weed': ('#5f9150', 0.9), 'reed': ('#5f8f4c', 0.9), 'cigar': ('#7a4a2c', 0.9), 'lily': ('#4f9a56', 0.7), 'bloom': ('#f5a9bb', 0.7), 'bark': ('#7d6450', 0.95), 'bark_b': ('#9a7f66', 0.95),
    'inside': ('#f3e6cc', 0.8), 'floor': ('#a8744a', 0.8), 'bunk': ('#5b87a6', 0.85), 'cart': ('#3f7fb0', 0.6), 'awn': ('#3f7fb0', 0.8), 'awn_b': ('#fdf8ec', 0.8), 'boat': ('#f0b63f', 0.55), 'cloth': ('#4f93b8', 0.85),
    'white': ('#fbf8ef', 0.7), 'paper': ('#fdf6e3', 0.9), 'cream': ('#f4e5c4', 0.85), 'black': ('#26252d', 0.5), 'dark': ('#4b4a55', 0.7), 'rubber': ('#45434d', 0.8), 'steel': ('#c9d0d6', 0.3, 0.5), 'iron': ('#6f7883', 0.5, 0.2), 'gold': ('#f0bb3d', 0.4),
    'wood': ('#d0a068', 0.85), 'wood_b': ('#9b6b44', 0.85), 'card': ('#cfa878', 0.95), 'whale': ('#5f93c2', 0.9), 'red': ('#d8433a', 0.6), 'yellow': ('#fbd04a', 0.6), 'green': ('#4f9a5a', 0.8), 'soup': ('#93b04a', 0.6), 'blue': ('#3f7fc1', 0.6), 'teal': ('#2f9c95', 0.7), 'plum': ('#87508f', 0.8), 'pink': ('#f3a4ad', 0.75), 'orange': ('#f08a3c', 0.7), 'navy': ('#2f3f66', 0.85), 'denim': ('#4d6d9a', 0.85),
    'hen': ('#a98e72', 0.9), 'suit': ('#3b3f52', 0.7), 'tile': ('#dfe3d3', 0.7), 'tile_b': ('#b4c0b4', 0.8), 'brick': ('#b0644a', 0.9), 'deep_b': ('#3f7f9c', 0.7), 'chrome': ('#c9d0d6', 0.35, 0.4), 'steel_b': ('#8fb0b5', 0.6, 0.1), 'sea_map': ('#8cc7d6', 0.7), 'night': ('#27405a', 0.25), 'shine': ('#e8f6f4', 0.3), 'bill': ('#f3b63c', 0.5), 'glass': ('#d2ecec', 0.1, 0, 0, 0.24), 'bottle': ('#a8dcc4', 0.1, 0, 0, 0.42), 'lamp': ('#ffe2a0', 0.4, 0, 1.2), 'radar': ('#8df08a', 0.4, 0, 1.2),
    'skin': ('#f1c09a', 0.75), 'skin_b': ('#a5704e', 0.75), 'sick': ('#b9cf8a', 0.75), 'hair': ('#6a4630', 0.9), 'blond': ('#eec863', 0.9), 'grey': ('#d5d0c8', 0.9), 'ginger': ('#d3743a', 0.9),
    'duck': ('#ffd43c', 0.35), 'beak': ('#f28a2b', 0.5), 'feather': ('#a98e72', 0.9), 'drake': ('#2f8a60', 0.45), 'corm': ('#2b3138', 0.5), 'corm_b': ('#3f5a58', 0.45), 'heron': ('#b9c4cd', 0.85), 'gull': ('#fdfaf3', 0.7), 'gull_b': ('#a9b4c0', 0.75),
    'stickle': ('#8fa9a0', 0.4, 0.1), 'stickle_b': ('#e4574a', 0.5), 'eel': ('#5d6a4a', 0.4), 'eel_b': ('#d9d2a0', 0.6), 'frog': ('#7dbb52', 0.7), 'mole': ('#4f4854', 0.95), 'rabbit': ('#d9c7b0', 0.9), 'mouse': ('#a9a4a0', 0.9), 'hedgehog': ('#c99a6c', 0.9), 'spine': ('#6e4f3a', 0.9), 'cat': ('#e39a4e', 0.9), 'dog': ('#b98452', 0.9), 'pale': ('#f6ead6', 0.9), 'mask': ('#4a4148', 0.9), 'snail': ('#e8c79a', 0.8), 'shell': ('#c9774a', 0.7), 'bear': ('#a8714a', 0.9),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
GRAIN = {'grass': ((9, 9, 9), 0.12), 'soil': ((4, 4, 8), 0.16), 'mud': ((5, 5, 5), 0.14), 'wood': ((9, 9, 2), 0.12), 'wood_b': ((9, 9, 2), 0.12), 'deck': ((1.2, 14, 9), 0.18), 'floor': ((1.2, 12, 9), 0.16), 'bark': ((14, 14, 2), 0.25), 'card': ((3, 9, 3), 0.1), 'foundation': ((4, 4, 4), 0.1)}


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
# -y is the front, z is up. The submarine lies along x with its bow on the left, turned a little to the front: everything on it is drawn in its own
# frame U (z is the same as in the world). Under it the pond, x -PX..PX and open at the front; round it the banks; under it all the soil.
GX, GY, PX, PY = 4.7, 3.5, 3.4, 2.05                    # half the ground; the pond ends at x = +-PX and at y = PY
G0, G1 = 0.2, 0.45                                      # the foundation
LOW, BED = 1.28, 1.45                                   # the top of the soil under the pond, and of the mud on its bed
WB, WL, GZ = 2.4, 2.6, 2.86                             # the slab of water that carries boats, and the top of the grass
LB = 1.6                                                # the top of the low soil on the left, where the bow has dug itself in
E = 0.004
UA = 7
U = at_(V(0, 0, 0), UA)
U3 = U.to_3x3()
SOIL, GROUND, HOLES, FOUND, WATER, MUD, FLOOR, PARTS = {}, {}, {}, {}, {}, {}, {}, {}
LOOSE = {'flywheel'}                                           # these hide no screw, so that there are some left for the bottom


def ground(x, y):
    return R.host_at(GROUND, x, y)


def stand(name, m, x, y, half, h, look, turn=0.0, host=0, z=GZ, **k):
    """A thing on the banks."""
    return on(ground(x, y) if host == 0 else host, name, m, V(x, y, z + GAP), half, h, look, turn, **k)


def afloat(name, m, x, y, half, h, look, turn=0.0, **k):
    """A thing on the water."""
    return on(R.host_at(WATER, x, y), name, m, V(x, y, WL + GAP), half, h, look, turn, **k)


def bed(name, m, x, y, half, h, look, turn=0.0, **k):
    """A thing on the bed of the pond."""
    return on(R.host_at(MUD, x, y), name, m, V(x, y, BED + GAP), half, h, look, turn, **k)


def up(name, m, px, look, mc=0.0, bev=0.0, fr=None):
    """A part of the submarine: px are its boxes for the screws (x0, x1, y0, y1, z0, z1) or a function(shape), look(shape) draws it, both in U."""
    fr = fr or U
    f = Fine()
    if callable(px):
        into(f.px, px, fr)
    else:
        for x0, x1, y0, y1, z0, z1 in px:
            f.px.box(V(x0, y0, z0), V(x1, y1, z1), 0, fr)
    f.look(lambda q: into(q, look or (lambda s: boxes(s, *px, bev=0.03)), fr))
    p = part(name, m, f, mc, bev=bev)
    PARTS[p.name] = p

    def d(m2, fn, paint=False):
        o = deco(p, m2, into(Shape(), fn, fr))
        return decal(o) if paint else o
    d.fr = fr
    return p, d


def us(p, c, n, force=False, mc=0.0):
    scr(p, U @ V(*c), U3 @ Vector(n), force, mc)


def ua(p, c, n=Z, mc=0.0):
    anchor(p if not isinstance(p, str) else PARTS[p], U @ V(*c), U3 @ Vector(n), mc)


def uwords(p, m, s, o, n, h, **k):
    return words(p, m, s, U @ V(*o), U3 @ Vector(n), h, **k)


def wall(name, m, *b, look=None, **k):
    """A part that isn't on the tricycle: like up(), but in the world."""
    return up(name, m, [b] if not isinstance(b[0], tuple) else list(b), look, fr=Matrix.Identity(4), **k)


def txt(d, m, s, o, n, h, depth=0.008, fat=0.003, sp=1.05, tilt=0.0):
    """Lettering on something drawn with a deco(): through o, looking along n."""
    fr = facing(V(*o), n) @ Matrix.Rotation(tilt * D2R, 4, 'Z')
    return d(m, lambda q: K.letters(q, s, fr, h, depth, fat, sp), True)


def bl(q, c, r, seg=10, rings=7):
    return q.blob(V(*c), r if isinstance(r, tuple) else (r,) * 3, seg=seg, rings=rings)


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
    """Somebody who stands on the beach. extra(d) dresses them: d(m, fn) draws around their feet at h = 0.72."""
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


# ===================================================================== the pond =====================================================================
def shore_x(y, s):
    """Where the grass ends beside the water, on the left (s = -1) or on the right."""
    return s * (PX - 0.2 + 0.13 * math.sin(y * 1.9 + s) + 0.05 * math.sin(y * 4.7) - 0.45 * max(0.0, (y - 0.9) / 1.2) ** 2)


def shore_y(x):
    return PY - 0.17 + 0.1 * math.sin(x * 1.6 + 0.4) + 0.05 * math.sin(x * 3.9)


# where nothing stands: the screws of the grass and the water that you see
FREE_G, FREE_W = {}, {}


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


def cut_face(p, a, b, z0, z1, screws=(), skip=None):
    """A cut face of the soil without a burrow, from a to b (to the right as you look at it), with screws at (u, z)."""
    a, b = V(*a, 0), V(*b, 0)
    ex = (b - a).normalized()
    n = ex.cross(Z)
    K.soil_face(B, p, a, ex, (b - a).length, n, z0, z1, RND, skip)
    for i, (u, z) in enumerate(screws):
        scr(p, a + ex * u + Z * z, n, i == 0, 0.1 * i)


def earth():
    for (x0, x1, y0, y1), p in R.slabs(B, 'foundation', (-GX, 0.0, GX), (-GY, 0.0, GY), G0, G1).items():
        FOUND[x0, x1, y0, y1] = p
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        for u, w in ((1.62, 1.15), (1.62, -1.15), (-1.62, 1.2)):
            scr(p, V(xm + u, ym + w, G0), -Z, True)
        for s in p.children:
            if s.name.startswith('screw'):
                s['force'] = 1
        # the way to the sea, for who swims under it: the eels know it
        fr = Matrix.Translation(V(xm, ym, G0)) @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1))).to_4x4()
        if y0 < 0:
            deco(p, 'yellow', K.letters(Shape(), 'OCEAAN' if x0 < 0 else '82 KM', fr @ Matrix.Translation(V(-0.75, 0.42, -0.05) if x0 < 0 else V(-1.0, -0.42, -0.05)), 0.36, 0.1, 0.006, 1.05, curve=3))
        else:
            for k, (ox, oy) in enumerate(((-1.0, 0.0), (0.75, 0.12))):
                P = [V(ox + 0.72 * (t - 0.5) * 2, oy + 0.17 * math.sin(t * 7 + k), 0.02) for t in K.span(0, 1, 6)]
                deco(p, 'eel', into(Shape(), lambda q: rope(q, *K.flowing(P, [0.01, 0.05, 0.075, 0.085, 0.085, 0.08, 0.085], 5), 8) and q.blob(P[-1] + V(0.05, 0.01, 0.01), (0.15, 0.1, 0.075), seg=12, rings=7), fr))  # noqa: B023
                deco(p, 'white', into(Shape(), lambda q: [q.blob(P[-1] + V(0.1, e * 0.06, 0.07), (0.03,) * 3, seg=8, rings=5) for e in (-1, 1)], fr))  # noqa: B023
                deco(p, 'black', into(Shape(), lambda q: [q.blob(P[-1] + V(0.115, e * 0.062, 0.093), (0.014,) * 3, seg=6, rings=4) for e in (-1, 1)], fr))  # noqa: B023
    lo = G1 + 0.006
    under = lambda x, y: anchor(R.host_at(FOUND, x, y), V(x, y, G1), Z, 0.1)  # noqa: E731
    # ----- under the pond, at the front: two burrows
    yf = -1.15
    for i, (a, b) in enumerate(((-PX + E, -E), (E, PX - E))):
        p, fr = dug(('F', i), [(a, -GY), (b, -GY), (b, yf), (a, yf)], 0, lo, LOW, 0.34, b - a - 0.34, 0.54, 1.2)
        for u, z, mc in ((0.17, 0.86 - 0.24 * i, 0), (b - a - 0.17, 1.1 - 0.24 * i, 0)):
            scr(p, V(a + u, -GY, z), -Y, u < 1, mc)
        anchor(p, V((a + b) / 2, yf - 0.4, LOW), Z)
        under((a + b) / 2 + 0.3, -2.0)
    # ----- the left bank: low, with two burrows, and over it what the bow has pushed aside
    for i, (c, d) in enumerate(((-GY, -0.75 - E), (-0.75 + E, PY - E))):
        L = d - c
        p, fr = dug(('L', i), [(-GX, c), (-PX - E, c), (-PX - E, d), (-GX, d)], 3, lo, LB, 0.32, L - 0.32, 0.6, 1.46, step=0.085)
        for s in (-1, 1):
            o = fr @ V(s * (L / 2 - 0.17), 0, 0.84)
            scr(p, V(-GX, o.y, 0.62 if s < 0 else 1.44), -X, s < 0, 0.0 if s < 0 else 0.1)
        if i == 0:
            cut_face(p, (-GX, c), (-PX - E, c), lo, LB, ((0.65, 1.0),))
        anchor(p, V(-4.05, (c + d) / 2 - 0.3 * (1 - 2 * i), LB), Z)
        under(-3.75, (c + d) / 2)
    for i, s in enumerate((-1, 1)):               # beside the bow
        xs = K.span(-GX, -PX - E, 9)
        edge = [(x, brink(x, s, 2.0, WL) + 0.04 * s) for x in xs]
        out = -GY if s < 0 else PY - E
        f = Fine()
        pts = ([(-GX, out), (-PX - E, out)] + edge[::-1]) if s < 0 else (edge + [(-PX - E, out), (-GX, out)])
        f.prism([V(x, y, LB + 0.006) for x, y in pts], Z * (WL - LB - 0.006))
        p = part('soil_high', 'soil', f)
        SOIL['H', i] = p
        a, b = ((-GX, edge[0][1]), (-GX, -GY)) if s < 0 else ((-GX, PY - E), (-GX, edge[0][1]))
        L = abs(a[1] - b[1])
        cut_face(p, a, b, LB, WL - 0.02, ((L * (0.32 if s < 0 else 0.3), 2.12), (L * 0.72, 1.98)))
        if s < 0:
            cut_face(p, (-GX, out), (-PX - E, out), LB, WL - 0.02, ((0.62, 2.1),))
        anchor(p, V(-3.95, -2.2 if s < 0 else 1.45, WL), Z)
    # ----- the back, with three burrows, and the right, with two
    cut = (-GX, -1.6, 1.6, GX)
    for i, (x0, x1) in enumerate(zip(cut, cut[1:])):
        a, b = x0 + E * (i > 0), x1 - E * (i < 2)
        L = b - a
        p, fr = dug(('B', i), [(a, PY + E), (b, PY + E), (b, GY), (a, GY)], 2, lo, WL, 0.42, L - 0.42, 0.72, 1.86, step=0.085)
        for u, z, mc in ((0.2, 0.7, 0), (L - 0.2, 2.2, 0.1)):
            scr(p, V(b - u, GY, z), Y, not mc, mc)
        if i != 1:
            sx = 1 if i else -1
            cut_face(p, *(((-GX, GY), (-GX, PY + E)) if i == 0 else ((GX, PY + E), (GX, GY))), lo, WL, ((0.72, 1.5),))
            under(sx * 3.4, 2.75)
        else:
            under(0.4, 2.75)
        anchor(p, V((a + b) / 2, 2.8, WL), Z)
    for i, (c, d) in enumerate(((-GY, -0.75 - E), (-0.75 + E, PY - E))):
        L = d - c
        p, fr = dug(('R', i), [(PX + E, c), (GX, c), (GX, d), (PX + E, d)], 1, lo, WL, 0.36, L - 0.36, 0.72, 1.86, step=0.085)
        for s in (-1, 1):
            o = fr @ V(s * (L / 2 - 0.19), 0, 0.84)
            scr(p, V(GX, o.y, 0.7 if s < 0 else 2.2), X, s < 0, 0.0 if s < 0 else 0.1)
        if i == 0:
            cut_face(p, (PX + E, c), (GX, c), lo, WL, ((0.65, 1.0),))
        anchor(p, V(4.05, (c + d) / 2, WL), Z)
        under(3.75, (c + d) / 2)
    # ----- the bed of the pond
    for x0, x1 in ((-PX, 0.0), (0.0, PX)):
        for y0, y1 in ((-GY, -1.0), (-1.0, PY)):
            a, b, c, d = x0 + E, x1 - E, y0 + E * (y0 > -3), y1 - E
            f = bx(a, b, c, d, LOW + 0.006, BED, 0.3)
            p = part('pondbed', 'mud', f, bev=0.02)
            MUD[x0, x1, y0, y1] = p
    # ----- the grass on the banks
    fine_ = lambda f, pts: f.prism([V(x, y, WL + 0.006) for x, y in pts], Z * (GZ - WL - 0.006))  # noqa: E731

    def turf(key, pts):
        f = Fine()
        fine_(f, pts)
        p = part('grass', 'grass', f, bev=0.02)
        GROUND[key] = p
        for u, w, mc in FREE_G.get(key, ()):
            scr(p, V(u, w, GZ), Z, not mc, mc)
        return p
    ys = lambda c, d, n: K.span(c, d, n)  # noqa: E731
    front = [(shore_x(y, -1), y) for y in ys(-GY, 0.0, 14)]
    front = [(x, y) for x, y in front if y < brink(x, -1, WL, GZ) - 0.06]
    x_ = front[-1][0]
    turf((-GX, -PX + 0.7, -GY, -0.6), [(-GX, -GY)] + front + [(x, brink(x, -1, WL, GZ) - 0.04) for x in K.span(x_, -GX, 8)])
    back = [(shore_x(y, -1), y) for y in ys(PY - 0.35, -0.2, 14)]
    back = [(x, y) for x, y in back if y > brink(x, 1, WL, GZ) + 0.06]
    x_ = back[-1][0]
    turf((-GX, -PX + 0.7, -0.6, PY - 0.35), [(x, brink(x, 1, WL, GZ) + 0.04) for x in K.span(-GX, x_, 8)] + back[::-1] + [(-GX, PY - 0.35 - E)])
    yb = PY - 0.35 + E
    for i, (x0, x1) in enumerate(zip(cut, cut[1:])):
        a, b = x0 + E * (i > 0), x1 - E * (i < 2)
        xa, xb = (shore_x(yb, -1) if i == 0 else a), (shore_x(yb, 1) if i == 2 else b)
        pts = [(x, max(shore_y(x), yb)) for x in K.span(xa, xb, 10)]
        turf((x0, x1, yb, GY), ([(a, yb)] if i == 0 else []) + pts + ([(b, yb)] if i == 2 else []) + [(b, GY), (a, GY)])
    for i, (c, d) in enumerate(((-GY, -0.75 - E), (-0.75 + E, PY - 0.35 - E))):
        turf((PX - 0.7, GX, -GY if i == 0 else -0.75, -0.75 if i == 0 else PY - 0.35), [(GX, c), (GX, d)] + [(shore_x(y, 1), y) for y in ys(d, c, 10)])
    # ----- the water: clear at the front, and a slab on top that carries what floats
    xs = (-PX, -1.2, 1.2, PX)
    for a, b in zip(xs, xs[1:]):
        a, b = a + E, b - E
        lo_, hi_ = V(a, -GY, BED + 0.006), V(b, -GY + 0.12, WB - 0.004)
        p = part('water_side', 'deep', K.solid(lo_, hi_, lambda q: q.box(lo_, hi_, 0)))  # noqa: B023
        for k, u in enumerate((0.42, b - a - 0.42)):
            c = V(a + u, -GY, 1.93 if k else 1.72)
            deco(p, 'pond', Shape().cyl(c - Y * 0.012, 0.15, 0.045, axis=-Y, seg=22))
            scr(p, c - Y * 0.034, -Y, k == 0, 0.12 * k)
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            a, b = a + E, b - E
            inner = [(x, brink(x, s, WB, WL) + s * 0.025) for x in K.span(b, a, 24)]
            out = -GY if s < 0 else PY - E
            f = Fine()
            pts = [(a, out), (b, out)] + inner
            f.prism([V(x, y, WB) for x, y in (pts if s < 0 else pts[::-1])], Z * (WL - WB))
            p = part('water', 'pond', f)
            WATER[a - 0.01, b + 0.01, *((-GY, 0.0) if s < 0 else (0.0, PY))] = p
            for u, w, mc in FREE_W.get((s, i), ()):
                scr(p, V(u, w, WL), Z, not mc, mc)
            if s < 0:
                for x, mc in ((a + 0.45, 0), (b - 0.45, 0.1)):
                    scr(p, V(x, -GY, WL - 0.1), -Y, not mc, mc)


# ===================================================================== the Aalscholver 7 =====================================================================
CZ, RR, SK = 3.2, 1.28, 0.14                             # its axis, its radius, and how thick its skin is
XS = (-2.6, -1.1, 0.4, 1.9)                              # where the panels meet
BODY = K.Curve([(-2.6, CZ, RR, RR, RR), (1.9, CZ, RR, RR, RR), (2.6, 3.3, 1.13, 1.02, 1.05), (3.3, 3.5, 0.78, 0.56, 0.68), (3.95, 3.62, 0.34, 0.3, 0.32)])  # centre, up, down, half width
NOSE = 2.5


def tube_at(x, t, d=0.0):
    """The skin of the submarine in U: x along it and t degrees from the top (90 = the front, -90 = the back), d outside it."""
    if x < XS[0]:
        u = min(1.0, (XS[0] - x) / NOSE)
        k = max(0.0, 1 - u ** 2.5) ** 0.5
        c, a, b, w = CZ + 0.06 * u * u, RR * k, RR * k, RR * k
    elif x <= 1.9:
        c, a, b, w = CZ, RR, RR, RR
    else:
        c, a, b, w = BODY(x)
    s, k = math.sin(t * D2R), math.cos(t * D2R)
    return V(x - (d * ((XS[0] - x) / NOSE) ** 2 if x < XS[0] else 0), -(max(w, 0.02) + d) * s, c + (max(a if k > 0 else b, 0.02) + d) * k)


def body(x, t, d=0.0):
    return U @ tube_at(x, t, d)


def body_n(x, t):
    e = 0.03
    a = body(min(x + e, 3.95), t) - body(max(x - e, XS[0] - NOSE + 0.002), t)
    n = a.cross(body(x, t + 1) - body(x, t - 1)).normalized()
    c = U @ V(x + (0.6 if x < -3.4 else 0), 0, CZ if x < 1.9 else BODY(x)[0])
    return n if n.dot(body(x, t) - c) > 0 else -n


def bow_x(u):
    """Finer steps towards the nose, where it is roundest: u from 0 to 1."""
    return XS[0] - NOSE * (u if u < 0.4 else 0.4 + 0.5995 * math.sin((u - 0.4) / 0.6 * PI / 2))


def brink(x, s, z0, z1):
    """The y of the side of the hull at x in the world, on the front (s = -1) or the back, at its widest between z0 and z1."""
    key = s, z0, z1
    if key not in BRINK:
        P = []
        for i in range(181):
            xl = XS[0] - NOSE + 0.001 + (6.55 + NOSE) * i / 180
            w = max([abs(p.y) for p in (tube_at(xl, t) for t in range(1, 180, 2)) if z0 - 0.01 <= p.z <= z1 + 0.01] or [0.0])
            q = U @ V(xl, s * w, 0)
            P.append((q.x, q.y))
        BRINK[key] = sorted(P)
    P = BRINK[key]
    if x <= P[0][0] or x >= P[-1][0]:
        return (U @ V(x, 0, 0)).y
    for (a, b), (c, d) in zip(P, P[1:]):
        if a <= x <= c:
            return b + (d - b) * (x - a) / max(c - a, 1e-6)


BRINK = {}


def panel(name, m, f, a, b, fine_n, coarse, screws, d=SK, boss='hull', out=0.045):
    """A curved piece of skin: f(a, t, d) over a and t, with its screws at (a, t, minCx), each in a flat boss."""
    q = Fine()
    K.shell(q, lambda p, t: f(p, t), lambda p, t: f(p, t, -d), a, b, fine_n, coarse)
    p = part(name, m, q)
    for u, t, mc in screws:
        o = f(u, t)
        n = body_n(u, t) if f is body else body_n(bow_x(u), t)
        deco(p, boss, Shape().cyl(o + n * (out - 0.03), 0.15, 0.06, axis=n, seg=20, r2=0.135))
        scr(p, o + n * out, n, not mc, mc)
    return p


def sleek(q):
    """Paint on the hull follows its curves."""
    for f in q.bm.faces:
        f.smooth = True
    return q


def bolt(p, o, n, m='keel', mc=0.0, out=0.1):
    """A boss on a curved panel, sticking out level, with a screw on it: nothing under water may point down, at the foundation."""
    n = V(n.x, n.y, 0).normalized()
    deco(p, m, Shape().cyl(o + n * (out - 0.12), 0.145, 0.24, axis=n, seg=18, r2=0.135))
    scr(p, o + n * out, n, not mc, mc)


def t_at(x, z):
    """Where on its belly the hull is z high."""
    return min(range(60, 180), key=lambda t: abs(tube_at(x, t).z - z))


HULL = {}
SEAM = 100                                               # degrees: where the red skin ends and the belly begins


def hull():
    e = 0.003
    side_n = lambda s: U3 @ V(0, -s, 0)  # noqa: E731
    for i, (a, b) in enumerate(zip(XS, XS[1:])):
        xa, xb, xm = a + e, b - e, (a + b) / 2
        for s in (1, -1):
            HULL['up', i, s] = panel('hull_top', 'hull', body, (xa, xb), (0.25 * s, SEAM * s), (6, 14), (1, 7), ((xm - 0.42 * s, 48 * s, 0),))
            p = HULL['low', i, s] = panel('hull_belly', 'hull_b', body, (xa, xb), ((SEAM + 0.5) * s, 179.6 * s), (6, 11), (1, 5), ())
            for x, z, mc in ((xm - 0.42, 2.8, 0), (xm + 0.35, 2.16, 0.1)):
                bolt(p, body(x, t_at(x, z) * s), side_n(s), mc=mc)
    BW = lambda u, t, d=0.0: body(bow_x(u), t, d)  # noqa: E731
    for s in (1, -1):
        HULL['bow', s] = panel('hull_bow', 'hull', BW, (0.002, 1.0), (0.25 * s, SEAM * s), (14, 14), (5, 6), ((0.3, 50 * s, 0),))
        p = HULL['bowlow', s] = panel('hull_chin', 'hull_b', BW, (0.002, 1.0), ((SEAM + 0.5) * s, 179.6 * s), (14, 10), (5, 5), ())
        bolt(p, body(-2.95, t_at(-2.95, 2.8) * s), side_n(s))
        bolt(p, body(-3.5, t_at(-3.5, 2.2) * s), side_n(s), mc=0.1)
        p = HULL['tail', s] = panel('hull_tail', 'hull', body, (1.903, 3.93), (0.25 * s, 179.6 * s), (10, 22), (4, 8), ((2.4, 52 * s, 0), (3.05, 92 * s, 0.1)))


TX, TA, TB, T0, T1 = -0.28, 0.95, 0.52, 4.3, 5.66        # the tower: its middle, half its length and width, and its height


def tower_at(z, a, d=0.0):
    k = 1 - 0.06 * (z - T0) / (T1 - T0)
    c, s = math.cos(a * D2R), math.sin(a * D2R)
    return U @ V(TX + 0.1 * (z - T0) / (T1 - T0) + (TA * k + d) * math.copysign(abs(c) ** 0.85, c), (TB * k + d) * math.copysign(abs(s) ** 0.85, s), z)


def tower():
    for s in (-1, 1):
        q = Fine()
        r = (180.6, 359.4) if s < 0 else (0.6, 179.4)
        K.shell(q, lambda z, a: tower_at(z, a), lambda z, a: tower_at(z, a, -0.09), (T0, T1), r, (6, 26), (1, 9))
        p = part('tower', 'hull', q)
        HULL['tower', s] = p
        PARTS['tower' + str(s)] = p
        for x, z, mc in ((-0.72, 4.72, 0), (0.42, 5.3, 0.1)):
            y = min((abs((U.inverted() @ tower_at(z, a)).x - x), abs((U.inverted() @ tower_at(z, a)).y)) for a in range(181, 359))[1]
            c = U @ V(x, s * (y + 0.02), z)
            n = U3 @ V(0, s, 0)
            deco(p, 'hull', Shape().cyl(c - n * 0.03, 0.145, 0.1, axis=n, seg=18, r2=0.135))
            scr(p, c + n * 0.02, n, not mc, mc)
    p, d = up('bridge', 'deck', [(-1.05, 0.6, -0.36, 0.36, 5.06, 5.2)], None)
    for x0, x1 in ((-3.4, -1.27), (0.72, 2.45)):
        def look(q):
            K.sb(q, x0, x1, -0.52, 0.52, 4.49, 4.64, 0.03)  # noqa: B023
            K.sb(q, *((x0, x0 + 0.06) if x0 < 0 else (x1 - 0.06, x1)), -0.5, 0.5, 4.15, 4.6, 0.015)  # noqa: B023
            for y in (-0.52, 0.46):
                K.sb(q, x0, x1, y, y + 0.06, 4.1, 4.6, 0.015)  # noqa: B023
        p, d = up('deck', 'deck', [(x0, x1, -0.52, 0.52, 4.5, 4.64), (x0, x1, -0.52, -0.44, 4.36, 4.55), (x0, x1, 0.44, 0.52, 4.36, 4.55)], look)
        FLOOR['deck', x0 < 0] = p
        for x, s in (((-2.0, 1), (-1.8, -1), (-2.95, 1), (-3.0, -1)) if x0 < 0 else ((1.1, 1), (1.2, -1), (2.2, 1), (2.15, -1))):
            ua(HULL['bow' if x < -2.6 else 'tail' if x > 1.9 else 'up', *(() if x < -2.6 or x > 1.9 else (0 if x < 0 else 2,)), s], (x, -s * 0.27, 4.493), Z, 0.1)
            deco(HULL['bow' if x < -2.6 else 'tail' if x > 1.9 else 'up', *(() if x < -2.6 or x > 1.9 else (0 if x < 0 else 2,)), s], 'hull', into(Shape(), lambda q: q.cyl(V(x, -s * 0.27, 4.42), 0.15, 0.146, seg=16), U))  # noqa: B023
    p, d = up('periscope', 'steel', [(TX - 0.08, TX + 0.12, -0.1, 0.1, 5.32, 7.22), (TX - 0.16, TX + 0.2, -0.18, 0.18, 5.207, 5.36)], lambda q: q.cyl(V(TX + 0.02, 0, 6.2), 0.065, 2.0, seg=18).lathe([(0.17, 5.207), (0.17, 5.25), (0.08, 5.36)], center=V(TX + 0.02, 0, 0), seg=20).cyl(V(TX - 0.06, 0, 7.12), 0.085, 0.3, axis=X, seg=18))


def stern():
    M = lambda q, pts, y0, y1: q.prism([V(x, y0, z) for x, z in pts], Y * (y1 - y0), 0.02)  # noqa: E731
    up('rudder', 'hull_b', [(3.0, 3.75, -0.06, 0.06, 4.0, 5.05)], lambda q: M(q, [(2.85, 4.1), (3.8, 3.85), (3.95, 5.05), (3.45, 5.05)], -0.06, 0.06))
    p = PARTS['rudder']
    deco(p, 'hull_b', into(Shape(), lambda q: q.cyl(V(3.52, -0.07, 4.62), 0.145, 0.06, axis=Y, seg=20), U))
    us(p, (3.52, -0.1, 4.62), -Y, True)
    decal(deco(p, 'keel', into(Shape(), lambda q: q.prism([V(3.55, -0.066, 5.05), V(3.95, -0.066, 5.05), V(3.93, -0.066, 4.9), V(3.49, -0.066, 4.9)], Y * 0.132), U)))
    for s in (-1, 1):
        p, d = up('plane', 'hull_b', [(3.15, 3.8, *sorted((s * 0.45, s * 1.35)), 3.5, 3.62)], lambda q: q.prism([V(3.05, s * 0.4, 3.5), V(3.85, s * 0.3, 3.5), V(3.85, s * 1.35, 3.5), V(3.4, s * 1.35, 3.5)], Z * 0.12, 0.02))  # noqa: B023
        us(p, (3.55, s * 0.98, 3.62), Z, True)

    def prop(q):
        q.cyl(V(4.12, 0, 3.62), 0.155, 0.3, axis=X, seg=20)
        for k in range(4):
            a = PI / 2 * k + 0.4
            r = V(0, math.cos(a), math.sin(a))
            t = V(0, -math.sin(a), math.cos(a))
            q.prism([V(4.12, 0, 3.62) + r * u + t * w + X * 0.35 * w for u, w in ((0.08, -0.07), (0.3, -0.2), (0.52, -0.2), (0.62, -0.05), (0.6, 0.12), (0.4, 0.18), (0.08, 0.07))], X * 0.035, 0.008)
    p, d = up('propeller', 'brass', [(3.98, 4.27, -0.6, 0.6, 3.05, 4.2)], prop)
    d('hull_b', lambda q: q.cyl(V(3.965, 0, 3.62), 0.33, 0.05, axis=X, seg=26))
    us(p, (4.27, 0, 3.62), X, True)


# ----- what's on its skin
def skin_frame(x, t, f=body):
    """A frame on the hull at x and t: x to the right as you look at it, y up, z out."""
    n = body_n(x, t)
    ex = (U3 @ X) * (1 if t > 0 else -1)
    ex = (ex - n * ex.dot(n)).normalized()
    return K.frame(body(x, t), ex, n.cross(ex), n)


def on_skin(p, x, t, m, fn, paint=False):
    o = deco(p, m, into(Shape(), fn, skin_frame(x, t)))
    return decal(o) if paint else o


def porthole(p, x, t, what, r=0.17):
    d = lambda m, fn, a=False: on_skin(p, x, t, m, fn, a)  # noqa: E731
    d('brass', lambda q: full_torus(q, V(0, 0, 0.015), r, 0.034, axis=Z, seg=20, ring=6) and K.bolts(q, [V(math.cos(a), math.sin(a), 0) * r + V(0, 0, 0.045) for a in K.span(0, 2 * PI * 5 / 6, 5)], Z, 0.016, 0.01))
    d('lamp' if what in ('plant', 'sleep') else 'night', lambda q: q.cyl(V(0, 0, 0.004), r - 0.02, 0.012, seg=22))
    if what == 'plant':                         # they live here
        d('leaf', lambda q: [K.leaf(q, V(math.sin(a) * 0.045, -0.03 + 0.05 * math.cos(a), 0.022), V(math.sin(a), math.cos(a), 0) * 0.05, V(math.cos(a), -math.sin(a), 0) * 0.018) for a in (-1.2, -0.6, 0, 0.6, 1.2)])
        d('red', lambda q: q.prism([V(-0.045, -0.06, 0.012), V(-0.03, -0.125, 0.012), V(0.03, -0.125, 0.012), V(0.045, -0.06, 0.012)], Z * 0.018))
    if what in ('plant', 'sleep'):
        d('cloth', lambda q: [K.sheet(q, [[V(e * (0.055 + 0.03 * v * k), 0.13 - 0.2 * v, 0.02 + 0.006 * (j % 2)) if k == 0 else V(e * (0.075 + 0.055 * k / 4 * (1 + 0.1 * v)) , 0.125 - 0.18 * v - 0.012 * k, 0.018 + 0.007 * (k % 2)) for v in (0, 0.5, 1) for j in (0,)] for k in range(5)], 0.004) for e in (-1, 1)])
    if what in ('face', 'girl'):                # a nose against the glass: is that the ocean?
        d('skin' if what == 'face' else 'skin_b', lambda q: q.blob(V(0, -0.03, 0.01), (0.085, 0.095, 0.02), seg=14, rings=8).blob(V(0, -0.04, 0.03), (0.022, 0.026, 0.01), seg=8, rings=5))
        d('hair' if what == 'face' else 'black', lambda q: q.blob(V(0, 0.045, 0.014), (0.09, 0.05, 0.02), seg=12, rings=6))
        d('black', lambda q: [q.blob(V(e * 0.035, -0.012, 0.028), (0.01, 0.014, 0.006), seg=7, rings=5) for e in (-1, 1)])
    if what == 'cat':
        d('cat', lambda q: q.blob(V(0, -0.04, 0.01), (0.08, 0.07, 0.022), seg=12, rings=8).prism([V(-0.075, 0.0, 0.008), V(-0.02, 0.025, 0.008), V(-0.065, 0.085, 0.008)], Z * 0.015).prism([V(0.075, 0.0, 0.008), V(0.065, 0.085, 0.008), V(0.02, 0.025, 0.008)], Z * 0.015))
        d('black', lambda q: [q.blob(V(e * 0.032, -0.025, 0.03), (0.01, 0.014, 0.006), seg=7, rings=5) for e in (-1, 1)] and q.blob(V(0, -0.058, 0.032), (0.01, 0.008, 0.006), seg=6, rings=4))
    d('shine', lambda q: R.quad(q, [V(-0.1, 0.02, 0.05), V(-0.075, 0.0, 0.05), V(-0.02, 0.1, 0.05), V(-0.045, 0.115, 0.05)], Z), True)


def dress_hull():
    surf = lambda x, t: (body(x, t), body_n(x, t))  # noqa: E731
    faces = {(0, 1): 'girl', (1, 1): 'cat', (2, 1): 'plant', (0, -1): 'plant', (1, -1): 'sleep', (2, -1): 'face'}
    for i, (a, b) in enumerate(zip(XS, XS[1:])):
        xa, xb, xm = a + 0.003, b - 0.003, (a + b) / 2
        for s in (1, -1):
            p = HULL['up', i, s]
            porthole(p, xm + 0.36 * s, 48 * s, faces[i, s])
            w = ('AAL', 'SCHOL', 'VER')[i if s > 0 else 2 - i]
            decal(deco(p, 'name', K.letters(Shape(), w, skin_frame(xm + (0.17 * (1 - i)), 79.5 * s), 0.37, 0.028, 0.006, 1.06, curve=3)))
            q = Shape()
            for x in (xa + 0.055, xb - 0.055):
                for t in range(28, 98, 8):
                    K.bolts(q, [body(x, t * s)], body_n(x, t * s), 0.016, 0.012)
            deco(p, 'hull', q)
            q, h = Shape(), (179.6 - SEAM - 0.5) / 11           # dark below the water line, and a green edge of weed on it
            p = HULL['low', i, s]
            K.skin(q, surf, (xa, xb), ((SEAM + 0.5 + 2 * h) * s, 179.6 * s), (6, 9), 0.006)
            decal(deco(p, 'keel', sleek(q)))
            q = Shape()
            for k in range(26):
                x = xa + (xb - xa) * (k + 0.5) / 26
                w_ = 0.05 + 0.045 * abs(math.sin(k * 2.3))
                c = body(x, (SEAM + 0.5 + 2 * h) * s, 0.012)
                q.blob(c - Z * w_ * 0.3, (0.036, 0.012, w_), seg=6, rings=4)
            deco(p, 'weed', q)
    # ----- the bow has a face: a cormorant
    BS = lambda u, t: (body(bow_x(u), t), body_n(bow_x(u), t))  # noqa: E731
    for s in (1, -1):
        p, low = HULL['bow', s], HULL['bowlow', s]
        for host, t0, t1, n in ((p, 0.25, SEAM, 14), (low, SEAM + 0.5, 179.6, 10)):
            q = Shape()
            K.skin(q, BS, (0.002 + 0.998 * 10 / 14, 0.9995), (t0 * s, t1 * s), (4, n), 0.007)
            decal(deco(host, 'bill', sleek(q)))
        q, h = Shape(), (179.6 - SEAM - 0.5) / 10
        K.skin(q, BS, (0.002, 0.002 + 0.998 * 10 / 14), ((SEAM + 0.5 + 2 * h) * s, 179.6 * s), (10, 8), 0.006)
        decal(deco(low, 'keel', sleek(q)))
        x, t = bow_x(0.56), 62 * s
        on_skin(p, x, t, 'white', lambda q: q.blob(V(0, 0, 0), (0.27, 0.25, 0.05), seg=22, rings=8))
        on_skin(p, x, t, 'teal', lambda q: q.blob(V(-0.05 * s, 0.01, 0.045), (0.15, 0.16, 0.03), seg=18, rings=7))
        on_skin(p, x, t, 'black', lambda q: q.blob(V(-0.06 * s, 0.01, 0.07), (0.09, 0.1, 0.022), seg=16, rings=7))
        on_skin(p, x, t, 'white', lambda q: q.blob(V(-0.09 * s, 0.06, 0.09), (0.03, 0.03, 0.01), seg=9, rings=5))
        on_skin(p, x, t, 'hull', lambda q: tb(q, ((-0.25, 0.2 + 0.05 * s, 0.03), (0, 0.29, 0.05), (0.25, 0.2 - 0.05 * s, 0.03)), [0.03, 0.05, 0.03], 4, 8))
        q = Shape()
        for t in range(28, 98, 8):
            K.bolts(q, [body(-2.66, t * s)], body_n(-2.66, t * s), 0.016, 0.012)
        deco(p, 'hull', q)
        p = HULL['tail', s]
        porthole(p, 2.62, 88 * s, 'sleep' if s > 0 else 'cat', 0.15)
        q, h = Shape(), 179.35 / 22
        K.skin(q, surf, (1.903, 3.93), ((0.25 + 15 * h) * s, 179.6 * s), (10, 7), 0.006)
        decal(deco(p, 'keel', sleek(q)))
        q = Shape()
        for t in range(28, 118, 8):
            K.bolts(q, [body(1.965, t * s)], body_n(1.965, t * s), 0.016, 0.012)
        deco(p, 'hull', q)
        # its number
        T = HULL['tower', s * -1]
        g = K.frame(U @ V(0.12, -s * (TB - 0.03), 4.95), U3 @ (X * s), Z, U3 @ V(0, -s, 0))
        deco(T, 'name', into(Shape(), lambda q: q.cyl(V(0, 0, 0), 0.3, 0.05, seg=32), g))
        decal(deco(T, 'keel', K.letters(Shape(), '7', g @ Matrix.Translation(V(0, 0, 0.025)), 0.42, 0.02, 0.008, 1, curve=3)))
        rim = Shape()
        r = (180.6, 359.4) if s > 0 else (0.6, 179.4)
        rope(rim, [tower_at(T1, a, -0.045) for a in K.span(*r, 22)], 0.062, 7)
        deco(T, 'hull_b', rim)
        q = Shape()                               # rungs up to the bridge
        for k in range(5):
            tb(q, [tower_at(4.62 + 0.2 * k, 270 + s * 0 - 52 if s > 0 else 90 + 52, -0.02), tower_at(4.62 + 0.2 * k, 270 - 47 if s > 0 else 90 + 47, 0.06), tower_at(4.62 + 0.2 * k, 270 - 39 if s > 0 else 90 + 39, 0.06), tower_at(4.62 + 0.2 * k, 270 - 34 if s > 0 else 90 + 34, -0.02)], 0.014, 2, 5)
        deco(T, 'steel', q)
        c = tower_at(5.36, 200 if s > 0 else 160, 0.03)     # a red and a green lamp
        deco(T, 'stickle_b' if s > 0 else 'green', Shape().blob(c, (0.05, 0.05, 0.06), seg=10, rings=7))
    # the bump: two plasters
    on_skin(HULL['bow', 1], bow_x(0.965), 34, 'pale', lambda q: q.box(V(-0.3, -0.075, 0.012), V(0.3, 0.075, 0.04), 0.012, Matrix.Rotation(0.7, 4, 'Z')).box(V(-0.3, -0.075, 0.02), V(0.3, 0.075, 0.05), 0.012, Matrix.Rotation(-0.7, 4, 'Z')))


# ===================================================================== the crew =====================================================================
DZ = 4.64                                                # on the deck
BZ = 5.2                                                 # on the bridge


def aboard(host, name, m, x, y, z, half, h, look, turn=0.0, **k):
    """A thing on the submarine, at x and y in U."""
    p, d = on(host, name, m, U @ V(x, y, z + GAP), half, h, look, turn + UA, **k)
    d.w = lambda m2, s, o, sz, n=-Y, **kw: words(p, m2, s, U @ (at_(V(x, y, z + GAP), turn) @ Vector(o)), U3 @ (at_(V(0, 0, 0), turn).to_3x3() @ Vector(n)), sz, **kw)
    d.g = U @ at_(V(x, y, z + GAP), turn)
    return p, d


def mate(host, name, coat, x, y, z, turn, arms, extra=None, h=0.72, hair='hair', style='short', legs='navy', hat='sailor'):
    """One of the crew on the submarine, at x and y in U."""
    def more(d):
        if hat == 'sailor':
            sailor_hat(d)
        if coat == 'white':
            sailor_shirt(d)
        if extra:
            extra(d)
    return man(name, coat, legs, x, y, turn + UA, h, hair, style, arms, more, host, c=U @ V(x, y, z + GAP))


def sailor_hat(d):
    d('white', lambda q: q.lathe([(0.084, 0.675), (0.096, 0.7), (0.098, 0.742), (0.088, 0.744), (0.02, 0.744)], seg=16))
    d('navy', lambda q: q.lathe([(0.0855, 0.668), (0.0895, 0.672), (0.0905, 0.692), (0.0865, 0.692)], seg=16))


def sailor_shirt(d):
    d('blue', lambda q: [K.torus(q, V(0, 0.0, z), r, 0.009, seg=18, ring=4) for z, r in ((0.3, 0.122), (0.36, 0.118), (0.42, 0.108))])
    d('navy', lambda q: q.prism([V(-0.1, 0.07, 0.53), V(0.1, 0.07, 0.53), V(0.085, 0.1, 0.42), V(-0.085, 0.1, 0.42)], Y * 0.012))


def captain_cap(d, m='white'):
    d(m, lambda q: q.lathe([(0.084, 0.68), (0.112, 0.715), (0.11, 0.742), (0.02, 0.744)], seg=16))
    d('navy', lambda q: q.lathe([(0.083, 0.662), (0.089, 0.665), (0.09, 0.69), (0.084, 0.692)], seg=16).blob(V(0, -0.085, 0.672), (0.07, 0.055, 0.01), seg=12, rings=5))
    d('gold', lambda q: q.blob(V(0, -0.092, 0.7), (0.022, 0.012, 0.02), seg=8, rings=5))


def beard(d, m='grey'):
    d(m, lambda q: q.blob(V(0, -0.055, 0.575), (0.07, 0.045, 0.055), seg=12, rings=8))


def topside():
    """On the deck and on the bridge: fair wind, calm sea, no land in sight."""
    F, S = FLOOR['deck', True], FLOOR['deck', False]
    for p, x0, x1 in ((F, -3.4, -1.27), (S, 0.72, 2.45)):
        q = Shape()
        for k in range(1, 7):                    # the planks
            y = -0.52 + 1.04 * k / 7
            q.box(V(x0 + 0.03, y - 0.005, 4.639), V(x1 - 0.03, y + 0.005, 4.643), 0, U)
        decal(deco(p, 'wood_b', q))
        q, r = Shape(), Shape()
        for s in (-1, 1):                         # stanchions and a wire
            n = round((x1 - x0) / 0.5)
            P = [V(x0 + 0.06 + (x1 - x0 - 0.12) * k / n, s * 0.485, 4.64) for k in range(n + 1)]
            for c in P:
                q.cyl(U @ (c + Z * 0.14), 0.011, 0.3, seg=6).blob(U @ (c + Z * 0.295), (0.02,) * 3, seg=7, rings=5)
            for z in (0.16, 0.29):
                r.tube([U @ (c + Z * z) for c in P], [0.006] * len(P), seg=4)
        deco(p, 'steel', q)
        deco(p, 'iron', r)
    us(F, (-2.6, 0.32, DZ), Z, True)
    us(S, (1.42, -0.32, DZ), Z, True)
    for p, x in ((F, -2.75), (F, -1.7), (S, 1.0), (S, 2.1)):
        pass
    # the hatch with the cook in it: something smells of herring
    p, d = aboard(S, 'hatch', 'hull', 1.02, 0.08, DZ, (0.27, 0.27), 0.16, lambda q: K.turned(q, [(0.2, 0), (0.26, 0.0), (0.26, 0.13), (0.24, 0.16), (0.2, 0.16)], axis=Z, seg=24), -30, at=(0.0, -0.235, 0.16))
    d('dark', lambda q: q.cyl(V(0, 0, 0.09), 0.205, 0.02, seg=20))
    d('hull', lambda q: q.cyl(V(0, 0.33, 0.27), 0.25, 0.05, axis=V(0, 1, 0.5), seg=24))
    d('steel', lambda q: K.torus(q, V(0, 0.29, 0.29), 0.1, 0.014, axis=V(0, 1, 0.5), seg=16))
    H = K.human(B, p, d.g @ Matrix.Translation(V(0, 0.02, 0.1)), 'white', legs=None, hair=None, arms=((-0.2, -0.12, 0.2), (0.17, -0.16, 0.34)))
    hh = lambda m, fn: deco(p, m, into(Shape(), fn, H))  # noqa: E731
    hh('white', lambda q: q.cyl(V(0, 0, 0.5), 0.078, 0.1, seg=14).blob(V(0, 0, 0.58), (0.115, 0.115, 0.06), seg=14, rings=8))
    hh('ginger', lambda q: [q.blob(V(e * 0.03, -0.088, 0.366), (0.04, 0.014, 0.014), seg=8, rings=5) for e in (-1, 1)])
    hh('steel', lambda q: q.cyl(V(0.17, -0.2, 0.42), 0.01, 0.3, axis=V(0, -0.3, 1), seg=6).blob(V(0.17, -0.25, 0.57), (0.045, 0.045, 0.035), seg=10, rings=6))
    # somebody who has caught a boot, and calls it a big one
    p, d = aboard(S, 'angler', 'yellow', 1.88, -0.12, DZ, (0.18, 0.18), 0.76, lambda q: q.lathe([(0.12, 0.0), (0.145, 0.24), (0.13, 0.25), (0.02, 0.25)], seg=16), 12, at=(0, 0.02, 0.76))
    H = K.human(B, p, d.g @ Matrix.Translation(V(0, 0.02, 0.27)), 'white', trousers='navy', hair='ginger', arms=((-0.14, -0.22, 0.2), (0.14, -0.24, 0.22)))
    hh = lambda m, fn: deco(p, m, into(Shape(), fn, H))  # noqa: E731
    hh('white', lambda q: q.lathe([(0.088, 0.435), (0.104, 0.455), (0.104, 0.496), (0.02, 0.5)], seg=14))
    d('wood_b', lambda q: q.cyl(V(0.02, -0.55, 0.78), 0.011, 0.95, axis=V(-0.05, -0.75, 0.62), r2=0.006, seg=6))
    d('paper', lambda q: q.cyl(V(-0.01, -0.91, 0.82), 0.003, 0.5, seg=4))
    d('green', lambda q: q.cyl(V(-0.01, -0.91, 0.47), 0.045, 0.2, seg=10).blob(V(-0.01, -0.95, 0.37), (0.045, 0.095, 0.04), seg=10, rings=6))
    # the sunbather, as on any cruise
    p, d = aboard(F, 'sunbather', 'awn', -2.52, -0.14, DZ, (0.5, 0.2), 0.16, lambda q: q.box(V(-0.52, -0.2, 0), V(0.52, 0.2, 0.025), 0.008), 0, at=(-0.18, 0.0, 0.17))
    d('awn_b', lambda q: [K.sb(q, x - 0.04, x + 0.04, -0.2, 0.2, 0.024, 0.029) for x in (-0.4, -0.2, 0.2, 0.4)], True)
    G = d.g @ Matrix.Rotation(-PI / 2, 4, 'Z') @ Matrix.Translation(V(0, 0.02, 0.085))
    H = K.human(B, p, G, 'red', legs='out', trousers='skin', hair='blond', lean=82, feet='skin', arms=((-0.14, 0.02, 0.44), (0.14, 0.02, 0.44)))
    deco(p, 'black', into(Shape(), lambda q: [q.box(V(e * 0.038 - 0.032, -0.095, 0.395), V(e * 0.038 + 0.032, -0.075, 0.43), 0.006) for e in (-1, 1)] and q.box(V(-0.08, -0.09, 0.418), V(0.08, -0.08, 0.426)), H))
    # the one who mops the deck, with a duck in the bucket
    def mop(d):
        d('wood', lambda q: q.cyl(V(0.02, -0.26, 0.4), 0.013, 0.8, axis=V(-0.25, -0.12, 1), seg=6))
        d('paper', lambda q: [tb(q, [(0.12, -0.21, 0.06), (0.12 + 0.09 * math.cos(a), -0.21 + 0.09 * math.sin(a), 0.045), (0.12 + 0.14 * math.cos(a), -0.21 + 0.14 * math.sin(a), 0.012)], [0.022, 0.018, 0.012], 2, 5) for a in K.span(0, 5.6, 8)])
    mate(F, 'mopper', 'white', -1.62, 0.12, DZ, -28, ((-0.1, -0.24, 0.44), (0.06, -0.26, 0.54)), mop, hair='black', style='tails')
    # ----- the bridge: 'land in sight?' 'only ocean, captain'
    h = PARTS['bridge']

    def scope(d):
        captain_cap(d)
        beard(d)
        d('brass', lambda q: q.cyl(V(-0.02, -0.21, 0.645), 0.028, 0.2, axis=V(0, -1, 0.06), seg=12).cyl(V(-0.02, -0.38, 0.655), 0.038, 0.18, axis=V(0, -1, 0.06), seg=12))
        d('gold', lambda q: [q.blob(V(e * 0.045, -0.115, z), (0.012,) * 3, seg=6, rings=4) for e in (-1, 1) for z in (0.3, 0.38, 0.45)] and [K.torus(q, V(e * 0.165, -0.05, 0.42), 0.036, 0.008, axis=V(e * 0.4, -0.5, 1), seg=12, ring=4) for e in (-1, 1)])
    mate(h, 'captain', 'navy', -0.76, 0.0, BZ, -72, ((-0.08, -0.26, 0.62), (0.05, -0.36, 0.6)), scope, h=0.8, hat=None)

    def look_out(d):
        d('gull', lambda q: q.prism([V(0.27, -0.24, 0.66), V(0.44, -0.3, 0.63), V(0.44, -0.3, 0.77), V(0.27, -0.24, 0.8)], Y * 0.012))
        d('wood', lambda q: q.cyl(V(0.265, -0.235, 0.6), 0.011, 0.42, seg=6))
    mate(h, 'lookout', 'white', 0.26, 0.0, BZ, 42, ((-0.1, -0.17, 0.66), (0.25, -0.22, 0.5)), look_out, hair='blond')
    # the periscope, and the bird the ship is named after
    p = PARTS['periscope']
    for x in (TX + 0.02,):
        ua('bridge', (x, 0, BZ))
    us(p, (TX + 0.02, 0, 7.22), Z, True)
    dd = lambda m, fn: deco(p, m, into(Shape(), fn, U))  # noqa: E731
    dd('glass', lambda q: q.cyl(V(TX - 0.23, 0, 7.12), 0.07, 0.04, axis=X, seg=16))
    dd('brass', lambda q: [K.torus(q, V(TX + 0.02, 0, z), 0.068, 0.016, seg=16) for z in (5.55, 6.3, 6.95)])

    def corm(q):
        K.blend(q, [(V(0, 0.05, 0.2), (0.09, 0.12, 0.14)), (V(0, 0.0, 0.33), (0.055, 0.055, 0.09))], 0.035)
        tb(q, [(0, -0.01, 0.34), (0, -0.06, 0.45), (0, -0.02, 0.55), (0, -0.05, 0.62)], [0.05, 0.036, 0.032, 0.042], 4, 9)
        q.blob(V(0, -0.075, 0.625), (0.04, 0.055, 0.038), seg=10, rings=7).prism([V(-0.045, 0.12, 0.14), V(0.045, 0.12, 0.14), V(0.06, 0.24, -0.06), V(-0.06, 0.24, -0.06)], V(0, 0.02, 0.012))
    p2, d = aboard(None, 'cormorant', 'corm', TX + 0.02, 0.0, 7.22, (0.18, 0.16), 0.5, corm, -78, at=(0, 0.09, 0.335), n=V(0, 0.35, 1))
    d('beak', lambda q: q.cyl(V(0, -0.16, 0.62), 0.016, 0.12, axis=V(0, -1, -0.08), r2=0.008, seg=7).blob(V(0, -0.215, 0.605), (0.009, 0.01, 0.018), seg=6, rings=4).blob(V(0, -0.095, 0.6), (0.032, 0.04, 0.024), seg=9, rings=6))
    d('black', lambda q: [q.blob(V(e * 0.034, -0.09, 0.64), (0.009, 0.01, 0.011), seg=6, rings=4) for e in (-1, 1)])
    for e in (-1, 1):                           # its wings hung out to dry
        d('corm_b', lambda q: q.prism([V(e * 0.06, 0.02, 0.36), V(e * 0.26, 0.0, 0.47), V(e * 0.5, 0.03, 0.4), V(e * 0.47, 0.035, 0.27), V(e * 0.4, 0.035, 0.29), V(e * 0.36, 0.035, 0.18), V(e * 0.29, 0.035, 0.22), V(e * 0.24, 0.035, 0.1), V(e * 0.17, 0.035, 0.17), V(e * 0.08, 0.035, 0.1)], Y * 0.028, 0.006))  # noqa: B023
        d('corm', lambda q: tb(q, [(e * 0.06, 0.03, 0.36), (e * 0.26, 0.01, 0.47), (e * 0.5, 0.04, 0.4)], [0.034, 0.026, 0.012], 4, 7))  # noqa: B023
    d('beak', lambda q: [q.blob(V(e * 0.05, 0.0, 0.012), (0.035, 0.06, 0.014), seg=8, rings=4) for e in (-1, 1)])
    # the wash: from the staff on the bow to the periscope
    p, d = aboard(F, 'washing', 'wood', -3.225, 0.0, DZ, (0.165, 0.165), 0.14, lambda q: q.cyl(V(0, 0, 0.07), 0.16, 0.14, r2=0.13, seg=18).cyl(V(0, 0, 0.75), 0.022, 1.4, r2=0.016, seg=9), 0, at=(0.0, -0.09, 0.14))
    A, C = V(0, 0, 1.42), V(2.94, 0, 2.27)
    P = [A.lerp(C, t) - Z * 0.5 * t * (1 - t) for t in K.span(0, 1, 12)]
    at_l = lambda t: A.lerp(C, t) - Z * 0.5 * t * (1 - t)  # noqa: E731
    d('paper', lambda q: q.tube(P, [0.008] * 13, seg=4))
    sl = (C.z - A.z) / C.x

    def cloth_(m, t, pts, wind=0.05):
        o = at_l(t)
        d(m, lambda q: K.sheet(q, [[o + V(x, wind * math.sin(v * 2.6 + x * 9) * v, x * sl - v * h) for v in (0, 0.33, 0.66, 1)] for x, h in pts], 0.012))
    cloth_('white', 0.13, [(-0.13, 0.34), (-0.05, 0.36), (0.05, 0.35), (0.13, 0.34)])
    cloth_('awn', 0.13, [(-0.13, 0.08), (0.13, 0.08)], 0.0)
    for t, m, w in ((0.27, 'red', 0.12), (0.88, 'blue', 0.1)):        # long johns, still on duty
        cloth_(m, t, [(-w, 0.42), (-w * 0.55, 0.44), (-0.012, 0.44)])
        cloth_(m, t, [(0.012, 0.42), (w * 0.55, 0.44), (w, 0.43)])
        cloth_(m, t, [(-w, 0.2), (0, 0.2), (w, 0.2)], 0.02)
    cloth_('yellow', 0.41, [(-0.06, 0.2), (0.0, 0.21), (0.05, 0.2)])
    cloth_('teal', 0.475, [(-0.05, 0.2), (0.0, 0.21), (0.05, 0.2)])
    cloth_('white', 0.6, [(-0.2, 0.36), (-0.1, 0.38), (0.0, 0.36), (0.1, 0.38), (0.2, 0.36)])
    cloth_('pink', 0.75, [(-0.07, 0.2), (0.0, 0.24), (0.07, 0.2)])
    # tower planes, and the one who sits there and dangles their legs
    for s in (-1, 1):
        p, d = up('towerplane', 'hull_b', [(-1.0, -0.36, *sorted((s * 0.5, s * 1.12)), 5.2, 5.3)], lambda q: q.prism([V(-1.05, s * 0.4, 5.2), V(-0.18, s * 0.4, 5.2), V(-0.34, s * 1.12, 5.2), V(-0.9, s * 1.12, 5.2)], Z * 0.1, 0.02))  # noqa: B023
        PARTS['plane' + str(s)] = p
        us(p, (-0.86, s * 0.93, 5.3), Z, True)
    p, d = aboard(PARTS['plane-1'], 'dangler', 'white', -0.5, -0.9, 5.3, (0.18, 0.18), 0.5, lambda q: q.box(V(-0.1, -0.08, 0), V(0.1, 0.08, 0.02), 0.005), 0, at=(0, 0.02, 0.5))
    H = K.human(B, p, d.g @ Matrix.Translation(V(0, 0.0, 0.0)), 'white', trousers='navy', hair='black', arms=((-0.17, -0.08, 0.06), (0.1, -0.2, 0.3)))
    hh = lambda m, fn: deco(p, m, into(Shape(), fn, H))  # noqa: E731
    hh('white', lambda q: q.lathe([(0.088, 0.435), (0.104, 0.455), (0.104, 0.496), (0.02, 0.5)], seg=14))
    hh('pink', lambda q: q.blob(V(0.1, -0.22, 0.38), (0.045, 0.045, 0.055), seg=10, rings=7))
    hh('wood', lambda q: q.cyl(V(0.1, -0.21, 0.32), 0.026, 0.08, r2=0.03, seg=8))


# ===================================================================== inside =====================================================================
FZ, FB = 2.62, 2.47                                      # the floor
INNER = []


def lining(p, f, a, b, t0, t1, n):
    """Its skin is light on the inside."""
    q = Shape()
    K.skin(q, lambda u, t: (f(u, t, -SK - 0.006), -(f(u, t, 0.1) - f(u, t)).normalized()), (a, b), (t0, t1), n, 0.0)
    deco(p, 'inside', sleek(q))


def inner_half(x, z, d=0.03):
    """Half the room inside the hull at x and height z, d from its skin."""
    P = [tube_at(x, t, -SK - d) for t in range(4, 178, 2)]
    lo = min(P, key=lambda p: abs(p.z - z))
    return abs(lo.y)


def rooms():
    e = 0.003
    BW = lambda u, t, d=0.0: body(bow_x(u), t, d)  # noqa: E731
    for i, (a, b) in enumerate(zip(XS, XS[1:])):
        for s in (1, -1):
            lining(HULL['up', i, s], body, a + e, b - e, 0.5 * s, (SEAM - 0.5) * s, (2, 9))
            lining(HULL['low', i, s], body, a + e, b - e, (SEAM + 1) * s, 179 * s, (2, 7))
    for s in (1, -1):
        lining(HULL['bow', s], BW, 0.01, 0.9, 0.5 * s, (SEAM - 0.5) * s, (8, 9))
        lining(HULL['bowlow', s], BW, 0.01, 0.9, (SEAM + 1) * s, 179 * s, (8, 7))
        lining(HULL['tail', s], body, 1.91, 3.8, 0.5 * s, 179 * s, (6, 16))
    for x in (-2.4, -0.9, 0.6, 1.7):              # the ribs
        f = Fine()
        x_ = min(x, 1.86)
        K.shell(f, lambda a, t: tube_at(max(min(a, 1.9), -2.6), t, -SK - 0.007) + X * (a - max(min(a, 1.9), -2.6)), lambda a, t: tube_at(max(min(a, 1.9), -2.6), t, -SK - 0.14) + X * (a - max(min(a, 1.9), -2.6)), (x_ - 0.06, x_ + 0.06), (-126, 126), (1, 26), (1, 13))
        for bm in (f.bm, f.px.bm):
            bmesh.ops.transform(bm, matrix=U, verts=list(bm.verts))
        p = part('rib', 'steel_b', f, bev=0.015)
        q = Shape()
        for t in range(-117, 118, 13):
            o, n = U @ (tube_at(x, t, -SK - 0.142) + X * (x_ - x)), -(U3 @ V(0, -math.sin(t * D2R), math.cos(t * D2R)))
            K.bolts(q, [o], n, 0.016, 0.012)
        deco(p, 'iron', q)
        for t, mc in ((-39, 0), (39, 0)):
            n = U3 @ V(0, -math.sin(t * D2R), math.cos(t * D2R))
            scr(p, U @ (tube_at(x, t, -SK - 0.007) + X * (x_ - x)), n, not mc, mc)
    cuts = (-4.15, -2.6, -1.1, 0.4, 1.9, 3.0)
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        xs = K.span(a + E, b - E, 8 if i in (0, 4) else 2)
        P = [V(x, -inner_half(x, FB), FB) for x in xs] + [V(x, inner_half(x, FB), FB) for x in xs[::-1]]
        f = Fine()
        for h in (f.bm, f.px.bm):
            t = Shape()
            t.prism([U @ v for v in P], Z * (FZ - FB))
            h.from_mesh(mesh_of(t))
        p = part('floor', 'floor', f)
        FLOOR[i] = p
        q = Shape()
        for y in K.span(-0.72, 0.72, 6):
            q.box(V((a if i else -3.7) + 0.02, y - 0.005, FZ - 0.001), V((b if i < 4 else 2.4) - 0.02, y + 0.005, FZ + 0.003), 0, U)
        decal(deco(p, 'wood_b', q))
    for i, (a, b) in enumerate(((-2.5, -0.36), (-0.35, 1.8))):
        p, d = up('keelson', 'iron', [(a, b, -0.33, 0.33, 2.11, 2.2)], lambda q: K.sb(q, a, b, -0.33, 0.33, 2.11, 2.2, 0.015))  # noqa: B023
        FLOOR['k', i] = p
        us(p, (a + 0.27, 0.0, 2.2), Z, True)
        us(p, (b - (0.2 if i else 0.89), 0.0, 2.2), Z, False, 0.1)


def cabin(i, name, m, x, y, half, h, look, turn=0.0, z=FZ, **k):
    return aboard(FLOOR[i], name, m, x, y, z, half, h, look, turn, **k)


def seat(q):
    q.cyl(V(0, 0, 0.13), 0.03, 0.26, seg=8).cyl(V(0, 0, 0.27), 0.13, 0.04, seg=16).cyl(V(0, 0, 0.012), 0.12, 0.024, seg=16)


def inside():
    """From the bow to the stern: they listen, they navigate, they steer, they eat, and one of them pedals."""
    hat = lambda H, p: deco(p, 'white', into(Shape(), lambda q: q.lathe([(0.088, 0.435), (0.104, 0.455), (0.104, 0.496), (0.02, 0.5)], seg=14), H))  # noqa: E731
    # ----- the sonar: there is something big out there, and it says kwak
    p, d = cabin(0, 'sonar', 'cart', -3.86, 0.0, (0.36, 0.17), 0.85, lambda q: boxes(q, (-0.36, 0.36, -0.17, 0.15, 0, 0.42), (-0.34, 0.34, -0.06, 0.15, 0.4, 0.85), bev=0.025), 90, at=(0.0, 0.05, 0.85))
    d('radar', lambda q: q.cyl(V(-0.08, -0.066, 0.63), 0.17, 0.02, axis=Y, seg=26))
    d('dark', lambda q: K.torus(q, V(-0.08, -0.068, 0.63), 0.175, 0.018, axis=Y, seg=26) and K.torus(q, V(-0.08, -0.077, 0.63), 0.1, 0.004, axis=Y, seg=22) and [q.blob(V(-0.09, -0.076, 0.62), (0.055, 0.006, 0.032), seg=10, rings=6), q.blob(V(-0.04, -0.076, 0.665), (0.028, 0.006, 0.026), seg=9, rings=6), q.blob(V(-0.005, -0.076, 0.662), (0.02, 0.006, 0.008), seg=7, rings=4)])
    d('red', lambda q: [q.cyl(V(0.17 + 0.08 * (k % 2), -0.066, 0.5 + 0.08 * (k // 2)), 0.022, 0.02, axis=Y, seg=10) for k in range(6)])
    d('steel', lambda q: [q.cyl(V(-0.25 + 0.1 * k, -0.11, 0.43), 0.02, 0.05, seg=9) for k in range(6)])
    d.w('white', 'KWAK', (0.0, -0.172, 0.25), 0.13)
    p, d = cabin(0, 'listener', 'steel', -3.2, -0.12, (0.18, 0.18), 0.78, seat, -90, at=(0, 0.02, 0.77))
    H = K.human(B, p, d.g @ Matrix.Translation(V(0, 0.02, 0.29)), 'white', trousers='navy', hair='blond', arms=((-0.1, -0.02, 0.39), (0.14, -0.24, 0.14)))
    hh = lambda m, fn: deco(p, m, into(Shape(), fn, H))  # noqa: E731
    hh('black', lambda q: [q.cyl(V(e * 0.088, 0.0, 0.4), 0.045, 0.035, axis=X, seg=12) for e in (-1, 1)] and K.torus(q, V(0, 0, 0.405), 0.094, 0.011, axis=Y, seg=20, a0=0, a1=180))
    d('paper', lambda q: K.sb(q, 0.04, 0.2, -0.32, -0.2, 0.4, 0.415))
    # the captain's bed, with everything a captain needs
    p, d = cabin(0, 'cot', 'wood_b', -3.02, 0.52, (0.34, 0.2), 0.42, lambda q: boxes(q, (-0.36, 0.36, -0.19, 0.2, 0.1, 0.2), (-0.36, -0.32, -0.19, 0.2, 0, 0.42), (0.32, 0.36, -0.19, 0.2, 0, 0.34), bev=0.012), 0, at=(0.1, 0.0, 0.32))
    d('white', lambda q: K.pillow(q, V(-0.2, 0.0, 0.27), (0.2, 0.3, 0.1), n=8))
    d('bunk', lambda q: q.box(V(-0.08, -0.2, 0.18), V(0.32, 0.21, 0.31), 0.035))
    d('bear', lambda q: K.blend(q, [(V(-0.19, -0.02, 0.36), (0.055, 0.045, 0.06)), (V(-0.19, -0.03, 0.45), (0.045, 0.042, 0.042))], 0.025) and [q.blob(V(-0.19 + e * 0.035, -0.025, 0.49), (0.018,) * 3, seg=7, rings=5) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(-0.19 + e * 0.017, -0.07, 0.46), (0.007,) * 3, seg=6, rings=4) for e in (-1, 1)])
    # ----- the chart room: the chart is upside down, and somebody has put their mug on the village
    p, d = cabin(1, 'charttable', 'wood_b', -1.86, 0.02, (0.44, 0.27), 0.42, lambda q: boxes(q, (-0.44, 0.44, -0.27, 0.27, 0.37, 0.42), (-0.4, 0.4, -0.23, 0.23, 0.28, 0.37), bev=0.012) and [K.sb(q, x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0, 0.3) for x in (-0.38, 0.38) for y in (-0.2, 0.2)], 0, at=(0.31, -0.13, 0.42))
    d('sea_map', lambda q: K.sb(q, -0.4, 0.2, -0.24, 0.24, 0.42, 0.428), True)
    d('gold', lambda q: [q.blob(V(x, y, 0.43), (a, b, 0.006), seg=12, rings=5) for x, y, a, b in ((-0.25, 0.1, 0.09, 0.07), (-0.02, -0.08, 0.1, 0.08), (0.09, 0.13, 0.06, 0.05))])
    d('red', lambda q: q.tube([V(-0.32, -0.15, 0.434), V(-0.18, -0.1, 0.434), V(-0.2, 0.0, 0.434), V(-0.05, 0.04, 0.434), V(-0.13, 0.17, 0.434), V(0.12, 0.02, 0.434)], [0.007] * 6, seg=4))
    d('white', lambda q: q.lathe([(0.04, 0.425), (0.045, 0.51), (0.038, 0.51), (0.034, 0.44)], center=V(-0.22, 0.1, 0), seg=12))
    decal(deco(p, 'navy', K.letters(Shape(), 'OCEAAN', d.g @ Matrix.Translation(V(-0.1, 0.0, 0.429)) @ Matrix.Rotation(PI, 4, 'Z'), 0.085, 0.004, 0.002, 1.05, curve=2)))
    d.w('white', 'WAAR?', (0, -0.231, 0.325), 0.065)
    mate(FLOOR[1], 'navigator', 'navy', -1.86, 0.54, FZ, 0, ((-0.05, -0.05, 0.72), (0.12, -0.3, 0.46)), lambda d: captain_cap(d, 'navy') or d('wood', lambda q: q.cyl(V(0.12, -0.33, 0.5), 0.01, 0.16, axis=V(0.2, 0.1, 1), seg=5)), hair='grey', hat=None)

    def compass(d):
        d('brass', lambda q: q.cyl(V(0.0, -0.26, 0.47), 0.09, 0.05, axis=V(0, -0.35, 1), seg=18))
        d('paper', lambda q: q.cyl(V(0.0, -0.269, 0.495), 0.075, 0.01, axis=V(0, -0.35, 1), seg=18))
        d('red', lambda q: q.prism([V(-0.06, -0.262, 0.507), V(0, -0.282, 0.501), V(0.06, -0.29, 0.498), V(0, -0.27, 0.505)], V(0, -0.003, 0.008)))
    mate(FLOOR[1], 'compass', 'white', -2.24, -0.5, FZ, 24, ((-0.09, -0.24, 0.43), (0.09, -0.24, 0.43)), compass, hair='ginger', style='tails', h=0.68)
    p, d = cabin(1, 'globe', 'brass', -1.4, -0.5, (0.17, 0.165), 0.56, lambda q: q.cyl(V(0, 0, 0.02), 0.13, 0.04, seg=16).cyl(V(0, 0, 0.1), 0.02, 0.18, seg=8) and K.torus(q, V(0, 0, 0.36), 0.19, 0.012, axis=V(0.3, 1, 0), seg=24, a0=-90, a1=110), 0, at=(0, -0.02, 0.545))
    d('sea_map', lambda q: q.blob(V(0, 0, 0.36), (0.17,) * 3, seg=20, rings=14))
    d('green', lambda q: [q.blob(V(0, 0, 0.36) + V(*v).normalized() * 0.155, (a, a, a * 0.8), seg=9, rings=6) for v, a in (((-0.6, -1, 0.4), 0.06), ((0.4, -1, -0.2), 0.055), ((0.9, -0.6, 0.6), 0.05), ((0, 0.6, 0.9), 0.06), ((-0.2, -0.9, -0.8), 0.04))])
    # ----- under the tower: the periscope sees a monster
    p, d = cabin(2, 'eyepiece', 'steel', TX + 0.02, 0.05, (0.165, 0.165), 1.66, lambda q: q.cyl(V(0, 0, 1.0), 0.085, 1.32, seg=18).cyl(V(0, 0, 0.6), 0.115, 0.36, seg=18).cyl(V(0, 0, 0.012), 0.15, 0.024, seg=20).cyl(V(0, 0, 0.2), 0.04, 0.4, seg=10), 0, at=(0, -0.165, 1.1), n=-Y)
    d('steel', lambda q: q.cyl(V(0, -0.11, 1.1), 0.14, 0.11, axis=Y, seg=18))
    d('black', lambda q: [q.cyl(V(e * 0.22, 0, 0.52), 0.022, 0.2, axis=X, seg=9) for e in (-1, 1)] and q.box(V(-0.17, -0.05, 0.6), V(-0.1, 0.05, 0.68), 0.01))
    d('brass', lambda q: [K.torus(q, V(0, 0, z), 0.088, 0.014, seg=18) for z in (0.82, 1.2, 1.56)])
    d.w('red', 'MONSTER!', (0.0, -0.118, 0.7), 0.05)
    mate(FLOOR[2], 'watcher', 'white', -0.72, 0.05, FZ, 90, ((-0.17, -0.3, 0.5), (0.17, -0.3, 0.5)), hair='black', h=0.76)
    p, d = cabin(2, 'gauges', 'cart', -0.36, 0.63, (0.56, 0.1), 1.02, lambda q: boxes(q, (-0.56, 0.56, -0.08, 0.1, 0, 1.02), bev=0.025), 0, at=(0.0, 0.0, 1.02))
    for x, z, r in ((-0.36, 0.76, 0.13), (-0.08, 0.8, 0.09), (0.36, 0.76, 0.13)):
        d('paper', lambda q: q.cyl(V(x, -0.085, z), r, 0.02, axis=Y, seg=22))  # noqa: B023
        d('brass', lambda q: K.torus(q, V(x, -0.09, z), r, 0.016, axis=Y, seg=22))  # noqa: B023
        d('red', lambda q: q.prism([V(x - 0.012, -0.1, z), V(x + 0.012, -0.1, z), V(x - r * 0.5, -0.1, z + r * 0.62)], Y * 0.006))  # noqa: B023
    d.w('white', 'DIEPTE', (-0.3, -0.082, 0.53), 0.085)
    d.w('white', '1 M', (-0.3, -0.082, 0.4), 0.1)
    d('red', lambda q: [q.cyl(V(0.08 + 0.12 * k, -0.13, 0.42 + 0.03 * (k % 2)), 0.012, 0.16, axis=V(0, -0.5, 1), seg=6).blob(V(0.08 + 0.12 * k, -0.17, 0.5 + 0.03 * (k % 2)), (0.026,) * 3, seg=8, rings=6) for k in range(4)])

    def wheel_(d):
        d('wood_b', lambda q: K.torus(q, V(0, -0.27, 0.42), 0.15, 0.018, axis=Y, seg=24) and [q.cyl(V(0, -0.27, 0.42), 0.011, 0.44, axis=V(math.cos(a), 0, math.sin(a)), seg=6) for a in (0.2, 0.2 + PI / 4, 0.2 + PI / 2, 0.2 + 3 * PI / 4)])
        d('brass', lambda q: q.cyl(V(0, -0.27, 0.42), 0.036, 0.06, axis=Y, seg=12).cyl(V(0, -0.23, 0.2), 0.024, 0.4, seg=8))
    mate(FLOOR[2], 'helmsman', 'white', 0.13, -0.32, FZ, 0, ((-0.13, -0.26, 0.5), (0.13, -0.26, 0.5)), wheel_, hair='grey')
    # ----- the mess: pea soup in summer, and one of them is seasick
    p, d = cabin(3, 'bunks', 'wood_b', 1.16, 0.56, (0.56, 0.2), 1.08, lambda q: [boxes(q, (-0.56, 0.56, -0.2, 0.2, z, z + 0.06), (-0.56, 0.56, -0.21, -0.18, z, z + 0.13), bev=0.01) for z in (0.16, 0.74)] and [K.sb(q, x - 0.025, x + 0.025, y - 0.02, y + 0.02, 0, 1.08) for x in (-0.54, 0.54) for y in (-0.19, 0.19)], 0, at=(0.1, 0.0, 1.02))
    for z, m, hr, sk in ((0.22, 'bunk', 'black', 'skin_b'), (0.8, 'awn', 'ginger', 'skin')):
        d('white', lambda q: K.pillow(q, V(-0.42, 0.0, z + 0.05), (0.2, 0.3, 0.09), n=8))  # noqa: B023
        d(m, lambda q: q.blob(V(0.08, 0, z + 0.05), (0.42, 0.17, 0.13), seg=18, rings=9).blob(V(0.45, 0, z + 0.1), (0.05, 0.09, 0.09), seg=9, rings=6))  # noqa: B023
        d(sk, lambda q: q.blob(V(-0.38, -0.02, z + 0.16), (0.08, 0.078, 0.075), seg=12, rings=8).blob(V(-0.35, -0.03, z + 0.24), (0.02, 0.018, 0.02), seg=7, rings=5).blob(V(0.0, -0.17, z + 0.1), (0.05, 0.035, 0.03), seg=8, rings=5))  # noqa: B023
        d(hr, lambda q: q.blob(V(-0.42, -0.0, z + 0.17), (0.07, 0.085, 0.08), seg=10, rings=7))  # noqa: B023
    p, d = cabin(3, 'stove', 'iron', 0.75, -0.42, (0.2, 0.18), 0.6, lambda q: boxes(q, (-0.2, 0.2, -0.18, 0.18, 0.03, 0.4), (-0.21, 0.21, -0.19, 0.19, 0.38, 0.42), bev=0.015), 0, at=(0.0, 0.0, 0.6))
    d('red', lambda q: q.lathe([(0.13, 0.42), (0.155, 0.45), (0.155, 0.6), (0.14, 0.6), (0.135, 0.5)], seg=20) and [q.box(V(e * 0.18 - 0.03, -0.03, 0.55), V(e * 0.18 + 0.03, 0.03, 0.575), 0.006) for e in (-1, 1)])
    d('soup', lambda q: q.cyl(V(0, 0, 0.58), 0.142, 0.02, seg=20) and [q.blob(V(0.08 * math.cos(a), 0.08 * math.sin(a), 0.59), (0.025, 0.025, 0.012), seg=7, rings=4) for a in (0.4, 2.0, 4.1)])
    d.w('white', 'SNERT', (0, -0.157, 0.52), 0.07)
    d('black', lambda q: q.box(V(-0.13, -0.19, 0.1), V(0.13, -0.175, 0.3), 0.01))
    d('lamp', lambda q: q.box(V(-0.09, -0.197, 0.15), V(0.09, -0.188, 0.25), 0.008))
    p, d = cabin(3, 'seasick', 'wood', 1.42, -0.36, (0.18, 0.18), 0.74, lambda q: q.box(V(-0.16, -0.14, 0), V(0.16, 0.16, 0.25), 0.012), 14, at=(0, -0.01, 0.735))
    H = K.human(B, p, d.g @ Matrix.Translation(V(0, 0.02, 0.265)), 'white', trousers='navy', hair='hair', skin='sick', lean=-14, nod=18, arms=((-0.1, -0.24, 0.1), (0.1, -0.24, 0.1)))
    d('blue', lambda q: q.lathe([(0.075, 0.24), (0.11, 0.42), (0.115, 0.425), (0.1, 0.42), (0.07, 0.27)], center=V(0, -0.3, 0), seg=16))
    d('dark', lambda q: q.cyl(V(0, -0.3, 0.38), 0.095, 0.01, seg=14))
    # ----- the engine: one seafarer power
    p, d = cabin(4, 'stoker', 'red', 2.3, 0.0, (0.3, 0.17), 0.98, lambda q: [K.bar(q, V(*a), V(*b), 0.034, 0.034, side=Y) for a, b in (((-0.27, 0, 0.02), (0.26, 0, 0.02)), ((-0.2, 0, 0.02), (-0.24, 0, 0.62)), ((0.1, 0, 0.02), (0.16, 0, 0.5)), ((-0.21, 0, 0.35), (0.05, 0, 0.2)), ((0.05, 0, 0.2), (0.13, 0, 0.42)))] and [K.sb(q, x - 0.02, x + 0.02, -0.12, 0.12, 0, 0.035) for x in (-0.27, 0.24)], 0, at=(0.14, 0.0, 0.98))
    H = K.human(B, p, d.g @ Matrix.Translation(V(0.16, 0, 0.5)) @ Matrix.Rotation(-PI / 2, 4, 'Z') @ Matrix.Translation(V(0, 0.02, 0)), 'red', trousers='navy', hair='black', style='bun', lean=-12, arms=((-0.13, -0.36, 0.1), (0.13, -0.36, 0.1)))
    d('black', lambda q: q.blob(V(0.17, 0, 0.5), (0.08, 0.055, 0.028), seg=10, rings=6).cyl(V(-0.24, 0, 0.63), 0.014, 0.3, axis=Y, seg=7))
    d('iron', lambda q: K.gear(q, V(0.05, 0.0, 0.2), Y, 0.1, 14, 0.025, 0.02))
    d('steel', lambda q: q.tube([V(0.05, -0.02, 0.3), V(0.5, -0.02, 0.35)], [0.009] * 2, seg=5).tube([V(0.05, -0.02, 0.1), V(0.5, -0.02, 0.09)], [0.009] * 2, seg=5))
    p, d = cabin(4, 'flywheel', 'brass', 2.79, 0.0, (0.17, 0.165), 0.78, lambda q: K.gear(q, V(0, 0, 0.4), X, 0.31, 22, 0.07, 0.035) and [q.box(V(-0.12, y - 0.02, 0), V(0.12, y + 0.02, 0.42), 0.01) for y in (-0.12, 0.12)], 0, at=(0.0, 0.0, 0.76))
    d('iron', lambda q: q.cyl(V(0, 0, 0.4), 0.05, 0.3, axis=X, seg=12).cyl(V(0, 0, 0.4), 0.1, 0.1, axis=X, seg=16))
    d('cream', lambda q: [q.cyl(V(0, 0.2 * math.cos(a), 0.4 + 0.2 * math.sin(a)), 0.05, 0.078, axis=X, seg=12) for a in K.span(0, 2 * PI * 5 / 6, 5)])
    p, d = up('shaft', 'steel', [(3.02, 3.96, -0.05, 0.05, 3.4, 3.5)], lambda q: K.bar(q, V(2.94, 0, 3.05), V(3.35, 0, 3.45), 0.06, 0.06, side=Y).cyl(V(3.65, 0, 3.5), 0.045, 0.7, axis=V(1, 0, 0.1), seg=12))
    d('brass', lambda q: [K.torus(q, V(x, 0, 3.47 + 0.1 * (x - 3.4)), 0.055, 0.016, axis=X, seg=14) for x in (3.4, 3.62, 3.84)])
    d('steel', lambda q: q.cyl(V(3.45, 0, 3.55), 0.15, 0.06, seg=16))
    us(p, (3.45, 0, 3.58), Z, True)
    # ----- in the bilge: why the compass spins
    p, d = aboard(FLOOR['k', 0], 'magnet', 'red', -1.75, 0.0, 2.2, (0.24, 0.17), 0.256, lambda q: K.torus(q, V(0, 0.0, 0.06), 0.15, 0.05, seg=26, ring=8, a0=0, a1=180).box(V(-0.2, -0.13, 0.01), V(-0.1, 0.0, 0.11), 0.01).box(V(0.1, -0.13, 0.01), V(0.2, 0.0, 0.11), 0.01), 0, at=(0.0, 0.0, 0.256))
    d('steel', lambda q: [q.box(V(e * 0.15 - 0.052, -0.2, 0.008), V(e * 0.15 + 0.052, -0.12, 0.112), 0.01) for e in (-1, 1)] and [q.tube([V(x, y, 0.05), V(x + 0.07, y - 0.05, 0.06)], [0.008, 0.006], seg=5).blob(V(x - 0.02, y + 0.015, 0.05), (0.03, 0.02, 0.008), seg=8, rings=4) for x, y in ((-0.05, -0.24), (0.08, -0.22), (0.0, -0.18))])
    d('mouse', lambda q: q.blob(V(0, 0.0, 0.1), (0.095, 0.08, 0.09), seg=12, rings=8).blob(V(-0.09, -0.03, 0.12), (0.052, 0.045, 0.043), seg=10, rings=7).blob(V(-0.075, -0.05, 0.17), (0.028, 0.01, 0.028), seg=8, rings=5).blob(V(-0.06, 0.02, 0.17), (0.028, 0.01, 0.028), seg=8, rings=5) and tb(q, [(0.08, 0.02, 0.05), (0.17, -0.02, 0.03), (0.12, -0.1, 0.03)], [0.014, 0.01, 0.005], 3, 5))
    d('pink', lambda q: q.blob(V(-0.142, -0.035, 0.115), (0.01,) * 3, seg=6, rings=4))
    p, d = aboard(FLOOR['k', 0], 'spuds', 'cream', -0.72, 0.0, 2.2, (0.26, 0.18), 0.256, lambda q: q.blob(V(0, 0, 0.1), (0.27, 0.19, 0.13), seg=16, rings=9), 0, at=(0.05, 0.0, 0.256))
    d('wood', lambda q: [q.blob(V(-0.32 + 0.03 * (k % 3), -0.12 + 0.07 * k, 0.045), (0.05, 0.04, 0.036), seg=8, rings=6) for k in range(4)])
    p, d = aboard(FLOOR['k', 1], 'leak', 'steel', 0.7, 0.0, 2.2, (0.28, 0.19), 0.256, lambda q: q.lathe([(0.2, 0.0), (0.25, 0.11), (0.26, 0.115), (0.235, 0.11), (0.19, 0.02)], seg=26), 0, at=(0.03, 0.02, 0.256))
    d('sea_map', lambda q: q.cyl(V(0, 0, 0.08), 0.225, 0.02, seg=24))
    K.duck(d, 0.42, at=(0.02, 0.0, 0.075), turn=20)


# ===================================================================== the pond and its banks =====================================================================
def tufty():
    """Grass, reeds, water lilies, and the ripples round everything."""
    r = random.Random(11)
    for (x0, x1, y0, y1), p in GROUND.items():
        q, w, fl = Shape(), Shape(), [Shape(), Shape(), Shape()]
        pts = [v.co.copy() for v in p.data.vertices if v.co.z > GZ - 0.02]
        inside_ = lambda x, y: x0 + 0.1 < x < x1 - 0.1 and y0 + 0.1 < y < y1 - 0.1  # noqa: E731, B023
        spots = []
        for _ in range(140):
            x, y = r.uniform(max(x0, -GX) + 0.08, min(x1, GX) - 0.08), r.uniform(max(y0, -GY) + 0.08, min(y1, GY) - 0.08)
            if abs(x) < PX - 0.3 and -GY - 1 < y < PY + 0.1 or any((V(x, y, 0) - V(a, b, 0)).length < 0.24 for a, b in KEEP) or brink(x, -1, WL, GZ) - 0.12 < y < brink(x, 1, WL, GZ) + 0.12 and x < -2:
                continue
            spots.append(V(x, y, GZ))
        K.tufts(q, spots[:44], r, h=(0.06, 0.13), blades=4, w=0.014)
        for c in spots[44:60]:
            m = r.randrange(3)
            w.tube([c, c + Z * 0.07], [0.005, 0.004], seg=4)
            fl[m].blob(c + Z * 0.08, (0.022, 0.022, 0.014), seg=6, rings=4)
        deco(p, 'grass_b', q)
        if w.bm.faces:
            deco(p, 'leaf_c', w)
        for m, f in zip(('white', 'yellow', 'bloom'), fl):
            if f.bm.faces:
                deco(p, m, f)
            else:
                f.bm.free()
        q = Shape()                               # the turf hangs over its edges
        for c in pts[::1]:
            if abs(c.x) > GX - 0.03 or c.y > GY - 0.03 or c.y < -GY + 0.03:
                n = V(1 if c.x > GX - 0.03 else -1 if c.x < -GX + 0.03 else 0, 1 if c.y > GY - 0.03 else -1 if c.y < -GY + 0.03 else 0, 0)
                t = V(-n.y, n.x, 0)
                for k in range(2):
                    o = c + t * r.uniform(-0.2, 0.2)
                    if abs(o.x) > GX + 0.02 or abs(o.y) > GY + 0.02 or not (max(x0, -GX) + 0.03 < o.x < min(x1, GX) - 0.03 or abs(n.x) > 0.5) or not (max(y0, -GY) + 0.03 < o.y < min(y1, GY) - 0.03 or abs(n.y) > 0.5):
                        continue
                    a = r.uniform(0.06, 0.13)
                    q.bm.faces.new([q.bm.verts.new(v) for v in (o - t * 0.03 + n * 0.006 - Z * 0.02, o + t * 0.03 + n * 0.006 - Z * 0.02, o + n * 0.02 - Z * (a + 0.02))])
        if q.bm.faces:
            deco(p, 'grass_b', q)
        else:
            q.bm.free()
    # reeds where the bank meets the water
    for x, y in ((-3.05, -3.35), (-3.12, -1.95), (3.32, -3.36), (3.25, -1.05), (-2.2, 2.0), (-0.75, 2.02), (1.75, 2.0), (2.62, 1.98)):
        try:
            p = ground(x + (0.12 if x > 0 else -0.12) * (abs(x) > 2.9), y + (0.08 if y > 1 else 0))
        except ValueError:
            continue
        q, c = Shape(), Shape()
        for k in range(8):
            o = V(x + r.uniform(-0.05, 0.05), y + r.uniform(-0.09, 0.09) + (0.06 if y > 1 else 0), GZ - 0.05)
            h, a = r.uniform(0.35, 0.75), r.uniform(-0.12, 0.12)
            q.tube([o, o + V(a * 0.4, 0, h * 0.6), o + V(a, 0.02, h)], [0.012, 0.01, 0.003], seg=4)
            if k % 3 == 0:
                q.tube([o, o + V(a * 0.5, 0, h + 0.12)], [0.008, 0.005], seg=4)
                c.cyl(o + V(a * 0.5, 0, h + 0.05), 0.025, 0.14, seg=8)
        deco(p, 'reed', q)
        deco(p, 'cigar', c)
    # the water: foam round the hull, ripples and lily pads
    for (x0, x1, y0, y1), p in WATER.items():
        s = -1 if y0 < -1 else 1
        q = Shape()
        L = [V(x, brink(x, s, WB, WL) + s * 0.05, WL + 0.004) for x in K.span(max(x0, -PX) + 0.03, min(x1, PX) - 0.03, 24)]
        rope(q, L, [0.02 + 0.01 * math.sin(k * 2.1) for k in range(25)], 5)
        deco(p, 'foam', q)
        q = Shape()
        for _ in range(16 if s < 0 else 5):
            x, y = r.uniform(x0 + 0.3, x1 - 0.3), r.uniform(-3.35, -1.5) if s < 0 else r.uniform(1.45, 1.75)
            k = r.uniform(0.6, 1.2)
            if any((V(x, y, 0) - V(a, b, 0)).length < 0.22 for a, b in KEEP) or s > 0 and y < brink(x, 1, 2.6, 3.2) + 0.1:
                continue
            c = [V(x + u * 0.2 * k, y + 0.012 * math.cos(u * 3), WL + 0.003) for u in (-1, -0.5, 0, 0.5, 1)]
            R.quad(q, [c[0]] + [v + Y * 0.012 for v in c[1:4]] + [c[4]] + [v - Y * 0.01 for v in reversed(c[1:4])], Z)
        if q.bm.faces:
            decal(deco(p, 'pond_b', q))
        else:
            q.bm.free()
        lp, bw = Shape(), Shape()
        for x, y, k in LILIES:
            if x0 < x - k and x + k < x1 and (y < 0) == (s < 0):
                a0 = r.uniform(0, 6)
                lp.prism([V(x, y, WL + 0.004)] + [V(x + k * math.cos(a0 + a), y + k * math.sin(a0 + a), WL + 0.004) for a in K.span(0.3, 6.0, 14)], Z * 0.014)
                if k > 0.15:
                    bw.lathe([(0.02, 0), (0.055, 0.035), (0.03, 0.03)], center=V(x + 0.05, y, WL + 0.018), seg=8).blob(V(x + 0.05, y, WL + 0.05), (0.022, 0.022, 0.03), seg=7, rings=5)
        for m, f in (('lily', lp), ('bloom', bw)):
            if f.bm.faces:
                deco(p, m, f)
            else:
                f.bm.free()
        if s < 0:                                 # a wavy light line along the cut
            q = Shape()
            K.sheet(q, [[V(x, -GY - 0.006, WL + 0.01), V(x, -GY - 0.006, WL - 0.035 - 0.02 * math.sin(x * 6.3))] for x in K.span(x0 + 0.014, x1 - 0.014, 24)], 0.01)
            deco(p, 'foam', q)
    # the bed: pebbles, weed and roots
    for (x0, x1, y0, y1), p in MUD.items():
        q, w, g = Shape(), Shape(), Shape()
        for k in range(26):
            x, y, a = r.uniform(x0 + 0.1, x1 - 0.1), r.uniform(y0 + 0.15, y1 - 0.15), r.uniform(0.02, 0.055)
            (q if k % 2 else g).blob(V(x, y, BED), (a, a * 0.8, a * 0.55), seg=7, rings=5)
        for k in range(9 if y0 < -3 else 5):
            x, y = r.uniform(x0 + 0.1, x1 - 0.1), (r.uniform(-3.25, -3.0) if k < 4 else r.uniform(-1.9, -1.2)) if y0 < -3 else r.uniform(-0.8, 1.9)
            if any((V(x, y, 0) - V(a, b, 0)).length < 0.3 for a, b in KEEP):
                continue
            for j in range(3):
                h, a = r.uniform(0.2, 0.62 if y0 < -3 else 0.35), r.uniform(-0.1, 0.1)
                o = V(x + 0.05 * j, y, BED - 0.01)
                tb(w, [o, o + V(a, 0, h * 0.35), o + V(-a * 0.6, 0.03, h * 0.7), o + V(a * 0.8, 0, h)], [0.02, 0.024, 0.02, 0.005], 3, 5)
        deco(p, 'rock', q)
        deco(p, 'rock_b', g)
        if w.bm.faces:
            deco(p, 'weed', w)
        else:
            w.bm.free()


KEEP = []                                                 # where screws are: nothing grows there
LILIES = ((-1.62, -3.12, 0.2), (-1.35, -2.75, 0.12), (-1.95, -2.15, 0.17), (0.0, -1.62, 0.14), (0.35, -1.75, 0.2), (0.95, -1.55, 0.11), (2.1, -3.25, 0.17), (2.45, -3.05, 0.12), (3.0, -2.95, 0.2), (2.75, -1.45, 0.15), (-2.35, 1.35, 0.16), (-2.05, 1.6, 0.1), (2.2, 1.7, 0.12), (0.4, 1.68, 0.11))
FREE_G.update({(-GX, -PX + 0.7, -GY, -0.6): ((-3.62, -2.02, 0),), (-GX, -PX + 0.7, -0.6, PY - 0.35): ((-3.55, 1.35, 0),),
               (-GX, -1.6, PY - 0.35 + E, GY): ((-1.85, 2.45, 0), (-3.1, 3.3, 0.1)), (-1.6, 1.6, PY - 0.35 + E, GY): ((-0.85, 3.2, 0), (1.05, 3.32, 0.1)), (1.6, GX, PY - 0.35 + E, GY): ((1.82, 3.25, 0), (4.4, 3.2, 0.1)),
               (PX - 0.7, GX, -GY, -0.75): ((3.42, -1.45, 0), (4.5, -3.3, 0.1)), (PX - 0.7, GX, -0.75, PY - 0.35): ((3.6, 1.45, 0),)})
FREE_W.update({(-1, 0): ((-1.42, -2.1, 0.1),), (-1, 1): ((0.95, -2.05, 0.1),), (-1, 2): ((1.45, -1.85, 0.1),),
               (1, 0): ((-2.85, 1.3, 0), (-1.55, 1.55, 0.1)), (1, 1): ((-0.5, 1.52, 0), (0.0, 1.62, 0.1)), (1, 2): ((2.6, 1.45, 0),)})
for _g in (FREE_G, FREE_W):
    for _v in _g.values():
        KEEP += [(a, b) for a, b, _ in _v]


# ===================================================================== the village plays the ocean =====================================================================
def cap(d, m):
    d(m, lambda q: q.lathe([(0.09, 0.665), (0.092, 0.7), (0.08, 0.742), (0.02, 0.744)], seg=14).blob(V(0, -0.095, 0.675), (0.06, 0.05, 0.01), seg=10, rings=5))


def front():
    # ----- the sign, and the painter who has just changed it
    p, d = stand('sign', 'white', -4.08, -2.98, (0.54, 0.17), 1.42, lambda q: boxes(q, (-0.6, 0.6, -0.03, 0.03, 0.56, 1.36), bev=0.012), -10, at=(-0.42, 0.0, 1.42))
    d('wood_b', lambda q: [K.sb(q, x - 0.045, x + 0.045, -0.02, 0.06, 0, 1.4, 0.01) for x in (-0.42, 0.42)] and K.sb(q, -0.66, 0.66, -0.07, 0.07, 1.36, 1.41, 0.012))
    g = lambda o, t=0.0: ((0, -0.031, o), t)  # noqa: E731
    d.w = lambda m, s_, o, h, **k: txt(d, m, s_, o, -Y, h, 0.012, **k)
    d.w('dark', 'VIJVER', (0, -0.031, 1.19), 0.2)
    d('red', lambda q: K.bar(q, V(-0.52, -0.05, 1.13), V(0.52, -0.05, 1.25), 0.035, 0.012, side=Y))
    d.w('blue', 'OCEAAN', (0.0, -0.031, 0.87), 0.18, fat=0.008)
    d('blue', lambda q: tb(q, [(-0.5 + 0.1 * k, -0.034, 0.655 + 0.025 * (-1) ** k) for k in range(11)], 0.014, 3, 5) and [q.tube([V(x, -0.036, 0.77), V(x, -0.036, 0.77 - h)], [0.012, 0.009], seg=5) for x, h in ((-0.2, 0.07), (0.17, 0.1), (0.44, 0.06))])

    def paints(d):
        cap(d, 'red')
        d('wood', lambda q: q.cyl(V(0.1, -0.36, 0.62), 0.01, 0.22, axis=V(0, -1, 0.5), seg=6))
        d('blue', lambda q: q.blob(V(0.1, -0.47, 0.675), (0.025, 0.05, 0.03), seg=8, rings=5).cyl(V(-0.16, -0.12, 0.34), 0.065, 0.1, seg=12))
        d('steel', lambda q: K.torus(q, V(-0.16, -0.12, 0.39), 0.066, 0.008, seg=12))
    man('painter', 'white', 'denim', -3.3, -3.02, -78, 0.7, 'ginger', 'short', ((-0.15, -0.1, 0.42), (0.11, -0.28, 0.55)), paints)
    # ----- the jetty: somebody salts the pond
    p, d = afloat('jetty', 'wood', -2.68, -2.62, (0.5, 0.3), 0.17, lambda q: [K.sb(q, -0.52 + 0.131 * k, -0.4 + 0.131 * k, -0.31, 0.31, 0.12, 0.17, 0.006) for k in range(8)] and [K.sb(q, -0.5, 0.5, y - 0.03, y + 0.03, 0.02, 0.12) for y in (-0.22, 0.22)], 0, at=(-0.02, -0.17, 0.17))
    d('wood_b', lambda q: [q.cyl(V(x, y, 0.14), 0.045, 0.32, seg=9) for x in (-0.48, 0.48) for y in (-0.33, 0.33)])
    J, JZ = p, WL + GAP + 0.17

    def salts(d):
        cap(d, 'plum')
        d('paper', lambda q: q.blob(V(0.0, -0.3, 0.43), (0.15, 0.2, 0.12), seg=14, rings=8))
        d('white', lambda q: tb(q, [(0.0, -0.47, 0.42), (0.0, -0.53, 0.3), (0.0, -0.55, 0.05)], [0.05, 0.035, 0.05], 4, 7) and q.blob(V(0, -0.55, -0.15), (0.16, 0.13, 0.03), seg=12, rings=5))
        d('white', lambda q: [q.box(V(e * 0.14 - 0.02, -0.41, 0.385), V(e * 0.14 + 0.02, -0.19, 0.475), 0.004) for e in (-1, 1)])
        for e in (-1, 1):
            txt(d, 'blue', 'ZOUT', (e * 0.161, -0.3, 0.43), X * e, 0.056, sp=1.0)
    man('salter', 'teal', 'denim', 0, 0, 62, 0.74, 'grey', 'short', ((-0.13, -0.26, 0.38), (0.13, -0.26, 0.38)), salts, host=J, c=V(-2.42, -2.58, JZ + GAP))
    p, d = on(J, 'saltbags', 'paper', V(-2.98, -2.6, JZ + GAP), (0.18, 0.2), 0.42, lambda q: [q.blob(V(x, y, z), (0.17, 0.12, 0.085), seg=12, rings=7) for x, y, z in ((0, -0.11, 0.08), (0, 0.12, 0.08), (0.01, 0.0, 0.22), (-0.02, 0.01, 0.35))], 8, at=(-0.02, 0.0, 0.43))
    txt(d, 'blue', 'ZOUT', (0, -0.225, 0.09), -Y, 0.075, 0.012)
    txt(d, 'blue', 'ZOUT', (0.01, -0.118, 0.23), -Y, 0.075, 0.012)
    # ----- the whale: cardboard, a stick, and a swimmer who blows the bubbles
    L = [(-0.62, 0.3), (-0.56, 0.52), (-0.36, 0.66), (-0.08, 0.68), (0.2, 0.55), (0.42, 0.42), (0.56, 0.52), (0.6, 0.74), (0.5, 0.86), (0.66, 0.84), (0.74, 0.92), (0.82, 0.82), (0.92, 0.8), (0.8, 0.7), (0.74, 0.5), (0.62, 0.3), (0.36, 0.17), (-0.1, 0.1), (-0.45, 0.14)]
    P, _ = K.flowing([V(x, 0, z) for x, z in L + L[:1]], 1, 2)
    p, d = afloat('whale', 'card', -0.42, -2.92, (0.5, 0.17), 0.74, lambda q: q.prism([v + Y * 0.02 for v in P[:-1]], Y * 0.025), -6, at=(-0.2, 0.03, 0.74))
    d('whale', lambda q: q.prism([V(0.12 + (v.x - 0.12) * 0.965, 0.0, 0.46 + (v.z - 0.46) * 0.955) for v in P[:-1]], Y * 0.021))
    d('white', lambda q: q.prism([V(x, -0.008, z) for x, z in ((-0.58, 0.29), (-0.2, 0.27), (0.25, 0.3), (0.5, 0.32), (0.34, 0.2), (-0.1, 0.13), (-0.42, 0.165))], Y * 0.01).cyl(V(-0.33, -0.008, 0.47), 0.06, 0.012, axis=Y, seg=16))
    d('black', lambda q: q.cyl(V(-0.34, -0.016, 0.47), 0.03, 0.012, axis=Y, seg=12) and tb(q, [(-0.56, -0.006, 0.33), (-0.36, -0.006, 0.3), (-0.2, -0.006, 0.35)], 0.011, 3, 5))
    d('pond_b', lambda q: [tb(q, [(-0.1, 0.03, 0.68), (-0.1 + e * 0.05, 0.03, 0.88), (-0.1 + e * 0.17, 0.03, 0.9), (-0.1 + e * 0.2, 0.03, 0.8)], [0.03, 0.028, 0.026, 0.034], 3, 6) for e in (-1, 1)])
    d('wood', lambda q: K.sb(q, 0.1, 0.14, 0.045, 0.075, -0.02, 0.6))
    d('skin', lambda q: q.blob(V(0.3, 0.19, 0.17), (0.08, 0.08, 0.088), seg=12, rings=8).tube([V(0.26, 0.17, 0.03), V(0.2, 0.1, 0.12), V(0.13, 0.08, 0.2)], [0.03, 0.028, 0.03], seg=6))
    d('red', lambda q: q.blob(V(0.3, 0.2, 0.2), (0.086, 0.086, 0.078), seg=12, rings=7))
    d('foam', lambda q: K.torus(q, V(0.3, 0.19, 0.012), 0.13, 0.02, seg=16) and rope(q, [V(-0.5 + 0.1 * k, 0.03, 0.012) for k in range(12)], [0.022 + 0.012 * (k % 2) for k in range(12)], 5))
    # ----- two of them make waves with a sheet
    A, C = V(1.62, -2.72, WL + GAP), V(2.78, -2.2, WL + GAP)
    for i, (c, coat, hair, t) in enumerate(((A, 'yellow', 'black', 66), (C, 'pink', 'blond', -114))):
        g_ = at_(c, t)
        p, d = on(R.host_at(WATER, c.x, c.y), 'waver', 'rubber', c, (0.22, 0.2), 0.8, lambda q: K.torus(q, V(0, 0, 0.07), 0.2, 0.075, seg=20, ring=8), t, at=(0, 0.02, 0.68))
        H = K.human(B, p, g_ @ Matrix.Translation(V(0, 0.02, 0.2)), coat, legs=None, hair=hair, style=('short', 'bun')[i], arms=((-0.2, -0.22, 0.3 + 0.1 * i), (0.2, -0.22, 0.42 - 0.1 * i)))
        if i == 0:
            n = 16
            ex = (C - A).normalized()
            ey = V(-ex.y, ex.x, 0)
            Q = [[A + ex * (0.2 + 0.83 * k / n * (C - A).length * 0.92) + ey * (v * (0.22 + 0.06 * math.sin(k)) ) + Z * (0.42 + 0.12 * math.sin(k * 1.15 + v * 0.5) - 0.02 * abs(v)) for v in (-1, -0.33, 0.33, 1)] for k in range(n + 1)]
            q = Shape()
            K.sheet(q, Q, 0.014)
            deco(p, 'sea_map', q)
            q = Shape()
            for v in (0, 3):
                rope(q, [r_[v] + Z * 0.008 for r_ in Q], [0.022] * (n + 1), 5)
            deco(p, 'white', q)
            for k, v, m in ((4, 1, 'orange'), (9, 2, 'yellow'), (13, 1, 'red')):     # with fish sewn on
                c2 = Q[k][v] + Z * 0.02
                deco(p, m, Shape().blob(c2, (0.07, 0.04, 0.012), seg=10, rings=5).prism([c2 + ex * 0.05, c2 + ex * 0.12 + ey * 0.04, c2 + ex * 0.12 - ey * 0.04], Z * 0.01))
        deco(p, 'orange', into(Shape(), lambda q: q.cyl(V(-0.15, 0.02, 0.36), 0.05, 0.1, axis=V(1, 0, 0.6), seg=9), g_))
    # ----- the ducks would like to get past, for a week now
    p, d = afloat('duck', 'hen', 0.42, -3.2, (0.17, 0.2), 0.36, lambda q: q.cyl(V(0, 0, 0.02), 0.02, 0.02, seg=5), 78, at=(0, 0.1, 0.27))
    real_duck(d, 'hen', 0.82, sit=True)
    d('foam', lambda q: K.torus(q, V(0, 0.03, 0.006), 0.17, 0.016, seg=16))
    p, d = afloat('ducklings', 'duck', 0.98, -3.18, (0.28, 0.17), 0.24, lambda q: [into(q, lambda s_: K.blend(s_, [(V(0, 0.02, 0.055), (0.05, 0.075, 0.05)), (V(0, -0.045, 0.125), (0.042, 0.044, 0.042))], 0.022), at_(V(x, y, 0), 96)) for x, y in ((-0.26, 0.02), (-0.02, -0.03), (0.22, 0.03))], 0, at=(-0.02, 0.1, 0.24))
    d('beak', lambda q: [into(q, lambda s_: s_.blob(V(0, -0.095, 0.12), (0.022, 0.026, 0.009), seg=7, rings=4), at_(V(x, y, 0), 96)) for x, y in ((-0.26, 0.02), (-0.02, -0.03), (0.22, 0.03))])
    d('black', lambda q: [into(q, lambda s_: [s_.blob(V(e * 0.03, -0.075, 0.14), (0.007,) * 3, seg=6, rings=4) for e in (-1, 1)], at_(V(x, y, 0), 96)) for x, y in ((-0.26, 0.02), (-0.02, -0.03), (0.22, 0.03))])
    d('wood', lambda q: q.cyl(V(-0.02, 0.1, 0.2), 0.012, 0.42, seg=6))
    d('red', lambda q: q.prism([V(-0.02 + 0.13 * math.cos(a), 0.085, 0.42 + 0.115 * math.sin(a)) for a in (PI / 2, PI / 2 + 2 * PI / 3, PI / 2 + 4 * PI / 3)], Y * 0.02))
    d('white', lambda q: q.prism([V(-0.02 + 0.085 * math.cos(a), 0.078, 0.418 + 0.075 * math.sin(a)) for a in (PI / 2, PI / 2 + 2 * PI / 3, PI / 2 + 4 * PI / 3)], Y * 0.01))
    # a frog does the traffic
    p, d = pet('constable', 'frog', V(-1.68, -3.1, WL + GAP + 0.016), -8, 0.86, WATER[WK(-1.68, -3.1)], arms=((-0.17, -0.1, 0.24), (0.2, -0.06, 0.47)))
    d('navy', lambda q: q.lathe([(0.1, 0.3), (0.125, 0.26), (0.115, 0.17), (0.12, 0.16)], seg=14))
    d('white', lambda q: q.cyl(V(0.2, -0.08, 0.5), 0.012, 0.2, seg=6) and [q.blob(V(s_ * 0.17 + 0.015, -0.1 + 0.02 * s_, 0.36 + 0.1 * s_), (0.04,) * 3, seg=8, rings=5) for s_ in ()])
    d('red', lambda q: q.cyl(V(0.2, -0.085, 0.66), 0.11, 0.022, axis=Y, seg=20))
    d('white', lambda q: K.sb(q, 0.13, 0.27, -0.102, -0.094, 0.64, 0.68))


def WK(x, y):
    return next(k for k in WATER if k[0] <= x <= k[1] and k[2] <= y <= k[3])


def real_duck(d, kind='drake', k=1.0, at=(0, 0, 0), turn=0.0, sit=False):
    """A living duck looking to -y, 0.5 high on its feet for k = 1 (as in duckfactory.py)."""
    M = at_(at, turn, k)
    dz = -0.11 if sit else 0.0
    I = lambda fn: (lambda q: into(q, fn, M))  # noqa: E731
    m, h = ('grey', 'drake') if kind == 'drake' else ('feather', 'feather')

    def shape(v):
        u = max(0.0, v.y)
        return V(v.x * (1 - 0.6 * u * u), v.y * (1 + 0.22 * u * u), v.z * (1 - 0.35 * u) + 0.4 * u * u)
    d(m, I(lambda s_: s_.blob(V(0, 0.05, 0.2 + dz), (0.115, 0.2, 0.1), seg=15, rings=9, shape=shape)))
    d(h, I(lambda s_: s_.tube([V(0, -0.1, 0.24 + dz), V(0, -0.125, 0.33 + dz), V(0, -0.13, 0.4 + dz)], [0.062, 0.043, 0.05], seg=10).blob(V(0, -0.142, 0.422 + dz), (0.063, 0.076, 0.062), seg=12, rings=8)))
    d('beak', I(lambda s_: s_.blob(V(0, -0.235, 0.406 + dz), (0.031, 0.058, 0.014), seg=9, rings=5)))
    d('black', I(lambda s_: [s_.blob(V(e * 0.05, -0.18, 0.438 + dz), (0.009, 0.011, 0.012), seg=6, rings=4) for e in (-1, 1)]))
    d('bark', I(lambda s_: [s_.blob(V(e * 0.105, 0.085, 0.215 + dz), (0.026, 0.13, 0.058), seg=9, rings=6) for e in (-1, 1)]))


def cow_look(q):
    K.blend(q, [(V(0, 0.1, 0.5), (0.19, 0.34, 0.2)), (V(0, 0.36, 0.52), (0.16, 0.12, 0.17)), (V(0, -0.24, 0.54), (0.14, 0.13, 0.16)), (V(0, -0.38, 0.62), (0.08, 0.13, 0.09)), (V(0, -0.52, 0.66), (0.085, 0.085, 0.085)), (V(0, -0.61, 0.6), (0.065, 0.07, 0.055))], 0.05)
    for x in (-0.11, 0.11):
        for y in (-0.2, 0.36):
            q.tube([V(x, y, 0.42), V(x, y + 0.01, 0.2), V(x, y, 0.0)], [0.06, 0.038, 0.042], seg=8)
    for e in (-1, 1):
        q.blob(V(e * 0.12, -0.47, 0.71), (0.06, 0.02, 0.03), seg=8, rings=5)


def right():
    # ----- the director, with a script and a megaphone
    c = V(4.08, -2.86, GZ + GAP)
    p, d = stand('director', 'wood_b', 4.08, -2.86, (0.24, 0.22), 0.86, lambda q: [K.bar(q, V(e * 0.2, -0.15 * f, 0.0), V(e * 0.2, 0.15 * f, 0.33), 0.03, 0.03, side=X) for e in (-1, 1) for f in (-1, 1)] and [K.sb(q, e * 0.2 - 0.016, e * 0.2 + 0.016, 0.12, 0.155, 0.3, 0.75) for e in (-1, 1)] and [K.sb(q, e * 0.21 - 0.025, e * 0.21 + 0.025, -0.16, 0.16, 0.48, 0.505) for e in (-1, 1)], -58, at=(0, 0.02, 0.86))
    d('awn', lambda q: q.box(V(-0.2, -0.16, 0.315), V(0.2, 0.16, 0.335), 0.004).box(V(-0.22, 0.125, 0.56), V(0.22, 0.15, 0.74), 0.006))
    g_ = at_(c, -58)
    words(p, 'white', 'REGIE', g_ @ V(0, 0.151, 0.65), g_.to_3x3() @ Y, 0.105)
    H = K.human(B, p, g_ @ Matrix.Translation(V(0, 0.02, 0.38)), 'plum', trousers='dark', hair=None, arms=((-0.09, -0.21, 0.36), (0.16, -0.18, 0.12)))
    hh = lambda m, fn: deco(p, m, into(Shape(), fn, H))  # noqa: E731
    hh('plum', lambda q: q.lathe([(0.084, 0.425), (0.115, 0.455), (0.09, 0.485), (0.02, 0.49)], seg=14).cyl(V(0, 0, 0.5), 0.008, 0.02, seg=5))
    hh('grey', lambda q: q.blob(V(0, 0.03, 0.4), (0.086, 0.07, 0.05), seg=10, rings=6).blob(V(0, -0.07, 0.345), (0.03, 0.02, 0.04), seg=8, rings=5))
    hh('orange', lambda q: q.cyl(V(-0.02, -0.21, 0.375), 0.03, 0.24, axis=V(0, -1, 0.05), r2=0.1, seg=14))
    hh('red', lambda q: K.torus(q, V(0, -0.01, 0.27), 0.07, 0.022, seg=14))
    hh('paper', lambda q: q.box(V(0.1, -0.29, 0.125), V(0.24, -0.1, 0.14), 0.0))
    # ----- the scenery: Africa, 2.40 m wide
    p, d = stand('palm', 'card', 3.62, -2.12, (0.24, 0.17), 1.72, lambda q: q.prism([V(-0.09, 0, 0.05), V(0.1, 0, 0.05), V(0.05, 0, 0.7), V(0.1, 0, 1.4), V(0.0, 0, 1.42), V(-0.05, 0, 0.7)], Y * 0.03).box(V(-0.24, -0.1, 0), V(0.24, 0.14, 0.05), 0.01), -24, at=(0.02, 0.06, 1.72))
    d('green', lambda q: [q.prism([V(0.04, 0.005, 1.42) + V(math.cos(a), 0, math.sin(a)) * u + V(-math.sin(a), 0, math.cos(a)) * w - V(0, 0, 0.5 * u * u) for u, w in ((0, -0.03), (0.2, -0.08), (0.42, -0.05), (0.6, 0.0), (0.42, 0.07), (0.2, 0.08), (0, 0.03))], Y * 0.02) for a in (0.2, 0.9, 1.57, 2.25, 2.95)])
    d('bark', lambda q: [K.sb(q, -0.06, 0.07, -0.004, 0.0, 0.25 + 0.2 * k, 0.28 + 0.2 * k) for k in range(6)])
    d('wood_b', lambda q: [q.blob(V(x, -0.01, 1.36), (0.05, 0.025, 0.055), seg=9, rings=6) for x in (-0.04, 0.1)])
    d('wood', lambda q: K.bar(q, V(0.0, 0.03, 1.0), V(0.0, 0.13, 0.05), 0.03, 0.03, side=X))
    d('yellow', lambda q: K.sb(q, -0.36, 0.36, -0.03, -0.005, 0.32, 0.55, 0.008))
    txt(d, 'black', 'AFRIKA', (0, -0.031, 0.435), -Y, 0.145, 0.012)
    # ----- the cow, who thought the propeller was a new kind of brush
    p, d = stand('cow', 'white', 4.12, -1.4, (0.2, 0.42), 0.74, cow_look, 176, at=(0, 0.08, 0.72))
    d('black', lambda q: [q.blob(V(*c_), r_, seg=10, rings=7) for c_, r_ in (((0.13, 0.2, 0.55), (0.08, 0.14, 0.13)), ((-0.14, 0.02, 0.5), (0.07, 0.13, 0.12)), ((0.02, 0.42, 0.6), (0.12, 0.08, 0.09)), ((0.1, -0.22, 0.6), (0.06, 0.08, 0.08)), ((0.05, -0.5, 0.69), (0.045, 0.06, 0.06)))] and [q.blob(V(e * 0.076, -0.555, 0.69), (0.013,) * 3, seg=6, rings=4) for e in (-1, 1)])
    d('pink', lambda q: q.blob(V(0, -0.645, 0.59), (0.062, 0.045, 0.045), seg=10, rings=6).blob(V(0, 0.2, 0.31), (0.09, 0.1, 0.05), seg=10, rings=6).blob(V(0.02, -0.69, 0.55), (0.025, 0.04, 0.012), seg=7, rings=4))
    d('gold', lambda q: [q.tube([V(e * 0.06, -0.49, 0.74), V(e * 0.1, -0.5, 0.79), V(e * 0.09, -0.52, 0.84)], [0.018, 0.014, 0.005], seg=6) for e in (-1, 1)] and K.sb(q, 0.13, 0.19, -0.475, -0.465, 0.66, 0.73))
    d('white', lambda q: tb(q, [(0, 0.47, 0.6), (0.03, 0.55, 0.5), (0.02, 0.56, 0.3)], [0.02, 0.014, 0.012], 3, 5))
    # ----- the hairdresser has never had such a dryer
    c = V(4.12, 1.32, GZ + GAP)
    p, d = stand('drying', 'chrome', 4.12, 1.32, (0.2, 0.2), 0.86, lambda q: q.cyl(V(0, 0, 0.03), 0.16, 0.05, seg=18).cyl(V(0, 0, 0.17), 0.04, 0.26, seg=10), 8, at=(0, 0.03, 0.8))
    d('red', lambda q: q.box(V(-0.16, -0.15, 0.28), V(0.16, 0.17, 0.36), 0.03).box(V(-0.15, 0.13, 0.34), V(0.15, 0.18, 0.62), 0.025))
    H = K.human(B, p, at_(c, 8) @ Matrix.Translation(V(0, 0.0, 0.38)), 'teal', trousers='teal', hair=None, arms=((-0.13, -0.18, 0.08), (0.13, -0.18, 0.08)))
    hh = lambda m, fn: deco(p, m, into(Shape(), fn, H))  # noqa: E731
    hh('ginger', lambda q: q.blob(V(0, 0.02, 0.425), (0.085, 0.075, 0.068), seg=12, rings=7) and [tb(q, [(0.02 * j, 0.03, 0.4 + 0.02 * abs(j)), (0.03 * j, 0.18, 0.46 + 0.025 * (j % 2)), (0.045 * j, 0.33, 0.43 + 0.05 * (j % 2)), (0.05 * j, 0.46, 0.5)], [0.035, 0.034, 0.028, 0.006], 3, 6) for j in (-3, -2, -1, 0, 1, 2, 3)])
    d('orange', lambda q: K.torus(q, V(0, 0.0, 0.62), 0.09, 0.02, seg=12))


def left():
    def helps(d):
        d('white', lambda q: q.lathe([(0.088, 0.67), (0.095, 0.742), (0.02, 0.744)], seg=14))
        d('red', lambda q: K.sb(q, -0.035, 0.035, -0.105, -0.09, 0.7, 0.72) and K.sb(q, -0.01, 0.01, -0.105, -0.09, 0.678, 0.742))
        d('pale', lambda q: q.box(V(-0.17, -0.31, 0.5), V(0.17, -0.29, 0.62), 0.008))
    man('nurse', 'sea_map', 'white', -4.35, -2.12, 168, 0.72, 'black', 'bun', ((-0.16, -0.26, 0.56), (0.16, -0.26, 0.56)), helps)

    def snaps(d):
        d('awn_b', lambda q: q.lathe([(0.15, 0.68), (0.152, 0.69), (0.09, 0.7), (0.085, 0.742), (0.02, 0.744)], seg=16))
        d('red', lambda q: [q.blob(V(math.cos(a) * 0.118, -0.0 + math.sin(a) * 0.105, z), (0.02, 0.02, 0.016), seg=6, rings=4) for a, z in ((-1.2, 0.36), (-2.0, 0.3), (-0.5, 0.28), (-2.7, 0.4), (-1.6, 0.44), (0.6, 0.35), (2.2, 0.32))])
        d('black', lambda q: q.box(V(-0.075, -0.24, 0.56), V(0.075, -0.17, 0.665), 0.01).cyl(V(0, -0.27, 0.61), 0.036, 0.07, axis=Y, seg=12))
    man('tourist', 'yellow', 'denim', -4.2, 1.2, -4, 0.74, 'hair', 'short', ((-0.1, -0.2, 0.58), (0.1, -0.2, 0.58)), snaps)
    # a snail has been under way on the hull since Tuesday
    p, d = aboard(HULL['bow', -1], 'snail', 'snail', -3.72, 0.34, tube_at(-3.72, -16).z, (0.18, 0.2), 0.3, lambda q: q.cyl(V(0, 0, 0.01), 0.03, 0.02, seg=6), 60, at=(0, 0.055, 0.28))
    K.snail(d, 0.78, line='hull_b')


def back():
    T = 180
    # ----- the herring cart: 'they have to smell it'
    c = (0.12, 2.86)
    p, d = stand('cart', 'cart', *c, (0.66, 0.3), 0.6, lambda q: boxes(q, (-0.66, 0.66, -0.3, 0.3, 0.16, 0.56), (-0.7, 0.7, -0.35, 0.35, 0.55, 0.6), bev=0.02), T, at=(0.5, -0.16, 0.6), more=(((-0.44, -0.3, 0.36), -Y, 0.0),))
    d('awn_b', lambda q: [K.sb(q, -0.66 + 0.24 * k, -0.6 + 0.24 * k, -0.306, -0.3, 0.17, 0.54) for k in range(6)] and [K.sb(q, -0.66 + 0.24 * k, -0.6 + 0.24 * k, 0.3, 0.306, 0.17, 0.54) for k in range(6)], True)
    d('dark', lambda q: [K.torus(q, V(e * 0.4, y, 0.16), 0.135, 0.024, axis=Y, seg=20) for e in (-1, 1) for y in (-0.33, 0.33)])
    d('wood', lambda q: [q.cyl(V(e * 0.4, y, 0.16), 0.012, 0.25, axis=V(math.cos(a), 0, math.sin(a)), seg=5) for e in (-1, 1) for y in (-0.33, 0.33) for a in (0.3, 1.35, 2.4)] and [q.cyl(V(e * 0.62, y, 0.95), 0.018, 0.75, seg=7) for e in (-1, 1) for y in (-0.26, 0.26)])
    d('steel', lambda q: K.sb(q, -0.5, 0.3, -0.3, -0.06, 0.6, 0.625, 0.006))
    d('stickle', lambda q: [q.blob(V(-0.42 + 0.115 * k, -0.18, 0.645), (0.036, 0.1, 0.022), seg=9, rings=6) for k in range(6)])
    d('white', lambda q: [q.blob(V(-0.44 + 0.1 * k, -0.27 + 0.02 * (k % 3), 0.64), (0.022, 0.018, 0.012), seg=5, rings=4) for k in range(7)])
    CART, CZ_ = p, GZ + GAP + 0.6
    stand_on_poles(CART, c, T)
    man('fishmonger', 'awn_b', 'dark', c[0] - 0.02, c[1] - 0.47, T, 0.8, 'blond', 'tails', ((-0.14, -0.27, 0.62), (0.16, -0.24, 0.66)), lambda d: d('stickle', lambda q: q.blob(V(0.02, -0.32, 0.68), (0.13, 0.035, 0.035), seg=10, rings=6)) or d('red', lambda q: K.torus(q, V(0, 0, 0.52), 0.07, 0.025, seg=12)))
    # ----- sea air: a pair of bellows and a bucket of seaweed

    def pumps(d):
        cap(d, 'green')
        d('wood_b', lambda q: q.prism([V(-0.02, -0.2, 0.4), V(0.14, -0.34, 0.4), V(0.1, -0.52, 0.42), V(-0.04, -0.62, 0.44), V(-0.18, -0.52, 0.42), V(-0.2, -0.34, 0.4)], Z * 0.03).prism([V(-0.02, -0.2, 0.62), V(0.14, -0.34, 0.6), V(0.1, -0.52, 0.52), V(-0.04, -0.62, 0.48), V(-0.18, -0.52, 0.52), V(-0.2, -0.34, 0.6)], Z * 0.03))
        d('red', lambda q: q.prism([V(-0.02, -0.24, 0.42), V(0.12, -0.34, 0.42), V(0.08, -0.5, 0.43), V(-0.04, -0.6, 0.45), V(-0.16, -0.5, 0.43), V(-0.18, -0.34, 0.42)], V(0, 0, 0.13)))
        d('brass', lambda q: q.cyl(V(-0.04, -0.68, 0.47), 0.03, 0.16, axis=-Y, r2=0.015, seg=9))
    man('bellows', 'orange', 'denim', 1.12, 2.62, 14, 0.74, 'black', 'short', ((-0.12, -0.2, 0.42), (0.1, -0.2, 0.62)), pumps)
    # ----- a gull on a fishing rod
    p2 = man('gullkid', 'red', 'denim', -1.08, 2.45, 6, 0.62, 'blond', 'short', ((-0.08, -0.24, 0.46), (0.08, -0.26, 0.56)), lambda d: cap(d, 'yellow') or d('wood_b', lambda q: q.tube([V(0.0, -0.2, 0.42), V(0.0, -0.55, 1.1), V(0.0, -1.25, 1.85)], [0.018, 0.014, 0.006], seg=6)) or d('paper', lambda q: q.cyl(V(0, -1.25, 1.7), 0.004, 0.3, seg=4))
              or d('gull', lambda q: K.blend(q, [(V(0, -1.23, 1.5), (0.06, 0.13, 0.055)), (V(0, -1.35, 1.54), (0.045, 0.05, 0.045))], 0.03)) or d('gull_b', lambda q: [q.prism([V(e * 0.05, -1.3, 1.52), V(e * 0.26, -1.26, 1.6), V(e * 0.5, -1.18, 1.5), V(e * 0.26, -1.16, 1.58), V(e * 0.05, -1.16, 1.52)], Z * 0.018) for e in (-1, 1)]) or d('beak', lambda q: q.cyl(V(0, -1.43, 1.53), 0.018, 0.08, axis=-Y, r2=0.004, seg=6)))
    # ----- the angler has a bite: a propeller
    c = V(2.36, 2.72, GZ + GAP)
    p, d = stand('hooked', 'wood', c.x, c.y, (0.2, 0.2), 0.84, lambda q: boxes(q, (-0.17, 0.17, -0.15, 0.17, 0.03, 0.3), bev=0.015), 38, at=(0, 0.02, 0.8))
    H = K.human(B, p, at_(c, 38) @ Matrix.Translation(V(0, 0.02, 0.31)), 'green', trousers='dark', hair='grey', lean=16, arms=((-0.08, -0.26, 0.2), (0.08, -0.26, 0.24)))
    hh = lambda m, fn: deco(p, m, into(Shape(), fn, H))  # noqa: E731
    hh('green', lambda q: q.lathe([(0.135, 0.44), (0.137, 0.45), (0.09, 0.46), (0.085, 0.5), (0.02, 0.505)], seg=14))
    g_ = at_(c, 38)
    tip, hub = g_ @ V(0.1, -0.95, 1.05), U @ V(4.06, 0.12, 4.12)
    q = Shape()
    tb(q, [g_ @ V(0.0, -0.18, 0.5), g_ @ V(0.03, -0.55, 0.88), tip], [0.02, 0.014, 0.007], 4, 6)
    deco(p, 'wood_b', q)
    deco(p, 'paper', Shape().cyl((tip + hub) / 2, 0.005, (tip - hub).length, axis=hub - tip, seg=4))
    d('steel', lambda q: q.lathe([(0.1, 0.0), (0.12, 0.2), (0.11, 0.2), (0.09, 0.03)], center=V(0.36, 0.02, 0), seg=14))
    # ----- the sound of the sea
    p, d = stand('gramophone', 'wood_b', 3.42, 2.72, (0.2, 0.2), 0.62, lambda q: boxes(q, (-0.2, 0.2, -0.2, 0.2, 0.3, 0.5), (-0.23, 0.23, -0.23, 0.23, 0.5, 0.53), (-0.23, 0.23, -0.23, 0.23, 0.27, 0.31), bev=0.012) and [K.sb(q, x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0, 0.3) for x in (-0.18, 0.18) for y in (-0.18, 0.18)], 22, at=(-0.12, -0.08, 0.545))
    d('black', lambda q: q.cyl(V(0.03, -0.02, 0.54), 0.15, 0.016, seg=22))
    d('brass', lambda q: tb(q, [(0.12, 0.14, 0.53), (0.12, 0.17, 0.72), (0.08, 0.08, 0.84), (0.04, -0.06, 0.86)], [0.022, 0.024, 0.035, 0.05], 4, 9) and K.turned(q, [(0.05, 0.0), (0.075, 0.12), (0.13, 0.22), (0.24, 0.28), (0.25, 0.27), (0.14, 0.2), (0.08, 0.1), (0.03, 0.0)], V(0.04, -0.04, 0.86), axis=V(-0.15, -1, 0.12), seg=22))
    d('paper', lambda q: K.sb(q, -0.17, 0.17, -0.206, -0.2, 0.34, 0.46))
    d('paper', lambda q: K.sb(q, -0.17, 0.17, 0.2, 0.206, 0.34, 0.46))
    for n, o in ((-Y, (0, -0.207, 0.4)), (Y, (0, 0.207, 0.4))):
        txt(d, 'blue', 'GOLVEN', o, n, 0.07)
    # ----- the front row
    p, d = stand('bench', 'wood_b', -2.42, 3.02, (0.5, 0.2), 0.46, lambda q: [K.sb(q, -0.5, 0.5, y, y + 0.07, 0.27, 0.3, 0.006) for y in (-0.17, -0.08, 0.01)] and [K.sb(q, -0.5, 0.5, 0.1, 0.13, z, z + 0.07, 0.006) for z in (0.4, 0.5)], 4, at=(0.0, -0.08, 0.31))
    d('iron', lambda q: [K.sb(q, x - 0.02, x + 0.02, -0.16, 0.12, 0, 0.27) and K.sb(q, x - 0.02, x + 0.02, 0.09, 0.12, 0.2, 0.58) for x in (-0.42, 0.42)])
    for x, coat, hair in ((-0.27, 'pink', 'grey'), (0.27, 'plum', 'white')):
        H = K.human(B, p, at_(V(-2.42, 3.02, GZ + GAP), 4) @ Matrix.Translation(V(x, 0.0, 0.31)), coat, trousers='dark', hair=hair, style='bun', arms=((-0.08, -0.2, 0.16), (0.1, -0.2, 0.12)))
        deco(p, 'yellow' if x < 0 else 'teal', into(Shape(), lambda q: q.cyl(V(0.0, -0.25, 0.17 if x > 0 else 0.13), 0.045, 0.08, seg=10) if x > 0 else K.sheet(q, [[V(-0.08 + 0.05 * i, -0.24 - 0.02 * (j % 2), 0.17 - 0.09 * j) for j in range(4)] for i in range(4)], 0.014), H))  # noqa: B023
    # ----- the sun, for days without any
    q_ = lambda a, r_: V(r_ * math.cos(a), 0, r_ * math.sin(a))  # noqa: E731

    def sun(d):
        cap(d, 'teal')
        d('wood', lambda q: q.cyl(V(0, -0.24, 1.0), 0.022, 1.5, seg=8))
        d('card', lambda q: q.prism([V(0, -0.225, 2.05) + q_(2 * PI * k / 24, 0.56 if k % 2 else 0.4) for k in range(24)], Y * 0.022))
        d('yellow', lambda q: q.prism([V(0, -0.25, 2.05) + q_(2 * PI * k / 24, 0.54 if k % 2 else 0.385) for k in range(24)], Y * 0.024))
        d('orange', lambda q: q.cyl(V(0, -0.256, 2.05), 0.33, 0.02, axis=Y, seg=30))
        d('wood_b', lambda q: [K.bar(q, V(-0.3 * e, -0.195, 1.75), V(0.3 * e, -0.195, 2.35), 0.05, 0.02, side=Y) for e in (-1, 1)])
        d('cream', lambda q: q.prism([V(0, -0.185, 2.05) + V(0.27 * math.cos(t), 0, 0.27 * math.sin(t)) for t in K.span(0.9, 2 * PI - 0.9, 16)] + [V(0.1, -0.185, 2.05) + V(0.21 * math.cos(t), 0, 0.21 * math.sin(t)) for t in K.span(2 * PI - 1.35, 1.35, 12)], Y * 0.02))  # the other side is for the evening
        d('black', lambda q: [q.blob(V(e * 0.11, -0.268, 2.1), (0.03, 0.008, 0.042), seg=9, rings=6) for e in (-1, 1)] and tb(q, [(-0.15, -0.268, 1.98), (0, -0.268, 1.91), (0.15, -0.268, 1.98)], 0.016, 4, 6))
    man('sunbearer', 'blue', 'dark', -3.02, 2.42, 10, 0.8, 'black', 'short', ((-0.05, -0.22, 0.42), (0.05, -0.22, 0.56)), sun)


def stand_on_poles(host, c, turn):
    """The awning of the cart, over the head of whoever wants a herring."""
    o = V(c[0], c[1], GZ + GAP + 1.3)
    look = lambda q: K.sheet(q, [[V(x, y, 0.0 + 0.24 * (1 - (abs(y) / 0.46) ** 1.5)) for y in K.span(-0.46, 0.46, 8)] for x in K.span(-0.76, 0.76, 2)], 0.025)  # noqa: E731
    p, d = K.thing(B, 'awning', 'awn', o, (0.7, 0.34), 0.25, look, None, turn, at=(0.0, 0.0, 0.265))
    d('awn_b', lambda q: [K.sheet(q, [[V(x + dx, y * 1.004, 0.007 + 0.24 * (1 - (abs(y) / 0.46) ** 1.5)) for y in K.span(-0.46, 0.46, 8)] for dx in (0, 0.13)], 0.004) for x in (-0.63, -0.37, -0.11, 0.15, 0.41)], True)
    d('white', lambda q: [K.sb(q, -0.5, 0.5, y, y + 0.03, -0.17, 0.05, 0.008) for y in (-0.49, 0.46)])
    for n, y in ((-Y, -0.491), (Y, 0.491)):
        txt(d, 'red', 'HARING', (0, y, -0.06), n, 0.15, 0.014)
    return p, d


def willow():
    """A weeping willow, for shade and for height."""
    c = V(-3.98, 2.72, GZ + GAP)
    f = Fine()
    f.px.cyl(c + Z * 0.7, 0.2, 1.4, seg=10)
    f.look(lambda q: rope(q, *K.flowing([c + V(0, 0, 0), c + V(0.03, 0, 0.35), c + V(-0.05, 0.02, 0.85), c + V(0.02, 0, 1.4)], [0.25, 0.18, 0.16, 0.19], 4), 11))
    p = part('willow', 'bark', f)
    q = Shape()
    for a in (0.3, 1.7, 2.9, 4.4, 5.4):
        q.tube([c + V(0.16 * math.cos(a), 0.16 * math.sin(a), 0.12), c + V(0.3 * math.cos(a), 0.3 * math.sin(a), 0.0)], [0.07, 0.03], seg=7)
    deco(p, 'bark', q)
    deco(p, 'dark', Shape().blob(c + V(0.05, -0.16, 0.85), (0.06, 0.04, 0.075), seg=10, rings=7))
    q = Shape()
    K.blend(q, [(c + V(0.05, -0.185, 0.85), (0.04, 0.03, 0.05)), (c + V(0.05, -0.2, 0.9), (0.035, 0.032, 0.03))], 0.02)
    deco(p, 'feather', q)
    n = V(0.2, -1, 0).normalized()
    deco(p, 'bark', Shape().cyl(c + V(-0.02, 0, 0.5) + n * 0.17, 0.14, 0.1, axis=n, seg=16))
    scr(p, c + V(-0.02, 0, 0.5) + n * 0.225, n, True)
    anchor(ground(c.x, c.y), c - Z * GAP, Z)
    o = c + V(0.05, 0.0, 1.95)
    f = Fine()
    f.px.cyl(o - Z * 0.12, 0.42, 0.78, seg=10)
    core = Shape()
    core.blob(o, (0.5, 0.48, 0.42), seg=16, rings=10).blob(o + V(0.3, -0.1, -0.05), (0.32, 0.3, 0.28), seg=12, rings=8).blob(o + V(-0.28, 0.1, -0.08), (0.3, 0.32, 0.28), seg=12, rings=8)
    f.look(lambda q: q.bm.from_mesh(mesh_of(core)))
    p = part('crown', 'leaf_c', f)
    rr = random.Random(4)
    sh = [Shape(), Shape(), Shape()]
    K.foliage(sh, [(o, (0.56, 0.54, 0.47)), (o + V(0.3, -0.1, -0.05), (0.38, 0.36, 0.33)), (o + V(-0.28, 0.1, -0.08), (0.36, 0.38, 0.33))], 620, 0.085, rr, (0.45, 0.35, 0.2))
    for k in range(46):                            # its branches hang down to the water
        a = 2 * PI * k / 46 + rr.uniform(-0.05, 0.05)
        r0 = rr.uniform(0.5, 0.68)
        x, y = r0 * math.cos(a), r0 * math.sin(a)
        if c.x + x < -GX - 0.12 or c.y + y > GY + 0.12:
            r0 *= 0.85
            x, y = r0 * math.cos(a), r0 * math.sin(a)
        h = rr.uniform(0.75, 1.45)
        s_ = sh[k % 3]
        P = [o + V(x * 0.7, y * 0.7, 0.18), o + V(x * 1.0, y * 1.0, -0.05)] + [o + V(x * (1.06 + 0.02 * j), y * (1.06 + 0.02 * j), -0.05 - h * j / 7) for j in range(1, 8)]
        s_.tube(P, [0.008] * 9, seg=3)
        for u, v in zip(P[1:], P[2:]):
            for j in (0.25, 0.75):
                w = u.lerp(v, j)
                for e in (-1, 1):
                    K.leaf(s_, w + V(-y, x, 0).normalized() * 0.035 * e - Z * 0.03, V(-y * e * 0.4, x * e * 0.4, -1).normalized() * 0.06, V(-y, x, 0.3).normalized() * 0.018, 0.0)
    for m, q in zip(('leaf', 'leaf_b', 'leaf_c'), sh):
        decal(deco(p, m, q))
    n = V(0.35, -0.8, 0.5).normalized()
    deco(p, 'leaf_c', Shape().cyl(o + n * 0.6, 0.15, 0.12, axis=n, seg=14))
    scr(p, o + n * 0.665, n, True)


def heron():
    """On the rudder: from here you can see it isn't the ocean."""
    p, d = aboard(None, 'heron', 'heron', 3.7, 0.0, 5.05, (0.12, 0.17), 0.42, lambda q: K.blend(q, [(V(0, 0.02, 0.34), (0.075, 0.13, 0.08)), (V(0, 0.14, 0.3), (0.05, 0.09, 0.045)), (V(0, -0.08, 0.38), (0.05, 0.05, 0.055))], 0.03) and q.tube([V(0, -0.08, 0.38), V(0, -0.15, 0.46), V(0, -0.1, 0.54), V(0, -0.12, 0.62)], [0.04, 0.026, 0.022, 0.026], seg=9).blob(V(0, -0.135, 0.63), (0.03, 0.05, 0.028), seg=9, rings=6), 30, at=(0, 0.03, 0.42))
    d('beak', lambda q: [q.tube([V(e * 0.03, 0.02, 0.3), V(e * 0.03, 0.04, 0.16), V(e * 0.03, 0.01, 0.0)], [0.012, 0.009, 0.008], seg=6) for e in (-1, 1)] and q.cyl(V(0, -0.24, 0.622), 0.014, 0.15, axis=-Y, r2=0.003, seg=7))
    d('black', lambda q: [q.blob(V(e * 0.027, -0.15, 0.64), (0.007, 0.008, 0.008), seg=6, rings=4).tube([V(e * 0.018, -0.13, 0.655), V(e * 0.012, -0.05, 0.65), V(e * 0.004, 0.03, 0.61)], [0.01, 0.009, 0.003], seg=5) for e in (-1, 1)])


# ===================================================================== under water =====================================================================
def fish(d, o, turn=0.0, k=1.0, m='stickle', belly='stickle_b'):
    """A stickleback, 0.26 long at k = 1, swimming to -y: three spines on its back, and a red belly."""
    fr = at_(o, turn, k)
    I = lambda fn: (lambda q: into(q, fn, fr))  # noqa: E731
    d(m, I(lambda q: q.blob(V(0, 0, 0), (0.036, 0.115, 0.05), seg=11, rings=7).prism([V(-0.006, 0.09, 0), V(-0.006, 0.165, 0.05), V(-0.006, 0.145, 0), V(-0.006, 0.165, -0.045)], X * 0.012)))
    d(belly, I(lambda q: q.blob(V(0, -0.025, -0.012), (0.034, 0.085, 0.04), seg=10, rings=6) and [q.cyl(V(0, -0.03 + 0.045 * j, 0.06), 0.008, 0.04, axis=V(0, 0.4, 1), r2=0.001, seg=4) for j in range(3)]))
    d('white', I(lambda q: [q.blob(V(e * 0.028, -0.075, 0.015), (0.012, 0.016, 0.017), seg=7, rings=5) for e in (-1, 1)]))
    d('black', I(lambda q: [q.blob(V(e * 0.037, -0.08, 0.016), (0.005, 0.008, 0.009), seg=6, rings=4) for e in (-1, 1)]))


def bubbles(d, o, n, r0=0.012, step=0.07, seed=1):
    rr = random.Random(seed)
    d('foam', lambda q: [q.blob(V(*o) + V(rr.uniform(-0.03, 0.03), rr.uniform(-0.03, 0.03), step * j), (r0 + 0.002 * j,) * 3, seg=7, rings=5) for j in range(n)])


def deep():
    # ----- the diver of the wind turbine: 'anybody home?'
    c = V(-2.42, -2.0, BED + GAP)
    p, d = bed('diver', 'suit', c.x, c.y, (0.18, 0.18), 0.78, lambda q: [q.tube([V(e * 0.055, 0, 0.36), V(e * 0.07, 0.01, 0.18), V(e * 0.075, 0, 0.03)], [0.062, 0.05, 0.042], seg=8) for e in (-1, 1)], 152, at=(0, 0.0, 0.79))
    H = K.human(B, p, at_(c, 152) @ Matrix.Translation(V(0, 0, 0.32)), 'suit', legs=None, hair=None, arms=((-0.17, -0.1, 0.1), (0.13, -0.24, 0.4)))
    hh = lambda m, fn: deco(p, m, into(Shape(), fn, H))  # noqa: E731
    hh('suit', lambda q: q.blob(V(0, 0.012, 0.405), (0.086, 0.083, 0.09), seg=14, rings=9))
    hh('sea_map', lambda q: q.box(V(-0.06, -0.1, 0.38), V(0.06, -0.07, 0.445), 0.012))
    hh('black', lambda q: q.box(V(-0.065, -0.094, 0.374), V(0.065, -0.066, 0.451), 0.012).tube([V(0, -0.09, 0.355), V(0.1, -0.07, 0.33), V(0.09, 0.1, 0.33)], [0.012] * 3, seg=6))
    hh('orange', lambda q: [q.cyl(V(e * 0.045, 0.13, 0.17), 0.042, 0.26, seg=12) for e in (-1, 1)] and q.cyl(V(0.13, -0.25, 0.44), 0.012, 0.24, axis=V(0.0, -0.4, 1), seg=6))
    hh('steel', lambda q: q.cyl(V(0.13, -0.3, 0.55), 0.028, 0.14, axis=V(0, -1, -0.4), seg=9))
    d('orange', lambda q: [q.box(V(e * 0.08 - 0.05, -0.2, 0.0), V(e * 0.08 + 0.05, 0.05, 0.03), 0.01) for e in (-1, 1)])
    bubbles(d, (-0.12, -0.12, 0.62), 5)
    # ----- the fleet of the sticklebacks: a tin with a periscope, a clog under sail, a ship in a bottle
    c = (-1.02, -2.82)
    p, d = bed('tin', 'awn_b', *c, (0.36, 0.18), 0.52, lambda q: K.looped(q, [[V(x, y, 0.16), V(x, y, 0.42), V(x * 0.95, y * 0.9, 0.42), V(x * 0.95, y * 0.9, 0.22)] for x, y in ((0.37 * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)), 0.18 * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a))) for a in (2 * PI * (j + 0.5) / 26 for j in range(26)))]) and q.prism([V(0.36 * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)), 0.17 * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)), 0.17) for a in (2 * PI * (j + 0.5) / 26 for j in range(26))], Z * 0.03), 0, at=(0.25, 0.0, 0.5))
    d('steel', lambda q: K.sheet(q, [[V(-0.34 + 0.68 * i, 0.17 + 0.05 * math.cos(b) * (1 - b / 16) - 0.02, 0.47 + 0.05 * math.sin(b) * (1 - b / 16)) for b in K.span(-1.6, 6.8, 14)] for i in range(2)], 0.008) or q)
    d('red', lambda q: tb(q, [(0.0, 0.06, 0.4), (0.0, 0.06, 0.74), (-0.02, 0.0, 0.78), (-0.03, -0.09, 0.78)], 0.02, 4, 8))
    d('steel', lambda q: q.box(V(0.13, -0.12, 0.4), V(0.36, 0.12, 0.5), 0.02))
    d('rock_b', lambda q: [q.blob(V(x, 0, 0.07), (0.1, 0.11, 0.1), seg=9, rings=6) for x in (-0.2, 0.2)])
    txt(d, 'keel', 'BLIK 7', (0.0, -0.18, 0.3), -Y, 0.12, 0.012)
    fish(d, V(-0.2, -0.03, 0.46), 90, 0.85)
    bubbles(d, (-0.36, 0, 0.5), 4)
    c = (0.3, -2.62)
    p, d = bed('clog', 'yellow', *c, (0.36, 0.17), 0.44, lambda q: q.blob(V(0, 0, 0.28), (0.4, 0.165, 0.14), seg=20, rings=11, shape=lambda v: V(v.x, v.y * (1 - 0.25 * max(0, v.x)), v.z * (1 - 0.1 * v.x) + (0.75 * max(0, -v.x - 0.55) ** 1.3))), 0, at=(-0.12, 0.0, 0.42))
    d('dark', lambda q: q.blob(V(0.16, 0, 0.385), (0.19, 0.115, 0.04), seg=14, rings=6))
    d('red', lambda q: q.prism([V(-0.36, -0.13, 0.3), V(-0.2, -0.165, 0.3), V(-0.2, -0.165, 0.33), V(-0.36, -0.13, 0.33)], Y * 0.012).blob(V(-0.24, -0.142, 0.3), (0.05, 0.02, 0.045), seg=8, rings=5))
    d('wood', lambda q: q.cyl(V(0.02, 0, 0.6), 0.014, 0.52, seg=6).cyl(V(0.02, 0, 0.72), 0.01, 0.34, axis=X, seg=5))
    d('white', lambda q: K.sheet(q, [[V(0.02 - 0.16 + 0.32 * i / 4, -0.03 - 0.05 * math.sin(PI * j / 4), 0.5 + 0.22 * j / 4) for j in range(5)] for i in range(5)], 0.01))
    d('blue', lambda q: q.prism([V(0.03, 0, 0.86), V(0.16, 0, 0.83), V(0.03, 0, 0.8)], Y * 0.008))
    txt(d, 'red', '7', (0.02, -0.088, 0.61), -Y, 0.15, 0.01)
    d('rock_b', lambda q: [q.blob(V(x, 0, 0.07), (0.09, 0.1, 0.09), seg=9, rings=6) for x in (-0.12, 0.16)])
    fish(d, V(0.24, -0.02, 0.47), 90, 0.9)
    d('gold', lambda q: q.cyl(V(0.165, -0.02, 0.53), 0.022, 0.03, seg=8))
    c = (1.5, -2.9)
    p, d = bed('bottleship', 'bottle', *c, (0.4, 0.17), 0.36, lambda q: K.turned(q, [(0.001, -0.42), (0.13, -0.42), (0.15, -0.38), (0.15, 0.08), (0.055, 0.24), (0.05, 0.38), (0.066, 0.385), (0.066, 0.42), (0.001, 0.42)], V(0, 0, 0.2), axis=X, seg=20), 0, at=(-0.18, 0.0, 0.36))
    d('wood_b', lambda q: q.cyl(V(0.42, 0, 0.2), 0.045, 0.08, axis=X, seg=10) and [K.sb(q, x - 0.03, x + 0.03, -0.16, 0.16, 0, 0.07, 0.008) for x in (-0.28, 0.05)])
    d('orange', lambda q: K.torus(q, V(-0.18, 0, 0.335), 0.1, 0.025, seg=14))
    fish(d, V(-0.05, 0, 0.2), 90, 0.95, 'gold', 'orange')
    d('red', lambda q: K.sb(q, 0.06, 0.2, -0.003, 0.003, 0.2, 0.3))
    # ----- what else lies in a Dutch pond: a bicycle, and a snail that lets rooms
    p, d = bed('oldbike', 'teal', 2.55, -2.22, (0.42, 0.17), 0.52, lambda q: [K.bar(q, V(*a), V(*b), 0.032, 0.032, side=Y) for a, b in (((-0.34, 0, 0.18), (0.02, 0, 0.16)), ((-0.34, 0, 0.18), (-0.12, 0, 0.44)), ((0.02, 0, 0.16), (-0.14, 0, 0.5)), ((0.02, 0, 0.16), (0.24, 0, 0.42)), ((-0.12, 0, 0.44), (0.23, 0, 0.47)), ((0.34, 0, 0.18), (0.21, 0, 0.58)))], 8, at=(0.05, 0.0, 0.535))
    d('rubber', lambda q: [K.torus(q, V(x, 0, 0.18), 0.19, 0.022, axis=Y, seg=22) for x in (-0.34, 0.34)] and q.blob(V(-0.15, 0, 0.53), (0.08, 0.05, 0.026), seg=9, rings=6))
    d('steel', lambda q: K.spokes(q, V(-0.34, 0, 0.18), Y, 0.18, 8, 0.007, 0.007) and K.spokes(q, V(0.34, 0, 0.18), Y, 0.18, 8, 0.007, 0.007) and q.tube([V(0.17, -0.16, 0.6), V(0.2, 0, 0.6), V(0.17, 0.16, 0.6)], [0.013] * 3, seg=6).box(V(-0.08, -0.12, 0.475), V(0.18, 0.12, 0.5), 0.005))
    d('weed', lambda q: [tb(q, [(x, 0.02, 0.45), (x + 0.03, -0.05, 0.33), (x - 0.02, -0.06, 0.2 + 0.04 * j)], [0.016, 0.02, 0.006], 3, 5) for j, x in enumerate((-0.1, 0.02, 0.12))])
    p, d = bed('lodger', 'snail', 2.72, -3.02, (0.18, 0.18), 0.36, lambda q: q.cyl(V(0, 0, 0.01), 0.03, 0.02, seg=6), -72, at=(0, 0.06, 0.36))
    K.snail(d, 1.0, line='hull_b')
    d('white', lambda q: q.box(V(-0.125, -0.12, 0.1), V(-0.1, 0.24, 0.26), 0.004))
    txt(d, 'red', 'TE HUUR', (-0.126, 0.06, 0.18), -X, 0.068, 0.008)
    # ----- under the hull, where nobody looks: the notice that would have saved a lot of trouble
    p, d = bed('notice', 'steel', 0.55, 0.05, (0.42, 0.26), 0.12, lambda q: q.cyl(V(-0.1, 0, 0.09), 0.28, 0.03, seg=30).cyl(V(0.42, 0.02, 0.05), 0.03, 0.55, axis=X, seg=8), 12, at=(0.33, 0.05, 0.13))
    d('red', lambda q: K.torus(q, V(-0.1, 0, 0.107), 0.245, 0.032, seg=28))
    d('white', lambda q: q.cyl(V(-0.1, 0, 0.105), 0.225, 0.006, seg=26))
    d('keel', lambda q: q.prism([V(-0.26, -0.03, 0.109), V(0.04, -0.03, 0.109), V(0.075, 0.03, 0.109), V(-0.29, 0.03, 0.109)], Z * 0.008).box(V(-0.14, 0.03, 0.109), V(-0.03, 0.09, 0.117)))
    d('mud_b', lambda q: [q.blob(V(x, y, 0.0), (0.12, 0.09, 0.07), seg=9, rings=6) for x, y in ((0.7, 0.03), (0.6, -0.08), (-0.35, 0.16))])
    p, d = bed('football', 'white', -1.3, 0.25, (0.17, 0.17), 0.31, lambda q: q.blob(V(0, 0, 0.155), (0.155,) * 3, seg=20, rings=14), 0, at=(0, 0, 0.31))
    d('black', lambda q: [q.blob(V(*v).normalized() * 0.139 + Z * 0.155, (0.045,) * 3, seg=8, rings=6) for v in ((0, 0, 1), (0.9, 0, 0.45), (0.28, -0.85, 0.45), (-0.73, -0.53, 0.45), (-0.73, 0.53, 0.45), (0.28, 0.85, 0.45), (0.73, -0.53, -0.45), (-0.28, -0.85, -0.45), (-0.9, 0, -0.45))])
    p, d = bed('welly', 'green', 1.75, 0.95, (0.17, 0.2), 0.42, lambda q: rope(q, [V(0, 0.05, 0.4), V(0, 0.05, 0.2), V(0, 0.03, 0.1), V(0, -0.06, 0.07), V(0, -0.17, 0.06)], [0.095, 0.085, 0.085, 0.07, 0.055], 12), -30, at=(0, -0.12, 0.13))
    d('eel', lambda q: tb(q, [(0, 0.05, 0.36), (0, 0.04, 0.46), (0.02, -0.03, 0.53), (0.02, -0.1, 0.53)], [0.045, 0.043, 0.045, 0.03], 4, 9))
    d('black', lambda q: [q.blob(V(0.02 + e * 0.034, -0.07, 0.548), (0.009,) * 3, seg=6, rings=4) for e in (-1, 1)] and K.torus(q, V(0, 0.05, 0.4), 0.09, 0.012, seg=16))


# ===================================================================== in the soil =====================================================================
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


def lamps(key, hu, v):
    d, _ = hole(key)
    d('lamp', lambda q: [q.blob(V(u, v, 0.09), (0.03, 0.042, 0.03), seg=8, rings=6) for u in (-hu, hu)])
    d('dark', lambda q: [q.cyl(V(u, v + 0.05, 0.08), 0.022, 0.03, seg=8) for u in (-hu, hu)])


def cosy(key, hu, hv, seed):
    """Roots through the roof, and what stands on the shelf."""
    d, _ = hole(key)
    r = random.Random(seed)
    d('soil_c', lambda q: [tb(q, [(u, hv + 0.02, 0.2), (u + r.uniform(-0.05, 0.05), hv * 0.75, 0.24), (u + r.uniform(-0.08, 0.08), hv * r.uniform(0.35, 0.6), 0.2)], [0.03, 0.02, 0.005], 3, 5) for u in K.span(-hu * 0.75, hu * 0.75, 6)])
    if hv > 0.5:
        for e in (-1, 1):
            u = e * hu * 0.72
            d('wood_b', lambda q: q.box(V(u - 0.17, 0.12, 0.05), V(u + 0.17, 0.145, 0.2), 0.004))  # noqa: B023
            for j in range(3):
                m = r.choice(('red', 'teal', 'yellow', 'white', 'blue', 'cream'))
                d(m, lambda q: q.cyl(V(u - 0.1 + 0.1 * j, 0.145 + 0.045, 0.13), 0.034, 0.09, axis=Y, seg=9) if (j + seed) % 2 else q.box(V(u - 0.135 + 0.1 * j, 0.145, 0.09), V(u - 0.075 + 0.1 * j, 0.27, 0.17), 0.004))  # noqa: B023


def burrows():
    for i, (key, hu, hv) in enumerate(((('F', 0), 1.0, 0.33), (('F', 1), 1.0, 0.33), (('L', 0), 1.05, 0.43), (('L', 1), 1.05, 0.43), (('B', 0), 1.1, 0.57), (('B', 1), 1.15, 0.57), (('B', 2), 1.1, 0.57), (('R', 0), 1.0, 0.57), (('R', 1), 1.0, 0.57))):
        cosy(key, hu, hv, i)
    hat = lambda d, m: hd(d, m, lambda q: q.lathe([(0.118, 0.03), (0.122, 0.05), (0.1, 0.09), (0.05, 0.13), (0.004, 0.14)], seg=14))  # noqa: E731
    # ----- front left: the frogs make the foam
    k = ('F', 0)
    wallboard(k, 'awn', 'white', 'SCHUIM', -0.12, 0.05, 0.56, 0.16, 0.1)
    lamps(k, 0.95, 0.17)
    p, d = nook(k, 'mangle', 'wood', 0.38, (0.34, 0.2), 0.42, lambda q: q.lathe([(0.22, 0.0), (0.25, 0.22), (0.262, 0.225), (0.262, 0.25), (0.23, 0.25), (0.215, 0.12)], seg=22), 0, 0.44, at=(0, -0.24, 0.17))
    d('iron', lambda q: [K.torus(q, V(0, 0, z), r_, 0.011, seg=22) for z, r_ in ((0.06, 0.232), (0.19, 0.25))] and q.cyl(V(0, 0, 0.38), 0.014, 0.6, axis=X, seg=7).tube([V(0.3, 0, 0.38), V(0.3, -0.1, 0.38)], [0.013] * 2, seg=6))
    d('foam', lambda q: [q.blob(V(0.17 * math.cos(a * 2.4) * (a / 14) ** 0.5, 0.17 * math.sin(a * 2.4) * (a / 14) ** 0.5, 0.27 + 0.07 * (1 - a / 14)), (0.07, 0.07, 0.06), seg=9, rings=6) for a in range(14)])
    p, d = dweller(k, 'foamfrog', 'frog', -0.56, 0.78, 34, 0.46, arms=((-0.14, -0.12, 0.25), (0.17, -0.12, 0.4)))
    d('awn', lambda q: q.lathe([(0.125, 0.29), (0.137, 0.2), (0.12, 0.08)], seg=14))
    d('foam', lambda q: [q.blob(V(*v), (0.04,) * 3, seg=7, rings=5) for v in ((0.03, -0.02, 0.6), (-0.04, 0.0, 0.59), (0.18, -0.13, 0.43))])
    # ----- front right: the mice do the waves
    k = ('F', 1)
    wallboard(k, 'cream', 'dark', 'GOLVEN', 0.2, 0.07, 0.6, 0.16, 0.1)
    lamps(k, 0.95, 0.17)
    p, d = nook(k, 'waveengine', 'cart', 0.52, (0.3, 0.2), 0.52, lambda q: q.box(V(-0.3, -0.17, 0), V(0.3, 0.18, 0.3), 0.02).cyl(V(0.12, 0, 0.4), 0.1, 0.24, seg=16), 0, 0.44, at=(0.04, -0.17, 0.17))
    d('brass', lambda q: q.cyl(V(0.12, 0, 0.45), 0.107, 0.03, seg=16).tube([V(0.12, 0.05, 0.5), V(0.12, 0.05, 0.62)], [0.03, 0.03], seg=8) and K.gear(q, V(-0.16, 0.02, 0.33), Y, 0.1, 12, 0.05, 0.022))
    d('red', lambda q: q.cyl(V(0.12, -0.18, 0.2), 0.012, 0.2, axis=V(-0.5, -0.1, 1), seg=6).blob(V(0.07, -0.19, 0.3), (0.028,) * 3, seg=8, rings=6))
    d('paper', lambda q: q.cyl(V(0.2, -0.176, 0.13), 0.055, 0.014, axis=Y, seg=14))
    p, d = dweller(k, 'wavemouse', 'mouse', -0.12, 0.8, 58, 0.44, arms=((-0.14, -0.16, 0.3), (0.14, -0.17, 0.32)))
    hat(d, 'yellow')
    p, d = dweller(k, 'wavemouse', 'mouse', -0.7, 0.8, -14, 0.4, eyes='shut', arms=((-0.1, -0.1, 0.22), (0.1, -0.1, 0.22)))
    d('paper', lambda q: q.box(V(-0.1, -0.16, 0.2), V(0.1, -0.13, 0.33), 0.004))
    # ----- left, right under the nose: the plumbers of Mole & Son
    k = ('L', 0)
    wallboard(k, 'yellow', 'black', 'MOL & ZN.', 0.08, 0.14, 0.72, 0.18, 0.105)
    p, d = nook(k, 'jack', 'red', 0.44, (0.2, 0.18), 0.74, lambda q: q.lathe([(0.17, 0), (0.17, 0.05), (0.09, 0.12), (0.075, 0.4), (0.06, 0.41)], seg=18).cyl(V(0, 0, 0.72), 0.15, 0.04, seg=18), 0, 0.44, at=(0, -0.13, 0.23))
    d('steel', lambda q: q.cyl(V(0, 0, 0.55), 0.045, 0.32, seg=12))
    d('red', lambda q: q.cyl(V(0, -0.1, 0.23), 0.13, 0.06, axis=Y, seg=16))
    p, d = dweller(k, 'plumber', 'mole', -0.2, 0.92, 34, 0.44, eyes='shades', arms=((-0.15, -0.1, 0.26), (0.17, -0.12, 0.42)), nod=-12)
    hat(d, 'yellow')
    d('steel', lambda q: q.tube([V(0.17, -0.13, 0.3), V(0.17, -0.13, 0.56)], [0.018] * 2, seg=7) and K.torus(q, V(0.17, -0.13, 0.61), 0.045, 0.018, axis=Y, seg=14, a0=-230, a1=50))
    p, d = dweller(k, 'plumber', 'mole', -0.66, 0.66, 24, 0.42, eyes='shades', arms=((-0.13, -0.14, 0.24), (0.13, -0.14, 0.24)))
    hat(d, 'orange')
    d('awn', lambda q: q.lathe([(0.07, 0.12), (0.095, 0.24), (0.1, 0.24), (0.085, 0.14)], center=V(0, -0.17, 0), seg=14))
    # ----- left behind: the rabbit writes down what the submarine says
    k = ('L', 1)
    wallboard(k, 'white', 'dark', 'BLUB\nBLUB!', 0.02, 0.1, 0.42, 0.32, 0.1)
    lamps(k, -0.86, 0.26)
    p, d = dweller(k, 'listener2', 'rabbit', -0.36, 0.88, -18, 0.42, arms=((-0.12, -0.02, 0.45), (0.15, -0.13, 0.27)))
    d('brass', lambda q: K.turned(q, [(0.02, 0.0), (0.025, 0.12), (0.06, 0.2), (0.1, 0.24), (0.1, 0.23), (0.05, 0.18), (0.012, 0.1)], V(-0.11, 0.0, 0.47), axis=V(-0.5, 0.1, 1), seg=14))
    d('red', lambda q: q.prism([V(-0.03, -0.1, 0.36), V(0.05, -0.12, 0.33), V(0.05, -0.12, 0.39)], Y * 0.02).prism([V(-0.03, -0.1, 0.36), V(-0.1, -0.1, 0.33), V(-0.1, -0.1, 0.39)], Y * 0.02))
    p, d = nook(k, 'typewriter', 'teal', 0.36, (0.3, 0.2), 0.52, lambda q: q.box(V(-0.17, -0.13, 0.3), V(0.17, 0.13, 0.4), 0.02).box(V(-0.15, 0.0, 0.38), V(0.15, 0.13, 0.46), 0.02), 0, 0.46, at=(0.0, -0.19, 0.17))
    d('wood_b', lambda q: boxes(q, (-0.3, 0.3, -0.19, 0.18, 0, 0.3), bev=0.02))
    d('paper', lambda q: K.sb(q, -0.1, 0.1, 0.05, 0.06, 0.44, 0.6).box(V(-0.29, -0.12, 0.3), V(-0.2, 0.08, 0.36)))
    d('white', lambda q: [q.cyl(V(-0.11 + 0.055 * i, -0.105 + 0.045 * j, 0.405), 0.016, 0.02, seg=7) for i in range(5) for j in range(2)])
    # ----- behind left: the hedgehogs bottle sea air
    k = ('B', 0)
    wallboard(k, 'white', 'blue', 'ZEELUCHT', 0.1, 0.27, 0.98, 0.22, 0.13)
    p, d = nook(k, 'bottles', 'wood', 0.52, (0.3, 0.2), 0.42, lambda q: boxes(q, (-0.3, 0.3, -0.19, -0.16, 0.03, 0.25), (-0.3, 0.3, 0.15, 0.18, 0.03, 0.25), (-0.3, -0.27, -0.19, 0.18, 0, 0.27), (0.27, 0.3, -0.19, 0.18, 0, 0.27), (-0.29, 0.29, -0.17, 0.16, 0.0, 0.03), bev=0.006), 0, 0.44)
    d('green', lambda q: [q.lathe([(0.05, 0.03), (0.055, 0.2), (0.02, 0.3), (0.02, 0.37), (0.026, 0.38)], center=V(-0.2 + 0.133 * i, -0.09 + 0.17 * j, 0), seg=10) for i in range(4) for j in range(2)])
    d('wood_b', lambda q: [q.cyl(V(-0.2 + 0.133 * i, -0.09 + 0.17 * j, 0.39), 0.018, 0.04, seg=7) for i in range(4) for j in range(2)])
    d.w('blue', 'VERS', (0.0, -0.191, 0.08), 0.08)
    p, d = dweller(k, 'bottler', 'hedgehog', -0.3, 1.2, 20, 0.44, arms=((-0.1, -0.17, 0.27), (0.13, -0.16, 0.42)))
    d('green', lambda q: q.lathe([(0.05, 0.2), (0.055, 0.36), (0.02, 0.44), (0.022, 0.5)], center=V(0.0, -0.2, 0), seg=10))
    d('brass', lambda q: q.cyl(V(0.0, -0.2, 0.55), 0.02, 0.12, r2=0.06, seg=10))
    # ----- behind in the middle: souvenirs
    k = ('B', 1)
    wallboard(k, 'blue', 'white', 'IK WAS\nOP ZEE', 0.05, 0.24, 0.74, 0.38, 0.13)
    lamps(k, 0.95, 0.35)
    p, d = nook(k, 'souvenirs', 'wood_b', 0.42, (0.42, 0.2), 0.46, lambda q: boxes(q, (-0.42, 0.42, -0.18, 0.18, 0, 0.34), (-0.46, 0.46, -0.21, 0.21, 0.34, 0.38), bev=0.015), 0, 0.44, at=(0.0, -0.18, 0.18))
    d('hull', lambda q: [q.blob(V(-0.26 + 0.22 * i, -0.05, 0.42), (0.09, 0.04, 0.036), seg=12, rings=7).cyl(V(-0.26 + 0.22 * i, -0.05, 0.46), 0.022, 0.06, seg=8) for i in range(2)])
    d('white', lambda q: q.blob(V(0.18, -0.05, 0.45), (0.065,) * 3, seg=12, rings=8).cyl(V(0.18, -0.05, 0.395), 0.05, 0.03, seg=12) and K.sb(q, 0.29, 0.4, -0.08, -0.06, 0.38, 0.52))
    d('blue', lambda q: [K.sb(q, 0.3, 0.39, -0.083, -0.08, 0.4 + 0.03 * j, 0.41 + 0.03 * j) for j in range(4)])
    p, d = dweller(k, 'shopkeeper', 'mole', -0.5, 1.2, 18, 0.44, arms=((-0.15, -0.1, 0.3), (0.16, -0.1, 0.4)))
    d('awn_b', lambda q: q.lathe([(0.125, 0.3), (0.132, 0.2), (0.125, 0.12)], seg=14))
    d('blue', lambda q: [K.torus(q, V(0, 0.0, z), 0.131, 0.01, seg=18) for z in (0.15, 0.21, 0.27)])
    d('hull', lambda q: q.blob(V(0.17, -0.14, 0.45), (0.09, 0.035, 0.035), seg=11, rings=7).cyl(V(0.17, -0.14, 0.49), 0.022, 0.05, seg=8))
    # ----- behind right: geography
    k = ('B', 2)
    wd, fr = hole(k)
    wd('green', lambda q: q.box(V(-0.42, 0.0, 0.13), V(0.42, 0.42, 0.155), 0.0))
    wd('wood', lambda q: [q.box(V(-0.45, v, 0.12), V(0.45, v + 0.03, 0.17), 0.004) for v in (-0.03, 0.42)] and [q.box(V(e * 0.435 - 0.015, -0.03, 0.12), V(e * 0.435 + 0.015, 0.45, 0.17), 0.004) for e in (-1, 1)])
    for t_, v, h in (('VIJVER', 0.33, 0.11), ('IS GEEN', 0.215, 0.075), ('OCEAAN', 0.1, 0.11)):
        decal(deco(SOIL[k], 'white', K.letters(Shape(), t_, fr @ Matrix.Translation(V(0, v, 0.156)), h, 0.008, 0.002, 1.05, curve=2)))
    p, d = dweller(k, 'teacher', 'rabbit', 0.72, 1.12, -26, 0.46, arms=((-0.2, -0.08, 0.44), (0.12, -0.13, 0.24)))
    d('wood', lambda q: q.cyl(V(-0.28, -0.04, 0.55), 0.009, 0.36, axis=V(-0.6, 0.2, 0.8), seg=5))
    hd(d, 'black', lambda q: [K.torus(q, V(e * 0.043, -0.092, 0.03), 0.026, 0.006, axis=Y, seg=12, ring=4) for e in (-1, 1)])
    p, d = nook(k, 'pupils', 'wood', -0.4, (0.34, 0.2), 0.46, lambda q: boxes(q, (-0.34, 0.34, -0.16, 0.0, 0.18, 0.22), (-0.34, 0.34, 0.08, 0.2, 0.09, 0.12), (-0.33, -0.29, -0.14, 0.18, 0, 0.18), (0.29, 0.33, -0.14, 0.18, 0, 0.18), bev=0.008), 168, 0.44, at=(0.0, 0.2, 0.17), n=Y)
    for u, m, ear in ((-0.18, 'mouse', 1), (0.16, 'frog', 0)):
        body_, bits, H_ = R.critter(m, legs=False, arms=((-0.1, -0.13, 0.2), (0.1, -0.13, 0.2)))
        M = Matrix.Translation(V(u, 0.12, 0.1)) @ Matrix.Scale(0.85, 4)
        d(R.KINDS[m][0], lambda q: into(q, body_, M))  # noqa: B023
        bits(lambda m2, fn, paint=False: d(m2, lambda q: into(q, fn, M), paint))  # noqa: B023
    d('paper', lambda q: [K.sb(q, x - 0.07, x + 0.07, -0.13, -0.04, 0.22, 0.232) for x in (-0.18, 0.16)])
    # ----- right in front: the post for the submarine has arrived
    k = ('R', 0)
    wallboard(k, 'red', 'white', 'POST', 0.1, 0.27, 0.5, 0.22, 0.14)
    lamps(k, -0.82, 0.38)
    p, d = nook(k, 'postbox', 'red', 0.52, (0.2, 0.18), 0.62, lambda q: q.box(V(-0.16, -0.13, 0.12), V(0.16, 0.13, 0.56), 0.03).cyl(V(0, 0, 0.06), 0.06, 0.12, seg=10), 0, 0.42, at=(0.0, -0.13, 0.26))
    d('black', lambda q: K.sb(q, -0.1, 0.1, -0.136, -0.125, 0.42, 0.45))
    d('paper', lambda q: [q.box(V(-0.08, -0.2, 0.44 + 0.03 * j), V(0.08, 0.0, 0.448 + 0.03 * j), 0, Matrix.Rotation(0.1 * j, 4, 'Z')) for j in range(1)] and [q.box(V(-0.12 + 0.03 * j, -0.1 + 0.02 * j, 0.565 + 0.022 * j), V(0.06 + 0.03 * j, 0.04 + 0.02 * j, 0.58 + 0.022 * j)) for j in range(3)])
    p, d = nook(k, 'postman', 'snail', -0.2, (0.18, 0.24), 0.5, lambda q: q.cyl(V(0, 0, 0.01), 0.03, 0.02, seg=6), 62, 0.42, at=(0, 0.02, 0.5), n=Z)
    K.snail(d, 1.35, line='red')
    d('blue', lambda q: q.lathe([(0.07, 0.24), (0.075, 0.28), (0.03, 0.29)], center=V(0, -0.27, 0), seg=12).blob(V(0, -0.33, 0.245), (0.05, 0.05, 0.009), seg=9, rings=5))
    d('paper', lambda q: q.box(V(-0.24, -0.3, 0.1), V(-0.222, -0.02, 0.3), 0.003))
    d('red', lambda q: q.box(V(-0.243, -0.07, 0.25), V(-0.24, -0.03, 0.29)))
    txt(d, 'dark', 'OCEAAN', (-0.241, -0.16, 0.18), -X, 0.06, 0.006)
    # ----- right behind: the mice watch television: a goldfish
    k = ('R', 1)
    wallboard(k, 'plum', 'yellow', 'BIOS 7', 0.0, 0.28, 0.66, 0.22, 0.14)
    p, d = nook(k, 'aquarium', 'wood_b', 0.46, (0.26, 0.2), 0.62, lambda q: boxes(q, (-0.24, 0.24, -0.17, 0.17, 0, 0.22), bev=0.02), -16, 0.44, at=(0.0, -0.2, 0.2))
    d('glass', lambda q: q.lathe([(0.1, 0.22), (0.19, 0.32), (0.2, 0.42), (0.13, 0.56), (0.14, 0.58)], seg=20))
    d('sea_map', lambda q: q.cyl(V(0, 0, 0.24), 0.1, 0.02, seg=14))
    fish(d, V(0, 0, 0.4), 96, 0.95, 'orange', 'gold')
    p, d = nook(k, 'viewers', 'red', -0.4, (0.36, 0.2), 0.5, lambda q: q.box(V(-0.36, -0.16, 0.05), V(0.36, 0.18, 0.18), 0.03).box(V(-0.36, 0.1, 0.05), V(0.36, 0.2, 0.42), 0.035).box(V(-0.4, -0.16, 0.05), V(-0.32, 0.2, 0.28), 0.03).box(V(0.32, -0.16, 0.05), V(0.4, 0.2, 0.28), 0.03), 20, 0.46, at=(0.0, -0.2, 0.2))
    for u, a in ((-0.17, 'open'), (0.14, 'open')):
        body_, bits, H_ = R.critter('mouse', legs=False, eyes=a, arms=((-0.1, -0.12, 0.2), (0.1, -0.14, 0.22)), turn=20)
        M2 = Matrix.Translation(V(u, 0.0, 0.17)) @ Matrix.Scale(0.85, 4)
        d('mouse', lambda q: into(q, body_, M2))  # noqa: B023
        bits(lambda m2, fn, paint=False: d(m2, lambda q: into(q, fn, M2), paint))  # noqa: B023
    d('red', lambda q: q.lathe([(0.05, 0.24), (0.07, 0.34), (0.06, 0.33)], center=V(-0.02, -0.1, 0), seg=10))
    d('foam', lambda q: [q.blob(V(-0.02 + 0.03 * math.cos(j * 2.4), -0.1 + 0.03 * math.sin(j * 2.4), 0.345), (0.022,) * 3, seg=6, rings=4) for j in range(6)])


# ===================================================================== deepest of all: who does know the way =====================================================================
def eel(d, P, r=0.05, m='eel', belly='eel_b'):
    """An eel through points P; the last one is its head, looking to the front."""
    pts, rr = K.flowing([V(*p) for p in P], [r * 0.25] + [r] * (len(P) - 2) + [r * 1.02], 5)
    d(m, lambda q: rope(q, pts, rr, 9))
    h = pts[-1]
    d(m, lambda q: q.blob(h + V(0, -0.03, 0.005), (r * 1.15, r * 1.6, r * 1.02), seg=11, rings=7))
    d(belly, lambda q: q.blob(h + V(0, -0.045, -r * 0.45), (r * 0.9, r * 1.35, r * 0.62), seg=10, rings=6))
    d('white', lambda q: [q.blob(h + V(e * r * 0.75, -0.055, r * 0.62), (r * 0.36,) * 3, seg=8, rings=6) for e in (-1, 1)])
    d('black', lambda q: [q.blob(h + V(e * r * 0.8, -0.055 - r * 0.28, r * 0.64), (r * 0.18,) * 3, seg=6, rings=4) for e in (-1, 1)])
    return h


def vault():
    """Under the bed of the pond: the eels go to the ocean every year. They have never been asked."""
    z = G1 + 0.006
    VZ = 0.6
    for i, (a, b) in enumerate(((-PX + E, -E), (E, PX - E))):
        p = part('vaultfloor', 'tile', bx(a, b, -1.13, PY - 0.01, z, VZ, 0.4), bev=0.015)
        FLOOR['v', i] = p
        q = Shape()
        for x in K.span(a + 0.2, b - 0.2, 7):
            q.box(V(x - 0.006, -1.1, VZ - 0.002), V(x + 0.006, PY - 0.05, VZ + 0.002))
        for y in K.span(-0.75, 1.65, 6):
            q.box(V(a + 0.03, y - 0.006, VZ - 0.002), V(b - 0.03, y + 0.006, VZ + 0.002))
        decal(deco(p, 'tile_b', q))
        for u, w, mc in (((a + b) / 2, -0.92, 0), ((a + b) / 2 + (0.9 if i else -0.9), 1.75, 0.1)):
            scr(p, V(u, w, VZ), Z, not mc, mc)
        anchor(R.host_at(FOUND, (a + b) / 2, 0.9), V((a + b) / 2, 0.9, G1), Z, 0.1)
        anchor(R.host_at(FOUND, (a + b) / 2, -0.6), V((a + b) / 2, -0.6, G1), Z, 0.1)
    vt = lambda name, m, x, y, half, h, look, turn=0.0, **k: on(FLOOR['v', 0 if x < 0 else 1], name, m, V(x, y, VZ + GAP), half, h, look, turn, **k)  # noqa: E731
    for i in (0, 1):                              # the rails to the sea, and a platform along them
        p, a, b = FLOOR['v', i], (-0.6, 0.004)[i], (-0.008, 2.5)[i]
        q, w = Shape(), Shape()
        for y in (0.06, 0.44):
            q.box(V(a, y - 0.014, VZ), V(b, y + 0.014, VZ + 0.03))
        for x in K.span(a + 0.1, b - 0.1, 3 if i == 0 else 11):
            w.box(V(x - 0.035, -0.02, VZ), V(x + 0.035, 0.52, VZ + 0.014))
        deco(p, 'steel', q)
        deco(p, 'wood_b', w)
        q = Shape()                               # blue tiles in a border, with waves
        for k in range(22):
            x = (-PX + 0.2 if i == 0 else 0.1) + 0.145 * k
            for y in (-1.02, 1.9):
                q.prism([V(x, y - 0.03, VZ), V(x + 0.07, y + 0.03, VZ), V(x + 0.14, y - 0.03, VZ)], Z * 0.006)
        decal(deco(p, 'deep_b', q))
    # the way: a drain, with a gate and a light over it
    p, d = vt('drain', 'brick', 2.85, 0.45, (0.44, 0.3), 0.672, lambda q: K.turned(q, [(0.2, -0.3), (0.31, -0.3), (0.31, 0.26), (0.2, 0.26)], V(0, 0, 0.31), axis=Y, seg=24).box(V(-0.44, -0.2, 0), V(-0.22, 0.26, 0.5), 0.02).box(V(0.22, -0.2, 0), V(0.44, 0.26, 0.5), 0.02), -90, at=(0, 0.0, 0.672))
    d('brick', lambda q: q.box(V(-0.15, -0.16, 0.55), V(0.15, 0.16, 0.67), 0.02))
    d('dark', lambda q: q.cyl(V(0, 0.1, 0.31), 0.205, 0.05, axis=Y, seg=20))
    d('sea_map', lambda q: q.box(V(-0.16, -0.5, 0.0), V(0.16, 0.1, 0.02), 0.004))
    d('lamp', lambda q: [q.blob(V(e * 0.33, -0.2, 0.56), (0.04,) * 3, seg=9, rings=6) for e in (-1, 1)])
    # the sign that everybody up there is looking for
    p, d = vt('signpost', 'blue', 2.0, 0.95, (0.42, 0.17), 0.672, lambda q: q.prism([V(-0.42, -0.03, 0.36), V(0.32, -0.03, 0.36), V(0.46, -0.03, 0.49), V(0.32, -0.03, 0.62), V(-0.42, -0.03, 0.62)], Y * 0.04, 0.008), 0, at=(-0.25, 0.0, 0.672))
    d('steel', lambda q: q.cyl(V(-0.25, 0.03, 0.5), 0.05, 0.34, seg=12))
    d('steel', lambda q: [q.cyl(V(x, 0.03, 0.2), 0.022, 0.4, seg=8) for x in (-0.25, 0.15)])
    txt(d, 'white', 'OCEAAN', (-0.05, -0.031, 0.53), -Y, 0.125, 0.012)
    txt(d, 'white', '7 MIN.', (-0.05, -0.031, 0.415), -Y, 0.075, 0.012)
    # the tram that goes there
    p, d = vt('tram', 'yellow', 1.05, 0.25, (0.55, 0.24), 0.672, lambda q: boxes(q, (-0.55, 0.55, -0.23, 0.23, 0.09, 0.32), (-0.56, 0.56, -0.24, 0.24, 0.55, 0.61), bev=0.03) and [K.sb(q, x - 0.02, x + 0.02, y - 0.015, y + 0.015, 0.3, 0.57) for x in (-0.52, -0.17, 0.17, 0.52) for y in (-0.21, 0.21)], 0, at=(0.0, 0.0, 0.672))
    d('yellow', lambda q: q.box(V(-0.2, -0.15, 0.6), V(0.2, 0.15, 0.67), 0.02))
    d('dark', lambda q: [q.cyl(V(x, y, 0.08), 0.075, 0.04, axis=Y, seg=14) for x in (-0.34, 0.34) for y in (-0.19, 0.19)])
    d('white', lambda q: K.sb(q, -0.555, 0.555, -0.236, 0.236, 0.2, 0.235))
    txt(d, 'keel', 'LIJN 7', (0.0, -0.233, 0.145), -Y, 0.09, 0.012)
    for x in (-0.34, 0.0, 0.34):
        eel(d, [(x + 0.06, 0.1, 0.28), (x + 0.03, 0.05, 0.36), (x, 0.0, 0.43), (x - 0.01, -0.06, 0.45)], 0.045)
    d('navy', lambda q: q.cyl(V(0.33, -0.07, 0.5), 0.045, 0.025, seg=10))
    # the travel agency
    p, d = vt('agency', 'teal', -1.05, 0.62, (0.5, 0.2), 0.4, lambda q: boxes(q, (-0.5, 0.5, -0.18, 0.18, 0, 0.32), (-0.54, 0.54, -0.21, 0.21, 0.31, 0.35), bev=0.018), 0, at=(0.34, 0.0, 0.35))
    d('white', lambda q: q.box(V(-0.44, -0.2, 0.06), V(0.44, -0.18, 0.25), 0.006))
    txt(d, 'teal', 'REISBURO', (0, -0.201, 0.155), -Y, 0.115, 0.012)
    d('paper', lambda q: [K.sb(q, -0.1 + 0.02 * j, 0.06 + 0.02 * j, -0.14, -0.02, 0.35 + 0.012 * j, 0.36 + 0.012 * j) for j in range(3)])
    d('gold', lambda q: q.blob(V(0.16, -0.1, 0.36), (0.035, 0.035, 0.028), seg=9, rings=6))
    eel(d, [(-0.12, 0.28, 0.02), (-0.2, 0.26, 0.2), (-0.27, 0.12, 0.42), (-0.24, 0.0, 0.5), (-0.24, -0.06, 0.52)], 0.06)
    d('red', lambda q: q.prism([V(-0.24, -0.035, 0.44), V(-0.3, -0.045, 0.41), V(-0.3, -0.045, 0.47)], Y * 0.02).prism([V(-0.24, -0.035, 0.44), V(-0.18, -0.045, 0.41), V(-0.18, -0.045, 0.47)], Y * 0.02))
    # the brochure: Sargasso Sea
    p, d = vt('poster', 'wood', -1.05, 1.5, (0.52, 0.17), 0.672, lambda q: boxes(q, (-0.52, 0.52, 0.0, 0.03, 0.06, 0.64), (-0.13, 0.13, -0.05, 0.09, 0.62, 0.67), (-0.4, -0.35, -0.12, 0.14, 0, 0.07), (0.35, 0.4, -0.12, 0.14, 0, 0.07), bev=0.008), 0, at=(0.0, 0.02, 0.672))
    d('sea_map', lambda q: K.sb(q, -0.49, 0.49, -0.008, 0.0, 0.09, 0.61))
    d('yellow', lambda q: q.cyl(V(0.33, -0.012, 0.5), 0.07, 0.012, axis=Y, seg=16))
    d('deep_b', lambda q: K.sb(q, -0.49, 0.49, -0.013, 0.0, 0.09, 0.23))
    txt(d, 'white', 'SARGASSO', (0.0, -0.014, 0.16), -Y, 0.105, 0.012)
    txt(d, 'keel', 'HEEN & TERUG', (-0.12, -0.009, 0.52), -Y, 0.06, 0.012)
    d('weed', lambda q: [tb(q, [(x, -0.012, 0.23), (x + 0.03, -0.014, 0.31), (x - 0.02, -0.012, 0.4)], [0.016, 0.018, 0.005], 3, 5) for x in (-0.36, -0.2, -0.05, 0.12)])
    # those who are waiting, with their luggage
    for i, (x, y, t, m, hat_) in enumerate(((-2.35, 0.35, 20, 'red', 'awn_b'), (-2.75, 1.25, 28, 'cart', 'orange'), (-0.42, -0.5, 12, 'plum', 'white'))):
        p, d = vt('traveller', m, x, y, (0.24, 0.18), 0.3, lambda q: q.box(V(0.02, -0.08, 0.02), V(0.32, 0.08, 0.26), 0.03), t, at=(0.17, 0.0, 0.26))  # noqa: B023
        d('gold', lambda q: [K.sb(q, u - 0.014, u + 0.014, -0.086, 0.086, 0.015, 0.265) for u in (0.09, 0.25)])
        eel(d, [(-0.3, 0.12, 0.04), (-0.12, 0.14, 0.045), (0.0, 0.02, 0.06), (-0.14, -0.04, 0.12), (-0.18, -0.01, 0.3), (-0.17, -0.04, 0.43)], 0.055)
        d(hat_, lambda q: q.lathe([(0.1, 0.475), (0.1, 0.485), (0.055, 0.49), (0.05, 0.54), (0.01, 0.55)], center=V(-0.17, -0.05, 0), seg=14))  # noqa: B023
        if i == 0:
            d('black', lambda q: [q.box(V(-0.17 + e * 0.028 - 0.024, -0.135, 0.445), V(-0.17 + e * 0.028 + 0.024, -0.12, 0.475), 0.004) for e in (-1, 1)])
    # and the smallest one, with a water wing: they have measured it, it would fit
    p, d = vt('scalemodel', 'hull', -2.25, -0.55, (0.36, 0.18), 0.42, lambda q: q.blob(V(0, 0, 0.22), (0.36, 0.12, 0.12), seg=20, rings=11).cyl(V(-0.02, 0, 0.36), 0.06, 0.12, seg=12), 0, at=(-0.02, 0.0, 0.42))
    d('bill', lambda q: q.blob(V(-0.29, 0, 0.22), (0.085, 0.082, 0.082), seg=12, rings=8))
    d('white', lambda q: [q.blob(V(-0.19, e * 0.095, 0.26), (0.032, 0.02, 0.032), seg=9, rings=6) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(-0.2, e * 0.112, 0.262), (0.014, 0.009, 0.015), seg=7, rings=5) for e in (-1, 1)])
    d('wood', lambda q: [K.sb(q, x - 0.03, x + 0.03, -0.1, 0.1, 0, 0.13, 0.008) for x in (-0.15, 0.17)])
    d('brass', lambda q: q.cyl(V(0.37, 0, 0.22), 0.07, 0.02, axis=X, seg=8))
    txt(d, 'name', 'PAST WEL', (0.04, -0.118, 0.22), -Y, 0.06, 0.014)


STEPS = [earth, hull, tower, stern, dress_hull, topside, rooms, inside, tufty, front, right, left, back, willow, heron, deep, burrows, vault]


# ===================================================================== put it together =====================================================================
for step in STEPS:
    step()

K.fewer_shades(K.FAMILIES + (('white', 'paper'), ('gold', 'beak')))
B.join()
print('faces nobody sees:', K.cull_hidden(), 'and too many:', lighter())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.14, grime=0.09, base=0.95, decal_ao=0.35, grain=GRAIN)
    print('meshes saved:', K.mix_colours(ROOT, 'submarine'))
B.save(ROOT, 'submarine')
