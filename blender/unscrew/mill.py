"""The windmill for Unscrew's realism mode. It takes the place of the 3D view's windmill (genMill): a Dutch corn mill of the kind
called a stage mill, De Ekster (The Magpie, 1783): eight brick walls, a wooden gallery round them, a thatched body, and a cap that
turns into the wind. It stands on a slice of polder with a ditch, tulips, a pollard willow and sheep.

Nothing is static: grass, water and clay come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/mill.blend and exports games/unscrew/real/mill.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/mill.py   (docs/UNSCREW-BLENDER.md)

What's inside is how such a mill works. The sails turn the windshaft and its brake wheel in the cap; that turns the crown wheel on
the upright shaft; the great spur wheel at its foot drives the millstones in their tubs. Below: sacks, scales, the miller and a cat.
An owl lives in the attic.

No deadlocks, because every screw points up, away from the mill's upright axis, or down where nothing is below it:
  * the sails' screws point forward, and backwards only at the tips, which stand clear of the mill;
  * walls and thatch point outwards, and what stands around the mill never points at it;
  * inside, everything points up, so each floor empties from the top down once its walls are off;
  * what stands on something hides its anchors: mill and garden > grass and water > clay.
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
from unscrew_kit import Shape, Fine, bar, frame  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1783)
D2R = math.pi / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow
B = K.Build({
    'mortar': ('#b9a58f', 0.95), 'brick': ('#a9553f', 0.9), 'brick_b': ('#8a4133', 0.9), 'brick_c': ('#c07452', 0.9), 'stone': ('#cfc6b4', 0.85),
    'thatch': ('#a08a62', 1.0), 'thatch_cap': ('#8d7750', 1.0), 'ridge': ('#6f5a3d', 1.0),
    'trim': ('#f3eee0', 0.6), 'paint': ('#2f6b4f', 0.5), 'paint_b': ('#b7372f', 0.5), 'gold': ('#e3b44a', 0.4, 0.4), 'glass': ('#27404f', 0.1, 0.3),
    'wood': ('#a9794a', 0.8), 'wood_b': ('#7a5333', 0.85), 'oak': ('#c39a66', 0.8), 'floor': ('#b58d5c', 0.85), 'tarred': ('#3a332e', 0.8), 'iron': ('#3d424a', 0.5, 0.5), 'steel': ('#9aa1a9', 0.4, 0.5),
    'cloth': ('#efe3c8', 0.95), 'cloth_b': ('#cdbd9b', 0.95), 'rope': ('#c4a873', 0.95), 'sack': ('#d8c39a', 0.95), 'grain': ('#e3b85a', 0.9), 'millstone': ('#a7a59f', 0.95),
    'grass': ('#7fae55', 0.95), 'grass_b': ('#5f9143', 0.95), 'clay': ('#8a6a4c', 0.95), 'clay_b': ('#6f5239', 0.95), 'clay_c': ('#a58a68', 0.95), 'path': ('#cdb48b', 0.95),
    'water': ('#4f93a8', 0.14, 0.05), 'water_b': ('#83bccb', 0.16), 'reed': ('#8fa34f', 0.95), 'cattail': ('#6b4428', 0.9),
    'bark': ('#7d6650', 0.95), 'leaf': ('#8fb25a', 0.9), 'leaf_b': ('#6f9645', 0.9),
    'tulip_a': ('#e2413f', 0.6), 'tulip_b': ('#f6c531', 0.6), 'tulip_c': ('#e87fb0', 0.6), 'stem': ('#4f8f45', 0.85), 'soil': ('#5a4231', 0.95),
    'wool': ('#f1ead9', 1.0), 'face': ('#3b322d', 0.85), 'skin': ('#e3ab84', 0.7), 'smock': ('#5b7fa8', 0.85), 'linen': ('#f6f1e4', 0.85), 'boat': ('#35638f', 0.55),
    'black': ('#23242a', 0.55), 'white': ('#fbf8ef', 0.6), 'beak': ('#efa63a', 0.5), 'cat': ('#d98a45', 0.9), 'owl': ('#d9b27a', 0.95),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
BEV = 0.016

# ===================================================================== the plan =====================================================================
# -y is the front. The mill stands at C; the ditch runs along the right side.
C = V(-0.55, 0.4, 0)
GX0, GX1, GY = -3.6, 3.6, 3.3   # the slice of land
WX = 2.32                       # where the ditch begins
G0, G1, GT, WT = 0.25, 0.85, 1.12, 1.0   # underside of the clay, its top, the top of the grass, the water line
Z1, ZS, ZT, ZC = GT + 0.008, 2.86, 3.0, 5.9   # foot of the brickwork, underside and top of the gallery, top of the thatched body
ZM = 4.5                        # the seam between the two rows of thatch, and the attic floor
HUB = 6.5                       # height of the windshaft
T8 = math.tan(math.pi / 8)


def ap(z):
    """Half the distance between opposite walls at height z: the mill narrows towards the top."""
    if z < ZT:
        return 1.62 + (1.5 - 1.62) * (z - Z1) / (ZS - Z1)
    return 1.33 + (0.97 - 1.33) * (z - ZT) / (ZC - ZT)


def side(k):
    a = (-90 + 45 * k) * D2R
    return V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)


def nrm(k, z):
    n, _ = side(k)
    dz = 0.01
    return (n + Z * ((ap(z - dz) - ap(z + dz)) / (2 * dz))).normalized()


def at(k, u, z, d=0.0):
    """A point on side k (0 is the front, then anticlockwise): u to the side, at height z, d out from the wall."""
    n, t = side(k)
    return C + n * ap(z) + t * u + Z * z + nrm(k, z) * d


def wall(k):
    return lambda u, z: (at(k, u, z), nrm(k, z))


def halfw(z, gap=0.006, d=0.0):
    return (ap(z) + d) * T8 - gap


def on_wall(k, u, z, d=0.0):
    """A frame on side k: x to the right as you look at it, y up along the wall, z out."""
    _, t = side(k)
    n = nrm(k, z)
    return frame(at(k, u, z, d), t, n.cross(t), n)


def bx(x0, x1, y0, y1, z0, z1, step=0.4, sh=None, bev=0.0):
    return (sh or Fine()).box(V(x0, y0, z0), V(x1, y1, z1), bev, step=step)


def sb(sh, x0, x1, y0, y1, z0, z1, bev=0.0, fr=None):
    """A plain box for the look or for decoration, in the axes of fr."""
    return Shape.box(sh, V(x0, y0, z0), V(x1, y1, z1), bev, fr)


def octo(sh, a, z0, z1, hole=0.0):
    """An eight-sided slab round the mill's axis, a from its middle to each side."""
    pts = []
    for k in range(8):
        n, t = side(k)
        pts.append(C + n * a + t * (a * T8) + Z * z0)
    return sh.prism(pts, Z * (z1 - z0))


# ===================================================================== the land =====================================================================
G = 0.006
XS = (GX0, -0.65, WX, GX1)


def land():
    for i, (x0, x1) in enumerate(zip(XS, XS[1:])):
        for s, y0, y1 in ((-1, -GY, 0), (1, 0, GY)):
            a, b, c, d = x0 + (G if i else 0), x1 - (G if i < 2 else 0), y0 + (G if s > 0 else 0), y1 - (G if s < 0 else 0)
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            top = G1 if i < 2 else 0.72
            q = part('clay', 'clay', bx(a, b, c, d, G0, top), bev=0.03)
            # layers of peat and sand in the cut faces, and stones
            for m, z0, z1 in (('clay_b', 0.62, 0.72), ('clay_c', 0.36, 0.43)):
                st = Shape()
                faces = [(V(a, s * GY, 0), X, b - a, Y * s)]
                if i == 0:
                    faces.append((V(GX0, c, 0), Y, d - c, -X))
                if i == 2:
                    faces.append((V(GX1, c, 0), Y, d - c, X))
                for o, ex, ln, n in faces:
                    N = max(6, round(ln / 0.16))
                    for zz, w in ((z0, z1 - z0),):
                        pts = []
                        for k in range(N + 1):
                            p = o + ex * (0.03 + (ln - 0.06) * k / N) + n * 0.004
                            q0 = p.x + p.y
                            wob = 0.035 * math.sin(q0 * 2.3 + z0 * 20) + 0.02 * math.sin(q0 * 6.1 + z0 * 9)
                            pts.append((p + Z * (zz + wob), p + Z * (zz + w + wob * 0.6 + 0.012 * math.sin(q0 * 11))))
                        vs = [(st.bm.verts.new(p), st.bm.verts.new(r)) for p, r in pts]
                        for e, f in zip(vs, vs[1:]):
                            st.bm.faces.new((e[0], f[0], f[1], e[1]))
                deco(q, m, st)['decal'] = 1
            rk = Shape()
            for _ in range(4):
                u = RND.uniform(a + 0.2, b - 0.2)
                z = RND.uniform(0.32, 0.6)
                if i == 0 and RND.random() < 0.5:
                    rk.blob(V(GX0 + 0.01, RND.uniform(c + 0.2, d - 0.2), z), (0.03, RND.uniform(0.05, 0.1), RND.uniform(0.03, 0.06)), seg=8, rings=5)
                else:
                    rk.blob(V(u, s * (GY - 0.01), z), (RND.uniform(0.05, 0.1), 0.03, RND.uniform(0.03, 0.06)), seg=8, rings=5)
            deco(q, 'stone', rk)
            # screws: underneath, on the cut faces, and under the grass
            for yy, mc in ((y0 + (y1 - y0) * 0.3, 0), (y0 + (y1 - y0) * 0.7, 0.2)):
                scr(q, V(xm, yy, G0), -Z, True, mc)
            zz = 0.53 if i < 2 else 0.48
            scr(q, V(xm, s * GY, zz), Y * s, True)
            if i != 1:
                sx = -1 if i == 0 else 1
                scr(q, V(GX0 if i == 0 else GX1, ym - 0.75, zz), X * sx)
                scr(q, V(GX0 if i == 0 else GX1, ym + 0.75, zz), X * sx, min_cx=0.5)
            anchor(q, V(xm, ym + 0.3 * s, top), Z)
            if i < 2:
                turf(i, s, a, b, c, d)
            else:
                ditch(s, a, b, c, d)


TURF = {}


def meadow(x, y):
    return GT - 0.006 + 0.012 * math.sin(x * 3.1 + 1) * math.sin(y * 2.7)


def turf(i, s, a, b, c, d):
    e = b - (0.1 if i == 1 else 0)
    f = Fine()
    f.px.box(V(a, c, G1 + 0.008), V(b, d, GT), 0)
    f.look(lambda q: q.box(V(a, c, G1 + 0.008), V(b if i == 0 else e, d, GT - 0.02), 0))

    def top(q):
        # a gently bumpy meadow, rounded off at the outer edges and down the bank of the ditch
        nx, ny = 16, 18
        vs = []
        for kx in range(nx + 1):
            row = []
            for ky in range(ny + 1):
                x, y = a + (b - a) * kx / nx, c + (d - c) * ky / ny
                edge = min(abs(x - GX0) if i == 0 else 9, abs(abs(y) - GY))
                z = meadow(x, y) - 0.05 * max(0, 1 - edge / 0.12) ** 2
                if i == 1:
                    z -= 0.13 * max(0, 1 - (b - x) / 0.2) ** 1.5
                row.append(q.bm.verts.new(V(x, y, min(z, GT))))
            vs.append(row)
        rim = [vs[k][0] for k in range(nx + 1)] + [vs[nx][k] for k in range(1, ny + 1)] + [vs[k][ny] for k in range(nx - 1, -1, -1)] + [vs[0][k] for k in range(ny - 1, 0, -1)]
        for kx in range(nx):
            for ky in range(ny):
                q.bm.faces.new((vs[kx][ky], vs[kx + 1][ky], vs[kx + 1][ky + 1], vs[kx][ky + 1])).smooth = True
        lo = [q.bm.verts.new(V(v.co.x, v.co.y, G1 + 0.008)) for v in rim]
        for k in range(len(rim)):
            j = (k + 1) % len(rim)
            q.bm.faces.new((rim[k], lo[k], lo[j], rim[j]))
        q.bm.faces.new(lo)
    f2 = Fine()
    f2.px = f.px
    f.bm.free()
    f2.look(top)
    t = part('turf', 'grass', f2)
    TURF[i, s] = t
    # tussocks of longer grass, gathered in a few places
    tu = Shape()
    spots = [(RND.uniform(a + 0.3, b - 0.4), RND.uniform(c + 0.3, d - 0.3)) for _ in range(5)]
    for _ in range(26):
        sx, sy = RND.choice(spots)
        x, y = min(b - 0.25, max(a + 0.12, RND.gauss(sx, 0.28))), min(d - 0.12, max(c + 0.12, RND.gauss(sy, 0.28)))
        if (V(x, y, 0) - C).length < 1.85 or (abs(x - C.x) < 0.5 and y < C.y):
            continue
        for _ in range(5):
            h, an = RND.uniform(0.07, 0.16), RND.uniform(0, 6.28)
            p = V(x + RND.uniform(-0.04, 0.04), y + RND.uniform(-0.04, 0.04), GT - 0.01)
            w = V(-math.sin(an), math.cos(an), 0) * 0.013
            tip = p + V(math.cos(an) * h * 0.4, math.sin(an) * h * 0.4, h)
            v = [tu.bm.verts.new(p - w), tu.bm.verts.new(p + w), tu.bm.verts.new(tip)]
            tu.bm.faces.new(v)
    deco(t, 'grass_b', tu)['decal'] = 1
    dz = Shape()
    for _ in range(9):
        x, y = RND.uniform(a + 0.2, b - 0.35), RND.uniform(c + 0.2, d - 0.2)
        if (V(x, y, 0) - C).length < 1.9 or (abs(x - C.x) < 0.5 and y < C.y):
            continue
        dz.cyl(V(x, y, GT + 0.02), 0.028, 0.018, seg=7)
    deco(t, 'white', dz)
    # the clay's own anchors sit at (xm, ym +- 0.3); the screws of the turf stay clear of what stands on it
    if s < 0:
        # a path of worn cobbles to the door
        pth, bed = Shape(), Shape()
        wind = lambda y: 0.1 * math.sin(y * 2.2)  # noqa: E731
        ys = [-GY + 0.06 + (C.y - 2.17 + GY - 0.06) * q / 10 for q in range(11)]
        rows = [[V(x, y, meadow(x, y) + 0.008) for x in [max(a, min(b, C.x + wind(y) - 0.43 + 0.86 * q / 8)) for q in range(9)]] for y in ys]
        rows = [[bed.bm.verts.new(v) for v in w] for w in rows]
        for u, v in zip(rows, rows[1:]):
            for q in range(8):
                if u[q + 1].co.x - u[q].co.x > 1e-4 or v[q + 1].co.x - v[q].co.x > 1e-4:
                    bed.bm.faces.new((u[q], u[q + 1], v[q + 1], v[q]))
        deco(t, 'clay_c', bed)['decal'] = 1
        y, k = -GY + 0.12, 0
        while y < C.y - 2.2:
            x = C.x - 0.42 + (0.05 if k % 2 else 0) + wind(y)
            k += 1
            while x < C.x + 0.3 + wind(y):
                w = RND.uniform(0.1, 0.15)
                p = V(x + w / 2, y + RND.uniform(-0.012, 0.012), 0)
                x += w + 0.004
                if not a < p.x < b:
                    continue
                n, r1, r2, o = 8, w * 0.54, RND.uniform(0.055, 0.062), RND.uniform(0, 1)
                rim = [(math.cos(o + 2 * math.pi * q / n), math.sin(o + 2 * math.pi * q / n)) for q in range(n)]
                lo = [pth.bm.verts.new(V(p.x + u * r1, p.y + v * r2, meadow(p.x, p.y) - 0.006)) for u, v in rim]
                hi = [pth.bm.verts.new(V(p.x + u * r1 * 0.78, p.y + v * r2 * 0.78, meadow(p.x, p.y) + 0.024)) for u, v in rim]
                pth.bm.faces.new(hi)
                for q in range(n):
                    pth.bm.faces.new((lo[q], lo[(q + 1) % n], hi[(q + 1) % n], hi[q])).smooth = True
            y += 0.115
        deco(t, 'path', pth)


def ditch(s, a, b, c, d):
    f = Fine()
    f.px.box(V(a, c, 0.728), V(b, d, WT), 0)

    def look(q):
        nx, ny = 10, 24
        P = [[V(a + (b - a) * i / nx, c + (d - c) * j / ny, 0) for j in range(ny + 1)] for i in range(nx + 1)]
        for r in P:
            for p in r:
                p.z = WT - 0.008 + 0.007 * math.sin(p.y * 5 + p.x * 2.4) + 0.005 * math.sin(p.x * 9 - p.y * 3)
        K.slab_into(q.bm, P, [[V(p.x, p.y, 0.728) for p in r] for r in P])
    f.look(look)
    w = part('water', 'water', f)
    scr(w, V(b, s * 0.55, 0.865), X)
    scr(w, V((a + b) / 2 + 0.4, s * GY, 0.865), Y * s, min_cx=0.3)
    # light on the ripples, water lilies, and reeds along the bank
    gl = Shape()
    for _ in range(9):
        x, y = RND.uniform(a + 0.3, b - 0.25), RND.uniform(c + 0.2, d - 0.2)
        l, h = RND.uniform(0.1, 0.26), RND.uniform(0.012, 0.022)
        v = [gl.bm.verts.new(V(x + l * math.cos(t) * 0.35, y + l * math.sin(t), WT + 0.008)) for t in (k * math.pi / 5 for k in range(10))]
        gl.bm.faces.new(v)
    deco(w, 'water_b', gl)['decal'] = 1
    ly, fl = Shape(), Shape()
    for x, y, r in ((3.2, s * 2.55, 0.12), (3.02, s * 2.8, 0.09), (3.34, s * 2.86, 0.1)):
        pts = [V(x, y, WT + 0.012)] + [V(x + r * math.cos(t), y + r * math.sin(t), WT + 0.014) for t in (0.35 + k * (2 * math.pi - 0.7) / 12 for k in range(13))]
        ly.bm.faces.new([ly.bm.verts.new(p) for p in pts])
    fl.blob(V(3.2, s * 2.55, WT + 0.045), (0.045, 0.045, 0.035), seg=8, rings=5)
    deco(w, 'grass_b', ly)['decal'] = 1
    deco(w, 'tulip_c', fl)
    rd, ct = Shape(), Shape()
    for y0 in ((-2.9, -2.0, -0.35) if s < 0 else (0.45, 1.9, 2.95)):
        for _ in range(9):
            x, y = a + RND.uniform(0.04, 0.2), y0 + RND.gauss(0, 0.13)
            y = min(d - 0.05, max(c + 0.05, y))
            h, an = RND.uniform(0.35, 0.72), RND.uniform(-0.6, 0.6)
            top = V(x + 0.12 * h * math.cos(an), y + 0.2 * h * math.sin(an), WT + h)
            rd.tube([V(x, y, WT - 0.03), V(x, y, WT).lerp(top, 0.55), top], [0.011, 0.009, 0.003], seg=4)
            if RND.random() < 0.35:
                ct.tube([top - Z * 0.02, top + Z * 0.1], [0.021, 0.021], seg=6)
    deco(w, 'reed', rd)
    deco(w, 'cattail', ct)


# ===================================================================== the brick base =====================================================================
def shield(k, z0, z1, thick, gap=0.006):
    """The plain slab of one wall: the collision shape, and what the bricks or the reed lie on."""
    f = Fine()
    K.shell(f, lambda p, z: at(k, p * halfw(z, gap), z), lambda p, z: at(k, p * halfw(z, gap, -thick), z, -thick), (-1, 1), (z0, z1), (4, 5), (1, 1))
    return f


def brickwork():
    for k in range(8):
        w = part('brick_wall', 'mortar', shield(k, Z1, ZS - 0.008, 0.16))
        sh = [Shape(), Shape(), Shape()]
        zd = Z1 + 1.2
        hole = {0: (0.33, Z1, zd), 2: (0.27, 1.72, 2.4), 4: (0.27, 1.72, 2.4), 6: (0.27, 1.72, 2.4)}.get(k)
        K.slates(sh, wall(k), lambda z: halfw(z, 0.004), Z1 + 0.16, ZS - 0.17, 0.2, 0.078, 0.013, 0.013, (0.62, 0.24, 0.14), RND,
                 skip=(lambda a, b, c, d: hole and b > -hole[0] and a < hole[0] and d > hole[1] and c < hole[2]))
        for m, q in zip(('brick', 'brick_b', 'brick_c'), sh):
            deco(w, m, q)
        # a plinth of hard stone, and a course of upright bricks under the gallery
        st = Shape()
        for a, b in ((-1, 1),):
            z0, z1 = Z1, Z1 + 0.15
            K.slab_into(st.bm, [[at(k, p * halfw(z, 0.003, 0.03), z, 0.03) for z in (z0, z1)] for p in (a, 0, b)], [[at(k, p * halfw(z, 0.003), z, -0.01) for z in (z0, z1)] for p in (a, 0, b)], False)
        if k == 0:
            st.bm.free()
            st = Shape()
            for q0, q1 in ((-1, -0.52), (0.52, 1)):
                K.slab_into(st.bm, [[at(k, p * halfw(z, 0.003, 0.03), z, 0.03) for z in (Z1, Z1 + 0.15)] for p in (q0, q1)], [[at(k, p * halfw(z, 0.003), z, -0.01) for z in (Z1, Z1 + 0.15)] for p in (q0, q1)], False)
        deco(w, 'stone', st)
        so = Shape()
        K.slates([so], wall(k), lambda z: halfw(z, 0.004), ZS - 0.165, ZS - 0.012, 0.076, 0.153, 0.012, 0.024, (1,), RND, stagger=0)
        deco(w, 'brick_b', so)
        if k == 0:
            door(w)
        elif k in (2, 4, 6):
            window(w, k, 2.06, 0.5, 0.6, arch=True)
            scr(w, at(k, -0.27, 1.5, 0.012), nrm(k, 1.5), True)
            scr(w, at(k, 0.27, 1.5, 0.012), nrm(k, 1.5), min_cx=0.2)
        else:
            scr(w, at(k, 0, 1.6, 0.012), nrm(k, 1.6), True)
            scr(w, at(k, 0, 2.2, 0.012), nrm(k, 2.2))
        if k % 2:
            post(k, Z1 + 0.147, ZS - 0.01, 0.16, 1.9)
        # iron wall anchors, as on every old mill
        if k % 2:
            ia = Shape()
            for u in (-0.42, 0.42):
                fr = on_wall(k, u, 2.42, 0.016)
                bar(ia, fr @ V(-0.05, -0.1, 0), fr @ V(0.05, 0.1, 0), 0.02, 0.016, side=side(k)[1])
                bar(ia, fr @ V(0.05, -0.1, 0), fr @ V(-0.05, 0.1, 0), 0.02, 0.016, side=side(k)[1])
            deco(w, 'iron', ia)
    f = part('ground_floor', 'brick_c', octo(Fine(), 1.3, Z1, Z1 + 0.14), bev=0.01)
    jn = Shape()
    for q in range(-5, 6):
        y = q * 0.23
        hw = min(1.27, 1.27 - max(0, abs(y) - 1.27 * T8))
        sb(jn, C.x - hw, C.x + hw, C.y + y - 0.007, C.y + y + 0.007, Z1 + 0.135, Z1 + 0.143)
        sb(jn, C.x + y - 0.007, C.x + y + 0.007, C.y - hw, C.y + hw, Z1 + 0.135, Z1 + 0.143)
    deco(f, 'mortar', jn)['decal'] = 1
    scr(f, C + V(0.05, 0.02, Z1 + 0.14), Z)
    scr(f, C + V(0.0, -0.85, Z1 + 0.14), Z, min_cx=0.3)
    for (i, s), p in (((0, -1), V(-1.1, -0.5, GT)), ((0, 1), V(-1.1, 0.9, GT)), ((1, -1), V(-0.2, -0.4, GT)), ((1, 1), V(0.1, 0.9, GT))):
        anchor(TURF[i, s], p, Z)


def post(k, z0, z1, d, za):
    """An oak post against the inside of a wall, held by a screw that the wall hides."""
    f = Fine()
    d += 0.007
    K.shell(f, lambda p, z: at(k, p * 0.17, z, -d), lambda p, z: at(k, p * 0.17, z, -d - 0.17), (-1, 1), (z0, z1), (1, 4), (1, 1))
    p = part('oak_post', 'oak', f, bev=0.012)
    anchor(p, at(k, 0, za, -d), nrm(k, za))
    return p


def door(host):
    fr = on_wall(0, 0, Z1 + 0.6)
    f = Fine().box(V(-0.31, -0.592, 0.002), V(0.31, 0.56, 0.15), 0, fr, step=0.3)
    d = part('door', 'paint', f, bev=0.014)
    w, tr, ir, st = Shape(), Shape(), Shape(), Shape()
    for x in (-0.31, 0.27):
        sb(w, x - 0.025, x + 0.065, -0.592, 0.6, 0.0, 0.165, 0.008, fr)
    sb(w, -0.335, 0.335, 0.52, 0.61, 0.0, 0.17, 0.008, fr)
    deco(d, 'trim', w)
    # a door in two halves, each with a white hourglass on it, as on mills and farms
    for y0, y1 in ((-0.56, -0.06), (-0.02, 0.5)):
        for a, b in (((-0.24, y0 + 0.02), (0.24, y1 - 0.02)), ((0.24, y0 + 0.02), (-0.24, y1 - 0.02))):
            bar(tr, fr @ V(a[0], a[1], 0.153), fr @ V(b[0], b[1], 0.153), 0.034, 0.012, side=X)
    sb(st, -0.268, 0.244, -0.052, -0.03, 0.15, 0.154, 0, fr)
    for x in (-0.13, 0, 0.13):
        sb(st, x - 0.004, x + 0.004, -0.56, 0.5, 0.15, 0.152, 0, fr)
    deco(d, 'black', st)
    deco(d, 'trim', tr)
    for y in (-0.45, -0.14, 0.08, 0.4):
        sb(ir, -0.29, -0.02, y - 0.016, y + 0.016, 0.158, 0.17, 0, fr)
    ir.cyl(fr @ V(0.2, -0.13, 0.18), 0.02, 0.05, axis=nrm(0, 2), seg=8)
    K.torus(ir, fr @ V(0.2, 0.1, 0.17), 0.035, 0.008, axis=nrm(0, 2), seg=12, ring=5)
    deco(d, 'iron', ir)
    scr(d, fr @ V(0, 0.36, 0.158), nrm(0, 2), True)
    scr(d, fr @ V(0, -0.17, 0.158), nrm(0, 2))
    anchor(host, at(0, 0, Z1 + 0.42), nrm(0, 1.6))
    ms = Fine().box(V(C.x - 0.42, C.y - 2.2, GT - 0.004), V(C.x + 0.42, C.y - 1.72, GT + 0.15), 0, step=0.3)
    ms = part('doorstep', 'stone', ms, bev=0.025)
    scr(ms, V(C.x - 0.27, C.y - 2.05, GT + 0.15), Z, True)
    ar = Shape()
    for q in range(-4, 5):
        an = q * 5.2 * D2R
        o = on_wall(0, math.sin(an) * 0.95, Z1 + 1.24 - 0.9 + math.cos(an) * 0.95, 0) @ Matrix.Rotation(-an, 4, 'Z')
        sb(ar, -0.037, 0.037, 0, 0.17, -0.004, 0.03, 0, o)
    deco(host, 'brick_c', ar)
    fd = on_wall(0, 0, 2.61, 0.0)
    deco(host, 'stone', sb(Shape(), -0.27, 0.27, -0.09, 0.09, 0, 0.04, 0.01, fd))
    text(d, 'black', '1783', on_wall(0, 0, 2.61, 0.04), 0.1, host)


def text(d, m, s, fr, h, host=None, depth=0.012, fat=0.002, spacing=1.1):
    return deco(host or d, m, K.letters(Shape(), s, fr, h, depth, fat, spacing))


def window(host, k, z, w, h, arch=False, min_cx=0.0, shutters=False):
    """A small-paned window with a painted sill, screwed over an anchor of its wall."""
    fr = on_wall(k, 0, z)
    f = Fine().box(V(-w / 2, -h / 2, 0.002), V(w / 2, h / 2, 0.148), 0, fr, step=0.3)
    o = part('window', 'trim', f, min_cx, bev=0.014)
    gl, br, sl = Shape(), Shape(), Shape()
    sb(gl, -w / 2 + 0.055, w / 2 - 0.055, -h / 2 + 0.06, h / 2 - 0.055, 0.14, 0.15, 0, fr)
    for x in (-(w - 0.11) / 6, (w - 0.11) / 6):
        sb(br, x - 0.009, x + 0.009, -h / 2 + 0.05, h / 2 - 0.05, 0.144, 0.162, 0, fr)
    for q in (1, 2, 3):
        y = -h / 2 + 0.055 + (h - 0.11) * q / 4
        sb(br, -w / 2 + 0.05, w / 2 - 0.05, y - 0.009, y + 0.009, 0.144, 0.162, 0, fr)
    sb(sl, -w / 2 - 0.05, w / 2 + 0.05, -h / 2 - 0.06, -h / 2 + 0.01, 0.01, 0.21, 0.01, fr)
    deco(o, 'glass', gl)
    deco(o, 'trim', br)
    deco(o, 'paint', sl)
    if arch:
        ar = Shape()
        for q in range(-3, 4):
            an = q * 6 * D2R
            g = on_wall(k, math.sin(an) * 0.75, z + h / 2 + 0.01 - 0.72 + math.cos(an) * 0.75, 0) @ Matrix.Rotation(-an, 4, 'Z')
            sb(ar, -0.034, 0.034, 0, 0.14, -0.004, 0.03, 0, g)
        deco(host, 'brick_c', ar)
    scr(o, fr @ V(0, 0, 0.158), nrm(k, z), True, min_cx)
    anchor(host, fr @ V(0, 0, 0), nrm(k, z))
    return o


# ===================================================================== the gallery =====================================================================
def gallery():
    A0, A1 = 1.37, 2.5
    for k in range(8):
        n, t = side(k)
        g = 0.006
        pts = [C + n * a + t * (s * (a * T8 - g)) + Z * ZS for a, s in ((A0, -1), (A1, -1), (A1, 1), (A0, 1))]
        f = Fine()
        f.px.prism(pts, Z * (ZT - ZS))

        def look(q):
            # separate boards, with a gap between them, on two joists
            nb = 8
            for j in range(nb):
                a0 = A0 + (A1 - A0) * j / nb + 0.007
                a1 = A0 + (A1 - A0) * (j + 1) / nb - 0.007
                z1 = ZT - RND.uniform(0, 0.008)
                q.prism([C + n * a + t * (s * (a * T8 - g)) + Z * (ZT - 0.06) for a, s in ((a0, -1), (a1, -1), (a1, 1), (a0, 1))], Z * (z1 - ZT + 0.06), 0.006)
        f.look(look)
        p = part('gallery', 'floor', f)
        j = Shape()
        for a in (1.55, 2.38):
            bar(j, C + n * a - t * (a * T8 - 0.04) + Z * (ZS + 0.04), C + n * a + t * (a * T8 - 0.04) + Z * (ZS + 0.04), 0.09, 0.08, side=n)
        for s in (-1, 1):
            u = s * 0.4
            bar(j, C + n * 1.4 + t * u + Z * (ZS + 0.02), C + n * 2.44 + t * u + Z * (ZS + 0.02), 0.08, 0.09, side=t)
            bar(j, at(k, u, 2.12, 0.02), C + n * 2.3 + t * u + Z * (ZS - 0.01), 0.075, 0.075, side=t)
            bar(j, at(k, u, 1.98, 0.035), at(k, u, ZS - 0.02, 0.035), 0.08, 0.05, side=t)
        deco(p, 'wood_b', j)
        # the railing: posts, two rails and a handrail, white with green caps
        r, cp = Shape(), Shape()
        a = A1 - 0.06
        for q in range(4):
            u = (-1 + 2 * q / 3) * (a * T8 - 0.06)
            if q == 3:
                continue
            c = C + n * a + t * u + Z * ZT
            bar(r, c - Z * 0.02, c + Z * 0.42, 0.05, 0.05, side=n)
        e = a * T8 - 0.005
        for h, w in ((0.15, 0.028), (0.28, 0.028)):
            bar(r, C + n * a - t * e + Z * (ZT + h), C + n * a + t * e + Z * (ZT + h), 0.03, w, side=n)
        bar(cp, C + n * a - t * (e + 0.012) + Z * (ZT + 0.425), C + n * a + t * (e + 0.012) + Z * (ZT + 0.425), 0.09, 0.035, side=n)
        deco(p, 'trim', r)
        deco(p, 'paint', cp)
        for u, mc in ((-0.42, 0), (0.42, 0.3)):
            scr(p, C + n * 1.98 + t * u + Z * ZT, Z, not mc, mc)


# ===================================================================== the thatched body =====================================================================
def body():
    for tier, (z0, z1) in enumerate(((ZT + 0.03, ZM - 0.006), (ZM + 0.006, ZC))):
        for k in range(8):
            f = shield(k, z0, z1, 0.18, 0.004)
            f.bm.free()
            f.bm = bmesh.new()
            K.shell(f2 := Shape(), lambda p, z: at(k, p * halfw(z, 0.006), z, -0.008), lambda p, z: at(k, p * halfw(z, 0.006, -0.18), z, -0.18), (-1, 1), (z0, z1), (2, 4))
            me = bpy.data.meshes.new('tmp')
            f2.bm.to_mesh(me)
            f2.bm.free()
            f.bm.from_mesh(me)
            K.thatch(f, wall(k), lambda z: halfw(z, 0.002, 0.02), z0, z1, 0.05, 0.3 if tier else 0.29, seed=k * 3.7 + tier * 11)
            p = part('thatch_' + ('upper' if tier else 'lower'), 'thatch', f)
            lift = 0.03
            if not tier:
                if k in (0, 4):
                    window(p, k, 3.92, 0.44, 0.52)
                    scr(p, at(k, 0, 3.4, lift), nrm(k, 3.4))
                else:
                    scr(p, at(k, 0, 3.42, lift), nrm(k, 3.42), k % 2 == 0)
                    scr(p, at(k, 0, 4.12, lift), nrm(k, 4.12), min_cx=0.15)
            else:
                if k in (2, 6):
                    window(p, k, 5.25, 0.38, 0.44)
                else:
                    scr(p, at(k, 0, 4.82, lift), nrm(k, 4.82), k % 2 == 0)
                    scr(p, at(k, 0, 5.5, lift), nrm(k, 5.5), min_cx=0.25)
    for k in (1, 3, 5, 7):
        p = post(k, ZT + 0.006, ZC - 0.01, 0.18, 3.7)
        anchor(p, at(k, 0, 5.56, -0.187), nrm(k, 5.56))


# ===================================================================== inside =====================================================================
def planks(name, m, a, z0, z1, hole=0):
    p = part(name, m, octo(Fine(), a, z0, z1), bev=0.01)
    jn = Shape()
    for q in range(-7, 8):
        y = q * 0.165
        if abs(y) > a - 0.04:
            continue
        hw = min(a, a - max(0, abs(y) - a * T8)) - 0.02
        sb(jn, C.x - hw, C.x + hw, C.y + y - 0.006, C.y + y + 0.006, z1 - 0.004, z1 + 0.003)
    deco(p, 'wood_b', jn)['decal'] = 1
    return p


def cog_wheel(sh, teeth, c, axis, r, n, size, out=None):
    """Wooden pegs round a wheel: out along its rim, or along out (a crown wheel)."""
    q = Vector(axis).normalized().to_track_quat('Z', 'Y')
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        d = q @ V(math.cos(a), math.sin(a), 0)
        t = q @ V(-math.sin(a), math.cos(a), 0)
        if out is None:
            p0, p1 = c + d * (r - 0.02), c + d * (r + size)
        else:
            p0 = c + d * (r - 0.05)
            p1 = p0 + Vector(out) * size
        bar(teeth, p0, p1, 0.045, 0.05, side=t)
    return sh


def sack(c, name='sack', m='sack', r=0.2, h=0.42, min_cx=0.0, host=None):
    """A full sack, sewn shut across the top, with two ears to lift it by."""
    f = Fine()
    f.px.box(c + V(-r * 0.95, -r * 0.85, 0.0), c + V(r * 0.95, r * 0.85, h), 0)
    tn = RND.uniform(-0.4, 0.4)

    def shape(v):
        lv = abs(v.z) ** 4
        k = 1 / max(0.35, (1 - v.z * v.z) ** 0.5) * (1 - 0.3 * lv) if abs(v.z) < 0.98 else 0.0
        k = min(k, 1.9)
        x, y = v.x * k, v.y * k * 0.9
        x, y = x * math.cos(tn) - y * math.sin(tn), x * math.sin(tn) + y * math.cos(tn)
        return V(x + 0.05 * math.sin(v.z * 7 + y * 4), y + 0.04 * math.sin(v.z * 9 + x * 5), v.z)
    f.look(lambda q: q.blob(c + V(0, 0, h * 0.5), (r * 0.98, r * 0.98, h * 0.5), seg=20, rings=14, shape=shape))
    p = part(name, m, f, min_cx)
    e = Shape()
    d = V(math.cos(tn), math.sin(tn), 0)
    for q in (-1, 1):
        e.blob(c + d * (q * r * 0.7) + Z * (h * 0.93), (0.04, 0.036, 0.045), seg=8, rings=6)
    deco(p, m, e)
    tie = Shape()
    for q in (-1, 1):
        K.torus(tie, c + d * (q * r * 0.68) + Z * (h * 0.88), 0.038, 0.01, axis=d * q * 0.6 + Z, seg=10, ring=5)
    deco(p, 'rope', tie)
    scr(p, c + Z * h, Z, True, min_cx)
    if host:
        anchor(host, c - Z * 0.007, Z, min_cx=min_cx)
    return p


def ground_room():
    z = Z1 + 0.147
    fl = bpy.data.objects['ground_floor']
    sack(C + V(-0.72, 0.38, z), host=fl)
    sack(C + V(-0.3, 0.72, z), host=fl)
    sack(C + V(0.26, 0.86, z), min_cx=0.25, host=fl)
    # the miller, dusted with flour, with a broom
    c = C + V(-0.42, -0.42, z)
    m = K.figure(B, 'miller', 'smock', c, 0.8)
    hat = Shape().blob(c + V(0, 0, 0.77), (0.1, 0.1, 0.05), seg=16, rings=8).cyl(c + V(0, -0.01, 0.75), 0.088, 0.035, seg=16)
    deco(m, 'white', hat)
    ap_ = Shape()
    ap_.blob(c + V(0, -0.075, 0.33), (0.1, 0.055, 0.17), seg=14, rings=9)
    deco(m, 'linen', ap_)
    br = Shape().tube([c + V(0.2, -0.09, 0.12), c + V(0.19, -0.07, 0.78)], [0.012, 0.012], seg=6)
    deco(m, 'wood', br)
    deco(m, 'reed', Shape().cyl(c + V(0.2, -0.09, 0.07), 0.07, 0.14, r2=0.022, seg=10))
    scr(m, c + V(0, 0, 0.82), Z, True)
    # the scales, with an iron weight
    c = C + V(0.62, 0.42, z)
    f = Fine()
    f.px.box(c + V(-0.26, -0.22, 0), c + V(0.26, 0.22, 0.17), 0).box(c + V(-0.06, 0.1, 0.15), c + V(0.06, 0.2, 0.95), 0)
    f.look(lambda q: q.box(c + V(-0.25, -0.21, 0.03), c + V(0.25, 0.21, 0.17), 0.012).box(c + V(-0.04, 0.12, 0.1), c + V(0.04, 0.2, 0.92), 0.01).box(c + V(-0.22, 0.13, 0.85), c + V(0.22, 0.19, 0.92), 0.01))
    p = part('scales', 'wood', f)
    s = Shape()
    for x in (-0.2, 0.2):
        s.cyl(c + V(x, -0.16, 0.03), 0.035, 0.04, axis=X, seg=10).cyl(c + V(x, 0.16, 0.03), 0.035, 0.04, axis=X, seg=10)
        s.tube([c + V(x, 0.16, 0.86), c + V(x, 0.16, 0.62)], [0.008, 0.008], seg=5)
    s.cyl(c + V(0.2, 0.16, 0.56), 0.055, 0.13, r2=0.04, seg=12)
    s.cyl(c + V(-0.2, 0.16, 0.61), 0.09, 0.02, seg=14)
    deco(p, 'iron', s)
    scr(p, c + V(0, -0.06, 0.17), Z)
    anchor(fl, c + V(0, -0.02, -0.008), Z)
    # a barrel of oats, and the cat on it
    c = C + V(0.5, -0.5, z)
    pr = [(0.2, 0), (0.235, 0.12), (0.245, 0.24), (0.235, 0.36), (0.2, 0.48)]
    f = K.turned(Fine(), pr, c, seg=20, coarse=14)
    p = part('barrel', 'oak', f)
    hb = Shape()
    for zz, r in ((0.05, 0.217), (0.15, 0.242), (0.33, 0.242), (0.43, 0.217)):
        K.hoop(hb, [(r - 0.01, -0.018), (r + 0.008, -0.018), (r + 0.008, 0.018), (r - 0.01, 0.018)], c + Z * zz, seg=20)
    deco(p, 'iron', hb)
    anchor(p, c + Z * 0.48, Z)
    anchor(fl, c - Z * 0.008, Z)
    q = c + Z * 0.486
    f = Fine()
    f.px.box(q + V(-0.17, -0.2, 0), q + V(0.17, 0.2, 0.2), 0)
    f.look(lambda s_: K.blend(s_, [(q + V(0.02, 0.05, 0.09), (0.15, 0.13, 0.09)), (q + V(-0.06, -0.09, 0.13), (0.08, 0.075, 0.07)), (q + V(0.1, -0.06, 0.05), (0.12, 0.05, 0.045))], 0.035))
    cat = part('cat', 'cat', f)
    e = Shape()
    for s_ in (-1, 1):
        e.cyl(q + V(-0.06 + s_ * 0.04, -0.085, 0.2), 0.024, 0.06, r2=0.003, seg=6)
    deco(cat, 'cat', e)
    deco(cat, 'white', Shape().blob(q + V(-0.065, -0.155, 0.115), (0.032, 0.02, 0.024), seg=8, rings=6))
    deco(cat, 'black', Shape().blob(q + V(-0.088, -0.153, 0.148), (0.012, 0.006, 0.005), seg=6, rings=4).blob(q + V(-0.035, -0.153, 0.148), (0.012, 0.006, 0.005), seg=6, rings=4).blob(q + V(-0.064, -0.172, 0.126), (0.007, 0.005, 0.005), seg=6, rings=4))
    scr(cat, q + V(0.03, 0.06, 0.175), Z)


def stone_floor():
    f = planks('stone_floor', 'floor', 1.34, ZS, ZT)
    scr(f, C + V(0.0, -0.55, ZT), Z)
    scr(f, C + V(0.0, 0.85, ZT), Z, min_cx=0.2)
    z = ZT + 0.008
    for s in (-1, 1):
        c = C + V(s * 0.57, 0, z)
        # bedstone, tub with the runner stone in it, hopper with grain
        b = part('bedstone', 'millstone', K.turned(Fine(), [(0.4, 0), (0.41, 0.02), (0.41, 0.17), (0.4, 0.19)], c, seg=28, coarse=16))
        anchor(f, c - Z * 0.008, Z)
        gr = Shape()
        for k in range(12):
            a = k * 30 * D2R
            d, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
            bar(gr, c + t * 0.05 + d * 0.06 + Z * 0.19, c + t * 0.05 + d * 0.38 + Z * 0.19, 0.014, 0.008, side=t)
        deco(b, 'iron', gr)['decal'] = 1
        anchor(b, c + V(0, 0, 0.19), Z)
        t = Fine()
        t.px.cyl(c + Z * 0.38, 0.44, 0.36, seg=12)
        t.look(lambda q: [q.box(V(0.0, -0.105, 0), V(0.03, 0.105, 0.36), 0.006, frame(c + Z * 0.2 + V(math.cos(a), math.sin(a), 0) * 0.41, V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0), Z)) for a in (k * 30 * D2R for k in range(12))])
        t.look(lambda q: q.cyl(c + Z * 0.38, 0.425, 0.352, seg=12))
        t = part('stone_tub', 'oak', t)
        hp = Shape()
        for zz in (0.27, 0.49):
            K.hoop(hp, [(0.42, -0.014), (0.449, -0.014), (0.449, 0.014), (0.42, 0.014)], c + Z * zz, seg=24)
        deco(t, 'iron', hp)
        zt = 0.566
        anchor(t, c + V(0.0, 0, zt - 0.006), Z)
        h = Fine()
        hz = c + Z * zt
        h.px.box(hz + V(-0.21, -0.17, 0), hz + V(0.21, 0.25, 0.35), 0)

        def hop(q):
            for sx in (-1, 1):
                for sy in (-0.12, 0.2):
                    bar(q, hz + V(sx * 0.17, sy, 0), hz + V(sx * 0.17, sy, 0.22), 0.035)
            lo, hi = 0.09, 0.2
            r = [[q.bm.verts.new(hz + V(x * w, 0.04 + y * w, zz)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, zz in ((lo, 0.1), (hi, 0.345), (hi - 0.02, 0.345), (lo - 0.01, 0.12))]
            for a, b_ in zip(r, r[1:]):
                for i in range(4):
                    q.bm.faces.new((a[i], a[(i + 1) % 4], b_[(i + 1) % 4], b_[i]))
            q.bm.faces.new(r[0])
            q.bm.faces.new(r[-1])
        h.look(hop)
        hq = part('hopper', 'wood', h, 0.0 if s > 0 else 0.1)
        gn = Shape()
        gn.blob(hz + V(0, 0.04, 0.29), (0.17, 0.17, 0.06), seg=14, rings=8)
        deco(hq, 'grain', gn)
        scr(hq, hz + V(0, 0.04, 0.35), Z, min_cx=0.0 if s > 0 else 0.1)
    # the upright shaft with the great spur wheel over the stones
    sh = Fine()
    top = ZM - 0.008
    sh.px.cyl(C + Z * ((z + top) / 2), 0.115, top - z, seg=10)
    sh.look(lambda q: q.cyl(C + Z * ((z + top) / 2), 0.11, top - z, seg=8, smooth=False, bev=0.01))
    p = part('upright_shaft', 'oak', sh)
    ib = Shape()
    for zz in (0.1, 0.55, 1.42):
        K.hoop(ib, [(0.1, -0.02), (0.125, -0.02), (0.125, 0.02), (0.1, 0.02)], C + Z * (z + zz), seg=16)
    deco(p, 'iron', ib)
    c = C + Z * 4.16
    w = Fine()
    w.px.cyl(c, 0.45, 0.16, seg=16)
    w.look(lambda q: K.hoop(q, [(0.33, -0.08), (0.45, -0.08), (0.45, 0.08), (0.33, 0.08)], c, seg=32))
    w.look(lambda q: K.spokes(q, c, Z, 0.36, 4, 0.12, 0.12))
    w.look(lambda q: q.cyl(c, 0.16, 0.15, seg=8, smooth=False))
    p = part('spur_wheel', 'wood', w)
    tt = Shape()
    cog_wheel(None, tt, c, Z, 0.45, 28, 0.05)
    deco(p, 'oak', tt)
    for a in (0.3, 0.3 + math.pi):
        scr(p, c + V(math.cos(a) * 0.32, math.sin(a) * 0.32, 0.08), Z, a < 1)


def attic():
    f = planks('attic_floor', 'floor', 0.93, ZM, ZM + 0.135)
    anchor(bpy.data.objects['upright_shaft'], C + Z * (ZM - 0.008), Z)
    z = ZM + 0.142
    scr(f, C + V(0.42, 0.28, z - 0.007), Z, min_cx=0.2)
    # the crown wheel on the upper half of the shaft: it takes over from the brake wheel in the cap
    top = 5.72
    w = Fine()
    w.px.cyl(C + Z * ((z + top - 0.08) / 2), 0.17, top - 0.08 - z, seg=10).cyl(C + Z * (top - 0.08), 0.34, 0.16, seg=14)
    w.look(lambda q: q.cyl(C + Z * ((z + top) / 2), 0.11, top - z, seg=8, smooth=False, bev=0.01).cyl(C + Z * (z + 0.05), 0.17, 0.1, seg=8, smooth=False))
    w.look(lambda q: q.cyl(C + Z * (top - 0.08), 0.34, 0.16, seg=24, bev=0.012))
    p = part('crown_wheel', 'wood', w)
    tt = Shape()
    cog_wheel(None, tt, C + Z * top, Z, 0.34, 18, 0.11, Z)
    deco(p, 'oak', tt)
    anchor(f, C + Z * (z - 0.007), Z)
    scr(p, C + Z * top, Z)
    sack(C + V(-0.5, 0.36, z), r=0.18, h=0.4, host=f)
    # the bin that the sacks are emptied into
    c = C + V(0.52, -0.26, z)
    b = Fine()
    b.px.box(c + V(-0.24, -0.22, 0), c + V(0.2, 0.22, 0.4), 0)
    b.look(lambda q: [q.box(c + V(x0, y0, 0), c + V(x1, y1, 0.4), 0.008) for x0, x1, y0, y1 in ((-0.24, 0.2, -0.22, -0.18), (-0.24, 0.2, 0.18, 0.22), (-0.24, -0.2, -0.2, 0.2), (0.16, 0.2, -0.2, 0.2))])
    b.look(lambda q: q.box(c + V(-0.22, -0.2, 0), c + V(0.18, 0.2, 0.05), 0))
    p = part('grain_bin', 'wood', b)
    gn = Shape().blob(c + V(-0.02, 0, 0.26), (0.24, 0.24, 0.13), seg=14, rings=8, shape=lambda v: V(max(-0.8, min(0.8, v.x * 1.4)), max(-0.8, min(0.8, v.y * 1.4)), v.z))
    deco(p, 'grain', gn)
    scr(p, c + V(-0.02, 0, 0.4), Z)
    # the barn owl
    q0 = C + V(-0.42, -0.36, z)
    f2 = Fine()
    f2.px.box(q0 + V(-0.17, -0.15, 0), q0 + V(0.17, 0.15, 0.46), 0)
    f2.look(lambda s_: K.blend(s_, [(q0 + V(0, 0, 0.17), (0.13, 0.115, 0.17)), (q0 + V(0, -0.02, 0.34), (0.12, 0.105, 0.1))], 0.04))
    o = part('owl', 'owl', f2, 0.1)
    fc = Shape()
    for s_ in (-1, 1):
        fc.cyl(q0 + V(s_ * 0.045, -0.112, 0.355), 0.062, 0.03, axis=V(s_ * 0.25, -1, 0.1), seg=16)
    fc.blob(q0 + V(0, -0.075, 0.17), (0.09, 0.06, 0.13), seg=12, rings=8)
    deco(o, 'white', fc)
    ey = Shape()
    for s_ in (-1, 1):
        ey.blob(q0 + V(s_ * 0.045, -0.13, 0.36), (0.02, 0.012, 0.022), seg=8, rings=6)
    deco(o, 'black', ey)
    wg = Shape()
    for s_ in (-1, 1):
        wg.blob(q0 + V(s_ * 0.12, 0.025, 0.17), (0.035, 0.09, 0.15), seg=10, rings=8)
    deco(o, 'wood', wg)
    deco(o, 'beak', Shape().cyl(q0 + V(0, -0.14, 0.325), 0.015, 0.04, axis=V(0, -0.4, -1), r2=0.003, seg=6))
    scr(o, q0 + V(0, -0.01, 0.435), Z, True, 0.1)


# ===================================================================== the cap =====================================================================
CY0, CY1 = C.y - 1.12, C.y + 1.22
CZ = ZC + 0.15
CAP = K.Curve([(CY0, 0.98, 1.3), (C.y - 0.3, 1.12, 1.27), (C.y + 0.6, 1.08, 1.2), (CY1, 0.86, 1.02)])


def cap_at(y, th, d=0.0):
    """A point on the cap: th is the angle from the ridge (left negative), d out from the reed."""
    w, h = CAP(y)

    def p(y_, t):
        w_, h_ = CAP(y_)
        return V(C.x + w_ * math.sin(t) * (1 + 0.05 * math.cos(2 * t)), y_, CZ + h_ * math.cos(t) + 0.07 * max(0, 1 - abs(t) / 0.5))
    a = p(y, th + 0.01) - p(y, th - 0.01)
    b = p(min(CY1, y + 0.01), th) - p(max(CY0, y - 0.01), th)
    n = b.cross(a).normalized()
    if n.dot(V(math.sin(th), 0, math.cos(th))) < 0:
        n = -n
    return p(y, th) + n * d, n


def cap():
    ring = Fine()
    prof = [(0.58, 0.0), (0.9, 0.0), (0.9, 0.13), (0.58, 0.13)]
    K.hoop(ring, prof, C + Z * (ZC + 0.008), seg=40, coarse=20)
    r = part('curb', 'oak', ring, bev=0.012)
    for a, mc in ((-3, 0), (183, 0.2)):
        scr(r, C + V(math.cos(a * D2R) * 0.74, math.sin(a * D2R) * 0.74, ZC + 0.138), Z, not mc, mc)
    rl = Shape()
    for k in range(16):
        a = (k * 22.5 + 11) * D2R
        rl.cyl(C + V(math.cos(a) * 0.9, math.sin(a) * 0.9, ZC + 0.07), 0.04, 0.05, axis=V(math.cos(a), math.sin(a), 0), seg=8)
    deco(r, 'iron', rl)
    top = 88 * D2R
    YM = C.y + 0.05
    for s in (-1, 1):
        for i, (y0, y1) in enumerate(((CY0, YM - 0.004), (YM + 0.004, CY1))):
            t0, t1 = 0.012, top
            f = Fine()
            K.shell(f, lambda t, y: cap_at(y, s * t, -0.01)[0], lambda t, y: cap_at(y, s * t, -0.16)[0], (t0, t1), (y0, y1), (10, 4), (7, 3))
            # u runs along the cap, v from the eaves up
            ym, hy = (y0 + y1) / 2, (y1 - y0) / 2
            Ln = 1.75
            K.thatch(f, lambda u, v: cap_at(max(CY0, min(CY1, ym + u)), s * (t1 - (t1 - t0) * v / Ln)), lambda v: hy, 0, Ln, 0.06, 0.29, lift=0.014, ledge=0.04, seed=s * 5 + i * 3)
            p = part('cap', 'thatch_cap', f)
            for y, t, mc in ((ym - 0.25, 1.18, 0), (ym + 0.28, 0.82, 0.2)):
                q, n = cap_at(y, s * t, 0.035)
                scr(p, q, n, not mc, mc)
            y = ym + s * 0.28
            q, n = cap_at(y, s * 0.17, -0.01)
            anchor(p, q, n)
    # the ridge: a roll of heather pegged down with hazel, over the top edges of the reed
    for i, (y0, y1) in enumerate(((CY0 - 0.05, YM - 0.004), (YM + 0.004, CY1 + 0.05))):
        cl = lambda y: max(CY0, min(CY1, y))  # noqa: E731
        ex = lambda y: Y * (y - cl(y))  # noqa: E731
        f = Fine()
        K.shell(f, lambda t, y: cap_at(cl(y), t, 0.17 - 0.02 * abs(t) / 0.4)[0] + ex(y), lambda t, y: cap_at(cl(y), t, -0.028)[0] + ex(y), (-0.42, 0.42), (y0, y1), (10, 14), (8, 4))
        p = part('ridge', 'ridge', f, bev=0.02)
        hz = Shape()
        n = 7
        for k in range(n):
            a, b = y0 + (y1 - y0) * (k + 0.1) / n, y0 + (y1 - y0) * (k + 0.9) / n
            for s in (-1, 1):
                for ya, yb in ((a, b), (b, a)):
                    hz.tube([cap_at(cl(ya), s * 0.38, 0.155)[0] + ex(ya), cap_at(cl((ya + yb) / 2), s * 0.31, 0.162)[0], cap_at(cl(yb), s * 0.24, 0.165)[0] + ex(yb)], [0.009] * 3, seg=4)
        deco(p, 'rope', hz)
        scr(p, cap_at((y0 + y1) / 2, 0, 0.17)[0], cap_at((y0 + y1) / 2, 0)[1], True)
    # front and back: boards inside the edge of the reed
    for nm, y, s in (('cap_front', CY0 + 0.03, 1), ('cap_back', CY1 - 0.03, -1)):
        pts = []
        for k in range(13):
            t = (-86 + 172 * k / 12) * D2R
            q, n = cap_at(y, t, -0.17)
            pts.append(V(q.x, y, q.z))
        f = Fine()
        f.prism(pts, Y * s * 0.13)
        p = part(nm, 'paint' if s > 0 else 'tarred', f, bev=0.01)
        jn = Shape()
        for k in range(-6, 7):
            x = C.x + k * 0.13
            if abs(k * 0.13) > 0.78:
                continue
            h = math.sqrt(max(0, 1 - (k * 0.13 / 0.84) ** 2)) * (1.0 if s > 0 else 0.76)
            sb(jn, x - 0.005, x + 0.005, y - s * 0.004 - 0.002, y - s * 0.004 + 0.002, CZ + 0.03, CZ + h)
        deco(p, 'black', jn)['decal'] = 1
        if s < 0:
            for x in (-0.42, 0.42):
                scr(p, V(C.x + x, y, CZ + 0.3), Y, x < 0, 0 if x < 0 else 0.2)
            dr = Shape()
            sb(dr, C.x - 0.13, C.x + 0.13, y - 0.02, y + 0.02, CZ + 0.42, CZ + 0.72, 0.008)
            deco(p, 'trim', dr)
        else:
            for x in (-0.42, 0.42):
                scr(p, V(C.x + x, y, CZ + 0.57), -Y, x > 0)
    # the beard: the carved board under the windshaft with the mill's name
    y = CY0 + 0.024
    out = [(-0.86, 0.04), (-0.78, 0.28), (-0.5, 0.33), (-0.3, 0.28), (0.3, 0.28), (0.5, 0.33), (0.78, 0.28), (0.86, 0.04), (0.6, -0.12), (0.4, -0.08), (0.2, -0.16), (-0.2, -0.16), (-0.4, -0.08), (-0.6, -0.12)]
    f = Fine().prism([V(C.x + a, y, CZ + b - 0.02) for a, b in out], -Y * 0.14)
    p = part('beard', 'paint_b', f, bev=0.018)
    ed = Shape()
    pts = [V(C.x + a * 0.94, y - 0.142, CZ + 0.05 + (b - 0.05) * 0.86 - 0.02) for a, b in out]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        bar(ed, a, b, 0.018, 0.012, side=Y)
    deco(p, 'gold', ed)
    text(p, 'white', 'DE EKSTER', frame(V(C.x, y - 0.14, CZ + 0.05), X, Z, -Y), 0.14, depth=0.014, fat=0.004)
    anchor(bpy.data.objects['cap_front'], V(C.x - 0.0, CY0 + 0.03, CZ + 0.05), -Y)
    for x in (-0.68, 0.68):
        scr(p, V(C.x + x, y - 0.14, CZ + 0.06), -Y, x < 0)


def machinery():
    """In the cap: the beams, the windshaft with its brake wheel, and the brake."""
    z0 = CZ
    for nm, y, h in (('wind_beam', C.y - 0.72, 0.24), ('tail_beam', C.y + 0.66, 0.24)):
        p = part(nm, 'oak', bx(C.x - 0.66, C.x + 0.66, y - 0.1, y + 0.1, z0, z0 + h, 0.3), bev=0.014)
        scr(p, V(C.x - 0.42, y, z0 + h), Z, True)
        scr(p, V(C.x + 0.42, y, z0 + h), Z, min_cx=0.3)
    fr = HF
    sh = Fine()
    ln = 2.05
    n = fr.to_3x3() @ Z
    a, b = fr @ V(0, 0, -0.12), fr @ V(0, 0, -ln)
    sh.px.cyl((a + b) / 2, 0.13, (a - b).length, axis=n, seg=10)
    sh.look(lambda q: q.cyl((a + b) / 2, 0.125, (a - b).length, axis=n, seg=8, smooth=False, bev=0.01))
    p = part('windshaft', 'oak', sh)
    ib = Shape()
    for d in (-0.62, -0.7, -1.5, -1.9):
        K.hoop(ib, [(0.11, -0.018), (0.142, -0.018), (0.142, 0.018), (0.11, 0.018)], fr @ V(0, 0, d), axis=n, seg=16)
    deco(p, 'iron', ib)
    up = fr.to_3x3() @ (HUP)
    scr(p, fr @ (HUP * 0.13 + V(0, 0, -1.72)), up)
    # the brake wheel: pegs on its back that turn the crown wheel, and the wooden brake round it
    c = fr @ V(0, 0, -1.2)
    w = Fine()
    R = 0.56
    w.px.cyl(c, R, 0.16, axis=n, seg=18)
    w.look(lambda q: K.hoop(q, [(0.41, -0.08), (R, -0.08), (R, 0.08), (0.41, 0.08)], c, axis=n, seg=40))
    w.look(lambda q: K.spokes(q, c, n, 0.44, 4, 0.12, 0.12))
    w.look(lambda q: K.spokes(q, c + n * 0.0, n, 0.44, 4, 0.1, 0.1) and q.cyl(c, 0.19, 0.15, axis=n, seg=8, smooth=False))
    p = part('brake_wheel', 'wood', w)
    tt = Shape()
    cog_wheel(None, tt, c - n * 0.07, n, 0.53, 30, 0.1, -n)
    deco(p, 'oak', tt)
    bd = Shape()
    K.torus(bd, c, R + 0.035, 0.026, axis=n, seg=40, ring=6, a0=20, a1=340)
    deco(p, 'iron', bd)
    scr(p, c + up * R, up, True)


# ===================================================================== the sails =====================================================================
TILT = 7 * D2R
ALPHA = 36 * D2R                # how far the sails are turned
H0 = V(C.x, C.y - 1.62, HUB)
HF = Matrix.Translation(H0) @ Matrix.Rotation(-TILT, 4, 'X') @ frame(V(0, 0, 0), V(math.cos(ALPHA), 0, math.sin(ALPHA)), V(-math.sin(ALPHA), 0, math.cos(ALPHA)), -Y)
HUP = V(math.sin(ALPHA), math.cos(ALPHA), 0)   # straight up, in the hub's own axes
RS = 3.25                       # how long a sail is


def sails():
    f = Fine()
    f.px.cyl(HF @ V(0, 0, 0.215), 0.58, 0.17, axis=HF.to_3x3() @ Z, seg=16)
    n = HF.to_3x3() @ Z

    def look(q):
        q.cyl(HF @ V(0, 0, 0.215), 0.57, 0.17, axis=n, seg=8, smooth=False, bev=0.03)
        for k in range(4):
            g = HF @ Matrix.Rotation(k * math.pi / 2, 4, 'Z')
            q.box(V(0.4, -0.22, 0.13), V(0.66, 0.22, 0.27), 0.02, g)
    f.look(look)
    h = part('sail_hub', 'paint_b', f)
    st, gd = Shape(), Shape()
    # a star, white and gold: every mill has its own
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        rr = 0.46 if k % 2 else 0.34
        g = HF @ Matrix.Rotation(a, 4, 'Z')
        (st if k % 2 else gd).prism([g @ V(0.24, -0.07, 0.3), g @ V(rr, 0, 0.3), g @ V(0.24, 0.07, 0.3), g @ V(0.2, 0, 0.3)], n * 0.014)
    K.torus(gd, HF @ V(0, 0, 0.3), 0.225, 0.014, axis=n, seg=24, ring=6)
    deco(h, 'white', st)
    deco(h, 'gold', gd)
    scr(h, HF @ V(0, 0, 0.3), n, True)
    for k in range(4):
        sail(k)


def sail(k):
    g = HF @ Matrix.Rotation(k * math.pi / 2, 4, 'Z')
    r3 = g.to_3x3()
    n = r3 @ Z
    P = lambda r, t, d=0.0: g @ V(r, t, d)  # noqa: E731
    # the stock (half of a long beam) with its lattice
    f = Fine()
    f.px.box(V(0.02, -0.15, -0.1), V(RS, 0.15, 0.12), 0, g).box(V(0.8, 0.1, -0.05), V(RS - 0.04, 1.02, 0.062), 0, g)

    def look(q):
        nr = 8
        prof = lambda r: 0.15 - 0.045 * max(0, (r - 0.6) / (RS - 0.6))  # noqa: E731
        for a in range(nr):
            r0, r1 = 0.155 + (RS - 0.155) * a / nr, 0.155 + (RS - 0.155) * (a + 1) / nr
            w0, w1 = prof(r0), prof(r1)
            vs = [q.bm.verts.new(P(r, s * w, d)) for r, w in ((r0, w0), (r1, w1)) for s, d in ((-1, -0.1), (1, -0.1), (1, 0.12), (-1, 0.12))]
            for i in range(4):
                q.bm.faces.new((vs[i], vs[(i + 1) % 4], vs[4 + (i + 1) % 4], vs[4 + i]))
            if a == 0:
                q.bm.faces.new(vs[:4])
            if a == nr - 1:
                q.bm.faces.new(vs[4:])
    f.look(look)
    s = part('sail', 'tarred', f)
    lt = Shape()
    nb = 14
    for i in range(nb):
        r = 0.86 + (RS - 0.95) * i / (nb - 1)
        sb(lt, r - 0.018, r + 0.018, -0.3, 1.0, -0.02, 0.024, 0, g)
    for t in (0.34, 0.66, 0.985):
        sb(lt, 0.82, RS - 0.05, t - 0.017, t + 0.017, 0.02, 0.056, 0, g)
    for r in PADS:
        sb(lt, r - 0.2, r + 0.2, 0.4, 0.76, 0.0, 0.062, 0.006, g)
    deco(s, 'wood', lt)
    ib = Shape()
    for r in (0.72, 1.25, 2.1, 2.75):
        sb(ib, r - 0.022, r + 0.022, -0.16, 0.16, -0.108, 0.128, 0.004, g)
    deco(s, 'iron', ib)
    anchor(s, P(0.4, 0, 0.12), n)
    scr(s, P(1.62, -0.0, 0.12), n, True)
    if k != 3:
        scr(s, P(3.02, -0.0, 0.12), n, min_cx=0.3)
    scr(s, P(2.1 if k != 3 else 2.8, 0.0, -0.1), -n, True)   # clear of the thatch behind the lower right sail
    anchor(s, P(PADS[1], 0.58, 0.062), n)
    # the leading boards
    f = Fine()
    f.px.box(V(0.9, -0.47, -0.02), V(RS - 0.05, -0.17, 0.1), 0, g)
    f.look(lambda q: [q.box(V(a + 0.006, -0.47, 0.0), V(a + (RS - 0.95) / 4 - 0.006, -0.17, 0.085), 0.008, g @ Matrix.Translation(V(0, -0.17, 0)) @ Matrix.Rotation(0.0, 4, 'X') @ Matrix.Translation(V(0, 0.17, 0)))
                      for a in (0.9 + (RS - 0.95) * i / 4 for i in range(4))])
    w = part('sail_board', 'paint', f)
    tr = Shape()
    sb(tr, 0.9, RS - 0.05, -0.488, -0.462, -0.01, 0.095, 0.004, g)
    deco(w, 'trim', tr)
    for r, mc in ((1.17, 0), (2.5, 0.15)):
        scr(w, P(r, -0.32, 0.085), n, min_cx=mc)
    # the cloth, tied over the lattice and filled a little by the wind
    r0, r1, t0, t1 = 0.84, RS - 0.07, 0.175, 1.0

    def belly(u, v):
        return 0.085 + 0.125 * (math.sin(math.pi * u) ** 0.45) * (math.sin(math.pi * v) ** 0.6) + 0.008 * math.sin(u * 40) * math.sin(math.pi * v)
    f = Fine()
    f.px.box(V(r0, t0, 0.07), V(r1, t1, 0.225), 0, g)
    nu, nv = 26, 9
    f.look(lambda q: K.sheet(q, [[P(r0 + (r1 - r0) * i / nu, t0 + (t1 - t0) * j / nv + 0.012 * math.sin(i * 1.4) * (j in (0, nv)), belly(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)], 0.016))
    c = part('sail_cloth', 'cloth', f)
    sm = Shape()
    for u in (0.25, 0.5, 0.75):
        i = r0 + (r1 - r0) * u
        sm.tube([P(i, t0 + (t1 - t0) * j / 8, belly(u, j / 8) + 0.002) for j in range(9)], [0.008] * 9, seg=4)
    sm2 = Shape()
    sm2.tube([P(r0 + (r1 - r0) * i / 16, t1, belly(i / 16, 1)) for i in range(17)], [0.016] * 17, seg=5)
    sm2.tube([P(r0, t0 + (t1 - t0) * j / 6, belly(0, j / 6)) for j in range(7)], [0.016] * 7, seg=5)
    for u in (0.12, 0.38, 0.62, 0.88):
        i = r0 + (r1 - r0) * u
        sm2.tube([P(i, t0 + 0.02, belly(u, 0.02)), P(i, 0.1, 0.13), P(i, 0.0, 0.128)], [0.009] * 3, seg=4)
    deco(c, 'cloth_b', sm)
    deco(c, 'rope', sm2)
    for r, mc in ((1.3, 0), (2.66, 0.2)):
        u, v = (r - r0) / (r1 - r0), 0.5
        scr(c, P(r, t0 + (t1 - t0) * v, belly(u, v)), n, not mc, mc)


PADS = (1.3, 2.0)


# ===================================================================== the tail =====================================================================
def tail():
    """The tail pole behind the cap: the miller walks round the gallery with it, to turn the cap into the wind."""
    a, b = V(C.x, CY1 + 0.04, 6.72), V(C.x, C.y + 2.18, 3.5)
    d = (b - a).normalized()
    nn = X.cross(d).normalized()
    if nn.y < 0:
        nn = -nn
    f = Fine().prism([a - X * 0.11 - nn * 0.09, a + X * 0.11 - nn * 0.09, b + X * 0.11 - nn * 0.09, b - X * 0.11 - nn * 0.09], nn * 0.18)
    p = part('tail_pole', 'trim', f, bev=0.016)
    cp = Shape()
    bar(cp, a - d * 0.02, a + d * 0.12, 0.25, 0.21, side=X)
    bar(cp, b - d * 0.12, b + d * 0.02, 0.25, 0.21, side=X)
    deco(p, 'paint', cp)
    scr(p, a.lerp(b, 0.22) + nn * 0.09, nn, True)
    scr(p, a.lerp(b, 0.62) + nn * 0.09, nn, min_cx=0.2)
    # braces from the cap's long beam to the foot of the pole
    for s in (-1, 1):
        q = V(C.x + s * 1.5, C.y + 0.62, 5.62)
        e = V(C.x + s * 0.19, C.y + 2.12, 3.82)
        dd = (e - q).normalized()
        m = (dd.cross(Z)).normalized() * -s
        if m.dot(V(s, 1, 0)) < 0:
            m = -m
        up = m.cross(dd).normalized()
        f = Fine().prism([q - up * 0.1 - m * 0.07, e - up * 0.1 - m * 0.07, e + up * 0.1 - m * 0.07, q + up * 0.1 - m * 0.07], m * 0.14)
        r = part('tail_brace', 'trim', f, bev=0.014)
        k = Shape()
        bar(k, q - dd * 0.02, q + dd * 0.12, 0.17, 0.23, side=m)
        k2 = V(C.x + s * 0.99, C.y + 0.6, CZ + 0.12)
        bar(k, k2, q + up * 0.02, 0.09, 0.09, side=Y)
        deco(r, 'paint', k)
        for t, mc in ((0.3, 0), (0.7, 0.35)):
            scr(r, q.lerp(e, t) + m * 0.07, m, not mc, mc)
    # the capstan, with a wheel of spokes to pull on
    c = b + V(0, -0.02, -0.16)
    f = Fine()
    f.px.box(c + V(-0.36, -0.12, -0.12), c + V(0.36, 0.12, 0.12), 0)
    f.look(lambda q: q.cyl(c, 0.1, 0.72, axis=X, seg=16, bev=0.01).box(c + V(-0.2, -0.05, -0.05), c + V(-0.13, 0.05, 0.3), 0.01).box(c + V(0.13, -0.05, -0.05), c + V(0.2, 0.05, 0.3), 0.01))
    w = part('capstan', 'wood_b', f)
    sp = Shape()
    for k in range(4):
        a2 = k * math.pi / 4
        v = V(0, math.cos(a2), math.sin(a2))
        bar(sp, c - v * 0.32 + X * 0.42, c + v * 0.32 + X * 0.42, 0.04, side=X)
    sp.cyl(c + X * 0.42, 0.06, 0.08, axis=X, seg=10)
    deco(w, 'trim', sp)
    ch = Shape()
    K.hoop(ch, [(0.095, -0.1), (0.118, -0.08), (0.118, 0.08), (0.095, 0.1)], c, axis=X, seg=14)
    deco(w, 'rope', ch)
    scr(w, c + V(0.0, 0.118, 0), Y, True)


# ===================================================================== round the mill =====================================================================
def tulips():
    t = TURF[0, -1]
    for i, (m, y) in enumerate((('tulip_a', -2.96), ('tulip_b', -2.41), ('tulip_c', -1.86))):
        x0, x1 = -3.4, -1.35 - 0.12 * i
        f = Fine()
        f.px.box(V(x0, y - 0.18, GT - 0.004), V(x1, y + 0.18, GT + 0.13), 0)

        def soil(q):
            n = 14
            P = [[V(x0 + (x1 - x0) * a / n, y - 0.18 + 0.36 * b / 6, GT + 0.12 * math.sin(math.pi * b / 6) ** 0.6 + RND.uniform(-0.008, 0.008) + (0.012 if 0 < b < 6 else 0)) for b in range(7)] for a in range(n + 1)]
            K.slab_into(q.bm, P, [[V(p.x, p.y, GT - 0.004) for p in r] for r in P])
        f.look(soil)
        p = part('tulip_bed', 'soil', f, 0.0 if i < 2 else 0.2)
        fl, sm = Shape(), Shape()
        hole = [x0 + 0.45, x1 - 0.45]
        n = 17
        for a in range(n):
            for b in (-0.12, 0.0, 0.12):
                x = x0 + 0.1 + (x1 - x0 - 0.2) * a / (n - 1) + RND.uniform(-0.03, 0.03) + (0.05 if b else 0)
                yy = y + b + RND.uniform(-0.02, 0.02)
                if any(math.hypot(x - h, yy - y) < 0.24 for h in hole) or x > x1 - 0.06:
                    continue
                h = RND.uniform(0.22, 0.32)
                z = GT + 0.1
                ln = V(RND.uniform(-0.025, 0.025), RND.uniform(-0.025, 0.025), 0)
                sm.tube([V(x, yy, z), V(x, yy, z + h) + ln], [0.009, 0.008], seg=4)
                for s in (-1, 1):
                    an = RND.uniform(0, 6.28)
                    d = V(math.cos(an), math.sin(an), 0)
                    w = V(-d.y, d.x, 0) * 0.022
                    q0, q1, q2 = V(x, yy, z), V(x, yy, z + h * 0.5) + d * 0.06, V(x, yy, z + h * 0.82) + d * 0.1
                    vs = [sm.bm.verts.new(v) for v in (q0, q1 - w, q2, q1 + w)]
                    sm.bm.faces.new(vs)
                fl.lathe([(0.014, h - 0.012), (0.045, h + 0.012), (0.053, h + 0.05), (0.04, h + 0.095), (0.022, h + 0.112)], V(x, yy, z) + ln, seg=7)
        deco(p, 'stem', sm)
        deco(p, m, fl)
        for h, mc in zip(hole, (0, 0.3)):
            scr(p, V(h, y, GT + 0.128), Z, min_cx=max(mc, 0.0 if i < 2 else 0.2))
        anchor(t, V((x0 + x1) / 2, y, GT), Z)


def willow():
    """A pollard willow: a thick old trunk with a fist of a crown and a mop of thin shoots."""
    c = V(1.45, 2.55, GT - 0.004)
    f = Fine()
    f.px.cyl(c + Z * 0.55, 0.24, 1.1, seg=10)
    from mathutils import noise
    f.look(lambda q: q.lathe([(0.27, 0), (0.19, 0.1), (0.165, 0.3), (0.16, 0.6), (0.18, 0.82), (0.26, 0.96), (0.27, 1.06), (0.2, 1.12)], c, seg=20))
    for v in f.bm.verts:
        a = math.atan2(v.co.y - c.y, v.co.x - c.x)
        k = 1 + 0.1 * math.sin(a * 7 + v.co.z * 2) + 0.12 * noise.noise(v.co * 3)
        v.co.x, v.co.y = c.x + (v.co.x - c.x) * k, c.y + (v.co.y - c.y) * k
    p = part('willow_trunk', 'bark', f)
    anchor(p, c + Z * 1.1, Z)
    scr(p, c + V(0.12, 0.2, 0.55), V(0.5, 0.86, 0), min_cx=0.2)
    anchor(TURF[1, 1], c + Z * 0.004, Z)
    cr = Fine()
    q = c + Z * 1.106
    cr.px.cyl(q + Z * 0.12, 0.3, 0.24, seg=10).cyl(q + Z * 0.6, 0.6, 0.9, seg=12)
    cr.look(lambda s: s.blob(q + Z * 0.12, (0.27, 0.27, 0.14), seg=14, rings=8))
    cw = part('willow_crown', 'bark', cr)
    st, l1, l2 = Shape(), Shape(), Shape()
    for i in range(60):
        a = i * 2.4
        sp = 0.12 + 0.98 * ((i + 0.5) / 60) ** 0.6
        d = V(math.cos(a), math.sin(a), 0)
        h = RND.uniform(0.85, 1.1) * (1.15 - 0.42 * sp * sp)
        pts = [q + d * 0.14 * sp + Z * 0.16, q + d * 0.33 * sp + Z * (0.16 + h * 0.5), q + d * 0.58 * sp + Z * (0.16 + h * 0.85), q + d * 0.8 * sp + Z * (0.1 + h * 0.86)]
        st.tube(pts, [0.016, 0.012, 0.008, 0.004], seg=4)
        for j in range(18):
            t = 0.22 + 0.78 * j / 17
            m = min(2, int(t * 3))
            o = pts[m].lerp(pts[m + 1], t * 3 - m)
            an = a + RND.uniform(-1.5, 1.5) + (math.pi if j % 2 else 0) * 0.5
            e = (V(math.cos(an), math.sin(an), RND.uniform(-0.5, 0.35))).normalized()
            w = e.cross(Z).normalized() * 0.034
            ln = RND.uniform(0.14, 0.21)
            sh = l1 if RND.random() < 0.6 else l2
            sh.bm.faces.new([sh.bm.verts.new(v) for v in (o, o + e * ln * 0.5 - w, o + e * ln, o + e * ln * 0.5 + w)])
    deco(cw, 'bark', st)
    for m, sh in (('leaf', l1), ('leaf_b', l2)):
        deco(cw, m, sh)['decal'] = 1
    scr(cw, q + Z * 1.12, Z, True)


def sheep(c, turn=0.0, min_cx=0.0, graze=False):
    rot = Matrix.Rotation(turn, 3, 'Z')
    P = lambda x, y, z: c + rot @ V(x, y, z)  # noqa: E731
    f = Fine()
    f.px.cyl(P(0, 0, 0.27), 0.25, 0.54, seg=12)
    balls = [(P(0, 0, 0.32), 0.17), (P(0, 0.13, 0.32), 0.155), (P(0, -0.12, 0.33), 0.145)]
    for i in range(13):
        a = i * 2.4
        z = 1 - 2 * (i + 0.5) / 13
        r = math.sqrt(1 - z * z)
        balls.append((P(0.15 * math.cos(a) * r, 0.24 * math.sin(a) * r, 0.33 + 0.14 * z), 0.06))
    f.look(lambda q: K.blend(q, balls, 0.035))
    p = part('sheep', 'wool', f, min_cx)
    hz = 0.2 if graze else 0.44
    b = Shape().blob(P(0, -0.31, hz), (0.062, 0.062 if graze else 0.09, 0.09 if graze else 0.065), seg=12, rings=8)
    for s in (-1, 1):
        b.blob(P(s * 0.08, -0.26, hz + 0.045), (0.045, 0.02, 0.018), seg=8, rings=5)
        for y in (-0.13, 0.15):
            b.tube([P(s * 0.08, y, 0.0), P(s * 0.08, y, 0.22)], [0.026, 0.03], seg=8)
    deco(p, 'face', b)
    scr(p, P(0, 0.02, 0.5), Z, min_cx=min_cx)
    return p


def boat():
    """A flat-bottomed boat in the ditch, loaded with sacks."""
    c = V(2.98, -0.95, WT + 0.008)
    f = Fine()
    L, W, H = 0.98, 0.33, 0.3
    f.px.box(c + V(-W, -L, 0), c + V(W, L, H * 0.45), 0)
    n = 16

    def sec(t):
        k = (1 - abs(t) ** 2.6)
        return W * (0.35 + 0.65 * k), 0.13 * abs(t) ** 3

    def look(q):
        out, inn = [], []
        for i in range(n + 1):
            t = -1 + 2 * i / n
            w, r = sec(t)
            y = c.y + L * t
            out.append([V(c.x + w, y, c.z + H + r), V(c.x + w * 0.86, y * 1.0, c.z + r), V(c.x - w * 0.86, y, c.z + r), V(c.x - w, y, c.z + H + r)])
            w2 = max(0.02, w - 0.035)
            inn.append([V(c.x + w2, y, c.z + H + r), V(c.x + w2 * 0.86, y, c.z + r + 0.1), V(c.x - w2 * 0.86, y, c.z + r + 0.1), V(c.x - w2, y, c.z + H + r)])
        K.slab_into(q.bm, out, inn, False)
        for s in (-1, 1):
            q.box(V(c.x - sec(s)[0], c.y + s * L - 0.03, c.z + 0.13), V(c.x + sec(s)[0], c.y + s * L + 0.03, c.z + H + 0.15), 0.01)
    f.look(look)
    p = part('boat', 'boat', f)
    tr = Shape()
    for s in (-1, 1):
        tr.tube([V(c.x + s * sec(-1 + i / 6)[0], c.y + L * (-1 + i / 6), c.z + H + sec(-1 + i / 6)[1]) for i in range(13)], [0.024] * 13, seg=6)
    deco(p, 'trim', tr)
    fl = Shape()
    for y in (-0.62, 0.62):
        sb(fl, c.x - 0.28, c.x + 0.28, c.y + y - 0.07, c.y + y + 0.07, c.z + 0.2, c.z + 0.235, 0.006)
    fl.tube([c + V(0.2, -0.85, 0.3), c + V(-0.12, 0.95, 0.36)], [0.017, 0.017], seg=6)
    deco(p, 'wood', fl)
    zz = H * 0.45
    scr(p, c + V(0, -0.35, zz), Z)
    s = sack(c + V(0, 0.18, zz + 0.006), r=0.22, h=0.4, min_cx=0.1)
    anchor(p, c + V(0, 0.18, zz), Z, 0.1)
    for s_ in ('water', 'water2'):
        w = bpy.data.objects[s_]
        if s_ == 'water':
            anchor(w, V(c.x, c.y - 0.2, WT), Z)
    # two ducks
    for i, (x, y, tn) in enumerate(((3.05, 1.15, 0.5), (2.85, 1.75, -0.4))):
        q = V(x, y, WT + 0.006)
        r = Matrix.Rotation(tn, 3, 'Z')
        P = lambda a, b_, z: q + r @ V(a, b_, z)  # noqa: E731,B023
        f = Fine()
        f.px.cyl(q + Z * 0.13, 0.2, 0.26, seg=10)
        f.look(lambda s2: K.blend(s2, [(P(0, 0.03, 0.08), (0.11, 0.14, 0.09)), (P(0, 0.17, 0.13), (0.05, 0.06, 0.05))], 0.035))
        d = part('duck', 'wood_b' if i else 'steel', f, 0.0 if i == 0 else 0.35)
        deco(d, 'paint' if i == 0 else 'wood', Shape().blob(P(0, -0.12, 0.24), (0.058, 0.066, 0.06), seg=12, rings=8).tube([P(0, -0.07, 0.1), P(0, -0.11, 0.22)], [0.05, 0.036], seg=8))
        deco(d, 'beak', Shape().blob(P(0, -0.195, 0.23), (0.028, 0.045, 0.012), seg=8, rings=5))
        scr(d, P(0, 0.04, 0.17), Z, min_cx=0.0 if i == 0 else 0.35)
    anchor(bpy.data.objects['water2'], V(3.05, 1.15, WT), Z)


def cart():
    """A hand cart with sacks of flour, ready for the baker."""
    c = V(1.3, -2.25, GT)
    f = Fine()
    f.px.box(c + V(-0.36, -0.52, 0.0), c + V(0.36, 0.52, 0.42), 0)
    f.look(lambda q: q.box(c + V(-0.32, -0.52, 0.3), c + V(0.32, 0.52, 0.37), 0.01))
    f.look(lambda q: [q.box(c + V(s * 0.33 - 0.02, -0.52, 0.32), c + V(s * 0.33 + 0.02, 0.52, 0.52), 0.008) for s in (-1, 1)])
    p = part('cart', 'paint_b', f)
    w, ir = Shape(), Shape()
    for s in (-1, 1):
        q = c + V(s * 0.42, 0.05, 0.26)
        K.hoop(w, [(0.2, -0.03), (0.25, -0.03), (0.25, 0.03), (0.2, 0.03)], q, axis=X, seg=24)
        K.spokes(w, q, X, 0.21, 8, 0.028, 0.028)
        w.cyl(q, 0.05, 0.09, axis=X, seg=10)
        K.hoop(ir, [(0.247, -0.032), (0.26, -0.032), (0.26, 0.032), (0.247, 0.032)], q, axis=X, seg=24)
        w.tube([c + V(s * 0.27, -0.5, 0.33), c + V(s * 0.25, -0.8, 0.31), c + V(s * 0.22, -0.95, 0.36)], [0.022, 0.02, 0.018], seg=6)
    bar(w, c + V(-0.42, 0.05, 0.26), c + V(0.42, 0.05, 0.26), 0.045)
    for y in (-0.42, 0.42):
        bar(w, c + V(0, y, 0.0), c + V(0, y, 0.31), 0.045)
    deco(p, 'wood', w)
    deco(p, 'iron', ir)
    scr(p, c + V(0, -0.3, 0.42) - Z * 0.05, Z)
    anchor(TURF[1, -1], c + V(0, 0.1, 0), Z)
    q = c + V(0, 0.2, 0.426)
    sack(q, r=0.23, h=0.42)
    anchor(p, q - Z * 0.006, Z)


def fence():
    """Along the back of the meadow, with a magpie on it: the mill is named after them."""
    y = 3.02
    for i, (x0, x1, mc) in enumerate(((-3.4, -1.75, 0), (-1.68, 0.05, 0.25))):
        f = Fine()
        f.px.box(V(x0, y - 0.06, GT), V(x1, y + 0.09, GT + 0.56), 0)

        def look(q):
            for zz in (0.2, 0.42):
                q.box(V(x0, y - 0.025, GT + zz - 0.05), V(x1, y + 0.025, GT + zz + 0.05), 0.008)
            for k in range(3):
                x = x0 + 0.08 + (x1 - x0 - 0.16) * k / 2
                q.box(V(x - 0.05, y - 0.06, GT - 0.01), V(x + 0.05, y + 0.04, GT + 0.56 + 0.02 * (k % 2)), 0.012)
            m = (x0 + x1) / 2 + 0.4
            for x in ((x0 + x1) / 2 - 0.4, m):
                q.box(V(x - 0.17, y + 0.02, GT + 0.12), V(x + 0.17, y + 0.09, GT + 0.5), 0.012)
        f.look(look)
        p = part('fence', 'wood', f, mc)
        for x in ((x0 + x1) / 2 - 0.4, (x0 + x1) / 2 + 0.4):
            scr(p, V(x, y + 0.09, GT + 0.31), Y, min_cx=mc)
        if i == 0:
            magpie(p, V(x0 + 0.08 + (x1 - x0 - 0.16) / 2, y - 0.01, GT + 0.58), 0.6)


def magpie(host, p, turn=0.0):
    r = Matrix.Rotation(turn, 3, 'Z')
    P = lambda x, y, z: p + r @ V(x, y, z)  # noqa: E731
    b, w = Shape(), Shape()
    K.blend(b, [(P(0, 0.02, 0.11), (0.05, 0.075, 0.05)), (P(0, -0.07, 0.17), (0.04, 0.045, 0.04))], 0.022)
    b.tube([P(0, 0.07, 0.1), P(0, 0.2, 0.075), P(0, 0.3, 0.06)], [0.03, 0.022, 0.01], seg=6)
    b.tube([P(0, -0.1, 0.17), P(0, -0.155, 0.16)], [0.014, 0.004], seg=6)
    for s in (-1, 1):
        b.tube([P(s * 0.018, 0.0, 0.0), P(s * 0.018, 0.0, 0.08)], [0.006, 0.006], seg=4)
    w.blob(P(0, -0.02, 0.09), (0.045, 0.055, 0.035), seg=10, rings=6)
    for s in (-1, 1):
        w.blob(P(s * 0.043, 0.0, 0.135), (0.014, 0.04, 0.018), seg=8, rings=5)
    deco(host, 'black', b)
    deco(host, 'white', w)


def bicycle():
    """The baker's boy leaned his bicycle against the wall."""
    c = C + V(-1.95, -0.9, GT + 0.23)
    d = V(0.62, -0.78, 0).normalized()
    o = V(-d.y, d.x, 0)
    if o.dot(c - C) < 0:
        o = -o
    f = Fine()
    fr = frame(c, d, Z.cross(d), Z)
    f.px.box(V(-0.62, -0.07, -0.23), V(0.62, 0.07, 0.5), 0, fr)
    bar(f, c - d * 0.36, c + d * 0.05 + Z * -0.02, 0.028, side=o)
    for a, b in ((V(-0.36, 0, 0), V(-0.12, 0, 0.27)), (V(0.05, 0, -0.02), V(-0.14, 0, 0.36)), (V(0.05, 0, -0.02), V(0.27, 0, 0.26)), (V(-0.12, 0, 0.27), V(0.26, 0, 0.32)), (V(0.38, 0, 0), V(0.24, 0, 0.42))):
        bar(f, c + d * a.x + Z * a.z, c + d * b.x + Z * b.z, 0.03, side=o)
    p = part('bicycle', 'boat', f, 0.5)
    ty, sp, st = Shape(), Shape(), Shape()
    for x in (-0.36, 0.38):
        K.torus(ty, c + d * x, 0.21, 0.02, axis=o, seg=26, ring=6)
        K.spokes(sp, c + d * x, o, 0.2, 10, 0.007, 0.007)
    K.torus(sp, c + d * 0.05 - Z * 0.02, 0.05, 0.01, axis=o, seg=14, ring=5)
    st.blob(c - d * 0.15 + Z * 0.39, (0.09, 0.06, 0.03), seg=10, rings=6)
    st.tube([c + d * 0.24 + Z * 0.42 - o * 0.17 - d * 0.05, c + d * 0.24 + Z * 0.43, c + d * 0.24 + Z * 0.42 + o * 0.17 - d * 0.05], [0.014, 0.012, 0.014], seg=6)
    deco(p, 'black', ty)
    deco(p, 'steel', sp)
    deco(p, 'wood_b', st)
    pd = Shape()
    pd.cyl(c + d * 0.02 + Z * 0.16 + o * 0.02, 0.17, 0.05, axis=o, seg=18)
    deco(p, 'cloth', pd)
    scr(p, c + d * 0.02 + Z * 0.16 + o * 0.07, o, True, 0.5)


def garden():
    sheep(V(-2.75, 1.9, GT), 2.3)
    sheep(V(-1.9, 2.52, GT), -1.2, 0.3, True)
    anchor(TURF[0, 1], V(-2.75, 1.9, GT), Z)
    scr(TURF[0, 1], V(GX0, 1.65, 0.99), -X, True)
    scr(TURF[0, -1], V(GX0, -1.65, 0.99), -X, True)
    scr(TURF[1, -1], V(1.9, -GY, 0.99), -Y, True)
    scr(TURF[1, 1], V(1.75, GY, 0.99), Y, True)


land()
brickwork()
gallery()
body()
ground_room()
stone_floor()
attic()
cap()
machinery()
sails()
tail()
tulips()
willow()
boat()
cart()
fence()
bicycle()
garden()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.62, edge=0.14, grime=0.17, base=0.94, grain={'thatch': ((26, 26, 2.2), 0.34), 'thatch_cap': ((20, 20, 3), 0.34), 'wood': ((7, 7, 2), 0.18), 'floor': ((2, 14, 6), 0.22),
                                                                                    'grass': ((2.4, 2.4, 1), 0.2), 'clay': ((1.5, 1.5, 6), 0.2), 'cloth': ((1.2, 1.2, 1.2), 0.1)})
B.save(ROOT, 'mill')
