"""The burger for Unscrew's realism mode. It takes the place of the 3D view's burger (genBurger): a double cheeseburger on a picnic rug, in
the hands of ants. They have a mine in the lower patty, a safe in the upper one, a banquet under the bun and a snail for a getaway car.

Nothing is static: the rug, the lawn and the nest under it come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/burger.blend and exports games/unscrew/real/burger.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/burger.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * the burger comes apart from the top: flag > bun > banquet > toast > bacon > cheese > patty > tomato > cheese > patty > lettuce > bun > board;
  * a layer's hidden screws lie under the next one, its visible ones point away from the middle;
  * what stands on the rug points up, or away from the burger; then rug > lawn > soil.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, bx, decal, place, at_, facing, span, soft  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1904)
PI = math.pi
D2R = PI / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'bun': ('#f3b765', 0.38), 'crumb': ('#fbe6b8', 0.95), 'toast': ('#e2ac62', 0.9), 'seed': ('#fdf1cf', 0.5),
    'patty': ('#7a4427', 0.62), 'patty_b': ('#4f2a1a', 0.7), 'cheese': ('#ffb62e', 0.35), 'lettuce': ('#8ccb45', 0.5), 'lettuce_b': ('#d3ec9c', 0.55),
    'tomato': ('#dc3a28', 0.25), 'tomato_b': ('#f2705a', 0.35), 'pip': ('#f8d98a', 0.4), 'bacon': ('#b23a2c', 0.4), 'bacon_b': ('#f6cda6', 0.4), 'pickle': ('#7fa03a', 0.35), 'pickle_b': ('#c9d982', 0.4), 'onion': ('#f6eaf4', 0.35), 'onion_b': ('#a85a9c', 0.4),
    'sauce': ('#d9301f', 0.2), 'mayo': ('#fff3cf', 0.3), 'olive': ('#8a9c3c', 0.25), 'stick': ('#dcb77c', 0.8),
    'paper': ('#fbf6ea', 0.85), 'print': ('#d8402f', 0.8), 'board': ('#c08a52', 0.75), 'board_b': ('#8f5f35', 0.8),
    'rug': ('#fdf8ee', 0.95), 'rug_b': ('#d63a34', 0.95), 'rug_c': ('#ec9a92', 0.95),
    'grass': ('#86b84a', 0.95), 'grass_b': ('#6c9f38', 0.95), 'grass_c': ('#a9d066', 0.95), 'daisy': ('#ffffff', 0.8), 'yolk': ('#f7c531', 0.7),
    'soil': ('#8d6244', 0.95), 'soil_b': ('#775036', 0.95), 'soil_c': ('#a67a57', 0.95), 'rock': ('#9a9086', 0.9), 'rock_b': ('#bcb2a6', 0.9),
    'ant': ('#8a3524', 0.4), 'ant_b': ('#2f2a30', 0.4), 'white': ('#fffdf7', 0.45), 'black': ('#221f24', 0.35), 'mask': ('#2b2a33', 0.7), 'helmet': ('#f7c531', 0.35), 'lamp': ('#fff0b8', 0.4, 0, 1.0),
    'cloth': ('#3f83b8', 0.9), 'cloth_b': ('#f0a63c', 0.9), 'red': ('#d8402f', 0.4), 'gold': ('#e6b547', 0.28, 0.75), 'steel': ('#ccd3d8', 0.25, 0.7), 'iron': ('#565d68', 0.45, 0.45), 'wood': ('#d0a066', 0.8), 'wood_b': ('#9a6c3f', 0.85),
    'carton': ('#d8402f', 0.65), 'fry': ('#f7cf66', 0.6), 'cup': ('#d8402f', 0.5), 'lid': ('#f4f6f5', 0.3), 'straw': ('#fdfdfb', 0.35), 'cola': ('#4a2418', 0.15),
    'snail': ('#d9b98c', 0.4), 'shell': ('#c8743f', 0.35), 'shell_b': ('#f0c990', 0.4), 'larva': ('#fdf3dc', 0.5), 'worm': ('#ee9a90', 0.45), 'cricket': ('#6f9c3c', 0.45), 'plan': ('#33506e', 0.8), 'jam': ('#a8234a', 0.25), 'glass': ('#d3ecf0', 0.05, 0.1, 0, 0.26), 'lens': ('#2a3140', 0.1, 0.2),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    k.setdefault('gap', 0.007)
    return K.thing(B, *a, **k)


# ===================================================================== the plan =====================================================================
C = V(0, 0.35, 0)                                 # the middle of the burger
GX, GY = 3.9, 3.25
G0, G1, U0, U1, M0, M1 = 0.25, 1.17, 1.177, 1.32, 1.327, 1.467     # soil, turf, rug
RX, RY0, RY1 = 3.4, -2.65, 2.55
TZ = M1 + 0.007                                   # what stands on the rug
e_ = 0.004
FRONT = -60 * D2R                                 # where the camera starts
BZ0, BZ1, BR = TZ, 1.77, 2.32                     # the board
# the layers: underside and top
BUN = (1.777, 2.55)
SLA = (2.557, 2.715)
PA1 = (2.722, 3.25)
CH1 = (3.257, 3.4)
TOM = (3.407, 3.6)
PA2 = (3.607, 4.08)
CH2 = (4.087, 4.23)
BAC = (4.237, 4.4)
TOA = (4.407, 4.6)
DOME = 4.607
SOIL, TURF, RUG = {}, {}, {}
PLAN, STORE, NURSERY, CONCERT = (0.5, 3.4, 0.34, 1.03), (0.45, 3.4, 0.34, 1.03), (0.35, 2.75, 0.34, 1.03), (0.5, 3.3, 0.34, 1.03)     # burrows: along the face, and in height


def E(a):
    return V(math.cos(a), math.sin(a), 0)


def P(a, r, z):
    return C + E(a) * r + Z * z


def split(a0, a1, n, gap, r):
    """n pieces from a0 to a1 with a gap between them, in units at radius r."""
    s = (a1 - a0) / n
    g = gap / 2 / r
    return [(a0 + k * s + g, a0 + (k + 1) * s - g) for k in range(n)]


def adiff(a, b):
    return abs((a - b + PI) % (2 * PI) - PI)


def away(a0, a1, seams, k=0):
    """The angle between a0 and a1 that lies the furthest from the seams of what covers it; k: the next best, well apart."""
    m = (a1 - a0) * 0.16
    c = [a0 + m + (a1 - a0 - 2 * m) * i / 40 for i in range(41)]
    out = []
    for _ in range(k + 1):
        q = [a for a in c if all(abs(a - b) > (a1 - a0) * 0.33 for b in out)] or c
        out.append(max(q, key=lambda a: min([adiff(a, s) for s in seams] + [0.5]) - 0.01 * abs(a - (a0 + a1) / 2)))
    return out[k]


def ends(ps):
    return [x for p in ps for x in p]


def rough(p, k, amp, seed=0.0):
    """A bumpy offset for a point: two sizes of lumps."""
    q = p * k + V(seed, seed * 0.7, 0)
    return amp * (noise.noise(q) + 0.5 * noise.noise(q * 2.3))


def place_into(q, fn, m):
    """Draws fn moved by m into q."""
    s = Shape()
    fn(s)
    place(s, m)
    me = bpy.data.meshes.new('tmp')
    s.bm.to_mesh(me)
    s.bm.free()
    q.bm.from_mesh(me)
    bpy.data.meshes.remove(me)


# ===================================================================== the ants =====================================================================
HANDS = ((-0.17, -0.12, 0.27), (0.17, -0.12, 0.27))


def ant_body(q, hands=HANDS, low=((-0.15, -0.09, 0.17), (0.15, -0.09, 0.17)), legs=True, stripe=None):
    """An ant on its hind legs, looking to -y, with four arms: 0.54 high."""
    q.blob(V(0, 0.07, 0.165), (0.1, 0.115, 0.13), seg=12, rings=8)
    q.blob(V(0, 0.005, 0.305), (0.06, 0.056, 0.075), seg=9, rings=6)
    q.blob(V(0, -0.025, 0.445), (0.1, 0.088, 0.088), seg=14, rings=9)
    for s in (-1, 1):
        q.tube([V(s * 0.05, -0.07, 0.5), V(s * 0.105, -0.12, 0.565), V(s * 0.15, -0.17, 0.555)], [0.011, 0.01, 0.009], seg=5).blob(V(s * 0.155, -0.175, 0.553), (0.02,) * 3, seg=6, rings=4)
        if legs:
            q.tube([V(s * 0.045, 0.01, 0.25), V(s * 0.12, -0.015, 0.15), V(s * 0.095, -0.03, 0.0)], [0.017, 0.016, 0.014], seg=5).blob(V(s * 0.095, -0.05, 0.014), (0.024, 0.04, 0.015), seg=6, rings=4)
    for hs, z in ((hands, 0.33), (low, 0.285)):
        for s, h in zip((-1, 1), hs):
            h = V(*h)
            o = V(s * 0.045, -0.01, z)
            m = (o + h) / 2 + V(s * 0.045, 0.01, -0.02)
            q.tube([o, m, h], [0.015, 0.014, 0.013], seg=5).blob(h, (0.02,) * 3, seg=6, rings=4)
    return q


def ant_face(d, shut=False, mask=False, eyes='white'):
    if mask:
        d('mask', lambda q: q.lathe([(0.062, 0.426), (0.1, 0.44), (0.104, 0.465), (0.096, 0.487), (0.05, 0.495)], V(0, -0.025, 0), seg=14).tube([V(0.02, 0.07, 0.46), V(0.05, 0.13, 0.44), V(0.09, 0.15, 0.4)], [0.014, 0.02, 0.012], seg=5))
    if shut:
        d('black', lambda q: [q.tube([V(s * 0.04 - 0.022, -0.108, 0.462), V(s * 0.04, -0.118, 0.452), V(s * 0.04 + 0.022, -0.108, 0.462)], [0.006] * 3, seg=4) for s in (-1, 1)])
        return
    d(eyes, lambda q: [q.blob(V(s * 0.041, -0.098, 0.462), (0.033, 0.02, 0.038), seg=8, rings=6) for s in (-1, 1)])
    d('black', lambda q: [q.blob(V(s * 0.036, -0.116, 0.459), (0.015, 0.008, 0.019), seg=6, rings=4) for s in (-1, 1)])


def hat(d, kind, m='red'):
    """Something on an ant's head; returns how high the screw sits."""
    if kind == 'helmet':
        d('helmet', lambda q: q.lathe([(0.128, 0.488), (0.128, 0.497), (0.104, 0.502), (0.1, 0.54), (0.075, 0.575), (0.0, 0.59)], V(0, -0.02, 0), seg=14))
        d('lamp', lambda q: q.cyl(V(0, -0.125, 0.53), 0.024, 0.03, axis=Y, seg=8))
        return 0.588
    if kind == 'cap':
        d(m, lambda q: q.lathe([(0.1, 0.49), (0.102, 0.53), (0.07, 0.563), (0.0, 0.575)], V(0, -0.015, 0), seg=12).box(V(-0.07, -0.18, 0.49), V(0.07, -0.08, 0.505), 0.006))
        return 0.573
    if kind == 'top':
        d('black', lambda q: q.lathe([(0.14, 0.505), (0.14, 0.52), (0.082, 0.525), (0.088, 0.66), (0.0, 0.66)], V(0, -0.02, 0), seg=14))
        d(m, lambda q: q.cyl(V(0, -0.02, 0.545), 0.087, 0.035, seg=14))
        return 0.66
    if kind == 'crown':
        d('gold', lambda q: [q.cyl(V(0, -0.02, 0.545), 0.08, 0.05, seg=14)] + [q.cyl(V(0.07 * math.cos(a), -0.02 + 0.07 * math.sin(a), 0.59), 0.024, 0.06, r2=0.003, seg=5) for a in span(0, 2 * PI, 6)[:-1]])
        return 0.572
    if kind == 'chef':
        d('white', lambda q: q.cyl(V(0, -0.02, 0.55), 0.075, 0.08, seg=12).blob(V(0, -0.02, 0.61), (0.115, 0.115, 0.05), seg=12, rings=6))
        return 0.657
    if kind == 'scarf':
        d(m, lambda q: q.blob(V(0, -0.0, 0.467), (0.107, 0.09, 0.09), seg=12, rings=8).blob(V(0, -0.075, 0.352), (0.035, 0.025, 0.02), seg=6, rings=4))
        return 0.555
    return 0.532


def ant(name, c, turn=0.0, m='ant', kind=None, hands=HANDS, low=((-0.15, -0.09, 0.17), (0.15, -0.09, 0.17)), host=None, mc=0.0, size=1.0, hm='red', extra=None, mask=False, shut=False, legs=True, front=None):
    """An ant as a part, with its screw on top of the head or the hat. front: (y, z) puts it on something it holds in front instead."""
    box = []

    def look(q):
        place_into(q, lambda s: ant_body(s, hands, low, legs), Matrix.Scale(size, 4))
    H = {'helmet': 0.588, 'cap': 0.573, 'top': 0.66, 'crown': 0.572, 'chef': 0.657, 'scarf': 0.555}.get(kind, 0.532) * size
    k = {'at': (0, front[0], front[1]), 'n': -Y} if front else {'at': (0, -0.015 * size, H)}
    p, d0 = thing(name, m, c, (0.166, 0.17 if not front else -front[0]), H, look, host, turn, mc, **k)

    def d(m2, fn, paint=False):
        return d0(m2, lambda q: place_into(q, fn, Matrix.Scale(size, 4)), paint)
    hat(d, kind, hm)
    ant_face(d, shut, mask)
    if extra:
        extra(d)
    return p, d


def sack(q, o, r):
    q.blob(V(*o), (r, r, r * 0.95), seg=10, rings=7).cyl(V(o[0], o[1], o[2] + r), r * 0.22, r * 0.5, r2=r * 0.4, seg=8)


# ===================================================================== lawn and soil =====================================================================
def turf_at(x, y):
    return TURF[0 if x < -1.2 else 1 if x < 1.2 else 2, int(y > 0.1)]


def rug_at(x, y):
    return RUG[int(x > 0), int(y > -0.05)]


def ground():
    for i, (x0, x1) in enumerate(((-GX, -e_), (e_, GX))):
        for j, (y0, y1) in enumerate(((-GY, -e_), (e_, GY))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            side, hole = {(0, 0): (0, PLAN), (1, 0): (0, STORE), (1, 1): (1, NURSERY), (0, 1): (2, CONCERT)}[i, j]
            f = Fine()
            K.hollow(f, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], side, G0, G1, *hole, 0.8, 0.055, True)
            s = part('soil', 'soil', f)
            SOIL[i, j] = s
            u0, u1 = hole[:2]
            if side == 2:
                u0, u1 = x1 - x0 - u1, x1 - x0 - u0
            sk = lambda u, z: u0 - 0.1 < u < u1 + 0.1  # noqa: B023, E731
            yo, xo = (y0, y1)[j], (x0, x1)[i]
            K.soil_face(B, s, V(x0, yo, 0), X, x1 - x0, Y * sy, G0, G1, RND, sk if side != 1 else None)
            K.soil_face(B, s, V(xo, y0, 0), Y, y1 - y0, X * sx, G0, G1, RND, sk if side == 1 else None)
            for a, b, mc in ((xm + 0.9, ym + 0.8, 0), (xm - 0.9, ym - 0.7, 0), (xm + 0.9, ym - 0.7, 0.4)):
                scr(s, V(a, b, G0), -Z, not mc, mc)
            if side == 1:
                scr(s, V(xo, y1 - 0.22, 0.7), X * sx, True)
                scr(s, V(xm - 0.7, yo, 0.7), Y * sy, True)
                scr(s, V(xm + 0.7, yo, 0.7), Y * sy, min_cx=0.2)
            else:
                scr(s, V(xo, ym - 0.6, 0.7), X * sx, True)
                scr(s, V(xo, ym + 0.6, 0.7), X * sx, min_cx=0.2)
                scr(s, V((x0 + 0.23, x1 - 0.23)[i], yo, 0.7), Y * sy, min_cx=0.1)
            anchor(s, V(xm + 0.6 * sx, ym - 0.2, G1), Z)
    xs, ys = (-GX, -1.2, 1.2, GX), 0.1
    for j, (y0, y1) in enumerate(((-GY, ys - e_), (ys + e_, GY))):
        for i in range(3):
            x0, x1 = xs[i] + (e_ if i else 0), xs[i + 1] - (e_ if i < 2 else 0)
            t = part('lawn', 'grass', bx(x0, x1, y0, y1, U0, U1, 0.35), bev=0.022)
            TURF[i, j] = t
            xm, ym, yo = (x0 + x1) / 2, (y0 + y1) / 2, (y0, y1)[j]
            n = Y * (-1, 1)[j]
            scr(t, V(xm - 0.55, yo, 1.25), n, True)
            scr(t, V(xm + 0.55, yo, 1.25), n, min_cx=0.15)
            if i != 1:
                scr(t, V((x0, None, x1)[i], ym, 1.25), X * (i - 1), min_cx=0.1)
            grow(t, x0, x1, y0, y1, [(V(x0, yo, U1), X, x1 - x0, n)] + ([(V((x0, 0, x1)[i], y0, U1), Y, y1 - y0, X * (i - 1))] if i != 1 else []))
    # the rug: gingham, its seams on the lines of the pattern
    cell = 0.4
    nx, ny = 17, 13
    cx = lambda i: -RX + cell * i  # noqa: E731
    cy = lambda j: RY0 + cell * j  # noqa: E731
    for i, (i0, i1) in enumerate(((0, 8), (8, nx))):
        for j, (j0, j1) in enumerate(((0, 7), (7, ny))):
            x0, x1, y0, y1 = cx(i0) + (e_ / 2 if i else 0), cx(i1) - (0 if i else e_ / 2), cy(j0) + (e_ / 2 if j else 0), cy(j1) - (0 if j else e_ / 2)
            p = part('rug', 'rug', bx(x0, x1, y0, y1, M0, M1, 0.4), bev=0.03)
            RUG[i, j] = p
            r, k = Shape(), Shape()
            for a in range(i0, i1):
                for b in range(j0, j1):
                    if a % 2 and b % 2:
                        continue
                    lo = 0.012 if a == i0 else 0.0
                    K.skin(r if a % 2 == 0 and b % 2 == 0 else k, lambda u, v: (V(u, v, M1), Z), (cx(a) + 0.03 * (a == 0) + lo, cx(a + 1) - 0.03 * (a == nx - 1)), (cy(b) + 0.03 * (b == 0), cy(b + 1) - 0.03 * (b == ny - 1)), (1, 1), 0.0025)
            decal(deco(p, 'rug_b', r))
            decal(deco(p, 'rug_c', k))
            fr = Shape()                          # a fringe at both ends
            xo = (x0, x1)[i]
            for b in range(int((y1 - y0) / 0.075)):
                y = y0 + 0.04 + 0.075 * b
                s = (-1, 1)[i]
                fr.tube([V(xo - s * 0.02, y, M0 + 0.07), V(xo + s * 0.09, y + RND.uniform(-0.02, 0.02), M0 + 0.05), V(xo + s * RND.uniform(0.15, 0.2), y + RND.uniform(-0.03, 0.03), M0 + 0.012)], [0.02, 0.016, 0.02], seg=4)
            deco(p, 'rug', fr)
            anchor(TURF[(0, 2)[i], j], V((-2.4, 2.4)[i], (-1.3, 1.6)[j], U1), Z)
            anchor(p, V((-1.0, 1.0)[i], (-0.6, 1.3)[j], M1), Z)        # under the board


def grow(t, a, b, c, d, edges):
    """Grass that has been mown, daisies, and blades over the edge; nothing under the rug."""
    g1, g2, g3, f1, f2 = (Shape() for _ in range(5))
    n = round((b - a) * (d - c) * 5)
    ps = []
    while len(ps) < 3 * n:
        p = V(RND.uniform(a + 0.05, b - 0.05), RND.uniform(c + 0.05, d - 0.05), U1)
        if -RX - 0.18 < p.x < RX + 0.18 and RY0 - 0.03 < p.y < RY1 + 0.03:
            if RND.random() < 0.8:
                continue
            p.x = math.copysign(RND.uniform(RX + 0.2, GX - 0.05), p.x)
            if not a < p.x < b:
                continue
        ps.append(p)
    K.tufts(g1, ps[:n], RND, (0.07, 0.15), 6, 0.011)
    K.tufts(g2, ps[n:2 * n], RND, (0.06, 0.17), 6, 0.011)
    for o, ex, ln, m in edges:
        for _ in range(round(ln * 16)):
            q = o + ex * RND.uniform(0.02, ln - 0.02) - m * 0.012
            s = ex * 0.016
            g3.bm.faces.new([g3.bm.verts.new(v) for v in (q - s, q + s, q + m * 0.05 - Z * RND.uniform(0.03, 0.1) + ex * RND.uniform(-0.02, 0.02))])
    for p in ps[2 * n:2 * n + n // 3]:
        f2.blob(p + Z * 0.085, (0.02, 0.02, 0.013), seg=6, rings=3)
        for r in range(7):
            v = E(r * 2 * PI / 7)
            K.leaf(f1, p + v * 0.04 + Z * 0.08, v * 0.026, V(-v.y, v.x, 0) * 0.013)
    for m, q in (('grass_b', g1), ('grass_c', g2), ('grass_b', g3), ('daisy', f1), ('yolk', f2)):
        if q.bm.faces:
            deco(t, m, q)
        else:
            q.bm.free()


# ===================================================================== the burger, from the bottom up =====================================================================
def board():
    """A round chopping board of four planks."""
    ys = (-BR, -1.2, 0.0, 1.2, BR)
    out = []
    for k in range(4):
        y0, y1 = ys[k] + (e_ if k else 0.03), ys[k + 1] - (e_ if k < 3 else 0.03)
        w = lambda y: math.sqrt(max(0.0, BR * BR - y * y))  # noqa: E731
        f = Fine()
        grid = lambda z: [[C + V(-w(y) + 2 * w(y) * i / 24, y, z) for y in span(y0, y1, 7)] for i in range(25)]  # noqa: B023, E731
        K.slab_into(f.bm, grid(BZ1), grid(BZ0))
        ring = [C + V(w(y), y, BZ0) for y in span(y0, y1, 5)] + [C + V(-w(y), y, BZ0) for y in reversed(span(y0, y1, 5))]
        f.px.prism(ring, Z * (BZ1 - BZ0))
        p = part('board', 'board', f, bev=0.02)
        zm = 1.625
        for s in (-1, 1):
            y = {0: -1.45, 1: -0.6, 2: 0.6, 3: 1.45}[k]
            o = C + V(s * w(y), y, zm)
            scr(p, o, V(s * w(y), y, 0), s > 0 or k in (0, 3), 0 if s > 0 or k in (0, 3) else 0.15)
        out.append(p)
        anchor(p, C + V((0.7, -0.8, 0.8, -0.7)[k], (ys[k] + ys[k + 1]) / 2 * (0.75 if k in (0, 3) else 1), BZ1), Z)
    q = Shape()                                   # crumbs on it
    for _ in range(40):
        a, r = RND.uniform(0, 2 * PI), RND.uniform(2.05, 2.28)
        s = RND.uniform(0.012, 0.03)
        q.blob(P(a, r, BZ1 + s * 0.6), (s, s * 0.8, s * 0.7), seg=5, rings=3)
    deco(out[0], 'toast', q)
    return out


CRUST = [(1.74, 1.778), (1.88, 1.778), (1.965, 1.815), (2.02, 1.91), (2.045, 2.05), (2.05, 2.2), (2.035, 2.35), (1.995, 2.47), (1.93, 2.54), (1.86, 2.55), (1.74, 2.55)]


def crust_r(z):
    q = CRUST[2:9]
    for (r0, z0), (r1, z1) in zip(q, q[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return q[0][0]


def bottom_bun():
    cores = []
    for i, (a0, a1) in enumerate(split(20 * D2R, 380 * D2R, 2, 0.01, 1.73)):
        f = Fine()
        K.sweep(f, [(0.02, BUN[0]), (1.73, BUN[0]), (1.73, BUN[0] + 0.25), (1.73, BUN[1] - 0.25), (1.73, BUN[1]), (0.02, BUN[1])], a0, a1, P, 0.16, px=[(0.02, BUN[0]), (1.73, BUN[0]), (1.73, BUN[1]), (0.02, BUN[1])])
        p = part('crumb', 'crumb', f)
        for k in (0, 1):
            anchor(p, P(away(a0, a1, [FRONT - 20 * D2R + j * 72 * D2R for j in range(5)], k), 1.1, BUN[1]), Z)
        cores.append(p)
    crusts = []
    for i, (a0, a1) in enumerate(split(FRONT - 30 * D2R, FRONT + 330 * D2R, 6, 0.012, 2.0)):
        f = K.sweep(Fine(), CRUST, a0, a1, P, 0.11, lambda p, a, r, z: p + E(a) * rough(p, 1.3, 0.02) if r > 1.8 else p)
        p = part('crust', 'bun', f)
        m = (a0 + a1) / 2
        crusts.append((p, a0, a1))
        n = E(m)
        if i in (0,):                             # the front door is here, so the screws go beside it
            scr(p, P(m - 0.36, crust_r(2.17) + 0.012, 2.17), E(m - 0.36), True)
            scr(p, P(m + 0.36, crust_r(2.17) + 0.012, 2.17), E(m + 0.36), min_cx=0.15)
        else:
            scr(p, P(m, crust_r(2.17) + 0.004, 2.17), n, True)
    # the hole they came in by, and somebody who is a bit too full to get out
    p = crusts[0][0]
    o = P(FRONT, 2.045, 2.12)
    fr = facing(o, E(FRONT))
    q = Shape()
    for k in range(13):
        a = 2 * PI * k / 13
        s = RND.uniform(0.035, 0.055)
        q.blob(fr @ V(math.cos(a) * 0.2, math.sin(a) * 0.2, 0.0), (s, s, s), seg=6, rings=4)
    deco(p, 'crumb', q)
    decal(deco(p, 'black', Shape().cyl(o + E(FRONT) * 0.004, 0.19, 0.016, axis=E(FRONT), seg=20)))
    g = Matrix.Translation(P(FRONT, 2.06, 1.835)) @ Matrix.Rotation(FRONT + PI / 2, 4, 'Z')

    def stuck(q):
        q.blob(V(0, -0.02, 0.29), (0.13, 0.1, 0.13), seg=12, rings=8).blob(V(0, -0.14, 0.33), (0.085, 0.08, 0.08), seg=12, rings=8)
        for s in (-1, 1):
            q.tube([V(s * 0.05, -0.18, 0.39), V(s * 0.1, -0.23, 0.45), V(s * 0.14, -0.27, 0.43)], [0.011, 0.01, 0.009], seg=5).blob(V(s * 0.145, -0.275, 0.43), (0.019,) * 3, seg=6, rings=4)
            q.tube([V(s * 0.1, -0.04, 0.27), V(s * 0.2, -0.08, 0.2), V(s * 0.17, -0.1, 0.08)], [0.016, 0.015, 0.014], seg=5)
    q = Shape()
    place_into(q, stuck, g)
    deco(p, 'ant', q)
    q = Shape()
    place_into(q, lambda t: [t.blob(V(s * 0.035, -0.205, 0.35), (0.028, 0.018, 0.032), seg=8, rings=5) for s in (-1, 1)], g)
    deco(p, 'white', q)
    q = Shape()
    place_into(q, lambda t: [t.blob(V(s * 0.03, -0.221, 0.348), (0.013, 0.007, 0.016), seg=6, rings=4) for s in (-1, 1)], g)
    deco(p, 'black', q)
    for c, (a0, a1) in zip(cores, split(20 * D2R, 380 * D2R, 2, 0.01, 1.73)):
        a = away(a0, a1, [x for _, b0, b1 in crusts for x in (b0, b1)])
        anchor(c, P(a, 1.73, 2.17), E(a))
    # greaseproof paper round the back
    for i, (a0, a1) in enumerate(split(22 * D2R, 214 * D2R, 3, 0.014, 2.15)):
        zz = [1.79, 1.9, 2.05, 2.2, 2.35, 2.47]
        loop = [(crust_r(z) + 0.011 if z > 1.82 else 1.99, z) for z in zz]
        out_ = [(crust_r(z) + 0.18 if z > 1.82 else 2.15, z) for z in zz]
        f = Fine()
        N = max(8, round((a1 - a0) * 2.15 / 0.055))
        m = (a0 + a1) / 2

        def surf(a, z, d=0.0):
            r = crust_r(max(z, 1.816)) + 0.06
            k = soft((abs(a - m) * 2.1 - 0.2) / 0.12) if abs(z - 2.13) < 0.3 else 1.0  # noqa: B023
            w = 0.045 + 0.045 * math.sin(a * 41 + 1.3 * math.sin(z * 3 + a * 5))
            return P(a, r + 0.11 * (1 - k) + w * k + d, z)
        zs = span(0.0, 1.0, 9)
        tops = [2.43 + 0.05 * math.sin(a * 23) + 0.03 * math.sin(a * 61) for a in span(a0, a1, N)]
        G = lambda d: [[surf(a, 1.79 + (t - 1.79) * u, d) for u in zs] for a, t in zip(span(a0, a1, N), tops)]  # noqa: B023, E731
        K.slab_into(f.bm, G(0.0), G(-0.022))
        t = Fine()
        K.sweep(t, out_ + list(reversed(loop)), a0, a1, P, 0.3)
        f.px.bm.free()
        f.px = t.px
        t.bm.free()
        p = part('wrapper', 'paper', f)
        q = Shape()
        for a in span(a0 + 0.06, a1 - 0.06, 11):
            if abs(a - m) * 2.1 > 0.32:
                K.skin(q, lambda s, u: (surf(s, 1.79 + 0.6 * u, 0.0), E(s)), (a - 0.016, a + 0.016), (0.02, 0.98), (1, 8), 0.004)  # noqa: B023
        decal(deco(p, 'print', q))
        o = P(m, crust_r(2.13) + 0.165, 2.13)
        deco(p, 'print', Shape().cyl(o, 0.235, 0.03, axis=E(m), seg=24, bev=0.01))
        scr(p, P(m, crust_r(2.13) + 0.18, 2.13), E(m), True)


def lettuce():
    L = split(FRONT - 20 * D2R, FRONT + 340 * D2R, 5, 0.012, 2.2)
    out = []
    for i, (a0, a1) in enumerate(L):
        m = (a0 + a1) / 2
        at = [m - 0.36, m + 0.36]

        def surf(a, r):
            k = soft((r - 1.95) / 0.45)
            for b in at:  # noqa: B023
                d = math.hypot((a - b) * 2.3, (r - 2.27) * 1.4)
                k *= soft((d - 0.2) / 0.22) if d < 0.42 else 1
            w = 0.1 * math.sin(a * 15 + 1.2 * math.sin(a * 7)) + 0.055 * math.sin(a * 37 + 2)
            e = 0.09 * noise.noise(V(a * 6, 3.1, 0)) + 0.05 * math.sin(a * 19)
            rr = r + e * soft((r - 2.2) / 0.3)
            return P(a, rr, SLA[1] - 0.012 + (w - 0.05) * k - 0.13 * soft((r - 2.3) / 0.45) * (0.4 + 0.6 * k))
        f = Fine()
        na = 30
        rs = [1.0, 1.7, 1.95, 2.08, 2.2, 2.32, 2.44, 2.56, 2.66]
        A = span(a0, a1, na)
        K.slab_into(f.bm, [[surf(a, r) for r in rs] for a in A], [[surf(a, r) - Z * 0.035 for r in rs] for a in A])
        t = Fine()
        K.sweep(t, [(0.6, SLA[0]), (2.44, SLA[0]), (2.44, SLA[1]), (0.6, SLA[1])], a0, a1, P, 0.3)
        f.px.bm.free()
        f.px = t.px
        t.bm.free()
        p = part('lettuce', 'lettuce', f)
        q = Shape()                               # veins
        for b in span(a0 + 0.07, a1 - 0.07, 6):
            c = b + 0.05 * math.sin(b * 9)
            K.skin(q, lambda r, s: (surf(b + (c - b) * soft((r - 1.7) / 0.8) + s * 0.012 * (1.25 - 0.8 * soft((r - 1.7) / 0.9)), r), Z), (1.72, 2.6), (-1, 1), (9, 1), 0.006)  # noqa: B023
        decal(deco(p, 'lettuce_b', q))
        for k, a in enumerate(at):
            scr(p, P(a, 2.27, SLA[1]), Z, k == 0, 0.1 * k)
        out.append((p, a0, a1))
    return out


def patty_loop(z0, z1, r, hol):
    h = z1 - z0
    return [(hol, z0), (r - 0.3, z0), (r - 0.1, z0 + 0.012), (r - 0.03, z0 + 0.07), (r, z0 + h * 0.35), (r, z0 + h * 0.65), (r - 0.03, z1 - 0.07), (r - 0.1, z1 - 0.012), (r - 0.3, z1), (r - 0.6, z1), (hol, z1)]


def patty(name, zz, r, hol, A, at, seams, seed):
    """A patty in wedges A; at(k, a0, a1) are the angles of the screws on its side, seams those of what lies on it."""
    z0, z1 = zz
    out = []
    for i, (a0, a1) in enumerate(A):
        def warp(p, a, r_, z):
            if r_ < r - 0.35:
                return p
            k = rough(p, 6.5, 0.05, seed) + rough(p, 2.2, 0.03, seed)
            if any(adiff(a, b) * r < 0.24 for b in at(i, a0, a1)) and r_ > r - 0.05:  # noqa: B023
                k = min(k, 0.004)
            return p + E(a) * k - Z * abs(k) * 0.3 * (1 if z > (z0 + z1) / 2 else -1)
        f = K.sweep(Fine(), patty_loop(z0, z1, r, hol), a0, a1, P, 0.075, warp, px=[(hol, z0), (r, z0), (r, z1), (hol, z1)])
        p = part(name, 'patty', f)
        for k, a in enumerate(at(i, a0, a1)):
            scr(p, P(a, r + 0.008, (z0 + z1) / 2), E(a), k == 0, 0.12 * k)
        a = away(a0, a1, seams)
        anchor(p, P(a, (hol + r) / 2, z1), Z)
        q = Shape()                               # charred bits, and a gleam of fat
        rng = random.Random(seed * 10 + i)
        for _ in range(26):
            a = rng.uniform(a0 + 0.03, a1 - 0.03)
            if any(adiff(a, b) * r < 0.3 for b in at(i, a0, a1)):
                continue
            s = rng.uniform(0.02, 0.05)
            q.blob(P(a, r + rng.uniform(-0.01, 0.02), rng.uniform(z0 + 0.08, z1 - 0.08)), (s, s, s * 0.7), seg=5, rings=4)
        deco(p, 'patty_b', q)
        out.append((p, a0, a1))
    return out


def cheese(zz, turn, below, host_r):
    """A slice of cheese in four quarters, each with a corner that has melted over the side. below: where its corners hang to."""
    z0, z1 = zz
    half, R0 = 1.68, host_r + 0.045
    out = []
    for k in range(4):
        a = turn + k * PI / 2
        e1, e2 = E(a - PI / 4), E(a + PI / 4)

        def surf(s, t, d=0.0):
            v = (e1 * s + e2 * t) * half  # noqa: B023
            w = v.length
            if w <= R0:
                return C + v + Z * (z1 - 0.004 - d)
            x = w - R0
            u = v.normalized()
            dr = 1.38 * x * (1 + 0.16 * math.sin(math.atan2(v.y, v.x) * 13))
            q = 0.11 * (1 - math.exp(-dr * 9))
            n = soft(dr / 0.16)
            return C + u * (R0 + q - d * n) + Z * (z1 - 0.004 - max(0.0, dr - 0.05 * n) - d * (1 - n))
        g = [0.004] + [i / 13 for i in range(1, 13)] + [0.985]
        f = Fine()
        K.slab_into(f.bm, [[surf(s, t) for t in g] for s in g], [[surf(s, t, 0.1) for t in g] for s in g])
        cut = 1.0
        m = half * cut
        poly = [(0.003, 0.003), (m, 0.003), (m, R0 * 0.62), (R0 * 0.62, m), (0.003, m)]
        f.px.prism([C + e1 * u + e2 * v + Z * z0 for u, v in poly], Z * (z1 - z0))
        fr = facing(C, E(a))
        f.px.box(V(-0.27, below, R0 - 0.4), V(0.27, z1 - 0.01, R0 + 0.11), 0, fr)
        p = part('cheese', 'cheese', f)
        scr(p, P(a, R0 + 0.112, (below + z1) / 2 + 0.02), E(a), True)
        out.append((p, a))
    return out


def tomatoes():
    out = []
    for k in range(5):
        a = FRONT + 0.2 + 2 * PI * k / 5
        o = P(a, 1.235, TOM[0])
        h = TOM[1] - TOM[0]
        f = Fine()
        f.px.cyl(o + Z * h / 2, 0.7, h, seg=20)
        f.look(lambda q: q.lathe([(0.0, 0.0), (0.66, 0.0), (0.7, 0.035), (0.712, h / 2), (0.7, h - 0.035), (0.665, h), (0.5, h), (0.0, h)], o, seg=34))
        p = part('tomato', 'tomato', f)
        q, r = Shape(), Shape()
        for i in range(6):                        # the chambers with their pips
            b = 2 * PI * i / 6 + k
            c = o + E(b) * 0.4 + Z * h
            pts = [c + E(b) * (0.17 * math.cos(t)) + E(b + PI / 2) * (0.15 * math.sin(t) * (1 + 0.3 * math.cos(t))) + Z * 0.002 for t in span(0, 2 * PI, 12)[:-1]]
            q.bm.faces.new([q.bm.verts.new(v) for v in pts])
            for t in (-0.6, 0.6, 2.4):
                r.blob(c + E(b + t) * 0.08 + Z * 0.0, (0.028, 0.018, 0.005), seg=5, rings=3)
        decal(deco(p, 'tomato_b', q))
        decal(deco(p, 'pip', r))
        out.append(p)
    return out


def bacon():
    h = BAC[1] - BAC[0]
    a = FRONT + 58 * D2R
    ex, ey = E(a), E(a + PI / 2)
    out = []
    for k in (-1, 0, 1):
        L = 2.62 - 0.05 * abs(k)
        W = 0.29
        y0 = k * 0.64
        S = 2.33 if k else 2.36

        def surf(u, v, d=0.0):
            fl = min(1.0, soft((abs(abs(u) - S) - 0.2) / 0.15)) if abs(u) > 1.95 else 0.35  # noqa: B023
            z = BAC[1] - 0.012 - (0.04 + 0.045 * math.sin(u * 6.5 + v * 0.8 + k)) * fl  # noqa: B023
            w = W + 0.035 * math.sin(u * 4 + k * 2) * soft((abs(u) - 1.9) / 0.3)  # noqa: B023
            return C + ex * u + ey * (y0 + v * w) + Z * (z - d)  # noqa: B023
        f = Fine()
        us, vs = span(-L, L, 52), span(-1, 1, 4)
        K.slab_into(f.bm, [[surf(u, v) for v in vs] for u in us], [[surf(u, v, 0.05) for v in vs] for u in us])
        f.px.prism([C + ex * u + ey * v + Z * BAC[0] for u, v in ((-L, y0 - W), (L, y0 - W), (L, y0 + W), (-L, y0 + W))], Z * h)
        p = part('bacon', 'bacon', f)
        q = Shape()
        for v0, w in ((-0.95, 0.16), (-0.3, 0.12), (0.18, 0.2), (0.82, 0.13)):
            K.skin(q, lambda u, s: (surf(u, v0 + 0.09 * math.sin(u * 3 + v0 * 9) + s * w * (0.6 + 0.4 * math.sin(u * 5 + v0 * 4))), Z), (-L, L), (-1, 1), (48, 1), 0.005)  # noqa: B023
        decal(deco(p, 'bacon_b', q))
        q = Shape()                               # the same fat on the ends, which you see from the side
        for s in (-1, 1):
            for v0, w in ((-0.95, 0.16), (-0.3, 0.12), (0.18, 0.2), (0.82, 0.13)):
                pts = [surf(s * L, max(-1, v0 - w), 0.0), surf(s * L, min(1, v0 + w), 0.0), surf(s * L, min(1, v0 + w), 0.05), surf(s * L, max(-1, v0 - w), 0.05)]
                q.bm.faces.new([q.bm.verts.new(t + ex * s * 0.003) for t in pts])
        decal(deco(p, 'bacon_b', q))
        for i, s in enumerate((-1, 1)):
            scr(p, C + ex * s * S + ey * y0 + Z * BAC[1], Z, i == (k == 0), 0 if i == (k == 0) else 0.1)
        out.append(p)
    # pickles in the space that's left on both sides
    for s in (-1, 1):
        f = Fine()
        q, r = Shape(), Shape()
        for x in (-0.62, 0.62):
            o = C + ex * x + ey * s * 1.43 + Z * BAC[0]
            f.px.cyl(o + Z * h / 2, 0.42, h, seg=16)
            f.look(lambda w: w.lathe([(0.0, 0.0), (0.42, 0.0), (0.45, 0.05), (0.45, h - 0.05), (0.42, h), (0.0, h)], o, seg=28))  # noqa: B023
            q.cyl(o + Z * (h + 0.001), 0.385, 0.006, seg=24)
            for i in range(6):
                b = 2 * PI * i / 6
                r.blob(o + E(b) * 0.2 + Z * (h + 0.004), (0.035, 0.02, 0.005), seg=5, rings=3)
        f.px.prism([C + ex * u + ey * (s * v) + Z * BAC[0] for u, v in ((-0.6, 1.3), (0.6, 1.3), (0.6, 1.56), (-0.6, 1.56))], Z * h)
        p = part('pickles', 'pickle', f)
        decal(deco(p, 'pickle_b', q))
        decal(deco(p, 'pip', r))
        anchor(p, C + ex * -0.55 * s + ey * s * 1.4 + Z * BAC[1], Z)
        out.append(p)
    return out


def toast():
    """The cut side of the upper bun: the floor of the banquet, with sauce over its edge."""
    out = []
    A = split(FRONT + 100 * D2R, FRONT + 460 * D2R, 2, 0.01, 1.9)
    for i, (a0, a1) in enumerate(A):
        r = 1.985
        f = K.sweep(Fine(), [(0.02, TOA[0]), (r - 0.05, TOA[0]), (r, TOA[0] + 0.05), (r, TOA[1] - 0.04), (r - 0.04, TOA[1]), (r - 0.4, TOA[1]), (0.9, TOA[1]), (0.02, TOA[1])], a0, a1, P, 0.13, px=[(0.02, TOA[0]), (r, TOA[0]), (r, TOA[1]), (0.02, TOA[1])])
        p = part('toast', 'toast', f)
        for m, d, lo, amp in (('mayo', 0.012, 0.13, 0.09), ('sauce', 0.034, 0.055, 0.15)):
            rng = random.Random(3 * i + len(m))
            dr = [(rng.uniform(a0 + 0.08, a1 - 0.08), rng.uniform(0.035, 0.06), rng.uniform(0.35, 1.0)) for _ in range(13)]
            q = Shape()
            vs = []
            for b in span(a0 + 0.004, a1 - 0.004, 110):
                w = max(h * math.exp(-((b - c) / s) ** 4) for c, s, h in dr)
                L = lo + 0.02 * math.sin(b * 11 + i) + 0.012 * math.sin(b * 29) + amp * w
                t = 0.03 + 0.022 * w
                vs.append([q.bm.verts.new(P(b, r - 0.006 + o, TOA[1] - 0.01 - z)) for o, z in ((0.0, 0.0), (d + t * 0.6, 0.012), (d + t * 0.8, L * 0.5), (d + t, L * 0.82), (d + t * 0.55, L * 0.97), (0.0, L))])
            for x, y in zip(vs, vs[1:]):
                for j in range(5):
                    q.bm.faces.new((x[j], y[j], y[j + 1], x[j + 1])).smooth = True
            deco(p, m, q)
        out.append((p, a0, a1))
    return out


# ----- the upper bun: a dome, hollow
DR, DZ = 2.13, 4.99


def dome(phi, d=0.0):
    """(r, z) on the outside of the bun at height angle phi (degrees, -40 to 90), d further out."""
    def at(p):
        c, s = math.cos(p * D2R), math.sin(p * D2R)
        if p < 0:
            return DR - 0.2 * (1 - max(c, 0)) * 3.0, DZ + 0.59 * s
        return DR * max(c, 0) ** 0.82, DZ + 1.13 * s ** 0.93
    r, z = at(phi)
    if d:
        (r0, z0), (r1, z1) = at(max(-40, phi - 1)), at(min(90, phi + 1))
        t = math.hypot(r1 - r0, z1 - z0)
        r, z = r + d * (z1 - z0) / t, z - d * (r1 - r0) / t
    return max(r, 0.01), z


def dome_n(a, phi):
    (r0, z0), (r1, z1) = dome(max(-40, phi - 1)), dome(min(90, phi + 1))
    return (E(a) * (z1 - z0) - Z * (r1 - r0)).normalized()


def top_bun():
    TH = 0.19
    spots_, panels = [], []

    def piece(a0, a1, p0, p1, screws, name='bun'):
        n = max(2, round((p1 - p0) / 7.5))
        outer = [dome(x) for x in span(p0, p1, n)]
        inner = [dome(x, -TH) for x in span(p0, p1, n)]
        if p0 == -40:
            inner[0] = (outer[0][0] - 0.24, outer[0][1])
        co = lambda q: [q[i] for i in range(0, len(q), 2)] + ([q[-1]] if (len(q) - 1) % 2 else [])  # noqa: E731
        f = K.sweep(Fine(), outer + list(reversed(inner)), a0, a1, P, 0.12, lambda p, a, r, z: p + E(a) * rough(p, 1.1, 0.025, 5), px=co(outer) + list(reversed(co(inner))))
        p = part(name, 'bun', f)
        for k, (a, x, mc) in enumerate(screws):
            r, z = dome(x)
            o, nn = P(a, r, z), dome_n(a, x)
            h = K.hit(p, o + nn * 0.5, -nn)
            o = h[0] if h else o
            spots_.append(o)
            scr(p, o + nn * 0.006, nn, k == 0, mc)
        panels.append((p, a0, a1, p0, p1))
        return p
    for i, (a0, a1) in enumerate(split(FRONT - 32 * D2R, FRONT + 328 * D2R, 6, 0.014, DR)):
        m = (a0 + a1) / 2
        piece(a0, a1, -40, 33.6, [(m - 0.24, 6, 0), (m + 0.26, 12, 0.1)])
    for i, (a0, a1) in enumerate(split(FRONT - 75 * D2R, FRONT + 285 * D2R, 3, 0.014, 1.6)):
        m = (a0 + a1) / 2
        piece(a0, a1, 34.0, 73.6, [(m - 0.45, 52, 0), (m + 0.45, 52, 0.12)])
    # the lid, with a lamp for the diners under it
    outer = [dome(x) for x in span(74, 90, 4)]
    r0, z0 = outer[0]
    f = Fine()
    f.px.cyl(C + Z * (z0 - 0.04 + 0.07), r0, 0.22, seg=24)
    f.look(lambda q: K.loft(q, [[P(2 * PI * i / 40, r, z) for i in range(40)] for r, z in [(r0 - 0.03, z0 - 0.18), (r0, z0 - 0.16)] + outer[:-1] + [(0.05, outer[-1][1])]]))
    cap = part('lid', 'bun', f)
    ztop = z0 - 0.04 + 0.18
    zl = z0 - 0.18
    deco(cap, 'gold', Shape().tube([C + Z * zl, C + Z * (zl - 0.16)], [0.012, 0.012], seg=5).cyl(C + Z * (zl - 0.17), 0.14, 0.05, r2=0.04, seg=14))
    deco(cap, 'lamp', Shape().blob(C + Z * (zl - 0.215), (0.07, 0.07, 0.06), seg=12, rings=8))
    # sesame, as it fell
    q = {p.name: Shape() for p, *_ in panels}
    q[cap.name] = Shape()
    done = []
    tries = 0
    while len(done) < 190 and tries < 9000:
        tries += 1
        a, x = RND.uniform(0, 2 * PI), math.degrees(math.asin(RND.uniform(0.12, 0.999)))
        if x < 14 and RND.random() < 0.5:
            continue
        host = None
        for p, a0, a1, p0, p1 in panels:
            if p0 + 2 < x < p1 - 2 and (a - a0) % (2 * PI) < a1 - a0 and min(adiff(a, a0), adiff(a, a1)) * dome(x)[0] > 0.05:
                host = p
        if x > 76.5:
            host = cap
        if host is None:
            continue
        r, z = dome(x)
        o, n = P(a, r, z), dome_n(a, x)
        if any((o - s).length < 0.3 for s in spots_) or any((o - s).length < 0.125 for s in done):
            continue
        if host is cap and r < 0.3:
            continue
        if any((o - P(b, *dome(y))).length < 0.24 for b, y in ((ROPE, 25), (ROPE, 35), (ROPE, 45), (ROPE, 55), (ROPE, 16))):
            continue
        done.append(o)
        h = K.hit(host, o + n * 0.4, -n)
        o = h[0] if h else o
        t = n.orthogonal().normalized()
        b = RND.uniform(0, 2 * PI)
        d = t * math.cos(b) + n.cross(t) * math.sin(b)
        s = d.cross(n)
        fr = Matrix((d, s, n)).transposed()
        k = RND.uniform(0.9, 1.12)
        q[host.name].blob(o + n * 0.012, (1, 1, 1), seg=6, rings=4, shape=lambda v: fr @ V(v.x * 0.068 * k, v.y * 0.042 * k * (1 - 0.45 * v.x), v.z * 0.027))  # noqa: B023
    for nm, s in q.items():
        deco(bpy.data.objects[nm], 'seed', s)
    return cap, ztop


ROPE = FRONT - 26 * D2R


def flag(cap, zt):
    """An olive on a stick, and on the olive the first ant at the top."""
    f = Fine()
    o = C + Z * (zt + 0.007)
    f.px.box(o + V(-0.21, -0.21, 0), o + V(0.21, 0.21, 0.42), 0)
    f.look(lambda q: q.blob(o + Z * 0.2, (0.27, 0.27, 0.235), seg=22, rings=14).cyl(o + Z * 0.02, 0.19, 0.05, seg=18))
    ol = part('olive', 'olive', f)
    anchor(cap, C + Z * zt, Z)
    anchor(ol, o + Z * 0.42, Z)
    w = E(FRONT + 0.35)
    deco(ol, 'red', Shape().cyl(o + w * 0.262 + Z * 0.2, 0.1, 0.05, axis=w, seg=16, bev=0.015))
    # the rope the others use, over the side of the bun
    pts = [C + Z * (zt + 0.15) + E(ROPE) * 0.24]
    for x in (80, 72, 62, 52, 42, 34, 26):
        r, z = dome(x)
        pts.append(P(ROPE, r, z) + dome_n(ROPE, x) * 0.035)
    rp = Shape().tube(pts, [0.018] * len(pts), seg=5)
    deco(ol, 'stick', rp)

    def dress(d):
        d('cloth_b', lambda q: K.torus(q, V(0, -0.005, 0.365), 0.055, 0.022, seg=12, ring=5).tube([V(0.03, 0.05, 0.36), V(0.06, 0.16, 0.34), V(0.03, 0.24, 0.36)], [0.022, 0.026, 0.02], seg=5))
        d('stick', lambda q: q.tube([V(0.24, -0.13, 0.0), V(0.24, -0.13, 1.2)], [0.016, 0.016], seg=6))
        d('red', lambda q: K.sheet(q, [[V(0.25 + 0.62 * i / 12, -0.13 + 0.05 * math.sin(i * 0.75) * (i / 12) ** 0.5, 0.78 + 0.38 * j / 4 + 0.02 * math.sin(i * 0.5)) for j in range(5)] for i in range(13)], 0.014))

        def words(q):
            K.letters(q, 'VAN ONS', facing(V(0, 0, 0), -Y), 0.098, 0.006, 0.003, 0.95)
            K.bend(q, lambda v: V(0.565 + v.x, -0.13 + 0.05 * math.sin((0.315 + v.x) / 0.62 * 12 * 0.75) * max(0.01, (0.315 + v.x) / 0.62) ** 0.5 + v.y - 0.007, 0.97 + v.z + 0.02 * math.sin((0.315 + v.x) / 0.62 * 6)))
        d('white', words, True)
    ant('summiteer', o + Z * 0.427, math.degrees(FRONT) + 90 + 8, 'ant', 'helmet', ((-0.17, -0.14, 0.42), (0.235, -0.13, 0.34)), host=None, extra=dress)


def abseil():
    """One on the rope, halfway down."""
    x = 21
    r, z = dome(x)
    n = dome_n(ROPE, x)
    o = P(ROPE, r, z)
    host = min((p for p in bpy.context.scene.objects if p.name.startswith('bun') and p.parent is None), key=lambda p: (K.hit(p, o + n * 0.3, -n)[0] - o).length if K.hit(p, o + n * 0.3, -n) else 9)
    s = E(ROPE + PI / 2)
    u = n.cross(s)
    if u.z < 0:
        u = -u
    fr = K.frame(o + n * 0.03, u.cross(n), u, n)          # x to the right, y up, z out
    f = Fine()
    f.px.box(V(-0.17, -0.18, -0.026), V(0.17, 0.19, 0.25), 0, fr)
    g = fr @ Matrix(((1, 0, 0, 0), (0, 0, 1, -0.29), (0, 1, 0, 0.1), (0, 0, 0, 1)))
    f.look(lambda q: place_into(q, lambda t: ant_body(t, ((-0.05, -0.08, 0.6), (0.06, -0.08, 0.52)), ((-0.17, -0.1, 0.3), (0.05, -0.08, 0.38))), g))
    p = part('abseiler', 'ant_b', f)

    def d(m, fn):
        q = Shape()
        place_into(q, fn, g)
        deco(p, m, q)
    hat(d, 'helmet')
    d('red', lambda q: q.cyl(V(0, 0.13, 0.27), 0.155, 0.17, axis=Y, seg=18, bev=0.02))
    d('stick', lambda q: q.tube([V(0.0, -0.075, 0.66), V(0.0, -0.075, 0.1), V(0.03, -0.075, -0.1)], [0.017] * 3, seg=5))
    scr(p, fr @ V(0, 0, 0.25), n, True)


# ===================================================================== inside the burger =====================================================================
def mine(leaves):
    """The gap in the front of the lower patty: a mine, with props of matchsticks and a tub on rails."""
    z = SLA[1] + 0.007
    host = lambda a: next(p for p, a0, a1 in leaves if (a - a0) % (2 * PI) <= a1 - a0)  # noqa: E731
    t = math.degrees(MINE) + 90
    c = P(MINE - 0.14, 1.45, z)
    p, d = thing('tub', 'iron', c, (0.19, 0.25), 0.4, lambda q: K.loft(q, [[V(x * w, y * l, h) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, l, h in ((0.13, 0.17, 0.09), (0.18, 0.22, 0.3), (0.165, 0.205, 0.3), (0.15, 0.19, 0.22))], False), None, t, at=(0, -0.25, 0.215), n=-Y)
    d('patty', lambda q: [q.blob(V(RND.uniform(-0.1, 0.1), RND.uniform(-0.14, 0.14), 0.3 + 0.03 * (i % 3)), (0.075, 0.07, 0.06), seg=7, rings=5) for i in range(9)])
    d('black', lambda q: [q.cyl(V(s * 0.12, y, 0.07), 0.065, 0.03, axis=X, seg=12) for s in (-1, 1) for y in (-0.13, 0.13)])
    d('steel', lambda q: q.cyl(V(0, -0.225, 0.215), 0.15, 0.045, axis=Y, seg=18, bev=0.01))
    # rails and sleepers, on the lettuce
    h = host(MINE - 0.1)
    fr = Matrix.Translation(P(MINE - 0.14, 0, 0)) @ Matrix.Rotation(MINE, 4, 'Z')
    q, s = Shape(), Shape()
    for y in (-0.12, 0.12):
        q.box(V(0.75, y - 0.012, z - 0.004), V(1.93, y + 0.012, z + 0.02), 0, fr)
    for x in span(0.8, 1.88, 7):
        s.box(V(x - 0.035, -0.18, z - 0.012), V(x + 0.035, 0.18, z + 0.008), 0, fr)
    deco(h, 'steel', q)
    deco(h, 'wood_b', s)
    ant('miner', P(MINE + 0.2, 1.62, z), t + 8, 'ant_b', 'helmet', ((-0.16, -0.14, 0.3), (0.12, -0.16, 0.42)), size=0.82, front=(-0.21, 0.2),
        extra=lambda d: (d('wood', lambda q: q.tube([V(-0.18, -0.12, 0.26), V(0.2, -0.17, 0.46)], [0.014, 0.014], seg=5)), d('steel', lambda q: q.tube([V(0.12, -0.19, 0.56), V(0.2, -0.17, 0.46), V(0.24, -0.13, 0.33)], [0.006, 0.022, 0.006], seg=5)),
                         d('cloth', lambda q: q.cyl(V(0, -0.15, 0.245), 0.17, 0.2, axis=Y, seg=18, bev=0.02))))


def props(wedges):
    """The timbers at the mouth of the mine, on the wedges beside it, and its sign."""
    for (p, a0, a1), a, s in ((wedges[-1], MINE - MHW, 1), (wedges[0], MINE + MHW, -1)):
        q = Shape()
        for r in (1.0, 1.42, 1.84):
            o = P(a, r, 0) + E(a + PI / 2) * s * 0.035
            bar(q, o + Z * (PA1[0] + 0.002), o + Z * (PA1[1] - 0.06), 0.075, side=E(a))
            bar(q, o + Z * (PA1[1] - 0.045), o + Z * (PA1[1] - 0.045) + E(a + PI / 2) * s * (MHW * r - 0.04), 0.075, side=E(a))
        deco(p, 'wood', q)


def vault():
    """The middle of the upper patty: the safe, and somebody who knows about safes."""
    h = PA2[1] - PA2[0]
    z = PA2[0]
    p, d = thing('safe', 'iron', C + E(T2) * 0.32 + Z * z, (0.27, 0.25), h, lambda q: q.box(V(-0.27, -0.23, 0.03), V(0.27, 0.25, h), 0.025).box(V(-0.22, -0.2, 0), V(0.22, 0.2, 0.05), 0), None, math.degrees(T2) + 270)
    d('steel', lambda q: (q.box(V(-0.21, -0.25, 0.08), V(0.21, -0.21, h - 0.05), 0.015), q.cyl(V(0.02, -0.265, 0.25), 0.075, 0.04, axis=Y, seg=16)))
    d('gold', lambda q: (K.torus(q, V(-0.12, -0.275, 0.25), 0.035, 0.009, axis=Y, seg=12, ring=5), q.cyl(V(0.02, -0.29, 0.25), 0.03, 0.02, axis=Y, seg=10)))
    ant('safecracker', C - E(T2) * 0.36 + Z * z, math.degrees(T2) + 90, 'ant_b', None, ((-0.12, -0.15, 0.3), (0.16, -0.05, 0.42)), size=0.887, mask=True,
        extra=lambda d: d('steel', lambda q: q.tube([V(0.09, -0.04, 0.45), V(0.05, -0.12, 0.36), V(-0.1, -0.16, 0.31)], [0.008] * 3, seg=4).cyl(V(-0.12, -0.17, 0.3), 0.028, 0.014, axis=Y, seg=8)))


def banquet(floor):
    """Under the bun: a long dinner on a cracker."""
    z = TOA[1] + 0.007
    at = lambda a: next(p for p, a0, a1 in floor if (a - a0) % (2 * PI) <= a1 - a0)  # noqa: E731
    a = FRONT + 10 * D2R
    c = P(a, 0.22, z)
    f = Fine()
    f.px.cyl(c + Z * 0.13, 0.52, 0.26, seg=16)
    f.look(lambda q: q.lathe([(0.0, 0.18), (0.52, 0.18), (0.55, 0.21), (0.55, 0.235), (0.52, 0.262), (0.0, 0.262)], c, seg=26).lathe([(0.3, 0.0), (0.24, 0.1), (0.3, 0.19)], c, seg=16))
    t = part('table', 'toast', f)
    q = Shape()
    for r, n in ((0.0, 1), (0.2, 6), (0.42, 13)):
        for i in range(n):
            q.cyl(c + E(2 * PI * i / n + r) * r + Z * 0.263, 0.013, 0.006, seg=6)
    decal(deco(t, 'board_b', q))
    pl, fd, cd, gl = Shape(), Shape(), Shape(), Shape()
    for i in range(5):
        o = c + E(a + 2 * PI * i / 5 + 0.0) * 0.37 + Z * 0.262
        pl.cyl(o + Z * 0.008, 0.085, 0.016, seg=14)
        fd.blob(o + Z * 0.03, (0.045, 0.04, 0.03), seg=7, rings=5)
        gl.cyl(o + E(a + 2 * PI * i / 5 + 0.9) * 0.12 + Z * 0.035, 0.02, 0.07, seg=7)
    deco(t, 'white', pl)
    deco(t, 'patty', fd)
    deco(t, 'jam', gl)
    p, d = thing('centrepiece', 'red', c + Z * 0.269, (0.166, 0.166), 0.24, lambda q: q.blob(V(0, 0, 0.13), (0.15, 0.15, 0.125), seg=16, rings=10), t, at=(0, 0, 0.25))
    d('grass_c', lambda q: [K.leaf(q, E(k * 1.256) * 0.055 + Z * 0.245, E(k * 1.256) * 0.055, E(k * 1.256 + PI / 2) * 0.02) for k in range(5)])
    guests = (('boss', 'ant_b', 'top', 'cloth', False), ('guest', 'ant', None, 'red', False), ('guest', 'ant', 'crown', 'red', False), ('guest', 'ant_b', 'cap', 'cloth_b', True), ('guest', 'ant', 'scarf', 'cloth', False))
    for i, (nm, m, hk, hm, shut) in enumerate(guests):
        b = a + 2 * PI * i / 5
        o = c + E(b) * 0.82
        aa = math.atan2(o.y - C.y, o.x - C.x)
        ex = (lambda d: d('steel', lambda q: q.tube([V(0.17, -0.14, 0.25), V(0.17, -0.17, 0.42)], [0.008, 0.012], seg=5))) if i != 3 else None
        ant(nm, o, math.degrees(b) - 90, m, hk, ((-0.12, -0.16, 0.3), (0.17, -0.14, 0.28)), host=at(aa) if i in (0, 1, 3) else None, hm=hm, shut=shut, extra=ex, mc=(0, 0, 0.15, 0.3, 0.6)[i])
    for (p, a0, a1) in floor:
        m = away(a0, a1, [])
        anchor(p, P(m + 0.75, 1.45, TOA[1]), Z)


# ===================================================================== on the rug =====================================================================
def stand(name, m, x, y, half, h, look, **k):
    return thing(name, m, V(x, y, TZ), half, h, look, **k)


def fries():
    x, y, t = -2.72, 1.72, 28
    w, dp, h = 0.62, 0.34, 1.15

    def carton(q):
        n = 12
        out = [(-0.5, -0.24), (0.5, -0.24), (0.5, 0.24), (-0.5, 0.24)]
        K.loft(q, [[V(a, b, 0) for a, b in out], [V(a * 1.24, b * 1.4, h) for a, b in out], [V(a * 1.19, b * 1.28, h) for a, b in out], [V(a * 1.1, b * 1.2, 0.8) for a, b in out]], False)
        # a high back, rounded
        q.prism([V(0.62 * math.cos(b), 0.33, h - 0.05 + 0.32 * math.sin(b)) for b in span(0, PI, n)], V(0, -0.03, 0))
    p, d = stand('carton', 'carton', x, y, (w, dp), h, carton, turn=t, at=(0, -0.345, 0.5), n=-Y, more=(((0.45, 0.34, 0.5), (0, 1, 0), 0.0),))
    d('paper', lambda q: [q.bm.faces.new([q.bm.verts.new(V(a * (1 + 0.24 * z_ / h), -(0.24 + 0.096 * z_ / h) - 0.003, z_)) for a, z_ in ((s - 0.05, 0.03), (s + 0.05, 0.03), (s + 0.05, h - 0.03), (s - 0.05, h - 0.03))]) for s in (-0.42, -0.25, 0.25, 0.42)], True)
    d('yolk', lambda q: q.cyl(V(0, -0.31, 0.5), 0.25, 0.07, axis=Y, seg=26, bev=0.015))
    rng = random.Random(12)

    def bunch(q):
        for i in range(30):
            a, b = rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.2)
            L = rng.uniform(0.45, 0.95)
            g = Matrix.Translation(V(a, b, -0.12)) @ Matrix.Rotation(rng.uniform(-0.25, 0.25) + a * 0.35, 4, 'Y') @ Matrix.Rotation(rng.uniform(-0.2, 0.2) - b * 0.6, 4, 'X') @ Matrix.Rotation(rng.uniform(0, 1.5), 4, 'Z')
            q.box(V(-0.045, -0.045, 0), V(0.045, 0.045, L), 0.01, g)
        q.box(V(-0.5, -0.2, -0.2), V(0.5, 0.2, 0.05), 0.0)
        q.box(V(-0.44, -0.17, 0.6), V(0.4, 0.17, 0.71), 0.02, Matrix.Rotation(0.06, 4, 'Y'))
    g = at_(V(x, y, TZ + h + 0.007), t)
    f = Fine()
    f.px.box(V(-0.5, -0.2, 0), V(0.5, 0.2, 0.7), 0, g)
    f.look(lambda q: place_into(q, bunch, g))
    fr = part('fries', 'fry', f)
    anchor(p, g @ V(-0.3, 0, -0.007), Z)
    # one sits on top to see whether anybody comes
    ant('lookout', g @ V(0.13, 0, 0.707), t + 30, 'ant', 'cap', ((-0.08, -0.2, 0.46), (0.08, -0.2, 0.46)), host=fr, hm='cloth', extra=lambda d: d('black', lambda q: [q.cyl(V(s * 0.04, -0.19, 0.465), 0.036, 0.13, axis=Y, r2=0.028, seg=9) for s in (-1, 1)]))
    scr(fr, g @ V(-0.36, 0, 0.7), Z, min_cx=0.1)


def cola():
    x, y = 2.72, 1.62
    p, d = stand('cola', 'cup', x, y, (0.44, 0.44), 1.75, lambda q: q.lathe([(0.0, 0.0), (0.42, 0.0), (0.43, 0.03), (0.585, 1.72), (0.55, 1.72), (0.5, 1.5), (0.0, 1.5)], seg=36), at=(0, -0.51, 0.62), n=(0, -1, 0.0), turn=32, more=(((0, 0.51, 0.62), (0, 1, 0), 0.1),))
    p_r = lambda z: 0.43 + 0.155 * z / 1.72  # noqa: E731

    def wave(q):
        for z0, w in ((0.95, 0.1), (1.2, 0.05)):
            K.skin(q, lambda a, s: (E(a) * (p_r(z0 + 0.1 * math.sin(a * 2)) + 0.0) + Z * (z0 + 0.1 * math.sin(a * 2) + s * w), E(a)), (0, 2 * PI), (-1, 1), (44, 1), 0.007)
    d('paper', wave, True)
    d('paper', lambda q: [q.cyl(V(0, s * 0.485, 0.62), 0.24, 0.05, axis=Y, seg=24, bev=0.012) for s in (-1, 1)])

    def word(q):
        K.letters(q, 'COLA', facing(V(0, 0, 0), -Y), 0.24, 0.012, 0.008, 1.0, 0.25)
        K.bend(q, lambda v: E(-PI / 2 + v.x / 0.55) * (p_r(1.42) + 0.005 - v.y) + Z * (1.43 + v.z))
    d('white', word, True)
    g = at_(V(x, y, TZ + 1.757), 32)
    f = Fine()
    f.px.cyl(g @ V(0, 0, 0.075), 0.6, 0.15, seg=20)
    f.look(lambda q: place_into(q, lambda s: s.lathe([(0.56, -0.05), (0.62, -0.03), (0.62, 0.05), (0.58, 0.07), (0.56, 0.13), (0.53, 0.15), (0.0, 0.15)], seg=36), g))
    l_ = part('cup_lid', 'lid', f)
    anchor(p, g @ V(0.2, 0.0, -0.007), Z)
    q, r = Shape(), Shape()
    for i in range(9):
        (q if i % 2 else r).tube([g @ V(-0.3, 0.12, 0.14 + 0.1 * i), g @ V(-0.3, 0.12, 0.241 + 0.1 * i)], [0.05, 0.05], seg=10)
    r.tube([g @ V(-0.3, 0.12, 1.04), g @ V(-0.31, 0.11, 1.13), g @ V(-0.4, 0.04, 1.22), g @ V(-0.62, -0.12, 1.3)], [0.05] * 4, seg=10)
    deco(l_, 'straw', r)
    deco(l_, 'red', q)
    scr(l_, g @ V(-0.25, -0.33, 0.15), Z, True)
    # a day off: a deckchair under a cocktail parasol
    h = g @ at_(V(0.24, 0.02, 0.157), 8)
    f = Fine()
    f.px.box(V(-0.2, -0.25, 0), V(0.2, 0.25, 0.42), 0, h)
    f.look(lambda q: [(bar(q, h @ V(s * 0.16, -0.27, 0.02), h @ V(s * 0.16, 0.24, 0.36), 0.025, side=X), bar(q, h @ V(s * 0.16, 0.2, 0.0), h @ V(s * 0.16, -0.12, 0.24), 0.025, side=X)) for s in (-1, 1)])
    c = g @ V(0.42, 0.28, 0.157)
    top = c + Z * 0.95

    def cloth(q, odd):
        n = 12
        for i in range(n):
            if i % 2 != odd:
                continue
            a, b = 2 * PI * i / n, 2 * PI * (i + 1) / n
            for r0, z0, r1, z1 in ((0.02, 0.0, 0.25, -0.05), (0.25, -0.05, 0.46, -0.16)):
                for s in (0, 1):
                    v = [top + E(a) * r0 + Z * (z0 - 0.012 * s), top + E(a) * r1 + Z * (z1 - 0.012 * s), top + E(b) * r1 + Z * (z1 - 0.012 * s), top + E(b) * r0 + Z * (z0 - 0.012 * s)]
                    q.bm.faces.new([q.bm.verts.new(t) for t in (reversed(v) if s else v)])
    f.px.cyl(c + Z * 0.86, 0.44, 0.2, seg=12)
    f.px.cyl(c + Z * 0.39, 0.03, 0.78, seg=8)
    p = part('deckchair', 'wood', f)
    anchor(l_, g @ V(0.24, 0.02, 0.15), Z)
    for k, m in enumerate(('cloth_b', 'white')):
        q = Shape()
        cloth(q, k)
        deco(p, m, q)

    def d(m, fn):
        q = Shape()
        place_into(q, fn, h)
        deco(p, m, q)
    d('cloth', lambda q: K.sheet(q, [[V(-0.15 + 0.3 * i / 3, -0.27 + 0.5 * j / 6, 0.02 + 0.335 * j / 6 - 0.05 * math.sin(PI * j / 6)) for j in range(7)] for i in range(4)], 0.012))
    gg = Matrix.Translation(V(0, 0.0, 0.2)) @ Matrix.Rotation(-0.95, 4, 'X') @ Matrix.Translation(V(0, 0.0, -0.22)) @ Matrix.Scale(0.95, 4)
    d('ant', lambda q: place_into(q, lambda s: ant_body(s, ((-0.13, -0.06, 0.4), (0.18, -0.1, 0.25))), gg))
    d('black', lambda q: place_into(q, lambda s: [s.blob(V(k * 0.042, -0.105, 0.462), (0.036, 0.02, 0.03), seg=8, rings=5) for k in (-1, 1)] + [s.tube([V(-0.05, -0.11, 0.47), V(0.05, -0.11, 0.47)], [0.007] * 2, seg=4)], gg))
    deco(p, 'stick', Shape().tube([c, top + Z * 0.02], [0.02, 0.02], seg=6).blob(top + Z * 0.0, (0.19, 0.19, 0.022), seg=14, rings=5))
    scr(p, top + Z * 0.02, Z, True)


def snail():
    """The getaway car."""
    x, y, t = 2.3, -2.12, -22
    g = at_(V(x, y, TZ), t + 90)                    # it looks to +x of its own, drawn along -y

    def body(q):
        rows = []
        for u, w, h in ((-0.98, 0.05, 0.05), (-0.93, 0.15, 0.13), (-0.75, 0.2, 0.2), (-0.4, 0.23, 0.22), (0.0, 0.24, 0.22), (0.4, 0.2, 0.18), (0.8, 0.12, 0.1), (1.02, 0.02, 0.025)):
            rows.append([V(math.cos(b) * w * (1.25 if math.sin(b) < -0.2 else 1), u, max(0.0, h * 0.5 + math.sin(b) * h * 0.56)) for b in span(0, 2 * PI, 16)[:-1]])
        K.loft(q, rows)
        K.blend(q, [(V(0, -0.78, 0.22), (0.15, 0.17, 0.15)), (V(0, -0.92, 0.36), (0.125, 0.13, 0.17)), (V(0, -0.98, 0.48), (0.125, 0.12, 0.11))], 0.045)
        for s in (-1, 1):
            q.tube([V(s * 0.06, -0.99, 0.55), V(s * 0.1, -1.04, 0.72), V(s * 0.13, -1.05, 0.84)], [0.03, 0.022, 0.02], seg=7).tube([V(s * 0.05, -1.08, 0.44), V(s * 0.09, -1.17, 0.42)], [0.018, 0.012], seg=6)
    f = Fine()
    f.px.box(V(-0.22, -1.0, 0), V(0.22, 0.9, 0.24), 0, g)
    f.look(lambda q: place_into(q, body, g))
    p = part('snail', 'snail', f)

    def d(host, m, fn, paint=False):
        q = Shape()
        place_into(q, fn, g)
        o = deco(host, m, q)
        return decal(o) if paint else o
    d(p, 'white', lambda q: [q.blob(V(s * 0.13, -1.06, 0.87), (0.052, 0.05, 0.055), seg=10, rings=7) for s in (-1, 1)])
    d(p, 'black', lambda q: [q.blob(V(s * 0.132, -1.1, 0.875), (0.023, 0.016, 0.027), seg=7, rings=5) for s in (-1, 1)] + [q.tube([V(-0.06, -1.085, 0.43), V(0, -1.1, 0.415), V(0.06, -1.085, 0.43)], [0.007] * 3, seg=4)])
    d(p, 'cloth', lambda q: K.torus(q, V(0, -0.92, 0.335), 0.13, 0.03, axis=V(0, -0.35, 1), seg=18, ring=6))
    # a number plate
    d(p, 'yolk', lambda q: q.box(V(-0.17, 0.86, 0.06), V(0.17, 0.885, 0.2), 0.01))
    q = Shape()
    K.letters(q, 'SL-4K', g @ facing(V(0, 0.886, 0.13), Y), 0.075, 0.006, 0.003, 1.05)
    decal(deco(p, 'black', q))
    # the shell, with the loot tied on
    c = V(0, 0.18, 0.69)
    f = Fine()
    f.px.box(V(-0.2, -0.2, 0.247), V(0.2, 0.56, 1.14), 0, g)

    def turns(rho, b):
        """Where a point on the side of the shell is between two windings: 0 to 1."""
        return (math.log(max(rho, 0.015) / 0.45) / math.log(0.42) - b / (2 * PI)) % 1.0

    def shell(q):
        n, m = 56, 17
        for sx in (-1, 1):
            rows = []
            for i in range(m + 1):
                u = i / m
                row = []
                for j in range(n):
                    b = 2 * PI * j / n
                    rho = 0.45 * math.sin(u * PI / 2) + 0.004
                    k = turns(rho, b)
                    w = 0.23 * math.cos(u * PI / 2) ** 0.75 * (0.62 + 0.55 * math.sin(PI * k) ** 0.6) + 0.07 * (1 - u) ** 2
                    row.append(c + V(sx * w, rho * math.cos(b), rho * math.sin(b)))
                rows.append(row if sx > 0 else list(reversed(row)))
            K.loft(q, rows)
    f.look(lambda q: place_into(q, shell, g))
    s_ = part('shell', 'shell', f)
    d(s_, 'wood', lambda q: q.box(V(-0.2, 0.0, 1.1), V(0.2, 0.44, 1.14), 0.01).box(V(-0.2, 0.0, 1.14), V(-0.17, 0.44, 1.22), 0).box(V(0.17, 0.0, 1.14), V(0.2, 0.44, 1.22), 0))
    d(s_, 'stick', lambda q: [K.torus(q, V(0, y_, 0.7), 0.44, 0.014, axis=Y, seg=26, ring=5, a0=-20, a1=200) for y_ in (0.06, 0.36)])
    anchor(p, g @ V(0, 0.18, 0.24), Z)
    anchor(s_, g @ V(0, 0.22, 1.14), Z)
    ld, dd = thing('loot', 'cheese', g @ V(0, 0.22, 1.147), (0.166, 0.21), 0.34, lambda q: q.prism([V(-0.17, -0.19, 0), V(0.17, -0.19, 0), V(0.17, 0.2, 0), V(-0.17, 0.2, 0)], Z * 0.13, 0.02), None, t + 90, at=(0, 0, 0.34))
    dd('tomato', lambda q: q.blob(V(0, 0, 0.22), (0.17, 0.17, 0.12), seg=16, rings=9))
    dd('lettuce', lambda q: [q.blob(V(0.13 * math.cos(b), 0.15 * math.sin(b), 0.14), (0.09, 0.09, 0.02), seg=8, rings=4) for b in span(0, 2 * PI, 7)[:-1]])
    # the driver, right behind its head
    ant('driver', g @ V(0, -0.5, 0.247), t + 90, 'ant_b', 'cap', ((-0.12, -0.2, 0.3), (0.12, -0.2, 0.3)), host=p, hm='cloth_b', mask=True, extra=lambda dn: dn('stick', lambda q: [q.tube([V(k * 0.12, -0.2, 0.3), V(k * 0.1, -0.36, 0.2), V(k * 0.08, -0.5, 0.18)], [0.009] * 3, seg=4) for k in (-1, 1)]))
    scr(p, g @ V(0, 0.76, 0.24), Z, True)


def front():
    # ----- four legs under a slice of tomato, off to the left
    o = V(-2.45, -2.02, TZ)
    t = -62
    g = at_(o, t)
    for k, (y, m) in enumerate(((-0.3, 'ant'), (0.3, 'ant_b'))):
        ant('bearer', g @ V(0.0, y, 0), t, m, None, ((-0.12, -0.02, 0.52), (0.12, -0.02, 0.52)), mc=0)
    f = Fine()
    zt = 0.5305
    f.px.cyl(g @ V(0, 0, zt + 0.09), 0.6, 0.165, seg=18)
    f.look(lambda q: q.lathe([(0.0, zt + 0.008), (0.6, zt + 0.008), (0.64, zt + 0.04), (0.645, zt + 0.09), (0.635, zt + 0.14), (0.6, zt + 0.172), (0.0, zt + 0.172)], o, seg=34))
    p = part('slice', 'tomato', f)
    q, r = Shape(), Shape()
    for i in range(6):
        b = 2 * PI * i / 6 + 0.3
        c = o + E(b) * 0.37 + Z * (zt + 0.174)
        q.bm.faces.new([q.bm.verts.new(c + E(b) * (0.16 * math.cos(s)) + E(b + PI / 2) * (0.14 * math.sin(s) * (1 + 0.3 * math.cos(s)))) for s in span(0, 2 * PI, 12)[:-1]])
        for s in (-0.6, 0.6, 2.4):
            r.blob(c + E(b + s) * 0.075, (0.026, 0.017, 0.006), seg=5, rings=3)
    decal(deco(p, 'tomato_b', q))
    decal(deco(p, 'pip', r))
    scr(p, o + Z * (zt + 0.172), Z, True)
    # ----- the foreman, and what the foreman thinks of crumbs
    ant('foreman', V(-1.02, -2.3, TZ), 4, 'ant_b', 'helmet', ((-0.13, -0.24, 0.4), (0.17, -0.1, 0.22)), extra=lambda d: (d('yolk', lambda q: q.cyl(V(-0.06, -0.25, 0.42), 0.03, 0.2, axis=V(0.1, 1, 0.05), r2=0.008, seg=12).cyl(V(-0.075, -0.36, 0.42), 0.085, 0.1, axis=V(0.1, 1, 0.05), r2=0.03, seg=12)), d('red', lambda q: q.box(V(-0.1, -0.06, 0.24), V(0.1, 0.05, 0.34), 0.02))))
    s0 = V(0.28, -2.35, TZ)
    f = Fine().box(s0 + V(-0.44, -0.166, 0), s0 + V(0.44, 0.166, 0.15), 0.01)
    f.px.box(s0 + V(-0.44, -0.05, 0.14), s0 + V(0.44, 0.05, 0.78), 0)
    f.look(lambda q: q.box(s0 + V(-0.44, -0.05, 0.3), s0 + V(0.44, 0.05, 0.78), 0.015).cyl(s0 + V(-0.25, 0, 0.2), 0.03, 0.3, seg=8).cyl(s0 + V(0.25, 0, 0.2), 0.03, 0.3, seg=8))
    p = part('sign', 'wood', f)
    deco(p, 'paper', Shape().box(s0 + V(-0.4, -0.058, 0.34), s0 + V(0.4, -0.04, 0.74), 0.006))
    for i, w in enumerate(('NIET', 'MORSEN!')):
        K.text(B, p, 'print', w, facing(s0 + V(0, -0.058, 0.63 - 0.17 * i), -Y), 0.115, 0.006, 0.003)
    scr(p, s0 + Z * 0.78, Z, True)
    anchor(rug_at(s0.x, s0.y), V(s0.x, s0.y, M1), Z)
    # ----- a ladder of matches, up to the lettuce
    a = FRONT - 96 * D2R
    lo, hi = P(a, 2.98, TZ), P(a, 2.72, 2.95)
    u = (hi - lo).normalized()
    s = E(a + PI / 2)
    n = s.cross(u)
    if n.dot(E(a)) < 0:
        n = -n
    fr = K.frame(lo, u.cross(n), u, n)
    L = (hi - lo).length
    f = Fine()
    f.px.box(V(-0.17, 0, -0.03), V(0.17, L, 0.03), 0, fr)
    f.look(lambda q: [q.box(V(k * 0.15 - 0.025, 0, -0.025), V(k * 0.15 + 0.025, L - 0.09, 0.025), 0.004, fr) for k in (-1, 1)] + [q.box(V(-0.17, y_, -0.015), V(0.17, y_ + 0.03, 0.015), 0, fr) for y_ in span(0.1, L - 0.2, 9)])
    f.px.box(V(-0.17, 0.45, 0.0), V(0.17, 0.87, 0.27), 0, fr)
    p = part('ladder', 'wood', f)
    deco(p, 'red', Shape().blob(fr @ V(-0.15, L - 0.06, 0), (0.04, 0.04, 0.055), seg=8, rings=6).blob(fr @ V(0.15, L - 0.06, 0), (0.04, 0.04, 0.055), seg=8, rings=6))
    g = fr @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0.36), (0, 1, 0, 0.12), (0, 0, 0, 1)))
    q = Shape()
    place_into(q, lambda t_: ant_body(t_, ((-0.12, -0.1, 0.56), (0.12, -0.1, 0.46)), ((-0.14, -0.1, 0.3), (0.14, -0.1, 0.2))), g)
    deco(p, 'ant', q)
    q = Shape()
    place_into(q, lambda t_: sack(t_, (0, 0.05, 0.27), 0.155), g)
    deco(p, 'cloth_b', q)
    scr(p, fr @ V(0, 0.64, 0.275), n, True)


def sides():
    # ----- a tub of sauce, and somebody fishing in it
    o = (3.02, -0.42)
    p, d = stand('tub', 'paper', *o, (0.36, 0.36), 0.44, lambda q: q.lathe([(0.0, 0.0), (0.28, 0.0), (0.39, 0.4), (0.415, 0.42), (0.4, 0.44), (0.36, 0.42), (0.34, 0.34), (0.0, 0.34)], seg=30), at=(0.36, 0, 0.21), n=(1, 0, 0), turn=0)
    d('sauce', lambda q: q.cyl(V(0, 0, 0.35), 0.35, 0.03, seg=28))
    d('print', lambda q: [q.cyl(V(0.33, 0, 0.21), 0.17, 0.05, axis=X, seg=18, bev=0.01)])
    d('fry', lambda q: q.box(V(-0.045, -0.045, 0), V(0.045, 0.045, 0.75), 0.01, Matrix.Translation(V(-0.12, 0.12, 0.25)) @ Matrix.Rotation(0.35, 4, 'X') @ Matrix.Rotation(-0.35, 4, 'Y')))
    ant('angler', V(3.0, -1.12, TZ), 178, 'ant', 'cap', ((-0.12, -0.17, 0.33), (0.12, -0.17, 0.36)), hm='grass_b', extra=lambda d_: (d_('stick', lambda q: q.tube([V(0.12, -0.12, 0.3), V(0.08, -0.32, 0.62), V(0.03, -0.6, 0.8)], [0.014, 0.011, 0.007], seg=5)), d_('white', lambda q: q.tube([V(0.03, -0.6, 0.8), V(0.02, -0.64, 0.37)], [0.004, 0.004], seg=3)), d_('red', lambda q: q.blob(V(0.02, -0.64, 0.38), (0.025,) * 3, seg=7, rings=5))))
    # ----- the field guide, open on the wrong page, with a critic on it
    c = V(-3.0, 0.02, TZ)
    p, d = thing('book', 'cloth', c, (0.36, 0.46), 0.17, lambda q: q.box(V(-0.38, -0.48, 0), V(0.38, 0.48, 0.025), 0.006).box(V(-0.38, -0.48, 0.145), V(0.38, 0.48, 0.17), 0.006).box(V(-0.385, -0.48, 0), V(-0.36, 0.48, 0.17), 0.006), None, 72, at=(0.25, 0.3, 0.17))
    d('paper', lambda q: q.box(V(-0.365, -0.45, 0.02), V(0.35, 0.45, 0.15), 0.0))
    d('yolk', lambda q: q.box(V(-0.26, -0.4, 0.168), V(0.3, 0.02, 0.174), 0), True)
    q = Shape()
    g = at_(c, 72)
    for i, w in enumerate(('WELKE', 'MIER IS', 'DAT?')):
        K.letters(q, w, g @ Matrix.Translation(V(0.02, -0.07 - 0.12 * i, 0.174)), 0.085, 0.005, 0.003)
    decal(deco(p, 'black', q))
    ant('reader', g @ V(-0.2, 0.22, 0.177), 40, 'ant', None, ((-0.12, -0.19, 0.42), (0.17, -0.1, 0.2)), host=None, extra=lambda d_: (d_('steel', lambda q: K.torus(q, V(-0.04, -0.2, 0.46), 0.06, 0.01, axis=Y, seg=16, ring=5).tube([V(-0.08, -0.2, 0.41), V(-0.14, -0.19, 0.34)], [0.01, 0.012], seg=5)), d_('glass', lambda q: q.cyl(V(-0.04, -0.2, 0.46), 0.055, 0.006, axis=Y, seg=14))))
    anchor(p, g @ V(-0.2, 0.22, 0.17), Z)
    # ----- sunglasses in the grass, from whoever ordered this
    o = V(-0.1, 2.92, U1 + 0.007)

    def frame_(q):
        for s in (-1, 1):
            K.torus(q, V(s * 0.4, 0.14, 0.24), 0.27, 0.04, axis=V(0, 1, 0.25), seg=26, ring=7)
            q.tube([V(s * 0.67, 0.12, 0.33), V(s * 0.7, -0.05, 0.24), V(s * 0.66, -0.2, 0.05)], [0.035, 0.035, 0.03], seg=7)
        q.tube([V(-0.14, 0.13, 0.3), V(0, 0.13, 0.34), V(0.14, 0.13, 0.3)], [0.035] * 3, seg=7)
    p, d = thing('sunglasses', 'red', o, (0.68, 0.17), 0.42, frame_, None, 0, at=(0.4, 0.185, 0.24), n=(0, 1, 0), more=(((-0.4, 0.185, 0.24), (0, 1, 0), 0.0),))
    d('lens', lambda q: [q.cyl(V(s * 0.4, 0.14, 0.24), 0.255, 0.035, axis=V(0, 1, 0.25), seg=24) for s in (-1, 1)])
    anchor(TURF[1, 1], V(-0.1, 2.92, U1), Z)


# ===================================================================== the nest =====================================================================
def den(s, name, m, c, hx, z, look, turn=0.0, h=0.52, mc=0.0, x=0.0):
    """Something in a burrow, drawn around c. The screw is in front, z high; the hidden one is at the back, out of its way."""
    c2 = at_(c, turn) @ V(0, 0.12, 0)
    back = Matrix.Translation(V(0, -0.12, 0))
    p, d = thing(name, m, c2, (hx, 0.302), h, lambda q: place_into(q, look, back), None, turn=turn, mc=mc, at=(x, -0.305, z), n=-Y)
    anchor(s, at_(c2, turn) @ V(0, 0.12, 0) - Z * 0.007, Z, mc)
    return lambda m2, fn, paint=False: d(m2, lambda q: place_into(q, fn, back), paint)


def den_ant(s, name, c, turn=0.0, m='ant', kind=None, hands=HANDS, shield='cloth', hm='red', extra=None, mask=False, shut=False, mc=0.0, size=0.94):
    k = Matrix.Scale(size, 4)
    d0 = den(s, name, m, c, 0.17, 0.2, lambda q: place_into(q, lambda t: ant_body(t, hands), k), turn, 0.56, mc)
    d = lambda m2, fn, paint=False: d0(m2, lambda q: place_into(q, fn, k), paint)  # noqa: E731
    hat(d, kind, hm)
    ant_face(d, shut, mask)
    if shield:                                    # an apron or a sash that carries the screw
        d0(shield, lambda q: q.cyl(V(0, -0.115, 0.2), 0.15, 0.14, axis=Y, seg=18, bev=0.02))
    if extra:
        extra(d)
    return d


def below():
    y = -GY + 0.27
    zf = PLAN[2] + 0.007
    # ----- front left: how it is going to be done
    s = SOIL[0, 0]
    x0 = -GX + PLAN[0]
    d = den(s, 'blackboard', 'plan', V(x0 + 1.45, y + 0.06, zf), 0.4, 0.27, lambda q: q.box(V(-0.44, -0.0, 0.1), V(0.44, 0.03, 0.6), 0.006), 0, 0.6, x=0.24)
    d('wood', lambda q: [bar(q, V(k * 0.44, 0.015, 0.0), V(k * 0.44, 0.015, 0.62), 0.035) for k in (-1, 1)] + [bar(q, V(-0.44, 0.015, z), V(0.44, 0.015, z), 0.035) for z in (0.1, 0.6)])
    d('cheese', lambda q: q.cyl(V(0.24, -0.09, 0.27), 0.14, 0.19, axis=Y, seg=20, bev=0.02))

    def chalk(q):
        for k, (w, z, h) in enumerate(((0.13, 0.2, 0.035), (0.15, 0.25, 0.015), (0.13, 0.29, 0.03), (0.15, 0.335, 0.015))):
            q.box(V(-0.29 - w, -0.004, z), V(-0.29 + w, 0.002, z + h))
        for a, b in zip(span(0, PI, 8), span(0, PI, 8)[1:]):
            bar(q, V(-0.29 + 0.13 * math.cos(a), -0.002, 0.375 + 0.12 * math.sin(a)), V(-0.29 + 0.13 * math.cos(b), -0.002, 0.375 + 0.12 * math.sin(b)), 0.004, 0.012)
        bar(q, V(-0.42, -0.002, 0.375), V(-0.16, -0.002, 0.375), 0.004, 0.012)
        for a, b in (((0.4, 0.52), (-0.08, 0.47)), ((-0.08, 0.47), (-0.02, 0.52)), ((-0.08, 0.47), (-0.01, 0.44)), ((0.06, 0.2), (-0.1, 0.27)), ((-0.1, 0.27), (-0.02, 0.28)), ((-0.1, 0.27), (-0.06, 0.2))):
            bar(q, V(a[0], -0.002, a[1]), V(b[0], -0.002, b[1]), 0.004, 0.012)
    d('white', chalk, True)
    den_ant(s, 'planner', V(x0 + 0.62, y, zf), 12, 'ant_b', 'cap', ((-0.16, -0.12, 0.3), (0.24, -0.02, 0.4)), 'cloth_b', 'red', lambda d: d('wood', lambda q: q.tube([V(0.22, -0.03, 0.36), V(0.42, 0.03, 0.56)], [0.01, 0.006], seg=5)))
    den_ant(s, 'pupil', V(x0 + 2.3, y, zf), -14, 'ant', None, ((-0.17, -0.12, 0.27), (0.13, -0.02, 0.62)), 'cloth', mask=True)
    # ----- front right: the larder
    s = SOIL[1, 0]
    x0 = e_ + STORE[0]
    d = den(s, 'jam', 'jam', V(x0 + 0.5, y + 0.02, zf), 0.25, 0.24, lambda q: q.cyl(V(0, 0, 0.22), 0.225, 0.42, seg=22, bev=0.04), 0, 0.56)
    d('glass', lambda q: q.lathe([(0.23, 0.0), (0.25, 0.04), (0.25, 0.42), (0.2, 0.48), (0.0, 0.48)], seg=22))
    d('rug_b', lambda q: q.lathe([(0.28, 0.42), (0.22, 0.5), (0.215, 0.55), (0.0, 0.56)], seg=22))
    d('paper', lambda q: q.cyl(V(0, -0.19, 0.24), 0.15, 0.09, axis=Y, seg=22, bev=0.008))
    d = den(s, 'sugar', 'white', V(x0 + 1.2, y + 0.02, zf), 0.3, 0.2, lambda q: [q.box(V(a, b, c), V(a + 0.27, b + 0.24, c + 0.235), 0.02) for a, b, c in ((-0.29, -0.14, 0), (0.0, -0.15, 0), (-0.14, -0.12, 0.24))], 4, 0.48)
    d('red', lambda q: q.cyl(V(0, -0.16, 0.2), 0.14, 0.05, axis=Y, seg=20, bev=0.01).box(V(-0.3, -0.158, 0.17), V(0.28, -0.14, 0.23), 0))
    den_ant(s, 'storekeeper', V(x0 + 1.86, y, zf), -8, 'ant', 'scarf', ((-0.16, -0.17, 0.3), (0.16, -0.17, 0.32)), 'paper', 'rug_b', lambda d: d('wood', lambda q: q.box(V(-0.2, -0.24, 0.3), V(0.04, -0.21, 0.46), 0.006)))
    d = den(s, 'barrel', 'wood', V(x0 + 2.5, y + 0.04, zf), 0.22, 0.24, lambda q: q.lathe([(0.0, 0.0), (0.18, 0.0), (0.225, 0.14), (0.23, 0.24), (0.225, 0.33), (0.19, 0.46), (0.16, 0.46), (0.16, 0.42), (0.0, 0.42)], seg=20), 0, 0.5, 0.2)
    d('iron', lambda q: [K.torus(q, V(0, 0, z), r, 0.012, seg=24, ring=4) for z, r in ((0.08, 0.205), (0.39, 0.21))] + [q.cyl(V(0, -0.2, 0.24), 0.14, 0.04, axis=Y, seg=18, bev=0.008)])
    d('pickle', lambda q: [q.blob(V(a, b, 0.46), (0.05, 0.05, 0.09), seg=8, rings=6) for a, b in ((-0.07, 0.02), (0.05, -0.06), (0.05, 0.08))])
    # ----- on the right: the queen, and the next generation
    s = SOIL[1, 1]
    xx = GX - 0.27
    y0 = e_ + NURSERY[0]
    d = den_ant(s, 'queen', V(xx, y0 + 0.42, zf), 90, 'ant_b', 'crown', ((-0.17, -0.1, 0.25), (0.17, -0.14, 0.36)), 'gold', extra=lambda d: (d('red', lambda q: q.lathe([(0.17, 0.02), (0.13, 0.2), (0.08, 0.34), (0.0, 0.35)], V(0, 0.05, 0), seg=16)), d('white', lambda q: K.torus(q, V(0, 0, 0.35), 0.07, 0.03, seg=14, ring=6)), d('gold', lambda q: q.tube([V(0.17, -0.14, 0.1), V(0.17, -0.14, 0.5)], [0.012, 0.012], seg=5).blob(V(0.17, -0.14, 0.53), (0.035,) * 3, seg=8, rings=6))))
    for k, yy in enumerate((y0 + 1.08, y0 + 1.68)):
        d = den(s, 'cradle', ('cloth', 'cloth_b')[k], V(xx, yy, zf), 0.24, 0.17, lambda q: q.lathe([(0.2, 0.0), (0.24, 0.02), (0.245, 0.17), (0.215, 0.2), (0.2, 0.17), (0.18, 0.08), (0.0, 0.08)], V(0, 0.02, 0), seg=24), 90, 0.42, 0.0 if k == 0 else 0.15)
        d('white', lambda q: q.blob(V(0, 0.02, 0.15), (0.185, 0.185, 0.06), seg=14, rings=6).cyl(V(0, -0.1, 0.17), 0.14, 0.17, axis=Y, seg=20, bev=0.02))
        d('larva', lambda q: K.blend(q, [(V(0.0, 0.1, 0.24), (0.1, 0.08, 0.09)), (V(0, 0.03, 0.25), (0.085, 0.08, 0.08)), (V(0, -0.03, 0.3), (0.075, 0.065, 0.07))], 0.025))
        d('black', lambda q: [q.blob(V(j * 0.03, -0.09, 0.315), (0.01, 0.007, 0.004 if k else 0.013), seg=6, rings=4) for j in (-1, 1)])
        d('red', lambda q: q.blob(V(0, -0.1, 0.285), (0.016, 0.014, 0.016), seg=6, rings=4))
    # ----- at the back: the evening concert
    s = SOIL[0, 1]
    yb = GY - 0.27
    xr = -e_ - CONCERT[0]
    d = den(s, 'cricket', 'cricket', V(xr - 0.45, yb, zf), 0.2, 0.17, lambda q: K.blend(q, [(V(0, 0.04, 0.17), (0.1, 0.1, 0.17)), (V(0, -0.01, 0.42), (0.085, 0.085, 0.085))], 0.03) and [q.tube([V(k * 0.06, 0.03, 0.2), V(k * 0.22, 0.06, 0.4), V(k * 0.17, -0.02, 0.02)], [0.035, 0.022, 0.016], seg=6) for k in (-1, 1)] + [q.tube([V(k * 0.04, -0.05, 0.49), V(k * 0.12, 0.02, 0.6), V(k * 0.24, 0.12, 0.62)], [0.008, 0.007, 0.005], seg=4) for k in (-1, 1)] + [q.tube([V(-0.08, -0.02, 0.32), V(-0.18, -0.12, 0.3), V(-0.1, -0.17, 0.35)], [0.016] * 3, seg=5), q.tube([V(0.08, -0.02, 0.32), V(0.2, -0.1, 0.28), V(0.18, -0.18, 0.36)], [0.016] * 3, seg=5)], 180, 0.58)
    d('white', lambda q: [q.blob(V(k * 0.037, -0.075, 0.445), (0.03, 0.02, 0.034), seg=8, rings=5) for k in (-1, 1)])
    d('black', lambda q: [q.blob(V(k * 0.034, -0.093, 0.443), (0.013, 0.008, 0.016), seg=6, rings=4) for k in (-1, 1)] + [q.cyl(V(0, -0.12, 0.17), 0.14, 0.13, axis=Y, seg=18, bev=0.02)])
    d('wood_b', lambda q: K.blend(q, [(V(-0.09, -0.16, 0.37), (0.05, 0.03, 0.045)), (V(-0.02, -0.17, 0.38), (0.04, 0.03, 0.035))], 0.015) and [q.tube([V(0.0, -0.17, 0.38), V(0.14, -0.2, 0.41)], [0.01, 0.008], seg=5)] + [q.tube([V(-0.02, -0.21, 0.2), V(0.02, -0.21, 0.52)], [0.006, 0.006], seg=4)])
    d = den(s, 'worm', 'worm', V(xr - 1.25, yb, zf), 0.27, 0.19, lambda q: [q.tube([V(0.1, 0.04, 0.28), V(0.02, 0.02, 0.4), V(-0.06, -0.01, 0.5), V(-0.02, -0.05, 0.57)], [0.06, 0.06, 0.06, 0.05], seg=10).blob(V(-0.01, -0.06, 0.575), (0.055, 0.055, 0.05), seg=10, rings=7), q.tube([V(-0.18, 0.02, 0.3), V(-0.25, -0.02, 0.4), V(-0.3, -0.05, 0.33)], [0.05, 0.045, 0.02], seg=8)], 180, 0.56)
    d('steel', lambda q: q.lathe([(0.2, 0.0), (0.255, 0.3), (0.27, 0.31), (0.27, 0.33), (0.24, 0.33), (0.2, 0.2), (0.0, 0.2)], seg=26))
    d('white', lambda q: [q.blob(V(0.19 * math.cos(j * 1.05), 0.17 * math.sin(j * 1.05), 0.32), (0.065, 0.065, 0.05), seg=8, rings=5) for j in range(6)] + [q.cyl(V(0, -0.17, 0.19), 0.15, 0.13, axis=Y, seg=20, bev=0.02)] + [q.blob(V(-0.01 + k * 0.022, -0.1, 0.59), (0.018, 0.012, 0.02), seg=6, rings=4) for k in (-1, 1)])
    d('black', lambda q: [q.blob(V(-0.01 + k * 0.022, -0.111, 0.589), (0.008, 0.005, 0.01), seg=5, rings=4) for k in (-1, 1)])
    den_ant(s, 'dancer', V(xr - 2.1, yb, zf), 172, 'ant', 'scarf', ((-0.24, -0.06, 0.46), (0.24, -0.06, 0.44)), 'cloth_b', 'cloth', mc=0.1)


# ===================================================================== build =====================================================================
MINE, MHW = FRONT + 4 * D2R, 0.32                  # the gap in the lower patty: its middle, and half its angle
ground()
board()
bottom_bun()
LEAVES = lettuce()
W1 = split(MINE + MHW, MINE - MHW + 2 * PI, 4, 0.014, 1.95)
T1 = 45 * D2R + FRONT + 4 * D2R                    # the corners of the two slices of cheese
T2 = T1 + 45 * D2R
clear = lambda t, w: [a for a in (t + PI / 4 + k * PI / 2 for k in range(4)) if (a - w[0]) % (2 * PI) < w[1] - w[0] and min(adiff(a, w[0]), adiff(a, w[1])) > 0.14]  # noqa: E731
mine(LEAVES)
P1 = patty('patty', PA1, 1.96, 0.62, W1, lambda i, a0, a1: clear(T1, (a0, a1)) or [away(a0, a1, [T1 + k * PI / 2 for k in range(4)])], [T1 + PI / 4 + k * PI / 2 for k in range(4)], 1.0)
props(P1)
for k_, (l_, a0_, a1_) in enumerate(LEAVES):       # the leaves are held by the patty
    a_ = away(a0_, a1_, ends(W1))
    if adiff(a_, MINE) < MHW + 0.12:
        a_ = a0_ + 0.18 if adiff(a0_ + 0.18, MINE) > adiff(a1_ - 0.18, MINE) else a1_ - 0.18
    anchor(l_, P(a_, 1.5, SLA[1]), Z)
CHEESE1 = cheese(CH1, T1, 2.88, 1.96)
TS = tomatoes()
W2 = split(FRONT - 14 * D2R, FRONT + 346 * D2R, 4, 0.014, 1.9)
for t_ in TS:                                      # each tomato has its screw where one wedge covers it whole
    c_ = sum((Vector(v.co) for v in t_.data.vertices), V(0, 0, 0)) / len(t_.data.vertices)
    b_ = max((c_ + E(b) * w for b in span(0, 2 * PI, 12)[:-1] for w in (0.0, 0.25, 0.42)), key=lambda v: min([0.35] + [adiff(math.atan2(v.y - C.y, v.x - C.x), s) * math.hypot(v.x - C.x, v.y - C.y) for s in ends(W2)] + [1.7 - math.hypot(v.x - C.x, v.y - C.y), math.hypot(v.x - C.x, v.y - C.y) - 0.95]))
    anchor(t_, V(b_.x, b_.y, TOM[1]), Z)
for p_, a_ in CHEESE1:                             # and the lower cheese is held by a tomato
    best_ = max((P(a_ + d, r, 0) for d in span(-0.6, 0.6, 12) for r in (0.8, 1.0, 1.2, 1.4)), key=lambda v: max(0.68 - math.hypot(v.x - c.x, v.y - c.y) for c in (P(FRONT + 0.2 + 2 * PI * k / 5, 1.235, 0) for k in range(5))))
    anchor(p_, V(best_.x, best_.y, CH1[1]), Z)
vault()
P2 = patty('patty_top', PA2, 1.92, 0.78, W2, lambda i, a0, a1: clear(T2, (a0, a1)) or [away(a0, a1, [T2 + k * PI / 2 for k in range(4)])], [T2 + PI / 4 + k * PI / 2 for k in range(4)], 2.0)
CHEESE2 = cheese(CH2, T2, 3.74, 1.92)
BACON = bacon()
exb_, eyb_ = E(FRONT + 58 * D2R), E(FRONT + 148 * D2R)
for p_, a_ in CHEESE2:                             # under a strip of bacon
    cand_ = [(u, k * 0.64) for u in span(-1.5, 1.5, 30) for k in (-1, 0, 1)]
    good_ = [(u, v) for u, v in cand_ if adiff(math.atan2((exb_ * u + eyb_ * v).y, (exb_ * u + eyb_ * v).x), a_) * math.hypot(u, v) < math.hypot(u, v) * PI / 4 - 0.2 and math.hypot(u, v) > 0.7]
    u_, v_ = min(good_, key=lambda q: abs(math.hypot(*q) - 1.15) + abs(adiff(math.atan2((exb_ * q[0] + eyb_ * q[1]).y, (exb_ * q[0] + eyb_ * q[1]).x), a_)) * 0.5)
    anchor(p_, C + exb_ * u_ + eyb_ * v_ + Z * CH2[1], Z)
FLOOR = toast()
banquet(FLOOR)
CAP, CAPZ = top_bun()
flag(CAP, CAPZ)
abseil()
fries()
cola()
snail()
front()
sides()
below()
B.join()


def mix(a, b, t):
    t = min(1.0, max(0.0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.32, ao=0.62, edge=0.1, grime=0.08, base=0.98, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20,
                   grain={'board': ((1.2, 13, 6), 0.3), 'wood': ((4, 9, 9), 0.18), 'crumb': ((15, 15, 15), 0.16), 'toast': ((9, 9, 9), 0.25), 'fry': ((5, 5, 5), 0.14), 'rug': ((16, 16, 3), 0.1)})
    PALE, GOLD, BROWN, DARK = (1.0, 0.97, 0.9), (0.98, 0.84, 0.66), (0.83, 0.56, 0.36), (0.66, 0.38, 0.22)

    def baked(p, n):
        """A bun out of the oven: pale where it was cut, brown on top."""
        t = (p.z - DOME) / 1.5 + 0.12 * noise.noise(p * 1.4)
        return mix(PALE, GOLD, t / 0.25) if t < 0.25 else mix(GOLD, BROWN, (t - 0.25) / 0.45) if t < 0.7 else mix(BROWN, DARK, (t - 0.7) / 0.5)

    def heel(p, n):
        t = (2.5 - p.z) / 0.72 + 0.1 * noise.noise(p * 1.7)
        return mix(PALE, BROWN, t * 1.15 - 0.05)
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH' or o.name.endswith('_proxy') or not o.data.materials:
            continue
        m = o.data.materials[0].name
        if m == 'bun':
            K.tint(o, heel if o.name.startswith('crust') else baked)
        elif m == 'lettuce' and o.name.startswith('lettuce'):
            K.tint(o, lambda p, n: mix((1.0, 1.0, 0.92), (0.62, 0.8, 0.5), ((p - C - Z * p.z).length - 1.9) / 0.7))
        elif m == 'patty' and o.name.startswith('patty'):
            K.tint(o, lambda p, n: mix((1, 1, 1), (0.62, 0.52, 0.48), 0.5 + 0.9 * noise.noise(p * 3.1)))
        elif m == 'cheese':
            K.tint(o, lambda p, n: mix((1, 1, 1), (1.0, 0.86, 0.66), (0.85 - n.z) * 0.8))
        elif m == 'bacon':
            K.tint(o, lambda p, n: mix((1, 1, 1), (0.6, 0.45, 0.42), 0.3 + 0.9 * noise.noise(p * 2.2)))
B.save(ROOT, 'burger')
