"""The wind turbine for Unscrew's realism mode. It takes the place of the 3D view's wind turbine (genWindTurbine): number W07 of a wind farm
in the North Sea, with the sea round its foot cut open like an aquarium.

Nothing is static: the water, the sand and the rock come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/windturbine.blend and exports games/unscrew/real/windturbine.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/windturbine.py   (docs/UNSCREW-BLENDER.md)

What's inside: the drive train in the nacelle (main bearing, gearbox, generator) with an engineer beside it; three floors in the tower, with
the switchgear, the service lift and a hammock; a mermaid in the yellow foundation. Beside it a crew boat, and Don Quixote, who has
found himself a bigger windmill. On the sea bed a wreck, a treasure, and a diver who takes an octopus's picture.

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * the rotor points to the front (the blades' back shells to the back, beside the tower), the nacelle's skin to its own side;
  * what's inside points up, and is held down by the floor above it: roof > drive train > bedplate > yaw ring > three floors > platform;
  * the shells of tower and foundation point outwards; what stands on the platform or floats on the water points up only;
  * to the screws the water is a lid with a rim: what's on the sea bed waits until the water is gone.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, frame, sb, bx, decal, place, at_, facing, soft  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1605)
PI = math.pi
D2R = PI / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'tower': ('#f3f5f5', 0.45, 0.05), 'tower_b': ('#dfe4e6', 0.5, 0.05), 'blade': ('#f7f8f7', 0.35, 0.02), 'tip': ('#e0402f', 0.4), 'accent': ('#1f8a9c', 0.45), 'nacelle': ('#eef1f2', 0.4, 0.05), 'spar': ('#a9c9a4', 0.6), 'foam_core': ('#e9d9a6', 0.85),
    'tp': ('#f6b91c', 0.45, 0.05), 'tp_b': ('#d99a12', 0.5, 0.05), 'deck': ('#8d979e', 0.7, 0.2), 'deck_b': ('#6c767d', 0.75, 0.2), 'rail': ('#f8c83a', 0.45, 0.05), 'hoist': ('#ef6a2c', 0.5),
    'steel': ('#b4bcc2', 0.35, 0.6), 'iron': ('#525a63', 0.5, 0.45), 'cast': ('#4d7d92', 0.5, 0.2), 'cast_b': ('#3c6477', 0.55, 0.2), 'copper': ('#d08048', 0.35, 0.6), 'cabinet': ('#dfe3df', 0.5, 0.1), 'black': ('#23262b', 0.55), 'rubber': ('#34373c', 0.85),
    'led': ('#5cf08a', 0.4, 0, 1.1), 'screen': ('#7fdcff', 0.4, 0, 0.8), 'beacon': ('#ff4030', 0.35, 0, 1.0), 'lamp': ('#fff0bf', 0.4, 0, 1.0), 'glass': ('#bfe3ea', 0.06, 0.1, 0, 0.28),
    'boat': ('#ef5b2b', 0.4, 0.05), 'boat_b': ('#fbfaf5', 0.45), 'keel': ('#8c2f2a', 0.6), 'gunwale': ('#2c4a68', 0.6), 'flag': ('#c8352f', 0.8), 'flag_b': ('#2c4f9a', 0.8), 'crate': ('#c99a5f', 0.85), 'crate_b': ('#a2763f', 0.85), 'case': ('#3f7fc0', 0.5),
    'water': ('#2388a3', 0.06, 0, 0, 0.56), 'foam': ('#eef9f8', 0.6), 'sand': ('#e2cd9c', 0.95), 'sand_b': ('#cdb380', 0.95), 'sand_c': ('#b99d6d', 0.95), 'rock': ('#767f86', 0.95), 'rock_b': ('#949ca0', 0.95), 'rock_c': ('#5d666d', 0.95),
    'weed': ('#4f9a5a', 0.9), 'weed_b': ('#9a9a3c', 0.9), 'coral': ('#f07a6a', 0.85), 'coral_b': ('#f3b1c4', 0.85), 'shell': ('#f3e4d2', 0.7), 'wreck': ('#7a5a42', 0.95), 'wreck_b': ('#5e4433', 0.95), 'gold': ('#f4c33c', 0.28, 0.65), 'octopus': ('#c65a9a', 0.6), 'octopus_b': ('#f0a4c8', 0.6), 'fish': ('#f5963a', 0.5), 'fish_b': ('#c9d6de', 0.35, 0.3), 'crab': ('#e5552f', 0.55),
    'skin': ('#eab891', 0.7), 'skin_b': ('#a06d4c', 0.7), 'hair': ('#6a4329', 0.9), 'hair_b': ('#d9582f', 0.9), 'grey': ('#e4e1da', 0.95), 'suit': ('#f2742b', 0.8), 'suit_b': ('#2f6fb0', 0.8), 'suit_c': ('#e9c52f', 0.8), 'navy': ('#2f3f5c', 0.9), 'helmet': ('#fdfdfb', 0.35), 'helmet_b': ('#f4c52a', 0.35), 'tail': ('#3fae98', 0.4, 0.2), 'armour': ('#a6aeb6', 0.3, 0.6), 'red': ('#cf3b34', 0.8), 'wood': ('#b98853', 0.8), 'wood_b': ('#8c6238', 0.85), 'cloth': ('#6fb0c8', 0.95),
    'seal': ('#6f7f8b', 0.45), 'seal_b': ('#a9b6be', 0.5), 'porpoise': ('#41576a', 0.3), 'white': ('#fdfcf8', 0.6), 'gull': ('#c2ccd4', 0.7), 'beak': ('#f0a22e', 0.5), 'dog': ('#c98a4a', 0.9),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    k.setdefault('gap', 0.007)
    return K.thing(B, *a, **k)


def folk(*a, **k):
    return K.folk(B, *a, **k)


# ===================================================================== the plan =====================================================================
# -y is the front: the rotor faces the camera. The crew boat lies against the landing on the right (+x).
GX0, GX1, GY0, GY1 = -2.9, 2.85, -3.0, 2.4
TX, TY = -0.95, 0.3                             # the middle of the tower
R0, R1, S0, S1 = 0.2, 0.46, 0.467, 0.8          # rock, sand
WT, WL = 1.85, 1.42                             # the water's surface, and how far down its lid reaches for the screws
F0, F1 = 1.616, 1.78                            # the foundation's floor
P0, P1 = 2.72, 2.93                             # the platform
T0, T1, T2, T3 = 2.937, 3.92, 4.8, 5.62         # the tower's floors
Y1 = 5.75                                       # top of the yaw ring
PR = 1.2                                        # radius of the platform
HC = V(TX, TY - 1.42, 6.24)                     # the middle of the rotor
NF, NB = TY - 1.0, TY + 1.45                    # front and back of the nacelle
G = 0.004


def P(a, r, z):
    """A point round the tower: angle in degrees (-90 is the front, 0 the side of the boat)."""
    return V(TX + r * math.cos(a * D2R), TY + r * math.sin(a * D2R), z)


def out(a):
    return V(math.cos(a * D2R), math.sin(a * D2R), 0)


def TR(z):
    """The tower's radius."""
    return 0.56 - 0.13 * (z - T0) / (T3 - T0)


def loft(sh, rings, smooth=True):
    """A closed body through rings of points."""
    bm = sh.bm
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])).smooth = smooth
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    return sh


def curved(name, m, rad, a0, a1, z0, z1, t, n=(18, 5), z_look=None, bev=0.012, coarse=8):
    """A shell round the tower between two angles. rad(z) is its outside, t its thickness."""
    f = Fine()
    zl = z_look if z_look is not None else z0
    f.look(lambda q: K.shell(q, lambda a, z: P(a, rad(z), z), lambda a, z: P(a, rad(z) - t, z), (a0, a1), (zl, z1), n))
    K.shell(f.px, lambda a, z: P(a, rad(z), z), lambda a, z: P(a, rad(z) - t, z), (a0, a1), (z0, z1), (coarse, 1))
    return part(name, m, f, bev=bev, seg=1)


def round_at(rad, lift=0.0):
    """The outside of the tower as a surface: surf(angle, z) -> (point, normal)."""
    return lambda a, z: (P(a, rad(z) + lift, z), out(a))


def wrap(host, m, s, a, z, h, rad, spacing=1.05, fat=0.004, depth=0.008):
    """Lettering round the tower."""
    q = K.letters(Shape(), s, Matrix.Identity(4), h, depth, fat, spacing)
    K.bend(q, lambda p: P(a + p.x / rad(z) / D2R, rad(z + p.y) + 0.001 + p.z, z + p.y))
    return decal(deco(host, m, q))


# ===================================================================== the sea bed =====================================================================
XS, YS = 0.35, -0.75
SAND = {}


def sand_at(x, y):
    return SAND[int(x > XS), int(y > YS)]


def ripple(x, y):
    """The sand's ripples, flat towards the edges."""
    e = min(x - GX0, GX1 - x, y - GY0, GY1 - y)
    return S1 + 0.022 * math.sin(x * 9 + 2.2 * math.sin(y * 2.1)) * soft(e / 0.25)


def seabed():
    rock = {}
    for i, (x0, x1) in enumerate(((GX0, XS - G), (XS + G, GX1))):
        for j, (y0, y1) in enumerate(((GY0, YS - G), (YS + G, GY1))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            r = part('bedrock', 'rock', bx(x0, x1, y0, y1, R0, R1, 0.5), bev=0.03)
            rock[i, j] = r
            for a, b, mc in ((xm + 0.75, ym + 0.65, 0), (xm - 0.75, ym - 0.6, 0), (xm + 0.7, ym - 0.7, 0.5)):
                scr(r, V(a, b, R0), -Z, not mc, mc)
            scr(r, V(xm, y0 if j == 0 else y1, 0.34), Y * sy, min_cx=0.3)
            anchor(r, V(xm + sx * 0.4, ym, R1), Z)
            f = Fine()
            f.px.box(V(x0, y0, S0), V(x1, y1, S1), 0)
            f.look(lambda q: K.shell(q, lambda u, v: V(u, v, ripple(u, v)), lambda u, v: V(u, v, S0), (x0, x1), (y0, y1), (26, 20)))  # noqa: B023
            s = part('sand', 'sand', f, bev=0.01, seg=1)
            SAND[i, j] = s
            yo = y0 if j == 0 else y1
            xo = x0 if i == 0 else x1
            for o, ex, ln, n in ((V(x0, yo, 0), X, x1 - x0, Y * sy), (V(xo, y0, 0), Y, y1 - y0, X * sx)):
                decal(deco(s, 'sand_b', K.strata(Shape(), o, ex, ln, n, S0 + 0.06, S0 + 0.12, 0.02)))
                decal(deco(s, 'sand_c', K.strata(Shape(), o, ex, ln, n, S0 + 0.19, S0 + 0.215, 0.018)))
                q = Shape()
                for _ in range(round(ln * 3)):
                    u, r_ = RND.uniform(0.1, ln - 0.1), RND.uniform(0.02, 0.045)
                    d = (0.3, 1.0) if abs(ex.y) > 0.5 else (1.0, 0.3)
                    q.blob(o + ex * u + Z * RND.uniform(S0 + 0.05, S1 - 0.06), (r_ * d[0], r_ * d[1], r_ * 0.7), seg=7, rings=5)
                deco(s, 'shell', q)
            scr(s, V(xm + sx * 0.45, yo, 0.64), Y * sy, True)
            scr(s, V(xm - sx * 0.7, yo, 0.64), Y * sy, min_cx=0.25)
            scr(s, V(xo, ym + sy * 0.3, 0.64), X * sx, min_cx=0.1)
            # weed and pebbles
            w1, w2, pb = Shape(), Shape(), Shape()
            for _ in range(13):
                p = V(RND.uniform(x0 + 0.12, x1 - 0.12), RND.uniform(y0 + 0.1, y1 - 0.1), S1 - 0.02)
                if (p - V(TX, TY, p.z)).length < 1.1:
                    continue
                for _ in range(4):
                    a, h = RND.uniform(0, 6.28), RND.uniform(0.16, 0.42)
                    d = V(math.cos(a), math.sin(a), 0)
                    RND.choice((w1, w2)).tube([p + d * 0.03, p + d * 0.06 + Z * h * 0.4, p + d * 0.02 + Z * h * 0.75, p + d * 0.07 + Z * h], [0.014, 0.02, 0.016, 0.004], seg=4)
            for _ in range(12):
                r_ = RND.uniform(0.02, 0.055)
                pb.blob(V(RND.uniform(x0 + 0.1, x1 - 0.1), RND.uniform(y0 + 0.1, y1 - 0.1), S1), (r_, r_ * 0.85, r_ * 0.6), seg=7, rings=5)
            decal(deco(s, 'weed', w1))
            decal(deco(s, 'weed_b', w2))
            deco(s, 'rock_b', pb)
    # rocks tipped round the pile, so that the current doesn't dig it out
    for k, (a0, a1) in enumerate(((-178, -2), (2, 178))):
        f = Fine()
        K.shell(f.px, lambda a, r: P(a, r, S1 + 0.18), lambda a, r: P(a, r, S1 + 0.007), (a0, a1), (0.55, 1.0), (8, 1))
        q1 = Shape()

        def heap(q):
            for i in range(26):
                a, r = a0 + 8 + (a1 - a0 - 16) * ((i * 0.618) % 1), 0.62 + 0.36 * ((i * 0.37) % 1)  # noqa: B023
                s = RND.uniform(0.09, 0.15)
                j = [RND.uniform(0.72, 1.12) for _ in range(9)]
                (q, q1, q)[i % 3].blob(P(a, r, S1 + 0.07 + 0.05 * (1 - (r - 0.6) / 0.4)), (s, s * RND.uniform(0.8, 1.1), s * 0.72), seg=7, rings=5, shape=lambda v: v * j[int((v.x + v.y * 2 + v.z * 3 + 6) * 1.4) % 9])  # noqa: B023
        f.look(heap)
        p = part('scour_rocks', 'rock_c', f)
        deco(p, 'rock_b', q1)
        for a, mc in ((a0 + 50, 0), (a1 - 50, 0.3)):
            scr(p, P(a, 0.78, S1 + 0.18), Z, not mc, mc)
        c = (a0 + a1) / 2
        q = P(c, 0.78, S1)
        anchor(sand_at(q.x, q.y), q, Z)
    return rock


def pile():
    """The steel tube in the sea bed, with mussels on it."""
    f = Fine()
    f.px.cyl(V(TX, TY, (S1 + 0.007 + F0 - 0.007) / 2), 0.5, F0 - S1 - 0.014, seg=20)
    f.look(lambda q: K.turned(q, [(0.5, S1 - 0.05), (0.5, 1.0), (0.5, 1.2), (0.5, 1.4), (0.5, F0 - 0.007)], V(TX, TY, 0), seg=40))
    p = part('monopile', 'iron', f)
    q, m = Shape(), Shape()
    for z in (1.02, 1.32):
        K.torus(q, V(TX, TY, z), 0.502, 0.012, seg=40, ring=5)
    for _ in range(70):
        a, z = RND.uniform(0, 360), S1 + 0.1 + 0.62 * RND.random() ** 1.6
        if abs((a + 80) % 360) < 18 or abs((a - 160) % 360) < 18:
            continue
        r = RND.uniform(0.018, 0.034)
        m.blob(P(a, 0.505, z), (r, r, r * 1.5), seg=6, rings=4)
    deco(p, 'steel', q)
    deco(p, 'black', m)
    scr(p, P(-80, 0.5, 1.17), out(-80), True)
    scr(p, P(160, 0.5, 1.17), out(160), min_cx=0.3)
    anchor(p, V(TX, TY, F0 - 0.007), Z)
    anchor(sand_at(TX, TY), V(TX, TY, S1), Z)
    # the power cable to the shore
    c = V(0.25, 1.75, S1 + 0.007)

    def mat(q):
        for i in range(4):
            for j in range(3):
                q.box(V(-0.24 + i * 0.12 + 0.006, -0.18 + j * 0.12 + 0.006, 0), V(-0.12 + i * 0.12 - 0.006, -0.06 + j * 0.12 - 0.006, 0.17), 0.02)
    p, d = thing('sea_cable', 'rock_b', c, (0.24, 0.18), 0.17, mat, sand_at(c.x, c.y))
    q = Shape()
    q.tube([P(62, 0.5, 1.3), P(60, 0.62, 1.12), P(58, 0.8, S1 + 0.24), P(56, 1.02, S1 + 0.06), V(-0.1, 1.65, S1 + 0.05), c + V(0, 0, 0.05), V(0.9, 1.7, S1 + 0.04), V(1.7, 1.95, S1 + 0.04), V(2.3, 1.75, S1 + 0.04), V(GX1 - 0.01, 1.8, S1 + 0.04)], [0.045] * 10, seg=8)
    deco(p, 'suit_c', q)


# ===================================================================== the water =====================================================================
WATER = []


def wave(x, y):
    e = min(x - GX0, GX1 - x, y - GY0, GY1 - y)
    return WT + (0.02 * math.sin(x * 4.2 + y * 1.9) + 0.016 * math.sin(y * 5.3 - x * 1.4)) * (0.45 + 0.55 * soft(e / 0.3))


def sea():
    for i, (x0, x1) in enumerate(((GX0 + 0.012, TX - G), (TX + G, GX1 - 0.012))):
        y0, y1 = GY0 + 0.012, GY1 - 0.012
        f = Fine()
        h = 0.68
        for a, b, c, d in ((x0, x1, y0, TY - h), (x0, x1, TY + h, y1), (x0, TX - h, TY - h - 0.01, TY + h + 0.01) if i == 0 else (TX + h, x1, TY - h - 0.01, TY + h + 0.01)):
            f.px.box(V(a, c, WL), V(b, d, WT), 0)     # it leaves room for the foundation
        lo = S1 + 0.008
        for a, b, c, d in ((x0, x1, y0, y0 + 0.05), (x0, x1, y1 - 0.05, y1), (x0, x0 + 0.05, y0 + 0.049, y1 - 0.049) if i == 0 else (x1 - 0.05, x1, y0 + 0.049, y1 - 0.049)):
            f.px.box(V(a, c, lo), V(b, d, WL + 0.02), 0)

        def look(q):
            nx, ny = round((x1 - x0) / 0.15), round((y1 - y0) / 0.15)  # noqa: B023
            at = lambda a, b: (x0 + (x1 - x0) * a / nx, y0 + (y1 - y0) * b / ny)  # noqa: B023, E731
            top = [[q.bm.verts.new(V(*at(a, b), wave(*at(a, b)))) for b in range(ny + 1)] for a in range(nx + 1)]
            for a in range(nx):
                for b in range(ny):
                    q.bm.faces.new((top[a][b], top[a + 1][b], top[a + 1][b + 1], top[a][b + 1])).smooth = True
            for row in ([top[a][0] for a in range(nx + 1)], [top[a][ny] for a in range(nx + 1)], top[0] if i == 0 else top[nx]):  # noqa: B023
                up = [q.bm.verts.new(v.co) for v in row]
                dn = [q.bm.verts.new(V(v.co.x, v.co.y, S1 - 0.01)) for v in row]
                for a in range(len(row) - 1):
                    q.bm.faces.new((up[a], up[a + 1], dn[a + 1], dn[a]))
        f.look(look)
        w = part('sea', 'water', f)
        WATER.append(w)
        s = (-1, 1)[i]
        xo = x0 if i == 0 else x1
        scr(w, V(xo, -1.0, 1.66), X * s, True)
        scr(w, V(xo, 1.0, 1.66), X * s, min_cx=0.2)
        for x, mc in ((((x0 + x1) / 2, 0),) if i == 0 else ((0.1, 0), (1.8, 0))):
            scr(w, V(x, y0, 1.64), -Y, True)
            scr(w, V(x + 0.1, y1, 1.64), Y, min_cx=0.1 + 0.2 * (x > 1))
        # foam on the waves, and round whatever stands in the water
        fo = Shape()
        srf = lambda u, v: (V(u, v, wave(u, v)), Z)  # noqa: E731
        for _ in range(26 if i else 16):
            u, v = RND.uniform(x0 + 0.1, x1 - 0.4), RND.uniform(y0 + 0.1, y1 - 0.2)
            a = RND.uniform(0.14, 0.34)
            K.skin(fo, lambda p, q_: srf(p, q_ + 0.05 * math.sin((p - u) / a * PI)), (u, u + a), (v, v + RND.uniform(0.015, 0.035)), (5, 1), 0.006)  # noqa: B023
        a0, a1 = (92, 268) if i == 0 else (-88, 88)
        K.skin(fo, lambda a, r: (V(*P(a, r + 0.035 * math.sin(a * 0.21) + 0.02 * math.sin(a * 0.53), 0).xy, 0) + Z * wave(*P(a, r, 0).xy), Z), (a0, a1), (0.58, 0.72), (30, 1), 0.007)
        decal(deco(w, 'foam', fo))
    # fish in the water
    for i, m, spots in ((1, 'fish', ((0.5, -2.75, 1.45, 0), (0.75, -2.62, 1.52, 0.1), (0.95, -2.8, 1.42, -0.1), (0.62, -2.55, 1.6, 0), (1.15, -2.66, 1.55, 0.1), (0.3, -2.62, 1.58, 0.2), (2.65, 0.9, 1.5, 1.5), (2.7, 1.2, 1.4, 1.6), (2.62, 0.55, 1.38, 1.5))),
                        (0, 'fish_b', ((-2.7, -0.4, 1.4, 1.5), (-2.72, -0.1, 1.5, 1.6), (-2.66, 0.2, 1.42, 1.5), (-2.74, 0.42, 1.55, 1.5), (-2.62, -0.7, 1.52, 1.4), (-2.0, 2.2, 1.4, 0.1), (-1.7, 2.25, 1.5, 0), (-1.45, 2.2, 1.38, 0)))):
        fs, ey = Shape(), Shape()
        for x, y, z, a in spots:
            g = Matrix.Translation(V(x, y, z)) @ Matrix.Rotation(a, 4, 'Z')
            fs.blob(V(0, 0, 0), (1, 1, 1), seg=9, rings=6, shape=lambda v: g @ V(v.x * 0.11, v.y * 0.03, v.z * 0.05))  # noqa: B023
            fs.prism([g @ V(*q) for q in ((-0.09, -0.004, 0), (-0.165, -0.004, 0.06), (-0.14, -0.004, 0), (-0.165, -0.004, -0.05))], g.to_3x3() @ Y * 0.008)
            ey.blob(g @ V(0.075, 0, 0.012), (0.01, 0.034, 0.01), seg=6, rings=4)
        deco(WATER[i], m, fs)
        deco(WATER[i], 'black', ey)


def water_at(x):
    return WATER[int(x > TX)]


# ===================================================================== on the sea bed =====================================================================
def wreck():
    """An old sailing ship, broken in two."""
    L, bw, dp = 1.42, 0.44, 0.5
    c = V(1.35, -1.95, S1 + 0.5)
    tilt = Matrix.Translation(c) @ Matrix.Rotation(0.1, 4, 'Z') @ Matrix.Rotation(-0.2, 4, 'X')
    sec = lambda a: max(0.03, 1 - abs(a) ** (2.4 if a < 0 else 3.4))  # noqa: E731

    def skin(a, b, d=0.0):
        return tilt @ V(a * (L - d), (bw - d) * sec(a) ** 0.75 * math.cos(b), 0.05 + (0.24 if a > 0 else 0.12) * abs(a) ** 2.6 + (dp - d) * (0.5 + 0.5 * sec(a)) * math.sin(b))
    for name, a0, a1, px in (('wreck_bow', -1, -0.2, (V(-0.12, -2.22, S1 + 0.007), V(1.02, -1.5, 1.24))), ('wreck_stern', 0.16, 1, (V(1.68, -2.3, S1 + 0.007), V(2.74, -1.4, 1.24)))):
        f = Fine()
        f.px.box(*px, 0)
        rag = lambda a, b: a + (0.05 * math.sin(b * 11) + 0.035 * math.sin(b * 23) if abs(a) < 0.24 else 0)  # noqa: E731

        def look(q):
            n = 9
            for i in range(n):      # planks
                b0, b1 = -PI + PI * i / n + 0.012, -PI + PI * (i + 1) / n - 0.012
                if name == 'wreck_bow' and i == 2:  # noqa: B023
                    continue
                K.shell(q, lambda a, b: skin(rag(a, b0), b), lambda a, b: skin(rag(a, b0), b, 0.03), (a0, a1), (b0, b1), (9, 1))  # noqa: B023
        f.look(look)
        p = part(name, 'wreck', f)
        q, dk = Shape(), Shape()
        for k in range(6):          # ribs
            a = a0 + (a1 - a0) * (k + 0.5) / 6
            q.tube([skin(a, -PI * j / 10, 0.045) + (Z * 0.05 if j in (0, 10) else V(0, 0, 0)) for j in range(11)], [0.022] * 11, seg=5)
        for b in (0, -PI):
            q.tube([skin(a0 + (a1 - a0) * j / 10, b) for j in range(11)], [0.026] * 11, seg=5)
        mid = (px[0] + px[1]) / 2
        dk.box(V(mid.x - 0.3, mid.y - 0.3, 1.19), V(mid.x + 0.3, mid.y + 0.3, 1.24), 0.01)
        for i in range(1, 4):
            q.box(V(mid.x - 0.31, mid.y - 0.3 + i * 0.15 - 0.006, 1.18), V(mid.x + 0.31, mid.y - 0.3 + i * 0.15 + 0.006, 1.2425), 0)
        wd = Shape()
        for _ in range(26):
            v = skin(RND.uniform(a0, a1), RND.choice((-0.1, -PI + 0.1)) + RND.uniform(-0.3, 0.05))
            wd.tube([v, v + V(RND.uniform(-0.05, 0.05), RND.uniform(-0.05, 0.05), -0.08), v + V(0, 0, -RND.uniform(0.12, 0.24))], [0.014, 0.012, 0.003], seg=4)
        deco(p, 'wreck_b', q)
        deco(p, 'wreck_b', dk)
        decal(deco(p, 'weed', wd))
        scr(p, V(mid.x, mid.y, 1.24), Z, True)
        anchor(sand_at(mid.x, mid.y), V(mid.x, mid.y, S1), Z)
        if name == 'wreck_stern':
            q = Shape().tube([V(1.75, -1.55, S1 + 0.1), V(1.9, -1.3, 1.1), V(2.1, -0.95, 1.36)], [0.05, 0.045, 0.035], seg=8)
            deco(p, 'wreck_b', q)
    # the captain's chest
    c = V(1.33, -2.42, S1 + 0.007)
    p, d = thing('chest', 'wood_b', c, (0.21, 0.17), 0.2, lambda q: q.box(V(-0.19, -0.13, 0), V(0.19, 0.13, 0.17), 0.012).cyl(V(0, 0.17, 0.27), 0.13, 0.38, axis=X, seg=14), sand_at(c.x, c.y), turn=8, at=(0, -0.0, 0.2))
    d('gold', lambda q: [q.cyl(V(RND.uniform(-0.15, 0.15), RND.uniform(-0.1, 0.1), RND.uniform(0.165, 0.195)), 0.034, 0.01, axis=V(RND.uniform(-0.4, 0.4), RND.uniform(-0.4, 0.4), 1), seg=10) for _ in range(26)] + [q.box(V(s * 0.12 - 0.018, -0.137, 0), V(s * 0.12 + 0.018, -0.128, 0.172), 0) for s in (-1, 1)] + [q.cyl(V(RND.uniform(-0.3, 0.32), RND.uniform(-0.34, -0.2), 0.008), 0.032, 0.01, axis=V(RND.uniform(-0.2, 0.2), 0, 1), seg=10) for _ in range(9)])


def divers():
    # an octopus that knows how to pose
    c = V(0.42, -2.5, S1 + 0.007)

    def octo(q):
        q.blob(V(0, 0.02, 0.33), (0.13, 0.12, 0.155), seg=16, rings=11).blob(V(0, -0.02, 0.18), (0.11, 0.1, 0.08), seg=14, rings=8)
        for k in range(8):
            a = 2 * PI * k / 8 + 0.35
            d = V(math.cos(a), math.sin(a), 0)
            r = [0.055, 0.045, 0.036, 0.026, 0.01]
            if k in (3, 7):       # two arms up in the air
                pts = [d * 0.05 + Z * 0.15, d * 0.18 + Z * 0.16, d * 0.27 + Z * 0.28, d * 0.25 + Z * 0.42, d * 0.17 + Z * 0.45]
            else:
                pts = [d * 0.05 + Z * 0.14, d * 0.16 + Z * 0.05, d * 0.27 + Z * 0.03, d * 0.34 + Z * 0.05 + V(-d.y, d.x, 0) * 0.05, d * 0.31 + Z * 0.09 + V(-d.y, d.x, 0) * 0.1]
            q.tube(pts, r, seg=8)
    p, d = thing('octopus', 'octopus', c, (0.2, 0.19), 0.44, octo, sand_at(c.x, c.y), turn=-32, at=(0, 0.03, 0.465))
    d('white', lambda q: [q.blob(V(s * 0.055, -0.09, 0.27), (0.036, 0.024, 0.042), seg=9, rings=6) for s in (-1, 1)])
    d('black', lambda q: [q.blob(V(s * 0.052, -0.112, 0.268), (0.016, 0.01, 0.024), seg=7, rings=5) for s in (-1, 1)] + [K.torus(q, V(0, -0.105, 0.2), 0.028, 0.006, axis=V(0, 1, 0.2), seg=12, ring=4, a0=190, a1=350)])
    d('octopus_b', lambda q: [q.blob(V(0.1 * math.cos(a), 0.04 + 0.1 * math.sin(a), 0.4 + 0.03 * math.sin(a * 3)), (0.02, 0.02, 0.016), seg=6, rings=4) for a in (0.2, 0.9, 1.7, 2.4, 3.0)])
    # a diver with a camera
    c = V(-0.55, -2.45, S1 + 0.007)
    g = at_(c + Z * 0.24, 68, 1.15) @ Matrix.Rotation(-0.5, 4, 'X')
    p, d = thing('diver', 'suit_b', c, (0.2, 0.2), 0.4, lambda q: q, sand_at(c.x, c.y), at=(0, 0, 0.4))
    up = K.human(B, p, g, 'suit_b', legs='out', trousers='suit_b', hair=None, arms=((-0.06, -0.24, 0.3), (0.06, -0.24, 0.3)), feet='suit_c')
    q = Shape().blob(V(0, 0.01, 0.405), (0.086, 0.083, 0.09), seg=14, rings=9)
    deco(p, 'suit_b', place(q, up))
    deco(p, 'glass', place(Shape().box(V(-0.06, -0.1, 0.38), V(0.06, -0.07, 0.445), 0.012), up))
    deco(p, 'black', place(Shape().box(V(-0.065, -0.094, 0.374), V(0.065, -0.066, 0.451), 0.012).tube([V(0, -0.09, 0.355), V(0.1, -0.07, 0.33), V(0.09, 0.1, 0.33)], [0.012] * 3, seg=6), up))
    deco(p, 'suit_c', place(Shape().cyl(V(-0.045, 0.13, 0.17), 0.042, 0.26, seg=12).cyl(V(0.045, 0.13, 0.17), 0.042, 0.26, seg=12), up))
    deco(p, 'black', place(Shape().box(V(-0.06, -0.31, 0.27), V(0.06, -0.24, 0.35), 0.01).cyl(V(0, -0.33, 0.31), 0.026, 0.04, axis=Y, seg=12), up))
    deco(p, 'suit_c', place(Shape().box(V(-0.1, -0.62, 0.02), V(-0.01, -0.46, 0.05), 0.01).box(V(0.01, -0.62, 0.02), V(0.1, -0.46, 0.05), 0.01), g))
    bub = Shape()
    h = up @ V(0.02, -0.1, 0.44)
    for k in range(8):
        r = 0.014 + 0.004 * k
        bub.blob(h + V(0.03 * math.sin(k * 1.9), 0.02 * math.cos(k * 2.3), 0.05 + k * 0.075), (r, r, r), seg=8, rings=6)
    decal(deco(p, 'glass', bub))
    # coral, an anchor and a crab
    c = V(-1.45, -2.55, S1 + 0.007)

    def coral(q):
        q.blob(V(0, 0, 0.05), (0.19, 0.17, 0.12), seg=10, rings=6)
        for k in range(9):
            a = k * 2.4
            d = V(math.cos(a), math.sin(a), 0)
            h = 0.2 + 0.1 * (k % 3)
            q.tube([d * 0.05 + Z * 0.08, d * 0.12 + Z * h * 0.6, d * 0.16 + Z * h], [0.034, 0.028, 0.022], seg=7).blob(d * 0.16 + Z * h, (0.027,) * 3, seg=7, rings=5)
            q.tube([d * 0.12 + Z * h * 0.6, d * 0.2 + V(-d.y, d.x, 0) * 0.05 + Z * h * 0.85], [0.024, 0.018], seg=6)
    p, d = thing('coral', 'coral', c, (0.2, 0.19), 0.36, coral, sand_at(c.x, c.y), mc=0.2)
    d('coral_b', lambda q: [q.blob(V(0.25 * math.cos(a), 0.2 * math.sin(a), 0.02), (0.075, 0.07, 0.06), seg=9, rings=6) for a in (0.4, 2.0, 3.6, 4.9)])
    c = V(-2.35, -2.3, S1 + 0.007)
    p, d = thing('anchor', 'iron', c, (0.18, 0.17), 0.3, lambda q: [q.tube([V(-0.05, 0.1, 0.0), V(0.0, 0.02, 0.35), V(0.03, -0.03, 0.62)], [0.034, 0.03, 0.026], seg=8), K.torus(q, V(0.035, -0.04, 0.68), 0.05, 0.014, axis=Y, seg=16, ring=6), q.tube([V(-0.17, -0.02, 0.5), V(0.21, -0.04, 0.55)], [0.022, 0.022], seg=7)] + [q.tube([V(-0.05, 0.1, 0.02), V(-0.05 + s * 0.14, 0.06, 0.05), V(-0.05 + s * 0.23, 0.02, 0.2)], [0.036, 0.032, 0.02], seg=7) for s in (-1, 1)] + [q.box(V(-0.14, -0.12, 0), V(0.14, 0.14, 0.06), 0.02)], sand_at(c.x, c.y), mc=0.35, at=(0.0, -0.03, 0.3), n=(0, -0.0, 1))
    c = V(-2.3, 1.55, S1 + 0.007)

    def crab(q):
        q.blob(V(0, 0, 0.1), (0.15, 0.1, 0.06), seg=14, rings=8)
        for s in (-1, 1):
            for k in range(3):
                y = -0.03 + k * 0.045
                q.tube([V(s * 0.12, y, 0.09), V(s * 0.21, y + 0.01, 0.13), V(s * 0.25, y + 0.02, 0.0)], [0.018, 0.015, 0.006], seg=5)
            q.tube([V(s * 0.1, -0.05, 0.1), V(s * 0.2, -0.12, 0.13), V(s * 0.16, -0.19, 0.2)], [0.022, 0.02, 0.026], seg=6)
            q.blob(V(s * 0.15, -0.21, 0.24), (0.05, 0.035, 0.05), seg=8, rings=6)
    p, d = thing('crab', 'crab', c, (0.18, 0.17), 0.16, crab, sand_at(c.x, c.y), turn=-60, mc=0.15)
    d('white', lambda q: [q.blob(V(s * 0.04, -0.08, 0.17), (0.022,) * 3, seg=7, rings=5) for s in (-1, 1)])
    d('black', lambda q: [q.blob(V(s * 0.04, -0.098, 0.172), (0.011,) * 3, seg=6, rings=4) for s in (-1, 1)])


# ===================================================================== the foundation =====================================================================
FR = 0.6


def foundation():
    f = Fine()
    f.px.cyl(V(TX, TY, (F0 + F1) / 2), 0.52, F1 - F0, seg=16)
    f.look(lambda q: q.cyl(V(TX, TY, (F0 + F1) / 2), 0.52, F1 - F0, seg=28))
    fl = part('foundation_floor', 'deck', f)
    decal(deco(fl, 'cloth', Shape().cyl(V(TX - 0.02, TY, F1 + 0.004), 0.4, 0.012, seg=28)))
    decal(deco(fl, 'white', K.torus(Shape(), V(TX - 0.02, TY, F1 + 0.008), 0.33, 0.008, seg=28, ring=4)))
    # the mermaid at home, with a book
    c = V(TX + 0.02, TY + 0.02, F1 + 0.007)

    def chair(q):
        q.blob(V(0, 0.05, 0.1), (0.2, 0.19, 0.1), seg=14, rings=8)
        for k in range(7):        # a scallop shell for a back
            a = -1.05 + 0.35 * k
            q.blob(V(math.sin(a) * 0.17, 0.2, 0.18 + 0.22 * math.cos(a)), (0.055, 0.035, 0.14), seg=8, rings=6)
    p, d = thing('mermaid', 'coral_b', c, (0.23, 0.23), 0.66, chair, fl, turn=-24)
    g = at_(c, -24) @ Matrix.Translation(V(0, 0.03, 0.17))
    up = K.human(B, p, g, 'tail', legs=None, lean=8, hair='hair_b', style='long', arms=((-0.09, -0.2, 0.17), (0.09, -0.2, 0.17)))
    q = Shape().tube([V(0, 0.02, 0.05), V(0, -0.14, 0.07), V(0.02, -0.25, -0.02), V(0.04, -0.29, -0.11)], [0.11, 0.1, 0.07, 0.035], seg=12)
    q.prism([V(0.04, -0.28, -0.1), V(-0.08, -0.33, -0.15), V(0.02, -0.31, -0.13), V(0.1, -0.34, -0.15)], V(0, -0.025, 0.02))
    deco(p, 'tail', place(q, g))
    deco(p, 'white', place(Shape().box(V(-0.1, -0.24, 0.17), V(-0.003, -0.2, 0.3), 0.004).box(V(0.003, -0.24, 0.17), V(0.1, -0.2, 0.3), 0.004), g))
    deco(p, 'red', place(Shape().box(V(-0.105, -0.252, 0.165), V(0.105, -0.238, 0.305), 0.004), g))
    d('gold', lambda q: [q.cyl(V(0.06 * math.cos(k * 1.05), 0.055 + 0.06 * math.sin(k * 1.05), 0.67), 0.012, 0.05, r2=0.003, seg=5) for k in range(6)] and K.torus(q, V(0, 0.055, 0.645), 0.062, 0.008, seg=18, ring=5))
    # two shells of yellow steel
    for k, (a0, a1) in enumerate(((-109.4, 69.4), (70.6, 249.4))):
        s = curved('foundation', 'tp', lambda z: FR, a0, a1, F0, P0 - 0.007, 0.07, (22, 6), z_look=WL - 0.02)
        q = Shape()
        for z in (1.95, 2.68):
            K.shell(q, lambda a, r: P(a, FR + 0.022, z + r), lambda a, r: P(a, FR - 0.01, z + r), (a0 + 0.3, a1 - 0.3), (-0.02, 0.02), (22, 1))  # noqa: B023
        deco(s, 'tp_b', q)
        w = Shape()     # slime at the waterline
        K.skin(w, lambda a, z: (P(a, FR, z + (0.03 * math.sin(a * 0.17) + 0.02 * math.sin(a * 0.41) if z > 1.86 else 0)), out(a)), (a0 + 0.5, a1 - 0.5), (WL, 1.93), (34, 1), 0.004)
        decal(deco(s, 'weed', w))
        c = (a0 + a1) / 2
        for a, z, mc in (((-72, 2.36, 0), (52, 2.3, 0.1), (-40, 2.05, 0.4)) if k == 0 else ((110, 2.3, 0), (212, 2.36, 0), (160, 2.1, 0.3))):
            scr(s, P(a, FR, z), out(a), not mc, mc)
        if k == 0:
            wrap(s, 'black', 'W07', -40, 2.42, 0.17, lambda z: FR)
            anchor(s, P(0, FR, 2.2), X)
        else:
            wrap(s, 'black', 'W07', 160, 2.42, 0.17, lambda z: FR)
    # the boat landing: two fenders and a ladder
    x0 = TX + FR
    f = Fine()
    f.px.box(V(x0 + 0.007, TY - 0.24, WT + 0.02), V(x0 + 0.32, TY + 0.24, 2.62), 0)

    def fenders(q):
        for s in (-1, 1):
            y = TY + s * 0.2
            q.tube([V(x0 + 0.02, y, 2.62), V(x0 + 0.2, y, 2.6), V(x0 + 0.27, y, 2.5), V(x0 + 0.27, y, 1.7), V(x0 + 0.27, y, 1.5), V(x0 + 0.2, y, 1.42), V(x0 - 0.03, y, 1.4)], [0.045] * 7, seg=10)
            q.tube([V(x0, y, 2.1), V(x0 + 0.27, y, 2.1)], [0.034, 0.034], seg=8)
    f.look(fenders)
    p = part('boat_landing', 'rail', f)
    q = Shape()
    for s in (-1, 1):
        q.box(V(x0 + 0.13, TY + s * 0.1 - 0.012, 1.45), V(x0 + 0.17, TY + s * 0.1 + 0.012, 2.7), 0)
    for i in range(15):
        q.cyl(V(x0 + 0.15, TY, 1.5 + i * 0.08), 0.011, 0.2, axis=Y, seg=6)
    q.box(V(x0, TY - 0.14, 2.14), V(x0 + 0.3, TY + 0.14, 2.42), 0.01)
    deco(p, 'steel', q)
    decal(deco(p, 'black', K.stripes(Shape(), facing(V(x0 + 0.3, TY, 2.28), X), 0.27, 0.27, 0.1, 1.0)))
    scr(p, V(x0 + 0.32, TY, 2.28), X, True)
    return fl


def railing(name, m, pts, h, mid=2, w=0.016, posts=None, px=0.05):
    """A railing through pts (closed collision shape: thin upright boxes)."""
    f = Fine()
    for a, b in zip(pts, pts[1:]):
        d = (b - a).normalized()
        n = d.cross(Z)
        f.px.box(V(0, -px / 2, 0), V((b - a).length, px / 2, h), 0, frame(a, d, -n, Z))

    def look(q):
        for k in range(1, mid + 2):
            q.tube([p + Z * (h - w) * k / (mid + 1) for p in pts], [w if k == mid + 1 else w * 0.7] * len(pts), seg=7)
        for p in posts or pts:
            q.cyl(p + Z * h / 2, w, h, seg=7)
    f.look(look)
    q = Shape()
    for a, b in zip(pts, pts[1:]):
        bar(q, a + Z * 0.035, b + Z * 0.035, 0.012, 0.06)
    p = part(name, m, f)
    deco(p, m, q)
    return p


def platform():
    """The platform round the foot of the tower: four gratings, four railings, and what stands there."""
    decks = []
    for k in range(4):
        a0, a1 = -135 + 90 * k + 0.25, -45 + 90 * k - 0.25
        am = (a0 + a1) / 2
        f = Fine()
        f.look(lambda q: K.shell(q, lambda a, r: P(a, r, P1), lambda a, r: P(a, r, P1 - 0.07), (a0, a1), (0.06, PR), (16, 6)))  # noqa: B023
        f.look(lambda q: K.shell(q, lambda a, z: P(a, PR + 0.012, z), lambda a, z: P(a, PR - 0.03, z), (a0, a1), (P0, P1 + 0.012), (16, 1)))  # noqa: B023
        K.shell(f.px, lambda a, r: P(a, r, P1), lambda a, r: P(a, r, P0), (a0, a1), (0.06, PR + 0.012), (6, 1))
        d = part('platform', 'deck', f)
        decks.append(d)
        g = Shape()
        for r in [0.62 + 0.055 * i for i in range(10)]:
            K.skin(g, lambda a, q_: (P(a, r + q_, P1), Z), (a0 + 1, a1 - 1), (-0.006, 0.006), (12, 1), 0.003)  # noqa: B023
        for i in range(1, 12):
            a = a0 + (a1 - a0) * i / 12
            K.skin(g, lambda s, r: (P(a, r, P1) + V(-math.sin(a * D2R), math.cos(a * D2R), 0) * s, Z), (-0.006, 0.006), (0.6, PR - 0.03), (1, 1), 0.003)  # noqa: B023
        decal(deco(d, 'deck_b', g))
        q = Shape()
        for a in (a0 + 12, am, a1 - 12):       # brackets underneath
            q.prism([P(a, FR - 0.02, P0 + 0.13), P(a, PR - 0.04, P0 + 0.13), P(a, PR - 0.04, P0 + 0.06), P(a, FR - 0.02, P0 - 0.28)], V(-math.sin(a * D2R), math.cos(a * D2R), 0) * 0.03)
        deco(d, 'tp_b', q)
        e = Shape()
        K.shell(e, lambda a, z: P(a, PR + 0.018, z), lambda a, z: P(a, PR, z), (a0, a1), (P1 - 0.05, P1 + 0.012), (16, 1))
        deco(d, 'rail', e)
        scr(d, P(am - 22, PR + 0.012, P1 - 0.105), out(am - 22), True)
        scr(d, P(am + 22, PR + 0.012, P1 - 0.105), out(am + 22), min_cx=0.15)
        if k % 2:
            anchor(d, P(am, 0.27, P1), Z)
        # the railing, with a gap above the ladder
        n = 6
        r0, r1 = (a0 + 1, a1 - 1)
        pts = [P(r0 + (r1 - r0) * i / n, PR - 0.05, P1 + 0.007) for i in range(n + 1)]
        r = railing('railing', 'rail', pts, 0.4, posts=pts[::2])
        a = am
        t = out(a)
        fr = facing(P(a, (PR - 0.05) * math.cos((r1 - r0) / n / 2 * D2R) + 0.032, P1 + 0.24), t)
        q = Shape().box(V(-0.16, -0.13, -0.03), V(0.16, 0.13, 0.0), 0.01, fr)
        deco(r, 'white', q)
        if k == 1:
            decal(deco(r, 'tip', K.torus(Shape(), fr @ V(-0.33, 0, -0.02), 0.09, 0.03, axis=t, seg=20, ring=7)))
        scr(r, fr @ V(0, 0, 0), t, True)
    # a small crane
    c = P(197, 0.9, P1 + 0.007)
    p, d = thing('davit', 'tp', c, (0.17, 0.17), 0.66, lambda q: q.cyl(V(0, 0, 0.08), 0.15, 0.16, seg=20).cyl(V(0, 0, 0.4), 0.07, 0.62, seg=14).tube([V(0, 0, 0.66), V(-0.14, 0, 0.92), V(-0.5, 0, 1.06), V(-0.72, 0, 1.0)], [0.065, 0.055, 0.045, 0.035], seg=10), decks[3], at=(0.0, 0.0, 0.72), more=())
    d('steel', lambda q: q.tube([V(-0.7, 0, 1.0), V(-0.7, 0, 0.35)], [0.006, 0.006], seg=4).tube([V(-0.02, 0, 0.35), V(-0.3, 0, 0.97)], [0.022, 0.018], seg=7).cyl(V(0, -0.08, 0.36), 0.05, 0.1, axis=Y, seg=12))
    d('black', lambda q: K.torus(q, V(-0.7, 0, 0.31), 0.034, 0.012, axis=Y, seg=14, ring=6, a0=-60, a1=230))
    # two technicians with coffee, and boxes
    hat = lambda m: (lambda p, k: helmet(p, k, m))  # noqa: E731
    folk('technician', 'suit', 'navy', P(-38, 0.9, P1 + 0.007), 40, 0.6, 'hair', 'short', ((-0.16, -0.12, 0.46), (0.17, -0.1, 0.42)), hat('helmet'))
    anchor(decks[1], P(-38, 0.9, P1), Z)
    a = -112
    c = P(a, 0.88, P1 + 0.007)
    p, d = thing('spares', 'crate', c, (0.19, 0.17), 0.3, lambda q: [q.box(V(-0.18, -0.15, z), V(0.18, 0.15, z + 0.085), 0.006) for z in (0.03, 0.123, 0.216)], decks[0], turn=a + 90)
    d('crate_b', lambda q: [q.box(V(x - 0.02, -0.158, 0), V(x + 0.02, 0.158, 0.302), 0.004) for x in (-0.13, 0.13)])
    d('case', lambda q: q.box(V(-0.33, -0.1, 0), V(-0.22, 0.12, 0.17), 0.012))
    c = P(114, 0.86, P1 + 0.007)
    folk('technician', 'suit_b', 'navy', c, 150, 0.62, 'hair', 'long', ((-0.17, -0.06, 0.38), (0.13, -0.14, 0.52)), hat('helmet_b'))
    anchor(decks[2], P(114, 0.86, P1), Z)
    return decks


def helmet(p, k, m='helmet'):
    """A safety helmet, and reflecting bands on the coat."""
    h = Shape().blob(V(0, 0.005, 0.67) * k, (0.092 * k, 0.095 * k, 0.075 * k), seg=14, rings=8)
    h.cyl(V(0, -0.02, 0.662) * k, 0.1 * k, 0.012 * k, seg=16)
    deco(p, m, h)
    b = Shape()
    for z, r in ((0.3, (0.128, 0.103)), (0.38, (0.129, 0.104))):
        b.blob(V(0, 0, z) * k, (r[0] * k, r[1] * k, 0.014 * k), seg=14, rings=5)
    deco(p, 'suit_c', b)


# ===================================================================== the tower =====================================================================
def disc(name, z0, z1, r):
    f = Fine()
    f.px.cyl(V(TX, TY, (z0 + z1) / 2), r, z1 - z0, seg=16)
    f.look(lambda q: q.cyl(V(TX, TY, (z0 + z1) / 2), r, z1 - z0, seg=28))
    p = part(name, 'deck', f)
    decal(deco(p, 'deck_b', K.joints(Shape(), TX - r * 0.7, TX + r * 0.7, TY - r * 0.7, TY + r * 0.7, z1, 0.12, 0.12)))
    return p


def tower():
    C = -62                                      # the middle of the front shells
    zs = (T0, T1, T2, T3)
    fl = []
    for k in range(3):
        fl.append(disc('tower_floor', zs[k], zs[k] + 0.15, TR(zs[k + 1]) - 0.075))
    for k in range(3):
        z0, z1 = zs[k] + (0.003 if k else 0), zs[k + 1] - 0.003
        for j in range(2):
            c = C + 180 * j
            a0, a1 = c - 89.4, c + 89.4
            s = curved('tower_shell', 'tower', TR, a0, a1, z0, z1, 0.055, (24, 6))
            q, bo = Shape(), Shape()
            for z in (z0 + 0.025, z1 - 0.025):
                K.shell(q, lambda a, r: P(a, TR(z) + 0.014, z + r), lambda a, r: P(a, TR(z) - 0.01, z + r), (a0 + 0.3, a1 - 0.3), (-0.022, 0.022), (24, 1))  # noqa: B023
            deco(s, 'tower_b', q)
            zm = (z0 + z1) / 2
            up = (0.2, 0.08, 0.08)[k]              # clear of the floor's own screws, and of what stands inside and outside
            at = [(c - 48, zm + up, 0), (c + 48, zm + up, 0), (c, zm - 0.16, 0.35)]
            if k == 0:
                at = [(c - 48, zm + up, 0), (c + 52, 3.3, 0) if j == 0 else (197, 3.32, 0)]
            elif k == 1 and j == 0:
                at[1] = (c + 30, zm, 0)
            elif k == 1 and j == 1:              # the ladder stands behind this one
                at = [(c - 55, zm + up, 0), (c + 80, zm - 0.06, 0)]
            for a, z, mc in at:
                scr(s, P(a, TR(z), z), out(a), a < c, mc if a >= c else 0)
            if k == 0 and j == 0:
                door(s, c, z0)
            if k == 1:
                for a in ((c - 14, c + 14)):
                    win = Shape()
                    K.shell(win, lambda a_, z: P(a_, TR(z) + 0.012, z), lambda a_, z: P(a_, TR(z) - 0.004, z), (a - 7, a + 7), (z1 - 0.3, z1 - 0.12), (4, 1))
                    deco(s, 'lamp' if j == 0 else 'black', win)
            if k == 0:
                gb = Shape()
                for i in range(3):
                    K.skin(gb, round_at(TR), (a0 + 0.4, a1 - 0.4), (z0 + 0.06 + i * 0.075, z0 + 0.06 + i * 0.075 + 0.05 - i * 0.012), (24, 1), 0.003)
                decal(deco(s, 'accent', gb))
            bolts = [P(a0 + 6 + i * 12, TR(z0) + 0.012, z0 + 0.025) for i in range(15)]
            for i, b in enumerate(bolts):
                bo.cyl(b, 0.012, 0.012, axis=out(a0 + 6 + i * 12), seg=6)
            deco(s, 'steel', bo)
    # the ground floor: switchgear, and somebody with coffee
    z = T0 + 0.157
    c = V(TX - 0.19, TY + 0.06, z)
    p, d = thing('switchgear', 'cabinet', c, (0.165, 0.2), 0.49, lambda q: [q.box(V(-0.15, y, 0), V(0.15, y + 0.19, 0.49), 0.012) for y in (-0.2, 0.0)], fl[0], turn=0)
    d('black', lambda q: [q.box(V(-0.12, -0.206, 0.28), V(0.12, -0.198, 0.44), 0.004), q.box(V(0.146, -0.17, 0.1), V(0.156, -0.05, 0.3), 0.003), q.box(V(0.146, 0.03, 0.1), V(0.156, 0.15, 0.3), 0.003)])
    d('screen', lambda q: q.box(V(-0.1, -0.21, 0.31), V(0.02, -0.204, 0.41), 0.002), True)
    d('led', lambda q: [q.blob(V(0.06, -0.206, 0.32 + i * 0.045), (0.011, 0.006, 0.011), seg=6, rings=4) for i in range(3)] + [q.blob(V(0.152, y, 0.38), (0.006, 0.012, 0.012), seg=6, rings=4) for y in (-0.14, -0.08, 0.06, 0.12)])
    d('suit_c', lambda q: q.prism([V(-0.06, -0.203, 0.12), V(0.06, -0.203, 0.12), V(0, -0.203, 0.23)], V(0, -0.006, 0)))
    folk('technician', 'suit', 'navy', V(TX + 0.17, TY + 0.04, z), 48, 0.58, 'hair', 'short', ((-0.1, -0.17, 0.4), (0.12, -0.15, 0.42)), lambda p, k: (helmet(p, k, 'helmet_b'), deco(p, 'white', Shape().cyl(V(0.1, -0.19, 0.44) * k, 0.03, 0.05, seg=10))))
    anchor(fl[0], V(TX + 0.17, TY + 0.04, T0 + 0.15), Z)
    # the first floor: the service lift, and the ladder
    z = T1 + 0.157
    c = V(TX + 0.15, TY - 0.03, z)

    def cage(q):
        for x in (-0.17, 0.17):
            for y in (-0.17, 0.17):
                q.box(V(x - 0.014, y - 0.014, 0), V(x + 0.014, y + 0.014, 0.55), 0)
        q.box(V(-0.19, -0.19, 0), V(0.19, 0.19, 0.03), 0.006)
        q.box(V(-0.19, -0.19, 0.52), V(0.19, 0.19, 0.56), 0.006)
        for z_ in (0.12, 0.21):
            for x in (-0.17, 0.17):
                q.box(V(x - 0.006, -0.17, z_), V(x + 0.006, 0.17, z_ + 0.014), 0)
            q.box(V(-0.17, 0.164, z_), V(0.17, 0.176, z_ + 0.014), 0)
    p, d = thing('service_lift', 'rail', c, (0.19, 0.19), 0.56, cage, fl[1], turn=28)
    K.human(B, p, at_(c + Z * 0.235, 28, 0.62), 'suit_b', trousers='navy', hair='hair', arms=((-0.12, -0.1, 0.02), (0.18, -0.16, 0.3)))
    d('case', lambda q: q.box(V(-0.12, -0.02, 0.03), V(0.12, 0.13, 0.25), 0.015))
    d('steel', lambda q: q.cyl(V(0.0, 0.0, 0.58), 0.01, 0.1, seg=6))
    c = V(TX - 0.2, TY + 0.1, z)

    def lad(q):
        for s in (-1, 1):
            q.box(V(s * 0.1 - 0.012, -0.012, 0), V(s * 0.1 + 0.012, 0.012, 0.6), 0)
        for i in range(8):
            q.cyl(V(0, 0, 0.05 + i * 0.075), 0.01, 0.2, axis=X, seg=6)
        q.box(V(-0.15, -0.05, 0.0), V(0.15, 0.15, 0.05), 0.01).box(V(-0.14, -0.1, 0.41), V(0.14, 0.13, 0.45), 0.008)
    p, d = thing('tower_ladder', 'steel', c, (0.165, 0.165), 0.45, lad, fl[1], turn=-40, at=(0, 0.02, 0.45))
    d('rubber', lambda q: [q.tube([V(x, 0.09, 0), V(x + 0.01, 0.1, 0.3), V(x, 0.09, 0.6)], [0.018] * 3, seg=7) for x in (-0.1, -0.05, 0.0)])
    d('suit_c', lambda q: q.tube([V(0.05, 0.09, 0), V(0.06, 0.1, 0.3), V(0.05, 0.09, 0.6)], [0.018] * 3, seg=7))
    # the second floor: a hammock for when there's no wind
    z = T2 + 0.157
    c = V(TX + 0.0, TY - 0.02, z)

    def hammock(q):
        for s in (-1, 1):
            q.tube([V(s * 0.3, -0.08, 0), V(s * 0.31, 0, 0.34)], [0.014, 0.012], seg=6).tube([V(s * 0.3, 0.1, 0), V(s * 0.31, 0, 0.34)], [0.014, 0.012], seg=6)
        q.tube([V(-0.3, 0.1, 0.02), V(0.3, 0.1, 0.02)], [0.012] * 2, seg=5).tube([V(-0.3, -0.08, 0.02), V(0.3, -0.08, 0.02)], [0.012] * 2, seg=5)
    p, d = thing('hammock', 'steel', c, (0.31, 0.17), 0.42, hammock, fl[2], turn=28, at=(0.02, 0, 0.42))
    n = 12
    cloth = [[V(-0.3 + 0.6 * i / n, (-0.13 + 0.26 * j / 6) * (0.35 + 0.65 * math.sin(PI * i / n)), 0.32 - 0.14 * math.sin(PI * i / n) + 0.09 * abs(j / 3 - 1) ** 2 * math.sin(PI * i / n)) for j in range(7)] for i in range(n + 1)]
    d('red', lambda q: K.sheet(q, cloth, 0.012))
    d('suit', lambda q: q.blob(V(0.03, 0, 0.25), (0.13, 0.075, 0.065), seg=12, rings=8).blob(V(-0.13, 0, 0.27), (0.08, 0.05, 0.04), seg=9, rings=6))
    d('skin', lambda q: q.blob(V(0.19, 0, 0.32), (0.06, 0.055, 0.055), seg=12, rings=8))
    d('helmet', lambda q: q.blob(V(0.2, -0.01, 0.355), (0.066, 0.064, 0.045), seg=12, rings=7))
    d('white', lambda q: q.blob(V(-0.24, 0.03, 0.33), (0.025, 0.02, 0.035), seg=7, rings=5).blob(V(-0.24, -0.03, 0.33), (0.025, 0.02, 0.035), seg=7, rings=5))
    # the yaw ring, which turns the nacelle into the wind
    f = Fine()
    f.px.cyl(V(TX, TY, (T3 + 0.006 + Y1) / 2), 0.48, Y1 - T3 - 0.006, seg=20)

    def ring(q):
        q.cyl(V(TX, TY, (T3 + 0.006 + Y1) / 2), 0.46, Y1 - T3 - 0.006, seg=36)
        for i in range(36):
            a = i * 10
            q.box(V(-0.018, -0.02, -0.045), V(0.018, 0.02, 0.045), 0.004, frame(P(a, 0.47, (T3 + Y1) / 2), out(a), Z.cross(out(a)), Z))
    f.look(ring)
    y = part('yaw_ring', 'steel', f)
    anchor(y, V(TX, TY - 0.27, Y1), Z)
    anchor(y, V(TX, TY + 0.27, Y1), Z)
    return fl


def door(host, a, z0):
    """The tower's door, a step up from the platform."""
    n = out(a)
    fr = facing(P(a, 0, z0) + n * (TR(z0 + 0.4) - 0.06), n)
    f = Fine()
    f.px.box(V(-0.2, 0.06, 0), V(0.2, 0.78, 0.21), 0, fr)

    def look(q):
        pts = [V(-0.2, 0.06, 0)] + [V(-0.2 * math.cos(t * PI / 10), 0.58 + 0.2 * math.sin(t * PI / 10), 0) for t in range(11)] + [V(0.2, 0.06, 0)]
        q.prism([fr @ p for p in pts], n * 0.17)
    f.look(look)
    d = part('tower_door', 'accent', f, bev=0.01, seg=1)
    pts = [V(-0.15, 0.1, 0)] + [V(-0.15 * math.cos(t * PI / 10), 0.58 + 0.15 * math.sin(t * PI / 10), 0) for t in range(11)] + [V(0.15, 0.1, 0)]
    deco(d, 'tower_b', Shape().prism([fr @ (p + V(0, 0, 0.165)) for p in pts], n * 0.035), bev=0.008)
    deco(d, 'black', Shape().cyl(fr @ V(0.09, 0.36, 0.215), 0.02, 0.02, axis=n, seg=12).box(V(-0.02, 0.33, 0.21), V(0.1, 0.35, 0.226), 0.004, fr))
    deco(d, 'steel', Shape().box(V(-0.24, 0.0, 0.03), V(0.24, 0.05, 0.36), 0.006, fr))
    deco(d, 'lamp', Shape().blob(fr @ V(0, 0.84, 0.13), (0.035, 0.035, 0.03), seg=10, rings=7))
    decal(deco(d, 'suit_c', Shape().prism([fr @ V(x, y, 0.201) for x, y in ((-0.05, 0.6), (0.05, 0.6), (0, 0.69))], n * 0.003)))
    scr(d, fr @ V(-0.02, 0.5, 0.21), n, True)
    anchor(host, P(a, TR(z0 + 0.42), z0 + 0.42), n)


# ===================================================================== the nacelle =====================================================================
NW, NH, NZ = 0.6, 0.54, 6.24
YM = TY + 0.28                                   # where its two halves meet


def nac(t, y, d=0.0):
    """The nacelle's skin: angle t round it (0 = right, 90 = top), y along it."""
    k = 1 - 0.13 * max(0, (NF + 0.4 - y) / 0.4) ** 2 - 0.05 * max(0, (y - NB + 0.25) / 0.25) ** 2
    c, s = math.cos(t * D2R), math.sin(t * D2R)
    e = 0.36
    x, z = math.copysign(abs(c) ** e, c), math.copysign(abs(s) ** e, s)
    n = V(math.copysign(abs(x) ** 4.55 / NW, c), 0, math.copysign(abs(z) ** 4.55 / NH, s)).normalized()
    return V(TX + NW * k * x, y, NZ + NH * k * z) + n * d, n


def nacelle():
    f = Fine()
    z0, z1 = Y1 + 0.007, Y1 + 0.18
    f.px.box(V(TX - 0.5, NF + 0.02, z0), V(TX + 0.5, NB - 0.03, z1), 0)

    def bed(q):
        q.box(V(TX - 0.5, NF + 0.02, z0), V(TX + 0.5, NB - 0.03, z1 - 0.05), 0.03)
        for x in (-0.42, 0.42):
            q.box(V(TX + x - 0.07, NF + 0.04, z0 + 0.02), V(TX + x + 0.07, NB - 0.05, z1), 0.012)
        for y in (NF + 0.15, TY - 0.45, TY, TY + 0.5, TY + 1.0, NB - 0.15):
            q.box(V(TX - 0.45, y - 0.06, z0 + 0.02), V(TX + 0.45, y + 0.06, z1), 0.01)
    f.look(bed)
    b = part('bedplate', 'cast', f)
    zb = z1 + 0.007
    ax = HC.z - zb                               # height of the shaft above the bed
    # the main bearing and the shaft
    c = V(TX, NF + 0.3, zb)

    def bearing(q):
        q.box(V(-0.3, -0.16, 0), V(0.3, 0.16, 0.12), 0.02).box(V(-0.22, -0.13, 0.1), V(0.22, 0.13, 0.3), 0.03)
        q.cyl(V(0, 0, ax), 0.235, 0.27, axis=Y, seg=28, bev=0.015)
    p, d = thing('main_bearing', 'cast_b', c, (0.3, 0.17), ax + 0.235, bearing, b, at=(0, 0, ax + 0.235))
    d('steel', lambda q: q.cyl(V(0, 0.08, ax), 0.115, 0.76, axis=Y, seg=22).cyl(V(0, -0.24, ax), 0.19, 0.06, axis=Y, seg=26))
    d('iron', lambda q: [q.cyl(V(0.19 * math.cos(a), -0.14, ax + 0.19 * math.sin(a)), 0.016, 0.03, axis=Y, seg=6) for a in (k * PI / 6 for k in range(12))])
    # the gearbox
    c = V(TX, TY - 0.05, zb)

    def gearbox(q):
        q.cyl(V(0, -0.14, ax), 0.3, 0.12, axis=Y, seg=30, bev=0.015).cyl(V(0, 0.02, ax), 0.265, 0.26, axis=Y, seg=30, bev=0.015).cyl(V(0, 0.2, ax), 0.21, 0.16, axis=Y, seg=26, bev=0.015)
        for k in range(12):
            a = k * PI / 6
            q.box(V(-0.012, -0.08, 0.2), V(0.012, 0.14, 0.29), 0.004, Matrix.Translation(V(0, 0, ax)) @ Matrix.Rotation(a, 4, 'Y'))
        for s in (-1, 1):
            q.box(V(s * 0.3 - 0.09, -0.12, 0), V(s * 0.3 + 0.09, 0.08, ax + 0.04), 0.015)
    p, d = thing('gearbox', 'cast', c, (0.38, 0.24), ax + 0.3, gearbox, b, at=(0, 0.0, ax + 0.3))
    d('steel', lambda q: [q.cyl(V(0.275 * math.cos(a), -0.205, ax + 0.275 * math.sin(a)), 0.013, 0.02, axis=Y, seg=6) for a in (k * PI / 9 for k in range(18))] + [q.tube([V(0.2, 0.1, ax + 0.16), V(0.36, 0.14, ax + 0.18), V(0.39, 0.2, ax - 0.1), V(0.33, 0.24, 0.03)], [0.018] * 4, seg=7)])
    d('screen', lambda q: q.cyl(V(-0.18, 0.285, ax + 0.03), 0.035, 0.012, axis=Y, seg=12))
    # the brake disc, the coupling and the generator
    c = V(TX, TY + 0.56, zb)

    def generator(q):
        q.cyl(V(0, 0.03, ax - 0.04), 0.255, 0.38, axis=Y, seg=30, bev=0.02).box(V(-0.24, -0.13, 0), V(0.24, 0.19, 0.12), 0.015)
        q.box(V(-0.16, -0.1, ax + 0.18), V(0.16, 0.16, ax + 0.28), 0.015)
    p, d = thing('generator', 'accent', c, (0.26, 0.22), ax + 0.28, generator, b, at=(0, 0.03, ax + 0.28))
    d('tower_b', lambda q: [K.torus(q, V(0, y, ax - 0.04), 0.258, 0.01, axis=Y, seg=30, ring=5) for y in (-0.11, -0.05, 0.01, 0.07, 0.13, 0.19)])
    d('steel', lambda q: q.cyl(V(0, -0.24, ax), 0.15, 0.02, axis=Y, seg=28).cyl(V(0, -0.22, ax), 0.05, 0.22, axis=Y, seg=14))
    d('red', lambda q: q.box(V(-0.05, -0.28, ax + 0.09), V(0.05, -0.2, ax + 0.2), 0.012))
    d('copper', lambda q: [q.tube([V(x, 0.12, ax + 0.27), V(x, 0.26, ax + 0.24), V(x + 0.02, 0.3, 0.2), V(x + 0.02, 0.3, 0.0)], [0.016] * 4, seg=6) for x in (-0.1, -0.05, 0.0)])
    # the control cabinet, and the engineer who knows what's wrong
    c = V(TX - 0.23, TY + 1.08, zb)
    p, d = thing('control_cabinet', 'cabinet', c, (0.2, 0.2), 0.5, lambda q: q.box(V(-0.2, -0.17, 0), V(0.2, 0.17, 0.5), 0.012), b)
    d('screen', lambda q: q.box(V(0.2, -0.12, 0.3), V(0.206, 0.03, 0.44), 0.002), True)
    d('led', lambda q: [q.blob(V(0.2, 0.06 + 0.035 * (i % 3), 0.32 + 0.05 * (i // 3)), (0.006, 0.01, 0.01), seg=6, rings=4) for i in range(9)] and q)
    d('black', lambda q: [q.box(V(0.199, -0.12, z_), V(0.205, 0.12, z_ + 0.014), 0) for z_ in (0.1, 0.14, 0.18, 0.22, 0.26)] + [q.box(V(-0.14, -0.176, z_), V(0.14, -0.168, z_ + 0.014), 0) for z_ in (0.34, 0.38, 0.42)])

    def spanner(p, k):
        helmet(p, k, 'helmet_b')
        deco(p, 'steel', Shape().tube([V(0.17, -0.14, 0.36) * k, V(0.19, -0.16, 0.6) * k], [0.014, 0.014], seg=7).cyl(V(0.19, -0.165, 0.62) * k, 0.034, 0.02, axis=Y, seg=10))
    folk('engineer', 'suit', 'navy', V(TX + 0.24, TY + 1.07, zb), 78, 0.62, 'hair', 'short', ((-0.14, -0.14, 0.42), (0.17, -0.14, 0.42)), spanner)
    anchor(b, V(TX + 0.24, TY + 1.07, z1), Z)
    # the skin: two panels on each side, two on top, the front ring and the back
    for i, (y0, y1) in enumerate(((NF + 0.002, YM - G), (YM + G, NB - 0.002))):
        for s in (1, -1):
            f = Fine()
            a0, a1 = (-52, 47) if s > 0 else (227, 133)
            f.look(lambda q: K.shell(q, lambda y, t: nac(t, y)[0], lambda y, t: nac(t, y, -0.045)[0], (y0, y1), (a0, a1), (12, 16)))  # noqa: B023
            lo, hi = sorted((TX + s * (NW - 0.055), TX + s * NW))
            f.px.box(V(lo, y0, Y1 + 0.05), V(hi, y1, 6.6), 0)
            p = part('nacelle_side', 'nacelle', f, bev=0.01, seg=1)
            st = Shape()
            K.skin(st, lambda y, z: (V(TX + s * NW * (nac(0, y)[0].x - TX) / NW, y, z), X * s), (y0 + 0.004, y1 - 0.004), (5.9, 5.965), (12, 1), 0.004)  # noqa: B023
            K.skin(st, lambda y, z: (V(TX + s * NW * (nac(0, y)[0].x - TX) / NW, y, z), X * s), (y0 + 0.004, y1 - 0.004), (5.99, 6.01), (12, 1), 0.004)  # noqa: B023
            decal(deco(p, 'accent', st))
            word = ('WIND', 'KRACHT 12')[i if s > 0 else 1 - i]
            c_ = (y0 + y1) / 2 + (0.1 if i == 0 else 0)
            K.text(B, p, 'accent', word, facing(V(TX + s * (NW + 0.001), c_, 6.5), X * s), 0.12 if word == 'WIND' else 0.115, 0.008, 0.004, 1.02)
            sp = ((NF + 0.42, 0), (YM - 0.28, 0.2)) if i == 0 else ((YM + 0.28, 0), (NB - 0.32, 0.1))
            for y, mc in sp:
                scr(p, V(TX + s * NW, y, 6.22), X * s, not mc, mc)
        f = Fine()
        f.look(lambda q: K.shell(q, lambda y, t: nac(t, y)[0], lambda y, t: nac(t, y, -0.045)[0], (y0, y1), (48, 132), (12, 16)))  # noqa: B023
        f.px.box(V(TX - 0.52, y0, NZ + NH - 0.055), V(TX + 0.52, y1, NZ + NH), 0)
        p = part('nacelle_roof', 'nacelle', f, bev=0.01, seg=1)
        roof(p, i, NZ + NH)
    f = Fine()
    f.px.box(V(TX - 0.5, NF - 0.084, Y1 + 0.06), V(TX + 0.5, NF - 0.004, 6.72), 0)
    k = 0.87
    ringp = lambda e, y, r: [V(TX + (nac(t, NF)[0].x - TX) * r, y, NZ + (nac(t, NF)[0].z - NZ) * r) for t in range(0, 360, 10)]  # noqa: E731
    f.look(lambda q: loft(q, [ringp(0, NF - 0.004, 1.0), ringp(0, NF - 0.05, 0.98), ringp(0, NF - 0.084, 0.93)]))
    p = part('nacelle_front', 'tower_b', f)
    anchor(p, V(TX - 0.27, NF - 0.084, NZ), -Y)
    anchor(p, V(TX + 0.27, NF - 0.084, NZ), -Y)
    f = Fine()
    f.px.box(V(TX - 0.56, NB + 0.004, Y1 + 0.05), V(TX + 0.56, NB + 0.075, 6.74), 0)
    ringb = lambda y, r: [V(TX + (nac(t, NB)[0].x - TX) * r, y, NZ + (nac(t, NB)[0].z - NZ) * r) for t in range(360, 0, -10)]  # noqa: E731
    f.look(lambda q: loft(q, [ringb(NB + 0.004, 1.0), ringb(NB + 0.05, 0.98), ringb(NB + 0.075, 0.93)]))
    p = part('nacelle_back', 'tower_b', f)
    q, bl = Shape(), Shape()
    for s in (-1, 1):
        q.cyl(V(TX + s * 0.27, NB + 0.08, 6.36), 0.17, 0.02, axis=Y, seg=26)
        for k in range(5):
            bl.box(V(TX + s * 0.27 - 0.15, NB + 0.088, 6.25 + k * 0.05), V(TX + s * 0.27 + 0.15, NB + 0.1, 6.27 + k * 0.05), 0.003)
        K.torus(bl, V(TX + s * 0.27, NB + 0.09, 6.36), 0.17, 0.014, axis=Y, seg=26, ring=6)
    deco(p, 'black', q)
    deco(p, 'steel', bl)
    scr(p, V(TX - 0.27, NB + 0.075, 6.02), Y, True)
    scr(p, V(TX + 0.27, NB + 0.075, 6.02), Y, True)


def roof(p, i, z):
    """What stands on the nacelle: a hatch with somebody in it and the wind vane in front, the hoist platform behind."""
    if i == 0:
        c = V(TX + 0.12, TY - 0.36, z + 0.007)

        def hatch(q):
            q.box(V(-0.2, -0.2, 0), V(0.2, 0.2, 0.15), 0.015)
        h, d = thing('hatch', 'tower_b', c, (0.2, 0.2), 0.15, hatch, p, turn=0, at=(0, 0.02, 0.62))
        up = K.human(B, h, at_(c + Z * 0.12, 32, 1.12), 'suit', legs=None, hair=None, arms=((-0.24, -0.02, 0.45), (0.17, -0.12, 0.06)))
        deco(h, 'helmet', place(Shape().blob(V(0, 0.01, 0.435), (0.092, 0.095, 0.075), seg=14, rings=8).cyl(V(0, -0.015, 0.425), 0.1, 0.012, seg=16), up))
        d('accent', lambda q: q.box(V(-0.2, 0.2, 0.1), V(0.2, 0.24, 0.5), 0.015))
        c = V(TX - 0.27, TY - 0.08, z + 0.007)
        w, d = thing('wind_vane', 'steel', c, (0.17, 0.17), 0.17, lambda q: q.box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.05), 0.01).cyl(V(0.0, 0.1, 0.25), 0.02, 0.5, seg=8).box(V(-0.17, 0.085, 0.42), V(0.17, 0.115, 0.45), 0.004).cyl(V(-0.15, 0.1, 0.48), 0.01, 0.1, seg=6).cyl(V(0.15, 0.1, 0.48), 0.01, 0.1, seg=6), p, at=(0, -0.05, 0.17), mc=0)
        d('tower_b', lambda q: q.box(V(-0.15, -0.16, 0.04), V(0.15, 0.05, 0.165), 0.02))
        d('tip', lambda q: [q.blob(V(-0.15 + 0.07 * math.cos(a), 0.1 + 0.07 * math.sin(a), 0.53), (0.026,) * 3, seg=8, rings=6) for a in (0.3, 2.4, 4.5)] + [q.prism([V(0.15, 0.05, 0.54), V(0.15, 0.2, 0.5), V(0.15, 0.2, 0.62)], V(0.008, 0, 0)), q.blob(V(0.15, 0.02, 0.54), (0.012, 0.03, 0.012), seg=6, rings=4)])
        d('beacon', lambda q: q.cyl(V(0.0, 0.1, 0.53), 0.035, 0.07, seg=12).blob(V(0, 0.1, 0.565), (0.035, 0.035, 0.03), seg=12, rings=7))
        scr(p, V(TX + 0.4, YM - 0.36, z), Z, True)
        scr(p, V(TX - 0.3, NF + 0.24, z), Z, min_cx=0.2)
        return
    scr(p, V(TX - 0.28, YM + 0.2, z), Z, True)
    scr(p, V(TX + 0.28, YM + 0.2, z), Z, min_cx=0.25)
    y0, y1 = YM + 0.42, NB + 0.42
    f = Fine()
    f.px.box(V(TX - 0.58, y0, z + 0.007), V(TX + 0.58, y1, z + 0.16), 0)
    f.look(lambda q: [q.box(V(TX - 0.58, y0, z + 0.1), V(TX + 0.58, y1, z + 0.16), 0.012)] + [q.box(V(TX + x - 0.03, y0 + 0.03, z + 0.007), V(TX + x + 0.03, y1 - 0.03, z + 0.11), 0.005) for x in (-0.45, 0, 0.45)])
    h = part('hoist_deck', 'deck', f)
    for x in (-0.3, 0.3):
        anchor(p, V(TX + x, YM + 0.78, z), Z)
    zt = z + 0.16
    decal(deco(h, 'suit_c', K.torus(Shape(), V(TX, (y0 + y1) / 2, zt - 0.006), 0.4, 0.014, seg=36, ring=4)))
    K.text(B, h, 'suit_c', 'H', frame(V(TX, (y0 + y1) / 2 - 0.0, zt), X, Y, Z), 0.34, 0.004, 0.012)
    pts = [V(TX - 0.55, y0 + 0.03, zt + 0.007), V(TX - 0.55, (y0 + y1) / 2, zt + 0.007), V(TX - 0.55, y1 - 0.03, zt + 0.007), V(TX, y1 - 0.03, zt + 0.007), V(TX + 0.55, y1 - 0.03, zt + 0.007), V(TX + 0.55, (y0 + y1) / 2, zt + 0.007), V(TX + 0.55, y0 + 0.03, zt + 0.007)]
    r = railing('hoist_railing', 'hoist', pts, 0.4, w=0.018)
    fr = facing(V(TX, y1 + 0.0, zt + 0.24), Y)
    deco(r, 'white', Shape().box(V(-0.16, -0.13, -0.04), V(0.16, 0.13, -0.004), 0.01, fr))
    scr(r, fr @ V(0, 0, -0.004), Y, True)
    for s in (-1, 1):
        fr = facing(V(TX + s * 0.575, y0 + 0.78, zt + 0.24), X * s)
        deco(r, 'white', Shape().box(V(-0.16, -0.13, -0.03), V(0.16, 0.13, 0.0), 0.01, fr))
        scr(r, fr @ V(0, 0, 0), X * s, min_cx=0.2)
    # a picture for at home, with a gull that wants his sandwich

    def selfie(p, k):
        helmet(p, k)
        deco(p, 'black', Shape().box(V(0.16, -0.32, 0.6) * k, V(0.24, -0.305, 0.74) * k, 0.004))
        deco(p, 'crate', Shape().box(V(-0.23, -0.17, 0.5) * k, V(-0.12, -0.08, 0.545) * k, 0.01))
    folk('technician', 'suit_b', 'navy', V(TX + 0.2, y1 - 0.42, zt + 0.007), 35, 0.62, 'hair_b', 'long', ((-0.17, -0.12, 0.5), (0.18, -0.26, 0.62)), selfie)
    anchor(h, V(TX + 0.2, y1 - 0.42, zt), Z)
    c = V(TX - 0.24, y0 + 0.28, zt + 0.007)
    gull('gull', c, 40, h)
    scr(h, V(TX + 0.36, y0 + 0.17, zt), Z, min_cx=0.1)


def gull(name, c, turn, host, mc=0.0):
    def body(q):
        K.blend(q, [(V(0, 0.02, 0.15), (0.075, 0.13, 0.075)), (V(0, -0.08, 0.24), (0.045, 0.05, 0.06)), (V(0, -0.1, 0.3), (0.05, 0.055, 0.05))], 0.03)
    p, d = thing(name, 'white', c, (0.165, 0.165), 0.24, body, host, turn=turn, mc=mc, at=(0, 0.05, 0.235))
    d('gull', lambda q: [q.blob(V(s * 0.065, 0.06, 0.165), (0.028, 0.14, 0.055), seg=9, rings=6) for s in (-1, 1)])
    d('beak', lambda q: [q.cyl(V(0, -0.17, 0.295), 0.016, 0.07, axis=V(0, -1, -0.15), r2=0.004, seg=7)] + [q.cyl(V(s * 0.03, 0.0, 0.04), 0.008, 0.09, seg=5).box(V(s * 0.03 - 0.02, -0.04, 0), V(s * 0.03 + 0.02, 0.01, 0.008), 0) for s in (-1, 1)])
    d('black', lambda q: [q.blob(V(s * 0.042, -0.125, 0.315), (0.008,) * 3, seg=6, rings=4) for s in (-1, 1)] + [q.blob(V(0, 0.19, 0.15), (0.03, 0.05, 0.014), seg=7, rings=4)])
    return p


# ===================================================================== the rotor =====================================================================
D0 = 0.06                                        # how far the blades' middle lies before HC
ROT = 0.13
CH = K.Curve([(0.3, 0.28), (0.5, 0.29), (0.9, 0.58), (1.4, 0.5), (2.0, 0.37), (2.45, 0.25), (2.62, 0.13), (2.68, 0.05)])
TH = K.Curve([(0.3, 0.14), (0.5, 0.14), (0.9, 0.115), (1.4, 0.088), (2.0, 0.062), (2.45, 0.04), (2.62, 0.024), (2.68, 0.01)])
N_ = -Y


def blade_at(k):
    a = ROT + 2 * PI * k / 3
    er, ec = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a))

    def pt(r, s, side=1, d=0.0):
        """A point on the blade: r from the axis, s from the leading (0) to the trailing edge (1), side 1 front, -1 back."""
        c, t = CH(r)[0], TH(r)[0]
        w = soft((r - 0.45) / 0.45)
        ci = math.sqrt(max(0, 1 - (2 * s - 1) ** 2))
        af = math.sqrt(max(0, 1 - (1 - s / 0.32) ** 2)) if s < 0.32 else 1 - 0.985 * ((s - 0.32) / 0.68) ** 1.55
        h = ci * (1 - w) + af * w
        return HC + er * r + ec * c * (s - 0.5 + 0.16 * w) + N_ * (D0 + side * max(0.001, t * h * (1 if side > 0 else 0.75) - d))

    def surf(side):
        def F(r, s):
            e = 1e-3
            u = pt(min(r + e, 2.68), s, side) - pt(r - e, s, side)
            v = pt(r, min(1, s + e), side) - pt(r, max(0, s - e), side)
            n = u.cross(v).normalized()
            return pt(r, s, side), n if n.dot(N_) * side > 0 else -n
        return F
    return er, ec, pt, surf


def blade(k):
    er, ec, pt, surf = blade_at(k)
    S = [0, 0.02, 0.06, 0.12, 0.2, 0.32, 0.45, 0.6, 0.75, 0.88, 1.0]
    # the spar: a round root, and a box beam with ribs
    f = Fine()
    ro = lambda r, h: [HC + er * r + ec * (h * math.cos(a)) + N_ * (D0 + h * math.sin(a)) for a in (2 * PI * i / 24 for i in range(24))]  # noqa: E731
    fr = frame(HC + N_ * D0, er, ec, er.cross(ec))
    f.look(lambda q: loft(q, [ro(0.2, 0.14), ro(0.45, 0.14), ro(0.62, 0.115), ro(0.7, 0.08)]))
    f.look(lambda q: loft(q, [[HC + er * r + ec * x + N_ * (D0 + d) for x, d in ((-w, -h), (w, -h), (w, h), (-w, h))] for r, w, h in ((0.6, 0.075, 0.075), (1.2, 0.07, 0.066), (1.9, 0.055, 0.042), (2.45, 0.04, 0.022))], False))
    f.px.box(V(0.17, -0.17, -0.14), V(0.56, 0.17, 0.14), 0, fr)
    f.px.box(V(0.55, -0.07, -0.05), V(2.0, 0.07, 0.05), 0, fr)
    p = part('blade_spar', 'spar', f)
    rb = Shape()
    for r in (0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2):
        c, t = CH(r)[0], TH(r)[0]
        rb.prism([pt(r, s, 1, 0.036 * min(1, t / 0.08)) for s in (0.04, 0.12, 0.32, 0.6, 0.92)] + [pt(r, s, -1, 0.036 * min(1, t / 0.08)) for s in (0.92, 0.6, 0.32, 0.12, 0.04)], er * 0.014)
    deco(p, 'foam_core', rb)
    st = Shape()
    for i in range(12):
        a = 2 * PI * i / 12
        st.cyl(HC + er * 0.5 + ec * 0.142 * math.cos(a) + N_ * (D0 + 0.142 * math.sin(a)), 0.011, 0.05, axis=er, seg=6)
    K.torus(st, HC + er * 0.5 + N_ * D0, 0.143, 0.012, axis=er, seg=26, ring=5)
    deco(p, 'steel', st)
    anchor(p, HC + er * 0.33 + N_ * (D0 + 0.14), N_)
    # its shells: two in front, one behind
    for name, side, r0, r1, screws in (('blade_front', 1, 0.6, 1.48, ((0.9, 0),)), ('blade_tip', 1, 1.488, 2.68, ((1.86, 0), (2.4, 0.25))), ('blade_back', -1, 0.6, 2.68, ((1.38, 0),))):
        f = Fine()
        n = round((r1 - r0) / 0.09)
        for q, rs, ss in ((f, [r0 + (r1 - r0) * i / n for i in range(n + 1)], S), (f.px, [r0 + (r1 - r0) * i / 5 for i in range(6)], [0, 0.12, 0.32, 0.6, 1.0])):
            outer = [[pt(r, s, side) for s in ss] for r in rs]
            inner = [[pt(r, s, side, 0.03 * min(1, TH(r)[0] / 0.08)) - (N_ * side * 0.0) for s in ss] for r in rs]
            for o_, i_ in zip(outer, inner):      # keep the edges closed but not flat
                for e in (0, -1):
                    i_[e] = o_[e] - N_ * side * 0.004
            K.slab_into(q.bm, outer, inner)
        w = part(name, 'blade', f)
        F = surf(side)
        for r, mc in screws:
            a, m = F(r, 0.32)
            scr(w, a, m, not mc, mc)
        sk = Shape()
        for a, b in ((2.08, 2.22), (2.38, 2.665)):
            if r1 > 2.6:
                K.skin(sk, F, (a, b), (0.012, 0.985), (4, 10), 0.003)
        if sk.bm.faces:
            decal(deco(w, 'tip', sk))
        else:
            sk.bm.free()
        if side < 0:
            vg = Shape()
            for i in range(9):       # little fins that keep the air on the blade
                a, m = F(0.85 + i * 0.09, 0.55)
                bar(vg, a, a + ec * 0.05 + er * 0.01, 0.006, 0.05, side=er)
            deco(w, 'tower_b', vg)


def rotor():
    f = Fine()
    f.px.cyl(HC + N_ * -0.21, 0.43, 0.24, axis=Y, seg=20)
    f.look(lambda q: K.turned(q, [(0.24, -0.33), (0.4, -0.32), (0.43, -0.28), (0.43, -0.12), (0.38, -0.09)], HC, N_, seg=36))
    h = part('hub', 'iron', f)
    q = Shape()
    for i in range(18):
        a = 2 * PI * i / 18
        q.cyl(HC + V(0.36 * math.cos(a), 0.09, 0.36 * math.sin(a)), 0.018, 0.03, axis=Y, seg=6)
    deco(h, 'steel', q)
    m = Shape()
    for k in range(3):                           # the pitch motors between the blades
        a = ROT + 2 * PI * (k + 0.5) / 3
        c = HC + V(math.sin(a), 0, math.cos(a)) * 0.28
        m.cyl(c + N_ * 0.02, 0.07, 0.22, axis=Y, seg=14)
    deco(h, 'accent', m)
    for k in range(3):
        blade(k)
        er = blade_at(k)[0]
        anchor(h, HC + er * 0.33 + N_ * -0.09, N_)
    f = Fine()
    f.px.cyl(HC + N_ * 0.41, 0.5, 0.4, axis=Y, seg=20)
    pr = [(0.47, -0.32), (0.5, -0.2), (0.505, 0.05), (0.49, 0.2), (0.44, 0.35), (0.35, 0.48), (0.22, 0.57), (0.15, 0.605), (0.05, 0.612)]
    f.look(lambda q: K.turned(q, pr, HC, N_, seg=44))
    s = part('spinner', 'blade', f)
    a = Shape()
    K.torus(a, HC + N_ * 0.28, 0.468, 0.012, axis=Y, seg=44, ring=5)
    for k in range(3):                           # collars where the blades come out
        er = blade_at(k)[0]
        K.torus(a, HC + er * 0.49 + N_ * D0, 0.16, 0.02, axis=er, seg=28, ring=7)
    deco(s, 'accent', a)
    scr(s, HC + N_ * 0.612, N_, True)


# ===================================================================== the crew boat =====================================================================
CO = V(0.08, TY, WT)


def C(x, y, z):
    """On the boat: x from its bow back to the stern, z above the water."""
    return CO + V(x, y, z)


def crewboat():
    w = water_at(1.0)

    def hw(x):
        return 0.19 * min(1, max(0.02, (x + 0.03) / 0.55)) ** 0.6

    def ring(x, yc, g=0.0, top=None):
        h = hw(x) + g
        t = top if top is not None else 0.4 + 0.1 * max(0, 1 - x / 0.8) ** 2
        b = -0.26 + 0.2 * max(0, 1 - x / 0.4) ** 2 - g
        pts = [(-h, t), (-h, 0.12), (-h * 0.86, -0.03), (-h * 0.5, b * 0.75), (0, b), (h * 0.5, b * 0.75), (h * 0.86, -0.03), (h, 0.12), (h, t)]
        return [C(x, yc + y, min(z, t)) for y, z in pts]
    xs = [0.0, 0.05, 0.12, 0.22, 0.35, 0.55, 0.8, 1.2, 1.6, 2.0, 2.5]
    for s in (-1, 1):
        f = Fine()
        f.px.box(C(0.15, s * 0.41 - 0.19, 0.007), C(2.5, s * 0.41 + 0.19, 0.4), 0)
        f.look(lambda q: loft(q, [ring(x, s * 0.41) for x in xs]))  # noqa: B023
        h = part('boat_hull', 'boat', f, bev=0.008, seg=1)
        k = Shape()
        loft(k, [ring(x, s * 0.41, 0.005, 0.03) for x in xs])
        deco(h, 'keel', k)
        deco(h, 'white', loft(Shape(), [[C(x, s * 0.41 + e * (hw(x) + g), z) for e, g, z in ((-1, 0.004, 0.31), (1, 0.004, 0.31), (1, 0.004, 0.34), (-1, 0.004, 0.34))] for x in xs], False))
        for x, mc in ((0.95, 0), (2.1, 0.1)):
            scr(h, C(x, s * 0.6, 0.21), Y * s, not mc, mc)
        anchor(h, C(1.55, s * 0.41, 0.4), Z)
        anchor(w, C(1.5, s * 0.41, 0), Z)
        K.text(B, h, 'white', 'ZEEBENEN', facing(C(1.55, s * 0.601, 0.16), Y * s), 0.1, 0.006, 0.004)
        jet = Shape().cyl(C(2.53, s * 0.41, 0.12), 0.08, 0.1, axis=X, seg=14)
        deco(h, 'iron', jet)
    f = Fine()
    f.px.box(C(0.06, -0.6, 0.407), C(2.5, 0.6, 0.55), 0)
    f.look(lambda q: q.prism([C(x, y, 0.42) for x, y in ((0.1, -0.5), (0.3, -0.6), (2.5, -0.6), (2.5, 0.6), (0.3, 0.6), (0.1, 0.5))], Z * 0.13, 0.015))
    dk = part('boat_deck', 'boat_b', f)
    g = Shape()
    K.skin(g, lambda x, y: (C(x, y, 0.55), Z), (0.2, 0.72), (-0.5, 0.5), (4, 6), 0.003)
    K.skin(g, lambda x, y: (C(x, y, 0.55), Z), (1.72, 2.44), (-0.54, 0.54), (5, 7), 0.003)
    decal(deco(dk, 'deck', g))
    r = Shape()
    for s in (-1, 1):
        r.tube([C(0.32, s * 0.615, 0.48), C(1.4, s * 0.62, 0.48), C(2.5, s * 0.615, 0.48)], [0.035] * 3, seg=7)
    for i in range(7):                           # the fender it pushes against the landing with
        r.cyl(C(0.06, -0.45 + i * 0.15, 0.45), 0.075, 0.13, axis=Y, seg=12)
    deco(dk, 'rubber', r)
    ra = Shape()
    for s in (-1, 1):
        pts = [C(x, s * 0.56, 0.55) for x in (1.72, 2.08, 2.45)]
        for p in pts:
            ra.cyl(p + Z * 0.13, 0.012, 0.26, seg=6)
        for z in (0.13, 0.255):
            ra.tube([p + Z * z for p in pts], [0.011] * 3, seg=6)
    deco(dk, 'steel', ra)
    scr(dk, C(1.86, 0.0, 0.55), Z, True)
    scr(dk, C(0.32, 0.0, 0.55), Z, min_cx=0.2)
    # the wheelhouse
    x0, x1, yw, z0 = 0.78, 1.66, 0.47, 0.557
    f = Fine()
    f.px.box(C(x0, -yw, z0), C(x1, yw, z0 + 0.15), 0)
    for a, b, c, d in ((x0, x0 + 0.05, -yw, yw), (x1 - 0.05, x1, -yw, yw), (x0 + 0.049, x1 - 0.049, -yw, -yw + 0.05), (x0 + 0.049, x1 - 0.049, yw - 0.05, yw)):
        f.px.box(C(a, c, z0 + 0.149), C(b, d, z0 + 0.4), 0)
        f.look(lambda q: q.box(C(a, c, z0), C(b, d, z0 + 0.4), 0.0))  # noqa: B023
    f.look(lambda q: q.box(C(x0 + 0.02, -yw + 0.02, z0), C(x1 - 0.02, yw - 0.02, z0 + 0.15), 0))
    cb = part('wheelhouse', 'boat_b', f)
    anchor(dk, C(1.5, 0.22, 0.55), Z)
    anchor(dk, C(0.98, -0.22, 0.55), Z)
    band = Shape()
    for s in (-1, 1):
        K.skin(band, lambda x, z: (C(x, s * yw, z), Y * s), (x0, x1), (z0 + 0.05, z0 + 0.16), (4, 1), 0.004)  # noqa: B023
        scr(cb, C(1.22, s * yw, z0 + 0.25), Y * s, True)
    decal(deco(cb, 'boat', band))
    deco(cb, 'accent', Shape().box(C(x1, 0.02, z0 + 0.02), C(x1 + 0.02, 0.32, z0 + 0.4), 0.008))
    # the skipper at the wheel
    c = C(1.3, 0.05, z0 + 0.157)

    def seat(q):
        q.box(V(-0.12, -0.05, 0.1), V(0.12, 0.15, 0.15), 0.02).box(V(-0.12, 0.13, 0.12), V(0.12, 0.18, 0.4), 0.02).cyl(V(0, 0.05, 0.05), 0.05, 0.1, seg=12)
    p, d = thing('skipper', 'navy', c, (0.17, 0.17), 0.45, seat, cb, turn=-90, at=(0, 0.02, 0.5))
    up = K.human(B, p, at_(c + Z * 0.15 , -90, 0.84), 'navy', trousers='navy', hair='grey', arms=((-0.1, -0.24, 0.16), (0.1, -0.24, 0.16)))
    deco(p, 'grey', place(Shape().blob(V(0, -0.06, 0.355), (0.06, 0.045, 0.05), seg=10, rings=7), up))
    deco(p, 'white', place(Shape().cyl(V(0, 0.0, 0.485), 0.085, 0.05, seg=16), up))
    d('wood_b', lambda q: q.box(V(-0.24, -0.42, 0), V(0.24, -0.3, 0.24), 0.015))
    d('screen', lambda q: [q.box(V(x - 0.06, -0.33, 0.26), V(x + 0.06, -0.32, 0.35), 0.003) for x in (-0.15, 0.15)], True)
    d('black', lambda q: [K.torus(q, V(0, -0.27, 0.27), 0.07, 0.012, axis=V(0, 1, 0.5), seg=18, ring=5)] + [q.box(V(x - 0.07, -0.345, 0.24), V(x + 0.07, -0.33, 0.36), 0.004) for x in (-0.15, 0.15)])
    # the windows and the roof
    zr = z0 + 0.4
    f = Fine()
    f.px.box(C(x0 - 0.08, -yw - 0.04, zr + 0.42), C(x1 + 0.06, yw + 0.04, zr + 0.5), 0)

    def top(q):
        q.box(C(x0 - 0.1, -yw - 0.04, zr + 0.42), C(x1 + 0.06, yw + 0.04, zr + 0.5), 0.025)
        for s in (-1, 1):
            for x, k in ((x0 + 0.02, -0.09), (1.22, 0.0), (x1 - 0.03, 0)):
                q.prism([C(x - 0.025, s * (yw - 0.022) - 0.02, zr + 0.005), C(x + 0.025, s * (yw - 0.022) - 0.02, zr + 0.005), C(x + 0.025 + k, s * (yw - 0.022) - 0.02, zr + 0.43), C(x - 0.025 + k, s * (yw - 0.022) - 0.02, zr + 0.43)], Y * 0.04)
        q.prism([C(x0 - 0.005, -0.02, zr + 0.005), C(x0 + 0.045, -0.02, zr + 0.005), C(x0 - 0.045, -0.02, zr + 0.43), C(x0 - 0.095, -0.02, zr + 0.43)], Y * 0.04)
    f.look(top)
    t = part('wheelhouse_roof', 'boat_b', f)
    gl = Shape()
    for s in (-1, 1):
        gl.prism([C(x0 + 0.02, s * (yw - 0.022), zr), C(x1 - 0.02, s * (yw - 0.022), zr), C(x1 - 0.02, s * (yw - 0.022), zr + 0.42), C(x0 - 0.07, s * (yw - 0.022), zr + 0.42)], Y * 0.01)
    gl.prism([C(x0 + 0.02, -yw + 0.04, zr), C(x0 + 0.02, yw - 0.04, zr), C(x0 - 0.07, yw - 0.04, zr + 0.42), C(x0 - 0.07, -yw + 0.04, zr + 0.42)], X * 0.01)
    gl.box(C(x1 - 0.03, -yw + 0.04, zr), C(x1 - 0.02, yw - 0.04, zr + 0.42), 0)
    decal(deco(t, 'glass', gl))
    for x, y, mc in ((0.92, 0.26, 0), (0.92, -0.28, 0.25)):
        scr(t, C(x, y, zr + 0.5), Z, not mc, mc)
    c = C(1.42, 0.0, zr + 0.507)
    p, d = thing('radar_mast', 'steel', c, (0.17, 0.2), 0.16, lambda q: q.box(V(-0.16, -0.19, 0), V(0.16, 0.19, 0.04), 0.01).tube([V(0, -0.17, 0.03), V(0.03, 0, 0.34)], [0.018, 0.016], seg=7).tube([V(0, 0.17, 0.03), V(0.03, 0, 0.34)], [0.018, 0.016], seg=7).cyl(V(0.03, 0, 0.5), 0.012, 0.4, seg=6).box(V(-0.12, -0.14, 0.04), V(0.0, 0.14, 0.16), 0.015), t, at=(-0.05, 0, 0.16))
    d('white', lambda q: q.box(V(-0.0, -0.18, 0.36), V(0.06, 0.18, 0.4), 0.015).cyl(V(0.03, 0, 0.35), 0.035, 0.05, seg=10))
    d('beacon', lambda q: q.blob(V(0.03, 0, 0.71), (0.025, 0.025, 0.03), seg=9, rings=6))
    fl = [[V(0.05 + 0.27 * i / 6, 0.015 * math.sin(i * 1.3), 0.68 - 0.17 * j) for j in range(2)] for i in range(7)]
    for m, a, b in (('flag', 0, 1 / 3), ('white', 1 / 3, 2 / 3), ('flag_b', 2 / 3, 1)):
        d(m, lambda q: K.sheet(q, [[r[0].lerp(r[1], u) for u in (a, b)] for r in fl], 0.006), True)  # noqa: B023
    # on deck: spare parts, a life raft, the deckhand, the ship's dog, and who has to climb up
    c = C(2.24, -0.33, 0.557)
    p, d = thing('pallet', 'crate', c, (0.2, 0.18), 0.41, lambda q: [q.box(V(-0.19, -0.17, 0.05 + i * 0.09), V(0.19, 0.17, 0.05 + i * 0.09 + 0.082), 0.005) for i in range(4)] + [q.box(V(-0.2, y - 0.03, 0), V(0.2, y + 0.03, 0.045), 0) for y in (-0.13, 0, 0.13)], dk)
    d('crate_b', lambda q: [q.box(V(x - 0.02, -0.178, 0.04), V(x + 0.02, 0.178, 0.415), 0.003) for x in (-0.14, 0.14)])
    c = C(1.88, -0.4, 0.557)
    p, d = thing('life_raft', 'white', c, (0.165, 0.165), 0.24, lambda q: q.cyl(V(0, 0, 0.13), 0.115, 0.36, axis=Y, seg=18, bev=0.02).box(V(-0.1, -0.14, 0), V(0.1, -0.09, 0.08), 0).box(V(-0.1, 0.09, 0), V(0.1, 0.14, 0.08), 0), dk, mc=0.3, at=(0, 0, 0.245))
    d('tip', lambda q: [K.torus(q, V(0, y, 0.13), 0.117, 0.008, axis=Y, seg=20, ring=4) for y in (-0.1, 0.1)])

    def vest(p, k):
        deco(p, 'boat', Shape().blob(V(0, -0.02, 0.4) * k, (0.128 * k, 0.098 * k, 0.11 * k), seg=14, rings=8))
        deco(p, 'red', Shape().blob(V(0, 0.01, 0.7) * k, (0.09 * k, 0.088 * k, 0.055 * k), seg=12, rings=7).blob(V(0, 0.02, 0.76) * k, (0.022 * k,) * 3, seg=7, rings=5))
        deco(p, 'rubber', Shape().tube([V(-0.18, -0.1, 0.36) * k, V(-0.2, -0.13, 0.2) * k, V(-0.24, -0.1, 0.03) * k], [0.012] * 3, seg=6))
    folk('deckhand', 'navy', 'navy', C(2.28, 0.32, 0.557), 60, 0.6, 'hair_b', 'long', ((-0.18, -0.1, 0.38), (0.17, -0.05, 0.4)), vest)
    anchor(dk, C(2.28, 0.32, 0.55), Z)
    c = C(1.88, 0.36, 0.557)
    p, d = thing('ships_dog', 'dog', c, (0.165, 0.165), 0.24, lambda q: K.blend(q, [(V(0, 0.03, 0.14), (0.07, 0.12, 0.07)), (V(0, -0.1, 0.22), (0.05, 0.055, 0.07)), (V(0, -0.13, 0.3), (0.058, 0.062, 0.055)), (V(0, -0.19, 0.285), (0.032, 0.04, 0.026)), (V(0, 0.16, 0.22), (0.02, 0.025, 0.07))], 0.03) and [q.cyl(V(x, y, 0.05), 0.022, 0.11, seg=7) for x in (-0.04, 0.04) for y in (-0.07, 0.11)], dk, turn=25, mc=0.15, at=(0, 0.04, 0.235))
    d('boat', lambda q: q.blob(V(0, 0.03, 0.15), (0.078, 0.09, 0.076), seg=12, rings=8))
    d('black', lambda q: [q.blob(V(s * 0.03, -0.175, 0.318), (0.008,) * 3, seg=6, rings=4).blob(V(s * 0.06, -0.12, 0.29), (0.014, 0.03, 0.045), seg=7, rings=5) for s in (-1, 1)] and q.blob(V(0, -0.232, 0.292), (0.012,) * 3, seg=6, rings=4))

    def pack(p, k):
        helmet(p, k)
        deco(p, 'case', Shape().box(V(-0.09, 0.08, 0.24) * k, V(0.09, 0.19, 0.5) * k, 0.02))
    folk('technician', 'suit', 'navy', C(0.5, 0.33, 0.557), -90, 0.62, 'hair', 'short', ((-0.17, -0.12, 0.44), (0.15, -0.2, 0.5)), pack)
    anchor(dk, C(0.5, 0.33, 0.55), Z)
    c = C(0.52, -0.33, 0.557)
    p, d = thing('toolbox', 'tip', c, (0.18, 0.165), 0.2, lambda q: q.box(V(-0.18, -0.1, 0), V(0.18, 0.1, 0.17), 0.015).tube([V(-0.09, 0, 0.17), V(-0.09, 0, 0.21), V(0.09, 0, 0.21), V(0.09, 0, 0.17)], [0.01] * 4, seg=5), dk, turn=20, mc=0.25)
    d('steel', lambda q: q.box(V(-0.183, -0.103, 0.1), V(0.183, 0.103, 0.112), 0))


# ===================================================================== who else is at sea =====================================================================
def quixote():
    """Don Quixote and Sancho Panza have found a giant of the right size."""
    c = V(1.45, -2.12, WT + 0.007)
    turn = -122
    L, bw, dp = 0.86, 0.32, 0.26
    sec = lambda a: max(0.03, 1 - abs(a) ** 2.6)  # noqa: E731
    skin = lambda a, b, d=0.0: V((bw - d) * sec(a) ** 0.8 * math.cos(b), a * (L - d), 0.24 + 0.12 * abs(a) ** 3 + (dp - d) * (0.5 + 0.5 * sec(a)) * math.sin(b))  # noqa: E731
    p, d = thing('rowing_boat', 'wood', c, (0.27, 0.74), 0.17, lambda q: K.shell(q, lambda a, b: skin(a, b), lambda a, b: skin(a, b, 0.022), (-1, 1), (-PI, 0), (22, 10)), water_at(c.x), turn=turn, more=())
    d('gunwale', lambda q: [q.tube([skin(-1 + 2 * k / 18, b) for k in range(19)], [0.02] * 19, seg=6) for b in (0.0, -PI)])
    d('wood_b', lambda q: [q.box(V(-0.26 * k, y - 0.09, 0.14), V(0.26 * k, y + 0.09, 0.17), 0.006) for y, k in ((-0.4, 0.9), (0, 1), (0.4, 0.9))])
    g = at_(c, turn)

    def knight(p, k):
        deco(p, 'armour', Shape().blob(V(0, -0.015, 0.4) * k, (0.12 * k, 0.1 * k, 0.12 * k), seg=14, rings=9).blob(V(-0.13, 0, 0.48) * k, (0.05 * k,) * 3, seg=9, rings=6).blob(V(0.13, 0, 0.48) * k, (0.05 * k,) * 3, seg=9, rings=6))
        deco(p, 'gold', Shape().cyl(V(0, -0.01, 0.7) * k, 0.125 * k, 0.012 * k, seg=18).blob(V(0, 0, 0.7) * k, (0.085 * k, 0.085 * k, 0.05 * k), seg=14, rings=8))
        deco(p, 'grey', Shape().cyl(V(0, -0.075, 0.545) * k, 0.03 * k, 0.09 * k, axis=V(0, 0.25, 1), r2=0.04 * k, seg=7).tube([V(-0.06, -0.09, 0.595) * k, V(0, -0.095, 0.605) * k, V(0.06, -0.09, 0.595) * k], [0.006 * k, 0.014 * k, 0.006 * k], seg=5))
        a, b = V(0.24, 0.32, 0.3) * k, V(0.17, -1.25, 0.98) * k
        deco(p, 'wood', Shape().tube([a, a.lerp(b, 0.92)], [0.02, 0.013], seg=8))
        deco(p, 'armour', Shape().cyl(a.lerp(b, 0.955), 0.024, 0.13, axis=b - a, r2=0.002, seg=8).cyl(a.lerp(b, 0.28), 0.055, 0.05, axis=b - a, r2=0.02, seg=12))
        t = a.lerp(b, 0.86)
        deco(p, 'red', Shape().prism([t, t + V(0, 0.02, -0.13) * k, t + V(0, 0.2, -0.1) * k], V(0.006, 0, 0)))
        deco(p, 'red', Shape().cyl(V(-0.2, -0.12, 0.4) * k, 0.12 * k, 0.02, axis=V(-0.5, -1, 0), seg=20))
        deco(p, 'gold', Shape().cyl(V(-0.207, -0.134, 0.4) * k, 0.03 * k, 0.02, axis=V(-0.5, -1, 0), seg=10))
    folk('don_quixote', 'armour', 'navy', g @ V(0, -0.37, 0.177), turn, 0.8, 'grey', 'short', ((-0.17, -0.08, 0.4), (0.19, -0.06, 0.43)), knight)
    anchor(p, g @ V(0, -0.37, 0.17), Z)
    # Sancho rows, with his back to it all
    s = g @ V(0, 0.34, 0.177)
    q, e = thing('sancho', 'wood_b', s, (0.19, 0.17), 0.5, lambda q: q.box(V(-0.1, -0.08, 0), V(0.1, 0.1, 0.05), 0.01), p, turn=turn, at=(0, 0, 0.62))
    up = K.human(B, q, at_(s + Z * 0.06, turn, 1.02), 'suit_c', legs='out', trousers='wood_b', hair='hair', arms=((-0.17, -0.2, 0.18), (0.17, -0.2, 0.18)))
    deco(q, 'suit_c', place(Shape().blob(V(0, -0.02, 0.13), (0.15, 0.13, 0.14), seg=14, rings=9), up))
    deco(q, 'wood', place(Shape().cyl(V(0, 0.0, 0.455), 0.14, 0.014, seg=18).blob(V(0, 0, 0.47), (0.08, 0.08, 0.06), seg=12, rings=7), up))
    o = Shape()
    for a in (-1, 1):
        h, w = g @ V(a * 0.17, 0.13, 0.42), g @ V(a * 0.78, 0.02, 0.0)
        o.tube([h, h.lerp(w, 0.8)], [0.014, 0.014], seg=6)
        bar(o, h.lerp(w, 0.78), h.lerp(w, 1.05), 0.075, 0.012, side=g.to_3x3() @ Y)
    deco(q, 'crate', o)


def buoy():
    c = V(-2.05, -2.0, WT + 0.007)
    f = Fine()
    f.px.cyl(c + Z * 0.09, 0.52, 0.18, seg=16)
    f.look(lambda q: K.turned(q, [(0.35, -0.2), (0.46, -0.12), (0.52, 0.0), (0.52, 0.12), (0.47, 0.18), (0.02, 0.18)], c, seg=32))
    p = part('buoy', 'tp', f)
    deco(p, 'black', K.torus(Shape(), c + Z * 0.05, 0.525, 0.022, seg=32, ring=7))
    anchor(water_at(c.x), c - Z * 0.007, Z)
    b = c + V(-0.16, 0.18, 0.187)

    def mast(q):
        q.box(V(-0.165, -0.165, 0), V(0.165, 0.165, 0.03), 0.008)
        for a in range(4):
            d = V(math.cos(a * PI / 2 + PI / 4), math.sin(a * PI / 2 + PI / 4), 0)
            q.tube([d * 0.18, d * 0.07 + Z * 0.62], [0.018, 0.014], seg=6)
        for z, r in ((0.2, 0.14), (0.4, 0.105), (0.62, 0.07)):
            K.torus(q, V(0, 0, z), r, 0.01, seg=20, ring=5)
        q.cyl(V(0, 0, 0.63), 0.1, 0.02, seg=16)
    m, d = thing('buoy_light', 'tp', b, (0.17, 0.17), 0.8, mast, p, at=(0, 0, 0.83))
    d('beacon', lambda q: q.cyl(V(0, 0, 0.7), 0.05, 0.12, seg=14))
    d('black', lambda q: q.cyl(V(0, 0, 0.775), 0.06, 0.03, seg=14).cyl(V(0, 0, 0.81), 0.05, 0.04, r2=0.02, seg=12))
    d('white', lambda q: q.box(V(-0.11, -0.12, 0.24), V(0.11, -0.105, 0.38), 0.006))
    decal(deco(m, 'black', K.letters(Shape(), 'N7', facing(b + V(0, -0.121, 0.31), -Y), 0.09, 0.006, 0.003)))
    # a seal in the sun
    s = c + V(0.14, -0.24, 0.187)

    def seal(q):
        K.blend(q, [(V(0.1, 0.02, 0.1), (0.17, 0.12, 0.1)), (V(-0.1, 0, 0.14), (0.13, 0.11, 0.11)), (V(-0.21, -0.02, 0.24), (0.075, 0.075, 0.08)), (V(-0.26, -0.05, 0.225), (0.045, 0.05, 0.035)), (V(0.29, 0.03, 0.08), (0.08, 0.05, 0.04)), (V(0.38, 0.05, 0.12), (0.05, 0.075, 0.025))], 0.035)
        for t in (-1, 1):
            q.blob(V(-0.1, t * 0.13, 0.03), (0.05, 0.06, 0.02), seg=8, rings=5)
    p2, d = thing('seal', 'seal', s, (0.26, 0.165), 0.24, seal, p, turn=-28, at=(0.04, 0, 0.215))
    d('seal_b', lambda q: q.blob(V(-0.13, -0.02, 0.1), (0.1, 0.1, 0.075), seg=12, rings=8).blob(V(-0.285, -0.055, 0.215), (0.028, 0.04, 0.022), seg=8, rings=6))
    d('black', lambda q: [q.blob(V(-0.265 + 0.02 * t, -0.03 + t * 0.045, 0.27), (0.012,) * 3, seg=7, rings=5) for t in (-1, 1)] + [q.blob(V(-0.308, -0.065, 0.232), (0.011,) * 3, seg=6, rings=4)])
    # a porpoise on its way past
    c = V(1.75, 1.72, WT + 0.007)

    def porpoise(q):
        rs = [(-0.46, 0.0, 0.02), (-0.4, 0.07, 0.05), (-0.28, 0.17, 0.09), (-0.1, 0.24, 0.115), (0.08, 0.22, 0.11), (0.24, 0.13, 0.08), (0.38, 0.0, 0.05), (0.48, -0.1, 0.02)]
        loft(q, [[V(x, r * math.cos(a), z + r * math.sin(a)) for a in (2 * PI * i / 14 for i in range(14))] for x, z, r in rs])
        q.prism([V(-0.06, -0.008, 0.33), V(0.1, -0.008, 0.31), V(0.1, -0.008, 0.45)], V(0, 0.016, 0))
        for t in (-1, 1):
            q.blob(V(-0.22, t * 0.11, 0.12), (0.075, 0.05, 0.015), seg=8, rings=5)
    p, d = thing('porpoise', 'porpoise', c, (0.3, 0.17), 0.33, porpoise, water_at(c.x), turn=12, at=(-0.17, 0, 0.32), n=(-0.3, 0, 1))
    d('black', lambda q: [q.blob(V(-0.36, t * 0.062, 0.125), (0.01,) * 3, seg=6, rings=4) for t in (-1, 1)])
    d('foam', lambda q: [K.torus(q, V(x, 0, 0.0), 0.12, 0.014, seg=20, ring=5) for x in (-0.44, 0.42)], True)


# ===================================================================== build =====================================================================
seabed()
pile()
sea()
wreck()
divers()
foundation()
platform()
tower()
nacelle()
rotor()
crewboat()
quixote()
buoy()
B.join()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.6, edge=0.12, grime=0.08, base=0.96, grain={'wreck': ((2, 8, 8), 0.28), 'crate': ((3, 8, 8), 0.2), 'wood': ((5, 5, 5), 0.18), 'sand': ((1.4, 1.4, 6), 0.14), 'rock': ((1.4, 1.4, 6), 0.22), 'tp': ((3, 3, 0.6), 0.08), 'tower': ((3, 3, 0.4), 0.05)})
B.save(ROOT, 'windturbine')
