"""The canal houses for Unscrew's realism mode. They take the place of the 3D view's canal house (genCanalHouse): three narrow houses on
an Amsterdam canal, on moving day, with a piano hanging from the hoisting beam because it doesn't go up the stairs.

Nothing is static: the quay, the canal and the soil come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/canalhouse.blend and exports games/unscrew/real/canalhouse.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/canalhouse.py   (docs/UNSCREW-BLENDER.md)

What's inside: on the left a cheese shop, with a painter's studio above it (the girl has a pearl earring) and cheese ripening under the
roof, mice included; in the middle the new neighbours' boxes, sofa and clock, and somebody waiting for the piano; on the right a kitchen
where pancakes are baked, a bath in use, and somebody reading in bed. On the canal the removal barge and a swan with her young, in it
bicycles, as always, and a pike; under the houses the wooden piles they stand on, and rats with a taste for cheese.

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * the fronts and what is on them point to the canal, the backs to the garden, the outer walls to the sides;
  * what is indoors points up, so a house empties from the roof down, and a floor waits for what stands on it;
  * the walls between two houses have their screws under the middle roof, and it goes first;
  * what stands on something hides its anchors: barge > water > bed, stoop > quay > soil > bedrock.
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
RND = random.Random(1664)
D2R = math.pi / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'red': ('#a8513c', 0.92), 'red_b': ('#93422f', 0.92), 'red_c': ('#bd6a50', 0.92), 'brown': ('#6e4a3d', 0.92), 'brown_b': ('#5d3d33', 0.92), 'brown_c': ('#83594a', 0.92), 'mortar': ('#c3b5a0', 0.95), 'mortar_b': ('#9a8a7b', 0.95),
    'stucco': ('#ecd9ae', 0.85), 'plaster': ('#d9cdb8', 0.92), 'plaster_b': ('#c9b99f', 0.92), 'ghost': ('#a4603f', 0.95), 'white': ('#f7f4ea', 0.55), 'sand': ('#dccba4', 0.85), 'plinth': ('#7f8388', 0.85), 'plinth_b': ('#676b71', 0.85),
    'glass': ('#bcdde6', 0.05, 0.1, 0, 0.26), 'door': ('#2c5a45', 0.4), 'shutter': ('#a83a32', 0.5), 'door_b': ('#2f4f7d', 0.4), 'brass': ('#d9a94a', 0.3, 0.7), 'iron': ('#3a3e44', 0.5, 0.4), 'steel': ('#a9b0b7', 0.35, 0.6),
    'tile': ('#c4603c', 0.85), 'tile_b': ('#a94c30', 0.85), 'slate': ('#5d6672', 0.75), 'slate_b': ('#4c5460', 0.75), 'timber': ('#7a5236', 0.85), 'floor': ('#c08f5c', 0.75), 'floor_b': ('#a97a4b', 0.75), 'inner': ('#efe6d3', 0.9),
    'rock': ('#8d877d', 0.95), 'rock_b': ('#a59f93', 0.95), 'soil': ('#8a694a', 0.95), 'soil_b': ('#6f523a', 0.95), 'soil_c': ('#a78a63', 0.95), 'mud': ('#6d6350', 0.95), 'pile': ('#94714c', 0.9), 'cobble': ('#a6655a', 0.9), 'cobble_b': ('#8f544b', 0.9), 'joint': ('#75483f', 0.95),
    'water': ('#4f8f88', 0.06, 0, 0, 0.6), 'foam': ('#e8f3ee', 0.4), 'grass': ('#7fae4c', 0.95), 'leaf': ('#6fa040', 0.9), 'leaf_b': ('#8bb94f', 0.9), 'leaf_c': ('#578637', 0.9), 'bark': ('#7a6552', 0.95), 'bloom': ('#e8463f', 0.8), 'bloom_b': ('#f7c53a', 0.8), 'bloom_c': ('#e98ab4', 0.8),
    'boat': ('#2f6b57', 0.5), 'boat_b': ('#e9e2cd', 0.6), 'wood': ('#b58150', 0.75), 'wood_b': ('#8d5f3a', 0.8), 'piano': ('#3a2620', 0.18), 'key': ('#fbf8ee', 0.4), 'rope': ('#d9c191', 0.95), 'cardboard': ('#c99a62', 0.92), 'tape': ('#e8d2a0', 0.7),
    'cheese': ('#f4c544', 0.6), 'cheese_b': ('#d63f35', 0.5), 'cheese_c': ('#e39a34', 0.6), 'paper': ('#fbf7ea', 0.8), 'sofa': ('#3f8f8a', 0.9), 'carpet': ('#b4443c', 0.95), 'enamel': ('#f6f6f2', 0.25), 'copper': ('#c9794a', 0.3, 0.6), 'quilt': ('#5f86b8', 0.9), 'quilt_b': ('#f0d9c0', 0.9), 'lamp': ('#fff0c4', 0.3, 0, 0.9), 'fire': ('#ff9a3c', 0.4, 0, 1.0),
    'skin': ('#e6b08c', 0.7), 'skin_b': ('#9a6748', 0.7), 'hair': ('#6b4429', 0.9), 'hair_b': ('#e0b058', 0.9), 'grey': ('#dedbd4', 0.95), 'black': ('#25262a', 0.5), 'denim': ('#4d6285', 0.9), 'overall': ('#3f6fb0', 0.9), 'shirt': ('#ef8f3a', 0.85), 'shirt_b': ('#d9584f', 0.85), 'smock': ('#e6e0d0', 0.9), 'dress': ('#6a8f5a', 0.85), 'jacket': ('#e5b833', 0.8), 'turban': ('#3f7fc4', 0.85),
    'cat': ('#e08a3c', 0.9), 'mouse': ('#9a938c', 0.9), 'rubber': ('#383b40', 0.85), 'bike': ('#d9573a', 0.45), 'rust': ('#96603c', 0.9), 'swan': ('#fbfaf5', 0.8), 'grey_b': ('#b6b2aa', 0.9), 'beak': ('#ee7f2d', 0.5), 'heron': ('#8fa0b2', 0.85), 'pike': ('#6f8a4c', 0.6), 'duck': ('#f7cf3a', 0.5),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor

# ===================================================================== the plan =====================================================================
# -y is the front: the canal faces the camera, then the quay, then the houses, and behind them their gardens.
GX, GY0, GY1 = 3.1, -3.9, 2.95                    # the slice
QY = -2.1                                         # the quay's edge
G0, G1, GB, GR, RT = 0.25, 0.55, 0.66, 1.42, 1.6  # underside and top of the bedrock, the canal's bed, the top of the soil, the street
WT = 1.15                                         # the water
XS = -0.45                                        # where the ground splits
FY, BY = -0.45, 1.95                              # the fronts and the backs
FT = 0.11                                         # how thick they are
WL = (-2.95, -1.0, 1.15, 2.95)                    # the middles of the four walls between and beside the houses
HX = ((-3.02, -1.003), (-0.997, 1.147), (1.153, 3.02))   # the fronts
IX = ((-2.874, -1.076), (-0.924, 1.074), (1.226, 2.874))  # the rooms
IY = (-0.332, 1.832)
FL = ((1.75, 2.82, 3.82), (1.75, 2.87, 3.9, 4.88), (1.75, 2.75, 3.72))   # the floors
EV = (3.95, 5.0, 3.85)                            # where the roofs start
RZ = (5.1, 6.3, 5.0)                              # their ridges
e_ = 0.004
G = {}


def stand(host, x, y, z, mc=0.0):
    """The hidden screw of host under something that stands on it at height z."""
    return anchor(host, V(x, y, z), Z, mc)


def tint(shapes, host, names, mc=0.0):
    for m, s in zip(names, shapes):
        if s.bm.faces:
            deco(host, m, s, mc)
        else:
            s.bm.free()


# ===================================================================== the ground =====================================================================
def layers(host, o, ex, ln, n, z0, z1, k):
    a, b, st = Shape(), Shape(), Shape()
    K.strata(a, o, ex, ln, n, z0 + 0.18, z0 + 0.32)
    K.strata(b, o, ex, ln, n, z0 + 0.52, z0 + 0.58, 0.025)
    decal(deco(host, 'soil_b', a))
    decal(deco(host, 'soil_c', b))
    for i in range(round(ln * 3)):
        u, z = RND.uniform(0.12, ln - 0.12), RND.uniform(z0 + 0.08, z1 - 0.12)
        r = RND.uniform(0.03, 0.08)
        t = abs(ex.x) > 0.5
        st.blob(o + ex * u + Z * z, (r if t else r * 0.3, r * 0.3 if t else r, r * 0.7), seg=6, rings=4)
    deco(host, 'rock', st)


def piles(host, o, ex, ln, n):
    """The wooden piles under the houses, in the cut face: every Amsterdam house stands on them."""
    q, c = Shape(), Shape()
    k = max(1, round(ln / 0.42))
    for i in range(k):
        p = o + ex * (ln * (i + 0.5) / k)
        q.cyl(p + Z * 0.985, 0.055, 0.83, r2=0.062, seg=10)
        c.box(p - ex * 0.1 - n * 0.02 + Z * 1.36, p + ex * 0.1 + n * 0.05 + Z * 1.415) if abs(ex.x) > 0.5 and n.y > 0 else None
    deco(host, 'pile', q)
    if c.bm.faces:
        deco(host, 'wood_b', c)
    else:
        c.bm.free()


def underground():
    for i in (0, 1):
        sx = (-1, 1)[i]
        x0, x1 = (-GX, XS - e_) if i == 0 else (XS + e_, GX)
        xm = (x0 + x1) / 2
        xo = sx * GX
        # the canal's bed and the rock
        for j, (y0, y1, zt, m) in enumerate(((GY0, QY - e_, GB, 'mud'), (QY + e_, GY1, G1, 'rock'))):
            r = part('canal_bed' if j == 0 else 'bedrock', m, bx(x0, x1, y0, y1, G0, zt, 0.7), bev=0.03)
            G['bed', i, j] = r
            ym = (y0 + y1) / 2
            for a, b, mc in (((xm - 0.7, ym, 0), (xm + 0.75, ym - 0.3, 0.3)) if j == 0 else ((xm - 0.7, ym + 1.2, 0), (xm + 0.6, ym - 1.2, 0), (xm + 0.7, ym + 1.3, 0.4))):
                scr(r, V(a, b, G0), -Z, not mc, mc)
            scr(r, V(xo, ym, (G0 + zt) / 2), X * sx, min_cx=0.2)
            if j == 0:
                q = Shape()
                for _ in range(12):
                    a = RND.uniform(0.03, 0.08)
                    q.blob(V(RND.uniform(x0 + 0.1, x1 - 0.1), RND.uniform(y0 + 0.1, y1 - 0.1), zt), (a, a * 0.8, a * 0.5), seg=6, rings=4)
                deco(r, 'rock_b', q)
            else:
                anchor(r, V(xm, -1.1, zt), Z)
                anchor(r, V(xm, 1.6, zt), Z)
        # the soil: under the quay, and under the houses
        s = part('soil', 'soil', bx(x0, x1, QY + e_, -0.3 - e_, G1 + 0.006, GR, 0.6))
        G['soil', i, 0] = s
        layers(s, V(xo, QY + e_, 0), Y, 1.79, X * sx, G1, GR, 0)
        scr(s, V(xo, -1.2, 1.0), X * sx, True)
        f = Fine()
        if i == 1:
            fr = K.hollow(f, [(x0, -0.3), (x1, -0.3), (x1, GY1), (x0, GY1)], 1, G1 + 0.006, GR, 1.0, 2.05, 0.7, 1.24, 0.5)
        else:
            f.box(V(x0, -0.3, G1 + 0.006), V(x1, GY1, GR), 0, step=0.6)
        s = part('soil', 'soil', f)
        G['soil', i, 1] = s
        layers(s, V(x0, GY1, 0), X, x1 - x0, Y, G1, GR, 1)
        if i == 0:
            layers(s, V(xo, -0.3, 0), Y, GY1 + 0.3, -X, G1, GR, 2)
            piles(s, V(xo, -0.2, 0), Y, 2.1, -X)
            scr(s, V(xo, 2.4, 0.94), -X, True)
            scr(s, V(xo, 0.85, 1.0), -X, min_cx=0.2)
        else:
            for u0, u1 in ((0, 0.86), (2.2, GY1 + 0.3)):
                layers(s, V(xo, -0.3 + u0, 0), Y, u1 - u0, X, G1, GR, 2)
            piles(s, V(xo, -0.25, 0), Y, 0.84, X)
            scr(s, V(xo, 2.42, 0.94), X, True)
            rats(s, fr)
        scr(s, V(xm + 0.5, GY1, 1.0), Y, True)
        scr(s, V(xm - 0.7, GY1, 1.0), Y, min_cx=0.3)


def rats(host, fr):
    """Rats under the kitchen, with a cheese from next door but one."""
    h = -0.25
    P = lambda x, y, z: fr @ V(x, h + y, z)  # noqa: E731
    ch, m, w, k, t = Shape(), Shape(), Shape(), Shape(), Shape()
    ch.prism([P(-0.02, 0.0, 0.14), P(0.24, 0.0, 0.1), P(0.2, 0.0, 0.34)], fr.to_3x3() @ V(0, 0.16, 0), 0.006)
    for a, y, c in ((0.05, 0.1, 0.225), (0.13, 0.05, 0.27), (0.16, 0.12, 0.3)):
        k.blob(P(a, y, c), (0.018,) * 3, seg=7, rings=5)
    for x, z, s in ((-0.2, 0.24, 1), (0.36, 0.26, -1), (-0.36, 0.14, 1)):
        g = 1.0 if x > -0.3 else 0.65
        for c, r in ((V(0, 0.055, 0), (0.09, 0.055, 0.055)), (V(s * 0.09, 0.075, 0.01), (0.045, 0.036, 0.036))):
            o = P(x + c.x * g, c.y * g, z + c.z * g)
            m.blob(o, (r[2] * g, r[0] * g, r[1] * g), seg=10, rings=7)
        for q in (-1, 1):
            m.blob(P(x + s * 0.07 * g, 0.115 * g, z + q * 0.026 * g), (0.018 * g, 0.008 * g, 0.02 * g), seg=7, rings=5)
            w.blob(P(x + s * 0.12 * g, 0.088 * g, z + q * 0.018 * g + 0.008), (0.006, 0.006, 0.006), seg=6, rings=4)
        w.blob(P(x + s * 0.137 * g, 0.075 * g, z + 0.01), (0.009, 0.009, 0.009), seg=6, rings=4)
        t.tube([P(x - s * 0.08 * g, 0.03, z), P(x - s * 0.15 * g, 0.015, z + 0.04), P(x - s * 0.22 * g, 0.015, z + 0.01)], [0.01, 0.007, 0.004], seg=5)
    deco(host, 'cheese', ch)
    deco(host, 'cheese_c', k)
    deco(host, 'mouse', m)
    deco(host, 'black', w)
    deco(host, 'skin', t)
    cd = Shape().cyl(P(-0.02, 0.05, 0.42), 0.02, 0.1, seg=8)
    deco(host, 'white', cd)
    deco(host, 'fire', Shape().blob(P(-0.02, 0.125, 0.42), (0.011, 0.011, 0.024), seg=7, rings=5))


# ===================================================================== the canal =====================================================================
def canal():
    for i in (0, 1):
        x0, x1 = (-GX, XS - e_) if i == 0 else (XS + e_, GX)
        sx = (-1, 1)[i]
        # the quay wall, of brick with a coping of hard stone
        f = Fine().box(V(x0, -2.3, GB + 0.006), V(x1, QY - e_, 1.62), 0, step=0.5)
        q = part('quay_wall', 'mortar_b', f)
        G['quay', i] = q
        xm, hw = (x0 + x1) / 2, (x1 - x0) / 2 - 0.004
        sh = [Shape(), Shape()]
        K.slates(sh, lambda u, v: (V(xm + u, -2.3, v), -Y), lambda v: hw, GB + 0.01, 1.49, 0.25, 0.1, 0.012, 0.012, (0.6, 0.4), RND)
        tint(sh, q, ('brown_c', 'brown'))
        cp = Shape()
        n = round((x1 - x0) / 0.62)
        for k in range(n):
            sb(cp, x0 + (x1 - x0) * k / n + e_, x0 + (x1 - x0) * (k + 1) / n - e_, -2.345, QY - 0.005, 1.5, 1.625, 0.014)
        deco(q, 'sand', cp)
        rg = Shape()
        for x in (xm - 0.55, xm + 0.6):
            K.torus(rg, V(x, -2.33, 1.26), 0.05, 0.011, axis=Y, seg=14, ring=5)
            rg.cyl(V(x, -2.32, 1.31), 0.018, 0.05, axis=Y, seg=8)
        deco(q, 'iron', rg)
        scr(q, V(xm + 0.05 * sx, -2.3, 1.36), -Y, True)
        scr(q, V(xm + 1.0 * sx, -2.3, 1.36), -Y, min_cx=0.2)
        # the water: you look into it from the front; to the screws only its top is there
        f = Fine()
        f.px.box(V(x0, GY0, WT - 0.13), V(x1, -2.316, WT), 0)
        rip = lambda v: v + Z * (0.012 * noise.noise(V(v.x * 2.2, v.y * 3.4, 0.3)) if v.z > WT - 0.01 else 0)  # noqa: E731

        def look(t):
            nx, ny = 26, 14
            g = [[t.bm.verts.new(rip(V(x0 + (x1 - x0) * a / nx, GY0 + 0.01 + (-2.316 - GY0 - 0.01) * b / ny, WT))) for b in range(ny + 1)] for a in range(nx + 1)]  # noqa: B023
            for a in range(nx):
                for b in range(ny):
                    t.bm.faces.new((g[a][b], g[a + 1][b], g[a + 1][b + 1], g[a][b + 1])).smooth = True
            lo = lambda v: t.bm.verts.new(V(v.co.x, v.co.y, GB + 0.008))  # noqa: E731
            fr = [g[a][0] for a in range(nx + 1)]
            sd = [g[nx if sx > 0 else 0][b] for b in range(ny + 1)]  # noqa: B023
            for row in (fr, sd):
                d = [lo(v) for v in row]
                for k in range(len(row) - 1):
                    w = t.bm.faces.new((row[k], d[k], d[k + 1], row[k + 1]))
                    w.normal_update()
                    if (w.normal.y > 0.5) or (w.normal.x * sx < -0.5):  # noqa: B023
                        w.normal_flip()
        f.look(look)
        G['water', i] = part('water', 'water', f)
        rp = Shape()
        for _ in range(9):
            c = V(RND.uniform(x0 + 0.3, x1 - 0.3), RND.uniform(-3.75, -2.5), WT + 0.012)
            w = RND.uniform(0.08, 0.2)
            rp.prism([c + V(-w, 0, 0), c + V(0, -0.008, 0), c + V(w, 0, 0), c + V(0, 0.008, 0)], Z * 0.002)
        decal(deco(G['water', i], 'foam', rp))
    # what lies on the bed: bicycles, a pike, a chest
    for nm, x, y, a, h, m in (('sunken_bicycle', 1.75, -3.45, 25, 1, 'rust'), ('sunken_bicycle', -2.2, -3.4, -160, 0, 'bike')):
        c = V(x, y, GB + 0.006)
        fr = Matrix.Translation(c + Z * 0.12) @ Matrix.Rotation(a * D2R, 4, 'Z') @ Matrix.Rotation(80 * D2R, 4, 'X')
        f = Fine()
        f.px.box(V(-0.5, -0.2, 0), V(0.5, 0.2, 0.2), 0, at_(c, a))

        def look(t):
            for p0, p1 in (((-0.32, 0), (0.05, -0.02)), ((-0.32, 0), (-0.12, 0.24)), ((0.05, -0.02), (-0.14, 0.3)), ((0.05, -0.02), (0.24, 0.23)), ((-0.12, 0.24), (0.23, 0.28)), ((0.34, 0), (0.21, 0.36))):
                bar(t, fr @ V(p0[0], p0[1], 0), fr @ V(p1[0], p1[1], 0), 0.03, side=fr.to_3x3() @ Z)  # noqa: B023
            t.tube([fr @ V(0.21, 0.36, -0.15), fr @ V(0.22, 0.37, 0), fr @ V(0.21, 0.36, 0.15)], [0.014] * 3, seg=6)  # noqa: B023
        f.look(look)
        p = part(nm, m, f)
        ty = Shape()
        for u in (-0.32, 0.34):
            K.torus(ty, fr @ V(u, 0, 0), 0.19, 0.02, axis=fr.to_3x3() @ Z, seg=22, ring=6)
        deco(p, 'rubber', ty)
        scr(p, c + Z * 0.2, Z, True)
        stand(G['bed', h, 0], x, y, GB)
    c = V(0.35, -3.55, GB + 0.1)
    f = Fine()
    f.px.box(c + V(-0.42, -0.1, -0.08), c + V(0.42, 0.1, 0.08), 0)

    def pike(q):
        K.blend(q, [(c + V(x, 0, h), r) for x, h, r in ((-0.3, 0, (0.12, 0.04, 0.05)), (-0.08, 0, (0.2, 0.06, 0.075)), (0.14, 0, (0.16, 0.055, 0.065)), (0.32, -0.005, (0.12, 0.04, 0.03)))], 0.03)
        for pts in ([V(-0.38, 0, 0), V(-0.52, 0, 0.09), V(-0.47, 0, 0), V(-0.52, 0, -0.09)], [V(-0.24, 0, 0.04), V(-0.34, 0, 0.12), V(-0.36, 0, 0.03)], [V(-0.24, 0, -0.04), V(-0.34, 0, -0.1), V(-0.36, 0, -0.03)]):
            q.prism([c + v - Y * 0.006 for v in pts], Y * 0.012)
    f.look(pike)
    p = part('pike', 'pike', f)
    q, k = Shape(), Shape()
    for n_ in range(7):
        q.blob(c + V(-0.24 + 0.075 * n_, -0.052, 0.03 - 0.03 * (n_ % 2)), (0.02, 0.01, 0.014), seg=6, rings=4)
    k.blob(c + V(0.23, -0.05, 0.025), (0.013, 0.008, 0.013), seg=7, rings=5)
    deco(p, 'leaf_b', q)
    deco(p, 'black', k)
    scr(p, c + Z * 0.075, Z, True)
    barge()
    swan()


def barge():
    c = V(-0.55, -3.02, WT + 0.007)
    L, W, H = 1.75, 0.43, 0.3
    dz = 0.17
    f = Fine()
    f.px.box(c + V(-L + 0.1, -W, 0), c + V(L - 0.1, W, dz), 0)
    n = 22

    def sec(t):
        k = 1 - abs(t) ** 3.2
        return W * (0.3 + 0.7 * k), 0.14 * abs(t) ** 3

    def look(q):
        out, inn = [], []
        for i in range(n + 1):
            t = -1 + 2 * i / n
            w, r = sec(t)
            x = c.x + L * t
            b = 0.0
            out.append([V(x, c.y + w, c.z + H + r), V(x * 1.0, c.y + w * 0.84, c.z + b), V(x, c.y - w * 0.84, c.z + b), V(x, c.y - w, c.z + H + r)])
            w2 = max(0.02, w - 0.035)
            inn.append([V(x, c.y + w2, c.z + H + r), V(x, c.y + w2 * 0.86, c.z + dz), V(x, c.y - w2 * 0.86, c.z + dz), V(x, c.y - w2, c.z + H + r)])
        K.slab_into(q.bm, out, inn, False)
        for s in (-1, 1):
            q.box(V(c.x + s * L - 0.035, c.y - sec(s)[0], c.z + 0.1), V(c.x + s * L + 0.035, c.y + sec(s)[0], c.z + H + 0.15), 0.012)
    f.look(look)
    p = part('barge', 'boat', f)
    tr, fd, bt = Shape(), Shape(), Shape()
    for s in (-1, 1):
        rail = [(c.x + L * (-1 + i / 8), c.y + s * sec(-1 + i / 8)[0], c.z + H + sec(-1 + i / 8)[1]) for i in range(17)]
        tr.tube([V(*v) for v in rail], [0.026] * 17, seg=6)
        for x in (-1.3, -0.72, 0.1, 1.38):
            K.torus(fd, V(c.x + x, c.y + s * (sec(x / L)[0] + 0.02), c.z + 0.15), 0.075, 0.028, axis=Y, seg=12, ring=5)
    for k in range(8):
        a = c.x - 1.4 + 0.35 * k
        w = min(sec((a - c.x) / L)[0], sec((a + 0.33 - c.x) / L)[0]) * 0.78
        sb(bt, a, a + 0.33, c.y - w, c.y + w, c.z + dz - 0.01, c.z + dz + 0.005)
    deco(p, 'boat_b', tr)
    deco(p, 'rubber', fd)
    decal(deco(p, 'floor_b', bt))
    K.text(B, p, 'boat_b', 'VERHUIZER', facing(V(c.x + 0.75, c.y - W * 0.93, c.z + 0.2), V(0, -1, -0.18)), 0.085, 0.008)
    for i, x in ((0, -1.55), (1, 0.25)):
        stand(G['water', i], x, c.y, WT)
    zd = c.z + dz + 0.007
    G['barge'] = p
    # the cargo: a wardrobe, an armchair with a lamp, a plant, and who steers
    o = V(-1.35, c.y + 0.02, zd)
    f = solid(o + V(-0.36, -0.2, 0), o + V(0.36, 0.2, 0.86), lambda q: q.box(o + V(-0.33, -0.17, 0.04), o + V(0.33, 0.17, 0.8), 0.01).box(o + V(-0.36, -0.2, 0.78), o + V(0.36, 0.2, 0.86), 0.02).box(o + V(-0.35, -0.19, 0), o + V(0.35, 0.19, 0.06), 0.01))
    w = part('wardrobe', 'wood_b', f)
    q, k = Shape(), Shape()
    for s in (-1, 1):
        sb(q, o.x + min(s * 0.02, s * 0.31), o.x + max(s * 0.02, s * 0.31), o.y - 0.185, o.y - 0.165, o.z + 0.09, o.z + 0.76, 0.008)
        k.blob(o + V(s * 0.05, -0.19, 0.42), (0.016,) * 3, seg=8, rings=5)
    deco(w, 'wood', q)
    deco(w, 'brass', k)
    scr(w, o + V(0, 0, 0.86), Z, True)
    stand(p, o.x, o.y, c.z + dz)
    o = V(-0.45, c.y, zd)
    f = solid(o + V(-0.27, -0.24, 0), o + V(0.27, 0.24, 0.3), lambda q: q.box(o + V(-0.26, -0.22, 0.05), o + V(0.26, 0.22, 0.26), 0.05).box(o + V(-0.26, 0.1, 0.1), o + V(0.26, 0.24, 0.55), 0.05).box(o + V(-0.29, -0.22, 0.1), o + V(-0.17, 0.2, 0.38), 0.05).box(o + V(0.17, -0.22, 0.1), o + V(0.29, 0.2, 0.38), 0.05).box(o + V(-0.16, -0.21, 0.2), o + V(0.16, 0.12, 0.31), 0.04))
    f.px.box(o + V(-0.27, 0.1, 0.29), o + V(0.27, 0.24, 0.55), 0)
    p2 = part('armchair', 'sofa', f)
    q = Shape()
    for x in (-0.2, 0.2):
        for y in (-0.17, 0.17):
            q.cyl(o + V(x, y, 0.03), 0.022, 0.06, seg=7)
    deco(p2, 'wood_b', q)
    scr(p2, o + V(0, -0.06, 0.305), Z, True)
    stand(p, o.x, o.y, c.z + dz, 0)
    o = V(0.2, c.y + 0.02, zd)
    f = solid(o + V(-0.17, -0.17, 0), o + V(0.17, 0.17, 0.4), lambda q: q.lathe([(0.11, 0), (0.15, 0.24), (0.165, 0.24), (0.165, 0.28), (0.12, 0.28)], o, seg=18))
    p2 = part('plant', 'tile', f)
    a, b, st = Shape(), Shape(), Shape()
    for k in range(17):
        t = k * 2.4
        d = V(math.cos(t), math.sin(t), 0)
        h = 0.34 + 0.035 * (k % 7)
        e = o + d * (0.1 + 0.012 * (k % 6)) + Z * (0.28 + h * 0.8)
        st.tube([o + Z * 0.26, o + d * 0.05 + Z * (0.28 + h * 0.5), e], [0.012, 0.009, 0.006], seg=5)
        (a if k % 2 else b).prism([e - d * 0.03, e + d * 0.05 + V(-d.y, d.x, 0) * 0.055, e + d * 0.17 - Z * 0.05, e + d * 0.05 - V(-d.y, d.x, 0) * 0.055], Z * 0.008)
    deco(p2, 'leaf', a)
    deco(p2, 'leaf_c', b)
    deco(p2, 'leaf_b', st)
    scr(p2, o + Z * 0.4, Z, True)
    stand(p, o.x, o.y, c.z + dz, 0.1)

    def cap(p, k):
        deco(p, 'overall', Shape().blob(V(0, 0.0, 0.69) * k, (0.092 * k, 0.095 * k, 0.045 * k), seg=12, rings=7).box(V(-0.06, -0.15, 0.675) * k, V(0.06, -0.06, 0.69) * k, 0.004))
        q = Shape().tube([V(0.2, -0.14, 0.44) * k, V(0.33, 0.1, 0.35) * k], [0.015, 0.02], seg=6)
        deco(p, 'wood', q)
    o = V(0.72, c.y, zd)
    K.folk(B, 'skipper', 'shirt_b', 'denim', o, -75, 0.86, 'grey', 'short', ((-0.17, -0.1, 0.42), (0.2, -0.14, 0.44)), cap)
    stand(p, o.x, o.y, c.z + dz)


def swan():
    c = V(2.25, -3.1, WT + 0.007)
    f = Fine()
    f.px.box(c + V(-0.3, -0.17, 0), c + V(0.22, 0.17, 0.22), 0)

    def look(q):
        K.blend(q, [(c + V(x, 0, h), r) for x, h, r in ((0.0, 0.09, (0.24, 0.15, 0.1)), (-0.16, 0.13, (0.15, 0.11, 0.07)), (-0.29, 0.19, (0.08, 0.05, 0.035)), (0.17, 0.12, (0.08, 0.08, 0.08)))], 0.035)
        q.tube([c + V(0.2, 0, 0.12), c + V(0.31, 0, 0.22), c + V(0.28, 0, 0.36), c + V(0.22, 0, 0.47), c + V(0.27, 0, 0.55), c + V(0.33, 0, 0.53)], [0.06, 0.045, 0.034, 0.031, 0.036, 0.034], seg=10)
        q.blob(c + V(0.32, 0, 0.54), (0.055, 0.04, 0.042), seg=10, rings=7)
        for s in (-1, 1):
            K.blend(q, [(c + V(-0.03, s * 0.12, 0.15), (0.17, 0.035, 0.08)), (c + V(-0.18, s * 0.09, 0.19), (0.11, 0.03, 0.05))], 0.03)
    f.look(look)
    p = part('swan', 'swan', f)
    bk = Shape().cyl(c + V(0.4, 0, 0.525), 0.026, 0.1, axis=(1, 0, -0.25), r2=0.012, seg=9)
    deco(p, 'beak', bk)
    k = Shape().blob(c + V(0.365, 0, 0.553), (0.016, 0.018, 0.016), seg=7, rings=5)
    for s in (-1, 1):
        k.blob(c + V(0.345, s * 0.034, 0.553), (0.01, 0.008, 0.01), seg=6, rings=4)
    deco(p, 'black', k)
    g, b2 = Shape(), Shape()
    for x, y, a in ((-0.42, -0.34, 0.1), (-0.05, -0.42, -0.2), (0.28, -0.36, 0.3)):
        o = c + V(x, y, 0)
        d = V(math.cos(a), math.sin(a), 0)
        K.blend(g, [(o + Z * 0.035, (0.085, 0.055, 0.045)), (o + d * 0.075 + Z * 0.08, (0.035, 0.032, 0.05)), (o + d * 0.085 + Z * 0.115, (0.036, 0.032, 0.032))], 0.022)
        b2.blob(o + d * 0.125 + Z * 0.11, (0.02, 0.012, 0.008), seg=7, rings=4)
    deco(p, 'grey_b', g)
    deco(p, 'black', b2)
    scr(p, c + V(-0.08, 0, 0.225), Z, True)
    stand(G['water', 1], c.x - 0.04, c.y, WT)


# ===================================================================== the quay and the gardens =====================================================================
def street():
    lo = GR + 0.006
    for i in (0, 1):
        sx = (-1, 1)[i]
        x0, x1 = (-GX, XS - e_) if i == 0 else (XS + e_, GX)
        s = part('street', 'joint', bx(x0, x1, QY + e_, -0.505, lo, RT, 0.5))
        G['street', i] = s
        # clinkers, one by one, in rows across the street
        sh = [Shape(), Shape()]
        xm, hw = (x0 + x1) / 2, (x1 - x0) / 2 - 0.004
        K.slates(sh, lambda u, v: (V(xm + u, v, RT), Z), lambda v: hw, QY + 0.01, -0.9, 0.26, 0.12, 0.014, 0.01, (0.6, 0.4), RND)
        tint(sh, s, ('cobble', 'cobble_b'))
        # a pavement of tiles along the houses
        pv = Shape()
        n = round((x1 - x0) / 0.38)
        for k in range(n):
            sb(pv, x0 + (x1 - x0) * k / n + 0.005, x0 + (x1 - x0) * (k + 1) / n - 0.005, -0.89, -0.512, RT - 0.004, RT + 0.012, 0.004)
        deco(s, 'plinth_b', pv)
        scr(s, V(sx * GX, -1.35, 1.5), X * sx, True)
        for x, y in (((-2.1, -1.5), (-1.0, -1.6)) if i == 0 else ((0.6, -1.5), (2.0, -1.5))):
            anchor(G['soil', i, 0], V(x, y, GR), Z)
        # behind the houses: grass, with a path
        t = part('garden', 'soil_b', bx(x0, x1, 2.0, GY1, lo, RT - 0.03, 0.5))
        G['garden', i] = t
        tf = Fine().box(V(x0, 2.0, RT - 0.032), V(x1, GY1, RT), 0, step=0.3)
        deco(t, 'grass', tf)
        rn = random.Random(5 + i)
        g = Shape()
        K.tufts(g, [V(rn.uniform(x0 + 0.05, x1 - 0.05), rn.uniform(2.05, GY1 - 0.05), RT) for _ in range(60)], rn, (0.04, 0.09))
        decal(deco(t, 'leaf_b', g))
        scr(t, V(sx * GX, 2.48, 1.5), X * sx, True)
        scr(t, V((x0 + x1) / 2 - 0.1, GY1, 1.5), Y, min_cx=0.2)
        anchor(G['soil', i, 1], V((x0 + x1) / 2, 2.45, GR), Z)


def around():
    sl, sr, gl, gr = G['street', 0], G['street', 1], G['garden', 0], G['garden', 1]
    z = RT + 0.018
    # the movers, hauling
    for nm, x, y, a, coat, hr, st, hand in (('mover', 0.62, -1.42, 205, 'overall', 'hair', 'short', ((-0.02, -0.2, 0.62), (0.06, -0.2, 0.5))), ('mover', 1.12, -1.72, 215, 'shirt', 'hair_b', 'bun', ((-0.02, -0.22, 0.52), (0.06, -0.22, 0.43)))):
        c = V(x, y, z)
        K.folk(B, nm, coat, 'denim', c, a, 0.88, hr, st, hand)
        stand(sr, x, y, RT + 0.01)
    tourist(V(2.62, -1.5, z), sr)
    # a tree on the quay
    c = V(-2.62, -1.5, z - 0.01)
    f = Fine()
    f.px.box(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 2.2), 0)

    def trunk(q):
        q.tube([c - Z * 0.02, c + V(0.01, 0, 0.3), c + V(-0.03, 0.02, 1.0), c + V(0.03, -0.01, 1.7), c + V(0.0, 0, 2.5), c + V(0.02, 0, 3.2)], [0.17, 0.115, 0.1, 0.09, 0.075, 0.03], seg=12)
        for d, h in ((V(-0.2, -0.45, 0.55), 1.8), (V(0.3, -0.35, 0.7), 1.95), (V(-0.1, 0.25, 0.7), 2.1)):
            q.tube([c + Z * h, c + Z * (h + 0.1) + d * 0.45, c + Z * h + d], [0.06, 0.04, 0.016], seg=7)
    f.look(trunk)
    t = part('elm', 'bark', f)
    scr(t, c + V(0, -0.11, 1.15), -Y, True)
    stand(sl, c.x, c.y, RT)
    lump = lambda v: v * (1 + 0.2 * noise.noise(v * 4))  # noqa: E731
    for (x, y, h), r, n, n2 in (((-0.05, -0.4, 2.45), 0.46, V(-0.2, -1, 0.15), V(-1, -0.1, 0.2)), ((0.3, -0.12, 2.95), 0.46, V(0.55, -0.6, 0.6), None), ((-0.12, 0.1, 3.35), 0.5, V(0, -0.1, 1), V(-0.9, -0.3, 0.3))):
        o = c + V(x, y, h)
        rr = (r, r, r * 0.88)
        f = Fine()
        f.px.blob(o, [q * 0.98 for q in rr], 12, 8)
        balls = [(o, rr)] + [(o + V(RND.uniform(-1, 1), RND.uniform(-1, 0.6), RND.uniform(-0.5, 0.8)).normalized() * r * 0.5, (r * 0.55,) * 3) for _ in range(3)]
        f.look(lambda q: [q.blob(a, [k * 0.88 for k in w], seg=12, rings=8, shape=lump) for a, w in balls])  # noqa: B023
        p = part('leaves', 'leaf', f)
        sh = [Shape(), Shape(), Shape()]
        K.foliage(sh, balls, round(620 * r), 0.085, RND, (0.45, 0.35, 0.2), droop=0.15)
        for m, q in zip(('leaf', 'leaf_b', 'leaf_c'), sh):
            decal(deco(p, m, q))
        for k, m in enumerate((n, n2)):
            if m is not None:
                m = m.normalized()
                q = 1 / math.sqrt((m.x / rr[0]) ** 2 + (m.y / rr[1]) ** 2 + (m.z / rr[2]) ** 2)
                scr(p, o + m * (q + 0.03), m, k == 0, 0 if k == 0 else 0.3)
    # a bicycle against the tree, another at the water's edge
    K.bicycle(B, 'bicycle', V(-1.72, -1.72, z), V(1, 0.12, 0), 'bike')
    stand(sl, -1.72, -1.72, RT + 0.01)
    # a street lamp
    c = V(2.72, -1.98 + 0.14, z - 0.01)
    f = Fine()
    f.px.box(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 1.95), 0)
    f.look(lambda q: q.lathe([(0.12, 0), (0.12, 0.07), (0.08, 0.12), (0.065, 0.42), (0.04, 0.48), (0.033, 1.4), (0.055, 1.43), (0.04, 1.49), (0.09, 1.55), (0.1, 1.58)], c, seg=14))
    p = part('street_lamp', 'boat', f, 0.1)
    q = Shape()
    for k in range(6):
        a = k * math.pi / 3
        q.tube([c + V(0.1 * math.cos(a), 0.1 * math.sin(a), 1.58), c + V(0.145 * math.cos(a), 0.145 * math.sin(a), 1.8)], [0.008] * 2, seg=5)
    q.lathe([(0.165, 1.79), (0.16, 1.815), (0.075, 1.9), (0.035, 1.92)], c, seg=12)
    deco(p, 'boat', q)
    deco(p, 'lamp', Shape().lathe([(0.088, 1.585), (0.134, 1.795)], c, seg=6, smooth=False))
    scr(p, c + Z * 1.94, Z, True, 0.1)
    stand(sr, c.x, c.y, RT, 0.1)
    # an Amsterdammertje: the little post with three crosses
    for x, h, mc in ((-0.75, 0, 0.15), (2.12, 1, 0)):
        c = V(x, -1.2, z - 0.01)
        p = part('bollard', 'shutter', solid(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.5), lambda q: q.lathe([(0.075, 0), (0.07, 0.06), (0.05, 0.1), (0.046, 0.36), (0.062, 0.385), (0.05, 0.42), (0.055, 0.46), (0.03, 0.5)], c, seg=14)), mc)  # noqa: B023
        q = Shape()
        for k in range(3):
            for s in (-1, 1):
                bar(q, c + V(-0.016, -0.05, 0.17 + 0.055 * k - s * 0.016), c + V(0.016, -0.05, 0.17 + 0.055 * k + s * 0.016), 0.008, 0.008)
        deco(p, 'white', q)
        scr(p, c + Z * 0.5, Z, True, mc)
        stand(G['street', h], c.x, c.y, RT, mc)
    # moving boxes on the quay, and the piano's stool
    p = boxes('boxes', V(1.62, -1.6, RT + 0.01), 8)
    stand(sr, 1.62, -1.6, RT, 0)
    # a heron on the coping, looking at the water
    c = V(-0.95, -2.2, 1.632)
    f = Fine()
    f.px.box(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.42), 0)

    def heron(q):
        K.blend(q, [(c + V(0, 0.02, 0.34), (0.075, 0.13, 0.08)), (c + V(0, 0.14, 0.3), (0.05, 0.09, 0.045)), (c + V(0, -0.08, 0.38), (0.05, 0.05, 0.055))], 0.03)
        q.tube([c + V(0, -0.08, 0.38), c + V(0, -0.15, 0.46), c + V(0, -0.1, 0.54), c + V(0, -0.12, 0.62)], [0.04, 0.026, 0.022, 0.026], seg=9)
        q.blob(c + V(0, -0.135, 0.63), (0.03, 0.05, 0.028), seg=9, rings=6)
    f.look(heron)
    p = part('heron', 'heron', f, 0.1)
    q, k = Shape(), Shape()
    for s in (-1, 1):
        q.tube([c + V(s * 0.03, 0.02, 0.3), c + V(s * 0.03, 0.04, 0.16), c + V(s * 0.03, 0.01, 0.0)], [0.012, 0.009, 0.008], seg=6).box(c + V(s * 0.03 - 0.02, -0.05, 0), c + V(s * 0.03 + 0.02, 0.03, 0.008))
        k.blob(c + V(s * 0.027, -0.15, 0.64), (0.007, 0.008, 0.008), seg=6, rings=4)
        k.tube([c + V(s * 0.018, -0.13, 0.655), c + V(s * 0.012, -0.05, 0.65), c + V(s * 0.004, 0.03, 0.61)], [0.01, 0.009, 0.003], seg=5)
    q.cyl(c + V(0, -0.24, 0.622), 0.014, 0.15, axis=-Y, r2=0.003, seg=7)
    deco(p, 'beak', q)
    deco(p, 'black', k)
    scr(p, c + V(0, 0.03, 0.42), Z, True, 0.1)
    stand(G['quay', 0], c.x, -2.2, 1.62, 0.1)
    # tubs of tulips at the doors
    for x, h, mc in ((-2.05, 0, 0.0), (1.42, 1, 0.1)):
        c = V(x, -0.72, z)
        p = part('tulips', 'wood', solid(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.42), lambda q: q.lathe([(0.12, 0), (0.15, 0.2), (0.13, 0.2), (0.13, 0.17)], c, seg=16)), mc)  # noqa: B023
        q = Shape()
        for r, zz in ((0.128, 0.04), (0.147, 0.16)):
            K.torus(q, c + Z * zz, r, 0.008, seg=18, ring=4)
        deco(p, 'iron', q)
        st, lf, bl = Shape(), Shape(), [Shape(), Shape(), Shape()]
        for k in range(13):
            a, r = k * 2.4, 0.034 * math.sqrt(k)
            o = c + V(r * math.cos(a), r * math.sin(a), 0.17)
            t = o + V(r * 0.35 * math.cos(a), r * 0.35 * math.sin(a), 0.16 + 0.03 * (k % 3))
            st.tube([o, t], [0.006, 0.005], seg=5)
            bl[k % 3].blob(t + Z * 0.025, (0.024, 0.024, 0.034), seg=8, rings=6)
            d = V(math.cos(a + 1), math.sin(a + 1), 0)
            lf.prism([o, o + d * 0.03 + Z * 0.08 + V(-d.y, d.x, 0) * 0.015, o + d * 0.06 + Z * 0.15, o + d * 0.03 + Z * 0.08 - V(-d.y, d.x, 0) * 0.015], d * 0.004)
        deco(p, 'leaf', st)
        deco(p, 'leaf', lf)
        for m, q in zip(('bloom', 'bloom_b', 'bloom_c'), bl):
            deco(p, m, q)
        scr(p, c + Z * 0.42, Z, True, mc)
        stand(G['street', h], c.x, c.y, RT + 0.01, mc)
    gardens(gl, gr)


def tourist(c, host):
    def kit_(p, k):
        deco(p, 'shirt', Shape().box(V(-0.11, 0.08, 0.27) * k, V(0.11, 0.2, 0.55) * k, 0.035 * k))
        deco(p, 'black', Shape().box(V(-0.03, -0.25, 0.6) * k, V(0.03, -0.235, 0.72) * k, 0.004))
        deco(p, 'paper', Shape().cyl(V(0, 0, 0.69) * k, 0.13 * k, 0.012 * k, seg=18).cyl(V(0, 0.01, 0.715) * k, 0.08 * k, 0.06 * k, r2=0.07 * k, seg=16))
    K.folk(B, 'tourist', 'bloom_c', 'smock', c, 190, 0.86, 'hair', 'long', ((-0.05, -0.23, 0.63), (0.05, -0.23, 0.63)), kit_)
    stand(host, c.x, c.y, RT + 0.01)


def boxes(name, c, a, mc=0.0, n=3, cat=False):
    """A pile of moving boxes."""
    g = at_(c, a)
    f = Fine()
    f.px.box(V(-0.2, -0.17, 0), V(0.2, 0.17, 0.5 if n > 2 else 0.3), 0, g)
    bs = [(0, 0, 0, 0.21, 0.17, 0.27, 0), (0.01, 0, 0.274, 0.17, 0.15, 0.22, 9)] if n > 2 else [(0, 0, 0, 0.21, 0.17, 0.3, 0)]
    if n > 2:
        bs.append((-0.33, -0.03, 0, 0.12, 0.14, 0.2, -6))
    f.look(lambda q: [q.box(V(-w, -d, 0), V(w, d, h), 0.006, g @ at_(V(x, y, z), r)) for x, y, z, w, d, h, r in bs])
    p = part(name, 'cardboard', f, mc)
    q, k = Shape(), Shape()
    for x, y, z, w, d, h, r in bs:
        t = g @ at_(V(x, y, z), r)
        q.box(V(-w - 0.002, -0.025, h - 0.06), V(w + 0.002, 0.025, h + 0.003), 0, t)
        for s in (-1, 1):
            k.box(V(-0.045, s * d - 0.003, h * 0.66), V(0.045, s * d + 0.003, h * 0.76), 0, t)
    deco(p, 'tape', q)
    decal(deco(p, 'wood_b', k))
    scr(p, g @ V(0, 0, 0.5 if n > 2 else 0.3), Z, True, mc)
    return p


def gardens(gl, gr):
    # the washing, a hedge, sunflowers and a table with coffee
    zg = RT + 0.007
    c = V(-1.75, 2.5, zg)
    f = Fine()
    f.px.box(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.95), 0)

    def pole(q):
        q.cyl(c + Z * 0.47, 0.025, 0.94, seg=9)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            q.tube([c + Z * 0.55, c + V(0.42 * math.cos(a), 0.36 * math.sin(a), 0.85)], [0.012, 0.01], seg=6)
    f.look(pole)
    p = part('washing_line', 'steel', f)
    q = Shape()
    for r in (0.6, 1.0):
        pt = [c + V(0.42 * r * math.cos(math.pi / 4 + k * math.pi / 2), 0.36 * r * math.sin(math.pi / 4 + k * math.pi / 2), 0.55 + 0.3 * r) for k in range(5)]
        q.tube(pt, [0.005] * 5, seg=4)
    deco(p, 'white', q)
    for k, (m, u, w, h) in enumerate((('quilt', -0.2, 0.09, 0.3), ('shirt', 0.02, 0.07, 0.2), ('white', 0.2, 0.06, 0.24))):
        t = Shape().box(c + V(u - w, 0.256, 0.84 - h), c + V(u + w, 0.264, 0.85), 0.002)
        if k == 1:
            t.box(c + V(u - w - 0.05, 0.256, 0.75), c + V(u + w + 0.05, 0.264, 0.84), 0.002)
        deco(p, m, t)
    t = Shape()
    for x in (-0.12, 0.0, 0.12):
        t.box(c + V(-0.303, x - 0.045, 0.68), c + V(-0.295, x + 0.035, 0.85), 0.002)
    deco(p, 'shirt_b', t)
    scr(p, c + Z * 0.95, Z, True)
    stand(gl, c.x, c.y, RT)
    for x, h, mc in ((-2.72, gl, 0.1), (0.15, gr, 0), (2.7, gr, 0.1)):
        c = V(x, 2.5, zg)
        f = solid(c + V(-0.24, -0.24, 0), c + V(0.24, 0.24, 0.5), lambda q: q.blob(c + Z * 0.27, (0.25, 0.25, 0.25), seg=12, rings=8, shape=lambda v: v * (1 + 0.2 * noise.noise(v * 4))))  # noqa: B023
        p = part('bush', 'leaf_c', f, mc)
        sh = [Shape(), Shape()]
        K.foliage(sh, [(c + Z * 0.27, (0.28, 0.28, 0.26))], 150, 0.065, RND, (0.6, 0.4), droop=0.1)
        decal(deco(p, 'leaf', sh[0]))
        decal(deco(p, 'leaf_b', sh[1]))
        fl = Shape()
        for k in range(16):
            n = V(RND.gauss(0, 1), RND.gauss(0, 1), abs(RND.gauss(0.3, 0.8))).normalized()
            fl.blob(c + Z * 0.27 + n * 0.275, (0.034, 0.034, 0.03), seg=6, rings=4)
        deco(p, 'bloom_c' if x < 0 else 'white', fl)
        scr(p, c + Z * 0.53, Z, True, mc)
        stand(h, c.x, c.y, RT, mc)
    c = V(1.45, 2.48, zg)
    f = solid(c + V(-0.24, -0.24, 0), c + V(0.24, 0.24, 0.4), lambda q: q.cyl(c + Z * 0.385, 0.25, 0.03, seg=24).cyl(c + Z * 0.2, 0.02, 0.36, seg=8).cyl(c + Z * 0.012, 0.13, 0.024, seg=16))
    p = part('garden_table', 'white', f)
    q = Shape()
    for a in (0.6, 3.4):
        o = c + V(0.17 * math.cos(a), 0.17 * math.sin(a), 0.4)
        q.lathe([(0.02, 0), (0.032, 0.01), (0.036, 0.055), (0.028, 0.055)], o, seg=12)
    deco(p, 'quilt', q)
    ch = Shape()
    for s in (-1, 1):
        o = c + V(s * 0.45, 0.02, 0)
        ch.cyl(o + Z * 0.23, 0.115, 0.024, seg=16)
        for a in range(4):
            t = a * math.pi / 2 + 0.78
            ch.cyl(o + V(0.08 * math.cos(t), 0.08 * math.sin(t), 0.11), 0.01, 0.23, seg=6)
        K.torus(ch, o + V(s * 0.1, 0, 0.36), 0.09, 0.01, axis=X, seg=16, ring=5)
    deco(p, 'boat', ch)
    scr(p, c + Z * 0.402, Z, True)
    stand(gr, c.x, c.y, RT)


# ===================================================================== the houses =====================================================================
def walls():
    # the ground floors stand on plinths of hard stone; the outer ones reach the edge of the slice
    for h in range(3):
        x0 = -GX if h == 0 else (WL[h] + 0.004)
        x1 = GX if h == 2 else (WL[h + 1] - 0.004)
        p = part('plinth', 'plinth', bx(x0, x1, -0.498, 1.992, GR + 0.006, 1.75, 0.5), bev=0.012)
        G['floor', h, 0] = p
        q = Shape()
        a, b = IX[h]
        n = round((b - a) / 0.16)
        for k in range(n):
            sb(q, a + (b - a) * k / n + 0.003, a + (b - a) * (k + 1) / n - 0.003, IY[0], IY[1], 1.746, 1.7515)
        decal(deco(p, 'floor' if h else 'white', q))
        if h == 0:
            d = Shape()
            for k in range(n):
                for j in range(13):
                    if (k + j) % 2:
                        sb(d, a + (b - a) * k / n, a + (b - a) * (k + 1) / n, IY[0] + 0.1665 * j, IY[0] + 0.1665 * (j + 1), 1.75, 1.753)
            decal(deco(p, 'plinth_b', d))
        c = ((WL[h] + WL[h + 1]) / 2)
        for x, y in ((c + (0 if h != 1 else 0.3), 0.6), (c, 1.3)):
            anchor(G['soil', 0 if x < XS else 1, 1], V(x, y, GR), Z)
        # the floors above, on beams
        for k, z in enumerate(FL[h][1:]):
            f = part('floor', 'floor', bx(a, b, IY[0], IY[1], z - 0.12, z, 0.5))
            G['floor', h, k + 1] = f
            bm, jt = Shape(), Shape()
            for j in range(5):
                y = IY[0] + 0.2 + 0.44 * j
                sb(bm, a, b, y - 0.035, y + 0.035, z - 0.165, z - 0.115, 0.006)
            m = round((b - a) / 0.15)
            for j in range(1, m):
                x = a + (b - a) * j / m
                sb(jt, x - 0.003, x + 0.003, IY[0], IY[1], z - 0.002, z + 0.002)
            deco(f, 'timber', bm)
            decal(deco(f, 'floor_b', jt))
    # the walls between them
    top = (EV[0], EV[1], EV[1], EV[2])
    for k, x in enumerate(WL):
        p = part('wall', 'plaster' if k in (0, 3) else 'inner', bx(x - 0.07, x + 0.07, IY[0] - 0.004, IY[1] + 0.004, 1.756, top[k], 0.5))
        G['wall', k] = p
        anchor(p, V(x, 0.35, top[k]), Z)
        anchor(p, V(x, 1.2, top[k]), Z)
        h = 0 if k == 0 else 2 if k == 3 else 1
    # their outsides: an old advertisement on each, iron anchors, patches of brick
    for k, s, w in ((0, -1, 'KOFFIE'), (3, 1, 'DROP')):
        p = G['wall', k]
        x = WL[k] + s * 0.07
        fr = facing(V(x, 0.75, 3.12), X * s)
        K.text(B, p, 'ghost', w, fr, 0.4 if k == 3 else 0.3, 0.003, 0.004, 1.06)
        q = Shape()
        for v, l_ in ((0.32, 0.86), (-0.32, 0.86)):
            sb(q, -l_, l_, v - 0.018, v + 0.018, -0.002, 0.003, 0, fr)
        decal(deco(p, 'ghost', q))
        sh = [Shape(), Shape()]
        for u, v, r in ((-0.75, -0.95, 0.3), (0.72, 0.55, 0.22), (0.8, -1.1, 0.26)):
            K.slates(sh, lambda a, b: (fr @ V(u + a, v + b, 0), X * s), lambda b: r * math.sqrt(max(0.05, 1 - (b / (r * 0.75)) ** 2)), -r * 0.7, r * 0.7, 0.19, 0.075, 0.012, 0.006, (0.7, 0.3), RND)  # noqa: B023
        tint(sh, p, ('red', 'red_b'))
        an = Shape()
        for y in (-0.05, 0.75, 1.55):
            z = FL[0 if k == 0 else 2][1] - 0.06
            bar(an, V(x + s * 0.012, y, z - 0.13), V(x + s * 0.012, y, z + 0.13), 0.024, 0.02, side=Y)
            an.blob(V(x + s * 0.02, y, z), (0.016, 0.03, 0.03), seg=8, rings=5)
        deco(p, 'iron', an)
        scr(p, V(x, 0.1, 2.32), X * s, True)
        scr(p, V(x, 1.4, 2.32), X * s)
        scr(p, V(x, 0.75, 3.62), X * s, min_cx=0.3)


def sash(q, gl, fr, u, v, w, h, nx=2, ny=3, d=0.0, side=-1):
    """A sash window in an opening from (u - w / 2, v), w wide and h high, in the frame of a front (z out): white wood and glass."""
    a, b = u - w / 2, u + w / 2
    for x0, x1, y0, y1 in ((a, a + 0.035, v, v + h), (b - 0.035, b, v, v + h), (a, b, v, v + 0.035), (a, b, v + h - 0.035, v + h), (a, b, v + h * 0.5 - 0.018, v + h * 0.5 + 0.018)):
        sb(q, x0, x1, y0, y1, -0.075, -0.02, 0, fr)
    for k in range(1, nx):
        x = a + w * k / nx
        sb(q, x - 0.008, x + 0.008, v + 0.03, v + h - 0.03, -0.062, -0.034, 0, fr)
    for k in range(1, ny * 2):
        if k != ny:
            y = v + h * k / (ny * 2)
            sb(q, a + 0.03, b - 0.03, y - 0.007, y + 0.007, -0.062, -0.034, 0, fr)
    sb(gl, a + 0.02, b - 0.02, v + 0.02, v + h - 0.02, -0.052, -0.046, 0, fr)


def panel(name, m, x0, x1, z0, outline, y, d, holes=(), px=None):
    """A piece of a front (d = -1) or a back (d = 1) with its outside at y. outline(z) -> half the width at z, up to z1 = px[1]; holes are
    (u, z, w, h): the middle, the bottom, the width and the height. Returns the part and its frame: x from the middle to the right, y = z."""
    xm = (x0 + x1) / 2
    fr = facing(V(xm, y, 0), Y * d)
    hw = (x1 - x0) / 2
    z1, prof = px
    f = Fine()
    pts = [(prof_z, w) for prof_z, w in prof] if prof else [(z0, hw), (z1, hw)]
    ol = [(w, z) for z, w in pts] + [(-w, z) for z, w in reversed(pts)]
    f.px.prism([fr @ V(u, z, -FT) for u, z in ol], Y * d * FT)

    def look(q):
        # cut along the openings, so that every piece is a box; a gable's sloping sides are wedges
        zs = sorted({z0} | {z for z, _ in pts} | {h[1] for h in holes} | {h[1] + h[3] for h in holes})
        hs = lambda z: outline(z) if outline else hw  # noqa: E731
        for za, zb in zip(zs, zs[1:]):
            if zb - za < 1e-4:
                continue
            wa, wb = hs(za + 1e-5), hs(zb - 1e-5)
            cuts = sorted((h[0] - h[2] / 2, h[0] + h[2] / 2) for h in holes if h[1] < zb - 1e-4 and h[1] + h[3] > za + 1e-4)
            le, ri = (-wa, -wb), None
            for c0, c1 in cuts + [(None, None)]:
                ri = (c0, c0) if c0 is not None else (wa, wb)
                q.prism([fr @ V(le[0], za, -FT), fr @ V(ri[0], za, -FT), fr @ V(ri[1], zb, -FT), fr @ V(le[1], zb, -FT)], Y * d * FT)
                le = (c1, c1)
    f.look(look)
    p = part(name, m, f)
    return p, fr


def bricks(host, fr, half, z0, z1, names, holes=(), trim=0.035, weights=(0.5, 0.28, 0.22), w=0.23, h=0.092, gap=0.013):
    """Courses of bricks on a front, cut to size beside its openings."""
    sh = [Shape() for _ in names]
    ks = [(u - w_ / 2 - trim, u + w_ / 2 + trim, z - trim, z + h_ + trim) for u, z, w_, h_ in holes]
    rows = max(1, round((z1 - z0) / h))
    h = (z1 - z0) / rows
    for r in range(rows):
        a, b = z0 + r * h, z0 + (r + 1) * h
        hw = min(half(a + 1e-4), half(b - 1e-4))
        free, u = [], -hw
        for k in sorted(k for k in ks if b > k[2] + 0.02 and a < k[3] - 0.02):
            free.append((u, k[0]))
            u = max(u, k[1])
        free.append((u, hw))
        for u0, u1 in free:
            cuts = [u0]
            u = -hw + (w / 2 if r % 2 else w)
            while u < u1 - 0.05:
                if u > u0 + 0.05:
                    cuts.append(u)
                u += w
            cuts.append(u1)
            for c, d in zip(cuts, cuts[1:]):
                if d - c > 0.03:
                    q = RND.choices(sh, weights[:len(sh)])[0]
                    lo, hi = V(c + gap / 2, a + gap / 2, 0), V(d - gap / 2, b - gap / 2, 0)
                    t = 0.012 + RND.uniform(-0.003, 0.003)
                    v = [q.bm.verts.new(fr @ p_) for p_ in (V(lo.x, lo.y, 0), V(hi.x, lo.y, 0), V(hi.x, hi.y, 0), V(lo.x, hi.y, 0), V(lo.x, lo.y, t), V(hi.x, lo.y, t), V(hi.x, hi.y, t), V(lo.x, hi.y, t))]
                    for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                        q.bm.faces.new([v[x] for x in f])
    tint(sh, host, names)


def dressing(host, fr, holes, m='white', sill='sand', arch=None, nx=2, ny=3, curtains=None):
    """Windows in the openings of a front: frames, glass, a sill and a lintel."""
    q, gl, s, lt, cu = Shape(), Shape(), Shape(), Shape(), Shape()
    for u, z, w, h in holes:
        sash(q, gl, fr, u, z, w, h, nx if w < 0.7 else nx + 1, ny)
        sb(s, u - w / 2 - 0.05, u + w / 2 + 0.05, z - 0.05, z - 0.002, -0.03, 0.045, 0.006, fr)
        n = max(3, round((w + 0.08) / 0.07))
        for k in range(n):       # a flat arch of upright bricks or a stone over it
            a = u - w / 2 - 0.04 + (w + 0.08) * k / n
            sb(lt, a + 0.004, a + (w + 0.08) / n - 0.004, z + h + 0.004, z + h + 0.095, -0.004, 0.017, 0, fr)
        if curtains:
            for k in (-1, 1):
                for i in range(4):
                    a = u + k * (w / 2 - 0.045 - 0.03 * i)
                    cu.cyl(fr @ V(a, z + h * 0.5, -0.095), 0.017, h - 0.06, seg=7)
    deco(host, m, q)
    decal(deco(host, 'glass', gl))
    deco(host, sill, s)
    if arch:
        deco(host, arch, lt)
    else:
        lt.bm.free()
    if curtains:
        deco(host, curtains, cu)
    else:
        cu.bm.free()


def door(name, host, xm, z, w, h, m, fan=0.2, mc=0.0, text=None):
    """A front door in its case, on the front of host: it hides host's screw."""
    f = Fine().box(V(xm - w / 2, FY - 0.006 - 0.14, z), V(xm + w / 2, FY - 0.006, z + h), 0, step=0.4)
    p = part(name, 'white', f, mc, bev=0.012)
    fr = facing(V(xm, FY - 0.146, z), -Y)
    q, k, gl, br = Shape(), Shape(), Shape(), Shape()
    hd = h - fan - 0.05
    sb(q, -w / 2 + 0.05, w / 2 - 0.05, 0.03, hd, -0.004, 0.012, 0.004, fr)
    for a, b in ((0.08, 0.3), (0.34, hd - 0.05)):
        for s in ((-1, 1) if w > 0.5 else (0,)):
            ww = (w - 0.2) / 4 - 0.015 if s else (w - 0.2) / 2
            c = s * (ww + 0.02)
            sb(k, c - ww, c + ww, a, b, 0.01, 0.02, 0.006, fr)
    sb(gl, -w / 2 + 0.05, w / 2 - 0.05, hd + 0.04, h - 0.05, -0.002, 0.004, 0, fr)
    for a in range(1, 4):
        x = -w / 2 + 0.05 + (w - 0.1) * a / 4
        sb(br, x - 0.006, x + 0.006, hd + 0.04, h - 0.05, 0.002, 0.012, 0, fr)
    sb(br, -w / 2 - 0.035, w / 2 + 0.035, h - 0.01, h + 0.05, -0.15, 0.045, 0.012, fr)
    deco(p, m, q)
    deco(p, m, k)
    decal(deco(p, 'glass', gl))
    deco(p, 'white', br)
    b = Shape().blob(fr @ V(w / 2 - 0.09, hd * 0.52, 0.03), (0.018,) * 3, seg=9, rings=6)
    sb(b, -0.05, 0.05, hd * 0.84, hd * 0.88, 0.018, 0.026, 0.003, fr)
    deco(p, 'brass', b)
    scr(p, fr @ V(0, hd * 0.6, 0.0), -Y, True, mc)
    anchor(host, V(xm, FY, z + h * 0.45), -Y, mc)
    return p


def hatch(name, host, xm, z, w, h, mc=0.0):
    """The shutters of a loading door, closed."""
    f = Fine().box(V(xm - w / 2, FY - 0.006 - 0.135, z), V(xm + w / 2, FY - 0.006, z + h), 0, step=0.4)
    p = part(name, 'shutter', f, mc, bev=0.01)
    fr = facing(V(xm, FY - 0.141, z), -Y)
    q, i, w_ = Shape(), Shape(), Shape()
    for s in (-1, 1):
        n = 3
        for k in range(n):
            a = s * (0.012 + (w / 2 - 0.03) * k / n)
            b = s * (0.004 + (w / 2 - 0.03) * (k + 1) / n)
            sb(q, min(a, b), max(a, b), 0.025, h - 0.025, -0.003, 0.01, 0.003, fr)
        for zz in (0.14, h - 0.16):
            sb(i, min(s * 0.05, s * (w / 2 - 0.01)), max(s * 0.05, s * (w / 2 - 0.01)), zz, zz + 0.035, 0.008, 0.018, 0.003, fr)
    for x0, x1, y0, y1 in ((-w / 2 - 0.03, w / 2 + 0.03, h, h + 0.05), (-w / 2 - 0.03, w / 2 + 0.03, -0.05, 0), (-w / 2 - 0.03, -w / 2, 0, h), (w / 2, w / 2 + 0.03, 0, h)):
        sb(w_, x0, x1, y0, y1, -0.13, 0.02, 0.005, fr)
    deco(p, 'shutter', q)
    deco(p, 'iron', i)
    deco(p, 'white', w_)
    scr(p, fr @ V(0, h / 2, 0), -Y, True, mc)
    anchor(host, V(xm, FY, z + h / 2), -Y, mc)
    return p


def left_house():
    """The cheese shop, in red brick with a stepped gable."""
    x0, x1 = HX[0]
    xm, hw = (x0 + x1) / 2, (x1 - x0) / 2
    H = lambda z: hw - 0.004  # noqa: E731
    z0, z1, z2 = 1.756, FL[0][1], FL[0][2]
    names = ('red', 'red_b', 'red_c')
    win = [(0.3, 2.06, 0.98, 0.5)]
    dr = (-0.62, z0, 0.46, 0.92)
    p, fr = panel('shop_front', 'mortar', x0, x1, z0, None, FY, -1, win, (z1, None))
    bricks(p, fr, H, z0 + 0.005, z1 - 0.215, names, win + [dr])
    dressing(p, fr, win, nx=3, ny=1)
    q = Shape()
    sb(q, -hw + 0.02, hw - 0.02, z1 - 0.2, z1 - 0.012, -0.004, 0.03, 0.008, fr)
    deco(p, 'door', q)
    K.text(B, p, 'cheese', 'KAASWINKEL', facing(V(xm + 0.18, FY - 0.03, z1 - 0.107), -Y), 0.115, 0.01, 0.004)
    # the shop window: cheeses on a shelf
    sh, a, b, c = Shape(), Shape(), Shape(), Shape()
    sb(sh, -0.17, 0.77, 2.05, 2.085, -0.36, -FT - 0.004, 0, fr)
    for k in range(5):
        t = (a, b, c)[k % 3]
        t.cyl(fr @ V(-0.07 + 0.18 * k, 2.085 + 0.075, -0.22), 0.075, 0.1, axis=V(0, -1, 0.35), seg=16, bev=0.018)
    deco(p, 'wood', sh)
    for m, t in (('cheese', a), ('cheese_b', b), ('cheese_c', c)):
        deco(p, m, t)
    door('shop_door', p, xm - 0.62, z0, 0.46, 0.92, 'door')
    # an awning over the window
    n = 9
    y0, y1, za, zb = FY - 0.04, FY - 0.5, z1 - 0.215, z1 - 0.38
    f = Fine()
    f.px.prism([V(xm - 0.2, y0, za), V(xm - 0.2, y1, zb), V(xm - 0.2, y1, zb - 0.025), V(xm - 0.2, y0, za - 0.03)], X * 1.0)
    f.look(lambda q: q.prism([V(xm - 0.2, y0, za), V(xm - 0.2, y1, zb), V(xm - 0.2, y1, zb - 0.012), V(xm - 0.2, y0, za - 0.015)], X * 1.0))
    aw = part('awning', 'paper', f)
    s1, s2 = Shape(), Shape()
    for k in range(n):
        a0, a1 = xm - 0.2 + 1.0 * k / n, xm - 0.2 + 1.0 * (k + 1) / n
        if k % 2 == 0:
            s1.prism([V(a0, y0, za + 0.003), V(a1, y0, za + 0.003), V(a1, y1, zb + 0.003), V(a0, y1, zb + 0.003)], Z * 0.003)
        r = [V(a0 + (a1 - a0) * (0.5 - 0.5 * math.cos(math.pi * t / 6)), y1 - 0.002, zb - 0.045 - 0.035 * math.sin(math.pi * t / 6)) for t in range(7)]
        (s1 if k % 2 == 0 else s2).prism([V(a0, y1 - 0.002, zb)] + r + [V(a1, y1 - 0.002, zb)], Y * 0.006)
    deco(aw, 'cheese', s1)
    deco(aw, 'paper', s2)
    nn = V(0, -0.33, 0.94).normalized()
    scr(aw, V(xm + 0.3, (y0 + y1) / 2 - 0.02, (za + zb) / 2 + 0.005), nn, True)
    # upstairs: the studio
    win = [(-0.5, 3.0, 0.5, 0.64), (0.5, 3.0, 0.5, 0.64)]
    p, fr = panel('front', 'mortar', x0, x1, z1 + 0.006, None, FY, -1, win, (z2, None))
    G['front', 0, 1] = p
    bricks(p, fr, H, z1 + 0.012, z2 - 0.09, names, win)
    dressing(p, fr, win, arch='red_b')
    bd = Shape()
    sb(bd, -hw + 0.004, hw - 0.004, z2 - 0.085, z2 - 0.02, -0.004, 0.032, 0.008, fr)
    deco(p, 'sand', bd)
    scr(p, fr @ V(0, 3.3, 0.012), -Y, True)
    # the gable, in steps
    st = [(hw, 4.4), (0.82, 4.58), (0.65, 4.76), (0.48, 4.94), (0.32, 5.12), (0.17, 5.4)]
    prof = []
    a = z2 + 0.006
    for w, b in st:
        prof += [(a, w), (b, w)]
        a = b

    def half(z):
        return next((w - 0.004 for w, b in st if z <= b + 1e-6), 0.16)
    win = [(0, 4.02, 0.4, 0.56)]
    p, fr = panel('stepped_gable', 'mortar', x0, x1, z2 + 0.006, lambda z: next((w for w, b in st if z <= b + 1e-6), 0.17), FY, -1, win, (5.4, prof))
    bricks(p, fr, half, z2 + 0.012, 5.39, names, win)
    dressing(p, fr, win, arch='red_b')
    cp = Shape()
    for w, b in st:
        for s in (-1, 1):
            nx_ = next((v for v, c in st if c > b), 0) if b < 5.4 else 0
            u0, u1 = sorted((s * (nx_ - 0.02 if nx_ else 0), s * (w + 0.02)))
            sb(cp, u0, u1, b - 0.004, b + 0.04, -FT - 0.012, 0.03, 0.006, fr)
    deco(p, 'sand', cp)
    dk = Shape()       # a stone with the year
    sb(dk, -0.17, 0.17, 4.76, 4.9, -0.002, 0.026, 0.006, fr)
    deco(p, 'sand', dk)
    K.text(B, p, 'ghost', '1664', facing(fr @ V(0, 4.83, 0.027), -Y), 0.085, 0.004)
    an = Shape()
    for s in (-1, 1):
        bar(an, fr @ V(s * 0.3, 4.62, 0.02), fr @ V(s * 0.3, 4.82, 0.02), 0.02, 0.016)
    deco(p, 'iron', an)
    scr(p, fr @ V(-0.58, 4.12, 0.012), -Y, True)
    scr(p, fr @ V(0.58, 4.12, 0.012), -Y)


def middle_house():
    """The tallest, a warehouse once: dark brick, a loading door on every floor, a neck gable and the hoisting beam."""
    x0, x1 = HX[1]
    xm, hw = (x0 + x1) / 2, (x1 - x0) / 2
    H = lambda z: hw - 0.004  # noqa: E731
    names = ('brown', 'brown_b', 'brown_c')
    zs = FL[1]
    # the ground floor: a door up the stoop
    win = [(-0.69, 2.1, 0.44, 0.56), (0.69, 2.1, 0.44, 0.56)]
    dr = (0, 1.756, 0.56, 0.98)
    p, fr = panel('front', 'mortar_b', x0, x1, 1.756, None, FY, -1, win, (zs[1], None))
    bricks(p, fr, H, 1.76, zs[1] - 0.09, names, win + [dr])
    dressing(p, fr, win, arch='sand')
    bd = Shape()
    sb(bd, -hw + 0.004, hw - 0.004, zs[1] - 0.085, zs[1] - 0.015, -0.004, 0.034, 0.008, fr)
    deco(p, 'sand', bd)
    door('front_door', p, xm, 1.756, 0.56, 0.98, 'door_b')
    scr(p, fr @ V(-0.69, 1.935, 0.012), -Y, min_cx=0.15)
    scr(p, fr @ V(0.69, 1.935, 0.012), -Y, min_cx=0.15)
    # the first floor: shutters shut
    z0, z1 = zs[1] + 0.006, zs[2]
    win = [(-0.7, z0 + 0.2, 0.42, 0.6), (0.7, z0 + 0.2, 0.42, 0.6)]
    p, fr = panel('front', 'mortar_b', x0, x1, z0, None, FY, -1, win, (z1, None))
    bricks(p, fr, H, z0 + 0.006, z1 - 0.004, names, win + [(0, z0 + 0.1, 0.6, 0.8)])
    dressing(p, fr, win, arch='sand', curtains='paper')
    hatch('loading_door', p, xm, z0 + 0.12, 0.56, 0.74)
    # the second floor: open, for the piano
    z0, z1 = zs[2] + 0.006, zs[3]
    op = (0, z0 + 0.04, 0.7, 0.8)
    p, fr = panel('front', 'mortar_b', x0, x1, z0, None, FY, -1, [op], (z1, None))
    bricks(p, fr, H, z0 + 0.006, z1 - 0.09, names, [op])
    q, sd, i = Shape(), Shape(), Shape()
    for a0, a1, b0, b1 in ((-0.39, -0.35, op[1], op[1] + 0.8), (0.35, 0.39, op[1], op[1] + 0.8), (-0.39, 0.39, op[1] + 0.8, op[1] + 0.85)):
        sb(q, a0, a1, b0, b1, -0.1, 0.02, 0.004, fr)
    sb(q, -0.42, 0.42, op[1] - 0.05, op[1], -0.1, 0.06, 0.006, fr)
    for s in (-1, 1):
        g = frame(fr @ V(s * 0.37, op[1] + 0.02, 0.02), (fr.to_3x3() @ V(s * 0.35, 0, 1)).normalized(), Z, (fr.to_3x3() @ V(1, 0, -s * 0.35)).normalized())
        for k in range(3):
            sb(sd, 0.005 + 0.105 * k, 0.105 + 0.105 * k, 0, 0.76, -0.012, 0.012, 0.003, g)
        for zz in (0.13, 0.58):
            sb(i, 0.01, 0.3, zz, zz + 0.035, -0.018, 0.018, 0.003, g)
    deco(p, 'white', q)
    deco(p, 'shutter', sd)
    deco(p, 'iron', i)
    bd = Shape()
    sb(bd, -hw + 0.004, hw - 0.004, z1 - 0.085, z1 - 0.015, -0.004, 0.034, 0.008, fr)
    deco(p, 'sand', bd)
    scr(p, fr @ V(-0.8, z0 + 0.45, 0.012), -Y, True)
    scr(p, fr @ V(0.8, z0 + 0.45, 0.012), -Y)
    # the neck gable
    z0 = zs[3] + 0.006
    prof = [(z0, hw), (5.2, hw)]
    for k in range(1, 9):
        t = k / 8
        prof.append((5.2 + 0.62 * t, 0.44 + (hw - 0.44) * (1 - math.sin(t * math.pi / 2)) ** 1.0))
    prof += [(6.42, 0.44)]
    for k in range(1, 7):
        t = k / 6
        prof.append((6.42 + 0.26 * math.sin(t * math.pi / 2), max(0.03, 0.44 * math.cos(t * math.pi / 2))))

    def half(z):
        for (a, u), (b, v) in zip(prof, prof[1:]):
            if a <= z <= b:
                return u + (v - u) * (z - a) / (b - a)
        return prof[-1][1]
    win = [(0, 5.02, 0.0001, 0.0001)]
    p, fr = panel('neck_gable', 'mortar_b', x0, x1, z0, half, FY, -1, (), (prof[-1][0], prof))
    ht = (0, 5.02, 0.54, 0.62)
    bricks(p, fr, lambda z: half(z) - 0.03, z0 + 0.006, 6.4, names, [ht, (0, 5.96, 0.3, 0.22)])
    hatch('attic_hatch', p, xm, 5.04, 0.5, 0.56)
    # white scrolls down the shoulders, a cornice and a shell
    q = Shape()
    for s in (-1, 1):
        pts = [fr @ V(s * (w + 0.0), z, -0.04) for z, w in prof[1:10]] + [fr @ V(s * 0.44, 6.42, -0.04)]
        q.tube(pts, [0.05] * len(pts), seg=8)
        K.torus(q, fr @ V(s * (hw - 0.1), 5.29, 0.0), 0.075, 0.032, axis=Y, seg=16, ring=7)
        q.blob(fr @ V(s * (hw - 0.1), 5.29, 0.0), (0.035, 0.05, 0.035), seg=8, rings=6)
        q.blob(fr @ V(s * 0.38, 5.86, 0.02), (0.06, 0.05, 0.09), seg=10, rings=7)
    sb(q, -0.5, 0.5, 6.4, 6.46, -FT - 0.01, 0.05, 0.01, fr)
    pts = [fr @ V(s * 0.44 * math.cos(t), 6.44 + 0.26 * math.sin(t), -0.04) for s, t in [(1, k * math.pi / 12) for k in range(13)]]
    q.tube(pts, [0.04] * len(pts), seg=7)
    for k in range(5):
        a = math.pi * (0.18 + 0.16 * k)
        q.tube([fr @ V(0, 6.48, 0.02), fr @ V(0.3 * math.cos(a), 6.48 + 0.18 * math.sin(a), 0.02)], [0.02, 0.035], seg=6)
    deco(p, 'sand', q)
    r = Shape()
    K.torus(r, fr @ V(0, 6.07 - 0.0, 0.01), 0.085, 0.02, axis=Y, seg=20, ring=6)
    deco(p, 'sand', r)
    decal(deco(p, 'glass', Shape().cyl(fr @ V(0, 6.07, 0.0), 0.08, 0.02, axis=Y, seg=18)))
    scr(p, fr @ V(-0.62, 5.12, 0.012), -Y, True)
    scr(p, fr @ V(0.62, 5.12, 0.012), -Y)
    # the beam, sticking out of the gable; the rope hangs from its hook
    zb = 6.26
    f = solid(V(xm - 0.05, -1.12, zb - 0.06), V(xm + 0.05, FY - 0.02, zb + 0.06), lambda q: q.box(V(xm - 0.045, -1.1, zb - 0.055), V(xm + 0.045, FY - 0.015, zb + 0.055), 0.008))
    b = part('hoisting_beam', 'timber', f)
    q = Shape()
    q.prism([V(xm - 0.09, -1.14, zb + 0.05), V(xm + 0.09, -1.14, zb + 0.05), V(xm, -1.14, zb + 0.12)], Y * 0.68)
    deco(b, 'slate', q)
    q = Shape()
    K.torus(q, V(xm, -0.98, zb - 0.09), 0.035, 0.01, axis=X, seg=12, ring=5)
    q.cyl(V(xm, -0.98, zb - 0.17), 0.06, 0.035, axis=X, seg=18)
    q.box(V(xm - 0.03, -1.0, zb - 0.24), V(xm + 0.03, -0.96, zb - 0.11), 0.004)
    deco(b, 'iron', q)
    scr(b, V(xm, -0.82, zb + 0.11), Z, True)
    piano(V(xm, -0.98, 4.02), zb - 0.18)


def piano(c, zr):
    w, d, h = 0.36, 0.14, 0.52
    f = Fine()
    f.px.box(c + V(-w, -d - 0.02, 0), c + V(w, d, h), 0)

    def look(q):
        q.box(c + V(-w, -0.02, 0.03), c + V(w, d, h), 0.012)
        q.box(c + V(-w, -d - 0.02, 0.25), c + V(w, 0, 0.3), 0.01)
        q.box(c + V(-w - 0.012, -0.04, h - 0.03), c + V(w + 0.012, d + 0.01, h), 0.008)
        for s in (-1, 1):
            q.box(c + V(s * w - (0.03 if s > 0 else 0), -d - 0.02, 0.24), c + V(s * w + (0.03 if s < 0 else 0), 0, 0.37), 0.01)
            q.tube([c + V(s * (w - 0.03), -d + 0.01, 0.26), c + V(s * (w - 0.03), -d + 0.01, 0.02)], [0.022, 0.016], seg=8)
            q.box(c + V(s * w - (0.05 if s > 0 else 0), -d - 0.02, 0.0), c + V(s * w + (0.05 if s < 0 else 0), d, 0.035), 0.006)
    f.look(look)
    p = part('piano', 'piano', f)
    k, bk, br = Shape(), Shape(), Shape()
    k.box(c + V(-w + 0.035, -d - 0.01, 0.298), c + V(w - 0.035, -0.03, 0.312), 0.002)
    for i in range(26):
        x = -w + 0.05 + 0.0248 * i
        if i % 7 not in (2, 6):
            bk.box(c + V(x + 0.018, -d + 0.035, 0.31), c + V(x + 0.03, -0.035, 0.322))
    for s in (-1, 1):
        br.box(c + V(s * 0.06 - 0.02, -d + 0.02, 0.035), c + V(s * 0.06 + 0.02, -0.02, 0.045), 0.003)
        br.blob(c + V(s * 0.27, -0.045, 0.43), (0.02, 0.02, 0.03), seg=8, rings=6)
    deco(p, 'key', k)
    deco(p, 'black', bk)
    deco(p, 'brass', br)
    # the sling and the rope: up to the pulley, and down to the movers
    r = Shape()
    top = V(c.x, c.y, zr - 0.12)
    ring = c + V(0, 0.0, h + 0.5)
    for s in (-1, 1):
        for y in (-0.05, d + 0.012):
            r.tube([c + V(s * 0.24, y, 0.0), c + V(s * 0.24, y, h + 0.01), ring], [0.012] * 3, seg=5)
        r.tube([c + V(s * 0.24, -0.05, 0.0), c + V(s * 0.24, d, 0.0)], [0.012] * 2, seg=5)
    r.tube([ring, top + Z * 0.1], [0.013] * 2, seg=6)
    a = V(0.62 + 0.02, -1.42 - 0.16, RT + 0.72)
    r.tube([top + V(0.06, -0.02, 0.1), top.lerp(a, 0.5) + V(-0.02, 0, -0.05), V(0.52, -1.24, RT + 0.76), V(0.95, -1.5, RT + 0.62), V(1.18, -1.55, RT + 0.38), V(1.22, -1.4, RT + 0.05), V(1.05, -1.25, RT + 0.035), V(1.2, -1.12, RT + 0.035), V(1.38, -1.25, RT + 0.035), V(1.25, -1.36, RT + 0.05)], [0.013] * 10, seg=6)
    deco(p, 'rope', r)
    scr(p, c + V(0, -0.02, 0.42), -Y, True)


def right_house():
    """Painted, with a bell gable: a kitchen, a bathroom and a bedroom."""
    x0, x1 = HX[2]
    xm, hw = (x0 + x1) / 2, (x1 - x0) / 2
    zs = FL[2]
    win = [(-0.3, 2.08, 0.84, 0.5)]
    p, fr = panel('front', 'stucco', x0, x1, 1.756, None, FY, -1, win, (zs[1], None))
    dressing(p, fr, win, nx=3, ny=1, arch='white')
    q = Shape()
    sb(q, -hw + 0.004, hw - 0.004, zs[1] - 0.09, zs[1] - 0.012, -0.004, 0.04, 0.01, fr)
    for s in (-1, 1):
        for k in range(5):
            w = 0.13 if k % 2 else 0.18
            a, b = sorted((s * (hw - 0.004), s * (hw - w)))
            sb(q, a, b, 1.77 + 0.17 * k, 1.92 + 0.17 * k, -0.004, 0.016, 0.006, fr)
    deco(p, 'white', q)
    door('front_door', p, xm + 0.53, 1.756, 0.46, 0.88, 'shutter')
    scr(p, fr @ V(-0.3, 1.935, 0), -Y, min_cx=0.15)
    # flowers on the sill
    lf, fl = Shape(), [Shape(), Shape()]
    bx_ = Shape()
    sb(bx_, -0.7, 0.1, 2.03, 2.11, 0.045, 0.14, 0.008, fr)
    for k in range(60):
        c = fr @ V(RND.uniform(-0.68, 0.08), 2.12 + RND.uniform(0, 0.05), RND.uniform(0.05, 0.14))
        a = RND.uniform(0, 6.28)
        d = V(math.cos(a), math.sin(a), RND.uniform(-0.3, 0.8)).normalized()
        K.leaf(lf, c, d * 0.045, d.cross(Z).normalized() * 0.022, 0.008, Z)
        if k % 3 == 0:
            fl[k % 2].blob(c + Z * 0.035, (0.022, 0.022, 0.018), seg=7, rings=5)
    deco(p, 'wood', bx_)
    decal(deco(p, 'leaf', lf))
    deco(p, 'bloom', fl[0])
    deco(p, 'bloom_c', fl[1])
    z0, z1 = zs[1] + 0.006, zs[2]
    win = [(-0.48, z0 + 0.17, 0.46, 0.62), (0.48, z0 + 0.17, 0.46, 0.62)]
    p, fr = panel('front', 'stucco', x0, x1, z0, None, FY, -1, win, (z1, None))
    dressing(p, fr, win, arch='white', curtains='quilt')
    q = Shape()
    sb(q, -hw + 0.004, hw - 0.004, z1 - 0.07, z1 - 0.012, -0.004, 0.04, 0.01, fr)
    for u, z, w, h in win:
        for s in (-1, 1):
            a, b = sorted((u + s * (w / 2 + 0.002), u + s * (w / 2 + 0.045)))
            sb(q, a, b, z, z + h, -0.004, 0.02, 0.005, fr)
    deco(p, 'white', q)
    scr(p, fr @ V(0, z0 + 0.46, 0), -Y, True)
    # the bell gable
    z0 = z1 + 0.006
    prof = [(z0, hw), (4.02, hw)]
    for k in range(1, 9):
        t = k / 8
        prof.append((4.02 + 0.66 * t, 0.42 + (hw - 0.42) * (1 - t) ** 1.7))
    prof.append((4.9, 0.42))
    for k in range(1, 7):
        t = k / 6
        prof.append((4.9 + 0.22 * math.sin(t * math.pi / 2), max(0.03, 0.42 * math.cos(t * math.pi / 2))))

    def half(z):
        for (a, u), (b, v) in zip(prof, prof[1:]):
            if a <= z <= b:
                return u + (v - u) * (z - a) / (b - a)
        return prof[-1][1]
    win = [(0, 3.93, 0.4, 0.56)]
    p, fr = panel('bell_gable', 'stucco', x0, x1, z0, half, FY, -1, win, (prof[-1][0], prof))
    dressing(p, fr, win, arch='white', curtains='quilt_b')
    q = Shape()
    for s in (-1, 1):
        pts = [fr @ V(s * w, z, -0.04) for z, w in prof[1:]]
        q.tube(pts, [0.045] * len(pts), seg=8)
        K.torus(q, fr @ V(s * (hw - 0.09), 4.1, 0.0), 0.065, 0.028, axis=Y, seg=14, ring=6)
    sb(q, -0.47, 0.47, 4.87, 4.92, -FT - 0.005, 0.045, 0.01, fr)
    q.blob(fr @ V(0, 5.18, -0.04), (0.07, 0.06, 0.09), seg=10, rings=8)
    for s in (-1, 1):
        q.tube([fr @ V(0, 4.62, 0.01), fr @ V(s * 0.12, 4.7, 0.02), fr @ V(s * 0.22, 4.64, 0.01), fr @ V(s * 0.27, 4.72, 0.01)], [0.025, 0.022, 0.018, 0.01], seg=7)
    deco(p, 'white', q)
    scr(p, fr @ V(-0.56, 3.98, 0), -Y, True)
    scr(p, fr @ V(0.56, 3.98, 0), -Y)


def backs():
    for h, (names, m) in enumerate(((('red', 'red_b'), 'mortar'), (('brown', 'brown_c'), 'mortar_b'), (None, 'plaster'))):
        x0, x1 = HX[h]
        hw = (x1 - x0) / 2
        zs = FL[h]
        zt = zs[2]
        win = [(-0.45, 3.02, 0.46, 0.56), (0.45, 3.02, 0.46, 0.56), (0.45, 2.02, 0.46, 0.5)]
        p, fr = panel('back', m, x0, x1, 1.756, None, BY, 1, win, (zt, None))
        dr = (-0.45, 1.76, 0.46, 0.84)
        if names:
            bricks(p, fr, lambda z: hw - 0.004, 1.76, zt - 0.004, names, win + [dr], w=0.25, h=0.1)  # noqa: B023
        dressing(p, fr, win, arch='red_b' if names else 'white')
        q, k = Shape(), Shape()       # the back door
        sb(q, -0.68, -0.22, 1.76, 2.6, -0.004, 0.02, 0.006, fr)
        sb(k, -0.635, -0.265, 1.78, 2.55, 0.016, 0.03, 0.005, fr)
        deco(p, 'white', q)
        deco(p, 'door', k)
        dp = Shape()
        dp.tube([fr @ V(hw - 0.07, 1.78, 0.04), fr @ V(hw - 0.07, zt - 0.02, 0.04)], [0.028] * 2, seg=8)
        deco(p, 'iron', dp)
        scr(p, fr @ V(0.0, 2.78, 0.012 if names else 0), Y, True)
        scr(p, fr @ V(0.0, 2.2, 0.012 if names else 0), Y, min_cx=0.2)
        # the top, under the roof
        ze, zr = EV[h], RZ[h]
        lo = zt + 0.006
        w0 = hw
        prof = [(lo, w0), (ze + 0.0, w0), (zr - 0.12, 0.04)]
        half = lambda z: w0 if z <= ze else w0 + (0.04 - w0) * (z - ze) / (zr - 0.12 - ze)  # noqa: E731,B023
        wz = lo + 0.12 if h != 1 else zs[2] + 0.2
        win = [(0, wz, 0.42, 0.52)]
        if h == 1:
            win = [(-0.45, wz, 0.46, 0.56), (0.45, wz, 0.46, 0.56), (0, 5.05, 0.4, 0.5)]
        p, fr = panel('back_gable', m, x0, x1, lo, half, BY, 1, win, (zr - 0.12, prof))
        if names:
            bricks(p, fr, lambda z: half(z) - 0.004, lo + 0.006, zr - 0.14, names, win, w=0.25, h=0.1)  # noqa: B023
        dressing(p, fr, win, arch='red_b' if names else 'white')
        if h == 1:
            scr(p, fr @ V(0, wz + 0.3, 0.012), Y, True)
            scr(p, fr @ V(-0.6, 5.08, 0.012), Y, min_cx=0.2)
        else:
            scr(p, fr @ V(-0.52, lo + 0.27, 0.012 if names else 0), Y, True)
            scr(p, fr @ V(0.52, lo + 0.27, 0.012 if names else 0), Y, min_cx=0.2)


def roofs():
    for h in range(3):
        cx = (WL[h] + WL[h + 1]) / 2
        hw = (WL[h + 1] - WL[h]) / 2
        ze, zr = EV[h] + 0.006, RZ[h]
        k = (zr - ze - 0.15) / (hw + 0.17)
        for s in (-1, 1):
            inner = (h == 0 and s > 0) or (h == 2 and s < 0)      # this slope runs up against the middle house
            zo = lambda d: zr - k * d  # noqa: E731,B023
            t = 0.19
            if inner:
                de = hw - 0.076
                pr = [(0.003, zo(0) - t), (0.003, zo(0)), (de, zo(de)), (de, zo(de) - t)]
            else:
                de = hw + 0.17
                pr = [(0.003, zo(0) - t), (0.003, zo(0)), (de, ze + 0.15), (de, ze), (hw - 0.17, ze)]
            f = Fine().prism([V(cx + s * d, IY[0] + 0.002, z) for d, z in pr], Y * (IY[1] - IY[0] - 0.004))
            m = 'tile' if h != 1 else 'slate'
            p = part('roof', m, f)
            G['roof', h, s] = p
            n = V(s * k, 0, 1).normalized()
            L = de * math.hypot(1, k)
            ym = (IY[0] + IY[1]) / 2
            sh = [Shape(), Shape()]
            dn = V(s, 0, -k).normalized()
            top = V(cx + s * 0.003, ym, zr)
            K.slates(sh, lambda u, v: (top + Y * u * s + dn * (L - v), n), lambda v: (IY[1] - IY[0]) / 2 - 0.006, 0.01, L - 0.03, 0.19, 0.165, 0.012, 0.018, (0.7, 0.3), RND, lean=0.018)  # noqa: B023
            tint(sh, p, (m, m + '_b'))
            if s > 0:
                rd = Shape()
                for j in range(9):
                    y = IY[0] + 0.02 + (IY[1] - IY[0] - 0.02) * j / 9
                    rd.cyl(V(cx - 0.002, y + 0.118, zr - 0.012), 0.058, 0.232, axis=Y, r2=0.05, seg=10)
                deco(p, m + '_b', rd)
            if not inner:
                gt = Shape()
                sb(gt, cx + s * de - 0.02, cx + s * de + 0.02, IY[0], IY[1], ze - 0.004, ze + 0.12, 0.006)
                deco(p, 'white', gt)
            q = top + dn * L * 0.5 + n * 0.02
            for y, mc in ((-0.55, 0), (0.5, 0.15)):
                if inner and mc:
                    continue
                scr(p, q + Y * (y if s > 0 or not inner else y), n, not mc, mc)
    # chimneys
    for h, x, y, m, mc in ((1, 0.62, 1.35, 'red', 0), (2, 2.42, 1.35, 'red_b', 0.1)):
        cx = (WL[h] + WL[h + 1]) / 2
        hw = (WL[h + 1] - WL[h]) / 2
        k = (RZ[h] - EV[h] - 0.156) / (hw + 0.17)
        za, zb = RZ[h] - k * (x - 0.17 - cx) + 0.03, RZ[h] - k * (x + 0.17 - cx) - 0.05
        zt = za + 0.42
        f = Fine()
        f.px.box(V(x - 0.17, y - 0.2, za), V(x + 0.17, y + 0.2, zt + 0.06), 0)
        f.look(lambda q: q.box(V(x - 0.165, y - 0.195, zb), V(x + 0.165, y + 0.195, zt), 0))  # noqa: B023
        p = part('chimney', 'mortar', f, mc)
        sh = [Shape(), Shape()]
        for d, w in ((X, 0.195), (-X, 0.195), (Y, 0.165), (-Y, 0.165)):
            fr = facing(V(x, y, 0) + d * (0.165 if abs(d.x) > 0.5 else 0.195), d)
            K.slates(sh, lambda u, v: (fr @ V(u, v, 0), d), lambda v: w, zb + 0.005, zt, 0.19, 0.078, 0.012, 0.01, (0.6, 0.4), RND)  # noqa: B023
        tint(sh, p, (m, 'red_c'))
        deco(p, 'sand', sb(Shape(), x - 0.2, x + 0.2, y - 0.23, y + 0.23, zt - 0.005, zt + 0.06, 0.012))
        q = Shape()
        for s in (-1, 1):
            q.lathe([(0.05, 0), (0.042, 0.16), (0.03, 0.16)], V(x, y + s * 0.155, zt + 0.055), seg=12)
        deco(p, 'tile', q)
        scr(p, V(x, y, zt + 0.062), Z, True, mc)


def stoops():
    for x, w, h in ((HX[0][0] + 0.3885, 0.3, 0), (0.075, 0.36, 1), (2.6165, 0.3, 1)):
        c = V(x, -0.8, RT + 0.018)
        f = Fine()
        f.px.box(c + V(-w, -0.23, 0), c + V(w, 0.2, 0.135), 0)
        f.look(lambda q: q.box(c + V(-w, -0.05, 0), c + V(w, 0.27, 0.135), 0.012).box(c + V(-w - 0.0, -0.23, 0), c + V(w, -0.04, 0.068), 0.012))  # noqa: B023
        p = part('stoop', 'plinth_b', f)
        q = Shape()
        for s in (-1, 1):
            a = c + V(s * (w - 0.025), 0, 0)
            q.tube([a + V(0, -0.19, 0.06), a + V(0, -0.19, 0.36), a + V(0, 0.0, 0.46), a + V(0, 0.24, 0.46)], [0.013] * 4, seg=6)
            q.tube([a + V(0, 0.22, 0.13), a + V(0, 0.22, 0.46)], [0.012] * 2, seg=6)
            q.blob(a + V(0, -0.19, 0.38), (0.026,) * 3, seg=8, rings=6)
        deco(p, 'iron', q)
        scr(p, c + V(0, -0.02, 0.135), Z, True)
        stand(G['street', h], c.x, c.y, RT + 0.012)


# ===================================================================== indoors =====================================================================
def wheel(sh, c, r, h, axis=Z):
    sh.cyl(c, r, h, axis=axis, seg=12, bev=min(r, h) * 0.2)


def shop():
    fl, z = G['floor', 0, 0], 1.757
    # the counter with the scales, and the cheesemonger
    c = V(-1.72, 0.3, z)
    f = solid(c + V(-0.45, -0.18, 0), c + V(0.45, 0.18, 0.4), lambda q: q.box(c + V(-0.43, -0.16, 0), c + V(0.43, 0.16, 0.37), 0.01).box(c + V(-0.46, -0.19, 0.365), c + V(0.46, 0.19, 0.4), 0.01))
    p = part('counter', 'wood', f)
    q, a, b, w = Shape(), Shape(), Shape(), Shape()
    for k in range(4):
        sb(w, c.x - 0.4 + 0.205 * k, c.x - 0.215 + 0.205 * k, c.y - 0.172, c.y - 0.158, z + 0.04, z + 0.33, 0.006)
    wheel(a, c + V(0.3, 0.02, 0.45), 0.11, 0.1)
    b.prism([c + V(0.17, -0.1, 0.4), c + V(0.3, -0.13, 0.4), c + V(0.2, 0.0, 0.4)], Z * 0.08, 0.004)
    q.cyl(c + V(-0.3, 0, 0.42), 0.06, 0.03, seg=14).cyl(c + V(-0.3, 0, 0.51), 0.01, 0.16, seg=6).box(c + V(-0.42, -0.008, 0.575), c + V(-0.18, 0.008, 0.592))
    for s in (-1, 1):
        q.lathe([(0.02, 0), (0.06, 0.02), (0.055, 0.02)], c + V(-0.3 + s * 0.11, 0, 0.5), seg=14)
    deco(p, 'white', w)
    deco(p, 'cheese', a)
    deco(p, 'cheese_c', b)
    deco(p, 'brass', q)
    scr(p, c + V(0, 0, 0.4), Z, True)
    stand(fl, c.x, c.y, 1.75)

    def apron(p, k):
        deco(p, 'white', Shape().lathe([(0.135 * k, 0.12 * k), (0.128 * k, 0.3 * k), (0.115 * k, 0.4 * k)], V(0, -0.012, 0), seg=16).cyl(V(0, 0, 0.7) * k, 0.082 * k, 0.05 * k, seg=16))
    c = V(-1.75, 0.92, z)
    K.folk(B, 'cheesemonger', 'quilt', 'denim', c, 5, 0.7, 'hair', 'short', ((-0.19, -0.08, 0.34), (0.16, -0.18, 0.44)), apron)
    stand(fl, c.x, c.y, 1.75)
    # shelves of cheese along the back
    c = V(-1.97, 1.62, z)
    f = Fine()
    f.px.box(c + V(-0.72, -0.18, 0), c + V(0.72, 0.18, 0.74), 0)

    def rack(q):
        for h in (0.02, 0.26, 0.5, 0.72):
            q.box(c + V(-0.72, -0.17, h - 0.015), c + V(0.72, 0.18, h + 0.015), 0.004)
        for x in (-0.71, 0.0, 0.71):
            q.box(c + V(x - 0.018, -0.16, 0), c + V(x + 0.018, 0.18, 0.72), 0.004)
    f.look(rack)
    p = part('cheese_shelves', 'wood_b', f)
    sh = [Shape(), Shape(), Shape()]
    for r, h in enumerate((0.04, 0.28, 0.52)):
        for k in range(6):
            x = -0.58 + 0.232 * k
            t = sh[(k + r) % 3]
            if r == 1:
                t.cyl(c + V(x, -0.02, h + 0.09), 0.088, 0.09, axis=Y, seg=11, bev=0.018)
            else:
                wheel(t, c + V(x, 0.0, h + 0.045), 0.1, 0.08)
                if (k + r) % 2:
                    wheel(sh[(k + r + 1) % 3], c + V(x, 0.0, h + 0.128), 0.092, 0.07)
    for m, t in zip(('cheese', 'cheese_b', 'cheese_c'), sh):
        deco(p, m, t)
    scr(p, c + V(-0.35, 0, 0.735), Z, True)
    scr(p, c + V(0.35, 0, 0.735), Z, min_cx=0.3)
    stand(fl, c.x, c.y, 1.75)
    # a stack of big wheels by the door
    c = V(-2.6, 0.55, z)
    f = solid(c + V(-0.19, -0.19, 0), c + V(0.19, 0.19, 0.5), lambda q: [wheel(q, c + V(0.012 * (k % 2), 0.01 * (k % 3), 0.0625 + 0.125 * k), 0.2, 0.122) for k in range(4)])
    p = part('cheese_stack', 'cheese', f, 0.1)
    scr(p, c + Z * 0.5, Z, True, 0.1)
    deco(p, 'cheese_b', Shape().cyl(c + V(0.01, 0, 0.503), 0.11, 0.008, seg=16))
    stand(fl, c.x, c.y, 1.75, 0.1)


def studio():
    fl, z0 = G['floor', 0, 1], FL[0][1]
    z = z0 + 0.007
    # the easel with the painting
    c = V(-1.55, 0.62, z)
    f = Fine()
    f.px.box(c + V(-0.2, -0.17, 0), c + V(0.2, 0.17, 0.68), 0)
    n = V(-0.25, -1, 0.16).normalized()
    ex = Z.cross(-n).normalized() * -1
    ex = V(1, -0.25, 0).normalized()
    ey = n.cross(ex)
    g = frame(c + V(0, -0.02, 0.24), ex, ey, n)

    def easel(q):
        for s in (-1, 1):
            q.tube([g @ V(s * 0.17, -0.26, 0.0), g @ V(s * 0.05, 0.45, -0.02)], [0.014, 0.012], seg=6)
        q.tube([g @ V(0, 0.4, -0.03), c + V(0.05, 0.2, 0)], [0.013, 0.013], seg=6)
        q.box(V(-0.19, -0.02, -0.01), V(0.19, 0.005, 0.04), 0.003, g)
    f.look(easel)
    p = part('easel', 'wood', f)
    q = [Shape() for _ in range(6)]
    q[0].box(V(-0.15, 0.006, 0.0), V(0.15, 0.4, 0.022), 0.003, g)
    q[1].box(V(-0.137, 0.018, 0.02), V(0.137, 0.388, 0.025), 0, g)

    def dot(sh, x, y, a, b, lift=0.027):
        t = Shape().blob(V(0, 0, 0), (a, b, 0.004), seg=14, rings=6)
        place(t, g @ Matrix.Translation((x, y, lift)))
        me = bpy.data.meshes.new('t')
        t.bm.to_mesh(me)
        t.bm.free()
        sh.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    dot(q[2], 0.0, 0.09, 0.1, 0.07)          # the coat
    dot(q[3], 0.0, 0.215, 0.052, 0.068, 0.029)       # the face
    dot(q[4], 0.012, 0.275, 0.064, 0.042, 0.031)     # the turban
    dot(q[2], 0.066, 0.23, 0.018, 0.07, 0.03)
    dot(q[5], 0.036, 0.17, 0.011, 0.013, 0.034)      # the pearl
    dot(q[1], -0.026, 0.225, 0.006, 0.006, 0.0325)
    dot(q[1], 0.01, 0.225, 0.006, 0.006, 0.0325)
    for m, t in zip(('wood_b', 'black', 'jacket', 'skin', 'turban', 'key'), q):
        deco(p, m, t)
    scr(p, c + V(0, 0, 0.69), Z, True)
    stand(fl, c.x, c.y, z0)

    def palette_(p, k):
        deco(p, 'wood', Shape().cyl(V(-0.2, -0.17, 0.42) * k, 0.075 * k, 0.012 * k, axis=(0.2, -0.3, 1), seg=16))
        for m, x, y in (('bloom', -0.23, -0.19), ('bloom_b', -0.19, -0.21), ('turban', -0.17, -0.17)):
            deco(p, m, Shape().blob(V(x, y, 0.425) * k, (0.014 * k,) * 3, seg=7, rings=5))
        deco(p, 'wood_b', Shape().tube([V(0.17, -0.19, 0.5) * k, V(0.2, -0.31, 0.56) * k], [0.007, 0.004], seg=5))
        deco(p, 'black', Shape().blob(V(0.03, 0.02, 0.715) * k, (0.12 * k, 0.11 * k, 0.03 * k), seg=14, rings=7))
    c = V(-1.95, 0.12, z)
    K.folk(B, 'painter', 'smock', 'denim', c, 145, 0.68, 'grey', 'long', ((-0.2, -0.15, 0.42), (0.17, -0.17, 0.5)), palette_)
    stand(fl, c.x, c.y, z0)
    # the girl who sits for it
    c = V(-2.4, 1.05, z)
    f = Fine()
    f.px.box(c + V(-0.18, -0.18, 0), c + V(0.18, 0.18, 0.68), 0)
    f.look(lambda q: q.cyl(c + Z * 0.2, 0.13, 0.03, seg=18))
    p = part('model', 'wood', f)
    q = Shape()
    for k in range(4):
        a = k * math.pi / 2 + 0.6
        q.tube([c + V(0.09 * math.cos(a), 0.09 * math.sin(a), 0.2), c + V(0.13 * math.cos(a), 0.13 * math.sin(a), 0)], [0.013, 0.011], seg=6)
    deco(p, 'wood_b', q)
    up = K.human(B, p, at_(c + Z * 0.215, 40, 0.94), 'jacket', trousers='denim', hair='turban', arms=((-0.08, -0.15, 0.08), (0.06, -0.16, 0.08)))
    t = Shape()
    t.blob(V(0, 0.01, 0.45), (0.088, 0.09, 0.06), seg=14, rings=8).tube([V(0, 0.07, 0.45), V(0.01, 0.12, 0.38), V(0.01, 0.12, 0.2)], [0.04, 0.035, 0.012], seg=8)
    deco(p, 'turban', place(t, up))
    deco(p, 'key', place(Shape().blob(V(0.082, -0.01, 0.345), (0.014, 0.014, 0.017), seg=8, rings=6), up))
    scr(p, c + Z * 0.69, Z, True)
    stand(fl, c.x, c.y, z0)
    # a chest of drawers with jars and brushes
    c = V(-1.5, 1.6, z)
    f = solid(c + V(-0.32, -0.17, 0), c + V(0.32, 0.17, 0.4), lambda q: q.box(c + V(-0.31, -0.16, 0), c + V(0.31, 0.17, 0.38), 0.008).box(c + V(-0.33, -0.18, 0.37), c + V(0.33, 0.18, 0.4), 0.008))
    p = part('paint_chest', 'wood_b', f, 0.1)
    dr, kn, j = Shape(), Shape(), [Shape(), Shape(), Shape()]
    for k in range(3):
        sb(dr, c.x - 0.28, c.x + 0.28, c.y - 0.172, c.y - 0.155, z + 0.03 + 0.115 * k, z + 0.125 + 0.115 * k, 0.005)
        for s in (-1, 1):
            kn.blob(V(c.x + s * 0.14, c.y - 0.178, z + 0.078 + 0.115 * k), (0.012,) * 3, seg=7, rings=5)
    for k, x in enumerate((-0.26, 0.26, 0.27)):
        o = c + V(x, 0.1 - 0.12 * (k == 2), 0.4)
        j[k].lathe([(0.025, 0), (0.035, 0.03), (0.03, 0.08), (0.024, 0.08)], o, seg=10)
        for a in range(3):
            kn.tube([o + Z * 0.05, o + V(0.02 * math.cos(a * 2), 0.02 * math.sin(a * 2), 0.17)], [0.004] * 2, seg=4)
    deco(p, 'wood', dr)
    deco(p, 'brass', kn)
    for m, t in zip(('turban', 'bloom_b', 'bloom'), j):
        deco(p, m, t)
    scr(p, c + Z * 0.4, Z, True, 0.1)
    stand(fl, c.x, c.y, z0, 0.1)


def cheese_attic():
    fl, z0 = G['floor', 0, 2], FL[0][2]
    z = z0 + 0.007
    c = V(-1.98, 0.25, z)
    f = Fine()
    f.px.box(c + V(-0.36, -0.24, 0), c + V(0.36, 0.24, 0.42), 0)

    def pile(q):
        q.box(c + V(-0.4, -0.25, 0), c + V(0.4, 0.25, 0.03), 0.004)
        for r in range(3):
            for k in range(3 - r):
                for y in (-0.12, 0.12):
                    wheel(q, c + V(-0.25 + 0.25 * k + 0.125 * r, y, 0.095 + 0.13 * r), 0.12, 0.125)
    f.look(pile)
    p = part('ripening_cheese', 'cheese_c', f)
    m, k, t = Shape(), Shape(), Shape()
    for x, y, h, s in ((0.27, -0.12, 0.16, -1), (-0.27, 0.1, 0.16, 1)):
        o = c + V(x, y, h)
        m.blob(o + Z * 0.03, (0.05, 0.03, 0.032), seg=9, rings=6).blob(o + V(s * 0.05, 0, 0.045), (0.026, 0.02, 0.021), seg=8, rings=6)
        for q in (-1, 1):
            m.blob(o + V(s * 0.04, q * 0.018, 0.068), (0.008, 0.012, 0.014), seg=7, rings=5)
            k.blob(o + V(s * 0.065, q * 0.012, 0.052), (0.004,) * 3, seg=5, rings=4)
        k.blob(o + V(s * 0.077, 0, 0.043), (0.005,) * 3, seg=5, rings=4)
        t.tube([o + V(-s * 0.045, 0, 0.02), o + V(-s * 0.09, 0.02, 0.01), o + V(-s * 0.12, -0.01, 0.02)], [0.006, 0.004, 0.002], seg=5)
    deco(p, 'mouse', m)
    deco(p, 'black', k)
    deco(p, 'skin', t)
    scr(p, c + Z * 0.42, Z, True)
    stand(fl, c.x, c.y, z0)
    c = V(-1.95, 1.2, z)
    f = solid(c + V(-0.32, -0.2, 0), c + V(0.32, 0.2, 0.36), lambda q: [q.lathe([(0.1, 0), (0.13, 0.1), (0.13, 0.2), (0.1, 0.3), (0.085, 0.3)], c + V(s * 0.17, 0, 0), seg=16) for s in (-1, 1)])
    p = part('spice_barrels', 'wood_b', f)
    q, a, b = Shape(), Shape(), Shape()
    for s in (-1, 1):
        for r, h in ((0.118, 0.05), (0.118, 0.24)):
            K.torus(q, c + V(s * 0.17, 0, h), r, 0.009, seg=18, ring=4)
    a.blob(c + V(-0.17, 0, 0.29), (0.09, 0.09, 0.045), seg=12, rings=6)
    b.blob(c + V(0.17, 0, 0.29), (0.09, 0.09, 0.045), seg=12, rings=6)
    sb(q, c.x - 0.12, c.x + 0.12, c.y - 0.05, c.y + 0.05, z + 0.33, z + 0.355, 0.003)
    deco(p, 'iron', q)
    deco(p, 'cheese', a)
    deco(p, 'shutter', b)
    scr(p, c + Z * 0.36, Z, True)
    stand(fl, c.x, c.y, z0)


def moving_in():
    z0 = 1.75
    fl, z = G['floor', 1, 0], z0 + 0.007
    # grandfather's clock
    c = V(-0.66, 1.6, z)
    f = solid(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.82), lambda q: q.box(c + V(-0.15, -0.11, 0), c + V(0.15, 0.13, 0.16), 0.01).box(c + V(-0.11, -0.08, 0.14), c + V(0.11, 0.11, 0.56), 0.008).box(c + V(-0.15, -0.12, 0.54), c + V(0.15, 0.13, 0.79), 0.012).box(c + V(-0.17, -0.14, 0.77), c + V(0.17, 0.15, 0.82), 0.01))
    p = part('clock', 'piano', f)
    d, h, b = Shape(), Shape(), Shape()
    d.cyl(c + V(0, -0.122, 0.665), 0.095, 0.012, axis=Y, seg=24)
    K.torus(b, c + V(0, -0.127, 0.665), 0.098, 0.01, axis=Y, seg=24, ring=5)
    b.cyl(c + V(0, -0.085, 0.27), 0.04, 0.012, axis=Y, seg=16).box(c + V(-0.005, -0.09, 0.28), c + V(0.005, -0.08, 0.5))
    bar(h, c + V(0, -0.131, 0.665), c + V(0.0, -0.131, 0.735), 0.009, 0.006)
    bar(h, c + V(0, -0.131, 0.665), c + V(0.045, -0.131, 0.69), 0.011, 0.006)
    deco(p, 'key', d)
    deco(p, 'brass', b)
    deco(p, 'black', h)
    scr(p, c + Z * 0.82, Z, True)
    stand(fl, c.x, c.y, z0)
    for x, y, a, mc in ((0.7, 0.2, -8, 0), (-0.55, 0.45, 12, 0.1)):
        boxes('boxes', V(x, y, z), a, mc)
        stand(fl, x, y, z0, mc)

    def lamp(p, k):
        q = Shape().lathe([(0.07 * k, 0.4 * k), (0.03 * k, 0.42 * k), (0.012 * k, 0.45 * k), (0.012 * k, 0.6 * k)], V(0, -0.2 * k, 0), seg=12)
        deco(p, 'brass', q)
        deco(p, 'quilt_b', Shape().lathe([(0.1 * k, 0.56 * k), (0.06 * k, 0.68 * k)], V(0, -0.2 * k, 0), seg=16))
    c = V(0.12, 0.85, z)
    K.folk(B, 'new_neighbour', 'shirt_b', 'denim', c, -20, 0.72, 'hair', 'tails', ((-0.07, -0.18, 0.46), (0.07, -0.18, 0.46)), lamp)
    stand(fl, c.x, c.y, z0)
    # upstairs: the sofa, the carpet, and a cat that has moved in already
    z0 = FL[1][1]
    fl, z = G['floor', 1, 1], z0 + 0.007
    c = V(0.2, 1.45, z)
    f = Fine()
    f.px.box(c + V(-0.6, -0.26, 0), c + V(0.6, 0.26, 0.24), 0).box(c + V(-0.6, 0.1, 0.23), c + V(0.6, 0.26, 0.5), 0)

    def sofa(q):
        q.box(c + V(-0.6, -0.26, 0.05), c + V(0.6, 0.26, 0.17), 0.04).box(c + V(-0.6, 0.1, 0.08), c + V(0.6, 0.27, 0.5), 0.06)
        for s in (-1, 1):
            q.box(c + V(s * 0.6 - (0.13 if s > 0 else 0), -0.27, 0.06), c + V(s * 0.6 + (0.13 if s < 0 else 0), 0.24, 0.35), 0.05)
            q.box(c + V(min(s * 0.005, s * 0.47), -0.25, 0.15), c + V(max(s * 0.005, s * 0.47), 0.12, 0.25), 0.035)
    f.look(sofa)
    p = part('sofa', 'sofa', f)
    q = Shape()
    for x in (-0.53, 0.53):
        for y in (-0.2, 0.2):
            q.cyl(c + V(x, y, 0.03), 0.022, 0.06, seg=7)
    deco(p, 'wood_b', q)
    K.pillow(q := Shape(), c + V(0.36, 0.03, 0.36), (0.24, 0.24, 0.09), frame(V(0, 0, 0), X, V(0, 0.3, 1).normalized(), V(0, -1, 0.3).normalized()), n=8)
    deco(p, 'jacket', q)
    scr(p, c + V(-0.1, -0.06, 0.25), Z, True)
    stand(fl, c.x - 0.1, c.y, z0)
    c = V(-0.55, 0.75, z)
    f = Fine()
    f.px.box(c + V(-0.165, -0.55, 0), c + V(0.165, 0.55, 0.28), 0)
    f.look(lambda q: q.cyl(c + Z * 0.145, 0.145, 1.1, axis=Y, seg=24))
    p = part('carpet', 'carpet', f)
    q, w = Shape(), Shape()
    for y in (-0.35, 0.35):
        K.torus(q, c + V(0, y, 0.145), 0.147, 0.009, axis=Y, seg=22, ring=4)
    for s in (-1, 1):
        for r in (0.03, 0.065, 0.1):
            K.torus(w, c + V(0, s * 0.551, 0.145), r, 0.007, axis=Y, seg=16, ring=4)
    deco(p, 'rope', q)
    deco(p, 'quilt_b', w)
    scr(p, c + Z * 0.29, Z, True)
    stand(fl, c.x, c.y, z0)
    c = V(0.6, 0.3, z)
    f = Fine()
    f.px.box(c + V(-0.23, -0.2, 0), c + V(0.23, 0.2, 0.44), 0)

    def crate(q):
        for a, b in ((V(-0.22, -0.19, 0), V(0.22, 0.19, 0.02)), (V(-0.22, -0.19, 0), V(0.22, -0.175, 0.24)), (V(-0.22, 0.175, 0), V(0.22, 0.19, 0.24)), (V(-0.22, -0.19, 0), V(-0.205, 0.19, 0.24)), (V(0.205, -0.19, 0), V(0.22, 0.19, 0.24))):
            q.box(c + a, c + b)
        q.prism([c + V(-0.22, -0.19, 0.24), c + V(0.22, -0.19, 0.24), c + V(0.22, -0.29, 0.17), c + V(-0.22, -0.29, 0.17)], Z * 0.01)
        q.prism([c + V(-0.22, 0.19, 0.24), c + V(0.22, 0.19, 0.24), c + V(0.22, 0.28, 0.2), c + V(-0.22, 0.28, 0.2)], Z * 0.01)
    f.look(crate)
    p = part('cat_in_a_box', 'cardboard', f)
    g, w, k = Shape(), Shape(), Shape()
    K.blend(g, [(c + V(0, 0.04, 0.12), (0.13, 0.12, 0.12)), (c + V(0, -0.02, 0.24), (0.08, 0.08, 0.1)), (c + V(0, -0.05, 0.34), (0.078, 0.07, 0.066))], 0.03)
    for s in (-1, 1):
        g.cyl(c + V(s * 0.046, -0.05, 0.41), 0.03, 0.06, axis=(s * 0.25, 0, 1), r2=0.003, seg=6)
        w.blob(c + V(s * 0.06, -0.185, 0.25), (0.03, 0.035, 0.022), seg=8, rings=5)
        k.blob(c + V(s * 0.03, -0.114, 0.352), (0.01, 0.007, 0.014), seg=6, rings=4)
    w.blob(c + V(0, -0.108, 0.322), (0.032, 0.02, 0.022), seg=8, rings=5)
    k.blob(c + V(0, -0.126, 0.33), (0.009, 0.006, 0.006), seg=6, rings=4)
    deco(p, 'cat', g)
    deco(p, 'white', w)
    deco(p, 'black', k)
    scr(p, c + Z * 0.44, Z, True)
    stand(fl, c.x, c.y, z0)
    # the second floor: who's waiting for the piano, a bookcase and a bare lamp
    z0 = FL[1][2]
    fl, z = G['floor', 1, 2], z0 + 0.007
    c = V(0.075, 0.08, z)
    K.folk(B, 'waiting_for_the_piano', 'jacket', 'denim', c, 0, 0.68, 'hair_b', 'long', ((-0.16, -0.24, 0.5), (0.16, -0.24, 0.5)))
    stand(fl, c.x, c.y, z0)
    c = V(0.65, 1.62, z)
    f = Fine()
    f.px.box(c + V(-0.34, -0.17, 0), c + V(0.34, 0.17, 0.68), 0)

    def case(q):
        for h in (0.015, 0.23, 0.45, 0.665):
            q.box(c + V(-0.34, -0.15, h - 0.015), c + V(0.34, 0.17, h + 0.015), 0.003)
        for x in (-0.33, 0.33):
            q.box(c + V(x - 0.014, -0.15, 0), c + V(x + 0.014, 0.17, 0.67), 0.003)
        q.box(c + V(-0.33, 0.15, 0), c + V(0.33, 0.17, 0.67))
    f.look(case)
    p = part('bookcase', 'wood', f)
    bk = [Shape() for _ in range(3)]
    for h in (0.03, 0.245, 0.465):
        x = -0.31
        while x < (0.27 if h != 0.245 else 0.05):
            w = RND.uniform(0.022, 0.045)
            bk[RND.randrange(3)].box(c + V(x, -0.12, h), c + V(x + w - 0.002, 0.06, h + RND.uniform(0.12, 0.17)), 0.002)
            x += w
    for m, t in zip(('shirt_b', 'door_b', 'jacket'), bk):
        deco(p, m, t)
    gl = Shape().cyl(c + V(0.18, -0.02, 0.27), 0.05, 0.02, seg=12).cyl(c + V(0.18, -0.02, 0.3), 0.01, 0.05, seg=6)
    deco(p, 'brass', gl)
    deco(p, 'turban', Shape().blob(c + V(0.18, -0.02, 0.36), (0.06,) * 3, seg=14, rings=9))
    scr(p, c + Z * 0.68, Z, True)
    stand(fl, c.x, c.y, z0)
    c = V(-0.5, 1.4, z)
    p = boxes('boxes', c, 6, 0, 2)
    stand(fl, c.x, c.y, z0)
    # the attic: what the last people left behind
    z0 = FL[1][3]
    fl, z = G['floor', 1, 3], z0 + 0.007
    c = V(0.075, 0.4, z)
    f = Fine()
    f.px.box(c + V(-0.34, -0.2, 0), c + V(0.34, 0.2, 0.32), 0)
    f.look(lambda q: q.box(c + V(-0.33, -0.19, 0), c + V(0.33, 0.19, 0.22), 0.01).cyl(c + Z * 0.2, 0.18, 0.66, axis=X, seg=20))
    p = part('sea_chest', 'wood_b', f)
    q, h = Shape(), Shape()
    for x in (-0.24, 0.24):
        q.box(c + V(x - 0.025, -0.197, 0), c + V(x + 0.025, 0.197, 0.21), 0.003)
        K.torus(q, c + V(x, 0, 0.2), 0.183, 0.012, axis=X, seg=20, ring=4, a0=0, a1=180)
    q.box(c + V(-0.03, -0.205, 0.15), c + V(0.03, -0.185, 0.23), 0.004)
    deco(p, 'iron', q)
    scr(p, c + Z * 0.375, Z, True)
    stand(fl, c.x, c.y, z0)
    # a big, dark painting nobody has looked at
    c = V(0.075, 1.35, z)
    f = Fine()
    f.px.box(c + V(-0.44, -0.17, 0), c + V(0.44, 0.17, 0.6), 0)
    n = V(0, -1, 0.3).normalized()
    g = frame(c + V(0, -0.13, 0.02), X, X.cross(n) * -1 if (X.cross(n) * -1).z > 0 else X.cross(n), n)

    def frame_(q):
        for x0, x1, y0, y1 in ((-0.44, 0.44, 0, 0.05), (-0.44, 0.44, 0.51, 0.56), (-0.44, -0.39, 0, 0.56), (0.39, 0.44, 0, 0.56)):
            q.box(V(x0, y0, -0.02), V(x1, y1, 0.03), 0.01, g)
        q.box(V(-0.12, 0.0, -0.3), V(-0.08, 0.5, -0.02), 0.004, g)
        q.box(V(0.08, 0.0, -0.3), V(0.12, 0.5, -0.02), 0.004, g)
    f.look(frame_)
    p = part('forgotten_painting', 'brass', f)
    deco(p, 'piano', Shape().box(V(-0.4, 0.04, -0.01), V(0.4, 0.52, 0.006), 0, g))
    sh = {m: Shape() for m in ('jacket', 'black', 'skin', 'shutter', 'white', 'timber')}

    def dab(m, x, y, a, b, lift=0.008):
        t = Shape().cyl(V(0, 0, 0), 1.0, 0.006, seg=8)
        place(t, Matrix.Diagonal((a, b, 1, 1)))
        place(t, g @ Matrix.Translation((x, y, lift)))
        me = bpy.data.meshes.new('t')
        t.bm.to_mesh(me)
        t.bm.free()
        sh[m].bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    for x, y, coat, k in ((0.06, 0.2, 'jacket', 1.0), (-0.05, 0.21, 'black', 1.1), (-0.17, 0.19, 'jacket', 0.7), (0.2, 0.22, 'shutter', 0.9), (-0.28, 0.23, 'timber', 0.9), (0.31, 0.24, 'timber', 0.85), (0.13, 0.32, 'timber', 0.6), (-0.11, 0.33, 'timber', 0.6), (0.02, 0.35, 'shutter', 0.55), (-0.21, 0.34, 'timber', 0.55), (0.25, 0.35, 'timber', 0.6)):
        dab(coat, x, y - 0.03, 0.035 * k, 0.085 * k)
        dab('skin', x, y + 0.07 * k, 0.017 * k, 0.02 * k, 0.011)
        dab('white', x, y + 0.045 * k, 0.026 * k, 0.009 * k, 0.012)
        dab('black', x, y + 0.092 * k, 0.034 * k, 0.012 * k, 0.012)
    for m, t in sh.items():
        deco(p, m, t)
    scr(p, c + V(0, 0.02, 0.6), Z, True)
    stand(fl, c.x, c.y, z0)


def kitchen():
    z0 = 1.75
    fl, z = G['floor', 2, 0], z0 + 0.007
    c = V(1.72, 1.6, z)
    f = Fine()
    f.px.box(c + V(-0.42, -0.18, 0), c + V(0.42, 0.18, 0.44), 0)
    f.look(lambda q: q.box(c + V(-0.42, -0.17, 0.04), c + V(0.42, 0.18, 0.42), 0.012).box(c + V(-0.44, -0.2, 0.41), c + V(0.44, 0.19, 0.44), 0.008))
    p = part('range', 'iron', f)
    q, k, g = Shape(), Shape(), Shape()
    for x in (-0.2, 0.2):
        q.box(c + V(x - 0.15, -0.182, 0.1), c + V(x + 0.15, -0.165, 0.34), 0.008)
        k.tube([c + V(x - 0.1, -0.2, 0.32), c + V(x + 0.1, -0.2, 0.32)], [0.009] * 2, seg=6)
        K.torus(k, c + V(x * 1.35, 0, 0.445), 0.085, 0.007, seg=18, ring=4)
    k.box(c + V(-0.42, -0.19, 0.375), c + V(0.42, -0.178, 0.395), 0.002)
    g.box(c + V(-0.31, -0.186, 0.16), c + V(-0.09, -0.18, 0.28))
    deco(p, 'enamel', q)
    deco(p, 'brass', k)
    deco(p, 'fire', g)
    q = Shape().lathe([(0.07, 0), (0.085, 0.03), (0.08, 0.1), (0.03, 0.13), (0.02, 0.15)], c + V(0.29, 0.03, 0.445), seg=16)
    q.tube([c + V(0.36, 0.0, 0.5), c + V(0.41, -0.01, 0.56)], [0.018, 0.012], seg=7)
    deco(p, 'copper', q)
    scr(p, c + V(-0.02, 0.0, 0.44), Z, True)
    stand(fl, c.x, c.y, z0)

    def pan(p, k):
        deco(p, 'white', Shape().lathe([(0.14 * k, 0.14 * k), (0.125 * k, 0.32 * k), (0.112 * k, 0.4 * k)], V(0, -0.012, 0), seg=16))
        o = V(0.12, -0.33, 0.48) * k
        deco(p, 'black', Shape().lathe([(0.075 * k, 0), (0.09 * k, 0.02 * k), (0.082 * k, 0.02 * k), (0.07 * k, 0.006 * k)], o, seg=18).tube([V(0.12, -0.26, 0.485) * k, V(0.13, -0.14, 0.46) * k], [0.009, 0.011], seg=6))
        deco(p, 'cheese_c', Shape().cyl(o + Z * 0.13 * k, 0.07 * k, 0.009 * k, axis=(0.3, 0.2, 1), seg=18))
    c = V(1.62, 1.0, z)
    K.folk(B, 'pancake_cook', 'dress', 'white', c, 25, 0.67, 'grey', 'bun', ((-0.19, -0.05, 0.36), (0.13, -0.16, 0.46)), pan)
    stand(fl, c.x, c.y, z0)
    c = V(2.35, 0.55, z)
    f = solid(c + V(-0.3, -0.22, 0), c + V(0.3, 0.22, 0.36), lambda q: q.box(c + V(-0.32, -0.24, 0.33), c + V(0.32, 0.24, 0.36), 0.008))
    p = part('table', 'wood', f)
    q = Shape()
    for x in (-0.27, 0.27):
        for y in (-0.19, 0.19):
            q.tube([c + V(x, y, 0.33), c + V(x, y, 0)], [0.022, 0.016], seg=7)
    deco(p, 'wood', q)
    pl, ck, sy = Shape(), Shape(), Shape()
    pl.cyl(c + V(-0.2, 0.0, 0.366), 0.09, 0.012, seg=18)
    for i in range(7):
        ck.cyl(c + V(-0.2 + 0.004 * (i % 2), 0.003 * (i % 3), 0.378 + 0.013 * i), 0.074, 0.011, seg=16)
    sy.lathe([(0.03, 0), (0.03, 0.08), (0.012, 0.1), (0.012, 0.12)], c + V(0.23, 0.13, 0.36), seg=12)
    pl.cyl(c + V(0.21, -0.1, 0.366), 0.07, 0.01, seg=18)
    deco(p, 'enamel', pl)
    deco(p, 'cheese_c', ck)
    deco(p, 'shutter', sy)
    scr(p, c + V(0.02, 0, 0.36), Z, True)
    stand(fl, c.x, c.y, z0)


def bathroom():
    z0 = FL[2][1]
    fl, z = G['floor', 2, 1], z0 + 0.007
    c = V(1.95, 0.35, z)
    L, W = 0.5, 0.23
    f = Fine()
    f.px.box(c + V(-L, -W, 0), c + V(L, W, 0.26), 0).box(c + V(-0.42, -0.18, 0.25), c + V(-0.06, 0.18, 0.56), 0)

    def tub(q):
        n = 28
        el = lambda a, k, h: c + V((L * k) * math.copysign(abs(math.cos(a)) ** 0.75, math.cos(a)), (W * k) * math.copysign(abs(math.sin(a)) ** 0.75, math.sin(a)), h)  # noqa: E731
        rows = [(0.72, 0.05), (0.86, 0.07), (0.95, 0.18), (1.0, 0.32), (1.04, 0.33), (1.04, 0.35), (0.96, 0.35), (0.9, 0.24), (0.86, 0.23)]
        vs = [[q.bm.verts.new(el(2 * math.pi * i / n, k, h)) for i in range(n)] for k, h in rows]
        for a, b in zip(vs, vs[1:]):
            for i in range(n):
                q.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])).smooth = True
        q.bm.faces.new(list(reversed(vs[0])))
        q.bm.faces.new(vs[-1])
    f.look(tub)
    p = part('bath', 'enamel', f)
    fm, ft, dk, be = Shape(), Shape(), Shape(), Shape()
    for k in range(24):
        a, r = RND.uniform(0, 6.28), math.sqrt(RND.random()) * 0.82
        fm.blob(c + V(L * r * math.cos(a), W * r * math.sin(a), 0.3), (RND.uniform(0.04, 0.065),) * 3, seg=8, rings=5)
    for s in (-1, 1):
        for y in (-1, 1):
            ft.blob(c + V(s * 0.33, y * 0.14, 0.03), (0.035, 0.03, 0.035), seg=8, rings=6)
    ft.tube([c + V(0.5, 0.05, 0.3), c + V(0.53, 0.05, 0.47), c + V(0.44, 0.05, 0.48), c + V(0.42, 0.05, 0.43)], [0.013] * 4, seg=7)
    sk = Shape().blob(c + V(-0.25, 0, 0.44), (0.075, 0.075, 0.082), seg=14, rings=9).blob(c + V(-0.24, 0, 0.3), (0.1, 0.13, 0.07), seg=12, rings=8).blob(c + V(-0.17, 0, 0.43), (0.018,) * 3, seg=7, rings=5)
    sk.blob(c + V(0.33, 0.07, 0.33), (0.03, 0.025, 0.045), seg=8, rings=6).blob(c + V(0.33, -0.07, 0.33), (0.03, 0.025, 0.045), seg=8, rings=6)
    sk.tube([c + V(-0.2, -0.12, 0.33), c + V(-0.1, -0.17, 0.42), c + V(-0.02, -0.12, 0.52)], [0.03, 0.026, 0.024], seg=7)
    be.box(c + V(-0.05, -0.15, 0.51), c + V(0.02, -0.09, 0.62), 0.008)
    cap = Shape().blob(c + V(-0.265, 0, 0.475), (0.088, 0.09, 0.07), seg=14, rings=8)
    ey = Shape()
    for s in (-1, 1):
        ey.blob(c + V(-0.182, s * 0.028, 0.452), (0.007, 0.009, 0.012), seg=6, rings=4)
    dk.blob(c + V(0.12, 0.05, 0.365), (0.05, 0.036, 0.03), seg=10, rings=7).blob(c + V(0.09, 0.05, 0.41), (0.027,) * 3, seg=9, rings=6)
    ey.blob(c + V(0.07, 0.03, 0.415), (0.005,) * 3, seg=5, rings=4)
    deco(p, 'white', fm)
    deco(p, 'brass', ft)
    deco(p, 'skin', sk)
    deco(p, 'bloom_c', cap)
    deco(p, 'black', ey)
    deco(p, 'duck', dk)
    deco(p, 'beak', Shape().blob(c + V(0.062, 0.05, 0.405), (0.014, 0.011, 0.006), seg=7, rings=4))
    deco(p, 'wood', be)
    scr(p, c + V(-0.25, 0, 0.56), Z, True)
    stand(fl, c.x, c.y, z0)
    c = V(2.5, 1.45, z)
    f = solid(c + V(-0.22, -0.18, 0), c + V(0.22, 0.18, 0.4), lambda q: q.lathe([(0.11, 0), (0.08, 0.05), (0.06, 0.2), (0.1, 0.28), (0.2, 0.32), (0.21, 0.37), (0.17, 0.37), (0.1, 0.33)], c, seg=20))
    p = part('washbasin', 'enamel', f, 0.1)
    q = Shape().tube([c + V(0, 0.18, 0.36), c + V(0, 0.18, 0.46), c + V(0, 0.09, 0.46), c + V(0, 0.08, 0.42)], [0.013] * 4, seg=7)
    for s in (-1, 1):
        q.cyl(c + V(s * 0.09, 0.17, 0.39), 0.018, 0.04, seg=8)
    deco(p, 'brass', q)
    scr(p, c + Z * 0.38, Z, True, 0.1)
    stand(fl, c.x, c.y, z0, 0.1)
    c = V(1.6, 1.5, z)
    f = solid(c + V(-0.25, -0.17, 0), c + V(0.25, 0.17, 0.62), lambda q: [q.box(c + V(s * 0.22 - 0.012, -0.12, 0), c + V(s * 0.22 + 0.012, 0.12, 0.03), 0.003).box(c + V(s * 0.22 - 0.012, -0.012, 0), c + V(s * 0.22 + 0.012, 0.012, 0.6), 0.003) for s in (-1, 1)])
    p = part('towels', 'wood', f)
    q = Shape()
    for h in (0.32, 0.59):
        q.tube([c + V(-0.22, 0, h), c + V(0.22, 0, h)], [0.012] * 2, seg=6)
    deco(p, 'wood', q)
    for m, x, w, h, l_ in (('shirt_b', -0.09, 0.09, 0.59, 0.24), ('quilt', 0.1, 0.08, 0.59, 0.3), ('jacket', 0.02, 0.15, 0.32, 0.2)):
        t = Shape()
        t.box(c + V(x - w, -0.024, h - l_), c + V(x + w, -0.012, h + 0.012), 0.003).box(c + V(x - w, 0.012, h - l_ * 0.8), c + V(x + w, 0.024, h + 0.012), 0.003).box(c + V(x - w, -0.024, h + 0.008), c + V(x + w, 0.024, h + 0.02), 0.004)
        deco(p, m, t)
    scr(p, c + Z * 0.62, Z, True)
    stand(fl, c.x, c.y, z0)


def attic_bedroom():
    z0 = FL[2][2]
    fl, z = G['floor', 2, 2], z0 + 0.007
    c = V(2.05, 0.4, z)
    f = Fine()
    f.px.box(c + V(-0.3, -0.48, 0), c + V(0.3, 0.52, 0.28), 0).box(c + V(-0.17, 0.1, 0.27), c + V(0.17, 0.42, 0.56), 0)

    def bed(q):
        q.box(c + V(-0.31, -0.5, 0.08), c + V(0.31, 0.52, 0.16), 0.01).box(c + V(-0.31, 0.49, 0), c + V(0.31, 0.53, 0.46), 0.012).box(c + V(-0.31, -0.52, 0), c + V(0.31, -0.48, 0.3), 0.012)
    f.look(bed)
    p = part('bed', 'wood_b', f)
    deco(p, 'white', Shape().box(c + V(-0.28, -0.47, 0.14), c + V(0.28, 0.49, 0.24), 0.03))
    K.pillow(q := Shape(), c + V(0, 0.4, 0.33), (0.46, 0.26, 0.12), frame(V(0, 0, 0), X, V(0, 0.45, 1).normalized(), V(0, -1, 0.45).normalized()), n=8)
    deco(p, 'white', q)
    q = Shape()
    rows = []
    for i in range(11):
        y = -0.485 + 0.066 * i
        row = []
        for j in range(13):
            x = -0.33 + 0.055 * j
            h = 0.265 + 0.07 * math.exp(-((x / 0.13) ** 2)) * (1 if y > -0.42 else 0.6) + 0.03 * math.exp(-(((abs(x) - 0.07) / 0.05) ** 2 + ((y + 0.4) / 0.05) ** 2))
            if j in (0, 12):
                h = 0.13
            row.append(q.bm.verts.new(c + V(x, y, h)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(12):
            q.bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])).smooth = True
    tops = [[v.co.copy() for v in row] for row in rows]
    deco(p, 'quilt', q)
    pt = Shape()
    for i in range(1, 9, 2):
        for j in range(3, 11, 2):
            v = tops[i][j]
            pt.box(v + V(-0.02, -0.02, 0.0), v + V(0.02, 0.02, 0.006))
    deco(p, 'quilt_b', pt)
    sk, hr, sh, bk, pg, ey = Shape(), Shape(), Shape(), Shape(), Shape(), Shape()
    o = c + V(0, 0.27, 0)
    sh.blob(o + Z * 0.34, (0.1, 0.08, 0.1), seg=12, rings=8)
    sk.blob(o + V(0, -0.01, 0.47), (0.066, 0.066, 0.072), seg=14, rings=9).blob(o + V(0, -0.078, 0.465), (0.014,) * 3, seg=7, rings=5)
    hr.blob(o + V(0, 0.015, 0.5), (0.074, 0.07, 0.06), seg=12, rings=8)
    for s in (-1, 1):
        sh.tube([o + V(s * 0.09, 0, 0.36), o + V(s * 0.12, -0.1, 0.33), o + V(s * 0.08, -0.17, 0.38)], [0.034, 0.03, 0.026], seg=7)
        sk.blob(o + V(s * 0.075, -0.18, 0.385), (0.022,) * 3, seg=7, rings=5)
        ey.blob(o + V(s * 0.024, -0.069, 0.482), (0.007, 0.005, 0.009), seg=6, rings=4)
        t = frame(o + V(0, -0.19, 0.4), V(s * 0.95, 0.3, 0).normalized(), V(0, -0.3, 0.95).normalized(), V(0, 1, 0.3).normalized())
        bk.box(V(0, -0.06, -0.008), V(0.085, 0.06, 0.0), 0.002, t)
        pg.box(V(0.003, -0.054, 0.0), V(0.08, 0.054, 0.008), 0.002, t)
    for m, t in (('skin', sk), ('hair', hr), ('quilt_b', sh), ('shutter', bk), ('paper', pg), ('black', ey)):
        deco(p, m, t)
    scr(p, o + Z * 0.565, Z, True)
    stand(fl, c.x, c.y - 0.1, z0)
    c = V(2.05, 1.35, z)
    f = solid(c + V(-0.24, -0.18, 0), c + V(0.24, 0.18, 0.3), lambda q: q.box(c + V(-0.23, -0.17, 0), c + V(0.23, 0.17, 0.28), 0.008).box(c + V(-0.25, -0.19, 0.27), c + V(0.25, 0.19, 0.3), 0.008))
    p = part('nightstand', 'wood', f)
    q = Shape()
    for s in (-1, 1):
        q.box(c + V(min(s * 0.01, s * 0.2), -0.182, 0.04), c + V(max(s * 0.01, s * 0.2), -0.166, 0.24), 0.005)
    deco(p, 'white', q)
    deco(p, 'brass', Shape().lathe([(0.035, 0), (0.012, 0.015), (0.012, 0.1)], c + V(-0.19, 0.11, 0.3), seg=12))
    deco(p, 'lamp', Shape().lathe([(0.06, 0.08), (0.035, 0.17)], c + V(-0.19, 0.11, 0.3), seg=14))
    scr(p, c + V(0.02, 0, 0.3), Z, True)
    stand(fl, c.x, c.y, z0)


# ===================================================================== build =====================================================================
underground()
canal()
street()
walls()
left_house()
middle_house()
right_house()
backs()
roofs()
stoops()
shop()
studio()
cheese_attic()
moving_in()
kitchen()
bathroom()
attic_bedroom()
around()
B.join()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.62, edge=0.13, grime=0.13, base=0.95, grain={'wood': ((6, 6, 6), 0.2), 'wood_b': ((6, 6, 6), 0.2), 'timber': ((6, 6, 6), 0.2), 'bark': ((4, 4, 0.8), 0.3), 'soil': ((1.4, 1.4, 6), 0.2), 'plaster': ((2.5, 2.5, 2.5), 0.14)})
B.save(ROOT, 'canalhouse')
