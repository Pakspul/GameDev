"""The funfair for Unscrew: a slice of a Dutch kermis at dusk, with a Ferris wheel, a carousel with an octopus at the organ, a ghost train and
stalls. The ghosts of the ghost train are on their tea break underneath, where a skeleton on a bicycle makes the electricity.

Nothing is static: fairground, canteen, soil and foundation come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/funfair.blend and exports games/unscrew/real/funfair.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/funfair.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: the wheel from its hub caps to its legs, then the quarters of its rims, then the axle, with the gondolas in between; the
carousel from its crown to the canvas, the animals and the drum; the ghost train from its sign to the roof to the walls, and at the back from
the window box and the meter cabinet.

No deadlocks, because every screw points up, outwards, or down where nothing is below it (only the foundation):
  * what stands on something hides its anchors: gondola roof > gondola, crown > carousel > ground > canteen and soil > foundation;
  * the front half of the wheel points to the front (-y) and its back half to the back; nothing in front of it points back;
  * the ghost train points at the wheel (-x) and at the carousel (-y), so neither of those points at the ghost train: the low gondolas on
    that side have their screws on the inside, and everything on the carousel points up or sideways.
"""
# ruff: noqa: B023, E731
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bx, sb, solid, decal, facing, at_, duck, snail  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(31)


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
D2R = math.pi / 180
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, opacity
B = K.Build({
    'wheel': ('#f3ead8', 0.45), 'wheel_b': ('#c9433f', 0.45), 'gond_a': ('#d9483f', 0.42), 'gond_b': ('#f0b43a', 0.42), 'gond_c': ('#2f95a6', 0.42), 'gond_d': ('#7a55a8', 0.42),
    'canvas_a': ('#cf3f45', 0.75), 'canvas_b': ('#f8eeda', 0.75), 'gold': ('#e6b04a', 0.32, 0.45), 'deck': ('#a8744a', 0.8), 'spook': ('#4b3f78', 0.75), 'spook_b': ('#2c2650', 0.75), 'spook_c': ('#7cc26a', 0.6),
    'stall': ('#3a8f8b', 0.6), 'stall_b': ('#e9dcc0', 0.7),
    'metal': ('#b4bac1', 0.35, 0.5), 'steel': ('#747b88', 0.45, 0.4), 'copper': ('#c27a45', 0.35, 0.6), 'black': ('#221f2b', 0.6), 'rubber': ('#2a2832', 0.9),
    'paving': ('#8d8390', 0.95), 'paving_b': ('#776e7d', 0.95), 'grass': ('#5f8f58', 0.95), 'concrete': ('#a59dac', 0.9), 'concrete_b': ('#8e8798', 0.9),
    'soil': ('#7d5a4c', 0.95), 'soil_b': ('#67483f', 0.95), 'soil_c': ('#976f5d', 0.95), 'rock': ('#978f98', 0.95), 'rock_b': ('#b3aab2', 0.95), 'wall': ('#e6dcd6', 0.65), 'tile': ('#6f9aa8', 0.45),
    'wood': ('#b98a58', 0.85), 'leather': ('#8a5a38', 0.7), 'cloth': ('#dfe6ea', 0.9), 'ghost': ('#f6f7ff', 0.7, 0.0, 0.18), 'bone': ('#efe6cf', 0.6), 'paint': ('#f8f3e6', 0.6), 'red': ('#d2433a', 0.5),
    'c_red': ('#c8463f', 0.8), 'c_blue': ('#3a6fae', 0.8), 'c_green': ('#3f9364', 0.8), 'c_plum': ('#8a4a86', 0.8), 'c_teal': ('#2b98a3', 0.75), 'c_yellow': ('#eab13e', 0.8), 'navy': ('#2c3557', 0.85), 'denim': ('#4c6a94', 0.9),
    'skin': ('#e3ab84', 0.7), 'skin_b': ('#8a5a3c', 0.7), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85), 'hair_c': ('#c9c6c2', 0.85),
    'horse': ('#f3efe6', 0.5), 'horse_b': ('#6b4636', 0.5), 'pig': ('#f0a09a', 0.55), 'hare': ('#b98d62', 0.8), 'mouse': ('#9d9aa3', 0.9), 'octo': ('#e0705f', 0.55), 'pink': ('#f6a6b4', 0.75), 'sugar': ('#ff9ec4', 0.95),
    'shell': ('#c9793f', 0.6), 'snail': ('#e6c88e', 0.6), 'duck': ('#ffd43c', 0.4), 'beak': ('#f28a2b', 0.5), 'water': ('#5fc3e0', 0.12, 0.1, 0.12), 'cat': ('#4a454d', 0.9), 'white': ('#f7f4ee', 0.85), 'crust': ('#b8742f', 0.85), 'wine': ('#7d2f45', 0.7),
    'lamp': ('#ffe9a8', 0.4, 0.0, 2.2), 'bulb_r': ('#ff6a5a', 0.4, 0.0, 1.9), 'bulb_b': ('#6fdcff', 0.4, 0.0, 1.8), 'neon': ('#8dff8a', 0.4, 0.0, 1.9), 'neon_p': ('#ff7ad9', 0.4, 0.0, 1.8),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
G = 0.006     # half the seam between two slabs
GAP = 0.007   # what stands on something stands this far above it

# ===================================================================== the plan =====================================================================
# x: left to right, y: front to back, z: up.
X0, X1, YY = -4.7, 4.7, 3.6
BZ0, BZ = 0.2, 0.45             # the foundation
AZ0, GZ = 1.357, 1.66           # the ground: its underside, and what everything stands on
HX, HY = -2.0, -0.3             # the canteen lies to the right of HX and in front of HY; the rest is soil
WX, WY, WZ = -1.6, 1.95, 4.72   # the hub of the wheel
CX, CY = 2.75, -1.7             # the middle of the carousel
S = K.Site(B, GZ, GAP, G)
stand, folk = S.stand, S.folk
DOWN = ((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4))


def text(host, m, s, at, d, h, depth=0.012, fat=0.003, spacing=1.05, mc=0.0):
    return K.text(B, host, m, s, facing(at, d), h, depth, fat, spacing, mc)


def bulbs(host, pts, ms=('lamp',), r=0.03):
    """Rows of bulbs, the colours taking turns."""
    for i, m in enumerate(ms):
        q = Shape()
        for p in pts[i::len(ms)]:
            q.blob(p, (r, r, r), seg=6, rings=3)
        deco(host, m, q)


def garland(host, a, b, sag=0.35, n=9, ms=('lamp', 'bulb_r')):
    """A string of bulbs from a to b."""
    P = lambda t: a + (b - a) * t - Z * sag * 4 * t * (1 - t)
    deco(host, 'black', Shape().tube([P(k / 10) for k in range(11)], [0.008] * 11, seg=4))
    bulbs(host, [P((k + 0.5) / n) - Z * 0.035 for k in range(n)], ms, 0.034)


def ghost(d, k=1.0, at=(0, 0, 0), turn=0.0, arms=((-0.2, -0.1, 0.3), (0.2, -0.1, 0.3)), face='glad', m='ghost', seed=0, tilt=0.0):
    """A ghost looking to -y, 0.6 high for k = 1: a sheet with a wavy hem. It needs 'black'; face: 'glad', 'oh' or 'tired'."""
    fr = at_(at, turn, k) @ Matrix.Rotation(tilt * D2R, 4, 'X')
    I = lambda fn: (lambda q: K.into(q, fn, fr))

    def sheet(s):
        rows = [(0.0, 0.17, 0.032), (0.05, 0.155, 0.024), (0.16, 0.135, 0.012), (0.3, 0.125, 0.003), (0.42, 0.122, 0), (0.51, 0.1, 0), (0.565, 0.062, 0), (0.585, 0.02, 0)]
        n = 18
        K.loft(s, [[V((r + w * math.sin(5 * a + seed)) * math.cos(a), (r + w * math.sin(5 * a + seed)) * math.sin(a), z + (0.02 * math.sin(5 * a + seed + 1) if i == 0 else 0)) for a in (2 * math.pi * j / n for j in range(n))] for i, (z, r, w) in enumerate(rows)])
        for e, h in zip((-1, 1), arms):
            s.tube([V(e * 0.09, 0, 0.31), V(e * 0.145, h[1] * 0.45, (0.31 + h[2]) / 2 + 0.01), V(*h)], [0.055, 0.045, 0.03], seg=7)
    d(m, I(sheet))
    ry = {'glad': 0.024, 'oh': 0.027, 'tired': 0.007}[face]
    d('black', I(lambda s: [s.blob(V(e * 0.043, -0.107, 0.45), (0.017, 0.014, ry), seg=8, rings=5) for e in (-1, 1)] + [s.blob(V(0, -0.118, 0.385), (0.02, 0.012, 0.03) if face == 'oh' else (0.03, 0.01, 0.008), seg=8, rings=5)]))


def skeleton(d, fr, arms=((-0.17, -0.18, 0.16), (0.17, -0.18, 0.16)), legs=True):
    """A skeleton sitting, its hips at fr's origin, looking to -y; as big as human()."""
    I = lambda fn: (lambda q: K.into(q, fn, fr))

    def bones(s):
        s.tube([V(0, 0, 0.02), V(0, 0.012, 0.14), V(0, 0, 0.31)], [0.022, 0.018, 0.018], seg=6).blob(V(0, 0, 0.02), (0.07, 0.05, 0.035), seg=10, rings=6)
        for z, r in ((0.13, 0.07), (0.18, 0.084), (0.23, 0.08)):
            K.torus(s, V(0, 0, z), r, 0.0125, seg=14, ring=5)
        s.tube([V(-0.11, 0, 0.27), V(0.11, 0, 0.27)], [0.018, 0.018], seg=6)
        for e, h in zip((-1, 1), arms):
            s.tube([V(e * 0.11, 0, 0.27), V(e * 0.16, h[1] * 0.4, (0.25 + h[2]) / 2 - 0.03), V(*h)], [0.017, 0.015, 0.013], seg=6).blob(V(*h), (0.028,) * 3, seg=7, rings=4)
            if legs:
                s.tube([V(e * 0.05, 0, 0.02), V(e * 0.07, -0.21, 0.05), V(e * 0.065, -0.22, -0.18)], [0.02, 0.018, 0.015], seg=6).blob(V(e * 0.065, -0.25, -0.19), (0.028, 0.055, 0.02), seg=7, rings=4)
        s.blob(V(0, 0.005, 0.42), (0.082, 0.085, 0.08), seg=14, rings=9).box(V(-0.042, -0.075, 0.325), V(0.042, 0.0, 0.37), 0.012)
    d('bone', I(bones))
    d('black', I(lambda s: [s.blob(V(e * 0.033, -0.074, 0.415), (0.02, 0.013, 0.023), seg=8, rings=5) for e in (-1, 1)] + [s.blob(V(0, -0.08, 0.382), (0.009, 0.007, 0.011), seg=6, rings=4)] + [s.box(V(-0.03 + 0.02 * j, -0.078, 0.332), V(-0.026 + 0.02 * j, -0.07, 0.36), 0) for j in range(4)]))


def mouse(d, k=1.0, at=(0, 0, 0), turn=0.0, scarf='c_red'):
    fr = at_(at, turn, k)
    I = lambda fn: (lambda q: K.into(q, fn, fr))
    d('mouse', I(lambda s: K.blend(s, [(V(0, 0.02, 0.13), (0.1, 0.09, 0.13)), (V(0, -0.02, 0.3), (0.075, 0.075, 0.07)), (V(0, -0.1, 0.285), (0.03, 0.05, 0.028)), (V(-0.1, -0.08, 0.16), (0.035, 0.05, 0.03)), (V(0.1, -0.08, 0.16), (0.035, 0.05, 0.03))], 0.03 / min(1, k) ** 0.6)))
    d('mouse', I(lambda s: [s.cyl(V(e * 0.07, 0.005, 0.385), 0.055, 0.016, axis=Y, seg=14) for e in (-1, 1)]))
    d('pink', I(lambda s: [s.cyl(V(e * 0.07, -0.005, 0.385), 0.038, 0.012, axis=Y, seg=12) for e in (-1, 1)] + [s.blob(V(0, -0.152, 0.29), (0.014,) * 3, seg=6, rings=4), s.tube([V(0.05, 0.08, 0.04), V(0.16, 0.12, 0.05), V(0.2, 0.06, 0.12)], [0.014, 0.011, 0.005], seg=5)]))
    d('black', I(lambda s: [s.blob(V(e * 0.032, -0.082, 0.325), (0.011, 0.009, 0.013), seg=6, rings=4) for e in (-1, 1)]))
    if scarf:
        d(scarf, I(lambda s: K.hoop(s, [(0.07, 0), (0.09, 0), (0.09, 0.035), (0.07, 0.035)], V(0, 0, 0.215), seg=14)))


# ===================================================================== under the ground =====================================================================
BXS = (X0, -1.6, 1.55, X1)
den_of = {}


def foundation():
    for i, (p, a, b, c, d) in enumerate(S.slabs('foundation', [(-YY, HY, BXS), (HY, YY, BXS)], BZ0, BZ, 'concrete', 0.03, 0.4)):
        xm, ym = (a + b) / 2, (c + d) / 2
        for u, v, mc in ((-0.85, -0.7, 0), (0.85, 0.7, 0), (0.0, 0.0, 0.5)):
            scr(p, V(xm + u, ym + v, BZ0), -Z, not mc, mc)
        rb = Shape()
        for k in (-1.25, -0.42, 0.42, 1.25):
            sb(rb, xm + k - 0.05, xm + k + 0.05, c + 0.12, d - 0.12, 0.15, BZ0 + 0.02, 0.01)
        for u in (-1.05, 1.05):
            for v in (-1.2, 1.2):
                rb.cyl(V(xm + u, ym + v, 0.12), 0.13, 0.2, seg=14)
        deco(p, 'concrete_b', rb)
        if i < 3:           # the canteen's floor: chequered tiles
            t = Shape()
            n0 = max(a, HX)
            for k in range(int((b - n0) / 0.3) + 1):
                for j in range(11):
                    u, w = n0 + k * 0.3, c + j * 0.3
                    if (k + j + i) % 2 == 0 and u + 0.02 < b:
                        sb(t, u, min(u + 0.3, b), w, min(w + 0.3, d), BZ - 0.004, BZ + 0.002)
            decal(deco(p, 'concrete_b', t))


def soils():
    zt = AZ0 - GAP
    # in front on the left, with a burrow in its front
    a, b, c, d = X0, HX - G, -YY, HY - G
    f = Fine()
    K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 0, BZ + GAP, zt, 0.32, 2.38, 0.6, 1.26, 0.8, step=0.06, even=True)
    p = den_of['front'] = part('soil', 'soil', f)
    K.soil_face(B, p, V(a, c, 0), X, b - a, -Y, BZ, zt, RND, lambda u, z: 0.2 < u < 2.5)
    K.soil_face(B, p, V(a, d, 0), -Y, d - c, -X, BZ, zt, RND)
    scr(p, V(a, -1.0, 0.9), -X, True)
    scr(p, V(a, -2.4, 0.9), -X, False, 0.3)
    anchor(p, V(-3.4, -1.3, zt), Z)
    anchor(S.at(-3.2, -1.2, 'foundation'), V(-3.2, -1.2, BZ), Z)
    q = Shape()                         # the canteen's left wall
    sb(q, b - 0.004, b + 0.012, c, d, BZ + 0.02, zt - 0.01)
    decal(deco(p, 'wall', q))
    # behind the canteen on the right, with a burrow in its right side, and on the left
    a, b, c, d = 0.3 + G, X1, HY + G, YY
    f = Fine()
    K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 1, BZ + GAP, zt, 0.7, 3.2, 0.6, 1.26, 0.8, step=0.06, even=True)
    p = den_of['right'] = part('soil', 'soil', f)
    K.soil_face(B, p, V(b, c, 0), Y, d - c, X, BZ, zt, RND, lambda u, z: 0.58 < u < 3.32)
    K.soil_face(B, p, V(b, d, 0), -X, b - a, Y, BZ, zt, RND)
    scr(p, V(1.6, d, 0.9), Y, True)
    scr(p, V(3.6, d, 0.9), Y, False, 0.3)
    anchor(p, V(2.6, 1.9, zt), Z)
    anchor(S.at(2.6, 1.6, 'foundation'), V(2.6, 1.6, BZ), Z)
    back = [(p, a, X1, c)]
    a, b, c, d = X0, 0.3 - G, HY + G, YY
    p = part('soil', 'soil', bx(a, b, c, d, BZ + GAP, zt), bev=0.02)
    K.soil_face(B, p, V(b, d, 0), -X, b - a, Y, BZ, zt, RND)
    K.soil_face(B, p, V(a, d, 0), -Y, d - c, -X, BZ, zt, RND)
    scr(p, V(a, 0.8, 0.9), -X, True)
    scr(p, V(a, 2.6, 0.9), -X, False, 0.3)
    scr(p, V(-2.8, d, 0.9), Y, True)
    anchor(p, V(-3.6, 1.9, zt), Z)
    anchor(S.at(-2.9, 0.9, 'foundation'), V(-2.9, 0.9, BZ), Z)
    back.append((p, HX, b, c))
    for p, x0, x1, c in back:       # the canteen's back wall: tiled half way up, with pipes and lamps
        q, w, j, pi, lm = Shape(), Shape(), Shape(), Shape(), Shape()
        sb(q, x0, x1, c - 0.012, c + 0.004, BZ + 0.02, zt - 0.01)
        sb(w, x0, x1, c - 0.018, c - 0.008, BZ + 0.02, BZ + 0.46)
        sb(w, x0, x1, c - 0.03, c - 0.008, BZ + 0.46, BZ + 0.485)
        decal(deco(p, 'wall', q))
        decal(deco(p, 'tile', w))
        for k in range(1, 4):
            sb(j, x0, x1, c - 0.021, c - 0.016, BZ + k * 0.115 - 0.003, BZ + k * 0.115 + 0.003)
        decal(deco(p, 'wall', j))
        pi.cyl(V((x0 + x1) / 2, c - 0.07, 1.25), 0.035, x1 - x0 - 0.04, axis=X, seg=10)
        deco(p, 'copper', pi)
        n = max(1, round((x1 - x0) / 1.3))
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            sb(lm, x - 0.18, x + 0.18, c - 0.05, c - 0.008, 1.06, 1.1)
        deco(p, 'lamp', lm)


def dens():
    """The mice have a funfair of their own: a wheel made of a bicycle's, with thimbles. Two hares drive bumper cars made of clogs."""
    zf = 0.6
    p = den_of['front']
    x, yf = lambda u: X0 + u, -YY + 0.24
    q, g, d = K.den(B, p, 'mouse_with_cheese', 'wood', V(x(0.62), yf, zf), 0.2, 0.17, lambda s: s.box(V(-0.2, -0.17, 0), V(0.2, 0.0, 0.26), 0.012).box(V(-0.2, 0.1, 0.0), V(0.2, 0.24, 0.05), 0), 0, 0.5, GAP)
    mouse(d, 0.95, (0, 0.12, 0.05), 0, None)
    d('c_yellow', lambda s: s.prism([V(-0.13, -0.15, 0.26), V(0.05, -0.15, 0.26), V(0.05, -0.02, 0.26)], Z * 0.1, 0.006))
    d('red', lambda s: s.box(V(-0.17, -0.176, 0.07), V(0.17, -0.168, 0.2), 0))
    text(q, 'paint', 'KAAS', g @ V(0, -0.178, 0.135), -Y, 0.09, 0.004, 0.002)

    def frame(s):
        s.box(V(-0.3, -0.16, 0), V(0.3, 0.16, 0.05), 0.012)
        for e in (-1, 1):
            K.bar(s, V(e * 0.2, 0.1, 0.04), V(0, 0.1, 0.35), 0.03)
        s.cyl(V(0, 0.02, 0.35), 0.022, 0.2, axis=Y, seg=8).box(V(-0.09, -0.17, 0.04), V(0.09, -0.11, 0.26), 0.02)
    q, g, d = K.den(B, p, 'little_wheel', 'wheel_b', V(x(1.38), yf, zf), 0.32, 0.17, frame, 0, 0.62, GAP)
    c = V(0, 0.0, 0.35)
    d('metal', lambda s: [K.torus(s, c, 0.235, 0.014, axis=Y, seg=26, ring=6)] + [K.bar(s, c, c + V(math.cos(a) * 0.235, 0, math.sin(a) * 0.235), 0.008) for a in (math.pi * k / 6 for k in range(12))])
    for i, m in enumerate(('gond_b', 'gond_c', 'gond_a')):
        d(m, lambda s: [s.cyl(c + V(math.cos(a) * 0.235, -0.02, math.sin(a) * 0.235 - 0.045), 0.034, 0.06, r2=0.044, seg=10) for a in (math.pi * k / 3 + 0.5 for k in (i, i + 3))])
    d('mouse', lambda s: [s.blob(c + V(math.cos(a) * 0.235, -0.02, math.sin(a) * 0.235 + 0.01), (0.028, 0.028, 0.03), seg=8, rings=5) for a in (math.pi * k / 3 + 0.5 for k in range(6))] + [s.cyl(c + V(math.cos(a) * 0.235 + e * 0.022, -0.02, math.sin(a) * 0.235 + 0.036), 0.016, 0.008, axis=Y, seg=8) for a in (math.pi * k / 3 + 0.5 for k in range(6)) for e in (-1, 1)])
    q, g, d = K.den(B, p, 'mouse_in_the_queue', 'grass', V(x(2.06), yf, zf), 0.17, 0.17, lambda s: s.cyl(V(0, 0, 0.012), 0.12, 0.024, seg=14), 0, 0.46, GAP)
    mouse(d, 0.95, (0, 0, 0.02), 30, 'c_blue')
    d('sugar', lambda s: s.blob(V(0.02, -0.16, 0.27), (0.055, 0.05, 0.06), seg=10, rings=7))
    fl = [Shape(), Shape()]
    for k in range(9):
        u, zz = 0.46 + k * 0.2, 1.21 - 0.05 * (1 - ((k - 4) / 4) ** 2)
        a = V(x(u), -YY + 0.1, zz)
        fl[k % 2].prism([a, a + X * 0.12, a + X * 0.06 - Z * 0.1], Y * 0.006)
    deco(p, 'canvas_a', fl[0])
    deco(p, 'canvas_b', fl[1])

    p = den_of['right']
    xf, y = X1 - 0.24, lambda u: HY + G + u

    def clog(s):
        K.blend(s, [(V(-0.12, 0, 0.13), (0.18, 0.13, 0.09)), (V(0.1, 0, 0.12), (0.2, 0.13, 0.075)), (V(0.28, 0, 0.17), (0.08, 0.07, 0.06))], 0.04)
        s.box(V(-0.09, -0.165, 0.09), V(0.09, -0.05, 0.27), 0.03)
    for nm, u, m, sg in (('hare_in_a_clog', 1.25, 'gond_a', 1), ('hare_in_a_clog', 2.6, 'gond_c', -1)):
        q, g, d = K.den(B, p, nm, m, V(xf, y(u), zf), 0.36, 0.18, clog, 90, 0.56, GAP)
        I = lambda fn: (lambda s: K.into(s, fn, Matrix.Diagonal((sg, 1, 1, 1))))
        d('rubber', I(lambda s: K.loft(s, [[V((0.33 + r) * math.cos(a) * (1.12 if math.cos(a) > 0 else 1), (0.17 + r) * math.sin(a), z) for a in (2 * math.pi * j / 24 for j in range(24))] for r, z in ((0.0, 0.03), (0.02, 0.05), (0.02, 0.08), (0.0, 0.1))])))
        d('hare', I(lambda s: K.blend(s, [(V(-0.1, 0.01, 0.24), (0.075, 0.075, 0.1)), (V(-0.07, 0, 0.37), (0.062, 0.058, 0.06))], 0.03)))
        d('hare', I(lambda s: [s.tube([V(-0.1, e * 0.028, 0.41), V(-0.14, e * 0.04, 0.47), V(-0.21, e * 0.05, 0.5)], [0.016, 0.024, 0.01], seg=6) for e in (-1, 1)] + [s.tube([V(-0.08, e * 0.06, 0.28), V(0.03, e * 0.05, 0.28)], [0.022, 0.018], seg=6) for e in (-1, 1)]))
        d('black', I(lambda s: K.torus(s, V(0.05, 0, 0.28), 0.06, 0.01, axis=V(1, 0, 0.5), seg=14, ring=5).blob(V(-0.02, -0.03, 0.385), (0.01,) * 3, seg=6, rings=4).blob(V(-0.02, 0.03, 0.385), (0.01,) * 3, seg=6, rings=4)))
        d('steel', I(lambda s: s.cyl(V(-0.27, 0.06, 0.32), 0.008, 0.42, seg=5)))
        d('paint', I(lambda s: s.blob(V(-0.003, 0, 0.36), (0.02, 0.03, 0.02), seg=7, rings=5)))
    bulbs(p, [V(X1 - 0.12, y(0.8 + 0.23 * k), 1.205) for k in range(11)], ('lamp', 'bulb_r'), 0.026)


def canteen():
    """Where the ghosts have their tea break."""
    z = BZ

    def st(name, m, x, y, half, h, look, **k):
        return stand(name, m, x, y, half, h, look, S.at(x, y, 'foundation'), z, **k)
    # a sign, and coats: chains, on pegs
    p, d = st('chain_rack', 'wood', -1.45, -0.62, (0.36, 0.17), 0.74, lambda q: q.box(V(-0.36, 0.05, 0.56), V(0.36, 0.1, 0.74), 0.01).box(V(-0.34, 0.06, 0), V(-0.28, 0.1, 0.66), 0).box(V(0.28, 0.06, 0), V(0.34, 0.1, 0.66), 0).box(V(-0.36, -0.17, 0), V(0.36, 0.17, 0.05), 0.01).box(V(-0.1, -0.1, 0.66), V(0.1, 0.1, 0.74), 0.01), at=(0, 0, 0.74))
    for k in range(3):
        d('steel', lambda q: [K.torus(q, V(-0.22 + k * 0.22, 0.02 - 0.012 * (j % 2), 0.57 - j * 0.052), 0.026, 0.008, axis=X if j % 2 else Y, seg=7, ring=3) for j in range(6 + k % 2)] + ([q.blob(V(-0.22 + k * 0.22, 0.0, 0.11), (0.055,) * 3, seg=10, rings=7)] if k == 1 else []))
    # the tea table, with three ghosts round it
    x, y = -0.55, -2.2
    p, d = st('tea_table', 'wood', x, y, (0.42, 0.28), 0.36, lambda q: q.cyl(V(0, 0, 0.335), 0.4, 0.045, seg=26).cyl(V(0, 0, 0.17), 0.05, 0.32, seg=10).cyl(V(0, 0, 0.02), 0.2, 0.04, seg=18), at=(0.17, -0.05, 0.36))
    d('paint', lambda q: q.lathe([(0.05, 0.36), (0.085, 0.4), (0.08, 0.47), (0.04, 0.5), (0.012, 0.53)], V(-0.16, 0.08, 0), seg=16).tube([V(-0.23, 0.08, 0.41), V(-0.29, 0.08, 0.47)], [0.018, 0.012], seg=7).cyl(V(-0.26, -0.12, 0.385), 0.034, 0.05, seg=12).cyl(V(0.06, 0.22, 0.385), 0.034, 0.05, seg=12))
    d('crust', lambda q: [q.cyl(V(-0.06 + 0.045 * j, -0.2 + 0.02 * j, 0.366), 0.03, 0.014, seg=10) for j in range(3)])
    for nm, u, v, t, face, a in (('tea_ghost', x - 0.72, y - 0.1, 80, 'tired', ((-0.17, -0.12, 0.33), (0.17, -0.12, 0.27))), ('tea_ghost', x + 0.05, y + 0.72, 0, 'glad', ((-0.18, -0.08, 0.26), (0.1, -0.2, 0.36))), ('tea_ghost', x + 0.78, y - 0.15, -80, 'oh', ((-0.17, -0.1, 0.3), (0.19, -0.1, 0.42)))):
        p, d = st(nm, 'ghost', u, v, (0.2, 0.2), 0.66, lambda q: q.cyl(V(0, 0, 0.02), 0.05, 0.035, r2=0.03, seg=10), turn=t)
        ghost(d, 1.05, (0, 0, 0.03), 0, a, face, seed=u)
        if face == 'glad':
            d('paint', lambda q: q.cyl(V(0.105, -0.215, 0.41), 0.034, 0.05, seg=12))
    # the wash: a machine with somebody in it, and a line with sheets. Whose is the one with spots?
    x, y = 0.35, -0.72
    p, d = st('washing_machine', 'paint', x, y, (0.27, 0.25), 0.58, lambda q: q.box(V(-0.27, -0.25, 0), V(0.27, 0.25, 0.58), 0.025), at=(0.16, -0.04, 0.58))
    d('metal', lambda q: K.hoop(q, [(0.135, 0), (0.175, 0), (0.165, 0.03), (0.135, 0.03)], V(0, -0.25, 0.27), axis=-Y, seg=26))
    d('water', lambda q: q.cyl(V(0, -0.252, 0.27), 0.14, 0.012, axis=Y, seg=24))
    d('ghost', lambda q: q.blob(V(0.01, -0.262, 0.255), (0.095, 0.02, 0.09), seg=14, rings=8).blob(V(-0.06, -0.262, 0.31), (0.03, 0.018, 0.04), seg=8, rings=5).blob(V(0.09, -0.262, 0.31), (0.03, 0.018, 0.04), seg=8, rings=5))
    d('black', lambda q: q.blob(V(-0.02, -0.282, 0.28), (0.014, 0.008, 0.018), seg=7, rings=5).blob(V(0.045, -0.282, 0.28), (0.014, 0.008, 0.018), seg=7, rings=5).blob(V(0.012, -0.284, 0.235), (0.02, 0.008, 0.024), seg=8, rings=5))
    d('steel', lambda q: q.box(V(-0.25, -0.256, 0.47), V(0.0, -0.24, 0.55), 0.004).cyl(V(0.14, -0.255, 0.51), 0.03, 0.02, axis=Y, seg=12))
    x, y = 1.55, -0.78
    p, d = st('washing_line', 'steel', x, y, (0.62, 0.17), 0.74, lambda q: [q.box(V(e * 0.6 - 0.02, -0.02, 0), V(e * 0.6 + 0.02, 0.02, 0.72), 0) for e in (-1, 1)] + [q.box(V(e * 0.6 - 0.04, -0.17, 0), V(e * 0.6 + 0.04, 0.17, 0.04), 0.01) for e in (-1, 1)] + [q.box(V(-0.6, -0.008, 0.69), V(0.6, 0.008, 0.706), 0), q.box(V(-0.1, -0.1, 0.68), V(0.1, 0.1, 0.74), 0.015)], at=(0, 0, 0.74))
    for u, m in ((-0.36, 'cloth'), (0.36, 'cloth')):
        d(m, lambda q: K.shell(q, lambda a, b: V(u + a, 0.022 + 0.018 * math.sin(a * 28) * (1.2 - b), 0.16 + b * 0.56), lambda a, b: V(u + a, 0.01 + 0.018 * math.sin(a * 28) * (1.2 - b), 0.16 + b * 0.56), (-0.19, 0.19), (0, 1), (12, 3)))
    d('black', lambda q: [q.blob(V(-0.36 + e * 0.06, 0.0, 0.58), (0.022, 0.03, 0.032), seg=8, rings=5) for e in (-1, 1)])
    r = random.Random(4)
    d('c_red', lambda q: [q.blob(V(0.36 + r.uniform(-0.16, 0.16), 0.012, r.uniform(0.22, 0.66)), (0.026, 0.03, 0.026), seg=8, rings=5) for _ in range(9)])
    d('wood', lambda q: [q.box(V(a - 0.008, -0.02, 0.67), V(a + 0.008, 0.035, 0.73), 0) for a in (-0.5, -0.22, 0.22, 0.5)])
    # somebody irons a colleague
    x, y = 1.15, -2.05
    p, d = st('ironing_board', 'c_blue', x, y, (0.5, 0.18), 0.42, lambda q: q.prism([V(-0.5, -0.09, 0.36), V(-0.36, -0.17, 0.36), V(0.44, -0.17, 0.36), V(0.44, 0.17, 0.36), V(-0.36, 0.17, 0.36), V(-0.5, 0.09, 0.36)], Z * 0.05, 0.008), at=(0.33, 0, 0.42))
    d('steel', lambda q: [K.bar(q, V(-0.3, e * 0.1, 0.02), V(0.3, e * 0.1, 0.36), 0.022) for e in (-1, 1)] + [K.bar(q, V(0.3, e * 0.07, 0.02), V(-0.3, e * 0.07, 0.36), 0.022) for e in (-1, 1)] + [q.cyl(V(e * 0.3, 0, 0.02), 0.016, 0.26, axis=Y, seg=8) for e in (-1, 1)])
    d('ghost', lambda q: K.into(q, lambda s: K.loft(s, [[V((rr + 0.03 * math.sin(5 * a)) * math.cos(a) * 0.5 - t, (rr + 0.02 * math.sin(5 * a)) * math.sin(a), zz) for a in (2 * math.pi * j / 20 for j in range(20))] for t, rr, zz in ((0.0, 0.2, 0.412), (0.0, 0.205, 0.425), (0.0, 0.19, 0.44))]), Matrix.Translation(V(-0.12, 0, 0)) @ Matrix.Diagonal((2.6, 0.8, 1, 1))))
    d('black', lambda q: [q.blob(V(-0.27, e * 0.045, 0.441), (0.026, 0.018, 0.006), seg=8, rings=5) for e in (-1, 1)] + [q.blob(V(-0.19, 0, 0.441), (0.012, 0.03, 0.006), seg=8, rings=5)])
    p, d = st('ironing_ghost', 'ghost', x - 0.02, y + 0.5, (0.2, 0.2), 0.66, lambda q: q.cyl(V(0, 0, 0.02), 0.05, 0.035, r2=0.03, seg=10))
    ghost(d, 1.05, (0, 0, 0.03), 0, ((-0.16, -0.14, 0.3), (0.14, -0.28, 0.41)), 'glad', seed=2)
    d('c_red', lambda q: q.prism([V(0.08, -0.38, 0.425), V(0.2, -0.38, 0.425), V(0.2, -0.24, 0.425), V(0.14, -0.2, 0.425), V(0.08, -0.24, 0.425)], Z * 0.05, 0.01).tube([V(0.14, -0.35, 0.47), V(0.14, -0.34, 0.51), V(0.14, -0.26, 0.51), V(0.14, -0.25, 0.47)], [0.012] * 4, seg=6))
    # the electricity: a skeleton on a bicycle, which is why the lights flicker on the hour
    x, y = 3.35, -2.3
    p, d = st('dynamo_bike', 'c_red', x, y, (0.5, 0.17), 0.34, lambda q: q.box(V(-0.5, -0.17, 0), V(0.5, 0.17, 0.045), 0.012).tube([V(-0.28, 0, 0.2), V(-0.02, 0, 0.18), V(0.2, 0, 0.4), V(-0.1, 0, 0.42), V(-0.02, 0, 0.18)], [0.018] * 5, seg=7).tube([V(-0.28, 0, 0.2), V(-0.1, 0, 0.42)], [0.014] * 2, seg=6).tube([V(0.32, 0, 0.2), V(0.18, 0, 0.5)], [0.018] * 2, seg=6).box(V(0.32, -0.12, 0.03), V(0.5, 0.12, 0.34), 0.03), at=(0.41, 0, 0.34))
    for u in (-0.28, 0.24):
        d('rubber', lambda q: K.torus(q, V(u, 0, 0.21), 0.15, 0.016, axis=Y, seg=24, ring=6))
        d('metal', lambda q: [K.bar(q, V(u, 0, 0.21), V(u + math.cos(a) * 0.15, 0, 0.21 + math.sin(a) * 0.15), 0.006) for a in (math.pi * k / 4 for k in range(8))])
    d('black', lambda q: q.blob(V(-0.1, 0, 0.445), (0.075, 0.045, 0.022), seg=12, rings=6).tube([V(0.18, -0.13, 0.52), V(0.19, 0, 0.5), V(0.18, 0.13, 0.52)], [0.013] * 3, seg=6))
    skeleton(d, at_((-0.1, 0, 0.46), 90, 0.86), ((-0.15, -0.3, 0.08), (0.15, -0.3, 0.08)))
    d('lamp', lambda q: q.cyl(V(0.41, -0.125, 0.22), 0.045, 0.012, axis=Y, seg=14))
    d('copper', lambda q: q.tube(*K.flowing([V(0.46, 0.05, 0.3), V(0.58, 0.05, 0.4), V(0.6, 0.05, 0.6), V(0.6, 0.05, 0.86)], 0.016, 4), seg=6))
    # cards, against somebody who can't lose any more weight
    x, y = 3.3, -1.05
    p, d = st('card_table', 'c_green', x, y, (0.3, 0.24), 0.34, lambda q: q.box(V(-0.3, -0.24, 0.29), V(0.3, 0.24, 0.34), 0.012).box(V(-0.26, -0.2, 0), V(-0.21, 0.2, 0.3), 0).box(V(0.21, -0.2, 0), V(0.26, 0.2, 0.3), 0), at=(0, 0.08, 0.34))
    d('paint', lambda q: [q.box(V(-0.2 + 0.09 * j, -0.17 + 0.02 * (j % 2), 0.34), V(-0.14 + 0.09 * j, -0.08 + 0.02 * (j % 2), 0.346), 0) for j in range(5)])
    d('gold', lambda q: [q.cyl(V(0.2 - 0.02 * j, 0.16, 0.35 + 0.011 * j), 0.024, 0.01, seg=10) for j in range(4)])
    p, d = st('card_skeleton', 'wood', x + 0.68, y, (0.2, 0.2), 0.72, lambda q: q.box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.24), 0.015), turn=-90)
    skeleton(d, at_((0, 0, 0.26), 0, 0.92), ((-0.12, -0.24, 0.22), (0.12, -0.26, 0.22)))
    d('paint', lambda q: [q.box(V(-0.06 + 0.035 * j, -0.255, 0.46), V(-0.015 + 0.035 * j, -0.25, 0.54), 0) for j in range(4)])
    d('black', lambda q: q.cyl(V(0, 0, 0.7), 0.13, 0.012, seg=18).cyl(V(0, 0, 0.75), 0.08, 0.1, seg=16))
    p, d = st('card_ghost', 'ghost', x - 0.62, y, (0.2, 0.2), 0.66, lambda q: q.cyl(V(0, 0, 0.02), 0.05, 0.035, r2=0.03, seg=10), turn=90)
    ghost(d, 1.05, (0, 0, 0.03), 0, ((-0.1, -0.2, 0.34), (0.1, -0.2, 0.34)), 'oh', seed=1)
    d('red', lambda q: [q.box(V(-0.075 + 0.035 * j, -0.245, 0.36), V(-0.03 + 0.035 * j, -0.24, 0.44), 0) for j in range(4)])
    # what you can win: a crate of bears
    x, y = 2.3, -3.05
    p, d = st('bear_crate', 'wood', x, y, (0.36, 0.26), 0.52, lambda q: q.box(V(-0.36, -0.26, 0), V(0.36, 0.26, 0.04), 0).box(V(-0.36, -0.26, 0.04), V(0.36, -0.23, 0.26), 0.006).box(V(-0.36, 0.23, 0.04), V(0.36, 0.26, 0.26), 0.006).box(V(-0.36, -0.23, 0.04), V(-0.33, 0.23, 0.26), 0).box(V(0.33, -0.23, 0.04), V(0.36, 0.23, 0.26), 0), at=(0, 0.0, 0.52))
    for u, m in ((-0.2, 'crust'), (0.02, 'pink'), (0.22, 'c_teal')):
        d(m, lambda q: bear(q, V(u, -0.02 if u else 0.04, 0.12), 0.95))
        d('black', lambda q: [q.blob(V(u + e * 0.032, (-0.02 if u else 0.04) - 0.082, 0.372), (0.01,) * 3, seg=6, rings=4) for e in (-1, 1)])
    text(p, 'black', 'PRIJZEN', V(x, y - 0.262, z + GAP + 0.15), -Y, 0.1, 0.004, 0.002)
    # columns that carry the fair
    for x in (-1.72, 1.35, 4.42):
        p, d = st('column', 'concrete', x, -3.33, (0.17, 0.17), AZ0 - 2 * GAP - z, lambda q: q.box(V(-0.15, -0.15, 0), V(0.15, 0.15, AZ0 - 2 * GAP - z), 0.02).box(V(-0.17, -0.17, 0.78), V(0.17, 0.17, AZ0 - 2 * GAP - z), 0.012), at=(0, -0.17, 0.5), n=-Y)
        d('gold', lambda q: K.stripes(q, facing(V(0, -0.151, 0.17), -Y), 0.3, 0.24, 0.1), True)
    # the way it's meant: a sign over the door
    p, d = st('pause_sign', 'wood', 0.35, -3.3, (0.34, 0.17), 0.56, lambda q: q.box(V(-0.34, -0.02, 0.2), V(0.34, 0.03, 0.56), 0.012).box(V(-0.28, -0.015, 0), V(-0.22, 0.025, 0.22), 0).box(V(0.22, -0.015, 0), V(0.28, 0.025, 0.22), 0).box(V(-0.32, -0.17, 0), V(0.32, 0.17, 0.03), 0.01).box(V(-0.1, -0.1, 0.5), V(0.1, 0.1, 0.56), 0.012))
    text(p, 'paint', 'PAUZE', V(0.35, -3.322, z + GAP + 0.36), -Y, 0.16, 0.008, 0.004)


def bear(q, o, k):
    """A plush bear sitting at o, looking to -y, 0.3 high."""
    K.blend(q, [(o + V(0, 0, 0.09) * k, V(0.08, 0.07, 0.085) * k), (o + V(0, -0.015, 0.22) * k, V(0.075, 0.07, 0.068) * k), (o + V(0, -0.075, 0.2) * k, V(0.032, 0.028, 0.026) * k)], 0.042)
    for e in (-1, 1):
        q.blob(o + V(e * 0.06, 0, 0.285) * k, V(0.027, 0.018, 0.027) * k, seg=8, rings=5).blob(o + V(e * 0.07, -0.08, 0.035) * k, V(0.035, 0.06, 0.032) * k, seg=8, rings=5).blob(o + V(e * 0.09, -0.04, 0.13) * k, V(0.026, 0.05, 0.026) * k, seg=8, rings=5)


# ===================================================================== the ground =====================================================================
YA, YB = -1.05, 0.68            # where the front and the back row of slabs meet the middle one


def ground():
    zm = (AZ0 + GZ) / 2
    rows = [(-YY, YA, (X0, -2.2, 0.95, X1)), (YA, YB, (X0, 0.6, X1)), (YB, YY, (X0, -1.6, 1.0, X1))]
    for i, (p, a, b, c, d) in enumerate(S.slabs('ground', rows, AZ0, GZ, lambda a, b, c, d: 'grass' if c > 0.6 and a < 0.9 else 'paving')):
        xm = (a + b) / 2
        if i in (0, 1, 2, 5, 6, 7):
            s = -1 if i < 3 else 1
            scr(p, V(xm - 0.8, s * YY, zm), Y * s, True)
            scr(p, V(xm + 0.8, s * YY, zm), Y * s, False, 0.3)
        if a == X0 or b == X1:
            sx = -1 if a == X0 else 1
            ym = (c + d) / 2
            scr(p, V(sx * X1, ym - 0.4, zm), X * sx, i in (3, 4))
            scr(p, V(sx * X1, ym + 0.4, zm), X * sx, False, 0.45)
        if i in (5, 6):
            q = [Shape(), Shape()]
            r = random.Random(i)
            K.tufts(q[0], [V(r.uniform(a + 0.15, b - 0.15), r.choice((r.uniform(c + 0.05, c + 0.12), r.uniform(d - 0.3, d - 0.1))), GZ) for _ in range(22)], r)
            deco(p, 'grass', q[0])
            q[1].bm.free()
        else:
            jt, pt = Shape(), Shape()
            K.joints(jt, a, b, c, d, GZ, 0.55, 0.28, 0.006, True)
            for _ in range(7):
                k, j = RND.randrange(int((b - a) / 0.55)), RND.randrange(int((d - c) / 0.28))
                sb(pt, a + k * 0.55 + 0.02, a + k * 0.55 + 0.5, c + j * 0.28 + 0.02, c + j * 0.28 + 0.25, GZ - 0.004, GZ + 0.0015)
            decal(deco(p, 'paving_b', pt))
            decal(deco(p, 'concrete_b', jt))
        ed = Shape()        # confetti
        r = random.Random(i + 40)
        for _ in range(9):
            u, v = r.uniform(a + 0.1, b - 0.1), r.uniform(c + 0.1, d - 0.1)
            sb(ed, u, u + 0.045, v, v + 0.045, GZ - 0.002, GZ + 0.004)
        if i < 5:
            decal(deco(p, ('gond_b', 'bulb_b', 'pink', 'gond_b', 'pink')[i], ed))
        else:
            ed.bm.free()


# ===================================================================== the Ferris wheel =====================================================================
RP, ZB = 2.1, GZ + GAP + 0.2      # where the gondolas hang, and the top of the platform


def on_wheel(r, a, y=0.0):
    return V(WX + r * math.cos(a * D2R), WY + y, WZ + r * math.sin(a * D2R))


def arc(r0, r1, a0, a1, n, y):
    return [on_wheel(r1, a0 + (a1 - a0) * k / n, y) for k in range(n + 1)] + [on_wheel(r0, a1 - (a1 - a0) * k / n, y) for k in range(n + 1)]


def wheel():
    b = part('wheel_deck', 'deck', solid(V(WX - 1.5, WY - 1.15, GZ + GAP), V(WX + 1.5, WY + 1.15, ZB), lambda q: q.box(V(WX - 1.5, WY - 1.15, GZ + GAP), V(WX + 1.5, WY + 1.15, ZB), 0.02)))
    for u, v in ((-0.8, -0.6), (0.9, -0.6), (-0.8, 0.6), (0.9, 0.6)):
        anchor(S.at(WX + u, WY + v), V(WX + u, WY + v, GZ), Z, 0.0 if u * v < 0 else 0.3)
    scr(b, V(WX, WY - 0.2, ZB), Z, True)
    scr(b, V(WX, WY + 0.5, ZB), Z, False, 0.3)
    j = Shape()
    K.joints(j, WX - 1.48, WX + 1.48, WY - 1.13, WY + 1.13, ZB, 1.0, 0.16, 0.007, True)
    decal(deco(b, 'leather', j))
    st = Shape()
    for k in range(2):
        sb(st, WX - 0.45, WX + 0.45, WY - 1.15 - 0.16 * (2 - k), WY - 1.14, GZ + 0.004, GZ + 0.066 * (k + 1), 0.006)
    deco(b, 'deck', st)
    bulbs(b, [V(WX - 1.4 + 0.2 * k, WY - 1.15, GZ + 0.11) for k in range(15) if abs(k - 7) > 2.5], ('lamp', 'bulb_r'), 0.026)
    # the axle, with a flange on either side for the quarters of the rims
    f = Fine()
    f.cyl(V(WX, WY, WZ), 0.13, 1.5, axis=Y, seg=20)
    for s in (-1, 1):
        f.cyl(V(WX, WY + s * 0.42, WZ), 0.66, 0.12, axis=Y, seg=40)
    ax = part('axle', 'gold', f, bev=0.01)
    for s in (-1, 1):
        rim_side(ax, s)
        legs(b, s)
    who = ('couple', 'ghosts', 'cat', 'duck', 'granny', 'mice', 'skeleton', 'kids')
    for k in range(8):
        gondola(22.5 + 45 * k, ('gond_a', 'gond_b', 'gond_c', 'gond_d')[k % 4], who[k])
    # the operator, with a lever that has two positions: on, and long lunch
    x, y = WX - 0.74, WY - 0.97
    p, d = stand('controls', 'steel', x, y, (0.17, 0.17), 0.4, lambda q: q.box(V(-0.15, -0.13, 0), V(0.15, 0.13, 0.4), 0.02), b, ZB, turn=0)
    d('red', lambda q: q.cyl(V(0.06, 0, 0.42), 0.035, 0.04, seg=12))
    d('black', lambda q: q.tube([V(-0.07, 0, 0.4), V(-0.1, -0.03, 0.56)], [0.012, 0.012], seg=6).blob(V(-0.1, -0.03, 0.57), (0.028,) * 3, seg=8, rings=5))
    folk('operator', 'c_green', 'navy', x + 0.36, y, 20, 0.68, 'hair_c', 'short', ((-0.17, -0.2, 0.42), (0.18, -0.02, 0.36)), cap('c_green'), b, ZB)


def cap(m):
    """A flat cap for somebody of folk()'s size."""
    def on(p, k):
        deco(p, m, Shape().blob(V(0, 0.005, 0.7) * k, (0.098 * k, 0.1 * k, 0.045 * k), seg=14, rings=7).blob(V(0, -0.08, 0.69) * k, (0.065 * k, 0.05 * k, 0.012 * k), seg=10, rings=5))
    return on


def rim_side(ax, s):
    """One rim: four quarters, each with two spokes and a piece of the disc in the middle that hides its screw."""
    side = 'front' if s < 0 else 'back'
    ya, yb = s * 0.487, s * 0.627
    for k in range(4):
        a0, a1 = 90 * k + 0.25, 90 * k + 89.75
        f = Fine()
        for r0, r1, y0, y1, n, a, z in ((0.2, 0.68, ya, yb, 9, a0, a1), (2.0, 2.2, s * 0.5, yb, 12, a0, a1)):
            f.px.prism(arc(r0, r1, a, z, 4, y0), Y * (y1 - y0))
            f.look(lambda q: q.prism(arc(r0, r1, a, z, n, y0), Y * (y1 - y0), 0.008))

        def frame(q):
            q.prism(arc(1.33, 1.4, a0, a1, 9, s * 0.53), Y * s * 0.06)
            for u in (22.5, 67.5):
                K.bar(q, on_wheel(0.6, 90 * k + u, s * 0.56), on_wheel(2.05, 90 * k + u, s * 0.56), 0.075, 0.08)
            for u, w in ((22.5, 0.2), (22.5, 44.8), (67.5, 45.2), (67.5, 89.8)):
                K.bar(q, on_wheel(1.37, 90 * k + u, s * 0.56), on_wheel(2.05, 90 * k + w, s * 0.56), 0.035, 0.035)
        f.look(frame)
        for u in (22.5, 67.5):
            K.bar(f.px, on_wheel(0.72, 90 * k + u, s * 0.56), on_wheel(1.98, 90 * k + u, s * 0.56), 0.075, 0.1)
        p = part(f'rim_{side}', 'wheel', f)
        anchor(ax, on_wheel(0.45, 90 * k + 45, s * 0.48), Y * s)
        scr(p, on_wheel(2.1, 90 * k + 45, yb), Y * s, True)
        scr(p, on_wheel(2.1, 90 * k + 8, yb), Y * s, False, 0.2)
        q = Shape()         # a coloured band along the rim
        q.prism(arc(2.165, 2.215, a0, a1, 14, s * 0.51), Y * s * 0.125)
        q.prism(arc(0.62, 0.7, a0, a1, 8, s * 0.5), Y * s * 0.135)
        for j in range(4):      # rays round the hub
            u = 90 * k + 22.5 * j + 11.25
            q.prism([on_wheel(0.36, u, s * 0.625), on_wheel(0.6, u - 4.5, s * 0.625), on_wheel(0.6, u + 4.5, s * 0.625)], Y * s * 0.008)
        deco(p, 'wheel_b', q)
        if s < 0:
            bulbs(p, [on_wheel(2.08, 90 * k + 90 * (j + 0.5) / 12, yb) for j in range(12) if j not in (0, 1, 5, 6)] + [on_wheel(0.8 + 0.23 * j, 90 * k + u, s * 0.6) for u in (22.5, 67.5) for j in range(5)], ('lamp', 'bulb_r'), 0.034)
        else:
            bulbs(p, [on_wheel(2.08, 90 * k + 90 * (j + 0.5) / 12, yb) for j in range(12) if j not in (0, 1, 5, 6)], ('lamp',), 0.034)


def legs(b, s):
    side = 'front' if s < 0 else 'back'
    top, yl = V(WX, WY + s * 0.84, WZ), s * 0.84
    feet = [V(WX + e * 1.15, WY + yl, ZB + GAP) for e in (-1, 1)]
    f = Fine()
    f.cyl(top, 0.32, 0.16, axis=Y, seg=28)
    for e, o in zip((-1, 1), feet):
        f.box(o - V(0.2, 0.17, 0), o + V(0.2, 0.17, 0.16), 0.02)
        d = (top - o).normalized()
        K.bar(f.px, o + d * 0.17, top - d * 0.33, 0.12, 0.15)
        f.look(lambda q: K.bar(q, o + d * 0.1, top - d * 0.25, 0.13, 0.16, bev=0.012))
    zc = 3.0
    w = 1.15 * (WZ - zc) / (WZ - ZB)
    f.look(lambda q: K.bar(q, V(WX - w, WY + yl, zc), V(WX + w, WY + yl, zc), 0.1, 0.1))
    f.px.box(V(WX - w + 0.08, WY + yl - 0.05, zc - 0.05), V(WX + w - 0.08, WY + yl + 0.05, zc + 0.05), 0)
    f.cyl(V(WX, WY + yl, zc), 0.19, 0.16, axis=Y, seg=20)
    p = part(f'legs_{side}', 'wheel_b', f)
    for e, o in zip((-1, 1), feet):
        anchor(b, o - Z * GAP, Z, 0.0 if e < 0 else 0.25)
    n = Y * s
    d = (top - feet[1]).normalized()
    scr(p, feet[1] + d * 0.62 + n * 0.075, n, True)
    bulbs(p, [o + d2 * t + n * 0.085 for o in feet for d2 in ((top - o).normalized(),) for t in (0.95, 1.2, 1.45, 1.7, 1.95, 2.2, 2.45, 2.7)], ('lamp',), 0.028)
    # what goes over the bearing: a star
    c = Fine()
    c.cyl(top + n * (0.08 + GAP + 0.08), 0.42, 0.16, axis=Y, seg=32, bev=0.02)
    h = part(f'hub_{side}', 'gold', c)
    anchor(p, top + n * 0.08, n)
    scr(h, top + n * (0.24 + GAP), n, True)
    q = Shape()
    o = top + n * (0.24 + GAP)
    q.prism([o + V(math.cos(a) * r, 0, math.sin(a) * r) for a, r in ((math.pi * k / 8, 0.38 if k % 2 == 0 else 0.23) for k in range(16))], n * 0.02)
    deco(h, 'wheel_b', q)
    bulbs(h, [o + V(math.cos(a) * 0.35, 0, math.sin(a) * 0.35) for a in (math.pi * (k + 0.5) / 4 for k in range(8))], ('lamp', 'bulb_r'), 0.03)
    if s < 0:       # its name, over the crossbar
        z = zc
        y0 = WY + yl - 0.08 - GAP
        t = part('wheel_sign', 'spook_b', solid(V(WX - 0.62, y0 - 0.13, z - 0.19), V(WX + 0.62, y0, z + 0.19), lambda q: q.box(V(WX - 0.62, y0 - 0.13, z - 0.19), V(WX + 0.62, y0, z + 0.19), 0.03)))
        anchor(p, V(WX, y0 + GAP, z), -Y)
        for e in (-1, 1):
            scr(t, V(WX + e * 0.47, y0 - 0.13, z + 0.0), -Y, e < 0, 0 if e < 0 else 0.3)
        deco(t, 'neon_p', K.letters(Shape(), 'REUZENRAD', facing(V(WX, y0 - 0.13, z), -Y), 0.15, 0.02, 0.004, 1.04))
        bulbs(t, [V(WX - 0.56 + 0.14 * k, y0 - 0.135, z + e * 0.16) for k in range(9) for e in (-1, 1)], ('lamp',), 0.02)


def gondola(a, m, who):
    """A gondola with its passengers, and a parasol of a roof that hides what holds it up."""
    c = on_wheel(RP, a)
    P = lambda x, y, z: c + V(x, y, z)
    f = Fine()
    f.px.box(P(-0.35, -0.33, -0.76), P(0.35, 0.33, -0.4), 0).cyl(P(0, 0, 0.02), 0.17, 0.05, seg=14)
    f.look(lambda q: K.hoop(q, [(0.2, -0.78), (0.3, -0.75), (0.365, -0.6), (0.38, -0.42), (0.35, -0.42), (0.33, -0.6), (0.2, -0.7)], c, seg=28))
    f.look(lambda q: q.cyl(P(0, 0, -0.73), 0.26, 0.06, seg=20))
    p = part('gondola', m, f)
    t = Shape().cyl(P(0, 0, -0.33), 0.022, 0.72, seg=10).cyl(P(0, 0, 0.02), 0.17, 0.05, seg=18).cyl(P(0, 0, -0.06), 0.028, 0.98, axis=Y, seg=10)
    deco(p, 'metal', t)
    q = Shape()
    K.hoop(q, [(0.375, -0.43), (0.392, -0.43), (0.392, -0.395), (0.345, -0.395), (0.345, -0.43)], c, seg=28)
    deco(p, 'canvas_b', q)
    out = 1 if a < 90 else -1       # low on the ghost train's side: the inside
    scr(p, P(out * 0.355, 0, -0.57), X * out, True)
    d = lambda mt, fn: deco(p, mt, K.place(fn_shape(fn), Matrix.Translation(c + V(0, 0, -0.68))))
    sit = lambda x, turn, coat, **k: K.human(B, p, at_(c + V(x, 0.02, -0.58), turn, 0.76), coat, legs=None, **k)
    if who == 'couple':
        sit(-0.17, 24, 'c_red', hair='hair_b', style='long', arms=((-0.12, -0.17, 0.2), (0.16, -0.14, 0.2)))
        sit(0.17, -24, 'c_blue', hair='hair', arms=((-0.2, -0.1, 0.24), (0.12, -0.18, 0.2)))
    elif who == 'ghosts':
        ghost(d, 0.8, (-0.18, 0, 0.02), 14, ((-0.24, -0.03, 0.5), (0.2, -0.1, 0.3)), 'glad')
        ghost(d, 0.8, (0.18, 0, 0.0), -10, ((-0.2, -0.1, 0.3), (0.24, -0.03, 0.52)), 'oh', seed=2)
    elif who == 'cat':
        d('cat', lambda q: [K.blend(q, [(V(-0.17, 0.02, 0.16), (0.1, 0.1, 0.16)), (V(-0.17, -0.03, 0.36), (0.085, 0.078, 0.072))], 0.03)] + [q.cyl(V(-0.17 + e * 0.05, -0.02, 0.435), 0.03, 0.06, axis=V(e * 0.25, 0, 1), r2=0.003, seg=6) for e in (-1, 1)])
        d('paint', lambda q: [q.blob(V(-0.17 + e * 0.032, -0.1, 0.375), (0.016, 0.01, 0.018), seg=7, rings=5) for e in (-1, 1)])
        d('black', lambda q: [q.blob(V(-0.17 + e * 0.032, -0.108, 0.375), (0.006, 0.006, 0.015), seg=6, rings=4) for e in (-1, 1)])
        sit(0.17, -10, 'c_plum', hair='hair_c', style='bun', arms=((-0.2, -0.12, 0.26), (0.12, -0.18, 0.2)))
    elif who == 'duck':
        duck(d, 1.25, (0, -0.1, 0.12), turn=12)
    elif who == 'granny':
        sit(-0.17, 14, 'c_teal', hair='hair_c', style='bun', arms=((-0.05, -0.24, 0.22), (0.1, -0.24, 0.22)))
        d('c_yellow', lambda q: q.box(V(-0.26, -0.27, 0.12), V(-0.1, -0.245, 0.3), 0.006))
        sit(0.17, -6, 'c_green', hair=None, arms=((-0.12, -0.17, 0.18), (0.12, -0.17, 0.18)), nod=26)
    elif who == 'mice':
        for x, t, sc in ((-0.18, 24, 'c_red'), (0.17, -20, 'c_blue')):
            mouse(d, 0.95, (x, 0.02, 0.06), t, sc)
        d('bulb_r', lambda q: q.blob(V(0.0, 0.1, 0.62), (0.075, 0.075, 0.09), seg=10, rings=7).cyl(V(0, 0.08, 0.4), 0.004, 0.36, seg=4))
    elif who == 'skeleton':
        skeleton(d, at_((-0.15, 0.03, 0.1), 16, 0.8), ((-0.24, -0.06, 0.42), (0.12, -0.2, 0.2)), False)
        ghost(d, 0.76, (0.19, 0, 0.02), -12, seed=3)
    else:
        sit(-0.17, 14, 'c_yellow', hair='hair_b', style='short', arms=((-0.2, -0.05, 0.46), (0.2, -0.05, 0.46)), skin='skin')
        sit(0.17, -14, 'c_red', hair='hair', style='bun', arms=((-0.2, -0.05, 0.46), (0.2, -0.05, 0.46)), skin='skin_b')
    # the roof
    f = Fine()
    f.px.box(P(-0.33, -0.33, 0.052), P(0.33, 0.33, 0.2), 0)
    f.look(lambda q: K.turned(q, [(0.0, 0.052), (0.42, 0.052), (0.435, 0.075), (0.3, 0.15), (0.12, 0.2), (0.0, 0.2)], c, seg=24))
    r = part('gondola_roof', m, f)
    anchor(p, P(0, 0, 0.045), Z)
    scr(r, P(0, 0, 0.2), Z, True)
    q = Shape()
    for k in range(6):
        b0 = 60 * k
        K.skin(q, lambda t, u: (c + V(math.cos(t * D2R) * u, math.sin(t * D2R) * u, 0.075 + (0.435 - u) * 0.556 if u > 0.3 else 0.15 + (0.3 - u) * 0.278), Z), (b0, b0 + 30), (0.14, 0.43), (2, 3), 0.004)
    decal(deco(r, 'canvas_b', q))


def fn_shape(fn):
    q = Shape()
    fn(q)
    return q


# ===================================================================== the carousel =====================================================================
ZC = GZ + 0.22                  # its floor
ZF = ZC + 1.42                  # the underside of its frame
CR = 1.72


def on_carousel(r, a, z=0.0):
    return V(CX + r * math.cos(a * D2R), CY + r * math.sin(a * D2R), z)


def sector(f, r0, r1, a0, a1, z0, z1, n=12, bev=0.012):
    out = [on_carousel(r1, a0 + (a1 - a0) * k / n, z0) for k in range(n + 1)] + ([on_carousel(r0, a1 - (a1 - a0) * k / n, z0) for k in range(n + 1)] if r0 else [V(CX, CY, z0)])
    co = [on_carousel(r1, a0 + (a1 - a0) * k / 4, z0) for k in range(5)] + ([on_carousel(r0, a1 - (a1 - a0) * k / 4, z0) for k in range(5)] if r0 else [V(CX, CY, z0)])
    f.px.prism(co, Z * (z1 - z0))
    f.look(lambda q: q.prism(out, Z * (z1 - z0), bev))


def mount(kind, a, rider=None):
    """An animal on a pole, looking along the way the carousel turns."""
    o = on_carousel(1.12, a, ZC + GAP)
    up = 0.14 if int(a / 60) % 2 else 0.24
    h = {'horse': 0.5, 'horse_b': 0.5, 'pig': 0.42, 'duck': 0.36, 'snail': 0.2, 'hare': 0.4}[kind] + up
    back = {'horse': 0.22, 'horse_b': 0.22, 'pig': 0.2, 'duck': 0.24, 'snail': -0.12, 'hare': 0.24}[kind]
    m = 'horse' if kind == 'horse' else kind
    p, d = K.thing(B, f'carousel_{kind.split("_")[0]}', m, o, (0.17, 0.33), h, lambda q: animal(q, kind, up), floor_of(a), a + 180, 0.0, (0, back, h), Z, GAP)
    W = lambda x, y, z: V(x, y, z + up)
    d('gold', lambda q: q.cyl(V(0, 0, 0.02), 0.09, 0.04, seg=16).cyl(V(0, 0, (ZF - ZC - 2 * GAP) / 2), 0.021, ZF - ZC - 2 * GAP, seg=8).blob(V(0, 0, h + 0.5), (0.035,) * 3, seg=8, rings=5))
    if kind.startswith('horse'):
        mane = 'wheel_b' if kind == 'horse' else 'gold'
        d(mane, lambda q: [q.blob(W(0, -0.13 - 0.026 * k, 0.45 + 0.052 * k), (0.02, 0.045, 0.045), seg=7, rings=5) for k in range(5)] + [q.tube(*K.flowing([W(0, 0.27, 0.42), W(0, 0.38, 0.4), W(0, 0.42, 0.24)], [0.03, 0.045, 0.01], 3), seg=7)])
        d('gond_c' if kind == 'horse' else 'gond_a', lambda q: K.skin(q, lambda u, t: (W(0.118 * math.sin(t * D2R), u, 0.37 + 0.122 * math.cos(t * D2R)), V(math.sin(t * D2R), 0, math.cos(t * D2R))), (-0.09, 0.13), (-88, 88), (2, 12), 0.008))
        d('black', lambda q: [q.blob(W(e * 0.044, -0.3, 0.69), (0.01, 0.014, 0.014), seg=6, rings=4) for e in (-1, 1)] + [q.blob(W(e * 0.07, y, z), (0.028, 0.034, 0.024), seg=7, rings=4) for e, y, z in ((-1, -0.33, 0.24), (1, -0.28, 0.19), (-1, 0.33, 0.13), (1, 0.29, 0.09))])
        d('gold', lambda q: K.torus(q, W(0, -0.335, 0.64), 0.052, 0.009, axis=V(0, -1, -0.4), seg=12, ring=5))
    elif kind == 'pig':
        d('pig', lambda q: [q.tube([W(e * 0.07, yy, 0.2), W(e * 0.075, yy - 0.03, 0.08)], [0.042, 0.03], seg=7) for e in (-1, 1) for yy in (-0.12, 0.14)] + [q.cyl(W(0, -0.375, 0.32), 0.05, 0.05, axis=Y, seg=14), q.tube(*K.flowing([W(0, 0.28, 0.34), W(0.03, 0.33, 0.38), W(-0.02, 0.35, 0.36), W(0.01, 0.37, 0.41)], 0.012, 3), seg=5)] + [q.cyl(W(e * 0.07, -0.24, 0.46), 0.04, 0.05, axis=V(e * 0.5, -0.3, 1), r2=0.004, seg=7) for e in (-1, 1)])
        d('black', lambda q: [q.blob(W(e * 0.055, -0.325, 0.385), (0.012,) * 3, seg=6, rings=4) for e in (-1, 1)] + [q.blob(W(e * 0.018, -0.4, 0.322), (0.009, 0.006, 0.013), seg=6, rings=4) for e in (-1, 1)])
        d('gond_b', lambda q: K.hoop(q, [(0.137, -0.05), (0.15, -0.05), (0.15, 0.05), (0.137, 0.05)], W(0, 0.0, 0.3), axis=Y, seg=20))
    elif kind == 'duck':
        duck(d, 1.0, (0, -0.02, up), turn=0)
        d('gond_d', lambda q: K.hoop(q, [(0.085, 0), (0.108, 0), (0.108, 0.04), (0.085, 0.04)], W(0, -0.07, 0.205), seg=18))
    elif kind == 'snail':
        snail(d, 1.35, (0, 0.02, up), 0, line='canvas_b')
    else:
        d('hare', lambda q: [q.tube([W(e * 0.035, -0.17, 0.55), W(e * 0.05, -0.13, 0.68), W(e * 0.06, -0.08, 0.8)], [0.022, 0.032, 0.01], seg=7) for e in (-1, 1)] + [q.tube([W(e * 0.06, -0.12, 0.2), W(e * 0.065, -0.3, 0.13)], [0.035, 0.024], seg=7) for e in (-1, 1)] + [q.tube([W(e * 0.09, 0.17, 0.2), W(e * 0.095, 0.3, 0.08)], [0.06, 0.028], seg=7) for e in (-1, 1)])
        d('white', lambda q: q.blob(W(0, 0.27, 0.3), (0.05,) * 3, seg=9, rings=6))
        d('black', lambda q: [q.blob(W(e * 0.05, -0.27, 0.5), (0.013,) * 3, seg=6, rings=4) for e in (-1, 1)] + [q.blob(W(0, -0.31, 0.46), (0.012,) * 3, seg=6, rings=4)])
        d('gond_c', lambda q: K.hoop(q, [(0.125, -0.05), (0.137, -0.05), (0.137, 0.05), (0.125, 0.05)], W(0, 0.02, 0.28), axis=Y, seg=20))
    if rider:
        coat, hair, style, skin = rider
        t = a + 180
        q = at_(o, t, 1) @ V(0, 0.02, h - 0.02)
        fr = at_(q, t, 0.64)
        K.human(B, p, fr, coat, legs='down', lean=2, hair=hair, style=style, skin=skin, arms=((-0.05, -0.2, 0.3), (0.05, -0.2, 0.36)))


def animal(q, kind, up):
    """The body of a mount, in its own colour; the snail and the duck are drawn by the kit."""
    W = lambda x, y, z: V(x, y, z + up)
    if kind.startswith('horse'):
        K.blend(q, [(W(0, 0.12, 0.37), (0.115, 0.16, 0.115)), (W(0, -0.06, 0.37), (0.105, 0.15, 0.11)), (W(0, -0.19, 0.5), (0.055, 0.075, 0.13)), (W(0, -0.24, 0.62), (0.05, 0.075, 0.07)), (W(0, -0.34, 0.63), (0.042, 0.075, 0.045))], 0.04)
        for e, a, b, c in ((-1, -0.13, -0.27, -0.33), (1, -0.13, -0.22, -0.28), (-1, 0.2, 0.26, 0.33), (1, 0.2, 0.2, 0.29)):
            hz = 0.05 if e > 0 else 0.0
            q.tube([W(e * 0.055, a, 0.33), W(e * 0.065, b, (0.24 if a < 0 else 0.22) - hz), W(e * 0.07, c, (0.25 if a < 0 else 0.13) - hz)], [0.045, 0.03, 0.022], seg=7)
        for e in (-1, 1):
            q.cyl(W(e * 0.03, -0.21, 0.71), 0.018, 0.06, r2=0.003, seg=6)
    elif kind == 'pig':
        K.blend(q, [(W(0, 0.05, 0.3), (0.135, 0.2, 0.13)), (W(0, -0.22, 0.34), (0.1, 0.11, 0.1))], 0.04)
    elif kind == 'hare':
        K.blend(q, [(W(0, 0.1, 0.28), (0.12, 0.17, 0.12)), (W(0, -0.1, 0.36), (0.09, 0.12, 0.12)), (W(0, -0.2, 0.5), (0.075, 0.095, 0.08))], 0.04)
    else:
        q.cyl(V(0, 0, up / 2 + 0.03), 0.045, up + 0.04, seg=10)


floors = []


def floor_of(a):
    return floors[int((a % 360) // 120)]


def carousel():
    for k in range(3):
        a0, a1 = 120 * k + 0.25, 120 * k + 119.75
        f = Fine()
        sector(f, 0, 1.62, a0, a1, GZ + GAP, ZC, 18)
        p = part('carousel_floor', 'deck', f)
        floors.append(p)
        o = on_carousel(1.0, 120 * k + 60, GZ)
        anchor(S.at(o.x, o.y), o, Z)
        for u, mc in ((60, 0), (9, 0.3)):
            scr(p, on_carousel(1.36, 120 * k + u, ZC), Z, not mc, mc)
        q = Shape()
        K.shell(q, lambda a, z: on_carousel(1.632, a, z), lambda a, z: on_carousel(1.61, a, z), (a0, a1), (GZ + 0.03, ZC - 0.02), (18, 1))
        deco(p, 'wheel_b', q)
        bulbs(p, [on_carousel(1.635, 120 * k + 8 * (j + 0.5), GZ + 0.125) for j in range(15)], ('lamp', 'bulb_b'), 0.026)
        anchor(p, on_carousel(0.36, 120 * k + 60, ZC), Z)
    c = part('carousel_core', 'gold', Fine().cyl(V(CX, CY, ZC + GAP + 0.075), 0.68, 0.15, seg=36, bev=0.015))
    zt = ZC + GAP + 0.15
    anchor(c, V(CX, CY, zt), Z)
    # the organ, and the octopus who plays it because nobody else has enough arms
    p, d = K.thing(B, 'octopus', 'octo', V(CX, CY, zt + GAP), (0.27, 0.27), 0.86, lambda q: K.blend(q, [(V(0, 0.02, 0.62), (0.16, 0.16, 0.19)), (V(0, 0.0, 0.42), (0.13, 0.13, 0.1))], 0.04), None, 0, 0, (0, 0.03, 0.86), Z, GAP)
    r = random.Random(2)
    d('octo', lambda q: [q.tube(*K.flowing([V(math.cos(a) * 0.08, math.sin(a) * 0.08, 0.4), V(math.cos(a) * 0.22, math.sin(a) * 0.22, 0.37 + 0.06 * (j % 2)), V(math.cos(a) * 0.31, math.sin(a) * 0.31, 0.24 + 0.05 * (j % 3)), V(math.cos(a + 0.3) * 0.3, math.sin(a + 0.3) * 0.3, 0.33 + 0.04 * (j % 2))], [0.055, 0.045, 0.032, 0.012], 3), seg=7) for j, a in enumerate(2 * math.pi * (j + 0.3) / 8 for j in range(8))])
    d('paint', lambda q: [q.blob(V(e * 0.07, -0.125, 0.62), (0.042, 0.03, 0.05), seg=10, rings=7) for e in (-1, 1)] + [K.torus(q, V(0, 0.0, 0.24), 0.3, 0.028, seg=30, ring=6)])
    d('black', lambda q: [q.blob(V(e * 0.066, -0.152, 0.615), (0.018, 0.01, 0.026), seg=8, rings=5) for e in (-1, 1)] + [q.box(V(math.cos(a) * 0.3 - 0.012, math.sin(a) * 0.3 - 0.012, 0.25), V(math.cos(a) * 0.3 + 0.012, math.sin(a) * 0.3 + 0.012, 0.28), 0) for a in (2 * math.pi * j / 24 for j in range(24))] + [q.cyl(V(0.02, 0.03, 0.82), 0.105, 0.012, seg=16), q.cyl(V(0.02, 0.03, 0.87), 0.065, 0.1, seg=14)])
    d('wood', lambda q: K.hoop(q, [(0.24, 0), (0.32, 0), (0.33, 0.23), (0.25, 0.23)], V(0, 0, 0), seg=26))
    # the drum round them, in two halves, with mirrors
    zf = ZF - GAP
    for s, a0 in ((-1, 90), (1, 270)):
        f = Fine()
        K.shell(f, lambda a, z: on_carousel(0.62, a, z), lambda a, z: on_carousel(0.47, a, z), (a0 + 0.6, a0 + 179.4), (zt + GAP, zf), (20, 1), (8, 1))
        p = part('drum', 'canvas_b', f)
        anchor(p, on_carousel(0.545, a0 + 90, zf), Z)
        scr(p, on_carousel(0.62, a0 + 90, zt + 0.72), X * s, True)
        mi, go = Shape(), Shape()
        for k in range(4):
            u = a0 + 22.5 + 45 * k
            if k in (0, 3):
                K.skin(mi, lambda t, z: (on_carousel(0.62, t, z), on_carousel(1, t) - V(CX, CY, 0)), (u - 13, u + 13), (zt + 0.3, zt + 0.95), (4, 1), 0.006)
            for t in (u - 17, u + 17):
                K.bar(go, on_carousel(0.625, t, zt + 0.22), on_carousel(0.625, t, zt + 1.03), 0.03, 0.02, side=Z.cross(on_carousel(1, t) - V(CX, CY, 0)))
        for z in (zt + 0.12, zt + 1.12):
            K.shell(go, lambda a, w: on_carousel(0.645, a, w), lambda a, w: on_carousel(0.62, a, w), (a0 + 0.8, a0 + 179.2), (z - 0.03, z + 0.03), (20, 1))
        decal(deco(p, 'water', mi))
        deco(p, 'gold', go)
    # the frame that carries the canvas, with a mast in the middle
    f = Fine()
    f.cyl(V(CX, CY, ZF + 0.07), 0.76, 0.14, seg=32)
    zm = ZF + 0.79
    f.cyl(V(CX, CY, (ZF + 0.13 + zm) / 2), 0.165, zm - ZF - 0.13, seg=16)
    f.look(lambda q: K.hoop(q, [(1.5, ZF), (1.62, ZF), (1.62, ZF + 0.08), (1.5, ZF + 0.08)], V(CX, CY, 0), seg=48))
    for k in range(6):
        f.look(lambda q: K.bar(q, on_carousel(0.7, 60 * k + 30, ZF + 0.05), on_carousel(1.55, 60 * k + 30, ZF + 0.05), 0.07, 0.07, side=Z))
        K.bar(f.px, on_carousel(0.77, 60 * k + 30, ZF + 0.05), on_carousel(1.6, 60 * k + 30, ZF + 0.05), 0.07, 0.07, side=Z)
    fr = part('carousel_frame', 'wood', f, bev=0.008)
    scr(fr, on_carousel(0.46, 60, ZF + 0.14), Z, True)
    scr(fr, on_carousel(0.46, 240, ZF + 0.14), Z, False, 0.3)
    # the canvas: six pieces, with scallops
    zc = lambda r: ZF + 0.17 + (CR - r) * 0.36
    for k in range(6):
        a0, a1 = 60 * k + 0.4, 60 * k + 59.6
        f = Fine()
        K.shell(f, lambda a, r: on_carousel(r, a, zc(r)), lambda a, r: on_carousel(r, a, zc(r) - 0.06), (a0, a1), (0.215, CR), (12, 3), (4, 1))
        f.look(lambda q: K.shell(q, lambda a, w: on_carousel(CR + 0.004, a, zc(CR) + 0.01 - w * (0.1 + 0.075 * abs(math.sin((a - 60 * k) * D2R * 12 / 2)))), lambda a, w: on_carousel(CR - 0.018, a, zc(CR) + 0.01 - w * (0.1 + 0.075 * abs(math.sin((a - 60 * k) * D2R * 12 / 2)))), (a0, a1), (0, 1), (24, 1)))
        p = part('carousel_canvas', 'canvas_a' if k % 2 else 'canvas_b', f)
        n = lambda a: (on_carousel(0.36, a) - V(CX, CY, 0) + Z).normalized()
        for u, r, mc in ((30, 0.95, 0), (13, 1.42, 0.25), (47, 1.42, 0.45)):
            scr(p, on_carousel(r, 60 * k + u, zc(r)), n(60 * k + u), not mc, mc)
        q = Shape()
        K.skin(q, lambda a, r: (on_carousel(r, a, zc(r)), n(a)), (a0, a1), (CR - 0.1, CR - 0.04), (12, 1), 0.004)
        decal(deco(p, 'gold', q))
        bulbs(p, [on_carousel(CR + 0.012, 60 * k + 7.5 * (j + 0.5), zc(CR) - 0.045) for j in range(8)], ('lamp', 'bulb_r'), 0.027)
    # the crown
    zk = zm + GAP
    p = part('carousel_crown', 'gold', Fine().cyl(V(CX, CY, zk + 0.075), 0.33, 0.15, seg=32, bev=0.02))
    anchor(fr, V(CX, CY, zm), Z)
    scr(p, V(CX, CY, zk + 0.15), Z, True)
    q = Shape()
    for k in range(8):
        a = 45 * k
        q.cyl(on_carousel(0.29, a, zk + 0.2), 0.035, 0.13, r2=0.005, seg=8).blob(on_carousel(0.29, a, zk + 0.28), (0.026,) * 3, seg=8, rings=5)
    deco(p, 'gold', q)
    deco(p, 'wine', Shape().cyl(V(CX, CY, zk + 0.151), 0.262, 0.008, seg=28))      # velvet: bare gold would mirror the sky
    bulbs(p, [on_carousel(0.335, 22.5 * k, zk + 0.075) for k in range(16)], ('bulb_r', 'lamp'), 0.026)
    # six animals
    for kind, a, rider in (('horse', 30, ('c_blue', 'hair_b', 'short', 'skin')), ('snail', 90, None), ('horse_b', 150, ('c_red', 'hair', 'long', 'skin')), ('duck', 210, None), ('pig', 270, ('c_plum', 'hair_c', 'bun', 'skin')), ('hare', 330, None)):
        mount(kind, a, rider)


# ===================================================================== the ghost train =====================================================================
GX0, GX1, GXM = 1.27, 4.47, 2.87        # its walls, and the seam between its halves
GY0, GY1 = 1.02, 3.42
GF = GZ + 0.16                          # its floor
GW = GF + 1.62                          # the top of its walls
GR = GW + GAP + 0.15                    # its roof


def ghost_train():
    fl = []
    for a, b in ((GX0, GXM - G), (GXM + G, GX1)):
        p = part('ghost_floor', 'spook_b', bx(a, b, GY0, GY1, GZ + GAP, GF), bev=0.015)
        anchor(S.at(b - 0.6, 2.2), V((a + b) / 2, 2.2, GZ), Z)
        fl.append(p)
    # rails, in through the left door and out through the right one
    for i, (p, sg) in enumerate(((fl[0], 1), (fl[1], -1))):
        q = Shape()
        x = (GX0 + 0.58, GX1 - 0.58)[i]
        for e in (-0.13, 0.13):
            pts = [V(x + e, GY0, GF + 0.012), V(x + e, 1.7, GF + 0.012), V(x + sg * 0.12 + e * 0.7, 2.1 - sg * e * 0.4, GF + 0.012), V(x + sg * 0.5, 2.36 - sg * e, GF + 0.012), V(GXM - sg * 0.01, 2.4 - sg * e, GF + 0.012)]
            q.tube(*K.flowing(pts, 0.013, 4), seg=5)
        deco(p, 'metal', q)
    cart(fl[0], V(1.9, 1.88, GF + GAP), 180, ('granny', 'kid'), 'spook_c')
    x = GX1 - 0.58
    cart(S.at(x, 0.5), V(x, 0.42, GZ + GAP), 0, ('yell', 'nap'), 'gond_a')
    # the staff
    sk, d = stand('coffin', 'wood', 1.74, 2.86, (0.23, 0.2), 1.0, lambda q: q.prism([V(-0.14, 0.17, 0), V(0.14, 0.17, 0), V(0.23, 0.17, 0.68), V(0.12, 0.17, 1.0), V(-0.12, 0.17, 1.0), V(-0.23, 0.17, 0.68)], V(0, -0.06, 0), 0.006).box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.09), 0.012), fl[0], GF, at=(0, 0.05, 1.0))
    d('wine', lambda q: q.prism([V(-0.115, 0.108, 0.05), V(0.115, 0.108, 0.05), V(0.2, 0.108, 0.68), V(0.1, 0.108, 0.96), V(-0.1, 0.108, 0.96), V(-0.2, 0.108, 0.68)], V(0, -0.01, 0)))
    skeleton(d, at_((0, -0.02, 0.44), 0, 0.95), ((-0.17, -0.12, 0.12), (0.05, -0.17, 0.36)), False)
    d('bone', lambda q: [q.tube([V(e * 0.05, -0.02, 0.44), V(e * 0.05, -0.05, 0.27), V(e * 0.05, -0.02, 0.1)], [0.02, 0.018, 0.015], seg=6) for e in (-1, 1)])
    d('gond_c', lambda q: q.cyl(V(0.09, -0.19, 0.775), 0.008, 0.13, axis=X, seg=6))
    d('paint', lambda q: q.box(V(0.0, -0.195, 0.775), V(0.05, -0.18, 0.8), 0))
    # the biggest ghost, on a stool, and what it's afraid of
    x, y = 2.45, 2.95
    p, d = stand('ghost_on_a_stool', 'wood', x, y, (0.2, 0.2), 1.12, lambda q: q.cyl(V(0, 0, 0.32), 0.19, 0.05, seg=20).tube([V(-0.12, -0.12, 0.3), V(-0.16, -0.16, 0)], [0.02] * 2, seg=6).tube([V(0.12, -0.12, 0.3), V(0.16, -0.16, 0)], [0.02] * 2, seg=6).tube([V(0.12, 0.12, 0.3), V(0.16, 0.16, 0)], [0.02] * 2, seg=6).tube([V(-0.12, 0.12, 0.3), V(-0.16, 0.16, 0)], [0.02] * 2, seg=6), fl[0], GF)
    ghost(d, 1.28, (0, 0, 0.35), 16, ((-0.09, -0.15, 0.36), (0.09, -0.15, 0.36)), 'oh')
    p, d = stand('small_mouse', 'mouse', 2.36, 2.3, (0.17, 0.17), 0.3, lambda q: q.box(V(-0.02, -0.02, 0), V(0.02, 0.02, 0.02), 0), fl[0], GF, turn=160)
    mouse(d, 0.72)
    # soup, a clock that's always midnight, and a spider that knits its own web
    x, y = 3.35, 3.02
    p, d = stand('soup', 'black', x, y, (0.27, 0.27), 0.42, lambda q: q.lathe([(0.1, 0.04), (0.24, 0.12), (0.27, 0.24), (0.23, 0.36), (0.26, 0.4), (0.22, 0.4), (0.2, 0.34), (0.0, 0.34)], V(0, 0, 0), seg=24), fl[1], GF, at=(0.0, 0.0, 0.42))
    d('neon', lambda q: q.cyl(V(0, 0, 0.35), 0.215, 0.012, seg=22).blob(V(0.1, -0.06, 0.36), (0.045,) * 3, seg=8, rings=5).blob(V(-0.11, 0.05, 0.36), (0.035,) * 3, seg=8, rings=5))
    d('wood', lambda q: q.tube([V(-0.05, -0.06, 0.34), V(-0.17, -0.14, 0.62)], [0.016, 0.014], seg=6))
    d('bulb_r', lambda q: [q.blob(V(math.cos(a) * 0.13, math.sin(a) * 0.13, 0.025), (0.035, 0.035, 0.035), seg=6, rings=4) for a in (0.4, 1.7, 3.0, 4.2, 5.4)])
    p, d = stand('clock', 'wood', 4.12, 3.12, (0.17, 0.17), 1.12, lambda q: q.box(V(-0.15, -0.12, 0), V(0.15, 0.12, 0.16), 0.012).box(V(-0.11, -0.09, 0.14), V(0.11, 0.1, 0.8), 0.008).box(V(-0.16, -0.13, 0.78), V(0.16, 0.13, 1.08), 0.015).prism([V(-0.16, -0.13, 1.08), V(0.16, -0.13, 1.08), V(0, -0.13, 1.18)], V(0, 0.26, 0), 0.006), fl[1], GF)
    d('bone', lambda q: q.cyl(V(0, -0.132, 0.93), 0.115, 0.012, axis=Y, seg=22))
    d('black', lambda q: q.box(V(-0.008, -0.142, 0.93), V(0.008, -0.138, 1.02), 0).box(V(0.004, -0.144, 0.93), V(0.02, -0.14, 1.0), 0).box(V(-0.07, -0.095, 0.2), V(0.07, -0.088, 0.72), 0))
    d('gold', lambda q: q.cyl(V(0.01, -0.1, 0.34), 0.045, 0.012, axis=Y, seg=14).box(V(0.005, -0.1, 0.34), V(0.013, -0.094, 0.7), 0))
    p, d = stand('spider', 'black', 4.05, 2.0, (0.26, 0.22), 0.5, lambda q: q.blob(V(0, 0.1, 0.26), (0.16, 0.17, 0.15), seg=16, rings=10).blob(V(0, -0.08, 0.24), (0.1, 0.09, 0.09), seg=14, rings=9), fl[1], GF, turn=-60, at=(0, 0.1, 0.5))
    d('black', lambda q: [q.tube([V(e * 0.07, -0.06 + 0.045 * j, 0.25), V(e * (0.22 + 0.02 * j), -0.16 + 0.12 * j, 0.42), V(e * (0.29 + 0.01 * j), -0.21 + 0.15 * j, 0.0)], [0.022, 0.018, 0.01], seg=6) for e in (-1, 1) for j in range(1, 4)] + [q.tube([V(e * 0.06, -0.12, 0.25), V(e * 0.13, -0.2, 0.33), V(e * 0.05, -0.26, 0.28)], [0.02, 0.016, 0.01], seg=6) for e in (-1, 1)] + [q.cyl(V(0, 0.1, 0.45), 0.06, 0.1, seg=12)])
    d('paint', lambda q: [q.blob(V(e * 0.04, -0.155, 0.27), (0.028, 0.02, 0.032), seg=8, rings=5) for e in (-1, 1)] + [q.blob(V(e * 0.085, -0.13, 0.285), (0.014, 0.012, 0.016), seg=6, rings=4) for e in (-1, 1)] + [q.box(V(-0.13, -0.27, 0.02), V(0.13, -0.255, 0.24), 0.004)])
    d('bulb_r', lambda q: [q.blob(V(e * 0.04, -0.172, 0.268), (0.012, 0.008, 0.014), seg=6, rings=4) for e in (-1, 1)])
    d('metal', lambda q: [q.tube([V(e * 0.03, -0.262, 0.23), V(e * 0.14, -0.24, 0.38)], [0.007, 0.006], seg=5) for e in (-1, 1)])
    # somebody has to push the buttons
    x, y = 3.32, 1.75
    p, d = stand('effects_desk', 'steel', x, y, (0.26, 0.17), 0.42, lambda q: q.box(V(-0.26, -0.15, 0), V(0.26, 0.15, 0.3), 0.015).prism([V(-0.26, -0.15, 0.3), V(-0.26, 0.15, 0.3), V(-0.26, 0.15, 0.42)], X * 0.52, 0.006), fl[1], GF, at=(0.13, 0.05, 0.42), turn=0)
    d('bulb_r', lambda q: [q.blob(V(-0.2 + 0.08 * j, -0.05, 0.345), (0.018,) * 3, seg=6, rings=4) for j in range(3)])
    d('neon', lambda q: [q.blob(V(-0.2 + 0.08 * j, 0.03, 0.378), (0.018,) * 3, seg=6, rings=4) for j in range(3)])
    text(p, 'paint', 'BOE!', V(x, y - 0.152, GF + GAP + 0.17), -Y, 0.12, 0.005, 0.002)
    p, d = stand('effects_ghost', 'ghost', x - 0.02, y + 0.42, (0.2, 0.2), 0.66, lambda q: q.cyl(V(0, 0, 0.02), 0.05, 0.035, r2=0.03, seg=10), fl[1], GF)
    ghost(d, 1.05, (0, 0, 0.03), 0, ((-0.17, -0.2, 0.36), (0.17, -0.2, 0.33)), 'glad', seed=1)
    d('black', lambda q: K.torus(q, V(0, 0, 0.53), 0.12, 0.012, axis=Y, seg=14, ring=5, a0=0, a1=180).cyl(V(-0.12, 0, 0.5), 0.04, 0.035, axis=X, seg=10).cyl(V(0.12, 0, 0.5), 0.04, 0.035, axis=X, seg=10))
    # the walls
    zb = GF + GAP
    for x0, n, nm in ((GX0, -1, 'left'), (GX1 - 0.14, 1, 'right')):
        w = part(f'ghost_wall_{nm}', 'spook', bx(x0, x0 + 0.14, GY0 + 0.147, GY1, zb, GW, step=0.4), bev=0.012)
        xo = GX0 if n < 0 else GX1
        for v, mc in ((1.75, 0), (2.85, 0.2)):
            scr(w, V(xo, v, zb + 1.1), X * n, not mc, mc)
        anchor(w, V(x0 + 0.07, 2.2, GW), Z)
        q, gl = Shape(), Shape()
        for v in (1.5, 2.3, 3.1):       # crooked windows, with somebody at home
            z = zb + 0.62
            o = V(xo + n * 0.004, v, z)
            q.prism([o + V(0, u, w2) for u, w2 in ((-0.17, -0.2), (0.15, -0.17), (0.18, 0.2), (-0.13, 0.24))], X * n * 0.02, 0.004)
            gl.prism([o + V(n * 0.012, u, w2) for u, w2 in ((-0.13, -0.16), (0.115, -0.135), (0.14, 0.165), (-0.095, 0.2))], X * n * 0.012)
        deco(w, 'bone', q)
        deco(w, 'neon', gl)
        e = Shape()
        for v in (1.52, 2.32, 3.12):
            for k in (-1, 1):
                e.blob(V(xo + n * 0.03, v + k * 0.04, zb + 0.65), (0.006, 0.02, 0.032), seg=7, rings=5)
        deco(w, 'black', e)
        boards(w, V(xo, GY0 + 0.147, 0), Y, GY1 - GY0 - 0.147, X * n, zb, GW)
    for a, b, i in ((GX0 + 0.147, GXM - G, 0), (GXM + G, GX1 - 0.147, 1)):
        w = part('ghost_wall_back', 'spook', bx(a, b, GY1 - 0.14, GY1, zb, GW, step=0.4), bev=0.012)
        xm = (a + b) / 2
        anchor(w, V(xm, GY1 - 0.07, GW), Z)
        boards(w, V(b, GY1, 0), -X, b - a, Y, zb, GW)
        (staff_door if i else window_box)(w, zb)
    facade(zb)
    # the roof, and who lives on it
    rf = []
    for a, b in ((GX0 - 0.17, GXM - G), (GXM + G, GX1 + 0.17)):
        r = part('ghost_roof', 'spook_b', bx(a, b, GY0 - 0.17, GY1 + 0.15, GW + GAP, GR, step=0.4), bev=0.025)
        rf.append(r)
    # bats asleep under the eaves at the back; one of them isn't
    bats(rf[0], (1.96, 2.12), 9)
    bats(rf[1], (3.36, 3.53), 3.53)
    scr(rf[0], V(1.55, 3.1, GR), Z, True)
    scr(rf[1], V(3.3, 3.2, GR), Z, True)
    scr(rf[0], V(2.5, 1.55, GR), Z, False, 0.25)
    scr(rf[1], V(4.2, 1.7, GR), Z, False, 0.35)
    # its name, in lights
    y = GY0 + 0.05
    p = part('ghost_sign', 'steel', solid(V(GX0 + 0.05, y - 0.17, GR + GAP), V(GX1 - 0.05, y + 0.17, GR + GAP + 0.15), lambda q: q.box(V(GX0 + 0.05, y - 0.12, GR + GAP), V(GX1 - 0.05, y + 0.12, GR + GAP + 0.15), 0.012)))
    for u, mc in ((GX0 + 0.25, 0), (GX1 - 0.25, 0.2)):
        scr(p, V(u, y, GR + GAP + 0.15), Z, not mc, mc)
    anchor(rf[0], V(2.1, y, GR), Z)
    anchor(rf[1], V(3.6, y, GR), Z, 0.2)
    q = Shape()
    for k in range(7):
        u = GX0 + 0.45 + k * (GX1 - GX0 - 0.9) / 6
        K.bar(q, V(u, y + 0.05, GR + 0.14), V(u, y + 0.05, GR + 0.66), 0.02, side=Y)
    deco(p, 'black', q)
    deco(p, 'neon', K.letters(Shape(), 'SPOOKHUIS', facing(V((GX0 + GX1) / 2, y + 0.03, GR + 0.42), -Y), 0.36, 0.06, 0.008, 1.1))
    x, y = 2.15, 2.45
    p, d = stand('roof_ghost', 'ghost', x, y, (0.36, 0.36), 1.12, lambda q: q.cyl(V(0, 0, 0.03), 0.2, 0.06, seg=18), rf[0], GR, turn=14)
    ghost(d, 2.0, (0, 0, 0.0), 0, ((-0.27, -0.12, 0.42), (0.27, -0.12, 0.42)), 'glad', seed=0.6)
    d('pink', lambda q: [q.blob(V(e * 0.16, -0.185, 0.79), (0.035, 0.016, 0.022), seg=8, rings=5) for e in (-1, 1)])
    # a turret with a bat for a weathercock
    x, y = 3.95, 2.62
    p, d = stand('turret', 'spook', x, y, (0.36, 0.36), 0.72, lambda q: K.turned(q, [(0.36, 0), (0.33, 0.06), (0.33, 0.62), (0.38, 0.66), (0.38, 0.72)], V(0, 0, 0), seg=8), rf[1], GR, at=(0.0, -0.33, 0.36), n=-Y)
    B.anchor(p, V(x, y, GR + GAP + 0.72), Z)
    d('neon', lambda q: [q.prism([V(math.cos(a) * 0.315, math.sin(a) * 0.315, 0) + V(-math.sin(a), math.cos(a), 0) * u + Z * w for u, w in ((-0.06, 0.2), (0.06, 0.2), (0.06, 0.42), (0, 0.5), (-0.06, 0.42))], V(math.cos(a), math.sin(a), 0) * 0.02) for a in (math.pi * k / 4 + math.pi / 8 for k in range(8)) if abs(math.sin(a) + 1) > 0.2])
    p, d = K.thing(B, 'turret_roof', 'wine', V(x, y, GR + 2 * GAP + 0.72), (0.4, 0.4), 0.3, lambda q: K.turned(q, [(0.46, 0), (0.46, 0.03), (0.24, 0.3), (0.13, 0.62), (0.03, 0.95)], V(0, 0, 0), seg=8), None, 0, 0, (0, -0.3, 0.3), V(0, -0.85, 0.55), GAP)
    d('black', lambda q: q.cyl(V(0, 0, 1.02), 0.01, 0.2, seg=6).prism([V(0.02, 0, 1.14), V(0.1, 0, 1.2), V(0.26, 0, 1.17), V(0.2, 0, 1.12), V(0.16, 0, 1.08), V(0.11, 0, 1.12), V(0.06, 0, 1.06), V(0, 0, 1.09), V(-0.06, 0, 1.06), V(-0.11, 0, 1.12), V(-0.16, 0, 1.08), V(-0.2, 0, 1.12), V(-0.26, 0, 1.17), V(-0.1, 0, 1.2), V(-0.02, 0, 1.14)], V(0, 0.016, 0)))


def window_box(w, zb):
    """The back of the ghost train is where the ghosts live: one waters its flowers, and the brooms are parked beside it. The flower box
    hides a screw of the wall."""
    x, z = 1.86, zb + 0.72          # the middle of the window, and its sill
    o = V(x, GY1, z)
    deco(w, 'bone', Shape().prism([o + V(u, -0.004, k) for u, k in ((-0.29, -0.05), (0.3, -0.05), (0.27, 0.61), (-0.25, 0.56))], Y * 0.026, 0.004))
    deco(w, 'neon', Shape().prism([o + V(u, 0.018, k) for u, k in ((-0.235, 0.0), (0.24, 0.0), (0.22, 0.55), (-0.2, 0.51))], Y * 0.008))
    # shutters, one of them on its last hinge
    for s, tilt in ((-1, 0), (1, 9)):
        fr = Matrix.Translation(o + V(s * 0.375, 0.004, 0.27)) @ Matrix.Rotation(tilt * D2R, 4, 'Y')
        deco(w, 'spook_c', K.into(Shape(), lambda q: q.box(V(-0.07, 0, -0.3), V(0.07, 0.022, 0.28), 0.006), fr))
        deco(w, 'black', K.into(Shape(), lambda q: [q.box(V(-0.048, 0.02, k), V(0.048, 0.026, k + 0.018), 0) for k in (-0.22, -0.14, -0.06, 0.02, 0.1, 0.18)], fr))
    d = lambda m, fn: deco(w, m, K.into(Shape(), fn, Matrix.Translation(V(0, 0, 0))))
    ghost(d, 0.8, (x, GY1, z + 0.005), 180, ((-0.18, -0.17, 0.33), (0.2, -0.12, 0.3)), 'glad', seed=4)
    h = V(x + 0.155, GY1 + 0.15, z + 0.27)        # its watering can
    d('copper', lambda q: q.cyl(h, 0.045, 0.08, r2=0.036, seg=14).tube([h + V(0.03, 0, -0.02), h + V(0.1, 0.0, 0.03)], [0.013, 0.009], seg=6).cyl(h + V(0.108, 0, 0.034), 0.022, 0.012, axis=V(0.8, 0, 0.5), seg=10))
    d('water', lambda q: [q.blob(h + V(0.125 + 0.012 * k, 0.004 * (k % 2), 0.0 - 0.045 * k), (0.007, 0.007, 0.012), seg=6, rings=4) for k in range(4)])
    # the box
    y0, zc = GY1 + GAP, zb + 0.53
    anchor(w, V(x, GY1, zc), Y)
    p = part('window_box', 'wood', solid(V(x - 0.31, y0, zc - 0.17), V(x + 0.31, y0 + 0.17, zc + 0.17), lambda q: q.box(V(x - 0.31, y0, zc - 0.14), V(x + 0.31, y0 + 0.17, zc + 0.12), 0.014)))
    scr(p, V(x, y0 + 0.17, zc - 0.01), Y, True)
    q = Shape()
    for s in (-1, 1):
        q.box(V(x + s * 0.24 - 0.02, y0, zc - 0.2), V(x + s * 0.24 + 0.02, y0 + 0.13, zc - 0.135), 0.006)
    q.box(V(x - 0.325, y0, zc + 0.1), V(x + 0.325, y0 + 0.185, zc + 0.135), 0.008)
    deco(p, 'leather', q)
    lf, fl, hearts = Shape(), (Shape(), Shape()), Shape()
    r = random.Random(12)
    for k in range(9):
        c = V(x - 0.27 + 0.0675 * k, y0 + 0.06 + 0.055 * (k % 2), zc + 0.135)
        top = c + V(r.uniform(-0.015, 0.015), 0.02, r.uniform(0.05, 0.09))
        lf.tube([c - Z * 0.02, top], [0.007, 0.005], seg=4)
        lf.blob(c + V(0.015, 0.01, 0.018), (0.034, 0.03, 0.02), seg=7, rings=4)
        n = 5
        for j in range(n):
            g = 2 * math.pi * j / n
            fl[k % 2].blob(top + V(math.cos(g) * 0.019, 0.004, math.sin(g) * 0.019), (0.014, 0.009, 0.014), seg=6, rings=4)
        hearts.blob(top + Y * 0.01, (0.01, 0.008, 0.01), seg=6, rings=4)
    deco(p, 'grass', lf)
    deco(p, 'pink', fl[0])
    deco(p, 'red', fl[1])
    deco(p, 'c_yellow', hearts)
    # where the brooms are parked: a rail, three brooms, the bristles up
    xb, zr = 2.61, zb + 0.66
    deco(w, 'wood', K.bar(Shape(), V(xb - 0.23, GY1 + 0.018, zr), V(xb + 0.23, GY1 + 0.018, zr), 0.05, 0.036, side=Z))
    st, br, tie = Shape(), Shape(), Shape()
    for k, (u, ln, m) in enumerate(((-0.155, 0.8, 0.02), (0.0, 0.86, -0.012), (0.155, 0.74, 0.03))):
        lo, hi = V(xb + u + m, GY1 + 0.062, GZ + 0.04), V(xb + u - m, GY1 + 0.062, GZ + 0.04 + ln * 0.74)
        ax = (hi - lo).normalized()
        st.tube([lo, hi], [0.012, 0.012], seg=6)
        K.turned(br, [(0.018, -0.02), (0.034, 0.05), (0.05, 0.14), (0.042, 0.24), (0.012, 0.27)], hi, ax, seg=9)
        for e in (0.015, 0.05):
            K.torus(tie, hi + ax * e, 0.028 + 0.12 * e, 0.006, axis=ax, seg=10, ring=4)
        tie.cyl(V(xb + u, GY1 + 0.05, zr), 0.02, 0.05, axis=Y, seg=8)
    deco(w, 'leather', st)
    deco(w, 'c_yellow', br)
    deco(w, 'red', tie)
    deco(w, 'c_blue', Shape().box(V(xb - 0.22, GY1 - 0.004, zb + 0.94), V(xb + 0.22, GY1 + 0.016, zb + 1.09), 0.006))
    text(w, 'paint', 'BEZEMS', V(xb, GY1 + 0.016, zb + 1.015), Y, 0.086, 0.006, 0.002)
    scr(w, V(xb, GY1, zb + 1.33), Y, True)


def staff_door(w, zb):
    """The staff's door, and the meter cabinet: SPANNING is voltage, and suspense. The cabinet hides a screw of the wall."""
    x = 3.2
    deco(w, 'wood', Shape().box(V(x - 0.26, GY1 - 0.004, zb), V(x - 0.2, GY1 + 0.03, zb + 0.91), 0.006).box(V(x + 0.2, GY1 - 0.004, zb), V(x + 0.26, GY1 + 0.03, zb + 0.91), 0.006).box(V(x - 0.29, GY1 - 0.004, zb + 0.85), V(x + 0.29, GY1 + 0.036, zb + 0.92), 0.006))
    deco(w, 'wine', Shape().box(V(x - 0.2, GY1 - 0.005, zb), V(x + 0.2, GY1 + 0.015, zb + 0.85), 0.004).box(V(x - 0.15, GY1 + 0.01, zb + 0.07), V(x + 0.15, GY1 + 0.024, zb + 0.4), 0.005))
    # a crescent moon to look through, a knob, a letter box
    c = V(x, GY1 + 0.014, zb + 0.64)
    n = 14
    out = [c + V(math.cos(g) * 0.095, 0, math.sin(g) * 0.095) for g in (math.pi * (0.3 + 1.4 * k / n) for k in range(n + 1))]
    inn = [c + V(0.045 + math.cos(g) * 0.0775, 0, math.sin(g) * 0.0775) for g in (math.pi * (0.45 + 1.1 * k / n) for k in range(n + 1))]
    mn = Shape()
    for j in range(n):
        mn.bm.faces.new([mn.bm.verts.new(v + Y * 0.004) for v in (out[j], out[j + 1], inn[j + 1], inn[j])])
    mn.bm.normal_update()
    for f in mn.bm.faces:
        if f.normal.y < 0:
            f.normal_flip()
    decal(deco(w, 'neon', mn))
    deco(w, 'gold', Shape().blob(V(x - 0.155, GY1 + 0.035, zb + 0.46), (0.02, 0.02, 0.02), seg=9, rings=6).box(V(x - 0.06, GY1 + 0.014, zb + 0.445), V(x + 0.06, GY1 + 0.024, zb + 0.485), 0.003))
    # a lamp and a sign over it, a step under it
    deco(w, 'black', Shape().tube([V(x, GY1, zb + 1.07), V(x, GY1 + 0.075, zb + 1.09), V(x, GY1 + 0.1, zb + 1.055)], [0.01] * 3, seg=6).cyl(V(x, GY1 + 0.1, zb + 1.035), 0.065, 0.04, r2=0.02, seg=14))
    deco(w, 'lamp', Shape().blob(V(x, GY1 + 0.1, zb + 1.005), (0.034, 0.034, 0.034), seg=10, rings=6))
    deco(w, 'bone', Shape().box(V(x - 0.33, GY1 - 0.004, zb + 1.17), V(x + 0.33, GY1 + 0.018, zb + 1.34), 0.008))
    text(w, 'black', 'PERSONEEL', V(x, GY1 + 0.018, zb + 1.255), Y, 0.074, 0.006, 0.002)
    g = S.at(x, 3.5)
    deco(g, 'concrete_b', Shape().box(V(x - 0.25, GY1 + 0.01, GZ - 0.004), V(x + 0.25, YY - 0.02, GZ + 0.09), 0.01))
    deco(g, 'grass', Shape().box(V(x - 0.17, GY1 + 0.03, GZ + 0.085), V(x + 0.17, YY - 0.04, GZ + 0.1), 0.004))
    # the cabinet
    x, z, y0 = 3.93, zb + 0.57, GY1 + GAP
    y1 = y0 + 0.17
    anchor(w, V(x, GY1, z), Y)
    p = part('meter_cabinet', 'steel', solid(V(x - 0.24, y0, z - 0.29), V(x + 0.24, y1, z + 0.29), lambda q: q.box(V(x - 0.24, y0, z - 0.29), V(x + 0.24, y1, z + 0.26), 0.016).box(V(x - 0.27, y0, z + 0.245), V(x + 0.27, y1 + 0.02, z + 0.29), 0.01)))
    scr(p, V(x, y1, z - 0.14), Y, True)
    deco(p, 'c_yellow', Shape().box(V(x - 0.225, y1 - 0.004, z + 0.14), V(x + 0.225, y1 + 0.008, z + 0.23), 0.003).prism([V(x - 0.2, y1, z - 0.24), V(x - 0.09, y1, z - 0.24), V(x - 0.145, y1, z - 0.14)], Y * 0.008))
    text(p, 'black', 'SPANNING', V(x, y1 + 0.008, z + 0.185), Y, 0.055, 0.005, 0.002)
    dial = V(x - 0.115, y1, z + 0.05)
    deco(p, 'paint', Shape().cyl(dial, 0.072, 0.014, axis=Y, seg=20))
    deco(p, 'red', Shape().tube([dial + Y * 0.012, dial + V(-0.05, 0.012, 0.024)], [0.006, 0.003], seg=5).box(V(x + 0.09, y1 - 0.004, z - 0.0), V(x + 0.15, y1 + 0.022, z + 0.06), 0.006))
    deco(p, 'black', Shape().prism([V(x - 0.14, y1 + 0.009, z - 0.165), V(x - 0.165, y1 + 0.009, z - 0.205), V(x - 0.146, y1 + 0.009, z - 0.203), V(x - 0.152, y1 + 0.009, z - 0.232), V(x - 0.125, y1 + 0.009, z - 0.192), V(x - 0.144, y1 + 0.009, z - 0.194)], Y * 0.003))
    # its wires, up to the roof and down into the ground
    deco(w, 'black', Shape().tube([V(x + 0.15, GY1 + 0.03, z + 0.2), V(x + 0.15, GY1 + 0.03, zb + 1.0), V(x + 0.28, GY1 + 0.03, zb + 1.15), V(x + 0.28, GY1 + 0.03, GW - 0.01)], [0.018] * 4, seg=6).tube([V(x + 0.06, GY1 + 0.03, z + 0.2), V(x + 0.06, GY1 + 0.03, zb + 0.95), V(x + 0.2, GY1 + 0.03, zb + 1.18), V(x + 0.2, GY1 + 0.03, GW - 0.01)], [0.014] * 4, seg=6))
    deco(w, 'metal', Shape().tube([V(x, GY1 + 0.04, z - 0.2), V(x, GY1 + 0.04, GZ + 0.01)], [0.026] * 2, seg=8))
    scr(w, V(3.8, GY1, zb + 1.33), Y, True)


def bats(host, xs, awake):
    """Bats that hang from the edge of the roof."""
    b, e, w = Shape(), Shape(), Shape()
    c = V(0, 0, 0)
    for x in xs:
        n = [len(q.bm.verts) for q in (b, e, w)]
        b.blob(c - Z * 0.085, (0.03, 0.028, 0.055), seg=10, rings=7).blob(c - Z * 0.15, (0.027, 0.026, 0.025), seg=10, rings=6)
        for s in (-1, 1):
            b.tube([c + V(s * 0.012, 0, 0.003), c + V(s * 0.012, 0, -0.045)], [0.004, 0.006], seg=4)
            b.tube([c + V(s * 0.016, 0, -0.165), c + V(s * 0.024, 0, -0.2)], [0.012, 0.002], seg=5)
            w.prism([c + V(s * 0.008, 0.024, -0.045), c + V(s * 0.05, 0.004, -0.04), c + V(s * 0.046, 0.004, -0.1), c + V(s * 0.012, 0.028, -0.135)], Y * 0.007)
            if x == awake:
                e.blob(c + V(s * 0.011, 0.024, -0.152), (0.007, 0.005, 0.007), seg=6, rings=4)
        for q, k in zip((b, e, w), n):
            q.bm.verts.ensure_lookup_table()
            for v in q.bm.verts[k:]:
                v.co = V(x, GY1 + 0.08, GW + GAP) + v.co * 1.25
    deco(host, 'mouse', b)
    deco(host, 'c_plum', w)
    if awake in xs:
        deco(host, 'neon', e)
    else:
        e.bm.free()


def boards(w, o, ex, ln, n, z0, z1):
    """Planks on a wall, a few of them loose."""
    q = Shape()
    r = random.Random(ln)
    nb = round(ln / 0.2)
    for k in range(1, nb):
        u = ln * k / nb
        a, b = o + ex * u + Z * z0, o + ex * u + Z * z1
        q.bm.faces.new([q.bm.verts.new(p + n * 0.0025) for p in (a - ex * 0.006, a + ex * 0.006, b + ex * 0.006, b - ex * 0.006)])
    q.bm.normal_update()
    for f in q.bm.faces:
        if f.normal.dot(n) < 0:
            f.normal_flip()
    decal(deco(w, 'spook_b', q))


def cart(host, c, turn, who, m):
    """A cart of the ghost train, looking to -y before it's turned."""
    p, d = K.thing(B, 'ghost_cart', m, c, (0.29, 0.35), 0.4, lambda q: q.box(V(-0.28, -0.32, 0.05), V(0.28, 0.34, 0.16), 0.03).box(V(-0.28, -0.35, 0.12), V(0.28, -0.24, 0.4), 0.04).box(V(-0.28, 0.24, 0.12), V(0.28, 0.35, 0.62), 0.04).box(V(-0.28, -0.3, 0.12), V(-0.23, 0.3, 0.32), 0.02).box(V(0.23, -0.3, 0.12), V(0.28, 0.3, 0.32), 0.02), host, turn, 0.0, (0, 0.295, 0.4), Z, GAP)
    d('black', lambda q: [q.cyl(V(e * 0.2, yy, 0.055), 0.055, 0.05, axis=X, seg=12) for e in (-1, 1) for yy in (-0.2, 0.2)])
    d('paint', lambda q: [q.blob(V(e * 0.1, -0.352, 0.27), (0.05, 0.012, 0.055), seg=12, rings=6) for e in (-1, 1)] + [q.prism([V(-0.18 + 0.072 * j, -0.356, 0.17), V(-0.18 + 0.072 * (j + 1), -0.356, 0.17), V(-0.18 + 0.072 * (j + 0.5), -0.356, 0.1)], V(0, 0.01, 0)) for j in range(5)])
    d('black', lambda q: [q.blob(V(e * 0.09, -0.364, 0.265), (0.02, 0.008, 0.026), seg=8, rings=5) for e in (-1, 1)])
    g = at_(c, turn)
    for e, w in zip((-1, 1), who):
        fr = g @ at_((e * 0.125, 0.1, 0.17), 0, 0.72)
        if w == 'granny':
            K.human(B, p, fr, 'c_plum', legs=None, hair='hair_c', style='bun', arms=((-0.08, -0.22, 0.2), (0.08, -0.22, 0.2)))
            d('c_yellow', lambda q: q.box(V(e * 0.125 - 0.06, -0.12, 0.2), V(e * 0.125 + 0.06, -0.09, 0.34), 0.006))
        elif w == 'kid':
            K.human(B, p, fr, 'c_yellow', legs=None, hair='hair', arms=((-0.05, -0.12, 0.38), (0.05, -0.12, 0.38)), skin='skin_b')
        elif w == 'yell':
            K.human(B, p, fr, 'c_blue', legs=None, hair=None, arms=((-0.22, -0.04, 0.5), (0.22, -0.04, 0.5)))
            d('hair_b', lambda q: [q.cyl(V(e * 0.125 + math.cos(a) * 0.035, 0.11 + math.sin(a) * 0.035, 0.55), 0.018, 0.13, axis=V(math.cos(a) * 0.5, math.sin(a) * 0.5, 1), r2=0.003, seg=6) for a in (math.pi * j / 4 for j in range(8))] + [q.cyl(V(e * 0.125, 0.11, 0.57), 0.02, 0.15, r2=0.003, seg=6)])
        else:
            K.human(B, p, fr, 'c_green', legs=None, hair='hair_c', arms=((-0.08, -0.16, 0.16), (0.08, -0.16, 0.16)), nod=24)


def facade(zb):
    """The front: a monster's mouth to go in, another to come out, and a face between them that has seen it all before."""
    y0, y1 = GY0, GY0 + 0.14
    w = (GX1 - GX0) / 3
    for i, nm in enumerate(('in', 'face', 'out')):
        a, b = GX0 + w * i + (G if i else 0), GX0 + w * (i + 1) - (G if i < 2 else 0)
        xm = (a + b) / 2
        if i == 1:
            p = part('facade_face', 'spook', bx(a, b, y0, y1, zb, GW, step=0.4), bev=0.012)
            scr(p, V(xm, y0, zb + 0.42), -Y, True)
            scr(p, V(xm, y0, zb + 1.44), -Y, False, 0.3)
            q, e, t = Shape(), Shape(), Shape()
            for s in (-1, 1):
                q.blob(V(xm + s * 0.22, y0, zb + 1.02), (0.16, 0.04, 0.19), seg=18, rings=9)
                e.blob(V(xm + s * 0.19, y0 - 0.034, zb + 0.98), (0.06, 0.018, 0.085), seg=12, rings=7)
                K.bar(e, V(xm + s * 0.38, y0 - 0.02, zb + 1.33), V(xm + s * 0.08, y0 - 0.02, zb + 1.2), 0.03, 0.055)
            t.prism([V(xm + u, y0 - 0.02, zb + v) for u, v in ((-0.36, 0.72), (-0.2, 0.64), (0, 0.61), (0.2, 0.64), (0.36, 0.72), (0.2, 0.7), (0, 0.675), (-0.2, 0.7))], Y * 0.03)
            deco(p, 'neon', q)
            deco(p, 'black', e)
            deco(p, 'black', t)
            tt = Shape()
            for k in range(5):
                u = -0.2 + 0.1 * k
                tt.prism([V(xm + u - 0.035, y0 - 0.024, zb + 0.69 - 0.2 * (0.1 - abs(u) * 0.3)), V(xm + u + 0.035, y0 - 0.024, zb + 0.69 - 0.2 * (0.1 - abs(u) * 0.3)), V(xm + u, y0 - 0.024, zb + 0.6)], Y * 0.02)
            deco(p, 'bone', tt)
            boards(p, V(a, y0, 0), X, b - a, -Y, zb, GW)
            continue
        f = Fine()
        hw, hz = 0.36, 1.08
        f.box(V(a, y0, zb), V(xm - hw, y1, GW), 0).box(V(xm + hw, y0, zb), V(b, y1, GW), 0).box(V(xm - hw, y0, zb + hz), V(xm + hw, y1, GW), 0)
        p = part(f'facade_{nm}', 'spook', f)
        scr(p, V(xm, y0, GW - 0.22), -Y, True)
        anchor(p, V(xm, y0 + 0.07, GW), Z)
        t, lip, e, ey = Shape(), Shape(), Shape(), Shape()
        for k in range(5):
            u = xm - hw + 0.72 * (k + 0.5) / 5
            t.prism([V(u - 0.066, y0 - 0.02, zb + hz + 0.02), V(u + 0.066, y0 - 0.02, zb + hz + 0.02), V(u, y0 - 0.03, zb + hz - (0.2 if k % 2 == 0 else 0.13))], Y * 0.05, 0.004)
        for s in (-1, 1):
            K.bar(lip, V(xm + s * (hw + 0.03), y0 - 0.015, zb), V(xm + s * (hw + 0.03), y0 - 0.015, zb + hz + 0.05), 0.07, 0.07, side=X, bev=0.015)
            e.blob(V(xm + s * 0.34, y0, GW - 0.24), (0.13, 0.05, 0.13), seg=16, rings=9)
            ey.blob(V(xm + s * 0.32, y0 - 0.042, GW - 0.25), (0.05, 0.02, 0.06), seg=10, rings=6)
        K.bar(lip, V(xm - hw - 0.06, y0 - 0.015, zb + hz + 0.05), V(xm + hw + 0.06, y0 - 0.015, zb + hz + 0.05), 0.07, 0.08, bev=0.015)
        deco(p, 'bone', t)
        deco(p, 'wine', lip)
        deco(p, 'neon' if i else 'neon_p', e)
        deco(p, 'black', ey)
        text(p, 'neon', ('IN', '', 'UIT')[i], V(xm, y0 - 0.057, zb + hz + 0.052), -Y, 0.07, 0.006, 0.002)
        if i == 0:          # flap doors
            d = part('flap_door', 'wine', solid(V(xm - hw + 0.02, y0 + 0.0, zb), V(xm + hw - 0.02, y1 - 0.007, zb + hz - 0.23), lambda q: q.box(V(xm - hw + 0.02, y0 + 0.03, zb), V(xm - 0.006, y1 - 0.02, zb + hz - 0.23), 0.012).box(V(xm + 0.006, y0 + 0.03, zb), V(xm + hw - 0.02, y1 - 0.02, zb + hz - 0.23), 0.012)))
            scr(d, V(xm, y0 + 0.02, zb + 0.42), -Y, True)
            q = Shape()
            for s in (-1, 1):
                sb(q, xm + s * 0.17 - 0.11, xm + s * 0.17 + 0.11, y0 + 0.024, y0 + 0.034, zb + 0.1, zb + 0.32, 0.004)
            deco(d, 'spook_b', q)


# ===================================================================== the stalls =====================================================================
def stalls():
    # fishing for ducks: one of them is a submarine, and one is real
    x, y = -3.35, -2.3
    f = Fine()
    f.cyl(V(x, y, GZ + GAP + 0.19), 0.78, 0.38, seg=36)
    f.look(lambda q: K.hoop(q, [(0.72, 0.36), (0.72, 0.45), (0.8, 0.45), (0.8, 0.36)], V(x, y, GZ + GAP), seg=40))
    pool = part('duck_pool', 'stall', f)
    zw = GZ + GAP + 0.38
    scr(pool, V(x, y - 0.78, GZ + 0.24), -Y, True)
    anchor(S.at(x, y), V(x, y, GZ), Z)
    deco(pool, 'water', Shape().cyl(V(x, y, zw - 0.004), 0.73, 0.012, seg=36))
    st = Shape()
    for k in range(18):
        K.shell(st, lambda a, z: V(x + 0.787 * math.cos(a), y + 0.787 * math.sin(a), z), lambda a, z: V(x + 0.77 * math.cos(a), y + 0.77 * math.sin(a), z), (2 * math.pi * k / 18, 2 * math.pi * (k + 0.5) / 18), (GZ + 0.03, GZ + 0.35), (2, 1))
    deco(pool, 'canvas_b', st)
    bulbs(pool, [V(x + 0.8 * math.cos(a), y + 0.8 * math.sin(a), GZ + 0.42) for a in (2 * math.pi * (k + 0.5) / 20 for k in range(20))], ('lamp', 'bulb_b'), 0.026)
    for k, (a, kind) in enumerate(((-120, 'duck'), (-40, 'periscope'), (55, 'duck'), (150, 'real'))):
        o = (x + 0.5 * math.cos(a * D2R), y + 0.5 * math.sin(a * D2R))
        base = lambda q: K.torus(q, V(0, 0, 0.0), 0.13, 0.008, seg=18, ring=4)
        p, d = stand('pool_duck', 'duck' if kind != 'real' else 'white', *o, (0.17, 0.17), 0.32, base, pool, zw, turn=a * 1.7)
        if kind == 'periscope':
            d('steel', lambda q: K.blend(q, [(V(0, 0.02, 0.03), (0.13, 0.19, 0.06))], 0.05).cyl(V(0, 0.02, 0.12), 0.055, 0.12, seg=12).tube([V(0, 0.02, 0.16), V(0, 0.02, 0.3), V(0, -0.05, 0.31)], [0.018] * 3, seg=8))
            d('duck', lambda q: q.blob(V(0, 0.02, 0.2), (0.045, 0.045, 0.03), seg=9, rings=5))
        else:
            duck(d, 0.78, (0, 0, 0), 'duck' if kind == 'duck' else 'white')
    o = V(x, y, zw + GAP)
    f = Fine()
    f.px.box(o - V(0.17, 0.17, 0), o + V(0.17, 0.17, 0.14), 0)
    f.look(lambda q: q.cyl(o + Z * 0.06, 0.14, 0.12, seg=18).cyl(o + Z * 0.7, 0.022, 1.2, seg=8))
    f.px.cyl(o + Z * 1.38, 0.5, 0.15, seg=12)
    f.look(lambda q: K.turned(q, [(0.6, 1.28), (0.62, 1.31), (0.4, 1.42), (0.16, 1.5), (0.0, 1.5)], o, seg=32))
    um = part('pool_umbrella', 'canvas_a', f)
    anchor(pool, V(x, y, zw), Z)
    scr(um, o + V(0, 0, 1.5), Z, True)
    q = Shape()
    for k in range(6):
        K.skin(q, lambda t, r: (o + V(math.cos(t * D2R) * r, math.sin(t * D2R) * r, (1.31 + (0.62 - r) * 0.5) if r > 0.4 else 1.42 + (0.4 - r) * 0.333), Z), (60 * k, 60 * k + 30), (0.17, 0.4), (3, 1), 0.007)
        K.skin(q, lambda t, r: (o + V(math.cos(t * D2R) * r, math.sin(t * D2R) * r, 1.31 + (0.62 - r) * 0.5), Z), (60 * k, 60 * k + 30), (0.4, 0.61), (3, 1), 0.007)
    decal(deco(um, 'canvas_b', q))
    bulbs(um, [o + V(0.615 * math.cos(a), 0.615 * math.sin(a), 1.285) for a in (2 * math.pi * k / 16 for k in range(16))], ('lamp', 'bulb_r'), 0.026)
    # the prizes, which nobody has ever won
    x, y = -3.45, -0.85
    p, d = stand('prize_shelf', 'stall', x, y, (0.72, 0.17), 1.12, lambda q: q.box(V(-0.72, 0.08, 0), V(0.72, 0.14, 1.12), 0.012).box(V(-0.72, -0.15, 0), V(0.72, 0.1, 0.12), 0.012).box(V(-0.72, -0.12, 0.44), V(0.72, 0.1, 0.48), 0.006).box(V(-0.12, -0.1, 0.98), V(0.12, 0.14, 1.12), 0.012), at=(0, 0.0, 1.12), more=(((-0.55, 0.14, 0.7), Y, 0.3),))
    for u, z, m in ((-0.52, 0.12, 'crust'), (-0.18, 0.12, 'pink'), (0.52, 0.48, 'crust'), (-0.5, 0.48, 'c_teal')):
        d(m, lambda q: bear(q, V(u, -0.03, z), 0.95))
        d('black', lambda q: [q.blob(V(u + e * 0.03, -0.115, z + 0.23), (0.01,) * 3, seg=6, rings=4) for e in (-1, 1)])
    ghost(d, 0.5, (0.2, -0.03, 0.13), 0, seed=1)
    duck(d, 0.75, (0.52, -0.02, 0.12), turn=20)
    duck(d, 0.75, (0.0, -0.02, 0.48), turn=-15)
    text(p, 'lamp', 'EENDJES VISSEN', V(x, y + 0.075, GZ + GAP + 0.9), -Y, 0.14, 0.012, 0.003)
    bulbs(p, [V(x - 0.68 + 0.136 * k, y + 0.07, GZ + 1.08) for k in range(11) if k not in (4, 5, 6)], ('lamp',), 0.024)
    rod = lambda ax, ay, az, bx_, by, bz: (lambda p, k: (deco(p, 'wood', Shape().tube([V(ax, ay, az) * k, V(bx_, by, bz) * k], [0.011 * k, 0.005 * k], seg=5)), deco(p, 'paint', Shape().cyl(V(bx_, by, bz - 0.13) * k, 0.003, 0.26 * k, seg=4).blob(V(bx_, by, bz - 0.27) * k, (0.02,) * 3, seg=6, rings=4))))
    folk('angler', 'c_yellow', 'denim', -2.62, -3.12, 150, 0.6, 'hair', 'tails', ((-0.1, -0.18, 0.44), (0.12, -0.16, 0.42)), rod(-0.1, -0.18, 0.44, -0.06, -0.62, 0.78))
    folk('angler', 'c_blue', 'navy', -4.4, -2.1, 80, 0.7, 'hair_b', 'short', ((-0.12, -0.18, 0.44), (0.12, -0.16, 0.42)), rod(0.12, -0.16, 0.42, 0.06, -0.62, 0.72))
    # oil balls: the reason to go
    x, y = -0.95, -2.35
    c0 = GZ + GAP
    ct = part('snack_counter', 'stall_b', solid(V(x - 0.82, y - 0.42, c0), V(x + 0.82, y + 0.42, c0 + 0.5), lambda q: q.box(V(x - 0.82, y - 0.42, c0), V(x + 0.82, y - 0.32, c0 + 0.46), 0.015).box(V(x - 0.82, y - 0.32, c0), V(x - 0.74, y + 0.42, c0 + 0.46), 0.01).box(V(x + 0.74, y - 0.32, c0), V(x + 0.82, y + 0.42, c0 + 0.46), 0.01).box(V(x - 0.76, y - 0.34, c0), V(x + 0.76, y + 0.42, c0 + 0.03), 0).box(V(x - 0.82, y - 0.42, c0 + 0.44), V(x + 0.82, y + 0.42, c0 + 0.5), 0.012)))
    anchor(S.at(x, y), V(x - 0.4, y, GZ), Z)
    scr(ct, V(x - 0.62, y - 0.42, c0 + 0.24), -Y, True)
    scr(ct, V(x + 0.62, y - 0.42, c0 + 0.24), -Y, False, 0.25)
    q = Shape()
    for k in range(5):
        sb(q, x - 0.41 + 0.18 * k, x - 0.32 + 0.18 * k, y - 0.426, y - 0.415, c0 + 0.04, c0 + 0.43)
    decal(deco(ct, 'canvas_a', q))
    zt = c0 + 0.5
    p, d = K.thing(B, 'oil_balls', 'metal', V(x - 0.38, y - 0.14, zt + GAP), (0.3, 0.22), 0.26, lambda q: q.box(V(-0.3, -0.22, 0), V(0.3, 0.22, 0.05), 0.012), ct, 0, 0, (0, 0, 0.26), Z, GAP)
    r = random.Random(8)
    ob = [(u * 0.1 + (0.05 if l % 2 else 0), v * 0.1 + (0.05 if l % 2 else 0), 0.085 + l * 0.075) for l, n in ((0, 2), (1, 1.5), (2, 0.9)) for u in range(-3, 4) for v in range(-2, 3) if abs(u + 0.5 * (l % 2)) <= n and abs(v + 0.5 * (l % 2)) <= n * 0.72]
    d('crust', lambda q: [q.blob(V(u, v, w), (0.057, 0.055, 0.052), seg=8, rings=5) for u, v, w in ob])
    d('paint', lambda q: [q.blob(V(u, v, w + 0.027), (0.044, 0.042, 0.03), seg=7, rings=4) for u, v, w in ob if r.random() < 0.7])
    p, d = K.thing(B, 'fryer', 'steel', V(x + 0.42, y + 0.02, zt + GAP), (0.22, 0.2), 0.24, lambda q: q.lathe([(0.17, 0), (0.2, 0.02), (0.2, 0.24), (0.175, 0.24), (0.175, 0.17), (0.0, 0.17)], V(0, 0, 0), seg=24), ct, 0, 0, (0, 0, 0.24), Z, GAP)
    d('gold', lambda q: q.cyl(V(0, 0, 0.18), 0.172, 0.01, seg=20))
    d('crust', lambda q: [q.blob(V(math.cos(a) * 0.09, math.sin(a) * 0.09, 0.19), (0.05, 0.05, 0.04), seg=8, rings=5) for a in (0.3, 1.8, 3.2, 4.9)])
    folk('baker', 'paint', 'navy', x + 0.02, y + 0.68, 0, 0.8, 'hair_c', 'short', ((-0.17, -0.2, 0.5), (0.2, -0.22, 0.46)), chef)
    # its roof stands on four posts, and its sign on the roof
    zr = c0 + 1.18
    for s in (-1, 1):
        f = Fine()
        a, b = (x - 0.98, x - G) if s < 0 else (x + G, x + 0.98)
        f.px.box(V(a, y - 0.62, zr), V(b, y + 0.6, zr + 0.15), 0)
        f.look(lambda q: q.prism([V(a, y - 0.62, zr), V(a, y + 0.6, zr + 0.02), V(a, y + 0.6, zr + 0.1), V(a, y, zr + 0.15), V(a, y - 0.3, zr + 0.15), V(a, y - 0.62, zr + 0.06)], X * (b - a), 0.006))
        f.look(lambda q: [q.box(V(x + s * 0.8 - 0.025, v - 0.025, c0 + 0.5), V(x + s * 0.8 + 0.025, v + 0.025, zr + 0.02), 0) for v in (y - 0.38, y + 0.38)])
        p = part('snack_roof', 'canvas_a', f)
        scr(p, V(x + s * 0.72, y + 0.24, zr + 0.15), Z, True)
        q = Shape()
        for k in range(3):
            u = a + (b - a) * (k * 2 + (1 if s > 0 else 0)) / 6
            K.skin(q, lambda t, v: ((V(t, v, zr + 0.15 - 0.09 * max(0, (y - 0.3 - v) / 0.32)) if v < y else V(t, v, zr + 0.15 - 0.05 * (v - y) / 0.6)), Z), (u, u + (b - a) / 6), (y - 0.61, y + 0.59), (1, 8), 0.004)
            K.shell(q, lambda t, w: V(t, y - 0.624, zr + 0.06 - 0.15 * w), lambda t, w: V(t, y - 0.61, zr + 0.06 - 0.15 * w), (u, u + (b - a) / 6), (0, 1), (1, 1))
        deco(p, 'canvas_b', q)
        q = Shape()
        for k in range(3):
            u = a + (b - a) * (k * 2 + (0 if s > 0 else 1)) / 6
            K.shell(q, lambda t, w: V(t, y - 0.624, zr + 0.06 - 0.15 * w), lambda t, w: V(t, y - 0.61, zr + 0.06 - 0.15 * w), (u, u + (b - a) / 6), (0, 1), (1, 1))
        deco(p, 'canvas_a', q)
        bulbs(p, [V(a + (b - a) * (k + 0.5) / 8, y - 0.625, zr + 0.06) for k in range(8)], ('lamp', 'bulb_r'), 0.026)
        anchor(p, V(x + s * 0.3, y - 0.12, zr + 0.15), Z, 0 if s < 0 else 0.2)
    zs = zr + 0.15 + GAP
    p = part('snack_sign', 'spook_b', solid(V(x - 0.7, y - 0.29, zs), V(x + 0.7, y + 0.05, zs + 0.34), lambda q: q.box(V(x - 0.7, y - 0.18, zs + 0.03), V(x + 0.7, y - 0.06, zs + 0.34), 0.03).box(V(x - 0.5, y - 0.24, zs), V(x - 0.42, y + 0.0, zs + 0.05), 0).box(V(x + 0.42, y - 0.24, zs), V(x + 0.5, y + 0.0, zs + 0.05), 0)))
    scr(p, V(x, y - 0.12, zs + 0.34), Z, True)
    deco(p, 'lamp', K.letters(Shape(), 'OLIEBOLLEN', facing(V(x, y - 0.18, zs + 0.185), -Y), 0.155, 0.02, 0.004, 1.08))
    # candy floss
    x, y = 0.42, -3.0
    p, d = stand('floss_cart', 'gond_d', x, y, (0.27, 0.22), 0.44, lambda q: q.box(V(-0.27, -0.2, 0.1), V(0.27, 0.2, 0.4), 0.025).cyl(V(0, 0, 0.42), 0.2, 0.06, seg=22), at=(0, -0.21, 0.37), n=-Y)
    d('gold', lambda q: [K.torus(q, V(e * 0.29, 0.03, 0.13), 0.11, 0.013, axis=X, seg=20, ring=5) for e in (-1, 1)] + [K.bar(q, V(e * 0.29, 0.03 - math.cos(a) * 0.11, 0.13 - math.sin(a) * 0.11), V(e * 0.29, 0.03 + math.cos(a) * 0.11, 0.13 + math.sin(a) * 0.11), 0.01) for e in (-1, 1) for a in (0, math.pi / 3, 2 * math.pi / 3)])
    d('metal', lambda q: K.hoop(q, [(0.17, 0.43), (0.23, 0.43), (0.25, 0.52), (0.235, 0.52), (0.215, 0.45), (0.17, 0.45)], V(0, 0, 0), seg=24))
    d('sugar', lambda q: K.blend(q, [(V(0, 0, 0.56), (0.16, 0.16, 0.12)), (V(0.09, 0.03, 0.68), (0.12, 0.11, 0.1)), (V(-0.09, -0.02, 0.7), (0.12, 0.12, 0.1)), (V(0.0, 0.01, 0.8), (0.11, 0.1, 0.09))], 0.045))

    def floss(p, k):
        deco(p, 'sugar', Shape().blob(V(-0.2, -0.14, 0.66) * k, V(0.095, 0.09, 0.11) * k, seg=12, rings=8))
        deco(p, 'wood', Shape().cyl(V(-0.2, -0.14, 0.5) * k, 0.009 * k, 0.22 * k, seg=5))
    folk('floss_seller', 'pink', 'paint', x + 0.02, y + 0.5, 0, 0.72, 'hair', 'bun', ((-0.2, -0.14, 0.46), (0.16, -0.18, 0.44)), both(floss, cap('gond_d')))


def both(*fs):
    def on(p, k):
        for f in fs:
            f(p, k)
    return on


def chef(p, k):
    """A baker's hat, and tongs with an oil ball."""
    deco(p, 'white', Shape().cyl(V(0, 0.01, 0.755) * k, 0.08 * k, 0.09 * k, r2=0.09 * k, seg=16).blob(V(0, 0.01, 0.82) * k, V(0.115, 0.11, 0.055) * k, seg=14, rings=8))
    deco(p, 'metal', Shape().tube([V(0.2, -0.22, 0.46) * k, V(0.24, -0.34, 0.44) * k], [0.008 * k] * 2, seg=5))
    deco(p, 'crust', Shape().blob(V(0.25, -0.37, 0.44) * k, V(0.055, 0.055, 0.05) * k, seg=10, rings=6))


# ===================================================================== the rest of the fair =====================================================================
def fairground():
    # the high striker, with a mouse to help the slider along
    x, y = 0.18, -0.55
    p, d = stand('striker_base', 'wheel_b', x, y, (0.36, 0.42), 0.22, lambda q: q.box(V(-0.36, -0.42, 0), V(0.36, 0.42, 0.18), 0.03).cyl(V(0, -0.22, 0.19), 0.14, 0.06, seg=22), at=(0, -0.22, 0.22))
    d('black', lambda q: q.cyl(V(0, -0.22, 0.222), 0.1, 0.006, seg=20))
    zb = GZ + GAP + 0.22
    f = Fine()
    f.px.box(V(x - 0.2, y + 0.05, zb + GAP), V(x + 0.2, y + 0.39, zb + 2.0), 0)
    f.look(lambda q: q.box(V(x - 0.2, y + 0.15, zb + GAP - 0.03), V(x + 0.2, y + 0.29, zb + 2.0), 0.02).box(V(x - 0.24, y + 0.08, zb + GAP - 0.03), V(x + 0.24, y + 0.38, zb + 0.12), 0.02))
    t = part('striker_tower', 'gond_b', f)
    anchor(p, V(x, y + 0.22, zb), Z)
    scr(t, V(x - 0.2, y + 0.22, zb + 1.2), -X, True)
    anchor(t, V(x, y + 0.22, zb + 2.0), Z)
    g = [Shape(), Shape(), Shape()]
    for k in range(9):
        sb(g[min(2, k // 3)], x - 0.17, x - 0.05 - 0.008 * (8 - k), y + 0.138, y + 0.152, zb + 0.3 + k * 0.18, zb + 0.44 + k * 0.18)
    for q, m in zip(g, ('c_teal', 'canvas_b', 'red')):
        decal(deco(t, m, q))
    q = Shape()
    sb(q, x + 0.03, x + 0.09, y + 0.13, y + 0.152, zb + 0.16, zb + 1.95)
    deco(t, 'black', q)
    d = lambda m, fn: deco(t, m, K.place(fn_shape(fn), Matrix.Translation(V(x + 0.06, y + 0.12, zb + 1.02))))
    d('red', lambda q: q.box(V(-0.05, -0.035, 0), V(0.05, 0.02, 0.06), 0.01))
    mouse(d, 0.42, (0, -0.03, -0.15), 180, None)
    bulbs(t, [V(x + e * 0.2, y + 0.15, zb + 0.2 + 0.16 * k) for e in (-1, 1) for k in range(12)], ('lamp', 'bulb_r'), 0.024)
    p, d = K.thing(B, 'striker_bell', 'gold', V(x, y + 0.22, zb + 2.0 + GAP), (0.17, 0.17), 0.3, lambda q: q.lathe([(0.19, 0.04), (0.185, 0.07), (0.13, 0.14), (0.1, 0.24), (0.04, 0.3), (0.0, 0.3)], V(0, 0, 0), seg=22).cyl(V(0, 0, 0.02), 0.06, 0.04, seg=12), None, 0, 0, (0, 0, 0.3), Z, GAP)

    def hammer(p, k):
        deco(p, 'wood', Shape().tube([V(-0.05, -0.12, 0.62) * k, V(0.02, 0.18, 0.98) * k], [0.013 * k] * 2, seg=6))
        fr = Matrix.Translation(V(0.02, 0.18, 0.98) * k)
        deco(p, 'leather', K.place(Shape().cyl(V(0, 0, 0), 0.062 * k, 0.2 * k, axis=V(0, 0.77, -0.64), seg=14), fr))
    folk('strongest_of_the_village', 'c_plum', 'navy', x - 0.1, y - 0.9, 180, 0.78, 'hair_b', 'tails', ((-0.05, -0.12, 0.62), (0.03, -0.09, 0.68)), hammer)
    # the box office
    x, y = 0.52, 1.35
    p, d = stand('box_office', 'gond_c', x, y, (0.3, 0.28), 1.0, lambda q: q.box(V(-0.3, -0.28, 0), V(0.3, 0.28, 0.42), 0.02).box(V(-0.3, 0.2, 0.4), V(0.3, 0.28, 1.0), 0.01).box(V(-0.3, -0.28, 0.4), V(-0.24, 0.28, 1.0), 0.006).box(V(0.24, -0.28, 0.4), V(0.3, 0.28, 1.0), 0.006).box(V(-0.3, -0.34, 0.4), V(0.3, -0.2, 0.44), 0.008).box(V(-0.3, -0.28, 0.9), V(0.3, -0.2, 1.0), 0.006), at=(0, -0.28, 0.33), n=-Y)
    ghost(d, 0.92, (0, 0.02, 0.36), 0, ((-0.17, -0.2, 0.17), (0.17, -0.2, 0.17)), 'tired')
    d('gold', lambda q: [q.box(V(-0.28 + 0.14 * j, -0.286, 0.04), V(-0.21 + 0.14 * j, -0.279, 0.38), 0) for j in range(4) if j not in (1, 2)])
    B.anchor(p, V(x, y, GZ + GAP + 1.0), Z)
    p, d = K.thing(B, 'box_office_roof', 'canvas_a', V(x, y, GZ + 2 * GAP + 1.0), (0.4, 0.38), 0.18, lambda q: K.loft(q, [[V(e * a, f_ * b, z) for e, f_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, b, z in ((0.4, 0.38, 0), (0.4, 0.38, 0.03), (0.13, 0.12, 0.18))], False), None, 0, 0, (0, 0, 0.18), Z, GAP)
    d('spook_b', lambda q: q.box(V(-0.3, -0.42, -0.02), V(0.3, -0.36, 0.17), 0.012))
    text(p, 'lamp', 'KASSA', V(x, y - 0.42, GZ + 2 * GAP + 1.075), -Y, 0.12, 0.012, 0.003)
    # balloons
    x, y = -2.65, 0.12

    def balloons(p, k):
        r = random.Random(9)
        pos = [(0.0, 0.0, 1.62), (-0.2, 0.05, 1.48), (0.2, 0.0, 1.5), (0.04, -0.18, 1.45), (-0.1, 0.18, 1.72), (0.16, 0.16, 1.68), (-0.02, 0.02, 1.86)]
        qs = [Shape() for _ in range(4)]
        ln = Shape()
        h = V(-0.19, -0.12, 0.6)
        for i, (a, b, c) in enumerate(pos):
            o = V(a - 0.19, b - 0.1, c)
            qs[i % 4].blob(o * k, V(0.115, 0.115, 0.14) * k, seg=12, rings=8).cyl((o - Z * 0.145) * k, 0.02 * k, 0.025 * k, r2=0.004, seg=6)
            ln.tube([h * k, (o - Z * 0.15) * k], [0.004 * k] * 2, seg=4)
        for q, m in zip(qs, ('gond_a', 'gond_b', 'gond_c', 'sugar')):
            deco(p, m, q)
        deco(p, 'paint', ln)
    folk('balloon_seller', 'c_red', 'navy', x, y, 10, 0.76, 'hair_c', 'short', ((-0.19, -0.12, 0.6), (0.17, -0.1, 0.36)), both(balloons, cap('navy')))

    def ice(p, k):          # it was on the cone a moment ago
        deco(p, 'crust', Shape().cyl(V(-0.12, -0.2, 0.44) * k, 0.008 * k, 0.12 * k, r2=0.036 * k, seg=10))
    folk('child_with_a_cone', 'c_teal', 'c_red', -0.95, -0.6, -40, 0.54, 'hair_b', 'tails', ((-0.12, -0.2, 0.42), (0.17, -0.06, 0.38)), ice)
    p, d = stand('scoop', 'sugar', -1.42, -0.95, (0.17, 0.17), 0.17, lambda q: q.blob(V(0, 0, 0.055), (0.085, 0.085, 0.07), seg=14, rings=8).cyl(V(0, 0, 0.006), 0.13, 0.012, seg=16))
    K.cat(B, 'cat', V(-1.9, -0.72, GZ + GAP), 60, 'cat', 'white', 'sit', 0.95)
    # a ghost on its break, in the queue like everybody else
    p, d = stand('ghost_in_the_queue', 'ghost', -2.06, -3.12, (0.2, 0.2), 0.7, lambda q: q.cyl(V(0, 0, 0.02), 0.05, 0.035, r2=0.03, seg=10), turn=120)
    ghost(d, 1.1, (0, 0, 0.03), 0, ((-0.17, -0.12, 0.3), (0.15, -0.2, 0.33)), 'glad', seed=0)
    d('leather', lambda q: q.box(V(0.11, -0.27, 0.27), V(0.22, -0.2, 0.37), 0.012).tube([V(-0.1, -0.1, 0.42), V(0.05, 0.13, 0.36), V(0.14, -0.2, 0.36)], [0.008] * 3, seg=5))
    folk('visitor', 'c_yellow', 'navy', 2.1, 0.35, 200, 0.76, 'hair', 'short', ((-0.17, -0.06, 0.4), (0.2, -0.08, 0.44)))
    folk('small_visitor', 'c_red', 'denim', 2.52, 0.4, 170, 0.54, 'hair_b', 'bun', ((-0.2, -0.06, 0.52), (0.17, -0.06, 0.38)))
    # lamp posts with strings of bulbs
    posts = ((-4.45, -3.35), (-2.02, -1.48), (0.72, -1.55), (-4.45, 0.35), (4.42, -0.05))
    tops = [V(a, b, GZ + 2.05) for a, b in posts]
    for i, (a, b) in enumerate(posts):
        p, d = stand('lamp_post', 'spook_b', a, b, (0.17, 0.17), 0.32, lambda q: q.cyl(V(0, 0, 0.16), 0.17, 0.32, r2=0.15, seg=18).cyl(V(0, 0.09, 1.15), 0.026, 1.8, seg=8).box(V(-0.09, -0.0, 2.02), V(0.09, 0.18, 2.06), 0.01), at=(0, -0.05, 0.32))
        d('lamp', lambda q: q.blob(V(0, 0.09, 2.15), (0.1, 0.1, 0.1), seg=12, rings=8))
        for j in {0: (1, 3), 1: (2,), 2: (4,), 3: (), 4: ()}[i]:
            garland(p, tops[i] + Y * 0.09, tops[j] + Y * 0.09, 0.32, 12)


foundation()
soils()
dens()
canteen()
ground()
wheel()
carousel()
ghost_train()
stalls()
fairground()
K.fewer_shades((('black', 'rubber', 'hair', 'spook_b'), ('metal', 'steel'), ('paint', 'white', 'cloth', 'bone', 'hair_c', 'canvas_b'), ('wood', 'leather', 'crust'), ('red', 'c_red', 'wheel_b'), ('gold', 'c_yellow', 'gond_b', 'hair_b'), ('navy', 'denim', 'c_blue'), ('sugar', 'pink')))
B.join()
print('faces nobody sees:', K.cull_hidden())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.09, base=0.95, grain={'concrete': ((1.4, 1.4, 1.4), 0.12), 'paving': ((2, 2, 2), 0.08), 'wood': ((9, 9, 1.5), 0.12), 'deck': ((9, 1.5, 9), 0.1)})
    print('meshes saved:', K.mix_colours(ROOT, 'funfair'))
B.save(ROOT, 'funfair')
