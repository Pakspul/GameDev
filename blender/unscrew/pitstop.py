"""The pit stop for Unscrew: a slice of race track in which the Slechtvalk (Dutch for peregrine falcon, the fastest bird there is) stands on
its jacks in front of the pits. Its engine is a hamster in a wheel, its fuel is sunflower seeds, and it lies third, behind a snail and a
bath tub.

Nothing is static: track, basement, soil and foundation come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/pitstop.blend and exports games/unscrew/real/pitstop.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/pitstop.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: from the top down and from the outside in. The car goes from its fin to the engine cover to the hamster, and from the
halo to the driver to the tub; the floor comes last, and then the jacks. The pits open from the roof.

No deadlocks, because every screw points up, outwards, or down where nothing is below it (only the foundation):
  * what stands on something hides its anchors: car > jacks > ground > basement and soil > foundation;
  * nothing in front of the pits points back at them (+y): the far side of the car has its screws on top;
  * the timing tower never points at the pits (-x), whose right wall points at the tower.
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
RND = random.Random(7)


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, opacity
B = K.Build({
    'car': ('#d8352f', 0.36, 0.05), 'car_b': ('#f7f1e2', 0.42), 'car_c': ('#f3b52e', 0.45), 'carbon': ('#2b2e35', 0.5, 0.2), 'black': ('#202329', 0.6), 'rubber': ('#26282d', 0.92),
    'metal': ('#b4bac1', 0.35, 0.5), 'steel': ('#7b828c', 0.45, 0.4), 'copper': ('#c27a45', 0.35, 0.6), 'hot': ('#ff8a3c', 0.5, 0.0, 1.5),
    'glass': ('#bfe3ea', 0.06, 0.1, 0, 0.24), 'glass_d': ('#1d3145', 0.08, 0.3), 'paint': ('#f6f2e6', 0.65), 'yellow': ('#f4bb35', 0.5), 'red': ('#d2433a', 0.5),
    'wall': ('#f0ebe0', 0.65), 'wall_b': ('#cfc9bc', 0.7), 'frame': ('#2f4f7d', 0.5, 0.1), 'roof': ('#8a95a0', 0.7), 'floor': ('#c4c0b6', 0.6), 'tower': ('#31405a', 0.55, 0.1),
    'concrete': ('#bdb8ac', 0.9), 'concrete_b': ('#a6a094', 0.9), 'asphalt': ('#64676f', 0.95), 'asphalt_b': ('#565961', 0.95), 'tile': ('#9fd3dc', 0.35), 'tile_b': ('#e9f5f4', 0.35),
    'soil': ('#8a6248', 0.95), 'soil_b': ('#735038', 0.95), 'soil_c': ('#a57b5a', 0.95), 'rock': ('#9a948a', 0.95), 'grass': ('#7fae52', 0.95), 'leaf': ('#4f9a55', 0.9),
    'enamel': ('#fbfaf6', 0.22), 'water': ('#8fd3ea', 0.1, 0.1, 0, 0.6), 'foam': ('#ffffff', 0.8), 'wood': ('#c0925c', 0.85), 'leather': ('#9a6238', 0.65), 'sack': ('#d9bd8c', 0.95),
    'crew': ('#d8352f', 0.8), 'crew_b': ('#2f6cb3', 0.8), 'navy': ('#27375c', 0.8), 'denim': ('#4c6a94', 0.9), 'c_green': ('#3f9364', 0.7), 'c_plum': ('#8a4a86', 0.7), 'c_teal': ('#2b98a3', 0.65), 'c_cream': ('#ecdfc2', 0.75),
    'skin': ('#e3ab84', 0.7), 'skin_b': ('#8a5a3c', 0.7), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85), 'hair_c': ('#bbb8b2', 0.85), 'helmet': ('#fbfaf5', 0.35),
    'ham': ('#e0a052', 0.9), 'ham_b': ('#fbf0dc', 0.9), 'pink': ('#f2a29a', 0.7), 'mouse': ('#9d9aa3', 0.9), 'shell': ('#c9793f', 0.6), 'snail': ('#e6c88e', 0.6), 'duck': ('#ffd43c', 0.4), 'beak': ('#f28a2b', 0.5), 'cat': ('#6f6a70', 0.9), 'white': ('#f7f4ee', 0.85),
    'lamp': ('#fff2c4', 0.4, 0.0, 2.0), 'red_l': ('#ff5a46', 0.4, 0.0, 2.2), 'green_l': ('#59eb95', 0.4, 0.0, 2.0), 'screen': ('#6fd0ff', 0.4, 0.0, 1.4), 'led': ('#ffd25c', 0.4, 0.0, 1.8),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
G = 0.006     # half the seam between two slabs
GAP = 0.007   # what stands on something stands this far above it

# ===================================================================== the plan =====================================================================
# x: along the pit lane, the way the cars go (left to right); y: from the track (front) over the pit lane to the pits (back); z: up.
X0, X1, YY = -4.7, 4.7, 3.6
BZ0, BZ = 0.2, 0.45             # the foundation
AZ0, GZ = 1.357, 1.66           # the ground: its underside, and what everything stands on
HX, HY = 2.2, -0.3              # the basement lies to the left of HX and in front of HY; the rest is soil
YT, YP = -2.24, 0.95            # where the track ends and the pit lane begins, and where the pit lane ends
S = K.Site(B, GZ, GAP, G)
stand, folk = S.stand, S.folk


def text(host, m, s, at, d, h, depth=0.012, fat=0.003, spacing=1.05, mc=0.0):
    return K.text(B, host, m, s, facing(at, d), h, depth, fat, spacing, mc)


def flat_text(host, m, s, x, y, z, h, turn=0.0, fat=0.004):
    """Lettering on the ground, to be read from the front."""
    fr = Matrix.Translation(V(x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
    return decal(deco(host, m, K.letters(Shape(), s, fr, h, 0.006, fat, 1.05)))


DOWN = ((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4))


def helmet(m, visor='glass_d'):
    """A full-face helmet for somebody of folk()'s size."""
    def on(p, k):
        deco(p, m, Shape().blob(V(0, 0.005, 0.645) * k, (0.108 * k, 0.112 * k, 0.108 * k), seg=18, rings=11).box(V(-0.06, -0.115, 0.555) * k, V(0.06, -0.05, 0.6) * k, 0.012))
        deco(p, visor, Shape().blob(V(0, -0.022, 0.648) * k, (0.095 * k, 0.1 * k, 0.045 * k), seg=16, rings=8))
        deco(p, 'car_c', Shape().box(V(-0.016, -0.075, 0.715) * k, V(0.016, 0.1, 0.758) * k, 0.006))
    return on


def headset(p, k):
    deco(p, 'black', K.torus(Shape(), V(0, 0, 0.66) * k, 0.092 * k, 0.012 * k, axis=Y, seg=14, ring=5, a0=0, a1=180).cyl(V(-0.09, 0, 0.63) * k, 0.036 * k, 0.035 * k, axis=X, seg=10).cyl(V(0.09, 0, 0.63) * k, 0.036 * k, 0.035 * k, axis=X, seg=10).tube([V(0.09, -0.02, 0.62) * k, V(0.05, -0.1, 0.575) * k], [0.007 * k] * 2, seg=5))


def both(*fs):
    def on(p, k):
        for f in fs:
            f(p, k)
    return on


def hamster(d, k=1.0, at=(0, 0, 0), turn=0.0, run=False, m='ham'):
    """A hamster looking to -y, 0.3 high for k = 1; run stretches it out, for in a wheel."""
    fr = at_(at, turn, k)
    I = lambda fn: (lambda q: K.into(q, fn, fr))
    if run:
        h = V(0, -0.15, 0.17)
        d(m, I(lambda s: K.blend(s, [(V(0, 0.05, 0.13), (0.095, 0.15, 0.09)), (h, (0.08, 0.085, 0.075))], 0.035 / min(1, k) ** 0.6)))
        d('pink', I(lambda s: [s.tube([V(e * 0.05, a, 0.08), V(e * 0.06, a + b, 0.012)], [0.022, 0.014], seg=6) for e, a, b in ((-1, -0.09, -0.08), (1, -0.07, 0.07), (-1, 0.13, 0.09), (1, 0.12, -0.05))]))
        d('ham_b', I(lambda s: s.blob(V(0, 0.03, 0.09), (0.075, 0.13, 0.055), seg=10, rings=6).blob(h + V(0, -0.03, -0.03), (0.062, 0.06, 0.042), seg=10, rings=6)))
    else:
        h = V(0, -0.045, 0.225)
        d(m, I(lambda s: K.blend(s, [(V(0, 0.02, 0.1), (0.11, 0.105, 0.105)), (h, (0.088, 0.085, 0.078))], 0.035 / min(1, k) ** 0.6)))
        d('ham_b', I(lambda s: s.blob(V(0, -0.035, 0.1), (0.082, 0.075, 0.085), seg=10, rings=7).blob(h + V(0, -0.03, -0.03), (0.07, 0.062, 0.042), seg=10, rings=6)))
        d('pink', I(lambda s: [s.blob(V(e * 0.05, -0.09, 0.012), (0.026, 0.04, 0.016), seg=7, rings=4) for e in (-1, 1)] + [s.blob(V(e * 0.045, -0.11, 0.13), (0.018, 0.022, 0.018), seg=6, rings=4) for e in (-1, 1)]))
    d(m, I(lambda s: [s.blob(h + V(e * 0.06, 0.02, 0.07), (0.028, 0.013, 0.028), seg=8, rings=5) for e in (-1, 1)]))
    d('black', I(lambda s: [s.blob(h + V(e * 0.04, -0.072, 0.018), (0.012, 0.009, 0.014), seg=6, rings=4) for e in (-1, 1)] + [s.blob(h + V(0, -0.09, -0.004), (0.011, 0.008, 0.008), seg=6, rings=4)]))


# ===================================================================== under the ground =====================================================================
BXS = (X0, -1.55, 1.6, X1)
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
        if i < 3:           # drains in the basement's floor
            jt = Shape()
            K.joints(jt, a, min(b, HX), c, d, BZ, 0.8, 0.8, 0.004)
            decal(deco(p, 'concrete_b', jt))


def soils():
    zt = AZ0 - GAP
    # in front on the right, with a burrow in its right side; behind it plain; and behind the basement, with a burrow in its back
    a, b, c, d = HX + G, X1, -YY, HY - G
    f = Fine()
    K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 1, BZ + GAP, zt, 0.45, 2.85, 0.6, 1.26, 0.8, step=0.06, even=True)
    p = den_of['front'] = part('soil', 'soil', f)
    K.soil_face(B, p, V(a, c, 0), X, b - a, -Y, BZ, zt, RND, None, stones=('rock', 'wall_b'))
    K.soil_face(B, p, V(b, c, 0), Y, d - c, X, BZ, zt, RND, lambda u, z: 0.33 < u < 2.97, stones=('rock', 'wall_b'))
    scr(p, V((a + b) / 2, c, 0.9), -Y, True)
    scr(p, V(b - 0.4, c, 0.9), -Y, False, 0.4)
    anchor(p, V(a + 0.45, -1.2, zt), Z)
    anchor(S.at(3.2, -1.2, 'foundation'), V(3.2, -1.2, BZ), Z)
    q = Shape()                         # the basement's right wall
    sb(q, a - 0.012, a + 0.004, c, d, BZ + 0.02, zt - 0.01)
    decal(deco(p, 'wall', q))
    a, b, c, d = 0.4 + G, X1, HY + G, YY
    p = part('soil', 'soil', bx(a, b, c, d, BZ + GAP, zt), bev=0.02)
    K.soil_face(B, p, V(b, c, 0), Y, d - c, X, BZ, zt, RND, stones=('rock', 'wall_b'))
    K.soil_face(B, p, V(b, d, 0), -X, b - a, Y, BZ, zt, RND, stones=('rock', 'wall_b'))
    scr(p, V(b, 1.0, 0.9), X, True)
    scr(p, V(b, 2.4, 0.9), X, False, 0.3)
    scr(p, V(2.6, d, 0.9), Y, True)
    anchor(p, V(2.6, 1.6, zt), Z)
    anchor(S.at(2.6, 1.6, 'foundation'), V(2.6, 1.6, BZ), Z)
    back = [(p, a, HX, c)]
    a, b, c, d = X0, 0.4 - G, HY + G, YY
    f = Fine()
    K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 2, BZ + GAP, zt, 1.3, 4.0, 0.6, 1.26, 0.8, step=0.06, even=True)
    p = den_of['back'] = part('soil', 'soil', f)
    K.soil_face(B, p, V(b, d, 0), -X, b - a, Y, BZ, zt, RND, lambda u, z: 1.18 < u < 4.12, stones=('rock', 'wall_b'))
    K.soil_face(B, p, V(a, d, 0), -Y, d - c, -X, BZ, zt, RND, stones=('rock', 'wall_b'))
    scr(p, V(a, 0.8, 0.9), -X, True)
    scr(p, V(a, 2.6, 0.9), -X, False, 0.3)
    scr(p, V(a + 0.4, d, 0.9), Y, False, 0.2)
    anchor(p, V(-2.2, 0.35, zt), Z)
    anchor(S.at(-2.6, 0.8, 'foundation'), V(-2.6, 0.8, BZ), Z)
    back.append((p, a, b, c))
    for p, x0, x1, c in back:       # the back wall of the basement: tiled half way up, pipes and lamps
        q, w, j, pi, lm = Shape(), Shape(), Shape(), Shape(), Shape()
        sb(q, x0, x1, c - 0.012, c + 0.004, BZ + 0.02, zt - 0.01)
        sb(w, x0, x1, c - 0.018, c - 0.008, BZ + 0.02, BZ + 0.46)
        sb(w, x0, x1, c - 0.03, c - 0.008, BZ + 0.46, BZ + 0.485)
        decal(deco(p, 'wall', q))
        decal(deco(p, 'car_c', w))
        for k in range(1, 4):
            sb(j, x0, x1, c - 0.021, c - 0.016, BZ + k * 0.115 - 0.003, BZ + k * 0.115 + 0.003)
        decal(deco(p, 'wall_b', j))
        pi.cyl(V((x0 + x1) / 2, c - 0.07, 1.25), 0.035, x1 - x0 - 0.04, axis=X, seg=10)
        pi.cyl(V((x0 + x1) / 2, c - 0.06, 1.16), 0.022, x1 - x0 - 0.04, axis=X, seg=8)
        deco(p, 'copper', pi)
        n = max(1, round((x1 - x0) / 1.2))
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            sb(lm, x - 0.18, x + 0.18, c - 0.05, c - 0.008, 1.06, 1.1)
        deco(p, 'lamp', lm)


def dens():
    """The other pit stop: four mice change a wheel of a roller skate. And at the back two snails race, watched by a third."""
    zf = 0.6
    p = den_of['front']
    xb = X1 - 0.24
    y = lambda u: -YY + u

    def mouse(q):
        K.blend(q, [(V(0, 0.02, 0.13), (0.1, 0.09, 0.13)), (V(0, -0.02, 0.3), (0.075, 0.075, 0.07)), (V(0, -0.1, 0.285), (0.03, 0.05, 0.028)), (V(-0.1, -0.08, 0.16), (0.035, 0.05, 0.03)), (V(0.1, -0.08, 0.16), (0.035, 0.05, 0.03))], 0.028)

    def face(d, m='crew'):
        d('mouse', lambda s: [s.cyl(V(k * 0.07, 0.005, 0.385), 0.055, 0.016, axis=Y, seg=16) for k in (-1, 1)])
        d('pink', lambda s: [s.cyl(V(k * 0.07, -0.005, 0.385), 0.038, 0.012, axis=Y, seg=14) for k in (-1, 1)] + [s.blob(V(0, -0.152, 0.29), (0.014,) * 3, seg=7, rings=5), s.tube([V(0.05, 0.08, 0.04), V(0.16, 0.12, 0.05), V(0.2, 0.06, 0.12)], [0.014, 0.011, 0.005], seg=6)])
        d('black', lambda s: [s.blob(V(k * 0.032, -0.082, 0.325), (0.011, 0.009, 0.013), seg=6, rings=4) for k in (-1, 1)])
        d(m, lambda s: K.hoop(s, [(0.088, 0), (0.1, 0), (0.1, 0.09), (0.088, 0.09)], V(0, 0.02, 0.1), seg=16))
    q, g, d = K.den(B, p, 'mouse_mechanic', 'mouse', V(xb, y(0.82), zf), 0.18, 0.18, mouse, 90, 0.46, GAP)
    face(d)
    d('steel', lambda s: s.box(V(-0.17, -0.13, 0.15), V(0.12, -0.105, 0.175), 0).cyl(V(-0.18, -0.118, 0.163), 0.028, 0.025, axis=Y, seg=8))

    def skate(s):
        s.box(V(-0.42, -0.14, 0.13), V(0.42, 0.24, 0.17), 0.012)
        s.box(V(-0.3, -0.1, 0.09), V(-0.22, 0.2, 0.14), 0).box(V(0.22, -0.1, 0.09), V(0.3, 0.2, 0.14), 0)
        s.box(V(-0.1, -0.17, 0.05), V(0.1, -0.05, 0.3), 0.02)
    q, g, d = K.den(B, p, 'roller_skate', 'steel', V(xb, y(1.62), zf), 0.44, 0.2, skate, 90, 0.5, GAP)
    ty, hb = [(-0.26, -0.13), (-0.26, 0.21), (0.26, 0.21)], []
    d('car_c', lambda s: [s.cyl(V(x, yy, 0.085), 0.082, 0.07, axis=Y, seg=18, bev=0.012) for x, yy in ty])
    d('metal', lambda s: [s.cyl(V(x, yy, 0.085), 0.03, 0.085, axis=Y, seg=10) for x, yy in ty + [(0.26, -0.1)]])
    d('car', lambda s: s.box(V(-0.4, -0.12, 0.17), V(0.42, 0.22, 0.2), 0.01).box(V(0.3, -0.12, 0.17), V(0.42, 0.22, 0.42), 0.03).box(V(-0.42, -0.12, 0.17), V(-0.3, 0.22, 0.3), 0.03))
    d('car_b', lambda s: s.box(V(-0.36, -0.126, 0.225), V(-0.33, 0.226, 0.25), 0).cyl(V(0.36, -0.125, 0.33), 0.05, 0.012, axis=Y, seg=16))
    d('black', lambda s: K.letters(s, '7', facing(V(0.36, -0.132, 0.33), -Y), 0.06, 0.004))
    q, g, d = K.den(B, p, 'mouse_with_wheel', 'mouse', V(xb, y(2.42), zf), 0.18, 0.2, mouse, 98, 0.46, GAP)
    face(d)
    d('car_c', lambda s: s.cyl(V(0, -0.16, 0.17), 0.082, 0.07, axis=Y, seg=18, bev=0.012))
    d('metal', lambda s: s.cyl(V(0, -0.16, 0.17), 0.03, 0.085, axis=Y, seg=10))
    # a string of flags over the pit
    fl = [Shape(), Shape()]
    for k in range(11):
        u = 0.62 + k * 0.2
        zz = 1.2 - 0.05 * (1 - ((k - 5) / 5) ** 2)
        a = V(X1 - 0.1, y(u), zz)
        fl[k % 2].prism([a, a + Y * 0.12, a + Y * 0.06 - Z * 0.11], X * 0.006)
    deco(p, 'car', fl[0])
    deco(p, 'car_b', fl[1])

    p = den_of['back']
    xx = lambda u: 0.4 - G - u
    yb = YY - 0.24
    for k, (u, m) in enumerate(((1.72, 'snail'), (2.52, 'snail'))):
        q, g, d = K.den(B, p, 'racing_snail', m, V(xx(u), yb, zf), 0.3, 0.18, lambda s: s.box(V(-0.3, -0.16, 0), V(0.3, 0.24, 0.05), 0.02).box(V(-0.12, -0.17, 0.02), V(0.12, -0.08, 0.29), 0.03), 180, 0.5, GAP)
        snail(d, 0.95, (0.0, 0.06, 0.05), 90)
        d('paint', lambda s: s.box(V(-0.09, -0.176, 0.06), V(0.09, -0.168, 0.12), 0).box(V(-0.09, -0.176, 0.22), V(0.09, -0.168, 0.27), 0))
        d(('car', 'crew_b')[k], lambda s: K.into(s, lambda t: t.blob(V(0, 0, 0), (0.05, 0.05, 0.04), seg=12, rings=7), Matrix.Translation(V(0.2, 0.06, 0.27))))
    q, g, d = K.den(B, p, 'snail_with_flag', 'wood', V(xx(3.42), yb, zf), 0.22, 0.17, lambda s: s.box(V(-0.22, -0.17, 0), V(0.22, 0.24, 0.12), 0.012).box(V(-0.1, -0.175, 0.1), V(0.1, -0.1, 0.27), 0.01), 180, 0.5, GAP)
    snail(d, 0.8, (0.03, 0.08, 0.12), 20)
    d('metal', lambda s: s.cyl(V(-0.17, 0.02, 0.3), 0.009, 0.38, seg=6))
    chequers(lambda m, fn: d(m, fn), V(-0.17, 0.02, 0.36), V(0, -1, 0), 0.16, 0.12, 4, 3)


def chequers(d, o, ex, w, h, nx, ny, wave=0.0):
    """A chequered flag from its lower corner o along ex, on both sides."""
    ex = ex.normalized()
    n = ex.cross(Z)
    P = lambda i, j: o + ex * (w * i / nx) + Z * (h * j / ny) + n * (wave * math.sin(i * 1.3))

    def half(k):
        def fn(q):
            for i in range(nx):
                for j in range(ny):
                    if (i + j) % 2 == k:
                        c = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
                        q.prism([v - n * 0.004 for v in c], n * 0.008)
        return fn
    d('paint', half(0))
    d('black', half(1))


def basement():
    z = BZ

    def st(name, m, x, y, half, h, look, **k):
        return stand(name, m, x, y, half, h, look, S.at(x, y, 'foundation'), z, **k)
    # the spare engines, asleep in their racks
    for k, x in enumerate((-3.85, -2.55)):
        p, d = st('engine_rack', 'steel', x, -0.75, (0.56, 0.24), 0.74, lambda q: [q.box(V(-0.56, -0.24, zz), V(0.56, 0.24, zz + 0.03), 0) for zz in (0.02, 0.36, 0.71)] + [q.box(V(a - 0.018, b - 0.018, 0), V(a + 0.018, b + 0.018, 0.72), 0) for a in (-0.54, 0, 0.54) for b in (-0.22, 0.22)], at=(0, 0, 0.74), more=(((0.0, -0.24, 0.5), -Y, 0.3),))
        for i, (a, b) in enumerate(((-0.27, 0.05), (0.27, 0.05), (-0.27, 0.39), (0.27, 0.39))):
            if (k, i) == (1, 1):
                d('paint', lambda q: q.box(V(0.16, -0.246, 0.14), V(0.38, -0.24, 0.24), 0))      # out: it's in the car
                continue
            hamster(d, 0.72, (a, 0.02, b), (15, -20, 0, 30)[i])
        d('sack', lambda q: [q.blob(V(a, 0, b + 0.012), (0.2, 0.17, 0.035), seg=14, rings=5) for a, b in ((-0.27, 0.05), (0.27, 0.05), (-0.27, 0.39), (0.27, 0.39))])
        d('metal', lambda q: [q.box(V(s * 0.27 + j * 0.062 - 0.004, -0.232, zz + 0.03), V(s * 0.27 + j * 0.062 + 0.004, -0.224, zz + 0.33), 0) for s in (-1, 1) for zz in (0.02, 0.36) for j in range(-4, 5) if not (k == 1 and s == 1 and zz < 0.1) and j % 2 == 0])
        if k == 0:
            text(p, 'paint', 'RESERVEMOTOREN', V(x, -0.75 - 0.243, z + GAP + 0.725), -Y, 0.05, 0.006, 0.0)
        else:
            text(p, 'red', 'WEG', V(x + 0.27, -0.75 - 0.247, z + GAP + 0.19), -Y, 0.06, 0.004, 0.0)
    # the test bench: a hamster in a wheel, and a clipboard
    x, y = -0.75, -1.05
    p, d = st('test_bench', 'crew_b', x, y, (0.42, 0.28), 0.66, lambda q: q.box(V(-0.42, -0.28, 0), V(0.42, 0.28, 0.12), 0.02).box(V(0.24, -0.2, 0.1), V(0.42, 0.2, 0.66), 0.02).box(V(-0.42, 0.18, 0.1), V(-0.34, 0.26, 0.5), 0.01), at=(0.3, 0, 0.66), more=(((0.33, -0.28, 0.15), -Y, 0.6),))
    hamster_wheel(d, V(-0.08, 0, 0.39), 0.25, 0.26)
    hamster(d, 0.8, (-0.08, 0, 0.165), 90, True)
    d('screen', lambda q: q.box(V(0.27, -0.208, 0.4), V(0.39, -0.198, 0.56), 0))
    d('red_l', lambda q: q.cyl(V(0.33, -0.205, 0.3), 0.03, 0.02, axis=Y, seg=12))
    text(p, 'paint', '12 PK', V(x - 0.1, y - 0.283, z + GAP + 0.06), -Y, 0.07, 0.006, 0.001)

    def coat(p, k):
        deco(p, 'wood', Shape().box(V(-0.09, -0.215, 0.4) * k, V(0.09, -0.2, 0.56) * k, 0))
        deco(p, 'paint', Shape().box(V(-0.075, -0.222, 0.41) * k, V(0.075, -0.214, 0.54) * k, 0))
        deco(p, 'black', K.torus(K.torus(Shape(), V(-0.032, -0.085, 0.635) * k, 0.024 * k, 0.005 * k, axis=Y, seg=12, ring=4), V(0.032, -0.085, 0.635) * k, 0.024 * k, 0.005 * k, axis=Y, seg=12, ring=4))
    folk('engine_doctor', 'paint', 'denim', x + 0.92, y - 0.05, -35, 0.64, 'hair_c', 'bun', ((-0.1, -0.18, 0.42), (0.1, -0.18, 0.44)), coat, S.at(x + 0.92, y, 'foundation'), z)
    # fuel: sunflower seeds
    for x, y, t, mc in ((-4.3, -2.2, 8, 0), (-3.75, -2.45, -12, 0.2)):
        p, d = st('fuel_sack', 'sack', x, y, (0.2, 0.17), 0.5, lambda q: q.box(V(-0.2, -0.15, 0), V(0.2, 0.15, 0.4), 0.07).box(V(-0.1, -0.08, 0.36), V(0.1, 0.08, 0.5), 0.04), turn=t, mc=mc)
        sunflower(d, V(0, -0.155, 0.22), 0.1)
        d('leather', lambda q: K.torus(q, V(0, 0, 0.41), 0.09, 0.016, seg=14, ring=5))
    x, y = -3.0, -2.85
    p, d = st('seed_bin', 'c_green', x, y, (0.4, 0.27), 0.42, lambda q: q.box(V(-0.4, -0.27, 0), V(0.4, 0.27, 0.36), 0.03).box(V(-0.12, -0.12, 0.3), V(0.12, 0.12, 0.42), 0.012), at=(0, 0, 0.42), more=(((0.24, -0.27, 0.27), -Y, 0.2),))
    r = random.Random(3)
    d('black', lambda q: [q.blob(V(r.uniform(-0.35, 0.35), r.uniform(-0.22, 0.22), 0.36 + r.uniform(0, 0.025)), (0.035, 0.017, 0.012), seg=5, rings=3) for _ in range(46)])
    d('paint', lambda q: [q.blob(V(r.uniform(-0.35, 0.35), r.uniform(-0.22, 0.22), 0.365 + r.uniform(0, 0.025)), (0.032, 0.015, 0.012), seg=5, rings=3) for _ in range(24)])
    text(p, 'paint', 'BENZINE', V(x - 0.14, y - 0.273, z + GAP + 0.2), -Y, 0.085, 0.006, 0.001)
    # winter tyres, a cat on a stack of them, and the night shift in a hammock made of one
    for x, y, n, mc in ((-1.75, -2.75, 3, 0), (-0.95, -3.05, 4, 0.15)):
        p, d = st('spare_tyres', 'rubber', x, y, (0.3, 0.3), n * 0.16, lambda q: [K.hoop(q, [(0.15, 0.005), (0.27, 0.005), (0.3, 0.035), (0.3, 0.12), (0.27, 0.15), (0.15, 0.15)], V(0, 0, k * 0.16), seg=24) for k in range(n)], at=False, mc=mc)
        d(('car_c', 'car_b')[n - 3], lambda q: [K.hoop(q, [(0.295, 0.06), (0.306, 0.06), (0.306, 0.095), (0.295, 0.095)], V(0, 0, k * 0.16), seg=24) for k in range(n)])
        zz = n * 0.16
        d('wood', lambda q: q.cyl(V(0, 0, zz - 0.02), 0.24, 0.036, seg=20))
        if n == 3:
            anchor(p, V(x, y, z + GAP + zz), Z)
            K.cat(B, 'cat', V(x, y, z + 2 * GAP + zz), 20, 'cat', 'white', 'curl', 1.15)
        else:
            scr(p, V(x, y, z + GAP + zz), Z, True, mc)
        scr(p, V(x, y - 0.3, z + GAP + 0.35), -Y, False, mc + 0.2)
    # tea, for whoever is waiting for a job
    x, y = 0.55, -2.55
    p, d = st('tea_table', 'wood', x, y, (0.36, 0.26), 0.36, lambda q: q.box(V(-0.36, -0.26, 0.31), V(0.36, 0.26, 0.36), 0.012).box(V(-0.3, -0.2, 0), V(-0.25, 0.2, 0.33), 0).box(V(0.25, -0.2, 0), V(0.3, 0.2, 0.33), 0).box(V(-0.3, -0.03, 0.1), V(0.3, 0.03, 0.14), 0), at=(0.2, -0.08, 0.36))
    d('enamel', lambda q: q.lathe([(0.05, 0.36), (0.085, 0.4), (0.08, 0.47), (0.04, 0.5), (0.012, 0.53)], V(-0.17, 0.05, 0), seg=16).tube([V(-0.24, 0.05, 0.41), V(-0.3, 0.05, 0.47)], [0.018, 0.012], seg=7).cyl(V(-0.16, -0.16, 0.385), 0.034, 0.05, seg=12).cyl(V(0.02, 0.12, 0.385), 0.034, 0.05, seg=12))
    d('leather', lambda q: [q.cyl(V(-0.02 + 0.05 * j, -0.12 + 0.02 * j, 0.366), 0.03, 0.012, seg=12) for j in range(3)])
    for nm, xx, t, hair, sk in (('tea_drinker', x - 0.68, 90, 'hair', 'c_teal'), ('tea_pourer', x + 0.7, -90, 'hair_b', 'c_plum')):
        p, d = st(nm, 'rubber', xx, y, (0.24, 0.24), 0.66, lambda q: K.hoop(q, [(0.12, 0.005), (0.22, 0.005), (0.24, 0.035), (0.24, 0.13), (0.22, 0.16), (0.12, 0.16)], V(0, 0, 0), seg=24), at=(0, 0, 0.66))
        d('wood', lambda q: q.cyl(V(0, 0, 0.15), 0.2, 0.03, seg=20))
        h = K.human(B, p, at_(V(xx, y, z + 0.19), t, 0.82), 'crew', legs='down', lean=4, trousers='navy', hair=hair, arms=((-0.15, -0.2, 0.18), (0.13, -0.24, 0.24)))
        deco(p, sk, K.place(Shape().cyl(V(0, 0, 0.47), 0.09, 0.06, seg=18).blob(V(0, -0.08, 0.455), (0.07, 0.06, 0.012), seg=12, rings=5), h))
    # a machine that sells what a hamster likes
    x, y = 1.7, -0.78
    p, d = st('vending_machine', 'car', x, y, (0.3, 0.22), 0.8, lambda q: q.box(V(-0.3, -0.22, 0), V(0.3, 0.22, 0.8), 0.025), at=(0.2, -0.22, 0.4), n=-Y)
    d('glass_d', lambda q: q.box(V(-0.26, -0.228, 0.3), V(0.08, -0.21, 0.66), 0))
    d('car_c', lambda q: [q.blob(V(-0.2 + 0.075 * i, -0.234, 0.36 + 0.11 * j), (0.024, 0.012, 0.032), seg=8, rings=5) for i in range(4) for j in range(3)])
    d('lamp', lambda q: q.box(V(-0.26, -0.23, 0.69), V(0.26, -0.215, 0.77), 0))
    d('black', lambda q: q.box(V(-0.2, -0.23, 0.08), V(0.16, -0.21, 0.2), 0))
    text(p, 'red', 'NOOTJES', V(x, y - 0.232, z + GAP + 0.73), -Y, 0.055, 0.004, 0.001)
    # columns that carry the track
    for x in (-4.42, 1.3):
        p, d = st('column', 'concrete', x, -3.33, (0.17, 0.17), AZ0 - 2 * GAP - z, lambda q: q.box(V(-0.15, -0.15, 0), V(0.15, 0.15, AZ0 - 2 * GAP - z), 0.02).box(V(-0.17, -0.17, 0.78), V(0.17, 0.17, AZ0 - 2 * GAP - z), 0.012), at=(0, -0.17, 0.5), n=-Y)
        q = Shape()
        K.stripes(q, facing(V(x, -3.481, 0.62), -Y), 0.3, 0.24, 0.1)
        decal(deco(p, 'car', q))


def sunflower(d, c, r):
    """A sunflower on something's front, the badge of the fuel."""
    d('car_c', lambda q: [K.leaf(q, c + V(math.cos(a) * r * 0.78, -0.004, math.sin(a) * r * 0.78), V(math.cos(a), 0, math.sin(a)) * r * 0.36, V(-math.sin(a), 0, math.cos(a)) * r * 0.2) for a in (k * math.pi / 7 for k in range(14))], True)
    d('leather', lambda q: q.blob(c, (r * 0.5, 0.012, r * 0.5), seg=14, rings=6))


def hamster_wheel(d, c, r, w):
    """The wheel a hamster runs in: two rings, rungs and spokes, turning round y."""
    d('metal', lambda q: [K.torus(q, c + Y * s * w / 2, r, 0.013, axis=Y, seg=30, ring=6) for s in (-1, 1)] + [q.cyl(c, 0.022, w + 0.1, axis=Y, seg=10)])
    d('metal', lambda q: [q.cyl(c + V(math.cos(a) * r, 0, math.sin(a) * r), 0.007, w, axis=Y, seg=5) for a in (2 * math.pi * k / 26 for k in range(26))])
    d('steel', lambda q: [K.bar(q, c + V(-math.cos(a) * r, w / 2, -math.sin(a) * r), c + V(math.cos(a) * r, w / 2, math.sin(a) * r), 0.012, side=Y) for a in (0.3, 0.3 + math.pi / 3, 0.3 + 2 * math.pi / 3)])


# ===================================================================== the ground =====================================================================
def ground():
    zm = (AZ0 + GZ) / 2
    rows = [(-YY, YT, (X0, -1.5, 1.7, X1)), (YT, YP, (X0, 0.25, X1)), (YP, YY, (X0, -1.55, 2.2, X1))]
    for i, (p, a, b, c, d) in enumerate(S.slabs('ground', rows, AZ0, GZ, lambda a, b, c, d: 'concrete' if c > 0.9 else 'asphalt')):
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
        jt, pt = Shape(), Shape()
        if i > 4:
            K.joints(jt, a, b, c, d, GZ, 0.9, 0.9, 0.005)
            decal(deco(p, 'concrete_b', jt))
        else:
            for _ in range(5):
                u, v = RND.uniform(a + 0.2, b - 0.6), RND.uniform(c + 0.3, d - 0.5)
                sb(pt, u, u + RND.uniform(0.2, 0.5), v, v + RND.uniform(0.1, 0.3), GZ - 0.004, GZ + 0.0015)
            decal(deco(p, 'asphalt_b', pt))
        if i < 3:           # kerbs, the racing line in rubber, and the start
            kr, kw, rl = Shape(), Shape(), Shape()
            n = round((b - a) / 0.24)
            for k in range(n):
                u = a + (b - a) * k / n
                sb(kr if k % 2 else kw, u, u + (b - a) / n, -YY + 0.012, -YY + 0.18, GZ - 0.01, GZ + 0.022)
            deco(p, 'car', kr)
            deco(p, 'paint', kw)
            for yy in (-3.12, -2.78):
                sb(rl, a, b, yy - 0.09, yy + 0.09, GZ - 0.004, GZ + 0.002)
            decal(deco(p, 'asphalt_b', rl))
        if i == 0:
            bl, wh = Shape(), Shape()
            for r in range(3):
                for k in range(9):
                    sb(bl if (r + k) % 2 else wh, -4.35 + r * 0.13, -4.22 + r * 0.13, -3.4 + k * 0.126, -3.4 + (k + 1) * 0.126, GZ - 0.004, GZ + 0.004)
            decal(deco(p, 'black', bl))
            decal(deco(p, 'paint', wh))
        if i in (3, 4):     # the edge of the fast lane, and the box the car should stop in
            ln, yl = Shape(), Shape()
            sb(ln, a, b, 0.78, 0.82, GZ - 0.004, GZ + 0.003)
            decal(deco(p, 'paint', ln))
            for x0, x1, y0, y1 in ((-2.55, 2.35, -1.6, -1.56), (-2.55, 2.35, 0.62, 0.66), (-2.55, -2.51, -1.56, 0.62), (2.31, 2.35, -1.56, 0.62)):
                u0, u1 = max(a, x0), min(b, x1)
                if u1 > u0:
                    sb(yl, u0, u1, y0, y1, GZ - 0.004, GZ + 0.0035)
            decal(deco(p, 'car_c', yl))
    flat_text(S.at(3.4, 0.35), 'paint', '60', 3.1, 0.2, GZ, 0.34, 90)


# ===================================================================== the car =====================================================================
# Its own axes: x along it (the nose at +x), y across, z up from the bottom of its floor.
CX, CY, F0 = -0.15, -0.46, GZ + 0.3


def c(x, y, z):
    return V(CX + x, CY + y, F0 + z)


def sq(a, p):
    """A point on a square with round corners, p = 2 a circle: a in degrees, 0 at +y and 90 on top."""
    t = math.radians(a)
    f = lambda v: math.copysign(abs(v) ** (2 / p), v)
    return f(math.cos(t)), f(math.sin(t))


def body(q, rows, n=26, p=3.0, m=5):
    """A smooth closed body along x through rows (x, y, half width, bottom, top)."""
    f = K.Curve(rows)
    xs = [u for a, b in zip(rows, rows[1:]) for u in K.span(a[0], b[0], m)[:-1]] + [rows[-1][0]]
    rings = []
    for x in xs:
        y, w, z0, z1 = f(x)
        rings.append([c(x, y + w * sq(360 * k / n, p)[0], (z0 + z1) / 2 + (z1 - z0) / 2 * sq(360 * k / n, p)[1]) for k in range(n)])
    return K.loft(q, rings)


class Arch:
    """A cover like a tunnel along x: rows (x, y, half width, height) above z0. (x, a, d) -> the point at a degrees, 0 at +y, 90 on top."""

    def __init__(self, rows, z0, p=3.2):
        self.f, self.z0, self.p, self.r = K.Curve(rows), z0, p, rows

    def at(self, x, a, d=0.0):
        y, w, h = self.f(x)
        u, v = sq(a, self.p)
        return c(x, y + (w + d) * u, self.z0 + (h + d) * max(v, 0.0))

    def __call__(self, x, a):
        t = (self.at(x, min(a + 1, 180)) - self.at(x, max(a - 1, 0)))
        n = t.cross(self.at(min(x + 0.01, self.r[-1][0]), a) - self.at(max(x - 0.01, self.r[0][0]), a)).normalized()
        o = self.at(x, a, 0.05) - self.at(x, a)
        return self.at(x, a), n if n.dot(o) > 0 else -n

    def cover(self, sh, x0, x1, th=0.05, nx=10, na=18):
        A = [180 * k / na for k in range(na + 1)]
        K.slab_into(sh.bm, [[self.at(x, a) for a in A] for x in K.span(x0, x1, nx)], [[self.at(x, a, -th) for a in A] for x in K.span(x0, x1, nx)])
        K.slab_into(sh.px.bm, [[self.at(x, a) for a in A[::2]] for x in K.span(x0, x1, 4)], [[self.at(x, a, -th) for a in A[::2]] for x in K.span(x0, x1, 4)])
        return sh

    def end(self, sh, x, th, d=0.0):
        """A wall across the tunnel at x, th thick towards +x."""
        P = [self.at(x, 180 * k / 18, d) for k in range(19)]
        sh.prism(P, X * th)
        return sh


POD = {s: Arch([(-0.85, s * 0.4, 0.11, 0.2), (-0.45, s * 0.49, 0.19, 0.37), (0.0, s * 0.53, 0.225, 0.43), (0.5, s * 0.535, 0.22, 0.43)], 0.165, 4.0) for s in (-1, 1)}
COVER = Arch([(-1.3, 0, 0.15, 0.34), (-1.0, 0, 0.23, 0.86), (-0.62, 0, 0.3, 0.88), (-0.3, 0, 0.31, 0.88)], 0.165, 2.6)


def car():
    fz = 0.15
    # the floor: a plank of carbon with a step round it
    out = [(1.1, -0.27), (0.62, -0.74), (-0.72, -0.76), (-0.98, -0.4), (-1.72, -0.4), (-1.72, 0.4), (-0.98, 0.4), (-0.72, 0.76), (0.62, 0.74), (1.1, 0.27)]
    f = Fine()
    f.prism([c(x, y, 0) for x, y in out], Z * fz, 0.02)
    fl = part('car_floor', 'carbon', f)
    ed = Shape()
    for s in (-1, 1):
        K.bar(ed, c(0.6, s * 0.75, fz - 0.03), c(-0.7, s * 0.765, fz - 0.03), 0.012, 0.03)
        for k in range(5):
            K.bar(ed, c(0.66 + 0.05 * k, s * (0.7 - 0.05 * k), 0.12), c(0.7 + 0.05 * k, s * (0.62 - 0.05 * k), 0.26), 0.008, 0.06, side=X)
    deco(fl, 'car_c', ed)
    # the diffuser at the back
    df = Shape()
    for k in range(6):
        y = -0.34 + k * 0.136
        df.prism([c(-1.7, y, 0.0), c(-1.98, y, 0.1), c(-1.98, y, 0.2), c(-1.7, y, 0.14)], Y * 0.014)
    df.prism([c(-1.68, -0.38, 0.1), c(-2.0, -0.38, 0.18), c(-2.0, -0.38, 0.2), c(-1.68, -0.38, 0.14)], Y * 0.76)
    deco(fl, 'black', df)
    # the tub the driver sits in
    t = Fine()
    t.px.box(c(-0.28, -0.29, fz + GAP), c(1.15, 0.29, 0.31), 0).box(c(0.8, -0.27, 0.3), c(1.15, 0.27, 0.5), 0).box(c(-0.28, -0.3, 0.3), c(0.82, -0.24, 0.46), 0).box(c(-0.28, 0.24, 0.3), c(0.82, 0.3, 0.46), 0)
    W = K.Curve([(-0.28, 0.3, 0.46), (0.5, 0.305, 0.48), (1.15, 0.255, 0.47)])

    def side(x, k):
        w, h = W(x)
        a = -90 + 90 * k
        u, v = sq(a, 4.5)
        return w * u, fz + GAP + 0.12 + (0.12 * v if v < 0 else (h - 0.28) * (k - 1) / 1)
    for s in (-1, 1):
        pts = lambda x, th: [c(x, s * (side(x, k)[0] - (th if k > 0.45 else 0)), side(x, k)[1] + (th if k < 0.9 else 0)) for k in K.span(0, 2, 10)]
        t.look(lambda q: K.slab_into(q.bm, [pts(x, 0) for x in K.span(-0.28, 1.15, 10)], [pts(x, 0.05) for x in K.span(-0.28, 1.15, 10)]))
    t.look(lambda q: q.box(c(-0.27, -0.27, 0.2), c(1.14, 0.27, 0.31), 0).box(c(0.8, -0.24, 0.3), c(1.15, 0.24, 0.49), 0.02))
    tub = part('tub', 'car', t)
    anchor(fl, c(0.45, 0, fz), Z)
    anchor(tub, c(1.15, 0, 0.33), X)
    dash = Shape().box(c(0.74, -0.23, 0.3), c(0.81, 0.23, 0.46), 0.01)
    deco(tub, 'black', dash)
    deco(tub, 'screen', Shape().box(c(0.733, -0.08, 0.36), c(0.742, 0.08, 0.43), 0))
    for s in (-1, 1):
        text(tub, 'car_b', 'SNELLE HENK', c(0.83, s * 0.302, 0.4), Y * s, 0.05, 0.006, 0.001)
    # the driver, who has time for a cup of tea
    x = 0.2
    p, d = K.thing(B, 'driver', 'black', c(x, 0, 0.31 + GAP), (0.17, 0.17), 0.56, lambda q: q.box(V(-0.15, 0.02, 0), V(0.15, 0.2, 0.1), 0.03).box(V(-0.15, 0.14, 0.02), V(0.15, 0.2, 0.42), 0.03), tub, 90)
    h = K.human(B, p, at_(c(x - 0.02, 0, 0.37), 90, 0.9), 'car', legs='out', lean=-6, trousers='car', hair=None, arms=((-0.09, -0.26, 0.2), (0.14, -0.2, 0.31)))
    I = lambda fn: K.place(fn(Shape()), h)
    deco(p, 'car_b', I(lambda q: q.blob(V(0, 0.005, 0.42), (0.11, 0.115, 0.112), seg=20, rings=12)))
    deco(p, 'car_c', I(lambda q: q.box(V(-0.018, -0.07, 0.505), V(0.018, 0.1, 0.545), 0.006)))
    deco(p, 'car', I(lambda q: [q.box(V(s * 0.055 - 0.01, -0.06, 0.49), V(s * 0.055 + 0.01, 0.1, 0.525), 0.005) for s in (-1, 1)] and q))
    fr = at_(c(x - 0.02, 0, 0.37), 90, 0.9)
    deco(p, 'enamel', K.place(Shape().cyl(V(0.15, -0.22, 0.34), 0.036, 0.055, r2=0.044, seg=14).cyl(V(0.15, -0.22, 0.307), 0.06, 0.008, seg=16), fr))
    deco(p, 'black', K.place(K.torus(Shape(), V(-0.02, -0.3, 0.2), 0.075, 0.014, axis=V(0, 1, 0.5), seg=20, ring=6), fr))
    # the bodywork round the cockpit, with a windscreen as low as a finger
    U = K.Curve([(-0.28, 0.31, 0.6), (0.4, 0.31, 0.6), (0.85, 0.29, 0.585), (1.15, 0.262, 0.52)])

    def top(x, a, d=0.0):
        w, hh = U(x)
        u, v = sq(a, 3.4)
        q = c(x, (w + d) * u, 0.48 + (hh - 0.48 + d) * max(v, 0))
        n = V(0.12 if x > 0.7 else 0, u * abs(u) ** 1.4 * 2, max(v, 0.02)).normalized()
        return q, n
    co = Fine()
    K.ringed(co, top, (-0.28, 1.15, 2, 178), (0.26, 90, 0.42, 58), 0.05, n=56, m=4, power=3.4)
    co.px.box(c(0.68, -0.28, 0.485), c(1.15, 0.28, 0.58), 0).box(c(-0.28, -0.31, 0.485), c(-0.16, 0.31, 0.6), 0).box(c(-0.2, -0.31, 0.485), c(0.7, -0.24, 0.59), 0).box(c(-0.2, 0.24, 0.485), c(0.7, 0.31, 0.59), 0)
    cw = part('cockpit', 'car', co)
    q, n = top(0.81, 90)
    scr(cw, q, V(0.1, 0, 1), True)
    ws = Shape()
    K.shell(ws, lambda a, z: c(0.72 + 0.06 * math.cos(math.radians(a - 90)) * 1.0 - 0.3 * z, 0.2 * math.cos(math.radians(a)), 0.56 + 0.1 * z), lambda a, z: c(0.71 + 0.06 * math.cos(math.radians(a - 90)) - 0.3 * z, 0.195 * math.cos(math.radians(a)), 0.56 + 0.1 * z), (0, 180), (0, 1), (14, 1))
    deco(cw, 'glass_d', ws)
    mi, mg = Shape(), Shape()
    for s in (-1, 1):
        mi.tube([c(0.62, s * 0.29, 0.56), c(0.64, s * 0.4, 0.62)], [0.012, 0.012], seg=6).box(c(0.6, s * 0.44 - 0.07, 0.6), c(0.66, s * 0.44 + 0.07, 0.67), 0.015)
        mg.box(c(0.594, s * 0.44 - 0.055, 0.612), c(0.601, s * 0.44 + 0.055, 0.658), 0)
    deco(cw, 'car_c', mi)
    deco(cw, 'metal', mg)
    st = Shape()
    K.skin(st, lambda x, a: top(x, a), (0.7, 1.148), (72, 80), (5, 2), 0.004)
    K.skin(st, lambda x, a: top(x, a), (0.7, 1.148), (100, 108), (5, 2), 0.004)
    decal(deco(cw, 'car_b', st))
    # the halo
    hf = Fine()
    pts = [c(-0.14, -0.27, 0.62), c(-0.02, -0.265, 0.83), c(0.25, -0.24, 0.93), c(0.48, -0.15, 0.95), c(0.56, 0, 0.955), c(0.48, 0.15, 0.95), c(0.25, 0.24, 0.93), c(-0.02, 0.265, 0.83), c(-0.14, 0.27, 0.62)]
    hf.look(lambda q: q.tube(*K.flowing(pts, 0.036, 5), seg=10))
    hf.look(lambda q: q.tube(*K.flowing([c(0.56, 0, 0.95), c(0.64, 0, 0.8), c(0.74, 0, 0.6)], [0.036, 0.022, 0.026], 4), seg=8).box(c(0.49, -0.09, 0.93), c(0.64, 0.09, 0.995), 0.016))
    hf.px.box(c(0.4, -0.2, 0.92), c(0.62, 0.2, 0.995), 0).box(c(0.59, -0.03, 0.62), c(0.645, 0.03, 0.93), 0)
    for s in (-1, 1):
        hf.px.box(c(-0.15, s * 0.255 - 0.03, 0.62), c(0.41, s * 0.255 + 0.03, 0.93), 0)
    ha = part('halo', 'carbon', hf)
    scr(ha, c(0.56, 0, 0.995), Z, True)
    # the side pods: radiators under the near one, the driver's lunch under the other
    for s, nm in ((-1, 'near'), (1, 'far')):
        A = POD[s]
        sh = Fine()
        A.cover(sh, -0.85, 0.5, 0.045, 11, 18)
        A.end(sh, 0.47, 0.05, -0.012)
        p = part(f'side_pod_{nm}', 'car', sh, bev=0.0)
        q, n = A(0.1, 90)
        scr(p, q, n, True)
        decal(deco(p, 'black', K.skin(Shape(), lambda u, v: (c(0.52, s * 0.535 + u, 0.165 + v), X), (-0.17, 0.17), (0.12, 0.36), (1, 1), 0.004)))
        b2 = Shape()
        K.skin(b2, A, (-0.83, 0.5), (118 if s < 0 else 34, 146 if s < 0 else 62), (14, 5), 0.004)
        decal(deco(p, 'car_b', b2))
        sm = Shape()
        K.skin(sm, A, (-0.83, 0.5), (147.5 if s < 0 else 28, 152 if s < 0 else 32.5), (16, 2), 0.004)
        decal(deco(p, 'car_c', sm))
        vt = Shape()
        for k in range(5):
            K.skin(vt, A, (-0.62 + k * 0.085, -0.58 + k * 0.085), (74, 106), (1, 6), 0.005)
        decal(deco(p, 'black', vt))
        text(p, 'car_b', 'SLECHTVALK', c(0.0, s * 0.757, 0.3), Y * s, 0.115, 0.008, 0.003, 1.02)
        rz = fz + GAP
        if s < 0:
            r, d = K.thing(B, 'radiator', 'metal', c(0.08, s * 0.53, rz), (0.3, 0.165), 0.14, lambda q: q.box(V(-0.3, -0.13, 0), V(0.3, 0.13, 0.14), 0.012), fl)
            d('steel', lambda q: [q.box(V(-0.27 + k * 0.045, -0.136, 0.02), V(-0.25 + k * 0.045, 0.136, 0.12), 0) for k in range(13)])
            d('copper', lambda q: q.tube(*K.flowing([V(-0.3, 0, 0.09), V(-0.42, 0.02, 0.1), V(-0.5, 0.06, 0.06), V(-0.62, 0.1, 0.05)], 0.028, 4), seg=8))
        else:
            r, d = K.thing(B, 'lunch_box', 'car_c', c(0.08, s * 0.53, rz), (0.26, 0.165), 0.17, lambda q: q.box(V(-0.26, -0.13, 0), V(0.02, 0.13, 0.12), 0.02).box(V(-0.08, -0.08, 0.02), V(0.08, 0.08, 0.17), 0.01), fl)
            d('c_cream', lambda q: [q.box(V(0.05 + 0.07 * k, -0.11, 0.0), V(0.1 + 0.07 * k, 0.1, 0.15), 0.01) for k in range(3)])
            d('leaf', lambda q: [q.box(V(0.1 + 0.07 * k, -0.115, 0.01), V(0.12 + 0.07 * k, 0.105, 0.155), 0) for k in range(2)])
            d('red', lambda q: q.blob(V(-0.19, 0.0, 0.15), (0.05, 0.05, 0.045), seg=12, rings=8))
    # the engine: a hamster, 12 hp
    e, d = K.thing(B, 'engine', 'steel', c(-0.62, 0, fz + GAP), (0.27, 0.165), 0.52, lambda q: q.box(V(-0.27, -0.16, 0), V(0.27, 0.16, 0.05), 0.012).box(V(-0.06, -0.165, 0.45), V(0.06, 0.165, 0.52), 0.012).box(V(-0.03, -0.165, 0.03), V(0.03, -0.14, 0.5), 0).box(V(-0.03, 0.14, 0.03), V(0.03, 0.165, 0.5), 0), fl)
    hamster_wheel(d, V(0, 0, 0.27), 0.2, 0.22)
    hamster(d, 0.68, (0.01, 0, 0.09), 90, True)
    d('car_c', lambda q: q.box(V(-0.26, -0.1, 0.04), V(-0.2, 0.1, 0.2), 0.012))
    # the cover over it, with an air intake above the driver's head
    sh = Fine()
    COVER.cover(sh, -1.3, -0.3, 0.05, 14, 22)
    COVER.end(sh, -0.33, 0.05, -0.015)
    p = part('engine_cover', 'car', sh)
    q, n = COVER(-0.48, 90)
    scr(p, q, Z, True)
    deco(p, 'black', Shape().blob(c(-0.28, 0, 0.88), (0.02, 0.13, 0.085), seg=20, rings=10))
    deco(p, 'car_c', K.place(K.torus(Shape(), V(0, 0, 0), 0.1, 0.014, axis=X, seg=24, ring=6), Matrix.Translation(c(-0.277, 0, 0.88)) @ Matrix.Diagonal((1, 1.34, 0.9, 1))))
    b2 = Shape()
    for lo, hi in ((128, 150), (30, 52)):
        K.skin(b2, COVER, (-1.28, -0.31), (lo, hi), (16, 6), 0.004)
    decal(deco(p, 'car_b', b2))
    for s in (-1, 1):
        a = 90 - s * 74
        q, n = COVER(-0.62, a)
        fr = facing(q + Y * s * 0.004, Y * s)
        decal(deco(p, 'car_c', K.letters(Shape(), 'HAMSTER', fr, 0.1, 0.02, 0.003, 1.05)))
    # the fin: a falcon in a dive on both sides
    zt = 0.165 + 0.88
    fn = Fine()
    fn.px.box(c(-1.08, -0.17, zt - 0.03), c(-0.68, 0.17, zt + 0.15), 0).box(c(-1.35, -0.03, zt + 0.145), c(-0.75, 0.03, zt + 0.42), 0)
    fn.look(lambda q: q.blob(c(-0.88, 0, zt - 0.005), (0.3, 0.09, 0.07), seg=20, rings=9))
    fn.look(lambda q: q.prism([c(-0.62, -0.02, zt), c(-0.95, -0.02, zt + 0.4), c(-1.42, -0.02, zt + 0.44), c(-1.3, -0.02, zt - 0.12), c(-1.0, -0.02, zt - 0.03)], Y * 0.04, 0.008))
    f = part('fin', 'car_b', fn)
    anchor(p, c(-0.88, 0, zt - 0.003), Z)
    scr(f, c(-1.2, -0.022, zt + 0.28), -Y, True)
    for s in (-1, 1):
        fr = facing(c(-1.12 if s > 0 else -0.86, s * 0.024, zt + (0.22 if s > 0 else 0.13)), Y * s)
        w, k = Shape(), -s
        for P in ([(0.2, -0.06), (0.05, 0.05), (-0.16, 0.12), (0.02, -0.02)], [(0.05, 0.05), (-0.02, 0.17), (-0.2, 0.26), (-0.05, 0.05)], [(0.04, -0.01), (-0.02, -0.07), (-0.2, -0.03), (-0.04, 0.03)]):
            vs = [w.bm.verts.new(fr @ V(k * -u * (0.9 if s > 0 else 0.55), v * (0.9 if s > 0 else 0.55), 0.002)) for u, v in P]
            fc = w.bm.faces.new(vs)
            fc.normal_update()
            if fc.normal.y * s < 0:
                fc.normal_flip()
        decal(deco(f, 'car', w))
    # the gearbox, with the suspension, the exhaust and the rain light
    gb = Fine()
    gb.px.box(c(-1.95, -0.18, fz + GAP), c(-1.34, 0.18, 0.42), 0)
    gb.look(lambda q: body(q, [(-1.95, 0, 0.09, 0.2, 0.36), (-1.7, 0, 0.16, fz + GAP, 0.42), (-1.34, 0, 0.18, fz + GAP, 0.42)], 20, 5.0))
    gb.look(lambda q: [q.box(c(x - 0.012, -0.19, 0.18), c(x + 0.012, 0.19, 0.43), 0.004) for x in (-1.72, -1.6, -1.42)])
    g = part('gearbox', 'steel', gb)
    anchor(fl, c(-1.5, 0, fz), Z)
    wx = -1.27
    arm = Shape()
    for s in (-1, 1):
        for x0, z0, z1 in ((-1.42, 0.2, 0.02), (-1.75, 0.2, 0.02), (-1.42, 0.38, 0.2), (-1.7, 0.38, 0.2)):
            K.bar(arm, c(x0, s * 0.14, z0), c(wx, s * 0.55, z1), 0.02, 0.035, side=X)
    deco(g, 'carbon', arm)
    ex = Shape()
    K.hoop(ex, [(0.045, -0.12), (0.058, -0.12), (0.058, 0.12), (0.045, 0.12)], c(-1.93, 0, 0.47), axis=X, seg=18)
    deco(g, 'copper', ex)
    deco(g, 'red_l', Shape().box(c(-1.965, -0.04, 0.24), c(-1.94, 0.04, 0.33), 0.004))
    # the rear wing
    wg = Fine()
    zw = 0.96
    wg.px.box(c(-1.8, -0.17, 0.42 + GAP), c(-1.46, 0.17, 0.58), 0).box(c(-2.12, -0.62, zw - 0.05), c(-1.74, 0.62, zw + 0.03), 0).box(c(-1.76, -0.04, 0.6), c(-1.7, 0.04, zw), 0)
    wg.look(lambda q: q.box(c(-1.78, -0.12, 0.42 + GAP), c(-1.48, 0.12, 0.48), 0.012))
    for s in (-1, 1):
        wg.look(lambda q: q.prism([c(-1.5, s * 0.075 - 0.012, 0.46), c(-1.72, s * 0.075 - 0.012, 0.46), c(-1.98, s * 0.075 - 0.012, zw), c(-1.86, s * 0.075 - 0.012, zw)], Y * 0.024))
    wg.look(lambda q: q.box(c(-2.12, -0.62, zw - 0.02), c(-1.74, 0.62, zw + 0.03), 0.018))
    rw = part('rear_wing', 'car', wg)
    anchor(g, c(-1.63, 0, 0.42), Z)
    for y, mc in ((-0.3, 0), (0.3, 0.2)):
        scr(rw, c(-1.93, y, zw + 0.03), Z, not mc, mc)
    fp = Shape()
    K.bar(fp, c(-2.14, 0, zw + 0.06), c(-2.27, 0, zw + 0.21), 1.22, 0.025, side=Y)
    deco(rw, 'car_b', fp)
    ep = Shape()
    for s in (-1, 1):
        ep.prism([c(-1.7, s * 0.63 - 0.013, zw - 0.3), c(-1.68, s * 0.63 - 0.013, zw + 0.06), c(-2.0, s * 0.63 - 0.013, zw + 0.25), c(-2.32, s * 0.63 - 0.013, zw + 0.25), c(-2.28, s * 0.63 - 0.013, zw - 0.12), c(-2.0, s * 0.63 - 0.013, zw - 0.3)], Y * 0.026, 0.006)
    deco(rw, 'carbon', ep)
    for s in (-1, 1):
        text(rw, 'car_c', '7', c(-2.05, s * 0.645, zw + 0.02), Y * s, 0.26, 0.01, 0.006)
    o = c(-2.215, 0, zw + 0.14)
    n = V(-0.15, 0, -0.13).normalized()
    decal(deco(rw, 'car', K.letters(Shape(), 'ZONNEPIT', K.frame(o + n * 0.013, -Y, n.cross(-Y), n), 0.11, 0.006, 0.003)))
    # the nose
    ns = Fine()
    ns.px.box(c(1.15 + GAP, -0.24, 0.17), c(1.5, 0.24, 0.5), 0).box(c(1.49, -0.17, 0.11 + GAP), c(2.12, 0.17, 0.34), 0)
    ns.look(lambda q: body(q, [(1.15 + GAP, 0, 0.255, 0.165, 0.52), (1.45, 0, 0.21, 0.16, 0.46), (1.85, 0, 0.15, 0.13, 0.34), (2.12, 0, 0.11, 0.11, 0.26), (2.2, 0, 0.06, 0.13, 0.22)], 28, 3.2, 5))
    no = part('nose', 'car_b', ns)
    N = K.Curve([(1.15, 0.52), (1.45, 0.46), (1.85, 0.34), (2.12, 0.26)])
    top_n = lambda x: V(-(N(x + 0.01)[0] - N(x - 0.01)[0]) / 0.02, 0, 1).normalized()
    scr(no, c(1.72, 0, N(1.72)[0]), top_n(1.72), True)
    dc = Shape()
    dc.cyl(c(1.42, 0, N(1.42)[0] - 0.005), 0.115, 0.016, axis=top_n(1.42), seg=24)
    deco(no, 'car_c', dc)
    n = top_n(1.42)
    ex = Y
    decal(deco(no, 'black', K.letters(Shape(), '7', K.frame(c(1.42, 0, N(1.42)[0]) + n * 0.004, ex, n.cross(ex), n), 0.15, 0.006, 0.006)))
    deco(no, 'car', Shape().blob(c(2.12, 0, 0.185), (0.11, 0.115, 0.082), seg=18, rings=10))
    # the front wing
    fw = Fine()
    fw.px.box(c(1.82, -0.2, -0.05), c(2.2, 0.2, 0.11), 0).box(c(1.9, -0.8, -0.05), c(2.26, -0.19, 0.03), 0).box(c(1.9, 0.19, -0.05), c(2.26, 0.8, 0.03), 0)
    fw.look(lambda q: q.box(c(1.92, -0.82, -0.05), c(2.28, 0.82, -0.005), 0.014).box(c(1.9, -0.12, -0.02), c(2.14, 0.12, 0.11), 0.02))
    for s in (-1, 1):
        fw.look(lambda q: q.box(c(2.0, s * 0.62 - 0.12, -0.02), c(2.24, s * 0.62 + 0.12, 0.03), 0.01))
    w = part('front_wing', 'car', fw)
    anchor(w, c(1.94, 0, 0.11), Z)
    scr(w, c(2.12, -0.62, 0.03), Z, True)
    scr(w, c(2.12, 0.62, 0.03), Z, False, 0.2)
    fl2, ep = Shape(), Shape()
    for s in (-1, 1):
        for k in range(2):
            K.bar(fl2, c(1.93 - 0.07 * k, s * 0.16, 0.04 + 0.06 * k), c(1.95 - 0.07 * k, s * 0.8, 0.06 + 0.07 * k), 0.11, 0.014, side=V(1, 0, -0.45))
        ep.prism([c(2.32, s * 0.83 - 0.01, -0.05), c(2.28, s * 0.83 - 0.01, 0.09), c(1.86, s * 0.83 - 0.01, 0.2), c(1.8, s * 0.83 - 0.01, -0.05)], Y * 0.02)
    deco(w, 'car_b', fl2)
    deco(w, 'car_c', ep)
    # wheels: three are on, one is being changed
    WR, WW = 0.345, 0.3
    axles(tub, 1.28)

    def wheel(nm, x, s):
        o = c(x, s * 0.71, 0.09)
        f = Fine()
        K.turned(f, [(0.2, -WW / 2), (0.31, -WW / 2), (WR, -WW * 0.32), (WR, WW * 0.32), (0.31, WW / 2), (0.2, WW / 2)], o, axis=Y, seg=32, coarse=16)
        p = part(nm, 'rubber', f)
        rim(p, o, s)
        if s < 0:
            scr(p, o - Y * (WW / 2), -Y, True)
        else:
            scr(p, o + Z * WR, Z, True)
    wheel('rear_wheel_near', wx, -1)
    wheel('rear_wheel_far', wx, 1)
    wheel('front_wheel_far', 1.28, 1)
    # the hub of the fourth, still glowing
    o = c(1.28, -0.62, 0.09)
    f = Fine()
    f.px.cyl(o, 0.19, 0.13, axis=Y, seg=14)
    f.look(lambda q: q.cyl(o + Y * 0.02, 0.15, 0.1, axis=Y, seg=22, bev=0.012).cyl(o - Y * 0.055, 0.07, 0.03, axis=Y, seg=16))
    p = part('brake', 'steel', f)
    deco(p, 'hot', K.hoop(Shape(), [(0.1, -0.02), (0.19, -0.02), (0.19, 0.015), (0.1, 0.015)], o - Y * 0.02, axis=Y, seg=28))
    deco(p, 'car_c', Shape().box(o + V(-0.21, -0.055, -0.05), o + V(-0.11, 0.05, 0.09), 0.015))
    scr(p, o - Y * 0.07, -Y, True)
    # the jacks
    zj = F0 - 0.05 - 2 * GAP - GZ
    p, d = stand('front_jack', 'car_c', CX + 2.02, CY, (0.17, 0.2), zj, lambda q: q.box(V(-0.17, -0.2, 0.0), V(0.17, 0.2, 0.05), 0.012).box(V(-0.1, -0.12, 0.04), V(0.1, 0.12, zj), 0.02), at=False)
    anchor(p, V(CX + 2.02, CY, GZ + GAP + zj), Z)
    d('steel', lambda q: q.tube([V(0.14, 0, 0.07), V(0.52, 0, 0.12), V(0.74, 0, 0.5)], [0.02] * 3, seg=8))
    d('black', lambda q: q.cyl(V(0.745, 0, 0.51), 0.022, 0.34, axis=Y, seg=8))
    d('rubber', lambda q: [q.cyl(V(0.12, s * 0.2, 0.045), 0.045, 0.04, axis=Y, seg=12) for s in (-1, 1)])
    zj = F0 - 2 * GAP - GZ
    p, d = stand('rear_jack', 'car_c', CX - 1.5, CY, (0.17, 0.2), zj, lambda q: q.box(V(-0.17, -0.2, 0.0), V(0.17, 0.2, 0.05), 0.012).box(V(-0.1, -0.12, 0.04), V(0.1, 0.12, zj), 0.02), at=False)
    anchor(p, V(CX - 1.5, CY, GZ + GAP + zj), Z)
    d('steel', lambda q: q.tube([V(-0.14, 0, 0.07), V(-0.68, 0, 0.1), V(-0.98, 0, 0.5)], [0.02] * 3, seg=8))
    d('black', lambda q: q.cyl(V(-0.985, 0, 0.51), 0.022, 0.34, axis=Y, seg=8))


def axles(tub, x):
    arm = Shape()
    for s in (-1, 1):
        for x0, z0, z1 in ((1.08, 0.24, 0.02), (0.8, 0.24, 0.02), (1.08, 0.44, 0.2), (0.8, 0.44, 0.2)):
            K.bar(arm, c(x0, s * 0.25, z0), c(x, s * 0.56, z1), 0.018, 0.035, side=X)
    deco(tub, 'carbon', arm)


def rim(p, o, s, m='car_c'):
    """What makes a wheel one of the Slechtvalk's: a rim with ten spokes, a coloured ring and a nut."""
    r, k_, t = Shape(), Shape(), Shape()
    y = o + Y * s * 0.13
    K.hoop(r, [(0.17, -0.03), (0.2, -0.03), (0.2, 0.03), (0.17, 0.03)], y, axis=Y, seg=28)
    for k in range(5):
        a = math.pi * k / 5
        d = V(math.cos(a), 0, math.sin(a))
        K.bar(r, y - d * 0.185, y + d * 0.185, 0.02, 0.028, side=Y)
    deco(p, 'metal', r)
    deco(p, 'black', k_.cyl(o + Y * s * 0.07, 0.19, 0.04, axis=Y, seg=24))
    K.hoop(t, [(0.235, 0.146), (0.262, 0.146), (0.262, 0.154), (0.235, 0.154)], o, axis=Y * s, seg=32)
    deco(p, m, t)


# ===================================================================== the crew =====================================================================
def loose_wheel(p, o, ax, r=0.27, w=0.22):
    """A wheel somebody holds: o its middle, ax its axle."""
    t, m, y = Shape(), Shape(), Shape()
    K.turned(t, [(r * 0.56, -w / 2), (r * 0.9, -w / 2), (r, -w * 0.32), (r, w * 0.32), (r * 0.9, w / 2), (r * 0.56, w / 2)], o, axis=ax, seg=26)
    K.hoop(m, [(r * 0.46, w * 0.4), (r * 0.58, w * 0.4), (r * 0.58, w * 0.54), (r * 0.46, w * 0.54)], o, axis=ax, seg=22)
    K.hoop(y, [(r * 0.68, w / 2 - 0.004), (r * 0.76, w / 2 - 0.004), (r * 0.76, w / 2 + 0.004), (r * 0.68, w / 2 + 0.004)], o, axis=ax, seg=26)
    deco(p, 'rubber', t)
    deco(p, 'metal', m)
    deco(p, 'car_c', y)


def crew():
    F = lambda nm, x, y, turn, arms, extra=None, h=0.72, mc=0.0, coat='crew': folk(nm, coat, coat, x, y, turn, h, 'hair', 'short', arms, extra, mc=mc)

    def gun(p, k):
        deco(p, 'car_c', Shape().cyl(V(0.0, -0.24, 0.35) * k, 0.045 * k, 0.16 * k, axis=Y, seg=14).box(V(-0.02, -0.22, 0.24) * k, V(0.02, -0.17, 0.33) * k, 0.008))
        deco(p, 'steel', Shape().cyl(V(0.0, -0.35, 0.35) * k, 0.03 * k, 0.07 * k, axis=Y, seg=10))
        deco(p, 'black', Shape().tube(*K.flowing([V(0, -0.19, 0.24) * k, V(0.06, -0.12, 0.08) * k, V(0.2, 0.0, 0.02) * k, V(0.33, 0.12, 0.015) * k], 0.013, 5), seg=6))
    F('wheel_gunner', 1.13, -1.72, 180, ((-0.07, -0.2, 0.36), (0.06, -0.17, 0.27)), both(helmet('car'), gun))
    F('wheel_on', 1.75, -1.66, 150, ((-0.17, -0.17, 0.34), (0.17, -0.17, 0.34)), both(helmet('car'), lambda p, k: loose_wheel(p, V(0, -0.24, 0.31) * k, V(0, 1, 0))))
    F('wheel_off', 0.45, -1.72, -62, ((-0.17, -0.17, 0.34), (0.17, -0.17, 0.34)), both(helmet('car'), lambda p, k: loose_wheel(p, V(0, -0.24, 0.31) * k, V(0, -1, 0))))

    F('front_jack_man', 2.86, CY, -90, ((-0.1, -0.13, 0.48), (0.1, -0.13, 0.48)), helmet('car'))
    F('rear_jack_man', -2.92, CY, 90, ((-0.1, -0.16, 0.48), (0.1, -0.16, 0.48)), helmet('car'), mc=0.1)

    def lolly(p, k):
        deco(p, 'metal', Shape().cyl(V(0.17, -0.16, 0.62) * k, 0.012, 1.2 * k, seg=8))
        deco(p, 'red', Shape().cyl(V(0.17, -0.16, 1.28) * k, 0.21 * k, 0.03, axis=Y, seg=30))
        deco(p, 'paint', K.hoop(Shape(), [(0.18 * k, -0.018), (0.2 * k, -0.018), (0.2 * k, 0.018), (0.18 * k, 0.018)], V(0.17, -0.16, 1.28) * k, axis=Y, seg=30))
        for s in (-1, 1):
            decal(deco(p, 'paint', K.letters(Shape(), 'WACHT', facing(V(0.17, -0.16 + s * 0.016, 1.28) * k, Y * s), 0.085, 0.006, 0.003)))
    folk('lollipop_man', 'car_c', 'navy', 2.72, 0.42, -62, 0.74, 'hair_c', 'short', ((-0.17, -0.06, 0.4), (0.17, -0.15, 0.46)), both(headset, lolly))

    # filling up: sunflower seeds, through a funnel
    def can(p, k):
        s = Shape()
        s.cyl(V(0, -0.24, 0.45) * k, 0.085 * k, 0.17 * k, axis=V(0, -0.5, 0.86), seg=18).tube([V(0, -0.27, 0.42) * k, V(0, -0.36, 0.44) * k, V(0, -0.41, 0.52) * k], [0.03, 0.022, 0.03], seg=8)
        deco(p, 'c_green', s)
        deco(p, 'black', Shape().blob(V(0, -0.19, 0.53) * k, (0.075 * k, 0.06 * k, 0.03 * k), seg=12, rings=6))
    F('fuel_man', -0.42, -1.7, 172, ((-0.1, -0.17, 0.42), (0.1, -0.17, 0.42)), both(helmet('car'), can))
    p, d = stand('fuel_bag', 'sack', -0.98, -1.76, (0.2, 0.17), 0.46, lambda q: q.box(V(-0.19, -0.14, 0), V(0.19, 0.14, 0.36), 0.07).box(V(-0.1, -0.09, 0.3), V(0.1, 0.09, 0.46), 0.03), turn=-14)
    sunflower(d, V(0, -0.148, 0.19), 0.12)
    d('black', lambda q: [q.blob(V(0.24 + 0.05 * math.cos(k * 2.1), -0.1 + 0.06 * math.sin(k * 1.7), 0.01), (0.026, 0.013, 0.01), seg=6, rings=4) for k in range(5)])

    def phone(p, k):
        deco(p, 'black', Shape().box(V(0.085, -0.05, 0.58) * k, V(0.105, 0.0, 0.72) * k, 0.004))
        deco(p, 'car_c', Shape().cyl(V(0, 0.0, 0.72) * k, 0.09 * k, 0.05 * k, seg=18).blob(V(0, -0.08, 0.705) * k, (0.07 * k, 0.06 * k, 0.012 * k), seg=12, rings=5))
    F('on_the_phone', 1.95, 0.52, -25, ((-0.17, -0.06, 0.38), (0.11, -0.03, 0.62)), phone)

    def cloth(p, k):
        deco(p, 'c_teal', K.pillow(Shape(), V(0.12, -0.24, 0.46) * k, (0.13, 0.05, 0.1), n=8))
        deco(p, 'car_c', Shape().cyl(V(0, 0.0, 0.72) * k, 0.09 * k, 0.05 * k, seg=18).blob(V(0, -0.08, 0.705) * k, (0.07 * k, 0.06 * k, 0.012 * k), seg=12, rings=5))
    F('polisher', 0.35, 0.56, 8, ((-0.17, -0.06, 0.38), (0.12, -0.2, 0.46)), cloth, mc=0.1)

    def ext(p, k):
        deco(p, 'red', Shape().cyl(V(0, -0.19, 0.3) * k, 0.06 * k, 0.24 * k, seg=16, bev=0.015))
        deco(p, 'black', Shape().cyl(V(0, -0.19, 0.44) * k, 0.025 * k, 0.05 * k, seg=10).tube(*K.flowing([V(0, -0.19, 0.45) * k, V(0.09, -0.24, 0.44) * k, V(0.1, -0.28, 0.32) * k], 0.013, 4), seg=6))
    F('fireman', -0.55, 0.62, 10, ((-0.09, -0.19, 0.34), (0.09, -0.19, 0.4)), both(helmet('car_b'), ext), coat='crew_b')


# ===================================================================== the pit wall and the track =====================================================================
def pit_wall():
    y = -2.09
    xs = (-2.2, 0.1, 2.4, 4.64)
    for i in range(3):
        a, b = xs[i] + G, xs[i + 1] - G
        w = part('pit_wall', 'car_b', solid(V(a, y - 0.17, GZ + GAP), V(b, y + 0.17, GZ + 0.3), lambda q: q.box(V(a, y - 0.17, GZ + GAP), V(b, y + 0.17, GZ + 0.07), 0.015).box(V(a, y - 0.1, GZ + 0.05), V(b, y + 0.1, GZ + 0.3), 0.02)))
        xm = (a + b) / 2
        for u in (-0.55, 0.55):
            anchor(S.at(xm + u, y), V(xm + u, y + 0.0, GZ), Z, 0.0 if u < 0 else 0.4)
        scr(w, V(a + 0.3, y, GZ + 0.3), Z, True)
        scr(w, V(b - 0.3, y, GZ + 0.3), Z, False, 0.3)
        st = Shape()
        sb(st, a, b, y - 0.104, y + 0.104, GZ + 0.235, GZ + 0.275)
        decal(deco(w, 'car', st))
        text(w, ('car', 'crew_b', 'c_green')[i], ('SLECHTVALK', 'BADEEND', 'ZONNEPIT')[i], V(xm, y - 0.102, GZ + 0.15), -Y, 0.12, 0.01, 0.003)
    # the perch, from where the race is lost
    cx, cy = -3.05, -1.98
    p, d = stand('perch', 'car', cx, cy, (0.72, 0.36), 0.24, lambda q: q.box(V(-0.72, -0.36, 0), V(0.72, 0.36, 0.24), 0.025), at=(0.45, -0.36, 0.18), n=-Y, more=(((-0.45, -0.36, 0.18), -Y, 0.3),))
    text(p, 'car_b', 'SLECHTVALK', V(cx, cy + 0.362, GZ + 0.13), Y, 0.12, 0.008, 0.002)
    zt = GZ + GAP + 0.24
    q, d = stand('perch_desk', 'carbon', cx, cy - 0.2, (0.66, 0.165), 0.42, lambda q: q.box(V(-0.66, -0.12, 0), V(0.66, 0.12, 0.3), 0.02).box(V(-0.12, -0.12, 0.26), V(0.12, 0.12, 0.42), 0.02), p, zt)
    d('screen', lambda s: [s.box(V(a - 0.13, 0.03, 0.34), V(a + 0.13, 0.05, 0.52), 0) for a in (-0.48, 0.48)])
    d('black', lambda s: [s.box(V(a - 0.145, 0.0, 0.325), V(a + 0.145, 0.035, 0.535), 0.006) for a in (-0.48, 0.48)])
    d('car_c', lambda s: s.box(V(-0.66, -0.124, 0.04), V(0.66, -0.118, 0.1), 0))
    for nm, x, hair, st, coat in (('strategist', cx - 0.33, 'hair_c', 'short', 'crew'), ('race_engineer', cx + 0.33, 'hair_b', 'long', 'crew')):
        q, d = stand(nm, 'steel', x, cy + 0.17, (0.17, 0.17), 0.68, lambda s: s.cyl(V(0, 0, 0.15), 0.025, 0.28, seg=10).cyl(V(0, 0, 0.3), 0.12, 0.04, seg=18).cyl(V(0, 0, 0.015), 0.12, 0.03, seg=18), p, zt)
        h = K.human(B, q, at_(V(x, cy + 0.17, zt + 0.32), 0, 0.78), coat, legs='down', lean=-4, trousers='navy', hair=hair, style=st, arms=((-0.12, -0.24, 0.16), (0.12, -0.24, 0.16)))
        deco(q, 'black', K.place(K.torus(Shape(), V(0, 0, 0.42), 0.095, 0.013, axis=Y, seg=14, ring=5, a0=0, a1=180).cyl(V(-0.09, 0, 0.4), 0.036, 0.03, axis=X, seg=10).cyl(V(0.09, 0, 0.4), 0.036, 0.03, axis=X, seg=10), h))
    zc = GZ + 1.36
    f = Fine()
    f.px.box(V(cx - 0.78, cy - 0.42, zc), V(cx + 0.78, cy + 0.44, zc + 0.12), 0)
    f.look(lambda q: q.box(V(cx - 0.78, cy - 0.42, zc), V(cx + 0.78, cy + 0.44, zc + 0.12), 0.03))
    f.look(lambda q: [q.cyl(V(cx + s * 0.66, cy + 0.3, (zt + zc) / 2 + 0.004), 0.022, zc - zt, seg=8) for s in (-1, 1)])
    r = part('perch_roof', 'car', f)
    scr(r, V(cx - 0.4, cy, zc + 0.12), Z, True)
    scr(r, V(cx + 0.4, cy, zc + 0.12), Z, False, 0.25)
    text(r, 'car_b', 'SLECHTVALK', V(cx, cy - 0.422, zc + 0.06), -Y, 0.08, 0.008, 0.002)
    deco(r, 'steel', Shape().cyl(V(cx + 0.6, cy + 0.2, zc + 0.36), 0.009, 0.5, seg=6).cyl(V(cx - 0.62, cy + 0.25, zc + 0.27), 0.009, 0.32, seg=6))


def track():
    # the rival: a bath tub with a duck at the taps, taking the lead from nobody in particular
    x, y = 1.15, -2.92
    p, d = stand('tub_racer', 'steel', x, y, (0.68, 0.24), 0.22, lambda q: q.box(V(-0.68, -0.2, 0.12), V(0.68, 0.2, 0.17), 0.015).box(V(-0.2, -0.18, 0.14), V(0.2, 0.18, 0.22), 0.012).box(V(0.6, -0.26, 0.06), V(0.72, 0.26, 0.12), 0.015), at=False)
    ty, hb = Shape(), Shape()
    for a in (-0.5, 0.5):
        for b in (-0.29, 0.29):
            K.tyre(ty, hb, V(x + a, y + b, GZ + GAP + 0.15), 0.15, 0.1)
    deco(p, 'rubber', ty)
    deco(p, 'car_c', hb)
    zt = GZ + GAP + 0.22
    f = Fine()
    a0 = V(x - 0.02, y, zt + GAP)
    f.px.box(a0 + V(-0.6, -0.26, 0), a0 + V(0.6, 0.26, 0.16), 0).box(a0 + V(-0.62, -0.29, 0.15), a0 + V(0.62, -0.23, 0.42), 0).box(a0 + V(-0.62, 0.23, 0.15), a0 + V(0.62, 0.29, 0.42), 0).box(a0 + V(-0.62, -0.24, 0.15), a0 + V(-0.56, 0.24, 0.42), 0).box(a0 + V(0.56, -0.24, 0.15), a0 + V(0.62, 0.24, 0.42), 0)

    def bath(q):
        def ring(s, z, lift=0.0):
            n = 40
            return [a0 + V((0.6 * s + (0.06 if math.cos(2 * math.pi * k / n) < 0 else 0) * z) * sq(360 * k / n, 3)[1], (0.28 * s) * sq(360 * k / n, 3)[0], z) for k in range(n)]
        K.looped(q, [ring(0.72, 0.0), ring(0.9, 0.12), ring(0.98, 0.3), ring(1.0, 0.4), ring(1.07, 0.405), ring(1.07, 0.44), ring(0.94, 0.44), ring(0.9, 0.3), ring(0.82, 0.16), ring(0.1, 0.13), ring(0.1, 0.0)], True)
    f.look(bath)
    t = part('bath_tub', 'enamel', f)
    anchor(p, V(x - 0.02, y, zt), Z)
    scr(t, a0 + V(-0.2, -0.275, 0.24), -Y, True)
    text(t, 'crew_b', '2', a0 + V(0.17, -0.285, 0.23), -Y, 0.2, 0.012, 0.006)
    deco(t, 'copper', Shape().tube(*K.flowing([a0 + V(0.6, 0, 0.36), a0 + V(0.7, 0, 0.42), a0 + V(0.72, 0, 0.6), a0 + V(0.62, 0, 0.68), a0 + V(0.5, 0, 0.62)], 0.022, 4), seg=8).cyl(a0 + V(0.7, -0.09, 0.48), 0.032, 0.03, seg=10).cyl(a0 + V(0.7, 0.09, 0.48), 0.032, 0.03, seg=10).cyl(a0 + V(0.7, 0, 0.46), 0.012, 0.2, axis=Y, seg=8))
    deco(t, 'copper', Shape().tube([a0 + V(-0.56, -0.2, 0.3), a0 + V(-0.74, -0.24, 0.34), a0 + V(-0.9, -0.25, 0.42)], [0.035, 0.035, 0.045], seg=10))
    fo = Shape()
    for k in range(9):
        fo.blob(a0 + V(-0.42 + 0.1 * k, 0.17 * math.sin(k * 2.4), 0.36 + 0.02 * (k % 3)), (0.085, 0.08, 0.06), seg=9, rings=6)
    deco(t, 'foam', fo)
    q, d = K.thing(B, 'tub_driver', 'duck', a0 + V(-0.12, 0, 0.16 + GAP), (0.17, 0.17), 0.68, lambda s: K.blend(s, [(V(0, 0.03, 0.18), (0.19, 0.24, 0.17)), (V(0, -0.08, 0.46), (0.135, 0.14, 0.135)), (V(0, 0.24, 0.3), (0.08, 0.08, 0.07))], 0.04), t, 90)
    d('beak', lambda s: s.blob(V(0, -0.235, 0.44), (0.07, 0.085, 0.03), seg=12, rings=7))
    d('leather', lambda s: s.blob(V(0, -0.07, 0.505), (0.142, 0.145, 0.115), seg=18, rings=10).blob(V(-0.13, -0.07, 0.42), (0.025, 0.05, 0.06), seg=8, rings=6).blob(V(0.13, -0.07, 0.42), (0.025, 0.05, 0.06), seg=8, rings=6).cyl(V(0, -0.07, 0.62), 0.05, 0.12, seg=14))
    d('metal', lambda s: [K.torus(s, V(k * 0.062, -0.2, 0.525), 0.048, 0.013, axis=Y, seg=16, ring=6) for k in (-1, 1)])
    d('glass_d', lambda s: [s.cyl(V(k * 0.062, -0.2, 0.525), 0.044, 0.012, axis=Y, seg=16) for k in (-1, 1)])
    d('crew_b', lambda s: K.torus(s, V(0, -0.04, 0.33), 0.125, 0.036, seg=18, ring=7).tube(*K.flowing([V(0.08, 0.06, 0.33), V(0.14, 0.24, 0.38), V(0.1, 0.42, 0.36), V(0.16, 0.56, 0.42)], [0.045, 0.045, 0.04, 0.02], 4), seg=8))
    # the leader
    p, d = stand('leader', 'snail', 3.35, -2.95, (0.34, 0.18), 0.5, lambda q: q.box(V(-0.12, -0.06, 0.02), V(0.14, 0.06, 0.1), 0.02), turn=0, at=(-0.09, 0, 0.5))
    snail(d, 1.45, (0, 0, 0), 90)
    d('paint', lambda q: q.cyl(V(-0.09, -0.142, 0.3), 0.075, 0.02, axis=Y, seg=20))
    d('red', lambda q: K.letters(q, '1', facing(V(-0.09, -0.152, 0.3), -Y), 0.09, 0.006, 0.004))
    d('car_c', lambda q: q.blob(V(0.275, 0, 0.27), (0.085, 0.08, 0.05), seg=14, rings=7))
    d('foam', lambda q: [q.box(V(-1.25 + 0.2 * k, -0.05, 0.0), V(-1.09 + 0.2 * k, 0.05, 0.004), 0) for k in range(4)], True)
    # the start: five red lights over the track
    x = -4.28
    for nm, y in (('gantry_post_front', -3.36), ('gantry_post_back', -1.36)):
        f = Fine()
        zt = 4.0
        f.px.box(V(x - 0.17, y - 0.17, GZ + GAP), V(x + 0.17, y + 0.17, GZ + 0.18), 0).box(V(x - 0.09, y - 0.09, GZ + 0.16), V(x + 0.09, y + 0.09, zt), 0)
        f.look(lambda q: q.box(V(x - 0.17, y - 0.17, GZ + GAP), V(x + 0.17, y + 0.17, GZ + 0.18), 0.02))

        def truss(q):
            for a in (-0.075, 0.075):
                for b in (-0.075, 0.075):
                    q.box(V(x + a - 0.014, y + b - 0.014, GZ + 0.17), V(x + a + 0.014, y + b + 0.014, zt), 0)
            n = 12
            for k in range(n):
                z0, z1 = GZ + 0.18 + (zt - GZ - 0.2) * k / n, GZ + 0.18 + (zt - GZ - 0.2) * (k + 1) / n
                s = 1 if k % 2 else -1
                for b in (-0.075, 0.075):
                    K.bar(q, V(x - 0.075 * s, y + b, z0), V(x + 0.075 * s, y + b, z1), 0.012, side=Y)
                    K.bar(q, V(x + b, y - 0.075 * s, z0), V(x + b, y + 0.075 * s, z1), 0.012, side=X)
        f.look(truss)
        p = part(nm, 'steel', f)
        anchor(S.at(x, y), V(x, y, GZ), Z)
        s = -1 if y < -3 else 1
        scr(p, V(x - 0.09, y, GZ + 1.2), -X, True)
    z = 4.0 + GAP
    f = Fine()
    f.px.box(V(x - 0.2, -3.56, z), V(x + 0.2, -1.16, z + 0.5), 0)
    f.look(lambda q: q.box(V(x - 0.16, -3.56, z), V(x + 0.16, -1.16, z + 0.5), 0.03))
    p = part('start_gantry', 'tower', f)
    for y, mc in ((-2.95, 0), (-1.75, 0.2)):
        scr(p, V(x, y, z + 0.5), Z, not mc, mc)
    text(p, 'paint', 'FINISH', V(x + 0.162, -2.36, z + 0.25), X, 0.27, 0.015, 0.006)
    text(p, 'paint', 'START', V(x, -3.562, z + 0.25), -Y, 0.075, 0.01, 0.002)
    bl, wh = Shape(), Shape()
    for r in range(2):
        for k in range(20):
            sb(bl if (r + k) % 2 else wh, x + 0.155, x + 0.166, -3.52 + k * 0.117, -3.52 + (k + 1) * 0.117, z + 0.02 + r * 0.045, z + 0.02 + (r + 1) * 0.045)
    decal(deco(p, 'black', bl))
    decal(deco(p, 'paint', wh))
    bk, rl = Shape(), Shape()
    for k in range(5):
        y = -2.96 + k * 0.3
        bk.box(V(x - 0.1, y - 0.11, z - 0.34), V(x + 0.1, y + 0.11, z + 0.01), 0.02)
        for s in (-1, 1):
            for j in range(2):
                rl.cyl(V(x + s * 0.1, y, z - 0.09 - j * 0.15), 0.052, 0.02, axis=X, seg=16)
    deco(p, 'black', bk)
    deco(p, 'red_l', rl)
    # tyres to crash into, and somebody with a flag who is far too early
    p, d = stand('tyre_wall', 'rubber', 4.36, -3.3, (0.24, 0.24), 0.45, lambda q: [K.hoop(q, [(0.12, 0.005), (0.22, 0.005), (0.24, 0.03), (0.24, 0.115), (0.22, 0.145), (0.12, 0.145)], V(0, 0, k * 0.15), seg=22) for k in range(3)], at=(0, 0, 0.45))
    d('car', lambda q: K.hoop(q, [(0.238, 0.15), (0.25, 0.15), (0.25, 0.295), (0.238, 0.295)], V(0, 0, 0), seg=22))
    d('paint', lambda q: q.cyl(V(0, 0, 0.42), 0.2, 0.055, seg=18))

    def flag(p, k):
        deco(p, 'wood', Shape().cyl(V(0.24, -0.1, 0.84) * k, 0.011, 0.6 * k, seg=7))
        chequers(lambda m, fn: deco(p, m, (lambda s: (fn(s), s)[1])(Shape())), V(0.24, -0.1, 0.86) * k, V(1, -0.25, 0), 0.44, 0.26, 6, 4, 0.02)
        deco(p, 'c_cream', Shape().cyl(V(0, 0, 0.705) * k, 0.13 * k, 0.014 * k, seg=20).cyl(V(0, 0, 0.735) * k, 0.085 * k, 0.06 * k, seg=18))
    folk('flag_marshal', 'paint', 'navy', -1.62, -2.98, -20, 0.72, 'hair_c', 'short', ((-0.17, -0.06, 0.4), (0.24, -0.1, 0.62)), flag)


def pit_exit():
    """Why everybody has so much time: ducks are crossing."""
    p, d = stand('mother_duck', 'white', 4.05, -0.65, (0.18, 0.26), 0.52, lambda q: K.blend(q, [(V(0, 0.06, 0.17), (0.14, 0.2, 0.12)), (V(0, -0.1, 0.3), (0.055, 0.055, 0.12)), (V(0, -0.13, 0.43), (0.075, 0.08, 0.07)), (V(0, 0.25, 0.23), (0.06, 0.07, 0.045))], 0.035), turn=0)
    d('beak', lambda q: q.blob(V(0, -0.23, 0.42), (0.036, 0.055, 0.016), seg=10, rings=6).tube([V(-0.05, 0.05, 0.09), V(-0.05, 0.03, 0.01)], [0.014, 0.012], seg=6).tube([V(0.05, 0.05, 0.09), V(0.05, 0.08, 0.01)], [0.014, 0.012], seg=6))
    d('black', lambda q: [q.blob(V(s * 0.05, -0.17, 0.455), (0.012,) * 3, seg=6, rings=4) for s in (-1, 1)])
    d('wall_b', lambda q: [q.blob(V(s * 0.125, 0.09, 0.19), (0.03, 0.15, 0.075), seg=12, rings=7) for s in (-1, 1)])
    p, d = stand('ducklings', 'duck', 4.05, 0.12, (0.17, 0.36), 0.3, lambda q: q.blob(V(0, 0, 0.13), (0.075, 0.09, 0.07), seg=12, rings=8).blob(V(0, -0.06, 0.24), (0.06, 0.06, 0.06), seg=12, rings=8), at=(0, -0.05, 0.3))
    for yy, xx in ((-0.27, 0.03), (0.27, -0.04)):
        d('duck', lambda q: q.blob(V(xx, yy, 0.1), (0.065, 0.08, 0.06), seg=12, rings=8).blob(V(xx, yy - 0.055, 0.195), (0.052, 0.052, 0.052), seg=12, rings=8))
    d('beak', lambda q: [q.blob(V(xx, yy - 0.055 - 0.055 * k, zz), (0.02, 0.03, 0.01), seg=8, rings=5) for xx, yy, zz, k in ((0.03, -0.27, 0.19, 1), (-0.04, 0.27, 0.19, 1), (0, -0.01, 0.235, 1.1))])
    d('black', lambda q: [q.blob(V(xx + s * 0.032, yy - 0.05, zz), (0.008,) * 3, seg=5, rings=3) for xx, yy, zz in ((0.03, -0.32, 0.21), (-0.04, 0.22, 0.21), (0, -0.065, 0.258)) for s in (-1, 1)])
    # the sign that says so
    x, y = 4.42, -1.32
    p, d = stand('duck_sign', 'metal', x, y, (0.17, 0.17), 0.3, lambda q: q.cyl(V(0, 0, 0.15), 0.19, 0.3, r2=0.17, seg=20).cyl(V(0, 0.09, 0.65), 0.022, 0.75, seg=8), at=(0, -0.06, 0.3))
    o = V(x, y + 0.055, GZ + 1.16)
    for m, s, dz in (('red', 0.3, 0), ('paint', 0.225, 0.006)):
        q = Shape()
        for sg in (-1, 1) if dz else (1,):
            q.prism([o + V(math.cos(a) * s, -0.012 - dz if sg > 0 else 0.012 + dz, math.sin(a) * s - 0.03) for a in (math.radians(90 + 120 * k) for k in range(3))], Y * (0.024 if not dz else -0.004 * sg))
        deco(p, m, q)
    du = Shape()
    for sg in (-1, 1):
        yy = -sg * 0.02
        du.blob(o + V(-0.01, yy, -0.07), (0.07, 0.005, 0.045), seg=12, rings=6).blob(o + V(0.05, yy, 0.0), (0.032, 0.005, 0.032), seg=10, rings=6).box(o + V(0.07, yy - 0.004, -0.008), o + V(0.11, yy + 0.004, 0.006), 0)
    deco(p, 'black', du)
    # the light at the end of the pit lane
    x, y = 3.35, 0.72
    p, d = stand('pit_light', 'steel', x, y, (0.17, 0.17), 0.36, lambda q: q.box(V(-0.15, -0.17, 0), V(0.15, 0.15, 0.36), 0.03).cyl(V(0, 0.08, 0.65), 0.03, 0.7, seg=10), at=(0, -0.05, 0.36))
    d('black', lambda q: q.box(V(-0.1, -0.08, 0.95), V(0.1, 0.08, 1.42), 0.02).box(V(-0.12, -0.13, 1.4), V(0.12, 0.08, 1.43), 0.006))
    d('red_l', lambda q: q.cyl(V(0, -0.085, 1.31), 0.062, 0.02, axis=Y, seg=18))
    d('c_green', lambda q: q.cyl(V(0, -0.085, 1.07), 0.062, 0.02, axis=Y, seg=18))


# ===================================================================== the pits =====================================================================
PX0, PX1, PM, PY0, PY1 = -4.58, 2.3, -1.14, 1.12, 3.46      # two garages, with PM between them
Z1, FL, Z2 = 2.7, 2.9, 3.94                                  # undersides of the upper floor and the roof, and the floor between them
UF, RF = {}, {}


def pits():
    w = 0.14
    z0, z1 = GZ + GAP, Z1 - GAP
    names = (('SLECHTVALK', 'car', 'car_b'), ('BADEEND', 'crew_b', 'duck'))
    for i, (a, b) in enumerate(((PX0, PM), (PM, PX1))):
        a, b = a + (G if i else 0), b - (0 if i else G)
        nm, m, m2 = names[i]
        # the front: two posts and a board with the team's name, hanging from the floor above
        f = Fine()
        for u0, u1 in ((a, a + 0.2), (b - 0.2, b)):
            f.box(V(u0, PY0, z0), V(u1, PY0 + w, 2.4), 0, None, 0.3)
        f.box(V(a, PY0 + 0.001, 2.39), V(b, PY0 + w - 0.001, z1), 0, None, 0.35)
        p = part(f'garage_front_{i + 1}', m, f, bev=0.01, seg=1)
        xm = (a + b) / 2
        for x, mc in ((a + 0.4, 0), (b - 0.4, 0.3)):
            anchor(p, V(x, PY0 + w / 2, z1), Z, mc)
        scr(p, V(a + 0.45, PY0, 2.54), -Y, True)
        scr(p, V(b - 0.45, PY0, 2.54), -Y, False, 0.25)
        text(p, m2, nm, V(xm, PY0 - 0.001, 2.54), -Y, 0.17, 0.014, 0.005)
        # half a roller door, some lamps
        rd, lm = Shape(), Shape()
        for k in range(3):
            sb(rd, a + 0.2, b - 0.2, PY0 + 0.05, PY0 + 0.09, 2.27 + k * 0.045, 2.31 + k * 0.045, 0.004)
        deco(p, 'metal', rd)
        for k in range(4):
            x = a + 0.55 + (b - a - 1.1) * k / 3
            lm.cyl(V(x, PY0 + w + 0.02, 2.36), 0.05, 0.03, seg=12)
        deco(p, 'lamp', lm)
        # the back
        q = part('garage_back', 'wall', bx(a + (w + G if i == 0 else 0), b - (w + G if i else 0), PY1 - w, PY1, z0, z1), bev=0.012)
        for x, mc in ((xm - 0.8, 0), (xm + 0.8, 0.3)):
            scr(q, V(x, PY1, 2.15), Y, not mc, mc)
        if i:       # the duck's garage is a bathroom
            t, j = Shape(), Shape()
            sb(t, a, b - w - G, PY1 - w - 0.01, PY1 - w + 0.004, z0, z1)
            decal(deco(q, 'tile', t))
            for k in range(1, 9):
                sb(j, a, b - w - G, PY1 - w - 0.013, PY1 - w - 0.008, z0 + k * 0.115 - 0.003, z0 + k * 0.115 + 0.003)
            for k in range(1, 28):
                x = a + (b - w - a) * k / 28
                sb(j, x - 0.003, x + 0.003, PY1 - w - 0.013, PY1 - w - 0.008, z0, z1)
            decal(deco(q, 'tile_b', j))
        dr, wn = Shape(), Shape()
        sb(dr, xm - 0.24, xm + 0.24, PY1 - 0.004, PY1 + 0.014, z0, z0 + 0.7, 0.004)
        deco(q, 'frame', dr)
        sb(wn, xm - 0.02, xm + 0.18, PY1 + 0.01, PY1 + 0.03, z0 + 0.33, z0 + 0.36)
        for u in (-1.15, 1.15):
            sb(wn, xm + u - 0.3, xm + u + 0.3, PY1 - 0.004, PY1 + 0.01, z0 + 0.62, z0 + 0.86)
        deco(q, 'steel', wn)
        text(q, 'paint', ('PADDOCK', 'BADKAMER')[i], V(xm, PY1 + 0.015, z0 + 0.55), Y, 0.07, 0.006, 0.001)
    # the sides, and the wall between the two
    for nm, x0, x1, sx in (('garage_side_left', PX0, PX0 + w, -1), ('garage_side_right', PX1 - w, PX1, 1)):
        p = part(nm, 'wall', bx(x0, x1, PY0 + w + G, PY1, z0, z1), bev=0.012)
        x = x0 if sx < 0 else x1
        for y, mc in ((1.75, 0), (2.9, 0.3)):
            scr(p, V(x, y, z0 + 0.3), X * sx, not mc, mc)
        st = Shape()
        sb(st, min(x, x + sx * 0.004), max(x, x + sx * 0.004), PY0 + w + G, PY1, z0 + 0.62, z0 + 0.7)
        decal(deco(p, 'car' if sx < 0 else 'crew_b', st))
        if sx < 0:
            text(p, 'car', 'PITS', V(x - 0.002, 2.35, z0 + 0.84), -X, 0.13, 0.01, 0.003)
    p = part('garage_partition', 'wall', bx(PM - 0.27, PM - 0.13, PY0 + w + G, PY1 - w - G, z0, z1), bev=0.012)
    anchor(p, V(PM - 0.2, 1.9, z1), Z)
    anchor(p, V(PM - 0.2, 2.75, z1), Z, 0.4)
    garage_one(z0)
    garage_two(z0)
    # the floor above, the glass front and the walls
    for i, (a, b) in enumerate(((PX0, PM), (PM, PX1))):
        a, b = a + (G if i else -0.03), b + (0.03 if i else -G)
        s = -1 if i == 0 else 1
        f = UF[i] = part('upper_floor', 'floor', bx(a, b, PY0 - 0.1, PY1 + 0.03, Z1, FL), bev=0.01)
        zm = (Z1 + FL) / 2
        for y, mc in ((1.75, 0), (2.9, 0.3)):
            scr(f, V(a if s < 0 else b, y, zm), X * s, not mc, mc)
        scr(f, V((a + b) / 2, PY0 - 0.1, zm), -Y, False, 0.2)
        ln = Shape()
        sb(ln, a, b, PY0 - 0.106, PY0 - 0.096, Z1 + 0.05, Z1 + 0.15)
        decal(deco(f, 'car_c', ln))
        jt = Shape()
        K.joints(jt, a + 0.18, b - 0.18, PY0 + 0.16, PY1 - 0.16, FL, 0.34, 0.34, 0.004)
        decal(deco(f, 'wall_b', jt))
        z0, z1 = FL + GAP, Z2 - GAP
        a, b = (PX0, PM - G) if i == 0 else (PM + G, PX1)
        g = K.glazed(B, 'glass_front', 'frame', a, b, PY0, PY0 + w, z0, z1, 5, 0.16, 0.12)
        for x, mc in (((a + b) / 2 - 0.9, 0), ((a + b) / 2 + 0.9, 0.3)):
            scr(g, V(x, PY0 + w / 2, z1), Z, True, mc)
        e = K.glazed(B, 'glass_end', 'frame', *((PX0, PX0 + w) if s < 0 else (PX1 - w, PX1)), PY0 + w + G, PY1, z0, z1, 4, 0.42, 0.12)
        scr(e, V(PX0 if s < 0 else PX1, 2.33, z0 + 0.22), X * s, True)
        k = part('upper_back', 'wall', bx(*((PX0 + w + G, PM - G) if s < 0 else (PM + G, PX1 - w - G)), PY1 - w, PY1, z0, z1), bev=0.012)
        xm = (a + b) / 2
        for x, mc in ((xm - 0.85, 0), (xm + 0.85, 0.3)):
            scr(k, V(x, PY1, z0 + 0.2), Y, not mc, mc)
        wn, fr = Shape(), Shape()
        for u in (-1.0, 0, 1.0):
            sb(fr, xm + u - 0.32, xm + u + 0.32, PY1 - 0.004, PY1 + 0.012, z0 + 0.4, z0 + 0.8, 0.004)
            for t in (-0.15, 0.15):
                sb(wn, xm + u + t - 0.135, xm + u + t + 0.135, PY1 + 0.004, PY1 + 0.017, z0 + 0.43, z0 + 0.77)
        deco(k, 'frame', fr)
        deco(k, 'glass_d', wn)
        r = RF[i] = part('pit_roof', 'roof', bx(a - (0.1 if s < 0 else 0), b + (0.1 if s > 0 else 0), PY0 - 0.14, PY1 + 0.1, Z2, Z2 + 0.18), bev=0.02)
        for (x, y), mc in ((((-4.3, 3.2), 0), ((-1.5, 3.2), 0.3)) if s < 0 else (((-0.85, 3.2), 0), ((2.05, 1.35), 0.3))):
            scr(r, V(x, y, Z2 + 0.18), Z, not mc, mc)
        ed = Shape()
        sb(ed, a, b, PY0 - 0.146, PY0 - 0.134, Z2 + 0.03, Z2 + 0.15)
        decal(deco(r, 'car', ed))
    upstairs()
    on_the_roof()


def garage_one(z):
    """The Slechtvalk's garage: tools in good order, and a wall of spare parts."""
    g = lambda x, y: S.at(x, y)
    p, d = stand('workbench', 'wood', -3.75, 3.02, (0.55, 0.22), 0.38, lambda q: q.box(V(-0.55, -0.22, 0.33), V(0.55, 0.22, 0.38), 0.012).box(V(-0.52, -0.18, 0), V(-0.46, 0.18, 0.34), 0).box(V(0.46, -0.18, 0), V(0.52, 0.18, 0.34), 0).box(V(-0.5, -0.16, 0.1), V(0.5, 0.16, 0.13), 0), at=(0.12, 0, 0.38))
    d('crew_b', lambda q: q.box(V(-0.44, -0.08, 0.38), V(-0.24, 0.06, 0.47), 0.012).box(V(-0.36, -0.14, 0.44), V(-0.32, 0.12, 0.5), 0))
    d('steel', lambda q: q.cyl(V(-0.34, -0.2, 0.46), 0.012, 0.2, axis=X, seg=6).box(V(0.32, -0.12, 0.38), V(0.5, 0.0, 0.39), 0).box(V(0.32, 0.0, 0.38), V(0.5, 0.01, 0.5), 0))
    d('car_c', lambda q: q.box(V(-0.4, -0.12, 0.13), V(-0.1, 0.1, 0.27), 0.02))
    d('red', lambda q: q.box(V(0.05, -0.12, 0.13), V(0.35, 0.1, 0.25), 0.02))
    p, d = stand('tool_chest', 'car', -2.55, 3.04, (0.32, 0.2), 0.56, lambda q: q.box(V(-0.32, -0.19, 0.05), V(0.32, 0.2, 0.56), 0.02))
    d('metal', lambda q: [q.box(V(-0.26, -0.2, 0.12 + k * 0.085), V(0.26, -0.19, 0.135 + k * 0.085), 0) for k in range(5)])
    d('black', lambda q: [q.cyl(V(a, b, 0.035), 0.035, 0.04, axis=X, seg=10) for a in (-0.25, 0.25) for b in (-0.13, 0.13)])
    p, d = stand('tyre_rack', 'steel', -4.12, 1.98, (0.24, 0.5), 0.66, lambda q: [q.box(V(s * 0.2 - 0.02, -0.5, zz), V(s * 0.2 + 0.02, 0.5, zz + 0.03), 0) for s in (-1, 1) for zz in (0.06, 0.6)] + [q.box(V(-0.22, k * 0.48 - 0.02, 0), V(0.22, k * 0.48 + 0.02, 0.66), 0) for k in (-1, 1)] + [q.box(V(-0.1, -0.1, 0.58), V(0.1, 0.1, 0.66), 0.01)], at=(0, 0, 0.66))
    d('rubber', lambda q: [K.hoop(q, [(0.13, -0.11), (0.2, -0.11), (0.225, -0.07), (0.225, 0.07), (0.2, 0.11), (0.13, 0.11)], V(0, -0.33 + k * 0.33, 0.33), axis=Y, seg=22) for k in range(3)])
    d('car_c', lambda q: [K.hoop(q, [(0.224, -0.012), (0.232, -0.012), (0.232, 0.012), (0.224, 0.012)], V(0, -0.33 + k * 0.33, 0.33), axis=Y, seg=22) for k in range(3)])

    def laptop(p, k):
        deco(p, 'steel', Shape().box(V(-0.1, -0.24, 0.4) * k, V(0.1, -0.1, 0.412) * k, 0).box(V(-0.1, -0.25, 0.41) * k, V(0.1, -0.24, 0.54) * k, 0))
        deco(p, 'screen', Shape().box(V(-0.085, -0.24, 0.425) * k, V(0.085, -0.236, 0.525) * k, 0))
    folk('data_engineer', 'crew', 'navy', -3.0, 2.15, 35, 0.68, 'hair', 'bun', ((-0.11, -0.16, 0.42), (0.11, -0.16, 0.42)), both(headset, laptop))
    p, d = stand('spare_nose', 'steel', -1.78, 2.2, (0.22, 0.4), 0.52, lambda q: q.box(V(-0.17, -0.3, 0), V(0.17, -0.26, 0.36), 0).box(V(-0.17, 0.26, 0), V(0.17, 0.3, 0.36), 0).box(V(-0.02, -0.28, 0.08), V(0.02, 0.28, 0.12), 0), at=(0, 0.12, 0.52))
    d('car_b', lambda q: K.loft(q, [[V(w * sq(18 * k, 3)[0], y, 0.43 + h * sq(18 * k, 3)[1]) for k in range(20)] for y, w, h in ((0.4, 0.16, 0.12), (0.12, 0.14, 0.1), (-0.2, 0.1, 0.07), (-0.36, 0.06, 0.045))]))
    d('car', lambda q: q.blob(V(0, -0.36, 0.43), (0.07, 0.08, 0.05), seg=14, rings=8))


def garage_two(z):
    """The bath duck's: a bathroom, with a plumber for a mechanic."""
    x, y = 0.05, 2.72
    p, d = stand('bath_on_trestles', 'wood', x, y, (0.5, 0.28), 0.22, lambda q: q.box(V(-0.5, -0.24, 0.16), V(0.5, 0.24, 0.22), 0.012).box(V(-0.42, -0.24, 0), V(-0.34, 0.24, 0.18), 0).box(V(0.34, -0.24, 0), V(0.42, 0.24, 0.18), 0), at=False)
    zt = z + 0.22
    anchor(p, V(x, y, zt), Z)
    q, d = K.thing(B, 'spare_bath', 'enamel', V(x, y, zt + GAP), (0.52, 0.27), 0.36, lambda s: K.loft(s, [[V(0.52 * k * sq(12 * j, 3)[1], 0.27 * k * sq(12 * j, 3)[0], h) for j in range(30)] for k, h in ((0.72, 0.0), (0.92, 0.12), (1.0, 0.3), (1.05, 0.31), (1.05, 0.34))]), p, gap=GAP, at=(0, 0, 0.36))
    d('water', lambda s: s.cyl(V(0, 0, 0.342), 0.2, 0.012, seg=20))
    d('enamel', lambda s: s.cyl(V(0, 0, 0.33), 0.1, 0.06, seg=18))
    d('copper', lambda s: s.tube([V(0.4, 0, 0.34), V(0.42, 0, 0.47), V(0.34, 0, 0.5), V(0.3, 0, 0.45)], [0.02] * 4, seg=8).cyl(V(0.42, 0, 0.44), 0.012, 0.16, axis=Y, seg=8))
    duck(d, 0.62, (-0.34, 0.02, 0.34), turn=60)

    def plunger(p, k):
        deco(p, 'wood', Shape().cyl(V(0.17, -0.14, 0.32) * k, 0.014, 0.46 * k, seg=8))
        deco(p, 'red', Shape().cyl(V(0.17, -0.14, 0.07) * k, 0.075 * k, 0.09 * k, r2=0.03 * k, seg=16))
        deco(p, 'crew_b', Shape().cyl(V(0, 0.0, 0.72) * k, 0.09 * k, 0.05 * k, seg=18).blob(V(0, -0.08, 0.705) * k, (0.07 * k, 0.06 * k, 0.012 * k), seg=12, rings=5))
    folk('plumber', 'crew_b', 'denim', -0.6, 1.85, -20, 0.68, 'hair', 'short', ((-0.17, -0.06, 0.38), (0.17, -0.14, 0.44)), plunger)
    # ducks, in a basket and in a pile
    p, d = stand('duck_basket', 'leather', 1.6, 1.8, (0.32, 0.27), 0.42, lambda q: [K.hoop(q, [(0.25 + 0.012 * k, 0.05 * k), (0.29 + 0.012 * k, 0.05 * k), (0.29 + 0.012 * k, 0.05 * k + 0.045), (0.25 + 0.012 * k, 0.05 * k + 0.045)], V(0, 0, 0), seg=26) for k in range(5)] + [q.cyl(V(0, 0, 0.12), 0.24, 0.2, seg=20)], at=(0, 0, 0.42))
    for k in range(4):
        a = k * 1.57
        duck(d, 0.62, (0.16 * math.cos(a), 0.15 * math.sin(a), 0.2), turn=math.degrees(a) + 90)
    d('yellow', lambda q: q.cyl(V(0, 0, 0.32), 0.09, 0.2, seg=16))
    p, d = stand('shower', 'metal', 1.72, 2.98, (0.28, 0.24), 0.87, lambda q: q.box(V(-0.28, -0.24, 0), V(0.28, 0.24, 0.08), 0.02).tube([V(0.0, 0.2, 0.05), V(0.0, 0.2, 0.8), V(0.0, 0.05, 0.86)], [0.018] * 3, seg=8).cyl(V(0, 0.02, 0.84), 0.09, 0.03, r2=0.04, seg=18).box(V(-0.05, -0.03, 0.84), V(0.05, 0.07, 0.87), 0.006), at=(0, 0.02, 0.87))
    d('c_teal', lambda q: K.shell(q, lambda u, v: V(-0.27 + 0.02 * math.sin(u * 40), -0.24 + u * 0.46, 0.1 + v * 0.74), lambda u, v: V(-0.262 + 0.02 * math.sin(u * 40), -0.24 + u * 0.46, 0.1 + v * 0.74), (0, 1), (0, 1), (22, 1)))
    p, d = stand('towels', 'metal', -0.85, 2.95, (0.17, 0.28), 0.62, lambda q: q.box(V(-0.02, -0.26, 0), V(0.02, -0.22, 0.6), 0).box(V(-0.02, 0.22, 0), V(0.02, 0.26, 0.6), 0).cyl(V(0, 0, 0.58), 0.014, 0.52, axis=Y, seg=8).box(V(-0.12, -0.28, 0), V(0.12, -0.2, 0.03), 0).box(V(-0.12, 0.2, 0), V(0.12, 0.28, 0.03), 0))
    d('pink', lambda q: q.box(V(-0.03, -0.2, 0.26), V(0.03, 0.0, 0.62), 0.012))
    d('car_c', lambda q: q.box(V(-0.03, 0.03, 0.32), V(0.03, 0.19, 0.62), 0.012))


def upstairs():
    z = FL
    # left: the commentators, one of whom has nodded off
    p, d = stand('commentary_desk', 'frame', -3.55, 1.62, (0.72, 0.19), 0.4, lambda q: q.box(V(-0.72, -0.17, 0), V(0.72, 0.17, 0.32), 0.02).box(V(-0.12, -0.12, 0.28), V(0.12, 0.12, 0.4), 0.012), UF[0], z)
    d('black', lambda q: [q.box(V(s * 0.46 - 0.15, 0.02, 0.34), V(s * 0.46 + 0.15, 0.05, 0.55), 0.006) for s in (-1, 1)] + [q.tube([V(s * 0.2, 0.05, 0.32), V(s * 0.24, 0.1, 0.42), V(s * 0.27, 0.16, 0.46)], [0.008, 0.008, 0.02], seg=6) for s in (-1, 1)])
    d('screen', lambda q: [q.box(V(s * 0.46 - 0.135, 0.048, 0.355), V(s * 0.46 + 0.135, 0.056, 0.535), 0) for s in (-1, 1)])
    for nm, x, coat, hair, nod, lean, arms in (('commentator', -3.95, 'c_plum', 'hair_b', 0, -8, ((-0.2, -0.1, 0.42), (0.16, -0.22, 0.4))), ('sleeping_commentator', -3.15, 'c_green', 'hair_c', 34, -14, ((-0.14, -0.24, 0.12), (0.14, -0.24, 0.12)))):
        p, d = stand(nm, 'leather', x, 2.05, (0.18, 0.18), 0.72, lambda q: q.box(V(-0.17, -0.15, 0.2), V(0.17, 0.16, 0.27), 0.03).box(V(-0.16, 0.11, 0.22), V(0.16, 0.17, 0.56), 0.03).cyl(V(0, 0, 0.11), 0.022, 0.2, seg=8).cyl(V(0, 0, 0.015), 0.13, 0.03, seg=14), UF[0], z, at=(0, 0.02, 0.72) if nod == 0 else (0, 0.14, 0.56))
        K.human(B, p, at_(V(x, 2.05, z + GAP + 0.27), 0, 0.82), coat, legs='down', lean=lean, trousers='denim', hair=hair, arms=arms, nod=nod)
    p, d = stand('camera', 'black', -2.0, 1.75, (0.2, 0.22), 0.72, lambda q: q.box(V(-0.09, -0.18, 0.48), V(0.09, 0.16, 0.68), 0.015).cyl(V(0, -0.24, 0.58), 0.06, 0.14, axis=Y, seg=16).box(V(-0.06, -0.06, 0.66), V(0.06, 0.06, 0.72), 0.01), UF[0], z)
    d('steel', lambda q: [q.tube([V(0, 0, 0.5), V(0.18 * math.cos(a), 0.18 * math.sin(a), 0)], [0.016, 0.012], seg=6) for a in (0.5, 2.6, 4.7)])
    d('red_l', lambda q: q.cyl(V(0.05, -0.185, 0.65), 0.014, 0.012, axis=Y, seg=8))
    p, d = stand('trophy_case', 'wood', -2.6, 3.0, (0.42, 0.2), 0.7, lambda q: q.box(V(-0.42, -0.2, 0), V(0.42, 0.2, 0.08), 0.01).box(V(-0.42, 0.16, 0.06), V(0.42, 0.2, 0.7), 0).box(V(-0.42, -0.2, 0.06), V(-0.38, 0.2, 0.7), 0).box(V(0.38, -0.2, 0.06), V(0.42, 0.2, 0.7), 0).box(V(-0.42, -0.2, 0.64), V(0.42, 0.2, 0.7), 0).box(V(-0.4, -0.17, 0.36), V(0.4, 0.18, 0.39), 0), UF[0], z)
    cup = lambda q, x, zz, k: q.lathe([(0.05 * k, zz), (0.045 * k, zz + 0.03 * k), (0.014 * k, zz + 0.06 * k), (0.014 * k, zz + 0.09 * k), (0.065 * k, zz + 0.15 * k), (0.075 * k, zz + 0.24 * k)], V(x, -0.02, 0), seg=16)
    d('metal', lambda q: [cup(q, x, zz, k) for x, zz, k in ((-0.24, 0.08, 1.0), (0.24, 0.39, 0.9))])
    d('car_c', lambda q: [cup(q, x, zz, k) for x, zz, k in ((0.02, 0.08, 1.05), (0.25, 0.08, 0.8), (-0.2, 0.39, 0.95))])
    # right: guests, with cake
    p, d = stand('buffet', 'paint', -0.2, 1.72, (0.6, 0.22), 0.4, lambda q: q.box(V(-0.6, -0.22, 0.02), V(0.6, 0.22, 0.36), 0.015).box(V(-0.12, -0.12, 0.3), V(0.12, 0.12, 0.4), 0.01), UF[1], z)
    d('car', lambda q: q.box(V(-0.606, -0.226, 0.3), V(0.606, 0.226, 0.364), 0.004))
    d('c_cream', lambda q: q.cyl(V(-0.36, 0.02, 0.42), 0.14, 0.12, seg=22).cyl(V(-0.36, 0.02, 0.52), 0.09, 0.09, seg=20))
    d('red', lambda q: [q.blob(V(-0.36 + 0.115 * math.cos(a), 0.02 + 0.115 * math.sin(a), 0.49), (0.02,) * 3, seg=7, rings=5) for a in (k * math.pi / 4 for k in range(8))] + [q.blob(V(-0.36, 0.02, 0.585), (0.026,) * 3, seg=8, rings=6)])
    d('c_green', lambda q: [q.lathe([(0.035, 0.36), (0.035, 0.5), (0.013, 0.56), (0.013, 0.62)], V(x, y, 0), seg=12) for x, y in ((0.28, 0.08), (0.38, 0.0))])
    d('glass_d', lambda q: [q.cyl(V(0.48 + 0.05 * (k % 2), -0.12 + 0.07 * k, 0.4), 0.018, 0.08, seg=8) for k in range(4)])

    def tophat(p, k):
        deco(p, 'black', Shape().cyl(V(0, 0, 0.71) * k, 0.125 * k, 0.014 * k, seg=20).cyl(V(0, 0, 0.8) * k, 0.082 * k, 0.17 * k, r2=0.09 * k, seg=20).box(V(-0.025, -0.1, 0.5) * k, V(0.025, -0.08, 0.53) * k, 0.004))
        deco(p, 'red', Shape().cyl(V(0, 0, 0.735) * k, 0.085 * k, 0.03 * k, seg=20))
        deco(p, 'glass_d', Shape().cyl(V(0.17, -0.15, 0.51) * k, 0.02 * k, 0.09 * k, seg=8))
    K_ = (('guest', 'c_teal', 0.95, 1.85, -35, 'hair_c', 'short', tophat), ('guest', 'c_plum', 0.55, 2.35, 25, 'hair', 'bun', None))
    for nm, coat, x, y, t, hair, st, ex in K_:
        folk(nm, coat, 'black', x, y, t, 0.68, hair, st, ((-0.17, -0.08, 0.38), (0.17, -0.15, 0.45)), ex, UF[1], z)
    p, d = stand('sofa', 'c_teal', 1.55, 2.95, (0.5, 0.24), 0.46, lambda q: q.box(V(-0.5, -0.24, 0.04), V(0.5, 0.24, 0.24), 0.04).box(V(-0.5, 0.08, 0.1), V(0.5, 0.24, 0.46), 0.05).box(V(-0.5, -0.24, 0.1), V(-0.38, 0.24, 0.34), 0.04).box(V(0.38, -0.24, 0.1), V(0.5, 0.24, 0.34), 0.04), UF[1], z, at=(0, 0.16, 0.46))
    d('car_c', lambda q: K.pillow(q, V(-0.24, 0.02, 0.32), (0.22, 0.2, 0.09), Matrix.Rotation(math.radians(60), 4, 'X'), n=10))
    p, d = stand('plant', 'wall_b', -0.75, 3.0, (0.17, 0.17), 0.26, lambda q: q.lathe([(0.1, 0), (0.14, 0.22), (0.15, 0.26)], (0, 0, 0), seg=18), UF[1], z)
    d('leaf', lambda q: [q.tube(*K.flowing([V(0.06 * math.cos(a), 0.06 * math.sin(a), 0.24), V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.5), V(0.24 * math.cos(a), 0.2 * math.sin(a), 0.6 + 0.05 * (k % 3))], [0.012, 0.04, 0.004], 3), seg=5) for k, a in enumerate([j * 0.9 for j in range(7)])])


def on_the_roof():
    z = Z2 + 0.18
    # the name, on its frame along the front
    x, y = -2.85, 1.42
    p = part('sign', 'steel', solid(V(x - 1.35, y - 0.17, z + GAP), V(x + 1.35, y + 0.17, z + GAP + 0.16), lambda q: q.box(V(x - 1.35, y - 0.1, z + GAP), V(x + 1.35, y + 0.1, z + GAP + 0.16), 0.012)))
    for u in (-1.18, 1.18):
        scr(p, V(x + u, y, z + GAP + 0.16), Z, u < 0, 0.0 if u < 0 else 0.2)
    anchor(RF[0], V(x + 0.3, y, z), Z)
    q = Shape()
    for k in range(5):
        u = x - 1.0 + k * 0.5
        K.bar(q, V(u, y + 0.05, z + 0.15), V(u, y + 0.05, z + 0.78), 0.02, side=Y)
        K.bar(q, V(u, y + 0.05, z + 0.55), V(u, y + 0.09, z + 0.16), 0.014, side=X)
    for h in (0.32, 0.68):
        sb(q, x - 1.12, x + 1.12, y + 0.04, y + 0.06, z + h, z + h + 0.022)
    deco(p, 'carbon', q)
    deco(p, 'car', K.letters(Shape(), 'CIRCUIT', facing(V(x, y + 0.03, z + 0.5), -Y), 0.46, 0.07, 0.008, 1.08))
    # the podium
    zz = z
    P = ((0.75, 0.42, '1', 'car_c'), (0.05, 0.28, '2', 'metal'), (1.45, 0.2, '3', 'copper'))
    for x, h, n, m in P:
        p, d = stand(f'podium_{n}', 'paint', x, 2.2, (0.335, 0.3), h, lambda q: q.box(V(-0.335, -0.3, 0), V(0.335, 0.3, h), 0.02), RF[1], zz, at=(-0.12, -0.3, 0.3) if h > 0.36 else False, n=-Y)
        d(m, lambda q: q.box(V(-0.337, -0.302, h - 0.05), V(0.337, 0.302, h - 0.012), 0))
        text(p, 'car', n, V(x + (0.0 if h < 0.36 else 0.13), 2.2 - 0.302, zz + GAP + h * 0.42), -Y, min(0.2, h * 0.55), 0.012, 0.005)
        anchor(p, V(x, 2.2, zz + GAP + h), Z)
        t = zz + GAP + h + GAP
        if n == '1':
            q, d = K.thing(B, 'winner', 'snail', V(x, 2.2, t), (0.17, 0.28), 0.42, lambda q: q.box(V(-0.05, -0.1, 0.0), V(0.05, 0.12, 0.05), 0.01), at=(0, 0.06, 0.42), turn=-20)
            snail(d, 1.15)
            d('leaf', lambda q: K.torus(q, V(0, -0.2, 0.13), 0.085, 0.022, axis=V(0, -0.5, 1), seg=18, ring=6))
        elif n == '2':
            q, d = K.thing(B, 'second', 'duck', V(x, 2.2, t), (0.17, 0.2), 0.46, lambda q: K.blend(q, [(V(0, 0.03, 0.13), (0.155, 0.19, 0.12)), (V(0, -0.07, 0.33), (0.105, 0.11, 0.105)), (V(0, 0.21, 0.22), (0.065, 0.065, 0.055))], 0.035), turn=0)
            d('beak', lambda q: q.blob(V(0, -0.19, 0.31), (0.055, 0.065, 0.024), seg=10, rings=6))
            d('black', lambda q: [q.blob(V(s * 0.055, -0.155, 0.37), (0.017,) * 3, seg=6, rings=4) for s in (-1, 1)])
            d('car', lambda q: q.cyl(V(0, -0.155, 0.17), 0.045, 0.02, axis=Y, seg=14).tube([V(-0.07, -0.11, 0.25), V(0, -0.17, 0.2), V(0.07, -0.11, 0.25)], [0.01] * 3, seg=5))
        else:
            def bottle(p, k):
                deco(p, 'c_green', Shape().tube([V(0.13, -0.18, 0.4) * k, V(0.13, -0.26, 0.55) * k, V(0.13, -0.29, 0.62) * k], [0.036 * k, 0.034 * k, 0.012 * k], seg=10))
                deco(p, 'foam', Shape().tube(*K.flowing([V(0.13, -0.3, 0.64) * k, V(0.12, -0.38, 0.8) * k, V(0.1, -0.52, 0.84) * k, V(0.09, -0.62, 0.76) * k], [0.012, 0.03, 0.045, 0.02], 4), seg=7))
            folk('third', 'car', 'car_b', x, 2.2, 10, 0.66, 'hair_b', 'long', ((-0.2, -0.05, 0.62), (0.13, -0.18, 0.42)), bottle, p, zz + GAP + h)
    p, d = stand('roof_fan', 'metal', -2.55, 2.6, (0.42, 0.34), 0.3, lambda q: q.box(V(-0.42, -0.34, 0), V(0.42, 0.34, 0.24), 0.02), RF[0], z, at=(0.0, 0.0, 0.3), mc=0.1)
    d('carbon', lambda q: [K.hoop(q, [(0.05, 0), (0.15, 0), (0.15, 0.03), (0.05, 0.03)], V(k * 0.21, 0, 0.235), seg=18) for k in (-1, 1)])
    d('steel', lambda q: [q.box(V(-0.36 + k * 0.1, -0.345, 0.05), V(-0.32 + k * 0.1, 0.345, 0.19), 0) for k in range(8)] + [q.cyl(V(0, 0, 0.26), 0.08, 0.08, seg=12)])

    def spot(p, k):
        deco(p, 'black', Shape().cyl(V(-0.035, -0.13, 0.645) * k, 0.026 * k, 0.12 * k, axis=Y, seg=10).cyl(V(0.035, -0.13, 0.645) * k, 0.026 * k, 0.12 * k, axis=Y, seg=10))
        deco(p, 'car', Shape().cyl(V(0, 0.0, 0.72) * k, 0.09 * k, 0.05 * k, seg=18))
    folk('fan', 'c_green', 'denim', -3.85, 2.35, 25, 0.62, 'hair', 'short', ((-0.06, -0.15, 0.6), (0.06, -0.15, 0.6)), spot, RF[0], z, 0.3)


# ===================================================================== the timing tower =====================================================================
def tower():
    x, y = 3.5, 2.45
    b = part('tower_base', 'concrete', bx(x - 0.62, x + 0.62, y - 0.62, y + 0.62, GZ + GAP, 2.35), bev=0.03)
    anchor(S.at(x, y), V(x, y, GZ), Z)
    for n, u, mc in ((X, -0.35, 0), (Y, 0.0, 0.2), (-Y, 0.3, 0)):
        t = Z.cross(n)
        scr(b, V(x, y, 2.0) + n * 0.62 + t * u, n, n == X, mc)
    st = Shape()
    K.stripes(st, facing(V(x, y - 0.622, 2.25), -Y), 1.18, 0.12, 0.14)
    K.stripes(st, facing(V(x + 0.622, y, 2.25), X), 1.18, 0.12, 0.14)
    decal(deco(b, 'car', st))
    dr = Shape()
    sb(dr, x + 0.61, x + 0.632, y - 0.05, y + 0.4, GZ + 0.01, GZ + 0.52, 0.004)
    deco(b, 'frame', dr)
    zs = (2.35 + GAP, 3.65, 4.95)
    anchor(b, V(x, y, 2.35), Z)
    rows = ('1 SLAK', '2 EEND', '3 VALK', '4 OMA', '5 MOL', '6 ?')
    for i in range(2):
        z0, z1 = zs[i] + (GAP if i else 0), zs[i + 1]
        s = part('tower_shaft', 'tower', bx(x - 0.42, x + 0.42, y - 0.42, y + 0.42, z0, z1, step=0.3), bev=0.02)
        anchor(s, V(x, y, z1), Z)
        scr(s, V(x, y + 0.42, z0 + 0.45), Y, True)
        scr(s, V(x, y + 0.42, z0 + 1.02), Y, False, 0.2)
        pn = Shape()
        led = Shape()
        for n in (-Y, X):
            fr = facing(V(x, y, (z0 + z1) / 2) + n * 0.42, n)
            pn.box(V(-0.36, -0.58, 0), V(0.36, 0.58, 0.02), 0.006, fr)
            for k in range(3):
                r = rows[(1 - i) * 3 + k]
                K.letters(led, r, fr @ Matrix.Translation(V(0, 0.38 - k * 0.38, 0.021)), 0.165, 0.004, 0.003, 1.0, curve=2)
        deco(s, 'black', pn)
        decal(deco(s, 'led', led))
    z = 4.95 + GAP
    f = part('tower_clock', 'car', bx(x - 0.52, x + 0.52, y - 0.52, y + 0.52, z, z + 0.95, step=0.3), bev=0.04)
    scr(f, V(x, y + 0.52, z + 0.22), Y, True)
    fc, ha, rg = Shape(), Shape(), Shape()
    for n in (-Y, X, Y):
        fr = facing(V(x, y, z + 0.5) + n * 0.52, n)
        o = fr.translation
        fc.cyl(o + n * 0.008, 0.36, 0.016, axis=n, seg=36)
        K.hoop(rg, [(0.35, 0), (0.39, 0), (0.39, 0.035), (0.35, 0.035)], o, axis=n, seg=36)
        for k in range(12):
            a = math.pi * k / 6
            d = fr.to_3x3() @ V(math.sin(a), math.cos(a), 0)
            K.bar(ha, o + n * 0.02 + d * 0.27, o + n * 0.02 + d * 0.32, 0.018 if k % 3 else 0.032, 0.006, side=n.cross(d))
        for a, l, w in ((math.radians(-62), 0.18, 0.034), (math.radians(20), 0.27, 0.022)):
            d = fr.to_3x3() @ V(math.sin(a), math.cos(a), 0)
            K.bar(ha, o + n * 0.026 - d * 0.04, o + n * 0.026 + d * l, w, 0.008, side=n.cross(d))
    deco(f, 'paint', fc)
    deco(f, 'metal', rg)
    decal(deco(f, 'black', ha))
    zt = z + 0.95
    anchor(f, V(x, y, zt), Z)
    r = part('tower_roof', 'car_b', bx(x - 0.6, x + 0.6, y - 0.6, y + 0.6, zt + GAP, zt + 0.16), bev=0.03)
    scr(r, V(x - 0.32, y - 0.32, zt + 0.16), Z, True)
    scr(r, V(x + 0.32, y - 0.3, zt + 0.16), Z, False, 0.25)
    p, d = stand('flagpole', 'steel', x, y + 0.2, (0.17, 0.17), 0.36, lambda q: q.box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.36), 0.03).cyl(V(0, 0, 0.66), 0.018, 1.04, seg=8), r, zt + 0.16, at=(0.06, -0.09, 0.36))
    chequers(lambda m, fn: d(m, fn), V(0.018, 0, 0.74), V(1, -0.35, 0), 0.72, 0.42, 6, 4, 0.03)
    d('car_c', lambda q: q.blob(V(0, 0, 1.19), (0.04,) * 3, seg=10, rings=7))


foundation()
soils()
dens()
basement()
ground()
car()
crew()
pit_wall()
track()
pit_exit()
pits()
tower()
K.fewer_shades((('black', 'carbon', 'rubber'), ('metal', 'steel'), ('paint', 'car_b', 'helmet', 'foam', 'enamel', 'white'), ('wood', 'leather'), ('red', 'car', 'crew'), ('car_c', 'yellow')))
B.join()
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.09, base=0.95, grain={'concrete': ((1.4, 1.4, 1.4), 0.12), 'asphalt': ((2, 2, 2), 0.08), 'wood': ((9, 9, 1.5), 0.12)})
B.save(ROOT, 'pitstop')
