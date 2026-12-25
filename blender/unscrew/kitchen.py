"""The kitchen for Unscrew's realism mode. It takes the place of the 3D view's kitchen (genKitchen): the corner of a big family kitchen,
built round a cooking island with a range, a marble top and a brass rack full of copper pans.

Nothing is static: the floor and the cellar under it come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/kitchen.blend and exports games/unscrew/real/kitchen.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/kitchen.py   (docs/UNSCREW-BLENDER.md)

Who's there: the cook behind the island, flambéing; a girl on a bar stool who helps herself; Dad with a pie; Granddad and Grandma at the
table; a baby who drums on the pans; the dog; and the cat, who found the fridge open. Under the floor there's a wine cellar, and next to it
the mice have a kitchen of their own, with an island too.

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * what stands against the back wall points to the front (-y) or up, what stands against the left wall to the right (+x) or up;
  * the island points up, to the front or to the right, never back at the walls;
  * the brickwork outside points outwards, and hides the screws of the plastered walls inside;
  * what stands on something hides its anchors: pans > range > marble > cupboards > plinth > floor > cellar > foundation.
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
RND = random.Random(1889)
PI = math.pi


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'paint': ('#5f8f7a', 0.55), 'paint_b': ('#4c7664', 0.6), 'cream': ('#f6eedd', 0.6), 'marble': ('#f7f5f1', 0.18, 0.05), 'vein': ('#c9c6c2', 0.25), 'oak': ('#d3a468', 0.7), 'oak_b': ('#a8763f', 0.75), 'dark': ('#3a3b40', 0.7),
    'brass': ('#e0b04c', 0.28, 0.75), 'copper': ('#d57f4c', 0.25, 0.75), 'steel': ('#c5cbd0', 0.25, 0.7), 'iron': ('#3c3f45', 0.5, 0.45), 'black': ('#25262b', 0.5), 'white': ('#fdfaf4', 0.55), 'glass': ('#cfe8ee', 0.05, 0.1, 0, 0.26), 'enamel': ('#d9483b', 0.25, 0.1),
    'wall': ('#f3e6cf', 0.9), 'tile': ('#fbf8f0', 0.2), 'grout': ('#d5cdbd', 0.9), 'brick': ('#b5604a', 0.9), 'brick_b': ('#9c4e3c', 0.9), 'brick_c': ('#c97b60', 0.9), 'mortar': ('#d8c9b4', 0.95), 'floor': ('#f2ead9', 0.4), 'floor_b': ('#7f99a0', 0.4), 'joint': ('#bdb39f', 0.9),
    'stone': ('#b0a797', 0.95), 'stone_b': ('#9a9182', 0.95), 'stone_c': ('#c4bcad', 0.95), 'slab': ('#8e8a84', 0.95), 'cave': ('#6d6052', 0.95),
    'lamp': ('#ffe2a0', 0.4, 0, 1.0), 'fire': ('#ff8a2e', 0.5, 0, 1.2), 'fire_b': ('#7fb4ff', 0.5, 0, 1.0), 'cold': ('#eef8ff', 0.5, 0, 0.55), 'steam': ('#ffffff', 0.9, 0, 0.1, 0.3), 'clock': ('#7ef0c0', 0.5, 0, 0.9),
    'leaf': ('#5f9a4c', 0.85), 'leaf_b': ('#86b85e', 0.85), 'terra': ('#c9744d', 0.9), 'bloom': ('#e8556a', 0.8), 'bark': ('#7d6048', 0.95),
    'red': ('#d94a38', 0.45), 'orange': ('#ef8f34', 0.5), 'yellow': ('#f6cb45', 0.5), 'lime': ('#9cc24a', 0.5), 'plum': ('#6d4a86', 0.5), 'bread': ('#c98a4a', 0.85), 'crust': ('#e4b878', 0.85), 'meat': ('#c8683f', 0.55), 'cheese': ('#f7cf62', 0.6), 'pink': ('#f4a9b8', 0.7), 'wine': ('#4c2a3c', 0.25), 'bottle': ('#3f6b4a', 0.15), 'fish': ('#7fa6bd', 0.3, 0.3), 'sauce': ('#c8452e', 0.35),
    'skin': ('#eab891', 0.7), 'hair': ('#6a4329', 0.9), 'hair_b': ('#e3b45c', 0.9), 'grey': ('#e4e1da', 0.95), 'coat_a': ('#4f86c4', 0.85), 'coat_b': ('#d86a4a', 0.85), 'coat_c': ('#f0c04a', 0.85), 'coat_d': ('#8d68b0', 0.85), 'denim': ('#4c6289', 0.9), 'check': ('#8b929c', 0.9),
    'cat': ('#e39a4c', 0.9), 'dog': ('#7a5a44', 0.9), 'dog_b': ('#f3e6d3', 0.9), 'mouse': ('#9c958e', 0.9), 'cloth': ('#e2685a', 0.95), 'cloth_b': ('#fbf3e4', 0.95), 'blue': ('#4a7fb0', 0.4),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    k.setdefault('gap', 0.007)
    return K.thing(B, *a, **k)


# ===================================================================== the plan =====================================================================
# -y is the front. The back wall is at +y, the other wall on the left; the two open sides look at the camera.
GX0, GX1, GY0, GY1 = -3.4, 3.4, -3.05, 2.72     # the floor
G0, G1, GR, FZ = 0.25, 0.5, 1.4, 1.6            # underside and top of the foundation, the top of the cellar, the floor
BY, LX = 2.3, -3.0                              # the plaster of the back wall and of the left one
WT, WY0 = 4.1, -1.9                             # the top of the walls, and how far the left one comes to the front
TH = 0.16                                       # how thick plaster and brick each are
WIN = (-1.05, 0.25, FZ + 1.06, FZ + 1.94)       # the window over the sink
UH = 0.62                                       # the cupboards under the tops
e_ = 0.004
ZF = FZ + 0.007
ZU = ZF + UH                                    # the top of the cupboards
ZC = ZU + 0.007                                 # the marble: its underside and its top
ZT = ZC + 0.15
FLOOR = {}


def floor_at(x, y):
    for (x0, x1, y0, y1), p in FLOOR.items():
        if x0 <= x <= x1 and y0 <= y <= y1:
            return p
    raise ValueError((x, y))


def stand(name, m, x, y, half, h, look, **k):
    """Something on the floor."""
    return thing(name, m, V(x, y, ZF), half, h, look, floor_at(x, y), **k)


def who(name, coat, legs, x, y, turn, h, hair, style, arms, extra=None, mc=0.0):
    c = V(x, y, ZF)
    p = K.folk(B, name, coat, legs, c, turn, h, hair, style, arms, extra, mc)
    anchor(floor_at(x, y), V(x, y, FZ), Z, mc)
    return p


def masonry(host, o, ex, ln, n, z0, z1, w, h, mats, mortar, share=0.3, skip=None, gap=0.008, seed=1):
    """Bricks or blocks as paint on a wall from o along ex: the joints in one colour, and a share of the bricks in others."""
    rng = random.Random(seed)
    J, C = Shape(), {m: Shape() for m in mats}

    def quad(sh, a, b, c, d, lift):
        vs = [o + ex * u + Z * (z - o.z) + n * lift for u, z in ((a, c), (b, c), (b, d), (a, d))]
        f = sh.bm.faces.new([sh.bm.verts.new(v) for v in vs])
        f.normal_update()
        if f.normal.dot(n) < 0:
            f.normal_flip()
    rows = max(1, round((z1 - z0) / h))
    nb = max(1, round(ln / w))
    H, W = (z1 - z0) / rows, ln / nb
    for r in range(rows):
        za, zb = z0 + r * H, z0 + (r + 1) * H
        for k in range(nb + (r % 2)):
            a = (k - (0.5 if r % 2 else 0)) * W
            b = min(a + W, ln)
            a = max(a, 0)
            if skip and skip((a + b) / 2, (za + zb) / 2):
                continue
            if a > 0.01:
                quad(J, a - gap / 2, a + gap / 2, za, zb, 0.003)
            if r:
                quad(J, a, b, za - gap / 2, za + gap / 2, 0.003)
            if rng.random() < share and b - a > 0.03:
                quad(C[rng.choice(mats)], a + gap / 2, b - gap / 2, za + gap / 2, zb - gap / 2, 0.002)
    decal(deco(host, mortar, J))
    for m, q in C.items():
        if q.bm.faces:
            decal(deco(host, m, q))
        else:
            q.bm.free()


# ===================================================================== the cellar and the floor =====================================================================
def ground():
    XS, YS = 0.12, -0.1
    lo = G1 + 0.006
    cellar = {}
    for i, (x0, x1) in enumerate(((GX0, XS - e_), (XS + e_, GX1))):
        for j, (y0, y1) in enumerate(((GY0, YS - e_), (YS + e_, GY1))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            r = part('foundation', 'slab', bx(x0, x1, y0, y1, G0, G1, 0.8), bev=0.03)
            for a, b, mc in ((xm + 0.8, ym + 0.8, 0), (xm - 0.8, ym - 0.7, 0), (xm + 0.8, ym - 0.8, 0.45)):
                scr(r, V(a, b, G0), -Z, not mc, mc)
            scr(r, V(xm - 0.7, y0 if j == 0 else y1, 0.38), Y * sy, min_cx=0.25)
            anchor(r, V(xm + sx * 0.4, ym, G1), Z)
            out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            hole = (0.55, 2.75, 0.62, 1.29) if j == 0 else None
            f = Fine()
            if hole:
                fr = K.hollow(f, out, 0, lo, GR, *hole, 1.0)
            else:
                f = bx(x0, x1, y0, y1, lo, GR, 0.7)
            s = part('cellar', 'stone', f)
            cellar[i, j] = s
            yo = y0 if j == 0 else y1
            sk = (lambda u, z: 0.42 < u < 2.88 and z > 0.55) if hole else None
            masonry(s, V(x0, yo, 0), X, x1 - x0, Y * sy, lo, GR, 0.42, 0.18, ('stone_b', 'stone_c'), 'mortar', 0.5, sk, 0.014, 7 + i + 2 * j)
            if hole:
                q = {'stone_b': Shape(), 'stone_c': Shape()}
                um, vm, hu, hv = (hole[0] + hole[1]) / 2, (hole[2] + hole[3]) / 2, (hole[1] - hole[0]) / 2, (hole[3] - hole[2]) / 2

                def rim(t, w):
                    c, n_ = math.cos(t), math.sin(t)
                    a = V(math.copysign(abs(c) ** (2 / 3), c) * hu, 0, math.copysign(abs(n_) ** (2 / 3), n_) * hv)
                    m = V(math.copysign(abs(a.x / hu) ** 2, c) / hu, 0, math.copysign(abs(a.z / hv) ** 2, n_) / hv).normalized()
                    return V(x0 + um, y0, vm) + a + m * w
                ts, ln = [0.0], 0.0      # stones of about the same length
                pts = [rim(2 * PI * k / 400, 0.03) for k in range(401)]
                for k in range(400):
                    ln += (pts[k + 1] - pts[k]).length
                    if ln > 0.155:
                        ts.append(2 * PI * (k + 1) / 400)
                        ln = 0.0
                ts.append(2 * PI)
                for k, (ta, tb) in enumerate(zip(ts, ts[1:])):
                    g_ = (tb - ta) * 0.05
                    inn = [rim(ta + g_ + (tb - ta - 2 * g_) * u, -0.035) for u in (0, 0.5, 1)]
                    outr = [rim(ta + g_ + (tb - ta - 2 * g_) * u, 0.075 + 0.012 * (k % 2)) for u in (1, 0.5, 0)]
                    for v in inn + outr:
                        v.z = min(max(v.z, lo + 0.003), GR - 0.003)
                    q['stone_c' if k % 3 else 'stone_b'].prism([v + Y * 0.05 for v in inn + outr], -Y * (0.075 + 0.006 * (k % 2)), 0.004)
                for m, sh in q.items():
                    deco(s, m, sh)
            xo = x0 if i == 0 else x1
            masonry(s, V(xo, y0, 0), Y, y1 - y0, X * sx, lo, GR, 0.42, 0.18, ('stone_b', 'stone_c'), 'mortar', 0.5, None, 0.014, 17 + i + 2 * j)
            scr(s, V(xo, ym + 0.5, 0.95), X * sx, True)
            scr(s, V(xo, ym - 0.5, 0.95), X * sx, min_cx=0.2)
            if j:
                scr(s, V(xm + 0.6, y1, 0.95), Y, True)
                scr(s, V(xm - 0.6, y1, 0.95), Y, min_cx=0.15)
            else:
                scr(s, V(x0 + 0.29 if i else x1 - 0.29, y0, 0.95), -Y, min_cx=0.1)
                (mice if i else wine_cellar)(x0 + 1.65)
    # the floor: big tiles in two colours
    n = 0.34
    for x0, x1, y0, y1 in ((GX0, -1.55, GY0, 1.25), (-1.55, -0.45, GY0, 1.25), (-0.45, 1.4, GY0, 1.25), (1.4, GX1, GY0, 1.25), (GX0, -1.0, 1.25, GY1), (-1.0, 1.35, 1.25, GY1), (1.35, GX1, 1.25, GY1)):
        a, b = x0 + (e_ if x0 > GX0 else 0), x1 - (e_ if x1 < GX1 else 0)
        c, d = y0 + (e_ if y0 > GY0 else 0), y1 - (e_ if y1 < GY1 else 0)
        t = part('floor', 'floor', bx(a, b, c, d, GR + 0.006, FZ, 0.45), bev=0.012)
        FLOOR[x0, x1, y0, y1] = t
        q, g = Shape(), Shape()
        i0, i1, j0, j1 = math.floor(a / n), math.ceil(b / n), math.floor(c / n), math.ceil(d / n)
        for i in range(i0, i1):
            for j in range(j0, j1):
                u0, u1, v0, v1 = max(a + 0.01, i * n), min(b - 0.01, (i + 1) * n), max(c + 0.01, j * n), min(d - 0.01, (j + 1) * n)
                if u1 - u0 < 0.01 or v1 - v0 < 0.01:
                    continue
                if (i + j) % 2:
                    q.bm.faces.new([q.bm.verts.new((u, v, FZ + 0.0022)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
        for i in range(i0, i1 + 1):
            if a + 0.02 < i * n < b - 0.02:
                g.bm.faces.new([g.bm.verts.new((u, v, FZ + 0.0035)) for u, v in ((i * n - 0.005, c), (i * n + 0.005, c), (i * n + 0.005, d), (i * n - 0.005, d))])
        for j in range(j0, j1 + 1):
            if c + 0.02 < j * n < d - 0.02:
                g.bm.faces.new([g.bm.verts.new((u, v, FZ + 0.0035)) for u, v in ((a, j * n - 0.005), (b, j * n - 0.005), (b, j * n + 0.005), (a, j * n + 0.005))])
        decal(deco(t, 'floor_b', q))
        decal(deco(t, 'joint', g))
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        z = 1.503
        if y0 == GY0:
            scr(t, V(xm + 0.28, GY0, z), -Y, True)
            scr(t, V(xm - 0.32, GY0, z), -Y, min_cx=0.15)
        else:
            scr(t, V(xm + 0.4, GY1, z), Y, True)
            scr(t, V(xm - 0.4, GY1, z), Y, min_cx=0.2)
        for xo, s in ((GX0, -1), (GX1, 1)):
            if xo in (x0, x1):
                scr(t, V(xo, ym - 0.3, z), X * s, True)
                if y0 == GY0:
                    scr(t, V(xo, ym + 1.0, z), X * s, min_cx=0.25)
    for (i, j), x, y in (((0, 0), -2.4, -1.4), ((0, 0), -1.0, -1.7), ((1, 0), 0.7, -1.7), ((1, 0), 2.4, -1.0), ((0, 1), -2.3, 0.6), ((0, 1), -0.6, 1.9), ((1, 1), 0.7, 0.6), ((1, 1), 2.4, 1.9)):
        anchor(cellar[i, j], V(x, y, GR), Z)


CF = 0.633      # what stands on the floor of the cellar


def wine_cellar(xm):
    c = V(xm - 0.55, GY0 + 0.5, CF)

    def rack(q):
        for a in (-0.42, 0.42):
            q.box(V(a - 0.02, -0.2, 0), V(a + 0.02, 0.15, 0.56), 0.004)
        for z in (0.04, 0.21, 0.38, 0.54):
            q.box(V(-0.42, -0.19, z - 0.012), V(0.42, -0.16, z + 0.012)).box(V(-0.42, 0.1, z - 0.012), V(0.42, 0.13, z + 0.012))
    p, d = thing('wine_rack', 'oak_b', c, (0.44, 0.2), 0.57, rack, at=(0, -0.235, 0.295), n=(0, -1, 0))
    d('bottle', lambda q: [q.cyl(V(-0.33 + 0.11 * i, -0.04, z), 0.042, 0.26, axis=Y, seg=10).cyl(V(-0.33 + 0.11 * i, -0.2, z), 0.016, 0.09, axis=Y, seg=7) for i in range(7) for z in (0.1, 0.27, 0.44)])
    d('enamel', lambda q: [q.cyl(V(-0.33 + 0.11 * i, -0.236, z), 0.019, 0.03, axis=Y, seg=7) for i in range(7) for z in (0.1, 0.27, 0.44) if (i + round(z * 100)) % 3])
    d('oak', lambda q: q.cyl(V(0, -0.225, 0.295), 0.1, 0.02, axis=Y, seg=16))
    c = V(xm + 0.18, GY0 + 0.52, CF)
    p, d = thing('cask', 'oak', c, (0.23, 0.24), 0.5, lambda q: K.turned(q, [(0.0, -0.24), (0.17, -0.24), (0.18, -0.25), (0.215, -0.1), (0.222, 0), (0.215, 0.1), (0.18, 0.25), (0.0, 0.24)], V(0, 0, 0.27), axis=Y, seg=24), at=(0, -0.24, 0.31), n=(0, -1, 0))
    d('iron', lambda q: [K.hoop(q, [(r - 0.004, b - 0.018), (r + 0.007, b - 0.018), (r + 0.007, b + 0.018), (r - 0.004, b + 0.018)], V(0, 0, 0.27), axis=Y, seg=24) for r, b in ((0.202, -0.16), (0.202, 0.16), (0.222, -0.05), (0.222, 0.06))])
    d('oak_b', lambda q: [q.box(V(-0.2, b - 0.03, 0), V(0.2, b + 0.03, 0.08), 0.01) for b in (-0.14, 0.14)])
    d('brass', lambda q: q.cyl(V(0, -0.27, 0.13), 0.016, 0.08, axis=Y, seg=8).cyl(V(0, -0.3, 0.11), 0.012, 0.05, seg=7))
    c = V(xm + 0.76, GY0 + 0.46, CF)
    p, d = thing('cheeses', 'cheese', c, (0.19, 0.17), 0.36, lambda q: q.cyl(V(0, 0, 0.1), 0.18, 0.14, seg=22, bev=0.03).cyl(V(-0.02, 0, 0.25), 0.15, 0.12, seg=22, bev=0.03), at=(0, -0.16, 0.2), n=(0, -1, 0))
    d('enamel', lambda q: q.cyl(V(-0.02, 0, 0.335), 0.085, 0.05, seg=16, bev=0.015))
    d('oak_b', lambda q: q.box(V(-0.21, -0.17, 0), V(0.21, 0.17, 0.028), 0.006))


def mouse(q, k=1.0, arms=()):
    K.blend(q, [(V(0, 0, 0.1) * k, (0.07 * k, 0.06 * k, 0.1 * k)), (V(0, -0.02, 0.23) * k, (0.052 * k, 0.055 * k, 0.048 * k)), (V(0, -0.075, 0.215) * k, (0.022 * k, 0.03 * k, 0.02 * k))], 0.02 * k)
    for s in (-1, 1):
        q.cyl(V(s * 0.052, 0.0, 0.285) * k, 0.038 * k, 0.012 * k, axis=(0, -1, 0.2), seg=14).blob(V(s * 0.035, -0.05, 0.012) * k, (0.022 * k, 0.04 * k, 0.012 * k), seg=7, rings=4)
    for a, b in arms:
        q.tube([V(*a) * k, V(*b) * k], [0.02 * k, 0.014 * k], seg=6)


def mouse_bits(d, o=(0, 0, 0), k=1.0):
    o = V(*o)
    d('pink', lambda q: [q.blob(o + V(0, -0.105, 0.22) * k, (0.01 * k,) * 3, seg=6, rings=4)] + [q.cyl(o + V(s * 0.052, -0.008, 0.284) * k, 0.025 * k, 0.012 * k, axis=(0, -1, 0.2), seg=12) for s in (-1, 1)] + [q.tube([o + V(0.02, 0.05, 0.03) * k, o + V(0.1, 0.09, 0.02) * k, o + V(0.17, 0.04, 0.03) * k, o + V(0.2, 0.0, 0.09) * k], [0.01 * k, 0.008 * k, 0.006 * k, 0.003 * k], seg=5)])
    d('black', lambda q: [q.blob(o + V(s * 0.024, -0.067, 0.245) * k, (0.007 * k, 0.006 * k, 0.009 * k), seg=6, rings=4) for s in (-1, 1)])


def mice(xm):
    """Their kitchen: an island on two cotton reels, a candle for a stove, and a cook with a hat."""
    y = GY0 + 0.4
    p, d = thing('mouse_island', 'oak', V(xm - 0.05, y, CF), (0.34, 0.15), 0.24, lambda q: q.box(V(-0.34, -0.15, 0.19), V(0.34, 0.15, 0.24), 0.01), at=(0.06, -0.15, 0.17), n=(0, -1, 0))
    d('cream', lambda q: [q.cyl(V(a, 0, z), 0.085, 0.02, seg=16) for a in (-0.24, 0.24) for z in (0.01, 0.18)])
    d('cloth', lambda q: [q.cyl(V(a, 0, 0.095), 0.066, 0.15, seg=16) for a in (-0.24, 0.24)])
    d('cloth_b', lambda q: q.box(V(-0.05, -0.155, 0.02), V(0.17, -0.146, 0.236), 0.003))
    d('copper', lambda q: q.lathe([(0.05, 0.24), (0.06, 0.25), (0.062, 0.31), (0.056, 0.31), (0.054, 0.26), (0.0, 0.255)], V(-0.2, 0, 0), seg=14))
    d('cheese', lambda q: q.prism([V(0.08, -0.08, 0.243), V(0.28, -0.03, 0.243), V(0.1, 0.08, 0.243)], Z * 0.09, 0.004).blob(V(-0.2, 0, 0.3), (0.05, 0.05, 0.02), seg=10, rings=5))
    d('lamp', lambda q: q.blob(V(0.0, 0.04, 0.33), (0.016, 0.016, 0.034), seg=8, rings=6))
    d('white', lambda q: q.cyl(V(0.0, 0.04, 0.27), 0.022, 0.06, seg=8))
    p, d = thing('mouse_cook', 'mouse', V(xm - 0.7, y + 0.1, CF), (0.17, 0.13), 0.42, lambda q: mouse(q, 1.25, (((-0.06, -0.02, 0.14), (-0.1, -0.11, 0.2)), ((0.06, -0.02, 0.14), (0.12, -0.09, 0.17)))), turn=18, at=(0, -0.11, 0.17), n=(0, -1, 0))
    mouse_bits(d, k=1.25)
    d('white', lambda q: q.cyl(V(0, 0, 0.37), 0.045, 0.05, seg=12).blob(V(0, 0, 0.42), (0.062, 0.06, 0.038), seg=12, rings=7).blob(V(0, -0.045, 0.13), (0.068, 0.045, 0.09), seg=10, rings=7))
    d('steel', lambda q: q.tube([V(0.15, -0.11, 0.21), V(0.2, -0.16, 0.36)], [0.007, 0.006], seg=5).blob(V(0.205, -0.165, 0.375), (0.022, 0.01, 0.03), seg=8, rings=5))
    p, d = thing('mouse_guest', 'mouse', V(xm + 0.6, y + 0.02, CF), (0.19, 0.13), 0.4, lambda q: [place(mouse(s, 1.1, (((-0.06, -0.02, 0.14), (-0.05, -0.12, 0.16)), ((0.06, -0.02, 0.14), (0.05, -0.12, 0.16)))) or s, Matrix.Translation((0, 0, 0.09))) and q.bm.from_mesh(as_mesh(s)) for s in (Shape(),)], turn=-32, at=(0, -0.13, 0.2), n=(0, -1, 0))
    mouse_bits(d, (0, 0, 0.09), 1.1)
    d('red', lambda q: q.cyl(V(0, 0, 0.045), 0.1, 0.09, seg=16, bev=0.02))
    d('cheese', lambda q: q.prism([V(-0.05, -0.17, 0.25), V(0.05, -0.17, 0.25), V(0, -0.13, 0.33)], V(0, -0.02, 0)))


def as_mesh(s):
    me = bpy.data.meshes.new('tmp')
    s.bm.to_mesh(me)
    s.bm.free()
    return me


# ===================================================================== the walls =====================================================================
def boxes_round(sh, F, u0, u1, z0, z1, hole, d0, d1):
    """A slab of wall round a window: four boxes that don't share a face. F(u, d, z) -> point."""
    a, b, c, d = hole
    for p, q, r, s in ((u0, u1, z0, c), (u0, u1, d, z1), (u0, a, c + 0.0015, d - 0.0015), (b, u1, c + 0.0015, d - 0.0015)):
        A, C = F(p, d0, r), F(q, d1, s)
        sh.box(V(min(A.x, C.x), min(A.y, C.y), r), V(max(A.x, C.x), max(A.y, C.y), s), 0, step=0.5)


def walls():
    z0 = FZ + 0.006
    P = {}
    # ----- plaster at the back, with the window, and on the left
    for nm, u0, u1, hole in (('wall_a', LX + 0.006, -1.4 - e_, None), ('wall_b', -1.4, 0.6, WIN), ('wall_c', 0.6 + e_, GX1, None)):
        f = Fine()
        if hole:
            boxes_round(f, lambda u, d, z: V(u, d, z), u0, u1, z0, WT, hole, BY, BY + TH)
        else:
            f.box(V(u0, BY, z0), V(u1, BY + TH, WT), 0, step=0.5)
        P[nm] = part('wall', 'wall', f)
    for nm, a, b in (('wall_d', WY0, 0.2 - e_), ('wall_e', 0.2, BY + TH)):
        P[nm] = part('wall', 'wall', Fine().box(V(LX - TH, a, z0), V(LX, b, WT), 0, step=0.5))
    # tiles over the worktops
    for nm, a, b in (('wall_a', -2.42, -1.41), ('wall_b', -1.395, 0.595), ('wall_c', 0.61, 1.5)):
        top = FZ + 1.36 if nm != 'wall_b' else WIN[2] - 0.05
        q = Shape().box(V(a, BY - 0.012, ZT - 0.05), V(b, BY + 0.01, top))
        deco(P[nm], 'tile', q)
        masonry(P[nm], V(a, BY - 0.012, 0), X, b - a, -Y, ZT, top, 0.2, 0.1, ('tile',), 'grout', 0, None, 0.007)
    sk = Shape()      # skirting
    sk.box(V(LX, WY0 + 0.02, FZ + 0.01), V(LX + 0.025, 0.19, FZ + 0.14), 0.006)
    deco(P['wall_d'], 'cream', sk)
    # ----- bricks outside
    y0, y1 = BY + TH + 0.006, BY + 2 * TH + 0.006
    F = {}
    for nm, u0, u1, hole in (('brick_a', LX - TH, -1.6 - e_, None), ('brick_b', -1.6, 0.8, WIN), ('brick_c', 0.8 + e_, GX1, None)):
        f = Fine()
        if hole:
            boxes_round(f, lambda u, d, z: V(u, d, z), u0, u1, z0, WT, hole, y0, y1)
        else:
            f.box(V(u0, y0, z0), V(u1, y1, WT), 0, step=0.5)
        F[nm] = p = part('brick_wall', 'brick', f)
        sk = (lambda u, z: WIN[0] - 0.02 < u - 1.6 < WIN[1] + 0.02 and WIN[2] - 0.02 < z < WIN[3] + 0.02) if hole else None
        masonry(p, V(u0, y1, 0), X, u1 - u0, Y, z0, WT, 0.26, 0.1, ('brick_b', 'brick_c'), 'mortar', 0.35, sk, 0.01, hash_(nm))
        for x, z, mc in ((u0 + 0.35, 2.05, 0), (u1 - (1.15 if nm == 'brick_c' else 0.35), 3.75, 0), (u1 - (1.15 if nm == 'brick_c' else 0.35), 2.05, 0.2)):
            scr(p, V(x, y1, z), Y, not mc, mc)
    x0, x1 = LX - 2 * TH - 0.006, LX - TH - 0.006
    for nm, a, b in (('brick_d', WY0, 0.5 - e_), ('brick_e', 0.5, y1)):
        F[nm] = p = part('brick_wall', 'brick', Fine().box(V(x0, a, z0), V(x1, b, WT), 0, step=0.5))
        masonry(p, V(x0, a, 0), Y, b - a, -X, z0, WT, 0.26, 0.1, ('brick_b', 'brick_c'), 'mortar', 0.35, None, 0.01, hash_(nm))
        for y, z, mc in ((a + 0.35, 2.05, 0), (b - 0.35, 3.75, 0), (b - 0.35, 2.05, 0.2)):
            scr(p, V(x0, y, z), -X, not mc, mc)
    # the plaster is screwed on from outside, under the bricks
    for nm, x, z in (('wall_a', -2.4, 2.3), ('wall_a', -2.7, 3.5), ('wall_b', -0.9, 2.2), ('wall_b', 0.2, 2.2), ('wall_c', 1.5, 3.4), ('wall_c', 3.14, 2.4)):
        anchor(P[nm], V(x, BY + TH, z), Y, 0 if z < 2.5 else 0.15)
    for nm, y, z in (('wall_d', -1.3, 2.9), ('wall_d', -0.4, 3.4), ('wall_e', 0.95, 2.3), ('wall_e', 1.7, 3.4)):
        anchor(P[nm], V(LX - TH, y, z), -X, 0 if z < 2.5 else 0.15)
    # ----- oak along the top
    z1 = WT + 0.006
    caps = {}
    for nm, a, b, c, d in (('cap_a', LX + 0.085, 0.35 - e_, BY - 0.07, GY1 + 0.02), ('cap_b', 0.35, GX1 + 0.05, BY - 0.07, GY1 + 0.02), ('cap_c', LX - 0.42, LX + 0.081, WY0 - 0.06, GY1 + 0.02)):
        caps[nm] = p = part('cornice', 'oak', Fine().box(V(a, c, z1), V(b, d, z1 + 0.16), 0, step=0.4), bev=0.018)
        for t, mc in ((0.13, 0), (0.87, 0.1)):
            o = V(a + (b - a) * t, (c + d) / 2, z1 + 0.16) if nm != 'cap_c' else V((a + b) / 2, c + (d - c) * t, z1 + 0.16)
            scr(p, o, Z, not mc, mc)
    for nm, x in (('wall_a', -2.0), ('wall_b', -0.6), ('wall_c', 1.6)):
        anchor(P[nm], V(x, BY + 0.095, WT), Z)
    for nm, y in (('wall_d', -0.9), ('wall_e', 1.4)):
        anchor(P[nm], V(LX - 0.09, y, WT), Z)
    # ----- the window
    a, b, c, d = WIN
    f = Fine()
    f.px.box(V(a + 0.005, BY + 0.004, c + 0.005), V(b - 0.005, BY + TH, d - 0.005), 0)

    def frame_(q):
        y0, y1 = BY + 0.02, BY + 0.1
        for u0, u1, v0, v1 in ((a + 0.005, b - 0.005, c + 0.005, c + 0.08), (a + 0.005, b - 0.005, d - 0.08, d - 0.005), (a + 0.005, a + 0.075, c + 0.081, d - 0.081), (b - 0.075, b - 0.005, c + 0.081, d - 0.081)):
            q.box(V(u0, y0, v0), V(u1, y1, v1), 0.006)
        xm = (a + b) / 2
        q.box(V(xm - 0.085, y0 - 0.016, c + 0.081), V(xm + 0.085, y1, d - 0.081), 0.006)
        for s in (-1, 1):
            q.box(V(xm + s * 0.325 - 0.27 + 0.045, y0 + 0.02, 3.22), V(xm + s * 0.325 + 0.225, y1 - 0.02, 3.25))
    f.look(frame_)
    w = part('window', 'cream', f)
    decal(deco(w, 'glass', Shape().box(V(a + 0.07, BY + 0.055, c + 0.07), V(b - 0.07, BY + 0.065, d - 0.07))))
    q = Shape().box(V(a - 0.06, BY - 0.07, c - 0.045), V(b + 0.06, BY + 0.03, c + 0.003), 0.012)
    deco(P['wall_b'], 'oak', q)
    q = Shape()
    for u0, u1, v0, v1 in ((a - 0.07, a + 0.002, c, d + 0.07), (b - 0.002, b + 0.07, c, d + 0.07), (a, b, d - 0.002, d + 0.07)):
        q.box(V(u0, BY - 0.025, v0), V(u1, BY + 0.01, v1), 0.005)
    deco(P['wall_b'], 'cream', q)
    xm = (a + b) / 2
    scr(w, V(xm, BY + 0.004, 2.98), -Y, True)
    scr(w, V(xm, BY + TH, 3.38), Y, min_cx=0.2)
    deco(w, 'cream', Shape().box(V(xm - 0.085, BY + 0.095, c + 0.081), V(xm + 0.085, BY + TH, d - 0.081), 0.006))
    # little curtains on a brass rod
    cu = Shape()
    for s in (-1, 1):
        x0_ = xm + s * 0.47
        K.sheet(cu, [[V(x0_ - 0.17 + 0.34 * i / 20, BY - 0.045 + 0.018 * math.sin(i * PI / 2), 3.5 - 0.52 * j / 5) for j in range(6)] for i in range(21)], 0.008)
    deco(w, 'cloth', cu)
    deco(w, 'brass', Shape().cyl(V(xm, BY - 0.045, 3.51), 0.011, b - a - 0.06, axis=X, seg=8))
    # ----- outside: a flower box, a lamp, a drainpipe, a nesting box and a climbing rose
    f = Fine().box(V(xm - 0.6, y1 + 0.007, c - 0.47), V(xm + 0.6, y1 + 0.25, c - 0.12), 0, step=0.4)
    p = part('flower_box', 'paint', f, bev=0.012)
    lf, lf2, fl, fl2 = Shape(), Shape(), Shape(), Shape()
    for _ in range(170):
        o = V(xm + RND.uniform(-0.57, 0.57), y1 + RND.uniform(0.03, 0.25), c - 0.12 + RND.uniform(0.0, 0.12))
        dd = V(RND.uniform(-1, 1), RND.uniform(-0.3, 1), RND.uniform(-0.2, 1)).normalized()
        K.leaf(RND.choice((lf, lf2)), o, dd * 0.05, dd.cross(Z + X * 0.1).normalized() * 0.03, 0.008)
    for _ in range(34):
        RND.choice((fl, fl2)).blob(V(xm + RND.uniform(-0.56, 0.56), y1 + RND.uniform(0.04, 0.26), c + RND.uniform(-0.05, 0.07)), (0.034, 0.034, 0.03), seg=7, rings=5)
    for m, q in (('leaf', lf), ('leaf_b', lf2)):
        decal(deco(p, m, q))
    deco(p, 'bloom', fl)
    deco(p, 'white', fl2)
    scr(p, V(xm - 0.36, y1 + 0.25, c - 0.3), Y, True)
    scr(p, V(xm + 0.36, y1 + 0.25, c - 0.3), Y, min_cx=0.2)
    anchor(F['brick_b'], V(xm, y1, c - 0.295), Y)
    # the drainpipe
    f = Fine()
    f.px.box(V(3.02, y1 + 0.007, z0 + 0.05), V(3.36, y1 + 0.17, WT - 0.05), 0)
    f.look(lambda q: q.cyl(V(3.19, y1 + 0.09, (z0 + WT) / 2), 0.055, WT - z0 - 0.1, seg=14).box(V(3.03, y1 + 0.01, WT - 0.3), V(3.35, y1 + 0.17, WT - 0.05), 0.02))
    p = part('drainpipe', 'copper', f, 0.05)
    deco(p, 'iron', Shape().box(V(3.09, y1 + 0.007, 2.7), V(3.29, y1 + 0.17, 2.9), 0.01).box(V(3.12, y1 + 0.007, 1.9), V(3.26, y1 + 0.155, 1.94), 0.004))
    scr(p, V(3.19, y1 + 0.17, 2.8), Y, True, 0.05)
    anchor(F['brick_c'], V(3.19, y1, 3.0), Y, 0.05)
    # a nesting box with a tit
    o = V(1.55, y1 + 0.007, 3.05)
    f = Fine()
    f.px.box(o + V(-0.17, 0, -0.22), o + V(0.17, 0.2, 0.2), 0)
    f.look(lambda q: q.box(o + V(-0.14, 0, -0.22), o + V(0.14, 0.2, 0.14), 0.006))
    p = part('nesting_box', 'oak', f)
    deco(p, 'paint_b', Shape().prism([o + V(-0.19, 0, 0.12), o + V(0.0, 0, 0.26), o + V(0.19, 0, 0.12), o + V(0.19, 0, 0.16), o + V(0.0, 0, 0.3), o + V(-0.19, 0, 0.16)], Y * 0.24))
    decal(deco(p, 'black', Shape().cyl(o + V(0, 0.2, 0.05), 0.045, 0.006, axis=Y, seg=16)))
    deco(p, 'yellow', Shape().blob(o + V(0, 0.215, 0.045), (0.03, 0.03, 0.035), seg=9, rings=6))
    deco(p, 'blue', Shape().blob(o + V(0, 0.21, 0.08), (0.03, 0.03, 0.018), seg=9, rings=5))
    deco(p, 'oak_b', Shape().cyl(o + V(0, 0.23, -0.02), 0.01, 0.09, axis=Y, seg=6))
    scr(p, o + V(0, 0.2, -0.13), Y, True)
    anchor(F['brick_c'], o + V(0, -0.007, -0.03), Y)
    # an old lamp
    o = V(-2.35, y1 + 0.007, 3.1)
    f = Fine()
    f.px.box(o + V(-0.165, 0, -0.165), o + V(0.165, 0.16, 0.165), 0)
    f.look(lambda q: K.turned(q, [(0.0, 0.0), (0.16, 0.0), (0.16, 0.04), (0.12, 0.07), (0.1, 0.16), (0.0, 0.16)], o, axis=Y, seg=20))
    p = part('outdoor_lamp', 'iron', f)
    q = Shape().tube([o + V(0, 0.1, 0.08), o + V(0, 0.2, 0.24), o + V(0, 0.36, 0.24), o + V(0, 0.4, 0.14)], [0.018] * 4, seg=8).lathe([(0.15, 0.0), (0.13, 0.04), (0.05, 0.09), (0.03, 0.13)], o + V(0, 0.4, 0.02), seg=18)
    deco(p, 'iron', q)
    deco(p, 'lamp', Shape().blob(o + V(0, 0.4, 0.0), (0.055, 0.055, 0.06), seg=12, rings=8))
    scr(p, o + V(0, 0.16, 0), Y, True)
    anchor(F['brick_a'], o + V(0, -0.007, 0), Y)
    # the garden hose on the left, and a rose that climbs round it
    o = V(x0 - 0.007, -0.7, 2.75)
    f = Fine()
    f.px.cyl(o + V(-0.085, 0, 0), 0.3, 0.17, axis=X, seg=20)
    f.look(lambda q: [K.torus(q, o + V(-0.04 - 0.035 * i, 0, 0), 0.25 - 0.012 * (i % 2), 0.026, axis=X, seg=22, ring=6) for i in range(4)] + [q.cyl(o + V(-0.085, 0, 0), 0.2, 0.17, axis=X, seg=24)])
    p = part('garden_hose', 'leaf', f)
    deco(p, 'iron', K.spokes(Shape(), o + V(-0.172, 0, 0), X, 0.2, 5, 0.03, 0.01).cyl(o + V(-0.172, 0, 0), 0.1, 0.012, axis=X, seg=16))
    deco(p, 'leaf', Shape().tube([o + V(-0.09, 0.25, -0.05), o + V(-0.09, 0.27, -0.4), o + V(-0.09, 0.2, -0.8)], [0.026] * 3, seg=7))
    deco(p, 'brass', Shape().cyl(o + V(-0.09, 0.193, -0.85), 0.03, 0.12, r2=0.018, seg=9))
    scr(p, o + V(-0.178, 0, 0), -X, True)
    anchor(F['brick_d'], o + X * 0.007, -X)
    K.climber(B, F['brick_e'], lambda u, v: (V(x0, u, v), -X), ((1.55, z0, WT - 0.1, 0.8), (1.1, z0, 3.3, 0.6), (2.1, z0, 3.5, 0.6)), ('leaf', 'leaf_b'), ('bloom',), 'bark', 110, 0.1, RND, 0.036, 0.11)
    # on top: a pot that trails, and a pigeon
    c_ = V(-0.9, (BY + GY1) / 2 - 0.02, z1 + 0.167)
    p, dd = thing('trailing_plant', 'terra', c_, (0.18, 0.17), 0.25, lambda q: q.lathe([(0.1, 0), (0.15, 0.2), (0.17, 0.2), (0.17, 0.25), (0.0, 0.25)], seg=20), caps['cap_a'], at=(0, 0, 0.25))
    trail(p, c_ + Z * 0.24)
    c_ = V(2.3, (BY + GY1) / 2 - 0.02, z1 + 0.167)
    p, dd = thing('basket', 'oak_b', c_, (0.26, 0.19), 0.26, lambda q: q.box(V(-0.26, -0.19, 0), V(0.26, 0.19, 0.22), 0.03).box(V(-0.275, -0.2, 0.2), V(0.275, 0.2, 0.26), 0.02), caps['cap_b'], turn=6)
    dd('oak', lambda q: [q.box(V(-0.264, -0.194, 0.03 + 0.05 * k), V(0.264, 0.194, 0.05 + 0.05 * k), 0.004) for k in range(4)] + [K.torus(q, V(0, 0, 0.2), 0.2, 0.014, axis=Y, seg=18, ring=6, a0=0, a1=180)])
    return P


def hash_(s):
    return sum(ord(c) * (i + 1) for i, c in enumerate(s))


def trail(p, c, reach=0.6, n=9, size=0.05, dirs=(-PI, 0)):
    """Shoots that hang down from a pot at c, on the side of the angles dirs."""
    lf, lf2, st = Shape(), Shape(), Shape()
    for k in range(n):
        a = dirs[0] + (dirs[1] - dirs[0]) * (k + 0.5) / n
        h = V(math.cos(a), math.sin(a), 0)
        ln = reach * RND.uniform(0.6, 1.1)
        pts = [c, c + h * 0.17 + Z * 0.08, c + h * 0.29 - Z * 0.05, c + h * 0.31 - Z * ln * 0.6, c + h * 0.3 - Z * ln]
        st.tube(pts, [0.008] * 5, seg=4)
        for i in range(22):
            t = RND.uniform(0.2, 3.99)
            i0 = int(t)
            o = pts[i0].lerp(pts[i0 + 1], t - i0)
            d = V(RND.uniform(-1, 1), RND.uniform(-1, 1), RND.uniform(-0.8, 0.4)).normalized()
            s = d.cross(h)
            K.leaf(RND.choice((lf, lf2)), o, d * size, (s.normalized() if s.length > 0.1 else X) * size * 0.6, 0.008)
    decal(deco(p, 'leaf', lf))
    decal(deco(p, 'leaf_b', lf2))
    deco(p, 'leaf', st)


# ===================================================================== the cooking island =====================================================================
IX0, IX1 = -1.4, 1.6
IY0, IY1 = -1.0, -0.28      # its cupboards; the marble sticks out to the front, for the stools


def fronts(d, cells, y, m='paint', knob='brass', t=0.02):
    """Drawers and doors on a front that looks to -y: cells (x0, x1, z0, z1, kind), kind 'd' drawer, 'l'/'r' a door with its knob there."""
    def panels(q):
        for x0, x1, z0, z1, _ in cells:
            q.box(V(x0 + 0.008, y - t, z0 + 0.008), V(x1 - 0.008, y + 0.004, z1 - 0.008), 0.004)
    d(m, panels)

    def inset(q):
        for x0, x1, z0, z1, k in cells:
            if k != 'd':
                a, b, c, e = x0 + 0.055, x1 - 0.055, z0 + 0.055, z1 - 0.055
                for u0, u1, v0, v1 in ((a, b, c, c + 0.01), (a, b, e - 0.01, e), (a, a + 0.01, c, e), (b - 0.01, b, c, e)):
                    q.box(V(u0, y - t - 0.004, v0), V(u1, y - t + 0.002, v1))
    if any(k != 'd' for *_, k in cells):
        d('paint_b' if m == 'paint' else 'oak', inset, True)

    def knobs(q):
        for x0, x1, z0, z1, k in cells:
            xm = (x0 + x1) / 2
            if k == 'd':
                w, z = min(0.12, (x1 - x0) * 0.25), (z0 + z1) / 2
                q.tube([V(xm - w, y - t, z), V(xm - w, y - t - 0.03, z), V(xm + w, y - t - 0.03, z), V(xm + w, y - t, z)], [0.008] * 4, seg=6)
            else:
                x = x0 + 0.03 if k == 'l' else x1 - 0.03
                q.blob(V(x, y - t - 0.018, z1 - 0.12), (0.016, 0.018, 0.016), seg=8, rings=6)
    d(knob, knobs)


def veins(host, x0, x1, y0, y1, z, seed=0, n=9):
    """The veins of the marble, as paint."""
    rng = random.Random(seed)
    q = Shape()
    for _ in range(n):
        p = V(rng.uniform(x0, x1), rng.uniform(y0, y1), z)
        a = rng.uniform(0.35, 0.95) * rng.choice((1, 1, 1, -1))
        w = rng.uniform(0.004, 0.011)
        last = None
        for k in range(12):
            s = V(-math.sin(a), math.cos(a), 0) * w * (1 - k / 12)
            if x0 + 0.02 < p.x < x1 - 0.02 and y0 + 0.02 < p.y < y1 - 0.02:
                now = (q.bm.verts.new(p + s + Z * 0.002), q.bm.verts.new(p - s + Z * 0.002))
                if last:
                    q.bm.faces.new((last[1], now[1], now[0], last[0]))
                last = now
            else:
                last = None
            a += rng.uniform(-0.45, 0.45)
            p = p + V(math.cos(a), math.sin(a), 0) * 0.085
    decal(deco(host, 'vein', q))


def island():
    # ----- the plinth
    f = Fine().box(V(IX0 + 0.05, IY0 + 0.06, ZF), V(IX1 - 0.002, IY1 - 0.06, ZF + 0.15), 0, step=0.4)
    pl = part('plinth', 'dark', f, bev=0.006)
    for x in (-1.0, 0.45, 1.1):
        anchor(floor_at(x, -0.65), V(x, -0.65, FZ), Z)
    # ----- three cupboards, drawers and an oven on the cook's side
    z0 = ZF + 0.157
    CB = []
    for x0, x1, cells in ((IX0, -0.47, ((-0.42, 0.0, 0.0, 0.46, 'r'), (0.0, 0.42, 0.0, 0.46, 'l'))), (-0.464, 0.64, None), (0.646, IX1, ((-0.45, 0.45, 0.0, 0.18, 'd'), (-0.45, 0.45, 0.18, 0.33, 'd'), (-0.45, 0.45, 0.33, 0.46, 'd')))):
        f = Fine().box(V(x0, IY0, z0), V(x1, IY1, ZU), 0, step=0.4)
        p = part('island_cupboard', 'paint', f, bev=0.006)
        g = at_(V((x0 + x1) / 2, IY1, z0), 180)

        def d(m, fn, paint=False, p=p, g=g):
            q = Shape()
            fn(q)
            o = deco(p, m, place(q, g))
            return decal(o) if paint else o
        if cells:
            fronts(d, cells, 0.0, 'cream')
        else:
            d('steel', lambda q: q.box(V(-0.5, -0.025, 0.02), V(0.5, 0.004, 0.45), 0.008))
            d('black', lambda q: q.box(V(-0.4, -0.03, 0.06), V(0.4, -0.02, 0.33), 0.006))
            d('fire', lambda q: q.box(V(-0.36, -0.034, 0.075), V(0.36, -0.028, 0.11)), True)
            d('brass', lambda q: [q.tube([V(-0.4, -0.02, 0.365), V(-0.4, -0.06, 0.365), V(0.4, -0.06, 0.365), V(0.4, -0.02, 0.365)], [0.012] * 4, seg=7)] + [q.cyl(V(-0.35 + 0.14 * k, -0.035, 0.415), 0.022, 0.03, axis=Y, seg=10) for k in range(6)])
        anchor(pl, V((x0 + x1) / 2 + 0.05, -0.64, ZF + 0.15), Z)
        CB.append(p)
    # slats on the end that looks at the dresser
    q = Shape()
    for k in range(9):
        q.box(V(IX0 - 0.02, IY0 + 0.03 + 0.077 * k, z0 + 0.01), V(IX0 + 0.004, IY0 + 0.08 + 0.077 * k, ZU - 0.004), 0.004)
    deco(CB[0], 'oak', q)
    # ----- the side of the stools: cook books, slats, and bottles
    y0, y1 = IY0 - 0.17, IY0 - 0.006

    def front(name, x0, x1, inner):
        f = Fine()
        f.px.box(V(x0, y0, ZF), V(x1, y1, ZU), 0)
        f.look(inner)
        return part(name, 'oak', f)
    xs = (IX0, -0.42, 0.62, IX1)
    for k in range(3):
        a, b = xs[k] + (0.003 if k else 0), xs[k + 1] - 0.003
        xm = (a + b) / 2
        if k == 1:      # slats
            p = front('island_slats', a, b, lambda q: [q.box(V(a, y0 + 0.02, ZF), V(b, y1, ZU), 0)] + [q.box(V(a + (b - a) * (i + 0.12) / 16, y0, ZF + 0.03), V(a + (b - a) * (i + 0.88) / 16, y0 + 0.03, ZU - 0.01), 0.005) for i in range(16)])  # noqa: B023
            decal(deco(p, 'dark', Shape().box(V(a + 0.01, y0 + 0.017, ZF + 0.03), V(b - 0.01, y0 + 0.022, ZU - 0.01))))
            deco(p, 'brass', Shape().tube([V(a + 0.03, y0 - 0.12, ZF + 0.2), V(b - 0.03, y0 - 0.12, ZF + 0.2)], [0.02] * 2, seg=10).tube([V(a + 0.1, y0 + 0.01, ZF + 0.2), V(a + 0.1, y0 - 0.12, ZF + 0.2)], [0.012] * 2, seg=7).tube([V(b - 0.1, y0 + 0.01, ZF + 0.2), V(b - 0.1, y0 - 0.12, ZF + 0.2)], [0.012] * 2, seg=7))
            for x, mc in ((xm - 0.3, 0), (xm + 0.3, 0.1)):
                scr(p, V(x, y0, ZF + 0.42), -Y, not mc, mc)
        else:
            def niche(q, a=a, b=b, xm=xm):
                q.box(V(a, y1 - 0.02, ZF), V(b, y1, ZU), 0)
                for u in (a, b - 0.03):
                    q.box(V(u, y0, ZF), V(u + 0.03, y1 - 0.02, ZU), 0.003)
                for v in (0.0, 0.29, UH - 0.03):
                    q.box(V(a + 0.03, y0, ZF + v), V(b - 0.03, y1 - 0.02, ZF + v + (0.06 if v == 0 else 0.03)), 0.003)
                q.box(V(xm - 0.1, y0, ZF + 0.06), V(xm + 0.1, y1 - 0.02, ZU - 0.03), 0.004)
            p = front('island_shelves', a, b, niche)
            scr(p, V(xm, y0, ZF + 0.47), -Y, True)
            sh = {}
            for v in (0.06, 0.32):
                for u0, u1 in ((a + 0.035, xm - 0.105), (xm + 0.105, b - 0.035)):
                    x = u0
                    while x < u1 - 0.035:
                        if k == 0:
                            w = RND.uniform(0.03, 0.055)
                            h = RND.uniform(0.17, 0.23)
                            sh.setdefault(RND.choice(('red', 'blue', 'cream', 'yellow', 'paint', 'plum')), Shape()).box(V(x, y0 + 0.03, ZF + v), V(min(x + w - 0.004, u1), y1 - 0.02, ZF + v + h), 0.003)
                            x += w
                        else:
                            c = V(x + 0.05, (y0 + y1) / 2 - 0.01, ZF + v)
                            m = RND.choice(('bottle', 'wine', 'orange', 'bottle'))
                            sh.setdefault(m, Shape()).lathe([(0.0, 0), (0.038, 0), (0.038, 0.12), (0.014, 0.165), (0.014, 0.215), (0.0, 0.215)], c, seg=10)
                            sh.setdefault('cream', Shape()).cyl(c + Z * 0.075, 0.0395, 0.05, seg=10)
                            x += 0.095
            for m, q in sh.items():
                deco(p, m, q)
        anchor(CB[k], V(xm if k != 1 else 0.36, IY0, ZF + (0.4 if k != 1 else 0.33)), -Y)
    # ----- marble: down the right-hand end, and over the top in two slabs
    f = Fine().box(V(IX1 + 0.007, IY0 - 0.5, ZF), V(IX1 + 0.167, IY1 + 0.08, ZU), 0, step=0.4)
    p = part('marble_end', 'marble', f, bev=0.012)
    end = Shape()
    rng = random.Random(4)
    for _ in range(6):
        y, z, a = rng.uniform(-1.4, -0.4), ZF + rng.uniform(0.05, 0.3), rng.uniform(0.5, 1.2)
        last = None
        for k in range(8):
            w = 0.008 * (1 - k / 8)
            now = [V(IX1 + 0.169, y - w * math.sin(a), z + w * math.cos(a)), V(IX1 + 0.169, y + w * math.sin(a), z - w * math.cos(a))]
            if last and ZF + 0.02 < z < ZU - 0.02 and -1.46 < y < -0.24:
                end.bm.faces.new([end.bm.verts.new(v) for v in (last[0], last[1], now[1], now[0])])
            last = now
            a += rng.uniform(-0.4, 0.4)
            y, z = y + 0.075 * math.cos(a), z + 0.075 * math.sin(a)
    for f_ in end.bm.faces:
        f_.normal_update()
        if f_.normal.x < 0:
            f_.normal_flip()
    decal(deco(p, 'vein', end))
    # with a towel on a rail
    xo = IX1 + 0.167
    deco(p, 'brass', Shape().tube([V(xo, -0.72, ZF + 0.5), V(xo + 0.06, -0.72, ZF + 0.5), V(xo + 0.06, -0.32, ZF + 0.5), V(xo, -0.32, ZF + 0.5)], [0.011] * 4, seg=7))
    deco(p, 'cloth', K.sheet(Shape(), [[V(xo + 0.06 + u, -0.66 + 0.26 * i / 8 + 0.006 * math.sin(v * 30), v) for u, v in ((-0.02, ZF + 0.32), (-0.018, ZF + 0.5), (0.0, ZF + 0.516), (0.018, ZF + 0.5), (0.022, ZF + 0.35), (0.026, ZF + 0.2))] for i in range(9)], 0.008))
    scr(p, V(xo, -1.0, ZF + 0.26), X, True)
    anchor(CB[2], V(IX1, -0.65, ZF + 0.4), X)
    y0, y1 = IY0 - 0.5, IY1 + 0.08
    L = part('marble_top', 'marble', bx(IX0 - 0.06, -0.33 - e_, y0, y1, ZC, ZT, 0.45), bev=0.014)
    R = part('marble_top', 'marble', bx(-0.33, IX1 + 0.18, y0, y1, ZC, ZT, 0.45), bev=0.014)
    veins(L, IX0 - 0.05, -0.34, y0, y1, ZT, 1, 7)
    veins(R, -0.32, IX1 + 0.17, y0, y1, ZT, 2, 11)
    for p, x, mc in ((L, -0.72, 0), (R, 0.6, 0), (R, 1.45, 0.1), (L, -1.27, 0.25)):
        scr(p, V(x, y0, (ZC + ZT) / 2), -Y, not mc, mc)
    scr(R, V(IX1 + 0.18, -0.42, (ZC + ZT) / 2), X, min_cx=0.2)
    for p, x in ((CB[0], -0.95), (CB[1], 0.15), (CB[2], 1.1)):
        anchor(p, V(x, -0.64, ZU), Z)
    # two places are laid
    for m, fn in (('blue', lambda q, x: q.cyl(V(x, -1.28, ZT + 0.006), 0.13, 0.01, seg=24)), ('white', lambda q, x: q.lathe([(0.06, 0.012), (0.1, 0.02), (0.1, 0.026), (0.0, 0.018)], V(x, -1.28, ZT), seg=22)), ('steel', lambda q, x: [q.box(V(x + a, -1.36, ZT), V(x + a + 0.014, -1.2, ZT + 0.008), 0.002) for a in (-0.18, 0.155, 0.185)])):
        q = Shape()
        for x in (0.95,):
            fn(q, x)
        deco(R, m, q)
    # ----- the range
    zt = ZT + 0.007
    RX, RY = 0.33, -0.52
    rg, d = thing('range', 'steel', V(RX, RY, zt), (0.58, 0.27), 0.15, lambda q: q.box(V(-0.58, -0.27, 0), V(0.58, 0.27, 0.12), 0.012), R, at=False)
    d('black', lambda q: q.box(V(-0.55, -0.24, 0.118), V(0.55, 0.22, 0.126), 0.003))

    def grates(q):
        for a in (-0.355, 0.355):
            for b in (-0.19, -0.065, 0.06, 0.185):
                q.box(V(a - 0.22, b - 0.012 - 0.005, 0.12), V(a + 0.22, b + 0.012 - 0.005, 0.15), 0.004)
            for u in (-0.2, 0.0, 0.2):
                q.box(V(a + u - 0.011, -0.205, 0.121), V(a + u + 0.011, 0.19, 0.148), 0.004)
    d('iron', grates)
    d('fire_b', lambda q: [q.cyl(V(a + 0.1 * math.cos(w), 0.1 * math.sin(w) - 0.005, 0.138), 0.011, 0.026, r2=0.002, seg=5) for a in (-0.355, 0.355) for w in (2 * PI * k / 14 for k in range(14))])
    d('brass', lambda q: [q.cyl(V(-0.44 + 0.176 * k, 0.285, 0.06), 0.026, 0.035, axis=Y, seg=12) for k in range(6)])
    d('enamel', lambda q: q.box(V(-0.5, -0.276, 0.03), V(0.5, -0.268, 0.09), 0.002))
    zr = zt + 0.157
    # a big pan of soup
    p, d = thing('soup_pan', 'copper', V(RX - 0.355, RY, zr), (0.2, 0.2), 0.3, lambda q: q.lathe([(0.0, 0), (0.175, 0), (0.185, 0.02), (0.185, 0.24), (0.19, 0.25), (0.12, 0.285), (0.0, 0.295)], seg=30), rg)
    d('brass', lambda q: [q.tube([V(s * 0.18, -0.07, 0.18), V(s * 0.24, -0.06, 0.19), V(s * 0.24, 0.06, 0.19), V(s * 0.18, 0.07, 0.18)], [0.013] * 4, seg=7) for s in (-1, 1)])
    d('steam', lambda q: [q.blob(V(0.13 + 0.04 * math.sin(k * 1.7), 0.07 + 0.03 * math.cos(k), 0.34 + 0.095 * k), (0.045 + 0.012 * k,) * 3, seg=9, rings=6) for k in range(5)])
    # and a pan on fire
    p, d = thing('flambe_pan', 'iron', V(RX + 0.355, RY, zr), (0.21, 0.21), 0.15, lambda q: q.lathe([(0.0, 0), (0.17, 0), (0.205, 0.1), (0.195, 0.105), (0.165, 0.02), (0.0, 0.02)], seg=30).tube([V(0.03, 0.2, 0.09), V(0.05, 0.33, 0.135), V(0.06, 0.46, 0.145)], [0.016, 0.015, 0.02], seg=8), rg)
    d('fire', lambda q: [flame(q, V(0.115 * math.cos(a), 0.115 * math.sin(a), 0.05), 0.05, h, a) for a, h in ((0.2, 0.3), (1.2, 0.24), (2.1, 0.36), (3.0, 0.28), (4.0, 0.25), (5.2, 0.33))])
    d('yellow', lambda q: [q.blob(V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.05), (0.036, 0.036, 0.02), seg=9, rings=6) for a in (0.7, 2.6, 4.6)] + [q.cyl(V(0, 0, 0.085), 0.085, 0.13, seg=16, bev=0.015)])
    # ----- what's on the marble
    p, d = thing('chopping_board', 'orange', V(-0.93, -0.5, zt), (0.3, 0.2), 0.24, lambda q: pumpkin(q, V(0, 0.03, 0.05), 0.15, 0.17), L, turn=6)
    d('oak', lambda q: q.box(V(-0.3, -0.2, 0), V(0.3, 0.2, 0.045), 0.01))
    d('leaf', lambda q: q.cyl(V(0, 0.03, 0.225), 0.022, 0.035, seg=7).blob(V(0.2, 0.09, 0.085), (0.07, 0.07, 0.05), seg=10, rings=7))
    d('red', lambda q: [q.blob(V(-0.2 + 0.05 * k, -0.12 - 0.01 * (k % 2), 0.068), (0.026, 0.026, 0.024), seg=9, rings=6) for k in range(3)] + [q.blob(V(-0.2, 0.08, 0.085), (0.05, 0.05, 0.042), seg=11, rings=7)])
    d('orange', lambda q: [q.cyl(V(0.06 + 0.035 * k, -0.13, 0.057), 0.02, 0.012, seg=9) for k in range(5)])
    d('steel', lambda q: q.prism([V(0.0, -0.17, 0.05), V(0.2, -0.17, 0.05), V(0.19, -0.185, 0.05), V(0.0, -0.195, 0.05)], Z * 0.008))
    d('black', lambda q: q.box(V(-0.1, -0.19, 0.046), V(0.0, -0.165, 0.064), 0.004))
    p, d = thing('fruit_bowl', 'blue', V(-1.2, -1.1, zt), (0.2, 0.2), 0.2, lambda q: q.lathe([(0.08, 0), (0.09, 0.02), (0.16, 0.06), (0.2, 0.12), (0.19, 0.12), (0.15, 0.075), (0.0, 0.05)], seg=26), L, at=(0, 0, 0.2))
    d('red', lambda q: q.blob(V(0, 0, 0.145), (0.062, 0.062, 0.056), seg=12, rings=8).blob(V(-0.1, 0.05, 0.125), (0.055,) * 3, seg=10, rings=7))
    d('orange', lambda q: q.blob(V(0.09, 0.06, 0.125), (0.056,) * 3, seg=10, rings=7).blob(V(0.02, -0.11, 0.125), (0.054,) * 3, seg=10, rings=7))
    d('lime', lambda q: q.blob(V(0.1, -0.05, 0.125), (0.052,) * 3, seg=10, rings=7).blob(V(-0.08, -0.07, 0.125), (0.052, 0.052, 0.06), seg=10, rings=7))
    d('yellow', lambda q: [q.tube([V(-0.13, 0.12 - 0.03 * k, 0.13), V(-0.02, 0.15 - 0.03 * k, 0.19 + 0.01 * k), V(0.1, 0.12 - 0.03 * k, 0.16)], [0.012, 0.025, 0.01], seg=7) for k in range(2)])

    def book(q):
        g = Matrix.Translation(V(0, 0.02, 0.02)) @ Matrix.Rotation(math.radians(-24), 4, 'X')
        for s in (-1, 1):
            q.box(V(min(0, s * 0.17), 0, 0), V(max(0, s * 0.17), 0.025, 0.24), 0.004, g @ Matrix.Rotation(s * 0.12, 4, 'Z'))
    p, d = thing('cook_book', 'white', V(-0.58, -1.06, zt), (0.17, 0.165), 0.24, book, L, turn=172, at=(0.0, 0.1, 0.24))
    d('red', lambda q: [q.box(V(min(0, s * 0.18), 0.024, -0.008), V(max(0, s * 0.18), 0.032, 0.248), 0.003, Matrix.Translation(V(0, 0.02, 0.02)) @ Matrix.Rotation(math.radians(-24), 4, 'X') @ Matrix.Rotation(s * 0.12, 4, 'Z')) for s in (-1, 1)])
    d('oak', lambda q: q.box(V(-0.15, -0.05, 0), V(0.15, 0.17, 0.022), 0.006))
    d('bread', lambda q: q.box(V(0.03, -0.003, 0.12), V(0.14, 0.002, 0.21), 0, Matrix.Translation(V(0, 0.02, 0.02)) @ Matrix.Rotation(math.radians(-24), 4, 'X') @ Matrix.Rotation(0.12, 4, 'Z')), True)
    p, d = thing('bread', 'bread', V(0.18, -1.08, zt), (0.25, 0.165), 0.17, lambda q: q.blob(V(0, 0, 0.1), (0.22, 0.1, 0.075), seg=20, rings=11), R, turn=-12)
    d('oak', lambda q: q.box(V(-0.27, -0.15, 0), V(0.27, 0.15, 0.03), 0.008))
    d('crust', lambda q: [q.tube([V(a - 0.03, -0.07, 0.147), V(a, 0, 0.172), V(a + 0.03, 0.07, 0.147)], [0.006, 0.014, 0.006], seg=5) for a in (-0.12, -0.06, 0.07, 0.13)] + [q.cyl(V(-0.215, 0.0, 0.055), 0.05, 0.02, axis=(0.9, 0, 0.5), seg=12)])
    # a cake on a stand
    p, d = thing('cake', 'pink', V(1.42, -1.08, zt), (0.2, 0.2), 0.3, lambda q: q.lathe([(0.0, 0.12), (0.15, 0.12), (0.155, 0.13), (0.155, 0.25), (0.145, 0.265), (0.0, 0.268)], seg=30), R, at=(0, 0, 0.3))
    d('white', lambda q: q.lathe([(0.09, 0), (0.03, 0.02), (0.025, 0.09), (0.19, 0.1), (0.195, 0.118), (0.0, 0.118)], seg=30))
    d('cream', lambda q: [q.blob(V(0.125 * math.cos(a), 0.125 * math.sin(a), 0.275), (0.026, 0.026, 0.022), seg=8, rings=5) for a in (2 * PI * k / 12 for k in range(12))] + [q.tube([V(0.157 * math.cos(a), 0.157 * math.sin(a), 0.245 - 0.03 * abs(math.sin(a * 5))) for a in (2 * PI * k / 60 for k in range(61))], [0.009] * 61, seg=5)])
    d('red', lambda q: q.cyl(V(0, 0, 0.28), 0.06, 0.04, seg=16, bev=0.01) and [q.blob(V(0.125 * math.cos(a), 0.125 * math.sin(a), 0.3), (0.014,) * 3, seg=7, rings=5) for a in (2 * PI * k / 12 for k in range(0, 12, 2))])
    p, d = thing('wine', 'bottle', V(1.42, -0.45, zt), (0.17, 0.165), 0.42, lambda q: q.lathe([(0.0, 0), (0.055, 0), (0.055, 0.22), (0.022, 0.29), (0.02, 0.4), (0.0, 0.4)], seg=16).cyl(V(0, 0, 0.41), 0.022, 0.02, seg=10), R)
    d('cream', lambda q: q.cyl(V(0, 0, 0.12), 0.0565, 0.11, seg=16))
    d('glass', lambda q: [q.lathe([(0.04, 0), (0.006, 0.01), (0.006, 0.09), (0.04, 0.13), (0.045, 0.17), (0.034, 0.215)], V(a, b, 0), seg=14) for a, b in ((-0.12, -0.07), (0.11, -0.09))])
    d('wine', lambda q: [q.lathe([(0.0, 0.1), (0.036, 0.13), (0.04, 0.155), (0.0, 0.155)], V(a, b, 0), seg=12) for a, b in ((-0.12, -0.07), (0.11, -0.09))])
    rack(L, R)


def flame(q, c, r, h, a):
    q.tube([c, c + V(0.02 * math.cos(a), 0.02 * math.sin(a), h * 0.3), c + V(-0.03 * math.cos(a), 0.03 * math.sin(a), h * 0.65), c + V(0.03 * math.cos(a), -0.02, h)], [r * 0.7, r, r * 0.5, 0.004], seg=9)


def pumpkin(q, c, r, h):
    q.blob(c + Z * h / 2, (r, r, h / 2), seg=30, rings=10, shape=lambda v: V(v.x * (0.93 + 0.07 * abs(math.cos(3.5 * math.atan2(v.y, v.x + 1e-9)))), v.y * (0.93 + 0.07 * abs(math.cos(3.5 * math.atan2(v.y, v.x + 1e-9)))), v.z))


def pan(q, c, r, h, turn, handle):
    """A pan that hangs by its handle: c is the hook, its bottom looks along the angle turn."""
    d = V(math.cos(turn), math.sin(turn), 0)
    o = c - Z * (handle + r)
    K.turned(q, [(0.0, h), (r * 0.93, h), (r, h - 0.02), (r, 0), (r - 0.014, 0), (r - 0.014, h - 0.03), (0.0, h - 0.015)], o - d * h / 2, axis=d, seg=26)
    return o


def rack(L, R):
    """The brass rack over the island, with the copper pans, the lamps and the herbs."""
    x0, x1, y0, y1 = -1.12, 1.33, -1.02, -0.36
    z0, z1 = FZ + 2.13, FZ + 2.28
    f = Fine()
    f.px.box(V(x0, y0, z0), V(x1, y1, z1), 0)
    posts = [V(x0 + 0.03, y0 + 0.03, 0), V(x1 - 0.03, y0 + 0.03, 0), V(x1 - 0.03, y1 - 0.03, 0), V(x0 + 0.03, y1 - 0.03, 0)]

    def tubes(q):
        for z in (z0 + 0.015, z1 - 0.015):
            q.tube([V(a, b, z) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))], [0.015] * 5, seg=8)
        for k in range(1, 12):
            x = x0 + (x1 - x0) * k / 12
            q.tube([V(x, y0, z1 - 0.016), V(x, y1, z1 - 0.016)], [0.01] * 2, seg=6)
        for p in posts:
            q.tube([p + Z * (ZT + 0.002), p + Z * z1], [0.018] * 2, seg=10).cyl(p + Z * (ZT + 0.012), 0.045, 0.022, seg=14)
        for x in (x0 + 0.6, (x0 + x1) / 2, x1 - 0.6):
            q.box(V(x - 0.13, (y0 + y1) / 2 - 0.13, z1 - 0.03), V(x + 0.13, (y0 + y1) / 2 + 0.13, z1), 0.006)
    f.look(tubes)
    rk = part('pan_rack', 'brass', f)
    ym = (y0 + y1) / 2
    xm = (x0 + x1) / 2
    scr(rk, V(xm, ym, z1), Z, True)
    # pans along the front
    cp, br, st, irn = Shape(), Shape(), Shape(), Shape()
    for k, (x, y, r, h, t) in enumerate(((-0.96, y0, 0.12, 0.09, -PI / 2), (-0.64, y0, 0.155, 0.1, -PI / 2), (-0.32, y0, 0.1, 0.08, -PI / 2), (x1, -0.86, 0.13, 0.09, 0), (x1, -0.54, 0.1, 0.08, 0), (-0.75, y1, 0.13, 0.09, PI / 2))):
        c = V(x, y, z0 - 0.05)
        o = pan(cp, c, r, h, t + 0.22 * math.sin(k * 2.1 + 1), 0.17)
        bar(br, c, o + Z * r * 0.95, 0.022, 0.01)
        K.torus(br, c + Z * 0.022, 0.022, 0.005, axis=X, seg=12, ring=4)
    deco(rk, 'copper', cp)
    deco(rk, 'brass', br)
    for k, x in enumerate((-0.06, 0.06, 0.18, 0.3)):       # a ladle, a skimmer, a whisk
        c = V(x, y0, z0 + 0.0)
        st.tube([c, c - Z * 0.26], [0.007, 0.007], seg=5)
        if k % 2 == 0:
            st.blob(c - Z * 0.3 - Y * 0.02, (0.045, 0.03, 0.045), seg=12, rings=7)
        else:
            for a in (0, 1.05, 2.1):
                e = V(math.cos(a), math.sin(a), 0)
                st.tube([c - Z * 0.24, c - Z * 0.31 + e * 0.035, c - Z * 0.37 + e * 0.03, c - Z * 0.4, c - Z * 0.37 - e * 0.03, c - Z * 0.31 - e * 0.035, c - Z * 0.24], [0.004] * 7, seg=4)
    deco(rk, 'steel', st)
    # three lamps
    sh, bl = Shape(), Shape()
    for x in (-0.62, 0.02, 1.08):
        c = V(x, ym, z0 - 0.27)
        irn.tube([c + Z * 0.13, V(x, ym, z0 + 0.02)], [0.006] * 2, seg=4)
        sh.lathe([(0.15, 0.0), (0.145, 0.035), (0.09, 0.09), (0.035, 0.12), (0.03, 0.15), (0.0, 0.15)], c, seg=24).lathe([(0.0, 0.112), (0.03, 0.112), (0.085, 0.082), (0.138, 0.03), (0.15, 0.0)], c, seg=24)
        bl.blob(c + Z * 0.03, (0.05, 0.05, 0.05), seg=12, rings=8)
    deco(rk, 'enamel', sh)
    deco(rk, 'lamp', bl)
    deco(rk, 'iron', irn)
    # herbs hung up to dry, at the back
    hb, hb2, fl = Shape(), Shape(), Shape()
    for k, x in enumerate((-0.35, 0.05, 1.05)):
        c = V(x, y1, z0)
        for _ in range(26):
            d = V(RND.gauss(0, 0.05), RND.gauss(0, 0.05), -RND.uniform(0.12, 0.3))
            K.leaf((hb, hb2)[k % 2], c + d * 0.85, d * 0.2, X * 0.016, 0.004)
            hb.tube([c, c + d], [0.003, 0.003], seg=3)
    decal(deco(rk, 'leaf', hb))
    decal(deco(rk, 'leaf_b', hb2))
    fl.bm.free()
    # on top: a fish kettle and a trailing plant
    p, d = thing('stock_pot', 'steel', V(x0 + 0.42, ym, z1 + 0.007), (0.21, 0.21), 0.36, lambda q: q.lathe([(0.0, 0), (0.18, 0), (0.19, 0.02), (0.19, 0.28), (0.2, 0.29), (0.13, 0.325), (0.0, 0.335)], seg=30).cyl(V(0, 0, 0.35), 0.05, 0.03, seg=12), rk)
    d('black', lambda q: [q.tube([V(s * 0.185, -0.07, 0.2), V(s * 0.24, -0.06, 0.21), V(s * 0.24, 0.06, 0.21), V(s * 0.185, 0.07, 0.2)], [0.012] * 4, seg=7) for s in (-1, 1)])
    c = V(x1 - 0.42, ym, z1 + 0.007)
    p, d = thing('rack_plant', 'cream', c, (0.18, 0.18), 0.22, lambda q: q.lathe([(0.1, 0), (0.14, 0.1), (0.17, 0.22), (0.0, 0.22)], seg=22), rk)
    trail(p, c + Z * 0.2, 0.5, 13, 0.055, (-PI, PI))


# ===================================================================== along the back wall =====================================================================
def back_wall():
    y0, y1 = 1.68, BY - 0.012
    ym = (y0 + y1) / 2
    hy = (y1 - y0) / 2
    U = []
    for x0, x1, cells in ((-2.4, -1.1, ((-0.63, 0.0, 0.1, 0.62, 'r'), (0.0, 0.63, 0.1, 0.62, 'l'))), (-1.094, 0.2, ((-0.63, 0.0, 0.1, 0.62, 'r'), (0.0, 0.63, 0.1, 0.62, 'l'))), (0.206, 1.5, ((-0.63, 0.0, 0.1, 0.3, 'd'), (-0.63, 0.0, 0.3, 0.47, 'd'), (-0.63, 0.0, 0.47, 0.62, 'd'), (0.0, 0.63, 0.1, 0.62, 'l')))):
        xm = (x0 + x1) / 2
        w = (x1 - x0) / 2
        p, d = stand('base_cupboard', 'paint', xm, ym, (w, hy), UH, lambda q: q.box(V(-w, -hy, 0.09), V(w, hy, UH), 0.006), at=(0.0, -hy, 0.36), n=(0, -1, 0), more=(((0.32 if len(cells) < 3 else 0.31, -hy, 0.2), (0, -1, 0), 0.3),))  # noqa: B023
        d('dark', lambda q: q.box(V(-w + 0.01, -hy + 0.05, 0), V(w - 0.01, hy, 0.1)))  # noqa: B023
        fronts(d, cells, -hy)
        d('brass', lambda q: q.cyl(V(0, -hy - 0.01, 0.36), 0.085, 0.024, axis=Y, seg=18))
        U.append(p)
    T = []
    for x0, x1 in ((-2.42, -1.35 - e_), (-1.35, 0.55 - e_), (0.55, 1.515)):
        p = part('worktop', 'marble', bx(x0, x1, y0 - 0.05, y1, ZC, ZT, 0.45), bev=0.012)
        veins(p, x0, x1, y0 - 0.04, y1, ZT, int(x0 * 10) + 60, 5)
        T.append(p)
    for p, x in ((U[0], -1.85), (U[1], -0.8), (U[1], 0.0), (U[2], 1.0)):
        anchor(p, V(x, ym, ZU), Z)
    for p, x, mc in ((T[0], -2.2, 0), (T[2], 1.35, 0.1)):
        scr(p, V(x, y0 - 0.05, (ZC + ZT) / 2), -Y, not mc, mc)
    zt = ZT + 0.007
    # the sink: a big white one, with the washing-up in it
    c = V(-0.4, ym - 0.05, zt)
    p, d = thing('sink', 'white', c, (0.36, 0.25), 0.16, lambda q: [q.box(V(-0.36, -0.25, 0), V(0.36, 0.25, 0.03), 0.008)] + [q.box(V(a, -0.25, 0.02), V(b, 0.25, 0.16), 0.012) for a, b in ((-0.36, -0.3), (0.3, 0.36), (-0.08, 0.08))] + [q.box(V(-0.33, a, 0.02), V(0.33, b, 0.158), 0.012) for a, b in ((-0.25, -0.2), (0.2, 0.25))], T[1], at=(0, 0, 0.16))
    d('brass', lambda q: q.tube([V(0, 0.27, 0.0), V(0, 0.27, 0.4), V(0, 0.22, 0.47), V(0, 0.12, 0.46), V(0, 0.08, 0.38)], [0.018] * 5, seg=9).tube([V(-0.1, 0.27, 0.06), V(0.1, 0.27, 0.06)], [0.012] * 2, seg=7) and [q.blob(V(s * 0.11, 0.27, 0.075), (0.026, 0.026, 0.02), seg=9, rings=6) for s in (-1, 1)])
    d('steam', lambda q: [q.blob(V(0.19 + RND.uniform(-0.08, 0.08), RND.uniform(-0.14, 0.14), 0.12 + RND.uniform(0, 0.03)), (RND.uniform(0.025, 0.045),) * 3, seg=8, rings=6) for _ in range(14)])
    d('blue', lambda q: [K.turned(q, [(0.0, 0.0), (0.1, 0.012), (0.1, 0.02), (0.0, 0.012)], V(-0.19, -0.03 + 0.035 * k, 0.12), axis=(0, 1, 0.35), seg=18) for k in range(3)])
    # herbs on the window sill side, a toaster, the kettle, jars
    p, d = thing('herbs', 'terra', V(0.28, ym + 0.08, zt), (0.2, 0.165), 0.15, lambda q: [q.lathe([(0.055, 0), (0.075, 0.12), (0.085, 0.12), (0.085, 0.15), (0.0, 0.15)], V(a, 0, 0), seg=14) for a in (-0.1, 0.1)] + [q.box(V(-0.03, -0.05, 0.1), V(0.03, 0.05, 0.15), 0.006)], T[1], at=(0, 0, 0.15), mc=0.1)
    lv, lv2 = Shape(), Shape()
    for s, q, col in ((-1, lv, 0), (1, lv2, 1)):
        for _ in range(46):
            dd = V(RND.gauss(0, 0.5), RND.gauss(0, 0.5), RND.uniform(0.5, 1.4)).normalized()
            o = V(0.28 + s * 0.125, ym + 0.08, zt + 0.15) + dd * RND.uniform(0.03, 0.15)
            K.leaf(q, o, dd * 0.035, dd.cross(X + Y * 0.2).normalized() * 0.022, 0.006)
    decal(deco(p, 'leaf', lv))
    decal(deco(p, 'leaf_b', lv2))
    p, d = thing('toaster', 'enamel', V(-1.78, ym, zt), (0.2, 0.165), 0.24, lambda q: q.box(V(-0.19, -0.11, 0.015), V(0.19, 0.11, 0.24), 0.05), T[0], turn=-8, at=(0, 0, 0.24))
    d('bread', lambda q: [q.box(V(-0.14, b - 0.014, 0.18), V(-0.055, b + 0.014, 0.3), 0.012).box(V(0.055, b - 0.014, 0.18), V(0.14, b + 0.014, 0.3), 0.012) for b in (-0.045, 0.045)])
    d('steel', lambda q: q.box(V(-0.17, -0.1, 0), V(0.17, 0.1, 0.03), 0.006).box(V(-0.21, -0.02, 0.13), V(-0.185, 0.02, 0.15), 0.004).cyl(V(0, -0.112, 0.08), 0.022, 0.02, axis=Y, seg=10))
    p, d = thing('mixer', 'enamel', V(1.1, ym, zt), (0.17, 0.19), 0.355, lambda q: q.box(V(-0.085, -0.18, 0), V(0.085, 0.16, 0.035), 0.017).box(V(-0.05, 0.05, 0.03), V(0.05, 0.15, 0.28), 0.026).blob(V(0, -0.02, 0.29), (0.068, 0.18, 0.064), seg=16, rings=9), T[2], turn=-24)
    d('steel', lambda q: q.lathe([(0.045, 0.034), (0.08, 0.06), (0.11, 0.17), (0.1, 0.17), (0.07, 0.07), (0.0, 0.05)], V(0, -0.08, 0), seg=22).cyl(V(0, -0.08, 0.21), 0.012, 0.07, seg=7).cyl(V(0, -0.195, 0.29), 0.03, 0.02, axis=Y, seg=12))
    # what hangs on the tiles
    # ----- two glazed cupboards on the wall
    for i, (x0, x1) in enumerate(((-2.36, -1.24), (0.45, 1.46))):
        z0, z1 = FZ + 1.3, FZ + 2.0
        xm, w, h, dp = (x0 + x1) / 2, (x1 - x0) / 2, z1 - z0, 0.36
        c = V(xm, BY - 0.007 - dp / 2, z0)
        hy2 = dp / 2

        def cab(q, w=w, h=h, hy2=hy2):
            q.box(V(-w, hy2 - 0.02, 0), V(w, hy2, h))
            for a in (-w, w - 0.03):
                q.box(V(a, -hy2 + 0.02, 0), V(a + 0.03, hy2 - 0.02, h), 0.003)
            for v in (0, h - 0.03):
                q.box(V(-w + 0.03, -hy2 + 0.02, v), V(w - 0.03, hy2 - 0.02, v + 0.03))
            q.box(V(-w + 0.03, -hy2 + 0.04, h / 2 - 0.01), V(w - 0.03, hy2 - 0.02, h / 2 + 0.01))
            # the doors' frames
            for a, b in ((-w, 0), (0, w)):
                for u0, u1, v0, v1 in ((a + 0.004, b - 0.004, 0.004, 0.06), (a + 0.004, b - 0.004, h - 0.06, h - 0.004), (a + 0.004, a + (0.1 if a == 0 else 0.055), 0.06, h - 0.06), (b - (0.1 if b == 0 else 0.055), b - 0.004, 0.06, h - 0.06)):
                    q.box(V(u0, -hy2, v0), V(u1, -hy2 + 0.022, v1), 0.003)
        f = Fine()
        f.px.box(c + V(-w, -hy2, 0), c + V(w, hy2, h), 0)
        f.look(lambda q: place(cab(q) or q, Matrix.Translation(c)))  # noqa: B023
        p = part('wall_cupboard', 'paint', f)
        decal(deco(p, 'glass', Shape().box(c + V(-w + 0.05, -hy2 + 0.008, 0.05), c + V(w - 0.05, -hy2 + 0.013, h - 0.05))))
        wh, bl, gl = Shape(), Shape(), Shape()
        for v in (0.03, h / 2 + 0.01):
            for k in range(9):
                x = -w + 0.12 + (2 * w - 0.24) * k / 8
                if (k + i + (v > 0.1)) % 3 == 0:
                    (bl if k % 2 else wh).lathe([(0.03, 0), (0.05, 0.05), (0.055, 0.11), (0.0, 0.11)], c + V(x, 0.03, v), seg=12)
                else:
                    K.turned(wh if k % 2 else bl, [(0.0, 0.0), (0.105, 0.01), (0.105, 0.018), (0.0, 0.008)], c + V(x, 0.07, v + 0.115), axis=(0, -1, 0.15), seg=16)
        gl.bm.free()
        deco(p, 'white', wh)
        deco(p, 'blue', bl)
        deco(p, 'brass', Shape().blob(c + V(-0.05, -hy2 - 0.015, 0.14), (0.016,) * 3, seg=8, rings=6).blob(c + V(0.05, -hy2 - 0.015, 0.14), (0.016,) * 3, seg=8, rings=6))
        scr(p, c + V(0, -hy2, 0.5), -Y, True)
        # their light, and a rail with spoons
        decal(deco(p, 'lamp', Shape().box(c + V(-w + 0.1, -0.05, -0.012), c + V(w - 0.1, 0.0, 0.0))))
        rl, sp = Shape(), Shape()
        zr = z0 - 0.07
        rl.tube([V(x0 + 0.1, BY - 0.045, zr), V(x1 - 0.1, BY - 0.045, zr)], [0.009] * 2, seg=6)
        for k in range(5):
            x = x0 + 0.2 + (x1 - x0 - 0.4) * k / 4
            sp.tube([V(x, BY - 0.045, zr), V(x, BY - 0.045, zr - 0.15)], [0.008] * 2, seg=5).blob(V(x, BY - 0.045, zr - 0.18), (0.028, 0.01, 0.04), seg=9, rings=6)
        deco(p, 'brass', rl)
        deco(p, 'oak', sp)
        for x in ((xm - 0.3, xm + 0.3) if i == 0 else (xm,)):
            c2 = V(x, BY - 0.007 - 0.19, z1 + 0.007)
            if i == 0 and x < xm:
                q_, d = thing('biscuit_tins', 'red', c2, (0.2, 0.165), 0.3, lambda q: q.cyl(V(0, 0, 0.09), 0.16, 0.18, seg=24, bev=0.01).cyl(V(0.01, 0, 0.24), 0.12, 0.12, seg=22, bev=0.01), p)
                d('cream', lambda q: q.cyl(V(0, 0, 0.09), 0.1615, 0.07, seg=24).cyl(V(0.01, 0, 0.24), 0.1215, 0.03, seg=22))
            elif i == 0:
                q_, d = thing('teapot', 'blue', c2, (0.18, 0.165), 0.27, lambda q: q.lathe([(0.07, 0), (0.12, 0.05), (0.125, 0.11), (0.08, 0.18), (0.05, 0.2), (0.0, 0.21)], seg=20).cyl(V(0, 0, 0.23), 0.03, 0.06, seg=10).tube([V(-0.11, 0, 0.08), V(-0.17, 0, 0.12), V(-0.2, 0, 0.18)], [0.028, 0.02, 0.015], seg=8), p, mc=0.1)
                d('white', lambda q: K.torus(q, V(0.12, 0, 0.11), 0.055, 0.012, axis=Y, seg=16, ring=6, a0=-100, a1=100))
            else:
                q_, d = thing('copper_mould', 'copper', c2, (0.22, 0.165), 0.22, lambda q: q.blob(V(0, 0, 0.02), (0.2, 0.15, 0.2), seg=30, rings=10, shape=lambda v: V(v.x * (0.9 + 0.1 * abs(math.cos(4 * math.atan2(v.y, v.x + 1e-9)))), v.y * (0.9 + 0.1 * abs(math.cos(4 * math.atan2(v.y, v.x + 1e-9)))), max(v.z, 0 - 0.02))), p, mc=0.05)
    # ----- the oven tower
    H = 1.52
    f = Fine().box(V(1.53, y0 + 0.17, ZF), V(2.21, y1, ZF + H), 0, step=0.5)
    tw = part('oven_tower', 'paint', f, bev=0.006)
    anchor(floor_at(1.87, ym), V(1.7, ym + 0.1, FZ), Z)

    def slab_front(name, m, z0, z1):
        return part(name, m, Fine().box(V(1.535, y0, ZF + z0), V(2.205, y0 + 0.163, ZF + z1), 0, step=0.4), bev=0.006)
    lowr = slab_front('oven_drawer', 'paint', 0.0, 0.42)
    ov = slab_front('oven', 'steel', 0.426, 1.06)
    upr = slab_front('coffee_machine', 'black', 1.066, H)

    def dfront(p):
        def d(m, fn, paint=False):
            q = Shape()
            fn(q)
            o = deco(p, m, place(q, Matrix.Translation(V(1.87, y0, ZF))))
            return decal(o) if paint else o
        return d
    d = dfront(lowr)
    fronts(d, ((-0.33, 0.33, 0.02, 0.41, 'x'),), 0.0)
    scr(lowr, V(1.87, y0, ZF + 0.21), -Y, True)
    d = dfront(ov)
    d('black', lambda q: q.box(V(-0.28, -0.012, 0.47), V(0.28, 0.002, 0.88), 0.006))
    d('fire', lambda q: q.box(V(-0.235, -0.016, 0.505), V(0.235, -0.01, 0.845)), True)
    d('iron', lambda q: [q.box(V(-0.235, -0.024, z), V(0.235, -0.014, z + 0.01)) for z in (0.56, 0.72)])
    d('meat', lambda q: q.blob(V(-0.02, -0.02, 0.65), (0.13, 0.03, 0.075), seg=16, rings=9).blob(V(0.12, -0.02, 0.62), (0.055, 0.024, 0.032), seg=9, rings=6).blob(V(0.17, -0.02, 0.61), (0.02, 0.018, 0.018), seg=7, rings=5))
    d('brass', lambda q: q.tube([V(-0.24, 0, 0.92), V(-0.24, -0.05, 0.92), V(0.24, -0.05, 0.92), V(0.24, 0, 0.92)], [0.013] * 4, seg=8).cyl(V(-0.22, -0.012, 1.0), 0.026, 0.03, axis=Y, seg=12).cyl(V(0.22, -0.012, 1.0), 0.026, 0.03, axis=Y, seg=12))
    K.text(B, ov, 'clock', '18:30', facing(V(1.87, y0 - 0.004, ZF + 1.0), -Y), 0.055, 0.004)
    scr(ov, V(1.87 + 0.0, y0 - 0.0, ZF + 0.8), -Y, True)
    decal(deco(ov, 'steel', Shape().cyl(V(1.87, y0 - 0.012, ZF + 0.8), 0.075, 0.02, axis=Y, seg=16)))
    d = dfront(upr)
    d('steel', lambda q: q.box(V(-0.3, -0.012, 1.09), V(0.3, 0.002, 1.13), 0.004).box(V(-0.08, -0.05, 1.24), V(0.08, 0.002, 1.3), 0.006).cyl(V(-0.03, -0.03, 1.225), 0.01, 0.04, seg=7).cyl(V(0.03, -0.03, 1.225), 0.01, 0.04, seg=7))
    d('white', lambda q: q.cyl(V(0, -0.03, 1.165), 0.035, 0.06, seg=12))
    d('clock', lambda q: [q.cyl(V(-0.2 + 0.05 * k, -0.004, 1.44), 0.012, 0.012, axis=Y, seg=8) for k in range(3)], True)
    scr(upr, V(2.06, y0, ZF + 1.33), -Y, True)
    for z in (0.21, 0.74, 1.29):
        anchor(tw, V(2.04 if z < 0.5 else 1.87, y0 + 0.17, ZF + z), -Y, 0 if z < 1 else 0.05)
    c2 = V(1.87, ym + 0.05, ZF + H + 0.007)
    p, d = thing('egg_basket', 'oak_b', c2, (0.24, 0.18), 0.2, lambda q: q.lathe([(0.15, 0), (0.2, 0.05), (0.215, 0.13), (0.2, 0.13), (0.14, 0.05), (0.0, 0.04)], seg=24), tw, at=(0, 0, 0.2))
    d('crust', lambda q: [q.blob(V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.125), (0.05, 0.05, 0.06), seg=10, rings=7) for a in (0.3, 1.4, 2.5, 3.6, 4.7, 5.7)])
    d('cream', lambda q: q.blob(V(0, 0, 0.145), (0.05, 0.05, 0.057), seg=10, rings=7))
    # ----- the fridge, open
    fx0, fx1, FH = 2.24, 2.96, 1.5
    f = Fine()

    def shell_(q):
        t = 0.05
        q.box(V(fx0, y1 - 0.07, ZF), V(fx1, y1, ZF + FH), 0)
        q.box(V(fx0, y0, ZF), V(fx0 + t, y1 - 0.071, ZF + FH), 0).box(V(fx1 - t, y0, ZF), V(fx1, y1 - 0.071, ZF + FH), 0)
        q.box(V(fx0 + t + 0.001, y0, ZF), V(fx1 - t - 0.001, y1 - 0.071, ZF + 0.16), 0).box(V(fx0 + t + 0.001, y0, ZF + FH - 0.15), V(fx1 - t - 0.001, y1 - 0.071, ZF + FH), 0)
    f.px = Shape()
    shell_(f.px)
    f.look(shell_)
    fr = part('fridge', 'enamel', f)
    xm = (fx0 + fx1) / 2
    anchor(floor_at(xm, ym), V(xm, ym - 0.02, FZ), Z)
    scr(fr, V(xm, ym, ZF + FH), Z, True)
    decal(deco(fr, 'cold', Shape().box(V(fx0 + 0.052, y1 - 0.075, ZF + 0.165), V(fx1 - 0.052, y1 - 0.071, ZF + FH - 0.155)).box(V(fx0 + 0.05, y0 + 0.01, ZF + 0.162), V(fx0 + 0.055, y1 - 0.075, ZF + FH - 0.152)).box(V(fx1 - 0.055, y0 + 0.01, ZF + 0.162), V(fx1 - 0.05, y1 - 0.075, ZF + FH - 0.152))))
    deco(fr, 'steel', Shape().box(V(fx0 + 0.06, y0 - 0.012, ZF + 0.05), V(fx1 - 0.06, y0 + 0.002, ZF + 0.1), 0.004))
    # two shelves of food
    ys = (y0 + 0.05 + y1 - 0.08) / 2
    hs = (y1 - 0.08 - y0 - 0.05) / 2
    for i, z in enumerate((0.17, 0.72)):
        h = 0.5 if i else 0.52
        c2 = V(xm, ys, ZF + z)
        f = Fine()
        f.px.box(c2 + V(-0.29, -hs, 0), c2 + V(0.29, hs, h), 0)
        f.look(lambda q: q.box(c2 + V(-0.3 + 0.02, -hs, 0), c2 + V(0.28, hs, 0.02)).box(c2 + V(-0.28, -hs, 0.255), c2 + V(0.28, hs, 0.27)))  # noqa: B023
        p = part('fridge_food', 'steel', f)

        def d(m, fn, c2=c2, p=p):
            q = Shape()
            fn(q)
            return deco(p, m, place(q, Matrix.Translation(c2)))
        if i == 0:
            d('leaf_b', lambda q: q.blob(V(-0.15, -0.08, 0.115), (0.1, 0.1, 0.095), seg=14, rings=9))
            d('orange', lambda q: [q.cyl(V(0.03 + 0.045 * k, -0.08, 0.05), 0.022, 0.24, axis=(0.1, 1, 0.12), r2=0.006, seg=8) for k in range(3)])
            d('red', lambda q: q.box(V(0.18, -0.2, 0.02), V(0.26, 0.0, 0.2), 0.01).cyl(V(-0.17, -0.1, 0.36), 0.045, 0.17, seg=14))
            d('white', lambda q: q.box(V(0.05, -0.2, 0.27), V(0.15, -0.08, 0.45), 0.006).cyl(V(0.21, -0.12, 0.35), 0.045, 0.15, seg=14))
            d('cheese', lambda q: q.prism([V(-0.11, -0.2, 0.272), V(0.03, -0.18, 0.272), V(-0.08, -0.04, 0.272)], Z * 0.09, 0.004))
        else:
            d('white', lambda q: q.cyl(V(-0.12, -0.08, 0.03), 0.13, 0.014, seg=20) and [q.lathe([(0.04, 0), (0.042, 0.15), (0.018, 0.19), (0.02, 0.22), (0, 0.22)], V(a, -0.13, 0.27), seg=12) for a in (-0.2, -0.1)])
            d('meat', lambda q: q.blob(V(-0.12, -0.08, 0.08), (0.095, 0.08, 0.055), seg=14, rings=8))
            d('lime', lambda q: [q.lathe([(0.03, 0), (0.032, 0.13), (0.012, 0.18), (0.012, 0.22), (0, 0.22)], V(a, -0.14, 0.02), seg=10) for a in (0.1, 0.18, 0.25)])
            d('pink', lambda q: q.cyl(V(0.1, -0.08, 0.325), 0.09, 0.1, seg=18, bev=0.01))
            d('red', lambda q: q.blob(V(0.1, -0.08, 0.385), (0.022,) * 3, seg=8, rings=6))
        o = c2 + V(0.0, -hs, 0.26)
        deco(p, 'blue', Shape().box(o + V(-0.1, -0.002, -0.06), o + V(0.1, 0.02, 0.06), 0.008))
        scr(p, o, -Y, True)
        anchor(fr, V(xm + 0.03, y1 - 0.07, ZF + z + 0.26), -Y)
    # its door, swung open
    f = Fine().box(V(fx1 + 0.02, y0 - 0.72, ZF + 0.03), V(fx1 + 0.18, y0 - 0.004, ZF + FH), 0, step=0.4)
    p = part('fridge_door', 'enamel', f, bev=0.03, seg=3)
    q = Shape()
    xi = fx1 + 0.02
    for z in (0.2, 0.62, 1.04):
        q.box(V(xi - 0.09, y0 - 0.66, ZF + z), V(xi + 0.004, y0 - 0.07, ZF + z + 0.02), 0.004).box(V(xi - 0.095, y0 - 0.66, ZF + z), V(xi - 0.085, y0 - 0.07, ZF + z + 0.09), 0.003)
    deco(p, 'white', q)
    q, q2, q3 = Shape(), Shape(), Shape()
    for z, r in ((0.22, 0), (0.64, 1), (1.06, 2)):
        for k in range(6):
            c2 = V(xi - 0.042, y0 - 0.61 + 0.1 * k, ZF + z)
            (q, q2, q3)[(k + r) % 3].lathe([(0.0, 0), (0.034, 0), (0.034, 0.14), (0.014, 0.18), (0.016, 0.21), (0, 0.21)], c2, seg=9)
    deco(p, 'orange', q)
    deco(p, 'bottle', q2)
    deco(p, 'white', q3)
    xo = fx1 + 0.18
    deco(p, 'steel', Shape().tube([V(xo - 0.01, y0 - 0.62, ZF + 0.75), V(xo + 0.05, y0 - 0.62, ZF + 0.75), V(xo + 0.05, y0 - 0.62, ZF + 1.15), V(xo - 0.01, y0 - 0.62, ZF + 1.15)], [0.015] * 4, seg=8))
    pn = {m: Shape() for m in ('white', 'yellow', 'blue', 'pink')}
    for m, a, b, w, h in (('white', -0.42, 1.2, 0.17, 0.13), ('yellow', -0.2, 1.05, 0.08, 0.08), ('blue', -0.33, 0.92, 0.06, 0.06), ('pink', -0.12, 1.28, 0.07, 0.07)):
        pn[m].box(V(xo - 0.002, y0 + a - w / 2, ZF + b - h / 2), V(xo + 0.004, y0 + a + w / 2, ZF + b + h / 2))
    for m, q in pn.items():
        decal(deco(p, m, q))
    scr(p, V(xo, y0 - 0.32, ZF + 0.45), X, True)
    # ----- a clock over the fridge
    o = V(2.6, BY - 0.007, FZ + 2.08)
    f = Fine()
    f.px.cyl(o - Y * 0.08, 0.24, 0.16, axis=Y, seg=20)
    f.look(lambda q: K.turned(q, [(0.0, 0.0), (0.22, 0.0), (0.24, 0.03), (0.24, 0.14), (0.225, 0.16), (0.205, 0.16), (0.2, 0.13), (0.0, 0.13)], o, axis=-Y, seg=32))
    p = part('clock', 'brass', f)
    q = Shape().cyl(o - Y * 0.132, 0.2, 0.008, axis=Y, seg=28)
    decal(deco(p, 'white', q))
    q = Shape()
    for k in range(12):
        a = k * PI / 6
        e = V(math.sin(a), 0, math.cos(a))
        bar(q, o - Y * 0.14 + e * 0.165, o - Y * 0.14 + e * 0.185, 0.012 if k % 3 else 0.02, 0.006)
    for a, r in ((PI * 6.5 / 6, 0.1), (PI, 0.155)):
        e = V(math.sin(a), 0, math.cos(a))
        bar(q, o - Y * 0.148, o - Y * 0.148 + e * r, 0.014, 0.006)
    decal(deco(p, 'black', q))
    deco(p, 'enamel', Shape().cyl(o - Y * 0.145, 0.075, 0.03, axis=Y, seg=18))
    scr(p, o - Y * 0.16, -Y, True)
    anchor(PW['wall_c'], o + Y * 0.007, -Y)


# ===================================================================== along the left wall =====================================================================
def left_wall():
    xw = LX + 0.007
    # ----- the dresser with the porcelain
    dp = 0.5
    ds, d = stand('dresser', 'oak', xw + dp / 2, -1.05, (0.65, dp / 2), 0.68, lambda q: q.box(V(-0.65, -dp / 2 + 0.02, 0.06), V(0.65, dp / 2, 0.64), 0.006).box(V(-0.67, -dp / 2, 0.63), V(0.67, dp / 2, 0.68), 0.01), turn=90, at=(0, -dp / 2 + 0.02, 0.4), n=(0, -1, 0))
    d('oak_b', lambda q: [q.box(V(a, b, 0), V(a + 0.06, b + 0.06, 0.07)) for a in (-0.63, 0.57) for b in (-0.22, 0.18)])
    fronts(d, ((-0.62, -0.2, 0.08, 0.44, 'r'), (0.2, 0.62, 0.08, 0.44, 'l'), (-0.62, -0.2, 0.45, 0.62, 'd'), (0.2, 0.62, 0.45, 0.62, 'd'), (-0.2, 0.2, 0.08, 0.62, 'x')), -dp / 2 + 0.02, 'oak_b')
    hd = 0.32
    c = V(xw + hd / 2, -1.05, ZF + 0.687)
    f = Fine()
    g = at_(c, 90)
    H = 1.05
    f.px.box(V(-0.62, -hd / 2, 0), V(0.62, hd / 2, H), 0, g)

    def hutch(q):
        s = Shape()
        s.box(V(-0.62, hd / 2 - 0.02, 0), V(0.62, hd / 2, H))
        for a in (-0.62, 0.58):
            s.box(V(a, -hd / 2, 0), V(a + 0.04, hd / 2 - 0.02, H), 0.004)
        for v in (0.0, 0.34, 0.66, H - 0.05):
            s.box(V(-0.58, -hd / 2 + 0.01, v), V(0.58, hd / 2 - 0.02, v + 0.03), 0.003)
        s.box(V(-0.1, -hd / 2, 0.03), V(0.1, hd / 2 - 0.02, H - 0.04), 0.004)
        s.box(V(-0.66, -hd / 2 - 0.03, H - 0.05), V(0.66, hd / 2, H), 0.012)
        place(s, g)
        q.bm.from_mesh(as_mesh(s))
    f.look(hutch)
    p = part('dresser_top', 'oak', f)
    pl, bl, re = Shape(), Shape(), Shape()
    for r, v in enumerate((0.03, 0.37, 0.69)):
        for k, a in enumerate((-0.47, -0.22, 0.22, 0.47)):
            if (k + r) % 4 == 1:
                re.lathe([(0.04, 0), (0.075, 0.06), (0.06, 0.15), (0.03, 0.19), (0.04, 0.23), (0.0, 0.23)], V(a, -0.02, v), seg=16)
                continue
            K.turned(pl, [(0.0, 0.0), (0.125, 0.014), (0.125, 0.024), (0.07, 0.012), (0.0, 0.012)], V(a, 0.09, v + 0.13), axis=(0, -1, 0.2), seg=20)
            K.torus(bl, V(a, 0.09, v + 0.13) + V(0, -1, 0.2).normalized() * 0.021, 0.1, 0.007, axis=(0, -1, 0.2), seg=18, ring=3)
            bl.cyl(V(a, 0.09, v + 0.13) + V(0, -1, 0.2).normalized() * 0.012, 0.045, 0.004, axis=(0, -1, 0.2), seg=14)
            if k % 2:
                pl.lathe([(0.02, 0), (0.035, 0.02), (0.045, 0.06), (0.0, 0.06)], V(a + 0.05, -0.09, v), seg=12)
    for m, q in (('white', pl), ('blue', bl), ('enamel', re)):
        deco(p, m, place(q, g))
    scr(p, g @ V(0, -hd / 2, 0.5), X, True)
    scr(p, g @ V(-0.4, 0, H), Z, min_cx=0.1)
    anchor(ds, V(xw + hd / 2 + 0.005, -1.2, ZF + 0.68), Z)
    q, d = thing('jug', 'blue', V(xw + hd / 2 + 0.01, -0.75, ZF + 0.687 + H + 0.007), (0.17, 0.165), 0.34, lambda q: q.lathe([(0.07, 0), (0.12, 0.08), (0.1, 0.2), (0.06, 0.26), (0.08, 0.33), (0.0, 0.33)], seg=20), p, at=(0, 0, 0.335))
    d('white', lambda q: K.torus(q, V(0.11, 0, 0.19), 0.07, 0.013, axis=Y, seg=18, ring=6, a0=-110, a1=90))
    # ----- the coffee corner, with the menu over it
    cf, d = stand('sideboard', 'paint', xw + 0.23, 0.33, (0.55, 0.23), 0.66, lambda q: q.box(V(-0.55, -0.21, 0.05), V(0.55, 0.23, 0.61), 0.006), turn=90, at=(0, -0.21, 0.4), n=(0, -1, 0))
    d('dark', lambda q: q.box(V(-0.53, -0.18, 0), V(0.53, 0.22, 0.06)))
    d('oak', lambda q: q.box(V(-0.57, -0.23, 0.605), V(0.57, 0.23, 0.66), 0.01))
    fronts(d, ((-0.54, -0.12, 0.07, 0.6, 'r'), (0.12, 0.54, 0.07, 0.6, 'l'), (-0.12, 0.12, 0.07, 0.6, 'x')), -0.21)
    zt = ZF + 0.667
    p, d = thing('espresso_machine', 'steel', V(xw + 0.24, 0.06, zt), (0.2, 0.18), 0.4, lambda q: q.box(V(-0.2, -0.17, 0), V(0.2, 0.17, 0.06), 0.012).box(V(-0.2, 0.0, 0.05), V(0.2, 0.17, 0.36), 0.012).box(V(-0.2, -0.16, 0.26), V(0.2, 0.17, 0.4), 0.02), cf, turn=90)
    d('black', lambda q: [q.cyl(V(a, -0.09, 0.24), 0.03, 0.05, seg=12).tube([V(a, -0.1, 0.235), V(a, -0.24, 0.225)], [0.014, 0.018], seg=7) for a in (-0.09, 0.09)] + [q.box(V(-0.18, -0.16, 0.058), V(0.18, -0.01, 0.066))])
    d('white', lambda q: [q.lathe([(0.02, 0), (0.035, 0.03), (0.038, 0.06), (0, 0.055)], V(a, -0.09, 0.068), seg=10) for a in (-0.09, 0.09)] + [q.lathe([(0.025, 0), (0.035, 0.04), (0, 0.04)], V(-0.12 + 0.08 * k, 0.05, 0.4), seg=10) for k in range(4) if k != 1])
    d('enamel', lambda q: q.cyl(V(0.13, -0.165, 0.33), 0.022, 0.02, axis=Y, seg=12).cyl(V(0.06, -0.165, 0.33), 0.012, 0.02, axis=Y, seg=8))
    p, d = thing('coffee_tins', 'yellow', V(xw + 0.22, 0.63, zt), (0.18, 0.165), 0.3, lambda q: q.cyl(V(0.0, 0.02, 0.14), 0.1, 0.28, seg=20, bev=0.012).cyl(V(0, 0.02, 0.29), 0.03, 0.02, seg=10), cf, turn=90, mc=0.05, at=(0, 0.02, 0.3))
    d('brass', lambda q: q.cyl(V(-0.14, -0.08, 0.08), 0.05, 0.16, seg=14, bev=0.008).cyl(V(0.14, -0.08, 0.06), 0.045, 0.12, seg=14, bev=0.008))
    d('cream', lambda q: q.cyl(V(0, 0.02, 0.15), 0.1015, 0.1, seg=20))
    # the blackboard
    o = V(xw, 0.33, FZ + 1.62)
    f = Fine().box(o + V(0, -0.45, -0.33), o + V(0.15, 0.45, 0.33), 0, step=0.4)
    p = part('blackboard', 'oak', f, bev=0.008)
    fr = facing(o + X * 0.151, X)
    decal(deco(p, 'dark', Shape().box(V(-0.4, -0.28, -0.004), V(0.4, 0.28, 0.003), 0, fr)))
    for w, x, y, h, m in (('MENU', 0, 0.19, 0.085, 'yellow'), ('SOEP', -0.22, -0.17, 0.06, 'white'), ('TAART', 0.2, -0.17, 0.06, 'white')):
        K.text(B, p, m, w, fr @ Matrix.Translation((x, y, 0.003)), h, 0.003)
    scr(p, fr @ V(0, 0.0, 0), X, True)
    anchor(PW['wall_e'], V(LX, 0.52, FZ + 1.62), X, 0.1)
    # ----- the pantry in the corner: open shelves with jars
    y0, y1 = 1.12, 2.26
    D, H = 0.44, 1.75
    ym, w = (y0 + y1) / 2, (y1 - y0) / 2
    f = Fine()
    g = at_(V(xw + D / 2, ym, ZF), 90)

    def frame_(q):
        s = Shape()
        s.box(V(-w, D / 2 - 0.05, 0), V(w, D / 2, H), 0)
        for a in (-w, w - 0.05):
            s.box(V(a, -D / 2, 0), V(a + 0.05, D / 2 - 0.0505, H), 0)
        for v, t in ((0.0, 0.16), (0.53, 0.04), (0.98, 0.04), (1.4, 0.04), (H - 0.05, 0.05)):
            s.box(V(-w + 0.0505, -D / 2, v), V(w - 0.0505, D / 2 - 0.0505, v + t), 0)
        place(s, g)
        q.bm.from_mesh(as_mesh(s))
    f.px = Shape()
    frame_(f.px)
    f.look(frame_)
    pn = part('pantry', 'cream', f)
    anchor(floor_at(-2.6, ym), V(xw + D / 2 + 0.02, 2.0, FZ), Z)
    scr(pn, g @ V(0.2, 0, H), Z, True)
    scr(pn, g @ V(-0.35, 0, H), Z, min_cx=0.2)
    for i, (v, h) in enumerate(((0.167, 0.35), (0.577, 0.39), (1.027, 0.36))):
        f = Fine()
        f.px.box(V(-w + 0.06, -D / 2 + 0.02, v), V(w - 0.06, D / 2 - 0.057, v + h), 0, g)
        lk, S = Shape(), {}
        x = -w + 0.13
        k = 0
        xl = 0.25 if i == 1 else -0.25
        while x < w - 0.1:
            if i == 0:
                r = 0.13
                lk.box(V(x - 0.05, -0.16, v), V(x + 0.17, 0.1, v + 0.03), 0.006).box(V(x - 0.05, -0.16, v + 0.03), V(x + 0.17, -0.14, v + 0.2), 0.006).box(V(x - 0.05, 0.08, v + 0.03), V(x + 0.17, 0.1, v + 0.2), 0.006).box(V(x - 0.05, -0.139, v + 0.03), V(x - 0.03, 0.079, v + 0.2)).box(V(x + 0.15, -0.139, v + 0.03), V(x + 0.17, 0.079, v + 0.2))
                m = ('bread', 'red', 'lime', 'orange')[k % 4]
                for _ in range(8):
                    S.setdefault(m, Shape()).blob(V(x + 0.06 + RND.uniform(-0.055, 0.055), -0.03 + RND.uniform(-0.07, 0.07), v + 0.17 + RND.uniform(0, 0.04)), (0.048, 0.044, 0.042), seg=8, rings=6)
                x += 0.25
            else:
                r = 0.058
                hh = 0.19 if i == 1 else 0.16
                S.setdefault(('orange', 'red', 'lime', 'crust', 'plum', 'yellow', 'bread')[(k * 3 + i) % 7], Shape()).cyl(V(x, -0.08, v + 0.012 + hh / 2), r, hh, seg=14, bev=0.012)
                S.setdefault(('cloth', 'brass', 'steel')[k % 3], Shape()).cyl(V(x, -0.08, v + hh + 0.03), r * 0.93, 0.04, seg=14, bev=0.006)
                S.setdefault('cream', Shape()).box(V(x - 0.032, -0.08 - r - 0.004, v + 0.07), V(x + 0.032, -0.08 - r + 0.02, v + 0.13), 0.002)
                if k % 2:
                    S.setdefault('steel', Shape()).cyl(V(x + 0.03, 0.06, v + 0.13), 0.052, 0.25, seg=12)
                lk.box(V(x - 0.07, -D / 2 + 0.03, v), V(x + 0.075, 0.13, v + 0.012))
                x += 0.143
            k += 1
        lk.box(V(xl - 0.1, -D / 2 + 0.02, v + 0.06), V(xl + 0.1, -D / 2 + 0.06, v + 0.28), 0.008)
        f.look(lambda q: q.bm.from_mesh(as_mesh(place(lk, g) or lk)))  # noqa: B023
        p = part('jars' if i else 'crates', 'oak', f)
        for m, q in S.items():
            deco(p, m, place(q, g))
        scr(p, g @ V(xl, -D / 2 + 0.02, v + 0.17), X, True)
        anchor(pn, g @ V(-xl if i else 0.0, D / 2 - 0.05, v + 0.17), X)


# ===================================================================== the family =====================================================================
def bar_stool(q, seat=0.5):
    q.cyl(V(0, 0, seat - 0.03), 0.17, 0.06, seg=24, bev=0.015)


def stool_legs(q, seat=0.5):
    for a in (PI / 4 + k * PI / 2 for k in range(4)):
        e = V(math.cos(a), math.sin(a), 0)
        q.tube([e * 0.1 + Z * (seat - 0.05), e * 0.19], [0.016, 0.014], seg=6)
    K.torus(q, V(0, 0, 0.17), 0.16, 0.01, seg=20, ring=5)


def chair(q):
    q.box(V(-0.19, -0.19, 0.31), V(0.19, 0.19, 0.35), 0.012)
    for a in (-0.17, 0.17):
        q.tube([V(a, 0.17, 0), V(a, 0.18, 0.4), V(a, 0.22, 0.82)], [0.018] * 3, seg=6).tube([V(a, -0.16, 0), V(a, -0.16, 0.32)], [0.018] * 2, seg=6)
    for z in (0.52, 0.64, 0.76):
        q.box(V(-0.17, 0.185 + (z - 0.4) * 0.09, z), V(0.17, 0.205 + (z - 0.4) * 0.09, z + 0.06), 0.004)


def family():
    # ----- the cook
    def cook(p, k):
        K.apron(B, p, 'cloth_b', k, 'cloth')
        deco(p, 'white', Shape().cyl(V(0, 0, 0.715) * k, 0.077 * k, 0.07 * k, seg=18).blob(V(0, 0.004, 0.79) * k, (0.115 * k, 0.11 * k, 0.06 * k), seg=18, rings=9, shape=lambda v: V(v.x * (1 + 0.05 * math.cos(9 * math.atan2(v.y, v.x + 1e-9))), v.y * (1 + 0.05 * math.cos(9 * math.atan2(v.y, v.x + 1e-9))), v.z)))
        q = Shape()
        for s in (-1, 1):
            q.tube([V(0, -0.095, 0.587) * k, V(s * 0.035, -0.1, 0.583) * k, V(s * 0.07, -0.085, 0.605) * k], [0.013 * k, 0.012 * k, 0.003 * k], seg=6)
        deco(p, 'hair', q)
        q = Shape()
        K.torus(q, V(0, 0, 0.535) * k, 0.062 * k, 0.016 * k, seg=16, ring=6)
        q.prism([V(0, -0.07, 0.535) * k, V(-0.035, -0.1, 0.47) * k, V(0.035, -0.1, 0.47) * k], V(0, -0.008, 0))
        deco(p, 'cloth', q)
        q = Shape()
        for z in (0.44, 0.38):
            for s in (-1, 1):
                q.blob(V(s * 0.03, -0.108, z) * k, (0.008 * k,) * 3, seg=6, rings=4)
        deco(p, 'black', q)
        deco(p, 'oak', Shape().tube([V(-0.17, -0.19, 0.55) * k, V(-0.2, -0.3, 0.68) * k], [0.009 * k, 0.008 * k], seg=6).blob(V(-0.205, -0.315, 0.7) * k, (0.022 * k, 0.012 * k, 0.034 * k), seg=9, rings=6))
    who('cook', 'white', 'check', 0.42, 0.16, 4, 1.26, 'hair', 'short', ((-0.17, -0.17, 0.53), (0.17, -0.12, 0.46)), cook)

    # ----- Dad with a pie, hot from the oven
    def dad(p, k):
        K.apron(B, p, 'cream', k, 'cream')
        c = V(0, -0.24, 0.42) * k
        deco(p, 'crust', Shape().blob(c + Z * 0.02, (0.17, 0.17, 0.055), seg=22, rings=7).cyl(c, 0.17, 0.02, seg=22))
        deco(p, 'blue', Shape().lathe([(0.12, -0.06), (0.175, 0.0), (0.185, 0.0), (0.13, -0.07), (0.0, -0.07)], c, seg=24))
        q = Shape()
        for s in (-1, 1):
            q.blob(V(s * 0.15, -0.2, 0.42) * k, (0.05 * k, 0.045 * k, 0.045 * k), seg=10, rings=7)
        deco(p, 'cloth', q)
        deco(p, 'hair', Shape().blob(V(0, -0.055, 0.572) * k, (0.062 * k, 0.045 * k, 0.045 * k), seg=11, rings=7))
        deco(p, 'steam', Shape().blob(c + V(0.02, 0, 0.14), (0.035,) * 3, seg=8, rings=6).blob(c + V(-0.02, 0.0, 0.24), (0.05,) * 3, seg=8, rings=6).blob(c + V(0.02, 0.0, 0.36), (0.06,) * 3, seg=8, rings=6))
    who('dad', 'coat_a', 'denim', -1.95, 0.75, 28, 1.24, 'hair', 'short', ((-0.15, -0.2, 0.42), (0.15, -0.2, 0.42)), dad)

    # ----- a girl on a stool, with her finger in the batter
    x, y = -0.95, -1.86
    p, d = stand('girl', 'cloth', x, y, (0.19, 0.19), 1.06, bar_stool, turn=180, at=(0, 0, 1.055))
    d('oak', stool_legs)
    g = at_(V(x, y, ZF + 0.5), 172, 1.2)
    K.human(B, p, g, 'coat_c', trousers='coat_c', hair='hair_b', style='bun', lean=-12, arms=((-0.14, -0.25, 0.2), (0.12, -0.27, 0.2)), feet='red')
    for x in (0.05, 0.98):
        p, d = stand('bar_stool', 'cloth', x, -1.86, (0.18, 0.18), 0.5, bar_stool, mc=0 if x < 0.5 else 0.05)
        d('oak', stool_legs)
    # ----- Granddad and Grandma at the table
    TX, TY = 2.55, -2.12
    p, d = stand('table', 'oak', TX, TY, (0.4, 0.4), 0.55, lambda q: q.cyl(V(0, 0, 0.525), 0.43, 0.05, seg=36, bev=0.012))
    d('oak_b', lambda q: q.lathe([(0.2, 0), (0.18, 0.04), (0.06, 0.07), (0.05, 0.3), (0.08, 0.5), (0.0, 0.51)], seg=18))
    d('white', lambda q: q.lathe([(0.03, 0), (0.042, 0.06), (0, 0.055)], V(-0.24, 0.06, 0.55), seg=12).cyl(V(-0.24, 0.06, 0.553), 0.06, 0.008, seg=16).lathe([(0.04, 0), (0.05, 0.08), (0.03, 0.16), (0.04, 0.2), (0, 0.2)], V(0.2, -0.17, 0.55), seg=14))
    q, fl = Shape(), {m: Shape() for m in ('red', 'yellow', 'pink')}
    for k in range(9):
        a = k * 2.4
        o = V(TX + 0.2, TY - 0.17, ZF + 0.75)
        e = o + V(0.09 * math.cos(a), 0.09 * math.sin(a), 0.16 + 0.03 * (k % 3))
        q.tube([o, e], [0.005, 0.004], seg=4)
        list(fl.values())[k % 3].blob(e, (0.034, 0.034, 0.038), seg=8, rings=6)
    deco(p, 'leaf', q)
    for m, s in fl.items():
        deco(p, m, s)
    # he reads, she peels potatoes
    x, y = 1.86, -2.2
    p, d = stand('granddad', 'oak_b', x, y, (0.2, 0.2), 0.94, chair, turn=84, at=(0, 0.0, 0.94))
    g = at_(V(x, y, ZF + 0.35), 84, 1.25)
    up = K.human(B, p, g, 'coat_d', trousers='check', hair='grey', arms=((-0.14, -0.22, 0.24), (0.14, -0.22, 0.24)))
    q = Shape()
    for s in (-1, 1):
        q.box(V(min(0, s * 0.19), -0.27, 0.16), V(max(0, s * 0.19), -0.262, 0.42), 0, Matrix.Rotation(s * -0.18, 4, 'Z'))
    deco(p, 'white', place(q, g))
    q = Shape()
    for s in (-1, 1):
        r = Matrix.Rotation(s * -0.18, 4, 'Z')
        for k in range(6):
            q.box(V(min(s * 0.02, s * 0.17), -0.2735, 0.19 + 0.032 * k), V(max(s * 0.02, s * 0.17), -0.269, 0.2 + 0.032 * k), 0, r)
        q.box(V(min(s * 0.02, s * 0.17), -0.2735, 0.385), V(max(s * 0.02, s * 0.17), -0.269, 0.405), 0, r)
    decal(deco(p, 'check', place(q, g)))
    q = Shape()
    for s in (-1, 1):
        K.torus(q, V(s * 0.032, -0.088, 0.405), 0.022, 0.0035, axis=Y, seg=12, ring=4)
    deco(p, 'black', place(q, up))
    x, y = 2.62, -1.42
    p, d = stand('grandma', 'oak_b', x, y, (0.2, 0.2), 0.94, chair, turn=-6, at=(0, 0.0, 0.94))
    g = at_(V(x, y, ZF + 0.35), -6, 1.22)
    up = K.human(B, p, g, 'pink', trousers='plum', hair='grey', style='bun', arms=((-0.08, -0.2, 0.14), (0.08, -0.2, 0.16)), nod=14)
    q, q2 = Shape(), Shape()
    q.lathe([(0.06, 0), (0.12, 0.05), (0.11, 0.05), (0.0, 0.03)], V(0, -0.17, 0.08), seg=18)
    for k in range(5):
        q2.blob(V(0.055 * math.cos(k * 1.25), -0.17 + 0.055 * math.sin(k * 1.25), 0.135), (0.035, 0.03, 0.028), seg=8, rings=6)
    deco(p, 'steel', place(q, g))
    deco(p, 'crust', place(q2, g))
    # ----- the baby drums
    x, y = 0.5, -2.62
    p, d = stand('baby', 'coat_a', x, y, (0.2, 0.2), 0.36, lambda q: K.blend(q, [(V(0, 0.04, 0.11), (0.1, 0.09, 0.11)), (V(0, 0.03, 0.2), (0.08, 0.07, 0.05))], 0.03).tube([V(-0.08, 0.02, 0.2), V(-0.14, -0.08, 0.2)], [0.03, 0.024], seg=7).tube([V(0.08, 0.02, 0.2), V(0.13, -0.06, 0.28)], [0.03, 0.024], seg=7).tube([V(-0.05, 0, 0.05), V(-0.09, -0.15, 0.04)], [0.045, 0.034], seg=8).tube([V(0.05, 0, 0.05), V(0.09, -0.15, 0.04)], [0.045, 0.034], seg=8), turn=18, at=(0, 0.03, 0.385))
    d('skin', lambda q: q.blob(V(0, 0.02, 0.3), (0.09, 0.09, 0.09), seg=14, rings=9).blob(V(-0.145, -0.09, 0.2), (0.026,) * 3, seg=7, rings=5).blob(V(0.135, -0.07, 0.29), (0.026,) * 3, seg=7, rings=5) and [q.blob(V(s * 0.095, -0.18, 0.045), (0.03, 0.03, 0.04), seg=8, rings=6) for s in (-1, 1)])
    d('hair_b', lambda q: q.blob(V(0, 0.035, 0.335), (0.085, 0.08, 0.06), seg=12, rings=7))
    d('black', lambda q: [q.blob(V(s * 0.033, -0.063, 0.31), (0.01, 0.008, 0.013), seg=6, rings=4) for s in (-1, 1)])
    d('oak', lambda q: [q.tube([V(-0.145, -0.09, 0.2), V(-0.12, -0.24, 0.17)], [0.009, 0.009], seg=5).blob(V(-0.118, -0.25, 0.17), (0.024, 0.03, 0.016), seg=8, rings=5), q.tube([V(0.135, -0.07, 0.29), V(0.12, -0.2, 0.37)], [0.009, 0.009], seg=5).blob(V(0.118, -0.215, 0.38), (0.024, 0.03, 0.02), seg=8, rings=5)])
    d('copper', lambda q: q.lathe([(0.0, 0.13), (0.1, 0.13), (0.108, 0.12), (0.108, 0.0), (0.098, 0.0), (0.098, 0.115), (0.0, 0.115)], V(-0.13, -0.3, 0), seg=20))
    d('steel', lambda q: q.lathe([(0.0, 0.09), (0.075, 0.09), (0.085, 0.08), (0.085, 0.0), (0.075, 0.0), (0.075, 0.075), (0.0, 0.075)], V(0.1, -0.32, 0), seg=18))

    # ----- the dog waits for what falls
    def dog(q):
        K.blend(q, [(V(0, 0.09, 0.13), (0.12, 0.14, 0.13)), (V(0, 0.01, 0.25), (0.09, 0.1, 0.13)), (V(0, -0.05, 0.43), (0.09, 0.085, 0.08)), (V(0, -0.14, 0.42), (0.05, 0.07, 0.042))], 0.035)
        for s in (-1, 1):
            q.tube([V(s * 0.055, -0.05, 0.26), V(s * 0.06, -0.1, 0.02)], [0.04, 0.03], seg=8).blob(V(s * 0.06, -0.12, 0.02), (0.035, 0.05, 0.022), seg=8, rings=5)
            q.blob(V(s * 0.095, -0.02, 0.41), (0.024, 0.05, 0.085), seg=8, rings=6)
        q.tube([V(0, 0.2, 0.05), V(0.06, 0.3, 0.1), V(0.08, 0.34, 0.2)], [0.03, 0.025, 0.008], seg=7)
    p, d = stand('dog', 'dog', -1.02, -2.62, (0.17, 0.2), 0.3, dog, turn=150, at=(0, 0.1, 0.27), n=(0, 0.35, 1))
    d('dog_b', lambda q: q.blob(V(0, -0.075, 0.24), (0.055, 0.045, 0.1), seg=9, rings=7).blob(V(0, -0.165, 0.405), (0.04, 0.042, 0.03), seg=9, rings=6))
    d('black', lambda q: [q.blob(V(0, -0.212, 0.43), (0.02, 0.014, 0.015), seg=7, rings=5)] + [q.blob(V(s * 0.037, -0.123, 0.46), (0.011, 0.009, 0.013), seg=6, rings=4) for s in (-1, 1)])
    d('cloth', lambda q: K.torus(q, V(0, -0.02, 0.35), 0.075, 0.013, axis=(0, -0.3, 1), seg=16, ring=5))
    # the cat has found the fridge
    c = V(2.5, 1.02, ZF)
    p = K.cat(B, 'cat', c, 118, 'cat', 'white', 'sit', 1.25)
    g = at_(c, 118, 1.25)
    f = Shape().blob(V(0, -0.125, 0.285), (0.13, 0.02, 0.036), seg=14, rings=7).prism([V(0.11, -0.13, 0.285), V(0.18, -0.13, 0.33), V(0.18, -0.13, 0.24)], Y * 0.012)
    deco(p, 'fish', place(f, g))
    # a robot hoover, and who rides it
    x, y = -2.15, -2.35
    p, d = stand('robot_hoover', 'black', x, y, (0.2, 0.2), 0.15, lambda q: q.cyl(V(0, 0, 0.075), 0.21, 0.11, seg=30, bev=0.02).cyl(V(0.0, 0.06, 0.135), 0.07, 0.03, seg=18), turn=35, at=(0, 0.08, 0.15))
    d('clock', lambda q: q.box(V(-0.05, -0.212, 0.06), V(0.05, -0.2, 0.075)), True)
    d('steel', lambda q: K.torus(q, V(0, 0, 0.13), 0.17, 0.007, seg=26, ring=5))
    d('mouse', lambda q: mouse_on(q, V(0, -0.09, 0.125)))
    mouse_bits(d, (0, -0.09, 0.125), 0.7)
    d('cheese', lambda q: q.prism([V(-0.03, -0.17, 0.2), V(0.03, -0.17, 0.2), V(0, -0.15, 0.25)], V(0, -0.02, 0)))
    # a big plant, and a crate from the greengrocer
    plant(-2.92, -2.5)
    p, d = stand('vegetable_crate', 'oak', 2.98, -0.12, (0.27, 0.21), 0.3, lambda q: [q.box(V(-0.27, -0.2, 0), V(0.27, 0.2, 0.02))] + [q.box(V(-0.27, b, z), V(0.27, b + 0.015, z + 0.08), 0.003) for b in (-0.205, 0.19) for z in (0.02, 0.12)] + [q.box(V(a, -0.19, z), V(a + 0.015, 0.19, z + 0.08), 0.003) for a in (-0.27, 0.255) for z in (0.02, 0.12)], turn=-12, at=(0, 0, 0.3))
    d('leaf_b', lambda q: q.blob(V(0.0, 0.0, 0.2), (0.115, 0.115, 0.1), seg=16, rings=10, shape=lambda v: v * (1 + 0.06 * math.sin(9 * v.x) * math.cos(8 * v.y))))
    d('leaf', lambda q: [q.cyl(V(-0.17 + 0.03 * k, 0.07, 0.3), 0.012, 0.26, axis=(-0.1 + 0.05 * k, 0.2, 1), r2=0.018, seg=6) for k in range(4)])
    d('orange', lambda q: [q.cyl(V(0.16 + 0.03 * (k % 3), -0.05 + 0.05 * (k // 3), 0.23), 0.022, 0.18, axis=(0.2, -1, 0.3), r2=0.006, seg=8) for k in range(6)])
    d('plum', lambda q: q.blob(V(-0.15, -0.09, 0.2), (0.07, 0.05, 0.05), seg=11, rings=7))
    d('red', lambda q: [q.blob(V(-0.02 + 0.07 * k, -0.14, 0.19), (0.042,) * 3, seg=9, rings=6) for k in range(2)])


def mouse_on(q, o):
    s = Shape()
    mouse(s, 0.7, (((-0.06, -0.02, 0.14), (-0.03, -0.11, 0.13)), ((0.06, -0.02, 0.14), (0.03, -0.11, 0.13))))
    place(s, Matrix.Translation(o))
    q.bm.from_mesh(as_mesh(s))


def plant(x, y):
    p, d = stand('monstera', 'cream', x, y, (0.2, 0.2), 0.36, lambda q: q.lathe([(0.12, 0), (0.17, 0.05), (0.2, 0.3), (0.2, 0.36), (0.17, 0.36), (0.165, 0.32), (0.0, 0.32)], seg=26).cyl(V(0.0, 0.0, 0.33), 0.06, 0.06, seg=12))
    d('blue', lambda q: K.hoop(q, [(0.196, 0.16), (0.2, 0.16), (0.206, 0.24), (0.2, 0.24)], seg=26))
    st, a_, b_ = Shape(), Shape(), Shape()
    c = V(x, y, ZF + 0.34)
    for k in range(11):
        a = k * 2.4 + 0.5
        h = 0.45 + 0.07 * k
        r = 0.34 - 0.018 * k
        e = V(math.cos(a), math.sin(a), 0)
        o = c + e * r + Z * h
        st.tube([c + e * 0.08, c + e * r * 0.55 + Z * h * 0.75, o], [0.013, 0.011, 0.008], seg=5)
        ex = V(-e.y, e.x, 0)
        n = (Z * 0.75 + e * 0.65).normalized()
        ey = n.cross(ex)
        s = 0.17 + 0.05 * math.sin(k * 1.7)
        pts = []
        for i in range(41):      # a heart with cuts in it
            t = -PI + 2 * PI * i / 40
            rr = s * (0.75 + 0.3 * math.cos(t)) * (0.62 if i % 5 == 2 and 6 < i < 35 else 1.0)
            pts.append(o - ey * (rr * math.cos(t) - 0.03) * -1 + ex * rr * math.sin(t) * 0.95 - Z * 0.35 * rr * abs(math.sin(t)) * 0.4)
        (a_ if k % 3 else b_).prism(pts, n * 0.006)
    d_ = deco(p, 'leaf', a_)
    decal(d_)
    decal(deco(p, 'leaf_b', b_))
    deco(p, 'leaf', st)


# ===================================================================== build =====================================================================
ground()
PW = walls()
island()
back_wall()
left_wall()
family()
B.join()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.62, edge=0.13, grime=0.08, base=0.95, grain={'oak': ((5, 5, 5), 0.18), 'oak_b': ((5, 5, 5), 0.18), 'stone': ((1.4, 1.4, 6), 0.18), 'slab': ((1.4, 1.4, 6), 0.2), 'brick': ((3, 3, 3), 0.15)})
B.save(ROOT, 'kitchen')
