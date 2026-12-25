"""The robot for Unscrew's realism mode. It takes the place of the 3D view's robot (genRobot): a tin giant in its inventor's workshop, switched
on this morning and in love by noon. It has butterflies in its belly, hearts in its eyes and flowers for the little samovar on one wheel.

Nothing is static: the boards and the cellar under them come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/robot.blend and exports games/unscrew/real/robot.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/robot.py   (docs/UNSCREW-BLENDER.md)

Behind the round-cornered door: a bell jar of butterflies, a stove and the works, and over them the heart, a gramophone for its voice and the
bellows. In the head a typewriter, on which it has been busy with a letter. In the cellar the earlier models, one of them retired.

No deadlocks, because every screw points up, outwards, or down where what is below doesn't wait for it:
  * the walls of the body and the head point outwards, what's inside points up, and floors wait for what stands on them;
  * the arms hang on the shoulders, the shoulders on the side walls; sleeves point away from the body;
  * nothing on the workshop floor has a screw that points at the robot, and the door only has screws on the side you see.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, frame, sb, bx, decal, place, at_, facing, span, loft, looped, gear  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1927)
PI = math.pi
D2R = PI / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'shell': ('#3f97a3', 0.36, 0.2), 'shell_b': ('#2c7681', 0.4, 0.2), 'cream': ('#f6ead2', 0.4, 0.12), 'cream_b': ('#dfcca6', 0.45, 0.12), 'rivet': ('#e9d6ae', 0.3, 0.6),
    'iron': ('#4a505c', 0.45, 0.5), 'iron_b': ('#6c7583', 0.4, 0.5), 'steel': ('#cdd4da', 0.25, 0.7), 'brass': ('#dfae4c', 0.28, 0.75), 'copper': ('#c9774a', 0.3, 0.7), 'rubber': ('#34373e', 0.8), 'screen': ('#22303c', 0.18, 0.1), 'glass': ('#d4f0f2', 0.05, 0.1, 0, 0.24),
    'love': ('#ff5f86', 0.4, 0, 1.0), 'blush': ('#f29aa6', 0.6), 'lamp': ('#ffe09a', 0.4, 0, 1.0), 'lamp_b': ('#7fe0b0', 0.4, 0, 0.8), 'fire': ('#ff9a3c', 0.5, 0, 1.0), 'gauge': ('#f7f4ea', 0.4), 'tie': ('#d9473f', 0.7), 'tie_b': ('#f6d9c2', 0.7),
    'wing': ('#f08a2c', 0.6), 'wing_b': ('#5a86d8', 0.6), 'wing_c': ('#f2cf4a', 0.6), 'petal': ('#fbf6ee', 0.7), 'petal_b': ('#e8658a', 0.7), 'pollen': ('#f3c23a', 0.7), 'leaf': ('#5d9148', 0.9),
    'oak': ('#c69560', 0.75), 'oak_b': ('#97693f', 0.8), 'floor': ('#b98a5a', 0.75), 'floor_b': ('#8a6038', 0.8), 'brick': ('#b3604a', 0.9), 'brick_b': ('#9a4d3a', 0.9), 'brick_c': ('#c67a5e', 0.9), 'mortar': ('#b9a996', 0.95), 'stone': ('#cfc6b6', 0.85), 'hazard': ('#f0bd3a', 0.5),
    'white': ('#fbf7ee', 0.6), 'dark': ('#2b2622', 0.9), 'black': ('#25262b', 0.5), 'plan': ('#3f73b5', 0.8), 'paper': ('#fbf6e9', 0.85), 'board': ('#3d5a4c', 0.85), 'bench': ('#4f86a8', 0.5, 0.2), 'red': ('#d94a38', 0.45), 'yellow': ('#ecb93c', 0.5),
    'samovar': ('#e6b04e', 0.24, 0.75), 'china': ('#f7f3ea', 0.25), 'china_b': ('#d2566a', 0.4), 'cloth': ('#8a5fa8', 0.9), 'cloth_b': ('#6f4a8c', 0.9),
    'skin': ('#eab891', 0.7), 'skin_b': ('#a8704a', 0.7), 'hair': ('#6a4329', 0.9), 'grey': ('#e4e1da', 0.95), 'coat': ('#f4f1e8', 0.85), 'coat_b': ('#5a8f6a', 0.85), 'coat_c': ('#c9764a', 0.85), 'denim': ('#4c6289', 0.9), 'navy': ('#2f3f63', 0.8), 'mouse': ('#b3a99f', 0.9), 'pink': ('#f4a9b8', 0.7), 'cheese': ('#f2c64a', 0.7), 'parrot': ('#d8412f', 0.8), 'parrot_b': ('#3f86c4', 0.8),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    k.setdefault('gap', 0.007)
    return K.thing(B, *a, **k)


# ===================================================================== the plan =====================================================================
# -y is the front. The robot stands on a turntable in the middle, its head turned to the hand with the butterfly.
FX0, FX1, FY0, FY1 = -3.5, 3.5, -2.85, 2.75
G0, G1, U0, U1 = 0.25, 1.12, 1.127, 1.27         # the cellar, the boards
TZ = U1 + 0.007                                  # what stands on the boards
e_ = 0.004
CY = 0.25                                        # the middle of the robot
DT = 1.43                                        # the turntable
DZ = DT + 0.007
TH = 0.165                                       # thickness of a panel, to the screws
HX, HY = 1.12, 0.82                              # half the width and the depth of the body
_body = K.Curve([(4.0, 0.92), (4.4, 0.975), (4.95, 1.0), (5.4, 0.985), (5.76, 0.93)])


def se(a, p):
    s, c = math.sin(a * D2R), math.cos(a * D2R)
    r = (abs(s) ** p + abs(c) ** p) ** (-1 / p)
    return c * r, s * r


def W0(a, z):
    c, s = se(a, 4.2)
    k = _body(z)[0]
    return V(HX * k * c, CY + HY * k * s, z)


def W(a, z, d=0.0):
    """The body: a in degrees round it (-90 is the front) and the height."""
    n = (W0(a + 0.5, z) - W0(a - 0.5, z)).cross(W0(a, z + 0.01) - W0(a, z - 0.01)).normalized()
    return W0(a, z) + n * d, n


def outline(k, z, n):
    return [V(HX * k * c, CY + HY * k * s, z) for c, s in (se(360 * i / n, 4.2) for i in range(n))]


def circ(c, n, r, k):
    """A ring of k points round c, square to n."""
    n = Vector(n).normalized()
    a = n.cross(Y if abs(n.y) < 0.8 else X).normalized()
    b = n.cross(a)
    return [Vector(c) + (a * math.cos(2 * PI * i / k) + b * math.sin(2 * PI * i / k)) * r for i in range(k)]


def pipe(f, rings, k=20):
    """A round bar through (centre, direction, radius)."""
    f.look(lambda q: loft(q, [circ(*r, k) for r in rings]))
    loft(f.px, [circ(*r, 14) for r in rings])
    return f


def boss(p, m, o, n, r=0.17, h=0.03):
    """A round plate under a screw."""
    n = Vector(n).normalized()
    deco(p, m, Shape().cyl(Vector(o) - n * (h / 2 + 0.004), r, h, axis=n, seg=20, bev=0.008))


# ===================================================================== the workshop =====================================================================
SX, SY = 0.1, -0.05
TXS, TY = (FX0, -1.2, 1.25, FX1), 0.35
CELLAR, BOARDS = {}, {}
MODELS, MICE, RETIRED = (0.5, 3.15, 0.36, 1.02), (0.65, 2.85, 0.4, 1.0), (0.5, 2.25, 0.36, 1.02)     # vaults: along the face, and in height


def boards_at(x, y):
    i = 0 if x < TXS[1] else 1 if x < TXS[2] else 2
    return BOARDS[i, int(y > TY)]


def brickwork(host, o, ex, ln, hole=None):
    """Bricks on a wall from o along ex, round a vault."""
    q = [Shape(), Shape(), Shape()]
    surf = K.flat(Vector((o.x, o.y, 0)) + ex * (ln / 2), ex)

    def skip(a, b, c, d):
        if not hole:
            return False
        u0, u1, v0, v1 = hole
        um, vm, hu, hv = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2 + 0.05, (v1 - v0) / 2 + 0.05
        return min((abs((u + ln / 2 - um) / hu) ** 3 + abs((v - vm) / hv) ** 3) for u in (a, (a + b) / 2, b) for v in (c, d)) < 1
    K.slates(q, surf, lambda v: ln / 2 - 0.005, G0 + 0.01, G1 - 0.01, 0.27, 0.107, 0.016, 0.014, (0.55, 0.25, 0.2), RND, skip)
    for m, s in zip(('brick', 'brick_b', 'brick_c'), q):
        decal(deco(host, m, s)) if s.bm.faces else s.bm.free()


def workshop():
    for i, (x0, x1) in enumerate(((FX0, SX - e_), (SX + e_, FX1))):
        for j, (y0, y1) in enumerate(((FY0, SY - e_), (SY + e_, FY1))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            hole = {(0, 0): (0, MODELS), (1, 0): (0, MICE), (1, 1): (1, RETIRED)}.get((i, j))
            if hole:
                f = Fine()
                bw = K.hollow(f, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], hole[0], G0, G1, *hole[1], 0.75, 0.05, True)
            else:
                f, bw = bx(x0, x1, y0, y1, G0, G1, 0.7), None
            s = part('cellar', 'mortar', f)
            CELLAR[i, j] = s, bw
            yo, xo = (y0, y1)[j], (x0, x1)[i]
            h = lambda k: hole[1] if hole and hole[0] == k else None  # noqa: B023, E731
            if j == 0:
                brickwork(s, V(x0, y0, 0), X, x1 - x0, h(0))
            else:
                brickwork(s, V(x1, y1, 0), -X, x1 - x0)
            if i:
                brickwork(s, V(x1, y0, 0), Y, y1 - y0, h(1))
            else:
                brickwork(s, V(x0, y1, 0), -Y, y1 - y0)
            for a, b, mc in ((xm + 0.8, ym + 0.75, 0), (xm - 0.8, ym - 0.5, 0), (xm + 0.8, ym - 0.6, 0.5)):
                scr(s, V(a, b, G0), -Z, not mc, mc)
            t = 0.014
            if not h(1):
                scr(s, V(xo + sx * t, ym - 0.35, 0.68), X * sx, True)
                scr(s, V(xo + sx * t, ym + 0.65, 0.68), X * sx, min_cx=0.3)
            else:
                scr(s, V(xo + sx * t, y1 - 0.26, 0.68), X * sx, True)
            if j:
                scr(s, V(xm - 0.7, yo + sy * t, 0.68), Y * sy, True)
                scr(s, V(xm + 0.7, yo + sy * t, 0.68), Y * sy, min_cx=0.2)
            else:
                scr(s, V((x0 + 0.24, x1 - 0.28)[i], yo + sy * t, 0.68), Y * sy, min_cx=0.1)
            anchor(s, V(xm + sx * 0.6, ym + sy * 0.35, G1), Z)
    for j, (y0, y1) in enumerate(((FY0, TY - e_), (TY + e_, FY1))):
        for i in range(3):
            x0, x1 = TXS[i] + (e_ if i else 0), TXS[i + 1] - (e_ if i < 2 else 0)
            t = part('boards', 'floor', bx(x0, x1, y0, y1, U0, U1, 0.3), bev=0.014)
            BOARDS[i, j] = t
            xm, ym, yo = (x0 + x1) / 2, (y0 + y1) / 2, (y0, y1)[j]
            n = Y * (-1, 1)[j]
            decal(deco(t, 'floor_b', K.joints(Shape(), x0, x1, y0, y1, U1, 1.25, 0.2, 0.005, True)))
            scr(t, V(xm - 0.45, yo, 1.2), n, True)
            scr(t, V(xm + 0.45, yo, 1.2), n, min_cx=0.2)
            if i != 1:
                scr(t, V((x0, None, x1)[i], ym, 1.2), X * (i - 1), min_cx=0.12)
    # what the day has left on the floor
    q = Shape()
    for x, y, s in ((-0.55, -2.35, 1), (-0.42, -2.52, -1), (1.55, -1.75, 1), (1.62, 1.4, -1), (-1.75, 0.9, 1)):
        gear(q, boards_spot(x, y, 0.012), Z, 0.05 + 0.012 * s, 9, 0.025, 0.016)
    deco(BOARDS[1, 0], 'steel', q)
    # ----- the turntable
    f = Fine()
    f.cyl(V(0, CY, (TZ + DT) / 2), 1.36, DT - TZ, seg=56)
    p = part('turntable', 'iron_b', f, bev=0.015)
    deco(p, 'iron', Shape().cyl(V(0, CY, DT + 0.001), 1.05, 0.006, seg=48))
    q = Shape()
    n = 40
    for k in range(0, n, 2):
        ps = [(1.33, k), (1.33, k + 1), (1.09, k + 1.6), (1.09, k + 0.6)]
        q.bm.faces.new([q.bm.verts.new(V(r * math.cos(2 * PI * a / n), CY + r * math.sin(2 * PI * a / n), DT + 0.004)) for r, a in ps])
    decal(deco(p, 'hazard', q))
    for x, y in ((0, -0.84), (-0.85, 0.75)):
        anchor(boards_at(x, y), V(x, y + CY * 0, U1), Z)
    for a, mc in ((-90, 0), (35, 0), (145, 0.1)):
        scr(p, V(1.12 * math.cos(a * D2R), CY + 1.12 * math.sin(a * D2R), DT), Z, not mc, mc)
    return p


def boards_spot(x, y, h=0.0):
    return V(x, y, U1 + h)


def stand(name, m, x, y, half, h, look, **k):
    """Something on the workshop floor."""
    return thing(name, m, V(x, y, TZ), half, h, look, boards_at(x, y), **k)


# ===================================================================== the legs =====================================================================
def sleeve(name, m, a, b, n, rc, u0, u1, core, r1=None, ang=87, lift=0.0, mc=0.0, ring='cream', at=0.5):
    """Half a sleeve round the bar from a to b, on its side n, over a screw in core: a shell with a rim at both ends, and its own screw."""
    a, b, n = Vector(a), Vector(b), Vector(n)
    d = (b - a).normalized()
    n = (n - d * n.dot(d)).normalized()
    R = rc + 0.007 + TH
    L = K.Limb([(a + d * u0, R, R), (a + d * (u0 + u1) / 2, R + lift, R + lift), (a + d * u1, r1 or R, r1 or R)], n)
    f, g = Fine(), Fine()
    L.shell(f, (0, L.length), (-ang, ang), TH, 0.055, (7, 14), (2, 8))
    f.px.bm.free()                               # to the screws its inside is straight, whatever its shape
    f.px = K.Limb([(a + d * u0, R, R), (a + d * u1, R, R)], n).shell(g, (0, u1 - u0), (-ang, ang), TH, TH, (2, 8), (2, 8)).px
    g.bm.free()
    p = part(name, m, f, mc)
    q = Shape()
    for s, e in ((0.0, 0.05), (L.length - 0.05, L.length)):
        K.skin(q, L, (s, e), (-ang, ang), (1, 14), 0.008)
    deco(p, ring, q)
    q = Shape()
    for t in span(-ang + 9, ang - 9, 6):
        for s in (0.025, L.length - 0.025):
            o, m_ = L(s, t)
            q.cyl(o + m_ * 0.01, 0.014, 0.014, axis=m_, seg=6)
    deco(p, 'rivet', q)
    o, m_ = L(L.length / 2, 0)
    boss(p, 'rivet', o + m_ * 0.022, m_, 0.155)
    scr(p, o + m_ * 0.024, m_, True, mc)
    anchor(core, a + d * (u0 + (u1 - u0) * at) + n * rc, n, mc)
    return p


def plugs(core, d, *ends):
    """Discs that close the mouths of the sleeves on it."""
    for o, k in ends:
        deco(core, 'iron', Shape().cyl(o, k, 0.03, axis=d, seg=28))


def leg(s, table):
    x = 0.62 * s
    c = V(x, CY, DZ)
    f = Fine()
    f.px.box(c + V(-0.4, -0.64, 0), c + V(0.4, 0.46, 0.455), 0)

    def shoe(k, y0, y1, z):
        ym, hy = (y0 + y1) / 2, (y1 - y0) / 2
        return [c + V(k * u, ym + hy * v, z) for u, v in (se(360 * i / 36, 3.4) for i in range(36))]
    f.look(lambda q: loft(q, [shoe(0.39, -0.63, 0.45, 0.07), shoe(0.4, -0.64, 0.46, 0.13), shoe(0.4, -0.63, 0.46, 0.24), shoe(0.385, -0.56, 0.45, 0.3), shoe(0.35, -0.42, 0.42, 0.37), shoe(0.32, -0.33, 0.37, 0.42), shoe(0.31, -0.31, 0.34, 0.455)]))
    p = part('boot', 'shell', f)
    q = Shape()
    q.prism([v + Z * 0.0 for v in shoe(0.415, -0.655, 0.475, 0.0)], Z * 0.075)
    deco(p, 'rubber', q)
    deco(p, 'cream', Shape().cyl(c + V(0, 0.01, 0.43), 0.335, 0.045, seg=28, bev=0.01))
    q = Shape()
    for t in range(0, 360, 30):
        q.cyl(c + V(0.3 * math.cos(t * D2R), 0.01 + 0.3 * math.sin(t * D2R), 0.455), 0.016, 0.012, seg=6)
    deco(p, 'rivet', q)
    anchor(table, V(x, CY, DT), Z)
    boss(p, 'cream', c + V(s * 0.402, 0.1, 0.22), X * s)
    scr(p, c + V(s * 0.402, 0.1, 0.22), X * s, min_cx=0.05)
    # the steel toe
    f = Fine()
    f.px.box(c + V(-0.32, -0.787, 0.06), c + V(0.32, -0.647, 0.42), 0)
    f.look(lambda q: K.slab_into(q.bm, [[c + V(0.33 * math.sin(a), -0.52 - 0.265 * math.cos(a), z - 0.0 * a) for z in (0.06, 0.16, 0.28, 0.37)] for a in span(-1.2, 1.2, 12)], [[c + V(0.29 * math.sin(a), -0.5 - 0.2 * math.cos(a), z) for z in (0.06, 0.16, 0.28, 0.35)] for a in span(-1.2, 1.2, 12)]))
    t = part('toe_cap', 'steel', f)
    boss(t, 'steel', c + V(0, -0.79, 0.225), -Y, 0.15)
    scr(t, c + V(0, -0.79, 0.225), -Y, True)
    anchor(p, c + V(0, -0.64, 0.24), -Y)
    # the shin in its two sleeves
    z0, z1 = DZ + 0.462, 2.6
    a, b = V(x, CY, z0), V(x, CY, z1)
    k = part('shin', 'steel', pipe(Fine(), [(a, Z, 0.24), (b, Z, 0.24)]))
    anchor(p, V(x, CY, z0 - 0.007), Z)
    sleeve('shin_guard', 'shell', a, b, -Y, 0.24, 0.01, z1 - z0 - 0.015, k, 0.39, lift=0.03)
    sleeve('calf', 'shell_b', a, b, Y, 0.24, 0.01, z1 - z0 - 0.015, k, 0.39, lift=0.045)
    # knee and thigh
    f = Fine()
    f.px.box(V(x - 0.25, CY - 0.25, 2.607), V(x + 0.25, CY + 0.25, 2.98), 0).box(V(min(x + s * 0.2, x + s * 0.39), CY - 0.18, 2.615), V(max(x + s * 0.2, x + s * 0.39), CY + 0.18, 2.972), 0)
    f.look(lambda q: K.turned(q, [(0, 2.607), (0.25, 2.607)] + [(0.27 if i % 2 else 0.215, 2.63 + 0.036 * i) for i in range(10)] + [(0.25, 2.98), (0, 2.98)], V(x, CY, 0), seg=26))
    kn = part('knee', 'rubber', f)
    deco(kn, 'iron_b', Shape().cyl(V(x, CY, 2.795), 0.1, 0.56, axis=X, seg=16).cyl(V(x + s * 0.33, CY, 2.795), 0.18, 0.12, axis=X, seg=22, bev=0.02))
    anchor(k, b, Z)
    scr(kn, V(x + s * 0.392, CY, 2.795), X * s, True)
    f = Fine()
    f.px.cyl(V(x, CY, 3.2435), 0.36, 0.513, seg=16)
    f.look(lambda q: K.turned(q, [(0, 2.987), (0.27, 2.987), (0.31, 3.02), (0.36, 3.14), (0.375, 3.28), (0.36, 3.43), (0.33, 3.5), (0, 3.5)], V(x, CY, 0), seg=32))
    t = part('thigh', 'shell', f)
    q = Shape()
    for z, r in ((3.05, 0.33), (3.44, 0.36)):
        K.torus(q, V(x, CY, z), r, 0.016, seg=30, ring=6)
    deco(t, 'cream', q)
    anchor(kn, V(x, CY, 2.98), Z)
    boss(t, 'cream', V(x, CY - 0.385, 3.245), -Y, 0.155)
    scr(t, V(x, CY - 0.385, 3.245), -Y, True)
    return t


def pelvis(thighs):
    z0, z1 = 3.507, 3.9
    f = Fine()
    f.px.box(V(-1.0, CY - 0.6, z0), V(1.0, CY + 0.6, z1), 0)
    f.look(lambda q: loft(q, [outline(k, z, 48) for k, z in ((0.8, z0), (0.87, z0 + 0.03), (0.89, z0 + 0.12), (0.89, z1 - 0.1), (0.85, z1 - 0.02), (0.8, z1))]))
    p = part('hips', 'iron_b', f)
    q = Shape()
    for t in range(0, 360, 15):
        c, s = se(t, 4.2)
        o = V(HX * 0.892 * c, CY + HY * 0.892 * s, z1 - 0.07)
        if abs(o.x) > 0.45 or o.y > CY:
            q.cyl(o, 0.022, 0.05, axis=V(c, s, 0), seg=6)
    deco(p, 'steel', q)
    for t in thighs:
        o = t.children[0].matrix_world.translation
        anchor(t, V(math.copysign(0.62, o.x), CY, 3.5), Z)
    for s in (-1, 1):
        boss(p, 'steel', V(s * 1.0, CY, 3.7), X * s)
        scr(p, V(s * 1.0, CY, 3.7), X * s, s > 0, 0 if s > 0 else 0.1)
    # the buckle
    zc = (z0 + z1) / 2
    f = Fine().box(V(-0.3, CY - 0.875, zc - 0.17), V(0.3, CY - 0.735, zc + 0.17), 0.03)
    b = part('buckle', 'brass', f)
    f = V(0, CY - 0.728, zc)
    p2 = Shape().box(V(-0.42, CY - 0.74, zc - 0.1), V(0.42, CY - 0.7, zc + 0.1), 0.01)
    deco(p, 'cream', p2)
    pr = next(o for o in p.children if o.name.endswith('_proxy'))
    bpy.data.objects.remove(pr, do_unlink=True)
    px = Shape().box(V(-1.0, CY - 0.728, z0), V(1.0, CY + 0.6, z1), 0).finish(p.name + '_proxy', B.M['iron_b'])
    px.hide_render = True
    K.decor(px, p)
    anchor(p, f, -Y)
    boss(b, 'steel', V(0, CY - 0.877, zc), -Y, 0.155)
    scr(b, V(0, CY - 0.877, zc), -Y, True)
    return p


# ===================================================================== the body =====================================================================
Z0, Z1 = 4.067, 5.75                             # its walls
MF = 4.94                                        # the floor halfway
HOLE = (-90, 4.83, 26.5, 0.545)                  # the doorway: angle, height, and half its size


def edge_rivets(p, a0, a1, screws, m='rivet'):
    q = Shape()
    pts = [(a, z) for z in (Z0 + 0.06, Z1 - 0.06) for a in span(a0 + 3, a1 - 3, 11)] + [(a, z) for a in (a0 + 2.6, a1 - 2.6) for z in span(Z0 + 0.06, Z1 - 0.06, 10)[1:-1]]
    for a, z in pts:
        o, n = W(a, z)
        if all((o - W(*s)[0]).length > 0.21 for s in screws):
            q.cyl(o + n * 0.004, 0.019, 0.016, axis=n, seg=6)
    deco(p, m, q)


def wall(name, m, a0, a1, screws, hole=None):
    f = Fine()
    if hole:
        f.look(lambda q: K.ringed(q, W, (a0, a1, Z0, Z1), hole, 0.07, 64, 4, 4.5))
        K.ringed(f.px, W, (a0, a1, Z0, Z1), hole, TH, 32, 1, 4.5)
    else:
        f.look(lambda q: K.strip(q, W, span(a0, a1, 16), lambda u: Z0, lambda u: Z1, 9, 0.07))
        K.strip(f.px, W, span(a0, a1, 8), lambda u: Z0, lambda u: Z1, 4, TH)
    p = part(name, m, f)
    edge_rivets(p, a0, a1, [s[:2] for s in screws])
    for k, (a, z, mc) in enumerate(screws):
        scr(p, *W(a, z), k == 0, mc)
    return p


def body(hips):
    # ----- the floor of the belly
    f = Fine()
    f.look(lambda q: loft(q, [outline(k, z, 48) for k, z in ((0.84, 3.907), (0.92, 3.93), (0.94, 3.99), (0.94, 4.04), (0.92, 4.06))]))
    loft(f.px, [outline(0.93, z, 24) for z in (3.907, 4.06)])
    fl = part('belly_floor', 'cream', f)
    anchor(hips, V(0, CY, 3.9), Z)
    # ----- butterflies in the belly
    c = V(0, CY - 0.2, 4.067)
    p, d = thing('bell_jar', 'glass', c, (0.28, 0.25), 0.575, lambda q: K.turned(q, [(0, 0.05), (0.26, 0.05), (0.265, 0.3), (0.235, 0.44), (0.15, 0.52), (0, 0.55)], seg=28), fl, at=(0, 0, 0.575))
    d('oak_b', lambda q: K.turned(q, [(0, 0), (0.29, 0), (0.29, 0.035), (0.27, 0.055), (0, 0.055)], seg=28))
    d('brass', lambda q: q.cyl(V(0, 0, 0.555), 0.155, 0.035, seg=20, bev=0.008))
    d('leaf', lambda q: [q.tube([V(0, 0, 0.05), V(0.04 * k, 0.03 * k, 0.16), V(0.1 * k, 0.02 - 0.05 * k, 0.24 + 0.05 * abs(k))], [0.012, 0.01, 0.006], seg=5) for k in (-1.3, -0.3, 1.0)])
    for k, (x, y, z, a, t) in enumerate(((-0.12, -0.13, 0.17, 20, 0.2), (0.11, -0.14, 0.24, 34, -0.3), (-0.05, -0.12, 0.38, 26, 0.25), (0.12, 0.08, 0.4, 0, -0.2), (-0.15, 0.1, 0.27, 50, 0.4))):
        d(('wing', 'wing_b', 'wing_c')[k % 3], lambda q: butterfly(q, at_(V(x, y, z), a) @ Matrix.Rotation(1.2, 4, 'X') @ Matrix.Rotation(t, 4, 'Z'), 0.125))  # noqa: B023
    # ----- a stove, and the works
    p, d = thing('stove', 'iron', V(-0.62, CY + 0.02, 4.067), (0.2, 0.3), 0.56, lambda q: q.cyl(V(0, 0, 0.27), 0.2, 0.42, seg=22, bev=0.02).cyl(V(0, 0, 0.5), 0.16, 0.05, seg=20), fl, turn=30)
    d('fire', lambda q: q.box(V(-0.09, -0.205, 0.15), V(0.09, -0.17, 0.3), 0.01))
    d('iron_b', lambda q: [q.box(V(x - 0.008, -0.215, 0.14), V(x + 0.008, -0.2, 0.31), 0) for x in (-0.06, -0.02, 0.02, 0.06)] + [q.box(V(a - 0.03, b - 0.03, 0), V(a + 0.03, b + 0.03, 0.08), 0.005) for a in (-0.11, 0.11) for b in (-0.11, 0.11)])
    d('brass', lambda q: [K.torus(q, V(0, 0, z), 0.203, 0.012, seg=24, ring=5) for z in (0.1, 0.42)] + [q.cyl(V(0, 0, 0.545), 0.17, 0.03, seg=20, bev=0.006)])
    p, d = thing('works', 'iron', V(0.62, CY + 0.02, 4.067), (0.2, 0.3), 0.56, lambda q: q.box(V(-0.17, -0.24, 0), V(0.17, 0.24, 0.05), 0.01).box(V(0.08, -0.22, 0), V(0.13, 0.22, 0.5), 0.01).box(V(-0.17, -0.17, 0.5), V(0.17, 0.17, 0.55), 0.01), fl)
    d('brass', lambda q: [gear(q, V(-0.03, -0.1, 0.23), X, 0.15, 14, 0.05, 0.028), gear(q, V(0.03, 0.12, 0.33), X, 0.1, 10, 0.05, 0.026)])
    d('copper', lambda q: [gear(q, V(0.03, 0.14, 0.12), X, 0.075, 8, 0.05, 0.024), gear(q, V(-0.1, -0.1, 0.23), X, 0.07, 8, 0.05, 0.022)])
    d('steel', lambda q: q.cyl(V(0, -0.1, 0.23), 0.02, 0.3, axis=X, seg=8).cyl(V(0.02, 0.12, 0.33), 0.018, 0.22, axis=X, seg=8))
    # ----- the floor halfway, with the heart
    f = Fine()
    f.look(lambda q: loft(q, [outline(k, z, 40) for k, z in ((0.76, MF - 0.14), (0.775, MF - 0.12), (0.775, MF - 0.02), (0.76, MF))]))
    loft(f.px, [outline(0.77, z, 20) for z in (MF - 0.14, MF)])
    mf = part('gantry', 'cream_b', f)
    q = Shape()
    for t in range(0, 360, 20):
        cc, s = se(t, 4.2)
        q.cyl(V(HX * 0.72 * cc, CY + HY * 0.7 * s, MF), 0.018, 0.014, seg=6)
    deco(mf, 'rivet', q)
    zz = MF + 0.007
    p, d = thing('heart', 'love', V(0, CY - 0.24, zz), (0.24, 0.2), 0.55, lambda q: K.blend(q, [(V(s * 0.075, 0, 0.32), (0.115, 0.095, 0.11), Matrix.Rotation(s * 0.5, 4, 'Y').to_quaternion()) for s in (-1, 1)] + [(V(0, 0, 0.21), (0.1, 0.085, 0.13))], 0.025), mf)
    d('brass', lambda q: K.turned(q, [(0, 0), (0.22, 0), (0.22, 0.03), (0.12, 0.06), (0, 0.06)], seg=24).cyl(V(0, 0, 0.525), 0.165, 0.05, seg=20, bev=0.01) and [q.tube([V(0.17 * math.cos(a), 0.15 * math.sin(a), 0.03), V(0.23 * math.cos(a), 0.19 * math.sin(a), 0.28), V(0.13 * math.cos(a), 0.13 * math.sin(a), 0.51)], [0.012] * 3, seg=6) for a in (0.3, 1.35, 2.4, 3.45, 4.0, 5.4)])
    p, d = thing('gramophone', 'oak_b', V(0.57, CY + 0.12, zz), (0.2, 0.3), 0.55, lambda q: q.box(V(-0.17, -0.2, 0), V(0.17, 0.2, 0.18), 0.012), mf)
    d('black', lambda q: q.cyl(V(0, 0, 0.19), 0.15, 0.012, seg=26))
    d('brass', lambda q: (K.turned(q, [(0.02, 0.0), (0.03, 0.12), (0.07, 0.22), (0.19, 0.3), (0.185, 0.31), (0.05, 0.24), (0.0, 0.22)], V(0, 0.1, 0.24), V(-0.1, -0.75, 0.6), seg=22), q.tube([V(0, 0.1, 0.2), V(0, 0.12, 0.24)], [0.02, 0.022], seg=8), q.cyl(V(0, 0.0, 0.53), 0.165, 0.04, seg=20, bev=0.01), q.cyl(V(0, 0.13, 0.35), 0.02, 0.34, seg=8)))
    p, d = thing('bellows', 'coat_c', V(-0.57, CY + 0.12, zz), (0.2, 0.3), 0.55, lambda q: loft(q, [[V((0.17 if i % 2 else 0.12) * c, (0.25 if i % 2 else 0.19) * s, 0.06 + 0.042 * i) for c, s in (se(360 * j / 24, 4) for j in range(24))] for i in range(11)], False), mf)
    d('oak', lambda q: q.box(V(-0.17, -0.25, 0), V(0.17, 0.25, 0.06), 0.012).box(V(-0.17, -0.25, 0.47), V(0.17, 0.25, 0.55), 0.012))
    # ----- the walls
    a_ = 43.0
    fr = wall('front', 'shell', -90 - 46.7, -90 + 46.7, [(-90 - 41, 4.14, 0), (-90 + 41, 4.32, 0.05), (-90 + 41, 5.42, 0)], HOLE)
    q = Shape()
    pw = lambda v, p=4.5: math.copysign(abs(v) ** (2 / p), v)  # noqa: E731
    ring = lambda k, d_: [W(HOLE[0] + HOLE[2] * k * pw(math.cos(2 * PI * i / 56)), HOLE[1] + HOLE[3] * k * pw(math.sin(2 * PI * i / 56)), d_)[0] for i in range(56)]  # noqa: E731
    looped(q, [ring(0.985, -0.06), ring(1.05, 0.003), ring(1.05, 0.02), ring(0.985, 0.02)], True)
    deco(fr, 'cream', q)
    side = {}
    for s, a in ((1, 0), (-1, 180)):
        side[s] = wall('side', 'shell_b', a - a_ + 0.3, a + a_ - 0.3, [(a, 4.42, 0)])
        o, n = W(a, 4.75)
        v = Shape()
        for k in range(4):
            zz_ = 4.72 + k * 0.075
            o, n = W(a, zz_)
            v.box(V(-0.26, -0.018, -0.02), V(0.26, 0.018, 0.022), 0.008, facing(o, V(n.x, 0, 0)))
        deco(side[s], 'shell', v)
    bk = wall('back', 'shell', 90 - 46.7, 90 + 46.7, [(90 + 39, 5.45, 0), (90 - 39, 5.45, 0.1), (90 - 40, 4.3, 0.2)])
    door()
    fittings(fr, bk)
    # ----- the shoulders close it off
    f = Fine()
    f.look(lambda q: loft(q, [outline(k, z, 56) for k, z in ((0.88, 5.757), (0.925, 5.775), (0.92, 5.82), (0.87, 5.88), (0.76, 5.94), (0.6, 5.98))], True))
    loft(f.px, [outline(k, z, 28) for k, z in ((0.92, 5.757), (0.92, 5.82), (0.76, 5.94), (0.6, 5.98))])
    lid = part('shoulders', 'shell_b', f)
    q = Shape()
    for t in range(0, 360, 12):
        c, s = se(t, 4.2)
        q.cyl(V(HX * 0.885 * c, CY + HY * 0.885 * s, 5.865), 0.02, 0.03, axis=V(c * 0.5, s * 0.5, 1), seg=6)
    deco(lid, 'rivet', q)
    for sx, sy, mc in ((-1, 1, 0), (1, 1, 0.1), (-1, -1, 0.15)):
        h = K.hit(lid, V(sx * 0.8, CY + sy * 0.36, 7), -Z)
        scr(lid, *h, not mc, mc)
    return side, lid


def door():
    """It stands open, and points to whoever gets the flowers. Somebody has drawn on the inside."""
    hg = W(HOLE[0] - HOLE[2] - 3.4, 4.8)[0]
    d = V(0.12, -1, 0).normalized()
    fr = frame(hg - d * 0.03 + V(0.0, 0, HOLE[1] - 4.8), d, Z, d.cross(Z))   # x away from the hinge, y up, z to the left
    if (fr.to_3x3() @ Z).x > 0:
        fr = frame(hg - d * 0.03 + V(0.0, 0, HOLE[1] - 4.8), d, -Z, d.cross(-Z))
    inn = -(fr.to_3x3() @ Z)
    w, h = 1.1, HOLE[3] - 0.01
    pts = [V(0.06 + w / 2 + (w / 2) * math.copysign(abs(math.cos(t)) ** 0.45, math.cos(t)), h * math.copysign(abs(math.sin(t)) ** 0.45, math.sin(t)), 0) for t in span(0, 2 * PI, 44)[:-1]]
    f = Fine()
    f.px.box(V(0.08, -h, 0), V(w + 0.04, h, 0.14), 0, fr)
    f.look(lambda q: q.prism([fr @ p for p in pts], fr.to_3x3() @ Z * 0.14, 0.03))
    p = part('door', 'shell', f)
    mid = V(0.06 + w / 2, 0, 0)
    sm = lambda k, z: [fr @ (mid + (v - mid) * k + V(0, 0, z)) for v in pts]  # noqa: E731
    deco(p, 'cream', Shape().prism(sm(0.86, -0.012), inn * -0.03, 0.004))
    q = Shape()
    for z in (-0.33, 0.33):
        q.cyl(fr @ V(0.02, z, 0.07), 0.05, 0.2, axis=Z, seg=12, bev=0.008)
        q.box(V(0.02, z - 0.04, 0.02), V(0.2, z + 0.04, 0.16), 0.008, fr)
    deco(p, 'brass', q)
    # seen from the right: x runs away from the hinge, so letters need a frame of their own
    g = facing(fr @ (mid + V(0, 0, -0.014)), inn)
    q = Shape()
    K.heart(q, g @ Matrix.Translation(V(0.14, 0.2, 0)), 0.13, 0.006)
    K.heart(q, g @ Matrix.Translation(V(-0.12, 0.3, 0)) @ Matrix.Rotation(0.3, 4, 'Z'), 0.06, 0.006)
    decal(deco(p, 'petal_b', q))
    K.text(B, p, 'plan', 'R27', g @ Matrix.Translation(V(-0.2, 0.09, 0)), 0.12, 0.006)
    for a, b, mc in ((-0.28, -0.24, 0), (0.28, -0.24, 0.1)):
        o = g @ V(a, b, 0)
        boss(p, 'brass', o + inn * 0.006, inn)
        scr(p, o + inn * 0.006, inn, not mc, mc)
    # outside a handle and a gauge
    q = Shape().tube([fr @ V(0.98, -0.12, 0.13), fr @ V(0.98, -0.12, 0.22), fr @ V(0.98, 0.12, 0.22), fr @ V(0.98, 0.12, 0.13)], [0.022] * 4, seg=8)
    deco(p, 'steel', q)
    return p


def fittings(fr, bk):
    # three lamps over the door
    z = 5.578
    o, n = W(-90, z)
    y = o.y - 0.006
    f = Fine().box(V(-0.52, y - 0.14, z - 0.166), V(0.52, y, z + 0.166), 0.03, step=(0.2, 0, 0.2))
    p = part('lamp_bar', 'cream', f)
    anchor(fr, V(0, y + 0.004, z), -Y)
    for x, m in ((-0.33, 'lamp'), (0.33, 'lamp_b')):
        deco(p, m, Shape().blob(V(x, y - 0.14, z), (0.09, 0.06, 0.09), seg=16, rings=9))
        deco(p, 'brass', K.torus(Shape(), V(x, y - 0.142, z), 0.095, 0.016, axis=Y, seg=20, ring=6))
    boss(p, 'brass', V(0, y - 0.146, z), -Y, 0.158)
    scr(p, V(0, y - 0.146, z), -Y, True)
    # at the back the key that winds it up, and a hatch
    z = 5.06
    o, n = W(90, z)
    f = Fine().cyl(V(0, o.y + 0.08, z), 0.3, 0.148, axis=Y, seg=30, bev=0.02)
    b = part('key_plate', 'brass', f)
    q = Shape()
    for k in range(8):
        q.cyl(V(0.25 * math.cos(k * PI / 4), o.y + 0.158, z + 0.25 * math.sin(k * PI / 4)), 0.018, 0.016, axis=Y, seg=6)
    deco(b, 'steel', q)
    anchor(bk, V(0, o.y, z), Y)
    y = o.y + 0.161
    f = Fine()
    f.px.box(V(-0.18, y, z - 0.18), V(0.18, y + 0.42, z + 0.18), 0)
    f.px.box(V(-0.55, y + 0.25, z - 0.24), V(0.55, y + 0.4, z + 0.24), 0)

    def key(q):
        q.cyl(V(0, y + 0.17, z), 0.075, 0.34, axis=Y, seg=16).cyl(V(0, y + 0.03, z), 0.15, 0.06, axis=Y, seg=20, bev=0.01).cyl(V(0, y + 0.33, z), 0.17, 0.18, axis=Y, seg=20, bev=0.02)
        for s in (-1, 1):
            K.torus(q, V(s * 0.34, y + 0.325, z), 0.18, 0.055, axis=Y, seg=26, ring=9)
    f.look(key)
    k = part('key', 'steel', f)
    anchor(b, V(0, o.y + 0.154, z), Y)
    scr(k, V(0, y + 0.42, z), Y, True)
    z = 4.42
    o, n = W(90, z)
    f = Fine().box(V(-0.42, o.y + 0.006, z - 0.18), V(0.42, o.y + 0.146, z + 0.18), 0.025, step=(0.2, 0, 0.2))
    h = part('hatch', 'cream', f)
    q = Shape()
    for s in (-1, 1):
        for i in range(3):
            q.box(V(s * 0.29 - 0.075, o.y + 0.13, z - 0.09 + 0.08 * i), V(s * 0.29 + 0.075, o.y + 0.16, z - 0.06 + 0.08 * i), 0.004)
    deco(h, 'iron', q)
    anchor(bk, V(0, o.y, z), Y)
    boss(h, 'brass', V(0, o.y + 0.152, z), Y, 0.158)
    scr(h, V(0, o.y + 0.152, z), Y, True)


def butterfly(q, g, s):
    """Wings, in the frame g, about 2 s wide."""
    for k in (-1, 1):
        for pts, up in (([(0.05, 0.0), (0.25, 0.42), (0.72, 0.62), (0.98, 0.42), (0.86, 0.1), (0.4, -0.04)], 0.5), ([(0.05, -0.02), (0.45, -0.08), (0.74, -0.22), (0.66, -0.55), (0.36, -0.62), (0.12, -0.3)], 0.35)):
            w = [g @ V(k * a * s, b * s, a * s * up) for a, b in pts]
            q.prism(w, g.to_3x3() @ Z * (0.03 * s + 0.004))
    q.tube([g @ V(0, 0.28 * s, 0.03 * s), g @ V(0, 0, 0.05 * s), g @ V(0, -0.4 * s, 0.02 * s)], [0.05 * s, 0.07 * s, 0.03 * s], seg=6)
    return q


# ===================================================================== the arms =====================================================================
def shoulder(s, side, x1):
    z = 5.32
    o, _ = W(0 if s > 0 else 180, z)
    x0 = abs(o.x) + 0.006
    f = Fine()
    f.px.cyl(V(s * (x0 + x1) / 2, CY, z), 0.385, x1 - x0, axis=X, seg=16)
    f.look(lambda q: K.turned(q, [(0, x0), (0.34, x0), (0.385, x0 + 0.04), (0.4, x0 + 0.12), (0.39, x1 - 0.14), (0.35, x1 - 0.05), (0.27, x1), (0, x1)], V(0, CY, z), X * s, seg=34))
    p = part('shoulder', 'cream', f)
    q = Shape()
    for t in range(0, 360, 30):
        q.cyl(V(s * (x0 + 0.05), CY + 0.385 * math.cos(t * D2R), z + 0.385 * math.sin(t * D2R)), 0.018, 0.03, axis=V(0, math.cos(t * D2R), math.sin(t * D2R)), seg=6)
    deco(p, 'rivet', q)
    anchor(side[s], V(o.x, CY, z), X * s)
    xm = s * ((x0 + x1) / 2 + 0.03)
    boss(p, 'brass', V(xm, CY, z + 0.41), Z, 0.165)
    scr(p, V(xm, CY, z + 0.41), Z, True)
    return p, z


def joint(name, c, n, half, r=0.25, back=None):
    """An elbow: a rubber ball on a pin along n, with its screw."""
    c, n = Vector(c), Vector(n).normalized()
    f = Fine()
    f.px.cyl(c + n * (half - (back or half)) / 2, r, half + (back or half), axis=n, seg=14)
    f.look(lambda q: q.blob(c, (r * 1.04,) * 3, seg=22, rings=12))
    p = part(name, 'rubber', f)
    q = Shape().cyl(c + n * (half - (back or half)) / 2, 0.11, half + (back or half), axis=n, seg=14).cyl(c + n * (half - 0.05), 0.17, 0.1, axis=n, seg=22, bev=0.014)
    deco(p, 'brass', q)
    scr(p, c + n * half, n, True)
    return p


def arms(side):
    # ----- the raised arm, on the right
    p, z = shoulder(1, side, 1.62)
    x = 1.627
    E = V(2.52, CY - 0.1, z - 0.2)
    a = V(x, CY, z)
    d = (E - V(x + 0.12, CY, z)).normalized()
    s0 = V(x + 0.13, CY, z)
    u = part('upper_arm', 'steel', pipe(Fine(), [(a, X, 0.2), (s0, X + d, 0.2), (E - d * 0.22, d, 0.2)]))
    anchor(p, V(x - 0.007, CY, z), X)
    ln = (E - d * 0.27 - s0).length
    sleeve('upper_sleeve', 'shell', s0, E, -Y, 0.2, 0.0, ln, u)
    sleeve('upper_sleeve', 'shell_b', s0, E, Y, 0.2, 0.0, ln, u, mc=0.0)
    plugs(u, d, (s0 + d * 0.04, 0.32), (E - d * 0.3, 0.32))
    joint('elbow', E, -Y, 0.52, back=0.3)
    H = V(2.78, CY - 0.28, 6.1)
    d = (H - E).normalized()
    a, b = E + d * 0.29, H
    u = part('forearm', 'steel', pipe(Fine(), [(a, d, 0.2), (b, d, 0.2)]))
    ln = (b - a).length
    sleeve('cuff', 'cream', a, b, -Y, 0.2, 0.02, ln - 0.02, u, 0.42, ring='shell')
    sleeve('cuff', 'cream', a, b, Y, 0.2, 0.02, ln - 0.02, u, 0.42, ring='shell')
    plugs(u, d, (a + d * 0.05, 0.33), (b - d * 0.09, 0.375))
    # the hand, one finger up
    c = b + d * 0.007
    r3 = Matrix((X, Y, Z)).transposed()
    g = Matrix.Translation(c + d * 0.14) @ r3.to_4x4()
    f = Fine()
    loft(f.px, [circ(c, d, 0.21, 12), circ(c + d * 0.28, d, 0.2, 12)])
    f.px.box(V(-0.2, -0.17, 0.17), V(0.2, 0.17, 0.42), 0, g)
    f.px.box(V(-0.02, -0.06, 0.4), V(0.1, 0.06, 0.78), 0, g)
    f.look(lambda q: place(palm(q), g))
    h = part('hand', 'cream', f)
    anchor(u, b, d)
    deco(h, 'iron_b', place(fingers(Shape(), up=True), g))
    deco(h, 'iron', Shape().cyl(c + d * 0.09, 0.13, 0.18, axis=d, seg=18).cyl(c + d * 0.02, 0.19, 0.04, axis=d, seg=22))
    boss(h, 'brass', g @ V(0, -0.178, 0.24), -Y, 0.155)
    scr(h, g @ V(0, -0.178, 0.24), -Y, True)
    tip = g @ V(0.04, 0, 0.78)
    f = Fine()
    f.px.cyl(tip + Z * 0.077, 0.18, 0.14, seg=14)
    m = at_(tip + Z * 0.09, 25) @ Matrix.Rotation(0.75, 4, 'X')
    f.look(lambda q: butterfly(q, m, 0.5))
    p = part('butterfly', 'wing', f)
    q = Shape()
    for k in (-1, 1):
        for x_, y_, r in ((0.72, 0.42, 0.13), (0.5, 0.2, 0.09), (0.52, -0.36, 0.1)):
            o = m @ V(k * x_ * 0.5, y_ * 0.5, x_ * 0.5 * (0.5 if y_ > 0 else 0.35) + 0.018)
            q.cyl(o, r * 0.5, 0.012, axis=m.to_3x3() @ V(-k * 0.45, 0, 1), seg=10)
    deco(p, 'wing_c', q)
    q = Shape()
    for k in (-1, 1):
        q.tube([m @ V(0, 0.12, 0.02), m @ V(k * 0.05, 0.2, 0.07), m @ V(k * 0.07, 0.24, 0.13)], [0.007, 0.005, 0.008], seg=4)
    q.cyl(tip + Z * 0.075, 0.16, 0.13, seg=20, bev=0.012)
    deco(p, 'black', q)
    anchor(h, tip, Z)
    scr(p, tip + Z * 0.141, Z, True)

    # ----- the other arm hangs down, and the hand holds out the flowers
    p, z = shoulder(-1, side, 1.8)
    x = -1.55
    a, E = V(x, CY, z - 0.392), V(x - 0.14, CY - 0.03, 4.04)
    d = (E - a - V(0, 0, 0)).normalized()
    u = part('upper_arm', 'steel', pipe(Fine(), [(a, -Z, 0.2), (a - Z * 0.1, -Z + d, 0.2), (E - d * 0.22, d, 0.2)]))
    anchor(p, V(x, CY, z - 0.385), -Z)
    ln = (E - a).length
    sleeve('upper_sleeve', 'shell', a, E, -Y, 0.2, 0.03, ln - 0.27, u, at=0.68)
    sleeve('upper_sleeve', 'shell_b', a, E, Y, 0.2, 0.03, ln - 0.27, u, at=0.68)
    plugs(u, d, (a + d * 0.06, 0.32), (E - d * 0.32, 0.32))
    joint('elbow', E, -X, 0.42, back=0.28)
    H = V(-1.95, -0.98, 4.05)
    d = (H - E).normalized()
    a, b = E + d * 0.29, H
    u = part('forearm', 'steel', pipe(Fine(), [(a, d, 0.2), (b, d, 0.2)]))
    n = V(-1, 0, 0.0)
    ln = (b - a).length
    sleeve('cuff', 'cream', a, b, n, 0.2, 0.02, ln - 0.02, u, 0.42, ring='shell')
    w = (X - d * X.dot(d)).normalized()
    L = K.Limb([(a + d * 0.03, 0.36, 0.36), (b - d * 0.03, 0.41, 0.41)], w)
    q = Fine()
    L.shell(q, (0, L.length), (-87, 87), 0.05, 0.05, (4, 12))
    deco(u, 'cream', q)
    plugs(u, d, (a + d * 0.06, 0.33), (b - d * 0.09, 0.375))
    # the fist
    c = b + d * 0.007
    ex = d.cross(Z).normalized()
    g = frame(c, ex, d, ex.cross(d))
    f = Fine()
    n = -(g.to_3x3() @ X) if (g.to_3x3() @ X).x > 0 else g.to_3x3() @ X
    side_ = -1 if (n - g.to_3x3() @ X).length > 1 else 1
    f.px.box(V(-0.2, 0.0, -0.2), V(0.2, 0.5, 0.2), 0, g)
    f.px.box(V(-0.18, 0.12, 0.2), V(0.18, 0.48, 0.3), 0, g)
    f.px.box(V(min(0, side_ * 0.32), 0.12, -0.18), V(max(0, side_ * 0.32), 0.48, 0.18), 0, g)
    f.look(lambda q: q.box(V(-0.14, 0.0, -0.17), V(0.14, 0.44, 0.17), 0.05, g).cyl(g @ V(0, 0.01, 0), 0.17, 0.05, axis=d, seg=20))
    h = part('hand', 'cream', f)
    anchor(u, b, d)
    q = Shape()
    for k in range(3):
        zf = -0.12 + 0.12 * k
        q.tube([g @ V(-0.14, 0.38, zf), g @ V(-0.11, 0.5, zf), g @ V(0.05, 0.51, zf), g @ V(0.13, 0.44, zf)], [0.055] * 4, seg=9)
    deco(h, 'iron_b', q)
    o = g @ V(0, 0.3, 0.0) + n * 0.322
    boss(h, 'brass', o, n, 0.155, 0.05)
    boss(h, 'iron_b', o - n * 0.04, n, 0.09, 0.16)
    deco(h, 'cream', Shape().cyl(g @ V(0, 0.3, 0.23), 0.16, 0.14, axis=g.to_3x3() @ Z, seg=20, bev=0.02))
    scr(h, o, n, True)
    bouquet(h, g @ V(0, 0.3, 0.3))


def palm(q):
    q.box(V(-0.19, -0.11, 0.04), V(0.19, 0.11, 0.4), 0.05)
    return q.cyl(V(0, 0, 0.03), 0.16, 0.06, seg=20)


def fingers(q, up):
    for x, pts in ((-0.12, [(0, 0.4), (-0.12, 0.5), (-0.2, 0.44), (-0.17, 0.34)]), (0.17, [(0, 0.4), (-0.12, 0.5), (-0.2, 0.44), (-0.17, 0.34)])):
        q.tube([V(x, y, z) for y, z in pts], [0.058, 0.056, 0.053, 0.05], seg=9)
    for z0, z1 in ((0.36, 0.52), (0.54, 0.66), (0.68, 0.78)):
        q.cyl(V(0.04, 0, (z0 + z1) / 2), 0.06, z1 - z0, seg=12, bev=0.012)
    q.cyl(V(0.04, 0, 0.57), 0.04, 0.4, seg=8)
    q.tube([V(0.16, -0.05, 0.14), V(0.29, -0.09, 0.2), V(0.28, -0.12, 0.34)], [0.06, 0.057, 0.05], seg=9)
    return q


def bouquet(hand, o):
    c = o + Z * 0.007
    f = Fine()
    f.px.box(c + V(-0.19, -0.19, 0), c + V(0.19, 0.19, 0.62), 0)
    f.look(lambda q: K.turned(q, [(0.03, 0.0), (0.09, 0.02), (0.17, 0.2), (0.25, 0.4), (0.24, 0.41), (0.1, 0.36), (0, 0.36)], c, seg=11))
    p = part('bouquet', 'paper', f)
    deco(p, 'tie', K.torus(Shape(), c + Z * 0.05, 0.11, 0.022, seg=18, ring=6).tube([c + V(0.02, -0.12, 0.05), c + V(0.06, -0.2, -0.06), c + V(0.03, -0.2, -0.2)], [0.018, 0.022, 0.01], seg=5).tube([c + V(-0.02, -0.12, 0.05), c + V(-0.08, -0.19, -0.05), c + V(-0.1, -0.19, -0.16)], [0.018, 0.022, 0.01], seg=5))
    pt, pb, po, lf = Shape(), Shape(), Shape(), Shape()
    for k in range(9):
        a = k * 2.4
        r = 0.0 if k == 0 else (0.15 if k < 4 else 0.24)
        h = c + V(r * math.cos(a), r * math.sin(a), 0.6 if k == 0 else 0.54 if k < 4 else 0.44)
        n = V(math.cos(a) * r * 2.4, math.sin(a) * r * 2.4, 1).normalized()
        t = n.orthogonal().normalized()
        w = n.cross(t)
        s = pt if k % 2 == 0 else pb
        big = 1.75 if k == 0 else 1.0
        for j in range(11):
            q = 2 * PI * j / 11
            v = t * math.cos(q) + w * math.sin(q)
            K.leaf(s, h + v * 0.085 * big + n * 0.004, v * 0.05 * big + n * 0.012, n.cross(v) * 0.026 * big)
        if k:
            po.blob(h + n * 0.012, (0.036,) * 3, seg=8, rings=5)
        lf.tube([c + V(0, 0, 0.3), h - n * 0.01], [0.012, 0.01], seg=5)
    for k in range(12):
        a = k * 1.7
        v = V(math.cos(a), math.sin(a), 0.5)
        K.leaf(lf, c + V(0.24 * v.x, 0.24 * v.y, 0.38), v * 0.09, V(-v.y, v.x, 0) * 0.04, 0.01, Z)
    po.cyl(c + Z * 0.6, 0.158, 0.04, seg=22, bev=0.012)
    for m, s in (('petal', pt), ('petal_b', pb), ('pollen', po), ('leaf', lf)):
        deco(p, m, s)
    anchor(hand, o, Z)
    scr(p, c + Z * 0.621, Z, True)


# ===================================================================== the head =====================================================================
NZ = 6.36
HM = Matrix.Translation(V(0, CY, NZ)) @ Matrix.Rotation(24 * D2R, 4, 'Z') @ Matrix.Rotation(5 * D2R, 4, 'Y')
HR = HM.to_3x3()
HW, HD, HH0, HH1 = 0.84, 0.69, 0.157, 1.13       # half the width and depth of the head, and its walls


def R0(a, z):
    c, s = se(a, 4.6)
    k = 1 - 0.22 * max(0, 0.36 - z) ** 1.6 - 0.35 * max(0, z - 1.0) ** 1.5
    return V(HW * k * c, HD * k * s, z)


def R(a, z, d=0.0):
    n = (R0(a + 0.5, z) - R0(a - 0.5, z)).cross(R0(a, z + 0.01) - R0(a, z - 0.01)).normalized()
    return R0(a, z) + n * d, n


def head(lid):
    """Built looking straight ahead at the origin, and then set on the neck."""
    before = set(bpy.context.scene.objects)
    ol = lambda k, z, n: [V(HW * k * c, HD * k * s, z) for c, s in (se(360 * i / n, 4.6) for i in range(n))]  # noqa: E731
    f = Fine()
    f.look(lambda q: loft(q, [ol(k, z, 48) for k, z in ((0.8, 0.007), (0.9, 0.03), (0.95, 0.08), (0.95, 0.15))]))
    loft(f.px, [ol(0.94, z, 20) for z in (0.007, 0.15)])
    fl = part('head_floor', 'cream', f)
    # ----- inside: a letter in the making, and the memory
    p, d = thing('typewriter', 'red', V(0, -0.2, 0.157), (0.32, 0.22), 0.46, lambda q: (q.prism([V(-0.28, -0.2, 0), V(-0.28, 0.2, 0), V(-0.28, 0.2, 0.2), V(-0.28, 0.04, 0.2), V(-0.28, -0.2, 0.08)], X * 0.56, 0.02)), fl)
    d('white', lambda q: [q.cyl(V(-0.2 + 0.08 * i + 0.02 * j, -0.17 + 0.065 * j, 0.112 + 0.033 * j), 0.024, 0.03, seg=8) for i in range(6) for j in range(3)])
    d('black', lambda q: q.cyl(V(0, 0.12, 0.24), 0.045, 0.62, axis=X, seg=14))
    d('paper', lambda q: K.sheet(q, [[V(-0.19 + 0.38 * i / 4, 0.1 + 0.03 * j * j / 4, 0.24 + 0.055 * j) for j in range(5)] for i in range(5)], 0.004))
    d('petal_b', lambda q: K.heart(q, facing(V(0.06, 0.094, 0.36), -Y), 0.05, 0.008))
    d('steel', lambda q: q.cyl(V(0, 0, 0.44), 0.165, 0.04, seg=20, bev=0.01).cyl(V(0, 0.0, 0.32), 0.03, 0.24, seg=8))
    p, d = thing('memory', 'oak', V(0, 0.3, 0.157), (0.42, 0.17), 0.66, lambda q: q.box(V(-0.42, -0.17, 0), V(0.42, 0.17, 0.66), 0.012), fl)
    d('oak_b', lambda q: [q.box(V(-0.38 + 0.26 * i, -0.18, 0.04 + 0.155 * j), V(-0.14 + 0.26 * i, -0.165, 0.175 + 0.155 * j), 0.004) for i in range(3) for j in range(4)])
    d('brass', lambda q: [q.blob(V(-0.26 + 0.26 * i, -0.185, 0.105 + 0.155 * j), (0.02,) * 3, seg=7, rings=5) for i in range(3) for j in range(4)])
    d('paper', lambda q: [q.box(V(-0.1 + 0.03 * k, -0.24, 0.5 + 0.02 * k), V(0.02 + 0.03 * k, -0.235, 0.62 + 0.02 * k), 0) for k in range(3)])
    # ----- the walls
    def wall_(name, m, a0, a1):
        f = Fine()
        f.look(lambda q: K.strip(q, R, span(a0, a1, 16), lambda u: HH0, lambda u: HH1, 7, 0.06))
        K.strip(f.px, R, span(a0, a1, 8), lambda u: HH0, lambda u: HH1, 3, TH)
        p = part(name, m, f)
        q = Shape()
        for z in span(HH0 + 0.06, HH1 - 0.06, 6):
            for a in (a0 + 3, a1 - 3):
                o, n = R(a, z)
                q.cyl(o + n * 0.004, 0.018, 0.016, axis=n, seg=6)
        deco(p, 'rivet', q)
        return p
    face = wall_('face', 'shell', -136, -44)
    nape = wall_('nape', 'shell_b', 44.6, 135.4)
    cheek = {1: wall_('cheek', 'shell', -43.4, 44), -1: wall_('cheek', 'shell', 136, 223.4)}
    scr(nape, *R(90, 0.62), True)
    for a, mc in ((-90 - 40, 0.1), (-90 + 40, 0)):
        scr(face, *R(a, 0.36), not mc, mc)
    q = Shape()
    for z in span(0.26, 0.44, 3) + span(0.8, 0.98, 3):
        o, n = R(90, z)
        q.box(V(-0.3, -0.02, -0.02), V(0.3, 0.02, 0.022), 0.008, facing(o, Y))
    deco(nape, 'shell', q)
    deco(nape, 'cream', Shape().cyl(R(90, 0.62)[0] + Y * 0.0, 0.19, 0.03, axis=Y, seg=26, bev=0.008))
    # a smile, and a blush
    q, t = Shape(), Shape()
    arc = [(x, 0.29 + 0.5 * x * x) for x in span(-0.34, 0.34, 14)]
    sf = lambda x, z, d_: R(-90 + math.degrees(math.atan(x / HW)), z, d_)[0]  # noqa: E731
    q.tube([sf(x, z, 0.012) for x, z in arc], [0.03] + [0.042] * 13 + [0.03], seg=9)
    deco(face, 'screen', q)
    t.tube([sf(x, z, 0.04) for x, z in arc[1:-1]], [0.022] * 13, seg=7)
    deco(face, 'love', t)
    q = Shape()
    for s in (-1, 1):
        q.blob(sf(s * 0.33, 0.47, 0.0), (0.1, 0.016, 0.06), seg=14, rings=6)
    decal(deco(face, 'blush', q))
    # ----- the screen it looks out of: two hearts
    y, zc = -HD - 0.006, 0.82
    pts = [(0.62 * c, 0.255 * s) for c, s in (se(360 * i / 44, 4.4) for i in range(44))]
    f = Fine()
    f.px.box(V(-0.6, y - 0.14, zc - 0.25), V(0.6, y, zc + 0.25), 0)
    f.look(lambda q: q.prism([V(a, y + 0.03, zc + b) for a, b in pts], -Y * 0.16, 0.02))
    p = part('visor', 'screen', f)
    q = Shape()
    k = lambda r, d_: [V(a * r + math.copysign((r - 1) * 0.0, a), y + d_, zc + b * (1 + (r - 1) * 2.2)) for a, b in pts]  # noqa: E731
    looped(q, [k(0.96, 0.03), k(1.07, 0.03), k(1.07, -0.12), k(1.03, -0.155), k(0.96, -0.15)], True)
    deco(p, 'cream', q)
    q = Shape()
    for s in (-1, 1):
        K.heart(q, facing(V(s * 0.37, y - 0.128, zc + 0.01), -Y), 0.165, 0.024, 30)
    deco(p, 'love', q)
    boss(p, 'brass', V(0, y - 0.146, zc - 0.05), -Y, 0.14, 0.03)
    scr(p, V(0, y - 0.146, zc - 0.05), -Y, True)
    anchor(face, V(0, -HD, zc), -Y)
    # ----- the ears
    for s in (-1, 1):
        o = V(s * (HW + 0.005), 0, 0.64)
        f = Fine().cyl(o + X * s * 0.072, 0.27, 0.144, axis=X, seg=30, bev=0.02)
        p = part('ear', 'cream', f)
        q = Shape()
        for i in range(4):
            K.torus(q, o + X * s * (0.165 + 0.0 * i), 0.19 + 0.0 * i, 0.022, axis=X, seg=26, ring=6) if i == 0 else None
        q.cyl(o + X * s * 0.15, 0.15, 0.03, axis=X, seg=22, bev=0.006)
        deco(p, 'brass', q)
        anchor(cheek[s], V(s * HW, 0, 0.64), X * s)
        scr(p, o + X * s * 0.166, X * s, True)
    # ----- the lid, with its feelers, and the lamp of a good idea
    f = Fine()
    rows = ((0.86, HH1 + 0.007), (0.97, HH1 + 0.02), (0.98, HH1 + 0.06), (0.9, HH1 + 0.13), (0.74, HH1 + 0.2), (0.5, HH1 + 0.25), (0.3, HH1 + 0.27))
    f.look(lambda q: loft(q, [ol(k_, z, 48) for k_, z in rows]))
    loft(f.px, [ol(k_, z, 20) for k_, z in (rows[1], rows[2], rows[4], rows[6])])
    tp = part('lid', 'shell_b', f)
    q, r, w = Shape(), Shape(), Shape()
    for s in (-1, 1):
        o = V(s * 0.52, 0.05, HH1 + 0.17)
        q.cyl(o, 0.07, 0.08, seg=16, bev=0.01)
        r.tube([o + V(s * (0.05 * t + 0.03 * math.sin(t * 9)), 0.03 * math.cos(t * 9), 0.55 * t) for t in span(0, 1, 26)], [0.011] * 27, seg=5)
        K.heart(w, facing(o + V(s * 0.06, 0.02, 0.62), -Y), 0.1, 0.05)
    deco(tp, 'brass', q)
    deco(tp, 'steel', r)
    deco(tp, 'love', w)
    for sx, sy, mc in ((1, -1, 0), (-1, 1, 0), (-1, -1, 0.1)):
        scr(tp, *K.hit(tp, V(sx * 0.46, sy * 0.4, 3), -Z), not mc, mc)
    o = V(0, 0, HH1 + 0.27)
    f = Fine()
    f.px.cyl(o + Z * 0.282, 0.225, 0.55, seg=14)
    f.look(lambda q: K.turned(q, [(0, 0.007), (0.24, 0.007), (0.24, 0.05), (0.2, 0.08), (0.18, 0.17)] + [(0.185 if i % 2 else 0.16, 0.2 + 0.035 * i) for i in range(10)] + [(0.13, 0.555), (0, 0.555)], o, seg=26))
    p = part('idea', 'brass', f)
    deco(p, 'glass', K.turned(Shape(), [(0.1, 0.54), (0.13, 0.59), (0.21, 0.71), (0.225, 0.81), (0.18, 0.92), (0.09, 0.985), (0.0, 1.0)], o, seg=26))
    q = Shape().tube([o + V(-0.03, 0, 0.55), o + V(-0.06, 0, 0.72), o + V(-0.02, 0, 0.82), o + V(0, 0, 0.74), o + V(0.02, 0, 0.82), o + V(0.06, 0, 0.72), o + V(0.03, 0, 0.55)], [0.013] * 7, seg=5)
    deco(p, 'lamp', q)
    anchor(tp, o, Z)
    boss(p, 'steel', o + V(0, -0.24, 0.37), -Y, 0.15, 0.07)
    scr(p, o + V(0, -0.24, 0.37), -Y, True)
    # ----- onto the neck
    bpy.context.view_layer.update()
    for ob in [o for o in bpy.context.scene.objects if o not in before and o.parent is None]:
        ob.matrix_world = HM @ ob.matrix_world
    bpy.context.view_layer.update()
    a, b = V(0, CY, 5.987), HM @ V(0, 0, 0)
    n1 = HR @ Z
    f = Fine()
    m = 11
    f.look(lambda q: loft(q, [circ(a, Z, 0.33, 30)] + [circ(a.lerp(b, (i + 0.5) / m), Z.lerp(n1, (i + 0.5) / m), 0.34 if i % 2 else 0.27, 30) for i in range(m)] + [circ(b, n1, 0.33, 30)]))
    loft(f.px, [circ(a, Z, 0.31, 16), circ(b, n1, 0.31, 16)])
    p = part('neck', 'rubber', f)
    anchor(lid, V(0, CY, 5.98), Z)
    anchor(p, b, n1)
    # a bow tie, for the occasion
    o = V(0, CY - 0.36, 6.165)
    f = Fine()
    f.px.box(o + V(-0.4, -0.14, -0.155), o + V(0.4, 0.0, 0.155), 0)

    def bow(q):
        for s in (-1, 1):
            loft(q, [[o + V(s * x_, -0.07 + t * c, h * s_) for c, s_ in (se(360 * i / 20, 3) for i in range(20))] for x_, h, t in ((0.08, 0.07, 0.05), (0.2, 0.12, 0.065), (0.34, 0.17, 0.06), (0.42, 0.18, 0.04))])
    f.look(bow)
    p = part('bow_tie', 'tie', f)
    q = Shape()
    for s in (-1, 1):
        for x_, z_ in ((0.24, 0.03), (0.35, 0.09), (0.35, -0.07)):
            q.cyl(o + V(s * x_, -0.128, z_), 0.026, 0.012, axis=Y, seg=10)
    deco(p, 'tie_b', q)
    deco(p, 'tie', Shape().cyl(o - Y * 0.09, 0.15, 0.1, axis=Y, seg=20, bev=0.02))
    scr(p, o - Y * 0.142, -Y, True)


# ===================================================================== who is there =====================================================================
def beloved():
    """The samovar: on one wheel, with a pot of tea on her head."""
    x, y, t = -2.05, -2.0, 42
    # what carries her: one wheel, and the caddy with her tea
    g = at_(V(x, y, TZ), t)
    f = Fine()
    f.px.box(V(-0.2, -0.2, 0), V(0.2, 0.2, 0.42), 0, g)
    f.px.box(V(-0.47, -0.17, 0.05), V(-0.2, 0.17, 0.42), 0, g)
    f.look(lambda q: place([q.box(V(s * 0.1 - 0.02, -0.05, 0.14), V(s * 0.1 + 0.02, 0.05, 0.4), 0.008) for s in (-1, 1)] + [q.cyl(V(0, 0, 0.395), 0.17, 0.05, seg=20, bev=0.01), q.cyl(V(0, 0, 0.17), 0.03, 0.26, axis=X, seg=10)] and q, g))
    p = part('one_wheel', 'iron_b', f)
    deco(p, 'rubber', place(K.torus(Shape(), V(0, 0, 0.17), 0.125, 0.045, axis=X, seg=24, ring=9), g))
    q = Shape()
    K.spokes(q, V(0, 0, 0.17), X, 0.11, 8, 0.014, 0.014)
    deco(p, 'steel', place(q, g))
    r = g.to_3x3()
    anchor(boards_at(x, y), V(x, y, U1), Z)
    boss(p, 'brass', g @ V(-0.476, 0, 0.23), r @ -X, 0.15, 0.03)
    scr(p, g @ V(-0.48, 0, 0.23), r @ -X, True)
    deco(p, 'china_b', Shape().box(V(-0.47, -0.16, 0.06), V(-0.18, 0.16, 0.42), 0.02, g))
    deco(p, 'brass', Shape().box(V(-0.475, -0.165, 0.33), V(-0.175, 0.165, 0.35), 0.004, g).box(V(-0.475, -0.165, 0.1), V(-0.175, 0.165, 0.12), 0.004, g))
    c = V(x, y, TZ + 0.427)
    b, d = thing('samovar', 'samovar', c, (0.34, 0.34), 0.86, lambda q: K.turned(q, [(0, 0), (0.14, 0), (0.16, 0.05), (0.1, 0.1), (0.19, 0.17), (0.33, 0.34), (0.36, 0.5), (0.34, 0.66), (0.27, 0.76), (0.29, 0.8), (0.24, 0.86), (0, 0.86)], seg=36), p, turn=t, at=(0, 0.355, 0.5), n=Y)
    d('copper', lambda q: [K.torus(q, V(0, 0, z), rr, 0.014, seg=34, ring=6) for z, rr in ((0.35, 0.338), (0.67, 0.337))])
    d('steel', lambda q: q.cyl(V(0, 0.34, 0.5), 0.165, 0.05, axis=Y, seg=20, bev=0.01))
    d('white', lambda q: [q.blob(V(s * 0.12, -0.325, 0.57), (0.07, 0.04, 0.085), seg=14, rings=9) for s in (-1, 1)])
    d('black', lambda q: [q.blob(V(s * 0.12 + 0.012, -0.358, 0.59), (0.035, 0.018, 0.045), seg=10, rings=7) for s in (-1, 1)])
    d('blush', lambda q: [q.blob(V(s * 0.215, -0.265, 0.45), (0.06, 0.045, 0.035), seg=10, rings=6) for s in (-1, 1)], True)
    d('brass', lambda q: q.tube([V(0, -0.3, 0.4), V(0, -0.43, 0.4), V(0, -0.45, 0.34)], [0.034, 0.03, 0.026], seg=9).box(V(-0.06, -0.41, 0.43), V(0.06, -0.38, 0.45), 0.006).cyl(V(0, -0.395, 0.42), 0.012, 0.05, seg=6))
    d('iron_b', lambda q: [q.tube([V(s * 0.34, -0.02, 0.5), V(s * 0.46, -0.12, 0.4), V(s * (0.42 if s < 0 else 0.4), -0.28, 0.46 if s < 0 else 0.62)], [0.026, 0.026, 0.024], seg=7).blob(V(s * (0.42 if s < 0 else 0.4), -0.3, 0.47 if s < 0 else 0.64), (0.045,) * 3, seg=9, rings=6) for s in (-1, 1)])
    d('china', lambda q: K.turned(q, [(0, 0), (0.1, 0.0), (0.13, 0.02), (0.05, 0.02), (0.06, 0.04), (0.085, 0.11), (0.075, 0.11), (0, 0.07)], V(-0.42, -0.36, 0.5), seg=18))
    d('china_b', lambda q: K.sheet(q, [[V((0.355 + 0.02 * (j / 4) + 0.012 * math.sin(i * 2.1)) * math.sin(a), -(0.355 + 0.02 * (j / 4) + 0.012 * math.sin(i * 2.1)) * math.cos(a), 0.35 - 0.055 * j) for j in range(5)] for i, a in enumerate(span(1.15, -1.15, 30))], 0.012))
    tp, d = thing('teapot', 'china', c + Z * 0.867, (0.2, 0.2), 0.43, lambda q: K.turned(q, [(0, 0), (0.13, 0), (0.2, 0.06), (0.235, 0.15), (0.21, 0.25), (0.13, 0.31), (0, 0.33)], seg=30), b, turn=t, at=(0, 0, 0.43))
    d('china', lambda q: q.tube([V(0.18, 0, 0.1), V(0.3, 0, 0.15), V(0.34, 0, 0.27)], [0.05, 0.035, 0.028], seg=9).tube([V(-0.2, 0, 0.23), V(-0.32, 0, 0.25), V(-0.33, 0, 0.12), V(-0.2, 0, 0.07)], [0.022] * 4, seg=7))
    d('china_b', lambda q: [q.blob(V(0.232 * math.cos(a), 0.232 * math.sin(a), 0.15), (0.03,) * 3, seg=8, rings=5) for a in span(0, 2 * PI, 10)[:-1]] + [q.cyl(V(0, 0, 0.375), 0.16, 0.11, seg=22, bev=0.02)])


def people():
    # ----- the inventor: this is not in the drawing
    def lab(p, k):
        deco(p, 'coat', Shape().cyl(V(0, 0, 0.27) * k, 0.15 * k, 0.16 * k, seg=20, r2=0.118 * k))
        q = Shape()
        for s in (-1, 1):
            K.torus(q, V(s * 0.034, -0.078, 0.7) * k, 0.03 * k, 0.009 * k, axis=V(0, -1, 0.5), seg=14, ring=5)
        deco(p, 'brass', q)
        deco(p, 'plan', Shape().tube([V(0.2, -0.3, 0.33) * k, V(0.2, 0.02, 0.46) * k], [0.032 * k] * 2, seg=12))
    K.folk(B, 'inventor', 'coat', 'navy', V(0.75, -2.2, TZ), 158, 1.12, 'grey', 'bun', ((-0.12, -0.05, 0.74), (0.2, -0.12, 0.4)), lab)
    anchor(boards_at(0.75, -2.2), V(0.75, -2.2, U1))
    q = Shape()
    g = at_(V(0.08, -2.3, TZ + 0.004), 12)
    K.sheet(q, [[g @ V(-0.36 + 0.72 * i / 10, -0.24 + 0.48 * j / 4, 0.004 + 0.07 * max(0, abs(i / 5 - 1) - 0.72) ** 1.2) for j in range(5)] for i in range(11)], -0.004)
    b = boards_at(0.08, -2.3)
    decal(deco(b, 'plan', q))
    q = Shape()
    for s in [((-0.1, -0.16), (-0.1, 0.04), (0.1, 0.04), (0.1, -0.16), (-0.1, -0.16)), ((-0.06, 0.05), (-0.06, 0.17), (0.06, 0.17), (0.06, 0.05)), ((-0.1, 0.02), (-0.2, -0.1)), ((0.1, 0.02), (0.2, -0.1)), ((-0.24, -0.2), (0.24, -0.2))]:
        for a, c in zip(s, s[1:]):
            bar(q, g @ V(*a, 0.012), g @ V(*c, 0.012), 0.009, 0.004, side=Z.cross(g.to_3x3() @ V(c[0] - a[0], c[1] - a[1], 0)))
    decal(deco(b, 'white', q))
    # ----- the press
    x, y, t = 2.05, -1.72, 226
    p, d = stand('camera', 'oak_b', x, y, (0.2, 0.2), 1.3, lambda q: q.box(V(-0.16, -0.12, 0.92), V(0.16, 0.12, 1.2), 0.012), turn=t, at=(0, 0, 1.3))
    d('oak', lambda q: [bar(q, V(0, 0, 0.94), V(0.27 * math.cos(a), 0.27 * math.sin(a), 0), 0.035) for a in (0.5, 2.6, 4.71)])
    d('black', lambda q: loft(q, [[V((0.12 if i % 2 else 0.1) * c, -0.12 - 0.035 * i, 1.06 + (0.1 if i % 2 else 0.08) * s) for c, s in (se(360 * j / 16, 5) for j in range(16))] for i in range(5)], False))
    d('brass', lambda q: q.cyl(V(0, -0.31, 1.06), 0.075, 0.1, axis=Y, seg=20, bev=0.01).cyl(V(0, 0, 1.24), 0.16, 0.12, seg=20, bev=0.012))
    d('screen', lambda q: q.cyl(V(0, -0.362, 1.06), 0.055, 0.006, axis=Y, seg=18))

    def press(p, k):
        deco(p, 'coat_c', Shape().cyl(V(0, 0.0, 0.725) * k, 0.125 * k, 0.014 * k, seg=20).cyl(V(0, 0.0, 0.755) * k, 0.082 * k, 0.07 * k, seg=18, bev=0.01))
        deco(p, 'paper', Shape().box(V(0.05, -0.095, 0.735) * k, V(0.11, -0.085, 0.8) * k, 0))
        deco(p, 'steel', Shape().cyl(V(-0.21, -0.16, 0.7) * k, 0.1 * k, 0.03 * k, axis=V(0, -1, 0.1), seg=18, r2=0.075 * k).cyl(V(-0.21, -0.12, 0.58) * k, 0.02 * k, 0.22 * k, seg=8))
        deco(p, 'lamp', Shape().blob(V(-0.21, -0.19, 0.7) * k, (0.04 * k,) * 3, seg=10, rings=7))
    K.folk(B, 'photographer', 'coat_c', 'denim', V(2.75, -2.25, TZ), 226, 1.1, 'hair', 'short', ((-0.2, -0.13, 0.55), (0.12, -0.2, 0.44)), press)
    anchor(boards_at(2.75, -2.25), V(2.75, -2.25, U1))
    # ----- the apprentice, with the oilcan
    x, y = 2.2, 0.55

    def steps(q):
        for s in (-1, 1):
            bar(q, V(s * 0.25, -0.3, 0), V(s * 0.19, -0.04, 1.1), 0.04)
            bar(q, V(s * 0.25, 0.32, 0), V(s * 0.19, 0.08, 1.1), 0.035)
        for z in (0.22, 0.44, 0.66, 0.88):
            q.box(V(-0.23, -0.3 + 0.236 * z - 0.06, z - 0.016), V(0.23, -0.3 + 0.236 * z + 0.07, z + 0.016), 0.006)
        q.box(V(-0.24, -0.19, 1.08), V(0.24, 0.19, 1.13), 0.012)
    p, d = stand('steps', 'oak', x, y, (0.22, 0.22), 1.13, steps, turn=70, at=(0, -0.22, 0.6), n=-Y)
    d('steel', lambda q: q.cyl(V(0, -0.18, 0.6), 0.165, 0.09, axis=Y, seg=20, bev=0.012))
    c = V(x, y, TZ + 1.137)

    def oil(p, k):
        o = V(-0.19, -0.18, 0.66) * k
        deco(p, 'copper', Shape().cyl(o, 0.06 * k, 0.09 * k, seg=16, r2=0.035 * k).tube([o + V(0, 0, 0.04) * k, o + V(0, -0.06, 0.12) * k, o + V(0, -0.14, 0.18) * k], [0.02 * k, 0.012 * k, 0.006 * k], seg=7))
        deco(p, 'red', Shape().blob(V(0, 0.01, 0.69) * k, (0.092 * k, 0.088 * k, 0.05 * k), seg=14, rings=7).cyl(V(0, -0.08, 0.685) * k, 0.055 * k, 0.012 * k, seg=12))
        K.apron(B, p, 'denim', k)
    K.folk(B, 'apprentice', 'coat_b', 'navy', c, 60, 0.95, 'hair', 'tails', ((-0.18, -0.16, 0.6), (0.17, -0.1, 0.42)), oil)
    anchor(p, c - Z * 0.007, Z)


def furniture():
    # ----- the bench along the back, with the tools over it
    x, y = 2.2, 2.05
    p, d = stand('workbench', 'oak', x, y, (1.05, 0.36), 0.92, lambda q: q.box(V(-1.05, -0.36, 0.82), V(1.05, 0.36, 0.92), 0.015), at=False)
    d('bench', lambda q: [q.box(V(a - 0.05, b - 0.05, 0), V(a + 0.05, b + 0.05, 0.82), 0.006) for a in (-0.98, 0.98) for b in (-0.29, 0.29)] + [q.box(V(0.2, -0.33, 0.2), V(0.95, 0.33, 0.8), 0.01), q.box(V(-0.95, -0.3, 0.2), V(0.2, 0.3, 0.25), 0.005)])
    d('cream', lambda q: [q.box(V(0.25, -0.345, 0.24 + 0.19 * k), V(0.9, -0.32, 0.4 + 0.19 * k), 0.006) for k in range(3)])
    d('steel', lambda q: [q.box(V(0.48, -0.37, 0.31 + 0.19 * k), V(0.67, -0.34, 0.34 + 0.19 * k), 0.004) for k in range(3)])
    boss(p, 'steel', V(x + 1.062, y, TZ + 0.55), X)
    q = Shape().box(V(x + 0.96, y - 0.2, TZ + 0.35), V(x + 1.05, y + 0.2, TZ + 0.75), 0.01)
    deco(p, 'bench', q)
    scr(p, V(x + 1.062, y, TZ + 0.55), X, True)
    top = TZ + 0.927
    v, d = thing('vice', 'bench', V(x - 0.72, y - 0.12, top), (0.2, 0.22), 0.36, lambda q: q.box(V(-0.12, -0.02, 0), V(0.12, 0.2, 0.12), 0.015).box(V(-0.17, 0.02, 0.1), V(0.17, 0.12, 0.31), 0.012).box(V(-0.17, -0.14, 0.1), V(0.17, -0.06, 0.31), 0.012), p)
    d('steel', lambda q: q.cyl(V(0, -0.08, 0.17), 0.03, 0.4, axis=Y, seg=12).cyl(V(0, -0.27, 0.17), 0.013, 0.26, axis=X, seg=8).cyl(V(0, 0, 0.335), 0.158, 0.05, seg=20, bev=0.01))
    v, d = thing('spare_hand', 'cream', V(x - 0.1, y - 0.05, top), (0.2, 0.18), 0.84, lambda q: palm(q), p, turn=-20, at=(0.0, 0, 0.84))
    d('iron_b', lambda q: fingers(q, True))
    d('brass', lambda q: gear(q, V(0.0, 0, 0.8), Z, 0.17, 12, 0.07, 0.035))
    v, d = thing('valve_radio', 'oak_b', V(x + 0.62, y + 0.02, top), (0.33, 0.18), 0.42, lambda q: q.box(V(-0.33, -0.16, 0), V(0.33, 0.16, 0.42), 0.05), p)
    d('cloth', lambda q: q.box(V(-0.27, -0.172, 0.06), V(0.08, -0.15, 0.36), 0.01))
    d('lamp', lambda q: q.box(V(0.12, -0.172, 0.22), V(0.28, -0.15, 0.34), 0.006))
    d('brass', lambda q: [q.cyl(V(a, -0.18, 0.12), 0.03, 0.04, axis=Y, seg=12) for a in (0.15, 0.25)])
    # the board with the tools
    x0, x1, y = 0.98, 3.4, 2.6
    f = Fine()
    f.px.box(V(x0, y - 0.03, TZ), V(x1, y + 0.08, TZ + 2.35), 0)
    f.look(lambda q: q.box(V(x0, y, TZ + 1.0), V(x1, y + 0.05, TZ + 2.35), 0.01))
    p = part('tool_wall', 'cream_b', f)
    deco(p, 'oak_b', Shape().box(V(x0 - 0.0, y - 0.02, TZ), V(x0 + 0.09, y + 0.075, TZ + 2.38), 0.01).box(V(x1 - 0.09, y - 0.02, TZ), V(x1, y + 0.075, TZ + 2.38), 0.01).box(V(x0, y - 0.02, TZ + 2.3), V(x1, y + 0.075, TZ + 2.39), 0.01).box(V(x0, y - 0.02, TZ + 0.96), V(x1, y + 0.075, TZ + 1.04), 0.01))
    st, wd, rd = Shape(), Shape(), Shape()
    zt = TZ + 1.95
    for k in range(6):                            # spanners, large to small
        a, h = x0 + 0.24 + 0.15 * k, 0.52 - 0.055 * k
        st.box(V(a - 0.022, y - 0.025, zt - h), V(a + 0.022, y, zt), 0.004)
        for z_ in (zt, zt - h):
            K.torus(st, V(a, y - 0.012, z_), 0.04, 0.016, axis=Y, seg=12, ring=5)
    st.prism([V(x0 + 1.25, y - 0.02, zt + 0.12), V(x0 + 1.95, y - 0.02, zt + 0.12), V(x0 + 1.25, y - 0.02, zt - 0.1)], Y * 0.012)      # a saw
    K.torus(wd, V(x0 + 1.17, y - 0.02, zt + 0.02), 0.09, 0.03, axis=Y, seg=14, ring=6)
    wd.box(V(x0 + 1.35, y - 0.04, zt - 0.62), V(x0 + 1.4, y, zt - 0.2), 0.008)                                                       # a hammer
    st.box(V(x0 + 1.24, y - 0.06, zt - 0.24), V(x0 + 1.51, y, zt - 0.15), 0.01)
    for k in range(4):                            # screwdrivers, and there's a good reason for them
        a = x0 + 1.68 + 0.14 * k
        rd.cyl(V(a, y - 0.035, zt - 0.24), 0.034, 0.17, seg=10, bev=0.008)
        st.cyl(V(a, y - 0.035, zt - 0.44), 0.011, 0.26, seg=6)
    for m, q in (('steel', st), ('oak', wd), ('red', rd)):
        deco(p, m, q)
    q = Shape()
    for k, a in enumerate((x0 + 0.55, x1 - 0.55)):
        q.cyl(V(a, y + 0.07, TZ + 1.7), 0.18, 0.03, axis=Y, seg=20)
        scr(p, V(a, y + 0.086, TZ + 1.7), Y, not k, 0.2 * k)
    q.box(V(x0 + 0.1, y + 0.05, TZ + 1.6), V(x1 - 0.1, y + 0.07, TZ + 1.8), 0.006)
    deco(p, 'oak', q)
    # on the back what it had to become, and what it became
    fr = facing(V((x0 + x1) / 2, y + 0.052, TZ + 2.06), Y)
    deco(p, 'plan', Shape().box(V(-0.55, -0.2, 0), V(0.0, 0.2, 0.008), 0, fr).box(V(-0.95, -0.92, 0), V(-0.35, -0.5, 0.008), 0, fr))
    deco(p, 'paper', Shape().box(V(0.15, -0.2, 0), V(0.62, 0.2, 0.008), 0, fr).box(V(-0.15, -0.95, 0), V(0.2, -0.48, 0.008), 0, fr).box(V(0.35, -0.9, 0), V(0.9, -0.5, 0.008), 0, fr))
    q = Shape()
    gear(q, fr @ V(-0.38, 0.0, 0.01), Y, 0.1, 10, 0.006, 0.025)
    gear(q, fr @ V(-0.18, 0.04, 0.01), Y, 0.07, 8, 0.006, 0.02)
    for a, b in (((-0.85, -0.85), (-0.45, -0.85)), ((-0.8, -0.78), (-0.8, -0.58)), ((-0.8, -0.58), (-0.5, -0.58)), ((-0.5, -0.58), (-0.5, -0.78)), ((-0.5, -0.78), (-0.8, -0.78))):
        bar(q, fr @ V(*a, 0.012), fr @ V(*b, 0.012), 0.014, 0.004)
    decal(deco(p, 'white', q))
    decal(deco(p, 'love', K.heart(Shape(), fr @ Matrix.Translation(V(0.385, 0.0, 0.009)), 0.13, 0.006)))
    q = Shape()
    for a, b, c in ((-0.09, 0.14, -0.58), (-0.09, 0.1, -0.66), (-0.09, 0.14, -0.74), (-0.09, 0.02, -0.82), (0.42, 0.83, -0.6), (0.42, 0.75, -0.69), (0.42, 0.8, -0.78)):
        q.box(V(a, c - 0.01, 0.008), V(b, c + 0.01, 0.012), 0, fr)
    decal(deco(p, 'iron_b', q))
    # ----- the blackboard: the sum has been checked, twice
    x0, x1 = -3.38, -1.35
    f = Fine()
    f.px.box(V(x0, y - 0.03, TZ), V(x1, y + 0.08, TZ + 1.95), 0)
    f.look(lambda q: q.box(V(x0, y - 0.005, TZ + 0.75), V(x1, y + 0.05, TZ + 1.95), 0.01))
    p = part('blackboard', 'board', f)
    q = Shape()
    for a in (x0 + 0.05, x1 - 0.05):
        q.box(V(a - 0.05, y - 0.03, TZ), V(a + 0.05, y + 0.07, TZ + 2.0), 0.01)
    for z_ in (0.75, 1.95):
        q.box(V(x0, y - 0.03, TZ + z_ - 0.04), V(x1, y + 0.07, TZ + z_ + 0.04), 0.01)
    q.box(V(x0 + 0.1, y - 0.12, TZ + 0.77), V(x1 - 0.1, y, TZ + 0.8), 0.006)
    q.box(V(x0 + 0.1, y + 0.04, TZ + 1.15), V(x1 - 0.1, y + 0.068, TZ + 1.5), 0.006)
    deco(p, 'oak', q)
    fr = facing(V((x0 + x1) / 2, y - 0.007, TZ + 1.37), -Y)
    K.text(B, p, 'white', '1+1=', fr @ Matrix.Translation(V(-0.26, 0.2, 0)), 0.3, 0.006)
    decal(deco(p, 'love', K.heart(Shape(), fr @ Matrix.Translation(V(0.5, 0.2, 0)), 0.17, 0.01)))
    q = Shape()
    for k, w in enumerate((0.7, 0.9, 0.55)):
        q.box(V(-0.75, -0.2 - 0.11 * k, 0), V(-0.75 + w, -0.185 - 0.11 * k, 0.004), 0, fr)
    K.torus(q, fr @ V(0.5, -0.25, 0), 0.16, 0.008, axis=Y, seg=26, ring=4)
    decal(deco(p, 'white', q))
    for k, a in enumerate((x0 + 0.5, x1 - 0.5)):
        scr(p, V(a, y + 0.07, TZ + 1.32), Y, not k, 0.2 * k)
    fr = facing(V((x0 + x1) / 2, y + 0.052, TZ + 1.7), Y)
    q = Shape()
    for k in range(4):
        q.box(V(-0.62 + 0.36 * k, -0.13, 0), V(-0.36 + 0.36 * k, 0.17, 0.008), 0, fr)
    deco(p, 'paper', q)
    q = Shape()
    for k in range(4):                            # its portrait, year by year: one more thing each time
        o = fr @ Matrix.Translation(V(-0.49 + 0.36 * k, 0, 0.012))
        q.box(V(-0.05, -0.09, 0), V(0.05, 0.02, 0.004), 0, o).box(V(-0.035, 0.03, 0), V(0.035, 0.09, 0.004), 0, o)
        if k:
            q.box(V(-0.045, -0.125, 0), V(-0.015, -0.095, 0.004), 0, o).box(V(0.015, -0.125, 0), V(0.045, -0.095, 0.004), 0, o)
        if k > 1:
            q.box(V(-0.1, -0.02, 0), V(-0.055, 0.0, 0.004), 0, o).box(V(0.055, -0.02, 0), V(0.1, 0.0, 0.004), 0, o)
    decal(deco(p, 'plan', q))
    decal(deco(p, 'love', K.heart(Shape(), fr @ Matrix.Translation(V(0.59, -0.035, 0.018)), 0.035, 0.004)))
    # ----- on its pedestal the head that didn't make it, with a parrot
    x, y = -2.65, 1.55
    s, d = stand('pedestal', 'oak_b', x, y, (0.3, 0.3), 0.75, lambda q: q.box(V(-0.3, -0.3, 0.68), V(0.3, 0.3, 0.75), 0.012).box(V(-0.24, -0.24, 0.1), V(0.24, 0.24, 0.68), 0.01).box(V(-0.3, -0.3, 0), V(0.3, 0.3, 0.1), 0.012), at=False)
    boss(s, 'brass', V(x - 0.25, y, TZ + 0.38), -X, 0.16)
    scr(s, V(x - 0.302, y, TZ + 0.38), -X, True)
    deco(s, 'oak_b', Shape().cyl(V(x - 0.265, y, TZ + 0.38), 0.17, 0.07, axis=X, seg=20))
    o = V(x, y, TZ + 0.757)
    t = 30
    h, d = thing('first_head', 'yellow', o, (0.36, 0.3), 0.6, lambda q: q.box(V(-0.36, -0.3, 0.04), V(0.36, 0.3, 0.6), 0.09), s, turn=t, at=(0, 0.302, 0.32), n=Y, more=())
    d('iron', lambda q: q.cyl(V(0, 0, 0.02), 0.2, 0.05, seg=20).cyl(V(0.38, 0, 0.32), 0.1, 0.08, axis=X, seg=16).cyl(V(-0.38, 0, 0.32), 0.1, 0.08, axis=X, seg=16))
    d('white', lambda q: [q.cyl(V(s_ * 0.16, -0.31, 0.4), 0.11, 0.03, axis=Y, seg=20) for s_ in (-1, 1)])
    d('screen', lambda q: [q.cyl(V(s_ * 0.16 + 0.03, -0.328, 0.36), 0.045, 0.01, axis=Y, seg=14) for s_ in (-1, 1)] + [q.tube([V(-0.14, -0.305, 0.15), V(0.0, -0.31, 0.2), V(0.14, -0.305, 0.15)], [0.018] * 3, seg=6)])
    c = o + Z * 0.607
    p, d = thing('parrot', 'parrot', c, (0.17, 0.17), 0.57, lambda q: K.blend(q, [(V(0, 0.02, 0.2), (0.1, 0.105, 0.16)), (V(0, -0.03, 0.4), (0.09, 0.09, 0.09)), (V(0, 0.12, 0.05), (0.05, 0.05, 0.12))], 0.03).tube([V(0, 0.1, 0.1), V(0, 0.22, -0.1), V(0, 0.27, -0.3)], [0.045, 0.035, 0.012], seg=7), h, turn=50, at=(0, -0.02, 0.57))
    d('parrot_b', lambda q: [q.blob(V(s_ * 0.1, 0.05, 0.2), (0.03, 0.09, 0.14), seg=10, rings=7) for s_ in (-1, 1)])
    d('navy', lambda q: q.cyl(V(0, -0.02, 0.535), 0.16, 0.06, seg=22, bev=0.015).cyl(V(0, -0.1, 0.475), 0.075, 0.012, seg=16))    # the captain's cap
    d('brass', lambda q: q.cyl(V(0, -0.03, 0.49), 0.1, 0.04, seg=20))
    d('white', lambda q: [q.blob(V(s_ * 0.055, -0.085, 0.42), (0.035, 0.025, 0.035), seg=9, rings=6) for s_ in (-1, 1)])
    d('black', lambda q: [q.blob(V(s_ * 0.065, -0.105, 0.425), (0.013,) * 3, seg=6, rings=5) for s_ in (-1, 1)] + [q.blob(V(0, -0.125, 0.385), (0.03, 0.045, 0.045), seg=9, rings=6)] + [q.box(V(s_ * 0.05 - 0.02, -0.08, 0), V(s_ * 0.05 + 0.02, 0.03, 0.03), 0.005) for s_ in (-1, 1)])
    # ----- a box of hands, an oil drum, a stool with a cup
    p, d = stand('box_of_hands', 'oak', -2.75, 0.25, (0.36, 0.3), 0.5, lambda q: [q.box(V(-0.36, -0.28, 0.02), V(0.36, 0.28, 0.06), 0)] + [q.box(V(-0.36, b - 0.015, 0.03 + 0.14 * k), V(0.36, b + 0.015, 0.155 + 0.14 * k), 0.006) for b in (-0.27, 0.27) for k in range(3)] + [q.box(V(a - 0.015, -0.28, 0.03 + 0.14 * k), V(a + 0.015, 0.28, 0.155 + 0.14 * k), 0.006) for a in (-0.35, 0.35) for k in range(3)], turn=70, at=(0, 0.3, 0.31), n=Y)
    d('oak_b', lambda q: q.cyl(V(0, 0.28, 0.31), 0.165, 0.036, axis=Y, seg=20, bev=0.006))
    d('cream_b', lambda q: [place_into(q, palm, Matrix.Translation(V(-0.2 + 0.2 * k, 0.02 * k, 0.3)) @ Matrix.Rotation(0.5 * (k - 1), 4, 'Y') @ Matrix.Scale(0.62, 4)) for k in range(3)])
    d('iron_b', lambda q: [place_into(q, lambda r: fingers(r, True), Matrix.Translation(V(-0.2 + 0.2 * k, 0.02 * k, 0.3)) @ Matrix.Rotation(0.5 * (k - 1), 4, 'Y') @ Matrix.Scale(0.62, 4)) for k in range(3)])
    p, d = stand('oil_drum', 'red', -2.95, -0.75, (0.26, 0.26), 0.72, lambda q: K.turned(q, [(0, 0), (0.27, 0), (0.28, 0.02), (0.27, 0.05), (0.27, 0.23), (0.285, 0.25), (0.27, 0.27), (0.27, 0.46), (0.285, 0.48), (0.27, 0.5), (0.27, 0.68), (0.28, 0.72), (0.25, 0.71), (0, 0.71)], seg=30))
    d('cream', lambda q: q.box(V(-0.12, -0.279, 0.29), V(0.12, -0.25, 0.44), 0.004), True)
    d('iron', lambda q: q.cyl(V(0.13, 0.13, 0.725), 0.05, 0.03, seg=14))
    p, d = stand('stool', 'oak', 0.45, 2.2, (0.24, 0.24), 0.55, lambda q: q.cyl(V(0, 0, 0.52), 0.25, 0.06, seg=26, bev=0.012), at=(0, 0, 0.55))
    d('bench', lambda q: [bar(q, V(0.12 * math.cos(a), 0.12 * math.sin(a), 0.5), V(0.24 * math.cos(a), 0.24 * math.sin(a), 0), 0.04) for a in (0.4, 1.97, 3.54, 5.11)] + [K.torus(q, V(0, 0, 0.2), 0.195, 0.012, seg=24, ring=5)])
    p, d = stand('battery', 'bench', -0.75, 2.2, (0.3, 0.2), 0.48, lambda q: q.box(V(-0.3, -0.2, 0), V(0.3, 0.2, 0.42), 0.02), at=(0, 0, 0.48))
    d('brass', lambda q: [q.cyl(V(a, -0.08, 0.45), 0.04, 0.08, seg=12) for a in (-0.23, 0.23)] + [q.cyl(V(0, 0, 0.45), 0.16, 0.06, seg=20, bev=0.01)])
    d('red', lambda q: q.tube([V(0.23, -0.08, 0.48), V(0.3, -0.2, 0.6), V(0.5, -0.4, 0.3), V(0.55, -0.55, 0.05)], [0.022] * 4, seg=6))
    d('hazard', lambda q: q.prism([V(-0.02, -0.206, 0.34), V(-0.09, -0.206, 0.19), V(-0.01, -0.206, 0.21), V(-0.03, -0.206, 0.08), V(0.08, -0.206, 0.25), V(0.01, -0.206, 0.24)], Y * 0.01), True)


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


# ===================================================================== in the cellar =====================================================================
def arch(host, o, ex, hole):
    """Dressed stones round the mouth of a vault."""
    u0, u1, v0, v1 = hole
    um, vm, hu, hv = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2
    n = ex.cross(Z)
    at = lambda t, k: o + ex * (um + (hu + k) * math.copysign(abs(math.cos(t)) ** (2 / 3), math.cos(t))) + Z * (vm + (hv + k) * math.copysign(abs(math.sin(t)) ** (2 / 3), math.sin(t)))  # noqa: E731
    q = Shape()
    ts = span(0, 2 * PI, 200)
    ps = [at(t, 0.0) for t in ts]
    L = [0.0]
    for a, b in zip(ps, ps[1:]):
        L.append(L[-1] + (b - a).length)
    m = round(L[-1] / 0.2)
    find = lambda s: ts[min(range(len(L)), key=lambda i: abs(L[i] - s))]  # noqa: E731
    for k in range(m):
        a, b = find(L[-1] * k / m + 0.008), find(L[-1] * (k + 1) / m - 0.008)
        c = (a + b) / 2
        q.prism([at(a, 0.005), at(c, 0.005), at(b, 0.005), at(b, 0.075), at(c, 0.075), at(a, 0.075)], n * 0.022)
    deco(host, 'stone', q)


def den(s, name, m, c, hx, z, look, turn=0.0):
    """Someone in a vault, drawn around c. The screw is in front, z high; the hidden one is at the back, out of its way."""
    c2 = at_(c, turn) @ V(0, 0.12, 0)
    back = Matrix.Translation(V(0, -0.12, 0))
    p, d = thing(name, m, c2, (hx, 0.302), 0.52, lambda q: place_into(q, look, back), None, turn=turn, at=(0, -0.305, z), n=-Y)
    anchor(s, at_(c2, turn) @ V(0, 0.12, 0) - Z * 0.007, Z)
    return lambda m2, fn, paint=False: d(m2, lambda q: place_into(q, fn, back), paint)


def cellar():
    # ----- the earlier models, on their shelf
    s, _ = CELLAR[0, 0]
    arch(s, V(FX0, FY0, 0), X, MODELS)
    x0 = FX0 + MODELS[0]
    zf = MODELS[2] + 0.007
    y = FY0 + 0.24
    d = den(s, 'model_one', 'copper', V(x0 + 0.42, y, zf), 0.18, 0.25, lambda q: q.box(V(-0.13, -0.1, 0.13), V(0.13, 0.1, 0.35), 0.02).box(V(-0.11, -0.09, 0.4), V(0.11, 0.09, 0.56), 0.02), 12)
    d('iron', lambda q: [q.box(V(a - 0.06, -0.13, 0.0), V(a + 0.06, 0.12, 0.13), 0.01) for a in (-0.11, 0.11)] + [q.cyl(V(0, 0, 0.38), 0.03, 0.06, seg=8)])
    d('brass', lambda q: q.cyl(V(0, -0.14, 0.25), 0.145, 0.08, axis=Y, seg=20, bev=0.01).cyl(V(0, 0, 0.59), 0.012, 0.08, seg=6).blob(V(0, 0, 0.63), (0.025,) * 3, seg=8, rings=5))
    d('lamp', lambda q: [q.blob(V(a, -0.09, 0.49), (0.028,) * 3, seg=8, rings=5) for a in (-0.05, 0.05)])
    d = den(s, 'model_two', 'bench', V(x0 + 1.08, y, zf), 0.2, 0.24, lambda q: q.cyl(V(0, 0, 0.25), 0.17, 0.3, seg=20, bev=0.03))
    d('red', lambda q: q.lathe([(0.17, 0.5), (0.13, 0.58), (0.02, 0.62)], seg=20))
    d('cream', lambda q: q.cyl(V(0, 0, 0.45), 0.13, 0.1, seg=20))
    d('black', lambda q: [q.cyl(V(a, -0.125, 0.455), 0.022, 0.02, axis=Y, seg=10) for a in (-0.05, 0.05)])
    d('rubber', lambda q: [q.box(V(a - 0.03, -0.09, 0), V(a + 0.03, 0.09, 0.18), 0.008) for a in (-0.18, 0.18)])     # square wheels
    d('steel', lambda q: q.cyl(V(0, -0.155, 0.24), 0.145, 0.06, axis=Y, seg=20, bev=0.01).tube([V(-0.16, 0, 0.3), V(-0.26, -0.05, 0.36), V(-0.28, -0.08, 0.46)], [0.014] * 3, seg=6).tube([V(0.16, 0, 0.3), V(0.26, -0.05, 0.24), V(0.27, -0.09, 0.14)], [0.014] * 3, seg=6))
    d = den(s, 'model_three', 'cream', V(x0 + 1.76, y, zf), 0.2, 0.2, lambda q: q.blob(V(0, 0.02, 0.22), (0.2, 0.17, 0.18), seg=22, rings=12), -8)
    d('iron', lambda q: [q.tube([V(0.12 * a, 0, 0.1), V(0.24 * a, 0.02 * b, 0.12), V(0.27 * a, 0.08 * b, 0.0)], [0.014] * 3, seg=5) for a in (-1, 1) for b in (-1, 1)] + [q.cyl(V(0, -0.15, 0.2), 0.145, 0.07, axis=Y, seg=20, bev=0.01)])
    d('love', lambda q: q.blob(V(0, -0.02, 0.41), (0.05, 0.045, 0.05), seg=12, rings=8))
    # ----- the mice have a project of their own: made of cheese
    s, _ = CELLAR[1, 0]
    arch(s, V(SX + e_, FY0, 0), X, MICE)
    x0 = SX + e_ + MICE[0]
    zf = MICE[2] + 0.007
    d = den(s, 'cheese_robot', 'cheese', V(x0 + 1.1, y, zf), 0.18, 0.2, lambda q: q.box(V(-0.14, -0.1, 0.1), V(0.14, 0.1, 0.32), 0.012).prism([V(-0.13, -0.1, 0.34), V(0.13, -0.1, 0.34), V(0.0, -0.1, 0.53)], Y * 0.18, 0.01).box(V(-0.12, -0.12, 0), V(-0.03, 0.09, 0.1), 0.01).box(V(0.03, -0.12, 0), V(0.12, 0.09, 0.1), 0.01).box(V(-0.23, -0.05, 0.2), V(-0.15, 0.04, 0.29), 0.01).box(V(0.15, -0.05, 0.2), V(0.23, 0.04, 0.29), 0.01))
    d('floor_b', lambda q: [q.cyl(V(a, -0.101, c), r, 0.006, axis=Y, seg=10) for a, c, r in ((-0.04, 0.4, 0.022), (0.045, 0.4, 0.022), (0.0, 0.47, 0.013))], True)
    d('red', lambda q: q.cyl(V(0, -0.14, 0.2), 0.14, 0.09, axis=Y, seg=20, bev=0.012))

    def mouse(q):
        K.blend(q, [(V(0, 0.02, 0.12), (0.1, 0.1, 0.12)), (V(0, -0.02, 0.33), (0.082, 0.08, 0.072)), (V(0, 0.0, 0.23), (0.06, 0.06, 0.07)), (V(0, -0.1, 0.31), (0.034, 0.05, 0.03))], 0.025)
        q.tube([V(0, 0.1, 0.04), V(0.14, 0.12, 0.03), V(0.22, 0.02, 0.08)], [0.014, 0.011, 0.005], seg=5)
    for x, t, m in ((x0 + 0.42, 14, 'coat_b'), (x0 + 1.78, -14, 'tie')):
        d = den(s, 'mouse', 'mouse', V(x, y, zf), 0.18, 0.165, mouse, t)
        d(m, lambda q: q.cyl(V(0, -0.11, 0.165), 0.135, 0.09, axis=Y, seg=20, bev=0.012))
        d('pink', lambda q: [q.cyl(V(s_ * 0.075, -0.0, 0.405), 0.05, 0.014, axis=Y, seg=14) for s_ in (-1, 1)] + [q.blob(V(0, -0.152, 0.315), (0.015,) * 3, seg=6, rings=4)])
        d('black', lambda q: [q.blob(V(s_ * 0.036, -0.085, 0.355), (0.013,) * 3, seg=6, rings=4) for s_ in (-1, 1)])
    # ----- model nought has retired
    s, _ = CELLAR[1, 1]
    arch(s, V(FX1, SY + e_, 0), Y, RETIRED)
    ym = SY + e_ + (RETIRED[0] + RETIRED[1]) / 2
    zf = RETIRED[2] + 0.007
    d = den(s, 'pensioner', 'cloth', V(FX1 - 0.27, ym - 0.25, zf), 0.3, 0.175, lambda q: q.box(V(-0.28, -0.14, 0.03), V(0.28, 0.3, 0.2), 0.04).box(V(-0.27, 0.18, 0.1), V(0.27, 0.32, 0.56), 0.05).box(V(-0.3, -0.14, 0.1), V(-0.19, 0.24, 0.31), 0.04).box(V(0.19, -0.14, 0.1), V(0.3, 0.24, 0.31), 0.04), 90)
    d('steel', lambda q: q.box(V(-0.13, 0.03, 0.2), V(0.13, 0.17, 0.38), 0.02).box(V(-0.11, 0.0, 0.41), V(0.11, 0.15, 0.56), 0.025))
    d('cloth_b', lambda q: q.box(V(-0.16, -0.17, 0.02), V(0.16, 0.06, 0.25), 0.03).cyl(V(0, -0.16, 0.175), 0.145, 0.06, axis=Y, seg=20, bev=0.012))
    d('lamp', lambda q: [q.box(V(a - 0.026, -0.008, 0.485), V(a + 0.026, 0.004, 0.505), 0) for a in (-0.05, 0.05)])
    d('iron', lambda q: q.box(V(-0.022, -0.02, 0.44), V(0.022, 0.0, 0.455), 0).tube([V(0.02, -0.02, 0.448), V(0.04, -0.09, 0.44), V(0.04, -0.1, 0.47)], [0.012, 0.012, 0.02], seg=6))
    d = den(s, 'floor_lamp', 'brass', V(FX1 - 0.27, ym + 0.42, zf), 0.17, 0.2, lambda q: q.cyl(V(0, 0, 0.015), 0.12, 0.03, seg=18).cyl(V(0, 0, 0.2), 0.015, 0.4, seg=8), 90)
    d('lamp', lambda q: q.lathe([(0.17, 0.38), (0.1, 0.54)], seg=20))
    d('brass', lambda q: q.cyl(V(0, -0.1, 0.2), 0.15, 0.13, axis=Y, seg=20, bev=0.012))



def escaped():
    """The door has been open for a while."""
    for (p, o, n), a, m, k in (((SHOULDERS, V(-0.62, CY - 0.4, 7), -Z), -20, 'wing_b', 0.2), ((RADIO, V(2.62, 1.98, 5), -Z), 60, 'wing', 0.17), ((STOOL, V(0.4, 2.16, 4), -Z), 170, 'wing_c', 0.18), ((HEAD1, V(-2.88, 1.5, 5), -Z), 60, 'wing', 0.15), ((CRATE, V(1.9, -1.72, 4), -Z), 30, 'wing_b', 0.14)):
        o, _ = K.hit(p, o, n)
        g = at_(o + Z * 0.03, a) @ Matrix.Rotation(0.4, 4, 'X')
        deco(p, m, butterfly(Shape(), g, k))


TABLE = workshop()
HIPS = pelvis([leg(s_, TABLE) for s_ in (-1, 1)])
SIDE, LID = body(HIPS)
arms(SIDE)
head(LID)
beloved()
people()
furniture()
cellar()
SHOULDERS, RADIO, STOOL, HEAD1, CRATE = (next(o for o in bpy.context.scene.objects if o.name == n) for n in ('shoulders', 'valve_radio', 'stool', 'first_head', 'camera'))
escaped()
B.join()
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.3, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20)
B.save(ROOT, 'robot')
