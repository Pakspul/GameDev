"""The living room for Unscrew: the family is on holiday, and the pets are throwing a party. When the family calls, a cat and a dog
hold a painting of a tidy room in front of the camera.

A corner of a house, cut out with the ground under it: back wall and left wall, open to the front and the right. Nothing is static.

Builds the scene from scratch, saves blender/unscrew/livingroom.blend and exports games/unscrew/real/livingroom.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/livingroom.py   (docs/UNSCREW-BLENDER.md)

Inside: the family on the television, the painting (its empty frame still hangs on the wall), a dog at the turntables on an ironing
board, a polonaise of guinea pigs, a dachshund with the lampshade on his head, a goldfish, a tortoise with drinks, a rabbit at the
fire, and an old cat who isn't having any of it. Behind the house a raccoon delivers pizza; on the left the guests queue for the cat
flap. In the seat of the sofa mice run a hotel. Under the floor the downstairs neighbours, who are moles, bang on the ceiling, a
hedgehog tries to hibernate, and the dog has his vault: that's where the car keys are.

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * what stands against the back wall points to the front or up, what stands against the left wall to the right or up;
  * the bricks outside point outwards and hide the screws of the walls inside;
  * what stands on something hides its anchors: cushions > what's lost in the sofa > sofa > floor > vault > soil > foundation.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
import unscrew_rooms as R  # noqa: E402
from unscrew_kit import Fine, Shape, at_, bx, decal, facing, into, place, solid  # noqa: E402
from unscrew_rooms import GAP, PI, V, X, Y, Z  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(77)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'wall': ('#4f8f92', 0.9), 'wall_b': ('#6ba7a6', 0.9), 'cream': ('#f6eedd', 0.6), 'white': ('#fdfaf4', 0.55), 'oak': ('#c98f55', 0.7), 'oak_b': ('#9a6839', 0.75), 'parquet': ('#cf9a5f', 0.55), 'parquet_b': ('#c08a50', 0.55), 'parquet_c': ('#dbab73', 0.55), 'joint': ('#7d5632', 0.9),
    'sofa': ('#e4694f', 0.95), 'sofa_b': ('#c9543d', 0.95), 'cushion': ('#f3c04f', 0.95), 'rug_a': ('#f4e4cb', 1.0), 'rug_b': ('#d9566a', 1.0), 'rug_c': ('#2f6f78', 1.0), 'chair': ('#5b7f4e', 0.95),
    'brick': ('#b5604a', 0.9), 'brick_b': ('#9c4e3c', 0.9), 'brick_c': ('#c97b60', 0.9), 'mortar': ('#d8c9b4', 0.95), 'door': ('#d9a02f', 0.5), 'slate': ('#5b646d', 0.8),
    'grass': ('#7fae55', 0.95), 'grass_b': ('#98c267', 0.95), 'paving': ('#b9b0a2', 0.95), 'paving_b': ('#a59c8e', 0.95), 'soil': ('#8a6245', 0.95), 'soil_b': ('#744f37', 0.95), 'soil_c': ('#a07a57', 0.95), 'rock': ('#a79c8e', 0.95), 'slab': ('#8e8a84', 0.95),
    'steel': ('#c5cbd0', 0.25, 0.7), 'mirror': ('#e6edf2', 0.12, 0.85), 'brass': ('#e0b04c', 0.28, 0.75), 'iron': ('#3c3f45', 0.5, 0.45), 'black': ('#25262b', 0.5), 'dark': ('#3a3b40', 0.7), 'glass': ('#cfe8ee', 0.05, 0.1, 0, 0.26),
    'fire': ('#ff8a2e', 0.5, 0, 1.2), 'fire_b': ('#ffd25a', 0.5, 0, 1.2), 'lamp': ('#ffe2a0', 0.4, 0, 1.0), 'light_a': ('#ff8fc0', 0.6, 0, 0.8), 'light_b': ('#8fe6ff', 0.6, 0, 0.8), 'light_c': ('#ffe58a', 0.6, 0, 0.8),
    'tv_sky': ('#8fd3f2', 0.4, 0, 0.75), 'tv_sea': ('#3f9ec9', 0.4, 0, 0.7), 'tv_sand': ('#f5dca0', 0.4, 0, 0.75), 'tv_a': ('#f2c19b', 0.4, 0, 0.7), 'tv_b': ('#ef6a5a', 0.4, 0, 0.7),
    'leaf': ('#5f9a4c', 0.85), 'leaf_b': ('#86b85e', 0.85), 'bloom': ('#e8556a', 0.8), 'bark': ('#7d6048', 0.95), 'terra': ('#c9744d', 0.9),
    'red': ('#d94a38', 0.45), 'orange': ('#ef8f34', 0.5), 'yellow': ('#f6cb45', 0.5), 'green': ('#58a05a', 0.5), 'blue': ('#4a7fb0', 0.4), 'plum': ('#7b5596', 0.5), 'pink': ('#f4a9b8', 0.7), 'lemonade': ('#f8a35c', 0.2, 0, 0.25), 'card': ('#d8b283', 0.9),
    'cat': ('#e39a4c', 0.9), 'greycat': ('#8d929c', 0.9), 'dog': ('#8a6244', 0.9), 'dog_b': ('#c98a4e', 0.9), 'pale': ('#fbf0df', 0.9), 'rabbit': ('#d9cfc2', 0.9), 'mouse': ('#9c958e', 0.9), 'raccoon': ('#7f8389', 0.9), 'mask': ('#35363c', 0.9), 'hedgehog': ('#c9a27c', 0.9), 'spine': ('#5f4836', 0.9), 'mole': ('#4b4650', 0.9), 'piglet': ('#f3a9a4', 0.8), 'shell': ('#7d8a4a', 0.7), 'frog': ('#6db35a', 0.6), 'fish': ('#ff8a33', 0.4), 'beak': ('#f0a03a', 0.6), 'duck': ('#ffd23f', 0.5),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor

# ===================================================================== the plan =====================================================================
# -y is the front. Inside x runs from -3.1 to 3.5 and y from -3 to 2.3; the path is on the left of the house, the garden behind it.
GX0, GX1, GY0, GY1 = -4.4, 3.5, -3.0, 3.7
G0, G1, GR, FZ = 0.25, 0.5, 1.4, 1.6            # underside and top of the foundation, the top of the soil, the floor
BY, LX, TH = 2.3, -3.1, 0.16                    # the faces of the back wall and the left one, and how thick each layer is
WT, WY0 = 4.2, -1.7                             # the top of the walls, and how far the left one comes to the front
OUT = -(2 * TH + 0.006)                         # the outside of a wall, seen from its face
ZF, ZL = FZ + GAP, 1.58 + GAP                   # what stands on the floor, and on the lawn or the path
WIN = (-0.8, 0.66, FZ + 1.12, FZ + 2.1)
DOOR = (0.93, 1.77, FZ + 0.006, FZ + 1.85)
BACK, LEFT = R.Wall('x', BY), R.Wall('y', LX)
FLOOR, YARD, SOIL, SLAB = {}, {}, {}, {}


def stand(name, m, x, y, half, h, look, turn=0.0, reg=None, **k):
    """Something on the floor, or on the ground outside (reg=YARD)."""
    k.setdefault('gap', GAP)
    return K.thing(B, name, m, V(x, y, ZL if reg is YARD else ZF), half, h, look, R.host_at(reg or FLOOR, x, y), turn, **k)


def pet(name, kind, x, y, turn=0.0, k=1.0, reg=None, z=None, host=None, **kw):
    return R.pet(B, name, kind, V(x, y, z if z is not None else ZL if reg is YARD else ZF), turn, k, host or R.host_at(reg or FLOOR, x, y), **kw)


def on(host, name, m, c, half, h, look, turn=0.0, **k):
    k.setdefault('gap', GAP)
    return K.thing(B, name, m, c, half, h, look, host, turn, **k)


def g_of(c, turn):
    return at_(c, turn)


# ===================================================================== the ground =====================================================================
def ground():
    SLAB.update(R.slabs(B, 'slab', (GX0, -0.45, GX1), (GY0, 0.4, GY1), G0, G1))
    lo = G1 + 0.006
    xm = -0.45
    hole = lambda u0, u1: (u0, u1, 0.62, 1.29)  # noqa: E731
    for nm, x0, x1, y0, y1, den in (('fl', GX0, xm, GY0, -0.9, (0, hole(1.3, 3.5))), ('fr', xm, GX1, GY0, -0.9, (0, hole(0.75, 2.95))), ('ml', GX0, -2.3, -0.9, 0.9, None), ('mr', 2.3, GX1, -0.9, 0.9, None),
                                    ('bl', GX0, xm, 0.9, GY1, (2, hole(0.6, 2.8))), ('br', xm, GX1, 0.9, GY1, (2, hole(1.1, 3.3)))):
        a, b = x0 + 0.004 * (x0 > GX0), x1 - 0.004 * (x1 < GX1)
        c, d = y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < GY1)
        f = Fine()
        if den:
            K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], den[0], lo, GR, *den[1], 0.86, step=0.045, even=True)
        else:
            bx(a, b, c, d, lo, GR, 0.3, f)
        p = part('soil', 'soil', f)
        SOIL[x0, x1, y0, y1] = p
        for xo, s in ((GX0, -1), (GX1, 1)):
            if xo in (x0, x1):
                K.soil_face(B, p, V(xo, c if s > 0 else d, 0), Y * s, d - c, X * s, lo, GR, RND, stones=('rock',))
                ym = (c + d) / 2
                scr(p, V(xo, ym + (0.55 if d - c > 2 else 0.35), 0.95), X * s, True)
                scr(p, V(xo, ym - (0.55 if d - c > 2 else 0.35), 0.95), X * s, min_cx=0.2)
        for yo, s in ((GY0, -1), (GY1, 1)):
            if yo in (y0, y1):
                u0, u1 = den[1][:2]
                o = V(a if s < 0 else b, yo, 0)
                K.soil_face(B, p, o, X * -s, b - a, Y * s, lo, GR, RND, skip=lambda u, z: u0 - 0.15 < u < u1 + 0.15, stones=('rock',))
                scr(p, o + X * -s * (u0 - 0.4 if u0 > 0.7 else 0.3) + Z * 0.95, Y * s, min_cx=0.1)
                scr(p, o + X * -s * (u1 + 0.32) + Z * 0.95, Y * s, min_cx=0.3)
        if x1 - x0 > 2.5:
            for k in (0.25, 0.75):
                anchor(R.host_at(SLAB, x0 + (x1 - x0) * k, (y0 + y1) / 2), V(x0 + (x1 - x0) * k, (y0 + y1) / 2, G1), Z)
    # ----- the floor of the room: parquet, in nine pieces
    fx0, fy1 = LX - 2 * TH - 0.012, BY + 2 * TH + 0.012
    n = 0
    for y0, y1, xs in ((GY0, -1.0, (fx0, -1.2, 1.3, GX1)), (-1.0, 0.95, (fx0, -1.1, 1.1, GX1)), (0.95, fy1, (fx0, -1.72, 1.55, GX1))):
        for x0, x1 in zip(xs, xs[1:]):
            a, b = x0 + 0.004 * (x0 > fx0), x1 - 0.004 * (x1 < GX1)
            c, d = y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < fy1)
            t = part('floor', 'joint', bx(a, b, c, d, GR + 0.006, FZ, 0.45), bev=0.008)
            FLOOR[x0, x1, y0, y1] = t
            R.herringbone(B, t, (a + 0.01, b - 0.01, c + 0.01, d - 0.01), FZ, ('parquet', 'parquet_b', 'parquet_c'), RND, 0.58, 0.145)
            q = Shape()
            if y0 == GY0:
                q.box(V(a + 0.01, GY0 - 0.012, FZ - 0.05), V(b - 0.01, GY0 + 0.02, FZ + 0.001), 0.004)
                for u, mc in ((0.3, 0), (0.72, 0.12)):
                    scr(t, V(a + (b - a) * u, GY0, 1.49), -Y, not mc, mc)
            if x1 == GX1:
                q.box(V(GX1 - 0.02, c + 0.01, FZ - 0.05), V(GX1 + 0.012, d - 0.01, FZ + 0.001), 0.004)
                scr(t, V(GX1, (c + d) / 2 + 0.3, 1.49), X, True)
                scr(t, V(GX1, (c + d) / 2 - 0.4, 1.49), X, min_cx=0.2)
            if q.bm.verts:
                deco(t, 'oak_b', q)
            else:
                q.bm.free()
            n += 1
    for x, y in ((-3.6, -1.9), (-1.9, -1.9), (0.4, -1.9), (2.6, -1.9), (-3.6, 0.3), (2.9, 0.3), (-3.7, 2.2), (-1.4, 1.9), (0.6, 1.9), (2.7, 1.7)):
        anchor(R.host_at(SOIL, x, y), V(x, y, GR), Z)
    # ----- outside: paving along the left, grass behind the house
    px1, ly0 = fx0 - 0.006, fy1 + 0.006
    for y0, y1 in ((GY0, -1.2), (-1.2, 0.7), (0.7, ly0)):
        p = part('path', 'paving', bx(GX0, px1, y0 + 0.004 * (y0 > GY0), y1 - 0.004, GR + 0.006, 1.58, 0.4), bev=0.01)
        YARD[GX0, px1 + 0.01, y0, y1] = p
        q = K.joints(Shape(), GX0, px1, y0 + 0.004, y1 - 0.004, 1.58, 0.32, 0.32, 0.007)
        decal(deco(p, 'dark', q))
        t2 = Shape()
        for i in range(3):
            for j in range(round((y1 - y0) / 0.32)):
                if RND.random() < 0.35:
                    w, h = (px1 - GX0) / 3, (y1 - y0) / round((y1 - y0) / 0.32)
                    R.quad(t2, [V(GX0 + w * (i + a) + s, y0 + h * (j + b) + r, 1.5815) for a, b, s, r in ((0, 0, 0.012, 0.012), (1, 0, -0.012, 0.012), (1, 1, -0.012, -0.012), (0, 1, 0.012, -0.012))], Z)
        decal(deco(p, 'paving_b', t2))
        ym = (y0 + y1) / 2
        scr(p, V(GX0, ym + 0.45, 1.49), -X, True)
        scr(p, V(GX0, ym - 0.45, 1.49), -X, min_cx=0.2)
        if y0 == GY0:
            scr(p, V((GX0 + px1) / 2, GY0, 1.49), -Y, min_cx=0.1)
    for x0, x1 in ((GX0, -1.7), (-1.7, 1.2), (1.2, GX1)):
        a, b = x0 + 0.004 * (x0 > GX0), x1 - 0.004 * (x1 < GX1)
        p = part('lawn', 'grass', bx(a, b, ly0, GY1, GR + 0.006, 1.58, 0.35), bev=0.02)
        YARD[x0, x1, ly0 - 0.01, GY1] = p
        g1, g2 = Shape(), Shape()
        pts = [V(RND.uniform(a + 0.08, b - 0.08), ly0 + (GY1 - ly0) * RND.random() ** 0.8 * 0.95, 1.58) for _ in range(36)]
        K.tufts(g1, pts[:18], RND, (0.05, 0.11), 5, 0.012)
        K.tufts(g2, pts[18:], RND, (0.05, 0.11), 5, 0.012)
        deco(p, 'grass_b', g1)
        deco(p, 'leaf', g2)
        for u, mc in ((0.27, 0), (0.75, 0.15)):
            scr(p, V(a + (b - a) * u, GY1, 1.49), Y, not mc, mc)
        if x1 == GX1:
            scr(p, V(GX1, 3.2, 1.49), X, min_cx=0.25)
    for x, y in ((-3.9, -2.2), (-3.9, 0.0), (-3.9, 3.2), (-0.6, 3.2), (2.4, 3.2)):
        anchor(R.host_at(SOIL, x, y), V(x, y, GR), Z)


def dens():
    """The neighbours."""
    zf = 0.632
    fl, fr = R.host_at(SOIL, -2, -2), R.host_at(SOIL, 2, -2)
    y = GY0 + 0.24
    # ----- downstairs: the moles have to work tomorrow
    x0 = GX0 + 1.3
    p, g, d = R.in_den(B, fl, 'mole_with_broom', 'mole', V(x0 + 0.42, y, zf), 0.2, 8, 0.86, arms=((-0.13, -0.09, 0.5), (0.13, -0.1, 0.36)), eyes=None, belly='blue', nod=-16)
    R.hold(d, 'oak', (-0.13, -0.1, 0.18), (-0.13, -0.09, 0.62), 0.01)
    d('yellow', lambda q: q.cyl(V(-0.13, -0.09, 0.655), 0.03, 0.07, r2=0.06, seg=9))
    d('white', lambda q: q.cyl(V(0.0, 0.0, 0.565), 0.1, 0.05, r2=0.07, seg=12).tube([V(0, 0, 0.58), V(0.06, 0.04, 0.63), V(0.13, 0.05, 0.56)], [0.06, 0.035, 0.01], seg=7))

    def bed(q):
        q.box(V(-0.46, -0.2, 0.05), V(0.46, 0.2, 0.17), 0.02).box(V(-0.5, -0.2, 0), V(-0.45, 0.2, 0.42), 0.02).box(V(0.45, -0.2, 0), V(0.5, 0.2, 0.3), 0.02)
    p, g, d = K.den(B, fl, 'mole_bed', 'oak_b', V(x0 + 1.3, y, zf), 0.46, 0.18, bed, 0, 0.42, GAP)
    d('blue', lambda q: K.pillow(q, V(0.12, 0.0, 0.24), (0.66, 0.42, 0.2), n=12))
    d('white', lambda q: K.pillow(q, V(-0.32, 0.0, 0.22), (0.24, 0.36, 0.12), n=9))
    d('mole', lambda q: q.blob(V(-0.27, -0.02, 0.31), (0.09, 0.09, 0.085), seg=12, rings=8).blob(V(-0.27, -0.11, 0.295), (0.03, 0.05, 0.026), seg=8, rings=5))
    d('pink', lambda q: q.blob(V(-0.27, -0.16, 0.297), (0.02, 0.013, 0.013), seg=7, rings=5))
    d('white', lambda q: K.pillow(q, V(-0.27, 0.01, 0.41), (0.34, 0.26, 0.11), Matrix.Rotation(0.15, 4, 'Y'), n=10))
    d('mole', lambda q: [q.tube([V(-0.27 + s * 0.1, 0, 0.27), V(-0.27 + s * 0.15, -0.03, 0.34), V(-0.27 + s * 0.12, -0.02, 0.44)], [0.026, 0.024, 0.028], seg=6) for s in (-1, 1)])
    p, g, d = K.den(B, fl, 'mole_nightstand', 'oak', V(x0 + 1.99, y + 0.02, zf), 0.18, 0.2, lambda q: q.box(V(-0.12, -0.13, 0), V(0.12, 0.1, 0.24), 0.012), -8, 0.42, GAP)
    d('red', lambda q: q.cyl(V(-0.02, -0.02, 0.32), 0.075, 0.05, axis=Y, seg=18))
    d('white', lambda q: q.cyl(V(-0.02, -0.048, 0.32), 0.06, 0.008, axis=Y, seg=18))
    d('black', lambda q: q.box(V(-0.024, -0.056, 0.32), V(-0.016, -0.052, 0.365)).box(V(-0.02, -0.056, 0.316), V(0.02, -0.052, 0.324)).tube([V(-0.06, -0.02, 0.25), V(-0.05, -0.02, 0.28)], [0.01, 0.01], seg=5).tube([V(0.02, -0.02, 0.25), V(0.01, -0.02, 0.28)], [0.01, 0.01], seg=5))
    d('brass', lambda q: [q.blob(V(-0.02 + s * 0.05, -0.02, 0.395), (0.03, 0.03, 0.022), seg=8, rings=5) for s in (-1, 1)])
    # ----- a hedgehog who sleeps until March, if they let him
    x0 = -0.45 + 0.75

    def nest(q):
        q.blob(V(0, 0.0, 0.05), (0.36, 0.21, 0.1), seg=18, rings=8)
    p, g, d = K.den(B, fr, 'hedgehog_nest', 'card', V(x0 + 0.62, y, zf), 0.36, 0.18, nest, 0, 0.42, GAP)
    lv = [Shape(), Shape()]
    K.foliage(lv, [(V(0, 0.0, 0.06), (0.36, 0.22, 0.1))], 110, 0.05, RND)
    for m, q in zip(('orange', 'soil_c'), lv):
        decal(d(m, lambda s, q=q: s.bm.from_mesh(_mesh(q))))
    d('hedgehog', lambda q: K.blend(q, [(V(0.0, 0, 0.22), (0.19, 0.14, 0.13)), (V(-0.17, -0.04, 0.2), (0.08, 0.075, 0.07)), (V(-0.245, -0.07, 0.19), (0.04, 0.03, 0.025))], 0.035))

    def spines(q):
        r = random.Random(2)
        for _ in range(120):
            n = V(r.gauss(0.2, 1), r.gauss(0, 1), abs(r.gauss(0.3, 1))).normalized()
            q.cyl(V(0.02, 0, 0.22) + V(n.x * 0.19, n.y * 0.14, n.z * 0.13), 0.014, 0.09, axis=n + X * 0.4, r2=0.001, seg=4, smooth=False)
    d('spine', spines)
    d('black', lambda q: q.blob(V(-0.288, -0.08, 0.2), (0.015,) * 3, seg=7, rings=5).tube([V(-0.21, -0.112, 0.235), V(-0.195, -0.113, 0.222), V(-0.18, -0.11, 0.235)], [0.005] * 3, seg=4))
    d('rug_b', lambda q: [q.blob(V(-0.15, s * 0.082 - 0.035, 0.22), (0.035, 0.02, 0.035), seg=9, rings=6) for s in (-1, 1)] and K.torus(q, V(-0.15, -0.035, 0.215), 0.085, 0.01, axis=X, seg=12, ring=5, a0=0, a1=180))
    p, g, d = K.den(B, fr, 'hedgehog_sign', 'oak', V(x0 + 1.42, y, zf), 0.24, 0.18, lambda q: q.box(V(-0.24, -0.05, 0.3), V(0.24, -0.02, 0.56), 0.008).box(V(-0.025, -0.03, 0), V(0.025, 0.02, 0.4), 0.004).box(V(-0.12, -0.08, 0), V(0.12, 0.08, 0.05), 0.01), 0, 0.57, GAP)
    for s, z in (('WEKKEN', 0.49), ('IN MAART', 0.4)):
        decal(deco(p, 'cream', K.letters(Shape(), s, g @ facing(V(0, -0.051, z), -Y), 0.062, 0.006, 0.002, 1.05)))
    p, g, d = K.den(B, fr, 'winter_stock', 'terra', V(x0 + 1.95, y, zf), 0.18, 0.19, lambda q: q.lathe([(0.11, 0), (0.16, 0.08), (0.15, 0.24), (0.1, 0.3), (0.11, 0.33), (0.0, 0.33)], seg=20), 0, 0.42, GAP)
    d('card', lambda q: [q.blob(V(0.05 * math.cos(k * 2.1), 0.05 * math.sin(k * 2.1), 0.35 + 0.03 * (k % 2)), (0.035, 0.035, 0.042), seg=8, rings=6) for k in range(5)])
    # ----- at the back: ants who take the leftovers home, and glow-worms with a party of their own
    y, bl, br = GY1 - 0.24, R.host_at(SOIL, -2, 2), R.host_at(SOIL, 2, 2)
    x1 = -0.454 - 0.6

    def ant(q, c, k=1.0, turn=0.0):
        def look(s):
            s.blob(V(0, 0.08, 0.07), (0.04, 0.06, 0.04), seg=9, rings=6).blob(V(0, 0.0, 0.07), (0.026, 0.035, 0.028), seg=7, rings=5).blob(V(0, -0.06, 0.085), (0.035, 0.035, 0.035), seg=8, rings=6)
            for e in (-1, 1):
                for a in (-0.03, 0.0, 0.03):
                    s.tube([V(e * 0.02, a, 0.07), V(e * 0.06, a * 1.7, 0.09), V(e * 0.085, a * 2.2, 0.0)], [0.006] * 3, seg=4)
                s.tube([V(e * 0.015, -0.085, 0.11), V(e * 0.035, -0.12, 0.15)], [0.005, 0.004], seg=4)
        into(q, look, Matrix.Translation(V(*c)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Scale(k, 4))

    def slice_(q):
        q.prism([V(-0.36, -0.02, 0.29), V(0.34, -0.17, 0.3), V(0.34, 0.15, 0.3)], Z * 0.05, 0.008)
    p, g, d = K.den(B, bl, 'pizza_slice', 'yellow', V(x1 - 0.62, y, zf), 0.36, 0.2, slice_, 180, 0.42, GAP)
    d('orange', lambda q: K.bar(q, V(0.34, -0.19, 0.325), V(0.34, 0.17, 0.325), 0.07, 0.07, side=X))
    d('red', lambda q: [q.cyl(V(a, b, 0.352), 0.05, 0.012, seg=14) for a, b in ((0.2, -0.06), (0.22, 0.08), (0.02, 0.0), (-0.16, -0.01))])
    d('black', lambda q: [ant(q, c, 1.75, 90) for c in ((-0.2, 0.0, 0), (0.06, -0.05, 0), (0.3, 0.05, 0))])
    p, g, d = K.den(B, bl, 'ant_foreman', 'black', V(x1 - 1.36, y, zf), 0.18, 0.2, lambda q: q.blob(V(0, 0.03, 0.12), (0.1, 0.1, 0.12), seg=14, rings=9).blob(V(0, 0, 0.27), (0.055, 0.05, 0.06), seg=10, rings=7).blob(V(0, -0.02, 0.38), (0.08, 0.075, 0.075), seg=12, rings=8), 180, 0.46, GAP)
    d('black', lambda q: [q.tube([V(e * 0.05, 0, 0.28), V(e * 0.14, -0.04, 0.25), V(e * 0.17, -0.1, 0.32)], [0.014] * 3, seg=5).tube([V(e * 0.03, -0.05, 0.44), V(e * 0.07, -0.1, 0.52)], [0.009, 0.007], seg=5) for e in (-1, 1)])
    d('orange', lambda q: q.blob(V(0, -0.01, 0.41), (0.086, 0.082, 0.06), seg=14, rings=7).cyl(V(0, -0.03, 0.405), 0.1, 0.012, seg=16))
    d('white', lambda q: [q.blob(V(e * 0.03, -0.09, 0.385), (0.018, 0.01, 0.02), seg=7, rings=5) for e in (-1, 1)])
    p, g, d = K.den(B, bl, 'ant_store', 'oak_b', V(x1 - 1.92, y, zf), 0.2, 0.18, lambda q: [q.box(V(-0.19, -0.11, z), V(0.19, 0.12, z + 0.025), 0.004) for z in (0.0, 0.2, 0.4)] + [q.box(V(a, -0.11, 0), V(a + 0.02, 0.12, 0.42), 0.003) for a in (-0.19, 0.17)], 180, 0.44, GAP)
    d('yellow', lambda q: q.prism([V(-0.15, -0.08, 0.026), V(0.0, -0.08, 0.026), V(-0.07, 0.06, 0.026)], Z * 0.08, 0.004).cyl(V(0.09, 0, 0.29), 0.05, 0.12, seg=12))
    d('red', lambda q: q.blob(V(0.09, -0.02, 0.07), (0.045,) * 3, seg=9, rings=6).blob(V(-0.1, -0.02, 0.265), (0.05, 0.05, 0.04), seg=9, rings=6))
    x1 = GX1 - 1.1

    def worm(q, c, h, bend):
        c = V(*c)
        q.tube(*K.flowing([c, c + V(bend * 0.4, 0, h * 0.35), c + V(-bend * 0.3, 0, h * 0.7), c + V(bend * 0.2, -0.02, h)], [0.034, 0.036, 0.034, 0.03], 4), seg=8)

    def worms(d, L, m='pink'):
        d(m, lambda q: [worm(q, *w) for w in L])
        d('black', lambda q: [q.blob(V(*c) + V(b * 0.2 + s * 0.014, -0.045, h - 0.005), (0.007,) * 3, seg=5, rings=4) for c, h, b in L for s in (-1, 1)])
    p, g, d = K.den(B, br, 'glow_worms', 'dark', V(x1 - 0.55, y, zf), 0.3, 0.19, lambda q: q.box(V(-0.3, -0.16, 0), V(0.3, 0.14, 0.05), 0.012).box(V(-0.12, -0.17, 0.05), V(0.12, -0.1, 0.32), 0.01), 180, 0.44, GAP)
    d('light_b', lambda q: [q.box(V(a, -0.164, 0.012), V(a + 0.07, -0.159, 0.038)) for a in (-0.27, -0.17, 0.1, 0.2)])
    worms(d, (((-0.2, -0.02, 0.05), 0.4, 0.09), ((0.2, 0.0, 0.05), 0.36, -0.1), ((0.0, 0.04, 0.05), 0.44, 0.08)))
    d('light_a', lambda q: q.blob(V(-0.2 + 0.0, -0.02, 0.09), (0.045, 0.045, 0.05), seg=9, rings=6).blob(V(0.2, 0, 0.09), (0.045, 0.045, 0.05), seg=9, rings=6))
    p, g, d = K.den(B, br, 'worm_band', 'oak', V(x1 - 1.35, y, zf), 0.24, 0.18, lambda q: q.box(V(-0.24, -0.14, 0), V(0.24, 0.12, 0.09), 0.012).cyl(V(0.08, -0.13, 0.19), 0.1, 0.1, axis=Y, seg=20), 180, 0.44, GAP)
    d('white', lambda q: q.cyl(V(0.08, -0.183, 0.19), 0.088, 0.008, axis=Y, seg=20))
    d('brass', lambda q: q.cyl(V(0.2, -0.06, 0.32), 0.07, 0.008, axis=V(0.2, -0.2, 1), seg=16).cyl(V(0.2, -0.06, 0.2), 0.008, 0.24, seg=5))
    worms(d, (((0.08, 0.03, 0.09), 0.38, 0.1), ((-0.14, -0.01, 0.09), 0.34, -0.07)), 'piglet')
    d('black', lambda q: q.cyl(V(-0.15, -0.09, 0.36), 0.02, 0.05, axis=V(0, -1, 0.6), seg=9).cyl(V(-0.15, -0.1, 0.2), 0.006, 0.28, seg=5))
    p, g, d = K.den(B, br, 'worm_bar', 'terra', V(x1 - 1.93, y, zf), 0.18, 0.18, lambda q: q.lathe([(0.13, 0), (0.16, 0.2), (0.17, 0.2), (0.17, 0.25), (0.0, 0.25)], seg=20), 180, 0.42, GAP)
    worms(d, (((0.02, 0.02, 0.24), 0.2, 0.07),))
    d('lemonade', lambda q: q.lathe([(0.02, 0.25), (0.03, 0.33), (0.0, 0.33)], V(-0.09, -0.06, 0), seg=10))


def _mesh(q):
    me = bpy.data.meshes.new('tmp')
    q.bm.to_mesh(me)
    q.bm.free()
    return me


def vault():
    """What the dog has buried, under the middle of the floor."""
    z = G1 + GAP
    n = lambda x, y=0: R.host_at(SLAB, x, y)  # noqa: E731
    c = V(-1.2, 0.0, z)
    p, d = on(n(-1.2), 'vault', 'iron', c, (0.42, 0.36), 0.74, lambda q: q.box(V(-0.42, -0.3, 0.03), V(0.42, 0.36, 0.74), 0.03), at=(0.0, -0.36, 0.42), n=(0, -1, 0))
    d('steel', lambda q: q.box(V(-0.35, -0.345, 0.1), V(0.35, -0.3, 0.68), 0.02).cyl(V(0, -0.35, 0.42), 0.19, 0.02, axis=Y, seg=24) and [q.cyl(V(-0.35, -0.33, a), 0.03, 0.12, seg=8) for a in (0.22, 0.56)])
    d('brass', lambda q: [q.tube([V(0.22 * math.cos(a), -0.37, 0.42 + 0.22 * math.sin(a)), V(0.28 * math.cos(a), -0.4, 0.42 + 0.28 * math.sin(a))], [0.012, 0.018], seg=6) for a in (PI / 6 + k * PI / 3 for k in range(6))])
    decal(deco(p, 'cream', K.letters(Shape(), 'KLUIS VAN BOBBIE', K.frame(c + V(0, 0.05, 0.742), X, Y, Z), 0.07, 0.006, 0.002)))

    def bones(q):
        for a, b, zz, t in ((-0.1, 0.0, 0.08, 0.3), (0.12, 0.06, 0.09, -0.5), (0.0, -0.1, 0.2, 0.05), (0.05, 0.08, 0.27, 1.0)):
            u = V(math.cos(t), math.sin(t), 0)
            o = V(a, b, zz)
            q.cyl(o, 0.035, 0.46, axis=u, seg=9)
            for s in (-1, 1):
                for e in (-1, 1):
                    q.blob(o + u * 0.24 * s + V(-u.y, u.x, 0) * 0.04 * e, (0.05, 0.05, 0.045), seg=8, rings=6)
    p, d = on(n(-0.2), 'bone_stock', 'pale', V(-0.12, 0.1, z), (0.36, 0.26), 0.36, bones, turn=10)
    # the car keys: that's why they went by train
    p, d = on(n(0.8), 'car_keys', 'red', V(0.75, -0.2, z), (0.3, 0.2), 0.34, lambda q: q.box(V(-0.3, -0.2, 0), V(0.3, 0.2, 0.2), 0.03), turn=-14)
    d('brass', lambda q: K.pillow(q, V(0, 0, 0.21), (0.46, 0.3, 0.12), n=10))
    d('steel', lambda q: K.torus(q, V(-0.08, 0, 0.29), 0.06, 0.009, seg=18, ring=6).cyl(V(0.05, 0.02, 0.29), 0.012, 0.18, axis=X, seg=7).box(V(0.1, -0.03, 0.282), V(0.13, 0.02, 0.298)).box(V(0.05, -0.03, 0.282), V(0.07, 0.02, 0.298)))
    d('black', lambda q: q.box(V(-0.22, -0.07, 0.27), V(-0.1, 0.06, 0.31), 0.012))
    R.sign(d, B, p, at_(V(0.75, -0.2, z), -14), 'AUTO', o=(0, -0.222, 0.1), w=0.4, h=0.14, size=0.09)
    p, d = on(n(1.7), 'lost_slippers', 'plum', V(1.62, 0.15, z), (0.3, 0.22), 0.3, lambda q: [into(q, lambda s: s.box(V(-0.075, -0.18, 0), V(0.075, 0.17, 0.035), 0.012).blob(V(0, -0.09, 0.05), (0.08, 0.1, 0.07), seg=12, rings=7), at_(V(*c), t)) for c, t in (((-0.17, 0, 0), 10), ((0.02, 0.02, 0), -8), ((0.2, -0.02, 0.0), 20), ((-0.06, 0.0, 0.11), 60))], turn=6)
    d('white', lambda q: [q.blob(V(a, b, zz), (0.03,) * 3, seg=7, rings=5) for a, b, zz in ((-0.19, -0.1, 0.12), (0.03, -0.08, 0.12), (0.17, -0.1, 0.12))])
    # and the pipe for the gas, along the back
    f = solid(V(-2.2, 0.55, 0.62), V(2.2, 0.85, 0.9), lambda q: q.cyl(V(0, 0.7, 0.76), 0.085, 4.4, axis=X, seg=16))
    p = part('gas_pipe', 'yellow', f)
    deco(p, 'iron', Shape().cyl(V(-1.3, 0.7, 0.76), 0.12, 0.09, axis=X, seg=16).cyl(V(1.2, 0.7, 0.76), 0.12, 0.09, axis=X, seg=16).box(V(-1.7, 0.6, 0.5), V(-1.6, 0.8, 0.7), 0.01).box(V(1.6, 0.6, 0.5), V(1.7, 0.8, 0.7), 0.01))
    for x, mc in ((-0.6, 0), (0.7, 0.2)):
        scr(p, V(x, 0.7, 0.9), Z, not mc, mc)


# ===================================================================== the house =====================================================================
def walls():
    z0 = FZ + 0.006
    P, F = {}, {}
    for nm, u0, u1, hole in (('a', LX + 0.006, -1.72 - 0.004, None), ('b', -1.72, 1.45, WIN), ('c', 1.454, GX1, None)):
        P[nm] = BACK.slab(B, 'wall', 'wall', u0, u1, -TH, 0, z0, WT, hole)
    for nm, u0, u1, hole in (('d', WY0, 0.4 - 0.004, None), ('e', 0.4, BY + TH, DOOR)):
        P[nm] = LEFT.slab(B, 'wall', 'wall', u0, u1, -TH, 0, z0, WT, hole)
    spans = {'a': (BACK, LX + 0.02, -1.73, None), 'b': (BACK, -1.715, 1.445, WIN), 'c': (BACK, 1.46, GX1 - 0.01, None), 'd': (LEFT, WY0 + 0.01, 0.39, None), 'e': (LEFT, 0.405, BY - 0.01, DOOR)}
    for nm, (w, u0, u1, hole) in spans.items():
        w.stripes(B, P[nm], 'wall_b', u0, u1, z0 + 0.16, WT - 0.1, 0.13, 0.26, hole)
        q = Shape()
        for a, b in ([(u0, hole[0] - 0.09), (hole[1] + 0.09, u1)] if hole is DOOR else [(u0, u1)]):
            w.box(q, a, b, -0.01, 0.028, FZ + 0.01, FZ + 0.16, 0.006)
        w.box(q, u0, u1, -0.01, 0.035, WT - 0.1, WT, 0.01)
        deco(P[nm], 'cream', q)
    # ----- bricks outside
    d0, d1 = OUT, -TH - 0.006
    for nm, w, u0, u1, hole in (('a', BACK, LX - TH, -1.5 - 0.004, None), ('b', BACK, -1.5, 1.7, WIN), ('c', BACK, 1.704, GX1, None), ('d', LEFT, WY0, 0.1 - 0.004, None), ('e', LEFT, 0.1, BY - OUT, DOOR)):
        F[nm] = p = w.slab(B, 'brick_wall', 'brick', u0, u1, d0, d1, z0, WT, hole)
        sk = (lambda u, z, u0=u0, h=hole: h[0] - 0.04 < u + u0 < h[1] + 0.04 and h[2] - 0.04 < z < h[3] + 0.04) if hole else None
        R.masonry(B, p, w.at(u0, OUT, 0), w.ex, u1 - u0, -w.n, z0, WT, 0.26, 0.1, ('brick_b', 'brick_c'), 'mortar', 0.35, sk, 0.01, ord(nm))
    for nm, u, z, mc in (('a', -2.9, 2.2, 0), ('a', -2.0, 3.8, 0), ('a', -2.9, 3.8, 0.2), ('b', -1.2, 3.8, 0), ('b', 1.35, 3.85, 0), ('b', 1.35, 2.2, 0.2), ('c', 3.28, 2.1, 0), ('c', 3.28, 3.7, 0.1), ('d', -1.4, 3.8, 0), ('d', -0.2, 3.8, 0.1), ('e', 2.3, 3.8, 0), ('e', 0.5, 2.4, 0.2)):
        w = BACK if nm in 'abc' else LEFT
        scr(F[nm], w.at(u, OUT, z), -w.n, not mc, mc)
    for nm, u, z in (('a', -2.4, 2.4), ('a', -2.7, 3.5), ('b', -1.2, 2.4), ('b', 1.2, 2.5), ('c', 2.0, 3.6), ('c', 3.0, 2.4), ('d', -1.3, 2.4), ('d', 0.12, 3.3), ('e', 0.62, 2.7), ('e', 2.1, 3.4)):
        w = BACK if nm in 'abc' else LEFT
        anchor(P[nm], w.at(u, -TH, z), -w.n, 0 if z < 2.6 else 0.15)
    # ----- a white ledge along the top
    z1 = WT + 0.006
    caps = {}
    for nm, a, b, c, d in (('a', LX + 0.085, 0.2 - 0.004, BY - 0.07, 2.71), ('b', 0.2, GX1 + 0.05, BY - 0.07, 2.71), ('c', LX - 0.42, LX + 0.081, WY0 - 0.06, 2.71)):
        caps[nm] = p = part('ledge', 'white', Fine().box(V(a, c, z1), V(b, d, z1 + 0.16), 0, step=0.4), bev=0.02)
        for t, mc in ((0.2 if nm == 'a' else 0.12, 0), (0.55 if nm == 'b' else 0.88, 0.1)):
            o = V(a + (b - a) * t, (c + d) / 2, z1 + 0.16) if nm != 'c' else V((a + b) / 2, c + (d - c) * t, z1 + 0.16)
            if nm != 'b' or t < 0.15:
                scr(p, o, Z, not mc, mc)
    for nm, x in (('b', -0.5), ('c', 2.4)):
        anchor(P[nm], V(x, BY + 0.095, WT), Z)
    for nm, y in (('d', -0.9), ('e', 1.4)):
        anchor(P[nm], V(LX - 0.09, y, WT), Z)
    # ----- the window, pushed up
    R.window(B, BACK, WIN, 2 * TH + 0.006, 'white', cols=2, rows=1, sash=0.8)
    R.casing(B, P['b'], BACK, WIN, 'white', 0, 0.08, 'white')
    R.casing(B, F['b'], BACK, WIN, 'white', OUT, 0.08, 'paving', side=-1)
    # ----- the front door, with a guest who had too much cake halfway through the cat flap
    R.casing(B, P['e'], LEFT, DOOR, 'white', 0)
    R.casing(B, F['e'], LEFT, DOOR, 'white', OUT, side=-1)
    a, b, c, d = DOOR
    f = Fine()
    LEFT.box(f, a + 0.01, b - 0.01, -0.25, -0.1, c + 0.004, d - 0.01, step=0.25)
    p = part('front_door', 'door', f, bev=0.012)
    q = Shape()
    for s0, s1 in ((-0.262, -0.245), (-0.105, -0.088)):
        for u0, u1, v0, v1 in ((a + 0.1, b - 0.1, c + 0.62, c + 0.95), (a + 0.1, a + 0.38, c + 1.05, d - 0.12), (b - 0.38, b - 0.1, c + 1.05, d - 0.12)):
            LEFT.box(q, u0, u1, s0, s1, v0, v1, 0.02)
    deco(p, 'door', q)
    q = Shape()
    for s in (-0.27, -0.08):
        q.blob(LEFT.at(a + 0.09, s, c + 0.88), (0.035,) * 3, seg=10, rings=7)
    LEFT.box(q, 1.25, 1.45, -0.268, -0.25, c + 0.76, c + 0.81, 0.004)
    deco(p, 'brass', q)
    R.words(B, p, 'cream', '7', LEFT.at(1.35, -0.264, c + 0.88), -X, 0.1)
    zc = c + 0.3
    q = Shape()
    for s in (-0.258, -0.093):
        K.torus(q, LEFT.at(1.35, s, zc), 0.2, 0.024, axis=X, seg=24, ring=6)
    deco(p, 'white', q)
    scr(p, LEFT.at(1.56, -0.088, c + 1.45), X)
    scr(p, LEFT.at(1.14, -0.262, c + 1.45), -X, True)
    # its behind, outside, and its front, inside
    for nm, s, turn, sd in (('piglet_behind', -0.257, -90, -1), ('piglet_front', -0.093, 90, 1)):
        o = LEFT.at(1.35, s, zc - 0.17)
        g = at_(o, turn)
        f = Fine()
        f.px.box(V(-0.17, -0.3, 0), V(0.17, 0, 0.34), 0, g)
        L, k = Shape(), []
        if sd < 0:
            K.blend(L, [(V(0, -0.05, 0.17), (0.16, 0.18, 0.16)), (V(-0.07, -0.16, 0.12), (0.08, 0.08, 0.09)), (V(0.07, -0.16, 0.12), (0.08, 0.08, 0.09))], 0.035)
            L.tube([V(-0.08, -0.18, 0.08), V(-0.1, -0.3, 0.02)], [0.05, 0.04], seg=8).tube([V(0.08, -0.18, 0.08), V(0.11, -0.3, 0.06)], [0.05, 0.04], seg=8)
            L.tube([V(0, -0.23, 0.22), V(0.03, -0.27, 0.25), V(0, -0.29, 0.28), V(-0.03, -0.27, 0.27), V(0, -0.27, 0.23)], [0.012] * 5, seg=5)
        else:
            K.blend(L, [(V(0, -0.03, 0.16), (0.15, 0.14, 0.15)), (V(0, -0.17, 0.21), (0.11, 0.1, 0.105))], 0.035)
            L.cyl(V(0, -0.28, 0.2), 0.05, 0.06, axis=Y, seg=14)
            for e in (-1, 1):
                L.tube([V(e * 0.12, -0.06, 0.12), V(e * 0.17, -0.2, 0.05)], [0.04, 0.034], seg=7).prism([V(e * 0.05, -0.14, 0.3), V(e * 0.12, -0.13, 0.27), V(e * 0.12, -0.18, 0.36)], Y * 0.02)
        place(L, g)
        f.look(lambda q: q.bm.from_mesh(_mesh(L)))
        r = part(nm, 'piglet', f)
        if sd > 0:
            deco(r, 'black', place(Shape().blob(V(-0.045, -0.255, 0.25), (0.013,) * 3, seg=6, rings=4).blob(V(0.045, -0.255, 0.25), (0.013,) * 3, seg=6, rings=4).blob(V(-0.016, -0.311, 0.2), (0.008, 0.004, 0.012), seg=5, rings=4).blob(V(0.016, -0.311, 0.2), (0.008, 0.004, 0.012), seg=5, rings=4), g))
            scr(r, g @ V(0, -0.25, 0.34), Z, True)
        else:
            deco(r, 'dark', place(Shape().blob(V(-0.1, -0.31, 0.02), (0.04, 0.03, 0.038), seg=8, rings=5).blob(V(0.11, -0.31, 0.06), (0.04, 0.03, 0.038), seg=8, rings=5), g))
            scr(r, g @ V(0, -0.3, 0.17), -X, True)
        if sd < 0:
            anchor(p, LEFT.at(1.35, -0.25, zc), -X)
    # ----- coloured spots from the mirror ball, over the walls and the floor
    q = {m: Shape() for m in ('light_a', 'light_b', 'light_c')}
    r = random.Random(12)
    for nm, (w, u0, u1, hole) in spans.items():
        q = {m: Shape() for m in ('light_a', 'light_b', 'light_c')}
        for _ in range(round((u1 - u0) * 3.2)):
            u, z = r.uniform(u0 + 0.1, u1 - 0.1), r.uniform(FZ + 1.0, WT - 0.2)
            if hole and hole[0] - 0.2 < u < hole[1] + 0.2 and hole[2] - 0.2 < z < hole[3] + 0.2:
                continue
            a, b = r.uniform(0.035, 0.06), r.uniform(0.03, 0.05)
            R.quad(q[r.choice(list(q))], [w.at(u + a * math.cos(k * PI / 6), 0.004, z + b * math.sin(k * PI / 6)) for k in range(12)], w.n)
        R.paint(B, P[nm], q)
    for t in FLOOR.values():
        x0, x1, y0, y1 = next(k for k, v in FLOOR.items() if v is t)
        q = {m: Shape() for m in ('light_a', 'light_b', 'light_c')}
        for _ in range(9):
            u, v = r.uniform(max(x0, LX) + 0.15, x1 - 0.15), r.uniform(y0 + 0.15, min(y1, BY) - 0.15)
            R.quad(q[r.choice(list(q))], [V(u + 0.07 * math.cos(k * PI / 6), v + 0.05 * math.sin(k * PI / 6), FZ + 0.0045) for k in range(12)], Z)
        R.paint(B, t, q)
    return P, F, caps


def hearth():
    """The fireplace, its chimney, and the stork who lives on it."""
    x0, x1, y0, y1 = 1.72, 3.28, 1.86, BY - 0.007
    host = R.host_at(FLOOR, 2.5, 2.0)
    f = Fine()
    for a, b, c, d in ((x0, x0 + 0.34, ZF, ZF + 0.86), (x1 - 0.34, x1, ZF, ZF + 0.86), (x0 - 0.0, x1, ZF + 0.8615, ZF + 1.1)):
        f.box(V(a, y0, c), V(b, y1, d), 0, step=0.2)
    p = fp = part('fireplace', 'white', f, bev=0.02)
    deco(p, 'dark', Shape().box(V(x0 + 0.33, y1 - 0.05, ZF), V(x1 - 0.33, y1 - 0.002, ZF + 0.87)))
    q = Shape()
    for a in (x0 + 0.17, x1 - 0.17):
        q.box(V(a - 0.11, y0 - 0.02, ZF + 0.14), V(a + 0.11, y0 + 0.01, ZF + 0.8), 0.012).box(V(a - 0.19, y0 - 0.04, ZF), V(a + 0.19, y0 + 0.01, ZF + 0.12), 0.012)
    q.box(V(x0 + 0.4, y0 - 0.02, ZF + 0.9), V(x1 - 0.4, y0 + 0.01, ZF + 1.05), 0.012)
    deco(p, 'white', q)
    scr(p, V(x0 + 0.17, y0 - 0.02, ZF + 0.5), -Y, True)
    scr(p, V(x1 - 0.17, y0 - 0.02, ZF + 0.5), -Y, min_cx=0.1)
    anchor(host, V(x0 + 0.17, 2.08, FZ), Z)
    anchor(host, V(x1 - 0.17, 2.08, FZ), Z, 0.1)
    # the fire
    p, d = on(None, 'fire', 'iron', V(2.5, 2.04, ZF), (0.36, 0.19), 0.3, lambda q: [q.box(V(-0.34, b - 0.012, 0.1), V(0.34, b + 0.012, 0.125)) for b in (-0.12, 0.0, 0.12)] + [q.box(V(a, -0.14, 0), V(a + 0.025, 0.14, 0.13)) for a in (-0.3, 0.275)], at=(0, -0.19, 0.17), n=(0, -1, 0))
    d('bark', lambda q: q.cyl(V(-0.05, -0.07, 0.17), 0.055, 0.56, axis=V(1, 0.1, 0), seg=10).cyl(V(0.04, 0.07, 0.17), 0.055, 0.54, axis=V(1, -0.15, 0), seg=10).cyl(V(0, 0, 0.26), 0.05, 0.46, axis=V(1, 0.3, 0.05), seg=10))

    def flames(q, k=1.0):
        for a, b, r, h in ((-0.17, 0.0, 0.07, 0.24), (0.0, 0.03, 0.09, 0.36), (0.16, 0.0, 0.07, 0.27), (-0.08, -0.03, 0.05, 0.2), (0.09, -0.04, 0.05, 0.22)):
            q.lathe([(0.0, 0.2), (r * k, 0.2 + h * 0.22), (r * 0.62 * k, 0.2 + h * 0.6 * k), (0.004, 0.2 + h * k)], V(a, b, 0.0), seg=9)
    d('fire', flames)
    d('fire_b', lambda q: into(q, lambda s: flames(s, 0.7), Matrix.Translation((0, -0.05, 0.0))))
    # the shelf over it, with what's on it
    zs = ZF + 1.107
    f = bx(x0 - 0.1, x1 + 0.08, y0 - 0.12, y1, zs, zs + 0.15, 0.25)
    m = part('mantelpiece', 'oak', f, bev=0.02)
    anchor(fp, V(2.2, 2.05, ZF + 1.1), Z)
    anchor(fp, V(2.9, 2.05, ZF + 1.1), Z, 0.1)
    zt = zs + 0.157
    c = V(1.86, 1.885, zt)
    p, d = on(m, 'clock', 'oak_b', c, (0.17, 0.165), 0.36, lambda q: q.box(V(-0.15, -0.09, 0), V(0.15, 0.09, 0.05), 0.01).box(V(-0.11, -0.075, 0.04), V(0.11, 0.075, 0.3), 0.03).blob(V(0, 0, 0.3), (0.11, 0.075, 0.06), seg=14, rings=6))
    d('white', lambda q: q.cyl(V(0, -0.078, 0.2), 0.08, 0.012, axis=Y, seg=20))
    d('black', lambda q: q.box(V(-0.006, -0.09, 0.2), V(0.006, -0.085, 0.26)).box(V(0, -0.09, 0.194), V(0.045, -0.085, 0.206)))
    p, d = on(m, 'cup', 'brass', V(2.4, 1.885, zt), (0.17, 0.165), 0.34, lambda q: q.lathe([(0.08, 0.05), (0.03, 0.08), (0.025, 0.14), (0.09, 0.2), (0.11, 0.33), (0.1, 0.33), (0.0, 0.2)], seg=18) and [K.torus(q, V(s * 0.12, 0, 0.25), 0.045, 0.01, axis=Y, seg=14, ring=5) for s in (-1, 1)])
    d('black', lambda q: q.box(V(-0.1, -0.1, 0), V(0.1, 0.1, 0.055), 0.01))
    R.sign(d, B, p, at_(V(2.4, 1.885, zt)), 'BRAAFSTE HOND', 'brass', o=(0, -0.112, 0.028), w=0.19, h=0.04, size=0.017)
    p, d = on(m, 'postcard', 'white', V(3.0, 1.885, zt), (0.2, 0.165), 0.32, lambda q: q.box(V(-0.19, -0.02, 0.02), V(0.19, 0.0, 0.29), 0.004, Matrix.Rotation(-0.18, 4, 'X')).box(V(-0.06, 0.04, 0), V(0.06, 0.12, 0.2), 0.004), turn=8, mc=0.05)
    g = at_(V(3.0, 1.885, zt), 8) @ Matrix.Rotation(-0.18, 4, 'X')
    decal(deco(p, 'tv_sky', place(Shape().box(V(-0.17, -0.0235, 0.14), V(0.17, -0.02, 0.275)), g)))
    decal(deco(p, 'tv_sand', place(Shape().box(V(-0.17, -0.0235, 0.035), V(0.17, -0.02, 0.139)), g)))
    decal(deco(p, 'red', K.letters(Shape(), 'GROETEN', g @ facing(V(0, -0.024, 0.2), -Y), 0.05, 0.004, 0.003)))
    # the chimney breast, with the family portrait: somebody drew moustaches on it
    f = bx(x0 + 0.12, x1 - 0.12, 2.06, y1, zt, WT - 0.105, 0.3)
    c = part('chimney_breast', 'wall_b', f)
    zp, yp = 3.74, 1.905
    f = solid(V(2.02, yp, zp - 0.3), V(2.98, 2.053, zp + 0.3), lambda q: q.box(V(2.02, yp + 0.01, zp - 0.3), V(2.98, 2.053, zp + 0.3), 0.02))
    p = part('family_portrait', 'brass', f)
    q = Shape().box(V(2.09, yp + 0.004, zp - 0.23), V(2.91, yp + 0.014, zp + 0.23))
    decal(deco(p, 'cream', q))
    fa = {m: Shape() for m in ('tv_a', 'blue', 'red', 'green', 'dark', 'orange', 'black')}
    for a, h, m, hr in ((-0.24, 0.1, 'blue', 'dark'), (0.0, 0.07, 'red', 'orange'), (0.23, -0.03, 'green', 'orange')):
        o = V(2.5 + a, yp + 0.004, zp + h - 0.05)
        fa[m].prism([o + V(-0.12, 0, -0.17 - h * 1 + 0.03), o + V(0.12, 0, -0.17 - h + 0.03), o + V(0.07, 0, -0.06), o + V(-0.07, 0, -0.06)], -Y * 0.008)
        fa[hr].cyl(o + V(0, -0.004, 0.025), 0.082, 0.008, axis=Y, seg=18)
        fa['tv_a'].cyl(o + V(0, -0.006, 0.0), 0.07, 0.014, axis=Y, seg=18)
        fa['black'].blob(o + V(-0.024, -0.014, 0.015), (0.008, 0.003, 0.01), seg=6, rings=4).blob(o + V(0.024, -0.014, 0.015), (0.008, 0.003, 0.01), seg=6, rings=4)
        for s in (-1, 1):
            fa['black'].tube([o + V(0, -0.016, -0.02), o + V(s * 0.035, -0.016, -0.026), o + V(s * 0.062, -0.016, 0.0)], [0.009, 0.008, 0.002], seg=5)
    for m, s in fa.items():
        decal(deco(p, m, s))
    scr(p, V(2.21, yp, zp - 0.13), -Y, True)
    anchor(c, V(2.78, 2.06, zp - 0.06), -Y)
    return m


def chimney(F, caps):
    # outside: the chimney's back, up to a shoulder
    x0, x1, y0 = 1.95, 3.05, BY - OUT + GAP
    f = bx(x0 - 0.1, x1 + 0.0, y0, y0 + 0.3, ZL, 3.3, 0.3)
    f.prism([V(x0 - 0.1, y0 + 0.001, 3.301), V(x1, y0 + 0.001, 3.301), V(x1 - 0.12, y0 + 0.001, 4.1), V(x0 + 0.05, y0 + 0.001, 4.1)], Y * 0.22)
    p = part('chimney_back', 'brick_b', f)
    R.masonry(B, p, V(x0 - 0.1, y0 + 0.3, 0), X, x1 - x0 + 0.1, Y, ZL, 3.3, 0.24, 0.1, ('brick', 'brick_c'), 'mortar', 0.4, None, 0.01, 5)
    R.masonry(B, p, V(x0 + 0.04, y0 + 0.221, 0), X, x1 - x0 - 0.15, Y, 3.36, 4.08, 0.24, 0.1, ('brick', 'brick_c'), 'mortar', 0.4, None, 0.01, 6)
    scr(p, V(2.45, y0 + 0.3, 2.0), Y, True)
    scr(p, V(2.45, y0 + 0.3, 3.05), Y, min_cx=0.1)
    anchor(F['c'], V(2.45, BY - OUT, 2.5), Y)
    # on top: the stack, a slab, pots, and a stork with earmuffs
    zc = WT + 0.166 + GAP
    p = part('chimney_stack', 'brick', bx(x0, x1, 2.02, 2.7, zc, zc + 0.75, 0.25))
    for o, ex, n, ln, s in ((V(x0, 2.02, 0), X, -Y, x1 - x0, 1), (V(x0, 2.7, 0), X, Y, x1 - x0, 2), (V(x0, 2.02, 0), Y, -X, 0.68, 3), (V(x1, 2.02, 0), Y, X, 0.68, 4)):
        R.masonry(B, p, o, ex, ln, n, zc, zc + 0.75, 0.24, 0.1, ('brick_b', 'brick_c'), 'mortar', 0.35, None, 0.01, s)
    scr(p, V(x0 + 0.3, 2.02, zc + 0.4), -Y, True)
    scr(p, V(x1 - 0.3, 2.7, zc + 0.4), Y, min_cx=0.1)
    anchor(caps['b'], V(2.25, 2.4, WT + 0.166), Z)
    anchor(caps['b'], V(2.85, 2.4, WT + 0.166), Z, 0.1)
    zs = zc + 0.757
    s = part('chimney_slab', 'paving', bx(x0 - 0.08, x1 + 0.08, 1.95, 2.77, zs, zs + 0.15, 0.3), bev=0.02)
    anchor(p, V(2.5, 2.36, zc + 0.75), Z)
    c = V(2.18, 2.36, zs + 0.157)
    p, d = on(s, 'chimney_pot', 'terra', c, (0.17, 0.17), 0.36, lambda q: q.lathe([(0.15, 0), (0.13, 0.04), (0.11, 0.26), (0.14, 0.29), (0.14, 0.35), (0.1, 0.35), (0.1, 0.3), (0, 0.3)], seg=20))
    c = V(2.75, 2.36, zs + 0.157)

    def nest(q):
        r = random.Random(4)
        for k in range(80):
            a, z = r.uniform(0, 6.28), r.uniform(0.02, 0.17)
            e = V(-math.sin(a), math.cos(a), r.uniform(-0.25, 0.25))
            q.cyl(V(math.cos(a), math.sin(a), 0) * (0.2 + z * 0.35 + r.uniform(-0.03, 0.02)) + Z * z, 0.01, r.uniform(0.2, 0.34), axis=e, seg=4, smooth=False)
        q.lathe([(0.17, 0), (0.24, 0.15), (0.19, 0.15), (0.0, 0.11)], seg=16)
    n, d = on(s, 'nest', 'bark', c, (0.26, 0.26), 0.17, nest, at=False)
    p, d = on(n, 'stork', 'white', c + Z * 0.177, (0.17, 0.17), 0.88, lambda q: K.blend(q, [(V(0, 0.03, 0.42), (0.1, 0.17, 0.1)), (V(0, -0.1, 0.52), (0.055, 0.06, 0.07)), (V(0, -0.13, 0.64), (0.036, 0.038, 0.09)), (V(0, -0.14, 0.77), (0.062, 0.068, 0.058))], 0.035), turn=-28, at=(0, 0.06, 0.53), n=(0, 0.25, 1))
    d('black', lambda q: q.blob(V(0, 0.2, 0.42), (0.075, 0.13, 0.045), seg=12, rings=7).blob(V(0.045, -0.185, 0.79), (0.01,) * 3, seg=6, rings=4).blob(V(-0.045, -0.185, 0.79), (0.01,) * 3, seg=6, rings=4))
    d('red', lambda q: q.cyl(V(0, -0.31, 0.75), 0.026, 0.24, axis=V(0, -1, -0.12), r2=0.004, seg=8).tube([V(-0.04, 0.02, 0.0), V(-0.04, 0.05, 0.18), V(-0.04, 0.02, 0.36)], [0.012] * 3, seg=6).tube([V(0.04, 0.02, 0.34), V(0.045, 0.1, 0.2), V(0.045, -0.02, 0.14)], [0.012] * 3, seg=6))
    d('rug_b', lambda q: [q.blob(V(e * 0.066, -0.13, 0.775), (0.024, 0.04, 0.042), seg=9, rings=6) for e in (-1, 1)] and K.torus(q, V(0, -0.13, 0.775), 0.068, 0.01, axis=Y, seg=14, ring=5, a0=0, a1=180))


# ===================================================================== the garden and the queue =====================================================================
def garden(F):
    yo = BY - OUT
    # ----- the raccoon and his pizzas, half through the window, on a ladder of crates
    zc = WIN[2]
    f = solid(V(-0.32, BY - 0.38, zc + 0.012), V(0.32, BY + 0.34, zc + 0.46), lambda q: None)
    f.px.bm.verts.ensure_lookup_table()
    body, bits, H = R.critter('raccoon', ((-0.13, -0.17, 0.27), (0.13, -0.17, 0.27)), False)
    g = Matrix.Translation(V(0, BY + 0.2, zc - 0.05)) @ Matrix.Scale(1.05, 4)
    f.look(lambda q: into(q, body, g))
    p = part('pizza_courier', 'raccoon', f)
    dk = lambda m, fn, paint=False: deco(p, m, into(Shape(), fn, g))  # noqa: E731
    bits(dk)
    dk('red', lambda q: into(q, lambda s: s.blob(V(0, 0.01, 0.045), (0.112, 0.105, 0.075), seg=14, rings=7).box(V(-0.09, -0.19, 0.035), V(0.09, -0.08, 0.05), 0.01), H))
    q, q2 = Shape(), Shape()
    for k in range(3):
        fr = at_(V(0.01 * k, BY - 0.17, zc + 0.16 + 0.085 * k), 4 * k - 4)
        q.box(V(-0.22, -0.2, 0), V(0.22, 0.2, 0.078), 0.006, fr)
        decal(deco(p, 'red', K.letters(Shape(), 'PIZZA', fr @ facing(V(0, -0.201, 0.038), -Y), 0.05, 0.004, 0.003)))
    deco(p, 'white', q)
    q2.bm.free()
    scr(p, V(0.02, BY - 0.17, zc + 0.46), Z)
    scr(p, V(0, BY - 0.38, zc + 0.24), -Y, True)
    # crates to stand on
    host = R.host_at(YARD, 0, 3.0)
    under = host
    z = ZL
    for k, (w, t) in enumerate(((0.36, 4), (0.3, -8))):
        def crate(q, w=w):
            for i in range(4):
                for s in (-1, 1):
                    q.box(V(-w, s * 0.22 - 0.012, 0.03 + i * 0.105), V(w, s * 0.22 + 0.012, 0.11 + i * 0.105), 0.004)
                    q.box(V(s * w - 0.012, -0.21, 0.03 + i * 0.105), V(s * w + 0.012, 0.21, 0.11 + i * 0.105), 0.004)
            for s in (-1, 1):
                for e in (-1, 1):
                    q.box(V(s * (w - 0.03) - 0.02, e * 0.19 - 0.02, 0), V(s * (w - 0.03) + 0.02, e * 0.19 + 0.02, 0.49))
            q.box(V(-w, -0.22, 0.46), V(w, 0.22, 0.49), 0.004)
        p, d = on(under, 'crate', 'oak' if k % 2 else 'card', V(0, 2.95, z), (w, 0.24), 0.49, crate, t, at=((0.27, -0.25)[k], 0.24, 0.27), n=(0, 1, 0))
        under = p
        z += 0.49 + GAP
    # ----- his scooter
    c = V(-1.5, 3.2, ZL)
    p, d = stand('pizza_scooter', 'red', c.x, c.y, (0.3, 0.17), 0.62, lambda q: q.box(V(-0.12, -0.08, 0.1), V(0.2, 0.08, 0.15), 0.02).blob(V(0.2, 0, 0.24), (0.17, 0.1, 0.13), seg=14, rings=8).box(V(-0.17, -0.1, 0.12), V(-0.13, 0.1, 0.5), 0.02).blob(V(-0.27, 0, 0.19), (0.1, 0.06, 0.07), seg=12, rings=7).box(V(0.12, -0.17, 0.4), V(0.42, 0.17, 0.62), 0.02), turn=180, reg=YARD, at=(0.27, 0, 0.62))
    d('black', lambda q: [K.torus(q, V(a, 0, 0.1), 0.075, 0.03, axis=Y, seg=18, ring=7) for a in (-0.29, 0.27)] and q.blob(V(0.08, 0, 0.36), (0.15, 0.08, 0.04), seg=12, rings=6).tube([V(-0.19, -0.16, 0.6), V(-0.17, 0, 0.58), V(-0.19, 0.16, 0.6)], [0.016] * 3, seg=6))
    d('steel', lambda q: [q.cyl(V(a, 0, 0.1), 0.045, 0.05, axis=Y, seg=12) for a in (-0.29, 0.27)] and q.tube([V(-0.29, 0, 0.12), V(-0.16, 0, 0.58)], [0.018, 0.016], seg=7))
    d('lamp', lambda q: q.cyl(V(-0.21, 0, 0.5), 0.045, 0.03, axis=X, seg=14))
    decal(deco(p, 'white', K.letters(Shape(), 'SNELLE', at_(c, 180) @ facing(V(0.27, -0.171, 0.54), -Y), 0.055, 0.005, 0.003)))
    decal(deco(p, 'white', K.letters(Shape(), 'WASBEER', at_(c, 180) @ facing(V(0.27, -0.171, 0.46), -Y), 0.045, 0.005, 0.003)))
    # ----- the owl would like some quiet
    p, d = stand('fence_post', 'oak_b', 1.45, 3.35, (0.17, 0.17), 0.7, lambda q: q.box(V(-0.06, -0.06, 0), V(0.06, 0.06, 0.7), 0.012).box(V(-0.32, -0.02, 0.18), V(0.32, 0.02, 0.27), 0.006).box(V(-0.32, -0.02, 0.42), V(0.32, 0.02, 0.51), 0.006), reg=YARD, at=False, turn=180)
    o = V(1.45, 3.35, ZL + 0.7 + GAP)
    p, d = on(p, 'owl', 'spine', o, (0.17, 0.165), 0.46, lambda q: K.blend(q, [(V(0, 0.01, 0.17), (0.12, 0.11, 0.17)), (V(0, 0, 0.33), (0.115, 0.1, 0.095))], 0.035).cyl(V(-0.08, 0, 0.42), 0.025, 0.07, axis=V(-0.3, 0, 1), r2=0.003, seg=6).cyl(V(0.08, 0, 0.42), 0.025, 0.07, axis=V(0.3, 0, 1), r2=0.003, seg=6), turn=168)
    d('pale', lambda q: [q.cyl(V(s * 0.05, -0.088, 0.345), 0.05, 0.02, axis=V(s * 0.25, -1, 0.05), seg=16) for s in (-1, 1)] and q.blob(V(0, -0.06, 0.16), (0.08, 0.06, 0.11), seg=10, rings=7))
    d('black', lambda q: [q.cyl(V(s * 0.052, -0.099, 0.345), 0.024, 0.01, axis=V(s * 0.25, -1, 0.05), seg=12) for s in (-1, 1)])
    d('beak', lambda q: q.cyl(V(0, -0.115, 0.315), 0.014, 0.045, axis=V(0, -0.5, -1), r2=0.002, seg=6))
    R.sign(d, B, p, at_(o, 168), 'STILTE', o=(0.0, -0.18, 0.1), w=0.34, h=0.13, size=0.075)
    # ----- what the party leaves behind: a bin for glass
    c = V(3.05, 3.3, ZL)
    p, d = stand('bottle_bin', 'green', c.x, c.y, (0.21, 0.21), 0.66, lambda q: q.box(V(-0.2, -0.2, 0.05), V(0.2, 0.2, 0.52), 0.04).blob(V(0, 0, 0.52), (0.2, 0.2, 0.13), seg=18, rings=8), turn=180, reg=YARD, at=(0, 0, 0.65))
    d('black', lambda q: [q.cyl(V(s * 0.1, -0.2, 0.42), 0.055, 0.02, axis=Y, seg=14) for s in (-1, 1)])
    decal(deco(p, 'white', K.letters(Shape(), 'GLAS', at_(c, 180) @ facing(V(0, -0.201, 0.24), -Y), 0.1, 0.006, 0.004)))
    d('lemonade', lambda q: [q.lathe([(0.035, 0), (0.035, 0.12), (0.013, 0.17), (0.013, 0.22), (0, 0.22)], V(a, b, 0), seg=10) for a, b in ((-0.3, -0.1), (-0.27, 0.08))])
    # ----- a drainpipe, roses, a lamp
    f = Fine()
    f.px.box(V(3.12, yo + GAP, FZ + 0.1), V(3.46, yo + 0.17, WT - 0.06), 0)
    f.look(lambda q: q.cyl(V(3.29, yo + 0.09, (FZ + WT) / 2), 0.05, WT - FZ - 0.16, seg=14).box(V(3.14, yo + 0.01, WT - 0.32), V(3.44, yo + 0.17, WT - 0.06), 0.02))
    p = part('drainpipe', 'slate', f, 0.1)
    deco(p, 'iron', Shape().box(V(3.2, yo + GAP, 3.4), V(3.38, yo + 0.17, 3.58), 0.01).box(V(3.2, yo + GAP, 2.0), V(3.38, yo + 0.155, 2.05), 0.004))
    scr(p, V(3.29, yo + 0.17, 2.75), Y, True, 0.1)
    anchor(F['c'], V(3.29, yo, 2.95), Y, 0.1)
    K.climber(B, F['a'], lambda u, v: (V(u, yo, v), Y), ((-3.0, FZ, 3.9, 0.8), (-2.4, FZ, 3.2, 0.7), (-2.7, FZ, 3.0, 0.6)), ('leaf', 'leaf_b'), ('bloom',), 'bark', 110, 0.1, RND, 0.036, 0.13)
    # gnome with sunglasses
    p, d = stand('gnome', 'blue', -2.75, 3.3, (0.17, 0.165), 0.56, lambda q: K.blend(q, [(V(0, 0, 0.13), (0.11, 0.1, 0.14))], 0.035), turn=186, reg=YARD, at=(0, 0, 0.56))
    d('tv_a', lambda q: q.blob(V(0, -0.02, 0.29), (0.075, 0.07, 0.07), seg=12, rings=8).blob(V(0, -0.095, 0.28), (0.02,) * 3, seg=7, rings=5))
    d('white', lambda q: q.blob(V(0, -0.06, 0.21), (0.075, 0.05, 0.09), seg=12, rings=7))
    d('red', lambda q: q.cyl(V(0, 0, 0.44), 0.09, 0.24, r2=0.012, seg=16))
    d('black', lambda q: [q.box(V(s * 0.034 - 0.028, -0.098, 0.292), V(s * 0.034 + 0.028, -0.082, 0.325), 0.005) for s in (-1, 1)])
    pet('neighbour', 'rabbit', -3.55, 3.2, 200, 0.95, YARD, m='greycat', arms=((-0.1, -0.04, 0.47), (0.1, -0.04, 0.47)), eyes='shut', mc=0.1)


def duckling(d):
    K.duck(d, 1.0)


def queue(F):
    """Everybody who has heard about it. The door policy is strict but fair."""
    x = -3.93
    p, d = pet('bouncer', 'dog', x + 0.08, 2.15, -62, 1.28, YARD, m='dog_b', arms=((-0.05, -0.13, 0.25), (0.05, -0.13, 0.25)), eyes='shades', belly='black')
    d('white', lambda q: q.prism([V(-0.04, -0.095, 0.36), V(0.04, -0.095, 0.36), V(0, -0.118, 0.2)], Y * 0.02))
    d('red', lambda q: q.prism([V(-0.012, -0.112, 0.35), V(0.012, -0.112, 0.35), V(0.016, -0.13, 0.22), V(-0.016, -0.13, 0.22)], Y * 0.012))
    # a doormat and a rope
    p, d = stand('rope_barrier', 'brass', -3.88, 0.64, (0.3, 0.17), 0.52, lambda q: [q.cyl(V(s * 0.28, 0, 0.26), 0.018, 0.5, seg=9).cyl(V(s * 0.28, 0, 0.015), 0.08, 0.03, seg=16).blob(V(s * 0.28, 0, 0.53), (0.035,) * 3, seg=9, rings=6) for s in (-1, 1)], reg=YARD, at=(0, 0, 0.42), turn=0)
    d('red', lambda q: q.tube(*K.flowing([V(-0.28, 0, 0.48), V(-0.12, 0, 0.36), V(0.12, 0, 0.36), V(0.28, 0, 0.48)], 0.022, 4), seg=7).cyl(V(0, 0, 0.38), 0.13, 0.06, seg=16, bev=0.015))
    host = R.host_at(YARD, -3.8, 1.35)
    decal(deco(host, 'soil_c', Shape().box(V(-3.98, 1.0, 1.581), V(-3.5, 1.7, 1.6), 0.004)))
    decal(deco(host, 'black', K.letters(Shape(), 'POTEN VEGEN', K.frame(V(-3.75, 1.35, 1.6), -Y, X, Z), 0.075, 0.004, 0.003)))
    # the guests
    c = V(x, 0.0, ZL)
    p, d = stand('duck_with_present', 'red', c.x, c.y, (0.2, 0.24), 0.62, lambda q: q.box(V(-0.11, -0.36, 0.13), V(0.11, -0.16, 0.31), 0.008), turn=174, reg=YARD, at=(0, 0.02, 0.5), more=())
    K.duck(d, 1.25)
    d('white', lambda q: q.box(V(-0.115, -0.275, 0.127), V(0.115, -0.245, 0.314)).box(V(-0.015, -0.365, 0.127), V(0.015, -0.155, 0.314)) and [K.torus(q, V(s * 0.035, -0.26, 0.335), 0.03, 0.009, axis=V(0, 1, 0), seg=12, ring=5) for s in (-1, 1)])
    p, d = pet('hedgehog_with_flowers', 'hedgehog', x + 0.05, -0.62, 186, 0.98, YARD, arms=((-0.1, -0.13, 0.27), (0.06, -0.15, 0.3)))
    d('leaf', lambda q: [q.tube([V(0.02, -0.16, 0.24), V(0.02 + a, -0.18, 0.42)], [0.006, 0.006], seg=4) for a in (-0.05, 0, 0.05)])
    d('bloom', lambda q: [q.blob(V(0.02 + a, -0.185, 0.43 + b), (0.032, 0.032, 0.03), seg=8, rings=5) for a, b in ((-0.055, 0), (0, 0.03), (0.055, 0))])
    p, d = pet('frog_with_guitar', 'frog', x - 0.05, -1.2, 170, 0.95, YARD, eyes=None, arms=((-0.14, -0.13, 0.24), (0.17, -0.12, 0.34)), belly='pale')
    d('oak', lambda q: q.cyl(V(-0.05, -0.15, 0.2), 0.1, 0.05, axis=Y, seg=20).cyl(V(0.05, -0.15, 0.26), 0.075, 0.05, axis=Y, seg=18))
    d('oak_b', lambda q: q.box(V(0.08, -0.018, -0.02), V(0.38, 0.012, 0.018), 0.004, Matrix.Translation(V(0, -0.15, 0.23)) @ Matrix.Rotation(-0.5, 4, 'Y')).cyl(V(0.0, -0.178, 0.232), 0.028, 0.006, axis=Y, seg=12))
    p, d = pet('mole_with_complaint', 'mole', x + 0.06, -1.88, 184, 0.98, YARD, arms=((-0.09, -0.16, 0.27), (0.09, -0.16, 0.27)), eyes=None, belly='blue')
    d('white', lambda q: q.box(V(-0.1, -0.19, 0.2), V(0.1, -0.183, 0.35)))
    g = at_(V(x + 0.06, -1.88, ZL), 184, 0.98)
    decal(deco(p, 'red', K.letters(Shape(), 'KLACHT', g @ facing(V(0, -0.191, 0.31), -Y), 0.034, 0.004, 0.002)))
    d('black', lambda q: [q.box(V(-0.08, -0.193, z), V(0.08, -0.19, z + 0.006)) for z in (0.22, 0.24, 0.26, 0.28)])
    p, d = pet('late_mice', 'mouse', x, -2.55, 178, 0.92, YARD, arms=((-0.14, -0.1, 0.24), (0.1, -0.08, 0.42)))
    d('blue', lambda q: q.cyl(V(0.11, -0.09, 0.44), 0.03, 0.11, r2=0.05, seg=10))
    # who's coming: on the wall, the letter box and a lamp
    o = LEFT.at(-0.62, OUT - GAP, 2.85)
    f = Fine()
    f.px.box(o + V(-0.16, -0.2, -0.17), o + V(0, 0.2, 0.17), 0)
    f.look(lambda q: q.box(o + V(-0.14, -0.18, -0.16), o + V(0, 0.18, 0.12), 0.02).cyl(o + V(-0.07, 0, 0.12), 0.07, 0.36, axis=Y, seg=14))
    p = part('letterbox', 'green', f)
    deco(p, 'white', Shape().box(o + V(-0.2, -0.12, 0.06), o + V(-0.12, 0.1, 0.075)).box(o + V(-0.22, -0.1, 0.082), o + V(-0.12, 0.13, 0.095)).box(o + V(-0.19, -0.13, 0.1), o + V(-0.12, 0.08, 0.112)))
    deco(p, 'white', Shape().box(o + V(-0.03, -0.15, -0.4), o + V(-0.01, 0.15, -0.2), 0.004))
    R.words(B, p, 'red', 'VOL', o + V(-0.031, 0, -0.3), -X, 0.09)
    scr(p, o + V(-0.16, 0, 0), -X, True)
    anchor(F['d'], o + X * GAP, -X)
    o = LEFT.at(2.15, OUT - GAP, 3.25)
    f = Fine()
    f.px.box(o + V(-0.16, -0.17, -0.17), o + V(0, 0.17, 0.17), 0)
    f.look(lambda q: K.turned(q, [(0.0, 0.0), (0.12, 0.0), (0.1, 0.05), (0.03, 0.08), (0.0, 0.08)], o, axis=-X, seg=18).box(o + V(-0.15, -0.13, -0.13), o + V(0, 0.13, 0.13), 0.03).tube([o + V(-0.06, 0, -0.1), o + V(-0.14, 0, -0.2), o + V(-0.15, 0, -0.26)], [0.018] * 3, seg=7).lathe([(0.13, 0), (0.11, 0.05), (0.03, 0.12), (0.0, 0.12)], o + V(-0.15, 0, -0.38), seg=16))
    p = part('porch_lamp', 'iron', f, 0.1)
    deco(p, 'lamp', Shape().blob(o + V(-0.15, 0, -0.4), (0.06, 0.06, 0.065), seg=12, rings=8))
    scr(p, o + V(-0.16, 0, 0), -X, True, 0.1)
    anchor(F['e'], o + X * GAP, -X, 0.1)


# ===================================================================== the room =====================================================================
def sofa():
    x0, x1, y0, y1 = -1.35, 1.2, 1.28, 2.24
    w = (x1 - x0) / 3
    f = Fine()
    f.box(V(x0, y0, ZF + 0.05), V(x1, y1, ZF + 0.15), 0, step=0.3, solid=False)
    f.px.box(V(x0, y0, ZF), V(x1, y1, ZF + 0.15), 0)
    f.box(V(x0, y0, ZF + 0.149), V(x1, y0 + 0.09, ZF + 0.36), 0, step=0.3)
    f.box(V(x0, y1 - 0.2, ZF + 0.149), V(x1, y1, ZF + 0.36), 0, step=0.3)
    b = part('sofa', 'sofa_b', f, bev=0.02)
    q = Shape()
    for a in (x0 + 0.1, (x0 + x1) / 2, x1 - 0.1):
        for c in (y0 + 0.09, y1 - 0.09):
            q.lathe([(0.025, 0), (0.045, 0.06), (0, 0.06)], V(a, c, ZF), seg=10)
    deco(b, 'oak_b', q)
    # ----- what's in the seat: a hotel, and everything that was ever lost
    zi, h = ZF + 0.15 + GAP, 0.2
    c = V(x0 + w / 2, 1.7, zi)
    p, d = on(b, 'mouse_hotel', 'oak', c, (0.36, 0.26), h, lambda q: [q.box(V(a - 0.13, -0.2, 0.03), V(a + 0.13, 0.16, 0.06), 0.008).box(V(a - 0.13, 0.15, 0), V(a + 0.13, 0.18, 0.17), 0.01) for a in (-0.19, 0.17)], at=(0, 0, h))
    d('cushion', lambda q: [q.box(V(a - 0.12, -0.19, 0.06), V(a + 0.12, 0.05, 0.1), 0.018) for a in (-0.19, 0.17)])
    d('white', lambda q: [q.box(V(a - 0.1, 0.05, 0.06), V(a + 0.1, 0.14, 0.095), 0.015) for a in (-0.19, 0.17)])
    d('mouse', lambda q: [q.blob(V(a, 0.07, 0.12), (0.045, 0.05, 0.04), seg=10, rings=7).cyl(V(a - 0.045, 0.09, 0.145), 0.028, 0.01, axis=V(0, -1, 0.6), seg=10).cyl(V(a + 0.045, 0.09, 0.145), 0.028, 0.01, axis=V(0, -1, 0.6), seg=10) for a in (-0.19, 0.17)])
    decal(deco(p, 'red', K.letters(Shape(), 'HOTEL ZITVLAK', K.frame(c + V(0, -0.23, 0.02), X, Y, Z), 0.05, 0.006, 0.003)))
    c = V((x0 + x1) / 2, 1.7, zi)
    p, d = on(b, 'lost_things', 'duck', c, (0.34, 0.26), h, lambda q: into(q, lambda s: K.blend(s, [(V(0, 0.03, 0.08), (0.09, 0.11, 0.07)), (V(0, -0.045, 0.165), (0.055, 0.06, 0.05))], 0.025), at_(V(-0.18, 0, 0), 30)))
    d('black', lambda q: q.box(V(-0.03, -0.17, 0.0), V(0.06, 0.13, 0.035), 0.01, at_((0.02, 0, 0), -20)))
    d('red', lambda q: [q.cyl(V(0.02 + 0.03 * math.cos(-0.35), -0.13 + 0.05 * k, 0.037), 0.012, 0.006, seg=8) for k in range(5)] and q.tube([V(0.2, 0.12, 0.03), V(0.22, -0.02, 0.03), V(0.28, -0.1, 0.03)], [0.045, 0.045, 0.04], seg=8))
    d('brass', lambda q: [q.cyl(V(a, b, 0.008 + 0.012 * (i % 3)), 0.04, 0.01, axis=V(0.1 * (i % 2), 0.05, 1), seg=14) for i, (a, b) in enumerate(((-0.03, -0.19), (0.12, -0.17), (0.16, -0.2), (-0.26, -0.16), (0.13, 0.16), (-0.1, 0.19), (0.1, -0.12)))])
    d('beak', lambda q: q.blob(V(-0.18 + 0.05, -0.095, 0.155), (0.03, 0.035, 0.012), seg=8, rings=5))
    c = V(x1 - w / 2, 1.7, zi)
    p, d = on(b, 'sofa_springs', 'steel', c, (0.34, 0.26), h, lambda q: [q.tube([V(a + 0.055 * math.cos(t * 0.785), e + 0.055 * math.sin(t * 0.785), 0.19 * t / 32) for t in range(33)], [0.008] * 33, seg=4) for a in (-0.24, -0.08, 0.08, 0.24) for e in (-0.14, 0.04, 0.2)])
    d('card', lambda q: [q.blob(V(a, e, 0.02), (0.03, 0.022, 0.02), seg=7, rings=5) for a, e in ((-0.16, -0.05), (0.0, 0.12), (0.16, -0.06), (0.17, 0.12))])
    for k in range(3):
        c0, c1 = x0 + w * k + 0.006, x0 + w * (k + 1) - 0.006
        zc = ZF + 0.366
        f = Fine()
        f.px.box(V(c0, y0 - 0.02, zc), V(c1, y1 - 0.32, zc + 0.17), 0)
        f.look(lambda q: K.pillow(q, V((c0 + c1) / 2, (y0 + y1 - 0.34) / 2, zc + 0.085), (w - 0.012, y1 - y0 - 0.3, 0.19), n=16, plump=0.2, tuck=0.015))
        p = part('seat_cushion', 'sofa', f)
        q = Shape()
        q.tube([V(c0 + 0.02, y0 - 0.0, zc + 0.085), V(c1 - 0.02, y0 - 0.0, zc + 0.085)], [0.013] * 2, seg=6)
        deco(p, 'sofa_b', q)
        scr(p, V((-0.95, 0.15, 0.8)[k], y0 - 0.02, zc + 0.085), -Y, True)
        S[k] = p
    # the back, its cushions, the arms
    f = Fine()
    f.px.box(V(x0, y1 - 0.19, ZF + 0.367), V(x1, y1, ZF + 0.95), 0)
    f.look(lambda q: q.box(V(x0, y1 - 0.18, ZF + 0.367), V(x1, y1, ZF + 0.95), 0.06))
    bk = part('sofa_back', 'sofa_b', f)
    for k in range(3):
        cx = x0 + w * (k + 0.5)
        f = Fine()
        f.px.box(V(cx - w / 2 + 0.01, y1 - 0.38, ZF + 0.545), V(cx + w / 2 - 0.01, y1 - 0.197, ZF + 0.95), 0)
        f.look(lambda q: K.pillow(q, V(cx, y1 - 0.29, ZF + 0.745), (w - 0.02, 0.44, 0.22), Matrix.Rotation(PI / 2 - 0.08, 4, 'X'), n=14, plump=0.3, tuck=0.03))
        p = part('back_cushion', 'sofa' if k != 1 else 'cushion', f)
        scr(p, V(cx + 0.24, y1 - 0.3, ZF + 0.95), Z, True)
        anchor(bk, V(cx - 0.24, y1 - 0.19, ZF + 0.75), -Y)
    for s, a in ((-1, x0 - 0.225), (1, x1 + 0.007)):
        f = Fine()
        f.px.box(V(a, y0 - 0.03, ZF), V(a + 0.218, y1, ZF + 0.68), 0)
        f.look(lambda q: q.box(V(a + 0.01, y0 - 0.01, ZF + 0.04), V(a + 0.21, y1, ZF + 0.6), 0.03).cyl(V(a + 0.109, (y0 + y1) / 2 - 0.015, ZF + 0.58), 0.11, y1 - y0 + 0.03, axis=Y, seg=18))
        p = part('sofa_arm', 'sofa', f)
        deco(p, 'sofa_b', K.torus(Shape(), V(a + 0.109, y0 - 0.03, ZF + 0.58), 0.09, 0.012, axis=Y, seg=20, ring=6))
        scr(p, V(a + 0.109, y0 - 0.03, ZF + 0.29), -Y, True)
        scr(p, V(a + 0.109, 1.75, ZF + 0.69), Z, min_cx=0.2)
        anchor(R.host_at(FLOOR, s * 0.7, 1.75), V(s * 0.7, 1.75, FZ), Z, 0 if s < 0 else 0.1)
    # ----- the dachshund found the lampshade
    zc = ZF + 0.366 + 0.185
    c = V(-0.62, 1.55, zc)

    def dachs(q):
        K.blend(q, [(V(0.35, 0, 0.13), (0.12, 0.1, 0.1)), (V(0.1, 0, 0.12), (0.16, 0.09, 0.09)), (V(-0.15, 0, 0.125), (0.16, 0.09, 0.09)), (V(-0.36, 0, 0.14), (0.11, 0.095, 0.1))], 0.04)
        q.tube([V(0.45, 0, 0.17), V(0.55, 0.02, 0.25), V(0.6, 0.02, 0.34)], [0.03, 0.02, 0.008], seg=7)
        for a in (0.33, -0.33):
            for s in (-1, 1):
                q.tube([V(a, s * 0.06, 0.09), V(a - 0.05, s * 0.11, 0.025)], [0.036, 0.034], seg=7)
        q.blob(V(-0.5, 0, 0.24), (0.1, 0.075, 0.07), seg=12, rings=8).blob(V(-0.62, 0, 0.215), (0.08, 0.036, 0.034), seg=10, rings=6)
    p, d = on(None, 'dachshund', 'dog', c, (0.6, 0.17), 0.36, dachs, at=(0.12, 0, 0.215))
    anchor(S[0], c + V(0.0, 0, -GAP), Z)
    anchor(S[1], c + V(0.32, 0, -GAP), Z)
    d('lamp', lambda q: K.hoop(q, [(0.17, 0.0), (0.175, 0.0), (0.105, 0.2), (0.1, 0.2)], V(-0.47, 0, 0.24), axis=V(-0.25, 0, 1), seg=22))
    d('rug_b', lambda q: K.torus(q, V(-0.47, 0, 0.24), 0.172, 0.012, axis=V(-0.25, 0, 1), seg=22, ring=5))
    d('black', lambda q: q.blob(V(-0.7, 0, 0.225), (0.018, 0.02, 0.016), seg=8, rings=5))
    # ----- and the rabbit won the pillow fight
    p, d = pet('pillow_fighter', 'rabbit', 0.5, 1.6, -14, 1.02, z=zc, host=S[2], arms=((-0.12, -0.1, 0.52), (0.13, -0.1, 0.52)), eyes='open')
    d('cushion', lambda q: K.pillow(q, V(0.0, -0.17, 0.66), (0.42, 0.28, 0.13), Matrix.Rotation(0.9, 4, 'X'), n=11))
    r = random.Random(3)
    fe = Shape()
    for _ in range(26):
        o = V(0.5 + r.gauss(0, 0.45), 1.3 + r.gauss(0, 0.2), zc + 0.007 + r.uniform(0.4, 1.2))
        n = V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)).normalized()
        K.leaf(fe, o, n * 0.05, n.orthogonal().normalized() * 0.018, 0.004)
    decal(deco(p, 'white', fe))


def middle():
    """The rug, the table, the mirror ball, the goldfish."""
    cx, cy, r = 0.0, -0.33, 1.32
    f = Fine()
    f.px.cyl(V(cx, cy, ZF + 0.02), r, 0.04, seg=28)
    f.look(lambda q: q.cyl(V(cx, cy, ZF + 0.02), r, 0.04, seg=56, bev=0.008))
    rug = part('rug', 'rug_a', f)

    def ring(m, a, b, n=56, wave=0):
        q = Shape()
        for k in range(n):
            if wave and k % 2:
                continue
            t0, t1 = 2 * PI * k / n, 2 * PI * (k + 1) / n
            R.quad(q, [V(cx + e * math.cos(t), cy + e * math.sin(t), ZF + 0.042) for e, t in ((a, t0), (b, t0), (b, t1), (a, t1))], Z)
        decal(deco(rug, m, q))
    ring('rug_b', 1.12, 1.26)
    ring('rug_c', 0.86, 1.06, 40, 1)
    ring('rug_b', 0.7, 0.8)
    fr = Shape()
    for k in range(120):
        t = 2 * PI * k / 120
        e = V(math.cos(t), math.sin(t), 0)
        K.bar(fr, V(cx, cy, ZF + 0.012) + e * (r - 0.01), V(cx, cy, ZF + 0.01) + e * (r + 0.07), 0.012, 0.008, side=V(-e.y, e.x, 0))
    deco(rug, 'rug_a', fr)
    zr = ZF + 0.04 + GAP
    for s, mc in ((1, 0), (-1, 0.15)):
        scr(R.host_at(FLOOR, 0, 0), V(s * 0.93, 0.79, FZ), Z, not mc, mc)
    # ----- the table
    tx, ty = 0.0, -0.17
    f = Fine()
    f.px.box(V(tx - 0.62, ty - 0.36, zr), V(tx + 0.62, ty + 0.36, zr + 0.36), 0)
    f.look(lambda q: [q.box(V(tx - 0.62, ty - 0.36, zr + 0.3), V(tx + 0.62, ty + 0.36, zr + 0.36), 0.015).box(V(tx - 0.5, ty - 0.26, zr + 0.09), V(tx + 0.5, ty + 0.26, zr + 0.115), 0.008)] + [q.box(V(tx + s * 0.55 - 0.03, ty + e * 0.29 - 0.03, zr), V(tx + s * 0.55 + 0.03, ty + e * 0.29 + 0.03, zr + 0.31), 0.006) for s in (-1, 1) for e in (-1, 1)])
    t = part('coffee_table', 'oak', f)
    q = Shape()
    for k, m in enumerate(('blue', 'red', 'yellow')):
        deco(t, m, Shape().box(V(-0.2, -0.13, 0.115 + 0.03 * k), V(0.2, 0.13, 0.143 + 0.03 * k), 0.004, at_(V(tx - 0.2 + 0.03 * k, ty, zr), 12 * k)))
    q.bm.free()
    scr(t, V(tx + 0.16, ty - 0.36, zr + 0.19), -Y, True)
    scr(t, V(tx - 0.45, ty - 0.36, zr + 0.19), -Y, min_cx=0.15)
    for a in (-0.15, 0.45):
        anchor(rug, V(tx + a, ty + 0.12, zr - GAP), Z, 0 if a < 0 else 0.1)
    zt = zr + 0.36 + GAP
    p, d = on(t, 'goldfish', 'glass', V(tx - 0.38, ty + 0.06, zt), (0.19, 0.19), 0.36, lambda q: q.lathe([(0.1, 0.0), (0.17, 0.06), (0.195, 0.15), (0.17, 0.25), (0.13, 0.29), (0.14, 0.31), (0.12, 0.3), (0.0, 0.3)], seg=24), at=(0, 0, 0.36))
    d('tv_sky', lambda q: q.lathe([(0.0, 0.235), (0.165, 0.235), (0.168, 0.238), (0.0, 0.238)], seg=24))
    d('fish', lambda q: q.blob(V(0, 0, 0.14), (0.085, 0.045, 0.055), seg=14, rings=8).prism([V(0.06, 0, 0.14), V(0.15, 0, 0.19), V(0.13, 0, 0.14), V(0.15, 0, 0.09)], Y * 0.012).prism([V(-0.03, 0, 0.18), V(0.04, 0, 0.18), V(0.05, 0, 0.225)], Y * 0.01))
    d('black', lambda q: [q.box(V(-0.075, s * 0.04 - 0.008, 0.145), V(-0.03, s * 0.04 + 0.008, 0.172), 0.003) for s in (-1, 1)])
    d('light_c', lambda q: [q.blob(V(a, b, 0.02), (0.02, 0.02, 0.012), seg=6, rings=4) for a, b in ((0.03, 0.05), (-0.06, -0.04), (0.06, -0.05), (-0.03, 0.07))])
    p, d = on(t, 'snacks', 'white', V(tx + 0.02, ty - 0.13, zt), (0.19, 0.17), 0.15, lambda q: q.cyl(V(0, 0, 0.012), 0.19, 0.024, seg=26, bev=0.006))
    d('yellow', lambda q: [q.box(V(a - 0.022, b - 0.022, 0.024), V(a + 0.022, b + 0.022, 0.068), 0.003) for a, b in ((-0.12, 0.0), (-0.08, 0.08), (0.12, 0.02), (0.07, 0.1), (0.02, -0.12), (-0.09, -0.09), (0.1, -0.08))])
    d('cat', lambda q: q.cyl(V(0, 0, 0.075), 0.075, 0.1, seg=16, bev=0.02))
    d('red', lambda q: [q.cyl(V(a, b, 0.09), 0.004, 0.06, seg=4).blob(V(a, b, 0.12), (0.01,) * 3, seg=5, rings=4) for a, b in ((-0.12, 0.0), (0.12, 0.02), (0.02, -0.12))])
    p, d = on(t, 'lemonade_tap', 'lemonade', V(tx + 0.42, ty + 0.08, zt), (0.17, 0.17), 0.42, lambda q: q.cyl(V(0, 0, 0.23), 0.125, 0.24, seg=22, bev=0.015))
    d('brass', lambda q: q.cyl(V(0, 0, 0.375), 0.135, 0.05, r2=0.05, seg=22).cyl(V(0, 0, 0.05), 0.09, 0.1, r2=0.12, seg=18).cyl(V(0, -0.15, 0.15), 0.014, 0.07, axis=Y, seg=8).cyl(V(0, -0.18, 0.13), 0.012, 0.04, seg=7))
    d('white', lambda q: q.lathe([(0.03, 0), (0.042, 0.09), (0.0, 0.085)], V(0.0, -0.21, 0), seg=12).lathe([(0.03, 0), (0.042, 0.09), (0.0, 0.085)], V(0.11, -0.2, 0), seg=12))
    # ----- the arc lamp, whose shade is on the dachshund: a mirror ball took its place
    lx, ly = -1.785, 1.72
    E = V(-0.0, -0.1, 3.72)
    host = R.host_at(FLOOR, lx, ly)
    f = Fine()
    f.px.box(V(lx - 0.17, ly - 0.17, ZF), V(lx + 0.17, ly + 0.17, ZF + 0.2), 0)
    f.px.box(E - V(0.17, 0.17, 0), E + V(0.17, 0.17, 0.16), 0)
    pts = [V(lx, ly, ZF + 0.05), V(lx, ly, 2.9), V(lx + 0.18, ly - 0.18, 3.75), V(lx + 0.85, ly - 0.85, 4.22), V(-0.25, 0.15, 4.12), E + Z * 0.1]
    f.look(lambda q: q.cyl(V(lx, ly, ZF + 0.04), 0.17, 0.08, seg=24, bev=0.015).tube(*K.flowing(pts, 0.022, 6), seg=9).cyl(E + Z * 0.08, 0.09, 0.16, seg=16, bev=0.02))
    lamp = part('arc_lamp', 'steel', f)
    scr(lamp, E + Z * 0.16, Z, True)
    anchor(host, V(lx, ly, FZ), Z)
    f = Fine()
    c = E - Z * 0.27
    f.px.box(c - V(0.2, 0.2, 0.2), c + V(0.2, 0.2, 0.263), 0)
    f.look(lambda q: q.blob(c, (0.215,) * 3, seg=20, rings=12).cyl(c + Z * 0.23, 0.03, 0.07, seg=8))
    p = part('mirror_ball', 'steel', f)
    q = {m: Shape() for m in ('mirror', 'light_a', 'light_b', 'light_c')}
    for i in range(1, 12):
        n = max(5, round(24 * math.sin(PI * i / 12)))
        for k in range(n):
            pt = [c + V(math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)) * 0.221 for a, b in ((PI * (i - 0.42) / 12, 2 * PI * (k + 0.08) / n), (PI * (i + 0.42) / 12, 2 * PI * (k + 0.08) / n), (PI * (i + 0.42) / 12, 2 * PI * (k + 0.92) / n), (PI * (i - 0.42) / 12, 2 * PI * (k + 0.92) / n))]
            R.quad(q[r_.choice(('mirror',) * 5 + ('light_a', 'light_b', 'light_c'))], pt, (pt[0] + pt[2]) / 2 - c)
    R.paint(B, p, q)
    scr(p, c - Y * 0.2, -Y, True)
    anchor(lamp, E, -Z)
    return rug, zr


r_ = random.Random(9)


def television(P):
    """The family calls. They think everything is fine."""
    cy = -0.62
    T = 90
    c = V(LX + 0.31, cy, ZF)
    p, d = stand('tv_cabinet', 'oak', c.x, c.y, (0.95, 0.27), 0.46, lambda q: q.box(V(-0.95, -0.25, 0.08), V(0.95, 0.27, 0.46), 0.015), T, at=(-0.62, -0.27, 0.27), n=(0, -1, 0), more=(((0.62, -0.27, 0.27), (0, -1, 0), 0.15),))
    d('oak_b', lambda q: [q.box(V(a - 0.29, -0.268, 0.12), V(a + 0.29, -0.245, 0.42), 0.008) for a in (-0.62, 0.62)] and [q.box(V(a - 0.03, b - 0.03, 0), V(a + 0.03, b + 0.03, 0.09)) for a in (-0.85, 0.85) for b in (-0.18, 0.2)])
    d('dark', lambda q: q.box(V(-0.29, -0.256, 0.12), V(0.29, -0.244, 0.42)))
    d('steel', lambda q: q.box(V(-0.2, -0.27, 0.14), V(0.2, -0.25, 0.22), 0.006).box(V(-0.16, -0.27, 0.27), V(0.18, -0.25, 0.33), 0.006))
    d('light_b', lambda q: q.box(V(0.05, -0.273, 0.17), V(0.16, -0.27, 0.195)))
    cab = p
    c = V(LX + 0.27, cy, ZF + 0.46 + GAP)
    g = at_(c, T)
    p, d = on(cab, 'television', 'black', c, (0.82, 0.165), 1.05, lambda q: q.box(V(-0.82, -0.05, 0.1), V(0.82, 0.04, 1.05), 0.02).box(V(-0.35, -0.16, 0), V(0.35, 0.12, 0.03), 0.01).box(V(-0.06, -0.02, 0.02), V(0.06, 0.03, 0.14)), T)
    F = lambda x, z, y=-0.052: V(x, y, z)  # noqa: E731
    s = {m: Shape() for m in ('tv_sky', 'tv_sea', 'tv_sand', 'tv_a', 'tv_b', 'white', 'light_c', 'dark', 'yellow', 'red', 'green')}

    def poly(m, pts, y=-0.054):
        R.quad(s[m], [F(a, b, y) for a, b in pts], -Y)

    def disc(m, x, z, r, y=-0.058, rz=None, n=18):
        poly(m, [(x + r * math.cos(2 * PI * k / n), z + (rz or r) * math.sin(2 * PI * k / n)) for k in range(n)], y)
    poly('tv_sky', ((-0.77, 0.62), (0.77, 0.62), (0.77, 1.0), (-0.77, 1.0)))
    poly('tv_sea', ((-0.77, 0.47), (0.77, 0.47), (0.77, 0.62), (-0.77, 0.62)))
    poly('tv_sand', ((-0.77, 0.15), (0.77, 0.15), (0.77, 0.47), (-0.77, 0.47)))
    disc('light_c', 0.56, 0.86, 0.075)
    poly('white', ((-0.62, 0.58), (-0.45, 0.58), (-0.53, 0.8)), -0.056)
    poly('tv_b', ((-0.66, 0.57), (-0.42, 0.57), (-0.47, 0.525), (-0.61, 0.525)), -0.057)
    for x, z, k, m, h in ((-0.2, 0.46, 1.15, 'tv_b', 'dark'), (0.14, 0.45, 1.05, 'yellow', 'red'), (0.42, 0.33, 0.82, 'green', 'red')):
        poly(m, ((x - 0.15 * k, 0.151), (x + 0.15 * k, 0.151), (x + 0.085 * k, z), (x - 0.085 * k, z)), -0.06)
        sx = -1 if x < 0 else 1
        poly('tv_a', ((x + sx * 0.07 * k, z - 0.02), (x + sx * 0.12 * k, z - 0.08), (x + sx * 0.24 * k, z + 0.19 * k), (x + sx * 0.18 * k, z + 0.21 * k)), -0.0605)
        disc('tv_a', x + sx * 0.215 * k, z + 0.22 * k, 0.04 * k, -0.061)
        disc(h, x, z + 0.125 * k, 0.105 * k, -0.0615)
        disc('tv_a', x, z + 0.1 * k, 0.092 * k, -0.063)
        for e in (-1, 1):
            disc('dark', x + e * 0.034 * k, z + 0.115 * k, 0.011 * k, -0.064, 0.015 * k, 8)
        poly('red', [(x + 0.04 * k * math.cos(PI + PI * t / 8), z + 0.075 * k + 0.032 * k * math.sin(PI + PI * t / 8)) for t in range(9)], -0.064)
    for m, q in s.items():
        decal(deco(p, m, place(q, g)))
    decal(deco(p, 'red', K.letters(Shape(), 'HOI SCHATJES!', g @ facing(V(-0.1, -0.056, 0.93), -Y), 0.075, 0.004, 0.004)))
    d('red', lambda q: q.cyl(V(0.7, -0.054, 0.2), 0.018, 0.006, axis=Y, seg=12))
    # the frame that the painting came out of
    o = LEFT.at(-0.62, GAP, 3.66)
    f = Fine()
    f.px.box(o + V(0, -0.52, -0.33), o + V(0.1, 0.52, 0.33), 0)
    f.look(lambda q: [q.box(o + V(0, a, b), o + V(0.06, c, d_), 0.015) for a, c, b, d_ in ((-0.52, 0.52, 0.25, 0.33), (-0.52, 0.52, -0.33, -0.25), (-0.52, -0.44, -0.249, 0.249), (0.44, 0.52, -0.249, 0.249))])
    p = part('empty_frame', 'brass', f)
    decal(deco(p, 'wall_b', Shape().box(o + V(0, -0.45, -0.26), o + V(0.01, 0.45, 0.26))))
    R.words(B, p, 'white', 'ZO TERUG', o + V(0.012, 0.14, 0.0), X, 0.085)
    scr(p, o + V(0.1, -0.33, 0.0), X, True)
    # ----- the camera, and what it gets to see
    px, py = 2.15, -1.45
    c = V(px, py, ZF)
    p, d = stand('tidy_painting', 'oak_b', px, py, (0.62, 0.17), 1.02, lambda q: q.box(V(-0.62, -0.08, 0.3), V(0.62, -0.03, 1.02), 0.012), 0, at=(-0.44, -0.08, 0.84), n=(0, -1, 0))
    s = {m: Shape() for m in ('cream', 'parquet', 'blue', 'dark', 'cat', 'green', 'yellow', 'brass', 'white', 'red')}
    Q = lambda m, pts, y: R.quad(s[m], [V(a, y, b) for a, b in pts], -Y)  # noqa: E731
    el = lambda x, z, a, b, n=16: [(x + a * math.cos(2 * PI * k / n), z + b * math.sin(2 * PI * k / n)) for k in range(n)]  # noqa: E731
    Q('cream', ((-0.56, 0.52), (0.56, 0.52), (0.56, 0.97), (-0.56, 0.97)), -0.082)
    Q('parquet', ((-0.56, 0.35), (0.56, 0.35), (0.56, 0.52), (-0.56, 0.52)), -0.082)
    Q('blue', ((-0.4, 0.42), (0.12, 0.42), (0.12, 0.72), (-0.4, 0.72)), -0.084)
    Q('blue', ((-0.46, 0.42), (-0.38, 0.42), (-0.38, 0.6), (-0.46, 0.6)), -0.085)
    Q('blue', ((0.1, 0.42), (0.18, 0.42), (0.18, 0.6), (0.1, 0.6)), -0.085)
    Q('white', ((-0.37, 0.52), (0.09, 0.52), (0.09, 0.56), (-0.37, 0.56)), -0.086)
    Q('cat', el(-0.18, 0.59, 0.1, 0.05), -0.087)
    Q('cat', el(-0.27, 0.62, 0.045, 0.042), -0.088)
    Q('green', el(0.4, 0.78, 0.1, 0.13), -0.084)
    Q('red', ((0.34, 0.46), (0.46, 0.46), (0.48, 0.64), (0.32, 0.64)), -0.085)
    Q('brass', ((-0.16, 0.79), (0.12, 0.79), (0.12, 0.92), (-0.16, 0.92)), -0.084)
    Q('dark', ((-0.14, 0.81), (0.1, 0.81), (0.1, 0.9), (-0.14, 0.9)), -0.085)
    R.paint(B, p, {m: place(q, at_(c)) if q.bm.verts else q for m, q in s.items()})
    R.words(B, p, 'black', 'ALLES RUSTIG', c + V(0.0, -0.084, 0.39), -Y, 0.066, 0.004)
    for nm, kind, s_, m in (('cat_with_painting', 'cat', -1, None), ('dog_with_painting', 'dog', 1, 'dog_b')):
        q, dk = pet(nm, kind, px + s_ * 0.86, py + 0.02, 0, 1.18, m=m, arms=((-0.16, -0.07, 0.3), (0.2, -0.05, 0.4)) if s_ < 0 else ((-0.2, -0.05, 0.4), (0.16, -0.07, 0.3)), look_=-s_ * -14)
    p, d = stand('camera', 'black', px, py - 1.1, (0.17, 0.165), 0.8, lambda q: q.box(V(-0.12, -0.08, 0.6), V(0.12, 0.08, 0.8), 0.02).cyl(V(0, -0.12, 0.7), 0.06, 0.1, axis=Y, seg=18), 180, at=(0, 0, 0.8))
    d('steel', lambda q: [q.tube([V(0, 0, 0.6), V(0.17 * math.cos(a), 0.17 * math.sin(a), 0)], [0.014, 0.011], seg=6) for a in (PI / 2, PI / 2 + 2.1, PI / 2 + 4.2)])
    d('light_b', lambda q: q.cyl(V(0, -0.172, 0.7), 0.045, 0.006, axis=Y, seg=16))
    d('red', lambda q: q.blob(V(0.09, -0.08, 0.77), (0.012,) * 3, seg=6, rings=4))


def disc_jockey():
    """DJ Bobbie at the ironing board, and a parrot who sings."""
    c = V(-2.35, -2.3, ZF)
    T = 74
    g = at_(c, T)
    p, d = stand('ironing_board', 'plum', c.x, c.y, (0.52, 0.17), 0.5, lambda q: q.prism([V(-0.55, -0.15, 0.46), V(0.3, -0.17, 0.46), V(0.5, -0.09, 0.46), V(0.58, 0, 0.46), V(0.5, 0.09, 0.46), V(0.3, 0.17, 0.46), V(-0.55, 0.15, 0.46)], Z * 0.04, 0.008), T, at=(0, 0, 0.5))
    d('steel', lambda q: [q.tube([V(-0.32, s * 0.07, 0), V(0.25, s * 0.07, 0.46)], [0.014] * 2, seg=6).tube([V(0.32, s * 0.09, 0), V(-0.25, s * 0.09, 0.46)], [0.014] * 2, seg=6) for s in (-1, 1)])
    for nm, a, m in (('turntable', -0.33, 'red'), ('turntable', 0.33, 'light_b')):
        q, e = on(p, nm, 'dark', g @ V(a, 0, 0.507), (0.17, 0.165), 0.16, lambda q: q.box(V(-0.15, -0.14, 0), V(0.15, 0.14, 0.06), 0.012), T)
        e('black', lambda s: s.cyl(V(-0.02, 0, 0.068), 0.12, 0.012, seg=24))
        e(m, lambda s: s.cyl(V(-0.02, 0, 0.076), 0.045, 0.006, seg=16))
        e('steel', lambda s: s.tube([V(0.12, 0.1, 0.08), V(0.12, -0.02, 0.085), V(0.06, -0.07, 0.08)], [0.007] * 3, seg=5))
    decal(deco(p, 'light_a', K.letters(Shape(), 'DJ BOBBIE', g @ facing(V(0.0, -0.178, 0.482), -Y), 0.05, 0.005, 0.003)))
    q, d = pet('dj_bobbie', 'dog', -2.8, -2.43, T, 1.4, m='dog', arms=((-0.17, -0.2, 0.37), (0.17, -0.12, 0.52)), eyes='shades')
    d('red', lambda s: into(s, lambda t: [t.blob(V(e * 0.112, 0, 0.0), (0.03, 0.045, 0.05), seg=10, rings=7) for e in (-1, 1)] and K.torus(t, V(0, 0, 0.0), 0.115, 0.013, axis=Y, seg=18, ring=6, a0=0, a1=180), d.head))
    # speakers
    for k, (x, y, t) in enumerate(((-2.78, -1.83 + 0.02, T + 10), (-2.8, 0.6, 90))):
        p, d = stand('speaker', 'dark', x, y, (0.2, 0.18), 0.86, lambda q: q.box(V(-0.19, -0.17, 0), V(0.19, 0.17, 0.86), 0.02), t, at=(0, -0.18, 0.43), n=(0, -1, 0))
        d('black', lambda q: q.cyl(V(0, -0.172, 0.33), 0.15, 0.02, axis=Y, seg=22).cyl(V(0, -0.172, 0.66), 0.09, 0.02, axis=Y, seg=18))
        d('steel', lambda q: K.torus(q, V(0, -0.182, 0.33), 0.15, 0.01, axis=Y, seg=22, ring=5).blob(V(0, -0.182, 0.66), (0.04, 0.015, 0.04), seg=10, rings=6) and K.torus(q, V(0, -0.182, 0.66), 0.09, 0.008, axis=Y, seg=18, ring=5))
        if not k:
            c = V(x, y, ZF + 0.86 + GAP)
            q, e = on(p, 'parrot', 'red', c, (0.17, 0.165), 0.42, lambda s: K.blend(s, [(V(0, 0.02, 0.16), (0.085, 0.08, 0.13)), (V(0, -0.02, 0.32), (0.075, 0.075, 0.075))], 0.03).tube([V(0, 0.07, 0.1), V(0, 0.16, 0.0), V(0, 0.2, -0.14)], [0.05, 0.035, 0.01], seg=8), 64)
            e('blue', lambda s: [s.blob(V(e_ * 0.085, 0.03, 0.17), (0.025, 0.065, 0.11), seg=10, rings=7) for e_ in (-1, 1)])
            e('yellow', lambda s: [s.blob(V(e_ * 0.092, 0.03, 0.2), (0.022, 0.05, 0.05), seg=8, rings=6) for e_ in (-1, 1)])
            e('white', lambda s: [s.blob(V(e_ * 0.045, -0.068, 0.34), (0.028, 0.02, 0.028), seg=8, rings=6) for e_ in (-1, 1)])
            e('black', lambda s: [s.blob(V(e_ * 0.05, -0.088, 0.342), (0.01,) * 3, seg=6, rings=4) for e_ in (-1, 1)] and s.tube([V(0, -0.09, 0.33), V(0, -0.125, 0.31), V(0, -0.115, 0.275)], [0.026, 0.018, 0.004], seg=8).blob(V(0.0, -0.2, 0.27), (0.03,) * 3, seg=9, rings=6))
            e('steel', lambda s: s.tube([V(0, -0.2, 0.25), V(0, -0.15, 0.08), V(0, -0.1, 0.0)], [0.014, 0.012, 0.012], seg=6))


def dancers():
    """The polonaise, the drinks, and someone who got out of his cage."""
    cx, cy = 0.0, -0.33
    for k, (a, m) in enumerate(((238, 'cat'), (257, 'pale'), (276, 'dog'), (295, 'greycat'))):
        t = math.radians(a)
        rr = 1.67
        x, y = cx + rr * math.cos(t), cy + rr * math.sin(t)

        def cavy(q):
            K.blend(q, [(V(0, 0.08, 0.17), (0.13, 0.13, 0.15)), (V(0, 0.0, 0.29), (0.1, 0.1, 0.1)), (V(0, -0.05, 0.4), (0.095, 0.105, 0.085))], 0.038)
            for s in (-1, 1):
                q.tube([V(s * 0.085, -0.02, 0.27), V(s * 0.09, -0.16, 0.3)], [0.03, 0.026], seg=6).blob(V(s * 0.065, 0.0, 0.025), (0.042, 0.07, 0.026), seg=8, rings=5)
        p, d = stand('guinea_pig', m, x, y, (0.17, 0.17), 0.49, cavy, a - 270 + 90 + 180 - 180, at=(0, -0.02, 0.485))
        d('pale' if m != 'pale' else 'cat', lambda q: q.blob(V(0, -0.115, 0.375), (0.055, 0.05, 0.05), seg=9, rings=6).blob(V(0, -0.02, 0.2), (0.09, 0.09, 0.1), seg=10, rings=7))
        d('pink', lambda q: [q.blob(V(s * 0.09, -0.01, 0.45), (0.022, 0.03, 0.026), seg=7, rings=5) for s in (-1, 1)] and q.blob(V(0, -0.166, 0.385), (0.013, 0.009, 0.01), seg=6, rings=4))
        d('black', lambda q: [q.blob(V(s * 0.06, -0.125, 0.425), (0.014, 0.012, 0.016), seg=6, rings=4) for s in (-1, 1)])
        if k == 0:
            pass
    # the tortoise with the drinks: he left the kitchen on Tuesday
    c = V(-1.35, -2.62, ZF)
    p, d = stand('tortoise_waiter', 'shell', c.x, c.y, (0.24, 0.2), 0.42, lambda q: q.lathe([(0.24, 0.07), (0.25, 0.1), (0.21, 0.19), (0.12, 0.25), (0.0, 0.265)], seg=20), 78, at=(0.0, -0.0, 0.42))
    d('leaf_b', lambda q: K.blend(q, [(V(0, -0.27, 0.16), (0.06, 0.07, 0.055)), (V(0, -0.2, 0.11), (0.045, 0.09, 0.045))], 0.03) and [q.cyl(V(s * 0.15, b, 0.05), 0.05, 0.1, seg=9) for s in (-1, 1) for b in (-0.13, 0.13)])
    d('black', lambda q: [q.blob(V(s * 0.035, -0.32, 0.18), (0.009,) * 3, seg=6, rings=4) for s in (-1, 1)] and q.prism([V(-0.04, -0.27, 0.095), V(0, -0.27, 0.11), V(0.04, -0.27, 0.095), V(0.04, -0.27, 0.13), V(0, -0.27, 0.115), V(-0.04, -0.27, 0.13)], Y * 0.015))
    d('steel', lambda q: q.cyl(V(0, 0, 0.275), 0.2, 0.016, seg=26, bev=0.004))
    d('lemonade', lambda q: [q.lathe([(0.026, 0.284), (0.036, 0.37), (0.0, 0.37)], V(0.13 * math.cos(a), 0.13 * math.sin(a), 0), seg=11) for a in (0.4, 1.7, 3.0, 4.3, 5.5)])
    d('cream', lambda q: q.cyl(V(0, 0, 0.35), 0.05, 0.14, seg=12))
    # the hamster in his ball
    c = V(0.72, -2.55, ZF)
    p, d = stand('hamster_ball', 'glass', c.x, c.y, (0.21, 0.21), 0.46, lambda q: q.blob(V(0, 0, 0.22), (0.22,) * 3, seg=22, rings=14), 40, at=(0, 0, 0.45))
    d('red', lambda q: K.torus(q, V(0, 0, 0.22), 0.222, 0.012, axis=X, seg=30, ring=6))
    d('dog_b', lambda q: K.blend(q, [(V(0, 0.02, 0.12), (0.085, 0.1, 0.085)), (V(0, -0.07, 0.17), (0.07, 0.065, 0.06))], 0.028).cyl(V(-0.05, -0.05, 0.225), 0.025, 0.012, axis=Y, seg=9).cyl(V(0.05, -0.05, 0.225), 0.025, 0.012, axis=Y, seg=9))
    d('pale', lambda q: q.blob(V(0, -0.105, 0.155), (0.045, 0.035, 0.035), seg=8, rings=6))
    d('black', lambda q: [q.blob(V(s * 0.03, -0.125, 0.185), (0.009,) * 3, seg=6, rings=4) for s in (-1, 1)])
    # by the fire
    p, d = pet('marshmallow_rabbit', 'rabbit', 2.02, 1.28, 162, 1.05, m='dog_b', arms=((-0.1, -0.15, 0.27), (0.12, -0.16, 0.28)))
    R.hold(d, 'oak', (0.11, -0.13, 0.27), (0.02, -0.5, 0.36), 0.008)
    d('white', lambda q: [q.cyl(V(0.035 - 0.012 * k, -0.42 - 0.045 * k, 0.345 + 0.012 * k), 0.028, 0.036, axis=V(-0.2, -1, 0.25), seg=10) for k in range(3)])
    # the old cat in her chair
    c = V(2.95, 0.42, ZF)
    T = -72
    p, d = stand('armchair', 'chair', c.x, c.y, (0.4, 0.38), 0.4, lambda q: q.box(V(-0.36, -0.36, 0.07), V(0.36, 0.34, 0.26), 0.04).box(V(-0.33, 0.18, 0.2), V(0.33, 0.38, 0.95), 0.08).box(V(-0.42, -0.36, 0.08), V(-0.27, 0.36, 0.52), 0.05).box(V(0.27, -0.36, 0.08), V(0.42, 0.36, 0.52), 0.05), T, at=(0, -0.38, 0.2), n=(0, -1, 0))
    d('chair', lambda q: K.pillow(q, V(0, -0.08, 0.31), (0.54, 0.54, 0.17), n=12, plump=0.25))
    d('oak_b', lambda q: [q.cyl(V(a, b, 0.035), 0.03, 0.07, seg=8) for a in (-0.32, 0.32) for b in (-0.3, 0.32)])
    q, dk = R.pet(B, 'old_cat', 'cat', at_(c, T) @ V(0, -0.04, 0.4 + GAP), T, 1.0, p, m='greycat', arms=((-0.09, -0.14, 0.26), (0.09, -0.14, 0.26)), eyes='shut')
    dk('cushion', lambda s: into(s, lambda t: [t.blob(V(e * 0.112, 0, 0.02), (0.03, 0.045, 0.045), seg=10, rings=7) for e in (-1, 1)] and K.torus(t, V(0, 0, 0.02), 0.11, 0.012, axis=Y, seg=18, ring=6, a0=0, a1=180), dk.head))
    dk('rug_b', lambda s: s.box(V(-0.12, -0.17, 0.05), V(0.12, -0.14, 0.24), 0.01))
    dk('steel', lambda s: s.cyl(V(-0.03, -0.17, 0.27), 0.006, 0.22, axis=V(1, -0.2, 0.5), seg=5).cyl(V(0.03, -0.17, 0.27), 0.006, 0.22, axis=V(-1, -0.2, 0.5), seg=5))


def bookcase(P):
    x0, x1, y0, y1 = -3.04, -1.98, 1.95, BY - GAP
    H = 2.15
    f = Fine()
    sh = [0.0, 0.58, 1.11, 1.64, H - 0.04]
    for a, b in ((x0, x0 + 0.04), (x1 - 0.04, x1)):
        f.box(V(a, y0, ZF), V(b, y1, ZF + H), 0, step=0.4)
    for z in sh:
        f.box(V(x0 + 0.0415, y0 + 0.005, ZF + z + (0.05 if z == 0 else 0)), V(x1 - 0.0415, y1, ZF + z + (0.09 if z == 0 else 0.04)), 0, step=0.4)
    f.box(V(x0 + 0.0415, y1 - 0.02, ZF + 0.1), V(x1 - 0.0415, y1 - 0.001, ZF + H - 0.05), 0, step=0.4)
    c = part('bookcase', 'oak', f, bev=0.006)
    yb = y1 - 0.02
    r = random.Random(8)
    zl = [ZF + z + 0.04 + GAP + (0.05 if z == 0 else 0) for z in sh]

    def shelf(nm, m, lo, hi, k, look, h=0.36, sx=0.0, mc=0.0):
        """What stands on shelf k between lo and hi: screwed on from the front, with its screw at sx."""
        cx = (lo + hi) / 2
        p, d = K.thing(B, nm, m, V(cx, (y0 + yb) / 2 - 0.004, zl[k]), ((hi - lo) / 2, (yb - y0) / 2 - 0.004), h, look, None, 0, mc, (sx, -(yb - y0) / 2 + 0.004, h * 0.5), (0, -1, 0), GAP)
        return p, d

    def books(q, w, rs, hs=(0.26, 0.34)):
        a = -w
        while a < w - 0.03:
            t = rs.uniform(0.035, 0.065)
            t = min(t, w - a)
            q.append((a, a + t - 0.003, rs.uniform(*hs)))
            a += t
        return q
    xm = (x0 + x1) / 2
    for nm, lo, hi, k, sx in (('books', x0 + 0.05, xm - 0.01, 0, -0.06), ('books', xm + 0.01, x1 - 0.05, 1, 0.1), ('books', x0 + 0.05, xm + 0.08, 3, -0.07)):
        w = (hi - lo) / 2
        L = books([], w, r)
        cols = ('red', 'blue', 'cushion', 'green', 'cream')
        p, d = shelf(nm, 'oak_b', lo, hi, k, lambda q: q.box(V(-w, -0.09, 0), V(w, 0.13, 0.02)), 0.34, sx)
        for i, m in enumerate(cols):
            d(m, lambda q: [q.box(V(a, -0.12, 0.0), V(b, 0.11, h), 0.005) for j, (a, b, h) in enumerate(L) if j % 5 == i] and None)
        d('brass', lambda q: [q.box(V(a + 0.006, -0.123, h * 0.7), V(b - 0.006, -0.119, h * 0.76)) for j, (a, b, h) in enumerate(L) if j % 2] and None)
    # the hamster's cage: open, with a rope of socks
    p, d = shelf('hamster_cage', 'blue', xm + 0.01, x1 - 0.05, 0, lambda q: q.box(V(-0.23, -0.14, 0), V(0.23, 0.13, 0.07), 0.012), 0.34, 0.0)
    d('steel', lambda q: [q.cyl(V(-0.22 + 0.055 * k, b, 0.19), 0.005, 0.26, seg=4) for k in range(9) for b in (-0.13, 0.12) if not (b < 0 and k in (1, 2))] and q.box(V(-0.23, -0.14, 0.31), V(0.23, 0.13, 0.325), 0.004).box(V(-0.2, -0.2, 0.09), V(-0.09, -0.135, 0.095)))
    d('white', lambda q: q.tube(*K.flowing([V(-0.14, -0.1, 0.1), V(-0.15, -0.18, 0.09), V(-0.16, -0.21, -0.02), V(-0.18, -0.25, -0.07)], [0.018, 0.022, 0.02, 0.022], 4), seg=6))
    d('red', lambda q: K.torus(q, V(0.1, 0.0, 0.18), 0.075, 0.012, axis=Y, seg=18, ring=5))
    p, d = shelf('board_games', 'green', x0 + 0.05, xm - 0.01, 1, lambda q: q.box(V(-0.21, -0.13, 0), V(0.21, 0.12, 0.09), 0.006), 0.34, 0.05)
    d('red', lambda q: q.box(V(-0.19, -0.13, 0.09), V(0.2, 0.12, 0.17), 0.006))
    d('cushion', lambda q: q.box(V(-0.2, -0.12, 0.17), V(0.17, 0.12, 0.25), 0.006))
    g = at_(V((x0 + 0.05 + xm - 0.01) / 2, (y0 + yb) / 2 - 0.004, zl[1]))
    for s, z, m in (('MUIS ERGER JE NIET', 0.045, 'white'), ('GANZENBORD', 0.13, 'white'), ('KATTENKWAAD', 0.21, 'red')):
        decal(deco(p, m, K.letters(Shape(), s, g @ facing(V(0, -0.131 if z < 0.2 else -0.121, z), -Y), 0.03, 0.003, 0.002)))
    # the fishbowl and the globe are one part: wide enough to hide a screw of the bookcase, clear of its own
    p, d = shelf('empty_fishbowl', 'glass', x0 + 0.05, x1 - 0.05, 2, lambda q: q.lathe([(0.08, 0.0), (0.13, 0.05), (0.14, 0.12), (0.12, 0.2), (0.1, 0.22), (0.0, 0.22)], V(-0.27, 0, 0), seg=20), 0.34, -0.27)
    R.sign(d, B, p, at_(V(xm, (y0 + yb) / 2 - 0.004, zl[2])), 'IK BEN OP\nHET FEEST', o=(-0.27, -0.15, 0.06), w=0.26, h=0.12, size=0.034)
    d('blue', lambda q: q.blob(V(0.24, 0, 0.21), (0.115,) * 3, seg=18, rings=12))
    d('green', lambda q: q.blob(V(0.2, -0.075, 0.25), (0.05, 0.05, 0.04), seg=9, rings=6).blob(V(0.29, -0.08, 0.18), (0.035, 0.04, 0.05), seg=9, rings=6))
    d('brass', lambda q: q.lathe([(0.08, 0), (0.07, 0.02), (0.015, 0.04), (0.012, 0.1), (0, 0.1)], V(0.24, 0, 0), seg=16) and K.torus(q, V(0.24, 0, 0.21), 0.13, 0.008, axis=Y, seg=20, ring=5, a0=-90, a1=90))
    anchor(c, V(xm + 0.26, yb, zl[2] + 0.17), -Y)
    q, q2 = Shape(), Shape()      # and some ivy
    q.lathe([(0.06, 0), (0.09, 0.14), (0.0, 0.13)], V(-2.2, 2.12, zl[3] - GAP), seg=16)
    deco(c, 'terra', q)
    for k in range(60):
        a, u = r.uniform(PI, 2 * PI), r.random()
        o = V(-2.2 + (0.05 + 0.13 * u) * math.cos(a), 2.12 + (0.05 + 0.2 * min(1, u * 1.6)) * math.sin(a), zl[3] + 0.17 + 0.06 * math.sin(u * 3) - 0.45 * max(0, u - 0.4))
        n = V(math.cos(a), math.sin(a), 0.6).normalized()
        K.leaf(q2, o, V(r.uniform(-0.4, 0.4), 0, -1).normalized() * 0.04, n.orthogonal().normalized() * 0.026, 0.006, n)
    decal(deco(c, 'leaf_b', q2))
    # on top, a cat with one paw against a vase
    zt = ZF + H + GAP
    p, d = on(c, 'vase', 'blue', V(-2.15, 2.04, zt), (0.17, 0.165), 0.36, lambda q: into(q, lambda s: s.lathe([(0.06, 0), (0.11, 0.12), (0.05, 0.25), (0.07, 0.32), (0.0, 0.3)], seg=18), Matrix.Translation((0.06, 0, 0.012)) @ Matrix.Rotation(0.2, 4, 'Y')))
    p, d = R.pet(B, 'vase_cat', 'cat', V(-2.75, 2.04, zt), 22, 0.95, None, arms=((-0.13, -0.08, 0.24), (0.26, 0.06, 0.32)), look_=50)
    # the calendar between the television and the door
    o = LEFT.at(0.6, GAP, 2.98)
    f = Fine()
    f.px.box(o + V(0, -0.17, -0.22), o + V(0.165, 0.17, 0.2), 0)
    f.look(lambda q: q.box(o + V(0, -0.15, -0.21), o + V(0.02, 0.15, 0.2), 0.004))
    p = part('calendar', 'white', f, 0.1)
    R.words(B, p, 'red', 'ZONDAG', o + V(0.021, 0, 0.13), X, 0.036)
    R.words(B, p, 'black', '7', o + V(0.021, 0.0, -0.13), X, 0.1)
    scr(p, o + V(0.165, 0, 0.02), X, True, 0.1)


S = {}
ground()
dens()
vault()
P, F, CAPS = walls()
mantel = hearth()
chimney(F, CAPS)
garden(F)
queue(F)
sofa()
middle()
television(P)
disc_jockey()
dancers()
bookcase(P)

# ----- the banner over the window
f = solid(V(-1.45, BY - 0.17, 3.86), V(1.35, BY - GAP, 4.08), lambda q: q.tube(*K.flowing([V(-1.5, BY - 0.03, 4.08), V(-0.7, BY - 0.06, 3.99), V(0.6, BY - 0.06, 3.99), V(1.4, BY - 0.03, 4.08)], 0.01, 5), seg=5))
ban = part('banner', 'white', f)
TXT = 'ZE ZIJN WEG!'
cols = ('red', 'cushion', 'blue', 'green')
fl = {m: Shape() for m in cols}
let = Shape()
for i, ch in enumerate(TXT):
    if ch == ' ':
        continue
    x = -1.27 + 2.45 * i / (len(TXT) - 1)
    z = 4.0 - 0.055 * (1 - (x / 1.4) ** 2) + 0.02
    fl[cols[i % 4]].prism([V(x - 0.105, BY - 0.08, z), V(x + 0.105, BY - 0.08, z), V(x + 0.09, BY - 0.08, z - 0.2), V(x, BY - 0.08, z - 0.27), V(x - 0.09, BY - 0.08, z - 0.2)], -Y * 0.012)
    K.letters(let, ch, facing(V(x, BY - 0.0925, z - 0.105), -Y), 0.12, 0.006, 0.006)
for m, q in fl.items():
    deco(ban, m, q)
decal(deco(ban, 'white', let))
scr(ban, V(0.45, BY - 0.17, 3.97), -Y, True)

K.fewer_shades(K.FAMILIES + (('white', 'cream', 'pale'), ('iron', 'dark')))
B.join()
print('faces nobody sees:', K.cull_hidden())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.08, base=0.95, decal_ao=0.4, grain={'oak': ((5, 5, 5), 0.18), 'oak_b': ((5, 5, 5), 0.18), 'slab': ((1.4, 1.4, 6), 0.2), 'brick': ((3, 3, 3), 0.15)})
    print('meshes saved:', K.mix_colours(ROOT, 'livingroom'))
B.save(ROOT, 'livingroom')
