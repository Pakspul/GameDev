"""The bedroom for Unscrew: Klaas Vaak, the Dutch Sandman, has missed. His sand put Dad to sleep in the middle of the story, so the bed
has put out to sea as a pirate ship, and the monster under the floor can't sleep for the noise.

A corner of a house, cut out with the ground under it: back wall and left wall, open to the front and the right. Nothing is static.

Builds the scene from scratch, saves blender/unscrew/room.blend and exports games/unscrew/real/room.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/room.py   (docs/UNSCREW-BLENDER.md)

Inside: the ship DE UIL with its captain, a boy with a wooden spoon and a baby in the crow's nest, a teddy who walks the plank over two
shark slippers, a cat who rows a laundry basket, a stranded penguin, a fort of blocks under fire from a cannon full of socks, Dad tied to his
chair, Mum with an eye patch in the door, and a wardrobe that was "tidied". Behind the house Klaas Vaak on his steps, and a garden where
everything did fall asleep; on the left the hall. Under the floor the monsters' own bedroom, the tooth mouse's bank, sheep on their
break, a mine for sleeping sand, and right under the ship the treasure.

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * what stands against the back wall points to the front or up, what stands against the left wall to the right or up;
  * the outer layer of the walls points outwards and hides the screws of the walls inside;
  * what stands on something hides its anchors: crew > duvet > mattress > bed > dust bunnies > rug > floor > treasure > soil > foundation.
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
RND = random.Random(7)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'wall': ('#6f83c4', 0.9), 'wall_b': ('#8396d2', 0.9), 'hall': ('#c98f6b', 0.9), 'hall_b': ('#d6a27f', 0.9), 'white': ('#fdfaf4', 0.55), 'cream': ('#f5ead6', 0.7), 'siding': ('#4f6f9c', 0.85), 'siding_b': ('#456390', 0.85), 'seam': ('#34496f', 0.9),
    'floor': ('#d8a873', 0.55), 'floor_b': ('#cb9a65', 0.55), 'floor_c': ('#e2b583', 0.55), 'joint': ('#8a6040', 0.9), 'oak': ('#c98f55', 0.7), 'oak_b': ('#94643a', 0.75), 'card': ('#d9ae7c', 0.9), 'card_b': ('#b98a58', 0.9),
    'sea': ('#2f8fb5', 1.0), 'sea_b': ('#5fb8d0', 1.0), 'duvet': ('#e8604f', 0.95), 'duvet_b': ('#fbeedd', 0.95), 'sail': ('#fdf6e6', 0.95), 'towel': ('#f3b83f', 0.95), 'chair': ('#5d8a5a', 0.95), 'curtain': ('#3d4f96', 0.95), 'wardrobe': ('#f0e4cf', 0.6), 'drawer': ('#e79a78', 0.6),
    'grass': ('#4f8560', 0.95), 'grass_b': ('#659c70', 0.95), 'soil': ('#7a5a4a', 0.95), 'soil_b': ('#664839', 0.95), 'soil_c': ('#8f6d59', 0.95), 'rock': ('#a59a94', 0.95), 'slab': ('#85838c', 0.95),
    'steel': ('#c5cbd0', 0.25, 0.7), 'brass': ('#e6b54a', 0.28, 0.75), 'iron': ('#3c3f48', 0.5, 0.45), 'black': ('#25262b', 0.5), 'dark': ('#3b3a48', 0.7), 'glass': ('#cfe0f6', 0.05, 0.1, 0, 0.26),
    'moon': ('#ffeaa6', 0.5, 0, 1.0), 'lamp': ('#ffd98a', 0.4, 0, 1.0), 'sand': ('#ffd86b', 0.5, 0, 0.75), 'star': ('#fff3c2', 0.6, 0, 0.6), 'leaf': ('#4f8f55', 0.85), 'leaf_b': ('#78b062', 0.85), 'bark': ('#7d6048', 0.95), 'terra': ('#c9744d', 0.9),
    'red': ('#d94a43', 0.45), 'orange': ('#ef8f3c', 0.5), 'yellow': ('#f7cc48', 0.5), 'green': ('#5aa864', 0.5), 'blue': ('#4a86c0', 0.45), 'plum': ('#8a63a8', 0.6), 'pink': ('#f3a3b4', 0.7),
    'skin': ('#f2c3a0', 0.7), 'hair': ('#8a5534', 0.85), 'hair_b': ('#e8a24a', 0.85), 'pyjama': ('#5fb0a4', 0.9), 'pyjama_b': ('#f0a24f', 0.9), 'denim': ('#4f6796', 0.9), 'beard': ('#f1f0ee', 0.95),
    'teddy': ('#b9814e', 0.95), 'cat': ('#e39a4c', 0.9), 'greycat': ('#8f95a3', 0.9), 'mouse': ('#a79f9b', 0.9), 'rabbit': ('#ddd2c6', 0.9), 'mole': ('#4b4650', 0.9), 'pale': ('#fbf0df', 0.9), 'shark': ('#6d8aa3', 0.9), 'fur': ('#5bb7ad', 0.95), 'fur_b': ('#a478c9', 0.95), 'duck': ('#ffd23f', 0.5), 'beak': ('#f0983a', 0.6),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor

# ===================================================================== the plan =====================================================================
# -y is the front. Inside x runs from -3 to 3.4 and y from -3 to 2.2; the hall is on the left, the garden behind the house.
GX0, GX1, GY0, GY1 = -4.4, 3.4, -3.0, 3.6
G0, G1, GR, FZ = 0.25, 0.5, 1.9, 2.1            # underside and top of the foundation, the top of the soil, the floor
BY, LX, TH = 2.2, -3.0, 0.16                    # the faces of the back wall and the left one, and how thick each layer is
WT, WY0 = 4.55, -1.6                            # the top of the walls, and how far the left one comes to the front
OUT = -(2 * TH + 0.006)                         # the outside of a wall, seen from its face
ZF, ZL = FZ + GAP, 2.08 + GAP                   # what stands on the floor, and on the lawn or in the hall
WIN = (-1.0, 0.5, FZ + 0.95, FZ + 2.05)
DOOR = (0.72, 1.6, FZ + 0.006, FZ + 1.85)
BACK, LEFT = R.Wall('x', BY), R.Wall('y', LX)
FLOOR, YARD, SOIL, SLAB = {}, {}, {}, {}
ZR = ZF + 0.04 + GAP                            # what floats on the sea, which is a rug
SX, SY = 0.35, 0.05                             # the middle of the ship
DECK = ZR + 0.86 + GAP                          # what stands on its deck, which is the duvet
FX0, FY1 = LX - 2 * TH - 0.012, BY + 2 * TH + 0.012


def on(host, name, m, c, half, h, look, turn=0.0, **k):
    k.setdefault('gap', GAP)
    return K.thing(B, name, m, c, half, h, look, host, turn, **k)


def stand(name, m, x, y, half, h, look, turn=0.0, reg=None, **k):
    """Something on the floor, or on the lawn or in the hall (reg=YARD)."""
    return on(R.host_at(reg or FLOOR, x, y), name, m, V(x, y, ZL if reg is YARD else ZF), half, h, look, turn, **k)


def pet(name, kind, x, y, turn=0.0, k=1.0, reg=None, z=None, host=None, **kw):
    return R.pet(B, name, kind, V(x, y, z if z is not None else ZL if reg is YARD else ZF), turn, k, host or R.host_at(reg or FLOOR, x, y), **kw)


def _mesh(q):
    me = bpy.data.meshes.new('tmp')
    q.bm.to_mesh(me)
    q.bm.free()
    return me


def write(p, m, s, g, o, h, depth=0.006, fat=0.003, spacing=1.05, d=-Y):
    """Lettering on a thing() that stands in the frame g."""
    return decal(deco(p, m, K.letters(Shape(), s, g @ facing(V(*o), d), h, depth, fat, spacing, curve=2)))


def patch(p, k, s=1):
    """A pirate's eye patch, on a person's own scale k."""
    c = V(0, 0.0, 0.645) * k
    q = Shape().blob(V(s * 0.032, -0.078, 0.636) * k, (0.025 * k, 0.012 * k, 0.024 * k), seg=10, rings=6)
    K.torus(q, c, 0.083 * k, 0.006 * k, axis=V(s * 0.25, 0, 1), seg=20, ring=5)
    deco(p, 'black', q)


# ===================================================================== the ground =====================================================================
def ground():
    SLAB.update(R.slabs(B, 'slab', (GX0, -0.5, GX1), (GY0, 0.3, GY1), G0, G1))
    lo = G1 + 0.006
    fx, bxm = -1.9, -0.45
    hole = lambda u0, u1: (u0, u1, 0.62, 1.78)  # noqa: E731
    for nm, x0, x1, y0, y1, dn in (('fl', GX0, fx, GY0, -0.9, (0, hole(0.55, 2.05))), ('fr', fx, GX1, GY0, -0.9, (0, hole(0.55, 4.7))), ('ml', GX0, -2.3, -0.9, 0.9, None), ('mr', 2.3, GX1, -0.9, 0.9, None),
                                   ('bl', GX0, bxm, 0.9, GY1, (2, hole(0.6, 3.25))), ('br', bxm, GX1, 0.9, GY1, (2, hole(0.6, 3.15)))):
        a, b = x0 + 0.004 * (x0 > GX0), x1 - 0.004 * (x1 < GX1)
        c, d = y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < GY1)
        f = Fine()
        if dn:
            K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], dn[0], lo, GR, *dn[1], 0.86, step=0.045, even=True)
        else:
            bx(a, b, c, d, lo, GR, 0.3, f)
        p = part('soil', 'soil', f)
        SOIL[x0, x1, y0, y1] = p
        for xo, s in ((GX0, -1), (GX1, 1)):
            if xo in (x0, x1):
                K.soil_face(B, p, V(xo, c if s > 0 else d, 0), Y * s, d - c, X * s, lo, GR, RND, stones=('rock',))
                ym = (c + d) / 2
                e = 0.55 if d - c > 2 else 0.35
                scr(p, V(xo, ym + e, 1.2), X * s, True)
                scr(p, V(xo, ym - e, 1.2), X * s, min_cx=0.2)
        for yo, s in ((GY0, -1), (GY1, 1)):
            if yo in (y0, y1):
                u0, u1 = dn[1][:2]
                o = V(a if s < 0 else b, yo, 0)
                K.soil_face(B, p, o, X * -s, b - a, Y * s, lo, GR, RND, skip=lambda u, z: u0 - 0.15 < u < u1 + 0.15, stones=('rock',))
                scr(p, o + X * -s * 0.3 + Z * 1.2, Y * s, min_cx=0.1)
                if b - a - u1 > 0.5:
                    scr(p, o + X * -s * (u1 + 0.32) + Z * 1.2, Y * s, min_cx=0.3)
        if x1 - x0 > 2.4:
            for k in (0.25, 0.75):
                u, v = x0 + (x1 - x0) * k, (y0 + y1) / 2
                anchor(R.host_at(SLAB, u, v), V(u, v, G1), Z)
    # somebody's bones in the right-hand face, much older than the house
    q = Shape()
    o = V(GX1 + 0.004, -0.1, 1.25)
    q.blob(o + V(0, -0.42, 0.18), (0.02, 0.17, 0.1), seg=14, rings=7).blob(o + V(0, -0.58, 0.13), (0.018, 0.09, 0.05), seg=10, rings=6)
    q.tube(*K.flowing([o + V(0, -0.27, 0.16), o + V(0, 0.0, 0.26), o + V(0, 0.3, 0.12), o + V(0, 0.62, -0.05)], [0.026, 0.03, 0.022, 0.008], 4), seg=6)
    for i in range(6):
        u = -0.1 + 0.07 * i
        q.tube([o + V(0, u, 0.24 - 0.03 * i), o + V(0.01, u - 0.05, 0.08), o + V(0, u + 0.0, -0.06 + 0.012 * i)], [0.012, 0.012, 0.005], seg=5)
    mr = R.host_at(SOIL, 3, 0)
    decal(deco(mr, 'pale', q))
    decal(deco(mr, 'soil_b', Shape().blob(o + V(0.012, -0.45, 0.2), (0.014, 0.028, 0.028), seg=9, rings=5)))
    # ----- the floor: boards, in nine pieces
    for y0, y1, xs in ((GY0, -1.0, (FX0, -1.2, 1.3, GX1)), (-1.0, 1.18, (FX0, -1.0, 1.3, GX1)), (1.18, FY1, (FX0, -1.5, 1.4, GX1))):
        for x0, x1 in zip(xs, xs[1:]):
            a, b = x0 + 0.004 * (x0 > FX0), x1 - 0.004 * (x1 < GX1)
            c, d = y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < FY1)
            t = part('floor', 'joint', bx(a, b, c, d, GR + 0.006, FZ, 0.45), bev=0.008)
            FLOOR[x0, x1, y0, y1] = t
            R.planks(B, t, (a + 0.008, b - 0.008, c + 0.008, d - 0.008), FZ, ('floor', 'floor_b', 'floor_c'), 0.2)
            q = Shape()
            if y0 == GY0:
                q.box(V(a + 0.01, GY0 - 0.012, FZ - 0.05), V(b - 0.01, GY0 + 0.02, FZ + 0.001), 0.004)
                for u, mc in ((0.27, 0), (0.75, 0.12)):
                    scr(t, V(a + (b - a) * u, GY0, 1.99), -Y, not mc, mc)
            if x1 == GX1:
                q.box(V(GX1 - 0.02, c + 0.01, FZ - 0.05), V(GX1 + 0.012, d - 0.01, FZ + 0.001), 0.004)
                scr(t, V(GX1, (c + d) / 2 + 0.3, 1.99), X, True)
                scr(t, V(GX1, (c + d) / 2 - 0.4, 1.99), X, min_cx=0.2)
            if q.bm.verts:
                deco(t, 'oak_b', q)
            else:
                q.bm.free()
    for x, y in ((-3.0, -1.9), (0.0, -1.9), (2.4, -1.9), (-2.8, 0.2), (2.85, 0.2), (-2.4, 1.6), (0.0, 1.6), (2.4, 1.6)):
        anchor(R.host_at(SOIL, x, y), V(x, y, GR), Z)
    for x, mc in ((-0.72, 0), (0.94, 0.1)):
        scr(R.host_at(FLOOR, 0, 0), V(x, 1.02, FZ), Z, not mc, mc)
    # X marks the spot, under the sea and right over the chest
    t = R.host_at(FLOOR, 0, 0)
    q = Shape()
    for s in (-1, 1):
        K.bar(q, V(0.15 - 0.2, -0.2 * s, FZ + 0.004), V(0.15 + 0.2, 0.2 * s, FZ + 0.004), 0.07, 0.004, side=V(1, -s, 0))
    for k in range(6):
        q.box(V(-0.85 + 0.13 * k, 0.5 - 0.09 * k, FZ), V(-0.78 + 0.13 * k, 0.53 - 0.09 * k, FZ + 0.005), 0)
    decal(deco(t, 'red', q))
    # ----- the hall on the left: boards with a runner
    px1, ly0 = FX0 - 0.006, FY1 + 0.006
    for y0, y1 in ((GY0, -1.2), (-1.2, 0.7), (0.7, ly0)):
        c, d = y0 + 0.004 * (y0 > GY0), y1 - 0.004
        p = part('hall_floor', 'joint', bx(GX0, px1, c, d, GR + 0.006, 2.08, 0.4), bev=0.01)
        YARD[GX0, px1 + 0.01, y0, y1] = p
        R.planks(B, p, (GX0 + 0.008, px1 - 0.008, c + 0.008, d - 0.008), 2.08, ('oak', 'oak_b'), 0.16, seed=5)
        q, q2, q3 = Shape(), Shape(), Shape()
        q.box(V(GX0 + 0.14, c + 0.0, 2.08), V(px1 - 0.14, d - 0.0, 2.092), 0)
        for s in (GX0 + 0.19, px1 - 0.22):
            q2.box(V(s, c, 2.09), V(s + 0.03, d, 2.0945), 0)
        n = round((d - c) / 0.32)
        for i in range(n):
            v = c + (i + 0.5) * (d - c) / n
            xm = (GX0 + px1) / 2
            R.quad(q3, [V(xm - 0.12, v, 2.0945), V(xm, v - 0.11, 2.0945), V(xm + 0.12, v, 2.0945), V(xm, v + 0.11, 2.0945)], Z)
        decal(deco(p, 'duvet', q))
        decal(deco(p, 'yellow', q2))
        decal(deco(p, 'yellow', q3))
        ym = (y0 + y1) / 2
        scr(p, V(GX0, ym + 0.45, 1.99), -X, True)
        scr(p, V(GX0, ym - 0.45, 1.99), -X, min_cx=0.2)
        if y0 == GY0:
            scr(p, V((GX0 + px1) / 2, GY0, 1.99), -Y, min_cx=0.1)
    # ----- grass behind the house
    for x0, x1 in ((GX0, -1.7), (-1.7, 1.2), (1.2, GX1)):
        a, b = x0 + 0.004 * (x0 > GX0), x1 - 0.004 * (x1 < GX1)
        p = part('lawn', 'grass', bx(a, b, ly0, GY1, GR + 0.006, 2.08, 0.35), bev=0.02)
        YARD[x0, x1, ly0 - 0.01, GY1] = p
        g1, g2 = Shape(), Shape()
        pts = [V(RND.uniform(a + 0.08, b - 0.08), ly0 + (GY1 - ly0) * RND.random() ** 0.8 * 0.95, 2.08) for _ in range(36)]
        K.tufts(g1, pts[:18], RND, (0.05, 0.11), 5, 0.012)
        K.tufts(g2, pts[18:], RND, (0.05, 0.11), 5, 0.012)
        deco(p, 'grass_b', g1)
        deco(p, 'leaf', g2)
        for u, mc in ((0.27, 0), (0.75, 0.15)):
            scr(p, V(a + (b - a) * u, GY1, 1.99), Y, not mc, mc)
        if x1 == GX1:
            scr(p, V(GX1, 3.1, 1.99), X, min_cx=0.25)
    for x, y in ((-3.9, -2.2), (-3.9, 0.0), (-3.9, 3.1), (-0.8, 3.1), (2.3, 3.1)):
        anchor(R.host_at(SOIL, x, y), V(x, y, GR), Z)


# ===================================================================== under the ground =====================================================================
def monster(d, m, k=1.0, eyes=2, at=(0, 0, 0), arms=((-0.2, -0.12, 0.3), (0.2, -0.12, 0.3)), up=0.0, horns=True, body=True):
    """A friendly monster looking to -y, 0.8 high for k = 1. up: how far it looks up, in degrees."""
    M = Matrix.Translation(V(*at)) @ Matrix.Scale(k, 4)
    H = M @ Matrix.Translation((0, 0, 0.5)) @ Matrix.Rotation(math.radians(-up), 4, 'X')
    if body:
        d(m, lambda q: into(q, lambda s: K.blend(s, [(V(0, 0, 0.24), (0.19, 0.155, 0.23)), (V(0, 0, 0.5), (0.2, 0.16, 0.18))], 0.045), M))
        d(m, lambda q: into(q, lambda s: [s.blob(V(e * 0.1, -0.09, 0.03), (0.075, 0.11, 0.045), seg=9, rings=5) for e in (-1, 1)], M))
    d(m, lambda q: into(q, lambda s: [s.tube([V(e * 0.15, 0, 0.42), (V(e * 0.15, 0, 0.42) + V(*a)) / 2 + V(e * 0.05, 0, -0.03), V(*a)], [0.05, 0.045, 0.04], seg=7).blob(V(*a), (0.05,) * 3, seg=8, rings=5) for e, a in zip((-1, 1), arms)], M))
    d(m, lambda q: into(q, lambda s: [s.cyl(V(0.13 * math.sin(a), 0.03, 0.12 * math.cos(a) + 0.06), 0.03, 0.12, axis=V(math.sin(a), 0, math.cos(a)), r2=0.004, seg=6) for a in (-1.9, -1.2, 1.2, 1.9)], H))
    if horns:
        d('cream', lambda q: into(q, lambda s: [s.tube([V(e * 0.09, 0, 0.13), V(e * 0.14, 0, 0.21), V(e * 0.12, -0.01, 0.28)], [0.035, 0.026, 0.004], seg=8) for e in (-1, 1)], H))
    es = {1: ((0, 0.075),), 2: ((-0.065, 0.045), (0.065, 0.045)), 3: ((-0.095, 0.02), (0, 0.08), (0.095, 0.02))}[eyes]
    r = 0.075 if eyes == 1 else 0.05
    d('white', lambda q: into(q, lambda s: [s.blob(V(a, -0.135, b), (r, 0.04, r), seg=12, rings=7) for a, b in es], H))
    d('black', lambda q: into(q, lambda s: [s.blob(V(a, -0.172, b + 0.004), (r * 0.45, 0.012, r * 0.5), seg=9, rings=5) for a, b in es], H))
    d('dark', lambda q: into(q, lambda s: s.blob(V(0, -0.145, -0.06), (0.075, 0.03, 0.026), seg=12, rings=6), H))
    d('white', lambda q: into(q, lambda s: [s.cyl(V(e * 0.035, -0.172, -0.046), 0.013, 0.03, axis=-Z, r2=0.002, seg=5) for e in (-1, 1)], H))
    return H


def dens():
    """Everybody who sleeps, or doesn't, under a bedroom."""
    zf = 0.632
    y = GY0 + 0.24
    # ----- the monsters' own bedroom: the little one is afraid that there's a human over its bed
    fr, x0 = R.host_at(SOIL, 2, -2), -1.896
    p, g, d = K.den(B, fr, 'monster_night_light', 'oak_b', V(x0 + 0.86, y, zf), 0.19, 0.2, lambda q: q.box(V(-0.16, -0.14, 0), V(0.16, 0.12, 0.3), 0.012), 0, 0.62, GAP)
    d('cream', lambda q: q.cyl(V(0, 0, 0.36), 0.04, 0.12, seg=10))
    d('lamp', lambda q: q.blob(V(0, 0, 0.44), (0.14, 0.14, 0.1), seg=16, rings=8))
    d('red', lambda q: [q.blob(V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.49), (0.028, 0.028, 0.02), seg=7, rings=5) for a in (0.4, 1.7, 3.0, 4.2, 5.4)])

    def bed(q):
        q.box(V(-0.5, -0.22, 0.05), V(0.5, 0.2, 0.2), 0.02).box(V(-0.56, -0.22, 0), V(-0.5, 0.2, 0.66), 0.03).box(V(0.5, -0.22, 0), V(0.56, 0.2, 0.36), 0.03)
    p, g, d = K.den(B, fr, 'monster_bed', 'plum', V(x0 + 1.68, y, zf), 0.56, 0.2, bed, 0, 0.86, GAP)
    d('white', lambda q: K.pillow(q, V(-0.33, 0.06, 0.33), (0.3, 0.38, 0.24), Matrix.Rotation(-0.5, 4, 'Y'), n=9))
    monster(d, 'fur', 0.72, 3, (-0.2, 0.03, 0.2), ((-0.13, -0.17, 0.33), (0.13, -0.17, 0.33)), 14)
    d('yellow', lambda q: K.pillow(q, V(0.14, 0.0, 0.27), (0.76, 0.46, 0.24), n=13))
    d('orange', lambda q: [q.blob(V(a, b, 0.37 - 0.05 * abs(a - 0.14)), (0.045, 0.045, 0.012), seg=10, rings=4) for a, b in ((0.0, -0.1), (0.18, 0.05), (0.34, -0.08), (0.05, 0.1))])
    # its cuddly human
    d('skin', lambda q: q.blob(V(-0.2, -0.17, 0.52), (0.045, 0.042, 0.048), seg=10, rings=7))
    d('hair', lambda q: q.blob(V(-0.2, -0.155, 0.54), (0.047, 0.043, 0.04), seg=9, rings=6))
    d('blue', lambda q: q.box(V(-0.24, -0.2, 0.36), V(-0.16, -0.15, 0.48), 0.015))
    # mother reads the bedtime story, father has a look
    p, g, d = K.den(B, fr, 'monster_mother', 'fur_b', V(x0 + 2.62, y, zf), 0.25, 0.2, lambda q: q.blob(V(0, 0.04, 0.2), (0.2, 0.16, 0.2), seg=14, rings=9), 12, 1.0, GAP)
    monster(d, 'fur_b', 1.05, 2, (0, 0.05, 0.02), ((-0.17, -0.17, 0.33), (0.17, -0.17, 0.33)))
    d('red', lambda q: [q.box(V(s * 0.125 - 0.12, -0.225, 0.26), V(s * 0.125 + 0.12, -0.2, 0.52), 0.006, Matrix.Translation((0, 0, 0))) for s in (-1, 1)])
    for s, u in (('MENSEN', 0.44), ('BESTAAN', 0.375), ('NIET', 0.31)):
        write(p, 'cream', s, g, (0, -0.226, u), 0.052)
    p, g, d = K.den(B, fr, 'monster_father', 'oak', V(x0 + 3.42, y, zf), 0.24, 0.19, lambda q: [q.box(V(s * 0.15 - 0.025, e * 0.11 - 0.025, 0), V(s * 0.15 + 0.025, e * 0.11 + 0.025, 0.21), 0.004) for s in (-1, 1) for e in (-1, 1)] and q.box(V(-0.2, -0.16, 0.2), V(0.2, 0.15, 0.24), 0.01), -10, 1.06, GAP)
    monster(d, 'blue', 0.98, 1, (0, 0, 0.24), ((-0.2, -0.1, 0.2), (0.17, -0.16, 0.62)), 34, False)
    d('red', lambda q: q.cyl(V(0.165, -0.17, 0.87), 0.028, 0.16, axis=V(0, -0.2, 1), seg=10))
    d('lamp', lambda q: q.cyl(V(0.165, -0.19, 0.97), 0.045, 0.05, axis=V(0, -0.2, 1), r2=0.055, seg=12))
    p, g, d = K.den(B, fr, 'monster_toys', 'oak', V(x0 + 4.18, y, zf), 0.24, 0.17, lambda q: q.box(V(-0.24, -0.15, 0), V(0.24, 0.14, 0.3), 0.012), 0, 0.62, GAP)
    write(p, 'cream', 'MENSJES', g, (0, -0.151, 0.21), 0.07)
    for a, b, h, m, hr, t in ((-0.14, 0.0, 0.42, 'red', 'hair', -0.25), (0.02, 0.03, 0.46, 'green', 'hair_b', 0.05), (0.16, -0.02, 0.4, 'yellow', 'dark', 0.3)):
        T = Matrix.Translation(V(a, b, h)) @ Matrix.Rotation(t, 4, 'Y')
        d(m, lambda q: into(q, lambda s: s.box(V(-0.045, -0.03, -0.14), V(0.045, 0.03, -0.03), 0.012), T))
        d('skin', lambda q: into(q, lambda s: s.blob(V(0, 0, 0.02), (0.044, 0.042, 0.048), seg=9, rings=6), T))
        d(hr, lambda q: into(q, lambda s: s.blob(V(0, 0.014, 0.038), (0.047, 0.042, 0.04), seg=9, rings=6), T))
    # wallpaper and a family portrait on their back wall
    yb = GY0 + 0.835
    q, q2 = Shape(), Shape()
    for i in range(18):
        for j in range(3):
            u, w = x0 + 0.95 + 0.2 * i + 0.1 * (j % 2), 0.95 + 0.26 * j
            if not (x0 + 1.9 < u < x0 + 2.4 and w > 1.1):
                R.star(q, V(u, yb, w), X, -Y, 0.035)
    decal(deco(fr, 'star', q))
    q2.box(V(x0 + 1.94, yb - 0.03, 1.2), V(x0 + 2.34, yb + 0.02, 1.56), 0.012)
    deco(fr, 'brass', q2)
    decal(deco(fr, 'cream', Shape().box(V(x0 + 1.98, yb - 0.036, 1.24), V(x0 + 2.3, yb - 0.03, 1.52), 0)))
    decal(deco(fr, 'fur_b', Shape().blob(V(x0 + 2.14, yb - 0.036, 1.33), (0.09, 0.01, 0.1), seg=14, rings=8)))
    decal(deco(fr, 'white', Shape().blob(V(x0 + 2.14, yb - 0.045, 1.38), (0.04, 0.008, 0.04), seg=12, rings=6)))
    decal(deco(fr, 'black', Shape().blob(V(x0 + 2.14, yb - 0.052, 1.38), (0.018, 0.005, 0.018), seg=9, rings=5)))
    # ----- the bank of the tooth mouse
    fl, x0 = R.host_at(SOIL, -3, -2), GX0
    p, g, d = K.den(B, fl, 'tooth_bank', 'oak', V(x0 + 0.95, y, zf), 0.36, 0.17, lambda q: q.box(V(-0.36, -0.17, 0), V(0.36, 0.0, 0.36), 0.015).box(V(-0.38, -0.19, 0.36), V(0.38, 0.02, 0.4), 0.01), 0, 0.98, GAP)
    body, bits, H = R.critter('mouse', ((-0.14, -0.13, 0.25), (0.14, -0.13, 0.25)), False)
    M = Matrix.Translation((0, 0.12, 0.2)) @ Matrix.Scale(0.95, 4)
    d('mouse', lambda q: into(q, body, M))
    bits(lambda m, fn, *a: d(m, lambda q: into(q, fn, M)))
    d('green', lambda q: into(q, lambda s: s.cyl(V(0, -0.045, 0.07), 0.112, 0.02, axis=V(0, -0.2, 1), seg=16).cyl(V(0, -0.1, 0.055), 0.1, 0.012, axis=V(0, -0.25, 1), seg=14), M @ H))
    d('brass', lambda q: [q.box(V(a - 0.012, -0.16, 0.4), V(a + 0.012, -0.14, 0.9), 0.003) for a in (-0.34, -0.2, 0.2, 0.34)] and q.box(V(-0.36, -0.17, 0.86), V(0.36, -0.13, 0.98), 0.008))
    write(p, 'dark', 'TANDENBANK', g, (0, -0.171, 0.92), 0.075)
    write(p, 'cream', 'KIES EN CO', g, (0, -0.171, 0.29), 0.06)
    p, g, d = K.den(B, fl, 'tooth_savings', 'brass', V(x0 + 1.72, y, zf), 0.22, 0.17, lambda q: [q.cyl(V(-0.12 + 0.012 * (k % 3), -0.09, 0.014 + 0.025 * k), 0.065, 0.022, seg=16) for k in range(9)] and [q.cyl(V(0.12, -0.02 + 0.008 * (k % 2), 0.014 + 0.025 * k), 0.065, 0.022, seg=12) for k in range(5)] and q.box(V(-0.17, -0.2, 0.0), V(0.17, -0.17, 0.02)), 0, 0.6, GAP)

    def tooth(q, c, k=1.0, t=0.0):
        into(q, lambda s: s.blob(V(0, 0, 0.055), (0.05, 0.04, 0.04), seg=7, rings=5).cyl(V(-0.024, 0, 0.018), 0.022, 0.05, axis=V(-0.2, 0, -1), r2=0.008, seg=5).cyl(V(0.024, 0, 0.018), 0.022, 0.05, axis=V(0.2, 0, -1), r2=0.008, seg=5), Matrix.Translation(V(*c)) @ Matrix.Rotation(t, 4, 'Y') @ Matrix.Scale(k, 4))
    r = random.Random(3)
    d('white', lambda q: [tooth(q, (r.uniform(-0.15, 0.17), r.uniform(0.0, 0.14), 0.02 + 0.08 * (k // 7)), 1.2, r.uniform(-1.2, 1.2)) for k in range(18)] and tooth(q, (0.12, -0.02, 0.17), 1.7))
    # ----- at the back: the sheep can stop, for nobody is counting them
    y, bl, br = GY1 - 0.24, R.host_at(SOIL, -2, 2), R.host_at(SOIL, 2, 2)
    x1 = -0.454

    def sheep(d, c, turn=0.0, num=None, p=None, g=None):
        T = Matrix.Translation(V(*c)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
        rr = random.Random(int(c[0] * 100))

        def wool(s):
            s.blob(V(0, 0.02, 0.26), (0.13, 0.12, 0.16), seg=12, rings=8)
            for _ in range(26):
                n = V(rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1)).normalized()
                s.blob(V(0, 0.02, 0.26) + V(n.x * 0.125, n.y * 0.115, n.z * 0.155), (0.05,) * 3, seg=7, rings=5)
            for a in (-0.04, 0.0, 0.04):
                s.blob(V(a, -0.03, 0.57), (0.04,) * 3, seg=7, rings=5)
        d('pale', lambda q: into(q, wool, T))
        d('dark', lambda q: into(q, lambda s: s.blob(V(0, -0.05, 0.47), (0.072, 0.075, 0.1), seg=12, rings=8).blob(V(-0.1, -0.02, 0.51), (0.05, 0.02, 0.026), seg=8, rings=5).blob(V(0.1, -0.02, 0.51), (0.05, 0.02, 0.026), seg=8, rings=5) and [s.tube([V(e * 0.06, -0.03, 0.12), V(e * 0.07, -0.13, 0.03)], [0.026, 0.024], seg=6).tube([V(e * 0.1, -0.05, 0.32), V(e * 0.13, -0.15, 0.3)], [0.024, 0.024], seg=6) for e in (-1, 1)], T))
        d('white', lambda q: into(q, lambda s: [s.blob(V(e * 0.03, -0.118, 0.5), (0.018, 0.01, 0.02), seg=8, rings=5) for e in (-1, 1)], T))
        d('black', lambda q: into(q, lambda s: [s.blob(V(e * 0.03, -0.128, 0.497), (0.008, 0.005, 0.009), seg=6, rings=4) for e in (-1, 1)], T))
        if num:
            d('red', lambda q: into(q, lambda s: s.cyl(V(0, -0.13, 0.27), 0.07, 0.03, axis=Y, seg=16), T))
            write(p, 'white', num, g @ Matrix.Translation((0, 0.12, 0)) @ Matrix.Translation((0, -0.12, 0)) @ T, (0, -0.146, 0.27), 0.055)
    p, g, d = K.den(B, bl, 'sheep_97', 'oak', V(x1 - 0.98, y, zf), 0.25, 0.18, lambda q: q.cyl(V(0, 0.0, 0.06), 0.17, 0.12, seg=14), 172, 0.76, GAP)
    sheep(d, (0, 0.03, 0.09), 0, '97', p, g)
    d('white', lambda q: q.lathe([(0.03, 0), (0.04, 0.08), (0.0, 0.075)], V(0.13, -0.14, 0.39), seg=12))
    p, g, d = K.den(B, bl, 'sheep_card_game', 'green', V(x1 - 1.72, y, zf), 0.3, 0.2, lambda q: q.cyl(V(0, 0, 0.32), 0.28, 0.04, seg=26, bev=0.01), 180, 0.52, GAP)
    d('oak_b', lambda q: q.cyl(V(0, 0, 0.16), 0.045, 0.3, seg=10).cyl(V(0, 0, 0.02), 0.15, 0.04, seg=16))
    for a, b, t, m in ((-0.13, -0.1, 20, 'white'), (-0.05, -0.13, -8, 'white'), (0.04, -0.12, 14, 'red'), (0.14, -0.06, -25, 'white'), (0.0, 0.05, 40, 'red')):
        d(m, lambda q: q.box(V(-0.032, -0.045, 0.341), V(0.032, 0.045, 0.346), 0, at_(V(a, b, 0), t)))
    d('white', lambda q: q.lathe([(0.05, 0.34), (0.08, 0.4), (0.07, 0.48), (0.05, 0.5), (0.0, 0.5)], V(-0.05, 0.12, 0), seg=14).tube([V(0.02, 0.12, 0.43), V(0.1, 0.12, 0.47)], [0.018, 0.012], seg=6))
    p, g, d = K.den(B, bl, 'sheep_98', 'oak', V(x1 - 2.46, y, zf), 0.25, 0.18, lambda q: q.cyl(V(0, 0.0, 0.06), 0.17, 0.12, seg=14), 190, 0.76, GAP)
    sheep(d, (0, 0.03, 0.09), 0, '98', p, g)
    d('white', lambda q: [q.box(V(-0.032, -0.004, -0.045), V(0.032, 0.0, 0.045), 0, Matrix.Translation(V(-0.13, -0.15, 0.44)) @ Matrix.Rotation(a, 4, 'Y')) for a in (-0.5, 0, 0.5)])
    p, g, d = K.den(B, bl, 'sheep_sign', 'oak_b', V(x1 - 3.03, y + 0.02, zf), 0.17, 0.18, lambda q: q.box(V(-0.02, -0.02, 0), V(0.02, 0.02, 0.62), 0.004).box(V(-0.12, -0.12, 0), V(0.12, 0.1, 0.04), 0.01).box(V(-0.17, -0.045, 0.44), V(0.17, -0.02, 0.72), 0.008), 180, 0.74, GAP)
    write(p, 'cream', 'PAUZE', g, (0, -0.046, 0.63), 0.07)
    write(p, 'cream', '7 MIN', g, (0, -0.046, 0.52), 0.05)
    # ----- the mine where the sleeping sand comes from. Nobody has ever finished a shift
    x1 = GX1

    def heap(q):
        K.blend(q, [(V(0, 0.02, 0.1), (0.36, 0.2, 0.16)), (V(0.08, 0.04, 0.24), (0.2, 0.15, 0.14)), (V(0.05, 0.05, 0.36), (0.1, 0.09, 0.1))], 0.045)
    p, g, d = K.den(B, br, 'sand_mine', 'sand', V(x1 - 1.06, y, zf), 0.34, 0.18, heap, 180, 0.62, GAP)
    d('oak', lambda q: q.box(V(-0.3, -0.16, 0.3), V(0.04, -0.13, 0.52), 0.008, Matrix.Rotation(-0.08, 4, 'Y')).box(V(-0.15, -0.14, 0), V(-0.11, -0.12, 0.34), 0.004))
    write(p, 'cream', 'SLAAP-', g @ Matrix.Rotation(-0.08, 4, 'Y'), (-0.13, -0.161, 0.46), 0.055)
    write(p, 'cream', 'ZAND', g @ Matrix.Rotation(-0.08, 4, 'Y'), (-0.13, -0.161, 0.37), 0.055)
    p, g, d = K.den(B, br, 'mine_cart', 'iron', V(x1 - 1.82, y, zf), 0.27, 0.23, lambda q: q.prism([V(-0.2, -0.17, 0.12), V(0.2, -0.17, 0.12), V(0.27, -0.17, 0.36), V(-0.27, -0.17, 0.36)], Y * 0.32, 0.012), 180, 0.6, GAP)
    d('steel', lambda q: [q.cyl(V(a, b, 0.07), 0.07, 0.03, axis=Y, seg=16) for a in (-0.13, 0.13) for b in (-0.15, 0.13)])
    d('sand', lambda q: q.blob(V(0, -0.01, 0.35), (0.24, 0.145, 0.09), seg=16, rings=7))
    d('oak_b', lambda q: [q.box(V(-0.36, b - 0.015, -0.002), V(0.36, b + 0.015, 0.012)) for b in (-0.15, 0.13)])
    d('mole', lambda q: K.blend(q, [(V(0.06, 0, 0.44), (0.15, 0.1, 0.085)), (V(-0.11, -0.04, 0.45), (0.085, 0.08, 0.075)), (V(-0.19, -0.07, 0.43), (0.045, 0.035, 0.03))], 0.035))
    d('pink', lambda q: q.blob(V(-0.235, -0.085, 0.43), (0.018, 0.016, 0.016), seg=7, rings=5))
    d('yellow', lambda q: q.blob(V(-0.09, -0.03, 0.5), (0.085, 0.08, 0.055), seg=14, rings=7))
    d('lamp', lambda q: q.cyl(V(-0.13, -0.105, 0.515), 0.024, 0.02, axis=V(-0.3, -1, 0.2), seg=10))
    p, g, d = R.in_den(B, br, 'sleepy_miner', 'mole', V(x1 - 2.62, y, zf), 0.2, 188, 0.92, arms=((-0.1, -0.13, 0.3), (0.12, -0.13, 0.33)), eyes='shut', belly='orange', look_=20, nod=22)
    d('yellow', lambda q: into(q, lambda s: s.blob(V(0, 0.01, 0.05), (0.115, 0.108, 0.07), seg=14, rings=7), R.critter('mole', nod=22, turn=20)[2]))
    d('oak', lambda q: q.cyl(V(0.12, -0.14, 0.22), 0.014, 0.44, seg=7))
    d('steel', lambda q: q.tube([V(-0.05, -0.14, 0.4), V(0.12, -0.14, 0.45), V(0.29, -0.14, 0.4)], [0.006, 0.026, 0.006], seg=6))


def treasure():
    """What's right under the X."""
    z = G1 + GAP
    n = lambda x, y=0: R.host_at(SLAB, x, y)  # noqa: E731
    c = V(0.15, -0.1, z)
    f = Fine()
    g = at_(c, -8)
    f.px.box(V(-0.55, -0.34, 0), V(0.55, 0.34, 0.75), 0, g)
    f.look(lambda q: into(q, lambda s: s.box(V(-0.55, -0.34, 0.02), V(0.55, 0.34, 0.5), 0.02), g))
    p = part('treasure_chest', 'oak_b', f)
    d = lambda m, fn, paint=False: deco(p, m, into(Shape(), fn, g))  # noqa: E731
    d('oak_b', lambda q: q.box(V(-0.55, 0.32, 0.48), V(0.55, 0.38, 0.98), 0.02))
    d('brass', lambda q: [q.box(V(a - 0.04, -0.355, 0.0), V(a + 0.04, 0.35, 0.03)).box(V(a - 0.04, -0.355, 0.0), V(a + 0.04, -0.335, 0.51), 0.004).box(V(a - 0.04, 0.305, 0.48), V(a + 0.04, 0.325, 0.99), 0.004) for a in (-0.38, 0.38)] and q.box(V(-0.08, -0.36, 0.34), V(0.08, -0.335, 0.52), 0.01))
    r = random.Random(6)
    d('brass', lambda q: [q.cyl(V(r.uniform(-0.46, 0.46), r.uniform(-0.27, 0.27), 0.5 + 0.06 * r.random()), 0.075, 0.018, axis=V(r.gauss(0, 0.5), r.gauss(0, 0.5), 1), seg=14) for _ in range(46)])
    d('oak_b', lambda q: q.box(V(-0.5, -0.3, 0.4), V(0.5, 0.3, 0.505)))
    for a, b, m, k in ((-0.25, 0.05, 'red', 0.07), (0.1, -0.12, 'green', 0.06), (0.32, 0.08, 'blue', 0.065), (-0.02, 0.14, 'plum', 0.055)):
        d(m, lambda q: q.cyl(V(a, b, 0.6), 0.01, 0.06, r2=k, seg=8, smooth=False).cyl(V(a, b, 0.645), k, 0.03, r2=k * 0.7, seg=8, smooth=False))
    decal(deco(p, 'cream', K.letters(Shape(), 'CHOCO', g @ facing(V(0, -0.342, 0.2), -Y), 0.12, 0.006, 0.004)))
    scr(p, g @ V(-0.2, 0, 0.75), Z, True)
    scr(p, g @ V(0.3, 0, 0.75), Z, min_cx=0.1)
    for a in (-0.3, 0.3):
        anchor(n(0.15 + a, -0.1), V(0.15 + a, -0.1, G1), Z)
    # every sock that ever went missing: always one of the two
    p, d = on(n(-1.3), 'single_socks', 'card', V(-1.3, 0.0, z), (0.36, 0.3), 0.6, lambda q: q.box(V(-0.36, -0.3, 0), V(0.36, 0.3, 0.4), 0.01), 10)
    write(p, 'dark', 'ENKELE', at_(V(-1.3, 0, z), 10), (0, -0.301, 0.27), 0.1)
    write(p, 'dark', 'SOKKEN', at_(V(-1.3, 0, z), 10), (0, -0.301, 0.13), 0.1)
    for k, m in enumerate(('red', 'yellow', 'blue', 'green', 'pink', 'plum', 'orange')):
        a, b = 0.2 * math.cos(k * 0.9), 0.16 * math.sin(k * 0.9)
        d(m, lambda q: q.tube([V(a, b, 0.36), V(a * 1.1, b * 1.1, 0.5), V(a * 1.3 + 0.03, b * 1.2, 0.55), V(a * 1.5 + 0.08, b * 1.3, 0.5)], [0.055, 0.055, 0.055, 0.04], seg=8))
    # and something to look forward to
    p, d = on(n(1.4), 'time_capsule', 'steel', V(1.5, 0.1, z), (0.3, 0.2), 0.42, lambda q: q.cyl(V(0, 0, 0.21), 0.17, 0.5, axis=X, seg=22).blob(V(-0.25, 0, 0.21), (0.1, 0.17, 0.17), seg=16, rings=9).blob(V(0.25, 0, 0.21), (0.1, 0.17, 0.17), seg=16, rings=9), -12)
    d('red', lambda q: [q.cyl(V(a, 0, 0.21), 0.178, 0.04, axis=X, seg=22) for a in (-0.2, 0.2)] and q.box(V(-0.2, -0.17, 0), V(0.2, 0.17, 0.05), 0.01))
    write(p, 'dark', 'OPEN IN 2077', at_(V(1.5, 0.1, z), -12), (0, -0.172, 0.21), 0.05)
    # the water pipe behind it all, with a drip
    f = solid(V(-2.2, 0.56, 0.62), V(2.2, 0.86, 0.9), lambda q: q.cyl(V(0, 0.71, 0.76), 0.08, 4.4, axis=X, seg=16))
    p = part('water_pipe', 'terra', f)
    deco(p, 'iron', Shape().cyl(V(-1.2, 0.71, 0.76), 0.11, 0.09, axis=X, seg=16).cyl(V(1.1, 0.71, 0.76), 0.11, 0.09, axis=X, seg=16).box(V(-1.7, 0.61, 0.5), V(-1.6, 0.81, 0.7), 0.01).box(V(1.6, 0.61, 0.5), V(1.7, 0.81, 0.7), 0.01))
    deco(p, 'towel', Shape().cyl(V(0.35, 0.71, 0.76), 0.095, 0.16, axis=X, seg=14))
    for x, mc in ((-0.6, 0), (0.75, 0.2)):
        scr(p, V(x, 0.71, 0.9), Z, not mc, mc)


# ===================================================================== the house =====================================================================
def walls():
    z0 = FZ + 0.006
    P, F = {}, {}
    for nm, u0, u1, hole in (('a', LX + 0.006, -1.72 - 0.004, None), ('b', -1.72, 1.3, WIN), ('c', 1.304, GX1, None)):
        P[nm] = BACK.slab(B, 'wall', 'wall', u0, u1, -TH, 0, z0, WT, hole)
    for nm, u0, u1, hole in (('d', WY0, 0.15 - 0.004, None), ('e', 0.15, BY + TH, DOOR)):
        P[nm] = LEFT.slab(B, 'wall', 'wall', u0, u1, -TH, 0, z0, WT, hole)
    spans = {'a': (BACK, LX + 0.02, -1.73, None), 'b': (BACK, -1.715, 1.295, WIN), 'c': (BACK, 1.31, GX1 - 0.01, None), 'd': (LEFT, WY0 + 0.01, 0.14, None), 'e': (LEFT, 0.155, BY - 0.01, DOOR)}
    r = random.Random(3)
    for nm, (w, u0, u1, hole) in spans.items():
        # glow-in-the-dark stars on the wallpaper, over wide bands
        w.stripes(B, P[nm], 'wall_b', u0, u1, z0 + 0.16, WT - 0.1, 0.2, 0.4, hole)
        q = Shape()
        for _ in range(round((u1 - u0) * 9)):
            u, z = r.uniform(u0 + 0.08, u1 - 0.08), r.uniform(FZ + 0.4, WT - 0.18)
            if hole and hole[0] - 0.15 < u < hole[1] + 0.15 and hole[2] - 0.15 < z < hole[3] + 0.15:
                continue
            R.star(q, w.at(u, 0.004, z), w.ex, w.n, r.choice((0.03, 0.04, 0.055)))
        decal(deco(P[nm], 'star', q))
        q = Shape()
        for a, b in ([(u0, hole[0] - 0.09), (hole[1] + 0.09, u1)] if hole is DOOR else [(u0, u1)]):
            w.box(q, a, b, -0.01, 0.028, FZ + 0.01, FZ + 0.16, 0.006)
        w.box(q, u0, u1, -0.01, 0.035, WT - 0.1, WT, 0.01)
        deco(P[nm], 'white', q)
    # ----- the outer layer: boards on the garden side, wallpaper and panelling in the hall
    d0, d1 = OUT, -TH - 0.006
    for nm, w, u0, u1, hole in (('a', BACK, LX - TH, -1.5 - 0.004, None), ('b', BACK, -1.5, 1.6, WIN), ('c', BACK, 1.604, GX1, None), ('d', LEFT, WY0, -0.1 - 0.004, None), ('e', LEFT, -0.1, BY - OUT, DOOR)):
        back = w is BACK
        F[nm] = p = w.slab(B, 'outer_wall' if back else 'hall_wall', 'siding' if back else 'hall', u0, u1, d0, d1, z0, WT, hole)
        if back:
            o = w.at(u1, OUT, 0)
            sk = (lambda u, z, u1=u1, h=hole: h[0] - 0.12 < u1 - u < h[1] + 0.12 and h[2] - 0.04 < z < h[3] + 0.04) if hole else None
            R.masonry(B, p, o, -X, u1 - u0, Y, z0, WT, 0.75, 0.16, ('siding_b',), 'seam', 0.4, sk, 0.012, ord(nm))
        else:
            w.stripes(B, p, 'hall_b', u0 + 0.01, u1 - 0.01, FZ + 0.95, WT - 0.08, 0.1, 0.2, hole, 0, OUT, True)
            q = Shape()
            for a, b in ([(u0, hole[0] - 0.09), (hole[1] + 0.09, u1)] if hole else [(u0, u1)]):
                w.box(q, a, b, OUT - 0.02, OUT + 0.01, FZ + 0.01, FZ + 0.86, 0.004)
                w.box(q, a, b, OUT - 0.045, OUT + 0.01, FZ + 0.86, FZ + 0.92, 0.012)
                n = max(1, round((b - a) / 0.42))
                for i in range(n):
                    s, e = a + (b - a) * i / n + 0.05, a + (b - a) * (i + 1) / n - 0.05
                    w.box(q, s, e, OUT - 0.034, OUT + 0.01, FZ + 0.22, FZ + 0.76, 0.012)
            deco(p, 'white', q)
    for nm, u, z, mc in (('a', -2.9, 2.75, 0), ('a', -1.8, 4.2, 0), ('a', -2.9, 4.2, 0.2), ('b', -1.27, 4.2, 0), ('b', 1.25, 4.2, 0), ('b', 1.25, 2.6, 0.2), ('c', 3.15, 2.6, 0), ('c', 3.15, 4.15, 0.1), ('d', -1.35, 4.3, 0), ('d', -0.35, 4.2, 0.1), ('e', 2.25, 4.2, 0), ('e', 0.2, 4.2, 0.2)):
        w = BACK if nm in 'abc' else LEFT
        scr(F[nm], w.at(u, OUT, z), -w.n, not mc, mc)
    for nm, u, z in (('a', -2.4, 2.8), ('a', -2.5, 3.9), ('b', -1.3, 2.8), ('b', 0.95, 3.0), ('c', 1.95, 3.9), ('c', 2.9, 2.8), ('d', -1.2, 2.9), ('d', -0.55, 3.8), ('e', 0.42, 3.35), ('e', 1.95, 3.7)):
        w = BACK if nm in 'abc' else LEFT
        anchor(P[nm], w.at(u, -TH, z), -w.n, 0 if z < 3.2 else 0.15)
    # ----- a white ledge along the top
    z1 = WT + 0.006
    caps = {}
    for nm, a, b, c, d in (('a', LX + 0.085, 0.2 - 0.004, BY - 0.07, 2.61), ('b', 0.2, GX1 + 0.05, BY - 0.07, 2.61), ('c', LX - 0.42, LX + 0.081, WY0 - 0.06, 2.61)):
        caps[nm] = p = part('ledge', 'white', Fine().box(V(a, c, z1), V(b, d, z1 + 0.16), 0, step=0.4), bev=0.02)
        for t, mc in ((0.12, 0), (0.88, 0.1)):
            o = V(a + (b - a) * t, (c + d) / 2, z1 + 0.16) if nm != 'c' else V((a + b) / 2, c + (d - c) * t, z1 + 0.16)
            scr(p, o, Z, not mc, mc)
    for nm, u in (('a', -2.4), ('b', -0.6), ('c', 2.4)):
        anchor(P[nm], V(u, BY + 0.1, WT), Z)
    for nm, u in (('d', -0.9), ('e', 1.2)):
        anchor(P[nm], V(LX - 0.09, u, WT), Z)
    # ----- the window, pushed up for Klaas Vaak
    R.window(B, BACK, WIN, 2 * TH + 0.006, 'white', cols=2, rows=1, sash=0.8)
    R.casing(B, P['b'], BACK, WIN, 'white', 0, 0.08, 'white')
    R.casing(B, F['b'], BACK, WIN, 'white', OUT, 0.08, 'white', side=-1)
    R.casing(B, P['e'], LEFT, DOOR, 'white', 0)
    R.casing(B, F['e'], LEFT, DOOR, 'white', OUT, side=-1)
    # ----- the door stands open, into the room
    a, b, c, e = DOOR
    f = Fine()
    f.px.box(V(LX + 0.05, b + 0.02, c + 0.004), V(LX + 0.87, b + 0.12, e - 0.01), 0)
    f.look(lambda q: q.box(V(LX + 0.05, b + 0.04, c + 0.004), V(LX + 0.87, b + 0.1, e - 0.01), 0.01))
    p = part('door', 'white', f)
    q = Shape()
    for u0, u1, v0, v1 in ((0.15, 0.77, 0.12, 0.55), (0.15, 0.42, 0.72, 1.7), (0.5, 0.77, 0.72, 1.7)):
        q.box(V(LX + u0, b + 0.022, c + v0), V(LX + u1, b + 0.05, c + v1), 0.014)
    deco(p, 'white', q)
    deco(p, 'brass', Shape().blob(V(LX + 0.81, b + 0.0, c + 0.86), (0.035,) * 3, seg=12, rings=8).cyl(V(LX + 0.81, b + 0.03, c + 0.86), 0.014, 0.05, axis=Y, seg=8))
    deco(p, 'red', Shape().box(V(LX + 0.2, b + 0.012, c + 1.12), V(LX + 0.72, b + 0.026, c + 1.5), 0.006))
    for k, s in enumerate(('GEEN', 'BEDTIJD', 'AAN BOORD')):
        decal(deco(p, 'white', K.letters(Shape(), s, facing(V(LX + 0.46, b + 0.0115, c + 1.42 - 0.105 * k), -Y), 0.054, 0.004, 0.003, curve=2)))
    scr(p, V(LX + 0.46, b + 0.012, c + 0.42), -Y, True)
    return P, F, caps


# ===================================================================== the ship =====================================================================
def kid(name, coat, legs, x, y, z, turn, h, hair, style, arms, extra=None, host=None):
    p = K.folk(B, name, coat, legs, V(x, y, z), turn, h, hair, style, arms, extra)
    if host:
        anchor(host, V(x, y, z - GAP), Z)
    return p


def sea():
    cx, cy, rx, ry = 0.55, -0.5, 2.12, 1.4
    f = Fine()
    E = lambda k, n, s=1.0: V(cx + rx * s * math.cos(2 * PI * k / n), cy + ry * s * math.sin(2 * PI * k / n), ZF)  # noqa: E731
    f.px.prism([E(k, 28) for k in range(28)], Z * 0.04)
    f.look(lambda q: q.prism([E(k, 72) for k in range(72)], Z * 0.04, 0.008))
    rug = part('sea_rug', 'sea', f)
    z = ZF + 0.042
    q, q2 = Shape(), Shape()
    for j in range(9):                                   # rows of waves
        v = cy - ry * 0.86 + j * ry * 1.72 / 8
        w = rx * math.sqrt(max(0, 1 - ((v - cy) / ry) ** 2)) * 0.93
        n = max(4, round(w * 2 / 0.1))
        for i in range(n):
            u0, u1 = cx - w + 2 * w * i / n, cx - w + 2 * w * (i + 1) / n
            a, b = (v + 0.035 * math.sin(t * 9 + j * 1.9) for t in (u0, u1))
            R.quad(q, [V(u0, a - 0.022, z), V(u1, b - 0.022, z), V(u1, b + 0.022, z), V(u0, a + 0.022, z)], Z)
    for k in range(96):                                  # foam round the edge
        t0, t1 = 2 * PI * k / 96, 2 * PI * (k + 1) / 96
        s0, s1 = (0.93 + 0.02 * math.sin(t * 24) for t in (t0, t1))
        R.quad(q2, [V(cx + rx * s * math.cos(t), cy + ry * s * math.sin(t), z + 0.0015) for s, t in ((s0, t0), (0.985, t0), (0.985, t1), (s1, t1))], Z)
    decal(deco(rug, 'sea_b', q))
    decal(deco(rug, 'white', q2))
    q = Shape()
    for a, b, k, t, in ((-0.75, -1.05, 1, 10), (1.95, -0.95, 1.1, 170), (0.1, -1.62, 0.9, -15), (-0.95, -0.15, 0.9, 80), (1.0, 0.75, 1, 0)):
        T = at_(V(a, b, z + 0.003), t, k)
        R.quad(q, [T @ V(0.11 * math.cos(s), 0.055 * math.sin(s), 0) for s in (2 * PI * i / 14 for i in range(14))], Z)
        R.quad(q, [T @ V(*s, 0) for s in ((0.09, 0), (0.17, 0.05), (0.17, -0.05))], Z)
    decal(deco(rug, 'orange', q))
    fr = Shape()
    for k in range(100):
        t = 2 * PI * k / 100
        a, e = V(cx + rx * math.cos(t), cy + ry * math.sin(t), ZF + 0.012), V(math.cos(t) / rx, math.sin(t) / ry, 0).normalized()
        K.bar(fr, a - e * 0.01, a + e * 0.07, 0.012, 0.008, side=V(-e.y, e.x, 0))
    deco(rug, 'white', fr)
    return rug


def ship(rug):
    """DE UIL: a bed, two boards of cardboard and everything that was in the linen cupboard."""
    z = ZR
    x0, x1, y0, y1 = SX - 1.15, SX + 1.15, SY - 0.5, SY + 0.5
    # ----- what lives under it: bunnies, of dust
    for k, (a, b, t) in enumerate(((-0.35, 0.05, 20), (0.45, 0.1, -30), (1.15, 0.0, 60))):
        def fluff(q, k=k):
            r = random.Random(k)
            K.blend(q, [(V(0, 0.02, 0.09), (0.12, 0.13, 0.09)), (V(0, -0.1, 0.15), (0.07, 0.07, 0.065))], 0.035)
            for _ in range(40):
                n = V(r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0.2, 1))).normalized()
                q.tube([V(0, 0.02, 0.08) + V(n.x * 0.11, n.y * 0.12, n.z * 0.085), V(0, 0.02, 0.08) + V(n.x * 0.17, n.y * 0.17, n.z * 0.13)], [0.01, 0.002], seg=4)
            for s in (-1, 1):
                q.tube([V(s * 0.025, -0.09, 0.19), V(s * 0.04, -0.04, 0.25), V(s * 0.045, 0.02, 0.265)], [0.016, 0.02, 0.006], seg=6)
        p, d = on(rug, 'dust_bunny', 'greycat', V(a, b, z), (0.17, 0.165), 0.27, fluff, t)
        d('black', lambda q: [q.blob(V(s * 0.03, -0.16, 0.165), (0.011,) * 3, seg=6, rings=4) for s in (-1, 1)])
        d('pink', lambda q: q.blob(V(0, -0.172, 0.145), (0.012, 0.01, 0.009), seg=6, rings=4))
    # ----- the bed
    f = Fine()
    f.px.box(V(x0, y0, z), V(x1, y1, z + 0.5), 0)

    def frame_(q):
        q.box(V(x0, y0, z + 0.3), V(x1, y1, z + 0.36), 0.01)
        for a in (y0, y1 - 0.06):
            q.box(V(x0, a, z + 0.28), V(x1, a + 0.06, z + 0.5), 0.012)
        for a in (x0, x1 - 0.06):
            q.box(V(a, y0 + 0.061, z + 0.28), V(a + 0.06, y1 - 0.061, z + 0.5), 0.012)
            for b in (y0, y1 - 0.09):
                q.box(V(a - 0.0 if a == x0 else a - 0.03, b, z), V(a + 0.09 if a == x0 else a + 0.06, b + 0.09, z + 0.3), 0.01)
    f.look(frame_)
    bed = part('bed', 'oak', f)
    for a, mc in ((-0.75, 0), (0.7, 0.1)):
        anchor(bed, V(SX + a, y0, z + 0.3), -Y, mc)
    anchor(bed, V(SX + 0.0, y1, z + 0.3), Y, 0.2)
    anchor(rug, V(SX - 0.95, SY + 0.3, ZR - GAP), Z)
    f = solid(V(x0, y0, z + 0.507), V(x1, y1, z + 0.69), lambda q: q.box(V(x0 + 0.01, y0 + 0.01, z + 0.507), V(x1 - 0.01, y1 - 0.01, z + 0.69), 0.05))
    mat = part('mattress', 'white', f)
    q = Shape()
    for k in range(22):
        a = x0 + 0.1 + k * (x1 - x0 - 0.2) / 21
        q.box(V(a - 0.018, y0 + 0.004, z + 0.54), V(a + 0.018, y0 + 0.012, z + 0.655)).box(V(a - 0.018, y1 - 0.012, z + 0.54), V(a + 0.018, y1 - 0.004, z + 0.655))
    decal(deco(mat, 'sea_b', q))
    for a, mc in ((-0.6, 0), (0.6, 0.1)):
        anchor(bed, V(SX + a, SY + 0.1, z + 0.5), Z, mc)
        anchor(mat, V(SX + a, SY - 0.22, z + 0.69), Z, mc)
    # the duvet is the deck, in stripes
    f = Fine()
    zd = z + 0.86
    f.px.box(V(x0, y0, z + 0.697), V(x1, y1, zd), 0)
    N, M_ = 36, 16

    def P(i, j, m=1.0):
        u, v = -1 + 2 * i / N, -1 + 2 * j / M_
        a, b = SX + u * 1.14, SY + v * 0.49
        ed = max(abs(u) ** 10, abs(v) ** 8)
        quilt = (abs(math.sin(PI * (a - x0) / 0.38)) * abs(math.sin(PI * (b - y0) / 0.333))) ** 0.5
        return V(a, b, zd - 0.014 + 0.012 * quilt - 0.1 * ed)
    f.look(lambda q: K.sheet(q, [[P(i, j) for j in range(M_ + 1)] for i in range(N + 1)], 0.045))
    du = part('duvet', 'duvet', f)
    q = Shape()
    for i in range(1, N, 1):
        if (i // 3) % 2:
            for j in range(1, M_ - 1):
                R.quad(q, [P(i, j) + Z * 0.003, P(i + 1, j) + Z * 0.003, P(i + 1, j + 1) + Z * 0.003, P(i, j + 1) + Z * 0.003], Z)
    for fc in q.bm.faces:
        fc.smooth = True
    decal(deco(du, 'duvet_b', q))
    scr(du, V(SX - 0.12, SY + 0.31, zd), Z, True)
    scr(du, V(SX + 0.92, SY + 0.3, zd), Z, min_cx=0.1)
    # ----- the hull: cardboard, with whatever the paint box had in it
    top = lambda a: 0.93 + 0.1 * abs((a - SX) / 1.15) ** 2.2  # noqa: E731

    def board(sd):
        b0, b1 = (y0 - 0.157, y0 - GAP) if sd < 0 else (y1 + GAP, y1 + 0.157)
        yo, n = (b0, -Y) if sd < 0 else (b1, Y)
        h0, h1 = x0 - 0.0, x1 + 0.0
        f = Fine()
        f.px.box(V(h0, b0, z + 0.06), V(h1, b1, z + 0.94), 0)
        us = [h0 + (h1 - h0) * k / 16 for k in range(17)]
        out = [V(h0, yo, z + 0.16), V(h0 + 0.12, yo, z + 0.06), V(h1 - 0.12, yo, z + 0.06), V(h1, yo, z + 0.16)] + [V(a, yo, z + top(a)) for a in reversed(us)]
        f.look(lambda q: q.prism(out, n * -0.05))
        f.look(lambda q: [q.box(V(a - 0.03, min(yo, yo - n.y * 0.14), z + 0.12), V(a + 0.03, max(yo - n.y * 0.04, yo - n.y * 0.14), z + 0.9), 0.004) for a in (SX - 0.8, SX, SX + 0.8)])
        p = part('hull', 'card', f)
        q, w, bl, r2 = Shape(), Shape(), Shape(), Shape()
        for k in range(1, 5):                            # drawn planks
            for i in range(16):
                a, b = us[i], us[i + 1]
                fa, fb = (0.06 + (top(t) - 0.06) * k / 5 + 0.006 * math.sin(t * 7 + k) for t in (a, b))
                R.quad(q, [V(a, yo + n.y * 0.002, z + fa - 0.006), V(b, yo + n.y * 0.002, z + fb - 0.006), V(b, yo + n.y * 0.002, z + fb + 0.006), V(a, yo + n.y * 0.002, z + fa + 0.006)], n)
        for i in range(16):                              # a stripe under the rail
            a, b = us[i], us[i + 1]
            R.quad(r2, [V(a, yo + n.y * 0.003, z + top(a) - 0.13), V(b, yo + n.y * 0.003, z + top(b) - 0.13), V(b, yo + n.y * 0.003, z + top(b) - 0.03), V(a, yo + n.y * 0.003, z + top(a) - 0.03)], n)
        for a in (SX + 0.05, SX + 0.42):      # portholes: paper plates
            w.cyl(V(a, yo, z + 0.5), 0.13, 0.03, axis=Y, seg=24)
            bl.cyl(V(a, yo + n.y * 0.004, z + 0.5), 0.085, 0.032, axis=Y, seg=20)
        decal(deco(p, 'card_b', q))
        decal(deco(p, 'red', r2))
        deco(p, 'white', w)
        deco(p, 'sea', bl)
        R.words(B, p, 'dark', 'DE UIL', V(SX - 0.62, yo + n.y * 0.004, z + 0.5), n, 0.19, 0.008, 0.008)
        scr(p, V(SX - 1.0, yo, z + 0.8), n, True)
        scr(p, V(SX + 0.79, yo, z + 0.5), n, min_cx=0.1)
        return p
    front, back = board(-1), board(1)
    # a coat hanger for an anchor, on a skipping rope
    q = Shape().tube([V(x1 - 0.34, y0 - 0.17, z + 0.9), V(x1 - 0.33, y0 - 0.19, z + 0.5), V(x1 - 0.35, y0 - 0.19, z + 0.36)], [0.012] * 3, seg=6)
    deco(front, 'yellow', q)
    q = Shape()
    K.torus(q, V(x1 - 0.35, y0 - 0.19, z + 0.32), 0.035, 0.008, axis=Y, seg=14, ring=5, a0=-60, a1=200)
    q.tube([V(x1 - 0.55, y0 - 0.19, z + 0.16), V(x1 - 0.35, y0 - 0.19, z + 0.28), V(x1 - 0.15, y0 - 0.19, z + 0.16), V(x1 - 0.55, y0 - 0.19, z + 0.16)], [0.012] * 4, seg=6)
    deco(front, 'steel', q)
    # ----- the bow, and the stern, which is the head of the bed
    xb = x1 + GAP
    out = [(xb, y0 - 0.15), (xb + 0.34, SY - 0.33), (xb + 0.56, SY), (xb + 0.34, SY + 0.33), (xb, y1 + 0.15)]
    f = Fine()
    f.px.prism([V(a, b, z + 0.08) for a, b in out], Z * 0.92)

    def bow_(q):
        n = len(out)
        for (a, b), (c, d) in zip(out, out[1:]):
            m = V(-(d - b), c - a, 0).normalized() * 0.035
            q.prism([V(a, b, z + 0.1), V(c, d, z + 0.1), V(c, d, z + 1.08 - 0.05 * (c < xb + 0.1)), V(a, b, z + 1.08 - 0.05 * (a < xb + 0.1))], m)
        q.prism([V(a, b, z + 0.84) for a, b in out], Z * 0.05)
        q.box(V(xb, y0 + 0.1, z + 0.1), V(xb + 0.04, y1 - 0.1, z + 0.85), 0)
        return n
    f.look(bow_)
    bow = part('bow', 'card', f)
    q, q2 = Shape(), Shape()
    for (a, b), (c, d) in zip(out, out[1:]):
        nn = V(d - b, -(c - a), 0).normalized()
        A, C = V(a, b, z) + nn * 0.003, V(c, d, z) + nn * 0.003
        for k in range(1, 5):
            t = 0.1 + 0.19 * k
            R.quad(q, [A + Z * (t - 0.006), C + Z * (t - 0.006), C + Z * (t + 0.006), A + Z * (t + 0.006)], nn)
        R.quad(q2, [A + Z * 0.91, C + Z * 0.91, C + Z * 1.01, A + Z * 1.01], nn)
    decal(deco(bow, 'card_b', q))
    decal(deco(bow, 'red', q2))
    # eyes, so that she sees where she's going
    for s in (-1, 1):
        a, c = V(xb + 0.34, SY + s * 0.33, z + 0.62), V(xb + 0.56, SY, z + 0.62)
        nn = V(0.33, s * 0.22, 0).normalized()
        m = (a + c) / 2 + nn * 0.004
        deco(bow, 'white', Shape().cyl(m, 0.12, 0.012, axis=nn, seg=20))
        deco(bow, 'black', Shape().cyl(m + V(0.02, -s * 0.03, -0.01), 0.055, 0.018, axis=nn, seg=16))
        nn = V(0.18, s * 0.34, 0).normalized()
        scr(bow, V(xb + 0.17, SY + s * 0.49, z + 0.42), nn, s < 0, 0 if s < 0 else 0.1)
    f = Fine()
    xs = x0 - GAP
    f.px.box(V(xs - 0.15, y0 - 0.15, z), V(xs, y1 + 0.15, z + 1.35), 0)

    def stern_(q):
        q.box(V(xs - 0.11, y0 - 0.1, z + 0.15), V(xs - 0.04, y1 + 0.1, z + 1.12), 0.01)
        q.prism([V(xs - 0.11, SY + 0.6 * math.cos(PI * k / 16), z + 1.115 + 0.26 * math.sin(PI * k / 16)) for k in range(17)], X * 0.07)
        for s in (-1, 1):
            q.box(V(xs - 0.14, SY + s * 0.6 - 0.05, z), V(xs - 0.01, SY + s * 0.6 + 0.05, z + 1.24), 0.015).blob(V(xs - 0.075, SY + s * 0.6, z + 1.29), (0.07,) * 3, seg=14, rings=9)
    f.look(stern_)
    st = part('stern', 'oak', f)
    q = Shape()
    for s in (-1, 0, 1):                                 # stern windows, of paper
        q.box(V(xs - 0.118, SY + s * 0.33 - 0.12, z + 0.72), V(xs - 0.108, SY + s * 0.33 + 0.12, z + 1.04), 0.003)
    deco(st, 'lamp', q)
    q = Shape()
    for s in (-1, 0, 1):
        q.box(V(xs - 0.124, SY + s * 0.33 - 0.01, z + 0.72), V(xs - 0.116, SY + s * 0.33 + 0.01, z + 1.04)).box(V(xs - 0.124, SY + s * 0.33 - 0.12, z + 0.87), V(xs - 0.116, SY + s * 0.33 + 0.12, z + 0.89))
    decal(deco(st, 'oak_b', q))
    R.words(B, st, 'cream', 'DE UIL', V(xs - 0.111, SY, z + 1.22), -X, 0.13, 0.008, 0.006)
    R.words(B, st, 'cream', 'DROOMLAND', V(xs - 0.111, SY, z + 0.45), -X, 0.1, 0.006, 0.004)
    for s, mc in ((-1, 0), (1, 0.1)):
        scr(st, V(xs - 0.075, SY + s * 0.3, z + 1.345), Z, not mc, mc)
    # ----- the mast: a broomstick in a flower pot, with the washing basket on top
    mx, my = SX + 0.42, SY + 0.12
    H = 1.72
    f = Fine()
    f.px.box(V(mx - 0.165, my - 0.165, DECK), V(mx + 0.165, my + 0.165, DECK + 0.3), 0)
    f.px.box(V(mx - 0.165, my - 0.165, DECK + 0.29), V(mx + 0.165, my + 0.165, DECK + H), 0)
    f.look(lambda q: q.cyl(V(mx, my, DECK + H / 2 + 0.05), 0.04, H - 0.1, seg=12))
    mast = part('mast', 'oak', f)
    deco(mast, 'terra', Shape().lathe([(0.1, 0), (0.14, 0.2), (0.16, 0.2), (0.16, 0.26), (0.0, 0.25)], V(mx, my, DECK), seg=20))
    q = Shape()
    for k in range(3):
        K.torus(q, V(mx, my, DECK + 0.7 + 0.022 * k), 0.046, 0.011, seg=14, ring=5)
        K.torus(q, V(mx, my, DECK + 1.5 + 0.022 * k), 0.046, 0.011, seg=14, ring=5)
    deco(mast, 'yellow', q)
    anchor(du, V(mx, my, zd), Z)
    zn = DECK + H + GAP
    f = Fine()
    f.px.box(V(mx - 0.27, my - 0.24, zn), V(mx + 0.27, my + 0.24, zn + 0.32), 0)
    f.px.box(V(mx - 0.17, my - 0.165, zn + 0.3), V(mx + 0.17, my + 0.165, zn + 0.72), 0)

    def basket(q):
        for zz, k in ((0.0, 0.86), (0.1, 0.92), (0.2, 0.97), (0.29, 1.0)):
            q.tube([V(mx + 0.26 * k * math.cos(2 * PI * i / 24), my + 0.23 * k * math.sin(2 * PI * i / 24), zn + 0.02 + zz) for i in range(25)], [0.02 if zz > 0.28 else 0.013] * 25, seg=6)
        for i in range(24):
            a = 2 * PI * i / 24
            q.tube([V(mx + 0.225 * math.cos(a), my + 0.2 * math.sin(a), zn + 0.02), V(mx + 0.26 * math.cos(a), my + 0.23 * math.sin(a), zn + 0.31)], [0.012, 0.012], seg=4)
        q.cyl(V(mx, my, zn + 0.02), 0.22, 0.03, seg=20)
    f.look(basket)
    nest = part('crows_nest', 'towel', f)
    fr = at_(V(mx, my, zn + 0.12), 20, 1.12)
    up = K.human(B, nest, fr, 'pyjama_b', None, 0, hair='hair_b', arms=((-0.14, -0.14, 0.26), (0.05, -0.2, 0.4)))
    deco(nest, 'card', place(Shape().cyl(V(0.035, -0.2, 0.41), 0.026, 0.2, axis=Y, seg=12), up))
    deco(nest, 'pink', place(Shape().blob(V(0, -0.086, 0.36), (0.022, 0.012, 0.016), seg=8, rings=5), up))
    scr(nest, V(mx, my, zn + 0.72), Z, True)
    anchor(mast, V(mx, my, zn - GAP), Z)
    # ----- the sail is a sheet: a teddy's skull over two toothbrushes
    sx0, sx1, sz0, sz1, sy = SX - 1.02, mx - 0.19, DECK + 0.72, DECK + 1.74, my + 0.0
    f = Fine()
    f.px.box(V(sx0, sy - 0.075, sz0), V(sx1, sy + 0.075, sz1), 0)

    def S_(u, v):                                        # u from the mast to the back, v up; the gaff rises to the back
        a = sx1 + 0.12 - (sx1 + 0.12 - sx0) * u * (0.94 + 0.06 * (1 - v))
        return V(a, sy + 0.012 - 0.1 * math.sin(PI * u) * math.sin(PI * min(1, v * 1.1)) * 0.75, sz0 + 0.04 + (sz1 - sz0 - 0.22 + 0.16 * u) * v)
    f.look(lambda q: K.sheet(q, [[S_(i / 24, j / 16) for j in range(17)] for i in range(25)], 0.014))
    sail = part('sail', 'sail', f)
    q = Shape()
    q.cyl((S_(0, 0) + S_(1, 0)) / 2 + X * 0.02, 0.022, (S_(1, 0) - S_(0, 0)).length + 0.16, axis=X, seg=9)
    a, b = S_(0, 1) + X * 0.02, S_(1, 1) - X * 0.04
    q.cyl((a + b) / 2, 0.022, (b - a).length + 0.06, axis=b - a, seg=9)
    deco(sail, 'oak', q)
    # what's painted on it, on both sides
    for sd in (1, -1):
        W = lambda a, b, l=0.004: (lambda c, n: c + n * (l + 0.014 if sd > 0 else -l))(S_(0.5 - a, 0.5 + b), Vector((0, -1, 0)))  # noqa: E731,B023,E741

        def poly(m, pts, l=0.004):  # noqa: E741
            qq = Shape()
            # a fan of small faces, so that it follows the sheet
            c = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
            for s, e in zip(pts, pts[1:] + pts[:1]):
                for t0, t1 in ((0, 0.5), (0.5, 1)):
                    L = [(c[0] + (w[0] - c[0]) * t, c[1] + (w[1] - c[1]) * t) for w, t in ((s, t0), (s, t1), (e, t1), (e, t0))]
                    L = L if t0 else L[1:3] + [c]
                    R.quad(qq, [W(*k, l) for k in L], V(0, -sd, 0))  # noqa: B023
            decal(deco(sail, m, qq))
        el = lambda x, y, a, b, n=22: [(x + a * math.cos(2 * PI * k / n), y + b * math.sin(2 * PI * k / n)) for k in range(n)]  # noqa: E731
        for s in (-1, 1):                                # the brushes
            for (a, b), (c, d), w, m in (((-0.3 * s, -0.36), (0.3 * s, 0.3), 0.022, 'dark'),):
                v = Vector((c - a, (d - b) * 0.8)).normalized()
                o = (-v.y * w, v.x * w / 0.8)
                poly(m, [(a + o[0], b + o[1]), (c + o[0], d + o[1]), (c - o[0], d - o[1]), (a - o[0], b - o[1])])
                e = (c, d)
                poly('dark', [(e[0] - 0.05 * s, e[1] - 0.075), (e[0] + 0.01 * s, e[1] + 0.02), (e[0] - 0.05 * s, e[1] + 0.09), (e[0] - 0.105 * s, e[1] - 0.005)], 0.005)
            poly('dark', el(s * 0.14, 0.24, 0.07, 0.1), 0.006)
        poly('dark', el(0, 0.05, 0.19, 0.24), 0.007)
        for s in (-1, 1):
            poly('sail', el(s * 0.075, 0.08, 0.045, 0.062, 14), 0.009)
        poly('sail', el(0, -0.055, 0.075, 0.085, 16), 0.009)
        poly('dark', el(0, -0.025, 0.028, 0.026, 10), 0.011)
        poly('towel', [(-0.42, -0.4), (-0.28, -0.4), (-0.28, -0.22), (-0.42, -0.22)], 0.004)
    for u, w, mc in ((0.24, 0.84, 0), (0.88, 0.68, 0.1)):
        a = S_(u, w)
        deco(sail, 'oak', Shape().cyl(V(a.x, sy - 0.06, a.z), 0.07, 0.03, axis=Y, seg=16))
        scr(sail, V(a.x, sy - 0.075, a.z), -Y, not mc, mc)
    # ----- the bowsprit is a broom, and the jib a bath towel on it
    o, e = V(xb + 0.1, SY, z + 1.17), V(xb + 1.02, SY, z + 1.52)
    ax = (e - o).normalized()
    fr = K.frame(o, ax, Y, ax.cross(Y))
    L = (e - o).length
    f = Fine()
    f.px.box(V(0, -0.09, -0.075), V(L, 0.09, 0.075), 0, fr)
    f.look(lambda q: q.cyl(o.lerp(e, 0.45), 0.03, L * 0.9, axis=ax, seg=10))
    broom = part('bowsprit', 'oak', f)
    f2 = Shape().box(V(L - 0.14, -0.17, -0.05), V(L - 0.04, 0.17, 0.05), 0.02, fr)
    deco(broom, 'red', f2)
    q = Shape()
    r = random.Random(1)
    for i in range(9):
        for j in range(3):
            c = V(L - 0.05, -0.15 + i * 0.0375, -0.03 + j * 0.03)
            q.tube([fr @ c, fr @ (c + V(0.17, (c.y) * 0.25 + r.gauss(0, 0.01), r.gauss(0, 0.012)))], [0.013, 0.009], seg=5)
    deco(broom, 'towel', q)
    deco(broom, 'yellow', place(K.torus(K.torus(Shape(), V(0.08, 0, 0), 0.05, 0.014, axis=X, seg=14, ring=5), V(0.12, 0, 0), 0.05, 0.014, axis=X, seg=14, ring=5), fr))
    scr(broom, fr @ V(0.42, -0.09, 0), -Y, True)
    A, C, D = V(mx + 0.23, SY + 0.02, DECK + 0.62), V(mx + 0.23, SY + 0.02, DECK + 1.6), V(xb + 0.86, SY + 0.02, z + 1.6)
    f = Fine()
    f.px.prism([A - Y * 0.075, D - Y * 0.075, C - Y * 0.075], Y * 0.15)

    def T_(i, j, n=18):
        a, b = i / n, j / n
        p = A + (D - A) * a + (C - A) * b * (1 - a)
        return p - Y * 0.11 * math.sin(PI * a) * math.sin(PI * b) + Y * 0.02
    f.look(lambda q: K.sheet(q, [[T_(i * 0.98, j) for j in range(19)] for i in range(19)], 0.014))
    jib = part('jib', 'towel', f)
    q = Shape()
    for i in range(1, 17):
        if (i // 2) % 2 == 0:
            for j in range(18):
                for sd in (1, -1):
                    R.quad(q, [T_(u * 0.98, v) - Y * (0.004 if sd > 0 else -0.018) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], V(0, -sd, 0))
    decal(deco(jib, 'red', q))
    w = A + V(0.22, 0, 0.25)
    deco(jib, 'red', Shape().cyl(V(w.x, SY + 0.02 - 0.06, w.z), 0.07, 0.03, axis=Y, seg=16))
    scr(jib, V(w.x, SY + 0.02 - 0.075, w.z), -Y, True)
    # ----- the captain at the wheel
    def hat(p, k, m='white'):
        q = Shape()
        for s in (-1, 1):
            q.prism([V(-0.13, s * 0.045, 0.68) * k, V(0.13, s * 0.045, 0.68) * k, V(0, s * 0.012, 0.86) * k], V(0, -s * 0.02 * k, 0))
        q.prism([V(-0.13, -0.075, 0.675) * k, V(0.13, -0.075, 0.675) * k, V(0.11, -0.06, 0.725) * k, V(-0.11, -0.06, 0.725) * k], V(0, 0.15 * k, 0))
        deco(p, m, q)
        q = Shape()
        for j in range(4):
            q.box(V(-0.085, -0.078, 0.683 + 0.009 * j) * k, V(0.085, -0.074, 0.686 + 0.009 * j) * k, 0)
        decal(deco(p, 'dark', q))

    def captain(p, k):
        hat(p, k)
        patch(p, k, 1)
        q = Shape()
        for s in (-1, 1):
            q.blob(V(s * 0.034, -0.082, 0.585) * k, (0.044 * k, 0.014 * k, 0.012 * k), seg=10, rings=5)
        deco(p, 'black', q)
        deco(p, 'red', Shape().tube([V(-0.09, -0.06, 0.46) * k, V(0, -0.105, 0.37) * k, V(0.09, -0.08, 0.27) * k], [0.024 * k] * 3, seg=6))
    kid('captain', 'pyjama', 'pyjama', SX - 0.9 + 0.02, SY - 0.24, DECK, 84, 0.98, 'hair', 'tails', ((-0.14, -0.2, 0.44), (0.14, -0.2, 0.44)), captain, du)
    p, d = on(du, 'helm', 'oak_b', V(SX - 0.5, SY - 0.24, DECK), (0.165, 0.17), 0.88, lambda q: q.box(V(-0.12, -0.05, 0), V(0.12, 0.1, 0.05), 0.012).box(V(-0.04, 0.0, 0.03), V(0.04, 0.05, 0.6), 0.01), -96)
    d('oak_b', lambda q: [q.tube([V(0, -0.045, 0.6), V(0.26 * math.cos(a), -0.045, 0.6 + 0.26 * math.sin(a))], [0.016, 0.018], seg=6) for a in (k * PI / 4 + 0.2 for k in range(8))] and K.torus(q, V(0, -0.045, 0.6), 0.19, 0.022, axis=Y, seg=24, ring=7) and q.cyl(V(0, -0.02, 0.6), 0.045, 0.1, axis=Y, seg=14))
    # ----- the boy at the mast, with a wooden spoon and a colander
    def boy(p, k):
        deco(p, 'steel', Shape().blob(V(0, 0.005, 0.68) * k, (0.105 * k, 0.1 * k, 0.09 * k), seg=16, rings=8).cyl(V(0, 0.0, 0.665) * k, 0.12 * k, 0.012 * k, seg=20))
        q = Shape().cyl(V(0.24, -0.16, 0.66) * k, 0.014 * k, 0.3 * k, axis=V(0.3, -0.15, 1), seg=8).blob(V(0.29, -0.185, 0.83) * k, (0.045 * k, 0.025 * k, 0.065 * k), seg=10, rings=7)
        deco(p, 'oak', q)
        q = Shape()
        for j in range(3):
            K.torus(q, V(0, 0, 0.27 + 0.085 * j) * k, 0.119 * k, 0.012 * k, seg=20, ring=5)
        for v in q.bm.verts:
            v.co.y *= 0.86
        deco(p, 'red', q)
    kid('first_mate', 'white', 'denim', SX + 0.06, SY - 0.26, DECK, 12, 0.92, 'hair_b', 'short', ((-0.17, -0.1, 0.36), (0.2, -0.13, 0.55)), boy, du)
    # ----- the cannon fires socks
    p, d = on(du, 'sock_cannon', 'card', V(SX + 0.83, SY - 0.24, DECK), (0.29, 0.17), 0.46, lambda q: q.cyl(V(0.03, 0, 0.25), 0.105, 0.56, axis=V(1, 0, 0.22), seg=20).blob(V(-0.24, 0, 0.19), (0.07, 0.105, 0.105), seg=14, rings=8))
    d('dark', lambda q: q.cyl(V(0.3, 0, 0.309), 0.088, 0.014, axis=V(1, 0, 0.22), seg=18))
    d('red', lambda q: [q.cyl(V(-0.05, s * 0.125, 0.1), 0.1, 0.035, axis=Y, seg=20) for s in (-1, 1)] and q.cyl(V(0.12, 0, 0.27), 0.111, 0.04, axis=V(1, 0, 0.22), seg=20))
    d('white', lambda q: [q.cyl(V(-0.05, s * 0.143, 0.1), 0.035, 0.012, axis=Y, seg=12) for s in (-1, 1)])
    d('yellow', lambda q: q.tube([V(0.26, 0, 0.3), V(0.37, 0.0, 0.34), V(0.42, 0.03, 0.3)], [0.055, 0.05, 0.03], seg=8))
    # ----- the teddy walks the plank, and the plank is a ruler
    px, pz = SX + 0.5, z + 1.055
    f = Fine()
    yb, yt = y0 - 0.17, -1.72
    f.px.box(V(px - 0.17, yt, pz), V(px + 0.17, yb, pz + 0.05), 0)
    f.look(lambda q: q.box(V(px - 0.14, yt, pz + 0.012), V(px + 0.14, yb + 0.14, pz + 0.05), 0.006))
    plank = part('plank', 'towel', f)
    q = Shape()
    for k in range(29):
        a = yt + 0.03 + k * 0.034
        w = 0.1 if k % 5 == 0 else 0.055
        q.box(V(px - 0.14, a - 0.004, pz + 0.05), V(px - 0.14 + w, a + 0.004, pz + 0.052))
    decal(deco(plank, 'black', q))
    decal(deco(plank, 'black', K.letters(Shape(), '30 CM', K.frame(V(px + 0.07, yt + 0.62, pz + 0.05), Y, -X, Z), 0.09, 0.003, 0.003)))
    scr(plank, V(px, yb - 0.22, pz + 0.05), Z, True)
    anchor(plank, V(px, yt + 0.19, pz + 0.05), Z)
    c = V(px, yt + 0.19, pz + 0.05 + GAP)
    teddy('plank_walker', c, 4, plank)
    return du, front


def teddy(name, c, turn, host, k=0.86):
    f = Fine()
    g = at_(c, turn, k)
    f.px.box(V(-0.17 / k, -0.165 / k, 0), V(0.17 / k, 0.165 / k, 0.84), 0, g)
    f.look(lambda q: into(q, lambda s: K.blend(s, [(V(0, 0, 0.27), (0.15, 0.125, 0.18)), (V(0, -0.01, 0.6), (0.155, 0.14, 0.14))] +
                                               [(V(e * 0.125, 0.02, 0.73), (0.055, 0.035, 0.055)) for e in (-1, 1)] + [(V(e * 0.08, -0.03, 0.07), (0.07, 0.1, 0.075)) for e in (-1, 1)] +
                                               [(V(e * 0.17, 0.04, 0.33), (0.05, 0.06, 0.12)) for e in (-1, 1)], 0.045), g))
    p = part(name, 'teddy', f)
    d = lambda m, fn: deco(p, m, into(Shape(), fn, g))  # noqa: E731
    d('pale', lambda q: q.blob(V(0, -0.125, 0.555), (0.066, 0.045, 0.05), seg=12, rings=8).blob(V(0, -0.07, 0.26), (0.1, 0.075, 0.13), seg=14, rings=9))
    d('black', lambda q: q.blob(V(0, -0.168, 0.575), (0.026, 0.014, 0.019), seg=9, rings=6))
    # a blindfold, and his paws tied behind him
    d('red', lambda q: K.torus(q, V(0, -0.012, 0.655), 0.147, 0.026, axis=V(0, 0.08, 1), seg=26, ring=7) and q.tube([V(0, 0.14, 0.655), V(0.06, 0.2, 0.62), V(0.05, 0.21, 0.53)], [0.02, 0.022, 0.012], seg=6))
    d('yellow', lambda q: [K.torus(q, V(0, 0.01, 0.31 + 0.028 * j), 0.186, 0.013, seg=26, ring=5) for j in range(3)])
    scr(p, g @ V(0, 0, 0.84), Z, True)
    anchor(host, c - Z * GAP, Z)
    return p



# ===================================================================== at sea =====================================================================
def overboard(rug):
    z = ZR
    # ----- two slippers with fins, waiting under the plank
    for k, (x, y, t) in enumerate(((SX + 0.02, -1.42, 70), (SX + 1.2, -1.32, -75))):
        def slipper(q):
            q.box(V(-0.12, -0.25, 0), V(0.12, 0.25, 0.04), 0.015)
            K.blend(q, [(V(0, 0.12, 0.09), (0.13, 0.15, 0.09)), (V(0, -0.1, 0.13), (0.13, 0.17, 0.13))], 0.04)
            q.prism([V(-0.012, 0.1, 0.15), V(-0.012, -0.08, 0.24), V(-0.012, 0.09, 0.4), V(-0.012, 0.14, 0.38)], X * 0.024, 0.006)
            q.prism([V(-0.012, 0.22, 0.06), V(-0.012, 0.36, 0.2), V(-0.012, 0.33, 0.06)], X * 0.024, 0.006)
            for s in (-1, 1):
                q.prism([V(s * 0.1, -0.1, 0.06), V(s * 0.22, 0.02, 0.05), V(s * 0.1, 0.02, 0.06)], Z * 0.02, 0.004)
        p, d = on(rug, 'shark_slipper', 'shark', V(x, y, z), (0.17, 0.26), 0.3, slipper, t, at=(0, -0.1, 0.26))
        d('red', lambda q: q.blob(V(0, -0.225, 0.09), (0.095, 0.045, 0.04), seg=14, rings=7))
        d('white', lambda q: [q.cyl(V(-0.075 + 0.025 * i, -0.262 + 0.006 * abs(i - 3), 0.112), 0.012, 0.035, axis=-Z, r2=0.002, seg=4, smooth=False) for i in range(7)] and [q.blob(V(s * 0.075, -0.2, 0.2), (0.03, 0.026, 0.03), seg=9, rings=6) for s in (-1, 1)])
        d('black', lambda q: [q.blob(V(s * 0.082, -0.224, 0.2), (0.014, 0.012, 0.016), seg=7, rings=5) for s in (-1, 1)])
        d('pale', lambda q: q.blob(V(0, 0.16, 0.09), (0.09, 0.1, 0.05), seg=12, rings=6))
    # ----- the cat rows
    cx, cy, t = -0.72, -1.3, 118
    g = at_(V(cx, cy, z), t)

    def tub(q):
        for zz, k in ((0.02, 0.88), (0.12, 0.94), (0.22, 1.0)):
            q.tube([V(0.27 * k * math.cos(a), 0.36 * k * math.sin(a), zz) for a in (2 * PI * i / 24 for i in range(25))], [0.022 if zz > 0.2 else 0.014] * 25, seg=5)
        for i in range(20):
            a = 2 * PI * i / 20
            q.tube([V(0.235 * math.cos(a), 0.315 * math.sin(a), 0.02), V(0.27 * math.cos(a), 0.36 * math.sin(a), 0.23)], [0.013, 0.013], seg=4)
        into(q, lambda s: s.cyl(V(0, 0, 0), 0.235, 0.03, seg=22), Matrix.Translation((0, 0, 0.03)) @ Matrix.Diagonal((1, 1.33, 1, 1)))
    f = Fine()
    f.px.box(V(-0.27, -0.36, 0), V(0.27, 0.36, 0.26), 0, g)
    f.px.box(V(-0.17, -0.12, 0.25), V(0.17, 0.21, 0.72), 0, g)
    f.look(lambda q: into(q, tub, g))
    p = part('laundry_boat', 'pyjama_b', f)
    d = lambda m, fn, *a: deco(p, m, into(Shape(), fn, g))  # noqa: E731
    body, bits, H = R.critter('cat', ((-0.18, -0.13, 0.27), (0.18, -0.13, 0.27)), False)
    M = Matrix.Translation((0, 0.05, 0.08))
    d('greycat', lambda q: into(q, body, M))
    bits(lambda m, fn, *a: d(m, lambda q: into(q, fn, M)))
    d('white', lambda q: into(q, lambda s: s.cyl(V(0, 0.01, 0.1), 0.085, 0.045, seg=16).cyl(V(0, 0.01, 0.125), 0.1, 0.02, seg=16), M @ H))
    for s in (-1, 1):                                    # badminton rackets for oars
        a, b = V(s * 0.12, -0.08, 0.36), V(s * 0.5, -0.12, 0.13)
        u = (b - a).normalized()
        d('red', lambda q: q.cyl(a.lerp(b, 0.42), 0.012, (b - a).length * 0.85, axis=u, seg=7))
        nn = u.cross(Y).normalized()
        d('red', lambda q: into(q, lambda w: K.torus(w, V(0, 0, 0), 0.085, 0.011, seg=20, ring=5), K.frame(b + u * 0.03, u, nn.cross(u), nn) @ Matrix.Diagonal((1.25, 1, 1, 1))))
        d('white', lambda q: into(q, lambda w: [w.box(V(-0.1, k - 0.002, -0.002), V(0.1, k + 0.002, 0.002)).box(V(k * 1.2 - 0.002, -0.08, -0.002), V(k * 1.2 + 0.002, 0.08, 0.002)) for k in (-0.05, -0.025, 0, 0.025, 0.05)], K.frame(b + u * 0.03, u, nn.cross(u), nn)))
    scr(p, g @ V(0, 0.04, 0.72), Z, True)
    anchor(rug, V(cx, cy, z - GAP), Z)
    # ----- a rubber duck, a paper boat and a letter in a bottle
    p, d = on(rug, 'rubber_duck', 'duck', V(2.2, -0.72, z), (0.17, 0.2), 0.42, lambda q: q.cyl(V(0, 0.02, 0.012), 0.1, 0.024, seg=14), -55)
    K.duck(d, 0.95)
    d('red', lambda q: q.tube([V(-0.085, -0.03, 0.33), V(0, 0.02, 0.385), V(0.085, -0.03, 0.33)], [0.012, 0.03, 0.012], seg=7))
    p, d = on(rug, 'paper_boat', 'white', V(-1.2, -0.7, z), (0.24, 0.165), 0.36, lambda q: q.prism([V(-0.24, 0, 0.17), V(-0.13, 0.0, 0.0), V(0.13, 0, 0.0), V(0.24, 0, 0.17)], Y * 0.012).prism([V(-0.13, -0.005, 0.12), V(0.13, -0.005, 0.12), V(0, -0.005, 0.36)], Y * 0.02), 15)
    d('white', lambda q: [q.prism([V(-0.24, 0, 0.17), V(-0.13, s * 0.02, 0.0), V(0.13, s * 0.02, 0.0), V(0.24, 0, 0.17), V(0.1, s * 0.08, 0.13), V(-0.1, s * 0.08, 0.13)], V(0, -s * 0.008, 0)) for s in (-1, 1)])
    d('mouse', lambda q: q.blob(V(0.06, -0.035, 0.17), (0.045, 0.04, 0.055), seg=10, rings=7).blob(V(0.06, -0.06, 0.225), (0.034, 0.036, 0.032), seg=9, rings=6).cyl(V(0.03, -0.045, 0.256), 0.02, 0.008, axis=Y, seg=10).cyl(V(0.09, -0.045, 0.256), 0.02, 0.008, axis=Y, seg=10))
    d('black', lambda q: [q.blob(V(0.06 + s * 0.014, -0.092, 0.232), (0.005,) * 3, seg=5, rings=4) for s in (-1, 1)])


def shore():
    """The island, and the fort that is under fire."""
    z = ZF
    hx, hy = 2.88, -0.05
    host = R.host_at(FLOOR, hx, hy)
    p, d = on(host, 'island', 'pyjama_b', V(hx, hy, z), (0.4, 0.4), 0.4, lambda q: K.blend(q, [(V(0, 0, 0.16), (0.42, 0.41, 0.17)), (V(0.06, 0.08, 0.28), (0.27, 0.25, 0.13))], 0.055), 0, at=False)
    isl = p
    zt = z + 0.4 + GAP
    # a palm, which is a house plant, and a penguin with a message for the world
    p, d = on(isl, 'palm', 'terra', V(hx + 0.2, hy + 0.2, zt), (0.17, 0.17), 1.12, lambda q: q.lathe([(0.08, -0.03), (0.12, 0.13), (0.13, 0.13), (0.13, 0.18), (0.0, 0.17)], seg=18), at=(0, 0, 1.12))
    d('bark', lambda q: q.tube(*K.flowing([V(0, 0, 0.15), V(0.03, 0.01, 0.5), V(-0.02, 0, 0.95)], [0.035, 0.03, 0.024], 5), seg=8) and [K.torus(q, V(0.028 * math.sin(k * 0.45), 0, 0.24 + 0.1 * k), 0.032, 0.007, seg=10, ring=4) for k in range(7)])
    q1, q2 = Shape(), Shape()
    for k in range(9):
        a = 2 * PI * k / 9 + 0.2
        u, w = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        pts = [V(-0.02, 0, 0.96) + u * (0.36 * t) + Z * (0.17 * math.sin(t * 2.6) - 0.1 * t * t) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        for i, (s, e) in enumerate(zip(pts, pts[1:])):
            ws = (0.02, 0.06, 0.075, 0.065, 0.04, 0.004)
            for sd in (-1, 1):
                for f_ in (1, -1):
                    R.quad(q1 if k % 2 else q2, [s, e, e + w * sd * ws[i + 1] - Z * 0.03, s + w * sd * ws[i] - Z * 0.03], Z * f_)
    d('leaf_b', lambda q: q.bm.from_mesh(_mesh(q1)))
    d('leaf', lambda q: q.bm.from_mesh(_mesh(q2)))
    p, d = on(isl, 'castaway', 'dark', V(hx - 0.17, hy - 0.2, zt), (0.17, 0.17), 0.58, lambda q: K.blend(q, [(V(0, 0.01, 0.2), (0.125, 0.11, 0.2)), (V(0, 0, 0.43), (0.095, 0.09, 0.09))], 0.035).tube([V(-0.11, 0, 0.3), V(-0.17, -0.05, 0.36), V(-0.14, -0.1, 0.46)], [0.035, 0.032, 0.012], seg=7).tube([V(0.11, 0, 0.3), V(0.17, -0.02, 0.22), V(0.18, -0.03, 0.14)], [0.035, 0.032, 0.012], seg=7), 12)
    d('white', lambda q: q.blob(V(0, -0.05, 0.2), (0.09, 0.075, 0.155), seg=12, rings=9).blob(V(-0.035, -0.055, 0.43), (0.045, 0.045, 0.055), seg=10, rings=7).blob(V(0.035, -0.055, 0.43), (0.045, 0.045, 0.055), seg=10, rings=7))
    d('beak', lambda q: q.cyl(V(0, -0.115, 0.415), 0.024, 0.06, axis=V(0, -1, -0.1), r2=0.003, seg=8).blob(V(-0.055, -0.06, 0.012), (0.05, 0.08, 0.02), seg=8, rings=5).blob(V(0.055, -0.06, 0.012), (0.05, 0.08, 0.02), seg=8, rings=5))
    d('black', lambda q: [q.blob(V(s * 0.035, -0.098, 0.445), (0.011, 0.008, 0.013), seg=7, rings=5) for s in (-1, 1)])
    R.sign(d, B, p, at_(V(hx - 0.17, hy - 0.2, zt), 12), 'HELP', o=(0.0, -0.17, 0.14), w=0.3, h=0.14, size=0.085)
    # ----- the fort, its king and his guard. It has taken a few socks
    fx, fy = 2.2, -2.3
    host = R.host_at(FLOOR, fx, fy)
    COL = ('red', 'yellow', 'blue', 'green')

    def blocks(d, L):
        by = {}
        for k, (a, b, c, e, f_, h) in enumerate(L):
            by.setdefault(COL[k % 4], []).append((a, b, c, e, f_, h))
        for m, v in by.items():
            d(m, lambda q: [q.box(V(a + 0.002, b + 0.002, c + 0.001), V(e - 0.002, f_ - 0.002, h - 0.001), 0.012) for a, b, c, e, f_, h in v])
    p, d = on(None, 'fort_wall', 'oak', V(fx, fy, z), (0.62, 0.17), 0.5, lambda q: q.box(V(-0.2, -0.1, 0.36), V(0.2, 0.1, 0.5), 0.012).box(V(-0.62, -0.1, 0.0), V(-0.42, 0.1, 0.18), 0.012), 0, at=(0.22, -0.17, 0.165), n=(0, -1, 0))
    fort = p
    L = [(-0.41, 0.0, -0.21), (0.21, 0.0, 0.41), (0.42, 0.0, 0.62), (-0.62, 0.18, -0.32), (-0.31, 0.18, -0.2), (0.2, 0.18, 0.5), (0.51, 0.18, 0.62), (-0.62, 0.36, -0.42), (-0.41, 0.36, -0.21), (0.21, 0.36, 0.41), (0.42, 0.36, 0.62)]
    blocks(d, [(a, -0.1, c, b, 0.1, c + (0.18 if c < 0.3 else 0.14)) for a, c, b in L])
    d('dark', lambda q: q.box(V(-0.2, -0.02, 0), V(0.2, 0.02, 0.36), 0))
    d('oak_b', lambda q: [q.box(V(a, -0.05, 0), V(a + 0.03, -0.02, 0.36), 0.003) for a in (-0.18, -0.09, 0.0, 0.09, 0.15)] and [q.box(V(-0.2, -0.055, b), V(0.2, -0.045, b + 0.03), 0.002) for b in (0.08, 0.24)])
    d('pink', lambda q: q.tube([V(0.36, -0.1, 0.5), V(0.38, -0.13, 0.42), V(0.36, -0.14, 0.28), V(0.43, -0.16, 0.24)], [0.045, 0.045, 0.045, 0.03], seg=8))
    zt = z + 0.5 + GAP
    for s in (-1, 1):
        p, d = on(fort, 'fort_tower', 'oak', V(fx + s * 0.45, fy, zt), (0.17, 0.165), 0.6, lambda q: q.box(V(-0.12, -0.12, 0), V(0.12, 0.12, 0.02), 0.004), -5 if s < 0 else 8, at=(0, -0.165, 0.41), n=(0, -1, 0))
        blocks(d, [(-0.1, -0.1, 0.17, 0.1, 0.1, 0.32), (-0.1, -0.1, 0.02, 0.1, 0.1, 0.169)])
        d('red' if s < 0 else 'blue', lambda q: q.cyl(V(0, 0, 0.42), 0.15, 0.2, r2=0.004, seg=4, smooth=False))
    k = pet('fort_king', 'bear', fx, fy, -8, 0.88, z=zt, host=fort, m='teddy', arms=((-0.17, -0.06, 0.34), (0.15, -0.1, 0.22)))
    k[1]('brass', lambda q: into(q, lambda s: s.cyl(V(0, 0, 0.1), 0.075, 0.03, seg=14) and [s.cyl(V(0.066 * math.cos(a), 0.066 * math.sin(a), 0.13), 0.02, 0.06, r2=0.002, seg=5) for a in (2 * PI * i / 7 for i in range(7))], k[1].head))
    k[1]('red', lambda q: K.torus(q, V(0, 0.01, 0.36), 0.09, 0.028, axis=V(0, -0.15, 1), seg=18, ring=6) and q.tube([V(0, 0.09, 0.35), V(0, 0.15, 0.2), V(0, 0.2, 0.02)], [0.05, 0.07, 0.09], seg=8))
    R.hold(k[1], 'oak', (-0.17, -0.07, 0.24), (-0.17, -0.07, 0.56), 0.013)
    k[1]('white', lambda q: q.prism([V(-0.17, -0.07, 0.55), V(-0.17, -0.07, 0.42), V(-0.34, -0.07, 0.44), V(-0.34, -0.07, 0.53)], Y * 0.008))
    p, d = pet('fort_guard', 'rabbit', 1.22, -2.42, -24, 0.95, arms=((-0.13, -0.13, 0.3), (0.16, -0.06, 0.36)))
    d('red', lambda q: q.cyl(V(-0.13, -0.17, 0.27), 0.14, 0.02, axis=V(0, -1, 0.1), seg=22, bev=0.005).cyl(V(-0.13, -0.19, 0.272), 0.026, 0.03, axis=V(0, -1, 0.1), seg=12))
    R.hold(d, 'oak', (0.17, -0.06, 0.02), (0.17, -0.06, 0.66), 0.012)
    d('yellow', lambda q: q.cyl(V(0.17, -0.06, 0.7), 0.03, 0.09, r2=0.055, seg=10))
    # a sock that got there, and one that nearly did
    for nm, m, x, y, t in (('sock', 'yellow', 2.95, -1.3, 30), ('sock', 'red', 0.2, -2.55, -40)):
        p, d = on(R.host_at(FLOOR, x, y), nm, m, V(x, y, z), (0.2, 0.165), 0.2, lambda q: q.tube(*K.flowing([V(-0.17, 0.05, 0.05), V(0.03, 0.04, 0.07), V(0.09, 0.02, 0.07), V(0.13, -0.11, 0.055)], [0.06, 0.06, 0.066, 0.045], 4), seg=10), t)
        d('white', lambda q: K.torus(q, V(-0.16, 0.05, 0.052), 0.055, 0.016, axis=X, seg=16, ring=5) and K.torus(q, V(-0.08, 0.048, 0.06), 0.059, 0.01, axis=X, seg=16, ring=5))


# ===================================================================== the grown-ups =====================================================================
def parents(P):
    z = ZF
    # ----- Dad got as far as page 7
    c = V(-2.36, -0.72, z)
    host = R.host_at(FLOOR, c.x, c.y)
    g = at_(c, 90)
    f = Fine()
    for lo, hi in (((-0.3, -0.36, 0.06), (0.3, 0.25, 0.42)), ((-0.42, 0.2515, 0.06), (0.42, 0.42, 1.06)), ((-0.44, -0.38, 0.06), (-0.3015, 0.25, 0.62)), ((0.3015, -0.38, 0.06), (0.44, 0.25, 0.62))):
        f.px.box(V(*lo), V(*hi), 0, g)
    f.px.box(V(-0.44, -0.38, 0), V(0.44, 0.42, 0.0585), 0, g)

    def chair(q):
        K.pillow(q, V(0, -0.06, 0.36), (0.62, 0.68, 0.26), n=12)
        q.box(V(-0.4, -0.33, 0.08), V(0.4, 0.38, 0.3), 0.03)
        q.box(V(-0.36, 0.24, 0.2), V(0.36, 0.4, 0.98), 0.06).blob(V(0, 0.32, 0.96), (0.33, 0.085, 0.13), seg=18, rings=8)
        for s in (-1, 1):
            q.box(V(s * 0.37 - 0.065, -0.36, 0.1), V(s * 0.37 + 0.065, 0.36, 0.54), 0.03).cyl(V(s * 0.37, 0.0, 0.56), 0.085, 0.76, axis=Y, seg=16)
    f.look(lambda q: into(q, chair, g))
    ch = part('armchair', 'chair', f)
    d = lambda m, fn: deco(ch, m, into(Shape(), fn, g))  # noqa: E731
    d('oak_b', lambda q: [q.cyl(V(a, b, 0.04), 0.035, 0.085, seg=8) for a in (-0.34, 0.34) for b in (-0.28, 0.32)])
    d('brass', lambda q: [q.blob(V(s * 0.37, -0.382, 0.56) + V(0.06 * math.cos(a), 0, 0.06 * math.sin(a)), (0.01,) * 3, seg=6, rings=4) for s in (-1, 1) for a in (k * PI / 4 for k in range(8))])
    for s, mc in ((-1, 0), (1, 0.1)):
        scr(ch, g @ V(s * 0.37, -0.38, 0.42), X, not mc, mc)
    anchor(host, c - Z * GAP, Z)
    anchor(ch, g @ V(0, -0.02, 0.42), Z)
    cd = g @ V(0, -0.02, 0.42 + GAP)
    p, d = on(None, 'dad', 'pyjama', cd, (0.2, 0.2), 0.9, lambda q: q.blob(V(0, 0.0, 0.14), (0.2, 0.16, 0.16), seg=16, rings=9), 90)
    fr = at_(cd + Z * 0.0, 90, 1.7)
    up = K.human(B, p, fr, 'pyjama', 'down', 14, 'denim', 'hair', 'skin', ((-0.12, -0.17, 0.12), (0.12, -0.17, 0.12)), 'short', 'plum', 26)
    U = lambda m, fn: deco(p, m, place(fn(Shape()), up))  # noqa: E731
    U('hair', lambda q: q.blob(V(0, -0.055, 0.355), (0.066, 0.045, 0.045), seg=12, rings=7))
    U('dark', lambda q: q.blob(V(0, -0.098, 0.362), (0.022, 0.008, 0.018), seg=10, rings=6))
    U('skin', lambda q: [q.blob(V(s * 0.03, -0.077, 0.41), (0.016, 0.008, 0.016), seg=8, rings=5) for s in (-1, 1)] and q)
    U('black', lambda q: ([K.torus(q, V(s * 0.034, -0.088, 0.407), 0.024, 0.004, axis=Y, seg=14, ring=4) for s in (-1, 1)] and q).tube([V(-0.044, -0.088, 0.405), V(-0.03, -0.088, 0.398), V(-0.018, -0.088, 0.405)], [0.003] * 3, seg=4).tube([V(0.044, -0.088, 0.405), V(0.03, -0.088, 0.398), V(0.018, -0.088, 0.405)], [0.003] * 3, seg=4))
    U('sand', lambda q: [q.blob(V(0.05 * math.cos(k * 2.4) * (0.4 + k / 14), 0.02 + 0.05 * math.sin(k * 2.4) * (0.4 + k / 14), 0.487 - 0.0016 * k), (0.012, 0.012, 0.008), seg=6, rings=4) for k in range(14)] and q)
    # tied to his chair, with the skipping rope
    d('yellow', lambda q: [into(q, lambda s: K.torus(s, V(0, 0, 0), 0.235, 0.016, seg=28, ring=6), Matrix.Translation((0, 0.04, 0.3 + 0.075 * k)) @ Matrix.Diagonal((1, 0.86, 1, 1))) for k in range(3)] and q.tube([V(0.1, -0.16, 0.44), V(0.15, -0.21, 0.36), V(0.12, -0.22, 0.24)], [0.013] * 3, seg=6))
    d('red', lambda q: q.cyl(V(0.115, -0.222, 0.17), 0.022, 0.15, axis=V(0.1, 0, 1), seg=10))
    # the book on his lap
    T = Matrix.Translation((0, -0.36, 0.2)) @ Matrix.Rotation(0.35, 4, 'X')
    d('red', lambda q: into(q, lambda s: [s.box(V(e * 0.13 - 0.125, -0.13, -0.012), V(e * 0.13 + 0.125, 0.13, 0.0), 0.004) for e in (-1, 1)], T))
    d('white', lambda q: into(q, lambda s: [s.box(V(e * 0.12 - 0.11, -0.115, 0.0), V(e * 0.12 + 0.11, 0.115, 0.022), 0.006) for e in (-1, 1)], T))
    q = Shape()
    G = at_(cd, 90) @ T
    for e, rows in ((-1, 6), (1, 2)):
        for j in range(rows):
            q.box(V(e * 0.12 - 0.08, 0.085 - 0.03 * j, 0.022), V(e * 0.12 + (0.08 if j < rows - 1 else 0.02), 0.093 - 0.03 * j, 0.0235), 0, G)
    decal(deco(p, 'dark', q))
    decal(deco(p, 'dark', K.letters(Shape(), '7', G @ K.frame(V(0.12, -0.05, 0.022), X, Y, Z), 0.075, 0.002, 0.003)))
    # his guard: a monkey with a ladle
    gx, gy = -1.72, -1.72
    p, d = pet('monkey_guard', 'bear', gx, gy, 38, 1.0, m='hair', arms=((-0.14, -0.1, 0.24), (0.17, -0.08, 0.36)))
    d('pale', lambda q: into(q, lambda s: s.blob(V(0, -0.055, 0.0), (0.075, 0.058, 0.075), seg=12, rings=8), d.head))
    d('black', lambda q: into(q, lambda s: [s.blob(V(e * 0.035, -0.115, 0.022), (0.011, 0.009, 0.014), seg=7, rings=5) for e in (-1, 1)], d.head))
    d('red', lambda q: into(q, lambda s: s.blob(V(0, 0.01, 0.055), (0.115, 0.105, 0.055), seg=14, rings=6).tube([V(0.09, 0.05, 0.05), V(0.16, 0.08, 0.02), V(0.17, 0.09, -0.05)], [0.02, 0.026, 0.008], seg=6), d.head))
    d('steel', lambda q: q.tube([V(0.17, -0.09, 0.22), V(0.18, -0.1, 0.62)], [0.012, 0.01], seg=7).blob(V(0.18, -0.13, 0.65), (0.055, 0.055, 0.04), seg=12, rings=7))
    # ----- Mum came to say that it was bedtime. That was an hour ago
    mx, my = LX - 0.165, 1.12

    def mum(p, k):
        patch(p, k, 1)
        q = Shape()
        q.lathe([(0.16, 0.05), (0.15, 0.2), (0.125, 0.42), (0.0, 0.43)], seg=18)
        for v in q.bm.verts:
            v.co *= k
        deco(p, 'plum', q)
        deco(p, 'yellow', Shape().cyl(V(0, 0, 0.315) * k, 0.142 * k, 0.03 * k, seg=20))
        deco(p, 'red', Shape().blob(V(0, 0.005, 0.68) * k, (0.095 * k, 0.09 * k, 0.05 * k), seg=14, rings=7).tube([V(0.08, 0.05, 0.67) * k, V(0.13, 0.07, 0.62) * k, V(0.13, 0.08, 0.53) * k], [0.018 * k, 0.022 * k, 0.006 * k], seg=6))
        q = Shape().cyl(V(-0.24, -0.17, 0.6) * k, 0.03 * k, 0.26 * k, axis=V(-0.35, -0.2, 1), seg=12)      # a rolling pin
        deco(p, 'oak', q)
        a = V(-0.35, -0.2, 1).normalized()
        deco(p, 'red', Shape().cyl((V(-0.24, -0.17, 0.6) + a * 0.16) * k, 0.012 * k, 0.07 * k, axis=a, seg=8).cyl((V(-0.24, -0.17, 0.6) - a * 0.16) * k, 0.012 * k, 0.07 * k, axis=a, seg=8))
    kid('mum', 'plum', 'skin', mx, my, ZF, 78, 1.42, 'hair', 'long', ((-0.2, -0.15, 0.53), (0.19, -0.06, 0.36)), mum, R.host_at(FLOOR, mx, my))
    # ----- the reading lamp
    x, y = -2.62, 0.33
    p, d = on(R.host_at(FLOOR, x, y), 'reading_lamp', 'brass', V(x, y, z), (0.19, 0.17), 1.62, lambda q: q.cyl(V(0, 0, 0.02), 0.17, 0.04, seg=24, bev=0.01).cyl(V(0, 0, 0.68), 0.018, 1.3, seg=10), 90, at=(0, 0, 1.62))
    d('cream', lambda q: q.lathe([(0.21, 1.26), (0.13, 1.58), (0.0, 1.585), (0.0, 1.57), (0.12, 1.565), (0.2, 1.26)], seg=26))
    d('lamp', lambda q: q.blob(V(0, 0, 1.36), (0.07, 0.07, 0.09), seg=12, rings=8))
    d('plum', lambda q: K.torus(q, V(0, 0, 1.265), 0.206, 0.012, seg=26, ring=5))


# ===================================================================== the furniture =====================================================================
def furniture(P):
    z = ZF
    # ----- a chest of drawers in the corner, with the dolls' house on it. The dolls are awake too
    x0, x1, y0, y1 = -2.02, -1.1, 1.76, BY - GAP
    H = 0.8
    f = Fine()
    f.px.box(V(x0, y0 + 0.05, z), V(x1, y1, z + H), 0)
    f.look(lambda q: q.box(V(x0 + 0.01, y0 + 0.052, z + 0.06), V(x1 - 0.01, y1, z + H - 0.04), 0.01).box(V(x0 - 0.02, y0 + 0.02, z + H - 0.05), V(x1 + 0.02, y1, z + H), 0.012))
    f.look(lambda q: [q.box(V(a - 0.03, b - 0.03, z), V(a + 0.03, b + 0.03, z + 0.08), 0.005) for a in (x0 + 0.05, x1 - 0.05) for b in (y0 + 0.1, y1 - 0.05)])
    cd = part('chest_of_drawers', 'wardrobe', f)
    for k in range(2):
        a = z + 0.1 + 0.34 * k
        f = Fine()
        f.px.box(V(x0 + 0.03, y0 - 0.105, a), V(x1 - 0.03, y0 + 0.043, a + 0.31), 0)
        f.look(lambda q: q.box(V(x0 + 0.03, y0 - (0.02 if k else 0.1), a), V(x1 - 0.03, y0 + 0.043, a + 0.31), 0.012))
        p = part('drawer', 'drawer', f)
        yk = y0 - (0.02 if k else 0.1)
        deco(p, 'white', Shape().blob(V(x0 + 0.22, yk - 0.03, a + 0.17), (0.035,) * 3, seg=12, rings=8).blob(V(x1 - 0.22, yk - 0.03, a + 0.17), (0.035,) * 3, seg=12, rings=8))
        scr(p, V((x0 + x1) / 2 + (0.25 if k else -0.25), y0 - 0.105, a + 0.155), -Y, True)
    anchor(R.host_at(FLOOR, -1.7, 2.0), V(-1.75, 1.99, FZ), Z)
    zt = z + H + GAP
    c = V((x0 + x1) / 2, 1.97, zt)
    p, d = on(cd, 'dolls_house', 'pink', c, (0.42, 0.185), 1.0, lambda q: q.box(V(-0.4, -0.16, 0), V(0.4, 0.18, 0.62), 0.006).prism([V(-0.4, -0.16, 0.615), V(0.4, -0.16, 0.615), V(0, -0.16, 0.95)], Y * 0.34), 0, at=(0, -0.185, 0.72), n=(0, -1, 0))
    d('duvet', lambda q: [q.prism([V(s * 0.46, -0.185, 0.56), V(0, -0.185, 0.95), V(0, -0.185, 1.0), V(s * 0.5, -0.185, 0.58)], Y * 0.375) for s in (-1, 1)] and q.box(V(0.2, -0.05, 0.75), V(0.3, 0.05, 1.0), 0.006))
    d('lamp', lambda q: [q.box(V(a - 0.09, -0.167, b), V(a + 0.09, -0.16, b + 0.19), 0) for a, b in ((-0.25, 0.36), (0.0, 0.36), (0.25, 0.36), (-0.25, 0.07), (0.25, 0.07))])
    d('white', lambda q: [q.box(V(a - 0.105, -0.172, b - 0.015), V(a + 0.105, -0.158, b), 0).box(V(a - 0.105, -0.172, b + 0.19), V(a + 0.105, -0.158, b + 0.205), 0).box(V(a - 0.105, -0.172, b), V(a - 0.09, -0.158, b + 0.19), 0).box(V(a + 0.09, -0.172, b), V(a + 0.105, -0.158, b + 0.19), 0).box(V(a - 0.006, -0.17, b), V(a + 0.006, -0.158, b + 0.19), 0) for a, b in ((-0.25, 0.36), (0.0, 0.36), (0.25, 0.36), (-0.25, 0.07), (0.25, 0.07))])
    d('green', lambda q: q.box(V(-0.075, -0.172, 0), V(0.075, -0.158, 0.27), 0.004))
    d('dark', lambda q: [q.blob(V(a, -0.168, b), (0.035, 0.005, 0.04), seg=10, rings=6).box(V(a - 0.04, -0.17, b - 0.1), V(a + 0.04, -0.166, b - 0.03), 0) for a, b in ((-0.21, 0.46), (0.03, 0.47), (0.21, 0.17))] and [q.prism([V(a - 0.06, -0.169, b + 0.025), V(a + 0.06, -0.169, b + 0.025), V(a, -0.169, b + 0.08)], Y * 0.004) for a, b in ((-0.21, 0.46), (0.21, 0.17))])
    write(p, 'white', '7', at_(c), (0, -0.173, 0.2), 0.06)
    # ----- the wardrobe: tidied, he said
    x0, x1, y0, y1, H = 1.72, 3.16, 1.5, BY - GAP, 2.14
    f = Fine()
    e = 0.0015
    for lo, hi in (((x0, y0, z), (x1, y1, z + 0.16)), ((x0, y0, z + H - 0.16), (x1, y1, z + H)), ((x0, y0, z + 0.16 + e), (x0 + 0.06, y1, z + H - 0.16 - e)), ((x1 - 0.06, y0, z + 0.16 + e), (x1, y1, z + H - 0.16 - e)), ((x0 + 0.06 + e, y1 - 0.15, z + 0.16 + e), (x1 - 0.06 - e, y1, z + H - 0.16 - e))):
        f.box(V(*lo), V(*hi), 0, step=0.25)
    w = part('wardrobe', 'wardrobe', f, bev=0.012)
    xm = (x0 + x1) / 2
    deco(w, 'wardrobe', Shape().prism([V(xm + 0.7 * math.cos(PI * k / 14), y0 - 0.03, z + H - 0.05 + 0.2 * math.sin(PI * k / 14)) for k in range(15)], Y * 0.06).box(V(x0 - 0.03, y0 - 0.04, z + H - 0.07), V(x1 + 0.03, y1, z + H + 0.0), 0.012).box(V(x0 - 0.02, y0 - 0.03, z), V(x1 + 0.02, y0 + 0.02, z + 0.12), 0.012))
    deco(w, 'moon', Shape().cyl(V(xm, y0 - 0.035, z + H + 0.03), 0.075, 0.02, axis=Y, seg=20))
    # inside, everything that still hangs: one coat on seven hangers' worth of rail
    q = Shape().cyl(V(xm, 1.82, z + H - 0.32), 0.02, x1 - x0 - 0.12, axis=X, seg=10)
    for k, a in enumerate((-0.58, -0.5, -0.3, -0.14, 0.2, 0.34, 0.5)):
        K.torus(q, V(xm + a, 1.82, z + H - 0.345), 0.024, 0.005, axis=X, seg=10, ring=4)
        q.tube([V(xm + a, 1.67, z + H - 0.45), V(xm + a, 1.82, z + H - 0.38), V(xm + a, 1.97, z + H - 0.45), V(xm + a, 1.67, z + H - 0.45)], [0.008] * 4, seg=5)
    deco(w, 'steel', q)
    q = Shape().lathe([(0.12, -0.78), (0.17, -0.77), (0.13, -0.4), (0.14, -0.12), (0.05, 0.0), (0.0, 0.0)], seg=16)
    for v in q.bm.verts:
        v.co = V(v.co.x * 0.5, v.co.y * 0.95, v.co.z)
    for s in (-1, 1):
        q.tube([V(0, s * 0.1, -0.07), V(-0.01, s * 0.16, -0.25), V(-0.02, s * 0.15, -0.44)], [0.045, 0.045, 0.042], seg=8)
    place(q, Matrix.Translation(V(xm + 0.2, 1.8, z + H - 0.4)) @ Matrix.Rotation(-0.9, 4, 'Z'))
    deco(w, 'yellow', q)
    for a, mc in ((0.35, 0), (-0.35, 0.1)):
        scr(w, V(xm + a, 1.86, z + H), Z, not mc, mc)
    scr(w, V(x1, 1.8, z + 0.9), X, min_cx=0.15)
    anchor(R.host_at(FLOOR, xm, 1.85), V(xm - 0.45, 1.85, FZ), Z)
    anchor(R.host_at(FLOOR, xm, 1.85), V(xm + 0.45, 1.85, FZ), Z)
    # its doors stand wide open
    for s, xh in ((-1, x0), (1, x1)):
        f = Fine()
        lo, hi = (xh - 0.16, xh - GAP) if s < 0 else (xh + GAP, xh + 0.16)
        f.px.box(V(lo, y0 - 0.68, z + 0.15), V(hi, y0 - 0.02 if s < 0 else y0 - 0.02, z + H - 0.12), 0)
        m = (lo + hi) / 2
        f.look(lambda q: q.box(V(m - 0.03, y0 - 0.68, z + 0.15), V(m + 0.03, y0 - 0.02, z + H - 0.12), 0.01))
        p = part('wardrobe_door', 'wardrobe', f)
        q = Shape()
        for v0, v1 in ((0.25, 0.85), (0.95, H - 0.22)):
            for e_ in (-1, 1):
                q.box(V(m + e_ * 0.03 - 0.012, y0 - 0.6, z + v0), V(m + e_ * 0.03 + 0.012, y0 - 0.1, z + v1), 0.008)
        deco(p, 'drawer', q)
        deco(p, 'brass', Shape().blob(V(m - 0.05, y0 - 0.63, z + 1.05), (0.028,) * 3, seg=10, rings=7).blob(V(m + 0.05, y0 - 0.63, z + 1.05), (0.028,) * 3, seg=10, rings=7))
        if s > 0:
            deco(p, 'white', Shape().box(V(m - 0.052, y0 - 0.56, z + 1.3), V(m - 0.04, y0 - 0.14, z + 1.62), 0))
            for k, t in enumerate(('IK HEB', 'OPGERUIMD')):
                R.words(B, p, 'red', t, V(m - 0.053, y0 - 0.35, z + 1.52 - 0.11 * k), -X, 0.06, 0.004, 0.003)
        scr(p, V(lo if s < 0 else hi, y0 - 0.35, z + 1.05), X * s, True)
        if s > 0:
            scr(p, V(m, y0 - 0.68, z + 0.5), -Y, min_cx=0.15)
    # ----- and what came out of it when it opened
    hx, hy = 2.44, 1.13
    host = R.host_at(FLOOR, hx, hy)

    def pile(q):
        K.blend(q, [(V(0, 0.02, 0.12), (0.54, 0.29, 0.16)), (V(-0.15, 0.12, 0.3), (0.28, 0.17, 0.16)), (V(0.2, 0.06, 0.26), (0.26, 0.2, 0.14))], 0.055)
    p, d = on(host, 'avalanche', 'pyjama', V(hx, hy, z), (0.56, 0.31), 0.44, pile, 0, at=(-0.36, -0.31, 0.2), n=(0, -1, 0))
    av = p
    # shirts, trousers and socks, flat over the heap
    tee = ((-0.1, -0.16), (0.1, -0.16), (0.1, 0.04), (0.16, 0.0), (0.21, 0.07), (0.1, 0.16), (0.04, 0.14), (-0.04, 0.14), (-0.1, 0.16), (-0.21, 0.07), (-0.16, 0.0), (-0.1, 0.04))
    pants = ((-0.1, 0.16), (0.1, 0.16), (0.13, -0.17), (0.03, -0.17), (0.0, 0.03), (-0.03, -0.17), (-0.13, -0.17))
    for m, o, t, rx, ry, k, L in (('red', (-0.3, -0.2, 0.27), 15, -0.95, 0, 1.0, tee), ('denim', (0.03, -0.25, 0.23), -14, -1.0, 0, 1.15, pants), ('yellow', (0.36, -0.17, 0.25), 24, -0.8, 0.3, 1.0, tee),
                                  ('white', (-0.02, 0.0, 0.42), 60, -0.2, 0, 1.0, tee), ('plum', (0.47, 0.08, 0.2), 80, -0.7, 0.3, 0.9, pants), ('pink', (-0.48, 0.05, 0.2), -80, -0.8, 0, 0.9, tee)):
        T = Matrix.Translation(V(*o)) @ Matrix.Rotation(math.radians(t), 4, 'Z') @ Matrix.Rotation(-rx, 4, 'X') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Scale(k, 4)
        d(m, lambda q: into(q, lambda s: s.prism([V(a, b, 0) for a, b in L], Z * 0.035, 0.01), T))
    zt = z + 0.44 + GAP
    p, d = on(av, 'football', 'white', V(hx - 0.3, hy + 0.1, zt), (0.17, 0.17), 0.36, lambda q: q.blob(V(0, 0, 0.17), (0.18,) * 3, seg=24, rings=14))
    ico = [V(0, 0, 1), V(0, 0, -1)] + [V(math.cos(a) * 0.894, math.sin(a) * 0.894, s * 0.447) for s, o in ((1, 0), (-1, PI / 5)) for a in (o + 2 * PI * k / 5 for k in range(5))]
    tilt = Matrix.Rotation(0.5, 3, 'X')
    d('black', lambda q: [q.cyl(V(0, 0, 0.17) + (tilt @ n) * 0.17, 0.062, 0.026, axis=tilt @ n, seg=5, smooth=False) for n in ico])
    p, d = on(av, 'toy_robot', 'steel', V(hx + 0.27, hy + 0.02, zt), (0.17, 0.165), 0.56, lambda q: q.box(V(-0.11, -0.07, 0.12), V(0.11, 0.07, 0.34), 0.012).box(V(-0.085, -0.065, 0.37), V(0.085, 0.065, 0.52), 0.012).cyl(V(0, 0, 0.355), 0.03, 0.05, seg=10), 16)
    d('red', lambda q: [q.box(V(s * 0.06 - 0.035, -0.09, 0), V(s * 0.06 + 0.035, 0.06, 0.045), 0.008).cyl(V(s * 0.06, 0, 0.08), 0.025, 0.09, seg=9).tube([V(s * 0.11, 0, 0.3), V(s * 0.17, -0.02, 0.24), V(s * 0.17, -0.1, 0.24)], [0.026, 0.024, 0.024], seg=7) for s in (-1, 1)] and q.cyl(V(0, 0, 0.54), 0.006, 0.06, seg=5).blob(V(0, 0, 0.58), (0.02,) * 3, seg=8, rings=6))
    d('lamp', lambda q: [q.cyl(V(s * 0.038, -0.067, 0.455), 0.022, 0.012, axis=Y, seg=12) for s in (-1, 1)] and q.box(V(-0.07, -0.076, 0.24), V(0.07, -0.068, 0.3), 0.003))
    d('black', lambda q: q.box(V(-0.05, -0.069, 0.395), V(0.05, -0.063, 0.41)))
    write(p, 'dark', '7', at_(V(hx + 0.27, hy + 0.02, zt), 16), (0, -0.071, 0.18), 0.07)
    sx, sy = 1.32, 1.45
    p, d = on(R.host_at(FLOOR, sx, sy), 'skateboard', 'green', V(sx, sy, z), (0.36, 0.17), 0.17, lambda q: q.tube([V(-0.36, 0, 0.15), V(-0.27, 0, 0.115), V(0.27, 0, 0.115), V(0.36, 0, 0.15)], [0.02] * 4, seg=6).box(V(-0.3, -0.1, 0.105), V(0.3, 0.1, 0.13), 0.008).cyl(V(-0.3, 0, 0.125), 0.098, 0.025, seg=18).cyl(V(0.3, 0, 0.125), 0.098, 0.025, seg=18), -28)
    d('red', lambda q: [q.cyl(V(a, b, 0.045), 0.045, 0.04, axis=Y, seg=14) for a in (-0.22, 0.22) for b in (-0.09, 0.09)])
    d('steel', lambda q: [q.box(V(a - 0.03, -0.09, 0.05), V(a + 0.03, 0.09, 0.1), 0.004) for a in (-0.22, 0.22)])
    # on top: a suitcase with somebody who's hiding from bedtime, and a globe
    zt = z + H + GAP
    p, d = on(w, 'suitcase', 'terra', V(xm - 0.36, 1.86, zt + 0.0), (0.33, 0.2), 0.36, lambda q: q.box(V(-0.33, -0.2, 0), V(0.33, 0.2, 0.32), 0.035), 0)
    d('oak_b', lambda q: [q.box(V(a - 0.025, -0.206, -0.0), V(a + 0.025, 0.206, 0.326), 0.004) for a in (-0.2, 0.2)] and q.tube([V(-0.08, -0.2, 0.2), V(-0.07, -0.25, 0.2), V(0.07, -0.25, 0.2), V(0.08, -0.2, 0.2)], [0.015] * 4, seg=7))
    d('yellow', lambda q: q.cyl(V(0.0, -0.2, 0.09), 0.06, 0.008, axis=Y, seg=18))
    d('blue', lambda q: q.box(V(-0.15, -0.204, 0.05), V(-0.07, -0.198, 0.14)).box(V(0.07, -0.204, 0.06), V(0.16, -0.198, 0.13)))
    p, d = on(w, 'globe', 'sea', V(xm + 0.33, 1.86, zt), (0.17, 0.17), 0.46, lambda q: q.blob(V(0, 0, 0.27), (0.16,) * 3, seg=22, rings=14))
    d('leaf_b', lambda q: [q.blob(V(*c), k, seg=10, rings=6) for c, k in (((-0.06, -0.12, 0.33), (0.06, 0.05, 0.05)), ((0.05, -0.125, 0.22), (0.05, 0.04, 0.06)), ((0.12, 0.02, 0.32), (0.045, 0.06, 0.05)), ((-0.1, 0.06, 0.2), (0.06, 0.07, 0.05)))])
    d('brass', lambda q: q.lathe([(0.11, 0), (0.1, 0.02), (0.02, 0.05), (0.015, 0.11), (0, 0.11)], seg=18) and K.torus(q, V(0, 0, 0.27), 0.178, 0.01, axis=Y, seg=22, ring=5, a0=-95, a1=95))
    # ----- the curtains: one tied back, and one that became somebody's cape
    um = (WIN[0] + WIN[1]) / 2
    for s in (-1, 1):
        cx = um + s * 1.0
        Pn, n, m = [], 27, 10
        zt0, zb = 4.36, 2.98
        for i in range(n + 1):
            row = []
            for j in range(m + 1):
                v = j / m
                tie = math.exp(-((v - 0.62) / 0.17) ** 2)
                wd = 0.42 * (1 - 0.42 * tie) * (1 + 0.1 * v)
                u = i / n - 0.5
                row.append(V(cx + u * wd + s * 0.07 * tie, BY - 0.12 + math.sin(u * 2 * PI * 4.5 + 0.6 * math.sin(3 * v)) * (0.035 - 0.012 * tie), zt0 - v * (zt0 - zb)))
            Pn.append(row)
        f = Fine()
        f.px.box(V(cx - 0.21, BY - 0.19, zb), V(cx + 0.21, BY - 0.04, zt0), 0)
        f.look(lambda q: K.sheet(q, list(reversed(Pn)), -0.014))
        p = part('curtain', 'curtain', f)
        q = Shape()
        K.torus(q, V(cx + s * 0.07, BY - 0.12, zt0 - 0.62 * (zt0 - zb)), 0.13, 0.02, seg=22)
        for v in q.bm.verts:
            v.co.y = BY - 0.12 + (v.co.y - BY + 0.12) * 0.5
        deco(p, 'moon', q)
        scr(p, V(cx - s * 0.02, BY - 0.19, 4.15), -Y, True)
    f = solid(V(um - 1.3, BY - 0.15, 4.37), V(um + 1.3, BY - 0.01, 4.43 + 0.08), lambda q: q.cyl(V(um, BY - 0.12, 4.4), 0.022, 2.6, axis=X, seg=10).blob(V(um - 1.32, BY - 0.12, 4.4), (0.045,) * 3, seg=12, rings=8).blob(V(um + 1.32, BY - 0.12, 4.4), (0.045,) * 3, seg=12, rings=8).box(V(um - 0.05, BY - 0.13, 4.37), V(um + 0.05, BY - 0.012, 4.46), 0.01))
    p = part('curtain_rail', 'brass', f)
    scr(p, V(um, BY - 0.15, 4.44), -Y, True)
    # ----- on the left wall: the rules of the house, and a clock that says that it's far too late
    o = LEFT.at(-1.08, GAP, 3.72)
    f = solid(o + V(0, -0.3, -0.4), o + V(0.1, 0.3, 0.4), lambda q: q.box(o + V(0, -0.29, -0.39), o + V(0.03, 0.29, 0.39), 0.006))
    p = part('bedtime_rules', 'white', f)
    for t, m, h, u in (('BEDTIJD', 'red', 0.095, 0.29), ('7 UUR', 'red', 0.095, 0.15), ('1 VERHAAL', 'dark', 0.05, 0.02), ('1 KUS', 'dark', 0.05, -0.07), ('GEEN SCHIP', 'dark', 0.05, -0.16)):
        R.words(B, p, m, t, o + V(0.031, 0, u), X, h, 0.004, 0.003)
    scr(p, o + V(0.1, 0, -0.27), X, True)
    o = LEFT.at(-0.12, GAP, 3.86)
    f = solid(o + V(0, -0.24, -0.27), o + V(0.15, 0.24, 0.36), lambda q: q.box(o + V(0, -0.2, -0.22), o + V(0.12, 0.2, 0.14), 0.01).prism([o + V(0, -0.27, 0.1), o + V(0, 0.27, 0.1), o + V(0, 0, 0.36)], X * 0.15))
    p = part('cuckoo_clock', 'oak_b', f)
    deco(p, 'cream', Shape().cyl(o + V(0.122, 0, -0.04), 0.145, 0.012, axis=X, seg=26))
    q = Shape()
    for k in range(12):
        a = PI * k / 6
        q.box(V(-0.004, 0.11, 0), V(0.004, 0.13, 0.004), 0, K.frame(o + V(0.128, 0, -0.04), Y * math.cos(a) + Z * math.sin(a), Y * -math.sin(a) + Z * math.cos(a), X))
    for a, ln, w in ((55, 0.075, 0.009), (-90, 0.11, 0.007)):
        a = math.radians(a)
        K.bar(q, o + V(0.133, 0, -0.04), o + V(0.133, math.cos(a) * ln, -0.04 + math.sin(a) * ln), w * 2, 0.005, side=V(0, -math.sin(a), math.cos(a)))
    decal(deco(p, 'black', q))
    q = Shape().blob(o + V(0.17, 0, 0.19), (0.045, 0.04, 0.045), seg=12, rings=8)
    deco(p, 'greycat', q)
    deco(p, 'white', Shape().blob(o + V(0.205, -0.018, 0.2), (0.014, 0.017, 0.017), seg=8, rings=5).blob(o + V(0.205, 0.018, 0.2), (0.014, 0.017, 0.017), seg=8, rings=5))
    deco(p, 'black', Shape().blob(o + V(0.217, -0.018, 0.2), (0.005, 0.008, 0.008), seg=6, rings=4).blob(o + V(0.217, 0.018, 0.2), (0.005, 0.008, 0.008), seg=6, rings=4))
    deco(p, 'beak', Shape().cyl(o + V(0.222, 0, 0.185), 0.01, 0.03, axis=V(1, 0, -0.5), r2=0.002, seg=6))
    deco(p, 'bark', Shape().tube([o + V(0.06, -0.08, -0.22), o + V(0.06, -0.08, -0.42)], [0.004, 0.004], seg=4).tube([o + V(0.06, 0.08, -0.22), o + V(0.06, 0.08, -0.52)], [0.004, 0.004], seg=4).cyl(o + V(0.06, -0.08, -0.46), 0.028, 0.09, seg=8).cyl(o + V(0.06, 0.08, -0.56), 0.028, 0.09, seg=8))
    scr(p, o + V(0.15, 0.0, -0.17), X, True)
    # ----- drawings on the back wall, right of the window
    o = BACK.at(1.22, GAP, 3.52)
    f = solid(o + V(-0.24, -0.1, -0.31), o + V(0.24, 0, 0.31), lambda q: q.box(o + V(-0.23, -0.012, -0.3), o + V(0.23, 0, 0.3), 0.003))
    p = part('drawing', 'cream', f)
    s = {m: Shape() for m in ('sea', 'red', 'white', 'yellow', 'dark')}
    Q = lambda m, L: R.quad(s[m], [o + V(a, -0.0145 - 0.001 * ('sea', 'red', 'white', 'yellow', 'dark').index(m), b) for a, b in L], -Y)  # noqa: E731,B023
    Q('sea', ((-0.2, -0.27), (0.2, -0.27), (0.2, -0.13), (-0.2, -0.13)))
    Q('red', ((-0.14, -0.11), (0.14, -0.11), (0.09, -0.2), (-0.09, -0.2)))
    Q('white', ((-0.005, -0.1), (0.12, -0.07), (-0.005, 0.13)))
    Q('white', ((-0.02, -0.1), (-0.12, -0.07), (-0.02, 0.1)))
    Q('yellow', [(-0.13 + 0.05 * math.cos(a), 0.22 + 0.05 * math.sin(a)) for a in (2 * PI * i / 14 for i in range(14))])
    R.paint(B, p, s)
    R.words(B, p, 'dark', 'VOOR PAPA', o + V(0.03, -0.0135, 0.23 - 0.05), -Y, 0.034, 0.003, 0.002)
    scr(p, o + V(0.1, -0.1, 0.02), -Y, True)


# ===================================================================== outside =====================================================================
def klaas():
    """He threw it from too far away."""
    yo = BY - OUT
    # ----- the steps, and Klaas Vaak half through the window
    sx, sy = -0.55, 2.96
    host = R.host_at(YARD, sx, sy)
    hs = 0.72

    def steps(q):
        for k in range(3):
            zz = hs * (k + 1) / 3
            q.box(V(-0.22, -0.2 + 0.1 * k, zz - 0.035), V(0.22, -0.04 + 0.1 * k if k < 2 else 0.2, zz), 0.006)
        for s in (-1, 1):
            K.bar(q, V(s * 0.225, -0.21, 0.0), V(s * 0.225, 0.02, hs - 0.02), 0.05, 0.03, side=X)
            K.bar(q, V(s * 0.225, 0.22, 0.0), V(s * 0.225, 0.14, hs - 0.02), 0.04, 0.03, side=X)
    p, d = on(host, 'steps', 'yellow', V(sx, sy, ZL), (0.27, 0.22), hs, steps, 180, at=(0, -0.22, 0.36), n=(0, -1, 0))
    c = V(sx, sy - 0.11, ZL + hs + GAP)
    k = 1.06 / 0.72

    def look(p, k):
        deco(p, 'plum', Shape().tube(*K.flowing([V(0, 0.01, 0.67) * k, V(0, 0.03, 0.79) * k, V(0.08, 0.05, 0.86) * k, V(0.16, 0.05, 0.78) * k], [0.09 * k, 0.065 * k, 0.04 * k, 0.012 * k], 4), seg=12))
        deco(p, 'moon', Shape().blob(V(0.165, 0.05, 0.76) * k, (0.028 * k,) * 3, seg=10, rings=7))
        deco(p, 'beard', K.torus(Shape(), V(0, 0.005, 0.665) * k, 0.082 * k, 0.018 * k, axis=V(0, 0.1, 1), seg=20, ring=6).blob(V(0, -0.07, 0.55) * k, (0.066 * k, 0.045 * k, 0.085 * k), seg=12, rings=8))
        deco(p, 'plum', Shape().lathe([(0.15 * k, 0.12 * k), (0.14 * k, 0.25 * k), (0.12 * k, 0.42 * k), (0.0, 0.43 * k)], seg=18))
        q = Shape()
        for a, b in ((0.3, 0.2), (1.4, 0.3), (2.6, 0.22), (3.8, 0.33), (5.0, 0.2), (4.4, 0.16), (2.0, 0.17)):
            n = V(math.cos(a), math.sin(a), 0)
            R.star(q, (n * (0.158 - 0.1 * (b - 0.12)) + Z * b) * k, Z.cross(n), n, 0.034 * k)
        decal(deco(p, 'star', q))
        # a bag over his arm
        deco(p, 'card', Shape().blob(V(-0.2, -0.04, 0.24) * k, (0.09 * k, 0.08 * k, 0.11 * k), seg=14, rings=9).cyl(V(-0.2, -0.04, 0.36) * k, 0.045 * k, 0.05 * k, r2=0.07 * k, seg=12))
    p = kid('klaas_vaak', 'plum', 'dark', c.x, c.y, c.z, -8, 1.06, 'beard', 'short', ((-0.19, -0.05, 0.39), (0.17, -0.24, 0.5)), look, None)
    anchor(bpy.data.objects['steps'], c - Z * GAP, Z)
    # the sand: over the ship, and down on Dad
    h = at_(c, -8) @ (V(0.17, -0.27, 0.51) * k)
    e = V(-2.3, -0.74, ZF + 1.42)
    q, q2 = Shape(), Shape()
    r = random.Random(9)
    for i in range(125):
        t = (i / 124) ** 0.9
        o = h.lerp(e, t) + Z * (0.62 * math.sin(PI * t) * (1 - 0.35 * t)) + V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)) * (0.02 + 0.055 * t)
        if o.y > BY - 0.4 and not (WIN[0] + 0.08 < o.x < WIN[1] - 0.08 and WIN[2] + 0.06 < o.z < WIN[3] - 0.06):
            o.z = min(o.z, WIN[3] - 0.15)
        if i % 7 == 0:
            K.leaf(q2, o, X * 0.045, Z * 0.014, 0, -Y)
            K.leaf(q2, o, Z * 0.045, X * 0.014, 0, -Y)
            K.leaf(q2, o, Y * 0.045, Z * 0.014, 0, X)
        else:
            s = r.uniform(0.008, 0.017)
            q.blob(o, (s, s, s), seg=4, rings=3)
    decal(deco(p, 'sand', q))
    decal(deco(p, 'star', q2))
    # ----- his cart: a cargo bike that flies by night
    bx_, by_ = -2.55, 3.12
    p, d = stand('night_bike', 'curtain', bx_, by_, (0.66, 0.2), 0.62, lambda q: q.prism([V(-0.62, -0.17, 0.5), V(-0.54, -0.17, 0.16), V(-0.02, -0.17, 0.16), V(0.04, -0.17, 0.5)], Y * 0.34, 0.012).tube([V(0.0, 0, 0.2), V(0.25, 0, 0.17), V(0.36, 0, 0.42)], [0.022] * 3, seg=7).tube([V(0.25, 0, 0.17), V(0.52, 0, 0.17)], [0.02, 0.02], seg=7).tube([V(0.52, 0, 0.17), V(0.34, 0, 0.36)], [0.016, 0.016], seg=7).tube([V(0.02, 0, 0.3), V(0.08, 0, 0.6)], [0.018, 0.018], seg=7), 180, reg=YARD, at=(0.36, 0, 0.62))
    d('black', lambda q: [K.torus(q, V(a, b, r_), r_ - 0.018, 0.018, axis=Y, seg=22, ring=6) for a, b, r_ in ((-0.34, -0.19, 0.13), (-0.34, 0.19, 0.13), (0.52, 0, 0.17))] and q.blob(V(0.36, 0, 0.47), (0.09, 0.055, 0.03), seg=12, rings=6).tube([V(0.12, -0.13, 0.62), V(0.08, 0, 0.61), V(0.12, 0.13, 0.62)], [0.013] * 3, seg=6))
    d('steel', lambda q: [K.spokes(q, V(a, b, r_), Y, r_ - 0.02, 8, 0.006, 0.006) for a, b, r_ in ((-0.34, -0.19, 0.13), (-0.34, 0.19, 0.13), (0.52, 0, 0.17))] and K.torus(q, V(0.25, 0, 0.17), 0.045, 0.008, axis=Y, seg=14, ring=5))
    d('moon', lambda q: q.cyl(V(-0.6, 0, 0.36), 0.05, 0.05, axis=X, seg=14))
    d('card', lambda q: [q.blob(V(a, b, 0.5), (0.12, 0.1, 0.1), seg=12, rings=8) for a, b in ((-0.45, 0.02), (-0.2, 0.05), (-0.32, -0.06))])
    g = at_(V(bx_, by_, ZL), 180)
    write(p, 'moon', 'NACHTZWALUW', g, (-0.29, -0.171, 0.4), 0.05)
    write(p, 'moon', 'KLAAS VAAK EN ZN', g, (-0.29, -0.171, 0.29), 0.04)
    # ----- what's left of tonight's stock
    x, y = 0.75, 3.2
    p, d = stand('sleeping_sand', 'card', x, y, (0.27, 0.2), 0.56, lambda q: K.blend(q, [(V(0, 0, 0.18), (0.22, 0.17, 0.19)), (V(0, 0, 0.36), (0.15, 0.12, 0.1))], 0.04).cyl(V(0, 0, 0.47), 0.07, 0.1, r2=0.12, seg=16), 186, reg=YARD)
    d('red', lambda q: K.torus(q, V(0, 0, 0.43), 0.075, 0.016, seg=18, ring=6))
    d('sand', lambda q: q.blob(V(0, 0, 0.5), (0.1, 0.1, 0.05), seg=14, rings=6))
    d('white', lambda q: q.box(V(-0.17, -0.185, 0.12), V(0.17, -0.16, 0.3), 0.004))
    g = at_(V(x, y, ZL), 186)
    write(p, 'dark', 'SLAAPZAND', g, (0, -0.186, 0.24), 0.037)
    write(p, 'dark', '7 KILO', g, (0, -0.186, 0.17), 0.035)
    x, y = 1.42, 3.22
    p, d = stand('empty_bags', 'card_b', x, y, (0.3, 0.2), 0.3, lambda q: [into(q, lambda s: K.pillow(s, V(0, 0, 0), (0.46, 0.34, 0.09), n=9), Matrix.Translation(V(0.02 * k, 0, 0.05 + 0.075 * k)) @ Matrix.Rotation(0.3 * k - 0.2, 4, 'Z')) for k in range(3)], 176, reg=YARD)
    d('white', lambda q: q.box(V(-0.1, -0.1, 0.235), V(0.12, 0.06, 0.25), 0.003))
    decal(deco(p, 'red', K.letters(Shape(), 'OP', at_(V(x, y, ZL), 176) @ K.frame(V(0.01, -0.02, 0.25), X, Y, Z), 0.1, 0.004, 0.004)))


def garden(P, F, caps):
    """Where he didn't miss: everybody is asleep."""
    yo = BY - OUT
    # a gnome with his nightcap on, flat on his back
    x, y = -1.22, 3.2
    p, d = stand('sleeping_gnome', 'blue', x, y, (0.36, 0.18), 0.32, lambda q: K.blend(q, [(V(0.03, 0, 0.12), (0.16, 0.115, 0.115))], 0.035).tube([V(0.13, -0.05, 0.09), V(0.3, -0.05, 0.06)], [0.05, 0.045], seg=8).tube([V(0.13, 0.05, 0.09), V(0.3, 0.05, 0.06)], [0.05, 0.045], seg=8), 172, reg=YARD, at=(0.03, 0, 0.27))
    d('skin', lambda q: q.blob(V(-0.17, 0, 0.12), (0.075, 0.07, 0.075), seg=12, rings=8).blob(V(-0.175, 0, 0.2), (0.022,) * 3, seg=8, rings=5))
    d('beard', lambda q: q.blob(V(-0.1, 0, 0.17), (0.09, 0.07, 0.055), seg=12, rings=7))
    d('red', lambda q: q.cyl(V(-0.32, 0.0, 0.1), 0.085, 0.24, axis=V(-1, 0.05, -0.15), r2=0.01, seg=16))
    d('black', lambda q: [q.blob(V(0.32, s * 0.05, 0.075), (0.035, 0.04, 0.06), seg=9, rings=6) for s in (-1, 1)] and [q.tube([V(-0.205, s * 0.03 - 0.014, 0.182), V(-0.2, s * 0.03, 0.187), V(-0.205, s * 0.03 + 0.014, 0.182)], [0.004] * 3, seg=4) for s in (-1, 1)])
    # a snail, also gone
    x, y = -3.5, 3.05
    p, d = stand('sleeping_snail', 'terra', x, y, (0.17, 0.28), 0.42, lambda q: q.blob(V(0, 0.04, 0.2), (0.11, 0.165, 0.165), seg=20, rings=12), 205, reg=YARD)
    d('pale', lambda q: K.blend(q, [(V(0, 0.12, 0.035), (0.07, 0.17, 0.04)), (V(0, -0.12, 0.035), (0.07, 0.14, 0.04)), (V(0, -0.23, 0.05), (0.06, 0.06, 0.05))], 0.03) and [q.tube([V(s * 0.03, -0.26, 0.08), V(s * 0.06, -0.33, 0.03)], [0.012, 0.012], seg=6) for s in (-1, 1)])
    d('oak_b', lambda q: [q.tube([V(e * (0.106 - 0.004 * abs(8 - j)), 0.04 + (0.018 + 0.0065 * j) * math.cos(j * 0.62), 0.2 + (0.018 + 0.0065 * j) * math.sin(j * 0.62)) for j in range(18)], [0.01] * 18, seg=5) for e in (-1, 1)])
    d('plum', lambda q: q.cyl(V(0, -0.24, 0.125), 0.05, 0.09, axis=V(0.2, 0.2, 1), r2=0.004, seg=12))
    # the owl has the night shift
    x, y = 2.15, 3.12
    p, d = stand('owl_post', 'oak_b', x, y, (0.17, 0.17), 1.0, lambda q: q.box(V(-0.055, -0.055, 0), V(0.055, 0.055, 1.0), 0.012).box(V(-0.2, -0.03, 0.9), V(0.2, 0.03, 0.96), 0.01), 180, reg=YARD, at=False)
    o = V(x, y, ZL + 1.0 + GAP)
    p, d = on(p, 'night_owl', 'greycat', o, (0.17, 0.165), 0.47, lambda q: K.blend(q, [(V(0, 0.01, 0.17), (0.125, 0.11, 0.17)), (V(0, 0, 0.33), (0.118, 0.1, 0.095))], 0.035).cyl(V(-0.08, 0, 0.42), 0.025, 0.08, axis=V(-0.3, 0, 1), r2=0.003, seg=6).cyl(V(0.08, 0, 0.42), 0.025, 0.08, axis=V(0.3, 0, 1), r2=0.003, seg=6), 172)
    d('pale', lambda q: [q.cyl(V(s * 0.05, -0.088, 0.345), 0.05, 0.02, axis=V(s * 0.25, -1, 0.05), seg=16) for s in (-1, 1)] and q.blob(V(0, -0.06, 0.16), (0.08, 0.06, 0.11), seg=10, rings=7))
    d('black', lambda q: [q.cyl(V(s * 0.052, -0.099, 0.345), 0.024, 0.01, axis=V(s * 0.25, -1, 0.05), seg=12) for s in (-1, 1)])
    d('beak', lambda q: q.cyl(V(0, -0.115, 0.315), 0.014, 0.045, axis=V(0, -0.5, -1), r2=0.002, seg=6))
    d('red', lambda q: q.lathe([(0.03, 0.16), (0.036, 0.24), (0.0, 0.235)], V(0.13, -0.11, 0), seg=12))
    R.sign(d, B, p, at_(o, 172), 'NACHTDIENST', o=(0.0, -0.15, 0.06), w=0.42, h=0.1, size=0.042)
    # a lantern that is the moon, high enough to look over the house
    x, y = 3.05, 3.15
    H = 2.95
    f = Fine()
    f.px.box(V(x - 0.17, y - 0.17, ZL), V(x + 0.17, y + 0.17, ZL + H), 0)
    f.look(lambda q: q.cyl(V(x, y, ZL + 0.05), 0.13, 0.1, seg=18, bev=0.015).cyl(V(x, y, ZL + H / 2 - 0.2), 0.03, H - 0.4, seg=10))
    p = part('moon_lantern', 'iron', f)
    q = Shape()
    ro, ri, e = 0.4, 0.33, 0.19                          # a circle with a smaller one taken out, e to the right and up
    a0 = math.acos((ro * ro + e * e - ri * ri) / (2 * ro * e))
    a1 = PI - math.acos((ri * ri + e * e - ro * ro) / (2 * ri * e))
    t = 0.35
    out = [V(ro * math.cos(a), 0, ro * math.sin(a)) for a in (t + a0 + (2 * PI - 2 * a0) * k / 28 for k in range(29))]
    inn = [V(e * math.cos(t) + ri * math.cos(a), 0, e * math.sin(t) + ri * math.sin(a)) for a in (t - a1 - (2 * PI - 2 * a1) * k / 20 for k in range(1, 20))]
    pts = [V(x + 0.05, y - 0.045, ZL + H - 0.1) + w for w in out + inn]
    q.prism(pts, Y * 0.09, 0.012)
    deco(p, 'moon', q)
    deco(p, 'plum', Shape().tube(*K.flowing([V(x + 0.05, y, ZL + H + 0.16), V(x + 0.07, y, ZL + H + 0.38), V(x + 0.24, y, ZL + H + 0.42), V(x + 0.34, y, ZL + H + 0.27)], [0.13, 0.09, 0.05, 0.012], 4), seg=12))
    scr(p, V(x, y + 0.17, ZL + 1.45), Y, True)
    anchor(R.host_at(YARD, x, y), V(x, y, ZL - GAP), Z)
    # bats under the ledge, and ivy on the boards
    for bx_, mc in ((1.25, 0), (2.55, 0.1)):
        c = V(bx_, yo + GAP, 4.33)
        f = Fine()
        f.px.box(c + V(-0.17, 0, -0.5), c + V(0.17, 0.17, 0.02), 0)
        f.look(lambda q: K.blend(q, [(c + V(0, 0.08, -0.22), (0.075, 0.065, 0.13)), (c + V(0, 0.09, -0.38), (0.07, 0.065, 0.065))], 0.03))
        f.look(lambda q: [q.cyl(c + V(s * 0.045, 0.09, -0.455), 0.03, 0.07, axis=V(s * 0.3, 0, -1), r2=0.004, seg=6) for s in (-1, 1)])
        f.look(lambda q: [q.prism([c + V(s * 0.03, 0.14, -0.1), c + V(s * 0.14, 0.12, -0.14), c + V(s * 0.12, 0.14, -0.3), c + V(s * 0.02, 0.155, -0.34)], Y * 0.012) for s in (-1, 1)])
        p = part('bat', 'mole', f, mc)
        deco(p, 'iron', Shape().box(c + V(-0.12, 0, -0.03), c + V(0.12, 0.1, 0.01), 0.006).tube([c + V(-0.03, 0.08, -0.02), c + V(-0.03, 0.08, -0.12)], [0.008, 0.01], seg=5).tube([c + V(0.03, 0.08, -0.02), c + V(0.03, 0.08, -0.12)], [0.008, 0.01], seg=5))
        deco(p, 'black', Shape().tube([c + V(-0.04, 0.147, -0.385), c + V(-0.027, 0.153, -0.392), c + V(-0.014, 0.153, -0.385)], [0.004] * 3, seg=4).tube([c + V(0.04, 0.147, -0.385), c + V(0.027, 0.153, -0.392), c + V(0.014, 0.153, -0.385)], [0.004] * 3, seg=4))
        scr(p, c + V(0, 0.17, -0.2), Y, True, mc)
    K.climber(B, F['a'], lambda u, v: (V(u, yo, v), Y), ((-2.9, FZ, 4.2, 0.8), (-2.2, FZ, 3.3, 0.7), (-2.6, FZ, 3.3, 0.6)), ('leaf', 'leaf_b'), ('star',), 'bark', 92, 0.105, RND, 0.04, 0.12)
    # ----- on the roof: seven pigeons, and one who isn't asleep
    for nm, cap, u0, n in (('pigeons', 'a', -1.55, 4), ('pigeons', 'b', 1.7, 3)):
        z = WT + 0.166 + GAP
        f = Fine()
        hw = 0.13 * n
        yy = 2.34
        f.px.box(V(u0 - hw, yy - 0.165, z), V(u0 + hw, yy + 0.165, z + 0.32), 0)
        cs = [u0 + (k - (n - 1) / 2) * 0.24 for k in range(n)]
        f.look(lambda q: [K.blend(q, [(V(a, yy + 0.02, z + 0.1), (0.095, 0.13, 0.1)), (V(a, yy - 0.05, z + 0.2), (0.06, 0.06, 0.06))], 0.035) for a in cs])
        p = part(nm, 'greycat', f)
        deco(p, 'beak', Shape().tube([V(cs[0], yy - 0.1, z + 0.2), V(cs[0], yy - 0.135, z + 0.19)], [0.014, 0.003], seg=5))
        q, q2, q3, q4 = Shape(), Shape(), Shape(), Shape()
        for k, a in enumerate(cs):
            q.cyl(V(a, yy - 0.115, z + 0.195), 0.013, 0.04, axis=V(0, -1, -0.3), r2=0.002, seg=6)
            if k == n - 1 and cap == 'b':
                for s in (-1, 1):
                    q3.blob(V(a + s * 0.028, yy - 0.098, z + 0.222), (0.016, 0.01, 0.018), seg=8, rings=5)
                    q4.blob(V(a + s * 0.028, yy - 0.107, z + 0.222), (0.007, 0.004, 0.008), seg=6, rings=4)
            else:
                q2.tube([V(a, yy - 0.045, z + 0.235), V(a, yy - 0.03, z + 0.3), V(a + 0.06, yy - 0.02, z + 0.31)], [0.052, 0.03, 0.006], seg=9)
                for s in (-1, 1):
                    q4.tube([V(a + s * 0.02, yy - 0.107, z + 0.212), V(a + s * 0.03, yy - 0.106, z + 0.206), V(a + s * 0.04, yy - 0.098, z + 0.212)], [0.0035] * 3, seg=4)
        deco(p, 'beak', q)
        deco(p, 'duvet' if cap == 'a' else 'yellow', q2)
        if q3.bm.verts:
            deco(p, 'white', q3)
        else:
            q3.bm.free()
        deco(p, 'black', q4)
        scr(p, V(u0, yy, z + 0.32), Z, True)
        anchor(caps[cap], V(u0, yy, z - GAP), Z)


def hall(F):
    """The other side of the door."""
    xw = LX + OUT                                        # the face of the wall
    # ----- a grandfather clock, nearly as late as the cuckoo
    x, y = xw - 0.215, -1.32
    c = V(x, y, ZL)
    p, d = stand('grandfather_clock', 'oak_b', x, y, (0.24, 0.19), 2.0, lambda q: q.box(V(-0.2, -0.15, 0), V(0.2, 0.18, 0.42), 0.012).box(V(-0.15, -0.12, 0.42), V(0.15, 0.17, 1.36), 0.01).box(V(-0.2, -0.16, 1.36), V(0.2, 0.18, 1.8), 0.012).prism([V(-0.23, -0.17, 1.8), V(0.23, -0.17, 1.8), V(0, -0.17, 1.97)], Y * 0.35), -90, reg=YARD, at=(0, -0.19, 0.62), n=(0, -1, 0))
    g = at_(c, -90)
    d('cream', lambda q: q.cyl(V(0, -0.163, 1.58), 0.15, 0.012, axis=Y, seg=26))
    d('black', lambda q: q.box(V(-0.006, -0.175, 1.58), V(0.006, -0.171, 1.69)).box(V(-0.08, -0.175, 1.574), V(0.0, -0.171, 1.586)))
    d('glass', lambda q: q.box(V(-0.1, -0.127, 0.5), V(0.1, -0.12, 1.28)))
    d('brass', lambda q: q.cyl(V(0.02, -0.135, 0.98), 0.008, 0.5, axis=V(0.08, 0, 1), seg=6).cyl(V(0.0, -0.135, 0.7), 0.06, 0.018, axis=Y, seg=18).blob(V(0, 0, 1.99), (0.035,) * 3, seg=10, rings=7))
    # ----- a mouse with a suitcase, on his way to the bank under the floor
    p, d = pet('tooth_mouse', 'mouse', -3.88, -2.45, -20, 0.95, YARD, arms=((-0.17, -0.06, 0.3), (0.16, -0.02, 0.2)))
    d('green', lambda q: into(q, lambda s: s.cyl(V(0, 0.0, 0.1), 0.075, 0.09, seg=16).cyl(V(0, 0.0, 0.06), 0.11, 0.014, seg=18), d.head))
    d('white', lambda q: q.blob(V(-0.18, -0.09, 0.37), (0.065, 0.05, 0.055), seg=10, rings=7).cyl(V(-0.205, -0.09, 0.315), 0.026, 0.06, axis=-Z, r2=0.008, seg=7).cyl(V(-0.155, -0.09, 0.315), 0.026, 0.06, axis=-Z, r2=0.008, seg=7))
    d('oak_b', lambda q: q.box(V(0.1, -0.1, 0.03), V(0.24, 0.08, 0.17), 0.012))
    # ----- the washing: a mountain with a dog who sat too close to the window
    x, y = -3.95, -0.45
    p, d = stand('washing_basket', 'sea_b', x, y, (0.3, 0.24), 0.36, lambda q: q.prism([V(-0.24, -0.2, 0), V(0.24, -0.2, 0), V(0.3, -0.2, 0.28), V(-0.3, -0.2, 0.28)], Y * 0.4, 0.015), 84, reg=YARD, at=False)
    bk = p
    for m, a, b in (('white', -0.12, -0.05), ('red', 0.12, 0.05), ('yellow', 0.05, -0.1), ('duvet_b', -0.1, 0.09)):
        d(m, lambda q: K.pillow(q, V(a, b, 0.28), (0.3, 0.24, 0.17), n=8))
    p = K.cat(B, 'sleeping_cat', V(x, y, ZL + 0.36 + GAP), 60, 'cat', 'white', 'curl', 1.15)
    anchor(bk, V(x, y, ZL + 0.36), Z)
    # ----- the family of a pirate
    for k, (u, w, h, zz) in enumerate(((-0.52, 0.42, 0.54, 3.62), (0.24, 0.42, 0.54, 3.62))):
        o = V(xw - GAP, u, zz)
        f = solid(o + V(-0.1, -w / 2, -h / 2), o + V(0, w / 2, h / 2), lambda q: q.box(o + V(-0.045, -w / 2, -h / 2), o + V(0, w / 2, h / 2), 0.012))
        p = part('ancestor', 'brass', f)
        n, ex = -X, -Y
        W = lambda a, b, l=0.047: o + ex * a + Z * b + n * l  # noqa: E731,B023,E741
        q = Shape()
        R.quad(q, [W(a, b) for a, b in ((-0.16, -0.22), (0.16, -0.22), (0.16, 0.22), (-0.16, 0.22))], n)
        decal(deco(p, 'sea_b' if k else 'curtain', q))
        el = lambda a, b, r1, r2: [(a + r1 * math.cos(2 * PI * i / 18), b + r2 * math.sin(2 * PI * i / 18)) for i in range(18)]  # noqa: E731
        s = {}
        for m, L, lift in (('red' if k else 'dark', ((-0.13, -0.219), (0.13, -0.219), (0.08, -0.06), (-0.08, -0.06)), 0.048), ('skin', el(0, 0.02, 0.075, 0.085), 0.049), ('beard' if not k else 'hair', el(0, -0.06, 0.07, 0.06) if not k else el(0, 0.075, 0.085, 0.05), 0.05),
                           ('black', el(0.028, 0.035, 0.02, 0.02), 0.051), ('black', el(-0.028, 0.035, 0.008, 0.01), 0.051), ('black', ((-0.08, 0.075), (0.08, 0.05), (0.08, 0.042), (-0.08, 0.067)), 0.0505), ('dark' if not k else 'red', ((-0.12, 0.09), (0.12, 0.09), (0.05, 0.17), (-0.05, 0.17)), 0.052)):
            R.quad(s.setdefault(m, Shape()), [W(a, b, lift) for a, b in L], n)
        R.paint(B, p, s)
        R.words(B, p, 'cream', 'OMA' if k else 'OPA', W(0, -0.19, 0.05), n, 0.045, 0.004, 0.003)
        scr(p, o + V(-0.1, 0.13 if k else -0.13, 0.17), -X, True)
    # ----- a coat and a raincoat, boots, and an umbrella that has been a sword
    y = 2.08
    o = V(xw - GAP, y, 3.55)
    f = solid(o + V(-0.17, -0.3, -1.0), o + V(0, 0.3, 0.12), lambda q: q.box(o + V(-0.03, -0.3, -0.02), o + V(0, 0.3, 0.1), 0.012))
    p = part('coats', 'oak', f)
    q = Shape()
    for a in (-0.2, 0.0, 0.2):
        q.tube([o + V(-0.02, a, 0.05), o + V(-0.09, a, 0.03), o + V(-0.1, a, 0.075)], [0.014, 0.012, 0.012], seg=6)
    deco(p, 'brass', q)
    for a, L, m in ((-0.16, 0.95, 'yellow'), (0.16, 0.72, 'red')):
        q = Shape().lathe([(0.12, -L), (0.15, -L + 0.01), (0.11, -0.35), (0.12, -0.12), (0.03, 0.0), (0.0, 0.0)], seg=14)
        for v in q.bm.verts:
            v.co = o + V(-0.09 + v.co.x * 0.5, a + v.co.y * 0.95, 0.03 + v.co.z)
        for s in (-1, 1):
            q.tube([o + V(-0.09, a + s * 0.09, -0.1), o + V(-0.1, a + s * 0.14, -0.3), o + V(-0.1, a + s * 0.12, -0.5)], [0.04, 0.036, 0.034], seg=7)
        deco(p, m, q)
    scr(p, o + V(-0.17, 0.0, -0.32), -X, True)
    x = xw - 0.24
    p, d = stand('boots', 'red', x, y, (0.27, 0.19), 0.32, lambda q: [q.tube([V(a, 0.05, 0.3), V(a, 0.05, 0.08)], [0.055, 0.05], seg=10).blob(V(a, -0.03, 0.045), (0.052, 0.105, 0.05), seg=12, rings=7) for a in (-0.18, -0.06)] + [q.tube([V(a, 0.05, 0.22), V(a, 0.05, 0.07)], [0.045, 0.042], seg=10).blob(V(a, -0.015, 0.04), (0.044, 0.085, 0.042), seg=12, rings=7) for a in (0.08, 0.18)], -90, reg=YARD, at=(0, 0, 0.32))
    d('white', lambda q: [K.torus(q, V(a, 0.05, b), r_, 0.01, seg=14, ring=5) for a, b, r_ in ((-0.18, 0.3, 0.055), (-0.06, 0.3, 0.055), (0.08, 0.22, 0.045), (0.18, 0.22, 0.045))])
    # ----- and Dad's cup of tea: he was only going to be a minute
    x, y = xw - 0.225, 0.05
    p, d = stand('hall_table', 'oak', x, y - 0.0, (0.49, 0.2), 0.78, lambda q: q.box(V(-0.49, -0.18, 0.73), V(0.49, 0.19, 0.78), 0.012) and [q.box(V(a - 0.022, b - 0.022, 0), V(a + 0.022, b + 0.022, 0.74), 0.004) for a in (-0.45, 0.45) for b in (-0.14, 0.15)], -90, reg=YARD, at=(0, -0.2, 0.6), n=(0, -1, 0))
    d('drawer', lambda q: q.box(V(-0.42, -0.175, 0.54), V(0.42, 0.17, 0.728), 0.01))
    zt = ZL + 0.78 + GAP
    q, d = on(p, 'tea', 'white', V(x, y + 0.3, zt), (0.17, 0.165), 0.24, lambda q: q.lathe([(0.1, 0), (0.12, 0.018), (0.05, 0.02), (0.06, 0.03), (0.085, 0.13), (0.075, 0.13), (0.0, 0.11)], seg=20) and K.torus(q, V(0.1, 0, 0.08), 0.035, 0.01, axis=Y, seg=14, ring=5, a0=-100, a1=100), -90)
    d('oak_b', lambda q: q.cyl(V(0, 0, 0.113), 0.074, 0.006, seg=18))
    R.sign(d, B, q, at_(V(x, y + 0.3, zt), -90), 'ZO TERUG', o=(0, -0.13, 0.06), w=0.26, h=0.09, size=0.04)
    q, d = on(p, 'telephone', 'dark', V(x, y - 0.3, zt), (0.17, 0.165), 0.24, lambda q: q.prism([V(-0.12, -0.12, 0), V(-0.12, 0.12, 0), V(-0.12, 0.09, 0.1), V(-0.12, 0.02, 0.12), V(-0.12, -0.1, 0.04)], X * 0.24, 0.01).tube([V(-0.15, 0.05, 0.14), V(-0.1, 0.05, 0.18), V(0.1, 0.05, 0.18), V(0.15, 0.05, 0.14)], [0.036, 0.024, 0.024, 0.036], seg=9), -90)
    d('white', lambda q: q.cyl(V(0, -0.045, 0.09), 0.062, 0.012, axis=V(0, -0.6, 1), seg=18))
    d('dark', lambda q: [q.cyl(V(0.042 * math.cos(a), -0.045 - 0.0, 0.094) + V(0, 0.036 * math.sin(a), 0.022 * math.sin(a)), 0.009, 0.012, axis=V(0, -0.6, 1), seg=7) for a in (2 * PI * k / 9 for k in range(9))])


ground()
dens()
treasure()
P, F, CAPS = walls()
RUG = sea()
DU, FRONT = ship(RUG)
overboard(RUG)
shore()
parents(P)
furniture(P)
klaas()
garden(P, F, CAPS)
hall(F)

K.fewer_shades(K.FAMILIES + (('white', 'cream', 'pale'), ('iron', 'dark')))
B.join()
print('faces nobody sees:', K.cull_hidden())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.08, base=0.95, decal_ao=0.4, grain={'oak': ((5, 5, 5), 0.18), 'oak_b': ((5, 5, 5), 0.18), 'slab': ((1.4, 1.4, 6), 0.2), 'card': ((3, 3, 3), 0.12)})
    print('meshes saved:', K.mix_colours(ROOT, 'room'))
B.save(ROOT, 'room')
