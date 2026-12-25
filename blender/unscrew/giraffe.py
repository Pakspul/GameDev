"""The giraffe for Unscrew's realism mode. It takes the place of the 3D view's giraffe (genGiraffe): surgery on the savanna, and the first
patient has a sore throat. The X-ray shows why: it has a frog in it. The scarf helps too, says the sheep, who is still knitting.

Nothing is static: the plain and the soil under it come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/giraffe.blend and exports games/unscrew/real/giraffe.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/giraffe.py   (docs/UNSCREW-BLENDER.md)

Under its skin: seven vertebrae in the neck (as many as you have), a backbone with ribs, and on a tray the heart, the lungs and a stomach with
more in it than leaves. In the ground meerkats, a sleeping aardvark and the ancestor from before the neck.

No deadlocks, because every screw points up, outwards, or down where what is below doesn't wait for it:
  * the skin comes off outwards: the thighs hold the flanks, the scarf the top of the neck, the cheeks the skull;
  * the belly's screws slant down past the edge of the ground, because the ground waits for the legs;
  * the neck and the head stick out over the front: nothing under them points up at them.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, bx, decal, place, at_, facing, span, loft  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(550)
PI = math.pi
D2R = PI / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'coat': ('#f6d9a0', 0.85), 'spot': ('#b8692f', 0.85), 'belly': ('#fbf0d8', 0.85), 'hoof': ('#5b4334', 0.6), 'mane': ('#8a4a24', 0.9), 'muzzle': ('#e9c08c', 0.85), 'ear': ('#f2b7a0', 0.85), 'tongue': ('#7c5a9a', 0.5), 'horn': ('#4c382e', 0.7),
    'bone': ('#f7f0df', 0.6), 'bone_b': ('#dccfb4', 0.7), 'heart': ('#d9434f', 0.4), 'heart_b': ('#8f2f4a', 0.4), 'lung': ('#f3a6ad', 0.6), 'gut': ('#e8a07e', 0.6), 'frog': ('#6cbf3f', 0.45), 'frog_b': ('#d9ec9a', 0.5),
    'wool': ('#d8483f', 0.95), 'wool_b': ('#fbeedb', 0.95), 'fleece': ('#fbf6ea', 0.95), 'fleece_b': ('#e6dcc8', 0.95), 'face': ('#4b423e', 0.85),
    'soil': ('#c98d57', 0.95), 'soil_b': ('#b27747', 0.95), 'soil_c': ('#dba873', 0.95), 'rock': ('#a3897a', 0.9), 'rock_b': ('#c5ad9b', 0.9), 'grass': ('#d6b568', 0.95), 'grass_b': ('#c39a42', 0.95), 'grass_c': ('#efd488', 0.95), 'bloom': ('#e8623f', 0.8), 'bloom_b': ('#fbf4e2', 0.8), 'path': ('#e8c48c', 0.95),
    'bark': ('#8c6a4c', 0.95), 'bark_b': ('#6f5239', 0.95), 'leaf': ('#7d9c3f', 0.9), 'leaf_b': ('#9db851', 0.9), 'leaf_c': ('#5f8034', 0.9), 'mound': ('#c0683c', 0.95), 'mound_b': ('#a5552f', 0.95),
    'wood': ('#c99a62', 0.8), 'wood_b': ('#a0713f', 0.85), 'steel': ('#cfd6da', 0.28, 0.65), 'brass': ('#ddac4c', 0.3, 0.7), 'zinc': ('#a9b7bd', 0.4, 0.5), 'water': ('#6fb9cf', 0.15), 'frame': ('#5b8f9c', 0.4, 0.2), 'xray': ('#1a4a6a', 0.15, 0, 0, 0.32), 'glow': ('#a8ecff', 0.4, 0, 1.0),
    'white': ('#fbf8f0', 0.7), 'black': ('#2b2723', 0.4), 'paper': ('#fdf8ea', 0.85), 'plaster': ('#f5f1e6', 0.95), 'honey': ('#f0a52e', 0.25), 'cloth': ('#4f9a8c', 0.9), 'cloth_b': ('#3b7a70', 0.9), 'red': ('#d8483a', 0.5), 'leather': ('#8a4f33', 0.6),
    'hippo': ('#a58fa0', 0.6), 'hippo_b': ('#e3b0ac', 0.6), 'flamingo': ('#f58fa0', 0.8), 'flamingo_b': ('#fbc0c2', 0.8), 'snake': ('#5f9e58', 0.6), 'snake_b': ('#f0d060', 0.6), 'meerkat': ('#c79b6b', 0.9), 'meerkat_b': ('#f0dcb8', 0.9), 'anteater': ('#c9a08c', 0.9), 'bird': ('#7a6a5a', 0.8), 'beak': ('#ef7a34', 0.5),
    'skin': ('#8a5a3c', 0.7), 'skin_b': ('#eab891', 0.7), 'hair': ('#2f2622', 0.9), 'grey': ('#e4e1da', 0.95), 'coat_a': ('#fbf8f0', 0.85), 'coat_b': ('#5f9ab8', 0.85), 'navy': ('#3a4a63', 0.8),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    k.setdefault('gap', 0.007)
    return K.thing(B, *a, **k)


# ===================================================================== the plan =====================================================================
# -y is the front. The giraffe looks to the right (+x) and turns its head to the ladder; the waiting room is on the left.
GX0, GX1, GY0, GY1 = -3.5, 3.5, -2.85, 2.75
G0, G1, U0, U1 = 0.25, 1.12, 1.127, 1.27         # soil, turf
TZ = U1 + 0.007
e_ = 0.004
CY = 0.45                                        # the giraffe's middle
TH = 0.165                                       # thickness of the skin, to the screws
SX, SY = 0.1, 0.0
TXS, TY = (GX0, -1.3, 1.25, GX1), 0.4
SOIL, TURF = {}, {}
MEERKATS, SLEEPER, ANCESTOR = (0.55, 3.1, 0.38, 1.02), (0.7, 2.95, 0.4, 1.0), (0.5, 2.3, 0.36, 1.02)     # burrows: along the face, and in height


def turf_at(x, y):
    i = 0 if x < TXS[1] else 1 if x < TXS[2] else 2
    return TURF[i, int(y > TY)]


def stand(name, m, x, y, half, h, look, **k):
    return thing(name, m, V(x, y, TZ), half, h, look, turf_at(x, y), **k)


def place_into(q, fn, m):
    """Draws fn moved by m into q."""
    s = Shape()
    fn(s)
    place(s, m)
    me = bpy.data.meshes.new('tmp')
    s.bm.to_mesh(me)
    s.bm.free()
    q.bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def boss(p, m, o, n, r=0.16, h=0.03):
    n = Vector(n).normalized()
    deco(p, m, Shape().cyl(Vector(o) - n * (h / 2 + 0.004), r, h, axis=n, seg=20, bev=0.008))


def circ(c, n, r, k):
    n = Vector(n).normalized()
    a = n.cross(Y if abs(n.y) < 0.8 else X).normalized()
    b = n.cross(a)
    return [Vector(c) + (a * math.cos(2 * PI * i / k) + b * math.sin(2 * PI * i / k)) * r for i in range(k)]


# ===================================================================== the plain =====================================================================
def ground():
    for i, (x0, x1) in enumerate(((GX0, SX - e_), (SX + e_, GX1))):
        for j, (y0, y1) in enumerate(((GY0, SY - e_), (SY + e_, GY1))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            hole = {(0, 0): (0, MEERKATS), (1, 0): (0, SLEEPER), (1, 1): (1, ANCESTOR)}.get((i, j))
            if hole:
                f = Fine()
                bw = K.hollow(f, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], hole[0], G0, G1, *hole[1], 0.75, 0.05, True)
            else:
                f, bw = bx(x0, x1, y0, y1, G0, G1, 0.7), None
            s = part('soil', 'soil', f)
            SOIL[i, j] = s, bw
            u0, u1 = hole[1][:2] if hole else (9, 9)
            sk = lambda u, z: u0 - 0.1 < u < u1 + 0.1  # noqa: B023, E731
            yo, xo = (y0, y1)[j], (x0, x1)[i]
            K.soil_face(B, s, V(x0, yo, 0), X, x1 - x0, Y * sy, G0, G1, RND, sk if hole and hole[0] == 0 else None)
            K.soil_face(B, s, V(xo, y0, 0), Y, y1 - y0, X * sx, G0, G1, RND, sk if hole and hole[0] == 1 else None)
            for a, b, mc in ((xm + 0.8, ym + 0.75, 0), (xm - 0.8, ym - 0.5, 0), (xm + 0.8, ym - 0.6, 0.5)):
                scr(s, V(a, b, G0), -Z, not mc, mc)
            if not (hole and hole[0] == 1):
                scr(s, V(xo, ym - 0.35, 0.68), X * sx, True)
                scr(s, V(xo, ym + 0.65, 0.68), X * sx, min_cx=0.3)
            else:
                scr(s, V(xo, y1 - 0.2, 0.68), X * sx, True)
            if j:
                scr(s, V(xm - 0.7, yo, 0.68), Y * sy, True)
                scr(s, V(xm + 0.7, yo, 0.68), Y * sy, min_cx=0.2)
            else:
                scr(s, V((x0 + 0.26, x1 - 0.3)[i], yo, 0.68), Y * sy, min_cx=0.1)
            anchor(s, V(xm + sx * 0.6, ym + sy * 0.35, G1), Z)
    for j, (y0, y1) in enumerate(((GY0, TY - e_), (TY + e_, GY1))):
        for i in range(3):
            x0, x1 = TXS[i] + (e_ if i else 0), TXS[i + 1] - (e_ if i < 2 else 0)
            t = part('plain', 'grass', bx(x0, x1, y0, y1, U0, U1, 0.35), bev=0.022)
            TURF[i, j] = t
            xm, ym, yo = (x0 + x1) / 2, (y0 + y1) / 2, (y0, y1)[j]
            n = Y * (-1, 1)[j]
            scr(t, V(xm - 0.45, yo, 1.2), n, True)
            scr(t, V(xm + 0.45, yo, 1.2), n, min_cx=0.2)
            if i != 1:
                scr(t, V((x0, None, x1)[i], ym, 1.2), X * (i - 1), min_cx=0.12)
            grow(t, x0, x1, y0, y1, [(V(x0, yo, U1), X, x1 - x0, n)] + ([(V((x0, 0, x1)[i], y0, U1), Y, y1 - y0, X * (i - 1))] if i != 1 else []))


def bare(p):
    """Where so many have walked that nothing grows."""
    return (p.x - 0.3) ** 2 / 5.5 + (p.y + 1.45) ** 2 / 0.7 < 1


def grow(t, a, b, c, d, edges):
    """Dry grass with a flower here and there, and blades over the edge."""
    g1, g2, g3, f1, f2 = (Shape() for _ in range(5))
    n = round((b - a) * (d - c) * 9)
    ps = [V(RND.uniform(a + 0.06, b - 0.06), RND.uniform(c + 0.06, d - 0.06), U1) for _ in range(3 * n)]
    ps = [p for p in ps if not bare(p)]
    K.tufts(g1, ps[:n], RND, (0.07, 0.17), 6, 0.011)
    K.tufts(g2, ps[n:2 * n], RND, (0.06, 0.2), 6, 0.011)
    for o, ex, ln, m in edges:
        for _ in range(round(ln * 16)):
            q = o + ex * RND.uniform(0.02, ln - 0.02) - m * 0.012
            s = ex * 0.016
            g3.bm.faces.new([g3.bm.verts.new(v) for v in (q - s, q + s, q + m * 0.05 - Z * RND.uniform(0.03, 0.1) + ex * RND.uniform(-0.02, 0.02))])
    for k, p in enumerate(ps[2 * n:2 * n + n // 5]):
        for r in range(5):
            q = r * PI / 2.5
            v = V(math.cos(q), math.sin(q), 0)
            K.leaf((f1, f2)[k % 3 == 0], p + v * 0.026 + Z * 0.07, v * 0.026 + Z * 0.006, V(-v.y, v.x, 0) * 0.013)
    for m, q in (('grass_b', g1), ('grass_c', g2), ('grass_b', g3), ('bloom', f1), ('bloom_b', f2)):
        if q.bm.faces:
            deco(t, m, q)
        else:
            q.bm.free()


# ===================================================================== the skin =====================================================================
def skin(name, m, L, us, ts, screws, th=TH, look=0.07, spot='spot', mc=0.0, more=(), gap=0.055, seed=1, res=None, lim=None):
    """A panel of the coat on the Limb L, between us and ts (degrees). There is a spot under every screw (u, t, minCx); more are the others."""
    f = Fine()
    n = res or (max(3, round((us[1] - us[0]) / 0.13)), max(4, round((ts[1] - ts[0]) / 9)))
    L.shell(f, us, ts, th, look, n, (max(2, n[0] // 2), max(4, n[1] // 2)))
    p = part(name, m, f, mc)
    if spot:
        a = sum(L.c((us[0] + us[1]) / 2)[3:5]) / 2 * D2R
        ps = [s[:2] for s in screws] + list(more)
        rng = random.Random(seed)
        for _ in range(4000):                     # fill up with spots of about the same size
            q = (rng.uniform(*us), rng.uniform(*ts))
            if all(((q[0] - o[0]) ** 2 + ((q[1] - o[1]) * a) ** 2) ** 0.5 > 0.36 for o in ps):
                ps.append(q)
        lo, hi = lim or ts
        polys = K.cells(ps, (us[0] + 0.012, us[1] - 0.012, lo + 1, hi - 1), (1, a), gap, 0.24)
        deco(p, spot, K.spots(Shape(), L, polys, 0.016, 0.1))
    for k, (u, t, x) in enumerate(screws):
        o, n_ = L(u, t)
        scr(p, o + n_ * 0.012, n_, k == 0, max(x, mc))
    return p


# the body from the rump to the chest: angle 0 is the right flank (the camera's side), 90 the belly, -90 the back
XB0, XB1 = -1.5, 0.95
BODY = K.Limb([(V(x, CY, z), a, b) for x, a, b, z in ((-1.5, 0.5, 0.58, 4.2), (-1.2, 0.61, 0.69, 4.17), (-0.6, 0.62, 0.745, 4.13), (0.1, 0.62, 0.755, 4.14), (0.6, 0.6, 0.73, 4.2), (0.95, 0.55, 0.66, 4.27))], -Y)
NB, NT = V(1.12, CY, 4.93), V(1.74, CY - 0.06, 7.08)          # the neck, from the chest to the skull
NECK = K.Limb([(NB, 0.44, 0.52), (NB.lerp(NT, 0.25) + V(0.03, 0, -0.02), 0.415, 0.475), (NB.lerp(NT, 0.6) + V(0.02, 0, -0.01), 0.385, 0.43), (NT, 0.365, 0.4)], -Y)
NL = NECK.length
bu = lambda x: x - XB0  # noqa: E731


def legs():
    out = {}
    for x, back in ((-1.12, True), (0.62, False)):
        for s in (-1, 1):
            y = CY + s * 0.8
            c = V(x, y, 0)
            # hoof and sock
            f = Fine()
            f.px.cyl(V(x, y, (TZ + 2.2) / 2), 0.2, 2.2 - TZ, seg=14)
            f.look(lambda q: K.turned(q, [(0, 1.45), (0.215, 1.45), (0.2, 1.55), (0.17, 1.75), (0.165, 1.95), (0.185, 2.1), (0.195, 2.2), (0, 2.2)], c, seg=24))
            p = part('sock', 'belly', f)
            q = Shape()
            for k in (-1, 1):                     # cloven
                q.box(V(x - 0.25, y + k * 0.116 - 0.107, TZ), V(x + 0.27, y + k * 0.116 + 0.107, 1.5), 0.04)
            deco(p, 'hoof', q)
            anchor(turf_at(x, y), V(x, y, U1), Z)
            boss(p, 'coat', V(x, y + s * 0.205, 1.78), Y * s, 0.15, 0.05)
            scr(p, V(x, y + s * 0.208, 1.78), Y * s, True)
            if x > 0 and s < 0:                   # one of four is finished
                q, w = Shape(), Shape()
                for k in range(9):
                    K.torus((q, w)[k % 2], V(x, y, 1.62 + 0.062 * k), 0.185 + 0.01 * (k in (0, 8)), 0.04, seg=26, ring=7)
                deco(p, 'wool', q)
                deco(p, 'wool_b', w)
            # the shank, with the knee
            f = Fine()
            f.px.cyl(V(x, y, (2.207 + 3.0) / 2), 0.21, 3.0 - 2.207, seg=14)
            f.look(lambda q: K.turned(q, [(0, 2.207), (0.2, 2.207), (0.235, 2.28), (0.24, 2.38), (0.205, 2.48), (0.2, 2.65), (0.22, 2.85), (0.235, 3.0), (0, 3.0)], c, seg=26))
            k_ = part('shank', 'coat', f)
            anchor(p, V(x, y, 2.2), Z)
            L = K.Limb([(V(x, y, 2.43), 0.212, 0.212), (V(x, y, 2.65), 0.2, 0.2), (V(x, y, 2.99), 0.234, 0.234)], Y * s)
            sp = [(0.2, 0), (0.47, 60), (0.45, -62), (0.12, 95), (0.1, -90), (0.32, 160), (0.5, -160), (0.12, 200 - 360), (0.5, 0)]
            deco(k_, 'spot', K.spots(Shape(), L, K.cells(sp, (0.02, 0.555, -178, 178), (1, 0.21 * D2R), 0.045, 0.24), 0.012, 0.07))
            scr(k_, V(x, y + s * 0.215, 2.63), Y * s, True)
            if back and s < 0:                    # a plaster
                g = facing(V(x + 0.02, y - 0.237, 2.35), -Y)
                q = Shape().box(V(-0.12, -0.03, -0.02), V(0.12, 0.03, 0.012), 0.01, g @ Matrix.Rotation(0.6, 4, 'Z')).box(V(-0.12, -0.03, -0.02), V(0.12, 0.03, 0.014), 0.01, g @ Matrix.Rotation(-0.6, 4, 'Z'))
                deco(k_, 'plaster', q)
            # the thigh lies against the flank
            yi = CY + s * (BODY.c(x - XB0)[3] + 0.008)
            f = Fine()
            zc = 3.95
            f.px.box(V(x - 0.3, min(yi, yi + s * 0.36), 3.45), V(x + 0.3, max(yi, yi + s * 0.36), 4.4), 0)
            f.px.cyl(V(x, y, (3.007 + 3.7) / 2), 0.21, 3.7 - 3.007, seg=14)
            ps = [(z, a, b, o) for z, a, b, o in ((3.007, 0.235, 0.235, 0), (3.15, 0.26, 0.24, 0.0), (3.4, 0.33, 0.235, 0.02), (3.7, 0.4, 0.23, 0.03), (4.0, 0.42, 0.215, 0.02), (4.25, 0.37, 0.18, -0.02), (4.42, 0.25, 0.13, -0.05), (4.5, 0.1, 0.06, -0.07))]
            ox = -0.06 if back else 0.03
            sh = [(V(x + ox * min(1, (z - 3.007) / 0.6), y + s * o, z), a, b) for z, a, b, o in ps]
            f.look(lambda q: loft(q, [[c_ + V(a * math.cos(2 * PI * i / 26), b * math.sin(2 * PI * i / 26), 0) for i in range(26)] for c_, a, b in sh]))
            t = part('thigh', 'coat', f)
            anchor(k_, V(x, y, 3.0), Z)
            L = K.Limb([(c_, b, a) for c_, a, b in sh[1:-1]], Y * s)
            u = lambda z: z - 3.15  # noqa: E731
            sp = [(u(3.98), 0), (u(3.62), 45), (u(3.62), -45), (u(3.3), 0), (u(3.98), 62), (u(3.98), -62), (u(3.28), 100), (u(3.28), -100), (u(4.25), 30), (u(4.25), -30), (u(4.22), 88), (u(4.22), -88)]
            deco(t, 'spot', K.spots(Shape(), L, K.cells(sp, (0.02, L.length - 0.015, -112, 112), (1, 0.3 * D2R), 0.055, 0.24), 0.014, 0.08))
            o, n = K.hit(t, V(x, y + s * 2, zc), -Y * s)
            scr(t, o + n * 0.012, n, True)
            out[x > 0, s] = t, V(x, CY + s * 0.62, zc), Y * s
    return out


def body(legs_):
    # ----- what's inside, on a tray
    zt = 3.8
    f = Fine().box(V(-1.12, CY - 0.38, 3.66), V(0.78, CY + 0.38, zt), 0.05, step=(0.4, 0, 0))
    tray = part('tray', 'bone_b', f)
    zz = zt + 0.007
    h = 0.57
    # its stomach: leaves, and what else came within reach
    p, d = thing('stomach', 'gut', V(-0.82, CY, zz), (0.27, 0.3), h, lambda q: K.blend(q, [(V(0, 0, 0.21), (0.25, 0.3, 0.2)), (V(0.05, -0.1, 0.32), (0.16, 0.16, 0.14))], 0.03), tray)
    d('leaf', lambda q: [q.blob(V(0.16 * math.cos(a), 0.18 * math.sin(a), 0.43), (0.08, 0.05, 0.03), seg=8, rings=5) for a in span(0, 6.28, 7)[:-1]])
    d('wood', lambda q: K.turned(q, [(0, 0.4), (0.24, 0.42), (0.235, 0.44), (0.15, 0.45), (0.145, 0.54), (0.1, 0.57), (0, 0.57)], seg=26))       # a safari hat
    d('red', lambda q: q.cyl(V(0, 0, 0.465), 0.153, 0.03, seg=26))
    # two big lungs, and a heart of twelve kilos
    p, d = thing('lungs', 'lung', V(-0.17, CY, zz), (0.3, 0.3), h, lambda q: K.blend(q, [(V(0, s * 0.17, 0.25), (0.28, 0.13, 0.24)) for s in (-1, 1)], 0.03), tray)
    d('bone', lambda q: q.tube([V(0.3, 0, 0.42), V(0.1, 0, 0.46), V(0, 0, 0.4)], [0.05, 0.05, 0.04], seg=10).cyl(V(0, 0, 0.53), 0.16, 0.08, seg=20, bev=0.01))
    p, d = thing('great_heart', 'heart', V(0.47, CY, zz), (0.25, 0.27), h, lambda q: K.blend(q, [(V(0, s * 0.1, 0.33), (0.15, 0.14, 0.14)) for s in (-1, 1)] + [(V(0, 0, 0.18), (0.13, 0.13, 0.17))], 0.03), tray)
    d('heart_b', lambda q: q.tube([V(-0.05, -0.06, 0.4), V(-0.05, -0.05, 0.5), V(0.12, 0.0, 0.52), V(0.2, 0.05, 0.42)], [0.045, 0.045, 0.04, 0.035], seg=9).cyl(V(0, 0, 0.535), 0.158, 0.07, seg=20, bev=0.01))
    # the backbone lies on them, with the ribs
    z0, z1 = zz + h + 0.007, zz + h + 0.15
    f = Fine()
    f.px.box(V(-1.12, CY - 0.17, z0), V(0.76, CY + 0.17, z1), 0)

    def spine(q):
        for k in range(9):
            x = -1.0 + 0.207 * k
            q.box(V(x - 0.085, CY - 0.1, z0 + 0.01), V(x + 0.085, CY + 0.1, z1 - 0.01), 0.03)
            q.prism([V(x - 0.07, CY - 0.02, z1 - 0.02), V(x + 0.05, CY - 0.02, z1 - 0.02), V(x + 0.0, CY - 0.02, z1 + 0.05), V(x - 0.06, CY - 0.02, z1 + 0.05)], Y * 0.04, 0.005)
            if 1 < k < 8:
                for s in (-1, 1):
                    q.tube([V(x, CY + s * r, z_) for r, z_ in ((0.08, z1 - 0.06), (0.3, z1 - 0.1), (0.405, z0 - 0.15), (0.41, z0 - 0.36), (0.34, z0 - 0.53))], [0.03, 0.032, 0.032, 0.03, 0.022], seg=7)
        return q
    f.look(spine)
    p = part('backbone', 'bone', f)
    q = Shape()
    for x in (-0.48, 0.33):
        q.cyl(V(x, CY, z1 - 0.02), 0.155, 0.04, seg=20, bev=0.008)
    deco(p, 'bone_b', q)
    for k, x in enumerate((-0.48, 0.33)):
        scr(p, V(x, CY, z1), Z, not k, 0.1 * k)
    # ----- the skin: flanks, back, belly
    zs = {}
    for s, t0 in ((-1, 0), (1, 180)):
        for i, (x0, x1) in enumerate(((XB0, -0.28), (-0.272, XB1))):
            xl = -1.12 if i == 0 else 0.62
            xs = -0.56 if i == 0 else 0.03
            p = skin('flank', 'coat', BODY, (bu(x0), bu(x1)), (t0 - 47, t0 + 46.6), [(bu(xs), t0 - 14 * (1 if s < 0 else -1), 0)], seed=3 + i + (s > 0) * 5, more=[(bu(xl), t0)])
            _, o, n = legs_[i == 1, s]
            o2 = BODY.point(bu(xl), t0)
            anchor(p, V(o.x, o2.y + s * 0.002, o.z + 0.0), n)
            zs[i, s] = p
    for i, (x0, x1) in enumerate(((XB0, -0.28), (-0.272, XB1))):
        skin('back', 'coat', BODY, (bu(x0), bu(x1)), (-132.6, -47.4), [(bu((-1.05, 0.0)[i]), -72, 0), (bu((-0.6, 0.55)[i]), -108, (0.1, 0.15)[i])], seed=21 + i)
        a = 52 if i else 128
        skin('belly', 'belly', BODY, (bu(x0), bu(x1)), (47, 133), [(bu((-0.75, 0.2)[i]), a, 0)], spot=None)
    # an oxpecker or two
    q, w, k_ = Shape(), Shape(), Shape()
    host = next(o for o in bpy.context.scene.objects if o.name == 'back2')
    for x, a, t in ((0.24, -96, 30), (-0.02, -101, 200)):
        o, _ = BODY(bu(x), a, 0.012)
        g = at_(o, t)
        K.blend(q, [(g @ V(0, 0.01, 0.12), (0.055, 0.08, 0.06)), (g @ V(0, -0.05, 0.2), (0.045, 0.05, 0.045))], 0.02)
        q.box(V(-0.025, 0.06, 0.08), V(0.025, 0.2, 0.1), 0.006, g)
        w.cyl(g @ V(0, -0.115, 0.195), 0.018, 0.06, axis=g.to_3x3() @ -Y, seg=8, r2=0.008)
        for s in (-1, 1):
            w.cyl(g @ V(s * 0.025, 0, 0.04), 0.008, 0.08, seg=5)
            k_.blob(g @ V(s * 0.035, -0.075, 0.215), (0.013,) * 3, seg=6, rings=4)
    deco(host, 'bird', q)
    deco(host, 'beak', w)
    deco(host, 'black', k_)
    # ----- the rump, with the tail
    c, d, sd, w_ = BODY.frame(0.02)
    ring = lambda x, k: [V(x, CY + 0.5 * k * math.cos(2 * PI * i / 40), 4.2 + 0.58 * k * math.sin(2 * PI * i / 40)) for i in range(40)]  # noqa: E731
    f = Fine()
    f.px.cyl(V(-1.6, CY, 4.2), 0.44, 0.186, axis=X, seg=18)
    f.look(lambda q: loft(q, [ring(-1.507, 0.99), ring(-1.56, 0.95), ring(-1.64, 0.82), ring(-1.7, 0.58), ring(-1.72, 0.2)]))
    r = part('rump', 'coat', f)
    boss(r, 'spot', V(-1.71, CY, 4.02), -X, 0.19, 0.04)
    scr(r, V(-1.712, CY, 4.02), -X, True)
    o = V(-1.7, CY, 4.44)
    anchor(r, V(-1.693, CY, 4.44), -X)
    f = Fine()
    f.px.cyl(V(-1.785, CY, 4.44), 0.17, 0.17, axis=X, seg=14)
    f.px.box(V(-2.02, CY - 0.1, 3.0), V(-1.872, CY + 0.1, 4.45), 0)
    tl = [V(-1.7, CY, 4.44), V(-1.9, CY, 4.44), V(-1.97, CY + 0.02, 4.2), V(-1.95, CY - 0.05, 3.8), V(-2.0, CY - 0.1, 3.45)]
    f.look(lambda q: q.tube(tl, [0.14, 0.1, 0.075, 0.055, 0.045], seg=12).cyl(V(-1.78, CY, 4.44), 0.165, 0.12, axis=X, seg=20, bev=0.02))
    p = part('tail', 'coat', f)
    q = Shape()
    K.blend(q, [(V(-2.0, CY - 0.1, 3.3), (0.09, 0.09, 0.2)), (V(-2.03, CY - 0.12, 3.08), (0.06, 0.06, 0.18))], 0.03)
    deco(p, 'mane', q)
    boss(p, 'spot', V(-2.0, CY, 4.44), -X, 0.155, 0.1)
    scr(p, V(-2.003, CY, 4.44), -X, True)
    return zs


def chest():
    """What carries the neck: it closes off the body at the front."""
    d = NECK.frame(0.0035)[1]
    f = Fine()
    f.px.box(V(0.957, CY - 0.44, 3.78), V(1.5, CY + 0.44, 4.6), 0)
    a, b = NB - d * 0.4, NB - d * 0.077
    loft(f.px, [circ(a, d, 0.36, 16), circ(b, d, 0.36, 16)])
    rows = []
    for x, z, ry, rz in ((0.957, 4.27, 0.545, 0.655), (1.05, 4.28, 0.545, 0.65), (1.25, 4.3, 0.52, 0.6), (1.42, 4.32, 0.44, 0.5), (1.53, 4.33, 0.31, 0.36), (1.58, 4.34, 0.14, 0.17)):
        rows.append([V(x, CY + ry * math.cos(2 * PI * i / 36), z + rz * math.sin(2 * PI * i / 36)) for i in range(36)])

    def look(q):
        loft(q, rows)
        C = K.Limb([(NB - d * 0.62 - X * 0.1, 0.5, 0.6), (NB - d * 0.3 - X * 0.03, 0.48, 0.58), (b, 0.445, 0.525)], -Y)
        loft(q, [[C.point(u, t) for t in range(0, 360, 10)] for u in span(0, C.length, 4)])
    f.look(look)
    p = part('chest', 'coat', f)
    def surf(a, b):
        v = V(math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))
        return K.hit(p, V(1.1, CY, 4.42) + v * 3, -v)
    rng = random.Random(8)
    ps = [(-1.45, -0.3), (1.45, -0.3), (0.0, -0.26)]
    for _ in range(4000):
        a = (rng.uniform(-1.75, 1.75), rng.uniform(-0.8, 0.62))
        if all(((a[0] - c[0]) ** 2 + (a[1] - c[1]) ** 2) ** 0.5 > 0.6 for c in ps):
            ps.append(a)
    deco(p, 'spot', K.spots(Shape(), surf, K.cells(ps, (-1.75, 1.75, -0.8, 0.62), (0.56, 0.6), 0.055, 0.24), 0.014, 0.08))
    for s in (-1, 1):
        o, n = K.hit(p, V(1.2, CY + s * 2, 4.2), -Y * s)
        scr(p, o + n * 0.02, n, s < 0, 0 if s < 0 else 0.1)
    o, n = K.hit(p, V(4, CY, 4.25), -X)
    scr(p, o + n * 0.022, n, False, 0.05)
    anchor(p, b, d)
    return d


# ===================================================================== the neck =====================================================================
US = (0.0, 2 / 7, 5 / 7, 1.0)                     # the skin of the neck, in thirds: the X-ray hangs before the middle one


def neck():
    n = 7
    pitch = NL / n
    vs = []
    for k in range(n):
        u0, u1 = pitch * k + 0.0035, pitch * (k + 1) - 0.0035
        w = NECK.c((u0 + u1) / 2)[3] - TH - 0.003
        f = Fine()
        a, d, _, _ = NECK.frame(u0)
        b, d2, _, _ = NECK.frame(u1)
        loft(f.px, [circ(a - d * (0.07 if k == 0 else 0), d, w, 14), circ(b, d2, w, 14)])      # the first one is longer: room between its screws

        def bone(q):
            c, dd, s, fr = NECK.frame((u0 + u1) / 2)  # noqa: B023
            h = u1 - u0  # noqa: B023
            loft(q, [[c + dd * (h * z) + s * (w * r * math.cos(t)) + fr * (w * r * math.sin(t)) for t in span(0, 2 * PI, 22)[:-1]] for z, r in ((-0.5, 0.86), (-0.42, 0.96), (-0.25, 0.8), (0.25, 0.8), (0.42, 0.96), (0.5, 0.86))])  # noqa: B023
            for sg in (-1, 1):                    # wings, up to under the skin
                q.cyl(c + s * (sg * w * 0.62), 0.12, w * 0.76, axis=s, seg=16, bev=0.012)  # noqa: B023
            q.box(c - fr * (w + 0.05) - V(0.05, 0.03, 0.09), c - fr * (w - 0.03) + V(0.05, 0.03, 0.09), 0.015)  # noqa: B023
        f.look(bone)
        p = part('vertebra', 'bone', f)
        c, dd, s, fr = NECK.frame((u0 + u1) / 2 if k else 0.262)
        sg = -1 if k % 2 else 1                   # by turns on the right (the camera's side) and on the left
        scr(p, c + s * (sg * w), s * sg, True)
        vs.append(p)
    # ----- the skin
    for i, (a, b) in enumerate(zip(US, US[1:])):
        u0, u1 = a * NL + (0.004 if i else 0), b * NL - (0.004 if i < 2 else 0)
        um = {0: 0.5 * u1, 1: (u0 + u1) / 2, 2: 0.845 * NL}[i]
        own = lambda t: ([(um, t, 0)] if i < 2 else [], [] if i < 2 else [(um, t)])  # noqa: B023, E731    the scarf holds the top
        if i != 1:
            a, b_ = own((-32, 0, 0)[i])
            skin('neck', 'coat', NECK, (u0, u1), (-88, 89.7), a, more=b_, seed=40 + i, look=0.06)
        a, b_ = own((165, 180, 180)[i])
        p = skin('neck', 'coat', NECK, (u0, u1), (90.3, 271), a, more=b_, seed=50 + i, look=0.06)
        q = Shape()                               # the mane
        for k in range(round((u1 - u0) / 0.052)):
            u = u0 + 0.03 + 0.052 * k
            for j in (-1, 0, 1):
                o, m = NECK(u, 269 + 5 * j)
                c, dd, s, fr = NECK.frame(u)
                h = 0.17 + 0.03 * RND.random()
                v = (m + dd * (0.35 + 0.1 * j)).normalized()
                q.bm.faces.new([q.bm.verts.new(x) for x in (o - dd * 0.035 - m * 0.02, o + dd * 0.035 - m * 0.02, o + v * h + dd * 0.012, o + v * h - dd * 0.012)])
                q.bm.faces.new([q.bm.verts.new(x) for x in (o - s * 0.03 - m * 0.02, o + s * 0.03 - m * 0.02, o + v * h * 0.94 + s * 0.012, o + v * h * 0.94 - s * 0.012)])
        deco(p, 'mane', q)
    c, d, s, fr = NECK.frame(NL)                  # it goes on into the head
    deco(p, 'coat', Shape().blob(c + d * 0.0, (0.345, 0.375, 0.33), seg=26, rings=14))
    # ----- the frog in its throat
    u = 0.5 * NL
    c, d, s, fr = NECK.frame(u)
    g = Matrix.Translation(c + fr * 0.3 + s * 0.185 - d * 0.18) @ at_(V(0, 0, 0), 12)
    f = Fine()
    f.px.box(V(-0.12, -0.19, 0), V(0.17, 0.1, 0.4), 0, g)
    f.look(lambda q: place(K.blend(q, [(V(0, 0, 0.14), (0.16, 0.13, 0.14)), (V(0, -0.03, 0.28), (0.145, 0.11, 0.085)), (V(-0.075, -0.05, 0.36), (0.05,) * 3), (V(0.075, -0.05, 0.36), (0.05,) * 3)], 0.02), g))
    p = part('frog', 'frog', f)
    q = Shape()
    for k in (-1, 1):
        q.tube([V(k * 0.12, 0.02, 0.12), V(k * 0.22, -0.06, 0.1), V(k * 0.17, -0.12, 0.01)], [0.045, 0.038, 0.03], seg=8)
        q.tube([V(k * 0.11, -0.05, 0.2), V(k * 0.17, -0.13, 0.12), V(k * 0.12, -0.17, 0.04)], [0.03, 0.026, 0.024], seg=7)
    deco(p, 'frog', place(q, g))
    deco(p, 'frog_b', place(Shape().cyl(V(0, -0.125, 0.15), 0.135, 0.1, axis=Y, seg=20, bev=0.03), g))
    deco(p, 'white', place(Shape().blob(V(-0.075, -0.075, 0.37), (0.036,) * 3, seg=10, rings=6).blob(V(0.075, -0.075, 0.37), (0.036,) * 3, seg=10, rings=6), g))
    deco(p, 'black', place(Shape().blob(V(-0.075, -0.106, 0.37), (0.018, 0.01, 0.024), seg=8, rings=5).blob(V(0.075, -0.106, 0.37), (0.018, 0.01, 0.024), seg=8, rings=5).tube([V(0.09 * math.sin(a), -0.03 - 0.112 * math.cos(a), 0.275 + 0.02 * a * a) for a in span(-1, 1, 8)], [0.007] * 9, seg=5), g))
    scr(p, g @ V(0, -0.192, 0.15), g.to_3x3() @ -Y, True)
    # ----- the scarf
    S = K.Limb([(NECK.frame(u_)[0], NECK.c(u_)[3] + 0.007 + TH + b_, NECK.c(u_)[4] + 0.007 + TH + b_) for u_, b_ in ((0.765 * NL, 0.0), (0.845 * NL, 0.0), (0.93 * NL, 0.0))], -Y)
    R = {}
    for sg, (a, b) in ((1, (-86, 91.7)), (-1, (92.3, 273.7))):
        f = Fine()
        S.shell(f.px and f, (0, S.length), (a, b), TH, 0.1, (3, 18), (2, 9))
        p = part('scarf', 'wool', f)
        q, w = Shape(), Shape()
        for k in range(6):
            u_ = S.length * (k + 0.5) / 6
            r = [S.point(u_ + 0.012 * math.sin(t * 0.09 + k), t, -0.01) for t in span(a, b, 22)]
            (q if k % 2 else w).tube(r, [0.047] * len(r), seg=8)
        deco(p, 'wool', q)
        deco(p, 'wool_b', w)
        o, n_ = S(S.length / 2, 0 if sg > 0 else 180)
        boss(p, 'wool_b', o + n_ * 0.05, n_, 0.155, 0.05)
        scr(p, o + n_ * 0.052, n_, True)
        R[sg] = p
        i = 2
        host = [x for x in bpy.context.scene.objects if x.name.startswith('neck') and not x.parent and '-' not in x.name and 'proxy' not in x.name]
        h = sorted(host, key=lambda x: int(x.name[4:] or 1))[3 if sg > 0 else 4]
        o, n_ = NECK(0.845 * NL, 0 if sg > 0 else 180)
        anchor(h, o + n_ * 0.003, n_)
    return R[1], S


def ribbon(scarf, S):
    """The rest of the scarf hangs down to the ground and winds its way to the needles."""
    o, n = S(S.length * 0.35, 40)
    pts = [o - Z * 0.0 + n * 0.0, o + n * 0.1 - Z * 0.18, V(o.x + 0.2, o.y - 0.22, 5.9), V(o.x + 0.1, o.y - 0.3, 4.6), V(o.x + 0.02, o.y - 0.38, 3.0), V(1.93, -0.72, 1.75), V(1.8, -0.98, 1.33), V(1.5, -1.28, 1.30), V(1.1, -1.1, 1.30), V(0.75, -1.35, 1.30), V(0.45, -1.62, 1.31), V(0.24, -1.72, 1.5), V(0.13, -1.76, 1.92)]
    c = K.Curve([(i, *p) for i, p in enumerate(pts)])
    N = 150
    line = [Vector(c(len(pts[1:]) * i / N)[:3]) for i in range(N + 1)]
    rows = []
    side = V(0.8, -0.6, 0)
    for i, p in enumerate(line):
        d = (line[min(N, i + 1)] - line[max(0, i - 1)]).normalized()
        if abs(d.z) < 0.7:
            w = d.cross(Z).normalized() * (1 if i < N else 1)
            side = side.lerp(w if w.dot(side) > 0 else -w, 0.35)
        side = (side - d * side.dot(d)).normalized()
        rows.append((p, side.copy(), d))
    q = [Shape(), Shape()]
    ln = 0.0
    k = 0
    cur = [rows[0]]
    for a, b in zip(rows, rows[1:]):
        ln += (b[0] - a[0]).length
        cur.append(b)
        if ln > 0.24 or b is rows[-1]:
            K.sheet(q[k % 2], [[p + s * (0.15 * j / 2) for p, s, _ in cur] for j in range(-2, 3)], 0.035)
            k, ln, cur = k + 1, 0.0, [b]
    deco(scarf, 'wool', q[0])
    deco(scarf, 'wool_b', q[1])


def xray():
    """On wheels, and just high enough."""
    c, d, s, fr = NECK.frame(0.5 * NL)
    yf = c.y - 0.66
    cx, cz = c.x + 0.1, c.z
    # the stand
    x, y = cx + 0.0, yf - 0.03
    f = Fine()
    f.px.box(V(x - 0.24, y - 0.24, TZ), V(x + 0.24, y + 0.24, TZ + 0.26), 0)
    zt = cz - 0.66
    f.px.box(V(x - 0.06, y - 0.06, TZ + 0.2), V(x + 0.06, y + 0.06, zt - 0.1), 0)
    f.px.box(V(x - 0.17, y - 0.17, 3.0), V(x + 0.17, y + 0.12, 3.5), 0)
    f.px.cyl(V(x, y, zt - 0.075), 0.18, 0.15, seg=14)
    f.look(lambda q: q.cyl(V(x, y, (TZ + 0.2 + zt) / 2), 0.055, zt - TZ - 0.2, seg=16).box(V(x - 0.26, y - 0.2, TZ + 0.1), V(x + 0.26, y + 0.2, TZ + 0.2), 0.02).cyl(V(x, y, zt - 0.075), 0.18, 0.15, seg=22, bev=0.02))
    p = part('xray_stand', 'frame', f)
    q = Shape()
    for a in (-0.2, 0.2):
        for b in (-0.15, 0.15):
            q.cyl(V(x + a, y + b, TZ + 0.06), 0.06, 0.04, axis=Y, seg=14)
    deco(p, 'black', q)
    q = Shape().box(V(x - 0.17, y - 0.16, 3.0), V(x + 0.17, y + 0.12, 3.5), 0.03)
    deco(p, 'white', q)
    deco(p, 'steel', Shape().cyl(V(x, y, 2.2), 0.075, 0.2, seg=16, bev=0.01).cyl(V(x, y - 0.16, 3.25), 0.155, 0.03, axis=Y, seg=20))
    anchor(turf_at(x, y), V(x, y, U1), Z)
    scr(p, V(x, y - 0.178, 3.25), -Y, True)
    # the plate
    f = Fine()
    w, h = 0.53, 0.5
    f.px.box(V(cx - w, yf - 0.1, cz - h), V(cx + w, yf + 0.06, cz + h), 0)
    f.px.box(V(x - 0.18, y - 0.18, zt + 0.007), V(x + 0.18, y + 0.18, cz - h + 0.03), 0)
    f.look(lambda q: q.box(V(cx - w + 0.05, yf - 0.025, cz - h + 0.05), V(cx + w - 0.05, yf - 0.01, cz + h - 0.05), 0))
    s_ = part('xray_plate', 'xray', f)
    q = Shape()
    for a in (-1, 1):
        q.box(V(cx + a * w - 0.06, yf - 0.08, cz - h - 0.01), V(cx + a * w + 0.06, yf + 0.05, cz + h + 0.05), 0.025)
        q.box(V(cx - w, yf - 0.08, cz + a * h - 0.05), V(cx + w, yf + 0.05, cz + a * h + 0.05), 0.025)
    q.box(V(x - 0.18, y - 0.16, zt + 0.007), V(x + 0.18, y + 0.16, cz - h + 0.0), 0.03)
    deco(s_, 'frame', q)
    for k, (a, b) in enumerate(((-1, 1), (1, -1))):
        o = V(cx + a * (w - 0.08), yf - 0.1, cz + b * (h - 0.08))
        boss(s_, 'frame', o, -Y, 0.165, 0.1)
        scr(s_, o, -Y, not k, 0.1 * k)
    q = Shape()
    for k in range(5):
        q.box(V(cx + 0.2 + 0.06 * k, yf - 0.086, cz + h - 0.02), V(cx + 0.235 + 0.06 * k, yf - 0.078, cz + h + 0.02), 0)
    deco(s_, 'glow', q)
    anchor(p, V(x, y, zt), Z)


# ===================================================================== the head =====================================================================
HM = Matrix.Translation(NT + V(0.06, -0.05, 0.36)) @ Matrix.Rotation(42 * D2R, 4, 'Z') @ Matrix.Rotation(-7 * D2R, 4, 'X')


def head():
    """Drawn around the origin, looking to -y, and then put on the neck."""
    before = set(bpy.context.scene.objects)
    # ----- the skull, small and with good teeth
    f = Fine()
    f.px.box(V(-0.17, -0.36, -0.25), V(0.17, 0.33, 0.2), 0)
    f.look(lambda q: (K.blend(q, [(V(0, 0.12, 0.0), (0.17, 0.2, 0.2)), (V(0, -0.2, -0.04), (0.14, 0.2, 0.14))], 0.03), q.box(V(-0.1, -0.35, -0.12), V(0.1, 0.0, 0.05), 0.03)) and q)
    sk = part('skull', 'bone', f)
    q = Shape()
    for s in (-1, 1):
        q.cyl(V(s * 0.12, 0.0, 0.0), 0.12, 0.09, axis=X, seg=18, bev=0.01)
    q.cyl(V(0, 0.08, 0.185), 0.15, 0.026, seg=18)
    deco(sk, 'bone', q)
    # ----- the cheeks, with the eyes
    for s in (-1, 1):
        f = Fine()
        x0 = 0.177
        f.px.box(V(min(s * x0, s * (x0 + 0.16)), -0.34, -0.27), V(max(s * x0, s * (x0 + 0.16)), 0.36, 0.2), 0)
        f.look(lambda q: loft(q, [[V(s * x_, y_ * 0.36 * c - 0.0, -0.035 + 0.245 * k * sn) for c, sn, k, y_ in ((math.cos(2 * PI * i / 28), math.sin(2 * PI * i / 28), kz, ky) for i in range(28))] for x_, ky, kz in ((0.1, 0.98, 0.98), (0.24, 1.0, 1.0), (0.31, 0.92, 0.9), (0.345, 0.7, 0.68), (0.355, 0.4, 0.4))]))
        p = part('cheek', 'coat', f)
        anchor(sk, V(s * 0.17, 0.05, -0.03), X * s)
        o, n = K.hit(p, V(s * 2, 0.12, -0.07), -X * s)
        boss(p, 'spot', o + n * 0.016, n, 0.165, 0.03)
        scr(p, o + n * 0.018, n, True)
        # big, and with lashes
        e = V(s * 0.29, -0.23, 0.13)
        deco(p, 'coat', Shape().blob(e, (0.12, 0.13, 0.135), seg=18, rings=11))
        v = V(s * 0.75, -0.66, 0.05).normalized()
        deco(p, 'white', Shape().blob(e + v * 0.045, (0.1, 0.1, 0.108), seg=18, rings=11))
        deco(p, 'black', Shape().blob(e + v * 0.105, (0.055, 0.055, 0.066), seg=14, rings=9))
        deco(p, 'white', Shape().blob(e + v * 0.158 + V(0.01, 0, 0.025), (0.013,) * 3, seg=7, rings=5))
        q = Shape()
        t = v.cross(Z).normalized()
        for k in range(5):
            a = (k - 2) * 0.42
            r = e + v * 0.085 + Z * 0.1 * math.cos(a) + t * 0.1 * math.sin(a)
            u = (v * 0.7 + Z * 0.8 * math.cos(a) + t * math.sin(a)).normalized()
            q.tube([r, r + u * 0.05, r + u * 0.075 + Z * 0.03], [0.011, 0.009, 0.004], seg=5)
        deco(p, 'horn', q)
        # ears that stick out
        o = V(s * 0.27, 0.22, 0.17)
        d = V(s * 0.92, 0.1, 0.32).normalized()
        w = V(0, -0.35, 1).normalized()
        nn = d.cross(w).normalized()
        q, r = Shape(), Shape()
        prof = ((0, 0.05), (0.08, 0.075), (0.2, 0.1), (0.32, 0.085), (0.42, 0.04), (0.46, 0.008))
        for sh_, k, off in ((q, 1.0, 0.0), (r, 0.66, -0.024)):
            rows = [[o + d * u_ + w * (h * k * math.sin(a)) + nn * (0.035 * k * (h / 0.1) * math.cos(a) + (off if nn.y < 0 else -off) * -1) for a in span(0, 2 * PI, 16)[:-1]] for u_, h in prof]
            loft(sh_, rows)
        deco(p, 'coat', q)
        deco(p, 'ear', r)
    # ----- the crown, with the horns
    f = Fine()
    f.px.box(V(-0.33, -0.36, 0.207), V(0.33, 0.34, 0.367), 0)
    f.look(lambda q: loft(q, [[V(0.33 * k * math.cos(2 * PI * i / 30), -0.01 + 0.36 * k * math.sin(2 * PI * i / 30), z) for i in range(30)] for z, k in ((0.16, 0.97), (0.22, 1.0), (0.29, 0.94), (0.35, 0.76), (0.367, 0.5))]))
    cr = part('crown', 'coat', f)
    boss(cr, 'spot', V(0, 0.352, 0.275), Y, 0.155, 0.08)
    scr(cr, V(0, 0.354, 0.275), Y, True)
    deco(cr, 'spot', Shape().blob(V(0, -0.16, 0.345), (0.12, 0.1, 0.03), seg=9, rings=6))
    o = V(0, 0.05, 0.367)
    f = Fine()
    f.px.box(o + V(-0.2, -0.18, 0.007), o + V(0.2, 0.18, 0.16), 0)
    for s in (-1, 1):
        f.px.box(o + V(s * 0.27 - 0.12, -0.12, 0.1), o + V(s * 0.27 + 0.12, 0.12, 0.56), 0)
    f.look(lambda q: [q.tube([o + V(s * 0.1, 0, -0.03), o + V(s * 0.17, 0, 0.14), o + V(s * 0.25, 0, 0.42)], [0.12, 0.075, 0.066], seg=16) for s in (-1, 1)])
    h = part('horns', 'coat', f)
    q = Shape()
    for s in (-1, 1):
        K.turned(q, [(0, 0.38), (0.08, 0.38), (0.135, 0.42), (0.16, 0.49), (0.15, 0.55), (0.1, 0.565), (0, 0.567)], o + V(s * 0.27, 0, 0), seg=22)
    deco(h, 'horn', q)
    anchor(cr, o, Z)
    for s in (-1, 1):
        scr(h, o + V(s * 0.27, 0, 0.568), Z, s > 0, 0 if s > 0 else 0.1)
    # ----- the muzzle and the jaw: say aaah
    f = Fine()
    f.px.box(V(-0.23, -1.06, -0.14), V(0.23, -0.367, 0.19), 0)
    rows = lambda pts: [[V(a * math.copysign(abs(math.cos(t)) ** 0.8, math.cos(t)), y, z + b * math.copysign(abs(math.sin(t)) ** 0.8, math.sin(t))) for t in span(0, 2 * PI, 26)[:-1]] for y, z, a, b in pts]  # noqa: E731
    f.look(lambda q: loft(q, rows(((-0.15, 0.04, 0.26, 0.17), (-0.367, 0.03, 0.27, 0.175), (-0.6, 0.02, 0.23, 0.155), (-0.8, 0.02, 0.235, 0.15), (-0.98, 0.01, 0.23, 0.14), (-1.06, 0.0, 0.17, 0.1), (-1.08, 0.0, 0.08, 0.05)))))
    m = part('muzzle', 'coat', f)
    M = K.Limb([(V(0, y, z), a, b) for y, z, a, b in ((-0.68, 0.02, 0.234, 0.155), (-0.8, 0.02, 0.24, 0.155), (-0.98, 0.01, 0.235, 0.145), (-1.06, 0.0, 0.175, 0.105), (-1.085, 0.0, 0.08, 0.05))], X)
    deco(m, 'muzzle', loft(Shape(), [[M.point(u, t, 0.008) for t in range(0, 360, 14)] for u in span(0, M.length, 12)]))
    anchor(sk, V(0, -0.36, 0.025), -Y)
    q = Shape()
    for s in (-1, 1):
        q.blob(V(s * 0.1, -1.04, 0.075), (0.035, 0.02, 0.022), seg=10, rings=6)
    deco(m, 'horn', q)
    deco(m, 'bone', Shape().box(V(-0.15, -0.96, -0.155), V(0.15, -0.88, -0.1), 0.012))
    o, n = K.hit(m, V(0, -0.8, 2), -Z)
    boss(m, 'spot', o + n * 0.014, n, 0.16, 0.03)
    scr(m, o + n * 0.016, n, True)
    jm = Matrix.Translation(V(0, -0.3, -0.2)) @ Matrix.Rotation(24 * D2R, 4, 'X')
    f = Fine()
    f.px.box(V(-0.21, -0.68, -0.17), V(0.21, -0.06, -0.0), 0, jm)
    f.look(lambda q: place(loft(q, rows(((0.1, -0.05, 0.22, 0.1), (-0.15, -0.08, 0.21, 0.1), (-0.4, -0.085, 0.19, 0.085), (-0.6, -0.08, 0.17, 0.08), (-0.68, -0.075, 0.12, 0.055), (-0.7, -0.075, 0.05, 0.02)))), jm))
    j = part('jaw', 'belly', f)
    q = Shape()
    for k in range(5):
        q.box(V(-0.115 + 0.05 * k, -0.66, -0.03), V(-0.072 + 0.05 * k, -0.62, 0.035), 0.008)
    deco(j, 'bone', place(q, jm))
    deco(j, 'ear', place(Shape().blob(V(0, -0.3, -0.0), (0.15, 0.3, 0.03), seg=16, rings=6), jm))
    s = 1                                         # the screw is on the side away from the ladder
    for s, mc in ((-1, 0), (1, 0.1)):
        boss(j, 'spot', jm @ V(s * 0.232, -0.3, -0.085), jm.to_3x3() @ X * s, 0.135, 0.05)
        scr(j, jm @ V(s * 0.234, -0.3, -0.085), jm.to_3x3() @ X * s, s < 0, mc)
    # its tongue is as blue as they are
    f = Fine()
    c = [jm @ V(0, -0.35, 0.02), jm @ V(0, -0.6, 0.05), jm @ V(0, -0.78, 0.02), jm @ V(0, -0.86, -0.12), jm @ V(0, -0.87, -0.32), jm @ V(0, -0.86, -0.5), jm @ V(0, -0.86, -0.6)]
    f.px.box(c[5] + V(-0.16, -0.05, -0.16), c[5] + V(0.16, 0.05, 0.5), 0)
    f.look(lambda q: K.sheet(q, [[p + X * (w * t) - Y * 0.0 + Z * (0.03 * t * t if i < 3 else 0) for i, (p, w) in enumerate(zip(c, (0.08, 0.09, 0.1, 0.11, 0.14, 0.16, 0.09)))] for t in span(-1, 1, 6)], 0.045))
    t = part('tongue', 'tongue', f)
    boss(t, 'tongue', c[5] + V(0, -0.055, 0.02), -Y, 0.15, 0.04)
    scr(t, c[5] + V(0, -0.057, 0.02), -Y, True)
    bpy.context.view_layer.update()
    for ob in [o for o in bpy.context.scene.objects if o not in before and o.parent is None]:
        ob.matrix_world = HM @ ob.matrix_world
    bpy.context.view_layer.update()


# ===================================================================== the surgery =====================================================================
def ladder(x, y, h, t):
    def steps(q):
        for s in (-1, 1):
            bar(q, V(s * 0.36, -0.42, 0), V(s * 0.17, -0.05, h), 0.06)
            bar(q, V(s * 0.36, 0.42, 0), V(s * 0.17, 0.08, h), 0.045)
        n = round(h / 0.3)
        for k in range(1, n):
            f = k / n
            w, yy = 0.36 - 0.19 * f, -0.42 + 0.37 * f
            q.box(V(-w, yy - 0.05, h * f - 0.018), V(w, yy + 0.06, h * f + 0.018), 0.006)
        for f in (0.12, 0.45, 0.75):
            q.box(V(-0.36 + 0.19 * f, 0.42 - 0.34 * f - 0.015, h * f - 0.02), V(0.36 - 0.19 * f, 0.42 - 0.34 * f + 0.015, h * f + 0.02), 0.004)
        q.box(V(-0.22, -0.2, h - 0.05), V(0.22, 0.2, h), 0.012)
    p, d = stand('ladder', 'wood', x, y, (0.2, 0.2), h, steps, turn=t, at=(0, -0.24, 1.75), n=-Y, more=(((0, 0.24, 2.9), Y, 0.1),))
    d('steel', lambda q: q.cyl(V(0, -0.21, 1.75), 0.16, 0.05, axis=Y, seg=20, bev=0.01).cyl(V(0, 0.21, 2.9), 0.16, 0.05, axis=Y, seg=20, bev=0.01))
    d('wood_b', lambda q: q.box(V(-0.26, -0.215, 1.7), V(0.26, -0.18, 1.8), 0.006).box(V(-0.21, 0.16, 2.85), V(0.21, 0.2, 2.95), 0.006))
    return p


def staff():
    # ----- the vet, at the top of the longest ladder there was
    tip = HM @ V(0, -1.08, 0)
    x, y = tip.x + 0.66, tip.y - 0.02
    h = tip.z - 0.95 - TZ
    p = ladder(x, y, h, 78)
    c = V(x, y, TZ + h + 0.007)
    look = math.degrees(math.atan2(tip.x - x, -(tip.y - y)))

    def vet(p, k):
        deco(p, 'coat_a', Shape().cyl(V(0, 0, 0.27) * k, 0.15 * k, 0.16 * k, seg=20, r2=0.118 * k))
        K.torus(q := Shape(), V(0, -0.02, 0.665) * k, 0.088 * k, 0.011 * k, axis=V(0, 0.25, 1), seg=22, ring=5)
        deco(p, 'horn', q)
        deco(p, 'steel', Shape().cyl(V(0, -0.115, 0.7) * k, 0.045 * k, 0.012 * k, axis=V(0, -1, 0.1), seg=16).cyl(V(0.02, -0.142, 0.36) * k, 0.028 * k, 0.014 * k, axis=Y, seg=12))
        deco(p, 'navy', Shape().tube([V(-0.06, -0.06, 0.52) * k, V(-0.05, -0.13, 0.44) * k, V(0.02, -0.142, 0.37) * k], [0.008 * k] * 3, seg=5).tube([V(0.06, -0.06, 0.52) * k, V(0.05, -0.125, 0.45) * k, V(0.02, -0.142, 0.37) * k], [0.008 * k] * 3, seg=5))
        deco(p, 'wood', Shape().box(V(-0.215, -0.42, 0.625) * k, V(-0.165, -0.16, 0.64) * k, 0.004))
    K.folk(B, 'vet', 'coat_a', 'navy', c, look, 1.12, 'grey', 'short', ((-0.18, -0.17, 0.62), (0.18, -0.1, 0.45)), vet)
    anchor(p, c - Z * 0.007, Z)
    # ----- the nurse, with medicine: a spoonful for a neck this long
    x, y = 1.62, -2.3

    def nurse(p, k):
        K.apron(B, p, 'white', k)
        deco(p, 'white', Shape().box(V(-0.075, -0.06, 0.71) * k, V(0.075, 0.0, 0.775) * k, 0.012 * k))
        deco(p, 'red', K.heart(Shape(), facing(V(0, -0.06, 0.742) * k, -Y), 0.03 * k, 0.008 * k))
        o = V(-0.19, -0.14, 0.5) * k
        s = Shape().tube([o + V(-0.02, 0.05, -0.42) * k, o, o + V(0.03, -0.05, 0.42) * k], [0.016 * k] * 3, seg=7)
        s.blob(o + V(0.04, -0.07, 0.52) * k, (0.09 * k, 0.03 * k, 0.12 * k), seg=14, rings=8)
        deco(p, 'steel', s)
        deco(p, 'honey', Shape().blob(o + V(0.036, -0.095, 0.52) * k, (0.07 * k, 0.02 * k, 0.095 * k), seg=12, rings=7))
    K.folk(B, 'nurse', 'cloth', 'white', V(x, y, TZ), 25, 1.1, 'hair', 'bun', ((-0.19, -0.14, 0.5), (0.17, -0.1, 0.42)), nurse)
    anchor(turf_at(x, y), V(x, y, U1), Z)
    p, d = stand('honey_jar', 'honey', 2.3, -2.3, (0.27, 0.27), 0.68, lambda q: K.turned(q, [(0, 0), (0.24, 0), (0.29, 0.06), (0.3, 0.2), (0.29, 0.38), (0.23, 0.47), (0.21, 0.5), (0, 0.5)], seg=32), turn=20)
    d('wood', lambda q: q.cyl(V(0, 0, 0.6), 0.23, 0.16, seg=24, bev=0.03))
    d('paper', lambda q: K.sheet(q, [[V(0.305 * math.sin(a), -0.305 * math.cos(a), z) for z in (0.09, 0.2, 0.3, 0.38)] for a in span(-0.62, 0.62, 10)], 0.006))
    g = lambda a, z, r=0.316: facing(V(r * math.sin(a), -r * math.cos(a), z), V(math.sin(a), -math.cos(a), 0))  # noqa: E731
    d('honey', lambda q: q.blob(V(0, -0.316, 0.215), (0.085, 0.02, 0.055), seg=16, rings=8))
    d('black', lambda q: [q.box(V(x_ - 0.011, -0.05, 0.004), V(x_ + 0.011, 0.05, 0.022), 0.003, g(0, 0.215)) for x_ in (-0.03, 0.012)] + [q.blob(V(0.09, -0.31, 0.22), (0.03, 0.02, 0.034), seg=9, rings=6)])
    d('steel', lambda q: [q.blob(V(x_, -0.312, 0.295), (0.026, 0.012, 0.05), seg=10, rings=6) for x_ in (-0.03, 0.025)])
    # ----- the doctor's bag
    p, d = stand('bag', 'leather', 3.05, -2.4, (0.28, 0.17), 0.42, lambda q: q.prism([V(-0.27, -0.15, 0), V(-0.27, 0.15, 0), V(-0.27, 0.13, 0.24), V(-0.27, 0.03, 0.38), V(-0.27, -0.03, 0.38), V(-0.27, -0.13, 0.24)], X * 0.54, 0.025), turn=30, at=(0, -0.17, 0.2) if False else (0, 0, 0.42))
    d('brass', lambda q: q.box(V(-0.24, -0.035, 0.365), V(0.24, 0.035, 0.395), 0.006).cyl(V(0, 0, 0.4), 0.155, 0.03, seg=20, bev=0.006))
    d('white', lambda q: [q.blob(V(0, -0.15, 0.13), (0.045, 0.012, 0.036), seg=12, rings=6)] + [q.blob(V(a, -0.15, 0.185 + b), (0.018, 0.012, 0.024), seg=8, rings=5) for a, b in ((-0.05, -0.012), (-0.018, 0.006), (0.018, 0.006), (0.05, -0.012))], True)


def sheep():
    """Its own wool, straight from the source."""
    x, y, t = -0.1, -1.95, 28
    p, d = stand('stool', 'wood', x, y, (0.22, 0.22), 0.4, lambda q: q.cyl(V(0, 0, 0.365), 0.24, 0.07, seg=24, bev=0.012), turn=t, at=(0, -0.0, 0.2) if False else False)
    d('wood_b', lambda q: [bar(q, V(0.12 * math.cos(a), 0.12 * math.sin(a), 0.34), V(0.21 * math.cos(a), 0.21 * math.sin(a), 0), 0.05) for a in (0.5, 2.6, 4.7)])
    g = at_(V(x, y, TZ), t + 180)
    f = V(0, -0.46, 0.2)
    b = Shape().box(V(-0.17, -0.46, 0.02), V(0.17, -0.2, 0.36), 0.05, g)            # the basket at the back
    deco(p, 'wood', b)
    q, w = Shape(), Shape()
    for k, (a, c, r) in enumerate(((-0.07, -0.3, 0.09), (0.08, -0.36, 0.085), (0.02, -0.27, 0.08))):
        (q if k % 2 else w).blob(g @ V(a, c, 0.4), (r,) * 3, seg=12, rings=8)
    deco(p, 'wool', q)
    deco(p, 'wool_b', w)
    px = next(o for o in p.children if o.name.endswith('_proxy'))
    bpy.data.objects.remove(px, do_unlink=True)
    n = Shape()
    n.box(V(-0.22, -0.2, 0), V(0.22, 0.22, 0.4), 0, g)
    n.box(V(-0.17, -0.46, 0), V(0.17, -0.2, 0.36), 0, g)
    o = n.finish(p.name + '_proxy', B.M['wood'])
    o.hide_render = True
    K.decor(o, p)
    boss(p, 'wood_b', g @ (f - Y * 0.012), g.to_3x3() @ -Y, 0.155, 0.03)
    scr(p, g @ (f - Y * 0.014), g.to_3x3() @ -Y, True)
    c = V(x, y, TZ + 0.407)

    def wool(q):
        K.blend(q, [(V(0, 0.02, 0.3), (0.21, 0.19, 0.24)), (V(0, 0.0, 0.6), (0.13, 0.12, 0.11))], 0.03)
        rng = random.Random(4)
        for _ in range(46):
            a, b = rng.uniform(0, 6.28), rng.uniform(-0.7, 1.2)
            q.blob(V(0.2 * math.cos(a) * math.cos(b), 0.02 + 0.18 * math.sin(a) * math.cos(b), 0.3 + 0.23 * math.sin(b)), (0.072,) * 3, seg=6, rings=4)
    s, d = thing('sheep', 'fleece', c, (0.2, 0.2), 0.86, wool, p, turn=t)
    d('face', lambda q: K.blend(q, [(V(0, -0.1, 0.6), (0.085, 0.11, 0.1)), (V(0, -0.18, 0.55), (0.06, 0.07, 0.055))], 0.02))
    d('face', lambda q: [q.tube([V(k * 0.17, -0.06, 0.42), V(k * 0.22, -0.2, 0.33), V(k * 0.1, -0.31, 0.38)], [0.04, 0.036, 0.032], seg=8) for k in (-1, 1)] + [q.tube([V(k * 0.1, -0.12, 0.08), V(k * 0.12, -0.3, 0.05), V(k * 0.12, -0.33, -0.25)], [0.045, 0.04, 0.036], seg=8) for k in (-1, 1)] + [q.blob(V(k * 0.16, -0.05, 0.62), (0.075, 0.03, 0.035), seg=9, rings=6) for k in (-1, 1)])
    d('fleece', lambda q: [q.blob(V(0.1 * math.cos(a), 0.0 + 0.1 * math.sin(a), 0.72), (0.065,) * 3, seg=8, rings=6) for a in span(0, 6.28, 7)[:-1]])
    d('fleece_b', lambda q: q.cyl(V(0, 0, 0.8), 0.16, 0.12, seg=20, bev=0.04))
    d('white', lambda q: [q.blob(V(k * 0.042, -0.19, 0.64), (0.03, 0.018, 0.032), seg=9, rings=6) for k in (-1, 1)])
    d('black', lambda q: [q.blob(V(k * 0.042, -0.207, 0.637), (0.013, 0.008, 0.015), seg=7, rings=5) for k in (-1, 1)])
    d('brass', lambda q: [K.torus(q, V(k * 0.045, -0.212, 0.64), 0.037, 0.006, axis=Y, seg=16, ring=4) for k in (-1, 1)])
    d('steel', lambda q: [q.tube([V(k * 0.16, -0.24, 0.5), V(-k * 0.08, -0.36, 0.33)], [0.011, 0.007], seg=6) for k in (-1, 1)])
    d('wool', lambda q: q.box(V(-0.12, -0.36, 0.2), V(0.12, -0.33, 0.37), 0.01))


def waiting_room():
    # ----- half a log to sit on
    x, y = -2.0, -2.15
    f = Fine()
    f.px.box(V(x - 1.05, y - 0.24, TZ), V(x + 1.05, y + 0.24, TZ + 0.42), 0)
    f.look(lambda q: q.prism([V(x - 1.05, y + 0.24 * math.cos(a), TZ + 0.42 + 0.3 * math.sin(a)) for a in span(PI, 2 * PI, 12)], X * 2.1, 0.012))
    p = part('log', 'bark', f)
    deco(p, 'wood', Shape().box(V(x - 1.04, y - 0.225, TZ + 0.415), V(x + 1.04, y + 0.225, TZ + 0.424), 0.0))
    q = Shape()
    for a in (-0.75, 0.75):
        q.box(V(x + a - 0.09, y - 0.18, TZ), V(x + a + 0.09, y + 0.18, TZ + 0.2), 0.02)
    deco(p, 'bark_b', q)
    for a in (-0.75, 0.75):
        anchor(turf_at(x + a, y), V(x + a, y, U1), Z)
    for k, a in enumerate((-0.05, )):
        boss(p, 'wood_b', V(x + a, y - 0.245, TZ + 0.2), -Y, 0.155, 0.08)
        scr(p, V(x + a, y - 0.248, TZ + 0.2), -Y, True)
    top = TZ + 0.424 + 0.007
    # a meerkat with a sore paw
    m, d = thing('meerkat', 'meerkat', V(x - 0.72, y, top), (0.17, 0.18), 0.8, lambda q: K.blend(q, [(V(0, 0.02, 0.2), (0.13, 0.12, 0.2)), (V(0, 0.0, 0.42), (0.09, 0.085, 0.12)), (V(0, -0.02, 0.6), (0.1, 0.1, 0.09)), (V(0, -0.11, 0.575), (0.045, 0.06, 0.035))], 0.03), p, turn=14)
    d('meerkat_b', lambda q: q.blob(V(0, -0.085, 0.22), (0.085, 0.04, 0.15), seg=12, rings=8))
    d('horn', lambda q: [q.blob(V(k * 0.05, -0.085, 0.625), (0.036, 0.03, 0.03), seg=9, rings=6) for k in (-1, 1)] + [q.blob(V(0, -0.17, 0.585), (0.018,) * 3, seg=7, rings=5)] + [q.blob(V(k * 0.1, 0.0, 0.62), (0.02, 0.03, 0.03), seg=7, rings=5) for k in (-1, 1)])
    d('white', lambda q: [q.blob(V(k * 0.05, -0.112, 0.63), (0.012,) * 3, seg=6, rings=4) for k in (-1, 1)])
    d('meerkat', lambda q: q.tube([V(-0.08, -0.03, 0.42), V(-0.13, -0.12, 0.3), V(-0.03, -0.17, 0.27)], [0.035, 0.03, 0.026], seg=8).tube([V(0.08, -0.03, 0.42), V(0.16, -0.12, 0.42), V(0.14, -0.2, 0.52)], [0.035, 0.032, 0.03], seg=8))
    d('plaster', lambda q: q.blob(V(0.14, -0.2, 0.56), (0.075, 0.07, 0.085), seg=12, rings=8).tube([V(0.16, -0.14, 0.44), V(0.14, -0.2, 0.52)], [0.045, 0.05], seg=9))
    d('red', lambda q: K.heart(q, facing(V(0.14, -0.264, 0.557), -Y), 0.03, 0.012))
    d('cloth', lambda q: q.cyl(V(0, 0, 0.74), 0.158, 0.1, seg=20, bev=0.03))         # an ice bag
    # a snake with a knot in it
    s, d = thing('snake', 'snake', V(x - 0.02, y, top), (0.24, 0.2), 0.62, lambda q: q.tube([V(0.26, 0.12, 0.05), V(0.05, 0.16, 0.06), V(-0.2, 0.1, 0.06), V(-0.2, -0.1, 0.07), V(0.0, -0.14, 0.09), V(0.17, -0.05, 0.13), V(0.12, 0.08, 0.2), V(-0.06, 0.09, 0.22), V(-0.13, -0.02, 0.28), V(-0.02, -0.1, 0.33), V(0.09, -0.03, 0.29), V(0.05, 0.07, 0.3), V(-0.02, 0.0, 0.4), V(0, -0.03, 0.5), V(0, -0.1, 0.52)], [0.015, 0.05, 0.06, 0.065, 0.065, 0.062, 0.06, 0.06, 0.06, 0.06, 0.058, 0.055, 0.055, 0.055, 0.05], seg=10), p, turn=6)
    d('snake', lambda q: q.blob(V(0, -0.12, 0.53), (0.08, 0.11, 0.055), seg=14, rings=8))
    d('snake_b', lambda q: q.cyl(V(0, 0.0, 0.585), 0.155, 0.07, seg=20, bev=0.02))
    d('white', lambda q: [q.blob(V(k * 0.05, -0.17, 0.57), (0.03,) * 3, seg=8, rings=6) for k in (-1, 1)])
    d('black', lambda q: [q.blob(V(k * 0.054, -0.192, 0.575), (0.015,) * 3, seg=7, rings=5) for k in (-1, 1)])
    d('red', lambda q: q.tube([V(0, -0.22, 0.52), V(0, -0.29, 0.5), V(0.02, -0.33, 0.49)], [0.008, 0.007, 0.003], seg=4))
    # a flamingo in plaster: which leg was it standing on?
    fx, fy = x + 0.72, y
    f, d = thing('flamingo', 'flamingo', V(fx, fy, top), (0.18, 0.18), 1.2, lambda q: K.blend(q, [(V(0, 0.04, 0.62), (0.13, 0.18, 0.12)), (V(0, 0.2, 0.62), (0.06, 0.08, 0.05))], 0.03).tube([V(0, -0.1, 0.65), V(0, -0.2, 0.78), V(0, -0.13, 0.93), V(0, -0.06, 1.02), V(0, -0.12, 1.1)], [0.06, 0.05, 0.043, 0.042, 0.05], seg=10), p, turn=-10)
    d('flamingo', lambda q: q.blob(V(0, -0.13, 1.1), (0.065, 0.08, 0.06), seg=12, rings=8))
    d('flamingo_b', lambda q: [q.blob(V(k * 0.12, 0.08, 0.64), (0.03, 0.16, 0.09), seg=10, rings=7) for k in (-1, 1)] + [q.tube([V(-0.05, 0.03, 0.52), V(-0.09, -0.1, 0.36), V(-0.05, 0.06, 0.3)], [0.018, 0.015, 0.012], seg=6)])
    d('plaster', lambda q: q.cyl(V(0.05, 0.03, 0.24), 0.055, 0.44, seg=16, bev=0.015).cyl(V(0.05, -0.02, 0.03), 0.06, 0.06, seg=14, bev=0.01))
    d('horn', lambda q: q.tube([V(0, -0.24, 1.07), V(0, -0.28, 1.03), V(0, -0.27, 0.99)], [0.028, 0.024, 0.01], seg=8))
    d('white', lambda q: q.tube([V(0, -0.19, 1.1), V(0, -0.24, 1.07)], [0.036, 0.03], seg=8))
    d('black', lambda q: [q.blob(V(k * 0.055, -0.155, 1.12), (0.012,) * 3, seg=6, rings=5) for k in (-1, 1)])
    d('wool_b', lambda q: q.cyl(V(0, -0.0, 1.17), 0.155, 0.06, seg=22, bev=0.015).cyl(V(0, -0.08, 1.14), 0.09, 0.05, seg=16))        # and a sun hat
    d('red', lambda q: q.cyl(V(0, 0, 1.165), 0.158, 0.02, seg=22))
    # ----- the eye test, for leaf eaters
    x, y = -0.15, 2.45
    f = Fine()
    f.px.box(V(x - 0.55, y - 0.03, TZ), V(x + 0.55, y + 0.09, TZ + 1.75), 0)
    f.look(lambda q: q.box(V(x - 0.5, y, TZ + 0.3), V(x + 0.5, y + 0.05, TZ + 1.7), 0.015))
    p = part('eye_test', 'paper', f)
    q = Shape()
    for a in (-0.53, 0.53):
        q.box(V(x + a - 0.045, y - 0.025, TZ), V(x + a + 0.045, y + 0.08, TZ + 1.78), 0.01)
    q.box(V(x - 0.53, y - 0.025, TZ + 1.68), V(x + 0.53, y + 0.08, TZ + 1.76), 0.01).box(V(x - 0.53, y - 0.025, TZ + 0.26), V(x + 0.53, y + 0.08, TZ + 0.34), 0.01).box(V(x - 0.5, y + 0.04, TZ + 0.9), V(x + 0.5, y + 0.075, TZ + 1.2), 0.01)
    deco(p, 'wood_b', q)
    q = Shape()
    for z, r, n in ((1.45, 0.13, 1), (1.17, 0.09, 2), (0.95, 0.065, 3), (0.77, 0.048, 4), (0.62, 0.033, 6), (0.5, 0.02, 9)):
        for k in range(n):
            o = V(x + (k - (n - 1) / 2) * r * 2.7, y - 0.004, TZ + z)
            for w in (0.35, 1.0, PI - 0.35, PI - 1.0, PI / 2):
                v = V(math.cos(w), 0, math.sin(w))
                K.leaf(q, o + v * r * 0.75 - Z * r * 0.4, v * r * 0.62, V(-v.z, 0, v.x) * r * 0.22)
    decal(deco(p, 'leaf_c', q))
    q = Shape()
    q.cyl(V(x, y + 0.075, TZ + 1.05), 0.17, 0.03, axis=Y, seg=20)
    deco(p, 'wood', q)
    q = Shape()
    for z in (1.44, 0.6):
        q.blob(V(x, y + 0.05, TZ + z - 0.06), (0.11, 0.008, 0.085), seg=16, rings=6)
        for a, b in ((-0.12, 0.03), (-0.045, 0.085), (0.045, 0.085), (0.12, 0.03)):
            q.blob(V(x + a, y + 0.05, TZ + z + b), (0.035, 0.008, 0.045), seg=10, rings=5)
    decal(deco(p, 'cloth', q))
    scr(p, V(x, y + 0.092, TZ + 1.05), Y, True)
    # ----- its own calf, that wants a scarf as well
    x, y, t = -2.7, -0.75, 62
    g = at_(V(x, y, TZ), t)

    def calf(q):
        K.blend(q, [(V(0, 0.05, 0.72), (0.17, 0.28, 0.18)), (V(0, -0.18, 0.8), (0.13, 0.13, 0.15))], 0.03)
        for a in (-0.1, 0.1):
            for b in (-0.17, 0.24):
                q.tube([V(a, b, 0.62), V(a * 1.05, b, 0.36), V(a * 1.05, b - 0.01, 0.08)], [0.075, 0.05, 0.045], seg=10)
        q.tube([V(0, 0.32, 0.78), V(0, 0.4, 0.66), V(0, 0.41, 0.5)], [0.025, 0.018, 0.012], seg=6)
    p, d = thing('calf', 'coat', V(x, y, TZ), (0.2, 0.34), 0.98, calf, turf_at(x, y), turn=t, at=(0, 0.35, 0.72), n=Y)
    d('hoof', lambda q: [q.cyl(V(a * 1.05, b - 0.01, 0.045), 0.055, 0.09, seg=12, bev=0.012) for a in (-0.1, 0.1) for b in (-0.17, 0.24)])
    d('spot', lambda q: q.cyl(V(0, 0.33, 0.72), 0.15, 0.05, axis=Y, seg=9))
    d('spot', lambda q: [q.blob(V(s * 0.152, a, b), (0.022, 0.055, 0.05), seg=7, rings=5) for s in (-1, 1) for a, b in ((-0.02, 0.8), (0.12, 0.76), (0.05, 0.66), (0.2, 0.66), (-0.1, 0.68))])
    c = g @ V(0, -0.17, 0.987)
    nk, d = thing('calf_head', 'coat', c, (0.17, 0.17), 1.12, lambda q: q.tube([V(0, 0, 0.0), V(0, -0.02, 0.3), V(0, -0.05, 0.62)], [0.13, 0.095, 0.085], seg=14).blob(V(0, -0.09, 0.72), (0.115, 0.14, 0.11), seg=16, rings=10), p, turn=t - 20)
    d('muzzle', lambda q: q.blob(V(0, -0.24, 0.685), (0.075, 0.1, 0.065), seg=14, rings=9))
    d('horn', lambda q: [q.tube([V(k * 0.05, -0.05, 0.8), V(k * 0.06, -0.03, 0.92)], [0.022, 0.018], seg=7).blob(V(k * 0.06, -0.03, 0.94), (0.035,) * 3, seg=9, rings=6) for k in (-1, 1)] + [q.blob(V(k * 0.03, -0.33, 0.71), (0.01,) * 3, seg=6, rings=4) for k in (-1, 1)])
    d('coat', lambda q: [q.blob(V(k * 0.17, -0.02, 0.77), (0.085, 0.02, 0.04), seg=10, rings=6) for k in (-1, 1)])
    d('white', lambda q: [q.blob(V(k * 0.085, -0.155, 0.76), (0.035, 0.035, 0.038), seg=10, rings=7) for k in (-1, 1)])
    d('black', lambda q: [q.blob(V(k * 0.1, -0.178, 0.76), (0.02, 0.02, 0.025), seg=8, rings=6) for k in (-1, 1)])
    d('spot', lambda q: [q.blob(V(s * 0.085, a, b), (0.022, 0.04, 0.045), seg=7, rings=5) for s in (-1, 1) for a, b in ((0.0, 0.13), (-0.03, 0.42), (0.02, 0.28))])
    def crown(q):                                 # for being brave
        n = 9
        for k in range(n):
            a, b, m = (2 * PI * (k + t) / n for t in (0, 1, 0.5))
            at = lambda t, z, r: V(r * math.cos(t), r * math.sin(t), z)  # noqa: E731
            q.prism([at(a, 0.88, 0.15), at(b, 0.88, 0.15), at(b, 1.0, 0.17), at(m, 1.13, 0.19), at(a, 1.0, 0.17)], at(m, 0, 0.014))
        q.cyl(V(0, 0, 1.06), 0.145, 0.05, seg=18, bev=0.012)
    d('honey', crown)
    return nk


def landscape():
    # ----- an umbrella acacia; something has eaten the lowest branches
    x, y = -2.35, 1.65
    top = V(x + 0.1, y, 5.55)
    f = Fine()
    f.px.cyl(V(x, y, (TZ + 3.4) / 2), 0.2, 3.4 - TZ, seg=12)
    f.px.box(V(x - 0.1, y - 0.18, 3.3), V(x + 0.29, y + 0.18, top.z), 0)
    f.px.box(V(x - 1.13, y - 0.18, 4.95), V(x - 0.05, y + 0.18, 5.2), 0)
    f.px.box(V(x + 0.2, y + 0.25, 4.4), V(x + 0.6, y + 0.61, 4.6), 0)
    f.look(lambda q: q.tube([V(x - 0.02, y, TZ), V(x + 0.02, y, TZ + 0.3), V(x - 0.06, y, 2.6), V(x + 0.08, y, 3.7), V(x + 0.04, y, 4.7), top], [0.27, 0.19, 0.155, 0.145, 0.11, 0.14], seg=14).tube([V(x + 0.06, y, 3.8), V(x - 0.4, y + 0.02, 4.5), V(x - 0.95, y, 5.18)], [0.1, 0.08, 0.13], seg=10).tube([V(x + 0.04, y, 3.7), V(x + 0.3, y + 0.3, 4.15), V(x + 0.4, y + 0.43, 4.58)], [0.08, 0.06, 0.1], seg=9))
    p = part('trunk', 'bark', f)
    q = Shape()
    for k in range(26):
        a, z = RND.uniform(0, 6.28), RND.uniform(TZ + 0.2, 3.5)
        r = 0.165
        q.box(V(-0.012, -0.01, -0.12), V(0.012, 0.012, 0.12), 0.004, Matrix.Translation(V(x - 0.02 + r * math.cos(a), y + r * math.sin(a), z)) @ Matrix.Rotation(a + PI / 2, 4, 'Z'))
    deco(p, 'bark_b', q)
    # how tall are you?
    q = Shape().box(V(x + 0.16, y - 0.26, TZ), V(x + 0.3, y - 0.22, TZ + 3.3), 0.006)
    deco(p, 'wood', q)
    q = Shape()
    for k in range(1, 17):
        q.box(V(x + 0.16, y - 0.268, TZ + 0.2 * k - 0.008), V(x + (0.3 if k % 5 == 0 else 0.22), y - 0.258, TZ + 0.2 * k + 0.008), 0)
    decal(deco(p, 'red', q))
    anchor(turf_at(x, y), V(x, y, U1), Z)
    boss(p, 'bark_b', V(x - 0.24, y, 2.4), -X, 0.155, 0.12)
    scr(p, V(x - 0.243, y, 2.4), -X, True)
    for o, r, h, seed in ((top, 1.0, 0.5, 1), (V(x - 0.95, y, 5.2), 0.55, 0.34, 2), (V(x + 0.4, y + 0.43, 4.6), 0.46, 0.3, 3)):
        o = o + Z * 0.0
        anchor(p, o, Z)
        c = o + Z * 0.007
        rx = r
        f = Fine()
        f.px.cyl(c + Z * h / 2, r * 0.82, h, seg=16)
        balls = [(c + V(rx * 0.0, 0, h * 0.5), (r * 0.66, r * 0.66, h * 0.42))] + [(c + V(rx * 0.52 * math.cos(a), rx * 0.52 * math.sin(a), h * 0.42), (r * 0.42, r * 0.42, h * 0.33)) for a in span(0.3 * seed, 0.3 * seed + 2 * PI, 6)[:-1]]
        f.look(lambda q: [q.blob(a, b, seg=14, rings=8) for a, b in balls])  # noqa: B023
        t = part('crown_of_leaves', 'leaf_c', f)
        q = [Shape(), Shape(), Shape()]
        K.foliage(q, balls, round(400 * r), 0.085, random.Random(seed), (0.4, 0.4, 0.2), 0.1)
        for m, w in zip(('leaf', 'leaf_b', 'leaf_c'), q):
            deco(t, m, w)
        deco(t, 'leaf_b', Shape().cyl(c + Z * (h - 0.02), 0.17, 0.05, seg=16, bev=0.015))
        scr(t, c + Z * (h + 0.007), Z, True)
    # weavers' nest
    # ----- a hippo with a temperature, in the tub
    x, y = 2.45, 1.65
    p, d = stand('tub', 'zinc', x, y, (0.62, 0.45), 0.5, lambda q: loft(q, [[V(0.62 * k * math.cos(a), 0.45 * k * math.sin(a), z) for a in span(0, 2 * PI, 40)[:-1]] for z, k in ((0.0, 0.84), (0.42, 0.98), (0.46, 1.03), (0.5, 1.03), (0.5, 0.97), (0.44, 0.95))], True), turn=-22, at=(0.63, 0, 0.24), n=X)
    d('zinc', lambda q: q.cyl(V(0.58, 0, 0.24), 0.16, 0.09, axis=X, seg=20, bev=0.01))
    d('water', lambda q: q.cyl(V(0, 0, 0.42), 0.4, 0.02, seg=30) and None)
    d('white', lambda q: [q.blob(V(0.52 * math.cos(a) * r, 0.36 * math.sin(a) * r, 0.47), (s, s, s * 0.8), seg=9, rings=6) for a, r, s in ((0.2, 1, 0.09), (0.7, 1, 0.07), (1.4, 1, 0.08), (2.3, 1, 0.09), (3.0, 1, 0.1), (3.6, 1, 0.07), (4.3, 1, 0.09), (5.0, 1, 0.08), (5.6, 1, 0.1), (6.0, 0.9, 0.06))])
    # ... the hippo sits in it
    c = V(x, y, TZ + 0.507)
    h, d = thing('hippo', 'hippo', c, (0.36, 0.33), 0.82, lambda q: K.blend(q, [(V(0, 0.08, 0.2), (0.36, 0.3, 0.27)), (V(0, 0.0, 0.5), (0.22, 0.2, 0.19)), (V(0, -0.2, 0.42), (0.23, 0.17, 0.15))], 0.045), p, turn=-22 + 34)
    d('hippo', lambda q: [q.blob(V(k * 0.2, 0.02, 0.68), (0.045, 0.03, 0.05), seg=9, rings=6) for k in (-1, 1)] + [q.blob(V(k * 0.11, -0.13, 0.64), (0.065, 0.06, 0.06), seg=10, rings=7) for k in (-1, 1)])
    d('hippo_b', lambda q: [q.blob(V(0, -0.27, 0.35), (0.19, 0.12, 0.07), seg=14, rings=8)] + [q.blob(V(k * 0.2, 0.0, 0.68), (0.028, 0.02, 0.034), seg=8, rings=5) for k in (-1, 1)])
    d('black', lambda q: [q.blob(V(k * 0.12, -0.185, 0.655), (0.022,) * 3, seg=8, rings=5) for k in (-1, 1)] + [q.blob(V(k * 0.09, -0.35, 0.49), (0.022, 0.016, 0.016), seg=7, rings=5) for k in (-1, 1)])
    d('white', lambda q: q.tube([V(0.1, -0.36, 0.38), V(0.22, -0.56, 0.47)], [0.018, 0.018], seg=8).box(V(-0.17, -0.12, 0.7), V(0.17, 0.15, 0.735), 0.012))
    d('red', lambda q: q.blob(V(0.225, -0.57, 0.473), (0.032,) * 3, seg=9, rings=6))
    d('cloth', lambda q: q.cyl(V(0, 0.02, 0.77), 0.158, 0.1, seg=20, bev=0.03))         # an ice bag
    # ----- a termite mound
    x, y = 1.05, 2.3
    p, d = stand('mound', 'mound', x, y, (0.27, 0.25), 1.05, lambda q: K.blend(q, [(V(0, 0, 0.25), (0.27, 0.25, 0.3)), (V(0.03, 0, 0.62), (0.17, 0.16, 0.3)), (V(-0.18, 0.05, 0.42), (0.1, 0.1, 0.22)), (V(0.2, -0.05, 0.4), (0.09, 0.09, 0.2))], 0.04), at=(0, 0.262, 0.62), n=Y)
    d('mound_b', lambda q: [q.blob(V(a, b, c_), (0.035, 0.025, 0.04), seg=8, rings=5) for a, b, c_ in ((0.03, -0.16, 0.7), (-0.12, -0.2, 0.42), (0.1, -0.235, 0.3), (0.05, -0.12, 0.86))] + [q.cyl(V(0, 0.2, 0.62), 0.16, 0.12, axis=Y, seg=18, bev=0.02)])
    # ----- the zebra has come out in spots
    x, y, t = 2.8, 0.3, -52
    zb, d = thing('zebra', 'white', V(x, y, TZ), (0.2, 0.36), 0.98, lambda q: K.blend(q, [(V(0, 0.06, 0.7), (0.18, 0.31, 0.19)), (V(0, -0.2, 0.76), (0.14, 0.14, 0.17))], 0.03) and [q.tube([V(a, b, 0.62), V(a * 1.05, b, 0.34), V(a * 1.05, b - 0.01, 0.06)], [0.08, 0.052, 0.05], seg=10) for a in (-0.1, 0.1) for b in (-0.18, 0.27)], turf_at(x, y), turn=t, at=(0, 0.372, 0.7), n=Y)
    d('black', lambda q: [q.cyl(V(a * 1.05, b - 0.01, 0.045), 0.058, 0.09, seg=12, bev=0.012) for a in (-0.1, 0.1) for b in (-0.18, 0.27)] + [q.cyl(V(0, 0.35, 0.7), 0.15, 0.05, axis=Y, seg=20, bev=0.01), q.tube([V(0, 0.34, 0.88), V(0, 0.45, 0.84), V(0, 0.47, 0.5)], [0.02, 0.018, 0.04], seg=6)])
    d('black', lambda q: [K.torus(q, V(a * 1.05, b, z), 0.056 + 0.01 * (z > 0.4), 0.013, seg=14, ring=5) for a in (-0.1, 0.1) for b in (-0.18, 0.27) for z in (0.2, 0.31, 0.42)])
    d('red', lambda q: [q.blob(V(k * 0.18 * math.cos(b), a, 0.7 + 0.18 * math.sin(b)), (0.028, 0.04, 0.036), seg=9, rings=6) for k in (-1, 1) for a, b in ((-0.05, 0.4), (0.08, -0.2), (0.17, 0.5), (0.24, -0.1), (0.05, 0.8), (-0.12, -0.15))])
    c = at_(V(x, y, TZ), t) @ V(0, -0.19, 0.987)
    h, d = thing('zebra_head', 'white', c, (0.18, 0.2), 0.8, lambda q: q.tube([V(0, 0.02, -0.02), V(0, -0.02, 0.2), V(0, -0.07, 0.4)], [0.14, 0.11, 0.095], seg=14).blob(V(0, -0.1, 0.5), (0.105, 0.14, 0.11), seg=16, rings=10).blob(V(0, -0.26, 0.43), (0.075, 0.12, 0.075), seg=14, rings=9), zb, turn=t + 30)
    d('black', lambda q: [K.torus(q, V(0, -0.02 - 0.05 * z, z), 0.122 - 0.055 * z, 0.014, axis=V(0, -0.2, 1), seg=18, ring=5) for z in (0.06, 0.16, 0.26, 0.36)] + [q.blob(V(0, -0.33, 0.41), (0.062, 0.055, 0.055), seg=12, rings=8)] + [q.blob(V(k * 0.092, -0.17, 0.53), (0.02, 0.022, 0.026), seg=8, rings=6) for k in (-1, 1)] + [q.box(V(-0.015, 0.03 + 0.0 * k, 0.1 + 0.09 * k), V(0.015, 0.16 - 0.02 * k, 0.18 + 0.09 * k), 0.006) for k in range(5)])
    d('white', lambda q: [q.blob(V(k * 0.085, -0.03, 0.63), (0.03, 0.02, 0.07), seg=9, rings=6) for k in (-1, 1)])
    d('red', lambda q: [q.blob(V(k * 0.09, -0.24, 0.47), (0.02, 0.025, 0.022), seg=8, rings=5) for k in (-1, 1)])
    d('cloth', lambda q: q.cyl(V(0, 0, 0.72), 0.16, 0.12, seg=20, bev=0.04).cyl(V(0, 0, 0.785), 0.04, 0.03, seg=10))         # an ice bag
    # ----- a rock to sit on, and the medicine chest
    p, d = stand('rock', 'rock', -3.05, 0.55, (0.3, 0.26), 0.42, lambda q: K.blend(q, [(V(0, 0, 0.14), (0.3, 0.26, 0.2)), (V(-0.08, 0.05, 0.26), (0.17, 0.17, 0.14))], 0.04), turn=20)
    d('rock_b', lambda q: q.cyl(V(0, 0, 0.36), 0.17, 0.12, seg=9, bev=0.03))
    p, d = stand('medicine_chest', 'white', 0.05, 1.35, (0.3, 0.22), 0.62, lambda q: q.box(V(-0.3, -0.21, 0.04), V(0.3, 0.21, 0.6), 0.02), turn=-8)
    d('cloth', lambda q: [q.box(V(-0.27, -0.225, 0.08 + 0.17 * k), V(0.27, -0.2, 0.22 + 0.17 * k), 0.006) for k in range(3)])
    d('brass', lambda q: [q.blob(V(0, -0.235, 0.15 + 0.17 * k), (0.022,) * 3, seg=8, rings=5) for k in range(3)] + [q.cyl(V(0, 0, 0.605), 0.158, 0.03, seg=20)])


# ===================================================================== under the ground =====================================================================
def den(s, name, m, c, hx, z, look, turn=0.0, h=0.52):
    """Someone in a burrow, drawn around c. The screw is in front, z high; the hidden one is at the back, out of its way."""
    c2 = at_(c, turn) @ V(0, 0.12, 0)
    back = Matrix.Translation(V(0, -0.12, 0))
    p, d = thing(name, m, c2, (hx, 0.302), h, lambda q: place_into(q, look, back), None, turn=turn, at=(0, -0.305, z), n=-Y)
    anchor(s, at_(c2, turn) @ V(0, 0.12, 0) - Z * 0.007, Z)
    return lambda m2, fn, paint=False: d(m2, lambda q: place_into(q, fn, back), paint)


def below():
    y = GY0 + 0.24
    # ----- the meerkats play doctor
    s, _ = SOIL[0, 0]
    x0, zf = GX0 + MEERKATS[0], MEERKATS[2] + 0.007
    kat = lambda q: K.blend(q, [(V(0, 0.03, 0.14), (0.1, 0.1, 0.14)), (V(0, 0.0, 0.3), (0.068, 0.065, 0.09)), (V(0, -0.02, 0.44), (0.078, 0.078, 0.07)), (V(0, -0.09, 0.42), (0.034, 0.045, 0.027))], 0.025)  # noqa: E731
    for x, t, m, st in ((x0 + 0.45, 16, 'white', True), (x0 + 2.1, -16, 'red', False)):
        d = den(s, 'pup', 'meerkat', V(x, y, zf), 0.18, 0.17, kat, t)
        d('horn', lambda q: [q.blob(V(k * 0.04, -0.075, 0.46), (0.027, 0.024, 0.024), seg=8, rings=5) for k in (-1, 1)] + [q.blob(V(0, -0.135, 0.43), (0.014,) * 3, seg=6, rings=4)])
        d('white', lambda q: [q.blob(V(k * 0.04, -0.095, 0.465), (0.009,) * 3, seg=5, rings=4) for k in (-1, 1)])
        d(m, lambda q: q.cyl(V(0, -0.11, 0.17), 0.14, 0.09, axis=Y, seg=20, bev=0.012))
        if st:
            d('cloth', lambda q: K.torus(q, V(0, -0.02, 0.5), 0.075, 0.012, seg=16, ring=5))
            d('steel', lambda q: q.cyl(V(0, -0.1, 0.515), 0.032, 0.012, axis=Y, seg=12))
    d = den(s, 'patient', 'cloth', V(x0 + 1.27, y, zf), 0.36, 0.175, lambda q: q.box(V(-0.38, -0.13, 0.12), V(0.38, 0.2, 0.22), 0.04), 0)
    d('wood', lambda q: [q.box(V(a - 0.03, -0.12, 0), V(a + 0.03, 0.2, 0.16), 0.01) for a in (-0.36, 0.36)] + [q.box(V(-0.41, -0.14, 0.0), V(-0.36, 0.21, 0.36), 0.012)])
    d('white', lambda q: q.box(V(-0.35, -0.1, 0.2), V(-0.14, 0.17, 0.27), 0.03).cyl(V(0, -0.14, 0.175), 0.14, 0.05, axis=Y, seg=20, bev=0.01))
    d('meerkat', lambda q: K.blend(q, [(V(-0.23, 0.03, 0.33), (0.08, 0.08, 0.07)), (V(-0.23, -0.05, 0.32), (0.035, 0.045, 0.03))], 0.02))
    d('horn', lambda q: [q.blob(V(-0.23 + k * 0.04, -0.03, 0.355), (0.027, 0.024, 0.01), seg=8, rings=5) for k in (-1, 1)])
    d('wool', lambda q: K.blend(q, [(V(0.08, 0.03, 0.22), (0.24, 0.15, 0.08))], 0.03))
    # ----- the aardvark has the night shift
    s, _ = SOIL[1, 0]
    x0, zf = SX + e_ + SLEEPER[0], SLEEPER[2] + 0.007
    d = den(s, 'aardvark', 'anteater', V(x0 + 0.8, y, zf), 0.5, 0.17, lambda q: K.blend(q, [(V(0.1, 0.05, 0.2), (0.38, 0.19, 0.2)), (V(-0.33, 0.0, 0.15), (0.16, 0.13, 0.12)), (V(-0.52, -0.04, 0.1), (0.14, 0.07, 0.06))], 0.04).tube([V(0.42, 0.08, 0.14), V(0.62, 0.05, 0.07), V(0.78, -0.02, 0.06)], [0.09, 0.06, 0.02], seg=9))
    d('ear', lambda q: [q.blob(V(-0.27 + 0.05 * k, 0.03 + 0.06 * k, 0.32), (0.028, 0.02, 0.11), seg=9, rings=6) for k in (-1, 1)])
    d('cloth', lambda q: q.blob(V(0.08, 0.0, 0.24), (0.27, 0.2, 0.17), seg=20, rings=10).cyl(V(0, -0.13, 0.17), 0.145, 0.08, axis=Y, seg=20, bev=0.012))
    d('horn', lambda q: q.tube([V(-0.36, -0.13, 0.2), V(-0.385, -0.135, 0.185), V(-0.41, -0.13, 0.2)], [0.007] * 3, seg=5).blob(V(-0.655, -0.05, 0.1), (0.02, 0.04, 0.035), seg=7, rings=5))
    d = den(s, 'night_table', 'wood', V(x0 + 1.8, y, zf), 0.18, 0.17, lambda q: q.box(V(-0.17, -0.12, 0.0), V(0.17, 0.15, 0.3), 0.012), -6)
    d('wood_b', lambda q: q.cyl(V(0, -0.13, 0.17), 0.135, 0.05, axis=Y, seg=20, bev=0.01))
    d('red', lambda q: q.cyl(V(-0.04, 0, 0.39), 0.085, 0.06, axis=Y, seg=18, bev=0.012).blob(V(-0.1, 0, 0.47), (0.03,) * 3, seg=8, rings=5).blob(V(0.02, 0, 0.47), (0.03,) * 3, seg=8, rings=5))
    d('white', lambda q: q.cyl(V(-0.04, -0.031, 0.39), 0.068, 0.006, axis=Y, seg=16))
    d('black', lambda q: q.box(V(-0.045, -0.038, 0.385), V(-0.035, -0.034, 0.44), 0).box(V(-0.045, -0.038, 0.385), V(0.0, -0.034, 0.395), 0))
    # ----- the ancestor, before the neck
    s, bw = SOIL[1, 1]
    ym, zf = SY + e_ + (ANCESTOR[0] + ANCESTOR[1]) / 2, ANCESTOR[2] + 0.007

    def fossil(q):
        q.tube([V(-0.42, 0.05, 0.37), V(-0.1, 0.05, 0.43), V(0.25, 0.05, 0.42), V(0.38, 0.05, 0.47)], [0.03, 0.036, 0.036, 0.032], seg=8)
        for k in range(6):
            x = -0.2 + 0.085 * k
            q.tube([V(x, 0.05, 0.42), V(x + 0.01, -0.07, 0.36), V(x + 0.02, -0.05, 0.24)], [0.016, 0.016, 0.01], seg=6)
        for x in (-0.36, 0.26):
            for k in (-1, 1):
                q.tube([V(x, 0.05 + 0.05 * k, 0.4), V(x + 0.05 * k, 0.05 + 0.07 * k, 0.2), V(x + 0.02 * k, 0.05 + 0.07 * k, 0.02)], [0.03, 0.022, 0.03], seg=7)
        q.tube([V(-0.42, 0.05, 0.37), V(-0.52, 0.05, 0.28), V(-0.55, 0.05, 0.14)], [0.026, 0.018, 0.008], seg=6)
        K.blend(q, [(V(0.45, 0.04, 0.5), (0.075, 0.055, 0.06)), (V(0.56, 0.03, 0.47), (0.07, 0.035, 0.035))], 0.018)
        for k in (-1, 1):
            q.tube([V(0.42, 0.04 + 0.03 * k, 0.55), V(0.41, 0.04 + 0.04 * k, 0.61)], [0.014, 0.018], seg=6)
    d = den(s, 'ancestor', 'bone', V(GX1 - 0.27, ym - 0.36, zf), 0.45, 0.2, fossil, 90)
    d('rock', lambda q: q.box(V(-0.5, -0.12, 0.0), V(0.5, 0.25, 0.035), 0.012).cyl(V(0.02, -0.12, 0.2), 0.15, 0.08, axis=Y, seg=11, bev=0.02).box(V(-0.05, -0.13, 0.0), V(0.09, -0.05, 0.12), 0.01))
    d2 = den(s, 'ammonite', 'rock_b', V(GX1 - 0.27, ym + 0.53, zf), 0.18, 0.2, lambda q: q.cyl(V(0, 0.02, 0.2), 0.2, 0.1, axis=Y, seg=26, bev=0.03), 90)
    d2('bone_b', lambda q: q.tube([V(r_ * math.cos(a), -0.045, 0.2 + r_ * math.sin(a)) for a, r_ in ((k * 0.45, 0.165 - 0.0052 * k) for k in range(26))], [0.03 - 0.0009 * k for k in range(26)], seg=6))
    d2('bone', lambda q: q.cyl(V(0, -0.12, 0.2), 0.13, 0.08, axis=Y, seg=18, bev=0.02).cyl(V(0, -0.05, 0.2), 0.05, 0.12, axis=Y, seg=10))
    d('black', lambda q: q.blob(V(0.465, -0.012, 0.51), (0.016, 0.008, 0.016), seg=7, rings=4))


ground()
LEGS = legs()
body(LEGS)
chest()
SCARF, RING = neck()
ribbon(SCARF, RING)
xray()
head()
staff()
sheep()
waiting_room()
landscape()
below()
B.join()
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.3, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20)
B.save(ROOT, 'giraffe')
