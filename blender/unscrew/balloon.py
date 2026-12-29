"""The hot-air balloon for Unscrew: the Leeuwerik (Dutch for skylark) got stuck on the church spire in the middle of the mayor's speech. It leaks,
and only the hot air of the speech keeps it up, so nobody dares to interrupt him. The bell-ringer hands them tea.

Nothing is static: the square, the crypt, the soil and the foundation come apart too, and under the foundation hang the balloons of the bats.

Builds the scene from scratch, saves blender/unscrew/balloon.blend and exports games/unscrew/real/balloon.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/balloon.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: from the top down and from the outside in. The balloon (its band, its panels, the speech balloons in it), then the spire, the
bells and the tower, the roof of the church and who sleeps under it; who stands in the square; the ground; the crypt; the foundation.

No deadlocks, because every screw points up, outwards (away from the middle of its own building), or down where nothing is below it:
  * what stands on something hides its anchors: people > ground > crypt and soil > foundation;
  * the panels of the balloon that look at the spire have their screws high up, where they look over it;
  * the tower and the church never point at each other: the walls between them hang from what lies on them;
  * what stands in the square points up, never at the church.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bx, sb, solid, decal, facing, at_  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(7)


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, opacity
B = K.Build({
    'bal': ('#e2493b', 0.6), 'bal_b': ('#fbf0da', 0.6), 'band': ('#254a80', 0.6), 'band_t': ('#ffd257', 0.5),
    'wall': ('#f3ead6', 0.85), 'brick': ('#b8604a', 0.88), 'brick_b': ('#a04f3c', 0.88), 'stone': ('#e2d6bd', 0.8), 'slate': ('#51607a', 0.7), 'slate_b': ('#62728c', 0.7), 'spire': ('#5a9c8c', 0.6, 0.1),
    'door': ('#2f6f5e', 0.55), 'paving': ('#c9b8a0', 0.9), 'paving_b': ('#ad9a80', 0.9), 'cloth': ('#d2433a', 0.8), 'pew': ('#a06b42', 0.8),
    'grass': ('#7da556', 0.95), 'leaf': ('#5da24e', 0.9), 'leaf_b': ('#79b957', 0.9), 'bloom': ('#ffd9e6', 0.8), 'soil': ('#8a6248', 0.95), 'soil_b': ('#735038', 0.95), 'soil_c': ('#a57b5a', 0.95),
    'rock': ('#9a948a', 0.95), 'rock_b': ('#7f7a72', 0.95), 'concrete': ('#b9b0a2', 0.9), 'concrete_b': ('#a39a8c', 0.9), 'crypt': ('#9d95a8', 0.9), 'crypt_b': ('#857d92', 0.9),
    'metal': ('#aeb4bc', 0.35, 0.5), 'steel': ('#7a818c', 0.45, 0.4), 'dark': ('#3a3f49', 0.55, 0.2), 'black': ('#22252c', 0.6), 'paint': ('#f7f2e6', 0.6), 'gold': ('#e5b040', 0.3, 0.65), 'brass': ('#d9a441', 0.32, 0.6),
    'wicker': ('#c08d4f', 0.85), 'wicker_b': ('#9a6a36', 0.85), 'wood': ('#b98a55', 0.85), 'wood_b': ('#8a5f3c', 0.85), 'leather': ('#8f5a34', 0.65), 'bark': ('#7a5b43', 0.95), 'rope': ('#d9c49a', 0.9), 'sand': ('#ecd195', 0.95),
    'yellow': ('#f4bb35', 0.5), 'red': ('#d8433a', 0.5), 'c_red': ('#c8433a', 0.6), 'c_blue': ('#3572b8', 0.6), 'c_green': ('#3f9364', 0.6), 'c_teal': ('#2b98a3', 0.6), 'c_plum': ('#8a4a86', 0.6), 'c_cream': ('#e9dfc6', 0.6),
    'c_pink': ('#ef7fa0', 0.6), 'c_orange': ('#ef8a33', 0.6), 'navy': ('#27375c', 0.8), 'denim': ('#4c6a94', 0.9), 'grey': ('#8a8f99', 0.85), 'skin': ('#e8b18b', 0.7), 'skin_b': ('#8a5a3c', 0.7), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85),
    'hair_c': ('#c4c0b8', 0.85), 'hair_d': ('#b5532e', 0.85), 'fur': ('#6d6677', 0.9), 'fur_b': ('#9a8478', 0.9), 'mole': ('#4d4a58', 0.9), 'mouse': ('#a9a3a0', 0.9), 'dorm': ('#c98a4b', 0.9), 'wool': ('#fbf5e8', 0.95), 'bat': ('#5b4a6b', 0.85), 'bat_b': ('#7a6490', 0.85),
    'duck': ('#ffd43c', 0.4), 'beak': ('#f28a2b', 0.5), 'snail': ('#d9a878', 0.7), 'shell': ('#a8623f', 0.6), 'ghost': ('#dfe8ee', 0.7),
    'glass': ('#bfe3ea', 0.06, 0.1, 0, 0.24), 'glass_t': ('#b5702f', 0.1, 0.0, 0, 0.8), 'glass_d': ('#27405e', 0.1, 0.3), 'lamp': ('#fff2c4', 0.4, 0.0, 2.0), 'fire': ('#ffb13c', 0.4, 0.0, 2.2), 'g_red': ('#ef5a4c', 0.35, 0.0, 0.5), 'g_blue': ('#4f9be0', 0.35, 0.0, 0.5), 'g_yel': ('#ffd35c', 0.35, 0.0, 0.5),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
G = 0.006     # half the seam between two slabs
GAP = 0.007   # what stands on something stands this far above it

# ===================================================================== the plan =====================================================================
# x: left to right, y: from the front to the back, z: up. The church lies along the back, its tower on the left, the square in front.
X0, X1, Y0, Y1 = -4.6, 4.6, -3.6, 3.6
BZ0, BZ = 1.0, 1.24             # the foundation; under it hang the bats
AZ0, GZ = 2.14, 2.42            # the ground: its underside, and what everything stands on
CX, CY = -0.98, 0.32            # the crypt lies to the right of CX and behind CY; the rest is soil
TX, TY, TR = -2.4, 1.42, 0.78   # the middle of the tower, and half its width
Z1, Z2, Z3 = 3.74, 5.02, 6.04   # its floors: above the bell rope lives the bell-ringer, above that hang the bells, and there the spire begins
FT = 0.18                       # how thick those floors are
NX0, NX1, NY0, NY1 = -1.6, 3.7, 0.5, 2.56       # the church
NZ, NF = 3.96, 4.12             # the top of its walls, and the floor under its roof
NM = 1.05                       # where its two halves meet
BC, BR = V(-0.92, 1.04, 7.95), 1.9      # the middle of the balloon and its radius
BK = V(-0.64, 0.02, 4.52)       # the middle of its basket's floor
BASE, DECK = {}, {}
MAYOR = V(0.3, -0.98, GZ + 0.32)        # where the mayor stands
HORN = V(1.14, -0.92, GZ + 0.62)        # the horn that catches the speech


def host_at(d, x, y):
    for (x0, x1, y0, y1), o in d.items():
        if x0 <= x <= x1 and y0 <= y <= y1:
            return o
    raise ValueError((x, y))


def deck_at(x, y):
    return host_at(DECK, x, y)


def base_at(x, y):
    return host_at(BASE, x, y)


def named(name):
    return bpy.data.objects[name]


def box2(p, q):
    """The two corners of a box, whichever way round they come."""
    return V(*(min(a, b) for a, b in zip(p, q))), V(*(max(a, b) for a, b in zip(p, q)))


def text(host, m, s, at, d, h, depth=0.012, fat=0.003, spacing=1.05, mc=0.0, fit=None):
    """Lettering on an upright face, or on any frame at; as much smaller as it takes to be no wider than fit."""
    fr = at if isinstance(at, Matrix) else facing(at, d)
    q = K.letters(Shape(), s, Matrix.Identity(4), h, depth, fat, spacing, curve=1 if h < 0.16 else 2)
    if fit:
        xs = [v.co.x for v in q.bm.verts]
        k = min(1.0, fit / max(1e-3, max(xs) - min(xs)))
        K.place(q, Matrix.Diagonal((k, k, 1, 1)))
    return decal(deco(host, m, K.place(q, fr), mc))


def stand(name, m, x, y, half, h, look, host=None, z=GZ, turn=0.0, mc=0.0, at=None, n=Z, more=()):
    """thing() on the ground, or on host at height z."""
    return K.thing(B, name, m, V(x, y, z + GAP), half, h, look, host or deck_at(x, y), turn, mc, at, n, GAP, more)


def pipe(sh, pts, r, seg=10):
    """A long bent tube without the twists that Shape.tube() gets where a line turns past the vertical."""
    rows, a = [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.orthogonal().normalized() if a is None else (a - t * a.dot(t)).normalized()
        b = t.cross(a)
        rows.append([p + (a * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * r for k in range(seg)])
    return K.loft(sh, rows)


def seam(a, b, i, n):
    return a + (G if i else 0), b - (G if i < n - 1 else 0)


def tilt(o, a, ax='X'):
    """A turn of a degrees round a point."""
    return Matrix.Translation(o) @ Matrix.Rotation(math.radians(a), 4, ax) @ Matrix.Translation(-Vector(o))


# ===================================================================== who is there =====================================================================
DOWN = ((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4))


class Who:
    """What dress functions draw with: the part, its scale and the frames of its body and its head."""

    def __init__(self, p, g, body, head):
        self.p, self.g, self.body, self.head = p, g, body, head

    def on(self, m, fn, fr=None, paint=False, mc=0.0):
        q = Shape()
        fn(q)
        o = deco(self.p, m, K.place(q, self.g @ (fr or self.body)), mc)
        return decal(o) if paint else o

    def hat(self, m, fn):
        return self.on(m, fn, self.head)


def body(p, g, coat, legs='denim', skin='skin', hair='hair', style='short', arms=DOWN, nod=0.0, tip=0.0, lean=0.0, eyes='open', mouth=None, pose='stand', feet='black', dress=None):
    """Somebody 0.72 high, drawn on part p in the frame g (feet on the ground, or hips on the seat at z 0.2 when sitting), looking to -y. nod: the head
    forward, tip: to the side, lean: the whole upper body back, in degrees; eyes: 'open' or 'shut'; mouth: None, 'o' or 'smile'; pose: 'stand', 'sit' or
    'float' (nothing below the hips)."""
    up = tilt(V(0, 0, 0.22), -lean)
    head = up @ tilt(V(0, 0.01, 0.53), nod) @ tilt(V(0, 0.01, 0.53), tip, 'Y')
    w = Who(p, g, up, head)
    S = (-1, 1)
    w.on(coat, lambda q: K.blend(q, [(V(0, 0, 0.36), (0.125, 0.1, 0.17)), (V(0, 0, 0.47), (0.12, 0.085, 0.07))], 0.058))

    def sleeves(q):
        for s, a in zip(S, arms):
            u, v = V(s * 0.105, 0, 0.485), V(*a)
            e = (u + v) / 2 + V(s * 0.035, 0.03, -0.035)
            q.tube(*K.flowing([u, e, u * 0.1 + v * 0.9], [0.046, 0.041, 0.035], 2), seg=6)
    w.on(coat, sleeves)
    w.on(skin, lambda q: [q.blob(V(*a), (0.032,) * 3, seg=7, rings=5) for a in arms])
    w.on(skin, lambda q: q.blob(V(0, -0.005, 0.62), (0.08, 0.082, 0.09), seg=12, rings=8).blob(V(0, -0.088, 0.61), (0.018, 0.02, 0.02), seg=7, rings=5).cyl(V(0, 0, 0.53), 0.034, 0.06, seg=7), head)
    if eyes == 'open':
        w.on('black', lambda q: [q.blob(V(s * 0.03, -0.079, 0.637), (0.0095, 0.008, 0.013), seg=6, rings=4) for s in S], head)
    else:
        w.on('black', lambda q: [q.box(V(s * 0.03 - 0.015, -0.086, 0.627), V(s * 0.03 + 0.015, -0.076, 0.633), 0) for s in S], head)
    if mouth == 'o':
        w.on('black', lambda q: q.blob(V(0, -0.078, 0.572), (0.019, 0.01, 0.017), seg=9, rings=5), head)
    elif mouth == 'smile':
        w.on('black', lambda q: q.tube([V(-0.022, -0.078, 0.583), V(0, -0.08, 0.574), V(0.022, -0.078, 0.583)], [0.004] * 3, seg=4), head)
    if hair:
        def locks(q):
            q.blob(V(0, 0.018, 0.655), (0.087, 0.081, 0.073), seg=10, rings=6)
            if style == 'tails':
                for s in S:
                    q.tube([V(s * 0.08, 0.03, 0.66), V(s * 0.125, 0.04, 0.62), V(s * 0.12, 0.05, 0.53)], [0.022, 0.03, 0.008], seg=7)
            if style == 'long':
                q.blob(V(0, 0.05, 0.57), (0.081, 0.05, 0.12), seg=10, rings=7)
            if style == 'bun':
                q.blob(V(0, 0.05, 0.735), (0.042, 0.042, 0.038), seg=9, rings=6)
        w.on(hair, locks, head)
    if pose == 'stand':
        w.on(legs, lambda q: [q.tube([V(s * 0.055, 0, 0.0), V(s * 0.06, 0, 0.27)], [0.052, 0.062], seg=9) for s in S], Matrix.Identity(4))
        w.on(feet, lambda q: [q.blob(V(s * 0.056, -0.025, 0.022), (0.05, 0.08, 0.03), seg=8, rings=5) for s in S], Matrix.Identity(4))
    elif pose == 'sit':
        w.on(legs, lambda q: [q.tube([V(s * 0.055, 0.02, 0.25), V(s * 0.062, -0.2, 0.26), V(s * 0.062, -0.235, 0.22), V(s * 0.06, -0.235, 0.03)], [0.064, 0.057, 0.054, 0.046], seg=8) for s in S], Matrix.Identity(4))
        w.on(feet, lambda q: [q.blob(V(s * 0.06, -0.265, 0.02), (0.045, 0.075, 0.03), seg=8, rings=5) for s in S], Matrix.Identity(4))
    if dress:
        dress(w)
    return w


def folk(name, coat, x, y, turn, h=0.66, host=None, z=GZ, mc=0.0, force=True, hide=True, base=None, **k):
    """Somebody in the square: a part with a screw on the head, and a hidden one under the feet. base(shape) draws what they stand on."""
    host = host or deck_at(x, y)
    s = h / 0.72
    g = at_(V(x, y, z + GAP), turn, s)
    f = Fine()
    hx = 0.17
    f.px.box(V(-hx, -hx, 0), V(hx, hx, 0.735 * s), 0, at_(V(x, y, z + GAP), turn))
    f.look(lambda q: K.into(q, base or (lambda t: t.blob(V(0, 0, 0.3), (0.08, 0.07, 0.08), seg=8, rings=5)), g))
    p = part(name, coat if base is None else base.m, f, mc)
    w = body(p, g, coat, **k)
    top = w.g @ w.head @ V(0, 0.012, 0.736)
    top.z = max(top.z, z + GAP + 0.736 * s)
    scr(p, top, Z, force, mc)
    if hide:
        anchor(host, V(x, y, z), Z, mc)
    return p, w


def cap(m, band=None, peak=True):
    def go(w):
        w.hat(m, lambda q: q.cyl(V(0, 0.005, 0.712), 0.1, 0.055, seg=18) and (q.blob(V(0, -0.075, 0.69), (0.075, 0.05, 0.012), seg=12, rings=5) if peak else q))
        if band:
            w.hat(band, lambda q: q.cyl(V(0, 0.005, 0.692), 0.102, 0.016, seg=18))
    return go


def brim(m, band=None, r=0.14, hh=0.055):
    """A hat with a brim."""
    def go(w):
        w.hat(m, lambda q: q.cyl(V(0, 0.005, 0.688), r, 0.014, seg=20).cyl(V(0, 0.005, 0.69 + hh / 2), 0.084, hh, seg=18, r2=0.076))
        if band:
            w.hat(band, lambda q: q.cyl(V(0, 0.005, 0.704), 0.0865, 0.018, seg=18))
    return go


def nightcap(m='c_blue', tip='paint'):
    def go(w):
        w.hat(m, lambda q: q.tube(*K.flowing([V(0, 0.01, 0.665), V(0, 0.02, 0.73), V(0.06, 0.04, 0.755), V(0.14, 0.05, 0.69)], [0.092, 0.07, 0.042, 0.014], 3), seg=10))
        w.hat(tip, lambda q: q.blob(V(0.145, 0.05, 0.675), (0.028,) * 3, seg=8, rings=6))
    return go


def both(*fns):
    def go(w):
        for f in fns:
            f(w)
    return go


def den(host, name, m, c, hx, z, look, turn=0.0, h=0.5):
    """K.den() with the body functions of this script: returns the part, its frame and a deco()."""
    return K.den(B, host, name, m, c, hx, z, look, turn, h, GAP)


# ----- small animals, drawn round the origin, looking to -y; d is a deco() of thing() or den(), fr a place in its frame -----
def draw(d, fr):
    return lambda m, fn, paint=False: d(m, lambda q: K.into(q, fn, fr), paint)


def mouse(d, fr, m='mouse', arms=((-0.06, -0.06, 0.09), (0.06, -0.06, 0.09)), eyes=True):
    """0.25 high, sitting up."""
    t = draw(d, fr)
    t(m, lambda q: K.blend(q, [(V(0, 0.01, 0.065), (0.056, 0.05, 0.068)), (V(0, -0.02, 0.165), (0.045, 0.052, 0.042))], 0.032).tube(*K.flowing([V(0, 0.05, 0.03), V(0.06, 0.09, 0.02), V(0.11, 0.05, 0.02)], [0.01, 0.008, 0.003], 3), seg=5))
    t(m, lambda q: [q.tube([V(s * 0.035, -0.01, 0.105), V(*a)], [0.017, 0.013], seg=6) for s, a in zip((-1, 1), arms)])
    t('c_pink', lambda q: [q.cyl(V(e * 0.047, 0.005, 0.215), 0.034, 0.012, axis=Y, seg=12) for e in (-1, 1)] and q.blob(V(0, -0.074, 0.165), (0.01,) * 3, seg=6, rings=4))
    t('black', lambda q: [q.blob(V(e * 0.019, -0.062, 0.18), (0.0075,) * 3, seg=6, rings=4) if eyes else q.box(V(e * 0.019 - 0.01, -0.07, 0.176), V(e * 0.019 + 0.01, -0.06, 0.18), 0) for e in (-1, 1)])
    return t


def mole(d, fr, arms=((-0.13, -0.09, 0.17), (0.13, -0.09, 0.17)), m='mole'):
    """0.42 high, standing up, with its pink nose and shovels of hands."""
    t = draw(d, fr)
    t(m, lambda q: K.blend(q, [(V(0, 0.02, 0.15), (0.125, 0.11, 0.155)), (V(0, -0.02, 0.32), (0.09, 0.09, 0.085)), (V(0, -0.1, 0.305), (0.042, 0.06, 0.038))], 0.045))
    t(m, lambda q: [q.tube([V(s * 0.09, 0, 0.23), V(*a)], [0.04, 0.032], seg=7) for s, a in zip((-1, 1), arms)])
    t('c_pink', lambda q: q.blob(V(0, -0.16, 0.31), (0.022, 0.02, 0.02), seg=8, rings=6) and [q.blob(V(*a), (0.042, 0.022, 0.045), seg=8, rings=5) for a in arms] and [q.blob(V(s * 0.06, -0.09, 0.015), (0.04, 0.06, 0.02), seg=8, rings=4) for s in (-1, 1)])
    t('black', lambda q: [q.blob(V(e * 0.034, -0.1, 0.35), (0.008,) * 3, seg=6, rings=4) for e in (-1, 1)])
    return t


def batty(d, fr, m='bat', wings=0.0, eyes=True):
    """A bat, 0.3 high; it hangs, so turn fr over for that. wings: how far they're spread, 0 (folded round it) to 1."""
    t = draw(d, fr)
    t(m, lambda q: K.blend(q, [(V(0, 0, 0.09), (0.06, 0.052, 0.085)), (V(0, -0.012, 0.205), (0.056, 0.054, 0.05))], 0.04) and [q.cyl(V(s * 0.036, -0.005, 0.275), 0.028, 0.075, axis=V(s * 0.3, 0, 1), r2=0.004, seg=7) for s in (-1, 1)])

    def wing(q):
        for s in (-1, 1):
            if wings < 0.1:
                q.blob(V(s * 0.052, -0.008, 0.095), (0.028, 0.06, 0.1), seg=9, rings=7)
                continue
            w = 0.3 * wings
            rim = [V(s * 0.045, 0.012, 0.155), V(s * (0.045 + w * 0.45), 0.02, 0.235), V(s * (0.045 + w), 0.02, 0.17), V(s * (0.045 + w * 0.8), 0.02, 0.1), V(s * (0.045 + w * 0.62), 0.02, 0.115), V(s * (0.045 + w * 0.42), 0.02, 0.05), V(s * (0.045 + w * 0.26), 0.02, 0.085), V(s * 0.045, 0.012, 0.035)]
            q.prism(rim, V(0, 0.012, 0))
    t('bat_b', wing)
    t('wool', lambda q: q.blob(V(0, -0.045, 0.09), (0.035, 0.016, 0.05), seg=8, rings=6))
    t('black', lambda q: q.blob(V(0, -0.068, 0.198), (0.009,) * 3, seg=6, rings=4) and [q.blob(V(e * 0.022, -0.06, 0.218), (0.009, 0.008, 0.011), seg=6, rings=4) if eyes else q.box(V(e * 0.022 - 0.011, -0.069, 0.214), V(e * 0.022 + 0.011, -0.058, 0.218), 0) for e in (-1, 1)])
    return t


# ===================================================================== under the ground =====================================================================
BXS = (X0, -1.5, 1.6, X1)
AXS = (X0, -1.3, 1.7, X1)
UPSIDE = Matrix.Rotation(math.pi, 4, 'X')


def foundation():
    for i in range(3):
        for s, y0, y1 in ((-1, Y0, CY), (1, CY, Y1)):
            a, b = seam(BXS[i], BXS[i + 1], i, 3)
            c, d = (y0, y1 - G) if s < 0 else (y0 + G, y1)
            p = part('foundation', 'concrete', bx(a, b, c, d, BZ0, BZ), bev=0.03)
            BASE[BXS[i], BXS[i + 1], y0, y1] = p
            xm, ym = (a + b) / 2, (c + d) / 2
            for u, v, mc in ((-1.15, -1.1, 0), (1.15, 1.1, 0), (1.15, -1.1, 0.5)):
                scr(p, V(xm + u, ym + v, BZ0), -Z, not mc, mc)
            rb = Shape()
            for k in (-1.33, 1.33):
                sb(rb, xm + k - 0.05, xm + k + 0.05, c + 0.1, d - 0.1, 0.94, BZ0 + 0.02, 0.01)
            for k in (-1.42, 1.42):
                sb(rb, xm - 1.33, xm + 1.33, ym + k - 0.05, ym + k + 0.05, 0.945, BZ0 + 0.02, 0.01)
            deco(p, 'concrete_b', rb)


def hang(name, m, x, y, half, h, look, turn=0.0):
    """Something in the world of the bats: it hangs under the foundation, and is drawn the right way up for them."""
    hx, hy = (max(v, 0.165) for v in half)
    g = Matrix.Translation(V(x, y, BZ0 - GAP)) @ UPSIDE @ Matrix.Rotation(math.radians(turn), 4, 'Z')
    f = Fine()
    f.px.box(V(-hx, -hy, 0), V(hx, hy, h), 0, g)
    f.look(lambda q: K.into(q, look, g))
    p = part(name, m, f)
    scr(p, g @ V(0, 0, h), -Z, True)
    anchor(base_at(x, y), V(x, y, BZ0), -Z)

    def d(m2, fn, paint=False):
        o = deco(p, m2, K.into(Shape(), fn, g))
        return decal(o) if paint else o
    return p, d, g


def small_balloon(d, r=0.24, z=0.52, m2='bal_b', n=8):
    """What a little balloon needs besides its envelope: stripes, ropes and a basket with room for one."""
    d(m2, lambda q: [K.skin(q, lambda a, b: ((lambda v: (V(0, 0, z) + V(v.x * r, v.y * r, v.z * r * 1.12), v))(V(math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b)))), (2 * math.pi * k / n, 2 * math.pi * (k + 0.5) / n), (0.16, 2.6), (1, 5), 0.009) for k in range(n)], True)
    d('rope', lambda q: [K.bar(q, V(sx * 0.085, sy * 0.085, 0.12), V(sx * 0.13, sy * 0.13, z - r * 0.92), 0.007) for sx in (-1, 1) for sy in (-1, 1)])
    d('wicker', lambda q: q.box(V(-0.1, -0.1, 0.0), V(0.1, 0.1, 0.12), 0.012))
    d('wicker_b', lambda q: q.box(V(-0.108, -0.108, 0.108), V(0.108, 0.108, 0.13), 0.008).box(V(-0.104, -0.104, 0.05), V(0.104, 0.104, 0.062), 0))


def upside_down():
    """The bats' balloons hang under the foundation: for a bat that is up."""
    for i, (x, y, r, z, m, m2, t) in enumerate(((-3.1, -1.7, 0.27, 0.5, 'c_teal', 'c_cream', 10), (0.05, -1.85, 0.24, 0.42, 'yellow', 'c_red', -25), (3.1, -1.6, 0.27, 0.5, 'c_red', 'c_cream', 20),
                                                (-2.9, 1.9, 0.24, 0.44, 'c_plum', 'c_pink', 160), (0.2, 2.0, 0.27, 0.5, 'c_green', 'yellow', 185), (3.0, 1.95, 0.25, 0.46, 'c_blue', 'c_cream', 150))):
        p, d, g = hang('bat_balloon', m, x, y, (0.2, 0.2), z + r * 1.12, lambda q: q.blob(V(0, 0, z), (r, r, r * 1.12), seg=16, rings=9).cyl(V(0, 0, z - r * 1.0), r * 0.42, r * 0.36, r2=r * 0.62, seg=14), t)  # noqa: B023
        small_balloon(d, r, z, m2)
        batty(d, at_(V(0, 0, 0.02), 0, 0.62), wings=0.9 if i % 2 else 0.6)
        if i in (0, 2, 4):
            decal(deco(p, 'paint', K.place(K.letters(Shape(), '7' if i == 0 else ('OP' if i == 2 else 'HOERA'), Matrix.Identity(4), 0.12 if i < 4 else 0.07, 0.02, 0.004), g @ facing(V(0, -r - 0.004, z + 0.02), -Y))))


den_of = {}


def soils():
    zt, zb = AZ0 - GAP, BZ + GAP
    blocks = ((X0, BXS[1] - G, Y0, CY - G, (0.7, 2.35)), (BXS[1] + G, BXS[2] - G, Y0, CY - G, (0.55, 2.55)), (BXS[2] + G, X1, Y0, CY - G, (0.6, 2.35)), (X0, CX - G, CY + G, Y1, (0.9, 2.75)))
    for i, (a, b, c, d, (u0, u1)) in enumerate(blocks):
        f = Fine()
        back = i == 3
        K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 2 if back else 0, zb, zt, u0, u1, 1.39, 2.05, 0.8, step=0.09, even=True)
        p = part('soil', 'soil', f)
        lip, um, hu = [], (u0 + u1) / 2, (u1 - u0) / 2
        o, ex, out = (V(b, d, 0), -X, Y) if back else (V(a, c, 0), X, -Y)
        for k in range(36):
            t = 2 * math.pi * k / 36
            q = (abs(math.cos(t)) ** 3 + abs(math.sin(t)) ** 3) ** (-1 / 3)
            e = V(math.cos(t) / hu, 0, math.sin(t) / 0.33).normalized()
            m, side = o + ex * (um + hu * q * math.cos(t)) + Z * (1.72 + 0.33 * q * math.sin(t)), ex * e.x + Z * e.z
            w = 0.035 + 0.01 * math.sin(k * 2.3)
            lip.append([m + side * w * math.cos(v) + out * w * 0.7 * math.sin(v) for v in (0.0, 1.05, 2.1, 3.15, 4.4, 5.2)])
        deco(p, 'soil_c', K.looped(Shape(), lip, True))
        den_of[i] = (p, (lambda u, b=b: b - u) if back else (lambda u, a=a: a + u))
        hole = lambda u, z, w=(u0, u1): w[0] - 0.1 < u < w[1] + 0.1  # noqa: E731
        for o, ex, ln, n, sk in (((V(b, d, 0), -X, b - a, Y, hole), (V(a, d, 0), -Y, d - c, -X, None)) if back else ((V(a, c, 0), X, b - a, -Y, hole),) + (((V(a, d, 0), -Y, d - c, -X, None),) if i == 0 else ((V(b, c, 0), Y, d - c, X, None),) if i == 2 else ())):
            K.soil_face(B, p, o, ex, ln, n, BZ, zt, RND, sk)
        xm, ym = (a + b) / 2, (c + d) / 2
        if back:
            scr(p, V(a, ym - 0.8, 1.7), -X, True)
            scr(p, V(a, ym + 0.8, 1.7), -X, False, 0.3)
            scr(p, V(a + 0.35, d, 1.7), Y, False, 0.4)
        else:
            scr(p, V(b - 0.27 if i != 2 else a + 0.27, c, 1.7), -Y, i == 1)
            if i != 1:
                sx = -1 if i == 0 else 1
                scr(p, V(a if i == 0 else b, ym - 0.9, 1.7), X * sx, True)
                scr(p, V(a if i == 0 else b, ym + 0.9, 1.7), X * sx, False, 0.3)
        anchor(p, V(xm, ym + 0.2, zt), Z)
        anchor(host_at(BASE, xm - 0.4, ym), V(xm - 0.4, ym, BZ), Z)


def flat_shape(sh, pts, z):
    """A flat patch on the ground: grass, sand."""
    f = sh.bm.faces.new([sh.bm.verts.new(V(x, y, z)) for x, y in pts])
    f.normal_update()
    if f.normal.z < 0:
        f.normal_flip()
    return sh


def patch(host, m, cx, cy, rx, ry, z=GZ + 0.004, n=28, wob=0.07, clipped=None):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        w = 1 + wob * math.sin(a * 3 + cx) + wob * 0.6 * math.sin(a * 5 + cy * 2)
        x, y = cx + rx * w * math.cos(a), cy + ry * w * math.sin(a)
        if clipped:
            x, y = min(max(x, clipped[0]), clipped[1]), min(max(y, clipped[2]), clipped[3])
        pts.append((x, y))
    return decal(deco(host, m, flat_shape(Shape(), pts, z)))


def deck():
    for i in range(3):
        for s, y0, y1 in ((-1, Y0, CY), (1, CY, Y1)):
            a, b = seam(AXS[i], AXS[i + 1], i, 3)
            c, d = (y0, y1 - G) if s < 0 else (y0 + G, y1)
            p = part('square' if s < 0 else 'churchyard', 'paving' if s < 0 else 'grass', bx(a, b, c, d, AZ0, GZ, step=0.45), bev=0.02)
            DECK[AXS[i], AXS[i + 1], y0, y1] = p
            xm, zm = (a + b) / 2, (AZ0 + GZ) / 2
            scr(p, V(xm - 0.8, s * Y1, zm), Y * s, True)
            scr(p, V(xm + 0.8, s * Y1, zm), Y * s, False, 0.3)
            if i != 1:
                sx = -1 if i == 0 else 1
                scr(p, V(X0 if i == 0 else X1, s * 1.2, zm), X * sx, True)
                scr(p, V(X0 if i == 0 else X1, s * 2.6, zm), X * sx, False, 0.45)
            if s < 0:
                jt = Shape()
                K.joints(jt, a, b, c, d, GZ, 0.3, 0.15, 0.004, True)
                decal(deco(p, 'paving_b', jt))
            e = Shape()     # the edge: a course of stone in front, soil under the grass behind
            for o, ex, ln in (((V(a, s * Y1, 0), X, b - a),) if i == 1 else ((V(a, s * Y1, 0), X, b - a), (V(X0 if i == 0 else X1, c, 0), Y, d - c))):
                n = V(0, s, 0) if ex is X else V(-1 if i == 0 else 1, 0, 0)
                fr = facing(o + ex * ln / 2, n)
                sb(e, -ln / 2, ln / 2, AZ0 + 0.015, AZ0 + (0.07 if s < 0 else 0.17), -0.004, 0.005, 0, fr)
            decal(deco(p, 'paving_b' if s < 0 else 'soil', e))


# ===================================================================== walls =====================================================================
def wall(name, m, along, a0, a1, c0, c1, z0, z1, ops, out, mc=0.0, frame='door', bands=(), trim='stone', quoins=()):
    """A wall with openings: to the screws a plain slab. along: 'x' or 'y'; it runs from a0 to a1 and lies between c0 and c1. ops: (middle, half
    width, sill, spring, kind); kind: 'open', or 'glass' for a church window with coloured panes in its arch; out: the side of the street, -1 or 1."""
    P = (lambda u, c, z: V(u, c, z)) if along == 'x' else (lambda u, c, z: V(c, u, z))
    off = P(0, c1 - c0, 0)
    f = Fine()
    f.px.box(P(a0, c0, z0), P(a1, c1, z1), 0)
    ops = sorted(ops)
    edges = [a0] + [e for u, h, *_ in ops for e in (u - h, u + h)] + [a1]
    f.look(lambda q: [q.box(P(a, c0, z0), P(b, c1, z1), 0) for a, b in zip(edges[::2], edges[1::2]) if b - a > 0.004])
    fr, st, gl, col = Shape(), Shape(), Shape(), [Shape(), Shape(), Shape()]
    co, cm = (c0 if out < 0 else c1), (c0 + c1) / 2
    for u, h, sill, spring, kind in ops:
        if sill > z0 + 0.01:
            f.look(lambda q: q.box(P(u - h, c0, z0), P(u + h, c1, sill), 0))  # noqa: B023
            st.box(*box2(P(u - h - 0.05, co - out * 0.02, sill - 0.05), P(u + h + 0.05, co + out * 0.035, sill)), 0)
        rise = [V(u + h * math.cos(math.pi * k / 10), 0, spring + h * math.sin(math.pi * k / 10)) for k in range(11)]
        pts = [P(u + h, c0, z1)] + [P(p.x, c0, p.z) for p in rise] + [P(u - h, c0, z1)]
        f.look(lambda q: q.prism(pts, off))  # noqa: B023
        w = 0.05
        for k in range(10):
            p, q_ = (V(math.cos(math.pi * j / 10), 0, math.sin(math.pi * j / 10)) for j in (k, k + 1))
            st.prism([P(u + p.x * h, co, spring + p.z * h), P(u + q_.x * h, co, spring + q_.z * h), P(u + q_.x * (h + w), co, spring + q_.z * (h + w)), P(u + p.x * (h + w), co, spring + p.z * (h + w))], P(0, out * 0.02, 0))
        for s in (-1, 1):
            st.box(*box2(P(u + s * h, co, max(sill, z0 + 0.004)), P(u + s * (h + w), co + out * 0.02, spring)), 0)
        if kind != 'glass':
            continue
        for a in (u - h + 0.012, u, u + h - 0.012):
            fr.box(*box2(P(a - 0.012, cm - 0.02, sill), P(a + 0.012, cm + 0.02, spring + (h * 0.98 if abs(a - u) < 0.01 else 0))), 0)
        for z in (sill + 0.012, spring, sill + (spring - sill) * 0.5):
            fr.box(*box2(P(u - h, cm - 0.02, z - 0.012), P(u + h, cm + 0.02, z + 0.012)), 0)
        gl.box(*box2(P(u - h, cm - 0.005, sill), P(u + h, cm + 0.005, spring)), 0)
        for k in range(5):
            p, q_ = (V(math.cos(math.pi * j / 5), 0, math.sin(math.pi * j / 5)) for j in (k, k + 1))
            e = V(math.cos(math.pi * (k + 0.5) / 5), 0, math.sin(math.pi * (k + 0.5) / 5)) * 0.014
            col[k % 3].prism([P(u + e.x + t.x, cm - 0.008, spring + e.z + t.z) for t in (V(0, 0, 0), p * (h - 0.02), q_ * (h - 0.02))], P(0, 0.016, 0))
    for z in bands:
        for a, b in zip(edges[::2], edges[1::2]):
            if b - a > 0.06:
                st.box(*box2(P(a + 0.001, co, z - 0.025), P(b - 0.001, co + out * 0.012, z + 0.025)), 0)
    for e, s in quoins:         # cornerstones at an end of the wall
        n = max(2, round((z1 - z0) / 0.14))
        for k in range(n):
            st.box(*box2(P(e, co, z0 + (z1 - z0) * k / n + 0.008), P(e + s * (0.2 if k % 2 else 0.13), co + out * 0.014, z0 + (z1 - z0) * (k + 1) / n - 0.008)), 0)
    p = part(name, m, f, mc)
    if st.bm.faces:
        deco(p, trim, st)
    if fr.bm.faces:
        deco(p, frame, fr)
        deco(p, 'glass', gl)
        for c, q in zip(('g_red', 'g_yel', 'g_blue'), col):
            deco(p, c, q)
    return p


# ===================================================================== the church =====================================================================
FLOOR, LOFT = {}, []
TX0, TX1, TY0, TY1 = TX - TR, TX + TR, TY - TR, TY + TR


def bricks(host, along, a0, a1, c, z0, z1, out, skip, m='brick_b', share=0.28):
    """Some bricks of another shade, standing a hair proud."""
    P = (lambda u, z: (V(u, c, z), V(0, out, 0))) if along == 'x' else (lambda u, z: (V(c, u, z), V(out, 0, 0)))
    mid, hw = (a0 + a1) / 2, (a1 - a0) / 2 - 0.02
    a, b = Shape(), Shape()
    K.slates([a, b], lambda u, z: P(mid + u, z), lambda z: hw, z0, z1, 0.17, 0.075, 0.012, 0.006, (share, 1 - share), RND, skip=lambda u0, u1, v0, v1: any(abs(mid + (u0 + u1) / 2 - u) < h + 0.13 and s - 0.08 < (v0 + v1) / 2 < t + h + 0.12 for u, h, s, t, _ in skip))
    b.bm.free()
    decal(deco(host, m, a))


def tower():
    t = 0.13
    levels = ((GZ + GAP, Z1 - FT - GAP), (Z1 + GAP, Z2 - FT - GAP))
    for lv, (z0, z1) in enumerate(levels):
        nm = ('low', 'high')[lv]
        front = [(TX, 0.4, z0, 3.02, 'open')] if not lv else [(TX, 0.44, z0 + 0.27, 4.3, 'open')]
        side = [(TY, 0.26, 2.85, 3.12, 'open')] if not lv else [(TY, 0.34, z0 + 0.3, 4.34, 'open')]
        p = wall(f'tower_front_{nm}', 'brick', 'x', TX0, TX1, TY0, TY0 + t, z0, z1, front, -1, bands=(z0 + 0.1,), quoins=((TX0, 1), (TX1, -1)))
        bricks(p, 'x', TX0 + 0.2, TX1 - 0.2, TY0, z0 + 0.15, z1, -1, front)
        for u, mc in ((-0.62, 0.0), (0.62, 0.25)):
            scr(p, V(TX + u, TY0, z0 + 0.62), -Y, not mc, mc)
        p = wall(f'tower_back_{nm}', 'brick', 'x', TX0, TX1, TY1 - t, TY1, z0, z1, [(TX, 0.24, z0 + 0.36, z0 + 0.66, 'glass')], 1, bands=(z0 + 0.1,), quoins=((TX0, 1), (TX1, -1)))
        bricks(p, 'x', TX0 + 0.2, TX1 - 0.2, TY1, z0 + 0.15, z1, 1, [(TX, 0.24, z0 + 0.36, z0 + 0.66, 0)])
        for u, v, mc in ((0.52, 0.5, 0.0), (-0.52, 0.86, 0.4)):
            scr(p, V(TX + u, TY1, z0 + v), Y, not mc, mc)
        c, d = TY0 + t + G, TY1 - t - G
        p = wall(f'tower_side_{nm}', 'brick', 'y', c, d, TX0, TX0 + t, z0, z1, side, -1, bands=(z0 + 0.1,))
        bricks(p, 'y', c, d, TX0, z0 + 0.15, z1, -1, side)
        for v, mc in ((0.28, 0.0), (0.92, 0.45)):
            scr(p, V(TX0, TY - 0.5, z0 + v), -X, not mc, mc)
        p = wall(f'tower_inner_{nm}', 'brick', 'y', c, d, TX1 - t, TX1, z0, z1, [], 1, bands=(z0 + 0.1,))
        if lv:
            bricks(p, 'y', c, d, TX1, z0 + 0.15, z1, 1, [])
        for v, mc in ((-0.3, 0.0), (0.3, 0.35)):
            anchor(p, V(TX1 - 0.122, TY + v, z1), Z, mc)
    for k, z in ((1, Z1), (2, Z2), (3, Z3)):
        e = 0.1
        p = FLOOR[k] = part('tower_floor', 'stone', bx(TX0 - e, TX1 + e, TY0 - e, TY1 + e, z - FT, z, step=0.3), bev=0.015)
        scr(p, V(TX0 - e, TY + 0.5, z - FT / 2), -X, True)
        scr(p, V(TX - 0.4, TY0 - e, z - FT / 2), -Y, False, 0.2)
        scr(p, V(TX + 0.08, TY1 + e, z - FT / 2), Y, False, 0.5)
        q = Shape()
        sb(q, TX0 - e - 0.03, TX1 + e + 0.03, TY0 - e - 0.03, TY1 + e + 0.03, z - 0.05, z - 0.015, 0.008)
        deco(p, 'stone', q)
        if k < 3:
            jt = Shape()
            K.joints(jt, TX0 + t, TX1 - t, TY0 + t, TY1 - t, z, 0.5, 0.11, 0.003, True)
            decal(deco(p, 'wood_b', flat_shape(Shape(), [(TX0 + t, TY0 + t), (TX1 - t, TY0 + t), (TX1 - t, TY1 - t), (TX0 + t, TY1 - t)], z + 0.0015)))
            decal(deco(p, 'wood', jt))
    # the belfry: open all round
    z0, z1 = Z2 + GAP, Z3 - FT - GAP
    f = Fine()
    w = 0.25
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.box(V(*(min(a, b) for a, b in ((TX + sx * TR, TX + sx * (TR - w)), (TY + sy * TR, TY + sy * (TR - w)))), z0), V(*(max(a, b) for a, b in ((TX + sx * TR, TX + sx * (TR - w)), (TY + sy * TR, TY + sy * (TR - w)))), z1), 0, step=0.3)
    h = TR - w
    for ax in range(4):
        fr = at_(V(TX, TY, 0), 90 * ax)
        f.box(V(-h - 0.02, -TR + 0.01, z1 - 0.15), V(h + 0.02, -TR + w - 0.03, z1 - 0.004), 0, fr)
        f.box(V(-h - 0.02, -TR + 0.01, z0 + 0.003), V(h + 0.02, -TR + 0.12, z0 + 0.12), 0, fr)
        rise = [V(h * math.cos(math.pi * k / 10), -TR + 0.02, z1 - 0.15 - h * 0.62 + h * 0.62 * math.sin(math.pi * k / 10)) for k in range(11)]
        for part_ in (rise[:6] + [V(0, -TR + 0.02, z1 - 0.14), V(h + 0.01, -TR + 0.02, z1 - 0.14)], rise[5:] + [V(-h - 0.01, -TR + 0.02, z1 - 0.14), V(0, -TR + 0.02, z1 - 0.14)]):
            f.look(lambda q: q.prism([fr @ v for v in part_], fr.to_3x3() @ V(0, 0.12, 0)))  # noqa: B023
    p = part('belfry', 'brick', f)
    st = Shape()
    for ax in range(4):
        fr = at_(V(TX, TY, 0), 90 * ax)
        sb(st, -h - 0.03, h + 0.03, -TR - 0.03, -TR + 0.14, z0 + 0.12, z0 + 0.16, 0.006, fr)
        for s in (-1, 1):
            sb(st, *sorted((s * h, s * TR + s * 0.012)), -TR - 0.012, -TR + 0.05, z1 - 0.5, z1 - 0.45, 0, fr)
    deco(p, 'stone', st)
    scr(p, V(TX + TR - 0.125, TY0, z0 + 0.4), -Y, False, 0.3)
    scr(p, V(TX0, TY0 + 0.125, z0 + 0.36), -X, True)
    anchor(p, V(TX1 - 0.14, TY1 - 0.14, z1), Z)
    # the spire
    z = Z3 + GAP
    f = Fine()
    r8 = lambda r, zz, k: V(TX + r * math.cos(math.pi * (k + 0.5) / 4), TY + r * math.sin(math.pi * (k + 0.5) / 4), zz)  # noqa: E731

    def octagon(q, rows):
        K.loft(q, [[r8(r / math.cos(math.pi / 8), zz, k) for k in range(8)] for r, zz in rows], False)
    rows = [(0.84, z), (0.85, z + 0.05), (0.62, z + 0.22), (0.5, z + 0.45)]
    octagon(f, rows)
    octagon(f.px, rows)
    p = part('spire_foot', 'spire', f)
    zt = z + 0.45
    scr(p, V(TX - 0.73, TY, z + 0.14), V(-0.6, 0, 0.8), True)
    scr(p, V(TX, TY - 0.73, z + 0.14), V(0, -0.6, 0.8), False, 0.35)
    anchor(p, V(TX, TY, zt), Z)
    seams = Shape()
    for k in range(8):
        for (r1, z1_), (r2, z2_) in zip(rows[1:], rows[2:]):
            K.bar(seams, r8(r1 / math.cos(math.pi / 8), z1_, k), r8(r2 / math.cos(math.pi / 8), z2_, k), 0.03)
    deco(p, 'spire', seams)
    f = Fine()
    top = 7.72
    rows = [(0.47, zt + GAP), (0.48, zt + 0.05), (0.4, zt + 0.12), (0.035, top)]
    octagon(f, rows)
    octagon(f.px, rows)
    p = part('spire', 'spire', f)
    sl = Shape()
    for k in range(8):
        K.bar(sl, r8(0.4 / math.cos(math.pi / 8), zt + 0.12, k), r8(0.037, top, k), 0.024)
        for j in range(1, 6):
            u = j / 6 + (0.06 if k % 2 else 0)
            rr, zz = 0.4 + (0.035 - 0.4) * u, zt + 0.12 + (top - zt - 0.12) * u
            K.bar(sl, r8(rr / math.cos(math.pi / 8), zz, k), r8(rr / math.cos(math.pi / 8), zz, k + 1), 0.012)
    deco(p, 'spire', sl)
    n = V(-1, 0, 0.27).normalized()
    scr(p, V(TX - 0.34, TY, zt + 0.35), n, True)
    scr(p, V(TX, TY + 0.36, zt + 0.27), V(0, 1, 0.27), False, 0.3)
    return top


def nave():
    t = 0.13
    z0, z1 = GZ + GAP, NZ - GAP
    wins = ((-0.92, 0.42), (1.78, 3.02))
    for i, (a, b) in enumerate(((NX0 + 0.004, NM - G), (NM + G, NX1))):
        ops = [(u, 0.3, 2.95, 3.38, 'glass') for u in wins[i]]
        for s, nm, c in ((-1, 'front', NY0), (1, 'back', NY1 - t)):
            p = wall(f'nave_{nm}', 'wall', 'x', a, b, c, c + t, z0, z1, ops, s, bands=(z0 + 0.12, z1 - 0.06), quoins=((b, -1),) if i else ())
            co = c if s < 0 else c + t
            q = Shape()
            sb(q, a, b, *sorted((co - s * 0.01, co + s * 0.022)), z0, z0 + 0.1)
            for u in ((wins[i][0] + wins[i][1]) / 2,):      # a buttress between the windows
                q.box(V(u - 0.09, min(co, co + s * 0.16), z0), V(u + 0.09, max(co, co + s * 0.16), 3.2), 0.01)
                q.prism([V(u - 0.09, co, 3.195), V(u - 0.09, co + s * 0.16, 3.195), V(u - 0.09, co, 3.5)], V(0.18, 0, 0))
            deco(p, 'stone', q)
            for k, x in enumerate((a + 0.17, b - (0.17 if not i else 0.3))):
                scr(p, V(x, co, 3.3 if k == 0 else 2.72), Y * s, not k, 0.3 * k)
            anchor(p, V((a + b) / 2, c + t / 2, z1), Z, 0.2)
    c, d = NY0 + t + G, NY1 - t - G
    ym = (NY0 + NY1) / 2
    p = wall('church_door', 'wall', 'y', c, d, NX1 - t, NX1, z0, z1, [(ym, 0.5, z0, 3.22, 'open')], 1, bands=(z1 - 0.06,))
    for v, mc in ((-0.7, 0.0), (0.7, 0.3)):
        scr(p, V(NX1, ym + v, 3.3), X, not mc, mc)
    dr, hg = Shape(), Shape()
    for s in (-1, 1):       # the doors stand wide open
        fr = at_(V(NX1 + 0.02, ym + s * 0.55, z0), -8 * s)
        dr.prism([fr @ V(0, 0, 0.01), fr @ V(0.46, 0, 0.01), fr @ V(0.46, 0, 0.78), fr @ V(0.36, 0, 0.98), fr @ V(0.2, 0, 1.14), fr @ V(0, 0, 1.24)], V(0, s * 0.045, 0))
        for zz in (0.25, 0.75):
            hg.box(V(0.0, -0.05, zz), V(0.34, 0.05, zz + 0.035), 0, fr)
    deco(p, 'door', dr)
    deco(p, 'dark', hg)
    # the floor under the roof
    e = 0.1
    for i, (a, b) in enumerate(((NX0 + 0.004, NM - G), (NM + G, NX1 + e))):
        p = part('loft', 'wood', bx(a, b, NY0 - e, NY1 + e, NZ, NF, step=0.4), bev=0.01)
        LOFT.append(p)
        q = Shape()
        for s, y in ((-1, NY0 - e), (1, NY1 + e)):
            sb(q, a, b, *sorted((y - s * 0.01, y + s * 0.02)), NF - 0.05, NF - 0.01, 0.004)
            for k in range(round((b - a) / 0.16)):
                sb(q, a + 0.05 + k * 0.16, a + 0.12 + k * 0.16, *sorted((y - s * 0.01, y + s * 0.014)), NZ + 0.012, NZ + 0.07)
        deco(p, 'stone', q)
        jt = Shape()
        K.joints(jt, a, b, NY0, NY1, NF, 0.7, 0.13, 0.003, True)
        decal(deco(p, 'wood_b', jt))
    # the roof
    y0, zr = NY0 - 0.07, NF + GAP
    th = math.atan2(1.08, ym - y0)
    L = (ym - y0) / math.cos(th)
    for i, (a, b) in enumerate(((NX0 + 0.012, NM - G), (NM + G, NX1 + 0.13))):
        for s in (-1, 1):
            o = V((a + b) / 2, ym + s * (ym - y0), zr)
            up = V(0, -s * math.cos(th), math.sin(th))
            n = V(0, s * math.sin(th), math.cos(th))
            fr = K.frame(o, up.cross(n), up, n)
            hw = (b - a) / 2
            f = Fine()
            f.box(V(-hw, -0.0, 0.0), V(hw, L, 0.1), 0, fr, step=0.4)
            p = part('roof', 'slate', f)
            o1, o2 = Shape(), Shape()
            K.slates([o1, o2], lambda u, v: (fr @ V(u, v, 0.1), n), lambda v: hw - 0.004, 0.0, L - 0.02, 0.23, 0.145, 0.013, 0.012, (0.7, 0.3), RND, lean=0.012)  # noqa: B023
            deco(p, 'slate', o1)
            deco(p, 'slate_b', o2)
            for u, v, mc in ((-0.75, 0.5, 0.0), (0.75, 0.95, 0.2)):
                scr(p, fr @ V(u, v, 0.118), n, not mc, mc)
            if s < 0:       # the ridge
                q = Shape()
                sb(q, a, b, ym - 0.075, ym + 0.075, zr + 1.08 + 0.09, zr + 1.08 + 0.15, 0.02)
                deco(p, 'stone', q)
    x = NX1
    f = Fine()
    tri = [V(x - t, NY0 + 0.03, zr), V(x - t, NY1 - 0.03, zr), V(x - t, ym, zr + 0.95)]
    f.prism(tri, V(t, 0, 0))
    p = part('gable', 'wall', f)
    scr(p, V(x, ym - 0.42, zr + 0.22), X, True)
    scr(p, V(x, ym + 0.42, zr + 0.22), X, False, 0.5)
    deco(p, 'dark', Shape().cyl(V(x, ym, zr + 0.42), 0.19, 0.012, axis=X, seg=22))
    q = Shape()
    K.torus(q, V(x + 0.005, ym, zr + 0.42), 0.2, 0.028, axis=X, seg=24, ring=6)
    deco(p, 'stone', q)


# ===================================================================== the balloon =====================================================================
LEAN = tilt(BC, -14) @ tilt(BC, -4, 'Y')    # it leans on the spire, and the wind pulls its basket forward
PROFILE = K.Curve([(-2.2, 0.42), (-1.85, 0.8), (-1.4, 1.27), (-0.8, 1.7), (-0.3, 1.88), (0.0, 1.9), (0.45, 1.85), (0.95, 1.63), (1.35, 1.3), (1.62, 0.95), (1.8, 0.55)])
SPIRE_AT = 165


def env(a, v, d=0.0):
    """The envelope: a in degrees round its axis, v the height from its middle, d outwards. Every gore bulges between its seams."""
    w = 0.028 * abs(math.sin(math.radians(a) * 8)) ** 0.7
    r = PROFILE(v)
    r = (r[0] if hasattr(r, '__len__') else r) * (1 + w)
    e = 0.02
    r0, r1 = PROFILE(max(-2.2, v - e)), PROFILE(min(1.8, v + e))
    r0, r1 = (q[0] if hasattr(q, '__len__') else q for q in (r0, r1))
    n = V(2 * e, 0, r0 - r1).normalized()
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return LEAN @ (BC + V((r + n.x * d) * c, (r + n.x * d) * s, v + n.z * d))


def env_n(a, v):
    p, q = env(a, v), env(a, v, 0.05)
    return (q - p).normalized()


def balloon():
    th = 0.05
    sect = [(k * 45 + 22.5 - 45, k * 45 + 67.5 - 45) for k in range(8)]
    for k, (a0, a1) in enumerate(sect):
        am = (a0 + a1) / 2
        m = ('bal', 'bal_b')[k % 2]
        sp = a0 < SPIRE_AT < a1
        for lo, hi, nm in ((-2.18, -0.035, 'lower'), (-0.025, 1.62, 'upper')):
            f = Fine()
            K.shell(f, lambda a, v: env(a, v), lambda a, v: env(a, v, -th), (a0 + 0.18, a1 - 0.18), (lo, hi), (12, 9), (4, 6))
            p = part(f'envelope_{nm}', m, f)
            up = nm == 'upper'
            anchor(p, env(am + (0 if up else 17), 0.1 if up else -0.1), env_n(am + (0 if up else 17), 0.1 if up else -0.1))
            v = 0.62 if up else -0.5
            if sp and not up:
                v = -0.45
            u = am + (14 if sp and up else -7)
            v = 0.95 if sp and up else v
            scr(p, env(u, v), env_n(u, v), True)
            if up and not sp:
                scr(p, env(am + 7, 1.2), env_n(am + 7, 1.2), False, 0.35 + 0.1 * (k % 3))
        # the band over the middle
        f = Fine()
        K.shell(f, lambda a, v: env(a, v, 0.19), lambda a, v: env(a, v, 0.006), (a0 + 0.2, a1 - 0.2), (-0.27, 0.27), (12, 3), (4, 1))
        p = part('band', 'band', f)
        scr(p, env(am - 15.5, 0, 0.19), env_n(am, 0), True)
        q = Shape()
        for v in (-0.225, 0.225):
            K.shell(q, lambda a, w: env(a, w, 0.205), lambda a, w: env(a, w, 0.18), (a0 + 0.2, a1 - 0.2), (v - 0.02, v + 0.02), (12, 1))
        deco(p, 'band_t', q)
    f = Fine()
    K.turned(f, [(0.62, 1.63), (0.98, 1.625), (0.98, 1.66), (0.7, 1.83), (0.35, 1.93), (0.01, 1.96)], BC, seg=32, coarse=16)
    for sh in (f, f.px):
        K.place(sh, LEAN)
    p = part('crown', 'bal', f)
    q = Shape()
    K.torus(q, BC + Z * 1.93, 0.16, 0.035, seg=20)
    q.blob(BC + Z * 1.98, (0.08, 0.08, 0.07))
    K.place(q, LEAN)
    deco(p, 'band_t', q)
    scr(p, LEAN @ (BC + V(-0.42, -0.2, 1.90)), LEAN.to_3x3() @ V(-0.25, -0.12, 1), True)
    scr(p, LEAN @ (BC + V(0.42, 0.2, 1.90)), LEAN.to_3x3() @ V(0.25, 0.12, 1), False, 0.3)


def basket():
    x, y, z = BK
    hx, hy, h, t = 0.46, 0.34, 0.46, 0.05
    f = Fine()
    f.box(V(x - hx, y - hy, z), V(x + hx, y + hy, z + 0.07), 0.01, step=0.2)
    for a, b, c, d in ((x - hx, x + hx, y - hy, y - hy + t), (x - hx, x + hx, y + hy - t, y + hy), (x - hx, x - hx + t, y - hy + t + 0.002, y + hy - t - 0.002), (x + hx - t, x + hx, y - hy + t + 0.002, y + hy - t - 0.002)):
        f.px.box(V(a, c, z + 0.064), V(b, d, z + h), 0)
        n = round((b - a + d - c) / 0.1)
        along = b - a > d - c
        for r in range(6):
            for k in range(n):
                u0, u1 = k / n, (k + 1) / n
                o = 0.008 if (r + k) % 2 else -0.004
                zz = z + 0.07 + r * (h - 0.07) / 6
                if along:
                    f.look(lambda q: q.box(V(a + (b - a) * u0, c - o, zz), V(a + (b - a) * u1, d + o, zz + (h - 0.07) / 6 - 0.004), 0))  # noqa: B023
                else:
                    f.look(lambda q: q.box(V(a - o, c + (d - c) * u0, zz), V(b + o, c + (d - c) * u1, zz + (h - 0.07) / 6 - 0.004), 0))  # noqa: B023
    p = part('basket', 'wicker', f)
    q = Shape()
    K.looped(q, [[V(x + sx * (hx - 0.02 + 0.035 * math.cos(w)), y + sy * (hy - 0.02 + 0.035 * math.cos(w)), z + h + 0.035 * math.sin(w)) for w in [math.pi * j / 3 for j in range(6)]] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    deco(p, 'leather', q)
    scr(p, V(x - 0.2, y - hy - 0.008, z + 0.25), -Y, True)
    scr(p, V(x + hx + 0.008, y, z + 0.25), X, False, 0.2)
    return p



def rigging():
    """The ring between the envelope and the basket, the burner that ran dry, and the hose from the mayor's horn."""
    c = LEAN @ (BC + V(0, 0, -2.42))
    ax = (LEAN.to_3x3() @ Z).normalized()
    fr = K.frame_at(c, ax)
    fr = Matrix.Translation(c) @ fr.to_3x3().to_4x4()
    f = Fine()
    f.px.cyl(c, 0.42, 0.13, axis=ax, seg=12)
    f.look(lambda q: K.torus(q, c, 0.38, 0.032, axis=ax, seg=28, ring=7))
    p = part('ring', 'leather', f)
    m = X - ax * ax.x           # to the right: a screw at the back would look down at the roof, and wait for it for ever
    scr(p, c + m.normalized() * 0.42, m, True)
    rp, st = Shape(), Shape()
    for k in range(8):
        a = 45 * k + 22.5
        q = env(a, -2.12, 0.01)
        w = c + (q - LEAN @ (BC + V(0, 0, -2.12))).normalized() * 0.38
        K.bar(rp, w, q, 0.016)
        K.bar(rp, w, env(a, -1.7, 0.012), 0.012)
    x, y, z = BK
    for sx in (-1, 1):
        for sy in (-1, 1):
            t = c + (V(sx * 0.27, sy * 0.27, 0) - ax * V(sx * 0.27, sy * 0.27, 0).dot(ax))
            K.bar(rp, V(x + sx * 0.44, y + sy * 0.32, z + 0.46), t, 0.02)
    deco(p, 'rope', rp)
    for s in (-1, 1):
        K.bar(st, c + V(s * 0.38, 0, 0), c, 0.03)
    st.cyl(c, 0.12, 0.16, axis=ax, seg=14).cyl(c + ax * 0.12, 0.07, 0.12, axis=ax, seg=12, r2=0.1)
    deco(p, 'steel', st)
    # the hose: from the horn at the speaker's stand, past the basket and into the mouth of the balloon
    hz = Shape()
    pts, rs = K.flowing([HORN + V(0.0, 0.33, 0.1), HORN + V(0.02, 0.55, 0.3), HORN + V(-0.05, 0.6, 1.0), V(0.42, 0.16, 4.6), V(0.3, 0.2, 5.15), c + V(0.17, -0.02, 0.24), LEAN @ (BC + V(0.05, 0, -2.0))], 0.07, 7)
    pipe(hz, pts, 0.07, 10)
    deco(p, 'c_teal', hz)
    rg = Shape()
    for i in range(2, len(pts) - 1, 3):
        K.torus(rg, pts[i], 0.072, 0.012, axis=pts[i + 1] - pts[i - 1], seg=10, ring=4)
    deco(p, 'c_cream', rg)


def lettering():
    """LEEUWERIK on the band, a skylark on the front, and plasters round the hole."""
    word = 'LEEUWERIK'
    bands = [o for o in bpy.context.scene.objects if o.parent is None and o.name.startswith('band')]
    mid = {o.name: sum((o.matrix_world @ v.co for v in o.data.vertices), V(0, 0, 0)) / len(o.data.vertices) for o in bands}
    for start in (-137, 43):
        for i, ch in enumerate(word):
            a = start + i * 11.6
            if abs((a + 22.5) % 45) < 1.2 or abs((a + 22.5) % 45) > 43.8:
                a += 1.5
            o, n = env(a, 0, 0.19), env_n(a, 0)
            up = (env(a, 0.1) - env(a, -0.1)).normalized()
            h = min(bands, key=lambda b: (mid[b.name] - o).length)
            decal(deco(h, 'band_t', K.letters(Shape(), ch, K.frame(o - n * 0.004, up.cross(n), up, n), 0.22, 0.022, 0.006, curve=2)))


def plasters():
    """First aid, where the spire went in."""
    for k, spots in ((5, ((172, -0.62, 0.9), (172, -0.62, -0.9), (190, -0.95, 0.4))), (4, ((147, -0.75, 0.7), (147, -0.75, -0.8)))):
        q, dots = Shape(), Shape()
        for a, v, lean in spots:
            o, n = env(a, v), env_n(a, v)
            up = (env(a, v + 0.1) - env(a, v - 0.1)).normalized()
            fr = K.frame(o + n * 0.03, up.cross(n), up, n) @ Matrix.Rotation(lean, 4, 'Z')
            q.box(V(-0.26, -0.075, -0.03), V(0.26, 0.075, 0.012), 0.02, fr)
            dots.box(V(-0.075, -0.065, 0.0), V(0.075, 0.065, 0.02), 0, fr)
        deco(named(f'envelope_lower{k}'), 'snail', q)
        deco(named(f'envelope_lower{k}'), 'c_cream', dots)


def bubble(name, words, c, w, h, depth=0.16, m='paint', tail=-1, txt=0.1, ang=0.0, big=None):
    """A speech balloon, floating where it was blown."""
    fr = at_(c, ang)
    f = Fine()
    f.px.box(V(-w / 2, -max(depth, 0.33) / 2, 0), V(w / 2, max(depth, 0.33) / 2, h), 0, fr)
    n = 28
    pts = []
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        cs, sn = math.cos(a), math.sin(a)
        pts.append(V(math.copysign(abs(cs) ** 0.55, cs) * w / 2, 0, h / 2 + math.copysign(abs(sn) ** 0.55, sn) * h / 2))
    f.look(lambda q: K.into(q, lambda t: t.prism([v - Y * depth / 2 for v in pts], Y * depth, 0.02), fr))
    f.look(lambda q: K.into(q, lambda t: t.prism([V(tail * w * 0.12, -depth * 0.3, 0.06), V(tail * w * 0.34, -depth * 0.3, 0.06), V(tail * w * 0.42, -depth * 0.3, -0.14)], Y * depth * 0.6), fr))
    p = part(name, m, f)
    for i, line in enumerate(words):
        for s in (-1, 1):
            zz = h / 2 + (len(words) - 1) * txt * 0.75 - i * txt * 1.5
            text(p, 'black', line, fr @ facing(V(0, s * (depth / 2 - 0.004), zz), V(0, s, 0)), None, txt, 0.012, 0.004, 1.05, fit=w * 0.84)
    return p, fr


def hot_air():
    """What is in the balloon: everything the mayor has said since half past ten. And why it is stuck."""
    for nm, words, d, w, h, t, ang in (('bla', ('BLA',), V(-0.62, -0.75, 0.55), 0.6, 0.36, 0.15, 12), ('blabla', ('BLA BLA', 'BLA'), V(0.5, -0.35, 0.95), 0.72, 0.42, 0.12, -10), ('last_thing', ('NOG ÉÉN', 'DING'), V(0.35, -1.0, 0.1), 0.76, 0.42, 0.12, 0),
                                       ('in_short', ('KORTOM', '...'), V(0.95, 0.15, 0.1), 0.6, 0.38, 0.11, -30), ('finally', ('TOT SLOT', '(DEEL 7)'), V(0.1, -0.1, -0.6), 0.74, 0.42, 0.11, 6), ('and_so_on', ('ENZOVOORT',), V(-0.1, 0.55, 0.9), 0.8, 0.32, 0.1, 170)):
        p, fr = bubble(nm, words, BC + d, w, h, txt=t, ang=ang, tail=1 if d.x > 0 else -1)
        scr(p, fr @ V(0, 0, h), Z, True)
    # the rooster stands on a word of its own
    c = BC + V(-0.98, -0.1, -0.42)
    p, fr = bubble('sweet_nothings', ('TOK',), c, 0.46, 0.3, 0.4, 'c_pink', 1, 0.14)
    scr(p, fr @ V(0, -0.2, 0.15), -Y, True)
    q, d = stand('rooster', 'leather', c.x, c.y, (0.17, 0.2), 0.6, lambda q: K.blend(q, [(V(0, 0.02, 0.2), (0.11, 0.16, 0.115)), (V(0, -0.12, 0.34), (0.06, 0.06, 0.12))], 0.03), p, c.z + 0.3, turn=-62, at=(0, -0.05, 0.6))
    d('red', lambda q: [q.blob(V(0, -0.17 + k * 0.045, 0.485 + 0.018 * (k == 1)), (0.014, 0.03, 0.04), seg=7, rings=5) for k in range(4)] and q.blob(V(0, -0.2, 0.34), (0.014, 0.022, 0.04), seg=7, rings=5))
    d('beak', lambda q: q.cyl(V(0, -0.2, 0.395), 0.022, 0.07, axis=-Y, r2=0.003, seg=7) and [q.cyl(V(e * 0.05, 0, 0.05), 0.012, 0.1, seg=6) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.052, -0.15, 0.41), (0.011,) * 3, seg=6, rings=4) for e in (-1, 1)])
    for k, m in enumerate(('c_green', 'c_teal', 'navy')):
        d(m, lambda q: [q.tube([V(e * 0.02, 0.13, 0.24), V(e * (0.03 + 0.02 * k), 0.24, 0.36 + 0.05 * k), V(e * (0.03 + 0.025 * k), 0.33 + 0.02 * k, 0.3 + 0.06 * k)], [0.03, 0.03, 0.008], seg=6) for e in (-1, 1)])  # noqa: B023
    bouquet(d, V(0.0, -0.24, 0.2))
    # and there it is: golden, silent, and turning her back on him with every gust
    top = SPIRE_TOP
    p, d = K.thing(B, 'weathercock', 'gold', V(TX, TY, top + GAP), (0.17, 0.17), 0.6, lambda q: q.prism([V(x, -0.012, z) for x, z in ((0.24, 0.36), (0.17, 0.33), (0.12, 0.2), (0.03, 0.14), (-0.08, 0.17), (-0.15, 0.28), (-0.26, 0.3), (-0.3, 0.42), (-0.24, 0.55), (-0.15, 0.46), (-0.08, 0.34), (0.04, 0.33), (0.1, 0.44), (0.12, 0.52), (0.17, 0.54), (0.19, 0.43))], V(0, 0.024, 0)).cyl(V(0, 0, 0.09), 0.012, 0.2, seg=8).blob(V(0, 0, 0.03), (0.045, 0.045, 0.04), seg=12, rings=8), None, 28, at=(0, 0, 0.545))
    d('gold', lambda q: [q.box(V(-0.17, -0.007, 0.075), V(0.17, 0.007, 0.089), 0), q.box(V(-0.007, -0.17, 0.075), V(0.007, 0.17, 0.089), 0)])
    d('red', lambda q: q.prism([V(0.11, -0.016, 0.52), V(0.12, -0.016, 0.6), V(0.145, -0.016, 0.55), V(0.165, -0.016, 0.6), V(0.18, -0.016, 0.53)], V(0, 0.032, 0)))


def bouquet(d, at, k=1.0, ms=('c_red', 'yellow', 'bloom')):
    at = Vector(at)
    d('leaf', lambda q: q.cyl(at + V(0, 0, 0.0), 0.012 * k, 0.12 * k, r2=0.05 * k, seg=8))
    for j, m in enumerate(ms):
        d(m, lambda q: [q.blob(at + V(0.045 * math.cos(a * 2.4 + j * 0.9), 0.045 * math.sin(a * 2.4 + j * 0.9), 0.075 + 0.014 * ((a + j) % 3)) * k, (0.024 * k,) * 3, seg=6, rings=4) for a in range(3)])  # noqa: B023


def crew(tub):
    """The first balloonists of 1783 were a sheep, a duck and a rooster. They still fly."""
    x, y, z = BK
    p, d = stand('sheep', 'wool', x - 0.24, y + 0.07, (0.165, 0.2), 0.72, lambda q: K.blend(q, [(V(0, 0.05, 0.26), (0.15, 0.17, 0.2)), (V(0, 0.0, 0.42), (0.13, 0.12, 0.12)), (V(0, -0.04, 0.6), (0.085, 0.075, 0.06))], 0.045), tub, z + 0.07, turn=-14, at=(0, -0.03, 0.72))
    d('mole', lambda q: K.blend(q, [(V(0, -0.11, 0.55), (0.062, 0.08, 0.075)), (V(0, -0.17, 0.51), (0.045, 0.045, 0.04))], 0.025) and [q.blob(V(e * 0.11, -0.05, 0.56), (0.05, 0.02, 0.022), seg=7, rings=5) for e in (-1, 1)] and [q.tube([V(e * 0.12, -0.04, 0.38), V(e * 0.16, -0.18, 0.44)], [0.035, 0.028], seg=7) for e in (-1, 1)])
    d('leather', lambda q: q.blob(V(0, -0.04, 0.65), (0.1, 0.1, 0.065), seg=14, rings=8) and [q.blob(V(e * 0.1, -0.02, 0.6), (0.025, 0.035, 0.06), seg=7, rings=5) for e in (-1, 1)])
    d('brass', lambda q: [K.torus(q, V(e * 0.045, -0.135, 0.665), 0.034, 0.01, axis=V(0, -1, 0.5), seg=12, ring=5) for e in (-1, 1)])
    d('glass_d', lambda q: [q.cyl(V(e * 0.045, -0.13, 0.665), 0.032, 0.012, axis=V(0, -1, 0.5), seg=10) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.035, -0.172, 0.575), (0.012,) * 3, seg=6, rings=4) for e in (-1, 1)])
    d('c_red', lambda q: K.torus(q, V(0, -0.02, 0.475), 0.105, 0.035, seg=14, ring=6) and q.tube([V(0.08, -0.12, 0.47), V(0.2, -0.05, 0.44), V(0.32, 0.03, 0.47)], [0.03, 0.035, 0.03], seg=6))
    p, d = K.thing(B, 'duck', 'paint', V(x + 0.25, y - 0.07, z + 0.07 + GAP), (0.165, 0.2), 0.66, lambda q: K.blend(q, [(V(0, 0.03, 0.33), (0.11, 0.14, 0.1)), (V(0, -0.06, 0.5), (0.065, 0.068, 0.07)), (V(0, 0.16, 0.4), (0.05, 0.05, 0.04))], 0.03).cyl(V(0, 0.02, 0.12), 0.1, 0.24, seg=12), None, 24, at=(0, -0.06, 0.66))
    d('beak', lambda q: q.blob(V(0, -0.14, 0.49), (0.045, 0.055, 0.02), seg=9, rings=5))
    d('black', lambda q: [q.blob(V(e * 0.038, -0.108, 0.525), (0.011,) * 3, seg=6, rings=4) for e in (-1, 1)] and q.cyl(V(0, -0.055, 0.57), 0.1, 0.014, seg=18).cyl(V(0, -0.055, 0.615), 0.062, 0.09, seg=16))
    d('brass', lambda q: q.cyl(V(0.075, -0.2, 0.5), 0.02, 0.18, axis=V(0.3, -1, -0.12), seg=10, r2=0.032))
    # out of the basket hang bags of sand and the anchor, which has caught something
    bg, rp, an = Shape(), Shape(), Shape()
    for u, v in ((-0.3, -0.42), (0.1, -0.42), (0.34, -0.42), (0.5, 0.18), (-0.5, -0.12)):
        K.bar(rp, V(x + u, y + v, z + 0.45), V(x + u, y + v, z + 0.26), 0.012)
        bg.blob(V(x + u, y + v, z + 0.16), (0.075, 0.07, 0.1), seg=10, rings=7).cyl(V(x + u, y + v, z + 0.265), 0.025, 0.05, seg=8, r2=0.045)
    a = V(MAYOR.x + 0.02, MAYOR.y + 0.03, 3.93)
    rp.tube(*K.flowing([V(x + 0.36, y - 0.36, z + 0.42), V(x + 0.45, y - 0.55, z - 0.1), a + V(0, 0.02, 0.24)], [0.013] * 3, 6), seg=5)
    an.cyl(a + V(0, 0, 0.12), 0.014, 0.24, seg=6)
    for k in range(3):
        w = 2 * math.pi * k / 3 + 0.4
        o = V(math.cos(w), math.sin(w), 0)
        an.tube([a, a + o * 0.09 - Z * 0.01, a + o * 0.14 + Z * 0.07], [0.014, 0.013, 0.004], seg=5)
    hat = Shape()
    g = Matrix.Translation(a + V(0.1, -0.05, 0.02)) @ Matrix.Rotation(math.radians(26), 4, 'Y')
    hat.cyl(g @ V(0, 0, -0.13), 0.125, 0.014, axis=g.to_3x3() @ Z, seg=20).cyl(g @ V(0, 0, -0.05), 0.072, 0.17, axis=g.to_3x3() @ Z, seg=18, r2=0.084)
    hb = Shape().cyl(g @ V(0, 0, -0.105), 0.077, 0.035, axis=g.to_3x3() @ Z, seg=18)
    for m, q in (('sand', bg), ('rope', rp), ('steel', an), ('black', hat), ('c_red', hb)):
        deco(tub, m, q)


# ===================================================================== in the tower =====================================================================
def in_the_tower():
    # below: the boy who was sent up to ring for the end of the speech. The bell does not make a sound (look upstairs), so he goes on
    z = GZ
    rope = V(TX + 0.05, TY - 0.05, 0)

    def swing(w):
        w.on('c_red', lambda q: K.torus(q, V(0, 0, 0.5), 0.09, 0.028, seg=12, ring=6))
    f = Fine()
    f.px.box(rope + V(-0.17, -0.17, z + 0.16), rope + V(0.17, 0.17, z + 0.78), 0)
    f.look(lambda q: K.bar(q, rope + V(0, 0, z + 0.2), rope + V(0, 0, Z1 - FT - 0.004), 0.018))
    p = part('bell_boy', 'rope', f)
    body(p, at_(rope + V(0, 0.07, z + 0.28), -20, 0.82), 'c_teal', 'leather', hair='hair_b', arms=((-0.02, -0.09, 0.66), (0.02, -0.09, 0.56)), lean=12, mouth='smile', dress=swing)
    scr(p, rope + V(0, 0, z + 0.78), Z, True)
    deco(p, 'c_red', Shape().cyl(rope + V(0, 0, z + 0.36), 0.026, 0.2, seg=8))
    p, d = stand('bucket', 'wood', TX - 0.42, TY + 0.4, (0.17, 0.17), 0.3, lambda q: q.cyl(V(0, 0, 0.13), 0.13, 0.26, seg=16, r2=0.16), z=z)
    d('steel', lambda q: [K.hoop(q, [(0.135 + h * 0.12, h - 0.012), (0.148 + h * 0.12, h - 0.012), (0.148 + h * 0.12, h + 0.012), (0.135 + h * 0.12, h + 0.012)], seg=16) for h in (0.06, 0.2)])
    d('c_blue', lambda q: q.blob(V(0, 0, 0.255), (0.14, 0.14, 0.03), seg=14, rings=6))
    # in the middle: the bell-ringer's room, with tea for the visitors
    z, fl = Z1, FLOOR[1]

    def ringer(w):
        w.hat('c_plum', lambda q: q.blob(V(0, 0.02, 0.67), (0.095, 0.092, 0.07), seg=14, rings=8))
        w.on('paint', lambda q: K.blend(q, [(V(0, -0.075, 0.38), (0.1, 0.035, 0.15))], 0.045))
        w.hat('hair_c', lambda q: q.blob(V(0, -0.083, 0.585), (0.05, 0.016, 0.014), seg=9, rings=5))
    p, w = folk('bell_ringer', 'c_plum', TX + 0.07, TY - 0.36, 24, 0.78, fl, z, hair='hair_c', style='bun', arms=((-0.05, -0.25, 0.47), (0.1, -0.34, 0.45)), lean=-12, dress=ringer)
    a, b = V(TX + 0.05, TY - 0.7, 4.235), V(BK.x - 0.44, BK.y - 0.06, 4.86)     # the baker's peel, out of the window and over to the basket
    a = b + (a - b) * 1.25
    q = Shape()
    K.bar(q, a, b - (b - a).normalized() * 0.24, 0.035)
    dr = (b - a).normalized()
    sd = dr.cross(Z).normalized()
    up = sd.cross(dr)
    q.prism([b - dr * 0.36 - sd * 0.05, b - dr * 0.26 - sd * 0.17, b + dr * 0.04 - sd * 0.17, b + dr * 0.04 + sd * 0.17, b - dr * 0.26 + sd * 0.17, b - dr * 0.36 + sd * 0.05], up * 0.02)
    deco(p, 'wood', q)
    o = K.frame(b - dr * 0.12 + up * 0.02, -sd, dr, up)
    tea = Shape().lathe([(0.03, 0.0), (0.06, 0.02), (0.066, 0.06), (0.045, 0.1), (0.02, 0.112), (0.018, 0.13), (0.004, 0.137)], V(-0.06, 0, 0), seg=14).tube([V(-0.01, 0, 0.05), V(0.03, 0, 0.07), V(0.045, 0, 0.1)], [0.016, 0.011, 0.008], seg=6)
    K.torus(tea, V(-0.125, 0, 0.06), 0.03, 0.008, axis=Y, seg=10, ring=5)
    deco(p, 'c_blue', K.place(tea, o))
    deco(p, 'paint', K.place(Shape().lathe([(0.018, 0), (0.034, 0.045)], V(0.085, 0.06, 0), seg=10).lathe([(0.018, 0), (0.034, 0.045)], V(0.1, -0.055, 0), seg=10), o))
    p, d = stand('ringers_bed', 'wood', TX + 0.28, TY + 0.36, (0.34, 0.2), 0.3, lambda q: q.box(V(-0.34, -0.2, 0.05), V(0.34, 0.2, 0.14), 0.01).box(V(0.31, -0.2, 0), V(0.35, 0.2, 0.36), 0.01).box(V(-0.35, -0.2, 0), V(-0.31, 0.2, 0.24), 0.01), fl, z, at=(-0.08, 0, 0.3))
    d('c_red', lambda q: K.pillow(q, V(-0.07, 0, 0.17), (0.5, 0.42, 0.14), n=8))
    d('paint', lambda q: K.pillow(q, V(0.22, 0, 0.2), (0.17, 0.3, 0.1), n=6) and [K.pillow(q, V(-0.24 + 0.11 * k, -0.06 + 0.1 * (k % 2), 0.238), (0.07, 0.07, 0.02), n=4) for k in range(4)])
    p, d = stand('stove', 'dark', TX - 0.42, TY + 0.4, (0.17, 0.17), 0.56, lambda q: q.box(V(-0.14, -0.14, 0.05), V(0.14, 0.14, 0.34), 0.02).cyl(V(0, 0.07, 0.6), 0.035, 0.54, seg=10) and [q.box(V(a - 0.015, b - 0.015, 0), V(a + 0.015, b + 0.015, 0.06), 0) for a in (-0.11, 0.11) for b in (-0.11, 0.11)], fl, z, turn=-50, at=(-0.03, -0.05, 0.56))
    d('fire', lambda q: q.box(V(-0.08, -0.146, 0.12), V(0.08, -0.136, 0.2), 0))
    d('c_teal', lambda q: q.lathe([(0.07, 0.34), (0.095, 0.38), (0.085, 0.46), (0.04, 0.5), (0.012, 0.51)], V(-0.03, -0.05, 0), seg=14).tube([V(0.05, -0.06, 0.41), V(0.1, -0.08, 0.45), V(0.12, -0.085, 0.49)], [0.02, 0.014, 0.01], seg=6))
    # above: the bell in the tea cosy she knitted for it
    c = V(TX, TY, Z2 + GAP)
    f = Fine()
    f.px.cyl(c + V(0, 0, 0.42), 0.33, 0.52, r2=0.18, seg=12)
    f.px.box(c + V(-0.43, -0.06, 0.7), c + V(0.43, 0.06, 0.83), 0)
    rim = lambda t: 1 + 0.035 * math.cos(16 * t)  # noqa: E731

    def cosy(q):
        rows = [(0.32, 0.14), (0.345, 0.18), (0.315, 0.28), (0.285, 0.42), (0.26, 0.54), (0.17, 0.65), (0.06, 0.69)]
        K.loft(q, [[c + V(r * rim(t) * math.cos(t), r * rim(t) * math.sin(t), h) for t in [2 * math.pi * k / 48 for k in range(48)]] for r, h in rows])
    f.look(cosy)
    p = part('bell', 'c_pink', f)
    deco(p, 'wood_b', Shape().box(c + V(-0.43, -0.05, 0.71), c + V(0.43, 0.05, 0.81), 0.01).box(c + V(-0.43, -0.05, 0.0), c + V(-0.36, 0.05, 0.75), 0.01).box(c + V(0.36, -0.05, 0.0), c + V(0.43, 0.05, 0.75), 0.01))
    deco(p, 'c_cream', K.hoop(K.hoop(Shape(), [(0.318, 0.23), (0.338, 0.23), (0.328, 0.29), (0.308, 0.29)], c, seg=32), [(0.285, 0.4), (0.302, 0.4), (0.293, 0.45), (0.276, 0.45)], c, seg=32).blob(c + V(0, 0, 0.7), (0.07, 0.07, 0.06), seg=10, rings=7))
    deco(p, 'brass', Shape().lathe([(0.3, 0.075), (0.33, 0.09), (0.31, 0.15)], c, seg=28).blob(c + V(0, 0, 0.07), (0.05, 0.05, 0.055), seg=10, rings=7))
    scr(p, c + V(-0.25, 0, 0.83), Z, True)
    anchor(FLOOR[2], c + V(0, 0, -GAP) + V(0, 0.0, 0), Z)


# ===================================================================== in the church =====================================================================
PEW = ((0.42, 'c_green', 'hair_c', 'bun', 'c_blue', 'hair', 'short'), (1.14, 'c_red', 'hair_b', 'long', 'navy', 'hair_d', 'short'), (1.86, 'c_teal', 'hair', 'short', 'c_plum', 'hair_c', 'bun'))


def in_the_church():
    ym = (NY0 + NY1) / 2 - 0.04      # a screw exactly under the ridge would have two roofs over it
    for a, b in ((NX0 + 0.02, AXS[1] - G), (AXS[1] + G, AXS[2] - G), (AXS[2] + G, NX1 - 0.02)):      # a floor of black and white tiles
        q, t = Shape(), Shape()
        flat_shape(q, [(a, NY0 + 0.14), (b, NY0 + 0.14), (b, NY1 - 0.14), (a, NY1 - 0.14)], GZ + 0.002)
        n, m = max(1, round((b - a) / 0.26)), 7
        w, h = (b - a) / n, (NY1 - NY0 - 0.28) / m
        for i in range(n):
            for j in range(m):
                if (i + j) % 2:
                    flat_shape(t, [(a + i * w, NY0 + 0.14 + j * h), (a + (i + 1) * w, NY0 + 0.14 + j * h), (a + (i + 1) * w, NY0 + 0.14 + (j + 1) * h), (a + i * w, NY0 + 0.14 + (j + 1) * h)], GZ + 0.004)
        host = deck_at((a + b) / 2, ym)
        decal(deco(host, 'paint', q))
        decal(deco(host, 'slate', t))
    # the organ, and the organist on the keys
    p, d = stand('organ', 'wood', NX0 + 0.3, ym, (0.2, 0.62), 1.36, lambda q: q.box(V(-0.2, -0.62, 0), V(0.12, 0.62, 0.56), 0.012).box(V(0.1, -0.4, 0.3), V(0.22, 0.4, 0.36), 0.008).box(V(-0.2, -0.62, 0.55), V(0.06, -0.55, 1.2), 0.01).box(V(-0.2, 0.55, 0.55), V(0.06, 0.62, 1.2), 0.01).box(V(-0.2, -0.64, 1.16), V(0.08, 0.64, 1.24), 0.012), at=(-0.05, 0.38, 1.24), more=(((-0.05, -0.38, 1.24), Z, 0.3),))
    d('metal', lambda q: [q.cyl(V(-0.02, -0.49 + k * 0.0817, 0.56 + (0.36 + 0.022 * abs(6 - k)) / 2), 0.034, 0.36 + 0.022 * abs(6 - k), seg=10) for k in range(13)])
    d('paint', lambda q: q.box(V(0.12, -0.36, 0.358), V(0.215, 0.36, 0.372), 0))
    d('dark', lambda q: [q.box(V(0.12, -0.33 + k * 0.05, 0.37), V(0.175, -0.31 + k * 0.05, 0.384), 0) for k in range(14) if k % 7 not in (2, 6)] and [q.box(V(0.01, -0.5 + k * 0.0817, 0.62), V(0.018, -0.47 + k * 0.0817, 0.64), 0) for k in range(13)])
    d('gold', lambda q: [q.blob(V(0, s * 0.585, 1.3), (0.05, 0.05, 0.06), seg=10, rings=7) for s in (-1, 1)] and q.box(V(0.075, -0.6, 1.18), V(0.086, 0.6, 1.2), 0))
    p, d = stand('organist', 'leather', NX0 + 0.86, ym, (0.17, 0.18), 0.68, lambda q: q.box(V(-0.12, -0.15, 0.2), V(0.12, 0.15, 0.24), 0.012) and [q.box(V(a - 0.015, b - 0.015, 0), V(a + 0.015, b + 0.015, 0.21), 0) for a in (-0.1, 0.1) for b in (-0.12, 0.12)], at=(0, 0, 0.68))
    body(p, at_(V(NX0 + 0.86, ym, GZ + GAP + 0.06), -90, 0.84), 'black', 'black', hair='hair_c', arms=((-0.17, -0.27, 0.4), (0.17, -0.27, 0.4)), nod=62, lean=-34, eyes='shut', pose='sit', mouth='o')
    # three pews of people who came in to sit down
    for i, (x, m1, h1, s1, m2, h2, s2) in enumerate(PEW):
        p, d = stand('pew', 'pew', x, ym, (0.2, 0.66), 0.78, lambda q: q.box(V(-0.14, -0.66, 0.19), V(0.16, 0.66, 0.225), 0.008).box(V(0.14, -0.66, 0.2), V(0.18, 0.66, 0.5), 0.008) and [q.prism([V(-0.17, y, 0), V(0.2, y, 0), V(0.2, y, 0.56), V(0.12, y, 0.56), V(0.06, y, 0.32), V(-0.17, y, 0.3)], V(0, 0.04, 0), 0.006) for y in (-0.68, 0.64)], at=(0.0, 0, 0.5))
        g = lambda y, s=0.86, x=x: at_(V(x, ym + y, GZ + GAP + 0.045), -90, s)  # noqa: E731
        if i == 0:
            body(p, g(-0.34), m1, 'c_plum', hair=h1, style=s1, arms=((-0.06, -0.12, 0.3), (0.06, -0.12, 0.3)), tip=24, eyes='shut', pose='sit', mouth='o')
            body(p, g(-0.06), m2, 'navy', hair=h2, style=s2, skin='skin_b', arms=((-0.06, -0.12, 0.3), (0.06, -0.12, 0.3)), tip=-24, eyes='shut', pose='sit')
            d('c_cream', lambda q: q.box(V(-0.12, 0.2, 0.225), V(0.1, 0.52, 0.3), 0.02))
        elif i == 1:
            body(p, g(0.38), m1, 'navy', hair=h1, style=s1, arms=((-0.06, -0.12, 0.3), (0.06, -0.12, 0.3)), nod=38, eyes='shut', pose='sit')
            body(p, g(-0.4), m2, 'grey', hair=h2, style=s2, arms=((-0.24, 0.13, 0.46), (0.24, 0.13, 0.46)), nod=-42, eyes='shut', mouth='o', pose='sit')
        else:
            body(p, g(0.05), m1, 'denim', hair=h1, style=s1, skin='skin_b', arms=((-0.07, -0.2, 0.42), (0.07, -0.2, 0.42)), pose='sit', mouth='smile')
            d('c_cream', lambda q: q.box(V(-0.215, -0.03, 0.4), V(-0.2, 0.13, 0.52), 0))
            body(p, g(-0.42), m2, 'c_plum', hair=h2, style=s2, arms=((-0.06, -0.12, 0.3), (0.06, -0.12, 0.3)), tip=-20, nod=14, eyes='shut', pose='sit')
    # the vicar listens as well, and has brought a crossword
    x, y = -0.24, NY1 - 0.44
    p, d = stand('pulpit', 'wood', x, y, (0.24, 0.24), 0.42, lambda q: q.cyl(V(0, 0, 0.22), 0.23, 0.4, seg=8, smooth=False).cyl(V(0, 0, 0.03), 0.26, 0.06, seg=8, smooth=False), at=False)
    d('wood_b', lambda q: q.cyl(V(0, 0, 0.4), 0.25, 0.04, seg=8, smooth=False))

    def vicar(w):
        w.on('paint', lambda q: q.box(V(-0.045, -0.1, 0.42), V(-0.006, -0.085, 0.51), 0).box(V(0.006, -0.1, 0.42), V(0.045, -0.085, 0.51), 0))
        w.on('paint', lambda q: q.box(V(-0.14, -0.29, 0.43), V(0.14, -0.27, 0.6), 0))
        w.on('black', lambda q: K.torus(K.torus(q, V(-0.032, -0.088, 0.637), 0.024, 0.005, axis=Y, seg=10, ring=4), V(0.032, -0.088, 0.637), 0.024, 0.005, axis=Y, seg=10, ring=4), w.head)
    folk('vicar', 'black', x - 0.02, y - 0.02, -62, 0.66, p, GZ + GAP + 0.42, hair='hair_c', legs='black', arms=((-0.12, -0.25, 0.46), (0.12, -0.25, 0.46)), dress=vicar, hide=True)
    # the font, with a goldfish that would like it to be over too
    p, d = stand('font', 'stone', 3.02, 1.02, (0.2, 0.2), 0.52, lambda q: q.lathe([(0.17, 0), (0.17, 0.05), (0.07, 0.09), (0.06, 0.26), (0.12, 0.34), (0.2, 0.42), (0.2, 0.5), (0.16, 0.5), (0.15, 0.44)], seg=20), at=(0.0, 0.0, 0.52))
    d('glass', lambda q: q.cyl(V(0, 0, 0.475), 0.155, 0.02, seg=18))
    d('c_orange', lambda q: q.blob(V(0.08, -0.03, 0.53), (0.035, 0.055, 0.045), seg=9, rings=6).prism([V(0.08, 0.02, 0.53), V(0.08, 0.08, 0.575), V(0.08, 0.08, 0.49)], V(0.012, 0, 0)))
    p, d = stand('hymn_board', 'wood_b', 3.12, 2.08, (0.18, 0.18), 0.74, lambda q: q.box(V(-0.05, -0.05, 0), V(0.05, 0.05, 0.3), 0).box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.05), 0.01).box(V(-0.17, -0.035, 0.24), V(0.17, 0.035, 0.74), 0.01), turn=62)
    fr = at_(V(3.12, 2.08, GZ + GAP), 62)
    for k, n_ in enumerate(('7', '77', '777')):
        text(p, 'paint', n_, fr @ facing(V(0, -0.036, 0.62 - k * 0.14), -Y), None, 0.09, 0.008, 0.003)


def owl(d, fr, k=1.0, m='hair_b', cap='c_blue'):
    t = draw(d, fr @ Matrix.Scale(k, 4))
    t(m, lambda q: K.blend(q, [(V(0, 0.02, 0.18), (0.11, 0.1, 0.17)), (V(0, 0, 0.38), (0.095, 0.085, 0.085))], 0.05) and [q.blob(V(e * 0.105, 0.03, 0.2), (0.035, 0.08, 0.14), seg=8, rings=6) for e in (-1, 1)])
    t('paint', lambda q: K.heart(q, facing(V(0, -0.066, 0.38), -Y), 0.082, 0.026).blob(V(0, -0.05, 0.18), (0.075, 0.05, 0.12), seg=10, rings=7))
    t('black', lambda q: [q.box(V(e * 0.035 - 0.02, -0.1, 0.383), V(e * 0.035 + 0.02, -0.09, 0.39), 0) for e in (-1, 1)])
    t('beak', lambda q: q.blob(V(0, -0.1, 0.355), (0.012, 0.014, 0.024), seg=6, rings=4) and [q.blob(V(e * 0.045, -0.06, 0.015), (0.03, 0.04, 0.015), seg=7, rings=4) for e in (-1, 1)])
    if cap:
        t(cap, lambda q: q.tube(*K.flowing([V(0, 0.0, 0.43), V(0, 0.02, 0.5), V(0.05, 0.04, 0.54), V(0.13, 0.04, 0.46)], [0.08, 0.06, 0.035, 0.012], 3), seg=9))
        t('paint', lambda q: q.blob(V(0.135, 0.04, 0.445), (0.025,) * 3, seg=7, rings=5))


def under_the_roof():
    """Church owls (kerkuilen) in nightcaps, the notice the bats left, and every balloon that ever got away from a child in the square."""
    ym, z = (NY0 + NY1) / 2 - 0.04, NF
    p, d = stand('owls', 'wood_b', -0.75, ym, (0.42, 0.18), 0.62, lambda q: q.box(V(-0.42, -0.14, 0), V(0.42, 0.14, 0.07), 0.015), LOFT[0], z, turn=-8, at=(0.09, 0, 0.62))
    owl(d, at_(V(-0.2, 0, 0.07)), 1.0)
    owl(d, at_(V(0.13, -0.01, 0.07), 6), 0.72, cap='c_red')
    owl(d, at_(V(0.32, 0.0, 0.07), -12), 0.6, cap='c_green')
    p, d = stand('moved', 'wood', 0.52, ym, (0.24, 0.17), 0.52, lambda q: q.box(V(-0.24, -0.02, 0.16), V(0.24, 0.02, 0.52), 0.01).box(V(-0.17, -0.15, 0), V(-0.11, 0.15, 0.05), 0.01).box(V(0.11, -0.15, 0), V(0.17, 0.15, 0.05), 0.01).box(V(-0.16, -0.02, 0.03), V(-0.12, 0.02, 0.2), 0).box(V(0.12, -0.02, 0.03), V(0.16, 0.02, 0.2), 0), LOFT[0], z)
    fr = at_(V(0.52, ym, z + GAP))
    for i, w in enumerate(('VLEERMUIZEN', 'VERHUISD', '(TE VEEL LAWAAI)')):
        text(p, 'black', w, fr @ facing(V(0, -0.0205, 0.45 - 0.11 * i), -Y), None, (0.062, 0.075, 0.045)[i], 0.008, 0.002, fit=0.44)
    for i, (x, y, ms) in enumerate(((1.7, ym - 0.05, ('c_red', 'yellow', 'c_blue')), (2.62, ym + 0.05, ('c_green', 'c_pink', 'c_orange')))):
        p, d = stand('lost_balloons', ms[0], x, y, (0.3, 0.2), 0.68, lambda q: q.blob(V(-0.13, 0, 0.52), (0.13, 0.13, 0.155), seg=16, rings=10).cyl(V(-0.13, 0, 0.36), 0.02, 0.03, r2=0.005, seg=7), LOFT[1], z, at=(-0.13, 0, 0.68))
        d(ms[1], lambda q: q.blob(V(0.14, -0.05, 0.47), (0.12, 0.12, 0.145), seg=16, rings=10))
        d(ms[2], lambda q: q.blob(V(0.02, 0.13, 0.42), (0.11, 0.11, 0.135), seg=14, rings=9))
        d('rope', lambda q: [q.tube(*K.flowing([V(a, b, c), V(a * 0.6 + 0.03, b * 0.5, c * 0.5), V(0.03 * j, 0.02, 0.05)], [0.006] * 3, 3), seg=4) for j, (a, b, c) in enumerate(((-0.13, 0, 0.36), (0.14, -0.05, 0.32), (0.02, 0.13, 0.28)))])
        if i:       # one of the little owls has claimed the box they came in
            d('wood', lambda q: q.box(V(-0.14, -0.13, 0), V(0.17, 0.13, 0.13), 0.01))
        else:
            d('c_plum', lambda q: q.lathe([(0.12, 0.012), (0.13, 0.03), (0.09, 0.05), (0.085, 0.16), (0.07, 0.17)], V(0.02, 0.0, 0), seg=16))



# ===================================================================== in the square =====================================================================
def bench(d, w=0.55):
    d('wood', lambda q: [q.box(V(-w, -0.17 + k * 0.1, 0.215), V(w, -0.09 + k * 0.1, 0.24), 0.005) for k in range(4)] and [q.box(V(-w, 0.2, 0.32 + k * 0.1), V(w, 0.225, 0.39 + k * 0.1), 0.005) for k in range(3)])


def paper_plane(q, fr, k=1.0):
    K.into(q, lambda t: [t.prism([V(0, -0.1, 0), V(s * 0.075, 0.08, 0.02), V(s * 0.012, 0.08, 0)], V(0, 0, 0.004)) for s in (-1, 1)] and t.prism([V(0, -0.1, 0), V(0, 0.08, 0), V(0, 0.08, -0.035)], V(0.004, 0, 0)), fr @ Matrix.Scale(k, 4))


def the_speech():
    x, y = MAYOR.x, MAYOR.y
    p, d = stand('platform', 'wood', x, y - 0.12, (0.5, 0.42), 0.3, lambda q: q.box(V(-0.5, -0.42, 0.24), V(0.5, 0.42, 0.3), 0.01).box(V(-0.47, -0.39, 0), V(0.47, 0.39, 0.25), 0), at=(-0.34, 0.24, 0.3), more=(((0.34, 0.24, 0.3), Z, 0.4),))
    d('cloth', lambda q: [q.blob(V(-0.42 + 0.14 * k, -0.42, 0.24), (0.075, 0.018, 0.085), seg=10, rings=6) for k in range(7)] and [q.blob(V(s * 0.5, -0.33 + 0.14 * k, 0.24), (0.018, 0.075, 0.085), seg=8, rings=6) for k in range(6) for s in (-1, 1)])
    d('cloth', lambda q: q.box(V(-0.5, -0.4, 0.299), V(0.5, 0.4, 0.308), 0))
    zp = GZ + GAP + 0.308

    def mayor(w):
        w.on('gold', lambda q: K.torus(q, V(0, -0.045, 0.43), 0.115, 0.014, axis=V(0, -1, 0.55), seg=20, ring=6).cyl(V(0, -0.125, 0.335), 0.035, 0.016, axis=Y, seg=14))
        w.on('paint', lambda q: q.blob(V(0, -0.08, 0.43), (0.05, 0.03, 0.09), seg=9, rings=6))
        w.on('hair_c', lambda q: [q.tube([V(s * 0.005, -0.095, 0.597), V(s * 0.05, -0.095, 0.6), V(s * 0.095, -0.075, 0.632)], [0.015, 0.014, 0.003], seg=6) for s in (-1, 1)], w.head)
        w.on('hair_c', lambda q: [q.blob(V(s * 0.078, 0.02, 0.63), (0.022, 0.05, 0.045), seg=7, rings=5) for s in (-1, 1)] and q.blob(V(0, 0.075, 0.62), (0.06, 0.022, 0.05), seg=8, rings=6), w.head)
    body_ = folk('mayor', 'navy', x, y + 0.08, 0, 0.8, p, zp - GAP, legs='navy', hair=None, arms=((-0.24, -0.12, 0.62), (0.17, -0.2, 0.42)), lean=6, mouth='o', dress=mayor)
    q, d = stand('lectern', 'wood_b', x, y - 0.4, (0.19, 0.165), 0.46, lambda q: q.box(V(-0.05, -0.04, 0), V(0.05, 0.04, 0.36), 0).box(V(-0.15, -0.12, 0), V(0.15, 0.12, 0.03), 0.01).prism([V(-0.19, -0.14, 0.4), V(-0.19, 0.12, 0.34), V(-0.19, 0.12, 0.37), V(-0.19, -0.14, 0.43)], V(0.38, 0, 0)), p, zp - GAP, at=(0.13, 0, 0.44))
    # the speech itself: down the stand, across the square and over the edge
    line = [V(x, y - 0.28, 0), V(x, y - 0.54, 0)]
    g0 = zp + 0.40
    path = [V(x, y - 0.3, g0 - 0.01), V(x, y - 0.55, g0 + 0.055), V(x, y - 0.6, g0 - 0.05), V(x, y - 0.6, zp + 0.04), V(x, y - 0.68, GZ + 0.12), V(x + 0.01, y - 0.85, GZ + 0.02), V(x + 0.05, -2.2, GZ + 0.012), V(x + 0.12, -2.6, GZ + 0.05), V(x + 0.16, -2.95, GZ + 0.012), V(x + 0.18, -3.5, GZ + 0.014), V(x + 0.18, Y0 - 0.03, GZ + 0.0), V(x + 0.18, Y0 - 0.055, GZ - 0.1), V(x + 0.18, Y0 - 0.055, 2.1), V(x + 0.18, Y0 - 0.1, 2.03), V(x + 0.18, Y0 - 0.17, 2.06), V(x + 0.18, Y0 - 0.15, 2.13), V(x + 0.18, Y0 - 0.09, 2.1)]
    pts, _ = K.flowing(path, 0.1, 4)
    w = 0.13
    s = Shape()
    K.sheet(s, [[pt - X * w, pt + X * w] for pt in pts], 0.006)
    deco(q, 'paint', s)
    ink = Shape()
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
        acc += (b - a).length
        if acc > 0.075 and a.z > GZ - 0.03:
            acc = 0
            n = X.cross(b - a).normalized()
            n = -n if n.dot(V(0, -0.4, 1)) < 0 else n
            m = (a + b) / 2 + n * 0.005
            t = (b - a).normalized() * 0.008
            u = RND.uniform(0.05, 0.1)
            ink.bm.faces.new([ink.bm.verts.new(v) for v in (m - X * 0.1 - t, m + X * u - t, m + X * u + t, m - X * 0.1 + t)])
    decal(deco(q, 'grey', ink))
    text(q, 'c_red', 'PAGINA 7', V(x + 0.18, Y0 - 0.0635, 2.3), -Y, 0.045, 0.004, 0.001, fit=0.22)
    text(q, 'c_red', 'VAN 77', V(x + 0.18, Y0 - 0.0635, 2.23), -Y, 0.045, 0.004, 0.001, fit=0.2)
    # the horn that catches it
    p, d = stand('horn', 'wood', HORN.x, HORN.y + 0.12, (0.19, 0.19), 0.34, lambda q: q.box(V(-0.17, -0.17, 0.0), V(0.17, 0.17, 0.3), 0.015), at=(0.1, -0.1, 0.3))
    fr = K.frame(HORN + V(0, 0.12, 0), V(0, 1, 0), V(0, 0, 1), V(1, 0, 0))
    o = HORN + V(0, 0.12, 0.05)
    ax = (V(x, y, HORN.z + 0.16) - o).normalized()
    s = Shape()
    prof = [(0.05, -0.05), (0.055, 0.12), (0.09, 0.28), (0.17, 0.4), (0.27, 0.47)]
    K.hoop(s, prof + [(r - 0.012, zz + 0.006) for r, zz in reversed(prof)], o, ax, seg=20)
    pipe(s, K.flowing([o - ax * 0.03, o - ax * 0.12 + Y * 0.05, HORN + V(0.05, 0.33, 0.06), HORN + V(0, 0.36, 0.13)], 0.055, 3)[0], 0.055, 9)
    deco(p, 'brass', s)
    deco(p, 'steel', Shape().cyl(V(HORN.x, HORN.y + 0.12, GZ + 0.48), 0.03, 0.36, seg=9))
    text(p, 'yellow', 'GEBAKKEN', V(HORN.x, HORN.y - 0.0505, GZ + GAP + 0.2), -Y, 0.055, 0.006, 0.002, fit=0.3)
    text(p, 'yellow', 'LUCHT', V(HORN.x, HORN.y - 0.0505, GZ + GAP + 0.1), -Y, 0.06, 0.006, 0.002, fit=0.3)

    # the bench it is all about; nobody has been allowed to sit on it yet
    bx_, by_ = -0.62, -3.02
    p, d = stand('new_bench', 'dark', bx_, by_, (0.58, 0.24), 0.62, lambda q: [q.box(V(s * 0.46 - 0.02, -0.18, 0), V(s * 0.46 + 0.02, 0.24, 0.22), 0).box(V(s * 0.46 - 0.02, 0.19, 0.2), V(s * 0.46 + 0.02, 0.235, 0.62), 0) for s in (-1, 1)], at=(0.46, 0.22, 0.62))
    bench(d)
    d('c_red', lambda q: q.box(V(-0.045, -0.2, 0.205), V(0.045, 0.25, 0.262), 0).box(V(-0.045, 0.19, 0.24), V(0.045, 0.24, 0.6), 0).box(V(-0.56, 0.183, 0.45), V(0.56, 0.24, 0.51), 0) and [q.blob(V(s * 0.09, 0.17, 0.5), (0.09, 0.03, 0.055), seg=10, rings=6) for s in (-1, 1)] and [q.prism([V(0, 0.17, 0.48), V(s * 0.1, 0.17, 0.33), V(s * 0.04, 0.17, 0.32)], V(0, 0.01, 0)) for s in (-1, 1)])
    anchor(p, V(bx_ - 0.3, by_ - 0.02, GZ + GAP + 0.24), Z)
    K.cat(B, 'cat', V(bx_ - 0.3, by_ - 0.02, GZ + 2 * GAP + 0.24), 14, 'c_orange', 'paint', 'curl', 1.0)
    p, d = stand('notice', 'wood', bx_ - 1.0, by_ + 0.32, (0.18, 0.17), 0.62, lambda q: q.box(V(-0.02, -0.02, 0), V(0.02, 0.02, 0.4), 0).box(V(-0.25, -0.03, 0.3), V(0.25, 0.0, 0.62), 0.01).box(V(-0.12, -0.12, 0), V(0.12, 0.12, 0.03), 0), turn=-12)
    fr = at_(V(bx_ - 1.0, by_ + 0.32, GZ + GAP), -12)
    text(p, 'paint', 'NIEUW', fr @ facing(V(0, -0.031, 0.53), -Y), None, 0.075, 0.008, 0.003, fit=0.42)
    text(p, 'paint', 'BANKJE', fr @ facing(V(0, -0.031, 0.4), -Y), None, 0.085, 0.008, 0.003, fit=0.42)

    def scissors(w):
        w.on('c_red', lambda q: K.pillow(q, V(0, -0.27, 0.36), (0.22, 0.17, 0.07), n=6))
        w.on('metal', lambda q: [K.bar(q, V(-0.07, -0.27 - s * 0.03, 0.405), V(0.07, -0.27 + s * 0.02, 0.405), 0.014, 0.008) for s in (-1, 1)] and [K.torus(q, V(-0.09, -0.27 - s * 0.035, 0.405), 0.025, 0.007, seg=10, ring=4) for s in (-1, 1)])
    folk('scissor_girl', 'c_pink', 0.08, -3.41, -14, 0.52, legs='paint', hair='hair', style='tails', arms=((-0.1, -0.22, 0.33), (0.1, -0.22, 0.33)), tip=22, nod=20, eyes='shut', dress=scissors)

    # under the basket: the fire brigade, ready since half past ten
    sx, sy = BK.x - 1.02, -1.02
    f = Fine()
    f.px.cyl(V(sx, sy, GZ + 0.3), 0.42, 0.08, seg=12)
    f.px.box(V(sx - 0.17, sy - 0.17, GZ + 0.33), V(sx + 0.17, sy + 0.17, GZ + 0.62), 0)
    f.look(lambda q: q.lathe([(0.05, GZ + 0.285), (0.3, GZ + 0.3), (0.4, GZ + 0.33), (0.4, GZ + 0.345), (0.3, GZ + 0.318), (0.05, GZ + 0.303)], V(sx, sy, 0), seg=26))
    p = part('jumping_sheet', 'paint', f)
    dd = lambda m, fn, paint=False: deco(p, m, K.into(Shape(), fn, Matrix.Translation(V(sx, sy, GZ))))  # noqa: E731
    dd('c_red', lambda q: K.torus(q, V(0, 0, 0.342), 0.41, 0.024, seg=28, ring=6))
    decal(dd('c_red', lambda q: K.torus(q, V(0, 0, 0.306), 0.24, 0.01, seg=24, ring=4)))
    K.duck(dd, 0.62, (0.0, 0.0, 0.305), turn=-30)
    scr(p, V(sx, sy, GZ + 0.62), Z, True)
    for k, (a, tp, nd) in enumerate(((200, 14, 0), (322, -10, 26), (85, 0, 0))):
        o = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0) * 0.66
        t = math.degrees(math.atan2(-o.y, -o.x)) + 90

        def helmet(w):
            w.hat('brass', lambda q: q.blob(V(0, 0.01, 0.675), (0.1, 0.105, 0.075), seg=14, rings=8).blob(V(0, 0.03, 0.665), (0.115, 0.14, 0.014), seg=14, rings=5).box(V(-0.012, -0.08, 0.7), V(0.012, 0.11, 0.765), 0.008))
            w.on('yellow', lambda q: K.hoop(q, [(0.128, 0.3), (0.136, 0.3), (0.136, 0.33), (0.128, 0.33)], seg=16))
        folk('firefighter', 'navy', sx + o.x, sy + o.y, t, 0.68, legs='navy', skin=('skin', 'skin_b', 'skin')[k], hair=('hair_d', 'hair', 'hair_b')[k], style=('short', 'short', 'long')[k], arms=((-0.12, -0.24, 0.36), (0.12, -0.24, 0.36)), nod=nd, tip=tp, lean=0 if nd else 8, eyes='shut' if nd else 'open', dress=helmet)


def public():
    """The whole village came for two minutes."""
    # two who sleep against each other, one on their feet for once
    x, y = 2.02, -1.5
    p, d = stand('sleepers', 'c_green', x, y, (0.3, 0.2), 0.72, lambda q: q.blob(V(-0.13, 0, 0.3), (0.05,) * 3, seg=6, rings=4), at=(0.0, 0.02, 0.71), turn=52)
    g = at_(V(x, y, GZ + GAP), 52)
    body(p, g @ at_(V(-0.15, 0, 0), 0, 0.92) @ tilt(V(0, 0, 0), 7, 'Y'), 'c_green', 'leather', hair='hair_c', nod=12, tip=20, eyes='shut', mouth='o')
    w = body(p, g @ at_(V(0.15, 0, 0), 0, 0.92) @ tilt(V(0, 0, 0), -7, 'Y'), 'c_plum', 'c_plum', hair='hair_d', style='long', nod=12, tip=-18, eyes='shut')
    w.hat('c_cream', lambda q: q.cyl(V(0, 0.01, 0.7), 0.13, 0.014, seg=18).cyl(V(0, 0.01, 0.725), 0.08, 0.05, seg=16))
    # knitting: a scarf when the speech began
    x, y = 2.72, -2.02
    p, d = stand('knitter', 'wood', x, y, (0.2, 0.2), 0.72, lambda q: q.box(V(-0.17, -0.15, 0.2), V(0.17, 0.16, 0.235), 0.008).box(V(-0.17, 0.13, 0.2), V(0.17, 0.165, 0.55), 0.008) and [q.box(V(a - 0.015, b - 0.015, 0), V(a + 0.015, b + 0.015, 0.21), 0) for a in (-0.15, 0.15) for b in (-0.13, 0.14)], turn=62, at=(0, 0.02, 0.72))
    g = at_(V(x, y, GZ + GAP + 0.045), 62, 0.9)
    w = body(p, g, 'c_teal', 'grey', hair='hair_c', style='bun', arms=((-0.07, -0.2, 0.42), (0.07, -0.2, 0.42)), pose='sit', nod=16)
    w.on('metal', lambda q: [K.bar(q, V(s * 0.02, -0.22, 0.42), V(s * 0.16, -0.2, 0.52), 0.01) for s in (-1, 1)])
    d('c_red', lambda q: K.sheet(q, [[pt - X * 0.075, pt + X * 0.075] for pt in K.flowing([V(0, -0.21, 0.39), V(0, -0.26, 0.3), V(0.02, -0.29, 0.1), V(0.1, -0.42, 0.02), V(0.25, -0.5, 0.07), V(0.36, -0.36, 0.02), V(0.42, -0.12, 0.05), V(0.38, 0.12, 0.02), V(0.42, 0.42, 0.04), V(0.4, 0.62, 0.016)], 0.1, 3)[0]], 0.014))
    d('c_cream', lambda q: q.blob(V(-0.27, -0.2, 0.055), (0.06, 0.06, 0.055), seg=10, rings=7))
    # one who still applauds, just in case

    def hopeful(w):
        cap('c_cream')(w)
        w.on('c_red', lambda q: q.blob(V(0, -0.1, 0.5), (0.05, 0.02, 0.022), seg=8, rings=5))
    folk('clapping', 'c_blue', 2.78, -1.12, 78, 0.66, skin='skin_b', arms=((-0.02, -0.24, 0.47), (0.03, -0.24, 0.45)), mouth='smile', dress=hopeful)

    def shoulders(w):
        g = w.body @ at_(V(0, 0.02, 0.5), 0, 0.68)
        k = body(w.p, w.g @ g, 'yellow', 'c_blue', hair='hair_b', style='tails', arms=((-0.1, -0.1, 0.3), (0.1, -0.1, 0.3)), pose='sit', nod=40, eyes='shut', skin='skin')
        return k
    x, y = 3.42, -1.62
    f = Fine()
    f.px.box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.98), 0, at_(V(x, y, GZ + GAP), 66))
    f.look(lambda q: q.blob(V(x, y, GZ + 0.3), (0.05,) * 3, seg=6, rings=4))
    p = part('on_the_shoulders', 'c_orange', f)
    body(p, at_(V(x, y, GZ + GAP), 66, 0.94), 'c_orange', 'denim', hair='hair', arms=((-0.08, -0.15, 0.56), (0.08, -0.15, 0.56)), dress=shoulders)
    scr(p, V(x, y, GZ + GAP + 0.98), Z, True)
    anchor(deck_at(x, y), V(x, y, GZ), Z)

    # paper planes, out of page 1 to 6
    def planes(w):
        w.on('paint', lambda q: paper_plane(q, at_(V(0.17, -0.12, 0.62), 20) @ Matrix.Rotation(-0.3, 4, 'X'), 1.2))
    p, w = folk('plane_folder', 'c_red', 1.35, -2.78, 40, 0.52, hair='hair_b', legs='denim', arms=((-0.15, -0.1, 0.4), (0.17, -0.1, 0.58)), mouth='smile', dress=planes)
    q = Shape()
    for dx, dy, t in ((0.32, 0.12, 60), (0.2, -0.32, 200), (0.52, -0.22, 320), (-0.28, -0.3, 110)):
        paper_plane(q, at_(V(1.35 + dx, -2.78 + dy, GZ + GAP + 0.04), t), 1.0)
    deco(p, 'paint', q)
    # the linden, with somebody in it who can see that there are 70 pages to go
    x, y, h = 3.95, -2.85, 1.0
    f = Fine()
    f.px.cyl(V(x, y, GZ + GAP + 0.55), 0.17, 1.1, seg=10)
    f.px.blob(V(x, y, GZ + 1.72), (0.66, 0.66, 0.72), 10, 6)
    f.look(lambda q: q.tube(*K.flowing([V(x, y, GZ + GAP), V(x, y, GZ + 0.12), V(x + 0.03, y, GZ + 0.7), V(x, y + 0.02, GZ + 1.6)], [0.17, 0.11, 0.085, 0.05], 3), seg=10).tube([V(x, y, GZ + 0.75), V(x - 0.3, y - 0.22, GZ + 1.1), V(x - 0.42, y - 0.3, GZ + 1.3)], [0.06, 0.045, 0.03], seg=7).tube([V(x, y, GZ + 0.85), V(x + 0.25, y + 0.2, GZ + 1.3)], [0.05, 0.03], seg=7))
    p = part('linden', 'bark', f)
    core, a, b = Shape(), Shape(), Shape()
    K.foliage([a, b], [(V(x + 0.1, y + 0.1, GZ + 1.85), (0.6, 0.6, 0.55)), (V(x - 0.25, y + 0.2, GZ + 1.55), (0.42, 0.42, 0.36)), (V(x + 0.3, y - 0.18, GZ + 1.5), (0.42, 0.42, 0.36))], 520, 0.1, RND, (0.6, 0.4), core=core)
    deco(p, 'leaf', core)
    decal(deco(p, 'leaf', a))
    decal(deco(p, 'leaf_b', b))
    w = body(p, at_(V(x - 0.36, y - 0.3, GZ + 0.98), -58 + 90, 0.72), 'c_blue', 'leather', hair='hair_d', arms=((-0.05, -0.17, 0.63), (0.05, -0.17, 0.63)), pose='sit')
    w.on('dark', lambda q: [q.cyl(V(s * 0.032, -0.135, 0.637), 0.024, 0.1, axis=Y, seg=9, r2=0.03) for s in (-1, 1)], w.head)
    scr(p, V(x, y, GZ + 2.44), Z, True)
    scr(p, V(x + 0.17, y, GZ + GAP + 0.4), X, False, 0.3)
    anchor(deck_at(x, y), V(x, y, GZ), Z)


def more_public():
    """Who came to earn something, and who came along on a lead."""
    # the ice is soup by now
    x, y = 3.42, -0.42
    p, d = stand('ice_cart', 'c_cream', x, y, (0.5, 0.26), 0.62, lambda q: q.box(V(-0.44, -0.22, 0.17), V(0.44, 0.22, 0.52), 0.02), at=(0.3, 0.0, 0.56), more=(((-0.3, 0.05, 0.56), Z, 0.35),), turn=8)
    d('c_pink', lambda q: q.box(V(-0.47, -0.25, 0.5), V(0.47, 0.25, 0.545), 0.01) and [q.blob(V(-0.4 + 0.114 * k, -0.24, 0.5), (0.057, 0.02, 0.05), seg=8, rings=5) for k in range(8)])
    d('black', lambda q: [K.torus(q, V(a, b, 0.15), 0.13, 0.017, axis=Y, seg=18, ring=5) for a in (-0.27, 0.27) for b in (-0.25, 0.25)])
    d('steel', lambda q: [K.bar(q, V(a, b, 0.02), V(a, b, 0.28), 0.012) for a in (-0.27, 0.27) for b in (-0.25, 0.25)] and [K.bar(q, V(a - 0.13, b, 0.15), V(a + 0.13, b, 0.15), 0.012) for a in (-0.27, 0.27) for b in (-0.25, 0.25)] and [q.cyl(V(a, 0.02, 0.55), 0.085, 0.03, seg=16) for a in (-0.06, 0.13)])
    d('c_red', lambda q: q.cyl(V(-0.06, 0.02, 0.567), 0.07, 0.008, seg=14))
    d('yellow', lambda q: q.cyl(V(0.13, 0.02, 0.567), 0.07, 0.008, seg=14))
    d('wood', lambda q: q.cyl(V(-0.3, -0.12, 0.85), 0.014, 0.66, seg=7))
    for k, m in enumerate(('c_red', 'paint')):        # the parasol
        d(m, lambda q: [q.prism([V(-0.3, -0.12, 1.2), V(-0.3 + 0.42 * math.cos(a), -0.12 + 0.42 * math.sin(a), 1.07), V(-0.3 + 0.42 * math.cos(a + math.pi / 5), -0.12 + 0.42 * math.sin(a + math.pi / 5), 1.07)], V(0, 0, 0.012)) for a in [2 * math.pi * (j + k / 2) / 5 for j in range(5)]])  # noqa: B023
    fr = at_(V(x, y, GZ + GAP), 8)
    text(p, 'c_red', 'IJS', fr @ facing(V(-0.22, -0.2205, 0.36), -Y), None, 0.13, 0.008, 0.004)
    text(p, 'black', 'SOEP', fr @ facing(V(0.16, -0.2205, 0.35), -Y), None, 0.12, 0.008, 0.003)
    d('black', lambda q: K.bar(q, V(-0.36, -0.226, 0.3), V(-0.08, -0.226, 0.42), 0.02, 0.012, side=Z))
    folk('ice_man', 'paint', x + 0.78, y - 0.02, 30, 0.7, legs='c_red', hair='hair', arms=((-0.02, -0.17, 0.6), (0.16, -0.1, 0.38)), tip=-16, nod=10, eyes='shut', dress=cap('c_red', 'paint'))
    # a photographer, waiting for the mayor to stand still. A spider was quicker
    x, y = -2.32, -1.96
    p, d = stand('camera', 'wood_b', x, y, (0.2, 0.2), 0.76, lambda q: [K.bar(q, V(0.2 * math.cos(a), 0.2 * math.sin(a), 0), V(0.02 * math.cos(a), 0.02 * math.sin(a), 0.5), 0.022) for a in (0.5, 2.6, 4.7)] and q.box(V(-0.1, -0.02, 0.5), V(0.1, 0.12, 0.7), 0.01), turn=112, at=(0, -0.02, 0.74))
    d('black', lambda q: q.box(V(-0.08, -0.12, 0.52), V(0.08, 0.0, 0.68), 0.02).blob(V(0, 0.13, 0.66), (0.13, 0.12, 0.1), seg=12, rings=8))
    d('brass', lambda q: q.cyl(V(0, -0.15, 0.6), 0.045, 0.08, axis=Y, seg=14))
    d('glass_d', lambda q: q.cyl(V(0, -0.192, 0.6), 0.034, 0.008, axis=Y, seg=12))
    d('paint', lambda q: [K.bar(q, V(0.02, -0.12, 0.2), V(0.02 + 0.12 * math.cos(a), -0.12 + 0.02 * math.sin(a), 0.2 + 0.12 * math.sin(a)), 0.004) for a in [math.pi * k / 4 for k in range(8)]] and [K.torus(q, V(0.02, -0.12, 0.2), r, 0.0025, axis=Y, seg=8, ring=3) for r in (0.04, 0.075, 0.11)])
    d('black', lambda q: q.blob(V(0.05, -0.125, 0.23), (0.018, 0.012, 0.018), seg=7, rings=5))

    def photographer(w):
        w.on('black', lambda q: q.blob(V(0, -0.06, 0.62), (0.115, 0.13, 0.12), seg=12, rings=8), w.head)
        w.on('c_plum', lambda q: q.box(V(0.14, -0.24, 0.6), V(0.3, -0.2, 0.64), 0.006).box(V(0.205, -0.22, 0.46), V(0.225, -0.2, 0.61), 0))
    g = at_(V(x, y, 0), 112) @ V(0, 0.56, 0)
    folk('photographer', 'grey', g.x, g.y, 112, 0.68, legs='black', hair=None, arms=((-0.1, -0.2, 0.5), (0.21, -0.2, 0.5)), nod=20, dress=photographer)
    # the dog has eaten pages 2 to 5
    x, y = 1.12, -1.92
    p, d = stand('dog', 'wool', x, y, (0.24, 0.17), 0.24, lambda q: K.blend(q, [(V(-0.05, 0.02, 0.08), (0.15, 0.11, 0.08)), (V(0.12, -0.03, 0.07), (0.075, 0.07, 0.06)), (V(0.19, -0.07, 0.045), (0.045, 0.045, 0.035))], 0.035), turn=24, at=(-0.05, 0.02, 0.2))
    d('leather', lambda q: [q.blob(V(0.1, -0.03 + e * 0.07, 0.075), (0.045, 0.02, 0.055), seg=8, rings=5) for e in (-1, 1)] and q.blob(V(-0.08, 0.02, 0.12), (0.075, 0.09, 0.05), seg=10, rings=6).tube([V(-0.18, 0.04, 0.05), V(-0.24, -0.02, 0.03), V(-0.23, -0.1, 0.03)], [0.025, 0.02, 0.012], seg=6))
    d('black', lambda q: q.blob(V(0.23, -0.09, 0.055), (0.014,) * 3, seg=6, rings=4) and [q.box(V(0.155, -0.075 + e * 0.03, 0.095), V(0.18, -0.065 + e * 0.03, 0.1), 0) for e in (-1, 1)])
    d('paint', lambda q: [K.into(q, lambda t: t.box(V(-0.06, -0.045, 0), V(0.06, 0.045, 0.004), 0), at_(V(a, b, 0.004 + 0.002 * i), c)) for i, (a, b, c) in enumerate(((0.32, -0.13, 20), (0.27, -0.2, 70), (0.4, -0.04, -30)))])  # noqa: B023


def left_side():
    """The painter from the canal houses, and what children do with a balloonist's ballast."""
    # the painter, the easel and the girl with the pearl earring
    ex, ey = -3.08, -0.62
    p, d = stand('easel', 'wood', ex, ey, (0.2, 0.2), 0.74, lambda q: [K.bar(q, V(s * 0.16, -0.1, 0), V(s * 0.03, 0.02, 0.8), 0.026) for s in (-1, 1)] and K.bar(q, V(0, 0.2, 0), V(0, 0.02, 0.76), 0.026) and q.box(V(-0.2, -0.09, 0.27), V(0.2, -0.03, 0.3), 0), turn=-58, at=(0.0, 0.01, 0.8))
    cv = at_(V(ex, ey, GZ + GAP), -58) @ Matrix.Translation(V(0, -0.05, 0.3)) @ Matrix.Rotation(math.radians(-9), 4, 'X')
    pt = lambda m, fn, paint=True: (decal if paint else (lambda o: o))(deco(p, m, K.into(Shape(), fn, cv)))  # noqa: E731
    pt('paint', lambda q: q.box(V(-0.19, -0.012, 0), V(0.19, 0.012, 0.46), 0), False)
    pt('dark', lambda q: q.box(V(-0.175, -0.016, 0.015), V(0.175, -0.01, 0.445), 0))
    # what the painter makes of it: the balloon, in the style of the old masters
    pt('bal', lambda q: q.cyl(V(0.02, -0.018, 0.3), 0.105, 0.006, axis=Y, seg=20).prism([V(-0.07, -0.021, 0.24), V(0.11, -0.021, 0.24), V(0.045, -0.021, 0.14), V(-0.005, -0.021, 0.14)], V(0, 0.006, 0)))
    pt('bal_b', lambda q: q.box(V(-0.082, -0.0235, 0.285), V(0.122, -0.021, 0.315), 0))
    pt('wicker', lambda q: q.box(V(-0.005, -0.022, 0.08), V(0.045, -0.016, 0.115), 0))
    pt('spire', lambda q: q.prism([V(-0.17, -0.022, 0.03), V(-0.07, -0.022, 0.03), V(-0.11, -0.022, 0.26)], V(0, 0.005, 0)))

    def painter(w):
        w.hat('black', lambda q: q.blob(V(0.02, 0.01, 0.7), (0.115, 0.11, 0.035), seg=14, rings=6).cyl(V(0.02, 0.01, 0.735), 0.008, 0.03, seg=5))
        w.on('hair', lambda q: q.tube([V(-0.03, -0.09, 0.597), V(0, -0.093, 0.603), V(0.03, -0.09, 0.597)], [0.004, 0.012, 0.004], seg=5), w.head)
        w.on('wood', lambda q: q.cyl(V(0.2, -0.22, 0.4), 0.1, 0.012, axis=V(0.1, -0.4, 1), seg=16))
        for k, m in enumerate(('c_red', 'yellow', 'c_blue', 'c_green')):
            w.on(m, lambda q: q.blob(V(0.2 + 0.06 * math.cos(k * 1.4 + 2), -0.23 + 0.05 * math.sin(k * 1.4 + 2), 0.41), (0.018, 0.018, 0.012), seg=6, rings=4))  # noqa: B023
        w.on('wood_b', lambda q: q.cyl(V(-0.1, -0.32, 0.5), 0.007, 0.24, axis=V(0.1, -1, 0.3), seg=5))
    folk('painter', 'c_cream', ex - 0.68, ey + 0.12, 62, 0.7, legs='denim', hair='grey', style='long', arms=((-0.13, -0.24, 0.47), (0.17, -0.18, 0.4)), dress=painter)

    def pearl(w):
        w.hat('c_blue', lambda q: q.blob(V(0, 0.015, 0.675), (0.095, 0.092, 0.06), seg=14, rings=7))
        w.hat('yellow', lambda q: q.blob(V(0, 0.03, 0.735), (0.055, 0.05, 0.035), seg=10, rings=6).tube([V(0, 0.08, 0.72), V(0.01, 0.13, 0.62), V(0, 0.12, 0.48)], [0.035, 0.032, 0.018], seg=7))
        w.hat('paint', lambda q: [q.blob(V(s * 0.086, -0.005, 0.572), (0.016, 0.016, 0.019), seg=8, rings=6) for s in (-1, 1)])
        w.on('paint', lambda q: K.torus(q, V(0, 0, 0.515), 0.055, 0.016, seg=12, ring=5))
    x, y = -2.5, -0.42
    p, d = stand('girl_with_the_pearl', 'wood_b', x, y, (0.18, 0.18), 0.74, lambda q: q.cyl(V(0, 0, 0.215), 0.13, 0.03, seg=16) and [K.bar(q, V(0.12 * math.cos(a), 0.12 * math.sin(a), 0), V(0.05 * math.cos(a), 0.05 * math.sin(a), 0.21), 0.022) for a in (0.5, 2.6, 4.7)], turn=-52, at=(0, 0.0, 0.74))
    body(p, at_(V(x, y, GZ + GAP + 0.045), -52, 0.88), 'c_orange', 'c_blue', hair=None, arms=((-0.06, -0.14, 0.3), (0.06, -0.14, 0.3)), pose='sit', dress=pearl)
    # ballast makes good castles
    x, y = -3.72, -2.62
    pt = patch(deck_at(x, y), 'sand', x, y, 0.72, 0.68, GZ + 0.004, wob=0.05)
    p, d = stand('sandcastle', 'sand', x, y + 0.1, (0.3, 0.26), 0.8, lambda q: q.lathe([(0.36, 0.0), (0.3, 0.06), (0.22, 0.1)], seg=18).box(V(-0.24, -0.11, 0.05), V(-0.04, 0.11, 0.44), 0.008).box(V(-0.05, -0.1, 0.05), V(0.26, 0.1, 0.24), 0.008).prism([V(-0.05, -0.11, 0.24), V(-0.05, 0.11, 0.24), V(-0.05, 0, 0.36)], V(0.31, 0, 0)).cyl(V(-0.14, 0, 0.56), 0.125, 0.26, seg=4, r2=0.01, smooth=False), at=(0.14, 0.0, 0.35), turn=10)
    d('sand', lambda q: [q.box(V(-0.24 + a, b, 0.43), V(-0.2 + a, b + 0.04, 0.475), 0) for a in (0, 0.16) for b in (-0.11, 0.07)] and [q.blob(V(0.33 * math.cos(a), 0.3 * math.sin(a), 0.06), (0.05, 0.05, 0.05), seg=8, rings=5) for a in (0.4, 1.9, 3.6, 5.1)])
    d('c_red', lambda q: q.blob(V(-0.02, -0.02, 0.76), (0.1, 0.1, 0.12), seg=14, rings=9))
    d('paint', lambda q: K.hoop(q, [(0.1, 0.745), (0.104, 0.745), (0.104, 0.775), (0.1, 0.775)], V(-0.02, -0.02, 0), seg=16))
    d('rope', lambda q: K.bar(q, V(-0.13, 0, 0.62), V(-0.02, -0.02, 0.65), 0.008))
    d('wood_b', lambda q: q.box(V(0.0, -0.104, 0.05), V(0.08, -0.098, 0.18), 0) and [q.box(V(0.13 + 0.07 * k, -0.104, 0.12), V(0.165 + 0.07 * k, -0.098, 0.18), 0) for k in range(2)])

    def spade(w):
        w.on('wood', lambda q: K.bar(q, V(0.14, -0.2, 0.15), V(0.14, -0.13, 0.5), 0.018))
        w.on('c_red', lambda q: q.box(V(0.1, -0.225, 0.02), V(0.18, -0.205, 0.17), 0.008))
    folk('builder', 'yellow', x + 0.62, y - 0.3, -52, 0.5, hair='hair', skin='skin_b', legs='c_blue', arms=((-0.14, -0.1, 0.34), (0.14, -0.14, 0.42)), nod=14, dress=spade)

    def crown(w):
        w.hat('gold', lambda q: K.hoop(q, [(0.08, 0.69), (0.09, 0.69), (0.095, 0.735), (0.085, 0.735)], seg=14) and [q.cyl(V(0.088 * math.cos(a), 0.088 * math.sin(a), 0.75), 0.016, 0.04, r2=0.003, seg=5) for a in [2 * math.pi * k / 6 for k in range(6)]])
    folk('sand_queen', 'c_plum', x - 0.52, y - 0.38, 40, 0.48, hair='hair_d', style='long', legs='c_plum', arms=((-0.17, -0.12, 0.44), (0.12, -0.15, 0.34)), mouth='smile', dress=crown)
    p, d = stand('ballast', 'c_cream', x - 0.3, y + 0.78, (0.26, 0.2), 0.34, lambda q: q.blob(V(-0.11, 0.02, 0.12), (0.13, 0.13, 0.13), seg=12, rings=8).blob(V(0.12, 0.05, 0.11), (0.12, 0.12, 0.12), seg=12, rings=8).blob(V(0.02, -0.02, 0.24), (0.12, 0.11, 0.1), seg=12, rings=8), at=(0.02, -0.02, 0.33))
    d('rope', lambda q: [K.torus(q, V(*c), 0.035, 0.01, axis=ax, seg=10, ring=4) for c, ax in (((-0.11, -0.09, 0.17), Y), ((0.13, -0.06, 0.15), Y), ((0.12, -0.03, 0.26), X))])
    text(p, 'c_red', '7', at_(V(x - 0.3, y + 0.78, GZ + GAP)) @ facing(V(0.02, -0.127, 0.24), -Y), None, 0.1, 0.012, 0.004)
    # the village pump: the water tastes of tea (look under it)
    x, y = 1.9, -3.16
    p, d = stand('pump', 'door', x, y, (0.18, 0.18), 0.72, lambda q: q.box(V(-0.18, -0.18, 0), V(0.18, 0.18, 0.06), 0.012).box(V(-0.09, -0.05, 0.05), V(0.09, 0.13, 0.6), 0.012).box(V(-0.12, -0.08, 0.58), V(0.12, 0.16, 0.64), 0.012).blob(V(0, 0.04, 0.68), (0.06, 0.06, 0.05), seg=10, rings=7), turn=-24, at=(0, 0.04, 0.72))
    d('steel', lambda q: q.tube([V(0, -0.04, 0.42), V(0, -0.14, 0.42), V(0, -0.16, 0.37)], [0.022, 0.022, 0.02], seg=8).tube([V(0.09, 0.04, 0.5), V(0.17, 0.02, 0.52), V(0.2, 0.0, 0.24)], [0.016, 0.014, 0.018], seg=7))
    d('wood_b', lambda q: q.cyl(V(0, -0.2, 0.11), 0.075, 0.13, seg=12, r2=0.09))
    d('leather', lambda q: q.cyl(V(0, -0.2, 0.165), 0.08, 0.014, seg=12).cyl(V(0, -0.16, 0.27), 0.008, 0.2, seg=5))


# ===================================================================== behind the church =====================================================================
def behind():
    # the couple the mayor was going to marry at eleven
    def bride(w):
        w.on('paint', lambda q: q.lathe([(0.02, 0.3), (0.1, 0.32), (0.13, 0.2), (0.21, 0.02), (0.2, 0.0)][::-1], seg=18), Matrix.Identity(4))
        w.hat('paint', lambda q: K.sheet(q, [[V(0.1 * math.cos(a) * (1 + 0.5 * t), 0.02 + 0.1 * abs(math.sin(a)) + 0.1 * t, 0.74 - 0.55 * t) for a in [math.pi * k / 6 for k in range(7)]] for t in (0, 0.25, 0.5, 0.75, 1)], 0.006))
        bouquet(lambda m, fn: w.on(m, fn), V(0, -0.24, 0.38), 1.2, ('c_pink', 'bloom', 'yellow'))
    folk('bride', 'paint', 0.42, 3.08, 164, 0.68, legs='paint', hair='hair_d', style='long', arms=((-0.05, -0.2, 0.4), (0.05, -0.2, 0.4)), tip=-8, dress=bride)

    def groom(w):
        brim('black', 'grey', 0.12, 0.13)(w)
        w.on('paint', lambda q: q.blob(V(0, -0.082, 0.43), (0.045, 0.026, 0.09), seg=8, rings=6))
        w.on('brass', lambda q: q.cyl(V(-0.02, -0.26, 0.5), 0.035, 0.012, axis=V(0, -0.8, 0.6), seg=12))
    folk('groom', 'black', -0.12, 3.1, 184, 0.72, legs='grey', hair='hair', skin='skin_b', arms=((-0.02, -0.24, 0.46), (0.2, -0.02, 0.4)), nod=22, dress=groom)
    p, d = stand('wedding_cake', 'paint', 1.28, 3.05, (0.24, 0.22), 0.88, lambda q: q.cyl(V(0, 0, 0.36), 0.24, 0.03, seg=20).cyl(V(0, 0, 0.18), 0.03, 0.36, seg=8).cyl(V(0, 0, 0.02), 0.13, 0.04, seg=14).cyl(V(0, 0, 0.45), 0.2, 0.15, seg=22).cyl(V(0, 0, 0.59), 0.14, 0.14, seg=20).cyl(V(0, 0, 0.71), 0.085, 0.11, seg=16), turn=180, at=(0.0, 0.0, 0.765))
    d('c_pink', lambda q: [q.blob(V(r * math.cos(a), r * math.sin(a), zz), (0.022, 0.022, 0.022), seg=6, rings=4) for r, zz, n in ((0.2, 0.52, 14), (0.14, 0.655, 10)) for a in [2 * math.pi * k / n for k in range(n)]])
    K.snail(d, 0.34, (-0.02, -0.18, 0.525), 70, 'c_red')

    def flowers(w):
        w.on('wicker', lambda q: q.lathe([(0.05, 0.0), (0.085, 0.09)], V(0.17, -0.12, 0.2), seg=12))
        bouquet(lambda m, fn: w.on(m, fn), V(0.17, -0.12, 0.22), 1.3)
        w.hat('bloom', lambda q: [q.blob(V(0.082 * math.cos(a), 0.01 + 0.08 * math.sin(a), 0.695), (0.022,) * 3, seg=6, rings=4) for a in [2 * math.pi * k / 9 for k in range(9)]])
    folk('flower_girl', 'c_cream', -0.86, 3.12, 200, 0.5, legs='paint', hair='hair_b', style='tails', arms=((-0.16, -0.05, 0.38), (0.17, -0.12, 0.36)), nod=30, tip=14, eyes='shut', dress=flowers)
    # the car they were to leave in has grown over
    x, y = 2.72, 3.12
    p, d = stand('tandem', 'c_teal', x, y, (0.62, 0.17), 0.62, lambda q: [K.bar(q, V(*a), V(*b), 0.026) for a, b in (((-0.46, 0, 0.19), (-0.28, 0, 0.46)), ((-0.46, 0, 0.19), (-0.18, 0, 0.17)), ((-0.18, 0, 0.17), (-0.28, 0, 0.5)), ((-0.18, 0, 0.17), (0.18, 0, 0.17)), ((-0.27, 0, 0.44), (0.4, 0, 0.44)), ((0.18, 0, 0.17), (0.1, 0, 0.5)), ((0.18, 0, 0.17), (0.38, 0, 0.42)), ((0.46, 0, 0.19), (0.36, 0, 0.58)))], turn=180, at=(-0.3, 0, 0.545))
    d('black', lambda q: [K.torus(q, V(a, 0, 0.19), 0.17, 0.018, axis=Y, seg=22, ring=5) for a in (-0.46, 0.46)] and [q.blob(V(a, 0, 0.53), (0.075, 0.045, 0.024), seg=8, rings=5) for a in (-0.3, 0.09)])
    d('steel', lambda q: [q.cyl(V(a, 0, 0.19), 0.03, 0.05, axis=Y, seg=8) for a in (-0.46, 0.46, 0.18, -0.18)] and [q.box(V(a - 0.01, -0.15, 0.58), V(a + 0.01, 0.15, 0.6), 0) for a in (0.35, -0.04)])
    d('steel', lambda q: [K.bar(q, V(a, 0, 0.19), V(a + 0.165 * math.cos(b), 0, 0.19 + 0.165 * math.sin(b)), 0.006) for a in (-0.46, 0.46) for b in [math.pi * k / 4 for k in range(8)]])
    d('paint', lambda q: q.box(V(-0.3, -0.05, 0.62), V(0.3, -0.035, 0.8), 0.006).box(V(-0.27, -0.045, 0.45), V(-0.25, -0.035, 0.64), 0).box(V(0.2, -0.045, 0.45), V(0.22, -0.035, 0.64), 0))
    d('leaf', lambda q: [q.tube(*K.flowing([V(a, 0.03, 0.0), V(a + 0.05, -0.03, 0.18), V(a - 0.03, 0.03, 0.36)], [0.01, 0.009, 0.004], 3), seg=5) for a in (-0.4, 0.42)] and [q.blob(V(a + 0.06 * math.sin(k * 2.1), 0.04 * math.cos(k * 1.7), 0.05 + 0.055 * k), (0.03, 0.02, 0.026), seg=5, rings=4) for a in (-0.4, 0.42) for k in range(7)])
    fr = at_(V(x, y, GZ + GAP), 180)
    text(p, 'c_red', 'NET NIET', fr @ facing(V(0, -0.0505, 0.755), -Y), None, 0.06, 0.006, 0.002, fit=0.5)
    text(p, 'c_red', 'GETROUWD', fr @ facing(V(0, -0.0505, 0.67), -Y), None, 0.06, 0.006, 0.002, fit=0.5)
    # the washing of the choir, and one robe that has not been taken off
    x, y = -3.0, 3.02
    f = Fine()
    f.px.box(V(x - 0.85, y - 0.17, GZ + GAP), V(x + 0.85, y + 0.17, GZ + 0.86), 0)
    f.look(lambda q: [q.cyl(V(x + s * 0.82, y, GZ + GAP + 0.43), 0.03, 0.86, seg=9).box(V(x + s * 0.82 - 0.025, y - 0.15, GZ + 0.8), V(x + s * 0.82 + 0.025, y + 0.15, GZ + 0.84), 0) for s in (-1, 1)])
    p = part('washing', 'wood_b', f)
    q = Shape()
    for s in (-0.12, 0.12):
        q.tube([V(x - 0.82, y + s, GZ + 0.835), V(x, y + s, GZ + 0.79), V(x + 0.82, y + s, GZ + 0.835)], [0.007] * 3, seg=4)
    deco(p, 'rope', q)
    for k, (u, s, m, h) in enumerate(((-0.58, 0.12, 'c_red', 0.44), (-0.2, 0.12, 'c_red', 0.34), (0.18, 0.12, 'c_red', 0.48), (0.55, 0.12, 'c_red', 0.4), (-0.3, -0.12, 'paint', 0.3), (0.3, -0.12, 'c_cream', 0.36))):
        q = Shape()
        w = 0.14
        K.sheet(q, [[V(x + u + a * w * (0.8 + 0.35 * t), y + s + 0.022 * math.sin(a * 6 + k) * (0.3 + t), GZ + 0.8 - h * t) for a in [-1 + j / 3 for j in range(7)]] for t in (0, 0.33, 0.66, 1)], 0.012)
        deco(p, m, q)
        if m == 'c_red':
            deco(p, 'paint', Shape().cyl(V(x + u, y + s, GZ + 0.785), 0.07, 0.03, axis=Y, seg=14))
    scr(p, V(x - 0.6, y, GZ + 0.86), Z, True)
    scr(p, V(x + 0.6, y, GZ + 0.86), Z, False, 0.3)
    anchor(deck_at(x, y), V(x, y, GZ), Z)
    # bushes and a grave that says enough
    for x, y, r, m in ((-4.12, 0.75, 0.3, 'bloom'), (4.18, 2.92, 0.3, 'c_pink'), (4.2, 0.78, 0.26, 'bloom')):
        f = Fine()
        f.px.cyl(V(x, y, GZ + GAP + r * 0.75), r * 0.8, r * 1.5, seg=10)
        a, b, fl = Shape(), Shape(), Shape()
        f.look(lambda q: q.blob(V(x, y, GZ + r * 0.75), (r * 0.85, r * 0.85, r * 0.72), seg=12, rings=8))  # noqa: B023
        p = part('hydrangea', 'leaf', f)
        K.foliage([a, b], [(V(x, y, GZ + r * 0.75), (r, r, r * 0.82))], 130, 0.08, RND, (0.6, 0.4))
        a.bm.faces.ensure_lookup_table()
        decal(deco(p, 'leaf', a))
        decal(deco(p, 'leaf_b', b))
        for k in range(16):
            u, v = RND.uniform(0, 6.28), RND.uniform(0.05, 1.2)
            fl.blob(V(x + r * math.cos(u) * math.sin(v), y + r * math.sin(u) * math.sin(v), GZ + r * 0.75 + r * 0.86 * math.cos(v)), (0.055, 0.055, 0.045), seg=6, rings=4)
        deco(p, m, fl)
        scr(p, V(x, y, GZ + GAP + r * 1.5 + 0.02), Z, True)
        anchor(deck_at(x, y), V(x, y, GZ), Z)
    for k, (x, y, t) in enumerate(((-4.1, 2.0, 74), (3.55, 3.05 - 0.02, 0))[:1]):
        p, d = stand('gravestone', 'rock', x, y, (0.2, 0.17), 0.56, lambda q: q.box(V(-0.2, -0.07, 0), V(0.2, 0.07, 0.36), 0.012).cyl(V(0, 0, 0.36), 0.2, 0.139, axis=Y, seg=22).box(V(-0.25, -0.14, 0), V(0.25, 0.14, 0.05), 0.012), turn=-80 + 14)
        fr = at_(V(x, y, GZ + GAP), -66)
        for j, (tx, h) in enumerate((('HIER RUST', 0.05), ('NIEMAND', 0.06), ('BIJ DIT LAWAAI', 0.034))):
            text(p, 'black', tx, fr @ facing(V(0, -0.0705, 0.42 - 0.095 * j), -Y), None, h, 0.006, 0.002, fit=0.33)
    q = Shape()
    K.tufts(q, [V(RND.uniform(X0 + 0.1, X1 - 0.1), RND.uniform(2.72, Y1 - 0.08), GZ) for _ in range(46)] + [V(RND.uniform(X0 + 0.1, -3.3), RND.uniform(0.4, 3.4), GZ) for _ in range(26)], RND, h=(0.05, 0.12), blades=4)
    decal(deco(deck_at(-3, 3), 'leaf', q))


# ===================================================================== who lives in the soil =====================================================================
def heap(q, w=0.27, h=0.22):
    q.blob(V(0, 0.03, 0.02), (w, 0.2, h), seg=16, rings=8)


def dens():
    zf, yf, yb = 1.39, Y0 + 0.24, Y1 - 0.24
    # as poor as a church mouse, they say
    p, f = den_of[0]
    q, g, d = den(p, 'gold', 'gold', V(f(1.16), yf, zf), 0.28, 0.19, lambda q: heap(q, 0.27, 0.21))
    d('gold', lambda q: [q.cyl(V(RND.uniform(-0.26, 0.26), RND.uniform(-0.16, 0.0), 0.0) + V(0, 0, 1) * 0.012, 0.035, 0.012, axis=V(RND.uniform(-0.3, 0.3), RND.uniform(-0.3, 0.3), 1), seg=10) for _ in range(9)] and [q.cyl(V(0.24 * math.cos(a) * r, -0.17 * abs(math.sin(a)) * r + 0.03, 0.02 + 0.205 * math.sqrt(max(0, 1 - r * r))), 0.034, 0.012, axis=V(math.cos(a) * r, -abs(math.sin(a)) * r, 0.7), seg=10) for a, r in ((0.4, 0.7), (1.0, 0.9), (1.7, 0.75), (2.3, 0.92), (2.8, 0.6), (1.4, 0.45), (0.8, 0.5), (2.0, 0.55))])
    d('g_red', lambda q: q.blob(V(-0.1, -0.13, 0.13), (0.025, 0.02, 0.02), seg=6, rings=4).blob(V(0.17, -0.12, 0.08), (0.022, 0.02, 0.02), seg=6, rings=4))
    mouse(d, at_(V(0.02, -0.0, 0.215), 0, 1.02), arms=((-0.05, -0.08, 0.1), (0.12, -0.05, 0.16)))
    d('paint', lambda q: q.box(V(0.07, -0.085, 0.36), V(0.25, -0.075, 0.48), 0).cyl(V(0.14, -0.07, 0.32), 0.007, 0.16, seg=5))
    text(q, 'c_red', 'ARM', g @ facing(V(0.16, -0.0855, 0.42), -Y), None, 0.075, 0.006, 0.003, fit=0.15)
    q, g, d = den(p, 'collection_box', 'wood_b', V(f(1.88), yf, zf), 0.24, 0.19, lambda q: q.box(V(-0.2, -0.13, 0.0), V(0.2, 0.12, 0.24), 0.012))
    d('brass', lambda q: [q.box(V(a - 0.015, -0.136, 0), V(a + 0.015, 0.126, 0.246), 0) for a in (-0.15, 0.15)] and q.box(V(-0.05, -0.02, 0.238), V(0.05, 0.0, 0.246), 0))
    d('gold', lambda q: q.cyl(V(0, -0.01, 0.262), 0.04, 0.012, axis=Y, seg=12))
    d('paint', lambda q: q.box(V(-0.11, -0.14, 0.07), V(0.11, -0.134, 0.17), 0))
    text(q, 'black', 'NIEUW DAK', g @ facing(V(0, -0.1405, 0.12), -Y), None, 0.045, 0.004, 0.001, fit=0.19)
    mouse(d, at_(V(-0.11, 0.0, 0.24), 16, 0.82), 'fur_b', arms=((-0.05, -0.06, 0.1), (0.1, -0.04, 0.12)))
    mouse(d, at_(V(0.13, 0.02, 0.24), -14, 0.74), 'c_cream')
    # seven sleepers: dormice, who had never slept so well
    p, f = den_of[1]
    k0 = 0
    for i, (u, n) in enumerate(((0.92, 2), (1.55, 3), (2.18, 2))):
        q, g, d = den(p, 'dormice', 'wood', V(f(u), yf, zf), 0.28, 0.19, lambda q: q.box(V(-0.28, -0.13, 0.05), V(0.28, 0.16, 0.1), 0.01).box(V(-0.29, 0.13, 0), V(0.29, 0.17, 0.32), 0.015) and [q.box(V(s * 0.265 - 0.015, -0.13, 0), V(s * 0.265 + 0.015, -0.1, 0.12), 0) for s in (-1, 1)])
        d(('c_blue', 'c_red', 'c_green')[i], lambda q: K.sheet(q, [[V(-0.285 + 0.57 * a / 12, y, z + 0.014 * abs(math.sin(a * math.pi * n / 12))) for a in range(13)] for y, z in ((0.05, 0.16), (-0.05, 0.19), (-0.135, 0.17), (-0.15, 0.06))][::-1], 0.015))  # noqa: B023
        d('paint', lambda q: K.pillow(q, V(0, 0.09, 0.14), (0.54, 0.14, 0.08), n=8))
        for j in range(n):
            x = (j - (n - 1) / 2) * 0.55 / n
            t = draw(d, at_(V(x, 0.05, 0.2), RND.uniform(-12, 12), 0.8))
            t('dorm', lambda q: q.blob(V(0, 0, 0.03), (0.07, 0.065, 0.06), seg=11, rings=7).blob(V(0, -0.06, 0.02), (0.028, 0.03, 0.022), seg=7, rings=5) and [q.blob(V(e * 0.055, 0.02, 0.085), (0.026, 0.014, 0.028), seg=7, rings=5) for e in (-1, 1)])
            t('black', lambda q: [q.box(V(e * 0.028 - 0.013, -0.058, 0.04), V(e * 0.028 + 0.013, -0.05, 0.045), 0) for e in (-1, 1)] and q.blob(V(0, -0.09, 0.025), (0.009,) * 3, seg=6, rings=4))
            if (j + i) % 2 == 0:
                t(('c_plum', 'yellow', 'c_teal')[i], lambda q: q.tube(*K.flowing([V(0, 0.01, 0.07), V(0, 0.03, 0.13), V(0.05, 0.03, 0.15), V(0.1, 0.0, 0.1)], [0.05, 0.036, 0.02, 0.008], 3), seg=8))
            k0 += 1
    q = Shape()
    q.box(V(f(1.55) - 0.36, Y0 - 0.02, 1.27), V(f(1.55) + 0.36, Y0 + 0.01, 1.375), 0.008)
    deco(p, 'wood', q)
    text(p, 'paint', 'ZEVENSLAPERS', V(f(1.55), Y0 - 0.0205, 1.322), -Y, 0.06, 0.006, 0.002, 1.1, fit=0.64)
    # the ground water: why the pump gives tea
    p, f = den_of[2]
    q, g, d = den(p, 'tea_bag', 'leather', V(f(1.06), yf, zf), 0.28, 0.21, lambda q: q.cyl(V(0, 0.0, 0.04), 0.27, 0.08, seg=24), h=0.52)
    d('glass_t', lambda q: q.cyl(V(0, 0, 0.083), 0.255, 0.012, seg=24))
    d('c_cream', lambda q: K.pillow(q, V(0, -0.02, 0.2), (0.28, 0.24, 0.12), K.frame(V(0, 0, 0), X, Z, -Y), n=9))
    d('rope', lambda q: q.tube(*K.flowing([V(0, -0.02, 0.32), V(0.02, -0.01, 0.42), V(0.1, -0.05, 0.47), V(0.17, -0.13, 0.4)], [0.007] * 4, 3), seg=5))
    d('c_green', lambda q: q.box(V(0.13, -0.152, 0.3), V(0.23, -0.144, 0.41), 0))
    text(q, 'paint', '7', g @ facing(V(0.18, -0.1525, 0.355), -Y), None, 0.07, 0.005, 0.003)
    q, g, d = den(p, 'hedgehog', 'fur_b', V(f(1.82), yf, zf), 0.24, 0.19, lambda q: K.blend(q, [(V(0, 0.0, 0.14), (0.11, 0.1, 0.13)), (V(0, -0.05, 0.28), (0.075, 0.07, 0.065)), (V(0, -0.12, 0.265), (0.03, 0.045, 0.027))], 0.04))
    d('hair', lambda q: [q.cyl(V(0, 0.05, 0.2) + n * 0.135, 0.022, 0.1, axis=n, r2=0.002, seg=4) for n in [V(math.cos(a) * math.cos(b), abs(math.sin(a)) * math.cos(b) * 0.9 + 0.12, math.sin(b)).normalized() for b in (-0.35, 0.1, 0.55, 1.0, 1.4) for a in [0.15 + 0.41 * k + 0.2 * (b > 0.3) for k in range(8)]]])
    d('black', lambda q: q.blob(V(0, -0.167, 0.27), (0.014,) * 3, seg=6, rings=4) and [q.blob(V(e * 0.035, -0.108, 0.305), (0.009,) * 3, seg=6, rings=4) for e in (-1, 1)])
    d('fur_b', lambda q: [q.tube([V(e * 0.09, -0.02, 0.18), V(e * 0.06, -0.14, 0.17)], [0.026, 0.02], seg=6) for e in (-1, 1)])
    d('c_teal', lambda q: q.lathe([(0.03, 0.13), (0.045, 0.16), (0.05, 0.21), (0.044, 0.21)], V(0, -0.15, 0), seg=12))
    d('paint', lambda q: q.box(V(0.14, -0.13, 0.12), V(0.26, -0.12, 0.42), 0.004))
    for j, tx in enumerate(('THEE', 'WATER')):
        text(q, 'c_teal', tx, g @ facing(V(0.2, -0.1305, 0.35 - 0.09 * j), -Y), None, 0.05, 0.005, 0.002, fit=0.1)
    # the mayor of the moles opens a bench as well, in half a minute
    p, f = den_of[3]
    q, g, d = den(p, 'mole_mayor', 'mole', V(f(1.3), yb, zf), 0.24, 0.19, lambda q: q.blob(V(0, 0.02, 0.1), (0.06,) * 3, seg=6, rings=4), 180)
    mole(d, at_(V(0, 0.02, 0)), arms=((-0.15, -0.12, 0.27), (0.13, -0.13, 0.2)))
    d('gold', lambda q: K.torus(q, V(0, -0.05, 0.22), 0.1, 0.012, axis=V(0, -1, 0.7), seg=16, ring=5).cyl(V(0, -0.125, 0.15), 0.028, 0.012, axis=Y, seg=10))
    d('black', lambda q: q.cyl(V(0, 0.0, 0.405), 0.1, 0.012, seg=16).cyl(V(0, 0.0, 0.455), 0.065, 0.1, seg=14, r2=0.072))
    d('paint', lambda q: q.box(V(-0.21, -0.15, 0.24), V(-0.13, -0.144, 0.33), 0))
    text(q, 'black', 'KLAAR', g @ facing(V(-0.17, -0.1505, 0.285), -Y), None, 0.03, 0.003, 0.001, fit=0.066)
    q, g, d = den(p, 'worm_bench', 'c_red', V(f(2.12), yb, zf), 0.28, 0.19, lambda q: q.box(V(-0.26, -0.08, 0.1), V(0.26, 0.06, 0.16), 0.006).box(V(-0.26, 0.05, 0.1), V(0.26, 0.08, 0.5), 0.006), 180)
    d('paint', lambda q: q.box(V(-0.22, 0.044, 0.36), V(0.22, 0.052, 0.48), 0) and [q.box(V(s * 0.22 - 0.012, -0.07, 0), V(s * 0.22 + 0.012, 0.07, 0.1), 0) for s in (-1, 1)])
    text(q, 'c_red', 'LUCIFERS', g @ facing(V(0, 0.0435, 0.42), -Y), None, 0.06, 0.004, 0.002, fit=0.34)
    for j, (x, m) in enumerate(((-0.17, 'c_pink'), (0.0, 'snail'), (0.17, 'c_pink'))):
        t = draw(d, at_(V(x, -0.02, 0.16), 12 * (j - 1)))
        t(m, lambda q: q.tube(*K.flowing([V(0, -0.08, -0.08), V(0, -0.075, 0.01), V(0, 0, 0.025), V(0.01, 0.01, 0.1), V(0, -0.015, 0.16)], [0.012, 0.022, 0.025, 0.024, 0.022], 3), seg=8).blob(V(0, -0.015, 0.165), (0.024, 0.024, 0.022), seg=8, rings=5))
        t('black', lambda q: [q.blob(V(e * 0.011, -0.036, 0.172), (0.006,) * 3, seg=5, rings=4) for e in (-1, 1)])
        if j == 1:
            t('c_blue', lambda q: q.cyl(V(0, -0.012, 0.188), 0.032, 0.006, seg=10).cyl(V(0, -0.012, 0.2), 0.02, 0.025, seg=10))


# ===================================================================== the crypt =====================================================================
PX, PY = (-0.76, 0.47, 1.7, 3.03, 4.34), (0.56, 1.95, 3.34)


def ghost_body(q):
    K.loft(q, [[V(r * (1 + 0.1 * math.sin(5 * t) * (z < 0.12)) * math.cos(t), r * 0.8 * (1 + 0.1 * math.sin(5 * t) * (z < 0.12)) * math.sin(t), z) for t in [2 * math.pi * k / 30 for k in range(30)]] for r, z in ((0.15, 0.0), (0.145, 0.1), (0.125, 0.22), (0.12, 0.3), (0.085, 0.4), (0.09, 0.47), (0.075, 0.53), (0.03, 0.565))])


def crypt():
    z, top = BZ, AZ0 - GAP

    def st(name, m, x, y, half, h, look, **k):
        return stand(name, m, x, y, half, h, look, base_at(x, y), z, **k)
    # the brick lining of the soil, with a candle in each niche, and a floor of flagstones
    for i, o, ex, ln, n in ((1, V(BXS[2] - G, CY - G, 0), -X, BXS[2] - G - CX, Y), (2, V(X1, CY - G, 0), -X, X1 - BXS[2] - G, Y), (3, V(CX - G, CY + G, 0), Y, Y1 - CY - G, X)):
        p = den_of[i][0]
        fr = facing(o + ex * ln / 2 + n * 0.001, n)
        q, nq, cd, fl = Shape(), Shape(), Shape(), Shape()
        q.bm.faces.new([q.bm.verts.new(fr @ V(a, b, 0.003)) for a, b in ((-ln / 2, z + 0.01), (ln / 2, z + 0.01), (ln / 2, top - 0.01), (-ln / 2, top - 0.01))])
        decal(deco(p, 'crypt', q))
        bk = Shape()
        K.slates([bk], lambda u, v: (fr @ V(u, v, 0.003), n), lambda v: ln / 2 - 0.02, z + 0.02, top - 0.02, 0.36, 0.125, 0.016, 0.008, (1,), RND)  # noqa: B023
        decal(deco(p, 'crypt_b', bk))
        m = round(ln / 1.1)
        for k in range(m):
            u = -ln / 2 + ln * (k + 0.5) / m
            nq.prism([fr @ V(u + 0.12 * a, b, 0.012) for a, b in [(1, z + 0.36)] + [(math.cos(math.pi * j / 8), z + 0.52 + 0.12 * math.sin(math.pi * j / 8)) for j in range(9)] + [(-1, z + 0.36)]], n * 0.006)
            nq.box(V(u - 0.15, z + 0.33, 0.0), V(u + 0.15, z + 0.36, 0.07), 0.004, fr)
            cd.box(V(u - 0.018, z + 0.36, 0.02), V(u + 0.018, z + 0.45, 0.056), 0, fr)
            fl.blob(fr @ V(u, z + 0.475, 0.038), (0.014, 0.014, 0.026), seg=7, rings=5)
        for m_, s_ in (('dark', nq), ('paint', cd), ('fire', fl)):
            deco(p, m_, s_)
    for (x0, x1, y0, y1), o in BASE.items():
        if y0 == CY and x1 > CX:
            q = Shape()
            K.joints(q, max(x0, CX) + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, BZ, 0.42, 0.42, 0.006)
            decal(deco(o, 'concrete_b', q))
    # the pillars, and between them the arches that carry the churchyard
    for i, (x, y, n) in enumerate([(x, PY[2], Y) for x in PX] + [(PX[4], PY[1], X), (PX[4], PY[0], X)]):
        f = Fine()
        f.px.box(V(x - 0.17, y - 0.17, z + GAP), V(x + 0.17, y + 0.17, top), 0)
        f.look(lambda q: q.cyl(V(x, y, (z + top) / 2), 0.115, top - z - 0.1, seg=16).box(V(x - 0.17, y - 0.17, z + GAP), V(x + 0.17, y + 0.17, z + 0.1), 0.012).lathe([(0.115, top - 0.2), (0.15, top - 0.16), (0.165, top - 0.09)], V(x, y, 0), seg=16).box(V(x - 0.17, y - 0.17, top - 0.09), V(x + 0.17, y + 0.17, top), 0.012))  # noqa: B023
        p = part('pillar', 'crypt', f)
        scr(p, V(x, y, z + 0.5) + n * 0.17, n, True)
        anchor(base_at(x, y), V(x, y, z), Z)
    ar = {}
    for (a, b, along, c) in [(PX[k], PX[k + 1], 'x', PY[2]) for k in range(4)] + [(PY[1], PY[2], 'y', PX[4]), (PY[0], PY[1], 'y', PX[4])]:
        P = (lambda u, w, zz: V(u, w, zz)) if along == 'x' else (lambda u, w, zz: V(w, u, zz))
        m, r = (a + b) / 2, (b - a) / 2 - 0.17
        pts = [P(m + r * math.cos(math.pi * k / 12), c - 0.09, top - 0.02 - 0.24 * (1 - math.sin(math.pi * k / 12))) for k in range(13)]
        q = ar.setdefault(deck_at(*(P(m, c, 0).xy)).name, Shape())
        for u, v in zip(pts, pts[1:]):
            q.prism([u, v, V(v.x, v.y, AZ0 + 0.01), V(u.x, u.y, AZ0 + 0.01)], P(0, 0.18, 0))
    for k, q in ar.items():
        deco(named(k), 'crypt_b', q)
    # the balloon club: they left the tower for this, and took their hobby with them
    p, d = st('club_perch', 'wood_b', -0.14, 2.86, (0.42, 0.17), 0.72, lambda q: q.box(V(-0.42, -0.025, 0.67), V(0.42, 0.025, 0.72), 0.008) and [q.box(V(s * 0.4 - 0.02, -0.02, 0), V(s * 0.4 + 0.02, 0.02, 0.69), 0).box(V(s * 0.4 - 0.025, -0.15, 0), V(s * 0.4 + 0.025, 0.15, 0.04), 0.008) for s in (-1, 1)], turn=180, at=(0.0, 0.0, 0.72))
    for k, (x, w, c) in enumerate(((-0.24, 0, 'c_red'), (0.0, 0.0, 'c_teal'), (0.25, 0.75, 'yellow'))):
        fr = Matrix.Translation(V(x, 0, 0.665)) @ Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Scale(1.12, 4)
        t = batty(d, fr, ('bat', 'fur', 'bat')[k], w)
        t('leather', lambda q: q.blob(V(0, 0.0, 0.232), (0.062, 0.058, 0.032), seg=10, rings=6))
        t(c, lambda q: K.torus(q, V(0, -0.005, 0.158), 0.05, 0.016, seg=12, ring=5))
        t('brass', lambda q: [K.torus(q, V(e * 0.022, -0.062, 0.232), 0.017, 0.005, axis=Y, seg=8, ring=4) for e in (-1, 1)])
    p, d = st('club_board', 'dark', 1.06, 2.92, (0.24, 0.17), 0.74, lambda q: q.box(V(-0.25, -0.03, 0.22), V(0.25, 0.0, 0.74), 0.01) and [K.bar(q, V(s * 0.2, 0.0, 0.0), V(s * 0.16, -0.01, 0.5), 0.026) for s in (-1, 1)] and K.bar(q, V(0, 0.16, 0), V(0, 0, 0.6), 0.026), turn=180)
    fr = at_(V(1.06, 2.92, z + GAP), 180)
    text(p, 'paint', 'LES 1', fr @ facing(V(0, -0.0305, 0.66), -Y), None, 0.05, 0.005, 0.002)
    text(p, 'yellow', 'OP = NEER', fr @ facing(V(0, -0.0305, 0.55), -Y), None, 0.07, 0.005, 0.002, fit=0.42)
    d('c_red', lambda q: q.cyl(V(0.1, -0.034, 0.34), 0.07, 0.006, axis=Y, seg=16).prism([V(0.04, -0.037, 0.37), V(0.16, -0.037, 0.37), V(0.12, -0.037, 0.44), V(0.08, -0.037, 0.44)], V(0, 0.006, 0)), True)
    d('paint', lambda q: q.box(V(0.085, -0.037, 0.455), V(0.115, -0.031, 0.48), 0) and K.bar(q, V(-0.1, -0.034, 0.44), V(-0.1, -0.034, 0.31), 0.012, side=X) and q.prism([V(-0.13, -0.037, 0.33), V(-0.07, -0.037, 0.33), V(-0.1, -0.037, 0.28)], V(0, 0.006, 0)), True)
    p, d = st('sewing_table', 'wood', 2.36, 2.84, (0.36, 0.2), 0.62, lambda q: q.box(V(-0.36, -0.18, 0.3), V(0.36, 0.18, 0.335), 0.008) and [q.box(V(a * 0.32 - 0.018, b * 0.14 - 0.018, 0), V(a * 0.32 + 0.018, b * 0.14 + 0.018, 0.31), 0) for a in (-1, 1) for b in (-1, 1)], turn=180, at=(0.22, 0.0, 0.6))
    d('black', lambda q: q.box(V(0.09, -0.06, 0.335), V(0.33, 0.06, 0.36), 0.006).box(V(0.27, -0.03, 0.35), V(0.33, 0.03, 0.56), 0.012).box(V(0.1, -0.028, 0.5), V(0.33, 0.028, 0.57), 0.016).box(V(0.12, -0.02, 0.4), V(0.15, 0.02, 0.51), 0).cyl(V(0.35, 0, 0.53), 0.045, 0.02, axis=X, seg=14))
    d('gold', lambda q: q.box(V(0.16, -0.0305, 0.525), V(0.26, -0.028, 0.545), 0))
    d('c_orange', lambda q: K.sheet(q, [[V(-0.34 + 0.055 * a, y, zz + 0.012 * math.sin(a * 1.3 + y * 20)) for a in range(9)] for y, zz in ((0.1, 0.36), (-0.02, 0.385), (-0.12, 0.365), (-0.195, 0.35), (-0.215, 0.2), (-0.21, 0.06))][::-1], 0.012))
    d('c_cream', lambda q: K.sheet(q, [[V(-0.2 + 0.05 * a, y, zz + 0.012 * math.sin(a * 1.3 + 2.6 + y * 20)) for a in range(3)] for y, zz in ((0.1, 0.366), (-0.02, 0.391), (-0.12, 0.371), (-0.201, 0.354), (-0.221, 0.2), (-0.216, 0.06))][::-1], 0.012))
    t = batty(d, at_(V(-0.14, 0.05, 0.36), 10, 0.95), 'bat', 0.7)
    t('brass', lambda q: [K.torus(q, V(e * 0.022, -0.066, 0.218), 0.019, 0.004, axis=Y, seg=10, ring=4) for e in (-1, 1)])
    p, d = st('test_flight', 'wicker', 3.7, 2.78, (0.2, 0.2), 0.74, lambda q: q.box(V(-0.1, -0.1, 0.0), V(0.1, 0.1, 0.13), 0.012), turn=165, at=(0, 0, 0.74))
    d('c_pink', lambda q: q.blob(V(0, 0, 0.52), (0.2, 0.2, 0.22), seg=20, rings=13).cyl(V(0, 0, 0.32), 0.085, 0.08, r2=0.13, seg=14))
    small_balloon(d, 0.2, 0.52, 'yellow')
    batty(d, at_(V(0, 0, 0.03), 0, 0.62), 'fur', 0.8)
    # everybody has one, they say in Dutch: a skeleton in the cupboard. This one has been knitting
    x, y = 3.86, 1.2
    p, d = st('cupboard', 'wood', x, y, (0.2, 0.26), 0.74, lambda q: q.box(V(-0.24, 0.12, 0), V(0.24, 0.16, 0.72), 0).box(V(-0.26, -0.14, 0.0), V(0.26, 0.16, 0.05), 0.006).box(V(-0.26, -0.14, 0.69), V(0.26, 0.16, 0.74), 0.006).box(V(-0.26, -0.14, 0.04), V(-0.22, 0.16, 0.71), 0).box(V(0.22, -0.14, 0.04), V(0.26, 0.16, 0.71), 0), turn=90, at=(0, 0.0, 0.74))
    d('wood_b', lambda q: [K.into(q, lambda t: t.box(V(0, -0.012, 0.05), V(0.23, 0.012, 0.69), 0.006), at_(V(s * 0.25, -0.14, 0), -68 if s > 0 else 180 + 68)) for s in (-1, 1)])  # noqa: B023
    bone = lambda q: (q.blob(V(0, -0.02, 0.62), (0.068, 0.07, 0.072), seg=12, rings=8).box(V(-0.035, -0.075, 0.54), V(0.035, -0.01, 0.575), 0.008).cyl(V(0, 0.0, 0.42), 0.016, 0.26, seg=7).box(V(-0.06, -0.03, 0.27), V(0.06, 0.02, 0.32), 0.012),  # noqa: E731
                      [K.torus(q, V(0, -0.01, 0.38 + 0.045 * k), 0.066 - 0.005 * abs(1 - k), 0.009, seg=12, ring=4) for k in range(3)], [q.tube([V(s * 0.05, 0, 0.29), V(s * 0.06, -0.03, 0.17), V(s * 0.055, 0, 0.06)], [0.016, 0.014, 0.014], seg=6) for s in (-1, 1)],
                      q.tube([V(-0.07, 0, 0.49), V(-0.12, -0.05, 0.4), V(-0.05, -0.14, 0.42)], [0.013] * 3, seg=6).tube([V(0.07, 0, 0.49), V(0.17, -0.06, 0.53), V(0.17, -0.12, 0.65)], [0.013] * 3, seg=6), [K.bar(q, V(0.17, -0.12, 0.64), V(0.14 + 0.022 * k, -0.13, 0.71), 0.01) for k in range(4)])
    k9 = Matrix.Scale(0.9, 4)
    d('paint', lambda q: K.into(q, bone, k9))
    d('black', lambda q: K.into(q, lambda q: [q.blob(V(e * 0.027, -0.083, 0.625), (0.019, 0.012, 0.021), seg=8, rings=5) for e in (-1, 1)] and [q.box(V(-0.028 + 0.016 * k, -0.078, 0.545), V(-0.025 + 0.016 * k, -0.074, 0.57), 0) for k in range(4)], k9))
    d('c_red', lambda q: K.into(q, lambda q: K.torus(q, V(0, -0.005, 0.515), 0.052, 0.022, seg=12, ring=6).box(V(-0.055, -0.085, 0.3), V(-0.0, -0.065, 0.51), 0.006), k9))
    # what the church keeps cool: wine, and somebody who counts it
    p, d = st('wine', 'wood', -0.5, 1.12, (0.2, 0.36), 0.56, lambda q: [q.cyl(V(0.0, yy, zz), 0.155, 0.36, axis=X, seg=18) for yy, zz in ((-0.17, 0.165), (0.17, 0.165), (0.0, 0.42))], at=(0.0, 0.0, 0.575))
    d('steel', lambda q: [K.torus(q, V(a, yy, zz), 0.155, 0.009, axis=X, seg=20, ring=4) for yy, zz in ((-0.17, 0.165), (0.17, 0.165), (0.0, 0.42)) for a in (-0.11, 0.11)])
    d('brass', lambda q: [q.cyl(V(0.2, yy, zz - 0.09), 0.014, 0.07, axis=X, seg=8) for yy, zz in ((-0.17, 0.165), (0.17, 0.165), (0.0, 0.42))])
    text(p, 'paint', 'MISWIJN', V(-0.5 + 0.1805, 1.12, z + GAP + 0.44), X, 0.05, 0.006, 0.002, fit=0.24)
    p, d = st('taster', 'mouse', 0.32, 1.2, (0.17, 0.17), 0.36, lambda q: q.blob(V(0, 0, 0.05), (0.05,) * 3, seg=6, rings=4), turn=140)
    mouse(d, at_(V(0, 0, 0), 0, 1.35), arms=((-0.075, -0.05, 0.09), (0.09, -0.07, 0.15)))
    d('g_red', lambda q: q.lathe([(0.028, 0.23), (0.038, 0.27), (0.034, 0.27)], V(0.13, -0.11, 0), seg=10))
    d('glass', lambda q: q.lathe([(0.03, 0.14), (0.006, 0.15), (0.006, 0.2), (0.035, 0.23), (0.042, 0.29), (0.038, 0.29)], V(0.13, -0.11, 0), seg=10))
    # and at the very bottom the previous mayor, who is nearly done
    x, y = 2.1, 1.36
    hx, hy, h, t = 0.62, 0.3, 0.4, 0.07
    f = Fine()
    o = V(x, y, z + GAP)
    f.box(o + V(-hx, -hy, 0), o + V(hx, hy, 0.14), 0.01, step=0.3)
    for a, b, c, d_ in ((-hx + 0.03, hx - 0.03, -hy + 0.02, -hy + 0.02 + t), (-hx + 0.03, hx - 0.03, hy - 0.02 - t, hy - 0.02), (-hx + 0.03, -hx + 0.03 + t, -hy + 0.022 + t, hy - 0.022 - t), (hx - 0.03 - t, hx - 0.03, -hy + 0.022 + t, hy - 0.022 - t)):
        f.box(o + V(a, c, 0.134), o + V(b, d_, h), 0.004, step=0.3)
    p = part('tomb', 'stone', f)
    q = Shape()
    for s in (-1, 1):
        for k in range(5):
            u = -0.44 + 0.22 * k
            q.prism([o + V(u + 0.07 * a, s * (hy - 0.02), b) for a, b in [(1, 0.13)] + [(math.cos(math.pi * j / 6), 0.25 + 0.07 * math.sin(math.pi * j / 6)) for j in range(7)] + [(-1, 0.13)]], V(0, s * 0.006, 0))
    deco(p, 'rock_b', q)
    scr(p, o + V(0.03 - hx, 0, 0.21), -X, True)
    scr(p, o + V(-0.47, 0.02 - hy, 0.21), -Y, False, 0.3)
    anchor(base_at(x, y), V(x - 0.2, y, z), Z)
    anchor(p, o + V(0.18, 0, 0.14), Z)
    gz = o.z + 0.14 + GAP
    f = Fine()
    f.px.box(V(x - 0.1, y - 0.165, gz), V(x + 0.47, y + 0.165, o.z + h), 0)
    # he lies propped up on a pillow; what he has to say takes a while
    lie = Matrix.Translation(V(x - 0.02, y, gz + 0.075)) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Rotation(math.radians(-70), 4, 'X') @ Matrix.Scale(0.72, 4)
    f.look(lambda q: K.into(q, ghost_body, lie))
    p = part('previous_mayor', 'ghost', f)
    dd = lambda m, fn: deco(p, m, K.into(Shape(), fn, lie))  # noqa: E731
    dd('black', lambda q: [q.blob(V(e * 0.034, -0.068, 0.48), (0.012, 0.008, 0.016), seg=7, rings=5) for e in (-1, 1)] and q.blob(V(0, -0.066, 0.425), (0.024, 0.01, 0.022), seg=9, rings=5) and q.cyl(V(0, 0.0, 0.55), 0.13, 0.012, seg=16).cyl(V(0, 0, 0.6), 0.075, 0.1, seg=14))
    dd('gold', lambda q: K.torus(q, V(0, -0.02, 0.31), 0.13, 0.013, axis=V(0, -1, 1.2), seg=16, ring=5))
    dd('ghost', lambda q: [q.tube([V(s * 0.1, -0.02, 0.32), V(s * 0.2, -0.1, 0.3), V(s * 0.12, -0.19, 0.31)], [0.04, 0.035, 0.03], seg=7) for s in (-1, 1)])
    dd('paint', lambda q: q.box(V(-0.12, -0.23, 0.22), V(0.12, -0.222, 0.42), 0))
    scr(p, V(x + 0.18, y, o.z + h), Z, True)
    lz = z + GAP + h + GAP
    f = Fine()
    f.px.box(V(x - hx, y - hy, lz), V(x + hx, y + hy, lz + 0.22), 0)
    f.look(lambda q: q.box(V(x - hx, y - hy, lz), V(x + hx, y + hy, lz + 0.07), 0.012))
    p = part('stone_knight', 'stone', f)
    kn = Matrix.Translation(V(x + 0.5, y, lz + 0.13)) @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(180), 4, 'Z')
    kn = K.frame(V(x - 0.5, y, lz + 0.135), Y, -Z, X)
    kk = lambda m, fn: deco(p, m, K.into(Shape(), fn, kn))  # noqa: E731
    kk('stone', lambda q: K.blend(q, [(V(0, 0, 0.5), (0.13, 0.075, 0.17)), (V(0, 0, 0.28), (0.1, 0.07, 0.2)), (V(0, -0.01, 0.76), (0.085, 0.085, 0.1))], 0.04) and [q.tube([V(s * 0.06, 0, 0.26), V(s * 0.06, 0, 0.02)], [0.055, 0.045], seg=8).blob(V(s * 0.06, -0.05, 0.015), (0.045, 0.075, 0.03), seg=8, rings=5) for s in (-1, 1)] and [q.tube([V(s * 0.12, 0, 0.6), V(s * 0.23, -0.03, 0.62), V(s * 0.1, -0.02, 0.76)], [0.042, 0.038, 0.03], seg=7) for s in (-1, 1)])
    kk('rock_b', lambda q: [q.box(V(s * 0.035 - 0.02, -0.1, 0.775), V(s * 0.035 + 0.02, -0.088, 0.783), 0) for s in (-1, 1)] and q.box(V(-0.025, -0.095, 0.7), V(0.025, -0.08, 0.708), 0).cyl(V(0, -0.055, 0.32), 0.012, 0.5, axis=Z, seg=6).box(V(-0.07, -0.07, 0.52), V(0.07, -0.045, 0.545), 0))
    scr(p, V(x + 0.02, y, lz + 0.22), Z, True)
    text(p, 'rock_b', 'DE VORIGE SPREEKT NOG', V(x, y + hy + 0.0005, lz + 0.035), Y, 0.045, 0.006, 0.002, fit=1.0)


foundation()
upside_down()
soils()
deck()
SPIRE_TOP = tower()
nave()
balloon()
lettering()
plasters()
TUB = basket()
rigging()
crew(TUB)
hot_air()
in_the_tower()
in_the_church()
under_the_roof()
the_speech()
public()
more_public()
left_side()
behind()
dens()
crypt()

K.fewer_shades(K.FAMILIES)
B.join()
if os.environ.get('NOBAKE') is None:      # NOBAKE=1: a look at the shapes, in seconds
    print('faces nobody sees:', K.cull_hidden())
    K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.09, base=0.95, decal_ao=0.25, grain={'concrete': ((1.4, 1.4, 1.4), 0.12), 'brick': ((3, 3, 14), 0.12), 'wood': ((9, 9, 1.5), 0.12)})
    print('meshes saved:', K.mix_colours(ROOT, 'balloon'))
B.save(ROOT, 'balloon')
