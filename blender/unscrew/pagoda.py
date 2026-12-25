"""The pagoda for Unscrew's realism mode. It takes the place of the 3D view's pagoda (genPagoda): a Japanese pagoda of five storeys,
vermilion and white under grey tiles, in its temple garden in spring.

Nothing is static: rock, soil and pond come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/pagoda.blend and exports games/unscrew/real/pagoda.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/pagoda.py   (docs/UNSCREW-BLENDER.md)

What's inside: a great Buddha on the ground floor, then a tea ceremony, a calligrapher among his scrolls, a monk who overslept, and
the bell. And in a cave under the garden the dragon who lives in the pond in summer, asleep round its pearl.

No deadlocks, because every screw points up, away from the pagoda, or down where nothing is below it:
  * every storey is a floor with a balcony, four walls and the four sides of a roof. A roof hides its anchors under the floor above, a
    floor waits for what stands on it, and that waits for the floor above: the pagoda empties from the top down;
  * walls, railings and the edges of the floors point outwards, over the roof below;
  * what stands on something hides its anchors: people > garden > soil > bedrock, and pagoda > stone platform > garden.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, at_, bar, bx, decal, facing, frame, place, sb  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(607)
PI = math.pi
D2R = PI / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'verm': ('#d8432c', 0.5), 'verm_b': ('#b83422', 0.55), 'plaster': ('#fbf5e8', 0.85), 'under': ('#f3e7d2', 0.9), 'tile': ('#56636f', 0.6, 0.1), 'tile_b': ('#6d7a86', 0.55, 0.1), 'tile_c': ('#414c57', 0.6, 0.1),
    'gold': ('#f2bf45', 0.28, 0.6), 'green': ('#2f7d62', 0.6), 'door': ('#8f2a20', 0.55), 'paper': ('#fff0c8', 0.7, 0, 0.55), 'floor': ('#c99a62', 0.75), 'floor_b': ('#a87c4a', 0.8), 'tatami': ('#cfc98a', 0.95), 'dark': ('#3a2c28', 0.8),
    'stone': ('#b9b5aa', 0.92), 'stone_b': ('#a29e94', 0.92), 'trim': ('#d5d1c6', 0.9), 'rock': ('#7f7a74', 0.95), 'rock_b': ('#98928a', 0.95), 'rock_c': ('#66615c', 0.95), 'moss': ('#7f9a4a', 0.95), 'gravel': ('#ece5d6', 0.95), 'gravel_b': ('#d3cab8', 0.95),
    'soil': ('#8a6547', 0.95), 'soil_b': ('#75533a', 0.95), 'soil_c': ('#a17a56', 0.95), 'grass': ('#86b25a', 0.95), 'grass_b': ('#6a9644', 0.95), 'grass_c': ('#a5c871', 0.95), 'bloom': ('#ffffff', 0.7), 'bloom_b': ('#f6a8c4', 0.7),
    'water': ('#3f9aa0', 0.06, 0, 0, 0.58), 'foam': ('#eef9f8', 0.6), 'lily': ('#5f9f54', 0.8), 'koi': ('#f2732e', 0.45), 'koi_b': ('#fdf8f0', 0.45),
    'blossom': ('#f7b3cb', 0.85), 'blossom_b': ('#fde0ea', 0.85), 'blossom_c': ('#ea8bb0', 0.85), 'bark': ('#6b5040', 0.95), 'pine': ('#3f7a52', 0.9), 'pine_b': ('#5b9a5f', 0.9), 'bamboo': ('#8fb84a', 0.6), 'bamboo_b': ('#6f9a3c', 0.85),
    'skin': ('#eeba92', 0.7), 'hair': ('#2b2422', 0.85), 'grey': ('#e8e4dc', 0.95), 'black': ('#23242a', 0.55), 'white': ('#fdfbf5', 0.6), 'robe': ('#f08a2c', 0.85), 'robe_b': ('#b5521f', 0.85), 'kimono': ('#5a7fc4', 0.8), 'kimono_b': ('#e06a92', 0.8), 'kimono_c': ('#4f9a86', 0.8), 'obi': ('#f4cf5c', 0.8), 'navy': ('#2f3a5c', 0.9), 'red': ('#d23a32', 0.75),
    'denim': ('#4a6a94', 0.9), 'shirt': ('#f2c43c', 0.85), 'pack': ('#3f8f80', 0.8), 'wood': ('#b98853', 0.8), 'wood_b': ('#8c6238', 0.85), 'iron': ('#4a4f57', 0.5, 0.45), 'bronze': ('#7d8f6a', 0.45, 0.45), 'lamp': ('#ffd98a', 0.45, 0, 1.1), 'fire': ('#ffa23a', 0.5, 0, 1.4), 'tea': ('#8fb04a', 0.6), 'fruit': ('#f59a2e', 0.6), 'quilt': ('#6a8fc0', 0.9),
    'dragon': ('#3fa58a', 0.45), 'dragon_c': ('#6fc9a6', 0.4), 'mane': ('#e8573a', 0.75), 'horn': ('#f6e8c4', 0.55), 'pearl': ('#dff4ff', 0.2, 0, 0.7), 'fox': ('#fcfaf4', 0.7), 'tanuki': ('#9a7550', 0.9), 'tanuki_b': ('#5b4334', 0.9), 'cat': ('#e39a4c', 0.9),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    k.setdefault('gap', 0.007)
    return K.thing(B, *a, **k)


# ===================================================================== the plan =====================================================================
# -y is the front: the path from the torii to the steps. The pond lies on the left, the raked gravel on the right.
GX0, GX1, GY0, GY1 = -3.3, 3.4, -3.6, 2.95
XS, YS = -0.75, -1.0                             # where the soil is cut; the pond is the quarter in front on the left
G0, G1, S0, GR, TU, GT = 0.2, 0.42, 0.427, 1.21, 1.217, 1.5    # rock, soil, turf
WB, WT = 0.82, 1.34                              # the pond: its bed and its surface
C = V(0.2, 0.9, 0)                               # the middle of the pagoda
PB, F0 = 1.72, 1.92                              # the stone platform: half its width, and its top
PITCH = (1.38, 1.14, 1.09, 1.04, 1.0)
F = [F0 + 0.007 + sum(PITCH[:k]) for k in range(6)]     # the underside of every floor, and of the top roof
W = (1.15, 1.03, 0.92, 0.81, 0.7)                # half the width of the storeys
E = (1.84, 1.68, 1.53, 1.38, 1.25)                 # half the width of the roofs
FT = 0.18                                        # how thick a floor is
DROP = 0.31                                      # from the inside of a roof to its eaves
RT = 0.42                                        # how far the top roof rises over F[5]
e_ = 0.004
SIDES = [(-Y, X), (X, Y), (Y, -X), (-X, -Y)]     # outwards, and to the right as you look at it: front, right, back, left


def at(s, r, x, z):
    n, t = SIDES[s]
    return V(C.x, C.y, z) + n * r + t * x


def spline(pts, n=6):
    """A smooth line through pts (each a tuple of any length)."""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)))
    return out + [tuple(pts[-1])]


# ===================================================================== rock, soil and garden =====================================================================
SOIL, TURF = {}, {}


def tussocks(t, a, b, c, d, z, skip=None, edges=()):
    """Long grass and flowers on a piece of the garden, and blades hanging over its cut edges."""
    g1, g2, g3, f1, f2 = (Shape() for _ in range(5))

    def spots(n):
        ps = [V(RND.uniform(a + 0.06, b - 0.06), RND.uniform(c + 0.06, d - 0.06), z) for _ in range(n)]
        return [p for p in ps if not (skip and skip(p.x, p.y)) and max(abs(p.x - C.x), abs(p.y - C.y)) > PB + 0.06]
    n = round((b - a) * (d - c) * 5)
    K.tufts(g1, spots(n), RND, (0.05, 0.11))
    K.tufts(g2, spots(n), RND, (0.05, 0.12))
    for o, ex, ln, m in edges:
        for _ in range(round(ln * 16)):
            q = o + ex * RND.uniform(0.02, ln - 0.02) - m * 0.012
            s = ex * 0.016
            g3.bm.faces.new([g3.bm.verts.new(v) for v in (q - s, q + s, q + m * 0.045 - Z * RND.uniform(0.03, 0.1) + ex * RND.uniform(-0.02, 0.02))])
    for k, p in enumerate(spots(round(n * 0.5))):
        for r in range(5):
            q = r * PI * 0.4
            v = V(math.cos(q), math.sin(q), 0)
            K.leaf((f1, f2)[k % 3 == 0], p + v * 0.02 + Z * 0.045, v * 0.02 + Z * 0.006, V(-v.y, v.x, 0) * 0.012)
    for m, q in (('grass_b', g1), ('grass_c', g2), ('grass_b', g3), ('bloom', f1), ('bloom_b', f2)):
        if q.bm.faces:
            decal(deco(t, m, q))
        else:
            q.bm.free()


def ground():
    for i, (x0, x1) in enumerate(((GX0, XS - e_), (XS + e_, GX1))):
        for j, (y0, y1) in enumerate(((GY0, YS - e_), (YS + e_, GY1))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            yo = y0 if j == 0 else y1
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            r = part('bedrock', 'rock', bx(x0, x1, y0, y1, G0, G1, 0.8), bev=0.03)
            for a, b, mc in ((xm + 0.8, ym + 0.8, 0), (xm - 0.8, ym - 0.7, 0), (xm + 0.7, ym - 0.9, 0.5)):
                scr(r, V(a, b, G0), -Z, not mc, mc)
            anchor(r, V(xm + sx * 0.5, ym, G1), Z)
            if (i, j) == (0, 0):
                continue
            if (i, j) == (1, 0):      # the dragon's cave
                f = Fine()
                K.hollow(f, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0, S0, GR, 1.45, 3.85, 0.48, 1.1, 1.1, 0.05)
            else:
                f = bx(x0, x1, y0, y1, S0, GR, 0.7)
            s = part('soil', 'soil', f)
            SOIL[i, j] = s
            K.soil_face(B, s, V(x0, yo, 0), X, x1 - x0, Y * sy, S0, GR, RND, (lambda u, z: 1.25 < u < 4.05) if (i, j) == (1, 0) else None)
            K.soil_face(B, s, V(GX0 if i == 0 else GX1, y0, 0), Y, y1 - y0, X * sx, S0, GR, RND)
            scr(s, V(GX0 if i == 0 else GX1, ym, 0.8), X * sx, True)
            scr(s, V(GX0 if i == 0 else GX1, ym + 1.0, 0.8), X * sx, min_cx=0.3)
            scr(s, V(x0 + 0.5, yo, 0.8), Y * sy, True)
            if j:
                scr(s, V(x1 - 0.5, yo, 0.8), Y * sy, min_cx=0.2)
            anchor(s, V(xm + 0.3, ym + sy * 0.6, GR), Z)
    # the turf: in front the path and the raked gravel, behind it left and right
    for x0, x1, y0, y1 in ((XS, 1.2, GY0, YS), (1.2, GX1, GY0, YS), (GX0, 0.2, YS, GY1), (0.2, GX1, YS, GY1)):
        a, b, c, d = x0 + (e_ if x0 > GX0 else 0), x1 - (e_ if x1 < GX1 else 0), y0 + (e_ if y0 > GY0 else 0), y1 - (e_ if y1 < GY1 else 0)
        t = part('turf', 'grass', bx(a, b, c, d, TU, GT, 0.35), bev=0.025)
        TURF[x0, y0] = t
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        eg = []
        if y0 == GY0:
            scr(t, V(xm + 0.35, GY0, 1.35), -Y, True)
            scr(t, V(xm - 0.5, GY0, 1.35), -Y, min_cx=0.2)
            eg.append((V(a, c, GT), X, b - a, -Y))
        else:
            scr(t, V(xm - 0.3, GY1, 1.35), Y, True)
            scr(t, V(xm + 0.7, GY1, 1.35), Y, min_cx=0.2)
            eg.append((V(a, d, GT), X, b - a, Y))
        if x1 == GX1 or x0 == GX0:
            sx = 1 if x1 == GX1 else -1
            scr(t, V(x1 if sx > 0 else x0, ym + 0.3, 1.35), X * sx, min_cx=0.1)
            eg.append((V(b if sx > 0 else a, c, GT), Y, d - c, X * sx))
        tussocks(t, a, b, c, d, GT, lambda x, y: (abs(x - C.x) < 0.5 and y < YS) or (x > 1.3 and -3.45 < y < -1.45), eg)
    # stepping stones from the torii to the steps, one of them loose
    q, q2 = Shape(), Shape()
    for k in range(8):
        y = GY0 + 0.2 + k * 0.3
        if y > -1.45:
            break
        for x, w in ((-0.2, 0.17), (0.2, 0.17)):
            r = V(C.x + x + 0.03 * math.sin(k * 2.1 + x * 9), y + 0.02 * math.cos(k * 3 + x * 7), GT)
            pts = [r + V(w * (1 + 0.1 * math.sin(i * 2.3 + k)) * math.cos(i * PI / 4.5 + 0.2), 0.125 * math.sin(i * PI / 4.5 + 0.2), 0) for i in range(9)]
            (q if (k + (x > 0)) % 3 else q2).prism(pts, Z * 0.022, 0.008)
    deco(TURF[XS, GY0], 'stone', q)
    deco(TURF[XS, GY0], 'trim', q2)


def fish(q, c, a, k, tail=True):
    g = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(k, 4)
    q.blob(V(0, 0, 0), (1, 1, 1), seg=10, rings=7, shape=lambda v: g @ V(v.x * 0.15, v.y * 0.045 * (1 - 0.35 * v.x), v.z * 0.05))
    r = g.to_3x3()
    q.prism([g @ V(*p) for p in ((-0.12, 0, -0.004), (-0.25, 0.05, -0.004), (-0.21, 0, -0.004), (-0.24, -0.05, -0.004))], r @ Z * 0.01)
    for s in (-1, 1):
        q.prism([g @ V(*p) for p in ((0.06, s * 0.03, -0.01), (0.0, s * 0.09, -0.02), (-0.01, s * 0.03, -0.01))], r @ Z * 0.008)
    return g


def pond():
    x0, x1, y0, y1 = GX0, XS - e_, GY0, YS - e_
    p = part('pond_bed', 'soil', bx(x0, x1, y0, y1, S0, WB, 0.4))
    SOIL[0, 0] = p
    scr(p, V(x0, -2.75, 0.64), -X, True)
    scr(p, V(x0, -1.6, 0.64), -X, min_cx=0.15)
    scr(p, V(-1.3, y0, 0.64), -Y, True)
    q = [Shape() for _ in range(3)]
    for k in range(42):
        r = RND.uniform(0.03, 0.09)
        q[k % 3].blob(V(RND.uniform(x0 + 0.1, x1 - 0.1), RND.uniform(y0 + 0.1, y1 - 0.1), WB), (r * 1.2, r, r * 0.6), seg=7, rings=5)
    for m, s in zip(('rock', 'rock_b', 'gravel_b'), q):
        deco(p, m, s)
    K.soil_face(B, p, V(x0, y0, 0), X, x1 - x0, -Y, S0, WB, RND, lambda u, z: False, stones=('rock_b',))
    wd = Shape()
    for _ in range(15):
        o = V(RND.uniform(x0 + 0.12, x1 - 0.15), RND.uniform(y0 + 0.12, y1 - 0.12), WB)
        for _ in range(4):
            a = RND.uniform(0, 6.28)
            d = V(math.cos(a), math.sin(a), 0)
            wd.tube([o, o + d * 0.03 + Z * 0.12, o + d * 0.02 + Z * RND.uniform(0.2, 0.38)], [0.014, 0.012, 0.003], seg=4)
    decal(deco(p, 'lily', wd))
    # the banks: boulders and moss where the garden begins
    w = part('water', 'water', bx(x0 + 0.012, x1 - 0.006, y0 + 0.012, y1 - 0.006, WB + 0.006, WT, 0.4))
    scr(w, V(x0 + 0.012, -2.17, 1.09), -X, True)
    scr(w, V(x0 + 0.012, -3.3, 1.09), -X, min_cx=0.15)
    scr(w, V(-2.3, y0 + 0.012, 1.09), -Y, min_cx=0.3)
    for x, y in ((-1.4, -1.5), (-3.0, -1.4), (-1.3, -3.2)):
        anchor(p, V(x, y, WB), Z)
    a, b, ey = Shape(), Shape(), Shape()
    for k, (x, y, z, t, s) in enumerate(((-3.1, -3.3, 1.12, 0.3, 1.1), (-2.35, -3.38, 1.02, 0.1, 1.25), (-1.35, -3.3, 1.14, 2.9, 1.15), (-1.35, -1.75, 1.29, 0.6, 1.25), (-1.75, -1.4, 1.29, 2.3, 1.1), (-1.05, -1.35, 1.28, -0.9, 1.2), (-2.4, -1.35, 1.28, 0.2, 1.0), (-3.2, -2.1, 1.12, 1.5, 1.2), (-3.2, -1.6, 1.24, -1.4, 1.0), (-1.05, -2.75, 1.28, 1.2, 1.1))):
        g = fish((a, b)[k % 2], V(x, y, z), t, s)
        for u, v_, r in ((0.05, 0.0, 0.04), (-0.05, 0.01, 0.032)):       # patches of the other colour
            (b, a)[k % 2].blob(g @ V(u, v_, 0.028), (r * s * 1.1, r * s, 0.026 * s), seg=8, rings=5)
        for e in (-1, 1):
            ey.blob(g @ V(0.115, e * 0.022, 0.016), (0.009, 0.009, 0.009), seg=6, rings=4)
    deco(w, 'koi', a)
    deco(w, 'koi_b', b)
    deco(w, 'black', ey)
    lp, fl, fm = Shape(), Shape(), Shape()
    for x, y, r in ((-3.05, -1.3, 0.16), (-2.75, -1.2, 0.12), (-3.15, -3.35, 0.13), (-1.0, -3.4, 0.14), (-1.25, -3.05, 0.1), (-2.0, -1.2, 0.13)):
        a0 = RND.uniform(0, 6)
        lp.prism([V(x, y, WT + 0.004)] + [V(x + r * math.cos(a0 + 5.7 * k / 12), y + r * math.sin(a0 + 5.7 * k / 12), WT + 0.004) for k in range(13)], Z * 0.012)
        if r > 0.125:
            for ring, (rr, up) in enumerate(((0.05, 0.03), (0.03, 0.055))):
                for k in range(8):
                    t = k * PI / 4 + ring * 0.4
                    d = V(math.cos(t), math.sin(t), 0)
                    K.leaf(fl, V(x, y, WT + 0.04) + d * rr, d * 0.045 + Z * up, V(-d.y, d.x, 0) * 0.022)
    for k in range(18):
        c = V(RND.uniform(x0 + 0.3, x1 - 0.3), RND.uniform(y0 + 0.2, y1 - 0.2), WT + 0.003)
        K.torus(fm, c, RND.uniform(0.08, 0.16), 0.006, seg=12, ring=3, a0=(q0 := RND.uniform(0, 360)), a1=q0 + 130)
    decal(deco(w, 'lily', lp))
    decal(deco(w, 'bloom_b', fl))
    decal(deco(w, 'foam', fm))
    # the bank itself hangs on the turf beside it
    for t, n in ((TURF[XS, GY0], 0), (TURF[GX0, YS], 1)):
        a, b, m = Shape(), Shape(), Shape()
        ln = 2.5 if n == 0 else 2.6
        for k in range(17):
            u = (k + 0.5) / 17 * ln
            r = RND.uniform(0.07, 0.13)
            c = V(XS - 0.02, GY0 + 0.06 + u, WT + 0.03) if n == 0 else V(GX0 + 0.06 + u, YS - 0.02, WT + 0.03)
            if n == 0 and abs(c.y + 2.3) < 0.33:
                continue
            (a if k % 2 else b).blob(c, (r, r, r * 0.9), seg=7, rings=5, shape=lambda v: v * (1 + 0.16 * noise.noise(v * 2 + c)))  # noqa: B023
            if k % 3 == 0:
                m.blob(c + Z * r * 0.35, (r * 0.85, r * 0.85, r * 0.62), seg=8, rings=5)
        deco(t, 'rock', a)
        deco(t, 'rock_b', b)
        deco(t, 'moss', m)


ISL = V(-2.62, -2.3, 1.5)


def island():
    f = Fine()
    f.px.cyl(ISL - Z * 0.33, 0.46, 0.66, seg=12)
    f.look(lambda q: q.blob(ISL - Z * 0.4, (0.56, 0.52, 0.42), seg=18, rings=12, shape=lambda v: V(v.x * (1 + 0.16 * noise.noise(v * 1.9)), v.y * (1 + 0.16 * noise.noise(v * 2.1 + X)), min(v.z, 0.93))))
    p = part('island', 'rock_b', f)
    m = Shape().blob(ISL - Z * 0.03, (0.45, 0.42, 0.045), seg=18, rings=6)
    deco(p, 'moss', m)
    a = Shape()
    for t, r, s in ((20, 0.5, 0.14), (75, 0.47, 0.11), (150, 0.5, 0.15), (215, 0.47, 0.12), (285, 0.49, 0.14), (330, 0.52, 0.1)):
        a.blob(V(ISL.x + r * math.cos(t * D2R), ISL.y + r * math.sin(t * D2R), WT + 0.02), (s, s, s * 0.8), seg=8, rings=6)
    deco(p, 'rock', a)
    g = Shape()
    K.tufts(g, [ISL + V(RND.uniform(-0.35, 0.35), RND.uniform(-0.3, 0.3), 0) for _ in range(9)], RND, (0.06, 0.14))
    decal(deco(p, 'grass_b', g))
    lantern(ISL + V(-0.13, 0.12, 0.012), p, 'low')
    # a crane, on one leg
    c = ISL + V(0.17, -0.2, 0.012)
    p2, d = thing('crane', 'white', c, (0.165, 0.165), 0.4, lambda q: K.blend(q, [(V(0, 0.03, 0.33), (0.075, 0.14, 0.075)), (V(0, 0.13, 0.33), (0.05, 0.09, 0.05))], 0.03).tube([V(0, -0.08, 0.35), V(0, -0.15, 0.44), V(0, -0.12, 0.54), V(0, -0.15, 0.6)], [0.035, 0.02, 0.017, 0.02], seg=8).blob(V(0, -0.165, 0.615), (0.03, 0.042, 0.03), seg=9, rings=6), p, turn=-60, at=(0, 0.04, 0.41))
    d('black', lambda q: q.blob(V(0, 0.2, 0.32), (0.05, 0.075, 0.045), seg=9, rings=6).tube([V(0, -0.135, 0.47), V(0, -0.125, 0.54), V(0, -0.15, 0.595)], [0.022, 0.021, 0.022], seg=8).cyl(V(0.02, 0.02, 0.14), 0.008, 0.28, seg=5).tube([V(-0.02, 0.03, 0.27), V(-0.03, -0.08, 0.2), V(-0.03, 0.02, 0.15)], [0.008] * 3, seg=5).box(V(0, -0.03, 0), V(0.04, 0.03, 0.008), 0).cyl(V(0, -0.24, 0.612), 0.012, 0.11, axis=V(0, -1, -0.1), r2=0.002, seg=6))
    d('red', lambda q: q.blob(V(0, -0.16, 0.643), (0.02, 0.026, 0.008), seg=8, rings=4))


def bridge():
    """The red bridge: high in the middle, so that boats could pass if there were any."""
    x0, x1, yc, hw = -2.22, -0.6, -2.3, 0.27
    L = x1 - x0
    zf = lambda x: GT + 0.02 + 0.36 * math.sin(PI * (x - x0) / L)  # noqa: E731
    n = 14
    f = Fine()
    xs = [x0 + L * i / n for i in range(n + 1)]
    f.look(lambda q: K.slab_into(q.bm, [[V(x, y, zf(x)) for y in (yc - hw, yc + hw)] for x in xs], [[V(x, y, zf(x) - 0.06) for y in (yc - hw, yc + hw)] for x in xs]))
    xp = [x0 + L * i / 6 for i in range(7)]
    K.slab_into(f.px.bm, [[V(x, y, zf(x)) for y in (yc - hw, yc + hw)] for x in xp], [[V(x, y, zf(x) - 0.15) for y in (yc - hw, yc + hw)] for x in xp])
    p = part('bridge', 'floor', f)
    pl, r, g = Shape(), Shape(), Shape()
    nrm = lambda x: V(-(zf(x + 0.01) - zf(x - 0.01)) / 0.02, 0, 1).normalized()  # noqa: E731
    for i in range(1, 22):
        x = x0 + L * i / 22
        K.skin(pl, lambda a, b: (V(a, b, zf(a)), nrm(a)), (x - 0.006, x + 0.006), (yc - hw, yc + hw), (1, 1), 0.003)  # noqa: B023
    decal(deco(p, 'floor_b', pl))
    for s in (-1, 1):
        y = yc + s * (hw + 0.01)
        K.slab_into(r.bm, [[V(x, y - 0.025, zf(x) + 0.025), V(x, y + 0.025, zf(x) + 0.025)] for x in xs], [[V(x, y - 0.025, zf(x) - 0.12), V(x, y + 0.025, zf(x) - 0.12)] for x in xs])
        for h, w in ((0.15, 0.014), (0.25, 0.019)):
            r.tube([V(x, y, zf(x) + h) for x in xs], [w] * len(xs), seg=6)
        for k in range(7):
            x = x0 + L * (k + 0.0) / 6
            hi = 0.32 if k in (0, 3, 6) else 0.25
            r.cyl(V(x, y, zf(x) + hi / 2 - 0.03), 0.024, hi + 0.06, seg=8)
            if hi > 0.3:
                g.lathe([(0.028, 0), (0.028, 0.03), (0.018, 0.035), (0.03, 0.055), (0.02, 0.08), (0.004, 0.105)], V(x, y, zf(x) + hi), seg=10)
    deco(p, 'verm', r)
    deco(p, 'gold', g)
    for x, mc in ((x0 + 0.3, 0), (x1 - 0.3, 0.1)):
        scr(p, V(x, yc, zf(x)), nrm(x), not mc, mc)
    c = V((x0 + x1) / 2, yc, zf((x0 + x1) / 2) + 0.007)
    anchor(p, c - Z * 0.007, Z)
    folk('lady', 'kimono_b', c, 20, 0.62, 'hair', 'bun', ((-0.1, -0.14, 0.36), (0.13, -0.13, 0.44)), lambda q, k: (kimono(q, k, 'kimono_b', 'obi'), parasol(q, k)))


# ===================================================================== who's there =====================================================================
def folk(name, coat, c, turn, h, hair, style, arms, extra=None, legs='white', host=None, mc=0.0):
    p = K.folk(B, name, coat, legs, c, turn, h, hair, style, arms, extra, mc)
    if host is not None:
        anchor(host, Vector(c) - Z * 0.007, Z, mc)
    return p


def kimono(p, k, m, sash):
    """A long robe over the legs, wide sleeves and a sash with a bow at the back."""
    deco(p, m, Shape().cyl(V(0, 0, 0.17) * k, 0.125 * k, 0.29 * k, r2=0.112 * k, seg=16))
    deco(p, sash, Shape().cyl(V(0, 0, 0.375) * k, 0.128 * k, 0.085 * k, r2=0.126 * k, seg=16).box(V(-0.075, 0.1, 0.32) * k, V(0.075, 0.165, 0.45) * k, 0.02 * k))
    deco(p, 'white', Shape().prism([V(-0.045, -0.104, 0.53) * k, V(0.045, -0.104, 0.53) * k, V(0, -0.112, 0.43) * k], V(0, -0.012 * k, 0)))


def monk(p, k):
    """An orange robe, with a darker cloth over one shoulder."""
    deco(p, 'robe', Shape().cyl(V(0, 0, 0.18) * k, 0.13 * k, 0.28 * k, r2=0.112 * k, seg=16))
    deco(p, 'robe_b', Shape().tube([V(-0.1, -0.04, 0.55) * k, V(-0.03, -0.11, 0.46) * k, V(0.1, -0.085, 0.33) * k, V(0.13, 0.0, 0.3) * k], [0.035 * k, 0.034 * k, 0.034 * k, 0.03 * k], seg=7).tube([V(-0.1, 0.03, 0.55) * k, V(-0.02, 0.105, 0.44) * k, V(0.13, 0.0, 0.3) * k], [0.035 * k, 0.034 * k, 0.03 * k], seg=7))


def parasol(p, k):
    """A paper umbrella in the right hand, ribs and all."""
    tip = V(0.2, 0.02, 0.98) * k
    foot = V(0.12, -0.15, 0.36) * k
    deco(p, 'wood_b', Shape().tube([foot, tip], [0.01, 0.01], seg=6))
    n = (tip - foot).normalized()
    a = n.orthogonal().normalized()
    b = n.cross(a)
    q, r = Shape(), Shape()
    N = 16
    rim = [tip - n * 0.13 * k + (a * math.cos(2 * PI * i / N) + b * math.sin(2 * PI * i / N)) * 0.33 * k for i in range(N)]
    for sh, d in ((q, 0.0), (r, -0.006)):
        vs = [sh.bm.verts.new(v + n * d) for v in rim]
        t = sh.bm.verts.new(tip + n * d)
        for i in range(N):
            j = (i + 1) % N
            sh.bm.faces.new((vs[i], vs[j], t) if d == 0 else (vs[j], vs[i], t))
    K.torus(q, tip - n * 0.13 * k, 0.33 * k, 0.007, axis=n, seg=N, ring=4)
    deco(p, 'red', q)
    deco(p, 'white', r)
    w = Shape()
    for i in range(N):
        w.tube([tip + n * 0.004, rim[i] + n * 0.004], [0.004, 0.004], seg=3)
    decal(deco(p, 'white', w))


def kneel(name, coat, c, turn, host, size=0.86, hair='hair', style='short', arms=((-0.08, -0.16, 0.1), (0.08, -0.16, 0.1)), nod=8, sash=None, lean=-4):
    """Somebody kneeling on the floor (seiza). Returns the part, its deco() and the frame of the head and shoulders."""
    s = size
    p, d = thing(name, coat, c, (0.17, 0.17), 0.6 * s, lambda q: q.blob(V(0, -0.055, 0.075) * s, (0.15 * s, 0.185 * s, 0.085 * s), seg=16, rings=9).blob(V(0, 0.06, 0.1) * s, (0.13 * s, 0.11 * s, 0.09 * s), seg=14, rings=8), host, turn=turn, at=(0, 0, 0.6 * s))
    up = K.human(B, p, at_(c + Z * 0.09 * s, turn, s), coat, legs=None, hair=hair, arms=arms, style=style, nod=nod, lean=lean)
    d('white', lambda q: [q.blob(V(x, 0.17, 0.03) * s, (0.035 * s, 0.05 * s, 0.03 * s), seg=7, rings=5) for x in (-0.05, 0.05)])
    if sash:
        d(sash, lambda q: q.cyl(V(0, 0.005, 0.2) * s, 0.122 * s, 0.075 * s, seg=14))
    return p, d, up


def lantern(c, host, kind='tall', mc=0.0):
    """A stone lantern: on a post, or a low one with a wide roof for beside the water."""
    h = 0.42 if kind == 'tall' else 0.18
    r = 0.2 if kind == 'tall' else 0.235

    def look(q):
        if kind == 'tall':
            q.cyl(V(0, 0, 0.035), 0.15, 0.07, seg=6, smooth=False).cyl(V(0, 0, 0.09), 0.11, 0.05, seg=6, r2=0.08, smooth=False).cyl(V(0, 0, 0.24), 0.052, 0.3, seg=12)
        else:
            for k in range(4):
                a = k * PI / 2 + PI / 4
                q.tube([V(0.17 * math.cos(a), 0.17 * math.sin(a), 0), V(0.13 * math.cos(a), 0.13 * math.sin(a), 0.1), V(0.07 * math.cos(a), 0.07 * math.sin(a), 0.16)], [0.03, 0.03, 0.035], seg=7)
        q.cyl(V(0, 0, h - 0.02), 0.085, 0.05, r2=0.14, seg=6, smooth=False)
        for k in range(6):
            a = k * PI / 3
            q.box(V(-0.014, -0.014, 0), V(0.014, 0.014, 0.13), 0, Matrix.Translation(V(0.092 * math.cos(a), 0.092 * math.sin(a), h)) @ Matrix.Rotation(a, 4, 'Z'))
        q.lathe([(r * 0.92, h + 0.125), (r, h + 0.14), (r * 0.96, h + 0.165), (r * 0.6, h + 0.195), (r * 0.3, h + 0.24), (0.05, h + 0.27)], seg=18)
        q.lathe([(0.045, h + 0.265), (0.05, h + 0.29), (0.03, h + 0.3), (0.05, h + 0.33), (0.03, h + 0.36), (0.004, h + 0.39)], seg=12)
    p, d = thing('lantern', 'stone', c, (0.17, 0.17), h + 0.38, look, host, turn=10, mc=mc)
    d('lamp', lambda q: q.cyl(V(0, 0, h + 0.065), 0.07, 0.12, seg=6, smooth=False))
    d('moss', lambda q: q.blob(V(r * 0.35, r * 0.2, h + 0.2), (r * 0.45, r * 0.4, 0.03), seg=8, rings=5))
    return p


# ===================================================================== the stone platform =====================================================================
def platform():
    for i, (x0, x1) in enumerate(((C.x - PB, C.x - e_), (C.x + e_, C.x + PB))):
        for j, (y0, y1) in enumerate(((C.y - PB, C.y - e_), (C.y + e_, C.y + PB))):
            p = part('platform', 'stone_b', bx(x0, x1, y0, y1, GT + 0.007, F0, 0.45))
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            xo, yo = (x0, x1)[i], (y0, y1)[j]
            a, b, c = Shape(), Shape(), Shape()
            for ex, nn, o in ((X, Y * sy, V((x0 + x1) / 2, yo, 0)), (Y, X * sx, V(xo, (y0 + y1) / 2, 0))):
                K.slates([a, b], lambda u, z: (o + ex * u + Z * z, nn), lambda z: (PB - e_) / 2, GT + 0.05, F0 - 0.085, 0.36, 0.14, 0.012, 0.014, (0.65, 0.35), RND)  # noqa: B023
                m = o + nn * 0.012
                lo, hi = m - ex * ((PB - e_) / 2 + 0.0), m + ex * ((PB - e_) / 2)
                c.box(V(min(lo.x, hi.x) - abs(nn.x) * 0.02, min(lo.y, hi.y) - abs(nn.y) * 0.02, F0 - 0.08), V(max(lo.x, hi.x) + abs(nn.x) * 0.02, max(lo.y, hi.y) + abs(nn.y) * 0.02, F0 - 0.002), 0.01)
            deco(p, 'stone', a)
            deco(p, 'trim', b)
            deco(p, 'trim', c)
            decal(deco(p, 'rock_b', K.joints(Shape(), x0, x1, y0, y1, F0 - 0.001, 0.3, 0.3)))
            scr(p, V((x0 + x1) / 2 + sx * 0.35, yo, GT + 0.2), Y * sy, True)
            scr(p, V(xo, (y0 + y1) / 2 + sy * 0.3, GT + 0.2), X * sx, min_cx=0.0 if i else 0.2)
            anchor(p, V(C.x + sx * 0.75, C.y + sy * 0.75, F0), Z)
            anchor(TURF[(GX0, 0.2)[i], YS], V(C.x + sx * 0.95, C.y + sy * 0.9, GT), Z)
    # the steps
    f = Fine()
    y1 = C.y - PB - 0.03
    f.look(lambda q: [q.box(V(C.x - 0.52, y1 - 0.16 * (3 - k), GT + 0.007), V(C.x + 0.52, y1, GT + 0.007 + 0.135 * (k + 1)), 0.012) for k in range(3)])
    f.px.prism([V(C.x - 0.625, y1 - a, GT + 0.007 + b) for a, b in ((0, 0), (0.54, 0), (0.54, 0.135), (0.32, 0.27), (0.16, 0.42), (0, 0.42))], X * 1.25)
    p = part('steps', 'trim', f)
    q = Shape()
    for s in (-1, 1):
        q.prism([V(C.x + s * 0.57 - 0.055, y1, GT + 0.007), V(C.x + s * 0.57 - 0.055, y1 - 0.54, GT + 0.007), V(C.x + s * 0.57 - 0.055, y1 - 0.54, GT + 0.12), V(C.x + s * 0.57 - 0.055, y1 - 0.05, F0 + 0.06), V(C.x + s * 0.57 - 0.055, y1, F0 + 0.06)], X * 0.11, 0.01)
    deco(p, 'stone', q)
    for s in (1, -1):
        scr(p, V(C.x + s * 0.625, y1 - 0.18, GT + 0.2), X * s, s > 0)
    anchor(TURF[XS, GY0], V(C.x, y1 - 0.24, GT), Z)


# ===================================================================== a storey =====================================================================
def rows(k):
    """The inside and the outside of roof k, and the height of its upper edge."""
    return (W[k + 1] + 0.12, E[k], F[k + 1] - 0.006) if k < 4 else (0.13, E[4], F[5] + RT)


def roof_z(k, x, r):
    """The height of roof k at x along a side and r from the middle: hollow like a hanging rope, with corners that turn up."""
    r0, r1, zt = rows(k)
    v = (r - r0) / (r1 - r0)
    dr = zt - (F[k + 1] - 0.006 - DROP)
    p = 1.7 if k < 4 else 1.45
    u = min(1.0, abs(x) / max(r, 1e-6))
    vv = max(0.0, min(1.0, v))
    return zt - dr * ((1 - (1 - vv) ** p) if v >= 0 else 0) + 0.2 * u ** 3.4 * vv ** 1.6


def roof_n(s, k, x, r, d=0.004):
    a = at(s, r + d, x, roof_z(k, x, r + d)) - at(s, r - d, x, roof_z(k, x, r - d))
    b = at(s, r, x + d, roof_z(k, x + d, r)) - at(s, r, x - d, roof_z(k, x - d, r))
    n = a.cross(b).normalized()
    return n if n.z > 0 else -n


def roof(k):
    r0, r1, zt = rows(k)
    for s in range(4):
        n, t = SIDES[s]
        f = Fine()
        us = [-1 + 2 * i / 14 for i in range(15)]
        vs = [i / 4 for i in range(5)]
        gap = 0.004
        P = lambda u, v, d: at(s, r0 + (r1 - r0) * v, u * (r0 + (r1 - r0) * v - gap), roof_z(k, u * (r0 + (r1 - r0) * v), r0 + (r1 - r0) * v) - d)  # noqa: B023, E731
        f.look(lambda q: K.slab_into(q.bm, [[P(u, v, 0) for v in vs] for u in us], [[P(u, v, 0.055) for v in vs] for u in us]))  # noqa: B023
        cu, cv = [-1, -0.8, -0.4, 0.4, 0.8, 1], [0, 0.33, 0.66, 1]
        K.slab_into(f.px.bm, [[P(u, v, 0) for v in cv] for u in cu], [[P(u, v, 0.07) for v in cv] for u in cu])
        if k < 4:                                # the ledge that carries the floor above
            ri = W[k + 1] - 0.12
            f.px.prism([at(s, ri, -ri + gap, zt - 0.14), at(s, r0 + 0.01, -r0 + gap, zt - 0.14), at(s, r0 + 0.01, r0 - gap, zt - 0.14), at(s, ri, ri - gap, zt - 0.14)], Z * 0.139)
            f.look(lambda q: q.prism([at(s, ri, -ri + gap, zt - 0.05), at(s, r0 + 0.01, -r0 + gap, zt - 0.05), at(s, r0 + 0.01, r0 - gap, zt - 0.05), at(s, ri, ri - gap, zt - 0.05)], Z * 0.049))  # noqa: B023
        p = part('roof', 'tile', f)
        # round tiles from the ridge to the eaves, each with its disc
        ti, ds = Shape(), Shape()
        m = round(2 * (r1 - 0.05) / 0.125)
        for i in range(m + 1):
            x = -(r1 - 0.05) + 2 * (r1 - 0.05) * i / m
            a = max(r0 + 0.01, abs(x) + 0.03)
            if r1 - a < 0.05:
                continue
            nv = max(1, round((r1 - a) / 0.28))
            grid = []
            for j in range(nv + 1):
                r = a + (r1 + 0.012 - a) * j / nv
                nn = roof_n(s, k, x, min(r, r1 - 0.005))
                q = at(s, r, x, roof_z(k, x, min(r, r1)))
                grid.append([ti.bm.verts.new(q + t * dx + nn * h) for dx, h in ((-0.03, -0.004), (-0.017, 0.026), (0.017, 0.026), (0.03, -0.004))])
            for g0, g1 in zip(grid, grid[1:]):
                for j in range(3):
                    fc = ti.bm.faces.new((g0[j], g1[j], g1[j + 1], g0[j + 1]))
                    fc.smooth = True
            c = at(s, r1 + 0.016, x, roof_z(k, x, r1) - 0.002)
            ds.bm.faces.new([ds.bm.verts.new(c + t * 0.036 * math.cos(b) + Z * 0.036 * math.sin(b)) for b in (PI * h / 4 for h in range(8))])
        deco(p, 'tile_b', ti)
        deco(p, 'tile_c', ds)
        # the eaves: a lip of tiles, a gilded edge, and a white soffit with two rows of rafters
        lip, ed, so, ra = Shape(), Shape(), Shape(), Shape()
        xs = [(r1 - gap) * (-1 + 2 * i / 14) for i in range(15)]
        ed.tube([at(s, r1 - 0.045, x * (r1 - 0.045) / r1, roof_z(k, x, r1) - 0.082) for x in xs], [0.021] * 15, seg=4)
        lip.tube([at(s, r1 - 0.002, x, roof_z(k, x, r1) - 0.03) for x in xs], [0.02] * 15, seg=4)
        rin = W[k] - 0.02
        for i in range(8):
            for j in range(2):
                r_, r2_ = rin + (r1 - 0.03 - rin) * j / 2, rin + (r1 - 0.03 - rin) * (j + 1) / 2
                ua, ub = -1 + 2 * i / 8, -1 + 2 * (i + 1) / 8
                so.bm.faces.new([so.bm.verts.new(at(s, rr, uu * (rr - gap), roof_z(k, uu * rr, rr) - 0.061)) for uu, rr in ((ua, r_), (ua, r2_), (ub, r2_), (ub, r_))])
        mr = round(2 * (r1 - 0.12) / 0.15)
        for i in range(mr + 1):
            x = -(r1 - 0.12) + 2 * (r1 - 0.12) * i / mr
            a = max(rin, abs(x) + 0.04)
            b = r1 - 0.075
            if b - a < 0.1:
                continue
            bar(ra, at(s, a, x, roof_z(k, x, a) - 0.085), at(s, b, x, roof_z(k, x, b) - 0.085), 0.032, 0.04, side=t)
        deco(p, 'gold', ed)
        deco(p, 'tile_c', lip)
        deco(p, 'plaster', so)
        deco(p, 'verm', ra)
        # the ridge over the hip on its right, with a gilded end, and a wind bell under the corner
        rr = [r0 + 0.01 + (r1 - r0) * i / 7 for i in range(8)]
        hp = [at(s, r - 0.02, r - 0.02, roof_z(k, r, min(r, r1)) + 0.028) for r in rr]
        h = Shape().tube(hp + [hp[-1] + (n + t) * 0.05 + Z * 0.05], [0.05] * 7 + [0.046, 0.03], seg=7)
        deco(p, 'tile_c', h)
        c = at(s, r1 - 0.03, r1 - 0.03, roof_z(k, r1, r1))
        deco(p, 'gold', Shape().blob(c + Z * 0.085, (0.045, 0.045, 0.05), seg=9, rings=6).cyl(c - Z * 0.16, 0.045, 0.085, r2=0.026, seg=10).cyl(c - Z * 0.1, 0.005, 0.09, seg=4).box(c + V(-0.022, -0.003, -0.29), c + V(0.022, 0.003, -0.23), 0).cyl(c - Z * 0.215, 0.004, 0.06, seg=4))
        v = 0.66 if k < 4 else 0.7
        r = r0 + (r1 - r0) * v
        for u, mc in ((-0.45, 0), (0.45, 0.1 + 0.05 * k)):
            x = u * r
            scr(p, at(s, r, x, roof_z(k, x, r)), roof_n(s, k, x, r), not mc, mc)
        if k < 4:
            anchor(p, at(s, W[k + 1] + 0.03, 0, zt), Z)


FLOORS = []


def floor(k):
    b = W[k] + (0.38 if k == 0 else 0.23)
    f = bx(C.x - b, C.x + b, C.y - b, C.y + b, F[k], F[k] + FT, 0.3)
    p = part('floor', 'floor', f, bev=0.012)
    q = K.joints(Shape(), C.x - b + 0.01, C.x + b - 0.01, C.y - b + 0.01, C.y + b - 0.01, F[k] + FT, 0.9, 0.13, bond=True)
    decal(deco(p, 'floor_b', q))
    e = Shape()
    for s in range(4):                           # a red beam all round, gilded corners
        fr = facing(at(s, b, 0, F[k]), SIDES[s][0])
        sb(e, -b - 0.012, b + 0.012, 0.035, 0.105, -0.01, 0.012, 0.004, fr)
    deco(p, 'verm', e)
    g = Shape()
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = V(C.x + sx * b, C.y + sy * b, F[k] + 0.07)
            g.box(c - V(0.03, 0.03, 0.045), c + V(0.03, 0.03, 0.045), 0.006)
    deco(p, 'gold', g)
    for j, s in enumerate(((0, 2), (1, 3))[k % 2]):
        for x, mc in ((-0.5, 0), (0.5, 0.15 + 0.1 * j)):
            if k:
                scr(p, at(s, b, x, F[k] + 0.09), SIDES[s][0], not mc and not j, mc or 0.1 * j)
            else:                                # on the veranda: its edge lies too low
                scr(p, at(s, W[0] + 0.21, x * 1.6, F[k] + FT), Z, not mc and not j, mc or 0.1 * j)
    FLOORS.append(p)
    return p


def wall(k, s):
    n, t = SIDES[s]
    z0 = F[k] + FT + 0.004
    H = F[k + 1] - 0.152 - z0
    hw = W[k] if s % 2 == 0 else W[k] - 0.095
    fr = frame(at(s, W[k], 0, z0), t, Z, n)
    P = lambda x, y, z=0.0: fr @ V(x, y, z)  # noqa: E731
    top = H - (0.24 if k < 4 else 0.25)          # what the eaves leave in sight
    f = Fine()
    opening = k == 0 and s == 0
    ow, oh = 0.34, 0.74
    if opening:
        for a, b, c, d in ((-hw, -ow, 0, H), (ow, hw, 0, H), (-ow - 0.004, ow + 0.004, oh, H)):
            f.box(V(a, c, -0.085), V(b, d, -0.02), 0, fr, step=0.3)
    else:
        f.box(V(-hw, 0, -0.085), V(hw, H, -0.02), 0, fr, step=0.3)
    p = part('wall', 'plaster', f)
    bays = 5 if k == 0 else 3
    w = [(-hw + 0.05) + (2 * hw - 0.1) * i / bays for i in range(bays + 1)]
    if k == 0:
        w = [-hw + 0.05, -0.76, -0.38, 0.38, 0.76, hw - 0.05]
    if k and s % 2:
        w = [-hw + 0.05, -W[k] / 3, W[k] / 3, hw - 0.05]
    v, g, gr, dk, dr, pa = (Shape() for _ in range(6))
    for i, x in enumerate(w):
        if s % 2 and i in (0, len(w) - 1):
            continue
        v.cyl(P(x, H / 2, -0.035), 0.05, H, axis=Z, seg=10)
        g.cyl(P(x, 0.035, -0.035), 0.056, 0.05, axis=Z, seg=10)
        if i in (0, len(w) - 1):                 # a square post at the corner, which covers the end of the panel
            c = math.copysign(hw, x)
            sb(v, *sorted((c - math.copysign(0.07, x), c + math.copysign(0.012, x))), 0, H, -0.1, 0.0, 0, fr)
        # a bracket on every column, two arms high
        y = top + 0.02
        for a, b, y0, y1, o in ((-0.05, 0.05, 0, 0.05, 0.07), (-0.13, 0.13, 0.05, 0.095, 0.045), (-0.04, 0.04, 0.05, 0.1, 0.15), (-0.16, 0.16, 0.1, 0.145, 0.13)):
            sb(v, max(a + x, -hw - 0.05), min(b + x, hw + 0.05), y + y0, y + y1, -0.03, o, 0, fr)
        gr.box(V(x - 0.032, y + 0.052, 0.15), V(x + 0.032, y + 0.098, 0.154), 0, fr)
    for y0, y1, o in ((top - 0.03, top + 0.022, 0.012), (H - 0.06, H, 0.0)) + (() if opening else ((0.0, 0.05, 0.012),)):
        sb(v, -hw, hw, y0, y1, -0.06, o, 0, fr)
    if opening:
        for a, b in ((-hw, -ow - 0.04), (ow + 0.04, hw)):
            sb(v, a, b, 0, 0.05, -0.06, 0.012, 0.004, fr)
        sb(v, -ow - 0.04, ow + 0.04, oh - 0.03, oh + 0.03, -0.08, 0.02, 0.004, fr)
    for i in range(len(w) - 1):
        a, b = w[i] + 0.05, w[i + 1] - 0.05
        mid = i == (len(w) - 2) // 2
        y0, y1 = 0.05, top - 0.03
        if opening and mid:
            for sg in (-1, 1):                   # doors that stand open, studded with brass
                d2 = Matrix.Translation(P(sg * ow, 0, -0.01)) @ Matrix.Rotation(-sg * 68 * D2R, 4, 'Z') @ Matrix.Translation(-P(sg * ow, 0, -0.01))
                g2 = d2 @ fr
                x0, x1 = sorted((sg * ow, sg * 0.02))
                sb(dr, x0, x1, 0.01, oh - 0.035, -0.02, 0.018, 0.006, g2)
                for yy in (0.12, 0.33, 0.54):
                    sb(g, x0, x1, yy - 0.013, yy + 0.013, -0.025, 0.023, 0, g2)
                    for q in range(3):
                        g.blob(g2 @ V(x0 + (x1 - x0) * (q + 0.5) / 3, yy, 0.024), (0.018,) * 3, seg=5, rings=3)
        elif mid:
            if k % 2 == s % 2:                   # paper screens with the light on
                pa.box(V(a, y0 + 0.005, -0.03), V(b, y1, -0.012), 0, fr)
                nx = max(4, round((b - a) / 0.08))
                ny = max(3, round((y1 - y0) / 0.1))
                for q in range(nx + 1):
                    x = a + (b - a) * q / nx
                    wd = 0.012 if q in (0, nx, nx // 2) else 0.005
                    sb(dk, x - wd, x + wd, y0, y1, -0.014, 0.002, 0, fr)
                for q in range(ny + 1):
                    y = y0 + (y1 - y0) * q / ny
                    sb(dk, a, b, y - 0.005, y + 0.005, -0.014, 0.0, 0, fr)
            else:                                # a closed door
                sb(dr, a, b, y0, y1, -0.03, -0.004, 0.004, fr)
                sb(dk, (a + b) / 2 - 0.005, (a + b) / 2 + 0.005, y0, y1, -0.01, -0.001, 0, fr)
                for yy in (0.25, 0.75):
                    sb(g, a, b, y0 + (y1 - y0) * yy - 0.012, y0 + (y1 - y0) * yy + 0.012, -0.01, 0.002, 0, fr)
                    for q in range(4):
                        g.blob(P(a + (b - a) * (q + 0.5) / 4, y0 + (y1 - y0) * yy, 0.002), (0.015,) * 3, seg=5, rings=3)
        elif k == 0 and i in (1, 3):             # a window with green bars
            sb(dk, a, b, 0.24, y1 - 0.06, -0.03, -0.014, 0, fr)
            sb(v, a - 0.01, b + 0.01, 0.2, 0.245, -0.03, 0.01, 0.004, fr)
            sb(v, a - 0.01, b + 0.01, y1 - 0.065, y1 - 0.02, -0.03, 0.01, 0.004, fr)
            for q in range(7):
                x = a + (b - a) * (q + 0.5) / 7
                sb(gr, x - 0.011, x + 0.011, 0.24, y1 - 0.06, -0.018, 0.0, 0, fr)
    for m, q in (('verm', v), ('gold', g), ('green', gr), ('dark', dk), ('door', dr), ('paper', pa)):
        if q.bm.faces:
            deco(p, m, q)
        else:
            q.bm.free()
    x = (w[0] + w[1]) / 2
    y = (top + 0.02) / 2 + (0.05 if k == 0 else 0)
    scr(p, P(x, y, -0.02), n, True)
    if k < 4:                                    # in the middle: at the corner it would sit too close to the next wall's
        scr(p, P(0.57 if k == 0 else 0, y, -0.02), n, min_cx=(0.0, 0.1, 0.2, 0.3)[k])


def balustrade(k):
    b, z = W[k] + 0.195, F[k] + FT + 0.006
    h = 0.21
    f = Fine()
    r = Shape()
    g = Shape()
    f.px.box(V(C.x - b - 0.025, C.y - b - 0.025, z), V(C.x - b + 0.025, C.y + b + 0.025, z + h), 0)
    f.px.box(V(C.x + b - 0.025, C.y - b - 0.025, z), V(C.x + b + 0.025, C.y + b + 0.025, z + h), 0)
    f.px.box(V(C.x - b + 0.024, C.y - b - 0.025, z), V(C.x + b - 0.024, C.y - b + 0.025, z + h), 0)
    f.px.box(V(C.x - b + 0.024, C.y + b - 0.025, z), V(C.x + b - 0.024, C.y + b + 0.025, z + h), 0)
    m = 5
    for s in range(4):
        fr = facing(at(s, b, 0, z), SIDES[s][0])
        for y0, y1, o in ((0.0, 0.03, 0.02), (0.1, 0.122, 0.012)):
            sb(r, -b, b, y0, y1, -o, o, 0, fr)
        r.tube([fr @ V(x, h - 0.012 + (0.03 if abs(x) > b + 0.05 else 0), 0) for x in (-b - 0.1, -b, b, b + 0.1)], [0.017] * 4, seg=7)
        for i in range(m + 1):
            x = -b + 2 * b * i / m
            if i < m:
                sb(r, x - 0.018, x + 0.018, 0, h + (0.04 if i == 0 else -0.015), -0.018, 0.018, 0, fr)
            if i == 0:
                g.lathe([(0.026, 0), (0.026, 0.02), (0.016, 0.025), (0.028, 0.045), (0.016, 0.07), (0.003, 0.09)], fr @ V(x, h + 0.04, 0), seg=9)
    f.look(lambda q: q.bm.from_mesh(_mesh(r)))
    p = part('balustrade', 'verm', f)
    pl = Shape()
    for s, x, mc in ((k + 1, 0.29, 0), (k + 1, -0.29, 0.15), (k + 3, 0.29, 0.1), (k + 3, -0.29, 0.25)):
        s %= 4
        fr = facing(at(s, b + 0.025, x, z + 0.1), SIDES[s][0])
        pl.cyl(fr @ V(0, 0, 0.0), 0.085, 0.02, axis=SIDES[s][0], seg=18)
        scr(p, fr @ V(0, 0, 0.01), SIDES[s][0], not mc, mc)
    deco(p, 'gold', g)
    deco(p, 'gold', pl)


def _mesh(sh):
    me = bpy.data.meshes.new('tmp')
    sh.bm.to_mesh(me)
    sh.bm.free()
    return me


def spire():
    """The sorin: a bowl, nine rings for nine heavens, a flame for the rain and a jewel on top."""
    z = F[5] + RT - 0.03
    c = V(C.x, C.y, z)
    f = Fine()
    f.px.box(c + V(-0.19, -0.19, 0), c + V(0.19, 0.19, 0.36), 0)
    f.look(lambda q: q.box(c + V(-0.19, -0.19, 0), c + V(0.19, 0.19, 0.15), 0.015).box(c + V(-0.215, -0.215, 0.12), c + V(0.215, 0.215, 0.16), 0.01))
    f.look(lambda q: q.lathe([(0.17, 0.16), (0.175, 0.2), (0.15, 0.27), (0.09, 0.315), (0.06, 0.325), (0.09, 0.335), (0.15, 0.36)], c, seg=24))
    a = part('spire_bowl', 'bronze', f)
    d = Shape()
    for k in range(8):
        t = k * PI / 4
        v = V(math.cos(t), math.sin(t), 0)
        K.leaf(d, c + v * 0.13 + Z * 0.36, v * 0.055 + Z * 0.03, V(-v.y, v.x, 0) * 0.05)
        K.leaf(d, c + v * 0.13 + Z * 0.356, v * 0.055 + Z * 0.03, V(v.y, -v.x, 0) * 0.05)
    deco(a, 'gold', d)
    anchor(a, c + Z * 0.36, Z)
    scr(a, c + V(0, -0.19, 0.17), -Y, min_cx=0.1)
    b0 = c + Z * 0.367
    f = Fine()
    f.px.cyl(b0 + Z * 0.36, 0.18, 0.72, seg=12)
    f.look(lambda q: q.cyl(b0 + Z * 0.36, 0.022, 0.72, seg=12))
    b = part('spire_rings', 'gold', f)
    q, bz = Shape(), Shape()
    for k in range(9):
        zz = 0.07 + k * 0.074
        r = 0.18 - 0.007 * k
        K.torus(q, b0 + Z * zz, r, 0.015, seg=20, ring=5)
        for j in range(4):
            t = j * PI / 2 + PI / 4
            v = V(math.cos(t), math.sin(t), 0)
            bar(q, b0 + Z * zz + v * 0.02, b0 + Z * zz + v * r, 0.012, 0.014, side=Z)
            if k % 2 == 0:
                bz.cyl(b0 + Z * (zz - 0.035) + v * r, 0.014, 0.03, r2=0.008, seg=6)
    deco(b, 'gold', q)
    deco(b, 'bronze', bz)
    anchor(b, b0 + Z * 0.72, Z)
    c2 = b0 + Z * 0.727
    f = Fine()
    f.px.box(c2 + V(-0.17, -0.17, 0), c2 + V(0.17, 0.17, 0.47), 0)
    f.look(lambda q: q.cyl(c2 + Z * 0.16, 0.018, 0.32, seg=10).blob(c2 + Z * 0.33, (0.05, 0.05, 0.05), seg=14, rings=9).lathe([(0.03, 0.36), (0.075, 0.385), (0.08, 0.42), (0.055, 0.455), (0.02, 0.49), (0.003, 0.53)], c2, seg=18))
    e = part('spire_jewel', 'gold', f)
    q = Shape()
    for j in range(4):                           # the water flame, cut out of bronze
        t = j * PI / 2 + PI / 4
        v = V(math.cos(t), math.sin(t), 0)
        sd = V(-v.y, v.x, 0) * 0.006
        for z0, h, w in ((0.0, 0.16, 0.16), (0.08, 0.14, 0.12), (0.15, 0.12, 0.08)):
            pts = [(0.015, z0), (w * 0.7, z0 + h * 0.15), (w, z0 + h * 0.55), (w * 0.8, z0 + h), (w * 0.62, z0 + h * 0.6), (w * 0.35, z0 + h * 0.75), (0.015, z0 + h * 0.5)]
            q.prism([c2 + v * x + Z * y - sd for x, y in pts], sd * 2)
    deco(e, 'gold', q)
    scr(e, c2 + V(0, 0, 0.47), Z, True)


# ===================================================================== inside =====================================================================
def fz(k):
    return F[k] + FT + 0.007


def hall():
    """The ground floor: a great Buddha, seen through the open doors."""
    f0, z = FLOORS[0], fz(0)

    def lotus(q):
        q.cyl(V(0, 0, 0.05), 0.3, 0.1, seg=8, smooth=False).cyl(V(0, 0, 0.13), 0.2, 0.08, seg=20).cyl(V(0, 0, 0.21), 0.2, 0.09, r2=0.27, seg=24)
    p, d = thing('buddha', 'gold', V(C.x, C.y + 0.52, z), (0.3, 0.27), 0.92, lotus, f0)
    d('gold', lambda q: K.blend(q, [(V(0, -0.05, 0.33), (0.25, 0.17, 0.085)), (V(0, 0.02, 0.47), (0.145, 0.105, 0.15)), (V(0, 0.02, 0.59), (0.16, 0.09, 0.07)), (V(-0.17, -0.02, 0.46), (0.05, 0.06, 0.12)), (V(0.17, -0.02, 0.46), (0.05, 0.06, 0.12)), (V(0, -0.13, 0.39), (0.1, 0.05, 0.035))], 0.05))
    d('gold', lambda q: q.blob(V(0, 0.005, 0.74), (0.082, 0.085, 0.1), seg=18, rings=12).blob(V(0, -0.083, 0.73), (0.015, 0.018, 0.022), seg=7, rings=5).cyl(V(0, 0.01, 0.65), 0.045, 0.08, seg=12))
    d('gold', lambda q: [q.blob(V(s * 0.084, 0.01, 0.725), (0.014, 0.022, 0.05), seg=7, rings=6) for s in (-1, 1)] + [K.leaf(q, V(0.27 * math.cos(a), 0.27 * math.sin(a), 0.23), V(0.03 * math.cos(a), 0.03 * math.sin(a), 0.055), V(-math.sin(a), math.cos(a), 0) * 0.045) for a in (k * PI / 8 for k in range(16))])
    d('navy', lambda q: q.blob(V(0, 0.03, 0.795), (0.086, 0.084, 0.078), seg=16, rings=9).blob(V(0, 0.02, 0.865), (0.04, 0.04, 0.035), seg=10, rings=7))
    d('dark', lambda q: [q.blob(V(s * 0.033, -0.078, 0.745), (0.018, 0.008, 0.004), seg=7, rings=4) for s in (-1, 1)])
    d('red', lambda q: q.blob(V(0, -0.082, 0.775), (0.009, 0.006, 0.009), seg=6, rings=4))
    d('verm', lambda q: q.cyl(V(0, 0.15, 0.7), 0.25, 0.02, axis=Y, seg=30))
    d('gold', lambda q: [K.torus(q, V(0, 0.14, 0.7), r, 0.012, axis=Y, seg=30, ring=6) for r in (0.25, 0.17)] + [bar(q, V(0.16 * math.cos(a), 0.137, 0.7 + 0.16 * math.sin(a)), V(0.25 * math.cos(a), 0.137, 0.7 + 0.25 * math.sin(a)), 0.012, 0.01) for a in (k * PI / 8 for k in range(16))])
    # the altar: incense, candles and oranges
    p, d = thing('altar', 'verm', V(C.x, C.y - 0.06, z), (0.3, 0.165), 0.24, lambda q: q.box(V(-0.3, -0.12, 0.2), V(0.3, 0.12, 0.24), 0.01).box(V(-0.26, -0.09, 0.0), V(-0.2, 0.09, 0.2), 0.008).box(V(0.2, -0.09, 0.0), V(0.26, 0.09, 0.2), 0.008).box(V(-0.24, -0.02, 0.06), V(0.24, 0.02, 0.1), 0.005), f0, at=(0, -0.02, 0.24))
    d('gold', lambda q: [q.lathe([(0.03, 0.24), (0.012, 0.26), (0.012, 0.29), (0.03, 0.3)], V(x, 0.02, 0), seg=10) for x in (-0.23, 0.23)])
    d('white', lambda q: [q.cyl(V(x, 0.02, 0.35), 0.014, 0.1, seg=8) for x in (-0.23, 0.23)])
    d('fire', lambda q: [q.blob(V(x, 0.02, 0.425), (0.011, 0.011, 0.024), seg=7, rings=6) for x in (-0.23, 0.23)])
    d('fruit', lambda q: [q.blob(V(-0.16 + a, 0.05 + b, 0.262 + c), (0.026,) * 3, seg=8, rings=6) for a, b, c in ((0, 0, 0), (0.05, 0, 0), (0.025, -0.04, 0), (0.025, -0.012, 0.04))])
    d('bronze', lambda q: q.lathe([(0.03, 0.24), (0.045, 0.27), (0.04, 0.3)], V(0.17, 0.05, 0), seg=12))
    kneel('monk', 'robe', V(C.x - 0.6, C.y - 0.3, z), 140, f0, 0.86, None, arms=((-0.03, -0.17, 0.2), (0.03, -0.17, 0.2)), sash='robe_b')
    # the great drum
    c = V(C.x + 0.68, C.y - 0.2, z)
    p, d = thing('drum', 'verm', c, (0.19, 0.2), 0.66, lambda q: K.turned(q, [(0.17, -0.15), (0.2, -0.07), (0.205, 0), (0.2, 0.07), (0.17, 0.15)], V(0, 0, 0.42), V(0, 1, 0), seg=26), f0, turn=-35, at=(0, 0, 0.63))
    d('white', lambda q: [q.cyl(V(0, s * 0.152, 0.42), 0.163, 0.012, axis=Y, seg=26) for s in (-1, 1)])
    d('gold', lambda q: [q.blob(V(0.176 * math.cos(a), s * 0.14, 0.42 + 0.176 * math.sin(a)), (0.012,) * 3, seg=5, rings=4) for a in (k * PI / 9 for k in range(18)) for s in (-1, 1)])
    d('wood_b', lambda q: [q.tube([V(s * 0.2, y, 0), V(s * 0.19, y * 0.7, 0.5)], [0.022, 0.018], seg=6) for s in (-1, 1) for y in (-0.12, 0.12)] + [q.box(V(-0.2, y - 0.02, 0.18), V(0.2, y + 0.02, 0.22), 0.005) for y in (-0.09, 0.09)])
    d('black', lambda q: [q.blob(V(0.045 * math.cos(a), -0.16, 0.42 + 0.045 * math.sin(a)), (0.034, 0.003, 0.034), seg=9, rings=4) for a in (0.5, 2.6, 4.7)])


def tearoom():
    f1, z = FLOORS[1], fz(1)
    decal(deco(f1, 'tatami', Shape().box(V(C.x - 0.86, C.y - 0.86, z - 0.007), V(C.x + 0.86, C.y + 0.86, z - 0.003), 0)))
    p, d = thing('tea_table', 'wood_b', V(C.x, C.y + 0.0, z), (0.2, 0.17), 0.17, lambda q: q.box(V(-0.2, -0.17, 0.13), V(0.2, 0.17, 0.165), 0.012).box(V(-0.16, -0.13, 0), V(-0.12, 0.13, 0.13), 0.005).box(V(0.12, -0.13, 0), V(0.16, 0.13, 0.13), 0.005), f1)
    d('iron', lambda q: q.blob(V(-0.07, 0.06, 0.215), (0.06, 0.06, 0.05), seg=14, rings=8).cyl(V(-0.07, 0.06, 0.265), 0.015, 0.02, seg=8).tube([V(-0.12, 0.06, 0.21), V(-0.16, 0.06, 0.25)], [0.014, 0.008], seg=6) and K.torus(q, V(-0.07, 0.06, 0.25), 0.05, 0.007, axis=Y, seg=14, ring=5, a0=0, a1=180))
    d('white', lambda q: [q.lathe([(0.018, 0.166), (0.03, 0.18), (0.034, 0.21), (0.028, 0.21), (0.022, 0.19), (0.004, 0.187)], V(x, y, 0), seg=12) for x, y in ((0.12, 0.02), (0.02, -0.11))])
    d('tea', lambda q: [q.cyl(V(x, y, 0.2), 0.027, 0.004, seg=12) for x, y in ((0.12, 0.02), (0.02, -0.11))])
    d('fruit', lambda q: [q.blob(V(0.12 + a, -0.1 + b, 0.18), (0.02, 0.02, 0.016), seg=8, rings=5) for a, b in ((0, 0), (0.035, 0.02))])
    kneel('tea_host', 'kimono_c', V(C.x - 0.48, C.y + 0.02, z), 90, f1, 0.84, 'hair', 'bun', ((-0.06, -0.22, 0.14), (0.05, -0.24, 0.17)), sash='obi')
    p, d, up = kneel('tea_guest', 'kimono', V(C.x + 0.48, C.y - 0.02, z), -90, f1, 0.84, 'grey', 'short', ((-0.05, -0.17, 0.25), (0.05, -0.17, 0.25)), sash='navy', nod=0)
    deco(p, 'white', place(Shape().lathe([(0.02, 0), (0.036, 0.02), (0.038, 0.055), (0.03, 0.055), (0.004, 0.02)], V(0, -0.185, 0.24), seg=12), at_(V(C.x + 0.48, C.y - 0.02, z) + Z * 0.09 * 0.84, -90, 0.84)))
    # the alcove with a scroll and one flower
    p, d = thing('alcove', 'dark', V(C.x, C.y + 0.6, z), (0.3, 0.165), 0.52, lambda q: q.box(V(-0.3, -0.1, 0), V(0.3, 0.1, 0.06), 0.008).box(V(-0.3, 0.06, 0.06), V(-0.27, 0.1, 0.52), 0.004).box(V(0.27, 0.06, 0.06), V(0.3, 0.1, 0.52), 0.004).box(V(-0.32, 0.03, 0.5), V(0.32, 0.1, 0.53), 0.005), f1)
    d('under', lambda q: q.box(V(-0.27, 0.08, 0.06), V(0.27, 0.095, 0.5), 0))
    d('white', lambda q: q.box(V(-0.08, 0.068, 0.14), V(0.08, 0.076, 0.48), 0))
    d('red', lambda q: q.cyl(V(0, 0.066, 0.36), 0.05, 0.006, axis=Y, seg=18), True)
    d('kimono', lambda q: q.lathe([(0.02, 0.06), (0.035, 0.09), (0.03, 0.13), (0.012, 0.16), (0.016, 0.18)], V(0.17, 0.0, 0), seg=12))
    d('blossom', lambda q: [q.blob(V(0.17 + x, 0.0, 0.24 + y), (0.02,) * 3, seg=6, rings=4) for x, y in ((0, 0), (0.035, 0.04), (-0.02, 0.05), (0.05, 0.09))])


def scriptorium():
    f2, z = FLOORS[2], fz(2)
    p, d = thing('writing_desk', 'wood', V(C.x - 0.12, C.y - 0.22, z), (0.27, 0.165), 0.17, lambda q: q.box(V(-0.27, -0.13, 0.13), V(0.27, 0.13, 0.165), 0.01).box(V(-0.24, -0.1, 0), V(-0.21, 0.1, 0.13), 0.005).box(V(0.21, -0.1, 0), V(0.24, 0.1, 0.13), 0.005), f2, at=(0.05, 0, 0.17))
    d('white', lambda q: q.box(V(-0.12, -0.12, 0.166), V(0.12, 0.12, 0.171), 0).box(V(-0.12, -0.16, 0.05), V(0.12, -0.155, 0.171), 0))
    d('black', lambda q: q.box(V(0.16, 0.0, 0.166), V(0.24, 0.1, 0.19), 0.006), False)
    d('black', lambda q: [q.box(V(a, b, 0.171), V(c, e, 0.174), 0) for a, b, c, e in ((-0.07, 0.03, 0.07, 0.045), (-0.008, -0.08, 0.008, 0.09), (-0.05, -0.06, -0.035, 0.0), (0.035, -0.06, 0.05, 0.0))], True)
    p, d, up = kneel('calligrapher', 'navy', V(C.x - 0.12, C.y + 0.16, z), 0, f2, 0.82, 'grey', 'bun', ((-0.1, -0.2, 0.12), (0.06, -0.24, 0.26)), sash='white', nod=16)
    d('grey', lambda q: q.blob(V(0, -0.095, 0.3), (0.035, 0.03, 0.075), seg=9, rings=7))
    d('wood_b', lambda q: q.cyl(V(0.05, -0.21, 0.31), 0.008, 0.2, seg=6))
    d('black', lambda q: q.cyl(V(0.05, -0.21, 0.195), 0.004, 0.04, r2=0.012, seg=7))
    # a chest full of scrolls
    p, d = thing('scrolls', 'wood_b', V(C.x + 0.5, C.y + 0.3, z), (0.2, 0.17), 0.46, lambda q: [q.box(V(-0.2, -0.14, a), V(0.2, 0.14, a + 0.02), 0.003) for a in (0, 0.145, 0.29, 0.44)] + [q.box(V(a - 0.01, -0.14, 0), V(a + 0.01, 0.14, 0.46), 0.003) for a in (-0.19, 0.0, 0.19)] + [q.box(V(-0.2, 0.12, 0), V(0.2, 0.14, 0.46), 0)], f2, turn=-60)
    rl, en = [], []
    for a in range(2):
        for b in range(3):
            for i, (x, y) in enumerate(((-0.055, 0.03), (0.0, 0.03), (0.055, 0.03), (-0.027, 0.08), (0.027, 0.08))):
                if (a * 7 + b * 3 + i) % 5:
                    rl.append(V(-0.095 + a * 0.19 + x, -0.02, 0.02 + b * 0.145 + y))
    d('white', lambda q: [q.cyl(c, 0.024, 0.24, axis=Y, seg=8) for c in rl])
    d('red', lambda q: [q.cyl(c - Y * 0.125, 0.012, 0.03, axis=Y, seg=6) for c in rl])
    d('wood', lambda q: q.cyl(V(-0.1, 0, 0.49), 0.026, 0.2, axis=X, seg=8))


def bedroom():
    f3, z = FLOORS[3], fz(3)
    decal(deco(f3, 'tatami', Shape().box(V(C.x - 0.66, C.y - 0.66, z - 0.007), V(C.x + 0.66, C.y + 0.66, z - 0.003), 0)))
    c = V(C.x - 0.02, C.y + 0.22, z)
    p, d = thing('sleeper', 'quilt', c, (0.42, 0.2), 0.24, lambda q: K.pillow(q, V(0.08, 0, 0.1), (0.62, 0.4, 0.17), n=14), f3, at=(0.12, 0, 0.215))
    d('white', lambda q: q.box(V(-0.4, -0.2, 0), V(0.42, 0.2, 0.05), 0.02).blob(V(-0.31, 0, 0.08), (0.09, 0.14, 0.05), seg=12, rings=7))
    d('skin', lambda q: q.blob(V(-0.27, 0, 0.16), (0.07, 0.065, 0.065), seg=14, rings=9).blob(V(-0.29, 0.0, 0.228), (0.016, 0.016, 0.014), seg=7, rings=5))
    d('black', lambda q: [q.blob(V(-0.31, s * 0.03, 0.212), (0.004, 0.013, 0.004), seg=6, rings=4) for s in (-1, 1)])
    d('blossom_b', lambda q: [q.blob(V(-0.02 + 0.12 * i, 0.1 * (-1) ** i, 0.19), (0.03, 0.03, 0.012), seg=7, rings=4) for i in range(5)])
    K.cat(B, 'cat', V(C.x + 0.34, C.y - 0.3, z), -30, 'cat', 'white', 'curl', 0.92)
    anchor(f3, V(C.x + 0.34, C.y - 0.3, z - 0.007), Z)
    p, d = thing('lamp', 'dark', V(C.x - 0.42, C.y - 0.32, z), (0.165, 0.165), 0.36, lambda q: [q.box(V(x - 0.01, y - 0.01, 0), V(x + 0.01, y + 0.01, 0.36), 0) for x in (-0.1, 0.1) for y in (-0.1, 0.1)] + [q.box(V(-0.12, -0.12, a), V(0.12, 0.12, a + 0.018), 0.003) for a in (0.03, 0.345)] + [q.box(V(-0.105, -0.105, 0.19), V(0.105, 0.105, 0.2), 0)], f3, turn=20)
    d('lamp', lambda q: q.box(V(-0.092, -0.092, 0.05), V(0.092, 0.092, 0.34), 0))


def bell():
    f4, z = FLOORS[4], fz(4)
    c = V(C.x, C.y, z)

    def fr_(q):
        for x in (-0.33, 0.33):
            for y in (-0.16, 0.16):
                bar(q, V(x * 1.1, y * 1.3, 0), V(x, y, 0.62), 0.04, side=X)
            bar(q, V(x, -0.2, 0.6), V(x, 0.2, 0.6), 0.04, 0.05, side=X)
        q.box(V(-0.42, -0.03, 0.62), V(0.42, 0.03, 0.68), 0.01)
    p, d = thing('bell', 'verm_b', c, (0.38, 0.22), 0.68, fr_, f4, turn=20, at=(0, 0, 0.68))
    d('bronze', lambda q: q.lathe([(0.17, 0.12), (0.185, 0.13), (0.18, 0.17), (0.165, 0.2), (0.155, 0.32), (0.145, 0.45), (0.11, 0.51), (0.04, 0.53)], seg=26) and [K.torus(q, V(0, 0, a), r, 0.008, seg=26, ring=5) for a, r in ((0.22, 0.165), (0.34, 0.155), (0.44, 0.147))])
    d('gold', lambda q: [q.blob(V(r * math.cos(a), r * math.sin(a), b), (0.012,) * 3, seg=6, rings=4) for b, r in ((0.375, 0.153), (0.41, 0.15)) for a in (k * PI / 8 for k in range(16))] + [K.torus(q, V(0, 0, 0.56), 0.035, 0.012, axis=Y, seg=14, ring=6)])


# ===================================================================== the garden =====================================================================
def torii():
    x, y, z = C.x, -3.0, GT + 0.007
    f = Fine()
    for s in (-1, 1):
        f.px.box(V(x + s * 0.68 - 0.17, y - 0.17, z), V(x + s * 0.68 + 0.17, y + 0.17, z + 0.2), 0)
        f.px.box(V(x + s * 0.66 - 0.07, y - 0.07, z + 0.19), V(x + s * 0.66 + 0.07, y + 0.07, z + 1.3), 0)
    f.px.box(V(x - 0.98, y - 0.08, z + 1.29), V(x + 0.98, y + 0.08, z + 1.45), 0)
    f.px.box(V(x - 0.85, y - 0.05, z + 0.98), V(x + 0.85, y + 0.05, z + 1.08), 0)

    def look(q):
        for s in (-1, 1):
            q.tube([V(x + s * 0.68, y, z + 0.1), V(x + s * 0.64, y, z + 1.32)], [0.075, 0.062], seg=16)
        q.box(V(x - 0.85, y - 0.04, z + 0.98), V(x + 0.85, y + 0.04, z + 1.08), 0.008)
        n = 12
        g = lambda i, w, h: [V(x + w * (-1 + 2 * i / n), y + d, z + h + 0.09 * abs(-1 + 2 * i / n) ** 2.4) for d in (-0.07, 0.07)]  # noqa: E731
        K.slab_into(q.bm, [g(i, 0.95, 1.4) for i in range(n + 1)], [g(i, 0.92, 1.29) for i in range(n + 1)])
    f.look(look)
    p = part('torii', 'verm', f)
    n = 12
    cap = Shape()
    pt = lambda i, w, h, d: V(x + w * (-1 + 2 * i / n), y + d, z + h + 0.1 * abs(-1 + 2 * i / n) ** 2.4)  # noqa: E731
    K.slab_into(cap.bm, [[pt(i, 1.02, 1.47, d) for d in (-0.1, 0.1)] for i in range(n + 1)], [[pt(i, 0.99, 1.4, d) for d in (-0.09, 0.09)] for i in range(n + 1)])
    deco(p, 'dark', cap)
    deco(p, 'black', Shape().cyl(V(x - 0.68, y, z + 0.1), 0.115, 0.2, seg=16).cyl(V(x + 0.68, y, z + 0.1), 0.115, 0.2, seg=16))
    fr = facing(V(x, y - 0.05, z + 1.18), -Y)
    deco(p, 'gold', Shape().box(V(-0.15, -0.17, -0.02), V(0.15, 0.15, 0.03), 0.01, fr))
    deco(p, 'navy', Shape().box(V(-0.12, -0.14, 0.02), V(0.12, 0.12, 0.038), 0.004, fr))
    scr(p, V(x, y - 0.088, z + 1.18), -Y, True)
    # a straw rope with paper zigzags
    r, w = Shape(), Shape()
    k = 14
    pts = [V(x + 1.2 * (i / k - 0.5), y - 0.075, z + 0.93 - 0.1 * (1 - (2 * i / k - 1) ** 2)) for i in range(k + 1)]
    r.tube(pts, [0.02 + 0.02 * math.sin(PI * i / k) for i in range(k + 1)], seg=8)
    deco(p, 'obi', r)
    for i in (2, 5, 9, 12):
        q = pts[i]
        w.prism([q + V(a, -0.03, b) for a, b in ((-0.02, 0), (0.02, 0), (0.02, -0.07), (0.05, -0.07), (0.05, -0.16), (0.01, -0.16), (0.01, -0.09), (-0.02, -0.09))], V(0, 0.006, 0))
    deco(p, 'white', w)
    for s in (-1, 1):
        anchor(TURF[XS, GY0], V(x + s * 0.68, y, GT), Z)


def gravel():
    """Raked gravel with three rocks, and the monk whose work is never done."""
    t = TURF[1.2, GY0]
    x0, x1, y0, y1 = 1.34, 3.26, -3.42, -1.48
    z0, z1 = GT + 0.007, GT + 0.15
    f = Fine().box(V(x0, y0, z0), V(x1, y1, z1), 0, step=0.4)
    p = part('gravel', 'gravel', f)
    q = Shape()
    for a, b, c, d in ((x0 - 0.05, x1 + 0.05, y0 - 0.05, y0 + 0.03), (x0 - 0.05, x1 + 0.05, y1 - 0.03, y1 + 0.05), (x0 - 0.05, x0 + 0.03, y0, y1), (x1 - 0.03, x1 + 0.05, y0, y1)):
        q.box(V(a, c, z0), V(b, d, z1 + 0.035), 0.012)
    deco(p, 'stone', q)
    rocks = ((1.86, -2.05, 0.2), (2.75, -2.62, 0.27))
    ln = Shape()

    def groove(pts):
        for a, b in zip(pts, pts[1:]):
            if min(a.x, b.x) < x0 + 0.05 or max(a.x, b.x) > x1 - 0.05 or min(a.y, b.y) < y0 + 0.05 or max(a.y, b.y) > y1 - 0.05:
                continue
            d = (b - a).normalized()
            s = V(-d.y, d.x, 0) * 0.011
            ln.bm.faces.new([ln.bm.verts.new(v + Z * 0.003) for v in (a - s, b - s, b + s, a + s)])
    for cx, cy, r in rocks:
        for k in range(4):
            rr = r + 0.07 + k * 0.062
            groove([V(cx + rr * 1.15 * math.cos(2 * PI * i / 28), cy + rr * math.sin(2 * PI * i / 28), z1) for i in range(29)])
    m = 30
    for k in range(m):
        y = y0 + 0.05 + (y1 - y0 - 0.1) * (k + 0.5) / m
        run = []
        for i in range(41):
            x = x0 + (x1 - x0) * i / 40
            v = V(x, y + 0.03 * math.sin(x * 4.5), z1)
            if any(((v.x - a) / 1.15) ** 2 + (v.y - b) ** 2 < (c + 0.29) ** 2 for a, b, c in rocks):
                groove(run)
                run = []
            else:
                run.append(v)
        groove(run)
    decal(deco(p, 'gravel_b', ln))
    scr(p, V(1.75, -2.98, z1), Z, True)
    scr(p, V(2.95, -1.85, z1), Z, min_cx=0.15)
    for i, (cx, cy, r) in enumerate(rocks):
        c = V(cx, cy, z1 + 0.007)
        o, d = thing('rock', ('rock', 'rock_b')[i], c, (r * 0.95, r * 0.85), r * 1.5, lambda q: q.blob(V(0, 0, r * 0.55), (r * 1.1, r, r), seg=14, rings=10, shape=lambda v: V(v.x, v.y, max(v.z, -0.54)) * (1 + 0.24 * noise.noise(v * 1.7 + c))), p, at=(0, 0, r * 1.5))  # noqa: B023
        d('moss', lambda q: [q.blob(V(r * 1.02 * math.cos(a), r * 0.95 * math.sin(a), 0.0), (r * 0.42, r * 0.36, 0.05), seg=8, rings=5) for a in (0.4, 1.7, 3.3, 4.9)])  # noqa: B023
    c = V(2.2, -2.9, z1 + 0.007)

    def rake(q, k):
        monk(q, k)
        a, b = V(-0.2, -0.24, 0.52) * k, V(0.52, -0.52, 0.03) * k
        deco(q, 'wood', Shape().tube([a, b], [0.012, 0.012], seg=6).box(V(0.42, -0.62, 0.0) * k, V(0.6, -0.44, 0.03) * k, 0.004))
        deco(q, 'obi', Shape().cyl(V(0, 0, 0.735) * k, 0.17 * k, 0.09 * k, r2=0.01, seg=18))
    folk('gardener', 'robe', c, 25, 0.62, 'skin', 'short', ((-0.08, -0.2, 0.46), (0.17, -0.3, 0.33)), rake, host=p)
    for x, y in ((1.9, -2.5), (2.9, -2.0)):
        anchor(t, V(x, y, GT), Z)


def cherry():
    c = V(2.85, -0.62, GT + 0.007)
    h = TURF[0.2, YS]
    f = Fine()
    f.px.box(c + V(-0.18, -0.18, 0), c + V(0.18, 0.18, 1.1), 0).box(c + V(-0.2, -0.2, 1.05), c + V(0.2, 0.2, 1.7), 0)

    def trunk(q):
        q.tube([c + V(0, 0, 0), c + V(-0.05, 0.02, 0.3), c + V(0.05, -0.02, 0.7), c + V(-0.02, 0, 1.2)], [0.16, 0.11, 0.1, 0.085], seg=10)
        for a in range(5):
            t = a * 1.26 + 0.4
            q.tube([c + V(0.05 * math.cos(t), 0.05 * math.sin(t), 0.15), c + V(0.17 * math.cos(t), 0.17 * math.sin(t), 0.04), c + V(0.26 * math.cos(t), 0.26 * math.sin(t), -0.02)], [0.065, 0.045, 0.02], seg=6)
        for d in (V(-0.42, -0.25, 0.5), V(0.4, -0.25, 0.55), V(0.33, 0.3, 0.65), V(-0.35, 0.3, 0.6), V(0, 0.0, 0.8)):
            q.tube([c + V(-0.02, 0, 1.05), c + V(0, 0, 1.13) + d * 0.5, c + V(0, 0, 1.15) + d], [0.07, 0.045, 0.018], seg=6)
    f.look(trunk)
    t = part('cherry_trunk', 'bark', f)
    scr(t, c + V(0.18, 0, 0.55), X, True)
    anchor(h, V(c.x, c.y, GT), Z)
    petals = Shape()
    for _ in range(90):
        a, r = RND.uniform(0, 6.28), 0.75 * math.sqrt(RND.random())
        p = V(c.x + r * math.cos(a), c.y + r * math.sin(a), GT + 0.006)
        if p.x < GX1 - 0.05 and p.y > YS + 0.05 and p.x > C.x + PB + 0.05:
            b = RND.uniform(0, 6.28)
            K.leaf(petals, p, V(math.cos(b), math.sin(b), 0) * 0.024, V(-math.sin(b), math.cos(b), 0) * 0.016)
    decal(deco(h, 'blossom', petals))
    lump = lambda v: v * (1 + 0.22 * noise.noise(v * 9))  # noqa: E731
    for s in (-1, 1):
        f = Fine()
        lo, hi = sorted((s * 0.21, s * 0.7))
        f.px.box(c + V(-0.62, lo, 1.15), c + V(0.62, hi, 2.2), 0)
        lo, hi = sorted((s * 0.004, s * 0.55))
        f.px.box(c + V(-0.55, lo, 1.71), c + V(0.55, hi, 2.42), 0)
        balls = [(c + V(x, s * y, z), (a, b, a * 0.9)) for x, y, z, a, b in ((-0.38, 0.34, 1.5, 0.27, 0.28), (0.4, 0.36, 1.55, 0.28, 0.28), (0.02, 0.47, 1.5, 0.29, 0.26), (-0.24, 0.38, 1.86, 0.3, 0.28), (0.28, 0.37, 1.92, 0.3, 0.28), (0.0, 0.25, 2.18, 0.31, 0.25))]
        f.look(lambda q: [q.blob(o, [x * 0.9 for x in w], seg=11, rings=7, shape=lump) for o, w in balls])  # noqa: B023
        p = part('blossom', 'blossom', f)
        a, b, g = Shape(), Shape(), Shape()
        K.foliage((a, b, g), balls, 640, 0.065, RND, (0.4, 0.4, 0.2), droop=0.1)
        for m, q in (('blossom', a), ('blossom_b', b), ('blossom_c', g)):
            decal(deco(p, m, q))
        scr(p, c + V(0.0, s * 0.72, 1.66), Y * s, True)
        scr(p, c + V(0.64, s * 0.38, 1.64), X, min_cx=0.2)
        scr(p, c + V(0.0, s * 0.31, 2.43), Z, min_cx=0.4)
        anchor(t, c + V(0, s * 0.2, 1.42), Y * s)


def pine():
    """An old pine, trained into clouds."""
    c = V(-2.85, -0.45, GT + 0.007)
    h = TURF[GX0, YS]
    f = Fine()
    f.px.box(c + V(-0.18, -0.18, 0), c + V(0.18, 0.18, 0.95), 0)
    path = [c, c + V(0.08, 0.02, 0.25), c + V(-0.08, 0.05, 0.55), c + V(0.1, 0.0, 0.85), c + V(0.0, 0.0, 1.2), c + V(-0.08, 0.0, 1.45)]
    f.look(lambda q: q.tube([V(*p) for p in spline([tuple(p) for p in path], 3)], [0.13 - 0.005 * k for k in range(16)], seg=9))
    pads = [(V(0.36, -0.12, 0.8), 0.3), (V(-0.36, 0.08, 1.0), 0.32), (V(0.3, 0.2, 1.2), 0.3), (V(-0.2, -0.16, 1.42), 0.27), (V(0.02, 0.02, 1.68), 0.3)]
    f.look(lambda q: [q.tube([c + V(0, 0, o.z - 0.22), c + V(o.x * 0.5, o.y * 0.5, o.z - 0.14), c + o - Z * 0.05], [0.055, 0.04, 0.025], seg=6) for o, r in pads])
    t = part('pine_trunk', 'bark', f)
    anchor(h, c - Z * 0.007, Z)
    anchor(t, c + V(0, 0, 0.95), Z)
    f = Fine()
    f.px.box(c + V(-0.6, -0.38, 0.957), c + V(0.6, 0.42, 1.85), 0)
    q0, q1 = Shape(), Shape()
    f.look(lambda q: [q.blob(c + o, (r, r * 0.92, r * 0.4), seg=16, rings=8, shape=lambda v: V(v.x, v.y, max(v.z, -0.35)) * (1 + 0.14 * noise.noise(v * 4 + o))) for o, r in pads])  # noqa: B023
    p = part('pine', 'pine', f)
    for o, r in pads:
        for _ in range(120):
            a, b = RND.uniform(0, 6.28), math.sqrt(RND.random())
            n = V(math.cos(a) * b, math.sin(a) * b, math.sqrt(max(0, 1 - b * b)) * 0.9 + 0.1)
            w = c + o + V(n.x * r, n.y * r * 0.92, n.z * r * 0.4)
            d = (n + V(RND.uniform(-0.4, 0.4), RND.uniform(-0.4, 0.4), 0.5)).normalized() * 0.055
            s = d.cross(V(RND.uniform(-1, 1), RND.uniform(-1, 1), 0.2)).normalized() * 0.016
            K.leaf(q0 if RND.random() < 0.55 else q1, w + d * 0.5, d, s)
    decal(deco(p, 'pine_b', q0))
    decal(deco(p, 'pine', q1))
    scr(p, c + V(-0.6, 0.05, 1.3), -X, True)
    scr(p, c + V(0.0, -0.38, 1.3), -Y, True)
    scr(p, c + V(0.0, 0.05, 1.85), Z, min_cx=0.2)


def teahouse():
    """A bench with a red cloth under a big red umbrella, with somebody who serves tea and a tanuki who wants some."""
    h = TURF[GX0, YS]
    c = V(-2.55, 1.25, GT + 0.007)
    p, d = thing('bench', 'red', c, (0.24, 0.62), 0.26, lambda q: q.box(V(-0.24, -0.62, 0.21), V(0.24, 0.62, 0.26), 0.012).box(V(-0.245, -0.5, 0.06), V(-0.235, 0.5, 0.23), 0).box(V(0.235, -0.5, 0.06), V(0.245, 0.5, 0.23), 0), h, at=(0.02, -0.4, 0.26))
    d('wood_b', lambda q: [q.box(V(x - 0.02, y - 0.02, 0), V(x + 0.02, y + 0.02, 0.21), 0) for x in (-0.19, 0.19) for y in (-0.55, 0.55)])
    d('black', lambda q: q.cyl(V(0.04, 0.02, 0.27), 0.1, 0.016, seg=20))
    d('white', lambda q: q.cyl(V(0.0, 0.02, 0.3), 0.028, 0.045, seg=10))
    d('tea', lambda q: q.cyl(V(0.0, 0.02, 0.324), 0.024, 0.004, seg=10).blob(V(0.075, 0.05, 0.31), (0.02,) * 3, seg=8, rings=6))
    d('blossom', lambda q: q.blob(V(0.075, 0.01, 0.31), (0.02,) * 3, seg=8, rings=6))
    # the umbrella
    c2 = V(-2.98, 1.3, GT + 0.007)
    f = Fine()
    f.px.box(c2 + V(-0.17, -0.17, 0), c2 + V(0.17, 0.17, 0.2), 0)
    f.px.box(c2 + V(-0.03, -0.03, 0.19), c2 + V(0.03, 0.03, 1.4), 0)
    top = c2 + V(0.2, 0, 1.72)
    f.px.cyl(c2 + V(0.2, 0, 1.5), 0.7, 0.25, r2=0.3, seg=12)
    f.look(lambda q: q.tube([c2 + Z * 0.02, c2 + V(0.02, 0, 0.8), top + Z * 0.03], [0.022] * 3, seg=8).box(c2 + V(-0.15, -0.15, 0), c2 + V(0.15, 0.15, 0.06), 0.015))
    u = part('umbrella', 'wood_b', f)
    r, w, rb = Shape(), Shape(), Shape()
    N = 20
    for sh, dz in ((r, 0), (w, -0.012)):
        rim = [sh.bm.verts.new(c2 + V(0.2 + 0.72 * math.cos(2 * PI * i / N), 0.72 * math.sin(2 * PI * i / N), 1.4 + dz)) for i in range(N)]
        mid = [sh.bm.verts.new(c2 + V(0.2 + 0.38 * math.cos(2 * PI * i / N), 0.38 * math.sin(2 * PI * i / N), 1.6 + dz)) for i in range(N)]
        t = sh.bm.verts.new(top + Z * dz)
        for i in range(N):
            j = (i + 1) % N
            fs = [(rim[i], rim[j], mid[j], mid[i]), (mid[i], mid[j], t)]
            for q in fs:
                sh.bm.faces.new(q if dz == 0 else tuple(reversed(q)))
    for i in range(N):
        a = 2 * PI * i / N
        rb.tube([top + Z * 0.004, c2 + V(0.2 + 0.38 * math.cos(a), 0.38 * math.sin(a), 1.606), c2 + V(0.2 + 0.72 * math.cos(a), 0.72 * math.sin(a), 1.405)], [0.006] * 3, seg=3)
        if i % 2 == 0:
            rb.box(c2 + V(0.2 + 0.71 * math.cos(a) - 0.006, 0.71 * math.sin(a) - 0.006, 1.28), c2 + V(0.2 + 0.71 * math.cos(a) + 0.006, 0.71 * math.sin(a) + 0.006, 1.4), 0)
    deco(u, 'red', r)
    deco(u, 'red', K.torus(Shape(), c2 + V(0.2, 0, 1.4), 0.72, 0.012, seg=N, ring=4))
    deco(u, 'white', w)
    decal(deco(u, 'obi', rb))
    deco(u, 'gold', Shape().blob(top + Z * 0.03, (0.04, 0.04, 0.05), seg=10, rings=7))
    scr(u, top, Z, True)
    anchor(h, c2 - Z * 0.007, Z)
    folk('tea_lady', 'kimono', V(-2.06, 0.62, GT + 0.007), 40, 0.6, 'hair', 'bun', ((-0.1, -0.2, 0.42), (0.1, -0.2, 0.42)), lambda q, k: (kimono(q, k, 'kimono', 'red'), deco(q, 'black', Shape().cyl(V(0, -0.24, 0.45) * k, 0.12 * k, 0.014, seg=18)), deco(q, 'white', Shape().cyl(V(-0.04, -0.24, 0.48) * k, 0.028, 0.04, seg=9).cyl(V(0.05, -0.26, 0.48) * k, 0.028, 0.04, seg=9))), host=h)
    # the tanuki: straw hat, bottle, and a belly to drum on
    c = V(-2.35, 2.45, GT + 0.007)
    p, d = thing('tanuki', 'tanuki', c, (0.19, 0.17), 0.5, lambda q: K.blend(q, [(V(0, 0, 0.17), (0.17, 0.15, 0.17)), (V(0, 0, 0.38), (0.115, 0.1, 0.1))], 0.035).blob(V(-0.09, 0.0, 0.47), (0.035, 0.02, 0.035), seg=8, rings=6).blob(V(0.09, 0.0, 0.47), (0.035, 0.02, 0.035), seg=8, rings=6).tube([V(-0.13, -0.02, 0.27), V(-0.2, -0.08, 0.2)], [0.045, 0.035], seg=7).tube([V(0.13, -0.02, 0.27), V(0.16, -0.14, 0.24)], [0.045, 0.035], seg=7).tube([V(0, 0.12, 0.08), V(0.1, 0.24, 0.08), V(0.2, 0.22, 0.12)], [0.05, 0.065, 0.03], seg=8), h, turn=-30, at=(0, 0.0, 0.53))
    d('white', lambda q: q.blob(V(0, -0.06, 0.17), (0.125, 0.11, 0.135), seg=14, rings=9).blob(V(0, -0.075, 0.355), (0.05, 0.05, 0.035), seg=9, rings=6))
    d('tanuki_b', lambda q: [q.blob(V(s * 0.045, -0.078, 0.4), (0.036, 0.025, 0.027), seg=9, rings=6).blob(V(s * 0.08, -0.06, 0.02), (0.05, 0.08, 0.03), seg=8, rings=5) for s in (-1, 1)])
    d('black', lambda q: q.blob(V(0, -0.123, 0.365), (0.017, 0.012, 0.012), seg=7, rings=5))
    d('white', lambda q: [q.blob(V(s * 0.043, -0.1, 0.405), (0.012, 0.008, 0.014), seg=7, rings=5) for s in (-1, 1)] + [q.lathe([(0.04, 0.0), (0.05, 0.04), (0.04, 0.09), (0.016, 0.12), (0.02, 0.15)], V(-0.21, -0.1, 0.06), seg=12)])
    d('obi', lambda q: q.cyl(V(0, 0.02, 0.48), 0.2, 0.08, r2=0.03, seg=18))


def shrine():
    """The little fox shrine on the right, with its fox, and bamboo behind it."""
    h = TURF[0.2, YS]
    c = V(2.85, 0.95, GT + 0.007)

    def look(q):
        q.box(V(-0.3, -0.28, 0.0), V(0.3, 0.28, 0.06), 0.012)
        for x in (-0.22, 0.22):
            for y in (-0.2, 0.2):
                q.box(V(x - 0.025, y - 0.025, 0.06), V(x + 0.025, y + 0.025, 0.62), 0.004)
        q.box(V(-0.2, 0.0, 0.2), V(0.2, 0.2, 0.62), 0).box(V(-0.24, -0.22, 0.18), V(0.24, 0.22, 0.22), 0.006)
    p, d = thing('shrine', 'verm', c, (0.36, 0.34), 0.8, look, h, turn=60, at=(0.0, -0.2, 0.8), more=())
    n = 8
    rf = lambda s, i, d_: V(0, s * 0.42 * i / n, 0.95 - 0.36 * (1 - (1 - i / n) ** 1.6) - d_)  # noqa: E731
    d('tile_c', lambda q: [K.slab_into(q.bm, [[rf(s, i, 0) + X * x for x in (-0.36, 0.36)] for i in range(n + 1)], [[rf(s, i, 0.04) + X * x for x in (-0.36, 0.36)] for i in range(n + 1)]) for s in (-1, 1)] and q.cyl(V(0, 0, 0.96), 0.03, 0.8, axis=X, seg=10))
    d('gold', lambda q: [q.box(V(-0.18, -0.008, 0.24), V(-0.01, 0.0, 0.56), 0).box(V(0.01, -0.008, 0.24), V(0.18, 0.0, 0.56), 0)] + [bar(q, V(s * 0.3, 0, 0.93), V(s * 0.3, t * 0.1, 1.08), 0.022, side=X) for s in (-1, 1) for t in (-1, 1)])
    d('white', lambda q: [q.box(V(s * 0.35 - 0.004, -0.2, 0.62), V(s * 0.35 + 0.004, 0.2, 0.7), 0) for s in (-1, 1)])
    d('red', lambda q: q.tube([V(0, -0.23, 0.62), V(0.01, -0.24, 0.28)], [0.016, 0.02], seg=7).blob(V(0, -0.23, 0.62), (0.035,) * 3, seg=9, rings=6))
    d('stone', lambda q: q.box(V(-0.17, -0.4, 0.0), V(0.17, -0.27, 0.05), 0.01))
    # the fox sits beside it, with a red bib
    c2 = V(3.05, 0.2, GT + 0.007)
    p, d = thing('fox', 'fox', c2, (0.165, 0.17), 0.36, lambda q: K.blend(q, [(V(0, 0.05, 0.1), (0.085, 0.115, 0.1)), (V(0, -0.01, 0.2), (0.06, 0.07, 0.12)), (V(0, -0.05, 0.36), (0.066, 0.06, 0.055)), (V(0, -0.13, 0.34), (0.026, 0.05, 0.024))], 0.03) or [q.tube([V(s * 0.04, -0.06, 0.2), V(s * 0.04, -0.09, 0.0)], [0.03, 0.022], seg=7).cyl(V(s * 0.042, -0.03, 0.44), 0.028, 0.09, r2=0.003, seg=6) for s in (-1, 1)] and q.tube([V(0, 0.14, 0.05), V(0.03, 0.24, 0.1), V(0.02, 0.24, 0.25), V(-0.02, 0.2, 0.38)], [0.035, 0.065, 0.06, 0.008], seg=9), h, turn=35, at=(0, 0.02, 0.36))
    d('red', lambda q: q.cyl(V(0, -0.025, 0.29), 0.066, 0.035, seg=14, r2=0.058).prism([V(-0.06, -0.085, 0.28), V(0.06, -0.085, 0.28), V(0, -0.1, 0.17)], V(0, -0.012, 0)))
    d('black', lambda q: q.blob(V(0, -0.18, 0.345), (0.012, 0.01, 0.01), seg=6, rings=4) and [q.blob(V(s * 0.03, -0.1, 0.375), (0.012, 0.006, 0.006), seg=6, rings=4) for s in (-1, 1)])
    # bamboo
    c = V(2.72, 2.35, GT + 0.007)
    f = Fine()
    f.px.box(c + V(-0.5, -0.45, 0), c + V(0.55, 0.5, 1.6), 0)
    st = [(RND.uniform(-0.45, 0.5), RND.uniform(-0.4, 0.45), RND.uniform(1.5, 2.35), RND.uniform(-0.12, 0.12), RND.uniform(-0.1, 0.1)) for _ in range(17)]
    f.look(lambda q: [q.tube([c + V(x, y, -0.02), c + V(x + a * 0.4, y + b * 0.4, hh * 0.6), c + V(x + a * 1.6, y + b * 1.6, hh)], [0.03, 0.026, 0.01], seg=7) for x, y, hh, a, b in st])
    p = part('bamboo', 'bamboo', f)
    jt, l1, l2 = Shape(), Shape(), Shape()
    for x, y, hh, a, b in st:
        for k in range(1, 8):
            z = k * 0.2
            if z < hh * 0.6:
                t = z / (hh * 0.6)
                jt.cyl(c + V(x + a * 0.4 * t, y + b * 0.4 * t, z), 0.034, 0.012, seg=7)
        for _ in range(26):
            t = RND.uniform(0.45, 1.0)
            o = c + V(x + a * 1.6 * t, y + b * 1.6 * t, hh * t)
            g = RND.uniform(0, 6.28)
            d = V(math.cos(g), math.sin(g), RND.uniform(-0.8, 0.1)).normalized() * RND.uniform(0.07, 0.12)
            K.leaf(l1 if RND.random() < 0.5 else l2, o + d * 1.1, d, d.cross(Z).normalized() * 0.017)
    deco(p, 'bamboo_b', jt)
    decal(deco(p, 'bamboo_b', l1))
    decal(deco(p, 'bamboo', l2))
    scr(p, c + V(0.55, 0, 0.8), X, True)
    scr(p, c + V(0.0, 0.5, 0.8), Y, min_cx=0.1)
    anchor(h, c - Z * 0.007, Z)


def visitors():
    t = TURF[XS, GY0]
    z = GT + 0.007
    lantern(V(C.x - 0.77, -1.45, z), t)
    lantern(V(C.x + 0.77, -1.45, z), t)
    # a child feeds the koi, a tourist takes the picture everybody takes
    folk('child', 'shirt', V(-0.4, -1.98, z), -70, 0.46, 'hair', 'tails', ((-0.16, -0.12, 0.3), (0.12, -0.24, 0.42)), lambda q, k: deco(q, 'floor', Shape().box(V(-0.22, -0.19, 0.28) * k, V(-0.1, -0.1, 0.38) * k, 0.01)), legs='denim', host=t)

    def tourist(q, k):
        deco(q, 'black', Shape().box(V(-0.07, -0.29, 0.56) * k, V(0.07, -0.22, 0.65) * k, 0.008).cyl(V(0, -0.31, 0.605) * k, 0.032 * k, 0.06 * k, axis=Y, seg=12))
        deco(q, 'pack', Shape().box(V(-0.1, 0.08, 0.28) * k, V(0.1, 0.2, 0.54) * k, 0.03))
        deco(q, 'white', Shape().blob(V(0, 0.01, 0.7) * k, (0.09 * k, 0.09 * k, 0.05 * k), seg=12, rings=7).cyl(V(0, -0.09, 0.69) * k, 0.07 * k, 0.012, seg=12))
    folk('tourist', 'pack', V(0.86, -2.25, z), 200, 0.62, 'hair', 'short', ((-0.07, -0.22, 0.6), (0.07, -0.22, 0.6)), tourist, legs='denim', host=t)
    # up on the third roof somebody is not supposed to be there
    k, x, r = 2, 0.0, E[2] - 0.17
    c = at(1, r, x, roof_z(k, x, r) + 0.03)
    p = folk('ninja', 'black', c, 35, 0.52, 'black', 'short', ((-0.24, -0.1, 0.42), (0.2, -0.16, 0.34)), lambda q, k: (deco(q, 'black', Shape().blob(V(0, 0.0, 0.655) * k, (0.088 * k, 0.088 * k, 0.085 * k), seg=14, rings=9).blob(V(0, -0.03, 0.57) * k, (0.075 * k, 0.07 * k, 0.045 * k), seg=12, rings=7)), deco(q, 'red', Shape().cyl(V(0, 0, 0.35) * k, 0.125 * k, 0.04 * k, seg=14).tube([V(0.03, 0.08, 0.6) * k, V(0.1, 0.2, 0.62) * k, V(0.12, 0.34, 0.55) * k], [0.02 * k, 0.03 * k, 0.012 * k], seg=6)), deco(q, 'iron', Shape().tube([V(-0.14, 0.1, 0.3) * k, V(0.16, 0.13, 0.72) * k], [0.014, 0.014], seg=6))), legs='black')
    sk = Shape().box(V(-0.055, -0.093, 0.62) * (0.52 / 0.72), V(0.055, -0.07, 0.655) * (0.52 / 0.72), 0.008)
    ey = Shape()
    for s in (-1, 1):
        ey.blob(V(s * 0.03, -0.094, 0.638) * (0.52 / 0.72), (0.008, 0.005, 0.009), seg=6, rings=4)
    for m, q in (('skin', sk), ('black', ey)):
        deco(p, m, place(q, p.matrix_world))


# ===================================================================== the dragon =====================================================================
def dragon():
    c = V(1.86, GY0 + 0.5, 0.477)
    pts = [(0.98, 0.3, 0.05, 0.02), (0.75, 0.36, 0.07, 0.05), (0.35, 0.36, 0.1, 0.08), (-0.2, 0.36, 0.12, 0.1), (-0.66, 0.24, 0.12, 0.11), (-0.72, -0.02, 0.12, 0.115), (-0.42, -0.18, 0.12, 0.12), (0.05, -0.19, 0.125, 0.12), (0.4, -0.08, 0.16, 0.115), (0.42, 0.13, 0.26, 0.105), (0.12, 0.2, 0.34, 0.1), (-0.12, 0.12, 0.42, 0.092), (-0.3, 0.02, 0.43, 0.085), (-0.42, -0.08, 0.38, 0.08)]
    P = spline(pts, 5)
    f = Fine()
    f.px.box(c + V(-0.84, -0.31, 0), c + V(0.54, 0.46, 0.5), 0)
    f.look(lambda q: q.tube([c + V(*p[:3]) for p in P], [p[3] for p in P], seg=12))
    h = c + V(-0.46, -0.16, 0.34)
    hd = at_(h, 12, 1.12)
    f.look(lambda q: place_into(q, hd, lambda s: K.blend(s, [(V(0, 0.02, 0.03), (0.1, 0.11, 0.085)), (V(0, -0.12, 0.0), (0.07, 0.11, 0.055)), (V(0, -0.21, 0.0), (0.066, 0.045, 0.05))], 0.03)))
    p = part('dragon', 'dragon', f)
    sp, sc = Shape(), Shape()
    n = len(P)
    for i in range(2, n - 2, 1):
        a, b = c + V(*P[i][:3]), c + V(*P[i + 1][:3])
        d = (b - a).normalized()
        r = P[i][3]
        s = d.cross(Z).normalized()
        up = s.cross(d).normalized()
        sp.prism([a + up * r * 0.9 - d * 0.035, a + up * r * 0.9 + d * 0.035, a + up * (r + 0.065) - d * 0.03], s * 0.012)
        for t in (-1.15, -0.55, 0.0, 0.55, 1.15):      # scales in rows, light ones low down
            w = s * math.sin(t + (0.27 if i % 2 else 0)) + up * math.cos(t + (0.27 if i % 2 else 0))
            K.leaf(sc, a + w * (r + 0.004), -d * 0.034, w.cross(d) * 0.024, 0.006, -w)
    decal(deco(p, 'dragon_c', sc))
    deco(p, 'mane', sp)
    k = Shape()
    for s in (-1, 1):
        k.tube([hd @ V(s * 0.05, 0.07, 0.1), hd @ V(s * 0.09, 0.15, 0.16), hd @ V(s * 0.08, 0.27, 0.2)], [0.02, 0.016, 0.004], seg=6)
        k.tube([hd @ V(s * 0.08, 0.13, 0.15), hd @ V(s * 0.13, 0.14, 0.2)], [0.012, 0.003], seg=5)
    deco(p, 'horn', k)
    m = Shape()
    for i in range(14):
        a = -0.4 + i * (PI + 0.8) / 13
        o = V(0.09 * math.cos(a), 0.06, 0.03 + 0.08 * math.sin(a))
        m.tube([hd @ o, hd @ (o * 1.5 + V(0, 0.08, 0)), hd @ (o * 1.7 + V(0, 0.2, 0.0))], [0.024, 0.02, 0.004], seg=5)
    for s in (-1, 1):
        m.tube([hd @ V(s * 0.055, -0.2, 0.02), hd @ V(s * 0.15, -0.24, 0.05), hd @ V(s * 0.24, -0.16, -0.02), hd @ V(s * 0.3, -0.2, -0.1)], [0.011, 0.01, 0.008, 0.003], seg=5)
        m.blob(hd @ V(s * 0.05, -0.04, 0.115), (0.03, 0.03, 0.014), seg=7, rings=5)
    deco(p, 'mane', m)
    y = Shape()
    for s in (-1, 1):
        y.tube([hd @ V(s * 0.08, -0.075, 0.06), hd @ V(s * 0.078, -0.055, 0.046), hd @ V(s * 0.085, -0.03, 0.055)], [0.006] * 3, seg=5)
        y.blob(hd @ V(s * 0.028, -0.245, 0.028), (0.011, 0.011, 0.009), seg=6, rings=4)
    deco(p, 'black', y)
    g = Shape()                                  # a claw over the edge, and one round the pearl
    for x, y_ in ((-0.25, -0.33), (0.25, -0.3)):
        for i in range(3):
            g.tube([c + V(x - 0.05 + i * 0.05, y_ + 0.05, 0.05), c + V(x - 0.06 + i * 0.06, y_ - 0.03, 0.04), c + V(x - 0.06 + i * 0.06, y_ - 0.06, 0.0)], [0.02, 0.018, 0.004], seg=5)
    deco(p, 'horn', g)
    scr(p, c + V(0.05, -0.31, 0.2), -Y, True)
    # its hoard: one pearl on a heap of coins from the wishing well
    o = V(c.x + 0.83, GY0 + 0.44, 0.477)
    p, d = thing('pearl', 'gold', o, (0.22, 0.2), 0.34, lambda q: q.blob(V(0, 0, 0.0), (0.24, 0.2, 0.12), seg=16, rings=9), at=(0, -0.2, 0.19), n=(0, -1, 0))
    d('gold', lambda q: [q.cyl(V(math.cos(a) * r, math.sin(a) * r * 0.8, 0.12 * math.sqrt(max(0, 1 - (r / 0.24) ** 2)) + 0.006), 0.03, 0.009, axis=V(math.cos(a) * r * 3, math.sin(a) * r * 3, 1), seg=9) for a, r in ((k * 2.4, 0.04 + 0.2 * (k / 34) ** 0.6) for k in range(34))])
    d('pearl', lambda q: q.blob(V(0, 0, 0.2), (0.1,) * 3, seg=20, rings=13))


def place_into(q, fr, fn):
    """Draws fn(shape) round the origin, and adds it to q moved by fr."""
    s = Shape()
    fn(s)
    place(s, fr)
    q.bm.from_mesh(_mesh(s))


# ===================================================================== build =====================================================================
ground()
pond()
island()
bridge()
platform()
for k_ in range(5):
    floor(k_)
    if k_:
        balustrade(k_)
    for s_ in range(4):
        wall(k_, s_)
    roof(k_)
hall()
tearoom()
scriptorium()
bedroom()
bell()
spire()
torii()
gravel()
cherry()
pine()
teahouse()
shrine()
visitors()
dragon()
B.join()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.6, edge=0.12, grime=0.08, base=0.96, grain={'floor': ((3, 8, 8), 0.16), 'wood': ((5, 5, 5), 0.18), 'soil': ((1.4, 1.4, 6), 0.2), 'rock': ((1.4, 1.4, 6), 0.22), 'stone': ((3, 3, 3), 0.16), 'gravel': ((9, 9, 9), 0.1), 'tile': ((4, 4, 4), 0.14)})
B.save(ROOT, 'pagoda')
