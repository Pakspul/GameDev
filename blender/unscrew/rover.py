"""The rover for Unscrew's realism mode. It takes the place of the 3D view's rover (genRover): a Mars rover that finds nothing, because the
Martians would rather not be found. They hold a painted desert in front of its camera, and live under the ground it drills into.

Nothing is static: the crust and the soil under it come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/rover.blend and exports games/unscrew/real/rover.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/rover.py   (docs/UNSCREW-BLENDER.md)

The rover itself is drawn driving to +x with its middle at the origin, and then turned and put in its place (settle()); what stands around it
comes after that and uses W() for a spot next to the rover.

No deadlocks, because every screw points up, outwards, or down where nothing is below it (so none in the rover's belly):
  * hubcap > wheel > rocker arm > side panel; drill > forearm > upper arm > shoulder > front panel; generator > back panel;
  * mast, dish and washing > deck plates > the tops of the panels and what's inside > belly;
  * what stands on the ground points up or outwards; then crust > soil.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, decal, place, at_, facing, span, soft  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(2031)
PI = math.pi


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'sand': ('#d9764a', 0.95), 'sand_b': ('#c4623a', 0.95), 'sand_c': ('#eb9a6a', 0.95), 'soil': ('#a8512f', 0.95), 'soil_b': ('#8f4227', 0.95), 'soil_c': ('#c0683f', 0.95), 'rock': ('#8c5a48', 0.9), 'rock_b': ('#b98468', 0.9),
    'body': ('#f6f3ec', 0.4), 'deck': ('#e4e6e6', 0.45), 'foil': ('#ffd56c', 0.34, 0.28), 'wheel': ('#aeb6bf', 0.4, 0.5), 'tread': ('#6d7580', 0.5, 0.45), 'strut': ('#4b535f', 0.5, 0.3), 'accent': ('#e0533a', 0.45), 'steel': ('#ccd3d8', 0.25, 0.7), 'iron': ('#565d68', 0.45, 0.45),
    'eye': ('#2c6fb0', 0.08, 0.1), 'lens': ('#1d2430', 0.1, 0.2), 'glow': ('#ff9a4a', 0.5, 0, 0.9), 'lamp': ('#fff0b8', 0.4, 0, 1.0), 'screen': ('#8fe0d0', 0.4, 0, 0.7), 'cable': ('#d8432f', 0.6), 'copper': ('#c9784a', 0.3, 0.6),
    'mars': ('#8ccc4a', 0.42), 'mars_b': ('#45b79c', 0.42), 'mars_c': ('#d4ee9a', 0.5), 'white': ('#fffdf7', 0.45), 'black': ('#221f24', 0.35), 'tongue': ('#e8706a', 0.5),
    'clamp': ('#f7c531', 0.4), 'cloth': ('#3f83b8', 0.9), 'cloth_b': ('#f0a63c', 0.9), 'red': ('#d8402f', 0.45), 'paper': ('#fbf6ea', 0.85), 'wood': ('#d0a066', 0.8), 'wood_b': ('#9a6c3f', 0.85), 'canvas': ('#ead9b8', 0.9),
    'sky': ('#f2c79a', 0.9, 0, 0.35), 'dune': ('#d07a4c', 0.9, 0, 0.35), 'dune_b': ('#b75f38', 0.9, 0, 0.35), 'chute': ('#f08a3c', 0.85), 'hen': ('#fffaf0', 0.7), 'egg': ('#f3d9b8', 0.5), 'straw': ('#e6c56a', 0.9), 'leaf': ('#6fae4a', 0.7), 'petal': ('#f27ea6', 0.6),
    'soup': ('#b8d84a', 0.3), 'saucer': ('#c9cfe0', 0.22, 0.6), 'glass': ('#bfeaf0', 0.05, 0.1, 0, 0.3), 'pet': ('#9a7fd0', 0.5),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    k.setdefault('gap', 0.007)
    return K.thing(B, *a, **k)


# ===================================================================== the plan =====================================================================
e_ = 0.004
GX, GY = 4.2, 3.4
G0, G1, U0, T = 0.25, 1.17, 1.177, 1.34            # soil, and the crust on it
TZ = T + 0.007                                    # what stands on the ground
SOIL, CRUST = {}, {}
LIVING, KITCHEN, GARAGE, MUSEUM = (0.45, 3.65, 0.34, 1.03), (0.45, 3.65, 0.34, 1.03), (0.4, 2.9, 0.34, 1.03), (0.45, 3.6, 0.34, 1.03)     # burrows: along the face, and in height
HERE = at_((-0.2, 0.3, 0), -25)                   # where the rover stands
# the rover: wheels, body, deck
WR, WW, WZ = 0.62, 0.5, TZ + 0.62
AX = (1.75, 0.0, -1.7)
Y0, Y1, Y2, Y3 = 1.12, 1.28, 1.287, 1.787          # the rocker arms and the wheels, seen from the middle
X0, X1, BZ, WT = -1.65, 1.35, 2.25, 3.2            # the body: back, front, bottom, top of the walls
D0, D1 = 3.207, 3.36                              # the deck
DZ = D1 + 0.007
BUSY = []                                         # (x, y, r): no loose stones here


def W(x, y, z=0.0):
    """A spot next to the rover, in the world."""
    return HERE @ V(x, y, z)


def E(a):
    return V(math.cos(a), math.sin(a), 0)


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



# ===================================================================== the Martians =====================================================================
HANDS = ((-0.24, -0.12, 0.2), (0.24, -0.12, 0.2))
SKIN = [(0.0, 0.03), (0.1, 0.03), (0.15, 0.075), (0.168, 0.16), (0.158, 0.26), (0.138, 0.36), (0.12, 0.44), (0.085, 0.505), (0.04, 0.533), (0.0, 0.54)]


def ears(q, s):
    q.tube([V(s * 0.07, 0, 0.49), V(s * 0.12, -0.01, 0.58), V(s * 0.17, -0.03, 0.63)], [0.016, 0.013, 0.011], seg=5).blob(V(s * 0.178, -0.033, 0.638), (0.032,) * 3, seg=8, rings=6)


def martian_body(q, hands=HANDS, legs=True):
    """A pear with two feelers, two arms and two flat feet, looking to -y: 0.54 high."""
    q.lathe(SKIN, seg=18)
    for s, h in zip((-1, 1), hands):
        ears(q, s)
        h = V(*h)
        o = V(s * 0.13, -0.01, 0.29)
        q.tube([o, (o + h) / 2 + V(s * 0.035, 0.015, -0.025), h], [0.028, 0.024, 0.021], seg=6).blob(h, (0.033,) * 3, seg=7, rings=5)
        if legs:
            q.blob(V(s * 0.08, -0.045, 0.022), (0.06, 0.09, 0.024), seg=9, rings=5)


def martian_face(d, eyes=1, mouth='smile', lid=None):
    """eyes: one big one, two on the feelers' side, or three in a row. lid: material of a half-shut eyelid."""
    at = {1: ((0, 0.37, 0.092),), 2: ((-0.062, 0.385, 0.062), (0.062, 0.385, 0.062)), 3: ((-0.082, 0.365, 0.046), (0, 0.4, 0.056), (0.082, 0.365, 0.046))}[eyes]
    y = lambda x, z: -math.sqrt(max(0.0, 0.135 ** 2 - x * x))  # noqa: E731
    d('white', lambda q: [q.blob(V(x, y(x, z) + 0.012, z), (r, r * 0.6, r), seg=12, rings=8) for x, z, r in at])
    d('black', lambda q: [q.blob(V(x * 0.9, y(x, z) + 0.012 - r * 0.52, z - r * 0.05), (r * 0.46, r * 0.16, r * 0.52), seg=8, rings=6) for x, z, r in at])
    if lid:
        d(lid, lambda q: [q.blob(V(x, y(x, z) + 0.01, z + r * 0.5), (r * 1.08, r * 0.7, r * 0.66), seg=10, rings=6) for x, z, r in at])
    zm = 0.262
    if mouth == 'smile':
        d('black', lambda q: q.tube([V(-0.05, -0.147, zm), V(0, -0.162, zm - 0.022), V(0.05, -0.147, zm)], [0.007] * 3, seg=4))
    elif mouth == 'o':
        d('black', lambda q: q.blob(V(0, -0.148, zm - 0.01), (0.024, 0.014, 0.03), seg=8, rings=6))
    elif mouth == 'angry':
        d('black', lambda q: q.blob(V(0, -0.147, zm - 0.012), (0.06, 0.016, 0.034), seg=10, rings=6))
        d('white', lambda q: q.box(V(-0.036, -0.166, zm - 0.004), V(0.036, -0.15, zm + 0.01), 0.002))
        d('black', lambda q: [bar(q, V(s * 0.095, -0.15, 0.49), V(s * 0.02, -0.165, 0.455), 0.016, 0.02) for s in (-1, 1)])
    elif mouth == 'flat':
        d('black', lambda q: q.tube([V(-0.04, -0.152, zm - 0.01), V(0.04, -0.152, zm - 0.01)], [0.007] * 2, seg=4))


TOP = {None: 0.54, 'cap': 0.6, 'chef': 0.7, 'beret': 0.585, 'helmet': 0.6, 'hair': 0.575, 'bow': 0.54}


def hat(d, kind, m='red'):
    if kind == 'cap':
        d(m, lambda q: q.lathe([(0.112, 0.47), (0.118, 0.52), (0.09, 0.585), (0.0, 0.6)], seg=14).box(V(-0.075, -0.21, 0.47), V(0.075, -0.09, 0.487), 0.006))
    elif kind == 'chef':
        d('white', lambda q: q.cyl(V(0, 0, 0.54), 0.092, 0.11, seg=14).blob(V(0, 0, 0.64), (0.14, 0.14, 0.062), seg=14, rings=7))
    elif kind == 'beret':
        d(m, lambda q: q.blob(V(0.02, 0, 0.53), (0.15, 0.14, 0.055), seg=14, rings=7))
    elif kind == 'helmet':
        d(m, lambda q: q.lathe([(0.15, 0.462), (0.15, 0.474), (0.12, 0.48), (0.11, 0.55), (0.06, 0.595), (0.0, 0.6)], seg=16))
    elif kind == 'hair':
        d(m, lambda q: [q.blob(V(0.07 * math.cos(a), 0.02 + 0.07 * math.sin(a), 0.5), (0.055,) * 3, seg=8, rings=6) for a in span(0, 2 * PI, 6)[:-1]] + [q.blob(V(0, 0.02, 0.535), (0.055, 0.055, 0.045), seg=8, rings=6)])


def martian(name, c, turn=0.0, m='mars', eyes=1, mouth='smile', kind=None, hm='red', hands=HANDS, host=None, mc=0.0, size=1.0, extra=None, lid=None, top=None, legs=True, spots=True):
    """A Martian as a part, with its screw on top of its head or hat (or at top, if something is on it)."""
    k = Matrix.Scale(size, 4)
    H = (top or TOP[kind]) * size
    p, d0 = thing(name, m, c, (0.168, 0.168), H, lambda q: place_into(q, lambda s: martian_body(s, hands, legs), k), host, turn, mc)
    d = lambda m2, fn, paint=False: d0(m2, lambda q: place_into(q, fn, k), paint)  # noqa: E731
    dress(d, eyes, mouth, kind, hm, lid, spots, extra)
    BUSY.append((c[0], c[1], 0.32))
    return p, d


def dress(d, eyes, mouth, kind, hm, lid, spots, extra):
    martian_face(d, eyes, mouth, lid)
    hat(d, kind, hm)
    if spots:
        d('mars_c', lambda q: [q.blob(V(math.sin(a) * r, math.cos(a) * r, z), (0.03, 0.03, 0.026), seg=7, rings=5) for a, r, z in ((0.5, 0.15, 0.2), (-0.7, 0.14, 0.27), (0.1, 0.125, 0.36), (1.25, 0.147, 0.28), (-1.4, 0.15, 0.17))])
    if extra:
        extra(d)


# ===================================================================== the rover =====================================================================
def crinkle(f, fr, w, h, th, step=0.17, amp=0.034, seed=0.0):
    """A panel wrapped in foil: a plate w wide and h high around fr's origin (z out), creased all over."""
    na, nb = max(2, round(w / step)), max(2, round(h / step))
    rng = random.Random(seed)

    def at(i, j, d):
        x, y = -w / 2 + w * i / na, -h / 2 + h * j / nb
        if 0 < i < na and 0 < j < nb:
            x, y = x + rng.uniform(-0.3, 0.3) * step, y + rng.uniform(-0.3, 0.3) * step
            d -= rng.uniform(0, amp)
        return fr @ V(x, y, d)
    K.slab_into(f.bm, [[at(i, j, 0.0) for j in range(nb + 1)] for i in range(na + 1)], [[fr @ V(-w / 2 + w * i / na, -h / 2 + h * j / nb, -th) for j in range(nb + 1)] for i in range(na + 1)], False)
    f.px.box(V(-w / 2, -h / 2, -th), V(w / 2, h / 2, 0), 0, fr)
    return f


def wheels():
    for s in (-1, 1):
        for k, x in enumerate(AX):
            c = V(x, s * (Y2 + Y3) / 2, WZ)
            fr = K.frame(c, V(s, 0, 0) * -1, Z, Y * s)     # z outwards
            f = Fine()
            f.px.cyl(c, WR, WW, axis=Y, seg=20)
            f.look(lambda q: place_into(q, lambda t: t.lathe([(0.0, -0.25), (0.3, -0.25), (0.32, -0.18), (0.51, -0.18), (0.545, -0.25), (0.585, -0.25), (0.592, 0.0), (0.585, 0.25), (0.545, 0.25), (0.5, 0.14), (0.3, 0.13), (0.27, 0.25), (0.0, 0.25)], seg=36), fr))  # noqa: B023
            w = part('wheel', 'wheel', f)
            q = Shape()

            def tread(t):
                n = 22
                for i in range(n):
                    a = 2 * PI * i / n
                    b = 2 * PI * (i + 0.45) / n
                    for z0, a0, z1, a1 in ((-0.25, a, 0.0, b), (0.0, b, 0.25, a)):
                        bar(t, E(a0) * 0.602 + Z * z0, E(a1) * 0.602 + Z * z1, 0.036, 0.034, side=E((a0 + a1) / 2 + PI / 2))
            place_into(q, tread, fr)
            deco(w, 'tread', q)
            q = Shape()
            place_into(q, lambda t: [t.tube([E(a) * 0.27 + Z * 0.16, E(a + 0.28) * 0.4 + Z * 0.21, E(a + 0.2) * 0.53 + Z * 0.19], [0.03, 0.022, 0.026], seg=6) for a in span(0, 2 * PI, 8)[:-1]], fr)
            deco(w, 'strut', q)
            anchor(w, fr @ V(0, 0, 0.25), Y * s)
            o = fr @ V(0, 0, 0.257)
            if s < 0 and k == 1:                   # the one that's been clamped
                f = Fine()
                f.px.cyl(o + Y * s * 0.08, 0.44, 0.16, axis=Y, seg=18)
                f.look(lambda q: place_into(q, lambda t: t.cyl(V(0, 0, 0.337), 0.44, 0.15, seg=36, bev=0.025), fr))  # noqa: B023
                p = part('clamp', 'clamp', f)
                q, r = Shape(), Shape()

                def jaws(t):
                    for a in (0.5, PI - 0.5, -PI / 2 - 0.62):
                        u = E(a)
                        fa = K.frame(V(0, 0, 0), u, Z.cross(u), Z)
                        t.box(V(0.38, -0.075, 0.29), V(0.71, 0.075, 0.37), 0.015, fa)
                        t.box(V(0.64, -0.075, -0.14), V(0.71, 0.075, 0.32), 0.015, fa)
                place_into(q, jaws, fr)
                deco(p, 'clamp', q)
                g = facing(o + Y * s * 0.162, Y * s)
                place_into(r, lambda t: K.torus(t, V(0, 0, 0.408), 0.38, 0.018, seg=36, ring=5), fr)
                deco(p, 'black', r)
                K.text(B, p, 'black', 'WIEL', g @ Matrix.Translation(V(0, 0.24, 0)), 0.1, 0.006, 0.004)
                K.text(B, p, 'black', 'KLEM', g @ Matrix.Translation(V(0, -0.24, 0)), 0.1, 0.006, 0.004)
                scr(p, o + Y * s * 0.16, Y * s, True)
                continue
            f = Fine()
            f.px.cyl(o + Y * s * 0.075, 0.29, 0.15, axis=Y, seg=16)
            f.look(lambda q: place_into(q, lambda t: t.lathe([(0.0, 0.257), (0.27, 0.257), (0.29, 0.28), (0.28, 0.34), (0.22, 0.395), (0.17, 0.407), (0.0, 0.407)], seg=28), fr))  # noqa: B023
            p = part('hubcap', 'accent', f)
            q = Shape()
            place_into(q, lambda t: [t.cyl(E(a) * 0.235 + Z * 0.385, 0.018, 0.03, seg=6) for a in span(0, 2 * PI, 8)[:-1]], fr)
            deco(p, 'steel', q)
            scr(p, o + Y * s * 0.15, Y * s, True)


def suspension():
    ym = (Y0 + Y1) / 2
    for s in (-1, 1):
        for name, pv, axles in (('rocker', (0.45, 2.84), (AX[0],)), ('bogie', (-0.85, 2.64), (AX[1], AX[2]))):
            f = Fine()
            pts = [(pv[0], pv[1], 0.24)] + [(x, WZ, 0.24) for x in axles]
            for i, (x, z, r) in enumerate(pts):
                f.cyl(V(x, s * ym, z), r, Y1 - Y0 - 0.001 * i, axis=Y, seg=24, bev=0.02)
            for x, z, _ in pts[1:]:
                a, b = V(pv[0], s * ym, pv[1]), V(x, s * ym, z)
                kn = (a + b) / 2 + Z * 0.16
                for p0, p1 in ((a, kn), (kn, b)):
                    bar(f, p0, p1, 0.1, 0.17, side=Y, bev=0.02)
                    c0, c1 = (p0 + (p1 - p0).normalized() * (0.21 if p0 is a else -0.02)), (p1 - (p1 - p0).normalized() * (0.21 if p1 is b else -0.02))
                    bar(f.px, c0, c1, 0.1, 0.17, side=Y)          # not through the discs: a screw behind one must find it whole
            p = part(name, 'strut', f)
            scr(p, V(pv[0], s * Y1, pv[1]), Y * s, True)
            q = Shape().cyl(V(pv[0], s * (Y1 + 0.001), pv[1]), 0.2, 0.02, axis=Y, seg=24, bev=0.006)
            deco(p, 'body', q)
            c = Shape()                           # a cable down each leg
            for x, z, _ in pts[1:]:
                a, b = V(pv[0], s * (Y1 - 0.02), pv[1] + 0.1), V(x, s * (Y1 - 0.02), z + 0.1)
                c.tube([a + Z * 0.08, (a + b) / 2 + Z * 0.21, b + Z * 0.05], [0.014] * 3, seg=5)
            deco(p, 'cable', c)
            for x in axles:
                anchor(p, V(x, s * Y1, WZ), Y * s)


def body():
    xs = -0.15
    belly = []
    for a, b in ((X0 + 0.157, xs - e_), (xs + e_, X1 - 0.157)):
        belly.append(part('belly', 'strut', K.bx(a, b, -0.946, 0.946, BZ, BZ + 0.17), bev=0.015))
    walls = {}
    ym = 0.953
    for s in (-1, 1):
        for k, (a, b) in enumerate(((X0, xs - e_), (xs + e_, X1))):
            fr = K.frame(V((a + b) / 2, s * (ym + 0.16), (BZ + WT) / 2), X * -s, Z, Y * s)
            p = walls[s, k] = part('side', 'foil', crinkle(Fine(), fr, b - a, WT - BZ, 0.16, seed=k + 3 * s))
            anchor(p, V((-0.85, 0.45)[k], s * (ym + 0.16), (2.64, 2.84)[k]), Y * s)
            scr(p, V((-1.46, 1.08)[k], s * (ym + 0.163), 2.98), Y * s, True)
            anchor(p, V((-1.17, 0.87)[k], s * (ym + 0.08), WT), Z)
        q = Shape()                               # its name, on a white plate
        pl = V(-0.7, s * (ym + 0.16), 3.045)
        g = facing(pl, Y * s)
        deco(walls[s, 0], 'body', Shape().box(V(-0.5, -0.115, -0.02), V(0.5, 0.115, 0.012), 0.008, g))
        K.letters(q, 'SPEURNEUS', g @ Matrix.Translation(V(0, 0, 0.012)), 0.12, 0.006, 0.004, 1.06)
        decal(deco(walls[s, 0], 'accent', q))
        v = Shape()                               # louvres on the other panel
        for i in range(4):
            v.box(V(-0.14, -0.2 + 0.075 * i, 0), V(0.14, -0.155 + 0.075 * i, 0.03), 0.006, facing(V(-0.0 + 0.02, s * (ym + 0.155), 3.0), Y * s))
        deco(walls[s, 1], 'strut', v)
    fr = K.frame(V(X1, 0, (BZ + WT) / 2), Y, Z, X)
    front = part('front', 'foil', crinkle(Fine(), fr, 1.892, WT - BZ, 0.15, seed=20))
    scr(front, V(X1 + 0.003, 0.62, 2.84), X, True)
    scr(front, V(X1 + 0.003, 0.0, 2.5), X, min_cx=0.1)
    anchor(front, V(X1 - 0.08, 0.6, WT), Z)
    deco(front, 'strut', Shape().box(V(X1 - 0.02, 0.28, 2.32), V(X1 + 0.05, 0.86, 2.62), 0.02))
    deco(front, 'lamp', Shape().cyl(V(X1 + 0.06, 0.42, 2.47), 0.085, 0.05, axis=X, seg=18).cyl(V(X1 + 0.06, 0.72, 2.47), 0.085, 0.05, axis=X, seg=18))
    fr = K.frame(V(X0, 0, (BZ + WT) / 2), -Y, Z, -X)
    back = part('back', 'foil', crinkle(Fine(), fr, 1.892, WT - BZ, 0.15, seed=21))
    for s in (-1, 1):
        scr(back, V(X0 - 0.003, s * 0.66, 2.85), -X, s > 0, 0 if s > 0 else 0.15)
    anchor(back, V(X0 + 0.08, 0.55, WT), Z)
    # ----- what a rover carries inside
    zf = BZ + 0.177
    at = lambda x: belly[int(x > xs)]  # noqa: E731

    def inside(name, m, x, y, half, h, look, **k):
        return thing(name, m, V(x, y, zf), half, h, look, at(x), **k)
    for i, y in enumerate((-0.66, -0.09)):
        p, d = inside('battery', 'strut', -1.18, y, (0.22, 0.2), 0.5, lambda q: q.box(V(-0.24, -0.21, 0), V(0.24, 0.21, 0.46), 0.03), turn=90, mc=0.0 if i else 0.1)
        d('clamp', lambda q: q.box(V(-0.245, -0.215, 0.12), V(0.245, 0.215, 0.24), 0.004))
        d('copper', lambda q: [q.cyl(V(k * 0.15, 0, 0.48), 0.035, 0.05, seg=10) for k in (-1, 1)])
        d('white', lambda q: q.box(V(-0.06, -0.216, 0.17), V(0.06, -0.21, 0.19), 0), True)
    p, d = inside('computer', 'body', -1.14, 0.52, (0.3, 0.2), 0.58, lambda q: q.box(V(-0.3, -0.18, 0), V(0.3, 0.2, 0.58), 0.02), turn=-20)
    d('screen', lambda q: q.box(V(-0.23, -0.19, 0.27), V(0.23, -0.175, 0.52), 0.006))
    d('black', lambda q: K.letters(q, 'LEEG?', facing(V(0, -0.19, 0.4), -Y), 0.1, 0.004, 0.003), True)
    d('red', lambda q: [q.cyl(V(-0.2 + 0.1 * i, -0.185, 0.14), 0.024, 0.025, axis=Y, seg=8) for i in range(3)])
    d('strut', lambda q: [q.box(V(0.08, -0.188, 0.08 + 0.05 * i), V(0.24, -0.175, 0.1 + 0.05 * i), 0) for i in range(3)])
    # the samples: stone, stone, stone, and something the scientists will argue about
    p, d = inside('samples', 'steel', -0.5, -0.5, (0.26, 0.26), 0.5, lambda q: q.lathe([(0.0, 0.0), (0.27, 0.0), (0.28, 0.03), (0.28, 0.16), (0.25, 0.19), (0.09, 0.19), (0.085, 0.49), (0.0, 0.5)], seg=26))
    d('glass', lambda q: [q.cyl(E(a) * 0.185 + Z * 0.33, 0.06, 0.3, seg=10) for a in span(0, 2 * PI, 6)[:-1]])
    d('rock', lambda q: [q.blob(E(a) * 0.185 + Z * (0.23 + 0.03 * (i % 2)), (0.045, 0.045, 0.05), seg=6, rings=4) for i, a in enumerate(span(0, 2 * PI, 6)[:-1]) if i != 4])
    d('leaf', lambda q: q.tube([E(4 * PI / 3) * 0.185 + Z * 0.19, E(4 * PI / 3) * 0.19 + Z * 0.42], [0.01, 0.01], seg=5))
    d('petal', lambda q: [q.blob(E(4 * PI / 3) * 0.19 + Z * 0.43 + E(b) * 0.035, (0.025, 0.025, 0.012), seg=6, rings=4) for b in span(0, 2 * PI, 5)[:-1]])
    p, d = inside('gyro', 'copper', -0.48, 0.45, (0.23, 0.23), 0.56, lambda q: [q.cyl(V(0, 0, 0.03), 0.2, 0.06, seg=20)] and [K.torus(q, V(0, 0, 0.31), 0.225, 0.02, axis=a, seg=26, ring=6) for a in (X, Y, V(1, 1, 1.2))] and [q.cyl(V(0, 0, 0.55), 0.1, 0.025, seg=14), q.cyl(V(0, 0, 0.05), 0.2, 0.09, seg=20)])
    d('steel', lambda q: q.blob(V(0, 0, 0.31), (0.12, 0.12, 0.12), seg=16, rings=10).lathe([(0.17, 0.3), (0.17, 0.32)], seg=20))
    # the stowaway: she got in at Cape Canaveral and has made herself at home
    p, d = inside('hen', 'hen', 0.75, 0.42, (0.24, 0.24), 0.52, lambda q: K.blend(q, [(V(0, 0.04, 0.24), (0.17, 0.2, 0.14)), (V(0, -0.1, 0.36), (0.085, 0.085, 0.13)), (V(0, -0.12, 0.45), (0.082, 0.082, 0.078)), (V(0, 0.21, 0.36), (0.06, 0.08, 0.11))], 0.04) and None, turn=115, at=(0, 0.03, 0.4))
    d('straw', lambda q: [K.torus(q, V(0, 0.02, 0.05 + 0.045 * i), 0.215 + 0.012 * i, 0.04, seg=20, ring=6) for i in range(3)] and [q.tube([E(a) * 0.2 + Z * 0.05, E(a + 0.25) * 0.29 + Z * (0.06 + 0.05 * (i % 3))], [0.008, 0.005], seg=3) for i, a in enumerate(span(0, 2 * PI, 22)[:-1])])
    d('egg', lambda q: [q.blob(V(x, y, 0.14), (0.05, 0.05, 0.065), seg=9, rings=7) for x, y in ((-0.15, -0.13), (0.14, -0.14), (0.02, -0.17))])
    d('red', lambda q: [q.blob(V(0, -0.15 + 0.045 * i, 0.525 + 0.012 * (i == 1)), (0.016, 0.028, 0.035), seg=7, rings=5) for i in range(3)] + [q.blob(V(0, -0.2, 0.39), (0.018, 0.018, 0.034), seg=6, rings=5)])
    d('clamp', lambda q: q.cyl(V(0, -0.215, 0.44), 0.026, 0.08, axis=-Y, r2=0.004, seg=8))
    d('black', lambda q: [q.blob(V(s * 0.07, -0.155, 0.468), (0.012, 0.014, 0.016), seg=6, rings=5) for s in (-1, 1)])
    p, d = inside('crate', 'wood', 0.28, -0.1, (0.24, 0.2), 0.32, lambda q: [q.box(V(-0.25, -0.2, 0.0 + 0.11 * i), V(0.25, 0.2, 0.095 + 0.11 * i), 0.008) for i in range(3)], turn=95, mc=0.0)
    d('black', lambda q: K.letters(q, 'KIPPENVOER', facing(V(0, -0.2, 0.16), -Y), 0.055, 0.004, 0.002, 1.0), True)
    martian('hitchhiker', V(0.72, -0.5, zf), 60, 'mars_b', 2, 'smile', None, hands=((-0.19, -0.16, 0.34), (0.24, -0.1, 0.3)), host=belly[1], lid='mars_b', extra=lambda d: (d('white', lambda q: q.lathe([(0.0, 0.31), (0.04, 0.31), (0.045, 0.39), (0.035, 0.39), (0.0, 0.33)], V(-0.19, -0.2, 0), seg=12)), d('cloth_b', lambda q: K.torus(q, V(0, 0, 0.2), 0.165, 0.035, seg=20, ring=6))))
    return belly


def deck():
    cols, plates = (-1.76, -0.66, 0.36, 1.46), {}
    for i in range(3):
        for j, (y0, y1) in enumerate(((-1.2, -e_), (e_, 1.2))):
            p = part('deck', 'deck', K.bx(cols[i] + (e_ if i else 0), cols[i + 1] - (e_ if i < 2 else 0), y0, y1, D0, D1, 0.3), bev=0.018)
            plates[i, j] = p
            s = (-1, 1)[j]
            xm = (cols[i] + cols[i + 1]) / 2
            scr(p, V((-1.56, -0.5, 1.26)[i], s * (0.84, 0.97, 0.96)[i], D1), Z, True)
            if i != 1:
                scr(p, V((-1.76, None, 1.46)[i], s * (0.3 if i == 0 else 0.95), (D0 + D1) / 2), X * (i - 1), min_cx=0.2)
            else:
                scr(p, V(0.15, s * 1.2, (D0 + D1) / 2), Y * s, min_cx=0.1)
            q = Shape()
            for a, b in ((xm - 0.38, s * 0.15), (xm + 0.38, s * 0.15), (xm + 0.38 * (1 if i < 2 else -1), s * 0.98)):
                q.cyl(V(a, b, D1 + 0.004), 0.028, 0.016, seg=6)
            deco(p, 'iron', q)
    M = lambda i, j: plates[i, j]  # noqa: E731
    # ----- the mast, and the camera that sees nothing at all
    xm, ym = 0.86, -0.55
    ft, d = thing('mastfoot', 'strut', V(xm, ym, DZ), (0.23, 0.23), 0.14, lambda q: q.lathe([(0.0, 0.0), (0.25, 0.0), (0.25, 0.07), (0.2, 0.13), (0.0, 0.14)], seg=24), M(2, 0), at=False)
    d('iron', lambda q: [q.cyl(E(a) * 0.215 + Z * 0.085, 0.02, 0.04, seg=6) for a in span(0, 2 * PI, 6)[:-1]])
    h = 1.02
    ms, d = thing('mast', 'body', V(xm, ym, DZ + 0.147), (0.168, 0.168), h, lambda q: q.lathe([(0.0, 0.0), (0.14, 0.0), (0.14, 0.05), (0.1, 0.09), (0.1, h - 0.16), (0.15, h - 0.12), (0.15, h), (0.0, h)], seg=22), ft)
    d('accent', lambda q: [q.cyl(V(0, 0, z), 0.106, 0.05, seg=22) for z in (0.2, 0.3)])
    d('cable', lambda q: q.tube([E(-1 + 5 * t) * 0.115 + Z * (0.06 + 0.84 * t) for t in span(0, 1, 26)], [0.015] * 27, seg=5))
    z = DZ + 0.147 + h + 0.007
    hd, d = thing('camera', 'body', V(xm, ym, z), (0.46, 0.25), 0.44, lambda q: q.box(V(-0.47, -0.22, 0.0), V(0.47, 0.25, 0.44), 0.05), None, 90 + 8, at=(0.0, 0.04, 0.44), more=(((-0.46, 0.05, 0.22), (-1, 0, 0), 0.1),))
    for s in (-1, 1):
        d('strut', lambda q: place_into(q, lambda t: t.lathe([(0.0, 0.0), (0.175, 0.0), (0.18, 0.1), (0.155, 0.11), (0.15, 0.05), (0.0, 0.05)], seg=26), Matrix.Translation(V(s * 0.22, -0.22, 0.22)) @ Matrix.Rotation(PI / 2, 4, 'X')))  # noqa: B023
        d('eye', lambda q: q.blob(V(s * 0.22, -0.265, 0.22), (0.145, 0.055, 0.145), seg=20, rings=10))  # noqa: B023
        d('lens', lambda q: q.blob(V(s * 0.21, -0.3, 0.215), (0.075, 0.03, 0.075), seg=14, rings=8))  # noqa: B023
        d('white', lambda q: q.blob(V(s * 0.21 + 0.03, -0.327, 0.255), (0.02, 0.008, 0.02), seg=7, rings=5))  # noqa: B023
    d('accent', lambda q: q.box(V(-0.471, -0.05, 0.06), V(0.471, 0.02, 0.38), 0.004))
    # a wiper and two eyebrows, so that it looks as sad as it is
    d('strut', lambda q: [bar(q, V(s * 0.08, -0.24, 0.47), V(s * 0.38, -0.24, 0.415), 0.05, 0.03) for s in (-1, 1)])
    # ----- a sundial with a motto
    p, d = thing('sundial', 'body', V(0.88, 0.52, DZ), (0.25, 0.25), 0.18, lambda q: q.lathe([(0.0, 0.0), (0.27, 0.0), (0.27, 0.05), (0.23, 0.08), (0.23, 0.13), (0.0, 0.13)], seg=28), M(2, 1), 60, at=(0, 0, 0.18))
    d('red', lambda q: q.cyl(V(0, 0, 0.145), 0.12, 0.05, seg=20))
    d('strut', lambda q: [q.box(V(-0.012, 0.15, 0.131), V(0.012, 0.215, 0.136), 0, Matrix.Rotation(k * PI / 6, 4, 'Z')) for k in range(12)], True)
    # ----- somebody's kid, who has never had such a view
    martian('kid', V(-0.18, 0.52, DZ), 118, 'mars', 3, 'smile', 'cap', 'cloth_b', ((-0.27, -0.06, 0.5), (0.24, -0.12, 0.2)), host=M(1, 1), size=0.8, extra=lambda d: d('wood', lambda q: q.tube([V(-0.27, -0.06, 0.4), V(-0.27, -0.06, 0.9)], [0.01, 0.01], seg=5)) and d('petal', lambda q: [K.leaf(q, V(-0.27, -0.08, 0.9) + (X * math.cos(a) + Z * math.sin(a)) * 0.08, (X * math.cos(a) + Z * math.sin(a)) * 0.09, (Z * math.cos(a) - X * math.sin(a)) * 0.05 + Y * 0.03) for a in span(0, 2 * PI, 5)[:-1]]))
    # ----- the hatch in the middle, a bit too small for the cat flap it has become
    p, d = thing('hatch', 'body', V(-0.15, -0.5, DZ), (0.3, 0.26), 0.14, lambda q: q.box(V(-0.31, -0.27, 0), V(0.31, 0.27, 0.13), 0.03), M(1, 0), 0, at=(0.0, 0.0, 0.14))
    d('accent', lambda q: q.box(V(-0.18, -0.16, 0.12), V(0.18, 0.16, 0.14), 0.006))
    d('steel', lambda q: [q.tube([V(s * 0.25, -0.1, 0.12), V(s * 0.25, -0.1, 0.18), V(s * 0.25, 0.1, 0.18), V(s * 0.25, 0.1, 0.12)], [0.014] * 4, seg=6) for s in (-1, 1)])
    # ----- the dish that phones home
    xd, yd = -1.16, 0.52
    st, d = thing('stand', 'strut', V(xd, yd, DZ), (0.17, 0.17), 0.3, lambda q: q.lathe([(0.0, 0.0), (0.2, 0.0), (0.2, 0.04), (0.09, 0.08), (0.09, 0.24), (0.16, 0.28), (0.16, 0.3), (0.0, 0.3)], seg=20), M(0, 1))
    ax = V(-0.3, 0.16, 1).normalized()
    o = V(xd, yd, DZ + 0.307)
    fr = Matrix.Translation(o + Z * 0.22) @ K.frame_at(o, ax)
    f = Fine()
    f.px.cyl(o + Z * 0.085, 0.24, 0.17, seg=12)          # just short of the bowl
    f.px.cyl(fr @ V(0, 0, 0.07), 0.58, 0.12, axis=ax, seg=20)
    f.look(lambda q: q.cyl(o + Z * 0.1, 0.12, 0.2, seg=16) and place_into(q, lambda t: t.lathe([(0.0, 0.0), (0.2, 0.0), (0.45, 0.05), (0.6, 0.13), (0.61, 0.15), (0.58, 0.155), (0.43, 0.09), (0.2, 0.045), (0.0, 0.04)], seg=40), fr))
    p = part('dish', 'body', f)
    q = Shape()
    place_into(q, lambda t: [K.torus(t, V(0, 0, z), r, 0.008, seg=36, ring=4) for r, z in ((0.25, 0.057), (0.43, 0.095))], fr)
    deco(p, 'accent', q)
    q = Shape()
    place_into(q, lambda t: [t.tube([E(a) * 0.42 + Z * 0.09, E(a) * 0.05 + Z * 0.4], [0.012, 0.012], seg=5) for a in (0.3, 0.3 + 2 * PI / 3, 0.3 + 4 * PI / 3)] + [t.cyl(V(0, 0, 0.42), 0.13, 0.1, r2=0.15, seg=18)], fr)
    deco(p, 'strut', q)
    scr(p, fr @ V(0, 0, 0.47), ax, True)
    # ----- the aerial, which is just as good for hanging out the washing
    xa, ya = -1.2, -0.5
    p, d = thing('aerial', 'body', V(xa, ya, DZ), (0.17, 0.17), 1.05, lambda q: q.lathe([(0.0, 0.0), (0.17, 0.0), (0.17, 0.05), (0.13, 0.08), (0.13, 0.98), (0.1, 1.04), (0.0, 1.05)], seg=20), M(0, 0))
    d('foil', lambda q: q.tube([E(t * 14) * 0.145 + Z * (0.12 + 0.8 * t) for t in span(0, 1, 60)], [0.018] * 61, seg=5))
    a, b = V(xa + 0.13, ya, DZ + 0.9), V(xm - 0.1, ym, DZ + 1.0)
    ln = lambda t: a.lerp(b, t) - Z * 0.16 * 4 * t * (1 - t)  # noqa: E731
    deco(p, 'white', Shape().tube([ln(t) for t in span(0, 1, 14)], [0.008] * 15, seg=4))

    def hang(m, t, w, pts):
        q = Shape()
        o, u = ln(t), (b - a).normalized()
        rows = [[o + u * (x + 0.0) + Z * (z + 0.0) + Y * (0.03 * math.sin(z * 11 + x * 5 + t * 9) * min(1, -z * 6)) for x in (x0, (x0 + x1) / 2, x1)] for z, x0, x1 in pts]
        K.sheet(q, rows, 0.018)
        deco(p, m, q)
    sock = [(0.0, -0.06, 0.06), (-0.1, -0.06, 0.06), (-0.2, -0.06, 0.06), (-0.26, -0.06, 0.11), (-0.31, -0.03, 0.14), (-0.34, 0.02, 0.12)]
    shirt = [(0.0, -0.22, 0.22), (-0.07, -0.24, 0.24), (-0.14, -0.23, 0.23), (-0.145, -0.13, 0.13), (-0.26, -0.13, 0.13), (-0.4, -0.14, 0.14)]
    for m, t, pts in (('cloth_b', 0.13, sock), ('cloth_b', 0.24, sock), ('cloth_b', 0.35, sock), ('cloth', 0.55, shirt), ('red', 0.76, [(0.0, -0.13, 0.13), (-0.09, -0.135, 0.135), (-0.17, -0.12, 0.12), (-0.23, -0.05, 0.05)]), ('white', 0.88, sock)):
        hang(m, t, 0, pts)
    q = Shape()
    for t in (0.1, 0.16, 0.21, 0.27, 0.32, 0.38, 0.47, 0.63, 0.71, 0.81, 0.86, 0.91):
        q.box(ln(t) + V(-0.012, -0.02, -0.04), ln(t) + V(0.012, 0.02, 0.03), 0)
    deco(p, 'wood', q)


def generator():
    """The hot box at the back, which the neighbours use for marshmallows."""
    ax = V(-0.82, 0, 0.57).normalized()
    o = V(X0 - 0.12, 0, 2.62)
    f = Fine()
    f.px.box(V(X0 - 0.3, -0.24, 2.36), V(X0 - 0.007, 0.24, 2.86), 0)
    f.px.cyl(o + ax * 0.52, 0.3, 0.8, axis=ax, seg=14)
    fr = Matrix.Translation(o) @ K.frame_at(o, ax)
    f.look(lambda q: q.box(V(X0 - 0.2, -0.24, 2.36), V(X0 - 0.007, 0.24, 2.92), 0.03) and place_into(q, lambda t: t.lathe([(0.0, 0.0), (0.2, 0.05), (0.23, 0.12), (0.23, 0.82), (0.19, 0.9), (0.0, 0.92)], seg=24), fr))
    p = part('generator', 'body', f)
    q, r = Shape(), Shape()
    place_into(q, lambda t: [t.box(V(0.2, -0.014, 0.14), V(0.4, 0.014, 0.82), 0.004, Matrix.Rotation(2 * PI * i / 10, 4, 'Z')) for i in range(10)], fr)
    place_into(r, lambda t: [t.cyl(V(0, 0, z), 0.236, 0.05, seg=24) for z in (0.24, 0.48, 0.72)], fr)
    deco(p, 'strut', q)
    deco(p, 'glow', r)
    scr(p, fr @ V(0, 0, 0.92), ax, True)
    scr(p, V(X0 - 0.16, -0.24, 2.6), -Y, min_cx=0.25)
    anchor(PARTS('back'), V(X0, 0, 2.55), -X)


def PARTS(name):
    return next(o for o in bpy.context.scene.objects if o.name == name)


def arm():
    """Shoulder, upper arm, forearm, and the drill at the end of it. The drill comes out in somebody's kitchen."""
    zc, y0 = 2.78, -0.52
    f = Fine()
    f.px.box(V(X1 + 0.007, y0 - 0.23, zc - 0.24), V(1.75, y0 + 0.23, zc + 0.2), 0)
    f.look(lambda q: q.box(V(X1 + 0.007, y0 - 0.23, zc - 0.24), V(X1 + 0.12, y0 + 0.23, zc + 0.2), 0.03).cyl(V(1.58, y0, zc - 0.02), 0.21, 0.44, seg=26, bev=0.02).box(V(1.55, y0 - 0.17, zc - 0.17), V(1.75, y0 + 0.17, zc + 0.17), 0.03))
    p = part('shoulder', 'strut', f)
    deco(p, 'accent', Shape().cyl(V(1.58, y0, zc + 0.03), 0.215, 0.06, seg=26))
    anchor(PARTS('front'), V(X1, y0, zc), X)
    anchor(p, V(1.75, y0, zc), X)

    def limb(name, a, b, u, m='body'):
        """A straight piece of the arm from a to b along u, with a drum at the far end."""
        v = Z.cross(u)
        g = K.frame(a, u, v, Z)
        L = (b - a).length
        h = Fine()
        h.px.box(V(0, -0.17, -0.17), V(L, 0.17, 0.17), 0, g)
        h.look(lambda q: q.box(V(0.0, -0.17, -0.16), V(0.13, 0.17, 0.16), 0.03, g).box(V(0.1, -0.1, -0.12), V(L - 0.2, 0.1, 0.12), 0.035, g).cyl(g @ V(L - 0.17, 0, 0), 0.17, 0.34, seg=26, bev=0.02))
        return part(name, m, h), g, L
    e0, e1 = V(1.757, y0, zc), V(2.7, y0, zc)
    up, g, L = limb('upperarm', e0, e1, X)
    scr(up, e1, X, True)
    anchor(up, V(2.53, y0 - 0.17, zc), -Y)
    f0, f1 = V(2.53, y0 - 0.177, zc), V(2.53, -2.3, zc)
    fa, g, L = limb('forearm', f0, f1, -Y)
    scr(fa, V(2.53, -2.13, zc + 0.17), Z, True)
    scr(fa, V(2.7, -2.13, zc), X, min_cx=0.1)
    anchor(fa, f1, -Y)
    for q_, m in ((up, 'accent'), (fa, 'accent')):
        a = V(2.15, y0, zc) if q_ is up else V(2.53, -1.3, zc)
        deco(q_, m, Shape().box(a - V(0.05 if q_ is up else 0.107, 0.107 if q_ is up else 0.05, 0.127), a + V(0.05 if q_ is up else 0.107, 0.107 if q_ is up else 0.05, 0.127), 0.01))
    deco(fa, 'cable', Shape().tube([V(2.36, -0.75, zc + 0.1), V(2.33, -1.1, zc + 0.24), V(2.36, -1.6, zc + 0.22), V(2.4, -2.0, zc + 0.12)], [0.02] * 4, seg=6))
    # the turret
    c = V(2.53, -2.56, zc)
    f = Fine()
    f.px.box(V(2.27, -2.86, zc - 0.36), V(2.79, -2.307, zc + 0.2), 0)
    f.look(lambda q: q.box(V(2.3, -2.42, zc - 0.17), V(2.76, -2.307, zc + 0.17), 0.03).cyl(c + Z * -0.08, 0.255, 0.5, seg=28, bev=0.03).cyl(V(2.53, -2.66, zc + 0.18), 0.14, 0.04, seg=20))
    p = part('drill', 'body', f)
    scr(p, V(2.53, -2.68, zc + 0.2), Z, True)
    scr(p, V(2.53, -2.83, zc - 0.1), -Y)
    deco(p, 'clamp', Shape().cyl(c - Z * 0.29, 0.26, 0.07, seg=28))
    deco(p, 'strut', Shape().cyl(c - Z * 0.44, 0.19, 0.22, r2=0.21, seg=24).cyl(V(2.53, -2.81, zc - 0.08), 0.16, 0.03, axis=Y, seg=20))
    q = Shape()
    zt = TZ - 0.03
    q.cyl(V(c.x, c.y, (zt + zc - 0.5) / 2), 0.055, zc - 0.5 - zt, seg=12)
    q.tube([c - Z * (0.55 + (zc - 0.55 - zt) * t) + E(t * 26) * 0.07 for t in span(0, 1, 70)], [0.026] * 71, seg=4)
    deco(p, 'steel', q)


def settle():
    """Puts everything there is so far where the rover stands."""
    bpy.context.view_layer.update()
    r = HERE
    todo = list(bpy.context.scene.objects)
    for o in todo:
        if o.type == 'MESH':
            assert (o.matrix_world.translation.length < 1e-6), o.name
            o.data.transform(r)
    mw = {o: r @ o.matrix_world for o in todo if o.type != 'MESH'}
    for o, m in mw.items():
        o.matrix_world = m
    BUSY[:] = []


# ===================================================================== the ground =====================================================================
XS, YS = (-GX, -1.4, 1.4, GX), 0.0


def crust_at(x, y):
    return CRUST[0 if x < -1.4 else 1 if x < 1.4 else 2, int(y > 0)]


def ground_z(x, y):
    """Low ripples in the sand: never higher than T."""
    n = noise.noise(V(x * 0.9, y * 0.9, 4.2))
    r = math.sin((y * 0.85 + x * 0.35 + 0.35 * noise.noise(V(x * 0.8, y * 0.8, 0))) * 15)
    return T - 0.006 - 0.016 * (0.5 - 0.5 * r) * soft(n * 2.5 + 0.55) - 0.012 * abs(n)


def ground():
    for i, (x0, x1) in enumerate(((-GX, -e_), (e_, GX))):
        for j, (y0, y1) in enumerate(((-GY, -e_), (e_, GY))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            side, hole = {(0, 0): (0, LIVING), (1, 0): (0, KITCHEN), (1, 1): (1, GARAGE), (0, 1): (2, MUSEUM)}[i, j]
            f = Fine()
            K.hollow(f, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], side, G0, G1, *hole, 0.8, 0.055, True)
            s = SOIL[i, j] = part('soil', 'soil', f)
            u0, u1 = hole[:2]
            if side == 2:
                u0, u1 = x1 - x0 - u1, x1 - x0 - u0
            sk = lambda u, z: u0 - 0.1 < u < u1 + 0.1  # noqa: B023, E731
            yo, xo = (y0, y1)[j], (x0, x1)[i]
            K.soil_face(B, s, V(x0, yo, 0), X, x1 - x0, Y * sy, G0, G1, RND, sk if side != 1 else None)
            K.soil_face(B, s, V(xo, y0, 0), Y, y1 - y0, X * sx, G0, G1, RND, sk if side == 1 else None)
            for a, b, mc in ((xm + 1.0, ym + 0.8, 0), (xm - 1.0, ym - 0.7, 0), (xm + 1.0, ym - 0.7, 0.4)):
                scr(s, V(a, b, G0), -Z, not mc, mc)
            if side == 1:
                scr(s, V(xo, y1 - 0.22, 0.7), X * sx, True)
                scr(s, V(xm - 0.8, yo, 0.7), Y * sy, True)
                scr(s, V(xm + 0.8, yo, 0.7), Y * sy, min_cx=0.2)
            else:
                scr(s, V(xo, ym - 0.7, 0.7), X * sx, True)
                scr(s, V(xo, ym + 0.7, 0.7), X * sx, min_cx=0.2)
                scr(s, V((x0 + 0.22, x1 - 0.22)[i], yo, 0.7), Y * sy, min_cx=0.1)
            anchor(s, V(xm + 1.1 * sx, ym - 0.2, G1), Z)
            anchor(s, V(xm - 1.4 * sx, ym + 0.3, G1), Z)
    for j, (y0, y1) in enumerate(((-GY, YS - e_), (YS + e_, GY))):
        for i in range(3):
            x0, x1 = XS[i] + (e_ if i else 0), XS[i + 1] - (e_ if i < 2 else 0)
            f = Fine()
            nx, ny = round((x1 - x0) / 0.1), round((y1 - y0) / 0.1)
            g = [[(x0 + (x1 - x0) * a / nx, y0 + (y1 - y0) * b / ny) for b in range(ny + 1)] for a in range(nx + 1)]
            K.slab_into(f.bm, [[V(x, y, ground_z(x, y)) for x, y in r] for r in g], [[V(x, y, U0) for x, y in r] for r in g])
            f.px.box(V(x0, y0, U0), V(x1, y1, T), 0)
            t = CRUST[i, j] = part('crust', 'sand', f)
            xm, ym, yo = (x0 + x1) / 2, (y0 + y1) / 2, (y0, y1)[j]
            n = Y * (-1, 1)[j]
            scr(t, V(xm - 0.7, yo, 1.26), n, True)
            scr(t, V(xm + 0.7, yo, 1.26), n, min_cx=0.12)
            if i != 1:
                scr(t, V((x0, None, x1)[i], ym - 0.7, 1.26), X * (i - 1), min_cx=0.08)
                scr(t, V((x0, None, x1)[i], ym + 0.7, 1.26), X * (i - 1), True)
            q = Shape()                           # sand that has run over the edge
            for o, ex, ln, m in [(V(x0, yo, 0), X, x1 - x0, n)] + ([(V((x0, 0, x1)[i], y0, 0), Y, y1 - y0, X * (i - 1))] if i != 1 else []):
                N = round(ln / 0.07)
                top = [o + ex * (ln * a / N) + m * 0.012 + Z * (T - 0.02) for a in range(N + 1)]
                low = [p + m * 0.004 - Z * (0.05 + 0.06 * abs(noise.noise(p * 2.1)) * 2 + 0.03 * math.sin((p.x + p.y) * 9)) for p in top]
                inn = [p - m * 0.012 for p in top]
                for a in range(N):
                    vs = [q.bm.verts.new(v) for v in (top[a], top[a + 1], low[a + 1], low[a])]
                    q.bm.faces.new(vs)
                    q.bm.faces.new([q.bm.verts.new(v) for v in (inn[a], inn[a + 1], top[a + 1], top[a])])
                    q.bm.faces.new([q.bm.verts.new(v) for v in (low[a], low[a + 1], inn[a + 1] - Z * 0.16, inn[a] - Z * 0.16)])
            deco(t, 'sand_c', q)
    # where it came from: two times three wheels in one line leave two tracks
    tr = {}
    for s in (-1, 1):
        for k in range(26):
            x = AX[2] - 0.5 - 0.11 * k
            p = W(x, s * 1.537)
            if abs(p.x) > GX - 0.12 or abs(p.y) > GY - 0.12 or min(abs(p.x + 1.4), abs(p.y)) < 0.05:
                continue
            if k > 13 and s < 0:                   # swept already
                continue
            q = tr.setdefault(crust_at(p.x, p.y).name, Shape())
            for v in (-1, 1):
                a, b = W(x, s * 1.537 + v * 0.23, T - 0.004), W(x - 0.05, s * 1.537, T - 0.004)
                bar(q, a, b, 0.045, 0.02, side=V(b.y - a.y, a.x - b.x, 0))
    for nm, q in tr.items():
        deco(PARTS(nm), 'sand_b', q)


def pebbles():
    """Loose stones, where nothing stands."""
    qs = {}
    for _ in range(230):
        x, y = RND.uniform(-GX + 0.12, GX - 0.12), RND.uniform(-GY + 0.12, GY - 0.12)
        r = RND.choice((0.025, 0.03, 0.04, 0.05, 0.075))
        if any(math.hypot(x - a, y - b) < c + r for a, b, c in BUSY) or min(abs(x - 1.4), abs(x + 1.4), abs(y)) < r + 0.03:
            continue
        v = HERE.inverted() @ V(x, y, 0)
        if any(abs(v.x - a) < 0.75 and abs(abs(v.y) - 1.537) < 0.36 for a in AX):
            continue
        t = crust_at(x, y).name
        m = RND.choice(('rock', 'rock_b', 'sand_b'))
        q = qs.setdefault((t, m), Shape())
        q.blob(V(x, y, ground_z(x, y) + r * 0.25), (r * RND.uniform(0.9, 1.4), r, r * RND.uniform(0.6, 0.9)), seg=6, rings=4, shape=lambda p: p * (1 + 0.25 * noise.noise(p * 1.7 + V(x, y, 0))))  # noqa: B023
    for (t, m), q in qs.items():
        deco(PARTS(t), m, q)


# ===================================================================== around the rover =====================================================================
def boulder(name, c, r, m='rock', seed=0.0, host=None, h=None):
    """A stone from bedrock: a lumpy blob cut into facets."""
    h = h or r * 1.2
    f = Fine()
    f.px.box(V(c.x - r * 0.72, c.y - r * 0.72, c.z), V(c.x + r * 0.72, c.y + r * 0.72, c.z + h * 0.93), 0)
    q = Shape()

    def lump(p):
        k = 1 + 0.3 * noise.noise(p * 1.4 + V(seed, 0, 0)) + 0.12 * noise.noise(p * 3.7 + V(0, seed, 0))
        return V(p.x * k, p.y * k, max(-0.98, min(0.93, p.z * k)))
    q.blob(c + Z * h * 0.47, (r, r, h * 0.5), seg=15, rings=9, shape=lump)
    for fc in q.bm.faces:
        fc.smooth = False
    me = bpy.data.meshes.new('tmp')
    q.bm.to_mesh(me)
    q.bm.free()
    f.bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    p = part(name, m, f)
    scr(p, c + Z * h * 0.965, Z, True)
    if host is not None:
        anchor(host, V(c.x, c.y, c.z - 0.007), Z)
    BUSY.append((c.x, c.y, r * 1.2))
    return p


def scenery():
    """A painted desert with nothing in it, held up in front of the camera."""
    ox, oy = 3.42, -0.55
    g = facing(V(ox, oy, 0), X)                    # what we see is the back
    z0, z1, w = 2.95, 4.5, 1.08
    f = Fine()
    f.px.box(V(-w, z0, -0.05), V(w, z1, 0.05), 0, g)
    for s in (-1, 1):
        f.px.box(V(s * 0.94 - 0.17, TZ, -0.17), V(s * 0.94 + 0.17, TZ + 0.2, 0.17), 0, g)
        f.px.box(V(s * 0.94 - 0.03, TZ + 0.19, -0.03), V(s * 0.94 + 0.03, z0 + 0.01, 0.03), 0, g)
    f.look(lambda q: q.box(V(-w, z0, -0.02), V(w, z1, 0.02), 0.004, g))
    p = part('scenery', 'canvas', f)
    q = Shape()
    for s in (-1, 1):
        q.box(V(s * 0.94 - 0.04, TZ + 0.1, -0.0), V(s * 0.94 + 0.04, z1 - 0.02, 0.06), 0.01, g)
    for z in (z0 + 0.05, z1 - 0.05):
        q.box(V(-w + 0.02, z - 0.04, 0.0), V(w - 0.02, z + 0.04, 0.055), 0.01, g)
    deco(p, 'wood', q)
    q = Shape()                                   # sandbags, what else
    for s in (-1, 1):
        for k, (a, b) in enumerate(((0.0, 0.05), (0.03, 0.15))):
            q.blob(g @ V(s * 0.94 + a, TZ + b, 0.0), (0.13, 0.19, 0.06) if k else (0.17, 0.2, 0.065), seg=12, rings=6)
        anchor(crust_at(ox, oy + s * 0.94), V(ox, oy + s * 0.94, T), Z)
        BUSY.append((ox, oy + s * 0.94, 0.3))
    deco(p, 'canvas', q)
    K.text(B, p, 'black', 'DECOR 7', g @ Matrix.Translation(V(0, 3.98, 0.02)), 0.24, 0.006, 0.006)
    K.text(B, p, 'accent', 'LEEGTE', g @ Matrix.Translation(V(0, 3.56, 0.02)), 0.3, 0.006, 0.008)
    # the side for the rover: sky, hills, sand, and nothing
    sky = Shape()
    K.skin(sky, lambda a, b: (g @ V(a, b, -0.02), -X), (-w, w), (z0, z1), (1, 1), 0.003)
    decal(deco(p, 'sky', sky))
    for m, z, amp, d, sd in (('dune', 3.72, 0.16, 0.006, 1.0), ('dune_b', 3.42, 0.09, 0.009, 5.0)):
        q = Shape()
        top = lambda a: z + amp * math.sin(a * 2.1 + sd) + amp * 0.5 * math.sin(a * 5.3 + sd)  # noqa: B023, E731
        K.skin(q, lambda a, b: (g @ V(a, z0 + (top(a) - z0) * b, -0.02), -X), (-w, w), (0, 1), (26, 1), d)  # noqa: B023
        decal(deco(p, m, q))
    q = Shape()
    K.skin(q, lambda a, b: (g @ V(-0.55 + E(a).x * b, 4.22 + E(a).y * b, -0.02), -X), (0, 2 * PI), (0.0005, 0.1), (20, 1), 0.006)
    decal(deco(p, 'white', q))
    scr(p, g @ V(-0.72, 3.25, 0.05), X, True)
    scr(p, g @ V(0.72, 3.25, 0.05), X, min_cx=0.1)
    scr(p, g @ V(0.0, 4.3, -0.05), -X, min_cx=0.0)
    for s, m, ey, tn in ((-1, 'mars', 1, 178), (1, 'mars_b', 2, 4)):
        martian('stagehand', V(ox - 0.02, oy + s * 1.36, TZ), tn, m, ey, 'flat' if s < 0 else 'o', 'cap', 'cloth' if s < 0 else 'red', ((-0.1, -0.26, 0.42), (0.1, -0.26, 0.3)), host=crust_at(ox, oy + s * 1.36))
    martian('painter', V(ox + 0.44, oy - 0.05, TZ), 65, 'mars_b', 3, 'smile', 'beret', 'red', ((-0.24, -0.16, 0.3), (0.24, -0.06, 0.5)), host=crust_at(3.8, -0.55), extra=lambda d: (d('wood', lambda q: q.blob(V(-0.26, -0.2, 0.32), (0.12, 0.09, 0.014), seg=14, rings=4).tube([V(0.24, -0.06, 0.4), V(0.24, -0.06, 0.72)], [0.012, 0.012], seg=5)), d('dune', lambda q: q.blob(V(0.24, -0.06, 0.75), (0.028, 0.028, 0.05), seg=7, rings=5).blob(V(-0.31, -0.22, 0.34), (0.025, 0.025, 0.01), seg=6, rings=4)), d('sky', lambda q: q.blob(V(-0.24, -0.24, 0.34), (0.025, 0.025, 0.01), seg=6, rings=4)), d('cloth', lambda q: q.blob(V(-0.2, -0.17, 0.34), (0.025, 0.025, 0.01), seg=6, rings=4))))


def front_row():
    # ----- parked without a permit
    c = W(0.35, -2.55)
    martian('warden', V(c.x, c.y, TZ), 62, 'mars_b', 1, 'flat', 'cap', 'cloth', ((-0.1, -0.24, 0.34), (0.12, -0.24, 0.36)), host=crust_at(c.x, c.y), lid='mars_b', extra=lambda d: (d('paper', lambda q: q.box(V(-0.14, -0.3, 0.33), V(0.05, -0.27, 0.5), 0.004, Matrix.Rotation(0.0, 4, 'X'))), d('red', lambda q: q.tube([V(0.12, -0.25, 0.34), V(0.07, -0.29, 0.46)], [0.01, 0.006], seg=5)), d('clamp', lambda q: K.torus(q, V(0, 0, 0.2), 0.166, 0.028, seg=22, ring=6)), d('black', lambda q: [q.box(V(-0.12, -0.302, 0.45 - 0.03 * k), V(0.02 - 0.02 * k, -0.3, 0.458 - 0.03 * k), 0) for k in range(3)])))
    # ----- the pet has found something new to smell
    c = W(-1.62, -2.26)
    p, d = thing('pet', 'pet', V(c.x, c.y, TZ), (0.17, 0.26), 0.36, lambda q: K.blend(q, [(V(0, 0.08, 0.24), (0.1, 0.19, 0.095)), (V(0, -0.18, 0.33), (0.095, 0.1, 0.09)), (V(0, -0.28, 0.3), (0.05, 0.06, 0.045))], 0.035) and None or [q.tube([V(s * 0.06, y, 0.2), V(s * 0.12, y, 0.12), V(s * 0.1, y - 0.01, 0.015)], [0.03, 0.025, 0.028], seg=6) for s in (-1, 1) for y in (-0.08, 0.07) if True] + [q.tube([V(-0.06, 0.2, 0.2), V(-0.11, 0.22, 0.1), V(-0.1, 0.2, 0.015)], [0.03, 0.025, 0.028], seg=6), q.tube([V(0.06, 0.2, 0.22), V(0.18, 0.24, 0.26), V(0.24, 0.28, 0.2)], [0.03, 0.025, 0.026], seg=6), q.tube([V(0, 0.26, 0.28), V(0, 0.34, 0.38), V(0, 0.33, 0.46)], [0.02, 0.018, 0.024], seg=6)] + [q.blob(V(s * 0.09, -0.15, 0.39), (0.025, 0.05, 0.075), seg=8, rings=6) for s in (-1, 1)], crust_at(c.x, c.y), -25 + 180 - 8, at=(0, 0.08, 0.34))
    d('white', lambda q: [q.blob(V(s * 0.04, -0.255, 0.375), (0.035, 0.03, 0.036), seg=9, rings=6) for s in (-1, 1)])
    d('black', lambda q: [q.blob(V(s * 0.04, -0.282, 0.377), (0.015, 0.01, 0.018), seg=6, rings=5) for s in (-1, 1)] + [q.blob(V(0, -0.34, 0.31), (0.025, 0.018, 0.02), seg=7, rings=5)])
    d('red', lambda q: K.torus(q, V(0, -0.1, 0.295), 0.09, 0.018, axis=V(0, -1, 0.7), seg=16, ring=5))
    BUSY.append((c.x, c.y, 0.4))
    # ----- nobody home
    s0 = V(-0.12, -3.0, TZ)
    f = Fine().box(s0 + V(-0.36, -0.168, 0), s0 + V(0.36, 0.168, 0.13), 0.02)
    f.px.box(s0 + V(-0.56, -0.05, 0.12), s0 + V(0.56, 0.05, 0.84), 0)
    f.look(lambda q: q.box(s0 + V(-0.56, -0.045, 0.34), s0 + V(0.56, 0.045, 0.84), 0.02).cyl(s0 + V(-0.3, 0, 0.23), 0.032, 0.36, seg=8).cyl(s0 + V(0.3, 0, 0.23), 0.032, 0.36, seg=8))
    p = part('sign', 'wood', f)
    deco(p, 'paper', Shape().box(s0 + V(-0.52, -0.056, 0.38), s0 + V(0.52, -0.04, 0.8), 0.006))
    for i, (w, m) in enumerate((('NIEMAND', 'accent'), ('THUIS', 'accent'))):
        K.text(B, p, m, w, facing(s0 + V(0, -0.056, 0.685 - 0.185 * i), -Y), 0.13, 0.006, 0.004)
    scr(p, s0 + Z * 0.84, Z, True)
    anchor(crust_at(s0.x, s0.y), V(s0.x, s0.y, T), Z)
    BUSY.append((s0.x, s0.y, 0.6))
    # ----- the letterbox says no twice, as they do in the Netherlands
    c = V(1.98, -2.98, TZ)
    p, d = thing('letterbox', 'red', c, (0.2, 0.17), 0.66, lambda q: q.box(V(-0.2, -0.15, 0.3), V(0.2, 0.15, 0.56), 0.02).cyl(V(0, 0, 0.555), 0.195, 0.29, axis=Y, seg=22).cyl(V(0, 0, 0.16), 0.045, 0.32, seg=10).cyl(V(0, 0, 0.02), 0.17, 0.04, seg=18), crust_at(c.x, c.y), 8, at=(0, 0, 0.75))
    d('black', lambda q: q.box(V(-0.12, -0.156, 0.57), V(0.12, -0.14, 0.595), 0))
    d('paper', lambda q: q.box(V(-0.15, -0.155, 0.33), V(0.15, -0.145, 0.51), 0.003))
    d('accent', lambda q: K.letters(q, 'NEE NEE', facing(V(0, -0.155, 0.42), -Y), 0.046, 0.005, 0.003), True)
    BUSY.append((c.x, c.y, 0.3))
    # ----- a stone with feet
    c = V(3.12, -2.82, TZ)
    martian('stone', c, 28, 'mars', 2, 'flat', None, hands=((-0.22, -0.1, 0.42), (0.22, -0.1, 0.42)), host=crust_at(c.x, c.y), size=0.86)
    boulder('disguise', V(c.x, c.y, TZ + 0.54 * 0.86 + 0.007), 0.4, 'rock', 3.0, h=0.42)
    # ----- a chimney, for whoever wonders what the smell is
    c = V(2.42, -1.98, TZ)
    p, d = thing('chimney', 'copper', c, (0.17, 0.17), 0.62, lambda q: q.lathe([(0.0, 0.0), (0.19, 0.0), (0.19, 0.03), (0.09, 0.06), (0.09, 0.42), (0.0, 0.42)], seg=18).cyl(V(0, 0, 0.57), 0.2, 0.1, r2=0.05, seg=18), crust_at(c.x, c.y))
    d('iron', lambda q: [q.cyl(V(math.cos(a) * 0.08, math.sin(a) * 0.08, 0.47), 0.012, 0.12, seg=5) for a in span(0, 2 * PI, 4)[:-1]])
    BUSY.append((c.x, c.y, 0.25))
    # ----- a helicopter, or else a very large insect
    c = V(-3.25, -2.3, TZ)
    p, d = thing('helicopter', 'foil', c, (0.19, 0.19), 1.0, lambda q: q.box(V(-0.2, -0.2, 0.36), V(0.2, 0.2, 0.7), 0.02), crust_at(c.x, c.y), 20, at=(0, 0, 1.24))
    d('strut', lambda q: [q.tube([V(sx * 0.17, sy * 0.17, 0.64), V(sx * 0.38, sy * 0.38, 0.44), V(sx * 0.48, sy * 0.48, 0.02)], [0.02, 0.016, 0.014], seg=6).blob(V(sx * 0.48, sy * 0.48, 0.02), (0.045, 0.045, 0.02), seg=8, rings=5) for sx in (-1, 1) for sy in (-1, 1)] + [q.cyl(V(0, 0, 0.93), 0.03, 0.5, seg=10)] + [q.cyl(V(0, 0, z), 0.07, 0.06, seg=14) for z in (0.86, 1.04)])
    d('body', lambda q: [K.sheet(q, [[V(0, 0, z) + E(a) * r + E(a + PI / 2) * (w * k) + Z * k * 0.02 for k in (-1, 1)] for r, w in ((0.05, 0.03), (0.2, 0.065), (0.6, 0.055), (0.74, 0.03))], 0.012) for z, b in ((0.86, 0.5), (1.04, -0.35)) for a in (b, b + PI)])
    d('accent', lambda q: q.cyl(V(0, 0, 1.18), 0.13, 0.12, r2=0.1, seg=18))
    d('lens', lambda q: [q.blob(V(s * 0.08, -0.2, 0.56), (0.055, 0.03, 0.055), seg=10, rings=7) for s in (-1, 1)])
    d('black', lambda q: K.letters(q, 'ZOEM', facing(V(0, -0.2, 0.43), -Y), 0.075, 0.006, 0.003), True)
    BUSY.append((c.x, c.y, 0.3))
    martian('netter', V(-2.25, -2.88, TZ), -62, 'mars', 1, 'o', None, hands=((-0.2, -0.14, 0.36), (0.22, -0.16, 0.46)), host=crust_at(-2.25, -2.88), extra=lambda d: (d('wood', lambda q: q.tube([V(-0.22, -0.02, 0.24), V(0.22, -0.18, 0.47), V(0.38, -0.32, 0.72)], [0.013] * 3, seg=6)), d('steel', lambda q: K.torus(q, V(0.44, -0.42, 0.86), 0.17, 0.012, axis=V(0.5, -0.6, -0.35), seg=22, ring=5)), d('white', lambda q: [q.tube([V(0.44, -0.42, 0.86) + (V(0.6, 0.5, 0).normalized() * math.cos(a) + V(0.3, -0.36, 0.95).normalized() * math.sin(a)) * 0.165, V(0.36, -0.3, 0.9) + (V(0.6, 0.5, 0).normalized() * math.cos(a) + V(0.3, -0.36, 0.95).normalized() * math.sin(a)) * 0.12, V(0.27, -0.16, 0.9)], [0.006] * 3, seg=3) for a in span(0, 2 * PI, 12)[:-1]])))


def back_row():
    # ----- marshmallows, medium
    c = W(-3.2, 0.0)
    a = W(-2.42, 0.0, 3.05)
    v = (V(a.x, a.y, 0) - V(c.x, c.y, 0)).normalized()
    t = math.degrees(math.atan2(v.x, -v.y))
    martian('camper', V(c.x, c.y, TZ), t, 'mars', 1, 'smile', 'hair', 'cloth', ((-0.13, -0.25, 0.42), (0.13, -0.25, 0.36)), host=crust_at(c.x, c.y), extra=lambda d: (d('wood_b', lambda q: q.tube([V(0.13, -0.16, 0.28), V(0.05, -0.36, 0.62), V(0.0, -0.52, 1.0)], [0.012, 0.011, 0.008], seg=5)), d('white', lambda q: [q.cyl(V(0.0, -0.52 - 0.012 * k, 1.0 + 0.085 * k), 0.052, 0.07, axis=V(0, -0.2, 1), seg=12, bev=0.012) for k in range(3)])))
    # ----- and somebody who tidies up behind the rover
    c = W(-3.35, -1.52)
    martian('sweeper', V(c.x, c.y, TZ), 92, 'mars_b', 2, 'o', None, hands=((-0.08, -0.22, 0.4), (0.1, -0.2, 0.26)), host=crust_at(c.x, c.y), extra=lambda d: (d('wood', lambda q: q.tube([V(-0.1, -0.2, 0.62), V(0.12, -0.22, 0.24), V(0.2, -0.24, 0.1)], [0.013] * 3, seg=6)), d('straw', lambda q: q.cyl(V(0.215, -0.245, 0.065), 0.05, 0.13, axis=V(-0.45, 0.05, 1), r2=0.03, seg=8).box(V(0.12, -0.31, 0.0), V(0.34, -0.19, 0.05), 0.01)), d('petal', lambda q: q.blob(V(0, 0.0, 0.47), (0.128, 0.13, 0.075), seg=14, rings=8))))
    # ----- a very good tent came down with it
    c = V(2.95, 2.3, TZ)
    n, R0, H = 16, 0.92, 1.35
    f = Fine()
    f.px.cyl(c + Z * 0.42, 0.88, 0.84, r2=0.42, seg=16)
    f.px.cyl(c + Z * 1.05, 0.44, 0.52, r2=0.17, seg=12)

    def roof(q, odd):
        for i in range(n):
            if i % 2 != odd:
                continue
            a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
            rows = []
            for k in range(9):
                u = k / 8
                r = 0.05 + (R0 - 0.05) * (u ** 1.25)
                z = H * (1 - u) ** 1.12
                rows.append([c + E(a0 + (a1 - a0) * w / 4) * r * (1 + 0.05 * math.sin(PI * w / 4) * u) + Z * z for w in range(5)])
            K.sheet(q, rows, 0.02)
    f.look(lambda q: roof(q, 0))
    p = part('tent', 'chute', f)
    q = Shape()
    roof(q, 1)
    deco(p, 'white', q)
    dr = math.atan2(1, 0.35)                      # the door, to the back
    q = Shape()
    K.skin(q, lambda u, w: (c + E(dr + w * 0.36 * ((u - 0.42) / 0.58) ** 0.8) * (0.05 + (R0 - 0.05) * (u ** 1.25)) * 1.045 + Z * (H * (1 - u) ** 1.12 + 0.012), E(dr)), (0.421, 0.99), (-1, 1), (10, 8), 0.012)
    deco(p, 'black', q)
    q = Shape()
    for a in span(0, 2 * PI, 8)[:-1]:
        a += PI / 8
        q.tube([c + E(a) * 0.86 + Z * 0.12, c + E(a) * 1.1 + Z * 0.0], [0.008, 0.008], seg=4).cyl(c + E(a) * 1.1 + Z * 0.02, 0.018, 0.09, seg=5)
    deco(p, 'wood_b', q)
    deco(p, 'accent', Shape().cyl(c + Z * (H + 0.02), 0.1, 0.06, seg=16))
    scr(p, c + Z * (H + 0.05), Z, True)
    for a in (0.196, 2.553, 5.694):         # in the middle of an orange strip, and none towards the wheel, whose hubcap is behind the tent
        u = E(a)
        h = K.hit(p, c + u * 2 + Z * 0.4, -u)
        scr(p, h[0] + u * 0.004, h[1], min_cx=0.0 if a in (0.196, 5.694) else 0.1)
    for a in (0.6, 3.6):
        o = c + E(a) * 0.45
        anchor(crust_at(o.x, o.y), V(o.x, o.y, T), Z)
    BUSY.append((c.x, c.y, 1.15))
    martian('tailor', V(1.45 + 0.28, 2.95, TZ), 150, 'mars_b', 3, 'smile', None, hands=((-0.2, -0.17, 0.3), (0.2, -0.17, 0.36)), host=crust_at(1.73, 2.95), extra=lambda d: (d('chute', lambda q: K.sheet(q, [[V(-0.26 + 0.44 * i / 5, -0.2 - 0.03 * math.sin(i * 1.9), 0.33 - 0.31 * j / 4) for j in range(5)] for i in range(6)], 0.016)), d('steel', lambda q: q.tube([V(0.2, -0.2, 0.34), V(0.26, -0.24, 0.46)], [0.006, 0.004], seg=4))))
    # ----- and stones that are just stones
    boulder('rock', V(-3.45, 2.65, TZ), 0.48, 'rock', 7.0, crust_at(-3.45, 2.65), 0.62)
    boulder('rock', V(-2.7, 2.95, TZ), 0.3, 'rock_b', 9.0, crust_at(-2.7, 2.95), 0.34)
    boulder('rock', V(0.3, 2.98, TZ), 0.36, 'rock_b', 12.0, crust_at(0.3, 2.98), 0.44)
    boulder('rock', V(3.72, 1.05, TZ), 0.32, 'rock', 15.0, crust_at(3.72, 1.05), 0.4)


# ===================================================================== underground =====================================================================
def den(s, name, m, c, hx, z, look, turn=0.0, h=0.52, mc=0.0, x=0.0):
    """Something in a burrow, drawn around c. The screw is in front, z high; the hidden one is at the back, out of its way."""
    c2 = at_(c, turn) @ V(0, 0.12, 0)
    back = Matrix.Translation(V(0, -0.12, 0))
    p, d = thing(name, m, c2, (hx, 0.302), h, lambda q: place_into(q, look, back), None, turn=turn, mc=mc, at=(x, -0.305, z), n=-Y)
    anchor(s, at_(c2, turn) @ V(0, 0.12, 0) - Z * 0.007, Z, mc)
    return lambda m2, fn, paint=False: d(m2, lambda q: place_into(q, fn, back), paint)




def den_martian(s, name, c, turn=0.0, m='mars', eyes=1, mouth='smile', kind=None, hm='red', hands=HANDS, shield='cloth', extra=None, lid=None, mc=0.0, size=0.92):
    k = Matrix.Scale(size, 4)
    d0 = den(s, name, m, c, 0.17, 0.18, lambda q: place_into(q, lambda t: martian_body(t, hands), k), turn, 0.56, mc)
    d = lambda m2, fn, paint=False: d0(m2, lambda q: place_into(q, fn, k), paint)  # noqa: E731
    dress(d, eyes, mouth, kind, hm, lid, True, extra)
    d0(shield, lambda q: q.cyl(V(0, -0.125, 0.18), 0.145, 0.12, axis=Y, seg=20, bev=0.02))      # an apron or a bag that carries the screw
    return d


def below():
    y = -GY + 0.27
    zf = LIVING[2] + 0.007
    # ----- front left: everybody keeps very quiet, and it's on television
    s = SOIL[0, 0]
    x0 = -GX + LIVING[0]
    d = den(s, 'television', 'wood_b', V(x0 + 0.45, y + 0.02, zf), 0.28, 0.19, lambda q: q.box(V(-0.29, -0.14, 0.05), V(0.29, 0.14, 0.5), 0.03) and [q.cyl(V(k * 0.2, 0, 0.03), 0.02, 0.06, seg=6) for k in (-1, 1)], 16, 0.52, x=0.12)
    d('screen', lambda q: q.box(V(-0.26, -0.155, 0.12), V(0.26, -0.13, 0.47), 0.012))
    d('iron', lambda q: [q.tube([V(0, 0.02, 0.5), V(k * 0.13, 0.02, 0.62)], [0.008, 0.006], seg=4) for k in (-1, 1)] + [q.cyl(V(0.12, -0.155, 0.19), 0.13, 0.05, axis=Y, seg=16, bev=0.01)])

    def news(q):                                  # the rover, live
        bx_ = lambda x0, x1, z0, z1: q.box(V(x0, -0.1575, z0), V(x1, -0.155, z1), 0)  # noqa: E731
        bx_(-0.2, -0.02, 0.27, 0.34)
        bx_(-0.055, -0.035, 0.34, 0.4)
        bx_(-0.08, 0.01, 0.395, 0.435)
        for x in (-0.19, -0.11, -0.03):
            q.cyl(V(x, -0.156, 0.245), 0.032, 0.003, axis=Y, seg=10)
        bx_(-0.25, 0.0, 0.2, 0.21)
    d('black', news, True)
    d = den(s, 'sofa', 'cloth', V(x0 + 1.42, y + 0.02, zf), 0.5, 0.18, lambda q: q.box(V(-0.5, -0.08, 0.04), V(0.5, 0.17, 0.2), 0.04).box(V(-0.5, 0.08, 0.1), V(0.5, 0.2, 0.48), 0.05) and [q.box(V(k * 0.5 - 0.07, -0.1, 0.04), V(k * 0.5 + 0.07, 0.18, 0.31), 0.04) for k in (-1, 1)], 0, 0.6)
    for k, (x, m, ey, sz) in enumerate(((-0.27, 'mars', 1, 0.78), (0.05, 'mars_b', 3, 0.62), (0.31, 'mars', 2, 0.72))):
        g = Matrix.Translation(V(x, 0.0, 0.17)) @ Matrix.Scale(sz, 4)
        h = ((-0.22, -0.1, 0.12), (0.02, -0.2, 0.3)) if k != 1 else ((-0.09, -0.17, 0.27), (0.09, -0.17, 0.27))
        d(m, lambda q: place_into(q, lambda t: martian_body(t, h), g))  # noqa: B023
        martian_face(lambda m2, fn, paint=False: d(m2, lambda q: place_into(q, fn, g), paint), ey, 'none')  # noqa: B023
    d('cloth_b', lambda q: [q.cyl(V(0, -0.13, 0.18), 0.14, 0.1, axis=Y, seg=20, bev=0.02)])
    den_martian(s, 'mother', V(x0 + 2.27, y, zf), 14, 'mars_b', 2, 'flat', 'hair', 'petal', ((-0.24, -0.12, 0.2), (0.01, -0.185, 0.3)), 'red')
    d = den(s, 'lamp', 'copper', V(x0 + 2.87, y + 0.02, zf), 0.17, 0.2, lambda q: q.lathe([(0.0, 0.0), (0.13, 0.0), (0.13, 0.03), (0.02, 0.05), (0.02, 0.42), (0.0, 0.42)], seg=16).cyl(V(0, -0.1, 0.2), 0.135, 0.16, axis=Y, seg=18, bev=0.02), 0, 0.6, 0.1)
    d('lamp', lambda q: q.lathe([(0.0, 0.4), (0.18, 0.4), (0.11, 0.6), (0.0, 0.6)], seg=18))
    # ----- front right: the kitchen, where dinner has just had a hole drilled in it
    s = SOIL[1, 0]
    dx = W(2.53, -2.56).x
    d = den(s, 'pot', 'iron', V(dx, y + 0.02, zf), 0.27, 0.19, lambda q: q.lathe([(0.0, 0.06), (0.21, 0.06), (0.255, 0.12), (0.26, 0.33), (0.28, 0.35), (0.25, 0.36), (0.235, 0.3), (0.0, 0.3)], seg=26) and [K.torus(q, V(k * 0.27, 0, 0.26), 0.045, 0.013, axis=Y, seg=12, ring=5) for k in (-1, 1)], 0, 0.42)
    d('soup', lambda q: q.cyl(V(0, 0, 0.32), 0.24, 0.03, seg=24) and [q.blob(V(a, b, c), (r, r, r * 1.2), seg=7, rings=5) for a, b, c, r in ((0.12, -0.1, 0.42, 0.035), (-0.14, -0.06, 0.44, 0.03), (0.2, 0.02, 0.5, 0.024), (-0.06, -0.14, 0.37, 0.05), (0.05, 0.1, 0.39, 0.06), (-0.22, -0.05, 0.36, 0.04))])
    d('glow', lambda q: [K.leaf(q, V(a, -0.05 + 0.1 * (i % 2), 0.0), V(0.02 * (-1) ** i, 0, 0.09), V(0.035, 0.0, 0)) for i, a in enumerate(span(-0.16, 0.16, 6))])
    d('cloth_b', lambda q: q.cyl(V(0, -0.21, 0.19), 0.14, 0.1, axis=Y, seg=20, bev=0.015))
    q = Shape().cyl(V(dx, y + 0.02, 0.88), 0.05, 0.34, seg=12)
    q.tube([V(dx, y + 0.02, 1.06 - 0.34 * t) + E(t * 16) * 0.062 for t in span(0, 1, 32)], [0.022] * 33, seg=4)
    q.cyl(V(dx, y + 0.02, 0.69), 0.05, 0.08, axis=-Z, r2=0.004, seg=12)
    deco(s, 'steel', q)
    den_martian(s, 'cook', V(dx + 0.72, y, zf), -16, 'mars', 1, 'angry', 'chef', hands=((-0.24, -0.1, 0.52), (0.26, -0.06, 0.46)), shield='white', size=0.86, extra=lambda d: d('steel', lambda q: q.tube([V(-0.24, -0.1, 0.42), V(-0.25, -0.1, 0.66)], [0.012, 0.01], seg=5).blob(V(-0.25, -0.1, 0.69), (0.055, 0.055, 0.04), seg=9, rings=6)))
    d = den(s, 'cupboard', 'wood', V(dx + 1.42, y + 0.02, zf), 0.3, 0.19, lambda q: [q.box(V(-0.31, -0.13, z), V(0.31, 0.14, z + 0.035), 0.006) for z in (0.0, 0.26, 0.5)] + [q.box(V(k * 0.295 - 0.018, -0.13, 0.0), V(k * 0.295 + 0.018, 0.14, 0.53), 0.004) for k in (-1, 1)] + [q.box(V(-0.29, 0.1, 0.0), V(0.29, 0.13, 0.52), 0)] + [q.box(V(-0.29, -0.12, 0.03), V(0.29, -0.09, 0.27), 0.01)], 0, 0.55)
    d('red', lambda q: q.cyl(V(0, -0.15, 0.19), 0.135, 0.07, axis=Y, seg=18, bev=0.01).cyl(V(-0.18, 0, 0.36), 0.06, 0.13, seg=12))
    d('soup', lambda q: q.cyl(V(0.18, 0, 0.35), 0.065, 0.11, seg=12))
    d('clamp', lambda q: q.cyl(V(0.0, 0, 0.37), 0.055, 0.15, seg=12))
    den_martian(s, 'taster', V(dx + 2.07, y, zf), -20, 'mars_b', 3, 'o', None, hands=((-0.17, -0.17, 0.24), (0.2, -0.15, 0.42)), shield='clamp', size=0.8, extra=lambda d: (d('steel', lambda q: q.tube([V(0.2, -0.15, 0.32), V(0.2, -0.16, 0.56)], [0.01, 0.01], seg=5).blob(V(0.2, -0.16, 0.6), (0.035, 0.015, 0.05), seg=8, rings=6))))
    # ----- on the right: the garage
    s = SOIL[1, 1]
    xx = GX - 0.27
    y0 = e_ + GARAGE[0]
    d = den(s, 'saucer', 'saucer', V(xx, y0 + 0.75, zf), 0.55, 0.23, lambda q: q.lathe([(0.0, 0.12), (0.2, 0.12), (0.5, 0.21), (0.57, 0.245), (0.5, 0.28), (0.26, 0.34), (0.0, 0.36)], V(0, 0.18, 0), seg=36) and [q.cyl(V(k * 0.24, 0.16, 0.07), 0.018, 0.14, seg=6) for k in (-1, 1)], 90, 0.6)
    d('glass', lambda q: q.blob(V(0, 0.18, 0.34), (0.25, 0.25, 0.22), seg=20, rings=12))
    d('red', lambda q: [q.blob(V(0, 0.18, 0) + E(a) * 0.5 + Z * 0.247, (0.035, 0.035, 0.03), seg=8, rings=5) for a in span(0, 2 * PI, 12)[:-1]] and q.cyl(V(0, -0.2, 0.23), 0.14, 0.14, axis=Y, seg=20, bev=0.015))
    d('strut', lambda q: q.box(V(-0.1, 0.2, 0.33), V(0.1, 0.3, 0.46), 0.02))
    den_martian(s, 'mechanic', V(xx, y0 + 1.66, zf), 74, 'mars', 2, 'smile', 'cap', 'cloth_b', ((-0.24, -0.12, 0.44), (0.24, -0.12, 0.2)), 'cloth', extra=lambda d: d('steel', lambda q: q.tube([V(-0.24, -0.13, 0.32), V(-0.24, -0.13, 0.58)], [0.016, 0.016], seg=6) and K.torus(q, V(-0.24, -0.13, 0.63), 0.045, 0.017, axis=Y, seg=14, ring=6, a0=-40, a1=220)))
    d = den(s, 'toolbox', 'red', V(xx, y0 + 2.2, zf), 0.2, 0.19, lambda q: q.box(V(-0.2, -0.12, 0.0), V(0.2, 0.12, 0.33), 0.02), 90, 0.45, 0.1)
    d('steel', lambda q: q.tube([V(-0.12, 0, 0.33), V(-0.12, 0, 0.41), V(0.12, 0, 0.41), V(0.12, 0, 0.33)], [0.013] * 4, seg=6).cyl(V(0, -0.14, 0.19), 0.12, 0.05, axis=Y, seg=16, bev=0.01))
    # ----- at the back: the museum of things that fell out of the sky
    s = SOIL[0, 1]
    yb = GY - 0.27
    xr = -e_ - MUSEUM[0]
    K.text(B, s, 'paper', 'MUSEUM', facing(V(xr - 1.57, GY, 1.1), Y), 0.085, 0.008, 0.004, 1.3)

    def plinth(name, x, mc=0.0):
        d = den(s, name, 'paper', V(x, yb, zf), 0.2, 0.18, lambda q: q.box(V(-0.21, -0.14, 0.0), V(0.21, 0.17, 0.24), 0.015), 180, 0.58, mc)
        d('accent', lambda q: q.cyl(V(0, -0.15, 0.18), 0.125, 0.06, axis=Y, seg=18, bev=0.01))
        return d
    d = plinth('exhibit', xr - 0.42)
    d('white', lambda q: q.blob(V(0, 0, 0.385), (0.145, 0.145, 0.145), seg=20, rings=12))
    d('black', lambda q: [q.blob(V(0, 0, 0.385) + v.normalized() * 0.138, (0.045, 0.045, 0.045), seg=6, rings=5, shape=lambda p, v=v.normalized(): p - v * p.dot(v) * 0.75) for v in (V(0, -1, 0.1), V(0.9, -0.3, 0.4), V(-0.9, -0.3, 0.4), V(0, -0.4, 1), V(0.5, -0.6, -0.8), V(-0.5, -0.6, -0.8), V(0, 1, 0.3))])
    d = plinth('exhibit', xr - 1.06)
    d('foil', lambda q: q.cyl(V(0, 0, 0.4), 0.13, 0.1, seg=6))
    d('strut', lambda q: [q.tube([E(a) * 0.1 + Z * 0.38, E(a) * 0.2 + Z * 0.33, E(a) * 0.18 + Z * 0.245], [0.012] * 3, seg=5) for a in span(0, 2 * PI, 3)[:-1]])
    d('body', lambda q: q.lathe([(0.0, 0.0), (0.05, 0.005), (0.11, 0.04), (0.1, 0.045), (0.0, 0.015)], V(0.03, 0, 0.48), seg=18).cyl(V(0.03, 0, 0.46), 0.01, 0.06, seg=5))
    den_martian(s, 'guide', V(xr - 1.72, yb, zf), 172, 'mars_b', 1, 'smile', None, hands=((-0.24, -0.12, 0.2), (0.28, -0.08, 0.42)), shield='cloth', extra=lambda d: (d('red', lambda q: q.prism([V(-0.0, -0.165, 0.235), V(-0.05, -0.17, 0.26), V(-0.05, -0.17, 0.21)], V(0, -0.02, 0)).prism([V(0.0, -0.165, 0.235), V(0.05, -0.17, 0.26), V(0.05, -0.17, 0.21)], V(0, -0.02, 0))), d('wood', lambda q: q.tube([V(0.28, -0.08, 0.4), V(0.46, -0.05, 0.56)], [0.01, 0.006], seg=5))))
    d = plinth('exhibit', xr - 2.36, 0.1)
    d('cloth', lambda q: q.lathe([(0.0, 0.24), (0.085, 0.24), (0.1, 0.3), (0.07, 0.39), (0.0, 0.4)], seg=16))      # a garden gnome, a long way from any garden
    d('egg', lambda q: q.blob(V(0, 0, 0.42), (0.055, 0.055, 0.055), seg=12, rings=8).blob(V(0, -0.06, 0.42), (0.017,) * 3, seg=7, rings=5))
    d('white', lambda q: q.blob(V(0, -0.035, 0.37), (0.06, 0.045, 0.065), seg=10, rings=7))
    d('red', lambda q: q.lathe([(0.0, 0.44), (0.066, 0.44), (0.05, 0.5), (0.02, 0.585), (0.0, 0.6)], seg=14))
    den_martian(s, 'visitor', V(xr - 2.9, yb, zf), 188, 'mars', 3, 'o', 'cap', 'cloth_b', hands=((-0.16, -0.17, 0.32), (0.16, -0.17, 0.32)), shield='clamp', mc=0.05, size=0.84)


# ===================================================================== build =====================================================================
wheels()
suspension()
body()
deck()
generator()
arm()
settle()
ground()
scenery()
front_row()
back_row()
below()
pebbles()
B.join()


def mix(a, b, t):
    t = min(1.0, max(0.0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.34, ao=0.62, edge=0.12, grime=0.1, base=0.98, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20,
                   grain={'wood': ((4, 9, 9), 0.18), 'wood_b': ((4, 9, 9), 0.18), 'sand': ((3, 3, 3), 0.1), 'canvas': ((9, 9, 9), 0.1)})
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH' or o.name.endswith('_proxy') or not o.data.materials:
            continue
        m = o.data.materials[0].name
        if m == 'sand':
            K.tint(o, lambda p, n: mix((1.0, 0.94, 0.88), (0.8, 0.66, 0.6), 0.45 + 1.1 * noise.noise(p * 0.8) + (T - p.z) * 9 - 0.15))
        elif m in ('body', 'wheel', 'foil', 'strut', 'tread'):          # dust: the lower, the redder
            K.tint(o, lambda p, n: mix((1.0, 1.0, 1.0), (0.95, 0.72, 0.58), (2.8 - p.z) * 0.4 + 0.35 * noise.noise(p * 1.9) + 0.12 * n.z) if p.z > T - 0.1 else (1, 1, 1))
        elif m == 'rock':
            K.tint(o, lambda p, n: mix((1.0, 1.0, 1.0), (1.25, 0.95, 0.78), n.z * 0.8))
B.save(ROOT, 'rover')
