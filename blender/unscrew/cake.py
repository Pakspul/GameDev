"""The layer cake for Unscrew's realism mode. It takes the place of the 3D view's cake (genCake): a wedding cake of four tiers on a marble
worktop, and the bakers who are building it are as big as your finger.

Nothing is static: the worktop and the drawers under it come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/cake.blend and exports games/unscrew/real/cake.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/cake.py   (docs/UNSCREW-BLENDER.md)

A slice is out already, so you can see the layers, and somebody in the middle who is waiting to jump out. In the chocolate tier a mouse, in
the red one the ring. Round it a scaffold of breadsticks and wafers, a crane made of a candy cane, a cup of cocoa with somebody afloat on
a marshmallow. In the drawers the night shift, asleep in matchboxes.

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * the cake points up or away from its middle, never down;
  * what stands on the worktop points up, or away from the cake;
  * what stands on something hides its anchors: tier > board > lid > sponge > plate > foot > marble > drawers > plinth.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, frame, sb, bx, decal, place, at_, facing  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1840)
PI = math.pi
D2R = PI / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'icing': ('#fdf3e6', 0.6), 'icing_b': ('#f6bccb', 0.6), 'glaze': ('#d8436a', 0.22), 'choc': ('#5b3322', 0.25), 'choc_b': ('#7a4a30', 0.4), 'pearl': ('#fffaf2', 0.25, 0.15), 'gold': ('#e2b04a', 0.28, 0.75),
    'sponge': ('#f3cf82', 0.95), 'sponge_b': ('#6e4430', 0.95), 'sponge_c': ('#b03a3f', 0.95), 'cream': ('#fffaf0', 0.65), 'jam': ('#c22f4c', 0.3), 'lemon': ('#f5d64e', 0.4),
    'rose': ('#ec7f9c', 0.75), 'rose_b': ('#f9d3da', 0.75), 'leaf': ('#7fae5c', 0.8), 'leaf_b': ('#a5c97a', 0.8),
    'marble': ('#eef0ef', 0.2, 0.05), 'vein': ('#c3c9cc', 0.3), 'china': ('#fbfdfd', 0.15), 'china_b': ('#5f8fc0', 0.2), 'lace': ('#fffdf8', 0.95),
    'paint': ('#8fbfb0', 0.55), 'paint_b': ('#77a697', 0.6), 'oak': ('#d3a468', 0.7), 'oak_b': ('#a8763f', 0.75), 'inside': ('#e6cfa6', 0.85), 'brass': ('#e0b04c', 0.28, 0.75), 'steel': ('#c9cfd4', 0.25, 0.7), 'iron': ('#4a4e56', 0.5, 0.4),
    'wafer': ('#e0ac68', 0.85), 'wafer_b': ('#c48b4a', 0.85), 'stick': ('#c07a38', 0.6), 'salt': ('#ffffff', 0.7), 'straw': ('#e2354a', 0.35), 'seed': ('#f7d774', 0.5), 'cherry': ('#b3202f', 0.15), 'mac': ('#a9d18e', 0.75), 'mac_b': ('#f3b26b', 0.75), 'mac_c': ('#c9a3dc', 0.75), 'cane': ('#ffffff', 0.25), 'cane_b': ('#d93a44', 0.25), 'gum': ('#f28fb0', 0.5), 'gum_b': ('#6fc3d8', 0.5), 'gum_c': ('#2e2a2c', 0.5),
    'milk': ('#fffef8', 0.3), 'glass': ('#d3ecf0', 0.05, 0.1, 0, 0.26), 'cocoa': ('#8a5638', 0.25), 'marsh': ('#fff4f4', 0.85), 'marsh_b': ('#f9c9d2', 0.85), 'sugar': ('#ffffff', 0.9),
    'skin': ('#eab891', 0.7), 'hair': ('#6a4329', 0.9), 'hair_b': ('#e3b45c', 0.9), 'grey': ('#e4e1da', 0.95), 'black': ('#25262b', 0.5), 'white': ('#fdfaf4', 0.6), 'coat_a': ('#f7f5ef', 0.85), 'coat_b': ('#5f9fc8', 0.85), 'coat_c': ('#f0a63c', 0.85), 'denim': ('#4c6289', 0.9), 'red': ('#d94a38', 0.5), 'suit': ('#33363f', 0.8), 'mouse': ('#a39b93', 0.9), 'pink': ('#f4a9b8', 0.7),
    'match': ('#3f7fb8', 0.7), 'quilt': ('#d86a5a', 0.9), 'quilt_b': ('#6d9a5a', 0.9), 'quilt_c': ('#e8b84a', 0.9), 'lamp': ('#ffe2a0', 0.4, 0, 1.0), 'gem': ('#bdf0ff', 0.05, 0.1, 0.35), 'velvet': ('#3c4a8f', 0.9), 'plan': ('#3f73b5', 0.8), 'ant': ('#3a2620', 0.5), 'foil': ('#d8dde2', 0.2, 0.7),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    k.setdefault('gap', 0.007)
    return K.thing(B, *a, **k)


# ===================================================================== the plan =====================================================================
C = V(0, 0.22, 0)                                 # the middle of the cake
G0, G1 = 0.25, 0.46                               # the plinth
W0, W1 = 0.466, 1.30                              # the walls of the cabinet
M0, M1 = 1.306, 1.50                              # the marble
MX, MY = 3.85, 3.3
TZ = M1 + 0.007                                   # what stands on the marble
P0, P1 = 1.95, 2.11                               # the plate of the cake stand
PR = 2.52
CUT, CUTW = -62 * D2R, 16 * D2R                   # the slice that's out: the middle and half its angle
# every tier: radius, underside, top of the sponge, top of the lid, hollow, thickness of the icing
T = [(2.2, 2.116, 3.044, 3.2, 0.78, 0.15), (1.62, 3.372, 4.104, 4.26, 0.5, 0.15), (1.06, 5.172, 5.784, 5.94, 0.32, 0.155), (0.62, 6.108, 6.52, 6.676, 0.0, 0.17)]
BO = [None, (1.7, 3.206, 3.366), (1.16, 5.006, 5.166), (0.68, 5.946, 6.102)]     # the boards under the upper tiers: radius, underside, top


def E(a):
    return V(math.cos(a), math.sin(a), 0)


def P(a, r, z):
    return C + E(a) * r + Z * z


def tang(a):
    return V(-math.sin(a), math.cos(a), 0)


MARBLE = {}


def top_at(x, y):
    for (x0, x1, y0, y1), p in MARBLE.items():
        if x0 <= x <= x1 and y0 <= y <= y1:
            return p
    raise ValueError((x, y))


def stand(name, m, x, y, half, h, look, **k):
    """Something on the marble."""
    return thing(name, m, V(x, y, TZ), half, h, look, top_at(x, y), **k)


def cuts(a0, a1, r, st=0.16):
    return max(2, math.ceil((a1 - a0) * r / st))


def ring(f, a0, a1, r0, r1, z0, z1, st=0.16, nz=1, rnd=0.0):
    """A piece of a round slab between two angles, radii and heights; rnd rounds its upper outer edge."""
    n = cuts(a0, a1, r1, st)
    co = (max(2, math.ceil((a1 - a0) / (7 * D2R))), 1)
    if rnd:
        def top(a, s):
            r = r0 + (r1 - r0) * s
            d = max(0.0, r - (r1 - rnd)) / rnd
            return P(a, r - rnd * 0.15 * d ** 3, z1 - rnd * (1 - math.sqrt(max(0.0, 1 - (0.94 * d) ** 2))))
        ss = [0.0, 0.4, 0.75, 1 - rnd / (r1 - r0), 1 - rnd * 0.5 / (r1 - r0), 1 - rnd * 0.2 / (r1 - r0), 1.0]
        A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        K.slab_into(f.bm, [[top(a, s) for s in ss] for a in A], [[P(a, r0 + (r1 - r0) * s, z0) for s in ss] for a in A])
        px = f.px
    else:
        K.shell(f, lambda a, z: P(a, r1, z), lambda a, z: P(a, r0, z), (a0, a1), (z0, z1), (n, nz), co)
        return f
    K.shell(px, lambda a, z: P(a, r1, z), lambda a, z: P(a, r0, z), (a0, a1), (z0, z1), co)
    return f


def split(a0, a1, n, gap, r):
    """n pieces from a0 to a1 with a gap between them, in units at radius r."""
    s = (a1 - a0) / n
    g = gap / 2 / r
    return [(a0 + k * s + g, a0 + (k + 1) * s - g) for k in range(n)]


def spot(a0, a1, seams, k=0):
    """The angle in a0..a1, away from its ends, that lies the furthest from the seams of what covers it: the k-th best, well apart."""
    m = (a1 - a0) * 0.2
    c = [a0 + m + (a1 - a0 - 2 * m) * i / 40 for i in range(41)]
    far = lambda a: min([abs((a - s + PI) % (2 * PI) - PI) for s in seams] + [9])  # noqa: E731
    out = []
    for _ in range(k + 1):
        q = [a for a in c if all(abs(a - b) > (a1 - a0) * 0.3 for b in out)] or c
        out.append(max(q, key=lambda a: min(far(a), 0.4) - 0.01 * abs(a - (a0 + a1) / 2)))
    return out[k]


# ===================================================================== the worktop =====================================================================
def worktop():
    PX, PY = 3.62, 3.08
    plinth = {}
    for i, (x0, x1) in enumerate(((-PX, -0.004), (0.004, PX))):
        for j, (y0, y1) in enumerate(((-PY, 0.096), (0.104, PY))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            p = part('plinth', 'oak_b', bx(x0, x1, y0, y1, G0, G1, 0.7), bev=0.02)
            plinth[i, j] = p
            for a, b, mc in ((0.95, 0.75, 0), (-0.95, -0.75, 0), (0.95, -0.75, 0.45)):
                scr(p, V(xm + a, ym + b, G0), -Z, not mc, mc)
            scr(p, V(xm - 0.8, y0 if j == 0 else y1, 0.305), Y * sy, min_cx=0.25)
    WX, WY, t = 3.72, 3.18, 0.16
    # back, sides and the partition: painted boards, with panels let in
    walls = []
    for x0, x1 in ((-WX, -0.004), (0.004, WX)):
        p = part('back', 'paint', bx(x0, x1, WY - t, WY, W0, W1, 0.6), bev=0.012)
        xm = (x0 + x1) / 2
        q = Shape()
        for a, b, c, d in ((x0 + 0.2, x1 - 0.2, W0 + 0.12, W0 + 0.14), (x0 + 0.2, x1 - 0.2, W1 - 0.14, W1 - 0.12), (x0 + 0.2, x0 + 0.22, W0 + 0.14, W1 - 0.14), (x1 - 0.22, x1 - 0.2, W0 + 0.14, W1 - 0.14)):
            sb(q, a, b, WY - 0.004, WY + 0.012, c, d)
        deco(p, 'paint_b', q)
        scr(p, V(xm + 0.9, WY, 0.868), Y, True)
        scr(p, V(xm - 0.9, WY, 0.868), Y, min_cx=0.1)
        scr(p, V(xm, WY, 0.868), Y, min_cx=0.3)
        walls += [(p, xm + 1.0, WY - t / 2), (p, xm - 0.9, WY - t / 2)]
    for s in (-1, 1):
        a, b = sorted((s * (WX - t), s * WX))
        for y0, y1 in ((-WY + t + 0.006, -0.004), (0.004, WY - t - 0.006)):
            p = part('side', 'paint', bx(a, b, y0, y1, W0, W1, 0.6), bev=0.012)
            q = Shape()
            for c, d, e, f in ((y0 + 0.2, y1 - 0.2, W0 + 0.12, W0 + 0.14), (y0 + 0.2, y1 - 0.2, W1 - 0.14, W1 - 0.12), (y0 + 0.2, y0 + 0.22, W0 + 0.14, W1 - 0.14), (y1 - 0.22, y1 - 0.2, W0 + 0.14, W1 - 0.14)):
                sb(q, min(s * (WX - 0.004), s * (WX + 0.012)), max(s * (WX - 0.004), s * (WX + 0.012)), c, d, e, f)
            deco(p, 'paint_b', q)
            ym = (y0 + y1) / 2
            scr(p, V(s * WX, ym + 0.7, 0.868), X * s, True)
            scr(p, V(s * WX, ym - 0.7, 0.868), X * s, min_cx=0.12)
            walls.append((p, s * (WX - t / 2), ym + 0.6))
    p = part('partition', 'inside', bx(-0.08, 0.08, -WY + t + 0.01, WY - t - 0.01, W0, W1, 0.6))
    walls += [(p, 0, -1.5), (p, 0, 1.9)]
    for y0, y1 in ((-0.2, -0.04),):
        for x0, x1 in ((-WX + t + 0.01, -0.09), (0.09, WX - t - 0.01)):
            p = part('partition', 'inside', bx(x0, x1, y0, y1, W0, W1, 0.6))
            walls += [(p, (x0 + x1) / 2 + 0.9, (y0 + y1) / 2), (p, (x0 + x1) / 2 - 0.9, (y0 + y1) / 2)]
    # two deep drawers at the front
    for x0, x1, s in ((-WX, -0.012, -1), (0.012, WX, 1)):
        xm = (x0 + x1) / 2
        p = part('drawer', 'paint', bx(x0, x1, -WY, -WY + t, W0, W1, 0.45), bev=0.02)
        deco(p, 'paint_b', Shape().box(V(x0 + 0.17, -WY - 0.012, W0 + 0.13), V(x1 - 0.17, -WY + 0.01, W1 - 0.13), 0.008))
        deco(p, 'paint', Shape().box(V(x0 + 0.26, -WY - 0.024, W0 + 0.2), V(x1 - 0.26, -WY + 0.01, W1 - 0.2), 0.012))
        q = Shape()
        K.blend(q, [(V(xm, -WY - 0.06, 0.9), (0.2, 0.07, 0.07))], 0.03)
        for a in (-0.15, 0.15):
            q.cyl(V(xm + a, -WY - 0.03, 0.92), 0.03, 0.05, axis=Y, seg=10)
        deco(p, 'brass', q)
        for a, mc in ((-1.2, 0), (1.2, 0), (0.62, 0.3)):
            scr(p, V(xm + a, -WY - 0.024, 0.868), -Y, not mc, mc)
        walls.append((p, xm + 0.6 * s, -WY + t / 2))
    night_shift(plinth[0, 0])
    tools(plinth[1, 0])
    stores(plinth[0, 1], plinth[1, 1])
    # the marble
    ys = 0.22
    xs = (-MX, -1.3, 1.3, MX)
    for j, (y0, y1) in enumerate(((-MY, ys), (ys, MY))):
        for i in range(3):
            x0, x1 = xs[i] + (0.004 if i else 0), xs[i + 1] - (0.004 if i < 2 else 0)
            a, b = y0 + (0.004 if j else 0), y1 - (0 if j else 0.004)
            p = part('marble', 'marble', bx(x0, x1, a, b, M0, M1, 0.4), bev=0.022)
            MARBLE[xs[i], xs[i + 1], y0, y1] = p
            q = Shape()
            for _ in range(5):
                u, v = RND.uniform(x0 + 0.2, x1 - 0.2), a + 0.05
                w = RND.uniform(0.004, 0.011)
                pts = []
                while v < b - 0.05 and x0 + 0.04 < u < x1 - 0.04:
                    pts.append((u, v))
                    u += RND.gauss(0.06, 0.09)
                    v += RND.uniform(0.12, 0.25)
                for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
                    k = w * RND.uniform(0.5, 1.3)
                    q.bm.faces.new([q.bm.verts.new((s, t_, M1 + 0.002)) for s, t_ in ((u0 - w, v0), (u0 + w, v0), (u1 + k, v1), (u1 - k, v1))])
                    w = k
            if q.bm.faces:
                decal(deco(p, 'vein', q))
            else:
                q.bm.free()
            xm, ym, z = (x0 + x1) / 2, (a + b) / 2, (M0 + M1) / 2
            scr(p, V(xm + 0.45, a if j == 0 else b, z), Y * (-1, 1)[j], True)
            scr(p, V(xm - 0.45, a if j == 0 else b, z), Y * (-1, 1)[j], min_cx=0.2)
            if i != 1:
                s = -1 if i == 0 else 1
                scr(p, V(s * MX, ym - 0.6, z), X * s, True)
                scr(p, V(s * MX, ym + 0.6, z), X * s, min_cx=0.15)
    for p, x, y in walls:
        anchor(p, V(x, y, W1), Z)


FL = G1 + 0.007


def night_shift(host):
    """The left drawer: three matchboxes with a baker in each, and a lantern."""
    for i, (x, m, hr) in enumerate(((-2.95, 'quilt', 'hair'), (-2.05, 'quilt_b', 'grey'), (-1.15, 'quilt_c', 'hair_b'))):
        def tray(q):
            q.box(V(-0.29, -0.6, 0), V(0.29, 0.6, 0.3), 0.012)
        p, d = thing('matchbox', 'match', V(x, -2.18, FL), (0.29, 0.6), 0.3, tray, host, turn=(-3, 2, -2)[i], at=(0, -0.6, 0.17), n=(0, -1, 0))
        d('white', lambda q: q.box(V(-0.27, -0.58, 0.29), V(0.27, 0.58, 0.32), 0.008))
        d('oak_b', lambda q: [q.box(V(s * 0.292 - 0.004, -0.55, 0.05), V(s * 0.292 + 0.004, 0.55, 0.25)) for s in (-1, 1)], True)
        d('cream', lambda q: K.pillow(q, V(0, 0.38, 0.37), (0.42, 0.28, 0.13), n=8))
        d(m, lambda q: K.blend(q, [(V(0, -0.2, 0.34), (0.22, 0.36, 0.13)), (V(0.02, -0.5, 0.36), (0.12, 0.07, 0.11))], 0.05))
        d('skin', lambda q: q.blob(V(0.0, 0.33, 0.45), (0.08, 0.088, 0.08), seg=12, rings=8).blob(V(0, 0.31, 0.53), (0.016, 0.018, 0.02), seg=6, rings=4).blob(V(-0.13, 0.13, 0.43), (0.032,) * 3, seg=7, rings=5))
        d(hr, lambda q: q.blob(V(0.0, 0.39, 0.46), (0.085, 0.07, 0.08), seg=10, rings=6))
        d('black', lambda q: [q.box(V(s * 0.03 - 0.013, 0.262, 0.485), V(s * 0.03 + 0.013, 0.27, 0.489)) for s in (-1, 1)])
    p, d = thing('lantern', 'brass', V(-0.45, -2.45, FL), (0.13, 0.13), 0.4, lambda q: q.cyl(V(0, 0, 0.02), 0.12, 0.04, seg=14).cyl(V(0, 0, 0.35), 0.12, 0.05, r2=0.05, seg=14), host, mc=0.35)
    d('lamp', lambda q: q.blob(V(0, 0, 0.17), (0.075, 0.075, 0.12), seg=12, rings=8))


def tools(host):
    """The right drawer: what a baker of the ordinary size keeps there."""
    p, d = thing('rolling_pin', 'oak', V(2.2, -2.62, FL), (0.95, 0.2), 0.4, lambda q: K.turned(q, [(0.0, -0.85), (0.17, -0.85), (0.19, -0.8), (0.2, 0), (0.19, 0.8), (0.17, 0.85), (0, 0.85)], V(0, 0, 0.2), axis=X, seg=20), host, at=(0.45, -0.2, 0.2), n=(0, -1, 0), more=(((-0.45, -0.2, 0.2), (0, -1, 0), 0.4),))
    d('red', lambda q: [K.turned(q, [(0.0, 0.84), (0.05, 0.86), (0.065, 0.95), (0.06, 1.12), (0.03, 1.18), (0, 1.18)], V(0, 0, 0.2), axis=X * s, seg=12) for s in (-1, 1)])

    def star(q, o, r, n, h, sh=0.55):
        pts = [o + V(math.sin(PI * k / n) * r * (1 if k % 2 == 0 else sh), 0, math.cos(PI * k / n) * r * (1 if k % 2 == 0 else sh)) for k in range(2 * n)]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            bar(q, a, b, h, 0.014, side=Y)
    p, d = thing('cutters', 'steel', V(0.62, -2.6, FL), (0.33, 0.17), 0.56, lambda q: (star(q, V(0, 0, 0.35), 0.34, 5, 0.26), q.box(V(-0.2, 0.09, 0.0), V(0.2, 0.11, 0.2), 0.004)), host, at=(0, -0.17, 0.41), n=(0, -1, 0))
    d('straw', lambda q: q.cyl(V(0, -0.11, 0.41), 0.22, 0.12, axis=Y, seg=20, bev=0.02))
    p, d = thing('nozzles', 'red', V(1.0, -1.3, FL), (0.55, 0.3), 0.18, lambda q: q.box(V(-0.55, -0.3, 0), V(0.55, 0.3, 0.18), 0.02), host, at=(0.3, 0, 0.18))
    d('steel', lambda q: [q.cyl(V(-0.42 + 0.2 * i, 0.12 * (-1) ** i, 0.27), 0.085, 0.2, r2=0.03, seg=12) for i in range(3)])
    p, d = thing('whisk', 'oak_b', V(2.6, -1.25, FL), (0.8, 0.22), 0.36, lambda q: K.turned(q, [(0.0, -0.8), (0.05, -0.79), (0.06, -0.5), (0.045, -0.15), (0, -0.15)], V(0, 0, 0.2), axis=X, seg=12), host, turn=-8, at=(-0.45, 0, 0.27))

    def wires(q):
        for k in range(4):
            a = PI * k / 4
            q.tube([V(-0.15, 0, 0.2)] + [V(-0.15 + 0.85 * math.sin(PI * i / 12) ** 0.9 if i <= 6 else 0.7 - 0.85 * (1 - math.sin(PI * i / 12) ** 0.9), math.cos(a) * 0.2 * math.sin(2 * PI * i / 12) * 1.0, 0.2 + math.sin(a) * 0.17 * math.sin(2 * PI * i / 12)) for i in range(1, 12)] + [V(-0.15, 0, 0.2)], [0.009] * 13, seg=5)
    d('steel', wires)


def stores(left, right):
    """Behind the drawers, for who goes round the back: sugar lumps, a bar of chocolate, jam."""
    p, d = thing('sugar_lumps', 'sugar', V(-2.6, 2.1, FL), (0.5, 0.34), 0.56, lambda q: [q.box(V(-0.5 + 0.34 * i + 0.17 * k + 0.004 * j, -0.32 + 0.33 * j, 0.281 * k), V(-0.18 + 0.34 * i + 0.17 * k, -0.01 + 0.33 * j, 0.281 * k + 0.278), 0.02) for k in range(2) for i in range(3 - k) for j in range(2)], left, at=(0, 0.33, 0.4), n=(0, 1, 0))
    p, d = thing('chocolate', 'choc', V(-1.0, 2.1, FL), (0.6, 0.34), 0.2, lambda q: (q.box(V(-0.6, -0.34, 0.03), V(0.6, 0.34, 0.12), 0.01), [q.box(V(-0.58 + 0.29 * i, -0.32 + 0.215 * j, 0.11), V(-0.32 + 0.29 * i, -0.125 + 0.215 * j, 0.18), 0.02) for i in range(4) for j in range(3)]), left, at=(0.3, 0, 0.2))
    d('foil', lambda q: q.box(V(-0.66, -0.37, 0), V(0.05, 0.37, 0.09), 0.02))
    d('red', lambda q: q.box(V(-0.68, -0.38, -0.002), V(-0.28, 0.38, 0.2), 0.02))
    p, d = thing('jam_jar', 'jam', V(1.1, 2.15, FL), (0.3, 0.3), 0.7, lambda q: q.cyl(V(0, 0, 0.27), 0.27, 0.5, seg=22, bev=0.04), right, at=(0, 0.3, 0.36), n=(0, 1, 0))
    d('glass', lambda q: q.lathe([(0.27, 0.0), (0.3, 0.05), (0.3, 0.5), (0.25, 0.57), (0.0, 0.57)], seg=22))
    d('quilt', lambda q: q.lathe([(0.35, 0.5), (0.27, 0.6), (0.26, 0.66), (0.0, 0.68)], seg=22))
    d('white', lambda q: q.box(V(-0.17, 0.29, 0.1), V(0.17, 0.302, 0.44), 0.003))
    p, d = thing('flour', 'cream', V(2.6, 2.1, FL), (0.42, 0.3), 0.6, lambda q: K.pillow(q, V(0, 0, 0.3), (0.95, 0.66, 0.6), n=12, plump=0.25), right, at=(0, 0.31, 0.3), n=(0, 1, 0), mc=0.2)


# ===================================================================== the cake =====================================================================
LID = {}


def layers(host, a0, a1, r0, r1, z0, z1, n, fill):
    """Cream or jam between the sponges, a hair proud of them."""
    for k in range(1, n):
        z = z0 + (z1 - z0) * k / n
        q = Fine()
        ring(q, a0 - 0.006 / r1, a1 + 0.006 / r1, r0 - 0.008, r1 - 0.004, z - 0.03, z + 0.03, 0.3)
        deco(host, fill[k % len(fill)], q)


def drips(host, m, a0, a1, r, z, seed, base=0.07, most=0.17):
    """Glaze that ran down over the edge of a lid."""
    rng = random.Random(seed)
    n = max(3, round((a1 - a0) * r / 0.27))
    amp = [rng.choice((0.2, 0.45, 0.75, 1.0)) * rng.uniform(0.8, 1.1) for _ in range(n)]
    N = n * 6
    grid = []
    for i in range(N + 1):
        t = i / N * n
        k = min(int(t), n - 1)
        L = base + most * amp[k] * min(1.0, 1.15 * math.sin(PI * (t - k)) ** 1.6)
        a = a0 + (a1 - a0) * i / N
        up = 0.5 - 0.5 * math.cos(2 * PI * (t - k))
        row = [P(a, r - 0.03, z - 0.006), P(a, r + 0.004, z - 0.03)] + [P(a, r + 0.01 + 0.016 * up * s, z - 0.03 - (L - 0.03) * s) for s in (0.45, 0.88)] + [P(a, r + 0.002, z - L)]
        grid.append(row)
    sh = Shape()                 # one skin is enough: nobody sees behind it
    vs = [[sh.bm.verts.new(p) for p in row] for row in grid]
    for a, b in zip(vs, vs[1:]):
        for j in range(len(a) - 1):
            sh.bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])).smooth = True
    deco(host, m, sh)


def dots(sh, a0, a1, r, z, d, s, flat=1.0, skip=(), seg=7, rings=4):
    """A string of icing pearls."""
    n = max(1, round((a1 - a0) * r / d))
    for k in range(n):
        a = a0 + (a1 - a0) * (k + 0.5) / n
        if any(abs((a - b + PI) % (2 * PI) - PI) * r < w for b, w in skip):
            continue
        sh.blob(P(a, r, z), (s, s, s * flat), seg=seg, rings=rings)
    return sh


def shells(sh, a0, a1, r, z, d, s):
    """A piped border: fat drops that lean on each other."""
    n = max(1, round((a1 - a0) * r / d))
    for k in range(n):
        a = a0 + (a1 - a0) * (k + 0.5) / n
        q = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(-0.5, 3, 'X') @ Matrix.Diagonal((s * 0.9, s * 1.25, s))
        sh.blob(P(a, r, z), (1, 1, 1), seg=7, rings=4, shape=lambda v: q @ v)  # noqa: B023
    return sh


def swag(sh, a0, a1, r, z, dip, w=0.026, n=10):
    pts = [P(a0 + (a1 - a0) * i / n, r + w * 0.6, z - dip * math.sin(PI * i / n)) for i in range(n + 1)]
    return sh.tube(pts, [w * (0.6 + 0.6 * math.sin(PI * i / n)) for i in range(n + 1)], seg=6)


def rosette(sh, o, r, n=Z, turns=2.2):
    """A swirl of cream from a star nozzle."""
    fr = K.frame_at(o, n).to_3x3()
    o = Vector(o)
    A, H = 24, 4
    rows = []
    for i in range(H + 1):
        t = i / H
        q = r * (1.02 * math.cos(t * PI / 2) ** 0.8 * (1 - 0.25 * t) + 0.03)
        rows.append([sh.bm.verts.new(o + fr @ V(math.cos(a) * w, math.sin(a) * w, r * 1.35 * t ** 1.15)) for a, w in
                     ((2 * PI * k / A, q * (1 + 0.17 * math.cos(6 * 2 * PI * k / A - turns * 2.6 * t * PI))) for k in range(A))])
    for a, b in zip(rows, rows[1:]):
        for k in range(A):
            sh.bm.faces.new((a[k], a[(k + 1) % A], b[(k + 1) % A], b[k])).smooth = True
    sh.bm.faces.new(rows[-1])
    return sh


def rose(q, o, r, n, seed=0.0):
    """A sugar rose: petals round a bud, on n."""
    fr = K.frame_at(o, n).to_3x3()
    o = Vector(o)
    for ring_, (cnt, rad, h, open_) in enumerate(((3, 0.3, 0.95, 0.12), (4, 0.55, 0.8, 0.35), (5, 0.85, 0.55, 0.75))):
        for k in range(cnt):
            a = 2 * PI * k / cnt + ring_ * 0.7 + seed
            w = PI / cnt * 1.35
            grid = []
            for i in range(4):
                u = -1 + 2 * i / 3
                b = a + w * u
                row = []
                for j in range(3):
                    v = j / 2
                    rr = r * rad * (0.45 + 0.55 * v + open_ * 0.35 * v * v) * (1 - 0.08 * abs(u))
                    row.append(o + fr @ V(math.cos(b) * rr, math.sin(b) * rr, r * (h * v * (1 - 0.35 * u * u) - 0.05 - open_ * 0.18 * v * v)))
                grid.append(row)
            K.sheet(q, grid, r * 0.05)
    return q.blob(o + fr @ V(0, 0, r * 0.4), (r * 0.2, r * 0.2, r * 0.45), seg=7, rings=5)


def leaves(q, o, r, n, count, seed=0):
    fr = K.frame_at(o, n).to_3x3()
    for k in range(count):
        a = 2 * PI * k / count + seed
        d = fr @ V(math.cos(a), math.sin(a), 0.16)
        s = fr @ V(-math.sin(a), math.cos(a), 0)
        m = d.cross(s)
        c = Vector(o) + d * r * 1.15
        L = r * 0.55
        q.prism([c - d * L, c - d * L * 0.2 + s * L * 0.42, c + d * L, c - d * L * 0.2 - s * L * 0.42], m * 0.012)
    return q


def tier(k, icing, glaze, sponge, fill, nw, np, nl, a0, a1, turn=0.0):
    """One tier: sponges, the icing round them and a lid with glaze. Returns the sponges."""
    r, z0, z1, z2, hol, th = T[k]
    zl = z1 + 0.006
    full = a1 - a0 > 2 * PI - 0.01
    W = split(a0, a1, nw, 0.008, r)
    Q = split(a0 + turn, a1 + turn, np, 0.012, r) if full else split(a0, a1, np, 0.012, r)
    L = split(a0 + turn * 0.6, a1 + turn * 0.6, nl, 0.012, r) if full else split(a0, a1, nl, 0.012, r)
    ri = r - th - 0.006
    qs, ls = [x for p in Q for x in p], [x for p in L for x in p]
    zm = (z0 + z1) / 2
    wedges = []
    for i, (b0, b1) in enumerate(W):
        f = Fine()
        n = 4 if k == 0 else 3
        for j in range(n):
            ring(f, b0, b1, max(hol, 0.05), ri, z0 + (z1 - z0) * j / n + (0.028 if j else 0), z0 + (z1 - z0) * (j + 1) / n - (0.028 if j < n - 1 else 0), 0.24, 1)
        f.px.bm.free()
        f.px = Shape()
        co = (max(2, math.ceil((b1 - b0) / (7 * D2R))), 1)
        if full and nw == 1:
            f.px.cyl(C + Z * (z0 + z1) / 2, ri, z1 - z0, seg=32)
        else:
            K.shell(f.px, lambda a, z: P(a, ri, z), lambda a, z: P(a, max(hol, 0.05), z), (b0, b1), (z0, z1), co)
        s = part('sponge', sponge, f)
        layers(s, b0, b1, max(hol, 0.05), ri, z0, z1, n, fill)
        for j in range((2, 2, 1, 0)[k]):
            a = spot(b0, b1, qs, j)
            if j and min(abs((a - x + PI) % (2 * PI) - PI) for x in qs) * ri < 0.2:
                continue
            scr(s, P(a, ri, zm), E(a), j == 0, 0.2 * j)
        a = spot(b0, b1, ls)
        anchor(s, P(a, (max(hol, 0.05) + ri) / 2 + 0.08 if k < 3 else 0, z1), Z)
        wedges.append(s)
    panels = []
    for i, (b0, b1) in enumerate(Q):
        p = part('icing', icing, ring(Fine(), b0, b1, r - th, r, z0 + 0.002, z1, 0.13, 3), bev=0.02, seg=1)
        panels.append((p, b0, b1))
    lids = []
    for i, (b0, b1) in enumerate(L):
        f = ring(Fine(), b0, b1, 0.03, r + 0.012, zl, z2, 0.15, 1, rnd=0.07)
        if full and nl == 1:
            f.px.bm.free()
            f.px = Shape().cyl(C + Z * (zl + z2) / 2, r + 0.01, z2 - zl, seg=32)
        p = part('lid', glaze, f)
        drips(p, glaze, b0 + 0.004, b1 - 0.004, r + 0.012, z2 - 0.045, 10 * k + i, base=0.12, most=0.16 if k < 2 else 0.1)
        lids.append((p, b0, b1))
    LID[k] = lids
    return wedges, panels, lids


def lid_at(k, a):
    for p, b0, b1 in LID[k]:
        if (a - b0) % (2 * PI) <= b1 - b0:
            return p
    raise ValueError((k, a))


def cake():
    # ----- the stand: a foot and a plate in three pieces
    f = Fine()
    K.turned(f, [(0.0, 0.0), (1.0, 0.0), (1.02, 0.04), (0.96, 0.1), (0.72, 0.16), (0.6, 0.24), (0.62, 0.32), (0.8, 0.4), (0.86, 0.436), (0.0, 0.436)], C + Z * TZ, seg=44, coarse=24)
    foot = part('foot', 'china', f)
    deco(foot, 'china_b', K.torus(Shape(), C + Z * (TZ + 0.29), 0.6, 0.02, seg=40, ring=6))
    q = Shape()
    n = 28
    for i in range(n):       # a paper doily
        a, b = 2 * PI * i / n, 2 * PI * (i + 1) / n
        pts = [P(a, 0.98, 0), P(a, 1.42, 0)] + [P(a + (b - a) * j / 6, 1.42 + 0.1 * math.sin(PI * j / 6), 0) for j in range(1, 6)] + [P(b, 1.42, 0), P(b, 0.98, 0)]
        q.bm.faces.new([q.bm.verts.new(p + Z * (M1 + 0.005)) for p in pts])
    decal(deco(foot, 'lace', q))
    for y in (-0.55, 0.55):
        anchor(top_at(0, C.y + y), C + V(0, y, M1), Z)
    plates = []
    for i, (b0, b1) in enumerate(split(30 * D2R, 390 * D2R, 3, 0.01, PR)):
        p = part('plate', 'china', ring(Fine(), b0, b1, 0.04, PR, P0, P1, 0.13, 1, rnd=0.05))
        q = Shape()
        K.skin(q, lambda a, r: (P(a, r, P1), Z), (b0 + 0.01, b1 - 0.01), (PR - 0.13, PR - 0.1), (16, 1), 0.004)
        decal(deco(p, 'china_b', q))
        m = (b0 + b1) / 2
        q = Shape()                          # a scalloped rim
        for j in range(14):
            a = b0 + (b1 - b0) * (j + 0.5) / 14
            if abs(a - m) > 0.12 and abs(abs(a - m) - 0.7) > 0.12:
                q.cyl(P(a, PR - 0.015, P0 + 0.06), 0.15, 0.06, seg=12, bev=0.012)
        deco(p, 'china', q)
        zm = (P0 + P1) / 2
        scr(p, P(m, PR, zm), E(m), True)
        for s, mc in ((-0.7, 0.15), (0.7, 0.4)):
            scr(p, P(m + s, PR, zm), E(m + s), min_cx=mc)
        plates.append((p, b0, b1))
        anchor(foot, P(m, 0.5, TZ + 0.436), Z)

    def plate_at(a):
        return next(p for p, b0, b1 in plates if (a - b0) % (2 * PI) <= b1 - b0)
    # ----- the lowest tier: vanilla with raspberry, a slice short
    a0, a1 = CUT + CUTW, CUT - CUTW + 2 * PI
    w, ps, ls = tier(0, 'icing', 'glaze', 'sponge', ('cream', 'jam'), 5, 6, 5, a0, a1)
    r, z0, z1, z2 = T[0][:4]
    for i, (p, b0, b1) in enumerate(ps):
        m = (b0 + b1) / 2
        d = 0.56 / r
        zs = 2.55
        scr(p, P(m - d, r, zs), E(m - d), True)
        scr(p, P(m + d, r, zs), E(m + d), min_cx=0.1)
        q = shells(Shape(), b0 + 0.01, b1 - 0.01, r + 0.02, z0 + 0.05, 0.12, 0.066)
        deco(p, 'icing_b', q)
        q = Shape()
        for c in (b0 + 0.035, m, b1 - 0.035):
            q.tube([P(c, r + 0.004, z0 + 0.14), P(c, r + 0.004, z1 - 0.2)], [0.016, 0.016], seg=5)
        for c in (b0 + 0.035, m, b1 - 0.035):
            for j in range(3):
                q.blob(P(c, r + 0.012, z0 + 0.22 + 0.09 * j), (0.024,) * 3, seg=6, rings=4)
        deco(p, 'pearl', q)
        q = Shape()
        for c, e in ((b0 + 0.035, m), (m, b1 - 0.035)):
            swag(q, c, e, r, z0 + 0.36, 0.14, 0.02)
        deco(p, 'glaze', q)
    for i, (b0, b1) in enumerate(split(a0, a1, 5, 0.008, r)):      # the plate is held by the sponges
        m = (b0 + b1) / 2
        for c in (m - 0.25, m + 0.25):
            if all(abs((c - e + PI) % (2 * PI) - PI) > 0.15 for _, e0, e1 in plates for e in (e0, e1)):
                anchor(plate_at(c), P(c, 1.5, P1), Z)
                break
    ring_, big = 1.95, []
    for i, (p, b0, b1) in enumerate(ls):
        m = (b0 + b1) / 2
        d = 0.3
        scr(p, P(m - d, ring_, z2), Z, i % 2 == 0, 0 if i % 2 == 0 else 0.1)
        if i not in (3, 4, 0):      # there's somebody standing on the others
            scr(p, P(m + d, ring_, z2), Z, i % 2 == 1)
        anchor(p, P(m if i != 1 else m + 0.2, 1.25, z2), Z)
        big += [m - d, m + d]
        q, c = Shape(), Shape()
        for a in (m, b0 + 0.09, b1 - 0.09):
            rosette(q, P(a, ring_ + 0.05, z2 - 0.01), 0.12)
            c.blob(P(a, ring_ + 0.05, z2 + 0.17), (0.055,) * 3, seg=8, rings=6)
        deco(p, 'cream', q)
        deco(p, 'cherry', c)
    # ----- who's in the middle of it, and the prop under the board
    c = V(C.x, C.y, P1 + 0.007)

    def party(p, k):
        deco(p, 'glaze', Shape().tube([V(0, 0, 0.36) * k, V(0, 0, 0.18) * k], [0.12 * k, 0.17 * k], seg=12))
        deco(p, 'gold', Shape().tube([V(0.17, -0.12, 0.6) * k, V(0.13, -0.24, 0.63) * k, V(0.12, -0.3, 0.64) * k], [0.012 * k, 0.02 * k, 0.05 * k], seg=8))
        deco(p, 'mac_b', Shape().cyl(V(0, 0.01, 0.73) * k, 0.07 * k, 0.05 * k, r2=0.05 * k, seg=10))
    a = CUT
    K.folk(B, 'surprise', 'glaze', 'skin', c, math.degrees(math.atan2(math.cos(a), -math.sin(a))), 0.72, 'hair_b', 'long', ((-0.13, -0.17, 0.5), (0.17, -0.12, 0.57)), party)
    ca = CUT - 0.13                          # to one side, so you can see who's in there
    q = P(ca, 1.62, P1 + 0.007)
    fr = facing(q, E(CUT))
    f = Fine()
    f.px.box(V(-0.17, 0, -0.17), V(0.17, 0.5, 0.17), 0, fr)
    f.look(lambda s: [s.cyl(q + Z * h, 0.185, 0.24, seg=22, bev=0.05) for h in (0.12, 0.375)])
    f.px.box(V(-0.06, 0.49, -0.06), V(0.06, 1.06, 0.06), 0, fr)
    pr = part('prop', 'marsh_b', f)
    cane(pr, [q + Z * 0.48, q + Z * 0.7, q + Z * 1.03], 0.06, 3.2)
    deco(pr, 'wafer', Shape().box(V(-0.16, 1.02, -0.16), V(0.16, 1.075, 0.16), 0.01, fr))
    scr(pr, fr @ V(0, 0.4, 0.17), E(CUT), True)
    anchor(plate_at(ca), P(ca, 1.62, P1), Z)
    # ----- the second tier: chocolate
    boards = {}
    for k in (1, 2, 3):
        rb, b0, b1 = BO[k]
        n = 2 if k == 1 else 1
        for i in range(n):
            if n == 1:
                f = Fine().cyl(C + Z * (b0 + b1) / 2, rb, b1 - b0, seg=48)
                f.px.bm.free()
                f.px = Shape().cyl(C + Z * (b0 + b1) / 2, rb, b1 - b0, seg=30)
                p = part('board', 'gold', f, bev=0.015, seg=1)
            else:
                p = part('board', 'gold', ring(Fine(), i * PI + 0.35 + 0.002, (i + 1) * PI + 0.35 - 0.002, 0.03, rb, b0, b1, 0.14), bev=0.015, seg=1)
            boards[k, i] = p
    w, ps, ls = tier(1, 'icing_b', 'choc', 'sponge_b', ('cream', 'choc_b'), 4, 5, 4, 0.35, 0.35 + 2 * PI, 0.5)
    r, z0, z1, z2 = T[1][:4]
    for i in (0, 1):
        for a in (0.35 + PI * i + PI / 4, 0.35 + PI * i + 3 * PI / 4):
            anchor(boards[1, i], P(a, 1.05, BO[1][2]), Z)
    for i, (p, b0, b1) in enumerate(ps):
        m = (b0 + b1) / 2
        d = 0.5 / r
        zs = 3.67
        for s, mc in ((-1, 0), (1, 0.12)):
            scr(p, P(m + s * d, r, zs), E(m + s * d), not mc, mc)
        q = dots(Shape(), b0 + 0.01, b1 - 0.01, r + 0.014, z0 + 0.03, 0.085, 0.042)
        for j in range(int((b1 - b0) * r / 0.17)):         # little dots all over, clear of the screws
            for h in range(4):
                a = b0 + (j + (0.75 if h % 2 else 0.25)) * 0.17 / r + 0.02
                zz = z0 + 0.14 + 0.13 * h
                if a < b1 - 0.02 and all((P(a, r, zz) - P(m + s * d, r, zs)).length > 0.25 for s in (-1, 1)):
                    q.blob(P(a, r + 0.003, zz), (0.016,) * 3, seg=5, rings=3)
        deco(p, 'pearl', q)
    for i, (p, b0, b1) in enumerate(ls):
        m = (b0 + b1) / 2
        for d, mc in ((-0.4, 0), (0.4, 0.2)):
            scr(p, P(m + d, 1.31, z2), Z, not mc, mc)
        q = Shape()
        for a in (m, b0 + 0.05 if i % 2 else b1 - 0.05):
            rosette(q, P(a, 1.36, z2 - 0.01), 0.1)
        deco(p, 'icing', q)
        dt = dots(Shape(), b0 + 0.02, b1 - 0.02, 1.57, z2 + 0.005, 0.12, 0.03, 0.8, [(m + d, 0.33) for d in (-0.4, 0.4)] + [(m, 0.15)])
        deco(p, 'gold', dt)
    # a mouse in the chocolate, asleep on a hazelnut
    c = V(C.x, C.y, BO[1][2] + 0.007)
    f = Fine()
    f.px.box(c + V(-0.19, -0.18, 0), c + V(0.19, 0.18, 0.3), 0)
    f.look(lambda q: K.blend(q, [(c + V(-0.03, 0.02, 0.13), (0.17, 0.15, 0.13)), (c + V(0.1, -0.08, 0.13), (0.09, 0.08, 0.075)), (c + V(0.16, -0.14, 0.1), (0.04, 0.04, 0.035))], 0.035))
    f.look(lambda q: [q.cyl(c + V(0.05 + 0.1 * i, -0.02 - 0.05 * i, 0.22), 0.055, 0.014, axis=V(0.5, -0.8, 0.3), seg=12) for i in (0, 1)])
    p = part('mouse', 'mouse', f)
    deco(p, 'pink', Shape().tube([c + V(-0.18, 0.06, 0.05), c + V(-0.24, -0.08, 0.03), c + V(-0.1, -0.2, 0.03), c + V(0.06, -0.21, 0.03)], [0.018, 0.016, 0.012, 0.006], seg=6).blob(c + V(0.19, -0.165, 0.1), (0.014,) * 3, seg=6, rings=4))
    deco(p, 'sponge', Shape().blob(c + V(0.27, 0.12, 0.05), (0.05, 0.04, 0.035), seg=7, rings=4).blob(c + V(-0.2, 0.22, 0.04), (0.06, 0.05, 0.035), seg=7, rings=4))
    scr(p, c + V(-0.03, 0.02, 0.262), Z, True)
    # ----- pillars, with a fountain of chocolate between them
    zp = z2 + 0.007
    for i in range(5):
        a = -90 * D2R + 36 * D2R + 2 * PI * i / 5
        o = P(a, 0.8, 0)
        f = Fine()
        fr = Matrix.Translation(o) @ Matrix.Rotation(a, 4, 'Z')
        f.px.box(V(-0.17, -0.17, zp), V(0.17, 0.17, 5.0), 0, fr)
        f.look(lambda q: q.box(V(-0.17, -0.17, zp), V(0.17, 0.17, zp + 0.05), 0.012, fr).box(V(-0.17, -0.17, 4.955), V(0.17, 0.17, 5.0), 0.012, fr))
        f.look(lambda q: q.lathe([(0.15, zp + 0.05), (0.15, zp + 0.08), (0.11, zp + 0.11), (0.1, zp + 0.14), (0.085, 4.86), (0.12, 4.89), (0.15, 4.93), (0.15, 4.955)], o, seg=16))
        p = part('pillar', 'pearl', f)
        q = Shape()
        for j in range(8):
            t = 2 * PI * j / 8
            q.tube([o + V(math.cos(t) * 0.094, math.sin(t) * 0.094, zp + 0.16), o + V(math.cos(t) * 0.082, math.sin(t) * 0.082, 4.85)], [0.014, 0.012], seg=4)
        deco(p, 'icing', q)
        anchor(p, o + Z * 5.0, Z)
        anchor(lid_at(1, a), o + Z * z2, Z)
    o = V(C.x, C.y, zp)
    f = Fine().cyl(o + Z * 0.1, 0.4, 0.2, seg=24)
    f.px.box(o + V(-0.17, -0.17, 0.19), o + V(0.17, 0.17, 0.56), 0)
    f.look(lambda q: q.lathe([(0.4, 0.2), (0.44, 0.24), (0.4, 0.24), (0.36, 0.2), (0.07, 0.19), (0.06, 0.55), (0.0, 0.56)], o, seg=28))
    p = part('fountain', 'gold', f)
    q = Shape().cyl(o + Z * 0.215, 0.385, 0.02, seg=26)
    for rr, zz, dz in ((0.27, 0.36, 0.14), (0.17, 0.5, 0.12)):
        q.lathe([(rr, zz - dz), (rr + 0.012, zz - dz), (rr + 0.012, zz), (rr - 0.02, zz + 0.03), (0.04, zz + 0.045), (0.04, zz + 0.02), (rr - 0.02, zz)], o, seg=26)
    deco(p, 'choc', q)
    scr(p, o + Z * 0.562, Z, True)
    # ----- the third tier: red velvet, with the ring in it
    w, ps, ls = tier(2, 'icing', 'glaze', 'sponge_c', ('cream',), 3, 4, 2, 0.2, 0.2 + 2 * PI, 0.65)
    r, z0, z1, z2 = T[2][:4]
    for i in range(3):
        a = 0.2 + 2 * PI * (i + 0.5) / 3
        anchor(boards[2, 0], P(a, 0.64, BO[2][2]), Z)
    for a in (-1.2, 1.9):
        scr(boards[2, 0], P(a, BO[2][0], (BO[2][1] + BO[2][2]) / 2), E(a), min_cx=0.3)
    for i, (p, b0, b1) in enumerate(ps):
        m = (b0 + b1) / 2
        d = 0.37
        for s, mc in ((-1, 0), (1, 0.15)):
            scr(p, P(m + s * d, r, 5.46), E(m + s * d), not mc, mc)
        q = shells(Shape(), b0 + 0.01, b1 - 0.01, r + 0.012, z0 + 0.035, 0.08, 0.042)
        deco(p, 'icing_b', q)
        q = Shape()
        for c in (b0 + 0.06, m, b1 - 0.06):
            q.blob(P(c, r + 0.01, 5.56), (0.032,) * 3, seg=7, rings=5).blob(P(c, r + 0.01, 5.47), (0.024,) * 3, seg=6, rings=4).blob(P(c, r + 0.01, 5.4), (0.018,) * 3, seg=6, rings=4)
        deco(p, 'gold', q)
    for i, (p, b0, b1) in enumerate(ls):
        m = (b0 + b1) / 2
        for d, mc in ((-0.75, 0), (0.75, 0), (0.0, 0.25)):
            scr(p, P(m + d, 0.9, z2), Z, not mc, mc)
        anchor(p, P(m, 0.36, z2), Z)
        q = Shape()
        for a in (m - 0.38, m + 0.38):
            rosette(q, P(a, 0.9, z2 - 0.01), 0.075)
        deco(p, 'cream', q)
    o = V(C.x, C.y, BO[2][2] + 0.007)
    f = Fine()
    f.px.box(o + V(-0.18, -0.18, 0), o + V(0.18, 0.18, 0.24), 0)
    f.look(lambda q: K.pillow(q, o + Z * 0.13, (0.44, 0.44, 0.24), n=12, plump=0.3))
    p = part('ring', 'velvet', f)
    deco(p, 'gold', K.torus(Shape(), o + Z * 0.235, 0.235, 0.02, seg=30, ring=7))
    deco(p, 'gem', Shape().cyl(o + V(0, -0.235, 0.27), 0.02, 0.04, r2=0.05, seg=8, smooth=False).cyl(o + V(0, -0.235, 0.305), 0.05, 0.03, r2=0.03, seg=8, smooth=False))
    scr(p, o + Z * 0.245, Z, True)
    # ----- the smallest tier: lemon
    w, ps, ls = tier(3, 'icing_b', 'icing', 'sponge', ('lemon', 'cream'), 1, 3, 1, 0.5, 0.5 + 2 * PI, 0.4)
    r, z0, z1, z2 = T[3][:4]
    anchor(boards[3, 0], P(0, 0, BO[3][2]), Z)
    for i, (p, b0, b1) in enumerate(ps):
        m = (b0 + b1) / 2
        scr(p, P(m - 0.52, r, 6.33), E(m - 0.52), True)
        scr(p, P(m + 0.52, r, 6.33), E(m + 0.52), min_cx=0.1)
        deco(p, 'gold', dots(Shape(), b0 + 0.01, b1 - 0.01, r + 0.01, z0 + 0.025, 0.075, 0.034, seg=6))
    top = ls[0][0]
    topper(top, z2)
    flowers(z2)
    return plate_at


def cane(host, pts, r, twist=4.0, m=('cane', 'cane_b')):
    """A stick of candy along pts, with a stripe wound round it."""
    pts = [Vector(p) for p in pts]
    N, S = 12, 12
    path = []
    L = 0.0
    for a, b in zip(pts, pts[1:]):
        n = max(1, round((b - a).length / 0.09))
        for i in range(n):
            path.append((a + (b - a) * i / n, L + (b - a).length * i / n))
        L += (b - a).length
    path.append((pts[-1], L))
    q = {k: Shape() for k in m}
    up = None
    rows = []
    for i, (p, s) in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0]).normalized()
        a = up - t * up.dot(t) if up else t.orthogonal()
        a.normalize()
        up = a
        b = t.cross(a)
        w = s * twist
        rows.append([p + (a * math.cos(2 * PI * k / N + w) + b * math.sin(2 * PI * k / N + w)) * r for k in range(N)])
    vs = {}

    def vert(c, i, k):
        if (c, i, k) not in vs:
            vs[c, i, k] = q[c].bm.verts.new(rows[i][k])
        return vs[c, i, k]
    for i in range(len(rows) - 1):
        for k in range(N):
            c = m[1] if (k // 3) % 2 else m[0]
            f = q[c].bm.faces.new((vert(c, i, k), vert(c, i, (k + 1) % N), vert(c, i + 1, (k + 1) % N), vert(c, i + 1, k)))
            f.smooth = True
    for i in (0, len(rows) - 1):
        q[m[0]].bm.faces.new([q[m[0]].bm.verts.new(p) for p in (rows[i] if i else reversed(rows[i]))])
    return [deco(host, c, s) for c, s in q.items()]


def topper(host, z):
    o = V(C.x, C.y, z + 0.007)
    b = o + V(0, 0.33, 0)
    f = Fine().box(b + V(-0.42, -0.16, 0), b + V(0.42, 0.17, 0.05), 0)
    f.px.box(b + V(-0.17, -0.16, 0.04), b + V(0.17, 0.17, 0.98), 0)
    pts = [V(-0.38, 0, 0.04), V(-0.38, 0, 0.45)] + [V(-0.38 * math.cos(PI * i / 8), 0, 0.45 + 0.42 * math.sin(PI * i / 8)) for i in range(1, 8)] + [V(0.38, 0, 0.45), V(0.38, 0, 0.04)]
    f.look(lambda q: q.tube([b + p for p in pts], [0.022] * len(pts), seg=7))
    f.look(lambda q: [bar(q, b + V(-0.38, 0, 0.12 + 0.12 * i), b + V(0.38, 0, 0.12 + 0.12 * i), 0.01) for i in range(5)])
    p = part('arch', 'icing', f)
    lf, r1, r2 = Shape(), Shape(), Shape()
    rng = random.Random(4)
    for i in range(30):
        t = i / 29 * (len(pts) - 1)
        k = min(int(t), len(pts) - 2)
        q = b + pts[k].lerp(pts[k + 1], t - k) + V(rng.uniform(-0.03, 0.03), rng.uniform(-0.05, 0.03), rng.uniform(-0.02, 0.03))
        n = V(rng.uniform(-0.5, 0.5), -1, rng.uniform(-0.2, 0.6))
        leaves(lf, q, 0.045, n, 4, rng.uniform(0, 6))
        if i % 3:
            (r1 if i % 2 else r2).blob(q + n.normalized() * 0.02, (0.042, 0.042, 0.042), seg=7, rings=5)
    deco(p, 'leaf', lf)
    deco(p, 'rose', r1)
    deco(p, 'rose_b', r2)
    q = Shape()
    q.box(b + V(-0.17, -0.16, 0.86), b + V(0.17, 0.17, 0.98), 0.03)
    deco(p, 'icing_b', q)
    scr(p, b + V(0, 0, 0.98), Z, True)
    anchor(host, V(b.x, b.y, z), Z)

    def bride(p, k):
        deco(p, 'lace', Shape().lathe([(0.24 * k, 0.0), (0.22 * k, 0.06 * k), (0.13 * k, 0.32 * k), (0.12 * k, 0.4 * k), (0.0, 0.4 * k)], seg=18))
        deco(p, 'white', K.sheet(Shape(), [[V((0.1 + 0.05 * j / 5) * math.sin(-1.2 + 2.4 * i / 8), 0.075 + (0.05 + 0.05 * j / 5) * math.cos(-1.2 + 2.4 * i / 8), 0.7 - 0.48 * j / 5) * k for j in range(6)] for i in range(9)], 0.006))
        q = Shape()
        for i in range(6):
            q.blob(V(0.035 * math.cos(i), -0.17 + 0.02 * math.sin(i * 2), 0.37 + 0.035 * math.sin(i)) * k, (0.03 * k,) * 3, seg=6, rings=4)
        deco(p, 'rose', q)

    def groom(p, k):
        deco(p, 'white', Shape().box(V(-0.035, -0.115, 0.33) * k, V(0.035, -0.08, 0.52) * k, 0.005))
        deco(p, 'red', Shape().blob(V(-0.02, -0.115, 0.51) * k, (0.02 * k, 0.01 * k, 0.014 * k), seg=6, rings=4).blob(V(0.02, -0.115, 0.51) * k, (0.02 * k, 0.01 * k, 0.014 * k), seg=6, rings=4))
        deco(p, 'suit', Shape().cyl(V(0, 0.01, 0.71) * k, 0.12 * k, 0.016 * k, seg=16).cyl(V(0, 0.01, 0.73) * k, 0.08 * k, 0.05 * k, seg=14))
    for x, nm, coat, leg, hr, st, arms, ex, t in ((-0.27, 'bride', 'lace', 'lace', 'hair', 'bun', ((-0.06, -0.16, 0.36), (0.06, -0.16, 0.36)), bride, 14), (0.27, 'groom', 'suit', 'suit', 'hair_b', 'short', ((-0.18, -0.05, 0.38), (0.15, -0.05, 0.33)), groom, -14)):
        K.folk(B, nm, coat, leg, o + V(x, -0.12, 0), t, 0.62, hr, st, arms, ex)
        anchor(host, V(o.x + x, o.y - 0.12, z), Z)


def flowers(z):
    """Sugar roses that tumble down the cake, each bunch over a screw of what it lies on."""
    def bunch(host, o, n, r, spots, mc=0.0, top=True):
        fr = Matrix.Translation(o) @ K.frame_at(o, n)
        f = Fine()
        f.px.box(V(-0.19, -0.19, 0.005), V(0.19, 0.19, 0.24), 0, fr)
        lf, qs = Shape(), {'rose': Shape(), 'rose_b': Shape()}
        f.look(lambda q: q.box(V(-0.12, -0.12, 0.004), V(0.12, 0.12, 0.06), 0.02, fr))
        p = part('roses', 'leaf_b', f, mc)
        for i, (x, y, s) in enumerate(spots):
            c = fr @ V(x, y, 0.03)
            m = (Vector(n).normalized() + fr.to_3x3() @ V(x, y, 0) * 1.6).normalized()
            rose(qs['rose_b' if i % 2 else 'rose'], c, s, m, i * 1.1)
            leaves(lf, c, s * 0.8, m, 5, i * 0.9)
        for m, q in qs.items():
            deco(p, m, q)
        deco(p, 'leaf', lf)
        scr(p, fr @ V(0, 0, 0.24), n, True, mc)
        anchor(host, o, n, mc)
        return p
    four = ((-0.15, 0.1, 0.17), (0.15, 0.12, 0.15), (0.0, -0.15, 0.17), (0.02, 0.26, 0.11), (-0.27, -0.08, 0.1), (0.27, -0.1, 0.11))
    # on the lids, in the rings round the next tier
    for k, a, mc in ((0, 232.2, 0), (0, 35.2, 0.3), (1, -150, 0.0)):
        a *= D2R
        p = lid_at(k, a)
        r = (2.0, 1.3)[k]
        bunch(p, P(a, r, T[k][3]), Z, 0.2, four, mc)


# ===================================================================== the building site =====================================================================
def hat(p, k):
    """A baker's hat, under the screw, and an apron."""
    deco(p, 'white', Shape().cyl(V(0, 0.01, 0.705) * k, 0.086 * k, 0.05 * k, seg=12).blob(V(0, 0.01, 0.735) * k, (0.125 * k, 0.125 * k, 0.036 * k), seg=12, rings=6))
    K.apron(B, p, 'white', k)


def baker(name, coat, o, face, arms, host, hair='hair', style='short', extra=None, h=0.72, mc=0.0):
    """Somebody at o who looks along face, with a hat and an apron, over an anchor in host."""
    def ex(p, k):
        hat(p, k)
        if extra:
            extra(p, k)
    t = math.degrees(math.atan2(face.x, -face.y))
    p = K.folk(B, name, coat, 'denim', Vector(o), t, h, hair, style, arms, ex, mc)
    anchor(host, Vector(o) - Z * 0.007, Z, mc)
    return p


def strawberry(d_red, d_seed, d_leaf, o, r, seed=0):
    d_red.lathe([(0.02 * r, -1.15 * r), (0.4 * r, -0.95 * r), (0.8 * r, -0.4 * r), (0.98 * r, 0.15 * r), (0.85 * r, 0.6 * r), (0.45 * r, 0.8 * r), (0.05 * r, 0.8 * r)], o, seg=16)
    prof = K.Curve([(-1.15, 0.02), (-0.95, 0.4), (-0.4, 0.8), (0.15, 0.98), (0.6, 0.85), (0.8, 0.45)])
    for j in range(5):
        z = -0.8 + 0.3 * j
        rr = prof(z)[0]
        n = max(4, round(rr * 9))
        for i in range(n):
            a = 2 * PI * (i + 0.5 * (j % 2)) / n + seed
            d_seed.blob(Vector(o) + V(math.cos(a) * rr, math.sin(a) * rr, z) * r, (0.035 * r, 0.035 * r, 0.06 * r), seg=5, rings=3)
    leaves(d_leaf, Vector(o) + Z * 0.82 * r, r * 0.55, Z, 6, seed)
    d_leaf.cyl(Vector(o) + Z * 0.95 * r, 0.05 * r, 0.3 * r, seg=6)


def site():
    # ----- the bakers on the cake
    def bag(p, k):
        deco(p, 'icing_b', Shape().tube([V(0.03, -0.17, 0.44) * k, V(0.1, -0.1, 0.55) * k, V(0.13, -0.05, 0.62) * k], [0.03 * k, 0.07 * k, 0.05 * k], seg=9))
        deco(p, 'steel', Shape().cyl(V(-0.01, -0.21, 0.4) * k, 0.012 * k, 0.09 * k, axis=V(1, 1, 1), r2=0.03 * k, seg=8))

    def brush(p, k):
        deco(p, 'oak', Shape().tube([V(0.16, -0.12, 0.4) * k, V(0.2, -0.22, 0.68) * k], [0.012 * k, 0.012 * k], seg=5))
        deco(p, 'glaze', Shape().box(V(0.17, -0.27, 0.67) * k, V(0.25, -0.2, 0.76) * k, 0.01))

    def tray(p, k):
        deco(p, 'steel', Shape().cyl(V(0, -0.24, 0.42) * k, 0.17 * k, 0.014 * k, seg=16))
        deco(p, 'cherry', Shape().blob(V(-0.06, -0.24, 0.47) * k, (0.05 * k,) * 3, seg=8, rings=6).blob(V(0.06, -0.2, 0.47) * k, (0.05 * k,) * 3, seg=8, rings=6).blob(V(0.03, -0.3, 0.47) * k, (0.05 * k,) * 3, seg=8, rings=6))
    # each on a lid's ring, looking at the tier above or along the edge
    arm2 = ((-0.1, -0.17, 0.42), (0.04, -0.17, 0.46))
    for a, face, nm, coat, hr, st, arms, ex, mc in ((-148, 'in', 'piper', 'coat_a', 'hair', 'short', arm2, bag, 0), (-30, 'on', 'cherry_girl', 'coat_b', 'hair_b', 'tails', ((-0.12, -0.19, 0.4), (0.12, -0.19, 0.4)), tray, 0), (178, 'in', 'glazer', 'coat_c', 'grey', 'short', ((-0.17, -0.06, 0.4), (0.16, -0.12, 0.4)), brush, 0.25)):
        a *= D2R
        baker(nm, coat, P(a, 1.97, T[0][3] + 0.007), -E(a) if face == 'in' else -tang(a), arms, lid_at(0, a), hr, st, ex, mc=mc)
    # ----- a scaffold of breadsticks and wafers on the right
    x0, x1, y0, y1 = 2.72, 3.62, -0.52, 0.92
    z = TZ
    for lv, (zt, mc) in enumerate(((2.44, 0), (3.38, 0))):
        f = Fine()
        ps = [(a, b) for a in (x0 + 0.17, x1 - 0.17) for b in (y0 + 0.17, y1 - 0.17)]
        for a, b in ps:
            f.px.box(V(a - 0.045, b - 0.045, z), V(a + 0.045, b + 0.045, zt), 0)
            f.look(lambda q: q.cyl(V(a, b, (z + zt) / 2), 0.045, zt - z, seg=9))  # noqa: B023
        h = zt - z
        f.look(lambda q: [bar(q, V(ps[i][0], ps[i][1], z + h * u), V(ps[j][0], ps[j][1], z + h * v), 0.035) for i, j, u, v in ((0, 1, 0.1, 0.85), (2, 3, 0.85, 0.1), (0, 2, 0.5, 0.5), (1, 3, 0.5, 0.5), (2, 3, 0.1, 0.1))])
        p = part('breadsticks', 'stick', f)
        s = Shape()
        rng = random.Random(lv)
        for a, b in ps:
            for _ in range(5):
                t, zz = rng.uniform(0, 6.28), rng.uniform(z + 0.05, zt - 0.05)
                s.box(V(a + math.cos(t) * 0.046 - 0.009, b + math.sin(t) * 0.046 - 0.009, zz - 0.009), V(a + math.cos(t) * 0.046 + 0.009, b + math.sin(t) * 0.046 + 0.009, zz + 0.009))
        decal(deco(p, 'salt', s))
        for i in (0, 1):
            anchor(p, V(*ps[i], zt), Z)
        w0, w1 = zt + 0.006, zt + 0.17
        w = part('wafer', 'wafer', bx(x0, x1, y0, y1, w0, w1, 0.3), bev=0.012)
        q = Shape()
        for i in range(6):
            sb(q, x0 + 0.02 + i * 0.146, x0 + 0.05 + i * 0.146, y0 + 0.01, y1 - 0.01, w1 - 0.004, w1 + 0.012)
        for i in range(9):
            sb(q, x0 + 0.01, x1 - 0.01, y0 + 0.02 + i * 0.17, y0 + 0.05 + i * 0.17, w1 - 0.004, w1 + 0.0118)
        decal(deco(w, 'wafer_b', q))
        deco(w, 'cream', Shape().box(V(x0 - 0.006, y0 - 0.006, w0 + 0.055), V(x1 + 0.006, y1 + 0.006, w0 + 0.1)))
        scr(w, V(x1, y0 + 0.36, (w0 + w1) / 2), X, True)
        scr(w, V(x1, y1 - 0.36, (w0 + w1) / 2), X, min_cx=0.2)
        z = w1 + 0.007
        if lv == 0:
            def roller(p, k):
                deco(p, 'oak', Shape().tube([V(0.15, -0.14, 0.42) * k, V(0.12, -0.26, 0.6) * k], [0.012 * k] * 2, seg=5))
                deco(p, 'icing_b', Shape().cyl(V(0.12, -0.28, 0.62) * k, 0.04 * k, 0.2 * k, axis=X, seg=10))
            baker('roller', 'coat_a', V(3.12, -0.15, z), -X, ((-0.16, -0.06, 0.38), (0.15, -0.14, 0.42)), w, 'hair', 'bun', roller, h=0.6)
            p, d = thing('bucket', 'steel', V(3.15, 0.5, z), (0.15, 0.15), 0.28, lambda q: q.lathe([(0.11, 0), (0.15, 0.28), (0.135, 0.28), (0.1, 0.03), (0.0, 0.03)], seg=16), w, mc=0.35, at=(0.1, 0, 0.28))
            d('icing_b', lambda q: q.cyl(V(0, 0, 0.22), 0.125, 0.04, seg=14))
        else:
            def flag(p, k):
                deco(p, 'straw', Shape().tube([V(0.15, -0.13, 0.36) * k, V(0.16, -0.16, 0.52) * k], [0.05 * k, 0.09 * k], seg=9))
                deco(p, 'cream', Shape().blob(V(0.16, -0.17, 0.55) * k, (0.085 * k, 0.085 * k, 0.05 * k), seg=9, rings=6))
            baker('ice_cream', 'coat_c', V(3.2, 0.62, z), V(0.8, -0.8, 0), ((-0.16, -0.06, 0.38), (0.15, -0.13, 0.4)), w, 'hair_b', 'short', flag, h=0.66)
            crate, d = thing('eggs', 'wafer_b', V(3.15, -0.15, z), (0.26, 0.2), 0.24, lambda q: q.box(V(-0.26, -0.2, 0), V(0.26, 0.2, 0.13), 0.02), w, turn=8, at=(0, 0, 0.13), mc=0.2)
            d('rose_b', lambda q: [q.blob(V(-0.2 + 0.4 * i, -0.12 + 0.24 * j, 0.15), (0.062, 0.062, 0.08), seg=9, rings=7) for i in range(2) for j in range(2)])
    # ----- a crane on the left: liquorice allsorts and a candy cane
    o = V(-3.17, 0.75, TZ)
    f = Fine()
    f.px.box(o + V(-0.52, -0.52, 0), o + V(0.42, 0.52, 0.45), 0)
    f.look(lambda q: q.box(o + V(-0.52, -0.52, 0), o + V(0.42, 0.52, 0.15), 0.025).box(o + V(-0.515, -0.515, 0.3), o + V(0.415, 0.515, 0.45), 0.025))
    base = part('allsort', 'gum', f)
    deco(base, 'gum_c', Shape().box(o + V(-0.5, -0.5, 0.14), o + V(0.4, 0.5, 0.31), 0.02))
    scr(base, o + V(-0.52, 0.25, 0.225), -X, True)
    scr(base, o + V(-0.05, 0.52, 0.225), Y, min_cx=0.2)
    scr(base, o + V(-0.05, -0.52, 0.225), -Y, min_cx=0.1)
    anchor(top_at(o.x, o.y), o - Z * 0.007, Z)
    m = o + V(-0.2, 0.28, 0.457)
    R = 0.72
    top_ = 4.85
    pts = [m, V(m.x, m.y, top_)] + [V(m.x + R - R * math.cos(PI * i / 12), m.y, top_ + R * math.sin(PI * i / 12)) for i in range(1, 13)]
    f = Fine().box(m + V(-0.17, -0.17, 0), m + V(0.17, 0.17, 0.56), 0)
    f.px.box(V(m.x - 0.08, m.y - 0.08, m.z + 0.55), V(m.x + 0.08, m.y + 0.08, top_ + 0.3), 0)
    f.px.box(V(m.x - 0.079, m.y - 0.079, top_ + 0.31), V(m.x + 2 * R, m.y + 0.079, top_ + R + 0.08), 0)
    mast = part('crane', 'gum_b', f, bev=0.03)
    cane(mast, pts, 0.085, 3.0)
    hook = pts[-1]
    load = V(hook.x, hook.y, 4.2)
    deco(mast, 'white', Shape().tube([V(m.x + 0.05, m.y - 0.12, m.z + 0.35), V(m.x + 0.1, m.y - 0.09, top_ + 0.45), V(m.x + R, m.y - 0.02, top_ + R + 0.09), hook + V(0, 0, 0.02), load + Z * 0.3], [0.01] * 5, seg=5))
    scr(mast, m + V(-0.17, 0, 0.41), -X, True)
    anchor(base, m - Z * 0.007, Z)
    f = Fine()
    f.px.box(load - V(0.2, 0.2, 0.26), load + V(0.2, 0.2, 0.2), 0)
    sd, lf = Shape(), Shape()
    f.look(lambda q: strawberry(q, sd, lf, load, 0.25))
    p = part('hoisted', 'straw', f)
    deco(p, 'seed', sd)
    deco(p, 'leaf', lf)
    scr(p, load + V(0, -0.24, 0.02), -Y, True)
    ob = o + V(0.12, -0.18, 0.457)

    def lever(p, k):
        deco(p, 'red', Shape().tube([V(0.12, -0.18, 0.0) * k, V(0.12, -0.2, 0.42) * k], [0.014 * k] * 2, seg=5).blob(V(0.12, -0.2, 0.44) * k, (0.03 * k,) * 3, seg=7, rings=5))
    baker('crane_driver', 'coat_b', ob, V(0.6, -0.7, 0), ((-0.16, -0.06, 0.38), (0.12, -0.18, 0.42)), base, 'grey', 'bun', lever, h=0.68)
    # ----- a ladder of pretzel sticks, with somebody on it
    a = -122 * D2R
    lo, hi = P(a, 2.98, TZ + 0.02), P(a, 2.3, 3.28)
    d_ = (hi - lo).normalized()
    s = tang(a)
    nn = s.cross(d_)
    nn = nn if nn.dot(E(a)) > 0 else -nn
    fr = frame(lo, s, d_, nn) if s.cross(d_).dot(nn) > 0 else frame(lo, -s, d_, nn)
    L = (hi - lo).length
    f = Fine()
    f.px.box(V(-0.2, 0.0, -0.05), V(0.2, L, 0.05), 0, fr)
    f.px.box(V(-0.17, 0.2, 0.04), V(0.17, 0.56, 0.09), 0, fr)
    f.look(lambda q: [bar(q, fr @ V(k * 0.2, 0, 0), fr @ V(k * 0.2, L, 0), 0.05, side=s) for k in (-1, 1)] + [bar(q, fr @ V(-0.22, L * (i + 0.7) / 9, 0), fr @ V(0.22, L * (i + 0.7) / 9, 0), 0.035, side=d_) for i in range(9)])
    p = part('ladder', 'stick', f)
    deco(p, 'wafer', Shape().box(V(-0.17, 0.2, 0.03), V(0.17, 0.56, 0.09), 0.012, fr))
    scr(p, fr @ V(0, 0.38, 0.09), nn, True)
    hp = Matrix.Translation(fr @ V(0, 0.98, 0.15)) @ Matrix.Rotation(math.atan2(-E(a).x, E(a).y), 4, 'Z') @ Matrix.Scale(1.05, 4)
    K.human(B, p, hp, 'coat_c', 'down', -8, 'denim', 'hair', arms=((-0.15, -0.16, 0.36), (0.15, -0.16, 0.3)), style='tails')
    lf, q = Shape(), Shape()
    o = hp @ V(0, 0.13, 0.22)
    rose(q, o, 0.15, E(a) + Z * 0.4)
    leaves(lf, o, 0.12, E(a) + Z * 0.4, 5)
    deco(p, 'rose', q)
    deco(p, 'leaf', lf)
    # ----- in front: the slice on its plate
    o = V(2.72, -2.25, TZ)
    f = Fine()
    K.turned(f, [(0.0, 0.0), (0.55, 0.0), (0.62, 0.03), (0.9, 0.09), (0.93, 0.12), (0.92, 0.135), (0.6, 0.075), (0.0, 0.07)], o, seg=36, coarse=18)
    f.px.bm.free()
    f.px = Shape().cyl(o + Z * 0.075, 0.9, 0.15, seg=18)
    pl = part('saucer', 'china', f)
    q = Shape()
    K.skin(q, lambda a, r: (o + E(a) * r + Z * (0.075 + (r - 0.6) * 0.2), Z), (0, 2 * PI), (0.79, 0.84), (36, 1), 0.006)
    decal(deco(pl, 'china_b', q))
    anchor(top_at(o.x, o.y), o - Z * 0.007, Z)
    scr(pl, o + E(-60 * D2R) * 0.62 + E(-152 * D2R) * 0.12 + Z * 0.15, Z, True)
    slice_(o + V(-0.05, 0.02, 0.157), pl)
    p, d = stand('fork', 'steel', 1.45, -2.85, (0.17, 0.2), 0.14, lambda q: (q.box(V(-0.12, -0.16, 0), V(0.12, 0.16, 0.12), 0.02)), mc=0.3)
    d('steel', lambda q: (q.tube([V(0.1, 0, 0.11), V(0.6, 0.0, 0.13), V(0.72, 0, 0.1)], [0.03, 0.025, 0.03], seg=6), [q.tube([V(0.72, y, 0.1), V(1.02, y, 0.1)], [0.017, 0.01], seg=5) for y in (-0.075, -0.025, 0.025, 0.075)], q.box(V(0.68, -0.09, 0.085), V(0.76, 0.09, 0.115), 0.01)))
    # ----- two who carry a macaron, and the foreman with his drawing
    y = -2.86
    p, d = stand('macaron', 'mac', -0.35, y, (0.3, 0.3), 0.56, lambda q: q.blob(V(0, 0, 0.27), (0.32, 0.32, 0.12), seg=22, rings=8, shape=lambda v: V(v.x, v.y, max(v.z, -0.25))).blob(V(0, 0, 0.44), (0.32, 0.32, 0.12), seg=22, rings=8, shape=lambda v: V(v.x, v.y, max(v.z, -0.25))), at=(0, 0, 0.56))
    d('cream', lambda q: q.cyl(V(0, 0, 0.35), 0.29, 0.08, seg=22))
    d('oak', lambda q: [q.box(V(-0.72, s * 0.17 - 0.02, 0.18), V(0.72, s * 0.17 + 0.02, 0.215), 0.006) for s in (-1, 1)] + [q.box(V(-0.33, -0.22, 0.2), V(0.33, 0.22, 0.235), 0.006)])
    for x, nm, co, hr, st in ((-1.06, 'carrier_a', 'coat_a', 'hair_b', 'short'), (0.36, 'carrier_b', 'coat_b', 'hair', 'long')):
        baker(nm, co, V(x, y, TZ), X, ((-0.17, -0.12 if x < 0 else 0.1, 0.26), (0.17, -0.12 if x < 0 else 0.1, 0.26)), top_at(x, y), hr, st, h=0.7)

    def plan(p, k):
        q = Shape()
        q.box(V(-0.2, -0.24, 0.33) * k, V(0.2, -0.22, 0.6) * k, 0.003)
        place(q, Matrix.Rotation(-0.35, 4, 'X') @ Matrix.Translation((0, 0.12, 0.06)))
        deco(p, 'plan', q)
        q = Shape()
        for i, (w, h) in enumerate(((0.13, 0.06), (0.09, 0.05), (0.05, 0.05))):
            q.box(V(-w, -0.247, 0.36 + 0.065 * i) * k, V(w, -0.24, 0.36 + 0.065 * i + h) * k)
        place(q, Matrix.Rotation(-0.35, 4, 'X') @ Matrix.Translation((0, 0.12, 0.06)))
        decal(deco(p, 'white', q))
    baker('foreman', 'red', V(-1.85, -2.72, TZ), V(0.75, -0.65, 0), ((-0.17, -0.2, 0.42), (0.17, -0.2, 0.42)), top_at(-1.85, -2.72), 'grey', 'short', plan, h=0.78)
    # ----- a cup of cocoa, with somebody afloat on a marshmallow
    o = V(-3.05, -2.05, TZ)
    f = Fine()
    prof = [(0.32, 0.0), (0.34, 0.04), (0.34, 0.07), (0.5, 0.22), (0.62, 0.5), (0.66, 0.82), (0.63, 0.82), (0.585, 0.5), (0.45, 0.24), (0.0, 0.2)]
    f.px.cyl(o + Z * 0.33, 0.6, 0.66, seg=16)
    f.look(lambda q: q.lathe(prof, o, seg=36))
    f.look(lambda q: K.torus(q, o + V(-0.6, -0.25, 0.46), 0.2, 0.045, axis=V(0.38, -0.92, 0), seg=20, ring=8, a0=-60, a1=240))
    cup = part('cup', 'china', f)
    deco(cup, 'cocoa', Shape().cyl(o + Z * 0.64, 0.6, 0.04, seg=32))
    q = Shape()
    for i in range(9):
        a = 2 * PI * i / 9
        n = V(math.cos(a), math.sin(a), -0.35).normalized()
        c = o + V(math.cos(a) * 0.6, math.sin(a) * 0.6, 0.45)
        q.blob(c, (0.055, 0.055, 0.055), seg=7, rings=5)
        for j in range(5):
            b = 2 * PI * j / 5
            u, w = V(-math.sin(a), math.cos(a), 0), Z
            q.blob(c + (u * math.cos(b) + w * math.sin(b)) * 0.07, (0.035,) * 3, seg=6, rings=4)
    deco(cup, 'china_b', q)
    anchor(top_at(o.x, o.y), o - Z * 0.007, Z)
    scr(cup, o + V(0.03, -0.625, 0.45), V(0, -1, -0.3), True)
    fc = o + V(0.05, 0.02, 0.667)
    p, d = thing('floater', 'marsh', fc, (0.36, 0.22), 0.16, lambda q: q.box(V(-0.38, -0.21, -0.01), V(0.38, 0.21, 0.14), 0.05), cup, turn=20, at=(-0.17, 0.02, 0.16))
    hm = at_(fc, 20) @ Matrix.Translation((0.1, 0.02, 0.13)) @ Matrix.Rotation(-PI / 2, 4, 'Z') @ Matrix.Scale(0.85, 4)
    K.human(B, p, hm, 'red', 'out', 68, 'skin', 'hair', arms=((-0.17, -0.02, 0.2), (0.12, 0.05, 0.38)))
    deco(cup, 'marsh_b', Shape().box(o + V(-0.4, 0.16, 0.6), o + V(-0.18, 0.38, 0.75), 0.04).box(o + V(0.22, -0.42, 0.6), o + V(0.42, -0.22, 0.74), 0.04))
    # ----- macarons, a milk bottle, a cupcake, a sign, sugar to sledge on
    p, d = stand('macarons', 'mac_c', -3.35, 2.35, (0.36, 0.36), 1.0, lambda q: [q.blob(V(0.03 * (-1) ** i, 0, zz), (0.36, 0.36, 0.12), seg=22, rings=8) for i, zz in ((0, 0.12), (0, 0.3))], at=(0, 0, 1.0))
    d('mac_b', lambda q: [q.blob(V(-0.03, 0.03, zz), (0.35, 0.35, 0.12), seg=22, rings=8) for zz in (0.52, 0.7)])
    d('mac', lambda q: q.blob(V(0.02, 0, 0.9), (0.34, 0.34, 0.11), seg=22, rings=8))
    d('cream', lambda q: q.cyl(V(0, 0, 0.21), 0.31, 0.09, seg=20).cyl(V(-0.03, 0.03, 0.61), 0.3, 0.09, seg=20))
    p, d = stand('milk', 'milk', 3.25, 2.55, (0.36, 0.36), 1.62, lambda q: q.lathe([(0.3, 0.02), (0.33, 0.06), (0.33, 0.85), (0.26, 1.0), (0.0, 1.0)], seg=26), at=(0, 0, 1.62))
    d('glass', lambda q: q.lathe([(0.33, 0.0), (0.36, 0.04), (0.36, 0.868), (0.3, 1.04), (0.17, 1.28), (0.17, 1.5), (0.2, 1.53), (0.0, 1.53)], seg=26))
    d('straw', lambda q: q.cyl(V(0, 0, 1.56), 0.21, 0.1, seg=20, bev=0.02))
    d('match', lambda q: q.box(V(-0.2, -0.372, 0.35), V(0.2, -0.33, 0.75), 0.01))
    p, d = stand('cupcake', 'choc_b', 3.3, 1.55, (0.27, 0.27), 0.74, lambda q: q.cyl(V(0, 0, 0.17), 0.21, 0.34, r2=0.29, seg=24), at=(0, 0, 0.74), mc=0.15)
    d('gum_b', lambda q: [bar(q, V(math.cos(a) * 0.215, math.sin(a) * 0.215, 0.005), V(math.cos(a) * 0.293, math.sin(a) * 0.293, 0.34), 0.02) for a in (2 * PI * i / 24 for i in range(24))])
    d('icing', lambda q: rosette(q, V(0, 0, 0.3), 0.36, turns=2.6))
    # the sign: Taart in uitvoering
    s0 = V(1.02, -2.42, TZ)
    f = Fine().box(s0 + V(-0.42, -0.165, 0), s0 + V(0.42, 0.165, 0.15), 0)
    f.px.box(s0 + V(-0.42, -0.05, 0.14), s0 + V(0.42, 0.05, 0.92), 0)
    f.look(lambda q: q.box(s0 + V(-0.42, -0.05, 0.36), s0 + V(0.42, 0.05, 0.92), 0.015).cyl(s0 + V(-0.25, 0, 0.2), 0.03, 0.36, seg=8).cyl(s0 + V(0.25, 0, 0.2), 0.03, 0.36, seg=8))
    p = part('sign', 'oak', f)
    deco(p, 'seed', Shape().box(s0 + V(-0.38, -0.058, 0.4), s0 + V(0.38, -0.04, 0.868), 0.006))
    for i, t in enumerate(('TAART', 'IN UIT-', 'VOERING')):
        K.text(B, p, 'black', t, facing(s0 + V(0, -0.058, 0.78 - 0.14 * i), -Y), 0.085, 0.006, 0.002)
    anchor(top_at(s0.x, s0.y), s0 - Z * 0.007, Z)
    scr(p, s0 + V(0, 0, 0.92), Z, True)
    # sugar
    o = V(-1.95, 2.72, TZ)
    f = Fine()
    f.px.cyl(o + Z * 0.12, 0.5, 0.24, seg=12)
    f.look(lambda q: K.blend(q, [(o + V(0, 0, 0.05), (0.62, 0.42, 0.24)), (o + V(0.4, 0.05, 0.02), (0.4, 0.34, 0.13))], 0.06))
    sg = part('sugar', 'sugar', f)
    # flat below
    for v in sg.data.vertices:
        if v.co.z < TZ:
            v.co.z = TZ
    anchor(top_at(o.x, o.y), o - Z * 0.007, Z)
    p, d = thing('sledge', 'red', o + V(-0.02, 0, 0.247), (0.38, 0.18), 0.15, lambda q: q.box(V(-0.38, -0.15, 0.09), V(0.38, 0.15, 0.13), 0.012), sg, at=(-0.2, 0, 0.13))
    d('oak', lambda q: [q.tube([V(-0.38, s * 0.12, 0.02), V(0.36, s * 0.12, 0.02), V(0.48, s * 0.12, 0.12)], [0.018] * 3, seg=6) for s in (-1, 1)] + [q.box(V(x - 0.02, -0.13, 0.02), V(x + 0.02, 0.13, 0.1)) for x in (-0.25, 0.0, 0.25)])
    K.human(B, p, at_(o + V(0.1, 0, 0.39), 90, 0.8), 'coat_c', 'out', -4, 'denim', 'hair', arms=((-0.2, -0.05, 0.42), (0.2, -0.05, 0.42)), style='tails')
    ants()


def ants():
    """A line of ants along the front edge, each with a crumb."""
    q, c = Shape(), Shape()
    host = top_at(-2.4, -3.1)
    for i in range(9):
        x = -3.6 + 0.24 * i
        y = -3.15 + 0.025 * math.sin(i * 1.9)
        for dx, r in ((-0.03, 0.02), (0, 0.013), (0.028, 0.016)):
            q.blob(V(x + dx, y, M1 + 0.025), (r, r * 0.8, r * 0.8), seg=6, rings=4)
        if i % 2 == 0:
            c.blob(V(x + 0.01, y, M1 + 0.06), (0.028, 0.024, 0.02), seg=6, rings=4)
    deco(host, 'ant', q)
    deco(host, 'sponge', c)


def slice_(o, host):
    """The slice that's out of the cake, on its side of the table: the same layers, icing and glaze."""
    a = -152 * D2R       # its point looks to the front left, so its layers face the camera
    r, hw = 1.32, CUTW
    ap = o + E(a) * 0.72
    Q = lambda b, s, z: ap + E(a + PI + b) * s + Z * z  # noqa: E731
    h = 0.93
    f = Fine()
    for j in range(4):
        z0, z1 = h * j / 4 + (0.028 if j else 0), h * (j + 1) / 4 - (0.028 if j < 3 else 0)
        K.shell(f, lambda b, z: Q(b, r, z), lambda b, z: Q(b, 0.12, z), (-hw, hw), (z0, z1), (6, 1), (2, 1))
    f.px.bm.free()
    f.px = Shape()
    K.shell(f.px, lambda b, z: Q(b, r, z), lambda b, z: Q(b, 0.12, z), (-hw, hw), (0, h), (3, 1))
    p = part('slice', 'sponge', f)
    for j, m in ((1, 'jam'), (2, 'cream'), (3, 'jam')):
        q = Shape()
        K.shell(q, lambda b, z: Q(b, r - 0.002, z), lambda b, z: Q(b, 0.11, z), (-hw - 0.005, hw + 0.005), (h * j / 4 - 0.03, h * j / 4 + 0.03), (6, 1))
        deco(p, m, q)
    q = Shape()
    K.shell(q, lambda b, z: Q(b, r + 0.12, z), lambda b, z: Q(b, r + 0.004, z), (-hw, hw), (0.0, h), (6, 3))
    deco(p, 'icing', q)
    anchor(host, Q(0, 0.95, 0) - Z * 0.007, Z)
    f = Fine()
    K.shell(f, lambda b, s: Q(b, s, h + 0.155), lambda b, s: Q(b, s, h + 0.006), (-hw * 1.02, hw * 1.02), (0.1, r + 0.13), (6, 4), (3, 1))
    g = part('slice_glaze', 'glaze', f, bev=0.02)
    anchor(p, Q(0, 0.98, h), Z)
    scr(g, Q(0, 0.85, h + 0.155), Z, True)
    q = Shape()
    rosette(q, Q(0, r - 0.02, h + 0.15), 0.12)
    deco(g, 'cream', q)
    deco(g, 'cherry', Shape().blob(Q(0, r - 0.02, h + 0.33), (0.055,) * 3, seg=10, rings=7))


# ===================================================================== build =====================================================================
worktop()
cake()
site()
B.join()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.6, edge=0.12, grime=0.06, base=0.96, grain={'oak': ((3, 8, 8), 0.16), 'oak_b': ((3, 8, 8), 0.18), 'sponge': ((14, 14, 14), 0.22), 'sponge_b': ((14, 14, 14), 0.25), 'sponge_c': ((14, 14, 14), 0.22), 'stick': ((6, 6, 6), 0.18), 'wafer': ((9, 9, 9), 0.12)})
B.save(ROOT, 'cake')
