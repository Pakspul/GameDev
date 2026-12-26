"""The railway station for Unscrew: the third of the family, after the harbour crane and the airport. A slice of terminus with a glass train
shed, a clock tower and the IJsvogel (Dutch for kingfisher; the ship is the Zwaluw, the plane the Gierzwaluw) at platform 7.

Nothing is static: tracks, platforms, bicycle garage, soil and foundation come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/station.blend and exports games/unscrew/real/station.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/station.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: from the top down and from the outside in. The glass of the shed, then its arches, then the roofs of the trains and who is
under them; the hall opens from its slates, the clock tower from its spire.

No deadlocks, because every screw points up, outwards, or down where nothing is below it (only the foundation):
  * what stands on something hides its anchors: seats > floor > bogies > track > deck > garage and soil > foundation;
  * the two trains never point at each other: the sides that face the middle platform hang from screws high on the shoulder, which look over
    the other train;
  * nothing on the hall points at the trains, so the walls on that side hang from the floor above them;
  * what stands on a platform points up, never at a train.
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
    'train': ('#17788f', 0.38, 0.1), 'train_b': ('#f0822c', 0.45), 'train_c': ('#f6f1e4', 0.45), 'coach_in': ('#d9d2c2', 0.7), 'seat': ('#c2563a', 0.85), 'carpet': ('#5a5f6b', 0.95),
    'iron': ('#f2eee2', 0.45, 0.1), 'iron_b': ('#2f6f6a', 0.5, 0.1), 'glass': ('#bfe3ea', 0.06, 0.1, 0, 0.24), 'glass_d': ('#1d3145', 0.08, 0.3),
    'brick': ('#b5533c', 0.85), 'brick_b': ('#9c4431', 0.88), 'stone': ('#ece0c6', 0.8), 'slate': ('#56626f', 0.7), 'slate_b': ('#67737f', 0.7), 'copper': ('#5fa58f', 0.6, 0.1), 'floor': ('#cdbb9a', 0.7), 'door': ('#2f6f6a', 0.5),
    'platform': ('#a4684f', 0.9), 'platform_b': ('#8f5743', 0.9), 'paving': ('#c3bcad', 0.9), 'paving_b': ('#aaa293', 0.9), 'ballast': ('#8c867d', 0.95), 'sleeper': ('#6a4d38', 0.95), 'rail': ('#a9aeb4', 0.3, 0.65),
    'metal': ('#aeb4bc', 0.35, 0.5), 'steel': ('#7a818c', 0.45, 0.4), 'dark': ('#3a3f49', 0.55, 0.2), 'black': ('#22252c', 0.6), 'paint': ('#f7f2e6', 0.6), 'yellow': ('#f2b632', 0.5), 'red': ('#d2433a', 0.5),
    'concrete': ('#b9b4a8', 0.9), 'concrete_b': ('#a39d90', 0.9), 'grass': ('#86ad55', 0.95), 'leaf': ('#4f9a55', 0.9), 'soil': ('#8a6248', 0.95), 'soil_b': ('#735038', 0.95), 'soil_c': ('#a57b5a', 0.95), 'rock': ('#9a948a', 0.95), 'rock_b': ('#7f7a72', 0.95),
    'shunter': ('#e6a92e', 0.45), 'c_red': ('#c8433a', 0.6), 'c_blue': ('#2f6cb3', 0.6), 'c_green': ('#3f9364', 0.6), 'c_teal': ('#2b98a3', 0.6), 'c_plum': ('#8a4a86', 0.6), 'c_cream': ('#e9dfc6', 0.6), 'c_pink': ('#ef7fa0', 0.6),
    'navy': ('#27375c', 0.8), 'denim': ('#4c6a94', 0.9), 'vest': ('#f0742a', 0.8), 'skin': ('#e3ab84', 0.7), 'skin_b': ('#8a5a3c', 0.7), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85), 'hair_c': ('#b9b6b0', 0.85),
    'wood': ('#b98a55', 0.85), 'leather': ('#9a6238', 0.65), 'brass': ('#e0ab3f', 0.28, 0.7), 'cheese': ('#f5c243', 0.6), 'fur': ('#8b8a8f', 0.9), 'duck': ('#ffd43c', 0.4), 'beak': ('#f28a2b', 0.5),
    'lamp': ('#fff2c4', 0.4, 0.0, 2.0), 'red_l': ('#ff5a46', 0.4, 0.0, 2.2), 'green_l': ('#59eb95', 0.4, 0.0, 2.0), 'screen': ('#6fd0ff', 0.4, 0.0, 1.4),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
G = 0.006     # half the seam between two slabs
GAP = 0.007   # what stands on something stands this far above it

# ===================================================================== the plan =====================================================================
# x: from the hall (left) along the tracks to the open end (right); y: from the front to the back; z: up.
X0, X1, YY = -4.6, 4.7, 3.6
BZ0, BZ = 0.2, 0.45             # the foundation
AZ0, GZ = 1.357, 1.66           # the deck: its underside, and the ground everything stands on
HX, HY = -2.6, -0.3             # the bicycle garage lies to the right of HX and in front of HY; the rest is soil
T1, T2 = -1.95, 1.75            # the middles of the two tracks
TB, RT = 1.817, 1.9             # tops of the ballast and of the rails
PZ, GG = 2.15, 1.83             # tops of the platforms and of the garden strip
PX0 = -2.8                      # where tracks and platforms begin, in front of the hall
PXS = (PX0, -0.3, 2.2, X1)      # the seams between their three lengths
FRONT, MID, BACK = (-YY, -2.65), (-1.25, 1.05), (2.42, YY)      # front platform, middle platform, garden strip
FL = 2.327                      # the floor of the trains
TX0, TX1 = -4.5, -2.87          # the hall
F1, F2 = 3.2, 4.48              # its upper floor and its attic
BASE, DECK, TRACK, PLAT = {}, {}, {}, {}


def host_at(d, x, y):
    for (x0, x1, y0, y1), o in d.items():
        if x0 <= x <= x1 and y0 <= y <= y1:
            return o
    raise ValueError((x, y))


def deck_at(x, y):
    return host_at(DECK, x, y)


def text(host, m, s, at, d, h, depth=0.012, fat=0.003, spacing=1.05, mc=0.0):
    return K.text(B, host, m, s, facing(at, d), h, depth, fat, spacing, mc)


def stand(name, m, x, y, half, h, look, host=None, z=PZ, turn=0.0, mc=0.0, at=None, n=Z, more=()):
    """thing() on a platform, or on host at height z."""
    return K.thing(B, name, m, V(x, y, z + GAP), half, h, look, host or host_at(PLAT, x, y), turn, mc, at, n, GAP, more)


def folk(name, coat, legs, x, y, turn, h, hair, style, arms, extra=None, host=None, z=PZ, mc=0.0):
    anchor(host or host_at(PLAT, x, y), V(x, y, z), Z, mc)
    return K.folk(B, name, coat, legs, V(x, y, z + GAP), turn, h, hair, style, arms, extra, mc)


DOWN = ((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4))


def leaf(q, o, d, w):
    """A leaf or petal along d, w to either side, flat enough to be seen from the front."""
    side = d.cross(V(0.1, 1, 0.3))
    K.leaf(q, o, d, side.normalized() * w)


def bag(q, w, d, h, at=(0, 0, 0), bev=0.03):
    x, y, z = at
    q.box(V(x - w / 2, y - d / 2, z), V(x + w / 2, y + d / 2, z + h), bev)


def straps(q, w, d, h, at=(0, 0, 0)):
    """What makes a box a suitcase: two straps and a handle."""
    x, y, z = at
    for k in (-0.28, 0.28):
        q.box(V(x + k * w - 0.018, y - d / 2 - 0.006, z + 0.01), V(x + k * w + 0.018, y + d / 2 + 0.006, z + h + 0.006), 0)
    q.box(V(x - 0.05, y - 0.012, z + h + 0.02), V(x + 0.05, y + 0.012, z + h + 0.035), 0).box(V(x - 0.05, y - 0.012, z + h - 0.01), V(x - 0.035, y + 0.012, z + h + 0.03), 0).box(V(x + 0.035, y - 0.012, z + h - 0.01), V(x + 0.05, y + 0.012, z + h + 0.03), 0)


def cap(m, band=None):
    """A uniform cap, for folk(extra=...)."""
    def go(p, k):
        deco(p, m, Shape().cyl(V(0, 0, 0.725) * k, 0.1 * k, 0.06 * k, seg=18).blob(V(0, -0.075, 0.7) * k, (0.075 * k, 0.05 * k, 0.012 * k), seg=12, rings=5))
        if band:
            deco(p, band, Shape().cyl(V(0, 0, 0.703) * k, 0.102 * k, 0.016 * k, seg=18))
    return go


# ===================================================================== under the ground =====================================================================
BXS = (X0, -1.5, 1.6, X1)
AXS = (X0, -1.3, 1.7, X1)


def seam(a, b, i, n):
    return a + (G if i else 0), b - (G if i < n - 1 else 0)


def foundation():
    for i in range(3):
        for s, y0, y1 in ((-1, -YY, HY), (1, HY, YY)):
            a, b = seam(BXS[i], BXS[i + 1], i, 3)
            c, d = (y0, y1 - G) if s < 0 else (y0 + G, y1)
            p = part('foundation', 'concrete', bx(a, b, c, d, BZ0, BZ), bev=0.03)
            BASE[BXS[i], BXS[i + 1], y0, y1] = p
            xm, ym = (a + b) / 2, (c + d) / 2
            for u, v, mc in ((-0.85, -0.7, 0), (0.85, 0.7, 0), (0.0, 0.0, 0.5)):
                scr(p, V(xm + u, ym + v, BZ0), -Z, not mc, mc)
            rb = Shape()
            for k in (-1.25, -0.42, 0.42, 1.25):
                sb(rb, xm + k - 0.05, xm + k + 0.05, c + 0.12, d - 0.12, 0.15, BZ0 + 0.02, 0.01)
            for u in (-1.05, 1.05):
                for v in (-1.2, 1.2):
                    rb.cyl(V(xm + u, ym + v, 0.12), 0.13, 0.2, seg=12)
            deco(p, 'concrete_b', rb)


den_of = {}


def soils():
    zt = AZ0 - GAP
    blocks = ((X0, HX - G, -YY, HY - G), (X0, 0.05 - G, HY + G, YY), (0.05 + G, X1, HY + G, YY))
    for i, (a, b, c, d) in enumerate(blocks):
        if i == 0:
            p = part('soil', 'soil', bx(a, b, c, d, BZ + GAP, zt), bev=0.02)
        else:
            f = Fine()
            u0, u1 = (1.55, 4.0) if i == 1 else (0.7, 3.2)      # along the back edge, from its right to its left end
            K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 2, BZ + GAP, zt, u0, u1, 0.6, 1.26, 0.8, step=0.08, even=True)
            p = part('soil', 'soil', f, bev=0.0)
            den_of[i] = (p, b, u0, u1)
        hole = (lambda u, z: False) if i == 0 else (lambda u, z, w=(u0, u1): w[0] - 0.12 < u < w[1] + 0.12)  # noqa: E731
        faces = ((V(a, c, 0), X, b - a, -Y, None), (V(a, d, 0), -Y, d - c, -X, None)) if i == 0 else ((V(b, d, 0), -X, b - a, Y, hole),) + (((V(a, d, 0), -Y, d - c, -X, None),) if i == 1 else ((V(b, c, 0), Y, d - c, X, None),))
        for o, ex, ln, n, sk in faces:
            K.soil_face(B, p, o, ex, ln, n, BZ, zt, RND, sk)
        ym, xm = (c + d) / 2, (a + b) / 2
        if i == 0:
            scr(p, V(xm, c, 0.9), -Y, True)
            scr(p, V(a, ym - 0.7, 0.9), -X, True)
            scr(p, V(a, ym + 0.7, 0.9), -X, False, 0.4)
        else:
            sx = -1 if i == 1 else 1
            scr(p, V(a if i == 1 else b, ym - 0.8, 0.9), X * sx, True)
            scr(p, V(a if i == 1 else b, ym + 0.9, 0.9), X * sx, False, 0.3)
            scr(p, V(a + 0.27 if i == 1 else b - 0.33, d, 0.9), Y, False, 0.2)
        anchor(p, V(xm, c + 0.9, zt), Z)
        anchor(host_at(BASE, xm - 0.4, c + 1.0), V(xm - 0.4, c + 1.0, BZ), Z)
        if i:       # the back wall of the garage: tiles in two colours, a pipe and lamps
            q, tl, pi, lm = Shape(), Shape(), Shape(), Shape()
            w0 = max(a, HX)
            sb(q, w0, b, c - 0.012, c + 0.004, BZ + 0.02, zt - 0.01)
            decal(deco(p, 'paint', q))
            sb(tl, w0, b, c - 0.016, c - 0.01, BZ + 0.02, BZ + 0.26)
            sb(tl, w0, b, c - 0.016, c - 0.01, BZ + 0.3, BZ + 0.32)
            decal(deco(p, 'iron_b', tl))
            pi.cyl(V((w0 + b) / 2, c - 0.07, 1.26), 0.035, b - w0 - 0.04, axis=X, seg=10)
            deco(p, 'yellow', pi)
            for k in range(3):
                x = w0 + (b - w0) * (k + 0.5) / 3
                sb(lm, x - 0.16, x + 0.16, c - 0.045, c - 0.008, 1.12, 1.16)
            deco(p, 'lamp', lm)


def dens():
    """Why every train is late: badgers build their sett under the track (it happens, in the Netherlands). Next door runs the metro of the mice."""
    zf, yb = 0.6, YY - 0.24
    p, b, u0, u1 = den_of[1]
    f = lambda u: b - u  # noqa: E731

    def badger(q):
        K.blend(q, [(V(0, 0.02, 0.15), (0.14, 0.12, 0.15)), (V(-0.06, -0.1, 0.04), (0.045, 0.07, 0.035)), (V(0.06, -0.1, 0.04), (0.045, 0.07, 0.035)), (V(-0.13, -0.08, 0.17), (0.045, 0.05, 0.04)), (V(0.13, -0.08, 0.17), (0.045, 0.05, 0.04))], 0.035)

    def face(d, m='yellow'):
        d('paint', lambda q: K.blend(q, [(V(0, -0.02, 0.34), (0.09, 0.09, 0.08)), (V(0, -0.12, 0.315), (0.04, 0.08, 0.038))], 0.03))
        d('black', lambda q: [q.tube([V(s * 0.03, -0.17, 0.33), V(s * 0.055, -0.095, 0.37), V(s * 0.065, -0.01, 0.41)], [0.012, 0.024, 0.026], seg=7) for s in (-1, 1)] and q.blob(V(0, -0.2, 0.325), (0.02, 0.016, 0.016), seg=8, rings=5))
        d(m, lambda q: q.blob(V(0, 0.0, 0.41), (0.1, 0.1, 0.06), seg=14, rings=8).cyl(V(0, -0.012, 0.4), 0.115, 0.014, seg=16))
    q, g, d = K.den(B, p, 'badger_foreman', 'fur', V(f(u0 + 0.38), yb, zf), 0.2, 0.18, badger, 180, 0.48, GAP)
    face(d, 'paint')
    d('train_b', lambda s: K.hoop(s, [(0.13, -0.05), (0.142, -0.05), (0.142, 0.05), (0.13, 0.05)], V(0, 0.02, 0.17), seg=18))
    d('c_blue', lambda s: s.box(V(-0.17, -0.155, 0.12), V(0.17, -0.143, 0.29), 0))
    d('paint', lambda s: [s.box(V(-0.13 + k * 0.09, -0.16, 0.15 + 0.03 * (k % 2)), V(-0.08 + k * 0.09, -0.154, 0.2 + 0.03 * (k % 2)), 0) for k in range(3)] and s.box(V(-0.13, -0.16, 0.25), V(0.13, -0.154, 0.257), 0))

    def heap(s):
        s.blob(V(0, 0.02, 0.06), (0.25, 0.17, 0.14), seg=14, rings=8)
        s.box(V(-0.16, -0.12, 0), V(0.16, 0.1, 0.12), 0.02)
    q, g, d = K.den(B, p, 'dug_out', 'soil_c', V(f(u0 + 1.2), yb, zf), 0.26, 0.18, heap, 180, 0.5, GAP)
    d('wood', lambda s: s.box(V(-0.21, -0.14, 0.14), V(0.21, -0.12, 0.36), 0.006).box(V(-0.02, -0.12, 0), V(0.02, -0.09, 0.3), 0).cyl(V(0.17, 0.05, 0.3), 0.012, 0.34, axis=V(0.2, 0.1, 1), seg=7))
    d('rail', lambda s: s.prism([V(0.1, 0.02, 0.12), V(0.19, 0.02, 0.12), V(0.17, 0.02, 0.0), V(0.12, 0.02, 0.0)], V(0, 0.015, 0)).blob(V(-0.13, -0.02, 0.17), (0.06, 0.03, 0.03), seg=8, rings=5))
    for s, zz in (('HIER', 0.305), ('BOUWT DAS', 0.225)):
        decal(deco(q, 'red', K.letters(Shape(), s, g @ Matrix.Translation(V(0, -0.262, zz)) @ facing((0, 0, 0), -Y), 0.05, 0.006, 0.002, 1.05)))
    q, g, d = K.den(B, p, 'badger', 'fur', V(f(u0 + 2.02), yb, zf), 0.2, 0.18, badger, 172, 0.48, GAP)
    face(d)
    d('wood', lambda s: s.cyl(V(-0.19, -0.1, 0.22), 0.012, 0.42, seg=7))
    d('steel', lambda s: s.box(V(-0.235, -0.108, 0.38), V(-0.145, -0.092, 0.5), 0.006))
    d('train_b', lambda s: K.hoop(s, [(0.13, -0.05), (0.142, -0.05), (0.142, 0.05), (0.13, 0.05)], V(0, 0.02, 0.17), seg=18))

    p, b, u0, u1 = den_of[2]
    f = lambda u, b=b: b - u  # noqa: E731
    q = Shape()     # the rails of the metro
    for k in (0.1, 0.24):
        sb(q, f(u1) + 0.14, f(u0) - 0.14, yb - 0.03 + k - 0.17, yb - 0.018 + k - 0.17, zf - 0.005, zf + 0.012)
    deco(p, 'rail', q)

    def mouse(d, at, m='hair_c', k=1.0, hat=None):
        a = Vector(at)
        d(m, lambda s: K.blend(s, [(a + V(0, 0, 0.06) * k, (0.05 * k, 0.045 * k, 0.065 * k)), (a + V(0, -0.02, 0.15) * k, (0.042 * k, 0.05 * k, 0.04 * k))], 0.025))
        d('c_pink', lambda s: [s.cyl(a + V(e * 0.045, 0.01, 0.195) * k, 0.032 * k, 0.012 * k, axis=Y, seg=12) for e in (-1, 1)] and s.blob(a + V(0, -0.072, 0.15) * k, (0.009 * k,) * 3, seg=6, rings=4))
        d('black', lambda s: [s.blob(a + V(e * 0.018, -0.058, 0.165) * k, (0.007 * k,) * 3, seg=6, rings=4) for e in (-1, 1)])
        if hat:
            d(hat, lambda s: s.cyl(a + V(0, -0.01, 0.2) * k, 0.03 * k, 0.03 * k, seg=12).blob(a + V(0, -0.04, 0.19) * k, (0.026 * k, 0.02 * k, 0.005 * k), seg=8, rings=4))
    for k, u in enumerate((0.42, 1.1)):
        def car(s):       # a wedge of cheese in front, a box of matches behind
            if k == 0:  # noqa: B023
                s.prism([V(-0.29, -0.13, 0.05), V(0.29, -0.13, 0.05), V(0.29, -0.13, 0.27), V(-0.05, -0.13, 0.27), V(-0.29, -0.13, 0.18)], V(0, 0.28, 0), 0.02)
            else:
                s.box(V(-0.29, -0.13, 0.05), V(0.29, 0.15, 0.25), 0.012)
        q, g, d = K.den(B, p, 'cheese_metro' if k == 0 else 'match_metro', 'cheese' if k == 0 else 'c_red', V(f(u0 + u), yb, zf), 0.29, 0.18, car, 180, 0.42, GAP)
        d('black', lambda s: [s.cyl(V(x, y, 0.045), 0.045, 0.03, axis=Y, seg=12) for x in (-0.18, 0.18) for y in (-0.1, 0.11)])
        if k == 0:
            d('train_b', lambda s: [s.cyl(V(x, -0.13, zz), r, 0.012, axis=Y, seg=12) for x, zz, r in ((0.2, 0.1, 0.028), (-0.2, 0.12, 0.022), (0.08, 0.09, 0.018))], True)
            mouse(d, (-0.1, 0.0, 0.25), hat='navy', k=0.85)
            mouse(d, (0.14, 0.02, 0.25), 'dark', 0.8)
        else:
            d('paint', lambda s: s.box(V(-0.15, -0.136, 0.08), V(0.15, -0.128, 0.22), 0), True)
            mouse(d, (-0.13, 0.0, 0.24), 'dark', 0.85)
            mouse(d, (0.12, 0.01, 0.24), 'hair_c', 0.78)
    q, g, d = K.den(B, p, 'metro_sign', 'wood', V(f(u0 + 1.85), yb, zf), 0.24, 0.18, lambda s: s.box(V(-0.2, -0.14, 0), V(0.2, 0.12, 0.1), 0.02).box(V(-0.12, -0.13, 0.05), V(-0.08, -0.09, 0.5), 0), 180, 0.54, GAP)
    d('c_blue', lambda s: s.cyl(V(-0.1, -0.135, 0.44), 0.095, 0.02, axis=Y, seg=20))
    decal(deco(q, 'paint', K.letters(Shape(), 'M', g @ Matrix.Translation(V(-0.1, -0.267, 0.44)) @ facing((0, 0, 0), -Y), 0.1, 0.006, 0.006)))
    mouse(d, (0.09, -0.03, 0.09), 'hair_c', 1.05, 'red')


def bike(shapes, fr, k=0.72):
    """A low-cost bicycle for a rack: into (frame, black, metal), wheels on the ground of fr, pointing along its -y."""
    fm, bk, mt = Shape(), Shape(), Shape()
    for y in (-0.36, 0.36):
        K.torus(bk, V(0, y, 0.22), 0.2, 0.018, axis=X, seg=12, ring=3)
        mt.cyl(V(0, y, 0.22), 0.03, 0.06, axis=X, seg=6)
        for a in (0.4, 1.97):
            K.bar(mt, V(0, y - 0.19 * math.cos(a), 0.22 - 0.19 * math.sin(a)), V(0, y + 0.19 * math.cos(a), 0.22 + 0.19 * math.sin(a)), 0.006, side=X)
    for a, b in (((0.36, 0.22), (0.04, 0.2)), ((0.36, 0.22), (0.13, 0.48)), ((0.04, 0.2), (0.15, 0.56)), ((0.04, 0.2), (-0.24, 0.47)), ((0.13, 0.48), (-0.24, 0.53)), ((-0.36, 0.22), (-0.22, 0.64))):
        K.bar(fm, V(0, a[0], a[1]), V(0, b[0], b[1]), 0.028, side=X)
    bk.blob(V(0, 0.16, 0.6), (0.055, 0.085, 0.03), seg=8, rings=5)
    mt.box(V(-0.17, -0.22, 0.63), V(0.17, -0.2, 0.65), 0)
    m = fr @ Matrix.Scale(k, 4)
    for sh, s in zip(shapes, (fm, bk, mt)):
        K.place(s, m)
        me = bpy.data.meshes.new('tmp')
        s.bm.to_mesh(me)
        s.bm.free()
        sh.bm.from_mesh(me)
        bpy.data.meshes.remove(me)


def garage():
    z = BZ
    top = AZ0 - 2 * GAP - z

    def st(name, m, x, y, half, h, look, **k):
        return stand(name, m, x, y, half, h, look, host_at(BASE, x, y), z, **k)

    def fk(name, coat, legs, x, y, *a, **k):
        return folk(name, coat, legs, x, y, *a, host=host_at(BASE, x, y), z=z, **k)
    # racks of two storeys, as full as they always are
    cols = ('c_red', 'c_blue', 'c_green', 'c_teal', 'c_cream', 'train_b', 'black')
    for i, x in enumerate((-1.72, 0.18, 2.12)):
        p, d = st('bike_rack', 'steel', x, -1.0, (0.78, 0.44), 0.84, lambda q: [q.box(V(-0.78, y - 0.02, zz), V(0.78, y + 0.02, zz + 0.035), 0) for y in (-0.3, 0.3) for zz in (0.02, 0.42)] + [q.box(V(a - 0.02, b - 0.02, 0), V(a + 0.02, b + 0.02, 0.46), 0) for a in (-0.76, 0.0, 0.76) for b in (-0.3, 0.3)],
                  at=(-0.4, -0.44, 0.42), n=-Y, more=(((0.4, -0.44, 0.42), -Y, 0.3),))
        by = {}
        for lv in range(2):
            for k in range(3):
                m = cols[(i * 2 + (lv + k) % 3) % len(cols)]
                fm = by.setdefault(m, Shape())
                bk, mt = by.setdefault('black', Shape()), by.setdefault('metal', Shape())
                bike((fm, bk, mt), at_(V(x - 0.5 + k * 0.48 + 0.05 * lv, -1.0, z + GAP + 0.04 + lv * 0.4), 180 * ((k + lv) % 2) + RND.uniform(-3, 3)), 0.62)
        for m, s in by.items():
            deco(p, m, s)
    # the snack wall: croquettes behind little doors
    p, d = st('snack_wall', 'c_red', 3.85, -1.25, (0.72, 0.24), 0.84, lambda q: q.box(V(-0.72, -0.24, 0), V(0.72, 0.24, 0.84), 0.02), at=(-0.58, -0.24, 0.16), n=-Y, more=(((0.58, -0.24, 0.16), -Y, 0.2),))
    d('metal', lambda q: [q.box(V(-0.62 + k * 0.21, -0.25, 0.28 + r * 0.19), V(-0.43 + k * 0.21, -0.238, 0.45 + r * 0.19), 0) for k in range(6) for r in range(2)])
    d('lamp', lambda q: [q.box(V(-0.605 + k * 0.21, -0.256, 0.295 + r * 0.19), V(-0.445 + k * 0.21, -0.248, 0.435 + r * 0.19), 0) for k in range(6) for r in range(2)])
    d('leather', lambda q: [q.blob(V(-0.525 + k * 0.21, -0.262, 0.335 + r * 0.19), (0.058, 0.012, 0.024), seg=10, rings=5) for k in range(6) for r in range(2) if (k * 3 + r) % 5])
    text(p, 'yellow', 'KROKETTEN', V(3.85, -1.492, z + GAP + 0.75), -Y, 0.1, 0.01, 0.003, 1.1)

    def bite(p, k):
        deco(p, 'leather', Shape().tube([V(0.09, -0.17, 0.545) * k, V(0.03, -0.12, 0.585) * k], [0.024 * k, 0.024 * k], seg=8))
        deco(p, 'leather', Shape().box(V(-0.09, 0.08, 0.28) * k, V(0.09, 0.19, 0.52) * k, 0.03))
    fk('hungry', 'c_green', 'denim', 4.1, -2.25, -28, 0.62, 'hair', 'long', ((-0.17, -0.06, 0.4), (0.1, -0.17, 0.52)), bite, mc=0.1)
    # ticket gates
    p, d = st('ticket_gates', 'metal', 2.3, -2.55, (0.62, 0.19), 0.44, lambda q: [q.box(V(x - 0.06, -0.19, 0), V(x + 0.06, 0.19, 0.44), 0.025) for x in (-0.56, 0, 0.56)] + [q.box(V(-0.62, -0.17, 0), V(0.62, 0.17, 0.03), 0.006)], at=(0, 0, 0.44))
    d('glass_d', lambda q: [q.box(V(min(a, b), -0.012, 0.12), V(max(a, b), 0.012, 0.4), 0.004) for a, b in ((-0.5, -0.3), (-0.26, -0.06), (0.06, 0.26), (0.3, 0.5))])
    d('green_l', lambda q: [q.cyl(V(x, -0.12, 0.443), 0.034, 0.012, seg=12) for x in (-0.56, 0.0)])
    d('red_l', lambda q: q.cyl(V(0.56, -0.12, 0.443), 0.034, 0.012, seg=12))

    # somebody whose bicycle was here this morning, and the man who mends the rest
    def key(p, k):
        deco(p, 'brass', K.torus(Shape(), V(0.2, -0.09, 0.8) * k, 0.03 * k, 0.009 * k, axis=Y, seg=12, ring=5).box(V(0.193, -0.1, 0.68) * k, V(0.207, -0.08, 0.77) * k, 0).box(V(0.2, -0.1, 0.685) * k, V(0.235, -0.08, 0.7) * k, 0))
        deco(p, 'c_plum', Shape().tube([V(-0.05, -0.1, 0.52) * k, V(-0.03, -0.115, 0.4) * k], [0.02 * k, 0.03 * k], seg=6))
    fk('lost_his_bike', 'c_cream', 'navy', -1.55, -2.65, 8, 0.64, 'hair_c', 'short', ((-0.12, -0.04, 0.72), (0.2, -0.09, 0.66)), key)
    x = 0.35
    p, d = st('bike_repair', 'red', x, -2.75, (0.42, 0.18), 0.52, lambda q: [K.bar(q, V(*a), V(*b), 0.03) for a, b in (((0.3, 0, 0.32), (0.03, 0, 0.33)), ((0.3, 0, 0.32), (0.1, 0, 0.1)), ((0.03, 0, 0.33), (0.12, 0, 0.04)), ((0.03, 0, 0.33), (-0.18, 0, 0.11)), ((0.1, 0, 0.1), (-0.18, 0, 0.07)), ((-0.3, 0, 0.32), (-0.17, 0, 0.0)))], at=(0.3, -0.18, 0.32), n=-Y, mc=0.15)
    d('black', lambda q: [K.torus(q, V(s * 0.3, 0, 0.32), 0.17, 0.017, axis=Y, seg=20, ring=5) for s in (-1, 1)] and q.box(V(0.08, -0.04, 0), V(0.2, 0.04, 0.04), 0.01).box(V(-0.18, -0.14, 0), V(-0.15, 0.14, 0.025), 0))
    d('metal', lambda q: [K.spokes(q, V(s * 0.3, 0, 0.32), Y, 0.16, 8, 0.006, 0.006) for s in (-1, 1)] and q.cyl(V(0.3, -0.09, 0.32), 0.06, 0.18, axis=Y, seg=14) and q.cyl(V(0.03, -0.03, 0.33), 0.055, 0.012, axis=Y, seg=14))

    def wrench(p, k):
        deco(p, 'metal', Shape().box(V(-0.2, -0.2, 0.43) * k, V(-0.17, -0.17, 0.62) * k, 0).box(V(-0.22, -0.2, 0.6) * k, V(-0.15, -0.17, 0.65) * k, 0))
        K.apron(B, p, 'denim', k)
    fk('bike_mender', 'c_blue', 'navy', 1.05, -2.8, -62, 0.6, 'hair_b', 'bun', ((-0.18, -0.16, 0.46), (0.15, -0.16, 0.42)), wrench, mc=0.15)
    # a cargo bike with the whole family in it
    x, y = 3.55, -3.12
    p, d = st('cargo_bike', 'c_teal', x, y, (0.52, 0.2), 0.34, lambda q: q.prism([V(-0.5, -0.17, 0.12), V(0.04, -0.17, 0.1), V(0.1, -0.17, 0.34), V(-0.52, -0.17, 0.34)], V(0, 0.34, 0), 0.012).box(V(0.05, -0.015, 0.13), V(0.42, 0.015, 0.17), 0) and K.bar(q, V(0.4, 0, 0.15), V(0.3, 0, 0.5), 0.03) and K.bar(q, V(0.1, 0, 0.2), V(0.12, 0, 0.58), 0.03), at=(-0.36, -0.17, 0.225), n=-Y, mc=0.2)
    d('black', lambda q: [K.torus(q, V(a, 0, r), r - 0.017, 0.017, axis=Y, seg=20, ring=5) for a, r in ((-0.6, 0.12), (0.42, 0.18))] and q.blob(V(0.3, 0, 0.52), (0.08, 0.05, 0.025), seg=8, rings=5).box(V(0.1, -0.14, 0.57), V(0.13, 0.14, 0.59), 0))
    for a, m, h in ((-0.36, 'hair_b', 0.0), (-0.12, 'hair', 0.05)):
        K.human(B, p, at_(V(x + a, y, z + 0.2 + h), -90, 0.62), ('yellow', 'c_red')[a > -0.2], legs=None, hair=m, style='long' if a > -0.2 else 'short', skin='skin' if a > -0.2 else 'skin_b', arms=((-0.14, -0.1, 0.16), (0.14, -0.1, 0.16)))
    # columns that carry the deck
    for x in (1.5, 4.5):
        p, d = st('column', 'iron_b', x, -3.38, (0.17, 0.17), top, lambda q: q.box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.12), 0.015).cyl(V(0, 0, top / 2), 0.11, top, seg=20).box(V(-0.17, -0.17, top - 0.1), V(0.17, 0.17, top), 0.015))
        d('stone', lambda q: [K.hoop(q, [(0.1, -0.02), (0.135, -0.02), (0.135, 0.02), (0.1, 0.02)], V(0, 0, zz), seg=20) for zz in (0.16, top - 0.14)])
        scr(p, V(x, -3.55, 0.92), -Y, True)
        d('iron_b', lambda q: q.box(V(-0.1, -0.17, 0.34), V(0.1, -0.05, 0.6), 0.01))


def deck():
    for i in range(3):
        for s, y0, y1 in ((-1, -YY, 0.0), (1, 0.0, YY)):
            a, b = seam(AXS[i], AXS[i + 1], i, 3)
            c, d = (y0, y1 - G) if s < 0 else (y0 + G, y1)
            p = part('deck', 'concrete', bx(a, b, c, d, AZ0, GZ, step=0.45), bev=0.02)
            DECK[AXS[i], AXS[i + 1], y0, y1] = p
            xm, zm = (a + b) / 2, (AZ0 + GZ) / 2
            scr(p, V(xm - 0.8, s * YY, zm), Y * s, True)
            scr(p, V(xm + 0.8, s * YY, zm), Y * s, False, 0.3)
            if i != 1:
                sx = -1 if i == 0 else 1
                scr(p, V(X0 if i == 0 else X1, s * 1.0, zm), X * sx, True)
                scr(p, V(X0 if i == 0 else X1, s * 2.5, zm), X * sx, False, 0.45)
            jt = Shape()
            K.joints(jt, a, b, c, d, GZ, 0.4, 0.4, 0.005)
            decal(deco(p, 'concrete_b', jt))
            if s < 0 and i:     # the edge above the garage says what is under it
                q = Shape()
                sb(q, a, b, -YY - 0.012, -YY + 0.004, AZ0 + 0.03, AZ0 + 0.065)
                sb(q, a, b, -YY - 0.012, -YY + 0.004, GZ - 0.055, GZ - 0.03)
                decal(deco(p, 'iron_b', q))
    text(deck_at(0.2, -1), 'iron_b', 'FIETSEN', V(0.2, -YY - 0.001, (AZ0 + GZ) / 2), -Y, 0.13, 0.014, 0.004, 1.25)
    text(deck_at(3.2, -1), 'iron_b', 'UITGANG', V(3.2, -YY - 0.001, (AZ0 + GZ) / 2), -Y, 0.13, 0.014, 0.004, 1.25)


# ===================================================================== tracks and platforms =====================================================================
def tracks():
    for ty in (T1, T2):
        for i in range(3):
            a, b = seam(PXS[i], PXS[i + 1], i, 3)
            p = part('track', 'ballast', bx(a, b, ty - 0.6, ty + 0.6, GZ + GAP, TB, step=(0.23, 0.2, None)), bev=0.0)
            for v in p.data.vertices:       # loose stones
                if v.co.z > TB - 0.001 and a + 0.02 < v.co.x < b - 0.02 and abs(v.co.y - ty) < 0.58:
                    v.co.z += RND.uniform(-0.012, 0.004)
            TRACK[PXS[i], PXS[i + 1], ty - 0.6, ty + 0.6] = p
            sl, rl = Shape(), Shape()
            n = round((b - a) / 0.25)
            for k in range(n):
                x = a + (b - a) * (k + 0.5) / n
                sb(sl, x - 0.055, x + 0.055, ty - 0.46, ty + 0.46, TB - 0.03, TB + 0.02, 0)
            for s in (-1, 1):
                sb(rl, a, b, ty + s * 0.27 - 0.04, ty + s * 0.27 + 0.04, TB + 0.02, TB + 0.034)
                sb(rl, a, b, ty + s * 0.27 - 0.01, ty + s * 0.27 + 0.01, TB + 0.03, RT - 0.02)
                sb(rl, a, b, ty + s * 0.27 - 0.022, ty + s * 0.27 + 0.022, RT - 0.025, RT)
            deco(p, 'sleeper', sl)
            deco(p, 'rail', rl)
            anchor(deck_at((a + b) / 2, ty), V((a + b) / 2, ty, GZ), Z)
            if i == 2:
                scr(p, V(X1, ty, (GZ + TB) / 2), X, True)
        p, d = stand('buffer_stop', 'red', -2.5, ty, (0.17, 0.36), 0.5, lambda q: q.box(V(-0.02, -0.4, 0.26), V(0.1, 0.4, 0.42), 0.02) and [K.bar(q, V(0.04, s * 0.27, 0.36), V(-0.17, s * 0.27, 0.04), 0.06) and q.box(V(0.01, s * 0.27 - 0.03, 0.03), V(0.07, s * 0.27 + 0.03, 0.3), 0) for s in (-1, 1)], host_at(TRACK, -2.5, ty), TB, at=(0.04, 0, 0.42), mc=0.25)
        d('paint', lambda q: [q.box(V(0.098, -0.34 + k * 0.17, 0.262), V(0.104, -0.26 + k * 0.17, 0.418), 0) for k in range(5)], True)
        d('dark', lambda q: [q.cyl(V(0.15, s * 0.24, 0.34), 0.055, 0.1, axis=X, seg=14).cyl(V(0.2, s * 0.24, 0.34), 0.085, 0.025, axis=X, seg=16) for s in (-1, 1)])
        d('red_l', lambda q: q.cyl(V(0.04, 0.33, 0.46), 0.03, 0.07, seg=10))


def platforms():
    for nm, (c, d) in (('front', FRONT), ('mid', MID)):
        for i in range(3):
            a, b = seam(PXS[i], PXS[i + 1], i, 3)
            zm = 1.92
            p = part(f'platform_{nm}', 'platform', bx(a, b, c, d, GZ + GAP, PZ, step=0.3), bev=0.012, seg=1)
            PLAT[PXS[i], PXS[i + 1], c, d] = p
            xm = (a + b) / 2
            if nm == 'front':
                ps = [(x, k == 0, 0.3 * k) for k, x in enumerate(((-2.55, -1.1), (0.2, 1.7), (2.95, 4.4))[i])]      # clear of the deck's
                for x, fo, mc in ps:
                    scr(p, V(x, c, zm), -Y, fo, mc)
                bk = [Shape(), Shape()]
                K.slates(bk, lambda u, z: (V(xm + u, c, z), -Y), lambda z: (b - a) / 2 - 0.02, GZ + 0.05, PZ - 0.08, 0.2, 0.1, 0.012, 0.008, (0.7, 0.3), RND)  # noqa: B023
                deco(p, 'platform', bk[0])
                deco(p, 'platform_b', bk[1])
                anchor(deck_at(xm, (c + d) / 2), V(xm, (c + d) / 2, GZ), Z)
            else:
                for y in (-0.62, 0.62):
                    anchor(deck_at(xm + 0.3, y), V(xm + 0.3, y, GZ), Z, 0.0 if y < 0 else 0.4)
            if i == 2:
                scr(p, V(X1, (c + d) / 2, zm), X, True)
            # paving, a coping along each track, the white line and the ribbed strip for who can't see it
            pv, jt, cp, wl, rb = Shape(), Shape(), Shape(), Shape(), Shape()
            sb(pv, a + 0.002, b - 0.002, c + 0.006, d - 0.006, PZ - 0.02, PZ + 0.002)
            decal(deco(p, 'paving', pv))
            K.joints(jt, a, b, c, d, PZ + 0.001, 0.31, 0.31, 0.004)
            decal(deco(p, 'paving_b', jt))
            for e, s in (((d, -1),) if nm == 'front' else ((c, 1), (d, -1))):
                sb(cp, a, b, *sorted((e - s * 0.03, e + s * 0.12)), PZ - 0.05, PZ + 0.004, 0.008)
                sb(wl, a, b, *sorted((e + s * 0.14, e + s * 0.18)), PZ - 0.01, PZ + 0.012)
                for k in range(3):
                    sb(rb, a, b, *sorted((e + s * (0.225 + k * 0.035), e + s * (0.24 + k * 0.035))), PZ, PZ + 0.006)
            if nm == 'front':
                sb(cp, a, b, c - 0.02, c + 0.1, PZ - 0.05, PZ + 0.004, 0.008)
            deco(p, 'stone', cp)
            deco(p, 'stone', wl)
            decal(deco(p, 'yellow', rb))
    for i, (a, b) in enumerate(((PX0, 1.0 - G), (1.0 + G, X1))):
        c, d = BACK
        p = part('garden', 'grass', bx(a, b, c, d, GZ + GAP, GG, step=0.25), bev=0.02)
        PLAT[PX0 if i == 0 else 1.0, 1.0 if i == 0 else X1, c, d] = p
        for x in ((-0.2,) if i == 0 else (1.6,)):
            anchor(deck_at(x, 3.0), V(x, 3.0, GZ), Z)
        scr(p, V((-1.4, 1.7)[i], d, 1.755), Y, True)
        scr(p, V((0.2, 3.2)[i], d, 1.755), Y, False, 0.4)
        tf = Shape()
        K.tufts(tf, [V(RND.uniform(a + 0.1, b - 0.1), RND.uniform(c + 0.1, d - 0.08), GG) for _ in range(24)], RND, (0.05, 0.1))
        deco(p, 'leaf', tf)


# ===================================================================== the train shed =====================================================================
# Arches across both tracks. A place on one is an angle: 0 at the front (-y), 90 on top, 180 at the back.
YC, AA, ZS, BB = -0.27, 3.03, 3.7, 1.65
XR = (-2.55, -1.4, -0.25, 0.86)
TH = 0.15       # the glazing's frames


def arc(a, d=0.0, x=0.0):
    t = math.radians(a)
    n = V(0, -math.cos(t) / AA, math.sin(t) / BB).normalized()
    return V(x, YC - AA * math.cos(t), ZS + BB * math.sin(t)) + n * d


def arc_n(a):
    t = math.radians(a)
    return V(0, -math.cos(t) / AA, math.sin(t) / BB).normalized()


def arc_slab(bm, x0, x1, a0, a1, d0, d1, step=7.5):
    n = max(1, round((a1 - a0) / step))
    A = K.span(a0, a1, n)
    K.slab_into(bm, [[arc(a, d1, x) for x in (x0, x1)] for a in A], [[arc(a, d0, x) for x in (x0, x1)] for a in A])


def shed():
    ends = []
    for i, x in enumerate(XR):
        w0, w1 = (0.09, 0.09) if i < 3 else (0.12, 0.12)
        f = Fine()
        arc_slab(f.px.bm, x - w0, x + w1, 0, 180, -0.17, 0, 10)
        for d0, d1, w in ((-0.17, -0.135, 1.0), (-0.035, 0.0, 1.0), (-0.15, -0.02, 0.3)):       # flanges and a web
            arc_slab(f.bm, x - w0 * w, x + w1 * w, 0, 180, d0, d1)
        for s, yo, yi in ((-1, YC - AA + 0.004, YC - AA + 0.16), (1, YC + AA - 0.004, YC + AA - 0.16)):
            z0 = PZ if s < 0 else GG
            ym = (yo + yi) / 2
            f.px.box(V(x - 0.08, min(yo, yi), z0 + 0.2), V(x + 0.08, max(yo, yi), ZS + 0.06), 0)
            f.px.box(V(x - 0.17, ym - 0.17, z0 + GAP), V(x + 0.17, ym + 0.17, z0 + 0.22), 0)
            f.look(lambda q: q.box(V(x - 0.17, ym - 0.17, z0 + GAP), V(x + 0.17, ym + 0.17, z0 + 0.12), 0.02).cyl(V(x, ym, z0 + 0.2), 0.11, 0.2, seg=16, r2=0.07).cyl(V(x, ym, (z0 + ZS) / 2), 0.062, ZS - z0 - 0.1, seg=16).cyl(V(x, ym, ZS - 0.16), 0.07, 0.24, seg=16, r2=0.12).box(V(x - 0.11, ym - 0.09, ZS - 0.06), V(x + 0.11, ym + 0.09, ZS + 0.06), 0.012))  # noqa: B023
        p = part('shed_arch', 'iron', f)
        ends.append(p)
        bd, rv = Shape(), Shape()
        for s, yo in ((-1, YC - AA + 0.004), (1, YC + AA - 0.004)):
            z0, ym = (PZ if s < 0 else GG), yo - s * 0.078
            bd.box(V(x - 0.1, min(yo, yo - s * 0.05), z0 + 0.62), V(x + 0.1, max(yo, yo - s * 0.05), z0 + 0.86), 0.01)     # a plate for the screw
            K.hoop(bd, [(0.06, -0.02), (0.085, -0.02), (0.085, 0.02), (0.06, 0.02)], V(x, ym, z0 + 0.5), seg=10)
            K.hoop(bd, [(0.06, -0.02), (0.085, -0.02), (0.085, 0.02), (0.06, 0.02)], V(x, ym, z0 + 1.0), seg=10)
            scr(p, V(x, yo, z0 + 0.74), Y * s, s < 0, 0.0 if s < 0 else 0.35)
            anchor(host_at(PLAT, x, ym), V(x, ym, z0), Z, 0.0 if s < 0 else 0.2)
            # a curl of iron between the column and the arch
            K.torus(bd, V(x, yo - s * 0.42, ZS - 0.12), 0.24, 0.018, axis=X, seg=14, ring=4)
            K.torus(bd, V(x, yo - s * 0.29, ZS - 0.42), 0.11, 0.015, axis=X, seg=8, ring=3)
        deco(p, 'iron_b', bd)
        for a in range(18, 176, 18):
            for e in (-1, 1):
                q = arc(a, -0.085, x)
                K.bolts(rv, [q + X * e * (w1 * 0.3)], X * e, 0.026, 0.012)
        deco(p, 'iron_b', rv)
        for a, mc in ((90, 0.0), (30, 0.25), (150, 0.5)):
            anchor(p, arc(a, 0, x - (0.03 if i == 3 else 0)), arc_n(a), mc)
        if i == 3:
            for a in (40, 140):
                anchor(p, arc(a, -0.085, x + w1), X, 0.0 if a == 40 else 0.3)
    xs = ((-2.75, -1.23), (-1.224, -0.08), (-0.074, XR[3] + 0.122))
    for i, (x0, x1) in enumerate(xs):
        xm = (x0 + x1) / 2
        for nm, a0, a1, pu, sc in (('front', 8, 60, (8, 25, 42, 60), ((42, 0.0), (25, 0.4))), ('crown', 60, 120, (60, 75, 90, 105, 120), ((75, 0.0), (105, 0.25))), ('back', 120, 172, (120, 138, 155, 172), ((138, 0.0), (155, 0.5)))):
            f = Fine()
            A = [a for a in ([a0 + 0.25] + [q for q in range(10, 180, 10) if a0 + 0.5 < q < a1 - 0.5] + [a1 - 0.25])]
            K.slab_into(f.px.bm, [[arc(a, TH, x) for x in (x0, x1)] for a in A], [[arc(a, GAP, x) for x in (x0, x1)] for a in A])
            for u0, u1, k in ((x0, x0 + 0.05, 1), (x1 - 0.05, x1, 1), (xm - 0.02, xm + 0.02, 0)):
                arc_slab(f.bm, u0, u1, a0 + 0.25, a1 - 0.25, GAP if k else 0.05, TH if k else 0.12, 5)
            for a in pu:
                e0, e1 = (a + 0.25, a + 1.6) if a == a0 else (a - 1.6, a - 0.25) if a == a1 else (a - 0.6, a + 0.6)
                arc_slab(f.bm, x0 + 0.03, x1 - 0.03, e0, e1, 0.03, TH - 0.02 if a not in (a0, a1) else TH, 5)
            p = part(f'glass_{nm}', 'iron', f)
            g = Shape()
            arc_slab(g.bm, x0 + 0.03, x1 - 0.03, a0 + 0.8, a1 - 0.8, 0.07, 0.085, 5)
            deco(p, 'glass', g)
            bs = Shape()
            for a, mc in sc:
                scr(p, arc(a, TH, xm), arc_n(a), not mc, mc)
                n = arc_n(a)
                bs.box(V(-0.12, -0.12, -0.1), V(0.12, 0.12, 0), 0.01, K.frame(arc(a, TH, xm), X, n.cross(X), n))
            deco(p, 'iron', bs)
            if nm == 'crown':       # the vent along the ridge
                rd, lv = Shape(), Shape()
                zt = arc(90, TH).z
                sb(rd, x0 + 0.01, x1 - 0.01, YC - 0.3, YC + 0.3, zt + 0.19, zt + 0.235, 0.012)
                rd.prism([V(x0 + 0.01, YC - 0.3, zt + 0.23), V(x0 + 0.01, YC + 0.3, zt + 0.23), V(x0 + 0.01, YC, zt + 0.32)], X * (x1 - x0 - 0.02), 0.006)
                for s in (-1, 1):
                    for k in range(2):
                        sb(lv, x0 + 0.04, x1 - 0.04, YC + s * 0.23 - 0.012, YC + s * 0.23 + 0.012, zt - 0.01 + k * 0.1, zt + 0.06 + k * 0.1)
                    for x in (x0 + 0.03, xm, x1 - 0.03):
                        sb(lv, x - 0.02, x + 0.02, YC + s * 0.23 - 0.02, YC + s * 0.23 + 0.02, zt - 0.02, zt + 0.2)
                deco(p, 'iron_b', rd)
                deco(p, 'iron', lv)
    # the end screen: a fan of glass over the tracks, with the name on its beam and a clock
    x0, x1, zb = XR[3] + 0.128, XR[3] + 0.278, 3.62
    ring = [arc(a, 0.16, x0) for a in range(0, 181, 10)]
    f = Fine()
    f.px.prism([V(x0, ring[0].y, zb)] + ring + [V(x0, ring[-1].y, zb)], X * (x1 - x0))
    arc_slab(f.bm, x0, x1, 0, 180, -0.02, 0.16, 5)
    f.look(lambda q: q.box(V(x0, ring[0].y, zb), V(x1, ring[-1].y, zb + 0.36), 0.014))
    c = V(x0, YC, zb + 0.34)
    k0 = 0.42
    for a in range(15, 180, 15):
        e = arc(a, 0.0, 0)
        d = V(0, e.y - YC, e.z - c.z)
        f.look(lambda q: K.bar(q, c + X * 0.06 + d * k0, c + X * 0.06 + d * 1.0, 0.035, 0.05, side=X.cross(d).normalized()))  # noqa: B023
    for k in (k0, 0.74):
        pts = [c + X * 0.06 + V(0, (arc(a).y - YC), (arc(a).z - c.z if a not in (0, 180) else 0)) * k for a in range(0, 181, 9)]
        f.look(lambda q: [K.bar(q, a, b, 0.045, 0.06, side=X) for a, b in zip(pts, pts[1:])] and None)  # noqa: B023
    p = part('end_screen', 'iron', f)
    g = Shape()
    arcp = [arc(a, 0.0, x0 + 0.055) for a in range(6, 175, 6)]
    g.prism([V(x0 + 0.055, arcp[0].y, zb + 0.3)] + arcp + [V(x0 + 0.055, arcp[-1].y, zb + 0.3)], X * 0.012)
    deco(p, 'glass', g)
    q = Shape()
    sb(q, x1 - 0.004, x1 + 0.006, YC - 1.75, YC + 1.75, zb + 0.04, zb + 0.32)
    deco(p, 'iron_b', q)
    deco(p, 'paint', K.letters(Shape(), 'STATION', facing(V(x1 + 0.006, YC, zb + 0.178), X), 0.22, 0.03, 0.006, 1.5))
    dial(p, V(x1 - 0.03, YC, zb + 0.74), X, 0.3, 0.05)
    for y, mc in ((-2.25, 0.0), (2.25, 0.0)):
        scr(p, V(x1, YC + y, zb + 0.18), X, y < 0, 0.2 if y > 0 else 0)
    scr(p, arc(65, 0.07, x1), X, False, 0.45)


def dial(host, c, n, r, depth=0.03, when=(6.92, 55)):
    """A station clock: a white face in an iron rim, twelve marks and two hands. when: hours and minutes."""
    fr = facing(c, n)
    fc, bk = Shape(), Shape()
    fc.cyl(c + n * depth / 2, r, depth, axis=n, seg=28)
    K.hoop(bk, [(r - 0.01, -0.01), (r + 0.045, -0.01), (r + 0.045, depth + 0.02), (r - 0.01, depth + 0.02)], c, axis=n, seg=28)
    for k in range(12):
        a = math.pi * k / 6
        m = fr @ Matrix.Rotation(-a, 4, 'Z')
        L = 0.24 if k % 3 == 0 else 0.15
        bk.box(V(-0.03 * r * (1.6 if k % 3 == 0 else 1), r * (0.92 - L), depth), V(0.03 * r * (1.6 if k % 3 == 0 else 1), r * 0.92, depth + 0.006), 0, m)
    for a, l, w in ((when[0] / 12, 0.52, 0.09), (when[1] / 60, 0.8, 0.06)):
        m = fr @ Matrix.Rotation(-2 * math.pi * a, 4, 'Z')
        bk.box(V(-w * r / 2, -0.16 * r, depth + 0.008), V(w * r / 2, l * r, depth + 0.018), 0, m)
    bk.cyl(c + n * (depth + 0.012), 0.07 * r, 0.025, axis=n, seg=12)
    decal(deco(host, 'paint', fc))
    deco(host, 'black', bk)


# ===================================================================== the IJsvogel =====================================================================
# The body of a coach in cross-section. A place on it is (x, s): s runs over the coach from its back sill (0) via the edge of the roof (1..2) and the
# crown (2..3) to its front sill (5). The nose is the same section, getting smaller.
W, ZL, ZH, RY, RZ = 0.6, 2.1, 2.99, 0.5, 0.53
NOSE = K.Curve([(3.35, 1.0, 1.0), (3.65, 0.985, 0.965), (3.95, 0.93, 0.85), (4.2, 0.83, 0.68), (4.38, 0.69, 0.53), (4.48, 0.54, 0.44)])
NX = 4.48


def sec(s):
    """Point (y, z) and normal of the section at s."""
    m = 1.0
    if s > 2.5:
        s, m = 5 - s, -1.0
    if s <= 1:
        return m * W, ZL + (ZH - ZL) * s, m, 0.0
    if s <= 2:
        t = math.radians(90 * (s - 1))
        ny, nz = math.cos(t) / RY, math.sin(t) / RZ
        ln = math.hypot(ny, nz)
        return m * (W - RY + RY * math.cos(t)), ZH + RZ * math.sin(t), m * ny / ln, nz / ln
    return m * (W - RY) * (1 - (s - 2) * 2), ZH + RZ, 0.0, 1.0


def F(x, s, d=0.0):
    y, z, ny, nz = sec(s)
    ky, kz = NOSE(x) if x > 3.35 else (1.0, 1.0)
    return V(x, T1 + y * ky + ny * d, ZL + (z - ZL) * kz + nz * d)


def surf(x, s):
    y, z, ny, nz = sec(s)
    if x <= 3.35:
        return F(x, s), V(0, ny, nz)
    e, h = 0.004, 0.01
    a, b = max(0.0, s - e), min(5.0, s + e)
    n = (F(x, b) - F(x, a)).cross(F(min(NX, x + h), s) - F(max(3.0, x - h), s)).normalized()
    return F(x, s), n if n.dot(V(0, ny, nz)) > 0 else -n


SIDE = [0.0, 0.2, 0.45, 0.72, 1.0, 1.12, 1.26, 1.4, 1.55]
OVER = [1.56, 1.7, 1.85, 2.0, 2.5, 3.0, 3.15, 3.3, 3.44]


def coach_shell(x0, x1, S, dx=0.35, th=0.05):
    f = Fine()
    n = max(1, round((x1 - x0) / dx))
    for bm, xs, ss in ((f.bm, K.span(x0, x1, n), S), (f.px.bm, K.span(x0, x1, max(1, n // 3) if x1 <= 3.4 else n), S)):
        K.slab_into(bm, [[F(x, s) for s in ss] for x in xs], [[F(x, s, -th) for s in ss] for x in xs])
    return f


def paint(host, m, x0, x1, s0, s1, n=None, lift=0.004, front=True, mc=0.0):
    """Paint on a side: s as on the back; front mirrors it."""
    if front:
        s0, s1 = 5 - s1, 5 - s0
    q = Shape()
    n = n or (max(1, round((x1 - x0) / (0.35 if x1 <= 3.4 else 0.08))), max(1, round(abs(s1 - s0) / 0.12)) if max(s0, 5 - s1) > 0.99 or x1 > 3.4 or (s0 < 1 < s1) or (s0 < 4 < s1) else 1)
    K.skin(q, surf, (x0, x1), (s0, s1), n, lift)
    return decal(deco(host, m, q, mc))


def windows(host, xs, w, front):
    g, r = Shape(), Shape()
    for x in xs:
        a, b = (0.47, 0.97) if not front else (4.03, 4.53)
        K.skin(g, surf, (x - w / 2, x + w / 2), (a, b), (1, 1), 0.012)
        K.skin(r, surf, (x - w / 2 - 0.022, x + w / 2 + 0.022), (a - 0.028, b + 0.028), (1, 1), 0.008)
    decal(deco(host, 'dark', r))
    decal(deco(host, 'glass_d', g))


def door(host, x, front):
    q, g, d = Shape(), Shape(), Shape()
    t = (lambda a, b: (5 - b, 5 - a)) if front else (lambda a, b: (a, b))
    K.skin(d, surf, (x - 0.215, x + 0.215), t(0.1, 1.07), (1, 6), 0.009)
    for e in (-1, 1):
        K.skin(q, surf, (x + min(e * 0.006, e * 0.2), x + max(e * 0.006, e * 0.2)), t(0.12, 1.05), (1, 6), 0.013)
        K.skin(g, surf, (x + min(e * 0.05, e * 0.155), x + max(e * 0.05, e * 0.155)), t(0.42, 0.95), (1, 1), 0.017)
    decal(deco(host, 'dark', d))
    decal(deco(host, 'train_b', q))
    decal(deco(host, 'glass_d', g))
    c, n = surf(x, 4.7 if front else 0.3)
    h = Shape()
    h.box(V(-0.11, -0.012, -0.004), V(-0.09, 0.012, 0.014), 0, facing(c + X * 0.0 + Z * 0.12, n)).box(V(0.24, 0.06, 0), V(0.27, 0.09, 0.016), 0, facing(c, n))
    deco(host, 'lamp', h)


def bogie(ty, x, host):
    f = solid(V(x - 0.34, ty - 0.33, TB + GAP), V(x + 0.34, ty + 0.33, 2.163), lambda q: [q.box(V(x - 0.36, ty + s * 0.37 - 0.03, 2.0), V(x + 0.36, ty + s * 0.37 + 0.03, 2.09), 0.012) for s in (-1, 1)] + [q.box(V(x - 0.12, ty - 0.36, 1.98), V(x + 0.12, ty + 0.36, 2.163), 0.012)])
    p = part('bogie', 'dark', f)
    wh, sp = Shape(), Shape()
    for a in (-0.22, 0.22):
        for s in (-1, 1):
            K.turned(wh, [(0.13, -0.03), (0.16, -0.028), (0.16, 0.018), (0.178, 0.02), (0.178, 0.03), (0.1, 0.032)], V(x + a, ty + s * 0.275, RT + 0.158), axis=Y * -s, seg=14)
            sp.cyl(V(x + a, ty + s * 0.41, RT + 0.158), 0.045, 0.04, axis=Y, seg=10)
        wh.cyl(V(x + a, ty, RT + 0.158), 0.03, 0.5, axis=Y, seg=8)
    deco(p, 'steel', wh)
    deco(p, 'yellow', sp)
    anchor(host_at(TRACK, x, ty), V(x, ty, TB), Z)
    return p


def coach_floor(name, x0, x1, bogies, ends):
    f = bx(x0, x1, T1 - 0.52, T1 + 0.52, 2.17, FL)
    p = part(name, 'carpet', f, bev=0.008, seg=1)
    for x in bogies:
        b = bogie(T1, x, p)
        anchor(b, V(x, T1, 2.163), Z)
    aisle, un = Shape(), Shape()
    sb(aisle, x0 + 0.05, x1 - 0.05, T1 - 0.1, T1 + 0.1, FL - 0.004, FL + 0.003)
    decal(deco(p, 'coach_in', aisle))
    xm = (x0 + x1) / 2
    for a, b, d in ((-0.45, -0.1, 0.4), (-0.02, 0.45, 0.45)):
        sb(un, xm + a, xm + b, T1 - d, T1 + d, 1.97, 2.18, 0.02)
    deco(p, 'dark', un)
    for x, th, wk in ends:      # the end walls of the coach, with the door to the next one
        q = Shape()
        q.prism([V(x, T1 + (sec(s)[0]) * 0.9, 2.2 + (sec(s)[1] - 2.2) * 0.955) for s in (0.15, 0.6, 1, 1.25, 1.5, 1.75, 2, 3, 3.25, 3.5, 3.75, 4, 4.4, 4.85)], X * th)
        deco(p, 'coach_in', q)
        e = Shape()
        for a in (x - 0.008, x + th + 0.002):
            sb(e, a, a + 0.006, T1 - 0.17, T1 + 0.17, FL + 0.01, FL + 0.86)
        deco(p, 'dark', e)
        if wk:                  # the bellows between the coaches
            be = Shape()
            for k in range(4):
                a = x + th + 0.006 + k * 0.028
                for s in (-1, 1):
                    sb(be, a, a + 0.018, T1 + s * 0.27 - 0.04, T1 + s * 0.27 + 0.04, 2.2, 3.3 - 0.01 * (k % 2))
                sb(be, a, a + 0.018, T1 - 0.3, T1 + 0.3, 3.26, 3.34 - 0.01 * (k % 2))
            deco(p, 'black', be)
    return p


TA, TM, TE = -2.2, -0.74, 0.76          # the silent coach
MA, ME = 0.9, 3.35                      # the motor coach, without its nose


def seat(host, x, y, turn, person=None, m='seat', mc=0.0):
    """A seat with somebody in it: person(host, frame of the hips)."""
    def look(q):
        q.box(V(-0.17, -0.19, 0.1), V(0.17, 0.16, 0.2), 0.03).box(V(-0.17, 0.1, 0.12), V(0.17, 0.2, 0.52), 0.03).box(V(-0.12, 0.1, 0.5), V(0.12, 0.2, 0.6), 0.03)
        q.box(V(-0.1, -0.1, 0), V(0.1, 0.1, 0.12), 0)
    p, d = stand('seat', m, x, y, (0.18, 0.2), 0.6, look, host, FL, turn=turn, mc=mc, at=(0, 0.06, 0.6))
    d('paint', lambda q: q.box(V(-0.115, 0.094, 0.53), V(0.115, 0.206, 0.605), 0.012))
    if person:
        person(p, at_(V(x, y, FL + GAP + 0.2), turn, 0.74) @ Matrix.Translation(V(0, 0.02, 0)))
    return p, d


def put(p, m, fr, fn):
    q = Shape()
    fn(q)
    deco(p, m, K.place(q, fr))


def pax(coat, hair, style='short', skin='skin', arms=((-0.15, -0.17, 0.1), (0.15, -0.17, 0.1)), nod=0.0, extra=None, trousers='denim'):
    def go(p, fr):
        head = K.human(B, p, fr, coat, legs='down', lean=6, trousers=trousers, hair=hair, skin=skin, arms=arms, style=style, nod=nod)
        if extra:
            extra(p, fr, head)
    return go


def silent_coach():
    """STILTE, it says on the windows: silence. The brass band that boarded can't read."""
    fl = coach_floor('coach_floor', TA, TE, (-1.6, 0.16), ((TA + 0.01, 0.04, False), (TE - 0.05, 0.04, True)))
    for front in (True, False):
        for i, (a, b) in enumerate(((TA, TM - G / 2), (TM + G / 2, TE))):
            w = part('coach_side_' + ('front' if front else 'back'), 'train', coach_shell(a, b, [5 - s for s in reversed(SIDE)] if front else SIDE), bev=0.006, seg=1)
            paint(w, 'train_b', a, b, 0.0, 0.17, front=front)
            paint(w, 'train_c', a, b, 0.4, 1.12, front=front)
            paint(w, 'train_b', a, b, 1.17, 1.22, front=front)
            xd = a + 0.32 if i == 0 else b - 0.32
            windows(w, (a + 0.8, a + 1.22) if i == 0 else (b - 1.22, b - 0.8), 0.32, front)
            door(w, xd, front)
            xm = (a + b) / 2 + (0.29 if i == 0 else -0.29)
            if front:
                scr(w, *surf(-1.3 if i == 0 else a + 0.18, 5 - 0.26), True)
                scr(w, *surf(xm, 5 - 1.4), False, 0.3)
                if i:
                    text(w, 'paint', 'STILTE', V(b - 0.86, T1 - W - 0.002, 2.36), -Y, 0.115, 0.008, 0.003, 1.15)
            else:
                scr(w, *surf(xm if i == 0 else 0.05, 1.4), True)
                scr(w, *surf(a + 0.3 if i == 0 else b - 0.17, 1.4), False, 0.45)
    for i, (a, b) in enumerate(((TA, TM - G / 2), (TM + G / 2, TE))):
        r = part('coach_roof', 'train_c', coach_shell(a, b, OVER), bev=0.006, seg=1)
        xm = (a + b) / 2
        rb = Shape()
        for y in (-0.24, 0.24):
            sb(rb, a + 0.05, b - 0.05, T1 + y - 0.01, T1 + y + 0.01, 3.47, 3.503)
        deco(r, 'metal', rb)
        scr(r, V(a + 0.25 if i == 0 else b - 0.25, T1, ZH + RZ), Z, True)
        if i == 0:
            scr(r, V(b - 0.2, T1, ZH + RZ), Z, False, 0.4)
    r = [o for o in bpy.context.scene.objects if o.name.startswith('coach_roof') and o.parent is None][-1]
    p, d = stand('air_con', 'metal', TM + 0.62, T1, (0.4, 0.26), 0.17, lambda q: q.box(V(-0.4, -0.26, 0), V(0.4, 0.26, 0.17), 0.03), r, ZH + RZ, mc=0.15)
    d('dark', lambda q: [K.hoop(q, [(0.03, 0), (0.12, 0), (0.12, 0.012), (0.03, 0.012)], V(k * 0.24, 0, 0.165), seg=16) for k in (-1, 1)] and [q.box(V(-0.404, -0.2 + k * 0.1, 0.05), V(-0.396, -0.13 + k * 0.1, 0.12), 0) for k in range(4)])

    # a tuba, a trumpet, a drum, and somebody who came here to read
    def tuba(p, fr, h):
        put(p, 'brass', fr, lambda q: K.turned(q, [(0.03, 0), (0.045, 0.12), (0.07, 0.22), (0.13, 0.3), (0.17, 0.33), (0.15, 0.335)], V(0.13, -0.17, 0.12), axis=V(0.15, -0.1, 1), seg=20) and K.torus(q, V(0.03, -0.17, 0.12), 0.11, 0.034, axis=Y, seg=20, ring=7).tube([V(0.03, -0.2, 0.22), V(0.01, -0.16, 0.36), V(0.0, -0.1, 0.36)], [0.014, 0.012, 0.018], seg=6))

    def trumpet(p, fr, h):
        put(p, 'brass', fr, lambda q: K.turned(q, [(0.012, 0), (0.014, 0.2), (0.03, 0.27), (0.075, 0.33), (0.07, 0.334)], V(0, -0.1, 0.355), axis=V(0, -1, 0.2), seg=16) and K.torus(q, V(0, -0.24, 0.34), 0.045, 0.01, axis=X, seg=14, ring=5))

    def drum(p, fr, h):
        put(p, 'c_red', fr, lambda q: q.cyl(V(0, -0.21, 0.15), 0.17, 0.13, axis=V(0, -0.3, 1), seg=22))
        put(p, 'paint', fr, lambda q: [q.cyl(V(0, -0.21, 0.15) + V(0, -0.3, 1).normalized() * k, 0.174, 0.02, axis=V(0, -0.3, 1), seg=22) for k in (-0.065, 0.065)] and q.tube([V(-0.17, -0.16, 0.36), V(-0.02, -0.25, 0.26)], [0.009, 0.012], seg=6).tube([V(0.17, -0.16, 0.38), V(0.05, -0.25, 0.28)], [0.009, 0.012], seg=6))

    def book(p, fr, h):
        put(p, 'c_green', fr, lambda q: q.box(V(-0.13, -0.27, 0.15), V(0.13, -0.25, 0.33), 0))
        put(p, 'c_pink', h, lambda q: [q.blob(V(s * 0.08, 0, 0.395), (0.022, 0.026, 0.03), seg=8, rings=5) for s in (-1, 1)])
    hat = lambda fn: (lambda p, fr, h: (fn(p, fr, h), put(p, 'c_blue', h, lambda q: q.cyl(V(0, 0, 0.49), 0.095, 0.05, seg=16).blob(V(0, -0.07, 0.465), (0.07, 0.05, 0.012), seg=10, rings=5)), put(p, 'brass', h, lambda q: q.cyl(V(0, 0, 0.472), 0.097, 0.014, seg=16))))  # noqa: E731
    up = ((-0.1, -0.2, 0.3), (0.1, -0.2, 0.3))
    seat(fl, -1.62, T1 - 0.31, 90, pax('c_blue', 'hair', arms=((-0.12, -0.2, 0.18), (0.14, -0.2, 0.2)), extra=hat(tuba), trousers='navy'))
    seat(fl, -0.98, T1 - 0.31, -90, pax('c_blue', 'hair_b', 'long', arms=((-0.05, -0.2, 0.33), (0.06, -0.22, 0.32)), extra=hat(trumpet), trousers='navy'))
    seat(fl, -1.3, T1 + 0.31, 90, pax('c_blue', 'hair_c', skin='skin_b', arms=((-0.17, -0.16, 0.36), (0.17, -0.16, 0.38)), extra=hat(drum), trousers='navy'))
    seat(fl, 0.12, T1 - 0.31, -90, pax('c_plum', 'hair_c', 'bun', extra=book, arms=((-0.13, -0.24, 0.2), (0.13, -0.24, 0.2)), nod=14))
    seat(fl, -0.32, T1 + 0.31, -90, pax('c_cream', 'hair', arms=up, nod=0, extra=lambda p, fr, h: put(p, 'c_cream', h, lambda q: [q.blob(V(s * 0.09, -0.01, 0.4), (0.03, 0.034, 0.036), seg=7, rings=5) for s in (-1, 1)])), mc=0.3)


def motor_coach():
    fl = coach_floor('motor_floor', MA, ME - 0.02, (1.5, 2.8), ((MA + 0.01, 0.04, False),))
    for front in (True, False):
        w = part('motor_side_' + ('front' if front else 'back'), 'train', coach_shell(MA, ME - G / 2, [5 - s for s in reversed(SIDE)] if front else SIDE), bev=0.006, seg=1)
        paint(w, 'train_b', MA, ME - G / 2, 0.0, 0.17, front=front)
        paint(w, 'train_c', MA, ME - G / 2, 0.4, 1.12, front=front)
        paint(w, 'train_b', MA, ME - G / 2, 1.17, 1.22, front=front)
        windows(w, (1.72, 2.14, 2.56, 2.98), 0.32, front)
        door(w, MA + 0.33, front)
        fr = facing(V(2.83, T1 + W * (-1 if front else 1), 0) + Z * 2.36, Y * (-1 if front else 1))
        decal(deco(w, 'paint', K.letters(Shape(), 'IJSVOGEL', fr, 0.115, 0.008, 0.003, 1.25)))
        if front:
            scr(w, *surf(1.52, 5 - 0.24), True)
            scr(w, *surf(2.2, 5 - 0.24), False, 0.1)
            scr(w, *surf(2.35, 5 - 1.4), False, 0.4)
        else:
            scr(w, *surf(1.5, 1.4), True)
            scr(w, *surf(3.1, 1.4), False, 0.2)
    for i, (a, b) in enumerate(((MA, 2.2 - G / 2), (2.2 + G / 2, ME - G / 2))):
        r = part('motor_roof', 'train_c', coach_shell(a, b, OVER), bev=0.006, seg=1)
        zt = ZH + RZ
        if i == 0:
            scr(r, V(MA + 0.22 + 0.2, T1, zt), Z, True)
            p, d = stand('pantograph', 'red', 1.82, T1, (0.27, 0.22), 0.16, lambda q: q.box(V(-0.27, -0.2, 0.03), V(0.27, -0.16, 0.08), 0.006).box(V(-0.27, 0.16, 0.03), V(0.27, 0.2, 0.08), 0.006).box(V(-0.12, -0.2, 0.03), V(0.12, 0.2, 0.12), 0.012).box(V(-0.12, -0.11, 0.1), V(0.12, 0.11, 0.16), 0.012), r, zt)
            d('metal', lambda q: [q.cyl(V(sx * 0.22, sy * 0.18, 0.02), 0.03, 0.05, seg=10) for sx in (-1, 1) for sy in (-1, 1)] and [K.bar(q, V(0.18, s * 0.15, 0.09), V(-0.32, s * 0.08, 0.34), 0.022) and K.bar(q, V(-0.32, s * 0.08, 0.34), V(0.05, s * 0.05, 0.57), 0.018) for s in (-1, 1)] and q.box(V(-0.33, -0.09, 0.33), V(-0.31, 0.09, 0.35), 0))
            d('dark', lambda q: [q.box(V(0.02 + k, -0.2, 0.575), V(0.05 + k, 0.2, 0.595), 0.004).tube([V(0.035 + k, s * 0.19, 0.585), V(0.035 + k, s * 0.27, 0.565), V(0.035 + k, s * 0.31, 0.51)], [0.01] * 3, seg=5) for k in (0, 0.08) for s in (-1, 1)])
        else:
            scr(r, V(3.0, T1, zt), Z, True)

    # who is on board: the captain of the Gierzwaluw, who prefers the train, a heron with his catch, a girl with a rubber duck, and a man with a cactus
    def pilot(p, fr, h):
        put(p, 'navy', h, lambda q: q.cyl(V(0, 0, 0.49), 0.1, 0.045, seg=18).blob(V(0, -0.07, 0.465), (0.075, 0.05, 0.012), seg=12, rings=5))
        put(p, 'brass', h, lambda q: q.cyl(V(0, 0, 0.472), 0.102, 0.012, seg=18))
        put(p, 'paint', fr, lambda q: q.box(V(-0.2, -0.27, 0.1), V(0.2, -0.255, 0.34), 0))
        put(p, 'dark', fr, lambda q: [q.box(V(-0.17, -0.274, 0.12 + k * 0.045), V(0.17 - 0.05 * (k % 2), -0.27, 0.135 + k * 0.045), 0) for k in range(4)] and q)

    def duck(p, fr, h):
        put(p, 'duck', fr, lambda q: K.blend(q, [(V(0, -0.17, 0.15), (0.075, 0.09, 0.06)), (V(0, -0.22, 0.24), (0.05, 0.05, 0.05))], 0.03))
        put(p, 'beak', fr, lambda q: q.blob(V(0, -0.28, 0.235), (0.025, 0.03, 0.011), seg=8, rings=5))

    def cactus(p, fr, h):
        put(p, 'brick', fr, lambda q: q.lathe([(0.05, 0.08), (0.07, 0.18)], V(0, -0.17, 0), seg=12))
        put(p, 'leaf', fr, lambda q: q.blob(V(0, -0.17, 0.29), (0.045, 0.045, 0.14), seg=10, rings=8).tube([V(0.03, -0.17, 0.27), V(0.09, -0.17, 0.28), V(0.095, -0.17, 0.36)], [0.022, 0.024, 0.02], seg=7))
        put(p, 'c_pink', fr, lambda q: q.blob(V(0, -0.17, 0.44), (0.026, 0.026, 0.02), seg=8, rings=5))
        put(p, 'c_cream', h, lambda q: q.cyl(V(0, 0, 0.47), 0.14, 0.014, seg=18).cyl(V(0, 0, 0.5), 0.085, 0.06, seg=18))
    hold = ((-0.17, -0.24, 0.2), (0.17, -0.24, 0.2))
    seat(fl, 1.88, T1 - 0.31, 90, pax('navy', 'hair_c', extra=pilot, arms=hold, trousers='navy'))
    seat(fl, 2.52, T1 - 0.31, -90, pax('yellow', 'hair', 'long', extra=duck, arms=((-0.08, -0.17, 0.12), (0.08, -0.17, 0.12)), trousers='c_red'))
    seat(fl, 2.2, T1 + 0.31, -90, pax('c_green', None, skin='skin_b', extra=cactus, arms=((-0.08, -0.17, 0.13), (0.08, -0.17, 0.13))))
    p, d = seat(fl, 2.86, T1 + 0.31, -90, mc=0.2)      # the heron
    d('paint', lambda q: K.blend(q, [(V(0, 0.0, 0.32), (0.08, 0.1, 0.13))], 0.035).tube(*K.flowing([V(0, -0.03, 0.4), V(0, -0.1, 0.5), V(0, -0.04, 0.6), V(0, -0.07, 0.7)], [0.045, 0.028, 0.024, 0.036], 4), seg=8) and q)
    d('metal', lambda q: [q.blob(V(s * 0.07, 0.03, 0.32), (0.025, 0.1, 0.12), seg=9, rings=6) for s in (-1, 1)])
    d('beak', lambda q: q.cyl(V(0, -0.18, 0.7), 0.016, 0.18, axis=V(0, -1, -0.1), r2=0.003, seg=7).tube([V(0.03, 0, 0.22), V(0.04, -0.16, 0.22), V(0.04, -0.2, 0.03)], [0.009] * 3, seg=5).tube([V(-0.03, 0, 0.22), V(-0.04, -0.16, 0.22), V(-0.04, -0.2, 0.03)], [0.009] * 3, seg=5))
    d('black', lambda q: q.tube([V(0, -0.08, 0.725), V(0, 0.0, 0.73), V(0, 0.07, 0.69)], [0.014, 0.014, 0.003], seg=6).blob(V(0.03, -0.09, 0.71), (0.007,) * 3, seg=6, rings=4).blob(V(-0.03, -0.09, 0.71), (0.007,) * 3, seg=6, rings=4))


def nose():
    x0 = ME + G / 2
    xs = K.span(x0, NX, 12)
    cut = 0.62
    lo = Fine()
    low = [0.0, 0.15, 0.3, 0.46, cut - 0.004]
    for bm, ax in ((lo.bm, xs), (lo.px.bm, xs[::2])):
        for S in (low, [5 - s for s in reversed(low)]):
            K.slab_into(bm, [[F(x, s) for s in S] for x in ax], [[F(x, s, -0.05) for s in S] for x in ax])
    ty = lambda s: F(NX, s)  # noqa: E731
    lo.prism([ty(0), ty(cut), ty(5 - cut), ty(5)], X * 0.05)
    lo.box(V(x0 + 0.01, T1 - 0.5, 2.17), V(4.1, T1 + 0.5, FL), 0)
    a = part('nose_lower', 'train_b', lo, bev=0.008, seg=1)
    scr(a, *surf(3.66, 5 - 0.3), True)
    q = Shape()
    for s in (-1, 1):
        q.blob(F(4.33, 0.42 if s > 0 else 4.58, 0.0), (0.075, 0.05, 0.035), seg=14, rings=8)
    deco(a, 'lamp', q)
    q = Shape()
    for s in (-1, 1):
        q.blob(F(4.2, 0.42 if s > 0 else 4.58, 0.0), (0.04, 0.03, 0.025), seg=10, rings=6)
    deco(a, 'red_l', q)
    q = Shape().cyl(V(NX + 0.1, T1, 2.18), 0.05, 0.14, axis=X, seg=12).box(V(NX + 0.12, T1 - 0.08, 2.12), V(NX + 0.19, T1 + 0.08, 2.24), 0.015)
    q.box(V(NX - 0.35, T1 - 0.3, 1.94), V(NX - 0.02, T1 + 0.3, 2.12), 0.03)
    deco(a, 'dark', q)
    up = Fine()
    top = [cut + 0.004, 0.75, 0.88, 1.0, 1.2, 1.45, 1.7, 2.0, 2.5, 3.0, 3.3, 3.55, 3.8, 4.0, 4.12, 4.25, 5 - cut - 0.004]
    for bm, ax in ((up.bm, xs), (up.px.bm, xs[::2])):
        K.slab_into(bm, [[F(x, s) for s in top] for x in ax], [[F(x, s, -0.05) for s in top] for x in ax])
    up.prism([F(NX, s) for s in top], X * 0.05)
    u = part('nose_upper', 'train', up, bev=0.008, seg=1)
    scr(u, F(3.54, 2.5), Z, True)
    g, fr, wh = Shape(), Shape(), Shape()
    K.skin(fr, surf, (3.72, 4.3), (1.5, 3.5), (12, 16), 0.005)
    K.skin(g, surf, (3.76, 4.26), (1.6, 2.47), (12, 8), 0.01)
    K.skin(g, surf, (3.76, 4.26), (2.53, 3.4), (12, 8), 0.01)
    decal(deco(u, 'black', fr))
    decal(deco(u, 'glass_d', g))
    gs = Shape()
    for s in ((0.68, 1.05), (3.95, 4.32)):
        K.skin(gs, surf, (3.45, 3.72), s, (4, 4), 0.01)
    decal(deco(u, 'glass_d', gs))
    # the kingfisher's white cheeks
    for s in ((0.63, 1.15), (3.85, 4.37)):
        K.skin(wh, surf, (3.8, 4.2), s, (8, 6), 0.006)
    decal(deco(u, 'train_c', wh))

    def look(q):
        q.box(V(-0.17, -0.14, 0.02), V(0.17, 0.12, 0.14), 0.03).box(V(-0.16, 0.08, 0.05), V(0.16, 0.17, 0.5), 0.03)
    p, d = stand('driver', 'dark', 3.6, T1, (0.17, 0.17), 0.5, look, a, FL, turn=90, at=(0, 0.06, 0.5))
    h = K.human(B, p, at_(V(3.6, T1, FL + 0.15), 90, 0.7) @ Matrix.Translation(V(0, -0.02, 0)), 'c_blue', legs='down', lean=4, trousers='navy', hair='hair_b', style='bun', arms=((-0.12, -0.24, 0.16), (0.12, -0.24, 0.16)))
    put(p, 'train_b', h, lambda q: q.cyl(V(0, 0, 0.485), 0.1, 0.045, seg=18).blob(V(0, -0.07, 0.465), (0.075, 0.05, 0.012), seg=12, rings=5))
    d('screen', lambda q: q.box(V(-0.2, -0.42, 0.2), V(0.2, -0.41, 0.3), 0, Matrix.Identity(4)))


# ===================================================================== the goods train =====================================================================
def running_gear(name, x0, x1, axles, m='dark'):
    """Wheels and axle boxes under a wagon: one part, a plain box to the screws."""
    f = solid(V(x0 + 0.1, T2 - 0.33, TB + GAP), V(x1 - 0.1, T2 + 0.33, 2.15), lambda q: q.box(V(x0 + 0.05, T2 - 0.09, 2.04), V(x1 - 0.05, T2 + 0.09, 2.15), 0.012) and [q.box(V(a - 0.13, T2 + s * 0.38 - 0.02, 2.0), V(a + 0.13, T2 + s * 0.38 + 0.02, 2.15), 0.01) for a in axles for s in (-1, 1)])
    p = part(name, m, f)
    wh, sp = Shape(), Shape()
    for a in axles:
        for s in (-1, 1):
            K.turned(wh, [(0.12, -0.03), (0.15, -0.028), (0.15, 0.018), (0.168, 0.02), (0.168, 0.03), (0.1, 0.032)], V(a, T2 + s * 0.275, RT + 0.148), axis=Y * -s, seg=14)
            sp.cyl(V(a, T2 + s * 0.41, RT + 0.148), 0.05, 0.05, axis=Y, seg=10)
        wh.cyl(V(a, T2, RT + 0.148), 0.03, 0.5, axis=Y, seg=8)
    deco(p, 'steel', wh)
    deco(p, 'red', sp)
    for x in {round(axles[0] + 0.05, 2), round(axles[-1] - 0.05, 2)}:
        anchor(host_at(TRACK, x, T2), V(x, T2, TB), Z)
    anchor(p, V((x0 + x1) / 2, T2, 2.15), Z)
    return p


def buffers(host, m, x0, x1, z=2.24):
    q = Shape()
    for x, s in ((x0, -1), (x1, 1)):
        for y in (-0.3, 0.3):
            q.cyl(V(x + s * 0.03, T2 + y, z), 0.03, 0.07, axis=X, seg=10).cyl(V(x + s * 0.065, T2 + y, z), 0.06, 0.02, axis=X, seg=14)
    deco(host, m, q)


def goods_train():
    # a flat wagon with a container that has a container in it
    x0, x1 = -2.12, 0.1
    running_gear('wagon_gear', x0, x1, (-1.62, -0.42))
    w = part('flat_wagon', 'leather', bx(x0, x1, T2 - 0.52, T2 + 0.52, 2.157, 2.31), bev=0.01, seg=1)
    scr(w, V(-1.75, T2 + 0.52, 2.235), Y, True)
    scr(w, V(-0.25, T2 + 0.52, 2.235), Y, False, 0.3)
    buffers(w, 'dark', x0, x1)
    c0, c1, zc = x0 + 0.1, x1 - 0.1, 2.317
    ym, zt = T2, zc + 0.95
    anchor(w, V(-0.25, T2, 2.31), Z)

    def box(q):         # a corrugated steel box, open at the end where the next one shows
        t = 0.035
        q.box(V(c0, ym - 0.47, zc), V(c1, ym + 0.47, zc + 0.05), 0).box(V(c0, ym - 0.47, zt - 0.05), V(c1, ym + 0.47, zt), 0.006)
        for s in (-1, 1):
            sb(q, c0, c1, *sorted((ym + s * 0.45, ym + s * (0.45 - t))), zc, zt, 0)
            n = 13
            for k in range(n):
                x = c0 + 0.06 + (c1 - c0 - 0.12) * (k + 0.5) / n
                y0, y1 = sorted((ym + s * 0.44, ym + s * 0.468))
                q.box(V(x - 0.03, y0, zc + 0.05), V(x + 0.03, y1, zt - 0.05), 0)
        q.box(V(c0, ym - 0.45, zc), V(c0 + t, ym + 0.45, zt), 0)
        for x in (c0, c1 - 0.06):
            for s in (-1, 1):
                q.box(V(x, min(ym + s * 0.47, ym + s * 0.41), zc), V(x + 0.06, max(ym + s * 0.47, ym + s * 0.41), zt), 0.006)
    f = Fine()
    f.px.box(V(c0, ym - 0.47, zc), V(c1, ym + 0.47, zt), 0)
    f.look(box)
    p = part('container', 'c_teal', f)
    scr(p, V((c0 + c1) / 2 - 0.5, ym, zt), Z, True)
    scr(p, V((c0 + c1) / 2 + 0.5, ym, zt), Z, False, 0.35)
    q = Shape()
    for s in (-1, 1):       # the doors, open against the sides
        q.box(V(c1 - 0.02, ym + s * 0.49 - 0.012, zc + 0.03), V(c1 + 0.02, ym + s * 0.49 + 0.012, zt - 0.03), 0)
    for k in range(9):
        x = c0 + 0.12 + (c1 - c0 - 0.24) * k / 8
        q.box(V(x - 0.03, ym - 0.4, zt - 0.004), V(x + 0.03, ym + 0.4, zt + 0.012), 0.004)
    deco(p, 'c_teal', q)
    for s in (-1, 1):
        plate = Shape()
        sb(plate, (c0 + c1) / 2 - 0.34, (c0 + c1) / 2 + 0.34, *sorted((ym + s * 0.46, ym + s * 0.476)), zc + 0.34, zc + 0.68)
        deco(p, 'c_teal', plate)
        text(p, 'paint', 'ZEE', V((c0 + c1) / 2, ym + s * 0.476, zc + 0.51), Y * s, 0.24, 0.008, 0.004)
    # what's in it: a smaller one, with a smaller one on it
    p, d = K.thing(B, 'smaller_container', 'c_plum', V(-1.05, ym, zc + 0.05 + GAP), (0.55, 0.3), 0.48, lambda q: q.box(V(-0.55, -0.3, 0), V(0.55, 0.3, 0.48), 0.012) and [q.box(V(-0.48 + k * 0.12, -0.315, 0.04), V(-0.42 + k * 0.12, 0.315, 0.44), 0) for k in range(9)], None, at=(0.25, -0.3, 0.24), n=-Y)
    text(p, 'paint', 'ZEETJE', V(-1.05, ym - 0.316, zc + 0.3), -Y, 0.13, 0.008, 0.003)
    p, d = K.thing(B, 'smallest_container', 'train_b', V(-1.05, ym, zc + 0.05 + GAP * 2 + 0.48), (0.24, 0.17), 0.25, lambda q: q.box(V(-0.24, -0.13, 0), V(0.24, 0.13, 0.25), 0.01) and [q.box(V(-0.19 + k * 0.08, -0.14, 0.03), V(-0.15 + k * 0.08, 0.14, 0.22), 0) for k in range(5)], None, mc=0.2)
    # an open wagon full of cheese
    x0, x1 = 0.32, 2.3
    running_gear('wagon_gear', x0, x1, (0.72, 1.9))
    f = Fine()
    bx(x0, x1, T2 - 0.52, T2 + 0.52, 2.157, 2.31, sh=f)
    t = 0.05
    for a, b, c, d_ in ((x0, x1, T2 - 0.52, T2 - 0.52 + t), (x0, x1, T2 + 0.52 - t, T2 + 0.52), (x0 + 0.002, x0 + t, T2 - 0.5, T2 + 0.5), (x1 - t, x1 - 0.002, T2 - 0.5, T2 + 0.5)):
        f.box(V(a, c, 2.3), V(b, d_, 2.7), 0, step=0.4)
    w = part('cheese_wagon', 'brick_b', f, bev=0.006, seg=1)
    scr(w, V(x0 + 0.3, T2 + 0.52, 2.5), Y, True)
    scr(w, V(x1 - 0.3, T2 + 0.52, 2.5), Y, False, 0.3)
    buffers(w, 'dark', x0, x1)
    rb = Shape()
    for s in (-1, 1):
        for k in range(6):
            x = x0 + 0.06 + (x1 - x0 - 0.12) * k / 5
            sb(rb, x - 0.022, x + 0.022, *sorted((T2 + s * 0.515, T2 + s * 0.545)), 2.2, 2.71, 0.005)
        sb(rb, x0, x1, *sorted((T2 + s * 0.45, T2 + s * 0.54)), 2.69, 2.725, 0.005)
        text(w, 'paint', 'KAAS', V((x0 + x1) / 2, T2 + s * 0.522, 2.47), Y * s, 0.2, 0.008, 0.004, 1.2)
    deco(w, 'dark', rb)
    wheel = lambda q, x, y, z, r=0.2: q.lathe([(r * 0.75, 0), (r * 0.96, 0.03), (r, 0.075), (r * 0.96, 0.12), (r * 0.75, 0.15)], V(x, y, z), seg=16)  # noqa: E731
    for i, xm in enumerate((0.82, 1.8)):
        p, d = K.thing(B, 'cheeses', 'cheese', V(xm, T2, 2.31 + GAP), (0.4, 0.4), 0.47, lambda q: [wheel(q, x, y, z) for z in (0, 0.155) for x in (-0.2, 0.2) for y in (-0.2, 0.2)] and wheel(q, 0, 0, 0.31), w, gap=GAP, at=(0.0, 0.0, 0.465))  # noqa: B023
        if i:
            d('c_red', lambda q: wheel(q, -0.2, -0.2, 0.31) and wheel(q, 0.2, 0.2, 0.31))
        else:       # and who got there first
            d('fur', lambda q: K.blend(q, [(V(0.22, -0.2, 0.37), (0.05, 0.07, 0.055)), (V(0.22, -0.27, 0.42), (0.036, 0.045, 0.036))], 0.025).tube(*K.flowing([V(0.22, -0.13, 0.33), V(0.27, -0.05, 0.325), V(0.33, -0.08, 0.32), V(0.36, -0.16, 0.32)], [0.009, 0.008, 0.007, 0.003], 4), seg=5))
            d('c_pink', lambda q: [q.cyl(V(0.22 + s * 0.035, -0.255, 0.46), 0.026, 0.01, axis=Y, seg=10) for s in (-1, 1)])
    # the shunter. The Dutch call this little engine a sik, a goat, and it has one
    x0, x1 = 2.55, 4.28
    running_gear('shunter_gear', x0, x1, (2.98, 3.85), 'black')
    fr = part('shunter_frame', 'black', bx(x0, x1, T2 - 0.5, T2 + 0.5, 2.157, 2.31), bev=0.012, seg=1)
    scr(fr, V(3.6, T2 + 0.5, 2.235), Y, True)
    scr(fr, V(x1, T2, 2.235), X, False, 0.2)
    buffers(fr, 'dark', x0, x1)
    for s in (-1, 1):
        q = Shape()
        K.stripes(q, facing(V((x0 + x1) / 2, T2 + s * 0.501, 2.235), Y * s), x1 - x0 - 0.1, 0.09, 0.14)
        decal(deco(fr, 'yellow', q))
    zf = 2.31 + GAP
    hd, d = K.thing(B, 'shunter_hood', 'shunter', V(3.8, T2, zf), (0.42, 0.3), 0.55, lambda q: q.box(V(-0.42, -0.3, 0), V(0.42, 0.3, 0.55), 0.045), fr, gap=GAP, at=False)
    d('dark', lambda q: [q.box(V(0.418, -0.2, 0.12 + k * 0.05), V(0.43, 0.2, 0.145 + k * 0.05), 0) for k in range(6)] + [q.box(V(-0.3 + k * 0.1, s * 0.302 - 0.004, 0.1), V(-0.24 + k * 0.1, s * 0.302 + 0.004, 0.36), 0) for k in range(6) for s in (-1, 1)] and q.cyl(V(0.32, 0.2, 0.62), 0.035, 0.2, seg=12))
    d('lamp', lambda q: [q.cyl(V(0.435, s * 0.2, 0.47), 0.045, 0.03, axis=X, seg=14) for s in (-1, 1)])
    zh = zf + 0.55

    def goat(q):
        K.blend(q, [(V(0, 0.03, 0.22), (0.075, 0.16, 0.08)), (V(0, -0.14, 0.33), (0.045, 0.06, 0.07)), (V(0, -0.21, 0.38), (0.04, 0.07, 0.04))] + [(V(a, b, 0.09), (0.026, 0.028, 0.11)) for a in (-0.045, 0.045) for b in (-0.08, 0.13)], 0.03)
    p, d = K.thing(B, 'goat', 'paint', V(3.78, T2, zh + GAP), (0.17, 0.2), 0.31, goat, hd, 62, gap=GAP, at=(0, 0.05, 0.3))
    d('hair_c', lambda q: [q.tube([V(s * 0.02, -0.17, 0.42), V(s * 0.035, -0.13, 0.49), V(s * 0.05, -0.06, 0.51)], [0.014, 0.011, 0.003], seg=6) for s in (-1, 1)] and q.tube([V(0, -0.23, 0.35), V(0, -0.235, 0.26)], [0.02, 0.003], seg=6).blob(V(0, 0.18, 0.27), (0.02, 0.035, 0.025), seg=7, rings=5))
    d('black', lambda q: [q.blob(V(s * 0.036, -0.215, 0.4), (0.008, 0.01, 0.01), seg=6, rings=4) for s in (-1, 1)] and [q.cyl(V(a, b, 0.012), 0.026, 0.026, seg=8) for a in (-0.045, 0.045) for b in (-0.08, 0.13)])
    d('c_blue', lambda q: q.cyl(V(0, -0.19, 0.44), 0.05, 0.035, seg=14).blob(V(0, -0.24, 0.425), (0.045, 0.035, 0.007), seg=10, rings=5))
    a, b, c, e = 2.62, 3.36, T2 - 0.44, T2 + 0.44
    f = Fine()
    for u0, u1, v0, v1 in ((a, b, c, c + 0.05), (a, b, e - 0.05, e), (a + 0.002, a + 0.05, c + 0.01, e - 0.01), (b - 0.05, b - 0.002, c + 0.01, e - 0.01)):
        f.box(V(u0, v0, zf), V(u1, v1, zf + 0.47), 0, step=0.4)
    for u in (a + 0.001, b - 0.071):
        for v in (c + 0.001, e - 0.071):
            f.box(V(u, v, zf + 0.44), V(u + 0.07, v + 0.07, zf + 1.0), 0)
    cb = part('shunter_cab', 'shunter', f, bev=0.008, seg=1)
    scr(cb, V((a + b) / 2, e, zf + 0.24), Y, True)
    text(cb, 'black', 'SIK 7', V((a + b) / 2, c - 0.001, zf + 0.26), -Y, 0.14, 0.008, 0.004)
    rf = part('shunter_roof', 'dark', K.shell(Fine(), lambda u, v: V(u, T2 + v, zf + 1.09 + 0.09 * (1 - (v / 0.52) ** 2)), lambda u, v: V(u, T2 + v, zf + 1.0 + GAP + 0.03 * (1 - (v / 0.52) ** 2)), (a - 0.07, b + 0.07), (-0.52, 0.52), (3, 10), (1, 6)), bev=0.0)
    scr(rf, V((a + b) / 2, T2, zf + 1.18), Z, True)

    def beard(p, k):        # and so has its driver
        deco(p, 'hair_c', Shape().blob(V(0, -0.07, 0.555) * k, (0.05 * k, 0.03 * k, 0.07 * k), seg=10, rings=7))
        cap('c_blue')(p, k)
    folk('shunter_driver', 'denim', 'denim', (a + b) / 2, T2, 70, 0.6, 'hair_c', 'short', ((-0.17, -0.1, 0.42), (0.15, -0.16, 0.45)), beard, fr, 2.31)


# ===================================================================== wires =====================================================================
def overhead_line():
    x, yf, yb, zb = 2.62, -3.22, 2.68, 4.52
    f = Fine()
    for y, z0 in ((yf, PZ), (yb, GG)):
        f.px.box(V(x - 0.17, y - 0.17, z0 + GAP), V(x + 0.17, y + 0.17, z0 + 0.2), 0)
        f.px.box(V(x - 0.07, y - 0.07, z0 + 0.18), V(x + 0.07, y + 0.07, zb + 0.1), 0)

        def mast(q, y=y, z0=z0):
            q.box(V(x - 0.17, y - 0.17, z0 + GAP), V(x + 0.17, y + 0.17, z0 + 0.12), 0.02)
            for a in (-0.05, 0.05):
                q.box(V(x + a - 0.012, y - 0.06, z0 + 0.1), V(x + a + 0.012, y + 0.06, zb + 0.22), 0)
            n = 6
            for k in range(n):
                za, zc = z0 + 0.15 + (zb - z0 - 0.1) * k / n, z0 + 0.15 + (zb - z0 - 0.1) * (k + 1) / n
                K.bar(q, V(x - 0.05, y, za if k % 2 else zc), V(x + 0.05, y, zc if k % 2 else za), 0.04, 0.014)
        f.look(mast)
    f.px.box(V(x - 0.06, yf - 0.06, zb), V(x + 0.06, yb + 0.06, zb + 0.2), 0)

    def beam(q):
        for z in (zb + 0.015, zb + 0.185):
            q.box(V(x - 0.05, yf - 0.1, z - 0.015), V(x + 0.05, yb + 0.1, z + 0.015), 0)
        n = 18
        for k in range(n):
            a, b = yf + (yb - yf) * k / n, yf + (yb - yf) * (k + 1) / n
            K.bar(q, V(x, a, zb + (0.02 if k % 2 else 0.18)), V(x, b, zb + (0.18 if k % 2 else 0.02)), 0.04, 0.014, side=X)
        q.box(V(x - 0.1, -0.35, zb - 0.02), V(x + 0.1, -0.05, zb + 0.21), 0.012)
    f.look(beam)
    p = part('overhead_line', 'steel', f)
    scr(p, V(x, -0.2, zb + 0.2), Z, True)
    q = Shape().box(V(x - 0.1, yf - 0.075, PZ + 0.5), V(x + 0.1, yf, PZ + 0.74), 0.01)
    deco(p, 'steel', q)
    scr(p, V(x, yf - 0.07, PZ + 0.62), -Y, False, 0.15)
    anchor(host_at(PLAT, x, yf), V(x, yf, PZ), Z)
    anchor(host_at(PLAT, x, yb), V(x, yb, GG), Z, 0.3)
    wr, ins, ye = Shape(), Shape(), Shape()
    for ty in (T1, T2):
        for a, b in ((XR[3] + 0.3, x), (x, X1 - 0.05)):
            wr.cyl(V((a + b) / 2, ty, 4.155), 0.008, b - a, axis=X, seg=6)
            pts = [V(a + (b - a) * k / 8, ty, 4.27 + 0.16 * ((2 * k / 8 - 1) ** 2)) for k in range(9)]
            wr.tube(pts, [0.008] * 9, seg=5)
            for k in (1, 3, 5, 7):
                wr.cyl(V(pts[k].x, ty, (pts[k].z + 4.155) / 2), 0.005, pts[k].z - 4.155, seg=5)
        K.bar(wr, V(x, ty + 0.02, 4.43), V(x, ty - 0.02, 4.155), 0.014, side=X)
        for k in range(3):
            ins.cyl(V(x, ty + 0.01, 4.455 + k * 0.025), 0.034, 0.014, seg=12)
    deco(p, 'black', wr)
    deco(p, 'brick_b', ins)
    q = Shape()
    for y, z0 in ((yf, PZ), (yb, GG)):
        q.prism([V(x + 0.066, y - 0.055, z0 + 0.95), V(x + 0.066, y + 0.055, z0 + 0.95), V(x + 0.066, y, z0 + 1.05)], X * 0.006)
    deco(p, 'yellow', q)
    # a crow's nest, with somebody in it who has a season ticket
    nx, by = Shape(), Shape()
    for k in range(5):
        K.torus(nx, V(x, 1.0, zb + 0.225 + k * 0.012), 0.085 + 0.012 * (k % 3), 0.014, seg=11 + k, ring=4, wobble=lambda a, k=k: 0.012 * math.sin(3 * a + k * 2))
    K.blend(by, [(V(x, 1.0, zb + 0.29), (0.05, 0.075, 0.05)), (V(x, 0.92, zb + 0.35), (0.036, 0.04, 0.036))], 0.025)
    by.tube([V(x, 1.05, zb + 0.3), V(x, 1.15, zb + 0.32)], [0.03, 0.015], seg=6)
    deco(p, 'leather', nx)
    deco(p, 'black', by)
    deco(p, 'beak', Shape().cyl(V(x, 0.87, zb + 0.345), 0.012, 0.06, axis=-Y, r2=0.002, seg=6))


# ===================================================================== the hall =====================================================================
def wall(name, m, along, a0, a1, c0, c1, z0, z1, ops, out, mc=0.0, pane='glass', frame='iron_b', bands=()):
    """A wall with openings: to the screws a plain slab. along: 'x' or 'y'; it runs from a0 to a1 and lies between c0 and c1. ops:
    (middle, half width, sill, spring, arched); out: the side of the street, -1 or 1. bands: heights of the light courses."""
    P = (lambda u, c, z: V(u, c, z)) if along == 'x' else (lambda u, c, z: V(c, u, z))
    off = P(0, c1 - c0, 0) if along == 'x' else V(c1 - c0, 0, 0)
    f = Fine()
    f.px.box(V(*P(a0, c0, z0)), V(*P(a1, c1, z1)), 0)
    edges = [a0] + [e for u, h, *_ in ops for e in (u - h, u + h)] + [a1]
    f.look(lambda q: [q.box(P(a, c0, z0), P(b, c1, z1), 0) for a, b in zip(edges[::2], edges[1::2]) if b - a > 0.004])
    fr, st, gl = Shape(), Shape(), Shape()
    co, cm = (c0 if out < 0 else c1), (c0 + c1) / 2
    for u, h, sill, spring, arched in ops:
        if sill > z0 + 0.01:
            f.look(lambda q: q.box(P(u - h - 0.002, c0 + 0.001, z0), P(u + h + 0.002, c1 - 0.001, sill), 0))  # noqa: B023
            sb(st, *box_of(P(u - h - 0.05, co - 0.03 * (out < 0), sill - 0.05), P(u + h + 0.05, co + 0.03 * (out > 0) + 0.0, sill)))
        rise = [V(u + h * math.cos(math.pi * k / 8), 0, spring + h * math.sin(math.pi * k / 8)) for k in range(9)] if arched else [V(u + h, 0, spring), V(u - h, 0, spring)]
        top = rise[0].z if not arched else spring + h
        pts = [P(u + h + 0.002, c0 + 0.001, z1), P(u + h + 0.002, c0 + 0.001, spring)] + [P(p.x, c0 + 0.001, p.z) for p in rise] + [P(u - h - 0.002, c0 + 0.001, spring), P(u - h - 0.002, c0 + 0.001, z1)]
        f.look(lambda q: q.prism(pts, off * ((c1 - c0 - 0.002) / (c1 - c0))))  # noqa: B023
        # a stone arch round it, the frame and the glass
        w = 0.055
        if arched:
            for k in range(8):
                p, q_ = (V(math.cos(math.pi * j / 8), 0, math.sin(math.pi * j / 8)) for j in (k, k + 1))
                st.prism([P(u + p.x * h, co, spring + p.z * h), P(u + q_.x * h, co, spring + q_.z * h), P(u + q_.x * (h + w), co, spring + q_.z * (h + w)), P(u + p.x * (h + w), co, spring + p.z * (h + w))], P(0, out * 0.018, 0))
            st.box(*box2(P(u - 0.045, co, top - 0.01), P(u + 0.045, co + out * 0.034, top + 0.1)), 0)
        else:
            st.box(*box2(P(u - h - w, co, spring), P(u + h + w, co + out * 0.022, spring + 0.075)), 0)
        lo = sill if sill > z0 + 0.01 else z0 + 0.004
        for a, b in ((u - h, u - h + 0.03), (u + h - 0.03, u + h), (u - 0.014, u + 0.014)):
            fr.box(*box2(P(a, cm - 0.025, lo), P(b, cm + 0.025, spring + (h * 0.98 if arched and a > u - h and b < u + h else 0))), 0)
        for z in ([spring] + ([sill + 0.015] if sill > z0 + 0.01 else []) + ([lo + (spring - lo) * 0.55] if spring - lo > 0.45 else [])):
            fr.box(*box2(P(u - h, cm - 0.025, z - 0.015), P(u + h, cm + 0.025, z + 0.015)), 0)
        gp = [P(u + h, cm - 0.005, lo)] + [P(p.x, cm - 0.005, p.z) for p in rise] + [P(u - h, cm - 0.005, lo)]
        gl.prism(gp, P(0, 0.01, 0))
    for z in bands:
        for a, b in zip(edges[::2], edges[1::2]):
            if b - a > 0.06:
                st.box(*box2(P(a + 0.001, co, z - 0.03), P(b - 0.001, co + out * 0.012, z + 0.03)), 0)
    p = part(name, m, f, mc)
    if st.bm.faces:
        deco(p, 'stone', st)
    if ops:
        deco(p, frame, fr)
        deco(p, pane, gl)
    return p


def box2(p, q):
    """The two corners of a box, whichever way round they come."""
    return V(*(min(a, b) for a, b in zip(p, q))), V(*(max(a, b) for a, b in zip(p, q)))


def box_of(p, q):
    a, b = box2(p, q)
    return a.x, b.x, a.y, b.y, a.z, b.z


HY0, HS, HY1 = -1.83, 0.82, 3.47        # the hall's ends, and where its two halves meet
FA, FB = {}, {}                         # the upper floor and the attic's


def hall():
    w = 0.14
    for lv, (z0, z1) in enumerate(((GZ + GAP, 3.0 - GAP), (F1 + GAP, F2 - 0.18 - GAP))):
        nm = ('ground', 'upper')[lv]
        # towards the trains: these hang from what is above them
        for i, (a, b) in enumerate(((HY0, HS - G), (HS + G, HY1))):
            ym = (a + b) / 2
            ops = [(ym - 0.66, 0.42, z0, 2.36, True), (ym + 0.66, 0.42, z0, 2.36, True)] if not lv else [(ym + k * 0.78, 0.22, z0 + 0.28, z0 + 0.72, True) for k in (-1, 0, 1)]
            p = wall(f'platform_side_{nm}', 'brick', 'y', a, b, TX1 - w, TX1, z0, z1, ops, 1, bands=(z0 + 0.12, z0 + 0.5, z1 - 0.12) if not lv else (z0 + 0.14, z0 + 0.5))
            for y, mc in ((a + 0.4, 0.0), (b - 0.4, 0.3)):
                anchor(p, V(TX1 - w / 2, y, z1), Z, mc)
        # the street side
        a, b = HY0, HY1
        ym = (a + b) / 2
        ops = [(ym + k * 1.18, 0.4, z0, 2.36, True) for k in (-1, 0, 1)] if not lv else [(a + 0.55 + k * 0.84, 0.22, z0 + 0.28, z0 + 0.72, True) for k in range(6)]
        p = wall(f'street_side_{nm}', 'brick', 'y', a, b, TX0, TX0 + w, z0, z1, ops, -1, pane='glass_d' if not lv else 'glass', bands=(z0 + 0.12, z0 + 0.5, z1 - 0.12) if not lv else (z0 + 0.14, z0 + 0.5))
        if not lv:
            for k, y in enumerate((ym - 1.18 * 1.5 - 0.02, ym - 0.59, ym + 0.59, ym + 1.18 * 1.5)):
                scr(p, V(TX0, y, z0 + 0.72), -X, k in (1, 3), (0.5, 0, 0.25, 0)[k])
            aw = Shape()        # an awning over the doors
            sb(aw, TX0 - 0.3, TX0 + 0.01, ym - 1.72, ym + 1.72, 2.86, 2.9, 0.008)
            for k in range(8):
                K.bar(aw, V(TX0, ym - 1.68 + k * 0.48, 2.98), V(TX0 - 0.28, ym - 1.68 + k * 0.48, 2.89), 0.014)
            deco(p, 'iron_b', aw)
        else:
            for k, y in enumerate((a + 0.97, a + 2.65, a + 4.33)):
                scr(p, V(TX0, y, z0 + 0.5), -X, k == 1, (0.2, 0, 0.45)[k])
        # the far end
        c, d = TX0 + w + G, TX1 - w - G
        xm = (c + d) / 2
        p = wall(f'end_{nm}', 'brick', 'x', c, d, HY1 - w, HY1, z0, z1, [(xm, 0.3, z0 + (0.35 if not lv else 0.28), 2.36 if not lv else z0 + 0.66, True)], 1, bands=(z0 + 0.12, z0 + 0.5, z1 - 0.12) if not lv else (z0 + 0.14, z0 + 0.5))
        scr(p, V(xm - 0.5, HY1, z0 + 0.32), Y, True)
        scr(p, V(xm + 0.5, HY1, z0 + 0.32), Y, False, 0.4)
    for i, (a, b) in enumerate(((HY0 - 0.0, HS - G), (HS + G, HY1 + 0.03))):
        ym = (a + b) / 2
        for d_, nm, z0, z1, m in ((FA, 'upper_floor', 3.0, F1, 'floor'), (FB, 'attic_floor', F2 - 0.18, F2, 'floor')):
            e = 0.1
            f = d_[i] = part(nm, m, bx(TX0 - e, TX1 + e, a, b + (0.07 if i and e > 0.05 else 0), z0, z1), bev=0.01)
            scr(f, V(TX0 - e, ym - 0.5, (z0 + z1) / 2), -X, True)
            scr(f, V(TX0 - e, ym + 0.6, (z0 + z1) / 2), -X, False, 0.3)
            q = Shape()
            for x, s in ((TX0 - e, -1), (TX1 + e, 1)):
                sb(q, *sorted((x - s * 0.01, x + s * 0.018)), a, b, z1 - 0.06, z1 - 0.01, 0.004)
                sb(q, *sorted((x - s * 0.01, x + s * 0.01)), a, b, z0 + 0.01, z0 + 0.04)
            deco(f, 'stone', q)
            if nm == 'upper_floor':
                jt = Shape()
                K.joints(jt, TX0 + 0.16, TX1 - 0.16, a + 0.02, b - 0.02, z1, 0.62, 0.12, 0.003, True)
                decal(deco(f, 'leather', jt))
    slates()
    hall_inside()


XM, ZR = (TX0 + TX1) / 2, 5.62          # the ridge
XE = 0.9                               # half the width of the roof, eaves included


def slates():
    z0 = F2 + GAP
    sl = math.atan2(ZR - z0, XE)
    for i, (a, b) in enumerate(((HY0, HS - G / 2), (HS + G / 2, HY1 + 0.16))):
        for s, nm in ((-1, 'street'), (1, 'platform')):
            e, r = V(XM + s * XE, 0, z0), V(XM + s * 0.004, 0, ZR)
            up = (r - e).normalized()
            n = V(s * math.sin(sl), 0, math.cos(sl))
            t = 0.1 / math.sin(sl)
            pts = [e, r, r - Z * 0.1 / math.cos(sl), e - X * s * t]
            f = Fine()
            f.prism([p + Y * a for p in pts], Y * (b - a))
            p = part(f'roof_{nm}', 'slate', f)
            L = (r - e).length
            ym = (a + b) / 2
            sf = lambda u, v: (e + up * v + Y * (ym + u), n)  # noqa: E731, B023
            tl = [Shape(), Shape()]
            K.slates(tl, sf, lambda v: (b - a) / 2 - 0.004, 0.02, L - 0.05, 0.29, 0.17, 0.012, 0.014, (0.72, 0.28), RND, lean=0.012)  # noqa: B023
            deco(p, 'slate', tl[0])
            deco(p, 'slate_b', tl[1])
            q = Shape()
            if s > 0:       # the ridge, and the gutters
                sb(q, XM - 0.06, XM + 0.06, a, b, ZR - 0.03, ZR + 0.035, 0.012)
                for k in range(round((b - a) / 0.3)):
                    q.cyl(V(XM, a + 0.15 + k * 0.3, ZR + 0.06), 0.022, 0.08, r2=0.008, seg=8)
            q.tube([e + V(s * 0.03, a, -0.02), e + V(s * 0.03, b, -0.02)], [0.035, 0.035], seg=8)
            deco(p, 'copper', q)
            scr(p, sf(-0.62, L * 0.52)[0] + n * 0.012, n, True)
            scr(p, sf(0.9, L * 0.52)[0] + n * 0.012, n, False, 0.25)
            # a dormer
            u = 0.12
            c = sf(u, L * 0.42)[0]
            dm, gb, gl = Shape(), Shape(), Shape()
            fx = c.x + s * 0.12
            dm.prism([V(fx, c.y - 0.2, c.z - 0.13), V(fx, c.y + 0.2, c.z - 0.13), V(fx, c.y + 0.2, c.z + 0.16), V(fx, c.y, c.z + 0.34), V(fx, c.y - 0.2, c.z + 0.16)], -X * s * 0.46)
            for k in (-1, 1):
                gb.prism([V(fx + s * 0.04, c.y + k * 0.26, c.z + 0.1), V(fx + s * 0.04, c.y, c.z + 0.345), V(fx + s * 0.04, c.y, c.z + 0.385), V(fx + s * 0.04, c.y + k * 0.27, c.z + 0.135)], -X * s * 0.52)
            o = facing(V(fx + s * 0.002, c.y, c.z + 0.03), X * s)
            gl.box(V(-0.1, -0.11, 0), V(0.1, 0.11, 0.01), 0, o)
            deco(p, 'stone', dm)
            deco(p, 'copper', gb)
            deco(p, 'glass_d', gl)
    # the end of the attic, with a round window
    x0, x1, y = XM - XE + 0.18, XM + XE - 0.18, HY1 - 0.06
    f = Fine()
    f.prism([V(x0, y, z0), V(x1, y, z0), V(XM, y, ZR - 0.18)], Y * 0.1)
    p = part('attic_end', 'brick', f)
    q = Shape()
    K.hoop(q, [(0.13, 0), (0.18, 0), (0.18, 0.02), (0.13, 0.02)], V(XM, y + 0.098, z0 + 0.3), axis=Y, seg=24)
    deco(p, 'stone', q)
    deco(p, 'glass_d', Shape().cyl(V(XM, y + 0.1, z0 + 0.3), 0.135, 0.01, axis=Y, seg=24))
    scr(p, V(XM - 0.42, y + 0.1, z0 + 0.16), Y, True)
    scr(p, V(XM + 0.42, y + 0.1, z0 + 0.16), Y, False, 0.4)


def hall_inside():
    g = lambda x, y: deck_at(x, y)  # noqa: E731
    for y0, y1 in ((HY0 + 0.03, 0.0), (0.0, HY1 - 0.17)):       # a chequered floor
        q, n, t = Shape(), round((y1 - y0) / 0.265), (TX1 - TX0 - 0.32) / 5
        for i in range(5):
            for j in range(n):
                if (i + j) % 2 == 0:
                    a, c, d = TX0 + 0.16 + i * t, y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n
                    q.bm.faces.new([q.bm.verts.new(V(u, v, GZ + 0.004)) for u, v in ((a, c), (a + t, c), (a + t, d), (a, d))])
        decal(deco(g(XM, (y0 + y1) / 2), 'brick_b', q))

    def st(name, m, x, y, half, h, look, **k):
        return stand(name, m, x, y, half, h, look, g(x, y), GZ, **k)
    # downstairs: a piano for whoever passes, a coffee stand and the ticket office
    p, d = st('piano', 'black', -4.12, -0.55, (0.19, 0.42), 0.6, lambda q: q.box(V(-0.19, -0.42, 0.02), V(0.02, 0.42, 0.6), 0.015).box(V(0.0, -0.42, 0.24), V(0.19, 0.42, 0.33), 0.012).box(V(0.13, -0.41, 0), V(0.18, -0.36, 0.26), 0.006).box(V(0.13, 0.36, 0), V(0.18, 0.41, 0.26), 0.006), at=(-0.08, 0, 0.6))
    d('paint', lambda q: q.box(V(0.06, -0.37, 0.328), V(0.18, 0.37, 0.342), 0).box(V(0.022, -0.14, 0.4), V(0.03, 0.14, 0.55), 0))
    d('dark', lambda q: [q.box(V(0.06, -0.35 + k * 0.05, 0.34), V(0.13, -0.33 + k * 0.05, 0.352), 0) for k in range(15) if k % 7 not in (2, 6)])
    text(p, 'yellow', 'SPEEL MIJ', V(-4.311, -0.55, GZ + GAP + 0.36), -X, 0.12, 0.008, 0.002)       # play me
    x, y = -3.62, -0.55
    p, d = st('pianist', 'leather', x, y, (0.18, 0.2), 0.62, lambda q: q.cyl(V(0, 0, 0.2), 0.16, 0.05, seg=20).cyl(V(0, 0, 0.1), 0.03, 0.18, seg=10).cyl(V(0, 0, 0.015), 0.13, 0.03, seg=16), at=(0, 0, 0.62), mc=0.2)
    h = K.human(B, p, at_(V(x, y, GZ + GAP + 0.225), -90, 0.8), 'c_red', lean=-6, trousers='black', hair='hair', skin='skin_b', arms=((-0.17, -0.25, 0.19), (0.17, -0.25, 0.19)))
    put(p, 'c_green', h, lambda q: q.cyl(V(0, 0, 0.48), 0.088, 0.05, seg=16).cyl(V(0, 0, 0.45), 0.092, 0.03, seg=16))
    p, d = st('coffee_stand', 'wood', -3.7, 0.38, (0.46, 0.2), 0.42, lambda q: q.box(V(-0.44, -0.18, 0), V(0.44, 0.18, 0.39), 0.01).box(V(-0.46, -0.2, 0.38), V(0.46, 0.2, 0.42), 0.01), at=(0.3, 0, 0.42), mc=0.15)
    d('metal', lambda q: q.box(V(-0.34, -0.12, 0.42), V(0.0, 0.12, 0.66), 0.03))
    d('red', lambda q: q.box(V(-0.3, -0.125, 0.56), V(-0.04, 0.125, 0.62), 0))
    d('leather', lambda q: [q.cyl(V(0.12, 0.04, 0.435 + k * 0.02), 0.06, 0.016, seg=14) for k in range(5)])
    text(p, 'paint', 'KOFFIE', V(-3.7, 0.38 - 0.185, GZ + GAP + 0.2), -Y, 0.13, 0.008, 0.003)
    x, y = -3.98, 2.35
    p, d = st('ticket_office', 'wood', x, y, (0.24, 0.62), 0.78, lambda q: q.box(V(-0.2, -0.62, 0), V(0.2, 0.62, 0.36), 0.012).box(V(-0.24, -0.62, 0.35), V(0.24, 0.62, 0.39), 0.01).box(V(-0.2, -0.62, 0.7), V(0.2, 0.62, 0.78), 0.012) and [q.box(V(0.13, a - 0.02, 0.38), V(0.17, a + 0.02, 0.72), 0) for a in (-0.6, 0, 0.6)])
    d('brass', lambda q: [q.cyl(V(0.15, -0.52 + k * 0.08, 0.55), 0.008, 0.32, seg=6) for k in range(14) if k != 6])
    K.human(B, p, at_(V(x - 0.12, y + 0.28, GZ + GAP + 0.3), 90, 0.72), 'c_blue', legs=None, hair='hair_c', style='bun', arms=((-0.14, -0.18, 0.13), (0.14, -0.2, 0.13)))
    text(p, 'yellow', 'KAARTJES', V(x + 0.201, y, GZ + GAP + 0.74), X, 0.055, 0.006, 0.001, 1.15)

    def ticket(p, k):       # she knits while the queue waits
        deco(p, 'c_pink', Shape().tube(*K.flowing([V(0, -0.15, 0.42) * k, V(0.03, -0.2, 0.3) * k, V(-0.02, -0.21, 0.12) * k, V(0.05, -0.28, 0.03) * k], [0.035 * k, 0.04 * k, 0.04 * k, 0.045 * k], 4), seg=6))
        deco(p, 'c_cream', Shape().cyl(V(0, 0, 0.7) * k, 0.13 * k, 0.014 * k, seg=18).cyl(V(0, 0, 0.73) * k, 0.08 * k, 0.06 * k, seg=18))
    folk('in_the_queue', 'c_teal', 'denim', -3.38, 2.0, -80, 0.62, 'hair_c', 'bun', ((-0.08, -0.15, 0.44), (0.08, -0.15, 0.44)), ticket, g(-3.38, 2.0), GZ, 0.3)


    # upstairs: the first-class restaurant, and the desk from which the trains are run
    z = F1
    p, d = stand('table', 'paint', -3.72, -0.75, (0.3, 0.3), 0.36, lambda q: q.cyl(V(0, 0, 0.33), 0.3, 0.05, seg=28, bev=0.012).cyl(V(0, 0, 0.2), 0.27, 0.24, seg=20, r2=0.29).cyl(V(0, 0, 0.1), 0.04, 0.2, seg=10), FA[0], z, at=(0.0, 0.0, 0.36))
    d('red', lambda q: q.cyl(V(-0.12, -0.13, 0.372), 0.075, 0.02, seg=16).tube([V(0.17, 0.12, 0.36), V(0.17, 0.12, 0.43)], [0.022, 0.03], seg=8))
    d('brass', lambda q: q.cyl(V(-0.17, 0.12, 0.4), 0.012, 0.1, seg=8).cyl(V(-0.17, 0.12, 0.36), 0.035, 0.015, seg=12))
    d('lamp', lambda q: q.blob(V(-0.17, 0.12, 0.465), (0.011, 0.011, 0.022), seg=7, rings=5))
    for y, turn, who in ((-1.32, 180, 0), (-0.18, 0, 1)):
        p, d = stand('chair', 'seat', -3.72, y, (0.18, 0.19), 0.56, lambda q: q.box(V(-0.15, -0.16, 0.17), V(0.15, 0.15, 0.22), 0.015).box(V(-0.15, 0.12, 0.2), V(0.15, 0.17, 0.56), 0.015) and [q.box(V(a - 0.015, b - 0.015, 0), V(a + 0.015, b + 0.015, 0.18), 0) for a in (-0.13, 0.13) for b in (-0.13, 0.13)], FA[0], z, turn=turn, at=(0, 0.05, 0.56), mc=0.15 + 0.15 * who)
        K.human(B, p, at_(V(-3.72, y, z + GAP + 0.22), turn, 0.74), ('c_plum', 'navy')[who], trousers=('c_plum', 'navy')[who], hair=('hair', 'hair_c')[who], style=('bun', 'short')[who], skin=('skin_b', 'skin')[who], arms=((-0.15, -0.24, 0.18), (0.15, -0.24, 0.18)))

    def tray(p, k):
        deco(p, 'metal', Shape().cyl(V(0.2, -0.1, 0.66) * k, 0.12 * k, 0.012 * k, seg=20).blob(V(0.2, -0.1, 0.67) * k, (0.085 * k, 0.085 * k, 0.07 * k), seg=14, rings=8))
        K.apron(B, p, 'paint', k)
    folk('waiter', 'black', 'black', -4.14, 0.35, 30, 0.62, 'hair', 'short', ((-0.16, -0.08, 0.38), (0.2, -0.1, 0.62)), tray, FA[0], z, mc=0.25)
    x, y = -4.03, 2.25
    p, d = stand('control_desk', 'dark', x, y, (0.2, 0.72), 0.72, lambda q: q.box(V(-0.18, -0.7, 0), V(0.2, 0.7, 0.26), 0.012).box(V(-0.2, -0.72, 0.24), V(-0.1, 0.72, 0.72), 0.012), FA[1], z, at=(-0.13, 0.0, 0.72))
    text(p, 'yellow', 'TREINEN', V(x - 0.201, y, z + GAP + 0.46), -X, 0.14, 0.008, 0.002, 1.2)
    d('screen', lambda q: [q.box(V(-0.101, -0.62, zz), V(-0.094, 0.62, zz + 0.012), 0) for zz in (0.4, 0.52)] and [K.bar(q, V(-0.097, a, 0.406), V(-0.097, a + 0.14, 0.526), 0.007, 0.012, side=X) for a in (-0.4, 0.1)])
    d('red_l', lambda q: [q.box(V(-0.1, a, zz - 0.012), V(-0.088, a + 0.16, zz + 0.024), 0) for a, zz in ((-0.58, 0.52), (0.36, 0.4))])
    d('green_l', lambda q: [q.box(V(-0.1, a, zz - 0.012), V(-0.088, a + 0.12, zz + 0.024), 0) for a, zz in ((0.2, 0.52), (-0.2, 0.4))])
    d('yellow', lambda q: q.lathe([(0.03, 0.26), (0.045, 0.34), (0.043, 0.345)], V(0.08, 0.42, 0), seg=12))
    K.thing(B, 'office_chair', 'seat', V(-3.58, 2.25, z + GAP), (0.18, 0.18), 0.62, lambda q: q.box(V(-0.15, -0.15, 0.2), V(0.15, 0.13, 0.25), 0.02).box(V(-0.14, 0.11, 0.24), V(0.14, 0.16, 0.56), 0.02).cyl(V(0, 0, 0.11), 0.025, 0.2, seg=8) and K.spokes(q, V(0, 0, 0.03), Z, 0.15, 4, 0.03, 0.03), FA[1], -90, gap=GAP, at=(0, 0.04, 0.62))
    ch = [o for o in bpy.context.scene.objects if o.name == 'office_chair'][0]
    h = K.human(B, ch, at_(V(-3.58, 2.25, z + GAP + 0.25), -90, 0.78), 'c_blue', trousers='navy', hair='hair_b', style='long', arms=((-0.16, -0.24, 0.12), (0.1, -0.12, 0.33)))
    put(ch, 'black', h, lambda q: K.torus(q, V(0, 0, 0.42), 0.09, 0.011, axis=Y, seg=14, ring=5, a0=0, a1=180).cyl(V(-0.086, 0, 0.4), 0.03, 0.03, axis=X, seg=10).cyl(V(0.086, 0, 0.4), 0.03, 0.03, axis=X, seg=10))

    # in the attic: the same station again, and the man who built it
    x, y, z = XM, -0.62, F2
    p, d = stand('model_railway', 'wood', x, y, (0.46, 0.72), 0.31, lambda q: q.box(V(-0.46, -0.72, 0.25), V(0.46, 0.72, 0.31), 0.01) and [q.box(V(a - 0.03, b - 0.03, 0), V(a + 0.03, b + 0.03, 0.26), 0) for a in (-0.4, 0.4) for b in (-0.64, 0.64)], FB[0], z, at=(0.04, 0.3, 0.315))
    d('grass', lambda q: q.box(V(-0.43, -0.69, 0.306), V(0.43, 0.69, 0.316), 0))

    def oval(q, r, h0, h1, wd):
        pts = [V(r * math.cos(a), r * math.sin(a) + math.copysign(0.32, math.sin(a) + 1e-9), 0) for a in [2 * math.pi * k / 20 for k in range(20)]]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            K.bar(q, a + Z * h0, b + Z * h0, wd, h1, side=Z.cross(b - a))
    d('ballast', lambda q: oval(q, 0.27, 0.32, 0.012, 0.075))
    d('rail', lambda q: [oval(q, r, 0.33, 0.004, 0.008) for r in (0.25, 0.29)])
    d('train', lambda q: [q.box(V(0.24, a, 0.335), V(0.3, a + 0.17, 0.41), 0.012) for a in (-0.28, -0.1, 0.08)])
    d('train_b', lambda q: q.box(V(0.24, 0.255, 0.335), V(0.3, 0.33, 0.395), 0.02))
    d('brick', lambda q: q.box(V(-0.12, -0.2, 0.31), V(-0.02, 0.12, 0.4), 0).box(V(-0.12, -0.28, 0.31), V(-0.03, -0.19, 0.5), 0))
    d('slate', lambda q: q.prism([V(-0.13, -0.2, 0.4), V(-0.01, -0.2, 0.4), V(-0.07, -0.2, 0.46)], V(0, 0.33, 0)).cyl(V(-0.075, -0.235, 0.54), 0.06, 0.09, r2=0.004, seg=4))
    d('iron', lambda q: [K.torus(q, V(0.09, a, 0.33), 0.075, 0.007, axis=Y, seg=10, ring=4, a0=0, a1=180) for a in (-0.14, -0.06, 0.02, 0.1)])
    d('leaf', lambda q: [q.blob(V(a, b, 0.36), (0.035, 0.035, 0.055), seg=7, rings=5) for a, b in ((-0.13, 0.2), (0.12, -0.42), (-0.36, 0.58), (-0.37, -0.6), (0.36, 0.62), (-0.05, -0.45))])

    def builder(p, k):
        cap('red', 'brass')(p, k)
        deco(p, 'hair_c', Shape().blob(V(0, -0.082, 0.59) * k, (0.045 * k, 0.018 * k, 0.014 * k), seg=8, rings=5))
        deco(p, 'c_red', Shape().box(V(0.09, -0.21, 0.42) * k, V(0.17, -0.15, 0.47) * k, 0.006))
    folk('model_builder', 'c_green', 'leather', XM, 0.42, 0, 0.58, 'hair_c', 'short', ((-0.11, -0.17, 0.44), (0.13, -0.17, 0.44)), builder, FB[0], z)
    p, d = stand('lost_umbrellas', 'leather', XM, 1.75, (0.42, 0.3), 0.3, lambda q: q.box(V(-0.42, -0.3, 0), V(0.42, 0.3, 0.3), 0.02), FB[1], z, at=(-0.1, -0.08, 0.3), mc=0.3)
    d('brass', lambda q: [q.box(V(a - 0.04, -0.31, 0.16), V(a + 0.04, -0.298, 0.24), 0) for a in (-0.25, 0.25)])
    for k, m in enumerate(('c_blue', 'c_red', 'black', 'c_green', 'yellow')):
        d(m, lambda q: q.cyl(V(0.2 + 0.035 * k, 0.16 - 0.08 * k, 0.4), 0.035, 0.36, axis=V(0.25 - 0.12 * k, 0.15 * (k % 2), 1), r2=0.012, seg=9))  # noqa: B023
    text(p, 'paint', 'PARAPLUS', V(XM, 1.75 - 0.301, z + GAP + 0.09), -Y, 0.075, 0.006, 0.002)

    def owl(q):
        q.blob(V(0, 0, 0.2), (0.12, 0.105, 0.18), seg=16, rings=10).blob(V(0, -0.02, 0.36), (0.105, 0.095, 0.085), seg=16, rings=9)
        for s in (-1, 1):
            q.cyl(V(s * 0.065, -0.02, 0.44), 0.03, 0.07, r2=0.004, seg=7)
        q.box(V(-0.12, -0.12, 0), V(0.12, 0.12, 0.05), 0.01)
    p, d = stand('owl', 'leather', XM, 2.75, (0.17, 0.17), 0.45, owl, FB[1], z, turn=-25, mc=0.45)
    d('c_cream', lambda q: [q.cyl(V(s * 0.045, -0.108, 0.37), 0.043, 0.014, axis=Y, seg=16) for s in (-1, 1)] and q.blob(V(0, -0.065, 0.2), (0.08, 0.05, 0.13), seg=12, rings=8))
    d('black', lambda q: [q.cyl(V(s * 0.045, -0.118, 0.37), 0.022, 0.012, axis=Y, seg=12) for s in (-1, 1)])
    d('beak', lambda q: q.cyl(V(0, -0.125, 0.335), 0.014, 0.05, axis=V(0, -0.4, -1), r2=0.002, seg=6))


# ===================================================================== the clock tower =====================================================================
def clock_tower():
    cx, cy, h = (TX0 + TX1) / 2, -2.66, 0.8
    c = lambda x, y, z: V(cx + x, cy + y, z)  # noqa: E731
    zs = (GZ + GAP, 3.3, 4.86)
    for i in range(2):
        z0, z1 = zs[i] + (GAP if i else 0), zs[i + 1]
        r = h if i == 0 else h - 0.03
        s = part('tower_shaft', 'brick', bx(cx - r, cx + r, cy - r, cy + r, z0, z1), bev=0.012, seg=1)
        st, gl, fr = Shape(), Shape(), Shape()
        for z in ([z0 + 0.12, z0 + 0.5, z0 + 0.88, z0 + 1.26] if i == 0 else [z0 + 0.26, z0 + 0.64, z0 + 1.02, z0 + 1.4]):
            for n in (-Y, -X, X):
                o = facing(c(0, 0, z) + n * r, n)
                st.box(V(-r - 0.01, -0.03, -0.01), V(r + 0.01, 0.03, 0.012), 0, o)
        for sx, sy in ((-1, -1), (1, -1), (-1, 1)):      # stone corners
            for k in range(int((z1 - z0) / 0.24)):
                w = 0.13 if k % 2 else 0.2
                a, b = cx + sx * (r + 0.014), cy + sy * (r + 0.014)
                zz = z0 + 0.03 + k * 0.24
                sb(st, *sorted((a, a - sx * w)), *sorted((b, b - sy * (0.33 - w))), zz, zz + 0.21, 0)
        for n in (-Y, -X):      # tall windows
            for u in ((0,) if i == 0 else (-0.2, 0.2)):
                hw = 0.2 if i == 0 else 0.11
                o = facing(c(0, 0, 0) + n * r + Z.cross(n) * u, n)
                a0, a1 = (z0 + 0.52, z0 + 1.02) if i == 0 else (z0 + 0.5, z0 + 1.02)
                if i == 0 and n == -Y:
                    a0 = z0 + 0.0
                P = [V(hw, a0, 0), V(hw, a1, 0)] + [V(hw * math.cos(math.pi * k / 10), a1 + hw * math.sin(math.pi * k / 10), 0) for k in range(1, 10)] + [V(-hw, a1, 0), V(-hw, a0, 0)]
                m = V(0, 0.5 * (a0 + a1), 0)
                for sh, k, d in ((st, 1.22, 0.016), (gl, 1.0, 0.024)):
                    sh.prism([o @ V(p.x * k, p.y + (0.05 if k > 1 and p.y > m.y else -0.04 if k > 1 and i + (n != -Y) else 0), -0.006) for p in P], n * (d + 0.006))
                fr.box(V(-0.012, a0, 0.02), V(0.012, a1 + hw * 0.95, 0.032), 0, o).box(V(-hw, a1 - 0.012, 0.02), V(hw, a1 + 0.012, 0.032), 0, o).box(V(-hw, (a0 + a1) / 2 - 0.01, 0.02), V(hw, (a0 + a1) / 2 + 0.01, 0.032), 0, o)
        deco(s, 'stone', st)
        deco(s, 'glass_d', gl)
        deco(s, 'iron_b', fr)
        if i == 0:
            anchor(deck_at(cx, cy), V(cx, cy, GZ), Z)
            anchor(deck_at(cx + 0.3, cy - 0.3), V(cx + 0.3, cy - 0.3, GZ), Z, 0.5)
            text(s, 'iron_b', 'ANNO 1889', c(0, -r - 0.018, z0 + 1.42), -Y, 0.12, 0.01, 0.003)
        for n, u, mc in ((-Y, -0.5, 0), (-X, 0.5, 0.0), (-Y, 0.5, 0.35)):
            scr(s, c(0, 0, z0 + (0.7 if i == 0 else 0.83)) + n * r + Z.cross(n) * u, n, not mc and n == -Y, mc)
        anchor(s, c(-0.3 if i == 0 else 0.0, 0.0, z1), Z, 0.0 if i == 0 else 2.0)
    # the clock room: four walls, four faces, and who is behind them
    z0, z1, t = 4.86 + GAP, 5.9, 0.13
    r = h + 0.02
    walls = {}
    for n in (-Y, Y, -X, X):
        wd = r if abs(n.y) > 0.5 else r - t - G
        o = facing(c(0, 0, 0) + n * r, n)
        f = Fine()
        f.box(V(-wd, z0, -t), V(wd, z1, 0), 0, o, step=0.4)
        p = walls[tuple(n)] = part('clock_wall', 'brick', f, bev=0.01, seg=1)
        st = Shape()
        K.hoop(st, [(0.4, -0.01), (0.49, -0.01), (0.49, 0.03), (0.4, 0.03)], c(0, 0, 5.4) + n * r, axis=n, seg=28)
        for z in (z0 + 0.05, z1 - 0.05):
            st.box(V(-wd, z - 0.04, -0.01), V(wd, z + 0.04, 0.03), 0.006, o)
        deco(p, 'stone', st)
        dial(p, c(0, 0, 5.4) + n * (r - 0.005), n, 0.41, 0.03)
        scr(p, o @ V(-0.62 if n.y > 0.5 else -0.55, z0 + (0.36 if n.y > 0.5 else 0.2), 0), n, n.y < -0.5, 0.0 if n.y < -0.5 else 0.3)
        anchor(p, o @ V(0.3, z1, -t / 2), Z)
    s = [q for q in bpy.context.scene.objects if q.name == 'tower_shaft2'][0]
    p, d = K.thing(B, 'clockwork', 'brass', c(-0.3, 0.05, z0), (0.26, 0.46), 0.8, lambda q: K.gear(q, V(-0.0, 0.05, 0.42), X, 0.31, 20, 0.06, 0.05) or q, s, gap=GAP, at=(0, 0, 0.8))
    d('steel', lambda q: [q.box(V(-0.2, a - 0.03, 0), V(0.2, a + 0.03, 0.1), 0.01).box(V(-0.12, a - 0.025, 0.05), V(-0.07, a + 0.025, 0.8), 0).box(V(0.07, a - 0.025, 0.05), V(0.12, a + 0.025, 0.8), 0) for a in (-0.4, 0.42)] and q.box(V(-0.12, -0.42, 0.74), V(0.12, 0.44, 0.8), 0.01).cyl(V(0, 0.05, 0.42), 0.03, 0.3, axis=X, seg=10))
    d('copper', lambda q: K.gear(q, V(0.09, -0.22, 0.24), X, 0.15, 12, 0.05, 0.04) or q)
    d('red', lambda q: K.gear(q, V(-0.09, -0.24, 0.6), X, 0.11, 10, 0.05, 0.035) or q)

    def rope(p, k):         # the stationmaster, who keeps every train on time by holding on to the time
        cap('train_b', 'brass')(p, k)
        deco(p, 'brass', Shape().blob(V(0, -0.105, 0.42) * k, (0.012 * k,) * 3, seg=6, rings=4).blob(V(0, -0.11, 0.34) * k, (0.012 * k,) * 3, seg=6, rings=4))
        deco(p, 'c_cream', Shape().tube([V(-0.04, -0.5, 0.52) * k, V(0, -0.2, 0.5) * k, V(0.03, -0.16, 0.47) * k, V(0.09, -0.12, 0.25) * k, V(0.12, -0.08, 0.02) * k], [0.013 * k] * 5, seg=6))
        deco(p, 'hair_c', Shape().blob(V(0, -0.082, 0.59) * k, (0.05 * k, 0.018 * k, 0.014 * k), seg=8, rings=5))
    folk('stationmaster', 'navy', 'navy', cx + 0.4, cy - 0.05, -86, 0.66, 'hair_c', 'short', ((-0.04, -0.2, 0.5), (0.05, -0.17, 0.47)), rope, s, 4.86)
    # the cornice, the bell and the spire
    z = z1 + GAP
    q = bx(cx - r - 0.1, cx + r + 0.1, cy - r - 0.1, cy + r + 0.1, z, z + 0.16)
    co = part('cornice', 'stone', q, bev=0.02)
    dn = Shape()
    for n in (-Y, Y, -X, X):
        o = facing(c(0, 0, z) + n * (r + 0.1), n)
        for k in range(9):
            dn.box(V(-0.84 + k * 0.21 - 0.045, -0.06, -0.09), V(-0.84 + k * 0.21 + 0.045, 0.02, -0.012), 0, o)
    deco(co, 'stone', dn)
    scr(co, c(-0.3, -r - 0.1, z + 0.08), -Y, True)
    scr(co, c(-r - 0.1, 0.3, z + 0.08), -X, False, 0.35)
    zb = z + 0.16 + GAP
    f = Fine()
    b = 0.66
    f.box(V(cx - b, cy - b, zb), V(cx + b, cy + b, zb + 0.16), 0, step=0.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = c(sx * (b - 0.17), sy * (b - 0.17), 0)
            f.px.box(V(a.x - 0.13, a.y - 0.13, zb + 0.14), V(a.x + 0.13, a.y + 0.13, zb + 0.72), 0)
            f.look(lambda q: q.cyl(V(a.x, a.y, zb + 0.44), 0.075, 0.56, seg=16).box(V(a.x - 0.11, a.y - 0.11, zb + 0.14), V(a.x + 0.11, a.y + 0.11, zb + 0.22), 0.01).box(V(a.x - 0.13, a.y - 0.13, zb + 0.62), V(a.x + 0.13, a.y + 0.13, zb + 0.72), 0.01))  # noqa: B023
    bf = part('belfry', 'stone', f, bev=0.0)
    anchor(co, c(0.35, 0.35, z + 0.16), Z)
    rl = Shape()
    for n in (-Y, Y, -X, X):
        o = facing(c(0, 0, zb + 0.16) + n * (b - 0.17), n)
        rl.box(V(-0.36, 0.13, -0.012), V(0.36, 0.16, 0.012), 0, o)
        for k in range(5):
            rl.box(V(-0.26 + k * 0.13 - 0.008, -0.01, -0.008), V(-0.26 + k * 0.13 + 0.008, 0.14, 0.008), 0, o)
    deco(bf, 'iron_b', rl)
    p, d = K.thing(B, 'bell', 'brass', c(0, 0, zb + 0.16 + GAP), (0.19, 0.19), 0.37, lambda q: K.turned(q, [(0.19, 0.05), (0.185, 0.08), (0.14, 0.17), (0.115, 0.28), (0.085, 0.34), (0.03, 0.37)], V(0, 0, 0), seg=26), bf, gap=GAP)
    d('dark', lambda q: q.blob(V(0, 0, 0.05), (0.035, 0.035, 0.04), seg=9, rings=6).cyl(V(0, 0, 0.45), 0.02, 0.2, seg=8))
    zp = zb + 0.72
    for sx, sy, mc in ((-1, -1, 0), (1, 1, 0.3)):
        anchor(bf, c(sx * (b - 0.17), sy * (b - 0.17), zp), Z, mc)
    zp += GAP
    f = Fine()
    b = 0.78
    f.box(V(cx - b, cy - b, zp), V(cx + b, cy + b, zp + 0.16), 0, step=0.5)
    sq = lambda k, zz: [c(a * k, b_ * k, zz) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E731
    prof = [(0.74, zp + 0.13), (0.6, zp + 0.24), (0.44, zp + 0.42), (0.24, zp + 0.8), (0.05, zp + 1.2)]
    rings = [sq(k, zz) for k, zz in prof]
    K.loft(f.px, rings, smooth=False)
    f.look(lambda q: K.loft(q, rings, smooth=False))
    sp = part('spire', 'copper', f, bev=0.0)
    for n, mc in ((-Y, 0), (-X, 0.35)):
        scr(sp, c(0, 0, zp + 0.08) + n * b, n, not mc, mc)
    rb, vn = Shape(), Shape()
    for sx in (-1, 1):
        for sy in (-1, 1):
            for (k0, za), (k1, zc) in zip(prof, prof[1:]):
                K.bar(rb, c(sx * k0, sy * k0, za), c(sx * k1, sy * k1, zc), 0.03)
    for n in (-Y, Y, -X, X):
        for e in (-0.33, 0.33):
            for (k0, za), (k1, zc) in zip(prof[:4], prof[1:]):
                K.bar(rb, c(0, 0, za) + n * k0 + Z.cross(n) * k0 * e, c(0, 0, zc) + n * k1 + Z.cross(n) * k1 * e, 0.012, side=Z.cross(n))
    deco(sp, 'copper', rb)
    # the weather vane: a kingfisher with a fish
    zt = zp + 1.2
    vn.cyl(c(0, 0, zt + 0.12), 0.012, 0.36, seg=8).blob(c(0, 0, zt + 0.02), (0.05, 0.05, 0.05), seg=10, rings=7)
    deco(sp, 'brass', vn)
    o = c(0, 0, zt + 0.36)
    deco(sp, 'train', Shape().blob(o, (0.13, 0.045, 0.06), seg=12, rings=8).blob(o + V(0.13, 0, 0.055), (0.065, 0.045, 0.055), seg=12, rings=8).prism([o + V(-0.1, -0.01, 0.02), o + V(-0.24, -0.01, -0.03), o + V(-0.1, -0.01, -0.03)], Y * 0.02))
    deco(sp, 'train_b', Shape().blob(o + V(0.03, 0, -0.028), (0.105, 0.046, 0.042), seg=12, rings=7))
    deco(sp, 'black', Shape().cyl(o + V(0.26, 0, 0.05), 0.02, 0.17, axis=X, r2=0.003, seg=8))


# ===================================================================== the signal box and the garden =====================================================================
def signal_box():
    x0, x1, y0, y1 = 3.12, 4.5, 2.6, 3.46
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    zf = 3.0
    b = part('signal_box_base', 'brick', bx(x0 + 0.05, x1 - 0.05, y0 + 0.04, y1 - 0.04, GG + GAP, zf), bev=0.015, seg=1)
    anchor(host_at(PLAT, xm, ym), V(xm, ym, GG), Z)
    scr(b, V(xm - 0.35, y1 - 0.04, 2.4), Y, True)
    scr(b, V(x1 - 0.05, ym, 2.5), X, False, 0.3)
    st = Shape()
    for z in (2.0, 2.4, 2.8):
        sb(st, x0 + 0.038, x1 - 0.038, y0 + 0.028, y1 - 0.028, z - 0.025, z + 0.025)
    deco(b, 'stone', st)
    dr = Shape()
    sb(dr, xm + 0.12, xm + 0.42, y0 + 0.02, y0 + 0.05, GG + 0.01, GG + 0.62, 0.004)
    sb(dr, xm + 0.12, xm + 0.42, y1 - 0.05, y1 - 0.02, 2.05, 2.5, 0.004)
    deco(b, 'door', dr)
    f = part('signal_box_floor', 'floor', bx(x0 - 0.06, x1 + 0.06, y0 - 0.04, y1 + 0.04, zf + GAP, zf + 0.16), bev=0.012, seg=1)
    anchor(b, V(xm, ym, zf), Z)
    zz = zf + 0.16
    p, d = stand('levers', 'steel', xm + 0.08, y0 + 0.24, (0.44, 0.17), 0.36, lambda q: q.box(V(-0.44, -0.13, 0), V(0.44, 0.13, 0.12), 0.012), f, zz, at=(0.3, 0.0, 0.36), mc=0.2)
    for k, m in enumerate(('red', 'c_blue', 'yellow', 'red', 'black', 'c_blue', 'red')):
        d(m, lambda q: K.bar(q, V(-0.36 + k * 0.12, 0, 0.08), V(-0.36 + k * 0.12, 0.09 * (1 if k in (1, 4) else -1), 0.36), 0.022))  # noqa: B023
    d('metal', lambda q: [q.blob(V(-0.36 + k * 0.12, 0.092 * (1 if k in (1, 4) else -1), 0.375), (0.018, 0.018, 0.025), seg=7, rings=5) for k in range(7)])

    def mug(p, k):
        deco(p, 'c_red', Shape().cyl(V(0.17, -0.17, 0.5) * k, 0.03 * k, 0.06 * k, seg=10))
        deco(p, 'hair_c', Shape().blob(V(0, -0.065, 0.56) * k, (0.06 * k, 0.035 * k, 0.05 * k), seg=10, rings=6))
        cap('navy')(p, k)
    folk('signalman', 'c_blue', 'navy', xm - 0.3, y1 - 0.24, 8, 0.58, 'hair_c', 'short', ((-0.2, -0.15, 0.4), (0.16, -0.16, 0.45)), mug, f, zz)
    # a room of windows, all round
    z0, z1, t = zz + GAP, zz + 0.78, 0.07
    g = Fine()
    for a, b_, c, d_ in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0 + 0.002, x0 + t, y0 + 0.02, y1 - 0.02), (x1 - t, x1 - 0.002, y0 + 0.02, y1 - 0.02)):
        g.px.box(V(a, c, z0), V(b_, d_, z1), 0)

    def frames(q):
        for za, zb in ((z0, z0 + 0.2), (z1 - 0.07, z1)):
            for a, b_, c, d_ in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0, y1), (x1 - t, x1, y0, y1)):
                q.box(V(a, c, za), V(b_, d_, zb), 0)
        for k in range(6):
            x = x0 + 0.02 + (x1 - x0 - 0.04) * k / 5
            for y in (y0 + t / 2, y1 - t / 2):
                q.box(V(x - 0.02, y - 0.03, z0), V(x + 0.02, y + 0.03, z1), 0)
        for k in range(4):
            y = y0 + 0.02 + (y1 - y0 - 0.04) * k / 3
            for x in (x0 + t / 2, x1 - t / 2):
                q.box(V(x - 0.03, y - 0.02, z0), V(x + 0.03, y + 0.02, z1), 0)
    g.look(frames)
    r = part('signal_box_room', 'iron', g)
    q = Shape()
    for a, b_, c, d_ in ((x0 + 0.05, x1 - 0.05, y0 + 0.03, y0 + 0.04), (x0 + 0.05, x1 - 0.05, y1 - 0.04, y1 - 0.03), (x0 + 0.03, x0 + 0.04, y0 + 0.05, y1 - 0.05), (x1 - 0.04, x1 - 0.03, y0 + 0.05, y1 - 0.05)):
        sb(q, a, b_, c, d_, z0 + 0.18, z1 - 0.05)
    deco(r, 'glass', q)
    q = Shape()
    for y in (y0 - 0.006, y1 + 0.006):
        sb(q, x0 + 0.03, x1 - 0.03, y - 0.004, y + 0.004, z0 + 0.03, z0 + 0.17)
    sb(q, x1 + 0.002, x1 + 0.01, y0 + 0.04, y1 - 0.04, z0 + 0.03, z0 + 0.17)
    decal(deco(r, 'iron_b', q))
    text(r, 'paint', 'SEINHUIS 7', V(xm, y0 - 0.01, z0 + 0.1), -Y, 0.095, 0.008, 0.002, 1.1)
    text(r, 'paint', '7', V(x1 + 0.01, ym, z0 + 0.1), X, 0.1, 0.008, 0.002, 1.1)
    for a, mc in ((xm - 0.5, 0.0), (xm + 0.5, 0.4)):
        anchor(r, V(a, y1 - t / 2, z1), Z, mc)
    z = z1 + GAP
    h = Fine()
    e = 0.16
    h.box(V(x0 - e, y0 - e + 0.02, z), V(x1 + e, y1 + 0.13, z + 0.15), 0, step=0.5)
    top = [V(x0 + 0.42, ym, z + 0.45), V(x1 - 0.42, ym, z + 0.45)]
    lo = [V(x0 - e + 0.02, y0 - e + 0.04, z + 0.14), V(x1 + e - 0.02, y0 - e + 0.04, z + 0.14), V(x1 + e - 0.02, y1 + 0.11, z + 0.14), V(x0 - e + 0.02, y1 + 0.11, z + 0.14)]

    def hip(q):
        vs = [q.bm.verts.new(p) for p in lo + top]
        for fc in ((3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)):
            q.bm.faces.new([vs[k] for k in fc])
    hip(h.px)
    h.look(hip)
    rf = part('signal_box_roof', 'slate', h, bev=0.0)
    q = [Shape(), Shape()]
    for a, b_, c, d_ in ((0, 1, 5, 4), (2, 3, 4, 5)):       # slates on its two long sides
        A, B_, C, D = (lo + top)[a], (lo + top)[b_], (lo + top)[c], (lo + top)[d_]
        m0, m1 = (A + B_) / 2, (C + D) / 2
        ex, n = (B_ - A).normalized(), (B_ - A).cross(D - A).normalized()
        L0, L1 = (B_ - A).length / 2, (C - D).length / 2
        K.slates(q, lambda u, v: (m0.lerp(m1, v) + ex * u, n), lambda v: L0 + (L1 - L0) * v - 0.03, 0.03, 0.97, 0.17, 0.2, 0.012, 0.012, (0.72, 0.28), RND)  # noqa: B023
    deco(rf, 'slate', q[0])
    deco(rf, 'slate_b', q[1])
    rd = Shape()
    rd.tube([top[0] + Z * 0.01, top[1] + Z * 0.01], [0.03, 0.03], seg=8)
    for k in (0, 1):
        rd.cyl(top[k] + Z * 0.07, 0.022, 0.14, r2=0.006, seg=8)
        for j in ((0, 3) if k == 0 else (1, 2)):
            rd.tube([lo[j] + Z * 0.01, top[k] + Z * 0.01], [0.022, 0.022], seg=6)
    deco(rf, 'copper', rd)
    scr(rf, V(xm, y1 + 0.13, z + 0.075), Y, False, 0.2)
    scr(rf, V(x1 + e, ym, z + 0.075), X, True)


def garden():
    # the stationmaster's own patch: cabbages and sunflowers, and his wife, who does the work
    p, d = stand('vegetable_bed', 'wood', -0.95, 3.23, (0.75, 0.34), 0.25, lambda q: q.box(V(-0.75, -0.34, 0), V(0.75, -0.28, 0.25), 0.01).box(V(-0.75, 0.28, 0), V(0.75, 0.34, 0.25), 0.01).box(V(-0.75, -0.34, 0), V(-0.69, 0.34, 0.25), 0.01).box(V(0.69, -0.34, 0), V(0.75, 0.34, 0.25), 0.01), z=GG, at=(0.22, 0.34, 0.195), n=Y)
    d('soil', lambda q: q.box(V(-0.7, -0.29, 0.02), V(0.7, 0.29, 0.21), 0))

    def cabbage(q, x, y):
        q.blob(V(x, y, 0.26), (0.065, 0.065, 0.06), seg=9, rings=6)
        for k in range(6):
            a = k * 1.05
            leaf(q, V(x + 0.075 * math.cos(a), y + 0.075 * math.sin(a), 0.245), V(0.06 * math.cos(a), 0.06 * math.sin(a), 0.035), 0.05)
    d('leaf', lambda q: [cabbage(q, -0.52 + k * 0.26, -0.13) for k in range(5)] and [q.tube([V(-0.45 + k * 0.3, 0.14, 0.12), V(-0.45 + k * 0.3, 0.13, 0.55 + 0.08 * (k % 2))], [0.014, 0.011], seg=6) and leaf(q, V(-0.39 + k * 0.3, 0.13, 0.34), V(0.06, 0, 0.02), 0.035) for k in range(4)])
    d('yellow', lambda q: [leaf(q, V(-0.45 + k * 0.3 + 0.075 * math.cos(a), 0.105, 0.56 + 0.08 * (k % 2) + 0.075 * math.sin(a)), V(0.04 * math.cos(a), -0.01, 0.04 * math.sin(a)), 0.022) for k in range(4) for a in [j * 0.63 for j in range(10)]])
    d('leather', lambda q: [q.cyl(V(-0.45 + k * 0.3, 0.1, 0.56 + 0.08 * (k % 2)), 0.05, 0.03, axis=Y, seg=12) for k in range(4)])

    def can(p, k):
        deco(p, 'c_green', Shape().cyl(V(0.2, -0.17, 0.33) * k, 0.055 * k, 0.12 * k, seg=14).tube([V(0.2, -0.21, 0.3) * k, V(0.2, -0.34, 0.4) * k], [0.014 * k, 0.012 * k], seg=6).cyl(V(0.2, -0.35, 0.405) * k, 0.028 * k, 0.02 * k, axis=V(0, -1, 0.6), seg=10))
        deco(p, 'c_cream', Shape().cyl(V(0, 0, 0.7) * k, 0.15 * k, 0.014 * k, seg=20).cyl(V(0, 0, 0.73) * k, 0.082 * k, 0.06 * k, seg=18))
        K.apron(B, p, 'c_pink', k)
    folk('gardener', 'c_green', 'denim', 0.12, 3.05, -72, 0.64, 'hair_c', 'bun', ((-0.17, -0.06, 0.4), (0.2, -0.15, 0.42)), can, z=GG, mc=0.15)
    p, d = stand('chicken_coop', 'wood', 1.65, 3.08, (0.38, 0.28), 0.6, lambda q: q.box(V(-0.36, -0.26, 0.12), V(0.36, 0.26, 0.42), 0.01) and [q.box(V(a - 0.025, b - 0.025, 0), V(a + 0.025, b + 0.025, 0.14), 0) for a in (-0.32, 0.32) for b in (-0.22, 0.22)] and q.box(V(-0.17, -0.17, 0.02), V(0.17, 0.17, 0.2), 0), z=GG, at=(0.12, 0.28, 0.33), n=Y, mc=0.2)
    d('red', lambda q: [q.prism([V(-0.42, s * 0.33, 0.38), V(-0.42, 0, 0.6), V(-0.42, 0, 0.56), V(-0.42, s * 0.33, 0.34)], X * 0.84) for s in (-1, 1)])
    d('dark', lambda q: q.cyl(V(-0.12, 0.262, 0.26), 0.075, 0.012, axis=Y, seg=16).box(V(0.32, -0.12, 0.17), V(0.366, 0.12, 0.36), 0))
    d('paint', lambda q: K.blend(q, [(V(0.4, 0.0, 0.26), (0.06, 0.05, 0.055)), (V(0.46, 0.0, 0.33), (0.03, 0.03, 0.035))], 0.025))
    d('red', lambda q: q.blob(V(0.46, 0, 0.375), (0.02, 0.008, 0.016), seg=7, rings=5))
    d('beak', lambda q: q.cyl(V(0.5, 0, 0.33), 0.01, 0.03, axis=X, r2=0.002, seg=6))


# ===================================================================== on the platforms =====================================================================
def bench(x, y, turn, mc=0.0, w=0.5):
    def look(q):
        for k in range(3):
            q.box(V(-w, -0.14 + k * 0.09, 0.18), V(w, -0.07 + k * 0.09, 0.205), 0.006)
        for k in range(3):
            q.box(V(-w, 0.135, 0.25 + k * 0.075), V(w, 0.16, 0.31 + k * 0.075), 0.006)
    p, d = stand('bench', 'wood', x, y, (w, 0.18), 0.34, look, turn=turn, mc=mc, at=(0, -0.02, 0.34))
    d('iron_b', lambda q: [q.box(V(a - 0.02, -0.13, 0), V(a + 0.02, 0.16, 0.185), 0.005).box(V(a - 0.02, 0.12, 0.16), V(a + 0.02, 0.15, 0.46), 0.005) for a in (-w + 0.08, w - 0.08)])
    return p, d, at_(V(x, y, PZ + GAP + 0.205), turn)


def on_the_platforms():
    # platform 6, the front: people waiting
    y = -3.12

    def paper(p, k):
        deco(p, 'paint', Shape().box(V(-0.19, -0.25, 0.4) * k, V(0.0, -0.235, 0.64) * k, 0).box(V(0.0, -0.25, 0.4) * k, V(0.19, -0.235, 0.64) * k, 0))
        deco(p, 'dark', Shape().box(V(-0.16, -0.256, 0.585) * k, V(0.16, -0.25, 0.615) * k, 0).box(V(-0.16, -0.256, 0.43) * k, V(-0.03, -0.25, 0.56) * k, 0))
        deco(p, 'black', Shape().cyl(V(0, 0, 0.7) * k, 0.125 * k, 0.014 * k, seg=18).cyl(V(0, 0, 0.74) * k, 0.08 * k, 0.09 * k, seg=18))
        q = Shape()
        bag(q, 0.24 * k, 0.09 * k, 0.17 * k, (0.27 * k, 0.03, 0))
        deco(p, 'leather', q)
    folk('commuter', 'dark', 'dark', -2.02, -3.05, -14, 0.67, 'hair', 'short', ((-0.17, -0.22, 0.5), (0.17, -0.22, 0.5)), paper)

    def cat_case(q):
        q.box(V(-0.21, -0.12, 0), V(0.21, 0.12, 0.27), 0.03)
    p, d = stand('cat_with_a_ticket', 'c_red', -0.88, -3.08, (0.21, 0.19), 0.62, cat_case, turn=-10, at=(0, 0.06, 0.62))        # the cat from the basement of the airport
    d('black', lambda q: straps(q, 0.42, 0.24, 0.27) or q)
    d('hair_c', lambda q: K.blend(q, [(V(0, 0.03, 0.36), (0.085, 0.09, 0.1)), (V(0, -0.02, 0.45), (0.06, 0.065, 0.08)), (V(0, -0.05, 0.56), (0.066, 0.06, 0.056))], 0.03) and [q.cyl(V(s * 0.04, -0.05, 0.62), 0.025, 0.05, axis=V(s * 0.25, 0, 1), r2=0.003, seg=6).tube([V(s * 0.04, -0.06, 0.43), V(s * 0.042, -0.085, 0.29)], [0.026, 0.02], seg=6) for s in (-1, 1)] and q.tube([V(0.05, 0.1, 0.31), V(0.15, 0.08, 0.3), V(0.17, 0.0, 0.22)], [0.022, 0.02, 0.01], seg=6))
    d('paint', lambda q: q.box(V(-0.075, -0.15, 0.31), V(0.0, -0.142, 0.42), 0, Matrix.Rotation(0.15, 4, 'Z')).blob(V(0, -0.072, 0.44), (0.034, 0.026, 0.06), seg=8, rings=6))
    d('green_l', lambda q: [q.blob(V(s * 0.026, -0.106, 0.57), (0.011, 0.006, 0.012), seg=6, rings=4) for s in (-1, 1)])

    def sax(p, k):      # who missed the band
        deco(p, 'leather', K.turned(Shape(), [(0.05 * k, 0), (0.16 * k, 0.03 * k), (0.17 * k, 0.16 * k), (0.11 * k, 0.33 * k), (0.13 * k, 0.45 * k), (0.06 * k, 0.6 * k), (0.045 * k, 0.86 * k), (0.02 * k, 0.88 * k)], V(0.3, 0.03, 0.01) * k, axis=V(-0.05, 0.03, 1), seg=18))
        deco(p, 'black', K.bar(Shape(), V(0.29, -0.14, 0.3) * k, V(0.262, 0.01, 0.92) * k, 0.045 * k, 0.012 * k, side=X) or Shape())
        deco(p, 'paint', Shape().box(V(0.24, -0.152, 0.2) * k, V(0.35, -0.13, 0.225) * k, 0))
        cap('c_blue', 'brass')(p, k)
    folk('double_bass', 'c_blue', 'navy', 0.5, -3.08, 22, 0.64, 'hair_b', 'long', ((-0.17, -0.06, 0.42), (0.23, -0.05, 0.5)), sax, mc=0.15)
    p, d, m = bench(1.55, -3.17, 0)
    K.human(B, p, m @ Matrix.Translation(V(-0.3, 0.0, -0.02)) @ Matrix.Scale(0.78, 4), 'c_plum', trousers='c_plum', hair='hair_c', style='bun', arms=((-0.1, -0.16, 0.12), (0.1, -0.16, 0.12)))
    K.human(B, p, m @ Matrix.Translation(V(0.29, 0.0, -0.02)) @ Matrix.Scale(0.78, 4), 'c_green', trousers='denim', hair='hair', skin='skin_b', arms=((-0.13, -0.1, 0.12), (0.12, -0.17, 0.34)), nod=-4)
    deco(p, 'duck', K.place(Shape().cyl(V(0.12, -0.19, 0.36), 0.03, 0.05, axis=V(0, -0.4, 1), seg=8).blob(V(0.12, -0.2, 0.4), (0.034, 0.034, 0.034), seg=8, rings=6), m @ Matrix.Translation(V(0.29, 0, -0.02)) @ Matrix.Scale(0.78, 4)))

    def cam(p, k):
        deco(p, 'black', Shape().box(V(-0.075, -0.24, 0.55) * k, V(0.075, -0.15, 0.65) * k, 0.01).cyl(V(0, -0.28, 0.6) * k, 0.036 * k, 0.1 * k, axis=Y, seg=12))
        deco(p, 'c_cream', Shape().cyl(V(0, 0, 0.7) * k, 0.12 * k, 0.014 * k, seg=18).cyl(V(0, 0, 0.73) * k, 0.082 * k, 0.06 * k, seg=18))
        q = Shape()
        for a in (0.4, 2.5, 4.7):
            K.bar(q, V(0, -0.2, 0.56) * k, V(0.13 * math.cos(a), -0.2 + 0.13 * math.sin(a), 0.0) * k, 0.014 * k)
        deco(p, 'steel', q)
    folk('train_spotter', 'c_red', 'leather', 3.75, -3.1, 28, 0.64, 'hair', 'short', ((-0.1, -0.17, 0.57), (0.1, -0.17, 0.57)), cam)
    p, d = stand('lamp_post', 'iron_b', 4.45, -3.3, (0.17, 0.17), 0.56, lambda q: q.box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.06), 0.012).box(V(-0.12, -0.17, 0.04), V(0.12, 0.12, 0.56), 0.02).cyl(V(0, 0, 0.75), 0.032, 1.2, seg=12), at=False, mc=0.15)
    scr(p, V(4.45, -3.47, PZ + GAP + 0.41), -Y, True, 0.15)
    d('iron_b', lambda q: q.cyl(V(0, 0, 1.36), 0.05, 0.05, seg=12).cyl(V(0, 0, 1.68), 0.12, 0.08, r2=0.02, seg=14))
    d('lamp', lambda q: q.cyl(V(0, 0, 1.51), 0.055, 0.26, r2=0.09, seg=14))

    # platform 7, the middle
    x, y = -1.75, 0.0
    p, d = stand('departures', 'iron_b', x, y, (0.19, 0.5), 1.3, lambda q: q.box(V(-0.17, -0.5, 0.0), V(0.17, 0.5, 0.05), 0.012) and [q.cyl(V(0, s * 0.36, 0.5), 0.03, 1.0, seg=12) for s in (-1, 1)] and q.box(V(-0.07, -0.55, 0.72), V(0.07, 0.55, 1.3), 0.02), at=(0, 0, 1.3))
    d('dark', lambda q: [q.box(V(min(s * 0.068, s * 0.076), -0.5, 0.77), V(max(s * 0.068, s * 0.076), 0.5, 1.25), 0) for s in (-1, 1)])
    zz = PZ + GAP
    for n in (X, -X):
        s = n.x
        text(p, 'yellow', 'SPOOR 7', V(x + s * 0.077, y, zz + 1.13), n, 0.12, 0.006, 0.002)
        text(p, 'red_l', 'DASSEN', V(x + s * 0.077, y, zz + 0.92), n, 0.13, 0.006, 0.002)     # badgers

    def flag(p, k):
        cap('train_b', 'brass')(p, k)
        deco(p, 'wood', Shape().tube([V(0.21, -0.08, 0.66) * k, V(0.27, -0.1, 0.98) * k], [0.01 * k] * 2, seg=6))
        q = Shape()
        K.sheet(q, [[(V(0.225 + 0.045 * j / 4, -0.085 - 0.015 * j / 4, 0.76 + 0.2 * j / 4) + V(0.27 * i / 6, 0.03 * math.sin(i * 1.4), -0.03 * i / 6)) * k for j in range(5)] for i in range(7)], 0.006 * k)
        deco(p, 'c_green', q)
        deco(p, 'metal', Shape().cyl(V(-0.02, -0.12, 0.585) * k, 0.014 * k, 0.07 * k, axis=Y, seg=8))
    folk('conductor', 'navy', 'navy', 0.95, -0.72, 48, 0.68, 'hair', 'long', ((-0.08, -0.14, 0.56), (0.21, -0.07, 0.66)), flag)
    # a long goodbye
    for x, y, turn, coat, legs, hair, st_, hh in ((-1.06, -0.2, 90, 'c_red', 'c_red', 'hair_b', 'long', 0.6), (-0.52, -0.2, -90, 'c_green', 'denim', 'hair', 'short', 0.66)):
        folk('goodbye', coat, legs, x, y, turn, hh, hair, st_, ((-0.12, -0.25, 0.48), (0.12, -0.25, 0.44)))
    # the flower stall
    x, y = 0.55, 0.42
    p, d = stand('flower_stall', 'wood', x, y, (0.55, 0.26), 0.3, lambda q: q.box(V(-0.55, -0.26, 0.24), V(0.55, 0.26, 0.3), 0.01).box(V(-0.5, 0.1, 0), V(0.5, 0.22, 0.26), 0.01) and [q.box(V(a - 0.025, b - 0.025, 0), V(a + 0.025, b + 0.025, 0.95 if b > 0 else 0.88), 0) for a in (-0.52, 0.52) for b in (-0.22, 0.22)], at=(0.0, -0.05, 0.3))
    for k, m in enumerate(('c_green', 'paint')):       # a striped awning
        d(m, lambda q: [q.prism([V(-0.6 + j * 0.133, -0.34, 0.84), V(-0.6 + j * 0.133, 0.27, 0.97), V(-0.6 + j * 0.133, 0.27, 0.945), V(-0.6 + j * 0.133, -0.34, 0.76)], X * 0.133) for j in range(k, 9, 2)])  # noqa: B023
    tl = {m: Shape() for m in ('c_red', 'yellow', 'c_pink')}
    lf, bu = Shape(), Shape()
    for j, (bx_, by_) in enumerate(((-0.42, -0.13), (-0.22, -0.13), (0.22, -0.13), (0.42, -0.13), (-0.34, 0.1), (0.3, 0.1))):
        o = V(x + bx_, y + by_, PZ + GAP + 0.3)
        bu.cyl(o + Z * 0.05, 0.06, 0.1, r2=0.075, seg=12)
        for i in range(6):
            a = i * 1.05
            q = o + V(0.045 * math.cos(a), 0.045 * math.sin(a), 0.19 + 0.02 * (i % 2)) if i else o + Z * 0.235
            tl[list(tl)[j % 3]].blob(q, (0.022, 0.022, 0.03), seg=7, rings=4)
            leaf(lf, (q + o + Z * 0.08) / 2 + Z * 0.02, (q - o - Z * 0.08) * 0.6, 0.014)
    for m, s in tl.items():
        deco(p, m, s)
    deco(p, 'leaf', lf)
    deco(p, 'metal', bu)
    text(p, 'paint', 'TULPEN', V(x, y - 0.262, PZ + GAP + 0.268), -Y, 0.045, 0.006, 0.001)

    def tulip(p, k):
        K.apron(B, p, 'c_cream', k)
        deco(p, 'c_red', Shape().blob(V(-0.17, -0.18, 0.62) * k, (0.024 * k, 0.024 * k, 0.033 * k), seg=8, rings=5))
        deco(p, 'leaf', Shape().cyl(V(-0.17, -0.18, 0.52) * k, 0.007 * k, 0.18 * k, seg=5))
    folk('florist', 'c_teal', 'denim', 1.48, 0.55, 40, 0.63, 'hair_b', 'tails', ((-0.17, -0.17, 0.48), (0.17, -0.06, 0.4)), tulip)

    def late(p, k):         # two minutes late, for a train that is an hour late
        deco(p, 'red', Shape().tube([V(0, -0.1, 0.5) * k, V(0.05, 0.0, 0.53) * k, V(0.1, 0.16, 0.55) * k], [0.02 * k, 0.026 * k, 0.03 * k], seg=6))
        q = Shape()
        bag(q, 0.1 * k, 0.28 * k, 0.2 * k, (0.24 * k, 0.05 * k, 0.24 * k))
        deco(p, 'leather', q)
    folk('late_again', 'c_cream', 'leather', 2.35, -0.55, 96, 0.65, 'hair', 'short', ((-0.18, -0.2, 0.5), (0.22, 0.05, 0.44)), late, mc=0.2)
    p, d = stand('luggage_trolley', 'red', 3.2, 0.42, (0.48, 0.24), 0.16, lambda q: q.box(V(-0.48, -0.24, 0.1), V(0.48, 0.24, 0.16), 0.012).box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.12), 0) and [q.box(V(-0.47, s * 0.2 - 0.015, 0.14), V(-0.44, s * 0.2 + 0.015, 0.55), 0) for s in (-1, 1)] and q.box(V(-0.47, -0.22, 0.52), V(-0.44, 0.22, 0.55), 0), at=False)
    d('black', lambda q: [q.cyl(V(a, b, 0.07), 0.07, 0.05, axis=Y, seg=14) for a in (-0.32, 0.32) for b in (-0.22, 0.22)])
    zt = PZ + GAP + 0.16
    anchor(p, V(3.24, 0.42, zt), Z)
    q, d = K.thing(B, 'luggage', 'c_blue', V(3.24, 0.42, zt + GAP), (0.42, 0.21), 0.5, lambda q: q.box(V(-0.4, -0.2, 0), V(0.42, 0.21, 0.24), 0.03).box(V(-0.17, -0.16, 0.23), V(0.17, 0.17, 0.5), 0.03))
    d('leather', lambda q: q.box(V(-0.39, -0.15, 0.24), V(-0.19, 0.15, 0.42), 0.025))
    d('c_green', lambda q: q.box(V(0.19, -0.17, 0.24), V(0.4, 0.17, 0.37), 0.025))
    d('black', lambda q: straps(q, 0.8, 0.4, 0.24, (0.01, 0, 0)) or straps(q, 0.34, 0.33, 0.27, (0, 0, 0.23)) or q)
    d('paint', lambda q: q.box(V(-0.12, -0.166, 0.3), V(0.0, -0.16, 0.38), 0))
    # the signal at the end of the platform: red, of course
    x, y = 4.38, -0.35
    p, d = stand('signal', 'dark', x, y, (0.18, 0.18), 0.56, lambda q: q.box(V(-0.18, -0.18, 0), V(0.18, 0.18, 0.06), 0.012).box(V(-0.14, -0.14, 0.04), V(0.18, 0.14, 0.56), 0.02).cyl(V(0, 0, 0.8), 0.035, 1.3, seg=12), at=False)
    scr(p, V(x + 0.18, y, PZ + GAP + 0.41), X, True)
    d('black', lambda q: q.box(V(-0.05, -0.13, 1.1), V(0.06, 0.13, 1.72), 0.05) and [q.cyl(V(0.09, 0, 1.22 + k * 0.19), 0.075, 0.09, axis=X, seg=16) for k in range(3)])
    d('red_l', lambda q: q.cyl(V(0.132, 0, 1.22), 0.055, 0.02, axis=X, seg=16))
    d('glass_d', lambda q: [q.cyl(V(0.132, 0, 1.22 + k * 0.19), 0.05, 0.015, axis=X, seg=14) for k in (1, 2)])
    d('paint', lambda q: q.box(V(0.036, -0.08, 0.72), V(0.045, 0.08, 0.92), 0))
    text(p, 'black', '7', V(x + 0.046, y, PZ + GAP + 0.82), X, 0.13, 0.006, 0.004)
    # pigeons
    for host, c, t in ((host_at(PLAT, 2.7, 0.6), V(2.55, 0.78, PZ), 40), (host_at(PLAT, 2.7, 0.6), V(2.36, 0.52, PZ), 200), (host_at(PLAT, 0, -3), V(-0.12, -2.98, PZ), -30), (host_at(PLAT, 1, -3), V(2.15, -2.98, PZ), 100)):
        g = at_(c, t)
        w, s, b = Shape(), Shape(), Shape()
        K.blend(w, [(V(0, 0.01, 0.075), (0.045, 0.065, 0.045)), (V(0, -0.045, 0.125), (0.027, 0.03, 0.04))], 0.022)
        s.blob(V(0, 0.09, 0.07), (0.028, 0.05, 0.012), seg=8, rings=5)
        b.tube([V(-0.015, 0, 0), V(-0.015, 0, 0.05)], [0.005, 0.005], seg=5).tube([V(0.015, 0, 0), V(0.015, 0, 0.05)], [0.005, 0.005], seg=5).tube([V(0, -0.07, 0.135), V(0, -0.095, 0.13)], [0.008, 0.002], seg=5)
        for m, sh in (('fur', w), ('dark', s), ('beak', b)):
            deco(host, m, K.place(sh, g))


foundation()
soils()
dens()
garage()
deck()
tracks()
platforms()
silent_coach()
motor_coach()
nose()
goods_train()
overhead_line()
shed()
hall()
clock_tower()
signal_box()
garden()
on_the_platforms()

# white is white on something this small
K.fewer_shades(K.FAMILIES + (('paint', 'c_cream', 'train_c', 'iron', 'stone'), ('iron_b', 'door'), ('c_green', 'leaf'), ('leather', 'hair_b'), ('beak', 'brass', 'yellow')))
B.join()
print('faces nobody sees:', K.cull_hidden())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.09, base=0.95, decal_ao=0.25, grain={'concrete': ((1.4, 1.4, 1.4), 0.12), 'ballast': ((14, 14, 14), 0.3), 'brick': ((3, 3, 14), 0.12), 'wood': ((9, 9, 1.5), 0.12)})
    print('meshes saved:', K.mix_colours(ROOT, 'station'))
B.save(ROOT, 'station')
