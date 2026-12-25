"""The cottage for Unscrew's realism mode. It takes the place of the 3D view's cottage (genCottage): Grandmother's cottage at the edge
of the wood, thatched and built of honey-coloured stone, at the moment that everybody knows from the story of Little Red Riding Hood.

Nothing is static: turf, soil and bedrock come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/cottage.blend and exports games/unscrew/real/cottage.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/cottage.py   (docs/UNSCREW-BLENDER.md)

What's inside: a kitchen and a sitting room downstairs, a bedroom under the thatch with the wolf in Grandmother's bed (and Grandmother
in the wardrobe), a cellar full of jam with a family of mice in an old boot, rabbits under the carrots and a mole beside the tree.

No deadlocks, because every screw points up, away from the middle of the house, or down where nothing is below it:
  * thatch, walls and chimney point outwards; nothing in the garden has a screw that points at the house;
  * inside, everything points up, so the house empties from the top down once the thatch is off;
  * what stands on something hides its anchors: house and garden > turf > soil > bedrock, and floor > cellar > bedrock.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, frame, sb, bx, solid, decal, soft, flat  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1697)       # the year of Perrault's story
D2R = math.pi / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'fir': ('#4f8350', 0.95), 'fir_b': ('#6a9c58', 0.95), 'mortar': ('#c9b48c', 0.95), 'stone': ('#dcc08a', 0.92), 'stone_b': ('#c9a76c', 0.92), 'stone_c': ('#ead6a8', 0.9), 'trim': ('#efe2c2', 0.88), 'slab': ('#b7ad9a', 0.92), 'slab_b': ('#a0978a', 0.92),
    'thatch': ('#b3945a', 1.0), 'ridge': ('#c9ab6c', 1.0), 'straw_b': ('#8d6f3e', 1.0), 'spar': ('#7a5a34', 0.95), 'brick': ('#b0604a', 0.9), 'pot': ('#c26a45', 0.85), 'soot': ('#4b4038', 0.95),
    'paint': ('#6f9a86', 0.55), 'paint_b': ('#54796a', 0.55), 'frame': ('#f7f1e2', 0.6), 'glass': ('#46636e', 0.12, 0.2), 'pane': ('#cfe6e4', 0.08, 0.1, 0, 0.32), 'lace': ('#f3eee3', 0.9), 'lead': ('#4a4d52', 0.5, 0.4),
    'oak': ('#a9794a', 0.8), 'oak_b': ('#7d5636', 0.85), 'floor': ('#b98d5a', 0.85), 'tile': ('#c07a55', 0.85), 'tile_b': ('#d9a57a', 0.85), 'picket': ('#f4efe2', 0.7), 'wicker': ('#c49a5c', 0.9), 'iron': ('#3d4047', 0.5, 0.5), 'steel': ('#a9b0b6', 0.35, 0.6), 'brass': ('#dcae4c', 0.32, 0.6), 'copper': ('#c97b4a', 0.35, 0.6),
    'grass': ('#86b257', 0.95), 'grass_b': ('#649544', 0.95), 'soil': ('#8b6647', 0.95), 'soil_b': ('#6e4f37', 0.95), 'soil_c': ('#a5835c', 0.95), 'rock': ('#8f8a80', 0.95), 'rock_b': ('#a8a294', 0.95), 'burrow': ('#5a4130', 1.0), 'straw': ('#dcbb68', 0.95), 'path': ('#d3c19c', 0.95),
    'bark': ('#7a6049', 0.95), 'leaf': ('#6f9c46', 0.9), 'leaf_b': ('#8bb556', 0.9), 'blossom': ('#f6c1d1', 0.85), 'blossom_b': ('#fbe3ea', 0.85), 'rose': ('#e0577a', 0.7), 'rose_b': ('#f7b6c4', 0.7), 'bloom_a': ('#8f6fc4', 0.75), 'bloom_b': ('#f2c84b', 0.7), 'bloom_c': ('#e86f5a', 0.7),
    'carrot': ('#ee8434', 0.7), 'cabbage': ('#9cc777', 0.85), 'pumpkin': ('#ea8a2f', 0.7), 'cap': ('#d8382f', 0.5), 'white': ('#fbf8ef', 0.65), 'black': ('#25252b', 0.55), 'skin': ('#e9b38f', 0.7),
    'hood': ('#d02f33', 0.75), 'dress': ('#6d86b8', 0.85), 'granny': ('#9a7fb0', 0.85), 'hair': ('#a8683a', 0.9), 'grey': ('#e6e3dd', 0.95), 'shirt': ('#c2553d', 0.85), 'denim': ('#4d6285', 0.9),
    'wolf': ('#7f8288', 0.95), 'wolf_b': ('#c9c8c4', 0.95), 'rabbit': ('#b79474', 0.95), 'mole': ('#4c4650', 0.95), 'mouse': ('#b3a9a2', 0.95), 'cat': ('#d98a45', 0.9), 'fur': ('#fbf3e6', 0.95), 'pink': ('#ee9a9a', 0.7),
    'quilt': ('#e9e2d0', 0.9), 'quilt_b': ('#cf5f63', 0.9), 'quilt_c': ('#6e93bd', 0.9), 'linen': ('#f8f3e6', 0.9), 'chair': ('#5f8f8a', 0.9), 'rug': ('#b8504a', 0.95), 'stove': ('#f0e8d2', 0.35), 'china': ('#5a86c0', 0.35), 'bread': ('#d59a4e', 0.85), 'jam_a': ('#c22f3f', 0.2), 'jam_b': ('#f0a02f', 0.2), 'jam_c': ('#5c3a86', 0.2), 'leather': ('#8f5a34', 0.7), 'cheese': ('#f2c452', 0.6),
    'fire': ('#ff8a2a', 0.5, 0, 1.4), 'lit': ('#ffd07a', 0.5, 0, 0.9),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
STONES = ('stone', 'stone_b')


def obj(name):
    return bpy.data.objects[name]


# ===================================================================== the plan =====================================================================
# -y is the front: the gate and the path to the door. The wood begins behind the house.
TX, TY0, TY1 = 3.75, -3.55, 3.15             # the slice of land
XS, YS = 0.66, 0.5                          # where it splits in four
G0, G1, G2, GT = 0.25, 0.6, 1.3, 1.5         # underside of the bedrock, its top, the top of the soil, the top of the grass
CEL = (-1.45, 1.2, -0.3, 1.4)                # the cellar
HX0, HX1, HY0, HY1 = -2.0, 1.75, -0.75, 1.85   # the outside of the walls
YM = (HY0 + HY1) / 2                         # under the ridge
W0, WT, WE = GT + 0.008, 0.16, 3.0           # foot of the walls, their thickness, their top
FZ = 1.66                                    # the ground floor
U0, U1 = 2.78, 2.92                          # the bedroom floor
RT, RZ = 1.2, 3.42                           # the slope of the roof, and the top of the thatch above the walls
RX0, RX1 = HX0 - 0.3, HX1 + 0.3              # the ends of the thatch
DORM = (-1.2, 0.98)                          # the two dormer windows
DX = -0.12                                   # the front door


# ===================================================================== the land =====================================================================
# what stands in the garden: middle and half size, kept clear of tussocks
GARDEN = [(-0.04, -3.35, 3.7, 0.2), (-2.3, -2.5, 0.62, 0.42), (-1.12, -2.5, 0.48, 0.42), (1.85, -2.3, 0.95, 0.5), (2.9, -1.35, 0.35, 0.35), (3.05, -2.75, 0.45, 0.35), (-3.0, -0.12, 0.55, 0.62), (-3.0, -1.45, 0.45, 0.45),
          (-3.1, 2.5, 0.5, 0.45), (3.2, 2.6, 0.5, 0.45), (-1.35, 2.65, 0.8, 0.2), (0.3, 2.65, 0.4, 0.45), (1.55, 2.55, 0.3, 0.3), (2.3, 2.45, 0.4, 0.35), (3.15, 0.35, 0.4, 0.6), (3.2, 1.5, 0.35, 0.45), (-1.7, -1.72, 0.25, 0.2), (-2.85, 1.35, 0.3, 0.3)]


def taken(x, y):
    return any(abs(x - a) < c + 0.05 and abs(y - b) < d + 0.05 for a, b, c, d in GARDEN)


def bumpy(x, y):
    e = min(TX - abs(x), y - TY0, TY1 - y)
    return GT - 0.006 + 0.012 * math.sin(x * 3.1 + 1) * math.sin(y * 2.7) - 0.05 * max(0, 1 - e / 0.12) ** 2


QUADS = {}                                   # (i, j) -> the pieces of ground: i 0 left and 1 right, j 0 front and 1 back


def ell(i, j, gap=0.006):
    """The plan of a quarter of the land, without the cellar. Edge 0 is its outer front or back, edge 1 its outer side."""
    sx, sy = (-1, 1)[i], (-1, 1)[j]
    ox, oy = sx * TX, TY1 if j else TY0
    cx, cy = CEL[i], CEL[2 + j]
    ix, iy = XS + sx * gap, YS + sy * gap
    return [(ix, oy), (ox, oy), (ox, iy), (cx, iy), (cx, cy), (ix, cy)], sx, sy, ox, oy


def cut_face(host, sx, sy, ox, oy, z0, z1, bands, stones, skip=None):
    """Layers and stones in the two outer faces of a piece of ground."""
    ya, yb = (YS, TY1) if sy > 0 else (TY0, YS)
    xa, xb = (XS, TX) if sx > 0 else (-TX, XS)
    faces = [(V(xa, oy, 0), X, xb - xa, Y * sy), (V(ox, ya, 0), Y, yb - ya, X * sx)]
    for m, a, b in bands:
        st = Shape()
        for k, (o, ex, ln, n) in enumerate(faces):
            if skip and skip[0] == k and skip[1](a, b):
                continue
            K.strata(st, o, ex, ln, n, a, b, 0.022)
        decal(deco(host, m, st))
    rk = Shape()
    for _ in range(stones):
        k = RND.randrange(2)
        o, ex, ln, n = faces[k]
        z = RND.uniform(z0 + 0.09, z1 - 0.1)
        if skip and skip[0] == k and skip[1](z, z):
            continue
        r, h = RND.uniform(0.045, 0.1), RND.uniform(0.03, 0.055)
        p = o + ex * RND.uniform(0.2, ln - 0.2) + Z * z - n * 0.01
        rk.blob(p, (r if ex.x else 0.03, r if ex.y else 0.03, h), seg=7, rings=4)
    if stones:
        deco(host, 'rock_b', rk)


def land():
    for i in (0, 1):
        for j in (0, 1):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            ox, oy = sx * TX, TY1 if j else TY0
            xi, yi = XS + sx * 0.006, YS + sy * 0.006
            x0, x1, y0, y1 = min(xi, ox), max(xi, ox), min(yi, oy), max(yi, oy)
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            r = part('bedrock', 'rock', bx(x0, x1, y0, y1, G0, G1, 0.9), bev=0.03)
            cut_face(r, sx, sy, ox, oy, G0, G1, (('rock_b', 0.36, 0.41),), 0)
            for a, b, mc in ((xm + sx * 0.8, ym + sy * 0.55, 0), (xm - sx * 0.6, ym - sy * 0.5, 0), (xm + sx * 0.8, ym - sy * 0.6, 0.5)):
                scr(r, V(a, b, G0), -Z, not mc, mc)
            scr(r, V(xm + sx * 1.0, oy, 0.43), Y * sy)
            anchor(r, V(sx * 2.9, 2.3 if j else -2.0, G1), Z)
            soil(i, j)


def soil(i, j):
    out, sx, sy, ox, oy = ell(i, j)
    f = Fine()
    fr = None
    lo, hi = G1 + 0.006, G2
    if (i, j) == (0, 0):         # rabbits under the vegetables
        fr = K.hollow(f, out, 0, lo, hi, XS + 1.3, XS + 2.7, 0.67, 1.19, 0.5)
    elif (i, j) == (1, 0):       # a mole on the right
        fr = K.hollow(f, out, 1, lo, hi, 1.35, 2.35, 0.74, 1.16, 0.46)
    else:
        K.slab(f, out, lo, hi)
    s = part('soil', 'soil', f)
    QUADS['soil', i, j] = s
    k = 0 if i == 0 else 1
    cut_face(s, sx, sy, ox, oy, lo, hi, (('soil_c', 0.69, 0.74), ('soil_b', 1.08, 1.3)), 9, (k, lambda a, b: True) if fr else None)
    if fr:
        # the layers go on either side of the burrow's mouth
        st, dk = Shape(), Shape()
        L = (TX + XS if i == 0 else YS - TY0)
        a0, a1 = (1.05, 2.45) if i == 0 else (1.35, 2.35)
        o, ex, n = (V(-TX, TY0, 0), X, -Y) if i == 0 else (V(TX, TY0, 0), Y, X)
        for u0, u1 in ((0, a0 - 0.12), (a1 + 0.12, L)):
            K.strata(st, o + ex * u0, ex, u1 - u0, n, 0.69, 0.74, 0.02)
            K.strata(dk, o + ex * u0, ex, u1 - u0, n, 1.08, 1.3, 0.02)
        decal(deco(s, 'soil_c', st))
        decal(deco(s, 'soil_b', dk))
        (rabbits if i == 0 else mole)(s, fr)
    # screws: on the cut faces, and under the turf
    if fr is None:
        scr(s, V(sx * 1.2, oy, 0.95), Y * sy, True)
        scr(s, V(sx * 2.9, oy, 0.95), Y * sy)
    if not (i == 1 and j == 0):
        scr(s, V(ox, -1.6 if j == 0 else 1.7, 0.95), X * sx, True)
    else:
        scr(s, V(1.4, oy, 0.95), -Y, True)
        scr(s, V(2.9, oy, 0.95), -Y)
    anchor(s, V(sx * 2.7, 2.3 if j else -1.5, G2), Z)
    turf(i, j, s)


def turf(i, j, below):
    out, sx, sy, ox, oy = ell(i, j)
    z0 = G2 + 0.008
    f = Fine()
    f.px.prism([V(x, y, z0) for x, y in out], Z * (GT - z0))

    def look(q):
        # a bumpy lawn: a grid over the quarter without the cellar, and walls round it
        st = 0.3
        xs = sorted({round(v, 5) for v in [p[0] for p in out]})
        ys = sorted({round(v, 5) for v in [p[1] for p in out]})

        def fill(vs):
            r = []
            for a, b in zip(vs, vs[1:]):
                n = max(1, round((b - a) / st))
                r += [a + (b - a) * k / n for k in range(n)]
            return r + [vs[-1]]
        gx, gy = fill(xs), fill(ys)
        cx, cy = out[4]
        inside = lambda a, b: not ((a - cx) * sx < 0 and (b - cy) * sy < 0)  # noqa: E731
        vs = {}

        def at(a, b):
            if (a, b) not in vs:
                vs[a, b] = q.bm.verts.new(V(gx[a], gy[b], bumpy(gx[a], gy[b])))
            return vs[a, b]
        low = {}

        def down(v):
            if v not in low:
                low[v] = q.bm.verts.new(V(v.co.x, v.co.y, z0))
            return low[v]
        cells = {(a, b) for a in range(len(gx) - 1) for b in range(len(gy) - 1) if inside((gx[a] + gx[a + 1]) / 2, (gy[b] + gy[b + 1]) / 2)}
        for a, b in cells:
            c = (at(a, b), at(a + 1, b), at(a + 1, b + 1), at(a, b + 1))
            q.bm.faces.new(c).smooth = True
            for k, (da, db) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                if (a + da, b + db) not in cells:
                    u, w = c[k], c[(k + 1) % 4]
                    q.bm.faces.new((down(u), down(w), w, u))
    f.look(look)
    t = part('turf', 'grass', f)
    QUADS['turf', i, j] = t
    scr(t, V(ox, {(0, 0): -2.6, (0, 1): 2.4, (1, 0): -0.6, (1, 1): 1.2}[i, j], 1.4), X * sx, True)
    scr(t, V(sx * 2.0 + (0.4 if j else 0), oy, 1.4), Y * sy, True)
    # tussocks and daisies, clear of the house and the paths
    x0, x1, y0, y1 = min(XS, ox), max(XS, ox), min(YS, oy), max(YS, oy)
    clear = lambda x, y: not taken(x, y) and not (HX0 - 0.3 < x < HX1 + 0.6 and HY0 - 0.4 < y < HY1 + 0.25) and not (abs(x - path_x(y)) < 0.5 and y < HY0)  # noqa: E731
    spots = []
    mid = [(RND.uniform(x0 + 0.3, x1 - 0.3), RND.uniform(y0 + 0.3, y1 - 0.3)) for _ in range(6)]
    for _ in range(60):
        a, b = RND.choice(mid)
        x, y = min(x1 - 0.12, max(x0 + 0.12, RND.gauss(a, 0.35))), min(y1 - 0.12, max(y0 + 0.12, RND.gauss(b, 0.35)))
        if clear(x, y):
            spots.append(V(x, y, GT))
    decal(deco(t, 'grass_b', K.tufts(Shape(), spots[:34], RND)))
    dz, ds = Shape(), Shape()
    for p in spots[34:]:
        p = p + V(RND.uniform(-0.1, 0.1), RND.uniform(-0.1, 0.1), 0.02)
        dz.cyl(p, 0.028, 0.014, seg=7)
        ds.cyl(p + Z * 0.008, 0.011, 0.012, seg=5)
    if spots[34:]:
        deco(t, 'white', dz)
        deco(t, 'bloom_b', ds)


def path_x(y):
    return DX + 0.13 * math.sin((y - HY0) * 1.5)


def path():
    """Flagstones, a little sunk in the grass, from the gate to the doorstep."""
    fl = Shape()
    y, w = TY0 + 0.2, 0.8
    while y < HY0 - 0.78:
        h = RND.uniform(0.19, 0.27)
        xs = [0, RND.uniform(0.3, 0.7), 1] if RND.random() < 0.75 else [0, 0.36, 0.68, 1]
        for a, b in zip(xs, xs[1:]):
            c = [(a * w - w / 2, y), (b * w - w / 2, y), (b * w - w / 2, y + h), (a * w - w / 2, y + h)]
            c = [(path_x(q) + p + RND.uniform(-0.012, 0.012) + (0.014 if k in (0, 3) else -0.014), q + (0.014 if k < 2 else -0.014) + RND.uniform(-0.01, 0.01)) for k, (p, q) in enumerate(c)]
            fl.prism([V(p, q, GT - 0.02) for p, q in c], Z * RND.uniform(0.03, 0.042), 0.006)
        y += h
    deco(QUADS['turf', 0, 0], 'path', fl)


# ----- under the garden -----
def critter(q, c, d, s=1.0, ears=None):
    """A small animal lying curled up at c, its head towards d."""
    n = V(-d.y, d.x, 0)
    K.blend(q, [(c + Z * 0.075 * s, (0.13 * s, 0.1 * s, 0.085 * s)), (c - d * 0.08 * s + Z * 0.08 * s, (0.1 * s, 0.095 * s, 0.09 * s)), (c + d * 0.13 * s + Z * 0.1 * s, (0.07 * s, 0.065 * s, 0.062 * s))], 0.03)
    if ears:
        for k in (-1, 1):
            a = c + d * 0.1 * s + n * k * 0.03 * s + Z * 0.145 * s
            q.tube([a, a - d * 0.05 * s + Z * ears * 0.6, a - d * 0.1 * s + n * k * 0.02 + Z * ears * (1 if k > 0 else 0.75)], [0.018 * s, 0.026 * s, 0.006], seg=8)


def rabbits(host, fr):
    # fr: the back wall of the burrow, x to the right, y up, z out
    P = lambda x, y, z: fr @ V(x, y, z)  # noqa: E731
    f = Fine()
    f.px.box(V(-0.5, -0.205, 0.006), V(0.5, 0.12, 0.42), 0, fr)

    def nest(q):
        q.blob(P(0, -0.19, 0.22), (0.52, 0.2, 0.07), seg=24, rings=8, shape=lambda v: V(v.x, v.y, v.z * (1 + 0.35 * noise.noise(v * 4))))
        for _ in range(110):
            a = RND.uniform(0, 6.28)
            o = P(math.cos(a) * RND.uniform(0.3, 0.5), -0.145 + RND.uniform(-0.03, 0.03), 0.22 + math.sin(a) * RND.uniform(0.11, 0.19))
            b = a + math.pi / 2 + RND.uniform(-0.5, 0.5)
            bar(q, o, o + V(math.cos(b), -math.sin(b) * 0.4, RND.uniform(-0.15, 0.2)) * RND.uniform(0.08, 0.16), 0.008)
    f.look(nest)
    r = part('rabbits', 'straw', f)
    a, b, c = Shape(), Shape(), Shape()
    critter(a, P(-0.2, -0.13, 0.22), V(-0.8, -0.6, 0), 1.0, 0.1)
    critter(a, P(0.2, -0.13, 0.2), V(0.55, -0.83, 0), 0.92, 0.1)
    critter(a, P(0.0, 0.0, 0.3), V(-0.2, -1, 0), 0.6, 0.07)
    deco(r, 'rabbit', a)
    for x, z, k, d in ((-0.2, 0.22, 1.0, V(-0.8, -0.6, 0)), (0.2, 0.2, 0.92, V(0.55, -0.83, 0)), (0.0, 0.3, 0.6, V(-0.2, -1, 0))):
        p = P(x, 0.0 if k == 0.6 else -0.13, z)
        n = V(-d.y, d.x, 0)
        b.blob(p - d * 0.18 * k + Z * 0.08 * k, (0.04 * k,) * 3, seg=8, rings=6)
        for s in (-1, 1):
            c.blob(p + d * 0.18 * k + n * s * 0.032 * k + Z * 0.115 * k, (0.009, 0.009, 0.011), seg=6, rings=4)
        c.blob(p + d * 0.2 * k + Z * 0.09 * k, (0.009, 0.009, 0.007), seg=6, rings=4)
    deco(r, 'fur', b)
    deco(r, 'black', c)
    # a slice of a log in front of the nest, for the smallest one to lean on
    n = fr.to_3x3() @ Z
    lg = Shape().cyl(P(0.0, -0.1, 0.36), 0.105, 0.12, axis=n, seg=16, bev=0.008)
    deco(r, 'bark', lg)
    deco(r, 'oak', Shape().cyl(P(0.0, -0.1, 0.4), 0.088, 0.05, axis=n, seg=16))
    scr(r, P(0.0, -0.09, 0.425), n, True)
    anchor(host, P(0.0, -0.04, 0), fr.to_3x3() @ Z)
    # carrots of the vegetable bed above, hanging through the roof
    ca = Shape()
    for x, z in ((-0.52, 0.42), (-0.32, 0.36), (0.36, 0.38), (0.55, 0.42)):
        o = P(x, 0.235, z)
        ca.tube([o + Z * 0.01, o - Z * 0.06, o - Z * 0.15 + X * 0.01], [0.034, 0.026, 0.004], seg=8)
    deco(host, 'carrot', ca)


def mole(host, fr):
    P = lambda x, y, z: fr @ V(x, y, z)  # noqa: E731
    f = Fine()
    f.px.box(V(-0.33, -0.2, 0.006), V(0.33, 0.13, 0.33), 0, fr)
    n = fr.to_3x3() @ Z
    t = fr.to_3x3() @ X
    f.look(lambda q: K.blend(q, [(P(-0.1, -0.06, 0.16), (0.12, 0.12, 0.13)), (P(-0.1, 0.03, 0.21), (0.09, 0.09, 0.08)), (P(-0.1, 0.015, 0.29), (0.06, 0.04, 0.035))], 0.035))
    m = part('mole', 'mole', f)
    pk = Shape().blob(P(-0.1, 0.015, 0.345), (0.022, 0.022, 0.02), seg=8, rings=6)
    for s in (-1, 1):
        pk.blob(P(-0.1 + s * 0.12, -0.1, 0.24), (0.045, 0.04, 0.03), seg=8, rings=6)
        pk.blob(P(-0.1 + s * 0.07, -0.175, 0.25), (0.05, 0.035, 0.025), seg=8, rings=6)
    deco(m, 'pink', pk)
    gl = Shape()
    for s in (-1, 1):
        K.torus(gl, P(-0.1 + s * 0.038, 0.055, 0.285), 0.03, 0.006, axis=n, seg=14, ring=5)
    deco(m, 'brass', gl)
    # his bedside table: a flowerpot upside down, with a candle and a book
    po = Shape().cyl(P(0.2, -0.1, 0.22), 0.115, 0.2, r2=0.09, seg=14)
    deco(m, 'pot', po)
    deco(m, 'rug', Shape().box(V(0.13, 0.0, 0.13), V(0.25, 0.026, 0.23), 0.004, fr))
    deco(m, 'white', Shape().cyl(P(0.15, 0.04, 0.27), 0.014, 0.08, seg=8).box(V(0.137, 0.006, 0.128), V(0.252, 0.02, 0.232), 0, fr))
    deco(m, 'lit', Shape().blob(P(0.15, 0.1, 0.27), (0.012, 0.012, 0.024), seg=8, rings=6))
    scr(m, P(0.2, -0.045, 0.33), n, True)
    anchor(host, P(0.0, -0.03, 0), n)
    # roots of the tree, in the soil round the burrow
    rt = Shape()
    for a, b, c in ((-0.75, 0.32, -0.02), (-0.9, 0.3, -0.3), (0.75, 0.32, 0.05), (0.95, 0.3, -0.25)):
        o = P(a, b, 0.455)
        rt.tube([o, o + t * (a * 0.12) - Z * 0.16, o + t * (a * 0.1 + 0.05) - Z * 0.33 + Z * c * 0.2], [0.03, 0.022, 0.006], seg=6)
    deco(host, 'bark', rt)


# ===================================================================== the roof's shape =====================================================================
HALF = (HY1 - HY0) / 2
RIDGE = RZ + RT * HALF
EAVE = 0.34                                  # how far the thatch reaches over the front and back walls


def smax(a, b, k):
    h = max(k - abs(a - b), 0) / k
    return max(a, b) + h * h * k / 4


def x_end(y):
    """The right end of the thatch, which goes round the chimney."""
    return RX1 - (RX1 - HX1 + 0.01) * (1 - soft((abs(y - YM) - 0.33) / 0.14))


def top(x, y):
    """The height of the thatch: two slopes, and an eyebrow over each window of the bedroom."""
    d = math.sqrt((y - YM) ** 2 + 0.0064) - 0.08
    z = RIDGE - RT * d
    if y < YM:
        for xd in DORM:
            t = abs(x - xd) / 0.9
            if t < 1:
                z = smax(z, 2.72 + 1.23 * soft(1.35 * (1 - t)) + 0.2 * (y - HY0), 0.16)
    e = min(x - RX0, x_end(y) - x if abs(y - YM) > 0.5 else 1)
    return z - 0.1 * (1 - soft(max(0, e) / 0.24)) ** 1.5


def roof(x, y, d=0.0):
    """A point d out from the thatch, and its normal."""
    e = 0.012
    n = V(top(x - e, y) - top(x + e, y), top(x, y - e) - top(x, y + e), 2 * e).normalized()
    return V(x, y, top(x, y)) + n * d, n


THICK = 0.3                                  # of the thatch, straight down


def under(x, y):
    return top(x, y) - THICK


def thatch():
    ca = math.cos(math.atan(RT))
    ln = (HALF + EAVE) / ca
    G = 0.004
    panels = [('thatch_front', -1, RX0, DX - G), ('thatch_front', -1, DX + G, None), ('thatch_back', 1, RX0, -0.95 - G), ('thatch_back', 1, -0.95 + G, 0.62 - G), ('thatch_back', 1, 0.62 + G, None)]
    for i, (nm, s, xa, xb) in enumerate(panels):
        ye = YM + s * (HALF + EAVE)

        def at(p, y):  # noqa: B023
            return xa + p * ((x_end(y) if xb is None else xb) - xa)  # noqa: B023
        f = Fine()
        K.shell(f, lambda p, q: V(at(p, q), q, top(at(p, q), q) - 0.012), lambda p, q: V(at(p, q), q, under(at(p, q), q)), (0, 1), (ye, YM + s * G), (18, 10), (16, 9))
        w = ((RX1 if xb is None else xb) - xa) / 2

        def surf(u, v):
            y = ye - s * v * ca  # noqa: B023
            if s < 0:
                y = min(y, YM - G)
            else:
                y = max(y, YM + G)
            return roof(at((u + w) / (2 * w), y), y)  # noqa: B023
        K.thatch(f, surf, lambda v: w - 0.001, 0, ln - 0.01, 0.07 if s < 0 else 0.085, 0.33, lift=0.0, ledge=0.045, rough=0.014, seed=i * 4.3)  # noqa: B023
        p = part(nm, 'thatch', f)
        for m, n in (('ridge', 420), ('straw_b', 420)):
            st = Shape()
            for _ in range(round(n * w)):
                u, v = RND.uniform(-w + 0.03, w - 0.03), RND.uniform(0.02, ln - 0.3)
                k, q = RND.uniform(0.1, 0.24), RND.uniform(-0.02, 0.02)
                k = min(k, 0.33 - (v % 0.33) + 0.03)
                a, na = surf(u, v)
                b, nb = surf(max(-w, min(w, u + q)), v + k)
                e = na.cross(b - a).normalized() * RND.uniform(0.005, 0.01)
                h0, h1 = (0.045 * max(0, 1 - ((c % 0.33) / 0.33) * 1.05) + 0.016 for c in (v, v + k - 0.02))
                st.bm.faces.new([st.bm.verts.new(c) for c in (a + na * h0 - e, a + na * h0 + e, b + nb * h1)])
            decal(deco(p, m, st))
        # hazel spars pin the reed down along the eaves
        sp = Shape()
        n = max(4, round(2 * w / 0.3))
        for k in range(n):
            for a, b in ((0, 1), (1, 0)):
                q = [surf(-w + 0.06 + (2 * w - 0.12) * (k + c) / n, 0.16 + 0.13 * e)[0] for c, e in ((a, 0), (0.5, 0.5), (b, 1))]
                nn = surf(-w + 2 * w * (k + 0.5) / n, 0.22)[1]
                sp.tube([v + nn * 0.05 for v in q], [0.008] * 3, seg=4)
        deco(p, 'spar', sp)
        if s < 0:
            pts = [(-1.88, 0.05), (-0.45, 0.02), (-1.2, -0.62), (-1.2, 0.12)] if i == 0 else [(0.2, 0.02), (1.72, 0.08), (0.98, -0.62), (0.98, 0.12)]
        else:
            xm = (xa + (xb or RX1)) / 2
            pts = [(xm - 0.36, 1.75), (xm + 0.36, 1.45), (xm - 0.3, 1.1)]
        for k, (x, y) in enumerate(pts):
            q, m = roof(x, y, 0.03)
            scr(p, q, m, k == 0, (0, 0, 0.15, 0.4)[k])
    # the ridge: thicker straw with a scalloped edge
    xm = -0.1
    for i, (xa, xb) in enumerate(((RX0 - 0.03, xm - G), (xm + G, HX1 - 0.02))):
        f = Fine()

        def rim(p, t, d):
            x = xa + (xb - xa) * p  # noqa: B023
            w = 0.27 + 0.13 * abs(math.sin(math.pi * (x - RX0) / 0.36))
            c = max(RX0 + 0.001, x)
            q, m = roof(c, YM + t * w, d)
            return q + X * (x - c)
        K.shell(f, lambda t, p: rim(p, t, 0.16), lambda t, p: rim(p, t, -0.02), (-1, 1), (0, 1), (8, 27), (6, 16))
        r = part('ridge', 'ridge', f, bev=0.02)
        hz = Shape()
        n = 7
        for k in range(n):
            a, b = xa + (xb - xa) * (k + 0.08) / n, xa + (xb - xa) * (k + 0.92) / n
            for s in (-1, 1):
                for u0, u1 in ((a, b), (b, a)):
                    hz.tube([roof(max(RX0, u0), YM + s * 0.24, 0.165)[0], roof((u0 + u1) / 2, YM + s * 0.17, 0.17)[0], roof(max(RX0, u1), YM + s * 0.1, 0.165)[0]], [0.008] * 3, seg=4)
                hz.tube([roof(max(RX0, a), YM + s * 0.245, 0.165)[0], roof(b, YM + s * 0.245, 0.165)[0]], [0.008] * 2, seg=4)
        deco(r, 'spar', hz)
        for k, mc in ((0.06, 0),) if i else ((0.35, 0),):
            x = xa + (xb - xa) * k
            scr(r, roof(x, YM, 0.16)[0], Z, not mc, mc)
    for nm, x, s in (('thatch_front', -0.65, -1), ('thatch_front2', 1.3, -1), ('thatch_back', -1.12, 1), ('thatch_back2', 0.36, 1), ('thatch_back3', 0.98, 1)):
        q, m = roof(x, YM + s * 0.17, -0.01)
        anchor(obj(nm), q, m)
    # a straw pheasant, the thatcher's signature
    c = V(-2.02, YM, RIDGE + 0.165)
    f = solid(c + V(-0.28, -0.16, 0), c + V(0.24, 0.16, 0.27), lambda q: K.blend(q, [(c + V(0.0, 0, 0.17), (0.17, 0.095, 0.105)), (c + V(-0.13, 0, 0.27), (0.055, 0.05, 0.09)), (c + V(-0.16, 0, 0.36), (0.055, 0.045, 0.045))], 0.035),
              lambda q: q.tube([c + V(0.12, 0, 0.19), c + V(0.3, 0, 0.23), c + V(0.52, 0, 0.36)], [0.05, 0.034, 0.008], seg=8).cyl(c + V(-0.22, 0, 0.35), 0.016, 0.06, axis=V(-1, 0, -0.3), r2=0.002, seg=6).cyl(c + V(0, 0, 0.05), 0.022, 0.12, seg=6))
    p = part('straw_pheasant', 'ridge', f)
    bd = Shape()
    for x, r in ((-0.075, 0.075), (0.02, 0.1), (0.11, 0.075)):
        K.torus(bd, c + V(x, 0, 0.18), r, 0.008, axis=V(1, 0, 0.12), seg=16, ring=5)
    deco(p, 'spar', bd)
    scr(p, c + V(0.0, 0, 0.27), Z, True)
    anchor(obj('ridge'), c + V(-0.03, 0, -0.006), Z)


def rafters():
    for x in (-1.71, -0.12, 1.47):
        f = Fine()
        g = 0.01
        for s in (-1, 1):
            zt = lambda y: RIDGE + 0.08 * RT - RT * abs(y - YM) - THICK - g  # noqa: E731
            y0, y1 = YM - s * 0.04, YM + s * 1.02
            f.prism([V(x - 0.06, y0, zt(y0) - 0.17), V(x - 0.06, y1, zt(y1) - 0.17), V(x - 0.06, y1, zt(y1)), V(x - 0.06, YM, zt(YM)), V(x - 0.06, y0, zt(YM) - 0.05)], X * 0.12)
        bx(x - 0.055, x + 0.055, YM - 0.42, YM + 0.42, 3.98, 4.09, sh=f)
        r = part('rafter', 'oak_b', f, bev=0.01)
        for y in (YM + 0.8, YM + 0.42):
            q, m = roof(x, y)
            p = V(x, y, top(x, y) - THICK - g)
            anchor(r, p, m, 0 if y > YM + 0.5 else 0.3)


# ===================================================================== the walls =====================================================================
def stones(host, surf, half, z0, z1, skip=None, w=0.27, h=0.115, mid=0.0):
    sh = [Shape() for _ in STONES]
    K.slates(sh, (lambda u, z: surf(u + mid, z)) if mid else surf, half if callable(half) else (lambda z: half), z0, z1, w, h, 0.016, 0.014, (0.55, 0.27, 0.18), RND, skip=skip)
    for m, q in zip(STONES, sh):
        if q.bm.faces:
            deco(host, m, q)


def hole(*rects):
    """For stones(): leaves out the stones behind these rectangles (u0, u1, z0, z1)."""
    return lambda a, b, c, d: any(b > r[0] and a < r[1] and d > r[2] and c < r[3] for r in rects)


def quoins(host, corner, dx, dy, z0, z1):
    """Big corner stones: dx and dy point along the two walls, away from the corner."""
    q = Shape()
    n = round((z1 - z0) / 0.2)
    h = (z1 - z0) / n
    for k in range(n):
        a, b = (0.27, 0.165) if k % 2 else (0.17, 0.165)
        o = corner - dx * 0.022 - dy * 0.022
        lo, hi = o, o + dx * a + dy * b
        q.box(V(min(lo.x, hi.x), min(lo.y, hi.y), z0 + k * h + 0.007), V(max(lo.x, hi.x), max(lo.y, hi.y), z0 + (k + 1) * h - 0.007), 0.008)
    deco(host, 'trim', q)


def window(host, o, ex, w, h, name='window', box=None, curtains=True, min_cx=0.0, lintel=True, sc=0.0):
    """A casement with leaded panes and lace curtains on a wall: o is its middle on the wall, ex to the right as you look at it.
    box: the materials of the flowers in a box under it."""
    n = ex.cross(Z)
    fr = frame(o, ex, Z, n)
    f = Fine().box(V(-w / 2, -h / 2, 0.002), V(w / 2, h / 2, 0.148), 0, fr, step=0.3)
    p = part(name, 'paint', f, min_cx, bev=0.012)
    gl, lc, ld, br, sl = Shape(), Shape(), Shape(), Shape(), Shape()
    for s in (-1, 1):
        a, b = sorted((s * 0.022, s * (w / 2 - 0.045)))
        y0, y1 = -h / 2 + 0.05, h / 2 - 0.045
        sb(gl, a, b, y0, y1, 0.13, 0.151, 0, fr)
        if curtains:
            c0, c1 = (a, a + (b - a) * 0.5) if s < 0 else (b, b - (b - a) * 0.5)
            m = 8
            up, lo = [], []
            for k in range(m + 1):
                t = k / m
                up.append(fr @ V(c0 + (c1 - c0) * 1.7 * t, y1, 0.1535))
                lo.append(fr @ V(c0 + (c1 - c0) * (1.7 * t if t < 0.05 else 0.62 * t), y0 + (y1 - y0) * 0.2 * (1 - t) ** 2 * 0 + 0.0, 0.1535))
            md = [fr @ V(c0 + (c1 - c0) * 0.42 * k / m, y0 + (y1 - y0) * 0.42, 0.1535) for k in range(m + 1)]
            for g0, g1 in ((up, md), (md, lo)):
                vs0, vs1 = [lc.bm.verts.new(v) for v in g0], [lc.bm.verts.new(v) for v in g1]
                for k in range(m):
                    lc.bm.faces.new((vs0[k], vs0[k + 1], vs1[k + 1], vs1[k]))
        # lead in diamonds
        d = 0.105
        W, H = b - a, y1 - y0
        k = -int(H / d) - 1
        while k * d < W + H:
            for q in (1, -1):
                # the line u - q * v = c, cut off at the pane
                c = k * d
                pts = []
                for v in (0, H):
                    u = c + v if q > 0 else c + H - v
                    pts.append((u, v))
                (u0, v0), (u1, v1) = pts
                sl0 = (v1 - v0) / (u1 - u0)
                if u0 > u1:
                    u0, v0, u1, v1 = u1, v1, u0, v0
                if u0 < 0:
                    v0, u0 = v0 - u0 * sl0, 0
                if u1 > W:
                    v1, u1 = v1 - (u1 - W) * sl0, W
                if u1 - u0 > 0.02:
                    w2 = V(-(v1 - v0), u1 - u0, 0).normalized() * 0.0035
                    ld.bm.faces.new([ld.bm.verts.new(fr @ (V(a + g, y0 + h, 0.1545) + w3)) for g, h, w3 in ((u0, v0, -w2), (u1, v1, -w2), (u1, v1, w2), (u0, v0, w2))])
            k += 1
    sb(br, -0.022, 0.022, -h / 2 + 0.02, h / 2 - 0.02, 0.14, 0.166, 0.004, fr)
    decal(deco(p, 'glass', gl))
    if curtains:
        decal(deco(p, 'lace', lc))
    else:
        lc.bm.free()
    decal(deco(p, 'lead', ld))
    deco(p, 'paint', br)
    sb(sl, -w / 2 - 0.05, w / 2 + 0.05, -h / 2 - 0.06, -h / 2 + 0.008, 0.004, 0.2, 0.01, fr)
    deco(p, 'trim', sl)
    if lintel:
        deco(host, 'oak_b', sb(Shape(), -w / 2 - 0.12, w / 2 + 0.12, h / 2 + 0.006, h / 2 + 0.1, -0.004, 0.045, 0.012, fr))
    if box:
        q = Shape()
        sb(q, -w / 2 - 0.01, w / 2 + 0.01, -h / 2 - 0.08, -h / 2 + 0.05, 0.19, 0.33, 0.01, fr)
        deco(p, 'oak', q)
        lf, fl = Shape(), [Shape() for _ in box]
        for k in range(46):
            c = fr @ V(RND.uniform(-w / 2, w / 2), -h / 2 + 0.05 + RND.uniform(0, 0.06), RND.uniform(0.2, 0.34))
            a = RND.uniform(0, 6.28)
            dr = (ex * math.cos(a) + n * abs(math.sin(a)) + Z * RND.uniform(-0.6, 0.7)).normalized()
            K.leaf(lf, c + dr * 0.03, dr * 0.045, dr.cross(Z).normalized() * 0.022)
            if k % 2:
                r = RND.uniform(0.02, 0.034)
                RND.choice(fl).blob(c + Z * 0.045 + n * RND.uniform(0, 0.04), (r, r, r * 0.8), seg=6, rings=4)
        decal(deco(p, 'leaf', lf))
        for m, s in zip(box, fl):
            deco(p, m, s)
    scr(p, fr @ V(0, sc, 0.162), n, True, min_cx)
    anchor(host, fr @ V(0, 0, 0), n)
    return p


def walls():
    # the front in three pieces, the middle one with the door
    cuts = (HX0, -0.617, 0.377, HX1)
    for k in range(3):
        a, b = cuts[k] + (0.003 if k else 0), cuts[k + 1] - (0.003 if k < 2 else 0)
        w = part('front_wall', 'mortar', bx(a, b, HY0, HY0 + WT, W0, WE))
        xm, hw = (a + b) / 2, (b - a) / 2
        o = V(xm, HY0, 0)
        xw = {0: DORM[0], 2: DORM[1]}.get(k)
        sk = hole((-0.3, 0.3, 0, 2.45)) if k == 1 else hole((xw - xm - 0.33, xw - xm + 0.33, 1.9, 2.5))
        e = 0.1 if k != 1 else 0
        stones(w, flat(o, X), hw - 0.002 - e / 2, W0 + 0.01, WE - 0.01, sk, mid=(e / 2 if k == 0 else -e / 2 if k == 2 else 0))
        if k == 0:
            quoins(w, V(HX0, HY0, 0), X, Y, W0, WE - 0.01)
        if k == 2:
            quoins(w, V(HX1, HY0, 0), -X, Y, W0, WE - 0.01)
        if xw is not None:
            window(w, V(xw, HY0, 2.2), X, 0.62, 0.52, box=('rose', 'white', 'bloom_a'))
            for x, z, mc in ((xw - 0.56, 1.82, 0), (xw + 0.56, 1.82, 0.2)) if k == 0 else ((xw - 0.42, 1.68, 0), (xw + 0.55, 1.82, 0.2)):
                scr(w, V(x, HY0 - 0.014, z), -Y, not mc, mc)
    door()
    # the back in three pieces, with a window on either side of the back door
    cuts = (HX0, -0.85, 0.35, HX1)
    for k in range(3):
        a, b = cuts[k] + (0.003 if k else 0), cuts[k + 1] - (0.003 if k < 2 else 0)
        w = part('back_wall', 'mortar', bx(a, b, HY1 - WT, HY1, W0, WE))
        xm, hw = (a + b) / 2, (b - a) / 2
        xw = (-1.42, -0.25, 1.05)[k]
        sk = hole((xm + 0.25 - 0.27, xm + 0.25 + 0.27, 0, 2.45)) if k == 1 else hole((xm - xw - 0.28, xm - xw + 0.28, 1.95, 2.45))
        e = 0.1 if k != 1 else 0
        stones(w, flat(V(xm, HY1, 0), -X), hw - 0.002 - e / 2, W0 + 0.01, WE - 0.01, sk, mid=(-e / 2 if k == 0 else e / 2 if k == 2 else 0))
        if k == 0:
            quoins(w, V(HX0, HY1, 0), X, -Y, W0, WE - 0.01)
        if k == 2:
            quoins(w, V(HX1, HY1, 0), -X, -Y, W0, WE - 0.01)
        if k == 1:
            back_door(w, xw)
        else:
            window(w, V(xw, HY1, 2.2), -X, 0.54, 0.48)
            for x, z, mc in ((xw - 0.3, 1.72, 0), (xw + 0.3, 1.72, 0.2)):
                scr(w, V(x, HY1 + 0.014, z), Y, not mc, mc)
    # the sides: a low wall and a gable each
    y0, y1 = HY0 + WT + 0.006, HY1 - WT - 0.006
    for s in (-1, 1):
        xo = HX0 if s < 0 else HX1
        xi = xo - s * WT
        w = part('side_wall', 'mortar', bx(min(xo, xi), max(xo, xi), y0, y1, W0, 2.862))
        ex = -Y if s < 0 else Y
        o = V(xo, YM, 0)
        stones(w, flat(o, ex), (y1 - y0) / 2 - 0.05, W0 + 0.01, 2.855, hole((-0.3, 0.3, 1.9, 2.5)) if s < 0 else hole((-0.5, 0.5, 0, 9)))
        g = Fine()
        N = 8
        pts = [V(xo, y0, 2.87)] + [V(xo, y0 + (y1 - y0) * k / N, under(xo - s * 0.05, y0 + (y1 - y0) * k / N) - 0.012) for k in range(N + 1)] + [V(xo, y1, 2.87)]
        g.prism(pts, X * -s * WT)
        g = part('gable', 'mortar', g)
        zg = lambda z: min((y1 - y0) / 2 - 0.05, HALF - (z + THICK + 0.03 - RZ) / RT - 0.02)  # noqa: E731
        stones(g, flat(o, ex), zg, 2.88, RIDGE - THICK - 0.17, hole((-0.27, 0.27, 3.15, 3.8)) if s < 0 else hole((-0.24, 0.24, 0, 9)))
        if s < 0:
            window(w, V(xo, YM, 2.2), ex, 0.54, 0.5)
            window(g, V(xo, YM, 3.46), ex, 0.46, 0.5, curtains=False)
            for y, z, mc in ((YM - 0.62, 1.95, 0), (YM + 0.62, 1.95, 0.2)):
                scr(w, V(xo - 0.014, y, z), -X, not mc, mc)
            scr(g, V(xo - 0.014, YM - 0.55, 3.12), -X, True)
            scr(g, V(xo - 0.014, YM + 0.55, 3.12), -X, min_cx=0.3)
            scr(g, V(xo - 0.014, YM, 4.12), -X, min_cx=0.3)
        else:
            scr(w, V(xo + 0.014, y0 + 0.26, 2.05), X, True)
            scr(w, V(xo + 0.014, y1 - 0.26, 2.05), X, min_cx=0.2)
            anchor(w, V(xo, YM, 2.35), X)
            scr(g, V(xo + 0.014, y0 + 0.3, 3.1), X, True)
            scr(g, V(xo + 0.014, y1 - 0.3, 3.1), X, min_cx=0.3)
            anchor(g, V(xo, YM, 3.6), X)
    # oak posts inside, each held by a screw that the wall hides
    for x, y, n in ((HX0 + 0.3, HY0 + WT, -Y), (0.2, HY0 + WT, -Y), (HX1 - 0.3, HY0 + WT, -Y), (HX0 + 0.3, HY1 - WT, Y), (-0.62, HY1 - WT, Y), (HX1 - 0.3, HY1 - WT, Y)):
        ya, yb = sorted((y - n.y * 0.007, y - n.y * 0.14))
        p = part('post', 'oak_b', bx(x - 0.16, x + 0.16, ya, yb, FZ + 0.008, U0 - 0.008), bev=0.014)
        anchor(p, V(x, y - n.y * 0.007, 2.62), n)
    # the eyebrow windows of the bedroom
    for xd in DORM:
        g = Fine()
        N = 8
        g.prism([V(xd - 0.42, HY0, WE + 0.008)] + [V(xd - 0.42 + 0.84 * k / N, HY0, min(under(xd - 0.42 + 0.84 * k / N, HY0 + q) for q in (0, 0.14)) - 0.012) for k in range(N + 1)] + [V(xd + 0.42, HY0, WE + 0.008)], Y * 0.14)
        d = part('dormer', 'trim', g)
        window(d, V(xd, HY0, 3.27), X, 0.54, 0.4, name='dormer_window', lintel=False)


def door():
    w = obj('front_wall2')
    zb, zt = W0 + 0.1, 2.44
    fr = frame(V(DX, HY0, (zb + zt) / 2), X, Z, -Y)
    h = zt - zb
    f = Fine().box(V(-0.26, -h / 2, 0.002), V(0.26, h / 2, 0.15), 0, fr, step=0.3)
    d = part('front_door', 'paint', f, bev=0.014)
    fm, st, ir = Shape(), Shape(), Shape()
    for x in (-0.3, 0.25):
        sb(fm, x, x + 0.05, -h / 2, h / 2 + 0.04, -0.002, 0.17, 0.008, fr)
    sb(fm, -0.3, 0.3, h / 2 - 0.01, h / 2 + 0.05, -0.002, 0.172, 0.008, fr)
    deco(w, 'oak_b', fm)
    for k in range(-2, 3):
        sb(st, k * 0.09 - 0.004, k * 0.09 + 0.004, -h / 2 + 0.01, h / 2 - 0.02, 0.146, 0.1525, 0, fr)
    sb(st, -0.25, 0.25, 0.0, 0.012, 0.146, 0.153, 0, fr)
    decal(deco(d, 'black', st))
    for y in (-0.3, -0.06, 0.08, 0.32):
        sb(ir, -0.25, 0.08, y - 0.015, y + 0.015, 0.15, 0.163, 0.002, fr)
        ir.blob(fr @ V(0.085, y, 0.156), (0.025, 0.008, 0.025), seg=8, rings=5)
    K.torus(ir, fr @ V(0.17, 0.05, 0.168), 0.03, 0.007, axis=-Y, seg=14, ring=5)
    deco(d, 'iron', ir)
    # a heart cut out of the upper half
    ht = Shape()
    pts = [(0.047 * math.sin(a) ** 3 * 1.3, 0.05 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 13) for a in (2 * math.pi * k / 22 for k in range(22))]
    ht.bm.faces.new([ht.bm.verts.new(fr @ V(x, y + 0.22, 0.154)) for x, y in pts])
    decal(deco(d, 'lit', ht))
    scr(d, fr @ V(-0.02, 0.0, 0.156), -Y, True)
    anchor(w, V(DX, HY0, 2.05), -Y)
    scr(w, V(DX, HY0 - 0.014, 2.8), -Y, min_cx=0.4)
    s = part('doorstep', 'slab', bx(DX - 0.42, DX + 0.42, HY0 - 0.62, HY0 - 0.02, GT - 0.004, GT + 0.15, 0.3), bev=0.022)
    scr(s, V(DX + 0.24, HY0 - 0.46, GT + 0.15), Z, True)
    mt = Shape()
    sb(mt, DX - 0.24, DX + 0.04, HY0 - 0.52, HY0 - 0.32, GT + 0.15, GT + 0.166, 0.004)
    deco(s, 'straw', mt)
    anchor(QUADS['turf', 0, 0], V(DX - 0.22, HY0 - 0.32, GT), Z)
    # the porch: two posts and a barrel roof of oak, grown over with roses
    zp = GT + 0.004
    for k in (-1, 1):
        x = DX + k * 0.56
        f = bx(x - 0.055, x + 0.055, HY0 - 0.68, HY0 - 0.57, zp, 2.42)
        bx(x - 0.045, x + 0.045, HY0 - 0.6, HY0 - 0.02, 2.33, 2.42, sh=f)
        p = part('porch_post', 'oak', f, bev=0.01)
        br = Shape()
        bar(br, V(x, HY0 - 0.6, 2.1), V(x, HY0 - 0.36, 2.36), 0.05, 0.05, side=X)
        for q in range(4):
            sb(br, x - 0.012, x + 0.012, HY0 - 0.6, HY0 - 0.02, 1.72 + q * 0.16, 1.74 + q * 0.16)
        for q in range(3):
            sb(br, x - 0.01, x + 0.01, HY0 - 0.46 + q * 0.14, HY0 - 0.44 + q * 0.14, zp, 2.36)
        deco(p, 'picket', br)
        scr(p, V(x, HY0 - 0.68, 1.95), -Y, True)
        side = lambda u, v, x=x, k=k: (V(x + k * 0.03, HY0 - 0.34 - u * k, v), X * k)  # noqa: E731
        K.climber(B, p, side, [(-0.18, zp, 2.4, 0.3), (0.12, zp, 2.45, 0.35)], ('leaf', 'leaf_b'), ('rose', 'rose_b'), count=56, size=0.058, rng=RND, bloom=0.042, share=0.27)
        anchor(p, V(x - k * 0.06, HY0 - 0.36, 2.42), Z)
    arc = lambda t, d: V(DX + math.sin(t) * (0.92 + d), 0, 2.43 - 0.92 * math.cos(0.72) + math.cos(t) * (0.92 + d) - 0.0)  # noqa: E731
    f = Fine()
    f.px.box(V(DX - 0.66, HY0 - 0.72, 2.428), V(DX + 0.66, HY0 - 0.02, 2.62), 0)
    f.look(lambda q: K.slab_into(q.bm, [[arc(t * 0.72 / 6, 0.05) + Y * y for y in (HY0 - 0.74, HY0 - 0.4, HY0 - 0.02)] for t in range(-6, 7)], [[arc(t * 0.72 / 6, 0.0) + Y * y for y in (HY0 - 0.74, HY0 - 0.4, HY0 - 0.02)] for t in range(-6, 7)], False))
    r = part('porch_roof', 'oak', f, bev=0.008)
    over = lambda u, v: (arc(u, 0.05) + Y * (HY0 - 0.38 + v), V(math.sin(u), 0, math.cos(u)))  # noqa: E731
    K.climber(B, r, over, [(-0.6, -0.3, 0.3, 0.7), (0.0, -0.32, 0.3, 0.8), (0.55, -0.3, 0.3, 0.7), (-0.3, 0.3, -0.34, 0.6), (0.3, 0.3, -0.34, 0.6)], ('leaf', 'leaf_b'), ('rose', 'rose_b'), count=60, size=0.062, rng=RND, bloom=0.046, share=0.34)
    scr(r, V(DX, HY0 - 0.5, 2.72), Z, True)


def back_door(w, x):
    zb, zt = W0 + 0.06, 2.42
    fr = frame(V(x, HY1, (zb + zt) / 2), -X, Z, Y)
    h = zt - zb
    d = part('back_door', 'paint', Fine().box(V(-0.25, -h / 2, 0.002), V(0.25, h / 2, 0.15), 0, fr, step=0.3), bev=0.014)
    fm, gl, ir, pn = Shape(), Shape(), Shape(), Shape()
    for q in (-0.29, 0.24):
        sb(fm, q, q + 0.05, -h / 2, h / 2 + 0.04, -0.002, 0.168, 0.008, fr)
    sb(fm, -0.29, 0.29, h / 2 - 0.01, h / 2 + 0.05, -0.002, 0.17, 0.008, fr)
    deco(w, 'frame', fm)
    for i in range(2):
        for j in range(2):
            sb(gl, -0.17 + 0.175 * i, -0.01 + 0.175 * i, 0.06 + 0.15 * j, 0.195 + 0.15 * j, 0.146, 0.153, 0, fr)
    decal(deco(d, 'glass', gl))
    sb(pn, -0.17, 0.165, -0.36, -0.02, 0.146, 0.156, 0.004, fr)
    deco(d, 'paint_b', pn)
    ir.blob(fr @ V(-0.2, 0.0, 0.175), (0.022, 0.022, 0.022), seg=8, rings=6)
    deco(d, 'brass', ir)
    scr(d, fr @ V(0, 0.02, 0.158), Y, True)
    anchor(w, V(x, HY1, 2.0), Y)
    scr(w, V(x, HY1 + 0.014, 2.72), Y, min_cx=0.3)
    s = part('back_step', 'slab_b', bx(x - 0.36, x + 0.36, HY1 + 0.012, HY1 + 0.52, GT - 0.004, GT + 0.14, 0.3), bev=0.02)
    scr(s, V(x + 0.15, HY1 + 0.345, GT + 0.14), Z, True)
    anchor(QUADS['turf', 0, 1], V(x - 0.15, HY1 + 0.34, GT), Z)


# ===================================================================== the chimney =====================================================================
def chimney():
    x0, x1 = HX1 + 0.006, HX1 + 0.46
    f = Fine()
    out = [(-0.56, W0), (0.56, W0), (0.56, 2.72), (0.31, 3.1), (0.31, 3.2), (-0.31, 3.2), (-0.31, 3.1), (-0.56, 2.72)]
    f.prism([V(x0, YM + a, b) for a, b in out], X * (x1 - x0))
    b = part('chimney_breast', 'mortar', f)
    half = lambda z: 0.555 if z < 2.72 else max(0.305, 0.555 - (z - 2.72) * 0.25 / 0.38)  # noqa: E731
    stones(b, flat(V(x1, YM, 0), Y), half, W0 + 0.01, 3.19, w=0.25, h=0.12)
    for s in (-1, 1):
        stones(b, flat(V((x0 + x1) / 2, YM + s * 0.56, 0), X * -s), 0.215, W0 + 0.01, 2.7, w=0.25, h=0.12)
        sl = Shape()
        e = V(0, s * 0.25, -0.38).normalized()
        g = frame(V((x0 + x1) / 2, YM + s * 0.31, 3.1), X, e, X.cross(e) * (1 if X.cross(e).z > 0 else -1))
        for k in range(3):
            sb(sl, -0.25, 0.25, 0.158 * k - 0.01, 0.158 * k + 0.17, 0.0, 0.04 + 0.008 * (k % 2), 0.006, g)
        deco(b, 'slab', sl)
    scr(b, V(x1 + 0.014, YM, 1.95), X, True)
    scr(b, V(x1 + 0.014, YM, 2.65), X)
    anchor(b, V((x0 + x1) / 2, YM, 3.2), Z)
    for nm, z0, z1, hw in (('chimney_stack', 3.208, 4.38, 0.295), ('chimney_top', 4.388, 5.42, 0.285)):
        d = 0.0 if nm == 'chimney_stack' else 0.015
        s = part(nm, 'mortar', bx(x0 + d, x1 - d, YM - hw, YM + hw, z0, z1))
        for o, ex, w in ((V(x1 - d, YM, 0), Y, hw), (V(x0 + d, YM, 0), -Y, hw), (V((x0 + x1) / 2, YM - hw, 0), X, 0.227 - d), (V((x0 + x1) / 2, YM + hw, 0), -X, 0.227 - d)):
            if ex == -Y and nm == 'chimney_stack':
                continue
            stones(s, flat(o, ex), w - 0.004, z0 + 0.005, z1 - (0.16 if d else 0.005), w=0.22, h=0.115)
        if d:
            cr = Shape()
            for e, a, c in ((0.045, z1 - 0.15, z1 - 0.08), (0.075, z1 - 0.076, z1 - 0.004)):
                sb(cr, x0 + d - e, x1 - d + e, YM - hw - e, YM + hw + e, a, c, 0.012)
            deco(s, 'slab', cr)
        scr(s, V(x1 - d + 0.014, YM, (z0 + z1) / 2 - 0.1), X, True)
        scr(s, V((x0 + x1) / 2, YM - hw - 0.014, z0 + 0.62), -Y, min_cx=0.4)
        anchor(s, V((x0 + x1) / 2, YM, z1), Z)
    z = 5.428
    c = V((x0 + x1) / 2, YM, z)
    f = solid(c + V(-0.2, -0.27, 0), c + V(0.2, 0.27, 0.3), lambda q: q.box(c + V(-0.19, -0.26, 0), c + V(0.19, 0.26, 0.05), 0.01))
    f.look(lambda q: [K.hoop(q, [(0.055, 0.02), (0.1, 0.02), (0.085, 0.24), (0.1, 0.26), (0.1, 0.3), (0.07, 0.3), (0.06, 0.24)], c + Y * s * 0.13, seg=18) for s in (-1, 1)])
    p = part('chimney_pots', 'pot', f)
    sm = Shape()
    for s in (-1, 1):
        sm.cyl(c + V(0, s * 0.13, 0.2), 0.062, 0.02, seg=14)
    deco(p, 'soot', sm)
    deco(p, 'brick', Shape().box(c + V(-0.06, -0.035, 0.04), c + V(0.06, 0.035, 0.2), 0.006))
    scr(p, c + V(0.0, 0, 0.2), Z, True)
    # a curl of smoke
    sk = Shape()
    K.blend(sk, [(c + V(0.0, -0.13, 0.42), (0.1, 0.1, 0.12)), (c + V(0.05, -0.12, 0.55), (0.15, 0.14, 0.15)), (c + V(0.17, -0.1, 0.7), (0.19, 0.17, 0.16)), (c + V(0.34, -0.08, 0.82), (0.19, 0.16, 0.13)), (c + V(0.52, -0.05, 0.9), (0.14, 0.12, 0.09))], 0.06)
    decal(deco(p, 'white', sk))


# ===================================================================== floors and cellar =====================================================================
def boards(p, x0, x1, y0, y1, z, step=0.17, m='oak_b'):
    """The gaps between floor boards that run from front to back."""
    j = Shape()
    n = round((x1 - x0) / step)
    for k in range(1, n):
        x = x0 + (x1 - x0) * k / n
        sb(j, x - 0.005, x + 0.005, y0 + 0.01, y1 - 0.01, z - 0.004, z + 0.002)
        a = y0 + (y1 - y0) * RND.uniform(0.2, 0.8)
        sb(j, x, x + (x1 - x0) / n, a - 0.004, a + 0.004, z - 0.004, z + 0.002)
    decal(deco(p, m, j))


FLOORS = {}
FX = (HX0 + WT + 0.01, 0.1, HX1 - WT - 0.01)   # the ends of the floors, and the wall between kitchen and sitting room
FY = (HY0 + WT + 0.01, HY1 - WT - 0.01)


def floors():
    for i in (0, 1):
        x0, x1 = FX[i] + (0.004 if i else 0), FX[i + 1] - (0.004 if not i else 0)
        f = part('kitchen_floor' if not i else 'parlour_floor', 'tile' if not i else 'floor', bx(x0, x1, FY[0], FY[1], W0, FZ), bev=0.01)
        FLOORS['down', i] = f
        if i:
            boards(f, x0, x1, FY[0], FY[1], FZ)
        else:
            t = Shape()
            n, m = 9, 11
            for a in range(n):
                for b in range(m):
                    if (a + b) % 2:
                        w, h = (x1 - x0) / n, (FY[1] - FY[0]) / m
                        sb(t, x0 + a * w + 0.006, x0 + (a + 1) * w - 0.006, FY[0] + b * h + 0.006, FY[0] + (b + 1) * h - 0.006, FZ - 0.004, FZ + 0.003)
            decal(deco(f, 'tile_b', t))
        u = part('bedroom_floor', 'floor', bx(x0, x1, FY[0], FY[1], U0, U1), bev=0.01)
        FLOORS['up', i] = u
        boards(u, x0, x1, FY[0], FY[1], U1)
        bm = Shape()
        for k in range(3):
            y = FY[0] + (FY[1] - FY[0]) * (k + 0.5) / 3
            sb(bm, x0 + 0.17, x1 - (0.17 if i or k < 2 else 1.05), y - 0.045, y + 0.045, U0 - 0.08, U0 + 0.004, 0.008)
        deco(u, 'oak_b', bm)
    # the anchors of the ground under the floor's rim, and of the cellar floor
    for (i, j), p in {(0, 0): (-1.65, -0.42), (0, 1): (-1.65, 1.52), (1, 0): (1.41, -0.42), (1, 1): (1.41, 1.52)}.items():
        anchor(QUADS['turf', i, j], V(p[0], p[1], GT), Z)
    scr(FLOORS['down', 0], V(-0.4, -0.35, FZ), Z)
    scr(FLOORS['down', 1], V(1.36, 1.32, FZ), Z, min_cx=0.2)
    scr(FLOORS['up', 0], V(-0.25, -0.3, U1), Z)
    scr(FLOORS['up', 1], V(0.35, 1.35, U1), Z)
    scr(FLOORS['up', 0], V(-1.62, 1.3, U1), Z, min_cx=0.3)


def stand(host, x, y, z, mc=0.0):
    """The hidden screw of host under something that stands on it at height z."""
    return anchor(host, V(x, y, z), Z, mc)


def at_(c):
    return Matrix.Translation(c)


def round_top(q, c, r, z0, z1, seg=18, bev=0.008):
    q.cyl(c + Z * ((z0 + z1) / 2), r, z1 - z0, seg=seg, bev=bev)


def cellar():
    x0, x1, y0, y1 = CEL
    z0 = G1 + 0.006
    fl = part('cellar_floor', 'slab_b', bx(x0 + 0.01, x1 - 0.01, y0 + 0.01, y1 - 0.01, z0, z0 + 0.145), bev=0.01)
    z = z0 + 0.145
    j = Shape()
    for k in range(1, 6):
        x = x0 + (x1 - x0) * k / 6
        sb(j, x - 0.007, x + 0.007, y0 + 0.02, y1 - 0.02, z - 0.004, z + 0.002)
    for k in range(1, 4):
        y = y0 + (y1 - y0) * k / 4
        sb(j, x0 + 0.02, x1 - 0.02, y - 0.007, y + 0.007, z - 0.004, z + 0.002)
    decal(deco(fl, 'soil_b', j))
    for i, xx in ((0, -0.9), (1, 0.93)):
        for k, yy in ((0, 0.05), (1, 1.0)):
            anchor(obj('bedrock' + ('' if i + k == 0 else str(1 + 2 * i + k))), V(xx, yy, G1), Z)
    scr(fl, V(-0.05, 0.05, z), Z)
    z += 0.006
    # shelves of jam along the back, with a tray of jars on top
    c = V(-0.35, y1 - 0.2, z)
    f = Fine()
    f.px.box(c + V(-0.56, -0.17, 0), c + V(0.56, 0.17, 0.42), 0)
    f.look(lambda q: [q.box(c + V(a, -0.15, 0), c + V(a + 0.04, 0.16, 0.42), 0.006) for a in (-0.56, -0.02, 0.52)] + [q.box(c + V(-0.54, -0.15, b), c + V(0.54, 0.16, b + 0.035), 0.004) for b in (0.02, 0.2, 0.385)])
    s = part('jam_shelf', 'oak', f)
    jars(s, [c + V(-0.45 + 0.125 * k, -0.06, b) for b in (0.055, 0.235) for k in range(8) if k != 3 and k != 4 or b > 0.1], 0.042, 0.1)
    stand(fl, c.x, c.y, z - 0.006)
    t = c + Z * 0.427
    f = solid(t + V(-0.4, -0.16, 0), t + V(0.4, 0.16, 0.15), lambda q: q.box(t + V(-0.4, -0.13, 0), t + V(0.4, 0.13, 0.03), 0.006).box(t + V(-0.4, -0.13, 0), t + V(-0.37, 0.13, 0.08), 0.004).box(t + V(0.37, -0.13, 0), t + V(0.4, 0.13, 0.08), 0.004))
    p = part('jam_jars', 'wicker', f, 0.1)
    jars(p, [t + V(-0.3 + 0.12 * k, b, 0.03) for k in range(6) for b in (-0.06, 0.065)], 0.048, 0.115)
    scr(p, t + V(0.0, 0, 0.15), Z, True, 0.1)
    stand(s, t.x, t.y, t.z - 0.007, 0.1)
    # a barrel of cider on a cradle
    c = V(x0 + 0.33, 0.12, z)
    f = Fine()
    f.px.box(c + V(-0.24, -0.33, 0), c + V(0.24, 0.33, 0.5), 0)
    f.look(lambda q: K.turned(q, [(0.17, -0.31), (0.18, -0.3), (0.215, -0.15), (0.225, 0), (0.215, 0.15), (0.18, 0.3), (0.17, 0.31)], c + Z * 0.275, axis=Y, seg=18))
    f.look(lambda q: [q.box(c + V(-0.2, a - 0.04, 0), c + V(0.2, a + 0.04, 0.12), 0.01) for a in (-0.2, 0.2)])
    b = part('cider_barrel', 'oak', f)
    h = Shape()
    for a, r in ((-0.27, 0.19), (-0.13, 0.221), (0.13, 0.221), (0.27, 0.19)):
        K.hoop(h, [(r - 0.012, -0.016), (r + 0.008, -0.016), (r + 0.008, 0.016), (r - 0.012, 0.016)], c + V(0, a, 0.275), axis=Y, seg=18)
    h.cyl(c + V(0, -0.34, 0.2), 0.016, 0.07, axis=Y, seg=8).cyl(c + V(0, -0.36, 0.215), 0.011, 0.06, seg=6)
    deco(b, 'iron', h)
    scr(b, c + V(0, 0, 0.5), Z, True)
    stand(fl, c.x, c.y, z - 0.006)
    # cheeses on a stand, one of them cut open
    c = V(0.75, 1.08, z)
    f = solid(c + V(-0.24, -0.22, 0), c + V(0.24, 0.22, 0.26), lambda q: q.box(c + V(-0.24, -0.22, 0.1), c + V(0.24, 0.22, 0.14), 0.008), lambda q: [q.box(c + V(a - 0.025, b - 0.025, 0), c + V(a + 0.025, b + 0.025, 0.11), 0.004) for a in (-0.2, 0.2) for b in (-0.18, 0.18)])
    p = part('cheese_table', 'oak_b', f)
    ch, rd = Shape(), Shape()
    ch.cyl(c + V(-0.02, 0, 0.2), 0.175, 0.12, seg=20, bev=0.014)
    rd.cyl(c + V(-0.02, 0, 0.2), 0.179, 0.07, seg=20)
    deco(p, 'cheese', ch)
    deco(p, 'cap', rd)
    scr(p, c + V(-0.02, 0, 0.26), Z, True)
    stand(fl, c.x, c.y, z - 0.006)
    # the mice live in one of Grandfather's old boots
    c = V(0.42, 0.22, z)
    f = Fine()
    f.px.box(c + V(-0.42, -0.17, 0), c + V(0.24, 0.17, 0.2), 0).box(c + V(-0.12, -0.165, 0.15), c + V(0.235, 0.165, 0.5), 0)

    def boot(q):
        q.lathe([(0.15, 0.12), (0.158, 0.2), (0.142, 0.3), (0.155, 0.43), (0.168, 0.47), (0.14, 0.48)], c + V(0.07, 0, 0), seg=18)
        K.blend(q, [(c + V(0.06, 0, 0.14), (0.17, 0.15, 0.13)), (c + V(-0.12, 0, 0.12), (0.17, 0.14, 0.1)), (c + V(-0.26, 0, 0.11), (0.15, 0.145, 0.1))], 0.05)
    f.look(boot)
    b = part('boot_house', 'leather', f)
    so = Shape()
    for a, r in ((-0.27, 0.15), (-0.12, 0.145), (0.06, 0.155)):
        so.cyl(c + V(a, 0, 0.03), r, 0.06, seg=16)
    deco(b, 'black', so)
    sb(dr := Shape(), c.x - 0.16, c.x - 0.04, c.y - 0.165, c.y - 0.13, c.z + 0.05, c.z + 0.2, 0.006)
    dr.cyl(c + V(-0.1, -0.1475, 0.2), 0.06, 0.035, axis=Y, seg=14)
    deco(b, 'cap', dr)
    wn = Shape()
    for a, h in ((0.07, 0.36), (0.1, 0.22)):
        wn.cyl(c + V(a, -0.152, h), 0.04, 0.03, axis=Y, seg=14)
    deco(b, 'lit', wn)
    lc = Shape()
    for k in range(4):
        h = 0.24 + 0.055 * k
        for s in (-1, 1):
            lc.tube([c + V(-0.085, s * 0.05, h), c + V(-0.105, 0, h + 0.03), c + V(-0.09, -s * 0.05, h + 0.06)], [0.007] * 3, seg=4)
    deco(b, 'linen', lc)
    ro = Shape().cyl(c + V(0.07, 0, 0.52), 0.2, 0.1, r2=0.03, seg=14)
    deco(b, 'thatch', ro)
    scr(b, c + V(0.07, 0, 0.57), Z, True)
    stand(fl, c.x + 0.07, c.y, z - 0.006)
    # and have a cotton reel for a table
    c = V(-0.18, 0.5, z)
    f = solid(c + V(-0.18, -0.18, 0), c + V(0.18, 0.18, 0.16), lambda q: q.cyl(c + Z * 0.02, 0.1, 0.03, seg=14).cyl(c + Z * 0.07, 0.055, 0.1, seg=10).cyl(c + Z * 0.125, 0.11, 0.03, seg=14))
    p = part('mice', 'oak', f, 0.2)
    deco(p, 'rose', Shape().cyl(c + Z * 0.072, 0.075, 0.07, seg=12))
    ms, pk, bk = Shape(), Shape(), Shape()
    for a in (20, 140, 260):
        d = V(math.cos(a * D2R), math.sin(a * D2R), 0)
        o = c + d * 0.19
        K.blend(ms, [(o + Z * 0.055, (0.055, 0.055, 0.065)), (o - d * 0.02 + Z * 0.12, (0.045, 0.045, 0.042))], 0.022)
        n = V(-d.y, d.x, 0)
        for s in (-1, 1):
            pk.cyl(o + n * s * 0.034 + Z * 0.155, 0.024, 0.01, axis=-d, seg=10)
            bk.blob(o - d * 0.056 + n * s * 0.015 + Z * 0.128, (0.006,) * 3, seg=5, rings=4)
        pk.tube([o + d * 0.04 + Z * 0.02, o + d * 0.1 + n * 0.03 + Z * 0.01, o + d * 0.15 + Z * 0.02], [0.007, 0.006, 0.003], seg=5)
    deco(p, 'mouse', ms)
    deco(p, 'pink', pk)
    deco(p, 'black', bk)
    deco(p, 'cheese', Shape().prism([c + V(-0.05, -0.03, 0.142), c + V(0.05, 0.0, 0.142), c + V(-0.05, 0.04, 0.142)], Z * 0.04))
    scr(p, c + V(0.02, 0.0, 0.16) + V(0.05, -0.05, 0), Z, True, 0.2)
    stand(fl, c.x, c.y, z - 0.006, 0.2)
    # a crate of apples
    crate('apple_crate', V(-0.85, 0.72, z), ('cap', 'cabbage'), fl, 0.25)


def crate(name, c, fruit, host, mc=0.0, w=0.4, d=0.33, r=0.05, m='oak'):
    f = Fine()
    f.px.box(c + V(-w / 2, -d / 2, 0), c + V(w / 2, d / 2, 0.24), 0)

    def look(q):
        for k in range(3):
            z0 = 0.01 + 0.066 * k
            for y in (-d / 2, d / 2 - 0.02):
                q.box(c + V(-w / 2, y, z0), c + V(w / 2, y + 0.02, z0 + 0.05), 0.003)
            for x in (-w / 2, w / 2 - 0.02):
                q.box(c + V(x, -d / 2 + 0.01, z0), c + V(x + 0.02, d / 2 - 0.01, z0 + 0.05), 0.003)
        q.box(c + V(-w / 2 + 0.01, -d / 2 + 0.01, 0), c + V(w / 2 - 0.01, d / 2 - 0.01, 0.02), 0)
    f.look(look)
    p = part(name, m, f, mc)
    sh = [Shape() for _ in fruit]
    nx, ny = int((w - 0.06) / (2 * r)), int((d - 0.05) / (2 * r))
    for a in range(nx):
        for b in range(ny):
            o = c + V((a - (nx - 1) / 2) * 2 * r, (b - (ny - 1) / 2) * 2 * r, 0.17 + RND.uniform(-0.01, 0.02))
            RND.choice(sh).blob(o, (r, r, r * 0.92), seg=10, rings=7)
    for k, s in zip(fruit, sh):
        if s.bm.faces:
            deco(p, k, s)
    scr(p, c + Z * 0.24, Z, True, mc)
    stand(host, c.x, c.y, c.z - 0.006, mc)
    return p


def jars(host, pts, r, h):
    sh = {m: Shape() for m in ('jam_a', 'jam_b', 'jam_c')}
    lid, cl = Shape(), Shape()
    for p in pts:
        sh[RND.choice(list(sh))].cyl(p + Z * h * 0.45, r, h * 0.9, seg=10)
        (lid if RND.random() < 0.5 else cl).cyl(p + Z * h * 0.95, r * 1.12, h * 0.2, r2=r * 0.9, seg=10)
    for m, s in sh.items():
        if s.bm.faces:
            deco(host, m, s)
    deco(host, 'quilt_b', lid)
    deco(host, 'linen', cl)


# ===================================================================== downstairs =====================================================================
def plates(sh, rim, pts, n, r=0.055):
    for p in pts:
        sh.cyl(p, r, 0.012, axis=n, seg=14)
        rim.cyl(p + n * 0.005, r * 0.62, 0.008, axis=n, seg=14)


def kitchen():
    fl, z = FLOORS['down', 0], FZ + 0.007
    # the cooker against the back wall, with a kettle on it
    c = V(-1.25, FY[1] - 0.34, z)
    p = part('cooker', 'stove', bx(c.x - 0.36, c.x + 0.36, c.y - 0.18, c.y + 0.18, z, z + 0.46, 0.25), bev=0.018)
    ir, dr, br = Shape(), Shape(), Shape()
    sb(ir, c.x - 0.37, c.x + 0.37, c.y - 0.19, c.y + 0.185, z + 0.4, z + 0.425, 0.004)
    for a in (-0.17, 0.17):
        ir.cyl(c + V(a, 0, 0.462), 0.115, 0.012, seg=18)
        sb(dr, c.x + a - 0.13, c.x + a + 0.13, c.y - 0.2, c.y - 0.17, z + 0.06, z + 0.34, 0.012)
        br.tube([c + V(a - 0.08, -0.215, 0.3), c + V(a + 0.08, -0.215, 0.3)], [0.01, 0.01], seg=6)
    br.tube([c + V(-0.34, -0.225, 0.415), c + V(0.34, -0.225, 0.415)], [0.011, 0.011], seg=6)
    deco(p, 'iron', ir)
    deco(p, 'stove', dr, bev=0.0)
    deco(p, 'brass', br)
    sb(tw := Shape(), c.x - 0.12, c.x + 0.02, c.y - 0.242, c.y - 0.228, z + 0.2, z + 0.43, 0.004)
    deco(p, 'quilt_b', tw)
    deco(p, 'iron', Shape().cyl(c + V(-0.27, 0.12, 0.78), 0.04, 0.66, seg=12))
    stand(fl, c.x, c.y, z - 0.007)
    scr(p, c + V(-0.17, -0.03, 0.468), Z, min_cx=0.3)
    k = c + V(0.17, 0, 0.468)
    f = solid(k + V(-0.155, -0.155, 0), k + V(0.155, 0.155, 0.19), lambda q: q.lathe([(0.11, 0), (0.128, 0.03), (0.12, 0.1), (0.08, 0.15), (0.03, 0.165)], k, seg=18).cyl(k + Z * 0.175, 0.018, 0.03, seg=8))
    f.look(lambda q: q.tube([k + V(-0.1, 0, 0.07), k + V(-0.16, 0, 0.12), k + V(-0.19, 0, 0.17)], [0.026, 0.018, 0.013], seg=8))
    f.look(lambda q: K.torus(q, k + Z * 0.15, 0.09, 0.009, axis=Y, seg=16, ring=5, a0=20, a1=160))
    q = part('kettle', 'copper', f)
    scr(q, k + Z * 0.19, Z, True)
    stand(p, k.x, k.y, z + 0.46)
    # the dresser, full of blue and white
    c = V(FX[0] + 0.2, 0.62, z)
    f = Fine()
    f.px.box(c + V(-0.19, -0.42, 0), c + V(0.17, 0.42, 0.42), 0).box(c + V(-0.19, -0.41, 0.4), c + V(-0.01, 0.41, 0.95), 0)

    def look(q):
        q.box(c + V(-0.19, -0.42, 0.03), c + V(0.16, 0.42, 0.39), 0.012).box(c + V(-0.19, -0.44, 0.39), c + V(0.18, 0.44, 0.425), 0.008).box(c + V(-0.19, -0.42, 0.41), c + V(-0.16, 0.42, 0.93), 0.004)
        for y in (-0.42, 0.385):
            q.box(c + V(-0.18, y, 0.41), c + V(-0.03, y + 0.035, 0.93), 0.004)
        for h in (0.6, 0.77):
            q.box(c + V(-0.18, -0.4, h), c + V(-0.03, 0.4, h + 0.025), 0.004)
        q.box(c + V(-0.19, -0.45, 0.915), c + V(0.0, 0.45, 0.955), 0.01)
    f.look(look)
    d = part('dresser', 'paint_b', f)
    pn, kn, pl, rm = Shape(), Shape(), Shape(), Shape()
    for y in (-0.21, 0.21):
        sb(pn, c.x + 0.158, c.x + 0.17, c.y + y - 0.17, c.y + y + 0.17, z + 0.06, z + 0.26, 0.004)
        sb(pn, c.x + 0.158, c.x + 0.17, c.y + y - 0.17, c.y + y + 0.17, z + 0.285, z + 0.37, 0.004)
        for h in (0.17, 0.328):
            kn.blob(c + V(0.18, y * (0.35 if h < 0.3 else 1), h), (0.016,) * 3, seg=8, rings=5)
    deco(d, 'paint', pn)
    deco(d, 'brass', kn)
    for h in (0.43, 0.628, 0.79):
        plates(pl, rm, [c + V(-0.12, -0.3 + 0.15 * a, h + 0.07) for a in range(5)], V(0.96, 0, 0.28), 0.066)
    deco(d, 'white', pl)
    deco(d, 'china', rm)
    scr(d, c + V(0.09, 0.15, 0.425), Z)
    scr(d, c + V(-0.025, -0.2, 0.955), Z, True)
    stand(fl, c.x, c.y, z - 0.007)
    # the table, with an apple pie to cool
    c = V(-0.88, 0.42, z)
    table('kitchen_table', c, 0.5, 0.3, 0.38, fl, cloth='quilt_c')
    k = c + V(-0.27, 0, 0.387)
    f = solid(k + V(-0.17, -0.17, 0), k + V(0.17, 0.17, 0.13), lambda q: q.lathe([(0.1, 0), (0.15, 0.07), (0.165, 0.075), (0.14, 0.1), (0.05, 0.13), (0.01, 0.132)], k, seg=20))
    p = part('apple_pie', 'bread', f)
    ds = Shape().lathe([(0.11, -0.0), (0.158, 0.065), (0.176, 0.068), (0.176, 0.074), (0.12, 0.07)], k, seg=20)
    deco(p, 'white', ds)
    lt = Shape()
    for a in range(-2, 3):
        for s in (0, 1):
            w = math.sqrt(max(0, 0.13 ** 2 - (a * 0.05) ** 2))
            pts = [V(a * 0.05, w * t, 0.105 + 0.03 * (1 - ((a * 0.05) ** 2 + (w * t) ** 2) / 0.0169)) for t in (-1, -0.4, 0.4, 1)]
            lt.tube([k + (V(v.y, v.x, v.z) if s else v) for v in pts], [0.011] * 4, seg=4)
    deco(p, 'thatch', lt)
    scr(p, k + Z * 0.14, Z, True)
    stand(obj('kitchen_table'), k.x, k.y, z + 0.38)
    k = V(-0.6, 0.42, z + 0.387)
    f = solid(k + V(-0.16, -0.16, 0), k + V(0.16, 0.16, 0.17), lambda q: q.lathe([(0.05, 0), (0.09, 0.03), (0.1, 0.07), (0.08, 0.12), (0.03, 0.14), (0.02, 0.17)], k, seg=16).tube([k + V(0, 0.08, 0.05), k + V(0, 0.14, 0.08), k + V(0, 0.17, 0.14)], [0.025, 0.018, 0.012], seg=8))
    f.look(lambda q: K.torus(q, k + V(0, -0.1, 0.075), 0.045, 0.01, axis=X, seg=12, ring=5))
    q = part('teapot', 'china', f, 0.35)
    scr(q, k + Z * 0.17, Z, True, 0.35)
    stand(obj('kitchen_table'), k.x, k.y, z + 0.38, 0.35)
    for x, y, t, mc in ((-0.58, -0.14, -6, 0.0), (-0.12, 0.42, -84, 0.2)):
        chair(V(x, y, z), t, fl, mc)
    # the sink under the front window
    c = V(-1.3, FY[0] + 0.33, z)
    f = Fine()
    f.px.box(c + V(-0.42, -0.17, 0), c + V(0.42, 0.17, 0.42), 0)
    f.look(lambda q: q.box(c + V(-0.42, -0.16, 0.03), c + V(0.42, 0.16, 0.38), 0.012).box(c + V(-0.44, -0.17, 0.375), c + V(-0.06, 0.18, 0.42), 0.008))
    p = part('sink', 'paint_b', f)
    sk = Shape()
    for a in ((-0.05, 0.42, -0.17, -0.13), (-0.05, 0.42, 0.15, 0.19), (-0.05, -0.01, -0.17, 0.19), (0.38, 0.42, -0.17, 0.19)):
        sb(sk, c.x + a[0], c.x + a[1], c.y + a[2], c.y + a[3], z + 0.28, z + 0.425, 0.01)
    sb(sk, c.x - 0.04, c.x + 0.41, c.y - 0.16, c.y + 0.18, z + 0.28, z + 0.34)
    deco(p, 'white', sk)
    tp = Shape().tube([c + V(0.18, -0.15, 0.4), c + V(0.18, -0.15, 0.58), c + V(0.18, -0.08, 0.6), c + V(0.18, -0.04, 0.55)], [0.013] * 4, seg=6)
    deco(p, 'brass', tp)
    decal(deco(p, 'pane', sb(Shape(), c.x - 0.02, c.x + 0.39, c.y - 0.14, c.y + 0.16, z + 0.34, z + 0.38)))
    cb = Shape()
    for a in (-0.32, -0.12):
        sb(cb, c.x + a - 0.08, c.x + a + 0.08, c.y + 0.155, c.y + 0.17, z + 0.07, z + 0.34, 0.004)
    deco(p, 'paint', cb)
    scr(p, c + V(-0.25, 0, 0.42), Z, True)
    stand(fl, c.x, c.y, z - 0.007)


def table(name, c, hx, hy, h, host, cloth=None, m='oak', mc=0.0, legs=0.03):
    f = Fine()
    f.px.box(c + V(-hx, -hy, 0), c + V(hx, hy, h), 0)
    f.look(lambda q: q.box(c + V(-hx, -hy, h - 0.04), c + V(hx, hy, h), 0.01).box(c + V(-hx + 0.05, -hy + 0.05, h - 0.1), c + V(hx - 0.05, hy - 0.05, h - 0.035), 0.004))
    f.look(lambda q: [q.lathe([(legs * 0.8, 0), (legs, 0.05), (legs * 0.7, 0.1), (legs * 1.1, h * 0.6), (legs, h - 0.05)], c + V(a * (hx - 0.07), b * (hy - 0.07), 0), seg=8) for a in (-1, 1) for b in (-1, 1)])
    t = part(name, m, f, mc)
    if cloth:
        q = Shape()
        for y in (-hy - 0.004, hy + 0.004):
            sb(q, c.x - 0.13, c.x + 0.13, c.y + y - 0.004, c.y + y + 0.004, c.z + h - 0.13, c.z + h + 0.003)
        sb(q, c.x - 0.13, c.x + 0.13, c.y - hy - 0.004, c.y + hy + 0.004, c.z + h - 0.004, c.z + h + 0.003)
        decal(deco(t, cloth, q))
    stand(host, c.x, c.y, c.z - 0.007, mc)
    return t


def chair(c, turn, host, mc=0.0, m='oak', name='chair', seat='wicker'):
    g = at_(c) @ Matrix.Rotation(turn * D2R, 4, 'Z')
    f = Fine()
    f.px.box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.235), 0, g)

    def look(q):
        for a in (-1, 1):
            q.box(V(a * 0.13 - 0.016, -0.14, 0), V(a * 0.13 + 0.016, -0.108, 0.21), 0.003, g)
            q.box(V(a * 0.13 - 0.016, 0.108, 0), V(a * 0.13 + 0.016, 0.14, 0.56), 0.003, g)
        for h, e in ((0.3, 0.03), (0.4, 0.03), (0.5, 0.05)):
            q.box(V(-0.12, 0.115, h), V(0.12, 0.132, h + e), 0.003, g)
        q.box(V(-0.15, -0.15, 0.19), V(0.15, 0.145, 0.215), 0.004, g)
    f.look(look)
    p = part(name, m, f, mc)
    deco(p, seat, Shape().box(V(-0.125, -0.13, 0.21), V(0.125, 0.1, 0.235), 0.006, g))
    scr(p, g @ V(0, -0.02, 0.235), Z, True, mc)
    stand(host, c.x, c.y, c.z - 0.007, mc)
    return p


def parlour():
    fl, z = FLOORS['down', 1], FZ + 0.007
    # the hearth, against the chimney
    c = V(FX[2] - 0.17, YM, z)
    f = Fine()
    f.px.box(c + V(-0.18, -0.44, 0), c + V(0.16, 0.44, 0.8), 0)

    def look(q):
        for s in (-1, 1):
            q.box(c + V(-0.15, s * 0.32 - 0.12, 0), c + V(0.16, s * 0.32 + 0.12, 0.66), 0.012)
        q.box(c + V(-0.15, -0.43, 0.5), c + V(0.16, 0.43, 0.74), 0.012).box(c + V(0.1, -0.3, 0), c + V(0.16, 0.3, 0.6), 0)
    f.look(look)
    p = part('hearth', 'slab', f)
    sb(mt := Shape(), c.x - 0.2, c.x + 0.16, c.y - 0.5, c.y + 0.5, z + 0.74, z + 0.8, 0.012)
    sb(mt, c.x - 0.18, c.x + 0.05, c.y - 0.46, c.y + 0.46, z, z + 0.045, 0.006)
    deco(p, 'oak_b', mt)
    decal(deco(p, 'soot', sb(Shape(), c.x + 0.09, c.x + 0.098, c.y - 0.2, c.y + 0.2, z + 0.04, z + 0.5)))
    fr, lg = Shape(), Shape()
    for a, h, r in ((-0.09, 0.22, 0.05), (0.02, 0.32, 0.065), (0.1, 0.2, 0.045)):
        fr.lathe([(0.01, 0), (r, 0.05), (r * 0.7, h * 0.5), (0.004, h)], c + V(0.0, a, 0.09), seg=8)
    for a in (-0.05, 0.05):
        lg.cyl(c + V(-0.02 + a, 0, 0.075), 0.032, 0.32, axis=V(a * 3, 1, 0.1), seg=8)
    deco(p, 'fire', fr)
    deco(p, 'bark', lg)
    ck = Shape().cyl(c + V(-0.05, 0, 0.88), 0.07, 0.06, axis=X, seg=16)
    sb(ck, c.x - 0.09, c.x - 0.01, c.y - 0.1, c.y + 0.1, z + 0.8, z + 0.84, 0.006)
    deco(p, 'oak', ck)
    fc = Shape().cyl(c + V(-0.083, 0, 0.88), 0.055, 0.006, axis=X, seg=16)
    cn = Shape()
    for a in (-0.32, 0.32):
        cn.cyl(c + V(-0.06, a, 0.87), 0.017, 0.12, seg=8)
        fr2 = c + V(-0.06, a, 0.8)
        ck2 = Shape().cyl(fr2 + Z * 0.01, 0.045, 0.02, seg=12)
        deco(p, 'brass', ck2)
    deco(p, 'white', fc)
    deco(p, 'white', cn)
    scr(p, c + V(-0.05, 0.18, 0.8), Z, True)
    stand(fl, c.x, c.y, z - 0.007)
    # an armchair by the fire, with the cat on it
    c = V(0.72, 0.98, z)
    g = at_(c) @ Matrix.Rotation(62 * D2R, 4, 'Z')
    f = Fine()
    f.px.box(V(-0.26, -0.24, 0), V(0.26, 0.24, 0.27), 0, g).box(V(-0.255, 0.12, 0.2), V(0.255, 0.235, 0.62), 0, g)

    def look(q):
        q.box(V(-0.24, -0.22, 0.05), V(0.24, 0.2, 0.2), 0.03, g)
        r = g.to_3x3().to_4x4()
        K.pillow(q, g @ V(0, -0.04, 0.22), (0.38, 0.38, 0.13), r, n=8)
        K.pillow(q, g @ V(0, 0.17, 0.42), (0.52, 0.52, 0.17), r @ Matrix.Rotation(78 * D2R, 4, 'X'), n=8)
        for s in (-1, 1):
            q.cyl(g @ V(s * 0.215, -0.03, 0.3), 0.05, 0.4, axis=g.to_3x3() @ Y, seg=12, bev=0.012)
            q.box(V(s * 0.215 - 0.04, -0.22, 0.08), V(s * 0.215 + 0.04, 0.17, 0.3), 0.012, g)
    f.look(look)
    a = part('armchair', 'chair', f)
    deco(a, 'oak_b', [q := Shape(), [q.cyl(g @ V(x, y, 0.03), 0.02, 0.06, seg=8) for x in (-0.2, 0.2) for y in (-0.18, 0.17)]][0])
    stand(fl, c.x, c.y, z - 0.007)
    k = g @ V(0, -0.055, 0.277)
    f = solid(k + V(-0.17, -0.17, 0), k + V(0.17, 0.17, 0.17), lambda q: critter(q, k, V(-0.5, -0.86, 0), 1.0))
    p = part('cat', 'cat', f)
    er, wh = Shape(), Shape()
    d = V(-0.5, -0.86, 0)
    n = V(0.86, -0.5, 0)
    for s in (-1, 1):
        er.cyl(k + d * 0.12 + n * s * 0.035 + Z * 0.165, 0.022, 0.045, r2=0.003, seg=6)
    er.tube([k - d * 0.15 + Z * 0.05, k - d * 0.12 + n * 0.12 + Z * 0.04, k + d * 0.05 + n * 0.14 + Z * 0.035], [0.028, 0.026, 0.016], seg=8)
    wh.blob(k + d * 0.18 + Z * 0.08, (0.03, 0.03, 0.022), seg=8, rings=5)
    deco(p, 'cat', er)
    deco(p, 'white', wh)
    scr(p, k + V(0.02, 0.03, 0.165), Z, True)
    anchor(a, k - Z * 0.007, Z)
    # a tall clock
    c = V(0.32, FY[1] - 0.29, z)
    f = solid(c + V(-0.16, -0.16, 0), c + V(0.16, 0.16, 0.95), lambda q: q.box(c + V(-0.15, -0.12, 0), c + V(0.15, 0.13, 0.24), 0.01).box(c + V(-0.1, -0.09, 0.2), c + V(0.1, 0.12, 0.64), 0.008).box(c + V(-0.145, -0.12, 0.62), c + V(0.145, 0.13, 0.89), 0.01).prism([c + V(-0.16, -0.13, 0.885), c + V(0.16, -0.13, 0.885), c + V(0.0, -0.13, 0.965)], Y * 0.26))
    p = part('tall_clock', 'oak_b', f)
    fc = Shape().cyl(c + V(0, -0.125, 0.755), 0.1, 0.012, axis=Y, seg=20)
    deco(p, 'white', fc)
    hd = Shape()
    bar(hd, c + V(0, -0.134, 0.755), c + V(0.0, -0.134, 0.835), 0.01, 0.004, side=X)
    bar(hd, c + V(0, -0.134, 0.755), c + V(0.045, -0.134, 0.73), 0.012, 0.004, side=X)
    deco(p, 'black', hd)
    pd = Shape().cyl(c + V(0.02, -0.096, 0.32), 0.04, 0.01, axis=Y, seg=14)
    bar(pd, c + V(0, -0.095, 0.6), c + V(0.018, -0.095, 0.34), 0.01, 0.006, side=X)
    deco(p, 'brass', pd)
    scr(p, c + V(0, 0.0, 0.965), Z, True)
    stand(fl, c.x, c.y, z - 0.007)
    # a window seat with cushions
    c = V(0.98, FY[0] + 0.3, z)
    f = solid(c + V(-0.45, -0.15, 0), c + V(0.45, 0.15, 0.28), lambda q: q.box(c + V(-0.45, -0.15, 0), c + V(0.45, 0.15, 0.22), 0.01))
    p = part('window_seat', 'paint', f)
    qu = Shape()
    K.pillow(qu, c + V(0, 0, 0.245), (0.9, 0.31, 0.09), n=8)
    deco(p, 'quilt_b', qu)
    for x, m, t in ((-0.33, 'quilt_c', 16), (0.34, 'rose_b', -14)):
        q = Shape()
        K.pillow(q, c + V(x, -0.07, 0.38), (0.22, 0.22, 0.09), Matrix.Rotation(t * D2R, 4, 'Y') @ Matrix.Rotation(72 * D2R, 4, 'X'), n=8)
        deco(p, m, q)
    scr(p, c + V(0.0, 0.0, 0.29), Z, True)
    stand(fl, c.x, c.y, z - 0.007)
    # the trapdoor to the cellar
    c = V(0.44, 0.25, FZ + 0.006)
    p = part('trapdoor', 'oak_b', bx(c.x - 0.24, c.x + 0.24, c.y - 0.24, c.y + 0.24, c.z, c.z + 0.135, 0.25), bev=0.01)
    ir = Shape()
    for y in (-0.15, 0.15):
        sb(ir, c.x - 0.245, c.x + 0.1, c.y + y - 0.02, c.y + y + 0.02, c.z + 0.133, c.z + 0.145, 0.003)
    K.torus(ir, c + V(0.15, 0, 0.145), 0.045, 0.01, seg=16, ring=5)
    deco(p, 'iron', ir)
    scr(p, c + V(-0.05, 0, 0.135), Z, True)
    stand(fl, c.x, c.y, FZ)
    # the stairs up, steep and narrow, between the two rooms
    c = V(-0.38, 1.37, z)
    f = Fine()
    n = 7
    rise = (U0 - 0.008 - z) / n
    for k in range(n):
        f.box(c + V(-0.36 + 0.09 * k, -0.17, 0), c + V(-0.36 + 0.09 * (k + 1) + 0.006, 0.17, rise * (k + 1)), 0.004)
    p = part('stairs', 'oak', f)
    rn = Shape()
    for k in range(n - 1):
        h = rise * (k + 1)
        sb(rn, c.x - 0.36 + 0.09 * k - 0.004, c.x - 0.36 + 0.09 * (k + 1), c.y - 0.1, c.y + 0.1, z + h, z + h + 0.006)
        sb(rn, c.x - 0.36 + 0.09 * k - 0.006, c.x - 0.36 + 0.09 * k, c.y - 0.1, c.y + 0.1, z + h - rise, z + h)
    decal(deco(p, 'rug', rn))
    stand(fl0 := FLOORS['down', 0], c.x - 0.1, c.y, FZ, 0.2)
    scr(p, c + V(0.225, 0.0, rise * n), Z, True)


# ===================================================================== upstairs =====================================================================
def bedroom():
    z = U1 + 0.007
    fl = FLOORS['up', 0]
    # Grandmother's bed, with somebody in it who isn't Grandmother
    c = V(-1.18, 0.5, z)
    f = Fine()
    f.px.box(c + V(-0.37, -0.62, 0), c + V(0.37, 0.62, 0.3), 0)
    f.look(lambda q: q.box(c + V(-0.35, -0.6, 0.1), c + V(0.35, 0.6, 0.18), 0.01))
    b = part('bed', 'oak_b', f)
    br = Shape()
    for y, h in ((-0.62, 0.42), (0.62, 0.64)):
        for x in (-0.36, 0.36):
            br.cyl(c + V(x, y, h / 2), 0.02, h, seg=8).blob(c + V(x, y, h + 0.02), (0.034,) * 3, seg=8, rings=6)
        br.tube([c + V(-0.36, y, h - 0.04), c + V(-0.18, y, h + 0.03), c + V(0.18, y, h + 0.03), c + V(0.36, y, h - 0.04)], [0.016] * 4, seg=6)
        br.tube([c + V(-0.36, y, 0.24), c + V(0.36, y, 0.24)], [0.013] * 2, seg=6)
        for k in range(1, 6):
            x = -0.36 + 0.12 * k
            br.tube([c + V(x, y, 0.24), c + V(x, y, h + (0.02 if abs(x) < 0.2 else -0.02))], [0.009] * 2, seg=5)
    deco(b, 'brass', br)
    deco(b, 'linen', Shape().box(c + V(-0.335, -0.59, 0.17), c + V(0.335, 0.59, 0.295), 0.025))
    pw = Shape()
    K.pillow(pw, c + V(0, 0.44, 0.35), (0.6, 0.3, 0.17), Matrix.Rotation(14 * D2R, 4, 'X'), n=8)
    deco(b, 'white', pw)
    stand(fl, c.x, c.y, z - 0.007)
    f = Fine()
    f.px.box(c + V(-0.36, -0.6, 0.306), c + V(0.36, 0.3, 0.52), 0)

    def cover(u, v):
        x, y = -0.42 + 0.84 * u, -0.6 + 0.8 * v
        e = max(0, abs(x) - 0.33) / 0.09
        hump = 0.15 * math.exp(-((x - 0.03 * math.sin(v * 5)) / 0.19) ** 2) * soft(v / 0.2) * (0.72 + 0.28 * soft((v - 0.45) / 0.3))
        return c + V(max(-0.365, min(0.365, x)), y, 0.35 + hump - 0.14 * e + 0.004 * math.sin(x * 40) * math.sin(y * 40))
    nu, nv = 14, 14
    f.look(lambda q: K.sheet(q, [[cover(a / nu, d / nv) for d in range(nv + 1)] for a in range(nu + 1)], 0.02))
    w = part('wolf', 'quilt', f)
    pt = {m: Shape() for m in ('quilt_b', 'quilt_c', 'rose_b')}
    N, M = 7, 7
    for a in range(N):
        for d in range(M):
            if (a + d) % 2 == 0:
                m = ('quilt_b', 'quilt_c', 'rose_b')[(a * 2 + d) % 3]

                def srf(u, v):
                    p = cover(u, v)
                    n = (cover(u + 0.01, v) - cover(u - 0.01, v)).cross(cover(u, v + 0.01) - cover(u, v - 0.01)).normalized()
                    return p, n
                K.skin(pt[m], srf, (a / N + 0.012, (a + 1) / N - 0.012), (d / M + 0.012, (d + 1) / M - 0.012), (2, 2), 0.005)
    for m, q in pt.items():
        decal(deco(w, m, q))
    h = c + V(0.0, 0.33, 0.5)
    wf, wb, bk = Shape(), Shape(), Shape()
    K.blend(wf, [(h, (0.12, 0.12, 0.11)), (h + V(0, -0.12, -0.015), (0.065, 0.12, 0.05)), (h + V(-0.06, 0.0, -0.05), (0.07, 0.07, 0.06)), (h + V(0.06, 0, -0.05), (0.07, 0.07, 0.06))], 0.035)
    for s in (-1, 1):
        wf.cyl(h + V(s * 0.09, 0.05, 0.13), 0.042, 0.13, axis=V(s * 0.35, 0.1, 1), r2=0.004, seg=8)
        wf.blob(h + V(s * 0.15, -0.21, -0.02), (0.045, 0.06, 0.035), seg=10, rings=6)
        wb.blob(h + V(s * 0.04, -0.075, 0.062), (0.024, 0.016, 0.024), seg=8, rings=6)
        bk.blob(h + V(s * 0.038, -0.09, 0.067), (0.011, 0.008, 0.013), seg=6, rings=5)
        for k in (-1, 0, 1):
            bk.cyl(h + V(s * 0.15 + k * 0.02, -0.268, -0.025), 0.006, 0.025, axis=-Y, r2=0.001, seg=5)
        for k in range(3):
            wb.cyl(h + V(s * 0.043, -0.13 - 0.032 * k, -0.045), 0.007, 0.026, axis=-Z, r2=0.001, seg=5)
    bk.blob(h + V(0, -0.235, 0.0), (0.026, 0.02, 0.02), seg=8, rings=6)
    deco(w, 'wolf', wf)
    deco(w, 'white', wb)
    deco(w, 'black', bk)
    nc = Shape().blob(h + V(0, 0.055, 0.05), (0.125, 0.1, 0.105), seg=14, rings=8)
    for k in range(16):
        a = (-100 + 200 * k / 15) * D2R
        nc.blob(h + V(0.125 * math.sin(a), 0.0, 0.03 + 0.115 * math.cos(a)), (0.026, 0.02, 0.026), seg=6, rings=4)
    deco(w, 'linen', nc)
    gs = Shape()
    for s in (-1, 1):
        K.torus(gs, h + V(s * 0.043, -0.115, 0.05), 0.034, 0.005, axis=V(0, -1, 0.35), seg=14, ring=5)
    deco(w, 'brass', gs)
    scr(w, c + V(0.0, -0.12, 0.525), Z, True)
    anchor(b, c + V(0.0, -0.12, 0.3), Z)
    # her slippers and a rag rug
    rg = Shape()
    for k, m in enumerate(('quilt_b', 'linen', 'quilt_c')):
        r = Shape().cyl(V(-0.42, 0.55, z - 0.006 + 0.003 * k), 0.3 - 0.085 * k, 0.012, seg=24)
        decal(deco(fl, m, r))
    rg.bm.free()
    sl = Shape()
    for s in (-1, 1):
        sl.blob(V(-0.68, 0.18 + s * 0.055, z + 0.03), (0.08, 0.04, 0.03), seg=10, rings=6)
    deco(fl, 'rose', sl)
    scr(fl, V(-0.42, 0.55, z), Z)
    fl = FLOORS['up', 1]
    # the wardrobe, and who's inside
    c = V(0.62, YM + 0.12, z)
    W, D, H = 0.3, 0.2, 0.92
    f = Fine()
    for lo, hi in (((-W, -D, 0), (W, D, 0.135)), ((-W, -D, H - 0.06), (W, D, H)), ((-W, -D, 0.1), (-W + 0.05, D, H - 0.03)), ((W - 0.05, -D, 0.1), (W, D, H - 0.03)), ((-W + 0.03, D - 0.05, 0.1), (W - 0.03, D, H - 0.03))):
        f.box(c + V(*lo), c + V(*hi), 0.008)
    w = part('wardrobe', 'oak', f)
    cr = Shape()
    sb(cr, c.x - W - 0.035, c.x + W + 0.035, c.y - D - 0.03, c.y + D, z + H, z + H + 0.05, 0.014)
    deco(w, 'oak_b', cr)
    hb = Shape().cyl(c + V(0.12, 0.02, H + 0.11), 0.13, 0.12, seg=18, bev=0.01)
    deco(w, 'rose_b', hb)
    scr(w, c + V(-0.14, 0, H + 0.05), Z, True)
    stand(fl, c.x, c.y, z - 0.007)
    g = K.figure(B, 'grandmother', 'granny', c + V(0, -0.04, 0.142), 0.66, arms=((-0.075, -0.13, 0.43), (0.075, -0.13, 0.43)), half=(0.17, 0.155), legs='white')
    k = 0.66 / 0.72
    o = c + V(0, -0.04, 0.142)
    sk = Shape().lathe([(0.15 * k, 0.0), (0.135 * k, 0.12 * k), (0.105 * k, 0.32 * k), (0.1 * k, 0.4 * k)], o, seg=14)
    deco(g, 'granny', sk)
    deco(g, 'linen', Shape().blob(o + V(0, -0.075, 0.24) * k, (0.09, 0.05, 0.17), seg=12, rings=8))
    hr = Shape().blob(o + V(0, 0.018, 0.655) * k, (0.082, 0.078, 0.072), seg=14, rings=8).blob(o + V(0, 0.03, 0.75) * k, (0.042, 0.042, 0.036), seg=10, rings=6)
    deco(g, 'grey', hr)
    gs = Shape()
    for s in (-1, 1):
        K.torus(gs, o + V(s * 0.032, -0.088, 0.632) * k, 0.024, 0.004, axis=Y, seg=12, ring=4)
    deco(g, 'brass', gs)
    hg = Shape().box(o + V(-0.09, -0.155, 0.2), o + V(0.09, -0.075, 0.34), 0.014)
    K.torus(hg, o + V(0, -0.115, 0.34), 0.05, 0.008, axis=Y, seg=12, ring=4, a0=0, a1=180)
    deco(g, 'jam_c', hg)
    scr(g, o + V(0, -0.156, 0.27), -Y, True)
    dr = part('wardrobe_doors', 'oak', bx(c.x - W, c.x + W, c.y - D - 0.155, c.y - D - 0.008, z + 0.05, z + H - 0.02, 0.3), bev=0.01)
    pn, kn = Shape(), Shape()
    y = c.y - D - 0.155
    for s in (-1, 1):
        for h0, h1 in ((0.1, 0.42), (0.47, 0.84)):
            sb(pn, c.x + s * 0.15 - 0.11, c.x + s * 0.15 + 0.11, y - 0.012, y + 0.01, z + h0, z + h1, 0.005)
        kn.blob(V(c.x + s * 0.025, y - 0.02, z + 0.45), (0.016,) * 3, seg=8, rings=5)
    deco(dr, 'paint', pn)
    deco(dr, 'brass', kn)
    decal(deco(dr, 'black', sb(Shape(), c.x - 0.004, c.x + 0.004, y - 0.003, y + 0.01, z + 0.06, z + H - 0.03)))
    scr(dr, V(c.x + 0.15, y - 0.012, z + 0.26), -Y, True)
    scr(dr, V(c.x - 0.15, y - 0.012, z + 0.66), -Y, min_cx=0.3)
    # a rocking chair with her knitting, and a chest of blankets
    c = V(1.24, 0.12, z)
    chair(c, -40, fl, 0.15, 'paint', 'rocking_chair', 'quilt_c')
    ch = obj('rocking_chair')
    rk = Shape()
    g = at_(c) @ Matrix.Rotation(-40 * D2R, 4, 'Z')
    for a in (-1, 1):
        rk.tube([g @ V(a * 0.13, -0.24, 0.05), g @ V(a * 0.13, -0.1, 0.012), g @ V(a * 0.13, 0.1, 0.012), g @ V(a * 0.13, 0.26, 0.06)], [0.012] * 4, seg=6)
    deco(ch, 'oak', rk)
    c = V(1.22, 0.98, z)
    f = solid(c + V(-0.2, -0.3, 0), c + V(0.2, 0.3, 0.28), lambda q: q.box(c + V(-0.19, -0.29, 0), c + V(0.19, 0.29, 0.2), 0.01).box(c + V(-0.205, -0.305, 0.205), c + V(0.205, 0.305, 0.28), 0.014))
    p = part('blanket_chest', 'paint_b', f, 0.1)
    wl, nd = Shape(), Shape()
    for x, y, r, m in ((-0.08, 0.17, 0.06, 0), (0.07, 0.2, 0.05, 0)):
        wl.blob(c + V(x, y, 0.28 + r * 0.9), (r, r, r), seg=10, rings=7)
        K.torus(wl, c + V(x, y, 0.28 + r * 0.9), r * 0.9, 0.012, axis=V(1, 0.6, 0.4), seg=12, ring=4)
    for s in (-1, 1):
        nd.tube([c + V(-0.12, 0.17 + s * 0.03, 0.42), c + V(0.02, 0.17 - s * 0.06, 0.3)], [0.005, 0.004], seg=5)
    deco(p, 'rose', wl)
    deco(p, 'steel', nd)
    scr(p, c + V(0, -0.1, 0.28), Z, True, 0.1)
    stand(fl, c.x, c.y, z - 0.007, 0.1)


# ===================================================================== the garden =====================================================================
def ground(x, y):
    return QUADS['turf', int(x > XS), int(y > YS)]


def plant(p, x, y, mc=0.0):
    """The turf's hidden screw under something in the garden."""
    anchor(ground(x, y), V(x, y, GT), Z, mc)
    return p


G = GT + 0.006                               # what stands on the grass stands here


def fence():
    def panel(p0, p1, n, screws):
        ex = (p1 - p0).normalized()
        ln = (p1 - p0).length
        fr = frame(p0, ex, Z, n)
        f = Fine()
        f.px.box(V(0, 0, -0.05), V(ln, 0.42, 0.05), 0, fr)
        f.look(lambda q: [q.box(V(0, z, -0.03), V(ln, z + 0.05, 0.0), 0, fr) for z in (0.1, 0.27)])
        k = round(ln / 0.135)
        for a in range(k):
            x = ln * (a + 0.5) / k
            f.look(lambda q: q.prism([fr @ V(x + c, d, 0.0) for c, d in ((-0.04, 0.02), (0.04, 0.02), (0.04, 0.36), (0, 0.42), (-0.04, 0.36))], n * 0.024))  # noqa: B023
        for a in (0.045, ln - 0.045):
            f.look(lambda q: q.box(V(a - 0.035, 0, -0.045), V(a + 0.035, 0.44, 0.03), 0.006, fr))  # noqa: B023
        p = part('fence', 'picket', f)
        for i, x in enumerate(screws):
            scr(p, fr @ V(x, 0.2, 0.05), n, i == 0, 0.35 * (i > 0))
        return p
    y = TY0 + 0.2
    panel(V(-3.6, y, G), V(-2.08, y, G), -Y, (0.42, 1.1))
    panel(V(-2.06, y, G), V(-0.6, y, G), -Y, (0.6, 1.15))
    panel(V(0.5, y, G), V(2.03, y, G), -Y, (0.4, 0.94))
    panel(V(2.05, y, G), V(3.6, y, G), -Y, (0.5, 1.15))
    panel(V(-3.6, -2.1, G), V(-3.6, y + 0.08, G), -X, (0.45,))
    panel(V(3.6, y + 0.08, G), V(3.6, -1.9, G), X, (0.6,))
    # the gate, with a heart in it, and an arch of roses over it
    c = V(path_x(y), y, G)
    f = Fine()
    f.px.box(c + V(-0.36, -0.05, 0), c + V(0.36, 0.05, 0.5), 0)
    top_ = lambda x: 0.36 + 0.12 * (x / 0.33) ** 2  # noqa: E731
    f.look(lambda q: [q.box(c + V(x - 0.032, -0.024, 0.03), c + V(x + 0.032, 0.0, top_(x)), 0.005) for x in (-0.31, -0.207, -0.103, 0, 0.103, 0.207, 0.31)])
    f.look(lambda q: [q.box(c + V(-0.35, 0, z), c + V(0.35, 0.025, z + 0.05), 0.004) for z in (0.08, 0.27)])
    p = part('gate', 'paint', f)
    scr(p, c + V(0.0, -0.05, 0.2), -Y, True)
    f = Fine()
    for s in (-1, 1):
        f.px.box(c + V(s * 0.46 - 0.07, -0.13, 0), c + V(s * 0.46 + 0.07, 0.2, 1.0), 0)
    f.px.box(c + V(-0.53, -0.13, 0.95), c + V(0.53, 0.2, 1.3), 0)
    ac = lambda t, d: V((0.44 + d) * math.cos(t), 0, 0.9 + (0.36 + d) * math.sin(t))  # noqa: E731

    def arch(q):
        for y0 in (-0.12, 0.15):
            for d in (0.0, 0.06):
                q.tube([c + V(0.44 + d, y0, 0), c + V(0.44 + d, y0, 0.5)] + [c + ac(math.pi * k / 10, d) + Y * y0 for k in range(11)] + [c + V(-0.44 - d, y0, 0.5), c + V(-0.44 - d, y0, 0)], [0.014] * 15, seg=5)
        for s in (-1, 1):
            for k in range(6):
                q.tube([c + V(s * 0.47, -0.12, 0.08 + 0.15 * k), c + V(s * 0.47, 0.15, 0.08 + 0.15 * k)], [0.01] * 2, seg=4)
        for k in range(1, 9):
            q.tube([c + ac(math.pi * k / 9, 0.03) + Y * y0 for y0 in (-0.12, 0.15)], [0.01] * 2, seg=4)
    f.look(arch)
    p = part('rose_arch', 'picket', f)

    def over(u, v):
        t = v * math.pi
        if t < 0.35 or t > math.pi - 0.35:
            s = 1 if t < 1 else -1
            h = (t if s > 0 else math.pi - t) / 0.35 * 1.02
            return c + V(s * 0.53, u, h), X * s
        t = (t - 0.35) / (math.pi - 0.7) * math.pi
        return c + ac(t, 0.08) + Y * u, V(math.cos(t), 0, math.sin(t))
    K.climber(B, p, over, [(-0.08, 0.02, 0.7, 0.3), (0.1, 0.98, 0.3, 0.3), (0.02, 0.3, 0.8, 0.35)], ('leaf', 'leaf_b'), ('blossom_b', 'rose_b'), count=62, size=0.06, rng=RND, bloom=0.042, share=0.3)
    scr(p, c + V(-0.46, -0.13, 0.62), -Y, True)
    scr(p, c + V(0.46, -0.13, 0.62), -Y, min_cx=0.3)


def red_riding_hood():
    def dress(p, k):
        S = lambda x, y, z: V(x, y, z) * k  # noqa: E731
        sk = Shape().lathe([(0.17 * k, 0.17 * k), (0.12 * k, 0.32 * k), (0.1 * k, 0.4 * k)], V(0, 0, 0), seg=16)
        deco(p, 'dress', sk)
        deco(p, 'white', Shape().blob(S(0, -0.09, 0.28), (0.08 * k, 0.045 * k, 0.12 * k), seg=12, rings=8))
        cp = Shape()
        # the cape: open in front, wide at the bottom, and the hood round her head
        N, M = 16, 6
        cape = lambda u, v: V(math.sin(u) * (0.115 + 0.115 * v + 0.012 * v * math.sin(u * 9)), 0.01 + math.cos(u) * (0.105 + 0.12 * v), 0.545 - 0.4 * v) * k  # noqa: E731
        K.sheet(cp, [[cape((-2.35 + 4.7 * a / N) * (1 - 0.1 * b / M), b / M) for b in range(M + 1)] for a in range(N + 1)], 0.012)
        hood = lambda a, b: V(math.sin(a) * 0.112 * math.sin(b), 0.012 + math.cos(b) * -0.115 * 0.75, 0.632 + math.cos(a) * 0.118 * math.sin(b)) * k  # noqa: E731
        K.sheet(cp, [[hood(2 * math.pi * a / 16, 1.15 + 1.8 * b / 6) for b in range(7)] for a in range(17)], 0.016)
        cp.cyl(S(0, 0.1, 0.72), 0.035 * k, 0.09 * k, axis=V(0, 0.7, 1), r2=0.004, seg=8)
        deco(p, 'hood', cp)
        hr = Shape()
        for s in (-1, 1):
            hr.blob(S(s * 0.05, -0.052, 0.69), (0.045 * k, 0.034 * k, 0.03 * k), seg=8, rings=6)
            hr.tube([S(s * 0.075, -0.06, 0.6), S(s * 0.09, -0.095, 0.53), S(s * 0.085, -0.115, 0.45)], [0.022 * k, 0.024 * k, 0.008 * k], seg=7)
        deco(p, 'hair', hr)
        bk = Shape().lathe([(0.05 * k, 0), (0.075 * k, 0.03 * k), (0.085 * k, 0.09 * k), (0.075 * k, 0.09 * k), (0.06 * k, 0.03 * k)], S(0.21, -0.1, 0.24), seg=14)
        K.torus(bk, S(0.21, -0.1, 0.33), 0.075 * k, 0.009 * k, axis=X, seg=14, ring=5, a0=0, a1=180)
        deco(p, 'wicker', bk)
        cl = Shape()
        K.pillow(cl, S(0.21, -0.1, 0.33), (0.15 * k, 0.15 * k, 0.05 * k), n=6)
        deco(p, 'quilt_b', cl)
        bo = Shape().cyl(S(0.235, -0.08, 0.37), 0.017 * k, 0.13 * k, axis=V(0.3, 0.1, 1), seg=8).cyl(S(0.258, -0.072, 0.447), 0.009 * k, 0.05 * k, axis=V(0.3, 0.1, 1), seg=8)
        deco(p, 'cabbage', bo)
    y = -2.3
    p = K.person(B, 'red_riding_hood', 'dress', V(path_x(y), y, G + 0.04), 0.68, dress, 18, 'white', ((-0.17, -0.12, 0.44), (0.21, -0.1, 0.42)), top=0.75)
    # her anchor is in the path
    anchor(QUADS['turf', 0, 0], V(path_x(y), y, GT + 0.034), Z)
    return p


def bed_frame(name, c, hx, hy, mc=0.0):
    f = solid(c + V(-hx, -hy, 0), c + V(hx, hy, 0.15), lambda q: [q.box(c + V(-hx, y - 0.025, 0), c + V(hx, y + 0.025, 0.16), 0.008) for y in (-hy + 0.025, hy - 0.025)] + [q.box(c + V(x - 0.025, -hy + 0.03, 0), c + V(x + 0.025, hy - 0.03, 0.15), 0.008) for x in (-hx + 0.025, hx - 0.025)])
    p = part(name, 'oak', f, mc)
    e = Shape()
    N, M = 9, 6
    K.sheet(e, [[c + V(-hx + 0.04 + (2 * hx - 0.08) * a / N, -hy + 0.04 + (2 * hy - 0.08) * b / M, 0.125 + 0.02 * math.sin(b * 2.2) + RND.uniform(-0.01, 0.01)) for b in range(M + 1)] for a in range(N + 1)], 0.03)
    deco(p, 'soil_b', e)
    plant(p, c.x, c.y, mc)
    return p


def cabbage(sh, sb_, o, r):
    sh.blob(o + Z * r * 0.7, (r * 0.62, r * 0.62, r * 0.6), seg=8, rings=6)
    for k in range(7):
        a = k * 0.9 + 0.3
        d = V(math.cos(a), math.sin(a), 0)
        n = V(-d.y, d.x, 0)
        q = sb_ if k % 2 else sh
        b = [o + d * r * 0.3 + Z * 0.01, o + d * r * 0.95 + n * r * 0.55 + Z * r * 0.55, o + d * r * 1.25 + Z * r * 0.75, o + d * r * 0.95 - n * r * 0.55 + Z * r * 0.55]
        v = [q.bm.verts.new(w) for w in b]
        q.bm.faces.new(v)
        v = [q.bm.verts.new(w - d * 0.008 - Z * 0.008) for w in reversed(b)]
        q.bm.faces.new(v)


def vegetables():
    c = V(-2.3, -2.5, G)
    p = bed_frame('cabbage_bed', c, 0.6, 0.4)
    a, b, ct, tp = Shape(), Shape(), Shape(), Shape()
    for x in (-0.42, -0.14, 0.14, 0.42):
        if abs(x) > 0.2:
            cabbage(a, b, c + V(x, -0.2, 0.14), 0.1)
        else:
            cabbage(a, b, c + V(x, -0.25, 0.14), 0.085)
    deco(p, 'cabbage', a)
    deco(p, 'grass_b', b)
    for x in (-0.48, -0.32, -0.16, 0.16, 0.32, 0.48):
        o = c + V(x, 0.24, 0.15)
        ct.cyl(o, 0.032, 0.05, r2=0.02, seg=8)
        K.tufts(tp, [o + Z * 0.02], RND, (0.12, 0.2), 6, 0.012, 0.015)
    deco(p, 'carrot', ct)
    decal(deco(p, 'leaf_b', tp))
    scr(p, c + V(0.0, 0.1, 0.16), Z, True)
    c = V(-1.12, -2.5, G)
    p = bed_frame('pumpkin_bed', c, 0.45, 0.4, 0.0)
    lf = Shape()
    st = Shape().tube([c + V(-0.38, 0.28, 0.17), c + V(-0.1, 0.33, 0.19), c + V(0.2, 0.26, 0.17), c + V(0.38, 0.1, 0.18), c + V(0.36, -0.2, 0.17)], [0.012] * 5, seg=5)
    for x, y in ((-0.34, 0.28), (-0.12, 0.32), (0.14, 0.3), (0.36, 0.16), (0.37, -0.1), (0.33, -0.28), (-0.35, -0.3), (-0.37, -0.05)):
        o = c + V(x, y, 0.23 + RND.uniform(-0.02, 0.03))
        for k in range(5):
            t = k * 2 * math.pi / 5 + x * 9
            d = V(math.cos(t), math.sin(t), -0.12)
            K.leaf(lf, o + d * 0.045, d * 0.05, V(-d.y, d.x, 0) * 0.035, 0.015, Z)
    deco(p, 'grass_b', st)
    decal(deco(p, 'leaf', lf))
    f = Fine()
    k = c + V(-0.02, 0.0, 0.158)
    f.px.box(k + V(-0.24, -0.24, 0), k + V(0.24, 0.24, 0.36), 0)
    f.look(lambda q: [q.blob(k + V(0.095 * math.cos(a), 0.095 * math.sin(a), 0.17), (0.155, 0.155, 0.18), seg=9, rings=7) for a in (2 * math.pi * j / 8 for j in range(8))])
    m = part('pumpkin', 'pumpkin', f)
    deco(m, 'leaf', Shape().tube([k + Z * 0.3, k + V(0.01, 0, 0.38), k + V(0.05, 0.02, 0.43)], [0.035, 0.022, 0.026], seg=7))
    scr(m, k + V(-0.0, -0.09, 0.352), Z, True)
    anchor(p, k - Z * 0.008, Z)
    # the scarecrow, with a crow that isn't scared at all
    c = V(-1.7, -1.72, G)
    f = Fine()
    f.px.box(c + V(-0.17, -0.165, 0), c + V(0.17, 0.165, 0.8), 0)
    f.look(lambda q: K.sheet(q, [[c + V(math.sin(t) * (0.1 + 0.05 * v + 0.012 * v * math.sin(5 * t)), math.cos(t) * (0.075 + 0.045 * v), 0.55 - 0.28 * v) for v in (0, 0.35, 0.7, 1)] for t in (2 * math.pi * k / 14 for k in range(15))], 0.014))
    f.look(lambda q: q.tube([c + V(-0.3, 0, 0.5), c + V(0.3, 0, 0.5)], [0.05, 0.05], seg=9))
    p = part('scarecrow', 'shirt', f)
    deco(p, 'oak_b', Shape().cyl(c + V(0, 0, 0.3), 0.022, 0.6, seg=7).tube([c + V(-0.38, 0, 0.5), c + V(0.38, 0, 0.5)], [0.014] * 2, seg=6))
    deco(p, 'linen', Shape().blob(c + V(0, 0, 0.645), (0.085, 0.08, 0.092), seg=12, rings=8))
    st = Shape()
    for s in (-1, 1):
        for k in range(6):
            a = RND.uniform(-0.9, 0.9)
            bar(st, c + V(s * 0.29, 0, 0.5), c + V(s * 0.39, 0.05 * math.sin(k * 2), 0.5 + 0.08 * a), 0.01)
    for k in range(12):
        t = k * 0.52
        bar(st, c + V(0.07 * math.sin(t), 0.065 * math.cos(t), 0.69), c + V(0.12 * math.sin(t), 0.11 * math.cos(t), 0.6), 0.012)
    deco(p, 'straw', st)
    ht = Shape().cyl(c + Z * 0.712, 0.16, 0.014, seg=16).cyl(c + Z * 0.765, 0.088, 0.1, r2=0.075, seg=14)
    deco(p, 'denim', ht)
    bk = Shape()
    for s in (-1, 1):
        bk.blob(c + V(s * 0.03, -0.074, 0.665), (0.01, 0.007, 0.013), seg=6, rings=4)
    o = c + V(0.27, 0, 0.555)
    K.blend(bk, [(o + Z * 0.05, (0.05, 0.065, 0.05)), (o + V(-0.01, -0.05, 0.11), (0.036, 0.036, 0.036)), (o + V(0.01, 0.09, 0.03), (0.022, 0.06, 0.015))], 0.025)
    deco(p, 'black', bk)
    deco(p, 'carrot', Shape().cyl(o + V(-0.012, -0.098, 0.108), 0.012, 0.045, axis=-Y, r2=0.002, seg=6).cyl(c + V(0, -0.1, 0.64), 0.016, 0.06, axis=-Y, r2=0.003, seg=7))
    scr(p, c + Z * 0.818, Z, True)
    plant(p, c.x, c.y)


def borders():
    for nm, x0, x1 in (('flower_border', -1.92, -0.92), ('flower_border', 0.72, 1.72)):
        c = V((x0 + x1) / 2, -1.15, G)
        hx, hy = (x1 - x0) / 2, 0.27
        f = Fine()
        f.px.box(c + V(-hx, -hy, 0), c + V(hx, hy, 0.13), 0)
        f.look(lambda q: K.pillow(q, c + Z * 0.05, (2 * hx, 2 * hy, 0.16), n=9))
        p = part(nm, 'soil_b', f)
        ed = Shape()
        for k in range(9):
            r = RND.uniform(0.055, 0.075)
            ed.blob(c + V(-hx + 0.06 + (2 * hx - 0.12) * k / 8, -hy + 0.01 + 0.02 * math.sin(k * 2.1), 0.04), (r, r * 0.8, r * 0.8), seg=7, rings=5)
        deco(p, 'rock_b', ed)
        lf, st = Shape(), Shape()
        fl = {m: Shape() for m in ('bloom_a', 'bloom_b', 'rose_b', 'white', 'bloom_c')}
        xs = 1 if x0 < 0 else -1
        # foxgloves and hollyhocks at the back, daisies and marigolds in front
        for x, m, h in ((-0.42, 'bloom_a', 0.5), (-0.3, 'rose_b', 0.42), (0.44, 'bloom_a', 0.42), (0.33, 'white', 0.34)):
            o = c + V(x * xs, 0.16, 0.1)
            st.tube([o, o + Z * h], [0.01, 0.005], seg=4)
            for k in range(8):
                t = k * 2.4
                z = h * (0.42 + 0.075 * k)
                r = 0.034 * (1 - 0.075 * k)
                fl[m].cyl(o + V(0.03 * math.cos(t), 0.03 * math.sin(t), z), r * 0.5, 0.045, axis=V(math.cos(t), math.sin(t), -0.6), r2=r, seg=6)
            for k in range(6):
                t = k * 1.05
                d = V(math.cos(t), math.sin(t), 0.25)
                K.leaf(lf, o + d * 0.07 + Z * 0.02, d * 0.075, V(-d.y, d.x, 0) * 0.03, 0.01, Z)
        for _ in range(17):
            o = c + V(RND.uniform(-hx + 0.08, hx - 0.08), RND.uniform(-0.16, 0.1), 0.11)
            if abs(o.x - c.x) < 0.17 and o.y < c.y + 0.12:
                continue
            m = RND.choice(('bloom_b', 'white', 'bloom_c', 'rose_b'))
            h = RND.uniform(0.07, 0.14)
            for k in range(4):
                t = k * 1.6 + o.x * 7
                d = V(math.cos(t), math.sin(t), 0.5)
                K.leaf(lf, o + d * 0.045, d * 0.05, V(-d.y, d.x, 0) * 0.02, 0.008, Z)
            fl[m].cyl(o + Z * h, 0.036, 0.022, r2=0.042, seg=7)
            fl['bloom_b' if m != 'bloom_b' else 'bloom_c'].blob(o + Z * (h + 0.012), (0.015, 0.015, 0.01), seg=5, rings=3)
        deco(p, 'grass_b', st)
        decal(deco(p, 'leaf', lf))
        for m, s in fl.items():
            if s.bm.faces:
                deco(p, m, s)
        scr(p, c + V(0, -0.1, 0.132), Z, True)
        plant(p, c.x, c.y - 0.05)


def tea_table():
    c = V(1.85, -2.3, G)
    f = solid(c + V(-0.36, -0.36, 0), c + V(0.36, 0.36, 0.44), lambda q: q.cyl(c + Z * 0.42, 0.4, 0.035, seg=24, bev=0.008).lathe([(0.03, 0.06), (0.045, 0.14), (0.028, 0.25), (0.05, 0.4)], c, seg=10))
    f.look(lambda q: [q.tube([c + Z * 0.12, c + V(0.14 * math.cos(a), 0.14 * math.sin(a), 0.07), c + V(0.24 * math.cos(a), 0.24 * math.sin(a), 0.015)], [0.03, 0.022, 0.018], seg=6) for a in (0.5, 2.6, 4.7)])
    t = part('tea_table', 'picket', f)
    cl = Shape()
    N, M = 32, 5

    def cloth(a, b):
        q = 2 * math.pi * a / N
        r = 0.41 * min(1, b / 3.0) + 0.012 * max(0, b - 3)
        return c + V(math.cos(q) * r * (1 + 0.03 * max(0, b - 3) * math.sin(q * 8)), math.sin(q) * r * (1 + 0.03 * max(0, b - 3) * math.sin(q * 8)), 0.444 - (0.075 + 0.015 * math.sin(q * 8)) * max(0, b - 3))
    K.sheet(cl, [[cloth(a, b) for b in (0.02, 1.5, 3, 4, 5)] for a in range(N + 1)], 0.008)
    deco(t, 'quilt_c', cl)
    cu, sc = Shape(), Shape()
    for a in (-0.27, 0.27):
        o = c + V(a, -0.12, 0.45)
        sc.cyl(o + Z * 0.004, 0.06, 0.01, seg=14)
        cu.lathe([(0.02, 0.01), (0.04, 0.03), (0.045, 0.065), (0.038, 0.065), (0.03, 0.03)], o, seg=12)
        K.torus(cu, o + V(0.05, 0, 0.04), 0.018, 0.005, axis=Y, seg=10, ring=4)
    deco(t, 'white', sc)
    deco(t, 'china', cu)
    plant(t, c.x, c.y)
    scr(t, c + V(0.0, -0.26, 0.455), Z, min_cx=0.4)
    # a cake for Grandmother
    k = c + V(0.0, 0.08, 0.455)
    f = solid(k + V(-0.17, -0.17, 0), k + V(0.17, 0.17, 0.2), lambda q: q.cyl(k + Z * 0.075, 0.13, 0.11, seg=20, bev=0.006))
    p = part('cake', 'bread', f)
    ic = Shape().cyl(k + Z * 0.145, 0.137, 0.035, seg=20, bev=0.01)
    for j in range(10):
        a = 2 * math.pi * j / 10
        ic.blob(k + V(0.132 * math.cos(a), 0.132 * math.sin(a), 0.115 + 0.012 * (j % 3)), (0.022, 0.022, 0.035), seg=6, rings=5)
    deco(p, 'blossom', ic)
    deco(p, 'white', Shape().cyl(k + Z * 0.01, 0.18, 0.014, seg=20))
    ch = Shape()
    for j in range(7):
        a = 2 * math.pi * j / 7
        ch.blob(k + V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.18), (0.022, 0.022, 0.022), seg=7, rings=5)
    deco(p, 'cap', ch)
    scr(p, k + Z * 0.164, Z, True)
    anchor(t, k - Z * 0.004, Z)
    for x, y, a in ((1.13, -2.3, 98), (2.55, -2.42, -80)):
        chair(V(x, y, G), a, ground(x, y), 0.0, 'paint', 'garden_chair', 'rose_b')


def blossom_tree():
    c = V(2.9, -1.35, G)
    f = Fine()
    f.px.box(c + V(-0.19, -0.19, 0), c + V(0.19, 0.19, 1.2), 0).box(c + V(-0.22, -0.22, 1.15), c + V(0.22, 0.22, 1.7), 0)

    def trunk(q):
        q.tube([c + V(0, 0, 0), c + V(-0.03, 0.02, 0.3), c + V(0.03, 0, 0.75), c + V(-0.01, 0, 1.25)], [0.17, 0.115, 0.1, 0.09], seg=10)
        for a in range(5):
            t = a * 1.26 + 0.4
            q.tube([c + V(0.05 * math.cos(t), 0.05 * math.sin(t), 0.16), c + V(0.17 * math.cos(t), 0.17 * math.sin(t), 0.04), c + V(0.27 * math.cos(t), 0.27 * math.sin(t), -0.02)], [0.07, 0.045, 0.02], seg=6)
        for d in (V(-0.45, -0.2, 0.62), V(0.42, -0.22, 0.6), V(0.35, 0.3, 0.7), V(-0.4, 0.28, 0.66), V(0, 0.0, 0.8)):
            q.tube([c + V(-0.01, 0, 1.12), c + V(0, 0, 1.2) + d * 0.5 + Z * -0.02, c + V(0, 0, 1.2) + d], [0.075, 0.05, 0.02], seg=6)
    f.look(trunk)
    t = part('tree_trunk', 'bark', f)
    scr(t, c + V(0.1, 0, 0.62) + V(0.09, 0, 0), X, True)
    plant(t, c.x, c.y)
    # a bird box on the trunk
    bb = Shape().box(c + V(-0.07, -0.21, 0.78), c + V(0.07, -0.09, 0.95), 0.006)
    deco(t, 'paint', bb)
    deco(t, 'cap', Shape().prism([c + V(-0.1, -0.24, 0.94), c + V(0.1, -0.24, 0.94), c + V(0, -0.24, 1.04)], Y * 0.17))
    decal(deco(t, 'black', Shape().cyl(c + V(0, -0.211, 0.885), 0.025, 0.004, axis=Y, seg=12)))
    for s, nm in ((-1, 'blossom'), (1, 'blossom')):
        f = Fine()
        lo, hi = sorted((s * 0.23, s * 0.76))
        f.px.box(c + V(-0.72, lo, 1.2), c + V(0.72, hi, 2.35), 0)
        lo, hi = sorted((s * 0.004, s * 0.6))
        f.px.box(c + V(-0.6, lo, 1.71), c + V(0.6, hi, 2.5), 0)
        balls = [(c + V(x, s * y, z), (a, b, a)) for x, y, z, a, b in ((-0.46, 0.34, 1.62, 0.3, 0.3), (0.46, 0.36, 1.66, 0.3, 0.3), (0.0, 0.48, 1.62, 0.32, 0.29), (-0.27, 0.42, 1.98, 0.33, 0.3), (0.3, 0.4, 2.02, 0.32, 0.3), (0.02, 0.26, 2.27, 0.33, 0.26))]
        lump = lambda v: v * (1 + 0.22 * noise.noise(v * 9))  # noqa: E731
        f.look(lambda q: [q.blob(o, [x * 0.9 for x in w], seg=11, rings=7, shape=lump) for o, w in balls])  # noqa: B023
        p = part(nm, 'blossom', f)
        a, b, g = Shape(), Shape(), Shape()
        K.foliage((a, b, g), balls, 760, 0.07, RND, (0.42, 0.42, 0.16), droop=0.1)
        decal(deco(p, 'blossom', a))
        decal(deco(p, 'blossom_b', b))
        decal(deco(p, 'leaf_b', g))
        scr(p, c + V(0.0, s * 0.8, 1.74), Y * s, True)
        scr(p, c + V(0.76, s * 0.4, 1.75), X, min_cx=0.2)
        scr(p, c + V(-0.0, s * 0.33, 2.52), Z, min_cx=0.4)
        anchor(t, c + V(0, s * 0.22, 1.45), Y * s)


def wheelbarrow():
    c = V(3.02, -2.78, G)
    f = Fine()
    f.px.box(c + V(-0.36, -0.2, 0), c + V(0.3, 0.2, 0.36), 0)

    def look(q):
        lo = [c + V(-0.16, -0.13, 0.15), c + V(0.22, -0.13, 0.15), c + V(0.22, 0.13, 0.15), c + V(-0.16, 0.13, 0.15)]
        hi = [c + V(-0.3, -0.2, 0.34), c + V(0.3, -0.2, 0.34), c + V(0.3, 0.2, 0.34), c + V(-0.3, 0.2, 0.34)]
        ih = [v + (c + Z * 0.34 - v) * 0.08 for v in hi]
        il = [v + Z * 0.05 for v in lo]
        vs = [[q.bm.verts.new(v) for v in r] for r in (lo, hi, ih, il)]
        q.bm.faces.new(list(reversed(vs[0])))
        q.bm.faces.new(vs[3])
        for a, b in zip(vs, vs[1:]):
            for i in range(4):
                q.bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
        for s in (-1, 1):
            bar(q, c + V(-0.42, s * 0.12, 0.12), c + V(0.52, s * 0.19, 0.24), 0.03, 0.03)
            bar(q, c + V(0.2, s * 0.15, 0.0), c + V(0.17, s * 0.16, 0.2), 0.03, 0.03)
    f.look(look)
    p = part('wheelbarrow', 'paint', f)
    wh = Shape()
    K.torus(wh, c + V(-0.36, 0, 0.115), 0.1, 0.018, axis=Y, seg=18, ring=6)
    K.spokes(wh, c + V(-0.36, 0, 0.115), Y, 0.09, 6, 0.014, 0.014)
    deco(p, 'iron', wh)
    # sunflowers and a watering can, on their way to the border
    st, lf, bl, md = Shape(), Shape(), Shape(), Shape()
    for x, y, h, t in ((-0.2, 0.05, 0.3, 0.4), (0.18, 0.06, 0.36, 2.2), (0.2, -0.08, 0.26, 5.0)):
        o = c + V(x, y, 0.24)
        tp = o + V(0.05 * math.cos(t), 0.05 * math.sin(t), h)
        st.tube([o, o.lerp(tp, 0.6), tp], [0.012, 0.011, 0.01], seg=5)
        n = V(math.cos(t) * 0.5, -0.7, 0.6).normalized()
        md.cyl(tp + n * 0.012, 0.036, 0.02, axis=n, seg=10)
        e1 = n.orthogonal().normalized()
        e2 = n.cross(e1)
        for k in range(12):
            a = 2 * math.pi * k / 12
            d = e1 * math.cos(a) + e2 * math.sin(a)
            K.leaf(bl, tp + d * 0.06 + n * 0.008, d * 0.036, n.cross(d) * 0.017, 0.006, n)
        for k in range(3):
            a = t + k * 2.1
            d = V(math.cos(a), math.sin(a), 0.3)
            K.leaf(lf, o + d * 0.05 + Z * h * (0.3 + 0.18 * k), d * 0.06, V(-d.y, d.x, 0) * 0.03, 0.01, Z)
    deco(p, 'grass_b', st)
    decal(deco(p, 'leaf', lf))
    decal(deco(p, 'bloom_b', bl))
    deco(p, 'oak_b', md)
    so = Shape()
    K.pillow(so, c + V(0, 0, 0.29), (0.52, 0.34, 0.12), n=6)
    deco(p, 'soil_b', so)
    scr(p, c + V(0.0, -0.02, 0.36), Z, True)
    plant(p, c.x, c.y)


def greenhouse():
    x0, x1, y0, y1 = -3.45, -2.6, -0.68, 0.44
    z0, zb, zt, zr = G, G + 0.22, G + 0.78, G + 1.2
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    f = Fine()
    t = 0.07
    for a in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t)):
        f.px.box(V(a[0], a[2], z0), V(a[1], a[3], zt), 0)
        f.look(lambda q: q.box(V(a[0], a[2], z0), V(a[1], a[3], zb), 0.006))  # noqa: B023
    p = part('greenhouse', 'brick', f)
    fr, gl, jn = Shape(), Shape(), Shape()
    for k in range(2):
        z = z0 + 0.073 * (k + 1)
        sb(jn, x0 - 0.002, x1 + 0.002, y0 - 0.002, y1 + 0.002, z - 0.003, z + 0.003)
    decal(deco(p, 'mortar', jn))
    w = 0.022
    for z in (zb, zt - 0.045):
        sb(fr, x0 - 0.01, x1 + 0.01, y0 - 0.01, y0 + 0.06, z, z + 0.045, 0.004)
        sb(fr, x0 - 0.01, x1 + 0.01, y1 - 0.06, y1 + 0.01, z, z + 0.045, 0.004)
        sb(fr, x0 - 0.01, x0 + 0.06, y0, y1, z, z + 0.045, 0.004)
        sb(fr, x1 - 0.06, x1 + 0.01, y0, y1, z, z + 0.045, 0.004)
    nx, ny = 3, 4
    for k in range(nx + 1):
        x = x0 + 0.02 + (x1 - x0 - 0.04) * k / nx
        for y in (y0 + 0.02, y1 - 0.02):
            sb(fr, x - w / 2, x + w / 2, y - 0.015, y + 0.015, zb, zt)
    for k in range(1, ny):
        y = y0 + 0.02 + (y1 - y0 - 0.04) * k / ny
        for x in (x0 + 0.02, x1 - 0.02):
            sb(fr, x - 0.015, x + 0.015, y - w / 2, y + w / 2, zb, zt)
    for y in (y0 + 0.02, y1 - 0.02):
        sb(gl, x0 + 0.02, x1 - 0.02, y - 0.004, y + 0.004, zb, zt)
    for x in (x0 + 0.02, x1 - 0.02):
        sb(gl, x - 0.004, x + 0.004, y0 + 0.02, y1 - 0.02, zb, zt)
    deco(p, 'frame', fr)
    decal(deco(p, 'pane', gl))
    scr(p, V(x0, ym, z0 + 0.4), -X, True)
    scr(p, V(xm, y0, z0 + 0.4), -Y, min_cx=0.25)
    # the roof
    f = Fine()
    zq = zt + 0.006
    f.px.prism([V(x0 - 0.03, y0 - 0.03, zq), V(x1 + 0.03, y0 - 0.03, zq), V(x1 + 0.03, y0 - 0.03, zq + 0.05), V(xm, y0 - 0.03, zr), V(x0 - 0.03, y0 - 0.03, zq + 0.05)], Y * (y1 - y0 + 0.06))
    ln = y1 - y0 + 0.06
    sd = {}
    for s in (-1, 1):
        a, b = V(xm + s * ((x1 - x0) / 2 + 0.03), y0 - 0.03, zq + 0.045), V(xm, y0 - 0.03, zr)
        e = (b - a)
        n = V(-e.z * -s, 0, abs(e.x)).normalized()
        n = V(s * abs(e.z), 0, abs(e.x)).normalized()
        sd[s] = (a, e, n)

    def look(q):
        for a, e, n in sd.values():
            for k in range(ny + 1):
                o = a + Y * (0.015 + (ln - 0.03) * k / ny)
                bar(q, o - n * 0.012, o + e - n * 0.012, 0.024, 0.03, side=Y)
            for u in (0.02, 0.5):
                bar(q, a + e * u - n * 0.012, a + e * u + Y * ln - n * 0.012, 0.03, 0.03, side=e)
        q.box(V(xm - 0.03, y0 - 0.04, zr - 0.03), V(xm + 0.03, y1 + 0.04, zr + 0.015), 0.006)
        for y in (y0 + 0.0, y1 - 0.0):
            q.box(V(x0, y - 0.02, zq), V(x1, y + 0.02, zq + 0.05), 0)
            q.box(V(xm - 0.012, y - 0.012, zq + 0.04), V(xm + 0.012, y + 0.012, zr - 0.02), 0)
    f.look(look)
    r = part('greenhouse_roof', 'frame', f)
    gl = Shape()
    for a, e, n in sd.values():
        vs = [gl.bm.verts.new(v) for v in (a, a + Y * ln, a + Y * ln + e, a + e)]
        gl.bm.faces.new(vs)
    for y in (y0, y1):
        gl.bm.faces.new([gl.bm.verts.new(v) for v in (V(x0, y, zq + 0.04), V(x1, y, zq + 0.04), V(xm, y, zr))])
    decal(deco(r, 'pane', gl))
    for s, y, mc in ((-1, ym - 0.22, 0), (1, ym - 0.22, 0.4)):
        a, e, n = sd[s]
        scr(r, V(a.x + e.x * 0.5, y, a.z + e.z * 0.5) + n * 0.006, n, not mc, mc)
    anchor(p, V(xm, y1 - 0.13, zt), Z)
    # tomatoes on a bench
    c = V(xm, ym, G)
    f = solid(c + V(-0.28, -0.42, 0), c + V(0.28, 0.42, 0.24), lambda q: q.box(c + V(-0.28, -0.42, 0.16), c + V(0.28, 0.42, 0.2), 0.006), lambda q: [q.box(c + V(a - 0.02, b - 0.02, 0), c + V(a + 0.02, b + 0.02, 0.17), 0) for a in (-0.24, 0.24) for b in (-0.38, 0.38)])
    tm = part('tomatoes', 'oak', f)
    po, gn, lf, to = Shape(), Shape(), Shape(), Shape()
    for a, b in ((-0.15, -0.3), (0.15, -0.3), (-0.15, 0.3), (0.15, 0.3)):
        o = c + V(a, b, 0.2)
        po.cyl(o + Z * 0.055, 0.055, 0.11, r2=0.075, seg=12)
        gn.tube([o + Z * 0.1, o + Z * 0.48], [0.01, 0.006], seg=5)
        for k in range(12):
            t = k * 2.4
            z = 0.16 + 0.026 * k
            d = V(math.cos(t), math.sin(t), -0.15)
            K.leaf(lf, o + d * 0.05 + Z * z, d * 0.055, V(-d.y, d.x, 0) * 0.032, 0.01, Z)
            if k % 2 and k < 10:
                to.blob(o + V(math.cos(t + 1), math.sin(t + 1), 0) * 0.055 + Z * (z - 0.02), (0.027, 0.027, 0.025), seg=6, rings=4)
    deco(tm, 'pot', po)
    deco(tm, 'grass_b', gn)
    decal(deco(tm, 'leaf', lf))
    deco(tm, 'cap', to)
    scr(tm, c + Z * 0.2, Z, True)
    plant(tm, c.x, c.y)


def well():
    c = V(-3.0, -1.42, G)
    f = Fine()
    f.px.box(c + V(-0.34, -0.34, 0), c + V(0.34, 0.34, 0.42), 0)
    f.look(lambda q: K.hoop(q, [(0.27, 0), (0.33, 0), (0.33, 0.36), (0.27, 0.36)], c, seg=20))
    for s in (-1, 1):
        f.box(c + V(s * 0.3 - 0.03, -0.03, 0.3), c + V(s * 0.3 + 0.03, 0.03, 1.02), 0.006)
    f.box(c + V(-0.33, -0.03, 0.9), c + V(0.33, 0.03, 0.972), 0.006)
    w = part('well', 'mortar', f)
    sh = [Shape() for _ in STONES]
    for r in range(3):
        for k in range(12):
            a0, a1 = 2 * math.pi * (k + 0.06 + 0.5 * (r % 2)) / 12, 2 * math.pi * (k + 0.94 + 0.5 * (r % 2)) / 12
            K.skin(RND.choice(sh), lambda u, v: (c + V(0.332 * math.cos(u), 0.332 * math.sin(u), v), V(math.cos(u), math.sin(u), 0)), (a0, a1), (0.012 + 0.118 * r, 0.118 * (r + 1)), (2, 1), 0.02)
    for m, q in zip(STONES, sh):
        if q.bm.faces:
            deco(w, m, q)
    cp = Shape()
    K.hoop(cp, [(0.24, 0.36), (0.37, 0.36), (0.37, 0.42), (0.24, 0.42)], c, seg=20)
    deco(w, 'slab', cp)
    decal(deco(w, 'glass', Shape().cyl(c + Z * 0.2, 0.27, 0.01, seg=20)))
    wd = Shape().cyl(c + Z * 0.76, 0.045, 0.56, axis=X, seg=10)
    wd.tube([c + V(0.32, 0, 0.76), c + V(0.4, 0, 0.76), c + V(0.4, 0, 0.64), c + V(0.46, 0, 0.64)], [0.012] * 4, seg=5)
    deco(w, 'oak', wd)
    rp = Shape().tube([c + V(0.0, -0.045, 0.76), c + V(0.0, -0.045, 0.56)], [0.009] * 2, seg=5)
    for k in range(5):
        K.torus(rp, c + V(-0.05 + 0.025 * k, 0, 0.76), 0.05, 0.011, axis=X, seg=12, ring=4)
    deco(w, 'straw', rp)
    bu = Shape().cyl(c + V(0, -0.045, 0.45), 0.07, 0.14, r2=0.085, seg=12)
    deco(w, 'oak', bu)
    ho = Shape()
    for h in (0.41, 0.49):
        K.hoop(ho, [(0.07, 0), (0.086, 0), (0.088, 0.016), (0.07, 0.016)], c + V(0, -0.045, h), seg=12)
    K.torus(ho, c + V(0, -0.045, 0.51), 0.07, 0.006, axis=Y, seg=12, ring=4, a0=0, a1=180)
    deco(w, 'iron', ho)
    scr(w, c + V(-0.34, 0.0, 0.31), -X, True)
    plant(w, c.x, c.y)
    f = Fine()
    f.px.prism([c + V(-0.44, -0.4, 0.98), c + V(-0.44, 0.4, 0.98), c + V(-0.44, 0, 1.38)], X * 0.88)
    for s in (-1, 1):
        e = V(0, -s * 0.4, 0.4).normalized()
        o = c + V(0, s * 0.42, 0.98)
        n = V(0, s * 0.4, 0.4).normalized()
        for k in range(3):
            g = frame(o + e * 0.185 * k, X, e, n)
            f.look(lambda q: q.box(V(-0.45, 0, 0.0 + 0.018 * (1 - k * 0)), V(0.45, 0.215, 0.034 + 0.012), 0.004, g))  # noqa: B023
    r = part('well_roof', 'oak_b', f)
    rg = Shape().box(c + V(-0.46, -0.035, 1.38), c + V(0.46, 0.035, 1.425), 0.008)
    deco(r, 'oak', rg)
    ms = Shape()
    for k in range(9):
        a, h = RND.uniform(-0.38, 0.38), RND.uniform(0.02, 0.3)
        ms.blob(c + V(a, -0.42 + h, 0.98 + h) + V(0, -0.03, 0.03), (0.06, 0.035, 0.035), seg=6, rings=4)
    deco(r, 'grass_b', ms)
    n = V(0, -1, 1).normalized()
    scr(r, c + V(0.24, -0.215, 1.205) + n * 0.028, n, True)
    anchor(w, c + V(-0.14, 0, 0.972), Z)


def fir(c, k, s):
    """A fir in two pieces. s: the side (x) that it is unscrewed from."""
    def skirt(q, m, z, r, h, seed):
        N = 18
        top_ = m.bm.verts.new(c + Z * (z + h) * k)
        lo, lm = [], []
        for a in range(N):
            t = 2 * math.pi * a / N + seed
            w = r * (1 if a % 2 else 0.8) * (1 + 0.06 * math.sin(a * 2.3 + seed))
            lo.append(m.bm.verts.new(c + V(math.cos(t) * w, math.sin(t) * w, z - (0.05 if a % 2 else 0)) * k))
            lm.append(m.bm.verts.new(c + V(math.cos(t) * w * 0.55, math.sin(t) * w * 0.55, z + h * 0.36) * k))
        cl = m.bm.verts.new(c + Z * (z + h * 0.22) * k)
        for a in range(N):
            b = (a + 1) % N
            m.bm.faces.new((lo[a], lo[b], lm[b], lm[a]))
            m.bm.faces.new((lm[a], lm[b], top_))
            m.bm.faces.new((lo[b], lo[a], cl))
    f = Fine()
    f.px.box(c + V(-0.19, -0.19, 0) * k, c + V(0.19, 0.19, 0.3) * k, 0).box(c + V(-0.36, -0.36, 0.26) * k, c + V(0.36, 0.36, 1.1) * k, 0)
    a = Shape()
    f.look(lambda q: (skirt(None, q, 0.32, 0.5, 0.6, 0.2), skirt(None, q, 0.65, 0.42, 0.55, 1.1)))
    a.bm.free()
    lo = part('fir', 'fir', f)
    deco(lo, 'bark', Shape().cyl(c + Z * 0.2 * k, 0.085 * k, 0.4 * k, seg=10, r2=0.07 * k))
    plant(lo, c.x, c.y)
    e = V(s, 0, 0)
    scr(lo, c + V(s * 0.37, 0, 0.62) * k, e, True)
    scr(lo, c + V(0, 0.37, 0.62) * k, Y, min_cx=0.35)
    f = Fine()
    z = 1.1 + 0.008 / k
    f.px.box(c + V(-0.2, -0.2, z) * k, c + V(0.2, 0.2, 1.7) * k, 0).box(c + V(-0.13, -0.13, 1.65) * k, c + V(0.13, 0.13, 2.0) * k, 0)
    f.look(lambda q: (skirt(None, q, 0.98, 0.35, 0.5, 0.6), skirt(None, q, 1.26, 0.28, 0.46, 1.9), skirt(None, q, 1.52, 0.2, 0.5, 0.1)))
    up = part('fir_top', 'fir_b', f)
    scr(up, c + V(s * 0.21, 0, 1.55) * k, e, True)
    anchor(lo, c + Z * 1.1 * k, Z)


def behind():
    """What you find when you walk round the house."""
    fir(V(-3.1, 2.5, G), 1.12, -1)
    fir(V(3.2, 2.6, G), 0.95, 1)
    # toadstools, and a hedgehog under them
    c = V(-2.85, 1.35, G)
    f = solid(c + V(-0.18, -0.18, 0), c + V(0.18, 0.18, 0.4), lambda q: q.lathe([(0.055, 0), (0.04, 0.1), (0.035, 0.3)], c, seg=10).lathe([(0.03, 0), (0.022, 0.14)], c + V(-0.19, -0.12, 0), seg=8).lathe([(0.025, 0), (0.018, 0.1)], c + V(-0.05, -0.23, 0), seg=8))
    p = part('toadstools', 'white', f)
    cp, dt = Shape(), Shape()
    for o, r, h in ((c, 0.18, 0.27), (c + V(-0.19, -0.12, 0), 0.09, 0.13), (c + V(-0.05, -0.23, 0), 0.07, 0.09)):
        cp.lathe([(0.02, h), (r, h), (r * 0.95, h + r * 0.28), (r * 0.6, h + r * 0.65), (r * 0.25, h + r * 0.77), (0.004, h + r * 0.78)], o, seg=16)
        for k in range(9):
            a, u = k * 2.4, (0.45, 0.8, 0.62)[k % 3]
            z = h + r * (0.78 - 0.5 * u ** 2.6)
            dt.blob(o + V(math.cos(a) * r * u, math.sin(a) * r * u, z - r * 0.02), (r * 0.13, r * 0.13, r * 0.09), seg=6, rings=3)
    deco(p, 'cap', cp)
    deco(p, 'fur', dt)
    hg, fc = Shape(), Shape()
    o = c + V(0.2, -0.28, 0.07)
    hg.blob(o, (0.12, 0.085, 0.085), seg=10, rings=7)
    for _ in range(90):
        n = V(RND.gauss(0.15, 1), RND.gauss(0, 1), abs(RND.gauss(0.2, 1))).normalized()
        q = o + V(n.x * 0.115, n.y * 0.08, n.z * 0.08)
        t = n.orthogonal().normalized() * 0.008
        hg.bm.faces.new([hg.bm.verts.new(v) for v in (q - t, q + t, q + n * 0.04 + X * 0.015)])
    fc.cyl(o + V(-0.13, 0, -0.012), 0.045, 0.09, axis=V(-1, 0, -0.1), r2=0.012, seg=9)
    deco(p, 'oak_b', hg)
    deco(p, 'wicker', fc)
    bk = Shape().blob(o + V(-0.178, 0, -0.016), (0.013,) * 3, seg=6, rings=5)
    for s in (-1, 1):
        bk.blob(o + V(-0.125, s * 0.034, 0.016), (0.008,) * 3, seg=5, rings=4)
    deco(p, 'black', bk)
    scr(p, c + V(0, 0, 0.412), Z, True)
    plant(p, c.x, c.y)
    # the washing line
    c = V(-1.35, 2.65, G)
    f = Fine()
    f.px.box(c + V(-0.72, -0.07, 0), c + V(0.72, 0.07, 0.95), 0)
    f.look(lambda q: [q.cyl(c + V(x, 0, 0.5), 0.028, 1.0, seg=8).box(c + V(x - 0.02, -0.12, 0.92), c + V(x + 0.02, 0.12, 0.955), 0) for x in (-0.72, 0.72)])
    p = part('washing_line', 'oak', f)
    ln = Shape()
    sag = lambda x: 0.945 - 0.05 * (1 - (x / 0.72) ** 2)  # noqa: E731
    for y in (-0.08, 0.08):
        ln.tube([c + V(x, y, sag(x)) for x in (-0.72, -0.4, 0, 0.4, 0.72)], [0.006] * 5, seg=4)
    deco(p, 'linen', ln)
    for x0, x1, h, m, y in ((-0.6, -0.08, 0.62, 'white', 0.08), (0.02, 0.3, 0.42, 'quilt_b', 0.08), (0.36, 0.62, 0.36, 'quilt_c', 0.08), (-0.5, -0.12, 0.5, 'rose_b', -0.08), (0.05, 0.55, 0.6, 'quilt', -0.08)):
        w = Shape()
        K.sheet(w, [[c + V(x0 + (x1 - x0) * a / 7, y + 0.03 * math.sin(a * 1.6 + x0 * 5) * b / 3, sag(x0 + (x1 - x0) * a / 7) + 0.01 - h * b / 3) for b in range(4)] for a in range(8)], 0.008)
        deco(p, m, w)
    scr(p, c + V(-0.35, 0.1, 0.55), Y, True)
    scr(p, c + V(0.45, 0.1, 0.4), Y, min_cx=0.4)
    # the kennel, and the dog that slept through it all
    c = V(0.28, 2.62, G)
    f = Fine()
    f.px.box(c + V(-0.24, -0.3, 0), c + V(0.24, 0.24, 0.42), 0).prism([c + V(-0.26, -0.3, 0.4), c + V(0.26, -0.3, 0.4), c + V(0, -0.3, 0.62)], Y * 0.54)
    f.look(lambda q: q.box(c + V(-0.23, -0.3, 0), c + V(0.23, 0.22, 0.4), 0.008).prism([c + V(-0.23, -0.3, 0.395), c + V(0.23, -0.3, 0.395), c + V(0, -0.3, 0.59)], Y * 0.52))
    p = part('kennel', 'paint_b', f)
    rf = Shape()
    for s in (-1, 1):
        e = V(-s * 0.3, 0, 0.255).normalized()
        g = frame(c + V(s * 0.3, -0.03, 0.375), Y * -s, e, V(s * 0.255, 0, 0.3).normalized())
        rf.box(V(-0.31, 0, 0), V(0.31, 0.4, 0.03), 0.006, g)
    deco(p, 'cap', rf)
    dk = Shape().box(c + V(-0.13, 0.2, 0.0), c + V(0.13, 0.224, 0.2)).cyl(c + V(0, 0.212, 0.2), 0.13, 0.024, axis=Y, seg=18)
    decal(deco(p, 'soot', dk))
    dg = Shape()
    K.blend(dg, [(c + V(0, 0.27, 0.09), (0.1, 0.13, 0.085)), (c + V(0.0, 0.4, 0.1), (0.075, 0.08, 0.065)), (c + V(0, 0.47, 0.08), (0.042, 0.06, 0.036)), (c + V(-0.08, 0.42, 0.03), (0.032, 0.07, 0.028)), (c + V(0.08, 0.42, 0.03), (0.032, 0.07, 0.028))], 0.03)
    deco(p, 'fur', dg)
    er = Shape()
    for s in (-1, 1):
        er.blob(c + V(s * 0.075, 0.385, 0.105), (0.022, 0.045, 0.05), seg=8, rings=6)
    deco(p, 'leather', er)
    deco(p, 'black', Shape().blob(c + V(0, 0.525, 0.095), (0.018, 0.014, 0.014), seg=7, rings=5))
    scr(p, c + V(0, 0.0, 0.64), Z, True)
    plant(p, c.x, c.y)
    # the woodcutter, who will save the day in a minute
    def dress(p, k):
        S = lambda x, y, z: V(x, y, z) * k  # noqa: E731
        ht = Shape().cyl(S(0, 0, 0.695), 0.125 * k, 0.014 * k, seg=16).cyl(S(0, 0.005, 0.735), 0.08 * k, 0.075 * k, r2=0.055 * k, seg=14)
        deco(p, 'grass_b', ht)
        be = Shape().blob(S(0, -0.055, 0.575), (0.062 * k, 0.05 * k, 0.058 * k), seg=10, rings=7).blob(S(0, 0.02, 0.63), (0.084 * k, 0.07 * k, 0.075 * k), seg=10, rings=7)
        deco(p, 'hair', be)
        br = Shape()
        for s in (-1, 1):
            br.tube([S(s * 0.06, -0.1, 0.3), S(s * 0.07, -0.105, 0.42), S(s * 0.07, -0.04, 0.535)], [0.013 * k] * 3, seg=5)
        K.hoop(br, [(0.115 * k, 0), (0.134 * k, 0), (0.134 * k, 0.03 * k), (0.115 * k, 0.03 * k)], S(0, 0, 0.27), seg=16)
        deco(p, 'leather', br)
        ax = Shape().tube([S(0.19, -0.16, 0.36), S(0.17, 0.12, 0.62)], [0.014 * k] * 2, seg=6)
        deco(p, 'oak', ax)
        hd = S(0.172, 0.09, 0.595)
        deco(p, 'steel', Shape().prism([hd + V(0, 0.0, -0.03) * k, hd + V(0, 0.05, 0.02) * k, hd + V(0, -0.0, 0.14) * k, hd + V(0, -0.1, 0.07) * k], X * 0.02))
        deco(p, 'cap', Shape().cyl(S(-0.075, 0.01, 0.75), 0.008 * k, 0.09 * k, axis=V(-0.4, 0.3, 1), r2=0.002, seg=5))
    K.person(B, 'woodcutter', 'shirt', V(1.5, 2.6, G), 0.76, dress, 200, 'denim', ((-0.17, -0.06, 0.38), (0.19, -0.15, 0.38)), top=0.773)
    plant(None, 1.5, 2.6)
    # his chopping block
    c = V(2.28, 2.45, G)
    f = solid(c + V(-0.2, -0.2, 0), c + V(0.2, 0.2, 0.26), lambda q: q.cyl(c + Z * 0.13, 0.2, 0.26, seg=16, bev=0.012))
    p = part('chopping_block', 'bark', f)
    tp = Shape().cyl(c + Z * 0.258, 0.175, 0.01, seg=16)
    lg = Shape()
    for o, a, r in ((V(0.36, -0.12, 0.05), 0.5, 0.05), (V(0.3, 0.14, 0.05), 2.0, 0.045), (V(-0.33, -0.1, 0.05), 1.2, 0.048)):
        d = V(math.cos(a), math.sin(a), 0)
        lg.cyl(c + o, r, 0.24, axis=d, seg=8)
        tp.cyl(c + o, r * 0.82, 0.246, axis=d, seg=8)
    deco(p, 'oak', tp)
    deco(p, 'bark', lg)
    scr(p, c + Z * 0.264, Z, True)
    plant(p, c.x, c.y)
    # the woodpile
    c = V(3.15, 0.35, G)
    f = Fine()
    f.px.box(c + V(-0.26, -0.5, 0), c + V(0.26, 0.5, 0.5), 0)
    en = Shape()

    def logs(q):
        r = 0.072
        for row in range(4):
            n = 7 - row % 2
            for k in range(n):
                o = c + V(RND.uniform(-0.02, 0.02), (k - (n - 1) / 2) * 2 * r * 0.98, r + row * r * 1.72)
                q.cyl(o, r * RND.uniform(0.9, 1), 0.5, axis=X, seg=9)
                en.cyl(o, r * 0.78, 0.506, axis=X, seg=9)
    f.look(logs)
    p = part('woodpile', 'bark', f)
    deco(p, 'oak', en)
    fr = Shape()
    for s in (-1, 1):
        for x in (-0.18, 0.18):
            sb(fr, c.x + x - 0.02, c.x + x + 0.02, c.y + s * 0.53 - 0.02, c.y + s * 0.53 + 0.02, G, G + 0.62)
    deco(p, 'oak_b', fr)
    scr(p, c + V(0.26, 0.0, 0.37), X, True)
    scr(p, c + V(0, -0.15, 0.51), Z, min_cx=0.4)
    plant(p, c.x, c.y)
    # two skeps of bees on a bench
    c = V(3.2, 1.5, G)
    f = solid(c + V(-0.2, -0.42, 0), c + V(0.2, 0.42, 0.22), lambda q: q.box(c + V(-0.2, -0.42, 0.17), c + V(0.2, 0.42, 0.21), 0.006), lambda q: [q.box(c + V(a - 0.02, b - 0.02, 0), c + V(a + 0.02, b + 0.02, 0.18), 0) for a in (-0.15, 0.15) for b in (-0.36, 0.36)])
    f.px.box(c + V(-0.16, -0.38, 0.2), c + V(0.16, 0.38, 0.52), 0)
    p = part('beehives', 'oak', f)
    sk, hl, be = Shape(), Shape(), Shape()
    for y in (-0.21, 0.21):
        for k in range(7):
            r = (0.155, 0.165, 0.165, 0.155, 0.132, 0.095, 0.05)[k]
            K.torus(sk, c + V(0, y, 0.235 + 0.044 * k), r - 0.02, 0.027, seg=13, ring=4)
        sk.cyl(c + V(0, y, 0.38), 0.13, 0.28, r2=0.05, seg=12)
        hl.cyl(c + V(0.155, y, 0.245), 0.032, 0.03, axis=X, seg=12)
        for k in range(4):
            a = k * 1.7 + y * 9
            be.blob(c + V(0.22 + 0.05 * math.sin(a), y + 0.13 * math.cos(a), 0.3 + 0.07 * k), (0.012, 0.017, 0.012), seg=6, rings=4)
    deco(p, 'straw', sk)
    decal(deco(p, 'black', hl))
    deco(p, 'bloom_b', be)
    scr(p, c + V(0.0, -0.21, 0.535), Z, True)
    plant(p, c.x, c.y)


# ===================================================================== build =====================================================================
land()
path()
walls()
floors()
cellar()
kitchen()
parlour()
bedroom()
rafters()
thatch()
chimney()
fence()
red_riding_hood()
vegetables()
borders()
tea_table()
blossom_tree()
wheelbarrow()
greenhouse()
well()
behind()
B.join()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.62, edge=0.14, grime=0.17, base=0.94, grain={'thatch': ((26, 26, 2.2), 0.34), 'ridge': ((22, 22, 3), 0.3), 'oak': ((7, 7, 2), 0.18), 'oak_b': ((7, 7, 2), 0.18), 'floor': ((14, 2, 6), 0.2),
                                                                                    'grass': ((2.4, 2.4, 1), 0.2), 'soil': ((1.5, 1.5, 6), 0.2), 'bark': ((9, 9, 2), 0.25)})
B.save(ROOT, 'cottage')
