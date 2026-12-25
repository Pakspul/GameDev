"""The fire engine for Unscrew's realism mode. It takes the place of the 3D view's fire engine (genFireEngine): a Dutch ladder truck,
number 112, that has come out for a cat in a tree.

Nothing is static: the street, the soil and the sewer under it come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/fireengine.blend and exports games/unscrew/real/fireengine.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/fireengine.py   (docs/UNSCREW-BLENDER.md)

What's inside: the driver, a colleague and a Dalmatian in the cab, the diesel under its floor and the radiator behind the grille; the
water tank, the pump and the hose reel in the body; behind every shutter a locker full of gear (and behind one a second cat, asleep on
the hoses, and behind another the tins of cat food: they have been here before); and in the sewer under the road a crocodile.

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * what the ladder and the roofs cover points up, so the truck empties from the top down;
  * wheels, doors, shutters and what is in the lockers point outwards, to the side they are on;
  * nothing in the street has a screw that points at the truck, and the crown of the tree has none that points at the ladder;
  * what stands on something hides its anchors: ladder > turntable > deck, truck > road > soil and sewer > bedrock.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, frame, sb, bx, solid, decal, place, at_, facing  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(112)
D2R = math.pi / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'red': ('#cf2a27', 0.35, 0.15), 'red_b': ('#a81f22', 0.42, 0.15), 'band': ('#f6f4ee', 0.45), 'band_b': ('#2a54a8', 0.45), 'hi': ('#f4d629', 0.45), 'trim': ('#f3f1ea', 0.45), 'chrome': ('#d5dadf', 0.2, 0.75), 'steel': ('#aab1b8', 0.35, 0.65), 'shutter': ('#c3c9cf', 0.4, 0.5), 'shutter_b': ('#9aa2aa', 0.45, 0.5),
    'iron': ('#43474e', 0.5, 0.5), 'frame': ('#2f3339', 0.55, 0.4), 'tyre': ('#2a2b2f', 0.9), 'black': ('#212328', 0.5), 'deck': ('#8f979e', 0.45, 0.5), 'deck_b': ('#b5bcc2', 0.4, 0.5), 'inside': ('#5b626b', 0.7), 'ladder': ('#c9ced3', 0.35, 0.55), 'glass': ('#bfe0ea', 0.05, 0.1, 0, 0.26),
    'blue': ('#2f7bff', 0.25, 0, 1.3), 'lamp': ('#fff1c9', 0.3, 0, 0.9), 'tail': ('#ff4433', 0.3, 0, 0.7), 'amber': ('#ffa22e', 0.3, 0, 0.8), 'screen': ('#58e0c4', 0.4, 0, 0.8),
    'engine': ('#6d8f5e', 0.55, 0.2), 'tank': ('#3d7fb8', 0.55), 'tank_b': ('#2f6596', 0.6), 'brass': ('#d9a94a', 0.3, 0.7), 'copper': ('#c4764a', 0.35, 0.6), 'rubber': ('#383b40', 0.85),
    'hose': ('#e7dcc0', 0.9), 'hose_b': ('#d6493c', 0.9), 'hose_c': ('#f0b93a', 0.9), 'tool': ('#f0b23a', 0.5), 'tool_b': ('#e0633a', 0.5), 'bottle': ('#f2cf3a', 0.4), 'aid': ('#3fa06a', 0.6), 'orange': ('#f07a2a', 0.6),
    'asphalt': ('#74777c', 0.95), 'asphalt_b': ('#63666b', 0.95), 'paint': ('#f2f0e8', 0.8), 'tile': ('#bdb8ad', 0.92), 'tile_b': ('#a49e92', 0.92), 'kerb': ('#a9a69e', 0.9), 'sand': ('#d8bd85', 0.95), 'soil': ('#8a694a', 0.95), 'soil_b': ('#6f523a', 0.95), 'soil_c': ('#a78a63', 0.95), 'rock': ('#8d877d', 0.95), 'rock_b': ('#a59f93', 0.95),
    'brick': ('#a65a44', 0.92), 'brick_b': ('#8a4637', 0.92), 'mortar': ('#b7a690', 0.95), 'water': ('#4d8c7a', 0.08, 0, 0, 0.72), 'pipe': ('#3f7fc0', 0.5), 'cable': ('#33363c', 0.7),
    'croc': ('#5f8f4a', 0.75), 'croc_b': ('#44703a', 0.8), 'belly': ('#d3cf95', 0.8), 'eye': ('#ffd24a', 0.3, 0, 0.8), 'tongue': ('#e0737a', 0.6),
    'bark': ('#84694f', 0.95), 'leaf': ('#6fa544', 0.9), 'leaf_b': ('#8cbd55', 0.9), 'leaf_c': ('#578a3b', 0.9), 'grass': ('#7fb04e', 0.95),
    'skin': ('#e6b08c', 0.7), 'skin_b': ('#9a6748', 0.7), 'hair': ('#6b4429', 0.9), 'hair_b': ('#e0b058', 0.9), 'grey': ('#dedbd4', 0.95), 'kit': ('#2b3346', 0.85), 'helmet': ('#f3d22e', 0.3), 'helmet_b': ('#f7f5ee', 0.3), 'denim': ('#4d6285', 0.9), 'dress': ('#ef8f3a', 0.85), 'coat': ('#4f9a8f', 0.85), 'coat_b': ('#8a62a8', 0.85), 'white': ('#fbf9f2', 0.65),
    'cat': ('#e08a3c', 0.9), 'cat_b': ('#3a3a40', 0.9), 'dog': ('#f7f4ec', 0.85), 'wood': ('#b98350', 0.8), 'bench': ('#4e7d5c', 0.6), 'tin': ('#e2574c', 0.4), 'tin_b': ('#4aa3b8', 0.4), 'icecream': ('#f7b8c8', 0.7),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


# ===================================================================== the plan =====================================================================
# -y is the front: the truck faces the camera. The pavement with the tree is on the left, the road on the right.
GX0, GX1, GY0, GY1 = -3.25, 3.05, -4.05, 4.0    # the slice of street
KX = -1.15                                      # the kerb
G0, G1, GR, RT, PT = 0.25, 0.55, 1.42, 1.6, 1.72   # underside and top of the bedrock, top of the soil, the road, the pavement
SW = 0.95                                       # half the width of the sewer's masonry; the sewer runs from left to right under the truck
XM = 0.1                                        # where the soil and the sewer split
TC = 0.72                                       # the middle of the truck
HW = 0.95                                       # half its width
WR = 0.45                                       # its wheels
WZ = RT + 0.007 + WR
CY0, CY1 = -3.35, -1.1                          # the cab
BY0, BYM, BY1 = -0.98, 1.2, 3.2                 # the body, and where its frames and deck split
SF0, SF1 = 2.166, 2.32                          # the subframe
F0, F1 = 2.52, 2.67                             # the cab's floor
C1 = 3.98                                       # the top of the doors
R0, R1 = 4.0, 4.15                              # the cab's roof
L0, L1, L2 = 1.95, 3.18, 3.56                   # the lockers: their floor, the top of the shutters, the top of the frames
D0, D1 = 3.566, 3.72                            # the deck
AX = (-2.55, 1.95)                              # the axles
TREE = V(-2.4, -1.6, PT)
MAST = V(TC, 2.15, 4.42)                        # where the ladder turns
CAT = V(-1.62, -1.0, 6.02)                      # who it is all about
e_ = 0.004


def T(x, y, z):
    return V(TC + x, y, z)


def tb(sh, x0, x1, y0, y1, z0, z1, bev=0.0):
    """A box on the truck, x from its middle."""
    return sb(sh, TC + min(x0, x1), TC + max(x0, x1), y0, y1, z0, z1, bev)


def stand(host, x, y, z, mc=0.0):
    """The hidden screw of host under something that stands on it at height z."""
    return anchor(host, V(x, y, z), Z, mc)


# ===================================================================== under the street =====================================================================
G = {}


def layers(host, o, ex, ln, n, z0, z1, k):
    a, b, c = Shape(), Shape(), Shape()
    K.strata(a, o, ex, ln, n, z0 + 0.2, z0 + 0.34)
    K.strata(b, o, ex, ln, n, z0 + 0.52, z0 + 0.58, 0.025)
    K.strata(c, o, ex, ln, n, z1 - 0.1, z1 - 0.002, 0.008)
    decal(deco(host, 'soil_b', a))
    decal(deco(host, 'soil_c', b))
    decal(deco(host, 'sand', c))
    st, sc = Shape(), Shape()
    for i in range(round(ln * 3)):
        u, z = RND.uniform(0.12, ln - 0.12), RND.uniform(z0 + 0.08, z1 - 0.18)
        r = RND.uniform(0.03, 0.085)
        d = 0.3 if abs(ex.x) > 0.5 else 1.0
        p = o + ex * u + Z * z
        (st if i % 3 else sc).blob(p, (r * (1 if d < 1 else 0.3), r * d, r * 0.7), seg=7, rings=5)
    deco(host, 'rock', st)
    deco(host, 'rock_b', sc)


def underground():
    for i in (0, 1):
        for j in (0, 1):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            x0, x1 = (GX0, XM - e_) if i == 0 else (XM + e_, GX1)
            y0, y1 = (GY0, -e_) if j == 0 else (e_, GY1)
            r = part('bedrock', 'rock', bx(x0, x1, y0, y1, G0, G1, 0.8), bev=0.03)
            G['bed', i, j] = r
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            for a, b, mc in ((xm + sx * 0.8, ym + sy * 1.2, 0), (xm - sx * 0.6, ym - sy * 0.9, 0), (xm + sx * 0.8, ym - sy * 1.1, 0.5)):
                scr(r, V(a, b, G0), -Z, not mc, mc)
            scr(r, V(xm + sx * 0.6, y0 if j == 0 else y1, 0.4), Y * sy, min_cx=0.25)
            anchor(r, V(xm, ym + sy * 0.6, G1), Z)
            # the soil on it
            y0, y1 = (GY0, -SW - e_) if j == 0 else (SW + e_, GY1)
            s = part('soil', 'soil', bx(x0, x1, y0, y1, G1 + 0.006, GR, 0.7))
            G['soil', i, j] = s
            oy, ox = (y0, x0) if j == 0 else (y1, x0)
            layers(s, V(ox, oy, 0), X, x1 - x0, Y * sy, G1, GR, 1)
            layers(s, V(x0 if i == 0 else x1, y0, 0), Y, y1 - y0, X * sx, G1, GR, 2)
            scr(s, V(xm - 0.75, oy, 1.0), Y * sy, True)
            scr(s, V(xm + 0.75, oy, 1.0), Y * sy, min_cx=0.2)
            scr(s, V(x0 if i == 0 else x1, (y0 + y1) / 2, 1.0), X * sx, True)
    # what runs under a street: a water main, a gas pipe and cables, cut off at the front and the back
    for j, y in ((0, GY0), (1, GY1)):
        s = G['soil', 0, j]
        for m, x, z, r in (('pipe', -2.72, 1.12, 0.1), ('tool', -2.35, 1.2, 0.055)):
            q = Shape()
            K.hoop(q, [(r * 0.7, -0.05), (r, -0.05), (r, 0.05), (r * 0.7, 0.05)], V(x, y, z), axis=Y, seg=16)
            deco(s, m, q)
            decal(deco(s, 'black', Shape().cyl(V(x, y, z), r * 0.72, 0.03, axis=Y, seg=16)))
        q = Shape()
        for k, (x, z) in enumerate(((-1.5, 1.22), (-1.42, 1.25), (-1.46, 1.17))):
            q.cyl(V(x, y, z), 0.028, 0.1, axis=Y, seg=8)
        deco(s, 'cable', q)


EA, EL, EU, EZ = 0.6, 0.27, 0.31, 1.0           # the sewer's opening: half its width, how deep and how high it is from its middle EZ


def egg(a, d=0.0):
    """A point on the sewer's inside at angle a, d further out."""
    return (EA + d) * math.cos(a), EZ + (EU + d if math.sin(a) > 0 else EL + d) * math.sin(a)


def sewer():
    N = 12
    for i in (0, 1):
        x0, x1 = (GX0, XM - e_) if i == 0 else (XM + e_, GX1)
        sx = (-1, 1)[i]
        xf = GX0 if i == 0 else GX1
        lo = [(-SW, G1 + 0.006), (SW, G1 + 0.006), (SW, EZ - 0.003)] + [(p[0], min(p[1], EZ - 0.003)) for p in (egg(-math.pi * k / N) for k in range(N + 1))] + [(-SW, EZ - 0.003)]
        hi = [(-SW, EZ + 0.003), (-SW, GR), (SW, GR), (SW, EZ + 0.003)] + [(p[0], max(p[1], EZ + 0.003)) for p in (egg(math.pi * k / N) for k in range(N + 1))]
        for nm, pl in (('sewer_floor', lo), ('sewer_arch', hi)):
            f = Fine().prism([V(x0, y, z) for y, z in pl], X * (x1 - x0))
            p = part(nm, 'mortar', f)
            G[nm, i] = p
            # the bricks at the cut end: courses beside the opening and a ring round it
            br, bk = Shape(), Shape()
            up = nm == 'sewer_arch'
            fr = facing(V(xf, 0, 0), X * sx)
            for r in range(5 if up else 5):
                z0, z1 = (EZ + 0.006 + r * 0.083, EZ + 0.079 + r * 0.083) if up else (G1 + 0.012 + r * 0.088, G1 + 0.09 + r * 0.088)
                zc = (z0 + z1) / 2
                e = max(0.0, 1 - ((zc - EZ) / ((EU if up else EL) + 0.1)) ** 2)
                inner = (EA + 0.1) * math.sqrt(e) + 0.01 if e > 0 else 0.0
                for s in (-1, 1):
                    u = inner
                    w = 0.09 if r % 2 else 0.18
                    while u < SW - 0.015:
                        v = min(u + w, SW - 0.006)
                        if v - u > 0.03:
                            a, b = sorted((s * u, s * v))
                            RND.choice((br, br, bk)).box(V(a + 0.006, z0, -0.004), V(b - 0.006, z1, 0.012), 0, fr)
                        u, w = v, 0.18
            for k in range(13):
                a0, a1 = math.pi * (k + 0.06) / 13, math.pi * (k + 0.94) / 13
                if not up:
                    a0, a1 = -a0, -a1
                q = [egg(a0, 0.004), egg(a0, 0.09), egg(a1, 0.09), egg(a1, 0.004)]
                (bk if k % 2 else br).prism([V(xf - sx * 0.01, y, z) for y, z in q], X * sx * 0.03)
            deco(p, 'brick', br)
            deco(p, 'brick_b', bk)
        scr(G['sewer_floor', i], V(xf, -0.76 * sx, 0.76), X * sx, True)
        scr(G['sewer_arch', i], V(xf, 0.76 * sx, 1.24), X * sx, True)
        anchor(G['sewer_arch', i], V((x0 + x1) / 2 + 0.3 * sx, 0.0, GR), Z)
    # the water, and who lives in it
    ZW = 0.87
    pts = [(p[0] * 0.985, p[1] + 0.006) for p in (egg(-math.pi * (0.5 + (k - 5) / 10 * 0.72)) for k in range(11))]
    pts = [q for q in pts if q[1] < ZW]
    yw = EA * math.sqrt(1 - ((ZW - EZ) / EL) ** 2) * 0.985
    pts = [(-yw, ZW)] + sorted(pts) + [(yw, ZW)]
    w = part('water', 'water', Fine().prism([V(GX0 + 0.01, y, z) for y, z in pts], X * (GX1 - GX0 - 0.02)))
    G['water'] = w
    bt = Shape()
    # a paper boat floats by
    c = V(-2.3, -0.08, ZW)
    for s in (-1, 1):
        bt.prism([c + V(-0.13, 0, 0.02), c + V(0.13, 0, 0.02), c + V(0.19, s * 0.05, 0.1), c + V(-0.19, s * 0.05, 0.1)], V(0, s * 0.006, 0.002))
    bt.prism([c + V(-0.07, -0.004, 0.03), c + V(0.07, -0.004, 0.03), c + V(0, -0.004, 0.17)], Y * 0.008)
    deco(w, 'white', bt)
    crocodile(w, ZW)


def crocodile(w, z):
    c = V(1.85, 0.0, z + 0.006)
    P = lambda x, y, h: c + V(x, y, h)  # noqa: E731
    f = Fine()
    f.px.box(P(-1.5, -0.2, 0), P(1.05, 0.2, 0.22), 0)

    def body(q):
        K.blend(q, [(P(-0.35, 0, 0.1), (0.42, 0.2, 0.13)), (P(0.05, 0, 0.1), (0.36, 0.2, 0.13)), (P(0.42, 0, 0.12), (0.22, 0.16, 0.115)), (P(0.7, 0, 0.1), (0.24, 0.12, 0.07)), (P(0.95, 0, 0.09), (0.18, 0.085, 0.055)),
                    (P(1.07, 0, 0.12), (0.06, 0.06, 0.035)), (P(0.46, 0.085, 0.2), (0.07, 0.055, 0.06)), (P(0.46, -0.085, 0.2), (0.07, 0.055, 0.06)), (P(-0.85, 0.0, 0.08), (0.36, 0.13, 0.095))], 0.045)
        q.tube([P(-0.95, 0, 0.07), P(-1.25, 0.06, 0.06), P(-1.5, 0.14, 0.05), P(-1.68, 0.12, 0.045)], [0.1, 0.075, 0.045, 0.012], seg=9)
        for s in (-1, 1):
            for x in (0.22, -0.55):
                q.tube([P(x, s * 0.17, 0.1), P(x + 0.05, s * 0.3, 0.07), P(x + 0.14, s * 0.34, 0.02)], [0.07, 0.05, 0.035], seg=8)
    f.look(body)
    p = part('crocodile', 'croc', f)
    sc, te, ey, bl, be = Shape(), Shape(), Shape(), Shape(), Shape()
    for k in range(17):
        x = 0.3 - 0.1 * k
        h = 0.225 if x > -0.55 else max(0.09, 0.225 + (x + 0.55) * 0.13)
        sy = 0.0 if x > -1.1 else (-(x + 1.1)) * 0.25
        for y in ((-0.075, 0.075) if x > -0.6 else (0.0,)):
            sc.cyl(P(x, y + sy, h), 0.042, 0.075, r2=0.004, seg=5)
    for s in (-1, 1):
        for k in range(8):
            te.cyl(P(0.66 + 0.055 * k, s * (0.112 - 0.0055 * k), 0.052), 0.013, 0.05, r2=0.002, axis=(0, s * 0.25, -1), seg=5)
        ey.blob(P(0.5, s * 0.095, 0.24), (0.035, 0.032, 0.035), seg=9, rings=6)
        bl.blob(P(0.53, s * 0.1, 0.245), (0.009, 0.01, 0.026), seg=6, rings=5)
        bl.blob(P(1.1, s * 0.022, 0.148), (0.012, 0.01, 0.007), seg=6, rings=4)
    be.box(P(0.62, -0.085, 0.036), P(1.08, 0.085, 0.05), 0.006)
    deco(p, 'croc_b', sc)
    deco(p, 'white', te)
    deco(p, 'eye', ey)
    deco(p, 'black', bl)
    deco(p, 'belly', be)
    scr(p, P(-0.12, 0, 0.23), Z, True)
    scr(p, P(-0.8, 0, 0.18), Z, min_cx=0.4)
    anchor(w, P(0.0, 0, -0.006), Z)


# ===================================================================== the street =====================================================================
def street():
    lo = GR + 0.006
    cuts = (GY0, -1.25, 1.3, GY1)
    for k in range(3):
        y0, y1 = cuts[k] + (e_ if k else 0), cuts[k + 1] - (e_ if k < 2 else 0)
        r = part('road', 'asphalt', bx(KX + e_, GX1, y0, y1, lo, RT, 0.5), bev=0.012)
        G['road', k] = r
        # the sand and the first layer of asphalt show at the edges
        ed = Shape()
        sb(ed, GX1 - 0.004, GX1 + 0.004, y0 + 0.01, y1 - 0.01, lo + 0.002, lo + 0.075)
        if k != 1:
            yy = GY0 if k == 0 else GY1
            sb(ed, KX + 0.02, GX1, yy - 0.004, yy + 0.004, lo + 0.002, lo + 0.075)
        decal(deco(r, 'asphalt_b', ed))
        scr(r, V(GX1, (y0 + y1) / 2 - 0.55, 1.5), X, True)
        scr(r, V(GX1, (y0 + y1) / 2 + (0.28 if k == 1 else 0.55), 1.5), X, min_cx=0.4)
        # little stones, patches, and a line along the side
        ln = Shape()
        for y in (y0 + 0.35, y0 + 1.6):
            if y + 0.8 < y1 and not (k == 0 and y < -3.4):
                sb(ln, 2.72, 2.8, y, y + 0.8, RT - 0.004, RT + 0.003)
        if ln.bm.faces:
            decal(deco(r, 'paint', ln))
        else:
            ln.bm.free()
    decal(deco(G['road', 2], 'asphalt_b', sb(Shape(), 1.95, 2.55, 2.5, 3.6, RT - 0.004, RT + 0.002)))
    z = Shape()
    for k in range(7):
        x = -0.98 + 0.58 * k
        sb(z, x, x + 0.33, GY0 + 0.05, GY0 + 0.42, RT - 0.004, RT + 0.003)
    decal(deco(G['road', 0], 'paint', z))
    scr(G['road', 0], V(-0.6, GY0, 1.5), -Y, min_cx=0.2)
    scr(G['road', 2], V(1.6, GY1, 1.5), Y, min_cx=0.2)
    # the pavement: tiles, a kerb, and a pit with a grating for the tree
    cuts = (GY0, -0.55, 1.75, GY1)
    for k in range(3):
        y0, y1 = cuts[k] + (e_ if k else 0), cuts[k + 1] - (e_ if k < 2 else 0)
        p = part('pavement', 'tile', bx(GX0, KX - e_, y0, y1, lo, PT, 0.5), bev=0.012)
        G['pave', k] = p
        decal(deco(p, 'tile_b', K.joints(Shape(), GX0 + 0.01, KX - 0.2, y0 + 0.005, y1 - 0.005, PT, 0.3, 0.3, 0.006)))
        kb = Shape()
        n = max(1, round((y1 - y0) / 0.7))
        for i in range(n):
            a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
            sb(kb, KX - 0.18, KX + 0.008, a + 0.006, b - 0.006, RT - 0.05, PT + 0.012, 0.014)
        deco(p, 'kerb', kb)
        scr(p, V(GX0, (y0 + y1) / 2, 1.56), -X, True)
    scr(G['pave', 0], V(-2.0, GY0, 1.56), -Y, min_cx=0.2)
    scr(G['pave', 2], V(-2.2, GY1, 1.56), Y, min_cx=0.2)
    for key, x, y in ((('soil', 0, 0), -2.35, -2.3), (('soil', 1, 0), 1.6, -2.2), (('soil', 0, 0), -0.55, -1.9), (('soil', 0, 1), -2.2, 2.9), (('soil', 0, 1), -0.6, 2.2), (('soil', 1, 1), 1.9, 2.4)):
        anchor(G[key], V(x, y, GR), Z)
    tp = Shape()
    c = TREE
    sb(tp, c.x - 0.42, c.x + 0.42, c.y - 0.42, c.y + 0.42, PT - 0.002, PT + 0.006)
    decal(deco(G['pave', 0], 'soil_b', tp))
    gr = Shape()
    for k in range(9):
        a = -0.42 + 0.105 * k
        sb(gr, c.x + a - 0.02, c.x + a + 0.02, c.y - 0.42, c.y + 0.42, PT, PT + 0.016)
    for s in (-1, 1):
        sb(gr, c.x - 0.44, c.x + 0.44, c.y + s * 0.42 - 0.02, c.y + s * 0.42 + 0.02, PT, PT + 0.02)
    deco(G['pave', 0], 'iron', gr)
    # a drain by the kerb, and the way down to the crocodile
    dr = sb(Shape(), KX + 0.02, KX + 0.3, -3.05, -2.7, RT - 0.004, RT + 0.008, 0.003)
    for k in range(5):
        sb(dr, KX + 0.045, KX + 0.275, -3.02 + 0.065 * k, -2.995 + 0.065 * k, RT, RT + 0.016)
    deco(G['road', 0], 'iron', dr)
    c = V(2.2, 0.25, RT + 0.006)
    f = Fine().cyl(c + Z * 0.02, 0.26, 0.04, seg=28)
    p = part('manhole', 'iron', f, bev=0.006)
    rl = Shape()
    K.torus(rl, c + Z * 0.04, 0.225, 0.008, seg=28, ring=4)
    K.torus(rl, c + Z * 0.04, 0.15, 0.006, seg=24, ring=4)
    for k in range(12):
        a = k * math.pi / 6
        d = V(math.cos(a), math.sin(a), 0)
        bar(rl, c + Z * 0.04 + d * 0.16, c + Z * 0.04 + d * 0.215, 0.014, 0.012, side=V(-d.y, d.x, 0))
    deco(p, 'steel', rl)
    scr(p, c + Z * 0.04, Z, True)


# ===================================================================== under the truck =====================================================================
def wheel(name, s, y, host):
    c = T(s * 0.775, y, WZ)
    f = Fine()
    # to the screws a wheel with a flat foot, so it hides the road's screw under it
    a0 = math.acos(0.21 / WR)
    f.px.prism([c + V(-0.165, y_, z_) for y_, z_ in [(-0.21, -WR), (0.21, -WR)] + [(WR * math.cos(a), WR * math.sin(a)) for a in (-a0 + (math.pi + 2 * a0) * k / 16 for k in range(17))]], X * 0.33)
    w = 0.31

    def look(q):
        K.hoop(q, [(0.27, -w / 2), (0.41, -w / 2), (WR - 0.012, -w * 0.38), (WR - 0.012, w * 0.38), (0.41, w / 2), (0.27, w / 2)], c, axis=X, seg=32)
        for k in range(28):
            a = 2 * math.pi * k / 28
            d = V(0, math.cos(a), math.sin(a))
            t = X.cross(d)
            for e in (-1, 1):
                bar(q, c + d * (WR - 0.006) + X * e * 0.02 + t * e * 0.012, c + d * (WR - 0.006) + X * e * 0.125 + t * e * 0.03, 0.05, 0.024, side=t)
    f.look(look)
    p = part(name, 'tyre', f)
    rm, nt, rd = Shape(), Shape(), Shape()
    K.hoop(rm, [(0.2, 0.02), (0.28, 0.02), (0.285, 0.15), (0.265, 0.15), (0.2, 0.09)], c, axis=X * s, seg=28)
    rm.cyl(c + X * s * 0.06, 0.21, 0.06, axis=X, seg=24)
    rd.cyl(c + X * s * 0.105, 0.115, 0.08, axis=X * s, r2=0.09, seg=20)
    for k in range(10):
        a = 2 * math.pi * (k + 0.5) / 10
        nt.cyl(c + X * s * 0.1 + V(0, math.cos(a), math.sin(a)) * 0.16, 0.018, 0.035, axis=X, seg=6)
    deco(p, 'chrome', rm)
    deco(p, 'red', rd)
    deco(p, 'steel', nt)
    scr(p, c + X * s * 0.147, X * s, True)
    stand(host, c.x, c.y, RT)
    return p


def chassis():
    f = Fine()
    for s in (-1, 1):
        f.box(T(s * 0.24 - 0.04, -1.2, 1.98), T(s * 0.24 + 0.04, 3.12, 2.158), 0)
        f.box(T(s * 0.4 - 0.04, -3.18, 1.98), T(s * 0.4 + 0.04, -1.1, 2.158), 0)
    for y in (-1.15, 0.05, 1.05, 3.05):
        f.box(T(-0.42 if y < -1 else -0.2, y - 0.06, 1.99), T(0.42 if y < -1 else 0.2, y + 0.06, 2.16), 0)
    f.box(T(-0.44, -3.2, 2.0), T(0.44, -3.12, 2.14), 0)
    f.px.box(T(-0.2, -0.2, 2.0), T(0.2, 0.3, 2.159), 0).box(T(-0.2, 2.0, 2.0), T(0.2, 2.6, 2.159), 0)

    def look(q):
        q.tube([T(0, -1.0, 2.02), T(0, 1.9, 2.0)], [0.045, 0.045], seg=8)
        tb(q, -0.2, 0.2, -0.2, 0.3, 2.1, 2.159)
        tb(q, -0.2, 0.2, 2.0, 2.6, 2.1, 2.159)
    f.look(look)
    p = part('chassis', 'frame', f)
    ax, sp = Shape(), Shape()
    for y in AX:
        ax.cyl(T(0, y, 1.93), 0.06, 1.24, axis=X, seg=10)
        if y > 0:
            ax.blob(T(0, y, 1.93), (0.17, 0.2, 0.17), seg=14, rings=9)
        for s in (-1, 1):
            for k in range(3):
                h = 0.42 - 0.12 * k
                sp.tube([T(s * 0.52, y - h, 2.02 - 0.03 * k), T(s * 0.52, y, 1.9 - 0.03 * k + 0.06), T(s * 0.52, y + h, 2.02 - 0.03 * k)], [0.016] * 3, seg=5)
    deco(p, 'iron', ax)
    deco(p, 'steel', sp)
    ex = Shape().cyl(T(-0.55, -0.55, 1.92), 0.1, 0.7, axis=Y, seg=14).tube([T(-0.55, -0.2, 1.92), T(-0.55, 0.1, 1.88), T(-0.62, 0.35, 1.84)], [0.04] * 3, seg=8)
    deco(p, 'chrome', ex)
    anchor(p, T(0, 0.05, 2.16), Z)
    anchor(p, T(0, 2.3, 2.16), Z)
    G['chassis'] = p
    # four wheels, and legs that keep it upright while the ladder is out
    for s in (-1, 1):
        wheel('front_wheel', s, AX[0], G['road', 0])
        wheel('rear_wheel', s, AX[1], G['road', 2])
        for y, r in ((-0.55, 1), (2.88, 2)):
            c = T(s * 1.33, y, RT + 0.007)
            f = Fine()
            f.px.box(c + V(-0.165, -0.165, 0), c + V(0.165, 0.165, 0.6), 0).box(T(min(s * 0.3, s * 1.168), y - 0.07, 1.7), T(max(s * 0.3, s * 1.168), y + 0.07, 1.835), 0)

            def look(q):
                tb(q, s * 0.3, s * 1.3, y - 0.07, y + 0.07, 1.7, 1.835, 0.012)  # noqa: B023
                q.box(c + V(-0.09, -0.09, 0.14), c + V(0.09, 0.09, 0.6), 0.014)  # noqa: B023
            f.look(look)
            p = part('outrigger', 'hi', f)
            ft = Shape().cyl(c + Z * 0.1, 0.05, 0.14, seg=12).cyl(c + Z * 0.022, 0.16, 0.044, r2=0.13, seg=20)
            deco(p, 'chrome', ft)
            bk = Shape()
            for d in (X * s, -Y, Y):
                K.stripes(bk, facing(c + V(0, 0, 0.37) + d * 0.09, d), 0.15, 0.4, 0.12, 1.0, 0.5, 0.003)
            decal(deco(p, 'black', bk))
            scr(p, c + Z * 0.6, Z, True)
            stand(G['road', 1 if r == 1 else 2], c.x, c.y, RT)


# ===================================================================== the cab =====================================================================
def stripe_band(host, o, d, w, h):
    """The blue and white stripes of the emergency services."""
    fr = facing(o, d)
    decal(deco(host, 'band', Shape().box(V(-w / 2, -h / 2, -0.004), V(w / 2, h / 2, 0.004), 0, fr)))
    decal(deco(host, 'band_b', K.stripes(Shape(), fr, w, h, 0.2, 1.0, 0.5, 0.006)))


def cab_low():
    # the diesel, under the cab's floor
    f = Fine()
    y0, y1, z0, z1 = -2.86, -1.75, 2.1, 2.512
    f.px.box(T(-0.3, y0, z0), T(0.3, y1, z1), 0)

    def look(q):
        tb(q, -0.22, 0.22, y0 + 0.08, y1, z0, 2.38, 0.02)
        tb(q, -0.17, 0.17, y0 + 0.1, y1 - 0.05, 2.36, 2.46, 0.02)
        tb(q, -0.3, 0.3, y1 - 0.1, y1, z0, 2.4, 0.03)
    f.look(look)
    p = part('engine', 'engine', f)
    G['engine'] = p
    hd, pi, bl = Shape(), Shape(), Shape()
    for k in range(6):
        y = y0 + 0.2 + 0.155 * k
        tb(hd, -0.11, 0.11, y - 0.055, y + 0.055, 2.45, 2.512, 0.012)
        pi.tube([T(0.16, y, 2.42), T(0.25, y, 2.4), T(0.27, y + 0.03, 2.3)], [0.03, 0.03, 0.03], seg=7)
        bl.tube([T(-0.1, y, 2.49), T(-0.2, y + 0.02, 2.46), T(-0.25, y + 0.05, 2.34)], [0.011] * 3, seg=5)
    pi.tube([T(0.27, y0 + 0.14, 2.28), T(0.27, y1 - 0.08, 2.28)], [0.045] * 2, seg=8)
    K.turned(pi, [(0.05, -0.08), (0.11, -0.05), (0.12, 0.02), (0.07, 0.08)], T(0.3, -2.2, 2.2), axis=Y, seg=16)
    for x, z, r in ((0, 2.2, 0.1), (0.14, 2.36, 0.055), (-0.15, 2.34, 0.06)):
        bl.cyl(T(x, y0 + 0.05, z), r, 0.05, axis=Y, seg=16)
    deco(p, 'steel', hd)
    deco(p, 'copper', pi)
    deco(p, 'black', bl)
    deco(p, 'hi', Shape().cyl(T(-0.07, -2.0, 2.505), 0.04, 0.02, seg=12))
    anchor(p, T(0, -2.3, 2.512), Z)
    # the radiator with its fan, behind the grille
    f = Fine().box(T(-0.36, -3.035, 2.17), T(0.36, -2.945, 2.5), 0, step=0.3)
    p = part('radiator', 'black', f, bev=0.008)
    fn, gd = Shape(), Shape()
    for k in range(15):
        x = -0.33 + 0.047 * k
        tb(gd, x - 0.006, x + 0.006, -3.042, -3.035, 2.19, 2.48)
    for z in (2.18, 2.49):
        tb(gd, -0.37, 0.37, -3.05, -2.935, z - 0.025, z + 0.025, 0.006)
    deco(p, 'steel', gd)
    fn.cyl(T(0, -2.925, 2.34), 0.04, 0.05, axis=Y, seg=10)
    for k in range(7):
        a = 2 * math.pi * k / 7
        d = V(math.cos(a), 0, math.sin(a))
        bar(fn, T(0, -2.925, 2.34) + d * 0.03, T(0, -2.925, 2.34) + d * 0.15, 0.06, 0.008, side=V(-d.z, 0.5, d.x))
    deco(p, 'amber', fn)
    scr(p, T(0.0, -3.043, 2.33), -Y, True)
    # a fuel tank on the right, the batteries on the left, behind the crew's doors
    for s, nm, m in ((1, 'fuel_tank', 'chrome'), (-1, 'batteries', 'black')):
        f = Fine()
        f.px.box(T(min(s * 0.46, s * 0.72), -1.98, 1.92), T(max(s * 0.46, s * 0.72), -1.14, 2.49), 0)
        f.look(lambda q: tb(q, s * 0.46, s * 0.72, -1.98, -1.14, 1.92, 2.49 if s > 0 else 2.36, 0.05 if s > 0 else 0.012))  # noqa: B023
        p = part(nm, m, f)
        q = Shape()
        if s > 0:
            for y in (-1.85, -1.27):
                tb(q, 0.45, 0.728, y - 0.02, y + 0.02, 1.915, 2.495, 0.005)
            q.cyl(T(0.74, -1.4, 2.4), 0.05, 0.03, axis=X, seg=12)
            deco(p, 'iron', q)
        else:
            for y in (-1.8, -1.3):
                q.cyl(T(-0.62, y, 2.38), 0.03, 0.06, seg=8)
            deco(p, 'copper', q)
            decal(deco(p, 'hi', Shape().box(T(-0.724, -1.82, 2.2), T(-0.718, -1.3, 2.32))))
        scr(p, T(s * 0.72, -1.56, 2.14), X * s, True)
    # the bumper
    f = Fine().box(T(-1.0, -3.55, 1.78), T(1.0, CY0 - 0.006, 2.12), 0, step=0.4)
    p = part('bumper', 'trim', f, bev=0.04, seg=3)
    dk, lp = Shape(), Shape()
    tb(dk, -0.42, 0.42, -3.56, -3.54, 1.86, 2.04, 0.006)
    for s in (-1, 1):
        dk.cyl(T(s * 0.86, -3.55, 1.95), 0.075, 0.02, axis=Y, seg=16)
        lp.cyl(T(s * 0.86, -3.56, 1.95), 0.055, 0.02, axis=Y, seg=16)
        tb(dk, s * 0.98, s * 1.01, -3.5, -3.42, 1.84, 2.06, 0.004)
    deco(p, 'black', dk)
    deco(p, 'lamp', lp)
    decal(deco(p, 'hi', tb(Shape(), -0.24, 0.24, -3.568, -3.555, 1.9, 2.0, 0.003)))
    K.text(B, p, 'black', 'BR-112-W', facing(T(0, -3.568, 1.95), -Y), 0.055, 0.003)
    scr(p, T(0.6, -3.55, 1.95), -Y, True)
    scr(p, T(-0.6, -3.55, 1.95), -Y, min_cx=0.15)
    # the front with the grille and the headlights
    f = Fine().box(T(-HW, CY0, 2.13), T(HW, -3.21, 3.0), 0, step=0.3)
    p = part('cab_front', 'red', f, bev=0.03, seg=3)
    gr, sl, ch, lp, bl, am = Shape(), Shape(), Shape(), Shape(), Shape(), Shape()
    tb(gr, -0.44, 0.44, -3.362, -3.34, 2.2, 2.62, 0.01)
    for k in range(6):
        z = 2.24 + 0.066 * k
        tb(sl, -0.42, 0.42, -3.378, -3.35, z, z + 0.026, 0.004)
    for s in (-1, 1):
        tb(gr, s * 0.5, s * 0.92, -3.365, -3.34, 2.24, 2.52, 0.02)
        lp.cyl(T(s * 0.61, -3.37, 2.38), 0.082, 0.03, axis=Y, seg=18).cyl(T(s * 0.79, -3.37, 2.38), 0.066, 0.03, axis=Y, seg=16)
        for x, r in ((0.61, 0.092), (0.79, 0.076)):
            K.torus(ch, T(s * x, -3.376, 2.38), r, 0.012, axis=Y, seg=18, ring=5)
        tb(am, s * 0.55, s * 0.88, -3.37, -3.345, 2.55, 2.585, 0.004)
        tb(bl, s * 0.2, s * 0.36, -3.385, -3.35, 2.67, 2.73, 0.01)
    deco(p, 'black', gr)
    deco(p, 'chrome', sl)
    deco(p, 'chrome', ch)
    deco(p, 'lamp', lp)
    deco(p, 'amber', am)
    deco(p, 'blue', bl)
    # a badge: a flame in a ring
    K.torus(q := Shape(), T(0, -3.36, 2.83), 0.09, 0.012, axis=Y, seg=20, ring=5)
    deco(p, 'chrome', q)
    decal(deco(p, 'hi', Shape().prism([T(x, -3.356, 2.83 + h) for x, h in ((0, 0.075), (0.035, 0.02), (0.045, -0.03), (0, -0.065), (-0.045, -0.03), (-0.02, 0.0))], -Y * 0.012)))
    scr(p, T(0.64, CY0, 2.76), -Y, True)
    scr(p, T(-0.64, CY0, 2.76), -Y, min_cx=0.1)


def cab():
    f = bx(TC - 0.84, TC + 0.84, -3.19, -1.1, F0, F1, 0.4)
    fl = part('cab_floor', 'inside', f)
    decal(deco(fl, 'black', tb(Shape(), -0.8, 0.8, -2.9, -1.2, F1 - 0.002, F1 + 0.004)))
    z = F1 + 0.007
    # the windscreen, with the name over it
    f = Fine()
    f.px.box(T(-HW, CY0, 3.008), T(HW, -3.25, C1), 0)

    def look(q):
        tb(q, -HW, HW, CY0, -3.25, 3.7, C1)
        tb(q, -HW, HW, CY0, -3.25, 3.008, 3.06)
        for s in (-1, 1):
            tb(q, s * 0.88, s * HW, CY0, -3.25, 3.03, 3.75)
        tb(q, -0.02, 0.02, CY0 + 0.01, -3.26, 3.03, 3.75)
    f.look(look)
    p = part('windscreen', 'red', f, bev=0.012)
    decal(deco(p, 'glass', tb(Shape(), -0.89, 0.89, -3.31, -3.3, 3.05, 3.71)))
    K.text(B, p, 'band', 'BRANDWEER', facing(T(0, CY0 - 0.002, 3.835), -Y), 0.135, 0.012, 0.004, 1.02)
    wp = Shape()
    for x in (-0.72, 0.14):
        wp.tube([T(x, -3.36, 3.05), T(x + 0.34, -3.365, 3.32)], [0.008] * 2, seg=5)
        bar(wp, T(x + 0.2, -3.362, 3.1), T(x + 0.46, -3.362, 3.5), 0.012, 0.012)
    deco(p, 'black', wp)
    scr(p, T(0.72, CY0, 3.84), -Y, True)
    scr(p, T(-0.72, CY0, 3.84), -Y, min_cx=0.2)
    # the doors
    for s in (-1, 1):
        for nm, y0, y1, zb in (('front_door', -3.2, -2.125, 2.53), ('crew_door', -2.115, -1.1, 1.93)):
            f = Fine()
            xi, xo = s * 0.87, s * HW
            f.px.box(T(min(xi, xo), y0, zb), T(max(xi, xo), y1, C1), 0)
            zg = 3.08

            def look(q):
                q.box(T(min(xi, xo), y0, zb), T(max(xi, xo), y1, zg), 0)  # noqa: B023
                tb(q, xi, xo, y0, y1, 3.86, C1)  # noqa: B023
                tb(q, xi, xo, y0, y0 + 0.07, zg - 0.02, 3.88)  # noqa: B023
                tb(q, xi, xo, y1 - 0.07, y1, zg - 0.02, 3.88)  # noqa: B023
            f.look(look)
            d = part(nm, 'red', f, bev=0.014)
            decal(deco(d, 'glass', tb(Shape(), s * 0.905, s * 0.915, y0 + 0.06, y1 - 0.06, zg - 0.01, 3.87)))
            ym = (y0 + y1) / 2
            stripe_band(d, T(xo, ym, 2.62 if nm == 'crew_door' else 2.62), X * s, y1 - y0 - 0.03, 0.12)
            hd, bk = Shape(), Shape()
            yh = y1 - 0.16
            tb(hd, s * 0.945, s * 0.98, yh - 0.09, yh + 0.09, 2.97, 3.01, 0.01)
            tb(bk, s * 0.945, s * 0.958, yh - 0.11, yh + 0.11, 2.94, 3.04, 0.01)
            if nm == 'front_door':
                bk.tube([T(s * 0.95, y0 + 0.1, 3.7), T(s * 1.12, y0 - 0.06, 3.72), T(s * 1.14, y0 - 0.06, 3.2)], [0.014] * 3, seg=6)
                tb(bk, s * 1.06, s * 1.22, y0 - 0.1, y0 - 0.03, 3.25, 3.68, 0.02)
                K.text(B, d, 'band', '112', facing(T(xo, ym - 0.28, 2.85), X * s), 0.17, 0.008, 0.004)
                deco(d, 'chrome', tb(Shape(), s * 1.075, s * 1.205, y0 - 0.028, y0 - 0.02, 3.28, 3.65, 0.004))
            else:
                for zz in (1.98, 2.24):
                    tb(bk, s * 0.94, s * 0.956, y0 + 0.12, y1 - 0.12, zz, zz + 0.12, 0.012)
                    tb(hd, s * 0.94, s * 0.985, y0 + 0.14, y1 - 0.14, zz, zz + 0.022, 0.004)
            deco(d, 'chrome', hd)
            deco(d, 'black', bk)
            scr(d, T(xo, ym + (0.12 if nm == 'front_door' else 0), 2.84), X * s, True)
            # a black arch over the front wheel
            if nm == 'front_door':
                ar = Shape()
                n = 14
                pt = lambda r, a: T(s * 0.0, AX[0] + r * math.cos(a), WZ + r * math.sin(a) * 1.0)  # noqa: E731
                outer = [[pt(r, math.pi * (0.03 + 0.94 * k / n)) + X * s * h for r, h in ((0.49, 0.8), (0.49, 0.975), (0.545, 0.975), (0.545, 0.8))] for k in range(n + 1)]
                vs = [[ar.bm.verts.new(q) for q in row] for row in outer]
                for a, b in zip(vs, vs[1:]):
                    for k in range(4):
                        ar.bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
                for row in (vs[0], vs[-1]):
                    ar.bm.faces.new(row)
                deco(d, 'black', ar)
    # the back wall
    p = part('cab_back', 'red_b', bx(TC - HW, TC + HW, -1.093, -1.0, 1.95, C1, 0.5), bev=0.01)
    scr(p, T(-0.35, -1.093, 3.84), -Y, True)
    scr(p, T(0.35, -1.093, 3.84), -Y, min_cx=0.4)
    # inside: the dashboard, the driver, a helmet on the other seat
    c = T(0, -3.03, z)
    f = solid(c + V(-0.83, -0.16, 0), c + V(0.83, 0.16, 0.36), lambda q: q.box(c + V(-0.83, -0.16, 0.1), c + V(0.83, 0.12, 0.36), 0.05).box(c + V(-0.2, -0.1, 0), c + V(0.2, 0.16, 0.3), 0.02))
    p = part('dashboard', 'black', f)
    G['dash'] = p
    st = Shape()
    K.torus(st, c + V(0.5, 0.2, 0.4), 0.15, 0.015, axis=V(0, -0.75, 0.65) * -1, seg=20, ring=5)
    st.tube([c + V(0.5, 0.08, 0.28), c + V(0.5, 0.2, 0.4)], [0.02] * 2, seg=6)
    K.spokes(st, c + V(0.5, 0.2, 0.4), V(0, 0.75, -0.65), 0.14, 4, 0.02, 0.01)
    deco(p, 'rubber', st)
    deco(p, 'screen', Shape().box(c + V(-0.14, 0.112, 0.18), c + V(0.14, 0.13, 0.32), 0.004).box(c + V(0.38, 0.115, 0.26), c + V(0.62, 0.126, 0.33), 0.002))
    scr(p, c + V(-0.3, -0.02, 0.362), Z, True)
    stand(fl, c.x - 0.3, c.y + 0.01, F1)

    def chair(name, c, w, mc=0.0, top=1.0, who=None):
        f = Fine()
        f.px.box(c + V(-w, -0.24, 0), c + V(w, 0.24, 0.32), 0).box(c + V(-w, 0.13, 0.3), c + V(w, 0.24, 0.82), 0)
        if who:
            f.px.box(c + V(-0.19, -0.16, 0.31), c + V(0.19, 0.2, top), 0)
        f.look(lambda q: q.box(c + V(-w, -0.24, 0.16), c + V(w, 0.2, 0.32), 0.04).box(c + V(-w, 0.13, 0.26), c + V(w, 0.24, 0.8), 0.04).box(c + V(-w + 0.06, -0.14, 0), c + V(w - 0.06, 0.16, 0.18), 0))
        p = part(name, 'iron', f, mc)
        stand(fl, c.x, c.y, F1, mc)
        return p
    c = T(0.5, -2.4, z)
    p = chair('driver', c, 0.21, top=1.0, who=1)
    up = K.human(B, p, at_(c + Z * 0.31, 0, 1.42), 'kit', trousers='kit', lean=4, arms=((-0.09, -0.24, 0.17), (0.09, -0.24, 0.17)))
    bands(p, up)
    scr(p, c + V(0, 0.0, 1.0), Z, True)
    c = T(-0.5, -2.4, z)
    p = chair('seat', c, 0.21)
    helmet(p, at_(c + V(0, -0.03, 0.4), 0, 1.42) @ Matrix.Translation((0, 0, -0.4)))
    scr(p, c + V(0, 0.185, 0.805), Z, True)
    # the bench: a colleague and the dog
    c = T(-0.46, -1.52, z)
    p = chair('crew', c, 0.36, top=1.0, who=1)
    up = K.human(B, p, at_(c + Z * 0.31, 8, 1.42), 'kit', trousers='kit', hair='hair_b', style='long', lean=3, arms=((-0.12, -0.2, 0.06), (0.2, -0.16, 0.2)))
    bands(p, up)
    scr(p, c + V(0, 0.0, 1.0), Z, True)
    dalmatian(T(0.42, -1.52, z), fl, chair)
    # the roof with its lights
    f = Fine().box(T(-HW, CY0, R0), T(HW, -1.0, R1), 0, step=0.4)
    r = part('cab_roof', 'red', f, bev=0.045, seg=3)
    hn = Shape()
    for x in (-0.78, 0.78):
        K.turned(hn, [(0.02, -0.2), (0.022, 0.05), (0.05, 0.17), (0.07, 0.2)], T(x, -1.62, R1 + 0.07), axis=-Y, seg=12)
        tb(hn, x - 0.02, x + 0.02, -1.6, -1.54, R1 - 0.01, R1 + 0.06)
    deco(r, 'chrome', hn)
    scr(r, T(0.7, -1.2, R1), Z, min_cx=0.25)
    scr(r, T(-0.7, -1.2, R1), Z, min_cx=0.35)
    c = T(0, -2.9, R1 + 0.006)
    f = solid(c + V(-0.72, -0.18, 0), c + V(0.72, 0.18, 0.2), lambda q: q.box(c + V(-0.7, -0.15, 0), c + V(0.7, 0.15, 0.06), 0.012).box(c + V(-0.2, -0.14, 0.04), c + V(0.2, 0.14, 0.2), 0.02))
    p = part('light_bar', 'trim', f)
    bl = Shape()
    for s in (-1, 1):
        bl.box(c + V(min(s * 0.22, s * 0.7), -0.14, 0.05), c + V(max(s * 0.22, s * 0.7), 0.14, 0.2), 0.045)
    deco(p, 'blue', bl)
    scr(p, c + Z * 0.2, Z, True)
    anchor(r, c - Z * 0.006, Z)
    c = T(0, -1.95, R1 + 0.006)
    f = solid(c + V(-0.36, -0.3, 0), c + V(0.36, 0.3, 0.17), lambda q: q.box(c + V(-0.36, -0.3, 0), c + V(0.36, 0.3, 0.16), 0.045))
    p = part('air_conditioner', 'trim', f)
    fn = Shape().cyl(c + Z * 0.16, 0.2, 0.012, seg=24)
    deco(p, 'black', fn)
    gd = Shape()
    for q in (0.08, 0.14, 0.2):
        K.torus(gd, c + Z * 0.17, q, 0.006, seg=20, ring=4)
    deco(p, 'steel', gd)
    scr(p, c + Z * 0.17, Z, True)
    anchor(r, c - Z * 0.006, Z, 0.1)


# ===================================================================== who's there =====================================================================
def bands(host, up, h=(0.1, 0.2), r=0.113):
    """Bright bands round the coat of someone made with K.human(), in the frame it gave back."""
    q = Shape()
    for z in h:
        t = Shape()
        K.torus(t, V(0, 0, z), r - (0.006 if z > 0.15 else 0), 0.012, seg=18, ring=4)
        place(t, Matrix.Diagonal((1, 0.82, 1, 1)))
        me = bpy.data.meshes.new('t')
        t.bm.to_mesh(me)
        t.bm.free()
        q.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    deco(host, 'hi', place(q, up))


def helmet(host, up, m='helmet', k=1.0):
    """A fire helmet on the head at (0, 0, 0.4) of a frame."""
    c = V(0, 0.005, 0.425)
    q = Shape().blob(c, (0.1, 0.108, 0.088), seg=16, rings=9, shape=lambda v: V(v.x, v.y, max(v.z, -0.25)))
    q.cyl(c + V(0, 0, -0.018), 0.118, 0.014, seg=20)
    q.box(c + V(-0.012, -0.09, 0.05), c + V(0.012, 0.1, 0.098), 0.006)
    deco(host, m, place(q, up))
    vz = Shape()
    n = 8
    vs = [[vz.bm.verts.new(V(0.104 * math.sin(a), 0.005 - 0.108 * math.cos(a), z)) for z in (0.418, 0.468)] for a in (math.pi * 0.62 * (i / n - 0.5) * 1.6 for i in range(n + 1))]
    for a, b in zip(vs, vs[1:]):
        vz.bm.faces.new((a[0], b[0], b[1], a[1]))
    decal(deco(host, 'black', place(vz, up)))


def fire_dress(mat='helmet', extra=None):
    """dress() for K.person(): bright bands and a helmet."""
    def dress(p, k):
        q = Shape()
        for z, r in ((0.3, 0.128), (0.42, 0.122)):
            t = Shape()
            K.torus(t, V(0, 0, z * k), r * k, 0.012 * k, seg=20, ring=4)
            place(t, Matrix.Diagonal((1, 0.82, 1, 1)))
            me = bpy.data.meshes.new('t')
            t.bm.to_mesh(me)
            t.bm.free()
            q.bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        for s in (-1, 1):
            K.torus(q, V(s * 0.058, 0, 0.1) * k, 0.055 * k, 0.01 * k, seg=12, ring=4)
        deco(p, 'hi', q)
        deco(p, 'black', Shape().blob(V(-0.056, -0.025, 0.025) * k, (0.055 * k, 0.085 * k, 0.032 * k), seg=9, rings=5).blob(V(0.056, -0.025, 0.025) * k, (0.055 * k, 0.085 * k, 0.032 * k), seg=9, rings=5))
        helmet(p, Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, 0.225)), mat)
        if extra:
            extra(p, k)
    return dress


def dalmatian(c, fl, chair):
    p = chair('dalmatian', c, 0.3, top=0.95, who=1)
    g = at_(c + Z * 0.32, 10, 1.25)
    d, k, r = Shape(), Shape(), Shape()
    K.blend(d, [(V(0, 0.06, 0.1), (0.11, 0.13, 0.1)), (V(0, 0.0, 0.21), (0.08, 0.085, 0.12)), (V(0, -0.02, 0.36), (0.045, 0.05, 0.08)), (V(0, -0.05, 0.42), (0.075, 0.07, 0.066)), (V(0, -0.135, 0.4), (0.042, 0.07, 0.036))], 0.035)
    for s in (-1, 1):
        d.tube([V(s * 0.05, -0.05, 0.22), V(s * 0.055, -0.09, 0.02)], [0.036, 0.026], seg=8)
        d.blob(V(s * 0.055, -0.11, 0.018), (0.032, 0.045, 0.02), seg=8, rings=5)
        k.blob(V(s * 0.085, -0.03, 0.41), (0.02, 0.036, 0.06), seg=8, rings=6)
        k.blob(V(s * 0.032, -0.108, 0.437), (0.01, 0.008, 0.012), seg=6, rings=4)
    k.blob(V(0, -0.2, 0.413), (0.02, 0.014, 0.014), seg=8, rings=5)
    for x, y, z, w in ((0.07, -0.02, 0.24, 0.022), (-0.06, -0.05, 0.19, 0.018), (0.0, -0.075, 0.25, 0.016), (0.095, 0.06, 0.13, 0.024), (-0.09, 0.03, 0.12, 0.022), (0.03, -0.07, 0.15, 0.015), (-0.04, -0.06, 0.31, 0.014), (0.045, 0.03, 0.46, 0.016), (0.06, -0.09, 0.1, 0.013), (0.105, 0.0, 0.08, 0.018), (-0.02, -0.105, 0.475, 0.013)):
        k.blob(V(x, y, z), (w, w * 0.9, w), seg=7, rings=5)
    K.torus(r, V(0, -0.015, 0.33), 0.06, 0.012, axis=V(0, -0.3, 1), seg=16, ring=5)
    deco(p, 'dog', place(d, g))
    deco(p, 'black', place(k, g))
    deco(p, 'red', place(r, g))
    helmet(p, g @ Matrix.Translation((0, -0.045, 0.065)) @ Matrix.Scale(0.78, 4) @ Matrix.Translation((0, 0, 0.09)), 'helmet')
    scr(p, c + V(0, 0.0, 0.95), Z, True)


# ===================================================================== the body =====================================================================
LOCK = {'a': (BY0 + 0.05, 0.08), 'b': (0.13, BYM - 0.05), 'c': (BYM + 0.055, 2.44), 'd': (2.49, BY1 - 0.045)}   # the lockers along the side


def body():
    for k, (y0, y1) in enumerate(((BY0, 1.1), (1.106, 3.15))):
        G['sub', k] = part('subframe', 'iron', bx(TC - 0.33, TC + 0.33, y0, y1, SF0, SF1, 0.5), bev=0.008)
    z = SF1 + 0.006
    # the water tank
    y0, y1 = BY0 + 0.02, 1.08
    f = Fine()
    f.px.box(T(-0.32, y0, z), T(0.32, y1, 3.4), 0)
    f.look(lambda q: q.box(T(-0.31, y0 + 0.01, z), T(0.31, y1 - 0.01, 3.34), 0.05))
    p = part('water_tank', 'tank', f)
    rb = Shape()
    for k in range(5):
        y = y0 + 0.2 + 0.42 * k
        tb(rb, -0.325, 0.325, y - 0.03, y + 0.03, z + 0.02, 3.36, 0.012)
    deco(p, 'tank_b', rb)
    deco(p, 'steel', Shape().cyl(T(0, 0.55, 3.36), 0.16, 0.05, seg=20).cyl(T(0, 0.55, 3.39), 0.1, 0.04, seg=16))
    scr(p, T(0, -0.25, 3.36), Z, True)
    K.text(B, p, 'band', 'WATER', facing(T(0.312, 0.05, 2.9), X), 0.2, 0.01, 0.005)
    stand(G['sub', 0], TC, 0.0, SF1)
    # the pump
    y0, y1 = 1.24, 2.4
    c = T(0, 1.75, z)
    f = Fine()
    f.px.box(T(-0.31, y0, z), T(0.31, y1, 3.12), 0)

    def pump(q):
        tb(q, -0.24, 0.24, y0 + 0.05, y1 - 0.05, z, z + 0.08, 0.012)
        K.turned(q, [(0.12, -0.2), (0.27, -0.12), (0.29, 0.0), (0.27, 0.12), (0.1, 0.22)], c + V(0, -0.05, 0.38), axis=Y, seg=24)
        q.cyl(c + V(0, 0.32, 0.38), 0.13, 0.36, axis=Y, seg=16)
    f.look(pump)
    p = part('pump', 'red_b', f)
    pi, wh = Shape(), Shape()
    pi.tube([c + V(0, -0.05, 0.6), c + V(0, -0.05, 0.72), c + V(0, 0.12, 0.76), c + V(0, 0.45, 0.76)], [0.07] * 4, seg=12)
    for s in (-1, 1):
        pi.tube([c + V(0, 0.45 if s > 0 else 0.2, 0.76), c + V(s * 0.2, 0.45 if s > 0 else 0.2, 0.76), c + V(s * 0.24, 0.45 if s > 0 else 0.2, 0.62)], [0.05] * 3, seg=10)
        K.torus(wh, c + V(s * 0.17, 0.45 if s > 0 else 0.2, 0.0) + Z * 0.8, 0.06, 0.011, seg=14, ring=5)
    pi.cyl(c + V(0, -0.33, 0.38), 0.1, 0.2, axis=Y, seg=16)
    for k in range(6):
        a = k * math.pi / 3
        wh.cyl(c + V(0.2 * math.cos(a), -0.2, 0.38 + 0.2 * math.sin(a)), 0.018, 0.05, axis=Y, seg=6)
    deco(p, 'brass', pi)
    deco(p, 'steel', wh)
    scr(p, T(0, 1.4, 3.125), Z, True)
    deco(p, 'steel', Shape().cyl(T(0, 1.4, 3.1), 0.14, 0.04, seg=16).cyl(T(0, 1.4, 2.95), 0.03, 0.3, seg=8))
    stand(G['sub', 1], TC, 1.8, SF1)
    # the hose reel, at the back
    c = T(0, 2.78, z + 0.36)
    f = Fine()
    f.px.box(T(-0.31, 2.46, z), T(0.31, 3.1, z + 0.72), 0)

    def reel(q):
        for s in (-1, 1):
            q.cyl(c + X * s * 0.26, 0.31, 0.03, axis=X, seg=26)
            q.prism([c + V(s * 0.29, -0.2, -0.36), c + V(s * 0.29, 0.2, -0.36), c + V(s * 0.29, 0.05, 0.06), c + V(s * 0.29, -0.05, 0.06)], X * s * 0.02)
    f.look(reel)
    p = part('hose_reel', 'steel', f)
    hs = Shape()
    for lay, r in enumerate((0.21, 0.255)):
        for k in range(8 - lay):
            K.torus(hs, c + X * (-0.21 + 0.06 * k + 0.03 * lay), r, 0.031, axis=X, seg=22, ring=5)
    deco(p, 'hose_c', hs)
    scr(p, c + Z * 0.32, Z, True)
    deco(p, 'steel', tb(Shape(), -0.27, 0.27, 2.68, 2.88, z + 0.655, z + 0.68, 0.004))
    stand(G['sub', 1], TC, 2.62, SF1)
    frames()
    deck()


def frames():
    zs = 2.56     # the shelf
    for s in (-1, 1):
        for k, (y0, y1) in enumerate(((BY0, BYM - e_), (BYM + e_, BY1))):
            f = Fine()

            def b(xa, xb, ya, yb, za, zb):
                f.box(T(min(s * xa, s * xb), ya, za), T(max(s * xa, s * xb), yb, zb), 0)  # noqa: B023
            b(0.34, 0.385, y0, y1, SF1 + 0.012, L2)
            b(0.34, HW, y0, y1, L1 + 0.003, L2)
            if k == 0:
                b(0.38, HW, y0, y1, 1.86, L0)
                b(0.38, HW, y0, y0 + 0.045, L0 - 0.01, L1 + 0.02)
                b(0.38, HW, 0.085, 0.125, L0 - 0.01, L1 + 0.02)
                b(0.38, HW, y1 - 0.04, y1, L0 - 0.01, L1 + 0.02)
                for q in ('a', 'b'):
                    b(0.38, 0.85, LOCK[q][0] - 0.01, LOCK[q][1] + 0.01, zs, zs + 0.04)
            else:
                b(0.38, HW, y0, y1 - 0.7, 2.57, 2.65)
                b(0.38, HW, y0, y0 + 0.045, 2.6, L1 + 0.02)
                b(0.38, HW, 2.445, 2.485, 1.9, L1 + 0.02)
                b(0.38, HW, 2.46, y1, 1.86, L0)
                b(0.38, HW, y1 - 0.04, y1, L0 - 0.01, L1 + 0.02)
                b(0.38, 0.85, 2.48, y1 - 0.03, zs, zs + 0.04)
            p = part('locker_frame', 'red', f, bev=0.012)
            G['frame', s, k] = p
            ym = (y0 + y1) / 2
            # the name along the top, a bright stripe along the bottom
            fr = facing(T(s * HW, ym, (L1 + L2) / 2 + 0.01), X * s)
            K.text(B, p, 'band', 'BRANDWEER' if (k == 0) == (s > 0) else 'AMSTERDAM', fr, 0.2, 0.012, 0.005, 1.06)
            if k == 0:
                stripe_band(p, T(s * HW, ym, 1.905), X * s, y1 - y0 - 0.04, 0.085)
            else:
                stripe_band(p, T(s * HW, 2.83, 1.905), X * s, 0.7, 0.085)
                # a wheel arch
                ar = Shape()
                n = 14
                pt = lambda r, a: T(0, AX[1] + r * math.cos(a), WZ + r * math.sin(a))  # noqa: E731
                vs = [[ar.bm.verts.new(pt(r, math.pi * (0.0 + k_ / n)) + X * s * h) for r, h in ((0.49, 0.6), (0.49, 0.975), (0.545, 0.975), (0.545, 0.6))] for k_ in range(n + 1)]
                for a, c in zip(vs, vs[1:]):
                    for i in range(4):
                        ar.bm.faces.new((a[i], a[(i + 1) % 4], c[(i + 1) % 4], c[i]))
                for row in (vs[0], vs[-1]):
                    ar.bm.faces.new(row)
                deco(p, 'black', ar)
            lp = Shape()
            for y in (y0 + 0.5, y1 - 0.5):
                tb(lp, s * 0.945, s * 0.957, y - 0.05, y + 0.05, L2 - 0.055, L2 - 0.02, 0.003)
            deco(p, 'amber', lp)
        shutters(s)
    gear()


def shutters(s):
    for q, (y0, y1) in LOCK.items():
        z0 = (2.66 if q == 'c' else L0 + 0.006)
        z1 = L1 - 0.004
        xi, xo = s * 0.872, s * 0.93
        f = Fine()
        f.px.box(T(min(xi, xo), y0, z0), T(max(xi, xo), y1, z1), 0)

        def look(t):
            n = round((z1 - z0 - 0.07) / 0.062)  # noqa: B023
            tb(t, xi, s * 0.906, y0, y1, z0, z1)  # noqa: B023
            for k in range(n):
                a = z0 + 0.07 + (z1 - z0 - 0.07) * k / n  # noqa: B023
                h = (z1 - z0 - 0.07) / n  # noqa: B023
                t.prism([T(s * 0.9, y0 + 0.012, a + 0.004), T(s * 0.924, y0 + 0.012, a + 0.014), T(s * 0.924, y0 + 0.012, a + h - 0.014), T(s * 0.9, y0 + 0.012, a + h - 0.004)], Y * (y1 - y0 - 0.024))  # noqa: B023
        f.look(look)
        p = part('shutter', 'shutter', f)
        ym = (y0 + y1) / 2
        hd = Shape()
        tb(hd, s * 0.9, s * 0.955, y0 + 0.01, y1 - 0.01, z0, z0 + 0.06, 0.01)
        deco(p, 'hi', hd)
        zz = 2.93 if q in 'cd' else 2.72
        deco(p, 'shutter_b', Shape().cyl(T(s * 0.92, ym, zz), 0.24, 0.018, axis=X, seg=22))
        scr(p, T(s * 0.93, ym, zz), X * s, True)
        if q in 'ab':
            scr(p, T(s * 0.926, ym + 0.02, 2.17), X * s, min_cx=0.45)


def coil(sh, c, r, w=0.05, turns=4, axis=X, core=0.05):
    """A flat hose rolled up."""
    n = turns
    for k in range(n):
        a = core + (r - core) * k / n
        b = core + (r - core) * (k + 0.82) / n
        K.hoop(sh, [(a, -w), (b, -w), (b, w), (a, w)], c, axis=axis, seg=22)
    return sh


def gear():
    xb, xf = 0.391, 0.72                     # the back and the front of what's in a locker
    lo, hi = L0 + 0.006, 2.606               # on the locker's floor, and on its shelf

    def item(name, m, s, q, z0, h, look, w=None, sw=None, mc=0.0, zs=None):
        """A piece of equipment in locker q, a plain box to the screws; look(shape, ym) draws it in truck coordinates (x mirrored by s)."""
        y0, y1 = LOCK[q]
        ym = (y0 + y1) / 2
        w = w or (y1 - y0) / 2 - 0.035
        f = Fine()
        f.px.box(T(min(s * xb, s * xf), ym - w, z0), T(max(s * xb, s * xf), ym + w, z0 + h), 0)
        f.look(lambda t: look(t, ym))
        p = part(name, m, f, mc)
        zz = zs or z0 + h / 2
        scr(p, T(s * xf, ym + (sw or 0), zz), X * s, True, mc)
        anchor(G['frame', s, 0 if q in 'ab' else 1], T(s * 0.385, ym, z0 + h / 2), X * s, mc)
        return p, ym

    def plate_(p, s, y, z, r=0.13, m='steel'):
        deco(p, m, Shape().cyl(T(s * (xf - 0.012), y, z), r, 0.02, axis=X, seg=18))

    # ----- on the right, the side you see first
    s = 1
    p, y = item('hoses', 'hose', s, 'a', lo, 0.56, lambda t, y: [coil(t, T(0.62, y - 0.25, lo + 0.225), 0.215, 0.07), coil(t, T(0.47, y - 0.25, lo + 0.225), 0.215, 0.05)])
    coil(q := Shape(), T(0.62, y + 0.23, lo + 0.225), 0.215, 0.07)
    deco(p, 'hose_b', q)
    nz = Shape()
    for a in (-0.3, 0.0, 0.3):
        K.turned(nz, [(0.035, -0.12), (0.042, -0.04), (0.028, 0.0), (0.022, 0.1), (0.03, 0.13)], T(0.6, y + a, lo + 0.49), axis=Y, seg=12)
    deco(p, 'brass', nz)
    plate_(p, s, y, lo + 0.28)
    # the other cat, asleep on the folded hose
    ya, yb = LOCK['a']
    c = T(0.56, (ya + yb) / 2 + 0.2, hi)
    f = Fine()
    f.px.box(T(xb, ya + 0.04, hi), T(xf, yb - 0.04, hi + 0.25), 0)

    def folds(t):
        for k in range(5):
            t.box(T(xb + 0.01, ya + 0.06 + 0.02 * (k % 2), hi + 0.05 * k), T(xf - 0.01, yb - 0.08 + 0.02 * (k % 2), hi + 0.05 * k + 0.043), 0.012)
    f.look(folds)
    h = part('folded_hose', 'hose', f)
    deco(h, 'hose_b', Shape().box(T(xb + 0.05, ya + 0.17, hi - 0.002), T(xf - 0.004, ya + 0.21, hi + 0.25), 0.004))
    scr(h, T(xf, ya + 0.19, hi + 0.165), X, True)
    p = K.cat(B, 'sleeping_cat', c + Z * 0.256, 90, 'cat_b', 'white', 'curl', 1.12)
    bpy.data.objects.remove([o for o in p.children if o.name.startswith('screw')][0])
    # its screw points out of the locker
    p_ = [o for o in p.children if o.name.endswith('_proxy')][0]
    nb = Shape().box(T(xb, c.y - 0.22, hi + 0.256), T(xf, c.y + 0.22, hi + 0.5), 0).finish('tmp', B.M['cat_b'])
    p_.data = nb.data
    p_.matrix_world = Matrix.Identity(4)
    bpy.data.objects.remove(nb)
    bpy.context.view_layer.update()
    scr(p, T(xf, c.y, hi + 0.38), X, True)

    def generator(t, y):
        tb(t, 0.42, 0.7, y - 0.33, y + 0.33, lo + 0.08, lo + 0.34, 0.03)
    p, y = item('generator', 'red_b', s, 'b', lo, 0.56, generator)
    q, k = Shape(), Shape()
    for a in (-0.38, 0.38):
        for x in (0.43, 0.69):
            q.tube([T(x, y + a, lo), T(x, y + a, lo + 0.48)], [0.016] * 2, seg=6)
        q.tube([T(0.43, y + a, lo + 0.48), T(0.69, y + a, lo + 0.48)], [0.016] * 2, seg=6)
    for x in (0.43, 0.69):
        for z in (lo + 0.02, lo + 0.48):
            q.tube([T(x, y - 0.38, z), T(x, y + 0.38, z)], [0.016] * 2, seg=6)
    tb(k, 0.45, 0.67, y - 0.2, y + 0.16, lo + 0.33, lo + 0.43, 0.03)
    k.cyl(T(0.7, y + 0.2, lo + 0.18), 0.085, 0.02, axis=X, seg=18)
    deco(p, 'chrome', q)
    deco(p, 'black', k)
    plate_(p, s, y - 0.12, lo + 0.25, 0.14)

    def jaws(t, y):
        tb(t, 0.47, 0.64, y - 0.42, y + 0.05, hi + 0.16, hi + 0.33, 0.05)
        t.tube([T(0.56, y - 0.3, hi + 0.3), T(0.56, y - 0.3, hi + 0.45), T(0.56, y - 0.05, hi + 0.45), T(0.56, y - 0.05, hi + 0.3)], [0.02] * 4, seg=7)
    p, y = item('jaws_of_life', 'tool', s, 'b', hi, 0.5, jaws, zs=hi + 0.25, sw=-0.17)
    q = Shape()
    for a in (-1, 1):
        z = hi + 0.245
        q.prism([T(0.53, y + 0.03, z + a * 0.02), T(0.53, y + 0.08, z + a * 0.1), T(0.53, y + 0.3, z + a * 0.13), T(0.53, y + 0.42, z + a * 0.015), T(0.53, y + 0.3, z + a * 0.055), T(0.53, y + 0.12, z + a * 0.02)], X * 0.06)
    tb(q, 0.42, 0.7, y - 0.44, y + 0.44, hi, hi + 0.05, 0.01)
    for a in (-0.36, 0.0, 0.36):
        tb(q, 0.44, 0.66, y + a - 0.02, y + a + 0.02, hi + 0.04, hi + 0.13)
    deco(p, 'steel', q)
    plate_(p, s, y - 0.17, hi + 0.25)

    def cylinders(t, y):
        for k in range(4):
            K.turned(t, [(0.02, -0.17), (0.075, -0.15), (0.11, -0.09), (0.11, 0.09), (0.085, 0.13), (0.03, 0.15)], T(0.555, y - 0.41 + 0.273 * k, 2.66 + 0.13), axis=X, seg=18)
            if k < 3:
                K.turned(t, [(0.02, -0.17), (0.075, -0.15), (0.11, -0.09), (0.11, 0.09), (0.085, 0.13), (0.03, 0.15)], T(0.555, y - 0.273 + 0.273 * k, 2.66 + 0.355), axis=X, seg=18)
    p, y = item('air_cylinders', 'bottle', s, 'c', 2.656, 0.49, cylinders, zs=2.66 + 0.24)
    q = Shape()
    for k in range(4):
        q.cyl(T(0.71, y - 0.41 + 0.273 * k, 2.79), 0.03, 0.03, axis=X, seg=10)
        if k < 3:
            q.cyl(T(0.71, y - 0.273 + 0.273 * k, 3.015), 0.03, 0.03, axis=X, seg=10)
    deco(p, 'black', q)

    def ext(t, y):
        for a in (-0.13, 0.13):
            t.lathe([(0.085, 0), (0.095, 0.03), (0.095, 0.36), (0.06, 0.42), (0.03, 0.44)], T(0.57, y + a, lo), seg=18)
    p, y = item('extinguishers', 'red', s, 'd', lo, 0.56, ext, zs=lo + 0.24)
    q = Shape()
    for a in (-0.13, 0.13):
        q.tube([T(0.6, y + a, lo + 0.45), T(0.68, y + a, lo + 0.42), T(0.69, y + a, lo + 0.16)], [0.014] * 3, seg=6)
        tb(q, 0.52, 0.66, y + a - 0.015, y + a + 0.015, lo + 0.45, lo + 0.5, 0.004)
        q.cyl(T(0.57, y + a, lo + 0.45), 0.024, 0.04, seg=8)
    deco(p, 'black', q)
    plate_(p, s, y, lo + 0.24, 0.12)
    p, y = item('first_aid', 'aid', s, 'd', hi, 0.42, lambda t, y: tb(t, 0.44, xf, y - 0.24, y + 0.24, hi, hi + 0.4, 0.035), zs=hi + 0.2)
    q = Shape()
    for a in (-0.16, 0.16):
        tb(q, xf - 0.004, xf + 0.004, y + a - 0.05, y + a + 0.05, hi + 0.3, hi + 0.33)
        tb(q, xf - 0.004, xf + 0.004, y + a - 0.015, y + a + 0.015, hi + 0.265, hi + 0.365)
    decal(deco(p, 'white', q))
    # ----- on the left
    s = -1

    def fan(t, y):
        K.hoop(t, [(0.25, -0.1), (0.27, -0.1), (0.27, 0.1), (0.25, 0.1)], T(-0.58, y, lo + 0.285), axis=X, seg=28)
        tb(t, -0.7, -0.44, y - 0.2, y + 0.2, lo, lo + 0.03, 0.006)
    p, y = item('fan', 'hi', s, 'a', lo, 0.57, fan, zs=lo + 0.285)
    q = Shape()
    for r in (0.08, 0.14, 0.2):
        K.torus(q, T(-0.69, y, lo + 0.285), r, 0.005, axis=X, seg=22, ring=4)
    K.spokes(q, T(-0.69, y, lo + 0.285), X, 0.25, 8, 0.01, 0.008)
    for k in range(6):
        a = k * math.pi / 3
        d = V(0, math.cos(a), math.sin(a))
        bar(q, T(-0.57, y, lo + 0.285) + d * 0.04, T(-0.57, y, lo + 0.285) + d * 0.23, 0.09, 0.01, side=V(0.6, -d.z, d.y))
    deco(p, 'black', q)
    plate_(p, s, y, lo + 0.285, 0.1)
    # tins of cat food: this isn't the first time

    def tins(t, y):
        for r in range(3):
            for k in range(6 - r):
                for x in ((-0.65, -0.49) if r == 0 else (-0.65,)):
                    t.cyl(T(x, y - 0.4 + 0.155 * k + 0.0775 * r + 0.01, hi + 0.075 + 0.145 * r), 0.07, 0.138, seg=16)
    p, y = item('cat_food', 'tin', s, 'a', hi, 0.46, tins, zs=hi + 0.22)
    q, w = Shape(), Shape()
    for r in range(3):
        for k in range(6 - r):
            for x in ((-0.65, -0.49) if r == 0 else (-0.65,)):
                c = T(x, y - 0.4 + 0.155 * k + 0.0775 * r + 0.01, hi + 0.075 + 0.145 * r)
                q.cyl(c + Z * 0.066, 0.072, 0.01, seg=16)
                q.cyl(c - Z * 0.066, 0.072, 0.01, seg=16)
            f_ = facing(c + X * -0.071 if x == -0.65 else T(-0.65, c.y, c.z) + X * -0.071, -X)
            w.blob(f_ @ V(0, -0.012, 0), (0.006, 0.026, 0.022), seg=8, rings=5)
            for a in (-1, 1):
                w.cyl(f_ @ V(a * 0.016, 0.016, 0), 0.011, 0.022, r2=0.002, seg=5)
    deco(p, 'chrome', q)
    deco(p, 'white', w)

    def saw(t, y):
        tb(t, -0.68, -0.46, y - 0.38, y - 0.02, lo + 0.08, lo + 0.3, 0.04)
        t.tube([T(-0.57, y - 0.32, lo + 0.28), T(-0.57, y - 0.28, lo + 0.42), T(-0.57, y - 0.02, lo + 0.42), T(-0.57, y + 0.0, lo + 0.25)], [0.018] * 4, seg=7)
    p, y = item('saw', 'orange', s, 'b', lo, 0.56, saw, sw=-0.2, zs=lo + 0.26)
    q = Shape()
    q.cyl(T(-0.6, y + 0.24, lo + 0.24), 0.2, 0.014, axis=X, seg=32)
    for k in range(20):
        a = k * math.pi / 10
        bar(q, T(-0.6, y + 0.24, lo + 0.24) + V(0, math.cos(a), math.sin(a)) * 0.19, T(-0.6, y + 0.24, lo + 0.24) + V(0, math.cos(a + 0.09), math.sin(a + 0.09)) * 0.222, 0.02, 0.016, side=X)
    tb(q, -0.63, -0.55, y - 0.04, y + 0.24, lo + 0.2, lo + 0.28, 0.012)
    tb(q, -0.7, -0.42, y - 0.42, y + 0.42, lo, lo + 0.03, 0.006)
    deco(p, 'steel', q)
    plate_(p, s, y - 0.2, lo + 0.26, 0.12)
    # helmets on a shelf
    p, y = item('helmets', 'inside', s, 'b', hi, 0.44, lambda t, y: tb(t, -0.71, -0.42, y - 0.46, y + 0.46, hi, hi + 0.06, 0.01), zs=hi + 0.2, sw=0.0)
    for a, m in ((-0.33, 'helmet'), (0.0, 'helmet_b'), (0.33, 'helmet')):
        helmet(p, at_(T(-0.56, y + a, hi + 0.07), -90, 1.3) @ Matrix.Translation((0, 0, -0.4)), m)

    def coats(t, y):
        for k in range(5):
            a = y - 0.42 + 0.21 * k
            t.prism([T(-0.7 + 0.02 * (k % 2), a + dy, 2.672 + dz) for dy, dz in ((-0.085, 0), (0.085, 0), (0.07, 0.36), (0.02, 0.41), (-0.02, 0.41), (-0.07, 0.36))], X * 0.24, 0.015)
    p, y = item('coats', 'kit', s, 'c', 2.656, 0.49, coats, zs=2.93, sw=0.0)
    q = Shape()
    for k in range(5):
        a = y - 0.42 + 0.21 * k
        for h in (0.06, 0.2):
            tb(q, -0.709 + 0.02 * (k % 2), -0.45, a - 0.09, a + 0.09, 2.672 + h, 2.672 + h + 0.035)
    deco(p, 'hi', q)
    q = Shape().tube([T(-0.57, y - 0.56, 3.1), T(-0.57, y + 0.56, 3.1)], [0.013] * 2, seg=6)
    deco(p, 'chrome', q)

    def cones(t, y):
        for a in (-0.13, 0.13):
            for k in range(3):
                t.cyl(T(-0.57, y + a, lo + 0.17 + 0.075 * k), 0.1, 0.3, r2=0.018, seg=16)
    p, y = item('cones', 'orange', s, 'd', lo, 0.56, cones, zs=lo + 0.26)
    q = Shape()
    for a in (-0.13, 0.13):
        tb(q, -0.69, -0.45, y + a - 0.12, y + a + 0.12, lo, lo + 0.025, 0.006)
        q.cyl(T(-0.57, y + a, lo + 0.4), 0.043, 0.06, r2=0.033, seg=16)
    deco(p, 'white', q)
    plate_(p, s, y, lo + 0.26, 0.12)
    p, y = item('toolbox', 'tool_b', s, 'd', hi, 0.42, lambda t, y: tb(t, -xf, -0.42, y - 0.25, y + 0.25, hi, hi + 0.3, 0.02), zs=hi + 0.18)
    q = Shape()
    tb(q, -xf - 0.004, -0.415, y - 0.255, y + 0.255, hi + 0.2, hi + 0.215)
    q.tube([T(-0.57, y - 0.16, hi + 0.29), T(-0.57, y - 0.13, hi + 0.38), T(-0.57, y + 0.13, hi + 0.38), T(-0.57, y + 0.16, hi + 0.29)], [0.016] * 4, seg=6)
    deco(p, 'black', q)


def deck():
    # the back: a shutter over the reel, chevrons, lamps and the way up
    f = Fine().box(T(-HW, BY1 + 0.006, 1.95), T(HW, BY1 + 0.1, L2), 0, step=0.4)
    p = part('back_panel', 'red', f, bev=0.016)
    sh, tl, am, st = Shape(), Shape(), Shape(), Shape()
    yb = BY1 + 0.1
    for k in range(17):
        z = 2.18 + 0.066 * k
        sh.prism([T(-0.36, yb - 0.004, z), T(-0.36, yb + 0.014, z + 0.012), T(-0.36, yb + 0.014, z + 0.05), T(-0.36, yb - 0.004, z + 0.062)], X * 0.72)
    deco(p, 'shutter', sh)
    for s in (-1, 1):
        fr = facing(T(s * 0.66, yb, 2.72), Y)
        decal(deco(p, 'hi', Shape().box(V(-0.24, -0.42, -0.004), V(0.24, 0.42, 0.004), 0, fr)))
        decal(deco(p, 'red', K.stripes(Shape(), fr, 0.48, 0.84, 0.26, -s * 1.0, 0.5, 0.007)))
        for z, q in ((2.12, tl), (2.03, am)):
            tb(q, s * 0.52, s * 0.88, yb - 0.004, yb + 0.02, z - 0.035, z + 0.035, 0.008)
    K.text(B, p, 'band', '112', facing(T(-0.62, yb, 3.35), Y), 0.18, 0.012, 0.005)
    for x in (-0.12, 0.12):
        st.tube([T(x + 0.62, yb + 0.05, 2.35), T(x + 0.62, yb + 0.05, 3.62), T(x + 0.62, yb - 0.08, 3.74)], [0.014] * 3, seg=6)
    for k in range(5):
        st.tube([T(0.5, yb + 0.05, 2.45 + 0.24 * k), T(0.74, yb + 0.05, 2.45 + 0.24 * k)], [0.012] * 2, seg=6)
    deco(p, 'chrome', st)
    deco(p, 'tail', tl)
    deco(p, 'amber', am)
    scr(p, T(0.0, yb + 0.012, 2.95), Y, True)
    scr(p, T(-0.62, yb + 0.004, 2.72), Y, min_cx=0.1)
    scr(p, T(0.0, yb + 0.012, 2.36), Y, min_cx=0.35)
    f = Fine().box(T(-0.97, BY1 + 0.012, 1.7), T(0.97, 3.5, 1.93), 0, step=0.4)
    p = part('back_step', 'deck', f, bev=0.02)
    tr = Shape()
    for k in range(18):
        tb(tr, -0.9 + 0.1 * k, -0.84 + 0.1 * k, 3.34, 3.46, 1.925, 1.936)
    decal(deco(p, 'deck_b', tr))
    decal(deco(p, 'red', K.stripes(Shape(), facing(T(0, 3.5, 1.815), Y), 1.86, 0.15, 0.22, 1.0, 0.5, 0.004)))
    scr(p, T(0.5, 3.5, 1.815), Y, True)
    scr(p, T(-0.5, 3.5, 1.815), Y, min_cx=0.3)
    # the deck on top, of chequered plate
    for k, (y0, y1) in enumerate(((BY0 - 0.01, BYM - e_), (BYM + e_, BY1 + 0.1))):
        f = Fine().box(T(-HW, y0, D0), T(HW, y1, D1), 0, step=0.4)
        d = part('deck', 'deck', f, bev=0.014)
        G['deck', k] = d
        ch = Shape()
        for i in range(17):
            for j in range(round((y1 - y0) / 0.115)):
                x, y = -0.86 + 0.1075 * i, y0 + 0.09 + 0.115 * j
                if y > y1 - 0.05 or (k == 1 and math.hypot(x, y - MAST.y) < 0.7) or (k == 0 and ((-0.75 < x < -0.1 and -0.8 < y < 0.95) or (0.15 < x < 0.7 and -0.75 < y < 0.95))):
                    continue
                e = (i + j) % 2
                a, b = (V(0.03, 0.03, 0), V(0.009, -0.009, 0)) if e else (V(0.03, -0.03, 0), V(0.009, 0.009, 0))
                c = T(x, y, D1 + 0.004)
                ch.bm.faces.new([ch.bm.verts.new(c + v) for v in (-a, b, a, -b)])
        for q in ch.bm.faces:
            q.normal_update()
            if q.normal.z < 0:
                q.normal_flip()
        decal(deco(d, 'deck_b', ch))
        rl = Shape()
        for s in (-1, 1):
            tb(rl, s * 0.9, s * HW, y0 + 0.02, y1 - 0.02, D1 - 0.01, D1 + 0.035, 0.008)
        deco(d, 'red', rl)
    scr(G['deck', 0], T(0.0, -0.82, D1), Z, min_cx=0.3)
    scr(G['deck', 1], T(0.72, 3.08, D1), Z, min_cx=0.2)
    scr(G['deck', 1], T(-0.72, 3.08, D1), Z, min_cx=0.4)
    z = D1 + 0.006
    # a chest, the suction hoses and the water cannon
    c = T(-0.43, 0.1, z)
    p = part('deck_chest', 'shutter', solid(c + V(-0.3, -0.75, 0), c + V(0.3, 0.75, 0.34), lambda q: q.box(c + V(-0.29, -0.74, 0), c + V(0.29, 0.74, 0.27), 0.02).box(c + V(-0.3, -0.75, 0.27), c + V(0.3, 0.75, 0.34), 0.02)))
    q = Shape()
    for y in (-0.45, 0.45):
        q.box(c + V(0.29, y - 0.06, 0.2), c + V(0.312, y + 0.06, 0.3), 0.004)
        q.box(c + V(-0.312, y - 0.06, 0.2), c + V(-0.29, y + 0.06, 0.3), 0.004)
    deco(p, 'black', q)
    decal(deco(p, 'hi', Shape().box(c + V(0.288, -0.3, 0.06), c + V(0.294, 0.3, 0.14))))
    scr(p, c + V(0, 0.42, 0.34), Z, True)
    scr(p, c + V(0, -0.42, 0.34), Z, min_cx=0.2)
    stand(G['deck', 0], c.x, c.y, D1)
    c = T(0.43, 0.55, z)
    f = solid(c + V(-0.23, -0.55, 0), c + V(0.23, 0.55, 0.25), lambda q: [q.cyl(c + V(-0.11 + 0.22 * k, 0, 0.13), 0.095, 1.06, axis=Y, seg=14) for k in (0, 1)])
    p = part('suction_hoses', 'rubber', f)
    q = Shape()
    for k in (0, 1):
        for i in range(12):
            K.torus(q, c + V(-0.11 + 0.22 * k, -0.46 + 0.084 * i, 0.13), 0.095, 0.009, axis=Y, seg=14, ring=4)
    deco(p, 'black', q)
    q = Shape()
    for y in (-0.3, 0.3):
        q.box(c + V(-0.23, y - 0.03, 0), c + V(0.23, y + 0.03, 0.05), 0.006).box(c + V(-0.23, y - 0.025, 0.215), c + V(0.23, y + 0.025, 0.24), 0.006)
    for k in (0, 1):
        for y in (-0.545, 0.545):
            q.cyl(c + V(-0.11 + 0.22 * k, y, 0.13), 0.105, 0.05, axis=Y, seg=14)
    q.box(c + V(-0.15, -0.14, 0.215), c + V(0.15, 0.14, 0.245), 0.004)
    deco(p, 'brass', q)
    scr(p, c + Z * 0.247, Z, True)
    stand(G['deck', 0], c.x, c.y, D1, 0.1)
    c = T(0.45, -0.5, z)
    f = solid(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.36), lambda q: q.cyl(c + Z * 0.02, 0.17, 0.04, seg=20).cyl(c + Z * 0.14, 0.055, 0.24, seg=12).box(c + V(-0.09, -0.08, 0.2), c + V(0.09, 0.08, 0.35), 0.02))
    p = part('water_cannon', 'red_b', f, 0.15)
    q = Shape()
    K.turned(q, [(0.07, 0.0), (0.06, 0.12), (0.045, 0.3), (0.05, 0.32), (0.055, 0.38), (0.04, 0.38)], c + V(0, -0.06, 0.29), axis=V(0.25, -1, 0.42), seg=16)
    K.torus(q, c + V(0, 0.15, 0.3), 0.08, 0.011, axis=Y, seg=16, ring=5)
    q.cyl(c + V(0, 0.11, 0.3), 0.015, 0.08, axis=Y, seg=6)
    deco(p, 'brass', q)
    scr(p, c + Z * 0.36, Z, True, 0.15)
    stand(G['deck', 0], c.x, c.y, D1, 0.15)


# ===================================================================== the ladder =====================================================================
def ladder():
    h = V(CAT.x - MAST.x, CAT.y - MAST.y, 0)
    dh = h.normalized()
    el = 25 * D2R
    e1 = dh * math.cos(el) + Z * math.sin(el)
    e2 = Z.cross(dh)
    e3 = e1.cross(e2)
    fr = frame(MAST, e1, e2, e3)
    # the platform that turns, with somebody at the levers
    c = V(MAST.x, MAST.y, D1 + 0.006)
    g = Matrix.Translation(c) @ Matrix.Rotation(math.atan2(dh.y, dh.x), 4, 'Z')
    f = Fine()
    f.px.cyl(c + Z * 0.085, 0.74, 0.17, seg=24)
    f.look(lambda q: q.cyl(c + Z * 0.03, 0.6, 0.06, seg=36).cyl(c + Z * 0.115, 0.74, 0.11, seg=40, bev=0.02))
    t = part('turntable', 'trim', f)
    G['turntable'] = t
    tt = Shape()
    for k in range(40):
        a = 2 * math.pi * k / 40
        d = V(math.cos(a), math.sin(a), 0)
        bar(tt, c + d * 0.58 + Z * 0.03, c + d * 0.625 + Z * 0.03, 0.04, 0.05, side=V(-d.y, d.x, 0))
    deco(t, 'steel', tt)
    for x, y in ((0.0, 0.0), (0, 0.35)):
        anchor(G['deck', 1], c + V(x, y, -0.006), Z, 0.3 if y else 0)
    zt = 0.17
    side = 1 if e2.x > 0 else -1
    f = Fine()
    f.px.box(V(-0.42, -0.3, zt + 0.006), V(0.4, 0.3, 0.42), 0, g)
    f.px.box(V(-0.36, -0.3, -0.27), V(0.36, 0.3, -0.006), 0, fr)

    def mast(q):
        q.box(V(-0.42, -0.3, zt + 0.006), V(0.4, 0.3, 0.3), 0.03, g)
        for s in (-1, 1):
            q.prism([g @ V(a, s * 0.27 - 0.03, z) for a, z in ((-0.4, 0.28), (0.3, 0.28), (0.2, 0.66), (-0.12, 0.74), (-0.34, 0.6))], (g.to_3x3() @ Y) * 0.06, 0.008)
        q.box(V(-0.36, -0.29, -0.09), V(0.36, 0.29, -0.006), 0.012, fr)
    f.look(mast)
    p = part('mast', 'red', f)
    ra = Shape()
    for s in (-1, 1):
        ra.cyl(g @ V(-0.1, s * 0.27, 0.62), 0.07, 0.1, axis=e2, seg=16)
        ra.tube([g @ V(0.3, s * 0.2, 0.3), fr @ V(0.75, s * 0.2, -0.02)], [0.05, 0.05], seg=10)
        ra.tube([fr @ V(0.6, s * 0.2, -0.09), fr @ V(1.15, s * 0.2, 0.02)], [0.03, 0.03], seg=8)
    deco(p, 'chrome', ra)
    anchor(p, fr @ V(0, 0, -0.006), e3)
    stand(t, c.x, c.y, c.z + zt)
    # whoever works the levers
    o = g @ V(-0.02, side * 0.53, zt + 0.006)

    def levers(p, k):
        q = Shape().box(V(-0.12, -0.26, 0.36) * k, V(0.12, -0.17, 0.46) * k, 0.01).box(V(-0.03, -0.24, 0.0) * k, V(0.03, -0.18, 0.38) * k, 0.006)
        deco(p, 'iron', q)
        q = Shape()
        for x in (-0.07, 0.0, 0.07):
            q.cyl(V(x, -0.215, 0.49) * k, 0.008 * k, 0.07 * k, seg=5).blob(V(x, -0.215, 0.53) * k, (0.017 * k,) * 3, seg=6, rings=4)
        deco(p, 'hi', q)
    turn = math.degrees(math.atan2(dh.y, dh.x)) + 90
    K.person(B, 'operator', 'kit', o, 0.86, fire_dress(extra=levers), turn, 'kit', ((-0.09, -0.2, 0.5), (0.09, -0.2, 0.5)))
    stand(t, o.x, o.y, c.z + zt)
    # three sections that slide out of each other
    L = (CAT - MAST)
    reach = V(L.x, L.y, 0).length / math.cos(el) - 0.86
    secs = [(-0.55, 1.62, 0.31, 0.0), (0.62, 2.6, 0.255, 0.166), (1.75, reach, 0.2, 0.332)]
    P = []
    for i, (t0, t1, w, n0) in enumerate(secs):
        f = Fine()
        f.px.box(V(t0, -w, n0), V(t1, w, n0 + 0.16), 0, fr)

        def look(q):
            for s in (-1, 1):
                y = s * (w - 0.02)  # noqa: B023
                q.box(V(t0, y - 0.02, n0), V(t1, y + 0.02, n0 + 0.035), 0, fr)  # noqa: B023
                q.box(V(t0, y - 0.016, n0 + 0.128), V(t1, y + 0.016, n0 + 0.16), 0, fr)  # noqa: B023
                m = round((t1 - t0) / 0.19)  # noqa: B023
                for k in range(m):
                    a, b = t0 + (t1 - t0) * k / m, t0 + (t1 - t0) * (k + 1) / m  # noqa: B023
                    za, zb = (n0 + 0.02, n0 + 0.145) if k % 2 else (n0 + 0.145, n0 + 0.02)  # noqa: B023
                    bar(q, fr @ V(a, y, za), fr @ V(b, y, zb), 0.014, 0.014, side=e2)  # noqa: B023
            m = round((t1 - t0) / 0.19)  # noqa: B023
            for k in range(m):
                a = t0 + (t1 - t0) * (k + 0.5) / m  # noqa: B023
                q.box(V(a - 0.018, -w + 0.02, n0 + 0.004), V(a + 0.018, w - 0.02, n0 + 0.03), 0, fr)  # noqa: B023
        f.look(look)
        P.append(part('ladder', 'ladder', f))
        deco(P[i], 'red', Shape().box(V(t0 - 0.004, -w - 0.006, n0 - 0.002), V(t0 + 0.05, w + 0.006, n0 + 0.162), 0.006, fr).box(V(t1 - 0.05, -w - 0.006, n0 - 0.002), V(t1 + 0.004, w + 0.006, n0 + 0.162), 0.006, fr))

    def pad(i, t, force, mc=0.0, hidden=False):
        """A steel plate across the rails for a screw."""
        t0, t1, w, n0 = secs[i]
        deco(P[i], 'steel', Shape().box(V(t - 0.2, -w + 0.01, n0 + 0.135), V(t + 0.2, w - 0.01, n0 + 0.158), 0.004, fr), 0 if hidden or force else mc)
        scr(P[i], fr @ V(t, 0, n0 + 0.16), e3, force, mc)
    pad(0, 1.1, True, 0, True)
    pad(0, -0.2, False, 0.2)
    pad(1, 2.15, True, 0, True)
    pad(1, 1.2, True)
    pad(2, 2.35, True)
    pad(2, 3.0, False, 0.3)
    # the cage at the end, level, and who's in it
    c = fr @ V(reach + 0.02, 0, 0.0) + dh * 0.2
    g = Matrix.Translation(V(c.x, c.y, c.z - 0.02)) @ Matrix.Rotation(math.atan2(dh.y, dh.x), 4, 'Z')
    f = Fine()
    f.px.box(V(-0.21, -0.36, -0.14), V(0.33, 0.36, 0.02), 0, g)
    f.look(lambda q: q.box(V(-0.21, -0.36, -0.05), V(0.33, 0.36, 0.02), 0.012, g))
    p = part('cage', 'red', f)
    rl = Shape()
    q = [V(-0.2, -0.35, 0), V(0.32, -0.35, 0), V(0.32, 0.35, 0), V(-0.2, 0.35, 0)]
    for z in (0.24, 0.46):
        rl.tube([g @ (v + Z * z) for v in q[:]], [0.013] * 4, seg=6)
    for v in q + [V(0.06, -0.35, 0), V(0.06, 0.35, 0), V(0.32, 0, 0)]:
        rl.tube([g @ v, g @ (v + Z * 0.46)], [0.012] * 2, seg=6)
    for s in (-1, 1):
        rl.tube([fr @ V(reach - 0.05, s * 0.18, 0.4), g @ V(-0.2, s * 0.2, 0.0)], [0.025] * 2, seg=7)
    deco(p, 'chrome', rl)
    decal(deco(p, 'band', Shape().box(V(0.324, -0.3, 0.27), V(0.336, 0.3, 0.44), 0.003, g)))
    fb = facing(g @ V(0.337, 0, 0.355), dh)
    decal(deco(p, 'band_b', K.stripes(Shape(), fb, 0.6, 0.17, 0.15, 1.0, 0.5, 0.002)))
    lp = Shape()
    for s in (-1, 1):
        lp.cyl(g @ V(0.34, s * 0.3, 0.52), 0.045, 0.05, axis=dh, seg=12)
    deco(p, 'lamp', lp)
    turn = math.degrees(math.atan2(dh.y, dh.x)) + 90
    K.person(B, 'rescuer', 'kit', g @ V(0.03, 0, 0.027), 0.9, fire_dress(), turn, 'kit', ((-0.13, -0.27, 0.56), (0.13, -0.28, 0.58)))
    stand(p, *(g @ V(0.03, 0, 0.02)))


# ===================================================================== the tree and the cat =====================================================================
def tree():
    c = TREE + Z * 0.006
    f = Fine()
    f.px.box(c + V(-0.18, -0.18, 0), c + V(0.18, 0.18, 3.0), 0).box(c + V(-0.24, -0.24, 2.95), c + V(0.24, 0.24, 4.1), 0)

    def trunk(q):
        q.tube([c, c + V(0.02, 0.01, 0.4), c + V(-0.02, 0.03, 1.4), c + V(0.03, 0, 2.4), c + V(0, 0.02, 3.3), c + V(0.02, 0, 4.4)], [0.21, 0.155, 0.14, 0.13, 0.12, 0.06], seg=14)
        for a in range(6):
            t = a * 1.05 + 0.3
            d = V(math.cos(t), math.sin(t), 0)
            q.tube([c + d * 0.08 + Z * 0.2, c + d * 0.22 + Z * 0.05, c + d * 0.34 - Z * 0.02], [0.08, 0.05, 0.02], seg=6)
        for d, h in ((V(-0.6, 0.1, 0.95), 2.9), (V(-0.2, 0.75, 1.0), 3.0), (V(-0.05, -0.75, 0.9), 2.9), (V(0.45, -0.45, 1.2), 3.1), (V(-0.15, 0.1, 1.2), 3.6)):
            q.tube([c + Z * h, c + Z * (h + 0.12) + d * 0.45, c + Z * h + d], [0.085, 0.055, 0.02], seg=8)
        # the branch it all happens on
        b = CAT - c - V(0, 0, 0.03)
        q.tube([c + Z * 3.3, c + V(b.x * 0.35, b.y * 0.35, b.z - 0.3), c + V(b.x * 0.75, b.y * 0.75, b.z - 0.06), c + V(b.x * 1.03, b.y * 1.03, b.z - 0.035), c + V(b.x * 1.32, b.y * 1.32, b.z + 0.02)], [0.09, 0.07, 0.056, 0.05, 0.016], seg=9)
    f.look(trunk)
    t = part('tree', 'bark', f)
    scr(t, c + V(0.0, -0.155, 1.0), -Y, True)
    scr(t, c + V(-0.155, 0.02, 1.9), -X, min_cx=0.25)
    stand(G['pave', 0], c.x, c.y, PT)
    lv = Shape()
    b = CAT - V(0, 0, 0.03)
    d = V(CAT.x - c.x, CAT.y - c.y, 0).normalized()
    for k in range(26):
        p = b + d * RND.uniform(0.16, 0.36) + V(RND.uniform(-0.1, 0.1), RND.uniform(-0.1, 0.1), RND.uniform(-0.05, 0.1))
        a = V(RND.uniform(-1, 1), RND.uniform(-1, 1), RND.uniform(-0.6, 0.5)).normalized()
        K.leaf(lv, p, a * 0.075, a.cross(Z).normalized() * 0.04, 0.012, Z)
    decal(deco(t, 'leaf_b', lv))
    # the crown, in five clumps
    lump = lambda v: v * (1 + 0.2 * noise.noise(v * 4))  # noqa: E731
    for (x, y, z), r, n, n2, mc in (((-0.02, 0.0, 5.02), 0.66, V(0, 0, 1), V(-0.8, -0.4, 0.5), 0), ((-0.62, 0.12, 4.1), 0.66, V(-1, 0, 0.15), V(-0.5, -0.8, 0.4), 0), ((-0.2, 0.78, 4.2), 0.66, V(-0.1, 1, 0.2), V(-0.9, 0.4, 0.3), 0),
                                    ((-0.05, -0.74, 4.02), 0.68, V(0.05, -1, 0.1), V(0.75, -0.6, 0.1), 0), ((0.5, -0.32, 4.55), 0.5, V(0.45, -0.75, 0.6), None, 0.0)):
        o = c + V(x, y, z)
        rr = (r, r, r * 0.86)
        f = Fine()
        f.px.blob(o, [q * 0.98 for q in rr], 12, 8)
        balls = [(o, rr)] + [(o + V(RND.uniform(-1, 1), RND.uniform(-1, 1), RND.uniform(-0.5, 0.8)).normalized() * r * 0.55, (r * 0.55,) * 3) for _ in range(3)]
        f.look(lambda q: [q.blob(a, [k * 0.88 for k in w], seg=12, rings=8, shape=lump) for a, w in balls])  # noqa: B023
        p = part('crown', 'leaf', f, mc)
        a, b, g = Shape(), Shape(), Shape()
        K.foliage((a, b, g), balls, round(640 * r), 0.1, RND, (0.45, 0.35, 0.2), droop=0.15)
        decal(deco(p, 'leaf', a))
        decal(deco(p, 'leaf_b', b))
        decal(deco(p, 'leaf_c', g))
        for k, m in enumerate((n, n2)):
            if m is None:
                continue
            m = m.normalized()
            q = 1 / math.sqrt((m.x / rr[0]) ** 2 + (m.y / rr[1]) ** 2 + (m.z / rr[2]) ** 2)
            scr(p, o + m * (q + 0.03), m, k == 0, 0 if k == 0 else 0.3)
    K.cat(B, 'cat', CAT, 0, 'cat', 'white', 'sit', 1.25)


# ===================================================================== around it =====================================================================
def around():
    P0, P1, P2, R1_, R2_, R0_ = G['pave', 0], G['pave', 1], G['pave', 2], G['road', 1], G['road', 2], G['road', 0]
    zp, zr = PT + 0.007, RT + 0.007

    def skirt(p, k):
        deco(p, 'dress', Shape().lathe([(0.17 * k, 0.17 * k), (0.12 * k, 0.32 * k), (0.1 * k, 0.4 * k)], V(0, 0, 0), seg=16))
    # the girl whose cat it is, and her neighbour
    c = V(-1.62, -3.0, zp)
    K.folk(B, 'girl', 'dress', 'white', c, 150, 0.8, 'hair_b', 'tails', ((-0.2, -0.05, 0.72), (0.2, -0.05, 0.72)), skirt)
    stand(P0, c.x, c.y, PT)
    c = V(-2.75, 0.2, zp)

    def bag(p, k):
        deco(p, 'leaf_c', Shape().lathe([(0.17 * k, 0.08 * k), (0.125 * k, 0.3 * k), (0.1 * k, 0.4 * k)], V(0, 0, 0), seg=16))
        q = Shape().box(V(0.16, -0.12, 0.12) * k, V(0.28, 0.06, 0.28) * k, 0.015)
        K.torus(q, V(0.22, -0.03, 0.28) * k, 0.06 * k, 0.008 * k, axis=X, seg=12, ring=4, a0=0, a1=180)
        deco(p, 'tool_b', q)
    K.folk(B, 'neighbour', 'coat_b', 'white', c, 60, 1.0, 'grey', 'bun', ((-0.1, -0.14, 0.6), (0.21, -0.03, 0.34)), bag, 0.1)
    stand(P1, c.x, c.y, PT, 0.1)

    # the officer in charge, with a radio
    def radio(p, k):
        deco(p, 'iron', Shape().box(V(0.13, -0.17, 0.56) * k, V(0.18, -0.13, 0.66) * k, 0.006).cyl(V(0.165, -0.15, 0.7) * k, 0.006 * k, 0.1 * k, seg=5))
    c = V(2.45, -1.75, zr)
    K.person(B, 'officer', 'kit', c, 1.05, fire_dress('helmet_b', radio), -50, 'kit', ((-0.27, -0.13, 0.62), (0.15, -0.14, 0.56)))
    stand(R0_, c.x, c.y, RT)

    # a boy with an ice cream has the best seat
    def ice(p, k):
        deco(p, 'wood', Shape().cyl(V(0.13, -0.18, 0.46) * k, 0.006 * k, 0.12 * k, r2=0.035 * k, seg=9))
        deco(p, 'icecream', Shape().blob(V(0.13, -0.18, 0.55) * k, (0.045 * k,) * 3, seg=9, rings=6))
    c = V(-1.62, 2.75, zp)
    K.folk(B, 'boy', 'coat', 'denim', c, 25, 0.84, 'hair', 'short', ((-0.17, -0.06, 0.4), (0.13, -0.17, 0.45)), ice, 0.2)
    stand(P2, c.x, c.y, PT, 0.2)
    # a hydrant with a hose to the truck
    c = V(-2.62, -3.45, zp)
    f = solid(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.66), lambda q: q.lathe([(0.16, 0), (0.16, 0.05), (0.1, 0.07), (0.1, 0.44), (0.13, 0.46), (0.13, 0.5), (0.1, 0.52), (0.075, 0.6), (0.03, 0.64)], c, seg=20).cyl(c + V(0, 0, 0.36), 0.05, 0.34, axis=X, seg=12).cyl(c + V(0, -0.1, 0.36), 0.06, 0.16, axis=Y, seg=12))
    p = part('hydrant', 'red', f)
    q = Shape()
    for d in (X, -X, -Y):
        q.cyl(c + V(0, 0, 0.36) + d * 0.18, 0.06, 0.05, axis=d, seg=8)
    q.cyl(c + Z * 0.645, 0.035, 0.05, seg=6)
    deco(p, 'brass', q)
    pts = [c + V(0.2, 0, 0.36), c + V(0.36, 0.0, 0.3), c + V(0.52, 0.04, 0.09), c + V(0.8, 0.1, 0.04), c + V(1.15, -0.1, 0.045), c + V(1.5, -0.02, 0.05), V(-0.95, -3.35, RT + 0.05), V(-0.66, -2.9, RT + 0.05), V(-0.72, -2.2, RT + 0.05), V(-0.5, -1.6, RT + 0.05), V(-0.62, -1.1, RT + 0.05), V(-0.35, -0.95, RT + 0.12), V(0.0, -0.85, 1.85)]
    fine = []
    for i in range(len(pts) - 1):
        a, b_, c_, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(4):
            t = k / 4
            fine.append(0.5 * ((2 * b_) + (c_ - a) * t + (2 * a - 5 * b_ + 4 * c_ - d) * t * t + (3 * b_ - a - 3 * c_ + d) * t ** 3))
    fine.append(pts[-1])
    for _ in range(4):
        fine = [fine[0]] + [(a + b_ * 2 + c_) / 4 for a, b_, c_ in zip(fine, fine[1:], fine[2:])] + [fine[-1]]
    deco(p, 'hose', Shape().tube(fine, [0.042] * len(fine), seg=8))
    scr(p, c + Z * 0.665, Z, True)
    stand(P0, c.x, c.y, PT)
    # cones round the truck
    for x, y, h, mc in ((2.55, -3.45, R0_, 0), (2.62, 0.95, R1_, 0.1), (2.5, 3.5, R2_, 0)):
        c = V(x, y, zr)
        f = solid(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.46), lambda q: q.cyl(c + Z * 0.25, 0.12, 0.44, r2=0.026, seg=20).box(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.035), 0.01))  # noqa: B023
        p = part('cone', 'orange', f, mc)
        deco(p, 'white', Shape().cyl(c + Z * 0.21, 0.106, 0.08, r2=0.089, seg=20).cyl(c + Z * 0.34, 0.075, 0.06, r2=0.062, seg=20))
        scr(p, c + Z * 0.47, Z, True, mc)
        stand(h, c.x, c.y, RT, mc)
    # a street lamp, with a bicycle leaning on it
    c = V(-2.75, 3.45, zp)
    f = Fine()
    f.px.box(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 3.3), 0)
    f.look(lambda q: q.lathe([(0.15, 0), (0.15, 0.1), (0.1, 0.16), (0.085, 0.6), (0.05, 0.68), (0.042, 2.6), (0.07, 2.64), (0.05, 2.72), (0.12, 2.8), (0.14, 2.84)], c, seg=16))
    p = part('street_lamp', 'bench', f)
    fr_ = Shape()
    for k in range(6):
        a = k * math.pi / 3
        fr_.tube([c + V(0.13 * math.cos(a), 0.13 * math.sin(a), 2.84), c + V(0.19 * math.cos(a), 0.19 * math.sin(a), 3.14)], [0.01] * 2, seg=5)
    fr_.lathe([(0.215, 3.13), (0.21, 3.16), (0.1, 3.27), (0.05, 3.29)], c, seg=12)
    deco(p, 'bench', fr_)
    deco(p, 'lamp', Shape().lathe([(0.115, 2.845), (0.175, 3.135)], c, seg=6, smooth=False))
    scr(p, c + Z * 3.3, Z, True)
    stand(P2, c.x, c.y, PT)
    c = V(-2.45, 2.58, zp)
    K.bicycle(B, 'bicycle', c, V(0.35, -1, 0), 'tank', 0.35)
    stand(P2, c.x, c.y, PT, 0.35)
    # a bench on the pavement and a letter box
    c = V(-2.75, 1.35, zp)
    f = Fine()
    f.px.box(c + V(-0.26, -0.55, 0), c + V(0.22, 0.55, 0.36), 0)

    def bench(q):
        for k in range(4):
            q.box(c + V(-0.16 + 0.1 * k, -0.55, 0.32), c + V(-0.075 + 0.1 * k, 0.55, 0.36), 0.008)
        for k in range(3):
            q.box(c + V(-0.235 - 0.015 * k, -0.55, 0.44 + 0.1 * k), c + V(-0.205 - 0.015 * k, 0.55, 0.52 + 0.1 * k), 0.006)
    f.look(bench)
    p = part('bench', 'wood', f, 0.2)
    q = Shape()
    for y in (-0.42, 0.42):
        q.tube([c + V(0.18, y, 0), c + V(0.18, y, 0.31), c + V(-0.19, y, 0.31), c + V(-0.26, y, 0.72)], [0.02] * 4, seg=6).tube([c + V(-0.19, y, 0.32), c + V(-0.26, y, 0)], [0.02] * 2, seg=6)
    deco(p, 'iron', q)
    scr(p, c + V(0.0, 0.0, 0.362), Z, True, 0.2)
    stand(P1, c.x, c.y, PT, 0.2)
    c = V(-1.6, 1.15, zp)
    f = solid(c + V(-0.2, -0.17, 0), c + V(0.2, 0.17, 0.95), lambda q: q.box(c + V(-0.2, -0.16, 0.32), c + V(0.2, 0.16, 0.95), 0.05).box(c + V(-0.13, -0.1, 0), c + V(0.13, 0.1, 0.34), 0.01))
    p = part('letter_box', 'orange', f)
    q = Shape().box(c + V(-0.21, -0.14, 0.76), c + V(-0.196, 0.14, 0.8), 0.003).box(c + V(0.196, -0.14, 0.76), c + V(0.21, 0.14, 0.8), 0.003)
    deco(p, 'black', q)
    K.text(B, p, 'white', 'POST', facing(c + V(0.201, 0, 0.6), X), 0.1, 0.006)
    K.text(B, p, 'white', 'POST', facing(c + V(0, -0.161, 0.6), -Y), 0.1, 0.006)
    scr(p, c + Z * 0.95, Z, True)
    stand(P1, c.x, c.y, PT)


# ===================================================================== build =====================================================================
underground()
sewer()
street()
chassis()
cab_low()
cab()
body()
ladder()
tree()
around()
B.join()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.62, edge=0.13, grime=0.12, base=0.95, grain={'wood': ((6, 6, 6), 0.2), 'bark': ((4, 4, 0.8), 0.3), 'soil': ((1.4, 1.4, 6), 0.2), 'rock': ((1.4, 1.4, 6), 0.2), 'asphalt': ((9, 9, 9), 0.1)})
B.save(ROOT, 'fireengine')
