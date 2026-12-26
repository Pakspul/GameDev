"""The elephant for Unscrew: it never forgets, but now it has forgotten something. There's a knot in its trunk to remember it by, there are notes
all over it, and the mice in the archive in its head are turning everything over. Everybody in the garden knows, and behaves as if nothing's going on.

Nothing is static: the lawn, the soil and the foundation come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/elephant.blend and exports games/unscrew/real/elephant.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/elephant.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: who is on it, the notes, the ears and the trunk; the head with the archive in it; the back and the flanks, what's in the belly,
the belly; the legs; everybody in the garden; the lawn; and then the lights go on: the party in the cellar. The soil and the foundation last.

No deadlocks, because every screw points up, outwards, or down where nothing is below it (only the foundation):
  * the belly and the insides of the legs are held from above, by screws on the floors in them, never from below or towards another leg;
  * the flanks are screwed above their widest point or just under it, so that those screws look over the edge of the garden;
  * what stands on something hides its anchors.
"""
# ruff: noqa: B023, E731
import math
import os
import random
import sys

import bpy  # noqa: F401
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
import unscrew_rooms as R  # noqa: E402
from unscrew_kit import Shape, Fine, bx, sb, decal, facing, at_, duck  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(21)


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
D2R = math.pi / 180
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, opacity
B = K.Build({
    'skin_e': ('#8fa2b7', 0.85), 'skin_f': ('#73869d', 0.88), 'ear_in': ('#e9a9a6', 0.8), 'nail': ('#e9dfd0', 0.6), 'tusk': ('#fbf3df', 0.4), 'iris': ('#8a5a2c', 0.3), 'meat': ('#efc7bd', 0.85),
    'note': ('#ffdf5a', 0.8), 'note_b': ('#ff9fb6', 0.8), 'note_c': ('#8fdcc6', 0.8), 'rug': ('#b8374f', 0.9), 'rug_b': ('#f0b54a', 0.85),
    'grass': ('#7dae4c', 0.95), 'grass_b': ('#5f9440', 0.95), 'grass_c': ('#a3c65c', 0.95), 'soil': ('#8a5f42', 0.95), 'soil_b': ('#6f4a33', 0.95), 'soil_c': ('#a87a56', 0.95), 'stone': ('#a9a39a', 0.9), 'stone_b': ('#8b857d', 0.9), 'path': ('#dcc9a4', 0.9),
    'leaf': ('#4f8f47', 0.95), 'leaf_b': ('#6cab52', 0.95), 'bark': ('#7a5840', 0.95), 'wood': ('#c29560', 0.8), 'wood_b': ('#966b44', 0.8), 'shed': ('#5c94a6', 0.8), 'roof': ('#c65f45', 0.8), 'trim': ('#fbf6ea', 0.6),
    'bloom': ('#f2674e', 0.8), 'bloom_b': ('#f7c548', 0.8), 'bloom_c': ('#b88be0', 0.8), 'concrete': ('#9aa0a8', 0.9), 'concrete_b': ('#7f858e', 0.9),
    'paint': ('#f8f3e6', 0.6), 'white': ('#fbfaf6', 0.8), 'black': ('#25222b', 0.6), 'dark': ('#3a3540', 0.7), 'steel': ('#8b93a0', 0.42, 0.4), 'iron': ('#4a4d58', 0.6, 0.2), 'brass': ('#d9ab50', 0.34, 0.5), 'red': ('#cf3f3c', 0.5), 'water': ('#7fcbe0', 0.15), 'rubber': ('#2c2a32', 0.9),
    'c_red': ('#c8463f', 0.85), 'c_blue': ('#3a6fae', 0.85), 'c_green': ('#3f9364', 0.85), 'c_plum': ('#8a4a86', 0.85), 'c_teal': ('#2b98a3', 0.8), 'c_yellow': ('#eab13e', 0.8), 'c_pink': ('#e88fa2', 0.85), 'navy': ('#2c3557', 0.85), 'denim': ('#4c6a94', 0.9),
    'skin': ('#e3ab84', 0.7), 'skin_b': ('#8a5a3c', 0.7), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85), 'hair_c': ('#c9c6c2', 0.85),
    'mouse': ('#b9a48e', 0.9), 'mole': ('#4d4650', 0.95), 'pink': ('#efa3a0', 0.75), 'worm': ('#e58f8a', 0.6), 'spikes': ('#6d5240', 0.95), 'pale': ('#efe0cb', 0.9), 'rabbit': ('#d9c8b2', 0.9),
    'fleece': ('#f6efdf', 0.95), 'face': ('#4a4046', 0.8), 'wool': ('#e0566a', 0.95), 'duck': ('#ffd43c', 0.4), 'beak': ('#f28a2b', 0.5), 'cream': ('#fff2df', 0.6), 'cake': ('#d98fa4', 0.7),
    'lamp': ('#ffe2a0', 0.4, 0.0, 1.6), 'lit': ('#ffcf7a', 0.5, 0.0, 1.0), 'fire_b': ('#ffd24a', 0.5, 0.0, 2.0), 'pane': ('#bfe3ea', 0.06, 0.1, 0, 0.3),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
G = 0.006
GAP = 0.007

# ===================================================================== the plan =====================================================================
X0, X1, YY = -4.7, 4.7, 3.25
HZ0, HZ = 0.2, 0.45               # the foundation: the floor of the cellar
LZ0, LZ = 1.52, 1.8               # the lawn
CX, CY = 2.9, 1.75               # the cellar, from -CX to CX and -CY to CY
S = K.Site(B, LZ, GAP, G)
FL = K.Site(B, HZ, GAP, G)


def text(host, m, s, at, d, h, depth=0.012, fat=0.003, spacing=1.05, tilt=0.0):
    fr = facing(at, d) @ Matrix.Rotation(tilt * D2R, 4, 'Z')
    return decal(deco(host, m, K.letters(Shape(), s, fr, h, depth, fat, spacing, curve=2)))


def mouse(d, k=1.0, at=(0, 0, 0), turn=0.0, scarf='c_red', arms=((-0.1, -0.12, 0.2), (0.1, -0.12, 0.2)), m='mouse', eyes=True):
    """A mouse sitting up, 0.45 high for k = 1, looking to -y."""
    fr = at_(at, turn, k)
    I = lambda fn: (lambda q: K.into(q, fn, fr))
    d(m, I(lambda s: K.blend(s, [(V(0, 0.02, 0.13), (0.1, 0.09, 0.13)), (V(0, -0.02, 0.3), (0.075, 0.075, 0.07)), (V(0, -0.1, 0.285), (0.03, 0.05, 0.028))], 0.034)))
    d(m, I(lambda s: [s.cyl(V(e * 0.07, 0.005, 0.385), 0.055, 0.016, axis=Y, seg=14) for e in (-1, 1)] + [s.tube([V(e * 0.07, -0.02, 0.22), V(*a)], [0.03, 0.022], seg=6).blob(V(*a), (0.026,) * 3, seg=6, rings=4) for e, a in zip((-1, 1), arms)]))
    d('pink', I(lambda s: [s.cyl(V(e * 0.07, -0.005, 0.385), 0.038, 0.012, axis=Y, seg=12) for e in (-1, 1)] + [s.blob(V(0, -0.152, 0.29), (0.014,) * 3, seg=6, rings=4), s.tube([V(0.05, 0.08, 0.04), V(0.16, 0.12, 0.05), V(0.2, 0.06, 0.12)], [0.014, 0.011, 0.005], seg=5)]))
    d('black', I(lambda s: [s.blob(V(e * 0.032, -0.082, 0.325), (0.011, 0.009, 0.013) if eyes else (0.014, 0.006, 0.003), seg=6, rings=4) for e in (-1, 1)]))
    if scarf:
        d(scarf, I(lambda s: K.hoop(s, [(0.07, 0), (0.09, 0), (0.09, 0.035), (0.07, 0.035)], V(0, 0, 0.215), seg=14)))


def party_hat(m, z=0.72):
    """For folk(): a pointed hat with a bobble."""
    def f(p, k):
        deco(p, m, Shape().cyl(V(0, 0.01, z + 0.09) * k, 0.07 * k, 0.2 * k, r2=0.006 * k, seg=12))
        deco(p, 'white', Shape().blob(V(0, 0.01, z + 0.2) * k, (0.025 * k,) * 3, seg=7, rings=5))
    return f


def both(*fs):
    def f(p, k):
        for fn in fs:
            fn(p, k)
    return f


def balloon(q, c, r=0.17):
    c = V(*c)
    q.blob(c, (r, r, r * 1.2), seg=14, rings=9).cyl(c - Z * r * 1.24, r * 0.16, r * 0.16, r2=r * 0.05, seg=7)


def gift(p, x, y, z, w, d_, h, m, m2, t=0.0):
    fr = at_((x, y, z), t)
    deco(p, m, Shape().box(V(-w, -d_, 0), V(w, d_, h), 0.01, fr))
    q = Shape().box(V(-0.025, -d_ - 0.006, -0.0), V(0.025, d_ + 0.006, h + 0.006), 0, fr).box(V(-w - 0.006, -0.025, 0.001), V(w + 0.006, 0.025, h + 0.005), 0, fr)
    for e in (-1, 1):
        K.into(q, lambda s: K.torus(s, V(e * 0.05, 0, h + 0.035), 0.036, 0.013, axis=V(0.3 * e, 1, 0), seg=10, ring=4), fr)
    deco(p, m2, q)


# ===================================================================== the foundation and the soil =====================================================================
def foundation():
    FL.layers['ground'] = FL.layers['foundation'] = {}
    xs = (X0, -1.55, 1.55, X1)
    for i, (p, a, b, c, d) in enumerate(FL.slabs('foundation', [(-YY, 0.0, xs), (0.0, YY, xs)], HZ0, HZ, 'concrete', 0.03, 0.55)):
        xm, ym = (a + b) / 2, (c + d) / 2
        for u, v, mc in ((-0.9, -0.8, 0), (0.9, 0.8, 0), (0.0, 0.0, 0.5)):
            scr(p, V(xm + u, ym + v, HZ0), -Z, not mc, mc)
        rb = Shape()
        for v in (-1.35, 1.35):
            sb(rb, a + 0.12, b - 0.12, ym + v - 0.06, ym + v + 0.06, 0.14, HZ0 + 0.02, 0.01)
        for u in (-1.25, 1.25):
            sb(rb, xm + u - 0.06, xm + u + 0.06, c + 0.12, d - 0.12, 0.13, HZ0 + 0.02, 0.01)
        deco(p, 'concrete_b', rb)
        if i == 1:          # somebody left the invitation where the elephant would surely look
            deco(p, 'paint', Shape().box(V(xm - 0.62, ym - 1.0, 0.165), V(xm + 0.62, ym - 0.55, HZ0 + 0.002), 0.008))
            for s, v, h in (('VERRASSING!', -0.84, 0.12), ('NIET VERDER VERTELLEN', -0.65, 0.06)):
                decal(deco(p, 'red', K.letters(Shape(), s, K.frame(V(xm, ym + v, 0.165), X, -Y, -Z), h, 0.006, 0.003, 1.05, curve=2)))
        j = Shape()
        K.joints(j, max(a, -CX), min(b, CX), max(c, -CY), min(d, CY), HZ, 0.5, 0.5, 0.008)
        decal(deco(p, 'concrete_b', j))
        for m in ('c_red', 'c_yellow'):       # confetti: somebody couldn't wait
            q = Shape()
            for _ in range(16):
                x, y, t = RND.uniform(max(a, -CX) + 0.1, min(b, CX) - 0.1), RND.uniform(max(c, -CY) + 0.1, min(d, CY) - 0.1), RND.uniform(0, 3)
                w = V(math.cos(t), math.sin(t), 0) * 0.022
                q.bm.faces.new([q.bm.verts.new(V(x, y, HZ + 0.004) + v) for v in (-w, V(w.y, -w.x, 0), w, V(-w.y, w.x, 0))])
            decal(deco(p, m, q))


SOIL = {}


def soil():
    z0, z1 = HZ + GAP, LZ0 - GAP
    # name: (x0, x1, y0, y1, the side with the burrow, u0, u1), sides: 0 front, 1 right, 2 back, 3 left
    for nm, x0, x1, y0, y1, side, u0, u1 in (('fl', X0, -0.4 - G, -YY, -CY, 0, 0.75, 3.55), ('fr', -0.4 + G, X1, -YY, -CY, 0, 1.4, 4.2), ('bl', X0, 0.4 - G, CY, YY, 2, 1.0, 3.7), ('br', 0.4 + G, X1, CY, YY, 2, 0.8, 3.4), ('l', X0, -CX, -CY + G, CY - G, 3, 0.62, 2.36), ('r', CX, X1, -CY + G, CY - G, 1, 0.62, 2.36)):
        o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        f = Fine()
        bw = K.hollow(f, o, side, z0, z1, u0, u1, 0.6, 1.38, 0.85, 0.075, True)
        p = part('soil', 'soil', f)
        SOIL[nm] = p, bw
        faces = {'fl': (0, 3), 'fr': (0, 1), 'bl': (2, 3), 'br': (1, 2), 'l': (3,), 'r': (1,)}[nm]
        for s in faces:
            a, b = V(*o[s], 0), V(*o[(s + 1) % 4], 0)
            ex = (b - a).normalized()
            n = ex.cross(Z)
            ln = (b - a).length
            K.soil_face(B, p, a, ex, ln, n, z0, z1, RND, (lambda u, z: u0 - 0.12 < u < u1 + 0.12) if s == side else None, stones=('stone', 'stone_b'))
            if s == side:
                for u, mc in ((u0 - 0.38, 0), (u1 + 0.38, 0.25)):
                    if 0.22 < u < ln - 0.22:
                        scr(p, a + ex * u + Z * 0.98, n, not mc, mc)
            else:
                [scr(p, a + ex * ln * w + Z * 0.98, n, False, mc) for w, mc in ((0.35, 0.2), (0.72, 0.5))]
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        n = (Y, -X, -Y, X)[side]
        c = V(xm, ym, 0) + n * 0.45
        for k in (-1, 1):
            q = c + ex_of(side) * (1.1 if side == 2 else 0.7) * k
            anchor(p, V(q.x, q.y, z1), Z, 0 if k < 0 else 0.3)
        q = c + ex_of(side) * 0.1
        anchor(FL.at(q.x, q.y), V(q.x, q.y, HZ), Z)


def ex_of(side):
    return (X, Y, X, Y)[side]


def burrow(nm, u, zf=0.6):
    """The place of somebody in the burrow of block nm, u along its back wall, and which way it looks."""
    p, bw = SOIL[nm]
    n = bw.to_3x3() @ Z
    o = bw @ V(u, 0, 0.85 - 0.24)
    return p, V(o.x, o.y, zf), math.degrees(math.atan2(n.x, -n.y))


def dens():
    def den(name, m, nm, u, hx, z, look, t=0.0, h=0.56):
        p, c, a = burrow(nm, u)
        q, g, d = K.den(B, p, name, m, c, hx, z, look, a + t, h, GAP)
        return q, g, d
    slab = lambda w: (lambda q: q.box(V(-w, -0.25, 0), V(w, 0.25, 0.05), 0.012).box(V(-0.12, -0.3, 0.08), V(0.12, -0.18, 0.27), 0.02).box(V(-0.12, -0.24, 0.02), V(0.12, -0.18, 0.2), 0.01))
    # ---- front left: the ants have a cake of their own, and carry it in
    q, g, d = den('ants_with_cake', 'wood', 'fl', -0.6, 0.55, 0.18, slab(0.5))
    d('cream', lambda s: s.cyl(V(0, 0.06, 0.33), 0.24, 0.13, seg=24, bev=0.015).cyl(V(0, 0.06, 0.455), 0.16, 0.12, seg=20, bev=0.015))
    d('cake', lambda s: K.torus(s, V(0, 0.06, 0.39), 0.235, 0.022, seg=24, ring=6).cyl(V(0, 0.06, 0.52), 0.155, 0.02, seg=20))
    d('red', lambda s: s.blob(V(0, 0.06, 0.56), (0.05,) * 3, seg=10, rings=7))
    d('black', lambda s: [ant(s, V(-0.36 + 0.24 * i, 0.06 - 0.02 * (i % 2), 0.14), 0.9, 90) for i in range(4)])
    q, g, d = den('ant_with_a_flag', 'stone', 'fl', 0.75, 0.3, 0.18, slab(0.3), -15)
    d('black', lambda s: ant(s, V(0.02, 0.03, 0.17), 1.7, -90))
    d('wood', lambda s: s.cyl(V(-0.2, 0.02, 0.32), 0.012, 0.5, seg=6))
    d('c_red', lambda s: s.prism([V(-0.2, 0.02, 0.56), V(-0.2, 0.02, 0.4), V(0.06, 0.02, 0.48)], Y * 0.012))
    # ---- front right: a worm with a knot in it, and it has forgotten why too
    q, g, d = den('worm_with_a_knot', 'stone', 'fr', -0.55, 0.45, 0.18, slab(0.42))
    kn = knot_points(0.062, 24)
    pts = [V(-0.42, 0.1, 0.12), V(-0.3, 0.1, 0.12), V(-0.2, 0.09, 0.17), V(-0.14, 0.08, 0.24)] + [V(0.04 + v_ * 0.9, 0.05 + w_, 0.31 - u_) for u_, v_, w_ in [(p.x, p.y, p.z) for p in kn]] + [V(0.24, 0.06, 0.26), V(0.34, 0.02, 0.38), V(0.34, -0.06, 0.5)]
    d('worm', lambda s: s.tube(*K.flowing(pts, [0.03] + [0.055] * (len(pts) - 2) + [0.05], 2), seg=9).blob(V(0.34, -0.09, 0.51), (0.062, 0.07, 0.06), seg=12, rings=8))
    d('black', lambda s: [s.blob(V(0.34 + e * 0.028, -0.148, 0.53), (0.011, 0.008, 0.013), seg=6, rings=4) for e in (-1, 1)])
    d('note', lambda s: s.box(V(-0.4, -0.0, 0.14), V(-0.18, 0.012, 0.36), 0.002, Matrix.Rotation(0.12, 4, 'X')))
    q, g, d = den('beetle_archivist', 'wood_b', 'fr', 0.72, 0.42, 0.18, lambda s: s.box(V(-0.4, -0.12, 0.0), V(0.4, 0.26, 0.34), 0.012).box(V(-0.12, -0.3, 0.08), V(0.12, -0.1, 0.27), 0.02))
    d('trim', lambda s: [s.box(V(-0.37 + 0.255 * i, -0.13, 0.03 + 0.105 * j), V(-0.145 + 0.255 * i, -0.115, 0.115 + 0.105 * j), 0.004) for i in range(3) for j in range(3) if not (i == 1 and j < 3)])
    d('c_green', lambda s: s.blob(V(0.1, 0.06, 0.44), (0.17, 0.12, 0.11), seg=14, rings=9))
    d('black', lambda s: s.blob(V(-0.08, 0.05, 0.44), (0.08, 0.08, 0.075), seg=10, rings=7).box(V(-0.07, 0.055, 0.5), V(0.27, 0.065, 0.552), 0) and [s.tube([V(-0.12, 0.03 * e + 0.05, 0.5), V(-0.18, 0.07 * e + 0.05, 0.6)], [0.008, 0.005], seg=4) for e in (-1, 1)] + [s.tube([V(0.02 + 0.1 * i, -0.05, 0.42), V(0.02 + 0.1 * i, -0.12, 0.35)], [0.012, 0.008], seg=5) for i in range(3)])
    # ---- back left: moles with a map, who dug in the wrong direction with the present
    for u, t, scarf, x in ((-0.85, 20, 'c_yellow', 0), (0.0, -10, 'c_blue', 1)):
        q, g, d = den('mole', 'soil_c', 'bl', u, 0.24, 0.18, slab(0.24), t)
        d('mole', lambda s: K.blend(s, [(V(0, 0.06, 0.2), (0.14, 0.13, 0.17)), (V(0, 0.0, 0.42), (0.1, 0.1, 0.085)), (V(0, -0.09, 0.4), (0.045, 0.08, 0.04))], 0.036))
        d('pink', lambda s: [s.blob(V(0, -0.17, 0.405), (0.024,) * 3, seg=8, rings=5)] + [s.blob(V(e * 0.15, -0.14, 0.3), (0.05, 0.03, 0.04), seg=8, rings=5) for e in (-1, 1)])
        d(scarf, lambda s: s.lathe([(0.105, 0.44), (0.1, 0.5), (0.05, 0.54), (0.01, 0.55)], V(0, 0.01, 0), seg=16).cyl(V(0, -0.02, 0.45), 0.12, 0.012, seg=16))
        if x:
            d('lamp', lambda s: s.cyl(V(0, -0.1, 0.5), 0.035, 0.03, axis=Y, seg=12))
            d('paint', lambda s: K.sheet(s, [[V(-0.2 + 0.1 * i, -0.19 + 0.02 * (i % 2), 0.2 + 0.09 * j) for j in range(3)] for i in range(5)], 0.008))
            d('red', lambda s: K.bar(s, V(-0.06, -0.205, 0.26), V(0.04, -0.205, 0.35), 0.016))
        else:
            d('steel', lambda s: s.tube([V(0.2, -0.16, 0.02), V(0.16, -0.16, 0.55)], [0.014] * 2, seg=6).box(V(0.13, -0.18, 0.5), V(0.19, -0.14, 0.52), 0))
    q, g, d = den('lost_present', 'c_pink', 'bl', 0.85, 0.24, 0.2, lambda s: s.box(V(-0.22, -0.28, 0), V(0.22, 0.22, 0.4), 0.012))
    d('c_teal', lambda s: s.box(V(-0.03, -0.288, -0.0), V(0.03, 0.23, 0.408), 0).box(V(-0.228, -0.06, 0.0), V(0.228, 0.0, 0.407), 0) and [K.torus(s, V(e * 0.07, -0.03, 0.44), 0.05, 0.018, axis=V(0.3 * e, 1, 0), seg=12, ring=5) for e in (-1, 1)])
    # ---- back right: a hedgehog who blows up the balloons. It keeps going wrong
    q, g, d = den('hedgehog_with_balloon', 'wood_b', 'br', -0.5, 0.34, 0.18, slab(0.32), 10)
    r = random.Random(5)
    d('pale', lambda s: K.blend(s, [(V(0, 0.05, 0.2), (0.14, 0.12, 0.15)), (V(0, -0.03, 0.4), (0.095, 0.095, 0.085)), (V(0, -0.12, 0.385), (0.035, 0.06, 0.03))], 0.036))
    def spikes(s):
        for _ in range(60):
            a, b = r.uniform(-0.35, math.pi + 0.35), r.uniform(-0.7, 1.35)
            n = V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
            c = V(0, 0.04, 0.29) + V(n.x * 0.14, n.y * 0.13, n.z * 0.2)
            s.cyl(c + n * 0.03, 0.024, 0.1, axis=n + Z * 0.2, r2=0.002, seg=4, smooth=False)
    d('spikes', spikes)
    d('black', lambda s: [s.blob(V(e * 0.042, -0.105, 0.435), (0.013, 0.01, 0.015), seg=6, rings=4) for e in (-1, 1)] + [s.blob(V(0, -0.185, 0.395), (0.017,) * 3, seg=7, rings=5)])
    d('c_red', lambda s: s.blob(V(0.0, -0.2, 0.28), (0.1, 0.06, 0.09), seg=12, rings=8))
    q, g, d = den('burst_balloons', 'stone', 'br', 0.55, 0.36, 0.18, slab(0.34), -8)
    for m, u in (('c_blue', -0.18), ('c_yellow', 0.0), ('c_pink', 0.18)):
        d(m, lambda s: K.sheet(s, [[V(u + 0.075 * math.cos(a) * w, 0.03 + 0.09 * math.sin(a) * w, 0.075 + 0.03 * math.sin(3 * a) * w) for w in (0.1, 0.6, 1.0)] for a in K.span(0, 6.2, 9)], 0.012))
    d('c_teal', lambda s: balloon(s, (0.2, 0.12, 0.38), 0.12))
    d('wood', lambda s: s.cyl(V(-0.22, 0.12, 0.2), 0.05, 0.3, seg=12).cyl(V(-0.22, 0.12, 0.42), 0.012, 0.16, seg=6).box(V(-0.29, 0.1, 0.49), V(-0.15, 0.14, 0.51), 0.004))
    # ---- left: the hare is asleep, with the alarm clock set to seven. In the evening, or was it the morning
    q, g, d = den('sleeper', 'wood', 'l', -0.05, 0.62, 0.18, lambda s: s.box(V(-0.6, -0.24, 0.05), V(0.6, 0.25, 0.16), 0.02).box(V(0.56, -0.26, 0), V(0.62, 0.26, 0.42), 0.012).box(V(-0.62, -0.26, 0), V(-0.56, 0.26, 0.28), 0.012).box(V(-0.12, -0.3, 0.06), V(0.12, -0.2, 0.28), 0.02))
    d('white', lambda s: K.pillow(s, V(0.38, 0, 0.21), (0.3, 0.4, 0.1), None, 10))
    d('rabbit', lambda s: K.blend(s, [(V(0.36, 0, 0.32), (0.11, 0.1, 0.085)), (V(0.33, -0.09, 0.3), (0.045, 0.05, 0.04))], 0.034) and [s.tube([V(0.44, e * 0.05 + 0.01, 0.36), V(0.56, e * 0.08, 0.4), V(0.62, e * 0.12, 0.3)], [0.026, 0.034, 0.014], seg=7) for e in (-1, 1)])
    d('black', lambda s: [s.blob(V(0.33 + e * 0.045, -0.09, 0.345), (0.018, 0.008, 0.005), seg=6, rings=4) for e in (-1, 1)] + [s.blob(V(0.32, -0.135, 0.31), (0.012,) * 3, seg=6, rings=4)])
    d('c_blue', lambda s: K.sheet(s, [[V(-0.55 + 0.8 * i / 10, v, 0.17 + h * (0.6 + 0.4 * math.sin(math.pi * i / 10))) for v, h in ((-0.26, -0.04), (-0.22, 0.1), (-0.08, 0.17), (0.08, 0.17), (0.22, 0.08))] for i in range(11)], 0.03))
    d('paint', lambda s: [s.box(V(-0.5 + 0.18 * i, -0.285, 0.14), V(-0.42 + 0.18 * i, -0.275, 0.21), 0) for i in range(4)])
    # ---- right: the snail set out with the invitation in spring
    q, g, d = den('snail_with_post', 'grass_b', 'r', 0.05, 0.5, 0.18, slab(0.48))
    d('pale', lambda s: s.tube([V(-0.36, 0.02, 0.09), V(0.1, 0.0, 0.1), V(0.28, -0.02, 0.17), V(0.32, -0.04, 0.32)], [0.03, 0.085, 0.075, 0.06], seg=9) and [s.tube([V(0.33, -0.04 + e * 0.03, 0.36), V(0.38, -0.05 + e * 0.07, 0.48)], [0.012, 0.01], seg=5).blob(V(0.38, -0.05 + e * 0.07, 0.49), (0.02,) * 3, seg=7, rings=5) for e in (-1, 1)])
    d('c_yellow', lambda s: K.torus(s, V(-0.1, 0.02, 0.28), 0.12, 0.085, axis=Y, seg=20, ring=9).blob(V(-0.1, 0.02, 0.28), (0.09, 0.11, 0.09), seg=12, rings=8))
    d('paint', lambda s: s.box(V(0.02, -0.17, 0.12), V(0.26, -0.155, 0.27), 0.002))
    d('red', lambda s: K.heart(s, facing(V(0.14, -0.171, 0.195), -Y), 0.03, 0.006))


def ant(s, c, k=1.0, turn=0.0):
    """An ant looking to -y before it is turned."""
    fr = at_(c, turn, k)
    K.into(s, lambda q: q.blob(V(0, 0.09, 0.02), (0.045, 0.065, 0.045), seg=8, rings=5).blob(V(0, 0.0, 0.01), (0.03, 0.04, 0.03), seg=7, rings=4).blob(V(0, -0.075, 0.03), (0.036, 0.038, 0.034), seg=8, rings=5) and [q.tube([V(e * 0.02, v, 0.0), V(e * 0.07, v * 1.6, 0.03), V(e * 0.09, v * 2.0, -0.055)], [0.008, 0.007, 0.004], seg=4) for e in (-1, 1) for v in (-0.03, 0.0, 0.03)] and [q.tube([V(e * 0.015, -0.1, 0.05), V(e * 0.04, -0.14, 0.09)], [0.005, 0.004], seg=4) for e in (-1, 1)], fr)


def round_(q):
    """Smooth shading for tubes that are looked at from close by."""
    for f in q.bm.faces:
        f.smooth = len(f.verts) == 4
    return q


def knot_points(s, n=30, cut=0.32):
    """An overhand knot: a trefoil cut open at one side. x runs down, y across, z towards you; it goes in at the top and out at the bottom."""
    out = []
    for i in range(n + 1):
        t = math.pi + cut + (2 * math.pi - 2 * cut) * i / n
        a, b, c = math.sin(t) + 2 * math.sin(2 * t), math.cos(t) - 2 * math.cos(2 * t), -math.sin(3 * t)
        out.append(V(a * s, (b + 3) * s, c * s * 1.25))
    if out[0].x > out[-1].x:
        out = [V(-p.x, p.y, p.z) for p in out]
    return out


# ===================================================================== the party =====================================================================
def cellar():
    st = lambda name, m, x, y, half, h, look, **k: FL.stand(name, m, x, y, half, h, look, **k)
    # the table with the cake
    p, d = st('party_table', 'white', 0.1, 0.15, (0.75, 0.4), 0.36, lambda q: K.sheet(q, [[V(sx * (0.72 + 0.04 * (j / 3) ** 2), sy * (0.38 + 0.03 * (j / 3) ** 2), 0.36 - 0.24 * j / 3) for j in range(4)] for sx, sy in ((-1, -1), (-0.4, -1), (0.4, -1), (1, -1), (1, 0), (1, 1), (0.4, 1), (-0.4, 1), (-1, 1), (-1, 0), (-1, -1))], 0.012) and q.box(V(-0.72, -0.38, 0.32), V(0.72, 0.38, 0.36), 0.01), at=(-0.55, 0.08, 0.36))
    d('wood_b', lambda q: [q.box(V(sx * 0.62 - 0.03, sy * 0.3 - 0.03, 0), V(sx * 0.62 + 0.03, sy * 0.3 + 0.03, 0.33), 0) for sx in (-1, 1) for sy in (-1, 1)])
    d('c_red', lambda q: [q.cyl(V(0.62, -0.25 + 0.17 * k, 0.4), 0.03, 0.08, r2=0.036, seg=9) for k in range(3)])
    d('c_teal', lambda q: [q.cyl(V(-0.58 + 0.2 * k, -0.22, 0.365), 0.075, 0.012, seg=14) for k in range(2)])
    q, e = K.thing(B, 'birthday_cake', 'cream', V(0.12, 0.2, HZ + GAP * 2 + 0.36), (0.3, 0.3), 0.36, lambda s: s.cyl(V(0, 0, 0.09), 0.3, 0.18, seg=30, bev=0.02).cyl(V(0, 0, 0.27), 0.21, 0.18, seg=26, bev=0.02), p)
    e('cake', lambda s: K.torus(s, V(0, 0, 0.18), 0.29, 0.024, seg=30, ring=6) and K.torus(s, V(0, 0, 0.02), 0.3, 0.022, seg=30, ring=6).cyl(V(0, 0, 0.355), 0.2, 0.014, seg=26))
    e('red', lambda s: [s.blob(V(0.25 * math.cos(a), 0.25 * math.sin(a), 0.2), (0.028,) * 3, seg=7, rings=5) for a in (math.pi * j / 4 for j in range(8))])
    e('c_blue', lambda s: [s.cyl(V(0.14 * math.cos(a), 0.14 * math.sin(a), 0.42), 0.012, 0.13, seg=6) for a in (math.pi * j / 3.5 for j in range(7))])
    # an elephant in icing
    e('skin_f', lambda s: s.blob(V(0, -0.305, 0.1), (0.07, 0.02, 0.05), seg=10, rings=6).blob(V(0.065, -0.305, 0.13), (0.04, 0.02, 0.035), seg=9, rings=6).tube([V(0.09, -0.31, 0.13), V(0.115, -0.315, 0.1), V(0.115, -0.315, 0.05)], [0.016, 0.013, 0.009], seg=6))
    shh = ((0.02, -0.12, 0.6), (0.16, -0.08, 0.38))         # a finger on the lips
    up = ((-0.2, -0.04, 0.74), (0.2, -0.04, 0.74))

    def horn(m):
        return lambda p, k: deco(p, m, Shape().cyl(V(0.01, -0.21, 0.6) * k, 0.008 * k, 0.24 * k, axis=-Y, r2=0.035 * k, seg=9))
    FL.folk('light_switch', 'c_yellow', 'denim', -2.45, 0.0, -105, 0.62, 'hair', 'short', ((-0.05, -0.12, 0.6), (0.19, -0.2, 0.52)), party_hat('c_red'))
    FL.folk('guest', 'c_red', 'c_red', -1.25, 0.25, 70, 0.6, 'hair_b', 'long', shh, party_hat('c_teal'))
    FL.folk('guest', 'c_blue', 'navy', -0.4, 1.08, 5, 0.64, 'hair', 'short', up, both(party_hat('c_yellow'), lambda p, k: deco(p, 'c_pink', K.torus(Shape(), V(0, 0, 0.55) * k, 0.1 * k, 0.03 * k, seg=16, ring=6))))
    FL.folk('guest', 'c_green', 'wood_b', 0.65, 1.12, -12, 0.62, 'hair_c', 'bun', shh, party_hat('c_plum'))
    FL.folk('guest', 'c_plum', 'c_plum', 1.35, 0.3, -72, 0.58, 'hair_b', 'tails', ((-0.02, -0.14, 0.58), (0.17, -0.1, 0.4)), both(party_hat('c_green'), horn('c_red')))
    # its hat. They've measured it from memory
    p, d = st('hat_for_an_elephant', 'c_yellow', -1.75, 1.05, (0.32, 0.32), 0.86, lambda q: q.lathe([(0.32, 0), (0.33, 0.03), (0.04, 0.76), (0.004, 0.78)], V(0, 0, 0), seg=28), at=(0, 0, 0.86))
    d('white', lambda q: q.blob(V(0, 0, 0.8), (0.07,) * 3, seg=10, rings=7))
    d('c_red', lambda q: [q.cyl(V(0.33 * (1 - z / 0.8) * math.cos(a), 0.33 * (1 - z / 0.8) * math.sin(a), z), 0.045, 0.02, axis=V(math.cos(a), math.sin(a), 0.4), seg=10) for z, a in ((0.12, -1.6), (0.14, 0.2), (0.3, -0.7), (0.3, 1.2), (0.32, -2.4), (0.5, -1.5), (0.5, 0.5), (0.13, 2.4))])
    p, d = st('hooray', 'c_blue', 1.75, 1.12, (0.62, 0.17), 0.66, lambda q: q.box(V(-0.6, -0.02, 0.34), V(0.6, 0.02, 0.62), 0.01).box(V(-0.56, -0.15, 0), V(0.56, 0.15, 0.03), 0.006).box(V(-0.52, -0.02, 0), V(-0.48, 0.02, 0.36), 0).box(V(0.48, -0.02, 0), V(0.52, 0.02, 0.36), 0).box(V(-0.12, -0.08, 0.55), V(0.12, 0.08, 0.64), 0.008), at=(0, 0, 0.64), turn=-14)
    g = at_((1.75, 1.12, HZ + GAP), -14)
    text(p, 'c_yellow', 'HIEP HIEP', g @ V(0, -0.022, 0.46), g.to_3x3() @ -Y, 0.13, 0.014, 0.004)
    # the band, holding its breath
    p, d = st('drum', 'c_red', -1.0, -1.15, (0.25, 0.24), 0.4, lambda q: q.cyl(V(0, 0, 0.22), 0.23, 0.3, seg=24), at=(0, 0, 0.4))
    d('white', lambda q: q.cyl(V(0, 0, 0.375), 0.22, 0.02, seg=24))
    d('brass', lambda q: [K.torus(q, V(0, 0, z), 0.232, 0.016, seg=24, ring=6) for z in (0.09, 0.36)])
    d('wood', lambda q: [q.tube([V(-0.18, e * 0.04 - 0.05, 0.42), V(0.12, e * 0.1 - 0.05, 0.41)], [0.011] * 2, seg=6) for e in (-1, 1)])
    FL.folk('drummer', 'navy', 'navy', -1.62, -1.12, 80, 0.56, 'hair_c', 'short', ((-0.14, -0.2, 0.5), (0.02, -0.13, 0.57)), party_hat('c_yellow'))
    p, d = st('gramophone', 'wood', 0.1, -1.15, (0.24, 0.22), 0.24, lambda q: q.box(V(-0.24, -0.2, 0), V(0.24, 0.2, 0.2), 0.02), at=(0.08, -0.04, 0.24), turn=15)
    d('black', lambda q: q.cyl(V(0.08, -0.04, 0.215), 0.15, 0.02, seg=24))
    d('brass', lambda q: q.tube(*K.flowing([V(-0.14, 0.12, 0.2), V(-0.15, 0.14, 0.42), V(-0.12, 0.06, 0.52)], [0.018, 0.02, 0.03], 3), seg=8) and K.turned(q, [(0.03, 0), (0.05, 0.08), (0.1, 0.17), (0.2, 0.24), (0.21, 0.245), (0.1, 0.19), (0.02, 0.1)], V(-0.13, 0.08, 0.5), axis=V(0.25, -0.9, 0.55), seg=20))
    p, d = st('heap_of_presents', 'c_teal', 1.15, -1.1, (0.34, 0.28), 0.56, lambda q: q.box(V(-0.3, -0.24, 0), V(0.3, 0.24, 0.28), 0.012), at=(0.02, 0.02, 0.62), turn=-12)
    g = at_((1.15, -1.1, HZ + GAP), -12)
    d('c_yellow', lambda q: q.box(V(-0.03, -0.247, 0), V(0.03, 0.247, 0.286), 0).box(V(-0.307, -0.03, 0), V(0.307, 0.03, 0.285), 0))
    o = g @ V(0.0, 0.0, 0.287)
    gift(p, o.x, o.y, o.z, 0.2, 0.17, 0.2, 'c_red', 'paint', 14)
    o = g @ V(0.02, 0.02, 0.487)
    gift(p, o.x, o.y, o.z, 0.11, 0.1, 0.12, 'c_plum', 'c_yellow', -10)
    p, d = st('elephant_sized_present', 'paint', 2.4, 0.1, (0.3, 0.36), 0.74, lambda q: q.lathe([(0.27, 0), (0.3, 0.06), (0.29, 0.6), (0.24, 0.7), (0.06, 0.73)], V(0, 0, 0), seg=26), at=(0, 0, 0.74))
    d('c_red', lambda q: [K.torus(q, V(0, 0, z), 0.296, 0.022, seg=26, ring=6) for z in (0.2, 0.45)] + [K.torus(q, V(e * 0.1, -0.25, 0.63), 0.07, 0.022, axis=V(0.3 * e, 1, 0), seg=14, ring=5) for e in (-1, 1)])
    text(p, 'c_blue', 'VOOR DE SLURF', V(2.4, 0.1 - 0.298, HZ + GAP + 0.33), -Y, 0.062, 0.02, 0.002, 0.95)
    p, d = st('balloons', 'stone_b', 2.3, -0.95, (0.17, 0.17), 0.2, lambda q: q.cyl(V(0, 0, 0.05), 0.15, 0.1, r2=0.1, seg=14), at=(0, 0, 0.86))
    for m, c in (('c_red', (0.12, 0.05, 0.62)), ('c_yellow', (-0.12, 0.1, 0.66)), ('c_blue', (0.0, -0.13, 0.7))):
        d(m, lambda q: balloon(q, c, 0.13))
        d('white', lambda q: q.tube([V(0, 0, 0.08), V(c[0], c[1], c[2] - 0.15)], [0.005] * 2, seg=4))
    p, d = st('duck_in_a_hat', 'c_blue', -2.4, -1.15, (0.22, 0.22), 0.5, lambda q: q.cyl(V(0, 0, 0.08), 0.2, 0.16, seg=20, bev=0.02), turn=70, at=(0, -0.05, 0.62))
    duck(d, 0.9, (0, 0.02, 0.15), 'duck')
    d('c_pink', lambda q: q.cyl(V(0, -0.045, 0.56), 0.06, 0.16, r2=0.005, seg=12))
    # bunting on the walls, on the soil round it
    for nm, a, ex, n, ln in (('bl', V(-CX, CY, 0), X, -Y, CX + 0.4 - G), ('br', V(0.4 + G, CY, 0), X, -Y, CX - 0.4 - G), ('fl', V(-CX, -CY, 0), X, Y, CX - 0.4 - G), ('fr', V(-0.4 + G, -CY, 0), X, Y, CX + 0.4 - G)):
        N = max(3, round(ln / 0.26))
        z = lambda u: 1.36 - 0.1 * math.sin(math.pi * ((u / ln * 2) % 1.0))
        for k, m in enumerate(('c_red', 'c_yellow', 'c_teal')):
            q = Shape()
            for i in range(k, N, 3):
                u0, u1 = ln * (i + 0.12) / N, ln * (i + 0.88) / N
                q.prism([a + ex * u0 + Z * z(u0) + n * 0.012, a + ex * u1 + Z * z(u1) + n * 0.012, a + ex * (u0 + u1) / 2 + Z * (z((u0 + u1) / 2) - 0.2) + n * 0.012], n * 0.01)
            deco(SOIL[nm][0], m, q)


# ===================================================================== the lawn =====================================================================
LEGS = {'front_right': (0.12, -0.71), 'front_left': (0.12, 0.71), 'hind_right': (-2.3, -0.71), 'hind_left': (-2.3, 0.71)}


def lawn():
    S.layers['ground'] = S.layers['lawn'] = {}
    xs = (X0, -1.5, 1.7, X1)
    for i, (p, a, b, c, d) in enumerate(S.slabs('lawn', [(-YY, 0.0, xs), (0.0, YY, xs)], LZ0, LZ, 'grass', 0.03, 0.4)):
        xm, ym = (a + b) / 2, (c + d) / 2
        sy = -1 if i < 3 else 1
        yo = c if i < 3 else d
        zm = (LZ0 + LZ) / 2
        for u, mc in ((-0.7, 0), (0.7, 0.3)):
            scr(p, V(xm + u, yo, zm), Y * sy, not mc, mc)
        if i % 3 != 1:
            sx = -1 if i % 3 == 0 else 1
            scr(p, V(a if sx < 0 else b, ym, zm), X * sx, False, 0.15)
        # grass in two lengths, over the edges as well, and flowers in it
        g1, g2, g3, f1, f2 = (Shape() for _ in range(5))
        n = round((b - a) * (d - c) * 6)
        ps = [V(RND.uniform(a + 0.08, b - 0.08), RND.uniform(c + 0.08, d - 0.08), LZ) for _ in range(2 * n)]
        ps = [q for q in ps if all((q.x - x) ** 2 + (q.y - y) ** 2 > 0.5 for x, y in LEGS.values()) and not on_path(q)]
        K.tufts(g1, ps[:len(ps) // 2], RND, (0.05, 0.12), 5, 0.012)
        K.tufts(g2, ps[len(ps) // 2:], RND, (0.05, 0.13), 5, 0.012)
        edges = [(V(a, yo, LZ), X, b - a, Y * sy)] + ([(V(a if i % 3 == 0 else b, c, LZ), Y, d - c, X * (-1 if i % 3 == 0 else 1))] if i % 3 != 1 else [])
        for o, ex, ln, m in edges:
            for _ in range(round(ln * 13)):
                q = o + ex * RND.uniform(0.02, ln - 0.02) - m * 0.012
                w = ex * 0.02
                g3.bm.faces.new([g3.bm.verts.new(v) for v in (q - w, q + w, q + m * 0.05 - Z * RND.uniform(0.04, 0.12) + ex * RND.uniform(-0.02, 0.02))])
        for k, q in enumerate(ps[::6]):
            for r in range(5):
                t = r * math.pi / 2.5
                v = V(math.cos(t), math.sin(t), 0)
                K.leaf((f1, f2)[k % 2], q + v * 0.028 + Z * 0.08, v * 0.028 + Z * 0.006, V(-v.y, v.x, 0) * 0.015)
        for m, q in (('grass_b', g1), ('grass_c', g2), ('grass_b', g3), ('white', f1), ('bloom_b', f2)):
            if q.bm.faces:
                deco(p, m, q)
            else:
                q.bm.free()
        # stepping stones to the shed
        st = Shape()
        for x, y in PATH:
            if a < x < b and c < y < d:
                st.cyl(V(x, y, LZ + 0.006), 0.21, 0.024, seg=11, bev=0.006)
        if st.bm.faces:
            deco(p, 'path', st)
        else:
            st.bm.free()


PATH = ((2.0, -1.55), (2.42, -1.12), (2.72, -0.62), (2.9, -0.08), (3.02, 0.46), (3.1, 1.0))


def on_path(q):
    return any((q.x - x) ** 2 + (q.y - y) ** 2 < 0.07 for x, y in PATH)


# ===================================================================== the elephant =====================================================================
BODY = K.Limb([(V(-3.2, 0, 4.72), 0.62, 0.72), (V(-2.95, 0, 4.76), 1.0, 1.08), (V(-2.4, 0, 4.82), 1.28, 1.34), (V(-1.4, 0, 4.86), 1.38, 1.44), (V(-0.4, 0, 4.88), 1.33, 1.4), (V(0.3, 0, 4.94), 1.2, 1.28), (V(0.85, 0, 5.0), 0.98, 1.06)], -Y)
BU = lambda x: next(u for u in K.span(0, BODY.length, 400) if BODY.c(u)[0] >= x or u >= BODY.length - 1e-6)
HC, HR = V(2.0, -0.28, 5.42), V(0.98, 0.98, 1.1)
HM = Matrix.Translation(HC) @ Matrix.Rotation(50 * D2R, 4, 'Z')       # it looks to the right, and a little at you
H3 = HM.to_3x3()


def head_at(a, e, d=0.0):
    """On the head: a degrees round from its left (-90 is the trunk), e up. Point and normal."""
    a, e = a * D2R, e * D2R
    p = V(HR.x * math.cos(e) * math.cos(a), HR.y * math.cos(e) * math.sin(a), HR.z * math.sin(e))
    n = V(p.x / HR.x ** 2, p.y / HR.y ** 2, p.z / HR.z ** 2).normalized()
    return HM @ (p + n * d), (H3 @ n).normalized()


def furry(name, m, surf, a, b, n, screws, th=0.15, look=0.09):
    """A panel on surf(a, b, depth) -> (point, normal), with its screws at (a, b, minCx)."""
    f = Fine()
    K.shell(f, lambda p, q: surf(p, q, 0)[0], lambda p, q: surf(p, q, -look)[0], a, b, n)
    f.px.bm.free()
    f.px = Shape()
    K.shell(f.px, lambda p, q: surf(p, q, 0)[0], lambda p, q: surf(p, q, -th)[0], a, b, (max(2, n[0] // 3), max(2, n[1] // 2)))
    p = part(name, m, f)
    for u, t, mc in screws:
        o, k = surf(u, t, 0)
        scr(p, o, k, not mc, mc)
    return p


def wrinkles(p, L, rows, m='skin_f'):
    """Folds in the skin: (u, t0, t1, width) on the limb L."""
    q = Shape()
    for u, t0, t1, w in rows:
        K.skin(q, lambda a, b: L(u + w * (b - 0.5) * math.sin(math.pi * min(0.97, max(0.03, a))) + 0.03 * math.sin(a * 7 + u), t0 + (t1 - t0) * a), (0, 1), (0, 1), (10, 1), 0.006)
    decal(deco(p, m, q))


def note(m, s, L, x, t, tilt=0.0, w=0.3, size=0.15, mc=0.0, host=None):
    """A pad of sticky notes on the body, over a hidden screw."""
    o, n = L(x, t)
    ex = (X if n.y < 0 else -X)
    ex = (ex - n * ex.dot(n)).normalized()
    fr = K.frame(o + n * 0.02, ex, n.cross(ex), n) @ Matrix.Rotation(tilt * D2R, 4, 'Z')
    f = Fine()
    f.px.box(V(-w, -0.27, -0.018), V(w, 0.27, 0.15), 0, fr)
    f.look(lambda q: q.box(V(-w, -0.27, -0.02), V(w, 0.27, 0.13), 0.006, fr))

    def curl(q):
        K.sheet(q, [[fr @ V(u, v, 0.15 + 0.07 * max(0, (-v - 0.02) / 0.25) ** 2) for v in K.span(0.27, -0.27, 5)] for u in K.span(-w, w, 2)][::-1], 0.012)
    f.look(curl)
    p = part('note', m, f, mc)
    if host:
        anchor(host, o, n, mc)
    decal(deco(p, 'black', K.letters(Shape(), s, fr @ Matrix.Translation(V(0, 0.09, 0.153)), size, 0.004, 0.003, 1.0, curve=2)))
    q = Shape()
    q.box(V(-w * 0.7, -0.045, 0.148), V(w * 0.7, -0.035, 0.157), 0, fr)
    decal(deco(p, 'black', q))
    scr(p, fr @ V(0, -0.0, 0.155), n, True, mc)
    return p


LEG = {}


def under_the_body(x, y):
    c = BODY.c(BU(x))
    m = BODY.point(BU(x), 90)
    return m.z + c[4] * (1 - math.sqrt(max(0.0, 1 - min(0.94, abs(y) / c[3]) ** 2)))


def legs():
    """Four hollow legs: what's behind each door has to do with remembering."""
    zf = LZ + 0.17
    for k, (nm, (x, y)) in enumerate(LEGS.items()):
        s = -1 if y < 0 else 1
        L = K.Limb([(V(x, y, LZ + GAP), 0.6, 0.58), (V(x, y, 2.05), 0.57, 0.55), (V(x, y, 2.6), 0.5, 0.49), (V(x, y, 3.3), 0.48, 0.47), (V(x, y, 3.86), 0.48, 0.46)], X * -s)       # angle 90 is on the outside, for both
        out = 90 if (L.point(0.5, 90) - V(x, y, 0)).y * s > 0 else -90
        n = Y * s
        ln = L.length

        def lp(u, t, d=0.0):            # up to the body, wherever that is above it
            a, b = L.point(u, t, d), L.point(ln, t, d)
            return V(a.x, a.y, LZ + GAP + (a.z - LZ - GAP) * (under_the_body(b.x, b.y) - 0.012 - LZ - GAP) / (b.z - LZ - GAP))
        surf = lambda u, t, d: (lp(u, t, d), L(u, t)[1])
        on = lambda u, t, d=0.0: (lp(u, t, d), L(u, t)[1])
        f = Fine()
        for q, st, w in ((f, 12, 0.1), (f.px, 5, 0.15)):
            us = K.span(0, ln, 8 if q is f else 3)
            ts = K.span(out + 62.4, out + 297.6, st * 2 if q is f else 8)
            K.slab_into(q.bm, [[lp(u, t) for t in ts] for u in us], [[lp(u, t, -w) for t in ts] for u in us])
        f.box(V(x - 0.36, y - 0.36, LZ + GAP + 0.004), V(x + 0.36, y + 0.36, zf), 0, step=0.3)
        p = LEG[nm] = part('leg', 'skin_e', f)
        anchor(S.at(x - 0.1, y), V(x - 0.1, y, LZ), Z)
        wrinkles(p, lambda u, t: on(u, t, 0.008), [(u, out + 75, out + 285, 0.05) for u in (0.62, 0.9, 1.2, 1.5)])
        for t in (out - 90, out + 90):
            o, m = on(1.3, t)
            if m.x * (x + 1) > 0:
                scr(p, o, m, False, 0.2)
        d_ = furry('leg_door', 'skin_e', surf, (0.0, ln), (out - 62, out + 62), (8, 12), ((1.05, out, 0), (0.5, out - 20, 0.35)))
        wrinkles(d_, lambda u, t: on(u, t, 0.004), [(u, out - 55, out + 55, 0.05) for u in (0.66, 0.84, 1.28, 1.46)])
        q = Shape()
        for a in (-36, 0, 36):
            o, m = L(0.13, out + a)
            q.blob(o - m * 0.02, (0.12, 0.12, 0.13), seg=12, rings=8)
        deco(d_, 'nail', q)
        q = Shape()
        for a in (-74, 74):
            o, m = L(0.13, out + a)
            q.blob(o - m * 0.02, (0.12, 0.12, 0.13), seg=12, rings=8)
        deco(p, 'nail', q)
        c = V(x, y + s * 0.02, zf + GAP)
        t = 0 if s < 0 else 180
        anchor(p, c - Z * GAP, Z)
        T = lambda name, m, h, look, **kw: K.thing(B, name, m, c, (0.2, 0.2), h, look, None, t, **kw)
        if k == 0:              # the lift to head office
            q, d = T('lift', 'brass', 1.0, lambda q: q.box(V(-0.21, -0.21, 0), V(0.21, 0.21, 0.05), 0.008).box(V(-0.21, -0.21, 0.88), V(0.21, 0.21, 0.94), 0.01) and [q.cyl(V(a * 0.19, b * 0.19, 0.47), 0.014, 0.88, seg=6) for a in (-1, 1) for b in (-1, 1)], at=(0, 0, 0.94))
            mouse(d, 1.15, (0, 0.02, 0.05), 0, 'c_blue', ((-0.12, -0.08, 0.32), (0.09, -0.12, 0.2)))
            d('steel', lambda q: q.cyl(V(0, 0, 1.25), 0.012, 0.62, seg=6))
            d('paint', lambda q: q.box(V(-0.2, -0.225, 0.8), V(0.2, -0.205, 0.9), 0.003))
            text(q, 'black', 'LIFT', c + V(0, -0.227, 0.85), -Y, 0.07, 0.004, 0.002)
        elif k == 1:            # a lost property office
            q, d = T('lost_and_found', 'wood', 1.15, lambda q: [q.box(V(-0.24, -0.1, z), V(0.24, 0.2, z + 0.03), 0.004) for z in (0.0, 0.36, 0.72, 1.08)] and q.box(V(-0.25, -0.1, 0), V(-0.22, 0.2, 1.12), 0).box(V(0.22, -0.1, 0), V(0.25, 0.2, 1.12), 0), at=(0, 0.02, 1.13))
            d('c_red', lambda q: q.cyl(V(-0.09, 0.02, 0.18), 0.02, 0.28, axis=V(0.2, 0, 1), seg=7).cyl(V(-0.06, 0.02, 0.2), 0.055, 0.22, axis=V(0.2, 0, 1), r2=0.01, seg=9))
            d('c_blue', lambda q: q.blob(V(0.1, -0.0, 0.08), (0.06, 0.1, 0.05), seg=10, rings=6).lathe([(0.12, 0.75), (0.07, 0.76), (0.065, 0.85), (0.01, 0.86)], V(0.08, 0.02, 0), seg=14))
            d('brass', lambda q: K.torus(q, V(-0.08, -0.03, 0.48), 0.055, 0.013, axis=Y, seg=16, ring=5).cyl(V(-0.08, -0.03, 0.42), 0.012, 0.02, seg=6))
            d('white', lambda q: q.box(V(0.02, -0.02, 0.39), V(0.17, 0.1, 0.46), 0.02).box(V(-0.17, -0.06, 0.75), V(-0.06, 0.08, 0.86), 0.01))
        elif k == 2:            # everything it ever wrote on the back of its hand
            q, d = T('archive_of_leaves', 'wood_b', 1.1, lambda q: q.box(V(-0.23, -0.14, 0), V(0.23, 0.2, 1.1), 0.012), at=(0, 0.02, 1.1))
            d('trim', lambda q: [q.box(V(-0.2, -0.155, 0.04 + 0.21 * j), V(0.2, -0.135, 0.22 + 0.21 * j), 0.006) for j in range(5)])
            d('brass', lambda q: [q.blob(V(0, -0.165, 0.13 + 0.21 * j), (0.02,) * 3, seg=7, rings=5) for j in range(5)])
        else:                   # who holds it all up
            q, d = T('strong_mouse', 'c_red', 1.2, lambda q: q.cyl(V(0, 0, 0.09), 0.2, 0.18, seg=18, bev=0.015), at=(0, 0, 1.08))
            mouse(d, 1.3, (0, 0, 0.18), 0, None, ((-0.19, -0.02, 0.47), (0.19, -0.02, 0.47)))
            d('steel', lambda q: q.cyl(V(0, -0.03, 0.8), 0.016, 0.5, axis=X, seg=7))
            d('black', lambda q: [q.cyl(V(e * 0.21, -0.03, 0.8), r_, 0.05, axis=X, seg=18, bev=0.01) for e, r_ in ((-1, 0.14), (1, 0.14))])
            d('c_red', lambda q: q.cyl(V(0, 0.0, 0.32), 0.125, 0.09, seg=14))


def body():
    # ----- the belly: a floor with a skin under it, held from above
    zb = 3.8
    xs = (-2.98, -1.05, 0.72)
    for i in range(2):
        a, b = xs[i] + (G if i else 0), xs[i + 1] - (0 if i else G)
        u0, u1 = BU(a), BU(b)
        f = Fine()
        BODY.shell(f, (u0, u1), (52, 128), 0.15, 0.09, (12, 12), (4, 4))
        f.box(V(a + 0.05, -0.72, zb - 0.14), V(b - 0.05, 0.72, zb), 0, step=0.3)
        p = part('belly', 'skin_e', f)
        LEG['belly', i] = p
        wrinkles(p, BODY, [(u0 + (u1 - u0) * (j + 0.5) / 4, 56, 124, 0.06) for j in range(4)])
        q = Shape()
        for v in K.span(-0.6, 0.6, 5):
            q.box(V(a + 0.06, v - 0.005, zb), V(b - 0.06, v + 0.005, zb + 0.002), 0)
        decal(deco(p, 'wood_b', q))
        q = Shape()
        q.box(V(a + 0.055, -0.715, zb - 0.02), V(b - 0.055, 0.715, zb + 0.0012), 0)
        decal(deco(p, 'wood', q))
        for u, v, mc in (((-0.16, 0.5, 0), (-0.08, -0.25, 0.35)) if i else ((-1.875, 0.5, 0), (-1.5, -0.45, 0.35))):
            scr(p, V(u, v, zb), Z, not mc, mc)
    H = lambda x: LEG['belly', 0 if x < -1.05 else 1]
    T = lambda name, m, x, y, half, h, look, **k: K.thing(B, name, m, V(x, y, zb + GAP), half, h, look, H(x), **k)
    # butterflies in its stomach
    p, d = T('butterflies', 'c_red', 0.32, 0.12, (0.2, 0.2), 0.3, lambda q: q.lathe([(0.12, 0), (0.17, 0.22), (0.19, 0.22), (0.19, 0.27), (0.15, 0.27), (0.02, 0.25)], V(0, 0, 0), seg=18), at=(0, 0, 0.92))
    lv = [Shape(), Shape()]
    K.foliage(lv, [(V(0, 0, 0.55), V(0.24, 0.24, 0.3))], 90, 0.085, random.Random(3))
    for m, q in zip(('leaf', 'leaf_b'), lv):
        deco(p, m, K.place(q, at_((0.32, 0.12, zb + GAP), 0)))
    r = random.Random(11)
    for m, k in (('bloom', 0), ('bloom_b', 1), ('bloom_c', 2)):
        def wings(q):
            for j in range(k, 11, 3):
                a, z = j * 2.4, 0.45 + 0.1 * j
                c = V(0.36 * math.cos(a), 0.36 * math.sin(a), z)
                t = Matrix.Translation(c) @ Matrix.Rotation(a + 0.6, 4, 'Z') @ Matrix.Rotation(r.uniform(-0.5, 0.5), 4, 'X')
                for e in (-1, 1):
                    K.sheet(q, [[t @ V(e * u, v * (0.4 + u * 6), 0.02 + u * 0.7) for v in (-0.09, 0, 0.1)] for u in ((0.004, 0.06, 0.11) if e > 0 else (0.11, 0.06, 0.004))], 0.008)
        d(m, wings)
    # the stacks
    for x, y, t, mc in ((-2.4, 0.42, 0, 0), (-1.35, 0.42, 0, 0)):
        p, d = T('bookcase', 'wood', x, y, (0.36, 0.18), 1.35, lambda q: [q.box(V(-0.36, -0.15, z), V(0.36, 0.17, z + 0.035), 0.004) for z in (0.0, 0.33, 0.66, 0.99, 1.3)] and q.box(V(-0.37, -0.15, 0), V(-0.335, 0.17, 1.33), 0).box(V(0.335, -0.15, 0), V(0.37, 0.17, 1.33), 0).box(V(-0.35, 0.14, 0), V(0.35, 0.17, 1.32), 0), at=(0, 0, 1.335))
        r = random.Random(int(x * 10))
        bk = {m: Shape() for m in ('c_red', 'c_blue', 'c_yellow', 'c_teal', 'paint')}
        for z in (0.035, 0.365, 0.695, 1.025):
            u = -0.33
            while u < 0.27:
                w = r.uniform(0.03, 0.065)
                if r.random() < 0.9:
                    q = bk[r.choice(list(bk))]
                    q.box(V(x + u, y - 0.13 + r.uniform(0, 0.03), zb + GAP + z), V(x + u + w - 0.004, y + 0.1, zb + GAP + z + r.uniform(0.18, 0.26)), 0)
                u += w
        for m, q in bk.items():
            deco(p, m, q)
    p, d = T('mouse_on_the_ladder', 'wood_b', -1.9, -0.12, (0.18, 0.18), 1.12, lambda q: [K.bar(q, V(e * 0.13, -0.16, 0), V(e * 0.1, 0.12, 1.0), 0.03) for e in (-1, 1)] and [q.box(V(-0.12, -0.15 + 0.056 * j, 0.1 + 0.18 * j - 0.012), V(0.12, -0.1 + 0.056 * j, 0.1 + 0.18 * j + 0.012), 0) for j in range(5)], at=(0, 0.06, 1.24))
    mouse(d, 1.0, (0, 0.05, 0.78), 160, 'c_yellow', ((-0.12, -0.14, 0.34), (0.1, -0.14, 0.26)))
    p, d = T('trolley_of_files', 'steel', -2.5, -0.42, (0.27, 0.18), 0.44, lambda q: q.box(V(-0.27, -0.16, 0.08), V(0.27, 0.16, 0.12), 0.01).tube([V(0.25, -0.12, 0.1), V(0.33, -0.12, 0.5), V(0.33, 0.12, 0.5), V(0.25, 0.12, 0.1)], [0.013] * 4, seg=6))
    d('rubber', lambda q: [q.cyl(V(a * 0.19, b * 0.13, 0.05), 0.045, 0.03, axis=Y, seg=10) for a in (-1, 1) for b in (-1, 1)])
    d('paint', lambda q: [q.box(V(-0.22, -0.13, 0.12 + 0.06 * j), V(0.18, 0.13, 0.172 + 0.06 * j), 0.003, Matrix.Rotation(0.06 * (-1) ** j, 4, 'Z')) for j in range(5)])
    p, d = T('mouse_with_files', 'c_teal', -0.72, 0.12, (0.18, 0.18), 0.66, lambda q: q.cyl(V(0, 0, 0.04), 0.17, 0.08, seg=16, bev=0.012), turn=-20, at=(0, -0.0, 0.62))
    mouse(d, 1.2, (0, 0.02, 0.08), 0, 'c_red', ((-0.12, -0.2, 0.18), (0.12, -0.2, 0.18)))
    d('paint', lambda q: [q.box(V(-0.15, -0.34, 0.28 + 0.045 * j), V(0.15, -0.13, 0.318 + 0.045 * j), 0.003, Matrix.Rotation(0.08 * (-1) ** j, 4, 'Z')) for j in range(4)])
    p, d = T('heap_of_paper', 'paint', -0.62, -0.46, (0.3, 0.2), 0.4, lambda q: [q.box(V(-0.15, -0.1, -0.004), V(0.15, 0.1, 0.004), 0, Matrix.Translation(V(r.uniform(-0.14, 0.14), r.uniform(-0.08, 0.08), 0.02 + 0.009 * j)) @ Matrix.Rotation(r.uniform(0, 3), 4, 'Z') @ Matrix.Rotation(r.uniform(-0.25, 0.25), 4, 'X')) for j in range(26)], at=(-0.1, 0.0, 0.26))
    d('mouse', lambda q: q.tube([V(0.12, 0.02, 0.24), V(0.16, 0.03, 0.42), V(0.13, 0.03, 0.52)], [0.04, 0.032, 0.03], seg=7).blob(V(0.13, 0.03, 0.54), (0.036,) * 3, seg=7, rings=5).tube([V(0.03, 0.08, 0.24), V(0.0, 0.1, 0.4)], [0.012, 0.006], seg=5))
    d('note_b', lambda q: q.box(V(0.06, 0.02, 0.53), V(0.21, 0.03, 0.66), 0))
    # ----- the flanks and the back
    for i in range(2):
        u0, u1 = BU(xs[i]) + 0.004, BU(xs[i + 1]) - 0.004
        ln = u1 - u0
        for nm, t0, t1, ss in (('flank', -42, 51.6, ((0.3, -6, 0), (0.74, 6, 0.3))), ('back', -137.6, -42.4, ((0.62, -72, 0), (0.8, -112, 0.35), (0.12, -90, 0.5)) if i else ((0.35, -72, 0), (0.12, -108, 0.35))), ('flank', 128.4, 222, ((0.3, 186, 0), (0.74, 174, 0.3)))):
            p = LEG[nm, i, t0 > 0] = furry(nm, 'skin_e', lambda u, t, d: (BODY.point(u, t, d), BODY(u, t)[1]), (u0, u1), (t0 + 0.2, t1 - 0.2), (12, 14), [(u0 + ln * a, t, mc) for a, t, mc in ss])
            r = random.Random(i * 7 + int(t0))
            wrinkles(p, BODY, [(u0 + ln * (j + 0.6) / 5, t0 + r.uniform(4, 18), t1 - r.uniform(4, 30), 0.06) for j in range(5)])
    # its behind and its chest
    for nm, L, us, c, m, r_ in (('rump', None, None, BODY.point(BU(-2.98), 0) + Y * BODY.c(BU(-2.98))[3], -X, (0.98, 1.06, 0.62)), ('chest', None, None, V(0.68, 0, 4.98), X, (1.0, 1.08, 0.5))):
        s = Z.cross(m).normalized()
        fr = K.frame(c, s, m.cross(s), m) @ Matrix.Diagonal((*r_, 1))
        P = [(math.cos(a), math.sin(a)) for a in K.span(0, math.pi / 2 - 0.02, 9)]
        f = Fine()
        f.look(lambda q: K.into(q, lambda w: w.lathe(P, V(0, 0, 0), seg=30), fr))
        K.into(f.px, lambda w: w.lathe(P[::4], V(0, 0, 0), seg=16), fr)
        p = part(nm, 'skin_e', f)
        if nm == 'rump':
            for y, z, mc in ((-0.42, 0.12, 0), (0.42, 0.12, 0.3)):
                k = math.sqrt(1 - (y / r_[0]) ** 2 - (z / r_[1]) ** 2)
                o = c + V(-r_[2] * k, y, z)
                scr(p, o, V(-k / r_[2], y / r_[0] ** 2, z / r_[1] ** 2).normalized(), not mc, mc)
            o = c - X * r_[2]
            tl, rr = K.flowing([o + V(0.05, 0, 0.35), o + V(-0.13, 0.0, 0.2), o + V(-0.18, 0.02, -0.4), o + V(-0.16, 0.1, -1.0), o + V(-0.3, 0.12, -1.35)], [0.1, 0.09, 0.07, 0.055, 0.05], 4)
            f = Fine()
            f.look(lambda q: round_(q.tube(tl, rr, seg=12)))
            f.px.bm.free()
            f.px = Shape()
            f.px.box(o + V(-0.24, -0.13, -1.0), o + V(-0.004, 0.17, 0.32), 0)
            t = part('tail', 'skin_e', f)
            deco(t, 'dark', Shape().blob(tl[-1] + V(-0.02, 0, -0.1), (0.09, 0.09, 0.17), seg=10, rings=7))
            f2 = o + V(-0.24, 0.02, -0.45)
            deco(t, 'c_red', K.torus(Shape(), f2 + X * 0.07, 0.085, 0.035, seg=16, ring=6).cyl(f2 + X * 0.02, 0.12, 0.05, axis=X, seg=16, bev=0.01).prism([f2 + V(0.03, 0.08, -0.05), f2 + V(0.03, 0.22, -0.2), f2 + V(0.03, 0.1, -0.22)], X * 0.02).prism([f2 + V(0.03, -0.08, -0.05), f2 + V(0.03, -0.22, -0.2), f2 + V(0.03, -0.1, -0.22)], X * 0.02))
            scr(t, f2, -X, True)
        else:
            a = 14 * D2R
            o = c + V(r_[2] * math.sin(a), 0, r_[1] * math.cos(a))
            scr(p, o, V(0, 0, 1).normalized(), True)
    # ----- what it wrote down
    for m, s, x, t, tilt, w, size, i, mc in (('note', 'WAT?', -2.45, -24, 6, 0.32, 0.16, 0, 0), ('note_b', '7 UUR', -1.62, 8, -7, 0.34, 0.15, 0, 0), ('note_c', 'MELK', -1.6, -30, 4, 0.31, 0.14, 0, 0), ('note', 'WIE?', -0.55, -6, -5, 0.3, 0.16, 1, 0), ('note_b', 'IETS!', 0.0, -32, 9, 0.3, 0.15, 1, 0), ('note', 'BEL OMA', -2.3, 206, -6, 0.38, 0.13, 0, 0), ('note_c', 'VANDAAG', -1.52, 175, 5, 0.4, 0.108, 0, 0), ('note_b', 'TAART?', -0.2, 206, -4, 0.35, 0.125, 1, 0)):
        u = BU(x)
        note(m, s, BODY, u, t, tilt, w, size, mc, LEG['flank', i, t > 90])


def head():
    # ----- the floor of head office
    zf = 4.86
    f = Fine().look(lambda q: q.cyl(V(HC.x, HC.y, zf - 0.07), 0.74, 0.14, seg=32, bev=0.01))
    fl = part('floor_in_the_head', 'wood', f)
    g = lambda x, y: HM @ V(x, y, zf - HC.z)
    scr(fl, g(0.38, -0.3), Z, True)
    scr(fl, g(0.02, -0.03), Z, False, 0.3)
    q = Shape()
    for k in range(-3, 4):
        w = math.sqrt(0.72 ** 2 - (k * 0.2) ** 2)
        q.box(V(HC.x + k * 0.2 - 0.005, HC.y - w, zf), V(HC.x + k * 0.2 + 0.005, HC.y + w, zf + 0.002), 0)
    decal(deco(fl, 'wood_b', q))
    T = lambda name, m, x, y, half, h, look, turn=0, **k: K.thing(B, name, m, g(x, y) + Z * GAP, half, h, look, fl, 50 + turn, **k)
    # the card index: A to Z, and one drawer with nothing in it
    p, d = T('card_index', 'wood_b', -0.08, 0.38, (0.4, 0.2), 0.95, lambda q: q.box(V(-0.4, -0.16, 0), V(0.4, 0.2, 0.95), 0.015).box(V(-0.43, -0.18, 0.93), V(0.43, 0.21, 0.97), 0.008))
    d('trim', lambda q: [q.box(V(-0.375 + 0.19 * i, -0.176, 0.04 + 0.147 * j), V(-0.2 + 0.19 * i, -0.155, 0.172 + 0.147 * j), 0.004) for i in range(4) for j in range(6) if (i, j) != (2, 3)])
    d('brass', lambda q: [q.box(V(-0.31 + 0.19 * i, -0.19, 0.085 + 0.147 * j), V(-0.265 + 0.19 * i, -0.172, 0.1 + 0.147 * j), 0) for i in range(4) for j in range(6) if (i, j) != (2, 3)])
    d('black', lambda q: q.box(V(0.005, -0.166, 0.485), V(0.18, -0.158, 0.612), 0))
    d('trim', lambda q: q.box(V(0.01, -0.42, 0.49), V(0.175, -0.4, 0.605), 0.004).box(V(0.01, -0.41, 0.49), V(0.022, -0.16, 0.59), 0).box(V(0.163, -0.41, 0.49), V(0.175, -0.16, 0.59), 0).box(V(0.01, -0.41, 0.49), V(0.175, -0.16, 0.5), 0))
    M = Matrix.Translation(g(-0.08, 0.38) + Z * GAP) @ Matrix.Rotation(50 * D2R, 4, 'Z')
    n = M.to_3x3() @ -Y
    text(p, 'red', 'J', M @ V(0.092, -0.422, 0.547), n, 0.075, 0.004, 0.003)
    text(p, 'red', 'HOOFDKANTOOR', M @ V(0, -0.0, 1.04), n, 0.085, 0.02, 0.003)
    p, d = T('mouse_who_found_nothing', 'c_green', 0.42, 0.04, (0.18, 0.18), 0.62, lambda q: q.cyl(V(0, 0, 0.05), 0.16, 0.1, seg=16, bev=0.012), turn=-50)
    mouse(d, 1.1, (0, 0, 0.1), 0, 'c_red', ((-0.16, -0.08, 0.36), (0.16, -0.08, 0.36)))
    p, d = T('mouse_in_the_cards', 'paint', -0.37, -0.17, (0.2, 0.17), 0.4, lambda q: [q.box(V(-0.07, -0.05, -0.003), V(0.07, 0.05, 0.003), 0, Matrix.Translation(V(RND.uniform(-0.17, 0.17), RND.uniform(-0.12, 0.12), 0.015 + 0.0062 * j)) @ Matrix.Rotation(RND.uniform(0, 3), 4, 'Z') @ Matrix.Rotation(RND.uniform(-0.4, 0.4), 4, 'X')) for j in range(30)], at=(0, 0.0, 0.52))
    mouse(d, 1.0, (0, 0.02, 0.12), 15, 'c_blue', ((-0.16, -0.12, 0.34), (0.14, -0.14, 0.2)))
    d('note', lambda q: q.box(V(-0.24, -0.12, 0.42), V(-0.1, -0.11, 0.53), 0))
    p, d = T('telephone', 'c_red', 0.05, -0.43, (0.15, 0.15), 0.26, lambda q: q.prism([V(-0.13, -0.13, 0), V(-0.13, 0.1, 0), V(-0.13, 0.06, 0.13), V(-0.13, -0.03, 0.13)], X * 0.26, 0.015).tube([V(-0.15, 0.01, 0.16), V(-0.12, 0.01, 0.2), V(0.12, 0.01, 0.2), V(0.15, 0.01, 0.16)], [0.04, 0.025, 0.025, 0.04], seg=8), turn=20)
    d('paint', lambda q: q.cyl(V(0, -0.09, 0.08), 0.06, 0.02, axis=V(0, -0.8, 0.6), seg=14))
    # ----- the skull: four panels, a crown and a chin
    hs = lambda a, e, d_: head_at(a, e, d_)
    for nm, a0, a1, sc in (('cheek', -180, -90, ((-158, -26, 0), (-150, 30, 0.5))), ('cheek', -90, 0, ((-22, -26, 0), (-30, 30, 0.5))), ('back_of_the_head', 0, 90, ((14, 4, 0), (62, 22, 0.4))), ('back_of_the_head', 90, 180, ((166, 4, 0), (97, 25, 0.4)))):
        p = furry(nm, 'skin_e', hs, (a0 + 0.3, a1 - 0.3), (-52, 39.7), (11, 12), sc)
        if nm == 'cheek':
            q = Shape()
            e = 1 if a0 == -90 else -1
            for el in (30, 24, 18):       # it has been frowning since five o'clock
                K.skin(q, lambda a, b: head_at(-90 + e * (0.5 + 22 * a), el + 2.2 * (b - 0.5) * math.sin(math.pi * min(0.97, max(0.03, 0.5 + a / 2))) + 3 * a * a), (0, 1), (0, 1), (6, 1), 0.006)
            decal(deco(p, 'skin_f', q))
    f = Fine()
    f.look(lambda q: K.into(q, lambda s: s.lathe([(HR.x * math.cos(e), HR.z * math.sin(e)) for e in K.span(40 * D2R, 89 * D2R, 7)], V(0, 0, 0), seg=30), HM))
    p = part('crown', 'skin_e', f)
    deco(p, 'skin_e', K.into(Shape(), lambda s: [s.blob(V(e * 0.33, -0.18, 0.8), (0.4, 0.42, 0.33), seg=18, rings=11) for e in (-1, 1)], HM))
    q = Shape()
    r = random.Random(2)
    for _ in range(26):                     # what's left of its hair
        o = HM @ V(r.uniform(-0.25, 0.25), r.uniform(-0.1, 0.3), 1.06)
        q.tube([o - Z * 0.05, o + V(r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05), 0.12), o + V(r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12), 0.2)], [0.012, 0.009, 0.003], seg=4)
    deco(p, 'dark', q)
    # the lookout stands on top of it
    c = HM @ V(0, 0.12, HR.z)
    anchor(p, c, Z)
    q_, d = K.thing(B, 'lookout', 'wood', c + Z * GAP, (0.19, 0.19), 0.68, lambda s: s.box(V(-0.19, -0.19, 0.0), V(0.19, 0.19, 0.14), 0.012).box(V(-0.13, -0.13, -0.05), V(0.13, 0.13, 0.05), 0), None, 40)
    mouse(d, 1.15, (0, 0, 0.14), 0, 'c_yellow', ((-0.05, -0.17, 0.3), (0.05, -0.17, 0.3)))
    d('black', lambda s: [s.cyl(V(e * 0.045, -0.22, 0.51), 0.04, 0.14, axis=Y, seg=10) for e in (-1, 1)])
    # ----- ears like barn doors
    E = [(0.0, 0.62), (0.2, 0.92), (0.55, 1.08), (0.95, 1.02), (1.25, 0.72), (1.38, 0.25), (1.3, -0.25), (1.1, -0.68), (0.8, -1.02), (0.48, -1.12), (0.25, -0.92), (0.1, -0.55), (0.0, -0.1)]
    for e in (-1, 1):
        ex = (H3 @ V(e * 0.93, 0.36, 0)).normalized()
        n = ex.cross(Z) * e
        if n.dot(H3 @ -Y) < 0:
            n = -n
        o = HM @ V(e * 0.78, -0.12, 0.12)
        P = lambda u, v, w=0.0: o + ex * u + Z * v + n * w
        f = Fine()
        f.prism([P(u, v, -0.08) for u, v in E], n * 0.16)
        p = part('ear', 'skin_e', f, bev=0.05)
        cx, cy = 0.68, 0.0
        q = Shape()
        q.prism([P(cx + (u - cx) * 0.78, cy + (v - cy) * 0.8, 0.07) for u, v in E], n * 0.022, 0.008)
        deco(p, 'ear_in', q)
        for u, v, mc in ((0.98, 0.42, 0), (0.62, -0.58, 0.25)):
            scr(p, P(u, v, 0.092), n, not mc, mc)
        w = Shape()
        for (a0, b0), (a1, b1) in (((0.25, 0.3), (0.95, 0.75)), ((0.28, 0.1), (1.08, 0.02)), ((0.25, -0.1), (0.85, -0.7))):
            w.tube([P(a0, b0, 0.09), P((a0 + a1) / 2, (b0 + b1) / 2 + 0.05, 0.094), P(a1, b1, 0.088)], [0.02, 0.016, 0.006], seg=5)
        deco(p, 'skin_f', w)
    # ----- eyes: one looks up, one looks inside
    for e in (-1, 1):
        o, n = head_at(-90 + e * 40, 9)
        s = Z.cross(n).normalized()
        fr = K.frame(o - n * 0.09, s, n.cross(s), n)
        f = Fine()
        f.look(lambda q: K.into(q, lambda w: w.lathe([(0.19, 0), (0.19, 0.09), (0.165, 0.15), (0.1, 0.19), (0.004, 0.2)], V(0, 0, 0), seg=24), fr))
        p = part('eye', 'white', f)
        deco(p, 'iris', K.into(Shape(), lambda q: q.blob(V(0.03, 0.075, 0.155), (0.088, 0.088, 0.035), seg=16, rings=8), fr))
        deco(p, 'black', K.into(Shape(), lambda q: q.blob(V(0.035, 0.085, 0.178), (0.05, 0.05, 0.022), seg=12, rings=7), fr))
        deco(p, 'skin_f', K.into(Shape(), lambda q: K.torus(q, V(0, 0, 0.08), 0.19, 0.03, seg=24, ring=6).tube([V(-0.2, 0.2 + (0.09 if e > 0 else 0.0), 0.12), V(0.0, 0.29, 0.15), V(0.2, 0.2 + (0.0 if e > 0 else 0.09), 0.12)], [0.02, 0.036, 0.02], seg=7), fr))
        scr(p, fr @ V(-0.05, -0.05, 0.19), n, True)
    # ----- tusks
    for e in (-1, 1):
        P, Rr = K.flowing([V(e * 0.44, -0.5, -0.36), V(e * 0.5, -0.98, -0.62), V(e * 0.5, -1.32, -0.64), V(e * 0.44, -1.6, -0.44)], [0.15, 0.135, 0.1, 0.02], 5)
        f = Fine()
        f.look(lambda q: round_(q.tube([HM @ v for v in P], Rr, seg=14)))
        f.px.bm.free()
        f.px = Shape().tube([HM @ v for v in P[::4]], [max(0.05, r_) for r_ in Rr[::4]], seg=8)
        p = part('tusk', 'tusk', f)
        c = HM @ P[6]
        m = (H3 @ V(e, -0.25, 0.1)).normalized()
        deco(p, 'skin_f', K.torus(Shape(), HM @ P[4], 0.165, 0.055, axis=H3 @ (P[5] - P[3]).normalized(), seg=18, ring=7))
        deco(p, 'brass', K.torus(Shape(), HM @ P[7], 0.13, 0.026, axis=H3 @ (P[8] - P[6]).normalized(), seg=18, ring=6))
        deco(p, 'brass', Shape().cyl(c + m * 0.12, 0.1, 0.06, axis=m, seg=16, bev=0.012))
        scr(p, c + m * 0.155, m, True)
    # ----- the trunk, with a knot in it
    s = 0.235
    kn = knot_points(s, 60, 0.55)
    top = V(0, -0.98, -0.3)
    K0 = top + V(-0.42, -0.4, -0.56)          # where it goes into the knot
    f3 = lambda p: V(p.y - kn[0].y, -p.z + kn[0].z, -(p.x - kn[0].x))
    ks = [K0 + f3(p) for p in kn]
    end = ks[-1]
    before, _ = K.flowing([V(0, -0.9, 0.04), top + V(0, 0.0, -0.02), top + V(-0.22, -0.24, -0.25), K0], [1] * 4, 6)
    after, _ = K.flowing([end, end + V(-0.12, -0.05, -0.22), end + V(-0.04, -0.2, -0.5), end + V(0.26, -0.38, -0.64), end + V(0.56, -0.58, -0.5), end + V(0.64, -0.68, -0.26)], [1] * 6, 5)
    line, i0, i1 = before + ks[1:] + after[1:], len(before) - 1, len(before) + len(ks) - 2
    for _ in range(14):                       # no kinks where it goes in and comes out
        line = [(line[i - 1] + line[i] * 2 + line[i + 1]) / 4 if min(abs(i - i0), abs(i - i1)) < 6 else v for i, v in enumerate(line)]
    before, ks, after = line[:i0 + 1], line[i0:i1 + 1], line[i1:]
    R0, R1 = 0.4, 0.165
    seg = [('trunk', before, K.span(R0, R1, len(before) - 1)), ('knot', ks, [R1] * len(ks)), ('end_of_the_trunk', after, K.span(R1, 0.12, len(after) - 1))]
    for nm, pts, rad in seg:
        W_ = [HM @ v for v in pts]
        f = Fine()
        f.look(lambda q: round_(q.tube(W_, rad, seg=16)))
        f.px.bm.free()
        f.px = Shape()
        f.px.tube(W_[::3] + ([W_[-1]] if (len(W_) - 1) % 3 else []), list(rad[::3]) + ([rad[-1]] if (len(W_) - 1) % 3 else []), seg=8)
        p = part(nm, 'skin_e', f)
        q = Shape()
        for j in range(1, len(W_) - 1, 3):
            a = W_[j + 1] - W_[j - 1]
            K.torus(q, W_[j], rad[j] - 0.002, 0.008, axis=a.normalized(), seg=18, ring=4)
        deco(p, 'skin_f', q)
        fw = (H3 @ -Y).normalized()
        if nm == 'trunk':
            deco(p, 'skin_e', K.into(Shape(), lambda q: q.blob(V(0, -0.84, 0.12), (0.4, 0.27, 0.52), seg=22, rings=14), HM))
            j = len(W_) // 2
            t = (W_[j + 1] - W_[j - 1]).normalized()
            m = (fw - t * fw.dot(t)).normalized()
            scr(p, W_[j] + m * rad[j], m, True)
        elif nm == 'knot':
            j = min((i for i in range(9, len(pts) - 9) if pts[i].z > K0.z - 0.3), key=lambda i: pts[i].y)
            scr(p, W_[j] + fw * (R1 + 0.004), fw, True)
        else:
            j = 14
            m = (H3 @ V(0, -1, 0)).normalized()
            t = (W_[j + 1] - W_[j - 1]).normalized()
            m = (m - t * m.dot(t)).normalized()
            scr(p, W_[j] + m * rad[j], m, True)
    # in the tip of it: the diary, open at today, and nothing there
    tip = after[-1]
    f = Fine()
    fr = HM @ Matrix.Translation(tip + V(0, -0.02, 0.2)) @ Matrix.Rotation(-8 * D2R, 4, 'X')
    f.px.box(V(-0.3, -0.07, -0.2), V(0.3, 0.08, 0.22), 0, fr)
    f.look(lambda q: q.box(V(-0.3, 0.0, -0.2), V(0.3, 0.08, 0.22), 0.012, fr))
    p = part('diary', 'c_red', f)
    deco(p, 'paint', K.into(Shape(), lambda q: q.box(V(-0.275, -0.04, -0.175), V(-0.008, 0.01, 0.195), 0.012).box(V(0.008, -0.04, -0.175), V(0.275, 0.01, 0.195), 0.012), fr))
    n = fr.to_3x3() @ -Y
    text(p, 'red', 'VANDAAG', fr @ V(-0.142, -0.042, 0.135), n, 0.036, 0.004, 0.002, 0.95)
    decal(deco(p, 'black', K.letters(Shape(), '?', facing(fr @ V(-0.142, -0.042, -0.04), n), 0.2, 0.004, 0.006, curve=5)))
    scr(p, fr @ V(0.13, -0.075, 0.0), n, True)


# ===================================================================== who's on it =====================================================================
def on_its_back():
    """The knitting sheep from the giraffe: its present is nearly finished, and it's knitted something for the trunk before."""
    x0, x1 = -1.95, -0.55
    u0, u1 = BU(x0), BU(x1)
    f = Fine()
    BODY_OUT = lambda u, t, d: BODY.point(u, t, d)
    for q, n in ((f, (8, 14)), (f.px, (3, 6))):
        A, T = K.span(u0, u1, n[0]), K.span(-122, -58, n[1])
        K.slab_into(q.bm, [[BODY_OUT(a, t, 0.16) for t in T] for a in A], [[BODY_OUT(a, t, 0.0) for t in T] for a in A])
    p = part('rug', 'rug', f)
    q = Shape()
    for w0, w1 in ((0.05, 0.12), (0.88, 0.95), (0.3, 0.34), (0.66, 0.7)):
        K.skin(q, lambda a, b: BODY(u0 + (u1 - u0) * (w0 + (w1 - w0) * a), -122 + 64 * b, 0.16), (0, 1), (0, 1), (1, 14), 0.006)
    decal(deco(p, 'rug_b', q))
    q = Shape()
    for t in (-122, -58):
        for a in K.span(u0 + 0.05, u1 - 0.05, 11):
            o = BODY.point(a, t, 0.08)
            q.cyl(o - Z * 0.07 + Y * (0.03 if o.y > 0 else -0.03), 0.026, 0.14, r2=0.012, seg=6)
    deco(p, 'rug_b', q)
    for i in range(2):
        x = (-1.45, -0.8)[i]
        anchor(LEG['back', 0 if x < -1.05 else 1, False], BODY.point(BU(x), -90), Z, 0.3 * i)
    c = V(-1.55, 0, BODY.point(BU(-1.55), -90, 0.16).z)
    scr(p, V(-0.78, 0, BODY.point(BU(-0.78), -90, 0.16).z), Z, True)
    anchor(p, c, Z)
    s, d = K.thing(B, 'knitting_sheep', 'fleece', c + Z * GAP, (0.24, 0.22), 1.0, wool, None, 28, at=(0, 0.0, 1.0))
    d('face', lambda q: K.blend(q, [(V(0, -0.1, 0.6), (0.085, 0.11, 0.1)), (V(0, -0.18, 0.55), (0.06, 0.07, 0.055))], 0.025))
    d('face', lambda q: [q.tube([V(k * 0.17, -0.06, 0.42), V(k * 0.22, -0.2, 0.33), V(k * 0.1, -0.31, 0.38)], [0.04, 0.036, 0.032], seg=8) for k in (-1, 1)] + [q.tube([V(k * 0.1, -0.12, 0.08), V(k * 0.13, -0.32, 0.07), V(k * 0.13, -0.4, 0.03)], [0.045, 0.04, 0.036], seg=8) for k in (-1, 1)] + [q.blob(V(k * 0.16, -0.05, 0.62), (0.075, 0.03, 0.035), seg=9, rings=6) for k in (-1, 1)])
    d('fleece', lambda q: [q.blob(V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.73), (0.068,) * 3, seg=8, rings=6) for a in K.span(0, 5.24, 5)])
    d('white', lambda q: [q.blob(V(k * 0.042, -0.19, 0.64), (0.03, 0.018, 0.032), seg=9, rings=6) for k in (-1, 1)])
    d('black', lambda q: [q.blob(V(k * 0.042, -0.207, 0.637), (0.013, 0.008, 0.015), seg=7, rings=5) for k in (-1, 1)])
    d('brass', lambda q: [K.torus(q, V(k * 0.045, -0.212, 0.64), 0.037, 0.006, axis=Y, seg=14, ring=4) for k in (-1, 1)])
    d('steel', lambda q: [q.tube([V(k * 0.16, -0.24, 0.5), V(-k * 0.08, -0.36, 0.33)], [0.011, 0.007], seg=6) for k in (-1, 1)])
    d('c_pink', lambda q: q.cyl(V(0, 0.0, 0.9), 0.08, 0.2, r2=0.02, seg=12))                 # it has its hat on already
    # the trunk warmer: as long as a trunk, down one flank
    g = at_(c + Z * GAP, 28)
    ps = [g @ V(0.0, -0.36, 0.33), g @ V(0.02, -0.5, 0.18), V(-1.42, -0.72, 6.3), V(-1.3, -1.02, 6.05), V(-1.24, -1.24, 5.75)]
    for k, m in enumerate(('wool', 'paint')):
        q = Shape()
        pts, rr = K.flowing(ps, [0.1] * 5, 6)
        for j in range(k * 2, len(pts) - 2, 4):
            q.tube(pts[j:j + 3], rr[j:j + 3], seg=12)
        deco(s, m, q)


def wool(q):
    K.blend(q, [(V(0, 0.02, 0.3), (0.21, 0.19, 0.24)), (V(0, 0.0, 0.6), (0.13, 0.12, 0.11))], 0.035)
    rng = random.Random(4)
    for _ in range(40):
        a, b = rng.uniform(0, 6.28), rng.uniform(-0.7, 1.2)
        q.blob(V(0.2 * math.cos(a) * math.cos(b), 0.02 + 0.18 * math.sin(a) * math.cos(b), 0.3 + 0.23 * math.sin(b)), (0.072,) * 3, seg=6, rings=4)


# ===================================================================== the garden =====================================================================
def shed():
    x0, x1, y0, y1, h, rh = 2.55, 4.15, 1.55, 2.95, 1.2, 0.55
    z, t = LZ + GAP, 0.09
    xm, ym, zf = (x0 + x1) / 2, (y0 + y1) / 2, z + 0.15
    gable = lambda y, a=x0, b=x1, lift=0.0: [V(a, y, z + lift), V(b, y, z + lift), V(b, y, z + h), V(xm, y, z + h + rh), V(a, y, z + h)]
    f = Fine()
    f.box(V(x0, y0 + t + 0.005, z), V(x1, y1, zf), 0, step=0.3)
    f.box(V(x0 + 0.001, y0 + t + 0.005, z + 0.01), V(x0 + t, y1 - 0.01, z + h - 0.02), 0, step=0.3)
    f.box(V(x1 - t, y0 + t + 0.005, z + 0.01), V(x1 - 0.001, y1 - 0.01, z + h - 0.02), 0, step=0.3)
    f.prism(gable(y1 - t, lift=0.012), Y * t)
    p = part('shed', 'shed', f)
    anchor(S.at(xm, ym), V(xm - 0.3, ym - 0.1, LZ), Z)
    scr(p, V(x1, ym, z + 0.3), X, True)
    bd, wn, wl = Shape(), Shape(), Shape()
    for k in range(1, 8):
        y = y0 + t + (y1 - y0 - t) * k / 8
        for x, s in ((x0, -1), (x1, 1)):
            bd.box(V(x - 0.006, y - 0.007, z + 0.01), V(x + 0.006, y + 0.007, z + h - 0.02), 0)
    for k in range(1, 9):
        x = x0 + (x1 - x0) * k / 9
        bd.box(V(x - 0.007, y1 - 0.006, z + 0.01), V(x + 0.007, y1 + 0.006, z + h - 0.02), 0)
    decal(deco(p, 'dark', bd))
    for (x, s), y in (((x0, -1), ym + 0.05), ((x1, 1), ym + 0.05)):
        wn.box(V(x - 0.02, y - 0.25, z + 0.55), V(x + 0.02, y + 0.25, z + 0.98), 0.006)
        wl.box(V(x - 0.026, y - 0.21, z + 0.59), V(x + 0.026, y - 0.012, z + 0.94), 0).box(V(x - 0.026, y + 0.012, z + 0.59), V(x + 0.026, y + 0.21, z + 0.94), 0)
    wn.box(V(xm - 0.3, y1 - 0.02, z + 0.55), V(xm + 0.3, y1 + 0.02, z + 0.98), 0.006)
    wl.box(V(xm - 0.26, y1 - 0.02, z + 0.59), V(xm + 0.26, y1 + 0.026, z + 0.94), 0)
    deco(p, 'trim', wn)
    decal(deco(p, 'lit', wl))
    # one guest didn't get away in time
    deco(p, 'black', Shape().blob(V(xm + 0.05, y1 + 0.027, z + 0.72), (0.09, 0.006, 0.1), seg=12, rings=6).prism([V(xm - 0.02, y1 + 0.026, z + 0.8), V(xm + 0.12, y1 + 0.026, z + 0.8), V(xm + 0.05, y1 + 0.026, z + 0.93)], Y * 0.006))
    f = Fine()
    f.prism(gable(y0, x0 + 0.002, x1 - 0.002), Y * t)
    q = part('shed_front', 'shed', f, bev=0.006)
    o = V(xm, y0, z)
    bd = Shape()
    for k in range(1, 9):
        x = x0 + (x1 - x0) * k / 9
        bd.box(V(x - 0.007, y0 - 0.006, z + 0.01), V(x + 0.007, y0 + 0.006, z + h), 0)
    decal(deco(q, 'dark', bd))
    deco(q, 'trim', Shape().box(o + V(-0.33, -0.025, 0), o + V(0.33, 0.01, 1.03), 0.006))
    deco(q, 'c_red', Shape().box(o + V(-0.28, -0.04, 0.03), o + V(0.28, 0.01, 0.98), 0.006))
    deco(q, 'trim', K.heart(Shape(), facing(o + V(0, -0.04, 0.78), -Y), 0.075, 0.008))
    deco(q, 'brass', Shape().blob(o + V(0.21, -0.06, 0.48), (0.03,) * 3, seg=8, rings=6))
    deco(q, 'paint', Shape().box(o + V(-0.22, -0.06, 0.36), o + V(0.1, -0.035, 0.6), 0.004, None))
    for s, dz, hh in (('BEZET', 0.53, 0.07), ('(ECHT)', 0.43, 0.05)):
        text(q, 'black', s, o + V(-0.06, -0.061, dz), -Y, hh, 0.004, 0.002)
    scr(q, V(xm, y0, z + h + 0.12), -Y, True)
    scr(q, V(xm - 0.58, y0, z + 0.5), -Y, False, 0.3)
    n0 = V(rh, 0, (x1 - x0) / 2).normalized()
    for sx in (-1, 1):
        n, dn = V(sx * n0.x, 0, n0.z), V(sx * n0.z, 0, -n0.x)
        ln, ev = math.hypot(rh, (x1 - x0) / 2) + 0.15, 0.13
        fr = K.frame(V(xm + sx * 0.003, 0, z + h + rh + 0.012), dn, Y * -sx, n)
        ya, yb = (-(y1 + ev), -(y0 - ev)) if sx > 0 else (y0 - ev, y1 + ev)
        f = Fine()
        f.box(V(0, ya, 0), V(ln, yb, 0.09), 0, fr, step=0.3)
        r_ = part('shed_roof', 'roof', f)
        q = Shape()
        for k in range(5):
            q.box(V(ln * k / 5 + 0.02, ya - 0.01, 0.07), V(ln * (k + 1) / 5 + 0.03, yb + 0.01, 0.105), 0.01, fr @ Matrix.Rotation(-0.05, 4, 'Y') @ Matrix.Translation(V(0, 0, -0.05 * ln * (k + 0.5) / 5)))
        deco(r_, 'roof', q)
        for u, mc in ((-0.3, 0), (0.3, 0.35)):
            scr(r_, fr @ V(ln * 0.5, (ya + yb) / 2 + u, 0.105), n, not mc, mc)
    # what they had to put somewhere
    T = lambda name, m, x, y, half, hh, look, **k: K.thing(B, name, m, V(x, y, zf + GAP), half, hh, look, p, **k)
    q, d = T('hidden_presents', 'c_plum', 3.0, 2.25, (0.27, 0.27), 0.62, lambda s: s.box(V(-0.26, -0.26, 0), V(0.26, 0.26, 0.34), 0.012), at=(0, 0, 0.68))
    d('c_yellow', lambda s: s.box(V(-0.03, -0.267, 0), V(0.03, 0.267, 0.346), 0).box(V(-0.267, -0.03, 0), V(0.267, 0.03, 0.345), 0))
    gift(q, 3.0, 2.25, zf + GAP + 0.345, 0.17, 0.17, 0.2, 'c_teal', 'paint', 20)
    gift(q, 3.0, 2.25, zf + GAP + 0.545, 0.1, 0.1, 0.12, 'c_red', 'c_yellow', -15)
    q, d = T('helium', 'c_blue', 3.72, 2.2, (0.2, 0.2), 0.85, lambda s: s.lathe([(0.15, 0), (0.16, 0.05), (0.16, 0.55), (0.1, 0.66), (0.04, 0.7), (0.04, 0.78)], V(0, 0, 0), seg=18), at=(0, 0, 1.02))
    d('brass', lambda s: s.cyl(V(0, 0, 0.78), 0.03, 0.1, seg=8).cyl(V(0, 0, 0.72), 0.02, 0.14, axis=X, seg=8))
    d('c_red', lambda s: balloon(s, (0, 0, 0.93), 0.09))
    text(q, 'paint', 'HE', V(3.72, 2.2 - 0.162, zf + 0.35), -Y, 0.1, 0.012, 0.003)


def tree():
    x, y = -3.75, 2.25
    c = V(x, y, LZ + GAP)
    f = Fine()
    f.px.cyl(c + Z * 0.95, 0.2, 1.9, seg=10)
    f.look(lambda q: q.tube(*K.flowing([c + V(0, 0, 0.0), c + V(0.02, 0, 0.35), c + V(-0.05, 0.02, 1.1), c + V(0.02, 0, 1.9)], [0.3, 0.19, 0.15, 0.13], 4), seg=12) and [q.tube([c + V(-0.02, 0, 1.25), c + V(a, b, 1.95)], [0.09, 0.05], seg=8) for a, b in ((0.45, -0.15), (-0.4, 0.2), (-0.1, -0.4))])
    t = part('tree_trunk', 'bark', f)
    anchor(S.at(x, y), V(x, y, LZ), Z)
    scr(t, c + V(0.0, -0.2, 0.75), -Y, True)
    deco(t, 'bark', Shape().cyl(c + V(0, -0.14, 0.75), 0.13, 0.11, axis=Y, seg=14, bev=0.02))
    deco(t, 'c_teal', Shape().box(c + V(0.12, -0.34, 1.05), c + V(0.34, -0.12, 1.32), 0.012).prism([c + V(0.09, -0.36, 1.32), c + V(0.37, -0.36, 1.32), c + V(0.23, -0.36, 1.45)], Y * 0.27, 0.01))
    deco(t, 'black', Shape().cyl(c + V(0.23, -0.342, 1.22), 0.045, 0.01, axis=Y, seg=12))
    for i, (o, r) in enumerate(((V(-0.42, 0.12, 2.2), V(0.62, 0.62, 0.55)), (V(0.48, -0.12, 2.32), V(0.6, 0.62, 0.55)), (V(0.0, 0.05, 2.85), V(0.66, 0.62, 0.55)))):
        f = Fine()
        f.px.blob(c + o, r * 0.95, seg=10, rings=6)
        f.look(lambda q: q.blob(c + o, r * 0.9, seg=14, rings=9))
        p = part('crown_of_the_tree', 'leaf', f)
        ls = [Shape(), Shape()]
        K.foliage(ls, [(c + o, r)], 300, 0.095, random.Random(i))
        for m, q in zip(('leaf', 'leaf_b'), ls):
            deco(p, m, q)
        rng = random.Random(i + 9)
        q = Shape()
        for _ in range(7):
            n = V(rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(-0.1, 0.6)).normalized()
            q.blob(c + o + V(n.x * r.x, n.y * r.y, n.z * r.z), (0.07,) * 3, seg=9, rings=6)
        deco(p, 'red', q)
        n = (V(-1, 0, 0.35), V(0.6, -0.8, 0.3), Z)[i].normalized()
        k = 1 / math.sqrt((n.x / r.x) ** 2 + (n.y / r.y) ** 2 + (n.z / r.z) ** 2)
        scr(p, c + o + n * k * 1.03, n, True)
    return t


def hedge():
    """With everybody behind it who was still on the way when the elephant woke up."""
    who = ((-2.35, (('skin', 'hair', 'c_red'), ('skin_b', 'hair', 'c_yellow'))), (-0.75, (('skin', 'hair_b', 'c_teal'),)), (0.85, (('skin_b', 'hair_c', 'c_plum'), ('skin', 'hair', 'c_green'))))
    for i, (x, gs) in enumerate(who):
        p, d = S.stand('hedge', 'leaf', x, 2.8, (0.74, 0.24), 0.86, lambda q: q.box(V(-0.72, -0.2, 0), V(0.72, 0.2, 0.8), 0.05), turn=180, at=(0, -0.24, 0.45), n=-Y)
        ls = [Shape(), Shape()]
        g = at_((x, 2.8, LZ + GAP), 0)
        r = random.Random(i + 30)
        for _ in range(330):
            u, v, w = r.uniform(-0.75, 0.75), r.uniform(-0.23, 0.23), r.uniform(0.03, 0.84)
            s = r.randrange(5)
            n = (Y, -Y, Z, X, -X)[s]
            if s < 2: v = 0.215 * n.y
            elif s == 2: w = 0.82
            else: u = 0.735 * n.x
            a = r.uniform(0, 6.28)
            t = n.orthogonal().normalized()
            dd = (t * math.cos(a) + n.cross(t) * math.sin(a) + n * 0.5).normalized() * 0.08
            K.leaf(ls[_ % 2], g @ V(u, v, w), dd, dd.cross(n).normalized() * 0.045, 0.016, n)
        for m, q in zip(('leaf_b', 'grass_b'), ls):
            deco(p, m, q)
        deco(p, 'wood_b', Shape().cyl(g @ V(0, 0.235, 0.45), 0.14, 0.05, axis=Y, seg=14))
        for j, (sk, hr, ht) in enumerate(gs):
            u = (0.36 * (-1) ** j if len(gs) > 1 else 0.05)
            o = V(x + u, 2.8, LZ + 0.93)
            deco(p, sk, Shape().blob(o, (0.105, 0.1, 0.11), seg=14, rings=9).blob(o + V(-0.12, -0.17, -0.11), (0.035,) * 3, seg=7, rings=5).blob(o + V(0.12, -0.17, -0.11), (0.035,) * 3, seg=7, rings=5))
            deco(p, hr, Shape().blob(o + V(0, 0.02, 0.035), (0.112, 0.105, 0.09), seg=12, rings=8))
            deco(p, 'black', Shape().blob(o + V(-0.036, -0.094, 0.0), (0.012, 0.008, 0.016), seg=6, rings=4).blob(o + V(0.036, -0.094, 0.0), (0.012, 0.008, 0.016), seg=6, rings=4))
            deco(p, ht, Shape().cyl(o + V(0, 0.02, 0.19), 0.075, 0.2, r2=0.006, seg=12))


def everybody():
    def apron_and_cake(p, k):         # a cake behind your back is only hidden from one side
        deco(p, 'paint', Shape().cyl(V(0.0, 0.24, 0.36) * k, 0.17 * k, 0.014 * k, seg=20))
        deco(p, 'cream', Shape().cyl(V(0.0, 0.24, 0.42) * k, 0.13 * k, 0.11 * k, seg=20, bev=0.01))
        deco(p, 'red', Shape().blob(V(0, 0.24, 0.5) * k, (0.03 * k,) * 3, seg=8, rings=5))
        K.apron(B, p, 'white', k)
    S.folk('neighbour_with_cake', 'c_teal', 'navy', -1.35, -2.55, 40, 0.92, 'hair_b', 'bun', ((-0.13, 0.12, 0.36), (0.13, 0.12, 0.36)), apron_and_cake)

    def can(p, k):
        deco(p, 'c_yellow', Shape().lathe([(0.17 * k, 0.69 * k), (0.085 * k, 0.7 * k), (0.075 * k, 0.77 * k), (0.02 * k, 0.78 * k)], V(0, 0, 0), seg=16))
        deco(p, 'steel', Shape().cyl(V(0.2, -0.22, 0.36) * k, 0.07 * k, 0.13 * k, seg=14).tube([V(0.2, -0.27, 0.33) * k, V(0.2, -0.44, 0.45) * k], [0.022 * k, 0.014 * k], seg=7).cyl(V(0.2, -0.46, 0.46) * k, 0.035 * k, 0.03 * k, axis=V(0, -1, 0.5), seg=10))
        deco(p, 'water', Shape().tube([V(0.2, -0.47, 0.45) * k, V(0.2, -0.54, 0.36) * k, V(0.2, -0.57, 0.02) * k], [0.02 * k, 0.018 * k, 0.03 * k], seg=6))
    S.folk('gardener', 'c_green', 'denim', -0.35, -2.7, 62, 0.92, 'hair_c', 'short', ((-0.15, -0.1, 0.4), (0.19, -0.16, 0.46)), can)
    p, d = S.stand('drowned_tulip', 'soil', 0.42, -2.98, (0.27, 0.2), 0.17, lambda q: q.box(V(-0.3, -0.2, 0), V(0.3, 0.2, 0.12), 0.03), at=(-0.1, -0.02, 0.17))
    d('water', lambda q: q.cyl(V(0, 0, 0.125), 0.24, 0.02, seg=20))
    d('leaf_b', lambda q: q.tube([V(0.15, 0.02, 0.1), V(0.17, 0.02, 0.3), V(0.26, 0.0, 0.36), V(0.33, 0, 0.27)], [0.012] * 4, seg=6))
    d('red', lambda q: q.blob(V(0.34, 0, 0.23), (0.045, 0.045, 0.06), seg=9, rings=6))

    def post(p, k):
        deco(p, 'navy', Shape().cyl(V(0, 0, 0.72) * k, 0.088 * k, 0.055 * k, seg=16).cyl(V(0, -0.05, 0.7) * k, 0.085 * k, 0.012 * k, seg=16))
        o = [(0.2, 0.13, 0.16, 'wood', 'c_red'), (0.15, 0.12, 0.13, 'c_pink', 'paint'), (0.1, 0.09, 0.12, 'c_blue', 'c_yellow')]
        z = 0.38
        for w, dd, h, m, m2 in o:
            gift(p, 0, -0.27 * k, z * k, w * k, dd * k, h * k, m, m2, 6)
            z += h + 0.006
    S.folk('postman', 'navy', 'navy', 1.25, -2.6, -18, 0.92, 'hair', 'short', ((-0.17, -0.27, 0.4), (0.17, -0.27, 0.4)), post)

    def whistling(p, k):              # with the bunting under a jumper
        for j, m in enumerate(('c_red', 'c_yellow', 'c_blue')):
            q = Shape()
            for i in range(j, 7, 3):
                a = V(0.12 + 0.05 * i, -0.08 - 0.035 * i, 0.3 - 0.043 * i) * k
                q.prism([a, a + V(0.055, -0.03, -0.03) * k, a + V(0.012, -0.02, -0.1) * k], Y * 0.012)
            deco(p, m, q)
        deco(p, 'c_green', Shape().blob(V(0, -0.075, 0.36) * k, V(0.13, 0.1, 0.11) * k, seg=14, rings=9))
        deco(p, 'black', Shape().blob(V(0, -0.09, 0.595) * k, (0.016 * k, 0.012 * k, 0.018 * k), seg=7, rings=5))
    S.folk('child_with_bunting', 'c_green', 'c_red', 2.3, -2.45, 12, 0.74, 'hair_b', 'tails', ((-0.12, 0.1, 0.36), (0.12, 0.1, 0.36)), whistling)
    # the sign nobody asked for
    x, y, t = -3.95, -2.85, 16
    p, d = S.stand('sign', 'wood', x, y, (0.55, 0.17), 0.95, lambda q: q.box(V(-0.55, -0.03, 0.45), V(0.55, 0.03, 0.95), 0.015).box(V(-0.42, -0.025, 0), V(-0.34, 0.025, 0.5), 0.005).box(V(0.34, -0.025, 0), V(0.42, 0.025, 0.5), 0.005).box(V(-0.45, -0.17, 0), V(0.45, 0.17, 0.035), 0.008).box(V(-0.12, -0.1, 0.87), V(0.12, 0.1, 0.95), 0.01), turn=t, at=(0, 0, 0.95))
    d('paint', lambda q: q.box(V(-0.51, -0.037, 0.49), V(0.51, -0.028, 0.91), 0.004), True)
    g = at_((x, y, LZ + GAP), t)
    for s, z, h, m in (('NIETS AAN', 0.79, 0.13, 'c_red'), ('DE HAND', 0.61, 0.13, 'c_red')):
        text(p, m, s, g @ V(0, -0.038, z), g.to_3x3() @ -Y, h, 0.01, 0.004, 1.02)
    d('paint', lambda q: q.box(V(-0.51, 0.028, 0.49), V(0.51, 0.037, 0.91), 0.004), True)
    text(p, 'black', 'ECHT NIET', g @ V(0, 0.038, 0.7), g.to_3x3() @ Y, 0.13, 0.01, 0.004, 1.02)
    # the way down: somebody is letting go of a balloon
    x, y, t = -2.62, -2.55, -8
    p, d = S.stand('trap_door', 'wood_b', x, y, (0.46, 0.4), 0.17, lambda q: q.box(V(-0.46, -0.4, 0), V(0.46, 0.4, 0.13), 0.015), turn=t, at=(0.3, -0.24, 0.15))
    d('black', lambda q: q.box(V(-0.38, -0.3, 0.125), V(0.12, 0.3, 0.136), 0), True)
    d('wood', lambda q: [q.box(V(-0.4, -0.32 + 0.16 * j, 0.0), V(0.12, -0.17 + 0.16 * j, 0.03), 0.006, Matrix.Translation(V(0, 0.0, 0.17)) @ Matrix.Rotation(24 * D2R, 4, 'Y') @ Matrix.Translation(V(0.0, 0, 0.0))) for j in range(4)])
    g = at_((x, y, LZ + GAP), t)
    d('skin', lambda q: q.tube([V(-0.34, -0.05, 0.12), V(-0.4, -0.06, 0.42)], [0.045, 0.036], seg=8).blob(V(-0.4, -0.06, 0.47), (0.05, 0.04, 0.055), seg=9, rings=6))
    d('c_blue', lambda q: q.cyl(V(-0.35, -0.05, 0.2), 0.055, 0.17, axis=V(-0.2, 0, 1), seg=10))
    d('white', lambda q: q.tube([V(-0.4, -0.06, 0.48), V(-0.44, -0.04, 0.9), V(-0.4, -0.02, 1.32)], [0.006] * 3, seg=4))
    d('c_red', lambda q: balloon(q, (-0.4, -0.02, 1.55), 0.2))
    text(p, 'paint', 'NIET KIJKEN', g @ V(0.03, -0.402, 0.07), g.to_3x3() @ -Y, 0.085, 0.01, 0.003)
    # the birds' bath, taken
    p, d = S.stand('bird_bath', 'stone', 3.75, -2.35, (0.3, 0.3), 0.7, lambda q: q.lathe([(0.24, 0), (0.22, 0.08), (0.1, 0.14), (0.08, 0.48), (0.2, 0.56), (0.36, 0.64), (0.36, 0.7), (0.3, 0.7), (0.24, 0.64), (0.02, 0.62)], V(0, 0, 0), seg=24), at=(0, -0.0, 1.03))
    d('water', lambda q: q.cyl(V(0, 0, 0.665), 0.3, 0.012, seg=22))
    duck(d, 0.85, (0, 0, 0.64), 'duck', 30)
    # the vegetable patch, with a rabbit that's on its way to the party
    p, d = S.stand('vegetable_patch', 'soil', -4.12, -0.2, (0.42, 0.95), 0.17, lambda q: q.box(V(-0.42, -0.95, 0), V(0.42, 0.95, 0.13), 0.03), at=(0.05, 0.32, 0.15), more=(((-0.08, -0.38, 0.15), Z, 0.35),))
    d('wood_b', lambda q: [q.box(V(e * 0.43 - 0.025, -0.97, 0), V(e * 0.43 + 0.025, 0.97, 0.16), 0.006) for e in (-1, 1)] and [q.box(V(-0.44, e * 0.96 - 0.025, 0), V(0.44, e * 0.96 + 0.025, 0.16), 0.006) for e in (-1, 1)])
    ls = [Shape(), Shape()]
    K.foliage(ls, [(V(-4.12 + a, -0.2 + b, LZ + 0.22), V(0.15, 0.15, 0.12)) for a, b in ((-0.2, -0.72), (0.2, -0.72), (0.24, 0.72), (-0.2, 0.0))], 170, 0.1, random.Random(4))
    for m, q in zip(('leaf_b', 'grass_c'), ls):
        deco(p, m, q)
    d('leaf', lambda q: [q.tube([V(a, b, 0.12), V(a + 0.03 * e, b + 0.03, 0.3)], [0.01, 0.018], seg=5) for a, b in ((0.22, -0.3), (0.26, 0.05)) for e in (-1, 0, 1)])
    p, d = S.stand('rabbit', 'rabbit', -4.05, 1.18, (0.2, 0.2), 0.75, lambda q: K.blend(q, [(V(0, 0.03, 0.17), (0.15, 0.14, 0.17)), (V(0, -0.02, 0.41), (0.1, 0.1, 0.095)), (V(0, -0.1, 0.39), (0.045, 0.05, 0.04))], 0.036) and [q.tube([V(e * 0.05, 0.02, 0.47), V(e * 0.09, 0.05, 0.62), V(e * 0.12, 0.06, 0.75)], [0.028, 0.042, 0.012], seg=8) for e in (-1, 1)] and [q.blob(V(e * 0.09, -0.08, 0.03), (0.05, 0.1, 0.035), seg=8, rings=5) for e in (-1, 1)], turn=60, at=(0, 0.0, 0.75))
    d('c_yellow', lambda q: q.cyl(V(0, 0.0, 0.6), 0.065, 0.2, r2=0.006, seg=12))
    d('black', lambda q: [q.blob(V(e * 0.045, -0.105, 0.45), (0.013, 0.01, 0.016), seg=6, rings=4) for e in (-1, 1)] + [q.blob(V(0, -0.155, 0.4), (0.014,) * 3, seg=6, rings=4)])
    d('beak', lambda q: q.cyl(V(0.05, -0.19, 0.24), 0.035, 0.24, axis=V(0.5, -0.2, -0.8), r2=0.006, seg=9))
    d('leaf', lambda q: [q.tube([V(0.0, -0.17, 0.34), V(-0.05 + 0.03 * j, -0.16, 0.48)], [0.01, 0.016], seg=5) for j in range(3)])
    d('rabbit', lambda q: [q.tube([V(e * 0.09, -0.05, 0.28), V(0.02 + e * 0.03, -0.17, 0.27)], [0.035, 0.03], seg=7) for e in (-1, 1)])
    # grandpa keeps watch
    x, y, t = -1.4, 1.95, 180
    p, d = S.stand('grandpa_on_the_bench', 'wood', x, y, (0.5, 0.22), 0.72, lambda q: [q.box(V(-0.5, -0.2 + 0.1 * j, 0.27), V(0.5, -0.115 + 0.1 * j, 0.3), 0.006) for j in range(4)] and [q.box(V(-0.5, 0.19, 0.4 + 0.12 * j), V(0.5, 0.215, 0.49 + 0.12 * j), 0.006) for j in range(3)] and [q.box(V(e * 0.42 - 0.03, -0.18, 0), V(e * 0.42 + 0.03, 0.22, 0.27), 0.004).box(V(e * 0.42 - 0.03, 0.2, 0.25), V(e * 0.42 + 0.03, 0.23, 0.72), 0) for e in (-1, 1)], turn=t, at=(-0.32, -0.02, 0.31))
    K.human(B, p, at_((x, y, LZ + GAP + 0.3), t) @ Matrix.Translation(V(0.1, 0.02, 0)) @ Matrix.Scale(1.15, 4), 'c_plum', trousers='dark', hair='hair_c', arms=((-0.17, -0.24, 0.24), (0.17, -0.24, 0.24)))
    d('paint', lambda q: [q.box(V(min(0.1, 0.1 + e * 0.25), -0.012, -0.16), V(max(0.1, 0.1 + e * 0.25), 0.0, 0.16), 0, Matrix.Translation(V(0, -0.31, 0.6))) for e in (-1, 1)])
    d('black', lambda q: [q.box(V(0.1 + e * 0.13 - 0.09, -0.326, 0.5 + 0.055 * j), V(0.1 + e * 0.13 + 0.09, -0.32, 0.515 + 0.055 * j), 0) for e in (-1, 1) for j in range(5)] + [q.cyl(V(0.1 + e * 0.05, -0.322, 0.69), 0.026, 0.014, axis=Y, seg=10) for e in (-1, 1)])
    # and what stands about in a garden
    x, y, t = 0.95, 1.85, 200
    p, d = S.stand('wheelbarrow', 'c_red', x, y, (0.3, 0.3), 0.5, lambda q: q.prism([V(-0.26, -0.26, 0.2), V(0.26, -0.26, 0.2), V(0.3, 0.32, 0.2), V(-0.3, 0.32, 0.2)], Z * 0.2, 0.015), turn=t, at=(0, 0.02, 0.58))
    d('wood', lambda q: [q.tube([V(e * 0.2, 0.3, 0.24), V(e * 0.22, -0.6, 0.36)], [0.02] * 2, seg=6).tube([V(e * 0.2, -0.16, 0.22), V(e * 0.2, -0.2, 0.0)], [0.018] * 2, seg=6) for e in (-1, 1)])
    d('rubber', lambda q: K.torus(q, V(0, 0.42, 0.12), 0.09, 0.03, axis=X, seg=18, ring=7))
    d('note', lambda q: [K.torus(q, V(0.14 * math.cos(a), 0.02 + 0.14 * math.sin(a), 0.42 + 0.05 * (j % 3)), 0.06, 0.018, axis=V(math.cos(3 * a), math.sin(2 * a), 0.6), seg=12, ring=5) for j, a in enumerate(K.span(0, 5.6, 7))])
    d('c_pink', lambda q: [K.torus(q, V(0.1 * math.cos(a + 1), 0.02 + 0.1 * math.sin(a + 1), 0.46 + 0.05 * (j % 2)), 0.06, 0.018, axis=V(math.cos(2 * a), math.sin(5 * a), 0.5), seg=12, ring=5) for j, a in enumerate(K.span(0, 5.0, 5))])
    p, d = S.stand('tulips', 'soil', 4.12, 0.35, (0.3, 0.75), 0.17, lambda q: q.box(V(-0.3, -0.75, 0), V(0.3, 0.75, 0.13), 0.03), at=(0.02, 0.0, 0.15))
    d('stone_b', lambda q: [q.blob(V(sx * 0.3, -0.7 + 0.2 * j, 0.06), (0.07, 0.1, 0.08), seg=7, rings=5) for sx in (-1, 1) for j in range(8)] + [q.blob(V(-0.18 + 0.18 * j, sy * 0.76, 0.06), (0.1, 0.07, 0.08), seg=7, rings=5) for sy in (-1, 1) for j in range(3)])
    r = random.Random(8)
    tl = [(r.uniform(-0.2, 0.2), v + r.uniform(-0.04, 0.04), r.uniform(0.32, 0.46)) for v in K.span(-0.62, 0.62, 13) if abs(v) > 0.2]
    d('leaf', lambda q: [q.tube([V(a, b, 0.1), V(a, b, h)], [0.012] * 2, seg=5).tube([V(a, b, 0.12), V(a + 0.05, b + 0.04, 0.26)], [0.022, 0.004], seg=4) for a, b, h in tl])
    for k, m in enumerate(('bloom', 'bloom_b', 'bloom_c')):
        d(m, lambda q: [q.cyl(V(a, b, h + 0.05), 0.045, 0.11, r2=0.052, seg=7).cyl(V(a, b, h + 0.0), 0.02, 0.05, r2=0.045, seg=7) for a, b, h in tl[k::3]])
    # a mouse paints the elephant's toenails, for tonight
    p, d = S.stand('nail_polish', 'wood_b', 0.4, -1.72, (0.2, 0.2), 0.62, lambda q: q.cyl(V(0, 0, 0.07), 0.17, 0.05, seg=16, bev=0.01) and [q.cyl(V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.03), 0.02, 0.07, seg=6) for a in (0.5, 2.6, 4.7)], turn=172, at=(0, 0, 0.55))
    mouse(d, 1.0, (0, 0.0, 0.09), 0, 'c_teal', ((-0.13, -0.04, 0.12), (0.08, -0.17, 0.22)))
    d('red', lambda q: q.cyl(V(-0.15, -0.05, 0.15), 0.045, 0.1, seg=10).cyl(V(0.07, -0.29, 0.25), 0.016, 0.05, axis=Y, seg=6))
    d('black', lambda q: q.cyl(V(0.08, -0.22, 0.27), 0.008, 0.12, axis=V(0, 1, 0.1), seg=5).cyl(V(-0.15, -0.05, 0.23), 0.024, 0.07, seg=8))
    # garden gnome: it knows how to keep quiet
    p, d = S.stand('gnome', 'c_blue', -4.2, -1.75, (0.2, 0.2), 0.78, lambda q: q.lathe([(0.17, 0), (0.18, 0.1), (0.13, 0.3), (0.09, 0.36)], V(0, 0, 0), seg=16), turn=35, at=(0, 0, 0.78))
    d('skin', lambda q: q.blob(V(0, 0, 0.42), (0.1, 0.1, 0.1), seg=12, rings=8).blob(V(0, -0.11, 0.42), (0.03,) * 3, seg=7, rings=5).tube([V(0.13, -0.05, 0.28), V(0.14, -0.15, 0.31), V(0.02, -0.17, 0.35)], [0.035, 0.032, 0.028], seg=7).cyl(V(0.0, -0.165, 0.39), 0.011, 0.07, seg=6))
    d('white', lambda q: q.blob(V(0, -0.07, 0.32), (0.095, 0.06, 0.12), seg=12, rings=8))
    d('c_red', lambda q: q.cyl(V(0, 0.01, 0.62), 0.11, 0.3, r2=0.012, seg=14))
    d('black', lambda q: [q.blob(V(e * 0.038, -0.092, 0.455), (0.011, 0.008, 0.014), seg=6, rings=4) for e in (-1, 1)] + [q.blob(V(e * 0.08, -0.13, 0.03), (0.06, 0.09, 0.04), seg=8, rings=5) for e in (-1, 1)])
    # its breakfast, which it has forgotten as well
    p, d = S.stand('bucket_of_peanuts', 'c_teal', 1.32, -1.62, (0.22, 0.22), 0.34, lambda q: q.lathe([(0.15, 0), (0.2, 0.3), (0.215, 0.3), (0.215, 0.33), (0.18, 0.33), (0.17, 0.26), (0.02, 0.26)], V(0, 0, 0), seg=20), at=(0, 0, 0.37))
    r = random.Random(17)
    d('wood', lambda q: [q.blob(V(a + e * 0.022, b, 0.3 + 0.05 * (1 - (a * a + b * b) / 0.026)), (0.032, 0.026, 0.026), seg=7, rings=5) for a, b in ((r.uniform(-0.11, 0.11), r.uniform(-0.11, 0.11)) for _ in range(20)) for e in (-1, 1)] + [q.blob(V(a + e * 0.022, b, 0.03), (0.032, 0.026, 0.026), seg=7, rings=5) for a, b in ((0.3, -0.08), (-0.26, -0.18)) for e in (-1, 1)])
    d('steel', lambda q: K.torus(q, V(0, 0, 0.3), 0.215, 0.01, axis=V(0, 1, 0.35), seg=24, ring=4) and K.torus(q, V(0, 0, 0.06), 0.163, 0.008, seg=20, ring=4))
    text(p, 'paint', '7', V(1.32, -1.62 - 0.187, LZ + GAP + 0.17), V(0, -1, -0.12), 0.12, 0.02, 0.004)

    # right under its belly, with the last thing they needed
    def seven(p, k):
        fr = facing(V(0.0, -0.3, 0.52) * k, -Y)
        deco(p, 'c_red', K.letters(Shape(), '7', fr, 0.42 * k, 0.08 * k, 0.012, curve=3))
        deco(p, 'fire_b', Shape().blob(V(0.02, -0.3, 0.82) * k, V(0.03, 0.03, 0.06) * k, seg=8, rings=6))
        deco(p, 'c_pink', Shape().cyl(V(0, 0.01, 0.8) * k, 0.07 * k, 0.2 * k, r2=0.006 * k, seg=12))
    S.folk('guest_with_the_candle', 'c_plum', 'dark', -1.0, -0.62, -20, 0.86, 'hair', 'long', ((-0.13, -0.24, 0.42), (0.13, -0.24, 0.42)), seven)
    # a mole that came up a bit too early
    p, d = S.stand('early_mole', 'soil_b', 3.62, -0.62, (0.2, 0.2), 0.46, lambda q: q.lathe([(0.24, 0), (0.2, 0.08), (0.12, 0.13), (0.02, 0.13)], V(0, 0, 0), seg=14), turn=-10, at=(0, 0, 0.48))
    d('mole', lambda q: K.blend(q, [(V(0, 0.02, 0.18), (0.11, 0.1, 0.12)), (V(0, -0.02, 0.32), (0.085, 0.085, 0.075)), (V(0, -0.1, 0.3), (0.035, 0.06, 0.032))], 0.034))
    d('pink', lambda q: [q.blob(V(e * 0.1, -0.1, 0.17), (0.045, 0.045, 0.02), seg=8, rings=5) for e in (-1, 1)] + [q.blob(V(0, -0.165, 0.305), (0.02,) * 3, seg=7, rings=5)])
    d('c_yellow', lambda q: q.cyl(V(0, 0.0, 0.43), 0.06, 0.15, r2=0.006, seg=12))
    d('black', lambda q: [K.torus(q, V(e * 0.04, -0.1, 0.35), 0.03, 0.006, axis=Y, seg=12, ring=4) for e in (-1, 1)])
    # a shrub that wasn't here yesterday
    p, d = S.stand('shrub_with_feet', 'c_red', 1.9, 2.45, (0.24, 0.24), 0.9, lambda q: q.lathe([(0.15, 0.09), (0.2, 0.32), (0.23, 0.32), (0.23, 0.38), (0.19, 0.38), (0.02, 0.36)], V(0, 0, 0), seg=18), turn=200, at=(0, 0.0, 0.92))
    ls = [Shape(), Shape()]
    K.foliage(ls, [(V(1.9, 2.45, LZ + 0.66), V(0.27, 0.27, 0.3))], 170, 0.085, random.Random(14), core=ls[0])
    for m, q in zip(('leaf_b', 'grass_c'), ls):
        deco(p, m, q)
    d('black', lambda q: [q.blob(V(e * 0.09, -0.06, 0.04), (0.065, 0.12, 0.05), seg=9, rings=6) for e in (-1, 1)] + [q.blob(V(e * 0.05, -0.275, 0.7), (0.02, 0.012, 0.026), seg=7, rings=5) for e in (-1, 1)])
    d('white', lambda q: [q.blob(V(e * 0.05, -0.26, 0.7), (0.045, 0.02, 0.05), seg=9, rings=6) for e in (-1, 1)])
    # the photographer: a box with a lens
    p, d = S.stand('photographer_in_a_box', 'wood', 3.2, -2.8, (0.24, 0.2), 0.46, lambda q: q.box(V(-0.24, -0.2, 0.05), V(0.24, 0.2, 0.44), 0.01), turn=152, at=(0, 0.02, 0.44))
    d('black', lambda q: q.cyl(V(0, -0.24, 0.27), 0.07, 0.14, axis=Y, seg=16).box(V(-0.17, -0.206, 0.12), V(-0.05, -0.19, 0.15), 0) and [q.blob(V(e * 0.1, -0.03, 0.03), (0.055, 0.1, 0.035), seg=8, rings=5) for e in (-1, 1)])
    d('pane', lambda q: q.cyl(V(0, -0.315, 0.27), 0.055, 0.01, axis=Y, seg=16))
    d('lamp', lambda q: q.box(V(0.1, -0.215, 0.33), V(0.2, -0.19, 0.4), 0.004))
    d('wood_b', lambda q: q.box(V(-0.243, -0.03, 0.44), V(0.243, 0.03, 0.446), 0))
    # sunflowers that look at the elephant instead of the sun
    p, d = S.stand('sunflowers', 'soil', -2.55, 2.0, (0.4, 0.2), 0.17, lambda q: q.box(V(-0.42, -0.2, 0), V(0.42, 0.2, 0.13), 0.03), at=(0.0, -0.02, 0.15), turn=12)
    sf = ((-0.28, 0.03, 1.1), (0.24, 0.05, 1.28), (0.34, -0.08, 0.8))
    d('leaf', lambda q: [q.tube([V(a, b, 0.1), V(a + 0.03, b, h * 0.6), V(a, b, h)], [0.02, 0.018, 0.015], seg=6) for a, b, h in sf] + [K.leaf(q, V(a + e * 0.09, b, h * (0.35 + 0.12 * e)), V(e * 0.09, 0, 0.03), V(0, 0.05, 0)) for a, b, h in sf for e in (-1, 1)])
    d('bloom_b', lambda q: [K.leaf(q, V(a + 0.13 * math.cos(t), b - 0.03, h + 0.13 * math.sin(t)), V(math.cos(t), 0, math.sin(t)) * 0.065, V(-math.sin(t), 0, math.cos(t)) * 0.032) for a, b, h in sf for t in (math.pi * j / 6.5 for j in range(13))])
    d('bark', lambda q: [q.cyl(V(a, b - 0.03, h), 0.085, 0.05, axis=Y, seg=14, bev=0.012) for a, b, h in sf])
    # a cat with its paws over its eyes, so nobody can see it
    p, d = S.stand('cat_that_hides', 'cake', 3.35, -1.55, (0.2, 0.22), 0.5, lambda q: K.blend(q, [(V(0, 0.05, 0.14), (0.14, 0.15, 0.14)), (V(0, -0.05, 0.34), (0.11, 0.1, 0.09))], 0.036) and [q.cyl(V(e * 0.065, -0.03, 0.43), 0.036, 0.075, axis=V(e * 0.3, 0, 1), r2=0.003, seg=7).tube([V(e * 0.11, 0.0, 0.2), V(e * 0.12, -0.13, 0.26), V(e * 0.045, -0.15, 0.35)], [0.04, 0.036, 0.036], seg=8) for e in (-1, 1)] and q.tube([V(0.1, 0.15, 0.05), V(0.24, 0.1, 0.05), V(0.24, -0.06, 0.06)], [0.035, 0.032, 0.02], seg=7), turn=25, at=(0, 0.04, 0.47))
    d('c_blue', lambda q: q.cyl(V(0, -0.01, 0.5), 0.05, 0.15, r2=0.005, seg=10))


# ===================================================================== build =====================================================================
foundation()
soil()
dens()
cellar()
lawn()
legs()
body()
head()
on_its_back()
shed()
tree()
hedge()
everybody()

K.fewer_shades(K.FAMILIES + (('paint', 'white', 'trim', 'cream', 'fleece'), ('iron', 'dark', 'black'), ('c_red', 'red', 'wool'), ('note', 'c_yellow', 'bloom_b'), ('leaf_b', 'grass_c'), ('leaf', 'grass_b')))
B.join()
print('faces nobody sees:', K.cull_hidden())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.09, base=0.95, decal_ao=0.25, grain={'wood': ((1.0, 14.0, 14.0), 0.16), 'wood_b': ((1.0, 14.0, 14.0), 0.16), 'soil': ((7.0, 7.0, 7.0), 0.18), 'grass': ((5.0, 5.0, 5.0), 0.14), 'skin_e': ((3.0, 3.0, 3.0), 0.1)})
    print('meshes saved:', K.mix_colours(ROOT, 'elephant'))
B.save(ROOT, 'elephant')
