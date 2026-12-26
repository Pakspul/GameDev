"""The airport for Unscrew: the harbour crane's sister. A slice of airport with an airliner at its gate, the Gierzwaluw (Dutch for swift;
the harbour's ship is the Zwaluw, the swallow), a terminal, a control tower and the baggage basement under the apron.

Nothing is static: apron, basement, soil and foundation come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/airport.blend and exports games/unscrew/real/airport.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/airport.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: from the top down and from the outside in. Under the crown and the side panels of the plane sit its passengers, under
the cabin floor lies the hold, under a cowl an engine; the terminal opens from the roof; the tower from its radar.

No deadlocks, because every screw points up, outwards, or down where nothing is below it (only the foundation):
  * what stands on something hides its anchors: plane > gear > apron > basement and soil > foundation;
  * nothing on the terminal or the jet bridge points at the plane, so the walls on that side hang from the floor or roof above them;
  * nothing on the plane points down.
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
RND = random.Random(11)


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, opacity
B = K.Build({
    'plane': ('#f5f3ec', 0.42), 'plane_b': ('#c2cad3', 0.45, 0.1), 'livery': ('#1f5fa8', 0.45), 'livery_b': ('#f0922c', 0.5), 'wing': ('#d3d8dd', 0.45, 0.2),
    'metal': ('#aeb4bc', 0.35, 0.5), 'steel': ('#7a818c', 0.45, 0.4), 'dark': ('#3a3f49', 0.55, 0.2), 'black': ('#22252c', 0.6), 'rubber': ('#282a30', 0.9),
    'glass': ('#bfe3ea', 0.06, 0.1, 0, 0.24), 'glass_d': ('#1d3145', 0.08, 0.3), 'paint': ('#f4efe2', 0.7), 'yellow': ('#f2b632', 0.5), 'red': ('#d2433a', 0.5),
    'wall': ('#efe7d8', 0.65), 'wall_b': ('#d2c6b0', 0.7), 'frame': ('#2c6f78', 0.5, 0.1), 'roof': ('#8d979f', 0.7), 'floor': ('#cbbfa9', 0.6), 'tower': ('#e9e5da', 0.7), 'tower_b': ('#d2603a', 0.6),
    'concrete': ('#b9b4a8', 0.9), 'concrete_b': ('#a39d90', 0.9), 'asphalt': ('#777a80', 0.95), 'asphalt_b': ('#6b6e75', 0.95), 'grass': ('#86ad55', 0.95),
    'soil': ('#8a6248', 0.95), 'soil_b': ('#735038', 0.95), 'soil_c': ('#a57b5a', 0.95), 'rock': ('#9a948a', 0.95), 'rock_b': ('#7f7a72', 0.95), 'copper': ('#c27a45', 0.35, 0.6),
    'seat': ('#2b6f9e', 0.85), 'carpet': ('#4a5d78', 0.95), 'belt': ('#31343b', 0.85), 'tug': ('#f0a024', 0.45), 'truck': ('#d9483b', 0.4), 'tank': ('#eef0ee', 0.4), 'van': ('#3f9364', 0.45),
    'c_red': ('#c8433a', 0.6), 'c_blue': ('#2f6cb3', 0.6), 'c_green': ('#3f9364', 0.6), 'c_teal': ('#2b98a3', 0.6), 'c_plum': ('#8a4a86', 0.6), 'c_cream': ('#e9dfc6', 0.6), 'leather': ('#9a6238', 0.65),
    'vest': ('#f0742a', 0.8), 'navy': ('#27375c', 0.8), 'denim': ('#4c6a94', 0.9), 'skin': ('#e3ab84', 0.7), 'skin_b': ('#8a5a3c', 0.7), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85), 'hair_c': ('#b9b6b0', 0.85),
    'helmet': ('#fbfaf5', 0.4), 'duck': ('#ffd43c', 0.4), 'beak': ('#f28a2b', 0.5), 'wood': ('#b98a55', 0.85), 'dog': ('#c08a4e', 0.9), 'mole': ('#4d4654', 0.9), 'leaf': ('#4f9a55', 0.9),
    'lamp': ('#fff2c4', 0.4, 0.0, 2.0), 'red_l': ('#ff5a46', 0.4, 0.0, 2.2), 'green_l': ('#59eb95', 0.4, 0.0, 2.0), 'screen': ('#6fd0ff', 0.4, 0.0, 1.4),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
BEV = 0.016
G = 0.006     # half the seam between two slabs
GAP = 0.007   # what stands on something stands this far above it

# ===================================================================== the plan =====================================================================
# x: from the terminal (left) to the plane's tail (right); y: from the front to the back; z: up.
X0, X1, YY = -4.6, 4.7, 3.6
BZ0, BZ = 0.2, 0.45             # the foundation
AZ0, GZ = 1.357, 1.66           # the apron: its underside, and the ground everything stands on
HX, HY = -2.6, -0.3             # the baggage basement lies to the right of HX and in front of HY; the rest is soil
R0, C = 0.88, 3.04              # the plane's fuselage: radius and the height of its axis
FL = C - 0.2                    # its cabin floor, level with the upper floor of the terminal and the jet bridge
TX0, TX1, TY0, TY1 = -4.5, -2.75, -3.45, 1.35   # the terminal
BASE, APRON = {}, {}


def host_at(d, x, y):
    for (x0, x1, y0, y1), o in d.items():
        if x0 <= x <= x1 and y0 <= y <= y1:
            return o
    raise ValueError((x, y))


def apron_at(x, y):
    return host_at(APRON, x, y)


def text(host, m, s, at, d, h, depth=0.012, fat=0.003, spacing=1.05, mc=0.0):
    return K.text(B, host, m, s, facing(at, d), h, depth, fat, spacing, mc)


def stand(name, m, x, y, half, h, look, host=None, z=GZ, turn=0.0, mc=0.0, at=None, n=Z, more=()):
    """thing() on the apron, or on host at height z."""
    return K.thing(B, name, m, V(x, y, z + GAP), half, h, look, host or apron_at(x, y), turn, mc, at, n, GAP, more)


def folk(name, coat, legs, x, y, turn, h, hair, style, arms, extra=None, host=None, z=GZ, mc=0.0):
    anchor(host or apron_at(x, y), V(x, y, z), Z, mc)
    return K.folk(B, name, coat, legs, V(x, y, z + GAP), turn, h, hair, style, arms, extra, mc)


DOWN = ((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4))


def bag(q, w, d, h, at=(0, 0, 0), bev=0.03):
    x, y, z = at
    q.box(V(x - w / 2, y - d / 2, z), V(x + w / 2, y + d / 2, z + h), bev)


def grip(q, w, d, h, at=(0, 0, 0)):
    """What makes a box a suitcase: a handle, two straps and corners."""
    x, y, z = at
    for k in (-0.28, 0.28):
        q.box(V(x + k * w - 0.018, y - d / 2 - 0.006, z + 0.01), V(x + k * w + 0.018, y + d / 2 + 0.006, z + h + 0.006), 0)
    q.box(V(x - 0.06, y - d / 2 - 0.03, z + h * 0.55), V(x + 0.06, y - d / 2, z + h * 0.62), 0)


def duck(d, k=1.0, at=(0, 0, 0)):
    a = Vector(at)
    d('duck', lambda q: K.blend(q, [(a + V(0, 0.03, 0.12) * k, (0.14 * k, 0.17 * k, 0.11 * k)), (a + V(0, -0.07, 0.3) * k, (0.095 * k, 0.1 * k, 0.095 * k)), (a + V(0, 0.19, 0.2) * k, (0.06 * k, 0.06 * k, 0.05 * k))], 0.035 * max(k, 0.7)))
    d('beak', lambda q: q.blob(a + V(0, -0.18, 0.285) * k, (0.05 * k, 0.06 * k, 0.022 * k), seg=10, rings=6))
    d('black', lambda q: [q.blob(a + V(s * 0.05, -0.145, 0.335) * k, (0.016 * k,) * 3, seg=6, rings=4) for s in (-1, 1)])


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
            deco(p, 'concrete_b', rb)
            pl = Shape()
            for u in (-1.05, 1.05):
                for v in (-1.2, 1.2):
                    pl.cyl(V(xm + u, ym + v, 0.12), 0.13, 0.2, seg=16, bev=0.015)
            deco(p, 'concrete_b', pl)


def soils():
    zt = AZ0 - GAP
    blocks = (('soil', X0, HX - G, -YY, HY - G), ('soil', X0, 0.05 - G, HY + G, YY), ('soil', 0.05 + G, X1, HY + G, YY))
    for i, (nm, a, b, c, d) in enumerate(blocks):
        if i == 0:
            p = part(nm, 'soil', bx(a, b, c, d, BZ + GAP, zt), bev=0.02)
        else:
            f = Fine()
            u0, u1 = (1.55, 4.0) if i == 1 else (0.7, 3.2)      # along the back edge, from its right to its left end
            K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 2, BZ + GAP, zt, u0, u1, 0.6, 1.26, 0.8, step=0.06, even=True)
            p = part(nm, 'soil', f, bev=0.0)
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
        if i:       # the back wall of the basement: tiles, a pipe and lamps
            q = Shape()
            w0 = max(a, HX)
            sb(q, w0, b, c - 0.012, c + 0.004, BZ + 0.02, zt - 0.01)
            decal(deco(p, 'concrete', q))
            j, pi, lm = Shape(), Shape(), Shape()
            for k in range(1, 4):
                sb(j, w0, b, c - 0.016, c - 0.01, BZ + k * 0.22 - 0.004, BZ + k * 0.22 + 0.004)
            decal(deco(p, 'concrete_b', j))
            pi.cyl(V((w0 + b) / 2, c - 0.07, 1.24), 0.04, b - w0 - 0.04, axis=X, seg=10)
            pi.cyl(V((w0 + b) / 2, c - 0.06, 1.13), 0.025, b - w0 - 0.04, axis=X, seg=8)
            deco(p, 'copper', pi)
            for k in range(3):
                x = w0 + (b - w0) * (k + 0.5) / 3
                sb(lm, x - 0.16, x + 0.16, c - 0.045, c - 0.008, 0.98, 1.02)
            deco(p, 'lamp', lm)


den_of = {}


def dens():
    """Who lives under a runway: moles with ear defenders, who have built an airport of their own, and rabbits with a departure lounge."""
    zf = 0.6
    yb = YY - 0.24
    p, b, u0, u1 = den_of[1]

    def mole(q):
        K.blend(q, [(V(0, 0.02, 0.15), (0.13, 0.11, 0.15)), (V(0, -0.03, 0.34), (0.1, 0.1, 0.09)), (V(0, -0.13, 0.32), (0.04, 0.07, 0.035)), (V(-0.13, -0.09, 0.16), (0.05, 0.05, 0.04)), (V(0.13, -0.09, 0.16), (0.05, 0.05, 0.04))], 0.03)

    def ears(d, m='yellow'):
        d(m, lambda q: [q.cyl(V(s * 0.108, -0.02, 0.35), 0.05, 0.05, axis=X, seg=14, bev=0.01) for s in (-1, 1)])
        d('black', lambda q: K.torus(q, V(0, -0.02, 0.35), 0.108, 0.012, axis=Y, seg=16, ring=5, a0=0, a1=180))
        d('beak', lambda q: q.blob(V(0, -0.2, 0.325), (0.022, 0.02, 0.018), seg=8, rings=5))
    f = lambda u: b - u  # noqa: E731
    q, g, d = K.den(B, p, 'mole_controller', 'mole', V(f(u0 + 0.38), yb, zf), 0.2, 0.18, mole, 180, 0.46, GAP)
    ears(d)
    d('red', lambda s: [s.box(V(k * 0.2 - 0.012, -0.12, 0.16), V(k * 0.2 + 0.012, -0.1, 0.36), 0).cyl(V(k * 0.2, -0.115, 0.4), 0.05, 0.014, axis=Y, seg=14) for k in (-1, 1)])

    def worm_plane(s):      # a plane made of a carrot, on a runway of its own
        s.box(V(-0.26, -0.12, 0), V(0.26, 0.24, 0.1), 0.02)
        s.box(V(-0.12, -0.1, 0.05), V(0.12, -0.06, 0.29), 0.02)
    q, g, d = K.den(B, p, 'mole_airport', 'asphalt', V(f(u0 + 1.2), yb, zf), 0.27, 0.18, worm_plane, 180, 0.36, GAP)
    d('paint', lambda s: [s.box(V(-0.22 + k * 0.1, 0.02, 0.1), V(-0.17 + k * 0.1, 0.05, 0.104), 0) for k in range(5)], True)
    d('livery_b', lambda s: s.tube([V(-0.2, 0.08, 0.22), V(-0.05, 0.08, 0.23), V(0.12, 0.08, 0.22), V(0.23, 0.08, 0.21)], [0.055, 0.06, 0.045, 0.01], seg=12))
    d('leaf', lambda s: [s.blob(V(-0.27, 0.08 + a, 0.26 + b_), (0.07, 0.016, 0.03), seg=8, rings=5) for a, b_ in ((-0.03, 0.01), (0.03, 0.01), (0, 0.04))])
    d('wood', lambda s: s.box(V(-0.04, -0.12, 0.215), V(0.04, 0.24, 0.235), 0.004).box(V(-0.17, 0.0, 0.215), V(-0.13, 0.16, 0.23), 0.004))
    q, g, d = K.den(B, p, 'mole_pilot', 'mole', V(f(u0 + 2.02), yb, zf), 0.2, 0.18, mole, 190, 0.5, GAP)
    ears(d, 'red')
    d('leather', lambda s: s.blob(V(0, -0.01, 0.4), (0.1, 0.1, 0.055), seg=14, rings=8))
    d('metal', lambda s: [K.torus(s, V(k * 0.042, -0.115, 0.385), 0.034, 0.011, axis=Y, seg=14, ring=5) for k in (-1, 1)])
    d('c_red', lambda s: K.torus(s, V(0, -0.02, 0.25), 0.1, 0.03, seg=16, ring=6).tube([V(0.09, 0.02, 0.25), V(0.18, 0.08, 0.27), V(0.27, 0.1, 0.25)], [0.035, 0.03, 0.02], seg=7))

    p, b, u0, u1 = den_of[2]

    def rabbit(s):
        K.blend(s, [(V(0, 0.02, 0.14), (0.12, 0.11, 0.14)), (V(0, -0.03, 0.33), (0.09, 0.085, 0.085)), (V(-0.06, -0.11, 0.04), (0.045, 0.08, 0.035)), (V(0.06, -0.11, 0.04), (0.045, 0.08, 0.035))], 0.03)

    def face(d, lop=0.0):
        d('wall_b', lambda s: [s.tube([V(k * 0.045, 0.0, 0.38), V(k * 0.06, 0.01, 0.47), V(k * (0.065 + lop), 0.03, 0.56 - lop * 0.8)], [0.025, 0.034, 0.014], seg=8) for k in (-1, 1)])
        d('black', lambda s: [s.blob(V(k * 0.045, -0.105, 0.355), (0.013, 0.01, 0.017), seg=6, rings=4) for k in (-1, 1)])
        d('beak', lambda s: s.blob(V(0, -0.12, 0.32), (0.018, 0.014, 0.013), seg=8, rings=5))
    for k, (u, m, t) in enumerate(((0.36, 'c_cream', 176), (0.98, 'dog', 186))):
        q, g, d = K.den(B, p, 'rabbit', m, V(f(u0 + u), yb, zf), 0.19, 0.18, rabbit, t, 0.4, GAP)
        face(d, 0.08 * k)
        d(('c_blue', 'c_plum')[k], lambda s: s.box(V(-0.12, -0.17, 0.0), V(0.12, -0.1, 0.17), 0.02))
        d('yellow', lambda s: s.box(V(-0.05, -0.18, 0.08), V(0.05, -0.17, 0.13), 0))
    q, g, d = K.den(B, p, 'carrot_board', 'wood', V(f(u0 + 1.75), yb, zf), 0.3, 0.27, lambda s: s.box(V(-0.3, -0.12, 0.12), V(0.3, -0.06, 0.52), 0.012).box(V(-0.22, -0.08, 0), V(-0.17, 0.2, 0.3), 0).box(V(0.17, -0.08, 0), V(0.22, 0.2, 0.3), 0), 180, 0.54, GAP)
    d('dark', lambda s: s.box(V(-0.27, -0.128, 0.4), V(0.27, -0.12, 0.49), 0))
    d('livery_b', lambda s: [s.tube([V(x, -0.13, 0.22), V(x + 0.09, -0.13, 0.17)], [0.022, 0.004], seg=7) for x in (-0.25, 0.15)])
    decal(deco(q, 'yellow', K.letters(Shape(), 'VERTREK', g @ Matrix.Translation(V(0, -0.25, 0.445)) @ facing((0, 0, 0), -Y), 0.055, 0.008, 0.002, 1.05)))


def basement():
    z = BZ

    def st(name, m, x, y, half, h, look, **k):
        return stand(name, m, x, y, half, h, look, host_at(BASE, x, y), z, **k)
    # two conveyor belts, with a scanner between them that has found something
    for nm, x0, x1 in (('belt_in', -2.45, 0.4), ('belt_out', 1.62, 4.5)):
        x = (x0 + x1) / 2
        hx = (x1 - x0) / 2
        p, d = st(nm, 'metal', x, -1.75, (hx, 0.3), 0.32, lambda q: q.box(V(-hx, -0.3, 0.2), V(hx, 0.3, 0.32), 0.012), at=(-hx * 0.55, -0.3, 0.18), n=-Y, more=(((hx * 0.55, -0.3, 0.18), -Y, 0.35),))  # noqa: B023
        d('belt', lambda q: q.box(V(-hx + 0.03, -0.24, 0.31), V(hx - 0.03, 0.24, 0.326), 0))  # noqa: B023
        d('steel', lambda q: [q.box(V(-hx + 0.14 + k * (hx * 2 - 0.28) / 3 - 0.03, s * 0.24 - 0.03, 0), V(-hx + 0.14 + k * (hx * 2 - 0.28) / 3 + 0.03, s * 0.24 + 0.03, 0.22), 0) for k in range(4) for s in (-1, 1)])  # noqa: B023
        d('yellow', lambda q: q.box(V(-hx + 0.02, -0.306, 0.27), V(hx - 0.02, -0.298, 0.295), 0), True)  # noqa: B023
        zt = z + GAP + 0.32
        items = ((-1.95, 'c_red', 0.42, 0.3), (-0.75, 'leather', 0.46, 0.34)) if nm == 'belt_in' else ((2.2, 'c_teal', 0.4, 0.36), (3.75, 'c_plum', 0.46, 0.28))
        for xx, m, w, h in items:
            p2, d2 = stand('suitcase', m, xx, -1.75, (w / 2, 0.17), h, lambda q: bag(q, w, 0.32, h), p, zt, turn=RND.uniform(-9, 9), mc=0 if m != 'c_plum' else 0.3)  # noqa: B023
            d2('black', lambda q: grip(q, w, 0.32, h))  # noqa: B023
    sx = 1.01
    p, d = st('scanner', 'tank', sx, -1.75, (0.54, 0.42), 0.68, lambda q: q.box(V(-0.54, -0.42, 0.0), V(0.54, 0.42, 0.28), 0.03).box(V(-0.54, -0.42, 0.26), V(0.54, -0.33, 0.68), 0.02).box(V(-0.54, 0.33, 0.26), V(0.54, 0.42, 0.68), 0.02).box(V(-0.54, -0.42, 0.58), V(0.54, 0.42, 0.68), 0.03), more=(((-0.36, -0.42, 0.2), -Y, 0),))
    d('black', lambda q: [q.box(V(s * 0.53 - 0.012, -0.32 + k * 0.08, 0.3), V(s * 0.53 + 0.012, -0.25 + k * 0.08, 0.58), 0) for s in (-1, 1) for k in range(8)])
    d('screen', lambda q: q.box(V(-0.3, -0.428, 0.31), V(0.3, -0.42, 0.56), 0))
    d('dark', lambda q: q.blob(V(0.0, -0.43, 0.4), (0.1, 0.004, 0.06), seg=14, rings=6).blob(V(-0.075, -0.43, 0.48), (0.045, 0.004, 0.045), seg=12, rings=6).box(V(-0.15, -0.434, 0.47), V(-0.1, -0.428, 0.485), 0), True)
    d('red_l', lambda q: q.cyl(V(0.42, -0.3, 0.7), 0.035, 0.06, seg=12))
    # in front: lost property, the night shift, the sniffer dog, and a cat that would rather have gone by train
    p, d = st('lost_property', 'steel', -1.85, -3.05, (0.55, 0.19), 0.72, lambda q: [q.box(V(-0.55, -0.19, zz), V(0.55, 0.19, zz + 0.03), 0) for zz in (0.02, 0.35, 0.69)] + [q.box(V(a - 0.018, b - 0.018, 0), V(a + 0.018, b + 0.018, 0.72), 0) for a in (-0.53, 0.53) for b in (-0.17, 0.17)], more=(((0.38, -0.19, 0.52), -Y, 0.3),))
    d('c_green', lambda q: q.box(V(-0.5, -0.12, 0.05), V(-0.16, 0.12, 0.28), 0.03))
    d('c_blue', lambda q: q.box(V(-0.1, -0.13, 0.05), V(0.16, 0.13, 0.33), 0.03))
    d('livery_b', lambda q: K.torus(q, V(-0.33, -0.05, 0.53), 0.1, 0.035, axis=V(0, 1, 0.3), seg=20, ring=8))
    d('leather', lambda q: q.lathe([(0.05, 0.38), (0.085, 0.42), (0.05, 0.5), (0.07, 0.56), (0.02, 0.61), (0.014, 0.67)], V(-0.08, 0, 0), seg=14).box(V(0.22, -0.13, 0.05), V(0.5, 0.13, 0.22), 0.02))
    d('red', lambda q: q.tube([V(0.12, -0.1, 0.4), V(0.2, 0.08, 0.66)], [0.012, 0.035], seg=8))
    text(p, 'paint', 'GEVONDEN', V(-1.85, -3.05 - 0.194, z + GAP + 0.705), -Y, 0.05, 0.006, 0.0)
    x = 2.55
    p, d = st('night_shift', 'c_blue', x, -2.95, (0.5, 0.2), 0.27, lambda q: q.box(V(-0.5, -0.2, 0), V(0.0, 0.2, 0.25), 0.035).box(V(0.02, -0.19, 0), V(0.5, 0.2, 0.2), 0.035), at=(0.37, -0.19, 0.17), n=-Y)
    d('black', lambda q: [grip(q, 0.5, 0.4, 0.24, (-0.25, 0, 0)), grip(q, 0.46, 0.38, 0.19, (0.26, 0, 0))])
    d('c_cream', lambda q: K.pillow(q, V(-0.39, 0.02, 0.3), (0.19, 0.3, 0.1)))
    # asleep along x: hips in the middle, the head to the left
    K.human(B, p, Matrix.Translation(V(x + 0.03, -2.93, z + 0.275)) @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Scale(0.9, 4), 'vest', legs='out', lean=84, trousers='navy', hair='hair', arms=((-0.13, -0.12, 0.1), (0.13, -0.12, 0.12)))
    p, d = st('sniffer_dog', 'dog', 0.45, -2.95, (0.17, 0.26), 0.5, lambda q: K.blend(q, [(V(0, 0.08, 0.27), (0.1, 0.19, 0.1)), (V(0, -0.14, 0.4), (0.085, 0.09, 0.085)), (V(0, -0.24, 0.37), (0.04, 0.07, 0.038)), (V(0, -0.06, 0.32), (0.07, 0.08, 0.09))] + [(V(a, b, 0.1), (0.035, 0.04, 0.12)) for a in (-0.06, 0.06) for b in (-0.05, 0.2)], 0.035), turn=-28, at=(0, -0.13, 0.49))
    d('leather', lambda q: [q.blob(V(s * 0.085, -0.12, 0.4), (0.022, 0.045, 0.075), seg=8, rings=6) for s in (-1, 1)] + [q.tube([V(0, 0.25, 0.3), V(0, 0.33, 0.4), V(0, 0.33, 0.5)], [0.025, 0.02, 0.01], seg=7)])
    d('black', lambda q: q.blob(V(0, -0.305, 0.385), (0.022, 0.018, 0.017), seg=8, rings=5).blob(V(-0.042, -0.21, 0.435), (0.012,) * 3, seg=6, rings=4).blob(V(0.042, -0.21, 0.435), (0.012,) * 3, seg=6, rings=4))
    d('vest', lambda q: q.cyl(V(0, 0.07, 0.275), 0.113, 0.16, axis=Y, seg=16))
    p, d = st('cat_carrier', 'c_teal', 3.65, -2.95, (0.25, 0.2), 0.36, lambda q: q.box(V(-0.25, -0.17, 0), V(0.25, 0.2, 0.06), 0.02).box(V(-0.25, -0.17, 0.28), V(0.25, 0.2, 0.36), 0.03).box(V(-0.25, -0.17, 0.02), V(-0.2, 0.2, 0.32), 0.015).box(V(0.2, -0.17, 0.02), V(0.25, 0.2, 0.32), 0.015).box(V(-0.24, 0.16, 0.02), V(0.24, 0.2, 0.32), 0), mc=0.2)
    d('metal', lambda q: [q.box(V(-0.2 + k * 0.057 - 0.005, -0.165, 0.05), V(-0.2 + k * 0.057 + 0.005, -0.155, 0.29), 0) for k in range(1, 7)])
    d('hair_c', lambda q: K.blend(q, [(V(0, 0.02, 0.12), (0.11, 0.11, 0.09)), (V(0, -0.06, 0.2), (0.065, 0.06, 0.055)), (V(-0.045, -0.06, 0.255), (0.016, 0.012, 0.022)), (V(0.045, -0.06, 0.255), (0.016, 0.012, 0.022))], 0.025))
    d('green_l', lambda q: [q.blob(V(k * 0.026, -0.12, 0.21), (0.012, 0.006, 0.012), seg=6, rings=4) for k in (-1, 1)])
    # columns that carry the apron
    for x in (1.5, 4.42):
        p, d = st('column', 'concrete', x, -3.33, (0.17, 0.17), AZ0 - 2 * GAP - z, lambda q: q.box(V(-0.15, -0.15, 0), V(0.15, 0.15, AZ0 - 2 * GAP - z), 0.02).box(V(-0.17, -0.17, 0.78), V(0.17, 0.17, AZ0 - 2 * GAP - z), 0.012))
        scr(p, V(x, -3.5, 0.95), -Y, True)
        q = Shape()
        K.stripes(q, facing(V(x, -3.481, 0.62), -Y), 0.3, 0.24, 0.1)
        decal(deco(p, 'yellow', q))


def apron():
    for i in range(3):
        for s, y0, y1 in ((-1, -YY, 0.0), (1, 0.0, YY)):
            a, b = seam(AXS[i], AXS[i + 1], i, 3)
            c, d = (y0, y1 - G) if s < 0 else (y0 + G, y1)
            m = 'concrete' if i == 0 else 'asphalt'
            p = part('apron', m, bx(a, b, c, d, AZ0, GZ, step=0.45), bev=0.02)
            APRON[AXS[i], AXS[i + 1], y0, y1] = p
            xm = (a + b) / 2
            zm = (AZ0 + GZ) / 2
            scr(p, V(xm - 0.8, s * YY, zm), Y * s, True)
            scr(p, V(xm + 0.8, s * YY, zm), Y * s, False, 0.3)
            if i != 1:
                sx = -1 if i == 0 else 1
                scr(p, V(X0 if i == 0 else X1, s * 1.0, zm), X * sx, True)
                scr(p, V(X0 if i == 0 else X1, s * 2.5, zm), X * sx, False, 0.45)
            jt, pt = Shape(), Shape()
            K.joints(jt, a, b, c, d, GZ, 1.03, 1.2, 0.006)
            decal(deco(p, 'concrete_b' if i == 0 else 'asphalt_b', jt))
            if i:
                for _ in range(5):
                    u, v = RND.uniform(a + 0.2, b - 0.6), RND.uniform(c + 0.2, d - 0.6)
                    sb(pt, u, u + RND.uniform(0.15, 0.45), v, v + RND.uniform(0.12, 0.4), GZ - 0.004, GZ + 0.0015)
                decal(deco(p, 'asphalt_b', pt))
            # the line the nose wheel follows, the safety line round the stand, and a strip of grass at the back
            ln, wl = Shape(), Shape()
            if s < 0:
                sb(ln, max(a, -2.6), b, -0.05, -0.012, GZ - 0.004, GZ + 0.003)
            else:
                sb(ln, max(a, -2.6), b, 0.012, 0.05, GZ - 0.004, GZ + 0.003)
            decal(deco(p, 'yellow', ln))
            yy = s * 2.62 if s < 0 else 3.5
            sb(wl, max(a, -2.6), b, yy - 0.025, yy + 0.025, GZ - 0.004, GZ + 0.003)
            for k in range(6 if s < 0 else 0):
                x = max(a, -2.6) + (b - max(a, -2.6)) * (k + 0.5) / 6
                sb(wl, x - 0.14, x + 0.14, -3.52, -3.48, GZ - 0.004, GZ + 0.003)
            decal(deco(p, 'red' if s < 0 else 'paint', wl))
    p = apron_at(-1.0, -0.5)
    decal(deco(p, 'yellow', K.letters(Shape(), '7', K.frame(V(-0.6, -0.55, GZ), Y, -X, Z), 0.5, 0.006, 0.01)))


# ===================================================================== the plane =====================================================================
# Along x, with its nose to the terminal. A place on the fuselage is (x, a): a in degrees round it, 0 at the back, 90 on top, 180 at the front (-y).
FUS = K.Curve([(-2.2, 0.06, -0.17), (-2.12, 0.26, -0.15), (-1.85, 0.54, -0.1), (-1.5, 0.76, -0.045), (-1.15, 0.86, -0.01), (-0.8, R0, 0.0), (2.4, R0, 0.0),
               (2.9, 0.84, 0.03), (3.6, 0.58, 0.2), (4.2, 0.3, 0.37), (4.55, 0.12, 0.45)])


def F(x, a, d=0.0):
    r, o = FUS(x)
    t = math.radians(a)
    return V(x, (r + d) * math.cos(t), C + o + (r + d) * math.sin(t))


def surf(x, a, d=0.0):
    p = F(x, a, d)
    n = (F(x, a + 0.5) - F(x, a - 0.5)).cross(F(min(x + 0.01, 4.55), a) - F(max(x - 0.01, -2.2), a)).normalized()
    t = math.radians(a)
    return p, n if n.dot(V(0, math.cos(t), math.sin(t))) > 0 else -n


def fus_shell(sh, x0, x1, a0, a1, th=0.06, dx=0.17, da=7.5):
    K.shell(sh, lambda x, a: F(x, a), lambda x, a: F(x, a, -th), (x0, x1), (a0, a1), (max(1, round((x1 - x0) / dx)), max(2, round((a1 - a0) / da))), (2, max(2, math.ceil((a1 - a0) / 18))))
    return sh


def on_fus(p, x, a, force=False, mc=0.0):
    q, n = surf(x, a)
    return scr(p, q, n, force, mc)


def fus_skin(host, m, x0, x1, a0, a1, n=(6, 2), lift=0.004, mc=0.0):
    return decal(deco(host, m, K.skin(Shape(), surf, (x0, x1), (a0, a1), n, lift), mc))


def fus_text(host, m, s, x, a, h, side):
    """Lettering that follows the fuselage: side -1 is the front (-y), 1 the back."""
    r = FUS(x)[0]

    def wrap(p):
        q, n = surf(x + p.x * -side, a + math.degrees(p.y / r) * side)
        return q + n * (p.z + 0.002)
    return decal(deco(host, m, K.bend(K.letters(Shape(), s, Matrix.Identity(4), h, 0.008, 0.002, 1.05), wrap)))


def windows(host, xs, side):
    """Cabin windows: a dark pane in a light rim."""
    g, r = Shape(), Shape()
    for x in xs:
        a = 13 if side > 0 else 167
        K.skin(r, surf, (x - 0.062, x + 0.062), (a - 6.2, a + 6.2), (1, 3), 0.004)
        K.skin(g, surf, (x - 0.042, x + 0.042), (a - 4.4, a + 4.4), (1, 3), 0.008)
    decal(deco(host, 'plane_b', r))
    decal(deco(host, 'glass_d', g))


SX = (-1.145, 0.2, 1.6, 2.9)            # the three cabin sections
LO, HI = -14.5, 50                      # where the belly, the side panels and the crown meet
BELLY, FLOOR = {}, {}


def cabin():
    for i, (nm, x0, x1) in enumerate(zip(('fore', 'mid', 'aft'), SX, SX[1:])):
        a, b = x0 + G, x1 - G
        xm = (a + b) / 2
        # the belly: a trough with a cargo floor and a rib that carries the cabin floor
        sh = Fine()
        fus_shell(sh, a, b, 180 - LO + 0.4, 360 + LO - 0.4)
        sh.box(V(a + 0.02, -0.41, C - 0.78), V(b - 0.02, 0.41, C - 0.7), 0)
        sh.box(V(a + 0.14, -0.55, C - 0.66), V(a + 0.3, 0.55, C - 0.36 - GAP), 0)
        p = BELLY[i] = part(f'belly_{nm}', 'plane_b', sh, bev=0.008, seg=1)
        anchor(p, V(a + 0.22, -0.3, C - 0.36 - GAP), Z)
        anchor(p, V(a + 0.22, 0.3, C - 0.36 - GAP), Z, 0.4)
        if i == 1:          # the fairing between the wings
            deco(p, 'plane_b', Shape().blob(V(1.0, 0, C - 0.85), (0.7, 0.5, 0.13), seg=24, rings=10))
        # the cabin floor
        f = FLOOR[i] = part(f'cabin_floor_{nm}', 'carpet', bx(a + 0.01, b - 0.01, -0.72, 0.72, C - 0.36, FL), bev=0.01, seg=1)
        q = Shape()
        for s in (-1, 1):
            for k in range(5):
                x = a + (b - a) * (k + 0.5) / 5
                sb(q, x - 0.045, x + 0.045, s * 0.135 - 0.008, s * 0.135 + 0.008, FL - 0.004, FL + 0.004)
        deco(f, 'lamp', q)
        # two side panels and the crown
        for side, a0, a1 in ((1, LO, HI - 0.4), (-1, 180 - HI + 0.4, 180 - LO)):
            w = part(f'side_{nm}_{"back" if side > 0 else "front"}', 'plane', fus_shell(Fine(), a, b, a0, a1), bev=0.008, seg=1)
            at = lambda q: q if side > 0 else 180 - q  # noqa: E731
            fus_skin(w, 'livery', a, b, *sorted((at(-12), at(-1.5))))
            fus_skin(w, 'livery_b', a, b, *sorted((at(-1.0), at(1.4))), n=(6, 1))
            door = (i == 0 and side < 0) or (i == 2 and side > 0)
            xd = -0.85 if i == 0 else 2.6
            xs = [x0 + 0.13 + k * 0.235 for k in range(6)]
            windows(w, [x for x in xs if x < x1 - 0.08 and not (door and abs(x - xd) < 0.31)], side)
            if door:        # a door ajar in its frame, with its own small window
                e, h, g = Shape(), Shape(), Shape()
                for u0, u1, v0, v1 in ((xd - 0.21, xd - 0.19, -12, 34), (xd + 0.19, xd + 0.21, -12, 34), (xd - 0.2, xd + 0.2, 33, 34.6), (xd - 0.2, xd + 0.2, -12.6, -11)):
                    K.skin(e, surf, (u0, u1), sorted((at(v0), at(v1))), (1, 6), 0.007)
                decal(deco(w, 'dark', e))
                K.skin(g, surf, (xd - 0.045, xd + 0.045), sorted((at(15), at(22))), (1, 2), 0.009)
                decal(deco(w, 'glass_d', g))
                c, n = surf(xd + 0.11, at(4))
                h.cyl(c + n * 0.008, 0.035, 0.02, axis=n, seg=10)
                deco(w, 'metal', h)
            if i == 1:
                fus_text(w, 'livery', 'GIERZWALUW', xm, at(36), 0.155, side)
                on_fus(w, x0 + 0.36, at(-6), True)
                on_fus(w, x1 - 0.36, at(-6), False, 0.3)
            elif i == 0:
                on_fus(w, -0.44, at(36), True)
                on_fus(w, -0.03, at(-6), False, 0.35)
            else:
                on_fus(w, 2.24, at(36), True)
                on_fus(w, 2.22, at(-6), False, 0.35)
        c = part(f'crown_{nm}', 'plane', fus_shell(Fine(), a, b, HI, 180 - HI, da=8), bev=0.008, seg=1)
        if i == 1:
            anchor(c, F(0.62, 90), Z, 0.0)
            on_fus(c, 1.32, 90, True)
            on_fus(c, 1.32, 62, False, 0.6)
            hp = solid(V(0.27, -0.17, C + R0 - 0.03), V(0.97, 0.17, C + R0 + 0.15), lambda q: q.blob(V(0.62, 0, C + R0 - 0.02), (0.36, 0.16, 0.17), seg=22, rings=12))
            h = part('satellite_dome', 'livery_b', hp)
            scr(h, V(0.62, 0, C + R0 + 0.15), Z, True)
        else:
            on_fus(c, a + 0.3, 90, True)
            on_fus(c, b - 0.3, 90, False, 0.25)
        if i != 1:          # an antenna
            deco(c, 'red', Shape().prism([F(xm, 90, -0.01), F(xm + 0.13, 90, -0.01), F(xm + 0.15, 90, 0.11), F(xm + 0.09, 90, 0.11)], Y * 0.014))


def seat(i, x, y, m='seat', person=None, mc=0.0):
    """An armchair of the Gierzwaluw, looking to the nose, with somebody in it: person(host, frame of the hips)."""
    def look(q):
        q.box(V(-0.17, -0.19, 0.1), V(0.17, 0.16, 0.2), 0.03).box(V(-0.17, 0.1, 0.12), V(0.17, 0.2, 0.52), 0.03).box(V(-0.12, 0.1, 0.5), V(0.12, 0.2, 0.6), 0.03)
        for s in (-1, 1):
            q.box(V(s * 0.185 - 0.02, -0.15, 0.12), V(s * 0.185 + 0.02, 0.14, 0.3), 0.012).box(V(s * 0.12 - 0.015, -0.12, 0), V(s * 0.12 + 0.015, 0.12, 0.12), 0)
    p, d = stand('seat', m, x, y, (0.18, 0.2), 0.6, look, FLOOR[i], FL, turn=-90, mc=mc, at=(0, 0.06, 0.6))
    d('paint', lambda q: q.box(V(-0.115, 0.094, 0.53), V(0.115, 0.206, 0.605), 0.012))
    if person:
        person(p, at_(V(x, y, FL + GAP + 0.2), -90, 0.74) @ Matrix.Translation(V(0, 0.02, 0)))
    return p, d


def passengers():
    def pax(coat, hair, style='short', skin='skin', arms=((-0.15, -0.17, 0.1), (0.15, -0.17, 0.1)), nod=0.0, extra=None, trousers='denim'):
        def go(p, fr):
            head = K.human(B, p, fr, coat, legs='down', lean=6, trousers=trousers, hair=hair, skin=skin, arms=arms, style=style, nod=nod)
            if extra:
                extra(p, fr, head)
        return go

    def put(p, m, fr, fn):
        deco(p, m, K.place(fn(Shape()), fr))
    paper = lambda p, fr, h: (put(p, 'paint', fr, lambda q: q.box(V(-0.2, -0.27, 0.1), V(0.2, -0.255, 0.36), 0)), put(p, 'dark', fr, lambda q: [q.box(V(-0.17, -0.274, 0.12 + k * 0.045), V(0.17 - 0.05 * (k % 2), -0.27, 0.135 + k * 0.045), 0) for k in range(5)] and q))  # noqa: E731
    mask = lambda p, fr, h: put(p, 'livery', h, lambda q: q.cyl(V(0, 0, 0.41), 0.086, 0.045, seg=18))  # noqa: E731

    def skipper(p, fr, h):      # the captain of the Zwaluw, on his way to another ship, with a life ring to be sure
        put(p, 'helmet', h, lambda q: q.cyl(V(0, 0, 0.49), 0.1, 0.05, seg=18).blob(V(0, -0.055, 0.345), (0.062, 0.045, 0.06), seg=12, rings=7))
        put(p, 'livery_b', fr, lambda q: K.torus(q, V(0, -0.03, 0.14), 0.19, 0.045, axis=V(0, 0, 1), seg=24, ring=8))

    def phones(p, fr, h):
        put(p, 'red', h, lambda q: K.torus(q, V(0, 0, 0.42), 0.095, 0.014, axis=Y, seg=16, ring=5, a0=0, a1=180).cyl(V(-0.09, 0, 0.4), 0.034, 0.03, axis=X, seg=10).cyl(V(0.09, 0, 0.4), 0.034, 0.03, axis=X, seg=10))

    seat(0, -0.2, 0.37, 'livery_b', pax('c_plum', 'hair_c', 'bun', extra=paper, arms=((-0.17, -0.24, 0.2), (0.17, -0.24, 0.2))))
    seat(1, 0.56, -0.37, 'seat', pax('c_green', 'hair_b', 'long', nod=18, extra=mask))
    seat(1, 0.56, 0.37, 'seat', pax('navy', None, extra=skipper, trousers='navy'))
    seat(1, 1.22, -0.37, 'seat', pax('c_red', 'hair', 'short', 'skin_b', extra=phones))
    p, d = seat(1, 1.22, 0.37, 'seat')
    duck(d, 0.95, (0, -0.02, 0.2))
    d('black', lambda q: q.box(V(-0.17, -0.1, 0.32), V(0.17, -0.07, 0.345), 0))
    seat(2, 1.95, -0.37, 'seat', pax('c_teal', 'hair', 'bun', nod=14))
    seat(2, 1.95, 0.37, 'seat', pax('c_cream', 'hair', 'long', 'skin_b', extra=paper, arms=((-0.17, -0.24, 0.2), (0.17, -0.24, 0.2))), 0.3)
    p, d = seat(2, 2.55, -0.37, 'seat')
    d('leaf', lambda q: [q.tube(*K.flowing([V(0, 0, 0.34), V(0.05 * math.cos(a), 0.05 * math.sin(a) - 0.02, 0.48), V(0.16 * math.cos(a), 0.12 * math.sin(a) - 0.02, 0.5 + 0.04 * (k % 3))], [0.012, 0.03, 0.004], 3), seg=5) for k, a in enumerate([j * 0.9 for j in range(7)])])
    d('tower_b', lambda q: q.lathe([(0.07, 0.2), (0.1, 0.35), (0.11, 0.37)], V(0, -0.02, 0), seg=16))
    d('black', lambda q: q.box(V(-0.17, -0.13, 0.27), V(0.17, -0.11, 0.3), 0))
    # the galley, the toilet (engaged), the steward at the door
    p, d = stand('galley', 'metal', -0.2, -0.39, (0.24, 0.23), 0.56, lambda q: q.box(V(-0.24, -0.23, 0), V(0.24, 0.23, 0.56), 0.015), FLOOR[0], FL, turn=180, mc=0.1)
    d('steel', lambda q: [q.box(V(-0.21 + k * 0.145, min(s * 0.238, s * 0.226), 0.05), V(-0.08 + k * 0.145, max(s * 0.238, s * 0.226), 0.34), 0.004) for k in range(3) for s in (-1, 1)])
    d('dark', lambda q: [q.box(V(-0.2, min(s * 0.24, s * 0.226), 0.37), V(0.2, max(s * 0.24, s * 0.226), 0.53), 0) for s in (-1, 1)])
    d('red', lambda q: [q.cyl(V(-0.1 + k * 0.1, -0.245, 0.42), 0.025, 0.07, seg=10) for k in range(3)])
    p, d = stand('toilet', 'wall', -0.78, 0.39, (0.25, 0.22), 0.56, lambda q: q.box(V(-0.25, -0.22, 0), V(0.25, 0.22, 0.56), 0.015), FLOOR[0], FL)
    d('plane_b', lambda q: q.box(V(-0.15, -0.228, 0.02), V(0.15, -0.218, 0.53), 0.004))
    d('red_l', lambda q: q.box(V(0.06, -0.235, 0.33), V(0.13, -0.226, 0.36), 0))
    text(p, 'dark', 'WC', V(-0.78, 0.39 - 0.23, FL + 0.45), -Y, 0.08, 0.004)

    def dress(p, k):
        deco(p, 'livery_b', Shape().box(V(-0.02, -0.105, 0.32) * k, V(0.02, -0.09, 0.5) * k, 0).box(V(-0.06, -0.1, 0.5) * k, V(0.06, -0.07, 0.53) * k, 0))
        deco(p, 'livery', Shape().cyl(V(0, 0.01, 0.73) * k, 0.075 * k, 0.05 * k, seg=16))
        deco(p, 'metal', Shape().cyl(V(0.2, -0.17, 0.44) * k, 0.045 * k, 0.1 * k, seg=12))
    folk('steward', 'livery', 'navy', -0.83, -0.32, -12, 0.6, 'hair', 'bun', ((-0.19, -0.1, 0.36), (0.18, -0.15, 0.4)), dress, FLOOR[0], FL)
    # in the hold
    h = (C - 0.36 - GAP) - (C - 0.7 + GAP)

    def hold(i, name, m, x, look, half=(0.4, 0.27), **k):
        return stand(name, m, x, 0, half, h, look, BELLY[i], C - 0.7, **k)
    p, d = hold(0, 'hold_bags', 'c_green', -0.35, lambda q: q.box(V(-0.4, -0.26, 0), V(0.0, 0.26, h), 0.03))
    d('leather', lambda q: q.box(V(0.02, -0.25, 0), V(0.4, 0.0, h - 0.03), 0.03))
    d('c_red', lambda q: q.box(V(0.03, 0.02, 0), V(0.38, 0.26, h - 0.06), 0.03))
    p, d = hold(1, 'duck_crate', 'wood', 1.02, lambda q: q.box(V(-0.44, -0.27, 0), V(0.44, 0.27, 0.05), 0).box(V(-0.44, -0.27, 0), V(0.44, -0.23, 0.24), 0).box(V(-0.44, 0.23, 0), V(0.44, 0.27, 0.24), 0).box(V(-0.44, -0.27, 0), V(-0.4, 0.27, 0.24), 0).box(V(0.4, -0.27, 0), V(0.44, 0.27, 0.24), 0).box(V(-0.08, -0.08, 0.02), V(0.08, 0.08, h), 0.01), (0.44, 0.27))
    for x, y in ((-0.26, -0.09), (0.26, -0.1), (-0.25, 0.13), (0.26, 0.13)):
        duck(d, 0.62, (x, y, 0.06))
    text(p, 'red', 'BADEEND', V(1.02, -0.272, C - 0.58), -Y, 0.09, 0.004)
    p, d = hold(2, 'cello', 'leather', 2.32, lambda q: q.blob(V(0.17, 0, 0.13), (0.24, 0.24, 0.13), seg=18, rings=8).blob(V(-0.1, 0, 0.12), (0.18, 0.17, 0.12), seg=16, rings=8).box(V(-0.42, -0.06, 0.04), V(-0.1, 0.06, 0.18), 0.03).box(V(-0.07, -0.07, 0.1), V(0.07, 0.07, h), 0.02), (0.42, 0.24))
    d('metal', lambda q: [q.box(V(x - 0.02, -0.25, 0.1), V(x + 0.02, -0.2, 0.16), 0.004) for x in (0.05, 0.25)])


def nose():
    x0, x1 = -1.85, SX[0] - G
    # the lower half, with the cockpit's floor
    sh = Fine()
    fus_shell(sh, x0, x1, 165.4, 374.6)
    sh.box(V(x0 + 0.06, -0.52, C - 0.36), V(x1 - 0.01, 0.52, FL), 0)
    lo = part('nose_lower', 'plane', sh, bev=0.008, seg=1)
    for s, a in ((-1, 180), (1, 0)):
        on_fus(lo, -1.42, a, s < 0, 0.0 if s < 0 else 0.2)
    con, sc = Shape(), Shape()
    sb(con, x0 + 0.05, x0 + 0.23, -0.4, 0.4, FL - 0.02, FL + 0.2, 0.03)
    deco(lo, 'dark', con)
    for k in range(-2, 3):
        sb(sc, x0 + 0.225, x0 + 0.236, k * 0.14 - 0.05, k * 0.14 + 0.05, FL + 0.06, FL + 0.16)
    deco(lo, 'screen', sc)
    q2 = Shape()
    K.skin(q2, surf, (x0 + 0.01, x1), (181, 192), (16, 3), 0.005)
    K.skin(q2, surf, (x0 + 0.01, x1), (348, 359), (16, 3), 0.005)
    decal(deco(lo, 'livery', q2))
    # the cockpit's roof with its windscreen
    up = part('cockpit_roof', 'plane', fus_shell(Fine(), x0, x1, 15, 165), bev=0.008, seg=1)
    on_fus(up, -1.36, 90, True)
    gl = Shape()
    for a0, a1 in ((94, 118), (62, 86), (121, 141), (39, 59)):
        K.skin(gl, surf, (x0 + 0.03 if 60 < a0 < 119 else x0 + 0.1, -1.6 if 60 < a0 < 119 else -1.5), (a0, a1), (3, 5), 0.007)
    fr = Shape()
    K.skin(fr, surf, (x0 + 0.005, -1.565), (59.5, 120.5), (3, 10), 0.003)
    K.skin(fr, surf, (x0 + 0.07, -1.47), (120.5, 144), (3, 4), 0.003)
    K.skin(fr, surf, (x0 + 0.07, -1.47), (36, 59.5), (3, 4), 0.003)
    decal(deco(up, 'dark', fr))
    decal(deco(up, 'glass_d', gl))
    ra = Fine()
    prof = [(FUS(x)[0] - 0.002, x) for x in (-2.2, -2.17, -2.12, -2.04, -1.95, x0 - 0.008)]

    def turn(bm, n):        # the radome is a turned shape round a line that drops towards its tip
        rings = [[bm.verts.new(V(x, r * math.cos(2 * math.pi * k / n), C + FUS(x)[1] + r * math.sin(2 * math.pi * k / n))) for k in range(n)] for r, x in prof]
        for a, b in zip(rings, rings[1:]):
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])).smooth = True
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    turn(ra.bm, 36)
    turn(ra.px.bm, 20)
    r = part('radome', 'livery', ra)
    on_fus(r, -1.97, 90, True)
    # captain and first officer
    for y, hair, skin, nm in ((-0.28, 'hair_c', 'skin', 'captain'), (0.28, 'hair', 'skin_b', 'first_officer')):
        def look(q):
            q.box(V(-0.17, -0.14, 0.02), V(0.17, 0.12, 0.14), 0.03).box(V(-0.16, 0.08, 0.05), V(0.16, 0.17, 0.5), 0.03)
        p, d = stand(nm, 'dark', -1.38, y, (0.17, 0.17), 0.5, look, lo, FL, turn=-90, at=(0, 0.06, 0.5))
        h = K.human(B, p, at_(V(-1.38, y, FL + 0.15), -90, 0.7) @ Matrix.Translation(V(0, -0.02, 0)), 'helmet', legs='down', lean=4, trousers='navy', hair=hair, skin=skin, arms=((-0.12, -0.24, 0.16), (0.12, -0.24, 0.16)))
        deco(p, 'navy', K.place(Shape().cyl(V(0, 0, 0.485), 0.1, 0.045, seg=18).blob(V(0, -0.07, 0.465), (0.075, 0.05, 0.012), seg=12, rings=5), h))


# the wings: a place on one is t from the root to the tip and s from the leading to the trailing edge
def wing_at(side, t, s, top):
    y = 0.5 + 2.85 * t
    le, te = 0.25 + 1.3 * t, 1.95 + 0.35 * t
    h = (0.115 - 0.07 * t) * max(0.0, 1 - abs(2 * s - 0.84) ** 3.2 / (1.16 ** 3.2 if s > 0.42 else 0.84 ** 3.2)) ** 0.6 + 0.012
    return V(le + (te - le) * s, side * y, 2.52 + 0.3 * t + (h if top else -h))


def wings():
    for side, sd in ((-1, 'front'), (1, 'back')):
        P = lambda t, s, top=True: wing_at(side, t, s, top)  # noqa: E731, B023
        tk = 0.55
        for nm, t0, t1 in (('wing_inner', 0.0, tk - 0.002), ('wing_outer', tk + 0.002, 1.0)):
            w = part(f'{nm}_{sd}', 'wing', K.shell(Fine(), lambda t, s: P(t, s), lambda t, s: P(t, s, False), (t0, t1), (0, 1), (8, 12), (2, 6)), bev=0.0)  # noqa: B023
            red, ln = Shape(), Shape()
            top = lambda t, s: (P(t, s), Z)  # noqa: E731, B023
            K.skin(ln, top, (t0 + 0.01, t1 - 0.005), (0.735, 0.745), (4, 1), 0.004)
            for t in ([0.18, 0.36] if t0 == 0 else [0.75]):
                K.skin(ln, top, (t, t + 0.006), (0.745, 0.97), (1, 3), 0.004)
            decal(deco(w, 'steel', ln))
            K.skin(red, top, (t0, t1), (0.03, 0.1), (6, 2), 0.004)
            decal(deco(w, 'metal', red))
            if t0 == 0:
                scr(w, P(0.235, 0.33), Z, True)
                scr(w, P(0.235 + 0.02, 0.86 - 0.24), Z, False, 0.45)
                scr(w, P(0.46, 0.42), Z, False, 0.2)
                fl = Shape()        # flap track fairings
                for t in (0.24, 0.47):
                    c = P(t, 0.9, False)
                    fl.blob(c + V(0.02, 0, -0.03), (0.2, 0.035, 0.05), seg=12, rings=7)
                deco(w, 'plane_b', fl)
            else:
                scr(w, P(0.68, 0.45), Z, True)
                scr(w, P(0.88, 0.45), Z, False, 0.3)
                wl = Shape()        # the winglet
                a, b = P(1.0, 0.05), P(1.0, 0.98)
                wl.prism([a + V(0.05, 0, -0.03), b + V(0, 0, -0.03), b + V(0.22, side * 0.12, 0.48), a + V(0.58, side * 0.12, 0.48)], V(0, side * 0.03, 0), 0.006)
                deco(w, 'livery_b', wl)
                deco(w, 'red_l' if side < 0 else 'green_l', Shape().blob(P(0.985, 0.1) + Z * 0.005, (0.045, 0.03, 0.025), seg=10, rings=6))
        engine(side, sd)
        gear(side, sd)


EY = 1.55


def engine(side, sd):
    y, zc = side * EY, 2.1
    under = wing_at(side, (EY - 0.5) / 2.85, 0.42, False).z
    prof = K.Curve([(-0.15, 0.3), (-0.1, 0.325), (0.1, 0.348), (0.5, 0.35), (0.8, 0.32), (1.0, 0.27)])
    N = lambda x, a, d=0.0: V(x, y + (prof(x)[0] + d) * math.cos(math.radians(a)), zc + (prof(x)[0] + d) * math.sin(math.radians(a)))  # noqa: E731

    def cowl(sh, a0, a1):
        A = K.span(-0.15, 1.0, 10)
        bs = K.span(a0, a1, round((a1 - a0) / 11))
        K.slab_into(sh.bm, [[N(x, a) for a in bs] for x in A], [[N(x, a, -0.045) for a in bs] for x in A])
        return sh
    out = 180 if side < 0 else 0
    lo = Fine()
    cowl(lo, 160.6, 379.4)
    K.slab_into(lo.px.bm, [[N(x, a) for a in K.span(160.6, 379.4, 12)] for x in (-0.15, 0.4, 1.0)], [[N(x, a, -0.045) for a in K.span(160.6, 379.4, 12)] for x in (-0.15, 0.4, 1.0)])
    p = part(f'cowl_lower_{sd}', 'plane', lo, bev=0.01, seg=1)
    scr(p, N(0.64, out), Y * side, True)
    anchor(p, V(0.42, y, zc - 0.3), Z)
    # the engine itself: fan, core and exhaust
    c = Fine()
    c.px.box(V(-0.02, y - 0.2, zc - 0.3 + GAP), V(1.1, y + 0.2, zc + 0.2), 0)
    c.look(lambda q: K.turned(q, [(0.13, 0.06), (0.2, 0.1), (0.2, 0.55), (0.23, 0.6), (0.23, 0.72), (0.17, 0.8), (0.17, 1.02), (0.12, 1.16), (0.02, 1.3)], V(0, y, zc), axis=X, seg=26))
    c.look(lambda q: q.box(V(0.2, y - 0.12, zc - 0.29), V(0.75, y + 0.12, zc - 0.12), 0.02))
    e = part(f'engine_{sd}', 'steel', c)
    fan, sp, pi = Shape(), Shape(), Shape()
    for k in range(18):
        a = 2 * math.pi * k / 18
        d = V(0, math.cos(a), math.sin(a))
        K.bar(fan, V(0.02, y, zc) + d * 0.06, V(0.02, y, zc) + d * 0.265, 0.055, 0.008, side=V(0.8, -0.6 * math.sin(a), 0.6 * math.cos(a)))
    deco(e, 'metal', fan)
    K.turned(sp, [(0.004, -0.09), (0.045, -0.05), (0.072, 0.02), (0.075, 0.06)], V(0, y, zc), axis=X, seg=18)
    deco(e, 'dark', sp)
    deco(e, 'paint', Shape().tube([V(-0.055 + 0.02 * k / 2, y + (0.02 + 0.009 * k) * math.cos(k * 0.9), zc + (0.02 + 0.009 * k) * math.sin(k * 0.9)) for k in range(7)], [0.008] * 7, seg=5))
    for k in range(5):
        a = 0.5 + k * 1.15
        pi.tube([V(0.12, y + 0.215 * math.cos(a), zc + 0.215 * math.sin(a)), V(0.35, y + 0.235 * math.cos(a + 0.3), zc + 0.235 * math.sin(a + 0.3)), V(0.58, y + 0.22 * math.cos(a + 0.2), zc + 0.22 * math.sin(a + 0.2))], [0.014] * 3, seg=6)
    deco(e, 'copper', pi)
    anchor(e, V(0.36, y, zc + 0.2), Z)
    # the upper cowl, on its pylon under the wing
    up = Fine()
    cowl(up, 20, 160)
    up.px.box(V(-0.15, y - 0.31, zc + 0.2 + GAP), V(1.0, y + 0.31, zc + 0.34), 0)
    up.box(V(0.72, y - 0.05, zc + 0.27), V(1.5, y + 0.05, under - GAP), 0.0)
    up.look(lambda q: q.prism([V(0.3, y - 0.05, zc + 0.33), V(0.9, y - 0.05, zc + 0.3), V(0.9, y - 0.05, under - 0.03)], Y * 0.1))
    u = part(f'cowl_upper_{sd}', 'plane', up, bev=0.01, seg=1)
    anchor(u, V(1.3, y, under + 0.012), Z)      # the wing rises towards its tip: start just inside it
    for host, a0, a1 in ((lo and p, 160.6, 379.4), (u, 20, 160)):
        lip, st = Shape(), Shape()
        nn = round((a1 - a0) / 11)
        K.skin(lip, lambda x, a: (N(x, a), V(0, math.cos(math.radians(a)), math.sin(math.radians(a)))), (-0.15, -0.06), (a0, a1), (2, nn), 0.005)
        decal(deco(host, 'metal', lip))
        K.skin(st, lambda x, a: (N(x, a), V(0, math.cos(math.radians(a)), math.sin(math.radians(a)))), (0.72, 0.8), (a0, a1), (1, nn), 0.005)
        decal(deco(host, 'livery_b', st))


def wheels(q, hub, c, r, w, axis=Y):
    K.turned(q, [(r * 0.6, -w / 2), (r * 0.93, -w / 2), (r, -w * 0.3), (r, w * 0.3), (r * 0.93, w / 2), (r * 0.6, w / 2)], c, axis=axis, seg=18)
    hub.cyl(c, r * 0.52, w + 0.012, axis=axis, seg=12)


def gear(side, sd):
    x, y = 1.36, side * 0.98
    t = (0.98 - 0.5) / 2.85
    s = (x - (0.25 + 1.3 * t)) / (1.7 - 0.95 * t)
    zt = wing_at(side, t, s, False).z - GAP
    f = solid(V(x - 0.18, y - 0.18, GZ + GAP), V(x + 0.18, y + 0.18, zt), lambda q: q.cyl(V(x, y, (GZ + 0.2 + zt) / 2), 0.05, zt - GZ - 0.2, seg=14).cyl(V(x, y, zt - 0.14), 0.075, 0.28, seg=14).cyl(V(x, y, GZ + 0.2), 0.035, 0.34, axis=Y, seg=10).box(V(x - 0.17, y + side * 0.13, GZ + 0.42), V(x + 0.17, y + side * 0.17, zt - 0.02), 0.01))
    p = part(f'main_gear_{sd}', 'metal', f)
    ty, hb = Shape(), Shape()
    for k in (-0.11, 0.11):
        wheels(ty, hb, V(x, y + k, GZ + GAP + 0.19), 0.19, 0.12)
    deco(p, 'rubber', ty)
    deco(p, 'steel', hb)
    scr(p, V(x, y + side * 0.18, GZ + 0.58), Y * side, True)
    anchor(p, V(x, y, zt + GAP + 0.012), Z)
    anchor(apron_at(x, y), V(x, y, GZ), Z)


def nose_gear():
    x = -1.45
    zt = F(x, 270).z - 0.01
    f = solid(V(x - 0.17, -0.17, GZ + GAP), V(x + 0.17, 0.17, zt), lambda q: q.cyl(V(x, 0, (GZ + 0.15 + zt) / 2), 0.042, zt - GZ - 0.12, seg=12).cyl(V(x, 0, GZ + 0.155), 0.03, 0.26, axis=Y, seg=10).box(V(x - 0.13, -0.17, GZ + 0.36), V(x + 0.13, -0.14, zt), 0.01))
    p = part('nose_gear', 'metal', f)
    ty, hb = Shape(), Shape()
    for k in (-0.085, 0.085):
        wheels(ty, hb, V(x, k, GZ + GAP + 0.145), 0.145, 0.09)
    deco(p, 'rubber', ty)
    deco(p, 'steel', hb)
    deco(p, 'lamp', Shape().cyl(V(x - 0.06, 0, GZ + 0.42), 0.05, 0.04, axis=X, seg=14))
    scr(p, V(x, -0.17, GZ + 0.42), -Y, True)
    anchor(apron_at(x, -0.1), V(x, -0.0, GZ), Z)


def tail():
    x0, x1 = SX[3] + G, 4.55
    sh = Fine()
    fus_shell(sh, x0, x1, 168.4, 371.6, dx=0.16)
    sh.box(V(x0 + 0.02, -0.5, C - 0.22), V(x0 + 0.66, 0.5, C - 0.06), 0)
    lo = part('tail_lower', 'plane', sh, bev=0.008, seg=1)
    on_fus(lo, 3.22, 180, True)
    on_fus(lo, 3.22, 0, False, 0.2)
    q = Shape()
    K.skin(q, surf, (x0, 3.6), (180.8, 192), (16, 3), 0.005)
    K.skin(q, surf, (x0, 3.6), (348, 359.2), (16, 3), 0.005)
    decal(deco(lo, 'livery', q))
    deco(lo, 'dark', Shape().cyl(F(x1, 0) + V(0.0, -FUS(x1)[0], 0), 0.085, 0.05, axis=X, seg=16))
    # the black box, which is orange
    p, d = stand('black_box', 'livery_b', x0 + 0.34, 0, (0.22, 0.27), 0.34, lambda q: q.box(V(-0.22, -0.27, 0), V(0.22, 0.27, 0.2), 0.02).cyl(V(0, 0.0, 0.24), 0.1, 0.4, axis=Y, seg=18).box(V(-0.06, -0.06, 0.2), V(0.06, 0.06, 0.34), 0.01), lo, C - 0.06)
    d('paint', lambda q: q.box(V(-0.224, -0.2, 0.05), V(0.224, -0.14, 0.15), 0).box(V(-0.224, 0.14, 0.05), V(0.224, 0.2, 0.15), 0))
    text(p, 'black', 'ZWARTE DOOS', V(x0 + 0.34, -0.272, C - 0.06 + 0.11), -Y, 0.045, 0.004, 0.0)
    up = part('tail_upper', 'plane', fus_shell(Fine(), x0, x1, 12, 168, dx=0.16), bev=0.008, seg=1)
    on_fus(up, 3.17, 128, True)
    on_fus(up, 3.17, 52, False, 0.3)
    xf = 3.62
    zf = F(xf, 90).z
    anchor(up, V(xf, 0, zf), Z)
    # the fin, with a swift on it
    fn = Fine()
    fn.px.box(V(3.22, -0.17, zf - 0.09), V(4.4, 0.17, zf + 0.2), 0)
    out = [V(3.42, -0.055, zf + 0.15), V(4.5, -0.055, zf + 0.15), V(4.72, -0.055, 5.75), V(4.25, -0.055, 5.75)]
    fn.px.prism(out, Y * 0.11)
    fn.look(lambda q: q.prism([V(3.1, -0.055, zf + 0.0), V(4.5, -0.055, zf - 0.22), V(4.72, -0.055, 5.75), V(4.25, -0.055, 5.75), V(3.55, -0.055, zf + 0.34)], Y * 0.11))
    fn.look(lambda q: q.blob(V(3.82, 0, zf - 0.02), (0.62, 0.13, 0.19), seg=24, rings=12))
    f = part('fin', 'livery', fn, bev=0.02)
    for s in (-1, 1):
        fr = facing(V(4.18, s * 0.058, 4.72), Y * s)
        k = -s      # it flies to the nose on both sides
        w = Shape()
        for pts in ([(0.33, 0.12), (0.1, 0.11), (-0.14, 0.0), (0.08, 0.03)], [(0.12, 0.1), (0.16, 0.05), (-0.06, -0.34), (0.03, -0.03)], [(0.12, 0.1), (0.05, 0.13), (-0.3, 0.42), (-0.02, 0.14)], [(-0.02, 0.05), (0.0, 0.02), (-0.27, -0.12), (-0.1, 0.0)]):
            vs = [w.bm.verts.new(fr @ V(-k * u * 0.72, v * 0.72, 0.004)) for u, v in pts]
            w.bm.faces.new(vs)
        for fc in w.bm.faces:
            fc.normal_update()
            if fc.normal.y * s < 0:
                fc.normal_flip()
        decal(deco(f, 'paint', w))
        rd = Shape()
        K.bar(rd, V(4.36, s * 0.057, zf + 0.2), V(4.58, s * 0.057, 5.72), 0.012, 0.006, side=X)
        decal(deco(f, 'livery_b', rd))
        scr(f, V(4.02, s * 0.055, 4.18), Y * s, s < 0, 0.0 if s < 0 else 0.15)
    deco(f, 'red_l', Shape().blob(V(4.5, 0, 5.77), (0.05, 0.03, 0.03), seg=10, rings=6))
    for s, sd in ((-1, 'front'), (1, 'back')):
        def P(t, u, top):
            h = (0.075 - 0.03 * t) * max(0.0, 1 - abs(2 * u - 0.9) ** 3) ** 0.6 + 0.01
            le, te = 3.55 + 0.55 * t, 4.3 + 0.25 * t
            return V(le + (te - le) * u, s * (0.2 + 1.45 * t), C + 0.32 + 0.12 * t + (h if top else -h))  # noqa: B023
        w = part(f'tailplane_{sd}', 'wing', K.shell(Fine(), lambda t, u: P(t, u, True), lambda t, u: P(t, u, False), (0, 1), (0, 1), (6, 9), (2, 5)))
        scr(w, P(0.42, 0.45, True), Z, True)
        scr(w, P(0.8, 0.5, True), Z, False, 0.5)
        ln = Shape()
        K.skin(ln, lambda t, u: (P(t, u, True), Z), (0.12, 0.98), (0.7, 0.72), (4, 1), 0.004)
        decal(deco(w, 'steel', ln))
        ln = Shape()
        K.skin(ln, lambda t, u: (P(t, u, True), Z), (0.86, 1.0), (0.04, 0.96), (2, 6), 0.004)
        decal(deco(w, 'livery_b', ln))


# ===================================================================== the terminal =====================================================================
def glazed(name, m, x0, x1, y0, y1, z0, z1, n, sill, head, mc=0.0, skip=()):
    """A wall of glass between mullions: to the screws a plain wall. skip: panes left open, for a door."""
    along = 'y' if y1 - y0 > x1 - x0 else 'x'
    f = Fine()
    f.px.box(V(x0, y0, z0), V(x1, y1, z1), 0)
    a0, a1 = (y0, y1) if along == 'y' else (x0, x1)

    def look(q):
        for za, zb in ((z0, z0 + sill), (z1 - head, z1)):
            q.box(V(x0, y0, za), V(x1, y1, zb), 0)
        for k in range(n + 1):
            u = a0 + (a1 - a0) * k / n
            u0, u1 = max(a0, u - 0.028), min(a1, u + 0.028)
            q.box(V(x0, u0, z0), V(x1, u1, z1), 0) if along == 'y' else q.box(V(u0, y0, z0), V(u1, y1, z1), 0)
    f.look(look)
    p = part(name, m, f, mc, bev=0.008, seg=1)
    g = Shape()
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for k in range(n):
        if k in skip:
            continue
        u0, u1 = a0 + (a1 - a0) * k / n + 0.02, a0 + (a1 - a0) * (k + 1) / n - 0.02
        if along == 'y':
            sb(g, xm - 0.01, xm + 0.01, u0, u1, z0 + sill - 0.01, z1 - head + 0.01)
        else:
            sb(g, u0, u1, ym - 0.01, ym + 0.01, z0 + sill - 0.01, z1 - head + 0.01)
    deco(p, 'glass', g)
    return p


TS = -1.05                  # where the terminal's two halves meet
Z1, Z2 = 2.627, 3.967       # undersides of the upper floor and the roof
TF, TR = {}, {}             # the upper floor and the roof


def terminal():
    w = 0.14
    for lv, (z0, z1) in enumerate(((GZ + GAP, Z1 - GAP), (FL + GAP, Z2 - GAP))):
        nm = ('ground', 'upper')[lv]
        # the airside: it hangs from what's above it, so nothing here points at the plane
        for i, (a, b) in enumerate(((TY0, TS - G), (TS + G, TY1))):
            if lv:
                p = glazed(f'glass_front_{nm}', 'frame', TX1 - w, TX1, a, b, z0, z1, 5, 0.14, 0.12, skip=(2, 3) if i == 0 else ())
            else:
                p = part(f'airside_{nm}', 'wall', bx(TX1 - w, TX1, a, b, z0, z1), bev=0.012)
                dr, sl = Shape(), Shape()
                for y in (a + 0.62, b - 0.62):
                    sb(dr, TX1 - 0.006, TX1 + 0.012, y - 0.4, y + 0.4, z0 + 0.0, z0 + 0.72, 0.004)
                    for k in range(1, 7):
                        sb(sl, TX1 + 0.008, TX1 + 0.018, y - 0.39, y + 0.39, z0 + k * 0.1, z0 + k * 0.1 + 0.014)
                deco(p, 'steel', dr)
                deco(p, 'metal', sl)
                for k, y in enumerate((a + 0.62, b - 0.62)):
                    text(p, 'frame', str(i * 2 + k + 1), V(TX1 + 0.002, y, z0 + 0.84), X, 0.13)
            for y in (a + 0.45, b - 0.45):
                anchor(p, V(TX1 - 0.13, y, z1), Z, 0.0 if y < (a + b) / 2 else 0.3)
        # the landside, with the entrance
        if lv:
            p = glazed(f'landside_{nm}', 'frame', TX0, TX0 + w, TY0, TY1, z0, z1, 9, 0.44, 0.12)
        else:
            p = part(f'landside_{nm}', 'wall', bx(TX0, TX0 + w, TY0, TY1, z0, z1), bev=0.012)
            for y, s in ((-2.4, 'AANKOMST'), (0.3, 'VERTREK')):
                fr, gl, aw = Shape(), Shape(), Shape()
                sb(fr, TX0 - 0.012, TX0 + 0.01, y - 0.47, y + 0.47, z0, z0 + 0.66, 0.004)
                for k in (-0.23, 0.23):
                    sb(gl, TX0 - 0.018, TX0, y + k - 0.2, y + k + 0.2, z0 + 0.03, z0 + 0.61)
                deco(p, 'frame', fr)
                deco(p, 'glass_d', gl)
                sb(aw, TX0 - 0.26, TX0 + 0.01, y - 0.55, y + 0.55, z0 + 0.7, z0 + 0.735, 0.008)
                deco(p, 'livery_b', aw)
                text(p, 'frame', s, V(TX0 - 0.002, y, z0 + 0.84), -X, 0.12)
        for k, y in enumerate((-3.15, -1.05, 1.05)):
            scr(p, V(TX0, y, z0 + (0.3 if lv else 0.4)), -X, k == 1, (0.2, 0, 0.45)[k])
        for s, y in ((-1, TY0), (1, TY1)):
            a, b = (y, y + w) if s < 0 else (y - w, y)
            if lv or s < 0:
                p = glazed(f'end_{nm}', 'frame', TX0 + w + G, TX1 - w - G, a, b, z0, z1, 3, 0.44 if lv else 0.4, 0.12)
            else:
                p = part(f'end_{nm}', 'wall', bx(TX0 + w + G, TX1 - w - G, a, b, z0, z1), bev=0.012)
            xm = (TX0 + TX1) / 2
            scr(p, V(xm - 0.45, y, z0 + 0.22), Y * s, s < 0)
            scr(p, V(xm + 0.45, y, z0 + 0.22), Y * s, False, 0.4)
            if s > 0:       # the tower's building is behind this end: it needs a screw that doesn't wait for it
                anchor(p, V(xm, y - 0.13, z1), Z)
    for i, (a, b) in enumerate(((TY0 - 0.03, TS - G), (TS + G, TY1 + 0.03))):
        s = -1 if i == 0 else 1
        ym = (a + b) / 2
        f = TF[i] = part('upper_floor', 'floor', bx(TX0 - 0.03, TX1 + 0.03, a, b, Z1, FL), bev=0.01)
        scr(f, V(TX0 - 0.03, ym - 0.5, (Z1 + FL) / 2), -X, True)
        scr(f, V(TX0 - 0.03, ym + 0.5, (Z1 + FL) / 2), -X, False, 0.3)
        if s < 0:
            scr(f, V(-3.62, a, (Z1 + FL) / 2), -Y, False, 0.2)
        jt = Shape()
        K.joints(jt, TX0 + 0.15, TX1 - 0.15, a + 0.17, b - (0 if i == 0 else 0.17), FL, 0.3, 0.3, 0.004)
        decal(deco(f, 'wall_b', jt))
        r = TR[i] = part('terminal_roof', 'roof', bx(TX0 - 0.09, TX1 + 0.13, a - (0.06 if i == 0 else 0), b + (0.06 if i else 0), Z2, Z2 + 0.2), bev=0.02)
        for x, y, mc in (((-4.2, -3.0, 0), (-4.2, -1.45, 0.25)) if i == 0 else ((-4.2, -0.6, 0), (-3.05, 1.0, 0.25))):
            scr(r, V(x, y, Z2 + 0.2), Z, not mc, mc)
        ed = Shape()
        sb(ed, TX1 + 0.12, TX1 + 0.142, a, b, Z2 + 0.03, Z2 + 0.17)
        decal(deco(r, 'livery', ed))
    inside()
    # on the roof: the name, a fan, a plane spotter
    zr = Z2 + 0.2
    sx = -2.98
    p = part('sign', 'steel', solid(V(sx - 0.17, -3.42, zr + GAP), V(sx + 0.17, -0.38, zr + GAP + 0.16), lambda q: q.box(V(sx - 0.1, -3.42, zr + GAP), V(sx + 0.1, -0.38, zr + GAP + 0.16), 0.012)))
    for y in (-3.27, -0.53):
        scr(p, V(sx, y, zr + GAP + 0.16), Z, y < -2, 0.0 if y < -2 else 0.2)
    anchor(TR[0], V(sx, -2.3, zr), Z)
    anchor(TR[1], V(sx, -0.75, zr), Z)
    q = Shape()
    for k in range(5):
        y = -2.9 + k * 0.5
        K.bar(q, V(sx - 0.05, y, zr + 0.15), V(sx - 0.05, y, zr + 0.62), 0.02, side=X)
    sb(q, sx - 0.06, sx - 0.04, -3.05, -0.75, zr + 0.26, zr + 0.28)
    sb(q, sx - 0.06, sx - 0.04, -3.05, -0.75, zr + 0.52, zr + 0.54)
    deco(p, 'dark', q)
    deco(p, 'livery', K.letters(Shape(), 'LUCHTHAVEN', facing(V(sx - 0.03, -1.9, zr + 0.42), X), 0.36, 0.06, 0.006, 1.06))
    p, d = stand('roof_fan', 'metal', -3.65, 0.45, (0.34, 0.42), 0.3, lambda q: q.box(V(-0.34, -0.42, 0), V(0.34, 0.42, 0.24), 0.02), TR[1], zr, at=(0.0, 0.0, 0.3), mc=0.1)
    d('dark', lambda q: [K.hoop(q, [(0.05, 0), (0.15, 0), (0.15, 0.03), (0.05, 0.03)], V(0, k * 0.21, 0.235), seg=18) for k in (-1, 1)])
    d('steel', lambda q: [q.box(V(-0.345, -0.36 + k * 0.1, 0.05), V(0.345, -0.32 + k * 0.1, 0.19), 0) for k in range(8)] + [q.cyl(V(0, 0, 0.26), 0.08, 0.08, seg=12)])

    def spot(p, k):
        deco(p, 'black', Shape().cyl(V(-0.035, -0.13, 0.645) * k, 0.026 * k, 0.12 * k, axis=Y, seg=10).cyl(V(0.035, -0.13, 0.645) * k, 0.026 * k, 0.12 * k, axis=Y, seg=10))
        deco(p, 'c_green', Shape().cyl(V(0, 0, 0.7) * k, 0.115 * k, 0.014 * k, seg=18).cyl(V(0, 0, 0.728) * k, 0.08 * k, 0.055 * k, seg=18))
    folk('plane_spotter', 'c_red', 'denim', -3.65, -2.25, 62, 0.58, 'hair', 'short', ((-0.06, -0.15, 0.6), (0.06, -0.15, 0.6)), spot, TR[0], zr, 0.3)


def inside():
    # downstairs: a suitcase carousel that only turns for a duck, and the check-in desk
    g = apron_at(-3.9, -2.3)
    x, y = -3.95, -2.3

    def oval(q, r, w, z0, z1):
        n = 28
        o = []
        for k in range(n):
            a = 2 * math.pi * k / n
            o.append(V(r * math.cos(a), r * math.sin(a) + math.copysign(w, math.sin(a) + 1e-6), z0))
        q.prism(o, Z * (z1 - z0))
    p, d = stand('carousel', 'metal', x, y, (0.36, 0.78), 0.26, lambda q: oval(q, 0.36, 0.42, 0, 0.18), g, at=(0, 0.52, 0.26), more=())
    d('belt', lambda q: oval(q, 0.33, 0.42, 0.17, 0.2))
    d('frame', lambda q: oval(q, 0.13, 0.42, 0.17, 0.26))
    anchor(p, V(x, y - 0.3, GZ + GAP + 0.26), Z)
    p2, d2 = stand('lost_duck', 'duck', x, y - 0.3, (0.17, 0.2), 0.42, lambda q: K.blend(q, [(V(0, 0.03, 0.12), (0.15, 0.18, 0.12)), (V(0, -0.07, 0.31), (0.1, 0.1, 0.1)), (V(0, 0.2, 0.2), (0.06, 0.06, 0.05))], 0.035), p, GZ + GAP + 0.26, turn=70)
    d2('beak', lambda q: q.blob(V(0, -0.18, 0.29), (0.05, 0.06, 0.022), seg=10, rings=6))
    d2('black', lambda q: [q.blob(V(s * 0.05, -0.15, 0.345), (0.017,) * 3, seg=6, rings=4) for s in (-1, 1)])
    d2('paint', lambda q: q.box(V(-0.04, 0.12, 0.27), V(0.04, 0.125, 0.4), 0))

    def hat(p, k):
        deco(p, 'c_cream', Shape().cyl(V(0, 0, 0.7) * k, 0.13 * k, 0.014 * k, seg=18).cyl(V(0, 0, 0.73) * k, 0.08 * k, 0.06 * k, seg=18))
    folk('traveller', 'c_teal', 'denim', -3.2, -2.15, -78, 0.62, 'hair', 'short', ((-0.17, -0.06, 0.38), (0.13, -0.16, 0.5)), hat, apron_at(-3.2, -2.15))
    x, y = -4.0, 0.35
    p, d = stand('check_in', 'wall_b', x, y, (0.24, 0.62), 0.42, lambda q: q.box(V(-0.24, -0.62, 0), V(0.24, 0.62, 0.42), 0.02), apron_at(x, y), at=(0, 0.36, 0.42))
    d('frame', lambda q: q.box(V(0.236, -0.6, 0.06), V(0.25, 0.6, 0.34), 0).box(V(-0.2, -0.45, 0.42), V(-0.16, 0.05, 0.86), 0.01))
    d('screen', lambda q: q.box(V(-0.158, -0.42, 0.62), V(-0.15, 0.02, 0.83), 0))
    d('black', lambda q: q.box(V(-0.08, -0.35, 0.42), V(0.05, -0.05, 0.44), 0))

    def surfer(p, k):
        s = Shape().blob(V(0.24, 0.02, 0.42) * k, (0.03 * k, 0.12 * k, 0.5 * k), seg=14, rings=12)
        deco(p, 'livery_b', s)
    folk('surfer', 'c_plum', 'c_cream', -3.25, 0.35, -90, 0.62, 'hair_b', 'long', ((-0.18, -0.08, 0.4), (0.2, -0.05, 0.42)), surfer, apron_at(-3.25, 0.35), mc=0.0)
    # upstairs: the lounge
    z = FL
    for i, y, who in ((0, -2.55, 0), (1, 0.35, 1)):
        x = -3.45

        def look(q):
            q.box(V(-0.62, -0.16, 0.13), V(0.62, 0.14, 0.2), 0.02).box(V(-0.62, 0.11, 0.18), V(0.62, 0.17, 0.44), 0.02).box(V(-0.04, -0.15, 0.18), V(0.04, 0.14, 0.32), 0.01)
            for k in (-0.5, 0.5):
                q.box(V(k - 0.03, -0.14, 0), V(k + 0.03, 0.14, 0.14), 0)
        p, d = stand('bench', 'seat', x, y, (0.62, 0.18), 0.32, look, TF[i], z, turn=90, at=(0, -0.02, 0.32))
        m = at_(V(x, y, z + GAP + 0.2), 90)
        if who == 0:
            K.human(B, p, m @ Matrix.Translation(V(-0.34, 0.0, -0.03)) @ Matrix.Scale(0.78, 4), 'c_green', trousers='navy', hair='hair_c', arms=((-0.13, -0.2, 0.18), (0.13, -0.2, 0.18)))
            deco(p, 'paint', K.place(Shape().box(V(-0.5, -0.2, 0.09), V(-0.18, -0.19, 0.3), 0), m))
            K.human(B, p, m @ Matrix.Translation(V(0.34, 0.0, -0.03)) @ Matrix.Scale(0.78, 4), 'c_red', trousers='denim', hair='hair', skin='skin_b', style='bun', nod=20)
        else:       # delayed since yesterday
            K.human(B, p, m @ Matrix.Translation(V(0.14, -0.02, 0.0)) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Scale(0.8, 4), 'leather', legs='out', lean=82, trousers='denim', hair='hair_b', arms=((-0.12, -0.14, 0.12), (0.12, -0.14, 0.14)))
    # a child with its nose against the glass
    folk('child', 'yellow', 'c_red', -3.08, -3.05, 90, 0.44, 'hair', 'tails', ((-0.14, -0.13, 0.52), (0.14, -0.13, 0.52)), None, TF[0], z, 0.15)
    p, d = stand('coffee_bar', 'wood', -4.1, -2.35, (0.19, 0.6), 0.4, lambda q: q.box(V(-0.17, -0.58, 0), V(0.17, 0.58, 0.37), 0.01).box(V(-0.19, -0.6, 0.36), V(0.19, 0.6, 0.4), 0.01), TF[0], z, at=(0, 0.38, 0.4))
    d('metal', lambda q: q.box(V(-0.12, -0.5, 0.4), V(0.12, -0.12, 0.66), 0.03))
    d('red', lambda q: q.box(V(-0.124, -0.45, 0.56), V(0.124, -0.17, 0.62), 0))
    d('paint', lambda q: [q.cyl(V(0.06, 0.0 + k * 0.08, 0.425), 0.028, 0.05, seg=10) for k in range(3)])
    p, d = stand('departures', 'dark', -4.12, 0.4, (0.17, 0.62), 0.86, lambda q: q.box(V(0.0, -0.62, 0.32), V(0.1, 0.62, 0.86), 0.015).box(V(-0.14, -0.5, 0), V(0.14, -0.44, 0.04), 0).box(V(-0.14, 0.44, 0), V(0.14, 0.5, 0.04), 0).box(V(0.02, -0.5, 0.02), V(0.07, -0.44, 0.4), 0).box(V(0.02, 0.44, 0.02), V(0.07, 0.5, 0.4), 0), TF[1], z)
    d('paint', lambda q: [q.box(V(0.098, -0.55, 0.42 + k * 0.08), V(0.106, -0.55 + (0.36, 0.28, 0.42, 0.3)[k], 0.455 + k * 0.08), 0) for k in range(4)], True)
    d('red_l', lambda q: [q.box(V(0.098, 0.12, 0.42 + k * 0.08), V(0.106, 0.52, 0.455 + k * 0.08), 0) for k in range(4)], True)
    text(p, 'yellow', 'VERTRAAGD', V(-4.12 + 0.101, 0.4, z + GAP + 0.79), X, 0.08, 0.006, 0.001)


# ===================================================================== the jet bridge =====================================================================
def jet_bridge():
    ya, yb, xa, xb, xc, yc = -2.4, -1.6, -2.71, -1.26, -0.45, -1.0
    z0, zw, zr = FL - 0.2, FL + GAP, 3.7
    for nm, x in (('bridge_post', -2.36), ('bridge_leg', -0.85)):
        f = Fine()
        f.px.box(V(x - 0.19, -2.19, GZ + GAP), V(x + 0.19, -1.81, z0 - GAP), 0)
        if nm == 'bridge_post':
            f.look(lambda q: q.cyl(V(x, -2, (GZ + z0) / 2), 0.13, z0 - GZ - 0.02, seg=20).cyl(V(x, -2, GZ + 0.06), 0.19, 0.1, seg=20).cyl(V(x, -2, z0 - 0.06), 0.19, 0.1, seg=20))  # noqa: B023
        else:
            f.look(lambda q: q.box(V(x - 0.08, -2.08, GZ + 0.3), V(x + 0.08, -1.92, z0 - GAP), 0.01).box(V(x - 0.05, -2.3, GZ + 0.15), V(x + 0.05, -1.7, GZ + 0.32), 0.012))  # noqa: B023
        p = part(nm, 'steel', f)
        if nm == 'bridge_leg':
            ty, hb = Shape(), Shape()
            for y in (-2.24, -1.76):
                wheels(ty, hb, V(x, y, GZ + 0.16), 0.15, 0.12, X)
            deco(p, 'rubber', ty)
            deco(p, 'yellow', hb)
        scr(p, V(x, -2.19, GZ + 0.55), -Y, True)
        anchor(p, V(x, -2.0, z0 - GAP), Z)
        anchor(apron_at(x, -2.0), V(x, -2.0, GZ), Z)
    ft = part('bridge_floor', 'floor', bx(xa, xb - G, ya, yb, z0, FL), bev=0.01)
    fc = part('bridge_cab_floor', 'floor', bx(xb, xc, ya, yc, z0, FL), bev=0.01)
    scr(ft, V(-2.5, ya, FL - 0.1), -Y, True)
    scr(ft, V(-1.53, ya, FL - 0.1), -Y, False, 0.3)
    scr(fc, V(-0.55, ya, FL - 0.1), -Y, True)
    scr(fc, V(xc, -1.6, FL - 0.1), X, False, 0.25)
    w = 0.1
    fr = glazed('bridge_window', 'frame', xa, xb - G, ya, ya + w, zw, zr, 4, 0.24, 0.1)
    scr(fr, V(-2.0, ya, zw + 0.13), -Y, True)
    anchor(fr, V(-1.7, ya + w / 2, zr), Z)
    bk = glazed('bridge_window_back', 'frame', xa, xb - G, yb - w, yb, zw, zr, 4, 0.24, 0.1)
    anchor(bk, V(-2.3, yb - w / 2, zr), Z)
    anchor(bk, V(-1.65, yb - w / 2, zr), Z, 0.3)
    f = Fine()
    bx(xb, xc, ya, ya + w, zw, zr, sh=f)
    bx(xc - w, xc - 0.002, ya + 0.003, yc, zw + 0.002, zr - 0.002, sh=f)
    bx(xb + 0.002, xb + w, yb, yc, zw + 0.002, zr - 0.002, sh=f)
    c = part('bridge_cab', 'wall', f, bev=0.01)
    scr(c, V(-1.06, ya, zw + 0.16), -Y, True)
    scr(c, V(xc, -2.05, zw + 0.2), X, False, 0.2)
    anchor(c, V(xc - w / 2, -1.6, zr), Z)
    text(c, 'livery', 'GATE 7', V(-0.855, ya - 0.002, zw + 0.55), -Y, 0.16, 0.012, 0.004)
    q = Shape()
    sb(q, xc - 0.004, xc + 0.006, -1.9, -1.15, zw + 0.34, zw + 0.62)
    deco(c, 'glass_d', q)
    be = Shape()        # the bellows against the plane
    for k in range(4):
        y = yc + 0.012 + k * 0.03
        for x in (xb + 0.05, xc - 0.05):
            sb(be, x - 0.05 + 0.008 * k, x + 0.05 - 0.008 * k, y, y + 0.018, zw, zr + 0.05)
        sb(be, xb + 0.01, xc - 0.01, y, y + 0.018, zr - 0.03, zr + 0.07)
    deco(c, 'dark', be)
    for nm, a, b, c0, d0 in (('bridge_roof', xa, xb - G, ya - 0.13, yb + 0.13), ('bridge_cab_roof', xb, xc + 0.13, ya - 0.13, yc)):
        r = part(nm, 'roof', bx(a, b, c0, d0, zr + GAP, zr + 0.16), bev=0.02)
        xm, ym = (a + b) / 2, (c0 + d0) / 2
        scr(r, V(xm - 0.3, ym, zr + 0.16), Z, True)
        scr(r, V(xm + 0.3, ym + (0 if nm == 'bridge_roof' else 0.35), zr + 0.16), Z, False, 0.25)
        ln = Shape()
        sb(ln, a, b, c0 - 0.004, c0 + 0.004, zr + 0.05, zr + 0.12)
        decal(deco(r, 'livery_b', ln))

    def pack(p, k):
        deco(p, 'c_red', Shape().box(V(-0.09, 0.08, 0.28) * k, V(0.09, 0.2, 0.54) * k, 0.03))
    folk('boarding', 'c_blue', 'denim', -2.05, -2.0, 90, 0.6, 'hair_b', 'long', ((-0.17, -0.08, 0.4), (0.16, -0.12, 0.44)), pack, ft, FL)

    def case(p, k):
        s = Shape()
        bag(s, 0.2 * k, 0.12 * k, 0.26 * k, (0.24 * k, 0.05, 0.02))
        deco(p, 'c_plum', s)
        deco(p, 'black', Shape().cyl(V(0.24, 0.07, 0.35) * k, 0.01 * k, 0.16 * k, seg=6))
    folk('last_caller', 'c_cream', 'navy', -0.87, -1.95, 178, 0.62, 'hair', 'bun', ((-0.17, -0.1, 0.42), (0.23, 0.05, 0.42)), case, fc, FL, 0.1)


# ===================================================================== the control tower =====================================================================
def tower():
    cx, cy = -3.65, 2.55
    c = lambda x, y, z: V(cx + x, cy + y, z)  # noqa: E731
    b = part('tower_base', 'tower', bx(cx - 0.8, cx + 0.8, cy - 0.8, cy + 0.8, GZ + GAP, 2.6), bev=0.03)
    anchor(apron_at(cx, cy), V(cx, cy, GZ), Z)
    for n, u, mc in ((-X, 0.35, 0), (Y, 0.4, 0), (X, 0.5, 0.2)):
        t = Z.cross(n)
        scr(b, c(0, 0, 2.2) + n * 0.8 + t * u, n, n != X, mc)
    dr, fr, st = Shape(), Shape(), Shape()
    sb(fr, cx + 0.79, cx + 0.812, cy - 0.5, cy + 0.0, GZ + 0.01, GZ + 0.7, 0.004)
    sb(dr, cx + 0.8, cx + 0.818, cy - 0.46, cy - 0.04, GZ + 0.02, GZ + 0.66)
    deco(b, 'tower_b', fr)
    deco(b, 'frame', dr)
    for n in (-X, Y):
        t = Z.cross(n)
        for k in (-0.45, -0.1):
            o = c(0, 0, 2.2) + n * 0.8 + t * k
            st.box(V(-0.12, -0.13, 0), V(0.12, 0.13, 0.01), 0, facing(o, n))
    deco(b, 'glass_d', st)
    text(b, 'tower_b', 'TOREN', V(cx + 0.802, cy, 2.46), X, 0.11)
    r = 0.5
    zs = (2.6 + GAP, 3.9, 5.2)
    anchor(b, c(0, 0, 2.6), Z)
    for i in range(2):
        z0, z1 = zs[i] + (GAP if i else 0), zs[i + 1]
        s = part('tower_shaft', 'tower', K.turned(Fine(), [(r, z) for z in K.span(z0, z1, 6)], V(cx, cy, 0), seg=40, coarse=24), bev=0.012, seg=1)
        for n, z, mc in ((-X, 0.45, 0), (Y, 0.85, 0.2), (X, 0.7, 0.0)):
            scr(s, c(0, 0, z0 + z) + n * r, n, n == X, mc)
        anchor(s, c(0, 0, z1), Z)
        g, f = Shape(), Shape()
        for a in (-125, 35, 145):       # slit windows, one above the other
            d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
            for k in range(3):
                o = c(0, 0, z0 + 0.25 + k * 0.4) + d * (r - 0.006)
                f.box(V(-0.055, -0.13, 0), V(0.055, 0.13, 0.014), 0, facing(o, d))
                g.box(V(-0.035, -0.11, 0), V(0.035, 0.11, 0.02), 0, facing(o, d))
        deco(s, 'tower_b', f)
        deco(s, 'glass_d', g)
        band = Shape()
        K.hoop(band, [(r - 0.02, -0.05), (r + 0.014, -0.05), (r + 0.014, 0.05), (r - 0.02, 0.05)], c(0, 0, z1 - 0.1), seg=40)
        deco(s, 'tower_b', band)
    z = 5.2 + GAP
    zt = z + 0.42
    g = part('tower_gallery', 'tower', K.turned(Fine(), [(0.5, z), (0.62, z + 0.06), (0.9, z + 0.26), (0.98, z + 0.3), (0.98, zt)], V(cx, cy, 0), seg=44, coarse=24), bev=0.012, seg=1)
    scr(g, c(0.98, 0, z + 0.36) - X * 0.0, X, True)
    scr(g, c(0, 0.98, z + 0.36), Y, False, 0.3)
    rl = Shape()
    n = 20
    pts = [c(0.94 * math.cos(2 * math.pi * k / n), 0.94 * math.sin(2 * math.pi * k / n), zt) for k in range(n)]
    for a, b_ in zip(pts, pts[1:] + pts[:1]):
        sb(rl, a.x - 0.007, a.x + 0.007, a.y - 0.007, a.y + 0.007, zt, zt + 0.2)
        for h in (0.11, 0.2):
            K.bar(rl, a + Z * h, b_ + Z * h, 0.013, side=Z.cross(b_ - a))
    deco(g, 'tower_b', rl)
    # the cab: glass that leans out, with the controller behind it
    z0, z1 = zt + GAP, zt + 0.86
    n = 12
    gl = Fine()
    prof = [(0.7, z0), (0.85, z1), (0.77, z1), (0.62, z0)]
    K.hoop(gl.px, prof, V(cx, cy, 0), seg=n * 2)

    def frame_(q):
        K.hoop(q, [(0.7, z0), (0.728, z0 + 0.16), (0.65, z0 + 0.16), (0.62, z0)], V(cx, cy, 0), seg=n * 3)
        K.hoop(q, [(0.832, z1 - 0.1), (0.85, z1), (0.77, z1), (0.752, z1 - 0.1)], V(cx, cy, 0), seg=n * 3)
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            d = V(math.cos(a), math.sin(a), 0)
            K.bar(q, V(cx, cy, z0 + 0.1) + d * 0.68, V(cx, cy, z1 - 0.05) + d * 0.803, 0.03, 0.05, side=Z.cross(d))
    gl.look(frame_)
    p = part('tower_cab', 'frame', gl)
    q = Shape()
    K.hoop(q, [(0.7, z0 + 0.14), (0.82, z1 - 0.08), (0.812, z1 - 0.08), (0.692, z0 + 0.14)], V(cx, cy, 0), seg=n * 3)
    deco(p, 'glass', q)
    for a in (-60, 120):
        t = math.radians(a)
        anchor(p, c(0.81 * math.cos(t), 0.81 * math.sin(t), z1), Z, 0.0 if a < 0 else 0.4)
    p, d = stand('radar_desk', 'dark', cx + 0.29, cy, (0.19, 0.36), 0.32, lambda q: q.box(V(-0.17, -0.34, 0), V(0.17, 0.34, 0.27), 0.02).box(V(-0.02, -0.34, 0.24), V(0.17, 0.34, 0.32), 0.02), g, zt, at=(0.05, 0.0, 0.32))
    d('green_l', lambda q: [q.cyl(V(-0.1, k * 0.2, 0.272), 0.065, 0.012, seg=18) for k in (-1, 1)])
    d('paint', lambda q: q.cyl(V(0.08, 0.27, 0.35), 0.03, 0.06, seg=10))

    def ears(p, k):
        deco(p, 'black', K.torus(Shape(), V(0, 0, 0.66) * k, 0.092 * k, 0.012 * k, axis=Y, seg=14, ring=5, a0=0, a1=180).cyl(V(-0.09, 0, 0.63) * k, 0.03 * k, 0.03 * k, axis=X, seg=10).cyl(V(0.09, 0, 0.63) * k, 0.03 * k, 0.03 * k, axis=X, seg=10).tube([V(0.09, -0.02, 0.62) * k, V(0.05, -0.1, 0.575) * k], [0.007 * k] * 2, seg=5))
    folk('controller', 'helmet', 'navy', cx - 0.26, cy, 90, 0.58, 'hair_b', 'bun', ((-0.14, -0.15, 0.42), (0.07, -0.13, 0.6)), ears, g, zt)
    r = part('tower_roof', 'tower_b', K.turned(Fine(), [(1.0, z1 + GAP), (1.02, z1 + 0.05), (1.0, z1 + 0.13), (0.86, z1 + 0.18)], V(cx, cy, 0), seg=44, coarse=24), bev=0.0)
    zr = z1 + 0.18
    for a, mc in ((-40, 0), (150, 0.2)):
        t = math.radians(a)
        scr(r, c(0.6 * math.cos(t), 0.6 * math.sin(t), zr), Z, not mc, mc)
    p, d = stand('radar', 'steel', cx, cy, (0.18, 0.18), 0.32, lambda q: q.cyl(V(0, 0, 0.09), 0.18, 0.18, seg=22, bev=0.02).cyl(V(0, 0, 0.24), 0.06, 0.16, seg=14), r, zr, turn=25)
    d('livery_b', lambda q: K.shell(q, lambda u, v: V(u, -0.1 - 0.1 * (1 - (u / 0.55) ** 2) + 0.02, 0.62 + v), lambda u, v: V(u, -0.1 - 0.1 * (1 - (u / 0.55) ** 2) + 0.045, 0.62 + v), (-0.55, 0.55), (-0.13, 0.13), (12, 2)))
    d('dark', lambda q: q.box(V(-0.03, -0.17, 0.34), V(0.03, -0.11, 0.62), 0).box(V(-0.3, -0.13, 0.6), V(0.3, -0.1, 0.64), 0).tube([V(0, -0.13, 0.5), V(0, 0.1, 0.55), V(0, 0.16, 0.62)], [0.014] * 3, seg=6).box(V(-0.05, 0.14, 0.59), V(0.05, 0.18, 0.66), 0))
    q = Shape()
    for x, y, h in ((-0.6, 0.35, 0.75), (-0.45, 0.55, 0.5), (0.35, 0.62, 0.35)):
        q.cyl(c(x, y, zr + h / 2 - 0.02), 0.009, h, seg=6)
    deco(r, 'dark', q)
    deco(r, 'red_l', Shape().cyl(c(0.35, 0.62, zr + 0.35), 0.03, 0.05, seg=10))


# ===================================================================== on the apron =====================================================================
def vehicle_wheels(host, x, y, xs, ys, r, w, axis):
    ty, hb = Shape(), Shape()
    for a in xs:
        for b in ys:
            wheels(ty, hb, V(x + a, y + b, GZ + GAP + r), r, w, axis)
    deco(host, 'rubber', ty)
    deco(host, 'metal', hb)


def baggage_train():
    y = -3.08
    x = 0.95
    p, d = stand('baggage_tractor', 'tug', x, y, (0.42, 0.27), 0.42, lambda q: q.box(V(-0.42, -0.25, 0.1), V(-0.02, 0.25, 0.42), 0.035).box(V(-0.05, -0.25, 0.1), V(0.42, 0.25, 0.24), 0.03).box(V(0.32, -0.25, 0.2), V(0.42, 0.25, 0.42), 0.03), at=(-0.24, 0, 0.42), more=(((0.3, -0.27, 0.2), -Y, 0.3),))
    vehicle_wheels(p, x, y, (-0.27, 0.27), (-0.22, 0.22), 0.11, 0.09, Y)
    d('dark', lambda q: q.box(V(0.1, -0.18, 0.24), V(0.3, 0.18, 0.3), 0.02).tube([V(-0.03, 0, 0.36), V(0.06, 0, 0.47)], [0.012, 0.012], seg=6))
    d('black', lambda q: K.torus(q, V(0.065, 0, 0.475), 0.075, 0.012, axis=V(0.6, 0, 0.8), seg=18, ring=5))
    d('lamp', lambda q: [q.box(V(-0.428, s * 0.16 - 0.04, 0.27), V(-0.418, s * 0.16 + 0.04, 0.33), 0) for s in (-1, 1)])
    h = K.human(B, p, at_(V(x + 0.2, y, GZ + 0.3), -90, 0.8), 'vest', legs='down', lean=2, trousers='navy', hair='hair', skin='skin_b', arms=((-0.07, -0.2, 0.21), (0.07, -0.2, 0.21)))
    deco(p, 'yellow', K.place(K.torus(Shape(), V(0, 0, 0.42), 0.092, 0.013, axis=Y, seg=14, ring=5, a0=0, a1=180).cyl(V(-0.085, 0, 0.4), 0.034, 0.035, axis=X, seg=10).cyl(V(0.085, 0, 0.4), 0.034, 0.035, axis=X, seg=10), h))
    for k, (x, ms) in enumerate(((2.05, ('c_red', 'c_blue', 'leather', 'c_teal')), (3.2, ('c_green', 'c_plum', 'c_cream', 'c_red')))):
        p, d = stand('baggage_cart', 'steel', x, y, (0.46, 0.27), 0.3, lambda q: q.box(V(-0.46, -0.27, 0.2), V(0.46, 0.27, 0.27), 0.015).box(V(-0.62, -0.02, 0.17), V(-0.4, 0.02, 0.21), 0).box(V(0.42, -0.27, 0.2), V(0.46, 0.27, 0.62), 0.008).box(V(-0.08, -0.08, 0.2), V(0.08, 0.08, 0.3), 0), at=False, more=(((0.24, -0.27, 0.22), -Y, 0.35),))
        vehicle_wheels(p, x, y, (-0.3, 0.3), (-0.2, 0.2), 0.09, 0.07, Y)
        zt = GZ + GAP + 0.3
        anchor(p, V(x - 0.02, y, zt), Z)
        q, d = K.thing(B, 'luggage', ms[0], V(x - 0.02, y, zt + GAP), (0.4, 0.24), 0.4, lambda q: q.box(V(-0.4, -0.23, -0.03), V(-0.06, 0.23, 0.2), 0.03).box(V(-0.2, -0.16, 0.19), V(0.2, 0.18, 0.4), 0.03))
        d(ms[1], lambda q: q.box(V(-0.04, -0.23, -0.03), V(0.4, 0.02, 0.19), 0.03))
        d(ms[2], lambda q: q.box(V(-0.04, 0.04, -0.03), V(0.4, 0.24, 0.16), 0.03))
        d(ms[3], lambda q: q.box(V(-0.38, -0.12, 0.19), V(-0.22, 0.16, 0.36), 0.03))
        d('black', lambda q: q.box(V(-0.06, -0.19, 0.26), V(0.06, -0.16, 0.3), 0).box(V(0.12, -0.255, 0.08), V(0.24, -0.23, 0.11), 0).box(V(-0.29, -0.255, 0.1), V(-0.17, -0.23, 0.13), 0))
        d('paint', lambda q: q.box(V(0.05, -0.17, 0.3), V(0.15, -0.158, 0.36), 0))


def belt_loader():
    x = 2.7
    f = bx(x - 0.25, x + 0.25, -2.45, -1.15, GZ + 0.15, GZ + 0.36)
    f.px.box(V(x - 0.24, -2.4, GZ + GAP), V(x + 0.24, -1.2, GZ + 0.2), 0)
    p = part('belt_loader', 'tug', f, bev=0.02)
    vehicle_wheels(p, x, 0, (-0.2, 0.2), (-2.2, -1.4), 0.12, 0.09, X)
    anchor(apron_at(x, -1.8), V(x, -1.8, GZ), Z)
    scr(p, V(x + 0.25, -1.35, GZ + 0.255), X, True)
    zt = GZ + 0.36
    anchor(p, V(x, -2.37, zt), Z)
    b = Fine()
    prof = [(-2.55, zt + GAP), (-1.75, zt + GAP), (-1.02, 2.5), (-1.02, 2.66), (-1.75, zt + 0.32), (-2.55, zt + 0.18)]
    b.prism([V(x - 0.2, y, z) for y, z in prof], X * 0.4)
    c = part('loader_belt', 'yellow', b, bev=0.01)
    bt, rl = Shape(), Shape()
    for (y0, z0), (y1, z1) in (((-2.55, zt + 0.18), (-1.75, zt + 0.32)), ((-1.75, zt + 0.32), (-1.02, 2.66))):
        K.bar(bt, V(x, y0, z0 + 0.004), V(x, y1, z1 + 0.004), 0.32, 0.02, side=X)
    deco(c, 'belt', bt)
    for y, z in ((-2.55, zt + 0.1), (-1.02, 2.58)):
        rl.cyl(V(x, y, z), 0.07, 0.38, axis=X, seg=14)
    deco(c, 'steel', rl)
    scr(c, V(x + 0.2, -1.98, zt + 0.15), X, True)
    s = Shape()
    d = V(0, 0.73, 0.32).normalized()
    fr = K.frame(V(x, -1.42, 2.51), X, d, X.cross(d))
    s.box(V(-0.13, -0.18, 0), V(0.13, 0.18, 0.2), 0.025, fr)
    deco(c, 'c_teal', s)

    def ears(p, k):
        deco(p, 'yellow', Shape().cyl(V(-0.09, 0, 0.63) * k, 0.036 * k, 0.04 * k, axis=X, seg=10).cyl(V(0.09, 0, 0.63) * k, 0.036 * k, 0.04 * k, axis=X, seg=10))
        s = Shape()
        bag(s, 0.26 * k, 0.16 * k, 0.24 * k, (0, -0.22 * k, 0.32 * k))
        deco(p, 'c_red', s)
        t = Shape()
        K.hoop(t, [(0.115 * k, -0.018), (0.128 * k, -0.018), (0.128 * k, 0.018), (0.115 * k, 0.018)], V(0, 0, 0.33) * k, seg=16)
        deco(p, 'lamp', t)
    folk('loader', 'vest', 'navy', 3.32, -2.12, -75, 0.62, 'hair', 'short', ((-0.13, -0.2, 0.42), (0.13, -0.2, 0.42)), ears)


def fuel_truck():
    x, y = -0.9, 2.45
    # it points to the left, with the cab at that end
    p, d = stand('fuel_truck', 'truck', x, y, (0.95, 0.32), 0.3, lambda q: q.box(V(-0.95, -0.3, 0.12), V(0.95, 0.3, 0.3), 0.02), at=(0.62, 0.32, 0.2), n=Y, more=(((-0.22, 0.32, 0.2), Y, 0.3),))
    vehicle_wheels(p, x, y, (-0.65, 0.35, 0.68), (-0.27, 0.27), 0.15, 0.1, Y)
    zt = GZ + GAP + 0.3
    c, d = K.thing(B, 'fuel_truck_cab', 'truck', V(x - 0.64, y, zt + GAP), (0.3, 0.32), 0.5, lambda q: q.box(V(-0.3, -0.31, 0), V(0.3, 0.31, 0.5), 0.05), p, gap=GAP)
    d('glass_d', lambda q: q.box(V(-0.308, -0.26, 0.2), V(-0.28, 0.26, 0.43), 0).box(V(-0.2, -0.318, 0.2), V(0.14, 0.318, 0.43), 0))
    d('lamp', lambda q: [q.box(V(-0.31, s * 0.22 - 0.05, 0.04), V(-0.295, s * 0.22 + 0.05, 0.1), 0) for s in (-1, 1)])
    d('red_l', lambda q: q.cyl(V(0.18, 0.0, 0.53), 0.035, 0.06, seg=12))
    t, d = K.thing(B, 'fuel_tank', 'tank', V(x + 0.32, y, zt + GAP), (0.6, 0.3), 0.62, lambda q: K.turned(q, [(0.2, -0.61), (0.28, -0.56), (0.3, -0.45), (0.3, 0.45), (0.28, 0.56), (0.2, 0.61)], V(0, 0, 0.32), axis=X, seg=32).box(V(-0.5, -0.16, 0), V(0.5, 0.16, 0.14), 0.01), p, gap=GAP)
    d('livery_b', lambda q: [K.hoop(q, [(0.295, -0.03), (0.306, -0.03), (0.306, 0.03), (0.295, 0.03)], V(k, 0, 0.32), axis=X, seg=32) for k in (-0.4, 0.4)])
    d('steel', lambda q: q.cyl(V(0.28, 0, 0.62), 0.09, 0.05, seg=16).cyl(V(-0.28, 0, 0.62), 0.09, 0.05, seg=16))
    for s in (-1, 1):
        text(t, 'red', 'KEROSINE', V(x + 0.32, y + s * 0.3, zt + 0.34), Y * s, 0.12, 0.008)
    q = Shape().tube(*K.flowing([V(x + 0.9, y - 0.05, zt + 0.02), V(x + 1.15, y - 0.12, GZ + 0.05), V(x + 1.5, y - 0.1, GZ + 0.035), V(x + 1.85, y - 0.05, GZ + 0.05), V(x + 2.05, y - 0.06, GZ + 0.5), V(x + 2.1, y - 0.1, 2.62)], 0.028, 5), seg=8)
    deco(p, 'black', q)


def catering():
    x, y = 2.62, 2.2
    p, d = stand('catering_truck', 'van', x, y, (0.33, 1.0), 0.3, lambda q: q.box(V(-0.3, -1.0, 0.12), V(0.3, 1.0, 0.3), 0.02), at=(0.33, 0.3, 0.2), n=X, more=(((0.33, -0.9, 0.2), X, 0.35),))
    vehicle_wheels(p, x, y, (-0.27, 0.27), (-0.65, 0.65), 0.15, 0.1, X)
    zt = GZ + GAP + 0.3
    c, d = K.thing(B, 'catering_cab', 'van', V(x, y + 0.72, zt + GAP), (0.32, 0.27), 0.52, lambda q: q.box(V(-0.31, -0.27, 0), V(0.31, 0.27, 0.52), 0.05), p, gap=GAP)
    d('glass_d', lambda q: q.box(V(-0.26, 0.25, 0.2), V(0.26, 0.278, 0.44), 0).box(V(-0.318, -0.12, 0.2), V(0.318, 0.18, 0.44), 0))
    d('lamp', lambda q: [q.box(V(s * 0.22 - 0.05, 0.265, 0.04), V(s * 0.22 + 0.05, 0.28, 0.1), 0) for s in (-1, 1)])
    zb = FL - 0.02
    ly = y - 0.55

    def lift(q):
        q.box(V(-0.28, -0.5, 0), V(0.28, 0.5, 0.05), 0).box(V(-0.28, -0.5, zb - zt - 0.07), V(0.28, 0.5, zb - zt - 2 * GAP), 0)
        for s in (-1, 1):
            for a, b in (((-0.42, 0.04), (0.42, zb - zt - 0.06)), ((0.42, 0.04), (-0.42, zb - zt - 0.06))):
                K.bar(q, V(s * 0.24, a[0], a[1]), V(s * 0.24, b[0], b[1]), 0.03, 0.07, side=X)
    s, d = K.thing(B, 'scissor_lift', 'steel', V(x, ly, zt + GAP), (0.28, 0.5), zb - zt - 2 * GAP, lift, p, gap=GAP, at=(0.28, 0, 0.46), n=X)
    b, d = K.thing(B, 'catering_box', 'tank', V(x, ly, zb), (0.33, 0.62), 0.74, lambda q: q.box(V(-0.33, -0.62, 0), V(0.33, 0.62, 0.74), 0.03), s, gap=GAP, more=(((0.33, 0.3, 0.2), X, 0.3),))
    d('van', lambda q: q.box(V(-0.334, -0.6, 0.1), V(0.334, 0.6, 0.16), 0))
    d('steel', lambda q: q.box(V(-0.24, -0.71, 0.0), V(0.24, -0.6, 0.03), 0))
    for n in (X, -X):
        text(b, 'van', 'BROODJES', V(x + n.x * 0.332, ly, zb + 0.46), n, 0.15, 0.008)


def around():
    # the tug under the nose
    p, d = stand('pushback_tug', 'tug', -2.18, 0, (0.38, 0.36), 0.4, lambda q: q.box(V(-0.38, -0.36, 0.09), V(0.38, 0.36, 0.3), 0.04).box(V(-0.36, -0.34, 0.25), V(-0.05, 0.34, 0.4), 0.04), at=(-0.05, -0.36, 0.22), n=-Y)
    vehicle_wheels(p, -2.18, 0, (-0.22, 0.22), (-0.33, 0.33), 0.12, 0.09, Y)
    d('black', lambda q: q.box(V(0.05, -0.16, 0.28), V(0.25, 0.16, 0.36), 0.02))
    d('steel', lambda q: q.box(V(0.36, -0.03, 0.12), V(0.62, 0.03, 0.17), 0.006))
    q = Shape()
    K.stripes(q, facing(V(-2.18, -0.361, GZ + 0.12), -Y), 0.7, 0.05, 0.1)
    decal(deco(p, 'black', q))

    # the marshaller, who has parked it very neatly
    def bats(p, k):
        deco(p, 'red_l', Shape().tube([V(-0.24, -0.06, 0.74) * k, V(-0.3, -0.08, 0.98) * k], [0.02 * k, 0.028 * k], seg=8).tube([V(0.24, -0.06, 0.74) * k, V(0.3, -0.08, 0.98) * k], [0.02 * k, 0.028 * k], seg=8))
        deco(p, 'yellow', Shape().cyl(V(-0.09, 0, 0.63) * k, 0.036 * k, 0.04 * k, axis=X, seg=10).cyl(V(0.09, 0, 0.63) * k, 0.036 * k, 0.04 * k, axis=X, seg=10))
        t = Shape()
        K.hoop(t, [(0.115 * k, -0.018), (0.128 * k, -0.018), (0.128 * k, 0.018), (0.115 * k, 0.018)], V(0, 0, 0.33) * k, seg=16)
        deco(p, 'lamp', t)
    folk('marshaller', 'vest', 'navy', -1.65, -3.05, 20, 0.7, 'hair', 'short', ((-0.23, -0.05, 0.7), (0.23, -0.05, 0.7)), bats)
    # the windsock
    x, y = 4.3, 3.2
    p, d = stand('windsock', 'concrete_b', x, y, (0.19, 0.19), 0.56, lambda q: q.box(V(-0.19, -0.19, 0), V(0.19, 0.19, 0.56), 0.03), at=(0.19, 0, 0.4), n=X)
    d('metal', lambda q: q.cyl(V(0, 0, 1.2), 0.025, 1.75, seg=10))
    s1, s2 = Shape(), Shape()
    for k in range(5):
        a, b = 0.05 + k * 0.17, 0.05 + (k + 1) * 0.17
        ra, rb = 0.13 - k * 0.013, 0.13 - (k + 1) * 0.013
        dr = V(0.86, -0.42, -0.1 - 0.05 * k).normalized()
        c = V(x, y, GZ + 2.0) + V(0.86, -0.42, -0.14).normalized() * (a + b) / 2 - Z * 0.012 * k * k
        (s1 if k % 2 == 0 else s2).cyl(c, ra, 0.172, axis=dr, r2=rb, seg=18)
    deco(p, 'red', s1)
    deco(p, 'paint', s2)
    # chocks and cones, and gulls that came over from the harbour
    for x, y in ((-0.35, -3.3), (3.35, 0.95), (3.3, -1.0), (2.45, 3.45), (0.75, -2.35)):
        h = apron_at(x, y)
        c = Shape().box(V(x - 0.07, y - 0.07, GZ), V(x + 0.07, y + 0.07, GZ + 0.02), 0).cyl(V(x, y, GZ + 0.11), 0.05, 0.19, r2=0.012, seg=14)
        deco(h, 'vest', c)
        deco(h, 'paint', Shape().cyl(V(x, y, GZ + 0.12), 0.0375, 0.045, r2=0.029, seg=14))
    by = {o.name: o for o in bpy.context.scene.objects if o.parent is None}
    for host, c, t in (('terminal_roof2', V(-2.85, 0.35, Z2 + 0.2), 50), ('tower_roof', V(-4.3, 2.1, 6.67), -60), ('bridge_roof', V(-2.45, -2.3, 3.86), 160)):
        g = at_(c, t)
        w, s, b = Shape(), Shape(), Shape()
        K.blend(w, [(V(0, 0, 0.1), (0.05, 0.05, 0.05)), (V(0, 0.05, 0.09), (0.042, 0.042, 0.042)), (V(0, -0.06, 0.16), (0.035, 0.035, 0.035))], 0.025)
        for k in (-1, 1):
            s.blob(V(k * 0.042, 0.04, 0.11), (0.018, 0.068, 0.028), seg=8, rings=5)
            b.tube([V(k * 0.02, 0, 0), V(k * 0.02, 0, 0.07)], [0.006, 0.006], seg=5)
        b.tube([V(0, -0.09, 0.158), V(0, -0.135, 0.15)], [0.012, 0.004], seg=6)
        for m, sh in (('paint', w), ('steel', s), ('beak', b)):
            deco(by[host], m, K.place(sh, g))


foundation()
soils()
dens()
basement()
apron()
cabin()
passengers()
nose()
wings()
nose_gear()
tail()
terminal()
jet_bridge()
tower()
baggage_train()
belt_loader()
fuel_truck()
catering()
around()


def fewer_shades():
    """Give the small things on one part one shade out of each family of near-equal ones, so that join() makes one mesh of them:
    the host's own where it has one, else the first of the family that is there."""
    for host in [o for o in bpy.context.scene.objects if o.parent is None and o.type == 'MESH']:
        own = host.data.materials[0].name
        things = [o for o in host.children if o.type == 'MESH' and not o.name.endswith('_proxy') and len(o.data.materials) == 1]
        for family in (('black', 'dark', 'rubber', 'belt'), ('metal', 'steel'), ('paint', 'helmet'), ('wood', 'leather'), ('red', 'c_red'), ('rock', 'rock_b'), ('concrete', 'concrete_b')):
            mine = [o for o in things if o.data.materials[0].name in family]
            names = {o.data.materials[0].name for o in mine} | ({own} & set(family))
            if len(names) > 1:
                to = bpy.data.materials[own if own in family else next(f for f in family if f in names)]
                for o in mine:
                    if o.data.users > 1:
                        o.data = o.data.copy()
                    o.data.materials[0] = to


fewer_shades()
B.join()
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.09, base=0.95, grain={'concrete': ((1.4, 1.4, 1.4), 0.12), 'asphalt': ((2, 2, 2), 0.08), 'wood': ((9, 9, 1.5), 0.12)})
B.save(ROOT, 'airport')
