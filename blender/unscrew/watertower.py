"""The water tower for Unscrew's realism mode. It takes the place of the 3D view's water tower (genWaterTower): a wooden tank on
steel legs beside a railway line in the desert, Silver Creek, where steam engines used to stop for water.

Nothing is static: sand, clay and rock come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/watertower.blend and exports games/unscrew/real/watertower.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/watertower.py   (docs/UNSCREW-BLENDER.md)

What's inside: under the roof somebody is having a swim in the drinking water, with goldfish. In the pump house stand the engine with
its flywheel and the pump. Under the sand lies the water main, and the bones of something much older.

No deadlocks, because every screw points up, outwards from the tower, or down where nothing is below it:
  * roof > rafters > swimmer > water > tank floor > platform > beams > legs > footings > sand > pipe and clay > rock;
  * the ladder is on the left and the pump house on the right. The pump house has no screws facing the tower, and its roof slopes to
    the front and the back;
  * what stands on the track or the sand only has screws on top, or facing away from the tower.
"""
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, bolts, frame  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1887)
D2R = math.pi / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow
B = K.Build({
    'sand': ('#e3b878', 0.95), 'clay': ('#b8694a', 0.95), 'clay_b': ('#9c5239', 0.95), 'rock': ('#8d5a4a', 0.95), 'rock_b': ('#a87660', 0.95), 'rock_c': ('#6f4438', 0.95),
    'bone': ('#efe4c9', 0.85), 'pebble': ('#a08c7a', 0.95), 'grass': ('#b9a856', 0.95), 'cactus': ('#5d8f4e', 0.85), 'cactus_b': ('#86b06a', 0.85), 'flower': ('#e8567a', 0.7),
    'steel': ('#9a3f30', 0.5, 0.25), 'steel_b': ('#7e3126', 0.55, 0.25), 'rust': ('#8a5a3c', 0.85, 0.1), 'iron': ('#3b3f47', 0.55, 0.45), 'pipe': ('#5f7f86', 0.45, 0.4), 'zinc': ('#a7afb5', 0.45, 0.5), 'brass': ('#d8a53f', 0.35, 0.6),
    'stave': ('#b07a4a', 0.85), 'stave_b': ('#8f5f38', 0.85), 'hoop': ('#4a4d54', 0.5, 0.45), 'shingle': ('#7c5a44', 0.9), 'shingle_b': ('#96705a', 0.9), 'shingle_c': ('#67493a', 0.9),
    'plank': ('#c69a66', 0.85), 'wood': ('#a9794a', 0.85), 'wood_b': ('#7a5333', 0.85), 'concrete': ('#c2b8a6', 0.9), 'ballast': ('#93877b', 0.95), 'sleeper': ('#5d4636', 0.95), 'rail': ('#8c7c74', 0.35, 0.6),
    'sign': ('#27566b', 0.55), 'cream': ('#f6ecd3', 0.6), 'house': ('#e9d8b0', 0.7), 'trim': ('#27566b', 0.55), 'tin': ('#b3a79a', 0.5, 0.35), 'glass': ('#27404f', 0.1, 0.3),
    'water': ('#3f9fc0', 0.1, 0.05), 'water_b': ('#9fdcea', 0.14), 'fish': ('#f58a2c', 0.5), 'ring_a': ('#f2474a', 0.35), 'ball_b': ('#f7cb3b', 0.4), 'skin': ('#e3ab84', 0.7),
    'cart': ('#e0a52e', 0.5), 'engine': ('#2f7a57', 0.4, 0.1), 'horse': ('#8a5534', 0.85), 'mane': ('#3a2820', 0.9), 'saddle': ('#b5432f', 0.7), 'coat': ('#34507a', 0.85), 'black': ('#23242a', 0.55), 'white': ('#fbf8ef', 0.6),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
BEV = 0.016

# ===================================================================== the plan =====================================================================
# -y is the front, where the railway runs along x. The tower stands at C, its ladder on the left, the pump house on the right.
C = V(-0.35, 0.55, 0)
GX, GY = 3.5, 3.3               # half the size of the slice of desert
G0, G1, G2, GT = 0.25, 0.62, 0.96, 1.2   # underside of the rock, its top, the top of the clay, the top of the sand
TY = -2.36                      # the middle of the track
F1 = GT + 0.34                  # top of the footings
ZJ, ZL = 3.3, 4.72              # where the legs are joined, and their tops
ZP, ZD = 5.068, 5.21            # the platform's underside and top
TR = 1.58                       # the tank's radius
TB, TT = 5.222, 7.1             # the staves' foot and top
T8 = math.tan(math.pi / 8)


def side(k):
    a = (-90 + 45 * k) * D2R
    return V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)


def spread(z):
    """How far the middle of a leg is from the tower's axis, along x and along y: the legs lean in."""
    return 1.42 + (1.08 - 1.42) * (z - F1) / (ZL - F1)


SL = (1.42 - 1.08) / (ZL - F1)
LW = 0.13                       # half a leg's width


def face(k, a, z, d=0.0):
    """The leaning plane through the outsides of two legs; k = 0 front, 2 right, 4 back, 6 left. a to the side, d outwards."""
    n, t = side(k)
    return C + n * (spread(z) + LW) + t * a + Z * z + fnrm(k) * d


def fnrm(k):
    n, _ = side(k)
    return (n + Z * SL).normalized()


def on_face(k, a, z, d=0.0):
    _, t = side(k)
    n = fnrm(k)
    return frame(face(k, a, z, d), t, n.cross(t), n)


def bx(x0, x1, y0, y1, z0, z1, step=0.4, sh=None, bev=0.0):
    return (sh or Fine()).box(V(x0, y0, z0), V(x1, y1, z1), bev, step=step)


def sb(sh, x0, x1, y0, y1, z0, z1, bev=0.0, fr=None):
    """A plain box for the look or for decoration, in the axes of fr."""
    return Shape.box(sh, V(x0, y0, z0), V(x1, y1, z1), bev, fr)


def decal(o):
    o['decal'] = 1
    return o


def text(d, m, s, fr, h, depth=0.012, fat=0.002, spacing=1.1):
    return deco(d, m, K.letters(Shape(), s, fr, h, depth, fat, spacing))


# ===================================================================== the desert =====================================================================
G = 0.006
SAND = {}
CLAY = {}
CH = 0.26                       # half the width of the trench for the water main


def layer(st, o, ex, ln, n, z0, z1, seed=0.0):
    """A wavy band in a cut face, painted on."""
    N = max(6, round(ln / 0.14))
    vs = []
    for k in range(N + 1):
        p = o + ex * (0.02 + (ln - 0.04) * k / N) + n * 0.004
        q = p.x * 1.3 + p.y + seed
        w = 0.022 * math.sin(q * 2.1) + 0.012 * math.sin(q * 5.3)
        vs.append((st.bm.verts.new(p + Z * (z0 + w)), st.bm.verts.new(p + Z * (z1 + w * 0.5 + 0.008 * math.sin(q * 9)))))
    for e, f in zip(vs, vs[1:]):
        st.bm.faces.new((e[0], f[0], f[1], e[1]))


def desert():
    for sx in (-1, 1):
        for s in (-1, 1):
            # rock
            x0, x1 = (-GX, -G / 2) if sx < 0 else (G / 2, GX)
            y0, y1 = (-GY, -G / 2) if s < 0 else (G / 2, GY)
            xm, ym = sx * GX / 2, s * GY / 2
            r = part('rock', 'rock', bx(x0, x1, y0, y1, G0, G1), bev=0.035)
            for m, z0, z1, sd in (('rock_b', 0.45, 0.53, 0.0), ('rock_c', 0.31, 0.37, 2.0)):
                st = Shape()
                layer(st, V(x0, s * GY, 0), X, x1 - x0, Y * s, z0, z1, sd)
                layer(st, V(sx * GX, y0, 0), Y, y1 - y0, X * sx, z0, z1, sd)
                decal(deco(r, m, st))
            for dx, mc in ((-0.8, 0), (0.8, 0.2)):
                scr(r, V(xm + dx, ym, G0), -Z, True, mc)
            scr(r, V(xm - 0.5, s * GY, 0.44), Y * s, True)
            scr(r, V(sx * GX, ym + 0.4, 0.44), X * sx, sx * s > 0, 0 if sx * s > 0 else 0.3)
            anchor(r, V(sx * 2.2, ym, G1), Z)
            # clay, with the trench between the left and the right half
            a, b = (-GX, C.x - CH) if sx < 0 else (C.x + CH, GX)
            c = part('clay', 'clay', bx(a, b, y0, y1, G1 + 0.008, G2), bev=0.02)
            CLAY[sx, s] = c
            st = Shape()
            layer(st, V(a, s * GY, 0), X, b - a, Y * s, 0.74, 0.81, 4)
            layer(st, V(sx * GX, y0, 0), Y, y1 - y0, X * sx, 0.74, 0.81, 4)
            decal(deco(c, 'clay_b', st))
            pb = Shape()
            for _ in range(5):
                z = RND.uniform(0.7, 0.9)
                if RND.random() < 0.5:
                    pb.blob(V(RND.uniform(a + 0.15, b - 0.15), s * GY, z), (RND.uniform(0.03, 0.07), 0.025, RND.uniform(0.02, 0.045)), seg=8, rings=5)
                else:
                    pb.blob(V(sx * GX, RND.uniform(y0 + 0.15, y1 - 0.15), z), (0.025, RND.uniform(0.03, 0.07), RND.uniform(0.02, 0.045)), seg=8, rings=5)
            deco(c, 'pebble', pb)
            anchor(c, V(sx * 2.6, ym - 0.2, G2), Z)
            scr(c, V(sx * GX, ym - 0.6, 0.795), X * sx, min_cx=0.2)
    # the water main in its trench
    for s in (-1, 1):
        y0, y1 = (-GY - 0.03, -G / 2) if s < 0 else (G / 2, GY + 0.03)
        f = Fine()
        c = V(C.x, 0, G1 + 0.177)
        f.px.cyl(c + Y * ((y0 + y1) / 2), 0.163, y1 - y0, axis=Y, seg=12)
        f.look(lambda q: q.cyl(c + Y * ((y0 + y1) / 2), 0.14, y1 - y0, axis=Y, seg=22))
        f.look(lambda q: [q.cyl(c + Y * y, 0.163, 0.09, axis=Y, seg=22, bev=0.01) for y in (y0 + 0.045, (y0 + y1) / 2, y1 - 0.045)])
        p = part('water_main', 'pipe', f)
        bl = Shape()
        for k in range(8):
            a = k * 45 * D2R
            bolts(bl, [c + V(math.cos(a) * 0.115, s * (GY + 0.03), math.sin(a) * 0.115)], Y * s, 0.018, 0.02)
        deco(p, 'iron', bl)
        scr(p, c + Y * s * (GY + 0.03), Y * s, True)
        anchor(p, V(C.x, s * 1.9, G1 + 0.34), Z)
    bones()
    xs = 0.95                   # the seams in the sand don't lie over those in the clay
    for i, (x0, x1) in enumerate(((-GX, xs - G / 2), (xs + G / 2, GX))):
        for s in (-1, 1):
            y0, y1 = (-GY, -G / 2) if s < 0 else (G / 2, GY)
            sand(i, s, x0, x1, y0, y1)


def dune(x, y):
    return GT - 0.008 + 0.007 * math.sin(x * 9 + 2.2 * math.sin(y * 1.3)) + 0.004 * math.sin(y * 3)


def sand(i, s, a, b, c, d):
    f = Fine()
    f.px.box(V(a, c, G2 + 0.008), V(b, d, GT), 0)

    def top(q):
        nx, ny = round((b - a) / 0.11), round((d - c) / 0.2)
        sx = -GX if i == 0 else GX
        vs = [[None] * (ny + 1) for _ in range(nx + 1)]
        for kx in range(nx + 1):
            for ky in range(ny + 1):
                x, y = a + (b - a) * kx / nx, c + (d - c) * ky / ny
                e = min(abs(x - sx), abs(y - s * GY))
                vs[kx][ky] = q.bm.verts.new(V(x, y, dune(x, y) - 0.05 * max(0, 1 - e / 0.12) ** 2))
        for kx in range(nx):
            for ky in range(ny):
                q.bm.faces.new((vs[kx][ky], vs[kx + 1][ky], vs[kx + 1][ky + 1], vs[kx][ky + 1])).smooth = True
        rim = [vs[k][0] for k in range(nx + 1)] + [vs[nx][k] for k in range(1, ny + 1)] + [vs[k][ny] for k in range(nx - 1, -1, -1)] + [vs[0][k] for k in range(ny - 1, 0, -1)]
        lo = [q.bm.verts.new(V(v.co.x, v.co.y, G2 + 0.008)) for v in rim]
        for k in range(len(rim)):
            j = (k + 1) % len(rim)
            q.bm.faces.new((rim[k], lo[k], lo[j], rim[j]))
        q.bm.faces.new(lo)
    f.look(top)
    t = part('sand', 'sand', f)
    SAND[i, s] = t
    sx = -1 if i == 0 else 1
    scr(t, V(sx * GX, s * (2.35 if s > 0 else 0.75), 1.08), X * sx, True)
    scr(t, V(-2.4 if i == 0 else 2.5, s * GY, 1.08), Y * s, min_cx=0.0 if s > 0 else 0.3)
    # pebbles and tufts of dry grass
    pb, gr = Shape(), Shape()
    for _ in range(16):
        x, y = RND.uniform(a + 0.15, b - 0.15), RND.uniform(c + 0.15, d - 0.15)
        if y < -1.5:
            continue
        r = RND.uniform(0.018, 0.05)
        pb.blob(V(x, y, dune(x, y) + r * 0.2), (r, r * RND.uniform(0.7, 1), r * 0.6), seg=7, rings=5)
    for _ in range(6):
        x, y = RND.uniform(a + 0.2, b - 0.2), RND.uniform(c + 0.2, d - 0.2)
        if y < -1.5 or (V(x, y, 0) - C).length < 1.2:
            continue
        for _ in range(9):
            h, an = RND.uniform(0.09, 0.2), RND.uniform(0, 6.28)
            p = V(x + RND.uniform(-0.05, 0.05), y + RND.uniform(-0.05, 0.05), GT - 0.02)
            w = V(-math.sin(an), math.cos(an), 0) * 0.01
            gr.bm.faces.new([gr.bm.verts.new(v) for v in (p - w, p + w, p + V(math.cos(an) * h * 0.55, math.sin(an) * h * 0.55, h))])
    deco(t, 'pebble', pb)
    if gr.bm.faces:
        decal(deco(t, 'grass', gr))


def bones():
    """A dinosaur in the clay on the right side of the cut: a long back, ribs, a skull and a leg."""
    c = CLAY[1, -1]
    o = V(1.72, -GY - 0.004, 0.77)
    P = lambda x, z, d=0.0: o + X * x + Z * z - Y * d  # noqa: E731
    sh = Shape()
    line = [(-0.78, -0.02), (-0.55, 0.05), (-0.3, 0.075), (0.0, 0.085), (0.25, 0.06), (0.5, 0.0), (0.8, -0.04), (1.1, 0.0)]
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        for t in (0.0, 0.33, 0.67):
            x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            r = 0.026 * (1 - max(0, x) * 0.55)
            sh.blob(P(x, z, 0.006), (r * 1.3, 0.022, r), seg=8, rings=5)
    for k in range(7):
        x = -0.42 + k * 0.1
        ln = 0.17 * (1 - abs(k - 3) * 0.12)
        sh.tube([P(x, 0.06, 0.006), P(x + 0.03, 0.06 - ln * 0.5, 0.016), P(x + 0.005, 0.06 - ln, 0.008)], [0.015, 0.014, 0.008], seg=5)
    sh.blob(P(-0.93, 0.0, 0.006), (0.13, 0.03, 0.06), seg=12, rings=7)
    sh.blob(P(-1.03, -0.02, 0.006), (0.08, 0.028, 0.035), seg=10, rings=6)
    sh.tube([P(0.3, 0.05, 0.01), P(0.36, -0.05, 0.014), P(0.28, -0.12, 0.01), P(0.36, -0.135, 0.01)], [0.018, 0.016, 0.013, 0.01], seg=6)
    deco(c, 'bone', sh)
    deco(c, 'black', Shape().cyl(P(-0.92, 0.014, 0.034), 0.017, 0.01, axis=Y, seg=10))


# ===================================================================== the railway =====================================================================
def railway():
    for i, (x0, x1) in enumerate(((-GX + 0.03, -G / 2), (G / 2, GX - 0.03))):
        f = Fine()
        y0, y1 = TY - 0.8, TY + 0.8
        z0, z1 = GT + 0.004, GT + 0.15
        f.px.prism([V(x0, y0, z0), V(x0, y1, z0), V(x0, y1 - 0.14, z1), V(x0, y0 + 0.14, z1)], X * (x1 - x0))
        f.look(lambda q: q.prism([V(x0, y0, z0), V(x0, y1, z0), V(x0, y1 - 0.14, z1 - 0.02), V(x0, y0 + 0.14, z1 - 0.02)], X * (x1 - x0)))
        b = part('ballast', 'ballast', f)
        st, sd = Shape(), Shape()
        for _ in range(560):
            y = RND.uniform(y0 + 0.02, y1 - 0.02)
            e = min(y - y0, y1 - y)
            z = z0 + min(1, e / 0.14) * (z1 - 0.02 - z0)
            r = RND.uniform(0.022, 0.042)
            q = RND.choice((st, st, sd))
            vs = bmesh.ops.create_icosphere(q.bm, subdivisions=1, radius=r)['verts']
            m = V(RND.uniform(x0 + 0.01, x1 - 0.01), y, z + 0.004)
            sc = V(1, RND.uniform(0.7, 1.1), RND.uniform(0.55, 0.8))
            for v in vs:
                v.co = m + V(v.co.x * sc.x, v.co.y * sc.y, v.co.z * sc.z)
            fs = {g for v in vs for g in v.link_faces}
            for g in fs:
                g.smooth = True
            bmesh.ops.delete(q.bm, geom=[g for g in fs if g.calc_center_median().z < m.z - 0.004], context='FACES')
        deco(b, 'ballast', st)
        deco(b, 'pebble', sd)
        anchor(b, V((x0 + x1) / 2, TY, z1), Z)
        t = Fine()
        t.px.box(V(x0, TY - 0.62, z1 + 0.006), V(x1, TY + 0.62, z1 + 0.155), 0)
        n = 6
        xs = [x0 + (x1 - x0) * (k + 0.5) / n for k in range(n)]
        t.look(lambda q: [q.box(V(x - 0.13, TY - 0.64, z1 - 0.02), V(x + 0.13, TY + 0.64, z1 + 0.095 - RND.uniform(0, 0.006)), 0.012) for x in xs])
        p = part('track', 'sleeper', t)
        rl, pl = Shape(), Shape()
        for s in (-1, 1):
            y = TY + s * 0.42
            zz = z1 + 0.095
            rl.prism([V(x0, y + a, zz + h) for a, h in ((-0.055, 0), (0.055, 0), (0.055, 0.02), (0.014, 0.035), (0.014, 0.105), (0.032, 0.115), (0.032, 0.15), (-0.032, 0.15), (-0.032, 0.115), (-0.014, 0.105), (-0.014, 0.035), (-0.055, 0.02))], X * (x1 - x0))
            for x in xs:
                sb(pl, x - 0.07, x + 0.07, y - 0.09, y + 0.09, zz - 0.004, zz + 0.012)
                for e in (-1, 1):
                    pl.cyl(V(x + 0.03 * e, y + 0.07 * e, zz + 0.022), 0.014, 0.03, seg=6)
        deco(p, 'rail', rl)
        deco(p, 'rust', pl)
        for k, mc in (((0, 0), (4, 0.2)) if i == 0 else ((1, 0), (5, 0.2))):
            scr(p, V(xs[k], TY, z1 + 0.1), Z, not mc, mc)
        anchor(SAND[i, -1], V(-1.9 if i == 0 else 2.1, TY + 0.1, GT), Z)
    # a handcar, waiting on the track
    c = V(-1.75, TY, GT + 0.15 + 0.245)
    f = Fine()
    f.px.box(c + V(-0.72, -0.5, 0.0), c + V(0.72, 0.5, 0.42), 0)
    f.look(lambda q: [q.box(c + V(-0.7 + k * 0.2, -0.5, 0.35), c + V(-0.7 + k * 0.2 + 0.19, 0.5, 0.42), 0.008) for k in range(7)])
    p = part('handcar', 'plank', f)
    fr = Shape()
    for s in (-1, 1):
        sb(fr, c.x - 0.7, c.x + 0.7, c.y + s * 0.3 - 0.04, c.y + s * 0.3 + 0.04, c.z + 0.22, c.z + 0.352, 0.01)
    deco(p, 'cart', fr)
    w = Shape()
    for x in (-0.44, 0.44):
        for s in (-1, 1):
            q = c + V(x, s * 0.42, 0.17)
            K.hoop(w, [(0.115, -0.035), (0.17, -0.035), (0.17, 0.03), (0.195, 0.032), (0.195, 0.045), (0.115, 0.045)], q, axis=Y * -s, seg=24)
            K.spokes(w, q, Y, 0.13, 6, 0.03, 0.03)
            w.cyl(q, 0.045, 0.1, axis=Y, seg=10)
        w.cyl(c + V(x, 0, 0.17), 0.025, 0.84, axis=Y, seg=8)
    deco(p, 'iron', w)
    anchor(p, c + V(0, 0, 0.42), Z)
    scr(p, c + V(0.5, 0.0, 0.42), Z)
    scr(p, c + V(-0.52, -0.2, 0.42), Z, min_cx=0.25)
    q = c + Z * 0.428
    f = Fine()
    f.px.box(q + V(-0.17, -0.19, 0), q + V(0.17, 0.19, 0.16), 0).box(q + V(-0.05, -0.08, 0.145), q + V(0.05, 0.08, 0.72), 0)

    def lever(s_):
        s_.box(q + V(-0.17, -0.19, 0), q + V(0.17, 0.19, 0.05), 0.01)
        for e in (-1, 1):
            for a in (-1, 1):
                bar(s_, q + V(a * 0.14, e * 0.13, 0.03), q + V(0, e * 0.06, 0.62), 0.035, side=Y)
    f.look(lever)
    lv = part('handcar_lever', 'cart', f)
    bm_ = Shape()
    a, b = q + V(-0.55, 0, 0.5), q + V(0.55, 0, 0.78)
    bar(bm_, a, b, 0.05, 0.07, side=Y)
    bm_.cyl(q + V(0, 0, 0.64), 0.035, 0.2, axis=Y, seg=10)
    deco(lv, 'iron', bm_)
    hd = Shape()
    for e in (a, b):
        hd.cyl(e, 0.026, 0.56, axis=Y, seg=10)
    deco(lv, 'wood_b', hd)
    scr(lv, q + V(0, 0, 0.72), Z, True)
    anchor(bpy.data.objects['track'], V(-1.75 + 0.12, TY, GT + 0.25), Z)


# ===================================================================== the steel =====================================================================
LEGS = {}
CORNERS = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def legs():
    for sx, sy in CORNERS:
        c = V(C.x + sx * 1.42, C.y + sy * 1.42, 0)
        f = part('footing', 'concrete', bx(c.x - 0.31, c.x + 0.31, c.y - 0.31, c.y + 0.31, GT + 0.004, F1), bev=0.03)
        anchor(SAND[0 if c.x < 0.95 else 1, -1 if c.y < 0 else 1], V(c.x - sx * 0.1, c.y - sy * 0.1, GT), Z)
        scr(f, V(c.x + sx * 0.31, c.y, GT + 0.17), X * sx, sx * sy > 0)
        scr(f, V(c.x, c.y + sy * 0.31, GT + 0.17), Y * sy, sx * sy < 0, 0 if sx * sy < 0 else 0.3)
        anchor(f, V(c.x, c.y, F1), Z)
        kx, ky = (2 if sx > 0 else 6), (4 if sy > 0 else 0)
        for up, (z0, z1) in enumerate(((F1 + 0.008, ZJ - 0.004), (ZJ + 0.004, ZL))):
            def ring(z, w):
                s = spread(z)
                return [V(C.x + sx * s + a * w, C.y + sy * s + b * w, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            lo = z0 + (0.132 if not up else 0)
            g = Fine()

            def hexa(q, z0_, z1_, w):
                a, b = [q.bm.verts.new(p) for p in ring(z0_, w)], [q.bm.verts.new(p) for p in ring(z1_, w)]
                q.bm.faces.new(a)
                q.bm.faces.new(b)
                for i in range(4):
                    q.bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
            hexa(g.px, lo, z1, LW)
            if not up:
                g.px.box(V(c.x - 0.23, c.y - 0.23, z0), V(c.x + 0.23, c.y + 0.23, z0 + 0.15), 0)

            def look(q):
                # a riveted box column: a core between four corner angles
                n = 7
                for i in range(n):
                    hexa(q, lo + (z1 - lo) * i / n, lo + (z1 - lo) * (i + 1) / n, LW - 0.016)
                for a in (-1, 1):
                    for b in (-1, 1):
                        p0, p1 = [V(C.x + sx * spread(z) + a * (LW - 0.032), C.y + sy * spread(z) + b * (LW - 0.032), z) for z in (lo, z1)]
                        bar(q, p0, p1, 0.064, 0.064, side=Y)
                if not up:
                    q.box(V(c.x - 0.23, c.y - 0.23, z0), V(c.x + 0.23, c.y + 0.23, z0 + 0.05), 0.008)
                    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        e = V(c.x, c.y, z0 + 0.04)
                        w = V(a, b, 0)
                        t = V(-b, a, 0) * 0.02
                        q.prism([e + w * 0.1 - t, e + w * 0.22 - t, e + w * 0.1 - t + Z * 0.28], t * 2)
            g.look(look)
            p = part('leg_' + ('upper' if up else 'lower'), 'steel', g)
            LEGS[sx, sy, up] = p
            rv = Shape()
            z = lo + 0.15
            zs = (2.0, 2.56) if not up else (3.66, 4.12)
            while z < z1 - 0.1:
                for k in (kx, ky):
                    a = {0: sx, 2: sy, 4: -sx, 6: -sy}[k] * spread(z)
                    if abs(z - zs[0]) > 0.24 or k != kx:
                        if abs(z - zs[1]) > 0.24 or k != ky:
                            bolts(rv, [face(k, a - 0.095, z, 0), face(k, a + 0.095, z, 0)], fnrm(k), 0.018, 0.016)
                z += 0.2
            if not up:
                bolts(rv, [V(c.x + a * 0.18, c.y + b * 0.18, z0 + 0.05) for a in (-1, 1) for b in (-1, 1)], Z, 0.03, 0.035)
            deco(p, 'steel_b', rv)
            for k, z, mc in ((kx, zs[0], 0), (ky, zs[1], 0.25)):
                a = {0: sx, 2: sy, 4: -sx, 6: -sy}[k] * spread(z)
                scr(p, face(k, a, z, 0), fnrm(k), not mc, mc)
            # one of the two girders on this leg hides a screw of it
            k = ky if sx * sy > 0 else kx
            z = 3.08 if not up else 4.46
            anchor(p, face(k, {0: sx, 2: sy, 4: -sx, 6: -sy}[k] * (spread(z) - 0.035), z, 0), fnrm(k))
            if up:
                anchor(p, V(C.x + sx * spread(ZL), C.y + sy * spread(ZL), ZL), Z)


def girders():
    """Lattice girders round the legs, with the crossed rods that keep the tower from swaying."""
    for up, z in enumerate((3.08, 4.46)):
        for k in (0, 2, 4, 6):
            hl = spread(z) + LW
            fr = on_face(k, 0, z, 0)
            f = Fine()
            f.px.box(V(-hl, -0.18, 0.006), V(hl, 0.18, 0.16), 0, fr)

            def look(q):
                for y in (-0.155, 0.155):
                    q.box(V(-hl, y - 0.026, 0.006), V(hl, y + 0.026, 0.16), 0.006, fr)
                q.box(V(-hl + 0.3, -0.14, 0.05), V(hl - 0.3, 0.14, 0.085), 0, fr)
                for s in (-1, 1):
                    q.box(V(min(s * hl, s * (hl - 0.34)), -0.18, 0.04), V(max(s * hl, s * (hl - 0.34)), 0.18, 0.13), 0.008, fr)
                n = 8
                for i in range(n):
                    a = -hl + 0.34 + (2 * hl - 0.68) * i / n
                    b = a + (2 * hl - 0.68) / n
                    e = 1 if i % 2 else -1
                    bar(q, fr @ V(a, -0.14 * e, 0.105), fr @ V(b, 0.14 * e, 0.105), 0.035, 0.03, side=side(k)[1])
            f.look(look)
            g = part('girder', 'steel', f)
            rv = Shape()
            for s in (-1, 1):
                bolts(rv, [fr @ V(s * (hl - a), y, 0.13) for a in (0.06, 0.28) for y in (-0.1, 0, 0.1)], fnrm(k), 0.022, 0.02)
            deco(g, 'steel_b', rv)
            # washers under the two screws in the middle, and the rods with their turnbuckle ring
            ws = Shape()
            for a in (-0.5, 0.5):
                sb(ws, a - 0.2, a + 0.2, -0.14, 0.14, 0.09, 0.162, 0.01, fr)
            deco(g, 'steel_b', ws)
            z0, z1 = ((F1 + 0.32, z - 0.16) if not up else (ZJ + 0.02, z - 0.16))
            rd = Shape()
            m = face(k, 0, (z0 + z1) / 2, 0.0)
            K.torus(rd, m, 0.11, 0.02, axis=fnrm(k), seg=20, ring=6)
            for a in (-1, 1):
                for zz in (z0, z1):
                    e = face(k, a * (spread(zz) - 0.04), zz, 0.0)
                    d = (m - e).normalized()
                    rd.cyl((e + m - d * 0.1) / 2, 0.021, (m - d * 0.1 - e).length, axis=d, seg=7)
                    rd.cyl(m - d * 0.3, 0.036, 0.16, axis=d, seg=6)
            deco(g, 'iron', rd)
            for a, mc in ((-0.5, 0), (0.5, 0.15)):
                scr(g, fr @ V(a, 0, 0.162), fnrm(k), not mc, mc)


def riser():
    """The pipe up the middle, on a valve box."""
    f = Fine()
    f.px.cyl(C + Z * (GT + 0.084), 0.37, 0.16, seg=14).cyl(C + Z * (GT + 0.145 + (3.2 - GT - 0.145) / 2), 0.2, 3.2 - GT - 0.145, seg=12)
    f.look(lambda q: q.cyl(C + Z * (GT + 0.084), 0.37, 0.16, seg=24, bev=0.012).cyl(C + Z * ((GT + 0.1 + 3.2) / 2), 0.17, 3.1 - GT, seg=24))
    f.look(lambda q: [q.cyl(C + Z * z, 0.23, 0.07, seg=24, bev=0.01) for z in (GT + 0.3, 3.165)])
    f.look(lambda q: q.box(C + V(-0.19, -0.2, 1.98), C + V(0.19, 0.05, 2.3), 0.02))
    p = part('riser', 'pipe', f)
    bl, wh = Shape(), Shape()
    for z in (GT + 0.335, 3.13):
        bolts(bl, [C + V(math.cos(a) * 0.2, math.sin(a) * 0.2, z) for a in (k * math.pi / 4 for k in range(8))], Z, 0.02, 0.025)
    bolts(bl, [C + V(math.cos(a) * 0.3, math.sin(a) * 0.3, GT + 0.164) for a in (k * math.pi / 3 for k in range(6))], Z, 0.024, 0.03)
    deco(p, 'iron', bl)
    q = C + V(0, -0.34, 1.66)
    wh.cyl(C + V(0, -0.24, 1.66), 0.05, 0.24, axis=Y, seg=10)
    K.torus(wh, q, 0.15, 0.018, axis=Y, seg=22, ring=6)
    K.spokes(wh, q, Y, 0.15, 4, 0.022, 0.022)
    deco(p, 'ring_a', wh)
    anchor(SAND[0, 1], C + V(0.05, 0.07, GT), Z)
    scr(p, C + V(0, -0.2, 2.14), -Y, True)
    scr(p, C + V(0, 0.18, 2.5), Y, min_cx=0.3)
    f = Fine()
    f.px.cyl(C + Z * ((3.208 + ZP - 0.008) / 2), 0.2, ZP - 0.008 - 3.208, seg=12)
    f.look(lambda q: q.cyl(C + Z * ((3.208 + ZP - 0.008) / 2), 0.17, ZP - 0.008 - 3.208, seg=24))
    f.look(lambda q: [q.cyl(C + Z * z, 0.23, 0.07, seg=24, bev=0.01) for z in (3.243, ZP - 0.045)])
    f.look(lambda q: q.box(C + V(-0.19, -0.2, 3.62), C + V(0.19, 0.05, 3.94), 0.02))
    u = part('riser_upper', 'pipe', f)
    scr(u, C + V(0, -0.2, 3.78), -Y, True)
    scr(u, C + V(0, 0.18, 4.0), Y, min_cx=0.3)
    gz = Shape().cyl(C + V(0.26, 0, 2.75), 0.1, 0.06, axis=X, seg=20)
    gz.cyl(C + V(0.2, 0, 2.75), 0.03, 0.1, axis=X, seg=8)
    deco(p, 'brass', gz)


def ladder():
    k = 6
    for up, (z0, z1) in enumerate(((GT + 0.03, 3.2), (3.21, ZP - 0.01))):
        f = Fine()
        a, b = on_face(k, 0, z0, 0.0), on_face(k, 0, z1, 0.0)
        o = on_face(k, 0, (z0 + z1) / 2, 0.0)
        h = (b.translation - a.translation).length / 2
        f.px.box(V(-0.25, -h, 0.24), V(0.25, h, 0.32), 0, o)

        def look(q):
            for x in (-0.23, 0.23):
                q.box(V(x - 0.02, -h, 0.24), V(x + 0.02, h, 0.32), 0.004, o)
            n = round(2 * h / 0.19)
            for i in range(n):
                y = -h + 0.1 + (2 * h - 0.15) * i / (n - 1)
                q.cyl(o @ V(0, y, 0.28), 0.016, 0.46, axis=side(k)[1], seg=7)
            for y in (-h * 0.45, h * 0.45):
                q.box(V(-0.23, y - 0.2, 0.26), V(0.23, y + 0.2, 0.318), 0.006, o)
            for y in (-h + 0.3, h - 0.25):
                for x in (-0.23, 0.23):
                    q.box(V(x - 0.016, y - 0.03, 0.0 if up or y > 0 else 0.02), V(x + 0.016, y + 0.03, 0.25), 0, o)
        f.look(look)
        p = part('ladder', 'cart', f)
        if up:
            cg = Shape()
            for i in range(4):
                y = -h + 0.35 + i * (2 * h - 0.5) / 3
                c = o @ V(0, y, 0.3)
                pts = [c + side(k)[1] * (0.25 * math.cos(t)) + side(k)[0] * (0.36 * math.sin(t) ** 0.7 if 0 < t < math.pi else 0) for t in (math.pi * j / 10 for j in range(11))]
                cg.tube(pts, [0.013] * 11, seg=5)
            for t in (0.25, 0.5, 0.75):
                t *= math.pi
                e = side(k)[1] * (0.25 * math.cos(t)) + side(k)[0] * (0.36 * math.sin(t) ** 0.7)
                cg.tube([o @ V(0, -h + 0.35, 0.3) + e, o @ V(0, h - 0.15, 0.3) + e], [0.011, 0.011], seg=5)
            deco(p, 'cart', cg)
        for y, mc in ((-h * 0.45, 0), (h * 0.45, 0.2)):
            scr(p, o @ V(0, y, 0.318), fnrm(k), not mc, mc)


# ===================================================================== the platform =====================================================================
def platform():
    for s in (-1, 1):
        y = C.y + s * 1.08
        b = part('beam', 'wood_b', bx(C.x - 1.95, C.x + 1.95, y - 0.17, y + 0.17, ZL + 0.008, ZP - 0.008, 0.3), bev=0.018)
        st = Shape()
        for x in (-1.6, -1.08, 1.08, 1.6):
            sb(st, C.x + x - 0.035, C.x + x + 0.035, y - 0.178, y + 0.178, ZL + 0.02, ZP - 0.012, 0.004)
        deco(b, 'iron', st)
        anchor(b, V(C.x, y, ZP - 0.008), Z)
        for x, mc in ((-0.55, 0), (0.55, 0.2)):
            scr(b, V(C.x + x, y + s * 0.17, 4.89), Y * s, not mc, mc)
    A0, A1 = 0.9, 2.2
    for k in range(8):
        n, t = side(k)
        pts = lambda a0, a1, z: [C + n * a + t * (s * (a * T8 - G)) + Z * z for a, s in ((a0, -1), (a1, -1), (a1, 1), (a0, 1))]  # noqa: E731,B023
        f = Fine()
        f.px.prism(pts(A0, A1, ZP), Z * (ZD - ZP))
        nb = 9
        f.look(lambda q: [q.prism(pts(A0 + (A1 - A0) * j / nb + 0.006, A0 + (A1 - A0) * (j + 1) / nb - 0.006, ZD - 0.065), Z * (0.065 - RND.uniform(0, 0.007)), 0.006) for j in range(nb)])
        p = part('platform', 'plank', f)
        j = Shape()
        for a in (1.0, 2.08):
            bar(j, C + n * a - t * (a * T8 - 0.04) + Z * (ZP + 0.04), C + n * a + t * (a * T8 - 0.04) + Z * (ZP + 0.04), 0.09, 0.075, side=n)
        for u in (-0.36, 0.36):
            bar(j, C + n * 1.0 + t * u + Z * (ZP + 0.04), C + n * 2.14 + t * u + Z * (ZP + 0.04), 0.08, 0.075, side=t)
        deco(p, 'wood_b', j)
        # a pipe railing with a kickboard
        r = Shape()
        a = A1 - 0.05
        e = a * T8
        for q in (-0.94, 0.0):
            c = C + n * a + t * (q * e) + Z * ZD
            r.cyl(c + Z * 0.24, 0.021, 0.5, seg=8)
            r.cyl(c + Z * 0.012, 0.045, 0.024, seg=8)
        for h, w in ((0.25, 0.016), (0.48, 0.022)):
            r.cyl(C + n * a + Z * (ZD + h), w, 2 * e + 0.01, axis=t, seg=8)
        bar(r, C + n * a - t * e + Z * (ZD + 0.05), C + n * a + t * e + Z * (ZD + 0.05), 0.015, 0.075, side=n)
        deco(p, 'cart', r)
        anchor(p, C + n * 1.22 + Z * ZD, Z)
        for u, mc in ((-0.36, 0), (0.36, 0.3)):
            scr(p, C + n * 1.92 + t * u + Z * ZD, Z, not mc, mc)


# ===================================================================== the tank =====================================================================
def rim(a, r, z):
    """A point round the tank: a in degrees from the front, to the right as you look at it."""
    a *= D2R
    return C + V(math.sin(a) * r, -math.cos(a) * r, z)


def out(a):
    return V(math.sin(a * D2R), -math.cos(a * D2R), 0)


def tank():
    f = part('tank_floor', 'stave_b', K.turned(Fine(), [(1.43, 0), (1.44, 0.01), (1.44, 0.145), (1.43, 0.152)], C + Z * (ZD + 0.008), seg=40, coarse=20))
    anchor(f, C + V(-0.7, 0, ZD + 0.16), Z)
    anchor(f, C + V(0.7, 0.3, ZD + 0.16), Z)
    for k in range(12):
        a = 15 + 30 * k
        s = Fine()

        def outer(p, z):
            j = (p * 6 + 6) % 4
            return rim(a + p * 14.85, TR - (0.016 if min(j, 4 - j) < 0.01 and abs(p) < 0.99 else 0), z)
        zs = [TB + (TT - TB) * i / 6 for i in range(7)]
        K.slab_into(s.bm, [[outer(q, z) for z in zs] for q in PS], [[rim(a + q * 14.85, TR - 0.12, z) for z in zs] for q in PS])
        K.slab_into(s.px.bm, [[rim(a + q * 14.85, TR, z) for z in (TB, TT)] for q in (-1, -0.34, 0.34, 1)], [[rim(a + q * 14.85, TR - 0.12, z) for z in (TB, TT)] for q in (-1, -0.34, 0.34, 1)], False)
        p = part('stave', 'stave', s)
        # thin rods between the wide bands
        rd = Shape()
        for z in (6.02, 6.34, 7.02):
            rd.tube([rim(a + q * 15, TR + 0.008, z) for q in (-1, -0.5, 0, 0.5, 1)], [0.014] * 5, seg=5)
        deco(p, 'hoop', rd)
        for z in (ZB1, ZB2):
            anchor(p, rim(a, TR, z), out(a))
        scr(p, rim(a, TR, 6.18), out(a), k in (5, 6), 0 if k % 2 else 0.2)
    # two iron bands of four pieces each, bolted together
    for z in (ZB1, ZB2):
        for k in range(4):
            a = 45 + 90 * k
            f = Fine()
            n = 9
            q = [-44.7 + 89.4 * j / n for j in range(n + 1)]
            K.slab_into(f.px.bm, [[rim(a + u, TR + 0.166, z + h) for h in (-0.18, 0.18)] for u in q], [[rim(a + u, TR + 0.006, z + h) for h in (-0.18, 0.18)] for u in q], False)
            n2 = 24
            q2 = [-44.7 + 89.4 * j / n2 for j in range(n2 + 1)]

            def look(s):
                K.slab_into(s.bm, [[rim(a + u, TR + 0.045, z + h) for h in (-0.13, 0.13)] for u in q2], [[rim(a + u, TR + 0.002, z + h) for h in (-0.13, 0.13)] for u in q2], True)
                for u in (-15, 15):
                    s.box(V(-0.17, -0.155, -0.02), V(0.17, 0.155, 0.166), 0.035, frame(rim(a + u, TR, z), Z.cross(out(a + u)), Z, out(a + u)))
                for u in (-43, 43):
                    s.box(V(-0.03, -0.15, 0), V(0.03, 0.15, 0.12), 0.01, frame(rim(a + u, TR, z), Z.cross(out(a + u)), Z, out(a + u)))
            f.look(look)
            b = part('band', 'hoop', f)
            bl = Shape()
            for u in (-43, 43):
                bolts(bl, [rim(a + u, TR + 0.12, z + h) for h in (-0.08, 0.08)], out(a + u), 0.03, 0.03)
            for u in (-36, -28, 0, 28, 36, -6, 6):
                bolts(bl, [rim(a + u, TR + 0.045, z + h) for h in (-0.08, 0.08)], out(a + u), 0.02, 0.016)
            deco(b, 'zinc', bl)
            for u, mc in ((-15, 0), (15, 0.25)):
                scr(b, rim(a + u, TR + 0.166, z), out(a + u), not mc, mc)


PS = [-1 + k / 6 for k in range(13)]
ZB1, ZB2 = 5.6, 6.76


def sign():
    f = Fine()
    A = 62
    for sh, n in ((f, 40), (f.px, 14)):
        q = [-A + 2 * A * j / n for j in range(n + 1)]
        K.slab_into(sh.bm, [[rim(u, TR + 0.19, z) for z in (5.87, 6.49)] for u in q], [[rim(u, TR + 0.012, z) for z in (5.87, 6.49)] for u in q], sh is f)
    s = part('sign', 'sign', f, bev=0.014)
    R = TR + 0.19
    wrap = lambda p: C + V(math.sin(p.x / R) * (R + p.z), -math.cos(p.x / R) * (R + p.z), p.y)  # noqa: E731
    fr = frame(V(0, 6.18, 0), X, Y, Z)
    deco(s, 'cream', K.bend(K.letters(Shape(), 'SILVER CREEK', fr, 0.25, 0.018, 0.004, 1.12), wrap))
    ln = Shape()
    for h in (-0.24, 0.24):
        ln.tube([rim(u, R + 0.004, 6.18 + h) for u in range(-59, 60, 4)], [0.01] * 30, seg=5)
    deco(s, 'brass', ln)
    for u in (-54, 54):
        scr(s, rim(u, R, 6.18), out(u), u < 0)


def pool():
    """The water in the tank, and who is in it."""
    z0, z1 = ZD + 0.168, 6.5
    f = Fine()
    f.px.cyl(C + Z * ((z0 + z1) / 2), 1.42, z1 - z0, seg=20)

    def look(q):
        n, m = 48, 9
        rings = []
        for j in range(m + 1):
            r = 1.42 * j / m
            rings.append([q.bm.verts.new(C + V(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z1 - 0.012 + 0.011 * math.sin(r * 14 - 1) * min(1, r))) for i in range(n)] if j else q.bm.verts.new(C + Z * (z1 - 0.012)))
        for i in range(n):
            q.bm.faces.new((rings[0], rings[1][i], rings[1][(i + 1) % n])).smooth = True
        for a, b in zip(rings[1:], rings[2:]):
            for i in range(n):
                q.bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n])).smooth = True
        lo = [q.bm.verts.new(V(v.co.x, v.co.y, z0)) for v in rings[-1]]
        for i in range(n):
            q.bm.faces.new((rings[-1][i], lo[i], lo[(i + 1) % n], rings[-1][(i + 1) % n])).smooth = True
        q.bm.faces.new(lo)
    f.look(look)
    w = part('water', 'water', f)
    fs, bb = Shape(), Shape()
    for a, z, d in ((20, 5.7, 1), (55, 6.1, 1), (140, 5.8, -1), (200, 6.15, 1), (235, 5.65, -1), (300, 6.0, 1), (330, 5.55, -1), (95, 5.6, -1)):
        o = frame(rim(a, 1.425, z), Z.cross(out(a)) * d, Z, out(a) * d) if d > 0 else frame(rim(a, 1.425, z), Z.cross(out(a)) * -1, Z * -1, out(a))
        fs.blob(o.translation, (0.03, 0.03, 0.03), seg=4, rings=3)
        ex, ez = Vector(o.col[0][:3]), out(a)
        body = [(-0.13, 0.0), (-0.07, 0.05), (0.02, 0.055), (0.07, 0.015), (0.14, 0.06), (0.13, 0.0), (0.14, -0.06), (0.07, -0.015), (0.02, -0.055), (-0.07, -0.05)]
        fs.prism([o.translation + ex * x + Z * y + ez * 0.002 for x, y in body], ez * 0.03, 0.006)
        for k in range(3):
            bb.blob(o.translation - ex * (0.2 + k * 0.03) + Z * (0.09 + k * 0.09), (0.016 + k * 0.005,) * 3, seg=8, rings=5)
    deco(w, 'fish', fs)
    deco(w, 'water_b', bb)
    c = C + V(-0.38, -0.3, z1 + 0.004)
    anchor(w, c - Z * 0.004, Z)
    scr(w, C + V(0.35, 0.75, z1), Z)
    scr(w, C + V(-0.55, 0.65, z1), Z, min_cx=0.3)
    # on an inflatable ring, hat on
    f = Fine()
    f.px.cyl(c + Z * 0.075, 0.37, 0.15, seg=14).box(c + V(-0.15, -0.15, 0.139), c + V(0.15, 0.17, 0.44), 0)
    f.look(lambda q: K.torus(q, c + Z * 0.08, 0.265, 0.095, seg=36, ring=12))
    s = part('swimmer', 'white', f)
    st = Shape()
    for k in range(5):
        K.torus(st, c + Z * 0.08, 0.265, 0.0975, seg=6, ring=12, a0=k * 72, a1=k * 72 + 36)
    deco(s, 'ring_a', st)
    bd = Shape()
    K.blend(bd, [(c + V(0, 0.03, 0.12), (0.13, 0.11, 0.13)), (c + V(-0.18, -0.02, 0.17), (0.12, 0.045, 0.045)), (c + V(0.18, -0.02, 0.17), (0.12, 0.045, 0.045))], 0.04)
    bd.blob(c + V(0, -0.01, 0.3), (0.085, 0.088, 0.095), seg=16, rings=10)
    bd.blob(c + V(0, -0.1, 0.29), (0.02, 0.022, 0.022), seg=8, rings=5)
    for x in (-0.09, 0.09):
        bd.tube([c + V(x, -0.1, 0.13), c + V(x * 1.1, -0.28, 0.19), c + V(x * 1.2, -0.42, 0.1)], [0.05, 0.046, 0.034], seg=9)
    deco(s, 'skin', bd)
    gl = Shape()
    for x in (-0.035, 0.035):
        gl.cyl(c + V(x, -0.09, 0.32), 0.026, 0.02, axis=Y, seg=12)
    sb(gl, c.x - 0.08, c.x + 0.08, c.y - 0.092, c.y - 0.084, c.z + 0.322, c.z + 0.332)
    deco(s, 'black', gl)
    ht = Shape().lathe([(0.02, 0.35), (0.185, 0.355), (0.19, 0.367), (0.1, 0.378), (0.092, 0.43), (0.07, 0.442), (0.004, 0.444)], c, seg=22)
    deco(s, 'plank', ht)
    scr(s, c + V(0, 0, 0.444), Z, True)
    # and a beach ball
    q = C + V(0.72, -0.35, z1 + 0.006)
    f = Fine()
    f.px.cyl(q + Z * 0.17, 0.17, 0.34, seg=12)
    f.look(lambda s_: s_.blob(q + Z * 0.16, (0.175, 0.175, 0.175), seg=24, rings=14))
    b = part('beach_ball', 'white', f, 0.1)
    for m, o in (('ring_a', 0), ('ball_b', 1), ('sign', 2)):
        g = Shape()
        for k in range(3):
            if k % 3 != o:
                continue
            for e in (0, 180):
                P = lambda u, v: (q + Z * 0.16 + V(math.cos(u) * math.sin(v), math.sin(u) * math.sin(v), math.cos(v)) * 0.175, V(math.cos(u) * math.sin(v), math.sin(u) * math.sin(v), math.cos(v)))  # noqa: E731
                K.skin(g, P, ((k * 60 + e) * D2R, (k * 60 + e + 30) * D2R), (0.12, math.pi - 0.1), (4, 12), 0.003)
        decal(deco(b, m, g))
    scr(b, q + Z * 0.337, Z, True, 0.1)


# ===================================================================== the roof =====================================================================
RE, RI, ZE, SLP = 1.95, 0.3, 7.16, 0.62   # the eaves, the inner edge, the height of the eaves (top side) and the slope
QN = math.hypot(1, SLP)


def roof_at(k, u, v, d=0.0):
    """A point on slope k of the eight-sided roof: v is the distance up the slope from the eaves."""
    n, t = side(k)
    a = RE - v / QN
    m = (n * SLP + Z) / QN
    return C + n * a + t * u + Z * (ZE + v * SLP / QN) + m * d, m


def roof():
    f = Fine()
    for ang in (0, 90):
        ex = V(math.cos(ang * D2R), math.sin(ang * D2R), 0)
        ey = V(-ex.y, ex.x, 0)
        f.box(V(-1.54, -0.17 + 0.002 * (ang > 0), 0.002 * (ang > 0)), V(1.54, 0.17 - 0.002 * (ang > 0), 0.14 + 0.002 * (ang > 0)), 0, frame(C + Z * (TT + 0.008), ex, ey, Z), step=0.3)
    f.cyl(C + Z * (TT + 0.5), 0.14, 0.72, seg=12)
    r = part('roof_frame', 'wood_b', f, bev=0.014)
    br = Shape()
    for k in range(4):
        d = side(2 * k)[0]
        bar(br, C + d * 1.45 + Z * (TT + 0.1), C + d * 0.12 + Z * (TT + 0.77), 0.1, 0.08, side=side(2 * k)[1])
    deco(r, 'wood', br)
    for k in range(4):
        d = side(2 * k)[0]
        t = side(2 * k)[1]
        if k % 2 == 0:
            scr(r, C + d * 0.98 + t * 0.0 + Z * (TT + 0.15), Z, k == 0)
    L = (RE - RI) * QN
    hw = lambda v: (RE - v / QN) * T8 - 0.005  # noqa: E731
    for k in range(8):
        f = Fine()
        K.shell(f, lambda p, v: roof_at(k, p * hw(v), v, 0.0)[0], lambda p, v: roof_at(k, p * hw(v), v, -0.11)[0], (-1, 1), (0, L), (2, 5), (1, 1))
        p = part('roof', 'shingle_c', f)
        sh = [Shape(), Shape(), Shape()]
        K.slates(sh, lambda u, v: roof_at(k, u, v), lambda v: hw(v) + 0.004, 0.0, L, 0.135, 0.17, 0.008, 0.014, (0.5, 0.28, 0.22), RND, lean=0.026)
        for m, q in zip(('shingle', 'shingle_b', 'shingle_c'), sh):
            deco(p, m, q)
        hp = Shape()
        a, b = roof_at(k, hw(0) + 0.004, -0.02, 0.035)[0], roof_at(k, hw(L) + 0.004, L, 0.035)[0]
        bar(hp, a, b, 0.1, 0.035, side=side(k)[1])
        deco(p, 'zinc', hp)
        for v, u, mc in ((0.42, 0.0, 0), (1.12, 0.0, 0.2)):
            q, n = roof_at(k, u, v, 0.034)
            scr(p, q, n, not mc, mc)
    c = C + Z * 8.13
    f = K.turned(Fine(), [(0.42, 0), (0.44, 0.02), (0.4, 0.09), (0.26, 0.2), (0.22, 0.24)], c, seg=32, coarse=16)
    cp = part('roof_cap', 'zinc', f)
    anchor(cp, c + Z * 0.24, Z)
    c2 = c + Z * 0.246
    f = Fine()
    f.px.cyl(c2 + Z * 0.08, 0.2, 0.16, seg=12)
    f.look(lambda q: q.cyl(c2 + Z * 0.08, 0.2, 0.16, seg=20, bev=0.02).cyl(c2 + Z * 0.42, 0.028, 0.6, seg=8).blob(c2 + Z * 0.74, (0.05, 0.05, 0.05), seg=12, rings=8))
    v = part('weather_vane', 'iron', f)
    ar = Shape()
    zz = c2.z + 0.42
    ex = V(math.cos(0.5), math.sin(0.5), 0)
    ey = V(-ex.y, ex.x, 0)
    A = lambda x, z: V(c2.x, c2.y, zz) + ex * x + Z * z - ey * 0.012  # noqa: E731
    bar(ar, A(-0.55, 0) + ey * 0.012, A(0.55, 0) + ey * 0.012, 0.024, side=ey)
    ar.prism([A(0.5, -0.06), A(0.66, 0), A(0.5, 0.06)], ey * 0.024)
    # a little engine on the arrow
    for poly in ([(-0.36, 0.05), (0.2, 0.05), (0.2, 0.16), (-0.12, 0.16), (-0.12, 0.27), (-0.36, 0.27)], [(0.1, 0.15), (0.16, 0.15), (0.18, 0.27), (0.08, 0.27)], [(-0.05, 0.15), (0.02, 0.15), (0.02, 0.2), (-0.05, 0.2)], [(0.19, 0.012), (0.3, 0.012), (0.19, 0.09)]):
        ar.prism([A(x, z) for x, z in poly], ey * 0.024)
    for x in (-0.28, -0.12, 0.03, 0.15):
        ar.cyl(A(x, 0.045) + ey * 0.012, 0.045, 0.03, axis=ey, seg=12)
    deco(v, 'brass', ar)
    scr(v, c2 + Z * 0.785, Z, True)


# ===================================================================== the spout =====================================================================
def spout():
    """The arm that swings down over the track to fill an engine's tender."""
    a, m, b = V(C.x, C.y - 1.7, 4.86), V(C.x, C.y - 2.42, 4.72), V(C.x, TY + 0.1, 3.42)
    f = Fine()
    f.px.box(V(C.x - 0.2, C.y - 2.56, 4.6), V(C.x + 0.2, C.y - 1.62, ZP - 0.012), 0)
    f.look(lambda q: q.tube([a + Y * 0.06, a, V(C.x, C.y - 2.1, 4.86), V(C.x, C.y - 2.36, 4.8), m - Z * 0.1], [0.13] * 5, seg=20))
    f.look(lambda q: q.box(V(C.x - 0.2, C.y - 2.28, 4.62), V(C.x + 0.2, C.y - 1.8, 4.74), 0.02).box(V(C.x - 0.19, C.y - 2.56, 4.64), V(C.x + 0.19, C.y - 2.3, 5.02), 0.025))
    e = part('spout_elbow', 'pipe', f)
    scr(e, V(C.x, C.y - 2.56, 4.83), -Y, True)
    d = (b - V(C.x, C.y - 2.5, 4.56)).normalized()
    s0 = V(C.x, C.y - 2.5, 4.56)
    nn = X.cross(d).normalized()
    if nn.y > 0:
        nn = -nn
    f = Fine()
    f.px.box(V(0, -0.2, -0.17), V((b - s0).length, 0.2, 0.17), 0, frame(s0, d, nn.cross(d), nn))
    L = (b - s0).length

    def look(q):
        q.tube([s0, s0 + d * 0.1, s0 + d * 0.12, s0 + d * (L * 0.55), s0 + d * (L * 0.56), s0 + d * L], [0.19, 0.185, 0.145, 0.135, 0.125, 0.115], seg=20)
        q.box(V(L * 0.42 - 0.2, -0.19, -0.02), V(L * 0.42 + 0.2, 0.19, 0.17), 0.02, frame(s0, d, nn.cross(d), nn))
    f.look(look)
    p = part('spout', 'zinc', f)
    scr(p, s0 + d * (L * 0.42) + nn * 0.17, nn, True)
    rn = Shape()
    for t in (0.2, 0.7, 0.97):
        K.torus(rn, s0 + d * (L * t), 0.142 if t < 0.5 else 0.13, 0.017, axis=d, seg=20, ring=6)
    deco(p, 'iron', rn)
    ch = Shape()
    for x in (-0.16, 0.16):
        p0, p1 = V(C.x + x, C.y - 2.2, ZD + 0.45), s0 + d * (L * 0.85) + X * x * 0.8
        ch.tube([p0.lerp(p1, i / 8) - Z * 0.12 * math.sin(math.pi * i / 8) for i in range(9)], [0.011] * 9, seg=5)
    deco(p, 'iron', ch)
    ro = Shape().tube([s0 + d * (L * 0.9) + V(0.1, -0.05, 0), s0 + d * (L * 0.9) + V(0.12, -0.06, -0.6)], [0.009, 0.009], seg=5)
    ro.blob(s0 + d * (L * 0.9) + V(0.12, -0.06, -0.64), (0.035, 0.035, 0.05), seg=8, rings=6)
    deco(p, 'ring_a', ro)


# ===================================================================== the pump house =====================================================================
HX0, HX1, HY0, HY1 = 1.74, 3.32, 0.72, 2.82
HF, HT = GT + 0.004, 2.5


def boards(host, m, o, ex, ez, n, w, h, gap=0.135, skip=()):
    """Battens over the seams of a boarded wall."""
    sh = Shape()
    k = round(w / gap)
    for i in range(k + 1):
        x = w * i / k
        for (z0, z1) in [(0, h)] if not any(a < x < b for a, b, _, _ in skip) else [(0, c) for a, b, c, d in skip if a < x < b and c > 0.03] + [(d, h) for a, b, c, d in skip if a < x < b]:
            sb(sh, x - 0.016, x + 0.016, z0, z1, -0.002, 0.018, 0, frame(o, ex, ez, n))
    return deco(host, m, sh)


def pump_house():
    t = 0.13
    x0, x1, y0, y1 = HX0, HX1, HY0, HY1
    zf = HF + 0.14
    fl = part('house_floor', 'concrete', bx(x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, HF, zf), bev=0.02)
    anchor(SAND[1, 1], V(2.5, 1.75, GT), Z)
    scr(fl, V(2.15, 2.45, zf), Z)
    z0 = zf + 0.006
    # the left and the back wall are one piece: no screws towards the tower
    f = Fine()
    bx(x0, x0 + t, y0 + t + 0.004, y1, z0, HT, sh=f)
    bx(x0 + 0.004, x1 - t - 0.004, y1 - t, y1 - 0.002, z0 + 0.002, HT - 0.002, sh=f)
    w = part('house_wall_back', 'house', f, bev=0.01)
    boards(w, 'house', V(x0, y1, z0), -Y, Z, -X, y1 - y0 - t, HT - z0)
    boards(w, 'house', V(x1 - t, y1, z0), -X, Z, Y, x1 - x0 - t, HT - z0)
    for x, mc in ((2.15, 0), (2.85, 0.15)):
        scr(w, V(x + 0.03, y1 + 0.012, 1.95), Y, not mc, mc)
    r = part('house_wall_right', 'house', bx(x1 - t, x1, y0 + t + 0.004, y1, z0, HT), bev=0.01)
    boards(r, 'house', V(x1, y0 + t, z0), Y, Z, X, y1 - y0 - t, HT - z0, skip=((0.72, 1.25, 0.32, 0.95),))
    for y, mc in ((1.15, 0), (2.5, 0.15)):
        scr(r, V(x1 + 0.012, y, 1.95), X, not mc, mc)
    window(r, V(x1, 1.835, 1.98), Y, X)
    g = Fine()
    bx(x0, x1, y0, y0 + t, z0, HT, sh=g)
    f = part('house_wall_front', 'house', g, bev=0.01)
    boards(f, 'house', V(x0, y0, z0), X, Z, -Y, x1 - x0, HT - z0, skip=((0.42, 1.16, 0.0, 1.04),))
    scr(f, V(x0 + 0.21, y0 - 0.012, 2.0), -Y, True)
    scr(f, V(x1 - 0.21, y0 - 0.012, 2.0), -Y)
    # the door
    c = V((x0 + x1) / 2, y0, 0)
    d = part('house_door', 'trim', bx(c.x - 0.31, c.x + 0.31, y0 - 0.15, y0 - 0.002, z0 + 0.02, z0 + 0.98), bev=0.014)
    jm = Shape()
    for x in (-0.33, 0.33):
        sb(jm, c.x + x - 0.035, c.x + x + 0.035, y0 - 0.16, y0, z0, z0 + 1.02, 0.008)
    sb(jm, c.x - 0.38, c.x + 0.38, y0 - 0.17, y0, z0 + 0.98, z0 + 1.05, 0.008)
    deco(d, 'cream', jm)
    ir = Shape()
    for z in (0.2, 0.8):
        sb(ir, c.x - 0.3, c.x + 0.02, y0 - 0.163, y0 - 0.15, z0 + z - 0.02, z0 + z + 0.02)
    ir.blob(V(c.x + 0.23, y0 - 0.18, z0 + 0.5), (0.03, 0.03, 0.03), seg=10, rings=6)
    deco(d, 'iron', ir)
    text(d, 'cream', 'PUMP', frame(V(c.x, y0 - 0.15, z0 + 0.88), X, Z, -Y), 0.075)
    scr(d, V(c.x, y0 - 0.15, z0 + 0.5), -Y, True)
    anchor(f, V(c.x, y0, z0 + 0.4), -Y)
    # corrugated iron on two slopes, to the front and to the back
    ym, rz, ov = (y0 + y1) / 2, 0.62, 0.2
    for s in (-1, 1):
        e = V(0, ym + s * ((y1 - y0) / 2 + ov), HT + 0.03 - ov * 0.42)
        top = V(0, ym + s * 0.004, HT + rz * 0.98 + 0.0)
        up = (top - e).normalized()
        n = X.cross(up)
        n = n if n.z > 0 else -n
        L = (top - e).length
        fr = frame(e + X * (x0 - 0.14), X, up, X.cross(up)) if X.cross(up).z > 0 else frame(e + X * (x1 + 0.14), -X, up, (-X).cross(up))
        W = x1 - x0 + 0.28
        f = Fine()
        f.px.box(V(0, 0, 0), V(W, L, 0.12), 0, fr)

        def look(q):
            k = 46
            P = [[fr @ V(W * i / k, L * j / 3, 0.1 + 0.02 * math.cos(i * math.pi / 2) + 0.004 * j) for j in range(4)] for i in range(k + 1)]
            K.slab_into(q.bm, P, [[fr @ V(W * i / k, L * j / 3, 0.075 + 0.02 * math.cos(i * math.pi / 2)) for j in range(4)] for i in range(k + 1)])
            for a in (0.03, 0.5, 0.97):
                q.box(V(W * a - 0.04, 0.04, 0.0), V(W * a + 0.04, L - 0.03, 0.075), 0, fr)
        f.look(look)
        r_ = part('house_roof', 'tin', f)
        ru = Shape()
        for _ in range(5):
            i, j = RND.uniform(0.1, W - 0.3), RND.uniform(0.05, L - 0.5)
            K.skin(ru, lambda a, b: (fr @ V(a, b, 0.1 + 0.02 * math.cos(a / W * 46 * math.pi / 2) + 0.012 * b / L), n), (i, i + RND.uniform(0.08, 0.2)), (j, j + RND.uniform(0.15, 0.4)), (8, 1), 0.004)
        decal(deco(r_, 'rust', ru))
        for a, mc in ((0.27, 0), (0.77, 0.2)):
            scr(r_, fr @ V(W * a, L * 0.45, 0.122), n, not mc, mc)
        anchor(r_, fr @ V(W * (0.4 if s < 0 else 0.62) if fr.col[0].x > 0 else W * (0.38 if s > 0 else 0.6), L - 0.2, 0.12), n)
    gz = HT + 0.794            # its underside lies just over the sheets
    f = Fine()
    xa, xb = x0 - 0.16, x1 + 0.16
    e1, e2 = 0.5, 0.5 * 0.531
    f.prism([V(xa, ym - e1, gz - e2 - 0.04), V(xa, ym, gz - 0.04), V(xa, ym + e1, gz - e2 - 0.04), V(xa, ym + e1, gz - e2 + 0.15), V(xa, ym, gz + 0.16), V(xa, ym - e1, gz - e2 + 0.15)], X * (xb - xa))
    rd = part('house_ridge', 'trim', f, bev=0.014)
    for x, mc in ((2.0, 0), (3.05, 0.3)):
        q = V(x, ym - 0.2, gz + 0.16 - 0.2 * 0.551)
        nn = V(0, -0.551, 1).normalized()
        scr(rd, q, nn, not mc, mc)
    ga = Shape()
    for x in (x0 + 0.02, x1 - 0.02):
        s = 1 if x > 2.5 else -1
        ga.prism([V(x, y0 + 0.02, HT + 0.002), V(x, y1 - 0.02, HT + 0.002), V(x, ym, HT + rz * 0.9)], X * -s * 0.08)
    deco(rd, 'house', ga)
    ex = Shape().tube([V(2.95, ym + 0.42, HT + 0.2), V(2.95, ym + 0.42, HT + 0.95), V(2.95, ym + 0.42, HT + 1.02), V(2.95, ym + 0.42, HT + 1.1)], [0.06, 0.06, 0.09, 0.02], seg=12)
    deco(bpy.data.objects['house_roof2'], 'rust', ex)
    engine_room(fl, zf + 0.006)


def window(host, c, ex, n):
    fr = frame(c, ex, Z, ex.cross(Z)) if ex.cross(Z).dot(n) > 0 else frame(c, -ex, Z, (-ex).cross(Z))
    f = Fine().box(V(-0.23, -0.28, 0.002), V(0.23, 0.28, 0.146), 0, fr)
    o = part('house_window', 'cream', f, bev=0.014)
    gl, br = Shape(), Shape()
    sb(gl, -0.175, 0.175, -0.225, 0.225, 0.138, 0.149, 0, fr)
    sb(br, -0.01, 0.01, -0.23, 0.23, 0.144, 0.162, 0, fr)
    sb(br, -0.18, 0.18, -0.01, 0.01, 0.144, 0.162, 0, fr)
    sb(br, -0.27, 0.27, -0.33, -0.27, 0.01, 0.2, 0.008, fr)
    deco(o, 'glass', gl)
    deco(o, 'cream', br)
    scr(o, fr @ V(0, 0, 0.158), n, True)
    anchor(host, c, n)


def engine_room(fl, z):
    # a hit-and-miss engine: a cylinder lying on its bed, a hopper of cooling water, and two flywheels
    c = V(2.62, 1.85, z)
    f = Fine()
    f.px.box(c + V(-0.4, -0.2, 0), c + V(0.36, 0.2, 0.56), 0)

    def look(q):
        q.box(c + V(-0.4, -0.2, 0), c + V(0.36, 0.2, 0.09), 0.012)
        q.box(c + V(-0.34, -0.15, 0.08), c + V(0.28, 0.15, 0.24), 0.02)
        q.box(c + V(-0.12, -0.17, 0.2), c + V(0.22, 0.17, 0.55), 0.03)
        q.cyl(c + V(-0.2, 0, 0.32), 0.115, 0.3, axis=X, seg=20)
        q.cyl(c + V(0.27, 0, 0.32), 0.14, 0.12, axis=X, seg=20, bev=0.01)
    f.look(look)
    e = part('engine', 'engine', f)
    br = Shape().cyl(c + V(-0.26, 0, 0.47), 0.045, 0.1, seg=12).cyl(c + V(-0.26, 0, 0.54), 0.025, 0.05, seg=10)
    br.cyl(c + V(0.3, 0.09, 0.47), 0.022, 0.22, seg=8)
    deco(e, 'brass', br)
    fw = Shape()
    q = c + V(-0.34, 0, 0.3)
    for s in (-1, 1):
        K.hoop(fw, [(0.21, -0.035), (0.27, -0.035), (0.27, 0.035), (0.21, 0.035)], q + Y * s * 0.26, axis=Y, seg=32)
        K.spokes(fw, q + Y * s * 0.26, Y, 0.23, 6, 0.04, 0.035)
        fw.cyl(q + Y * s * 0.26, 0.05, 0.1, axis=Y, seg=12)
    fw.cyl(q, 0.028, 0.66, axis=Y, seg=10)
    deco(e, 'ring_a', fw)
    scr(e, c + V(0.05, 0, 0.55), Z, True)
    anchor(fl, c - Z * 0.006 + V(0.0, 0, 0), Z)
    # the pump: a rocking beam over two cylinders, with a pressure gauge
    c = V(2.66, 1.18, z)
    f = Fine()
    f.px.box(c + V(-0.36, -0.17, 0), c + V(0.36, 0.17, 0.5), 0)

    def look2(q):
        q.box(c + V(-0.36, -0.17, 0), c + V(0.36, 0.17, 0.07), 0.012)
        for x in (-0.2, 0.2):
            q.cyl(c + V(x, 0, 0.22), 0.115, 0.34, seg=20, bev=0.01)
            q.cyl(c + V(x, 0, 0.38), 0.14, 0.05, seg=20, bev=0.008)
        q.box(c + V(-0.17, -0.1, 0.36), c + V(0.17, 0.1, 0.5), 0.02)
    f.look(look2)
    p = part('pump', 'pipe', f)
    pp = Shape().tube([c + V(-0.3, 0, 0.18), c + V(-0.42, 0, 0.18), c + V(-0.5, 0, 0.13), c + V(-0.5, 0, 0.0)], [0.055] * 4, seg=12)
    ga = Shape().cyl(c + V(0.2, -0.02, 0.45), 0.015, 0.12, seg=8).cyl(c + V(0.2, -0.05, 0.56), 0.08, 0.05, axis=Y, seg=20)
    deco(p, 'zinc', pp)
    deco(p, 'brass', ga)
    deco(p, 'white', Shape().cyl(c + V(0.2, -0.078, 0.56), 0.064, 0.008, axis=Y, seg=20))
    nd = Shape()
    bar(nd, c + V(0.2, -0.085, 0.56), c + V(0.235, -0.085, 0.595), 0.012, 0.006, side=X)
    deco(p, 'black', nd)
    scr(p, c + V(-0.02, 0, 0.5), Z, True)
    # the tool chest, with an oil can
    c = V(2.22, 1.5, z)
    f = Fine()
    f.px.box(c + V(-0.2, -0.36, 0), c + V(0.03, 0.36, 0.42), 0)
    f.look(lambda q: q.box(c + V(-0.2, -0.36, 0.02), c + V(0.03, 0.36, 0.42), 0.012))
    o = part('tool_chest', 'wood', f, 0.15)
    dr = Shape()
    for k in range(3):
        for y in (-0.18, 0.18):
            sb(dr, c.x + 0.025, c.x + 0.04, c.y + y - 0.155, c.y + y + 0.155, z + 0.05 + k * 0.12, z + 0.15 + k * 0.12, 0.004)
    deco(o, 'wood_b', dr)
    cn = Shape().lathe([(0.055, 0.418), (0.055, 0.5), (0.02, 0.55), (0.01, 0.6)], c + V(-0.09, 0.24, 0), seg=14)
    deco(o, 'brass', cn)
    scr(o, c + V(-0.085, -0.08, 0.42), Z, True, 0.15)


# ===================================================================== on the sand =====================================================================
def trough():
    x0, x1, y0, y1 = 2.88, 3.34, -1.2, -0.05
    z = GT + 0.004
    f = Fine()
    f.px.box(V(x0, y0, z), V(x1, y1, z + 0.36), 0)

    def look(q):
        for a, b, c, d in ((x0, x0 + 0.05, y0, y1), (x1 - 0.05, x1, y0, y1), (x0 + 0.04, x1 - 0.04, y0 + 0.03, y0 + 0.08), (x0 + 0.04, x1 - 0.04, y1 - 0.08, y1 - 0.03)):
            for h in (0, 1):
                q.box(V(a, c, z + 0.04 + 0.17 * h), V(b, d, z + 0.04 + 0.17 * (h + 1) - 0.008), 0.008)
        q.box(V(x0 + 0.03, y0 + 0.05, z + 0.03), V(x1 - 0.03, y1 - 0.05, z + 0.1), 0)
    f.look(look)
    p = part('trough', 'wood', f)
    ir = Shape()
    for y in (y0 + 0.15, y1 - 0.15):
        for x in (x0, x1):
            sb(ir, x - 0.012, x + 0.012, y - 0.03, y + 0.03, z, z + 0.37)
    deco(p, 'iron', ir)
    deco(p, 'water', Shape.box(Shape(), V(x0 + 0.045, y0 + 0.07, z + 0.1), V(x1 - 0.045, y1 - 0.07, z + 0.3)))
    scr(p, V(x1, (y0 + y1) / 2, z + 0.2), X, True)
    anchor(SAND[1, -1], V((x0 + x1) / 2, -0.94, GT), Z)


def horse():
    """A brown horse at the trough, saddled."""
    c = V(2.18, -0.62, GT + 0.004)
    P = lambda x, y, z: c + V(x, y, z)  # noqa: E731
    f = Fine()
    f.px.box(P(-0.5, -0.17, 0.0), P(0.42, 0.17, 1.02), 0).box(P(0.3, -0.1, 0.55), P(0.66, 0.1, 1.2), 0)
    f.look(lambda q: K.blend(q, [(P(-0.24, 0, 0.72), (0.23, 0.175, 0.19)), (P(0.0, 0, 0.71), (0.22, 0.16, 0.17)), (P(0.22, 0, 0.74), (0.19, 0.16, 0.19)),
                                     (P(0.38, 0, 0.88), (0.13, 0.085, 0.15)), (P(0.48, 0, 1.0), (0.12, 0.075, 0.12)), (P(0.6, 0, 1.0), (0.13, 0.075, 0.085)), (P(0.72, 0, 0.92), (0.1, 0.06, 0.07)),
                                     (P(-0.33, 0.09, 0.55), (0.08, 0.06, 0.14)), (P(-0.33, -0.09, 0.55), (0.08, 0.06, 0.14)), (P(0.25, 0.09, 0.55), (0.065, 0.055, 0.13)), (P(0.25, -0.09, 0.55), (0.065, 0.055, 0.13))], 0.04))

    def limbs(q):
        for x, b in ((0.25, 0.02), (-0.33, -0.05)):
            for y in (-0.095, 0.095):
                e = 0.05 if y > 0 else -0.03
                q.tube([P(x, y, 0.56), P(x + b * 0.6 + e * 0.5, y, 0.34), P(x + b + e, y, 0.3), P(x + e * 0.7, y, 0.08)], [0.055, 0.036, 0.038, 0.03], seg=10)
        for y in (-0.045, 0.045):
            q.cyl(P(0.5, y, 1.13), 0.026, 0.11, axis=V(-0.1, y * 2, 1), r2=0.004, seg=8)
    f.look(limbs)
    p = part('horse', 'horse', f, 0.0)
    mn = Shape()
    for x, b in ((0.25, 0.0), (-0.33, 0.0)):
        for y in (-0.095, 0.095):
            e = (0.05 if y > 0 else -0.03) * 0.7
            mn.cyl(P(x + e + 0.008, y, 0.042), 0.047, 0.084, r2=0.036, seg=10)
    K.blend(mn, [(P(0.42, 0, 1.08), (0.05, 0.03, 0.06)), (P(0.36, 0, 1.02), (0.05, 0.035, 0.07)), (P(0.29, 0, 0.95), (0.05, 0.035, 0.06)), (P(0.52, 0, 1.1), (0.05, 0.03, 0.035))], 0.03)
    mn.tube([P(-0.45, 0, 0.82), P(-0.55, 0, 0.75), P(-0.58, 0, 0.55), P(-0.56, 0.01, 0.36)], [0.03, 0.05, 0.055, 0.012], seg=10)
    deco(p, 'mane', mn)
    ey = Shape()
    for y in (-0.068, 0.068):
        ey.blob(P(0.585, y, 1.02), (0.014, 0.009, 0.015), seg=8, rings=5)
    deco(p, 'black', ey)
    sd = Shape()
    n, m = 8, 10
    S = [[P(-0.2 + 0.3 * i / n, 0.182 * math.sin((-95 + 190 * j / m) * D2R), 0.71 + (0.196 + 0.03 * (abs(i / n - 0.5) * 2) ** 3) * math.cos((-95 + 190 * j / m) * D2R)) for j in range(m + 1)] for i in range(n + 1)]
    S = [r[::-1] for r in S]
    K.sheet(sd, S, 0.03)
    deco(p, 'saddle', sd)
    hs = Shape()
    hs.blob(P(-0.05, 0, 0.91), (0.13, 0.09, 0.05), seg=14, rings=8)
    hs.blob(P(0.07, 0, 0.955), (0.024, 0.024, 0.045), seg=8, rings=6)
    for y in (-0.19, 0.19):
        bar(hs, P(-0.03, y, 0.75), P(-0.03, y, 0.48), 0.02, 0.02, side=X)
        K.torus(hs, P(-0.03, y, 0.44), 0.04, 0.01, axis=X, seg=12, ring=5)
    deco(p, 'wood_b', hs)
    scr(p, P(-0.05, 0, 0.955), Z, True)


def cacti():
    # a saguaro, ribbed, with two arms and flowers
    c = V(-2.85, 2.35, GT)

    def ribbed(q, pts, r, n=11):
        rows = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = (Y - t * t.dot(Y)).normalized()
            b = t.cross(a)
            k = r[i]
            rows.append([q.bm.verts.new(p + (a * math.cos(u) + b * math.sin(u)) * k * (1.0 if j % 2 else 0.82)) for j, u in ((j, math.pi * j / n) for j in range(2 * n))])
        for a, b in zip(rows, rows[1:]):
            for j in range(2 * n):
                q.bm.faces.new((a[j], a[(j + 1) % (2 * n)], b[(j + 1) % (2 * n)], b[j])).smooth = True
        q.bm.faces.new(rows[0])
        q.bm.faces.new(rows[-1])

    def dome(p, r):
        return [(p + Z * (r * math.sin(a * D2R)), r * math.cos(a * D2R)) for a in (25, 50, 72, 88)]
    f = Fine()
    f.px.cyl(c + Z * 0.9, 0.2, 1.8, seg=10)
    tr = [(c + Z * z, k) for z, k in ((-0.02, 0.15), (0.3, 0.18), (0.8, 0.2), (1.3, 0.195), (1.6, 0.19))] + dome(c + Z * 1.6, 0.19)
    f.look(lambda q: ribbed(q, [p for p, _ in tr], [k for _, k in tr]))
    for s, z, h in ((-1, 0.72, 0.5), (1, 0.95, 0.42)):
        e = X * s * 0.92 + Y * 0.39 * s
        pts = [(c + Z * z + e * 0.1, 0.1), (c + Z * z + e * 0.26, 0.105), (c + Z * (z + 0.04) + e * 0.36, 0.108), (c + Z * (z + 0.14) + e * 0.41, 0.11), (c + Z * (z + h) + e * 0.41, 0.11)] + dome(c + Z * (z + h) + e * 0.41, 0.11)
        f.look(lambda q: ribbed(q, [p for p, _ in pts], [k for _, k in pts], 8))
    p = part('saguaro', 'cactus', f)
    fl = Shape()
    for q, k in ((c + Z * 1.79 + X * 0.09, 1), (c + Z * 1.78 - Y * 0.1, 0.8), (c + Z * 1.35 - (X * 0.92 + Y * 0.39) * 0.41, 0.9)):
        for j in range(6):
            a = j * math.pi / 3
            fl.blob(q + V(math.cos(a), math.sin(a), 0.3) * 0.03 * k, (0.026 * k, 0.026 * k, 0.018 * k), seg=7, rings=4)
    deco(p, 'flower', fl)
    scr(p, c + V(0, 0.2, 0.55), Y, True)
    scr(p, c + V(-0.2, 0, 1.45), -X, min_cx=0.25)
    anchor(SAND[0, 1], c, Z)
    # a prickly pear
    c = V(-3.02, 0.15, GT - 0.01)
    f = Fine()
    f.px.cyl(c + Z * 0.27, 0.27, 0.54, seg=10)
    pads = [(V(0, 0, 0.14), (0.15, 0.05, 0.16), 0.2), (V(-0.13, 0.02, 0.36), (0.12, 0.042, 0.14), -0.5), (V(0.12, -0.02, 0.38), (0.12, 0.042, 0.14), 0.9), (V(0.0, 0.1, 0.33), (0.1, 0.04, 0.12), 1.6), (V(0.2, 0.06, 0.18), (0.1, 0.04, 0.12), 0.5)]
    for q, r, a in pads:
        def place(v, a=a, q=q, r=r):
            w = V(v.x * r[0], v.y * r[1], v.z * r[2])
            return V(w.x * math.cos(a) - w.y * math.sin(a), w.x * math.sin(a) + w.y * math.cos(a), w.z) + q
        f.look(lambda s: s.blob(c, (1, 1, 1), seg=16, rings=10, shape=place))
    p = part('prickly_pear', 'cactus_b', f, 0.2)
    fr = Shape()
    for x, y, z in ((-0.17, 0.03, 0.51), (-0.1, 0.02, 0.52), (0.12, -0.03, 0.53), (0.0, 0.1, 0.46), (0.25, 0.08, 0.3)):
        fr.blob(c + V(x, y, z), (0.026, 0.026, 0.036), seg=8, rings=6)
    deco(p, 'flower', fr)
    scr(p, c + V(-0.27, 0, 0.25), -X, True, 0.2)
    # a tumbleweed
    c = V(-2.45, 3.0 - 0.1, GT + 0.2)
    f = Fine()
    f.px.cyl(c, 0.2, 0.4, seg=10)
    for k in range(26):
        a, b = RND.uniform(0, 6.28), math.acos(RND.uniform(-1, 1))
        K.torus(f, c + V(RND.uniform(-0.02, 0.02), RND.uniform(-0.02, 0.02), 0), RND.uniform(0.14, 0.195), 0.007, axis=V(math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b)), seg=14, ring=3)
    f.look(lambda q: q.blob(c, (0.1, 0.1, 0.1), seg=8, rings=6))
    p = part('tumbleweed', 'grass', f, 0.35)
    scr(p, c + Y * 0.19, Y, True, 0.35)


def barrel(c, name='barrel', m='wood', min_cx=0.0):
    f = K.turned(Fine(), [(0.18, 0), (0.215, 0.12), (0.225, 0.24), (0.215, 0.36), (0.18, 0.48)], c, seg=20, coarse=14)
    p = part(name, m, f, min_cx)
    h = Shape()
    for z, r in ((0.05, 0.196), (0.15, 0.222), (0.33, 0.222), (0.43, 0.196)):
        K.hoop(h, [(r - 0.01, -0.018), (r + 0.008, -0.018), (r + 0.008, 0.018), (r - 0.01, 0.018)], c + Z * z, seg=20)
    deco(p, 'iron', h)
    scr(p, c + Z * 0.48, Z, True, min_cx)
    return p


def yard():
    z = GT + 0.004
    barrel(V(-2.95, -1.12, z))
    barrel(V(-2.42, -1.2, z), min_cx=0.3)
    c = V(-2.98, -0.52, z)
    b = part('crate', 'plank', bx(c.x - 0.25, c.x + 0.25, c.y - 0.25, c.y + 0.25, z, z + 0.46), min_cx=0.1, bev=0.01)
    sl = Shape()
    for zz in (0.0, 0.4):
        sb(sl, c.x - 0.262, c.x + 0.262, c.y - 0.262, c.y + 0.262, z + zz, z + zz + 0.062, 0.006)
    for a in (-1, 1):
        for e in (-1, 1):
            sb(sl, c.x + a * 0.235 - 0.03, c.x + a * 0.235 + 0.03, c.y + e * 0.235 - 0.03, c.y + e * 0.235 + 0.03, z, z + 0.45, 0.004)
    deco(b, 'wood', sl)
    scr(b, c + V(0, 0, 0.462), Z, True, 0.1)
    anchor(SAND[0, -1], c - Z * 0.004, Z, 0.1)
    # the stationmaster with a red flag
    c = V(0.42, -1.3, z)
    m = K.figure(B, 'stationmaster', 'coat', c, 0.8, legs='black', arms=((-0.17, -0.04, 0.38), (0.19, -0.05, 0.62)))
    hat = Shape().cyl(c + V(0, 0.005, 0.79), 0.095, 0.08, seg=18, r2=0.1).cyl(c + V(0, -0.045, 0.75), 0.085, 0.014, seg=18)
    deco(m, 'black', hat)
    fg = Shape().tube([c + V(0.21, -0.056, 0.55), c + V(0.22, -0.056, 1.08)], [0.011, 0.011], seg=6)
    deco(m, 'plank', fg)
    fl = Shape()
    K.sheet(fl, [[c + V(0.225 + 0.3 * i / 6, -0.056 + 0.025 * math.sin(i * 1.3), 0.84 + 0.23 * j / 3 - 0.02 * i / 6) for j in range(4)] for i in range(7)], 0.01)
    deco(m, 'ring_a', fl)
    deco(m, 'brass', bolts(Shape(), [c + V(0, -0.108, h) for h in (0.34, 0.41, 0.48)], -Y, 0.012, 0.012))
    scr(m, c + V(0, 0.005, 0.83), Z, True)
    # a cow's skull, and a crow on the railing
    s = Shape()
    q = V(1.42, -1.25, GT + 0.05)
    s.blob(q, (0.06, 0.1, 0.05), seg=10, rings=7)
    s.blob(q + V(0, -0.12, -0.012), (0.036, 0.08, 0.03), seg=9, rings=6)
    for e in (-1, 1):
        s.tube([q + V(e * 0.05, 0.05, 0.02), q + V(e * 0.15, 0.06, 0.03), q + V(e * 0.2, 0.03, 0.09)], [0.02, 0.015, 0.004], seg=6)
    deco(SAND[1, -1], 'bone', s)
    ey = Shape()
    for e in (-1, 1):
        ey.blob(q + V(e * 0.04, -0.035, 0.024), (0.017, 0.02, 0.016), seg=7, rings=5)
    deco(SAND[1, -1], 'black', ey)
    n, t = side(1)
    p = C + n * 2.15 + t * 0.35 + Z * (ZD + 0.5)
    b = Shape()
    K.blend(b, [(p + V(0, 0.02, 0.11), (0.05, 0.08, 0.05)), (p + V(0, -0.07, 0.17), (0.04, 0.045, 0.04))], 0.022)
    b.tube([p + V(0, 0.07, 0.1), p + V(0, 0.19, 0.06)], [0.03, 0.018], seg=6)
    b.tube([p + V(0, -0.1, 0.17), p + V(0, -0.16, 0.155)], [0.015, 0.004], seg=6)
    for e in (-1, 1):
        b.tube([p + V(e * 0.018, 0, -0.01), p + V(e * 0.018, 0, 0.08)], [0.006, 0.006], seg=4)
    deco(bpy.data.objects['platform2'], 'black', b)


desert()
railway()
legs()
girders()
riser()
ladder()
platform()
tank()
sign()
pool()
roof()
spout()
pump_house()
trough()
horse()
cacti()
yard()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.62, edge=0.15, grime=0.18, base=0.94, grain={'stave': ((12, 12, 1.2), 0.26), 'plank': ((6, 6, 3), 0.18), 'wood': ((7, 7, 2), 0.18), 'steel': ((3, 3, 3), 0.2), 'tin': ((5, 5, 2), 0.16),
                                                                                    'rock': ((1.5, 1.5, 7), 0.24), 'clay': ((1.5, 1.5, 9), 0.2), 'sand': ((2, 2, 2), 0.14), 'house': ((9, 9, 1.4), 0.12)})
B.save(ROOT, 'watertower')
