"""The jukebox for Unscrew: a jukebox as big as a house in the wall of a night café. There are no records in it: a band of crickets plays
everything live, and a little girl has just picked "Alle eendjes" for the hundredth time. The records are in the cellar, where the mice ride
on them, and right under the jukebox the snails are dancing a slow one.

Nothing is static: floor, cellar, soil and foundation come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/jukebox.blend and exports games/unscrew/real/jukebox.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/jukebox.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: the jukebox from its gold cricket down: the arches, the fireflies in the attic, the band, the dressing room, the coins.
Its front, sides and back can go early, and show who is in there. Then the café's floor, the cellar and the snails.

No deadlocks, because every screw points up, outwards, or down where nothing is below it (only the foundation):
  * whatever stands on something hides its anchors: arch > attic > stage > dressing room > plinth > floor > cellar and soil > foundation;
  * everything that stands in the café or in the alley has its screws on top, so nothing there ever points at the jukebox;
  * the front of the jukebox points to the front, its back to the back, its sides sideways and its arches up.
"""
# ruff: noqa: B023, E731
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
import unscrew_rooms as R  # noqa: E402
from unscrew_kit import Shape, Fine, bx, sb, solid, facing, at_, into, duck, snail  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(77)


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
PI = math.pi
D2R = PI / 180
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, opacity
B = K.Build({
    # the jukebox
    'body': ('#b4323a', 0.42, 0.05), 'body_b': ('#8a2230', 0.45, 0.05), 'trim': ('#f3e3c2', 0.5), 'chrome': ('#c3c9d2', 0.3, 0.55), 'gold': ('#e6b04a', 0.34, 0.45), 'cloth': ('#8c5a2a', 0.8),
    'tube': ('#ffa53a', 0.35, 0.0, 1.5), 'tube_b': ('#ff6f8f', 0.35, 0.0, 1.35), 'bubble': ('#fff3cf', 0.3, 0.0, 1.5), 'lamp': ('#ffe9b0', 0.4, 0.0, 2.0), 'neon': ('#5ff0e0', 0.4, 0.0, 1.8), 'neon_p': ('#ff6fc4', 0.4, 0.0, 1.7), 'fire': ('#d8ff6a', 0.4, 0.0, 2.2),
    'glass': ('#bfe3ea', 0.06, 0.1, 0, 0.16), 'inside': ('#5a4a6e', 0.85), 'boards': ('#a8743f', 0.8), 'curtain': ('#7a2a5c', 0.85), 'sky': ('#2f4f8a', 0.85), 'wave': ('#4fa3c4', 0.7),
    # the café
    'tiles': ('#efe6d8', 0.55), 'tiles_b': ('#2e4a5c', 0.55), 'plaster': ('#4f9a94', 0.8), 'plaster_b': ('#e9dfc8', 0.75), 'brick': ('#8c5563', 0.92), 'brick_b': ('#7b4757', 0.92), 'mortar': ('#6a4256', 0.95),
    'seat': ('#d2493f', 0.5), 'bar': ('#3a7f8c', 0.5), 'top': ('#f4ead6', 0.4), 'awning': ('#e0a53a', 0.75), 'van': ('#3f6fa8', 0.42, 0.1), 'van_b': ('#f3ead6', 0.45), 'booth': ('#c23a36', 0.5),
    # underneath
    'paving': ('#77708a', 0.95), 'paving_b': ('#655e78', 0.95), 'concrete': ('#9d96aa', 0.9), 'concrete_b': ('#867f95', 0.9), 'soil': ('#76564e', 0.95), 'soil_b': ('#604541', 0.95), 'soil_c': ('#8f6b5e', 0.95),
    'rock': ('#968e9a', 0.95), 'rock_b': ('#b0a8b2', 0.95), 'wall': ('#d8cfd2', 0.7), 'parquet': ('#c08a52', 0.65), 'parquet_b': ('#a87443', 0.65),
    # things
    'steel': ('#747b88', 0.45, 0.4), 'black': ('#221f2b', 0.6), 'vinyl': ('#1d1a24', 0.35), 'rubber': ('#2a2832', 0.9), 'wood': ('#b98a58', 0.8), 'wood_b': ('#7f5637', 0.8), 'leather': ('#8a5a38', 0.7), 'paint': ('#f8f3e6', 0.6),
    'white': ('#f7f4ee', 0.85), 'red': ('#d2433a', 0.5), 'pink': ('#f3a3b0', 0.75), 'yellow': ('#f2c53d', 0.5), 'green': ('#4f9a5c', 0.8), 'copper': ('#c27a45', 0.35, 0.5), 'plum': ('#84498a', 0.8), 'teal': ('#2b98a3', 0.75),
    'gum': ('#ff9ec4', 0.6), 'gum_b': ('#9adfb4', 0.6), 'salad': ('#8cc152', 0.8), 'water': ('#6fd0ea', 0.12, 0.1, 0.1), 'cream': ('#fbf0da', 0.6), 'cherry': ('#d8283a', 0.4), 'brown': ('#6e4326', 0.8), 'bronze': ('#b8863a', 0.5),
    # who is there
    'cricket': ('#86b04a', 0.6), 'cricket_b': ('#6d9540', 0.6), 'pale': ('#eef0cf', 0.75), 'skin': ('#e3ab84', 0.7), 'skin_b': ('#8a5a3c', 0.7), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85), 'hair_c': ('#c9c6c2', 0.85),
    'c_red': ('#c8463f', 0.8), 'c_blue': ('#3a6fae', 0.8), 'c_green': ('#3f9364', 0.8), 'c_yellow': ('#eab13e', 0.8), 'navy': ('#2c3557', 0.85), 'denim': ('#4c6a94', 0.9),
    'dog': ('#c98f58', 0.85), 'mouse': ('#a39fa8', 0.9), 'shell': ('#c9793f', 0.55), 'shell_b': ('#8f6fae', 0.55), 'snail': ('#e6c88e', 0.6), 'duck': ('#ffd43c', 0.45), 'beak': ('#f28a2b', 0.5), 'beetle': ('#c23a4a', 0.35), 'beetle_b': ('#3a3f7a', 0.35),
})
part, scr, anchor = B.part, B.scr, B.anchor


def deco(host, m, sh, min_cx=0.0, **k):
    """B.deco(), but nothing at all for an empty shape."""
    if not sh.bm.faces:
        sh.bm.free()
        return None
    return B.deco(host, m, sh, min_cx, **k)


def decal(o):
    return o and K.decal(o)


G = 0.006     # half the seam between two slabs
GAP = 0.007   # what stands on something stands this far above it

# ===================================================================== the plan =====================================================================
# x: left to right, y: front to back, z: up.
X0, X1, YY = -4.7, 4.7, 3.6
BZ0, BZ = 0.2, 0.45             # the foundation
AZ0, GZ = 1.357, 1.66           # the floor: its underside, and what everything stands on
HX, HY = -1.5, -0.62            # the cellar lies to the right of HX and in front of HY
W, T = 2.05, 0.16               # the jukebox: half its width, and how thick its skin is
JF, JB = -0.5, 1.75             # its front and its back
P0, P1 = GZ + GAP, 2.02         # its plinth
L2, L3, LA = 3.27, 4.36, 6.42   # the undersides of the dressing room's floor, of the stage and of the attic's floor
TH = 0.14                       # how thick those are
ZS = 5.7                        # where its sides turn into the arch
R0 = 1.49                       # the inside of the glowing arch: half the width of the window
WY = 1.32                       # the café's back wall: its front, 0.17 thick
S = K.Site(B, GZ, GAP, G)
stand, folk = S.stand, S.folk
DOWN = ((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4))


def text(host, m, s, at, d, h, depth=0.012, fat=0.003, spacing=1.05, mc=0.0, curve=2):
    return decal(deco(host, m, K.letters(Shape(), s, facing(at, d), h, depth, fat, spacing, curve=curve), mc))


def put(host, name, m, c, half, h, look, turn=0.0, mc=0.0, at=None, n=Z, more=(), hide=True):
    """thing() at c on a part."""
    c = Vector(c)
    p, d = K.thing(B, name, m, c + Z * GAP, half, h, look, host if hide else None, turn, mc, at, n, GAP, more)
    return p, d


def arch(r, a, y=0.0):
    """A point on a circle round the middle of the arch: 0 is right, 90 is on top."""
    return V(r * math.cos(a * D2R), y, ZS + r * math.sin(a * D2R))


def ring(sh, r0, r1, a0, a1, y0, y1, n=18, coarse=7):
    """A piece of an arch, r0 to r1 thick and y0 to y1 deep."""
    def add(bm, n):
        A = K.span(a0, a1, n)
        K.slab_into(bm, [[arch(r1, a, y) for y in K.span(y0, y1, max(1, n // 4))] for a in A], [[arch(r0, a, y) for y in K.span(y0, y1, max(1, n // 4))] for a in A], False)
        for f in bm.faces:
            f.smooth = False
    add(sh.bm, n)
    if getattr(sh, 'px', None) is not None:
        add(sh.px.bm, coarse)
    return sh


# ===================================================================== the crickets =====================================================================
def cricket(d, fr=None, arms=((-0.17, -0.14, 0.24), (0.17, -0.14, 0.24)), lids=0.55, turn=0.0, nod=0.0, tilt=0.0, bow='red', tails='black', m='cricket', legs='stand', mouth='flat', look=0.0):
    """A cricket on its hind legs, 0.58 high to the top of its head, looking to -y, in the evening dress it was born in. lids: how far its
    eyes are shut, 0 to 1 (these have been up all night). turn, nod and tilt move its head, in degrees. mouth: 'flat', 'sing' or 'glad'.
    legs: 'stand', 'sit' (hips at 0.2) or None. It needs 'pale', 'white' and 'black'. Returns the frame of its head."""
    fr = Matrix.Identity(4) if fr is None else fr
    H = fr @ Matrix.Translation((0, -0.012, 0.475)) @ Matrix.Rotation(turn * D2R, 4, 'Z') @ Matrix.Rotation(nod * D2R, 4, 'X') @ Matrix.Rotation(tilt * D2R, 4, 'Y')
    I = lambda fn, f=fr: (lambda q: into(q, fn, f))

    def body(q):
        K.blend(q, [(V(0, 0.03, 0.2), (0.092, 0.085, 0.16)), (V(0, 0, 0.335), (0.083, 0.07, 0.075))], 0.036)
        for s, a in zip((-1, 1), arms):
            u, v = V(s * 0.075, -0.005, 0.355), V(*a)
            e = u.lerp(v, 0.5) + V(s * 0.03, 0.01, -0.035)
            q.tube([u, e, v], [0.025, 0.02, 0.017], seg=6).blob(v, (0.026,) * 3, seg=7, rings=4)
        for s in (-1, 1):
            if legs == 'stand':
                q.tube([V(s * 0.07, 0.05, 0.17), V(s * 0.125, 0.12, 0.27), V(s * 0.155, 0.15, 0.335)], [0.045, 0.036, 0.02], seg=7)
                q.tube([V(s * 0.155, 0.15, 0.335), V(s * 0.125, 0.07, 0.16), V(s * 0.095, 0.0, 0.02)], [0.02, 0.015, 0.015], seg=6)
                q.blob(V(s * 0.095, -0.045, 0.018), (0.028, 0.065, 0.018), seg=7, rings=4)
            elif legs == 'sit':
                q.tube([V(s * 0.06, 0.02, 0.1), V(s * 0.09, -0.1, 0.2), V(s * 0.1, -0.16, 0.235)], [0.045, 0.034, 0.02], seg=7)
                q.tube([V(s * 0.1, -0.16, 0.235), V(s * 0.095, -0.2, 0.1), V(s * 0.095, -0.21, 0.0)], [0.02, 0.015, 0.015], seg=6)
                q.blob(V(s * 0.095, -0.245, 0.0), (0.028, 0.06, 0.018), seg=7, rings=4)
    d(m, I(body))
    d(m, I(lambda q: q.blob(V(0, 0, 0), (0.098, 0.088, 0.1), seg=14, rings=9).blob(V(0, -0.045, -0.04), (0.062, 0.05, 0.05), seg=10, rings=6), H))
    # feelers
    d(m, I(lambda q: [q.tube(*K.flowing([V(s * 0.035, -0.05, 0.08), V(s * 0.075, -0.09, 0.16), V(s * 0.15, -0.08, 0.215), V(s * 0.23, -0.03, 0.2)], [0.009, 0.008, 0.006, 0.004], 3), seg=4) for s in (-1, 1)], H))
    d('pale', I(lambda q: q.blob(V(0, -0.032, 0.2), (0.066, 0.068, 0.125), seg=10, rings=7).blob(V(0, -0.03, 0.33), (0.05, 0.052, 0.055), seg=8, rings=6)))
    if tails:       # its wings are a tailcoat
        def coat(q):
            for s in (-1, 1):
                into(q, lambda t: t.blob(V(0, 0, 0), (0.062, 0.03, 0.19), seg=9, rings=7), Matrix.Translation(V(s * 0.05, 0.092, 0.22)) @ Matrix.Rotation(s * 7 * D2R, 4, 'Y') @ Matrix.Rotation(12 * D2R, 4, 'X'))
        d(tails, I(coat))
    if bow:
        d(bow, I(lambda q: [q.cyl(V(s * 0.03, -0.075, 0.385), 0.008, 0.045, axis=X * s, r2=0.026, seg=6) for s in (-1, 1)] and q.blob(V(0, -0.08, 0.385), (0.012,) * 3, seg=6, rings=4)))
    # eyes, and the lids over them
    if lids < 0.95:
        d('white', I(lambda q: [q.blob(V(s * 0.052, -0.066, 0.028), (0.036, 0.03, 0.042), seg=9, rings=7) for s in (-1, 1)], H))
        d('black', I(lambda q: [q.blob(V(s * 0.048 + look * 0.012, -0.0945, 0.014), (0.013, 0.007, 0.016), seg=7, rings=5) for s in (-1, 1)], H))
    if lids > 0.05:
        def lid(q):
            for s in (-1, 1):
                k = len(q.bm.verts)
                q.blob(V(s * 0.052, -0.064, 0.028), (0.041, 0.035, 0.047), seg=10, rings=8)
                q.bm.verts.ensure_lookup_table()
                cut = 0.028 + 0.045 * (1 - 2 * lids)
                for v in q.bm.verts[k:]:
                    v.co.z = max(v.co.z, cut)
        d('cricket_b' if m == 'cricket' else m, I(lid, H))
    if mouth == 'sing':
        d('black', I(lambda q: q.blob(V(0, -0.092, -0.05), (0.022, 0.012, 0.026), seg=8, rings=5), H))
    else:
        w = 0.018 if mouth == 'glad' else -0.006
        d('black', I(lambda q: q.tube([V(-0.03, -0.088, -0.052 + w), V(0, -0.098, -0.056), V(0.03, -0.088, -0.052 + w)], [0.005] * 3, seg=4), H))
    return H


def crk(host, name, c, turn=0.0, k=1.0, base=None, mc=0.0, h=0.58, half=(0.19, 0.19), at=None, face=0.0, **kw):
    """A cricket as a part of its own, standing at c on host. base(shape) draws what it stands or sits on, in its own colour.
    Returns the part, deco() and the frame of its head, all at size k."""
    M = Matrix.Scale(k, 4)
    p, d = put(host, name, kw.get('m', 'cricket'), c, (half[0] * k, half[1] * k), h * k, lambda q: into(q, base, M) if base else q.box(V(-0.02, -0.02, 0), V(0.02, 0.02, 0.012), 0), turn, mc, at)
    dk = lambda m, fn, *a: d(m, lambda q: into(q, fn, M), *a)
    H = cricket(dk, turn=face, **kw)
    dk.g = at_(Vector(c) + Z * GAP, turn, k)
    return p, dk, H


def mouse(d, k=1.0, at=(0, 0, 0), turn=0.0, scarf='c_red', arms=((-0.1, -0.1, 0.16), (0.1, -0.1, 0.16)), tilt=0.0):
    """A mouse looking to -y, 0.44 high for k = 1."""
    fr = at_(at, turn, k) @ Matrix.Rotation(tilt * D2R, 4, 'X')
    I = lambda fn: (lambda q: into(q, fn, fr))
    d('mouse', I(lambda s: K.blend(s, [(V(0, 0.02, 0.13), (0.1, 0.09, 0.13)), (V(0, -0.02, 0.3), (0.075, 0.075, 0.07)), (V(0, -0.1, 0.285), (0.03, 0.05, 0.028))], 0.034 / min(1, k) ** 0.6)))
    d('mouse', I(lambda s: [s.tube([V(e * 0.07, 0, 0.21), V(*a)], [0.03, 0.024], seg=6).blob(V(*a), (0.028,) * 3, seg=6, rings=4) for e, a in zip((-1, 1), arms)] + [s.cyl(V(e * 0.07, 0.005, 0.385), 0.055, 0.016, axis=Y, seg=12) for e in (-1, 1)]))
    d('pink', I(lambda s: [s.cyl(V(e * 0.07, -0.005, 0.385), 0.038, 0.012, axis=Y, seg=10) for e in (-1, 1)] + [s.blob(V(0, -0.152, 0.29), (0.014,) * 3, seg=6, rings=4), s.tube([V(0.05, 0.08, 0.04), V(0.16, 0.12, 0.05), V(0.2, 0.06, 0.12)], [0.014, 0.011, 0.005], seg=5)]))
    d('black', I(lambda s: [s.blob(V(e * 0.032, -0.082, 0.325), (0.011, 0.009, 0.013), seg=6, rings=4) for e in (-1, 1)]))
    if scarf:
        d(scarf, I(lambda s: K.hoop(s, [(0.07, 0), (0.09, 0), (0.09, 0.035), (0.07, 0.035)], V(0, 0, 0.215), seg=12)))


def note(q, o, k=0.1, ex=X, two=False):
    """A note of music, flat, standing up."""
    fr = K.frame(o, ex, ex.cross(Z) * -1, Z)
    P = lambda x, z: fr @ V(x * k, 0, z * k)
    n = ex.cross(Z)
    for x in ((0, 0.9) if two else (0,)):
        into(q, lambda s: s.blob(V(0, 0, 0), (0.3 * k, 0.1 * k, 0.22 * k), seg=8, rings=5), K.frame(P(x, 0), ex, n * -1, Z))
        K.bar(q, P(x + 0.26, 0.05), P(x + 0.26, 1.5), 0.08 * k, 0.08 * k, side=n)
    if two:
        q.prism([P(0.22, 1.5), P(1.2, 1.5), P(1.2, 1.2), P(0.22, 1.2)], n * 0.08 * k)
    else:
        q.prism([P(0.26, 1.5), P(0.62, 1.05), P(0.6, 0.8), P(0.26, 1.15)], n * 0.08 * k)
    return q


# ===================================================================== under the ground =====================================================================
BXS = (X0, -1.5, 1.6, X1)
MX = 2.3                        # half the width of the floor slab that carries the jukebox, and of the snails' ballroom under it
BY = 2.86                       # the back of that ballroom
CW = 0.17                       # the cellar's back wall
SOIL = {}


def foundation():
    r = random.Random(5)
    for i, (p, a, b, c, d) in enumerate(S.slabs('foundation', [(-YY, HY, BXS), (HY, YY, BXS)], BZ0, BZ, 'concrete', 0.03, 0.4)):
        xm, ym = (a + b) / 2, (c + d) / 2
        for u, v, mc in ((-0.85, -0.7, 0), (0.85, 0.7, 0), (0.0, 0.0, 0.5)):
            scr(p, V(xm + u, ym + v, BZ0), -Z, not mc, mc)
        rb = Shape()
        for k in (-1.25, -0.42, 0.42, 1.25):
            sb(rb, xm + k - 0.05, xm + k + 0.05, c + 0.12, d - 0.12, 0.15, BZ0 + 0.02, 0.01)
        for u in (-1.05, 1.05):
            for v in (-1.2, 1.2):
                rb.cyl(V(xm + u, ym + v, 0.12), 0.13, 0.2, seg=14)
        deco(p, 'concrete_b', rb)
        gm = [Shape(), Shape()]         # what people do with their gum
        for _ in range(9):
            u, v = r.uniform(a + 0.2, b - 0.2), r.uniform(c + 0.2, d - 0.2)
            if min(math.hypot(u - xm - e, v - ym - w) for e, w in ((-0.85, -0.7), (0.85, 0.7), (0, 0))) < 0.24 or min(abs(u - xm - k) for k in (-1.25, -0.42, 0.42, 1.25)) < 0.1:
                continue
            gm[r.randrange(2)].blob(V(u, v, BZ0 - 0.002), (r.uniform(0.04, 0.07), r.uniform(0.04, 0.065), 0.022), seg=8, rings=4)
        for m, q in zip(('gum', 'gum_b'), gm):
            deco(p, m, q)
        if i < 3:                       # the cellar's floor
            t = Shape()
            n0 = max(a, HX)
            for j in range(10):
                for k in range(int((b - n0) / 0.32) + 1):
                    if (k + j + i) % 2 == 0 and n0 + k * 0.32 + 0.02 < b:
                        sb(t, n0 + k * 0.32, min(n0 + (k + 1) * 0.32, b), c + j * 0.3, min(c + (j + 1) * 0.3, d), BZ - 0.004, BZ + 0.002)
            decal(deco(p, 'concrete_b', t))
        else:                           # and the snails' ballroom, which has parquet
            x0, x1, y0, y1 = max(a, -MX), min(b, MX), HY + CW + 0.01, BY
            R.herringbone(B, p, (x0, x1, y0, y1), BZ, ('parquet', 'parquet', 'parquet_b'), RND, 0.42, 0.105)


def soils():
    zt = AZ0 - GAP
    zb = BZ + GAP
    # in front on the left: the beetles' rehearsal room
    a, b, c, d = X0, HX - G, -YY, HY - G
    f = Fine()
    K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 0, zb, zt, 0.3, 2.95, 0.6, 1.27, 0.8, step=0.05, even=True)
    p = SOIL['front'] = part('soil', 'soil', f)
    K.soil_face(B, p, V(a, c, 0), X, b - a, -Y, BZ, zt, RND, lambda u, z: 0.18 < u < 3.05)
    K.soil_face(B, p, V(a, d, 0), -Y, d - c, -X, BZ, zt, RND)
    scr(p, V(a, -1.1, 0.9), -X, True)
    scr(p, V(a, -2.3, 0.9), -X, False, 0.3)
    anchor(p, V(-3.4, -1.3, zt), Z)
    anchor(S.at(-3.2, -1.2, 'foundation'), V(-3.2, -1.2, BZ), Z)
    decal(deco(p, 'wall', sb(Shape(), b - 0.004, b + 0.012, c, d, BZ + 0.02, zt - 0.01)))
    # behind it, to the left and the right of the ballroom; the one on the right has the queue for the ball in it
    for nm, a, b in (('left', X0, -MX - G), ('right', MX + G, X1)):
        c, d = HY + G, YY
        f = Fine()
        if nm == 'right':
            K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 1, zb, zt, 0.62, 3.6, 0.6, 1.27, 0.8, step=0.05, even=True)
            n, xo = X, b
            K.soil_face(B, p := part('soil', 'soil', f), V(b, c, 0), Y, d - c, X, BZ, zt, RND, lambda u, z: 0.5 < u < 3.7)
        else:
            f = bx(a, b, c, d, zb, zt)
            n, xo = -X, a
            p = part('soil', 'soil', f, bev=0.02)
            K.soil_face(B, p, V(a, d, 0), -Y, d - c, -X, BZ, zt, RND)
            scr(p, V(xo, 0.6, 0.9), n, True)
            scr(p, V(xo, 2.6, 0.9), n, False, 0.3)
        SOIL[nm] = p
        K.soil_face(B, p, V(b, d, 0), -X, b - a, Y, BZ, zt, RND)
        scr(p, V((a + b) / 2 + 0.3, d, 0.9), Y, True)
        anchor(p, V((a + b) / 2, 2.2, zt), Z)
        anchor(S.at((a + b) / 2, 1.6, 'foundation'), V((a + b) / 2, 1.6, BZ), Z)
        q = Shape()
        x = b if nm == 'left' else a
        sb(q, x - 0.012, x + 0.012, HY + CW, BY, BZ + 0.02, zt - 0.01)
        decal(deco(p, 'curtain', q))
    # behind the ballroom
    a, b, c, d = -MX + G, MX - G, BY, YY
    p = SOIL['back'] = part('soil', 'soil', bx(a, b, c, d, zb, zt), bev=0.02)
    K.soil_face(B, p, V(b, d, 0), -X, b - a, Y, BZ, zt, RND)
    scr(p, V(-1.4, d, 0.9), Y, True)
    scr(p, V(1.4, d, 0.9), Y, False, 0.35)
    anchor(p, V(0.9, 3.25, zt), Z)
    anchor(S.at(-0.6, 3.2, 'foundation'), V(-0.6, 3.2, BZ), Z)
    decal(deco(p, 'curtain', sb(Shape(), a, b, c - 0.012, c + 0.004, BZ + 0.02, zt - 0.01)))
    # the cellar's back wall, with its pipes, bricks in front and velvet behind
    for a, b in ((HX + 0.0, 1.6 - G), (1.6 + G, X1)):
        c, d = HY + G, HY + CW
        if b > MX:
            b = MX - G
        a = max(a, -MX)
        p = part('cellar_wall', 'wall', bx(a, b, c, d, zb, zt), bev=0.01)
        xm = (a + b) / 2
        if a < 0:
            for x in (-0.9, 0.9):
                anchor(p, V(x, (c + d) / 2, zt), Z)
        else:
            anchor(p, V(xm, (c + d) / 2, zt), Z)
        SOIL['wall_l' if a < 0 else 'wall_r'] = p
        decal(deco(p, 'curtain', sb(Shape(), a, b, d - 0.004, d + 0.01, BZ + 0.02, zt - 0.01)))
        q, t = Shape(), Shape()
        q.cyl(V(xm, c - 0.05, 1.27), 0.032, b - a - 0.02, axis=X, seg=10)
        deco(p, 'copper', q)
        R.masonry(B, p, V(a, c, 0), X, b - a, -Y, BZ + 0.02, zt - 0.01, 0.26, 0.115, ('paving', 'plaster_b'), 'paving', 0.0)
    # and the wall on the right, where the cellar borders on the soil
    decal(deco(SOIL['right'], 'wall', sb(Shape(), MX + G, X1, HY + G - 0.012, HY + G + 0.004, BZ + 0.02, zt - 0.01)))


def ground():
    zm = (AZ0 + GZ) / 2
    rows = [(-YY, -1.75, (X0, -1.55, 1.75, X1)), (-1.75, 1.4, (X0, -MX, MX, X1)), (1.4, YY, (X0, 0.0, X1))]
    for i, (p, a, b, c, d) in enumerate(S.slabs('ground', rows, AZ0, GZ, lambda a, b, c, d: 'paving' if c > 1 else 'tiles', step=0.4)):
        xm, ym = (a + b) / 2, (c + d) / 2
        if i < 3:
            scr(p, V(xm - (0.6 if i != 2 else -0.5), c, zm), -Y, True)
            scr(p, V(xm + (0.7 if i != 2 else -0.6), c, zm), -Y, False, 0.3)
        if a == X0:
            scr(p, V(a, ym - 0.1, zm), -X, i in (3, 6), 0 if i in (3, 6) else 0.4)
        if b == X1:
            scr(p, V(b, ym - 0.1, zm), X, i in (5, 7), 0 if i in (5, 7) else 0.4)
        if i > 5:
            scr(p, V(xm - 0.8, d, zm), Y, True)
            scr(p, V(xm + 0.9, d, zm), Y, False, 0.35)
        if i < 6:                       # chequered tiles, laid cornerwise
            q = Shape()
            s, r2 = 0.46, math.sqrt(0.5)
            for u in range(-24, 24):
                for v in range(-24, 24):
                    if (u + v) % 2:
                        continue
                    poly = R.clip([(r2 * (x - y), r2 * (x + y)) for x, y in ((u * s, v * s), ((u + 1) * s, v * s), ((u + 1) * s, (v + 1) * s), (u * s, (v + 1) * s))], a + 0.012, b - 0.012, c + 0.012, d - 0.012)
                    if len(poly) > 2 and not (i == 4 and -1.9 < sum(t[0] for t in poly) / len(poly) < 1.9 and sum(t[1] for t in poly) / len(poly) > -0.2):
                        R.quad(q, [V(x, y, GZ + 0.0025) for x, y in poly], Z)
            decal(deco(p, 'tiles_b', q))
            e = Shape()                 # a chrome edge, as on a table in here
            if c < -3:
                sb(e, a, b, c - 0.012, c + 0.01, GZ - 0.075, GZ - 0.045)
                sb(e, a, b, c - 0.012, c + 0.01, AZ0 + 0.045, AZ0 + 0.075)
            if b == X1:
                sb(e, b - 0.01, b + 0.012, c, d, GZ - 0.075, GZ - 0.045)
                sb(e, b - 0.01, b + 0.012, c, d, AZ0 + 0.045, AZ0 + 0.075)
            if a == X0:
                sb(e, a - 0.012, a + 0.01, c, d, GZ - 0.075, GZ - 0.045)
                sb(e, a - 0.012, a + 0.01, c, d, AZ0 + 0.045, AZ0 + 0.075)
            if e.bm.faces:
                deco(p, 'chrome', e)
        else:                           # the alley: cobbles, a gutter, a puddle
            jt, cb = Shape(), Shape()
            K.joints(jt, a + 0.01, b - 0.01, c, d - 0.01, GZ, 0.24, 0.17, 0.007, True)
            for _ in range(26):
                k, j = RND.randrange(int((b - a) / 0.24)), RND.randrange(int((d - c) / 0.17))
                sb(cb, a + k * 0.24 + 0.02, a + k * 0.24 + 0.22, c + j * 0.17 + 0.02, c + j * 0.17 + 0.15, GZ - 0.004, GZ + 0.004)
            decal(deco(p, 'paving_b', cb))
            decal(deco(p, 'concrete_b', jt))


# ===================================================================== the jukebox =====================================================================
FL = {}
YI0, YI1 = JF + T + GAP, JB - T - GAP           # the space inside, from front to back
WI = W - T - GAP


def lens(q, x0, x1, y0, y1, z0, z1, n=1):
    sb(q, x0, x1, y0, y1, z0, z1, 0.0)


def tube_v(host, x, y, z0, z1, r, seed=1, flip=1):
    """An upright bubble tube, half sunk into a column: glowing liquid with bubbles, between chrome caps."""
    q, b, c = Shape(), Shape(), Shape()
    q.cyl(V(x, y, (z0 + z1) / 2), r, z1 - z0, seg=16)
    rr = random.Random(seed)
    n = int((z1 - z0) / 0.17)
    for k in range(n):
        s = rr.uniform(0.025, 0.055)
        b.blob(V(x + rr.uniform(-0.07, 0.07), y - r * 0.93, z0 + 0.1 + (z1 - z0 - 0.2) * (k + rr.random() * 0.6) / n), (s, 0.022, s * 1.1), seg=8, rings=5)
    for z in (z0, z1):
        c.cyl(V(x, y, z), r + 0.035, 0.09, seg=18, bev=0.012)
    deco(host, 'tube', q)
    deco(host, 'bubble', b)
    deco(host, 'chrome', c)


def shell():
    # the plinth
    for s in (-1, 1):
        a, b = sorted((s * G, s * 2.13))
        p = part('plinth', 'body_b', bx(a, b, JF - 0.13, JB + 0.02, P0, P1, step=0.35), bev=0.03)
        FL['plinth', s] = p
        for y in (0.2, 1.1):
            anchor(S.at(s * 1.2, y), V(s * 1.2, y, GZ), Z, 0 if y < 1 else 0.3)
        scr(p, V(s * 1.55, JF - 0.13, P0 + 0.19), -Y, True)
        scr(p, V(s * 2.13, 0.55, P0 + 0.19), X * s, False, 0.2)
        scr(p, V(-1.75 if s < 0 else 0.95, JB + 0.02, P0 + 0.19), Y, False, 0.4)
        q = Shape()
        for z in (P0 + 0.05, P1 - 0.07):
            sb(q, *((-2.145, 0) if s < 0 else (0, 2.145)), JF - 0.145, JF - 0.12, z, z + 0.03, 0.004)
            sb(q, *sorted((s * 2.12, s * 2.145)), JF - 0.145, JB + 0.03, z, z + 0.03, 0.004)
        deco(p, 'chrome', q)
        q = Shape()                                 # boards inside
        K.joints(q, a, b, YI0, YI1, P1, 1.0, 0.17, 0.005, True)
        decal(deco(p, 'wood_b', q))
    # the floors: dressing room, stage and attic
    for nm, z, w in (('dressing', L2, WI), ('stage', L3, WI), ('attic', LA, math.sqrt(1.883 ** 2 - (LA + TH - ZS) ** 2) - 0.012)):
        for s in (-1, 1):
            a, b = sorted((s * G, s * w))
            p = part(f'{nm}_floor', 'boards', bx(a, b, YI0, YI1, z, z + TH, step=0.35), bev=0.008, seg=1)
            FL[nm, s] = p
            if nm != 'attic':
                anchor(p, V(s * w, 0.1, z + TH / 2), X * s)
                anchor(p, V(s * w, 1.1, z + TH / 2), X * s, 0.3)
            q = Shape()
            K.joints(q, a, b, YI0, YI1, z + TH, 1.1, 0.16, 0.005, True)
            decal(deco(p, 'wood_b', q))
            q = Shape()
            for k in range(3):
                sb(q, s * w * (0.2 + 0.3 * k) - 0.04, s * w * (0.2 + 0.3 * k) + 0.04, YI0 + 0.05, YI1 - 0.05, z - 0.05, z + 0.01)
            deco(p, 'wood_b', q)
    # the columns with the bubble tubes
    y0 = JF - 0.08
    for s in (-1, 1):
        a, b = sorted((s * 1.5, s * W))
        p = part('column', 'body', bx(a, b, y0, JF + T, P1 + GAP, ZS - 0.004, step=0.3), bev=0.03)
        xm = s * 1.775
        tube_v(p, xm, y0 + 0.02, P1 + 0.2, 3.72, 0.155, 3 + s)
        tube_v(p, xm, y0 + 0.02, 4.12, ZS - 0.12, 0.155, 8 + s)
        q = Shape()
        q.box(V(xm - 0.2, y0 - 0.16, 3.8), V(xm + 0.2, y0 + 0.02, 4.04), 0.03)
        for x in (a + 0.035, b - 0.035):
            q.box(V(x - 0.014, y0 - 0.02, P1 + 0.1), V(x + 0.014, y0 + 0.01, ZS - 0.03), 0.004)
        deco(p, 'chrome', q)
        scr(p, V(xm, y0 - 0.16, 3.92), -Y, True)
        anchor(FL['stage', s], V(s * 1.7, YI0, L3 + TH / 2), -Y)
    # the glowing arch
    for s in (-1, 1):
        a0, a1 = (90.2, 179.9) if s < 0 else (0.1, 89.8)
        f = ring(Fine(), 1.5, W, a0, a1, y0, JF + T, 22, 8)
        p = part('arch', 'body', f, bev=0.02, seg=1)
        FL['arch', s] = p
        q = Shape()
        K.torus(q, V(0, y0 + 0.02, ZS), 1.775, 0.155, axis=-Y, seg=26, ring=10, **(dict(a0=3, a1=87) if s < 0 else dict(a0=93, a1=177)))
        # which way round a torus goes depends on its axis: put it on the right side
        xs = sum(v.co.x for v in q.bm.verts)
        if xs * s < 0:
            for v in q.bm.verts:
                v.co.x = -v.co.x
            for fc in q.bm.faces:
                fc.normal_flip()
        deco(p, 'tube_b', q)
        bb, rr = Shape(), random.Random(20 + s)
        for k in range(15):
            r, t = rr.uniform(0.025, 0.055), a0 + 4 + (a1 - a0 - 8) * (k + 0.5 * rr.random()) / 15
            bb.blob(arch(1.775 + rr.uniform(-0.07, 0.07), t, y0 + 0.02 - 0.147), (r, 0.022, r), seg=8, rings=5)
        deco(p, 'bubble', bb)
        q = Shape()
        for r in (1.535, 2.015):
            A = K.span(a0, a1, 24)
            q.tube([arch(r, t, y0 - 0.002) for t in A], [0.018] * 25, seg=6)
        for t in ((45,) if s > 0 else (135,)):
            into(q, lambda e: e.box(V(-0.2, -0.17, -0.13), V(0.2, 0.03, 0.13), 0.03), Matrix.Translation(arch(1.775, t, y0)) @ Matrix.Rotation(-(t - 90) * D2R, 4, 'Y') @ Matrix.Rotation(PI / 2, 4, 'Y') @ Matrix.Identity(4))
            scr(p, arch(1.775, t, y0 - 0.17), -Y, True)
        for t in ((2, 88) if s > 0 else (92, 178)):
            into(q, lambda e: e.cyl(V(0, 0, 0), 0.185, 0.08, seg=18), Matrix.Translation(arch(1.775, t, y0 + 0.02)) @ Matrix.Rotation(-t * D2R, 4, 'Y'))
        deco(p, 'chrome', q)
    # the sides, and what's on them
    for s in (-1, 1):
        for i, (z0, z1) in enumerate(((P1 + GAP, 3.9 - G), (3.9 + G, ZS - 0.004))):
            a, b = sorted((s * (W - T), s * W))
            p = part('side', 'body', bx(a, b, YI0, YI1, z0, z1, step=0.3), bev=0.012)
            FL['side', s, i] = p
            zz = (2.35, 4.2)[i]
            scr(p, V(s * W, (0.05, 0.0)[i], (2.42, 5.3)[i]), X * s, True)
            scr(p, V(s * W, (1.05, 0.95)[i], (2.42, 5.3)[i]), X * s, False, 0.2)
            q, t = Shape(), Shape()
            for k in range(3):
                z = ((2.18, 2.24, 2.3), (5.52, 5.58, 5.64))[i][k] - (0.0 if i else 0.0)
                sb(q, *sorted((s * (W - 0.004), s * (W + 0.014))), YI0 + 0.01, YI1 - 0.01, z - 0.012, z + 0.012, 0.004)
            deco(p, 'chrome', q)
            decal(deco(p, 'inside', sb(t, *sorted((s * (W - T - 0.002), s * (W - T + 0.002))), YI0, YI1, z0, z1)))
    # the arches over it
    for j, (a0, a1) in enumerate(((0.2, 44.8), (45.2, 89.8), (90.2, 134.8), (135.2, 179.8))):
        f = ring(Fine(), W - T, W, a0, a1, YI0, YI1, 10, 4)
        p = part('arch_shell', 'body', f, bev=0.012, seg=1)
        FL['shell', j] = p
        am = (a0 + a1) / 2
        n = arch(1, am) - V(0, 0, ZS)
        scr(p, arch(W, am, 0.1), n, True)
        scr(p, arch(W, am, 1.15), n, False, 0.25)
        q = Shape()
        for y in (YI0 + 0.07, 0.625, YI1 - 0.07):
            A = K.span(a0, a1, 10)
            K.shell(q, lambda t, u: arch(W + 0.016, t, y + u), lambda t, u: arch(W - 0.004, t, y + u), (a0, a1), (-0.03, 0.03), (10, 1))
        deco(p, 'chrome', q)
        q = Shape()
        K.shell(q, lambda t, u: arch(W - T + 0.002, t, u), lambda t, u: arch(W - T - 0.003, t, u), (a0, a1), (YI0 + 0.005, YI1 - 0.005), (8, 2))
        decal(deco(p, 'inside', q))
    front()
    back()
    crown()
    fire_escape()


def front():
    # the grille, in two halves, with a medallion over the middle
    zg0, zg1, zc = P1 + GAP, 3.6 - GAP, 2.86
    C = V(0, JF, zc)
    for s in (-1, 1):
        a, b = sorted((s * 0.004, s * 1.49))
        p = part('grille', 'cloth', bx(a, b, JF, JF + T, zg0, zg1, step=0.2), bev=0.01, seg=1)
        FL['grille', s] = p
        ch, fr, sp = Shape(), Shape(), Shape()
        for z0, z1 in ((zg0, zg0 + 0.09), (zg1 - 0.09, zg1)):
            sb(fr, a, b, JF - 0.045, JF + 0.01, z0, z1, 0.012)
        sb(fr, *sorted((s * 1.49, s * 1.4)), JF - 0.045, JF + 0.01, zg0, zg1, 0.012)
        for k in range(7):             # rays from the middle, cut off at the frame
            t = (-66 + 22 * k) * D2R
            d = V(s * math.cos(t), 0, math.sin(t))
            r1 = min(1.41 / max(1e-3, abs(d.x)), (zg1 - 0.08 - zc) / d.z if d.z > 0.01 else 9, (zg0 + 0.08 - zc) / d.z if d.z < -0.01 else 9)
            K.bar(ch, C + d * 0.42 - Y * 0.012, C + d * r1 - Y * 0.012, 0.034, 0.03, side=Y)
        for r in (0.62, 0.86, 1.1, 1.34):
            pts = []
            for k in range(33):
                t = (-90 + 180 * k / 32) * D2R
                q = C + V(s * math.cos(t) * r, -0.014, math.sin(t) * r)
                if zg0 + 0.08 < q.z < zg1 - 0.08 and s * q.x > 0.015:
                    pts.append(q)
            if len(pts) > 2:
                runs, run = [], [pts[0]]
                for u, v in zip(pts, pts[1:]):
                    if (v - u).length < r * 0.2:
                        run.append(v)
                    else:
                        runs.append(run)
                        run = [v]
                for run in runs + [run]:
                    if len(run) > 1:
                        sp.tube(run, [0.013] * len(run), seg=5)
        deco(p, 'body', fr)
        deco(p, 'chrome', ch)
        deco(p, 'gold', sp)
        q = Shape()                     # light behind the cloth, low in the corners
        for k in range(3):
            q.cyl(V(s * (1.16 - 0.17 * k), JF - 0.006, zg0 + 0.17), 0.045, 0.02, axis=Y, seg=12)
        deco(p, 'tube_b', q)
        anchor(p, V(s * 0.2, JF, zc + s * 0.2), -Y)
        scr(p, V(s * 1.22, JF - 0.0, 3.32), -Y, True)
        scr(p, V(s * 0.75, JF - 0.0, zg0 + 0.2), -Y, False, 0.3)
        decal(deco(p, 'inside', sb(Shape(), a, b, JF + T - 0.002, JF + T + 0.002, zg0, zg1)))
    p = part('medallion', 'body_b', Fine().cyl(V(0, JF - GAP - 0.08, zc), 0.47, 0.16, axis=Y, seg=40, bev=0.02))
    y = JF - GAP - 0.16
    q = Shape()
    K.torus(q, V(0, y, zc), 0.44, 0.028, axis=Y, seg=40, ring=8)
    K.torus(q, V(0, y, zc), 0.37, 0.01, axis=Y, seg=36, ring=5)
    deco(p, 'chrome', q)
    q = Shape()
    note(q, V(-0.09, y - 0.01, zc - 0.12), 0.21, X, True)
    deco(p, 'gold', q)
    scr(p, V(0.0, y, zc - 0.28), -Y, True)
    # the shelf with the keys: nine songs, but nobody ever gets past number seven
    pr = [(JF + T, 3.6), (JF - 0.03, 3.6), (JF - 0.45, 3.7), (JF - 0.45, 3.82), (JF - 0.07, 4.2), (JF - 0.07, 4.42), (JF + T, 4.42)]
    f = Fine()
    f.px.prism([V(-1.49, y, z) for y, z in pr], X * 2.98)
    f.look(lambda q: K.loft(q, [[V(x, y, z) for y, z in pr] for x in K.span(-1.49, 1.49, 12)], False))
    p = part('keyboard', 'trim', f, bev=0.02)
    FL['keys'] = p
    n = V(0, -1, 1).normalized()
    u = V(0, 1, 1).normalized()
    mid = V(0, JF - 0.26, 4.01)
    fr = lambda x, v=0.0, w=0.0: K.frame(V(x, 0, 0) + mid + u * v + n * w, X, u, n)
    k7, kk, cards, ink = Shape(), [Shape(), Shape()], Shape(), Shape()
    for k in range(9):
        x = -1.08 + 0.27 * k
        up = 0.045 if k != 6 else 0.018
        (k7 if k == 6 else kk[k % 2]).box(V(-0.105, -0.13, -0.01), V(0.105, 0.09, up), 0.014, fr(x))
        cards.box(V(-0.105, 0.115, -0.004), V(0.105, 0.215, 0.012), 0.003, fr(x))
        K.letters(ink, str(k + 1), fr(x, -0.015, up), 0.115, 0.007, 0.004, curve=2)
        for v in (0.145, 0.18):
            ink.box(V(-0.07, v - 0.006, 0.012), V(0.07 - 0.03 * ((k + (v > 0.15)) % 3), v + 0.006, 0.014), 0, fr(x))
    deco(p, 'tube_b', k7)
    deco(p, 'body', kk[0])
    deco(p, 'body', kk[1])
    decal(deco(p, 'paint', cards))
    decal(deco(p, 'black', ink))
    for x in (-1.36, 1.36):
        scr(p, fr(x, -0.02) @ V(0, 0, 0), n, True, 0)
        deco(p, 'chrome', Shape().cyl(fr(x, -0.02) @ V(0, 0, 0.0), 0.1, 0.012, axis=n, seg=18))
    # what's playing, and how often it has been asked for
    yv = JF - 0.07
    q = Shape().box(V(-1.42, yv - 0.02, 4.225), V(1.42, yv + 0.01, 4.4), 0.008)
    deco(p, 'chrome', q)
    deco(p, 'vinyl', Shape().box(V(-1.4, yv - 0.026, 4.24), V(1.4, yv - 0.01, 4.385), 0))
    deco(p, 'neon', K.letters(Shape(), 'ALLE EENDJES', facing(V(-0.42, yv - 0.026, 4.312), -Y), 0.098, 0.008, 0.003, 1.12, curve=2))
    deco(p, 'lamp', K.letters(Shape(), '100 ×', facing(V(0.98, yv - 0.026, 4.312), -Y), 0.112, 0.008, 0.005, 1.1, curve=2))
    q = Shape()                         # the coin slot
    q.box(V(-1.27, JF - 0.47, 3.715), V(-0.97, JF - 0.44, 3.805), 0.006)
    deco(p, 'chrome', q)
    deco(p, 'black', Shape().box(V(-1.17, JF - 0.476, 3.75), V(-1.07, JF - 0.46, 3.765), 0))
    text(p, 'body', 'KREKELS', V(0.12, JF - 0.451, 3.757), -Y, 0.075, 0.01, 0.003, 1.35)
    # the window
    zb = 4.42 + GAP
    y1 = JF + 0.14
    for s in (-1, 1):
        A = K.span(0, 90, 14)
        E = lambda t, r: V(s * r * math.cos(t * D2R), JF, ZS + r * math.sin(t * D2R))
        c0 = 0.004
        pts = [V(s * c0, JF, zb), V(s * R0, JF, zb)] + [E(t, R0) for t in A[:-1]] + [V(s * c0, JF, ZS + R0)]
        f = Fine()
        f.px.prism([V(s * c0, JF, zb), V(s * R0, JF, zb)] + [E(t, R0) for t in K.span(0, 90, 6)[:-1]] + [V(s * c0, JF, ZS + R0)], Y * 0.14)

        def look(q):
            q.box(V(*(min(s * c0, s * R0), JF, zb)), V(max(s * c0, s * R0), y1, zb + 0.12), 0.008)
            q.box(V(min(s * c0, s * 0.055), JF, zb + 0.11), V(max(s * c0, s * 0.055), y1, ZS + R0 - 0.02), 0.006)
            q.box(V(min(s * (R0 - 0.08), s * R0), JF, zb + 0.11), V(max(s * (R0 - 0.08), s * R0), y1, ZS + 0.01), 0.006)
            K.slab_into(q.bm, [[E(t, R0), E(t, R0) + Y * 0.14] for t in A], [[E(t, R0 - 0.08), E(t, R0 - 0.08) + Y * 0.14] for t in A], False)
        f.look(look)
        p = part('window', 'chrome', f)
        FL['window', s] = p
        g = Shape()
        ym = JF + 0.07
        g.prism([V(s * 0.05, ym, zb + 0.1), V(s * 1.42, ym, zb + 0.1)] + [E(t, 1.42) + Y * 0.07 for t in A[:-1]] + [V(s * 0.05, ym, ZS + 1.42)], Y * 0.01)
        decal(deco(p, 'glass', g))
        for x, z, mc in ((0.75, zb + 0.165, 0), (0.92, ZS + 0.92, 0.15)):
            o = V(s * x, JF, z)
            deco(p, 'chrome', Shape().box(V(s * x - 0.11, JF, zb + 0.05), V(s * x + 0.11, JF + 0.12, zb + 0.26), 0.03) if not mc else Shape().cyl(V(s * x, JF + 0.06, z), 0.12, 0.115, axis=Y, seg=16))
            scr(p, o, -Y, not mc, mc)


def back():
    y0, y1 = JB - T, JB
    zs = (P1 + GAP, 3.9, ZS)
    for s in (-1, 1):
        a, b = sorted((s * 0.004, s * W))
        for i in range(2):
            p = part('back', 'body_b', bx(a, b, y0, y1, zs[i] + (G if i else 0), zs[i + 1] - G, step=0.35), bev=0.012)
            FL['back', s, i] = p
            decal(deco(p, 'inside', sb(Shape(), a, b, y0 - 0.002, y0 + 0.002, zs[i] + 0.01, zs[i + 1] - 0.01)))
        A = K.span(0, 90, 12)
        E = lambda t, r=W: V(s * r * math.cos(t * D2R), y0, ZS + r * math.sin(t * D2R))
        f = Fine()
        o0 = V(s * 0.004, y0, ZS + G)
        f.px.prism([o0, V(s * W, y0, ZS + G)] + [E(t) for t in K.span(0, 90, 6)[1:-1]] + [V(s * 0.004, y0, ZS + W)], Y * T)
        f.look(lambda q: q.prism([o0, V(s * W, y0, ZS + G)] + [E(t) for t in A[1:-1]] + [V(s * 0.004, y0, ZS + W)], Y * T))
        p = part('back_top', 'body_b', f, bev=0.012)
        FL['back', s, 2] = p
        decal(deco(p, 'inside', Shape().prism([o0 - Y * 0.002 + V(s * 0.0, 0, 0.01)] + [E(t, 1.88) - Y * 0.002 for t in A[:-1]] + [V(s * 0.004, y0 - 0.002, ZS + 1.88)], Y * 0.004)))
        q = Shape()                     # a chrome rim
        q.tube([E(t, W - 0.05) + Y * (T + 0.002) for t in A], [0.018] * 13, seg=6)
        deco(p, 'chrome', q)


def crown():
    zt = ZS + W
    f = Fine()
    f.px.box(V(-0.55, JF - 0.12, zt - 0.05), V(0.55, 0.95, zt + 0.26), 0)
    f.look(lambda q: q.box(V(-0.62, JF - 0.14, zt - 0.09), V(0.62, 0.97, zt + 0.1), 0.02).box(V(-0.55, JF - 0.12, zt + 0.09), V(0.55, 0.95, zt + 0.26), 0.02))
    p = part('crown', 'trim', f)
    FL['crown'] = p
    anchor(FL['arch', -1], arch(W, 96, -0.42), arch(1, 96) - V(0, 0, ZS))
    anchor(FL['shell', 1], arch(W, 84, 0.12), arch(1, 84) - V(0, 0, ZS))
    anchor(FL['shell', 2], arch(W, 96, 0.68), arch(1, 96) - V(0, 0, ZS))
    q = Shape()
    for z in (zt + 0.09, zt + 0.25):
        q.box(V(-0.635, JF - 0.155, z - 0.014), V(0.635, 0.985, z + 0.014), 0.005) if z < zt + 0.2 else q.box(V(-0.565, JF - 0.135, z - 0.014), V(0.565, 0.965, z + 0.012), 0.005)
    deco(p, 'gold', q)
    deco(p, 'body', Shape().box(V(-0.545, JF - 0.1, zt + 0.255), V(0.545, 0.93, zt + 0.268), 0.004))
    text(p, 'body', '7', V(0, JF - 0.121, zt + 0.175), -Y, 0.12, 0.012, 0.005)
    scr(p, V(-0.4, 0.72, zt + 0.268), Z, True)
    scr(p, V(0.4, 0.72, zt + 0.268), Z, False, 0.3)
    # the gold cricket, playing on a violin
    c = V(0, 0.1, zt + 0.268)
    M = Matrix.Scale(1.65, 4)
    s, d = put(p, 'gold_cricket', 'gold', c, (0.3, 0.26), 0.95, lambda q: q.lathe([(0.27, 0), (0.27, 0.04), (0.2, 0.07), (0.17, 0.12)], seg=26), at=(0, 0.0, 1.07))
    g = lambda m, fn, *a: d('gold' if m != 'bronze' else m, lambda q: into(q, fn, Matrix.Translation(V(0, 0, 0.11)) @ M), *a)
    cricket(g, None, ((0.03, -0.17, 0.4), (0.2, -0.2, 0.4)), lids=1.0, turn=-18, nod=-6, tilt=14, bow=None, tails='gold', m='gold', mouth='glad')
    g('bronze', lambda q: violin(q, V(0.03, -0.11, 0.4), V(0.85, -0.55, 0.05), 0.3))
    g('gold', lambda q: q.tube([V(0.2, -0.24, 0.42), V(0.02, -0.17, 0.62)], [0.008, 0.006], seg=5))


def violin(q, o, d, ln, strings=None, up=None):
    """A violin (or, bigger, a double bass) from its foot at o along d."""
    d = Vector(d).normalized()
    n = (up or V(-0.3, -0.7, 0.8)) if up is None else Vector(up)
    n = (n - d * n.dot(d)).normalized()
    s = n.cross(d)
    fr = K.frame(o, s, d, n)
    into(q, lambda e: e.blob(V(0, 0.17, 0), (0.155, 0.17, 0.055), seg=12, rings=6).blob(V(0, 0.42, 0), (0.125, 0.14, 0.05), seg=12, rings=6).box(V(-0.09, 0.2, -0.045), V(0.09, 0.4, 0.045), 0.02).box(V(-0.028, 0.48, 0.0), V(0.028, 0.96, 0.05), 0.008).blob(V(0, 0.98, 0.02), (0.045, 0.045, 0.04), seg=8, rings=5), fr @ Matrix.Scale(ln, 4))
    return fr @ Matrix.Scale(ln, 4)


def fire_escape():
    """The back of the jukebox: the artists' entrance downstairs, a stage door upstairs, and an iron stair between them."""
    bk = lambda s, i: FL['back', s, i]
    y = JB + 0.004
    # the stage door, with somebody's sandwich in the window
    p = bk(-1, 1)
    x, z = -0.72, L3 + TH
    deco(p, 'chrome', Shape().box(V(x - 0.31, y - 0.02, z), V(x - 0.25, y + 0.03, z + 0.97), 0.006).box(V(x + 0.25, y - 0.02, z), V(x + 0.31, y + 0.03, z + 0.97), 0.006).box(V(x - 0.31, y - 0.02, z + 0.92), V(x + 0.31, y + 0.03, z + 0.98), 0.006))
    deco(p, 'curtain', Shape().box(V(x - 0.25, y - 0.02, z), V(x + 0.25, y + 0.018, z + 0.92), 0.004))
    deco(p, 'lamp', Shape().cyl(V(x, y + 0.012, z + 0.66), 0.13, 0.02, axis=Y, seg=20))
    deco(p, 'chrome', K.torus(Shape(), V(x, y + 0.02, z + 0.66), 0.135, 0.018, axis=Y, seg=20, ring=6).blob(V(x + 0.19, y + 0.04, z + 0.42), (0.024,) * 3, seg=8, rings=5))
    q = Shape()                     # a shadow behind the glass: a head with two feelers
    q.cyl(V(x, y + 0.02, z + 0.62), 0.055, 0.012, axis=Y, seg=14)
    for s in (-1, 1):
        q.tube([V(x + s * 0.02, y + 0.024, z + 0.66), V(x + s * 0.05, y + 0.024, z + 0.73), V(x + s * 0.09, y + 0.024, z + 0.735)], [0.006] * 3, seg=4)
    deco(p, 'black', q)
    text(p, 'paint', 'TONEEL', V(x, y + 0.014, z + 0.3), Y, 0.07, 0.006, 0.002)
    scr(p, V(-1.55, JB, 5.25), Y, True)
    scr(p, V(-1.55, JB, 4.1), Y, False, 0.3)
    # the artists' entrance, under a sign with a lamp
    p = bk(-1, 0)
    x, z = -1.35, P1 + 0.04
    deco(p, 'chrome', Shape().box(V(x - 0.33, y - 0.02, z), V(x - 0.26, y + 0.03, z + 1.02), 0.006).box(V(x + 0.26, y - 0.02, z), V(x + 0.33, y + 0.03, z + 1.02), 0.006).box(V(x - 0.33, y - 0.02, z + 0.97), V(x + 0.33, y + 0.03, z + 1.03), 0.006))
    deco(p, 'curtain', Shape().box(V(x - 0.26, y - 0.02, z), V(x + 0.26, y + 0.018, z + 0.97), 0.004))
    q = Shape()
    q.prism([V(x + math.sin(t) * r, y + 0.012, z + 0.62 + math.cos(t) * r) for t, r in ((PI * k / 5, 0.15 if k % 2 == 0 else 0.065) for k in range(10))], Y * 0.016)
    q.blob(V(x + 0.2, y + 0.04, z + 0.42), (0.024,) * 3, seg=8, rings=5)
    deco(p, 'gold', q)
    text(p, 'gold', '7', V(x, y + 0.014, z + 0.3), Y, 0.1, 0.006, 0.003)
    deco(p, 'concrete_b', Shape().box(V(x - 0.4, JB - 0.01, P1 - 0.1), V(x + 0.4, JB + 0.24, P1 + 0.01), 0.012).box(V(x - 0.4, JB - 0.01, P0 + 0.02), V(x + 0.4, JB + 0.4, P0 + 0.16), 0.012))
    zc = 3.33
    anchor(p, V(x, JB, zc), Y)
    s = part('stage_door_sign', 'vinyl', solid(V(x - 0.52, JB + GAP, zc - 0.165), V(x + 0.52, JB + GAP + 0.17, zc + 0.165), lambda q: q.box(V(x - 0.52, JB + GAP, zc - 0.14), V(x + 0.52, JB + GAP + 0.17, zc + 0.14), 0.02)))
    scr(s, V(x + 0.0, JB + GAP + 0.17, zc - 0.075), Y, True)
    deco(s, 'neon_p', K.letters(Shape(), 'ARTIESTEN', facing(V(x, JB + GAP + 0.17, zc + 0.05), Y), 0.115, 0.014, 0.004, 1.12, curve=2))
    deco(s, 'lamp', Shape().blob(V(x - 0.38, JB + 0.18, zc - 0.075), (0.03, 0.02, 0.03), seg=8, rings=5).blob(V(x + 0.38, JB + 0.18, zc - 0.075), (0.03, 0.02, 0.03), seg=8, rings=5))
    scr(p, V(-0.4, JB, 2.3), Y, True)
    # behind the stair: a fan, and a pipe that leaks bubbles
    p = bk(1, 1)
    c = V(1.28, y, 4.98)
    deco(p, 'chrome', K.torus(Shape(), c + Y * 0.02, 0.36, 0.03, axis=Y, seg=30, ring=7))
    deco(p, 'vinyl', Shape().cyl(c + Y * 0.004, 0.35, 0.02, axis=Y, seg=28))
    q = Shape()
    for k in range(5):
        t = 2 * PI * k / 5
        q.prism([c + Y * 0.018 + V(math.cos(a) * r, 0, math.sin(a) * r) for a, r in ((t, 0.05), (t + 0.15, 0.31), (t + 0.75, 0.31), (t + 0.9, 0.06))], Y * 0.012)
    q.cyl(c + Y * 0.03, 0.07, 0.04, axis=Y, seg=14)
    deco(p, 'copper', q)
    deco(p, 'chrome', Shape().tube([c + V(-0.36, 0.045, 0), c + V(0.36, 0.045, 0)], [0.009] * 2, seg=5).tube([c + V(0, 0.045, -0.36), c + V(0, 0.045, 0.36)], [0.009] * 2, seg=5))
    scr(p, V(1.7, JB, 4.25), Y, True)
    scr(p, V(0.45, JB, 5.35), Y, False, 0.3)
    p = bk(1, 0)
    q = Shape()
    q.tube([V(1.75, JB - 0.02, 3.35), V(1.75, JB + 0.1, 3.35), V(1.75, JB + 0.13, 3.3), V(1.75, JB + 0.13, 3.22)], [0.05, 0.05, 0.05, 0.05], seg=10)
    deco(p, 'copper', q)
    deco(p, 'water', Shape().blob(V(1.75, JB + 0.13, 3.13), (0.05,) * 3, seg=10, rings=7).blob(V(1.81, JB + 0.16, 3.0), (0.036,) * 3, seg=9, rings=6).blob(V(1.7, JB + 0.18, 2.9), (0.045,) * 3, seg=9, rings=6))
    scr(p, V(1.72, JB, 3.62), Y, True)
    scr(p, V(0.3, JB, 2.35), Y, False, 0.3)
    # what it says on the back
    for s, t in ((1, '100%'), (-1, 'LIVE')):
        q = bk(s, 2)
        text(q, 'trim', t, V(s * 0.9, y, ZS + 0.42), Y, 0.42, 0.03, 0.01, 1.05, curve=3)
        scr(q, V(s * 0.75, JB, ZS + 1.05), Y, True)
        scr(q, V(s * 1.6, JB, ZS + 0.78), Y, False, 0.25)
    # the landing
    zl, y0, y1 = L3 + TH, JB + 0.03, JB + 0.53
    p = part('landing', 'steel', solid(V(-1.3, y0, zl - 0.09), V(0.0, y1, zl), lambda q: q.box(V(-1.3, y0, zl - 0.09), V(0.0, y1, zl), 0.01)))
    FL['landing'] = p
    q = Shape()
    for x in (-1.2, -0.15):
        K.bar(q, V(x, y1 - 0.05, zl - 0.05), V(x, y0, zl - 0.5), 0.04)
    for k in range(6):
        x = -1.28 + 1.26 * k / 5
        q.tube([V(x, y1 - 0.025, zl - 0.02), V(x, y1 - 0.025, zl + 0.42)], [0.012] * 2, seg=5)
    for k in range(3):
        q.tube([V(-1.28, y0 + 0.04 + 0.215 * k, zl - 0.02), V(-1.28, y0 + 0.04 + 0.215 * k, zl + 0.42)], [0.012] * 2, seg=5)
    q.tube([V(-0.02, y1 - 0.025, zl + 0.42), V(-1.28, y1 - 0.025, zl + 0.42), V(-1.28, y0 + 0.03, zl + 0.42)], [0.017] * 3, seg=6)
    deco(p, 'steel', q)
    scr(p, V(-0.35, y0 + 0.24, zl), Z, True)
    # the stair
    a, b = V(0.03, 0, zl - 0.02), V(2.02, 0, GZ + 0.02)
    n = 13
    f = Fine()
    ln = b - a
    f.px.prism([a + V(0, y0, 0.0), b + V(0, y0, 0.0), b + V(-0.24, y0, 0.0), a + V(0, y0, -0.34)], Y * (y1 - y0))

    def look(q):
        for yy in (y0 + 0.02, y1 - 0.02):
            K.bar(q, a + V(0, yy, -0.08), b + V(-0.06, yy, 0.0), 0.035, 0.12, side=Y)
        for k in range(n):
            o = a + ln * ((k + 0.7) / n)
            q.box(V(o.x - 0.08, y0 + 0.02, o.z - 0.02), V(o.x + 0.08, y1 - 0.02, o.z + 0.005), 0)
        for k in (0.02, 0.34, 0.66, 0.97):
            o = a + ln * k
            q.tube([o + V(0, y1 - 0.02, -0.05), o + V(0, y1 - 0.02, 0.42)], [0.012] * 2, seg=5)
        q.tube([a + V(0, y1 - 0.02, 0.42), b + V(-0.03, y1 - 0.02, 0.4)], [0.017] * 2, seg=6)
    f.look(look)
    p = part('fire_escape', 'steel', f)
    for k, mc in ((0.3, 0), (0.75, 0.2)):
        o = a + ln * k + V(-0.02, y1, -0.11)
        deco(p, 'steel', Shape().box(o + V(-0.1, -0.03, -0.09), o + V(0.1, 0.0, 0.09), 0.012))
        scr(p, o, Y, not mc, mc)


# ===================================================================== who is in it =====================================================================
def coin(q, c, r=0.05, ax=Z):
    q.cyl(V(*c), r, 0.014, axis=ax, seg=10)


def downstairs():
    """Where the money lands, and where the bubbles come from."""
    pl = lambda x: FL['plinth', 1 if x > 0 else -1]
    z = P1
    r = random.Random(9)
    # a chute from the coin slot, and a hundred coins
    p, d = put(pl(-1), 'coins', 'gold', (-1.12, 0.16, z), (0.36, 0.34), 0.62, lambda q: q.blob(V(0, 0.02, 0.02), (0.36, 0.34, 0.3), seg=18, rings=8, shape=lambda v: V(v.x, v.y, max(v.z, -0.06))), at=(0.02, 0.24, 0.62))

    def loose(q):
        for _ in range(56):
            a, t = r.uniform(0, 2 * PI), r.random() ** 0.6
            h = 0.3 * math.sqrt(max(0, 1 - t * t))
            coin(q, (math.cos(a) * 0.36 * t, 0.02 + math.sin(a) * 0.34 * t, 0.02 + h), 0.046, V(r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), 1))
        for k in range(4):
            coin(q, (-0.02 + 0.01 * k, -0.22 + 0.11 * k, 1.12 - 0.21 * k), 0.046, V(0.3, 0.8, 0.5))
    d('gold', loose)
    d('chrome', lambda q: K.bar(q, V(0, -0.3, 1.16), V(0, 0.24, 0.52), 0.2, 0.02, side=X) or [K.bar(q, V(s * 0.1, -0.3, 1.18), V(s * 0.1, 0.24, 0.54), 0.016, 0.06, side=X) for s in (-1, 1)] + [q.cyl(V(0.02, 0.24, 0.55), 0.09, 0.06, seg=14)])
    # the cashier: that makes ninety-nine, no, start again
    p, d, H = crk(pl(-1), 'cashier', (-1.5, 1.05, z), 35, 1.12, lids=0.35, nod=12, arms=((-0.12, -0.2, 0.3), (0.1, -0.2, 0.34)), mouth='flat')
    d('green', lambda q: into(q, lambda s: K.hoop(s, [(0.092, 0), (0.104, 0), (0.104, 0.03), (0.092, 0.03)], V(0, 0, 0.05), seg=16).blob(V(0, -0.1, 0.055), (0.09, 0.06, 0.008), seg=12, rings=4), H))
    d('gold', lambda q: coin(q, (0.1, -0.215, 0.375), 0.05, Y))
    p, d = put(pl(-1), 'cash_box', 'steel', (-0.55, 1.1, z), (0.3, 0.24), 0.52, lambda q: q.box(V(-0.3, -0.22, 0), V(0.3, 0.24, 0.52), 0.03), turn=-6, at=(0.0, 0.0, 0.52))
    d('body', lambda q: q.box(V(-0.24, -0.235, 0.06), V(0.24, -0.21, 0.46), 0.012))
    text(p, 'gold', 'KAS', at_((-0.55, 1.1, z + GAP), -6) @ V(0.06, -0.236, 0.27), at_((0, 0, 0), -6).to_3x3() @ -Y, 0.14, 0.01, 0.005)
    d('chrome', lambda q: K.torus(q, V(-0.16, -0.25, 0.16), 0.045, 0.012, axis=Y, seg=14, ring=5))
    # the bubbles, blown by hand
    p, d = put(pl(1), 'suds', 'copper', (1.28, 0.2, z), (0.33, 0.33), 0.5, lambda q: q.lathe([(0.12, 0), (0.28, 0.06), (0.33, 0.2), (0.3, 0.36), (0.33, 0.4), (0.29, 0.4), (0.27, 0.34), (0.0, 0.34)], seg=26), at=(0, 0, 0.5))
    d('white', lambda q: [q.blob(V(math.cos(a) * t, math.sin(a) * t, 0.38 + 0.05 * (1 - t / 0.25)), (s, s, s * 0.8), seg=9, rings=6) for a, t, s in ((k * 2.4, 0.055 * math.sqrt(k) * 1.0, 0.065 + 0.02 * (k % 3)) for k in range(17))])
    d('copper', lambda q: q.tube(*K.flowing([V(0.2, 0.2, 0.3), V(0.36, 0.3, 0.5), V(0.42, 0.18, 0.8), V(0.42, -0.1, 1.0)], 0.03, 4), seg=8))
    p, d, H = crk(pl(1), 'bubble_blower', (0.62, 0.12, z), 48, 1.12, lids=0.4, arms=((-0.1, -0.2, 0.3), (0.05, -0.2, 0.42)), mouth='sing', nod=-4)
    d('chrome', lambda q: q.tube([V(0.05, -0.2, 0.36), V(0.05, -0.2, 0.44)], [0.01] * 2, seg=5) and K.torus(q, V(0.05, -0.2, 0.49), 0.05, 0.008, axis=Y, seg=16, ring=5))
    d('water', lambda q: q.blob(V(0.05, -0.29, 0.5), (0.075, 0.075, 0.075), seg=14, rings=9).blob(V(0.16, -0.38, 0.62), (0.05,) * 3, seg=10, rings=7).blob(V(0.02, -0.44, 0.68), (0.036,) * 3, seg=9, rings=6))
    p, d, H = crk(pl(1), 'bubble_blower', (1.42, 1.02, z), -150, 1.12, lids=0.95, legs='stand', arms=((-0.17, -0.12, 0.2), (0.17, -0.12, 0.2)), mouth='sing', nod=14)       # out of breath
    d('teal', lambda q: q.blob(V(0.2, -0.13, 0.12), (0.05, 0.04, 0.09), seg=10, rings=6))
    p, d = put(pl(1), 'soap', 'wood', (0.5, 1.12, z), (0.27, 0.22), 0.5, lambda q: q.box(V(-0.27, -0.22, 0), V(0.27, 0.22, 0.34), 0.012), turn=8, at=(0.12, 0.06, 0.5))
    d('wood_b', lambda q: [q.box(V(-0.275, -0.228, a), V(0.275, 0.228, a + 0.02), 0) for a in (0.1, 0.22)])
    d('pink', lambda q: q.box(V(-0.2, -0.14, 0.34), V(0.02, 0.0, 0.42), 0.025).box(V(-0.16, 0.04, 0.34), V(0.06, 0.17, 0.42), 0.025).box(V(0.03, -0.02, 0.34), V(0.21, 0.14, 0.5), 0.03))
    text(p, 'black', 'ZEEP', at_((0.5, 1.12, z + GAP), 8) @ V(0, -0.222, 0.17), at_((0, 0, 0), 8).to_3x3() @ -Y, 0.09, 0.006, 0.002)


def dressing_room():
    fl = lambda x: FL['dressing', 1 if x > 0 else -1]
    z = L2 + TH
    # a mirror with bulbs, and somebody who powders its eye bags
    p, d = put(fl(-1), 'mirror', 'wood', (-1.3, 1.36, z), (0.36, 0.17), 0.74, lambda q: q.box(V(-0.36, -0.17, 0.2), V(0.36, 0.17, 0.25), 0.01).box(V(-0.34, -0.15, 0), V(-0.29, 0.15, 0.22), 0).box(V(0.29, -0.15, 0), V(0.34, 0.15, 0.22), 0).box(V(-0.33, 0.08, 0.24), V(0.33, 0.14, 0.74), 0.012), at=(0.2, -0.04, 0.74))
    d('water', lambda q: q.box(V(-0.25, 0.07, 0.3), V(0.25, 0.082, 0.68), 0))
    d('lamp', lambda q: [q.blob(V(s * 0.29, 0.07, 0.32 + 0.09 * k), (0.026,) * 3, seg=7, rings=5) for s in (-1, 1) for k in range(5)])
    d('pink', lambda q: q.cyl(V(-0.22, -0.06, 0.27), 0.05, 0.04, seg=12).blob(V(-0.1, -0.1, 0.27), (0.035, 0.035, 0.028), seg=8, rings=5))
    p, d, H = crk(fl(-1), 'powders_its_eye_bags', (-1.22, 0.72, z), 172, 1.0, lambda q: q.cyl(V(0, 0.02, 0.05), 0.12, 0.1, seg=16), lids=0.5, legs='sit', arms=((-0.1, -0.16, 0.44), (0.16, -0.14, 0.2)))
    d('pink', lambda q: q.blob(V(-0.09, -0.16, 0.46), (0.05, 0.03, 0.05), seg=10, rings=6))
    # feet in a tub
    p, d, H = crk(fl(-1), 'feet_in_a_tub', (-0.55, 0.12, z), 20, 1.0, lambda q: q.box(V(-0.13, -0.06, 0), V(0.13, 0.17, 0.1), 0.012), lids=0.92, legs='sit', nod=-14, arms=((-0.17, 0.0, 0.12), (0.17, 0.0, 0.12)), mouth='glad', half=(0.19, 0.27))
    d('teal', lambda q: q.lathe([(0.12, 0), (0.17, 0.12), (0.18, 0.12), (0.15, 0.1), (0.0, 0.1)], V(0, -0.24, 0), seg=20))
    d('water', lambda q: q.cyl(V(0, -0.24, 0.1), 0.15, 0.01, seg=18))
    d('white', lambda q: q.box(V(-0.09, -0.12, 0.555), V(0.09, 0.07, 0.585), 0.012))       # a wet towel on the head
    # the relief singer, fast asleep in a hammock
    p, d = put(fl(1), 'hammock', 'wood', (0.62, 1.22, z), (0.52, 0.2), 0.62, lambda q: [q.box(V(s * 0.5 - 0.02, -0.02, 0), V(s * 0.5 + 0.02, 0.02, 0.62), 0.004) for s in (-1, 1)] and [q.box(V(s * 0.5 - 0.03, -0.18, 0), V(s * 0.5 + 0.03, 0.18, 0.03), 0.006) for s in (-1, 1)] and q.cyl(V(0, 0, 0.6), 0.016, 1.0, axis=X, seg=7).box(V(-0.08, -0.08, 0.56), V(0.08, 0.08, 0.62), 0.012), at=(0, 0, 0.62))
    d('awning', lambda q: K.shell(q, lambda a, b: V(a, b * (0.13 + 0.03 * math.cos(a * 3)), 0.24 + 0.24 * (a / 0.48) ** 2 + 0.55 * b * b * 0.16 + abs(b) ** 2 * 0.1), lambda a, b: V(a, b * (0.13 + 0.03 * math.cos(a * 3)), 0.225 + 0.24 * (a / 0.48) ** 2 + 0.55 * b * b * 0.16 + abs(b) ** 2 * 0.1), (-0.47, 0.47), (-1, 1), (12, 6)))
    d('cricket', lambda q: K.blend(q, [(V(0.0, 0, 0.32), (0.2, 0.08, 0.075)), (V(-0.27, 0, 0.42), (0.088, 0.09, 0.088))], 0.035).tube([V(0.1, -0.06, 0.32), V(0.17, -0.1, 0.45), V(0.3, -0.08, 0.38)], [0.03, 0.022, 0.014], seg=6).tube(*K.flowing([V(-0.32, -0.03, 0.49), V(-0.4, -0.06, 0.52), V(-0.44, -0.1, 0.44)], 0.006, 3), seg=4))
    d('black', lambda q: q.tube([V(-0.3, -0.083, 0.44), V(-0.27, -0.094, 0.425), V(-0.23, -0.085, 0.44)], [0.006] * 3, seg=4))
    d('red', lambda q: q.blob(V(0.05, 0, 0.35), (0.17, 0.115, 0.07), seg=12, rings=7))
    # the wardrobe: seven duck suits
    p, d = put(fl(1), 'duck_suits', 'steel', (1.5, 0.95, z), (0.18, 0.42), 0.72, lambda q: [q.box(V(-0.015, s * 0.4 - 0.015, 0), V(0.015, s * 0.4 + 0.015, 0.7), 0) for s in (-1, 1)] and [q.box(V(-0.15, s * 0.4 - 0.02, 0), V(0.15, s * 0.4 + 0.02, 0.03), 0.005) for s in (-1, 1)] and q.cyl(V(0, 0, 0.7), 0.014, 0.82, axis=Y, seg=7).box(V(-0.07, -0.07, 0.66), V(0.07, 0.07, 0.72), 0.01), at=(0, 0, 0.72))
    d('duck', lambda q: [q.blob(V(0, -0.27 + 0.135 * k, 0.4), (0.13, 0.05, 0.19), seg=10, rings=7).blob(V(0, -0.27 + 0.135 * k, 0.6), (0.075, 0.045, 0.07), seg=9, rings=6) for k in range(5)])
    d('beak', lambda q: [q.blob(V(-0.085, -0.27 + 0.135 * k, 0.59), (0.04, 0.032, 0.014), seg=8, rings=5).blob(V(-0.02, -0.27 + 0.135 * k, 0.2), (0.06, 0.03, 0.014), seg=8, rings=4) for k in range(5)])
    d('black', lambda q: [q.blob(V(-0.05, -0.27 + 0.135 * k + e * 0.03, 0.635), (0.01,) * 3, seg=5, rings=4) for k in range(5) for e in (-1, 1)])
    # tea for a sore throat
    p, d, H = crk(fl(1), 'sore_throat', (0.5, 0.18, z), -24, 1.0, lambda q: q.cyl(V(0, 0.02, 0.05), 0.13, 0.1, seg=16), lids=0.45, legs='sit', arms=((-0.06, -0.17, 0.33), (0.06, -0.17, 0.33)), bow=None, tails=None)
    d('c_red', lambda q: K.hoop(q, [(0.06, 0), (0.098, 0.005), (0.1, 0.06), (0.06, 0.065)], V(0, 0, 0.355), seg=16).box(V(0.03, -0.1, 0.18), V(0.09, -0.08, 0.38), 0.006))
    d('paint', lambda q: q.cyl(V(0, -0.19, 0.345), 0.04, 0.07, seg=12))
    d('white', lambda q: q.tube(*K.flowing([V(0.0, -0.19, 0.4), V(0.02, -0.2, 0.46), V(-0.015, -0.2, 0.52), V(0.01, -0.2, 0.58)], [0.01, 0.012, 0.01, 0.004], 3), seg=5))
    # and who keeps count: twenty times five on the back wall
    q = Shape()
    for j in range(4):
        for i in range(10):
            s = FL['back', 1 if i > 4 else -1, 0]
            u, w = -1.72 + 0.36 * i + (0.0 if i < 5 else 0.12), 3.8 - 0.105 * j
            for k in range(4):
                sb(q, u + 0.045 * k, u + 0.045 * k + 0.011, JB - T - 0.008, JB - T - 0.003, w - 0.038, w + 0.038)
            q.prism([V(u - 0.02, JB - T - 0.008, w - 0.022), V(u - 0.02, JB - T - 0.008, w - 0.012), V(u + 0.165, JB - T - 0.008, w + 0.026), V(u + 0.165, JB - T - 0.008, w + 0.016)], Y * 0.004)
    # half on each panel
    for sgn in (-1, 1):
        h = Shape()
        me = bpy.data.meshes.new('tmp')
        q.bm.to_mesh(me)
        h.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        import bmesh
        bmesh.ops.delete(h.bm, geom=[f for f in h.bm.faces if f.calc_center_median().x * sgn < 0], context='FACES')
        decal(deco(FL['back', sgn, 0], 'paint', h))
    q.bm.free()
    p, d, H = crk(fl(-1), 'keeps_count', (-0.52, 1.14, z), 180, 1.0, lids=0.3, arms=((-0.17, -0.12, 0.2), (0.1, -0.24, 0.46)), nod=-10)
    d('paint', lambda q: q.cyl(V(0.1, -0.26, 0.48), 0.01, 0.07, axis=V(0, -0.6, 0.5), seg=6))


def firefly(d, fr, k=1.0, shut=False):
    I = lambda fn: (lambda q: into(q, fn, fr @ Matrix.Scale(k, 4)))
    d('fire', I(lambda s: s.blob(V(0, 0.08, 0.06), (0.06, 0.085, 0.055), seg=12, rings=8)))
    d('black', I(lambda s: s.blob(V(0, -0.03, 0.085), (0.05, 0.06, 0.05), seg=10, rings=7).blob(V(0, -0.1, 0.12), (0.045, 0.042, 0.042), seg=10, rings=7) and [s.tube([V(e * 0.02, -0.12, 0.155), V(e * 0.05, -0.15, 0.21)], [0.006, 0.005], seg=4) for e in (-1, 1)] and [s.tube([V(e * 0.03, -0.03 + 0.04 * j, 0.06), V(e * 0.075, -0.04 + 0.05 * j, 0.0)], [0.008, 0.006], seg=4) for e in (-1, 1) for j in range(2)]))
    d('red', I(lambda s: [s.blob(V(e * 0.03, 0.02, 0.125), (0.032, 0.075, 0.016), seg=8, rings=5) for e in (-1, 1)]))
    d('white', I(lambda s: [s.blob(V(e * 0.02, -0.135, 0.13), (0.014, 0.01, 0.004 if shut else 0.016), seg=7, rings=5) for e in (-1, 1)]))


def attic():
    """The lighting: fireflies in tins, and one of them is on its break."""
    fl = lambda x: FL['attic', 1 if x > 0 else -1]
    z = LA + TH
    for x, t in ((-0.92, 14), (0.92, -14)):
        p, d = put(fl(x), 'spotlight', 'black', (x, 0.0, z), (0.18, 0.2), 0.52, lambda q: q.box(V(-0.15, -0.12, 0), V(0.15, 0.12, 0.035), 0.01) and [K.bar(q, V(e * 0.17, 0, 0.02), V(e * 0.17, 0, 0.36), 0.03, 0.05, side=Y) for e in (-1, 1)] and q.box(V(-0.19, -0.03, 0.0), V(0.19, 0.03, 0.04), 0.006), turn=t, at=(0, 0.06, 0.52))
        fr = Matrix.Translation(V(0, 0.0, 0.34)) @ Matrix.Rotation(28 * D2R, 4, 'X')
        d('steel', lambda q: into(q, lambda s: K.hoop(s, [(0.12, -0.16), (0.155, -0.16), (0.155, 0.14), (0.12, 0.14)], axis=Y, seg=20).cyl(V(0, 0.14, 0), 0.15, 0.03, axis=Y, seg=20), fr))
        firefly(d, fr @ Matrix.Translation(V(0, 0.0, -0.07)), 1.0)
    p, d, H = crk(fl(-1), 'lighting_cricket', (-0.32, 0.92, z), 24, 1.0, lids=0.5, arms=((-0.05, -0.18, 0.28), (0.1, -0.16, 0.4)), bow=None, tails=None)
    d('c_blue', lambda q: q.blob(V(0, 0.005, 0.2), (0.098, 0.092, 0.14), seg=12, rings=8).box(V(-0.06, -0.095, 0.26), V(0.06, -0.07, 0.36), 0.01))
    d('yellow', lambda q: into(q, lambda s: s.blob(V(0, 0, 0.035), (0.108, 0.1, 0.085), seg=14, rings=8, shape=lambda v: V(v.x, v.y, max(v.z, 0.0))).blob(V(0, -0.06, 0.035), (0.08, 0.07, 0.012), seg=10, rings=4), H))
    d('paint', lambda q: q.box(V(-0.1, -0.235, 0.2), V(0.04, -0.22, 0.36), 0.004))
    # the next shift, in a box
    p, d = put(fl(1), 'next_shift', 'wood', (0.55, 0.95, z), (0.3, 0.22), 0.34, lambda q: q.box(V(-0.3, -0.22, 0), V(0.3, 0.22, 0.03), 0).box(V(-0.3, -0.22, 0.02), V(0.3, -0.19, 0.2), 0.006).box(V(-0.3, 0.19, 0.02), V(0.3, 0.22, 0.2), 0.006).box(V(-0.3, -0.2, 0.02), V(-0.27, 0.2, 0.2), 0).box(V(0.27, -0.2, 0.02), V(0.3, 0.2, 0.2), 0), at=(0, 0.0, 0.34))
    for u, v, t, sh in ((-0.16, 0, 20, True), (0.0, 0.03, -10, True), (0.16, -0.02, 35, False)):
        firefly(d, at_((u, v, 0.04), t), 0.9, sh)
    text(p, 'black', 'LAMPEN', V(0.55, 0.95 - 0.221, z + GAP + 0.11), -Y, 0.08, 0.006, 0.002)
    # the mirror ball, over the stage
    p = FL['attic', -1]
    c = V(-0.5, 0.45, LA - 0.42)
    deco(p, 'black', Shape().cyl(c + Z * 0.3, 0.01, 0.3, seg=5).cyl(V(c.x, c.y, LA - 0.02), 0.06, 0.05, seg=12))
    q, w = Shape(), Shape()
    for i in range(9):
        for j in range(18):
            t0, t1, a0, a1 = PI * i / 9 + 0.02, PI * (i + 1) / 9 - 0.02, 2 * PI * j / 18 + 0.02, 2 * PI * (j + 1) / 18 - 0.02
            P = lambda t, a: c + V(math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)) * 0.2
            R.quad(q if (i * 7 + j * 5) % 6 else w, [P(t0, a0), P(t1, a0), P(t1, a1), P(t0, a1)], P((t0 + t1) / 2, (a0 + a1) / 2) - c)
    deco(p, 'chrome', q)
    deco(p, 'lamp', w)
    deco(p, 'steel', Shape().blob(c, (0.194,) * 3, seg=18, rings=10))


def stage():
    """The band, after ninety-nine times "Alle eendjes"."""
    fl = lambda x: FL['stage', 1 if x > 0 else -1]
    z = L3 + TH
    k = 1.15
    # the scenery: a pond by moonlight
    x0, y0 = 0.0, 1.4
    p, d = put(FL['stage', 1], 'scenery', 'sky', (x0, y0, z), (1.62, 0.17), 1.72, lambda q: q.prism([V(x, -0.02, zz) for x, zz in ((-1.62, 0), (1.62, 0), (1.62, 1.25), (1.3, 1.58), (0.7, 1.72), (-0.7, 1.72), (-1.3, 1.58), (-1.62, 1.25))], Y * 0.05).box(V(-1.5, -0.02, 0), V(-1.4, 0.17, 0.05), 0).box(V(1.4, -0.02, 0), V(1.5, 0.17, 0.05), 0), at=False)
    anchor(FL['stage', -1], V(-1.0, y0, z), Z)
    d('lamp', lambda q: q.cyl(V(0.95, -0.03, 1.2), 0.19, 0.015, axis=Y, seg=26))
    r = random.Random(4)
    d('paint', lambda q: [q.prism([V(a + math.sin(t) * w, -0.026, b + math.cos(t) * w) for t, w in ((PI * i / 4, 0.045 if i % 2 == 0 else 0.016) for i in range(8))], -Y * 0.006) for a, b in ((-1.25, 1.15), (-0.8, 1.42), (-0.35, 1.2), (0.25, 1.5), (0.5, 1.05), (1.35, 0.9), (-1.0, 0.85))])
    d('c_green', lambda q: q.prism([V(-1.6, -0.03, 0.3)] + [V(-1.6 + 0.2 * i, -0.03, 0.56 + 0.12 * math.sin(i * 0.9)) for i in range(17)] + [V(1.6, -0.03, 0.3)], -Y * 0.012))
    d('wood_b', lambda q: [q.tube([V(a, -0.05, 0.3), V(a + 0.03, -0.05, 0.78 + b)], [0.008] * 2, seg=4).cyl(V(a + 0.03, -0.05, 0.8 + b), 0.02, 0.12, seg=7) for a, b in ((-1.45, 0.1), (-1.36, -0.05), (-1.27, 0.16), (1.38, 0.06), (1.48, -0.08))])
    d('wave', lambda q: q.prism([V(-1.6, -0.06, 0)] + [V(-1.6 + 0.1 * i, -0.06, 0.34 + 0.045 * abs(math.sin(i * PI / 4))) for i in range(33)] + [V(1.6, -0.06, 0)], -Y * 0.02))
    d('duck', lambda q: [flat_duck(q, V(a, -0.1, 0.42), 0.2, s) for a, s in ((-0.95, 1), (-0.45, 1), (1.05, -1))])
    d('beak', lambda q: [q.prism([V(a + s * b, -0.1, 0.42 + c) for b, c in ((0.17, 0.17), (0.26, 0.14), (0.17, 0.11))], -Y * 0.016) for a, s in ((-0.95, 1), (-0.45, 1), (1.05, -1))])
    scr(p, V(1.3, y0 - 0.03, z + 1.35), -Y, True)
    scr(p, V(-1.3, y0 - 0.03, z + 1.35), -Y, False, 0.2)
    # the drummer, on a tin
    c = V(0.42, 0.72, z)
    t = part('drum_riser', 'red', Fine().cyl(c + Z * (GAP + 0.09), 0.52, 0.18, seg=34, bev=0.015))
    anchor(FL['stage', 1], c + V(0.25, -0.1, 0), Z)
    q = Shape()
    for h in (0.03, 0.16):
        K.torus(q, c + Z * (GAP + h), 0.522, 0.012, seg=36, ring=5)
    deco(t, 'gold', q)
    zt = z + GAP + 0.18
    w = K.bend(K.letters(Shape(), 'ALLE EENDJES', K.frame(V(0, 0, 0), X, Z, -Y), 0.085, 0.01, 0.003, 1.2, curve=2), lambda v: V(c.x + (0.52 - v.y) * math.sin(v.x / 0.52), c.y - (0.52 - v.y) * math.cos(v.x / 0.52), z + GAP + 0.095 + v.z))
    decal(deco(t, 'gold', w))
    p, d = put(t, 'drums', 'body', c + V(0, -0.24, 0.18 + GAP), (0.42, 0.18), 0.4, lambda q: q.cyl(V(0, 0, 0.18), 0.18, 0.2, axis=Y, seg=24).cyl(V(-0.3, 0.03, 0.27), 0.1, 0.1, seg=18).cyl(V(0.29, 0.03, 0.27), 0.11, 0.1, seg=18), at=(0, 0.02, 0.4))
    d('paint', lambda q: q.cyl(V(0, -0.101, 0.18), 0.165, 0.012, axis=Y, seg=24).cyl(V(-0.3, 0.03, 0.323), 0.094, 0.008, seg=16).cyl(V(0.29, 0.03, 0.323), 0.104, 0.008, seg=16))
    d('chrome', lambda q: K.torus(q, V(0, -0.1, 0.18), 0.18, 0.014, axis=Y, seg=24, ring=5) and [q.tube([V(e * 0.3, 0.04, 0.0), V(e * 0.3, 0.04, 0.24)], [0.012] * 2, seg=5) for e in (-1, 1)] and [q.tube([V(e * 0.42, 0.08, 0.0), V(e * 0.42, 0.08, 0.52)], [0.01] * 2, seg=5) for e in (-1, 1)])
    d('gold', lambda q: [q.cyl(V(e * 0.42, 0.08, 0.52), 0.13, 0.012, axis=V(e * 0.25, -0.2, 1), seg=20) for e in (-1, 1)])
    d('black', lambda q: note(q, V(-0.03, -0.112, 0.13), 0.075, X))
    p, d, H = crk(t, 'drummer', c + V(0, 0.2, 0.18), 0, k, lambda q: q.cyl(V(0, 0.03, 0.05), 0.11, 0.1, seg=16), lids=0.97, legs='sit', nod=24, face=14, arms=((-0.2, -0.24, 0.32), (0.2, -0.24, 0.32)), h=0.56)
    d('wood', lambda q: q.cyl(V(-0.2, -0.3, 0.33), 0.009, 0.22, axis=V(0.2, -1, 0.1), seg=5).cyl(V(0.2, -0.3, 0.33), 0.009, 0.22, axis=V(-0.2, -1, 0.1), seg=5))
    # the singer: it seemed such a good idea, the suit
    p, d = put(FL['stage', -1], 'singer', 'duck', (-0.26, 0.0, z), (0.21, 0.2), 0.72, lambda q: K.blend(q, [(V(0, 0.02, 0.27), (0.16, 0.145, 0.17)), (V(0, 0.16, 0.24), (0.06, 0.09, 0.05)), (V(0, 0.03, 0.55), (0.13, 0.115, 0.125))], 0.04), at=(0, 0.04, 0.72))
    d('duck', lambda q: [q.blob(V(e * 0.18, 0.0, 0.32), (0.035, 0.09, 0.075), seg=10, rings=6) for e in (-1, 1)])
    d('beak', lambda q: [q.tube([V(e * 0.07, 0.0, 0.12), V(e * 0.075, 0, 0.02)], [0.025, 0.02], seg=7).blob(V(e * 0.085, -0.06, 0.014), (0.06, 0.1, 0.014), seg=9, rings=4) for e in (-1, 1)] and q.blob(V(0, -0.11, 0.625), (0.085, 0.075, 0.018), seg=12, rings=6))
    d('black', lambda q: [q.blob(V(e * 0.055, -0.045, 0.665), (0.016,) * 3, seg=7, rings=5) for e in (-1, 1)])
    H2 = Matrix.Translation(V(0, -0.058, 0.53))
    d('cricket', lambda q: q.blob(V(0, -0.055, 0.525), (0.088, 0.07, 0.09), seg=14, rings=9))
    d('white', lambda q: [q.blob(V(e * 0.042, -0.112, 0.54), (0.028, 0.02, 0.032), seg=9, rings=6) for e in (-1, 1)])
    d('cricket_b', lambda q: [q.blob(V(e * 0.042, -0.112, 0.558), (0.032, 0.026, 0.024), seg=9, rings=6) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.04, -0.131, 0.53), (0.009, 0.006, 0.01), seg=6, rings=4) for e in (-1, 1)] and q.blob(V(0, -0.122, 0.478), (0.02, 0.012, 0.024), seg=8, rings=5))
    d('steel', lambda q: q.cyl(V(0.02, -0.27, 0.015), 0.1, 0.03, seg=18).tube([V(0.02, -0.27, 0.02), V(0.02, -0.27, 0.43)], [0.011] * 2, seg=6))
    d('chrome', lambda q: q.blob(V(0.02, -0.235, 0.47), (0.04, 0.04, 0.05), seg=10, rings=7))
    # a cricket plays its own leg, and always did
    p, d, H = crk(fl(1), 'violinist', (0.42, -0.05, z), -12, k, lids=0.5, face=16, tilt=-14, arms=((-0.16, -0.13, 0.36), (0.19, 0.0, 0.36)), nod=6)
    d('wood', lambda q: q.tube([V(0.27, -0.14, 0.42), V(0.06, 0.16, 0.24)], [0.008, 0.006], seg=5))
    d('white', lambda q: q.tube([V(0.27, -0.155, 0.4), V(0.06, 0.145, 0.22)], [0.004, 0.004], seg=4) and q.box(V(-0.215, 0.1, 0.24), V(-0.11, 0.18, 0.29), 0.01))   # and a plaster on the other
    # the bass is what keeps the bass player standing
    p, d, H = crk(fl(1), 'bass_player', (1.28, 0.3, z), -28, k, lids=0.97, tilt=-22, nod=10, arms=((-0.02, -0.24, 0.5), (0.12, -0.24, 0.28)), half=(0.2, 0.24))
    d('leather', lambda q: violin(q, V(-0.03, -0.2, 0.03), V(-0.02, 0.1, 1), 0.66, up=V(0, -1, 0.1)) and None)
    d('black', lambda q: [q.tube([V(-0.03 + e, -0.235, 0.14), V(-0.035 + e * 0.6, -0.175, 0.62)], [0.003] * 2, seg=3) for e in (-0.015, 0, 0.015)] and q.box(V(-0.05, -0.215, 0.39), V(-0.015, -0.19, 0.64), 0.004))
    # the trumpeter has no lips left
    p, d, H = crk(fl(-1), 'trumpeter', (-0.95, -0.03, z), 22, k, lids=0.45, nod=8, arms=((-0.07, -0.18, 0.42), (0.18, -0.12, 0.16)))
    d('c_blue', lambda q: q.blob(V(-0.04, -0.165, 0.435), (0.058, 0.04, 0.05), seg=10, rings=7).cyl(V(-0.04, -0.19, 0.48), 0.025, 0.02, seg=9))
    d('gold', lambda q: trumpet(q, V(0.18, -0.14, 0.14), V(0.1, -0.15, -1), 0.85))
    # the pianist
    x, y, t = -1.42, 0.76, 78
    p, d = put(fl(-1), 'piano', 'black', (x, y, z), (0.36, 0.19), 0.66, lambda q: q.box(V(-0.36, -0.02, 0.02), V(0.36, 0.17, 0.66), 0.015).box(V(-0.36, -0.19, 0.26), V(0.36, 0.0, 0.35), 0.012).box(V(-0.35, -0.18, 0), V(-0.3, -0.13, 0.28), 0.006).box(V(0.3, -0.18, 0), V(0.35, -0.13, 0.28), 0.006), turn=t, at=(0.24, 0.08, 0.66))
    d('paint', lambda q: q.box(V(-0.32, -0.182, 0.348), V(0.32, -0.07, 0.356), 0).box(V(-0.11, -0.05, 0.4), V(0.11, -0.03, 0.56), 0.003))
    d('black', lambda q: [q.box(V(-0.3 + 0.045 * j, -0.13, 0.355), V(-0.28 + 0.045 * j, -0.07, 0.364), 0) for j in range(14) if j % 7 not in (2, 6)])
    d('lamp', lambda q: q.blob(V(-0.26, -0.06, 0.5), (0.02, 0.02, 0.035), seg=7, rings=5))
    d('gold', lambda q: q.cyl(V(-0.26, -0.06, 0.42), 0.022, 0.1, seg=8))
    o = at_((x, y, 0), t) @ V(-0.1, -0.42, 0)
    p, d, H = crk(fl(-1), 'pianist', (o.x, o.y, z), t + 180, k, lambda q: q.cyl(V(0, 0.03, 0.05), 0.11, 0.1, seg=16), lids=0.97, legs='sit', nod=30, arms=((-0.2, -0.2, 0.33), (0.2, -0.2, 0.33)), tilt=12, h=0.56)
    # footlights
    for s in (-1, 1):
        q, w = Shape(), Shape()
        for i in range(5):
            x = s * (0.18 + 0.3 * i)
            q.cyl(V(x, YI0 + 0.05, z + 0.02), 0.05, 0.05, seg=10)
            w.blob(V(x, YI0 + 0.05, z + 0.05), (0.034, 0.034, 0.03), seg=8, rings=5)
        deco(FL['stage', s], 'black', q)
        deco(FL['stage', s], 'lamp', w)


def flat_duck(q, o, k, s=1):
    """The outline of a duck, sawn out of a board: looking to the right, or with s = -1 to the left."""
    pts = [(-0.9, 0.35), (-0.6, 0.12), (-0.55, -0.25), (0.4, -0.25), (0.62, 0.1), (0.48, 0.42), (0.78, 0.6), (0.82, 0.88), (0.62, 1.08), (0.34, 1.02), (0.22, 0.78), (0.22, 0.42), (-0.35, 0.38)]
    q.prism([o + V(s * x * k, 0, z * k) for x, z in pts], -Y * 0.014)


def trumpet(q, o, d, k=1.0):
    d = Vector(d).normalized()
    s = d.orthogonal().normalized()
    q.tube([o - d * 0.13 * k, o + d * 0.18 * k], [0.013 * k, 0.015 * k], seg=7)
    K.turned(q, [(0.015 * k, 0), (0.026 * k, 0.06 * k), (0.07 * k, 0.11 * k)], o + d * 0.17 * k, d, seg=14)
    q.tube([o - d * 0.06 * k, o - d * 0.08 * k + s * 0.05 * k, o + d * 0.08 * k + s * 0.055 * k, o + d * 0.1 * k], [0.01 * k] * 4, seg=6)
    for e in (-0.03, 0.0, 0.03):
        q.cyl(o + d * e * k - s * 0.01 * k, 0.01 * k, 0.1 * k, axis=s, seg=6)
    q.cyl(o - d * 0.14 * k, 0.02 * k, 0.03 * k, axis=d, seg=8)
    return q



# ===================================================================== the sides of the jukebox =====================================================================
def sides():
    """A hatch with somebody who had to get some air, and what's on tonight."""
    h = FL['side', 1, 0]
    c = V(W + GAP, 0.55, 3.0)
    anchor(h, V(W, 0.55, 3.0), X)
    p = part('hatch', 'body_b', solid(V(c.x, 0.3, 2.78), V(c.x + 0.2, 0.8, 3.22), lambda q: q.box(V(c.x, 0.3, 2.78), V(c.x + 0.2, 0.8, 2.96), 0.02).box(V(c.x, 0.3, 2.9), V(c.x + 0.03, 0.8, 3.4), 0.01)))
    scr(p, V(c.x + 0.2, 0.55, 2.87), X, True)
    deco(p, 'inside', Shape().box(V(c.x + 0.028, 0.35, 2.96), V(c.x + 0.034, 0.75, 3.36), 0))
    fr = at_((c.x + 0.09, 0.55, 2.66), 90, 0.98)
    d = lambda m, fn: deco(p, m, into_(fn))
    cricket(lambda m, fn: deco(p, m, into_(fn, fr)), legs=None, lids=0.6, tilt=-12, arms=((-0.12, -0.14, 0.31), (0.17, -0.16, 0.18)), mouth='sing')
    d('chrome', lambda q: q.box(V(c.x - 0.003, 0.26, 2.94), V(c.x + 0.04, 0.3, 3.44), 0.006).box(V(c.x - 0.003, 0.8, 2.94), V(c.x + 0.04, 0.84, 3.44), 0.006).box(V(c.x - 0.003, 0.26, 3.4), V(c.x + 0.04, 0.84, 3.44), 0.006))
    # the arm that has bowed ninety-nine songs hangs in a bucket on a string
    d('teal', lambda q: q.lathe([(0.05, 0), (0.075, 0.12), (0.06, 0.12), (0.0, 0.1)], V(c.x + 0.27, 0.72, 2.74), seg=14))
    d('steel', lambda q: q.tube([V(c.x + 0.27, 0.65, 2.86), V(c.x + 0.27, 0.72, 2.98), V(c.x + 0.27, 0.79, 2.86)], [0.006] * 3, seg=4).tube([V(c.x + 0.1, 0.72, 2.965), V(c.x + 0.27, 0.72, 2.98)], [0.012] * 2, seg=5))
    # a lit sign on the other side
    h = FL['side', -1, 1]
    a, b = -W - GAP - 0.17, -W - GAP
    anchor(h, V(-W, 0.35, 4.6), -X)
    anchor(h, V(-W, 0.95, 4.6), -X, 0.3)
    p = part('light_box', 'black', solid(V(a, 0.1, 4.2), V(b, 1.2, 5.0), lambda q: q.box(V(a, 0.1, 4.2), V(b, 1.2, 5.0), 0.025)))
    deco(p, 'lamp', Shape().box(V(a - 0.008, 0.15, 4.25), V(a + 0.02, 1.15, 4.95), 0.01))
    for z, t, k, m in ((4.86, 'VANAVOND', 0.095, 'black'), (4.68, 'KREKELS', 0.155, 'red'), (4.5, 'EN MORGEN', 0.075, 'black'), (4.37, 'EN OVERMORGEN', 0.065, 'black')):
        text(p, m, t, V(a - 0.008, 0.65, z), -X, k, 0.008, 0.003)
    scr(p, V(a - 0.008, 0.25, 4.32), -X, True)
    scr(p, V(a - 0.008, 1.05, 4.32), -X, False, 0.3)


def into_(fn, fr=None):
    q = Shape()
    if fr is None:
        fn(q)
    else:
        into(q, fn, fr)
    return q


# ===================================================================== the café =====================================================================
def sit(host, name, m, c, turn, seat, look, coat, k=1.3, mc=0.0, half=(0.2, 0.24), base=None, **kw):
    """Somebody on a seat of his own: a part. seat: how high the hips are. Returns the part, deco() and the frame of the head."""
    lean, nod = kw.get('lean', 0.0), kw.get('nod', 0.0)
    up = Matrix.Translation(V(0, 0, seat)) @ Matrix.Scale(k, 4) @ Matrix.Rotation(-lean * D2R, 4, 'X')
    top = (up @ Matrix.Translation((0, 0, 0.32)) @ Matrix.Rotation(nod * D2R, 4, 'X') @ Matrix.Translation((0, 0, -0.32))) @ V(0, 0.012, 0.492)
    p, d = put(host, name, m, c, (half[0], max(half[1], abs(top.y) + 0.12)), top.z, look, turn, mc, top)
    H = K.human(B, p, at_(Vector(c) + Z * GAP, turn) @ Matrix.Translation(V(0, 0, seat)) @ Matrix.Scale(k, 4), coat, **kw)
    return p, d, H


def shut_eyes(p, H, m='skin'):
    """Over the eyes of a human(): asleep."""
    deco(p, m, into_(lambda q: [q.blob(V(e * 0.03, -0.076, 0.416), (0.016, 0.01, 0.014), seg=7, rings=4) for e in (-1, 1)], H))


def zzz(p, o, k=0.1, m='neon'):
    """Zs that float up from a sleeper."""
    for i, (u, z) in enumerate(((0.0, 0.0), (0.09, 0.13), (0.0, 0.28))):
        s = k * (0.7 + 0.35 * i)
        deco(p, m, K.letters(Shape(), 'Z', facing(Vector(o) + V(u, 0, z), -Y), s, 0.014, 0.006, curve=1))


def asleep(p, k, o=V(0, 0, 0)):
    """The lids of folk()."""
    deco(p, 'skin', Shape().blob(V(-0.03, -0.075, 0.645) * k, (0.018 * k, 0.012 * k, 0.015 * k), seg=7, rings=4).blob(V(0.03, -0.075, 0.645) * k, (0.018 * k, 0.012 * k, 0.015 * k), seg=7, rings=4))


def on_folk(name, m, fn, k, p):
    q = Shape()
    into(q, fn, Matrix.Scale(k, 4))
    deco(p, m, q)


def walls():
    """The wall the jukebox stands in: the bar on the left, a window on the right."""
    y0, y1 = WY, WY + 0.17
    x0, x1 = 2.15, X1 - 0.02
    zt = 4.5
    r = random.Random(12)
    for i, (z0, z1) in enumerate(((GZ + GAP, 3.02), (3.02 + 2 * G, zt))):
        p = part('cafe_wall', 'plaster', bx(-x1, -x0, y0, y1, z0, z1, step=0.4), bev=0.01, seg=1)
        FL['wall', -1, i] = p
        R.masonry(B, p, V(-x0, y1, 0), -X, x1 - x0, Y, z0 + 0.01, z1 - 0.01, 0.3, 0.115, ('brick', 'brick_b'), 'mortar', 0.5, seed=4 + i)
        if i == 0:
            q, t = Shape(), Shape()
            for k in range(11):
                a = -x1 + (x1 - x0) * k / 11
                sb(q, a + 0.012, a + (x1 - x0) / 11 - 0.012, y0 - 0.012, y0 + 0.004, z0 + 0.12, z0 + 0.86, 0.004)
            sb(t, -x1, -x0, y0 - 0.022, y0 + 0.004, z0 + 0.88, z0 + 0.94, 0.004)
            sb(t, -x1, -x0, y0 - 0.022, y0 + 0.004, z0, z0 + 0.1, 0.004)
            deco(p, 'plaster_b', q)
            deco(p, 'wood_b', t)
        scr(p, V(-x0 - 0.3, y0, z0 + (0.85 if i else 1.15)), -Y, True)
        scr(p, V(-x1 + 0.22, y0, z0 + (0.85 if i else 1.2)), -Y, i == 1, 0 if i else 0.3)
        # a poster for last week's singer, on the alley's side
        if i == 1:
            q = Shape().box(V(-3.9, y1 - 0.004, 3.420), V(-3.25, y1 + 0.008, 4.270), 0)
            deco(p, 'paint', q)
            text(p, 'red', 'DE NACHTEGAAL', V(-3.575, y1 + 0.008, 4.140), Y, 0.062, 0.006, 0.002)
            text(p, 'black', 'IS ZIEK', V(-3.575, y1 + 0.008, 3.560), Y, 0.11, 0.006, 0.003)
            q = Shape()
            K.blend(q, [(V(-3.58, y1 + 0.01, 3.820), (0.13, 0.02, 0.1)), (V(-3.45, y1 + 0.01, 3.960), (0.07, 0.02, 0.07)), (V(-3.75, y1 + 0.01, 3.790), (0.09, 0.02, 0.03))], 0.03)
            deco(p, 'wood_b', q)
            deco(p, 'beak', Shape().cyl(V(-3.365, y1 + 0.012, 3.965), 0.02, 0.06, axis=X, r2=0.002, seg=6))
            deco(p, 'c_red', K.torus(Shape(), V(-3.48, y1 + 0.012, 3.900), 0.06, 0.018, axis=V(0.5, 0, 1), seg=14, ring=5))
    # shelves with bottles
    for j, z in enumerate((3.25, 3.72)):
        h = FL['wall', -1, 1]
        a, b = -4.3, -2.75
        p = part('shelf', 'wood', solid(V(a, y0 - GAP - 0.2, z), V(b, y0 - GAP, z + 0.3), lambda q: q.box(V(a, y0 - GAP - 0.2, z), V(b, y0 - GAP, z + 0.05), 0.008).box(V(a, y0 - GAP - 0.03, z), V(b, y0 - GAP, z + 0.3), 0.004)))
        anchor(h, V(-3.95 if j else -3.12, y0, z + 0.15), -Y)
        cols = [Shape() for _ in range(5)]
        xs = -3.12 if j else -3.95
        for k in range(12):
            x = a + 0.09 + (b - a - 0.18) * k / 11
            if abs(x - xs) < 0.14:
                continue
            i, h1 = r.randrange(5), r.uniform(0.13, 0.19)
            rr = r.uniform(0.032, 0.046)
            cols[i].lathe([(rr, 0), (rr, h1), (rr * 0.35, h1 + 0.035), (rr * 0.35, h1 + 0.09), (0, h1 + 0.09)], V(x, y0 - 0.12, z + 0.05), seg=10)
        for m, q in zip(('teal', 'copper', 'c_green', 'pink', 'yellow'), cols):
            deco(p, m, q)
        deco(p, 'plaster_b', Shape().box(V(xs - 0.1, y0 - 0.2, z + 0.04), V(xs + 0.1, y0 - 0.1, z + 0.3), 0.01))
        scr(p, V(xs, y0 - GAP - 0.2, z + 0.17), -Y, True)
        if j:
            text(p, 'black', 'FOOI', V(xs, y0 - 0.2, z + 0.265), -Y, 0.045, 0.006, 0.002)
        deco(p, 'tube_b', Shape().box(V(a + 0.03, y0 - 0.2, z - 0.02), V(b - 0.03, y0 - 0.17, z + 0.002), 0.004))
    # the window: brick below, glass above, and the night behind it
    p = part('cafe_wall', 'plaster', bx(x0, x1, y0, y1, GZ + GAP, 2.62, step=0.4), bev=0.01, seg=1)
    FL['wall', 1, 0] = p
    R.masonry(B, p, V(x1, y1, 0), -X, x1 - x0, Y, GZ + 0.02, 2.6, 0.3, 0.115, ('brick', 'brick_b'), 'mortar', 0.5, seed=9)
    q = Shape()
    for k in range(11):
        a = x0 + (x1 - x0) * k / 11
        sb(q, a + 0.012, a + (x1 - x0) / 11 - 0.012, y0 - 0.012, y0 + 0.004, GZ + 0.13, GZ + 0.86, 0.004)
    deco(p, 'plaster_b', q)
    deco(p, 'wood_b', sb(Shape(), x0, x1, y0 - 0.03, y1 + 0.03, 2.56, 2.625, 0.008))
    scr(p, V(x0 + 0.22, y0 - 0.012, 2.15), -Y, True)
    scr(p, V(x1 - 0.2, y1, 2.15), Y, False, 0.2)
    p = K.glazed(B, 'cafe_window', 'chrome', x0, x1, y0, y1, 2.62 + 2 * G, zt, 3, 0.18, 0.34)
    FL['wall', 1, 1] = p
    scr(p, V(x0 + 0.3, y0, zt - 0.17), -Y, True)
    scr(p, V(x1 - 0.3, y0, zt - 0.17), -Y, False, 0.2)
    scr(p, V(x0 + 0.55, y1, zt - 0.17), Y, False, 0.45)
    text(p, 'neon_p', 'OPEN', V(3.0, (y0 + y1) / 2 + 0.03, 3.6), Y, 0.2, 0.016, 0.006)
    text(p, 'neon', 'HELAAS', V(3.0, (y0 + y1) / 2 + 0.03, 3.3), Y, 0.11, 0.014, 0.004)
    # the sign on the left, and a cup of coffee on the right
    z = zt + GAP
    ym = (y0 + y1) / 2
    for s, w in ((-1, 1.1), (1, 0.42)):
        x = s * 3.42
        h = FL['wall', s, 1]
        p = part('neon_sign', 'black', solid(V(x - w, ym - 0.1, z), V(x + w, ym + 0.1, z + (0.52 if s < 0 else 0.95)), lambda q: q.box(V(x - w, ym - 0.05, z + 0.06), V(x + w, ym + 0.05, z + (0.52 if s < 0 else 0.95)), 0.03) and [q.box(V(x + e * w * 0.7 - 0.04, ym - 0.08, z), V(x + e * w * 0.7 + 0.04, ym + 0.08, z + 0.1), 0.006) for e in (-1, 1)]))
        for n in (-Y, Y):
            yy = ym + n.y * 0.05
            if s < 0:
                text(p, 'neon_p', 'NACHTCAFÉ', V(x, yy, z + 0.29), n, 0.25, 0.024, 0.007, 1.08)
                for zz in (0.12, 0.46):
                    deco(p, 'neon', Shape().tube([V(x - w + 0.08, yy + n.y * 0.012, z + zz), V(x + w - 0.08, yy + n.y * 0.012, z + zz)], [0.013] * 2, seg=5))
            else:
                y = yy + n.y * 0.014
                q = Shape().tube([V(x - 0.2, y, z + 0.52), V(x - 0.17, y, z + 0.28), V(x - 0.1, y, z + 0.2), V(x + 0.1, y, z + 0.2), V(x + 0.17, y, z + 0.28), V(x + 0.2, y, z + 0.52), V(x - 0.2, y, z + 0.52)], [0.018] * 7, seg=6)
                q.tube(*K.flowing([V(x + 0.19, y, z + 0.46), V(x + 0.31, y, z + 0.44), V(x + 0.29, y, z + 0.31), V(x + 0.17, y, z + 0.29)], 0.016, 3), seg=6)
                deco(p, 'neon', q)
                q = Shape()
                for e in (-0.09, 0.03):
                    q.tube(*K.flowing([V(x + e, y, z + 0.6), V(x + e + 0.05, y, z + 0.67), V(x + e, y, z + 0.74), V(x + e + 0.05, y, z + 0.82)], 0.014, 4), seg=5)
                deco(p, 'neon_p', q)
        # held from the front, on its feet
        for e, mc in ((-0.9, 0), (0.9, 0.2)):
            if s > 0 and mc:
                continue
            xx = x + (e if s < 0 else 0)
            scr(p, V(xx, ym - 0.1, z + 0.1), -Y, not mc, mc)


def counter():
    """The bar: twelve cups of coffee an hour, and it is getting worse."""
    x0, x1, y0, y1 = -4.55, -2.85, -0.05, 0.4
    z = GZ + GAP
    p = part('bar', 'bar', solid(V(x0, y0, z), V(x1, y1, z + 0.72), lambda q: q.box(V(x0 + 0.05, y0 + 0.06, z), V(x1 - 0.05, y1, z + 0.62), 0.02)))
    deco(p, 'top', Shape().box(V(x0, y0, z + 0.62), V(x1, y1 + 0.02, z + 0.72), 0.03))
    q = Shape()
    for zz in (0.12, 0.2, 0.28):
        sb(q, x0 + 0.06, x1 - 0.06, y0 + 0.045, y0 + 0.07, z + zz, z + zz + 0.025, 0.004)
    sb(q, x0 - 0.008, x1 + 0.008, y0 - 0.008, y1 + 0.026, z + 0.655, z + 0.685, 0.006)
    q.tube([V(x0 + 0.1, y0 - 0.05, z + 0.1), V(x1 - 0.1, y0 - 0.05, z + 0.1)], [0.018] * 2, seg=7)
    for k in range(3):
        x = x0 + 0.15 + (x1 - x0 - 0.3) * k / 2
        q.tube([V(x, y0 - 0.05, z + 0.1), V(x, y0 + 0.07, z + 0.1)], [0.012] * 2, seg=5)
    deco(p, 'chrome', q)
    for x in (-3.8, -3.2):
        anchor(S.at(x, 0.2), V(x, 0.2, GZ), Z, 0 if x < -3.5 else 0.2)
    FL['bar'] = p
    zt = z + 0.72
    scr(p, V(-3.3, y0, z + 0.67), -Y, True)       # not on its end: that looks at the jukebox, which looks back
    # the machine
    q, d = put(p, 'espresso', 'chrome', (-3.7, 0.2, zt), (0.27, 0.17), 0.46, lambda q: q.box(V(-0.27, -0.12, 0), V(0.27, 0.17, 0.08), 0.015).box(V(-0.27, 0.0, 0.05), V(0.27, 0.17, 0.42), 0.025).box(V(-0.27, -0.12, 0.3), V(0.27, 0.05, 0.42), 0.03), 180, at=(0.0, 0.03, 0.42))
    d('red', lambda q: q.box(V(-0.2, -0.127, 0.32), V(0.2, -0.115, 0.4), 0.004))
    d('black', lambda q: [q.tube([V(e * 0.13, -0.05, 0.28), V(e * 0.13, -0.2, 0.27)], [0.02, 0.016], seg=6) for e in (-1, 1)])
    d('paint', lambda q: [q.lathe([(0.025, 0), (0.04, 0.055), (0.03, 0.05), (0, 0.045)], V(e * 0.13, -0.05, 0.08), seg=10) for e in (-1, 1)] and [q.lathe([(0.025, 0), (0.04, 0.05), (0.03, 0.05), (0, 0.045)], V(-0.18 + 0.12 * i, 0.09, 0.42), seg=9) for i in (0, 1, 3)])
    # cake, with one slice gone
    q, d = put(p, 'cake', 'pink', (-3.08, 0.18, zt), (0.18, 0.18), 0.4, lambda q: K.shell(q, lambda a, b: V(0.14 * math.cos(a), 0.14 * math.sin(a), 0.07 + 0.13 * b), lambda a, b: V(0.004 * math.cos(a), 0.004 * math.sin(a), 0.07 + 0.13 * b), (-0.9, 4.6), (0, 1), (18, 1)), at=(0, 0, 0.4))
    d('plaster_b', lambda q: q.lathe([(0.07, 0), (0.02, 0.02), (0.02, 0.05), (0.19, 0.06), (0.19, 0.075), (0, 0.075)], seg=22))
    d('cherry', lambda q: [q.blob(V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.215), (0.02,) * 3, seg=7, rings=5) for a in (-0.6 + 0.8 * i for i in range(7))])
    d('glass', lambda q: K.shell(q, lambda a, b: V(0.178 * math.cos(a) * math.cos(b), 0.178 * math.sin(a) * math.cos(b), 0.08 + 0.3 * math.sin(b)), lambda a, b: V(0.17 * math.cos(a) * math.cos(b), 0.17 * math.sin(a) * math.cos(b), 0.08 + 0.29 * math.sin(b)), (0, 2 * PI), (0, 1.5), (20, 6)))
    d('chrome', lambda q: q.blob(V(0, 0, 0.385), (0.03, 0.03, 0.022), seg=9, rings=5))
    # the barman, who found the ear defenders after song number four
    def bar_(p, k):
        K.apron(B, p, 'paint', k)
        on_folk('', 'red', lambda q: [q.blob(V(e * 0.092, 0, 0.625), (0.03, 0.042, 0.046), seg=10, rings=7) for e in (-1, 1)], k, p)
        on_folk('', 'black', lambda q: K.torus(q, V(0, 0, 0.63), 0.1, 0.012, axis=Y, seg=16, ring=5, a0=180, a1=360) and q.tube([V(-0.05, -0.088, 0.6), V(0, -0.096, 0.607), V(0.05, -0.088, 0.6)], [0.008, 0.016, 0.008], seg=5), k, p)
        on_folk('', 'paint', lambda q: q.lathe([(0.025, 0), (0.04, 0.055), (0.03, 0.05), (0, 0.045)], V(-0.19, -0.2, 0.42), seg=10), k, p)
    folk('barman', 'c_red', 'navy', -3.75, 0.82, 0, 0.98, 'hair', 'short', ((-0.18, -0.17, 0.42), (0.17, -0.18, 0.4)), bar_)
    # three stools: one asleep on the bar, one with fingers in both ears, and one spinning
    st = lambda q: q.cyl(V(0, 0, 0.015), 0.15, 0.03, seg=18).cyl(V(0, 0, 0.2), 0.028, 0.4, seg=9)
    seat = lambda d: (d('seat', lambda q: q.lathe([(0, 0.36), (0.15, 0.36), (0.17, 0.39), (0.16, 0.44), (0, 0.45)], seg=22)), d('chrome', lambda q: K.torus(q, V(0, 0, 0.375), 0.168, 0.014, seg=22, ring=5)))
    g = S.at(-4.27, -0.45)
    p, d, H = sit(g, 'asleep_on_the_bar', 'chrome', (-4.27, -0.36, GZ), 180, 0.44, st, 'c_blue', 1.3, half=(0.2, 0.28), lean=-34, nod=22, hair='hair_c', arms=((-0.17, -0.2, 0.3), (0.12, -0.26, 0.3)))
    seat(d)
    p, d, H = sit(S.at(-3.5, -0.45), 'hears_nothing', 'chrome', (-3.6, -0.46, GZ), 160, 0.44, st, 'c_yellow', 1.3, hair='hair_b', style='bun', arms=((-0.11, -0.02, 0.395), (0.11, -0.02, 0.395)), nod=6)
    seat(d)
    shut_eyes(p, H)
    q, d = put(S.at(-2.95, -0.62), 'stool', 'chrome', (-3.0, -0.46, GZ), (0.17, 0.17), 0.45, st)
    seat(d)


def booth():
    """The corner with the window: somebody is writing a complaint."""
    z = GZ + GAP
    y0, y1 = 0.12, 1.24
    for s, x in ((1, 2.98), (-1, 4.42)):
        g = S.at(x, 0.6)
        a, b = (x - 0.26, x + 0.24) if s > 0 else (x - 0.24, x + 0.26)
        bk = (a, a + 0.14) if s > 0 else (b - 0.14, b)
        p = part('bench', 'seat', solid(V(a, y0, z), V(b, y1, z + 0.38), lambda q: q.box(V(a, y0, z + 0.2), V(b, y1, z + 0.38), 0.04).box(V(bk[0], y0, z + 0.05), V(bk[1], y1, z + 0.95), 0.05)))
        FL['bench', s] = p
        deco(p, 'top', Shape().box(V(a + 0.03, y0 + 0.03, z), V(b - 0.03, y1 - 0.03, z + 0.22), 0.01))
        q = Shape()
        for k in range(1, 5):
            yy = y0 + (y1 - y0) * k / 5
            q.tube([V(bk[1] + 0.004 if s > 0 else bk[0] - 0.004, yy, z + 0.4), V(bk[1] + 0.004 if s > 0 else bk[0] - 0.004, yy, z + 0.92)], [0.012] * 2, seg=4)
        q.box(V(bk[0] - 0.012, y0 - 0.012, z + 0.9), V(bk[1] + 0.012, y1 + 0.012, z + 0.93), 0.006)
        q.box(V(a - 0.01, y0 - 0.01, z + 0.03), V(b + 0.01, y1 + 0.01, z + 0.06), 0.006)
        deco(p, 'chrome', q)
        anchor(g, V((a + b) / 2, 0.85, GZ), Z)
        scr(p, V((bk[1] + b) / 2 if s > 0 else (a + bk[0]) / 2, 0.3, z + 0.38), Z, True)
    p = part('table', 'top', solid(V(3.4, y0 + 0.08, z), V(4.0, y1 - 0.04, z + 0.56), lambda q: q.box(V(3.4, y0 + 0.08, z + 0.5), V(4.0, y1 - 0.04, z + 0.56), 0.02)))
    deco(p, 'chrome', Shape().box(V(3.392, y0 + 0.072, z + 0.515), V(4.008, y1 - 0.032, z + 0.545), 0.01).cyl(V(3.7, 0.7, z + 0.25), 0.05, 0.5, seg=12).cyl(V(3.7, 0.7, z + 0.02), 0.2, 0.04, seg=20))
    anchor(S.at(3.7, 0.7), V(3.7, 0.7, GZ), Z)
    scr(p, V(3.7, 0.34, z + 0.56), Z, True)
    zt = z + 0.56
    # letter number twelve
    q = Shape()
    q.box(V(3.5, 0.62, zt), V(3.72, 0.94, zt + 0.006), 0)
    deco(p, 'paint', q)
    w = Shape()
    for k in range(5):
        w.box(V(3.53 + 0.035 * k, 0.65, zt + 0.006), V(3.542 + 0.035 * k, 0.91 - 0.05 * (k % 2), zt + 0.009), 0)
    decal(deco(p, 'black', w))
    # a tower of empty cups, one for every seven songs
    t, d = put(p, 'cups', 'paint', (3.78, 1.0, zt), (0.17, 0.165), 0.66, lambda q: [q.lathe([(0.045, 0), (0.07, 0.085), (0.06, 0.085), (0.0, 0.03)], V(0.012 * math.sin(i * 2.1), 0.01 * math.cos(i * 1.7), 0.01 + 0.09 * i), seg=12) for i in range(7)], at=(0.0, 0.0, 0.66))
    d('brown', lambda q: q.cyl(V(0, 0, 0.63), 0.056, 0.02, seg=12))
    # who sits there
    b = FL['bench', 1]
    p, d, H = sit(b, 'writes_a_complaint', 'c_green', (3.06, 0.82, z + 0.38), 90, 0.03, lambda q: q.box(V(-0.1, -0.02, 0), V(0.1, 0.12, 0.05), 0.01), 'c_green', 1.3, hair='hair', lean=-10, nod=16, arms=((-0.14, -0.28, 0.2), (0.06, -0.32, 0.19)))
    deco(p, 'c_blue', into_(lambda q: q.tube([V(0.06, -0.33, 0.17), V(0.1, -0.3, 0.29)], [0.008] * 2, seg=5), at_((3.06, 0.82, z + 0.41), 90, 1.3)))
    b = FL['bench', -1]
    p, d, H = sit(b, 'gave_up', 'plum', (4.33, 0.82, z + 0.38), -90, 0.03, lambda q: q.box(V(-0.1, -0.02, 0), V(0.1, 0.12, 0.05), 0.01), 'plum', 1.3, hair='hair_c', style='bun', lean=16, nod=-14, skin='skin_b', arms=((-0.15, -0.1, 0.08), (0.15, -0.1, 0.08)))
    shut_eyes(p, H, 'skin_b')
    deco(p, 'c_yellow', into_(lambda q: [q.blob(V(e * 0.085, 0.0, 0.395), (0.022, 0.03, 0.03), seg=8, rings=5) for e in (-1, 1)], H))     # cotton wool


def box_(q, hx, hy, h, m=None):
    """A crate of planks, h high."""
    q.box(V(-hx + 0.015, -hy + 0.015, 0.01), V(hx - 0.015, hy - 0.015, h - 0.005), 0)
    n = max(2, round(h / 0.17))
    for i in range(n):
        q.box(V(-hx, -hy, h * i / n + 0.012), V(hx, hy, h * (i + 1) / n - 0.012 if i < n - 1 else h), 0.006)
    return q


def corners(q, hx, hy, h):
    for a in (-1, 1):
        for b in (-1, 1):
            q.box(V(a * (hx + 0.008) - (0.05 if a > 0 else 0), b * (hy + 0.008) - (0.05 if b > 0 else 0), 0.0), V(a * (hx + 0.008) + (0.05 if a < 0 else 0), b * (hy + 0.008) + (0.05 if b < 0 else 0), h - 0.02), 0.004)


def guests():
    """The girl who picks the song, and everybody who has to hear it."""
    # up: two crates, a suitcase, the phone books and a cushion
    x, y = 0.54, -1.2
    g = S.at(x, y)
    p, d = put(g, 'crate', 'wood', (x, y, GZ), (0.31, 0.27), 0.56, lambda q: box_(q, 0.31, 0.25, 0.56), 4, at=False)
    d('wood_b', lambda q: corners(q, 0.31, 0.25, 0.56))
    text(p, 'black', 'SINAS', at_((x, y, GZ + GAP), 4) @ V(0, -0.252, 0.29), at_((0, 0, 0), 4).to_3x3() @ -Y, 0.12, 0.006, 0.003)
    z = GZ + GAP + 0.56
    q, d = put(p, 'crate', 'wood', (x + 0.02, y, z), (0.27, 0.24), 0.5, lambda q: box_(q, 0.27, 0.23, 0.5), -7, at=False)
    d('wood_b', lambda q: corners(q, 0.27, 0.23, 0.5))
    z += GAP + 0.5
    p = q
    q, d = put(p, 'suitcase', 'leather', (x - 0.01, y, z), (0.29, 0.21), 0.24, lambda q: q.box(V(-0.29, -0.2, 0), V(0.29, 0.2, 0.24), 0.035), 5, at=False)
    d('gold', lambda q: [q.box(V(e * 0.17 - 0.025, -0.208, 0.09), V(e * 0.17 + 0.025, -0.19, 0.15), 0.004) for e in (-1, 1)] and q.tube([V(-0.07, -0.2, 0.12), V(-0.05, -0.245, 0.12), V(0.05, -0.245, 0.12), V(0.07, -0.2, 0.12)], [0.012] * 4, seg=6))
    d('brown', lambda q: [q.box(V(e * 0.17 - 0.03, -0.203, -0.002), V(e * 0.17 + 0.03, 0.203, 0.244), 0.004) for e in (-1, 1)])
    z += GAP + 0.24
    p = q
    q, d = put(p, 'phone_books', 'yellow', (x, y, z), (0.2, 0.17), 0.36, lambda q: [q.box(V(-0.2 + 0.01 * (i % 3), -0.165, 0.09 * i), V(0.19 + 0.01 * (i % 2), 0.165, 0.09 * i + 0.086), 0.006) for i in range(4)], -6, at=False)
    d('paint', lambda q: [q.box(V(-0.19, -0.158, 0.09 * i + 0.012), V(0.202, 0.17, 0.09 * i + 0.074), 0) for i in range(4)])
    z += GAP + 0.36
    p = q
    q, d = put(p, 'cushion', 'plum', (x, y, z), (0.19, 0.17), 0.15, lambda q: q.blob(V(0, 0, 0.075), (0.21, 0.18, 0.075), seg=18, rings=9), 0, at=False)
    z += GAP + 0.135

    def bag(p, k):
        def o(m, fn):
            on_folk('', m, fn, k, p)
        o('duck', lambda q: q.blob(V(0, 0.15, 0.36), (0.11, 0.08, 0.12), seg=14, rings=9).blob(V(0, 0.2, 0.5), (0.065, 0.06, 0.06), seg=10, rings=7))
        o('beak', lambda q: q.blob(V(0, 0.27, 0.49), (0.035, 0.035, 0.014), seg=8, rings=5))
        o('black', lambda q: [q.blob(V(e * 0.035, 0.252, 0.525), (0.011,) * 3, seg=6, rings=4) for e in (-1, 1)])
        o('c_red', lambda q: [q.blob(V(e * 0.12, 0.035, 0.665), (0.028,) * 3, seg=8, rings=5) for e in (-1, 1)] and q.lathe([(0.17, 0.1), (0.1, 0.32), (0.0, 0.33)], seg=16))
    c = V(x, y, z)
    B.anchor(q, V(x, y, z - 0.0), Z)
    K.folk(B, 'the_girl', 'c_blue', 'paint', c + Z * GAP, 180, 0.62, 'hair_b', 'tails', ((-0.17, -0.02, 0.3), (0.02, -0.36, 0.56)), bag)
    # her father, who holds the tower up. Or the other way round
    def dad(p, k):
        asleep(p, k)
        on_folk('', 'brown', lambda q: q.lathe([(0.09, 0.0), (0.092, 0.05), (0.0, 0.075)], V(0, 0.01, 0.665), seg=16).lathe([(0.13, 0.0), (0.13, 0.014), (0.0, 0.016)], V(0, 0.01, 0.665), seg=18), k, p)
        on_folk('', 'paint', lambda q: q.box(V(0.13, -0.16, 0.24), V(0.23, -0.1, 0.36), 0.01), k, p)
    folk('father', 'c_green', 'brown', -0.02, -1.32, 78, 1.0, 'hair', 'short', ((-0.1, -0.24, 0.5), (0.17, -0.12, 0.34)), dad)
    # the piggy bank: it gave everything it had
    p, d = stand('piggy_bank', 'pink', 1.28, -1.55, (0.22, 0.2), 0.3, lambda q: K.blend(q, [(V(0, 0.02, 0.15), (0.17, 0.14, 0.13)), (V(-0.17, -0.02, 0.17), (0.06, 0.07, 0.07))], 0.035) and [q.cyl(V(a * 0.1, b * 0.08, 0.03), 0.03, 0.07, seg=8) for a in (-1, 1) for b in (-1, 1)] and [q.cyl(V(-0.12, e * 0.07, 0.27), 0.03, 0.05, axis=V(-0.3, e * 0.4, 1), r2=0.005, seg=6) for e in (-1, 1)], turn=20, at=(0.02, 0.02, 0.28))
    d('black', lambda q: q.box(V(-0.03, -0.14, 0.12), V(0.06, -0.105, 0.17), 0.004).blob(V(-0.2, -0.07, 0.2), (0.011,) * 3, seg=6, rings=4).cyl(V(-0.235, -0.02, 0.16), 0.02, 0.01, axis=X, seg=8))
    d('gold', lambda q: [coin(q, (0.02 + 0.09 * i, -0.24 - 0.04 * (i % 2), 0.007), 0.04) for i in range(3)])
    # seven ducklings in party hats
    p, d = stand('seven_ducklings', 'duck', -0.72, -2.92, (0.78, 0.2), 0.3, lambda q: [q.blob(V(-0.66 + 0.22 * i, 0.02 + 0.05 * math.sin(i * 1.3), 0.075), (0.1, 0.07, 0.072), seg=10, rings=6).blob(V(-0.72 + 0.22 * i, 0.02 + 0.05 * math.sin(i * 1.3), 0.185), (0.056, 0.053, 0.056), seg=9, rings=6) for i in range(7)], turn=6, at=(-0.0, 0.0, 0.14))
    d('beak', lambda q: [q.blob(V(-0.785 + 0.22 * i, 0.02 + 0.05 * math.sin(i * 1.3), 0.175), (0.035, 0.03, 0.011), seg=7, rings=4) for i in range(7)])
    d('black', lambda q: [q.blob(V(-0.755 + 0.22 * i, 0.02 + 0.05 * math.sin(i * 1.3) + e * 0.036, 0.205), (0.009,) * 3, seg=5, rings=4) for i in range(7) for e in (-1, 1)])
    for j, m in enumerate(('red', 'teal', 'plum')):
        d(m, lambda q: [q.cyl(V(-0.715 + 0.22 * i, 0.02 + 0.05 * math.sin(i * 1.3), 0.275), 0.036, 0.1, r2=0.003, seg=9) for i in range(7) if i % 3 == j])
    # they were dancing at song number ten. They still are, on paper
    p, d = stand('last_dance', 'c_red', 2.5, -1.85, (0.24, 0.22), 1.02, lambda q: q.lathe([(0.0, 0.02), (0.2, 0.06), (0.17, 0.2), (0.09, 0.44), (0.1, 0.55), (0.105, 0.66), (0.06, 0.73), (0, 0.74)], V(-0.03, -0.11, 0), seg=20), turn=-35, at=(0.0, 0.0, 1.0))
    d('navy', lambda q: K.blend(q, [(V(0.03, 0.12, 0.5), (0.13, 0.1, 0.16)), (V(0.03, 0.12, 0.66), (0.13, 0.09, 0.08))], 0.045) and [q.tube([V(0.03 + e * 0.065, 0.12, 0.42), V(0.03 + e * 0.07, 0.12, 0.05)], [0.06, 0.045], seg=8) for e in (-1, 1)] and [q.tube([V(0.03 + e * 0.13, 0.1, 0.66), V(e * 0.17 - 0.02, -0.04, 0.52), V(e * 0.06 - 0.03, -0.2, 0.46)], [0.045, 0.04, 0.032], seg=7) for e in (-1, 1)])
    d('skin', lambda q: q.blob(V(0.05, 0.08, 0.86), (0.085, 0.086, 0.096), seg=14, rings=9).blob(V(-0.05, -0.07, 0.83), (0.08, 0.08, 0.09), seg=14, rings=9).blob(V(0.045, -0.015, 0.84), (0.02,) * 3, seg=7, rings=4) and [q.tube([V(-0.03 + e * 0.1, -0.1, 0.66), V(e * 0.17, 0.02, 0.7), V(0.03 + e * 0.08, 0.2, 0.74)], [0.036, 0.03, 0.028], seg=7) for e in (-1, 1)] and [q.tube([V(-0.03 + e * 0.05, -0.11, 0.12), V(-0.03 + e * 0.05, -0.12, 0.03)], [0.03, 0.026], seg=6) for e in (-1, 1)])
    d('hair_c', lambda q: q.blob(V(0.055, 0.1, 0.9), (0.088, 0.08, 0.07), seg=12, rings=7))
    d('hair', lambda q: q.blob(V(-0.055, -0.095, 0.87), (0.086, 0.076, 0.072), seg=12, rings=7).blob(V(-0.06, -0.16, 0.78), (0.07, 0.04, 0.11), seg=10, rings=7))
    d('black', lambda q: [q.blob(V(0.03 + e * 0.07, 0.09, 0.025), (0.05, 0.085, 0.032), seg=8, rings=5) for e in (-1, 1)] and [q.blob(V(-0.03 + e * 0.05, -0.1, 0.018), (0.03, 0.065, 0.022), seg=8, rings=5) for e in (-1, 1)])
    # a man who came for a quiet evening, under every cushion of the house
    p, d = stand('pillow_fort', 'denim', 3.85, -2.55, (0.42, 0.25), 0.42, lambda q: q.tube([V(-0.4, -0.05, 0.07), V(-0.1, 0.02, 0.09), V(0.1, 0.0, 0.1)], [0.06, 0.075, 0.09], seg=9).tube([V(-0.4, 0.13, 0.07), V(-0.2, 0.06, 0.2), V(0.05, 0.06, 0.1)], [0.055, 0.065, 0.08], seg=9), turn=-20, at=(0.27, 0.02, 0.4))
    d('c_yellow', lambda q: K.blend(q, [(V(0.14, 0.02, 0.12), (0.17, 0.13, 0.11))], 0.04))
    d('skin', lambda q: q.blob(V(0.34, -0.0, 0.13), (0.1, 0.095, 0.09), seg=12, rings=8).blob(V(0.36, -0.1, 0.13), (0.02,) * 3, seg=7, rings=4))
    d('plum', lambda q: into(q, lambda s: s.blob(V(0, 0, 0), (0.24, 0.19, 0.07), seg=16, rings=8), Matrix.Translation(V(0.29, 0.02, 0.27)) @ Matrix.Rotation(0.12, 4, 'Y')))
    d('paint', lambda q: into(q, lambda s: s.blob(V(0, 0, 0), (0.22, 0.17, 0.065), seg=16, rings=8), Matrix.Translation(V(0.26, 0.03, 0.37)) @ Matrix.Rotation(-0.1, 4, 'Y')))
    d('brown', lambda q: q.blob(V(-0.43, -0.06, 0.09), (0.04, 0.04, 0.07), seg=8, rings=5).blob(V(-0.43, 0.13, 0.09), (0.04, 0.04, 0.07), seg=8, rings=5))
    # DJ Bobbie has heard there are no records in it
    p, d = R.pet(B, 'dj_bobbie', 'dog', V(-2.05, -2.0, GZ + GAP), -28, 1.4, S.at(-2.05, -2.0), 'dog', arms=((-0.17, -0.2, 0.37), (0.17, -0.12, 0.5)), eyes='shades')
    d('red', lambda s: into(s, lambda t: [t.blob(V(e * 0.112, 0, 0.0), (0.03, 0.045, 0.05), seg=10, rings=7) for e in (-1, 1)] and K.torus(t, V(0, 0, 0.0), 0.115, 0.013, axis=Y, seg=18, ring=6, a0=0, a1=180), d.head))
    d('wood', lambda s: s.tube([V(0.18, -0.13, 0.32), V(0.18, -0.13, 0.86)], [0.012] * 2, seg=5))
    d('paint', lambda s: s.box(V(-0.1, -0.16, 0.7), V(0.42, -0.13, 0.96), 0.008))
    g = at_((-2.05, -2.0, GZ + GAP), -28, 1.4)
    for t, zz, h in (('IK HEB', 0.89, 0.085), ('PLATEN!', 0.77, 0.085)):
        text(p, 'black', t, g @ V(0.16, -0.16, zz), g.to_3x3().normalized() @ -Y, h * 1.2, 0.006, 0.003)
    p, d = stand('record_crate', 'red', -2.75, -2.45, (0.27, 0.2), 0.4, lambda q: q.box(V(-0.27, -0.2, 0), V(0.27, 0.2, 0.04), 0.006) and [q.box(V(-0.27, e * 0.2 - 0.012, 0.0), V(0.27, e * 0.2 + 0.012, 0.28), 0.006) for e in (-1, 1)] and [q.box(V(e * 0.27 - 0.012, -0.2, 0.0), V(e * 0.27 + 0.012, 0.2, 0.28), 0.006) for e in (-1, 1)], turn=-14, at=(0.0, 0.0, 0.4), n=Z)
    for j, m in enumerate(('teal', 'yellow', 'pink', 'paint')):
        d(m, lambda q: [q.box(V(-0.215 + 0.045 * i, -0.17, 0.04), V(-0.18 + 0.045 * i, 0.17, 0.36 + 0.012 * (i % 3)), 0.003) for i in range(10) if i % 4 == j])
    # a table with somebody who only wanted to change trains
    p, d = stand('small_table', 'chrome', -3.85, -2.35, (0.33, 0.33), 0.62, lambda q: q.cyl(V(0, 0, 0.02), 0.22, 0.04, seg=22).cyl(V(0, 0, 0.3), 0.035, 0.56, seg=10).cyl(V(0, 0, 0.59), 0.34, 0.035, seg=30), at=(-0.16, 0.14, 0.62))
    d('top', lambda q: q.cyl(V(0, 0, 0.605), 0.33, 0.032, seg=30))
    d('paint', lambda q: q.lathe([(0.04, 0), (0.065, 0.08), (0.05, 0.08), (0.0, 0.05)], V(0.18, 0.16, 0.62), seg=12).box(V(0.02, -0.28, 0.62), V(0.2, -0.16, 0.626), 0))
    d('red', lambda q: q.cyl(V(-0.24, -0.02, 0.68), 0.025, 0.12, r2=0.018, seg=8))
    d('yellow', lambda q: q.cyl(V(-0.2, -0.09, 0.68), 0.025, 0.12, r2=0.018, seg=8))
    ch = lambda q: [q.box(V(a * 0.14 - 0.015, b * 0.14 - 0.015, 0), V(a * 0.14 + 0.015, b * 0.14 + 0.015, 0.4 if b < 0 else 0.86), 0.003) for a in (-1, 1) for b in (-1, 1)]
    p, d, H = sit(S.at(-3.85, -3.1), 'missed_the_night_train', 'steel', (-3.85, -3.12, GZ), 180, 0.43, ch, 'navy', 1.3, half=(0.2, 0.3), lean=-30, nod=26, hair='hair', style='long', arms=((-0.15, -0.24, 0.3), (0.1, -0.28, 0.3)), trousers='c_red')
    d('seat', lambda q: q.box(V(-0.17, -0.17, 0.38), V(0.17, 0.17, 0.42), 0.012).box(V(-0.16, 0.13, 0.6), V(0.16, 0.16, 0.84), 0.012))
    p, d = stand('trolley_case', 'teal', -4.4, -3.05, (0.17, 0.165), 0.46, lambda q: q.box(V(-0.17, -0.12, 0.04), V(0.17, 0.12, 0.46), 0.03), turn=20, at=(0.0, -0.02, 0.46))
    d('steel', lambda q: [q.tube([V(e * 0.1, 0.1, 0.4), V(e * 0.1, 0.1, 0.72)], [0.01] * 2, seg=5) for e in (-1, 1)] and q.tube([V(-0.1, 0.1, 0.72), V(0.1, 0.1, 0.72)], [0.014] * 2, seg=5))
    d('black', lambda q: [q.cyl(V(e * 0.12, 0.08, 0.03), 0.03, 0.03, axis=X, seg=10) for e in (-1, 1)])
    d('paint', lambda q: q.box(V(-0.1, -0.126, 0.2), V(0.1, -0.115, 0.34), 0.002))
    text(p, 'black', '7', at_((-4.4, -3.05, GZ + GAP), 20) @ V(0, -0.127, 0.27), at_((0, 0, 0), 20).to_3x3() @ -Y, 0.1, 0.004, 0.003)
    # and one more coin

    def mop(p, k):
        asleep(p, k)
        on_folk('', 'wood', lambda q: q.tube([V(0.1, -0.2, 0.03), V(0.1, -0.16, 0.66)], [0.013] * 2, seg=6), k, p)
        on_folk('', 'paint', lambda q: [q.tube(*K.flowing([V(0.1, -0.2, 0.06), V(0.1 + 0.07 * math.cos(a), -0.2 + 0.07 * math.sin(a), 0.035), V(0.1 + 0.13 * math.cos(a), -0.2 + 0.13 * math.sin(a), 0.014)], 0.018, 2), seg=5) for a in (PI * i / 4 for i in range(8))], k, p)
        K.apron(B, p, 'c_yellow', k)
    folk('cleaner', 'c_blue', 'navy', 1.55, -2.95, 25, 0.94, 'hair_c', 'bun', ((-0.06, -0.19, 0.44), (0.1, -0.18, 0.52)), mop)
    p, d = stand('wet_floor', 'yellow', 0.72, -3.1, (0.2, 0.17), 0.5, lambda q: q.prism([V(-0.17, -0.14, 0), V(0.17, -0.14, 0), V(0.1, -0.015, 0.5), V(-0.1, -0.015, 0.5)], V(0, 0.02, 0.004)).prism([V(-0.17, 0.12, 0), V(0.17, 0.12, 0), V(0.1, 0.0, 0.5), V(-0.1, 0.0, 0.5)], V(0, 0.02, 0.004)).box(V(-0.1, -0.02, 0.46), V(0.1, 0.025, 0.5), 0.006), turn=-12, at=(0, 0, 0.5))
    g = at_((0.72, -3.1, GZ + GAP), -12)
    n = V(0, -0.97, 0.243).normalized()
    text(p, 'black', 'SLAAP', g @ V(0, -0.108, 0.19), g.to_3x3() @ n, 0.075, 0.006, 0.002)
    text(p, 'black', 'GEVAAR', g @ V(0, -0.135, 0.08), g.to_3x3() @ n, 0.062, 0.006, 0.002)


# ===================================================================== the alley =====================================================================
def gum():
    """Where it all comes from, down there under the floor."""
    x, y = 4.2, -0.85
    p, d = stand('gumball_machine', 'red', x, y, (0.19, 0.19), 1.02, lambda q: q.cyl(V(0, 0, 0.02), 0.16, 0.04, seg=20).cyl(V(0, 0, 0.25), 0.03, 0.44, seg=9).box(V(-0.13, -0.13, 0.46), V(0.13, 0.13, 0.66), 0.03).lathe([(0.12, 0.94), (0.09, 0.99), (0.0, 1.02)], seg=18), turn=-15, at=(0, 0, 1.02))
    r = random.Random(8)
    pos = []
    while len(pos) < 44:
        v = V(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 0.45))
        if 0.62 < v.length < 0.98:
            pos.append(V(0, 0, 0.81) + v * 0.15)
    for j, m in enumerate(('gum', 'gum_b', 'yellow')):
        d(m, lambda q: [q.blob(v, (0.034,) * 3, seg=7, rings=5) for i, v in enumerate(pos) if i % 3 == j])
    d('glass', lambda q: q.blob(V(0, 0, 0.81), (0.185,) * 3, seg=20, rings=12))
    d('chrome', lambda q: q.cyl(V(0, -0.135, 0.58), 0.045, 0.02, axis=Y, seg=14).box(V(-0.045, -0.155, 0.572), V(0.045, -0.135, 0.588), 0.003).box(V(-0.05, -0.15, 0.475), V(0.05, -0.125, 0.52), 0.006))


def lighter():
    """Fewer triangles for everything soft: the metaballs have more than anyone can see."""
    n = 0
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or o.name.endswith('_proxy') or not o.active_material or o.active_material.name not in ('cricket', 'snail', 'mouse', 'duck', 'shell', 'shell_b', 'gold', 'skin', 'dog', 'pink', 'cricket_b', 'pale', 'black', 'beetle', 'beetle_b', 'hair', 'hair_b', 'hair_c', 'c_blue', 'c_green', 'c_red', 'c_yellow', 'navy', 'denim', 'plum'):
            continue
        soft = sum(1 for p in o.data.polygons if p.use_smooth)
        if o.name.startswith(('coins', 'suds', 'cash')) or soft < 110 or soft < 0.6 * len(o.data.polygons):
            continue
        m = o.modifiers.new('lighter', 'DECIMATE')
        m.ratio = 0.7 if o.active_material.name in ('skin', 'dog', 'navy', 'denim', 'plum') or o.active_material.name[:2] == 'c_' else 0.52 if soft > 400 else 0.62
        n += 1
    return n


def alley():
    """Behind the café: how a cricket gets to work."""
    # the van that brought the band: the Nightingale, with bird number seven
    x0, x1, y0, y1 = -4.5, -2.3, 2.2, 3.2
    z = GZ + GAP
    g = S.at(-3.4, 2.7)
    f = Fine()
    f.px.box(V(x0, y0, z), V(x1, y1, z + 0.72))
    f.look(lambda q: q.box(V(x0, y0, z + 0.16), V(x1, y1, z + 0.72), 0.09).box(V(x0 + 0.05, y0 + 0.1, z + 0.12), V(x1 - 0.05, y1 - 0.1, z + 0.3), 0.02))
    p = part('nachtegaal', 'van', f)
    FL['van'] = p
    t, h = Shape(), Shape()
    for x in (x0 + 0.42, x1 - 0.42):
        for y in (y0 + 0.03, y1 - 0.03):
            K.tyre(t, h, V(x, y, z + 0.21), 0.21, 0.13)
    deco(p, 'rubber', t)
    deco(p, 'chrome', h.box(V(x0 - 0.05, y0 + 0.04, z + 0.2), V(x0 + 0.03, y1 - 0.04, z + 0.3), 0.02).box(V(x1 - 0.03, y0 + 0.04, z + 0.2), V(x1 + 0.05, y1 - 0.04, z + 0.3), 0.02))
    deco(p, 'lamp', Shape().cyl(V(x0 + 0.0, y0 + 0.2, z + 0.48), 0.085, 0.05, axis=X, seg=16).cyl(V(x0 + 0.0, y1 - 0.2, z + 0.48), 0.085, 0.05, axis=X, seg=16))
    deco(p, 'red', Shape().box(V(x1 - 0.01, y0 + 0.08, z + 0.42), V(x1 + 0.015, y0 + 0.16, z + 0.56), 0.008).box(V(x1 - 0.01, y1 - 0.16, z + 0.42), V(x1 + 0.015, y1 - 0.08, z + 0.56), 0.008))
    text(p, 'van_b', 'NACHTEGAAL', V(-3.38, y1, z + 0.565), Y, 0.15, 0.012, 0.004, 1.08)
    text(p, 'van_b', 'VERVOERT KREKELS', V(-3.4, y1, z + 0.39), Y, 0.06, 0.01, 0.002)
    deco(p, 'paint', Shape().box(V(x1 + 0.002, 2.55, z + 0.4), V(x1 + 0.018, 2.85, z + 0.5), 0.003))
    text(p, 'black', 'NG-07', V(x1 + 0.018, 2.7, z + 0.45), X, 0.07, 0.004, 0.002)
    anchor(g, V(-3.7, 2.7, GZ), Z)
    anchor(g, V(-3.0, 2.7, GZ), Z, 0.3)
    # its upper half: windows, and the driver behind them
    zb, zt = z + 0.72 + GAP, z + 1.42
    f = Fine()
    prof = [(x0 + 0.12, zb), (x1 - 0.02, zb), (x1 - 0.06, zt), (x0 + 0.5, zt)]
    f.px.prism([V(x, y0 + 0.03, zz) for x, zz in prof], Y * (y1 - y0 - 0.06))
    f.look(lambda q: q.prism([V(x, y0 + 0.03, zz) for x, zz in prof], Y * (y1 - y0 - 0.06)))
    u = part('van_top', 'van_b', f, bev=0.05)
    FL['van_top'] = u
    anchor(p, V(-3.5, 2.7, zb - GAP), Z)
    q = Shape()
    for y, e in ((y0 + 0.03, -1), (y1 - 0.03, 1)):
        yy = y + e * 0.006
        q.prism([V(x0 + 0.3, yy, zb + 0.1), V(x0 + 0.9, yy, zb + 0.1), V(x0 + 0.9, yy, zt - 0.12), V(x0 + 0.56, yy, zt - 0.12)], Y * e * 0.004)
        q.box(V(x0 + 1.0, min(yy, yy + e * 0.004), zb + 0.1), V(x0 + 1.45, max(yy, yy + e * 0.004), zt - 0.12), 0)
    q.prism([V(x0 + 0.19, y0 + 0.14, zb + 0.12), V(x0 + 0.19, y1 - 0.14, zb + 0.12), V(x0 + 0.42, y1 - 0.18, zt - 0.08), V(x0 + 0.42, y0 + 0.18, zt - 0.08)], V(-0.012, 0, 0.007))
    q.box(V(x1 - 0.045, y0 + 0.2, zb + 0.14), V(x1 - 0.03, y1 - 0.2, zt - 0.14), 0)
    decal(deco(u, 'sky', q))
    q = Shape()     # the driver sleeps against the window
    q.cyl(V(x0 + 0.68, y1 - 0.02, zb + 0.24), 0.1, 0.012, axis=Y, seg=16)
    deco(u, 'skin', q)
    deco(u, 'c_red', Shape().prism([V(x0 + 0.56, y1 - 0.02, zb + 0.28), V(x0 + 0.8, y1 - 0.02, zb + 0.28), V(x0 + 0.76, y1 - 0.02, zb + 0.38), V(x0 + 0.66, y1 - 0.02, zb + 0.4)], Y * 0.014))
    decal(deco(u, 'black', Shape().tube([V(x0 + 0.62, y1 - 0.01, zb + 0.23), V(x0 + 0.645, y1 - 0.01, zb + 0.22), V(x0 + 0.67, y1 - 0.01, zb + 0.23)], [0.006] * 3, seg=4)))
    scr(u, V(x0 + 1.72, y1 - 0.03, zb + 0.4), Y, True)
    # on the roof: the bass has a seat of its own, the bass player doesn't
    r, d = put(u, 'bass_case', 'black', (-3.18, 2.7, zt), (0.74, 0.32), 0.33, lambda q: K.blend(q, [(V(0.3, 0, 0.16), (0.33, 0.29, 0.14)), (V(-0.12, 0, 0.16), (0.24, 0.22, 0.13)), (V(-0.45, 0, 0.15), (0.26, 0.09, 0.09))], 0.05), at=(0.28, 0, 0.31))
    d('steel', lambda q: [q.tube([V(e, -0.4, 0.0), V(e, -0.4, 0.05), V(e, 0.4, 0.05), V(e, 0.4, 0.0)], [0.016] * 4, seg=6) for e in (-0.5, 0.0, 0.5)])
    d('paint', lambda q: q.box(V(-0.16, -0.13, 0.285), V(0.1, 0.05, 0.3), 0.003))
    d('red', lambda q: [q.box(V(a - 0.02, -0.31, 0.03), V(a + 0.02, 0.31, 0.055), 0) for a in (-0.3, 0.42)])
    # who is on strike, and who hopes for a job
    p, d, H = crk(S.at(0.35, 2.95), 'on_strike', (0.3, 2.95, GZ), 170, 1.25, lids=0.4, arms=((-0.17, -0.12, 0.4), (0.12, -0.12, 0.28)), mouth='sing')
    d('wood', lambda q: q.tube([V(-0.17, -0.13, 0.2), V(-0.17, -0.13, 0.86)], [0.012] * 2, seg=5))
    d('paint', lambda q: q.box(V(-0.44, -0.16, 0.68), V(0.1, -0.13, 1.0), 0.008))
    for t, zz, h in (('NU EENS', 0.92, 0.09), ('IETS', 0.84, 0.0), ('ANDERS!', 0.77, 0.09)):
        if h:
            text(p, 'red', t, d.g @ V(-0.17, -0.16, zz), d.g.to_3x3().normalized() @ -Y, h * 1.25, 0.006, 0.003)
    p, d, H = crk(S.at(1.25, 3.05), 'stand_in', (1.15, 3.12, GZ), 150, 1.25, lambda q: q.box(V(-0.15, -0.06, 0), V(0.15, 0.15, 0.1), 0.02), lids=0.2, legs='sit', arms=((-0.12, -0.2, 0.3), (0.12, -0.2, 0.3)), mouth='glad', bow='teal', m='cricket')
    d('paint', lambda q: q.box(V(-0.14, -0.235, 0.22), V(0.14, -0.22, 0.4), 0.004))
    text(p, 'black', 'INVALLER', d.g @ V(0, -0.236, 0.31), d.g.to_3x3().normalized() @ -Y, 0.055, 0.004, 0.0015)
    # a fan at the artists' entrance
    p, d = put(S.at(-1.5, 2.55), 'biggest_fan', 'c_red', (-1.62, 2.62, GZ), (0.19, 0.19), 0.6, lambda q: q.lathe([(0.0, 0.05), (0.12, 0.06), (0.11, 0.24), (0.07, 0.34), (0, 0.36)], seg=16), 160, at=(0, 0, 0.58))
    firefly(d, at_((0, 0.02, 0.36), 0, 1.5), 1.0)
    d('black', lambda q: [q.tube([V(e * 0.05, 0, 0.08), V(e * 0.05, -0.01, 0.01)], [0.016] * 2, seg=5) for e in (-1, 1)])
    d('pink', lambda q: q.box(V(0.08, -0.2, 0.22), V(0.26, -0.17, 0.4), 0.008))
    d('paint', lambda q: q.box(V(-0.24, -0.18, 0.2), V(-0.08, -0.165, 0.38), 0.004))
    # bins, with somebody's dinner in them
    p, d = stand('bin', 'steel', 3.0, 1.95, (0.2, 0.2), 0.62, lambda q: q.lathe([(0.0, 0), (0.17, 0), (0.2, 0.5), (0, 0.5)], seg=20), at=(0, 0, 0.62), turn=180)
    d('steel', lambda q: [K.torus(q, V(0, 0, zz), 0.19 + 0.03 * zz, 0.012, seg=20, ring=5) for zz in (0.12, 0.34)] and q.lathe([(0.0, 0.5), (0.22, 0.5), (0.21, 0.54), (0.1, 0.6), (0, 0.605)], seg=20))
    p, d = stand('bin_bags', 'vinyl', 3.45, 1.98, (0.22, 0.2), 0.42, lambda q: K.blend(q, [(V(-0.05, 0, 0.13), (0.19, 0.17, 0.14)), (V(0.1, 0.02, 0.26), (0.13, 0.13, 0.12))], 0.045), at=(0.1, 0.02, 0.38), turn=180)
    d('mouse', lambda q: K.blend(q, [(V(-0.17, -0.1, 0.27), (0.06, 0.05, 0.05)), (V(-0.17, -0.16, 0.27), (0.03, 0.045, 0.03))], 0.02) and [q.cyl(V(-0.17 + e * 0.04, -0.09, 0.325), 0.03, 0.01, axis=Y, seg=9) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(-0.17 + e * 0.022, -0.155, 0.292), (0.008,) * 3, seg=5, rings=3) for e in (-1, 1)])
    # the phone booth: the neighbours have called the neighbours
    x, y = 4.12, 2.75
    q = part('phone_booth', 'booth', solid(V(x - 0.36, y - 0.36, z), V(x + 0.36, y + 0.36, z + 1.5), lambda q: q.box(V(x - 0.36, y - 0.36, z), V(x + 0.36, y + 0.36, z + 0.1), 0.012) and [q.box(V(x + a * 0.33 - 0.03, y + b * 0.33 - 0.03, z), V(x + a * 0.33 + 0.03, y + b * 0.33 + 0.03, z + 1.34), 0.006) for a in (-1, 1) for b in (-1, 1)] and q.box(V(x - 0.36, y - 0.36, z + 1.3), V(x + 0.36, y + 0.36, z + 1.5), 0.02)))
    FL['booth'] = q
    anchor(S.at(x, y), V(x, y, GZ), Z)
    deco(q, 'glass', Shape().box(V(x - 0.335, y - 0.31, z + 0.1), V(x - 0.325, y + 0.31, z + 1.3), 0).box(V(x + 0.325, y - 0.31, z + 0.1), V(x + 0.335, y + 0.31, z + 1.3), 0).box(V(x - 0.31, y - 0.335, z + 0.1), V(x + 0.31, y - 0.325, z + 1.3), 0))
    b = Shape()
    for zz in (0.5, 0.9):
        for a in (-1, 1):
            b.box(V(x + a * 0.33 - 0.012, y - 0.31, z + zz), V(x + a * 0.33 + 0.012, y + 0.31, z + zz + 0.025), 0)
        b.box(V(x - 0.31, y - 0.342, z + zz), V(x + 0.31, y - 0.318, z + zz + 0.025), 0)
    deco(q, 'booth', b)
    deco(q, 'steel', Shape().box(V(x - 0.13, y - 0.32, z + 0.62), V(x + 0.13, y - 0.2, z + 0.98), 0.012))
    for n in (Y, X, -Y):
        deco(q, 'lamp', into_(lambda s: s.box(V(-0.26, -0.366, -0.055), V(0.26, -0.35, 0.055), 0.004), at_((x, y, z + 1.4), {(0, 1): 180, (1, 0): 90, (0, -1): 0}[round(n.x), round(n.y)])))
        text(q, 'black', 'TELEFOON', V(x, y, z + 1.4) + n * 0.366, n, 0.068, 0.005, 0.002)
    scr(q, V(x, y, z + 1.5), Z, True)
    H = K.human(B, q, at_((x, y + 0.02, z + 0.5), 10, 1.3), 'c_yellow', legs=None, hair='hair', style='long', arms=((-0.1, -0.05, 0.38), (0.15, -0.14, 0.2)))
    deco(q, 'navy', Shape().tube([V(x - 0.07, y + 0.02, z + 0.56), V(x - 0.07, y + 0.02, z + 0.14)], [0.07, 0.05], seg=8).tube([V(x + 0.08, y + 0.02, z + 0.56), V(x + 0.08, y + 0.02, z + 0.14)], [0.07, 0.05], seg=8))
    deco(q, 'black', into_(lambda s: s.tube([V(-0.1, -0.06, 0.33), V(-0.115, -0.03, 0.39), V(-0.1, 0.0, 0.44)], [0.022, 0.014, 0.022], seg=6), at_((x, y + 0.02, z + 0.5), 10, 1.3)))
    # a street light
    x, y = 2.42, 3.22
    p = part('street_light', 'steel', solid(V(x - 0.17, y - 0.17, z), V(x + 0.17, y + 0.17, z + 0.62), lambda q: q.lathe([(0.17, 0), (0.17, 0.05), (0.1, 0.12), (0.06, 0.2), (0.045, 0.3), (0.035, 2.3), (0, 2.3)], V(x, y, z), seg=14)))
    p2 = p
    anchor(S.at(x, y), V(x, y, GZ), Z)
    deco(p, 'steel', Shape().tube(*K.flowing([V(x, y, z + 2.25), V(x, y - 0.06, z + 2.5), V(x, y - 0.28, z + 2.6), V(x, y - 0.5, z + 2.52)], 0.03, 5), seg=8).lathe([(0.03, 0.16), (0.07, 0.12), (0.17, 0.0), (0.15, 0.0), (0.0, 0.06)], V(x, y - 0.5, z + 2.38), seg=18))
    deco(p, 'lamp', Shape().blob(V(x, y - 0.5, z + 2.38), (0.09, 0.09, 0.075), seg=14, rings=8))
    deco(p, 'steel', Shape().box(V(x - 0.1, y - 0.1, z + 0.02), V(x + 0.1, y + 0.17, z + 0.6), 0.015))
    B.scr(p2, V(x, y + 0.17, z + 0.48), Y, True)


# ===================================================================== under the floor =====================================================================
def cellar():
    """Here are the records. The mice ride on them."""
    z = BZ
    F = lambda x, y: S.at(x, y, 'foundation')
    top = AZ0 - GAP
    # what holds the floor up
    for x, y in ((-0.85, -3.2), (2.0, -3.2), (4.35, -3.2), (4.35, -1.57), (2.0, -1.5)):
        p = part('column', 'concrete', Fine().cyl(V(x, y, (z + GAP + top) / 2), 0.17, top - z - GAP, seg=20))
        deco(p, 'concrete_b', Shape().box(V(x - 0.2, y - 0.2, z + GAP), V(x + 0.2, y + 0.2, z + 0.1), 0.012).box(V(x - 0.2, y - 0.2, top - 0.08), V(x + 0.2, y + 0.2, top - 0.0), 0.012))
        anchor(F(x + 0.001, y), V(x, y, z), Z)
        anchor(p, V(x, y, top), Z)
    # the roundabout
    c = V(0.45, -2.35, z)
    p, d = put(F(c.x, c.y), 'roundabout', 'vinyl', c, (0.62, 0.62), 0.34, lambda q: q.cyl(V(0, 0, 0.31), 0.78, 0.035, seg=44), at=(0, 0, 0.34))
    d('red', lambda q: q.cyl(V(0, 0, 0.332), 0.25, 0.012, seg=30))
    d('wood', lambda q: q.box(V(-0.6, -0.6, 0), V(0.6, 0.6, 0.2), 0.02))
    d('steel', lambda q: q.cyl(V(0, 0, 0.25), 0.3, 0.1, seg=26).cyl(V(0.0, 0, 0.35), 0.03, 0.02, seg=10).tube(*K.flowing([V(0.72, 0.52, 0.2), V(0.72, 0.52, 0.46), V(0.55, 0.3, 0.46), V(0.38, 0.12, 0.4)], 0.024, 4), seg=7))
    d('vinyl', lambda q: [K.torus(q, V(0, 0, 0.329), r, 0.007, seg=30, ring=3) for r in (0.4, 0.52, 0.64)])
    d('paint', lambda q: K.bend(K.letters(q, 'ALLE EENDJES', K.frame(V(0, 0, 0), X, Y, Z), 0.05, 0.004, 0.0015, 1.15, curve=2), lambda v: V(math.sin(v.x / 0.17) * (0.17 + v.y), -math.cos(v.x / 0.17) * (-0.17 - v.y), 0.338 + v.z)) and None)
    for a, t, sc in ((200, 0, 'c_yellow'), (285, 80, 'teal'), (20, 170, 'c_blue')):
        o = V(0.55 * math.cos(a * D2R), 0.55 * math.sin(a * D2R), 0.33)
        mouse(d, 0.85, o, a + 180, sc, ((-0.14, -0.05, 0.4), (0.14, -0.05, 0.4)), 10)
    # the record rack
    c = V(-0.35, -0.98, z)
    p, d = put(F(c.x, c.y), 'record_rack', 'wood_b', c, (0.75, 0.2), 0.68, lambda q: q.box(V(-0.75, -0.18, 0), V(0.75, 0.2, 0.05), 0.006).box(V(-0.75, -0.18, 0.62), V(0.75, 0.2, 0.68), 0.006).box(V(-0.75, 0.16, 0), V(0.75, 0.2, 0.66), 0) and [q.box(V(-0.75 + 0.49 * k, -0.18, 0), V(-0.72 + 0.49 * k, 0.2, 0.66), 0) for k in range(4)], at=(0.45, 0, 0.68))
    r = random.Random(3)
    cs = [Shape() for _ in range(6)]
    dq = []
    for k in range(3):
        u = -0.7 + 0.49 * k
        while u < -0.7 + 0.49 * k + 0.42:
            w = r.uniform(0.014, 0.026)
            dq.append((u, w, r.uniform(0.42, 0.5), r.randrange(6)))
            u += w + 0.004
    for j, m in enumerate(('red', 'teal', 'yellow', 'paint', 'plum', 'pink')):
        d(m, lambda q: [q.box(V(u, -0.15, 0.05), V(u + w, 0.14, 0.05 + h), 0) for u, w, h, i in dq if i == j])
    d('paint', lambda q: q.box(V(-0.2, -0.19, 0.58), V(0.2, -0.175, 0.7), 0.004))
    text(p, 'black', 'PLATEN', c + V(0, -0.19, 0.64 + GAP), -Y, 0.075, 0.006, 0.002)
    # frisbee: one throws, the other one has just learned something about records
    p, d = put(F(2.45, -2.6), 'thrower', 'wood', (2.45, -2.75, z), (0.17, 0.17), 0.54, lambda q: q.box(V(-0.15, -0.15, 0), V(0.15, 0.15, 0.08), 0.006), 40, at=(0, 0, 0.54))
    mouse(d, 1.05, (0, 0, 0.08), 0, 'c_red', ((-0.12, -0.06, 0.16), (0.16, -0.16, 0.3)))
    d('vinyl', lambda q: q.cyl(V(0.2, -0.3, 0.42), 0.16, 0.014, axis=V(0.25, 0.1, 1), seg=26))
    d('yellow', lambda q: q.cyl(V(0.2, -0.3, 0.42), 0.055, 0.02, axis=V(0.25, 0.1, 1), seg=16))
    p, d = put(F(3.4, -2.75), 'catcher', 'c_green', (3.42, -2.5, z), (0.19, 0.19), 0.4, lambda q: q.box(V(-0.16, -0.1, 0), V(0.16, 0.16, 0.05), 0.02), -60, at=(0, 0.08, 0.4))
    mouse(d, 1.0, (0, 0.08, 0.02), 0, None, ((-0.17, -0.05, 0.36), (0.17, -0.05, 0.36)), -14)
    d('vinyl', lambda q: K.hoop(q, [(0.09, 0), (0.17, 0), (0.17, 0.014), (0.09, 0.014)], V(0, 0.0, 0.26), V(0.1, 0.3, 1), seg=22))
    # tickets, please
    p, d = put(F(-0.95, -2.5), 'ticket_seller', 'yellow', (-1.0, -2.3, z), (0.2, 0.2), 0.56, lambda q: q.box(V(-0.19, -0.19, 0), V(0.19, -0.05, 0.3), 0.01), 0, at=(0, 0.06, 0.54))
    mouse(d, 1.0, (0, 0.07, 0.09), 0, 'c_blue', ((-0.1, -0.13, 0.24), (0.1, -0.13, 0.24)))
    d('wood', lambda q: q.box(V(-0.12, -0.02, 0), V(0.12, 0.17, 0.09), 0.006))
    text(p, 'black', '1 KAAS', V(-1.0, -2.3 - 0.191, z + GAP + 0.17), -Y, 0.075, 0.006, 0.002)
    # who sleeps in the horn of the gramophone
    p, d = put(F(3.2, -1.2), 'gramophone', 'wood', (3.1, -1.2, z), (0.29, 0.27), 0.2, lambda q: q.box(V(-0.26, -0.24, 0), V(0.26, 0.24, 0.2), 0.012).box(V(-0.29, -0.27, 0), V(0.29, 0.27, 0.05), 0.012), 25, at=(0.17, -0.15, 0.2))
    d('vinyl', lambda q: q.cyl(V(0.0, 0.02, 0.215), 0.2, 0.02, seg=24))
    d('red', lambda q: q.cyl(V(0.0, 0.02, 0.222), 0.06, 0.02, seg=14))
    ax = V(-0.35, -0.75, 0.32).normalized()
    d('gold', lambda q: q.tube(*K.flowing([V(-0.1, 0.24, 0.12), V(-0.1, 0.3, 0.3), V(-0.12, 0.22, 0.45), V(-0.15, 0.12, 0.49)], [0.02, 0.024, 0.03, 0.036], 4), seg=8) and K.hoop(q, [(0.03, 0), (0.05, 0.1), (0.1, 0.2), (0.2, 0.28), (0.19, 0.285), (0.09, 0.21), (0.04, 0.11), (0.02, 0.0)], V(-0.15, 0.12, 0.47), ax, seg=22))
    o = V(-0.15, 0.12, 0.47) + ax * 0.25
    d('mouse', lambda q: K.blend(q, [(o, (0.1, 0.07, 0.06)), (o + V(-0.09, -0.03, 0.01), (0.048, 0.046, 0.044))], 0.026))
    d('pink', lambda q: q.tube(*K.flowing([o + V(0.08, 0, -0.02), o + V(0.13, -0.1, -0.08), o + V(0.11, -0.13, -0.18)], [0.012, 0.01, 0.005], 3), seg=5))
    # lemonade, fuses and a boiler that hums along
    p, d = put(F(4.2, -1.1), 'boiler', 'teal', (4.15, -0.98, z), (0.25, 0.25), 0.74, lambda q: q.lathe([(0.0, 0.05), (0.22, 0.05), (0.24, 0.12), (0.24, 0.52), (0.16, 0.64), (0, 0.67)], seg=24), 0, at=(0, 0, 0.67))
    d('copper', lambda q: [K.torus(q, V(0, 0, zz), 0.24, 0.014, seg=24, ring=5) for zz in (0.14, 0.5)] and q.tube([V(0.15, 0.1, 0.55), V(0.15, 0.1, 0.74), V(0.1, 0.3, 0.8), V(0.1, 0.42, 0.8)], [0.03] * 4, seg=8))
    d('paint', lambda q: q.cyl(V(0, -0.24, 0.36), 0.07, 0.02, axis=Y, seg=16))
    d('black', lambda q: [q.cyl(V(e * 0.12, -0.12, 0.03), 0.025, 0.06, seg=7) for e in (-1, 1)] and q.box(V(-0.004, -0.255, 0.355), V(0.045, -0.245, 0.365), 0))
    d('steel', lambda q: K.torus(q, V(0, -0.248, 0.36), 0.07, 0.01, axis=Y, seg=16, ring=5))
    for x, y, t, m in ((0.85, -1.0, 6, 'wood'), (1.42, -1.02, -8, 'wood')):
        p, d = put(F(x, y), 'lemonade', m, (x, y, z), (0.21, 0.18), 0.3, lambda q: box_(q, 0.2, 0.17, 0.2), t, at=(0, 0, 0.2))
        for j, mm in enumerate(('yellow', 'c_green')):
            d(mm, lambda q: [q.lathe([(0.032, 0.16), (0.032, 0.25), (0.012, 0.28), (0.012, 0.32), (0, 0.32)], V(-0.12 + 0.12 * a, -0.09 + 0.18 * b, 0), seg=8) for a in range(3) for b in range(2) if (a + b) % 2 == j])


def dancer(d, k=1.0, at=(0, 0, 0), turn=0.0, line='gold', eyes='shut'):
    snail(d, k, at, turn, line)


def ballroom():
    """Right under the band: the snails have been dancing to the same song all night, and still are in the first bar."""
    z = BZ
    F = lambda x, y: S.at(x, y, 'foundation')
    top = AZ0 - GAP
    y0, y1 = HY + CW, BY
    # couples, cheek to cheek
    for i, (x, y, t) in enumerate(((-0.95, 0.75, 20), (0.35, 0.35, 75), (0.75, 1.55, -30))):
        p, d = put(F(x, y), 'slow_couple', 'white', (x, y, z), (0.3, 0.26), 0.36, lambda q: q.box(V(-0.02, -0.02, 0), V(0.02, 0.02, 0.01), 0), t, at=(0.2, 0.0, 0.33))
        snail(d, 0.92, (0.2, 0.0, 0), -90, 'gold')
        q = lambda m, fn: d({'shell': 'shell_b'}.get(m, m), fn)
        snail(q, 0.92, (-0.23, 0.0, 0), 90, 'pink')
        d('red' if i % 2 else 'pink', lambda s: s.blob(V(-0.23, 0.05, 0.33), (0.03, 0.03, 0.03), seg=8, rings=5))
    # the band: one accordion
    p, d = put(F(-1.75, 1.95), 'accordion_player', 'red', (-1.75, 1.95, z), (0.3, 0.3), 0.5, lambda q: q.cyl(V(0, 0, 0.06), 0.3, 0.12, seg=26), 35, at=(0, 0.06, 0.48))
    snail(d, 1.0, (0, 0.02, 0.12), 0, 'black')
    d('gold', lambda q: K.torus(q, V(0, 0, 0.11), 0.302, 0.012, seg=26, ring=5))
    d('paint', lambda q: [q.box(V(-0.13 + 0.03 * i, -0.33, 0.17), V(-0.113 + 0.03 * i, -0.24, 0.33), 0.002) for i in range(9)])
    d('teal', lambda q: q.box(V(-0.2, -0.34, 0.16), V(-0.13, -0.23, 0.34), 0.01).box(V(0.13, -0.34, 0.16), V(0.2, -0.23, 0.34), 0.01))
    # a wallflower
    p, d = put(F(1.85, 2.45), 'wallflower', 'wood', (1.8, 2.4, z), (0.24, 0.24), 0.56, lambda q: q.box(V(-0.2, -0.2, 0.14), V(0.2, 0.22, 0.19), 0.01).box(V(-0.2, 0.18, 0.14), V(0.2, 0.22, 0.5), 0.01) and [q.box(V(a * 0.17 - 0.02, b * 0.17 - 0.02, 0), V(a * 0.17 + 0.02, b * 0.17 + 0.02, 0.15), 0) for a in (-1, 1) for b in (-1, 1)], -40, at=(0, 0.05, 0.54))
    snail(d, 0.95, (0, 0.0, 0.19), 0, 'pink')
    d('pink', lambda q: [q.blob(V(0.03 + 0.03 * math.cos(a), -0.2, 0.36 + 0.03 * math.sin(a)), (0.018, 0.012, 0.018), seg=6, rings=4) for a in (2 * PI * i / 5 for i in range(5))])
    # the salad bar
    c = V(1.75, 0.72, z)
    p, d = put(F(c.x, c.y), 'salad_bar', 'wood', c, (0.2, 0.5), 0.36, lambda q: q.box(V(-0.17, -0.48, 0), V(0.17, 0.48, 0.32), 0.012).box(V(-0.2, -0.5, 0.3), V(0.2, 0.5, 0.36), 0.01), 0, at=(0, 0.36, 0.36))
    d('paint', lambda q: q.box(V(-0.21, -0.4, 0.1), V(-0.165, 0.4, 0.26), 0.004) and [q.lathe([(0.06, 0), (0.11, 0.06), (0.1, 0.06), (0, 0.03)], V(0, a, 0.36), seg=14) for a in (-0.32, -0.02)])
    text(p, 'c_green', 'SLABAR', c + V(-0.212, 0, 0.18 + GAP), -X, 0.13, 0.008, 0.003)
    d('salad', lambda q: [q.blob(V(0.05 * math.cos(a), b + 0.05 * math.sin(a), 0.43 + 0.012 * (i % 3)), (0.05, 0.045, 0.025), seg=7, rings=4) for b in (-0.32, -0.02) for i, a in enumerate(1.05 * j for j in range(6))])
    d('cherry', lambda q: [q.blob(V(0.03 * e, -0.32 + 0.05 * e, 0.465), (0.024,) * 3, seg=7, rings=5) for e in (-1, 1)])
    # two banners
    h = SOIL['back']
    text(h, 'gold', 'SCHUIFELAVOND', V(-0.35, BY - 0.012, 1.13), -Y, 0.16, 0.014, 0.004, 1.1)
    text(h, 'gold', 'DE EERSTE DANS IS OM ZEVEN UUR AFGELOPEN', V(-0.35, BY - 0.012, 0.94), -Y, 0.062, 0.01, 0.0015)
    # the mirror ball, and columns with a wreath
    q = Shape()
    c = V(0.0, 1.15, AZ0 - 0.19)
    me = S.at(0.0, 1.15)
    deco(me, 'chrome', q.blob(c, (0.13,) * 3, seg=16, rings=9).cyl(V(0, 1.15, AZ0 - 0.03), 0.01, 0.08, seg=5))
    for x, y in ((-1.9, 0.0), (0.95, 2.5), (-1.3, 2.6)):
        p = part('ballroom_column', 'plaster_b', Fine().cyl(V(x, y, (z + GAP + top) / 2), 0.17, top - z - GAP, seg=20))
        deco(p, 'gold', K.torus(K.torus(Shape(), V(x, y, z + 0.08), 0.172, 0.022, seg=22, ring=6), V(x, y, top - 0.07), 0.172, 0.022, seg=22, ring=6))
        deco(p, 'c_green', K.torus(Shape(), V(x, y, 0.95), 0.175, 0.024, axis=V(0.25, 0.1, 1), seg=20, ring=6, wobble=lambda a: 0.012 * math.sin(a * 7)))
        anchor(F(x, y), V(x, y, z), Z)
        anchor(p, V(x, y, top), Z)


def beetle(d, fr, m='beetle', arms=((-0.16, -0.12, 0.2), (0.16, -0.12, 0.2)), sing=False):
    """A beetle on its hind legs, 0.5 high, looking to -y."""
    I = lambda fn: (lambda q: into(q, fn, fr))
    d(m, I(lambda s: s.blob(V(0, 0.03, 0.2), (0.125, 0.1, 0.17), seg=16, rings=10)))
    d('black', I(lambda s: s.blob(V(0, -0.02, 0.2), (0.105, 0.085, 0.145), seg=12, rings=8).blob(V(0, -0.02, 0.41), (0.085, 0.075, 0.075), seg=12, rings=8).box(V(-0.004, 0.1, 0.06), V(0.004, 0.134, 0.34), 0) and [s.tube([V(e * 0.09, -0.03, 0.27), V(e * 0.15, a[1] * 0.4, (0.24 + a[2]) / 2), V(*a)], [0.02, 0.017, 0.015], seg=6) for e, a in zip((-1, 1), arms)] and [s.tube([V(e * 0.06, 0, 0.08), V(e * 0.09, -0.03, 0.015)], [0.022, 0.018], seg=6) for e in (-1, 1)] and [s.tube([V(e * 0.03, -0.04, 0.47), V(e * 0.09, -0.08, 0.56)], [0.007, 0.01], seg=4) for e in (-1, 1)]))
    d('white', I(lambda s: [s.blob(V(e * 0.036, -0.08, 0.425), (0.027, 0.018, 0.029), seg=8, rings=6) for e in (-1, 1)] + ([s.blob(V(0, -0.088, 0.373), (0.02, 0.01, 0.017), seg=7, rings=4)] if sing else [])))
    d('black', I(lambda s: [s.blob(V(e * 0.034, -0.096, 0.42), (0.01, 0.006, 0.012), seg=6, rings=4) for e in (-1, 1)]))


def dens():
    """In the ground: a band that nobody ever asks to play, and the queue for the ball."""
    h = SOIL['front']
    z, y = 0.6, -YY + 0.24
    for i, (x, kind) in enumerate(((-3.95, 'guitar'), (-3.1, 'singer'), (-2.25, 'drums'))):
        p, g, d = K.den(B, h, 'beetle_band', 'paint' if kind == 'drums' else 'wood', V(x, y, z), 0.19, 0.2, lambda q: q.cyl(V(0, -0.13, 0.2), 0.105, 0.08, axis=Y, seg=20) if kind == 'drums' else q.box(V(-0.02, 0.0, 0.0), V(0.02, 0.04, 0.02), 0), 0, 0.56)
        fr = at_((0, 0.04, 0.0), 0, 1.0)
        beetle(d, fr, 'beetle' if i % 2 else 'beetle_b', {'guitar': ((-0.17, -0.12, 0.26), (0.06, -0.13, 0.2)), 'singer': ((-0.04, -0.14, 0.32), (0.19, -0.05, 0.42)), 'drums': ((-0.18, -0.15, 0.36), (0.18, -0.15, 0.36))}[kind], kind == 'singer')
        if kind == 'guitar':
            d('yellow', lambda q: K.blend(q, [(V(0.05, -0.12, 0.19), (0.075, 0.03, 0.07)), (V(-0.02, -0.12, 0.23), (0.055, 0.03, 0.05))], 0.022))
            d('wood_b', lambda q: q.tube([V(-0.03, -0.13, 0.235), V(-0.24, -0.13, 0.35)], [0.014, 0.012], seg=5).box(V(-0.28, -0.145, 0.34), V(-0.22, -0.12, 0.38), 0.004))
        elif kind == 'singer':
            d('chrome', lambda q: q.blob(V(-0.03, -0.155, 0.36), (0.022, 0.022, 0.028), seg=8, rings=6))
            d('black', lambda q: q.tube([V(-0.03, -0.155, 0.35), V(-0.03, -0.155, 0.02)], [0.008] * 2, seg=5).cyl(V(-0.03, -0.155, 0.012), 0.06, 0.02, seg=12))
        else:
            d('red', lambda q: K.torus(q, V(0, -0.175, 0.2), 0.105, 0.013, axis=Y, seg=20, ring=5))
            d('wood', lambda q: [q.tube([V(e * 0.18, -0.15, 0.36), V(e * 0.09, -0.24, 0.32)], [0.008] * 2, seg=5) for e in (-1, 1)])
            d('gold', lambda q: [q.cyl(V(e * 0.2, -0.05, 0.33), 0.07, 0.008, axis=V(e * 0.3, -0.3, 1), seg=14) for e in (-1, 1)])
    for x, t in ((-3.53, 'DE'), (-2.68, 'TORREN')):
        text(h, 'neon', t, V(x, -YY + 0.8 - 0.03, 0.95), -Y, 0.11, 0.012, 0.004, 1.1)
    # the queue: the ball is over, but nobody has told them
    h = SOIL['right']
    xx = X1 - 0.24
    for i, (y, ln) in enumerate(((0.55, 'gold'), (1.35, 'pink'), (2.15, 'red'))):
        p, g, d = K.den(B, h, 'queue_for_the_ball', 'snail', V(xx, y, z), 0.25, 0.2, lambda q: q.box(V(-0.02, 0.0, 0.0), V(0.02, 0.04, 0.02), 0), 90, 0.5)
        e = (lambda m, fn, *a: d({'shell': 'shell_b'}.get(m, m), fn, *a)) if i % 2 else d
        snail(e, 1.0, (0.02, 0.04, 0), -120, ln)
        d('red', lambda q: q.tube(*K.flowing([V(-0.36, -0.15, 0.13), V(-0.2, -0.16, 0.09), V(0, -0.16, 0.17), V(0.2, -0.16, 0.09), V(0.36, -0.15, 0.13)], 0.014, 3), seg=5))
        d('gold', lambda q: q.cyl(V(-0.0, -0.17, 0.2), 0.075, 0.03, axis=Y, seg=16).box(V(-0.014, -0.17, 0.0), V(0.014, -0.15, 0.16), 0))
    text(h, 'gold', 'BAL', V(X1 - 0.8 + 0.03, 0.95, 1.06), X, 0.12, 0.012, 0.004)
    text(h, 'paint', 'NOG 3 UUR WACHTEN', V(X1 - 0.8 + 0.03, 1.85, 1.06), X, 0.07, 0.01, 0.002)


for step in (foundation, soils, ground, shell, sides, downstairs, dressing_room, stage, attic, walls, counter, booth, guests, gum, alley, cellar, ballroom, dens):
    step()
K.fewer_shades((('black', 'rubber'), ('paint', 'white', 'cream'), ('red', 'c_red'), ('wood', 'leather')))
B.join()
print('made lighter:', lighter())
print('faces nobody sees:', K.cull_hidden())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.09, base=0.95, grain={'concrete': ((1.4, 1.4, 1.4), 0.12), 'paving': ((2, 2, 2), 0.08), 'wood': ((9, 9, 1.5), 0.12), 'boards': ((1.5, 9, 9), 0.1)})
    print('meshes saved:', K.mix_colours(ROOT, 'jukebox'))
B.save(ROOT, 'jukebox')
