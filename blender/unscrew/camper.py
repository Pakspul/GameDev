"""The camper van for Unscrew's realism mode. It takes the place of the 3D view's camper (genCamper): a two-tone van with its roof popped
up, on a pitch by a lake at campsite De Kraai (the crow).

Nothing is static: the grass, the soil and the lake come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/camper.blend and exports games/unscrew/real/camper.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/camper.py   (docs/UNSCREW-BLENDER.md)

What's inside: Granny with the coffee between a kitchenette, a fridge and a wardrobe; the cat on the bed at the back, with the boxer engine
under it; a child with a torch in the bed under the roof. Behind the van a fox makes off with the sausages, and under the grass a badger is
camping too.

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * roof, luggage, furniture and everything on the pitch point up; the van's panels, doors and wheels point outwards, to their own side;
  * nothing on the pitch has a screw that points at the van;
  * what stands on something hides its anchors: lid > canvas > bed board > roof, seats > floor > chassis, van > turf > soil > bedrock.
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
RND = random.Random(1967)
PI = math.pi


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'paint': ('#2f9a94', 0.35, 0.12), 'paint_b': ('#237a76', 0.45, 0.12), 'cream': ('#f8f1df', 0.4, 0.05), 'chrome': ('#dde2e6', 0.2, 0.75), 'steel': ('#aab1b8', 0.35, 0.65), 'iron': ('#4a4f57', 0.5, 0.5), 'black': ('#23252a', 0.55), 'rubber': ('#33363b', 0.85), 'tyre': ('#2b2c30', 0.9),
    'glass': ('#bfe3ea', 0.06, 0.1, 0, 0.26), 'lamp': ('#fff0c2', 0.3, 0, 0.95), 'tail': ('#ff4a38', 0.3, 0, 0.7), 'amber': ('#ffab38', 0.3, 0, 0.8), 'solar': ('#27406f', 0.2, 0.4),
    'floor': ('#b98d5e', 0.8), 'oak': ('#d1a066', 0.75), 'oak_b': ('#a97543', 0.8), 'worktop': ('#f3ece0', 0.45), 'inside': ('#e9dcc2', 0.8), 'engine': ('#8a939b', 0.45, 0.5), 'copper': ('#cf7f4d', 0.35, 0.6), 'fridge': ('#f0c95a', 0.4),
    'seat': ('#e8a13c', 0.9), 'seat_b': ('#c9762c', 0.9), 'mattress': ('#f3e9d6', 0.95), 'quilt': ('#d9553f', 0.95), 'quilt_b': ('#f6d9a8', 0.95), 'pillow': ('#fdf8ee', 0.95),
    'canvas': ('#f6e8cb', 0.95), 'canvas_b': ('#e87a3c', 0.95), 'awn': ('#fdf5e4', 0.95), 'awn_b': ('#e2583e', 0.95), 'tent': ('#f0b23f', 0.92), 'tent_b': ('#d8922a', 0.92), 'bag': ('#4f79b8', 0.95), 'bag_b': ('#8a5fa8', 0.9), 'leather': ('#a9643a', 0.7), 'leather_b': ('#7d4527', 0.75),
    'grass': ('#86b551', 0.95), 'grass_b': ('#6a9a3f', 0.95), 'grass_c': ('#a3c765', 0.95), 'soil': ('#8f6c4b', 0.95), 'soil_b': ('#735539', 0.95), 'soil_c': ('#ac8d66', 0.95), 'sand': ('#e3cb96', 0.95), 'sand_b': ('#cdb27b', 0.95), 'rock': ('#959087', 0.95), 'rock_b': ('#b0aaa0', 0.95),
    'water': ('#3f9fb5', 0.06, 0, 0, 0.66), 'foam': ('#e9f7f6', 0.6), 'reed': ('#7a9a4a', 0.95), 'reed_b': ('#7d5232', 0.95), 'lily': ('#5f9a4c', 0.8), 'fish': ('#f0843a', 0.5), 'bark': ('#7d6048', 0.95), 'fir': ('#3f7d55', 0.95), 'fir_b': ('#589a68', 0.95),
    'log': ('#8d6b4c', 0.95), 'log_b': ('#d9b582', 0.9), 'flame': ('#ff8a2a', 0.5, 0, 1.3), 'flame_b': ('#ffd95a', 0.5, 0, 1.4), 'ember': ('#ff5a26', 0.6, 0, 1.0), 'sausage': ('#b9583a', 0.6), 'canoe': ('#d5493a', 0.45), 'jetty': ('#b59a78', 0.9),
    'skin': ('#eab891', 0.7), 'skin_b': ('#a06d4c', 0.7), 'hair': ('#6a4329', 0.9), 'hair_b': ('#e3b45c', 0.9), 'grey': ('#e4e1da', 0.95), 'coat_a': ('#5b8fd0', 0.85), 'coat_b': ('#d0503f', 0.85), 'coat_c': ('#f3c13f', 0.85), 'coat_d': ('#8d68b0', 0.85), 'denim': ('#4c6289', 0.9), 'white': ('#fdfaf3', 0.65),
    'cat': ('#8d8a86', 0.9), 'dog': ('#d99a55', 0.9), 'dog_b': ('#fbf4e6', 0.9), 'fox': ('#e0702f', 0.9), 'badger': ('#6f7277', 0.95), 'bird': ('#2d2f36', 0.7), 'beak': ('#f0a22e', 0.5), 'bloom': ('#f4f0ff', 0.8), 'bloom_b': ('#ef6f8f', 0.8), 'cooler': ('#3f86c9', 0.5), 'green': ('#4d9a63', 0.6), 'cap': ('#d9402f', 0.6),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    return K.thing(B, *a, **k)


# ===================================================================== the plan =====================================================================
# -y is the front: the van stands with its nose to the right and its open side to the camera. The lake is on the left.
GX0, GX1, GY0, GY1 = -4.1, 3.75, -3.75, 2.55    # the slice of campsite
LX = -2.72                                      # the shore
G0, G1, GR, TF = 0.25, 0.5, 1.3, 1.5            # underside and top of the bedrock, top of the soil, the grass
WT = 1.38                                       # the water
VY = 0.72                                       # the middle of the van
WR, WZ = 0.4, TF + 0.407                        # its wheels
AX = {-1: -1.1, 1: 1.6}                         # the axles
XC = {-1: -1.55, 1: 2.1}                        # where its sides go over into the tail and the nose
ZS, ZB, ZR, ZT = 1.84, 2.92, 3.73, 3.905        # the sill, the waist line, the gutter, the top of the roof
VF0, VF1 = 2.06, 2.2                            # the floor
e_ = 0.004
ZG = TF + 0.007                                 # what stands on the grass
ZF = VF1 + 0.007                                # what stands on the van's floor

TURF = {}


def turf_at(x, y):
    for (x0, x1, y0, y1), p in TURF.items():
        if x0 <= x <= x1 and y0 <= y <= y1:
            return p
    raise ValueError((x, y))


def pitch(name, m, x, y, half, h, look, **k):
    """Something on the grass."""
    return thing(name, m, V(x, y, ZG), half, h, look, turf_at(x, y), gap=0.007, **k)


# ===================================================================== the ground and the lake =====================================================================
def ground():
    soil, bed = {}, {}
    YS, XS = -0.45, 0.2
    for i, (x0, x1) in enumerate(((GX0, -e_), (e_, GX1))):
        for j, (y0, y1) in enumerate(((GY0, YS - e_), (YS + e_, GY1))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            r = part('bedrock', 'rock', bx(x0, x1, y0, y1, G0, G1, 0.8), bev=0.03)
            bed[i, j] = r
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            for a, b, mc in ((xm + 0.9, ym + 0.8, 0), (xm - 0.9, ym - 0.7, 0), (xm + 0.8, ym - 0.9, 0.5)):
                scr(r, V(a, b, G0), -Z, not mc, mc)
            scr(r, V(xm + 0.9, y0 if j == 0 else y1, 0.38), Y * sy, min_cx=0.25)
            anchor(r, V(xm + sx * 0.5, ym, G1), Z)
    out = [(XS + e_, GY0), (GX1, GY0), (GX1, YS - e_), (XS + e_, YS - e_)]
    lo = G1 + 0.006
    for i, (x0, x1) in enumerate(((LX + e_, XS - e_), (XS + e_, GX1))):
        for j, (y0, y1) in enumerate(((GY0, YS - e_), (YS + e_, GY1))):
            sy = (-1, 1)[j]
            yo = y0 if j == 0 else y1
            sett = i == 1 and j == 0
            if sett:      # the badger's sett
                f = Fine()
                fr = K.hollow(f, out, 0, lo, GR, 0.75, 2.55, 0.62, 1.18, 1.05)
            else:
                f = bx(x0, x1, y0, y1, lo, GR, 0.7)
            s = part('soil', 'soil', f)
            soil[i, j] = s
            sk = (lambda u, z: 0.6 < u < 2.7) if sett else None
            K.soil_face(B, s, V(x0, yo, 0), X, x1 - x0, Y * sy, lo, GR, RND, sk)
            if i:
                K.soil_face(B, s, V(GX1, y0, 0), Y, y1 - y0, X, lo, GR, RND)
                scr(s, V(GX1, (y0 + y1) / 2, 0.92), X, True)
            scr(s, V(x0 + 0.4, yo, 0.9), Y * sy, True)
            scr(s, V(x1 - 0.35, yo, 0.9), Y * sy, min_cx=0.2)
            if sett:
                badger(fr)
    # the lake: its bed, the water, and who lives in it
    lake = {}
    for j, (y0, y1) in enumerate(((GY0, YS - e_), (YS + e_, GY1))):
        p = part('lake_bed', 'sand', bx(GX0, LX - e_, y0, y1, lo, 0.85, 0.4), bev=0.02)
        lake[j] = p
        ym = (y0 + y1) / 2
        scr(p, V(GX0, ym + 0.5, 0.68), -X, True)
        scr(p, V(-3.1, y0 if j == 0 else y1, 0.68), Y * (-1, 1)[j], min_cx=0.2)
        st = Shape()
        for _ in range(16):
            r = RND.uniform(0.03, 0.09)
            st.blob(V(RND.uniform(GX0 + 0.12, LX - 0.15), RND.uniform(y0 + 0.12, y1 - 0.12), 0.85), (r, r * 0.9, r * 0.6), seg=7, rings=5)
        deco(p, 'rock_b', st)
        wd = Shape()
        for _ in range(9):
            o = V(RND.uniform(GX0 + 0.15, LX - 0.2), RND.uniform(y0 + 0.15, y1 - 0.15), 0.85)
            for _ in range(4):
                a = RND.uniform(0, 6.28)
                d = V(math.cos(a), math.sin(a), 0)
                wd.tube([o, o + d * 0.03 + Z * 0.12, o + d * 0.02 + Z * RND.uniform(0.2, 0.36)], [0.014, 0.012, 0.003], seg=4)
        decal(deco(p, 'lily', wd))
    f = bx(GX0 + 0.012, LX - 0.01, GY0 + 0.012, GY1 - 0.012, 0.856, WT, 0.4)
    w = part('water', 'water', f)
    scr(w, V(GX0 + 0.012, -2.5, 1.12), -X, True)
    scr(w, V(GX0 + 0.012, 0.75, 1.12), -X, min_cx=0.15)
    scr(w, V(-3.75, GY0 + 0.012, 1.12), -Y, min_cx=0.3)
    for j, y in ((0, -2.3), (1, 1.2)):
        anchor(lake[j], V(-3.4, y, 0.85), Z)
    fs, ey = Shape(), Shape()
    for x, y, z, a, k in ((-3.9, -3.2, 1.1, 0.4, 1.0), (-3.6, -3.45, 1.0, 0.1, 0.8), (-3.85, -0.2, 1.15, 1.9, 1.1), (-3.9, 0.35, 1.02, 1.7, 0.8), (-3.6, 2.1, 1.1, -0.3, 0.9), (-3.2, -0.05, 1.05, 2.6, 0.7)):
        g = Matrix.Translation(V(x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(k, 4)
        fs.blob(V(0, 0, 0), (1, 1, 1), seg=10, rings=7, shape=lambda v: g @ V(v.x * 0.13, v.y * 0.035, v.z * 0.055))  # noqa: B023
        fs.prism([g @ V(*q) for q in ((-0.11, -0.005, 0), (-0.2, -0.005, 0.07), (-0.17, -0.005, 0), (-0.2, -0.005, -0.06))], g.to_3x3() @ Y * 0.01)
        ey.blob(g @ V(0.09, 0, 0.015), (0.012 * k, 0.04 * k, 0.012 * k), seg=6, rings=4)
    deco(w, 'fish', fs)
    deco(w, 'black', ey)
    # water lilies, and ripples along the shore
    lp, fl, fm = Shape(), Shape(), Shape()
    for x, y, r in ((-3.0, 0.72, 0.15), (-3.32, 0.86, 0.12), (-3.02, 0.36, 0.11), (-3.86, -3.45, 0.13)):
        a0 = RND.uniform(0, 6)
        lp.prism([V(x, y, WT + 0.004)] + [V(x + r * math.cos(a0 + 5.7 * k / 12), y + r * math.sin(a0 + 5.7 * k / 12), WT + 0.004) for k in range(13)], Z * 0.012)
    for k in range(8):
        a = k * PI / 4
        d = V(math.cos(a), math.sin(a), 0)
        K.leaf(fl, V(-3.0, 0.72, WT + 0.05) + d * 0.045, d * 0.05 + Z * 0.03, V(-d.y, d.x, 0) * 0.022)
    decal(deco(w, 'lily', lp))
    decal(deco(w, 'bloom_b', fl))
    for k in range(40):
        y = GY0 + 0.05 + k * 0.155
        fm.box(V(LX - 0.045 - 0.02 * math.sin(k * 1.7), y, WT - 0.004), V(LX - 0.012, y + 0.15, WT + 0.006))
    decal(deco(w, 'foam', fm))
    # the grass
    for x0, x1, y0, y1 in ((LX, -0.5, GY0, -0.5), (-0.5, 1.6, GY0, -0.5), (1.6, GX1, GY0, -0.5), (LX, 0.5, -0.5, GY1), (0.5, GX1, -0.5, GY1)):
        a, b, c, d = x0 + e_, x1 - e_, y0 + (e_ if y0 > GY0 else 0), y1 - (e_ if y1 < GY1 else 0)
        t = part('grass', 'grass', bx(a, b, c, d, GR + 0.006, TF, 0.35), bev=0.025)
        TURF[x0, x1, y0, y1] = t
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        if y0 == GY0:
            scr(t, V(xm + 0.2, GY0, 1.42), -Y, True)
            scr(t, V(xm - 0.7, GY0, 1.42), -Y, min_cx=0.2)
        else:
            scr(t, V(xm - 0.2, GY1, 1.42), Y, True)
            scr(t, V(xm + 0.6, GY1, 1.42), Y, min_cx=0.2)
        if x1 == GX1:
            scr(t, V(GX1, ym - 0.5, 1.42), X, min_cx=0.1)
        g1, g2, g3 = Shape(), Shape(), Shape()
        spots = lambda n: [V(RND.uniform(a + 0.06, b - 0.06), RND.uniform(c + 0.06, d - 0.06), TF) for _ in range(n)]  # noqa: B023, E731
        n = round((x1 - x0) * (y1 - y0) * 5)
        K.tufts(g1, spots(n), RND, (0.05, 0.12))
        K.tufts(g2, spots(n), RND, (0.05, 0.13))
        # blades hanging over the cut edges
        for o, ex, ln, m in ((V(a, c, TF), X, b - a, -Y), (V(b, c, TF), Y, d - c, X), (V(a, d, TF), X, b - a, Y)):
            if (m.y < 0 and y0 != GY0) or (m.x and x1 != GX1) or (m.y > 0 and y1 != GY1):
                continue
            for _ in range(round(ln * 16)):
                q = o + ex * RND.uniform(0.02, ln - 0.02) - m * 0.012
                s = ex * 0.016
                g3.bm.faces.new([g3.bm.verts.new(v) for v in (q - s, q + s, q + m * 0.045 - Z * RND.uniform(0.03, 0.1) + ex * RND.uniform(-0.02, 0.02))])
        for m, q in (('grass_b', g1), ('grass_c', g2), ('grass_b', g3)):
            if q.bm.faces:
                decal(deco(t, m, q))
            else:
                q.bm.free()
        f1, f2 = Shape(), Shape()
        for k, p in enumerate(spots(round(n * 0.45))):
            for r in range(5):
                q = r * PI * 0.4
                v = V(math.cos(q), math.sin(q), 0)
                K.leaf((f1, f2)[k % 3 == 0], p + v * 0.02 + Z * 0.05, v * 0.02 + Z * 0.006, V(-v.y, v.x, 0) * 0.012)
        decal(deco(t, 'bloom', f1))
        decal(deco(t, 'bloom_b', f2))
    for (i, j), x, y in (((0, 0), -2.3, -1.6), ((1, 0), 0.95, -1.6), ((1, 0), 2.75, -2.7), ((0, 1), -1.7, 0.5), ((1, 1), 2.6, 0.75), ((0, 1), 0.1, 2.1)):
        anchor(soil[i, j], V(x, y, GR), Z)
    # sand along the shore, reeds, and boulders at the water
    s = TURF[LX, -0.5, GY0, -0.5]
    for t, c, d in ((s, GY0, -0.5), (TURF[LX, 0.5, -0.5, GY1], -0.5, GY1)):
        q = Shape()
        n = round((d - c) / 0.12)
        pts = [V(LX + 0.16 + 0.05 * math.sin(k * 0.9) + 0.03 * math.sin(k * 2.3), c + (d - c) * k / n, TF + 0.004) for k in range(n + 1)]
        for a, b in zip(pts, pts[1:]):
            q.bm.faces.new([q.bm.verts.new(v) for v in (V(LX + 0.02, a.y, a.z), a, b, V(LX + 0.02, b.y, b.z))])
        for f_ in q.bm.faces:
            f_.normal_update()
            if f_.normal.z < 0:
                f_.normal_flip()
        decal(deco(t, 'sand', q))
    rd, rb = Shape(), Shape()
    for _ in range(24):
        o = V(RND.uniform(-3.05, -2.78), RND.uniform(1.0, 1.24) if RND.random() < 0.5 else RND.uniform(-3.65, -3.2), WT - 0.05)
        h = RND.uniform(0.4, 0.8)
        lean = V(RND.uniform(-0.1, 0.1), RND.uniform(-0.1, 0.1), 0)
        rd.tube([o, o + lean * 0.4 + Z * h * 0.6, o + lean + Z * h], [0.012, 0.01, 0.004], seg=4)
        if RND.random() < 0.45:
            rb.cyl(o + lean * 0.9 + Z * h, 0.024, 0.13, seg=7)
    decal(deco(w, 'reed', rd))
    deco(w, 'reed_b', rb)
    return w


def badger(fr):
    """He is camping too: a camp chair, a lantern, a mug, and a tent of his own."""
    o = fr @ V(0, 0, 0)
    fl = 0.632
    c = V(o.x + 0.04, GY0 + 0.42, fl)
    p, d = thing('badger', 'badger', c, (0.2, 0.15), 0.42, lambda q: K.blend(q, [(V(0, 0, 0.17), (0.14, 0.12, 0.14)), (V(0, -0.02, 0.33), (0.085, 0.085, 0.08)), (V(0, -0.1, 0.31), (0.045, 0.07, 0.04))], 0.035).tube([V(-0.12, -0.02, 0.22), V(-0.16, -0.13, 0.17)], [0.04, 0.03], seg=7).tube([V(0.12, -0.02, 0.22), V(0.15, -0.13, 0.17)], [0.04, 0.03], seg=7).blob(V(-0.07, -0.13, 0.05), (0.045, 0.075, 0.045), seg=8, rings=6).blob(V(0.07, -0.13, 0.05), (0.045, 0.075, 0.045), seg=8, rings=6), at=(0, -0.15, 0.17), n=(0, -1, 0))
    d('white', lambda q: q.blob(V(0, -0.115, 0.335), (0.02, 0.075, 0.05), seg=8, rings=6).blob(V(-0.06, -0.055, 0.33), (0.034, 0.06, 0.045), seg=8, rings=6).blob(V(0.06, -0.055, 0.33), (0.034, 0.06, 0.045), seg=8, rings=6).blob(V(0, -0.075, 0.17), (0.09, 0.07, 0.1), seg=10, rings=7))
    d('black', lambda q: [q.blob(V(0, -0.175, 0.32), (0.018, 0.014, 0.014), seg=7, rings=5)] + [q.blob(V(s * 0.037, -0.088, 0.35), (0.018, 0.045, 0.035), seg=8, rings=6).blob(V(s * 0.07, 0.01, 0.4), (0.024, 0.014, 0.026), seg=7, rings=5) for s in (-1, 1)])
    d('cap', lambda q: q.blob(V(0, 0.0, 0.405), (0.07, 0.07, 0.035), seg=12, rings=7).cyl(V(-0.15, -0.16, 0.18), 0.03, 0.055, seg=10))
    d('oak', lambda q: [q.tube([V(s * 0.17, -0.12, 0), V(s * 0.17, 0.12, 0.26), V(s * 0.17, 0.15, 0.4)], [0.012] * 3, seg=5).tube([V(s * 0.17, 0.12, 0), V(s * 0.17, -0.12, 0.2)], [0.012] * 2, seg=5) for s in (-1, 1)])
    p, d = thing('badger_tent', 'tent', V(o.x + 0.59, GY0 + 0.55, fl), (0.27, 0.3), 0.42, lambda q: [q.prism([V(0, -0.28, 0.42), V(s * 0.27, -0.28, 0), V(s * 0.25, -0.28, 0), V(0, -0.28, 0.39)], Y * 0.56) for s in (-1, 1)] + [q.prism([V(-0.26, 0.26, 0), V(0.26, 0.26, 0), V(0, 0.26, 0.41)], Y * 0.02)], at=(0, -0.3, 0.2), n=(0, -1, 0))
    d('bag', lambda q: q.box(V(-0.17, -0.22, 0), V(0.17, 0.22, 0.05), 0.02))
    d('steel', lambda q: q.cyl(V(0, -0.29, 0.2), 0.055, 0.02, axis=Y, seg=12).cyl(V(0, -0.285, 0.21), 0.012, 0.42, seg=6))
    # his lantern and worms on a stick, over a match for a fire
    p, d = thing('lantern', 'iron', V(o.x - 0.51, GY0 + 0.34, fl), (0.09, 0.09), 0.3, lambda q: [q.cyl(V(0, 0, 0.02), 0.075, 0.04, seg=14).cyl(V(0, 0, 0.21), 0.075, 0.04, r2=0.03, seg=14)] + [q.cyl(V(0.06 * math.cos(a), 0.06 * math.sin(a), 0.12), 0.007, 0.16, seg=4) for a in (0.8, 2.4, 3.9, 5.5)] + [K.torus(q, V(0, 0, 0.23), 0.06, 0.007, axis=Y, seg=14, ring=4, a0=0, a1=180)], at=(0, -0.09, 0.2), n=(0, -1, 0))
    d('lamp', lambda q: q.cyl(V(0, 0, 0.115), 0.048, 0.15, seg=12))


# ===================================================================== the body's shape =====================================================================
W = K.Curve([(1.6, 0.92), (1.84, 0.945), (2.3, 0.985), (2.92, 0.975), (3.4, 0.92), (3.73, 0.855)])
AN = {1: K.Curve([(1.6, 0.48), (1.84, 0.55), (2.3, 0.65), (2.92, 0.58), (3.73, 0.2)]), -1: K.Curve([(1.6, 0.3), (1.84, 0.33), (2.4, 0.39), (2.92, 0.36), (3.73, 0.18)])}
N_ = 2.6


def dz(c, z):
    return (c(z + 0.01)[0] - c(z - 0.01)[0]) / 0.02


def side(s, dx=0.0, off=0.0):
    """One side of the van: F(x, z, d) -> (point, normal)."""
    def F(x, z, d=0.0):
        n = V(0, s, -dz(W, z)).normalized()
        return V(x + dx, VY + s * W(z)[0], z) + n * (d + off), n
    return F


def end(e):
    """The nose (1) or the tail (-1): F(t, z, d), with t from 0 at the far side to pi at the near one."""
    def F(t, z, d=0.0):
        a, w = AN[e](z)[0], W(z)[0]
        c, s = math.cos(t), max(math.sin(t), 0)
        xp, yp = a * s ** (2 / N_), w * abs(c) ** (2 / N_)
        n = V(e * xp ** (N_ - 1) / a ** N_, math.copysign(yp ** (N_ - 1), c) / w ** N_, -(xp ** N_) * dz(AN[e], z) / a ** (N_ + 1) - yp ** N_ * dz(W, z) / w ** (N_ + 1)).normalized()
        return V(XC[e] + e * xp, VY + math.copysign(yp, c), z) + n * d, n
    return F


def outline(z, d=0.0, n=20, nx=8):
    """The van from above at height z, d further out, counterclockwise."""
    p = [side(-1)(XC[-1] + (XC[1] - XC[-1]) * k / nx, z, d)[0] for k in range(nx)] + [end(1)(PI - PI * k / n, z, d)[0] for k in range(n)]
    p += [side(1)(XC[1] - (XC[1] - XC[-1]) * k / nx, z, d)[0] for k in range(nx)] + [end(-1)(PI * k / n, z, d)[0] for k in range(n)]
    return [V(q.x, q.y, z) for q in p]


def spread(a, b, step):
    n = max(1, round((b - a) / step))
    return [a + (b - a) * k / n for k in range(n + 1)]


def arch(xa, r=0.49):
    """The lower edge of a panel over the wheel at xa."""
    return lambda x: max(ZS, WZ + math.sqrt(max(0.0, r * r - (x - xa) ** 2)) if abs(x - xa) < r else ZS)


def cuts(u0, u1, step, xa=None, n=14, r=0.49):
    us = spread(u0, u1, step)
    if xa is not None:
        us = [u for u in us if abs(u - xa) > r + 0.02] + [u for u in (xa - r * math.cos(PI * k / n) for k in range(n + 1)) if u0 + 0.01 < u < u1 - 0.01] + [xa + s * (r + 0.004) for s in (-1, 1) if u0 < xa + s * (r + 0.004) < u1] + [u0, u1]
    return sorted(set(round(u, 4) for u in us))


GL = 0.034


def panel(name, F, u0, u1, hole, step=0.16, xa=None, lower='paint', upper='cream', mc=0.0, n=48, bars=(), m=3):
    """A panel of the body from the sill to the gutter: painted below the waist, a window in a cream frame above it."""
    th = 0.06
    lo = arch(xa) if xa is not None else (lambda u: ZS)
    f = Fine()
    K.strip(f, F, cuts(u0, u1, step, xa), lo, lambda u: ZB, 5, th)
    q = Shape()
    K.strip(q, F, cuts(u0, u1, step * 2.4, xa, 6), lo, lambda u: ZR, 3, th)
    f.px = q
    p = part(name, lower, f, mc, bev=0.012)
    if hole:
        r = Shape()
        K.ringed(r, F, (u0, u1, ZB, ZR), hole, th, n, m)
        deco(p, upper, r, bev=0.012)
        hu, hz, a, b = hole
        g = Shape()
        K.skin(g, lambda u, z: F(u, z, -GL), (hu - a - 0.01, hu + a + 0.01), (hz - b - 0.01, hz + b + 0.01), (max(2, round(a / step * 1.6)), 3), 0)
        decal(deco(p, 'glass', g))
        rb = Shape()    # the rubber round the glass
        pw = lambda x: math.copysign(abs(x) ** (2 / 4.5), x)  # noqa: E731
        ring = []
        for k in range(n):
            t = 2 * PI * k / n
            o, nn = F(hu + a * pw(math.cos(t)), hz + b * pw(math.sin(t)), 0.004)
            ring.append((o, nn))
        rows = []
        for k, (o, nn) in enumerate(ring):
            tg = (ring[(k + 1) % n][0] - ring[k - 1][0]).normalized()
            sd = nn.cross(tg)
            rows.append([rb.bm.verts.new(o + sd * 0.013 * math.cos(w) + nn * 0.013 * math.sin(w)) for w in (0, PI / 2, PI, 1.5 * PI)])
        for a_, b_ in zip(rows, rows[1:] + rows[:1]):
            for k in range(4):
                rb.bm.faces.new((a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k])).smooth = True
        for u in bars:
            K.strip(rb, F, [u - 0.015 / max(0.05, (F(u + 0.01, hz)[0] - F(u - 0.01, hz)[0]).length / 0.02), u + 0.015 / max(0.05, (F(u + 0.01, hz)[0] - F(u - 0.01, hz)[0]).length / 0.02)], lambda _: hz - b - 0.01, lambda _: hz + b + 0.01, 3, 0.05, 0.004)
        deco(p, 'rubber', rb)
    else:
        r = Shape()
        K.strip(r, F, cuts(u0, u1, step), lambda u: ZB, lambda u: ZR, 4, th)
        deco(p, upper, r, bev=0.012)
    # the chrome line along the waist
    c = Shape()
    K.strip(c, F, cuts(u0 + 0.004, u1 - 0.004, step), lambda u: ZB - 0.022, lambda u: ZB + 0.022, 1, 0.03, 0.02)
    deco(p, 'chrome', c)
    if xa is not None:      # a lip round the wheel arch
        c = Shape()
        pts = [xa - 0.49 * math.cos(PI * k / 16) for k in range(17)]
        pts = [x for x in pts if u0 <= x <= u1]
        rows = []
        for x in pts:
            z = WZ + math.sqrt(max(0, 0.49 ** 2 - (x - xa) ** 2))
            z2 = WZ + math.sqrt(max(0, 0.49 ** 2 - (x - xa) ** 2)) * 1.07
            x2 = xa + (x - xa) * 1.07
            rows.append([F(x, z, -0.01)[0], F(x, z, 0.028)[0], F(min(max(x2, u0), u1), z2, 0.022)[0], F(min(max(x2, u0), u1), z2, -0.01)[0]])
        vs = [[c.bm.verts.new(v) for v in r_] for r_ in rows]
        for a_, b_ in zip(vs, vs[1:]):
            for k in range(4):
                c.bm.faces.new((a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k])).smooth = True
        for r_ in (vs[0], vs[-1]):
            c.bm.faces.new(r_)
        deco(p, 'cream', c)
    return p


def grip(host, F, u, z, w=0.2, m='chrome'):
    """A door handle."""
    (o, n), (q, _) = F(u - w / 2, z, 0.045), F(u + w / 2, z, 0.045)
    c = Shape().tube([o - n * 0.05, o, q, q - n * 0.05], [0.014, 0.016, 0.016, 0.014], seg=7)
    deco(host, m, c)


# ===================================================================== the van: from the wheels up =====================================================================
def wheel(name, s, x):
    c = V(x, VY + s * 0.775, WZ)
    f = Fine()
    a0 = math.acos(0.2 / WR)
    f.px.prism([c + V(a, -0.165, b) for a, b in [(-0.2, -WR), (0.2, -WR)] + [(WR * math.cos(a), WR * math.sin(a)) for a in (-a0 + (PI + 2 * a0) * k / 16 for k in range(17))]], Y * 0.33)
    w = 0.27

    def look(q):
        K.hoop(q, [(0.25, -w / 2), (0.365, -w / 2), (WR - 0.012, -w * 0.36), (WR - 0.012, w * 0.36), (0.365, w / 2), (0.25, w / 2)], c, axis=Y, seg=32)
        for k in range(30):
            a = 2 * PI * k / 30
            d = V(math.cos(a), 0, math.sin(a))
            bar(q, c + d * (WR - 0.006) - Y * 0.1, c + d * (WR - 0.006) + Y * 0.1, 0.05, 0.02, side=Y.cross(d))
    f.look(look)
    p = part(name, 'tyre', f)
    wh, ch, rm = Shape(), Shape(), Shape()
    K.hoop(wh, [(0.262, 0.128), (0.335, 0.13), (0.335, 0.144), (0.262, 0.142)], c, axis=Y * s, seg=32)     # white walls
    K.hoop(rm, [(0.12, 0.03), (0.258, 0.03), (0.262, 0.135), (0.245, 0.135), (0.225, 0.08), (0.12, 0.07)], c, axis=Y * s, seg=28)
    rm.cyl(c + Y * s * 0.02, 0.2, 0.06, axis=Y, seg=20)
    K.turned(ch, [(0.15, 0.06), (0.155, 0.1), (0.12, 0.135), (0.06, 0.15), (0.0, 0.153)], c, axis=Y * s, seg=24)
    deco(p, 'white', wh)
    deco(p, 'cream', rm)
    deco(p, 'chrome', ch)
    scr(p, c + Y * s * 0.153, Y * s, True)
    anchor(turf_at(c.x, c.y), V(c.x, c.y, TF), Z)


def underside():
    f = Fine()
    for s in (-1, 1):
        f.box(V(-1.86, VY + s * 0.5 - 0.04, 1.89), V(2.4, VY + s * 0.5 + 0.04, 2.053), 0)
    for x in (-1.0, 0.2, 1.25, 2.3):
        f.box(V(x - 0.17, VY - 0.47, 1.9), V(x + 0.17, VY + 0.47, 2.052), 0)
    p = part('chassis', 'iron', f, bev=0.01)
    ax, st = Shape(), Shape()
    for x in AX.values():
        ax.cyl(V(x, VY, WZ), 0.045, 1.24, axis=Y, seg=10)
        for s in (-1, 1):
            K.torus(st, V(x + 0.14, VY + s * 0.42, WZ + 0.02), 0.05, 0.012, seg=12, ring=5).tube([V(x + 0.14, VY + s * 0.42, WZ - 0.08), V(x + 0.14, VY + s * 0.42, 2.06)], [0.03, 0.03], seg=8)
    ax.blob(V(AX[-1], VY, WZ), (0.17, 0.2, 0.15), seg=14, rings=8)
    deco(p, 'black', ax)
    st.tube([V(-1.3, VY - 0.3, 1.93), V(-1.8, VY - 0.3, 1.82), V(-2.0, VY - 0.3, 1.81)], [0.03] * 3, seg=8).cyl(V(0.65, VY - 0.28, 1.88), 0.075, 0.6, axis=X, seg=12)
    deco(p, 'chrome', st)
    decal(deco(p, 'white', Shape().box(V(0.35, VY + 0.12, 1.83), V(1.0, VY + 0.42, 1.95), 0.03)))   # the water tank
    anchor(p, V(0.2, VY, 2.052), Z)
    anchor(p, V(1.25, VY, 2.052), Z)
    for s in (-1, 1):
        wheel('front_wheel', s, AX[1])
        wheel('rear_wheel', s, AX[-1])
    # the boxer engine, at the back
    c = V(-1.52, VY, 1.98)
    f = Fine()
    f.px.box(c + V(-0.3, -0.43, 0), c + V(0.3, 0.43, 0.512), 0)
    f.look(lambda q: q.box(c + V(-0.2, -0.17, 0.02), c + V(0.24, 0.17, 0.3), 0.03).cyl(c + V(0.02, 0, 0.3), 0.15, 0.24, axis=X, seg=20).cyl(c + V(-0.02, 0, 0.47), 0.09, 0.084, seg=16))
    p = part('engine', 'engine', f)
    fn, cp, bk = Shape(), Shape(), Shape()
    for s in (-1, 1):
        for x in (-0.1, 0.13):
            for k in range(5):
                fn.cyl(c + V(x, s * (0.2 + 0.035 * k), 0.13), 0.095, 0.016, axis=Y, seg=14)
        cp.box(c + V(-0.2, s * 0.4 - 0.025, 0.04), c + V(0.23, s * 0.4 + 0.025, 0.22), 0.012)
        bk.tube([c + V(-0.02, s * 0.08, 0.42), c + V(0.05, s * 0.25, 0.42), c + V(0.04, s * 0.33, 0.2)], [0.035] * 3, seg=8)
    K.torus(bk, c + V(-0.24, 0, 0.3), 0.115, 0.014, axis=X, seg=20, ring=5)
    bk.cyl(c + V(-0.24, 0, 0.12), 0.065, 0.05, axis=X, seg=16).cyl(c + V(-0.22, 0, 0.3), 0.06, 0.08, axis=X, seg=12)
    deco(p, 'steel', fn)
    deco(p, 'copper', cp)
    deco(p, 'black', bk)
    scr(p, c + V(0.0, 0.0, 0.512), Z, True)
    # the floor
    f = Fine().box(V(-1.19, VY - 0.6, VF0), V(2.42, VY + 0.6, VF1), 0, step=0.35)
    f.box(V(-0.55, VY - 0.92, VF0 + 0.002), V(1.05, VY - 0.59, VF1 - 0.002), 0, step=0.35).box(V(-0.55, VY + 0.59, VF0 + 0.002), V(1.05, VY + 0.92, VF1 - 0.002), 0, step=0.35)
    p = part('floor', 'floor', f, bev=0.006)
    decal(deco(p, 'oak_b', K.joints(Shape(), -1.18, 2.4, VY - 0.6, VY + 0.6, VF1, 1.2, 0.15, bond=True)))
    decal(deco(p, 'chrome', sb(Shape(), -0.4, 1.0, VY - 0.945, VY - 0.9, VF0 - 0.02, VF1 + 0.006, 0.006)))
    wl = Shape()
    for x in AX.values():
        for s in (-1, 1):
            K.shell(wl, lambda a, b: V(x + 0.455 * math.cos(a), VY + s * b, WZ + 0.455 * math.sin(a)), lambda a, b: V(x + 0.435 * math.cos(a), VY + s * b, WZ + 0.435 * math.sin(a)), (0.35, PI - 0.35), (0.59, 0.9), (12, 1))  # noqa: B023
            wl.prism([V(x + 0.45 * math.cos(a), VY + s * 0.6, max(VF0 + 0.02, WZ + 0.45 * math.sin(a))) for a in (0.35 + (PI - 0.7) * k / 12 for k in range(13))], Y * s * 0.012)  # noqa: B023
    deco(p, 'inside', wl)
    return p


def bodywork():
    near, far = side(-1), side(1)
    zw, hw = 3.31, 0.235
    # ----- the near side: the rear corner, the open sliding door in front of it, and the passenger's door
    p = panel('rear_side', near, -1.55, -0.36, (-0.95, zw, 0.42, hw), xa=AX[-1])
    for u in (-0.62, -1.18):
        o, n = near(u, 2.66)
        scr(p, o, n, u > -1, 0 if u > -1 else 0.25)
    dr = side(-1, -1.12, 0.27)
    p = panel('sliding_door', dr, -0.34, 0.94, (0.3, zw, 0.47, hw), xa=AX[-1] + 1.12)
    grip(p, dr, -0.12, 2.74)
    for u in (0.3, 0.72):
        o, n = dr(u, 2.62)
        scr(p, o, n, u < 0.5, 0 if u < 0.5 else 0.3)
    q = Shape()      # the arms it slides on
    for x, z in ((-0.42, 2.98), (-0.42, 2.0), (-1.4, 2.98)):
        q.box(V(x - 0.04, VY - 1.2, z - 0.02), V(x + 0.04, VY - 0.94, z + 0.02))
    deco(p, 'steel', q)
    p = panel('passenger_door', near, 0.96, 2.1, (1.53, zw, 0.42, hw), xa=AX[1])
    grip(p, near, 1.14, 2.76)
    for u in (1.35, 1.92):
        o, n = near(u, 2.62)
        scr(p, o, n, u < 1.5, 0 if u < 1.5 else 0.2)
    # ----- the far side
    p = panel('driver_door', far, 0.96, 2.1, (1.53, zw, 0.42, hw), xa=AX[1])
    grip(p, far, 1.14, 2.76)
    for u in (1.35, 1.92):
        o, n = far(u, 2.62)
        scr(p, o, n, u < 1.5, 0 if u < 1.5 else 0.2)
    p = panel('far_side', far, -0.32, 0.95, (0.31, zw, 0.5, hw))
    for u, z, mc in ((0.05, 2.5, 0), (0.62, 2.5, 0), (0.32, 2.08, 0.35)):
        o, n = far(u, z)
        scr(p, o, n, not mc, mc)
    q = Shape()      # where the water goes in, and the grille of the fridge
    o, n = far(0.33, 2.76)
    q.cyl(o, 0.05, 0.03, axis=n, seg=14)
    for k in range(5):
        q.box(V(-0.72, -0.18 - 0.05 * k, -0.01), V(-0.42, -0.15 - 0.05 * k, 0.014), 0, facing(far(0.31, 2.45)[0], Y))
    deco(p, 'chrome', q)
    p = panel('far_rear_side', far, -1.55, -0.33, (-0.95, zw, 0.42, hw), xa=AX[-1])
    for u in (-0.62, -1.18):
        o, n = far(u, 2.66)
        scr(p, o, n, u > -1, 0 if u > -1 else 0.25)
    # ----- the nose
    F = end(1)
    f = Fine()
    ts = spread(0.0, PI, PI / 26)
    K.strip(f, F, ts, lambda u: ZS, lambda u: ZB, 6, 0.07)
    K.strip(f.px, F, spread(0.0, PI, PI / 14), lambda u: ZS, lambda u: ZB, 3, 0.07)
    p = part('nose', 'paint', f, bev=0.012)
    # the cream swoops down round the spare wheel
    dip = lambda t: ZB - 0.02 - 0.62 * K.soft(1 - abs(t - PI / 2) / 1.0) ** 0.8  # noqa: E731
    q = Shape()
    us = spread(0.05, PI - 0.05, PI / 40)
    vs = [[q.bm.verts.new(F(t, dip(t) + (ZB - 0.02 - dip(t)) * k / 4, 0.006)[0]) for k in range(5)] for t in us]
    for a, b in zip(vs, vs[1:]):
        for k in range(4):
            if (a[k].co - a[k + 1].co).length > 1e-4 or (b[k].co - b[k + 1].co).length > 1e-4:
                q.bm.faces.new((a[k], b[k], b[k + 1], a[k + 1])).smooth = True
    for f_ in q.bm.faces:
        f_.normal_update()
        if f_.normal.x < 0:
            f_.normal_flip()
    decal(deco(p, 'cream', q))
    q = Shape()
    rows = []
    for t in us:
        z = dip(t)
        rows.append([F(t, z - 0.014, 0.004)[0], F(t, z - 0.014, 0.02)[0], F(t, z + 0.014, 0.02)[0], F(t, z + 0.014, 0.004)[0]])
    vs = [[q.bm.verts.new(v) for v in r] for r in rows]
    for a, b in zip(vs, vs[1:]):
        for k in range(4):
            q.bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k])).smooth = True
    K.strip(q, F, us, lambda u: ZB - 0.022, lambda u: ZB + 0.022, 1, 0.03, 0.02)
    deco(p, 'chrome', q)
    for t in (0.5, PI - 0.5):
        o, n = F(t, 2.12)
        scr(p, o, n, False, 0.2)
    # two round headlights
    for t in (0.72, PI - 0.72):
        o, n = F(t, 2.42)
        f = Fine()
        f.px.cyl(o + n * 0.06, 0.2, 0.24, axis=n, seg=16)
        f.look(lambda s: K.turned(s, [(0.2, -0.06), (0.2, 0.06), (0.185, 0.1), (0.165, 0.11)], o, axis=n, seg=28))  # noqa: B023
        l_ = part('headlight', 'chrome', f)
        deco(l_, 'lamp', K.turned(Shape(), [(0.16, 0.1), (0.15, 0.13), (0.1, 0.155), (0.05, 0.164), (0.0, 0.166)], o, axis=n, seg=24))
        scr(l_, o + n * 0.18, n, True)
        anchor(p, o, n)
    q = Shape()
    for t in (0.72, PI - 0.72):
        o, n = F(t * 0.86 if t < 1.5 else PI - (PI - t) * 0.86, 2.74, 0.01)
        q.blob(o, (0.05, 0.05, 0.03), seg=10, rings=6)
    deco(p, 'amber', q)
    # the spare wheel, in a cover with a sun on it
    o, n = F(PI / 2, 2.47)
    f = Fine()
    f.px.cyl(o + n * 0.1, 0.35, 0.2, axis=n, seg=24)
    f.look(lambda s: K.turned(s, [(0.33, 0.0), (0.35, 0.05), (0.35, 0.14), (0.32, 0.185), (0.27, 0.2), (0.0, 0.2)], o, axis=n, seg=36))
    s_ = part('spare_wheel', 'paint', f)
    fr = frame(o + n * 0.203, UP_(n)[0], UP_(n)[1], n)
    q = Shape().prism([fr @ V(0.1 * math.cos(a), 0.1 * math.sin(a), 0) for a in (2 * PI * k / 24 for k in range(24))], n * 0.005)
    for k in range(12):
        a = 2 * PI * k / 12
        q.prism([fr @ V(r * math.cos(a + b), r * math.sin(a + b), 0) for r, b in ((0.125, -0.13), (0.215, 0.0), (0.125, 0.13))], n * 0.005)
    decal(deco(s_, 'coat_c', q))
    q = Shape()
    K.torus(q, o + n * 0.19, 0.3, 0.012, axis=n, seg=32, ring=5)
    deco(s_, 'chrome', q)
    scr(s_, o + n * 0.205, n, True)
    anchor(p, o, n)
    # ----- the windscreen
    f = Fine()
    K.strip(f.px, F, spread(0.0, PI, PI / 14), lambda u: ZB + 0.004, lambda u: ZR, 2, 0.06)
    f.look(lambda s: K.ringed(s, F, (0.0, PI, ZB + 0.004, ZR), (PI / 2, zw, PI / 2 - 0.42, 0.25), 0.06, 72, 3, 5))
    p = part('windscreen', 'cream', f, bev=0.012)
    g = Shape()
    K.skin(g, lambda t, z: F(t, z, -GL), (0.4, PI - 0.4), (zw - 0.26, zw + 0.26), (22, 3), 0)
    decal(deco(p, 'glass', g))
    q = Shape()
    K.strip(q, F, [PI / 2 - 0.013, PI / 2 + 0.013], lambda u: zw - 0.255, lambda u: zw + 0.255, 3, 0.05, 0.002)
    for s in (-1, 1):
        a, b = F(PI / 2 + s * 0.12, zw - 0.27, 0.03)[0], F(PI / 2 + s * 0.42, zw + 0.04, 0.0)[0]
        q.tube([a, b], [0.009, 0.007], seg=5).cyl(a, 0.018, 0.05, axis=X, seg=8)
        o, n = F(PI / 2 + s * 0.34, zw - 0.02, -0.008)
        bar(q, F(PI / 2 + s * 0.24, zw - 0.12, -0.01)[0], F(PI / 2 + s * 0.6, zw + 0.17, -0.01)[0], 0.012, 0.016, side=n)
    deco(p, 'rubber', q)
    for t in (0.2, PI - 0.2):
        o, n = F(t, 3.32)
        scr(p, o, n, True)
    # ----- the tail: a big window over the engine's lid
    F = end(-1)
    f = Fine()
    K.strip(f.px, F, spread(0.0, PI, PI / 14), lambda u: ZB + 0.004, lambda u: ZR, 2, 0.06)
    f.look(lambda s: K.ringed(s, F, (0.0, PI, ZB + 0.004, ZR), (PI / 2, zw, PI / 2 - 0.55, 0.22), 0.06, 72, 3, 5))
    p = part('tailgate', 'cream', f, bev=0.012)
    g = Shape()
    K.skin(g, lambda t, z: F(t, z, -GL), (0.53, PI - 0.53), (zw - 0.23, zw + 0.23), (18, 3), 0)
    decal(deco(p, 'glass', g))
    for t in (0.24, PI - 0.24):
        o, n = F(t, 3.32)
        scr(p, o, n, True)
    f = Fine()
    K.strip(f, F, ts, lambda u: ZS, lambda u: ZB, 5, 0.06)
    K.strip(f.px, F, spread(0.0, PI, PI / 14), lambda u: ZS, lambda u: ZB, 3, 0.06)
    p = part('engine_lid', 'paint', f, bev=0.012)
    q, r, t_ = Shape(), Shape(), Shape()
    K.strip(q, F, us, lambda u: ZB - 0.022, lambda u: ZB + 0.022, 1, 0.03, 0.02)
    for z in (2.36, 2.41, 2.46, 2.51, 2.56):
        for a in (0.95, PI - 0.95):
            K.strip(r, F, spread(a - 0.16, a + 0.16, 0.08), lambda u: z, lambda u: z + 0.026, 1, 0.02, 0.012)  # noqa: B023
    for a in (0.5, PI - 0.5):
        K.strip(q, F, spread(a - 0.075, a + 0.075, 0.05), lambda u: 2.0, lambda u: 2.3, 2, 0.04, 0.024)
        K.strip(t_, F, spread(a - 0.055, a + 0.055, 0.055), lambda u: 2.025, lambda u: 2.275, 2, 0.04, 0.036)
    o, n = F(PI / 2, 2.72, 0.03)
    q.tube([o - Y * 0.1 - n * 0.04, o - Y * 0.1, o + Y * 0.1, o + Y * 0.1 - n * 0.04], [0.013] * 4, seg=6)
    deco(p, 'chrome', q)
    deco(p, 'paint_b', r)
    deco(p, 'tail', t_)
    o, n = F(PI / 2, 2.1, 0.0)
    fr = frame(o, UP_(n)[0], UP_(n)[1], n)
    decal(deco(p, 'coat_c', Shape().box(V(-0.25, -0.06, 0), V(0.25, 0.06, 0.016), 0.006, fr)))
    K.text(B, p, 'black', 'KR-19-67', frame(o + n * 0.016, UP_(n)[0], UP_(n)[1], n), 0.075, 0.003)
    for t, z, mc in ((1.18, 2.72, 0), (PI - 1.18, 2.72, 0.15)):
        o, n = F(t, z)
        scr(p, o, n, not mc, mc)
    # ----- bumpers
    for e, nm in ((1, 'front_bumper'), (-1, 'rear_bumper')):
        F = end(e)
        G_ = lambda t, z, d=0.0: ((lambda o: (V(o.x, o.y, z), o))(F(t, 1.84, d + 0.15)[0])[0], F(t, 1.84)[1])  # noqa: B023, E731
        f = Fine()
        us_ = spread(0.16, PI - 0.16, 0.13)
        K.strip(f, G_, us_, lambda u: 1.69, lambda u: 1.86, 2, 0.1)
        K.strip(f.px, G_, spread(0.16, PI - 0.16, 0.24), lambda u: 1.69, lambda u: 1.86, 1, 0.1)
        p = part(nm, 'cream', f, bev=0.03, seg=3)
        q = Shape()
        K.strip(q, G_, us_, lambda u: 1.76, lambda u: 1.79, 1, 0.02, 0.008)
        for s in (-1, 1):
            o = G_(PI / 2 + s * 0.42, 1.775, 0.02)[0]
            q.box(o + V(-0.035, -0.035, -0.11), o + V(0.035, 0.035, 0.11), 0.02)
        deco(p, 'chrome', q)
        for t, mc in ((PI / 2 + 0.95, 0), (PI / 2 - 0.95, 0.1)):
            o, n = G_(t, 1.775)
            scr(p, V(o.x, o.y, 1.775), V(n.x, n.y, 0), not mc, mc)
        if e > 0:
            o = G_(PI / 2, 1.775, 0.012)[0]
            decal(deco(p, 'coat_c', Shape().box(V(-0.2, -0.055, 0), V(0.2, 0.055, 0.014), 0.005, facing(o, X))))
            K.text(B, p, 'black', 'KR-19-67', facing(o + X * 0.014, X), 0.062, 0.003)


def UP_(n):
    """The level and the rising axis of a face that looks along n."""
    x = Z.cross(n).normalized()
    return x, n.cross(x)


# ===================================================================== inside =====================================================================
def interior(fl):
    def inn(name, m, x, y, half, h, look, **k):
        return thing(name, m, V(x, VY + y, ZF), half, h, look, fl, gap=0.007, **k)
    # the dashboard with the steering wheel, and a flower in its vase
    p, d = inn('dashboard', 'paint', 2.16, 0, (0.17, 0.72), 0.78, lambda q: q.box(V(-0.17, -0.74, 0.5), V(0.2, 0.74, 0.78), 0.06).box(V(-0.04, -0.6, 0), V(0.1, 0.6, 0.55), 0.03), more=(((0, -0.5, 0.78), Z, 0.3),))
    d('cream', lambda q: q.box(V(-0.185, -0.66, 0.6), V(-0.165, 0.0, 0.7), 0.004))
    wc = V(-0.36, 0.42, 0.78)
    ax = V(-0.45, 0, 1).normalized()
    d('black', lambda q: K.torus(q, wc, 0.2, 0.016, axis=ax, seg=26, ring=6).tube([wc, V(-0.08, 0.42, 0.45)], [0.022, 0.028], seg=7).tube([V(-0.3, -0.05, 0), V(-0.28, -0.05, 0.3)], [0.012] * 2, seg=6).blob(V(-0.28, -0.05, 0.32), (0.035,) * 3, seg=8, rings=6))
    d('chrome', lambda q: K.spokes(q, wc, ax, 0.19, 4, 0.022, 0.01).cyl(wc, 0.045, 0.03, axis=ax, seg=14).cyl(V(-0.175, 0.42, 0.65), 0.07, 0.02, axis=X, seg=16))
    d('white', lambda q: q.cyl(V(-0.187, 0.42, 0.65), 0.055, 0.006, axis=X, seg=16).lathe([(0.015, 0), (0.025, 0.06), (0.014, 0.12)], V(-0.12, 0.12, 0.7), seg=8))
    d('bloom_b', lambda q: [q.blob(V(-0.12 + 0.03 * math.cos(a), 0.12 + 0.03 * math.sin(a), 0.92), (0.02, 0.02, 0.012), seg=6, rings=4) for a in (0, 1.26, 2.5, 3.8, 5.0)])
    # the two seats at the front; the passenger's is turned round to the room

    def chair(q):
        q.box(V(-0.21, -0.22, 0.2), V(0.21, 0.2, 0.36), 0.05).box(V(-0.2, 0.13, 0.3), V(0.2, 0.25, 0.86), 0.05).box(V(-0.12, 0.13, 0.84), V(0.12, 0.23, 1.0), 0.035)
    for nm, y, t in (('driver_seat', 0.42, 90), ('passenger_seat', -0.42, -62)):
        p, d = inn(nm, 'seat', 1.38, y, (0.21, 0.24), 0.86, chair, turn=t, at=(0, 0.02, 0.86))
        d('seat_b', lambda q: [q.box(V(-0.15 + 0.1 * k, -0.225, 0.352), V(-0.1 + 0.1 * k, 0.12, 0.366), 0.004) for k in range(4)] + [q.box(V(-0.15 + 0.1 * k, 0.118, 0.4), V(-0.1 + 0.1 * k, 0.135, 0.82), 0.004) for k in range(4)], True)
        d('steel', lambda q: q.cyl(V(0, 0, 0.1), 0.1, 0.2, r2=0.07, seg=14).cyl(V(0, 0, 0.012), 0.16, 0.024, seg=18).box(V(-0.09, -0.07, 0.8), V(0.09, 0.16, 0.86), 0.01))
    # the kitchenette along the far side: a cupboard, a worktop with a sink and a stove, the kettle, the fridge
    kx = 0.06
    p, d = inn('kitchenette', 'paint', kx, 0.56, (0.36, 0.27), 0.62, lambda q: q.box(V(-0.36, -0.27, 0.05), V(0.36, 0.27, 0.62), 0.01).box(V(-0.33, -0.23, 0), V(0.33, 0.25, 0.06), 0), at=(-0.1, -0.27, 0.32), n=(0, -1, 0))
    d('cream', lambda q: [q.box(V(a, -0.285, 0.1), V(a + 0.32, -0.268, 0.57), 0.008) for a in (-0.34, 0.02)])
    d('chrome', lambda q: [q.box(V(a, -0.3, 0.46), V(a + 0.1, -0.283, 0.48), 0.003) for a in (-0.16, 0.06)])
    wt_, d = thing('worktop', 'worktop', V(kx, VY + 0.56, ZF + 0.626), (0.37, 0.29), 0.15, lambda q: q.box(V(-0.37, -0.29, 0.0), V(0.37, 0.27, 0.15), 0.018), p, at=(-0.24, -0.12, 0.15))
    d('steel', lambda q: q.box(V(-0.34, -0.02, 0.146), V(-0.04, 0.23, 0.156), 0.003).tube([V(-0.19, 0.24, 0.15), V(-0.19, 0.24, 0.32), V(-0.19, 0.18, 0.36), V(-0.19, 0.12, 0.32)], [0.013] * 4, seg=7))
    d('iron', lambda q: q.box(V(-0.31, 0.0, 0.15), V(-0.07, 0.17, 0.158)).box(V(0.03, -0.23, 0.146), V(0.34, 0.23, 0.157), 0.003))
    p, d = thing('kettle', 'coat_b', V(kx + 0.185, VY + 0.5, ZF + 0.784), (0.165, 0.165), 0.24, lambda q: q.lathe([(0.1, 0.0), (0.135, 0.03), (0.13, 0.1), (0.09, 0.17), (0.05, 0.19), (0.045, 0.21), (0.03, 0.235)], seg=22).tube([V(-0.1, 0, 0.07), V(-0.18, 0, 0.13), V(-0.2, 0, 0.19)], [0.032, 0.022, 0.017], seg=8), wt_, gap=0.008)
    d('black', lambda q: K.torus(q, V(0, 0, 0.17), 0.1, 0.013, axis=Y, seg=16, ring=5, a0=20, a1=160))
    p, d = inn('fridge', 'fridge', 0.68, 0.57, (0.2, 0.26), 0.776, lambda q: q.box(V(-0.2, -0.25, 0.03), V(0.2, 0.26, 0.776), 0.05), at=(0.08, 0.06, 0.776))
    d('chrome', lambda q: q.box(V(-0.14, -0.285, 0.55), V(-0.11, -0.25, 0.72), 0.008).box(V(-0.02, -0.258, 0.66), V(0.15, -0.248, 0.7), 0.004))
    d('coat_b', lambda q: q.box(V(-0.02, -0.256, 0.4), V(0.08, -0.248, 0.52)), True)
    d('white', lambda q: q.box(V(0.03, -0.258, 0.28), V(0.15, -0.248, 0.44)), True)
    # the wardrobe
    p, d = inn('wardrobe', 'oak', -0.55, 0.62, (0.2, 0.2), 1.34, lambda q: q.box(V(-0.2, -0.2, 0), V(0.2, 0.22, 1.34), 0.012))
    d('cream', lambda q: q.box(V(-0.17, -0.212, 0.05), V(0.17, -0.198, 1.29), 0.006))
    d('chrome', lambda q: q.cyl(V(0.13, -0.225, 0.72), 0.015, 0.03, axis=Y, seg=8))
    # Granny, with the coffee

    def granny(p, k):
        deco(p, 'coat_d', Shape().lathe([(0.17 * k, 0.12 * k), (0.125 * k, 0.32 * k), (0.1 * k, 0.4 * k)], V(0, 0, 0), seg=16))
        deco(p, 'copper', Shape().lathe([(0.05 * k, 0), (0.055 * k, 0.05 * k), (0.035 * k, 0.12 * k), (0.02 * k, 0.14 * k)], V(0.17, -0.17, 0.46) * k, seg=12).tube([V(0.13, -0.18, 0.5) * k, V(0.09, -0.19, 0.57) * k], [0.014 * k, 0.009 * k], seg=6))
        deco(p, 'white', Shape().cyl(V(-0.13, -0.18, 0.5) * k, 0.032 * k, 0.05 * k, seg=10))
        gl = Shape()
        for s in (-1, 1):
            K.torus(gl, V(s * 0.032, -0.084, 0.632) * k, 0.022 * k, 0.003 * k, axis=Y, seg=12, ring=4)
        deco(p, 'chrome', gl)
    c = V(0.42, VY - 0.42, ZF)
    K.folk(B, 'granny', 'coat_d', 'white', c, 0, 1.2, 'grey', 'bun', ((-0.13, -0.17, 0.47), (0.16, -0.15, 0.49)), granny)
    anchor(fl, c - Z * 0.007, Z)
    # a table with a game of draughts
    p, d = inn('van_table', 'oak', -0.42, -0.25, (0.2, 0.3), 0.55, lambda q: q.box(V(-0.2, -0.3, 0.51), V(0.2, 0.3, 0.55), 0.016))
    d('steel', lambda q: q.cyl(V(0, 0, 0.26), 0.025, 0.52, seg=10).cyl(V(0, 0, 0.015), 0.13, 0.03, seg=18))
    d('cream', lambda q: q.box(V(-0.15, 0.0, 0.548), V(0.13, 0.28, 0.562), 0.003))
    d('black', lambda q: [q.box(V(-0.145 + 0.045 * i, 0.005 + 0.045 * j, 0.56), V(-0.1 + 0.045 * i, 0.05 + 0.045 * j, 0.564)) for i in range(6) for j in range(6) if (i + j) % 2], True)
    d('coat_b', lambda q: [q.cyl(V(-0.123 + 0.045 * i, 0.027 + 0.045 * j, 0.57), 0.017, 0.012, seg=8) for i, j in ((0, 1), (2, 1), (1, 2), (3, 0), (5, 2))])
    # the chest under the bed, the bed at the back, and the cat
    ch, d = inn('chest', 'oak_b', -0.98, 0, (0.17, 0.56), 0.284, lambda q: q.box(V(-0.17, -0.56, 0), V(0.18, 0.56, 0.284), 0.01))
    d('oak', lambda q: [q.box(V(0.176, a, 0.04), V(0.19, a + 0.5, 0.25), 0.006) for a in (-0.53, 0.03)])
    d('chrome', lambda q: [q.box(V(0.188, a - 0.05, 0.19), V(0.205, a + 0.05, 0.205), 0.003) for a in (-0.28, 0.28)])
    # the chest and the engine are both under the bed's board
    f = Fine().box(V(-1.84, VY - 0.76, 2.5), V(-0.78, VY + 0.76, 2.65), 0, step=0.35)
    bd = part('bed_frame', 'oak', f, bev=0.012)
    c = V(-1.31, VY, 2.657)
    mt, d = thing('mattress', 'mattress', c, (0.5, 0.73), 0.2, lambda q: q.box(V(-0.5, -0.73, 0), V(0.5, 0.73, 0.2), 0.05), bd, at=(0.3, -0.45, 0.2), gap=0.007)
    d('seat', lambda q: [q.box(V(-0.5 + 0.2 * k, -0.735, 0.03), V(-0.42 + 0.2 * k, 0.735, 0.206), 0.03) for k in range(6)], True)
    bl, d = thing('blanket', 'quilt', c + V(0.03, 0.3, 0.207), (0.44, 0.38), 0.15, lambda q: K.pillow(q, V(0, 0, 0.055), (0.95, 0.8, 0.19), n=12, plump=0.25), mt, gap=0.007)
    d('quilt_b', lambda q: [q.blob(V(-0.3 + 0.2 * i, -0.25 + 0.17 * j, 0.135), (0.035, 0.035, 0.012), seg=8, rings=4) for i in range(4) for j in range(4)])
    p = K.cat(B, 'cat', c + V(-0.12, -0.45, 0.207), 60, 'cat', 'white', 'curl', 1.25)
    anchor(mt, c + V(-0.12, -0.45, 0.2), Z)


# ===================================================================== the roof =====================================================================
RX0, RX1, RY = -1.42, 0.6, 0.62           # the hole of the pop-up roof
SL = 0.42                                 # how steeply it stands


def lid_z(x):
    return 4.19 + (x - RX0) * SL


def dome(bm, pts, cx, prof):
    rings = [[bm.verts.new(V(cx + (p.x - cx) * k, VY + (p.y - VY) * k, z)) for p in pts] for k, z in prof]
    n = len(pts)
    fs = [bm.faces.new(list(reversed(rings[0])))]
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            fs.append(bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])))
            fs[-1].smooth = True
    fs.append(bm.faces.new(rings[-1]))


def roof():
    f = Fine()
    pr = [(1.0, ZR + 0.006), (1.0, ZR + 0.03), (0.975, ZR + 0.085), (0.92, ZR + 0.14), (0.85, ZT - 0.012), (0.77, ZT)]
    dome(f.bm, outline(ZR, 0.04), 0.28, pr + [(k, ZT) for k in (0.55, 0.35, 0.15)])
    dome(f.px.bm, outline(ZR, 0.04, 8, 2), 0.28, [pr[0], pr[1], pr[3], pr[5], (0.3, ZT)])
    r = part('roof', 'cream', f)
    q = Shape()
    pts = outline(ZR, 0.05)
    q.tube(pts + [pts[0]], [0.014] * (len(pts) + 1), seg=5)
    deco(r, 'chrome', q)
    hd = Shape()       # the frame over the open door
    K.strip(hd, side(-1), spread(-0.34, 0.94, 0.3), lambda u: ZR - 0.13, lambda u: ZR + 0.004, 1, 0.07)
    deco(r, 'cream', hd)
    scr(r, V(0.775, VY - 0.3, ZT), Z, True)
    scr(r, V(0.775, VY + 0.35, ZT), Z, min_cx=0.3)
    # ----- the bed under the pop-up roof
    f = Fine().box(V(RX0, VY - RY, ZT + 0.006), V(RX1, VY + RY, ZT + 0.156), 0, step=0.35)
    b = part('roof_bed', 'oak', f, bev=0.012)
    for x in (-1.0, 0.1):
        anchor(r, V(x, VY, ZT), Z)
    zb = ZT + 0.156
    c = V(-0.52, VY, zb + 0.006)
    sl, d = thing('roof_sleeper', 'quilt', c, (0.76, 0.42), 0.27, lambda q: K.pillow(q, V(-0.12, 0, 0.17), (1.3, 0.9, 0.22), n=14, plump=0.25), b, at=(0.3, 0, 0.275))
    d('mattress', lambda q: q.box(V(-0.78, -0.46, 0), V(0.95, 0.46, 0.13), 0.04))
    d('quilt_b', lambda q: [q.blob(V(-0.6 + 0.2 * i, -0.3 + 0.2 * j, 0.272), (0.04, 0.04, 0.012), seg=8, rings=4) for i in range(5) for j in range(4) if not (i == 2 and j in (1, 2))])
    d('pillow', lambda q: K.pillow(q, V(0.72, 0.12, 0.19), (0.34, 0.5, 0.16), n=10))
    g = at_(c + V(0.62, -0.05, 0.12), 90, 1.1)
    K.human(B, sl, g, 'coat_c', None, 14, hair='hair_b', arms=((-0.1, -0.2, 0.2), (0.12, -0.2, 0.22)), nod=6)
    d('black', lambda q: q.cyl(V(0.86, 0.06, 0.38), 0.022, 0.13, axis=X, seg=9))
    d('lamp', lambda q: q.cyl(V(0.935, 0.06, 0.38), 0.032, 0.03, axis=X, seg=12))
    # ----- the canvas round it, striped, with a window at the front
    f = Fine()
    t = 0.035
    x0, x1, y = RX0 + 0.03, RX1 - 0.03, RY - 0.05
    top = lambda x: lid_z(x)  # noqa: E731
    for s in (-1, 1):
        f.px.prism([V(x0, VY + s * y, zb + 0.006), V(x1, VY + s * y, zb + 0.006), V(x1, VY + s * y, top(x1)), V(x0, VY + s * y, top(x0))], Y * -s * t)
    f.px.box(V(x1 - t, VY - y + t + 0.002, zb + 0.008), V(x1 - 0.002, VY + y - t - 0.002, top(x1) - 0.004), 0)
    wob = lambda u, z: 0.016 * math.sin((z - zb) * 26)  # noqa: E731
    Fs = {s: (lambda u, z, d=0.0, s=s: (V(u, VY + s * (y + wob(u, z) + d), z), V(0, s, 0))) for s in (-1, 1)}

    def cloth(q):
        for s in (-1, 1):
            K.strip(q, Fs[s], [x0 + (x1 - x0) * k / 18 for k in range(19)], lambda u: zb + 0.006, top, 20, 0.02)
        K.ringed(q, lambda u, z, d=0.0: (V(x1 + d, u, z), X), (VY - y, VY + y, zb + 0.006, top(x1)), (VY, zb + 0.52, 0.4, 0.27), 0.02, 40, 3)
    f.look(cloth)
    cv = part('pop_up_canvas', 'canvas', f)
    st = Shape()
    n = 9
    for s in (-1, 1):
        for k in range(0, n, 2):
            us = [x0 + (x1 - x0) * (k + h) / n for h in (0, 0.5, 1)]
            vs = [[st.bm.verts.new(Fs[s](u, zb + 0.006 + (top(u) - zb - 0.006) * j / 20, 0.006)[0]) for j in range(21)] for u in us]
            for a, b_ in zip(vs, vs[1:]):
                for j in range(20):
                    fc = st.bm.faces.new((a[j], b_[j], b_[j + 1], a[j + 1]))
                    fc.normal_update()
                    if fc.normal.y * s < 0:
                        fc.normal_flip()
    decal(deco(cv, 'canvas_b', st))
    decal(deco(cv, 'glass', Shape().box(V(x1 - 0.014, VY - 0.41, zb + 0.24), V(x1 - 0.01, VY + 0.41, zb + 0.8))))
    scr(cv, V(0.2, VY - y - 0.004, 4.42), -Y, True)
    scr(cv, V(0.2, VY + y + 0.004, 4.42), Y, min_cx=0.2)
    plate = Shape()
    for s in (-1, 1):
        plate.box(V(0.07, VY + s * (y + 0.004) - 0.02, 4.3), V(0.33, VY + s * (y + 0.004) + 0.02, 4.54), 0.008)
    deco(cv, 'leather', plate)
    # ----- the lid
    a = math.atan(SL)
    fr = frame(V(RX0, VY, lid_z(RX0) + 0.008), V(math.cos(a), 0, math.sin(a)), Y, V(-math.sin(a), 0, math.cos(a)))
    ln = (RX1 - RX0) / math.cos(a)
    f = Fine().box(V(-0.1, -0.71, 0), V(ln + 0.12, 0.71, 0.11), 0, fr, step=0.35)
    l_ = part('pop_up_roof', 'cream', f, bev=0.035, seg=3)
    q = Shape()
    for s in (-1, 1):
        q.tube([V(0.35, VY + s * 0.655, ZT + 0.1), fr @ V(ln - 0.25, s * 0.655, 0.0)], [0.014, 0.014], seg=6)
        q.tube([V(0.35, VY + s * 0.655, ZT + 0.1), V(0.35 + 0.16, VY + s * 0.655, ZT + 0.5)], [0.022, 0.022], seg=6)
    deco(l_, 'steel', q)
    decal(deco(l_, 'paint', Shape().box(V(-0.06, -0.5, 0.108), V(0.55, -0.42, 0.113), 0, fr).box(V(-0.06, 0.42, 0.108), V(0.55, 0.5, 0.113), 0, fr)))
    ez = fr.to_3x3() @ Z
    scr(l_, fr @ V(0.68, 0.45, 0.11), ez, True)
    scr(l_, fr @ V(0.68, -0.45, 0.11), ez, min_cx=0.1)
    scr(l_, fr @ V(0.06, 0.15, 0.11), ez, min_cx=0.4)
    # a solar panel, and the crow the campsite is named after
    f = Fine()
    f.px.box(V(0.92, -0.52, 0.116), V(1.95, 0.52, 0.27), 0, fr)
    f.look(lambda q: q.box(V(0.92, -0.52, 0.21), V(1.95, 0.52, 0.262), 0.01, fr))
    p = part('solar_panel', 'steel', f, 0.0)
    q = Shape()
    for i in range(6):
        for j in range(6):
            q.box(V(0.95 + 0.163 * i, -0.49 + 0.164 * j, 0.262), V(1.1 + 0.163 * i, -0.34 + 0.164 * j, 0.268), 0, fr)
    decal(deco(p, 'solar', q))
    q = Shape()
    for i in (1.0, 1.85):
        for j in (-0.42, 0.42):
            q.box(V(i - 0.03, j - 0.03, 0.11), V(i + 0.03, j + 0.03, 0.215), 0, fr)
    deco(p, 'iron', q)
    scr(p, fr @ V(1.435, 0.0, 0.27), ez, True)
    anchor(l_, fr @ V(1.435, 0, 0.11), ez)
    crow(fr @ V(0.12, -0.42, 0.116), fr, l_)
    # ----- the luggage rack at the front
    c = V(1.42, VY, ZT + 0.006)
    f = Fine()
    f.px.box(c + V(-0.44, -0.6, 0), c + V(0.44, 0.6, 0.15), 0)

    def slats(q):
        for k in range(8):
            y = -0.56 + 0.16 * k
            q.box(c + V(-0.44, y - 0.035, 0.12), c + V(0.44, y + 0.035, 0.15), 0.006)
        for x in (-0.36, 0.36):
            q.box(c + V(x - 0.03, -0.6, 0.07), c + V(x + 0.03, 0.6, 0.125), 0.004)
    f.look(slats)
    rk = part('roof_rack', 'oak', f)
    q = Shape()
    ring = [V(-0.44, -0.6, 0), V(0.44, -0.6, 0), V(0.44, 0.6, 0), V(-0.44, 0.6, 0), V(-0.44, -0.6, 0)]
    for z in (0.15, 0.27):
        q.tube([c + v + Z * z for v in ring], [0.012] * 5, seg=5)
    for v in ring[:4] + [V(0, -0.6, 0), V(0, 0.6, 0), V(0.44, 0, 0), V(-0.44, 0, 0)]:
        q.tube([c + v, c + v + Z * 0.27], [0.012] * 2, seg=5)
    deco(rk, 'chrome', q)
    anchor(r, V(c.x + 0.1, VY, ZT), Z)
    z = c.z + 0.157
    s1, d = thing('suitcase', 'leather', V(1.4, VY - 0.27, z), (0.36, 0.26), 0.22, lambda q: q.box(V(-0.36, -0.26, 0), V(0.36, 0.26, 0.22), 0.035), rk, gap=0.007)
    d('leather_b', lambda q: [q.box(V(a - 0.03, -0.268, -0.002), V(a + 0.03, 0.268, 0.226), 0.004) for a in (-0.24, 0.24)] + [q.box(V(-0.365, -0.265, 0.1), V(0.365, 0.265, 0.115), 0.004)])
    d('chrome', lambda q: [q.box(V(a - 0.03, -0.28, 0.08), V(a + 0.03, -0.262, 0.14), 0.004) for a in (-0.24, 0.24)] + [K.torus(q, V(0, -0.262, 0.11), 0.06, 0.012, axis=Z, seg=12, ring=5, a0=180, a1=360)])
    p, d = thing('small_suitcase', 'paint', V(1.36, VY - 0.27, z + 0.227), (0.25, 0.2), 0.17, lambda q: q.box(V(-0.25, -0.2, 0), V(0.25, 0.2, 0.17), 0.03), s1, turn=9, gap=0.007, mc=0.15)
    d('cream', lambda q: [q.box(V(a - 0.018, -0.206, -0.002), V(a + 0.018, 0.206, 0.176), 0.003) for a in (-0.17, 0.17)])
    d('coat_b', lambda q: q.cyl(V(0.07, 0.1, 0.17), 0.05, 0.004, seg=14), True)
    p, d = thing('sleeping_bags', 'bag', V(1.42, VY + 0.3, z), (0.33, 0.21), 0.32, lambda q: q.cyl(V(0, -0.1, 0.12), 0.115, 0.66, axis=X, seg=18, bev=0.02).cyl(V(0, 0.1, 0.12), 0.115, 0.62, axis=X, seg=18, bev=0.02).cyl(V(0, 0, 0.255), 0.07, 0.4, axis=X, seg=14), rk, gap=0.007)
    d('bag_b', lambda q: [K.torus(q, V(a, -0.1, 0.12), r, 0.012, axis=X, seg=16, ring=4) for a in (-0.332, 0.332) for r in (0.03, 0.07)])
    d('leather_b', lambda q: [K.torus(q, V(a, b, 0.12), 0.117, 0.01, axis=X, seg=18, ring=4) for a in (-0.18, 0.18) for b in (-0.1, 0.1)] + [q.box(V(-0.05, -0.05, 0.3), V(0.05, 0.05, 0.325), 0.006)])
    awning()


def crow(c, fr, host):
    f = Fine()
    f.px.box(c + V(-0.165, -0.165, 0), c + V(0.165, 0.165, 0.3))
    g = at_(c, 60)
    f.look(lambda q: place(K.blend(q, [(V(0, 0.03, 0.14), (0.075, 0.12, 0.08)), (V(0, -0.07, 0.23), (0.055, 0.06, 0.055)), (V(0, 0.17, 0.12), (0.045, 0.1, 0.025))], 0.03).tube([V(0.03, 0, 0.09), V(0.03, 0, 0)], [0.011] * 2, seg=5).tube([V(-0.03, 0, 0.09), V(-0.03, 0, 0)], [0.011] * 2, seg=5), g))
    p = part('crow', 'bird', f, 0.2)
    deco(p, 'beak', place(Shape().cyl(V(0, -0.155, 0.225), 0.022, 0.09, axis=(0, -1, -0.15), r2=0.003, seg=7), g))
    deco(p, 'white', place(Shape().blob(V(0.036, -0.105, 0.245), (0.012, 0.012, 0.012), seg=7, rings=5).blob(V(-0.036, -0.105, 0.245), (0.012, 0.012, 0.012), seg=7, rings=5), g))
    scr(p, c + V(0, 0, 0.3) + (g.to_3x3() @ V(0, 0.03, -0.075)), Z, True, 0.2)


def awning():
    a, b = V(0, VY - 0.98, 3.95), V(0, -2.0, 3.42)
    ey = (b - a).normalized()
    ez = X.cross(ey)
    ez = ez if ez.z > 0 else -ez
    ex = ey.cross(ez)
    ln = (b - a).length
    x0, x1 = -1.78, -0.06
    fr = frame(V(0, a.y, a.z), ex, ey, ez)
    s = 1 if ex.x > 0 else -1
    f = Fine().box(V(min(s * x0, s * x1), 0, 0), V(max(s * x0, s * x1), ln, 0.035), 0, fr, step=0.25)
    p = part('awning', 'awn', f)
    st, sc, sd = Shape(), Shape(), Shape()
    n = 8
    for k in range(n):
        u0, u1 = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        q = sd if k % 2 else sc
        if k % 2:
            for z in (0.038, -0.003):
                st.bm.faces.new([st.bm.verts.new(fr @ V(s * u, v, z)) for u, v in ((u0, 0.0), (u1, 0.0), (u1, ln), (u0, ln))])
        # the scallops along the front
        um, r = (u0 + u1) / 2, (u1 - u0) / 2
        o = fr @ V(s * um, ln, 0.018)
        q.prism([o + X * r + Z * 0.012, o + X * r - Z * 0.09] + [o + X * r * math.cos(w) - Z * (0.09 + 0.09 * math.sin(w)) for w in (PI * j / 8 for j in range(1, 8))] + [o - X * r - Z * 0.09, o - X * r + Z * 0.012], -Y * 0.016)
    for f_ in st.bm.faces:
        f_.normal_update()
    decal(deco(p, 'awn_b', st))
    deco(p, 'awn_b', sd)
    deco(p, 'awn', sc)
    po, lp, wr = Shape(), Shape(), Shape()
    for x in (x0 + 0.05, x1 - 0.05):
        o = fr @ V(s * x, ln - 0.05, 0)
        po.tube([V(o.x, o.y, TF), o], [0.022, 0.018], seg=8).cyl(V(o.x, o.y, TF + 0.012), 0.05, 0.024, seg=10)
        q = V(o.x + (0.35 if x > 0 else -0.35), o.y - 0.45, TF + 0.02)
        wr.tube([o, q], [0.006, 0.006], seg=4)
        po.cyl(q, 0.012, 0.12, axis=(0.3 if x > 0 else -0.3, -0.3, 1), seg=5)
    deco(p, 'oak', po)
    pts = [V(x0 + 0.06 + (x1 - x0 - 0.12) * k / 24, -2.03, 3.27 - 0.075 * abs(math.sin(PI * k / 6))) for k in range(25)]
    wr.tube(pts, [0.006] * 25, seg=4)
    for k in range(1, 24, 2):
        lp.blob(pts[k] - Z * 0.04, (0.026, 0.026, 0.036), seg=8, rings=6)
    decal(deco(p, 'black', wr))
    deco(p, 'lamp', lp)
    pl = Shape()
    for x, v, mc in ((-1.42, 0.62, 0), (-0.42, 0.62, 0), (-0.92, 1.0, 0.2)):
        pl.cyl(fr @ V(s * x, v, 0.035), 0.12, 0.012, axis=ez, seg=18)
        scr(p, fr @ V(s * x, v, 0.041), ez, not mc, mc)
    deco(p, 'leather', pl)


# ===================================================================== on the pitch =====================================================================
def camp_chair(name, x, y, turn, m, who=None, **k):
    """A folding chair; who(part, seat frame) sits in it."""
    h = 0.98 if who else 0.4

    def look(q):
        n = 8
        K.sheet(q, [[V(-0.2 + 0.4 * i / n, yy, z - 0.02 * (1 - (2 * i / n - 1) ** 2)) for yy, z in ((-0.2, 0.33), (0.0, 0.3), (0.14, 0.31), (0.19, 0.45), (0.25, 0.75))] for i in range(n + 1)], 0.02)
    p, d = pitch(name, m, x, y, (0.21, 0.22), h, look, turn=turn, at=None if who else (0, -0.03, 0.4), **k)

    def legs(q):
        for s in (-1, 1):
            q.tube([V(s * 0.21, -0.22, 0), V(s * 0.21, 0.2, 0.42), V(s * 0.21, 0.27, 0.78)], [0.014] * 3, seg=6)
            q.tube([V(s * 0.21, 0.24, 0), V(s * 0.21, -0.2, 0.34), V(s * 0.21, -0.22, 0.52), V(s * 0.21, 0.2, 0.52)], [0.014] * 4, seg=6)
        for a, z in ((-0.2, 0.33), (0.27, 0.77)):
            q.tube([V(-0.21, a, z), V(0.21, a, z)], [0.014] * 2, seg=6)
    d('oak_b', legs)
    if who:
        who(p, at_(V(x, y, ZG + 0.31), turn, 1.35))
    return p, d


def cap_on(host, up, m, brim=0.0, k=1.0):
    q = Shape().blob(V(0, 0.015, 0.428), (0.094 * k, 0.092 * k, 0.083), seg=14, rings=8)
    if brim:
        q.cyl(V(0, 0, 0.43), brim, 0.012, seg=22)
    else:
        q.box(V(-0.06, -0.165, 0.432), V(0.06, -0.06, 0.446), 0.006)
    deco(host, m, place(q, up))


def camp():
    # the table under the awning, laid for breakfast
    TX, TY = -0.78, -1.2
    def table(q):
        n, k = 14, 10
        hx, hy = 0.5, 0.31

        def at(u, v):
            x, y = u * (hx + 0.07), v * (hy + 0.07)
            ox, oy = max(abs(x) - hx, 0), max(abs(y) - hy, 0)
            dr = max(ox, oy)
            return V(max(-hx - 0.015, min(hx + 0.015, x)) + (0.012 * math.sin(y * 22) if ox else 0), max(-hy - 0.015, min(hy + 0.015, y)) + (0.012 * math.sin(x * 22) if oy else 0), 0.62 - dr * 2.4)
        K.sheet(q, [[at(-1 + 2 * i / n, -1 + 2 * j / k) for j in range(k + 1)] for i in range(n + 1)], 0.012)
    p, d = pitch('camp_table', 'white', TX, TY, (0.5, 0.31), 0.62, table, at=(0.02, 0.02, 0.62))
    d('coat_b', lambda q: [q.box(V(-0.5 + 0.1 * i, -0.31, 0.6195), V(-0.45 + 0.1 * i, 0.31, 0.6225)) for i in range(10)] + [q.box(V(-0.5, -0.31 + 0.1 * j, 0.62), V(0.5, -0.26 + 0.1 * j, 0.6235)) for j in range(6)], True)
    d('oak_b', lambda q: [q.tube([V(a, -b, 0), V(a, b, 0.6)], [0.016] * 2, seg=6) for a in (-0.42, 0.42) for b in (-0.27, 0.27)])
    d('white', lambda q: [q.cyl(V(a, b, 0.632), 0.075, 0.014, seg=18).cyl(V(a + 0.1, b + 0.05, 0.66), 0.028, 0.07, seg=10) for a, b in ((-0.34, 0.0), (0.3, 0.02), (-0.05, -0.2))])
    d('oak', lambda q: q.blob(V(0.06, 0.2, 0.67), (0.12, 0.055, 0.055), seg=12, rings=8).box(V(-0.1, 0.13, 0.624), V(0.22, 0.27, 0.64), 0.004))
    d('coat_c', lambda q: q.cyl(V(-0.36, 0.0, 0.648), 0.022, 0.02, seg=10).cyl(V(-0.2, 0.2, 0.68), 0.035, 0.1, seg=12).box(V(0.24, 0.13, 0.624), V(0.36, 0.24, 0.68), 0.01))
    d('coat_b', lambda q: q.cyl(V(-0.2, 0.2, 0.735), 0.037, 0.02, seg=12).cyl(V(0.42, 0.18, 0.67), 0.03, 0.09, seg=10))

    # Mum with her book on one side of it, and a chair with a guitar on the other
    def mum(p, g):
        up = K.human(B, p, g, 'coat_a', trousers='white', lean=10, hair='hair', style='long', arms=((-0.1, -0.21, 0.2), (0.1, -0.21, 0.2)), feet='coat_b')
        cap_on(p, up, 'oak', 0.19)
        q = Shape()
        for s in (-1, 1):
            q.box(V(min(0, s * 0.1), -0.27, 0.16), V(max(0, s * 0.1), -0.255, 0.29), 0.003, Matrix.Rotation(s * 0.25, 4, 'Z'))
        deco(p, 'coat_d', place(q, g))
    camp_chair('mum', -1.7, -1.2, 78, 'green', mum)
    p, d = camp_chair('guitar_chair', 0.22, -1.38, 28, 'green')
    d('oak', lambda q: K.blend(q, [(V(0, -0.02, 0.45), (0.17, 0.05, 0.14)), (V(0, 0.035, 0.66), (0.125, 0.045, 0.11))], 0.03))
    d('leather_b', lambda q: bar(q, V(0, 0.02, 0.66), V(0, 0.2, 1.2), 0.045, 0.02).box(V(-0.035, 0.19, 1.18), V(0.035, 0.225, 1.3), 0.008).cyl(V(0, -0.052, 0.54), 0.05, 0.02, axis=(0, -1, 0.25), seg=14))
    # ----- the fire, with a pan of sausages
    FX, FY = 2.1, -2.3
    def stones(q):
        for k in range(11):
            a = 2 * PI * k / 11
            r = 0.36 + 0.02 * math.sin(k * 2.2)
            q.blob(V(r * math.cos(a), r * math.sin(a), 0.055), (0.09, 0.085, 0.075), seg=8, rings=6, shape=lambda v: v * (1 + 0.12 * math.sin(v.x * 5 + k)))  # noqa: B023
    fp, d = pitch('campfire', 'rock', FX, FY, (0.4, 0.4), 0.15, stones, at=None)
    d('log', lambda q: [q.cyl(V(0.09 * math.cos(a), 0.09 * math.sin(a), 0.1), 0.04, 0.36, axis=(math.cos(a), math.sin(a), 0.42), seg=8) for a in (0.3, 1.6, 2.8, 4.1, 5.3)])
    d('ember', lambda q: q.blob(V(0, 0, 0.02), (0.2, 0.2, 0.05), seg=12, rings=6))
    flame = lambda q, c, r, h, a: q.tube([c, c + V(0.02 * math.cos(a), 0.02 * math.sin(a), h * 0.3), c + V(-0.03 * math.cos(a), 0.03 * math.sin(a), h * 0.65), c + V(0.03 * math.cos(a), -0.02, h)], [r * 0.7, r, r * 0.5, 0.004], seg=9)  # noqa: E731
    d('flame', lambda q: [flame(q, V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.08), 0.065, h, a) for a, h in ((0.5, 0.28), (1.9, 0.33), (3.2, 0.27), (4.4, 0.34), (5.5, 0.25))])
    d('flame_b', lambda q: [flame(q, V(0.03 * math.cos(a), 0.03 * math.sin(a), 0.1), 0.055, h, a) for a, h in ((0.0, 0.3), (2.1, 0.36), (4.2, 0.28))])
    gr = V(FX, FY, ZG + 0.157)
    p, d = thing('frying_pan', 'iron', gr, (0.2, 0.2), 0.33, lambda q: q.lathe([(0.15, 0.27), (0.2, 0.28), (0.215, 0.33), (0.2, 0.33), (0.19, 0.3), (0.02, 0.298)], seg=26).tube([V(-0.2, 0, 0.32), V(-0.55, 0.0, 0.36)], [0.016, 0.02], seg=7), fp, turn=25, gap=0.007, at=(0, 0, 0.332))
    d('steel', lambda q: [K.torus(q, V(0, 0, 0.255), r, 0.009, seg=24, ring=5) for r in (0.13, 0.25)] + [q.tube([V(0.25 * math.cos(a), 0.25 * math.sin(a), 0.255), V(0.33 * math.cos(a), 0.33 * math.sin(a), -0.15)], [0.01] * 2, seg=5) for a in (0.5, 2.6, 4.7)] + [bar(q, V(-0.25, b, 0.255), V(0.25, b, 0.255), 0.01) for b in (-0.08, 0.08)])
    d('sausage', lambda q: [q.tube([V(a - 0.065, b, 0.318), V(a, b + 0.012, 0.322), V(a + 0.065, b, 0.318)], [0.02, 0.026, 0.02], seg=8) for a, b in ((-0.03, -0.12), (0.03, 0.12))] + [q.cyl(V(0, 0, 0.318), 0.075, 0.026, seg=16)])

    # Dad turns them
    def dad(p, k):
        K.apron(B, p, 'white', k)
        deco(p, 'steel', Shape().tube([V(0.12, -0.17, 0.42) * k, V(0.05, -0.36, 0.4) * k], [0.008 * k] * 2, seg=5).box(V(0.02, -0.42, 0.39) * k, V(0.07, -0.35, 0.4) * k))
        deco(p, 'hair', Shape().blob(V(0, -0.06, 0.575) * k, (0.06 * k, 0.045 * k, 0.04 * k), seg=10, rings=6))
        cap_on(p, Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, 0.225)), 'coat_a')
    x, y = 1.18, -2.5
    K.folk(B, 'dad', 'coat_b', 'denim', V(x, y, ZG), 78, 1.18, 'hair', 'short', ((-0.18, -0.05, 0.38), (0.12, -0.17, 0.42)), dad)
    anchor(turf_at(x, y), V(x, y, TF), Z)
    # a girl on a log with a marshmallow

    def log(q):
        q.cyl(V(0, 0.02, 0.14), 0.14, 0.95, axis=X, seg=14)
    p, d = pitch('log_seat', 'log', 3.12, -2.2, (0.3, 0.18), 0.92, log, turn=-100, at=(0, 0, 0.9))
    d('log_b', lambda q: [q.cyl(V(a, 0.02, 0.14), 0.115, 0.012, axis=X, seg=14) for a in (-0.478, 0.478)])
    g = at_(V(3.12, -2.2, ZG + 0.27), -100, 1.2)
    up = K.human(B, p, g, 'coat_c', trousers='denim', hair='hair_b', style='bun', lean=-4, arms=((-0.15, -0.14, 0.06), (0.1, -0.2, 0.2)))
    deco(p, 'oak_b', place(Shape().tube([V(0.1, -0.16, 0.19), V(0.05, -0.62, 0.24)], [0.007, 0.005], seg=5), g))
    deco(p, 'white', place(Shape().cyl(V(0.047, -0.62, 0.24), 0.03, 0.06, axis=(-0.1, -1, 0.1), seg=10), g))

    # the dog has smelt them too
    def dog(q):
        K.blend(q, [(V(0, 0.09, 0.13), (0.12, 0.14, 0.13)), (V(0, 0.01, 0.25), (0.09, 0.1, 0.13)), (V(0, -0.05, 0.43), (0.09, 0.085, 0.08)), (V(0, -0.14, 0.41), (0.045, 0.07, 0.038))], 0.035)
        for s in (-1, 1):
            q.tube([V(s * 0.055, -0.05, 0.26), V(s * 0.06, -0.1, 0.02)], [0.04, 0.03], seg=8).blob(V(s * 0.06, -0.12, 0.02), (0.035, 0.05, 0.022), seg=8, rings=5)
            q.blob(V(s * 0.095, -0.03, 0.42), (0.022, 0.045, 0.075), seg=8, rings=6)
        q.tube([V(0, 0.2, 0.05), V(0.06, 0.3, 0.1), V(0.08, 0.34, 0.2)], [0.03, 0.025, 0.008], seg=7)
    p, d = pitch('dog', 'dog', 1.55, -1.45, (0.17, 0.2), 0.3, dog, turn=32, at=(0, 0.1, 0.27), n=(0, 0.35, 1))
    d('dog_b', lambda q: q.blob(V(0, -0.07, 0.25), (0.055, 0.045, 0.1), seg=9, rings=7).blob(V(0, -0.165, 0.395), (0.036, 0.04, 0.026), seg=9, rings=6))
    d('black', lambda q: [q.blob(V(0, -0.21, 0.42), (0.02, 0.014, 0.015), seg=7, rings=5)] + [q.blob(V(s * 0.037, -0.123, 0.455), (0.011, 0.009, 0.013), seg=6, rings=4) for s in (-1, 1)])
    d('coat_b', lambda q: K.torus(q, V(0, -0.02, 0.35), 0.075, 0.013, axis=(0, -0.3, 1), seg=16, ring=5))
    # ----- a cool box, and the sign of the campsite
    p, d = pitch('cool_box', 'cooler', 3.2, -3.25, (0.25, 0.18), 0.4, lambda q: q.box(V(-0.25, -0.17, 0), V(0.25, 0.17, 0.33), 0.03), turn=12, mc=0.1)
    d('white', lambda q: q.box(V(-0.26, -0.18, 0.32), V(0.26, 0.18, 0.4), 0.02).tube([V(-0.27, 0, 0.24), V(-0.27, -0.03, 0.43), V(0.27, -0.03, 0.43), V(0.27, 0, 0.24)], [0.013] * 4, seg=6))
    p, d = pitch('sign', 'oak_b', 3.35, -0.95, (0.17, 0.17), 1.62, lambda q: q.cyl(V(0, 0, 0.81), 0.05, 1.62, seg=10), turn=30)

    def planks(q):
        q.prism([V(-0.42, -0.075, 1.2), V(0.36, -0.075, 1.2), V(0.48, -0.075, 1.32), V(0.36, -0.075, 1.44), V(-0.42, -0.075, 1.44)], Y * 0.035, 0.006)
        q.prism([V(0.36, -0.075, 0.92), V(-0.34, -0.075, 0.92), V(-0.45, -0.075, 1.02), V(-0.34, -0.075, 1.12), V(0.36, -0.075, 1.12)], Y * 0.035, 0.006)
    d('oak', planks)
    g = at_(V(3.35, -0.95, ZG), 30)
    for s, z, h in (('DE KRAAI', 1.32, 0.115), ('DOUCHES', 1.02, 0.085)):
        deco(p, 'white', K.letters(Shape(), s, g @ facing(V(0.0, -0.076, z), -Y), h, 0.012, 0.004))
    # ----- the children's tent, a sleeping bag in it with somebody's feet sticking out
    tent(-1.62, -2.78)
    # ----- a bicycle at the back of the van
    K.bicycle(B, 'bicycle', V(-2.38, VY - 0.05, ZG), V(0.05, 1, 0), 'coat_b', 0.2, 'oak')
    anchor(turf_at(-2.38, VY - 0.05), V(-2.38, VY - 0.05, TF), Z, 0.2)
    # ----- behind the van: firs, firewood, and the fox with the rest of the sausages
    for x, y, h, sd, mc in ((-2.2, 2.1, 4.9, 0.4, 0), (3.32, 2.12, 4.2, 1.3, 0), (2.3, 2.22, 1.5, 2.6, 0.2)):
        K.fir_tree(B, V(x, y, ZG), h, turf_at(x, y), mc, sd, 0.145 if h > 3 else 0.21, gap=0.007)
    p, d = pitch('chopping_block', 'log', -0.45, 2.24, (0.19, 0.19), 0.34, lambda q: q.cyl(V(0, 0, 0.17), 0.18, 0.34, r2=0.165, seg=16), mc=0.15, at=(0.0, 0, 0.35))
    d('log_b', lambda q: q.cyl(V(0, 0, 0.342), 0.145, 0.012, seg=16))
    d('oak', lambda q: q.tube([V(0.12, 0.08, 0.36), V(0.42, 0.12, 0.62)], [0.015, 0.018], seg=7))
    d('steel', lambda q: q.prism([V(0.06, 0.05, 0.33), V(0.16, 0.06, 0.45), V(0.2, 0.07, 0.4), V(0.12, 0.05, 0.31)], Y * 0.035))
    fox(1.05, 2.2)


def bits():
    # a step in front of the door, a water can, and a ball
    p, d = pitch('step', 'oak', 0.45, -0.62, (0.3, 0.17), 0.24, lambda q: q.box(V(-0.3, -0.17, 0.2), V(0.3, 0.17, 0.24), 0.01).box(V(-0.27, -0.14, 0), V(-0.22, 0.14, 0.2), 0).box(V(0.22, -0.14, 0), V(0.27, 0.14, 0.2), 0))
    d('coat_b', lambda q: q.box(V(-0.2, -0.11, 0.238), V(0.2, 0.11, 0.25), 0.004), True)
    p, d = pitch('water_can', 'cooler', -1.02, 2.2, (0.17, 0.165), 0.42, lambda q: q.box(V(-0.17, -0.1, 0), V(0.17, 0.1, 0.36), 0.04).box(V(-0.12, -0.03, 0.34), V(0.05, 0.03, 0.42), 0.015), mc=0.1, at=(-0.035, 0, 0.42))
    d('white', lambda q: q.cyl(V(0.12, 0, 0.38), 0.035, 0.05, seg=10))
    p, d = pitch('football', 'white', 0.75, -3.25, (0.165, 0.165), 0.3, lambda q: q.blob(V(0, 0, 0.15), (0.15,) * 3, seg=18, rings=12), mc=0.1)

    def spots(q):
        t = (1 + 5 ** 0.5) / 2
        for v in [V(0, a, b * t) for a in (-1, 1) for b in (-1, 1)] + [V(a, b * t, 0) for a in (-1, 1) for b in (-1, 1)] + [V(b * t, 0, a) for a in (-1, 1) for b in (-1, 1)]:
            v = Matrix.Rotation(0.4, 3, 'X') @ v.normalized()
            x = (v.cross(Z) if abs(v.z) < 0.9 else v.cross(X)).normalized()
            y = v.cross(x)
            q.prism([V(0, 0, 0.15) + v * 0.146 + (x * math.cos(k * PI * 0.4) + y * math.sin(k * PI * 0.4)) * 0.052 for k in range(5)], v * 0.007)
    d('black', spots)
    p, d = pitch('swim_ring', 'awn', -0.45, -3.3, (0.27, 0.27), 0.15, lambda q: K.torus(q, V(0, 0, 0.075), 0.2, 0.075, axis=Z, seg=30, ring=12), at=(0.2, 0, 0.152))
    d('cap', lambda q: [K.torus(q, V(0, 0, 0.075), 0.2, 0.0765, axis=Z, seg=6, ring=12, a0=a, a1=a + 36) for a in range(20, 380, 72)])
    p, d = pitch('basket', 'oak', 1.02, -2.02 + 0.1, (0.2, 0.165), 0.24, lambda q: q.box(V(-0.2, -0.14, 0), V(0.2, 0.14, 0.2), 0.03).box(V(-0.21, -0.15, 0.19), V(0.21, 0.15, 0.235), 0.012), turn=20, mc=0.1, at=(0.1, 0, 0.24))
    d('oak_b', lambda q: [K.torus(q, V(0, 0, 0.2), 0.16, 0.012, axis=Y, seg=18, ring=6, a0=0, a1=180)] + [q.box(V(-0.204, -0.144, 0.04 + 0.05 * k), V(0.204, 0.144, 0.055 + 0.05 * k), 0.003) for k in range(3)])
    d('coat_b', lambda q: q.box(V(-0.22, -0.05, 0.236), V(-0.05, 0.16, 0.243)).box(V(-0.05, -0.155, 0.1), V(-0.2, -0.152, 0.243)), True)


def tent(x, y):
    """A ridge tent along x, open to the right."""
    c = V(x, y, ZG)
    host = turf_at(x, y)
    L, wy, h = 0.72, 0.52, 0.98
    bag, d = thing('sleeping_bag', 'bag', c, (0.62, 0.3), 0.27, lambda q: K.pillow(q, V(-0.05, 0, 0.13), (1.15, 0.52, 0.27), n=14, plump=0.3), host, gap=0.007, at=(-0.05, 0, 0.27))
    d('bag_b', lambda q: q.box(V(-0.68, -0.44, 0), V(0.68, 0.44, 0.02), 0.006))
    d('skin', lambda q: [q.blob(V(0.6, s * 0.075, 0.15), (0.05, 0.032, 0.085), seg=9, rings=6) for s in (-1, 1)] + [q.blob(V(0.62, s * (0.055 + 0.018 * k), 0.23 - 0.006 * k), (0.017, 0.012, 0.017), seg=6, rings=4) for s in (-1, 1) for k in range(4)])
    sl = math.atan2(h, wy)
    for s in (-1, 1):
        n = V(0, s * math.sin(sl), math.cos(sl))
        up = V(0, -s * math.cos(sl), math.sin(sl))
        ln = math.hypot(h, wy)
        fr = frame(c + V(0, s * wy, 0.004), up.cross(n), up, n)
        f = Fine().box(V(-L, 0.0, 0.0), V(L, ln - 0.004, 0.03), 0, fr, step=0.24)
        p = part('tent', 'tent', f)
        q = Shape()
        for u in (-L + 0.012, L - 0.05):
            q.box(V(u, 0, 0.028), V(u + 0.038, ln - 0.004, 0.036), 0, fr)
        decal(deco(p, 'tent_b', q))
        q = Shape()
        for u in (-L + 0.02, 0, L - 0.02):
            o = fr @ V(u, 0.05, 0.03)
            e = V(o.x, o.y + s * 0.13, TF + 0.02)
            q.tube([o, e], [0.006] * 2, seg=4).cyl(e, 0.01, 0.09, axis=(0, s * 0.3, 1), seg=5)
        deco(p, 'oak_b', q)
        pl = Shape()
        for u, v, mc in ((-0.34, 0.55, 0), (0.34, 0.55, 0.2)):
            pl.cyl(fr @ V(u, v, 0.03), 0.11, 0.012, axis=n, seg=16)
            scr(p, fr @ V(u, v, 0.036), n, not mc, mc)
        deco(p, 'leather', pl)
        if s > 0:
            q = Shape().prism([c + V(-L, -wy + 0.03, 0.01), c + V(-L, wy - 0.03, 0.01), c + V(-L, 0, h - 0.04)], X * 0.012)
            deco(p, 'tent_b', q)
            q = Shape()
            for a in (-L, L):
                q.cyl(c + V(a * 0.985, 0, h / 2), 0.016, h, seg=7)
            deco(p, 'oak', q)
            # the flaps at the entrance, tied back
            fl = Shape()
            for k in (-1, 1):
                fl.prism([c + V(L - 0.01, k * wy, 0.0), c + V(L - 0.01, k * (wy - 0.17), 0.0), c + V(L - 0.01, k * 0.2, 0.42), c + V(L - 0.01, 0.0, h - 0.02), c + V(L - 0.01, k * 0.02, h - 0.02)], X * 0.012)
            deco(p, 'tent_b', fl)


def fox(x, y):
    def look(q):
        K.blend(q, [(V(-0.12, 0, 0.27), (0.14, 0.09, 0.095)), (V(0.06, 0, 0.28), (0.14, 0.085, 0.1)), (V(0.2, 0, 0.37), (0.08, 0.06, 0.09)), (V(0.29, 0, 0.45), (0.085, 0.078, 0.07)), (V(0.39, 0, 0.425), (0.07, 0.034, 0.032))], 0.03)
        for a, k in ((0.13, 0.03), (-0.18, -0.03)):
            for s in (-1, 1):
                q.tube([V(a, s * 0.05, 0.24), V(a + k * s, s * 0.055, 0.13), V(a + k * s * 1.6, s * 0.055, 0.015)], [0.04, 0.024, 0.02], seg=7)
        for s in (-1, 1):
            q.cyl(V(0.265, s * 0.045, 0.545), 0.034, 0.1, axis=(-0.1, s * 0.2, 1), r2=0.003, seg=6)
        q.tube([V(-0.24, 0, 0.27), V(-0.36, 0, 0.24), V(-0.48, 0.02, 0.27), V(-0.56, 0.03, 0.34)], [0.035, 0.07, 0.075, 0.03], seg=9)
    p, d = pitch('fox', 'fox', x, y, (0.3, 0.17), 0.37, look, turn=184, at=(-0.03, 0, 0.375))
    d('white', lambda q: q.blob(V(-0.57, 0.033, 0.355), (0.04, 0.035, 0.05), seg=8, rings=6).blob(V(0.36, 0, 0.408), (0.06, 0.03, 0.022), seg=8, rings=6).blob(V(0.2, 0, 0.32), (0.055, 0.045, 0.07), seg=8, rings=6))
    d('black', lambda q: [q.blob(V(0.455, 0, 0.432), (0.014, 0.014, 0.012), seg=7, rings=5)] + [q.blob(V(0.345, s * 0.05, 0.478), (0.01, 0.01, 0.013), seg=6, rings=4) for s in (-1, 1)] + [q.blob(V(a, s * 0.055, 0.02), (0.026, 0.022, 0.03), seg=7, rings=5) for a in (0.13, 0.19, -0.17, -0.25) for s in ((1,) if a in (0.19, -0.25) else (-1,))])
    d('sausage', lambda q: [q.tube([a, (a + b) / 2, b], [0.01, 0.027, 0.01], seg=7) for a, b in zip([V(0.42, -0.02, 0.4), V(0.44, -0.07, 0.27), V(0.43, -0.12, 0.14), V(0.4, 0.04, 0.27), V(0.41, 0.08, 0.14)], [V(0.44, -0.07, 0.27), V(0.43, -0.12, 0.14), V(0.36, -0.16, 0.035), V(0.41, 0.08, 0.14), V(0.33, 0.13, 0.035)])] and q)


# ===================================================================== on the water =====================================================================
def lakeside(w):
    # a jetty, and a boy who fishes
    j = Fine()
    x0, x1, y0, y1 = -3.95, -2.28, 1.36, 2.02
    z0, z1 = ZG, ZG + 0.145
    j.px.box(V(x0, y0, z0), V(x1, y1, z1), 0)

    def boards(q):
        n = 11
        for k in range(n):
            a = x0 + (x1 - x0) * k / n
            q.box(V(a + 0.006, y0 + 0.012 * math.sin(k * 3), z1 - 0.045), V(a + (x1 - x0) / n - 0.006, y1 + 0.012 * math.sin(k * 5), z1), 0.006)
        for y in (y0 + 0.1, y1 - 0.1):
            q.box(V(x0 + 0.03, y - 0.035, z0), V(x1 - 0.03, y + 0.035, z1 - 0.04), 0)
    j.look(boards)
    p = part('jetty', 'jetty', j)
    q = Shape()
    for x in (-3.8, -3.0):
        for y in (y0 - 0.03, y1 + 0.03):
            q.cyl(V(x, y, 1.3), 0.05, 0.95, seg=10)
    deco(p, 'log', q)
    scr(p, V(-2.95, 1.69, z1), Z, True)
    anchor(turf_at(-2.5, 1.69), V(-2.5, 1.69, TF), Z)
    c = V(-3.72, 1.69, z1 + 0.006)
    t, d = thing('fisherman', 'coat_a', c, (0.2, 0.17), 0.62, lambda q: q.box(V(-0.13, -0.09, 0), V(0.13, 0.11, 0.03), 0.01), p, turn=-90, at=(0, 0, 0.6))
    g = at_(c + Z * 0.02, -90, 1.2)
    up = K.human(B, t, g, 'coat_a', trousers='denim', hair='hair', arms=((-0.09, -0.2, 0.13), (0.07, -0.21, 0.16)), feet='skin')
    cap_on(t, up, 'cap')
    a, b = g @ V(0.0, -0.15, 0.12), g @ V(0.05, -0.85, 0.72)
    q = Shape().tube([a, a.lerp(b, 0.5) + Z * 0.03, b], [0.013, 0.009, 0.004], seg=6)
    deco(t, 'oak_b', q)
    fl = V(b.x + 0.1, b.y - 0.12, WT + 0.02)
    decal(deco(t, 'white', Shape().tube([b, b.lerp(fl, 0.5) - Z * 0.1, fl], [0.003] * 3, seg=3)))
    deco(t, 'cap', Shape().blob(fl, (0.03, 0.03, 0.035), seg=8, rings=6))
    # a red canoe
    L, bw, dp = 1.12, 0.33, 0.3
    c = V(-3.42, -1.75, WT + 0.007)
    f = Fine()
    f.px.box(c + V(-0.3, -0.95, 0), c + V(0.3, 0.95, 0.27), 0)
    sec = lambda a: max(0.02, 1 - abs(a) ** 2.6)  # noqa: E731
    out = lambda a, b, d=0.0: c + V((bw - d) * sec(a) ** 0.8 * math.cos(b), a * (L - d), 0.27 + 0.16 * abs(a) ** 3 + (dp - d) * (0.45 + 0.55 * sec(a)) * math.sin(b))  # noqa: E731
    f.look(lambda q: K.shell(q, lambda a, b: out(a, b), lambda a, b: out(a, b, 0.02), (-1, 1), (-PI, 0), (26, 12)))
    p = part('canoe', 'canoe', f)
    q = Shape()
    for s in (0.0, -PI):
        q.tube([out(-1 + 2 * k / 20, s) for k in range(21)], [0.016] * 21, seg=6)
    for y, w_ in ((-0.55, 0.1), (0.0, 0.17), (0.55, 0.1)):
        h = 0.27 + 0.0
        q.box(c + V(-0.31, y - w_, h - 0.03), c + V(0.31, y + w_, h), 0.008)
    q.tube([c + V(0.2, -0.75, 0.31), c + V(-0.12, 0.6, 0.31)], [0.013] * 2, seg=6)
    q.blob(c + V(-0.16, 0.78, 0.31), (0.065, 0.16, 0.014), seg=10, rings=5)
    deco(p, 'oak', q)
    scr(p, c + Z * 0.27, Z, True)
    anchor(w, c - Z * 0.007, Z)
    # a duck with her young

    def duck(q):
        K.blend(q, [(V(0, 0.0, 0.07), (0.1, 0.16, 0.08)), (V(0, 0.15, 0.11), (0.05, 0.06, 0.03)), (V(0, -0.12, 0.17), (0.04, 0.04, 0.09)), (V(0, -0.15, 0.25), (0.05, 0.055, 0.048))], 0.028)
        for x, y in ((-0.2, 0.3), (0.02, 0.38), (0.2, 0.28)):
            K.blend(q, [(V(x, y, 0.03), (0.045, 0.06, 0.04)), (V(x, y - 0.05, 0.085), (0.03, 0.03, 0.03))], 0.022)
    p, d = thing('duck', 'white', V(-3.2, -0.18, WT + 0.007), (0.17, 0.17), 0.14, duck, w, turn=-35, gap=0.007, at=(0, 0.01, 0.145))
    d('beak', lambda q: [q.blob(V(0, -0.215, 0.24), (0.028, 0.035, 0.01), seg=8, rings=5)] + [q.blob(V(x, y - 0.085, 0.08), (0.013, 0.016, 0.006), seg=6, rings=4) for x, y in ((-0.2, 0.3), (0.02, 0.38), (0.2, 0.28))])
    d('black', lambda q: [q.blob(V(s * 0.043, -0.175, 0.265), (0.008, 0.009, 0.01), seg=6, rings=4) for s in (-1, 1)])


# ===================================================================== build =====================================================================
water = ground()
flr = underside()
interior(flr)
bodywork()
roof()
camp()
bits()
lakeside(water)
B.join()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.62, edge=0.13, grime=0.1, base=0.95, grain={'oak': ((5, 5, 5), 0.18), 'jetty': ((2, 9, 6), 0.25), 'bark': ((5, 5, 0.8), 0.3), 'log': ((3, 8, 8), 0.28), 'soil': ((1.4, 1.4, 6), 0.2), 'rock': ((1.4, 1.4, 6), 0.2), 'grass': ((1.2, 1.2, 1.2), 0.16)})
B.save(ROOT, 'camper')
