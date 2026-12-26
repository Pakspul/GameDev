"""The snow globe for Unscrew: a village under a dome on a mantelpiece, where they have just finished shovelling. The cat has its paw on the glass
again, and looks the other way.

Nothing is static: the mantelpiece, the chimney's bricks and the hearth come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/snowglobe.blend and exports games/unscrew/real/snowglobe.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/snowglobe.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: first the cat, from its ears to the mouse in its belly; then the glass, from the top down; the village from its roofs to its
furniture; the snow it stands on; the foot with the stoats and their machine; the mantelpiece; and the hearth and the bricks underneath.

No deadlocks, because every screw points up, outwards, or down where nothing is below it (only the hearth stone):
  * the glass and the foot point at the cat on that side, so nothing on the cat points at the globe: it goes first;
  * in the village everything points up, except the fronts of the houses (to the front) and the roofs (up and sideways);
  * what stands on something hides its anchors.
"""
# ruff: noqa: B023, E731
import math
import os
import random
import sys

import bpy  # noqa: F401
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
import unscrew_rooms as R  # noqa: E402
from unscrew_kit import Shape, Fine, bx, sb, decal, facing, at_, duck  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(12)


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
D2R = math.pi / 180
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, opacity
B = K.Build({
    'fur': ('#d98a45', 0.9), 'fur_b': ('#b0622a', 0.9), 'fur_c': ('#f7ead6', 0.9), 'collar': ('#b8323c', 0.6), 'eye': ('#b9d65a', 0.25), 'nose': ('#e58f8a', 0.6),
    'foot': ('#8a5236', 0.5), 'foot_b': ('#6d3d28', 0.5), 'brass': ('#d9ab50', 0.34, 0.5), 'glass': ('#d5ecf5', 0.05, 0.1, 0, 0.13), 'pane': ('#bfe3ea', 0.06, 0.1, 0, 0.3),
    'snow': ('#f3f7fb', 0.85), 'snow_b': ('#dbe6f0', 0.9), 'ice': ('#a9d6ea', 0.12, 0.1),
    'wall_a': ('#c9574a', 0.8), 'wall_b': ('#e6b65c', 0.8), 'wall_c': ('#ece2cf', 0.8), 'roof': ('#4a5a78', 0.7), 'trim': ('#fbf6ea', 0.6), 'door': ('#2f6f6a', 0.55),
    'mantel': ('#efe7da', 0.5), 'mantel_b': ('#d8ccb9', 0.55), 'brick': ('#a65846', 0.92), 'brick_b': ('#8f4839', 0.92), 'brick_c': ('#bd6f58', 0.92), 'mortar': ('#d3bfae', 0.95), 'soot': ('#4b3b3a', 0.95),
    'stone': ('#8d8a90', 0.85), 'stone_b': ('#77747c', 0.85), 'stock_a': ('#c23a40', 0.9), 'stock_b': ('#2f7d5c', 0.9), 'stock_c': ('#35619c', 0.9),
    'fir': ('#2f6a4e', 0.95), 'fir_b': ('#3e8060', 0.95), 'bark': ('#6b4a36', 0.95), 'wood': ('#b98a58', 0.8), 'wood_b': ('#8f6440', 0.8), 'dark': ('#3a3540', 0.7), 'black': ('#25222b', 0.6),
    'steel': ('#8b93a0', 0.42, 0.4), 'iron': ('#4a4d58', 0.6, 0.2), 'white': ('#fbfaf6', 0.8), 'paint': ('#f8f3e6', 0.6), 'red': ('#cf3f3c', 0.5), 'plough': ('#f0a52e', 0.45), 'rubber': ('#2c2a32', 0.9),
    'c_red': ('#c8463f', 0.85), 'c_blue': ('#3a6fae', 0.85), 'c_green': ('#3f9364', 0.85), 'c_plum': ('#8a4a86', 0.85), 'c_teal': ('#2b98a3', 0.8), 'c_yellow': ('#eab13e', 0.8), 'c_pink': ('#e88fa2', 0.85), 'navy': ('#2c3557', 0.85), 'denim': ('#4c6a94', 0.9),
    'skin': ('#e3ab84', 0.7), 'skin_b': ('#8a5a3c', 0.7), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85), 'hair_c': ('#c9c6c2', 0.85), 'oilskin': ('#efc02f', 0.6),
    'mouse': ('#9d9aa3', 0.9), 'pale': ('#efe4d4', 0.9), 'pink': ('#efa3a0', 0.75), 'dorm': ('#c08a54', 0.9), 'ginger': ('#b5723a', 0.85), 'stoat': ('#f6f1e6', 0.9), 'duck': ('#ffd43c', 0.4), 'beak': ('#f28a2b', 0.5), 'wool': ('#e0566a', 0.95),
    'lamp': ('#ffe2a0', 0.4, 0.0, 2.0), 'lit': ('#ffcf7a', 0.5, 0.0, 1.3), 'fire': ('#ff8a2a', 0.5, 0.0, 2.2), 'fire_b': ('#ffd24a', 0.5, 0.0, 2.4), 'bulb_r': ('#ff6a5a', 0.4, 0.0, 1.8), 'bulb_b': ('#6fdcff', 0.4, 0.0, 1.6), 'bulb_g': ('#8df08a', 0.4, 0.0, 1.6),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
G = 0.006
GAP = 0.007

# ===================================================================== the plan =====================================================================
X0, X1, YY = -4.75, 4.75, 3.25
HZ0, HZ = 0.2, 0.45               # the hearth stone
BT = 1.92                         # the top of the bricks
MZ = 2.3                          # the mantelpiece, on which the globe and the cat stand
GX, GY = 1.5, -0.08               # the middle of the globe
FZ, GF = 3.3, 3.55                # the top of the foot, and the snow
RD, RG = 2.9, 2.98                # the dome and the slab under it
CZ = GF + 1.42                    # the middle of the dome
KX, KY = -3.05, 0.25              # the cat
OX0, OX1, OY = -1.0, 3.2, 0.0     # the fireplace: from OX0 to OX1, OY deep
S = K.Site(B, HZ, GAP, G)


class Disc(K.Site):
    """The snow in the globe: four quarters."""

    def at(self, x, y, layer='ground'):
        return self.layers['ground'][(x > GX, y > GY)]


W = Disc(B, GF, GAP, G)


def text(host, m, s, at, d, h, depth=0.012, fat=0.003, spacing=1.05, tilt=0.0):
    fr = facing(at, d) @ Matrix.Rotation(tilt * D2R, 4, 'Z')
    return decal(deco(host, m, K.letters(Shape(), s, fr, h, depth, fat, spacing, curve=2)))


def polar(c):
    """at(a, r, z) round a point, for K.sweep()."""
    return lambda a, r, z: V(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)


ROUND = polar((GX, GY))


def ring(name, m, loop, a0, a1, st=0.14, bev=0.0, at=ROUND, gap=0.006):
    big = max(r for r, _ in loop)
    f = Fine()
    K.sweep(f, loop, a0 * D2R + gap / big, a1 * D2R - gap / big, at, st, px_st=0.3)
    return part(name, m, f, bev=bev)


# ===================================================================== the hearth stone and the bricks =====================================================================
def hearthstone():
    S.layers['ground'] = S.layers['hearthstone'] = {}
    xs = (X0, -1.55, 1.6, X1)
    for i, (p, a, b, c, d) in enumerate(S.slabs('hearthstone', [(-YY, 0.0, xs), (0.0, YY, xs)], HZ0, HZ, 'stone', 0.03, 0.55)):
        xm, ym = (a + b) / 2, (c + d) / 2
        for u, v, mc in ((-0.9, -0.8, 0), (0.9, 0.8, 0), (0.0, 0.0, 0.5)):
            scr(p, V(xm + u, ym + v, HZ0), -Z, not mc, mc)
        rb = Shape()
        for k in (-1.2, -0.4, 0.4, 1.2):
            sb(rb, xm + k - 0.05, xm + k + 0.05, c + 0.12, d - 0.12, 0.15, HZ0 + 0.02, 0.01)
        for u in (-1.2, 1.2):
            for v in (-1.2, 1.2):
                rb.cyl(V(xm + u, ym + v, 0.12), 0.13, 0.2, seg=14)
        deco(p, 'stone_b', rb)
        if i == 1:              # for whoever turns it over
            q = Shape().box(V(xm - 0.66, ym - 0.94, 0.138), V(xm + 0.66, ym - 0.58, HZ0 + 0.002), 0.005)     # on the ribs
            deco(p, 'paint', q)
            decal(deco(p, 'red', K.letters(Shape(), 'DEZE KANT ONDER', K.frame(V(xm, ym - 0.76, 0.138), X, -Y, -Z), 0.1, 0.006, 0.003, 1.05, curve=2)))
        if i < 3:
            j = Shape()
            K.joints(j, max(a, OX0), min(b, OX1), c, d, HZ, 0.62, 0.5, 0.008, True)
            decal(deco(p, 'stone_b', j))


den_of = {}


def bricks():
    zt = BT - GAP
    z0 = HZ + GAP

    def clad(p, o, ex, ln, n, skip=None, seed=1):
        R.masonry(B, p, o, ex, ln, n, z0, zt, 0.36, 0.145, ('brick_b', 'brick_c'), 'mortar', 0.34, skip, 0.012, seed)
    # left of the fire, with the bed of the seven sleepers in its left side
    a, b, c, d = X0 + 0.1, OX0 - G, -3.1, OY - G
    f = Fine()
    K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 3, z0, zt, 0.42, 2.72, 0.62, 1.5, 0.95, step=0.07, even=True)
    p = den_of['left'] = part('bricks_left', 'brick', f)
    clad(p, V(a, c, z0), X, b - a, -Y, None, 1)
    clad(p, V(a, d, z0), -Y, d - c, -X, lambda u, z: 0.3 < u < 2.84 and 0.55 < z < 1.58, 2)
    clad(p, V(b, c, z0), Y, d - c, X, None, 3)
    scr(p, V(-2.0, c, 0.72), -Y, True)
    scr(p, V(-3.9, c, 0.72), -Y, False, 0.3)
    anchor(p, V(-2.6, -1.0, zt), Z)
    anchor(S.at(-2.2, -1.2), V(-2.2, -1.2, HZ), Z)
    # right of it, with the oven
    a, b, c, d = OX1 + G, X1 - 0.1, -3.1, OY - G
    f = Fine()
    K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 1, z0, zt, 0.75, 2.35, 0.62, 1.5, 0.95, step=0.07, even=True)
    p = den_of['right'] = part('bricks_right', 'brick', f)
    clad(p, V(a, c, z0), X, b - a, -Y, None, 4)
    clad(p, V(b, c, z0), Y, d - c, X, lambda u, z: 0.62 < u < 2.48 and 0.55 < z < 1.58, 5)
    clad(p, V(a, d, z0), -Y, d - c, -X, None, 6)
    scr(p, V(3.9, c, 0.95), -Y, True)
    scr(p, V(b, -0.35, 1.0), X, False, 0.4)
    anchor(p, V(3.9, -1.4, zt), Z)
    anchor(S.at(3.45, -1.2), V(3.42, -1.2, HZ), Z)
    # behind it: two halves, with the mice in the right one
    a, b, c, d = 0.2 + G, X1 - 0.1, OY + G, 3.1
    f = Fine()
    K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 2, z0, zt, 0.5, 4.0, 0.62, 1.52, 0.95, step=0.09, even=True)
    p = den_of['back'] = part('bricks_back', 'brick', f)
    clad(p, V(b, d, z0), -X, b - a, Y, lambda u, z: 0.38 < u < 4.12 and 0.55 < z < 1.6, 7)
    clad(p, V(b, c, z0), Y, d - c, X, None, 8)
    scr(p, V(b, 1.0, 1.1), X, True)
    scr(p, V(b, 2.4, 1.1), X, False, 0.3)
    anchor(p, V(2.4, 0.9, zt), Z)
    anchor(S.at(2.6, 0.9), V(2.6, 0.9, HZ), Z)
    q = Shape()
    sb(q, a, OX1, c - 0.012, c + 0.004, z0, zt)
    decal(deco(p, 'soot', q))
    a, b = X0 + 0.1, 0.2 - G
    p = den_of['back_left'] = part('bricks_back', 'brick', bx(a, b, c, d, z0, zt, step=0.45), bev=0.015)
    clad(p, V(b, d, z0), -X, b - a, Y, None, 9)
    clad(p, V(a, d, z0), -Y, d - c, -X, None, 10)
    scr(p, V(-1.2, d, 0.8), Y, True)
    scr(p, V(a, 1.9, 1.1), -X, False, 0.3)
    scr(p, V(-3.9, d, 0.8), Y, False, 0.5)
    anchor(p, V(-2.2, 1.4, zt), Z)
    # where the mice come and go: a door with a wreath, a lamp, a letter box and a window
    o = V(-2.35, d, z0)
    ar = [V(-0.3, 0, 0), V(0.3, 0, 0), V(0.3, 0, 0.62), V(0.2, 0, 0.84), V(0, 0, 0.94), V(-0.2, 0, 0.84), V(-0.3, 0, 0.62)]
    deco(p, 'stone', Shape().prism([o + V(v.x * 1.3, 0, v.z * 1.12) for v in ar], Y * 0.035, 0.008).box(o + V(-0.5, 0, 0), o + V(0.5, 0.045, 0.07), 0.01))
    deco(p, 'door', Shape().prism([o + v + V(0, 0, 0.05) for v in ar], Y * 0.06, 0.008))
    deco(p, 'fir', K.torus(Shape(), o + V(0, 0.08, 0.66), 0.13, 0.04, axis=Y, seg=18, ring=6))
    deco(p, 'red', Shape().prism([o + V(-0.02, 0.09, 0.56), o + V(-0.12, 0.09, 0.61), o + V(-0.12, 0.09, 0.5), o + V(0.0, 0.09, 0.545), o + V(0.12, 0.09, 0.5), o + V(0.12, 0.09, 0.61), o + V(0.02, 0.09, 0.56)], Y * 0.03).box(o + V(-0.12, 0.055, 0.3), o + V(0.12, 0.066, 0.36), 0))
    deco(p, 'brass', Shape().blob(o + V(-0.21, 0.08, 0.42), (0.03,) * 3, seg=8, rings=6).cyl(o + V(0.56, 0.05, 0.78), 0.02, 0.1, axis=Y, seg=8))
    deco(p, 'lamp', Shape().blob(o + V(0.56, 0.1, 0.7), (0.055, 0.055, 0.075), seg=10, rings=7))
    text(p, 'black', '7', o + V(0.0, 0.036, 0.995), Y, 0.09, 0.006, 0.003)
    w = o + V(-1.05, 0, 0.62)
    deco(p, 'trim', Shape().cyl(w, 0.27, 0.05, axis=Y, seg=24, bev=0.01))
    decal(deco(p, 'lit', Shape().cyl(w, 0.21, 0.07, axis=Y, seg=24)))
    deco(p, 'trim', Shape().box(w + V(-0.21, 0, -0.014), w + V(0.21, 0.045, 0.014), 0).box(w + V(-0.014, 0, -0.21), w + V(0.014, 0.045, 0.21), 0))
    deco(p, 'mouse', Shape().blob(w + V(0.09, 0.03, -0.12), (0.075, 0.02, 0.08), seg=12, rings=7).cyl(w + V(0.04, 0.034, -0.03), 0.04, 0.014, axis=Y, seg=12).cyl(w + V(0.15, 0.034, -0.03), 0.04, 0.014, axis=Y, seg=12))
    anchor(S.at(-2.2, 1.2), V(-2.4, 1.2, HZ), Z)
    q = Shape()
    sb(q, OX0, b, c - 0.012, c + 0.004, z0, zt)
    decal(deco(p, 'soot', q))


def mouse(d, k=1.0, at=(0, 0, 0), turn=0.0, scarf='c_red', arms=((-0.1, -0.12, 0.2), (0.1, -0.12, 0.2)), m='mouse', eyes=True):
    """A mouse sitting up, 0.45 high for k = 1, looking to -y."""
    fr = at_(at, turn, k)
    I = lambda fn: (lambda q: K.into(q, fn, fr))
    d(m, I(lambda s: K.blend(s, [(V(0, 0.02, 0.13), (0.1, 0.09, 0.13)), (V(0, -0.02, 0.3), (0.075, 0.075, 0.07)), (V(0, -0.1, 0.285), (0.03, 0.05, 0.028))], 0.032)))
    d(m, I(lambda s: [s.cyl(V(e * 0.07, 0.005, 0.385), 0.055, 0.016, axis=Y, seg=14) for e in (-1, 1)] + [s.tube([V(e * 0.07, -0.02, 0.22), V(*a)], [0.03, 0.022], seg=6).blob(V(*a), (0.026,) * 3, seg=6, rings=4) for e, a in zip((-1, 1), arms)]))
    d('pink', I(lambda s: [s.cyl(V(e * 0.07, -0.005, 0.385), 0.038, 0.012, axis=Y, seg=12) for e in (-1, 1)] + [s.blob(V(0, -0.152, 0.29), (0.014,) * 3, seg=6, rings=4), s.tube([V(0.05, 0.08, 0.04), V(0.16, 0.12, 0.05), V(0.2, 0.06, 0.12)], [0.014, 0.011, 0.005], seg=5)]))
    d('black', I(lambda s: [s.blob(V(e * 0.032, -0.082, 0.325), (0.011, 0.009, 0.013) if eyes else (0.014, 0.006, 0.003), seg=6, rings=4) for e in (-1, 1)]))
    if scarf:
        d(scarf, I(lambda s: K.hoop(s, [(0.07, 0), (0.09, 0), (0.09, 0.035), (0.07, 0.035)], V(0, 0, 0.215), seg=14)))


def dens():
    zf = 0.62
    # ---- left: the zevenslaper (dormouse, 'seven sleeper'): seven of them in one bed
    p = den_of['left']
    xf = X0 + 0.1 + 0.24
    y = lambda u: OY - G - u

    def bed(q):
        q.box(V(-0.84, -0.25, 0.0), V(0.84, 0.27, 0.12), 0.02).box(V(-0.86, 0.2, 0), V(0.86, 0.27, 0.44), 0.03)
        for e in (-1, 1):
            q.box(V(e * 0.84 - 0.03, -0.27, 0), V(e * 0.84 + 0.03, 0.27, 0.24), 0.012).blob(V(e * 0.84, 0.235, 0.46), (0.045,) * 3, seg=10, rings=7)
    q, g, d = K.den(B, p, 'bed_of_seven', 'wood', V(xf, y(1.57), zf), 0.86, 0.17, bed, -90, 0.6, GAP)
    d('white', lambda q: K.pillow(q, V(0, 0.1, 0.17), (1.6, 0.24, 0.12), None, 14))
    for i in range(7):
        u = -0.69 + 0.23 * i
        d('dorm', lambda q: K.blend(q, [(V(u, 0.04, 0.27), (0.072, 0.078, 0.068)), (V(u, -0.035, 0.258), (0.026, 0.04, 0.026))], 0.042))
        d('dorm', lambda q: [q.blob(V(u + e * 0.052, 0.07, 0.335), (0.03, 0.012, 0.032), seg=8, rings=5) for e in (-1, 1)])
        d('black', lambda q: [q.blob(V(u + e * 0.032, -0.022, 0.283), (0.014, 0.008, 0.0035), seg=6, rings=4) for e in (-1, 1)] + [q.blob(V(u, -0.075, 0.262), (0.009,) * 3, seg=6, rings=4)])
        d(('c_red', 'c_blue', 'c_green', 'c_yellow', 'c_plum', 'c_teal', 'c_pink')[i], lambda q: q.cyl(V(u, 0.085, 0.36), 0.052, 0.13, axis=V(0.25 * (-1) ** i, 0.35, 1), r2=0.008, seg=9).blob(V(u + 0.018 * (-1) ** i, 0.115, 0.42), (0.018,) * 3, seg=6, rings=4))
    n = 21
    d('c_plum', lambda q: K.sheet(q, [[V(-0.8 + 1.6 * i / n, 0.02 - 0.3 * t, 0.2 + 0.035 * abs(math.cos(math.pi * 7 * i / n + 0.35)) * (1 - 0.3 * t) - 0.16 * max(0, t - 0.75) * 4) for t in (0, 0.25, 0.5, 0.75, 0.88, 1.0)] for i in range(n + 1)], 0.03))
    d('c_yellow', lambda q: [q.box(V(-0.72 + 0.24 * k, -0.292, 0.09), V(-0.6 + 0.24 * k, -0.284, 0.17), 0) for k in range(7)])
    text(q, 'paint', 'ZEVENSLAPERS', g @ V(0, 0.196, 0.4), -X, 0.085, 0.008, 0.002, 1.2)
    # ---- right: the bread oven is a sauna for gingerbread men
    p = den_of['right']
    xf = X1 - 0.1 - 0.187
    y = lambda u: -3.1 + u
    for nm, u, w, who in (('sauna_bench', 1.18, 0.34, ((-0.17, 'white'), (0.14, 'c_red'))), ('sauna_bench', 1.9, 0.3, ((0.0, 'white'),))):
        def bench(q):
            for k in range(4):
                q.box(V(-w, 0.0 + k * 0.066, 0.2), V(w, 0.056 + k * 0.066, 0.235), 0.006).box(V(-w, -0.24 + k * 0.066, 0.075), V(w, -0.184 + k * 0.066, 0.105), 0.006)
            for e in (-1, 1):
                q.box(V(e * (w - 0.04) - 0.03, -0.24, 0), V(e * (w - 0.04) + 0.03, 0.26, 0.085), 0).box(V(e * (w - 0.04) - 0.03, 0.02, 0.08), V(e * (w - 0.04) + 0.03, 0.26, 0.21), 0)
        q, g, d = K.den(B, p, nm, 'wood', V(xf, y(u), zf), w, 0.17, bench, 90, 0.68, GAP)
        for x, towel in who:
            d('ginger', lambda s: s.cyl(V(x, 0.1, 0.55), 0.09, 0.05, axis=Y, seg=16, bev=0.012).box(V(x - 0.075, 0.07, 0.24), V(x + 0.075, 0.13, 0.48), 0.025).tube([V(x - 0.05, 0.1, 0.43), V(x - 0.16, 0.04, 0.33)], [0.04, 0.036], seg=7).tube([V(x + 0.05, 0.1, 0.43), V(x + 0.15, 0.05, 0.36)], [0.04, 0.036], seg=7).tube([V(x - 0.045, 0.09, 0.27), V(x - 0.05, -0.05, 0.27), V(x - 0.05, -0.07, 0.13)], [0.045, 0.042, 0.04], seg=7).tube([V(x + 0.045, 0.09, 0.27), V(x + 0.05, -0.05, 0.27), V(x + 0.05, -0.07, 0.13)], [0.045, 0.042, 0.04], seg=7))
            d('paint', lambda s: [s.blob(V(x + e * 0.032, 0.073, 0.57), (0.011, 0.008, 0.011), seg=6, rings=4) for e in (-1, 1)] + [s.tube([V(x - 0.035, 0.074, 0.53), V(x, 0.07, 0.515), V(x + 0.035, 0.074, 0.53)], [0.006] * 3, seg=4)] + [s.blob(V(x, 0.068, 0.36 + 0.05 * j), (0.011, 0.008, 0.011), seg=6, rings=4) for j in range(2)])
            d(towel, lambda s: s.box(V(x - 0.1, -0.055, 0.225), V(x + 0.1, 0.14, 0.31), 0.02))
        if len(who) == 1:
            d('steel', lambda s: s.cyl(V(-0.17, -0.12, 0.17), 0.06, 0.12, r2=0.07, seg=12))
            d('ice', lambda s: s.cyl(V(-0.17, -0.12, 0.225), 0.06, 0.012, seg=12))
    # its door: iron, with a hot window. Behind it nobody can see them
    yc = y(1.55)
    f = Fine()
    xw = X1 - 0.1 + GAP
    f.px.box(V(xw, yc - 0.93, 0.52), V(xw + 0.17, yc + 0.93, 1.62), 0)
    f.look(lambda q: q.box(V(xw, yc - 0.93, 0.52), V(xw + 0.09, yc + 0.93, 1.62), 0.025).box(V(xw + 0.06, yc - 0.8, 0.62), V(xw + 0.17, yc + 0.8, 1.52), 0.03))
    q = part('oven_door', 'iron', f, bev=0.01)
    text(q, 'brass', 'SAUNA', V(xw + 0.17, yc, 1.37), X, 0.17, 0.016, 0.006, 1.2)
    h = Shape()
    for e in (-1, 1):
        h.box(V(xw + 0.04, yc + 0.78, 1.07 + e * 0.32 - 0.06), V(xw + 0.19, yc + 0.95, 1.07 + e * 0.32 + 0.06), 0.012)
    h.tube([V(xw + 0.16, yc - 0.62, 0.9), V(xw + 0.24, yc - 0.62, 0.92), V(xw + 0.24, yc - 0.62, 1.16), V(xw + 0.16, yc - 0.62, 1.18)], [0.022] * 4, seg=8)
    deco(q, 'brass', h)
    t = Shape()
    t.box(V(xw + 0.165, yc - 0.34, 0.84), V(xw + 0.176, yc + 0.34, 1.14), 0)
    decal(deco(q, 'lit', t))
    t = Shape()
    for k in range(-1, 2):
        t.box(V(xw + 0.165, yc + k * 0.17 - 0.012, 0.82), V(xw + 0.19, yc + k * 0.17 + 0.012, 1.16), 0.004)
    t.box(V(xw + 0.165, yc - 0.37, 0.81), V(xw + 0.19, yc + 0.37, 0.845), 0.005).box(V(xw + 0.165, yc - 0.37, 1.135), V(xw + 0.19, yc + 0.37, 1.17), 0.005)
    deco(q, 'iron', t)
    scr(q, V(xw + 0.17, yc + 0.62, 0.74), X, True)
    scr(q, V(xw + 0.17, yc - 0.62, 0.74), X, False, 0.25)
    # ---- behind: the mice have a snow globe as well, and there's a cat in it
    p = den_of['back']
    yf = 3.1 - 0.24
    x = lambda u: X1 - 0.1 - u

    def table(q):
        q.cyl(V(0, -0.02, 0.17), 0.3, 0.05, seg=24, bev=0.01).cyl(V(0, 0, 0.08), 0.05, 0.16, seg=10).cyl(V(0, 0, 0.015), 0.16, 0.03, seg=16).box(V(-0.07, -0.3, 0.1), V(0.07, -0.2, 0.24), 0.02)
    q, g, d = K.den(B, p, 'globe_of_the_mice', 'wood', V(x(2.05), yf, zf), 0.3, 0.17, table, 180, 0.72, GAP)
    d('foot', lambda s: s.lathe([(0.2, 0.195), (0.2, 0.24), (0.165, 0.28), (0.165, 0.31)], V(0, 0, 0), seg=20))
    d('glass', lambda s: s.blob(V(0, 0, 0.47), (0.2, 0.2, 0.19), seg=20, rings=12))
    d('snow', lambda s: s.lathe([(0.15, 0.31), (0.14, 0.33), (0.02, 0.345)], V(0, 0, 0), seg=16))
    r = random.Random(3)
    d('snow', lambda s: [s.blob(V(r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12), r.uniform(0.42, 0.6)), (0.009,) * 3, seg=5, rings=3) for _ in range(16)])
    d('fur', lambda s: K.blend(s, [(V(0, 0.03, 0.4), (0.06, 0.06, 0.07)), (V(0, 0, 0.5), (0.055, 0.05, 0.048))], 0.024).cyl(V(-0.032, 0, 0.545), 0.018, 0.04, axis=V(-0.3, 0, 1), r2=0.002, seg=6).cyl(V(0.032, 0, 0.545), 0.018, 0.04, axis=V(0.3, 0, 1), r2=0.002, seg=6).tube([V(0.03, 0.07, 0.35), V(0.09, 0.03, 0.35), V(0.08, -0.05, 0.35)], [0.016, 0.014, 0.008], seg=6))
    d('black', lambda s: [s.blob(V(e * 0.02, -0.048, 0.508), (0.009, 0.006, 0.011), seg=6, rings=4) for e in (-1, 1)] + [s.blob(V(0, -0.052, 0.478), (0.012, 0.006, 0.014), seg=6, rings=4)])
    for nm, u, t, sc, arms in (('mouse_who_shakes', 1.42, 215, 'c_red', ((-0.05, -0.2, 0.33), (0.16, -0.17, 0.3))), ('mouse_who_waits', 2.72, 145, 'c_blue', ((-0.12, -0.12, 0.4), (0.12, -0.12, 0.4))), ('mouse_with_popcorn', 3.38, 165, 'c_yellow', ((-0.06, -0.14, 0.2), (0.06, -0.14, 0.2)))):
        q, g, d = K.den(B, p, nm, 'stone', V(x(u), yf, zf), 0.17, 0.17, lambda s: s.cyl(V(0, 0, 0.02), 0.14, 0.04, seg=16), t, 0.56, GAP)
        mouse(d, 1.15, (0, 0, 0.03), 0, sc, arms)
        if sc == 'c_yellow':
            d('red', lambda s: s.cyl(V(0, -0.19, 0.23), 0.045, 0.1, r2=0.062, seg=10))
            d('paint', lambda s: [s.blob(V(0.03 * math.cos(j * 2.1), -0.19 + 0.03 * math.sin(j * 2.1), 0.29 + 0.012 * (j % 3)), (0.024,) * 3, seg=6, rings=4) for j in range(7)])
    q, g, d = K.den(B, p, 'mouse_tree', 'bark', V(x(0.86), yf, zf), 0.17, 0.17, lambda s: s.cyl(V(0, 0, 0.09), 0.1, 0.17, r2=0.12, seg=12), 180, 0.72, GAP)
    d('fir', lambda s: [s.cyl(V(0, 0, 0.26 + 0.13 * j), 0.18 - 0.045 * j, 0.19, r2=0.02, seg=12) for j in range(3)])
    d('bulb_r', lambda s: [s.blob(V(0.14 * math.cos(j * 2.4) * (1 - j * 0.09), 0.14 * math.sin(j * 2.4) * (1 - j * 0.09), 0.23 + 0.04 * j), (0.018,) * 3, seg=6, rings=4) for j in range(8)])
    d('duck', lambda s: s.prism([V(math.sin(j * math.pi / 5) * (0.06 if j % 2 == 0 else 0.026), -0.01, 0.66 + math.cos(j * math.pi / 5) * (0.06 if j % 2 == 0 else 0.026)) for j in range(10)], Y * 0.02))
    # paper chains under their ceiling
    fl = [Shape(), Shape()]
    for k in range(15):
        u, zz = 0.72 + k * 0.215, 1.455 - 0.07 * math.sin(math.pi * ((k * 0.5) % 1.0) * 1.0) if k % 2 else 1.44
        K.torus(fl[k % 2], V(x(u), 3.1 - 0.13, zz), 0.055, 0.014, axis=V(1, 0.5 * (-1) ** k, 0), seg=12, ring=4)
    deco(p, 'c_red', fl[0])
    deco(p, 'c_green', fl[1])


def fireplace():
    """The two who had enough of it have found the warmest beach there is."""
    st = lambda name, m, x, y, half, h, look, **k: S.stand(name, m, x, y, half, h, look, **k)
    x, y = 1.05, -0.95

    def logs(q):
        for u, v, w, r, t in ((0, -0.2, 0.13, 0.12, 4), (0.05, 0.12, 0.13, 0.125, -5), (-0.02, -0.04, 0.33, 0.115, 12)):
            q.cyl(V(u, v, w), r, 1.35, axis=V(math.cos(t * D2R), math.sin(t * D2R), 0.04), seg=12, bev=0.015)
    p, d = st('fire', 'bark', x, y, (0.7, 0.36), 0.5, logs, at=(0.42, -0.06, 0.45))
    r = random.Random(8)

    def flames(q, big, n, seed):
        r = random.Random(seed)
        for _ in range(n):
            u, v = r.uniform(-0.52, 0.22), r.uniform(-0.12, 0.16)
            h = big * r.uniform(0.6, 1.0) * (1 - abs(u + 0.15) * 0.9)
            w = 0.16 * h
            b = V(u, v, 0.3)
            q.tube(*K.flowing([b, b + V(0.03, 0, h * 0.3), b + V(-0.03, 0, h * 0.65), b + V(0.04 * r.choice((-1, 1)), 0, h)], [w * 0.75, w, w * 0.5, 0.006], 2), seg=7)
    d('fire', lambda q: flames(q, 0.85, 9, 2))
    d('fire_b', lambda q: flames(q, 0.55, 8, 5))
    d('fire', lambda q: [q.blob(V(r.uniform(-0.6, 0.6), r.uniform(-0.36, 0.3), 0.03), (0.06, 0.05, 0.035), seg=7, rings=4) for _ in range(12)])
    d('soot', lambda q: [q.blob(V(r.uniform(-0.75, 0.75), r.uniform(-0.42, 0.36), 0.015), (0.1, 0.09, 0.03), seg=8, rings=4) for _ in range(14)])
    d('iron', lambda q: [q.tube([V(e * 0.5, -0.42, 0.42), V(e * 0.5, -0.4, 0.06), V(e * 0.5, 0.36, 0.06)], [0.026] * 3, seg=7).blob(V(e * 0.5, -0.42, 0.46), (0.05,) * 3, seg=10, rings=7) for e in (-1, 1)])
    # a deck chair by the fire, a parasol against the light
    for nm, x, y, t, coat, hair, sty, drink in (('sunbather', -0.32, -2.05, 62, 'c_red', 'hair', 'short', 'c_teal'), ('sunbather', 0.42, -2.5, 25, 'c_yellow', 'hair_b', 'long', 'c_pink')):
        def chair(q):
            for e in (-1, 1):
                K.bar(q, V(e * 0.17, -0.3, 0.02), V(e * 0.17, 0.24, 0.5), 0.03)
                K.bar(q, V(e * 0.17, 0.24, 0.02), V(e * 0.17, -0.22, 0.22), 0.03)
            q.box(V(-0.19, 0.22, 0.47), V(0.19, 0.27, 0.51), 0.008).box(V(-0.19, -0.33, 0.0), V(0.19, -0.27, 0.04), 0.008)
        p, d = st(nm, 'wood', x, y, (0.2, 0.3), 0.56, chair, turn=t, at=(0, 0.17, 0.56))
        d('trim', lambda q: K.sheet(q, [[V(-0.15 + 0.3 * i / 4, v, w) for v, w in ((-0.28, 0.12), (-0.16, 0.115), (-0.04, 0.15), (0.1, 0.33), (0.23, 0.49))] for i in range(5)], 0.015))
        d(coat, lambda q: [K.sheet(q, [[V(-0.13 + 0.12 * j + 0.05 * i, v, w + 0.004) for v, w in ((-0.28, 0.12), (-0.16, 0.115), (-0.04, 0.15), (0.1, 0.33), (0.23, 0.49))] for i in range(2)], 0.006) for j in range(3)])
        fr = at_((x, y, HZ + GAP), t) @ Matrix.Translation(V(0, -0.02, 0.15)) @ Matrix.Scale(0.9, 4)
        K.human(B, p, fr, 'skin', legs='out', lean=48, trousers=coat, hair=hair, style=sty, arms=((-0.17, 0.02, 0.05), (0.2, -0.12, 0.16)), feet='skin', nod=20)
        g = fr @ Matrix.Rotation(-48 * D2R, 4, 'X') @ Matrix.Translation(V(0, 0, 0.32)) @ Matrix.Rotation(20 * D2R, 4, 'X') @ Matrix.Translation(V(0, 0, -0.32))
        deco(p, 'black', K.place(Shape().box(V(-0.07, -0.098, 0.395), V(-0.008, -0.078, 0.43), 0.006).box(V(0.008, -0.098, 0.395), V(0.07, -0.078, 0.43), 0.006).box(V(-0.08, -0.088, 0.418), V(0.08, -0.078, 0.428), 0), g))
        d(drink, lambda q: q.cyl(V(0.27, -0.02, 0.07), 0.036, 0.13, r2=0.045, seg=10))
        d('paint', lambda q: q.tube([V(0.27, -0.02, 0.1), V(0.3, -0.03, 0.22)], [0.006] * 2, seg=5))
    p, d = st('parasol', 'stone_b', -0.62, -2.75, (0.17, 0.17), 1.08, lambda q: q.cyl(V(0, 0, 0.05), 0.17, 0.1, r2=0.12, seg=16).cyl(V(0, 0, 0.55), 0.02, 1.0, seg=8), at=(0, 0, 1.08))
    n = 16
    P = lambda a, t: V(0.44 * t * math.cos(a), 0.44 * t * math.sin(a), 1.07 - 0.17 * t * t)
    for k, m in enumerate(('c_blue', 'trim')):
        d(m, lambda q: [K.slab_into(q.bm, [[P(2 * math.pi * (j + e) / 8, t) for t in (0.04, 0.35, 0.7, 1.0)] for e in (0, 0.5, 1)], [[P(2 * math.pi * (j + e) / 8, t) - Z * 0.014 for t in (0.04, 0.35, 0.7, 1.0)] for e in (0, 0.5, 1)]) for j in range(k, 8, 2)])
    # a castle of ash, their suitcases, and the way back that nobody takes
    p, d = st('ash_castle', 'hair_c', 1.2, -2.72, (0.27, 0.22), 0.36, lambda q: q.box(V(-0.22, -0.17, 0), V(0.22, 0.17, 0.17), 0.03).cyl(V(-0.17, -0.12, 0.14), 0.085, 0.28, r2=0.075, seg=12).cyl(V(0.17, -0.12, 0.14), 0.085, 0.28, r2=0.075, seg=12).cyl(V(0, 0.05, 0.19), 0.11, 0.36, r2=0.095, seg=14), at=(0, 0.05, 0.36))
    d('hair_c', lambda q: [q.box(V(c.x + 0.07 * math.cos(a) - 0.016, c.y + 0.07 * math.sin(a) - 0.016, c.z), V(c.x + 0.07 * math.cos(a) + 0.016, c.y + 0.07 * math.sin(a) + 0.016, c.z + 0.04), 0) for c in (V(-0.17, -0.12, 0.27), V(0.17, -0.12, 0.27)) for a in (math.pi * j / 3 for j in range(6))])
    d('black', lambda q: q.box(V(-0.05, -0.176, 0), V(0.05, -0.165, 0.1), 0.004))
    d('wood', lambda q: q.cyl(V(-0.17, -0.12, 0.38), 0.006, 0.2, seg=5))
    d('red', lambda q: q.prism([V(-0.17, -0.12, 0.47), V(-0.17, -0.12, 0.4), V(-0.05, -0.12, 0.435)], Y * 0.008))
    p, d = st('suitcases', 'c_green', 1.85, -2.35, (0.24, 0.17), 0.45, lambda q: q.box(V(-0.24, -0.14, 0), V(0.24, 0.14, 0.24), 0.03), turn=-20)
    d('wood_b', lambda q: q.box(V(-0.19, -0.12, 0.245), V(0.19, 0.12, 0.44), 0.025).tube([V(-0.05, 0, 0.43), V(-0.05, 0, 0.48), V(0.05, 0, 0.48), V(0.05, 0, 0.43)], [0.011] * 4, seg=6))
    d('brass', lambda q: [q.box(V(e * 0.13 - 0.018, -0.147, 0.1), V(e * 0.13 + 0.018, -0.135, 0.15), 0.003) for e in (-1, 1)] + [q.box(V(e * 0.1 - 0.015, -0.128, 0.32), V(e * 0.1 + 0.015, -0.116, 0.37), 0.003) for e in (-1, 1)])
    p, d = st('beach_sign', 'wood', 2.7, -2.75, (0.34, 0.17), 0.66, lambda q: q.box(V(-0.34, -0.03, 0.34), V(0.34, 0.03, 0.66), 0.015).box(V(-0.04, -0.03, 0), V(0.04, 0.03, 0.4), 0.006).box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.04), 0.01).box(V(-0.1, -0.1, 0.6), V(0.1, 0.1, 0.66), 0.01), turn=14, at=(0, 0, 0.66))
    g = at_((2.7, -2.75, HZ + GAP), 14)
    text(p, 'c_blue', 'STRAND', g @ V(0, -0.032, 0.5), g.to_3x3() @ -Y, 0.15, 0.01, 0.004)
    # what every fireplace has: a kettle, a bowl for the cat, a line of wet mittens
    p, d = st('kettle', 'iron', 2.35, -0.55, (0.24, 0.22), 0.42, lambda q: q.lathe([(0.1, 0), (0.2, 0.04), (0.23, 0.16), (0.19, 0.29), (0.1, 0.34), (0.03, 0.36), (0.035, 0.4), (0.01, 0.42)], V(0, 0, 0), seg=20).tube([V(-0.17, 0, 0.16), V(-0.3, 0, 0.24), V(-0.34, 0, 0.33)], [0.05, 0.035, 0.026], seg=8), turn=25)
    d('brass', lambda q: K.torus(q, V(0, 0, 0.28), 0.21, 0.016, axis=Y, seg=16, ring=6, a0=5, a1=175))
    p, d = st('cat_bowl', 'c_blue', 2.45, -1.65, (0.3, 0.3), 0.17, lambda q: q.lathe([(0.29, 0), (0.25, 0.18), (0.22, 0.19), (0.2, 0.135), (0.02, 0.13)], V(0, 0, 0), seg=24), at=False)
    p2, d2 = K.thing(B, 'fish', 'steel', V(2.45, -1.65, HZ + GAP + 0.137), (0.3, 0.17), 0.2, lambda q: K.blend(q, [(V(-0.04, 0, 0.1), (0.2, 0.075, 0.085)), (V(0.24, 0, 0.13), (0.07, 0.025, 0.09))], 0.03), None, 24)
    d2('black', lambda q: q.blob(V(-0.17, -0.055, 0.13), (0.014,) * 3, seg=6, rings=4))
    anchor(p, V(2.45, -1.65, HZ + GAP + 0.13), Z)
    text(p, 'paint', 'POES', V(2.45, -1.65 - 0.268, HZ + 0.085), -Y, 0.1, 0.02, 0.003)


# ===================================================================== the mantelpiece =====================================================================
MANTEL = {}


def host_mantel(x, y):
    return R.host_at(MANTEL, x, y)


def on_mantel(name, m, x, y, half, h, look, **k):
    return S.stand(name, m, x, y, half, h, look, host_mantel(x, y), MZ, **k)


def mantelpiece():
    xs = (X0 - 0.12, -1.75, 1.55, X1 + 0.12)
    for y0, y1, s in ((-3.4, 0.0, -1), (0.0, 3.4, 1)):
        for i in range(3):
            a, b = xs[i] + (G if i else 0), xs[i + 1] - (G if i < 2 else 0)
            c, d = (y0, y1 - G) if s < 0 else (y0 + G, y1)
            p = MANTEL[xs[i], xs[i + 1], y0, y1] = part('mantelpiece', 'mantel', bx(a, b, c, d, BT + 0.13, MZ, step=0.4, sh=bx(a + (0.14 if i == 0 else 0), b - (0.14 if i == 2 else 0), c + (0.14 if s < 0 else 0), d - (0.14 if s > 0 else 0), BT, BT + 0.15, step=0.4)), bev=0.03)
            xm = (a + b) / 2
            yo = y0 if s < 0 else y1
            for u, mc in ((-0.95, 0), (0.95, 0.35)) if s > 0 else ():
                scr(p, V(xm + u, yo, 2.16), Y * s, not mc, mc)
            if i != 1:
                sx = -1 if i == 0 else 1
                for v, mc in ((-0.9, 0), (0.9, 0.4)):
                    scr(p, V(a if i == 0 else b, (c + d) / 2 + v, 2.16), X * sx, not mc, mc)
    # the board in front of the fire, with the garland and three stockings
    for a, b, us in ((X0 + 0.1, OX0 - 0.2, (-3.55, -1.45)), (OX0 - 0.19, X1 - 0.1, (-0.6, 4.2))):
        p = part('frieze', 'mantel_b', bx(a, b, -3.24, -3.107, 1.6, BT - GAP, step=0.4), bev=0.015)
        q = Shape()
        for k in range(max(1, round((b - a) / 0.28))):
            u = a + 0.14 + k * 0.28
            sb(q, u - 0.05, u + 0.05, -3.27, -3.23, 1.72, 1.88, 0.01)
        deco(p, 'mantel', q)
        for x, mc in zip(us, (0, 0.3)):
            scr(p, V(x, -3.24, 1.68), -Y, not mc, mc)


def on_the_mantelpiece():
    """What stands beside the globe: supper for Father Christmas, two candles, and a witness."""
    p, d = on_mantel('supper', 'paint', -4.2, -2.85, (0.34, 0.3), 0.17, lambda q: q.lathe([(0.18, 0), (0.33, 0.05), (0.34, 0.075), (0.27, 0.06), (0.02, 0.045)], V(0, 0, 0), seg=26), at=(-0.12, 0.05, 0.14))
    d('ginger', lambda q: q.cyl(V(-0.12, 0.05, 0.085), 0.14, 0.05, seg=20, bev=0.01).cyl(V(0.1, -0.1, 0.08), 0.13, 0.05, seg=20, bev=0.01))
    d('dark', lambda q: [q.blob(V(0.1 + 0.075 * math.cos(a), -0.1 + 0.075 * math.sin(a), 0.108), (0.018, 0.018, 0.01), seg=6, rings=4) for a in (0, 1.3, 2.6, 3.9, 5.2)])
    d('white', lambda q: q.cyl(V(0.18, 0.15, 0.17), 0.075, 0.24, r2=0.085, seg=16))
    d('pane', lambda q: q.cyl(V(0.18, 0.15, 0.2), 0.08, 0.31, r2=0.095, seg=16))
    for x, y, h in ((4.35, -2.85, 0.75), (4.35, 2.8, 0.55)):
        p, d = on_mantel('candle', 'brass', x, y, (0.26, 0.26), 0.17, lambda q: q.lathe([(0.26, 0), (0.25, 0.04), (0.12, 0.07), (0.1, 0.12), (0.17, 0.16), (0.16, 0.18), (0.02, 0.18)], V(0, 0, 0), seg=22), at=(0, 0, 0.18 + h))
        d('white', lambda q: q.cyl(V(0, 0, 0.17 + h / 2), 0.1, h, seg=16, bev=0.015).tube([V(0.095, -0.03, 0.15 + h), V(0.108, -0.035, h - 0.05)], [0.02, 0.026], seg=6))
        d('red', lambda q: K.torus(q, V(0, 0, 0.2), 0.12, 0.035, seg=18, ring=6))
        d('fire_b', lambda q: q.tube(*K.flowing([V(0, 0, 0.18 + h), V(0, 0, 0.26 + h), V(0.01, 0, 0.36 + h), V(0, 0, 0.45 + h)], [0.02, 0.055, 0.035, 0.004], 3), seg=9))
    p, d = on_mantel('witness', 'wood', -1.95, -2.75, (0.22, 0.2), 0.8, lambda q: q.cyl(V(0, 0, 0.09), 0.2, 0.18, seg=18, bev=0.015), turn=8)
    mouse(d, 1.35, (0, 0, 0.18), 0, 'c_green', ((-0.2, -0.06, 0.38), (0.1, -0.12, 0.2)))
    d('wood_b', lambda q: q.cyl(V(-0.27, -0.08, 0.86), 0.013, 0.62, seg=6))
    d('paint', lambda q: q.box(V(-0.66, -0.1, 0.9), V(0.08, -0.075, 1.2), 0.012))
    g = at_((-1.95, -2.75, MZ + GAP), 8)
    text(p, 'red', 'ZIJ DEED HET', g @ V(-0.29, -0.101, 1.08), g.to_3x3() @ -Y, 0.085, 0.006, 0.002)
    d('black', lambda q: q.box(V(-0.47, -0.108, 0.96), V(-0.14, -0.098, 0.98), 0).prism([V(-0.58, -0.108, 0.97), V(-0.46, -0.108, 1.01), V(-0.46, -0.108, 0.93)], Y * 0.01))


def garland():
    """Fir and lights along the edge of the mantelpiece: it hides the screws in its front."""
    for (a, b), hosts in (((X0 + 0.15, -1.75), 0), ((-1.7, 1.5), 1), ((1.55, X1 - 0.1), 2)):
        n = 26
        r = random.Random(int(a * 10))
        P = lambda t: V(a + (b - a) * t, -3.4 - 0.09, 2.2 - 0.22 * math.sin(math.pi * t) + 0.06)
        f = Fine()
        for j in range(3):
            t0, t1 = j / 3, (j + 1) / 3
            xa, xb = a + (b - a) * t0, a + (b - a) * t1 + 0.004
            f.px.box(V(xa, -3.4 - GAP - 0.17, 2.0 - (0.06 if j == 1 else 0)), V(xb, -3.4 - GAP, 2.34 - (0.06 if j == 1 else 0)), 0)

        def needles(q):
            for k in range(80):
                t = r.random()
                c = P(t)
                w = r.uniform(0, 2 * math.pi)
                e = V(r.uniform(-0.6, 0.6), min(0.35, math.cos(w)), math.sin(w)).normalized()
                q.cyl(c + e * 0.075, 0.027, 0.18, axis=e, r2=0.004, seg=3, smooth=False)
            q.tube([P(k / 12) for k in range(13)], [0.055] * 13, seg=7)
        f.look(needles)
        p = part('garland', 'fir', f)
        for m, k0 in (('lamp', 0), ('bulb_r', 1), ('bulb_b', 2)):
            q = Shape()
            for k in range(k0, 13, 3):
                q.blob(P((k + 0.5) / 13) + V(0, -0.1, 0.03 * (-1) ** k), (0.04, 0.04, 0.05), seg=8, rings=6)
            deco(p, m, q)
        for t, mc in ((0.17, 0), (0.83, 0.3)):
            c = V(a + (b - a) * t, -3.4 - GAP - 0.17, 2.17)
            scr(p, c, -Y, not mc, mc)
            deco(p, 'red', Shape().cyl(c + Y * 0.03, 0.13, 0.055, axis=Y, seg=20, bev=0.015).prism([c + V(-0.03, 0.02, -0.08), c + V(0.07, 0.02, -0.08), c + V(0.12, 0.02, -0.34), c + V(0.06, 0.02, -0.29), c + V(0.02, 0.02, -0.35)], Y * 0.02))
            anchor(host_mantel(c.x, -3), V(c.x, -3.4, 2.17), -Y, mc)


def stockings():
    for x, m, nm in ((-4.05, 'stock_a', 'POES'), (-3.05, 'stock_b', 'MUIS'), (-2.0, 'stock_c', 'BAAS')):
        yb = -3.24 - GAP
        f = Fine()
        f.px.box(V(x - 0.25, yb - 0.24, 0.98), V(x + 0.25, yb, 1.66), 0).box(V(x - 0.25, yb - 0.24, 0.72), V(x + 0.42, yb, 1.0), 0)

        def sock(q):
            rows = []
            for c, ax, w, h in ((V(0, 0, 0.92), V(0, 0, -1), 0.2, 0.11), (V(0, 0, 0.6), V(0, 0, -1), 0.205, 0.115), (V(0.0, 0, 0.4), V(0.2, 0, -1), 0.21, 0.115), (V(0.05, 0, 0.27), V(0.8, 0, -0.8), 0.2, 0.115), (V(0.2, 0, 0.17), V(1, 0, -0.1), 0.15, 0.11), (V(0.34, 0, 0.15), V(1, 0, 0), 0.125, 0.1), (V(0.42, 0, 0.15), V(1, 0, 0), 0.06, 0.05)):
                ax = ax.normalized()
                sd = Y.cross(ax)
                rows.append([V(x, yb - 0.122, 0.62) + c + sd * w * math.cos(t) + Y * h * math.sin(t) for t in (2 * math.pi * k / 18 for k in range(18))])
            K.loft(q, rows)
        f.look(sock)
        p = part('stocking', m, f)
        deco(p, 'white', Shape().box(V(x - 0.235, yb - 0.245, 1.42), V(x + 0.235, yb + 0.0, 1.66), 0.05))
        text(p, 'black', nm, V(x, yb - 0.246, 1.5), -Y, 0.11, 0.006, 0.003)
        scr(p, V(x + 0.03, yb - 0.24, 1.1), -Y, True)
        deco(p, m, Shape().cyl(V(x + 0.03, yb - 0.2, 1.1), 0.13, 0.08, axis=Y, seg=16))
        q = Shape()
        if nm == 'POES':        # for the cat: coal. They know
            r = random.Random(2)
            for j in range(9):
                q.blob(V(x + r.uniform(-0.15, 0.15), yb - 0.12 + r.uniform(-0.07, 0.07), 1.67 + r.uniform(0, 0.06)), (0.06, 0.055, 0.05), seg=5, rings=3)
            deco(p, 'black', q)
        elif nm == 'MUIS':      # somebody who couldn't wait
            K.into(q, lambda s: K.blend(s, [(V(0, 0, 0.0), (0.09, 0.085, 0.1)), (V(0, -0.02, 0.13), (0.08, 0.078, 0.075)), (V(0, -0.105, 0.115), (0.03, 0.05, 0.028))], 0.032) and [s.cyl(V(e * 0.075, 0.005, 0.215), 0.058, 0.016, axis=Y, seg=14) for e in (-1, 1)], at_((x, yb - 0.12, 1.66), 25))
            deco(p, 'mouse', q)
            deco(p, 'black', K.place(Shape().blob(V(-0.034, -0.09, 0.15), (0.015, 0.008, 0.004), seg=6, rings=4).blob(V(0.034, -0.09, 0.15), (0.015, 0.008, 0.004), seg=6, rings=4).blob(V(0, -0.155, 0.12), (0.013,) * 3, seg=6, rings=4), at_((x, yb - 0.12, 1.66), 25)))
        else:                   # for whoever pays the bills: socks
            for j, mm in enumerate(('c_yellow', 'c_pink')):
                q2 = Shape()
                q2.tube([V(x - 0.08 + 0.14 * j, yb - 0.12, 1.6), V(x - 0.1 + 0.18 * j, yb - 0.12, 1.76), V(x - 0.13 + 0.28 * j, yb - 0.13, 1.82)], [0.055, 0.055, 0.045], seg=9)
                deco(p, mm, q2)
            q.bm.free()


# ===================================================================== the foot of the globe =====================================================================
def foot():
    loop = [(2.62, MZ + GAP), (3.1, MZ + GAP), (3.1, MZ + 0.17), (3.02, MZ + 0.24), (2.9, MZ + 0.27), (2.86, MZ + 0.4), (2.86, FZ - 0.3), (2.92, FZ - 0.2), (2.99, FZ - 0.17), (2.99, FZ - GAP), (2.64, FZ - GAP), (2.64, FZ - 0.17), (2.72, FZ - 0.2), (2.72, MZ + 0.2), (2.62, MZ + 0.17)]
    for i in range(8):
        a0 = -112.5 + 45 * i
        am = (a0 + 22.5) * D2R
        n = V(math.cos(am), math.sin(am), 0)
        p = ring('foot', 'foot' if i % 2 == 0 else 'foot_b', loop, a0, a0 + 45, 0.2)
        c = V(GX, GY, 0)
        t = n.cross(Z) * -1
        for u, mc in ((-0.62, 0), (0.62, 0.35)) if i else ((-0.94, 0), (0.94, 0.35)):
            m = (n * 2.86 + t * u).normalized()
            q = c + m * 2.86 + Z * 2.82
            scr(p, q, m, not mc, mc)
            deco(p, 'brass', Shape().cyl(q - m * 0.03, 0.15, 0.045, axis=m, seg=18, bev=0.01)) if not mc else None
        n = V(math.cos(am + 0.2), math.sin(am + 0.2), 0)         # beside the seams of what lies on it
        anchor(host_mantel(*(c + n * 2.86).xy), c + n * 2.86 + Z * MZ, Z)
        anchor(p, c + n * 2.8 + Z * (FZ - GAP), Z)
        if i == 0:              # the name on it, in front
            f = Fine()
            K.sweep(f, [(2.875, 2.62), (2.93, 2.62), (2.93, 3.04), (2.875, 3.04)], a0 * D2R + 0.07, (a0 + 45) * D2R - 0.07, ROUND, 0.12)
            f.px.bm.free()
            f.px = None
            deco(p, 'brass', f)
            for j, (s, z, h) in enumerate((('GROETEN UIT', 2.94, 0.1), ('SNEEUWDORP', 2.76, 0.15))):
                q = Shape()
                K.letters(q, s, facing(V(0, 0, z), -Y), h, 0.012, 0.004, 1.1, curve=2)
                mid = (a0 + 22.5) * D2R
                K.bend(q, lambda v: V(GX + (2.932 - v.y) * math.cos(mid + v.x / 2.93), GY + (2.932 - v.y) * math.sin(mid + v.x / 2.93), v.z))
                decal(deco(p, 'black', q))


def stoat(d, k=1.0, at=(0, 0, 0), turn=0.0, arms=((-0.13, -0.14, 0.26), (0.13, -0.14, 0.26)), hat='c_red', nod=0.0):
    """A stoat in its winter coat on its hind legs, 0.6 high for k = 1, looking to -y. It needs 'stoat', 'black' and 'pink'."""
    fr = at_(at, turn, k)
    I = lambda fn: (lambda q: K.into(q, fn, fr))
    H = Matrix.Translation(V(0, -0.02, 0.5)) @ Matrix.Rotation(nod * D2R, 4, 'X')
    J = lambda fn: I(lambda s: K.into(s, fn, H))
    d('stoat', I(lambda s: K.blend(s, [(V(0, 0.03, 0.12), (0.092, 0.095, 0.12)), (V(0, 0.0, 0.27), (0.072, 0.068, 0.14)), (V(0, -0.01, 0.4), (0.055, 0.052, 0.09))], 0.034)))
    d('stoat', J(lambda s: K.blend(s, [(V(0, 0, 0), (0.072, 0.075, 0.062)), (V(0, -0.07, -0.015), (0.034, 0.05, 0.03))], 0.03) and [s.blob(V(e * 0.055, 0.01, 0.058), (0.026, 0.014, 0.026), seg=8, rings=5) for e in (-1, 1)]))
    d('stoat', I(lambda s: [s.tube([V(e * 0.055, -0.01, 0.35), V(e * 0.11, a[1] * 0.45, (0.33 + a[2]) / 2 - 0.02), V(*a)], [0.03, 0.026, 0.022], seg=7).blob(V(*a), (0.026,) * 3, seg=6, rings=4) for e, a in zip((-1, 1), arms)] + [s.blob(V(e * 0.055, -0.05, 0.022), (0.036, 0.07, 0.024), seg=8, rings=5) for e in (-1, 1)] + [s.tube([V(0, 0.1, 0.06), V(0.05, 0.2, 0.06), V(0.1, 0.24, 0.14)], [0.028, 0.026, 0.022], seg=7)]))
    d('black', I(lambda s: s.tube([V(0.095, 0.237, 0.13), V(0.12, 0.25, 0.21), V(0.12, 0.25, 0.26)], [0.024, 0.024, 0.005], seg=7)))
    d('black', J(lambda s: [s.blob(V(e * 0.034, -0.062, 0.016), (0.011, 0.009, 0.013), seg=6, rings=4) for e in (-1, 1)] + [s.blob(V(0, -0.12, -0.01), (0.014, 0.011, 0.011), seg=7, rings=5)]))
    if hat:
        d(hat, J(lambda s: s.lathe([(0.075, 0.03), (0.07, 0.07), (0.035, 0.11), (0.008, 0.12)], V(0, 0.01, 0), seg=14).blob(V(0, 0.01, 0.13), (0.024,) * 3, seg=7, rings=5)))


def shovel(q, a, b, k=1.0):
    """A snow shovel, its grip at a and its blade at b."""
    a, b = V(*a), V(*b)
    e = (b - a).normalized()
    s = e.cross(Z).normalized()
    if s.length < 0.5:
        s = X
    n = s.cross(e)
    q.tube([a, b], [0.011 * k] * 2, seg=6).tube([a - s * 0.035 * k, a + s * 0.035 * k], [0.011 * k] * 2, seg=6)
    fr = K.frame(b, s, e, n)
    q.box(V(-0.075, -0.02, -0.008) * k, V(0.075, 0.13, 0.008) * k, 0.003, fr)


def machine_room():
    """The stoats shovel what comes down back up, so that it can snow again."""
    st = lambda name, m, x, y, half, h, look, **k: on_mantel(name, m, GX + x, GY + y, half, h, look, **k)
    # the machine: a hopper, a drum on a frame, a crank, and a chimney that ends just under the village
    p, d = st('snow_machine', 'c_teal', 0.35, 0.25, (0.62, 0.42), 0.5, lambda q: q.box(V(-0.62, -0.42, 0), V(0.62, 0.42, 0.08), 0.015).cyl(V(-0.08, 0, 0.34), 0.27, 0.95, axis=X, seg=24, bev=0.03).box(V(-0.5, -0.24, 0.06), V(-0.42, 0.24, 0.3), 0.01).box(V(0.26, -0.24, 0.06), V(0.34, 0.24, 0.3), 0.01), at=(0.5, -0.27, 0.08), more=(((-0.52, 0.33, 0.08), Z, 0.4),))
    d('brass', lambda q: [K.torus(q, V(x, 0, 0.34), 0.272, 0.018, axis=X, seg=26, ring=6) for x in (-0.5, -0.08, 0.34)] and K.gear(q, V(0.46, 0, 0.34), X, 0.2, 14, 0.05, 0.035))
    d('paint', lambda q: q.cyl(V(-0.08, -0.262, 0.4), 0.09, 0.03, axis=V(0, -1, 0.25), seg=18))
    d('red', lambda q: K.bar(q, V(-0.08, -0.282, 0.4), V(-0.03, -0.29, 0.46), 0.014))
    d('black', lambda q: [q.tube([V(0.49, 0, 0.34), V(0.56, 0, 0.34), V(0.56, 0.0, 0.52), V(0.62, 0, 0.52)], [0.016] * 4, seg=6)])
    text(p, 'paint', 'SNEEUW', V(GX + 0.27, GY + 0.25 - 0.274, MZ + GAP + 0.24), -Y, 0.1, 0.012, 0.003)
    q, e = K.thing(B, 'hopper', 'steel', V(GX + 0.13, GY + 0.27, MZ + GAP + 0.6), (0.26, 0.24), 0.23, lambda s: s.lathe([(0.11, 0), (0.12, 0.04), (0.25, 0.19), (0.26, 0.23), (0.235, 0.23), (0.1, 0.08), (0.02, 0.07)], V(0, 0, 0), seg=20), at=(0.0, -0.06, 0.2))
    e('snow', lambda s: s.blob(V(0, 0, 0.17), (0.2, 0.2, 0.05), seg=14, rings=7))
    # the stoats: one shovels, one turns, one carries, one sleeps on the sacks
    p, d = st('stoat_with_shovel', 'snow_b', -0.72, 0.15, (0.25, 0.2), 0.74, lambda q: q.blob(V(0.05, -0.02, 0.02), (0.27, 0.22, 0.1), seg=14, rings=6), turn=30)
    stoat(d, 1.05, (0, 0, 0.06), 25, ((-0.09, -0.17, 0.27), (0.08, -0.2, 0.36)), 'c_red')
    d('wood', lambda q: shovel(q, (0.06, -0.1, 0.52), (0.26, -0.32, 0.12), 1.0))
    p, d = st('stoat_at_the_crank', 'wood', 1.35, 0.2, (0.2, 0.2), 0.74, lambda q: q.box(V(-0.19, -0.19, 0), V(0.19, 0.19, 0.08), 0.015), turn=-90)
    stoat(d, 1.05, (0, 0.02, 0.08), 0, ((-0.05, -0.24, 0.44), (0.06, -0.24, 0.4)), 'c_blue')
    p, d = st('stoat_foreman', 'wood', -0.2, -1.05, (0.2, 0.2), 0.74, lambda q: q.box(V(-0.19, -0.19, 0), V(0.19, 0.19, 0.08), 0.015), turn=15)
    stoat(d, 1.05, (0, 0.02, 0.08), 0, ((-0.09, -0.17, 0.34), (0.13, -0.16, 0.52)), None)
    d('oilskin', lambda q: q.lathe([(0.085, 0), (0.08, 0.05), (0.03, 0.085)], V(0, -0.01, 0.65), seg=16).cyl(V(0, -0.02, 0.655), 0.1, 0.012, seg=18))
    d('brass', lambda q: q.cyl(V(0.14, -0.2, 0.62), 0.05, 0.02, axis=Y, seg=16))
    d('paint', lambda q: q.cyl(V(0.14, -0.212, 0.62), 0.04, 0.008, axis=Y, seg=16).box(V(-0.17, -0.225, 0.37), V(-0.02, -0.21, 0.55), 0.003, Matrix.Rotation(0.1, 4, 'Y')))
    p, d = st('sacks', 'mantel_b', 1.2, -1.1, (0.34, 0.24), 0.4, lambda q: [K.pillow(q, V(u, v, w), (0.44, 0.34, 0.2), at_((0, 0, 0), t), 10) for u, v, w, t in ((-0.16, 0.0, 0.1, 8), (0.18, 0.02, 0.1, -10), (0.0, 0.02, 0.27, 4))], turn=12, at=(-0.2, -0.05, 0.4))
    d('stoat', lambda q: K.blend(q, [(V(-0.06, 0.02, 0.42), (0.14, 0.085, 0.065)), (V(0.1, 0.01, 0.42), (0.11, 0.08, 0.065)), (V(0.23, -0.02, 0.42), (0.07, 0.062, 0.055))], 0.034))
    d('black', lambda q: q.tube([V(-0.18, 0.06, 0.4), V(-0.28, 0.02, 0.37)], [0.024, 0.006], seg=6).blob(V(0.25, -0.075, 0.43), (0.013, 0.006, 0.004), seg=6, rings=4).blob(V(0.3, -0.03, 0.415), (0.012,) * 3, seg=6, rings=4))
    p, d = st('snow_barrow', 'c_red', -1.35, -0.75, (0.24, 0.3), 0.4, lambda q: q.prism([V(-0.2, -0.2, 0.14), V(0.2, -0.2, 0.14), V(0.22, 0.24, 0.14), V(-0.22, 0.24, 0.14)], Z * 0.17, 0.012), turn=-40, at=(0, 0, 0.4))
    d('snow', lambda q: q.blob(V(0, 0.02, 0.31), (0.19, 0.2, 0.1), seg=14, rings=7))
    d('wood', lambda q: [q.tube([V(e * 0.19, 0.2, 0.2), V(e * 0.17, -0.42, 0.26)], [0.016] * 2, seg=6).tube([V(e * 0.16, -0.12, 0.16), V(e * 0.16, -0.16, 0.0)], [0.014] * 2, seg=6) for e in (-1, 1)])
    d('rubber', lambda q: K.torus(q, V(0, 0.28, 0.09), 0.07, 0.022, axis=X, seg=16, ring=6))
    # the rest of the works: a music box, a stove with cocoa, a heap of snow under the drain
    p, d = st('music_box', 'wood', -0.95, 1.15, (0.44, 0.26), 0.42, lambda q: q.box(V(-0.44, -0.26, 0), V(0.44, 0.26, 0.14), 0.02).box(V(-0.42, -0.2, 0.12), V(-0.35, 0.12, 0.34), 0.01).box(V(0.35, -0.2, 0.12), V(0.42, 0.12, 0.34), 0.01), at=(0.0, 0.17, 0.14))
    d('brass', lambda q: q.cyl(V(0, -0.06, 0.28), 0.12, 0.7, axis=X, seg=20).box(V(-0.33, 0.09, 0.25), V(0.33, 0.2, 0.275), 0.004))
    r = random.Random(4)
    d('steel', lambda q: [q.cyl(V(-0.31 + 0.62 * j / 22, -0.06 + 0.125 * math.sin(a), 0.28 + 0.125 * math.cos(a)), 0.009, 0.03, axis=V(0, math.sin(a), math.cos(a)), seg=5) for j, a in ((j, r.uniform(-2.4, 2.4)) for j in range(23))])
    text(p, 'paint', 'STILLE NACHT', V(GX - 0.95, GY + 1.15 - 0.262, MZ + GAP + 0.07), -Y, 0.075, 0.006, 0.002)
    p, d = st('cocoa_stove', 'iron', 0.55, 1.55, (0.22, 0.22), 0.55, lambda q: q.lathe([(0.2, 0), (0.18, 0.05), (0.2, 0.1), (0.21, 0.36), (0.16, 0.42), (0.17, 0.44)], V(0, 0, 0), seg=18).cyl(V(0, 0.12, 0.65), 0.04, 0.5, seg=10), at=(0, -0.06, 0.56))
    d('c_red', lambda q: q.cyl(V(0, -0.05, 0.5), 0.09, 0.12, seg=16))
    d('fire', lambda q: q.box(V(-0.09, -0.215, 0.14), V(0.09, -0.19, 0.28), 0.01))
    d('iron', lambda q: [q.box(V(-0.07 + 0.045 * j, -0.225, 0.13), V(-0.055 + 0.045 * j, -0.2, 0.29), 0) for j in range(4)])
    p, d = st('snow_heap', 'snow', 1.65, 1.2, (0.38, 0.34), 0.4, lambda q: K.blend(q, [(V(0, 0, 0.1), (0.4, 0.36, 0.14)), (V(-0.05, 0.02, 0.25), (0.24, 0.22, 0.15)), (V(0.2, -0.15, 0.1), (0.2, 0.17, 0.11))], 0.06), at=(-0.05, 0.02, 0.4))
    duck(d, 0.42, (0.2, -0.2, 0.14), 'duck', 30)


# ===================================================================== the snow, the dome =====================================================================
def snowfield():
    W.layers['ground'] = {}
    for i, (sx, sy) in enumerate(((True, True), (False, True), (False, False), (True, False))):
        a0 = 90 * i
        loop = [(0.03, FZ), (RG, FZ), (RG, GF - 0.03), (RG - 0.03, GF)] + [(r, GF) for r in (2.5, 2.1, 1.7, 1.3, 0.9, 0.5)] + [(0.03, GF)]
        f = Fine()
        K.sweep(f, loop, a0 * D2R + 0.002, (a0 + 90) * D2R - 0.002, ROUND, 0.2, px=[(0.03, FZ), (RG, FZ), (RG, GF), (0.03, GF)], px_st=0.1)
        p = W.layers['ground'][sx, sy] = part('snowfield', 'snow', f)
        for a, mc in ((a0 + 45, 0), (a0 + 20, 0.35)):
            n = V(math.cos(a * D2R), math.sin(a * D2R), 0)
            scr(p, V(GX, GY, (FZ + GF) / 2) + n * RG, n, not mc, mc)
        anchor(p, ROUND((a0 + 45) * D2R, 2.8, GF), Z)
        # the brass collar that holds the glass
        c = ring('collar', 'brass', [(2.555, GF + GAP), (2.95, GF + GAP), (2.965, GF + 0.03), (2.965, GF + 0.26), (2.9, GF + 0.33), (2.73, GF + 0.33)], a0, a0 + 90, 0.12)
        for a, mc in ((a0 + 32, 0), (a0 + 68, 0.3)):
            n = V(math.cos(a * D2R), math.sin(a * D2R), 0)
            scr(c, V(GX, GY, GF + 0.16) + n * 2.965, n, not mc, mc)


def on_dome(a, el, d=0.0):
    a, el = a * D2R, el * D2R
    r = RD + d
    return V(GX + r * math.cos(el) * math.cos(a), GY + r * math.cos(el) * math.sin(a), CZ + r * math.sin(el))


def dome():
    r = random.Random(77)
    lo = -math.degrees(math.asin((CZ - GF - 2 * GAP) / RD))
    TH = 0.09
    for tier, e0, e1, n, off in ((0, lo, 20, 6, 0), (1, 20, 58, 5, 18)):
        for i in range(n):
            a0 = off + 360 / n * i
            es = K.span(e0 + 0.12, e1 - 0.12, 9)
            loop = [(RD * math.cos(e * D2R), CZ + RD * math.sin(e * D2R)) for e in es] + [((RD - TH) * math.cos(e * D2R), CZ + (RD - TH) * math.sin(e * D2R)) for e in reversed(es)]
            p = ring('glass', 'glass', loop, a0, a0 + 360 / n, 0.25, gap=0.004)
            am, em = a0 + 180 / n, (e0 + e1) / 2 + (3 if tier == 0 else 0)
            for u, mc in ((0, 0), (62 / n, 0.35), (-62 / n, 0.7)):
                q = on_dome(am + u, em)
                m = (q - V(GX, GY, CZ)).normalized()
                scr(p, q, m, not mc, mc)
                b = deco(p, 'brass', Shape().cyl(q - m * 0.03, 0.09, 0.05, axis=m, seg=12))
                if mc:
                    b['minCx'] = mc
            fl = Shape()        # what the cat has done
            for _ in range(15 if tier == 0 else 24):
                c = on_dome(a0 + r.uniform(3, 360 / n - 3), r.uniform(max(e0, -4), e1), -r.uniform(0.2, 1.5))
                w = r.uniform(0.016, 0.034)
                fl.blob(c, (w, w, w), seg=4, rings=2)
            deco(p, 'white', fl)
    e0 = 58.15
    es = K.span(e0, 89.3, 9)
    f = Fine()
    f.look(lambda q: q.lathe([(RD * math.cos(e * D2R), RD * math.sin(e * D2R)) for e in es], V(GX, GY, CZ), seg=36))
    f.px.lathe([(RD * math.cos(e * D2R), RD * math.sin(e * D2R)) for e in K.span(e0, 89, 5)], V(GX, GY, CZ), seg=20)
    p = part('glass_top', 'glass', f)
    fl = Shape()
    for _ in range(22):
        c = on_dome(r.uniform(0, 360), r.uniform(62, 88), -r.uniform(0.2, 0.5))
        w = r.uniform(0.016, 0.034)
        fl.blob(c, (w, w, w), seg=4, rings=2)
    deco(p, 'white', fl)
    for a, el, mc in ((0, 90, 0), (100, 68, 0.3), (280, 68, 0.55)):
        q = on_dome(a, el)
        m = (q - V(GX, GY, CZ)).normalized()
        scr(p, q, m, not mc, mc)
        b = deco(p, 'brass', Shape().cyl(q - m * 0.03, 0.09, 0.05, axis=m, seg=12))
        if mc:
            b['minCx'] = mc


# ===================================================================== the village =====================================================================
def g_(x, y, z=0.0):
    return V(GX + x, GY + y, GF + z)


def vs(name, m, x, y, half, h, look, **k):
    return W.stand(name, m, GX + x, GY + y, half, h, look, **k)


def vf(name, coat, legs, x, y, turn, h, hair, style, arms, extra=None, **k):
    return W.folk(name, coat, legs, GX + x, GY + y, turn, h, hair, style, arms, extra, **k)


def lying(sh, poly, z0, lift=0.004):
    return sh.prism([V(x, y, z0) for x, y in poly], Z * lift)


def house(name, x0, x1, y0, y1, h, rh, wall, roof, front, attic=None, eave=0.09):
    """A house with its gable to the front: floor and three walls, a front that comes off, and two halves of a roof. front(part, o) dresses the
    front, o its middle at the foot. Returns the part with the floor and the floor's height."""
    z = GF + GAP
    x0, x1, y0, y1 = GX + x0, GX + x1, GY + y0, GY + y1
    xm, t = (x0 + x1) / 2, 0.08
    zf = z + 0.145
    gable = lambda y, a=x0, b=x1: [V(a, y, z), V(b, y, z), V(b, y, z + h), V(xm, y, z + h + rh), V(a, y, z + h)]
    f = Fine()
    f.box(V(x0, y0 + t + 0.005, z), V(x1, y1, zf), 0, step=0.2)
    f.box(V(x0 + 0.001, y0 + t + 0.005, z + 0.01), V(x0 + t, y1 - 0.01, z + h - 0.02), 0, step=0.2)
    f.box(V(x1 - t, y0 + t + 0.005, z + 0.01), V(x1 - 0.001, y1 - 0.01, z + h - 0.02), 0, step=0.2)
    f.prism([v + Z * (0.012 if v.z < z + 0.1 else 0) for v in gable(y1 - t)], Y * t)      # no two undersides in one plane: the game would count them as one
    p = part(name, wall, f)
    anchor(W.at(xm, y0 + 0.35), V(xm - 0.12, y0 + 0.42, GF), Z)
    pl = Shape()                                              # skirting, corner stones and a window in each side
    for a, b, c, d in ((x0 - 0.015, x0 + 0.01, y0 + t + 0.005, y1 + 0.015), (x1 - 0.01, x1 + 0.015, y0 + t + 0.005, y1 + 0.015), (x0 - 0.015, x1 + 0.015, y1 - 0.01, y1 + 0.015)):
        pl.box(V(a, b and c, z), V(b, d, z + 0.1), 0.004)
    deco(p, 'stone', pl)
    fr, gl = Shape(), Shape()
    ym = (y0 + y1) / 2 + 0.04
    for sx, x in ((-1, x0), (1, x1)):
        fr.box(V(min(x, x + sx * 0.022), ym - 0.13, z + h * 0.36), V(max(x, x + sx * 0.022), ym + 0.13, z + h * 0.8), 0.005)
        gl.box(V(min(x, x + sx * 0.028), ym - 0.1, z + h * 0.36 + 0.03), V(max(x, x + sx * 0.028), ym - 0.008, z + h * 0.8 - 0.03), 0).box(V(min(x, x + sx * 0.028), ym + 0.008, z + h * 0.36 + 0.03), V(max(x, x + sx * 0.028), ym + 0.1, z + h * 0.8 - 0.03), 0)
    for u in (-0.24, 0.24):
        u *= (x1 - x0) / 1.0
        fr.box(V(xm + u - 0.12, y1 - 0.002, z + h * 0.36), V(xm + u + 0.12, y1 + 0.022, z + h * 0.8), 0.005)
        gl.box(V(xm + u - 0.09, y1, z + h * 0.36 + 0.03), V(xm + u - 0.008, y1 + 0.028, z + h * 0.8 - 0.03), 0).box(V(xm + u + 0.008, y1, z + h * 0.36 + 0.03), V(xm + u + 0.09, y1 + 0.028, z + h * 0.8 - 0.03), 0)
    deco(p, 'trim', fr)
    decal(deco(p, 'lit', gl))
    # the front
    f = Fine()
    f.prism(gable(y0, x0 + 0.002, x1 - 0.002), Y * t)
    q = part(name + '_front', wall, f, bev=0.006)
    front(q, V(xm, y0, z))
    scr(q, V(xm, y0, z + h + rh * 0.28), -Y, True)
    # the roof, with what fell on it a minute ago
    n0 = V(rh, 0, (x1 - x0) / 2).normalized()
    for sx in (-1, 1):
        n = V(sx * n0.x, 0, n0.z)
        xe = x1 if sx > 0 else x0
        dn = V(sx * n0.z, 0, -n0.x)                            # down the slope
        top = V(xm + sx * 0.003, 0, z + h + rh + 0.012)
        ln = math.hypot(rh, (x1 - x0) / 2) + eave
        fr_ = K.frame(top, dn, Y * -sx, n)
        ya, yb = (-(y1 + eave), -(y0 - eave)) if sx > 0 else (y0 - eave, y1 + eave)
        f = Fine()
        f.box(V(0, ya, 0), V(ln, yb, 0.07), 0, fr_, step=0.2)
        r_ = part(name + '_roof', roof, f)
        sn = Shape()
        N = 14
        rnd = random.Random(int(xm * 10 + sx))
        wob = [rnd.uniform(-0.05, 0.03) for _ in range(N + 1)]
        P = [[fr_ @ V(-0.01 + (ln + 0.035 + wob[i] * (j == 5)) * j / 5, ya - 0.012 + (yb - ya + 0.024) * i / N, 0.075 + 0.055 * (1 - (j / 5) ** 5 * 0.7) * (0.8 if i in (0, N) else 1.0)) for j in range(6)] for i in range(N + 1)]
        K.sheet(sn, P, 0.05 * sx)
        deco(r_, 'snow', sn)
        for u, mc in ((0.0, 0), (-sx * 0.3 * (y1 - y0), 0.45)):
            c = fr_ @ V(ln * 0.52, (ya + yb) / 2 + u, 0.075 + 0.055)
            scr(r_, fr_ @ V(ln * 0.52, (ya + yb) / 2 + u, 0.07), n, not mc, mc)
    return p, zf


def door(p, o, dx, w=0.2, h=0.42, m='door'):
    deco(p, 'trim', Shape().box(o + V(dx - w / 2 - 0.03, -0.02, 0), o + V(dx + w / 2 + 0.03, 0.01, h + 0.04), 0.005))
    deco(p, m, Shape().box(o + V(dx - w / 2, -0.03, 0.02), o + V(dx + w / 2, 0.01, h), 0.005))
    deco(p, 'brass', Shape().blob(o + V(dx + w * 0.32, -0.04, h * 0.48), (0.016,) * 3, seg=7, rings=5))


def pane(p, o, dx, z, w, h, box='door'):
    """A window that's lit, with snow on its sill."""
    deco(p, 'trim', Shape().box(o + V(dx - w / 2 - 0.03, -0.022, z - 0.03), o + V(dx + w / 2 + 0.03, 0.01, z + h + 0.03), 0.005))
    g = Shape()
    for i in range(2):
        for j in range(2):
            g.box(o + V(dx - w / 2 + i * (w / 2 + 0.006), -0.028, z + j * (h / 2 + 0.006)), o + V(dx - 0.006 + i * (w / 2 + 0.006), 0.0, z + h / 2 - 0.006 + j * (h / 2 + 0.006)), 0)
    decal(deco(p, 'lit', g))
    deco(p, 'snow', Shape().box(o + V(dx - w / 2 - 0.045, -0.06, z - 0.04), o + V(dx + w / 2 + 0.045, 0.0, z - 0.008), 0.012))


def bakery():
    def front(p, o):
        door(p, o, 0.22, 0.19, 0.43, 'c_blue')
        pane(p, o, -0.16, 0.2, 0.3, 0.26)
        deco(p, 'wood_b', Shape().box(o + V(-0.36, -0.035, 0.56), o + V(0.36, 0.0, 0.7), 0.006))
        text(p, 'paint', 'BAKKER', o + V(0, -0.036, 0.63), -Y, 0.1, 0.01, 0.003)
        deco(p, 'ginger', K.torus(Shape(), o + V(-0.02, -0.03, 1.13), 0.055, 0.02, axis=Y, seg=16, ring=6))
    p, zf = house('bakery', -2.02, -1.1, -0.55, 0.45, 0.76, 0.52, 'wall_b', 'roof', front)
    # the oven, and the baker with a tray of oliebollen
    q, d = K.thing(B, 'baker_oven', 'brick', g_(-1.75, 0.13) + Z * (zf - GF + GAP), (0.17, 0.18), 0.5, lambda s: s.box(V(-0.17, -0.18, 0), V(0.17, 0.18, 0.44), 0.015).cyl(V(0, 0.08, 0.6), 0.055, 0.4, seg=10), p, 0, 0.0, (0, -0.18, 0.39), -Y)
    d('black', lambda s: s.box(V(-0.1, -0.186, 0.06), V(0.1, -0.17, 0.2), 0.01))
    d('fire', lambda s: s.box(V(-0.08, -0.19, 0.07), V(0.08, -0.18, 0.12), 0.01))
    anchor(p, g_(-1.35, 0.17) + Z * (zf - GF), Z)

    def tray(q, k):
        K.apron(B, q, 'white', k)
        deco(q, 'white', Shape().cyl(V(0, 0, 0.73) * k, 0.075 * k, 0.09 * k, r2=0.085 * k, seg=14).blob(V(0, 0, 0.79) * k, V(0.1, 0.1, 0.045) * k, seg=12, rings=6))
        deco(q, 'wood', Shape().box(V(-0.17, -0.34, 0.4) * k, V(0.17, -0.14, 0.42) * k, 0.004))
        deco(q, 'ginger', K.into(Shape(), lambda s: [s.blob(V(-0.11 + 0.075 * (j % 4), -0.29 + 0.1 * (j // 4), 0.445) * k, (0.032 * k,) * 3, seg=7, rings=5) for j in range(8)], Matrix.Identity(4)))
    K.folk(B, 'baker', 'white', 'navy', g_(-1.35, 0.17) + Z * (zf - GF + GAP), 14, 0.44, 'hair', 'short', ((-0.16, -0.2, 0.42), (0.16, -0.2, 0.42)), tray)
    return p


def cafe():
    """They're used to it here: everything is tied down."""
    def front(p, o):
        door(p, o, -0.2, 0.2, 0.44, 'c_red')
        pane(p, o, 0.18, 0.2, 0.3, 0.26)
        deco(p, 'door', Shape().box(o + V(-0.4, -0.035, 0.56), o + V(0.4, 0.0, 0.7), 0.006))
        text(p, 'paint', 'HOU VAST', o + V(0, -0.036, 0.63), -Y, 0.1, 0.01, 0.003)
        text(p, 'black', '7', o + V(-0.2, -0.03, 0.34), -Y, 0.08, 0.008, 0.003)
    p, zf = house('cafe', 1.0, 1.98, 0.12, 1.14, 0.76, 0.54, 'wall_a', 'roof', front)
    z = zf - GF
    q, d = K.thing(B, 'tied_table', 'wood', g_(1.3, 0.78, z + GAP), (0.17, 0.17), 0.3, lambda s: s.cyl(V(0, 0, 0.28), 0.17, 0.035, seg=18).cyl(V(0, 0, 0.14), 0.03, 0.28, seg=8).cyl(V(0, 0, 0.015), 0.1, 0.03, seg=14), p, at=(0, 0, 0.3))
    d('c_blue', lambda s: [s.cyl(V(e * 0.09, 0.09, 0.325), 0.03, 0.055, seg=10) for e in (-1, 1)])
    d('red', lambda s: [K.torus(s, V(0, 0, 0.29), 0.178, 0.01, axis=V(e * 0.05, 0, 1), seg=18, ring=4) for e in (-1, 1)] + [s.tube([V(e * 0.17, 0, 0.29), V(e * 0.12, 0.02, 0.0)], [0.009] * 2, seg=5) for e in (-1, 1)])
    q, d = K.thing(B, 'guest_in_a_helmet', 'wood_b', g_(1.68, 0.88, z + GAP), (0.17, 0.17), 0.58, lambda s: s.box(V(-0.12, -0.11, 0.17), V(0.12, 0.13, 0.2), 0.006).box(V(-0.12, 0.1, 0.0), V(0.12, 0.13, 0.42), 0.006).box(V(-0.12, -0.11, 0), V(-0.09, -0.08, 0.18), 0).box(V(0.09, -0.11, 0), V(0.12, -0.08, 0.18), 0), p, -35, at=(0, -0.16, 0.42))
    fr = at_(g_(1.68, 0.88, z + GAP), -35) @ Matrix.Translation(V(0, 0.03, 0.18)) @ Matrix.Scale(0.78, 4)
    K.human(B, q, fr, 'c_yellow', trousers='denim', hair=None, arms=((-0.1, -0.2, 0.2), (0.1, -0.2, 0.2)))
    d('c_red', lambda s: s.blob(V(0, 0.035, 0.51), (0.085, 0.085, 0.07), seg=14, rings=8).box(V(-0.09, -0.02, 0.25), V(-0.065, 0.1, 0.4), 0).box(V(-0.095, -0.05, 0.3), V(0.095, -0.035, 0.335), 0))
    d('white', lambda s: s.cyl(V(0, -0.16, 0.36), 0.03, 0.05, seg=10))
    return p


def church():
    def front(p, o):
        for m, w, h, y in (('stone', 0.2, 0.5, 0.02), ('door', 0.155, 0.44, 0.03)):
            deco(p, m, Shape().prism([o + V(u, -y, 0.02 * (m == 'door') + v) for u, v in [(-w, 0), (w, 0), (w, h * 0.55), (w * 0.72, h * 0.83), (0, h), (-w * 0.72, h * 0.83), (-w, h * 0.55)]], Y * (y + 0.01)))
        deco(p, 'brass', Shape().blob(o + V(0.03, -0.04, 0.2), (0.014,) * 3, seg=6, rings=4).blob(o + V(-0.03, -0.04, 0.2), (0.014,) * 3, seg=6, rings=4))
        for e in (-1, 1):
            pane(p, o, e * 0.41, 0.26, 0.17, 0.32)
        c = o + V(0, -0.012, 0.75)
        deco(p, 'stone', K.torus(Shape(), c, 0.115, 0.022, axis=Y, seg=20, ring=6))
        decal(deco(p, 'lit', Shape().cyl(c, 0.105, 0.02, axis=Y, seg=20)))
        deco(p, 'stone', Shape().box(c + V(-0.11, -0.02, -0.008), c + V(0.11, 0.0, 0.008), 0).box(c + V(-0.008, -0.02, -0.11), c + V(0.008, 0.0, 0.11), 0))
    p, zf = house('church', -0.55, 0.67, 0.75, 1.87, 0.86, 0.66, 'wall_c', 'roof', front)
    z = zf - GF
    # they have one of their own, and the vicar can't leave it alone either
    q, d = K.thing(B, 'globe_in_the_globe', 'stone', g_(0.28, 1.55, z + GAP), (0.17, 0.17), 0.66, lambda s: s.lathe([(0.12, 0), (0.12, 0.04), (0.06, 0.08), (0.06, 0.26), (0.13, 0.31), (0.13, 0.34)], V(0, 0, 0), seg=14), p, at=(0, 0, 0.66))
    d('foot', lambda s: s.lathe([(0.12, 0.34), (0.12, 0.38), (0.1, 0.41)], V(0, 0, 0), seg=16))
    d('glass', lambda s: s.blob(V(0, 0, 0.52), (0.135, 0.135, 0.13), seg=18, rings=11))
    d('snow', lambda s: s.lathe([(0.1, 0.41), (0.09, 0.43), (0.02, 0.435)], V(0, 0, 0), seg=14) and [s.blob(V(0.08 * math.cos(j * 2.4) * (0.4 + (j % 3) * 0.3), 0.08 * math.sin(j * 2.4), 0.47 + 0.013 * j), (0.007,) * 3, seg=5, rings=3) for j in range(11)])
    d('wall_a', lambda s: s.box(V(-0.055, -0.03, 0.43), V(-0.005, 0.03, 0.47), 0).box(V(0.02, -0.02, 0.43), V(0.05, 0.02, 0.5), 0))
    d('roof', lambda s: s.prism([V(-0.062, -0.035, 0.468), V(0.002, -0.035, 0.468), V(-0.03, -0.035, 0.505)], Y * 0.07).cyl(V(0.035, 0, 0.525), 0.026, 0.05, r2=0.002, seg=4))
    anchor(p, g_(-0.1, 1.55, z), Z)

    def bands(q, k):
        deco(q, 'white', Shape().box(V(-0.04, -0.105, 0.42) * k, V(0.04, -0.075, 0.55) * k, 0.004))
    K.folk(B, 'vicar', 'black', 'black', g_(-0.1, 1.55, z + GAP), 80, 0.5, 'hair_c', 'short', ((-0.12, -0.3, 0.56), (0.14, -0.3, 0.52)), bands)
    q, d = K.thing(B, 'pew', 'wood_b', g_(0.06, 1.13, z + GAP), (0.36, 0.17), 0.36, lambda s: s.box(V(-0.36, -0.05, 0.13), V(0.36, 0.09, 0.16), 0.005).box(V(-0.36, -0.09, 0.0), V(0.36, -0.06, 0.32), 0.005).box(V(-0.36, -0.09, 0), V(-0.33, 0.1, 0.24), 0.004).box(V(0.33, -0.09, 0), V(0.36, 0.1, 0.24), 0.004).box(V(-0.1, -0.11, 0.27), V(0.1, -0.04, 0.36), 0.01), p, at=(0, -0.05, 0.36))
    K.human(B, q, at_(g_(-0.14, 1.16, z + GAP + 0.14), 180, 0.68), 'c_plum', trousers='c_plum', hair='hair_c', style='bun')
    K.human(B, q, at_(g_(0.26, 1.16, z + GAP + 0.14), 180, 0.62), 'c_green', trousers='denim', hair='hair_b', nod=30)
    tower()


def tower():
    x0, x1, y0, y1 = GX - 1.24, GX - 0.64, GY + 0.88, GY + 1.48
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    z = GF + GAP
    H = 1.62
    f = Fine()
    f.box(V(x0, y0 + 0.085, z), V(x1, y1, z + 0.145), 0, step=0.2).box(V(x0 + 0.001, y0 + 0.085, z + 0.01), V(x0 + 0.08, y1 - 0.01, z + H - 0.002), 0, step=0.2).box(V(x1 - 0.08, y0 + 0.085, z + 0.01), V(x1 - 0.001, y1 - 0.01, z + H - 0.002), 0, step=0.2).box(V(x0, y1 - 0.08, z + 0.005), V(x1, y1 - 0.001, z + H), 0, step=0.2)
    p = part('tower', 'wall_c', f)
    anchor(W.at(xm, ym), V(xm, ym - 0.02, GF), Z)
    scr(p, V(x0, ym, z + 0.75), -X, True)
    # the sexton hangs on the bell rope, with both feet off the floor
    q, d = K.thing(B, 'bell_ringer', 'wood', V(xm, ym - 0.02, z + 0.145 + GAP), (0.17, 0.17), 0.94, lambda s: s.box(V(-0.16, -0.12, 0), V(0.16, 0.16, 0.05), 0.008), p, at=(0, 0, 0.98))
    d('wool', lambda s: s.cyl(V(0, -0.04, 0.8), 0.014, 1.2, seg=6))
    K.human(B, q, at_(V(xm, ym + 0.0, z + 0.145 + GAP + 0.36), 0, 0.8), 'c_blue', trousers='navy', hair='hair', arms=((-0.03, -0.07, 0.56), (0.03, -0.07, 0.66)))
    f = Fine()
    f.box(V(x0 + 0.002, y0, z), V(x1 - 0.002, y0 + 0.08, z + H), 0, step=0.2)
    q = part('tower_front', 'wall_c', f, bev=0.006)
    o = V(xm, y0, z)
    pane(q, o, 0, 0.76, 0.16, 0.26)
    c = o + V(0, -0.02, 1.32)
    deco(q, 'trim', Shape().cyl(c, 0.19, 0.04, axis=Y, seg=24, bev=0.008))
    deco(q, 'brass', K.torus(Shape(), c - Y * 0.01, 0.19, 0.016, axis=Y, seg=24, ring=6))
    decal(deco(q, 'black', Shape().box(c + V(-0.009, -0.03, -0.01), c + V(0.009, -0.02, 0.14), 0).box(c + V(-0.008, -0.03, -0.008), c + V(0.1, -0.02, 0.01), 0)))
    decal(deco(q, 'black', K.into(Shape(), lambda s: [s.cyl(c + V(0.155 * math.cos(a), -0.02, 0.155 * math.sin(a)), 0.011, 0.012, axis=Y, seg=6) for a in (math.pi * j / 6 for j in range(12))], Matrix.Identity(4))))
    scr(q, o + V(0, 0, 0.48), -Y, True)
    st = Shape()                    # quoins
    for k in range(7):
        w = 0.12 if k % 2 else 0.08
        for a, e in ((x0, 1), (x1, -1)):
            st.box(V(min(a - e * 0.008, a + e * w), y0 - 0.01, z + k * 0.225 + 0.01), V(max(a - e * 0.008, a + e * w), y0 + 0.02, z + k * 0.225 + 0.21), 0.006)
    deco(q, 'stone', st)
    # the bell, between four posts
    zb = z + H + GAP
    f = Fine()
    f.box(V(x0 - 0.05, y0 - 0.05, zb), V(x1 + 0.05, y1 + 0.05, zb + 0.15), 0, step=0.2)
    f.px.box(V(x0 + 0.02, y0 + 0.02, zb + 0.14), V(x1 - 0.02, y1 - 0.02, zb + 0.6), 0)
    f.look(lambda s: [s.box(V(a, b, zb + 0.13), V(a + 0.08, b + 0.08, zb + 0.6), 0.008) for a in (x0 + 0.02, x1 - 0.1) for b in (y0 + 0.02, y1 - 0.1)] and s.box(V(x0 + 0.02, y0 + 0.02, zb + 0.53), V(x1 - 0.02, y1 - 0.02, zb + 0.6), 0.006))
    p2 = part('belfry', 'stone', f)
    deco(p2, 'brass', Shape().lathe([(0.15, 0), (0.13, 0.03), (0.095, 0.13), (0.085, 0.2), (0.05, 0.25), (0.02, 0.27), (0.02, 0.32)], V(xm, ym, zb + 0.2), seg=18).blob(V(xm, ym, zb + 0.18), (0.035,) * 3, seg=8, rings=6))
    deco(p2, 'snow', K.into(Shape(), lambda s: [s.box(V(a, b, zb + 0.145), V(a2, b2, zb + 0.175), 0.012) for a, a2, b, b2 in ((x0 - 0.05, x1 + 0.05, y0 - 0.05, y0 + 0.02), (x0 - 0.05, x0 + 0.02, y0, y1), (x0 - 0.05, x1 + 0.05, y1 - 0.02, y1 + 0.05), (x1 - 0.02, x1 + 0.05, y0, y1))], Matrix.Identity(4)))
    scr(p2, V(x0 - 0.05, ym, zb + 0.075), -X, True)
    scr(p2, V(xm, y0 - 0.05, zb + 0.075), -Y, False, 0.4)
    anchor(p2, V(xm, ym, zb + 0.6), Z)
    # the spire, a lot whiter than an hour ago
    zs = zb + 0.6 + GAP
    f = Fine()
    f.px.box(V(x0 - 0.04, y0 - 0.04, zs), V(x1 + 0.04, y1 + 0.04, zs + 0.17), 0).box(V(xm - 0.215, ym - 0.215, zs + 0.15), V(xm + 0.215, ym + 0.215, zs + 0.64), 0)
    a4 = [math.pi / 4 + math.pi / 2 * j for j in range(4)]
    f.look(lambda s: K.loft(s, [[V(xm + r_ * math.cos(a), ym + r_ * math.sin(a), zs + v) for a in a4] for r_, v in ((0.5, 0), (0.42, 0.13), (0.3, 0.42), (0.16, 0.8), (0.03, 1.02))], smooth=False))
    p3 = part('spire', 'roof', f, bev=0.012)
    sn = Shape()
    K.loft(sn, [[V(xm + r_ * math.cos(a), ym + r_ * math.sin(a), zs + v) for a in a4] for r_, v in ((0.32, 0.4), (0.325, 0.43), (0.18, 0.8), (0.05, 1.03), (0.015, 1.05))], smooth=False)
    for e in range(4):
        a = math.pi / 2 * e
        sn.blob(V(xm + 0.23 * math.cos(a), ym + 0.23 * math.sin(a), zs + 0.41), V(0.05 + 0.15 * abs(math.sin(a)), 0.05 + 0.15 * abs(math.cos(a)), 0.045), seg=10, rings=6)
    deco(p3, 'snow', sn)
    deco(p3, 'brass', Shape().cyl(V(xm, ym, zs + 1.12), 0.012, 0.22, seg=6).blob(V(xm, ym, zs + 1.09), (0.03,) * 3, seg=8, rings=6).prism([V(xm - 0.13, ym, zs + 1.2), V(xm - 0.05, ym, zs + 1.17), V(xm + 0.08, ym, zs + 1.18), V(xm + 0.13, ym, zs + 1.28), V(xm + 0.04, ym, zs + 1.23), V(xm - 0.05, ym, zs + 1.27), V(xm - 0.09, ym, zs + 1.25)], Y * 0.012))
    scr(p3, V(xm, ym - 0.215, zs + 0.46), -Y, True)
    deco(p3, 'brass', Shape().cyl(V(xm, ym - 0.2, zs + 0.46), 0.1, 0.03, axis=Y, seg=16, bev=0.01))


def plough():
    """The Sneeuwgors (snow bunting), number 7: it has just been round for the last time today."""
    x, y, t = -0.62, -1.42, 55
    p, d = vs('snow_plough', 'plough', x, y, (0.4, 0.26), 0.3, lambda q: q.box(V(-0.4, -0.2, 0.12), V(0.3, 0.2, 0.3), 0.03).box(V(-0.44, -0.17, 0.16), V(-0.3, 0.17, 0.27), 0.03), turn=t, at=False)
    d('rubber', lambda q: [q.cyl(V(u, e * 0.215, 0.11), 0.11, 0.07, axis=Y, seg=18, bev=0.012) for u in (-0.24, 0.2) for e in (-1, 1)])
    d('steel', lambda q: [q.cyl(V(u, e * 0.215, 0.11), 0.05, 0.08, axis=Y, seg=12) for u in (-0.24, 0.2) for e in (-1, 1)])
    d('red', lambda q: K.shell(q, lambda a, b: V(-0.55 - 0.07 * (2 * b - 1) ** 2 + 0.16 * a, a * 0.38, 0.02 + b * 0.32), lambda a, b: V(-0.52 - 0.07 * (2 * b - 1) ** 2 + 0.16 * a, a * 0.38, 0.02 + b * 0.32), (-1, 1), (0, 1), (6, 6)))
    d('snow', lambda q: K.blend(q, [(V(-0.7, -0.15, 0.06), (0.16, 0.2, 0.09)), (V(-0.62, 0.2, 0.05), (0.12, 0.17, 0.08))], 0.05))
    g = at_(g_(x, y, GAP), t)
    for e in (-1, 1):
        text(p, 'black', 'SNEEUWGORS', g @ V(-0.04, e * 0.203, 0.235), g.to_3x3() @ (Y * e), 0.062, 0.006, 0.002, 1.0)
    q, d2 = K.thing(B, 'plough_cab', 'plough', g @ V(0.1, 0, 0.307), (0.18, 0.19), 0.44, lambda s: [s.box(V(a, b, 0), V(a + 0.03, b + 0.03, 0.4), 0.004) for a in (-0.18, 0.15) for b in (-0.19, 0.16)] and s.box(V(-0.21, -0.21, 0.38), V(0.21, 0.21, 0.42), 0.015).box(V(-0.18, -0.19, 0), V(0.18, 0.19, 0.1), 0.01), None, t, at=(0.03, 0, 0.42))
    anchor(p, g @ V(0.1, 0, 0.3), Z)
    d2('snow', lambda s: s.box(V(-0.2, -0.2, 0.415), V(0.2, 0.2, 0.46), 0.022))
    d2('lamp', lambda s: s.cyl(V(-0.12, 0.1, 0.48), 0.035, 0.06, seg=10))
    d2('pane', lambda s: s.box(V(-0.172, -0.16, 0.1), V(-0.164, 0.16, 0.38), 0))
    K.human(B, q, g @ Matrix.Translation(V(0.14, 0, 0.36)) @ Matrix.Rotation(-90 * D2R, 4, 'Z') @ Matrix.Scale(0.72, 4), 'c_red', legs=None, hair='hair_c', arms=((-0.1, -0.12, 0.42), (0.1, -0.12, 0.42)), nod=25)


def pond():
    x, y = 1.0, -1.12
    f = Fine()
    c = g_(x, y, GAP)
    pts = [(0.72 * (1 + 0.07 * math.sin(3 * a + 1)) * math.cos(a), 0.7 * (1 + 0.06 * math.sin(2 * a)) * math.sin(a)) for a in (2 * math.pi * j / 30 for j in range(30))]
    f.px.prism([c + V(u, v, 0) for u, v in pts], Z * 0.148)
    f.look(lambda q: q.prism([c + V(u, v, 0) for u, v in pts], Z * 0.11, 0.02))
    p = part('pond', 'ice', f)
    e = Shape()
    r = random.Random(6)
    for j in range(30):
        u, v = pts[j]
        w = r.uniform(0.05, 0.085)
        e.blob(c + V(u * 1.02, v * 1.02, 0.075), (w * 1.5, w * 1.5, w), seg=8, rings=5)
    deco(p, 'snow', e)
    s = Shape()
    for a0, a1, R0, o in ((10, 200, 0.42, (0.05, 0)), (150, 320, 0.3, (-0.1, 0.05)), (0, 359, 0.17, (0.2, -0.22))):
        K.torus(s, c + V(o[0], o[1], 0.11), R0, 0.005, seg=26, ring=4, a0=a0, a1=a1)
    decal(deco(p, 'white', s))
    anchor(W.at(GX + 0.8, GY - 0.8), g_(0.62, -0.92, 0), Z)
    anchor(W.at(GX + 1.2, GY - 1.35), g_(1.42, -1.32, 0), Z, 0.3)
    ztop = 0.148 + GAP
    # one who can, one who can't, and a duck that waits for spring
    def skates(q, k):
        deco(q, 'steel', Shape().box(V(-0.065, -0.13, -0.002) * k, V(-0.05, 0.06, 0.02) * k, 0).box(V(0.05, -0.13, -0.002) * k, V(0.065, 0.06, 0.02) * k, 0))
        deco(q, 'c_yellow', K.torus(Shape(), V(0, 0, 0.55) * k, 0.07 * k, 0.03 * k, seg=14, ring=6).tube([V(0.05, 0.06, 0.54) * k, V(0.1, 0.17, 0.52) * k, V(0.12, 0.3, 0.55) * k], [0.028 * k] * 3, seg=6))
        deco(q, 'c_yellow', Shape().blob(V(0, 0.01, 0.7) * k, V(0.09, 0.09, 0.055) * k, seg=12, rings=6).blob(V(0, 0.01, 0.765) * k, (0.03 * k,) * 3, seg=7, rings=5))
    anchor(p, g_(0.72, -1.05, ztop - GAP), Z)
    K.folk(B, 'skater', 'c_teal', 'navy', g_(0.72, -1.05, ztop), 60, 0.5, 'hair_b', 'tails', ((-0.27, 0.02, 0.45), (0.27, -0.06, 0.5)), skates)
    q, d = K.thing(B, 'fallen_skater', 'c_red', g_(1.32, -1.3, ztop), (0.24, 0.24), 0.36, lambda s: s.blob(V(0, 0.02, 0.05), (0.1, 0.09, 0.05), seg=10, rings=6), p, -20, at=(0, 0.02, 0.36))
    K.human(B, q, at_(g_(1.32, -1.3, ztop + 0.03), -20, 0.76), 'c_red', legs='out', lean=18, trousers='denim', hair='hair', arms=((-0.2, 0.1, 0.05), (0.2, 0.1, 0.05)), feet='steel')
    d('c_green', lambda s: s.blob(V(0, 0.09, 0.345), (0.07, 0.07, 0.045), seg=10, rings=6))
    q, d = K.thing(B, 'frozen_duck', 'ice', g_(1.2, -0.72, ztop), (0.17, 0.17), 0.2, lambda s: s.cyl(V(0, 0, 0.012), 0.12, 0.024, seg=14), p, at=(0, 0.03, 0.2))
    duck(d, 0.55, (0, 0, -0.0), 'duck', 30)


def hat(m, k0=0.0):
    """A woolly hat with a bobble."""
    def f(p, k):
        deco(p, m, Shape().blob(V(0, 0.01, 0.7) * k, V(0.093, 0.09, 0.06) * k, seg=12, rings=7).cyl(V(0, 0.005, 0.675) * k, 0.093 * k, 0.035 * k, seg=14).blob(V(0, 0.01, 0.775) * k, (0.032 * k,) * 3, seg=7, rings=5))
    return f


def villagers():
    # what they had just put up
    x, y = -0.5, 0.2
    p, d = vs('snow_free_sign', 'wood', x, y, (0.5, 0.17), 0.86, lambda q: q.box(V(-0.5, -0.03, 0.42), V(0.5, 0.03, 0.86), 0.015).box(V(-0.42, -0.025, 0), V(-0.35, 0.025, 0.46), 0.005).box(V(0.35, -0.025, 0), V(0.42, 0.025, 0.46), 0.005).box(V(-0.45, -0.17, 0), V(0.45, 0.17, 0.03), 0.006).box(V(-0.12, -0.1, 0.78), V(0.12, 0.1, 0.86), 0.01), at=(0, 0, 0.86))
    c = g_(x, y, GAP)
    d('paint', lambda q: q.box(V(-0.46, -0.036, 0.46), V(0.46, -0.028, 0.82), 0.004), True)
    text(p, 'c_green', 'SNEEUWVRIJ', c + V(0, -0.037, 0.72), -Y, 0.115, 0.01, 0.004, 1.02)
    text(p, 'black', 'AL    DAGEN', c + V(0, -0.037, 0.55), -Y, 0.095, 0.008, 0.002, 1.0)
    d('c_red', lambda q: q.box(V(-0.17, -0.055, 0.48), V(-0.03, -0.034, 0.62), 0.004))
    text(p, 'paint', '0', c + V(-0.1, -0.056, 0.55), -Y, 0.105, 0.006, 0.003)
    d('snow', lambda q: q.box(V(-0.51, -0.045, 0.85), V(-0.13, 0.045, 0.9), 0.02).box(V(0.13, -0.045, 0.85), V(0.51, 0.045, 0.9), 0.02))

    def mayor(p, k):
        deco(p, 'black', Shape().cyl(V(0, 0, 0.71) * k, 0.12 * k, 0.014 * k, seg=16).cyl(V(0, 0, 0.78) * k, 0.08 * k, 0.14 * k, seg=16))
        deco(p, 'brass', K.torus(Shape(), V(0, -0.045, 0.47) * k, 0.085 * k, 0.014 * k, axis=V(0, 1, 0.5), seg=18, ring=5).cyl(V(0, -0.125, 0.38) * k, 0.035 * k, 0.014 * k, axis=Y, seg=12))
        deco(p, 'steel', Shape().tube([V(0.17, -0.17, 0.36) * k, V(0.24, -0.27, 0.28) * k], [0.012 * k] * 2, seg=5).tube([V(0.17, -0.17, 0.36) * k, V(0.17, -0.3, 0.3) * k], [0.012 * k] * 2, seg=5))
    vf('mayor', 'navy', 'navy', 0.32, -0.12, 25, 0.54, 'hair_c', 'short', ((-0.17, -0.02, 0.36), (0.17, -0.15, 0.38)), mayor)

    def sh(a, b, m, more=None):
        def f(p, k):
            hat(m)(p, k)
            q = Shape()
            shovel(q, V(*a) * k, V(*b) * k, k * 1.35)
            deco(p, 'wood', q)
            if more:
                more(p, k)
        return f
    # shovellers: one still at it, one who throws it down, one who fell asleep standing, one who lets himself drop
    vf('shoveller', 'c_blue', 'denim', -0.22, -0.72, -30, 0.5, 'hair', 'short', ((-0.12, -0.2, 0.44), (0.12, -0.25, 0.3)), sh((-0.13, -0.17, 0.5), (0.2, -0.36, 0.14), 'c_red', lambda p, k: deco(p, 'snow', Shape().blob(V(0.25, -0.41, 0.17) * k, V(0.09, 0.09, 0.06) * k, seg=9, rings=6))))
    vf('done_with_it', 'c_plum', 'navy', 0.18, -2.0, 20, 0.52, 'hair_b', 'long', ((-0.2, -0.03, 0.72), (0.2, -0.03, 0.74)), sh((-0.28, 0.02, 0.86), (0.2, 0.0, 0.92), 'c_teal'))
    vf('asleep_on_a_shovel', 'c_green', 'wood_b', -1.62, -1.05, -8, 0.5, 'hair_c', 'short', ((-0.05, -0.17, 0.49), (0.05, -0.17, 0.51)), sh((0, -0.17, 0.52), (0, -0.19, 0.12), 'c_yellow'))
    # the snowman has joined the strike
    x, y = -1.2, -1.78
    p, d = vs('snowman', 'snow', x, y, (0.22, 0.22), 0.74, lambda q: K.blend(q, [(V(0, 0, 0.15), (0.21, 0.21, 0.17)), (V(0, 0, 0.39), (0.155, 0.155, 0.14)), (V(0, 0, 0.6), (0.115, 0.115, 0.11))], 0.045), turn=10, at=(0, 0.02, 0.8))
    d('beak', lambda q: q.cyl(V(0, -0.16, 0.6), 0.024, 0.13, axis=-Y, r2=0.003, seg=8))
    d('black', lambda q: [q.blob(V(e * 0.04, -0.107, 0.635), (0.014,) * 3, seg=6, rings=4) for e in (-1, 1)] + [q.blob(V(0, -0.15, 0.36 + 0.07 * j), (0.015,) * 3, seg=6, rings=4) for j in range(2)] + [q.cyl(V(0, 0.01, 0.7), 0.125, 0.014, seg=16), q.cyl(V(0, 0.01, 0.75), 0.08, 0.1, seg=16)])
    d('bark', lambda q: q.tube([V(0.13, 0, 0.42), V(0.3, -0.05, 0.5)], [0.012, 0.008], seg=5).tube([V(-0.13, 0, 0.42), V(-0.24, -0.08, 0.34)], [0.012, 0.008], seg=5).cyl(V(0.3, -0.06, 0.52), 0.01, 0.8, seg=5))
    d('paint', lambda q: q.box(V(0.13, -0.08, 0.72), V(0.47, -0.066, 0.94), 0.004))
    g = at_(g_(x, y, GAP), 10)
    text(p, 'red', 'BLIJF', g @ V(0.3, -0.081, 0.88), g.to_3x3() @ -Y, 0.07, 0.006, 0.002)
    text(p, 'red', 'AF!', g @ V(0.3, -0.081, 0.785), g.to_3x3() @ -Y, 0.07, 0.006, 0.002)
    d('c_red', lambda q: K.torus(q, V(0, 0, 0.5), 0.115, 0.03, seg=16, ring=6))

    def ball(p, k):
        hat('c_blue')(p, k)
        deco(p, 'snow', Shape().blob(V(0.19, -0.12, 0.62) * k, (0.06 * k,) * 3, seg=9, rings=6))
    vf('child_who_likes_it', 'c_pink', 'c_plum', -0.72, -2.05, -30, 0.44, 'hair_b', 'tails', ((-0.2, -0.05, 0.6), (0.19, -0.1, 0.58)), ball)

    # the lighthouse keeper is here on holiday, and catches them like fireflies
    def net(p, k):
        deco(p, 'oilskin', Shape().lathe([(0.15 * k, 0.66 * k), (0.085 * k, 0.69 * k), (0.075 * k, 0.75 * k), (0.02 * k, 0.77 * k)], V(0, 0, 0), seg=14))
        deco(p, 'hair_c', Shape().blob(V(0, -0.06, 0.575) * k, V(0.065, 0.04, 0.055) * k, seg=9, rings=6))
        a, b = V(0.17, -0.1, 0.5) * k, V(0.32, -0.22, 1.05) * k
        q = Shape().tube([a, b], [0.011] * 2, seg=5)
        K.torus(q, b + V(0.03, -0.02, 0.09), 0.1, 0.009, axis=V(0.3, -0.9, 0.2), seg=16, ring=4)
        deco(p, 'wood', q)
        deco(p, 'pane', Shape().cyl(b + V(0.08, 0.1, 0.07), 0.1, 0.2, axis=V(0.3, 0.9, -0.2), r2=0.02, seg=10))
        deco(p, 'pane', Shape().cyl(V(-0.19, -0.15, 0.44) * k, 0.045 * k, 0.11 * k, seg=10))
        deco(p, 'white', K.into(Shape(), lambda s: [s.blob(V(-0.19 + 0.02 * math.cos(j * 2), -0.15 + 0.02 * math.sin(j * 2), 0.41 + 0.018 * j) * k, (0.008,) * 3, seg=5, rings=3) for j in range(5)], Matrix.Identity(4)))
    vf('lighthouse_keeper', 'oilskin', 'navy', 1.98, -0.42, 35, 0.52, 'hair_c', 'short', ((-0.18, -0.13, 0.42), (0.17, -0.1, 0.5)), net)
    # a lamp post is for holding on to
    x, y = 0.86, -0.12
    p, d = vs('lamp_post', 'iron', x, y, (0.17, 0.17), 0.66, lambda q: q.cyl(V(0, 0, 0.04), 0.1, 0.08, r2=0.06, seg=14).cyl(V(0, 0, 0.7), 0.022, 1.3, seg=10).cyl(V(0, 0, 1.52), 0.085, 0.07, r2=0.012, seg=10).cyl(V(0, 0, 1.34), 0.04, 0.03, seg=10), at=(0.0, 0.1, 0.6))
    d('lamp', lambda q: q.cyl(V(0, 0, 1.42), 0.045, 0.15, r2=0.07, seg=10))
    d('snow', lambda q: q.blob(V(0, 0, 1.56), (0.08, 0.08, 0.04), seg=10, rings=6))
    fr = at_(g_(x, y + 0.12, GAP + 0.3), 0) @ Matrix.Scale(0.8, 4)
    K.human(B, p, fr, 'c_yellow', trousers='c_red', hair='hair', arms=((-0.03, -0.17, 0.3), (0.05, -0.17, 0.22)))
    # behind the church they've started on a tunnel
    x, y = -0.4, 2.12
    p, d = vs('hatch', 'wood_b', x, y, (0.25, 0.17), 0.36, lambda q: q.box(V(-0.25, -0.17, 0), V(0.25, 0.17, 0.05), 0.01).box(V(-0.25, -0.19, 0.03), V(0.25, -0.15, 0.36), 0.01), turn=180, at=(0.13, -0.17, 0.36))
    d('black', lambda q: q.box(V(-0.19, -0.12, 0.045), V(0.19, 0.13, 0.056), 0))
    text(p, 'paint', 'NAAR ZEE', g_(x, y + 0.193, GAP + 0.26), Y, 0.08, 0.008, 0.002)
    K.human(B, p, at_(g_(x + 0.02, y - 0.0, GAP - 0.08), 180, 0.8), 'c_green', legs=None, hair='hair_b', arms=((-0.16, -0.08, 0.2), (0.16, -0.08, 0.2)))

    def cases(m):
        def f(p, k):
            deco(p, m, Shape().box(V(0.12, -0.12, 0.1) * k, V(0.27, 0.12, 0.33) * k, 0.02).tube([V(0.195, -0.04, 0.33) * k, V(0.195, -0.04, 0.37) * k, V(0.195, 0.04, 0.37) * k, V(0.195, 0.04, 0.33) * k], [0.01 * k] * 4, seg=5))
            deco(p, 'trim', Shape().lathe([(0.15 * k, 0.69 * k), (0.085 * k, 0.7 * k), (0.075 * k, 0.77 * k), (0.02 * k, 0.78 * k)], V(0, 0, 0), seg=16))
        return f
    vf('on_the_way_out', 'c_red', 'denim', 0.3, 2.2, 112, 0.5, 'hair', 'short', ((-0.17, -0.05, 0.38), (0.19, 0.0, 0.38)), cases('wood'))
    vf('on_the_way_out', 'c_teal', 'c_teal', 0.82, 2.14, 118, 0.48, 'hair_b', 'long', ((-0.17, -0.12, 0.42), (0.19, 0.0, 0.38)), cases('c_yellow'))
    # a dog, and heaps of what they cleared away
    p, d = vs('dog', 'bark', -0.98, -0.62, (0.2, 0.17), 0.34, lambda q: K.blend(q, [(V(0.05, 0, 0.17), (0.13, 0.07, 0.075)), (V(-0.12, 0, 0.27), (0.065, 0.058, 0.058)), (V(-0.19, 0, 0.255), (0.045, 0.034, 0.03))], 0.034) and [q.cyl(V(u, e * 0.04, 0.06), 0.02, 0.13, seg=7) for u in (-0.04, 0.13) for e in (-1, 1)] and q.tube([V(0.16, 0, 0.2), V(0.22, 0, 0.31)], [0.018, 0.01], seg=6), turn=70, at=(0.07, 0, 0.245))
    d('black', lambda q: q.blob(V(-0.235, 0, 0.265), (0.016,) * 3, seg=6, rings=4).blob(V(-0.165, -0.045, 0.295), (0.01,) * 3, seg=6, rings=4).blob(V(-0.165, 0.045, 0.295), (0.01,) * 3, seg=6, rings=4))
    d('wall_a', lambda q: q.cyl(V(-0.06, 0, 0.225), 0.066, 0.03, axis=V(1, 0, -0.4), seg=12))
    for x, y, s, sd in ((-2.1, 0.86, 0.9, 1), (0.62, -2.12, 0.75, 2), (-1.55, 1.62, 0.8, 3), (1.74, 1.46, 0.85, 4)):
        r = random.Random(sd)
        p, d = vs('heap_of_snow', 'snow', x, y, (0.26 * s, 0.24 * s), 0.34 * s, lambda q: K.blend(q, [(V(0, 0, 0.1) * s, V(0.28, 0.25, 0.14) * s), (V(r.uniform(-0.05, 0.05), 0, 0.22) * s, V(0.16, 0.15, 0.13) * s), (V(0.13, r.uniform(-0.1, 0.1), 0.08) * s, V(0.13, 0.12, 0.1) * s)], 0.06), at=(0, 0, 0.33 * s))
        if sd in (1, 4):
            d('wood', lambda q: shovel(q, (0.08, -0.1, 0.62), (0.02, -0.02, 0.24), 1.2))
    for x, y, h, sd in ((1.2, 1.68, 1.35, 1), (-1.72, 1.15, 1.2, 2)):
        K.fir_tree(B, g_(x, y, GAP), h, W.at(GX + x, GY + y), 0.0, sd, m=('fir', 'snow'))


# ===================================================================== the cat =====================================================================
BODY = K.Limb([(V(KX, KY + 0.1, MZ + GAP), 1.27, 1.36), (V(KX, KY + 0.08, 2.95), 1.38, 1.47), (V(KX, KY - 0.02, 3.75), 1.2, 1.24), (V(KX, KY - 0.15, 4.5), 0.98, 0.98), (V(KX, KY - 0.32, 5.05), 0.8, 0.76), (V(KX, KY - 0.4, 5.36), 0.68, 0.62)], X)
HC, HR = V(KX - 0.1, KY - 0.62, 6.08), V(1.0, 0.84, 0.8)
HM = Matrix.Translation(HC) @ Matrix.Rotation(-14 * D2R, 4, 'Z') @ Matrix.Rotation(-7 * D2R, 4, 'X')       # a little to the left and up: who, me?


def u_at(z):
    """How far along the body the height z is."""
    lo, hi = 0.0, BODY.length
    for _ in range(24):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if BODY.point(m, 0).z < z else (lo, m)
    return lo


def head_at(a, e, d=0.0):
    """On the head: a degrees round from its right (-90 is the nose), e up. Point and normal."""
    a, e = a * D2R, e * D2R
    p = V(HR.x * math.cos(e) * math.cos(a), HR.y * math.cos(e) * math.sin(a), HR.z * math.sin(e))
    n = V(p.x / HR.x ** 2, p.y / HR.y ** 2, p.z / HR.z ** 2).normalized()
    return HM @ (p + n * d), (HM.to_3x3() @ n).normalized()


def furry(name, m, surf, a, b, n, screws, th=0.14, look=0.08):
    """A panel of the cat on surf(a, b, depth) -> (point, normal), with its screws at (a, b, minCx)."""
    f = Fine()
    K.shell(f, lambda p, q: surf(p, q, 0)[0], lambda p, q: surf(p, q, -look)[0], a, b, n)
    f.px.bm.free()
    f.px = Shape()
    K.shell(f.px, lambda p, q: surf(p, q, 0)[0], lambda p, q: surf(p, q, -th)[0], a, b, (max(2, n[0] // 3), max(2, n[1] // 2)))
    p = part(name, m, f)
    for u, t, mc in screws:
        o, k = surf(u, t, 0)
        scr(p, o, k, not mc, mc)
    return p


def bulge(name, m, c, n, r, k0=None):
    """Half an egg against the body: r = (across, up, out)."""
    n = V(*n).normalized()
    s = Z.cross(n).normalized()
    fr = K.frame(V(*c), s, n.cross(s), n) @ Matrix.Diagonal((r[0], r[1], r[2], 1))
    P = [(math.cos(a), math.sin(a)) for a in K.span(0, math.pi / 2 - 0.02, 9)]
    f = Fine()
    f.look(lambda q: K.into(q, lambda w: w.lathe(P, V(0, 0, 0), seg=28), fr))
    K.into(f.px, lambda w: w.lathe(P[::4], V(0, 0, 0), seg=14), fr)
    return part(name, m, f), fr, n


def stripes_on(p, L, rows, m='fur_b'):
    q = Shape()
    for u, t0, t1, w in rows:
        K.skin(q, lambda a, b: L(u + w * (b - 0.5) * math.sin(math.pi * min(1, max(0.03, a))) ** 0.7 + 0.05 * math.sin(a * 5), t0 + (t1 - t0) * a), (0, 1), (0, 1), (12, 2), 0.007)
    decal(deco(p, m, q))


def cat_inside():
    # ---- the purring: in Dutch a cat spins, and this is what does it
    x, y = KX + 0.02, KY + 0.28
    p, d = on_mantel('purr_engine', 'c_green', x, y, (0.5, 0.36), 0.62, lambda q: q.box(V(-0.5, -0.36, 0), V(0.5, 0.36, 0.1), 0.015).box(V(-0.42, -0.26, 0.08), V(0.12, 0.26, 0.62), 0.03).cyl(V(0.3, 0.08, 0.36), 0.08, 0.34, axis=X, seg=12), at=(-0.15, 0, 0.62), more=(((0.36, -0.24, 0.1), Z, 0.3),))
    d('brass', lambda q: [q.cyl(V(-0.33 + 0.36 * j, 0.18, 0.72), 0.045, 0.24, seg=12) for j in range(2)] and K.torus(q, V(0.4, 0.08, 0.36), 0.21, 0.032, axis=X, seg=24, ring=8))
    d('steel', lambda q: [q.cyl(V(0.4, 0.08, 0.36), 0.013, 0.4, axis=V(0, math.cos(a), math.sin(a)), seg=5) for a in (0.2, 1.25, 2.3)])
    d('paint', lambda q: q.cyl(V(-0.27, -0.265, 0.47), 0.085, 0.03, axis=Y, seg=18))
    d('red', lambda q: K.bar(q, V(-0.27, -0.285, 0.47), V(-0.22, -0.285, 0.53), 0.014))
    text(p, 'paint', 'SPINMOTOR', V(x - 0.15, y - 0.262, MZ + GAP + 0.25), -Y, 0.085, 0.008, 0.002, 1.0)
    p, d = on_mantel('mouse_with_oil', 'wood', KX - 0.62, KY - 0.5, (0.17, 0.17), 0.72, lambda q: q.box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.1), 0.012), turn=150)
    mouse(d, 1.2, (0, 0, 0.1), 0, 'c_blue', ((-0.08, -0.14, 0.25), (0.1, -0.17, 0.3)))
    d('red', lambda q: q.cyl(V(0.12, -0.24, 0.46), 0.055, 0.09, seg=12).cyl(V(0.12, -0.24, 0.54), 0.05, 0.07, r2=0.012, seg=12).tube([V(0.12, -0.24, 0.56), V(0.14, -0.38, 0.62)], [0.012, 0.006], seg=5))
    p, d = on_mantel('ball_of_wool', 'wool', KX + 0.55, KY - 0.62, (0.27, 0.27), 0.52, lambda q: q.blob(V(0, 0, 0.26), (0.27, 0.27, 0.26), seg=22, rings=13))
    d('c_pink', lambda q: [K.torus(q, V(0, 0, 0.26), 0.268, 0.012, axis=V(math.cos(a), math.sin(a), 0.4 * math.cos(3 * a)), seg=26, ring=4) for a in (0.1, 0.75, 1.4, 2.1, 2.7)])
    # ---- one floor up: who has to work the paw, and what's for supper
    z0, z1 = 3.66, 3.8
    c = BODY.point(u_at(3.73), 0) - X * BODY.c(u_at(3.73))[3]
    fl = part('floor_in_the_cat', 'wood', Fine().look(lambda q: q.cyl(V(c.x, c.y, (z0 + z1) / 2), 0.98, z1 - z0, seg=36, bev=0.01)))
    for a, mc in ((145, 0), (42, 0.3)):
        scr(fl, V(c.x + 0.7 * math.cos(a * D2R), c.y + 0.7 * math.sin(a * D2R), z1), Z, not mc, mc)
    q = Shape()
    for k in range(-4, 5):
        w = math.sqrt(max(0.01, 0.96 ** 2 - (k * 0.21) ** 2))
        q.box(V(c.x + k * 0.21 - 0.005, c.y - w, z1), V(c.x + k * 0.21 + 0.005, c.y + w, z1 + 0.002), 0)
    decal(deco(fl, 'wood_b', q))
    st = lambda name, m, u, v, half, h, look, **k: K.thing(B, name, m, V(c.x + u, c.y + v, z1 + GAP), half, h, look, fl, **k)
    p, d = st('paw_lever', 'iron', 0.24, -0.06, (0.26, 0.17), 0.3, lambda q: q.box(V(-0.26, -0.17, 0), V(0.26, 0.17, 0.12), 0.012).box(V(-0.22, 0.05, 0.1), V(0.22, 0.13, 0.62), 0.01), at=(-0.12, -0.07, 0.12))
    d('paint', lambda q: q.box(V(-0.19, 0.04, 0.3), V(0.19, 0.052, 0.58), 0))
    d('red', lambda q: q.blob(V(0.13, -0.13, 0.5), (0.05,) * 3, seg=10, rings=7))
    d('steel', lambda q: q.tube([V(0.13, -0.05, 0.1), V(0.13, -0.13, 0.5)], [0.016] * 2, seg=7))
    text(p, 'black', 'POOT', V(c.x + 0.24, c.y - 0.06 + 0.038, z1 + GAP + 0.5), -Y, 0.085, 0.004, 0.002, 1.0)
    text(p, 'red', 'NIET', V(c.x + 0.17, c.y - 0.06 + 0.038, z1 + GAP + 0.37), -Y, 0.065, 0.004, 0.002, 1.0)
    p, d = st('mouse_at_the_lever', 'c_yellow', 0.38, -0.55, (0.17, 0.17), 0.62, lambda q: q.cyl(V(0, 0, 0.05), 0.15, 0.1, seg=16, bev=0.015), turn=205)
    mouse(d, 1.15, (0, 0, 0.1), 0, 'c_red', ((-0.08, -0.17, 0.34), (0.06, -0.17, 0.32)))
    p, d = st('fish_on_a_plate', 'paint', -0.46, -0.44, (0.25, 0.2), 0.17, lambda q: q.lathe([(0.12, 0), (0.24, 0.05), (0.25, 0.07), (0.2, 0.06), (0.02, 0.045)], V(0, 0, 0), seg=22), at=(0, 0, 0.17), turn=20)
    d('steel', lambda q: K.blend(q, [(V(-0.02, 0, 0.1), (0.15, 0.065, 0.075)), (V(0.17, 0, 0.12), (0.05, 0.02, 0.07))], 0.024))
    d('black', lambda q: q.blob(V(-0.12, -0.045, 0.125), (0.013,) * 3, seg=6, rings=4))
    # ---- and upstairs somebody keeps an eye on the street
    zn = 5.16
    c = BODY.point(u_at(5.3), 0) - X * BODY.c(u_at(5.3))[3]
    neck = part('neck_floor', 'wood_b', Fine().look(lambda q: q.cyl(V(c.x, c.y, zn), 0.52, 0.14, seg=28, bev=0.01)))
    scr(neck, V(c.x - 0.3, c.y + 0.2, zn + 0.07), Z, True)
    p, d = K.thing(B, 'mouse_on_the_lookout', 'c_blue', V(c.x + 0.05, c.y - 0.12, zn + 0.07 + GAP), (0.17, 0.17), 0.7, lambda q: q.box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.18), 0.015), neck, -10)
    mouse(d, 1.15, (0, 0, 0.18), 0, 'c_green', ((-0.045, -0.17, 0.3), (0.045, -0.17, 0.3)))
    d('black', lambda q: [q.cyl(V(e * 0.04, -0.21, 0.55), 0.034, 0.12, axis=Y, seg=10) for e in (-1, 1)])


def cat():
    cat_inside()
    zs = (MZ + GAP, 3.74, 5.36)
    us = [u_at(zs[0]), u_at(zs[1]), BODY.length]
    surf = lambda u, t, d: (BODY.point(u, t, d), BODY(u, t)[1])
    # nothing on this side may point at the globe: screws of the right-hand panels look to the front and the back
    for tier, (u0, u1) in enumerate(((us[0], us[1]), (us[1], us[2]))):
        ln = u1 - u0
        for nm, t0, t1, ss in (('front', -180, -90, ((0.62, -162, 0), (0.49, -128, 0.3)) if tier == 0 else ((0.3, -160, 0), (0.78, -146, 0.3))), ('front', -90, 0, ((0.72, -82, 0), (0.49, -52, 0.35)) if tier == 0 else ((0.16, -78, 0), (0.55, -88, 0.35))), ('back', 0, 90, ((0.58, 74, 0), (0.3, 58, 0.4))), ('back', 90, 180, ((0.66, 118, 0), (0.3, 160, 0.3)))):
            sc = [(u0 + ln * a, t, mc) for a, t, mc in ss]
            p = furry(f'cat_{nm}', 'fur', surf, (u0 + 0.004, u1 - 0.004), (t0 + 0.2, t1 - 0.2), (9, 12), sc)
            rows = []
            for k in range(4 if tier == 0 else 5):
                u = u0 + ln * (k + 0.55) / (4 if tier == 0 else 5)
                if nm == 'back':
                    a, b = (12 + 7 * (k % 2), 90) if t0 == 0 else (90, 168 - 7 * (k % 2))
                else:
                    a, b = (-172, -138 + 5 * (k % 2)) if t0 == -180 else (-42 - 5 * (k % 2), -8)
                rows.append((u, a, b, 0.13))
            stripes_on(p, BODY, rows)
            if nm == 'front':       # the white chest
                q = Shape()
                w = (lambda s: 30 - 14 * s) if tier == 0 else (lambda s: 26 + 26 * s)
                e = -1 if t0 == -180 else 1
                K.skin(q, lambda a, b: BODY(u0 + 0.006 + (ln - 0.012) * a, -90 + e * (0.25 + b * (w(1 - a) if tier == 0 else w(a)))), (0, 1), (0, 1), (12, 6), 0.008)
                decal(deco(p, 'fur_c', q))
    # haunches and feet
    for e in (-1, 1):
        n = V(e * 0.62, -0.78, 0.1) if e < 0 else V(0.38, -0.92, 0.08)
        t = -128 if e < 0 else -52
        o, _ = BODY(u_at(3.0), t)
        p, fr, m = bulge('haunch', 'fur', o - n.normalized() * 0.13, n, (0.6, 0.66, 0.42 if e < 0 else 0.36))
        s = o - n.normalized() * 0.13 + m * (0.42 if e < 0 else 0.36)
        scr(p, s, m, True)
        q = Shape()
        for k in range(3):
            a0 = 0.9 + k * 0.55 if e < 0 else math.pi - 0.9 - k * 0.55
            def on_haunch(a, b):
                r_, w = 0.42 + 0.53 * a, a0 + 0.26 * (b - 0.5) * math.sin(math.pi * min(0.97, max(0.03, a))) ** 0.7
                o_ = V(r_ * math.cos(w), r_ * math.sin(w), math.sqrt(1 - r_ * r_))
                return fr @ o_, m
            K.skin(q, on_haunch, (0, 1), (0, 1), (8, 2), 0.01)
        decal(deco(p, 'fur_b', q))
        x = KX + (0.98 if e > 0 else -1.12)
        p, d = on_mantel('hind_paw', 'fur_c', x, -1.55, (0.29, 0.36), 0.33, lambda q: K.blend(q, [(V(0, 0.12, 0.16), (0.24, 0.3, 0.17)), (V(0, -0.2, 0.15), (0.27, 0.2, 0.15))], 0.06), turn=e * 8, at=(0, -0.06, 0.32))
        d('fur_b', lambda q: [q.tube([V(u, -0.39, 0.1), V(u, -0.36, 0.22), V(u, -0.27, 0.285)], [0.012] * 3, seg=5) for u in (-0.09, 0.09)])
    # the good front leg stands, the other one has done it again
    L = K.Limb([(V(KX - 0.4, -0.84, 4.62), 0.24, 0.16), (V(KX - 0.44, -0.98, 4.2), 0.36, 0.3), (V(KX - 0.44, -1.22, 3.6), 0.3, 0.29), (V(KX - 0.4, -1.5, 3.0), 0.225, 0.225), (V(KX - 0.38, -1.66, 2.6), 0.23, 0.23)], X)
    f = Fine()
    f.look(lambda q: K.loft(q, [[L.point(u, 20 * j) for j in range(18)] for u in K.span(0, L.length, 14)], ends=True))
    K.loft(f.px, [[L.point(u, 45 * j) for j in range(8)] for u in K.span(0, L.length, 4)])
    p = part('front_leg', 'fur', f)
    ff = lambda u: min((L(u, t) for t in range(0, 360, 10)), key=lambda r_: r_[0].y)
    for z, mc in ((0.62, 0), (1.4, 0.3)):
        o, n = ff(z)
        scr(p, o, n, not mc, mc)
    q = Shape()
    for u in (0.3, 0.95, 1.6):
        K.skin(q, lambda a, b: L(u + 0.13 * (b - 0.5) * math.sin(math.pi * min(0.97, max(0.03, a))), 360 * a), (0.02, 0.98), (0, 1), (20, 2), 0.006)
    decal(deco(p, 'fur_b', q))
    p, d = on_mantel('front_paw', 'fur_c', KX - 0.38, -1.86, (0.27, 0.32), 0.4, lambda q: K.blend(q, [(V(0, 0.14, 0.2), (0.25, 0.25, 0.2)), (V(0, -0.18, 0.15), (0.28, 0.22, 0.15))], 0.05), turn=-4, at=(0, -0.17, 0.32))
    d('fur_b', lambda q: [q.tube([V(u, -0.385, 0.1), V(u, -0.35, 0.22), V(u, -0.25, 0.29)], [0.012] * 3, seg=5) for u in (-0.09, 0.09)])
    tip = on_dome(207, 7, 0.17)
    out = (tip - V(GX, GY, CZ)).normalized()
    sh = V(KX + 0.55, -0.78, 4.55)
    wr = tip + out * 0.12 + V(-0.14, -0.1, -0.12)
    L2 = K.Limb([(sh + V(-0.12, 0.1, 0.12), 0.24, 0.2), (sh + V(0.06, -0.08, -0.05), 0.35, 0.33), (sh + (wr - sh) * 0.4 + V(0.02, -0.28, -0.2), 0.3, 0.3), (sh + (wr - sh) * 0.74 + V(0, -0.22, -0.13), 0.235, 0.235), (wr, 0.22, 0.22)], Z)
    f = Fine()
    f.look(lambda q: K.loft(q, [[L2.point(u, 20 * j) for j in range(18)] for u in K.span(0, L2.length, 14)], ends=True))
    K.loft(f.px, [[L2.point(u, 45 * j) for j in range(8)] for u in K.span(0, L2.length, 4)])
    p = part('naughty_leg', 'fur', f)
    for k, mc in ((0.36, 0), (0.78, 0.3)):
        o, n = min((L2(L2.length * k, t) for t in range(0, 360, 10)), key=lambda r_: r_[0].y)
        scr(p, o, n, not mc, mc)
    q = Shape()
    for u in (0.2, 0.55, 0.88):
        K.skin(q, lambda a, b: L2(L2.length * u + 0.13 * (b - 0.5) * math.sin(math.pi * min(0.97, max(0.03, a))), 360 * a), (0.02, 0.98), (0, 1), (20, 2), 0.006)
    decal(deco(p, 'fur_b', q))
    f = Fine()
    sd = Z.cross(out).normalized()
    fr = K.frame(tip, sd, out.cross(sd), out)
    f.look(lambda q: K.into(q, lambda s: K.blend(s, [(V(0, -0.02, 0.07), (0.27, 0.25, 0.17)), (V(0, 0.2, 0.02), (0.26, 0.15, 0.13))], 0.045), fr))
    f.px.bm.free()
    f.px = Shape()
    f.px.box(V(-0.26, -0.24, -0.1), V(0.26, 0.32, 0.2), 0, fr)
    p = part('naughty_paw', 'fur_c', f)
    deco(p, 'fur_b', K.into(Shape(), lambda s: [s.tube([V(u, 0.34, 0.03), V(u, 0.3, 0.12), V(u, 0.2, 0.16)], [0.011] * 3, seg=5) for u in (-0.09, 0.09)], fr))
    deco(p, 'nose', K.into(Shape(), lambda s: [s.blob(V(u, v, -0.09), (w, w, 0.03), seg=10, rings=5) for u, v, w in ((0, -0.05, 0.1), (-0.15, 0.15, 0.05), (0, 0.2, 0.05), (0.15, 0.15, 0.05))], fr))
    scr(p, fr @ V(0.265, -0.02, 0.07), sd * 0.86 + out * 0.5, True)
    # the tail hangs over the edge: it knows how to relax
    P, Rr = K.flowing([V(KX + 0.1, KY + 1.45, 2.56), V(KX - 0.75, KY + 1.62, 2.52), V(X0 + 0.15, KY + 1.2, 2.53), V(X0 - 0.24, KY + 1.0, 2.34), V(X0 - 0.32, KY + 0.95, 1.7), V(X0 - 0.3, KY + 0.75, 1.2), V(X0 - 0.3, KY + 0.35, 1.02), V(X0 - 0.3, KY + 0.12, 1.24)], [0.22, 0.21, 0.2, 0.19, 0.19, 0.18, 0.16, 0.08], 4)
    cut = 9
    for nm, m, a, b in (('tail', 'fur', 0, cut), ('tail_end', 'fur', cut, len(P) - 1)):
        f = Fine()
        f.look(lambda q: q.tube(P[a:b + 1], Rr[a:b + 1], seg=16))
        f.px.bm.free()
        f.px = Shape().tube(P[a:b + 1:3] + ([P[b]] if (b - a) % 3 else []), Rr[a:b + 1:3] + ([Rr[b]] if (b - a) % 3 else []), seg=8)
        p = part(nm, m, f)
        q = Shape()
        for k in range(a + 1, b, 3):
            if k + 1 <= b and k < len(P) - 6:
                q.tube([P[k], P[k] + (P[k + 1] - P[k]) * 0.5, P[k + 1]], [Rr[k] + 0.004, Rr[k] + 0.008, Rr[k + 1] + 0.004], seg=16)
        if q.bm.faces:
            deco(p, 'fur_b', q)
        if nm == 'tail_end':
            deco(p, 'fur_c', Shape().tube([P[-5] + (P[-4] - P[-5]) * 0.2] + P[-4:] + [P[-1] + (P[-1] - P[-2]) * 0.3], [r_ + 0.008 for r_ in Rr[-5:]] + [0.02], seg=16))
            for i, mc in ((cut + 4, 0), (cut + 11, 0.35)):
                scr(p, P[i] - X * Rr[i], -X, not mc, mc)
        else:
            scr(p, P[3] + Z * Rr[3], Z, True)
            scr(p, P[7] + Z * Rr[7], Z, False, 0.3)
    # the collar, with its name and a bell
    c = BODY.point(u_at(5.3), 0) - X * BODY.c(u_at(5.3))[3]
    f = Fine()
    K.sweep(f, [(-0.14, 5.26), (0.05, 5.26), (0.07, 5.34), (0.05, 5.43), (-0.14, 5.43)], 0.004, math.pi - 0.004, lambda a, r_, z: V(c.x + (0.72 + r_) * math.cos(a), c.y + (0.68 + r_) * math.sin(a), z), 0.1)
    p = part('collar_back', 'collar', f)
    scr(p, V(c.x, c.y + 0.75, 5.345), Y, True)
    f = Fine()
    K.sweep(f, [(-0.14, 5.26), (0.05, 5.26), (0.07, 5.34), (0.05, 5.43), (-0.14, 5.43)], math.pi + 0.004, 2 * math.pi - 0.004, lambda a, r_, z: V(c.x + (0.72 + r_) * math.cos(a), c.y + (0.68 + r_) * math.sin(a), z), 0.1)
    p = part('cat_collar', 'collar', f)
    a = -125 * D2R
    q = V(c.x + 0.79 * math.cos(a), c.y + 0.75 * math.sin(a), 5.345)
    scr(p, q, V(math.cos(a), math.sin(a), 0).normalized(), True)
    b = V(c.x, c.y - 0.84, 5.12)
    deco(p, 'brass', Shape().blob(b, (0.15, 0.13, 0.15), seg=18, rings=11).cyl(b + Z * 0.16, 0.035, 0.07, seg=10))
    deco(p, 'black', Shape().box(b + V(-0.09, -0.14, -0.05), b + V(0.09, -0.105, -0.028), 0.004).blob(b + V(0, -0.12, -0.04), (0.03, 0.022, 0.03), seg=8, rings=5))
    # the head
    hs = lambda a_, e_, d_: head_at(a_, e_, d_)
    for nm, a0, a1, e0, e1, n, sc in (('cheek', -180, -90, -52, 38, (12, 12), ((-168, 8, 0),)), ('cheek', -90, 0, -52, 38, (12, 12), ((-22, -12, 0),)), ('back_of_the_head', 0, 90, -52, 38, (10, 12), ((68, 5, 0),)), ('back_of_the_head', 90, 180, -52, 38, (10, 12), ((112, 5, 0),))):
        if nm == 'cheek' and a0 == -90:
            sc = ((-52, -30, 0),)
        if nm == 'cheek' and a0 == -180:
            sc = ((-150, -20, 0),)
        p = furry(nm, 'fur', hs, (a0 + 0.3, a1 - 0.3), (e0, e1 - 0.3), n, sc)
        q = Shape()
        for e in (-16, 2, 20):
            if nm == 'cheek':
                r0, r1 = (-176, -150) if a0 == -180 else (-30, -4)
            else:
                r0, r1 = (6, 78) if a0 == 0 else (102, 174)
            K.skin(q, lambda a_, b_: head_at(r0 + (r1 - r0) * a_, e + 7 * (b_ - 0.5) * math.sin(math.pi * min(0.98, max(0.02, a_)))), (0, 1), (0, 1), (10, 2), 0.007)
        decal(deco(p, 'fur_b', q))
        if nm == 'cheek':           # a white muzzle, and what an eye looks like when it's nobody's fault
            e = -1 if a0 == -180 else 1
            q = Shape()
            K.skin(q, lambda a_, b_: head_at(-90 + e * (0.4 + a_ * 40 * math.sin(math.pi * min(0.97, b_ * 0.94 + 0.06)) ** 0.6), -51 + 51 * b_), (0, 1), (0, 1), (8, 10), 0.008)
            decal(deco(p, 'fur_c', q))
    f = Fine()
    f.look(lambda q: K.into(q, lambda s: s.lathe([(HR.x * math.cos(e), HR.z * math.sin(e)) for e in K.span(38 * D2R, 89 * D2R, 7)], V(0, 0, 0), seg=30), HM @ Matrix.Diagonal((1, HR.y / HR.x, 1, 1))))
    p = part('crown', 'fur', f)
    o, n = head_at(-90, 88)
    scr(p, HM @ V(0, 0, HR.z), (HM.to_3x3() @ Z), True)
    q = Shape()
    for u in (-0.2, 0.0, 0.2):
        K.skin(q, lambda a_, b_: (HM @ V(u + 0.075 * (b_ - 0.5) * (1.15 - a_), -HR.y * math.sqrt(max(0, 1 - ((u + 0.075 * (b_ - 0.5)) / HR.x) ** 2 - ((0.51 + 0.24 * a_) / HR.z) ** 2)), 0.51 + 0.24 * a_), head_at(-90 + u * 60, 40 + 34 * a_)[1]), (0, 1), (0, 1), (8, 2), 0.01)
    decal(deco(p, 'fur_b', q))
    for e in (-1, 1):
        # ears
        base = HM @ V(e * 0.56, 0.02, 0.52)
        ax = (HM.to_3x3() @ V(e * 0.34, 0.02, 1)).normalized()
        s = (HM.to_3x3() @ X)
        s = (s - ax * s.dot(ax)).normalized()
        fr = K.frame(base, s, ax, s.cross(ax))
        tri = [V(-0.33, -0.02, 0), V(0.33, -0.02, 0), V(0.26, 0.3, 0), V(0.05, 0.68, 0), V(-0.05, 0.68, 0), V(-0.26, 0.3, 0)]
        f = Fine()
        f.prism([fr @ (w - Z * 0.1) for w in tri], (fr.to_3x3() @ Z) * 0.2)
        p = part('ear', 'fur', f, bev=0.05)
        front = fr.to_3x3() @ Z
        deco(p, 'nose', K.into(Shape(), lambda q: q.prism([V(-0.19, 0.06, 0.098), V(0.19, 0.06, 0.098), V(0.15, 0.27, 0.098), V(0, 0.52, 0.098), V(-0.15, 0.27, 0.098)], Z * 0.016), fr))
        scr(p, fr @ V(0, 0.31, 0.114), front, True)
        # eyes: looking hard at something else
        o, n = head_at(-90 + e * 27, 12)
        f = Fine()
        s = Z.cross(n).normalized()
        g = K.frame(o - n * 0.09, s, n.cross(s), n)
        f.look(lambda q: K.into(q, lambda w: w.lathe([(0.2, 0), (0.2, 0.1), (0.17, 0.155), (0.1, 0.19), (0.004, 0.2)], V(0, 0, 0), seg=24), g))
        p = part('cat_eye', 'eye', f)
        deco(p, 'black', K.into(Shape(), lambda q: q.blob(V(-0.085, 0.05, 0.165), (0.055, 0.085, 0.035), seg=14, rings=8), g))
        deco(p, 'paint', K.into(Shape(), lambda q: q.blob(V(-0.065, 0.085, 0.198), (0.02, 0.02, 0.012), seg=8, rings=5), g))
        deco(p, 'fur_b', K.into(Shape(), lambda q: K.torus(q, V(0, 0, 0.09), 0.2, 0.026, seg=24, ring=6), g))
        scr(p, g @ V(0.045, -0.035, 0.193), n, True)
    # the muzzle: whistling
    o, n = head_at(-90, -16)
    s = Z.cross(n).normalized()
    g = K.frame(o - n * 0.1, s, n.cross(s), n)
    f = Fine()
    f.look(lambda q: K.into(q, lambda w: K.blend(w, [(V(-0.15, 0, 0.12), (0.2, 0.16, 0.15)), (V(0.15, 0, 0.12), (0.2, 0.16, 0.15)), (V(0, -0.17, 0.08), (0.13, 0.09, 0.12))], 0.04), g))
    f.px.bm.free()
    f.px = Shape()
    f.px.box(V(-0.33, -0.24, 0), V(0.33, 0.15, 0.25), 0, g)
    p = part('muzzle', 'fur_c', f)
    deco(p, 'nose', K.into(Shape(), lambda q: K.blend(q, [(V(-0.045, 0.13, 0.24), (0.06, 0.045, 0.05)), (V(0.045, 0.13, 0.24), (0.06, 0.045, 0.05)), (V(0, 0.09, 0.25), (0.035, 0.035, 0.04))], 0.02), g))
    deco(p, 'black', K.into(Shape(), lambda q: q.blob(V(0, -0.15, 0.19), (0.045, 0.045, 0.03), seg=12, rings=7), g))
    deco(p, 'white', K.into(Shape(), lambda q: [q.tube([V(e * 0.26, 0.02 - 0.05 * j, 0.2), V(e * 0.55, 0.06 - 0.08 * j, 0.24), V(e * 0.85, 0.03 - 0.13 * j, 0.2)], [0.01, 0.008, 0.003], seg=4) for e in (-1, 1) for j in range(3)], g))
    scr(p, g @ V(0.17, -0.005, 0.27), n, True)


# ===================================================================== build =====================================================================
hearthstone()
bricks()
dens()
fireplace()
mantelpiece()
on_the_mantelpiece()
garland()
stockings()
foot()
machine_room()
snowfield()
bakery()
cafe()
church()
plough()
pond()
villagers()
dome()
cat()

K.fewer_shades(K.FAMILIES + (('paint', 'white', 'trim', 'pale'), ('iron', 'dark', 'black'), ('wood', 'ginger'), ('fire', 'fire_b'), ('c_red', 'red', 'stock_a')))
B.join()
print('faces nobody sees:', K.cull_hidden())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.09, base=0.95, decal_ao=0.25, grain={'wood': ((1.0, 14.0, 14.0), 0.16), 'wood_b': ((1.0, 14.0, 14.0), 0.16), 'foot': ((2.0, 2.0, 16.0), 0.14), 'foot_b': ((2.0, 2.0, 16.0), 0.14), 'fur': ((9.0, 9.0, 2.0), 0.12)})
    print('meshes saved:', K.mix_colours(ROOT, 'snowglobe'))
B.save(ROOT, 'snowglobe')
