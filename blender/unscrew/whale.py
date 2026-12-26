"""The whale for Unscrew: the whale has the hiccups, and that's bad news for the café in its belly.

It lies half in a block of sea with its mouth open and its tail up. HIK! From its blowhole comes a fountain with a café guest on top, coffee and all.
Outside everybody has a cure: a tug with a giant spoon of sugar, the captain of the Zwaluw (of harbourcrane.py, by way of airport.py) with a loud BOE!
Inside is a fishing village between the ribs, with the café at the front, where nobody lets go of a cup. Under the café is what causes the hiccups.
The sides of the sea are clear: on its bed the sea horses run their race. And under the whale, last of all, her calf. Nothing is static.

Builds the scene from scratch, saves blender/unscrew/whale.blend and exports games/unscrew/real/whale.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/whale.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, outwards, or down from the foundation:
  * the whale's skin comes off outwards, and its upper half stands on nothing: every panel has its own screws;
  * under water the clear sides come off first, and whoever is on the sea bed has the screw on the head;
  * whatever stands on the water hides a screw of the water.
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
from unscrew_kit import Fine, Shape, at_, bx, decal, facing, into, place, solid  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1851)
PI, GAP, D2R = math.pi, 0.007, math.pi / 180
V, X, Y, Z = R.V, R.X, R.Y, R.Z
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'whale': ('#4a7fb5', 0.5), 'whale_b': ('#36659a', 0.55), 'belly': ('#eef0ea', 0.6), 'belly_b': ('#b9c9d2', 0.7), 'mouth': ('#e58a92', 0.6), 'tongue': ('#ef9ea2', 0.55), 'baleen': ('#f1e2bd', 0.8), 'rib': ('#f6ecd6', 0.7), 'flesh': ('#d9707c', 0.7),
    'sea': ('#2f93ad', 0.16, 0.05), 'sea_b': ('#57b3c2', 0.3), 'foam': ('#f4fbf8', 0.6), 'deep': ('#2b8fc4', 0.06, 0.0, 0.0, 0.13), 'bay': ('#3f9d9c', 0.2), 'spray': ('#d8f1f5', 0.15, 0, 0.25, 0.62),
    'sand': ('#d9b48c', 0.95), 'sand_b': ('#c4986e', 0.95), 'slab': ('#a9a4a0', 0.95), 'rock': ('#8d8a94', 0.95), 'rock_b': ('#a5a1a8', 0.95), 'coral': ('#f0705c', 0.8), 'coral_b': ('#f2a13e', 0.8), 'coral_c': ('#b673c4', 0.8), 'weed': ('#4c9a5b', 0.8), 'weed_b': ('#7cb84f', 0.8), 'shell': ('#f6d9c4', 0.6),
    'wall': ('#f7efe0', 0.85), 'wall_b': ('#e9b64b', 0.85), 'wall_c': ('#8fb7c9', 0.85), 'roof': ('#c9503c', 0.85), 'roof_b': ('#a53d2e', 0.85), 'roof_c': ('#4c5a6e', 0.85), 'trim': ('#fdfaf2', 0.7), 'door': ('#2f6b5b', 0.7), 'awning': ('#d8433f', 0.8), 'boat': ('#d8433f', 0.45), 'boat_b': ('#f7f3e8', 0.5), 'boat_c': ('#2c4a78', 0.45),
    'wood': ('#c8945c', 0.8), 'wood_b': ('#8f5f3c', 0.8), 'deck': ('#d2a56e', 0.75), 'crate': ('#c49460', 0.9), 'black': ('#26252b', 0.5), 'dark': ('#4a4a55', 0.7), 'iron': ('#3b3d47', 0.5, 0.2), 'steel': ('#c4cbd2', 0.32, 0.5), 'gold': ('#e3b049', 0.32, 0.5), 'white': ('#fbf8f0', 0.7), 'paper': ('#fdf6e3', 0.9), 'cup': ('#fdfbf5', 0.4), 'coffee': ('#6b4126', 0.4),
    'red': ('#d8433f', 0.6), 'yellow': ('#f5c13c', 0.6), 'green': ('#4f9a5a', 0.8), 'leaf': ('#6fae58', 0.9), 'blue': ('#3f7fc1', 0.6), 'teal': ('#2f9c95', 0.7), 'plum': ('#87508f', 0.8), 'pink': ('#f3a9b0', 0.7), 'orange': ('#f08a3c', 0.7), 'navy': ('#35426b', 0.85), 'sky': ('#a9cfe2', 0.8),
    'skin': ('#f1c09a', 0.75), 'skin_b': ('#a86e4b', 0.75), 'hair': ('#5d4030', 0.9), 'grey': ('#d2cec6', 0.9), 'ginger': ('#d3743a', 0.9), 'blond': ('#e9c36a', 0.9), 'denim': ('#4f6f96', 0.9),
    'cat': ('#e39a4e', 0.9), 'dog': ('#c58a52', 0.9), 'mouse': ('#a9a4a0', 0.9), 'pale': ('#f3e7d3', 0.9), 'gull': ('#fbf8f0', 0.8), 'seal': ('#7f8792', 0.5), 'octo': ('#e2705f', 0.6), 'horse': ('#f2b23e', 0.6), 'horse_b': ('#e8735a', 0.6), 'horse_c': ('#8f7fd0', 0.6), 'shrimp': ('#f59a86', 0.6), 'crab': ('#e0523e', 0.6), 'shark': ('#7d93a8', 0.55), 'duck': ('#ffd43c', 0.4), 'beak': ('#f28a2b', 0.5),
    'snail': ('#e8b98a', 0.7), 'frog': ('#6fb04f', 0.6), 'bear': ('#8f5f3c', 0.9), 'bubble': ('#ffffff', 0.5), 'ink': ('#d8433f', 0.6),
    'glass': ('#cfe6ea', 0.08, 0, 0, 0.26), 'lamp': ('#ffe7ad', 0.4, 0, 1.4), 'lit': ('#ffd98a', 0.5, 0, 0.8), 'red_l': ('#ff5a46', 0.4, 0, 2.0),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor

def quick_parent(obj, parent):
    """K.link_parent() without a scene update for each piece: that took two thirds of the build. Everything here stands loose until it gets its parent."""
    if obj.parent or parent.parent:
        return slow_parent(obj, parent)
    m = obj.matrix_basis.copy()
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_basis.inverted()
    obj.matrix_basis = m
    return obj


def fewer_faces(sh, center, radii, seg=16, rings=8, shape=None):
    """Shape.blob() with no more faces than its size needs: there are a thousand little ones."""
    r = max(radii)
    seg = min(seg, 6 if r < 0.03 else 8 if r < 0.06 else 10 if r < 0.12 else 14 if r < 0.2 else 24)
    return full_blob(sh, center, radii, seg, min(rings, max(4, round(seg * 0.6))), shape)


def round_as(r):
    """How many sides something round needs at radius r."""
    return 6 if r < 0.025 else 8 if r < 0.06 else 10 if r < 0.1 else 14 if r < 0.2 else 18 if r < 0.35 else 99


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
plain_box = Shape.box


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


def lighter(ratio=0.5, face=0.0024):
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


# ===================================================================== the plan =====================================================================
# -y is the front. The whale lies along x with its mouth on the left, and is as wide as 3.7. Under z = SEA it is in the water.
GX0, GX1, GY0, GY1 = -4.7, 4.7, -3.5, 3.5
G0, G1 = 0.25, 0.5                               # the foundation
BED = 0.8                                        # the sea bed
SEA = 3.0                                        # the surface, and the bottom of the slabs of water that carry the boats
SB = 2.75
ZF = SEA + GAP
DK0, DK = 2.86, 3.0                             # the floor of the village
SK = 0.14                                        # how thick the whale's skin is
XJ = -2.2                                        # where its jaws begin
FLOOR, SLAB, SAND, DECK = {}, {}, {}, {}
LOOSE = set()                                    # these hide no screw, so that there are some left for the bottom


def on(host, name, m, c, half, h, look, turn=0.0, **k):
    k.setdefault('gap', GAP)
    return K.thing(B, name, m, c, half, h, look, None if name in LOOSE else host, turn, **k)


def stand(name, m, x, y, half, h, look, turn=0.0, **k):
    return on(R.host_at(FLOOR, x, y), name, m, V(x, y, ZF), half, h, look, turn, **k)


def man(name, coat, legs, c, turn, h, hair, style, arms, extra=None, host=None, mc=0.0):
    """Somebody who stands at c. extra(d, k) dresses them: d(m, fn) draws around their feet at h = 0.72."""
    def more(p, k):
        def d(m, fn, paint=False):
            o = deco(p, m, into(Shape(), fn, Matrix.Scale(k, 4)))
            return decal(o) if paint else o
        extra(d, k)
    if host is not None and name not in LOOSE:
        anchor(host, V(*c) - Z * GAP, Z)
    return K.folk(B, name, coat, legs, V(*c), turn, h, hair, style, arms, more if extra else None, mc)


hold = R.hold


def txt(d, m, s, o, n, h, depth=0.008, fat=0.003, sp=1.05, tilt=0.0):
    """Lettering on something drawn with a deco(): through o, looking along n."""
    fr = facing(V(*o), n) @ Matrix.Rotation(tilt * D2R, 4, 'Z')
    d(m, lambda q: K.letters(q, s, fr, h, depth, fat, sp), True)


def tb(q, pts, r, n=3, seg=6):
    """A soft line through points."""
    P, rr = K.flowing([V(*p) for p in pts], r, n)
    return rope(q, P, rr, seg)


def bl(q, c, r, seg=10, rings=7):
    return q.blob(V(*c), r if isinstance(r, tuple) else (r,) * 3, seg=seg, rings=rings)


def chair_look(m2=None):
    """A gilt orchestra chair, looking to -y, with its seat at 0.28."""
    def look(q):
        for x in (-0.13, 0.13):
            q.box(V(x - 0.014, -0.13, 0), V(x + 0.014, -0.1, 0.26)).box(V(x - 0.014, 0.12, 0), V(x + 0.014, 0.148, 0.62))
        q.box(V(-0.15, -0.14, 0.245), V(0.15, 0.15, 0.275), 0.006).box(V(-0.144, 0.12, 0.54), V(0.144, 0.148, 0.62), 0.008).box(V(-0.13, 0.125, 0.4), V(0.13, 0.143, 0.44))
        q.box(V(-0.125, -0.122, 0.1), V(0.125, -0.108, 0.12)).box(V(-0.137, -0.1, 0.14), V(-0.123, 0.12, 0.16)).box(V(0.123, -0.1, 0.14), V(0.137, 0.12, 0.16))
    return look


def sitter(name, m, x, y, turn, coat, z=None, h=0.83, host=None, seat='curtain_b', look=None, sz=0.29, sy=0.02, **kw):
    """Somebody on a chair: one part, with the screw on the head. Returns the part, deco() and the frame of the head."""
    c = V(x, y, ZF if z is None else z)
    fn = look or chair_look()
    p, d = on(host or R.host_at(FLOOR, x, y), name, m, c, (0.2, 0.2), h, fn, turn, at=(0, sy + kw.pop('sx', 0.0), h))
    if seat and not look:
        d(seat, lambda q: q.box(V(-0.135, -0.13, 0.27), V(0.135, 0.12, 0.3), 0.012))
    g = at_(c, turn)
    up = K.human(B, p, g @ Matrix.Translation((0, sy, sz)), coat, **kw)
    return p, d, g.inverted() @ up


V_T = lambda x, y, z: Matrix.Translation((x, y, z))  # noqa: E731


# ===================================================================== the whale =====================================================================
BODY = K.Curve([(-2.2, 3.35, 2.15, 1.7, 1.78), (-1.0, 3.38, 2.2, 1.72, 1.86), (0.5, 3.42, 2.0, 1.66, 1.74), (1.5, 3.55, 1.6, 1.42, 1.4), (2.4, 3.85, 1.08, 1.05, 0.98)])   # centre, up, down, half width


def body(x, t, d=0.0):
    """The point of the whale's back at x and at t degrees from the top (90 = the front, -90 = the back), d outside its skin."""
    c, u, l_, w = BODY(x)
    s, k = math.sin(t * D2R), math.cos(t * D2R)
    h = u if k > 0 else l_
    p = V(x, -w * s, c + h * k)
    return p + body_n(x, t) * d if d else p


def body_n(x, t):
    a = body(min(x + 0.02, 2.4), t) - body(max(x - 0.02, -2.2), t)
    b = body(x, t + 1) - body(x, t - 1)
    n = a.cross(b).normalized()
    c = BODY(x)[0]
    return n if n.dot(V(0, body(x, t).y, body(x, t).z - c)) > 0 else -n


def jaw_u(x):
    return min(max((XJ - x) / 2.32, 0.0), 1.0)


def blunt(u):
    """Finer steps towards the tip of the snout, where it is roundest."""
    return u if u < 0.5 else 0.5 + 0.4995 * math.sin((min(u, 1.0) - 0.5) * PI)


def upper(u, t, d=0.0):
    """The upper jaw: u from the hinge to the snout, t from -90 to 90 over the top; d inside it shrinks it."""
    u = blunt(u)
    rim = 3.35 + 0.98 * u ** 0.95
    w = 1.78 * math.sqrt(max(0.0, 1 - u ** 3.2)) + d
    h = 2.15 * max(0.0, 1 - u ** 2.5) ** 0.62 + 0.12 * u + d
    s, k = math.sin(t * D2R), math.cos(t * D2R)
    return V(XJ - 2.32 * u - (d if u > 0.5 else 0) * (u - 0.5) * 2, -max(w, 0.03) * s, rim + max(h, 0.05) * k)


def lower(u, t, d=0.0):
    """The lower jaw: t from -90 to 90 under the chin."""
    return lower_at(blunt(u), t, d)


def lower_at(u, t, d=0.0):
    rim = 3.35 - 0.27 * min(1.0, u * 1.5)
    w = 1.78 * math.sqrt(max(0.0, 1 - u ** 3.4)) + d
    h = 1.7 * max(0.0, 1 - u ** 2.3) ** 0.6 + d
    s, k = math.sin(t * D2R), math.cos(t * D2R)
    return V(XJ - 2.34 * u - (d if u > 0.5 else 0) * (u - 0.5) * 2, -max(w, 0.03) * s, rim - max(h, 0.05) * k)


def half_sea(x):
    """Half the width of the whale where it comes out of the water."""
    if x < XJ:
        u = (XJ - x) / 2.34
        return 0.0 if u >= 1 else max(abs(lower_at(u, t).y) for t in range(60, 91, 3)) + 0.02
    if x > 2.4:
        return 0.0
    ys = [abs(body(x, t).y) for t in range(90, 181, 2) if SB - 0.05 < body(x, t).z < SEA + 0.02]
    return max(ys) + 0.01 if ys else 0.0


TAIL = K.flowing([V(2.4, 0, 3.85), V(3.02, 0, 4.12), V(3.5, 0, 4.66), V(3.78, 0, 5.3), V(3.96, 0, 5.95)], [1.0, 0.7, 0.48, 0.34, 0.26], 4)[0]
TAIL_R = K.Curve([(0, 0.98, 1.08), (4, 0.72, 0.72), (8, 0.5, 0.44), (12, 0.36, 0.28), (16, 0.3, 0.17)])


def tail(i, t, d=0.0):
    f = min(int(i), len(TAIL) - 2)
    c = TAIL[f].lerp(TAIL[f + 1], i - f)
    a, b = TAIL[max(0, round(i) - 1)], TAIL[min(len(TAIL) - 1, round(i) + 1)]
    T = V(1, 0, 0) if i < 0.5 else (b - a).normalized()
    N = V(-T.z, 0, T.x)
    ry, rn = TAIL_R(i)
    return c - Y * ((ry + d) * math.sin(t * D2R)) + N * ((rn + d) * math.cos(t * D2R))


XS = (-2.2, -0.95, 0.6, 1.5, 2.4)                # where the panels of its skin meet
TOP = 50                                         # above the terrace the skin begins here


def panel(name, m, f, a, b, fine, coarse, screws, d=SK):
    """A curved piece of skin: f(a, t, d) over a and t, with its screws at (a, t, minCx), each in a flat boss like a barnacle."""
    q = Fine()
    K.shell(q, lambda p, t: f(p, t), lambda p, t: f(p, t, -d), a, b, fine, coarse)
    p = part(name, m, q)
    for u, t, mc in screws:
        o = f(u, t)
        e = 0.02
        n = (f(u + e * (1 if u + e < a[1] else -1), t) - o).cross(f(u, t + 1) - o).normalized()
        if n.dot(f(u, t, 0.1) - o) < 0:
            n = -n
        deco(p, 'belly_b' if t > 100 or t < -100 or f is lower else 'whale_b', Shape().cyl(o + n * 0.015, 0.15, 0.05, axis=n, seg=18, r2=0.135))
        scr(p, o + n * 0.04, n, not mc, mc)
    return p


def sleek(q):
    """The paint on its back follows its curves."""
    for f in q.bm.faces:
        f.smooth = True
    return q


def bolt(p, o, n, m='belly_b', mc=0.0, out=0.1):
    """A barnacle on a curved panel, sticking out level, with a screw on it: nothing under water may point down, at the foundation."""
    n = V(n.x, n.y, 0).normalized()
    deco(p, m, Shape().cyl(o + n * (out - 0.1), 0.145, 0.2, axis=n, seg=18, r2=0.135))
    scr(p, o + n * out, n, not mc, mc)


def lining(p, xa, xb, t0, t1):
    """Inside it is pink."""
    q = Shape()
    K.skin(q, lambda x, t: (body(x, t, -SK - 0.012), -body_n(x, t)), (xa, xb), (t0, t1), (4, 7), 0.0)
    deco(p, 'mouth', sleek(q))


def t_at(x, z):
    """Where on the belly it is z high."""
    c, u, l_, w = BODY(x)
    return 180 - math.acos(max(-1, min(1, (c - z) / l_))) / D2R


def whale():
    e = 0.003
    P = {}
    for i, (a, b) in enumerate(zip(XS, XS[1:])):
        xa, xb = a + (e if i else 0.004), b - e
        xm = (a + b) / 2
        for s, side in ((1, 'front'), (-1, 'back')):
            top = TOP if i in (1, 2) and s > 0 else 101
            p = panel('whale_skin', 'whale', body, (xa, xb), (0.25 * s, top * s), (8 if i < 2 else 6, 9 if top > 60 else 6), (2, 6 if top > 60 else 4), ((xm - 0.05, 24 * s, 0), (xm + 0.1, (78 if top > 60 else 45) * s, 0.12)) if top > 60 and (i, s) != (1, -1) else (((xm - 0.5, 24 * s, 0), (xm - 0.5, 72 * s, 0.1)) if s < 0 else ((xm - 0.3, 30, 0), (xm + 0.3, 24, 0.1))))
            P[i, side] = p
            lining(p, xa, xb, 0.5 * s, (top - 1) * s)
            q = Shape()                           # its darker back
            K.skin(q, lambda x, t: (body(x, t), body_n(x, t)), (xa, xb), (0.25 * s, 0.25 * s + (3 * (top - 0.25) / 9 if top > 60 else 4 * (top - 0.25) / 6) * s), (8 if i < 2 else 6, 3 if top > 60 else 4), 0.006)
            decal(deco(p, 'whale_b', sleek(q)))
        for s in (1, -1):
            p = panel('whale_belly', 'belly', body, (xa, xb), (101.5 * s, 179.6 * s), (8 if i < 2 else 6, 9), (2, 5), ())
            for x, z, mc in (((-1.95, 1.95, 0), (-1.25, 1.85, 0.1)), ((-0.5, 2.4, 0), (0.15, 2.0, 0.1)), ((1.05, 2.4, 0), (0.8, 2.02, 0.15)), ((1.68, 3.24, 0), (2.2, 3.24, 0.15)))[i]:
                t = t_at(x, z) * s
                bolt(p, body(x, t), V(0, -s, 0), mc=mc, out=0.045 if i == 3 else 0.1)
            lining(p, xa, xb, 102 * s, 179 * s)
            q = Shape()
            for t in range(110, 178, 9):          # the grooves in its throat and belly
                if i < 2 or t > 128 and i < 3:
                    K.skin(q, lambda x, tt: (body(x, tt), body_n(x, tt)), (xa, xb), (t * s, (t + 2.2) * s), (8 if i < 2 else 6, 1), 0.008)
            if q.bm.faces:
                decal(deco(p, 'belly_b', q))
            else:
                q.bm.free()
    # ----- the head: two halves of the upper jaw, each in two, and the chin
    for s in (1, -1):
        for k, (a, b) in enumerate(((0.002, 0.5), (0.505, 1.0))):
            p = panel('whale_head', 'whale', upper, (a, b), (0.25 * s, 90 * s), (8, 8), (3, 5), (((0.22, 28 * s, 0), (0.36, 62 * s, 0.1)) if k == 0 else ((0.66, 34 * s, 0),)))
            P['head', k, s] = p
            q = Shape()
            U = lambda u, t: (upper(u, t), (upper(u, t, 0.1) - upper(u, t)).normalized())  # noqa: E731
            K.skin(q, U, (a, b), (0.25 * s, 34 * s), (8, 3), 0.006)
            decal(deco(p, 'whale_b', sleek(q)))
            lip = Shape()
            P_ = [upper(u, 90 * s, 0.0) for u in K.span(a, b, 10)] + ([V(upper(1, 90).x - 0.01, 0, upper(1, 90).z)] if k else [])
            rope(lip, P_, [0.055] * len(P_), 7)
            deco(p, 'belly', lip)
            # baleen, like a curtain of beads
            bal = Shape()
            for u in K.span(max(a, 0.12) + 0.02, min(b, 0.97) - 0.02, 11 if k else 8):
                o, o2 = upper(u, 88 * s, -0.12), upper(min(u + 0.03, 0.99), 88 * s, -0.12)
                w = (o2 - o)
                h = (0.12 + 0.62 * u) * (1 if u < 0.85 else 0.75)
                bal.prism([o - w * 0.42 + Z * 0.06, o + w * 0.42 + Z * 0.06, o + w * 0.3 - Z * h, o - w * 0.3 - Z * h], Y * 0.03 * -s)
            deco(p, 'baleen', bal)
            pal = Shape()                         # the roof of its mouth
            K.sheet(pal, [[upper(u, t * s, -0.17) for t in K.span(1, 88, 6)] for u in K.span(a, min(b, 0.97), 6)], 0.02)
            deco(p, 'mouth', pal)
            if k == 0:
                eye(p, s)
        p = panel('whale_chin', 'belly', lower, (0.002, 0.998), (0.3 * s, 90 * s), (14, 9), (4, 4), ())
        for u, t, mc in ((0.28, 58, 0), (0.62, 50, 0.1)):
            bolt(p, lower(u, t * s), lower(u, t * s, 0.1) - lower(u, t * s), mc=mc)
        q = Shape()
        for t in range(6, 88, 9):
            K.skin(q, lambda u, tt: (lower(u, tt), (lower(u, tt, 0.1) - lower(u, tt)).normalized()), (0.002, 0.93), (t * s, (t + 2.4) * s), (13, 1), 0.012)
        decal(deco(p, 'belly_b', q))
        lip = Shape()
        rope(lip, [lower(u, 90 * s, 0.0) + Z * 0.01 for u in K.span(0.0, 0.998, 14)] + [V(lower(1, 90).x - 0.01, 0, lower(1, 90).z + 0.01)], [0.06] * 16, 7)
        deco(p, 'whale', lip)
        gum = Shape()
        K.sheet(gum, [[lower(u, t * s, -0.17) for t in K.span(20, 88, 4)] for u in K.span(0.0, 0.97, 8)], -0.02)
        deco(p, 'mouth', gum)
    # ----- the tail
    for s in (1, -1):
        p = panel('whale_tail', 'whale', tail, (0.05, 6.0), (0.3 * s, 179.7 * s), (7, 16), (2, 6), ((3.2, 38 * s, 0), (4.0, 84 * s, 0.1)))
        q = Shape()
        T_ = lambda i, t: (tail(i, t), (tail(i, t, 0.1) - tail(i, t)).normalized())  # noqa: E731
        K.skin(q, T_, (0.05, 6.0), (0.3 * s, 33.94 * s), (7, 3), 0.006)
        decal(deco(p, 'whale_b', sleek(q)))
        q = Shape()
        K.skin(q, T_, (0.05, 6.0), (123.64 * s, 179.7 * s), (7, 5), 0.006)
        decal(deco(p, 'belly', sleek(q)))
    f = Fine()
    for bm, n, m in ((f.bm, 10, 18), (f.px.bm, 3, 8)):
        rings = [[tail(i, 360 * k / m) for k in range(m)] for i in K.span(6.04, 16, n)]
        t_ = Shape()
        K.loft(t_, rings)
        me = bpy.data.meshes.new('tmp')
        t_.bm.to_mesh(me)
        t_.bm.free()
        bm.from_mesh(me)
    p = part('whale_tail_end', 'whale', f)
    for i, t, mc in ((8.2, 70, 0), (9.5, -80, 0.1)):
        o = tail(i, t)
        n = (tail(i, t, 0.1) - o).normalized()
        deco(p, 'whale_b', Shape().cyl(o + n * 0.0, 0.14, 0.07, axis=n, seg=18, r2=0.13))
        scr(p, o + n * 0.035, n, not mc, mc)
    # ----- the flukes, turned a little to the front so that you see them
    T = V(0.3, 0, 0.954).normalized()
    S = Matrix.Rotation(34 * D2R, 3, T) @ V(0, -1, 0)
    N = T.cross(S)
    c = TAIL[-1] + T * 0.06
    lead = lambda s: -0.12 + 0.62 * s ** 1.35  # noqa: E731
    trail = lambda s: 0.4 + 0.5 * math.sin(s * PI * 0.64) * (1 - s ** 6) + 0.16 * s ** 6  # noqa: E731
    for g in (1, -1):
        G = lambda s, v, w, g=g: c + S * (g * 1.72 * s) + T * (lead(s) + (trail(s) - lead(s)) * v) + N * (w + 0.22 * s * s)  # noqa: E731, B023
        f = Fine()
        for bm, n, m in ((f.bm, 12, 6), (f.px.bm, 4, 1)):
            th = lambda s, v: (0.1 * (1 - s ** 3) + 0.02) * (0.45 + 0.55 * math.sin(PI * min(max(v, 0.04), 0.96)) ** 0.5)  # noqa: E731
            ss = [0.005 + 0.995 * k / n for k in range(n + 1)]
            K.slab_into(bm, [[G(s, v, th(s, v)) for v in K.span(0, 1, m)] for s in ss], [[G(s, v, -th(s, v)) for v in K.span(0, 1, m)] for s in ss])
        p = part('whale_fluke', 'whale', f)
        q = Shape()
        K.skin(q, lambda s, v: (G(s, v, -(0.1 * (1 - s ** 3) + 0.02) * (0.45 + 0.55 * math.sin(PI * min(max(v, 0.04), 0.96)) ** 0.5)), -N), (0.12, 0.9), (0.2, 0.75), (8, 3), 0.006)
        decal(deco(p, 'belly', sleek(q)))
        o = G(0.36, 0.5, 0.11)
        deco(p, 'whale_b', Shape().cyl(o - N * 0.02, 0.15, 0.08, axis=N, seg=18))
        scr(p, o + N * 0.02, N, True)
        P['fluke', g] = p
        P['G', g] = G
    P['fluke_frame'] = (c, S, T, N)
    # ----- fins: two in the water, and a small one on its back
    for s in (1, -1):
        o, tip = V(-1.55, -1.5 * s, 2.25), V(-0.35, -3.0 * s, 1.45)
        d = (tip - o).normalized()
        w = V(1, 0.45 * s, 0.1).normalized()
        w = (w - d * w.dot(d)).normalized()
        n = d.cross(w) * (1 if d.cross(w).z > 0 else -1)
        L = (tip - o).length
        G = lambda u, v, h: o + d * (L * u) + w * ((0.36 * (1 - u ** 2.6) + 0.05) * (v - 0.35) * 2 * (0.75 + 0.5 * math.sin(PI * min(1, u * 1.3)))) + n * (h * (0.09 * (1 - u) + 0.03) * (0.3 + math.sin(PI * min(max(v, 0.05), 0.95)) ** 0.6) - 0.22 * u * u)  # noqa: E731, B023
        f = Fine()
        for bm, a, b in ((f.bm, 10, 5), (f.px.bm, 3, 1)):
            K.slab_into(bm, [[G(u, v, 1) for v in K.span(0, 1, b)] for u in K.span(0, 1, a)], [[G(u, v, -1) for v in K.span(0, 1, b)] for u in K.span(0, 1, a)])
        p = part('whale_fin', 'whale', f)
        q = G(0.42, 0.45, 1)
        deco(p, 'whale_b', Shape().cyl(q, 0.15, 0.08, axis=n, seg=18))
        scr(p, q + n * 0.04, n, True)
        b_ = Shape()
        for k in range(5):
            b_.blob(G(0.5 + 0.1 * k, 0.03, 0), (0.05, 0.05, 0.05), seg=8, rings=5)
        deco(p, 'belly', b_)
    return P


def eye(p, s):
    o = upper(0.17, 74 * s)
    n = (upper(0.17, 74 * s, 0.1) - o).normalized()
    fr = facing(o, V(n.x - 0.25, n.y, 0))
    sc = lambda fn: into(Shape(), fn, fr)  # noqa: E731
    deco(p, 'belly', sc(lambda q: q.blob(V(0, 0, 0), (0.25, 0.23, 0.1), seg=20, rings=12)))
    deco(p, 'white', sc(lambda q: q.blob(V(0, 0, 0.05), (0.19, 0.185, 0.1), seg=18, rings=12)))
    deco(p, 'black', sc(lambda q: q.blob(V(-0.03 * s, 0.05, 0.12), (0.095, 0.105, 0.05), seg=16, rings=10)))
    deco(p, 'white', sc(lambda q: q.blob(V(-0.06 * s, 0.095, 0.165), (0.03, 0.03, 0.012), seg=9, rings=6)))
    P = [V(0.235 * math.cos(a), 0.0 + 0.205 * math.sin(a) - 0.04, 0.0) for a in K.span(0.35, PI - 0.35, 8)]
    deco(p, 'whale', sc(lambda q: K.sheet(q, [[v + V(0, 0.015, 0.03), v * 0.93 + V(0, 0.012, 0.13), v * 0.8 + V(0, -0.015, 0.165)] for v in P], 0.03)))
    # worried eyebrows
    deco(p, 'whale_b', sc(lambda q: tb(q, ((-0.22, 0.34 - 0.07 * -s, 0.03), (0, 0.4, 0.05), (0.22, 0.34 + 0.07 * -s, 0.03)), [0.025, 0.055, 0.025], 4, 8)))


# ===================================================================== the block of sea =====================================================================
def sea():
    SLAB.update(R.slabs(B, 'slab', (GX0, 0.0, GX1), (GY0, 0.0, GY1), G0, G1))
    e, th = 0.004, 0.12
    # ----- the bed
    for (x0, x1, y0, y1), host in SLAB.items():
        a, b, c, d = max(x0, GX0 + th + 0.012) + e, min(x1, GX1 - th - 0.012) - e, max(y0, GY0 + th + 0.012) + e, min(y1, GY1 - th - 0.012) - e
        p = part('sea_bed', 'sand', bx(a, b, c, d, G1 + 0.006, BED, 0.35), bev=0.02)
        SAND[x0, x1, y0, y1] = p
        q = Shape()
        for _ in range(16):                       # ripples in the sand
            x, y = RND.uniform(a + 0.4, b - 0.4), RND.uniform(c + 0.15, d - 0.15)
            q.tube([V(x - 0.26, y, BED - 0.004), V(x - 0.08, y + 0.04, BED + 0.006), V(x + 0.09, y - 0.03, BED + 0.006), V(x + 0.27, y + 0.02, BED - 0.004)], [0.008, 0.02, 0.02, 0.008], seg=5)
        deco(p, 'sand_b', q)
        for x, y in (((a + b) / 2 - 1.4, (c + d) / 2), ((a + b) / 2 + 1.35, (c + d) / 2 + 0.2)):
            anchor(host, V(x, y, G1), Z)
        for x, y, mc in ((a + 0.3, (c if y0 < 0 else d) + (0.23 if y0 < 0 else -0.23), 0), (b - 0.3, (c if y0 < 0 else d) + (0.23 if y0 < 0 else -0.23), 0.1)):
            scr(p, V(x, y, BED), Z, not mc, mc)
    # ----- its clear sides
    z0, z1 = G1 + 0.006, SB - 0.004
    xs = (GX0, -1.55, 1.55, GX1)

    def side(lo, hi, o, ex, ln, n):
        p = part('sea_side', 'deep', solid(lo, hi, lambda q: q.box(lo, hi, 0)))
        q, r = Shape(), Shape()
        for u in ((0.45, ln - 0.45) if ln > 2.5 else (0.5, ln - 0.5)):
            c = o + ex * u + Z * 2.3
            q.cyl(c + n * 0.012, 0.17, 0.045, axis=n, seg=22)
            scr(p, c + n * 0.034, n, u < 1, 0 if u < 1 else 0.12)
            for k in range(3):                    # bubbles round it
                a = RND.uniform(0, 6.28)
                r.blob(c + n * 0.01 + ex * (0.27 * math.cos(a)) + Z * (0.27 * math.sin(a)), (0.03,) * 3, seg=8, rings=5)
        deco(p, 'sea_b', q)
        deco(p, 'foam', r)
    for a, b in zip(xs, xs[1:]):
        a, b = a + e * (a > GX0), b - e * (b < GX1)
        side(V(a, GY0, z0), V(b, GY0 + th, z1), V(a, GY0, 0), X, b - a, -Y)
        side(V(a, GY1 - th, z0), V(b, GY1, z1), V(b, GY1, 0), -X, b - a, Y)
    for c, d in ((GY0 + th + e, -e), (e, GY1 - th - e)):
        side(V(GX0, c, z0), V(GX0 + th, d, z1), V(GX0, d, 0), -Y, d - c, -X)
        side(V(GX1 - th, c, z0), V(GX1, d, z1), V(GX1, c, 0), Y, d - c, X)
    # ----- the surface, cut out round the whale
    cut = (GX0, -1.6, 1.4, GX1)
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(cut, cut[1:])):
            a, b = a + e * (i > 0), b - e * (i < 2)
            inner = [(x, s * max(half_sea(x) + 0.025, e)) for x in K.span(b, a, 26)]
            f = Fine()
            pts = [(a, s * abs(GY0)), (b, s * abs(GY0))] + inner
            if s > 0:
                pts = pts[::-1]
            f.prism([V(x, y, SB) for x, y in pts], Z * (SEA - SB))
            p = part('sea', 'sea', f)
            FLOOR[a - 0.01, b + 0.01, *sorted((0.0, s * 3.5))] = p
            fo, w = Shape(), Shape()
            line = [V(x, y + s * 0.02, SEA + 0.004) for x, y in inner if abs(y) > 0.05]
            if len(line) > 2:                     # foam round the whale
                rope(fo, line, [0.03 + 0.012 * math.sin(k * 1.9) for k in range(len(line))], 5)
            for _ in range(9 if i != 1 else 7):   # and little waves
                x, y = RND.uniform(a + 0.35, b - 0.35), s * RND.uniform(half_sea((a + b) / 2) + 0.4, 3.25)
                if abs(y) < half_sea(x) + 0.3:
                    continue
                k = RND.uniform(0.7, 1.2)
                w.tube([V(x - 0.2 * k, y, SEA - 0.005), V(x - 0.07 * k, y - 0.03, SEA + 0.012), V(x + 0.08 * k, y - 0.03, SEA + 0.012), V(x + 0.21 * k, y + 0.01, SEA - 0.005)], [0.006, 0.02, 0.02, 0.006], seg=5)
            edge = Shape()
            y = s * abs(GY0)
            K.sheet(edge, [[V(x, y + s * 0.006, SEA + 0.012), V(x, y + s * 0.006, SEA - 0.055 - 0.035 * math.sin(x * 5.2))] for x in K.span(a, b, 26)], 0.012 * -s)
            for xo, g in ((GX0, -1), (GX1, 1)):
                if xo in (a, b):
                    K.sheet(edge, [[V(xo + g * 0.006, yy, SEA + 0.012), V(xo + g * 0.006, yy, SEA - 0.055 - 0.035 * math.sin(yy * 5.2))] for yy in K.span(0.004 * s, 3.5 * s, 20)], 0.012 * g * s)
                    scr(p, V(xo + g * 0.02, s * 1.9, SEA - 0.125), X * g, True)
            deco(p, 'foam', edge)
            if fo.bm.faces:
                deco(p, 'foam', fo)
            else:
                fo.bm.free()
            deco(p, 'sea_b', w)
            for x, mc in ((a + 0.5, 0), (b - 0.5, 0.1)):
                scr(p, V(x, y + s * 0.012, SEA - 0.125), Y * s, not mc, mc)


# ===================================================================== in its belly =====================================================================
def inner_half(x, z, d):
    """Half the room inside the whale at x and height z, d from its skin."""
    c, u, l_, w = BODY(x)
    h = (u if z > c else l_) - SK - d
    return (w - SK - d) * math.sqrt(max(0.0, 1 - ((z - c) / h) ** 2))


def bones():
    for x in (-0.95, 0.6, 1.5):
        f = Fine()
        ts = (-97, 97)
        half = 0.085
        K.shell(f, lambda a, t: body(a, t, -SK - 0.19), lambda a, t: body(a, t, -SK - 0.33), (x - half, x + half), ts, (1, 28), (1, 14))
        p = part('rib', 'rib', f, bev=0.02)
        RIBS.append(p)
        for t, mc in ((-28, 0), (28, 0.0)):
            n = body_n(x, t)
            o = body(x, t, -SK - 0.19)
            deco(p, 'rib', Shape().cyl(o - n * 0.05, 0.13, 0.1, axis=n, seg=16))
            scr(p, o, n, not mc, mc)
    e = 0.004
    for i, (a, b) in enumerate(((-2.12, -0.98), (-0.976, 0.6), (0.604, 2.1))):
        xs = K.span(a, b, 10)
        hw = lambda x: min(inner_half(x, DK0, 0.02), inner_half(x, DK, 0.02))  # noqa: E731
        f = Fine()
        f.prism([V(x, -hw(x), DK0) for x in xs] + [V(x, hw(x), DK0) for x in xs[::-1]], Z * (DK - DK0))
        p = part('village_floor', 'bay' if i == 0 else 'deck', f)
        DECK[a - 0.002, b + 0.002, -2, 2] = p


# ===================================================================== small helpers for the crowd =====================================================================
TZ = ZF + 0.15                                   # on the terrace and the rafts
TERRACE = {}


def bed(name, m, x, y, half, h, look, turn=0.0, **k):
    return on(R.host_at(SAND, x, y), name, m, V(x, y, BED + GAP), half, h, look, turn, **k)


def inn(name, m, x, y, half, h, look, turn=0.0, **k):
    return on(R.host_at(DECK, x, y), name, m, V(x, y, DK + GAP), half, h, look, turn, **k)


def hull(q, L, W, H, bow=0.22):
    """A boat with its bow at -x, full of deck."""
    R_ = []
    for s in K.span(-1, 1, 12):
        w = W * (max(0.0, 1 - max(0.0, -s) ** 2.6) ** 0.75 * (1 - 0.22 * max(0.0, s) ** 3)) + 0.015
        z = H + bow * max(0.0, -s) ** 2.2 + 0.05 * max(0.0, s) ** 2
        x, xb = s * L / 2, s * L / 2 * (0.86 if s < 0 else 0.95)
        R_.append([V(x, -w, z), V((x + xb) / 2, -w * 0.97, z * 0.5), V(xb, -w * 0.82, 0), V(xb, w * 0.82, 0), V((x + xb) / 2, w * 0.97, z * 0.5), V(x, w, z)])
    K.loft(q, R_, smooth=False)
    return [r[0] for r in R_] + [r[-1] for r in reversed(R_)]


def gunwale(d, m, L, W, H, r=0.032, bow=0.22):
    P = hull(Shape(), L, W, H, bow)
    d(m, lambda q: rope(q, [p + Z * r * 0.6 for p in P], [r] * len(P), 6, True))
    d('foam', lambda q: rope(q, [V(p.x * 0.93, p.y * 0.86 + (0.02 if p.y > 0 else -0.02), 0.012) for p in P], [0.035] * len(P), 5, True))


def balloon(q, w, h, tip, n=28):
    """A speech balloon in the plane y = 0 round the origin, with its tail to tip = (x, z)."""
    pts = [V(w * math.copysign(abs(math.cos(a)) ** 0.75, math.cos(a)), 0, h * math.copysign(abs(math.sin(a)) ** 0.75, math.sin(a))) for a in K.span(0, 2 * PI, n)[:-1]]
    q.prism([p - Y * 0.03 for p in pts], Y * 0.06, 0.012)
    a = math.atan2(tip[1], tip[0])
    m = V(math.cos(a) * w * 0.7, 0, math.sin(a) * h * 0.7)
    s = V(-math.sin(a), 0, math.cos(a)) * 0.1
    q.prism([m - s - Y * 0.028, m + s - Y * 0.028, V(tip[0], -0.028, tip[1])], Y * 0.056)


def cup(d, M, m='cup', splash=0.0):
    """A cup on its saucer; splash: so high has the coffee jumped out, with the cup on top of it."""
    D = lambda k, fn: d(k, lambda q: into(q, fn, M))  # noqa: E731
    D(m, lambda q: q.cyl(V(0, 0, 0.008), 0.055, 0.014, seg=12) and into(q, lambda s: s.lathe([(0.022, 0), (0.036, 0.02), (0.042, 0.06)], V(0, 0, 0), seg=10) and tb(s, ((0.04, 0, 0.05), (0.07, 0, 0.045), (0.036, 0, 0.018)), 0.007, 2, 5), V_T(0, 0, splash + 0.016)))
    if splash:
        D('coffee', lambda q: tb(q, ((0, 0, 0.01), (0.02, 0.01, splash * 0.5), (0, 0, splash + 0.02)), [0.03, 0.013, 0.026], 3, 6) and [bl(q, (0.05 * math.cos(a), 0.05 * math.sin(a), splash * (0.6 + 0.2 * math.sin(a * 3)) + 0.05), 0.014, 6, 5) for a in (0.5, 2.4, 4.4)])


def gull(d, M, wings=False, beak=0.0):
    D = lambda k, fn: d(k, lambda q: into(q, fn, M))  # noqa: E731
    D('gull', lambda q: K.blend(q, [(V(0, 0.03, 0.17), (0.075, 0.13, 0.075)), (V(0, -0.075, 0.27), (0.055, 0.06, 0.055)), (V(0, -0.05, 0.22), (0.045, 0.05, 0.06))], 0.034))
    if wings:
        D('grey', lambda q: [q.prism([V(e * 0.05, -0.06, 0.2), V(e * 0.2, -0.09, 0.33), V(e * 0.34, 0.02, 0.36), V(e * 0.2, 0.04, 0.3), V(e * 0.05, 0.11, 0.2)], Z * 0.015) for e in (-1, 1)])
    else:
        D('grey', lambda q: [bl(q, (e * 0.068, 0.06, 0.185), (0.02, 0.12, 0.05), 9, 6) for e in (-1, 1)])
    D('beak', lambda q: q.cyl(V(0, -0.155, 0.265 + 0.008 * beak), 0.017, 0.07, axis=V(0, -1, -0.2 + beak), r2=0.004, seg=6) and [q.box(V(e * 0.03 - 0.006, 0.0, 0.0), V(e * 0.03 + 0.006, 0.012, 0.11)).box(V(e * 0.03 - 0.02, -0.05, 0.0), V(e * 0.03 + 0.02, 0.012, 0.01)) for e in (-1, 1)])
    D('black', lambda q: [bl(q, (e * 0.043, -0.105, 0.285), 0.01, 6, 4) for e in (-1, 1)] and bl(q, (0, 0.17, 0.17), (0.03, 0.05, 0.015), 7, 5))


def raft(name, m, x, y, hx, hy, turn=0.0, z=0.15, barrels=True):
    p, d = stand(name, m, x, y, (hx, hy), z, lambda q: [q.box(V(-hx, -hy + (2 * hy) * i / 6 + 0.006, 0.04), V(hx, -hy + (2 * hy) * (i + 1) / 6 - 0.006, z), 0.012) for i in range(6)], turn, at=(-hx + 0.17, hy - 0.17, z))
    if barrels:
        d('orange', lambda q: [q.cyl(V(a * hx * 0.98, 0, 0.07), 0.085, hy * 1.7, axis=Y, seg=12) for a in (-1, 1)])
    d('foam', lambda q: rope(q, [V(a * (hx + 0.02), b * (hy + 0.02), 0.01) for a, b in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))], [0.03] * 8, 5, True))
    return p, d


# ===================================================================== above the water =====================================================================
def fountain():
    x, z = upper(0.2, 0).x, upper(0.2, 0).z
    c = V(x, 0, z + 0.03)
    h = 1.3
    p, d = on(None, 'fountain', 'spray', c, (0.2, 0.2), h, lambda q: (q.lathe([(0.17, 0.0), (0.13, 0.2), (0.12, 0.6), (0.17, 1.0), (0.3, h - 0.08), (0.28, h - 0.02), (0.1, h - 0.03)], V(0, 0, 0), seg=18), [tb(q, ((0.2 * math.cos(a), 0.2 * math.sin(a), h - 0.12), (0.42 * math.cos(a), 0.42 * math.sin(a), h + 0.02), (0.6 * math.cos(a), 0.6 * math.sin(a), h - 0.2), (0.68 * math.cos(a), 0.68 * math.sin(a), h - 0.55 - 0.1 * math.sin(a * 3))), [0.07, 0.06, 0.045, 0.015], 4, 7) for a in K.span(0.3, 2 * PI + 0.3, 8)[:-1]]), at=(0, -0.22, 0.55), n=-Y)
    d('foam', lambda q: K.torus(q, V(0, 0, 0.03), 0.19, 0.055, seg=20, ring=7) and q.cyl(V(0, -0.16, 0.55), 0.14, 0.11, axis=Y, seg=16) and [bl(q, (0.27 * math.cos(a), 0.27 * math.sin(a), h - 0.06), (0.08, 0.08, 0.055), 9, 6) for a in K.span(0, 2 * PI, 9)[:-1]] and
      [bl(q, (r_ * math.cos(a), r_ * math.sin(a), zz), 0.03, 7, 5) for a, r_, zz in ((0.2, 0.75, 0.45), (1.3, 0.72, 0.65), (2.6, 0.78, 0.4), (3.9, 0.74, 0.6), (5.2, 0.76, 0.35), (4.6, 0.35, h + 0.18), (1.0, 0.4, h + 0.15))])
    # a guest of the café, with his chair and all; he hasn't spilt a drop yet
    q_, d, H = sitter('flying_guest', 'wood', x, 0, -28, 'plum', z=c.z + h + GAP, host=p, seat='red', arms=((-0.24, -0.1, 0.33), (0.13, -0.24, 0.24)), trousers='dark', hair='grey', nod=6)
    cup(d, V_T(0.13, -0.24, 0.54), splash=0.12)
    d('black', lambda q: into(q, lambda s: s.cyl(V(0, 0, 0.62), 0.08, 0.1, seg=14) and s.cyl(V(0, 0, 0.57), 0.13, 0.014, seg=16), H @ V_T(0.02, 0, -0.02) @ V_T(0, 0, -0.03)))
    d('white', lambda q: into(q, lambda s: [bl(s, (e * 0.03, -0.09, 0.36), (0.04, 0.016, 0.014), 7, 5) for e in (-1, 1)], H))
    # HIK!
    b = body(-1.45, 0)
    p, d = on(None, 'hik', 'bubble', V(-1.4, 0, b.z + 0.05), (0.62, 0.05), 1.2, lambda q: into(q, lambda s: balloon(s, 0.64, 0.36, (-0.62, -0.62)), V_T(0, 0, 0.84)), 12, at=(0.2, 0, 1.2))
    txt(d, 'ink', 'HIK!', (-0.06, -0.03, 0.83), -Y, 0.4, 0.02, 0.012, 1.0)
    txt(d, 'ink', 'HIK!', (0.0, 0.03, 0.83), Y, 0.4, 0.02, 0.012, 1.0)


def on_top():
    # the lookout in the crow's nest: he counts, and somebody has to
    x = 0.7
    z = body(x, 0).z + 0.03
    p, d = on(None, 'crows_nest', 'wood_b', V(x, 0, z), (0.24, 0.24), 0.42, lambda q: (q.cyl(V(0, 0, 0.05), 0.09, 0.14, seg=12), [q.box(V(-0.045, -0.02, 0), V(0.045, 0.02, 0.32), 0.006, at_((0.23 * math.cos(a), 0.23 * math.sin(a), 0.1), a / D2R + 90)) for a in K.span(0, 2 * PI, 14)[:-1]], q.cyl(V(0, 0, 0.12), 0.23, 0.05, seg=18)), at=(0, -0.255, 0.27), n=-Y)
    d('iron', lambda q: [K.torus(q, V(0, 0, a), 0.255, 0.014, seg=24, ring=5) for a in (0.18, 0.37)])
    d('wood_b', lambda q: q.cyl(V(0, -0.245, 0.27), 0.12, 0.05, axis=Y, seg=16))

    def look(d, k):
        d('red', lambda q: q.lathe([(0.088, 0.67), (0.08, 0.73), (0.03, 0.765)], V(0, 0.01, 0), seg=12))
        d('black', lambda q: [q.cyl(V(e * 0.035, -0.15, 0.625), 0.026, 0.12, axis=Y, seg=9) for e in (-1, 1)])
        d('white', lambda q: q.box(V(0.13, -0.24, 0.2), V(0.34, -0.215, 0.46), 0.004))
        d('black', lambda q: [q.box(V(0.15 + 0.028 * i + 0.09 * (j % 2) * 0, -0.245, 0.37 - 0.08 * j), V(0.158 + 0.028 * i, -0.238, 0.43 - 0.08 * j)) for i in range(5) for j in range(2)], True)
    man('lookout', 'yellow', 'navy', (x, 0, z + 0.152), -35, 0.7, 'ginger', 'short', ((-0.06, -0.2, 0.6), (0.2, -0.2, 0.33)), look)
    # the chimney of the café, with a gull who likes it there
    x = 1.52
    o = body(x, 0)
    p, d = on(None, 'chimney', 'iron', V(x, 0, o.z + 0.0), (0.12, 0.12), 0.5, lambda q: q.cyl(V(0, 0, 0.2), 0.09, 0.5, seg=14) and q.cyl(V(0, 0, 0.42), 0.12, 0.035, seg=14) and q.lathe([(0.15, 0.48), (0.02, 0.57)], V(0, 0, 0), seg=14), at=(0, -0.125, 0.28), n=-Y)
    d('iron', lambda q: [q.cyl(V(a * 0.08, b * 0.08, 0.46), 0.008, 0.08, seg=5) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))] and q.cyl(V(0, -0.08, 0.28), 0.125, 0.09, axis=Y, seg=16))
    d('foam', lambda q: [bl(q, (0.05 + 0.1 * i, 0.03 * i, 0.68 + 0.17 * i), 0.07 + 0.025 * i, 10, 7) for i in range(4)] and [tb(q, ((0.05 + 0.1 * i, 0.03 * i, 0.68 + 0.17 * i), (0.15 + 0.1 * i, 0.03 * i + 0.03, 0.85 + 0.17 * i)), 0.03, 2, 5) for i in range(3)])
    # the flukes: somebody pays for this view
    c, S, T, N = WH['fluke_frame']
    G = WH['G', 1]
    o = G(0.68, 0.45, 0.0)
    p, d = on(None, 'sunbather', 'wood', o + Z * 0.17, (0.17, 0.3), 0.55, lambda q: ([q.box(V(e * 0.16 - 0.014, -0.42, 0.06), V(e * 0.16 + 0.014, 0.14, 0.09), 0.004) for e in (-1, 1)], [K.bar(q, V(e * 0.16, 0.1, 0.07), V(e * 0.16, 0.36, 0.42), 0.025) for e in (-1, 1)], [q.cyl(V(0, a, 0.0), 0.012, 0.34, axis=X, seg=6) for a in (-0.35, 0.05)], [q.box(V(e * 0.16 - 0.012, a - 0.012, 0), V(e * 0.16 + 0.012, a + 0.012, 0.07)) for e in (-1, 1) for a in (-0.35, 0.05)]), -30, at=(0, 0.24, 0.55))
    d('yellow', lambda q: K.sheet(q, [[V(a, *b) for b in ((-0.42, 0.095), (-0.15, 0.085), (0.1, 0.1), (0.23, 0.26), (0.36, 0.44))] for a in (-0.15, 0, 0.15)], 0.014))
    H = K.human(B, p, at_(o + Z * 0.17, -30) @ V_T(0, 0.02, 0.1), 'red', legs='out', lean=36, trousers='red', feet='skin', hair='blond', style='long', arms=((-0.14, -0.1, 0.14), (0.2, -0.03, 0.42)))
    H = at_(o + Z * 0.17, -30).inverted() @ H
    d('black', lambda q: into(q, lambda s: s.box(V(-0.075, -0.1, 0.395), V(0.075, -0.075, 0.43), 0.006), H))
    d('white', lambda q: q.box(V(-0.24, 0.02, -0.12), V(0.28, 0.07, 0.0), 0.02))
    G = WH['G', -1]
    o = G(0.78, 0.5, 0.0)
    p, d = on(None, 'gull_nest', 'wood_b', o + Z * 0.1, (0.17, 0.17), 0.36, lambda q: [K.torus(q, V(0, 0, 0.0 + 0.045 * i), 0.13 + 0.015 * i, 0.034, seg=16, ring=6, wobble=lambda a: 0.01 * math.sin(a * 5)) for i in range(3)] and q.cyl(V(0, 0, 0.02), 0.13, 0.05, seg=12), 40, at=(0, 0.03, 0.33))
    gull(d, V_T(0, 0.0, 0.08), True, 0.3)
    d('sky', lambda q: [bl(q, (a, b, 0.1), (0.035, 0.035, 0.045), 8, 6) for a, b in ((0.09, -0.06), (-0.09, -0.05))])


def front():
    # ----- the awning and its sign, over the hole in its side
    f = Fine()
    a, b = -0.93, 1.48
    f.prism([V(a, y, z) for y, z in ((-1.62, 4.72), (-2.2, 4.44), (-2.2, 4.57), (-1.62, 4.85))], X * (b - a))
    p = part('awning', 'awning', f, bev=0.01)
    n = V(0, -0.28, 0.58).normalized()
    st, sc_ = Shape(), Shape()
    N = 15
    w = (b - a) / N
    for i in range(N):
        x = a + w * i
        q = st if i % 2 else sc_
        q.prism([V(x + w * t, -2.202, 4.52 - 0.17 - 0.05 * math.sin(PI * t)) for t in (0, 0.25, 0.5, 0.75, 1)] + [V(x + w, -2.202, 4.56), V(x, -2.202, 4.56)], Y * -0.02)
        if i % 2:
            K.skin(st, lambda u, v: (V(u, -2.2 + 0.58 * v, 4.57 + 0.28 * v), n), (x, x + w), (0, 1), (1, 1), 0.004)
    deco(p, 'trim', st)
    deco(p, 'awning', sc_)
    deco(p, 'iron', Shape().tube([V(a + 0.1, -2.1, 4.45), V(a + 0.1, -1.7, 4.15)], [0.016] * 2, seg=6).tube([V(b - 0.1, -2.1, 4.45), V(b - 0.1, -1.7, 4.15)], [0.016] * 2, seg=6))
    for x, mc in ((a + 0.32, 0), (b - 0.32, 0.1)):
        scr(p, V(x, -2.03, 4.57 + 0.17 * 0.28 / 0.58), n, not mc, mc)
    p, d = on(None, 'cafe_sign', 'navy', V(0.27, -1.82, 4.88), (1.02, 0.07), 0.44, lambda q: (q.box(V(-1.02, -0.07, 0), V(1.02, 0.07, 0.44), 0.03), [q.cyl(V(e * 0.8, 0.2, 0.1), 0.02, 0.4, axis=Y, seg=7) for e in (-1, 1)]), at=(-0.8, 0, 0.44), more=(((0.3, 0, 0.44), Z, 0.1),))
    d('gold', lambda q: rope(q, [V(-0.98, -0.072, 0.04), V(0.98, -0.072, 0.04), V(0.98, -0.072, 0.4), V(-0.98, -0.072, 0.4)], [0.014] * 4, 5, True))
    txt(d, 'trim', 'CAFÉ DE HIK', (0, -0.07, 0.205), -Y, 0.23, 0.016, 0.007, 1.04)
    # a croissant is a croissant
    p, d = on(None, 'thief', 'foam', V(0.98, -1.82, 5.33), (0.12, 0.15), 0.4, lambda q: q.cyl(V(0, 0, 0.006), 0.02, 0.01, seg=6), 24, at=(0, -0.08, 0.42))
    gull(d, V_T(0, 0, -0.005) @ Matrix.Scale(1.3, 4), True, 0.1)
    d('crate', lambda q: tb(q, ((-0.09, -0.27, 0.31), (-0.05, -0.3, 0.34), (0.05, -0.3, 0.34), (0.09, -0.27, 0.31)), [0.012, 0.036, 0.036, 0.012], 4, 8))
    # ----- the terrace, on the water
    for x0, x1 in ((-0.88, 0.3), (0.306, 1.45)):
        xm = (x0 + x1) / 2
        q = [V(x0, -2.95, 0), V(x1, -2.03, 0)]
        p = part('terrace', 'deck', bx(x0, x1, -2.95, -1.98, ZF, TZ, 0.4), bev=0.01)
        TERRACE[x0 - 0.01, x1 + 0.01, -3, -1.9] = p
        anchor(R.host_at(FLOOR, xm, -2.4), V(xm, -2.5, SEA), Z)
        jo = Shape()
        for k in range(1, 6):
            jo.box(V(x0 + 0.01, -2.95 + 0.16 * k - 0.006, TZ - 0.004), V(x1 - 0.01, -2.95 + 0.16 * k + 0.006, TZ + 0.002))
        decal(deco(p, 'wood_b', jo))
        fo = Shape()
        fo.tube([V(x0, -2.97, SEA + 0.01), V(xm, -2.99, SEA + 0.02), V(x1, -2.97, SEA + 0.01)], [0.03, 0.04, 0.03], seg=5)
        deco(p, 'foam', fo)
        scr(p, V(x0 + 0.17 if x0 < 0 else x1 - 0.17, -2.79, TZ), Z)
        rl, po = Shape(), Shape()                 # flags on a rope round it
        ps = [V(x, -2.92, TZ) for x in K.span(x0 + 0.03, x1 - 0.03, 3)]
        for o in ps:
            po.cyl(o + Z * 0.16, 0.016, 0.34, seg=7).blob(o + Z * 0.34, (0.026,) * 3, seg=7, rings=5)
        for u, v in zip(ps, ps[1:]):
            rl.tube([u + Z * 0.29, u.lerp(v, 0.5) + Z * 0.23, v + Z * 0.29], [0.009] * 3, seg=5)
        deco(p, 'trim', po)
        deco(p, 'red', rl)
    T_ = lambda x: R.host_at(TERRACE, x, -2.4)  # noqa: E731
    c = V(-0.24, -2.42, TZ + GAP)
    p, d = on(T_(c.x), 'table', 'trim', c, (0.17, 0.17), 0.34, lambda q: q.cyl(V(0, 0, 0.32), 0.21, 0.03, seg=20) and q.lathe([(0.12, 0), (0.1, 0.03), (0.025, 0.05), (0.025, 0.31)], V(0, 0, 0), seg=12), at=(0, 0, 0.335))
    d('red', lambda q: K.torus(q, V(0, 0, 0.325), 0.205, 0.018, seg=22, ring=5))
    cup(d, V_T(-0.12, 0.09, 0.335), splash=0.34)
    cup(d, V_T(0.13, -0.05, 0.335), splash=0.26)
    d('yellow', lambda q: q.prism([V(0.0, 0.16, 0.5), V(0.12, 0.13, 0.53), V(0.06, 0.16, 0.62)], Y * 0.05, 0.006))
    q_, d, H = sitter('guest_belted', 'wood', -0.65, -2.4, 90, 'green', z=TZ + GAP, host=T_(-0.5), seat='red', arms=((-0.17, -0.2, 0.3), (0.17, -0.2, 0.3)), trousers='dark', hair='hair')
    d('black', lambda q: q.box(V(-0.13, -0.115, 0.36), V(0.13, -0.085, 0.4), 0.006) and K.bar(q, V(-0.1, -0.09, 0.56), V(0.09, -0.1, 0.38), 0.04, 0.02, V(0, 1, 0)))   # the regular: he has a safety belt
    d('gold', lambda q: q.box(V(-0.03, -0.125, 0.355), V(0.03, -0.11, 0.405), 0.004))
    q_, d, H = sitter('guest_hat', 'wood', 0.13, -2.62, -72, 'pink', z=TZ + GAP, host=T_(0.13), seat='red', arms=((-0.12, -0.05, 0.5), (0.12, -0.05, 0.5)), trousers='plum', hair='blond', style='long')
    d('white', lambda q: into(q, lambda s: s.cyl(V(0, 0.0, 0.62), 0.17, 0.02, seg=20) and s.lathe([(0.09, 0.62), (0.08, 0.7), (0.03, 0.72)], V(0, 0, 0), seg=14), H))
    d('coffee', lambda q: into(q, lambda s: [bl(s, (a, b, 0.635), (0.03, 0.04, 0.01), 7, 4) for a, b in ((-0.1, -0.08), (0.12, 0.05))], H), True)

    def tray(d, k):
        d('trim', lambda q: bl(q, (0, -0.055, 0.42), (0.06, 0.05, 0.12)))
        d('black', lambda q: q.box(V(-0.04, -0.11, 0.49), V(0.04, -0.095, 0.52), 0.004))
        d('white', lambda q: q.box(V(-0.1, -0.12, 0.1), V(0.1, -0.09, 0.34), 0.01))
        d('steel', lambda q: q.cyl(V(-0.25, -0.12, 0.8), 0.2, 0.016, seg=20))
        for a, b, s in ((-0.34, -0.08, 0.2), (-0.17, -0.05, 0.3), (-0.24, -0.23, 0.14)):
            cup(d, V_T(a, b, 0.808), splash=s)
    man('waiter', 'black', 'dark', (0.62, -2.28, TZ + GAP), -24, 0.76, 'hair', 'short', ((-0.24, -0.12, 0.77), (0.2, -0.16, 0.3)), tray, host=T_(0.62))
    # the oldest cure there is: drinking upside down
    c = V(1.16, -2.34, TZ + GAP)
    p, d = on(T_(1.1), 'upside_down', 'sky', c, (0.18, 0.18), 1.0, lambda q: K.pillow(q, V(0, 0, 0.03), (0.4, 0.34, 0.08), n=6), 160, at=(0, 0.02, 1.0))
    K.human(B, p, at_(c, 160) @ V_T(0, 0, 0.53) @ Matrix.Rotation(-90 * D2R, 4, 'X') @ Matrix.Scale(0.95, 4), 'orange', legs='out', lean=86, trousers='denim', hair='ginger', arms=((-0.2, 0.02, 0.3), (0.1, -0.2, 0.4)))
    d('glass', lambda q: into(q, lambda s: s.lathe([(0.03, 0), (0.045, 0.12)], V(0, 0, 0), seg=10), V_T(0.1, 0.2, 0.13) @ Matrix.Rotation(-60 * D2R, 4, 'X')))
    # the board
    c = V(0.78, -2.72, TZ + GAP)
    p, d = on(T_(0.78), 'hiccup_board', 'wood', c, (0.24, 0.165), 0.5, lambda q: q.box(V(-0.24, -0.03, 0.04), V(0.24, 0.02, 0.5), 0.01) and [K.bar(q, V(e * 0.2, 0.02, 0.44), V(e * 0.2, 0.16, 0.0), 0.03) for e in (-1, 1)] and [q.box(V(e * 0.2 - 0.02, -0.03, 0), V(e * 0.2 + 0.02, 0.02, 0.06)) for e in (-1, 1)], -10, at=(0, -0.005, 0.5))
    d('black', lambda q: q.box(V(-0.21, -0.036, 0.07), V(0.21, -0.02, 0.47)))
    txt(d, 'white', 'HIK NR', (0, -0.036, 0.4), -Y, 0.085, 0.006, 0.002)
    txt(d, 'yellow', '777', (0, -0.036, 0.22), -Y, 0.19, 0.008, 0.006)
    # ----- the tug Meerkoet (coot) with a spoonful of sugar
    L, W, H_ = 1.95, 0.4, 0.4
    x, y = -3.05, -2.86
    tug, d = stand('tug', 'boat', x, y, (0.8, 0.34), H_, lambda q: hull(q, L, W, H_), 0, at=(-0.79, 0.0, H_ + 0.125))
    gunwale(d, 'boat_b', L, W, H_)
    d('black', lambda q: [K.torus(q, V(a, -W - 0.03, 0.26), 0.085, 0.033, Y, 14, 6) for a in (0.83, -0.62)] and [K.torus(q, V(a, W + 0.03, 0.26), 0.085, 0.033, Y, 14, 6) for a in (0.7, 0, -0.55)])
    txt(d, 'white', 'MEERKOET', (0.12, -W * 0.985, 0.22), -Y, 0.155, 0.02, 0.004)
    z = ZF + H_ + GAP
    p, d = on(tug, 'wheelhouse', 'boat_b', V(x - 0.05, y, z), (0.24, 0.2), 0.5, lambda q: q.box(V(-0.24, -0.2, 0), V(0.24, 0.2, 0.44), 0.02) and q.box(V(-0.29, -0.25, 0.44), V(0.29, 0.25, 0.5), 0.02), at=(0.04, 0, 0.5))
    d('sky', lambda q: [q.box(V(a - 0.085, -0.206, 0.22), V(a + 0.085, -0.19, 0.38), 0.004).box(V(a - 0.085, 0.19, 0.22), V(a + 0.085, 0.206, 0.38), 0.004) for a in (-0.11, 0.11)] and q.box(V(-0.246, -0.15, 0.22), V(-0.23, 0.15, 0.38), 0.004))
    d('red', lambda q: K.torus(q, V(0.0, -0.21, 0.11), 0.065, 0.02, Y, 14, 6))
    q_, d = on(tug, 'funnel', 'boat', V(x + 0.38, y, z), (0.165, 0.165), 0.62, lambda q: q.cyl(V(0, 0, 0.31), 0.13, 0.62, seg=18), at=(0, 0, 0.62))
    d('white', lambda q: q.cyl(V(0, 0, 0.4), 0.134, 0.12, seg=18))
    d('black', lambda q: q.cyl(V(0, 0, 0.58), 0.137, 0.1, seg=18))
    c = V(x - 0.455, y, z)
    p, d = on(tug, 'sugar_spoon', 'iron', c, (0.165, 0.165), 0.72, lambda q: q.cyl(V(0, 0, 0.03), 0.16, 0.06, seg=16) and q.cyl(V(0, 0, 0.35), 0.05, 0.7, seg=10) and bl(q, (0, 0, 0.69), 0.075), at=(0, 0, 0.75))
    a, b = V(0.42, -0.3, 0.52), V(-0.62, 0.86, 1.0)
    u = (b - a).normalized()
    d('steel', lambda q: tb(q, (a, a.lerp(b, 0.4), b), [0.05, 0.033, 0.045], 4, 8))
    bw = Matrix.Translation(b + u * 0.24) @ Matrix.Rotation(math.atan2(u.y, u.x), 4, 'Z')
    d('steel', lambda q: into(q, lambda s: s.blob(V(0, 0, 0), (0.33, 0.24, 0.12), seg=20, rings=10, shape=lambda v: V(v.x, v.y, min(v.z, 0.15))), bw))
    d('white', lambda q: into(q, lambda s: bl(s, (0, 0, 0.02), (0.29, 0.205, 0.2), 16, 9) and [s.box(V(a_ - 0.045, b_ - 0.045, z_), V(a_ + 0.045, b_ + 0.045, z_ + 0.09), 0.008, at_((0, 0, 0), t_)) for a_, b_, z_, t_ in ((0.08, 0.05, 0.17, 20), (-0.09, 0.0, 0.18, 50), (0.0, -0.1, 0.16, 5), (0.0, 0.02, 0.25, 35))], bw))

    def skip(d, k):
        d('navy', lambda q: q.cyl(V(0, 0.01, 0.71), 0.085, 0.05, seg=14) and q.box(V(-0.06, -0.12, 0.685), V(0.06, -0.05, 0.7), 0.005))
        d('grey', lambda q: bl(q, (0, -0.06, 0.55), (0.06, 0.04, 0.055)))
    man('tug_skipper', 'teal', 'dark', (x + 0.72, y, z), 24, 0.7, 'grey', 'short', ((-0.08, -0.16, 0.62), (0.2, -0.1, 0.5)), skip, host=tug)
    # ----- the captain of the Zwaluw. He travels a lot, and never without his life ring
    c = V(-1.42, -2.72, ZF)
    p, d = stand('captain', 'red', c.x, c.y, (0.26, 0.26), 0.72, lambda q: K.torus(q, V(0, 0, 0.09), 0.235, 0.085, seg=28, ring=10), -118, at=(0, 0.0, 0.72))
    d('white', lambda q: [K.torus(q, V(0, 0, 0.09), 0.235, 0.09, seg=6, ring=10, a0=a, a1=a + 32) for a in (20, 110, 200, 290)])
    d('foam', lambda q: K.torus(q, V(0, 0, 0.0), 0.33, 0.03, seg=22, ring=5))
    H = at_(c, -118).inverted() @ K.human(B, p, at_(c, -118) @ V_T(0, 0, 0.13), 'navy', legs=None, hair='grey', arms=((-0.03, -0.18, 0.37), (0.2, -0.12, 0.45)))
    d('white', lambda q: into(q, lambda s: s.cyl(V(0, 0.0, 0.49), 0.098, 0.05, seg=16), H))
    d('navy', lambda q: into(q, lambda s: s.box(V(-0.07, -0.14, 0.455), V(0.07, -0.05, 0.47), 0.006) and s.cyl(V(0, 0, 0.46), 0.088, 0.03, seg=16), H))
    d('gold', lambda q: into(q, lambda s: bl(s, (0, -0.098, 0.49), (0.02, 0.01, 0.02), 7, 5), H) and [bl(q, (e * 0.035, -0.088, 0.27 + 0.06 * i), 0.012, 6, 4) for e in (-1, 1) for i in range(2)])
    d('grey', lambda q: into(q, lambda s: bl(s, (0, -0.045, 0.345), (0.066, 0.05, 0.055)), H))
    d('yellow', lambda q: into(q, lambda s: K.turned(s, [(0.02, 0), (0.035, 0.12), (0.1, 0.24), (0.1, 0.25)], V(0, 0, 0), Z, 16), V_T(0, -0.12, 0.51) @ Matrix.Rotation(80 * D2R, 4, 'X')))
    fr = at_(c, -118).inverted() @ at_(c + V(-0.5, -0.12, 0.98), 6)
    d('bubble', lambda q: into(q, lambda s: balloon(s, 0.36, 0.2, (0.16, -0.4)), fr))
    d('ink', lambda q: K.letters(q, 'BOE!', fr @ facing(V(0, -0.03, 0), -Y), 0.2, 0.012, 0.007, 1.0), True)
    d('ink', lambda q: K.letters(q, 'BOE!', fr @ facing(V(0, 0.03, 0), Y), 0.2, 0.012, 0.007, 1.0), True)
    # ----- the doctor, in the Kievit (lapwing)
    L, W, H_ = 1.75, 0.38, 0.32
    x, y = 3.0, -2.72
    boat, d = stand('doctors_boat', 'boat_b', x, y, (0.7, 0.32), H_, lambda q: hull(q, L, W, H_), -6, at=(0.66, 0, H_))
    gunwale(d, 'teal', L, W, H_)
    txt(d, 'teal', 'KIEVIT', (0.05, -W * 0.985, 0.17), -Y, 0.155, 0.02, 0.004)
    g = at_((x, y, ZF + H_ + GAP), -6)

    def doc(d, k):
        d('steel', lambda q: q.cyl(V(0, -0.075, 0.71), 0.035, 0.015, axis=V(0, -1, 0.3), seg=12))
        d('black', lambda q: [K.torus(q, V(e * 0.033, -0.079, 0.632), 0.024, 0.005, Y, 12, 4) for e in (-1, 1)])
        d('dark', lambda q: tb(q, ((-0.07, -0.02, 0.62), (-0.09, -0.12, 0.5), (0.0, -0.14, 0.4), (0.09, -0.12, 0.5), (0.07, -0.02, 0.62)), 0.013, 4, 5))
    c = g @ V(-0.2, 0.02, 0)
    man('doctor', 'white', 'sky', c, 170, 0.76, 'hair', 'bun', ((-0.13, -0.22, 0.42), (0.13, -0.22, 0.42)), doc, host=boat)
    o = body(1.97, 77, 0.05)
    q = Shape()
    st = c + V(0, 0.16, 0.3)
    tb(q, (st, st + V(-0.1, 0.25, -0.15), st.lerp(o, 0.5) + V(0.25, 0, -0.1), st.lerp(o, 0.8) + V(0.1, -0.1, 0.12), o + V(0.0, -0.12, 0.0), o), 0.022, 6, 6)
    deco(boat, 'dark', q)
    n = body_n(1.97, 77)
    deco(boat, 'steel', Shape().cyl(o - n * 0.02, 0.13, 0.05, axis=n, seg=20).cyl(o + n * 0.03, 0.07, 0.07, axis=n, seg=14))
    c = g @ V(0.28, 0.0, 0)
    p, d = R.pet(B, 'nurse_dog', 'dog', c, 20, 0.92, boat, arms=((-0.16, -0.18, 0.3), (0.16, -0.18, 0.3)))
    d('white', lambda q: into(q, lambda s: s.box(V(-0.07, -0.05, 0.085), V(0.07, 0.03, 0.15), 0.014), d.head))
    d('ink', lambda q: into(q, lambda s: K.heart(s, facing(V(0, -0.052, 0.118), -Y), 0.026, 0.008, 12), d.head))
    d('white', lambda q: q.box(V(-0.17, -0.24, 0.2), V(0.17, -0.215, 0.42), 0.004))
    d('ink', lambda q: K.letters(q, 'HIK?', facing(V(0, -0.24, 0.31), -Y), 0.11, 0.008, 0.004), True)


def right():
    # ----- twenty sips of water, on tow
    x, y = 3.98, -0.05
    p, d = raft('glass_raft', 'wood', x, y, 0.55, 0.6)
    c = V(x + 0.1, y - 0.12, TZ + GAP)
    q_, d = on(p, 'giant_glass', 'glass', c, (0.33, 0.33), 1.12, lambda q: q.lathe([(0.3, 0), (0.31, 0.03), (0.37, 1.1), (0.345, 1.1), (0.29, 0.09)], V(0, 0, 0), seg=28), at=(0, 0, 1.0))
    d('sea_b', lambda q: q.lathe([(0.282, 0.08), (0.335, 0.94), (0.32, 0.945)], V(0, 0, 0), seg=24))
    d('foam', lambda q: K.torus(q, V(0, 0, 1.105), 0.36, 0.014, seg=28, ring=5) and [bl(q, (0.16 * math.cos(a), 0.16 * math.sin(a), 0.95), 0.03, 7, 5) for a in (0.4, 1.5, 3.2)])
    d('red', lambda q: tb(q, ((-0.12, 0.1, 0.9), (0.02, 0.2, 1.38), (-0.2, 0.2, 1.52)), 0.034, 5, 9))

    def round_it(v):                              # the lettering goes round the glass
        a = v.x / 0.345
        k = -v.y
        return V(k * math.sin(a), -k * math.cos(a), v.z)
    for turn in (0, 90):
        for t_, z_, h_, r_ in (('20', 0.68, 0.25, 0.342), ('SLOKJES', 0.44, 0.078, 0.33)):
            q = Shape()
            K.letters(q, t_, facing(V(0, -r_, z_), -Y), h_, 0.018, 0.005, 1.05)
            K.bend(q, round_it)
            decal(deco(q_, 'white', place(q, at_(c, turn))))
    for a, b, t, num in ((4.12, -1.35, -20, '7'), (3.25, -1.5, 25, '2')):
        p2, d = stand('tow_duck', 'duck', a, b, (0.24, 0.27), 0.52, lambda q: q.cyl(V(0, 0, 0.012), 0.1, 0.02, seg=8), t, at=(0, -0.09, 0.62))
        R_ = 2.1
        K.duck(d, R_, (0, 0, -0.03))
        txt(d, 'black', num, (0.2, 0.04, 0.24), X, 0.19, 0.02, 0.006)
        txt(d, 'black', num, (-0.2, 0.04, 0.24), -X, 0.19, 0.02, 0.006)
        d('foam', lambda q: K.torus(q, V(0, 0.03, 0.01), 0.27, 0.03, seg=20, ring=5))
        q = Shape()
        s = V(x - 0.2, y - 0.6, TZ)
        tb(q, (s, s.lerp(V(a, b + 0.25, SEA + 0.2), 0.5) - Z * 0.05, V(a, b + 0.25, SEA + 0.2)), 0.016, 4, 5)
        deco(p, 'trim', q)


def back():
    # ----- the scare brigade
    x, y = -2.95, 2.75
    p, d = raft('scare_raft', 'wood_b', x, y, 0.92, 0.42, 180)
    d('navy', lambda q: q.box(V(-0.7, -0.47, 0.0), V(0.7, -0.43, 0.24), 0.01))
    txt(d, 'yellow', 'SCHRIKPLOEG', (0, -0.47, 0.12), -Y, 0.13, 0.012, 0.004)
    z = TZ + GAP
    q_, d = on(p, 'sheet_ghost', 'white', V(x + 0.52, y - 0.02, z), (0.18, 0.17), 0.74, lambda q: q.lathe([(0.2, 0.05), (0.17, 0.2), (0.12, 0.42), (0.1, 0.6), (0.06, 0.7), (0.01, 0.735)], V(0, 0, 0), seg=16) and [q.tube([V(e * 0.09, -0.02, 0.44), V(e * 0.2, -0.12, 0.6), V(e * 0.22, -0.16, 0.7)], [0.06, 0.05, 0.03], seg=8) for e in (-1, 1)], 20, at=(0, 0, 0.735))
    d('black', lambda q: [bl(q, (e * 0.04, -0.09, 0.6), (0.02, 0.018, 0.028), 8, 6) for e in (-1, 1)] and bl(q, (0, -0.1, 0.52), (0.03, 0.02, 0.035), 8, 6) and [bl(q, (e * 0.06, -0.08, 0.03), (0.045, 0.08, 0.03), 8, 5) for e in (-1, 1)])

    def cymbals(d, k):
        d('gold', lambda q: [K.turned(q, [(0.17, 0), (0.16, 0.012), (0.05, 0.03), (0.02, 0.05)], V(e * 0.05, -0.24, 0.42), V(e, 0, 0), 20) for e in (-1, 1)])
        d('red', lambda q: q.cyl(V(0, 0.01, 0.76), 0.075, 0.14, seg=14) and q.cyl(V(0, 0.01, 0.7), 0.09, 0.02, seg=14))
        d('gold', lambda q: [bl(q, (0, -0.1, 0.26 + 0.07 * i), 0.013, 6, 4) for i in range(3)])
    man('cymbal_man', 'red', 'navy', (x - 0.03, y - 0.02, z), 172, 0.78, 'hair', 'short', ((-0.13, -0.24, 0.42), (0.13, -0.24, 0.42)), cymbals, host=p)

    def bag(d, k):
        d('crate', lambda q: K.blend(q, [(V(0, -0.34, 0.62), (0.13, 0.13, 0.15)), (V(0, -0.21, 0.58), (0.05, 0.08, 0.05))], 0.045))
        d('blue', lambda q: q.lathe([(0.088, 0.67), (0.08, 0.73), (0.03, 0.765)], V(0, 0.01, 0), seg=12))
    man('paper_bag', 'yellow', 'denim', (x - 0.58, y - 0.02, z), 196, 0.68, 'ginger', 'tails', ((-0.05, -0.2, 0.55), (0.05, -0.2, 0.55)), bag, host=p)
    # ----- the diver's pontoon: his air goes down through the hose
    x, y = -0.2, 2.8
    p, d = raft('dive_raft', 'deck', x, y, 0.78, 0.4, 180)
    q_, d = on(p, 'air_pump', 'green', V(x + 0.3, y, z), (0.2, 0.17), 0.42, lambda q: q.box(V(-0.2, -0.15, 0), V(0.2, 0.15, 0.36), 0.02), 180, at=(-0.08, 0, 0.36))
    d('iron', lambda q: [K.torus(q, V(0.0, e * 0.17, 0.25), 0.16, 0.018, Y, 20, 6) for e in (-1, 1)] and [K.spokes(q, V(0, e * 0.17, 0.25), Y, 0.15, 3, 0.018, 0.018) for e in (-1, 1)] and q.cyl(V(0.1, 0, 0.4), 0.05, 0.1, seg=12))
    txt(d, 'white', 'LUCHT', (0, -0.152, 0.06), -Y, 0.075, 0.01, 0.003)
    hx, hy = x - 0.55, y + 0.52
    q = Shape()
    tb(q, (V(x + 0.2, y, TZ + 0.42), V(x - 0.1, y + 0.3, TZ + 0.3), V(x - 0.2, y + 0.34, TZ + 0.04), V(hx, hy, TZ - 0.02), V(hx, hy + 0.04, SEA - 0.05)), 0.024, 5, 6)
    deco(p, 'orange', q)
    q = Shape()
    K.torus(q, V(hx, hy + 0.02, SEA + 0.01), 0.1, 0.02, seg=16, ring=5)
    deco(p, 'foam', q)

    def pump(d, k):
        d('orange', lambda q: q.lathe([(0.09, 0.67), (0.085, 0.72), (0.03, 0.76)], V(0, 0.01, 0), seg=12))
        d('white', lambda q: q.box(V(-0.125, -0.115, 0.36), V(0.125, 0.105, 0.39), 0.02))
    man('pump_man', 'blue', 'dark', (x - 0.12, y - 0.02, z), 62 + 28, 0.76, 'blond', 'short', ((-0.08, -0.24, 0.4), (0.1, -0.24, 0.5)), pump, host=p)
    # ----- and there is an emergency exit
    ex_ = V(0.42, 1.9, 0)
    host = WH[1, 'back']
    fr = facing(V(ex_.x, 1.845, 3.2), Y)
    sc = lambda fn: into(Shape(), fn, fr)  # noqa: E731
    deco(host, 'trim', sc(lambda q: q.box(V(-0.25, 0, -0.1), V(0.25, 0.84, 0.05), 0.012)))
    deco(host, 'lit', sc(lambda q: q.box(V(-0.2, 0, 0.0), V(0.2, 0.79, 0.056))))
    deco(host, 'door', sc(lambda q: q.box(V(-0.012, 0, 0.0), V(0.012, 0.78, 0.38), 0.004, Matrix.Translation((0.2, 0, 0.05)) @ Matrix.Rotation(0.5, 4, 'Y'))))
    deco(host, 'green', sc(lambda q: q.box(V(-0.36, 0.88, -0.1), V(0.36, 1.1, 0.07), 0.012)))
    decal(deco(host, 'trim', K.letters(Shape(), 'NOODUITGANG', fr @ V_T(0, 0.99, 0.07), 0.064, 0.01, 0.003, 1.0)))

    def leave(d, k):
        d('crate', lambda q: q.box(V(0.13, -0.18, 0.02), V(0.27, 0.12, 0.28), 0.02))
        d('wood_b', lambda q: tb(q, ((0.2, -0.08, 0.28), (0.2, -0.03, 0.34), (0.2, 0.02, 0.28)), 0.012))
        d('trim', lambda q: q.box(V(0.272, -0.14, 0.09), V(0.28, 0.08, 0.21), 0.002))
        d('dark', lambda q: q.lathe([(0.16, 0.66), (0.155, 0.675), (0.095, 0.68), (0.085, 0.77), (0.02, 0.775)], V(0, 0.01, 0), seg=16))
        d('coffee', lambda q: [bl(q, (a, -0.1, b), (0.025, 0.012, 0.035), 7, 5) for a, b in ((-0.04, 0.4), (0.05, 0.33), (0.0, 0.24))])
        d('orange', lambda q: K.torus(q, V(0, 0, 0.16), 0.17, 0.05, seg=20, ring=7))
        d('foam', lambda q: K.torus(q, V(0, 0, 0.01), 0.24, 0.025, seg=18, ring=5))
    man('leaving_guest', 'sky', 'plum', (0.86, 2.22, ZF), 150, 0.76, 'hair', 'long', ((-0.2, -0.18, 0.5), (0.2, -0.03, 0.34)), leave, host=R.host_at(FLOOR, 0.86, 2.22))
    # ----- the gulls take bets on the next one
    x, y = 1.75, 2.6
    p, d = stand('toto_buoy', 'red', x, y, (0.3, 0.3), 0.3, lambda q: q.lathe([(0.27, 0), (0.33, 0.08), (0.31, 0.2), (0.2, 0.28), (0.18, 0.3)], V(0, 0, 0), seg=24), at=(0.325, 0, 0.17), n=X)
    d('white', lambda q: q.lathe([(0.332, 0.08), (0.326, 0.15), (0.31, 0.15), (0.31, 0.08)], V(0, 0, 0), seg=24))
    d('foam', lambda q: K.torus(q, V(0, 0, 0.01), 0.34, 0.03, seg=22, ring=5))
    q_, d = on(p, 'toto', 'navy', V(x, y, ZF + 0.3 + GAP), (0.32, 0.165), 0.84, lambda q: q.cyl(V(0, 0, 0.2), 0.035, 0.4, seg=8) and q.cyl(V(0, 0, 0.015), 0.14, 0.03, seg=14) and q.box(V(-0.32, -0.03, 0.32), V(0.32, 0.03, 0.82), 0.012), 176, at=(0.22, 0, 0.82))
    txt(d, 'yellow', 'TOTO', (0, -0.031, 0.72), -Y, 0.12, 0.008, 0.004)
    for i, (a, b) in enumerate((('7 SEC', '3:1'), ('9 SEC', '5:1'), ('NOOIT', '99:1'))):
        txt(d, 'white', a, (-0.14, -0.031, 0.59 - 0.095 * i), -Y, 0.062, 0.006, 0.0015)
        txt(d, 'white', b, (0.19, -0.031, 0.59 - 0.095 * i), -Y, 0.062, 0.006, 0.0015)
    gull(d, V_T(-0.12, 0, 0.82) @ Matrix.Rotation(-0.5, 4, 'Z') @ Matrix.Scale(0.9, 4), False, 0.25)
    for a, b, t in ((1.1, 3.08, 150), (2.4, 2.9, 215)):
        p, d = stand('betting_gull', 'foam', a, b, (0.17, 0.17), 0.36, lambda q: K.torus(q, V(0, 0, 0.012), 0.17, 0.026, seg=16, ring=5), t, at=(0, -0.06, 0.38))
        gull(d, V_T(0, 0, -0.06) @ Matrix.Scale(1.25, 4), a < 2, 0.3 if a < 2 else 0)
        d('paper', lambda q: q.box(V(0.1, -0.22, 0.1), V(0.26, -0.21, 0.24), 0.002))
        d('ink', lambda q: K.letters(q, '7', facing(V(0.18, -0.221, 0.17), -Y), 0.1, 0.006, 0.003), True)
    # ----- holding your breath: 'NIET ADEMEN'
    x, y = 3.65, 2.68
    p, d = stand('rubber_boat', 'orange', x, y, (0.55, 0.32), 0.17, lambda q: rope(q, [V(0.55 * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)), 0.33 * math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a)), 0.1) for a in K.span(0, 2 * PI, 24)[:-1]], [0.1] * 24, 10, True) and q.box(V(-0.5, -0.28, 0.02), V(0.5, 0.28, 0.12)), 188, at=(0.0, 0.0, 0.17))
    d('foam', lambda q: rope(q, [V(0.63 * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)), 0.41 * math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a)), 0.01) for a in K.span(0, 2 * PI, 20)[:-1]], [0.03] * 20, 5, True))
    g = at_((x, y, ZF + 0.17 + GAP), 188)
    HOLD.append((p, g))


HOLD = []


def rubber_boat():
    p, g = HOLD[0]
    for a, name, coat, t in ((-0.32, 'breath_holder', 'sky', 188), (0.34, 'breath_coach', 'green', 188 - 60)):
        c = g @ V(a, 0.02, 0)
        q_, d = on(p, name, coat, c, (0.17, 0.17), 0.52, lambda q: q.box(V(-0.12, -0.05, 0), V(0.12, 0.13, 0.03), 0.01), t, at=(0, 0, 0.5))
        red = a < 0
        H = at_(c, t).inverted() @ K.human(B, q_, at_(c, t) @ V_T(0, 0.02, 0.0), coat, legs=None, hair='ginger' if red else 'hair', skin='ink' if red else 'skin_b', arms=((-0.015, -0.11, 0.38), (0.17, -0.1, 0.06)) if red else ((-0.13, -0.22, 0.32), (0.16, -0.1, 0.42)))
        if red:
            d('ink', lambda q: into(q, lambda s: [bl(s, (e * 0.06, -0.05, 0.37), (0.045, 0.045, 0.045), 9, 7) for e in (-1, 1)], H))
        else:
            d('gold', lambda q: q.cyl(V(-0.13, -0.25, 0.34), 0.05, 0.02, axis=Y, seg=14))
            d('white', lambda q: q.box(V(0.02, -0.12, 0.42), V(0.5, -0.095, 0.72), 0.006))
            d('ink', lambda q: K.letters(q, 'NIET', facing(V(0.26, -0.12, 0.635), -Y), 0.09, 0.006, 0.002) and K.letters(q, 'ADEMEN', facing(V(0.26, -0.12, 0.505), -Y), 0.085, 0.006, 0.002), True)


# ===================================================================== in its mouth =====================================================================
def mouth():
    x0, x1, z0, z1 = -3.98, -2.3, 2.5, 2.93
    f = Fine()
    f.px.box(V(x0, -0.72, z0), V(x1, 0.72, z1), 0)
    pw = lambda a, k: math.copysign(abs(a) ** k, a)  # noqa: E731
    f.look(lambda q: q.blob(V(-3.17, 0, z1 - 0.2), (0.94, 0.78, 0.25), seg=30, rings=16, shape=lambda v: V(pw(v.x, 0.72), pw(v.y, 0.8), max(-1, min(0.8, 1.35 * v.z)))))
    t = part('tongue', 'tongue', f)
    decal(deco(t, 'mouth', Shape().tube([V(-3.95, 0.02, z1 - 0.008), V(-3.4, -0.02, z1 - 0.004), V(-2.45, 0.0, z1 - 0.004)], [0.01, 0.022, 0.012], seg=6)))
    scr(t, V(-3.72, -0.12, z1), Z, True)
    scr(t, V(-2.52, -0.5, z1), Z, False, 0.1)
    z = z1 + GAP
    # welcome in Walvisdorp
    p, d = on(t, 'welcome', 'wood', V(-3.62, 0.44, z), (0.17, 0.3), 0.62, lambda q: q.box(V(-0.3, -0.03, 0.34), V(0.3, 0.02, 0.62), 0.01) and [q.box(V(e * 0.22 - 0.025, -0.01, 0), V(e * 0.22 + 0.025, 0.035, 0.5), 0.004) for e in (-1, 1)], -78, at=(0, -0.005, 0.62))
    d('navy', lambda q: q.box(V(-0.28, -0.037, 0.36), V(0.28, -0.028, 0.6)))
    txt(d, 'white', 'WALVISDORP', (0, -0.037, 0.52), -Y, 0.064, 0.006, 0.002, 1.0)
    txt(d, 'yellow', '7 INW.', (0, -0.037, 0.415), -Y, 0.065, 0.006, 0.002)
    # the dentist had not read up on whales
    p, d, H = sitter('dentist', 'steel', -3.35, -0.42, -52, 'white', z=z, host=t, seat='teal', arms=((-0.1, -0.2, 0.2), (0.12, -0.1, 0.33)), trousers='white', hair='hair', style='bun', nod=14)
    d('wood', lambda q: q.box(V(0.19, 0.02, 0), V(0.22, 0.05, 0.72), 0.004))
    d('white', lambda q: q.box(V(0.0, 0.055, 0.72), V(0.52, 0.085, 0.98), 0.008))
    d('teal', lambda q: K.letters(q, 'TANDARTS', facing(V(0.26, 0.055, 0.905), -Y), 0.064, 0.006, 0.002, 1.0) and K.letters(q, 'GEEN WERK', facing(V(0.26, 0.055, 0.79), -Y), 0.055, 0.006, 0.001, 1.0), True)

    def brush(d, k):
        a, b = V(-0.1, -0.2, 0.3), V(0.1, -0.75, 1.0)
        u = (b - a).normalized()
        d('red', lambda q: q.cyl((a + b) / 2, 0.025, (b - a).length, axis=u, seg=8) and q.cyl(b + u * 0.12, 0.04, 0.3, axis=u, seg=8))
        d('white', lambda q: [q.cyl(b + u * (0.0 + 0.06 * i) + V(0, -0.05, -0.05) * -1.2, 0.027, 0.12, axis=V(0, 0.7, 0.7), seg=6) for i in range(5)])
        d('foam', lambda q: [bl(q, b + u * 0.1 + V(0.08 * math.cos(i), 0.1 + 0.05 * math.sin(i * 2), 0.1 + 0.03 * i), 0.045, 8, 6) for i in range(4)])
        d('yellow', lambda q: q.box(V(-0.115, -0.11, 0.08), V(0.115, 0.1, 0.3), 0.03))
    man('baleen_brusher', 'sky', 'yellow', (-2.72, 0.25, z), 175, 0.74, 'ginger', 'short', ((-0.1, -0.24, 0.34), (0.03, -0.3, 0.52)), brush, host=t)


# ===================================================================== Walvisdorp =====================================================================
def house(name, x, y, hx, hy, h, wall, roof, rh, sign_=None, ink='white', board='navy'):
    host = R.host_at(DECK, x, y)
    c = V(x, y, DK + GAP)
    p, d = on(host, name, wall, c, (hx, hy), h, lambda q: q.box(V(-hx, -hy, 0), V(hx, hy, h), 0.01), at=(-hx + 0.16, -hy, h - 0.17), n=-Y)
    d('trim', lambda q: [q.box(V(e * hx - 0.02, -hy - 0.012, 0), V(e * hx + 0.02, -hy + 0.02, h), 0.003) for e in (-1, 1)] and q.box(V(-0.105, -hy - 0.015, 0), V(0.105, -hy + 0.01, 0.52), 0.006))
    d('door', lambda q: q.box(V(-0.08, -hy - 0.025, 0), V(0.08, -hy, 0.49), 0.006))
    d('gold', lambda q: bl(q, (0.05, -hy - 0.035, 0.24), 0.014, 6, 5))
    ws = [a for a in ((-hx + 0.2, 0.32), (hx - 0.2, 0.32), (hx - 0.2, h - 0.2), (0.0, h - 0.2)) if hx > 0.45 or a[1] > 0.5]
    if hx > 0.45:
        ws = [a for a in ws if a[1] < 0.5]
    d('trim', lambda q: [q.box(V(a - 0.09, -hy - 0.014, b - 0.1), V(a + 0.09, -hy + 0.01, b + 0.1), 0.004) for a, b in ws])
    d('lit', lambda q: [q.box(V(a + e * 0.036 - 0.03, -hy - 0.02, b + f_ * 0.042 - 0.034), V(a + e * 0.036 + 0.03, -hy - 0.005, b + f_ * 0.042 + 0.034)) for a, b in ws for e in (-1, 1) for f_ in (-1, 1)])
    if sign_:
        d(board, lambda q: q.box(V(-0.36, -hy - 0.03, h - 0.27), V(hx - 0.04, -hy, h - 0.05), 0.008))
        txt(d, ink, sign_, ((hx - 0.4) / 2, -hy - 0.03, h - 0.16), -Y, 0.135, 0.008, 0.004)
    q_, d = on(p, name + '_roof', roof, c + Z * (h + GAP), (hx + 0.03, hy + 0.02), rh, lambda q: q.prism([V(-hx - 0.05, -hy - 0.06, 0), V(hx + 0.05, -hy - 0.06, 0), V(0, -hy - 0.06, rh - 0.06)], Y * (2 * hy + 0.1), 0.012), at=(0.0, 0.05, rh))
    d('trim', lambda q: [K.bar(q, V(e * (hx + 0.06), -hy - 0.065, 0.0), V(0, -hy - 0.065, rh - 0.05), 0.03, 0.04) for e in (-1, 1)])
    d('roof_c', lambda q: q.box(V(-0.09, -0.03, rh - 0.2), V(0.09, 0.13, rh), 0.01))
    d('lit', lambda q: q.cyl(V(0, -hy - 0.062, rh * 0.35), 0.055, 0.02, axis=Y, seg=14))
    return p


def village():
    e = 0.004
    B0 = R.host_at(DECK, -1.5, 0)
    z = DK + GAP
    # ----- the harbour
    q = Shape()
    for a, b, r_ in ((-1.75, 0.0, 0.2), (-1.3, -1.0, 0.15)):
        K.torus(q, V(a, b, DK), r_, 0.007, seg=20, ring=4)
        K.torus(q, V(a, b, DK), r_ * 1.5, 0.005, seg=20, ring=4)
    decal(deco(B0, 'sea_b', q))
    scr(B0, V(-1.22, -0.02, DK), Z, True)
    c = V(-1.62, -0.72, z)
    p, d = on(B0, 'fishing_boat', 'boat_c', c, (0.36, 0.19), 0.78, lambda q: hull(q, 0.95, 0.21, 0.2, 0.14), 18, at=(0.06, 0.02, 0.78))
    gunwale(d, 'boat_b', 0.95, 0.21, 0.2, 0.02, 0.14)
    txt(d, 'white', 'FUUT', (0.03, -0.206, 0.135), -Y, 0.085, 0.02, 0.003)
    H = at_(c, 18).inverted() @ K.human(B, p, at_(c, 18) @ V_T(0.06, 0.02, 0.2) @ Matrix.Rotation(-40 * D2R, 4, 'Z') @ Matrix.Scale(1.05, 4), 'yellow', legs=None, hair='grey', arms=((-0.14, -0.2, 0.2), (0.14, -0.2, 0.24)))
    d('yellow', lambda q: into(q, lambda s: s.cyl(V(0, 0.01, 0.465), 0.13, 0.016, seg=14) and s.lathe([(0.085, 0.46), (0.07, 0.54), (0.02, 0.56)], V(0, 0, 0), seg=12), H))
    d('wood', lambda q: tb(q, ((-0.12, -0.12, 0.42), (-0.5, -0.3, 0.75), (-0.72, -0.4, 0.8)), [0.016, 0.01, 0.006], 3, 5))
    # one fish stall, one customer
    c = V(-1.52, 0.74, z)
    p, d = on(B0, 'fish_stall', 'wood', c, (0.36, 0.2), 0.94, lambda q: q.box(V(-0.36, -0.2, 0), V(0.36, 0.12, 0.34), 0.012) and [q.box(V(a * 0.34 - 0.015, b - 0.015, 0), V(a * 0.34 + 0.015, b + 0.015, 0.86)) for a in (-1, 1) for b in (-0.18, 0.18)], at=(0, 0.02, 0.94))
    d('awning', lambda q: K.sheet(q, [[V(a, y_, zz) for y_, zz in ((0.24, 0.93), (0.0, 0.95), (-0.27, 0.82))] for a in (-0.4, 0, 0.4)], 0.03))
    d('trim', lambda q: [K.sheet(q, [[V(a + b, y_, zz + 0.006) for y_, zz in ((0.24, 0.93), (0.0, 0.95), (-0.275, 0.82))] for b in (0, 0.1)], 0.01) for a in (-0.3, -0.1, 0.1, 0.3 - 0.0001)], True)
    d('sky', lambda q: q.box(V(-0.33, -0.18, 0.34), V(0.33, 0.1, 0.375), 0.008))
    d('coral', lambda q: [bl(q, (-0.24 + 0.16 * i, -0.05, 0.4), (0.03, 0.1, 0.025), 8, 6) and q.prism([V(-0.24 + 0.16 * i, 0.03, 0.4), V(-0.28 + 0.16 * i, 0.1, 0.4), V(-0.2 + 0.16 * i, 0.1, 0.4)], Z * 0.012) for i in range(4)])
    d('white', lambda q: q.box(V(-0.26, -0.215, 0.06), V(0.26, -0.2, 0.28), 0.004))
    txt(d, 'ink', 'VERSE VIS', (0, -0.216, 0.17), -Y, 0.085, 0.008, 0.002, 1.0)
    p, d = R.pet(B, 'fish_cat', 'cat', V(-1.42, 0.27, z), 172, 0.8, B0, 'cat', arms=((-0.12, -0.18, 0.32), (0.12, -0.18, 0.32)), belly='white')
    d('coral', lambda q: bl(q, (0, -0.22, 0.32), (0.13, 0.03, 0.035), 9, 6) and q.prism([V(0.11, -0.22, 0.32), V(0.19, -0.22, 0.38), V(0.19, -0.22, 0.27)], Y * 0.012))
    # ----- the café
    D1 = R.host_at(DECK, 0, 0)
    q = Shape()
    for i in range(1, 9):
        y = -1.4 + 0.31 * i
        q.box(V(-0.97, y - 0.006, DK - 0.004), V(0.595, y + 0.006, DK + 0.002)).box(V(0.61, y - 0.006, DK - 0.004), V(1.6, y + 0.006, DK + 0.002)) if abs(y) < 1.1 else q.box(V(-0.97, y - 0.006, DK - 0.004), V(0.595, y + 0.006, DK + 0.002))
    house('cafe', -0.18, 1.06, 0.6, 0.24, 1.0, 'wall_b', 'roof', 0.5, 'KOFFIE', board='door')
    c = V(-0.3, 0.12, z)
    p, d = on(D1, 'bar', 'wood_b', c, (0.5, 0.17), 0.42, lambda q: q.box(V(-0.5, -0.13, 0), V(0.5, 0.15, 0.38), 0.012), at=(0.36, 0, 0.42))
    d('wood', lambda q: q.box(V(-0.54, -0.18, 0.375), V(0.54, 0.18, 0.42), 0.015) and [q.box(V(-0.42 + 0.21 * i - 0.08, -0.14, 0.05), V(-0.42 + 0.21 * i + 0.08, -0.125, 0.33), 0.005) for i in range(5)])
    q_, d = on(p, 'coffee_machine', 'steel', c + V(-0.28, 0.0, 0.42 + GAP), (0.19, 0.165), 0.42, lambda q: q.box(V(-0.17, -0.1, 0.0), V(0.17, 0.12, 0.05), 0.01) and q.box(V(-0.17, -0.02, 0.04), V(0.17, 0.12, 0.32), 0.02) and q.box(V(-0.17, -0.12, 0.2), V(0.17, 0.0, 0.32), 0.02), at=(0, 0.03, 0.42))
    d('red', lambda q: q.lathe([(0.1, 0.32), (0.1, 0.36), (0.04, 0.415)], V(0, 0.03, 0), seg=14))
    d('foam', lambda q: [bl(q, (a, b, h), r_, 8, 6) for a, b, h, r_ in ((0.12, -0.1, 0.42, 0.04), (0.16, -0.12, 0.5, 0.05), (-0.13, -0.08, 0.4, 0.035))])
    d('black', lambda q: [q.cyl(V(e * 0.08, -0.09, 0.18), 0.022, 0.05, seg=8) for e in (-1, 1)] and [q.cyl(V(-0.1 + 0.1 * i, -0.125, 0.27), 0.017, 0.012, axis=Y, seg=8) for i in range(3)])

    def keep(d, k):
        apron = lambda q: q.box(V(-0.1, -0.12, 0.1), V(0.1, -0.09, 0.42), 0.01)  # noqa: E731
        d('white', apron)
        d('ginger', lambda q: [bl(q, (e * 0.03, -0.095, 0.575), (0.04, 0.016, 0.014), 7, 5) for e in (-1, 1)])
        for i in range(5):                       # five cups on one arm
            cup(d, V_T(0.17 + 0.02 * i, -0.19, 0.44 + 0.065 * i))
    man('barkeeper', 'red', 'dark', (0.02, 0.52, z), 10, 0.78, 'ginger', 'short', ((-0.24, -0.16, 0.42), (0.17, -0.18, 0.41)), keep, host=D1)
    c = V(-0.42, -0.72, z)
    p, d = on(D1, 'table_inside', 'trim', c, (0.17, 0.17), 0.34, lambda q: q.cyl(V(0, 0, 0.32), 0.2, 0.03, seg=18) and q.lathe([(0.12, 0), (0.1, 0.03), (0.025, 0.05), (0.025, 0.31)], V(0, 0, 0), seg=12), at=(0, 0.03, 0.335))
    cup(d, V_T(-0.1, -0.06, 0.335), splash=0.3)
    d('pink', lambda q: q.lathe([(0.075, 0.55), (0.08, 0.63), (0.05, 0.66)], V(0.1, -0.06, 0), seg=12))
    d('white', lambda q: q.cyl(V(0.1, -0.06, 0.54), 0.1, 0.014, seg=14) and tb(q, ((0.1, -0.06, 0.34), (0.11, -0.06, 0.54)), 0.012))
    p, d, H = sitter('accordionist', 'wood', 0.32, -0.6, -40, 'blue', z=z, host=D1, seat='red', arms=((-0.24, -0.16, 0.22), (0.24, -0.16, 0.22)), trousers='dark', hair='grey')
    d('red', lambda q: [q.box(V(e * 0.2 - 0.035, -0.24, 0.4), V(e * 0.2 + 0.035, -0.08, 0.64), 0.012) for e in (-1, 1)])
    d('white', lambda q: q.box(V(-0.17, -0.225, 0.42), V(0.17, -0.095, 0.62), 0.004) and [q.box(V(0.236, -0.2, 0.42 + 0.03 * i), V(0.245, -0.12, 0.442 + 0.03 * i)) for i in range(7)])
    d('dark', lambda q: [q.box(V(-0.15 + 0.05 * i - 0.006, -0.23, 0.415), V(-0.15 + 0.05 * i + 0.006, -0.09, 0.625)) for i in range(7)])
    d('red', lambda q: into(q, lambda s: s.lathe([(0.1, 0.44), (0.11, 0.48), (0.04, 0.51)], V(0.02, 0, 0), seg=12), H))
    p, d = R.pet(B, 'cafe_dog', 'dog', V(-0.72, -1.17, z), 40, 0.7, D1, 'dog', eyes='shut', belly='white', arms=((-0.09, -0.1, 0.44), (0.09, -0.1, 0.44)))
    scr(D1, V(0.38, -1.02, DK), Z, True)
    # ----- the quiet end: a lady on a spring mattress, who sleeps through it all, and the light
    D2 = R.host_at(DECK, 1.0, 0)
    decal(deco(D1, 'wood_b', q))
    house('house', 1.06, 0.72, 0.31, 0.24, 0.86, 'wall', 'roof_c', 0.42)
    c = V(1.06, -0.45, z)
    p, d = on(D2, 'spring_bed', 'wood_b', c, (0.24, 0.42), 0.62, lambda q: q.box(V(-0.25, 0.38, 0), V(0.25, 0.43, 0.72), 0.02) and q.box(V(-0.25, -0.43, 0), V(0.25, -0.39, 0.34), 0.02) and q.box(V(-0.24, -0.4, 0.06), V(0.24, 0.4, 0.1), 0.006), at=(0, -0.1, 0.6))
    d('steel', lambda q: [tb(q, [(a + 0.04 * math.cos(t), b + 0.04 * math.sin(t), 0.1 + 0.032 * t / 2) for t in K.span(0, 4 * PI, 9)], 0.009, 1, 4) for a in (-0.16, 0.16) for b in (-0.28, 0.02, 0.3)])
    d('white', lambda q: q.box(V(-0.22, -0.38, 0.3), V(0.22, 0.38, 0.38), 0.03) and K.pillow(q, V(0, 0.27, 0.43), (0.36, 0.2, 0.12), n=6))
    d('blue', lambda q: q.blob(V(0, -0.1, 0.39), (0.23, 0.29, 0.2), seg=16, rings=9, shape=lambda v: V(v.x, v.y, max(v.z, -0.1))))
    d('skin', lambda q: bl(q, (0, 0.23, 0.53), (0.075, 0.085, 0.075), 12, 8) and bl(q, (0, 0.2, 0.61), 0.016, 6, 5))
    d('grey', lambda q: bl(q, (0, 0.29, 0.53), (0.085, 0.05, 0.075), 10, 7))
    d('pink', lambda q: [bl(q, (0, 0.33, 0.55), (0.09, 0.06, 0.08), 10, 7)] and tb(q, ((0, 0.36, 0.57), (0.1, 0.4, 0.62), (0.17, 0.4, 0.52)), [0.06, 0.04, 0.012], 3, 7))
    d('black', lambda q: [q.tube([V(e * 0.03 - 0.014, 0.215, 0.596), V(e * 0.03, 0.205, 0.602), V(e * 0.03 + 0.014, 0.215, 0.596)], [0.004] * 3, seg=4) for e in (-1, 1)])
    c = V(1.78, 0.08, z)
    p, d = on(D2, 'little_light', 'white', c, (0.2, 0.2), 1.06, lambda q: q.lathe([(0.21, 0), (0.2, 0.06), (0.15, 0.72), (0.19, 0.74), (0.19, 0.78), (0.09, 0.79)], V(0, 0, 0), seg=20), at=(0, 0, 1.06))
    d('red', lambda q: [q.lathe([(0.203 - 0.066 * a, 0.06 + a * 0.66), (0.203 - 0.066 * (a + 0.2), 0.06 + (a + 0.2) * 0.66), (0.18 - 0.066 * (a + 0.2), 0.06 + (a + 0.2) * 0.66), (0.18 - 0.066 * a, 0.06 + a * 0.66)], V(0, 0, 0), seg=20) for a in (0.12, 0.56)] and q.lathe([(0.12, 0.95), (0.08, 1.02), (0.05, 1.055)], V(0, 0, 0), seg=16))
    d('lamp', lambda q: q.cyl(V(0, 0, 0.87), 0.075, 0.17, seg=14))
    d('iron', lambda q: K.torus(q, V(0, 0, 0.86), 0.185, 0.008, seg=20, ring=4) and [q.cyl(V(0.185 * math.cos(a), 0.185 * math.sin(a), 0.82), 0.007, 0.09, seg=4) for a in K.span(0, 2 * PI, 10)[:-1]])
    d('door', lambda q: q.box(V(-0.06, -0.215, 0), V(0.06, -0.17, 0.27), 0.02))
    scr(D2, V(1.34, 0.18, DK), Z, True)
    # lamps on a string between the ribs
    for i, rib in enumerate(RIBS):
        x = (-0.95, 0.6, 1.5)[i]
        q, l_ = Shape(), Shape()
        A, C = body(x, -62, -SK - 0.36), body(x, 62, -SK - 0.36)
        P = [A.lerp(C, t) - Z * (0.35 * (1 - (2 * t - 1) ** 2)) for t in K.span(0, 1, 8)]
        q.tube(P, [0.009] * 9, seg=4)
        for k, o in enumerate(P[1:-1]):
            l_.blob(o - Z * 0.055, (0.038, 0.038, 0.05), seg=8, rings=6)
        deco(rib, 'dark', q)
        deco(rib, 'lamp', l_)


RIBS = []


# ===================================================================== in its stomach: what causes it =====================================================================
def stomach():
    z0, z1 = 1.98, 2.08
    f = Fine()
    a, b, w = -1.48, 0.38, 0.56
    f.px.box(V(a, -w, z0), V(b, w, z1), 0)
    pts = [V((a + b) / 2 + (b - a) / 2 * math.copysign(abs(math.cos(t)) ** 0.45, math.cos(t)), w * math.copysign(abs(math.sin(t)) ** 0.45, math.sin(t)), z0) for t in K.span(0, 2 * PI, 32)[:-1]]
    f.look(lambda q: q.prism(pts, Z * (z1 - z0), 0.02))
    fl = part('stomach', 'flesh', f)
    scr(fl, V(-0.86, 0.4, z1), Z, True)
    scr(fl, V(0.08, 0.36, z1), Z, False, 0.1)
    z = z1 + GAP
    c = V(-0.44, -0.14, z)
    p, d = on(fl, 'trampoline', 'steel', c, (0.4, 0.4), 0.16, lambda q: K.torus(q, V(0, 0, 0.14), 0.4, 0.025, seg=28, ring=6) and [q.cyl(V(0.38 * math.cos(t), 0.38 * math.sin(t), 0.07), 0.02, 0.14, seg=6) for t in K.span(0.4, 2 * PI + 0.4, 6)[:-1]], at=(0.0, -0.31, 0.15))
    d('dark', lambda q: q.cyl(V(0, 0, 0.13), 0.36, 0.02, seg=26))
    d('yellow', lambda q: K.torus(q, V(0, 0, 0.15), 0.37, 0.022, seg=28, ring=5) and q.box(V(-0.3, -0.44, 0.0), V(0.3, -0.42, 0.13), 0.006))
    txt(d, 'ink', 'HOP! HOP!', (0, -0.44, 0.066), -Y, 0.085, 0.008, 0.003, 1.0)
    # the walrus is 777 kilos, and very good at it
    q_, d = on(p, 'walrus', 'wood_b', c + V(0, 0.06, 0.16 + GAP), (0.2, 0.17), 0.46, lambda q: K.blend(q, [(V(0, 0.02, 0.2), (0.17, 0.15, 0.15)), (V(0, -0.02, 0.36), (0.12, 0.11, 0.11)), (V(0, 0.16, 0.08), (0.08, 0.14, 0.05))], 0.05) and [tb(q, ((e * 0.13, -0.02, 0.27), (e * 0.24, -0.06, 0.36), (e * 0.29, -0.07, 0.45)), [0.05, 0.045, 0.03]) for e in (-1, 1)], at=(0, 0.01, 0.455))
    d('pale', lambda q: [bl(q, (e * 0.04, -0.12, 0.34), (0.05, 0.045, 0.04), 9, 7) for e in (-1, 1)])
    d('white', lambda q: [q.cyl(V(e * 0.045, -0.14, 0.26), 0.014, 0.13, axis=Z, r2=0.006, seg=6) for e in (-1, 1)])
    d('black', lambda q: [bl(q, (e * 0.05, -0.1, 0.405), 0.013, 6, 5) for e in (-1, 1)] and bl(q, (0, -0.165, 0.365), (0.022, 0.014, 0.014), 7, 5))
    d('red', lambda q: K.torus(q, V(0, 0.0, 0.43), 0.1, 0.018, seg=16, ring=6))
    # and the jury is honest
    for i, (x, y, n) in enumerate(((-1.04, -0.37, '7'), (-1.26, 0.18, '9'))):
        p, d = R.pet(B, 'jury', ('frog', 'mouse')[i], V(x, y, z), 50 - 30 * i, 0.72, fl, arms=((-0.08, -0.16, 0.4), (0.08, -0.16, 0.4)))
        d('wood', lambda q: q.cyl(V(0, -0.19, 0.5), 0.012, 0.3, seg=6))
        d('white', lambda q: q.cyl(V(0, -0.2, 0.72), 0.13, 0.02, axis=Y, seg=20))
        d('ink', lambda q: K.letters(q, n, facing(V(0, -0.21, 0.72), -Y), 0.17, 0.008, 0.006), True)  # noqa: B023
    p, d = R.pet(B, 'next_in_line', 'bear', V(0.17, -0.12, z), -40, 0.86, fl, 'bear', arms=((-0.16, -0.08, 0.36), (0.16, -0.08, 0.36)))
    d('ink', lambda q: q.lathe([(0.121, 0.09), (0.132, 0.16), (0.126, 0.24), (0.09, 0.22), (0.09, 0.1)], V(0, 0.01, 0), seg=16))
    d('white', lambda q: q.box(V(-0.05, -0.135, 0.13), V(0.05, -0.115, 0.22), 0.004))


# ===================================================================== the sea bed =====================================================================
def fish(d, M, m, fin='yellow', eye_=True, k=1.0):
    D = lambda a, fn: d(a, lambda q: into(q, fn, M))  # noqa: E731
    D(m, lambda q: q.blob(V(0, 0, 0), (0.06, 0.14, 0.09), seg=12, rings=8) and q.prism([V(-0.008, 0.11, 0.0), V(-0.008, 0.24, 0.08), V(-0.008, 0.2, 0.0), V(-0.008, 0.24, -0.08)], X * 0.016))
    D(fin, lambda q: q.prism([V(-0.006, -0.05, 0.075), V(-0.006, 0.02, 0.15), V(-0.006, 0.09, 0.06)], X * 0.012) and [q.prism([V(e * 0.055, -0.02, -0.01), V(e * 0.13, 0.05, -0.05), V(e * 0.055, 0.04, -0.03)], Z * 0.01) for e in (-1, 1)])
    if eye_:
        D('white', lambda q: [bl(q, (e * 0.04, -0.09, 0.025), 0.024, 8, 6) for e in (-1, 1)])
        D('black', lambda q: [bl(q, (e * 0.055, -0.105, 0.027), 0.012, 6, 5) for e in (-1, 1)])


def sea_horse(x, y, m, crest, num, cap, turn=-90, tilt=14):
    c = V(x, y, BED + GAP)
    T = Matrix.Rotation(tilt * D2R, 4, 'X')
    S = V_T(0, 0, 0.02) @ T
    p, d = bed('sea_horse', m, x, y, (0.18, 0.2), 0.98, lambda q: into(q, lambda s: (tb(s, ((0, 0.02, 0.13), (0, -0.05, 0.12), (0, -0.05, 0.03), (0, 0.05, 0.0), (0, 0.13, 0.08), (0, 0.11, 0.2), (0, 0.03, 0.32), (0, 0.01, 0.46), (0, 0.05, 0.6), (0, 0.0, 0.72)), [0.014, 0.022, 0.028, 0.036, 0.048, 0.066, 0.105, 0.115, 0.075, 0.06], 4, 10),
                bl(s, (0, -0.045, 0.735), (0.062, 0.085, 0.065)), s.cyl(V(0, -0.17, 0.7), 0.028, 0.16, axis=V(0, -1, -0.25), r2=0.034, seg=9)), S), turn, at=(0.0, 0.05, 0.97))
    D = lambda k, fn, paint=False: d(k, lambda q: into(q, fn, S), paint)  # noqa: E731
    D(crest, lambda q: [q.cyl(V(0, 0.035 + 0.05 * math.sin(i * 0.9), 0.82 - 0.07 * i), 0.026, 0.085, axis=V(0, 0.7 + 0.2 * i, 0.9 - 0.2 * i), r2=0.003, seg=5) for i in range(5)] and q.prism([V(-0.01, 0.1, 0.42), V(-0.01, 0.24, 0.5), V(-0.01, 0.25, 0.36), V(-0.01, 0.13, 0.28)], X * 0.02))
    D('white', lambda q: [bl(q, (e * 0.045, -0.07, 0.755), 0.024, 8, 6) for e in (-1, 1)] and [q.cyl(V(e * 0.095, 0.012, 0.41), 0.088, 0.05, axis=X, seg=18) for e in (-1, 1)])
    D('black', lambda q: [bl(q, (e * 0.06, -0.085, 0.757), 0.012, 6, 5) for e in (-1, 1)] and [tb(q, ((e * 0.05, -0.12, 0.7), (e * 0.07, 0.0, 0.66), (e * 0.06, 0.1, 0.62)), 0.007, 3, 4) for e in (-1, 1)])
    for e in (-1, 1):
        D('ink', lambda q: K.letters(q, num, facing(V(e * 0.12, 0.012, 0.41), X * e), 0.12, 0.006, 0.004), True)  # noqa: B023
    # its jockey is a shrimp, with a cap
    D('shrimp', lambda q: tb(q, ((0, 0.3, 0.44), (0, 0.22, 0.44), (0, 0.17, 0.56), (0, 0.2, 0.7), (0, 0.12, 0.83)), [0.02, 0.045, 0.058, 0.052, 0.05], 3, 8) and [tb(q, ((e * 0.04, 0.15, 0.7), (e * 0.07, 0.08, 0.66)), 0.014, 2, 5) for e in (-1, 1)] and [tb(q, ((e * 0.02, 0.08, 0.83), (e * 0.05, 0.0, 0.95), (e * 0.1, 0.12, 1.02)), 0.006, 3, 4) for e in (-1, 1)])
    D(cap, lambda q: bl(q, (0, 0.13, 0.875), (0.058, 0.062, 0.045), 10, 7) and q.box(V(-0.04, 0.03, 0.862), V(0.04, 0.09, 0.874), 0.004))
    D('black', lambda q: [bl(q, (e * 0.035, 0.075, 0.835), 0.012, 6, 5) for e in (-1, 1)])
    d('sand_b', lambda q: [bl(q, (0.06 * math.sin(i * 2.2), 0.24 + 0.08 * i, 0.03 + 0.02 * i), 0.045 - 0.006 * i, 7, 5) for i in range(3)])


def coral(x, y, kind, turn=0.0, k=1.0):
    if kind == 'fan':
        def look(q):
            def grow(o, a, ln, r, n):
                e = o + V(math.sin(a), 0.03 * math.sin(a * 7), math.cos(a)) * ln
                q.tube([o, e], [r, r * 0.78], seg=6)
                q.blob(e, (r * 0.85,) * 3, seg=6, rings=4)
                if n:
                    for t in (-0.42, 0.38):
                        grow(e, a + t, ln * 0.8, r * 0.76, n - 1)
            for a in (-0.45, 0.05, 0.5):
                grow(V(a * 0.1, 0, 0.02), a, 0.2 * k, 0.036, 3)
        bed('coral', 'coral', x, y, (0.2, 0.17), 0.5 * k, look, turn, at=(0, 0, 0.5 * k))
    elif kind == 'tubes':
        p, d = bed('coral', 'coral_b', x, y, (0.2, 0.18), 0.5 * k, lambda q: [q.lathe([(0.045, 0), (0.05, h * 0.6), (0.072, h), (0.05, h), (0.04, h * 0.7)], V(a, b, 0), seg=11) for a, b, h in ((0, 0, 0.5 * k), (0.12, 0.05, 0.34 * k), (-0.12, 0.03, 0.4 * k), (0.05, -0.11, 0.22 * k), (-0.07, -0.12, 0.28 * k), (0.03, 0.13, 0.42 * k))], turn, at=(0, 0, 0.5 * k - 0.004))
        d('coral', lambda q: q.cyl(V(0, 0, 0.5 * k - 0.02), 0.05, 0.03, seg=10))
    elif kind == 'brain':
        p, d = bed('coral', 'coral_c', x, y, (0.24, 0.2), 0.32 * k, lambda q: q.blob(V(0, 0, 0.06), (0.26, 0.22, 0.26 * k), seg=20, rings=12), turn, at=(0, 0, 0.32 * k))
        d('pink', lambda q: [rope(q, [V(0.265 * math.cos(t) * math.cos(b), 0.225 * math.sin(t) * math.cos(b), 0.06 + 0.265 * k * math.sin(b)) for t in K.span(0, 2 * PI, 22)[:-1] for b in (lat + 0.09 * math.sin(t * 7),)], [0.014] * 22, 5, True) for lat in (0.25, 0.62, 0.98)])
    else:                                         # a rock with weed
        p, d = bed('rock', 'rock', x, y, (0.22, 0.19), 0.3 * k, lambda q: K.blend(q, [(V(0, 0, 0.1), (0.24, 0.2, 0.2 * k)), (V(0.13, -0.08, 0.05), (0.16, 0.13, 0.13)), (V(-0.14, 0.06, 0.06), (0.14, 0.13, 0.15))], 0.06), turn, at=(0, 0, 0.3 * k))
        for m, i0 in (('weed', 0), ('weed_b', 1)):
            d(m, lambda q: [K.sheet(q, [[V(a + 0.05 * math.sin(4 * t + i) + s * 0.028 * (1 - t), b + 0.03 * math.cos(3 * t + i), 0.08 + h * t) for s in (-1, 1)] for t in K.span(0, 1, 6)], 0.012) for i, (a, b, h) in enumerate(((-0.17, 0.1, 0.75), (0.17, 0.12, 0.6), (-0.08, 0.17, 0.95), (0.08, 0.16, 0.8), (0.2, -0.02, 0.45), (-0.22, -0.04, 0.5))) if i % 2 == i0])  # noqa: B023


def race():
    y = -2.72
    for x, yy, m, cr, n, cap in ((-2.5, y, 'horse', 'coral', '7', 'blue'), (-1.72, y + 0.42, 'horse_b', 'yellow', '3', 'green'), (-0.85, y - 0.12, 'horse_c', 'pink', '5', 'yellow'), (0.2, y + 0.2, 'horse', 'teal', '1', 'red')):
        sea_horse(x, yy, m, cr, n, cap)
    # number 4 is taking it seriously too
    p, d = bed('race_snail', 'snail', 1.35, y + 0.1, (0.18, 0.24), 0.42, lambda q: q.cyl(V(0, 0, 0.01), 0.1, 0.015, seg=8), -90, at=(0, 0.05, 0.4))
    K.snail(d, 1.0, (0, 0, 0), 0, 'coral')
    txt(d, 'ink', '4', (0.105, 0.05, 0.22), X, 0.14, 0.02, 0.005)
    txt(d, 'ink', '4', (-0.105, 0.05, 0.22), -X, 0.14, 0.02, 0.005)
    # finish
    p, d = bed('finish', 'trim', -3.42, -2.55, (0.17, 0.66), 1.3, lambda q: [q.box(V(-0.035, e * 0.62 - 0.035, 0), V(0.035, e * 0.62 + 0.035, 1.3), 0.008).box(V(-0.12, e * 0.62 - 0.08, 0), V(0.12, e * 0.62 + 0.08, 0.05), 0.01) for e in (-1, 1)], at=(0, -0.62, 1.3), more=(((0, 0.62, 1.3), Z, 0.1),))
    d('red', lambda q: q.box(V(-0.03, -0.58, 1.0), V(0.03, 0.58, 1.27), 0.01))
    for s in (1, -1):
        txt(d, 'trim', 'FINISH', (s * 0.03, 0, 1.135), X * s, 0.19, 0.01, 0.006)
    q = Shape()
    for i in range(12):
        for j in range(2):
            if (i + j) % 2:
                q.box(V(-3.42 - 0.11 + 0.11 * j, -3.15 + 0.1 * i, BED - 0.002), V(-3.42 + 0.11 * j, -3.05 + 0.1 * i, BED + 0.004))
    decal(deco(R.host_at(SAND, -3.4, -2.6), 'white', q))
    # the judge has been waiting since Tuesday
    c = V(-4.05, -2.72, 0)
    p, d = bed('race_judge', 'crab', c.x, c.y, (0.2, 0.17), 0.36, lambda q: bl(q, (0, 0, 0.2), (0.2, 0.14, 0.11), 16, 10) and [tb(q, ((e * 0.14, 0.02 + 0.06 * i, 0.16), (e * 0.27, 0.0 + 0.08 * i, 0.17), (e * 0.3, -0.02 + 0.08 * i, 0.0)), 0.02, 3, 5) for e in (-1, 1) for i in range(-1, 2)] and [tb(q, ((e * 0.17, -0.06, 0.22), (e * 0.28, -0.13, 0.3), (e * 0.25, -0.14, 0.42)), [0.03, 0.03, 0.035]) and bl(q, (e * 0.24, -0.14, 0.47), (0.055, 0.035, 0.07), 9, 7) for e in (-1, 1)] and [q.cyl(V(e * 0.06, -0.09, 0.32), 0.013, 0.09, seg=5) for e in (-1, 1)], 78, at=(0, 0.03, 0.31))
    d('white', lambda q: [bl(q, (e * 0.06, -0.09, 0.38), 0.032, 8, 6) for e in (-1, 1)])
    d('black', lambda q: [bl(q, (e * 0.06, -0.118, 0.385), 0.014, 6, 5) for e in (-1, 1)] and tb(q, ((-0.05, -0.135, 0.19), (0, -0.142, 0.175), (0.05, -0.135, 0.19)), 0.006, 3, 4))
    d('wood', lambda q: q.cyl(V(0.25, -0.17, 0.6), 0.012, 0.5, seg=6))
    d('white', lambda q: q.box(V(0.25, -0.177, 0.6), V(0.55, -0.165, 0.84)))
    d('black', lambda q: [q.box(V(0.25 + 0.075 * i, -0.18, 0.6 + 0.08 * j), V(0.325 + 0.075 * i, -0.162, 0.68 + 0.08 * j)) for i in range(4) for j in range(3) if (i + j) % 2])
    # the stand, with the regulars
    x0 = -1.15
    p, d = bed('grandstand', 'wood', x0, -1.62, (0.95, 0.3), 0.36, lambda q: q.box(V(-0.95, -0.3, 0), V(0.95, 0.0, 0.18), 0.01) and q.box(V(-0.95, 0.004, 0), V(0.95, 0.3, 0.36), 0.01), at=(0.8, 0.15, 0.36))
    d('navy', lambda q: q.box(V(-0.9, -0.315, 0.02), V(0.9, -0.3, 0.165), 0.004))
    txt(d, 'yellow', 'ZEEPAARDENRENNEN', (0, -0.315, 0.092), -Y, 0.115, 0.008, 0.003, 1.0)
    for i, (dx, m, f_, extra) in enumerate(((-0.77, 'coral', 'yellow', 0), (-0.23, 'yellow', 'coral_c', 1), (0.31, 'teal', 'yellow', 2))):
        q_, d = on(p, 'fan_fish', m, V(x0 + dx, -1.47, BED + GAP + 0.36 + GAP), (0.17, 0.17), 0.36, lambda q: q.cyl(V(0, 0, 0.06), 0.02, 0.12, seg=6) and q.cyl(V(0, 0, 0.01), 0.07, 0.018, seg=10), (-20, 10, -35)[i], at=(0, 0.0, 0.385))
        fish(d, V_T(0, 0.0, 0.24) @ Matrix.Scale(1.5, 4), m, f_)
        if extra == 0:
            d('ink', lambda q: q.lathe([(0.075, 0.36), (0.07, 0.42), (0.02, 0.45)], V(0, 0.0, 0), seg=10))
        if extra == 1:
            d('white', lambda q: q.box(V(-0.17, -0.235, 0.04), V(0.17, -0.215, 0.2), 0.004))
            d('ink', lambda q: K.letters(q, 'HUP 7', facing(V(0, -0.236, 0.12), -Y), 0.095, 0.006, 0.003), True)
        if extra == 2:
            d('ink', lambda q: q.prism([V(0.14, -0.05, 0.42), V(0.14, 0.18, 0.5), V(0.14, -0.05, 0.56)], X * 0.012) and q.cyl(V(0.146, -0.05, 0.4), 0.01, 0.34, seg=5))
    # the octopus runs eight counters at once
    c = V(2.75, -2.62, 0)
    arms_ = [(a, 0.36 + 0.06 * math.sin(a * 5)) for a in K.span(0.2, 2 * PI + 0.2, 8)[:-1]]
    p, d = bed('octopus', 'octo', c.x, c.y, (0.24, 0.24), 0.72, lambda q: K.blend(q, [(V(0, 0.03, 0.5), (0.2, 0.19, 0.2)), (V(0, 0, 0.28), (0.13, 0.12, 0.14))], 0.05) and [tb(q, ((0.08 * math.cos(a), 0.08 * math.sin(a), 0.22), (0.24 * math.cos(a), 0.24 * math.sin(a), 0.1), (r_ * math.cos(a), r_ * math.sin(a), 0.03 if math.sin(a) > -0.2 else 0.2), ((r_ + 0.1) * math.cos(a + 0.25), (r_ + 0.1) * math.sin(a + 0.25), 0.07 if math.sin(a) > -0.2 else 0.38)), [0.06, 0.05, 0.036, 0.018], 4, 7) for a, r_ in arms_], -14, at=(0, 0.03, 0.72))
    d('white', lambda q: [bl(q, (e * 0.075, -0.13, 0.47), (0.045, 0.035, 0.05), 10, 7) for e in (-1, 1)] and [q.box(V(x_ - 0.05, y_ - 0.008, 0.4), V(x_ + 0.05, y_, 0.52)) for a, r_ in arms_ if math.sin(a) < -0.2 for x_, y_ in (((r_ + 0.1) * math.cos(a + 0.25), (r_ + 0.1) * math.sin(a + 0.25)),)])
    d('black', lambda q: [bl(q, (e * 0.075, -0.162, 0.475), (0.018, 0.012, 0.026), 7, 5) for e in (-1, 1)] and q.lathe([(0.17, 0.67), (0.17, 0.685), (0.1, 0.69), (0.095, 0.76), (0.02, 0.77)], V(0, 0.04, 0), seg=16))
    d('pink', lambda q: bl(q, (0, -0.135, 0.35), (0.03, 0.02, 0.03), 8, 6))
    g = V_T(0.56, 0.08, 0)
    d('wood', lambda q: into(q, lambda s: s.cyl(V(0, 0.02, 0.3), 0.022, 0.6, seg=6), g))
    d('navy', lambda q: into(q, lambda s: s.box(V(-0.28, -0.02, 0.55), V(0.28, 0.02, 0.95), 0.01), g))
    d('yellow', lambda q: into(q, lambda s: K.letters(s, 'INZET', facing(V(0, -0.02, 0.84), -Y), 0.11, 0.008, 0.003) and K.letters(s, '1 SCHELP', facing(V(0, -0.02, 0.67), -Y), 0.085, 0.008, 0.002, 1.0), g), True)


def deep():
    # ----- right: school is out, and somebody sees them across
    x = 4.0
    q = Shape()
    for i in range(6):
        q.box(V(3.3 + 0.21 * i, -0.02, BED - 0.002), V(3.42 + 0.21 * i, 0.62, BED + 0.004), 0) if i < 5 else None
    decal(deco(R.host_at(SAND, 4.0, 0.3), 'white', q))
    p, d = bed('crossing_turtle', 'weed_b', 3.95, -0.42, (0.22, 0.19), 0.72, lambda q: K.blend(q, [(V(0, 0, 0.2), (0.13, 0.1, 0.17)), (V(0, -0.02, 0.52), (0.09, 0.09, 0.09)), (V(0, 0, 0.36), (0.05, 0.05, 0.08))], 0.04) and [tb(q, ((e * 0.1, -0.02, 0.3), (e * 0.22, -0.06, 0.36), (e * 0.28, -0.08, 0.46 if e > 0 else 0.34)), [0.045, 0.04, 0.05]) for e in (-1, 1)] and [bl(q, (e * 0.08, -0.04, 0.03), (0.06, 0.09, 0.03), 8, 5) for e in (-1, 1)], 62, at=(0, 0, 0.72))
    d('green', lambda q: bl(q, (0, 0.1, 0.24), (0.17, 0.1, 0.2), 14, 9))
    d('yellow', lambda q: q.box(V(-0.08, -0.115, 0.1), V(0.08, -0.095, 0.32), 0.01) and q.cyl(V(0, -0.01, 0.65), 0.09, 0.1, r2=0.075, seg=14) and q.box(V(-0.06, -0.14, 0.6), V(0.06, -0.07, 0.615), 0.004))
    d('black', lambda q: [bl(q, (e * 0.04, -0.105, 0.54), 0.013, 6, 5) for e in (-1, 1)])
    d('wood', lambda q: q.cyl(V(0.28, -0.1, 0.5), 0.014, 0.6, seg=6))
    d('ink', lambda q: q.cyl(V(0.28, -0.1, 0.86), 0.155, 0.02, axis=Y, seg=8, smooth=False))
    for s in (-1, 1):
        d('white', lambda q: K.letters(q, 'STOP', facing(V(0.28, -0.1 + s * 0.01, 0.86), Y * s), 0.105, 0.006, 0.003), True)  # noqa: B023
    for i, (a, b, m, bag_) in enumerate(((3.98, 0.3, 'coral_b', 'blue'), (3.9, 0.98, 'pink', 'green'), (4.05, 1.62, 'sky', 'red'))):
        k = 1.35 - 0.1 * i
        p, d = bed('school_fish', m, a, b, (0.17, 0.18), 0.38, lambda q: q.cyl(V(0, 0, 0.08), 0.018, 0.16, seg=6), 0 if i else 12, at=(0, 0.0, 0.4))
        fish(d, V_T(0, 0, 0.24) @ Matrix.Scale(k, 4), m, 'trim')
        d(bag_, lambda q: q.box(V(-0.09, 0.02, 0.3), V(0.09, 0.14, 0.41), 0.02))
    # ----- behind: what is left of an older solution, a diver on his hose, and a shark who practises
    x0, y0 = 0.95, 2.55
    for i, (a, b) in enumerate(((-1.05, -0.04), (0.04, 1.0))):
        n = 7
        R_ = []
        for u in K.span(a, b, n):
            w = 0.46 * (1 - min(1.0, abs(u)) ** 3.0 * 0.96) ** 0.6 + 0.02
            zt = 0.62 + 0.3 * max(0, -u) ** 2 + 0.24 * max(0, u) ** 2.2
            c = V(x0 + (u * 1.15 if i else u * 1.2 - 0.12), y0, BED + GAP)
            R_.append([c + V(0, -w, zt), c + V(0, -w * 0.94, zt * 0.45), c + V(0, -w * 0.45, 0.0), c + V(0, w * 0.45, 0.0), c + V(0, w * 0.94, zt * 0.45), c + V(0, w, zt)])
        lo, hi = R_[0][0].x, R_[-1][0].x
        p = part('wreck', 'wood_b', solid(V(lo + 0.05, y0 - 0.4, BED + GAP), V(hi - 0.05, y0 + 0.4, BED + GAP + 0.62), lambda q: K.loft(q, R_, smooth=False)))  # noqa: B023
        anchor(R.host_at(SAND, x0 + (0.5 if i else -0.6), y0), V(x0 + (0.5 if i else -0.6), y0, BED), Z)
        scr(p, V(hi - 0.24 if i else lo + 0.3, y0, BED + GAP + 0.62 + (0.13 if i else 0.12)), Z, True)
        q = Shape()
        for zf in (0.35, 0.62, 0.88):             # its planks
            for s in (0, 5):
                q.tube([r_[s].lerp(r_[s + (1 if s == 0 else -1)], (1 - zf) * 1.6) + V(0, -0.004 if s == 0 else 0.004, 0) for r_ in R_], [0.012] * len(R_), seg=4)
        deco(p, 'wood', q)
        gun = Shape()
        for s in (0, 5):
            gun.tube([r_[s] + Z * 0.02 for r_ in R_], [0.035] * len(R_), seg=6)
        deco(p, 'wood', gun)
        if i == 0:
            deco(p, 'dark', Shape().cyl(V(x0 - 0.52, y0 + 0.455, BED + 0.36), 0.17, 0.06, axis=Y, seg=9, smooth=False).cyl(V(x0 - 0.52, y0 - 0.455, BED + 0.36), 0.12, 0.06, axis=Y, seg=8, smooth=False))
            WRECK.append(p)
        else:
            decal(deco(p, 'trim', K.letters(Shape(), 'ZEEMEEUW', facing(V(x0 + 0.52, y0 + 0.462, BED + 0.46), Y), 0.13, 0.03, 0.004)))
    q_, d = on(WRECK[0], 'wreck_mast', 'wood', V(x0 - 0.42, y0, BED + GAP + 0.62 + GAP), (0.17, 0.17), 0.98, lambda q: q.cyl(V(0, 0, 0.49), 0.045, 0.98, r2=0.035, seg=9) and q.cyl(V(0, 0, 0.7), 0.026, 0.8, axis=X, seg=7), 8, at=(0, 0, 0.98))
    d('pale', lambda q: K.sheet(q, [[V(-0.34 + 0.17 * i, 0.03 + 0.05 * math.sin(i * 1.4 + j), 0.69 - (0.13 + 0.03 * math.sin(i * 3)) * j) for j in range(4)] for i in range(5)], 0.012))
    d('black', lambda q: bl(q, (0, 0.105, 0.5), (0.07, 0.02, 0.065), 9, 6) and [K.bar(q, V(-0.11, 0.1, 0.36 + 0.09 * (e > 0)), V(0.11, 0.1, 0.36 + 0.09 * (e < 0)), 0.025, 0.02) for e in (-1, 1)], True)
    # the diver
    c = V(-0.78, 2.72, 0)
    p, d = bed('diver', 'blue', c.x, c.y, (0.19, 0.19), 0.82, lambda q: K.blend(q, [(V(0, 0, 0.36), (0.14, 0.11, 0.17)), (V(-0.07, 0, 0.13), (0.06, 0.06, 0.13)), (V(0.07, 0, 0.13), (0.06, 0.06, 0.13)), (V(-0.17, -0.09, 0.42), (0.07, 0.1, 0.05)), (V(0.17, -0.09, 0.42), (0.07, 0.1, 0.05))], 0.045), 200, at=(0, 0, 0.82))
    d('gold', lambda q: bl(q, (0, 0, 0.67), (0.145, 0.145, 0.15), 18, 12) and q.cyl(V(0, 0, 0.545), 0.16, 0.04, seg=18) and K.torus(q, V(0, -0.135, 0.68), 0.07, 0.016, Y, 16, 6))
    d('dark', lambda q: q.cyl(V(0, -0.13, 0.68), 0.066, 0.02, axis=Y, seg=16) and [bl(q, (e * 0.075, -0.05, 0.035), (0.065, 0.11, 0.04), 9, 6) for e in (-1, 1)])
    d('white', lambda q: q.box(V(-0.17, -0.225, 0.36), V(0.17, -0.205, 0.54), 0.004))
    d('ink', lambda q: K.letters(q, 'KOFFIE?', facing(V(0, -0.226, 0.45), -Y), 0.075, 0.006, 0.002, 1.0), True)
    gi = at_(V(c.x, c.y, BED + GAP), 200).inverted()
    d('orange', lambda q: tb(q, (V(0, 0.1, 0.72), V(0.05, 0.3, 0.9), gi @ V(-0.72, 3.18, 1.75), gi @ V(-0.76, 3.3, SB - 0.04)), 0.024, 6, 6))
    d('foam', lambda q: [bl(q, (0.14 + 0.03 * math.sin(i * 2), -0.05, 0.85 + 0.17 * i), 0.026 + 0.007 * i, 8, 6) for i in range(5)])
    # the shark and the mirror
    c = V(-3.05, 2.6, 0)
    p, d = bed('shark', 'shark', c.x, c.y, (0.22, 0.2), 0.84, lambda q: tb(q, ((0, 0.34, 0.06), (0, 0.14, 0.05), (0, 0.02, 0.2), (0, 0.02, 0.42), (0, -0.03, 0.62), (0, -0.2, 0.7), (0, -0.33, 0.7)), [0.03, 0.08, 0.14, 0.165, 0.15, 0.11, 0.03], 4, 12) and q.prism([V(-0.012, 0.15, 0.48), V(-0.012, 0.36, 0.56), V(-0.012, 0.17, 0.26)], X * 0.024) and [q.prism([V(e * 0.14, -0.04, 0.44), V(e * 0.34, -0.12, 0.56), V(e * 0.15, 0.02, 0.32)], Y * 0.03) for e in (-1, 1)] and q.prism([V(-0.012, 0.28, 0.08), V(-0.012, 0.42, 0.26), V(-0.012, 0.4, 0.08), V(-0.012, 0.46, -0.0)], X * 0.024), 96, at=(0, 0.02, 0.8))
    d('white', lambda q: bl(q, (0, -0.12, 0.36), (0.12, 0.06, 0.2), 12, 9) and [q.cyl(V(0.09 * math.sin(a), -0.17 - 0.09 * math.cos(a), 0.6), 0.016, 0.04, axis=-Z, r2=0.001, seg=4) for a in K.span(-1.2, 1.2, 8)])
    d('black', lambda q: [bl(q, (e * 0.1, -0.17, 0.745), 0.018, 7, 5) for e in (-1, 1)])
    d('ink', lambda q: into(q, lambda s: K.torus(s, V(0, 0, 0), 0.16, 0.026, Z, 18, 6), V_T(0, 0.0, 0.52)))
    b_ = V_T(0.32, -0.12, 0.98)
    d('bubble', lambda q: into(q, lambda s: balloon(s, 0.3, 0.17, (-0.2, -0.28)), b_))
    for s in (1, -1):
        d('ink', lambda q: K.letters(q, 'boe?', b_ @ facing(V(0, 0.03 * s, 0), Y * s), 0.16, 0.012, 0.004), True)  # noqa: B023
    p, d = bed('mirror', 'gold', -2.12, 2.62, (0.17, 0.2), 0.96, lambda q: rope(q, [V(0.21 * math.cos(a), 0, 0.54 + 0.4 * math.sin(a)) for a in K.span(0, 2 * PI, 24)[:-1]], [0.032] * 24, 7, True) and [K.bar(q, V(e * 0.2, 0.0, 0.45), V(e * 0.22, 0.16, 0.0), 0.035) for e in (-1, 1)] and [K.bar(q, V(e * 0.2, 0.0, 0.45), V(e * 0.22, -0.12, 0.0), 0.035) for e in (-1, 1)], -84, at=(0, 0, 0.96))
    d('sky', lambda q: q.prism([V(0.2 * math.cos(a), -0.008, 0.54 + 0.385 * math.sin(a)) for a in K.span(0, 2 * PI, 24)[:-1]], Y * 0.016))
    d('white', lambda q: [K.bar(q, V(-0.1 + 0.07 * i, -0.012, 0.5 + 0.1 * i), V(0.0 + 0.07 * i, -0.012, 0.72 + 0.03 * i), 0.018, 0.004) for i in range(2)], True)
    # ----- left: an anglerfish reads by her own light
    c = V(-4.0, 0.42, 0)
    p, d = bed('angler', 'plum', c.x, c.y, (0.24, 0.25), 0.62, lambda q: q.box(V(-0.24, -0.2, 0.04), V(0.24, 0.22, 0.2), 0.04) and q.box(V(-0.24, 0.14, 0.1), V(0.24, 0.27, 0.56), 0.05) and [q.box(V(e * 0.25 - 0.045, -0.2, 0.04), V(e * 0.25 + 0.045, 0.22, 0.32), 0.03) for e in (-1, 1)], -68, at=(0.0, 0.2, 0.56))
    d('teal', lambda q: K.blend(q, [(V(0, 0.02, 0.36), (0.18, 0.15, 0.17)), (V(0, -0.1, 0.3), (0.15, 0.09, 0.09))], 0.045) and tb(q, ((0, 0.02, 0.52), (0, -0.04, 0.72), (0, -0.2, 0.76), (0, -0.27, 0.68)), [0.022, 0.014, 0.012, 0.01], 4, 6))
    d('lamp', lambda q: bl(q, (0, -0.28, 0.63), 0.05, 12, 8))
    d('white', lambda q: [bl(q, (e * 0.08, -0.1, 0.44), 0.04, 9, 7) for e in (-1, 1)] and [q.cyl(V(-0.1 + 0.04 * i, -0.185 + 0.05 * abs(i - 2.5) / 2.5, 0.335), 0.012, 0.06, r2=0.002, seg=4) for i in range(6)] and [q.box(V(min(0, e * 0.15), -0.33 + 0.0, 0.24), V(max(0, e * 0.15), -0.315, 0.42), 0.002) for e in (-1, 1)])
    d('black', lambda q: [bl(q, (e * 0.08, -0.136, 0.44), 0.016, 7, 5) for e in (-1, 1)] and [K.torus(q, V(e * 0.08, -0.142, 0.44), 0.045, 0.006, Y, 14, 4) for e in (-1, 1)])
    d('ink', lambda q: q.box(V(-0.155, -0.345, 0.235), V(0.155, -0.33, 0.425), 0.003))
    d('white', lambda q: K.letters(q, 'LICHT', facing(V(0, -0.346, 0.33), -Y), 0.075, 0.005, 0.002), True)
    # ----- what grows there
    for a in ((-4.05, -1.75, 'fan', 40, 1.2), (3.95, -2.0, 'tubes', 0, 1.2), (4.05, 2.7, 'rock', 20, 1.1), (-4.05, 2.35, 'brain', 0, 1.2), (2.72, 2.85, 'fan', -20, 1.3), (-3.75, 1.4, 'tubes', 30, 0.95), (3.1, -1.55, 'brain', 10, 0.9), (1.6, -1.75, 'rock', 60, 0.95)):
        coral(*a)


WRECK = []


# ===================================================================== the last one =====================================================================
def calf():
    """Her calf thinks it is the funniest thing ever, and isn't allowed to laugh."""
    c = V(0.15, 0.55, 0)
    p, d = bed('calf', 'whale', c.x, c.y, (0.5, 0.36), 0.66, lambda q: K.blend(q, [(V(-0.22, 0, 0.32), (0.36, 0.33, 0.31)), (V(0.2, 0, 0.28), (0.34, 0.26, 0.24)), (V(0.5, 0, 0.26), (0.2, 0.14, 0.14))], 0.055), 28, at=(-0.2, 0, 0.64))
    d('belly', lambda q: q.blob(V(-0.24, 0, 0.23), (0.34, 0.3, 0.235), seg=20, rings=12))
    d('black', lambda q: [tb(q, [(-0.44 + 0.055 * t, e * (0.262 - 0.012 * abs(t)), 0.41 + 0.035 * (1 - t * t)) for t in (-1, -0.5, 0, 0.5, 1)], 0.012, 2, 5) for e in (-1, 1)])
    d('pink', lambda q: [bl(q, (-0.46, e * 0.24, 0.33), (0.045, 0.02, 0.032), 8, 6) for e in (-1, 1)], True)
    d('whale_b', lambda q: [q.blob(V(-0.5, e * 0.15, 0.2), (0.085, 0.16, 0.05), seg=12, rings=8) for e in (-1, 1)] and [bl(q, (-0.2 + 0.12 * i, 0.03 * (-1) ** i, 0.6 - 0.03 * i), (0.04, 0.03, 0.02), 7, 5) for i in range(4)])
    g = at_(V(c.x, c.y, BED + GAP), 28)
    f = Fine()
    o = g @ V(0.78, 0, 0.0)
    f.px.box(V(-0.17, -0.2, 0), V(0.17, 0.2, 0.42), 0, at_(o, 28))
    f.look(lambda q: into(q, lambda s: tb(s, ((-0.11, 0, 0.25), (0.0, 0, 0.25), (0.1, 0, 0.34)), [0.12, 0.095, 0.06], 3, 10) and [s.prism([V(0.06, e * 0.02, 0.36), V(0.02, e * 0.2, 0.42), V(0.1, e * 0.34, 0.46), V(0.24, e * 0.24, 0.42), V(0.2, e * 0.02, 0.38)], Z * 0.045, 0.01) for e in (-1, 1)] and s.cyl(V(0, 0, 0.09), 0.05, 0.18, seg=8), at_(o, 28)))
    p = part('calf_tail', 'whale', f)
    anchor(R.host_at(SAND, o.x, o.y), V(o.x, o.y, BED), Z)
    scr(p, o + V(0, 0, 0.42), Z, True)
    # and somebody who can keep a secret
    x, y = -0.95, 0.42
    p, d = bed('hush_crab', 'crab', x, y, (0.19, 0.17), 0.34, lambda q: bl(q, (0, 0, 0.17), (0.17, 0.12, 0.1), 14, 9) and [tb(q, ((e * 0.12, 0.02 + 0.05 * i, 0.14), (e * 0.22, 0.07 * i, 0.15), (e * 0.25, 0.07 * i, 0.0)), 0.017, 2, 5) for e in (-1, 1) for i in range(-1, 2)] and tb(q, ((0.13, -0.05, 0.18), (0.16, -0.17, 0.2), (0.03, -0.17, 0.2)), 0.024) and bl(q, (0.02, -0.17, 0.215), (0.02, 0.03, 0.045), 7, 5) and [q.cyl(V(e * 0.05, -0.07, 0.27), 0.011, 0.08, seg=5) for e in (-1, 1)], 66, at=(0, 0.02, 0.27))
    d('white', lambda q: [bl(q, (e * 0.05, -0.07, 0.325), 0.03, 8, 6) for e in (-1, 1)])
    d('black', lambda q: [bl(q, (e * 0.05, -0.096, 0.328), 0.013, 6, 5) for e in (-1, 1)])
    b_ = V_T(-0.1, 0.05, 0.56)
    d('bubble', lambda q: into(q, lambda s: balloon(s, 0.24, 0.14, (0.1, -0.2)), b_))
    for s in (1, -1):
        d('ink', lambda q: K.letters(q, 'SSST!', b_ @ facing(V(0, 0.03 * s, 0), Y * s), 0.13, 0.01, 0.004), True)  # noqa: B023



if __name__ == '__main__':
    sea()
    WH = whale()
    bones()
    fountain()
    on_top()
    front()
    right()
    back()
    rubber_boat()
    mouth()
    village()
    stomach()
    race()
    deep()
    calf()

    K.fewer_shades(K.FAMILIES + (('white', 'paper', 'cup', 'gull', 'trim'),))
    B.join()
    print('faces nobody sees:', K.cull_hidden())
    lighter()
    if os.environ.get('NOBAKE') is None:
        K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.14, grime=0.09, base=0.95, decal_ao=0.35,
                       grain={'wood': ((2, 14, 14), 0.1), 'wood_b': ((2, 14, 14), 0.1), 'crate': ((14, 2, 14), 0.1), 'deck': ((1.2, 9, 9), 0.18), 'rib': ((6, 6, 6), 0.06), 'whale': ((1.5, 1.5, 1.5), 0.1), 'sand': ((9, 9, 9), 0.08)})
        print('meshes saved:', K.mix_colours(ROOT, 'whale'))
    B.save(ROOT, 'whale')
