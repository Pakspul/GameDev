"""The farm for Unscrew: the pumpkin that wouldn't stop growing. It has burst out of the barn and is wearing the roof for a hat. The tractor
Fazant (pheasant) has to pull it out and is losing, the jury has a tape measure that is far too short, and the animals of the barn have simply
moved in: the pumpkin has a front door, a kitchen and a dormitory. Under the ground the voles have their vegetable market, and right under the
pumpkin the reason why it has to keep growing: they saw their slices from the bottom.

Nothing is static: ground, soil and the vegetable crate it all stands in come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/farm.blend and exports games/unscrew/real/farm.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/farm.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: the hat from its weathercock down to the loft, then the pumpkin's skin in slices, upstairs before downstairs, and who lives
there; the barn's walls and the tractor can go at any time. Then the ground, the soil and the voles.

No deadlocks, because every screw points up, outwards, or down where nothing is below it (only the crate):
  * whatever stands on something hides its anchors: roof > loft > cap > upstairs > downstairs > ground > soil and voles > crate;
  * the skin of the pumpkin points away from its middle, the walls of the barn away from the barn, the wheels of the tractor sideways;
  * everything that stands about has its screws on top.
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
RND = random.Random(41)


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
PI = math.pi
D2R = PI / 180
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, opacity
B = K.Build({
    # the three of them
    'pumpkin': ('#f0851f', 0.55), 'pumpkin_b': ('#d96a14', 0.6), 'flesh': ('#ffc45e', 0.75), 'stem': ('#7f9a3e', 0.8), 'vine': ('#5f8f3a', 0.8), 'leaf': ('#6d9c3f', 0.8),
    'barn': ('#a8392f', 0.85), 'barn_b': ('#8f2d27', 0.85), 'trim': ('#f3ead8', 0.7), 'tiles': ('#b5503a', 0.8), 'tiles_b': ('#9a4030', 0.8), 'ridge': ('#8a3529', 0.8), 'letter': ('#f6e8c8', 0.7),
    'tractor': ('#2f7d4f', 0.4, 0.1), 'tractor_b': ('#c8402e', 0.42, 0.05), 'rim': ('#f0c23c', 0.5), 'seat': ('#3a3234', 0.7),
    # the land
    'grass': ('#8d9850', 0.95), 'grass_b': ('#78843f', 0.95), 'mud': ('#8a6440', 0.95), 'mud_b': ('#73512f', 0.95), 'soil': ('#7d5638', 0.95), 'soil_b': ('#66442b', 0.95), 'soil_c': ('#976c48', 0.95),
    'rock': ('#a59a8c', 0.95), 'rock_b': ('#c0b5a5', 0.95), 'crate': ('#d3a468', 0.85), 'crate_b': ('#b88a50', 0.85), 'water': ('#7fc4d8', 0.1, 0.1, 0.05), 'straw': ('#e9c65e', 0.95), 'straw_b': ('#d3ab46', 0.95),
    'autumn': ('#e58a2a', 0.85), 'autumn_b': ('#d2562a', 0.85), 'autumn_c': ('#f0b83a', 0.85), 'bark': ('#7a5a42', 0.95),
    # things
    'steel': ('#8b9199', 0.45, 0.4), 'black': ('#2b2624', 0.6), 'rubber': ('#34302f', 0.9), 'wood': ('#b98a58', 0.8), 'wood_b': ('#86603c', 0.8), 'paint': ('#fbf5e8', 0.6), 'white': ('#f7f3ea', 0.85), 'gold': ('#e6b04a', 0.35, 0.45),
    'red': ('#d2433a', 0.5), 'pink': ('#f0a3a6', 0.75), 'yellow': ('#f2c53d', 0.5), 'green': ('#4f9a4c', 0.8), 'blue': ('#4a83b8', 0.7), 'teal': ('#3a9a96', 0.75), 'plum': ('#84498a', 0.8), 'copper': ('#c27a45', 0.35, 0.5),
    'lamp': ('#ffd98a', 0.4, 0.0, 1.6), 'glass': ('#cfe6ea', 0.06, 0.1, 0, 0.2), 'carrot': ('#f08a30', 0.7), 'beet': ('#9a2f58', 0.7), 'onion': ('#dca85a', 0.7), 'cream': ('#fbf0da', 0.6), 'brown': ('#7a4e30', 0.8), 'dung': ('#6b4a2c', 0.98), 'leather': ('#8a5a38', 0.7),
    # who is there
    'skin': ('#e8b28c', 0.7), 'skin_b': ('#8a5a3c', 0.7), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85), 'hair_c': ('#c9c6c2', 0.85), 'pale': ('#f2e6cf', 0.8),
    'c_red': ('#c8463f', 0.8), 'c_blue': ('#3a6fae', 0.8), 'c_green': ('#3f8a5a', 0.8), 'c_yellow': ('#eab13e', 0.8), 'navy': ('#2f3a58', 0.85), 'denim': ('#4c6a94', 0.9),
    'wool': ('#f4eee0', 0.95), 'face': ('#4a4040', 0.85), 'piglet': ('#f2ada6', 0.75), 'hen': ('#c97a3c', 0.85), 'cow': ('#f5f0e6', 0.8), 'vole': ('#a07650', 0.9), 'mole': ('#5a5260', 0.9), 'hedgehog': ('#c9a077', 0.85), 'spine': ('#6d5240', 0.9),
    'owl': ('#d9b27c', 0.85), 'swallow': ('#33508a', 0.6), 'duck': ('#ffd43c', 0.45), 'beak': ('#f28a2b', 0.5), 'crow': ('#322f38', 0.7), 'cat': ('#8d8a92', 0.9), 'pheasant': ('#b5622c', 0.6),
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
BZ0, BZ = 0.2, 0.45             # the crate it all stands in
AZ0, GZ = 1.357, 1.66           # the ground: its underside, and what everything stands on
RX0, RX1, RY0, RY1 = -2.75, 1.25, -1.85, 2.2    # the room right under the pumpkin
P = V(-0.75, 0.35, 3.45)        # the middle of the pumpkin
PR, PH, SKIN = 2.05, 1.78, 0.17 # its radius, half its height, and how thick its skin is
F1, F2 = 2.23, 3.64             # its two floors
WX0, WX1, WY0, WY1 = -3.5, 2.05, -0.1, 2.72     # the outside of the barn
S = K.Site(B, GZ, GAP, G)
folk = S.folk


def stand(name, m, x, y, half, h, look, turn=0.0, at=None, **kw):
    return S.stand(name, m, x, y, half, h, look, turn=turn, at=at, **kw)


R.KINDS['vole'] = ('vole', 'small', (0.036, 0.036, 0.032), 'short')

def text(host, m, s, at, d, h, depth=0.012, fat=0.003, spacing=1.05, mc=0.0, curve=2):
    d = Vector(d).normalized()
    fr = facing(at, d)
    if 0.02 < abs(d.z) < 0.98:          # on a slope the lines go up along the slope
        ex = Z.cross(d).normalized()
        fr = K.frame(at, ex, d.cross(ex), d)
    elif abs(d.z) > 0.9:                # and flat they are read from the front
        fr = K.frame(at, X, Y if d.z > 0 else -Y, d)
    return decal(deco(host, m, K.letters(Shape(), s, fr, h, depth, fat, spacing, curve=curve), mc))


def put(host, name, m, c, half, h, look, turn=0.0, mc=0.0, at=None, n=Z, more=(), hide=True):
    """thing() at c on a part."""
    c = Vector(c)
    p, d = K.thing(B, name, m, c + Z * GAP, half, h, look, host if hide else None, turn, mc, at, n, GAP, more)
    return p, d


def into_(fn, fr=None):
    q = Shape()
    if fr is None:
        fn(q)
    else:
        into(q, fn, fr)
    return q


def sit(host, name, m, c, turn, seat, look, coat, k=1.3, mc=0.0, half=(0.2, 0.24), base=None, **kw):
    """Somebody on a seat of his own: a part. seat: how high the hips are. Returns the part, deco() and the frame of the head."""
    lean, nod = kw.get('lean', 0.0), kw.get('nod', 0.0)
    up = Matrix.Translation(V(0, 0, seat)) @ Matrix.Scale(k, 4) @ Matrix.Rotation(-lean * D2R, 4, 'X')
    top = (up @ Matrix.Translation((0, 0, 0.32)) @ Matrix.Rotation(nod * D2R, 4, 'X') @ Matrix.Translation((0, 0, -0.32))) @ V(0, 0.012, 0.492)
    p, d = put(host, name, m, c, (half[0], max(half[1], abs(top.y) + 0.12)), top.z, look, turn, mc, top)
    H = K.human(B, p, at_(Vector(c) + Z * GAP, turn) @ Matrix.Translation(V(0, 0, seat)) @ Matrix.Scale(k, 4), coat, **kw)
    return p, d, H


def on_folk(name, m, fn, k, p):
    q = Shape()
    into(q, fn, Matrix.Scale(k, 4))
    deco(p, m, q)


def asleep(p, k, o=V(0, 0, 0)):
    """The lids of folk()."""
    deco(p, 'skin', Shape().blob(V(-0.03, -0.075, 0.645) * k, (0.018 * k, 0.012 * k, 0.015 * k), seg=7, rings=4).blob(V(0.03, -0.075, 0.645) * k, (0.018 * k, 0.012 * k, 0.015 * k), seg=7, rings=4))


def box_(q, hx, hy, h, m=None):
    """A crate of planks, h high."""
    q.box(V(-hx + 0.015, -hy + 0.015, 0.01), V(hx - 0.015, hy - 0.015, h - 0.005), 0)
    n = max(2, round(h / 0.17))
    for i in range(n):
        q.box(V(-hx, -hy, h * i / n + 0.012), V(hx, hy, h * (i + 1) / n - 0.012 if i < n - 1 else h), 0.006)
    return q


def lighter():
    """Fewer triangles for everything soft: the metaballs have more than anyone can see."""
    n = 0
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or o.name.endswith('_proxy') or not o.active_material or o.active_material.name not in ('wool', 'face', 'cow', 'vole', 'mole', 'piglet', 'hen', 'swallow', 'owl', 'hedgehog', 'paint', 'pumpkin', 'duck', 'shell', 'shell_b', 'gold', 'skin', 'dog', 'pink', 'cricket_b', 'pale', 'black', 'beetle', 'beetle_b', 'hair', 'hair_b', 'hair_c', 'c_blue', 'c_green', 'c_red', 'c_yellow', 'navy', 'denim', 'plum'):
            continue
        soft = sum(1 for p in o.data.polygons if p.use_smooth)
        if o.name.startswith(('coins', 'suds', 'cash')) or soft < 110 or soft < 0.6 * len(o.data.polygons):
            continue
        m = o.modifiers.new('lighter', 'DECIMATE')
        m.ratio = 0.7 if o.active_material.name in ('skin', 'dog', 'navy', 'denim', 'plum') or o.active_material.name[:2] == 'c_' else 0.52 if soft > 400 else 0.62
        n += 1
    return n


# ===================================================================== the pumpkin's shape =====================================================================
def skin_at(a, b, d=0.0, rib=True):
    """A point of the pumpkin: a degrees round it (-90 is the front), b degrees up, d under its skin."""
    t, u = a * D2R, b * D2R
    k = (0.925 + 0.075 * abs(math.sin(8 * t)) ** 0.6) if rib else 1.0
    r = PR * max(0.0, math.cos(u)) ** 0.75 * k - d * max(0.0, math.cos(u)) ** 0.4
    z = PH * math.sin(u) - d * math.sin(u)
    return P + V(math.cos(t) * r, math.sin(t) * r, z)


def skin_n(a, b):
    e = 0.5
    u, v = skin_at(a + e, b, 0, False) - skin_at(a - e, b, 0, False), skin_at(a, b + e, 0, False) - skin_at(a, b - e, 0, False)
    return u.cross(v).normalized()


def on_skin(a, b, d=0.0):
    """A frame on the pumpkin: x to the right as you look at it, y out of the wall reversed, z up along the skin."""
    n = skin_n(a, b)
    ex = V(-math.sin(a * D2R), math.cos(a * D2R), 0)
    return K.frame(skin_at(a, b, 0, False) + n * d, ex, -n, ex.cross(-n))


def disc_half(s, r, z0, z1, n=22):
    """Half a round floor, left (s = -1) or right of the middle of the pumpkin."""
    def pts(n):
        A = K.span(-90, 90, n)
        return [V(P.x + s * (G + r * math.cos(t * D2R)), P.y + r * math.sin(t * D2R), z0) for t in A]
    f = Fine()
    q = pts(6)
    f.px.prism(q if s > 0 else q[::-1], Z * (z1 - z0))
    f.look(lambda k: k.prism(pts(n) if s > 0 else pts(n)[::-1], Z * (z1 - z0)))
    return f


# ===================================================================== who lives here =====================================================================
def sheep(d, fr, legs=True, shut=False, stretch=False):
    """A sheep looking to -y, 0.62 high."""
    I = lambda fn: (lambda q: into(q, fn, fr))
    r = random.Random(6)
    d('wool', I(lambda s: s.blob(V(0, 0.06, 0.3), (0.16, 0.24, 0.155), seg=12, rings=8) and [s.blob(V(0.155 * math.cos(a) * math.cos(b), 0.06 + 0.23 * math.sin(b), 0.3 + 0.15 * math.sin(a) * math.cos(b)), (0.066,) * 3, seg=7, rings=5) for a, b in ((i * 2.4, -1.2 + 2.4 * (i + 0.5) / 24) for i in range(24))] and s.blob(V(0, -0.2, 0.53), (0.066, 0.06, 0.045), seg=8, rings=6)))
    d('face', I(lambda s: s.blob(V(0, -0.25, 0.44), (0.066, 0.075, 0.09), seg=12, rings=8) and [s.blob(V(e * 0.09, -0.22, 0.48), (0.045, 0.02, 0.02), seg=7, rings=5) for e in (-1, 1)] and ([s.tube([V(a * 0.08, b, 0.22), V(a * 0.085, b + (0.14 if b > 0 else -0.14) * stretch, 0.02 + 0.1 * stretch)], [0.03, 0.024], seg=6) for a in (-1, 1) for b in (-0.06, 0.19)] if legs else True)))
    d('white', I(lambda s: [s.blob(V(e * 0.033, -0.312, 0.465), (0.02, 0.013, 0.004 if shut else 0.02), seg=7, rings=5) for e in (-1, 1)]))
    if not shut:
        d('black', I(lambda s: [s.blob(V(e * 0.032, -0.3245, 0.463), (0.008, 0.005, 0.009), seg=5, rings=4) for e in (-1, 1)]))


def hen(d, fr, m='hen', sit=False):
    """A hen looking to -y, 0.34 high."""
    I = lambda fn: (lambda q: into(q, fn, fr))
    z = -0.06 if sit else 0.0
    d(m, I(lambda s: K.blend(s, [(V(0, 0.02, 0.15 + z), (0.085, 0.115, 0.08)), (V(0, -0.075, 0.25 + z), (0.045, 0.045, 0.07)), (V(0, 0.13, 0.22 + z), (0.035, 0.05, 0.07))], 0.03)))
    d('red', I(lambda s: [s.blob(V(0, -0.105 + 0.03 * i, 0.325 + z - 0.004 * abs(i - 1)), (0.011, 0.018, 0.022), seg=6, rings=4) for i in range(3)] and s.blob(V(0, -0.12, 0.225 + z), (0.012, 0.012, 0.022), seg=6, rings=4)))
    d('beak', I(lambda s: s.cyl(V(0, -0.135, 0.268 + z), 0.018, 0.045, axis=-Y, r2=0.002, seg=6) and (sit or [s.tube([V(e * 0.035, 0.02, 0.08), V(e * 0.035, 0.01, 0.01), V(e * 0.035, -0.04, 0.006)], [0.009] * 3, seg=4) for e in (-1, 1)])))
    d('black', I(lambda s: [s.blob(V(e * 0.034, -0.103, 0.283 + z), (0.008,) * 3, seg=5, rings=4) for e in (-1, 1)]))


def goat(d, fr, k=1.0):
    """The goat from the shunter at the station: a day off, and as hungry as ever."""
    I = lambda fn: (lambda q: into(q, fn, fr))
    d('paint', I(lambda s: K.blend(s, [(V(0, 0.03, 0.22), (0.075, 0.16, 0.08)), (V(0, -0.14, 0.33), (0.045, 0.06, 0.07)), (V(0, -0.21, 0.38), (0.04, 0.07, 0.04))] + [(V(a, b, 0.09), (0.026, 0.028, 0.11)) for a in (-0.045, 0.045) for b in (-0.08, 0.13)], 0.03)))
    d('hair_c', I(lambda q: [q.tube([V(s * 0.02, -0.17, 0.42), V(s * 0.035, -0.13, 0.49), V(s * 0.05, -0.06, 0.51)], [0.014, 0.011, 0.003], seg=6) for s in (-1, 1)] and q.tube([V(0, -0.23, 0.35), V(0, -0.235, 0.26)], [0.02, 0.003], seg=6).blob(V(0, 0.18, 0.27), (0.02, 0.035, 0.025), seg=7, rings=5)))
    d('black', I(lambda q: [q.blob(V(s * 0.036, -0.215, 0.4), (0.008, 0.01, 0.01), seg=6, rings=4) for s in (-1, 1)] and [q.cyl(V(a, b, 0.012), 0.026, 0.026, seg=8) for a in (-0.045, 0.045) for b in (-0.08, 0.13)]))
    d('c_blue', I(lambda q: q.cyl(V(0, -0.19, 0.44), 0.05, 0.035, seg=14).blob(V(0, -0.24, 0.425), (0.045, 0.035, 0.007), seg=10, rings=5)))


# ===================================================================== the ground =====================================================================
SOIL = {}
FL = {}
BXS = (X0, -1.6, 1.6, X1)


def foundation():
    """An auction crate: the whole farm stands in it, ready to go."""
    for i, (p, a, b, c, d) in enumerate(S.slabs('crate', [(-YY, 0.0, BXS), (0.0, YY, BXS)], BZ0, BZ, 'crate', 0.012, 0.6)):
        xm, ym = (a + b) / 2, (c + d) / 2
        for u, v, mc in ((-0.8, -0.95, 0), (0.8, 0.95, 0), (0.0, 0.0, 0.5)):
            scr(p, V(xm + u, ym + v, BZ0), -Z, not mc, mc)
        q, w = Shape(), Shape()
        for k in range(9):              # the planks, from below
            y = c + (d - c) * k / 9
            q.box(V(a + 0.012, y - 0.008, BZ0 - 0.003), V(b - 0.012, y + 0.008, BZ0 + 0.01), 0)
        decal(deco(p, 'crate_b', q))
        for x in (xm - 1.25, xm + 1.25):
            w.box(V(x - 0.09, c + 0.1, 0.1), V(x + 0.09, d - 0.1, BZ0 + 0.02), 0.012)
            for y in (c + 0.35, d - 0.35):
                w.box(V(x - 0.13, y - 0.13, 0.0), V(x + 0.13, y + 0.13, 0.12), 0.015)
        deco(p, 'crate_b', w)
        for y, n in ((c, -Y), (d, Y)):  # and its sides
            if abs(y) > 1:
                text(p, 'black', ('VEILING', 'DIT IS BOVEN', 'FAZANT 7')[i % 3], V(xm, y, (BZ0 + BZ) / 2), n, 0.1, 0.004, 0.003, 1.15)
        text(p, 'black', ('POMPOEN', '1 STUK', 'NIET KANTELEN')[(i + (i > 2)) % 3], V(xm, ym + 0.45, BZ0 - 0.003), -Z, 0.17, 0.004, 0.003, 1.1)
    for i, (x0, x1, y0, y1) in enumerate(((RX0, -1.6, RY0, 0.0), (-1.6, RX1, RY0, 0.0), (RX0, -1.6, 0.0, RY1), (-1.6, RX1, 0.0, RY1))):
        q = Shape()                     # sawdust on the floor of the room under the pumpkin
        r = random.Random(i)
        for _ in range(26):
            x, y = r.uniform(x0 + 0.1, x1 - 0.1), r.uniform(y0 + 0.1, y1 - 0.1)
            q.cyl(V(x, y, BZ + 0.002), r.uniform(0.03, 0.09), 0.006, seg=7)
        decal(deco(S.at((x0 + x1) / 2, (y0 + y1) / 2, 'crate'), 'flesh', q))


def soils():
    zt, zb = AZ0 - GAP, BZ + GAP
    # in front: the market hall under two arches, and somebody who is hit by all of the tractor
    for i, (a, b) in enumerate(((X0, -1.6 - G), (-1.6 + G, 1.6 - G), (1.6 + G, X1))):
        c, d = -YY, RY0 - G
        f = Fine()
        u0, u1 = ((0.25, 2.95), (0.15, 2.9), (0.75, 2.25))[i]
        K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 0, zb, zt, u0, u1, 0.6, 1.27, 0.8, step=0.055, even=True)
        p = SOIL['front', i] = part('soil', 'soil', f)
        K.soil_face(B, p, V(a, c, 0), X, b - a, -Y, BZ, zt, RND, lambda u, z: u0 - 0.12 < u < u1 + 0.12)  # noqa: B023
        if i != 1:
            x, n = (a, -X) if i == 0 else (b, X)
            K.soil_face(B, p, V(a, d, 0) if i == 0 else V(b, c, 0), -Y if i == 0 else Y, d - c, n, BZ, zt, RND)
            scr(p, V(x, -2.3, 0.9), n, True)
            scr(p, V(x, -3.1, 0.9), n, False, 0.3)
        anchor(p, V((a + b) / 2, -2.35, zt), Z)
        anchor(p, V((a + b) / 2 + 0.9, -2.35, zt), Z, 0.3)
        anchor(S.at((a + b) / 2 - 0.6, -2.3, 'crate'), V((a + b) / 2 - 0.6, -2.3, BZ), Z)
        decal(deco(p, 'soil_b', sb(Shape(), a + 0.01, b - 0.01, d - 0.004, d + 0.006, BZ + 0.02, zt - 0.01)))
    # left and right: a mole whose pond leaks, and somebody who has gone to bed until April
    for nm, a, b, u in (('left', X0, RX0 - G, (3.4, 4.7)), ('right', RX1 + G, X1, (0.7, 2.1))):
        c, d = RY0 + G, YY
        f = Fine()
        if nm == 'right':
            K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 1, zb, zt, u[0], u[1], 0.6, 1.27, 0.8, step=0.055, even=True)
            p = part('soil', 'soil', f)
            K.soil_face(B, p, V(b, c, 0), Y, d - c, X, BZ, zt, RND, lambda v, z: 0.5 < v < 2.3)
            scr(p, V(b, 1.4, 0.9), X, True)
            scr(p, V(b, 2.9, 0.9), X, False, 0.3)
        else:
            K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], 3, zb, zt, u[0], u[1], 0.6, 1.27, 0.8, step=0.055, even=True)
            p = part('soil', 'soil', f)
            K.soil_face(B, p, V(a, d, 0), -Y, d - c, -X, BZ, zt, RND, lambda v, z: 3.2 < v < 4.9)
            scr(p, V(a, 1.2, 0.9), -X, True)
            scr(p, V(a, 2.7, 0.9), -X, False, 0.3)
        SOIL[nm] = p
        K.soil_face(B, p, V(b, d, 0), -X, b - a, Y, BZ, zt, RND)
        scr(p, V((a + b) / 2, d, 0.9), Y, True)
        x = (a + b) / 2
        anchor(p, V(x, 2.4, zt), Z)
        anchor(S.at(x, 2.0, 'crate'), V(x, 2.0, BZ), Z)
        x = b if nm == 'left' else a
        decal(deco(p, 'soil_b', sb(Shape(), x - 0.008, x + 0.008, RY0 + 0.01, RY1, BZ + 0.02, zt - 0.01)))
    a, b, c, d = RX0 + G, RX1 - G, RY1, YY
    p = SOIL['back'] = part('soil', 'soil', bx(a, b, c, d, zb, zt), bev=0.02)
    K.soil_face(B, p, V(b, d, 0), -X, b - a, Y, BZ, zt, RND)
    scr(p, V(-1.9, d, 0.75), Y, True)
    scr(p, V(0.4, d, 0.75), Y, False, 0.35)
    anchor(p, V(-1.4, 2.9, zt), Z)
    anchor(S.at(-0.3, 2.9, 'crate'), V(-0.3, 2.9, BZ), Z)
    decal(deco(p, 'soil_b', sb(Shape(), a, b, c - 0.008, c + 0.004, BZ + 0.02, zt - 0.01)))
    # what grows down there, on the back and the left: carrots, beets, potatoes
    r = random.Random(2)
    for (o, ex, n, h, ln) in ((V(X1, YY, 0), -X, Y, None, 9.4), (V(X0, YY, 0), -Y, -X, SOIL['left'], 1.5)):
        for k in range(int(ln / 0.42)):
            u = 0.3 + 0.42 * k
            c = o + ex * u
            host = h or (SOIL['right'] if c.x > RX1 else SOIL['back'] if c.x > RX0 else SOIL['left'])
            if min((abs(c.x - x) for x in (RX0, RX1))) < 0.12:
                continue
            kind = r.randrange(3)
            z = zt - 0.02
            q = Shape()
            if kind == 0:
                q.cyl(c + V(0, 0, z - 0.12) - Z * 0, 0.045, 0.24, axis=-Z, r2=0.006, seg=8)
                deco(host, 'carrot', q)
            elif kind == 1:
                q.blob(c + Z * (z - 0.08), (0.07, 0.07, 0.07), seg=10, rings=7).cyl(c + Z * (z - 0.19), 0.02, 0.1, axis=-Z, r2=0.002, seg=5)
                deco(host, 'beet', q)
            else:
                for _ in range(2):
                    q.blob(c + ex * r.uniform(-0.09, 0.09) + Z * (z - r.uniform(0.06, 0.2)), (0.06, 0.05, 0.045), seg=8, rings=6)
                deco(host, 'onion', q)


def ground():
    zm = (AZ0 + GZ) / 2
    rows = [(-YY, -1.7, (X0, -1.7, 1.55, X1)), (-1.7, 0.95, (X0, -2.5, 1.0, X1)), (0.95, YY, (X0, -0.75, X1))]
    r = random.Random(21)
    for i, (p, a, b, c, d) in enumerate(S.slabs('ground', rows, AZ0, GZ, 'grass', step=0.4)):
        xm, ym = (a + b) / 2, (c + d) / 2
        if i < 3:
            scr(p, V(xm - 0.6, c, zm), -Y, True)
            scr(p, V(xm + 0.6, c, zm), -Y, False, 0.3)
        if a == X0:
            scr(p, V(a, ym + (0.5 if i == 3 else 0.2), zm), -X, i in (3, 6), 0 if i in (3, 6) else 0.4)
        if b == X1:
            scr(p, V(b, ym - 0.1, zm), X, i in (5, 7), 0 if i in (5, 7) else 0.4)
        if i > 5:
            scr(p, V(xm - 0.8, d, zm), Y, True)
            scr(p, V(xm + 0.9, d, zm), Y, False, 0.35)
        q = Shape()                     # the earth under the sods
        for x0, x1, y0, y1, on in ((a, b, c - 0.004, c + 0.01, c == -YY), (a, b, d - 0.01, d + 0.004, d == YY), (a - 0.004, a + 0.01, c, d, a == X0), (b - 0.01, b + 0.004, c, d, b == X1)):
            if on:
                sb(q, x0, x1, y0, y1, AZ0, GZ - 0.1)
        decal(deco(p, 'mud', q))
        t = [Shape(), Shape()]          # tussocks and fallen leaves
        spots = []
        for _ in range(26):
            x, y = r.uniform(a + 0.08, b - 0.08), r.uniform(c + 0.08, d - 0.08)
            if (x - P.x) ** 2 + (y - P.y) ** 2 < 1.9 ** 2 or (WX0 - 0.1 < x < WX1 + 0.1 and WY0 - 0.1 < y < WY1 + 0.1):
                continue
            spots.append(V(x, y, GZ - 0.004))
        if spots:
            K.tufts(t[0], spots, r, h=(0.05, 0.12), blades=4)
            deco(p, 'grass_b', t[0])
        for m in ('autumn', 'autumn_c'):
            q = Shape()
            for _ in range(16 if b > 1.6 else 6):
                x, y, u = r.uniform(a + 0.05, b - 0.05), r.uniform(c + 0.05, d - 0.05), r.uniform(0, 6.3)
                if (x - P.x) ** 2 + (y - P.y) ** 2 < 1.7 ** 2:
                    continue
                K.leaf(q, V(x, y, GZ + 0.006), V(math.cos(u), math.sin(u), 0.1) * 0.05, V(-math.sin(u), math.cos(u), 0) * 0.03, 0.01)
            decal(deco(p, m, q))
    # a track of mud from the barn to the tractor
    for k, (x, y, s) in enumerate(((2.35, -1.95, 0.5), (3.1, -1.95, 0.4), (2.3, -2.85, 0.42), (3.0, -2.9, 0.36), (1.9, -2.4, 0.5), (0.8, -2.2, 0.35))):
        q = Shape().cyl(V(x, y, GZ + 0.001), s, 0.008, seg=18)
        for v in q.bm.verts:
            u = math.atan2(v.co.y - y, v.co.x - x)
            v.co.x += 0.12 * math.sin(3 * u + k) * (v.co.x - x)
            v.co.y -= 0.35 * (v.co.y - y)
        h = S.at(x, y)
        lo, hi = next((x0, x1) for (x0, x1, y0, y1), o in S.layers['ground'].items() if o is h)
        for v in q.bm.verts:
            v.co.x = min(max(v.co.x, lo + 0.02), hi - 0.02)
            v.co.y = min(v.co.y, -1.72)
        decal(deco(h, 'mud', q))


# ===================================================================== the pumpkin =====================================================================
def pumpkin():
    # what it stands on
    prof = [(1.02, 0), (1.25, 0.1), (1.38, 0.24), (1.42, F1 - 0.14 - GAP - GZ - GAP)]
    for s in (-1, 1):
        f = Fine()
        A0, A1 = (-89.7, 89.7) if s > 0 else (90.3, 269.7)

        def half(q, n):
            A = K.span(A0, A1, n)  # noqa: B023
            loop = [(0.0, 0.0)] + prof + [(0.0, prof[-1][1])]
            K.loft(q, [[V(P.x + s * G + math.cos(t * D2R) * r * (1 if n < 12 else 0.93 + 0.07 * abs(math.sin(8 * t * D2R)) ** 0.6), P.y + math.sin(t * D2R) * r * (1 if n < 12 else 0.93 + 0.07 * abs(math.sin(8 * t * D2R)) ** 0.6), GZ + GAP + z) for r, z in loop] for t in A], True)  # noqa: B023
        f.px.prism([V(P.x + s * G + (1.36 * math.cos(t * D2R)), P.y + 1.36 * math.sin(t * D2R), GZ + GAP) for t in K.span(A0, A1, 6)], Z * prof[-1][1])
        f.look(lambda q: half(q, 24))
        p = part('pumpkin_base', 'pumpkin_b', f)
        FL['base', s] = p
        for y in (0.0, 0.95):
            anchor(S.at(P.x + s * 0.6, y), V(P.x + s * 0.6, y, GZ), Z, 0 if y else 0.3)
        zt = GZ + GAP + prof[-1][1]
        anchor(p, V(P.x + s * 0.55, P.y - 0.2, zt), Z)
        # downstairs
        p = FL['down', s] = part('kitchen_floor', 'wood', disc_half(s, 1.24, F1 - 0.14, F1), bev=0.006, seg=1)
        q = Shape()
        for k in range(1, 9):
            y = P.y - 1.24 + 2.48 * k / 9
            w = math.sqrt(1.24 ** 2 - (y - P.y) ** 2) - 0.02
            sb(q, *sorted((P.x + s * 0.01, P.x + s * w)), y - 0.004, y + 0.004, F1 - 0.002, F1 + 0.002)
        decal(deco(p, 'wood_b', q))
        # upstairs
        p = FL['up', s] = part('dormitory_floor', 'wood', disc_half(s, 1.66, F2 - 0.14, F2), bev=0.006, seg=1)
        q = Shape()
        for k in range(1, 12):
            y = P.y - 1.66 + 3.32 * k / 12
            w = math.sqrt(1.66 ** 2 - (y - P.y) ** 2) - 0.02
            sb(q, *sorted((P.x + s * 0.01, P.x + s * w)), y - 0.004, y + 0.004, F2 - 0.002, F2 + 0.002)
        decal(deco(p, 'wood_b', q))
        q = Shape()
        for y in (-0.8, 0.0, 0.8):
            sb(q, *sorted((P.x + s * 0.02, P.x + s * 1.3)), P.y + y - 0.045, P.y + y + 0.045, F2 - 0.2, F2 - 0.13)
        deco(p, 'wood_b', q)
        # a post on either side
        for u, v in ((0.92, 0.42),):
            x, y = P.x + s * u, P.y + v * s
            t = FL['post', s] = part('post', 'wood_b', bx(x - 0.165, x + 0.165, y - 0.165, y + 0.165, F1 + GAP, F2 - 0.14 - GAP), bev=0.02)
            anchor(FL['down', s], V(x, y, F1), Z)
            anchor(t, V(x, y, F2 - 0.14 - GAP), Z)
            deco(t, 'gold', into_(lambda q: q.box(V(x - 0.172, y - 0.172, 3.18), V(x + 0.172, y + 0.172, 3.22), 0.004)))
    # its skin, in sixteen slices
    for k in range(8):
        a0, a1 = -112.5 + 45 * k + 0.18, -67.5 + 45 * k - 0.18
        for j, (b0, b1) in enumerate(((-49.5, -0.25), (0.25, 49.5))):
            f = Fine()
            f.look(lambda q: K.shell(q, lambda a, b: skin_at(a, b), lambda a, b: skin_at(a, b, SKIN), (a0, a1), (b0, b1), (12, 9)))
            K.shell(f.px, lambda a, b: skin_at(a, b), lambda a, b: skin_at(a, b, SKIN), (a0, a1), (b0, b1), (4, 4))
            p = part('slice', 'pumpkin', f)
            FL['skin', k, j] = p
            q = Shape()                 # the flesh on the inside
            K.shell(q, lambda a, b: skin_at(a, b, SKIN - 0.004), lambda a, b: skin_at(a, b, SKIN + 0.004), (a0 + 0.3, a1 - 0.3), (b0 + 0.4, b1 - 0.4), (8, 6))
            decal(deco(p, 'flesh', q))
            pa, pb = a0 + (a1 - a0) * 0.25, a0 + (a1 - a0) * 0.75
            bm, bh = (b0 + b1) / 2, b0 + (b1 - b0) * 0.75
            if j == 0 and k == 0:       # over the front door
                scr(p, skin_at(pa, bh), skin_n(pa, bh), True)
                scr(p, skin_at(pb, bh), skin_n(pb, bh), False, 0.3)
            else:
                lo = b0 + (b1 - b0) * 0.25
                u, v = (bh, bm) if j == 0 else (bm, lo)
                scr(p, skin_at(pa, u), skin_n(pa, u), True)
                if (k, j) != (1, 0):        # that's where the hook is
                    scr(p, skin_at(pb, v), skin_n(pb, v), False, 0.15 + 0.1 * (k % 3))
    # the front door
    p = FL['skin', 0, 0]
    fr = on_skin(-90, -27)
    I = lambda m, fn: deco(p, m, into_(fn, fr))
    I('trim', lambda q: q.box(V(-0.36, -0.05, -0.5), V(-0.27, 0.16, 0.44), 0.01).box(V(0.27, -0.05, -0.5), V(0.36, 0.16, 0.44), 0.01).box(V(-0.36, -0.05, 0.4), V(0.36, 0.16, 0.5), 0.01))
    I('barn', lambda q: q.box(V(-0.27, -0.015, -0.5), V(0.27, 0.16, 0.4), 0.004))
    I('trim', lambda q: K.bar(q, V(-0.24, -0.025, -0.45), V(0.24, -0.025, 0.02), 0.05, 0.02, side=Z) or q.box(V(-0.27, -0.035, 0.03), V(0.27, -0.01, 0.08), 0.003))
    I('lamp', lambda q: q.box(V(-0.17, -0.024, 0.13), V(0.17, 0.0, 0.33), 0.004))
    I('black', lambda q: q.box(V(-0.008, -0.03, 0.13), V(0.008, -0.01, 0.33), 0) and q.box(V(-0.17, -0.03, 0.222), V(0.17, -0.01, 0.238), 0))
    I('gold', lambda q: q.blob(V(0.2, -0.045, -0.03), (0.026,) * 3, seg=8, rings=6).box(V(-0.12, -0.035, -0.14), V(0.06, -0.01, -0.09), 0.003))
    n = skin_n(-90, -27)
    I('trim', lambda q: q.cyl(V(-0.52, -0.01, 0.12), 0.13, 0.16, axis=Y, seg=20))
    text(p, 'black', '7', fr @ V(-0.52, -0.091, 0.12), n, 0.16, 0.012, 0.006)
    # lit windows, with who is at home
    for k, j, b, sz, who in ((7, 1, 13, 0.21, 'sheep'), (1, 1, 13, 0.21, None), (6, 1, 13, 0.19, 'hen'), (2, 1, 13, 0.19, None), (4, 1, 13, 0.2, 'sheep'), (1, 0, -22, 0.17, 'pig')):
        p = FL['skin', k, j]
        a = -90 + 45 * k
        fr = on_skin(a, b)
        I = lambda m, fn: deco(p, m, into_(fn, fr))  # noqa: B023
        I('trim', lambda q: K.hoop(q, [(sz - 0.02, -0.12), (sz + 0.055, -0.12), (sz + 0.055, 0.035), (sz - 0.02, 0.035)], V(0, 0, 0), -Y, seg=22))
        I('lamp', lambda q: q.cyl(V(0, 0.03, 0), sz, 0.03, axis=Y, seg=22))
        if who:
            I('face' if who == 'sheep' else 'brown', lambda q: q.blob(V(0.02, 0.0, -0.06), (0.06, 0.02, 0.075), seg=10, rings=7) and [q.blob(V(0.02 + e * 0.08, 0.0, 0.0 if who == 'sheep' else 0.03), (0.035, 0.012, 0.018), seg=7, rings=4) for e in (-1, 1)] and q.box(V(-0.09, -0.004, -sz + 0.02), V(0.13, 0.015, -0.12), 0))
        I('trim', lambda q: q.box(V(-0.012, -0.02, -sz), V(0.012, 0.01, sz), 0).box(V(-sz, -0.02, -0.012), V(sz, 0.01, 0.012), 0))
    # the step in front of the door
    y = P.y - 1.46
    p, d = stand('doorstep', 'rock', P.x, y - 0.16, (0.4, 0.23), 0.3, lambda q: q.box(V(-0.4, -0.02, 0), V(0.4, 0.23, 0.3), 0.02).box(V(-0.4, -0.24, 0), V(0.4, 0.05, 0.15), 0.02), at=(0.27, 0.1, 0.3))
    d('c_green', lambda q: q.box(V(-0.2, 0.0, 0.3), V(0.16, 0.2, 0.312), 0.003))
    text(p, 'paint', 'WELKOM', V(P.x - 0.02, y - 0.16 + 0.1, GZ + GAP + 0.314), Z, 0.05, 0.006, 0.002)
    # clogs and a boot, small sizes
    d('yellow', lambda q: [q.blob(V(-0.3 + 0.09 * e, -0.12, 0.185), (0.034, 0.075, 0.035), seg=9, rings=6) for e in (0, 1)] and [q.cyl(V(-0.3 + 0.09 * e, -0.19, 0.2), 0.015, 0.05, axis=V(0, -1, 0.6), r2=0.003, seg=6) for e in (0, 1)])


# ===================================================================== the hat =====================================================================
TILT = Matrix.Translation(P + V(0, 0, 1.75)) @ Matrix.Rotation(-7 * D2R, 4, 'Y') @ Matrix.Rotation(3 * D2R, 4, 'X') @ Matrix.Rotation(4 * D2R, 4, 'Z') @ Matrix.Translation(-(P + V(0, 0, 1.75)))
HZ0, HZ1, HL, HW = 5.0, 6.62, 1.9, 1.82       # the eaves, the ridge, half the length and half the width
LZ = 5.42                       # the loft's floor: its top


def slope(s, u, v, d=0.0):
    """A point on the roof: s = -1 the front, u along x, v from the ridge (0) to the eaves (1), d above it."""
    n = V(0, s * (HZ1 - HZ0), HW).normalized()
    return V(P.x + u, P.y + s * HW * v, HZ1 + (HZ0 - HZ1) * v) + n * d


def hat():
    before = set(bpy.context.scene.objects)
    # the top of the pumpkin, under its hat
    f = Fine()
    prof = [(0.0, 0.0), (1.28, 0.0), (1.46, 0.03), (1.36, 0.22), (1.1, 0.36), (0.7, LZ - 0.14 - GAP - 4.84), (0.0, LZ - 0.14 - GAP - 4.84)]
    f.px.cyl(V(P.x, P.y, (4.84 + LZ - 0.14 - GAP) / 2), 1.3, LZ - 0.14 - GAP - 4.84, seg=16)

    def cap(q):
        A = K.span(0, 360, 48)
        k = lambda t: 0.93 + 0.07 * abs(math.sin(8 * t * D2R)) ** 0.6
        rows = [[V(P.x + math.cos(t * D2R) * r * k(t), P.y + math.sin(t * D2R) * r * k(t), 4.84 + z) for t in A[:-1]] for r, z in prof[1:-1]]
        K.loft(q, rows, True)
    f.look(cap)
    p = FL['cap'] = part('cap', 'pumpkin', f)
    zc = LZ - 0.14 - GAP
    for x in (-0.55, 0.55):
        anchor(p, V(P.x + x, P.y + 0.1, zc), Z, 0 if x < 0 else 0.2)
    deco(p, 'flesh', into_(lambda q: [q.tube([V(P.x + math.cos(t) * r, P.y + math.sin(t) * r, 4.86), V(P.x + math.cos(t) * r, P.y + math.sin(t) * r, 4.6 + 0.1 * math.sin(3 * t))], [0.012, 0.007], seg=4) for t, r in ((k * 2.4, 0.3 + 0.055 * k) for k in range(12))]))
    deco(p, 'cream', into_(lambda q: [q.blob(V(P.x + math.cos(t) * r, P.y + math.sin(t) * r, 4.57 + 0.1 * math.sin(3 * t)), (0.04, 0.018, 0.06), seg=7, rings=5) for t, r in ((k * 2.4, 0.3 + 0.055 * k) for k in range(12))]))
    # the loft
    for s in (-1, 1):
        a, b = sorted((P.x + s * G, P.x + s * (HL - 0.2)))
        w = 1.02
        p = FL['loft', s] = part('loft_floor', 'wood', bx(a, b, P.y - w, P.y + w, LZ - 0.14, LZ, step=0.5), bev=0.006, seg=1)
        q = Shape()
        K.joints(q, a, b, P.y - w, P.y + w, LZ, 1.3, 0.19, 0.005, True)
        decal(deco(p, 'wood_b', q))
    # four pieces of roof, with the name of the farm in the tiles
    nrm = lambda s: V(0, s * (HZ1 - HZ0), HW).normalized()
    ln = math.hypot(HZ1 - HZ0, HW)
    for s in (-1, 1):
        for e in (-1, 1):
            u0, u1 = sorted((e * G, e * (HL + 0.16)))
            f = Fine()
            pts = [slope(s, u, v, d) for u in (u0, u1) for v, d in ((0.0, 0), (1.06, 0), (1.06, -0.14), (0.0, -0.14))]

            def slab(q):
                K.loft(q, [pts[:4], pts[4:]], False)  # noqa: B023
            f.px.prism([slope(s, u0, v, d) for v, d in ((0.0, 0), (1.06, 0), (1.06, -0.14), (0.0, -0.14))], X * (u1 - u0))
            f.look(lambda q: q.prism([slope(s, u0, v, d) for v, d in ((0.0, 0), (1.06, 0), (1.06, -0.14), (0.0, -0.14))], X * (u1 - u0)))  # noqa: B023
            p = part('roof', 'ridge', f)
            FL['roof', s, e] = p
            tl = [Shape(), Shape()]
            r = random.Random(5 + s + 3 * e)
            rows, cols = 11, 9
            word = {(-1, -1): 'NOOIT', (-1, 1): 'GEDACHT'}.get((s, e))
            for i in range(rows):
                v0, v1 = 0.05 + 1.02 * i / rows, 0.05 + 1.02 * (i + 1) / rows
                for j in range(cols):
                    a, b = u0 + (u1 - u0) * j / cols, u0 + (u1 - u0) * (j + 1) / cols
                    if s > 0 and e > 0 and i in (4, 5) and j in (3, 4):     # two tiles short
                        continue
                    t = tl[r.random() < 0.2]
                    g = 0.007
                    lo, hi = 0.034, 0.016
                    c = [slope(s, a + g, v0, hi), slope(s, b - g, v0, hi), slope(s, b - g, v1 + 0.012, lo), slope(s, a + g, v1 + 0.012, lo), slope(s, a + g, v1 + 0.012, 0.0), slope(s, b - g, v1 + 0.012, 0.0)]
                    m = [c[0].lerp(c[1], 0.45) + nrm(s) * 0.016, c[3].lerp(c[2], 0.45) + nrm(s) * 0.016]
                    R.quad(t, [c[0], m[0], m[1], c[3]], nrm(s))
                    R.quad(t, [m[0], c[1], c[2], m[1]], nrm(s))
                    R.quad(t, [c[3], m[1], c[2], c[5], c[4]], V(0, s, -0.2))
            for m, t in zip(('tiles', 'tiles_b'), tl):
                deco(p, m, t)
            if word:
                um = (u0 + u1) / 2
                ctr = slope(s, um - 0.06 * e, 0.56, 0.06)
                text(p, 'letter', word, ctr, nrm(s), 0.25, 0.03, 0.01, 1.1, curve=3)
            q = Shape()                 # rafters on the inside
            for u in (0.25, 0.85, 1.45):
                K.bar(q, slope(s, e * u, 0.08, -0.17), slope(s, e * u, 1.0, -0.17), 0.07, 0.07, side=X)
            deco(p, 'wood_b', q)
            for v, u, mc in ((0.87, 1.55, 0), (0.16, 1.6, 0.2)):
                scr(p, slope(s, e * u, v, 0.0), nrm(s), not mc, mc)
                q = Shape().cyl(slope(s, e * u, v, 0.02), 0.13, 0.04, axis=nrm(s), seg=14)
    # the ridge
    p = part('ridge', 'ridge', solid(V(P.x - HL - 0.2, P.y - 0.16, HZ1 + 0.0), V(P.x + HL + 0.2, P.y + 0.16, HZ1 + 0.17), lambda q: [q.cyl(V(P.x - HL - 0.2 + (2 * HL + 0.4) * (i + 0.5) / 9, P.y, HZ1 - 0.0), 0.15, (2 * HL + 0.4) / 9 - 0.012, axis=X, seg=14, r2=0.165) for i in range(9)]))
    FL['ridge'] = p
    for x in (-1.75, 0.95):
        scr(p, V(P.x + x, P.y, HZ1 + 0.165), Z, x < 0, 0 if x < 0 else 0.25)
    # the gables
    for e in (-1, 1):
        x = P.x + e * (HL - 0.06)
        a, b = sorted((x, x + e * 0.13))
        tri = [(P.y - HW * 0.8, HZ0 + 0.17), (P.y + HW * 0.8, HZ0 + 0.17), (P.y + 0.06, HZ1 - 0.22), (P.y - 0.06, HZ1 - 0.22)]
        f = Fine()
        f.px.prism([V(a, y, z) for y, z in tri], X * 0.13)
        f.look(lambda q: q.prism([V(a, y, z) for y, z in tri], X * 0.13))
        p = part('gable', 'barn', f, bev=0.006, seg=1)
        FL['gable', e] = p
        xo = x + e * 0.13
        q = Shape()
        for k in range(1, 13):
            y = P.y - HW * 0.8 + HW * 1.6 * k / 13
            zt = HZ1 - 0.24 - abs(y - P.y) * (HZ1 - HZ0 - 0.39) / (HW * 0.8)
            sb(q, *sorted((xo - e * 0.002, xo + e * 0.003)), y - 0.006, y + 0.006, HZ0 + 0.18, max(HZ0 + 0.2, zt))
        decal(deco(p, 'barn_b', q))
        q = Shape()                     # the hatch for the hay
        z = LZ + 0.02
        q.box(V(min(xo - 0.01, xo + e * 0.035), P.y - 0.33, z), V(max(xo - 0.01, xo + e * 0.035), P.y - 0.27, z + 0.62), 0.004).box(V(min(xo - 0.01, xo + e * 0.035), P.y + 0.27, z), V(max(xo - 0.01, xo + e * 0.035), P.y + 0.33, z + 0.62), 0.004).box(V(min(xo - 0.01, xo + e * 0.035), P.y - 0.33, z + 0.57), V(max(xo - 0.01, xo + e * 0.035), P.y + 0.33, z + 0.63), 0.004)
        for g in (-1, 1):
            K.bar(q, V(xo + e * 0.02, P.y - g * 0.26, z + 0.03), V(xo + e * 0.02, P.y + g * 0.26, z + 0.55), 0.05, 0.02, side=X)
        deco(p, 'trim', q)
        scr(p, V(xo, P.y - 0.62, HZ0 + 0.5), X * e, True)
        scr(p, V(xo, P.y + 0.62, HZ0 + 0.5), X * e, False, 0.2)
    # the feather in the hat: its own stalk, straight through the tiles
    p, d = put(FL['ridge'], 'stalk', 'stem', (P.x + 0.35, P.y, HZ1 + 0.165), (0.17, 0.17), 0.62, lambda q: q.tube(*K.flowing([V(0, 0, 0.0), V(0.01, 0, 0.22), V(0.08, 0, 0.42), V(0.24, 0.02, 0.56)], [0.17, 0.12, 0.1, 0.11], 4), seg=9), at=(0.05, 0, 0.42))
    d('leaf', lambda q: leaf_big(q, V(0.02, -0.05, 0.3), V(-0.9, -0.35, 0.5), 0.5))
    d('vine', lambda q: q.tube(*K.flowing([V(0.1, -0.1, 0.4), V(0.4, -0.2, 0.62), V(0.62, -0.12, 0.5), V(0.55, -0.02, 0.36), V(0.45, -0.1, 0.42), V(0.52, -0.2, 0.52)], [0.022, 0.02, 0.018, 0.015, 0.012, 0.006], 5), seg=6))
    # and the weathercock is a pheasant
    p, d = put(FL['ridge'], 'weathercock', 'steel', (P.x - 1.0, P.y, HZ1 + 0.165), (0.17, 0.165), 0.17, lambda q: q.cyl(V(0, 0, 0.015), 0.1, 0.03, seg=14).cyl(V(0, 0, 0.35), 0.016, 0.7, seg=7).cyl(V(0, 0, 0.36), 0.01, 0.52, axis=X, seg=6).cyl(V(0, 0, 0.36), 0.01, 0.52, axis=Y, seg=6), turn=-20, at=(0.09, -0.09, 0.17))
    d('steel', lambda q: q.box(V(-0.15, -0.15, 0), V(0.15, 0.15, 0.17), 0.02))
    d('pheasant', lambda q: K.blend(q, [(V(0, 0, 0.8), (0.16, 0.035, 0.085)), (V(0.14, 0, 0.9), (0.05, 0.03, 0.08))], 0.03).prism([V(-0.1, 0.008, 0.84), V(-0.62, 0.008, 1.0), V(-0.6, 0.008, 0.95), V(-0.12, 0.008, 0.77)], -Y * 0.016))
    d('tractor', lambda q: q.blob(V(0.17, 0, 0.99), (0.046, 0.034, 0.044), seg=10, rings=7))
    d('red', lambda q: q.blob(V(0.185, -0.02, 0.995), (0.022, 0.02, 0.018), seg=7, rings=5).blob(V(0.185, 0.02, 0.995), (0.022, 0.02, 0.018), seg=7, rings=5))
    d('yellow', lambda q: q.cyl(V(0.225, 0, 0.985), 0.014, 0.05, axis=X, r2=0.002, seg=6))
    loft()
    bpy.context.view_layer.update()
    for o in [o for o in bpy.context.scene.objects if o not in before and o.parent is None]:
        o.matrix_world = TILT @ o.matrix_world
    bpy.context.view_layer.update()


def leaf_big(q, o, d, w, m=None):
    """A pumpkin leaf: five lobes round its stalk."""
    d = Vector(d)
    n = Z if abs(d.z) < 0.9 * d.length else Y
    s = d.cross(n).normalized() * w
    u = s.cross(d).normalized()
    out = [(0.0, 0.0), (0.12, 0.42), (0.38, 0.36), (0.5, 0.62), (0.66, 0.34), (1.0, 0.0)]
    L = [o + d * a + s * b + u * (0.12 * b * w + 0.05 * math.sin(a * 3)) for a, b in out]
    Q = [o + d * a - s * b + u * (0.12 * b * w + 0.05 * math.sin(a * 3)) for a, b in out]
    mid = [o + d * a + u * (0.05 * math.sin(a * 3) - 0.02) for a, _ in out]
    for A in (L, Q):
        for i in range(len(out) - 1):
            pts = [mid[i], A[i], A[i + 1], mid[i + 1]]
            pts = [p for k, p in enumerate(pts) if all((p - r).length > 1e-5 for r in pts[:k])]
            if len(pts) > 2:
                R.quad(q, pts, u)
                R.quad(q, [p - u * 0.008 for p in pts], -u)
    return q


def loft():
    """Who was already living under the roof, and hasn't noticed yet."""
    z = LZ
    h = lambda s: FL['loft', s]
    # the swallow is packed
    p, d = put(h(1), 'swallow', 'swallow', (P.x + 0.3, P.y + 0.02, z), (0.17, 0.17), 0.52, lambda q: K.blend(q, [(V(0, 0.02, 0.2), (0.08, 0.085, 0.13)), (V(0, -0.02, 0.38), (0.07, 0.07, 0.07))], 0.03).tube([V(-0.03, 0.09, 0.1), V(-0.07, 0.24, 0.0)], [0.03, 0.005], seg=5).tube([V(0.03, 0.09, 0.1), V(0.07, 0.24, 0.0)], [0.03, 0.005], seg=5), -25, at=(0, 0, 0.45))
    d('white', lambda q: q.blob(V(0, -0.05, 0.19), (0.06, 0.05, 0.1), seg=9, rings=6))
    d('c_red', lambda q: q.blob(V(0, -0.075, 0.355), (0.04, 0.03, 0.03), seg=8, rings=5))
    d('black', lambda q: [q.blob(V(e * 0.035, -0.078, 0.4), (0.01,) * 3, seg=6, rings=4) for e in (-1, 1)] and q.cyl(V(0, -0.095, 0.38), 0.018, 0.04, axis=-Y, r2=0.002, seg=6))
    d('straw', lambda q: q.lathe([(0.13, 0.43), (0.13, 0.44), (0.07, 0.445), (0.065, 0.5), (0, 0.51)], seg=16))
    d('paint', lambda q: q.box(V(-0.16, -0.2, 0.18), V(0.14, -0.185, 0.36), 0.003))
    d('green', lambda q: K.blend(q, [(V(-0.02, -0.203, 0.29), (0.06, 0.006, 0.045)), (V(0.02, -0.203, 0.235), (0.035, 0.006, 0.045))], 0.02))
    p, d = put(h(1), 'suitcase', 'leather', (P.x + 0.82, P.y - 0.12, z), (0.2, 0.165), 0.3, lambda q: q.box(V(-0.2, -0.09, 0), V(0.2, 0.09, 0.28), 0.025).tube([V(-0.06, 0, 0.27), V(-0.05, 0, 0.32), V(0.05, 0, 0.32), V(0.06, 0, 0.27)], [0.011] * 4, seg=5), 12, at=(-0.13, 0, 0.28))
    text(p, 'paint', 'AFRIKA', at_((P.x + 0.82, P.y - 0.12, z + GAP), 12) @ V(0, -0.091, 0.14), at_((0, 0, 0), 12).to_3x3() @ -Y, 0.07, 0.006, 0.002)
    # the owl works nights
    p, d = put(h(-1), 'owl', 'owl', (P.x - 0.45, P.y + 0.03, z), (0.18, 0.17), 0.6, lambda q: K.blend(q, [(V(0, 0.02, 0.2), (0.13, 0.115, 0.17)), (V(0, 0, 0.42), (0.12, 0.1, 0.1))], 0.04), 10, at=(0, 0, 0.52))
    d('white', lambda q: [q.blob(V(e * 0.045, -0.075, 0.42), (0.055, 0.03, 0.065), seg=10, rings=7) for e in (-1, 1)] and q.blob(V(0, -0.07, 0.2), (0.09, 0.06, 0.13), seg=10, rings=7))
    d('plum', lambda q: q.box(V(-0.11, -0.112, 0.41), V(0.11, -0.095, 0.47), 0.012) and K.hoop(q, [(0.108, 0.425), (0.118, 0.425), (0.118, 0.455), (0.108, 0.455)], V(0, 0, 0), seg=18))
    d('beak', lambda q: q.cyl(V(0, -0.115, 0.385), 0.018, 0.035, axis=V(0, -0.5, -1), r2=0.003, seg=6) and [q.blob(V(e * 0.05, -0.06, 0.012), (0.03, 0.05, 0.013), seg=7, rings=4) for e in (-1, 1)])
    for x, y, t in ((-1.12, 0.12, 5), (1.36, 0.1, -8)):
        bale(h(1 if x > 0 else -1), V(P.x + x, P.y + y, z), t, 0.27, 0.2, 0.3)


def bale(host, c, t=0.0, hx=0.34, hy=0.22, h=0.36, at=None):
    p, d = put(host, 'straw_bale', 'straw', c, (hx, hy), h, lambda q: q.box(V(-hx, -hy, 0), V(hx, hy, h), 0.035), t, at=at)
    r = random.Random(int(abs(c[0] * 100)))
    d('straw_b', lambda q: [q.cyl(V(r.uniform(-hx, hx) * 0.9, e * hy, r.uniform(0.05, h - 0.05)), 0.008, 0.16, axis=V(r.uniform(-1, 1), 0.12 * e, r.uniform(-0.5, 0.5)), seg=3) for e in (-1, 1) for _ in range(9)])
    d('barn', lambda q: [q.box(V(e * hx * 0.5 - 0.008, -hy - 0.004, -0.0), V(e * hx * 0.5 + 0.008, hy + 0.004, h + 0.004), 0) for e in (-1, 1)])
    return p, d


# ===================================================================== the barn =====================================================================
def plank_wall(name, along, a, b, w0, w1, z0, z1, out, ragged=0.0, seed=1, hole=None, skip=None):
    """A wall of upright planks, along 'x' or 'y' from a to b. ragged: how badly its top was torn. Returns the part."""
    f = Fine()
    pt = (lambda u, w, z: V(u, w, z)) if along == 'x' else (lambda u, w, z: V(w, u, z))
    f.px.box(pt(a, w0, z0), pt(b, w1, z1))
    r = random.Random(seed)
    n = max(2, round((b - a) / 0.2))
    tops = [z1 - (ragged * r.random() ** 1.5 if ragged else 0) for _ in range(n)]
    lo = lambda q, *k: q.box(pt(min(k[0], k[1]), min(k[2], k[3]), k[4]), pt(max(k[0], k[1]), max(k[2], k[3]), k[5]), 0)

    def look(q):
        for i in range(n):
            u0, u1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            if hole and u0 < hole[1] - 0.02 and u1 > hole[0] + 0.02:
                lo(q, u0 + 0.004, u1 - 0.004, w0 + 0.02, w1 - 0.02, z0, hole[2])
                if tops[i] > hole[3] + 0.02:
                    lo(q, u0 + 0.004, u1 - 0.004, w0 + 0.02, w1 - 0.02, hole[3], tops[i])
            else:
                lo(q, u0 + 0.004, u1 - 0.004, w0 + 0.02 + 0.006 * (i % 2), w1 - 0.02 - 0.006 * (i % 3), z0, tops[i])
    f.look(look)
    p = part(name, 'barn', f)
    q = Shape()
    for z in (z0 + 0.12, z0 + (z1 - z0) * 0.62):
        for w, s in ((w0, -1), (w1, 1)):
            if hole and z + 0.12 > hole[2] and z < hole[3]:
                lo(q, a, hole[0] - 0.05, w, w + s * -0.025, z, z + 0.12)
                lo(q, hole[1] + 0.05, b, w, w + s * -0.025, z, z + 0.12)
            else:
                lo(q, a, b, w, w + s * -0.025, z, z + 0.12)
    deco(p, 'trim', q)
    return p


def barn():
    z0, z1 = GZ + GAP, 3.72
    t = 0.17
    y1 = WY1
    # the back, with a window that somebody is looking through
    w1 = FL['wall', 'bl'] = plank_wall('barn_wall', 'x', WX0, P.x - G, y1 - t, y1, z0, z1, Y, 0.5, 3, hole=(-2.65, -1.95, 2.25, 2.95))
    w2 = FL['wall', 'br'] = plank_wall('barn_wall', 'x', P.x + G, WX1, y1 - t, y1, z0, z1, Y, 0.55, 5)
    for p, xs in ((w1, (-3.2, -1.2)), (w2, (-0.35, 1.7))):
        for x, mc in zip(xs, (0, 0.25)):
            scr(p, V(x, y1, 2.75), Y, not mc, mc)
    q = Shape()
    x0, x1, a, b = -2.65, -1.95, 2.25, 2.95
    for u0, u1, v0, v1 in ((x0 - 0.07, x0 + 0.01, a - 0.07, b + 0.07), (x1 - 0.01, x1 + 0.07, a - 0.07, b + 0.07), (x0, x1, b - 0.01, b + 0.07), (x0, x1, a - 0.07, a + 0.01)):
        q.box(V(u0, y1 - t - 0.01, v0), V(u1, y1 + 0.03, v1), 0.006)
    deco(w1, 'trim', q)
    # the back door
    q, x = Shape(), 0.75
    deco(w2, 'barn_b', Shape().box(V(x - 0.36, y1 - 0.01, z0), V(x + 0.36, y1 + 0.03, z0 + 1.16), 0.004))
    q.box(V(x - 0.4, y1 - 0.01, z0), V(x - 0.34, y1 + 0.045, z0 + 1.2), 0.004).box(V(x + 0.34, y1 - 0.01, z0), V(x + 0.4, y1 + 0.045, z0 + 1.2), 0.004).box(V(x - 0.4, y1 - 0.01, z0 + 1.14), V(x + 0.4, y1 + 0.045, z0 + 1.2), 0.004)
    K.bar(q, V(x - 0.32, y1 + 0.035, z0 + 0.04), V(x + 0.32, y1 + 0.035, z0 + 0.55), 0.07, 0.02, side=Y)
    K.bar(q, V(x - 0.32, y1 + 0.035, z0 + 0.62), V(x + 0.32, y1 + 0.035, z0 + 1.1), 0.07, 0.02, side=Y)
    q.box(V(x - 0.34, y1 + 0.02, z0 + 0.55), V(x + 0.34, y1 + 0.045, z0 + 0.62), 0.004)
    deco(w2, 'trim', q)
    pl = Shape().box(V(x - 0.25, y1 + 0.03, z0 + 0.7), V(x + 0.25, y1 + 0.075, z0 + 0.99), 0.004)
    deco(w2, 'paint', pl)
    text(w2, 'red', 'VERHUISD', V(x, y1 + 0.075, z0 + 0.9), Y, 0.07, 0.006, 0.003)
    text(w2, 'black', 'ZIE POMPOEN', V(x, y1 + 0.075, z0 + 0.79), Y, 0.05, 0.006, 0.002)
    # its sides
    for s, x in ((-1, WX0), (1, WX1 - t)):
        p = plank_wall('barn_wall', 'y', WY0, y1 - t - G, x, x + t, z0, z1, X * s, 0.7, 7 + s)
        FL['wall', s] = p
        xo = x if s < 0 else x + t
        for y, mc in ((0.5, 0), (2.1, 0.2)):
            scr(p, V(xo, y, 2.75 if s < 0 or y > 1 else 3.0), X * s, not mc, mc)
        q, d = Shape(), Shape()         # a window with a flower box, or a horseshoe
        if s < 0:
            for u0, u1, v0, v1 in ((1.0, 1.07, 2.35, 2.95), (1.53, 1.6, 2.35, 2.95), (1.0, 1.6, 2.9, 2.97), (1.0, 1.6, 2.33, 2.4), (1.28, 1.32, 2.4, 2.92)):
                q.box(V(xo - 0.035, u0, v0), V(xo + 0.01, u1, v1), 0.004)
            d.box(V(xo - 0.012, 1.05, 2.38), V(xo + 0.01, 1.55, 2.92), 0)
            deco(p, 'black', d)
        else:
            K.torus(q, V(xo + 0.02, 1.3, 2.75), 0.12, 0.022, axis=X, seg=18, ring=6, a0=-240, a1=60)
        deco(p, 'trim' if s < 0 else 'steel', q)
    # what is left of the front, with the corner posts
    for s, a, b in ((-1, WX0, WX0 + 0.62), (1, WX1 - 0.62, WX1)):
        p = plank_wall('barn_front', 'x', a, b, WY0 - t - G, WY0 - G, z0, z1 - 0.1, -Y, 0.9, 12 + s)
        scr(p, V((a + b) / 2 + (0.13 if s < 0 else 0), WY0 - t - G, 2.3), -Y, True)
    # one door hangs by a single hinge
    c, t0 = V(-3.82, -0.8, GZ), 58
    p, d = put(S.at(c.x, c.y), 'barn_door', 'barn', c, (0.52, 0.166), 1.7, lambda q: [q.box(V(-0.52 + 0.208 * i + 0.004, -0.04, 0.0), V(-0.52 + 0.208 * (i + 1) - 0.004, 0.04, 1.66 - 0.03 * (i % 2)), 0) for i in range(5)] and q.box(V(-0.2, -0.165, 0), V(-0.05, 0.165, 0.06), 0.01), t0, at=(0.3, 0, 1.66))
    d('trim', lambda q: [q.box(V(-0.52, e * 0.05 - 0.015, zz), V(0.52, e * 0.05 + 0.015, zz + 0.11), 0.004) for e in (-1, 1) for zz in (0.1, 0.8, 1.48)] and [K.bar(q, V(-0.48, e * 0.052, 0.2), V(0.48, e * 0.052, 0.82), 0.09, 0.022, side=Y) for e in (-1, 1)])



# ===================================================================== who lives in it =====================================================================
def in_barn(host, z, u, v):
    return (P.x + u, P.y + v, z)


def beast(host, name, kind, c, turn=0.0, k=1.0, **kw):
    return R.pet(B, name, kind, Vector(c) + Z * GAP, turn, k, host, **kw)


def flock(host, name, fn, c, turn, half, h, m='wood', look=None, at=None, k=1.0):
    """An animal of our own as a part: fn(d, frame) draws it. look: what it stands on."""
    p, d = put(host, name, m, c, half, h, look or (lambda q: q.box(V(-0.02, -0.02, 0), V(0.02, 0.02, 0.012), 0)), turn, at=at)
    fn(d, Matrix.Scale(k, 4))
    return p, d


def downstairs():
    """The kitchen. There is soup. There will always be soup."""
    z = F1
    h = lambda s: FL['down', s]
    p, d = put(h(-1), 'stove', 'black', in_barn(0, z, -0.42, 0.8), (0.27, 0.2), 0.42, lambda q: q.box(V(-0.27, -0.2, 0.06), V(0.27, 0.2, 0.42), 0.02) and [q.box(V(a * 0.22 - 0.02, b * 0.15 - 0.02, 0), V(a * 0.22 + 0.02, b * 0.15 + 0.02, 0.08), 0) for a in (-1, 1) for b in (-1, 1)], at=(-0.17, 0.0, 0.42))
    d('lamp', lambda q: q.box(V(-0.16, -0.206, 0.14), V(0.08, -0.195, 0.28), 0.004))
    d('steel', lambda q: q.cyl(V(-0.17, 0.08, 0.72), 0.045, 0.62, seg=10).lathe([(0.12, 0.42), (0.17, 0.46), (0.17, 0.66), (0.15, 0.66), (0.14, 0.62), (0, 0.62)], V(0.09, 0, 0), seg=20))
    d('pumpkin', lambda q: q.cyl(V(0.09, 0, 0.628), 0.145, 0.02, seg=18))
    p, d = beast(h(-1), 'cook', 'pig', in_barn(0, z, -0.36, 0.3), 180, 1.05, belly=None, arms=((-0.12, -0.2, 0.44), (0.15, -0.09, 0.26)))
    d('paint', lambda q: q.lathe([(0.07, 0.56), (0.075, 0.62), (0.11, 0.66), (0.1, 0.72), (0, 0.74)], seg=14).box(V(-0.09, -0.115, 0.1), V(0.09, -0.1, 0.32), 0.006))
    d('wood', lambda q: q.tube([V(-0.12, -0.2, 0.5), V(-0.06, -0.36, 0.3)], [0.012] * 2, seg=5))
    p, d = put(h(1), 'kitchen_table', 'wood', in_barn(0, z, 0.42, -0.22), (0.3, 0.24), 0.34, lambda q: q.box(V(-0.3, -0.24, 0.3), V(0.3, 0.24, 0.34), 0.01) and [q.box(V(a * 0.25 - 0.022, b * 0.19 - 0.022, 0), V(a * 0.25 + 0.022, b * 0.19 + 0.022, 0.31), 0) for a in (-1, 1) for b in (-1, 1)], at=(0.18, 0.0, 0.34))
    d('blue', lambda q: [q.lathe([(0.04, 0), (0.085, 0.05), (0.07, 0.05), (0, 0.03)], V(-0.06 * e, e * 0.13, 0.34), seg=14) for e in (-1, 1)])
    d('pumpkin', lambda q: [q.cyl(V(-0.06 * e, e * 0.13, 0.382), 0.068, 0.006, seg=12) for e in (-1, 1)])
    d('red', lambda q: q.cyl(V(0.03, 0.0, 0.4), 0.02, 0.12, seg=7, r2=0.014))
    st = lambda q: q.cyl(V(0, 0.02, 0.09), 0.11, 0.18, seg=12)
    p, d = beast(h(1), 'piglet_who_wants_no_soup', 'pig', in_barn(0, z, 0.36, -0.76), 180, 0.9, belly=None, nod=16, arms=((-0.06, -0.12, 0.4), (0.06, -0.12, 0.4)))
    d('c_blue', lambda q: q.box(V(-0.07, -0.125, 0.2), V(0.07, -0.108, 0.36), 0.006))
    flock(h(1), 'hen_on_the_dresser', lambda d, fr: hen(d, fr @ Matrix.Translation(V(0, 0, 0.46)), 'cream', True), in_barn(0, z, 0.3, 0.72), -14, (0.24, 0.17), 0.8, 'wood_b', lambda q: q.box(V(-0.24, -0.14, 0), V(0.24, 0.16, 0.44), 0.012), at=(0, -0.0, 0.76))
    # someone who has started on the wall
    p, d = flock(h(-1), 'eats_the_house', lambda d, fr: goose(d, fr), in_barn(0, z, -0.3, -0.72), -62, (0.18, 0.2), 0.62, at=(0, -0.05, 0.6))


def more_kitchen():
    z = F1
    x, y = P.x - 0.92, P.y - 0.42 - 0.165
    q = Shape().box(V(x - 0.2, y - 0.03, 2.72), V(x + 0.2, y + 0.005, 3.1), 0.004)
    deco(FL['post', -1], 'black', q)
    deco(FL['post', -1], 'wood', Shape().box(V(x - 0.22, y - 0.02, 2.7), V(x + 0.22, y + 0.003, 3.12), 0.004))
    for i, (t, h) in enumerate((('MA SOEP', 0.055), ('DI SOEP', 0.055), ('WO SOEP', 0.055), ('ZO TAART', 0.05))):
        text(FL['post', -1], 'paint' if i < 3 else 'yellow', t, V(x, y - 0.03, 3.04 - 0.085 * i), -Y, h, 0.004, 0.001)
    p, d = put(FL['down', -1], 'chunks', 'crate', in_barn(0, z, -0.86, 0.24), (0.18, 0.18), 0.34, lambda q: box_(q, 0.17, 0.17, 0.24), 8, at=(0.0, 0.0, 0.34))
    d('pumpkin', lambda q: [q.box(V(a - 0.06, b - 0.05, 0.2), V(a + 0.05, b + 0.05, 0.33 - 0.03 * (i % 2)), 0.015) for i, (a, b) in enumerate(((-0.07, -0.07), (0.07, -0.06), (-0.06, 0.07), (0.08, 0.07), (0.0, 0.0)))])
    # what the goose left of the wall
    p = FL['skin', 7, 0]
    q = Shape()
    for a, b, k in ((-128, -24, 0.17), (-122, -20, 0.13), (-133, -19, 0.14), (-127, -15, 0.12), (-119, -27, 0.1)):
        o, n = skin_at(a, b, SKIN + 0.006), skin_n(a, b)
        q.cyl(o, k, 0.012, axis=n, seg=12)
    decal(deco(p, 'pumpkin_b', q))
    # its seeds are the lamps
    for s in (-1, 1):
        q, w = Shape(), Shape()
        A = K.span(-80, 80, 7)
        pts = [V(P.x + s * 1.1 * math.cos(a * D2R), P.y + 1.1 * math.sin(a * D2R), F2 - 0.2) for a in A]
        for a, b in zip(pts, pts[1:]):
            m = a.lerp(b, 0.5) - Z * 0.07
            w.tube([a, m, b], [0.006] * 3, seg=4)
            q.blob(m - Z * 0.055, (0.03, 0.022, 0.05), seg=8, rings=6)
        deco(FL['up', s], 'black', w)
        deco(FL['up', s], 'lamp', q)


def in_the_barn():
    """What was still in the barn, and a dog who thinks nobody can see it."""
    p, d = put(S.at(-2.95, 2.15), 'stays_here', 'wood', (-2.95, 2.1, GZ), (0.22, 0.28), 0.62, lambda q: q.box(V(-0.02, -0.02, 0), V(0.02, 0.02, 0.012), 0), 40, at=(0, -0.2, 0.6))
    sheep(d, Matrix.Identity(4))
    d('straw_b', lambda q: q.tube([V(0.02, -0.33, 0.4), V(0.09, -0.4, 0.42)], [0.006] * 2, seg=4))
    p, d = put(S.at(1.55, 2.15), 'milk_churns', 'steel', (1.52, 2.15, GZ), (0.3, 0.2), 0.46, lambda q: [q.lathe([(0.0, 0), (0.12, 0), (0.125, 0.26), (0.07, 0.36), (0.07, 0.4), (0.095, 0.42), (0.095, 0.45), (0, 0.46)], V(e * 0.15, 0.05 * e, 0), seg=18) for e in (-1, 1)], 10, at=(0.15, 0.05, 0.46))
    d('c_red', lambda q: [K.hoop(q, [(0.124, 0.12), (0.13, 0.12), (0.13, 0.17), (0.124, 0.17)], V(e * 0.15, 0.05 * e, 0), seg=18) for e in (-1, 1)])
    x, y = 2.85, 1.95
    p, d = stand('leaves_with_a_tail', 'autumn_b', x, y, (0.42, 0.34), 0.34, lambda q: K.blend(q, [(V(0, 0, 0.05), (0.42, 0.34, 0.17)), (V(0.03, 0.02, 0.17), (0.24, 0.2, 0.14))], 0.06), 0, at=(0.05, 0.03, 0.3))
    lv = [Shape(), Shape(), Shape()]
    K.foliage(lv, [(V(0, 0, 0.05), (0.42, 0.34, 0.2)), (V(0.03, 0.02, 0.17), (0.26, 0.22, 0.17))], 130, 0.08, random.Random(4), (0.4, 0.3, 0.3), 0.0)
    for m, q in zip(('autumn', 'autumn_b', 'autumn_c'), lv):
        for v in q.bm.verts:
            v.co.z = max(v.co.z, 0.004)
        d(m, lambda t: t.bm.from_mesh(as_mesh(q)))
    d('brown', lambda q: q.blob(V(-0.02, -0.33, 0.2), (0.085, 0.09, 0.08), seg=12, rings=8).blob(V(-0.02, -0.42, 0.17), (0.045, 0.06, 0.04), seg=9, rings=6) and [q.blob(V(-0.02 + e * 0.09, -0.31, 0.2), (0.03, 0.045, 0.07), seg=8, rings=6) for e in (-1, 1)] and q.tube(*K.flowing([V(0.05, 0.3, 0.16), V(0.08, 0.4, 0.3), V(0.02, 0.42, 0.46)], [0.035, 0.03, 0.01], 4), seg=6))
    d('black', lambda q: q.blob(V(-0.02, -0.48, 0.185), (0.018, 0.014, 0.014), seg=7, rings=5) and [q.blob(V(-0.02 + e * 0.035, -0.405, 0.225), (0.011,) * 3, seg=6, rings=4) for e in (-1, 1)])


def as_mesh(q):
    me = bpy.data.meshes.new('t')
    q.bm.to_mesh(me)
    return me


def goose(d, fr):
    I = lambda fn: (lambda q: into(q, fn, fr))
    d('white', I(lambda s: K.blend(s, [(V(0, 0.05, 0.2), (0.11, 0.17, 0.1)), (V(0, 0.21, 0.24), (0.04, 0.07, 0.035)), (V(0, -0.09, 0.32), (0.04, 0.045, 0.12)), (V(0, -0.11, 0.45), (0.04, 0.045, 0.09)), (V(0, -0.12, 0.54), (0.055, 0.06, 0.05))], 0.034)))
    d('beak', I(lambda s: s.cyl(V(0, -0.2, 0.53), 0.026, 0.09, axis=-Y, r2=0.012, seg=8) and [s.tube([V(e * 0.05, 0.05, 0.11), V(e * 0.05, 0.03, 0.01)], [0.013] * 2, seg=5).blob(V(e * 0.05, 0.0, 0.01), (0.035, 0.055, 0.01), seg=7, rings=4) for e in (-1, 1)]))
    d('black', I(lambda s: [s.blob(V(e * 0.045, -0.15, 0.56), (0.009,) * 3, seg=6, rings=4) for e in (-1, 1)]))
    d('flesh', I(lambda s: s.blob(V(0.0, -0.245, 0.52), (0.035, 0.03, 0.025), seg=6, rings=4)))
    d('c_red', I(lambda s: K.hoop(s, [(0.045, 0), (0.062, 0), (0.062, 0.04), (0.045, 0.04)], V(0, -0.1, 0.37), seg=12)))


def upstairs():
    """The dormitory of the sheep, who count people."""
    z = F2
    h = lambda s: FL['up', s]
    # the bunk
    p, d = put(h(-1), 'bunk', 'wood_b', in_barn(0, z, -0.98, 0.42), (0.3, 0.5), 0.8, lambda q: [q.box(V(a * 0.28 - 0.025, b * 0.48 - 0.025, 0), V(a * 0.28 + 0.025, b * 0.48 + 0.025, 0.8), 0.004) for a in (-1, 1) for b in (-1, 1)] and [q.box(V(-0.29, -0.49, zz), V(0.29, 0.49, zz + 0.05), 0.004) for zz in (0.1, 0.48)], at=(0.28, -0.48, 0.8))
    for zz, m, sh in ((0.15, 'c_blue', True), (0.53, 'c_red', False)):
        d('paint', lambda q: q.box(V(-0.25, -0.45, zz), V(0.25, 0.45, zz + 0.05), 0.02))
        d(m, lambda q: q.blob(V(0, -0.14, zz + 0.08), (0.24, 0.32, 0.085), seg=14, rings=8))
        sheep(d, at_((0, 0.18, zz - 0.17), 160, 0.72), False, sh)
    # the counting: over the fence goes a farmer
    p, d = put(h(1), 'fence', 'wood', in_barn(0, z, 0.55, 0.95), (0.42, 0.17), 0.36, lambda q: [q.box(V(a - 0.022, -0.02, 0), V(a + 0.022, 0.02, 0.36), 0.004) for a in (-0.36, -0.12, 0.12, 0.36)] and [q.box(V(-0.4, -0.035, zz), V(0.4, -0.015, zz + 0.05), 0.004) for zz in (0.12, 0.26)], 0, at=(0.36, 0, 0.36))
    d('steel', lambda q: q.tube([V(0.0, 0.03, 0.3), V(0.0, 0.03, 0.62)], [0.008] * 2, seg=4))
    fr = at_((-0.02, 0.03, 0.6), -70, 0.72) @ Matrix.Rotation(24 * D2R, 4, 'X')
    K.human(B, p, at_(Vector(in_barn(0, z, 0.55, 0.95)) + Z * GAP, 0) @ fr, 'c_blue', 'out', hair='straw', arms=((-0.2, -0.18, 0.3), (0.2, -0.18, 0.3)))
    p, d = put(h(1), 'counts_farmers', 'wood', in_barn(0, z, 0.38, 0.32), (0.22, 0.26), 0.62, lambda q: q.box(V(-0.2, -0.05, 0), V(0.2, 0.26, 0.04), 0.01), 172, at=(0, -0.2, 0.6))
    sheep(d, Matrix.Identity(4))
    d('c_blue', lambda q: q.cyl(V(0, -0.2, 0.62), 0.085, 0.12, axis=V(0.2, 0.25, 1), r2=0.02, seg=12).blob(V(0.04, -0.15, 0.7), (0.03,) * 3, seg=7, rings=5))
    d('paint', lambda q: q.box(V(-0.18, -0.38, 0.22), V(0.18, -0.36, 0.42), 0.004))
    text(p, 'black', '1 007', at_(Vector(in_barn(0, z, 0.38, 0.32)) + Z * GAP, 172) @ V(0, -0.381, 0.32), at_((0, 0, 0), 172).to_3x3() @ -Y, 0.1, 0.004, 0.002)
    # bath night
    p, d = put(h(1), 'bathtub', 'steel', in_barn(0, z, 0.98, -0.42), (0.36, 0.24), 0.56, lambda q: q.lathe([(0.2, 0.0), (0.24, 0.02), (0.29, 0.3), (0.31, 0.3), (0.31, 0.27), (0.26, 0.1), (0.0, 0.1)], seg=24), 58, at=(-0.05, 0.02, 0.56))
    d('white', lambda q: [q.blob(V(math.cos(a) * r_, math.sin(a) * r_, 0.28), (0.06, 0.06, 0.045), seg=8, rings=5) for a, r_ in ((i * 2.4, 0.055 * math.sqrt(i)) for i in range(16))])
    d('piglet', lambda q: q.blob(V(-0.05, 0.02, 0.42), (0.1, 0.1, 0.1), seg=14, rings=9).blob(V(-0.05, -0.08, 0.41), (0.05, 0.04, 0.04), seg=9, rings=6) and [q.cyl(V(-0.05 + e * 0.06, 0.03, 0.52), 0.035, 0.06, axis=V(e * 0.4, -0.3, 1), r2=0.006, seg=6) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(-0.05 + e * 0.04, -0.075, 0.455), (0.011,) * 3, seg=6, rings=4) for e in (-1, 1)])
    duck(d, 0.42, (0.15, -0.08, 0.27), turn=20)
    # the hens have a view
    p, d = flock(h(-1), 'broody', lambda d, fr: hen(d, fr @ Matrix.Translation(V(0, 0, 0.13)), 'hen', True), in_barn(0, z, -0.42, -1.1), 20, (0.22, 0.2), 0.44, 'straw', lambda q: q.lathe([(0.0, 0), (0.17, 0), (0.22, 0.09), (0.2, 0.13), (0.1, 0.09), (0, 0.09)], seg=16), at=(0, 0.02, 0.41))
    d('cream', lambda q: [q.blob(V(a, b, 0.13), (0.032, 0.032, 0.04), seg=8, rings=6) for a, b in ((-0.13, -0.05), (0.13, 0.0), (0.1, -0.1))])
    # somebody who has been sleepwalking
    p, d = put(h(-1), 'sleepwalker', 'wood', in_barn(0, z, -0.3, -0.38), (0.2, 0.28), 0.62, lambda q: q.box(V(-0.02, -0.02, 0), V(0.02, 0.02, 0.012), 0), 40, at=(0, -0.2, 0.6))
    sheep(d, Matrix.Identity(4), True, True)
    d('c_red', lambda q: q.cyl(V(0, -0.2, 0.62), 0.085, 0.12, axis=V(-0.2, 0.25, 1), r2=0.02, seg=12).blob(V(-0.04, -0.15, 0.7), (0.03,) * 3, seg=7, rings=5))
    # in the drawer: a lamb
    p, d = put(h(1), 'chest_of_drawers', 'wood', in_barn(0, z, 0.33, -1.22), (0.26, 0.18), 0.42, lambda q: q.box(V(-0.26, -0.12, 0.03), V(0.26, 0.18, 0.42), 0.012), -8, at=(-0.14, 0.05, 0.42))
    d('wood_b', lambda q: [q.box(V(-0.22, -0.13, zz), V(0.22, -0.11, zz + 0.1), 0.004) for zz in (0.06, 0.18)] and q.box(V(-0.22, -0.26, 0.3), V(0.22, -0.1, 0.39), 0.006))
    d('wool', lambda q: q.blob(V(0.04, -0.19, 0.4), (0.12, 0.06, 0.05), seg=10, rings=6).blob(V(-0.12, -0.19, 0.41), (0.05, 0.05, 0.05), seg=9, rings=6))
    d('face', lambda q: q.blob(V(-0.14, -0.225, 0.415), (0.035, 0.03, 0.035), seg=8, rings=6))


# ===================================================================== the Fazant =====================================================================
def tractor():
    """The Fazant, pulling with all it has got."""
    cx, cy, z = 3.05, -2.42, GZ + GAP
    O = lambda x, y, h: V(x, cy + y, z + h)
    b_ = lambda x0, x1, y0, y1, a, b, bev=0.015: solid(O(x0, y0, a), O(x1, y1, b), lambda q: q.box(O(x0, y0, a), O(x1, y1, b), bev))
    # frame and axles
    f = Fine()
    for x0, x1, y0, y1, a, b in ((1.98, 4.02, -0.17, 0.17, 0.5, 0.74), (2.18, 2.52, -0.45, 0.45, 0.44, 0.76)):
        f.box(O(x0, y0, a), O(x1, y1, b), 0.012)
    p = ch = part('chassis', 'steel', f)
    for s in (-1, 1):
        anchor(p, O(2.35, s * 0.45, 0.6), Y * s)
    ax = part('front_axle', 'steel', b_(3.8, 4.1, -0.41, 0.41, 0.24, 0.5 - GAP))
    scr(ax, O(4.1, 0, 0.36), X, True)
    for s in (-1, 1):
        anchor(ax, O(3.95, s * 0.41, 0.37), Y * s)
    # the wheels, digging themselves in
    for x, r, w, ys, nm in ((2.35, 0.6, 0.3, 0.45, 'back_wheel'), (3.95, 0.37, 0.2, 0.41, 'front_wheel')):
        for s in (-1, 1):
            c = O(x, s * (ys + GAP + w / 2), r - 0.01)
            f = Fine().cyl(c, r, w, axis=Y, seg=28, bev=0.04)
            p = part(nm, 'rubber', f)
            t = Shape()
            n = 18 if r > 0.5 else 14
            for k in range(n):          # the bars of the tyre
                a = 2 * PI * k / n
                for e in (-1, 1):
                    a2 = a + (0.0 if e < 0 else PI / n)
                    K.bar(t, c + V(math.cos(a2) * r * 1.0, e * w * 0.03, math.sin(a2) * r * 1.0), c + V(math.cos(a2 + 0.16) * r * 1.0, e * w * 0.47, math.sin(a2 + 0.16) * r * 1.0), 0.05, 0.05, side=V(-math.sin(a2), 0, math.cos(a2)))
            deco(p, 'rubber', t)
            yo = c.y + s * w / 2
            q = Shape().cyl(V(c.x, yo + s * 0.004, c.z), r * 0.62, 0.03, axis=Y * s, seg=24, r2=r * 0.56).cyl(V(c.x, yo + s * 0.02, c.z), r * 0.24, 0.07, axis=Y * s, seg=16)
            deco(p, 'rim', q)
            deco(p, 'mud', into_(lambda q: [q.blob(V(c.x + math.cos(a) * r * 0.98, yo - s * 0.05, c.z + math.sin(a) * r * 0.98), (0.07, 0.06, 0.05), seg=7, rings=4) for a in (3.6, 4.2, 4.9, 5.4)]))
            scr(p, V(c.x, yo + s * 0.055, c.z), Y * s, True)
    # the engine, which keeps something warm
    p = eng = part('engine', 'steel', b_(3.02, 3.92, -0.162, 0.162, 0.74 + GAP, 1.169))
    deco(p, 'red', into_(lambda q: [q.box(O(3.1 + 0.2 * i, -0.13, 1.16), O(3.24 + 0.2 * i, 0.13, 1.174), 0) for i in range(4)]))
    deco(p, 'copper', into_(lambda q: [q.tube([O(3.17 + 0.2 * i, s * 0.155, 1.0), O(3.17 + 0.2 * i, s * 0.16, 0.9), O(3.0, s * 0.16, 0.84)], [0.009] * 3, seg=5) for i in range(4) for s in (-1, 1)]))
    anchor(ch, O(3.18, 0, 0.74), Z)
    for s in (-1, 1):
        anchor(eng, O(3.56, s * 0.162, 0.94), Y * s)
    anchor(eng, O(3.42, 0, 1.169), Z, 0.0)
    for s in (-1, 1):
        a, b = sorted((s * 0.17, s * 0.31))
        p = part('engine_side', 'tractor', b_(2.96, 4.0, a, b, 0.72, 1.17))
        yo = cy + s * 0.31
        text(p, 'rim', 'FAZANT', V(3.46, yo, z + 1.03), Y * s, 0.14, 0.014, 0.006, 1.08)
        deco(p, 'black', into_(lambda q: [q.box(V(3.12 + 0.09 * i, yo - 0.004, z + 0.79), V(3.17 + 0.09 * i, yo + 0.004, z + 0.87), 0) for i in range(9)]))
        scr(p, V(3.87, yo, z + 0.93), Y * s, True)
    hd = part('hood', 'tractor', solid(O(2.96, -0.32, 1.17 + GAP), O(4.0, 0.32, 1.34), lambda q: K.loft(q, [[O(x, y, h) for y, h in ((-0.32, 1.177), (0.32, 1.177), (0.3, 1.27), (0.2, 1.34), (-0.2, 1.34), (-0.3, 1.27))] for x in (2.96, 4.0)], False)))
    scr(hd, O(3.36, 0, 1.34), Z, True)
    p = part('grille', 'tractor_b', b_(4.0 + GAP, 4.16, -0.31, 0.31, 0.68, 1.35, 0.04))
    deco(p, 'black', into_(lambda q: [q.box(O(4.155, -0.2, 0.74 + 0.055 * i), O(4.166, 0.2, 0.77 + 0.055 * i), 0) for i in range(5)]))
    deco(p, 'lamp', into_(lambda q: [q.cyl(O(4.165, s * 0.19, 1.17), 0.075, 0.03, axis=X, seg=16) for s in (-1, 1)]))
    deco(p, 'rim', into_(lambda q: [K.torus(q, O(4.17, s * 0.19, 1.17), 0.078, 0.016, axis=X, seg=16, ring=5) for s in (-1, 1)] and q.box(O(4.155, -0.24, 0.69), O(4.168, 0.24, 0.72), 0)))
    scr(p, O(4.16, 0, 1.17), X, True)
    # the back: seat, mudguards, dashboard and roof
    sb_ = part('gearbox', 'tractor', b_(1.98, 2.74, -0.26, 0.26, 0.76 + GAP, 0.98))
    scr(sb_, O(1.98, 0.0, 0.83), -X, True)
    d_ = part('dashboard', 'tractor', b_(2.76, 2.94, -0.3, 0.3, 0.74 + GAP, 1.4))
    deco(d_, 'black', into_(lambda q: K.torus(q, O(2.62, 0, 1.42), 0.14, 0.018, axis=V(-0.5, 0, 0.86), seg=20, ring=6).tube([O(2.78, 0, 1.24), O(2.62, 0, 1.42)], [0.02] * 2, seg=6)))
    deco(d_, 'paint', into_(lambda q: [q.cyl(O(2.758, y, 1.3), 0.05, 0.012, axis=X, seg=12) for y in (-0.18, 0.18)]))
    scr(d_, O(2.85, -0.2, 1.4), Z, True)
    p, d, H = sit(sb_, 'farmer', 'seat', O(2.33, 0, 0.98), 90, 0.14, lambda q: q.box(V(-0.17, -0.15, 0.0), V(0.17, 0.17, 0.12), 0.03).box(V(-0.16, 0.13, 0.08), V(0.16, 0.19, 0.42), 0.03), 'c_red', 1.3, hair='hair_c', lean=14, nod=-6, arms=((-0.1, -0.24, 0.26), (0.1, -0.24, 0.26)))
    d('green', lambda q: into(q, lambda s: s.cyl(V(0, 0.0, 0.055), 0.089, 0.06, seg=16, r2=0.075).blob(V(0, -0.08, 0.03), (0.07, 0.06, 0.01), seg=9, rings=4), at_((0, 0, 0), 0) @ Matrix.Translation(V(0, 0, 0)) @ (at_(O(2.33, 0, 0.98) + Z * GAP, 90).inverted() @ H @ Matrix.Translation(V(0, 0, 0.405)))))
    for s in (-1, 1):
        f = Fine()
        c = O(2.35, 0, 0.59)
        y0, y1 = sorted((s * 0.42, s * 0.8))
        for q, n in ((f, 14), (f.px, 5)):
            K.shell(q, lambda a, b: c + V(math.cos(a * D2R) * 0.82, b, math.sin(a * D2R) * 0.82), lambda a, b: c + V(math.cos(a * D2R) * 0.69, b, math.sin(a * D2R) * 0.69), (28, 158), (y0, y1), (n, 1))
        p = part('mudguard', 'tractor', f, bev=0.012, seg=1)
        scr(p, c + V(math.cos(80 * D2R) * 0.815, (y0 + y1) / 2, math.sin(80 * D2R) * 0.815), V(math.cos(80 * D2R), 0, math.sin(80 * D2R)), True)
        deco(p, 'red', Shape().box(c + V(-0.79, s * 0.68 - 0.05, 0.3), c + V(-0.72, s * 0.68 + 0.05, 0.38), 0.01))
    rf = part('sunroof', 'tractor_b', b_(1.92, 2.98, -0.55, 0.55, 2.06, 2.2, 0.04))
    deco(rf, 'steel', into_(lambda q: [q.tube([O(x, s * 0.36, h), O(x, s * 0.42, 2.08)], [0.022] * 2, seg=7) for x, h in ((2.0, 0.92), (2.86, 1.36)) for s in (-1, 1)]))
    scr(rf, O(2.2, -0.36, 2.2), Z, True)
    flock(rf, 'hen_who_sits_everywhere', lambda d, fr: hen(d, fr, 'hen', True), O(2.6, 0.12, 2.2), 70, (0.17, 0.165), 0.3, at=(0, 0.02, 0.27))
    p, d = put(hd, 'exhaust', 'black', O(3.72, 0, 1.34), (0.17, 0.165), 0.17, lambda q: q.cyl(V(0, 0, 0.02), 0.13, 0.04, seg=16).cyl(V(0, 0, 0.28), 0.045, 0.52, seg=12).cyl(V(0, 0, 0.62), 0.032, 0.24, seg=10), at=False)
    d('black', lambda q: q.box(V(-0.15, -0.15, 0), V(0.15, 0.15, 0.17), 0.03))
    scr(p, O(3.72, 0, 1.34 + 0.17 + GAP) + V(0.1, -0.1, 0), Z, True)
    d('white', lambda q: [q.blob(V(-0.06 * i - 0.02 * i * i, 0.02 * i, 0.82 + 0.15 * i), (0.06 + 0.03 * i,) * 3, seg=9, rings=6) for i in range(4)])
    # what flies when a wheel spins
    for s in (-1, 1):
        r = random.Random(3 + s)
        p, d = put(S.at(1.62, cy + s * 0.62), 'mud_spray', 'mud_b', (1.42 + 0.02 * s, cy + s * 0.62, GZ), (0.2, 0.18), 0.17, lambda q: K.blend(q, [(V(0.05, 0, 0.05), (0.26, 0.17, 0.09)), (V(-0.12, 0.02, 0.05), (0.15, 0.14, 0.07))], 0.05), at=(0, 0, 0.13))
        d('mud', lambda q: [q.blob(V(0.25 - 0.95 * t, r.uniform(-0.12, 0.12), 0.12 + 1.5 * t - 1.35 * t * t + r.uniform(-0.05, 0.05)), (0.055 - 0.03 * t,) * 3, seg=7, rings=5) for t in ((i + 0.5) / 15 for i in range(15))])
    # the rope and the hook
    a, b = -33.75, -9
    n = skin_n(a, b)
    o = skin_at(a, b)
    fr = K.frame(o + n * GAP, V(-math.sin(a * D2R), math.cos(a * D2R), 0), n.cross(V(-math.sin(a * D2R), math.cos(a * D2R), 0)).normalized(), n)
    f = Fine()
    f.px.box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.14), 0, fr)
    f.look(lambda q: into(q, lambda s: s.lathe([(0.0, -0.03), (0.27, -0.03), (0.28, 0.0), (0.25, 0.05), (0.185, 0.09), (0.17, 0.14), (0.0, 0.14)], seg=24), fr))
    p = part('plunger', 'tractor_b', f)
    scr(p, fr @ V(0.08, 0.07, 0.14), n, True)
    e = fr @ V(-0.05, -0.05, 0.2)
    t = O(1.96, 0, 0.6)
    deco(p, 'steel', K.torus(Shape(), e, 0.075, 0.022, axis=(t - e).cross(n), seg=16, ring=6))
    q = Shape()
    d0 = (t - e)
    u = d0.cross(Z).normalized()
    w = u.cross(d0).normalized()
    for g in range(2):                  # two strands, twisted
        N = 60
        q.tube([e + d0 * (k / N) + (u * math.cos(k * 0.9 + g * PI) + w * math.sin(k * 0.9 + g * PI)) * 0.018 for k in range(N + 1)], [0.024] * (N + 1), seg=5)
    deco(p, 'onion', q)


# ===================================================================== round the pumpkin =====================================================================
def small_pumpkin(q, o, r, st=None):
    o = Vector(o)
    A = K.span(0, 360, 21)[:-1]
    K.loft(q, [[o + V(math.cos(a * D2R), math.sin(a * D2R), 0) * r * c * (0.9 + 0.1 * abs(math.sin(5 * a * D2R)) ** 0.7) + Z * h * r for a in A] for c, h in ((0.5, 0.02), (0.88, 0.2), (1.0, 0.62), (0.86, 1.1), (0.45, 1.32), (0.16, 1.24))], True)
    if st is not None:
        st.tube([o + Z * r * 1.2, o + V(0.02, 0, r * 1.45), o + V(0.1 * r + 0.03, 0, r * 1.7)], [r * 0.16, r * 0.11, r * 0.12], seg=6)
    return q


def jury():
    """The prize for the largest pumpkin. There is a problem with the tape measure."""
    # the other door is the table
    x, y = -0.35, -3.12
    p, d = stand('prize_table', 'barn', x, y, (0.72, 0.28), 0.46, lambda q: [q.box(V(-0.72 + 0.288 * i + 0.004, -0.28, 0.4), V(-0.72 + 0.288 * (i + 1) - 0.004, 0.28, 0.45), 0) for i in range(5)], at=(0.6, -0.12, 0.455))
    d('trim', lambda q: [q.box(V(-0.72, a - 0.05, 0.445), V(0.72, a + 0.05, 0.46), 0) for a in (-0.2, 0.2)])
    d('wood', lambda q: [K.bar(q, V(e * 0.5 + g * 0.14, -0.2, 0.0), V(e * 0.5, -0.2, 0.4), 0.04, 0.04, side=Y) or K.bar(q, V(e * 0.5 + g * 0.14, 0.2, 0.0), V(e * 0.5, 0.2, 0.4), 0.04, 0.04, side=Y) for e in (-1, 1) for g in (-1, 1)] and [q.box(V(e * 0.5 - 0.02, -0.22, 0.2), V(e * 0.5 + 0.02, 0.22, 0.24), 0) for e in (-1, 1)])
    zt = GZ + GAP + 0.46
    for u, r_, n in ((-0.5, 0.13, '3'), (0.1, 0.17, '2')):
        c, dd = put(p, 'runner_up', 'pumpkin', (x + u, y + 0.03, zt), (0.17, 0.17), r_ * 1.3, lambda q: small_pumpkin(q, (0, 0, 0), r_), 20 * u, at=(0.05, 0.05, r_ * 1.28))  # noqa: B023
        dd('stem', lambda q: q.tube([V(0, 0, r_ * 1.2), V(0.01, 0, r_ * 1.5), V(0.05, 0, r_ * 1.7)], [0.025, 0.018, 0.02], seg=6))
        dd('blue' if n == '2' else 'copper', lambda q: q.cyl(V(-0.03, -r_ - 0.0, r_ * 0.7), 0.055, 0.02, axis=-Y, seg=12))
        text(c, 'paint', n, V(x + u - 0.03 + 0.0, y + 0.03 - r_ - 0.012, zt + GAP + r_ * 0.7), -Y, 0.06, 0.006, 0.003)
    # the judge, and somebody who was so sure this year
    def clip(p, k):
        on_folk('', 'wood', lambda q: q.box(V(-0.17, -0.25, 0.34), V(0.03, -0.225, 0.56), 0.004), k, p)
        on_folk('', 'paint', lambda q: q.box(V(-0.155, -0.222, 0.355), V(0.015, -0.216, 0.53), 0), k, p)
        on_folk('', 'black', lambda q: q.lathe([(0.082, 0.7), (0.086, 0.83), (0, 0.835)], seg=16).lathe([(0.135, 0.69), (0.135, 0.705), (0, 0.706)], seg=18), k, p)
        on_folk('', 'gold', lambda q: q.cyl(V(0.07, -0.115, 0.44), 0.03, 0.012, axis=Y, seg=10), k, p)
    folk('judge', 'plum', 'navy', -1.5, -2.72, 150, 0.98, 'hair_c', 'short', ((-0.12, -0.21, 0.42), (0.1, -0.2, 0.5)), clip)

    def tiny(p, k):
        on_folk('', 'pumpkin', lambda q: small_pumpkin(q, (0.0, -0.2, 0.38), 0.06), k, p)
        on_folk('', 'stem', lambda q: q.tube([V(0, -0.2, 0.45), V(0.01, -0.2, 0.49)], [0.01, 0.008], seg=5), k, p)
        on_folk('', 'c_yellow', lambda q: q.lathe([(0.09, 0.67), (0.08, 0.76), (0, 0.77)], seg=16).lathe([(0.15, 0.665), (0.15, 0.678), (0, 0.68)], seg=18), k, p)
    folk('was_so_sure_this_year', 'c_green', 'denim', 0.74, -2.5, -170, 0.92, 'hair', 'short', ((-0.07, -0.18, 0.38), (0.07, -0.18, 0.38)), tiny)
    # the measuring: from the top of a stepladder
    x, y = 0.3, -1.98
    p, d = stand('stepladder', 'wood', x, y, (0.2, 0.26), 0.8, lambda q: [K.bar(q, V(e * 0.18, -0.25, 0), V(e * 0.14, 0.0, 0.78), 0.035, 0.03, side=X) or K.bar(q, V(e * 0.18, 0.25, 0), V(e * 0.14, 0.02, 0.78), 0.035, 0.03, side=X) for e in (-1, 1)] and [q.box(V(-0.16, -0.23 + 0.075 * i, 0.13 + 0.2 * i), V(0.16, -0.13 + 0.075 * i, 0.155 + 0.2 * i), 0) for i in range(3)] and q.box(V(-0.17, -0.165, 0.77), V(0.17, 0.165, 0.8), 0.006), 0, at=False)
    h = p

    def tape(p, k):
        q = Shape()
        pts = [V(-0.14, -0.2, 0.62), V(-0.3, -0.3, 0.6), V(-0.55, -0.32, 0.56)]
        for a, b in zip(pts, pts[1:]):
            R.quad(q, [(a + Z * 0.03) * k, (b + Z * 0.03) * k, (b - Z * 0.03) * k, (a - Z * 0.03) * k], Y)
            R.quad(q, [(a + Z * 0.03) * k, (b + Z * 0.03) * k, (b - Z * 0.03) * k, (a - Z * 0.03) * k], -Y)
        deco(p, 'yellow', q)
        on_folk('', 'yellow', lambda q: q.tube(*K.flowing([V(0.14, -0.2, 0.62), V(0.22, -0.1, 0.4), V(0.24, 0.06, 0.0), V(0.3, 0.12, -0.5), V(0.5, 0.18, -0.82)], 0.013, 5), seg=4), k, p)
    folk('measures_it', 'c_blue', 'brown', x, y, 175, 0.84, 'hair_b', 'short', ((-0.14, -0.2, 0.6), (0.14, -0.2, 0.6)), tape, h, GZ + GAP + 0.8)
    # and who has the other end of the tape
    p, d = stand('goat', 'yellow', -0.62, -2.2, (0.18, 0.27), 0.34, lambda q: q.tube(*K.flowing([V(0.03, -0.25, 0.4), V(0.1, -0.36, 0.26), V(0.02, -0.5, 0.03), V(-0.12, -0.56, 0.02), V(-0.06, -0.72, 0.02)], 0.016, 5), seg=4).tube(*K.flowing([V(-0.02, -0.25, 0.39), V(-0.08, -0.34, 0.3), V(-0.07, -0.42, 0.16)], 0.014, 4), seg=4), 72, at=(0, 0.06, 0.31))
    goat(d, Matrix.Scale(1.08, 4))
    # and here is why it doesn't stop
    def tea(p, k):
        on_folk('', 'blue', lambda q: q.blob(V(-0.06, -0.26, 0.42), (0.075, 0.075, 0.065), seg=12, rings=8).tube([V(-0.06, -0.31, 0.42), V(-0.06, -0.38, 0.45), V(-0.06, -0.41, 0.49)], [0.024, 0.016, 0.012], seg=6) and K.torus(q, V(-0.06, -0.19, 0.43), 0.04, 0.01, axis=X, seg=12, ring=5).blob(V(-0.06, -0.26, 0.49), (0.018,) * 3, seg=6, rings=4), k, p)
        on_folk('', 'brown', lambda q: q.tube(*K.flowing([V(-0.06, -0.41, 0.48), V(-0.06, -0.47, 0.38), V(-0.06, -0.49, 0.0)], [0.01, 0.012, 0.016], 4), seg=5), k, p)
        on_folk('', 'c_yellow', lambda q: q.lathe([(0.17, 0.1), (0.1, 0.3), (0.0, 0.31)], seg=16), k, p)
        on_folk('', 'c_red', lambda q: [q.blob(V(e * 0.12, 0.035, 0.665), (0.026,) * 3, seg=8, rings=5) for e in (-1, 1)], k, p)
    folk('gives_it_tea', 'c_red', 'paint', -2.22, -1.1, 140, 0.66, 'hair', 'tails', ((-0.06, -0.2, 0.42), (0.03, -0.13, 0.56)), tea)
    p, d = stand('tea_crate', 'crate', -2.72, -1.42, (0.24, 0.2), 0.32, lambda q: box_(q, 0.23, 0.18, 0.3), 25, at=(-0.1, 0.0, 0.3))
    d('blue', lambda q: [q.cyl(V(0.07 + 0.04 * i, 0.05 - 0.1 * i, 0.35), 0.045, 0.09, seg=10) for i in range(2)])
    text(p, 'black', 'GROEITHEE', at_((-2.72, -1.42, GZ + GAP), 25) @ V(0, -0.182, 0.16), at_((0, 0, 0), 25).to_3x3() @ -Y, 0.056, 0.006, 0.002)
    # for sale
    p, d = stand('for_sale', 'wood', 1.1, -3.38, (0.17, 0.165), 0.17, lambda q: q.box(V(-0.04, -0.03, 0), V(0.04, 0.03, 0.82), 0.006), -8, at=(-0.1, -0.1, 0.17))
    d('wood', lambda q: q.box(V(-0.15, -0.15, 0), V(0.15, 0.15, 0.17), 0.02))
    d('paint', lambda q: q.box(V(-0.38, -0.06, 0.48), V(0.38, -0.03, 0.9), 0.008))
    g = at_((1.1, -3.38, GZ + GAP), -8)
    text(p, 'red', 'TE KOOP', g @ V(0, -0.06, 0.78), g.to_3x3() @ -Y, 0.115, 0.006, 0.004)
    text(p, 'black', 'ZELF AFHALEN', g @ V(0, -0.06, 0.6), g.to_3x3() @ -Y, 0.066, 0.006, 0.002)


def waterfowl(q, o, t=0.0, k=1.0):
    into(q, lambda s: K.blend(s, [(V(0, 0.03, 0.08), (0.075, 0.13, 0.065)), (V(0, -0.09, 0.19), (0.032, 0.035, 0.08)), (V(0, -0.11, 0.25), (0.045, 0.05, 0.042))], 0.03), at_(o, t, k))


def left_side():
    """A pond with somebody new in it, the vegetable garden, the bees and the smallest house."""
    h = S.at(-3.5, -2.6)
    for m, r_, zz in (('mud', 1.08, 0.004), ('water', 1.0, 0.008)):
        q = Shape()
        n = 30
        pts = []
        for i in range(n):
            a = 2 * PI * i / n
            w = 1 + 0.07 * math.sin(3 * a + 1) + 0.05 * math.sin(5 * a)
            pts.append(V(-3.55 + 0.98 * r_ * w * math.cos(a), -2.62 + 0.68 * r_ * w * math.sin(a), GZ + zz))
        R.quad(q, pts, Z)
        decal(deco(h, m, q))
    q = Shape()
    r = random.Random(3)
    for a in (2.5, 2.7, 2.95, 3.2, 3.5, 0.6, 0.8):
        x, y = -3.55 + 1.02 * math.cos(a), -2.62 + 0.7 * math.sin(a)
        for _ in range(3):
            u, v, hh = x + r.uniform(-0.06, 0.06), y + r.uniform(-0.05, 0.05), r.uniform(0.35, 0.6)
            q.tube([V(u, v, GZ), V(u + 0.03, v, GZ + hh)], [0.008, 0.005], seg=4).cyl(V(u + 0.03, v, GZ + hh), 0.018, 0.09, seg=6)
    deco(h, 'brown', q)
    p, d = stand('rubber_duck', 'duck', -3.02, -2.78, (0.2, 0.2), 0.42, lambda q: q.box(V(-0.02, -0.02, 0.0), V(0.02, 0.02, 0.02), 0), 105, at=(0, -0.07, 0.4))
    duck(d, 1.0, (0, 0, 0))
    p, d = stand('admirers', 'white', -3.78, -2.58, (0.42, 0.2), 0.27, lambda q: [waterfowl(q, V(-0.27 + 0.29 * i, 0.03 * (-1) ** i, 0), 90) for i in range(3)], 14, at=(-0.27, 0, 0.14))
    d('beak', lambda q: [q.blob(V(-0.27 + 0.29 * i + 0.17, 0.03 * (-1) ** i, 0.24), (0.035, 0.022, 0.01), seg=7, rings=4) for i in range(3)])
    d('black', lambda q: [q.blob(V(-0.27 + 0.29 * i + 0.13, 0.03 * (-1) ** i + e * 0.038, 0.268), (0.008,) * 3, seg=5, rings=3) for i in range(3) for e in (-1, 1)])
    # cabbages, and carrots that somebody pulls at from below
    p, d = stand('vegetable_garden', 'mud_b', -4.17, 0.62, (0.36, 0.62), 0.17, lambda q: q.box(V(-0.36, -0.62, 0), V(0.36, 0.62, 0.09), 0.03) and [q.box(V(a - 0.1, -0.58, 0.05), V(a + 0.1, 0.58, 0.14), 0.045) for a in (-0.2, 0.2)], 0, at=(0.0, -0.45, 0.17))
    d('wood', lambda q: [q.box(V(-0.4, e * 0.63 - 0.02, 0), V(0.4, e * 0.63 + 0.02, 0.13), 0.004) for e in (-1, 1)] and [q.box(V(e * 0.38 - 0.02, -0.63, 0), V(e * 0.38 + 0.02, 0.63, 0.13), 0.004) for e in (-1, 1)] and q.box(V(-0.08, -0.5, 0.1), V(0.08, -0.4, 0.17), 0.01))
    for m, off in (('green', 0), ('leaf', 1)):
        d(m, lambda q: [cabbage(q, V(-0.2, -0.45 + 0.3 * i, 0.15), 0.115) for i in range(4) if i % 2 == off])
    d('leaf', lambda q: [K.leaf(q, V(0.2 + 0.04 * math.cos(a), -0.2 + 0.18 * i + 0.04 * math.sin(a), 0.25 - (0.09 if i == 1 else 0)), V(math.cos(a) * 0.05, math.sin(a) * 0.05, 0.11), V(-math.sin(a), math.cos(a), 0) * 0.025, 0.01) for i in range(5) for a in (0.3, 1.6, 2.8, 4.1, 5.3)])
    d('carrot', lambda q: [q.cyl(V(0.2, -0.2 + 0.18 * i, 0.15), 0.03, 0.04, seg=8) for i in range(5) if i != 1])
    # the bees
    p, d = stand('beehive', 'straw', -4.2, 1.82, (0.26, 0.24), 0.72, lambda q: [K.torus(q, V(0, 0, 0.24 + 0.075 * i), r_, 0.048, seg=20, ring=6) for i, r_ in enumerate((0.19, 0.195, 0.185, 0.16, 0.12, 0.06))] and q.lathe([(0.19, 0.2), (0.19, 0.45), (0.1, 0.6), (0, 0.64)], seg=16), 0, at=(0, 0, 0.66))
    d('wood', lambda q: q.box(V(-0.26, -0.22, 0.15), V(0.26, 0.22, 0.19), 0.006) and [q.box(V(a * 0.21 - 0.02, b * 0.17 - 0.02, 0), V(a * 0.21 + 0.02, b * 0.17 + 0.02, 0.16), 0) for a in (-1, 1) for b in (-1, 1)])
    d('black', lambda q: q.cyl(V(0, -0.235, 0.27), 0.04, 0.02, axis=Y, seg=10) and [q.blob(o, (0.012, 0.022, 0.012), seg=5, rings=4) for o in (V(-0.2, -0.3, 0.5), V(0.18, -0.34, 0.36), V(0.3, -0.15, 0.7), V(-0.05, -0.36, 0.3))])
    d('yellow', lambda q: [q.blob(o + Y * 0.014, (0.016, 0.016, 0.016), seg=6, rings=4) for o in (V(-0.2, -0.3, 0.5), V(0.18, -0.34, 0.36), V(0.3, -0.15, 0.7), V(-0.05, -0.36, 0.3))])
    # the smallest house on the farm, and it is taken
    x, y = -4.12, 2.95
    p, d = stand('outhouse', 'barn_b', x, y, (0.34, 0.34), 1.42, lambda q: [q.box(V(-0.34, -0.34, 0), V(0.34, 0.34, 1.4), 0.012)] and q.box(V(-0.3, -0.3, 1.38), V(0.3, 0.3, 1.42), 0), 0, at=False)
    d('trim', lambda q: q.box(V(-0.24, -0.355, 0.04), V(0.24, -0.33, 1.3), 0.004))
    d('barn', lambda q: q.box(V(-0.2, -0.365, 0.08), V(0.2, -0.34, 1.26), 0.004))
    text(p, 'black', '♥', V(x, y - 0.366, GZ + 1.02), -Y, 0.16, 0.006, 0.004)
    text(p, 'paint', 'BEZET', V(x, y - 0.368, GZ + 0.8), -Y, 0.075, 0.014, 0.002)
    d('gold', lambda q: q.blob(V(0.15, -0.385, 0.62), (0.02,) * 3, seg=7, rings=5))
    r2, d = put(p, 'outhouse_roof', 'tiles', (x, y, GZ + GAP + 1.42), (0.42, 0.42), 0.3, lambda q: q.prism([V(-0.42, -0.42, 0.0), V(-0.42, 0.42, 0.0), V(-0.42, 0.42, 0.06), V(-0.42, 0, 0.3), V(-0.42, -0.42, 0.06)], X * 0.84), at=(0, 0, 0.3))
    d('ridge', lambda q: q.cyl(V(0, 0, 0.3), 0.04, 0.88, axis=X, seg=10))
    p, d = beast(S.at(-3.5, 2.9), 'has_to_wait', 'pig', (-3.4, 3.12, GZ), 60, 1.1, belly=None, arms=((-0.06, -0.12, 0.17), (0.06, -0.12, 0.17)), nod=8)
    d('paint', lambda q: q.cyl(V(0.13, 0.05, 0.24), 0.05, 0.09, axis=X, seg=12))
    d('c_blue', lambda q: K.hoop(q, [(0.085, 0.25), (0.115, 0.24), (0.115, 0.3), (0.085, 0.3)], V(0, 0, 0.08), seg=14))


def cabbage(q, o, r):
    q.blob(o + Z * r * 0.4, (r * 0.62, r * 0.62, r * 0.55), seg=9, rings=6)
    for i in range(6):
        a = 2 * PI * i / 6
        K.leaf(q, o + V(math.cos(a), math.sin(a), 0.2) * r * 0.7, V(math.cos(a), math.sin(a), 0.75) * r * 0.55, V(-math.sin(a), math.cos(a), 0) * r * 0.55, 0.03)


def behind():
    """Behind the barn: who hasn't heard yet that everybody has moved."""
    # a cow looks in
    c = (-2.3, 3.2, GZ)
    p, d = put(S.at(-2.3, 3.2), 'cow_looks_in', 'cow', c, (0.25, 0.36), 0.84, lambda q: K.blend(q, [(V(0, 0.02, 0.56), (0.21, 0.33, 0.2)), (V(0, 0.18, 0.6), (0.19, 0.17, 0.18)), (V(0, -0.36, 0.74), (0.09, 0.16, 0.11)), (V(0, -0.54, 0.86), (0.095, 0.12, 0.1)), (V(0, -0.66, 0.8), (0.075, 0.07, 0.06))] + [(V(a, b, 0.22), (0.06, 0.065, 0.24)) for a in (-0.12, 0.12) for b in (-0.17, 0.24)], 0.05), 0, at=(0, 0.1, 0.77))
    d('black', lambda q: [q.blob(V(e * 0.13, a, b), (0.1, c_, c_ * 0.85), seg=12, rings=8) for e, a, b, c_ in ((1, 0.0, 0.62, 0.13), (1, 0.25, 0.56, 0.09), (-1, 0.12, 0.62, 0.15), (-1, -0.17, 0.58, 0.08))] and [q.blob(V(a, b, 0.025), (0.055, 0.065, 0.035), seg=8, rings=5) for a in (-0.12, 0.12) for b in (-0.18, 0.23)] and [q.blob(V(e * 0.055, -0.6, 0.9), (0.012,) * 3, seg=6, rings=4) for e in (-1, 1)])
    d('piglet', lambda q: q.blob(V(0, -0.715, 0.79), (0.07, 0.035, 0.05), seg=10, rings=6).blob(V(0, 0.12, 0.37), (0.1, 0.12, 0.07), seg=10, rings=6) and [q.cyl(V(a, b, 0.29), 0.017, 0.06, seg=6) for a in (-0.04, 0.04) for b in (0.08, 0.16)])
    d('cream', lambda q: [q.tube([V(e * 0.06, -0.5, 0.94), V(e * 0.12, -0.5, 0.99), V(e * 0.12, -0.51, 1.05)], [0.018, 0.014, 0.004], seg=6) for e in (-1, 1)])
    d('cow', lambda q: [q.blob(V(e * 0.125, -0.48, 0.9), (0.055, 0.02, 0.03), seg=7, rings=5) for e in (-1, 1)] and q.tube(*K.flowing([V(0, 0.36, 0.68), V(0.02, 0.42, 0.55), V(0.05, 0.42, 0.32)], [0.022, 0.016, 0.012], 3), seg=5))
    d('brown', lambda q: q.blob(V(0.055, 0.42, 0.28), (0.028, 0.028, 0.055), seg=7, rings=5))
    # what they couldn't take
    x, y = -0.35, 3.15
    p, d = stand('moving_box', 'crate', x, y, (0.27, 0.22), 0.36, lambda q: q.box(V(-0.27, -0.22, 0), V(0.27, 0.22, 0.36), 0.01), 172, at=False)
    d('onion', lambda q: q.box(V(-0.272, -0.03, 0.02), V(0.272, 0.03, 0.363), 0))
    text(p, 'black', 'KIPPEN', at_((x, y, GZ + GAP), 172) @ V(0, -0.221, 0.2), at_((0, 0, 0), 172).to_3x3() @ -Y, 0.1, 0.006, 0.003)
    q, d = put(p, 'moving_box', 'crate', (x + 0.03, y, GZ + GAP + 0.36), (0.22, 0.18), 0.28, lambda q: q.box(V(-0.21, -0.17, 0), V(0.21, 0.17, 0.27), 0.01), 190, at=(-0.1, 0.05, 0.28))
    d('onion', lambda q: q.box(V(-0.212, -0.025, 0.02), V(0.212, 0.025, 0.274), 0))
    text(q, 'black', 'HOOI', at_((x + 0.03, y, GZ + GAP * 2 + 0.36), 190) @ V(0, -0.171, 0.14), at_((0, 0, 0), 190).to_3x3() @ -Y, 0.09, 0.006, 0.003)
    # the dung heap, with the one who runs the place on top
    x, y = 1.42, 3.12
    p, d = stand('dung_heap', 'dung', x, y, (0.46, 0.36), 0.42, lambda q: K.blend(q, [(V(0, 0, 0.08), (0.48, 0.36, 0.18)), (V(0.02, 0.0, 0.24), (0.27, 0.22, 0.17))], 0.07), 0, at=False)
    d('straw_b', lambda q: [q.cyl(V(0.4 * math.cos(a) * r_, 0.3 * math.sin(a) * r_, 0.12 + 0.28 * (1 - r_)), 0.008, 0.2, axis=V(math.sin(a * 3), math.cos(a * 2), 0.4), seg=3) for a, r_ in ((i * 1.7, 0.45 + 0.5 * ((i * 7) % 10) / 10) for i in range(18))])
    d('wood', lambda q: q.tube([V(-0.32, 0.1, 0.12), V(-0.42, 0.2, 0.85)], [0.014] * 2, seg=5))
    d('white', lambda q: [q.tube(*K.flowing([V(a, 0.1 * a, 0.45), V(a + 0.04, 0.0, 0.6), V(a - 0.02, 0.02, 0.74), V(a + 0.03, 0, 0.88)], [0.008, 0.014, 0.012, 0.004], 3), seg=5) for a in (-0.22, 0.26)])
    r_, d = put(p, 'rooster', 'hen', (x, y, GZ + GAP + 0.41), (0.17, 0.17), 0.42, lambda q: K.blend(q, [(V(0, 0.02, 0.18), (0.085, 0.12, 0.085)), (V(0, -0.08, 0.31), (0.045, 0.045, 0.09))], 0.03), 150, at=(0, 0.03, 0.27))
    d('red', lambda q: [q.blob(V(0, -0.12 + 0.032 * i, 0.42 - 0.006 * abs(i - 1)), (0.013, 0.022, 0.035), seg=6, rings=4) for i in range(3)] and q.blob(V(0, -0.125, 0.28), (0.014, 0.014, 0.034), seg=6, rings=4))
    d('beak', lambda q: q.cyl(V(0, -0.145, 0.35), 0.018, 0.05, axis=-Y, r2=0.002, seg=6) and [q.tube([V(e * 0.035, 0.02, 0.11), V(e * 0.035, 0.01, 0.01), V(e * 0.035, -0.04, 0.006)], [0.01] * 3, seg=4) for e in (-1, 1)])
    for i, m in enumerate(('tractor', 'autumn_b', 'autumn_c')):
        d(m, lambda q: q.tube(*K.flowing([V(0.02 * (i - 1), 0.1, 0.22), V(0.03 * (i - 1), 0.2, 0.38 - 0.04 * i), V(0.04 * (i - 1), 0.28, 0.34 - 0.07 * i), V(0.04 * (i - 1), 0.31, 0.2 - 0.05 * i)], [0.03, 0.026, 0.02, 0.005], 3), seg=6))
    d('black', lambda q: [q.blob(V(e * 0.035, -0.11, 0.365), (0.009,) * 3, seg=5, rings=4) for e in (-1, 1)])
    # a scarecrow with friends
    x, y = 2.75, 2.95
    p, d = stand('scarecrow', 'wood', x, y, (0.19, 0.18), 1.12, lambda q: q.cyl(V(0, 0.03, 0.5), 0.022, 1.0, seg=7).cyl(V(0, 0.03, 0.72), 0.018, 1.0, axis=X, seg=6), 200, at=(0, 0.02, 1.12))
    d('c_blue', lambda q: q.lathe([(0.14, 0.34), (0.12, 0.62), (0.09, 0.78), (0, 0.8)], seg=12).cyl(V(0, 0.03, 0.72), 0.055, 0.72, axis=X, seg=8))
    d('crate', lambda q: q.blob(V(0, 0.0, 0.9), (0.095, 0.095, 0.11), seg=12, rings=8))
    d('straw', lambda q: [q.cyl(V(e * (0.38 + 0.02 * (i % 3)), 0.03, 0.72), 0.009, 0.16, axis=V(e, math.sin(i * 2.2) * 0.5, math.cos(i * 2.2) * 0.5), seg=3) for e in (-1, 1) for i in range(7)] and [q.cyl(V(0.12 * math.cos(a), 0.12 * math.sin(a), 0.3), 0.009, 0.14, axis=V(math.cos(a) * 0.3, math.sin(a) * 0.3, -1), seg=3) for a in (2 * PI * i / 9 for i in range(9))])
    d('brown', lambda q: q.lathe([(0.18, 0.96), (0.18, 0.98), (0.1, 0.985), (0.075, 1.12), (0, 1.13)], seg=16))
    d('black', lambda q: [q.blob(V(e * 0.035, -0.088, 0.92), (0.014,) * 3, seg=6, rings=4) for e in (-1, 1)] and q.tube([V(-0.05, -0.085, 0.86), V(0, -0.095, 0.845), V(0.05, -0.085, 0.86)], [0.006] * 3, seg=4))
    d('crow', lambda q: [K.blend(q, [(V(e * 0.36, 0.05, 0.83), (0.05, 0.085, 0.055)), (V(e * 0.36, -0.03, 0.91), (0.038, 0.04, 0.038))], 0.026) for e in (-1, 1)])
    d('beak', lambda q: [q.cyl(V(e * 0.36, -0.085, 0.905), 0.014, 0.05, axis=-Y, r2=0.002, seg=5) for e in (-1, 1)])
    d('red', lambda q: q.box(V(-0.42, -0.02, 0.86), V(-0.3, 0.0, 0.88), 0.003))
    # bales, and the cat that comes with them
    x, y = 3.95, 2.85
    a, _ = bale(S.at(x, y), V(x - 0.2, y + 0.1, GZ), 4, 0.36, 0.26, 0.38, at=(0.12, 0, 0.38))
    b, _ = bale(S.at(x, y), V(x + 0.28, y - 0.5, GZ), 82, 0.36, 0.26, 0.38, at=False)
    c, _ = bale(a, V(x - 0.05, y + 0.12, GZ + GAP + 0.38), -6, 0.33, 0.24, 0.36, at=(-0.2, -0.08, 0.36))
    anchor(b, V(x + 0.28, y - 0.42, GZ + GAP + 0.38), Z)
    K.cat(B, 'cat', V(x + 0.28, y - 0.42, GZ + 2 * GAP + 0.38), -30, 'cat', 'white', 'curl', 1.05)


def right_side():
    """An apple tree in its autumn colours, and the fourteenth pan of soup."""
    x, y = 3.55, 1.05
    t = part('tree', 'bark', solid(V(x - 0.17, y - 0.17, GZ + GAP), V(x + 0.17, y + 0.17, 3.152), lambda q: q.tube(*K.flowing([V(x, y, GZ + GAP + 0.0), V(x + 0.02, y, 2.1), V(x - 0.03, y + 0.02, 2.6), V(x, y, 3.0)], [0.2, 0.14, 0.12, 0.13], 3), seg=10) and [q.tube(*K.flowing([V(x, y, 2.55), V(x + a, y + b, 2.95), V(x + 1.7 * a, y + 1.7 * b, 3.4)], [0.09, 0.07, 0.04], 3), seg=7) for a, b in ((0.3, 0.1), (-0.3, 0.05), (0.02, -0.28), (0.0, 0.3))]))
    anchor(S.at(x, y), V(x, y, GZ), Z)
    anchor(t, V(x, y, 3.152), Z)
    deco(t, 'crow', Shape().cyl(V(x - 0.01, y - 0.14, 2.35), 0.06, 0.03, axis=Y, seg=12))
    r = random.Random(17)
    for i, (c, rad) in enumerate(((V(x - 0.42, y - 0.1, 3.5), (0.66, 0.7, 0.47)), (V(x + 0.44, y - 0.05, 3.54), (0.62, 0.68, 0.47)), (V(x, y + 0.05, 4.16), (0.68, 0.64, 0.5)))):
        f = Fine()
        hx, hy, hz = (0.44, 0.45, 0.34) if i < 2 else (0.45, 0.42, 0.312)
        f.px.box(*((V(x - 0.94, c.y - hy, 3.16), V(x + 0.2, c.y + hy, 3.84)) if i == 0 else (V(x + 0.22, c.y - hy, 3.16), V(x + 0.94, c.y + hy, 3.84)) if i == 1 else (c - V(hx, hy, hz), c + V(hx, hy, hz))))
        f.look(lambda q: q.blob(c, tuple(v * 0.86 for v in rad), seg=12, rings=8))
        p = part('crown', 'autumn', f)
        lv = [Shape(), Shape(), Shape()]
        K.foliage(lv, [(c, rad), (c + V(0.15 * (i - 1), 0.1, 0.12), tuple(v * 0.8 for v in rad))], 400, 0.1, r, (0.45, 0.3, 0.25), 0.15)
        for m, q in zip(('autumn', 'autumn_b', 'autumn_c'), lv):
            deco(p, m, q)
        q = Shape()
        for _ in range(9):
            a, b = r.uniform(0, 6.3), r.uniform(-0.8, 0.5)
            q.blob(c + V(math.cos(a) * math.cos(b) * rad[0], math.sin(a) * math.cos(b) * rad[1], math.sin(b) * rad[2]) * 1.02, (0.05,) * 3, seg=8, rings=6)
        deco(p, 'red', q)
        if i < 2:
            scr(p, V(x + (0.94 if i else -0.94), c.y, c.z - 0.02), X * (1 if i else -1), True)
            anchor(p, V(x + (0.38 if i else -0.28), y, 3.84), Z) if not i else anchor(p, V(x + 0.26, y, 3.84), Z)
        else:
            scr(p, c + Z * hz, Z, True)
    # the picker, whose basket is under somebody else's management
    p, d = stand('ladder', 'wood', x - 0.95, y - 0.86, (0.2, 0.17), 1.5, lambda q: [K.bar(q, V(e * 0.16, -0.12, 0), V(e * 0.12, 0.14, 1.9), 0.035, 0.03, side=X) for e in (-1, 1)] and [q.cyl(V(0, -0.1 + 0.031 * i, 0.16 + 0.22 * i), 0.014, 0.32, axis=X, seg=6) for i in range(8)], 215, at=False)
    K.human(B, p, at_((x - 0.95, y - 0.86, GZ + GAP), 215) @ Matrix.Translation(V(0, -0.14, 1.02)) @ Matrix.Rotation(PI, 4, 'Z') @ Matrix.Scale(1.25, 4), 'c_yellow', legs=None, hair='hair', style='bun', arms=((-0.14, -0.2, 0.42), (0.16, -0.18, 0.2)))
    d('denim', lambda q: [q.tube([V(e * 0.07, -0.14, 1.08), V(e * 0.08, -0.17, 0.82), V(e * 0.08, -0.12, 0.62 + 0.11 * (e > 0))], [0.075, 0.06, 0.05], seg=8) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.08, -0.1, 0.58 + 0.11 * (e > 0)), (0.045, 0.085, 0.035), seg=8, rings=5) for e in (-1, 1)])
    B.scr(p, at_((x - 0.95, y - 0.86, GZ + GAP), 215) @ V(0, -0.16, 1.5), Z, True)
    p, d = stand('apple_basket', 'straw_b', x + 0.55, y - 0.85, (0.24, 0.22), 0.56, lambda q: K.hoop(q, [(0.15, 0), (0.2, 0.22), (0.18, 0.22), (0.13, 0.02)], seg=20).cyl(V(0, 0, 0.02), 0.15, 0.04, seg=18), 20, at=(0, 0.0, 0.52))
    d('red', lambda q: [q.blob(V(0.14 * math.cos(a) * r_, 0.14 * math.sin(a) * r_, 0.2), (0.05,) * 3, seg=8, rings=6) for a, r_ in ((i * 2.4, math.sqrt(i / 9)) for i in range(10))])
    d('hedgehog', lambda q: q.blob(V(0, -0.04, 0.33), (0.1, 0.12, 0.1), seg=12, rings=8).cyl(V(0, -0.17, 0.32), 0.05, 0.1, axis=-Y, r2=0.014, seg=8))
    d('spine', lambda q: [q.cyl(V(0, 0.01, 0.35) + V(math.cos(a) * math.cos(b) * 0.11, math.sin(a) * math.cos(b) * 0.12, math.sin(b) * 0.12), 0.014, 0.07, axis=V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b) + 0.5, math.sin(b)), r2=0.002, seg=4) for a, b in ((i * 2.4, 0.05 + 1.35 * i / 44) for i in range(44)) if math.sin(a) > -0.55 or b > 0.9])
    d('black', lambda q: q.blob(V(0, -0.225, 0.325), (0.015,) * 3, seg=6, rings=4) and [q.blob(V(e * 0.035, -0.145, 0.355), (0.01,) * 3, seg=5, rings=4) for e in (-1, 1)])
    # soup. Again
    x, y = 3.5, -0.95
    p, d = stand('soup_stall', 'wood', x, y, (0.52, 0.24), 0.56, lambda q: q.box(V(-0.52, -0.24, 0.5), V(0.52, 0.24, 0.56), 0.012) and [q.box(V(a * 0.46 - 0.03, b * 0.18 - 0.03, 0), V(a * 0.46 + 0.03, b * 0.18 + 0.03, 0.52), 0) for a in (-1, 1) for b in (-1, 1)], 0, at=(0.42, 0.02, 0.56))
    d('barn', lambda q: q.box(V(-0.5, -0.25, 0.16), V(0.5, -0.225, 0.5), 0.006))
    text(p, 'trim', 'SOEP', V(x - 0.02, y - 0.25, GZ + GAP + 0.38), -Y, 0.14, 0.01, 0.004)
    text(p, 'trim', 'ALWEER', V(x - 0.02, y - 0.25, GZ + GAP + 0.23), -Y, 0.075, 0.008, 0.002)
    d('blue', lambda q: [q.lathe([(0.04, 0), (0.08, 0.05), (0.065, 0.05), (0, 0.03)], V(0.25, 0.02, 0.56 + 0.045 * i), seg=12) for i in range(4)])
    p2, d = put(p, 'soup_pan', 'copper', (x - 0.2, y, GZ + GAP + 0.56), (0.24, 0.2), 0.32, lambda q: q.lathe([(0.0, 0), (0.18, 0), (0.21, 0.04), (0.21, 0.27), (0.23, 0.28), (0.2, 0.28), (0.19, 0.22), (0, 0.22)], seg=24), at=(0, 0, 0.28))
    d('pumpkin', lambda q: q.cyl(V(0, 0, 0.225), 0.19, 0.012, seg=20))
    d('black', lambda q: [K.torus(q, V(e * 0.225, 0, 0.2), 0.045, 0.012, axis=Y, seg=12, ring=5) for e in (-1, 1)])
    d('wood_b', lambda q: q.tube([V(0.05, 0.03, 0.2), V(0.16, 0.08, 0.5)], [0.016, 0.012], seg=6))

    def wife(p, k):
        K.apron(B, p, 'paint', k)
        on_folk('', 'steel', lambda q: q.tube([V(0.17, -0.2, 0.46), V(0.18, -0.24, 0.62)], [0.01] * 2, seg=5).blob(V(0.18, -0.25, 0.64), (0.035, 0.035, 0.022), seg=8, rings=5), k, p)
    folk('makes_the_soup', 'c_blue', 'navy', x - 0.12, y + 0.44, 0, 0.92, 'hair_c', 'bun', ((-0.16, -0.18, 0.42), (0.17, -0.2, 0.46)), wife)

    def full(p, k):
        on_folk('', 'blue', lambda q: q.lathe([(0.035, 0), (0.07, 0.045), (0.058, 0.045), (0, 0.028)], V(-0.12, -0.21, 0.4), seg=12), k, p)
        on_folk('', 'pumpkin', lambda q: q.cyl(V(-0.12, -0.21, 0.435), 0.055, 0.008, seg=12), k, p)
    folk('has_had_enough', 'c_yellow', 'brown', 4.35, -0.78, -62, 0.84, 'hair_b', 'long', ((-0.12, -0.19, 0.38), (0.17, -0.1, 0.5)), full)


# ===================================================================== under the ground =====================================================================
def market():
    """The market hall of the voles: whatever hangs from the ceiling is for sale."""
    z, y = 0.6, -YY + 0.24
    goods = (('WORTELS', 'carrot', 'c_red'), ('BIETEN', 'beet', 'c_blue'), ('UIEN', 'onion', 'c_yellow'), ('PER PLAK', 'pumpkin', 'c_green'), (None, None, 'plum'), ('SOEP', 'copper', 'c_red'))
    for i, x in enumerate((-3.95, -3.1, -2.25, -0.98, -0.12, 0.76)):
        nm, m, coat = goods[i]
        h = SOIL['front', 0 if i < 3 else 1]
        p, g, d = R.in_den(B, h, 'vole_' + (nm or 'customer').lower().replace(' ', '_'), 'vole', V(x, y, z), 0.2, 0 if nm else 34, 0.78, 'vole', 0.21, 0.52, arms=((-0.15, -0.12, 0.3), (0.17, -0.12, 0.42 if i % 2 else 0.3)))
        d(coat, lambda q: K.hoop(q, [(0.085, 0.27), (0.112, 0.255), (0.112, 0.3), (0.085, 0.31)], V(0, 0, 0.06), seg=14))
        if nm:
            d('wood', lambda q: q.box(V(-0.26, -0.24, 0.0), V(0.26, -0.13, 0.17), 0.008))
            f = {'carrot': lambda q, u: q.cyl(V(u, -0.18, 0.2), 0.03, 0.15, axis=V(0.2, -1, 0), r2=0.004, seg=7), 'beet': lambda q, u: q.blob(V(u, -0.18, 0.21), (0.042,) * 3, seg=8, rings=6), 'onion': lambda q, u: q.blob(V(u, -0.18, 0.205), (0.036, 0.036, 0.04), seg=8, rings=6),
                 'pumpkin': lambda q, u: q.prism([V(u - 0.035, -0.24, 0.17), V(u + 0.035, -0.24, 0.17), V(u, -0.12, 0.17)], Z * 0.06), 'copper': lambda q, u: q.lathe([(0.03, 0.17), (0.045, 0.23), (0, 0.23)], V(u, -0.18, 0), seg=9)}[m]
            d(m, lambda q: [f(q, -0.2 + 0.1 * j) for j in range(5) if j != 2 or m != 'pumpkin'])
            text(p, 'paint', nm, g @ V(0, -0.24 * 0.78 - 0.002, 0.112 * 0.78), -Y, 0.06 if len(nm) < 7 else 0.052, 0.006, 0.002)
        else:
            d('straw_b', lambda q: q.lathe([(0.07, 0.12), (0.1, 0.24), (0.085, 0.24), (0, 0.16)], V(-0.15, -0.14, 0), seg=12))
            d('carrot', lambda q: q.cyl(V(-0.12, -0.14, 0.27), 0.022, 0.14, axis=V(0.3, 0, -1), r2=0.004, seg=6).cyl(V(-0.17, -0.12, 0.27), 0.022, 0.14, axis=V(-0.3, 0, -1), r2=0.004, seg=6))
    # the ceiling, with the stock
    r = random.Random(8)
    for i in range(2):
        h = SOIL['front', i]
        a = (-4.2, -1.2)[i]
        for j in range(6):
            x = a + 0.43 * j + r.uniform(-0.05, 0.05)
            yy, zz = -YY + 0.5, 1.23 - 0.1 * abs(j - 2.5) ** 2 / 6
            m = ('carrot', 'beet', 'onion')[j % 3] if i == 0 else ('onion', 'carrot')[j % 2]
            q = Shape()
            if m == 'carrot':
                q.cyl(V(x, yy, zz - 0.08), 0.04, 0.2, axis=-Z, r2=0.005, seg=8)
            else:
                q.blob(V(x, yy, zz - 0.04), (0.06, 0.06, 0.06), seg=9, rings=6).cyl(V(x, yy, zz - 0.12), 0.012, 0.08, axis=-Z, r2=0.002, seg=5)
            deco(h, m, q)
    # under the tractor
    h = SOIL['front', 2]
    p, g, d = R.in_den(B, h, 'lives_under_the_tractor', 'mole', V(2.78, y, z), 0.2, 12, 0.85, 'mole', 0.24, 0.56, belly='pink', arms=((-0.13, -0.05, 0.5), (0.13, -0.05, 0.5)))
    d('yellow', lambda q: q.lathe([(0.125, 0.5), (0.12, 0.56), (0.07, 0.62), (0, 0.635)], seg=16).lathe([(0.155, 0.495), (0.155, 0.51), (0, 0.51)], seg=18))
    d('soil_c', lambda q: [q.blob(o, (0.03,) * 3, seg=6, rings=4) for o in (V(-0.2, -0.1, 0.62), V(0.22, -0.05, 0.4), V(0.12, -0.18, 0.02), V(-0.22, -0.12, 0.02))])
    deco(h, 'crate', Shape().box(V(3.97, -YY - 0.03, 0.86), V(4.63, -YY + 0.01, 1.08), 0.008).box(V(4.27, -YY - 0.02, 0.62), V(4.33, -YY + 0.01, 0.9), 0.004))
    text(h, 'red', 'ZACHTJES!', V(4.3, -YY - 0.031, 0.97), -Y, 0.088, 0.008, 0.003)
    # who pulls at the carrots, and who has asked to be woken in April
    p, g, d = R.in_den(B, SOIL['left'], 'pulls_from_below', 'mole', V(X0 + 0.24, -0.45, z), 0.2, -90, 0.8, 'mole', 0.24, 0.52, belly='pink', arms=((-0.06, -0.1, 0.55), (0.06, -0.1, 0.55)), nod=-18)
    d('carrot', lambda q: q.cyl(V(0, -0.1, 0.64), 0.045, 0.34, axis=-Z, r2=0.008, seg=9))
    p, g, d = K.den(B, SOIL['right'], 'until_april', 'wood', V(X1 - 0.24, -0.44, z), 0.38, 0.2, lambda q: q.box(V(-0.4, -0.12, 0.06), V(0.4, 0.2, 0.12), 0.01) and [q.box(V(e * 0.4 - 0.02, -0.14, 0), V(e * 0.4 + 0.02, 0.22, 0.34), 0.006) for e in (-1, 1)], 90, 0.44)
    d('c_red', lambda q: q.blob(V(0.1, 0.04, 0.17), (0.28, 0.17, 0.09), seg=14, rings=8))
    d('paint', lambda q: q.box(V(-0.38, -0.08, 0.12), V(-0.18, 0.16, 0.19), 0.03).box(V(0.02, -0.17, 0.12), V(0.18, -0.15, 0.27), 0.004))
    d('hedgehog', lambda q: q.blob(V(-0.22, 0.03, 0.23), (0.08, 0.075, 0.07), seg=10, rings=7).cyl(V(-0.22, -0.06, 0.23), 0.035, 0.08, axis=-Y, r2=0.012, seg=7))
    d('spine', lambda q: [q.cyl(V(-0.24, 0.05, 0.24) + V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)) * 0.075, 0.012, 0.06, axis=V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)), r2=0.002, seg=4) for a, b in ((i * 2.4, 0.1 + 1.3 * i / 26) for i in range(26)) if math.sin(a) > -0.4 or b > 1])
    d('black', lambda q: q.blob(V(-0.22, -0.105, 0.232), (0.013,) * 3, seg=6, rings=4) and [q.tube([V(-0.22 + e * 0.03 - 0.012, -0.045, 0.252), V(-0.22 + e * 0.03 + 0.012, -0.045, 0.252)], [0.005] * 2, seg=4) for e in (-1, 1)])
    text(p, 'black', 'APRIL', g @ V(0.1, -0.171, 0.195), X, 0.045, 0.004, 0.001)


def secret():
    """Right under the pumpkin: this is why."""
    z = BZ
    F = lambda x, y: S.at(x, y, 'crate')
    top = AZ0 - GAP
    # its bottom, on a trestle, with a piece out of it
    p, d = put(F(P.x, P.y), 'trestle', 'wood_b', (P.x, P.y, z), (0.42, 0.42), 0.42, lambda q: q.box(V(-0.42, -0.42, 0.36), V(0.42, 0.42, 0.42), 0.01) and [q.box(V(a * 0.34 - 0.04, b * 0.34 - 0.04, 0), V(a * 0.34 + 0.04, b * 0.34 + 0.04, 0.37), 0.006) for a in (-1, 1) for b in (-1, 1)] and [q.box(V(-0.36, b * 0.34 - 0.02, 0.14), V(0.36, b * 0.34 + 0.02, 0.2), 0) for b in (-1, 1)], at=False)
    zb = z + GAP + 0.42 + GAP
    f = Fine()
    f.px.cyl(V(P.x, P.y, (zb + top) / 2), 0.8, top - zb, seg=16)

    def bottom(q):
        A = K.span(-58, 272, 34)        # a slice is out, in front
        k = lambda t: 0.93 + 0.07 * abs(math.sin(8 * t * D2R)) ** 0.6
        rows = [(0.05, 0.0), (0.5, 0.0), (0.74, 0.08), (0.9, 0.24), (0.96, top - zb), (0.05, top - zb)]
        K.loft(q, [[V(P.x + math.cos(t * D2R) * r * k(t), P.y + math.sin(t * D2R) * r * k(t), zb + h) for r, h in rows] for t in A], True)
    f.look(bottom)
    b = part('bottom_of_the_pumpkin', 'pumpkin', f)
    anchor(p, V(P.x, P.y, zb - GAP), Z)
    anchor(b, V(P.x - 0.1, P.y + 0.3, top), Z)
    q = Shape()
    for t in (-58.4, 272.4):
        e = V(math.cos(t * D2R), math.sin(t * D2R), 0)
        pts = [V(P.x, P.y, zb + h) + e * r for r, h in ((0.06, 0.02), (0.48, 0.02), (0.68, 0.09), (0.83, 0.24), (0.88, top - zb - 0.02), (0.06, top - zb - 0.02))]
        n = V(-e.y, e.x, 0) * (-1 if t < 0 else 1)
        R.quad(q, [v + n * 0.003 for v in pts], n)
    decal(deco(b, 'flesh', q))
    # the saw, with a vole at either end
    c = V(P.x + 0.28, P.y - 1.06, z)
    for s in (-1, 1):
        o = c + V(s * 0.62, 0.1, 0)
        p, d = R.pet(B, 'sawyer', 'vole', o + Z * GAP, 90 * -s, 1.05, F(o.x, o.y), 'vole', arms=((-0.05, -0.2, 0.34), (0.06, -0.2, 0.34)), nod=6)
        d('c_red' if s < 0 else 'c_blue', lambda q: K.hoop(q, [(0.085, 0.27), (0.112, 0.255), (0.112, 0.3), (0.085, 0.31)], V(0, 0, 0.06), seg=14))
        d('yellow', lambda q: q.lathe([(0.12, 0.52), (0.115, 0.57), (0.07, 0.61), (0, 0.62)], seg=14))
        if s < 0:                       # the saw belongs to one of them
            d('steel', lambda q: q.prism([V(0, -0.24, 0.37), V(0, -0.96, 0.37)] + [V(0, -0.96 + 0.72 * i / 24, 0.27 + 0.022 * (i % 2)) for i in range(25)], X * 0.01))
            d('wood', lambda q: [q.cyl(V(0, yy, 0.36), 0.022, 0.16, seg=7) for yy in (-0.21, -0.99)])
    # the slices
    p, d = put(F(0.72, 0.75), 'cart', 'wood', (0.72, 0.62, z), (0.26, 0.36), 0.5, lambda q: q.box(V(-0.26, -0.36, 0.15), V(0.26, 0.36, 0.2), 0.01) and [q.box(V(e * 0.25 - 0.015, -0.36, 0.2), V(e * 0.25 + 0.015, 0.36, 0.3), 0) for e in (-1, 1)], 0, at=(0, 0.16, 0.48))
    d('rubber', lambda q: [q.cyl(V(e * 0.28, a, 0.1), 0.1, 0.04, axis=X, seg=14) for e in (-1, 1) for a in (-0.24, 0.24)])
    d('pumpkin', lambda q: [q.prism([V(-0.2, 0.32 - 0.02 * i, 0.2 + 0.095 * i), V(0.2, 0.32 - 0.02 * i, 0.2 + 0.095 * i), V(0.0, -0.3 - 0.0 * i, 0.2 + 0.095 * i)], Z * 0.085) for i in range(3)])
    d('flesh', lambda q: [q.prism([V(-0.16, 0.27 - 0.02 * i, 0.2 + 0.095 * i + 0.083), V(0.16, 0.27 - 0.02 * i, 0.2 + 0.095 * i + 0.083), V(0.0, -0.24, 0.2 + 0.095 * i + 0.083)], Z * 0.008) for i in range(3)])
    # who keeps the books, and who catches the tea
    p, d = R.pet(B, 'bookkeeper', 'vole', V(-2.2, 0.75, z + GAP), 70, 1.05, F(-2.2, 0.75), 'vole', arms=((-0.1, -0.2, 0.3), (0.08, -0.2, 0.32)))
    d('wood', lambda q: q.box(V(-0.22, -0.34, 0.2), V(0.22, -0.14, 0.24), 0.008) and [q.box(V(e * 0.18 - 0.02, -0.3, 0), V(e * 0.18 + 0.02, -0.18, 0.21), 0) for e in (-1, 1)])
    d('paint', lambda q: q.box(V(-0.14, -0.31, 0.24), V(0.1, -0.18, 0.256), 0.002))
    d('gold', lambda q: [q.cyl(V(0.16, -0.24, 0.25 + 0.014 * i), 0.035, 0.012, seg=10) for i in range(4)])
    d('green', lambda q: K.hoop(q, [(0.108, 0.5), (0.12, 0.5), (0.12, 0.535), (0.108, 0.535)], seg=16).blob(V(0, -0.115, 0.505), (0.09, 0.06, 0.008), seg=10, rings=4))
    p, d = R.pet(B, 'catches_the_tea', 'vole', V(-2.15, -0.95, z + GAP), 30, 1.05, F(-2.15, -0.95), 'vole', arms=((-0.06, -0.16, 0.34), (0.06, -0.16, 0.34)))
    d('blue', lambda q: q.lathe([(0.035, 0), (0.055, 0.08), (0.045, 0.08), (0, 0.06)], V(0, -0.2, 0.32), seg=12))
    d('brown', lambda q: q.tube([V(0, -0.2, 0.38), V(0.0, -0.2, 0.8)], [0.012, 0.007], seg=5))
    d('plum', lambda q: K.hoop(q, [(0.085, 0.27), (0.112, 0.255), (0.112, 0.3), (0.085, 0.31)], V(0, 0, 0.06), seg=14))
    p, d = put(F(-1.5, 1.6), 'barrel', 'wood', (-1.45, 1.7, z), (0.2, 0.2), 0.52, lambda q: q.lathe([(0.0, 0), (0.17, 0), (0.21, 0.15), (0.21, 0.35), (0.17, 0.5), (0.15, 0.5), (0.15, 0.46), (0, 0.46)], seg=20), at=(0, 0, 0.46))
    d('steel', lambda q: [K.torus(q, V(0, 0, zz), 0.203, 0.012, seg=20, ring=5) for zz in (0.12, 0.38)])
    d('brown', lambda q: q.cyl(V(0, 0, 0.462), 0.148, 0.012, seg=16))
    text(p, 'black', 'THEE', V(-1.45, 1.7 - 0.214, z + GAP + 0.25), -Y, 0.1, 0.012, 0.002)
    # what it says on the wall
    text(SOIL['back'], 'paint', 'NIET ALLES TEGELIJK', V(-0.75, RY1 - 0.012, 1.08), -Y, 0.15, 0.012, 0.004, 1.08)
    text(SOIL['back'], 'paint', 'ANDERS VALT HET OP', V(-0.75, RY1 - 0.012, 0.88), -Y, 0.085, 0.01, 0.002, 1.05)
    # props
    for x, y in ((-2.33, -1.5), (0.83, -1.5), (0.9, 1.85), (-2.4, 1.85)):
        p = part('pit_prop', 'bark', Fine().cyl(V(x, y, (z + GAP + top) / 2), 0.165, top - z - GAP, seg=14))
        deco(p, 'wood', Shape().box(V(x - 0.2, y - 0.14, top - 0.09), V(x + 0.2, y + 0.14, top), 0.008))
        anchor(F(x, y), V(x, y, z), Z)
        anchor(p, V(x, y, top), Z)


for step in (foundation, soils, ground, pumpkin, hat, barn, downstairs, more_kitchen, upstairs, in_the_barn, tractor, jury, left_side, behind, right_side, market, secret):
    step()
K.fewer_shades((('black', 'rubber'), ('paint', 'white', 'cream'), ('red', 'c_red'), ('wood', 'crate')))
B.join()
print('made lighter:', lighter())
print('faces nobody sees:', K.cull_hidden())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.09, base=0.95, grain={'wood': ((9, 9, 1.5), 0.12), 'barn': ((9, 9, 1.2), 0.14), 'crate': ((1.5, 9, 9), 0.1), 'bark': ((8, 8, 1.5), 0.15)})
    print('meshes saved:', K.mix_colours(ROOT, 'farm'))
B.save(ROOT, 'farm')
