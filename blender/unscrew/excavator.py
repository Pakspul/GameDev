"""The excavator for Unscrew: the Grutto 7 (godwit). A lapwing is sitting on her eggs in the bucket, so the whole building site works on tiptoe.

A crawler excavator with its bucket hanging still above a mattress, a house that is half built and already lived in, the site hut with
birdwatchers on its roof, and a ditch where the frogs rehearse without a sound. In the clay below live the badgers in helmets from the station
and earthworms with a building site of their own; under the middle lies a bird that sat here before.
Nothing is static.

Builds the scene from scratch, saves blender/unscrew/excavator.blend and exports games/unscrew/real/excavator.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/excavator.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, or outwards and away from the middle, or down under the foundation; the excavator is built in a
frame of its own (U), turned a little towards the bucket.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
import bmesh  # noqa: E402
from mathutils import Matrix, Vector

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
    'digger': ('#f5b82e', 0.45), 'digger_b': ('#dd9a1c', 0.5), 'stripe': ('#2f3a45', 0.5), 'rubber': ('#3b3d44', 0.85), 'shoe': ('#565a63', 0.7), 'steel': ('#c4cbd1', 0.35, 0.5), 'iron': ('#6d747d', 0.5, 0.3), 'chrome': ('#e8edf0', 0.2, 0.6),
    'brick': ('#c4654a', 0.9), 'brick_b': ('#a9523b', 0.9), 'mortar': ('#ead9c4', 0.95), 'concrete': ('#c9c7c0', 0.95), 'concrete_b': ('#aeaca5', 0.95), 'hut': ('#3f84b5', 0.6), 'hut_b': ('#2f6a95', 0.65), 'tile': ('#5a6472', 0.8), 'frame': ('#f6efe0', 0.7), 'wall': ('#f0dfbd', 0.9),
    'mud': ('#b98e62', 0.98), 'mud_b': ('#a37a50', 0.98), 'grass': ('#8dba5c', 0.95), 'leaf': ('#6fa24c', 0.95), 'reed': ('#a9b85a', 0.95), 'sand': ('#efd59d', 0.98), 'soil': ('#8b6148', 0.98), 'soil_b': ('#9f7557', 0.98), 'soil_c': ('#74503b', 0.98), 'rock': ('#a9a29a', 0.95), 'rock_b': ('#8c857e', 0.95), 'foundation': ('#7f8896', 0.9), 'water': ('#5fb0c4', 0.15, 0, 0, 0.8), 'fossil': ('#f1e4c6', 0.9), 'stone': ('#b7a088', 0.95),
    'black': ('#2a272b', 0.55), 'dark': ('#4d4a52', 0.7), 'white': ('#fbf8ef', 0.7), 'paper': ('#fdf6e3', 0.9), 'cream': ('#f3e3c2', 0.8), 'wood': ('#dcae70', 0.85), 'wood_b': ('#b07b46', 0.85), 'straw': ('#e8c566', 0.95), 'red': ('#d8433f', 0.6), 'yellow': ('#f8d24a', 0.6), 'orange': ('#f2762e', 0.6), 'green': ('#4f9a5c', 0.75), 'blue': ('#3f7fc1', 0.6), 'teal': ('#2f9c95', 0.7), 'plum': ('#87508f', 0.8), 'pink': ('#f3a4ad', 0.75), 'navy': ('#2f3f66', 0.8), 'denim': ('#4d6d9a', 0.85), 'glass': ('#cfe9ec', 0.1, 0, 0, 0.28), 'lamp': ('#ffe2a0', 0.4, 0, 1.2), 'gold': ('#f4c64f', 0.45),
    'skin': ('#f1c09a', 0.75), 'hair': ('#7a4a2c', 0.9), 'grey': ('#c9c6c0', 0.9), 'cat': ('#e39a4e', 0.9), 'mouse': ('#a9a4a0', 0.9), 'mole': ('#5d5560', 0.95), 'frog': ('#7dbb52', 0.7), 'rabbit': ('#d9c7b0', 0.9), 'raccoon': ('#9b9aa4', 0.9), 'hedgehog': ('#c99a6c', 0.9), 'spine': ('#6e4f3a', 0.9), 'bear': ('#a8714a', 0.9), 'pale': ('#f3e7d3', 0.9), 'fur': ('#8b8a90', 0.95), 'mask': ('#4a4148', 0.9), 'hamster': ('#e0a65f', 0.9), 'piglet': ('#f0b3ac', 0.85), 'dog': ('#b98452', 0.9),
    'kievit': ('#2f5d57', 0.6), 'grutto': ('#c9753f', 0.85), 'egg': ('#c9b98a', 0.8), 'beak': ('#f2a62f', 0.5), 'duck': ('#ffd43c', 0.4), 'snail': ('#e8c79a', 0.8), 'shell': ('#c9774a', 0.7), 'car_b': ('#8a4a2e', 0.8), 'worm': ('#eda79b', 0.7),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
LIGHTER = {'cat', 'mouse', 'mole', 'frog', 'rabbit', 'raccoon', 'hedgehog', 'bear', 'pale', 'fur', 'hamster', 'kievit', 'grutto', 'duck', 'worm', 'rubber'}
GRAIN = {'mud': ((5, 5, 5), 0.16), 'mud_b': ((5, 5, 5), 0.16), 'sand': ((7, 7, 7), 0.12), 'soil': ((3, 3, 5), 0.2), 'wood': ((9, 9, 2), 0.12), 'wood_b': ((9, 9, 2), 0.12), 'concrete': ((5, 5, 5), 0.1), 'concrete_b': ((5, 5, 5), 0.1), 'brick': ((6, 6, 6), 0.14), 'foundation': ((4, 4, 4), 0.1)}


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
flat_letters = K.letters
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


# ===================================================================== the plan =====================================================================
# -y is the front. z is up. The excavator looks to the left (-x) and a little to the front; everything on it is drawn in its own frame U,
# where z is counted from the ground and its left side (the driver's) is at -y.
GX, GY = 4.7, 3.7                                       # half the ground
G0, G1, GR, GZ = 0.2, 0.5, 1.95, 2.1                    # the foundation, the top of the clay, the top of the ground
YA, YB = -1.25, 1.35                                    # the seams of the clay and the ground
XA, XB = -1.55, 1.55
DX = 3.5                                                # the ditch begins here
U = at_(V(0.75, -0.42, GZ), 14)
U3 = U.to_3x3()
SOIL, GROUND, HOLES, BEAM, PARTS = {}, {}, {}, {}, {}
LOOSE = set()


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


def spool(d, h, m='red'):
    d('wood', lambda q: q.cyl(V(0, 0, 0.03), 0.18, 0.06, seg=20, bev=0.01).cyl(V(0, 0, h - 0.03), 0.18, 0.06, seg=20, bev=0.01), raw=True)
    d(m, lambda q: q.lathe([(0.13, 0.05), (0.155, 0.1), (0.155, h - 0.1), (0.13, h - 0.05)], seg=20), raw=True)
    d(m, lambda q: [K.torus(q, V(0, 0, z), 0.153, 0.013, seg=20, ring=4) for z in K.span(0.09, h - 0.09, max(2, round((h - 0.18) / 0.03)))], raw=True)


def worm(d, pts, r=0.05, look=(0, -1), m='worm', eyes='open', hat=None):
    """A woodworm along a line; the last point is its head, looking along look (x, y)."""
    P, _ = K.flowing([V(*p) for p in pts], r, 5)
    n = len(P)
    d(m, lambda q: q.tube(P, [r * (0.45 if i == 0 else 0.8 if i == 1 else 1.0) * (1.0 if i % 2 else 0.86) for i in range(n)], seg=8).blob(P[-1], (r * 1.35, r * 1.3, r * 1.35), seg=11, rings=8))
    a = math.atan2(look[0], -look[1])
    H = Matrix.Translation(P[-1]) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(r / 0.05, 4)
    if eyes == 'open':
        d('white', lambda q: into(q, lambda s: [s.blob(V(e * 0.025, -0.052, 0.022), (0.021, 0.014, 0.023), seg=8, rings=5) for e in (-1, 1)], H))
        d('black', lambda q: into(q, lambda s: [s.blob(V(e * 0.023, -0.065, 0.02), (0.01, 0.006, 0.012), seg=6, rings=4) for e in (-1, 1)], H))
    else:
        d('black', lambda q: into(q, lambda s: [s.box(V(e * 0.026 - 0.014, -0.066, 0.012), V(e * 0.026 + 0.014, -0.058, 0.019)) for e in (-1, 1)], H))
    d('black', lambda q: into(q, lambda s: s.blob(V(0, -0.062, -0.018), (0.018, 0.008, 0.009), seg=7, rings=4), H))
    return lambda m2, fn: d(m2, lambda q: into(q, fn, H))


def ground(x, y):
    return R.host_at(GROUND, x, y)


def stand(name, m, x, y, half, h, look, turn=0.0, host=0, z=GZ, **k):
    """A thing on the ground."""
    return on(ground(x, y) if host == 0 else host, name, m, V(x, y, z + GAP), half, h, look, turn, **k)


def up(name, m, px, look, mc=0.0, bev=0.0, fr=None):
    """A part of the excavator: px are its boxes for the screws (x0, x1, y0, y1, z0, z1), look(shape) draws it, both in the frame U."""
    fr = fr or U
    f = Fine()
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


def us(p, c, n, force=False, mc=0.0):
    scr(p, U @ V(*c), U3 @ Vector(n), force, mc)


def ua(p, c, n=Z, mc=0.0):
    anchor(p if not isinstance(p, str) else PARTS[p], U @ V(*c), U3 @ Vector(n), mc)


def uwords(p, m, s, o, n, h, **k):
    return words(p, m, s, U @ V(*o), U3 @ Vector(n), h, **k)


# ===================================================================== the ground =====================================================================
def nook(i, name, m, u, half, h, look, turn=0, deep=0.42, **k):
    """A thing in burrow i of the clay: u along it, deep from its back wall. Its screw is in front."""
    fr, v0, t0 = HOLES[i]
    c = fr @ V(u, 0, deep)
    c.z = v0 + GAP
    t = t0 + turn
    k.setdefault('at', (0, -half[1], 0.18))
    k.setdefault('n', -Y)
    p, d = on(None, name, m, c, half, h, look, t, **k)
    d.w = lambda m2, s, o, sz, **kw: words(p, m2, s, at_(c, t) @ Vector(o), at_(V(0, 0, 0), t).to_3x3() @ -Y, sz, **kw)
    return p, d


def into_burrow(p, fr, hu):
    """Lamps along the back wall, and roots that hang down."""
    r = random.Random(int(hu * 1000))
    P, _ = K.flowing([V(u, 0.3 - 0.07 * math.cos(3 * PI * u / hu) + 0.02, 0.06) for u in K.span(-hu * 0.72, hu * 0.72, 7)], 0.01, 2)
    deco(p, 'dark', into(Shape(), lambda q: q.tube(P, [0.008] * len(P), seg=4), fr))
    deco(p, 'lamp', into(Shape(), lambda q: [q.blob(V(u, 0.24 - 0.07 * math.cos(3 * PI * u / hu), 0.08), (0.03, 0.042, 0.03), seg=8, rings=6) for u in K.span(-hu * 0.6, hu * 0.6, 5)], fr))
    q = Shape()
    for _ in range(6):
        u, w = r.uniform(-hu * 0.7, hu * 0.7), r.uniform(0.15, 0.6)
        q.tube([V(u, 0.49, w), V(u + 0.03, 0.42, w + 0.02), V(u + r.uniform(-0.05, 0.05), 0.36 - r.uniform(0, 0.08), w)], [0.02, 0.013, 0.003], seg=5)
    deco(p, 'soil_b', into(Shape(), lambda s: s.bm.from_mesh(mesh_of(q)), fr))


def buried(p, fr, key):
    """What the ground keeps, on a face without a burrow: fr has x along the face, y up and z out."""
    d = lambda m, fn: deco(p, m, into(Shape(), fn, fr))  # noqa: E731
    k = {(0, 0): 0, (0, 2): 1, (2, 0): 2, (2, 2): 3}[key]
    if k == 0:                                  # an ammonite and its small neighbour
        for x, y, s in ((-0.25, 0.1, 1.0), (0.42, -0.3, 0.5)):
            P = [V(x + s * 0.034 * t * math.cos(t), y + s * 0.034 * t * math.sin(t), 0.0) for t in K.span(1.0, 4.4 * PI / 1.7, 26)]
            d('fossil', lambda q: q.tube(P, [s * (0.02 + 0.0024 * i) for i in range(len(P))], seg=7))  # noqa: B023
    elif k == 1:                                # a good bone, and the toy car somebody has been looking for
        d('fossil', lambda q: q.tube([V(-0.62, 0.0, 0), V(-0.2, 0.12, 0)], [0.045, 0.045], seg=8) and [q.blob(V(x, y, 0), (0.065, 0.065, 0.04), seg=9, rings=6) for x, y in ((-0.66, 0.05), (-0.63, -0.06), (-0.19, 0.18), (-0.15, 0.07))])
        d('red', lambda q: K.sb(K.sb(q, 0.18, 0.62, -0.32, -0.2, -0.05, 0.04, 0.03), 0.28, 0.52, -0.21, -0.1, -0.05, 0.03, 0.03))
        d('stripe', lambda q: [q.cyl(V(x, -0.33, 0.02), 0.055, 0.06, axis=Z, seg=12) for x in (0.28, 0.52)])
    elif k == 2:                                # a pipe that ends nowhere, with somebody in it
        d('concrete_b', lambda q: K.turned(q, [(0.15, -0.1), (0.24, -0.1), (0.24, 0.07), (0.15, 0.07)], V(0.1, 0.12, 0), axis=Z, seg=22))
        d('black', lambda q: q.cyl(V(0.1, 0.12, -0.01), 0.155, 0.03, axis=Z, seg=18))
        d('frog', lambda q: q.blob(V(0.1, 0.07, 0.03), (0.1, 0.085, 0.05), seg=12, rings=8).blob(V(0.05, 0.15, 0.04), (0.036,) * 3, seg=9, rings=6).blob(V(0.15, 0.15, 0.04), (0.036,) * 3, seg=9, rings=6))
        d('white', lambda q: [q.blob(V(x, 0.155, 0.066), (0.022, 0.022, 0.014), seg=8, rings=5) for x in (0.05, 0.15)])
        d('black', lambda q: [q.blob(V(x, 0.155, 0.079), (0.011, 0.012, 0.006), seg=6, rings=4) for x in (0.05, 0.15)])
        d('steel', lambda q: q.cyl(V(-0.62, -0.32, 0.0), 0.09, 0.2, axis=Y, seg=14).cyl(V(-0.62, -0.2, 0.0), 0.095, 0.02, axis=Y, seg=14))
    else:                                       # an old boot, a tile and a teapot
        d('car_b', lambda q: K.blend(q, [(V(-0.42, 0.12, 0), (0.09, 0.16, 0.05)), (V(-0.32, -0.04, 0), (0.17, 0.075, 0.05))], 0.045))
        d('hut', lambda q: q.blob(V(0.42, -0.22, 0), (0.15, 0.13, 0.05), seg=14, rings=9).blob(V(0.42, -0.07, 0), (0.03, 0.03, 0.03), seg=8, rings=6).tube([V(0.54, -0.24, 0), V(0.64, -0.2, 0), V(0.68, -0.1, 0)], [0.04, 0.03, 0.022], seg=7))
        d('hut', lambda q: K.torus(q, V(0.26, -0.21, 0), 0.07, 0.018, axis=Z, seg=16, ring=6))


def earth():
    xs, ys = (-GX, XA, XB, GX), (-GY, YA, YB, GY)
    for (x0, x1, y0, y1), p in R.slabs(B, 'foundation', (-GX, 0.0, GX), (-GY, 0.0, GY), G0, G1).items():
        for u, w in ((1.62, 1.15), (1.62, -1.15), (-1.62, 1.2)):
            scr(p, V((x0 + x1) / 2 + u, (y0 + y1) / 2 + w, G0), -Z, True)
        for s in p.children:
            if s.name.startswith('screw'):
                s['force'] = 1
        # seen from below: somebody has walked here on tiptoe
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        loud = (x0 < 0) == (y0 < 0)
        if loud:
            decal(deco(p, 'cream', K.letters(Shape(), 'SSST', K.frame(V(xm - 0.68, ym - 0.02, G0 - 0.052), X, -Y, -Z), 0.44, 0.02, 0.003, 1.05, curve=2)))
        q = Shape()
        for k in range(5):
            x, y = xm - 1.95 + 0.36 * k + (1.9 if loud else 0), ym + (-1.32 if loud else 0.0) + 0.09 * (-1) ** k
            for a in (-0.6, 0.0, 0.6, PI):
                K.bar(q, V(x, y, G0 - 0.056), V(x + math.cos(a) * 0.17, y + math.sin(a) * 0.17, G0 - 0.056), 0.035, 0.012, side=V(-math.sin(a), math.cos(a), 0))
        deco(p, 'cream', q)
    lo = G1 + 0.006
    e = 0.004
    v0, v1, dp = 0.72, 1.72, 0.82
    for j in range(3):
        for i in range(3):
            a, b, c, d = xs[i] + e * (i > 0), xs[i + 1] - e * (i < 2), ys[j] + e * (j > 0), ys[j + 1] - e * (j < 2)
            if i == j == 1:
                continue
            f = Fine()
            side = {0: 0, 2: 2}.get(j, 3 if i == 0 else 1)
            L = (b - a) if side in (0, 2) else (d - c)
            fr = K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], side, lo, GR, 0.32, L - 0.32, v0, v1, dp, step=0.082, even=True)
            smooth_burrow(f, fr, (L - 0.64) / 2, (v1 - v0) / 2, dp)
            p = part('soil', 'soil', f)
            SOIL[xs[i], xs[i + 1], ys[j], ys[j + 1]] = p
            HOLES[i, j] = (fr, v0, {0: 0, 1: 90, 2: 180, 3: -90}[side])
            for s2, o, ex, ln, n in ((0, V(a, c, 0), X, b - a, -Y), (1, V(b, c, 0), Y, d - c, X), (2, V(b, d, 0), -X, b - a, Y), (3, V(a, d, 0), -Y, d - c, -X)):
                if not {0: j == 0, 1: i == 2, 2: j == 2, 3: i == 0}[s2]:
                    continue
                sk = (lambda u, z, ln=ln: 0.2 < u < ln - 0.2) if s2 == side else None
                K.soil_face(B, p, o, ex, ln, n, lo, GR, RND, sk)
                for u, z, mc in (((0.16, 0.9, 0), (ln - 0.16, 1.2, 0.1)) if s2 == side else ((0.7, 1.25, 0), (ln - 0.7, 0.95, 0.1))):
                    if s2 != side:
                        scr(p, o + ex * u + V(0, 0, z), n, not mc, mc)
                if s2 != side:
                    buried(p, K.frame(o + ex * ln / 2 + V(0, 0, 1.2), ex, Z, ex.cross(Z)), (i, j))
            into_burrow(p, fr, (L - 0.64) / 2)
            if i == 1 or j == 1:                # nothing beside the burrow: above it
                n = fr.to_3x3() @ Z
                o = fr @ V(0, 0, dp)
                for s in (-1, 1):
                    q = o + (fr.to_3x3() @ X) * s * (L / 2 - 0.165)
                    scr(p, V(q.x, q.y, 0.63 if s < 0 else 0.64), n, s < 0, 0.0)
            anchor(p, V((a + b) / 2 + (0.5 if i == 0 else 0), (c + d) / 2 + (0.35 if j < 2 else -0.35), GR), Z)
            for (x0, x1, y0, y1), h in list(R_FOUND().items()):
                if x0 < (a + b) / 2 + 0.3 < x1 and y0 < (c + d) / 2 + 0.3 < y1:
                    anchor(h, V((a + b) / 2 + 0.3, (c + d) / 2 + 0.3, G1), Z, 0.1)
    # the ground itself: grass at the edges, the site in the middle, and the ditch
    gy = (-GY, YA, YB, GY)
    for j in range(3):
        cut = (-GX, XA, XB, DX, GX) if j < 2 else (-GX, XA, XB, GX)
        for i, (x0, x1) in enumerate(zip(cut, cut[1:])):
            a, b, c, d = x0 + e * (i > 0), x1 - e * (i < len(cut) - 2), gy[j] + e * (j > 0), gy[j + 1] - e * (j < 2)
            wet = j < 2 and i == 3
            z1 = GZ - 0.07 if wet else GZ
            m = 'water' if wet else 'mud'
            f = bx(a, b, c, d, GR + GAP, z1, 0.42)
            p = part('ditch' if wet else 'ground', m if not wet else 'teal', f, bev=0.02)
            GROUND[x0, x1, gy[j], gy[j + 1]] = p
            if wet:
                continue
            for u, w, mc in FREE[i, j]:
                scr(p, V(u, w, z1), Z, not mc, mc)


FOUND = {}
# where nothing stands on the ground
FREE = {(0, 0): ((-2.5, -3.3, 0.1), (-3.62, -3.35, 0.2)), (1, 0): ((-0.4, -3.42, 0.1), (-1.2, -1.75, 0.2)), (2, 0): ((3.05, -3.3, 0.1), (3.1, -2.4, 0.2)), (0, 1): ((-2.6, 0.3, 0.1), (-3.3, 1.1, 0.2)),
        (1, 1): ((-1.25, 1.0, 0.1),), (2, 1): ((3.2, -0.9, 0.1), (3.2, 0.6, 0.2)), (0, 2): ((-3.9, 3.36, 0.1),), (1, 2): ((-0.07, 2.3, 0.1), (-1.3, 2.15, 0.2)), (2, 2): ((2.9, 1.6, 0.1),)}


def R_FOUND():
    if not FOUND:
        for o in bpy.data.objects:
            if o.name.startswith('foundation') and o.parent is None and o.type == 'MESH':
                xs = [o.matrix_world @ Vector(c) for c in o.bound_box]
                FOUND[min(v.x for v in xs), max(v.x for v in xs), min(v.y for v in xs), max(v.y for v in xs)] = o
    return FOUND


def turf():
    """Grass along the edges, prints of the tracks, puddles and planks."""
    r = random.Random(4)
    for (x0, x1, y0, y1), p in GROUND.items():
        if x0 == DX:
            q = Shape()
            for _ in range(16):
                a, b = r.uniform(x0 + 0.2, x1 - 0.3), r.uniform(y0 + 0.1, y1 - 0.1)
                R.quad(q, [V(a, b, GZ - 0.066), V(a + 0.16, b - 0.02, GZ - 0.066), V(a + 0.3, b, GZ - 0.066), V(a + 0.14, b + 0.02, GZ - 0.066)], Z)
            decal(deco(p, 'white', q))
            q = Shape()
            for x, w in ((x0 + 0.004, 0.13), (x1 - 0.12, 0.116)):
                boxes(q, (x, x + w, y0 + 0.005, y1 - 0.005, GR + 0.02, GZ + 0.02), bev=0.02)
            deco(p, 'grass', q)
            t, pads = Shape(), Shape()
            for _ in range(12):
                x, y = r.choice((x0 + r.uniform(0.02, 0.18), x1 - r.uniform(0.04, 0.16))), r.uniform(y0 + 0.1, y1 - 0.1)
                for k in range(3):
                    dx, dy = r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05)
                    h = r.uniform(0.3, 0.62)
                    t.tube([V(x + dx, y + dy, GZ - 0.05), V(x + dx * 2, y + dy * 2, GZ + h * 0.6), V(x + dx * 3.4, y + dy * 3.4, GZ + h)], [0.014, 0.012, 0.003], seg=4)
            deco(p, 'reed', t)
            for _ in range(5):
                x, y, w = r.uniform(x0 + 0.35, x1 - 0.35), r.uniform(y0 + 0.2, y1 - 0.2), r.uniform(0.09, 0.14)
                pads.prism([V(x + w * math.cos(k), y + w * math.sin(k), GZ - 0.066) for k in (0.3 + 0.42 * i for i in range(14))] + [V(x, y, GZ - 0.066)], Z * 0.014)
            deco(p, 'leaf', pads)
            continue
        g, t = Shape(), Shape()
        spots = []
        edges = [e for e, on_ in ((0, x0 == -GX), (1, y0 == -GY), (2, y1 == GY), (3, x1 == GX)) if on_]
        for ed in edges:                       # a ragged strip of grass along the outer edge
            a0, a1 = (y0, y1) if ed in (0, 3) else (x0, x1)
            n = max(4, round((a1 - a0) / 0.22))
            P, Q = [], []
            for k in range(n + 1):
                u = a0 + 0.006 + (a1 - a0 - 0.012) * k / n
                w = r.uniform(0.2, 0.42)
                for L, dd, zz in ((P, 0.0, 0.03), (Q, w, 0.012)):
                    e = dd or -0.014
                    L.append({0: V(-GX + e, u, GZ + zz), 3: V(GX - e, u, GZ + zz), 1: V(u, -GY + e, GZ + zz), 2: V(u, GY - e, GZ + zz)}[ed])
            for k in range(n):
                quad = [P[k], P[k + 1], Q[k + 1], Q[k]]
                R.quad(g, quad, Z)
                a, b = P[k], P[k + 1] + {0: X, 3: -X, 1: Y, 2: -Y}[ed] * 0.05
                g.box(V(min(a.x, b.x), min(a.y, b.y), GZ - 0.05 + 0.007 * (k % 3)), V(max(a.x, b.x), max(a.y, b.y), GZ + 0.029), 0)
            for _ in range(round((a1 - a0) * 2.6)):
                u, dd = r.uniform(a0 + 0.1, a1 - 0.1), r.uniform(0.04, 0.24)
                spots.append({0: V(-GX + dd, u, GZ), 3: V(GX - dd, u, GZ), 1: V(u, -GY + dd, GZ), 2: V(u, GY - dd, GZ)}[ed])
        if g.bm.faces:
            decal(deco(p, 'grass', g))
            K.tufts(t, spots, r, h=(0.08, 0.2), blades=4, w=0.016)
            deco(p, 'leaf', t)
        else:
            t.bm.free()
        q = Shape()                            # where it has driven
        for s in (-1, 1):
            for k in range(26):
                o = V(2.6 - k * 0.2, s * 0.98, 0.003)
                P = [U @ (o + V(dx, dy, 0)) for dx, dy in ((-0.045, -0.27), (0.045, -0.27), (0.045, 0.27), (-0.045, 0.27))]
                if all(x0 + 0.06 < v.x < x1 - 0.06 and y0 + 0.06 < v.y < y1 - 0.06 for v in P):
                    R.quad(q, P, Z)
        for _ in range(7):
            x, y, w = r.uniform(x0 + 0.5, x1 - 0.5), r.uniform(y0 + 0.5, y1 - 0.5), r.uniform(0.1, 0.24)
            R.quad(q, [V(x + w * math.cos(t_) * r.uniform(0.8, 1.2), y + w * 0.6 * math.sin(t_), GZ + 0.004) for t_ in (2 * PI * k / 10 for k in range(10))], Z)
        decal(deco(p, 'mud_b', q))


# ===================================================================== the Grutto 7 =====================================================================
def undercarriage():
    for s in (-1, 1):
        y = s * 0.98
        L, h = 1.72, 0.9

        def side(o, n=7):                      # the outline of the track, o inwards
            r_ = h / 2 - o
            return [(L - h / 2 + r_ * math.sin(t), h / 2 + 0.01 + r_ * math.cos(t)) for t in (PI * k / n for k in range(n + 1))] + [(-L + h / 2 - r_ * math.sin(t), h / 2 + 0.01 - r_ * math.cos(t)) for t in (PI * k / n for k in range(n + 1))]

        def look(q):
            q.prism([V(x, y - 0.27, z) for x, z in side(0.03)], Y * 0.54)  # noqa: B023
        f = Fine()
        f.px.prism([U @ V(x, y - 0.3, z) for x, z in side(0.0, 3)], U3 @ (Y * 0.6))
        f.look(lambda q: into(q, look, U))
        p = part('track', 'rubber', f)
        PARTS['track', s] = p
        q = Shape()
        P = side(0.0, 7)
        n_ = len(P)
        per = [0.0]
        for k in range(n_):
            a, b = P[k], P[(k + 1) % n_]
            per.append(per[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
        N = 40
        for m in range(N):
            t = per[-1] * m / N
            k = max(i for i in range(n_) if per[i] <= t)
            a, b = P[k], P[(k + 1) % n_]
            u = (t - per[k]) / max(1e-6, per[k + 1] - per[k])
            c = V(a[0] + (b[0] - a[0]) * u, 0, a[1] + (b[1] - a[1]) * u)
            ex = V(b[0] - a[0], 0, b[1] - a[1]).normalized()
            fr = K.frame(V(c.x, y, c.z), ex, Y, ex.cross(Y))
            q.box(V(-0.062, -0.3, -0.03), V(0.062, 0.3, 0.012), 0, fr)
        deco(p, 'shoe', into(Shape(), lambda sh, q=q: sh.bm.from_mesh(mesh_of(q)), U))
        us(p, (0.3, y + s * 0.3, 0.82), Y * s, False, 0.1)
        us(p, (-0.3, y + s * 0.3, 0.82), Y * s, True)
        # wheels, and the frame with the rollers
        for x, nm in ((1.22, 'sprocket'), (-1.22, 'idler')):
            f = Fine()
            c = V(x, y + s * (0.3 + GAP), 0.46)
            f.px.cyl(U @ (c + Y * s * 0.07), 0.33, 0.14, axis=U3 @ Y, seg=14)
            if nm == 'sprocket':
                f.look(lambda q: into(q, lambda sh: K.gear(sh, c + Y * s * 0.06, Y, 0.3, 14, 0.1, 0.05), U))  # noqa: B023
            else:
                f.look(lambda q: into(q, lambda sh: sh.cyl(c + Y * s * 0.05, 0.33, 0.1, axis=Y, seg=24, bev=0.02), U))  # noqa: B023
            w = part(nm, 'digger_b', f)
            deco(w, 'stripe', into(Shape(), lambda sh: sh.cyl(c + Y * s * 0.07, 0.17, 0.135, axis=Y, seg=16), U))  # noqa: B023
            us(w, c + Y * s * 0.14, Y * s, True)
            ua(p, (x, y + s * 0.3, 0.46), Y * s)
        y0, y1 = sorted((y + s * (0.3 + GAP), y + s * 0.44))
        g, d = up('track_frame', 'digger', [(-0.78, 0.78, y0, y1, 0.3, 0.66)], None)
        d('shoe', lambda q: [q.cyl(V(x, (y0 + y1) / 2, 0.23), 0.1, 0.13, axis=Y, seg=12) for x in K.span(-0.62, 0.62, 4)])  # noqa: B023
        us(g, (0.56 if s < 0 else -0.56, y + s * 0.44, 0.48), Y * s, True)
        ua(p, (0.0, y + s * 0.3, 0.48), Y * s)
        uwords(g, 'stripe', 'GRUTTO', (-0.17 * -s, y + s * 0.441, 0.48) if s > 0 else (-0.17, y + s * 0.441, 0.48), Y * s, 0.17)
        anchor(ground(*(U @ V(0.4, y, 0)).xy), U @ V(0.4, y, 0), Z)
    p, d = up('carbody', 'digger_b', [(-0.75, 0.75, -0.66, 0.66, 0.32, 0.8)], None)
    us(p, (-0.75, 0.2, 0.56), -X, True)
    us(p, (0.75, -0.2, 0.56), X, False)
    ua(p, (0, 0, 0.8))
    f = Fine()
    f.px.cyl(U @ V(0, 0, 0.807 + 0.095), 0.7, 0.19, seg=16)
    f.look(lambda q: into(q, lambda s: K.gear(s, V(0, 0, 0.9), Z, 0.66, 40, 0.18, 0.04), U))
    p = part('slew_ring', 'iron', f)
    PARTS['slew_ring'] = p
    for x in (-0.35, 0.42):
        ua(p, (x, 0, 0.997))


def mesh_of(q):
    me = bpy.data.meshes.new('tmp')
    q.bm.to_mesh(me)
    q.bm.free()
    return me


def pane(name, m, x0, x1, y0, y1, z0, z1, sill, head=0.1, bar=0.07, mid=None, fr=None, posts=()):
    """A wall of the cab with a window in it: a plain wall to the screws."""
    along = x1 - x0 > y1 - y0

    def look(q):
        a0, a1 = (x0, x1) if along else (y0, y1)
        cut = lambda u0, u1, za, zb: boxes(q, (u0, u1, y0, y1, za, zb) if along else (x0, x1, u0, u1, za, zb), bev=0.015)  # noqa: E731
        cut(a0, a1, z0, z0 + sill)
        cut(a0, a1, z1 - head, z1)
        cut(a0, a0 + bar, z0 + sill - 0.02, z1 - head + 0.02)
        cut(a1 - bar, a1, z0 + sill - 0.02, z1 - head + 0.02)
        if mid:
            cut(a0, a1, mid - 0.025, mid + 0.025)
        for u in posts:
            cut(u - 0.03, u + 0.03, z0 + sill - 0.02, z1 - head + 0.02)
    p, d = up(name, m, [(x0, x1, y0, y1, z0, z1)], look, fr=fr)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    d('glass', lambda q: q.box(V(x0 + 0.03, ym - 0.012, z0 + sill - 0.01), V(x1 - 0.03, ym + 0.012, z1 - head + 0.01), 0) if along else q.box(V(xm - 0.012, y0 + 0.03, z0 + sill - 0.01), V(xm + 0.012, y1 - 0.03, z1 - head + 0.01), 0))
    return p, d


CX0, CX1, CY0, CY1, CZ0, CZ1 = -1.5, -0.12, -1.2, -0.2, 1.207, 2.95     # the cab
EZ = 2.42                                                               # the top of the engine's sides


def upper():
    for k, (a, b) in enumerate(((-1.52, 0.1), (0.107, 1.8))):
        p, d = up('platform', 'stripe', [(a, b, -1.22, 1.22, 1.007, 1.2)], None)
        PARTS['platform', k] = p
        for s in (-1, 1):
            us(p, (((-1.2, -0.8), (1.0, 1.0))[k][s > 0], s * 1.22, 1.1), Y * s, s < 0, 0 if s < 0 else 0.1)
        ua(p, (-0.62 if k == 0 else 0.6, -0.75 if k == 0 else 0, 1.2))
    # the cab
    t = 0.14
    p, d = pane('cab_door', 'digger', CX0 + t + GAP, CX1, CY0, CY0 + t, CZ0, CZ1 - GAP, 0.52, mid=2.2)
    us(p, (-0.42, CY0, 1.46), -Y, True)
    d('stripe', lambda q: q.box(V(-0.36, CY0 - 0.05, 2.0), V(-0.3, CY0 + 0.01, 2.36), 0.01))
    uwords(p, 'stripe', '7', (-0.73, CY0 - 0.001, 1.46), -Y, 0.3)
    p, d = pane('cab_front', 'digger', CX0, CX0 + t, CY0, CY1, CZ0, CZ1 - GAP, 0.36)
    us(p, (CX0, -0.7, 1.39), -X, True)
    d('stripe', lambda q: q.tube([V(CX0 - 0.02, -0.7, 1.6), V(CX0 - 0.02, -0.5, 2.1)], [0.014, 0.01], seg=5).box(V(CX0 - 0.03, -0.62, 2.08), V(CX0 - 0.005, -0.3, 2.12), 0.004))
    p, d = pane('cab_side', 'digger', CX0 + t + GAP, CX1, CY1 - t, CY1, CZ0, CZ1 - GAP, 0.52)
    us(p, (-0.36, CY1, 2.66), Y, True)
    us(p, (-0.36, CY1, 1.5), Y, False)
    p, d = pane('cab_back', 'digger', CX1 - t, CX1, CY0 + t + GAP, CY1 - t - GAP, CZ0, CZ1 - GAP, 1.28)
    us(p, (CX1, -0.87, 2.76), X, True)
    p, d = up('cab_roof', 'digger', [(CX0 - 0.16, CX1 + 0.04, CY0 - 0.05, CY1 + 0.05, CZ1, CZ1 + 0.15)], lambda q: K.sb(q, CX0 - 0.16, CX1 + 0.04, CY0 - 0.05, CY1 + 0.05, CZ1, CZ1 + 0.15, 0.05))
    us(p, (-0.35, -1.0, CZ1 + 0.15), Z, True)
    d('stripe', lambda q: q.box(V(-1.2, -0.95, CZ1 + 0.12), V(-0.6, -0.45, CZ1 + 0.165), 0.02))
    d('lamp', lambda q: [q.cyl(V(CX0 - 0.17, y, CZ1 + 0.07), 0.05, 0.04, axis=X, seg=12) for y in (-1.0, -0.4)])
    ua(p, (-0.95, -0.7, CZ1 + 0.15))
    # the driver. He hasn't breathed out since Tuesday
    p, d = up('driver', 'navy', [(-0.86, -0.42, -0.9, -0.5, CZ0, 2.62)], lambda q: K.sb(K.sb(q, -0.84, -0.44, -0.88, -0.52, 1.5, 1.6, 0.04), -0.5, -0.4, -0.88, -0.52, 1.5, 2.15, 0.04))
    d('iron', lambda q: q.cyl(V(-0.64, -0.7, 1.36), 0.09, 0.29, seg=12).cyl(V(-0.64, -0.7, 1.23), 0.18, 0.03, seg=16))
    hum = U @ at_(V(-0.64, -0.7, 1.63), -90, 1.75)
    top = K.human(B, p, hum, 'orange', 'down', 4, 'denim', 'hair', 'skin', ((-0.17, -0.17, 0.1), (0.02, -0.135, 0.335)), 'short')
    h = lambda m, fn: deco(p, m, into(Shape(), fn, top))  # noqa: E731
    h('white', lambda q: q.blob(V(0, 0.005, 0.445), (0.098, 0.1, 0.06), seg=14, rings=8).cyl(V(0, -0.015, 0.44), 0.115, 0.012, seg=16))
    h('pink', lambda q: [q.blob(V(e * 0.055, -0.06, 0.37), (0.035, 0.03, 0.035), seg=9, rings=6) for e in (-1, 1)])
    h('yellow', lambda q: [q.box(V(e * 0.06 - 0.016, -0.1, 0.02), V(e * 0.06 + 0.016, 0.095, 0.27), 0.004) for e in (-1, 1)])
    us(p, (-0.62, -0.7, 2.62), Z, True)
    p, d = up('levers', 'stripe', [(-1.33, -1.0, -0.9, -0.5, CZ0, 1.68)], lambda q: q.box(V(-1.3, -0.86, CZ0), V(-1.04, -0.54, 1.55), 0.03))
    d('steel', lambda q: [q.cyl(V(-1.14, y, 1.62), 0.012, 0.2, axis=V(0.3, 0, 1), seg=6) for y in (-0.8, -0.6)])
    d('red', lambda q: q.blob(V(-1.11, -0.8, 1.74), (0.035,) * 3, seg=8, rings=6))
    d('black', lambda q: q.blob(V(-1.11, -0.6, 1.74), (0.035,) * 3, seg=8, rings=6))
    d('white', lambda q: q.lathe([(0.045, 1.55), (0.05, 1.65), (0.04, 1.65), (0.0, 1.57)], V(-1.24, -0.7, 0), seg=12))
    us(p, (-1.08, -0.7, 1.68), Z, True)


def engine():
    """The hamsters have a day off."""
    x0, x1 = -0.05, 1.77
    p, d = up('engine', 'iron', [(0.15, 0.95, -0.36, 0.75, 1.207, 2.1)], lambda q: boxes(q, (0.15, 0.95, -0.36, 0.75, 1.25, 1.75), (0.25, 0.85, -0.26, 0.65, 1.74, 2.0), bev=0.04))
    d('red', lambda q: boxes(q, (0.3, 0.8, -0.2, 0.6, 1.98, 2.08), bev=0.03))
    d('steel', lambda q: [q.cyl(V(0.55, y, 2.1), 0.05, 0.06, seg=10) for y in (-0.05, 0.45)] and [q.tube([V(0.15, y, 1.9), V(0.05, y, 1.85), V(0.03, y, 1.5), V(0.16, y, 1.42)], [0.035] * 4, seg=7) for y in (-0.2, 0.05, 0.3, 0.55)])
    d('orange', lambda q: q.cyl(V(0.98, 0.2, 1.6), 0.2, 0.06, axis=X, seg=18))
    us(p, (0.55, 0.2, 2.1), Z, True)
    # their wheel, which turns the engine
    c = V(1.36, -0.74, 1.72)
    r = 0.42

    def look(q):
        for y in (-0.2, 0.2):
            K.hoop(q, [(r - 0.04, -0.02), (r, -0.02), (r, 0.02), (r - 0.04, 0.02)], c + Y * y, axis=Y, seg=24)
        K.spokes(q, c + Y * 0.2, Y, r - 0.02, 6, 0.03, 0.03)
        boxes(q, (1.0, 1.72, -1.0, -0.48, 1.207, 1.27))
    p, d = up('hamster_wheel', 'steel', [(1.0, 1.72, -1.0, -0.48, 1.207, 2.17)], look)
    d('digger', lambda q: [K.bar(q, c + V(r * math.sin(a), -0.19, r * math.cos(a)), c + V(r * math.sin(a), 0.19, r * math.cos(a)), 0.05, 0.012, side=V(math.cos(a), 0, -math.sin(a))) for a in (2 * PI * k / 18 for k in range(18))])
    for e, m in ((-1, 'hamster'), (1, 'hamster')):      # asleep, head to tail
        o = c + V(e * 0.13, -0.04, -0.23 + 0.0)
        d(m, lambda q: K.blend(q, [(o + V(0, 0, 0), (0.15, 0.13, 0.11)), (o + V(e * 0.12, -0.06, 0.05), (0.08, 0.08, 0.075))], 0.036))  # noqa: B023
        d('pink', lambda q: q.blob(o + V(e * 0.14, -0.145, 0.045), (0.014, 0.012, 0.012), seg=6, rings=4).blob(o + V(e * 0.09, -0.06, 0.135), (0.025, 0.014, 0.028), seg=7, rings=5).blob(o + V(e * 0.18, -0.04, 0.12), (0.025, 0.014, 0.028), seg=7, rings=5))  # noqa: B023
        d('black', lambda q: [q.box(o + V(e * 0.12 + k * 0.04 - 0.014, -0.14, 0.065), o + V(e * 0.12 + k * 0.04 + 0.014, -0.125, 0.071)) for k in (-1, 1)])  # noqa: B023
    d('blue', lambda q: K.blend(q, [(c + V(0, -0.05, -0.2), (0.2, 0.14, 0.07))], 0.045))
    us(p, (1.36, -0.74, 2.17), Z, True)
    p, d = up('card_table', 'wood', [(0.42, 0.86, -1.0, -0.6, 1.207, 1.6)], lambda q: q.cyl(V(0.64, -0.8, 1.42), 0.17, 0.03, seg=18).cyl(V(0.64, -0.8, 1.31), 0.03, 0.2, seg=8))
    d('white', lambda q: [q.box(V(0.56 + 0.05 * k, -0.86 + 0.03 * k, 1.436), V(0.6 + 0.05 * k, -0.8 + 0.03 * k, 1.442)) for k in range(3)])
    for e in (-1, 1):
        o = V(0.64 + e * 0.17, -0.74, 1.33)
        d('hamster', lambda q: K.blend(q, [(o, (0.08, 0.08, 0.11)), (o + V(-e * 0.02, -0.03, 0.15), (0.075, 0.075, 0.07))], 0.034))  # noqa: B023
        d('black', lambda q: q.blob(o + V(-e * 0.05, -0.1, 0.165), (0.011,) * 3, seg=6, rings=4).blob(o + V(e * 0.012, -0.105, 0.165), (0.011,) * 3, seg=6, rings=4))  # noqa: B023
        d('pink', lambda q: [q.blob(o + V(-e * 0.02 + k * 0.05, 0.0, 0.215), (0.022, 0.012, 0.024), seg=7, rings=5) for k in (-1, 1)])  # noqa: B023
        d('paper', lambda q: q.box(o + V(-e * 0.1 - 0.025, -0.11, 0.05), o + V(-e * 0.1 + 0.025, -0.1, 0.12), 0))  # noqa: B023
    us(p, (0.64, -0.8, 1.6), Z, True)
    # the sides: one door is open, or they'd have no daylight
    p, d = up('side_panel', 'digger', [(x0, 0.28, -1.21, -1.07, 1.207, EZ)], None)
    us(p, (0.115, -1.21, 2.15), -Y, True)
    d('stripe', lambda q: [q.box(V(0.0, -1.222, 1.4 + 0.09 * k), V(0.23, -1.2, 1.445 + 0.09 * k), 0) for k in range(5)])
    for (a, b), nm in (((x0, 0.84), 'side_panel'), ((0.847, x1), 'side_panel')):
        p, d = up(nm, 'digger', [(a, b, 1.07, 1.21, 1.207, EZ)], None)
        us(p, (b - 0.36 if a < 0.5 else a + 0.34, 1.21, 2.24), Y, True)
        us(p, (a + 0.32 if a < 0.5 else b - 0.2, 1.21, 1.42), Y, False)
        if a < 0.5:
            d('stripe', lambda q: [q.box(V(0.05, 1.2, 1.5 + 0.1 * k), V(0.5, 1.222, 1.55 + 0.1 * k), 0) for k in range(4)])
        else:
            uwords(p, 'stripe', '7', (1.32, 1.211, 1.86), Y, 0.5)
    p, d = up('top_rail', 'digger_b', [(0.287, x1, -1.21, -1.07, EZ - 0.14, EZ)], None)
    us(p, (1.0, -1.21, EZ - 0.07), -Y, True)
    # the hood
    for k, (a, b) in enumerate(((x0 - 0.02, 0.86), (0.867, x1))):
        p, d = up('hood', 'digger', [(a, b, -1.22, 1.22, EZ + GAP, EZ + 0.16)], lambda q: K.sb(q, a, b, -1.22, 1.22, EZ + GAP, EZ + 0.16, 0.05))  # noqa: B023
        PARTS['hood', k] = p
        d('stripe', lambda q: [q.box(V(a + 0.14, y - 0.025, EZ + 0.15), V(b - 0.14, y + 0.025, EZ + 0.172), 0) for y in ((0.1, 0.25, 0.4, 0.55) if k == 0 else (-0.05, 0.1, 0.25))])  # noqa: B023
        us(p, ((a + b) / 2, 0.92, EZ + 0.16), Z, True)
        us(p, ((a + b) / 2, -0.98, EZ + 0.16), Z, False, 0.1)
        ua(p, ((a + b) / 2, -0.42, EZ + 0.16))
    ua('engine', (0.36, 0.2, 2.1), Z, 0.4)
    # the counterweight
    P = lambda o: [(1.78, -1.2 + o), (2.02, -1.2 + o), (2.2 - o, -0.92), (2.28 - o, -0.4), (2.28 - o, 0.4), (2.2 - o, 0.92), (2.02, 1.2 - o), (1.78, 1.2 - o)]  # noqa: E731
    f = Fine()
    f.px.box(V(1.78, -1.2, 1.1), V(2.26, 1.2, EZ + 0.1), 0, U)
    f.look(lambda q: into(q, lambda s: K.loft(s, [[V(x, y, z) for x, y in P(o)] for z, o in ((1.1, 0.12), (1.2, 0.0), (EZ - 0.02, 0.0), (EZ + 0.1, 0.1))], smooth=False, ends=True), U))
    p = part('counterweight', 'digger_b', f)
    PARTS['counterweight'] = p
    uwords(p, 'stripe', 'GRUTTO', (2.281, 0, 2.0), X, 0.27)
    uwords(p, 'stripe', 'ZWAAR', (2.281, 0, 1.52), X, 0.13)
    for y in (-0.62, 0.62):
        us(p, (2.262, y, 1.55), X, y < 0)
    q = Shape()
    into(q, lambda s: [s.cyl(V(2.25, y, 1.55), 0.13, 0.05, axis=X, seg=16) for y in (-0.62, 0.62)], U)
    deco(p, 'digger_b', q)
    q = Shape()
    into(q, lambda s: [s.box(V(2.05, y - 0.12, 2.42), V(2.16, y + 0.12, 2.5), 0.01) for y in (-0.8, 0.8)], U)
    deco(p, 'red', q)
    # the exhaust wears a tea cosy
    p, d = up('exhaust', 'steel', [(1.42, 1.76, 0.5, 0.84, EZ + 0.16 + GAP, 3.3)], lambda q: q.cyl(V(1.59, 0.67, 2.9), 0.07, 0.62, seg=12).cyl(V(1.59, 0.67, EZ + 0.19), 0.15, 0.05, seg=16))
    ua(PARTS['hood', 1], (1.59, 0.67, EZ + 0.16))
    d('red', lambda q: q.lathe([(0.13, 2.95), (0.17, 2.98), (0.165, 3.12), (0.11, 3.24), (0.03, 3.28)], V(1.59, 0.67, 0), seg=16))
    d('white', lambda q: [K.torus(q, V(1.59, 0.67, z), r_, 0.018, seg=16, ring=5) for z, r_ in ((3.0, 0.165), (3.08, 0.165))] and q.blob(V(1.59, 0.67, 3.26), (0.06, 0.06, 0.05), seg=9, rings=6))
    us(p, (1.59, 0.67, 3.3), Z, True)
    # tools on the other side
    p, d = up('tool_box', 'digger_b', [(-1.48, -0.12, 0.72, 1.21, 1.207, 1.78)], None)
    d('stripe', lambda q: boxes(q, (-1.0, -0.6, 1.2, 1.235, 1.5, 1.56)))
    us(p, (-1.3, 1.21, 1.42), Y, True)
    us(p, (-0.3, 1.21, 1.42), Y, False)
    ua(p, (-0.55, 0.96, 1.78))
    ua(PARTS['platform', 0], (-0.8, 0.96, 1.2))


def seg_part(name, m, a, b, w0, w1, y0, y1, look=None):
    """A straight piece of the arm from a to b (x, z), w0 to w1 across, between y0 and y1."""
    a, b = V(a[0], 0, a[1]), V(b[0], 0, b[1])
    ex = (b - a).normalized()
    fr = U @ K.frame(a, ex, Y, ex.cross(Y))
    L = (b - a).length
    f = Fine()
    f.px.box(V(0, y0, -max(w0, w1) / 2), V(L, y1, max(w0, w1) / 2), 0, fr)
    f.look(lambda q: into(q, look or (lambda s: s.prism([V(0, y0, -w0 / 2), V(L, y0, -w1 / 2), V(L, y0, w1 / 2), V(0, y0, w0 / 2)], Y * (y1 - y0), 0.03)), fr))
    p = part(name, m, f)
    PARTS[name] = p

    def d(m2, fn, paint=False):
        o = deco(p, m2, into(Shape(), fn, fr))
        return decal(o) if paint else o
    d.fr, d.L = fr, L
    return p, d


BY_ = 0.27                                            # the middle of the arm
A, KN, T = (-0.95, 1.62), (-2.05, 4.35), (-3.62, 5.0)
S0, S1 = (-3.42, 5.52), (-4.12, 1.82)


def arm():
    y0, y1 = BY_ - 0.2, BY_ + 0.2
    p, d = up('boom_foot', 'stripe', [(-1.3, -0.62, BY_ - 0.34, BY_ + 0.34, 1.207, 1.6)], lambda q: boxes(q, (-1.3, -0.62, BY_ - 0.34, BY_ + 0.34, 1.207, 1.6), bev=0.04))
    d('stripe', lambda q: [q.prism([V(-1.25, y, 1.4), V(-0.65, y, 1.4), V(-0.78, y, 1.82), V(-1.12, y, 1.82)], Y * 0.08) for y in (BY_ - 0.33, BY_ + 0.25)])
    us(p, (-1.3, BY_, 1.4), -X, True)
    p, d = seg_part('boom', 'digger', A, KN, 0.34, 0.62, y0, y1)
    PARTS['boom'] = p
    for u, s, mc in ((0.55, -1, 0), (0.55, 1, 0), (0.25, -1, 0.1)):
        scr(p, d.fr @ V(d.L * u + 0.15, BY_ + s * 0.2, -0.1), U3 @ (Y * s), not mc, mc)
    p, d = seg_part('boom_upper', 'digger', (KN[0] - 0.08, KN[1] + 0.045), (T[0] - 0.17, T[1] + 0.07), 0.6, 0.34, y0, y1)
    for s in (-1, 1):
        words(p, 'stripe', 'GRUTTO 7', d.fr @ V(d.L * 0.47, BY_ + s * 0.201, 0.0), U3 @ (Y * s), 0.136, tilt=22.5 * s)
        ua('boom_upper', (T[0] + 0.02, BY_ + s * 0.2, T[1]), Y * s)
    # the lugs of the ram on top
    deco(p, 'digger', into(Shape(), lambda q: [q.prism([V(-2.32, y, 4.55), V(-1.82, y, 4.42), V(-1.85, y, 5.0), V(-2.03, y, 5.03)], Y * 0.05, 0.01) for y in (BY_ - 0.17, BY_ + 0.12)], U))
    for s in (-1, 1):                          # the knee
        c = V(KN[0] - 0.02, BY_ + s * (0.2 + GAP + 0.07), KN[1] - 0.02)
        f = Fine()
        f.px.cyl(U @ c, 0.36, 0.14, axis=U3 @ Y, seg=14)
        f.look(lambda q: into(q, lambda sh: sh.cyl(c, 0.36, 0.13, axis=Y, seg=26, bev=0.03), U))  # noqa: B023
        k = part('knee', 'digger_b', f)
        us(k, c + Y * s * 0.07, Y * s, True)
        ua('boom' if s < 0 else 'boom_upper', c - Y * s * 0.07 + (V(0.12, 0, -0.14) if s < 0 else V(-0.17, 0, 0.12)) - Y * s * GAP, Y * s)
    # the rams
    def ram(name, a, b, y, r, n=None, at=0.3):
        def look(q):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            q.cyl(V(L * max(0.6, at + 0.05) / 2, y, 0), r, L * max(0.6, at + 0.05), axis=X, seg=14).cyl(V(0.0, y, 0), r * 1.1, 0.16, axis=Y, seg=12)
        p, d = seg_part(name, 'digger_b', a, b, 0.24, 0.24, y - 0.09, y + 0.09, look)
        d('chrome', lambda q: q.cyl(V(d.L * 0.8, y, 0), r * 0.55, d.L * 0.4, axis=X, seg=10))
        d('iron', lambda q: q.cyl(V(d.L, y, 0), r * 0.95, 0.17, axis=Y, seg=12).cyl(V(d.L * max(0.6, at + 0.05), y, 0), r * 1.12, 0.06, axis=X, seg=14))
        s = n or (1 if y > BY_ else -1)
        q = d.fr @ V(d.L * at, y + s * 0.09, 0)
        d('digger_b', lambda k: k.cyl(V(d.L * at, y + s * 0.05, 0), 0.12, 0.076, axis=Y, seg=14))
        scr(p, q, U3 @ (Y * s), True)
        return p, d
    for s in (-1, 1):
        ram('boom_ram', (-1.24, 1.5), (-1.98, 3.72), BY_ + s * 0.31, 0.085, at=0.62)
    ram('stick_ram', (-1.95, 4.95), (-3.3, 5.56), BY_, 0.085, n=-1)
    ram('bucket_ram', (-3.93, 4.85), (-4.32, 1.9), BY_, 0.075, n=-1, at=0.2)
    p, d = seg_part('stick', 'digger', S0, S1, 0.3, 0.26, y0 + 0.02, y1 - 0.02, lambda q: q.prism([V(x, y0 + 0.02, z) for x, z in ((0, -0.12), (0.62, -0.26), (3.76, -0.12), (3.76, 0.12), (0.62, 0.2), (0, 0.12))], Y * 0.36, 0.03))
    for s, u, mc in ((-1, 0.53, 0), (1, 0.45, 0), (-1, 0.74, 0.1)):
        scr(p, d.fr @ V(d.L * u, BY_ + s * 0.18, 0), U3 @ (Y * s), not mc, mc)
    for s in (-1, 1):                          # the pin between boom and stick
        c = V(T[0] + 0.02, BY_ + s * (0.2 + GAP + 0.07), T[1])
        f = Fine()
        f.px.cyl(U @ c, 0.24, 0.14, axis=U3 @ Y, seg=12)
        f.look(lambda q: into(q, lambda sh: sh.cyl(c, 0.24, 0.13, axis=Y, seg=22, bev=0.03), U))  # noqa: B023
        k = part('elbow', 'stripe', f)
        us(k, c + Y * s * 0.07, Y * s, True)
    # the bucket. Its teeth have corks on them
    zb, zr = 0.42, 1.3
    x0, x1 = -4.3, -3.02
    w = 0.62
    prof = [(-4.24, zr + 0.12), (-4.3, 0.95), (-4.2, 0.62), (-3.98, 0.45), (-3.7, 0.42), (-3.35, 0.55), (-3.05, 0.86), (-2.9, 1.08)]

    def look(q):
        inn = [(-4.1, zr + 0.12), (-4.15, 0.97), (-4.07, 0.71), (-3.92, 0.59), (-3.68, 0.56), (-3.42, 0.67), (-3.14, 0.93), (-2.9, 1.12)]
        K.slab_into(q.bm, [[V(x, BY_ - w + 2 * w * t, z) for t in (0, 0.5, 1)] for x, z in prof], [[V(x, BY_ - w + 2 * w * t, z) for t in (0, 0.5, 1)] for x, z in inn])
        for s in (-1, 1):
            q.prism([V(x, BY_ + s * w - 0.04, z) for x, z in prof + [(-3.0, 1.18), (-3.35, zr)]], Y * 0.08)
        for y in (BY_ - 0.24, BY_ + 0.16):
            q.prism([V(-4.3, y, 1.2), V(-4.1, y, 1.42), V(-3.92, y, 1.95), V(-4.12, y, 2.04), V(-4.5, y, 1.9), V(-4.42, y, 1.3)], Y * 0.08)
    p, d = up('bucket', 'digger_b', [(-4.3, -3.1, BY_ - w, BY_ + w, zb, 0.6), (-4.32, -4.12, BY_ - w, BY_ + w, 0.6, 1.4), (-4.2, -3.05, BY_ - w - 0.04, BY_ - w + 0.04, 0.6, 1.25), (-4.2, -3.05, BY_ + w - 0.04, BY_ + w + 0.04, 0.6, 1.25)], look)
    d('steel', lambda q: q.prism([V(x, BY_ - w, z) for x, z in ((-2.98, 1.02), (-2.86, 1.12), (-2.9, 1.17), (-3.02, 1.07))], Y * 2 * w) and [K.bar(q, V(-2.98, y, 1.05), V(-2.68, y, 1.27), 0.11, 0.07) for y in K.span(BY_ - 0.5, BY_ + 0.5, 4)])
    d('wood', lambda q: [q.cyl(V(-2.66, y, 1.29), 0.085, 0.14, axis=V(0.8, 0, 0.6), r2=0.075, seg=10) for y in K.span(BY_ - 0.5, BY_ + 0.5, 4)])
    for s in (-1, 1):
        us(p, (-3.7, BY_ + s * (w + 0.04), 0.8), Y * s, True)
    ua(p, (-3.68, BY_, 0.6))
    # she
    p, d = up('nest', 'straw', [(-4.02, -3.36, BY_ - 0.42, BY_ + 0.42, 0.6 + GAP, 0.98)], nest_look)
    d('egg', lambda q: [q.blob(V(-3.7 + x, BY_ + y, 1.0), (0.09, 0.09, 0.12), seg=12, rings=8) for x, y in ((0.24, -0.23), (0.27, 0.05), (0.2, 0.27))])
    d('dark', lambda q: [q.blob(V(-3.7 + x + 0.07 * math.cos(a), BY_ + y + 0.07 * math.sin(a), 1.02 + z), (0.018, 0.018, 0.02), seg=5, rings=4) for x, y in ((0.24, -0.23), (0.27, 0.05), (0.2, 0.27)) for a, z in ((-1.2, 0.03), (0.1, 0.0), (0.9, 0.05), (-0.4, 0.06))])
    # the fifth egg is a rubber duck. She doesn't mind
    M = U @ Matrix.Translation((-3.66, BY_ - 0.42, 0.93))
    dd = lambda m, fn, *a, **k: deco(p, m, into(Shape(), fn, M))  # noqa: E731
    K.duck(dd, 0.8, (0, 0, 0), 'duck', -40)
    us(p, (-3.46, BY_ - 0.05 + 0.4, 0.98), Z, False, 0.3)
    c = U @ V(-3.78, BY_ + 0.02, 0.98 + GAP)
    p, d = birdie('lapwing', 'kievit', c, 62, 1.7, PARTS['nest'], nod=-4, sit=True, top=0.5)
    PARTS['lapwing'] = p


def nest_look(q):
    r = random.Random(8)
    c = V(-3.7, BY_, 0.78)
    q.lathe([(0.2, 0.6 + GAP), (0.36, 0.68), (0.42, 0.86), (0.36, 0.95), (0.2, 0.84), (0.0, 0.82)], V(c.x, c.y, 0), seg=18)
    for _ in range(70):
        a, z = r.uniform(0, 2 * PI), r.uniform(0.66, 0.96)
        e, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), r.uniform(-0.4, 0.4))
        o = V(c.x, c.y, z) + e * (0.36 + 0.05 * (z - 0.6) * 3)
        K.bar(q, o - t * 0.16, o + t * 0.16 + e * 0.03, 0.02, 0.014)


# ===================================================================== birds =====================================================================
def bird(style, turn=0.0, nod=0.0, wings=None, eyes='open', sit=False):
    """A bird that stands up straight, about 0.62 high, looking to -y (as in cuckooclock.py): look(shape), bits(d) and the frame of its head."""
    head, hr = (V(0, -0.1, 0.5), 0.085) if style != 'grutto' else (V(0, -0.1, 0.66), 0.072)
    lift = -0.12 if sit else 0.0
    H = Matrix.Translation(head + V(0, 0, lift)) @ Matrix.Rotation(turn * D2R, 4, 'Z') @ Matrix.Rotation(nod * D2R, 4, 'X')
    wing = wings or ((-0.16, 0.14, 0.17), (0.16, 0.14, 0.17))

    def look(q):
        body = [(V(0, 0.04, 0.24 + lift), (0.13, 0.17, 0.13)), (V(0, -0.05, 0.36 + lift), (0.08, 0.08, 0.1))]
        if style == 'grutto':
            body.append((V(0, -0.08, 0.52), (0.05, 0.05, 0.12)))
        K.blend(q, body, 0.036)
        into(q, lambda s: s.blob(V(0, 0, 0), (hr * 1.02, hr * 1.05, hr), seg=14, rings=9), H)
        for e, t in zip((-1, 1), wing):
            a, t = V(e * 0.1, -0.02, 0.34 + lift), Vector(t) + V(0, 0, lift)
            q.tube([a, a.lerp(t, 0.55), t], [0.05, 0.062, 0.018], seg=7)
        q.prism([V(-0.035, 0.14, 0.2 + lift), V(0.035, 0.14, 0.2 + lift), V(0.05, 0.32, 0.2 + lift), V(-0.05, 0.32, 0.2 + lift)], V(0, 0.0, 0.028))

    def bits(d):
        h = lambda mm, fn, *a: d(mm, lambda q: into(q, fn, H), *a)  # noqa: E731
        if style == 'lapwing':
            d('white', lambda q: q.blob(V(0, -0.03, 0.2 + lift), (0.11, 0.115, 0.11), seg=12, rings=8))
            h('white', lambda q: [q.blob(V(e * 0.05, -0.02, -0.008), (0.044, 0.06, 0.04), seg=9, rings=6) for e in (-1, 1)])
            d('black', lambda q: q.blob(V(0, -0.075, 0.37 + lift), (0.075, 0.062, 0.07), seg=11, rings=7))
            h('black', lambda q: q.blob(V(0, -0.005, 0.045), (0.07, 0.078, 0.05), seg=11, rings=7).tube(*K.flowing([V(0, 0.05, 0.07), V(0, 0.13, 0.1), V(0, 0.2, 0.17), V(0, 0.22, 0.24)], [0.02, 0.014, 0.01, 0.003], 3), seg=5))
        else:
            d('white', lambda q: q.blob(V(0, -0.01, 0.17), (0.105, 0.13, 0.085), seg=12, rings=8))
        if eyes == 'open':
            h('white', lambda q: [q.blob(V(e * hr * 0.62, -hr * 0.72, 0.018), (0.021, 0.014, 0.023), seg=8, rings=5) for e in (-1, 1)])
            h('black', lambda q: [q.blob(V(e * hr * 0.64, -hr * 0.86, 0.018), (0.012, 0.009, 0.015), seg=7, rings=5) for e in (-1, 1)])
        ln = 0.075 if style == 'lapwing' else 0.3
        h('black' if style == 'lapwing' else 'beak', lambda q: q.cyl(V(0, -hr * 0.9 - ln / 2, -0.012 - ln * 0.08), 0.02, ln, axis=V(0, -1, -0.16), r2=0.005, seg=7))
        if not sit:
            d('orange', lambda q: [q.cyl(V(e * 0.05, 0.0, 0.06), 0.011, 0.13, seg=6).blob(V(e * 0.05, -0.035, 0.01), (0.03, 0.055, 0.011), seg=7, rings=4) for e in (-1, 1)])
    return look, bits, H


def birdie(name, m, c, turn=0.0, k=1.0, host=None, at=None, n=Z, base=0.0, mc=0.0, top=0.6, **kw):
    """A bird() as a part, like R.pet(): d(material, fn) draws around its feet at k = 1, raw=True around its base."""
    body, bits, H = bird({'kievit': 'lapwing', 'grutto': 'grutto'}[m], **kw)
    M = Matrix.Translation((0, 0, base)) @ Matrix.Scale(k, 4)
    p, d = on(host, name, m, c, (0.17 * k, 0.165 * k), base + top * k, lambda q: into(q, body, M), turn, mc=mc, at=at if at is not None else (0, 0, base + top * k), n=n)

    def dk(m2, fn, paint=False, raw=False):
        return d(m2, fn if raw else (lambda q: into(q, fn, M)), paint)
    bits(dk)
    dk.head = H
    return p, dk


# ===================================================================== the building site =====================================================================
W0 = Matrix.Identity(4)


def wall(name, m, *b, look=None, **k):
    """A part of the site itself: like up(), but in the world."""
    return up(name, m, [b] if not isinstance(b[0], tuple) else list(b), look, fr=W0, **k)


def helmet(d, m='yellow', k=1.0, dy=0.0, dz=0.0):
    hd(d, m, lambda q: q.blob(V(0, dy + 0.005, 0.075 + dz), (0.098 * k, 0.1 * k, 0.062 * k), seg=14, rings=8).cyl(V(0, dy - 0.012, 0.066 + dz), 0.115 * k, 0.012, seg=18))


def bobble(d, m, m2='white', dz=0.0):
    hd(d, m, lambda q: q.lathe([(0.105, 0.045 + dz), (0.115, 0.06 + dz), (0.1, 0.12 + dz), (0.05, 0.17 + dz), (0.0, 0.18 + dz)], seg=14))
    hd(d, m2, lambda q: K.torus(q, V(0, 0, 0.055 + dz), 0.108, 0.02, seg=16, ring=5).blob(V(0, 0, 0.19 + dz), (0.035,) * 3, seg=8, rings=6))


def scarf(d, m, z=0.38):
    d(m, lambda q: K.torus(q, V(0, 0.0, z), 0.088, 0.028, seg=16, ring=6).tube([V(0.05, -0.085, z - 0.01), V(0.07, -0.115, z - 0.09), V(0.075, -0.115, z - 0.17)], [0.026, 0.028, 0.03], seg=6))


def slippers(d, m='pink'):
    d(m, lambda q: [q.blob(V(e * 0.066, -0.055, 0.034), (0.056, 0.092, 0.042), seg=9, rings=6) for e in (-1, 1)])
    d('white', lambda q: [q.blob(V(e * 0.066, -0.115, 0.072), (0.02, 0.02, 0.018), seg=7, rings=5) for e in (-1, 1)])


def vest(d, m='orange', m2='yellow'):
    d(m, lambda q: K.hoop(q, [(0.112, 0.1), (0.13, 0.12), (0.124, 0.22), (0.098, 0.32), (0.088, 0.32), (0.11, 0.2)], V(0, 0.008, 0), seg=18))
    d(m2, lambda q: K.hoop(q, [(0.128, 0.17), (0.133, 0.17), (0.131, 0.205), (0.124, 0.205)], V(0, 0.008, 0), seg=18))


def badger(name, c, turn=0.0, k=1.0, host=None, hat='yellow', arms=((-0.15, -0.1, 0.22), (0.15, -0.1, 0.22)), at=None, n=Z, mc=0.0):
    """A badger in a helmet, like the ones at the station: 0.6 high on its hind legs."""
    M = Matrix.Scale(k, 4)

    def look(q):
        K.blend(q, [(V(0, 0.02, 0.18), (0.13, 0.115, 0.17)), (V(0, 0, 0.33), (0.09, 0.08, 0.08))], 0.036)
        for e, a in zip((-1, 1), arms):
            u = V(e * 0.085, 0, 0.32)
            q.tube([u, u.lerp(Vector(a), 0.5) - Z * 0.02, Vector(a)], [0.042, 0.036, 0.032], seg=7).blob(Vector(a), (0.036,) * 3, seg=7, rings=5)
        for e in (-1, 1):
            q.blob(V(e * 0.066, -0.045, 0.028), (0.048, 0.085, 0.031), seg=9, rings=5)
        q.blob(V(0, 0.14, 0.1), (0.045, 0.08, 0.04), seg=8, rings=5)
    p, d0 = on(host, name, 'fur', c, (0.17 * k, 0.165 * k), 0.6 * k, lambda q: into(q, look, M), turn, at=at if at is not None else (0, 0, 0.6 * k), n=n, mc=mc)

    def d(m2, fn, paint=False):
        return d0(m2, lambda q: into(q, fn, M), paint)
    d.head = Matrix.Translation((0, -0.01, 0.46))
    d('white', lambda q: K.blend(q, [(V(0, 0, 0.455), (0.1, 0.095, 0.085)), (V(0, -0.105, 0.43), (0.042, 0.08, 0.04))], 0.03))
    d('black', lambda q: [q.tube([V(e * 0.03, -0.165, 0.45), V(e * 0.056, -0.085, 0.485), V(e * 0.07, -0.01, 0.52)], [0.013, 0.025, 0.026], seg=7) for e in (-1, 1)] and q.blob(V(0, -0.19, 0.44), (0.02, 0.015, 0.015), seg=7, rings=5))
    d('white', lambda q: [q.blob(V(e * 0.05, -0.1, 0.5), (0.008,) * 3, seg=5, rings=4) for e in (-1, 1)])
    d('fur', lambda q: [q.blob(V(e * 0.09, 0.02, 0.51), (0.026, 0.016, 0.028), seg=7, rings=5) for e in (-1, 1)])
    if hat:
        helmet(d, hat, dz=0.012)
    vest(d)
    return p, d


def bricks(p, o, ex, n, w, h, holes=(), top=None, m='mortar', bw=0.3, bh=0.13):
    """Mortar between bricks on a face from o along ex: holes (u0, u1, z0, z1) and all above top(u) are left out."""
    o, ex, n = Vector(o) + Vector(n) * 0.004, Vector(ex), Vector(n)
    q = Shape()
    inside = lambda u, z: not any(a < u < b and c < z < e for a, b, c, e in holes) and (top is None or z < top(u))  # noqa: E731

    def line(u0, u1, z0, z1):
        if inside((u0 + u1) / 2, (z0 + z1) / 2):
            R.quad(q, [o + ex * a + Z * b for a, b in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))], n)
    rows = round(h / bh)
    bh = h / rows
    for r in range(rows):
        N = max(1, round(w / (bw / 2)))
        for k in range(N):
            if r:
                line(w * k / N, w * (k + 1) / N, r * bh - 0.007, r * bh + 0.007)
            if k and k % 2 == r % 2:
                line(w * k / N - 0.007, w * k / N + 0.007, r * bh, (r + 1) * bh)
    decal(deco(p, m, q))


HX0, HX1, HY0, HY1 = -4.42, -1.72, 1.55, 3.05          # the house
F0 = GZ + GAP + 0.12
F1 = F0 + 1.4
F2 = F1 + GAP + 0.13
T_ = 0.16


def house():
    """Number 7. Not finished, already lived in."""
    p, d = wall('house_floor', 'concrete', HX0 - 0.05, HX1 + 0.05, HY0 - 0.05, HY1, GZ + GAP, F0)
    scr(p, V(-2.0, HY0 + 0.32, F0), Z, True)
    anchor(ground(-3.1, 2.6), V(-3.1, 2.6, GZ), Z)
    anchor(ground(-3.1, 2.6), V(-2.3, 2.0, GZ), Z, 0.2)
    d('wood', lambda q: [q.box(V(HX0 + 0.18 + 0.2 * k, HY0 + 0.2, F0 - 0.01), V(HX0 + 0.37 + 0.2 * k, HY1 - 0.18, F0 + 0.006)) for k in range(7)])
    z0 = F0 + GAP
    # the back wall, with a window
    w0, w1, a, b = -3.55, -2.6, z0 + 0.5, z0 + 1.2
    p, d = wall('house_back', 'brick', HX0, HX1, HY1 - T_, HY1, z0, F1, look=lambda q: boxes(q, (HX0, w0, HY1 - T_, HY1, z0, F1), (w1, HX1, HY1 - T_, HY1, z0, F1), (w0, w1, HY1 - T_, HY1, z0, a), (w0, w1, HY1 - T_, HY1, b, F1)))
    bricks(p, V(HX1, HY1, z0), -X, Y, HX1 - HX0, F1 - z0, [(HX1 - w1, HX1 - w0, a - z0, b - z0)])
    d('frame', lambda q: boxes(q, (w0, w1, HY1 - 0.12, HY1 + 0.02, a, a + 0.06), (w0, w1, HY1 - 0.12, HY1 - 0.02, b - 0.06, b), (w0, w0 + 0.06, HY1 - 0.12, HY1 - 0.02, a, b), (w1 - 0.06, w1, HY1 - 0.12, HY1 - 0.02, a, b), (-3.1, -3.05, HY1 - 0.1, HY1 - 0.04, a, b)))
    d('glass', lambda q: q.box(V(w0 + 0.05, HY1 - 0.08, a + 0.05), V(w1 - 0.05, HY1 - 0.06, b - 0.05)))
    d('wall', lambda q: boxes(q, (HX0 + T_, w0, HY1 - T_ - 0.012, HY1 - T_ + 0.002, z0, F1 - 0.01), (w1, HX1 - T_, HY1 - T_ - 0.012, HY1 - T_ + 0.002, z0, F1 - 0.01), (w0, w1, HY1 - T_ - 0.012, HY1 - T_ + 0.002, z0, a), (w0, w1, HY1 - T_ - 0.012, HY1 - T_ + 0.002, b, F1 - 0.01)))
    d('teal', lambda q: [q.prism([V(x + e * 0.0, HY1 - T_ - 0.03, b + 0.06), V(x + e * 0.24, HY1 - T_ - 0.03, b + 0.06), V(x + e * 0.12, HY1 - T_ - 0.03, a - 0.02), V(x, HY1 - T_ - 0.03, a - 0.02)], V(0, 0.015, 0)) for x, e in ((w0 - 0.04, 1), (w1 + 0.04, -1))])
    scr(p, V(-4.1, HY1, z0 + 0.72), Y, True)
    scr(p, V(-2.12, HY1, z0 + 0.72), Y, False)
    # the left wall
    p, d = wall('house_side', 'brick', HX0, HX0 + T_, HY0 + T_ + GAP, HY1 - T_ - GAP, z0, F1)
    bricks(p, V(HX0, HY1 - T_, z0), -Y, -X, HY1 - HY0 - 2 * T_, F1 - z0)
    d('wall', lambda q: q.box(V(HX0 + T_ - 0.002, HY0 + T_ + 0.02, z0), V(HX0 + T_ + 0.012, HY1 - T_ - 0.02, F1 - 0.01)))
    scr(p, V(HX0, 2.0, z0 + 0.4), -X, True)
    scr(p, V(HX0, 2.62, z0 + 0.4), -X, False)
    # the right wall, with a hatch in it for the tea
    a, b, c, e = 2.05, 2.55, z0 + 0.55, z0 + 1.05
    p, d = wall('house_side', 'brick', HX1 - T_, HX1, HY0 + 0.4, HY1 - T_ - GAP, z0, F1, look=lambda q: boxes(q, (HX1 - T_, HX1, HY0 + 0.4, a, z0, F1), (HX1 - T_, HX1, b, HY1 - T_ - GAP, z0, F1), (HX1 - T_, HX1, a, b, z0, c), (HX1 - T_, HX1, a, b, e, F1)))
    bricks(p, V(HX1, HY0 + 0.4, z0), Y, X, HY1 - T_ - HY0 - 0.4, F1 - z0, [(a - HY0 - 0.4, b - HY0 - 0.4, c - z0, e - z0)])
    d('frame', lambda q: boxes(q, (HX1 - 0.18, HX1 + 0.1, a - 0.04, b + 0.04, c - 0.05, c), (HX1 - 0.17, HX1 + 0.015, a, a + 0.05, c, e), (HX1 - 0.17, HX1 + 0.015, b - 0.05, b, c, e), (HX1 - 0.17, HX1 + 0.015, a, b, e - 0.05, e)))
    d('red', lambda q: q.cyl(V(HX1 + 0.05, 2.22, c + 0.05), 0.04, 0.1, seg=10))
    d('white', lambda q: q.lathe([(0.03, 0), (0.05, 0.08), (0.042, 0.08), (0.0, 0.02)], V(HX1 + 0.05, 2.4, c), seg=10))
    scr(p, V(HX1 - 0.08, HY0 + 0.4, z0 + 0.95), -Y, True)
    # the front wall, half laid, with a finished front door in it
    steps = ((0.0, 0.42, 1.17), (0.42, 0.78, 0.91), (0.78, 1.12, 0.65), (1.9, 2.3, 0.39), (2.3, 2.7, 0.26))
    for nm, S_ in (('house_front', steps[:3]), ('house_front', steps[3:])):
        p, d = wall(nm, 'brick', *[(HX0 + a, HX0 + b, HY0, HY0 + T_, z0, z0 + h) for a, b, h in S_])
        u0 = S_[0][0]
        bricks(p, V(HX0 + u0, HY0, z0), X, -Y, S_[-1][1] - u0, 1.17, top=lambda u, S_=S_, u0=u0: next((h for a, b, h in S_ if a <= u + u0 <= b), 0))
        d('mortar', lambda q: [q.box(V(HX0 + a + 0.01, HY0 + 0.02, z0 + h - 0.01), V(HX0 + b - 0.01, HY0 + T_ - 0.02, z0 + h + 0.014), 0.006) for a, b, h in S_[1:]])  # noqa: B023
        if u0 == 0:
            scr(p, V(HX0 + 0.22, HY0, z0 + 0.8), -Y, True)
            d('brick_b', lambda q: q.box(V(HX0 + 0.5, HY0 + 0.01, z0 + 0.92), V(HX0 + 0.76, HY0 + 0.15, z0 + 1.04), 0.01))
        else:
            scr(p, V(HX0 + 2.12, HY0, z0 + 0.19), -Y, True)
    xm = HX0 + 1.51
    p, d = wall('front_door', 'frame', (xm - 0.36, xm + 0.36, HY0 - 0.02, HY0 + 0.14, z0, z0 + 1.3), look=lambda q: boxes(q, (xm - 0.36, xm - 0.28, HY0 - 0.02, HY0 + 0.14, z0, z0 + 1.3), (xm + 0.28, xm + 0.36, HY0 - 0.02, HY0 + 0.14, z0, z0 + 1.3), (xm - 0.36, xm + 0.36, HY0 - 0.02, HY0 + 0.14, z0 + 1.2, z0 + 1.3), bev=0.01))
    d('hut', lambda q: q.box(V(xm - 0.28, HY0 + 0.02, z0 + 0.01), V(xm + 0.28, HY0 + 0.09, z0 + 1.2), 0.012))
    d('gold', lambda q: q.blob(V(xm + 0.2, HY0 - 0.01, z0 + 0.62), (0.03,) * 3, seg=8, rings=6).box(V(xm - 0.12, HY0, z0 + 0.42), V(xm + 0.12, HY0 + 0.03, z0 + 0.49), 0.005))
    d('leaf', lambda q: K.torus(q, V(xm, HY0 - 0.005, z0 + 0.92), 0.1, 0.03, axis=Y, seg=16, ring=6))
    words(p, 'cream', '7', V(xm, HY0 + 0.019, z0 + 0.93), -Y, 0.12)
    d('stripe', lambda q: q.box(V(xm - 0.26, HY0 - 0.3, F0 - GAP - 0.005), V(xm + 0.26, HY0 - 0.06, F0 + 0.02 - GAP)))
    scr(p, V(xm - 0.12, HY0 - 0.02, z0 + 0.22), -Y, True)
    # who lives there
    fl = PARTS['house_floor']
    p, d = pet('hedgehog_at_home', 'hedgehog', V(-3.72, 2.3, F0 + GAP), 28, 1.05, fl, arms=((-0.09, -0.16, 0.24), (0.09, -0.16, 0.24)), look_=0, nod=8, base=0.12, mc=0)
    d('plum', lambda q: K.sb(K.sb(K.sb(q, -0.24, 0.24, -0.14, 0.22, 0, 0.13, 0.04), -0.24, 0.24, 0.12, 0.26, 0.05, 0.66, 0.06), -0.27, -0.17, -0.14, 0.2, 0.05, 0.33, 0.04), raw=True)
    d('plum', lambda q: K.sb(q, 0.17, 0.27, -0.14, 0.2, 0.05, 0.33, 0.04), raw=True)
    d('paper', lambda q: [q.box(V(-0.12 if e < 0 else 0.0, -0.19, 0.2), V(0.0 if e < 0 else 0.12, -0.175, 0.36), ) for e in (-1, 1)])
    slippers(d, 'red')
    p, d = on(fl, 'floor_lamp', 'stripe', V(-4.05, 2.68, F0 + GAP), (0.165, 0.165), 1.05, lambda q: q.cyl(V(0, 0, 0.015), 0.12, 0.03, seg=16).cyl(V(0, 0, 0.45), 0.014, 0.85, seg=6), at=(0, -0.165, 0.92), n=-Y)
    d('yellow', lambda q: q.lathe([(0.17, 0.78), (0.1, 1.05), (0.09, 1.05), (0.158, 0.78)], seg=18))
    d('lamp', lambda q: q.blob(V(0, 0, 0.87), (0.05,) * 3, seg=8, rings=6))
    p, d = on(fl, 'moving_boxes', 'wood', V(-2.35, 2.5, F0 + GAP), (0.27, 0.22), 0.78, lambda q: boxes(q, (-0.27, 0.27, -0.2, 0.2, 0, 0.36), (-0.2, 0.2, -0.21, 0.18, 0.37, 0.68), bev=0.01), 8, at=(-0.02, -0.22, 0.52), n=-Y)
    d('cream', lambda q: boxes(q, (-0.272, 0.272, -0.04, 0.04, 0.1, 0.365), (-0.035, 0.035, -0.1, 0.182, 0.45, 0.685)))
    d('green', lambda q: q.cyl(V(-0.02, 0, 0.72), 0.09, 0.12, r2=0.11, seg=12))
    d('leaf', lambda q: [K.leaf(q, V(-0.02 + 0.06 * math.cos(a), 0.06 * math.sin(a), 0.86), V(math.cos(a), math.sin(a), 1.5) * 0.09, V(-math.sin(a), math.cos(a), 0) * 0.045) for a in (0, 1.3, 2.5, 3.8, 5.1)])
    num(p, V(-2.35, 2.5, F0 + GAP), 8, 'STIL SPUL', V(-0.06, -0.201, 0.24), 0.075, 'black')


def house_up():
    """The first floor: somebody couldn't wait for the walls of the bathroom."""
    y0 = HY0 + 0.3
    p, d = wall('first_floor', 'concrete', HX0 - 0.05, HX1 + 0.05, y0, HY1 + 0.03, F1 + GAP, F2)
    scr(p, V(-3.6, y0, F1 + GAP + 0.065), -Y, True)
    scr(p, V(-2.25, y0, F1 + GAP + 0.065), -Y, False)
    fl = p
    d('wood', lambda q: [q.box(V(HX0 + 0.2 + 0.19 * k, y0 + 0.03, F2 - 0.01), V(HX0 + 0.38 + 0.19 * k, HY1 - 0.17, F2 + 0.006)) for k in range(12)])
    z0 = F2 + GAP
    ym, ze, zr = (y0 + HY1) / 2, 0.8, 1.72               # the ridge, the eaves
    # the gable
    f = Fine()
    out = [V(HX0, y0, z0), V(HX0, HY1, z0), V(HX0, HY1, z0 + ze), V(HX0, ym, z0 + zr), V(HX0, y0, z0 + ze)]
    f.px.prism(out, X * T_)
    f.look(lambda q: q.prism(out, X * T_, 0.01))
    g = part('gable', 'brick', f)
    bricks(g, V(HX0, HY1, z0), -Y, -X, HY1 - y0, zr, holes=[(0.36, 0.84, 0.52, 1.0)], top=lambda u: ze - 0.05 + (zr - ze) * (1 - abs(u - (HY1 - y0) / 2) / ((HY1 - y0) / 2)) - 0.03)
    deco(g, 'frame', K.torus(Shape(), V(HX0 - 0.005, ym, z0 + 0.76), 0.2, 0.035, axis=X, seg=24, ring=6))
    deco(g, 'lamp', Shape().cyl(V(HX0 - 0.002, ym, z0 + 0.76), 0.19, 0.02, axis=X, seg=20))
    deco(g, 'frame', boxes(Shape(), (HX0 - 0.03, HX0, ym - 0.012, ym + 0.012, z0 + 0.58, z0 + 0.94), (HX0 - 0.03, HX0, ym - 0.18, ym + 0.18, z0 + 0.748, z0 + 0.772)))
    f = Shape().prism([V(HX0 + T_, y0 + 0.02, z0), V(HX0 + T_, HY1 - 0.02, z0), V(HX0 + T_, HY1 - 0.02, z0 + ze), V(HX0 + T_, ym, z0 + zr - 0.03), V(HX0 + T_, y0 + 0.02, z0 + ze)], X * 0.012)
    deco(g, 'pink', f)
    q = Shape()
    for i in range(5):
        for j in range(5):
            y, z = y0 + 0.14 + 0.22 * i, z0 + 0.14 + 0.24 * j + 0.12 * (i % 2)
            if z < z0 + ze + (zr - ze) * (1 - abs(y - ym) / (HY1 - ym)) - 0.12:
                q.blob(V(HX0 + T_ + 0.012, y, z), (0.004, 0.03, 0.03), seg=6, rings=4)
    deco(g, 'red', q)
    scr(g, V(HX0, y0 + 0.2, z0 + 0.25), -X, True)
    scr(g, V(HX0, HY1 - 0.2, z0 + 0.25), -X, False)
    # the back wall upstairs, half laid
    S_ = ((0.0, 1.0, 0.78), (1.0, 1.35, 0.65), (1.35, 1.7, 0.39), (1.7, 2.1, 0.13))
    x0 = HX0 + T_ + GAP
    p, d = wall('back_upstairs', 'brick', *[(x0 + a, x0 + b, HY1 - T_, HY1, z0, z0 + h) for a, b, h in S_])
    top = lambda u: next((h for a, b, h in S_ if a <= u <= b), 0)  # noqa: E731
    bricks(p, V(x0, HY1 - T_, z0), X, -Y, 2.1, 0.78, top=top)
    bricks(p, V(x0 + 2.1, HY1, z0), -X, Y, 2.1, 0.78, top=lambda u: top(2.1 - u))
    scr(p, V(x0 + 0.8, HY1, z0 + 0.4), Y, True)
    # the last pair of rafters, the ridge and half a roof
    xr = HX1 - 0.12
    p, d = wall('rafters', 'wood_b', (xr - 0.08, xr + 0.08, y0, HY1, z0, z0 + 0.2), (xr - 0.08, xr + 0.08, ym - 0.12, ym + 0.12, z0 + 0.2, z0 + zr), look=lambda q: [K.bar(q, V(xr, ym + e * (HY1 - ym - 0.04), z0 + ze - 0.06), V(xr, ym, z0 + zr - 0.06), 0.12, 0.1, side=X) for e in (-1, 1)] and boxes(q, (xr - 0.06, xr + 0.06, y0, y0 + 0.12, z0, z0 + ze), (xr - 0.06, xr + 0.06, HY1 - 0.12, HY1, z0, z0 + ze), (xr - 0.05, xr + 0.05, y0, HY1, z0 + ze - 0.08, z0 + ze + 0.02), (xr - 0.05, xr + 0.05, y0, HY1, z0, z0 + 0.09), (xr - 0.05, xr + 0.05, ym - 0.05, ym + 0.05, z0, z0 + zr - 0.08)))
    scr(p, V(xr + 0.08, ym, z0 + 0.45), X, True)
    zt = z0 + zr
    rd, d = wall('ridge', 'wood', HX0 + 0.0, HX1 + 0.12, ym - 0.17, ym + 0.17, zt + GAP, zt + 0.15, look=lambda q: boxes(q, (HX0, HX1 + 0.12, ym - 0.07, ym + 0.07, zt + GAP, zt + 0.13), (HX0, -3.05, ym - 0.17, ym + 0.17, zt + 0.06, zt + 0.13), bev=0.012))
    d('tile', lambda q: [q.cyl(V(HX0 + 0.1 + 0.21 * k, ym, zt + 0.09), 0.1, 0.2, axis=X, seg=12) for k in range(7)])
    scr(rd, V(-2.3, ym, zt + 0.15), Z, True)
    scr(rd, V(HX1 + 0.12, ym, zt + 0.08), X, False)
    ln = V(0, HY1 - ym + 0.03, -(zr - ze) * (HY1 - ym + 0.03) / (HY1 - ym))
    e_ = ln.normalized()
    up_ = X.cross(e_) * (1 if X.cross(e_).z > 0 else -1)
    fr = K.frame(V(HX0 - 0.03, ym + 0.17, zt + 0.02) + e_ * 0.05, X, e_, X.cross(e_))
    s = 1 if (X.cross(e_)).z > 0 else -1
    f = Fine()
    L = ln.length - 0.1
    f.px.box(V(0, 0, 0 if s > 0 else -0.14), V(1.55, L, 0.14 if s > 0 else 0), 0, fr)
    f.look(lambda q: q.box(V(0, 0, 0 if s > 0 else -0.05), V(1.55, L, 0.05 if s > 0 else 0), 0.01, fr))
    p = part('roof_tiles', 'wood_b', f)
    q = Shape()
    for r in range(6):
        for k in range(8):
            if k * 0.2 < 1.55 - 0.2 * (r % 2) * (r > 2) - 0.2 * max(0, r - 3) + 0.2:
                o = fr @ V(0.02 + 0.194 * k, 0.03 + L * r / 6, s * 0.06)
                K.bar(q, o + X * 0.09, o + X * 0.09 + e_ * (L / 6 + 0.03) + up_ * 0.02, 0.17, 0.03, side=X, bev=0.008)
    deco(p, 'tile', q)
    scr(p, fr @ V(0.8, L * 0.5, s * 0.14), up_, True)
    scr(p, fr @ V(0.25, L * 0.8, s * 0.14), up_, False)
    # the branch for the highest point, as it should be
    c = V(-4.2, ym, zt + 0.15)
    p, d = on(rd, 'may_branch', 'wood_b', c, (0.17, 0.165), 0.92, lambda q: q.cyl(V(0, 0, 0.4), 0.022, 0.8, seg=7))
    d('leaf', lambda q: [q.tube([V(0, 0, 0.12 + 0.1 * k), V(math.cos(a) * r, math.sin(a) * r, 0.16 + 0.1 * k)], [0.05, 0.012], seg=6) for k in range(7) for a, r in [(1.3 * k + 2 * PI * j / 5, 0.27 - 0.03 * k) for j in range(5)]] and q.cyl(V(0, 0, 0.84), 0.05, 0.16, r2=0.005, seg=7))
    for m2, a in (('red', 0.5), ('white', 2.6), ('blue', 4.6)):
        d(m2, lambda q: q.prism([V(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.05, 0.62), (0.3, 0.52), (0.42, 0.36), (0.36, 0.32), (0.26, 0.45), (0.05, 0.56))], V(-math.sin(a), math.cos(a), 0) * 0.014))  # noqa: B023
    # the father keeps watch from the ridge
    birdie('father', 'kievit', V(-3.12, ym, zt + 0.15 + GAP), 8, 1.35, rd, at=(0, 0.13, 0.3), n=V(0, 0.6, 0.8))
    # the bath
    c = V(-3.2, y0 + 0.34, F2 + GAP)
    p, d = on(fl, 'bath', 'white', c, (0.46, 0.25), 0.4, lambda q: K.sb(q, -0.46, 0.46, -0.24, 0.24, 0.08, 0.34, 0.09), at=(0.28, -0.25, 0.22), n=-Y)
    d('white', lambda q: [K.bar(q, a, b, 0.05, 0.05) for a, b in ((V(-0.47, -0.24, 0.36), V(0.47, -0.24, 0.36)), (V(-0.47, 0.24, 0.36), V(0.47, 0.24, 0.36)), (V(-0.47, -0.24, 0.36), V(-0.47, 0.24, 0.36)), (V(0.47, -0.24, 0.36), V(0.47, 0.24, 0.36)))])
    d('gold', lambda q: [q.blob(V(x, y, 0.04), (0.035, 0.035, 0.045), seg=8, rings=6) for x in (-0.36, 0.36) for y in (-0.16, 0.16)] and q.tube([V(-0.44, 0.0, 0.36), V(-0.44, 0, 0.55), V(-0.34, 0, 0.57), V(-0.33, 0, 0.5)], [0.018] * 4, seg=6))
    r = random.Random(3)
    foam = [(V(r.uniform(-0.38, 0.38), r.uniform(-0.17, 0.17), 0.37), r.uniform(0.05, 0.09)) for _ in range(22)]
    d('white', lambda q: [q.blob(v, (k, k, k * 0.8), seg=8, rings=6) for v, k in foam])
    body, bits, H = R.critter('bear', ((-0.2, -0.12, 0.3), (0.16, -0.17, 0.37)), False, 'shut', 'pale', 12)
    M = Matrix.Translation((0.17, 0.02, 0.16)) @ Matrix.Rotation(-60 * D2R, 4, 'Z')
    d('bear', lambda q: into(q, body, M))
    bits(lambda m2, fn, *a: d(m2, lambda q: into(q, fn, M)))
    d('yellow', lambda q: into(q, lambda s: s.blob(V(0, 0.005, 0.075), (0.098, 0.1, 0.062), seg=14, rings=8).cyl(V(0, -0.012, 0.066), 0.115, 0.012, seg=18), M @ H))
    d('pink', lambda q: into(q, lambda s: s.cyl(V(0.17, -0.18, 0.4), 0.02, 0.3, seg=6).box(V(0.12, -0.21, 0.53), V(0.22, -0.15, 0.57), 0.01), M))
    p, d = on(fl, 'towel_rail', 'wood', V(-2.35, y0 + 0.36, F2 + GAP), (0.22, 0.165), 0.72, lambda q: [K.bar(q, V(x, -0.12, 0), V(x, 0, 0.7), 0.03, 0.03) for x in (-0.2, 0.2)] and [K.bar(q, V(x, 0.12, 0), V(x, 0, 0.7), 0.03, 0.03) for x in (-0.2, 0.2)] and K.bar(q, V(-0.22, 0, 0.7), V(0.22, 0, 0.7), 0.035, 0.035), 6, at=(0, -0.165, 0.4), n=-Y)
    d('hut', lambda q: q.prism([V(-0.14, 0.0, 0.73), V(-0.14, -0.1, 0.24), V(-0.14, -0.12, 0.24), V(-0.14, -0.03, 0.74), V(-0.14, 0.03, 0.74), V(-0.14, 0.1, 0.4), V(-0.14, 0.08, 0.4)], X * 0.28))
    d('white', lambda q: boxes(q, (-0.142, 0.142, -0.108, -0.085, 0.31, 0.35)))


def scaffold():
    x0, x1, y0, y1 = -4.5, -1.68, 3.13, 3.6
    zd = F1 + 0.02

    def look(q):
        for x in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05):
            for y in (y0 + 0.03, y1 - 0.03):
                q.cyl(V(x, y, (GZ + GAP + zd + 0.75) / 2 if y > 3.3 else (GZ + GAP + zd) / 2), 0.024, (zd + 0.75 - GZ - GAP) if y > 3.3 else zd - GZ - GAP, seg=7)
            K.bar(q, V(x, y0, zd - 0.05), V(x, y1, zd - 0.05), 0.035, 0.035)
        for z in (zd + 0.36, zd + 0.7):
            K.bar(q, V(x0, y1 - 0.03, z), V(x1, y1 - 0.03, z), 0.035, 0.035)
        K.bar(q, V(x0 + 0.05, y1 - 0.02, GZ + 0.25), V((x0 + x1) / 2, y1 - 0.02, zd - 0.05), 0.03, 0.03)
    p, d = wall('scaffold', 'steel', x0, x1, y0, y1, zd - 0.07, zd + 0.06, look=look)
    d('wood', lambda q: [q.box(V(x0, y0 + 0.155 * k, zd), V(x1, y0 + 0.145 + 0.155 * k, zd + 0.06), 0.008) for k in range(3)])
    d('red', lambda q: [q.blob(V(x, y, GZ + 0.05), (0.07, 0.07, 0.045), seg=9, rings=6) for x in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05) for y in (y0 + 0.03, y1 - 0.03)])
    scr(p, V(-3.1, 3.36, zd + 0.06), Z, True)
    scr(p, V(x1, 3.36, zd - 0.005), X, False)
    zt = zd + 0.06 + GAP
    p2, d = pet('bricklayer', 'raccoon', V(-3.95, 3.42, zt), 150, 1.1, p, arms=((-0.17, -0.14, 0.3), (0.12, -0.18, 0.28)))
    helmet(d)
    scarf(d, 'red')
    d('steel', lambda q: q.prism([V(0.08, -0.2, 0.28), V(0.16, -0.2, 0.28), V(0.12, -0.36, 0.28)], Z * 0.012))
    p2, d = on(p, 'bricks_on_pillow', 'white', V(-2.3, 3.36, zt), (0.24, 0.18), 0.4, lambda q: K.pillow(q, V(0, 0, 0.075), (0.48, 0.36, 0.14), n=8), -8)
    d('brick', lambda q: boxes(q, (-0.17, -0.01, -0.12, 0.12, 0.14, 0.22), (0.02, 0.18, -0.12, 0.12, 0.14, 0.22), (-0.09, 0.08, -0.12, 0.12, 0.225, 0.305), (-0.02, 0.14, -0.1, 0.13, 0.31, 0.39), bev=0.01))
    # somebody is asleep behind the house
    g = ground(-3.4, 3.3)
    p, d = on(g, 'nap_barrow', 'green', V(-2.5, 3.34, GZ + GAP), (0.5, 0.2), 0.42, lambda q: q.prism([V(-0.4, -0.2, 0.36), V(-0.25, -0.2, 0.12), V(0.25, -0.2, 0.12), V(0.42, -0.2, 0.36)], Y * 0.4, 0.02), at=(0.24, 0.2, 0.31), n=Y)
    d('wood_b', lambda q: [K.bar(q, V(-0.45, y, 0.1), V(0.62, y, 0.3), 0.035, 0.035) for y in (-0.15, 0.15)] and [K.bar(q, V(0.22, y, 0.0), V(0.22, y, 0.2), 0.035, 0.035) for y in (-0.15, 0.15)])
    q = Shape()
    q2 = Shape()
    M = at_(V(-2.5, 3.34, GZ + GAP))
    K.tyre(q, q2, V(-0.5, 0, 0.13), 0.13, 0.08)
    deco(p, 'rubber', into(Shape(), lambda s: s.bm.from_mesh(mesh_of(q)), M))
    deco(p, 'digger', into(Shape(), lambda s: s.bm.from_mesh(mesh_of(q2)), M))
    f = K.human(B, p, M @ V_at(0.02, 0, 0.3, 90, 1.5), 'blue', 'down', 62, 'denim', 'hair', 'skin', ((-0.1, -0.12, 0.12), (0.1, -0.12, 0.12)), 'short', nod=10)
    deco(p, 'straw', into(Shape(), lambda s: s.cyl(V(0, -0.07, 0.42), 0.15, 0.015, axis=V(0, -1, 0.3), seg=16).cyl(V(0, -0.09, 0.425), 0.08, 0.07, axis=V(0, -1, 0.3), seg=12), f))


def V_at(x, y, z, turn, size):
    return at_(V(x, y, z), turn, size)


# the site hut turns its face to the back
KX0, KX1, KY0, KY1 = 0.3, 3.1, 1.95, 3.42
K0 = GZ + GAP + 0.12
K1 = K0 + 1.36


def hut():
    t = 0.1
    fl, d = wall('hut_floor', 'stripe', KX0 - 0.05, KX1 + 0.05, KY0 - 0.05, KY1 + 0.05, GZ + GAP, K0)
    anchor(ground(1.0, 2.7), V(1.0, 2.7, GZ), Z)
    anchor(ground(2.5, 2.9), V(2.4, 2.7, GZ), Z)
    d('wood', lambda q: [q.box(V(KX0 + 0.06 + 0.224 * k, KY0 + 0.06, K0 - 0.01), V(KX0 + 0.27 + 0.224 * k, KY1 - 0.06, K0 + 0.006)) for k in range(12)])
    z0 = K0 + GAP
    p, d = pane('hut_front', 'hut', KX0, 2.38, KY1 - t, KY1, z0, K1, 0.5, 0.14, 0.09, fr=W0, posts=(1.0, 1.7))
    words(p, 'cream', 'BOUWKEET', V(1.34, KY1 + 0.001, z0 + 0.25), Y, 0.22)
    scr(p, V(0.44, KY1, z0 + 0.25), Y, True)
    scr(p, V(2.24, KY1, z0 + 0.25), Y, False)
    p, d = wall('hut_door', 'hut_b', 2.387, KX1, KY1 - t, KY1, z0, K1)
    d('frame', lambda q: boxes(q, (2.46, 3.02, KY1 - 0.02, KY1 + 0.015, z0 + 0.02, z0 + 1.28)))
    d('red', lambda q: q.box(V(2.51, KY1, z0 + 0.03), V(2.97, KY1 + 0.03, z0 + 1.23), 0.01))
    d('gold', lambda q: q.blob(V(2.58, KY1 + 0.05, z0 + 0.6), (0.03,) * 3, seg=8, rings=6))
    words(p, 'cream', '7', V(2.74, KY1 + 0.031, z0 + 0.98), Y, 0.24)
    scr(p, V(2.76, KY1, z0 + 0.4), Y, True)
    p, d = pane('hut_window', 'hut', KX0, KX1, KY0, KY0 + t, z0, K1, 0.5, 0.14, 0.09, fr=W0, posts=(1.25, 2.15))
    scr(p, V(2.93, KY0, z0 + 0.25), -Y, True)
    words(p, 'cream', 'STIL AUB', V(1.55, KY0 - 0.001, z0 + 0.25), -Y, 0.22)
    for x, s in ((KX0, -1), (KX1 - t, 1)):
        p, d = wall('hut_side', 'hut_b', x, x + t, KY0 + t + GAP, KY1 - t - GAP, z0, K1)
        d('hut', lambda q: [q.box(V((x if s < 0 else x + t) - 0.012, KY0 + 0.2 + 0.2 * k, z0 + 0.04), V((x if s < 0 else x + t) + 0.012, KY0 + 0.28 + 0.2 * k, K1 - 0.04), 0.006) for k in range(6)])  # noqa: B023
        PARTS['hut_side', s] = p
        scr(p, V(x if s < 0 else x + t, KY1 - 0.5, z0 + 0.3), X * s, True)
    # twelve days
    p, d = plaque(PARTS['hut_side', 1], 'day_counter', 'white', V(KX1 + 0.012, KY0 + 0.52, z0 + 0.84), X, 0.86, 0.72, 0.14, lambda q: q.box(V(-0.43, -0.36, 0), V(0.43, 0.36, 0.05), 0.015), screws=((0.0, -0.2),))
    d('black', lambda q: boxes(q, (-0.4, 0.4, 0.17, 0.32, 0.04, 0.056)))
    fr = d.fr
    for s_, o, h, m in (('12', (-0.25, 0.0), 0.2, 'red'), ('DAGEN', (0.15, 0.0), 0.115, 'black'), ('MUISSTIL', (0, 0.245), 0.11, 'yellow')):
        words(p, m, s_, fr @ V(o[0], o[1], 0.051 if m != 'yellow' else 0.056), X, h)
    p, d = plaque(PARTS['hut_side', -1], 'plan_board', 'wood', V(KX0 - 0.012, KY0 + 0.6, z0 + 0.82), -X, 0.8, 0.62, 0.14, lambda q: q.box(V(-0.4, -0.31, 0), V(0.4, 0.31, 0.04), 0.012), screws=((-0.28, -0.2),))
    d('blue', lambda q: boxes(q, (-0.35, 0.35, -0.25, 0.26, 0.035, 0.05)))
    d('white', lambda q: boxes(q, (-0.22, -0.2, -0.1, 0.12, 0.045, 0.056), (0.2, 0.22, -0.1, 0.12, 0.045, 0.056), (-0.22, 0.22, -0.11, -0.09, 0.045, 0.056)) and [K.bar(q, V(e * 0.25, 0.1, 0.05), V(0, 0.23, 0.05), 0.02, 0.012) for e in (-1, 1)] and q.blob(V(0.0, -0.02, 0.05), (0.07, 0.045, 0.01), seg=12, rings=4).blob(V(0.07, 0.03, 0.05), (0.03, 0.03, 0.01), seg=9, rings=4))
    # inside: the cat has to stay in
    p, d = pet('cat_kept_in', 'cat', V(1.72, KY0 + 0.36, K0 + GAP), 0, 1.5, fl, arms=((-0.1, -0.14, 0.42), (0.1, -0.14, 0.42)), look_=-14)
    d('hut_b', lambda q: K.torus(q, V(0, 0, 0.385), 0.085, 0.016, seg=16, ring=5))
    d('gold', lambda q: q.blob(V(0, -0.09, 0.36), (0.026,) * 3, seg=8, rings=6))
    p, d = on(fl, 'hut_desk', 'wood', V(0.85, 2.85, K0 + GAP), (0.4, 0.24), 0.62, lambda q: boxes(q, (-0.4, 0.4, -0.24, 0.24, 0.44, 0.49), (-0.38, -0.2, -0.2, 0.2, 0, 0.45), (0.33, 0.38, -0.2, 0.2, 0, 0.45), bev=0.01), 180, at=(0.12, 0.05, 0.62))
    d('paper', lambda q: q.box(V(-0.25, -0.18, 0.488), V(0.05, 0.1, 0.496)))
    d('stripe', lambda q: boxes(q, (0.0, 0.26, -0.05, 0.15, 0.49, 0.6), bev=0.02))
    d('pink', lambda q: K.pillow(q, V(0.13, 0.05, 0.62), (0.34, 0.26, 0.1), n=7))
    p, d = pet('planner', 'rabbit', V(0.95, 2.36, K0 + GAP), 180, 1.25, fl, arms=((-0.1, -0.16, 0.3), (0.02, -0.12, 0.43)), eyes='open')
    vest(d)
    hd(d, 'stripe', lambda q: [K.torus(q, V(e * 0.045, -0.095, 0.026), 0.034, 0.006, axis=Y, seg=12, ring=4) for e in (-1, 1)])
    p, d = on(fl, 'coffee_machine', 'stripe', V(2.62, 2.42, K0 + GAP), (0.22, 0.2), 1.1, lambda q: boxes(q, (-0.22, 0.22, -0.2, 0.2, 0, 0.5), (-0.18, 0.18, -0.1, 0.18, 0.5, 1.0), bev=0.02), 180)
    d('red', lambda q: boxes(q, (-0.13, 0.13, -0.12, -0.09, 0.72, 0.9), bev=0.01))
    d('white', lambda q: q.lathe([(0.035, 0.5), (0.05, 0.6), (0.04, 0.6), (0.0, 0.52)], V(0, -0.13, 0), seg=10))
    d('teal', lambda q: q.lathe([(0.24, 0.93), (0.24, 1.0), (0.16, 1.07), (0.04, 1.1)], V(0, 0.02, 0), seg=16))
    # on the roof they are watching
    rf, d = wall('hut_roof', 'frame', KX0 - 0.1, KX1 + 0.1, KY0 - 0.1, KY1 + 0.1, K1 + GAP, K1 + 0.16)
    scr(rf, V(2.75, 2.2, K1 + 0.16), Z, True)
    scr(rf, V(0.55, 3.3, K1 + 0.16), Z, False)
    scr(rf, V(KX1 + 0.1, 3.0, K1 + 0.085), X, False, 0.2)
    zt = K1 + 0.16
    p, d = on(rf, 'bird_watcher', 'teal', V(0.95, 2.42, zt + GAP), (0.26, 0.55), 0.4, lambda q: K.sb(q, -0.27, 0.27, -0.5, 0.6, 0, 0.035, 0.012), -62, at=(0.0, 0.1, 0.3))
    M = at_(V(0.95, 2.42, zt + GAP), -62)
    lie = M @ Matrix.Translation((0, 0.02, 0.1)) @ Matrix.Rotation(90 * D2R, 4, 'X') @ Matrix.Scale(1.3, 4)
    h = K.human(B, p, lie, 'green', None, 0, 'denim', 'hair', 'skin', ((-0.09, 0.02, 0.42), (0.09, 0.02, 0.42)), 'bun', nod=-68)
    d('denim', lambda q: [q.tube([V(e * 0.07, 0.0, 0.1), V(e * 0.08, 0.3, 0.09), V(e * 0.09, 0.52, 0.07)], [0.08, 0.065, 0.05], seg=8) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.09, 0.56, 0.07), (0.045, 0.06, 0.07), seg=8, rings=5) for e in (-1, 1)] and [q.cyl(V(e * 0.045, -0.75, 0.24), 0.042, 0.2, axis=V(0, -1, 0.0), r2=0.055, seg=10) for e in (-1, 1)])
    p, d = pet('raccoon_with_scope', 'raccoon', V(1.95, 2.45, zt + GAP), -58, 1.15, rf, arms=((-0.05, -0.2, 0.42), (0.12, -0.16, 0.36)))
    d('stripe', lambda q: q.cyl(V(-0.02, -0.33, 0.47), 0.045, 0.34, axis=V(0, -1, -0.12), r2=0.06, seg=12) and [K.bar(q, V(-0.02, -0.33, 0.44), V(-0.02 + 0.12 * math.cos(a), -0.33 + 0.12 * math.sin(a), 0.0), 0.02, 0.02) for a in (0.5, 2.6, 4.7)])
    bobble(d, 'plum')
    p, d = on(rf, 'thermos', 'red', V(1.45, 3.05, zt + GAP), (0.2, 0.165), 0.42, lambda q: q.cyl(V(0.07, 0, 0.17), 0.075, 0.34, seg=14, bev=0.01), 20)
    d('steel', lambda q: q.cyl(V(0.07, 0, 0.37), 0.06, 0.08, seg=12))
    d('white', lambda q: q.lathe([(0.04, 0), (0.055, 0.1), (0.045, 0.1), (0, 0.02)], V(-0.11, -0.03, 0), seg=10))
    d('straw', lambda q: q.cyl(V(-0.08, 0.1, 0.02), 0.05, 0.03, seg=10))
    p, d = on(rf, 'weather_cock', 'steel', V(2.75, 3.1, zt + GAP), (0.17, 0.165), 1.04, lambda q: q.cyl(V(0, 0, 0.015), 0.13, 0.03, seg=16).cyl(V(0, 0, 0.5), 0.018, 1.0, seg=7).cyl(V(0, 0, 1.01), 0.07, 0.06, seg=14))
    d('blue', lambda q: q.tube(*K.flowing([V(0.0, 0, 0.88), V(0.1, 0.02, 0.85), V(0.2, 0, 0.7), V(0.24, 0, 0.5)], [0.09, 0.085, 0.06, 0.02], 4), seg=10))      # a windsock that is a sock
    d('white', lambda q: K.torus(q, V(0.0, 0, 0.88), 0.09, 0.022, axis=X, seg=14, ring=5))


def toilet():
    x0, x1, y0, y1 = 3.6, 4.42, 2.6, 3.42
    z0 = GZ + GAP
    p, d = wall('toilet', 'green', (x0, x1, y0, y1, z0, z0 + 0.14), (x0, x0 + 0.08, y0, y1, z0 + 0.14, z0 + 1.45), (x1 - 0.08, x1, y0, y1, z0 + 0.14, z0 + 1.45), (x0, x1, y1 - 0.08, y1, z0 + 0.14, z0 + 1.45))
    g = ground(4.0, 3.0)
    anchor(g, V(4.0, 2.95, GZ), Z)
    scr(p, V(x1, 3.25, z0 + 0.4), X, True)
    scr(p, V(x0 + 0.2, y1, z0 + 0.35), Y, True)
    words(p, 'cream', 'WC', V(x1 + 0.001, 2.98, z0 + 0.92), X, 0.34)
    words(p, 'cream', 'WC', V((x0 + x1) / 2, y1 + 0.001, z0 + 0.92), Y, 0.34)
    PARTS['toilet'] = p
    b = p
    p, d = pet('mole_reading', 'mole', V(4.01, 3.04, z0 + 0.14 + GAP), 0, 1.1, b, arms=((-0.14, -0.2, 0.28), (0.14, -0.2, 0.28)), base=0.3, nod=14, mc=0)
    d('white', lambda q: K.sb(q, -0.2, 0.2, -0.17, 0.2, 0, 0.3, 0.04), raw=True)
    d('paper', lambda q: q.prism([V(-0.17, -0.21, 0.18), V(0.0, -0.17, 0.18), V(0.17, -0.21, 0.18), V(0.17, -0.21, 0.4), V(0.0, -0.17, 0.4), V(-0.17, -0.21, 0.4)], V(0, -0.01, 0)))
    d('black', lambda q: q.box(V(-0.14, -0.225, 0.33), V(-0.02, -0.19, 0.36)))
    p, d = wall('toilet_roof', 'frame', x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, z0 + 1.45 + GAP, z0 + 1.6, look=lambda q: K.sb(q, x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, z0 + 1.45 + GAP, z0 + 1.6, 0.05))
    scr(p, V(4.2, 2.8, z0 + 1.6), Z, True)
    d('red', lambda q: K.heart(q, facing(V((x0 + x1) / 2, y0 - 0.05, z0 + 1.53), -Y), 0.06, 0.02))
    # the door stands open
    M = V(x0 + 0.05, y0 - 0.03, 0)
    e = Vector((math.cos(-0.56 * PI), math.sin(-0.56 * PI), 0))
    fr = K.frame(M + e * 0.0, e, e.cross(Z) * -1, Z)
    f = Fine()
    f.px.box(V(0, -0.045, z0 + 0.14), V(0.72, 0.045, z0 + 1.4), 0, fr)
    f.look(lambda q: q.box(V(0, -0.03, z0 + 0.14), V(0.72, 0.03, z0 + 1.4), 0.015, fr))
    p = part('toilet_door', 'green', f)
    n = fr.to_3x3() @ Y
    n = n if n.x > 0 else -n
    deco(p, 'frame', into(Shape(), lambda q: [q.box(V(0.1, s * 0.035 - 0.006, z0 + 0.95), V(0.62, s * 0.035 + 0.006, z0 + 1.25), 0.004) for s in (-1, 1)], fr))
    words(p, 'black', 'BEZET', fr @ V(0.36, 0, z0 + 1.1) + n * 0.042, n, 0.14)
    scr(p, fr @ V(0.36, 0, z0 + 0.5) + n * 0.045, n, True)
    p, d = pet('rabbit_in_a_hurry', 'rabbit', V(3.95, 1.72, GZ + GAP), 100, 1.05, ground(4.0, 1.8), arms=((-0.05, -0.12, 0.15), (0.05, -0.12, 0.15)))
    helmet(d, 'white')
    vest(d)


def ditch():
    z = GZ - 0.07 + GAP
    H0 = lambda y: ground(4.1, y)  # noqa: E731
    pad = lambda q: q.cyl(V(0, 0, 0.012), 0.27, 0.024, seg=20)  # noqa: E731

    def frog(name, x, y, turn, k, arms, **kw):
        p, d = pet(name, 'frog', V(x, y, z), turn, k, H0(y), arms=arms, base=0.026, **kw)
        d('leaf', lambda q: pad(q), raw=True)
        return p, d
    p, d = frog('frog_conductor', 4.0, -3.2, 160, 1.05, ((-0.2, -0.1, 0.42), (0.02, -0.14, 0.44)))
    d('black', lambda q: K.hoop(q, [(0.112, 0.1), (0.13, 0.12), (0.124, 0.22), (0.098, 0.32), (0.088, 0.32), (0.11, 0.2)], V(0, 0.008, 0), seg=18).prism([V(-0.08, 0.12, 0.14), V(0.08, 0.12, 0.14), V(0.05, 0.17, 0.02), V(0.0, 0.14, 0.1), V(-0.05, 0.17, 0.02)], V(0, 0.015, 0)))
    d('white', lambda q: K.bar(q, V(-0.2, -0.1, 0.42), V(-0.26, -0.18, 0.62), 0.012, 0.012))
    p, d = frog('frog_with_tuba', 4.18, -2.45, 42, 1.1, ((-0.13, -0.15, 0.24), (0.13, -0.15, 0.24)))
    d('gold', lambda q: K.torus(q, V(0.04, -0.17, 0.2), 0.11, 0.035, axis=Y, seg=18, ring=7).tube(*K.flowing([V(0.15, -0.17, 0.22), V(0.19, -0.17, 0.4), V(0.2, -0.17, 0.52)], [0.035, 0.045, 0.06], 3), seg=10).cyl(V(0.2, -0.17, 0.56), 0.06, 0.1, r2=0.14, seg=16))
    d('red', lambda q: K.blend(q, [(V(0.2, -0.17, 0.6), (0.12, 0.12, 0.07)), (V(0.25, -0.18, 0.67), (0.05, 0.05, 0.09))], 0.04))
    p, d = frog('frog_with_drum', 4.1, -1.8, 40, 1.1, ((-0.17, -0.18, 0.36), (0.17, -0.18, 0.36)))
    d('hut', lambda q: q.cyl(V(0, -0.21, 0.18), 0.135, 0.2, seg=20))
    d('gold', lambda q: [K.torus(q, V(0, -0.21, z_), 0.136, 0.013, seg=20, ring=5) for z_ in (0.09, 0.27)])
    d('white', lambda q: K.pillow(q, V(0, -0.21, 0.31), (0.32, 0.28, 0.1), n=7))
    d('wood', lambda q: [K.bar(q, V(e * 0.17, -0.18, 0.36), V(e * 0.05, -0.27, 0.41), 0.014, 0.014) for e in (-1, 1)])
    # a raft of pallets, with oars in socks
    p, d = on(H0(-0.7), 'mouse_raft', 'wood', V(4.1, -0.62, z), (0.3, 0.42), 0.14, lambda q: boxes(q, *[(-0.3, 0.3, -0.42 + 0.17 * k, -0.28 + 0.17 * k, 0.1, 0.14) for k in range(5)], (-0.28, -0.18, -0.42, 0.4, 0, 0.1), (0.18, 0.28, -0.42, 0.4, 0, 0.1), bev=0.008), 12, at=(0.12, 0.28, 0.14))
    raft = p
    p, d = pet('mouse_rowing', 'mouse', V(4.1, -0.68, z + 0.14 + GAP), 12, 0.9, raft, arms=((-0.17, -0.13, 0.24), (0.17, -0.13, 0.24)))
    bobble(d, 'yellow', 'red')
    d('wood_b', lambda q: [K.bar(q, V(e * 0.14, -0.16, 0.26), V(e * 0.42, -0.02, 0.0), 0.022, 0.022) for e in (-1, 1)])
    d('pink', lambda q: [q.blob(V(e * 0.44, -0.01, -0.02), (0.06, 0.05, 0.06), seg=8, rings=6) for e in (-1, 1)])
    # the plank across, and the pump
    p, d = wall('plank', 'wood_b', DX - 0.02, GX - 0.02, 0.3, 0.66, GZ + 0.03, GZ + 0.15, look=lambda q: boxes(q, (DX - 0.02, GX - 0.02, 0.3, 0.47, GZ + 0.03, GZ + 0.1), (DX - 0.02, GX - 0.02, 0.49, 0.66, GZ + 0.03, GZ + 0.1), bev=0.012))
    d('red', lambda q: [q.box(V(3.62 + 0.24 * k, 0.32, GZ + 0.09), V(3.8 + 0.24 * k, 0.64, GZ + 0.12), 0.01) for k in range(4)])
    scr(p, V(4.25, 0.48, GZ + 0.15), Z, True)
    plank = p
    p, d = pet('mole_on_plank', 'mole', V(3.8, 0.48, GZ + 0.15 + GAP), 80, 0.95, plank, arms=((-0.2, -0.06, 0.3), (0.2, -0.06, 0.3)))
    helmet(d)
    slippers(d, 'yellow')
    vest(d)


def front():
    """The front of the site."""
    # the sign, and the foreman
    p, d = stand('silence_sign', 'wood', -4.08, -2.72, (0.42, 0.17), 1.32, lambda q: boxes(q, (-0.3, -0.22, -0.02, 0.04, 0, 1.0), (0.22, 0.3, -0.02, 0.04, 0, 1.0), (-0.34, 0.34, -0.17, 0.17, 0, 0.05), bev=0.01), 16, at=(0.0, -0.17, 0.42), n=-Y)
    d('yellow', lambda q: q.box(V(-0.44, -0.06, 0.5), V(0.44, -0.02, 1.32), 0.015))
    d('black', lambda q: boxes(q, (-0.41, 0.41, -0.066, -0.05, 0.53, 0.82)))
    d('sand', lambda q: K.pillow(q, V(0, -0.05, 0.13), (0.5, 0.26, 0.17), n=9) and K.pillow(q, V(0.02, -0.08, 0.29), (0.4, 0.2, 0.16), n=9))
    num(p, V(-4.08, -2.72, GZ + GAP), 16, 'STIL!', V(0, -0.061, 1.07), 0.26, 'red')
    num(p, V(-4.08, -2.72, GZ + GAP), 16, 'ER WORDT', V(0, -0.067, 0.74), 0.09, 'cream')
    num(p, V(-4.08, -2.72, GZ + GAP), 16, 'GEBROED', V(0, -0.067, 0.61), 0.1, 'cream')

    def fore(p, k):
        deco(p, 'white', Shape().blob(V(0, 0.005, 0.69) * k, (0.098 * k, 0.1 * k, 0.062 * k), seg=14, rings=8).cyl(V(0, -0.015, 0.682) * k, 0.118 * k, 0.012, seg=18))
        deco(p, 'yellow', boxes(Shape(), *[(e * 0.06 * k - 0.02, e * 0.06 * k + 0.02, -0.115 * k, -0.08 * k, 0.24 * k, 0.5 * k) for e in (-1, 1)]))
        deco(p, 'paper', Shape().cyl(V(-0.2, -0.05, 0.36) * k, 0.035 * k, 0.34 * k, axis=V(0.5, -0.3, 1), seg=10))
    x, y = -3.12, -2.62
    anchor(ground(x, y), V(x, y, GZ), Z)
    K.folk(B, 'foreman', 'orange', 'denim', V(x, y, GZ + GAP), 14, 1.32, 'grey', 'short', ((-0.18, -0.06, 0.38), (0.03, -0.12, 0.585)), fore)
    # a barrow in slippers
    c = V(-1.75, -2.95, GZ + GAP)
    p, d = on(ground(c.x, c.y), 'soft_barrow', 'hut', c, (0.42, 0.24), 0.46, lambda q: q.prism([V(-0.42, -0.22, 0.42), V(-0.26, -0.22, 0.17), V(0.2, -0.22, 0.17), V(0.36, -0.22, 0.42)], Y * 0.44, 0.02), 8, at=(-0.2, -0.24, 0.31), n=-Y)
    d('wood_b', lambda q: [K.bar(q, V(-0.42, y, 0.13), V(0.66, y, 0.36), 0.04, 0.04) for y in (-0.16, 0.16)] and [K.bar(q, V(0.2, y, 0.02), V(0.2, y, 0.22), 0.04, 0.04) for y in (-0.16, 0.16)])
    d('pink', lambda q: K.torus(q, V(-0.48, 0, 0.16), 0.105, 0.055, axis=Y, seg=18, ring=7) and [q.blob(V(0.2, e * 0.16, 0.035), (0.055, 0.045, 0.035), seg=8, rings=5) for e in (-1, 1)])
    d('stripe', lambda q: q.cyl(V(-0.48, 0, 0.16), 0.075, 0.07, axis=Y, seg=14).cyl(V(-0.48, 0, 0.16), 0.02, 0.3, axis=Y, seg=8))
    d('white', lambda q: [K.pillow(q, V(x_, 0, z_), (0.42, 0.36, 0.14), n=7) for x_, z_ in ((-0.12, 0.44), (0.12, 0.47))])
    p, d = badger('badger_on_tiptoe', V(-0.87, -2.82, GZ + GAP), -82, 1.18, ground(-0.87, -2.82), arms=((-0.17, -0.2, 0.25), (0.17, -0.2, 0.25)))
    slippers(d, 'teal')
    # the pneumatic drill has been put to bed
    c = V(0.42, -3.02, GZ + GAP)
    p, d = on(ground(c.x, c.y), 'drill_in_bed', 'wood', c, (0.56, 0.32), 0.5, lambda q: boxes(q, (-0.56, 0.56, -0.32, 0.32, 0.1, 0.22), (-0.6, -0.54, -0.32, 0.32, 0, 0.56), (0.52, 0.58, -0.32, 0.32, 0, 0.36), bev=0.015), 10, at=(0.3, -0.32, 0.17), n=-Y, more=((((-0.3, -0.32, 0.17), -Y, 0.2)),))
    d('white', lambda q: K.pillow(q, V(-0.38, 0, 0.28), (0.3, 0.5, 0.14), n=8) and q.box(V(-0.5, -0.29, 0.2), V(0.5, 0.29, 0.26), 0.02))
    d('red', lambda q: K.sb(q, -0.14, 0.5, -0.33, 0.33, 0.2, 0.39, 0.07))
    d('cream', lambda q: [q.box(V(x_ - 0.03, -0.336, 0.22), V(x_ + 0.03, 0.336, 0.396), 0.02) for x_ in (0.05, 0.3)] and K.sb(q, -0.2, -0.1, -0.33, 0.33, 0.22, 0.4, 0.04))
    d('digger', lambda q: q.cyl(V(-0.3, 0, 0.42), 0.1, 0.3, axis=X, seg=16, bev=0.02))
    d('stripe', lambda q: K.bar(q, V(-0.47, -0.25, 0.43), V(-0.47, 0.25, 0.43), 0.06, 0.06) and [q.box(V(-0.34, y_ - 0.035, 0.515), V(-0.32, y_ + 0.035, 0.53)) for y_ in (-0.05, 0.05)])
    d('bear', lambda q: K.blend(q, [(V(-0.24, 0.23, 0.4), (0.055, 0.05, 0.06)), (V(-0.33, 0.23, 0.42), (0.045, 0.045, 0.045)), (V(-0.36, 0.165, 0.45), (0.016,) * 3), (V(-0.36, 0.235, 0.45), (0.016,) * 3)], 0.022))
    # the mixer turns by hand, very slowly
    c = V(1.72, -2.95, GZ + GAP)
    ax = V(-0.55, -0.45, 0.7).normalized()
    o = V(0, 0, 0.62)
    p, d = on(ground(c.x, c.y), 'mixer', 'digger_b', c, (0.3, 0.3), 1.0, lambda q: K.turned(q, [(0.1, -0.3), (0.26, -0.22), (0.31, 0.0), (0.27, 0.16), (0.17, 0.32), (0.13, 0.32), (0.23, 0.14), (0.25, 0.0)], o, axis=ax, seg=20), 0, at=(0.12, -0.3, 0.3), n=-Y)
    d('stripe', lambda q: [K.bar(q, V(e * 0.3, 0.05, 0.0), V(e * 0.27, 0.05, 0.62), 0.05, 0.05) for e in (-1, 1)] and boxes(q, (-0.33, 0.33, 0.02, 0.08, 0, 0.05), (-0.33, -0.27, -0.25, 0.25, 0, 0.05), (0.27, 0.33, -0.25, 0.25, 0, 0.05), (0.05, 0.19, -0.3, -0.1, 0.0, 0.42)))
    d('red', lambda q: q.cyl(o, 0.325, 0.09, axis=ax, seg=20))
    d('white', lambda q: q.cyl(o, 0.33, 0.03, axis=ax, seg=20))
    p, d = pet('bear_stirring', 'bear', V(2.42, -2.72, GZ + GAP), -62, 1.35, ground(2.42, -2.72), arms=((-0.05, -0.22, 0.4), (0.14, -0.2, 0.36)))
    helmet(d)
    d('wood', lambda q: K.bar(q, V(0.12, -0.12, 0.3), V(-0.1, -0.34, 0.52), 0.025, 0.025))
    d('cream', lambda q: q.prism([V(-0.09, -0.1, 0.32), V(0.09, -0.1, 0.32), V(0.12, -0.105, 0.08), V(-0.12, -0.105, 0.08)], V(0, -0.015, 0)))
    # the class on the bench
    c = V(-3.95, 0.35, GZ + GAP)
    p, d = on(ground(c.x, c.y), 'bench', 'wood', c, (0.76, 0.17), 0.36, lambda q: boxes(q, (-0.76, 0.76, -0.17, 0.17, 0.3, 0.36), (-0.5, -0.24, -0.16, 0.16, 0, 0.3), (0.24, 0.5, -0.16, 0.16, 0, 0.3), bev=0.01), 58, at=(0.36, -0.17, 0.19), n=-Y)
    bench = p
    e = at_(V(0, 0, 0), 58).to_3x3() @ X
    for k, (kind, hat) in enumerate((('pig', 'teal'), ('mouse', 'red'), ('dog', 'yellow'))):
        p, d = pet('pupil', kind, c + e * (-0.55 + 0.55 * k) + Z * (0.36 + GAP), 58 + (10, 0, -8)[k], 0.82, bench, arms=((-0.06, -0.15, 0.24), (0.06, -0.15, 0.24)) if k != 1 else ((-0.14, -0.08, 0.2), (0.02, -0.14, 0.42)))
        bobble(d, hat)
        d('navy' if k != 1 else 'orange', lambda q: K.sb(q, -0.09, 0.09, 0.1, 0.2, 0.12, 0.34, 0.03))
    # the hoarding: what it was going to be
    y0, y1, x = -1.05, 1.2, -4.52
    p, d = wall('hoarding', 'frame', x, x + 0.1, y0, y1, GZ + GAP, GZ + 1.5, look=lambda q: q.box(V(x, y0, GZ + 0.18), V(x + 0.06, y1, GZ + 1.5), 0.01))
    d('wood_b', lambda q: [q.box(V(x + 0.05, y - 0.04, GZ + GAP), V(x + 0.13, y + 0.04, GZ + 1.5), 0.01) for y in (y0 + 0.12, 0.07, y1 - 0.12)])
    ym = (y0 + y1) / 2
    d('hut', lambda q: q.box(V(x - 0.012, y0 + 0.05, GZ + 1.0), V(x + 0.01, y1 - 0.05, GZ + 1.45), 0.004))
    words(p, 'cream', 'HIER KOMT NR 7', V(x - 0.013, ym, GZ + 1.23), -X, 0.178)
    d('brick', lambda q: q.box(V(x - 0.01, 0.55, GZ + 0.3), V(x, 1.0, GZ + 0.62)).prism([V(x - 0.01, 0.5, GZ + 0.62), V(x - 0.01, 1.05, GZ + 0.62), V(x - 0.01, 0.775, GZ + 0.9)], X * 0.01))
    d('leaf', lambda q: q.blob(V(x, 0.32, GZ + 0.58), (0.012, 0.15, 0.2), seg=12, rings=8).box(V(x - 0.012, 0.3, GZ + 0.3), V(x, 0.34, GZ + 0.45)))
    d('gold', lambda q: q.cyl(V(x, 0.15, GZ + 0.85), 0.07, 0.024, axis=X, seg=14))
    scr(p, V(x, y0 + 0.18, GZ + 0.35), -X, True)
    scr(p, V(x, 1.05, GZ + 0.75), -X, False)
    p, d = plaque(p, 'later', 'red', V(x, -0.52, GZ + 0.66), -X, 0.72, 0.34, 0.14, lambda q: q.box(V(-0.36, -0.17, 0), V(0.36, 0.17, 0.04), 0.01), screws=((-0.27, 0.0),), tilt=8)
    words(p, 'white', 'LATER', d.fr @ V(0.07, 0, 0.041), -X, 0.17, tilt=8)
    # soft underneath
    c = U @ V(-3.66, BY_, 0)
    p, d = on(ground(c.x, c.y), 'mattress', 'cream', c + Z * GAP, (0.68, 0.56), 0.22, lambda q: K.sb(q, -0.68, 0.68, -0.56, 0.56, 0, 0.22, 0.07), 14)
    d('hut', lambda q: [q.box(V(-0.6 + 0.24 * k, -0.565, 0.03), V(-0.52 + 0.24 * k, 0.565, 0.225), 0.02) for k in range(6)])
    for k, (dx, dy, t, m) in enumerate(((-0.6, -1.02, 20, 'pink'), (0.92, 0.1, 70, 'teal'))):
        o = c + V(dx, dy, GAP)
        p, d = on(ground(o.x, o.y), 'pillow', m, o, (0.27, 0.2), 0.18, lambda q: K.pillow(q, V(0, 0, 0.09), (0.54, 0.4, 0.18), n=10), t)
        d('white', lambda q: q.blob(V(0, 0, 0.165), (0.03, 0.03, 0.012), seg=8, rings=4))
    for k, (x, y, m) in enumerate(((-4.3, -1.75, 'red'), (-1.95, -2.05, 'teal'), (-2.05, 0.35, 'yellow'), (2.55, -1.98, 'plum'))):
        p, d = stand('cone', 'orange', x, y, (0.18, 0.18), 0.66, lambda q: q.lathe([(0.0, 0.0), (0.2, 0.0), (0.2, 0.03), (0.13, 0.04), (0.045, 0.52), (0.0, 0.53)], seg=18), 20 * k)
        d('white', lambda q: q.lathe([(0.108, 0.17), (0.112, 0.17), (0.087, 0.3), (0.082, 0.3)], seg=18))
        d(m, lambda q: q.lathe([(0.085, 0.38), (0.1, 0.4), (0.085, 0.5), (0.04, 0.58), (0.0, 0.59)], seg=14))  # noqa: B023
        d('cream', lambda q: K.torus(q, V(0, 0, 0.395), 0.088, 0.02, seg=14, ring=5).blob(V(0, 0, 0.62), (0.04,) * 3, seg=8, rings=6))
    # coffee between the house and the hut
    c = V(-0.72, 2.62, GZ + GAP)
    p, d = on(ground(c.x, c.y), 'cable_drum', 'wood_b', c, (0.34, 0.34), 0.62, lambda q: q.cyl(V(0, 0, 0.03), 0.34, 0.06, seg=22, bev=0.01).cyl(V(0, 0, 0.45), 0.34, 0.06, seg=22, bev=0.01), 0, at=(0.12, -0.12, 0.48))
    d('stripe', lambda q: [K.torus(q, V(0, 0, 0.1 + 0.055 * k), 0.17, 0.028, seg=18, ring=5) for k in range(6)])
    d('steel', lambda q: q.cyl(V(-0.1, 0.1, 0.6), 0.065, 0.24, seg=14, bev=0.01))
    d('white', lambda q: q.lathe([(0.035, 0.48), (0.05, 0.57), (0.04, 0.57), (0, 0.5)], V(0.05, 0.18, 0), seg=10).cyl(V(-0.16, -0.12, 0.49), 0.1, 0.015, seg=14))
    d('straw', lambda q: [q.cyl(V(-0.16 + 0.05 * math.cos(a), -0.12 + 0.05 * math.sin(a), 0.505), 0.036, 0.018, seg=9) for a in (0, 2.1, 4.2)])

    def granny(p, k):
        deco(p, 'yellow', Shape().blob(V(0, 0.005, 0.69) * k, (0.098 * k, 0.1 * k, 0.062 * k), seg=14, rings=8).cyl(V(0, -0.015, 0.682) * k, 0.118 * k, 0.012, seg=18))
        deco(p, 'steel', Shape().cyl(V(0.02, -0.17, 0.585) * k, 0.045 * k, 0.09 * k, axis=Y, seg=10))
    x, y = -0.35, 3.3
    anchor(ground(x, y), V(x, y, GZ), Z)
    K.folk(B, 'tea_lady', 'plum', 'navy', V(x, y, GZ + GAP), 145, 1.15, 'grey', 'bun', ((-0.17, -0.12, 0.42), (0.03, -0.14, 0.55)), granny)
    p, d = badger('badger_with_can', V(-1.15, 3.28, GZ + GAP), 195, 1.12, ground(-1.15, 3.2), arms=((-0.13, -0.06, 0.46), (0.15, -0.1, 0.2)), hat='white')
    d('steel', lambda q: q.cyl(V(-0.15, -0.04, 0.49), 0.042, 0.08, axis=X, seg=10))
    p, d = stand('brick_pallet', 'wood', -0.75, 1.72, (0.34, 0.24), 0.5, lambda q: boxes(q, (-0.34, 0.34, -0.24, 0.24, 0.07, 0.1), (-0.34, -0.26, -0.24, 0.24, 0, 0.07), (0.26, 0.34, -0.24, 0.24, 0, 0.07), (-0.04, 0.04, -0.24, 0.24, 0, 0.07), bev=0.005), -4)
    d('brick', lambda q: [q.box(V(-0.3 + 0.153 * i, -0.2 + 0.205 * j, 0.105 + 0.093 * k), V(-0.155 + 0.153 * i, -0.005 + 0.205 * j, 0.192 + 0.093 * k), 0.008) for i in range(4) for j in range(2) for k in range(4) if not (k == 3 and i + j > 2)])


def aboard():
    """Who rides on the Grutto 7."""
    c = U @ V(-0.95, -0.7, CZ1 + 0.15 + GAP)
    p, d = birdie('godwit', 'grutto', c, 40, 1.25, PARTS['cab_roof'], at=(0, 0.13, 0.42), n=V(0, 0.6, 0.8), top=0.62)
    d('wood_b', lambda q: K.sb(q, 0.13, 0.2, -0.13, 0.13, 0.0, 0.17, 0.02))
    d('red', lambda q: q.lathe([(0.07, 0.6), (0.11, 0.6), (0.11, 0.615), (0.06, 0.62), (0.055, 0.68), (0.0, 0.7)], V(0, -0.1, 0.12), seg=14))
    # knitting for five
    c = U @ V(0.405, -0.42, EZ + 0.16 + GAP)
    p, d = on(PARTS['hood', 0], 'knitter', 'cream', c, (0.27, 0.24), 0.86, lambda q: K.pillow(q, V(0, 0, 0.06), (0.52, 0.46, 0.12), n=8), 10, at=(0, 0.05, 0.86))
    M = at_(c, 10)
    h = K.human(B, p, M @ V_at(0, 0.02, 0.12, 0, 1.5), 'teal', 'out', 0, 'plum', 'grey', 'skin', ((-0.07, -0.18, 0.17), (0.07, -0.18, 0.17)), 'bun', nod=14)
    deco(p, 'yellow', into(Shape(), lambda s: s.blob(V(0, 0.01, 0.452), (0.095, 0.095, 0.05), seg=14, rings=8).cyl(V(0, -0.012, 0.445), 0.11, 0.012, seg=18), h))
    d('steel', lambda q: [K.bar(q, V(e * 0.12, -0.25, 0.38), V(-e * 0.06, -0.34, 0.48), 0.012, 0.012) for e in (-1, 1)])
    d('red', lambda q: q.prism([V(-0.09, -0.3, 0.4), V(0.09, -0.3, 0.4), V(0.09, -0.4, 0.24), V(-0.09, -0.4, 0.24)], V(0, -0.02, 0.0)).blob(V(0.24, -0.16, 0.08), (0.08,) * 3, seg=10, rings=8))
    c = U @ V(1.32, -0.42, EZ + 0.16 + GAP)
    p, d = on(PARTS['hood', 1], 'five_hats', 'wood', c, (0.42, 0.165), 0.66, lambda q: [K.bar(q, V(e * 0.4, y, 0), V(e * 0.4, 0, 0.6), 0.03, 0.03) for e in (-1, 1) for y in (-0.13, 0.13)], 0, at=(0.0, 0, 0.62))
    d('white', lambda q: q.tube([V(-0.4, 0, 0.58), V(0, 0, 0.53), V(0.4, 0, 0.58)], [0.008] * 3, seg=4))
    for k, m in enumerate(('red', 'yellow', 'teal', 'plum', 'blue')):
        x = -0.29 + 0.145 * k
        d(m, lambda q: q.lathe([(0.055, 0.0), (0.06, 0.02), (0.05, 0.08), (0.02, 0.13), (0.0, 0.135)], V(x, 0, 0.38), seg=10).box(V(x - 0.008, -0.008, 0.5), V(x + 0.008, 0.008, 0.56)))  # noqa: B023
        d('cream', lambda q: K.torus(q, V(x, 0, 0.39), 0.055, 0.013, seg=10, ring=4))  # noqa: B023
    # oil, so that nothing squeaks
    c = U @ V(-0.55, 0.96, 1.78 + GAP)
    p, d = pet('oiler', 'mouse', c, 210, 1.0, PARTS['tool_box'], arms=((-0.15, -0.16, 0.3), (0.13, -0.18, 0.34)))
    helmet(d)
    d('green', lambda q: q.lathe([(0.0, 0.24), (0.065, 0.24), (0.065, 0.33), (0.015, 0.38), (0.0, 0.38)], V(0.0, -0.2, 0), seg=12))
    d('steel', lambda q: K.bar(q, V(0.0, -0.2, 0.37), V(-0.1, -0.33, 0.5), 0.015, 0.015))


# ===================================================================== below =====================================================================
def cellars():
    G = GAP
    # 0, 0: the badgers dig round it
    p, d = nook((0, 0), 'badger_sign', 'wood_b', -0.66, (0.37, 0.17), 0.72, lambda q: boxes(q, (-0.05, 0.05, -0.03, 0.03, 0, 0.7), bev=0.01), 0, deep=0.58, at=(0, -0.17, 0.2))
    d('yellow', lambda q: q.box(V(-0.37, -0.06, 0.29), V(0.37, -0.025, 0.71), 0.012))
    d('stripe', lambda q: boxes(q, (-0.16, 0.16, -0.17, 0.12, 0.0, 0.25), bev=0.02))
    d('wood', lambda q: K.bar(q, V(-0.1, -0.03, 0.26), V(0.1, -0.03, 0.26), 0.03, 0.03))
    d.w('black', 'HIER', V(0, -0.061, 0.625), 0.1)
    d.w('black', 'BOUWT DAS', V(0, -0.061, 0.49), 0.078)
    d.w('red', 'OMLEIDING', V(0, -0.061, 0.36), 0.085)
    for nm, u, t, arms, hat in (('badger_digging', 0.05, 40, ((-0.14, -0.16, 0.28), (0.12, -0.16, 0.18)), 'yellow'), ('badger_listening', 0.75, -20, ((-0.12, -0.12, 0.2), (0.14, -0.06, 0.52)), 'white')):
        fr, v0, t0 = HOLES[0, 0]
        c = fr @ V(u, 0, 0.42)
        c.z = v0 + G
        p, d = badger(nm, c, t0 + t, 1.36, None, hat, arms, at=(0, -0.165 * 1.36, 0.2), n=-Y)
        if u < 0.5:
            d('wood', lambda q: K.bar(q, V(-0.2, -0.17, 0.42), V(0.24, -0.17, 0.05), 0.025, 0.025))
            d('steel', lambda q: q.prism([V(0.2, -0.17, 0.12), V(0.28, -0.17, 0.08), V(0.36, -0.17, -0.0), V(0.24, -0.17, 0.0)], Y * 0.02) and q.prism([V(0.17, -0.22, 0.12), V(0.17, -0.1, 0.12), V(0.3, -0.1, 0.01), V(0.3, -0.22, 0.01)], Z * 0.015))
        else:
            d('steel', lambda q: q.cyl(V(0.15, -0.04, 0.56), 0.05, 0.12, axis=V(0, 0, 1), r2=0.08, seg=12))
            slippers(d, 'red')
    # 1, 0: deepest of all, the same again, only smaller
    p, d = nook((1, 0), 'worm_sign', 'wood', 0.82, (0.36, 0.17), 0.72, lambda q: [q.cyl(V(e * 0.22, 0.02, 0.33), 0.016, 0.66, seg=6) for e in (-1, 1)], -6, deep=0.56, at=(0, -0.17, 0.18))
    d('red', lambda q: [q.blob(V(e * 0.22, 0.02, 0.68), (0.026, 0.026, 0.034), seg=7, rings=5) for e in (-1, 1)] and boxes(q, (-0.1, 0.1, -0.17, 0.1, 0, 0.26), bev=0.02))
    d('paper', lambda q: q.box(V(-0.37, -0.03, 0.29), V(0.37, 0.0, 0.65), 0.008))
    d.w('black', 'HIER BOUWT', V(0, -0.031, 0.565), 0.074)
    d.w('red', 'WORM', V(0, -0.031, 0.4), 0.15)
    p, d = nook((1, 0), 'teaspoon_digger', 'digger', 0.06, (0.5, 0.18), 0.5, lambda q: boxes(q, (0.02, 0.42, -0.12, 0.12, 0.17, 0.36), (0.06, 0.24, -0.1, 0.1, 0.36, 0.56), bev=0.02), 0, at=(0.2, -0.18, 0.19))
    d('stripe', lambda q: [K.torus(q, V(x, y, 0.08), 0.052, 0.03, axis=Y, seg=14, ring=6) for x in (0.1, 0.22, 0.34) for y in (-0.13, 0.13)])       # buttons for wheels
    d('glass', lambda q: boxes(q, (0.05, 0.25, -0.105, 0.105, 0.4, 0.52)))
    d('wood', lambda q: K.bar(q, V(0.06, 0, 0.3), V(-0.16, 0, 0.76), 0.035, 0.035) and K.bar(q, V(-0.14, 0, 0.77), V(-0.42, 0, 0.62), 0.03, 0.03))
    d('red', lambda q: q.blob(V(-0.16, 0, 0.78), (0.035,) * 3, seg=8, rings=6))
    d('steel', lambda q: q.tube([V(-0.4, 0, 0.66), V(-0.42, 0, 0.45), V(-0.42, 0, 0.3)], [0.02, 0.016, 0.02], seg=6).lathe([(0.0, 0.17), (0.1, 0.19), (0.17, 0.26), (0.18, 0.29), (0.165, 0.29), (0.09, 0.215), (0.0, 0.2)], V(-0.42, 0, 0), seg=18))
    d('white', lambda q: [q.blob(V(-0.42 + 0.09 * math.cos(a), 0.09 * math.sin(a), 0.265), (0.03, 0.03, 0.036), seg=8, rings=5) for a in K.span(-2.7, 0.2, 4)])
    d('red', lambda q: q.blob(V(-0.42, 0.02, 0.32), (0.085, 0.09, 0.07), seg=12, rings=8))
    d('black', lambda q: q.blob(V(-0.42, -0.07, 0.32), (0.05, 0.04, 0.045), seg=9, rings=6) and [q.blob(V(-0.42 + x, 0.02 + y, 0.32 + z), (0.018, 0.018, 0.012), seg=6, rings=4) for x, y, z in ((0.05, -0.03, 0.05), (-0.05, -0.02, 0.05), (0.045, 0.04, 0.05), (-0.04, 0.05, 0.05))])
    worm(d, ((0.36, 0.05, 0.34), (0.44, 0.03, 0.44), (0.42, -0.02, 0.56), (0.38, -0.04, 0.66)), 0.045, (-0.7, -0.7))('yellow', lambda q: q.blob(V(0, 0, 0.045), (0.07, 0.07, 0.045), seg=11, rings=6).cyl(V(0, -0.01, 0.04), 0.085, 0.01, seg=14))
    p, d = nook((1, 0), 'worm_crew', 'wood_b', -0.84, (0.34, 0.17), 0.24, lambda q: boxes(q, (-0.18, 0.18, -0.17, 0.06, 0.05, 0.24), bev=0.01), 8, at=(0, -0.17, 0.18))      # a matchbox of stones
    d('hut', lambda q: boxes(q, (-0.185, 0.185, -0.1, 0.0, 0.045, 0.23)))
    d('rock', lambda q: [q.blob(V(x, y, 0.25), (0.06, 0.05, 0.05), seg=7, rings=5) for x, y in ((-0.1, -0.08), (0.02, -0.03), (0.11, -0.09))])
    for u, m, l_, z in ((-0.24, 'yellow', 0.6, 0.5), (0.0, 'white', 0.0, 0.58), (0.25, 'yellow', -0.6, 0.46)):
        worm(d, ((u * 1.2, 0.12, 0.03), (u * 1.4, 0.11, 0.15), (u, 0.09, 0.32), (u, 0.05, z)), 0.047, (l_, -1))(m, lambda q: q.blob(V(0, 0, 0.045), (0.07, 0.07, 0.045), seg=11, rings=6).cyl(V(0, -0.01, 0.04), 0.085, 0.01, seg=14))
    # 2, 0: under the ditch it leaks
    fr, v0, t0 = HOLES[2, 0]
    c = fr @ V(-0.62, 0, 0.42)
    c.z = v0 + G
    p, d = pet('mole_with_umbrella', 'mole', c, t0 + 14, 1.22, None, arms=((-0.14, -0.12, 0.24), (0.1, -0.14, 0.4)), at=(0, -0.2, 0.19), n=-Y)
    slippers(d, 'teal')
    d('wood', lambda q: q.cyl(V(0.1, -0.15, 0.55), 0.012, 0.5, seg=6))
    d('red', lambda q: q.lathe([(0.3, 0.66), (0.24, 0.73), (0.13, 0.785), (0.0, 0.8), (0.12, 0.77), (0.23, 0.715)], V(0.06, -0.12, 0), seg=8, smooth=False))
    p, d = nook((2, 0), 'leak', 'steel', 0.12, (0.2, 0.18), 0.34, lambda q: q.lathe([(0.0, 0.0), (0.14, 0.0), (0.19, 0.32), (0.175, 0.32), (0.13, 0.03), (0.0, 0.03)], seg=20), 0, at=(0, -0.17, 0.18))
    d('water', lambda q: q.cyl(V(0, 0, 0.27), 0.168, 0.02, seg=20) and [q.blob(V(0.02, 0, z), (0.026, 0.026, 0.04), seg=8, rings=6) for z in (0.42, 0.58, 0.76)])
    d('white', lambda q: q.tube([V(-0.18, 0, 0.32), V(0, 0, 0.5), V(0.18, 0, 0.32)], [0.008] * 3, seg=4))
    c = fr @ V(0.82, 0, 0.42)
    c.z = v0 + G
    p, d = pet('mole_afloat', 'mole', c, t0 - 16, 1.3, None, arms=((-0.2, -0.05, 0.36), (0.2, -0.05, 0.36)), eyes='shades', at=(0, -0.2145, 0.19), n=-Y)
    d('red', lambda q: K.torus(q, V(0, 0, 0.17), 0.17, 0.06, seg=20, ring=8))
    d('white', lambda q: [K.torus(q, V(0, 0, 0.17), 0.17, 0.063, seg=6, ring=8, a0=a, a1=a + 40) for a in (0, 90, 180, 270)])
    # 2, 1: the whispering bar
    p, d = nook((2, 1), 'whisper_bar', 'wood_b', -0.28, (0.5, 0.17), 0.42, lambda q: boxes(q, (-0.5, 0.5, -0.14, 0.02, 0, 0.36), (-0.54, 0.54, -0.17, 0.06, 0.36, 0.41), bev=0.012), 0, deep=0.52, at=(-0.36, -0.17, 0.2))
    d.w('cream', 'FLUISTERBAR', V(0.1, -0.141, 0.2), 0.088)
    d('teal', lambda q: q.lathe([(0.03, 0.41), (0.035, 0.52), (0.015, 0.56), (0.015, 0.62), (0.0, 0.62)], V(-0.36, -0.05, 0), seg=9))
    d('orange', lambda q: [q.lathe([(0.02, 0.41), (0.04, 0.5), (0.03, 0.5), (0.0, 0.43)], V(x, -0.08, 0), seg=9) for x in (0.12, 0.3)])
    body, bits, H = R.critter('frog', ((-0.16, -0.1, 0.34), (0.05, -0.14, 0.42)), True)
    M = Matrix.Translation((-0.08, 0.2, 0.0)) @ Matrix.Scale(1.32, 4)
    d('frog', lambda q: into(q, body, M))
    bits(lambda m2, fn, *a: d(m2, lambda q: into(q, fn, M)))
    d('white', lambda q: into(q, lambda s: s.cyl(V(0, 0, 0.115), 0.07, 0.03, seg=12), M @ H))
    p, d = nook((2, 1), 'snail_guest', 'wood', 0.6, (0.2, 0.17), 0.27, lambda q: q.cyl(V(0, 0, 0.12), 0.12, 0.24, seg=14).cyl(V(0, 0, 0.25), 0.18, 0.04, seg=18), 0, at=(0, -0.17, 0.18))
    K.snail(lambda m2, fn, *a: d(m2, lambda q: into(q, fn, Matrix.Translation((0, 0, 0.27)))), 1.45, turn=60)
    # 0, 1: rusks with little mice
    p, d = nook((0, 1), 'rusk_table', 'wood', -0.1, (0.42, 0.18), 0.34, lambda q: boxes(q, (-0.42, 0.42, -0.18, 0.18, 0.28, 0.33), (-0.38, -0.32, -0.15, 0.15, 0, 0.28), (0.32, 0.38, -0.15, 0.15, 0, 0.28), (-0.12, 0.12, -0.17, 0.1, 0.05, 0.28), bev=0.01), 0, deep=0.5)
    d('cream', lambda q: [q.cyl(V(x, -0.02, 0.35), 0.075, 0.035, seg=14) for x in (-0.3, -0.12, 0.06, 0.24)])
    r = random.Random(2)
    for m in ('pink', 'blue', 'white'):
        d(m, lambda q: [q.blob(V(x + r.uniform(-0.05, 0.05), -0.02 + r.uniform(-0.05, 0.05), 0.373), (0.013, 0.01, 0.01), seg=5, rings=3) for x in (-0.3, -0.12, 0.06, 0.24) for _ in range(5)])
    d('paper', lambda q: q.box(V(-0.44, 0.14, 0.52), V(0.44, 0.16, 0.77), 0.01) and [q.cyl(V(e * 0.4, 0.15, 0.38), 0.012, 0.76, seg=6) for e in (-1, 1)])
    d.w('red', 'MET MUISJES', V(0, 0.139, 0.645), 0.098)
    for nm, u, t, hat in (('mouse_midwife', -0.74, 6, 'white'), ('mouse_with_jar', 0.68, -24, 'red')):
        fr, v0, t0 = HOLES[0, 1]
        c = fr @ V(u, 0, 0.42)
        c.z = v0 + G
        p, d = pet(nm, 'mouse', c, t0 + t, 1.25, None, arms=((-0.12, -0.16, 0.26), (0.12, -0.16, 0.26)), at=(0, -0.207, 0.19), n=-Y)
        if hat == 'white':
            d('white', lambda q: q.prism([V(-0.09, -0.118, 0.3), V(0.09, -0.118, 0.3), V(0.11, -0.12, 0.06), V(-0.11, -0.12, 0.06)], V(0, -0.014, 0)))
            hd(d, 'white', lambda q: q.lathe([(0.08, 0.07), (0.1, 0.13), (0.0, 0.15)], seg=14))
            hd(d, 'red', lambda q: boxes(q, (-0.012, 0.012, -0.1, -0.085, 0.08, 0.135), (-0.03, 0.03, -0.1, -0.085, 0.097, 0.118)))
        else:
            d('glass', lambda q: q.cyl(V(0, -0.19, 0.25), 0.07, 0.17, seg=14))
            d('pink', lambda q: q.cyl(V(0, -0.19, 0.22), 0.06, 0.1, seg=12))
            d('red', lambda q: q.cyl(V(0, -0.19, 0.345), 0.074, 0.03, seg=14))
            scarf(d, 'yellow')
    # 0, 2: the cellar was finished first
    p, d = nook((0, 2), 'cellar_shelf', 'wood', 0.45, (0.55, 0.17), 0.8, lambda q: boxes(q, (-0.55, 0.55, -0.12, 0.12, 0.06, 0.1), (-0.55, 0.55, -0.12, 0.12, 0.42, 0.46), (-0.55, -0.51, -0.12, 0.12, 0, 0.78), (0.51, 0.55, -0.12, 0.12, 0, 0.78), (-0.08, 0.08, -0.17, 0.0, 0.1, 0.32), bev=0.008), 0, at=(0, -0.17, 0.2))
    for k, (x, z, m) in enumerate(((-0.4, 0.1, 'red'), (-0.24, 0.1, 'orange'), (0.24, 0.1, 'plum'), (0.4, 0.1, 'green'), (-0.38, 0.46, 'yellow'), (-0.2, 0.46, 'red'))):
        d(m, lambda q: q.cyl(V(x, -0.02, z + 0.09), 0.065, 0.17, seg=12))  # noqa: B023
        d('cream', lambda q: q.cyl(V(x, -0.02, z + 0.185), 0.07, 0.03, seg=12))  # noqa: B023
    d('green', lambda q: [q.lathe([(0.045, 0.46), (0.045, 0.6), (0.015, 0.66), (0.015, 0.73), (0.0, 0.73)], V(x, -0.02, 0), seg=10) for x in (0.05, 0.2, 0.36)])
    fr, v0, t0 = HOLES[0, 2]
    c = fr @ V(-0.68, 0, 0.42)
    c.z = v0 + G
    p, d = pet('mole_with_candle', 'mole', c, t0 + 16, 1.42, None, arms=((-0.15, -0.18, 0.32), (0.13, -0.12, 0.2)), at=(0, -0.235, 0.19), n=-Y)
    helmet(d)
    d('white', lambda q: q.cyl(V(-0.15, -0.2, 0.4), 0.025, 0.14, seg=8))
    d('lamp', lambda q: q.blob(V(-0.15, -0.2, 0.5), (0.018, 0.018, 0.034), seg=7, rings=5))
    d('blue', lambda q: q.prism([V(-0.09, -0.118, 0.3), V(0.09, -0.118, 0.3), V(0.11, -0.12, 0.06), V(-0.11, -0.12, 0.06)], V(0, -0.014, 0)))
    # 1, 2: a lesson in walking
    p, d = nook((1, 2), 'black_board', 'wood', -0.16, (0.42, 0.17), 0.8, lambda q: boxes(q, (-0.4, -0.35, -0.02, 0.03, 0, 0.76), (0.35, 0.4, -0.02, 0.03, 0, 0.76), (-0.12, 0.12, -0.17, 0.05, 0, 0.27), bev=0.01), 0, deep=0.5, at=(0, -0.17, 0.18))
    d('black', lambda q: q.box(V(-0.44, -0.05, 0.28), V(0.44, -0.02, 0.76), 0.012))
    d.w('white', 'OP JE', V(-0.12, -0.051, 0.64), 0.13)
    d.w('yellow', 'TENEN', V(-0.08, -0.051, 0.43), 0.15)
    d('white', lambda q: [q.blob(V(0.33 + 0.05 * (k % 2), -0.052, 0.36 + 0.08 * k), (0.018, 0.004, 0.03), seg=7, rings=4) for k in range(5)])
    for nm, u, t, k in (('rabbit_teacher', -0.84, 14, 1.1), ('rabbit_pupil', 0.42, 0, 0.92), ('rabbit_pupil', 0.985, 0, 0.88)):
        fr, v0, t0 = HOLES[1, 2]
        c = fr @ V(u, 0, 0.42 if k > 1 else 0.5)
        c.z = v0 + G
        p, d = pet(nm, 'rabbit', c, t0 + t, k, None, arms=((-0.17, -0.12, 0.4), (0.02, -0.13, 0.43)) if k > 1 else ((-0.18, -0.02, 0.36), (0.18, -0.02, 0.36)), at=(0, -0.165 * k if k > 1 else -0.165, 0.19), n=-Y)
        slippers(d, 'red' if k > 1 else 'teal')
        if k > 1:
            hd(d, 'black', lambda q: [K.torus(q, V(e * 0.045, -0.095, 0.026), 0.034, 0.006, axis=Y, seg=12, ring=4) for e in (-1, 1)])
        else:
            scarf(d, 'yellow')
    # 2, 2: under the toilet
    fr, v0, t0 = HOLES[2, 2]
    c = fr @ V(-0.55, 0, 0.42)
    c.z = v0 + G
    p, d = pet('hedgehog_with_peg', 'hedgehog', c, t0 + 12, 1.42, None, arms=((-0.16, -0.1, 0.2), (0.04, -0.15, 0.38)), at=(0, -0.235, 0.19), n=-Y)
    hd(d, 'wood', lambda q: q.box(V(-0.012, -0.2, -0.03), V(0.012, -0.13, 0.05), 0.003).box(V(-0.028, -0.19, -0.02), V(0.028, -0.16, -0.005), 0.003))
    p, d = nook((2, 2), 'letter', 'wood_b', 0.45, (0.46, 0.17), 0.74, lambda q: boxes(q, (-0.03, 0.03, 0.0, 0.05, 0, 0.7), (-0.14, 0.14, -0.17, 0.08, 0, 0.27), bev=0.01), 0, deep=0.56, at=(0, -0.17, 0.18))
    d('cream', lambda q: q.box(V(-0.46, -0.04, 0.28), V(0.46, 0.0, 0.73), 0.01))
    d.w('black', 'GEACHTE', V(0, -0.041, 0.635), 0.11)
    d.w('black', 'BOVENBUREN', V(0, -0.041, 0.49), 0.086)
    d('red', lambda q: K.heart(q, facing(V(0.34, -0.041, 0.35), -Y), 0.06, 0.02))
    d('black', lambda q: boxes(q, (-0.36, 0.2, -0.046, -0.038, 0.345, 0.36)))
    # the middle: she sat here before
    e = 0.02
    p, d = wall('old_clay', 'stone', XA + e, XB - e, YA + e, YB - e, G1 + 0.006, 1.2)
    scr(p, V(XA + 0.3, YA + 0.35, 1.2), Z, True)
    scr(p, V(XB - 0.3, YB - 0.35, 1.2), Z, False)
    clay = p
    c = V(0.15, 0.05, 1.2 + G)
    p, d = on(clay, 'old_nest', 'rock_b', c, (0.6, 0.55), 0.24, lambda q: q.lathe([(0.0, 0.0), (0.5, 0.0), (0.6, 0.12), (0.5, 0.23), (0.34, 0.14), (0.0, 0.1)], seg=20), 0, at=(-0.46, 0.0, 0.24))
    d('fossil', lambda q: [q.blob(V(0.3 * math.cos(a), 0.3 * math.sin(a), 0.22), (0.1, 0.1, 0.14), seg=12, rings=8) for a in (0.2, 1.4, 4.4, 5.4)])
    nest = p
    p, d = on(nest, 'old_bird', 'fossil', c + Z * 0.13, (0.17, 0.165), 0.5, lambda q: q.tube(*K.flowing([V(0, 0.42, 0.18), V(0, 0.2, 0.16), V(0, 0.0, 0.2), V(0, -0.14, 0.32), V(0, -0.16, 0.44)], [0.012, 0.028, 0.032, 0.024, 0.02], 4), seg=7), 20, at=(0, 0.05, 0.27))
    d('fossil', lambda q: q.blob(V(0, -0.2, 0.47), (0.055, 0.07, 0.05), seg=11, rings=7).cyl(V(0, -0.32, 0.45), 0.025, 0.16, axis=V(0, -1, -0.15), r2=0.004, seg=7))
    d('fossil', lambda q: [K.torus(q, V(0, 0.02 + 0.07 * k, 0.12), 0.1 - 0.012 * abs(k - 1), 0.011, axis=Y, seg=16, ring=5) for k in range(4)] and [q.tube([V(e * 0.05, -0.05, 0.2), V(e * 0.24, 0.0, 0.16), V(e * 0.2, 0.2, 0.1), V(e * 0.22, 0.38, 0.08)], [0.014, 0.012, 0.012, 0.005], seg=6) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.045, -0.225, 0.48), (0.014, 0.016, 0.016), seg=7, rings=5) for e in (-1, 1)])


earth()
turf()
undercarriage()
upper()
engine()
arm()
house()
house_up()
scaffold()
hut()
toilet()
ditch()
front()
aboard()
cellars()



def lighter(ratio=0.48, least=420):
    """Animals, burrows and birds have more faces than anybody can see at their size: they lose some of them where it's smoothest."""
    names = LIGHTER
    n = 0
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or not o.data.materials or o.data.materials[0].name not in names or len(o.data.polygons) * 2 < least:
            continue
        a = len(o.data.polygons)
        m = o.modifiers.new('lighter', 'DECIMATE')
        m.ratio = ratio
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier='lighter')
        n += a - len(o.data.polygons)
    return n


# ===================================================================== put together =====================================================================
K.fewer_shades(K.FAMILIES + (('white', 'paper'), ('mask', 'dark'), ('brass', 'gold')))
B.join()
print('faces nobody sees:', K.cull_hidden(), 'and too many:', lighter())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.64, edge=0.13, grime=0.08, base=0.95, decal_ao=0.35,
                   grain=GRAIN)
    print('meshes saved:', K.mix_colours(ROOT, 'excavator'))
B.save(ROOT, 'excavator')
