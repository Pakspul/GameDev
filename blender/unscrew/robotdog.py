"""The robot dog for Unscrew's realism mode. It takes the place of the 3D view's robot dog (genRobotDog): a tin dog as high as a house, that
gives a paw in somebody's front garden. It is a Trojan dog: the cats of the street built it, and they are inside.

Nothing is static: the lawn and the soil under it come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/robotdog.blend and exports games/unscrew/real/robotdog.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/robotdog.py   (docs/UNSCREW-BLENDER.md)

Under the panels an engine room, where a mouse runs in a wheel, and a mess where two cats play cards. In the head, under a glass dome, the
captain. The cat on the back keeps a lookout, and under the lawn is the room where they thought of it.

No deadlocks, because every screw points up, outwards, or down where what is below doesn't wait for it:
  * the legs hang on the outside of the body and point outwards, so they never wait for the body, and the lawn never waits for it either;
  * what stands on something hides its anchors: panels > ribs, engine > deck, snout > face > nothing, paw < shin < thigh;
  * the jaw points down, at a lawn that comes off without it;
  * what's in the burrows points out of them.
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
RND = random.Random(1909)
PI = math.pi
D2R = PI / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'tin': ('#e58a3c', 0.36, 0.2), 'tin_b': ('#c86f28', 0.4, 0.2), 'belly': ('#f7ead0', 0.4, 0.15), 'belly_b': ('#e3cfa8', 0.45, 0.15), 'rivet': ('#f5d9a6', 0.3, 0.6), 'patch': ('#4f9aa3', 0.4, 0.2),
    'iron': ('#4d5460', 0.45, 0.5), 'iron_b': ('#6d7683', 0.4, 0.5), 'steel': ('#ccd3d9', 0.25, 0.7), 'brass': ('#dfae4c', 0.28, 0.75), 'copper': ('#c9774a', 0.3, 0.7), 'rubber': ('#33363d', 0.8), 'glass': ('#cfeef2', 0.05, 0.1, 0, 0.26), 'pane': ('#bfe6ee', 0.05, 0.1, 0, 0.3), 'lamp': ('#ffdf94', 0.4, 0, 1.0), 'alarm': ('#ff5a48', 0.4, 0, 0.9), 'gauge': ('#f6f3e8', 0.4),
    'collar': ('#2f8f8a', 0.6), 'collar_b': ('#25756f', 0.6), 'tongue': ('#ef7f8e', 0.5), 'nose': ('#2a2b31', 0.25),
    'grass': ('#86b85a', 0.95), 'grass_b': ('#6da046', 0.95), 'grass_c': ('#a3cc6e', 0.95), 'soil': ('#8a6547', 0.95), 'soil_b': ('#75543a', 0.95), 'soil_c': ('#a07c5a', 0.95), 'rock': ('#a7a196', 0.9), 'rock_b': ('#8d877c', 0.9), 'paving': ('#d8cfc0', 0.85), 'paving_b': ('#c5baa8', 0.85), 'bloom': ('#f3d34e', 0.8), 'bloom_b': ('#fbf6ee', 0.8), 'rose': ('#e3567a', 0.8), 'leaf': ('#5d9148', 0.9), 'leaf_b': ('#7db05a', 0.9),
    'oak': ('#c69560', 0.75), 'oak_b': ('#97693f', 0.8), 'kennel': ('#d2553f', 0.7), 'kennel_b': ('#b34431', 0.7), 'slate': ('#5f6d7f', 0.8), 'slate_b': ('#728195', 0.8), 'white': ('#fbf7ee', 0.6), 'dark': ('#2b2622', 0.9), 'black': ('#25262b', 0.5), 'bone': ('#f6eedb', 0.6), 'gold': ('#e8b83f', 0.3, 0.7), 'hydrant': ('#d8402f', 0.35), 'post': ('#e2692c', 0.4), 'plan': ('#3f73b5', 0.8), 'paper': ('#fbf6e9', 0.85), 'cloth': ('#5f8fd0', 0.9), 'cloth_b': ('#f4e9d2', 0.9),
    'cat': ('#8f959c', 0.9), 'cat_b': ('#3b3b42', 0.9), 'cat_c': ('#e0a062', 0.9), 'mouse': ('#b3a99f', 0.9), 'pink': ('#f4a9b8', 0.7), 'mole': ('#4a4148', 0.9), 'pup': ('#b98250', 0.9), 'pup_b': ('#f4e6d0', 0.9), 'skin': ('#eab891', 0.7), 'hair': ('#6a4329', 0.9), 'grey': ('#e4e1da', 0.95), 'coat_a': ('#e2692c', 0.85), 'coat_b': ('#4f8fc4', 0.85), 'coat_c': ('#5a9a6a', 0.85), 'denim': ('#4c6289', 0.9), 'navy': ('#2f3f63', 0.8), 'red': ('#d94a38', 0.5), 'straw': ('#ecc977', 0.9), 'fish': ('#7fb4cf', 0.35, 0.3),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    k.setdefault('gap', 0.007)
    return K.thing(B, *a, **k)


# ===================================================================== the plan =====================================================================
# -y is the front. The dog stands along x, its head to the right and turned to the camera.
GX0, GX1, GY0, GY1 = -3.55, 3.75, -2.95, 2.75
G0, G1, U0, U1 = 0.25, 1.12, 1.127, 1.27         # soil, turf
TZ = U1 + 0.007                                  # what stands on the lawn
e_ = 0.004
CY = 0.35                                        # the middle of the dog
XA, XB = -1.72, 1.3                              # its body, between the rump and the chest
D0, D1 = 3.38, 3.52                              # the deck
DZ = D1 + 0.007
PW = 2.6                                         # how square the body is
TH = 0.165                                       # thickness of a panel, to the screws
_hull = K.Curve([(-1.75, 0.92, 0.87, 4.02), (-1.2, 1.0, 0.93, 4.0), (0.0, 1.02, 0.95, 4.0), (0.8, 1.04, 0.97, 4.02), (1.35, 0.98, 0.93, 4.06)])


def hull(x, t, k=1.0):
    """The body: along x and round it, t in degrees from the top, positive to the front."""
    w, h, zc = _hull(x)
    s, c = math.sin(t * D2R), math.cos(t * D2R)
    r = k * (abs(s) ** PW + abs(c) ** PW) ** (-1 / PW)
    return V(x, CY - w * s * r, zc + h * c * r)


def F(x, t, d=0.0):
    """Its surface, d outside it: point and normal."""
    a, b = hull(x + 0.01, t) - hull(x - 0.01, t), hull(x, t + 0.5) - hull(x, t - 0.5)
    n = b.cross(a).normalized()
    if n.dot(hull(x, t) - V(x, CY, _hull(x)[2])) < 0:
        n = -n
    return hull(x, t) + n * d, n


def loft(sh, rings, smooth=True, ends=False):
    """A closed body through rings of points; ends shades its flat ends smooth as well."""
    bm = sh.bm
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])).smooth = smooth
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1]).smooth = ends
    return sh


def tyre(sh, loops, smooth=False):
    """A closed ring through loops of points: the last joins the first."""
    vs = [[sh.bm.verts.new(p) for p in r] for r in loops]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:] + vs[:1]):
        for i in range(n):
            sh.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])).smooth = smooth
    return sh


def span(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


def capsule(a, b, ra, rb, y, n=11):
    """The outline round two circles, in the plane y: a and b are (x, z)."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    w = math.atan2(dz, dx)
    q = math.acos((ra - rb) / L)
    pts = []
    for (cx, cz), r, t0, t1 in ((a, ra, w + q, w + 2 * PI - q), (b, rb, w - q, w + q)):
        for t in span(t0, t1, n):
            pts.append(V(cx + r * math.cos(t), y, cz + r * math.sin(t)))
    return pts


def gear(q, c, axis, r, n, h, tooth=0.05):
    """A cog wheel."""
    fr = Matrix.Translation(Vector(c)) @ K.frame_at(Vector(c), Vector(axis)).to_3x3().to_4x4()
    pts = []
    for k in range(n):
        for u, rr in ((0.0, r), (0.22, r + tooth), (0.5, r + tooth), (0.72, r)):
            a = 2 * PI * (k + u) / n
            pts.append(fr @ V(rr * math.cos(a), rr * math.sin(a), -h / 2))
    q.prism(pts, fr.to_3x3() @ Z * h, 0)
    return q


# ===================================================================== the garden =====================================================================
SX, SY = 0.15, 0.1
TXS, TY = (GX0, -1.25, 1.35, GX1), 0.55
SOIL, TURF = {}, {}
HQ, HOARD, MOLE = (0.55, 3.2, 0.38, 1.02), (0.75, 3.0, 0.42, 1.0), (0.6, 2.0, 0.42, 1.0)       # burrows: along the face, and in height


def turf_at(x, y):
    i = 0 if x < TXS[1] else 1 if x < TXS[2] else 2
    return TURF[i, int(y > TY)]


def ground():
    for i, (x0, x1) in enumerate(((GX0, SX - e_), (SX + e_, GX1))):
        for j, (y0, y1) in enumerate(((GY0, SY - e_), (SY + e_, GY1))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            hole = {(0, 0): (0, HQ), (1, 0): (0, HOARD), (1, 1): (1, MOLE)}.get((i, j))
            if hole:
                f = Fine()
                bw = K.hollow(f, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], hole[0], G0, G1, *hole[1], 0.75 if hole[0] == 0 else 0.7, 0.05, True)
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
                scr(s, V(xo, ym - 0.3, 0.68), X * sx, True)
                scr(s, V(xo, ym + 0.7, 0.68), X * sx, min_cx=0.3)
            else:
                scr(s, V(xo, y1 - 0.3, 0.68), X * sx, True)
            if j:
                scr(s, V(xm - 0.7, yo, 0.68), Y * sy, True)
                scr(s, V(xm + 0.7, yo, 0.68), Y * sy, min_cx=0.2)
            else:
                scr(s, V((x0 + 0.28, x1 - 0.32)[i], yo, 0.68), Y * sy, min_cx=0.1)
            anchor(s, V(xm + sx * 0.6, ym + sy * 0.35, G1), Z)
    for j, (y0, y1) in enumerate(((GY0, TY - e_), (TY + e_, GY1))):
        for i in range(3):
            x0, x1 = TXS[i] + (e_ if i else 0), TXS[i + 1] - (e_ if i < 2 else 0)
            t = part('turf', 'grass', bx(x0, x1, y0, y1, U0, U1, 0.35), bev=0.022)
            TURF[i, j] = t
            xm, ym, yo = (x0 + x1) / 2, (y0 + y1) / 2, (y0, y1)[j]
            n = Y * (-1, 1)[j]
            scr(t, V(xm - 0.45, yo, 1.2), n, True)
            scr(t, V(xm + 0.45, yo, 1.2), n, min_cx=0.2)
            if i != 1:
                xo = (x0, None, x1)[i]
                scr(t, V(xo, ym, 1.2), X * (i - 1), min_cx=0.12)
            grow(t, x0, x1, y0, y1, [(V(x0, yo, U1), X, x1 - x0, n)] + ([(V((x0, 0, x1)[i], y0, U1), Y, y1 - y0, X * (i - 1))] if i != 1 else []))
    # the garden path, for the postman
    q = [Shape(), Shape()]
    for k in range(5):
        for a in range(3):
            y, x = GY0 + 0.17 + k * 0.29, 1.62 + a * 0.29 + 0.012 * math.sin(k * 5 + a * 3)
            q[(k * 2 + a) % 3 == 0].box(V(x - 0.135, y - 0.135, U1 - 0.01), V(x + 0.135, y + 0.135, U1 + 0.012), 0.01)
    deco(TURF[2, 0], 'paving', q[0])
    deco(TURF[2, 0], 'paving_b', q[1])


def grow(t, a, b, c, d, edges):
    """Grass, clover and daisies on a piece of the lawn, and blades over its edge."""
    g1, g2, g3, f1, f2 = (Shape() for _ in range(5))

    def spots(n):
        ps = [V(RND.uniform(a + 0.06, b - 0.06), RND.uniform(c + 0.06, d - 0.06), U1) for _ in range(n)]
        return [p for p in ps if not (1.4 < p.x < 2.45 and p.y < -1.4)]
    n = round((b - a) * (d - c) * 5)
    K.tufts(g1, spots(n), RND, (0.05, 0.11))
    K.tufts(g2, spots(n), RND, (0.05, 0.13))
    for o, ex, ln, m in edges:
        for _ in range(round(ln * 16)):
            q = o + ex * RND.uniform(0.02, ln - 0.02) - m * 0.012
            s = ex * 0.016
            g3.bm.faces.new([g3.bm.verts.new(v) for v in (q - s, q + s, q + m * 0.045 - Z * RND.uniform(0.03, 0.09) + ex * RND.uniform(-0.02, 0.02))])
    for k, p in enumerate(spots(round(n * 0.6))):
        for r in range(6):
            q = r * PI / 3
            v = V(math.cos(q), math.sin(q), 0)
            K.leaf((f1, f2)[k % 3 > 0], p + v * 0.024 + Z * 0.05, v * 0.022 + Z * 0.004, V(-v.y, v.x, 0) * 0.011)
    for m, q in (('grass_b', g1), ('grass_c', g2), ('grass_b', g3), ('bloom', f1), ('bloom_b', f2)):
        if q.bm.faces:
            decal(deco(t, m, q))
        else:
            q.bm.free()


def pitch(name, m, x, y, half, h, look, **k):
    """Something on the lawn."""
    return thing(name, m, V(x, y, TZ), half, h, look, turf_at(x, y), **k)


# ===================================================================== the legs =====================================================================
def leg(s, hip, knee, ankle, foot, front, spare):
    """A leg on side s (-1 is the front of the picture): hip, knee and ankle as (x, z), and the paw turned foot degrees."""
    n = Y * s
    yy = lambda d: CY + s * d  # noqa: E731
    # the hip: a bearing on the body
    f = Fine().cyl(V(hip[0], yy(1.13), hip[1]), 0.33, 0.13, axis=n, seg=28, bev=0.02)
    p = part('hip', 'iron_b', f)
    q = Shape()
    for k in range(10):
        a = 2 * PI * k / 10
        q.cyl(V(hip[0] + 0.28 * math.cos(a), yy(1.197), hip[1] + 0.28 * math.sin(a)), 0.02, 0.012, axis=n, seg=6)
    deco(p, 'steel', q)
    anchor(p, V(hip[0], yy(1.195), hip[1]), n)
    # the shin hangs on the inside of the knee
    y0, y1 = 0.86, 1.19
    f = Fine()
    f.prism(capsule(knee, ankle, 0.2, 0.17, yy(y0 + 0.05)), n * (y1 - y0 - 0.05), 0.025)
    sh = part('shin', 'iron', f)
    d = V(ankle[0] - knee[0], 0, ankle[1] - knee[1])
    L = d.length
    d.normalize()
    ex = V(-d.z, 0, d.x)                          # across the shin
    K0 = V(knee[0], 0, knee[1])
    A0 = V(ankle[0], 0, ankle[1])
    at = lambda u, w, dy: K0 + d * u + ex * w + Y * yy(dy)  # noqa: E731
    q = Shape()                                   # a hydraulic cylinder behind it
    b = -1 if front else 1
    q.tube([at(0.1, b * 0.2, 1.02), at(L * 0.55, b * 0.27, 1.02)], [0.075, 0.075], seg=12)
    deco(sh, 'copper', q)
    q = Shape().tube([at(L * 0.55, b * 0.27, 1.02), at(L - 0.05, b * 0.2, 1.02)], [0.035, 0.035], seg=9)
    K.torus(q, at(L * 0.55, b * 0.27, 1.02), 0.066, 0.016, axis=d, seg=14, ring=5)
    deco(sh, 'steel', q)
    anchor(sh, V(knee[0], yy(y1), knee[1]), n)
    # its cover
    u0, u1 = 0.37, L + 0.02
    w0, w1 = 0.2, 0.17
    f = Fine()
    f.prism([at(u, w, y1 + 0.007) for u, w in ((u0, -w0 + 0.06), (u0, w0 - 0.06), (u0 + 0.06, w0), (u1 - 0.05, w1), (u1, w1 - 0.05), (u1, -w1 + 0.05), (u1 - 0.05, -w1), (u0 + 0.06, -w0))], n * 0.135, 0.022)
    c = part('shin_cover', 'tin', f)
    q = Shape()
    q.box(V(-0.13, u1 - 0.13, 0), V(0.13, u1 - 0.07, 0.008), 0.003, frame(at(0, 0, y1 + 0.142), ex, d, ex.cross(d) if ex.cross(d).dot(n) > 0 else -ex.cross(d)))
    deco(c, 'belly', q)
    um = (u0 + u1) / 2 - 0.02
    anchor(sh, at(um, 0, y1), n)
    scr(c, at(um, 0, y1 + 0.142), n, True)
    # the thigh, with its cogs
    f = Fine()
    f.prism(capsule(hip, knee, 0.42, 0.24, yy(1.196)), n * 0.206, 0.025)
    t = part('thigh', 'iron', f)
    deco(t, 'brass', gear(Shape(), V(knee[0], yy(1.33), knee[1]), n, 0.25, 14, 0.09, 0.045))
    deco(t, 'steel', gear(Shape(), V(hip[0], yy(1.34), hip[1]), n, 0.43, 22, 0.07, 0.04))
    f = Fine()
    f.prism(capsule(hip, knee, 0.385, 0.215, yy(1.409)), n * 0.14, 0.03)
    c = part('thigh_cover', 'tin', f)
    q, rv = Shape(), Shape()
    q.prism(capsule(hip, knee, 0.4, 0.23, yy(1.409)), n * 0.05)
    deco(c, 'tin_b', q)
    for k, v in enumerate(capsule(hip, knee, 0.335, 0.165, yy(1.55), 6)):
        rv.cyl(v, 0.018, 0.016, axis=n, seg=6)
    deco(c, 'rivet', rv)
    anchor(t, V(hip[0], yy(1.402), hip[1]), n)
    anchor(t, V(knee[0], yy(1.402), knee[1]), n)
    scr(c, V(hip[0], yy(1.549), hip[1]), n, True)
    scr(c, V(knee[0], yy(1.549), knee[1]), n, min_cx=0.12 if spare else 0)
    # the paw
    g = Matrix.Translation(V(ankle[0], yy(1.03), ankle[1])) @ Matrix.Rotation(-foot * D2R, 4, 'Y')
    f = Fine()
    f.px.box(V(-0.26, -0.27, -0.5), V(0.42, 0.27, -0.19), 0, g)
    f.look(lambda q: place(K.blend(q, [(V(-0.02, 0, -0.35), (0.27, 0.28, 0.17)), (V(0.14, 0, -0.38), (0.27, 0.27, 0.13))], 0.03), g))
    p = part('paw', 'belly', f)
    q = Shape()
    q.cyl(V(0, 0, -0.21), 0.15, 0.09, seg=16)
    deco(p, 'iron_b', place(q, g))
    q, r = Shape(), Shape()
    for a in (-0.17, 0.0, 0.17):
        q.blob(V(0.33 - abs(a) * 0.35, a, -0.39), (0.12, 0.085, 0.1), seg=10, rings=7)
        r.cyl(V(0.45 - abs(a) * 0.35, a, -0.43), 0.024, 0.09, axis=V(1, 0, -0.3), r2=0.004, seg=7)
    deco(p, 'belly', place(q, g))
    deco(p, 'iron', place(r, g))
    q = Shape()                                   # the pads under it
    q.blob(V(0.0, 0, -0.5), (0.13, 0.15, 0.022), seg=12, rings=5)
    for a in (-0.16, 0, 0.16):
        q.blob(V(0.26 - abs(a) * 0.3, a, -0.485), (0.06, 0.055, 0.024), seg=9, rings=5)
    deco(p, 'rubber', place(q, g))
    r3 = g.to_3x3()
    scr(p, g @ V(0.0, s * 0.27, -0.35), r3 @ n, True)
    if foot:
        scr(p, g @ V(0.02, 0, -0.5), -(r3 @ Z), min_cx=0.1)      # you can see under this one
    else:
        q = g @ V(0.22, -s * 0.11, -0.5)
        anchor(turf_at(q.x, q.y), V(q.x, q.y, U1), Z)


# ===================================================================== the body =====================================================================
def rivets(p, pts, m='rivet', r=0.021):
    q = Shape()
    for x, t in pts:
        o, n = F(x, t)
        q.cyl(o + n * 0.005, r, 0.016, axis=n, seg=6)
    deco(p, m, q)


def seam(x0, x1, t0, t1, skip=(), dx=0.17, dt=9.5):
    """Where the rivets of a panel go: along its edges."""
    out = []
    a, b = x0 + 0.05, x1 - 0.05
    c, d = t0 + 3, t1 - 3
    for x in span(a, b, round((b - a) / dx)):
        out += [(x, c), (x, d)]
    for t in span(c, d, round((d - c) / dt))[1:-1]:
        out += [(a, t), (b, t)]
    return [(x, t) for x, t in out if all(abs(x - u) > 0.24 or abs(t - w) > 14 for u, w in skip)]


def panel(name, m, x0, x1, t0, t1, screws, hole=None):
    """A piece of the skin; hole = (x, t, half length, half angle, squareness). screws: (x, t, minCx), the first is always there."""
    f = Fine()
    nx, nt = max(3, round((x1 - x0) / 0.14)), max(4, round((t1 - t0) / 6))
    if hole:
        x, t, a, b, pw = hole
        f.look(lambda q: K.ringed(q, F, (x0, x1, t0, t1), (x, t, a, b), 0.07, 48, 3, pw))
        K.ringed(f.px, F, (x0, x1, t0, t1), (x, t, a, b), TH, 16, 1, pw)
    else:
        f.look(lambda q: K.strip(q, F, span(x0, x1, nx), lambda u: t0, lambda u: t1, nt, 0.07))
        K.strip(f.px, F, span(x0, x1, 3), lambda u: t0, lambda u: t1, max(3, round((t1 - t0) / 12)), TH)
    p = part(name, m, f)
    rivets(p, seam(x0, x1, t0, t1, [q[:2] for q in screws]))
    for k, (x, t, mc) in enumerate(screws):
        scr(p, *F(x, t), k == 0 or not mc, mc)
    return p


def cap_ring(end, u, t):
    """The rounded ends of the body: u from 0 (where it joins) to 90 degrees."""
    w, h, zc = _hull(end)
    x = 0.5 * math.sin(u * D2R) ** (2 / 2.4)
    k = max(0.001, math.cos(u * D2R)) ** (2 / 2.4)
    sg = 1 if end > 0 else -1
    s, c = math.sin(t * D2R), math.cos(t * D2R)
    r = k * (abs(s) ** PW + abs(c) ** PW) ** (-1 / PW)
    return V(end + sg * (0.006 + x), CY - w * s * r, zc + h * c * r)


def cap(end, name, m):
    us = [0, 12, 24, 35, 45, 54, 62, 67, 71]
    f = Fine()
    f.look(lambda q: loft(q, [[cap_ring(end, u, t) for t in range(0, 360, 8)] for u in us], True, True))
    loft(f.px, [[cap_ring(end, u, t) for t in range(0, 360, 20)] for u in (0, 28, 55, 71)])
    p = part(name, m, f)
    q = Shape()
    for t in range(0, 360, 12):
        a, b, c = cap_ring(end, 9, t), cap_ring(end, 14, t), cap_ring(end, 9, t + 2)
        n = (b - a).cross(c - a).normalized()
        if n.dot(a - V(end, CY, _hull(end)[2])) < 0:
            n = -n
        q.cyl(a + n * 0.004, 0.021, 0.016, axis=n, seg=6)
    deco(p, 'rivet', q)
    return p, cap_ring(end, 71, 0).x


def window(name, x, t, a, b, pw, mc=0.0):
    """The brass frame of a window in a panel, with the glass."""
    f = Fine()

    def loops(n, d0, d1, k):
        pwr = lambda v: math.copysign(abs(v) ** (2 / pw), v)  # noqa: E731
        ring = lambda s, ds, d: [F(x + (a + ds) * pwr(math.cos(2 * PI * i / n)), t + (b + ds * 57) * pwr(math.sin(2 * PI * i / n)), d)[0] for i in range(n)]  # noqa: E731
        return [ring(1, -0.012, d0), ring(1, k, d0), ring(1, k, d1), ring(1, -0.012, d1)]
    f.look(lambda q: tyre(q, loops(40, 0.006, 0.05, 0.075)))
    tyre(f.px, loops(12, 0.006, 0.05, 0.075))
    p = part(name, 'brass', f, mc, bev=0.012, seg=1)
    return p


def body():
    # ----- the ribs, under the panels
    for x in (-1.1, -0.46, 0.62):
        f = Fine()
        ds = (-TH - 0.006, -TH - 0.085)
        lp = lambda n: [[F(x + dx, 360 * i / n, d)[0] for i in range(n)] for dx, d in ((-0.07, ds[0]), (0.07, ds[0]), (0.07, ds[1]), (-0.07, ds[1]))]  # noqa: B023, E731
        f.look(lambda q: tyre(q, lp(54)))  # noqa: B023
        tyre(f.px, lp(30))
        r = part('rib', 'iron_b', f)
        for t in ((60, -60, 0) if x < -1 else (180,)):     # the others wait for the belly: there are windows in the sides
            o, n = F(x, t, ds[0])
            anchor(r, o, n)
        q = Shape()
        for t in range(9, 360, 18):
            o, n = F(x, t, ds[0])
            q.cyl(o + n * 0.001, 0.028, 0.008, axis=n, seg=8)
        decal(deco(r, 'iron', q))
    # ----- the deck, on the floor of the hull
    deck = []
    for x0, x1 in ((XA + 0.05, -0.335), (-0.327, XB - 0.05)):
        p = part('deck', 'oak', bx(x0, x1, CY - 0.67, CY + 0.67, D0, D1, 0.3), bev=0.012)
        decal(deco(p, 'oak_b', K.joints(Shape(), x0, x1, CY - 0.67, CY + 0.67, D1, 0.7, 0.168, 0.005, True)))
        deck.append(p)
    crew(deck)
    # ----- the skin. On both sides an engine-room panel, a large window and a porthole
    T0, T1 = 36, 112
    S = ((-1.72, -0.664), (-0.656, 0.396), (0.404, 1.3))
    for s in (1, -1):
        tt = lambda a, b: (a, b) if s > 0 else (-b, -a)  # noqa: B023, E731
        x0, x1 = S[0]
        p = panel('flank', 'tin', x0, x1, *tt(T0, T1), [(-1.5, s * 50, 0), (-0.86, s * 50, 0.05)])
        # louvres for the engine room, and a patch where a cat went wrong with the drill
        q = Shape()
        for k in range(4):
            t = 62 + k * 6.5
            o, n = F(-1.2, s * t)
            fr = frame(o, X, n.cross(X), n)
            q.box(V(-0.24, -0.03, -0.02), V(0.24, 0.03, 0.022), 0.012, fr)
        deco(p, 'tin_b', q)
        q = Shape()
        K.skin(q, lambda x, t: F(x, t, 0.004), (-0.99, -0.74), (s * 82, s * 103), (4, 5), 0.004)
        deco(p, 'patch', q)
        rivets(p, [(a, s * b) for a in (-0.965, -0.765) for b in (84, 92.5, 101)] + [(-0.865, s * 84), (-0.865, s * 101)], 'steel', 0.016)
        x0, x1 = S[1]
        p = panel('side', 'belly' if s > 0 else 'tin', x0, x1, *tt(T0, T1), [(-0.36, s * 100.5, 0), (0.2, s * 98.5, 0.1)], (-0.13, s * 69, 0.33, 18, 4))
        w = window('window', -0.13, s * 69, 0.33, 18, 4)
        gl = Shape()
        K.skin(gl, lambda x, t: F(x, t, -0.02), (-0.46, 0.2), (s * 51, s * 87), (6, 6), 0)
        deco(w, 'pane', gl)
        bars = Shape()
        for (xa, ta), (xb, tb) in (((-0.13, 51.5), (-0.13, 86.5)), ((-0.455, 69), (0.195, 69))):
            pts = [F(xa + (xb - xa) * k / 6, s * (ta + (tb - ta) * k / 6), 0.01)[0] for k in range(7)]
            bars.tube(pts, [0.013] * 7, seg=6)
        deco(w, 'brass', bars)
        x0, x1 = S[2]
        p = panel('shoulder', 'tin', x0, x1, *tt(T0, T1), [(1.11, s * 47, 0)], (0.88, s * 68, 0.17, 10, 2))
        w2 = window('porthole', 0.88, s * 68, 0.17, 10, 2)
        gl = Shape()
        K.skin(gl, lambda x, t: F(x, t, -0.02), (0.71, 1.05), (s * 58, s * 78), (4, 4), 0)
        deco(w2, 'pane', gl)
        for w_, sx, st in ((w, 0.27, 51), (w2, 0.88, 82.5)):
            f_, n_ = F(sx, s * st, 0.05)          # an eyelet for the screw
            deco(w_, 'brass', Shape().cyl(f_ - n_ * 0.02, 0.17, 0.05, axis=n_, seg=18, bev=0.01))
            scr(w_, f_ + n_ * 0.006, n_, True)
    # the back
    tops = []
    for name, (x0, x1), sc in (('back', (-1.72, -0.704), [(-1.5, 18, 0), (-0.95, -24, 0.1)]), ('back', (-0.696, 0.126), [(-0.5, 25, 0), (-0.06, -25, 0.15)]), ('withers', (0.134, 1.3), [(0.33, 18, 0)])):
        p = panel(name, 'tin_b', x0, x1, -35.4, 35.4, sc)
        tops.append(p)
    # the belly curls up at the sides, so that its screws point outwards, over the edge of the lawn
    for x0, x1, xs in ((-1.72, -0.134, -0.62), (-0.126, 1.3, 0.38)):
        p = panel('belly', 'belly', x0, x1, 112.6, 247.4, [(xs, 127.5, 0), (xs, 232.5, 0)])
        q = Shape()
        for k in range(5):
            x = x0 + (x1 - x0) * (k + 0.5) / 5
            K.skin(q, lambda a, b: F(a, b), (x - 0.012, x + 0.012), (140, 220), (1, 10), 0.004)
        decal(deco(p, 'belly_b', q))
    # ----- the ends
    p, x = cap(XB, 'chest', 'belly')
    zc = _hull(XB)[2]
    c = V(x + 0.006, CY, zc - 0.05)
    f = Fine()
    fr = facing(c, X)
    f.px.box(V(-0.24, -0.29, 0), V(0.24, 0.29, 0.135), 0, fr)
    out = [(-0.24, 0.29), (0.24, 0.29), (0.24, -0.02), (0.13, -0.2), (0, -0.29), (-0.13, -0.2), (-0.24, -0.02)]
    f.look(lambda q: q.prism([fr @ V(a, b, 0) for a, b in out], X * 0.135, 0.02))
    q = part('shield', 'tin', f)
    deco(q, 'brass', Shape().prism([fr @ V(a * 1.14, b * 1.12, 0) for a, b in out], X * 0.06, 0.01))
    scr(q, c + X * 0.135 + Z * 0.06, X, True)
    anchor(p, V(x, CY, zc), X)
    for s in (1, -1):
        a, b, d = cap_ring(XB, 26, s * 97), cap_ring(XB, 32, s * 97), cap_ring(XB, 26, s * 100)
        n = (b - a).cross(d - a).normalized()
        n = n if n.y * s < 0 else -n
        scr(p, a + n * 0.002, n, s > 0, 0 if s > 0 else 0.15)
    p, x = cap(XA, 'rump', 'tin')
    tail(p, x)
    return tops


def tail(rump, x):
    """It wags: three pieces and a tip."""
    zc = _hull(XA)[2]
    pts = [V(x - 0.007, CY, zc + 0.17), V(x - 0.42, CY, zc + 0.25), V(x - 0.66, CY + 0.03, zc + 0.68), V(x - 0.7, CY + 0.05, zc + 1.18), V(x - 0.55, CY + 0.06, zc + 1.62)]
    anchor(rump, V(x, CY + 0.05, zc + 0.17), -X)
    scr(rump, V(x, CY - 0.02, zc - 0.37), -X, min_cx=0.1)
    for s in (1, -1):
        a, b, d = cap_ring(XA, 26, s * 84), cap_ring(XA, 32, s * 84), cap_ring(XA, 26, s * 87)
        n = (b - a).cross(d - a).normalized()
        scr(rump, a + (n if n.y * s < 0 else -n) * 0.002, n if n.y * s < 0 else -n, s > 0, 0 if s > 0 else 0.3)
    for k in range(3):
        a, b = pts[k], pts[k + 1]
        d = (b - a).normalized()
        r0, r1 = (0.25, 0.21, 0.18)[k], (0.21, 0.18, 0.15)[k]
        a1, b1 = a if k == 0 else a + d * 0.05, b - d * 0.05
        f = Fine()
        if k == 0:
            f.px.cyl(a - X * 0.19, 0.25, 0.38, axis=X, seg=14)
        else:
            f.px.cyl((a1 + b1) / 2, r0, (b1 - a1).length, axis=d, seg=14)
        f.look(lambda q: K.turned(q, [(0, 0), (r0 * 0.9, 0), (r0, 0.03), (r1 * 1.05, (b1 - a1).length - 0.03), (r1 * 0.9, (b1 - a1).length), (0, (b1 - a1).length)], a1, d, 26))  # noqa: B023
        p = part('tail', ('tin', 'tin_b', 'tin')[k], f)
        q = Shape()
        for u in (0.0, 0.035, 0.07):                 # a rubber bellows in the joint
            K.torus(q, b1 + d * (u + 0.012), r1 * 0.8, 0.03, axis=d, seg=20, ring=6)
        q.blob(b, (r1 * 0.72,) * 3, seg=12, rings=8)
        deco(p, 'rubber', q)
        s = -1 if k != 1 else 1
        m = a1 + (b1 - a1) * (0.85 if k == 0 else 0.5)
        rm = max(r0, r1)
        q = Shape().cyl(m + Y * s * (rm - 0.03), 0.17, 0.08, axis=Y * s, seg=18, bev=0.012)
        deco(p, 'iron_b', q)
        scr(p, m + Y * s * (rm + 0.011), Y * s, True)
    c = pts[4] - V(0.04, 0, 0.12)
    f = Fine()
    f.px.cyl(c + Z * 0.02, 0.2, 0.44, seg=12)
    f.look(lambda q: K.blend(q, [(c, (0.21, 0.21, 0.22)), (c + V(0.05, 0, 0.17), (0.16, 0.16, 0.14)), (c + V(-0.03, 0, -0.17), (0.13, 0.13, 0.12))], 0.045))
    p = part('tail_tip', 'belly', f)
    scr(p, c + Z * 0.24 + V(0.04, 0, 0.065), Z, True)


def crew(deck):
    """Who works in there: the engine room aft, the mess forward."""
    aft, fore = deck
    # the engine: a mouse in a wheel
    c = V(-1.27, CY - 0.2, DZ)

    def wheel(q):
        for y in (-0.15, 0.15):
            K.torus(q, V(0, y, 0.5), 0.4, 0.02, axis=Y, seg=30, ring=6)
            K.spokes(q, V(0, y, 0.5), Y, 0.4, 3, 0.02, 0.02)
        for k in range(22):
            a = 2 * PI * k / 22
            q.cyl(V(0.4 * math.cos(a), 0, 0.5 + 0.4 * math.sin(a)), 0.012, 0.3, axis=Y, seg=5)
    p, d = thing('wheel', 'steel', c, (0.4, 0.17), 0.94, wheel, aft, at=(0, 0, 0.94))
    d('iron', lambda q: [q.prism([V(-0.22, y - 0.015, 0), V(0.22, y - 0.015, 0), V(0.05, y - 0.015, 0.52), V(-0.05, y - 0.015, 0.52)], Y * 0.03) for y in (-0.2, 0.2)] + [q.cyl(V(0, 0, 0.5), 0.03, 0.44, axis=Y, seg=9)] + [q.box(V(-0.17, -0.17, 0.9), V(0.17, 0.17, 0.94), 0.01)])
    d('mouse', lambda q: K.blend(q, [(V(-0.03, 0, 0.2), (0.12, 0.07, 0.075)), (V(0.1, 0, 0.23), (0.06, 0.05, 0.05)), (V(0.16, 0, 0.215), (0.03, 0.025, 0.025))], 0.025).tube([V(-0.14, 0, 0.2), V(-0.22, 0.02, 0.26), V(-0.27, 0, 0.36)], [0.012, 0.01, 0.005], seg=5))
    d('pink', lambda q: [q.cyl(V(0.07, y, 0.285), 0.034, 0.012, axis=X, seg=10) for y in (-0.045, 0.045)])
    # the boiler with its gauges
    p, d = thing('boiler', 'copper', V(-1.25, CY + 0.36, DZ), (0.34, 0.2), 0.72, lambda q: K.turned(q, [(0, -0.36), (0.17, -0.34), (0.22, -0.26), (0.22, 0.26), (0.17, 0.34), (0, 0.36)], V(0, 0, 0.3), axis=X, seg=24), aft, at=(0.1, 0, 0.72))
    d('iron', lambda q: [K.torus(q, V(x, 0, 0.3), 0.222, 0.014, axis=X, seg=24, ring=5) for x in (-0.18, 0, 0.18)] + [q.box(V(x - 0.03, -0.17, 0), V(x + 0.03, 0.17, 0.12), 0.01) for x in (-0.2, 0.2)])
    d('brass', lambda q: q.cyl(V(0.1, 0, 0.6), 0.17, 0.24, seg=18, bev=0.02).tube([V(-0.15, 0, 0.5), V(-0.15, 0, 0.75), V(-0.3, 0, 0.85), V(-0.36, 0, 0.75)], [0.035] * 4, seg=8))
    d('gauge', lambda q: [q.cyl(V(x, 0.215, 0.36), 0.06, 0.03, axis=Y, seg=14) for x in (-0.09, 0.09)])
    # the cat at the lever that wags the tail
    q = V(-0.7, CY + 0.2, DZ)
    p, d = thing('tail_lever', 'iron_b', V(-0.66, CY - 0.4, DZ), (0.17, 0.17), 0.42, lambda q: q.box(V(-0.15, -0.15, 0), V(0.15, 0.15, 0.3), 0.03).cyl(V(0, 0, 0.36), 0.12, 0.12, seg=16), aft)
    d('red', lambda q: q.tube([V(0.13, 0.1, 0.15), V(0.15, 0.2, 0.42)], [0.018] * 2, seg=6).blob(V(0.15, 0.2, 0.44), (0.045,) * 3, seg=9, rings=6))
    d('lamp', lambda q: q.blob(V(-0.09, -0.155, 0.2), (0.03, 0.012, 0.03), seg=8, rings=5))
    d('alarm', lambda q: q.blob(V(0.05, -0.155, 0.2), (0.03, 0.012, 0.03), seg=8, rings=5))
    K.cat(B, 'stoker', q, 0, 'cat_b', 'white', size=1.3)
    # the mess: two cats at cards, with fish
    tb = V(0.33, CY - 0.18, DZ)
    p, d = thing('card_table', 'oak_b', tb, (0.18, 0.2), 0.3, lambda q: q.cyl(V(0, 0, 0.285), 0.25, 0.03, seg=24, bev=0.008).cyl(V(0, 0, 0.14), 0.03, 0.28, seg=8).cyl(V(0, 0, 0.015), 0.13, 0.03, seg=14), fore)
    d('coat_c', lambda q: q.cyl(V(0, 0, 0.301), 0.225, 0.004, seg=24), True)
    d('paper', lambda q: [q.box(V(-0.035, -0.05, 0.304 + 0.001 * k), V(0.035, 0.05, 0.307 + 0.001 * k), 0, at_(V(0.2 * math.cos(k * 1.3) * 0.7, 0.17 * math.sin(k * 1.3), 0), 40 * k)) for k in range(6)])
    K.cat(B, 'card_cat', V(-0.11, CY - 0.13, DZ), 78, 'cat_c', 'white', size=1.15)
    K.cat(B, 'card_cat', V(0.78, CY - 0.2, DZ), -80, 'cat', 'white', size=1.15)
    def can(q, o, r=0.09):
        q.cyl(o + Z * 0.06, r, 0.12, seg=16, bev=0.008)
    p, d = thing('tins', 'steel', V(0.06, CY + 0.46, DZ), (0.32, 0.18), 0.37, lambda q: [can(q, V(-0.21 + 0.21 * i + 0.1 * j, 0.0, 0.123 * j)) for j in range(3) for i in range(3 - j)], fore, at=(0, 0, 0.37))
    d('fish', lambda q: [q.cyl(V(-0.21 + 0.21 * i + 0.1 * j, 0.0, 0.123 * j + 0.06), 0.0915, 0.07, seg=16) for j in range(3) for i in range(3 - j)])
    p, d = thing('neck_ladder', 'oak', V(0.58, CY + 0.38, DZ), (0.17, 0.17), 0.95, lambda q: [bar(q, V(0.1, y, 0), V(-0.05, y, 0.95), 0.035) for y in (-0.15, 0.15)] + [bar(q, V(0.1 - 0.15 * z / 0.95, -0.15, z), V(0.1 - 0.15 * z / 0.95, 0.15, z), 0.03, side=X) for z in (0.12, 0.28, 0.44, 0.6, 0.76)] + [q.box(V(-0.17, -0.17, 0.9), V(0.17, 0.17, 0.95), 0.01)], fore)
    p, d = thing('basket', 'straw', V(1.02, CY + 0.34, DZ), (0.22, 0.2), 0.2, lambda q: (K.hoop(q, [(0.2, 0.0), (0.26, 0.0), (0.27, 0.14), (0.22, 0.14)], seg=22), q.cyl(V(0, 0, 0.03), 0.21, 0.06, seg=18)), fore, at=False)
    d('cloth', lambda q: K.pillow(q, V(0, 0, 0.1), (0.42, 0.4, 0.12), n=9))
    anchor(p, V(1.02, CY + 0.34, DZ + 0.2))
    K.cat(B, 'sleeper', V(1.02, CY + 0.34, DZ + 0.207), 30, 'cat_c', 'white', 'curl', 1.0)


# ===================================================================== the neck and the head =====================================================================
NA = V(0.22, 0, 0.9755).normalized()
N0 = V(1.08, CY, 4.86)
HT = 58.0                                        # the head looks to the camera
HD = V(math.sin(HT * D2R), -math.cos(HT * D2R), 0)
HO = N0 + NA * 0.72 + V(HD.x * 0.2, HD.y * 0.2, 0.09)
HM = at_(HO, HT)
HR = HM.to_3x3()
H = lambda x, y, z: HM @ V(x, y, z)  # noqa: E731


def neck():
    def ring(name, m, u0, u1, prof, r):
        f = Fine()
        f.px.cyl(N0 + NA * (u0 + u1) / 2, r, u1 - u0, axis=NA, seg=20)
        f.look(lambda q: K.turned(q, prof, N0, NA, 40))
        return part(name, m, f)
    p = ring('neck', 'iron_b', 0.0, 0.2, [(0, -0.1), (0.56, -0.1), (0.56, 0.05), (0.52, 0.09), (0.5, 0.18), (0.46, 0.2), (0, 0.2)], 0.5)
    q = Shape()
    e1 = Y.cross(NA).normalized()
    ar = lambda a, r, u: N0 + NA * u + (e1 * math.cos(a) + Y * math.sin(a)) * r  # noqa: E731
    for k in range(14):
        q.cyl(ar(2 * PI * k / 14 + 0.2, 0.54, 0.065), 0.028, 0.03, axis=NA, seg=6)
    deco(p, 'steel', q)
    anchor(p, N0 + NA * 0.2, NA)
    p = ring('bellows', 'rubber', 0.207, 0.41, [(0, 0.207), (0.4, 0.207)] + [(0.45 if k % 2 else 0.38, 0.215 + 0.027 * k) for k in range(8)] + [(0.4, 0.41), (0, 0.41)], 0.44)
    anchor(p, N0 + NA * 0.41, NA)
    p = ring('collar', 'collar', 0.417, 0.68, [(0, 0.417), (0.5, 0.417), (0.53, 0.44), (0.53, 0.655), (0.5, 0.68), (0, 0.68)], 0.53)
    q, q2 = Shape(), Shape()
    for u in (0.45, 0.645):
        K.torus(q, N0 + NA * u, 0.532, 0.012, axis=NA, seg=44, ring=5)
    deco(p, 'collar_b', q)
    for k in range(16):
        a = 2 * PI * k / 16
        o = ar(a, 0.53, 0.55)
        if abs((o - N0 - NA * 0.55).normalized().dot(Y)) < 0.8 and (o - N0 - NA * 0.55).normalized().dot(HD) < 0.85:
            q2.cyl(o + (o - N0 - NA * 0.55).normalized() * 0.01, 0.04, 0.07, axis=(o - N0 - NA * 0.55), r2=0.004, seg=10)
    deco(p, 'steel', q2)
    c = N0 + NA * 0.55
    for s in (-1, 1):
        scr(p, c + Y * s * 0.531, Y * s, s < 0, 0 if s < 0 else 0.1)
    # the tag, on the side where the head looks
    d = V(HD.x, HD.y * 0.55, 0).normalized()
    o = c + d * 0.545 - Z * 0.12
    fr = facing(o, d)
    f = Fine()
    f.px.box(V(-0.21, -0.24, 0), V(0.21, 0.2, 0.135), 0, fr)
    f.look(lambda q: q.cyl(o + d * 0.07 - Z * 0.02, 0.22, 0.13, axis=d, seg=26, bev=0.02).box(V(-0.05, 0.16, 0.02), V(0.05, 0.28, 0.08), 0.01, fr))
    t = part('name_tag', 'gold', f)
    scr(t, o + d * 0.136 - Z * 0.02, d, True)


def R(a, z, d=0.0):
    """The walls of the head in its own frame: a in degrees, -90 is the face."""
    def pt(a_, z_):
        s, c = math.sin(a_ * D2R), math.cos(a_ * D2R)
        r = (abs(s) ** 4.2 + abs(c) ** 4.2) ** (-1 / 4.2)
        k = 1 - 0.1 * max(0, z_ - 0.45) ** 1.7 - 0.09 * max(0, 0.4 - z_) ** 1.4
        return V(0.7 * k * c * r, 0.66 * k * s * r, z_)
    p = pt(a, z)
    n = (pt(a + 0.5, z) - pt(a - 0.5, z)).cross(pt(a, z + 0.01) - pt(a, z - 0.01)).normalized()
    return HM @ (p + n * d), HR @ n


def head():
    # ----- the floor, and who stands on it
    def outline(k, z, n):
        out = []
        for i in range(n):
            a = 2 * PI * i / n
            s, c = math.sin(a), math.cos(a)
            r = (abs(s) ** 4.2 + abs(c) ** 4.2) ** (-1 / 4.2)
            out.append(H(0.7 * k * c * r, 0.66 * k * s * r, z))
        return out
    f = Fine()
    f.look(lambda q: loft(q, [outline(k, z, 56) for k, z in ((0.8, 0.0), (0.9, 0.025), (0.95, 0.08), (0.96, 0.16))]))
    loft(f.px, [outline(0.95, z, 16) for z in (0.0, 0.16)])
    fl = part('head_floor', 'belly', f)
    scr(fl, H(-0.47, -0.4, 0.0), -Z, min_cx=0.1)
    c = H(0, 0.17, 0.167)
    seat, d = thing('seat', 'red', c, (0.28, 0.22), 0.7, lambda q: q.box(V(-0.22, -0.2, 0.6), V(0.22, 0.2, 0.7), 0.03).box(V(-0.22, 0.16, 0.64), V(0.22, 0.22, 0.8), 0.03), fl, turn=HT, at=(-0.28, 0, 0.36), n=(-1, 0, 0))
    d('iron', lambda q: q.cyl(V(0, 0, 0.3), 0.07, 0.6, seg=12).cyl(V(-0.14, 0, 0.33), 0.17, 0.276, axis=X, seg=18, bev=0.012).cyl(V(0, 0, 0.02), 0.16, 0.04, seg=16))
    cc = H(0, 0.06, 0.874)
    cp = K.cat(B, 'captain', cc, HT, 'cat', 'white', size=1.25)
    g = at_(cc, HT, 1.25)
    deco(cp, 'white', place(Shape().cyl(V(0, -0.045, 0.378), 0.062, 0.04, seg=16, r2=0.075, bev=0.006), g))
    deco(cp, 'navy', place(Shape().cyl(V(0, -0.045, 0.358), 0.062, 0.018, seg=16).cyl(V(0, -0.1, 0.352), 0.045, 0.008, seg=12), g))
    deco(cp, 'gold', place(Shape().blob(V(0, -0.109, 0.372), (0.014, 0.008, 0.014), seg=7, rings=5), g))
    p, d = thing('controls', 'iron_b', H(0, -0.32, 0.167), (0.4, 0.17), 0.68, lambda q: q.prism([V(-0.4, -0.15, 0), V(-0.4, 0.13, 0), V(-0.4, 0.17, 0.52), V(-0.4, -0.02, 0.68), V(-0.4, -0.15, 0.68)], X * 0.8, 0.02), fl, turn=HT, at=(0, -0.0, 0.68))
    d('gauge', lambda q: [q.cyl(V(x, 0.082, 0.6), 0.05, 0.02, axis=V(0, 0.64, 0.77), seg=14) for x in (-0.28, -0.14, 0.14, 0.28)])
    d('alarm', lambda q: [q.blob(V(x, 0.14, 0.555), (0.018,) * 3, seg=7, rings=5) for x in (-0.33, 0.33, 0.21)])
    d('brass', lambda q: K.torus(q, V(0, 0.21, 0.66), 0.11, 0.016, axis=V(0, 0.8, 0.6), seg=22, ring=6))
    # ----- the walls
    z0, z1 = 0.17, 1.02

    def wall(name, m, a0, a1):
        f = Fine()
        f.look(lambda q: K.strip(q, R, span(a0, a1, 16), lambda u: z0, lambda u: z1, 6, 0.06))
        K.strip(f.px, R, span(a0, a1, 6), lambda u: z0, lambda u: z1, 2, TH)
        p = part(name, m, f)
        q = Shape()
        for z in span(z0 + 0.06, z1 - 0.06, 5):
            for a in (a0 + 3.5, a1 - 3.5):
                o, n = R(a, z)
                q.cyl(o + n * 0.004, 0.019, 0.016, axis=n, seg=6)
        deco(p, 'rivet', q)
        return p
    face = wall('face', 'tin', -135.6, -44.4)
    back = wall('nape', 'tin_b', 44.4, 135.6)
    cheek = {1: wall('cheek', 'tin', -43.8, 43.8), -1: wall('cheek', 'tin', 136.2, 223.8)}
    o, n = R(90, 0.42)
    scr(back, o, n, True)
    # ----- the brow under the dome
    f = Fine()
    circ = lambda r, z, k: [H(r * math.cos(2 * PI * i / k), r * math.sin(2 * PI * i / k) + 0.02, z) for i in range(k)]  # noqa: E731
    f.look(lambda q: tyre(q, [outline(0.985, 1.027, 48), outline(1.0, 1.05, 48), outline(0.98, 1.11, 48), outline(0.9, 1.16, 48), circ(0.48, 1.16, 48), circ(0.48, 1.027, 48)], True))
    tyre(f.px, [outline(0.98, 1.027, 24), outline(0.95, 1.16, 24), circ(0.48, 1.16, 24), circ(0.48, 1.027, 24)])
    br = part('brow', 'tin_b', f)
    for x, y, mc in ((0.52, -0.46, 0), (-0.52, 0.46, 0), (-0.52, -0.46, 0.15)):
        scr(br, H(x * 0.98, y * 0.98, 1.16), Z, not mc, mc)
    f = Fine()
    arc = [(0.53 * math.cos(t * D2R), 1.167 + 0.52 * math.sin(t * D2R)) for t in range(0, 88, 9)]
    K.hoop(f, arc + [(r * 0.955, 1.167 + (z - 1.167) * 0.955) for r, z in reversed(arc)], (0, 0.02, 0), seg=36)     # hollow for the screws too: there's a captain in it
    place(f.px, HM)
    place(f, HM)
    dm = part('dome', 'glass', f)
    q = Shape()
    K.torus(q, V(0, 0.02, 1.185), 0.525, 0.024, seg=36, ring=6)
    for a in (0, 60, 120):
        q.tube([V(0.532 * math.cos(t * D2R) * math.cos(a * D2R), 0.02 + 0.532 * math.cos(t * D2R) * math.sin(a * D2R), 1.167 + 0.522 * math.sin(t * D2R)) for t in range(0, 181, 12)], [0.014] * 16, seg=6)
    q.cyl(V(0, 0.02, 1.685), 0.17, 0.04, seg=20, bev=0.01)
    deco(dm, 'brass', place(q, HM))
    scr(dm, H(0, 0.02, 1.706), Z, True)
    # ----- the eyes: the screw is the iris
    for s in (-1, 1):
        c = V(s * 0.325, -0.672, 0.735)
        f = Fine().cyl(c - Y * 0.07, 0.285, 0.14, axis=Y, seg=32, bev=0.02)
        place(f.px, HM)
        place(f, HM)
        p = part('eye', 'white', f)
        deco(p, 'iron', place(K.torus(Shape(), c - Y * 0.05, 0.29, 0.03, axis=Y, seg=34, ring=7), HM))
        deco(p, 'nose', place(Shape().cyl(c - Y * 0.142, 0.2, 0.006, axis=Y, seg=24), HM))
        lid = Shape()                                # an eyelid, a little sleepy
        K.shell(lid, lambda a, b: c + V(0.31 * math.cos(a), -0.03 - 0.16 * b, 0.31 * math.sin(a)), lambda a, b: c + V(0.27 * math.cos(a), -0.03 - 0.16 * b, 0.27 * math.sin(a)), (0.25 + 0.12 * s, PI - 0.25 + 0.12 * s), (0, 1), (16, 1))
        deco(p, 'tin_b', place(lid, HM))
        scr(p, HM @ (c - Y * 0.146), HR @ -Y, True)
        anchor(face, HM @ (c + Y * 0.007), HR @ -Y)
    # ----- the snout, the nose and the mouth
    sn0, sn1 = -0.668, -1.27
    f = Fine()
    f.px.box(V(-0.33, sn1, 0.03), V(0.33, sn0, 0.43), 0)
    f.look(lambda q: K.blend(q, [(V(0, -0.78, 0.22), (0.35, 0.2, 0.23)), (V(-0.12, -1.02, 0.19), (0.2, 0.26, 0.19)), (V(0.12, -1.02, 0.19), (0.2, 0.26, 0.19)), (V(0, -1.05, 0.28), (0.2, 0.22, 0.15))], 0.05))
    place(f.px, HM)
    place(f, HM)
    p = part('snout', 'belly', f)
    q = Shape().box(V(-0.17, -1.17, 0.4), V(0.17, -0.83, 0.436), 0.012)
    deco(p, 'belly_b', place(q, HM))
    q = Shape()
    for s in (-1, 1):
        for k in range(3):
            q.cyl(V(s * 0.27, -1.0 - 0.08 * (k % 2), 0.13 + 0.07 * k), 0.018, 0.05, axis=X, seg=7)
    deco(p, 'iron', place(q, HM))
    q = Shape()                                      # whiskers of wire
    for s in (-1, 1):
        for k in range(3):
            q.tube([V(s * 0.28, -1.0 - 0.08 * (k % 2), 0.13 + 0.07 * k), V(s * 0.45, -1.06, 0.1 + 0.11 * k), V(s * 0.6, -1.04, 0.04 + 0.16 * k)], [0.007, 0.006, 0.003], seg=4)
    deco(p, 'steel', place(q, HM))
    anchor(face, H(0, -0.66, 0.25), HR @ -Y)
    scr(p, H(0, -1.0, 0.438), Z, True)
    scr(p, H(-0.332, -0.86, 0.22), HR @ -X, min_cx=0.25)
    anchor(p, H(0, sn1, 0.27), HR @ -Y)
    f = Fine()
    f.px.box(V(-0.18, sn1 - 0.145, 0.09), V(0.18, sn1 - 0.007, 0.44), 0)
    f.look(lambda q: K.blend(q, [(V(-0.07, sn1 - 0.05, 0.3), (0.13, 0.1, 0.12)), (V(0.07, sn1 - 0.05, 0.3), (0.13, 0.1, 0.12)), (V(0, sn1 - 0.05, 0.2), (0.09, 0.09, 0.1))], 0.035))
    f.look(lambda q: q.cyl(V(0, sn1 - 0.1, 0.27), 0.16, 0.085, axis=Y, seg=20, bev=0.015))
    place(f.px, HM)
    place(f, HM)
    p = part('nose', 'nose', f)
    scr(p, H(0, sn1 - 0.145, 0.27), HR @ -Y, True)
    # the jaw hangs open
    g = HM @ Matrix.Translation(V(0, -0.7, -0.03)) @ Matrix.Rotation(0.2, 4, 'X')
    f = Fine()
    f.px.box(V(-0.26, -0.5, -0.17), V(0.26, 0.02, -0.03), 0)
    f.look(lambda q: K.blend(q, [(V(0, -0.1, -0.09), (0.25, 0.16, 0.08)), (V(0, -0.33, -0.09), (0.22, 0.18, 0.075))], 0.04))
    f.look(lambda q: q.cyl(V(0, -0.24, -0.15), 0.18, 0.05, seg=20, bev=0.01))
    place(f.px, g)
    place(f, g)
    p = part('jaw', 'belly', f)
    q = Shape()
    q.blob(V(0, 0, 0), (1, 1, 1), seg=14, rings=8, shape=lambda v: V(v.x * 0.13, -0.38 + v.y * 0.3, -0.005 + v.z * 0.035 - 0.12 * max(0, -v.y) ** 2))
    deco(p, 'tongue', place(q, g))
    q = Shape()
    for s in (-1, 1):
        for y in (-0.13, -0.24, -0.35):
            q.cyl(V(s * (0.19 - 0.09 * (y < -0.3)), y, 0.0), 0.03, 0.09, r2=0.004, seg=8)
    deco(p, 'steel', place(q, g))
    scr(p, g @ V(0, -0.24, -0.176), -Z, True)              # straight down, clear of the name tag
    # ----- the ears: one listens, the other has dozed off
    def ear(s, pts, m):
        x = 0.71
        n = len(pts)                                 # a smooth outline
        pts = [tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*(pts[(i + k) % n] for k in (-1, 0, 1, 2)))) for i in range(n) for t in (0, 0.25, 0.5, 0.75)]
        f = Fine()
        f.px.box(V(min(s * x, s * (x + 0.14)), -0.19, 0.5), V(max(s * x, s * (x + 0.14)), 0.27, 1.0), 0, HM)
        f.look(lambda q: q.prism([H(s * x, a, b) for a, b in pts], HR @ X * s * 0.12, 0.03))
        p = part('ear', m, f)
        mid = V(0, 0.04, 0.75)
        q = Shape().prism([H(s * (x + 0.12), mid.y + (a - mid.y) * 0.78, mid.z + (b - mid.z) * 0.8) for a, b in pts], HR @ X * s * 0.012, 0.004)
        deco(p, 'belly', q)
        k = V(s * (x + 0.133), 0.04, 0.75)
        scr(p, HM @ k, HR @ X * s, True)
        anchor(cheek[s], HM @ V(s * 0.703, 0.04, 0.75), HR @ X * s)
        return p
    p = ear(1, [(-0.2, 0.55), (-0.24, 0.8), (-0.2, 1.1), (-0.08, 1.45), (0.03, 1.66), (0.12, 1.45), (0.24, 1.1), (0.3, 0.8), (0.26, 0.55), (0.03, 0.47)], 'tin_b')
    q = Shape().tube([H(0.77, 0.03, 1.6), H(0.77, 0.05, 1.95)], [0.014, 0.008], seg=6)
    deco(p, 'steel', q)
    deco(p, 'alarm', Shape().blob(H(0.77, 0.05, 1.98), (0.05,) * 3, seg=10, rings=7))
    ear(-1, [(-0.14, 1.04), (-0.23, 0.9), (-0.27, 0.6), (-0.21, 0.28), (-0.06, 0.05), (0.08, 0.04), (0.23, 0.26), (0.31, 0.6), (0.3, 0.9), (0.2, 1.04)], 'tin_b')
    for s in (-1, 1):
        o, n = R(-32 if s > 0 else 212, 0.34)
        scr(cheek[s], o, n, min_cx=0.05)


# ===================================================================== on its back, and on its way up =====================================================================
def aloft(tops):
    aft, mid, fore = tops
    # the crow's nest
    z = F(-0.3, 0)[0].z + 0.007
    c = V(-0.3, CY, z)
    f = Fine()
    f.px.cyl(c + Z * 0.21, 0.27, 0.42, seg=14)
    f.look(lambda q: K.hoop(q, [(0.0101, 0.0), (0.25, 0.0), (0.29, 0.21), (0.27, 0.42), (0.24, 0.42), (0.25, 0.21), (0.22, 0.3), (0.0101, 0.3)], c, seg=26))
    p = part('crows_nest', 'oak', f)
    q = Shape()
    for zz, r in ((0.08, 0.276), (0.34, 0.288)):
        K.hoop(q, [(r - 0.02, zz - 0.02), (r + 0.004, zz - 0.02), (r + 0.004, zz + 0.02), (r - 0.02, zz + 0.02)], c, seg=26)
    deco(p, 'iron', q)
    anchor(mid, c - Z * 0.007)
    deco(p, 'iron', Shape().cyl(c + V(0.24, 0, 0.3), 0.14, 0.12, axis=X, seg=18, bev=0.012))
    scr(p, c + V(0.301, 0, 0.3), X, True)
    cc = c + Z * 0.427
    w = K.cat(B, 'lookout', cc, 28, 'cat_b', 'white', size=1.3)
    g = at_(cc, 28, 1.3)
    deco(w, 'brass', place(Shape().tube([V(-0.03, -0.1, 0.32), V(-0.035, -0.19, 0.325)], [0.022, 0.03], seg=9).tube([V(0.03, -0.1, 0.32), V(0.035, -0.19, 0.325)], [0.022, 0.03], seg=9), g))
    deco(w, 'cat_b', place(Shape().tube([V(-0.05, -0.05, 0.2), V(-0.085, -0.13, 0.24), V(-0.05, -0.16, 0.31)], [0.026, 0.022, 0.02], seg=7).tube([V(0.05, -0.05, 0.2), V(0.085, -0.13, 0.24), V(0.05, -0.16, 0.31)], [0.026, 0.022, 0.02], seg=7), g))
    # the funnel of the engine room
    z = F(-1.16, 0)[0].z + 0.007
    p, d = thing('funnel', 'brass', V(-1.16, CY, z), (0.17, 0.17), 0.62, lambda q: K.turned(q, [(0, 0), (0.22, 0), (0.22, 0.04), (0.13, 0.1), (0.12, 0.46), (0.18, 0.56), (0.18, 0.62), (0, 0.62)], seg=26), aft, mc=0.05)
    d('iron', lambda q: K.torus(q, V(0, 0, 0.42), 0.128, 0.014, seg=22, ring=5))
    # a rope ladder out of the window, and who's on it
    x, y = -0.1, CY - 1.27
    z0, z1 = 1.42, 3.95
    f = Fine()
    f.px.box(V(x - 0.17, y - 0.03, z0), V(x + 0.17, y + 0.03, z1), 0)

    def ropes(q):
        for s in (-1, 1):
            q.tube([V(x + s * 0.15, y, z0 - 0.08), V(x + s * 0.15, y, (z0 + z1) / 2), V(x + s * 0.15, y, z1 - 0.1), V(x + s * 0.15, y + 0.1, z1 + 0.05), V(x + s * 0.15, y + 0.2, z1 + 0.09)], [0.016] * 5, seg=6)
    f.look(ropes)
    p = part('rope_ladder', 'straw', f)
    q = Shape()
    n = 11
    for k in range(n):
        zz = z0 + 0.05 + (z1 - z0 - 0.2) * k / (n - 1)
        q.box(V(x - 0.19, y - 0.025, zz - 0.02), V(x + 0.19, y + 0.03, zz + 0.02), 0.008)
    deco(p, 'oak_b', q)
    zc = 2.35
    anchor(p, V(x, y - 0.03, zc), -Y)
    f = Fine()
    o = V(x, y - 0.037, zc)
    f.px.box(o + V(-0.17, -0.3, -0.2), o + V(0.17, 0, 0.25), 0)
    f.look(lambda q: K.blend(q, [(o + V(0, -0.13, -0.08), (0.12, 0.11, 0.14)), (o + V(0, -0.1, 0.08), (0.085, 0.085, 0.1)), (o + V(0, -0.11, 0.24), (0.088, 0.08, 0.075))], 0.04))
    f.look(lambda q: [q.tube([o + V(s * 0.06, -0.08, 0.1), o + V(s * 0.13, -0.03, 0.22), o + V(s * 0.12, 0.02, 0.33)], [0.034, 0.028, 0.026], seg=7).tube([o + V(s * 0.07, -0.1, -0.16), o + V(s * 0.12, -0.05, -0.24), o + V(s * 0.09, 0.0, -0.3)], [0.045, 0.034, 0.028], seg=7).cyl(o + V(s * 0.05, -0.11, 0.33), 0.033, 0.065, axis=V(s * 0.25, 0, 1), r2=0.004, seg=6) for s in (-1, 1)])
    f.look(lambda q: q.tube([o + V(0, -0.2, -0.18), o + V(0.05, -0.27, -0.36), o + V(0.0, -0.24, -0.5), o + V(-0.07, -0.26, -0.6)], [0.03, 0.03, 0.027, 0.012], seg=7))
    c = part('climber', 'cat_c', f)
    q = Shape()                                   # a fish on its back, for later
    q.blob(o + V(0, -0.255, 0.0), (0.05, 0.03, 0.16), seg=10, rings=8)
    q.prism([o + V(0, -0.262, -0.13), o + V(-0.07, -0.262, -0.25), o + V(0.07, -0.262, -0.25)], Y * 0.015)
    deco(c, 'fish', q)
    scr(c, o + V(0, -0.3, 0.0), -Y, True)


# ===================================================================== in the garden =====================================================================
def pup(q, c=None):
    """A real dog, sitting."""
    K.blend(q, [(V(0, 0.09, 0.16), (0.14, 0.17, 0.15)), (V(0, 0.0, 0.29), (0.11, 0.11, 0.15)), (V(0, -0.05, 0.5), (0.115, 0.11, 0.105)), (V(0, -0.16, 0.47), (0.06, 0.09, 0.055))], 0.04)
    for s in (-1, 1):
        q.tube([V(s * 0.07, -0.05, 0.28), V(s * 0.075, -0.1, 0.03)], [0.045, 0.034], seg=8)
        q.blob(V(s * 0.12, 0.08, 0.08), (0.06, 0.13, 0.075), seg=9, rings=6)
        q.blob(V(s * 0.075, -0.13, 0.025), (0.04, 0.055, 0.028), seg=8, rings=5)
    q.tube([V(0, 0.24, 0.06), V(0.07, 0.34, 0.1), V(0.06, 0.38, 0.22), V(0.0, 0.37, 0.3)], [0.035, 0.036, 0.03, 0.012], seg=8)


def bone(q, a, b, r=0.035):
    d = (b - a).normalized()
    e = d.cross(Z).normalized()
    q.tube([a, (a + b) / 2, b], [r, r * 0.8, r], seg=8)
    for o, s in ((a, -1), (b, 1)):
        for k in (-1, 1):
            q.blob(o + d * s * r * 0.5 + e * k * r * 1.05, (r * 1.25,) * 3, seg=8, rings=6)


def garden():
    # ----- the kennel of the real dog
    g = at_(V(-2.78, -1.95, TZ), 68)
    r = g.to_3x3()
    hw, hd, h, hr = 0.5, 0.5, 0.72, 0.42
    G = lambda x, y, z: g @ V(x, y, z)  # noqa: E731
    f = Fine()
    f.prism([G(-hw, -hd, 0), G(hw, -hd, 0), G(hw, -hd, h), G(0, -hd, h + hr), G(-hw, -hd, h)], r @ Y * 2 * hd, 0)
    k = part('kennel', 'kennel', f)
    q = Shape()
    for j in range(1, 7):
        z = j * 0.15
        w = hw if z < h else hw * (1 - (z - h) / hr)
        for y, n in ((-hd - 0.003, -1), (hd + 0.003, 1)):
            q.box(V(-w, y - 0.002, z - 0.007), V(w, y + 0.002, z + 0.007), 0)
        if z < h:
            for x in (-hw, hw):
                q.box(V(x - 0.005, -hd, z - 0.007), V(x + 0.005, hd, z + 0.007), 0)
    decal(deco(k, 'kennel_b', place(q, g)))
    arch = [V(-0.24, 0, 0.05), V(0.24, 0, 0.05), V(0.24, 0, 0.36)] + [V(0.24 * math.cos(t * D2R), 0, 0.36 + 0.24 * math.sin(t * D2R)) for t in range(20, 161, 20)] + [V(-0.24, 0, 0.36)]
    deco(k, 'white', place(Shape().prism([V(p.x * 1.16, -hd - 0.02, 0.05 + (p.z - 0.05) * 1.09) for p in arch], Y * 0.03), g))
    deco(k, 'dark', place(Shape().prism([p + V(0, -hd - 0.026, 0) for p in arch], Y * 0.03), g))
    fr = facing(G(0, -hd - 0.03, 0.8), r @ -Y)
    deco(k, 'oak', Shape().box(V(-0.24, -0.085, 0), V(0.24, 0.085, 0.03), 0.01, fr))
    K.text(B, k, 'dark', 'FIKKIE', facing(G(0, -hd - 0.061, 0.8), r @ -Y), 0.11)
    anchor(turf_at(-2.78, -1.95), V(-2.78, -1.95, U1))
    sl = math.atan2(hr, hw)
    for s in (-1, 1):
        n = V(s * math.sin(sl), 0, math.cos(sl))
        t = V(s * math.cos(sl), 0, -math.sin(sl))
        o = V(0, 0, h + hr) + n * 0.007
        L = math.hypot(hw, hr) + 0.16
        fr = g @ frame(o, t, n.cross(t), n)
        f = Fine().box(V(0.004, -hd - 0.1, 0), V(L, hd + 0.1, 0.14 if s > 0 else 0.139), 0, fr)
        p = part('kennel_roof', 'slate', f, bev=0.012)
        a, b = Shape(), Shape()
        for i in range(5):
            for j in range(8):
                x, y = 0.04 + i * (L - 0.04) / 5, -hd - 0.1 + (j + 0.5 * (i % 2)) * 0.15
                (a, b)[(i * 3 + j * 5) % 4 == 0].box(V(x, max(-hd - 0.1, y + 0.005), 0.139), V(x + L / 5 + 0.02, min(hd + 0.1, y + 0.145), 0.152 + 0.008 * (i % 2)), 0, fr)
        deco(p, 'slate', a)
        deco(p, 'slate_b', b)
        for y, mc in ((-0.3, 0), (0.3, 0.2)):
            scr(p, fr @ V(L * 0.52, y, 0.162), (g.to_3x3() @ n), not mc, mc)
        anchor(k, fr @ V(0.34, 0, -0.007), g.to_3x3() @ n)
    # ----- its dog, in love
    p, d = pitch('fikkie', 'pup', -1.62, -2.3, (0.17, 0.2), 0.6, pup, turn=118, at=(0, 0.0, 0.62))
    d('pup_b', lambda q: q.blob(V(0, -0.07, 0.27), (0.075, 0.06, 0.1), seg=9, rings=7).blob(V(0, -0.2, 0.455), (0.042, 0.055, 0.035), seg=8, rings=6))
    d('tin_b', lambda q: [q.blob(V(s * 0.12, -0.03, 0.47), (0.03, 0.055, 0.1), seg=8, rings=6) for s in (-1, 1)])
    d('black', lambda q: [q.blob(V(s * 0.045, -0.145, 0.54), (0.014, 0.01, 0.018), seg=7, rings=5) for s in (-1, 1)] + [q.blob(V(0, -0.25, 0.475), (0.024, 0.018, 0.018), seg=8, rings=5)])
    d('collar', lambda q: K.torus(q, V(0, -0.02, 0.395), 0.105, 0.022, axis=V(0, -0.25, 1), seg=18, ring=6))
    d('red', lambda q: q.tube([V(-0.02, -0.21, 0.435), V(-0.025, -0.23, 0.39)], [0.018, 0.02], seg=6))

    def heart(q, o, s, n):
        fr = facing(o, n)
        pts = [(16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in (2 * PI * i / 22 for i in range(22))]
        q.prism([fr @ V(a * s, b * s, 0) for a, b in pts], Vector(n).normalized() * 0.03)
    d('rose', lambda q: [heart(q, V(*o), s, V(-0.6, -0.8, 0)) for o, s in (((0.2, 0.1, 0.72), 0.0045), ((0.3, 0.16, 0.9), 0.0065), ((0.22, 0.2, 1.12), 0.0085))])
    # ----- the postman has seen enough dogs in his life
    def bag(p, k):
        deco(p, 'post', Shape().box(V(0.11, -0.05, 0.3) * k, V(0.23, 0.15, 0.5) * k, 0.02).tube([V(0.17, 0.05, 0.5) * k, V(0.02, 0.0, 0.62) * k, V(-0.12, -0.02, 0.45) * k], [0.012 * k] * 3, seg=6))
        deco(p, 'navy', Shape().cyl(V(0, 0.0, 0.725) * k, 0.09 * k, 0.05 * k, seg=16, bev=0.008).cyl(V(0, -0.075, 0.705) * k, 0.06 * k, 0.012 * k, seg=12))
        q = Shape()
        for i in range(7):
            o = V(0.32 + 0.07 * math.sin(i * 2.4), -0.1 + 0.09 * i - 0.2, 0.03 + 0.16 * (i % 4)) * k
            q.box(V(-0.06, -0.04, -0.003), V(0.06, 0.04, 0.003), 0, Matrix.Translation(o) @ Matrix.Rotation(i * 1.1, 4, 'Z') @ Matrix.Rotation(0.5 * math.sin(i * 3), 4, 'X'))
        deco(p, 'paper', q)
    K.folk(B, 'postman', 'coat_a', 'navy', V(1.95, -2.05, TZ), 200, 0.98, 'hair', 'short', ((-0.2, -0.12, 0.74), (0.2, -0.12, 0.74)), bag)
    anchor(turf_at(1.95, -2.05), V(1.95, -2.05, U1))
    # ----- a letterbox, a hydrant, a bowl
    p, d = pitch('letterbox', 'post', 3.2, -2.4, (0.2, 0.17), 0.92, lambda q: (q.box(V(-0.21, -0.15, 0.58), V(0.21, 0.15, 0.8), 0.02), q.cyl(V(0, 0, 0.8), 0.15, 0.42, axis=X, seg=20)), turn=12, at=(0, 0, 0.95))
    d('oak_b', lambda q: q.box(V(-0.05, -0.05, 0), V(0.05, 0.05, 0.6), 0.01))
    d('dark', lambda q: q.box(V(-0.14, -0.156, 0.73), V(0.14, -0.14, 0.76), 0))
    d('white', lambda q: q.box(V(-0.12, -0.2, 0.74), V(0.1, -0.13, 0.752), 0))
    d('red', lambda q: q.box(V(0.205, -0.02, 0.7), V(0.225, 0.02, 1.0), 0.004).box(V(0.205, -0.02, 0.92), V(0.225, 0.13, 1.02), 0.004))
    p, d = pitch('hydrant', 'hydrant', 0.62, -2.35, (0.17, 0.17), 0.68, lambda q: q.lathe([(0.17, 0), (0.17, 0.05), (0.12, 0.07), (0.115, 0.42), (0.15, 0.44), (0.15, 0.48), (0.12, 0.56), (0.05, 0.62), (0.05, 0.66)], seg=22).cyl(V(0, 0, 0.32), 0.06, 0.4, axis=X, seg=14).cyl(V(0, -0.1, 0.3), 0.08, 0.12, axis=Y, seg=16), turn=-15, at=(0, 0, 0.665))
    d('steel', lambda q: [q.cyl(V(s * 0.21, 0, 0.32), 0.07, 0.03, axis=X, seg=8) for s in (-1, 1)] + [q.cyl(V(0, -0.165, 0.3), 0.09, 0.03, axis=Y, seg=8)])
    p, d = pitch('bowl', 'collar', 3.15, -0.95, (0.3, 0.3), 0.26, lambda q: K.hoop(q, [(0.02, 0), (0.37, 0), (0.32, 0.22), (0.27, 0.22), (0.29, 0.1), (0.02, 0.09)], seg=30), at=(0, 0, 0.31))
    d('steel', lambda q: [bone(q, V(-0.14, 0, 0.2), V(0.14, 0, 0.25), 0.05)] + [q.cyl(V(0, 0, 0.285), 0.17, 0.05, seg=18, bev=0.01)])
    d('oak_b', lambda q: [q.blob(V(0.2 * math.sin(k * 2.4) * (k / 12) ** 0.5, 0.2 * math.cos(k * 2.4) * (k / 12) ** 0.5, 0.17), (0.06, 0.05, 0.04), seg=7, rings=5) for k in range(13)])
    K.text(B, p, 'white', 'WOEF', facing(V(3.15, -0.95 - 0.36, TZ + 0.1) + V(0, 0, 0), -Y), 0.1)
    p, d = pitch('big_bone', 'bone', 2.75, 0.3, (0.4, 0.17), 0.2, lambda q: bone(q, V(-0.32, 0, 0.1), V(0.32, 0, 0.1), 0.085), turn=35, at=(0, 0, 0.2))
    d('steel', lambda q: q.cyl(V(0, 0, 0.16), 0.17, 0.07, seg=20, bev=0.01))
    p, d = pitch('ball', 'red', 2.72, 1.55, (0.2, 0.2), 0.42, lambda q: q.blob(V(0, 0, 0.21), (0.21,) * 3, seg=22, rings=14), at=(0, 0, 0.42))
    d('white', lambda q: K.torus(q, V(0, 0, 0.21), 0.197, 0.022, axis=V(0.5, 0.2, 1), seg=30, ring=6))
    # ----- a cat on a stepladder is still painting it
    x, y = -2.55, -0.72

    def steps(q):
        for s in (-1, 1):
            bar(q, V(s * 0.2, -0.22, 0), V(s * 0.16, -0.03, 0.96), 0.035)
            bar(q, V(s * 0.2, 0.28, 0), V(s * 0.16, 0.06, 0.96), 0.03)
        for z in (0.2, 0.4, 0.6, 0.8):
            q.box(V(-0.19, -0.23 + 0.2 * z - 0.05, z - 0.015), V(0.19, -0.23 + 0.2 * z + 0.06, z + 0.015), 0.006)
        q.box(V(-0.21, -0.17, 0.95), V(0.21, 0.17, 1.0), 0.012)
    p, d = pitch('stepladder', 'oak', x, y, (0.2, 0.2), 1.0, steps, turn=80, at=(0, -0.2, 0.62), n=-Y)
    d('steel', lambda q: q.cyl(V(0, -0.155, 0.62), 0.17, 0.08, axis=Y, seg=18, bev=0.012))
    c = V(x, y, TZ + 1.007)
    w = K.cat(B, 'painter', c, 80, 'cat', 'white', size=1.3)
    g = at_(c, 80, 1.3)
    deco(w, 'cat', place(Shape().tube([V(0.05, -0.03, 0.2), V(0.12, -0.12, 0.24), V(0.13, -0.2, 0.3)], [0.026, 0.022, 0.02], seg=7), g))
    deco(w, 'oak_b', place(Shape().tube([V(0.13, -0.17, 0.26), V(0.13, -0.27, 0.36)], [0.01, 0.01], seg=5), g))
    deco(w, 'tin', place(Shape().box(V(0.09, -0.36, 0.35), V(0.17, -0.27, 0.4), 0.01), g))
    deco(w, 'paper', place(Shape().cyl(V(0, -0.045, 0.37), 0.07, 0.03, r2=0.02, seg=4), g))
    p, d = pitch('paint_tins', 'steel', -2.95, -0.25 + 0.35, (0.3, 0.17), 0.26, lambda q: [q.cyl(V(-0.16, 0, 0.13), 0.13, 0.26, seg=18, bev=0.008), q.cyl(V(0.17, -0.04, 0.1), 0.12, 0.2, seg=18, bev=0.008)], turn=20, at=(-0.16, 0, 0.27))
    d('tin', lambda q: [q.cyl(V(-0.16, 0, 0.262), 0.12, 0.006, seg=18), q.cyl(V(0.17, -0.04, 0.13), 0.122, 0.05, seg=18), q.blob(V(0.3, -0.2, 0.0), (0.13, 0.09, 0.008), seg=12, rings=4)])
    d('belly', lambda q: q.cyl(V(0.17, -0.04, 0.202), 0.11, 0.006, seg=18))
    # ----- the toolbox, with who hands on the spanners
    p, d = pitch('toolbox', 'red', -0.55, -2.35, (0.32, 0.17), 0.3, lambda q: q.box(V(-0.33, -0.16, 0), V(0.33, 0.16, 0.22), 0.02), turn=-14, at=(0.1, 0, 0.3))
    d('brass', lambda q: q.cyl(V(0.1, 0, 0.25), 0.16, 0.09, seg=18, bev=0.012))
    d('iron', lambda q: q.box(V(-0.3, -0.13, 0.2), V(0.3, 0.13, 0.225), 0).tube([V(-0.3, 0, 0.2), V(-0.34, 0, 0.3), V(-0.34, 0, 0.05), V(-0.3, 0, 0.02)], [0.014] * 4, seg=6))
    d('steel', lambda q: [bar(q, V(-0.24 + 0.05 * k, -0.08 + 0.07 * (k % 3), 0.2), V(-0.34 + 0.07 * k, -0.06 + 0.04 * k, 0.44), 0.03, 0.02) for k in range(4)])
    m = K.cat(B, 'mechanic', V(-0.35, -1.78, TZ), 150, 'cat_c', 'white', size=1.35)
    g = at_(V(-0.35, -1.78, TZ), 150, 1.35)
    deco(m, 'coat_b', place(Shape().cyl(V(0, -0.05, 0.36), 0.066, 0.035, seg=14, r2=0.05).box(V(-0.045, -0.15, 0.345), V(0.045, -0.08, 0.355), 0.003), g))
    # ----- behind the dog, where nobody has noticed anything yet
    q = V(-0.22, 1.8, TZ)
    ch, d = thing('deckchair', 'cloth', q, (0.3, 0.45), 0.5, lambda q: K.sheet(q, [[V(-0.22 + 0.44 * i / 6, yy, z - 0.03 * (1 - (i / 3 - 1) ** 2)) for yy, z in ((-0.5, 0.32), (-0.25, 0.24), (0.0, 0.2), (0.15, 0.3), (0.32, 0.62), (0.45, 0.88))] for i in range(7)], 0.02), turf_at(q.x, q.y), turn=172, at=(0, -0.42, 0.51))
    d('cloth_b', lambda q: [K.skin(q, lambda a, b: (V(a, (-0.5, -0.25, 0.0, 0.15, 0.32, 0.45)[round(b)], (0.32, 0.24, 0.2, 0.3, 0.62, 0.88)[round(b)] - 0.03 * (1 - (a / 0.22) ** 2)), V(0, -0.5, 0.86)), (x - 0.025, x + 0.025), (0, 5), (1, 5), 0.006) for x in (-0.15, 0, 0.15)], True)
    d('oak', lambda q: [bar(q, V(s * 0.25, -0.52, 0.32), V(s * 0.25, 0.4, 0.0), 0.035) for s in (-1, 1)] + [bar(q, V(s * 0.27, 0.47, 0.9), V(s * 0.27, -0.3, 0.0), 0.035) for s in (-1, 1)] + [bar(q, V(-0.27, y, z), V(0.27, y, z), 0.03, side=Z) for y, z in ((0.47, 0.9), (-0.52, 0.32))])
    K.human(B, ch, at_(q, 172, 1.35) @ Matrix.Translation(V(0, 0.04, 0.19)), 'coat_c', 'out', 38, 'denim', 'grey', arms=((-0.1, -0.13, 0.12), (0.1, -0.13, 0.12)))
    d('paper', lambda q: q.box(V(-0.2, -0.26, 0.42), V(0.2, -0.24, 0.7), 0, Matrix.Translation(V(0, 0.33, 0.12)) @ Matrix.Rotation(-0.8, 4, 'X')))
    q = V(1.55, 1.95, TZ)
    p, d = pitch('lawnmower', 'coat_c', q.x, q.y, (0.27, 0.33), 0.42, lambda q: (q.box(V(-0.25, -0.33, 0.1), V(0.25, 0.3, 0.24), 0.04), q.cyl(V(0, -0.02, 0.32), 0.17, 0.18, seg=20, bev=0.03)), turn=-120, at=(0, -0.02, 0.42))
    d('black', lambda q: [K.torus(q, V(s * 0.28, yy, 0.09), 0.065, 0.028, axis=X, seg=16, ring=6) for s in (-1, 1) for yy in (-0.24, 0.22)])
    d('steel', lambda q: [q.tube([V(s * 0.2, 0.28, 0.2), V(s * 0.2, 0.75, 0.75), V(s * 0.2, 0.85, 0.78)], [0.014] * 3, seg=6) for s in (-1, 1)] + [q.tube([V(-0.2, 0.85, 0.78), V(0.2, 0.85, 0.78)], [0.016] * 2, seg=6)])
    p, d = pitch('watering_can', 'copper', -2.0, 1.7, (0.18, 0.18), 0.36, lambda q: q.cyl(V(0, 0, 0.17), 0.17, 0.34, seg=20, bev=0.012).tube([V(0, -0.15, 0.1), V(0, -0.3, 0.26), V(0, -0.38, 0.38)], [0.045, 0.03, 0.026], seg=8).cyl(V(0, -0.4, 0.405), 0.06, 0.035, axis=V(0, -0.6, 0.8), r2=0.07, seg=14).tube([V(0, 0.15, 0.3), V(0, 0.3, 0.32), V(0, 0.27, 0.15), V(0, 0.17, 0.08)], [0.016] * 4, seg=6), turn=-50, at=(0, 0, 0.345))
    # a gnome who knows more
    p, d = thing('gnome', 'coat_b', V(-2.95, 1.2, TZ), (0.165, 0.165), 0.62, lambda q: q.lathe([(0.12, 0.02), (0.14, 0.08), (0.1, 0.24), (0.06, 0.3)], seg=16), turn=60, at=False)
    d('skin', lambda q: q.blob(V(0, -0.02, 0.35), (0.075, 0.075, 0.075), seg=12, rings=8).blob(V(0, -0.1, 0.345), (0.025,) * 3, seg=7, rings=5))
    d('white', lambda q: q.blob(V(0, -0.055, 0.27), (0.075, 0.055, 0.1), seg=11, rings=7))
    d('red', lambda q: q.lathe([(0.095, 0.38), (0.085, 0.42), (0.045, 0.56), (0.006, 0.68)], seg=16))
    d('black', lambda q: [q.blob(V(s * 0.03, -0.088, 0.375), (0.01, 0.007, 0.012), seg=6, rings=4) for s in (-1, 1)] + [q.blob(V(s * 0.06, -0.06, 0.02), (0.05, 0.08, 0.03), seg=8, rings=5) for s in (-1, 1)])
    gp = at_(V(-2.95, 1.2, TZ), 60)
    scr(p, gp @ V(0, 0.165, 0.16), gp.to_3x3() @ Y, True)
    # ----- the fence, with roses
    for i, (x0, x1) in enumerate(((GX0 + 0.08, -0.02), (0.02, GX1 - 0.08))):
        y = GY1 - 0.16
        f = Fine()
        f.px.box(V(x0, y - 0.03, TZ + 0.02), V(x1, y + 0.05, TZ + 0.66), 0)

        def pickets(q):
            n = round((x1 - x0) / 0.2)  # noqa: B023
            for k in range(n):
                x = x0 + (x1 - x0) * (k + 0.5) / n  # noqa: B023
                q.prism([V(x - 0.06, y - 0.03, TZ), V(x + 0.06, y - 0.03, TZ), V(x + 0.06, y - 0.03, TZ + 0.58), V(x, y - 0.03, TZ + 0.67), V(x - 0.06, y - 0.03, TZ + 0.58)], Y * 0.03, 0.006)  # noqa: B023
            for z in (0.16, 0.44):
                q.box(V(x0, y, TZ + z - 0.035), V(x1, y + 0.03, TZ + z + 0.035), 0.006)  # noqa: B023
        f.look(pickets)
        p = part('fence', 'white', f)
        q = Shape()
        for k, x in enumerate((x0 + 0.55, x1 - 0.55)):
            q.cyl(V(x, y + 0.035, TZ + 0.3), 0.19, 0.03, axis=Y, seg=20)
            scr(p, V(x, y + 0.051, TZ + 0.3), Y, not k, 0.2 * k)
        deco(p, 'white', q)
        for k in range(2 if i else 1):
            x = (x0 + 0.62, x1 - 0.6)[k] if i else x0 + 0.7
            lv, l2, rs = Shape(), Shape(), Shape()
            balls = [(V(x + a, y - 0.12, TZ + z), (rr, rr * 0.8, rr)) for a, z, rr in ((-0.25, 0.2, 0.17), (0.0, 0.34, 0.2), (0.24, 0.22, 0.18), (0.08, 0.6, 0.15), (-0.18, 0.5, 0.14))]
            K.foliage((lv, l2), balls, 34, 0.075, RND)
            for _ in range(11):
                b, rr = RND.choice(balls)
                v = V(RND.uniform(-1, 1), RND.uniform(-1, 0.1), RND.uniform(-0.2, 1)).normalized()
                rs.blob(b + V(v.x * rr[0], v.y * rr[1], v.z * rr[2]), (0.045, 0.045, 0.04), seg=7, rings=5)
            for m_, s_ in (('leaf', lv), ('leaf_b', l2)):
                decal(deco(p, m_, s_)) if s_.bm.faces else s_.bm.free()
            deco(p, 'rose', rs)


# ===================================================================== under the lawn =====================================================================
def below():
    # ----- headquarters: where they thought of it
    s, bw = SOIL[0, 0]
    x0, x1, z0 = GX0 + HQ[0], GX0 + HQ[1], HQ[2]
    zf = z0 + 0.007
    q = Shape()
    for x in (x0 + 0.1, x1 - 0.1):
        q.box(V(x - 0.04, GY0 + 0.06, z0), V(x + 0.04, GY0 + 0.14, HQ[3] - 0.03), 0.008)
    q.box(V(x0 + 0.03, GY0 + 0.05, HQ[3] - 0.09), V(x1 - 0.03, GY0 + 0.15, HQ[3] - 0.01), 0.008)
    deco(s, 'oak_b', q)
    fr = bw @ Matrix.Translation(V(0.12, 0.03, 0.0))
    deco(s, 'plan', Shape().box(V(-0.62, -0.23, -0.01), V(0.62, 0.23, 0.02), 0.004, fr))
    ln = Shape()

    def draw(pts, w=0.009):
        for a, b in zip(pts, pts[1:]):
            bar(ln, fr @ V(*a, 0.022), fr @ V(*b, 0.022), w, 0.004, side=fr.to_3x3() @ Z)
    draw([(-0.3, -0.18), (-0.3, 0.02), (-0.38, 0.13), (-0.3, 0.05), (0.12, 0.05), (0.18, 0.12), (0.22, 0.19), (0.3, 0.19), (0.32, 0.13), (0.42, 0.1), (0.42, 0.05), (0.28, 0.03), (0.22, -0.05), (0.22, -0.18), (0.16, -0.18), (0.14, -0.06), (-0.2, -0.06), (-0.22, -0.18), (-0.3, -0.18)])
    draw([(-0.5, -0.2), (0.5, -0.2)], 0.006)
    draw([(0.24, 0.13), (0.26, 0.13)], 0.012)
    decal(deco(s, 'white', ln))
    K.text(B, s, 'white', 'PLAN B', Matrix.Translation((fr.to_3x3() @ Z) * 0.022) @ fr @ Matrix.Translation(V(-0.44, 0.14, 0)), 0.075, 0.004)
    deco(s, 'lamp', Shape().blob(V(x1 - 0.5, GY0 + 0.25, HQ[3] - 0.13), (0.06, 0.06, 0.07), seg=12, rings=8))
    deco(s, 'iron', Shape().tube([V(x1 - 0.5, GY0 + 0.25, HQ[3] + 0.03), V(x1 - 0.5, GY0 + 0.25, HQ[3] - 0.07)], [0.007] * 2, seg=5))
    for x, m, t in ((x0 + 0.45, 'cat_b', 188), (x0 + 1.02, 'cat', 172)):
        c = K.cat(B, 'plotter', V(x, GY0 + 0.25, zf), t, m, 'white', size=1.02)
    p, d = thing('model_dog', 'oak', V(x0 + 1.75, GY0 + 0.32, zf), (0.24, 0.18), 0.4, lambda q: q.box(V(-0.26, -0.18, 0.14), V(0.26, 0.18, 0.18), 0.008), turn=0, at=(0, -0.18, 0.2), n=-Y)
    d('oak_b', lambda q: [q.box(V(a - 0.02, b - 0.02, 0), V(a + 0.02, b + 0.02, 0.145), 0) for a in (-0.22, 0.22) for b in (-0.14, 0.14)])
    d('oak_b', lambda q: q.box(V(-0.17, -0.19, 0.03), V(0.17, -0.17, 0.36), 0.01))
    d('tin', lambda q: q.box(V(-0.12, -0.05, 0.24), V(0.1, 0.05, 0.33), 0.015).box(V(0.06, -0.05, 0.32), V(0.17, 0.05, 0.42), 0.015).tube([V(-0.12, 0, 0.32), V(-0.18, 0, 0.4)], [0.01] * 2, seg=5))
    d('iron', lambda q: [q.box(V(a - 0.015, b - 0.015, 0.18), V(a + 0.015, b + 0.015, 0.25), 0) for a in (-0.09, 0.07) for b in (-0.035, 0.035)])
    # ----- what the real dog buried
    s, bw = SOIL[1, 0]
    x0, x1 = SX + e_ + HOARD[0], SX + e_ + HOARD[1]
    zf = HOARD[2] + 0.007
    p, d = thing('bones', 'bone', V(x0 + 0.62, GY0 + 0.33, zf), (0.42, 0.2), 0.42, lambda q: [bone(q, V(*a), V(*b), 0.042) for a, b in (((-0.38, -0.05, 0.05), (0.02, 0.1, 0.06)), ((0.05, -0.08, 0.05), (0.42, 0.06, 0.05)), ((-0.2, 0.1, 0.16), (0.2, -0.03, 0.15)), ((-0.32, 0.12, 0.13), (-0.05, 0.05, 0.27)), ((0.0, 0.02, 0.24), (0.33, 0.1, 0.16)), ((-0.1, 0.12, 0.3), (0.22, 0.08, 0.32)))], at=(0.02, -0.2, 0.2), n=-Y)
    d('steel', lambda q: q.cyl(V(0.02, -0.14, 0.2), 0.17, 0.11, axis=Y, seg=18, bev=0.01))
    p, d = thing('lost_boot', 'oak_b', V(x1 - 0.55, GY0 + 0.32, zf), (0.25, 0.18), 0.42, lambda q: K.blend(q, [(V(0.1, 0, 0.09), (0.18, 0.11, 0.1)), (V(-0.08, 0, 0.16), (0.12, 0.11, 0.17))], 0.035).cyl(V(-0.08, 0, 0.3), 0.115, 0.22, r2=0.125, seg=16), turn=14, at=(-0.02, -0.18, 0.19), n=-Y)
    d('dark', lambda q: q.box(V(-0.2, -0.1, 0), V(0.27, 0.1, 0.03), 0.01).cyl(V(-0.08, 0, 0.408), 0.1, 0.01, seg=14))
    d('brass', lambda q: q.cyl(V(-0.02, -0.13, 0.19), 0.17, 0.09, axis=Y, seg=18, bev=0.01))
    # ----- and the mole, who was there first
    s, bw = SOIL[1, 1]
    ym = SY + e_ + (MOLE[0] + MOLE[1]) / 2
    zf = MOLE[2] + 0.007
    p, d = thing('mole', 'mole', V(GX1 - 0.3, ym - 0.25, zf), (0.17, 0.19), 0.42, lambda q: K.blend(q, [(V(0, 0.04, 0.17), (0.13, 0.13, 0.18)), (V(0, -0.02, 0.33), (0.095, 0.1, 0.085)), (V(0, -0.12, 0.31), (0.045, 0.07, 0.04))], 0.035), turn=90, at=(0, -0.19, 0.17), n=-Y)
    d('pink', lambda q: q.blob(V(0, -0.195, 0.315), (0.03, 0.024, 0.024), seg=8, rings=6))
    d('white', lambda q: [K.torus(q, V(s_ * 0.042, -0.105, 0.36), 0.032, 0.007, axis=Y, seg=14, ring=4) for s_ in (-1, 1)])
    d('red', lambda q: q.cyl(V(0, -0.1, 0.16), 0.165, 0.16, axis=Y, seg=18, bev=0.02))
    p, d = thing('worm_jars', 'pane', V(GX1 - 0.3, ym + 0.32, zf), (0.17, 0.17), 0.36, lambda q: q.cyl(V(0, 0, 0.15), 0.13, 0.3, seg=18, bev=0.02), turn=90, at=(0, -0.17, 0.16), n=-Y)
    d('pink', lambda q: [q.tube([V(0.07 * math.cos(k * 2 + t), 0.07 * math.sin(k * 2 + t), 0.04 + 0.05 * k + 0.02 * t) for t in range(5)], [0.014] * 5, seg=5) for k in range(4)])
    d('oak', lambda q: q.cyl(V(0, 0, 0.32), 0.12, 0.06, seg=16, bev=0.01))
    d('paper', lambda q: q.cyl(V(0, -0.07, 0.16), 0.165, 0.18, axis=Y, seg=20, bev=0.01))


ground()
for s_ in (-1, 1):
    leg(s_, (-1.3, 3.55), (-0.98, 2.6), (-1.38, 1.777), 0, False, s_ > 0)
leg(1, (0.98, 3.55), (0.86, 2.6), (1.0, 1.777), 0, True, True)
leg(-1, (0.98, 3.55), (1.42, 2.72), (1.95, 2.25), 28, True, False)      # give me a paw
TOPS = body()
neck()
head()
aloft(TOPS)
garden()
below()
B.join()
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.3, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20)
B.save(ROOT, 'robotdog')
