"""The lighthouse for Unscrew. It takes the place of the old lighthouse that was built in code (genLighthouse): the night the lamp went out.

The keeper stands on the gallery with a butterfly net, filling a jar with fireflies. The old bulb hangs from a hoist, a new one is on its way
up through the tower, and everybody who misses the light has come to complain: moths in sunglasses, and a ship that found the rocks. Under
water the applicants for the job are queueing: an anglerfish, a jellyfish and an electric eel. Only the smugglers in the cave are happy.
And whoever turns the island round finds out what really happened: a mouse in the back cave has pulled out the lighthouse's plug, for its
own television and Christmas tree.

Nothing is static: the sea, the turf and the rock come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/lighthouse.blend and exports games/unscrew/real/lighthouse.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/lighthouse.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * the lamp room comes apart from the top: vane > dome > (panels, outwards) > jar > pedestal > gallery floor;
  * what's in the rooms points up and is held down by the floor above it: gallery > bedroom > workshop > kitchen > plinth;
  * the walls, the portholes, the door, the railings and the house's walls point outwards; what stands on the turf or the gallery points up only;
  * whoever is in a cave points out of its mouth, never up;
  * to the screws the water is a lid with a rim: the ship floats on it, and the queue on the sea bed waits until it is gone.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, frame, sb, bx, decal, place, at_, facing, soft, span, loft  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1859)
PI = math.pi
D2R = PI / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'band': ('#d8402f', 0.55), 'wall': ('#f4efe4', 0.6), 'plinth': ('#a9a59c', 0.85), 'plinth_b': ('#8c8980', 0.9), 'door': ('#2f7d86', 0.5), 'dome': ('#c43a2c', 0.4, 0.15), 'dome_b': ('#a02d22', 0.45, 0.15), 'lantern': ('#f2ede2', 0.45, 0.05), 'rail': ('#f0ece2', 0.45, 0.1), 'deck': ('#6f7a84', 0.7, 0.2), 'deck_b': ('#59636d', 0.75, 0.2),
    'brass': ('#e0ab45', 0.3, 0.65), 'iron': ('#454d57', 0.5, 0.45), 'steel': ('#b9c1c8', 0.35, 0.55), 'black': ('#23262c', 0.6), 'white': ('#fbf9f3', 0.6), 'red': ('#d2433a', 0.7), 'cloth': ('#5c9bc4', 0.9), 'cloth_b': ('#e7b94a', 0.9), 'paper': ('#f7eed6', 0.85),
    'glass': ('#cfe9ee', 0.05, 0.1, 0, 0.26), 'lens': ('#a9ecdf', 0.05, 0.1, 0, 0.42), 'bulb': ('#e9f3ef', 0.08, 0.05, 0, 0.4), 'soot': ('#6b6a69', 0.7, 0, 0, 0.62), 'glow': ('#ffd76a', 0.4, 0, 1.1), 'firefly': ('#d6ff62', 0.4, 0, 1.3), 'screen': ('#8fdcff', 0.4, 0, 0.9), 'pink': ('#ff8ad0', 0.4, 0, 0.9), 'spark': ('#7ff3ff', 0.4, 0, 1.1),
    'rock': ('#6d7787', 0.95), 'rock_b': ('#858f9d', 0.95), 'rock_c': ('#525c6c', 0.95), 'bed': ('#4a5361', 0.95), 'sand': ('#d9c596', 0.95), 'sand_b': ('#bfa877', 0.95), 'turf': ('#5f8a4c', 0.95), 'turf_b': ('#7da65a', 0.95), 'heather': ('#a874b8', 0.95), 'path': ('#b5a990', 0.95),
    'water': ('#1f6f95', 0.06, 0, 0, 0.55), 'foam': ('#eaf6f7', 0.6), 'weed': ('#3f8a5a', 0.9), 'coral': ('#ee7768', 0.85), 'shell': ('#f1e2cf', 0.7),
    'brick': ('#b9604a', 0.85), 'plaster': ('#f3ead6', 0.8), 'tile': ('#54687e', 0.7), 'tile_b': ('#475a70', 0.75), 'frame': ('#3d7f78', 0.55), 'wood': ('#b98a58', 0.8), 'wood_b': ('#8a6240', 0.85),
    'hull': ('#23455f', 0.45, 0.05), 'keel': ('#a83c32', 0.6), 'shipwhite': ('#f6f2e8', 0.5), 'funnel': ('#ee9a2e', 0.5), 'planks': ('#c79c68', 0.8),
    'skin': ('#ebba94', 0.7), 'skin_b': ('#9f6c4b', 0.7), 'hair': ('#6a4329', 0.9), 'hair_b': ('#d56a33', 0.9), 'grey': ('#e4e1da', 0.95), 'oilskin': ('#f3c12f', 0.55), 'navy': ('#2c3f5e', 0.9), 'denim': ('#4a6f9c', 0.9), 'pyjama': ('#8fc3d8', 0.9), 'green': ('#4f9a62', 0.85), 'plum': ('#8a4f7d', 0.85),
    'moth': ('#cdb391', 0.95), 'moth_b': ('#e9d8ba', 0.95), 'moth_c': ('#8c6a4c', 0.95), 'bat': ('#5e4f63', 0.9), 'bat_b': ('#8a748c', 0.85), 'mouse': ('#a9a3a3', 0.9), 'ear': ('#eda9a5', 0.8), 'angler': ('#7a5a8c', 0.6), 'angler_b': ('#5d4270', 0.65), 'jelly': ('#ff9fd6', 0.2, 0, 0.35, 0.6), 'eel': ('#d9b73a', 0.5), 'crab': ('#e5552f', 0.55), 'beak': ('#f0902e', 0.5), 'sheep': ('#efe9da', 0.95),
    'fir': ('#3d7d52', 0.95), 'fir_b': ('#569a63', 0.95), 'bark': ('#7a5a3e', 0.95),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    k.setdefault('gap', 0.007)
    return K.thing(B, *a, **k)


def folk(*a, **k):
    return K.folk(B, *a, **k)


# ===================================================================== the plan =====================================================================
# -y is the front. The rock is on the left with the tower and the house, the sea on the right.
GX0, GX1, GY0, GY1 = -3.0, 3.0, -2.6, 2.5
XS = 0.55                                       # the shore
YA, YB = -0.95, 0.85                            # where the three blocks of rock meet
R0, R1, K0, K1 = 0.2, 0.46, 0.467, 1.93         # bedrock, rock
TZ = 2.06                                       # the turf
S1, WL, WT = 0.78, 1.43, 1.62                   # sea bed; the water's lid and surface
TX, TY = -0.95, 0.5                             # the middle of the tower
T0, T1, T2, T3 = 2.367, 3.4, 4.4, 5.36          # kitchen, workshop, bedroom, gallery
P1 = 5.55                                       # the gallery's floor
L1 = 6.72                                       # top of the lamp room
PR = 1.27
G = 0.004


def P(a, r, z):
    """A point round the tower: angle in degrees (-90 is the front, 0 the sea)."""
    return V(TX + r * math.cos(a * D2R), TY + r * math.sin(a * D2R), z)


def out(a):
    return V(math.cos(a * D2R), math.sin(a * D2R), 0)


def TR(z):
    """The tower's radius: it narrows quickly at first."""
    t = (z - T0) / (T3 - T0)
    return 0.98 - 0.27 * t + 0.05 * (1 - t) ** 3


def g3(c, turn=0.0, size=1.0):
    return at_(c, turn, size)


# ===================================================================== rock, sand and turf =====================================================================
ROCK, TURF, SAND, SEA = {}, {}, {}, {}
CAVES = {'front': (0.35, 3.15, 0.72, 1.58), 'left': (0.28, 1.5, 0.78, 1.55), 'back': (0.4, 3.12, 0.72, 1.58)}


def bedrock():
    for i, (x0, x1) in enumerate(((GX0, XS - G), (XS + G, GX1))):
        for j, (y0, y1) in enumerate(((GY0, -G), (G, GY1))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            r = part('bedrock', 'bed', bx(x0, x1, y0, y1, R0, R1, 0.5), bev=0.03)
            for a, b, mc in ((xm + 0.75, ym + 0.65, 0), (xm - 0.75, ym - 0.6, 0), (xm + 0.7, ym - 0.7, 0.5)):
                scr(r, V(a, b, R0), -Z, not mc, mc)
            scr(r, V(xm + 0.25, y0 if j == 0 else y1, 0.33), Y * sy, min_cx=0.3)
            anchor(r, V(xm + sx * 0.4, ym, R1), Z)
            q = Shape()
            for _ in range(16):
                r_ = RND.uniform(0.04, 0.09)
                if RND.random() < 0.55:
                    q.blob(V(RND.uniform(x0 + 0.1, x1 - 0.1), y0 if j == 0 else y1, RND.uniform(0.27, 0.4)), (r_, 0.012, r_ * 0.6), seg=6, rings=4)
                else:
                    q.blob(V(x0 if i == 0 else x1, RND.uniform(y0 + 0.1, y1 - 0.1), RND.uniform(0.27, 0.4)), (0.012, r_, r_ * 0.6), seg=6, rings=4)
            deco(r, 'rock_c', q)


def boulders(host, spots, seed):
    """Rocks along the shore, half in the water: only to look at."""
    rng = random.Random(seed)
    q = [Shape(), Shape()]
    for x, y, z, s in spots:
        j = [rng.uniform(0.72, 1.15) for _ in range(9)]
        q[rng.random() < 0.4].blob(V(x, y, z), (s, s * rng.uniform(0.85, 1.15), s * rng.uniform(0.75, 1.0)), seg=8, rings=6, shape=lambda v: v * j[int((v.x + v.y * 2 + v.z * 3 + 6) * 1.4) % 9])  # noqa: B023
    for m, s in zip(('rock', 'rock_b'), q):
        for f in s.bm.faces:
            f.smooth = False
        deco(host, m, s)


def rocks():
    x0, x1 = GX0, XS - G
    for name, y0, y1, side in (('front', GY0, YA - G, 0), ('left', YA + G, YB - G, 3), ('back', YB + G, GY1, 2)):
        u0, u1, v0, v1 = CAVES[name]
        f = Fine()
        bw = K.hollow(f, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], side, K0, K1, u0, u1, v0, v1, 0.8 if side != 3 else 0.72, step=0.055, even=True)
        r = part('rock_' + name, 'rock', f)
        ROCK[name] = r, bw
        ln = (x1 - x0) if side != 3 else y1 - y0
        hole = lambda u, z: u0 - 0.12 < u < u1 + 0.12 and v0 - 0.1 < z < v1 + 0.1  # noqa: B023, E731
        o, ex, n = {0: (V(x0, y0, 0), X, -Y), 2: (V(x1, y1, 0), -X, Y), 3: (V(x0, y1, 0), -Y, -X)}[side]
        K.soil_face(B, r, o, ex, ln, n, K0, K1, RND, skip=hole, mats=('rock_c', 'rock_b'), stones=('rock_c', 'rock_b'))
        if side != 3:                             # the block's plain face on the left
            K.soil_face(B, r, V(x0, y1, 0), -Y, y1 - y0, -X, K0, K1, RND, mats=('rock_c', 'rock_b'), stones=('rock_c', 'rock_b'))
            scr(r, V(x0, (y0 + y1) / 2 + 0.3 * (1 if side == 0 else -1), 1.45), -X, True)
            scr(r, V(x0, (y0 + y1) / 2 - 0.35 * (1 if side == 0 else -1), 0.85), -X, min_cx=0.2)
        for u, z, mc in ((0.36, 0.587, 0), (ln * 0.82, 1.755, 0), (ln - 0.2, 0.587, 0.1), (ln * 0.28, 1.755, 0.25)):
            scr(r, o + ex * u + Z * z, n, not mc, mc)
        # steps of rock down into the water
        rng = random.Random(len(name) * 7)
        spots = []
        for k in range(round((y1 - y0) / 0.24)):
            y = y0 + 0.16 + k * 0.24
            if y > y1 - 0.1:
                continue
            spots += [(x1 + rng.uniform(-0.05, 0.05), y, 1.78 + rng.uniform(-0.08, 0.06), rng.uniform(0.15, 0.2)), (x1 + rng.uniform(0.08, 0.2), y + 0.08, 1.45 + rng.uniform(-0.1, 0.1), rng.uniform(0.17, 0.25)), (x1 + rng.uniform(0.05, 0.22), y, 1.05 + rng.uniform(-0.1, 0.1), rng.uniform(0.17, 0.24))]
        spots = [(min(x, x1 + 0.2), min(max(y, y0 + s_), y1 - s_ if name == 'back' else 9) if name != 'left' else y, z, s_) for x, y, z, s_ in spots]
        boulders(r, spots, len(name))


def turfs():
    x0, x1 = GX0, XS - G
    for name, y0, y1 in (('front', GY0, YA - G), ('left', YA + G, YB - G), ('back', YB + G, GY1)):
        f = Fine()
        f.px.box(V(x0, y0, K1 + 0.007), V(x1, y1, TZ), 0)
        xe = lambda v: x1 - 0.1 + 0.07 * math.sin(v * 5.1) + 0.04 * math.sin(v * 11.3)  # noqa: B023, E731
        at = lambda u, v, z: V(x0 + (xe(v) - x0) * u, v, z)  # noqa: B023, E731
        f.look(lambda q: K.shell(q, lambda u, v: at(u, v, TZ), lambda u, v: at(u, v, K1 - 0.02), (0, 1), (y0, y1), (14, 9)))  # noqa: B023
        t = part('turf_' + name, 'turf', f, bev=0.03)
        TURF[name] = t
        clear = lambda x, y: (V(x, y, 0) - V(TX, TY, 0)).length > 1.2 and not (-2.95 < x < -1.1 and -2.5 < y < -0.95)  # noqa: E731
        sp = [V(RND.uniform(x0 + 0.05, x1 - 0.2), RND.uniform(y0 + 0.05, y1 - 0.05), TZ) for _ in range(80)]
        sp = [p for p in sp if clear(p.x, p.y)]
        decal(deco(t, 'turf_b', K.tufts(Shape(), sp[:34], RND)))
        q, w = Shape(), Shape()
        for p in sp[34:52]:
            for _ in range(5):
                r = RND.uniform(0.02, 0.036)
                q.blob(p + V(RND.uniform(-0.06, 0.06), RND.uniform(-0.06, 0.06), r), (r, r, r * 1.2), seg=5, rings=3)
        for p in sp[52:62]:
            r = RND.uniform(0.03, 0.07)
            w.blob(p, (r, r * 0.9, r * 0.6), seg=7, rings=5)
        if q.bm.faces:
            decal(deco(t, 'heather', q))
        if w.bm.faces:
            deco(t, 'rock_b', w)
        anchor(ROCK[name][0], V(-2.55, (y0 + y1) / 2, K1), Z)
        anchor(ROCK[name][0], V(-0.05, (y0 + y1) / 2 + 0.2, K1), Z)
    scr(TURF['front'], V(0.2, -2.35, TZ), Z, True)
    scr(TURF['front'], V(-1.05, -2.3, TZ), Z, min_cx=0.1)
    scr(TURF['left'], V(-2.8, -0.35, TZ), Z, True)
    scr(TURF['left'], V(0.28, 0.0, TZ), Z, min_cx=0.2)
    scr(TURF['back'], V(-2.82, 2.3, TZ), Z, True)
    scr(TURF['back'], V(0.2, 2.25, TZ), Z, min_cx=0.1)
    q = Shape()                                   # the path from the tower to the house and the landing
    for a in span(0, 1, 13):
        p = P(-50, 1.72, TZ) * (1 - a) + V(-1.08, -1.95, TZ) * a + V(0.1, -0.25, 0) * math.sin(a * PI)
        for s in (-1, 1):
            r = RND.uniform(0.05, 0.075)
            q.blob(p + V(RND.uniform(-0.02, 0.02), s * 0.07 + RND.uniform(-0.02, 0.02), 0.0), (r, r * 0.8, 0.014), seg=7, rings=4)
    deco(TURF['front'], 'path', q)


def seabed():
    for j, (y0, y1) in enumerate(((GY0, -G), (G, GY1))):
        x0, x1 = XS + G, GX1
        rip = lambda u, v: S1 + 0.02 * math.sin(u * 9 + 2.2 * math.sin(v * 2.1)) * soft(min(u - x0, x1 - u, v - y0, y1 - v) / 0.25)  # noqa: B023, E731
        f = Fine()
        f.px.box(V(x0, y0, K0), V(x1, y1, S1), 0)
        f.look(lambda q: K.shell(q, lambda u, v: V(u, v, rip(u, v)), lambda u, v: V(u, v, K0), (x0, x1), (y0, y1), (18, 18)))  # noqa: B023
        s = part('sand', 'sand', f, bev=0.01, seg=1)
        SAND[j] = s
        yo, sy = (y0, -1) if j == 0 else (y1, 1)
        for o, ex, ln, n in ((V(x0, yo, 0), X, x1 - x0, Y * sy), (V(x1, y0, 0), Y, y1 - y0, X)):
            decal(deco(s, 'sand_b', K.strata(Shape(), o, ex, ln, n, K0 + 0.08, K0 + 0.13, 0.02)))
        scr(s, V(1.2, yo, 0.62), Y * sy, True)
        scr(s, V(GX1, -1.75 if j == 0 else 1.7, 0.62), X, True)
        scr(s, V(GX1, -0.7 if j == 0 else 0.65, 0.62), X, min_cx=0.1)
        w, pb = Shape(), Shape()
        for _ in range(16):
            p = V(RND.uniform(x0 + 0.3, x1 - 0.12), RND.uniform(y0 + 0.1, y1 - 0.1), S1 - 0.02)
            if j == 0 and p.y < -1.0 and p.x < 2.8:
                continue
            for _ in range(4):
                a, h = RND.uniform(0, 6.28), RND.uniform(0.2, 0.55)
                d = V(math.cos(a), math.sin(a), 0)
                w.tube([p + d * 0.03, p + d * 0.06 + Z * h * 0.4, p + d * 0.02 + Z * h * 0.75, p + d * 0.07 + Z * h], [0.014, 0.022, 0.018, 0.004], seg=4)
        for _ in range(18):
            r_ = RND.uniform(0.02, 0.06)
            pb.blob(V(RND.uniform(x0 + 0.1, x1 - 0.1), RND.uniform(y0 + 0.1, y1 - 0.1), S1), (r_, r_ * 0.85, r_ * 0.6), seg=7, rings=5)
        decal(deco(s, 'weed', w))
        deco(s, 'shell', pb)


def wave(x, y):
    e = min(GX1 - x, y - GY0, GY1 - y)
    return WT + (0.024 * math.sin(x * 4.2 + y * 1.9) + 0.018 * math.sin(y * 5.3 - x * 1.4)) * (0.5 + 0.5 * soft(e / 0.3))


def sea():
    x0, x1 = XS + 0.012, GX1 - 0.012
    for j, (y0, y1) in enumerate(((GY0 + 0.012, -G), (G, GY1 - 0.012))):
        f = Fine()
        f.px.box(V(x0, y0, WL), V(x1, y1, WT), 0)
        lo = S1 + 0.008
        for a, b, c, d in ((x0, x1, y0, y0 + 0.05) if j == 0 else (x0, x1, y1 - 0.05, y1), (x1 - 0.05, x1, y0 + 0.049 * (j == 0), y1 - 0.049 * (j == 1))):
            f.px.box(V(a, c, lo), V(b, d, WL + 0.02), 0)

        def look(q):
            nx, ny = round((x1 - x0) / 0.14), round((y1 - y0) / 0.14)  # noqa: B023
            at = lambda a, b: (x0 + (x1 - x0) * a / nx, y0 + (y1 - y0) * b / ny)  # noqa: B023, E731
            top = [[q.bm.verts.new(V(*at(a, b), wave(*at(a, b)))) for b in range(ny + 1)] for a in range(nx + 1)]
            for a in range(nx):
                for b in range(ny):
                    q.bm.faces.new((top[a][b], top[a + 1][b], top[a + 1][b + 1], top[a][b + 1])).smooth = True
            for row in ([top[a][0 if j == 0 else ny] for a in range(nx + 1)], top[nx]):  # noqa: B023
                up = [q.bm.verts.new(v.co) for v in row]
                dn = [q.bm.verts.new(V(v.co.x, v.co.y, S1 - 0.01)) for v in row]
                for a in range(len(row) - 1):
                    q.bm.faces.new((up[a], up[a + 1], dn[a + 1], dn[a]))
        f.look(look)
        w = part('sea', 'water', f)
        SEA[j] = w
        yo, sy = (y0, -1) if j == 0 else (y1, 1)
        scr(w, V(1.2, yo, 1.525), Y * sy, True)
        scr(w, V(2.3, yo, 1.525), Y * sy, min_cx=0.15)
        scr(w, V(x1, -1.4 if j == 0 else 1.5, 1.525), X, True)
        scr(w, V(x1, -0.5 if j == 0 else 0.6, 1.525), X, min_cx=0.25)
        fo = Shape()
        srf = lambda u, v: (V(u, v, wave(u, v)), Z)  # noqa: E731
        for _ in range(24):
            u, v, a = RND.uniform(x0 + 0.3, x1 - 0.45), RND.uniform(y0 + 0.1, y1 - 0.12), RND.uniform(0.14, 0.36)
            K.skin(fo, lambda p, q_: srf(p, q_ + 0.05 * math.sin((p - u) / a * PI)), (u, u + a), (v, v + RND.uniform(0.015, 0.035)), (5, 1), 0.006)  # noqa: B023
        K.skin(fo, lambda t, r: srf(x0 + 0.14 + r + 0.07 * math.sin(t * 6.3) + 0.05 * math.sin(t * 13.7), t), (y0, y1), (0, 0.13), (34, 1), 0.007)      # surf along the shore
        decal(deco(w, 'foam', fo))


# ===================================================================== in the caves =====================================================================
def den(*a, **k):
    return K.den(B, *a, **k)


def barrel(q, o, r, ln, axis):
    K.turned(q, [(r * 0.84, -ln / 2), (r * 0.95, -ln * 0.3), (r, 0), (r * 0.95, ln * 0.3), (r * 0.84, ln / 2)], o, axis, seg=20)


def hoops(q, o, r, ln, axis):
    for t, k in ((-0.44, 0.88), (-0.2, 0.985), (0.2, 0.985), (0.44, 0.88)):
        K.torus(q, o + axis * ln * t, r * k, 0.013, axis=axis, seg=20, ring=5)


def smugglers():
    """The only ones who like it dark."""
    s, _ = ROCK['front']
    u0, u1, v0, _v1 = CAVES['front']
    zf, y, x0 = v0 + 0.007, GY0 + 0.24, GX0 + u0
    for x, t, coat, hair, style, arms, nm in ((x0 + 0.5, 12, 'navy', 'hair', 'short', ((-0.17, -0.18, 0.16), (0.22, -0.2, 0.3)), 'lantern'), (x0 + 1.98, -14, 'plum', 'hair_b', 'long', ((-0.09, -0.21, 0.2), (0.09, -0.21, 0.22)), 'money')):
        p, g, d = den(s, 'smuggler', 'wood', V(x, y, zf), 0.24, 0.19, lambda q: barrel(q, V(0, 0.06, 0.19), 0.19, 0.46, Y), t, 0.8)
        d('iron', lambda q: hoops(q, V(0, 0.06, 0.19), 0.19, 0.46, Y))
        d('wood_b', lambda q: q.cyl(V(0, -0.15, 0.19), 0.145, 0.05, axis=Y, seg=20, bev=0.006))
        up = K.human(B, p, g @ Matrix.Translation(V(0, 0.08, 0.36)) @ Matrix.Scale(0.88, 4), coat, legs=None, trousers='denim', hair=hair, style=style, arms=arms, skin='skin' if nm == 'money' else 'skin_b')
        q = Shape()
        for k in (-1, 1):                           # legs astride the barrel
            q.tube([V(k * 0.05, 0.08, 0.4), V(k * 0.19, -0.0, 0.33), V(k * 0.23, -0.03, 0.14)], [0.055, 0.05, 0.04], seg=8)
        deco(p, 'denim', place(q, g))
        deco(p, 'black', place(Shape().blob(V(-0.23, -0.06, 0.1), (0.042, 0.075, 0.035), seg=8, rings=5).blob(V(0.23, -0.06, 0.1), (0.042, 0.075, 0.035), seg=8, rings=5), g))
        if nm == 'lantern':
            deco(p, 'black', place(Shape().blob(V(-0.03, -0.074, 0.412), (0.024, 0.014, 0.022), seg=8, rings=5).cyl(V(0, 0.0, 0.42), 0.083, 0.012, axis=V(0.25, 0, 1), seg=16), up))
            deco(p, 'red', place(Shape().blob(V(0, 0.012, 0.45), (0.092, 0.088, 0.06), seg=12, rings=7).tube([V(0.07, 0.05, 0.44), V(0.12, 0.07, 0.4), V(0.12, 0.08, 0.34)], [0.022, 0.018, 0.006], seg=6), up))
            d('iron', lambda q: q.cyl(V(0.2, -0.17, 0.43), 0.055, 0.02, seg=10).cyl(V(0.2, -0.17, 0.56), 0.045, 0.02, seg=10, r2=0.015) and K.torus(q, V(0.2, -0.17, 0.6), 0.03, 0.006, axis=Y, seg=12, ring=4))
            d('glow', lambda q: q.cyl(V(0.2, -0.17, 0.495), 0.04, 0.11, seg=10))
        else:
            deco(p, 'black', place(Shape().cyl(V(0, 0.0, 0.47), 0.15, 0.014, seg=20).blob(V(0, 0.005, 0.485), (0.085, 0.085, 0.055), seg=12, rings=7), up))
            d('brass', lambda q: [q.cyl(V(-0.02 + 0.012 * (k % 2), -0.18, 0.55 + 0.014 * k), 0.035, 0.012, seg=12) for k in range(5)])
    # the loot
    p, g, d = den(s, 'treasure_chest', 'wood_b', V(x0 + 1.24, y, zf), 0.24, 0.17, lambda q: q.box(V(-0.23, -0.13, 0), V(0.23, 0.2, 0.24), 0.012).box(V(-0.23, 0.19, 0.22), V(0.23, 0.24, 0.46), 0.02), 4, 0.46)
    d('brass', lambda q: [q.cyl(V(RND.uniform(-0.19, 0.19), RND.uniform(-0.09, 0.17), RND.uniform(0.23, 0.31)), 0.036, 0.011, axis=V(RND.uniform(-0.5, 0.5), RND.uniform(-0.5, 0.5), 1), seg=10) for _ in range(34)] + [q.box(V(k * 0.17 - 0.02, -0.138, 0), V(k * 0.17 + 0.02, -0.125, 0.245), 0) for k in (-1, 1)] + [q.cyl(V(0, -0.14, 0.17), 0.145, 0.05, axis=Y, seg=20, bev=0.008)])
    d('red', lambda q: q.blob(V(0.1, -0.02, 0.32), (0.036, 0.03, 0.036), seg=6, rings=4))
    d('spark', lambda q: q.blob(V(-0.09, 0.02, 0.33), (0.03, 0.03, 0.036), seg=6, rings=4))
    # three barrels
    p, g, d = den(s, 'barrels', 'wood', V(x0 + 2.5, y, zf), 0.2, 0.165, lambda q: [barrel(q, V(a, 0.07, b), 0.165, 0.42, Y) for a, b in ((0, 0.165), (0.02, 0.49))], -2, 0.65)
    d('iron', lambda q: [hoops(q, V(a, 0.07, b), 0.165, 0.42, Y) for a, b in ((0, 0.165), (0.02, 0.49))])
    d('wood_b', lambda q: [q.cyl(V(a, -0.12, b), 0.14, 0.04, axis=Y, seg=18, bev=0.006) for a, b in ((0, 0.165), (0.02, 0.49))])
    d('red', lambda q: [q.box(V(-0.075, -0.146, -0.012), V(0.075, -0.14, 0.012), 0, Matrix.Translation(V(0.02, 0, 0.49)) @ Matrix.Rotation(r, 4, 'Y')) for r in (0.7, -0.7)], True)


def bats():
    """At last a night without that light in the bedroom window."""
    s, _ = ROCK['left']
    u0, u1, v0, _v1 = CAVES['left']
    zf, x = v0 + 0.007, GX0 + 0.24
    ym = YB - G - (u0 + u1) / 2
    for k, (dy, mask) in enumerate(((-0.28, 'cloth'), (0.28, 'red'))):
        def perch(q):
            for a in (-0.2, 0.2):
                q.tube([V(a, 0.06, 0), V(a, 0.06, 0.66)], [0.018, 0.016], seg=7)
            q.tube([V(-0.23, 0.06, 0.66), V(0.23, 0.06, 0.66)], [0.02, 0.02], seg=7).box(V(-0.24, -0.06, 0), V(0.24, 0.2, 0.03), 0.01)
        p, g, d = den(s, 'bat', 'wood_b', V(x, ym + dy, zf), 0.24, 0.4, perch, -90, 0.68)
        d('bat', lambda q: K.blend(q, [(V(0, 0.04, 0.4), (0.12, 0.1, 0.17)), (V(0, 0.02, 0.18), (0.085, 0.085, 0.08))], 0.03))
        d('bat', lambda q: [q.tube([V(k_ * 0.04, 0.05, 0.52), V(k_ * 0.045, 0.06, 0.64)], [0.022, 0.018], seg=6) for k_ in (-1, 1)] + [q.cyl(V(k_ * 0.06, 0.03, 0.09), 0.012, 0.11, axis=V(k_ * 0.3, 0, 1), r2=0.045, seg=8) for k_ in (-1, 1)])
        d('bat_b', lambda q: [q.blob(V(k_ * 0.075, -0.015, 0.4), (0.095, 0.075, 0.2), seg=12, rings=9) for k_ in (-1, 1)] + [q.cyl(V(0, -0.11, 0.4), 0.14, 0.07, axis=Y, seg=18, bev=0.02)])
        d(mask, lambda q: q.cyl(V(0, 0.02, 0.165), 0.09, 0.05, seg=16))
        d('white', lambda q: [q.box(V(a - 0.022, -0.07, 0.16), V(a + 0.022, -0.066, 0.166), 0.0) for a in (-0.035, 0.035)] + [q.cyl(V(a, -0.055, 0.235), 0.002, 0.03, r2=0.009, seg=5) for a in (-0.016, 0.016)], True)


def mouse_at(p, g, coat, size=1.0, arms=((-0.1, -0.13, 0.14), (0.1, -0.13, 0.14)), face=-Y):
    """A mouse that sits: hips at g's origin, about 0.42 high."""
    g = g @ Matrix.Scale(size, 4)
    q = Shape()
    K.blend(q, [(V(0, 0, 0.1), (0.1, 0.09, 0.12)), (V(0, 0, 0.27), (0.09, 0.085, 0.08)), (V(0, -0.08, 0.25), (0.045, 0.06, 0.04))], 0.028)
    for k, h in zip((-1, 1), arms):
        q.tube([V(k * 0.08, -0.02, 0.17), V(*h)], [0.028, 0.02], seg=7).blob(V(k * 0.085, 0.02, 0.37), (0.07, 0.018, 0.07), seg=12, rings=7)
    q.tube([V(0, 0.08, 0.05), V(0.12, 0.13, 0.03), V(0.2, 0.05, 0.05), V(0.23, -0.05, 0.02)], [0.018, 0.015, 0.012, 0.004], seg=6)
    deco(p, 'mouse', place(q, g))
    deco(p, 'ear', place(Shape().blob(V(-0.085, 0.007, 0.37), (0.05, 0.014, 0.05), seg=10, rings=6).blob(V(0.085, 0.007, 0.37), (0.05, 0.014, 0.05), seg=10, rings=6).blob(V(0, -0.142, 0.26), (0.016,) * 3, seg=7, rings=5), g))
    deco(p, 'black', place(Shape().blob(V(-0.038, -0.075, 0.3), (0.012, 0.01, 0.015), seg=7, rings=5).blob(V(0.038, -0.075, 0.3), (0.012, 0.01, 0.015), seg=7, rings=5), g))
    if coat:
        deco(p, coat, place(Shape().blob(V(0, 0, 0.1), (0.108, 0.098, 0.1), seg=14, rings=8), g))


def mouse_home():
    """So that is why the lamp went out."""
    s, _ = ROCK['back']
    u0, u1, v0, _v1 = CAVES['back']
    zf, y = v0 + 0.007, GY1 - 0.24
    x = lambda u: XS - G - u0 - u  # noqa: E731
    # the socket, with the wrong plug in it
    def board(q):
        q.box(V(-0.22, 0.05, 0.0), V(0.22, 0.12, 0.62), 0.012).box(V(-0.24, -0.02, 0.0), V(0.24, 0.2, 0.05), 0.01)
    p, g, d = den(s, 'socket', 'wood_b', V(x(0.42), y, zf), 0.24, 0.42, board, 180, 0.64)
    d('white', lambda q: q.cyl(V(0, 0.0, 0.42), 0.17, 0.13, axis=Y, seg=24, bev=0.02).box(V(-0.17, 0.02, 0.09), V(0.17, 0.06, 0.21), 0.01))
    d('red', lambda q: q.cyl(V(0, -0.1, 0.42), 0.145, 0.1, axis=Y, seg=20, bev=0.02).tube([V(0, -0.1, 0.29), V(0.05, -0.12, 0.12), V(0.12, -0.15, 0.03), V(0.3, -0.16, 0.02), V(0.42, -0.1, 0.02)], [0.022] * 5, seg=7))
    d('spark', lambda q: q.prism([V(-0.03, 0.016, 0.1), V(0.035, 0.016, 0.155), V(0.005, 0.016, 0.155), V(0.03, 0.016, 0.2), V(-0.035, 0.016, 0.145), V(-0.005, 0.016, 0.145)], V(0, -0.006, 0)))
    # the lighthouse's own plug, on the floor
    p, g, d = den(s, 'pulled_plug', 'black', V(x(0.89), y, zf), 0.2, 0.17, lambda q: q.cyl(V(0, 0.02, 0.17), 0.165, 0.24, axis=Y, seg=22, bev=0.03, r2=0.15).tube([V(0, 0.12, 0.17), V(0.02, 0.3, 0.2), V(0.1, 0.42, 0.42), V(0.12, 0.46, 0.8)], [0.05, 0.045, 0.04, 0.04], seg=8), 188, 0.36)
    d('brass', lambda q: [q.cyl(V(a, -0.15, 0.17), 0.026, 0.16, axis=Y, seg=10, bev=0.008) for a in (-0.075, 0.075)])
    d('band', lambda q: K.torus(q, V(0, 0.02, 0.17), 0.163, 0.022, axis=Y, seg=22, ring=6))
    # its armchair
    p, g, d = den(s, 'armchair', 'green', V(x(1.47), y, zf), 0.24, 0.17, lambda q: q.box(V(-0.22, -0.1, 0.04), V(0.22, 0.2, 0.24), 0.045).box(V(-0.21, 0.12, 0.2), V(0.21, 0.24, 0.6), 0.06).box(V(-0.25, -0.12, 0.05), V(-0.15, 0.18, 0.34), 0.04).box(V(0.15, -0.12, 0.05), V(0.25, 0.18, 0.34), 0.04), 172, 0.62)
    d('cloth_b', lambda q: q.cyl(V(0, -0.12, 0.17), 0.14, 0.06, axis=Y, seg=20, bev=0.02))
    mouse_at(p, g @ Matrix.Translation(V(0, 0.03, 0.25)), 'red', 0.92, ((-0.05, -0.14, 0.13), (0.09, -0.1, 0.13)))
    d('paper', lambda q: q.cyl(V(-0.02, -0.12, 0.34), 0.05, 0.09, r2=0.065, seg=10))
    d('white', lambda q: [q.blob(V(-0.02 + 0.04 * math.cos(k * 2.4) * (k % 3) / 2, -0.12 + 0.04 * math.sin(k * 2.4) * (k % 3) / 2, 0.395 + 0.012 * (k % 2)), (0.022,) * 3, seg=6, rings=4) for k in range(9)])
    # television, and a Christmas tree on the same socket
    p, g, d = den(s, 'television', 'wood', V(x(2.0), y, zf), 0.2, 0.31, lambda q: q.box(V(-0.21, -0.1, 0.14), V(0.21, 0.18, 0.48), 0.03).box(V(-0.18, -0.06, 0.0), V(-0.14, 0.12, 0.16), 0.006).box(V(0.14, -0.06, 0.0), V(0.18, 0.12, 0.16), 0.006), 170, 0.5)
    d('screen', lambda q: q.box(V(-0.17, -0.125, 0.18), V(0.09, -0.09, 0.44), 0.03))
    d('band', lambda q: [q.prism([V(-0.075, -0.127, 0.21), V(-0.005, -0.127, 0.21), V(-0.015, -0.127, 0.36), V(-0.065, -0.127, 0.36)], V(0, -0.004, 0))], True)
    d('white', lambda q: [q.box(V(-0.07, -0.134, z), V(-0.01, -0.13, z + 0.03), 0) for z in (0.24, 0.3)] + [q.prism([V(-0.04, -0.129, 0.38), V(-0.16, -0.129, 0.425), V(-0.16, -0.129, 0.345)], V(0, -0.003, 0))], True)
    d('brass', lambda q: [q.cyl(V(0.15, -0.11, z), 0.022, 0.02, axis=Y, seg=10) for z in (0.38, 0.31)] + [q.tube([V(0, 0.05, 0.48), V(k * 0.12, 0.05, 0.66)], [0.007, 0.006], seg=5) for k in (-1, 1)])
    def tree(q):
        for k in range(4):
            q.cyl(V(0, 0.05, 0.19 + 0.12 * k), 0.2 - 0.042 * k, 0.19, r2=0.02, seg=14)
    p, g, d = den(s, 'christmas_tree', 'fir', V(x(2.5), y, zf), 0.19, 0.17, tree, 176, 0.68)
    d('red', lambda q: q.cyl(V(0, 0.02, 0.1), 0.15, 0.2, seg=18, bev=0.012, r2=0.17).cyl(V(0, -0.13, 0.15), 0.14, 0.05, axis=Y, seg=18, bev=0.01))
    lights = [V((0.2 - 0.05 * t * 3.6) * math.cos(a), 0.05 + (0.2 - 0.05 * t * 3.6) * math.sin(a), 0.16 + 0.42 * t) for t, a in ((k / 17, k * 1.15) for k in range(18))]
    for i, m in enumerate(('glow', 'pink', 'spark')):
        d(m, lambda q: [q.blob(o, (0.022,) * 3, seg=6, rings=5) for o in lights[i::3]])  # noqa: B023
    d('glow', lambda q: q.blob(V(0, 0.05, 0.69), (0.034, 0.02, 0.034), seg=5, rings=4))


# ===================================================================== under water =====================================================================
def applicants():
    """Vacancy: lamp, m/f/x. Must like working nights."""
    s = SAND[0]
    # an anglerfish, experienced
    c = V(1.98, -2.12, S1 + 0.007)

    def fish(q):
        K.blend(q, [(V(0, 0.02, 0.27), (0.17, 0.23, 0.19)), (V(0, 0.24, 0.27), (0.07, 0.13, 0.08))], 0.03)
        q.prism([V(-0.012, 0.3, 0.27), V(-0.012, 0.46, 0.42), V(-0.012, 0.42, 0.27), V(-0.012, 0.46, 0.12)], X * 0.024)
        q.prism([V(-0.012, 0.0, 0.42), V(-0.012, 0.18, 0.5), V(-0.012, 0.22, 0.36)], X * 0.024)
    p, d = thing('anglerfish', 'angler', c, (0.18, 0.24), 0.5, fish, s, turn=78)
    d('angler_b', lambda q: [q.blob(V(k * 0.17, 0.05, 0.22), (0.02, 0.085, 0.06), seg=9, rings=6) for k in (-1, 1)] + [q.blob(V(0, -0.16, 0.2), (0.13, 0.1, 0.05), seg=14, rings=7)] + [q.tube([V(0, -0.02, 0.44), V(0, -0.14, 0.545), V(0, -0.28, 0.53), V(0, -0.33, 0.44)], [0.016, 0.013, 0.011, 0.009], seg=6)] + [q.tube([V(k * 0.07, -0.02, 0.12), V(k * 0.08, -0.04, 0.0)], [0.02, 0.028], seg=6) for k in (-1, 1)])
    d('glow', lambda q: q.blob(V(0, -0.335, 0.405), (0.05, 0.05, 0.055), seg=12, rings=8))
    d('white', lambda q: [q.cyl(V(0.11 * math.sin(a), -0.13 - 0.1 * math.cos(a), 0.255), 0.013, 0.06, r2=0.002, seg=5) for a in span(-1.1, 1.1, 7)] + [q.cyl(V(0.09 * math.sin(a), -0.11 - 0.1 * math.cos(a), 0.31), 0.002, 0.05, r2=0.011, seg=5) for a in span(-1.0, 1.0, 6)] + [q.blob(V(k * 0.105, -0.12, 0.375), (0.045, 0.04, 0.045), seg=10, rings=7) for k in (-1, 1)])
    d('black', lambda q: [q.blob(V(k * 0.12, -0.152, 0.378), (0.02, 0.016, 0.022), seg=8, rings=5) for k in (-1, 1)])
    d('red', lambda q: q.prism([V(0, -0.262, 0.17), V(-0.05, -0.262, 0.2), V(-0.05, -0.262, 0.14)], V(0, 0.018, 0)).prism([V(0, -0.262, 0.17), V(0.05, -0.262, 0.2), V(0.05, -0.262, 0.14)], V(0, 0.018, 0)))        # a bow tie
    g = at_(c, 78)
    pr = facing(g @ V(-0.2, -0.1, 0.1), g.to_3x3() @ V(-1, 0, 0))
    deco(p, 'paper', Shape().box(V(-0.075, -0.09, 0), V(0.075, 0.1, 0.008), 0, pr))
    K.text(B, p, 'navy', 'CV', pr @ Matrix.Translation(V(0, 0.05, 0.009)), 0.055, 0.003)
    decal(deco(p, 'navy', Shape().box(V(-0.055, -0.005, 0.008), V(0.055, 0.003, 0.011), 0, pr).box(V(-0.055, -0.03, 0.008), V(0.055, -0.022, 0.011), 0, pr).box(V(-0.055, -0.055, 0.008), V(0.02, -0.047, 0.011), 0, pr)))
    # a jellyfish, glowing with confidence
    c = V(1.33, -2.2, S1 + 0.007)
    p, d = thing('jellyfish', 'jelly', c, (0.18, 0.18), 0.5, lambda q: K.turned(q, [(0.13, 0.28), (0.175, 0.3), (0.17, 0.39), (0.12, 0.47), (0.03, 0.5)], seg=24, center=V(0, 0, 0)), s)
    d('pink', lambda q: [q.tube([V(0.12 * math.cos(a), 0.12 * math.sin(a), 0.3), V(0.14 * math.cos(a + 0.3), 0.14 * math.sin(a + 0.3), 0.18), V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.08), V(0.13 * math.cos(a + 0.2), 0.13 * math.sin(a + 0.2), 0.0)], [0.013, 0.011, 0.009, 0.004], seg=5) for a in span(0, 2 * PI, 8)[:-1]] + [q.blob(V(0, 0, 0.37), (0.07, 0.07, 0.05), seg=10, rings=7)])
    d('black', lambda q: [q.blob(V(k * 0.055, -0.16, 0.36), (0.016, 0.01, 0.022), seg=7, rings=5) for k in (-1, 1)] + [K.torus(q, V(0, -0.158, 0.335), 0.03, 0.006, axis=Y, seg=10, ring=4, a0=200, a1=340)])
    # an electric eel, 600 volts, no driving licence
    c = V(1.2, -1.42, S1 + 0.007)
    pts = [V(0.24, 0.12, 0.05), V(0.0, 0.17, 0.05), V(-0.2, 0.06, 0.055), V(-0.13, -0.13, 0.07), V(0.08, -0.13, 0.1), V(0.15, 0.02, 0.17), V(0.02, 0.09, 0.25), V(-0.06, 0.0, 0.34), V(0, -0.06, 0.42), V(0.0, -0.13, 0.45)]
    p, d = thing('electric_eel', 'eel', c, (0.2, 0.18), 0.5, lambda q: q.tube(*K.flowing(pts, [0.015, 0.045, 0.058, 0.064, 0.066, 0.066, 0.064, 0.06, 0.06, 0.05], 3), seg=10).blob(V(0, -0.13, 0.45), (0.07, 0.1, 0.055), seg=12, rings=8), s, turn=48)
    d('white', lambda q: [q.blob(V(k * 0.045, -0.18, 0.487), (0.026,) * 3, seg=8, rings=6) for k in (-1, 1)])
    d('black', lambda q: [q.blob(V(k * 0.048, -0.2, 0.492), (0.013,) * 3, seg=7, rings=5) for k in (-1, 1)])

    def bolt(q):
        for o, a, sz in ((V(-0.22, -0.1, 0.33), 0.3, 1.0), (V(0.22, -0.05, 0.36), -0.4, 1.1), (V(0.2, 0.1, 0.14), -0.8, 0.8), (V(-0.24, 0.1, 0.15), 0.7, 0.8)):
            m = Matrix.Translation(o) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Scale(sz, 4)
            q.prism([m @ V(x_, 0, z_) for x_, z_ in ((-0.02, -0.08), (0.035, 0.015), (0.005, 0.015), (0.025, 0.08), (-0.035, -0.01), (-0.004, -0.01))], V(0, 0.012, 0))
    d('spark', bolt)
    # the crab from personnel
    c = V(2.55, -1.28, S1 + 0.007)
    t = -62
    p, d = thing('desk', 'wood', c, (0.27, 0.2), 0.5, lambda q: [q.box(V(-0.27, -0.2, 0.24), V(0.27, 0.02, 0.275), 0.006)] + [q.box(V(a - 0.05, -0.17, 0), V(a + 0.05, -0.01, 0.25), 0.006) for a in (-0.21, 0.21)], s, turn=t, at=(0, 0.1, 0.5))
    d('wood_b', lambda q: q.cyl(V(0, 0.12, 0.12), 0.1, 0.24, seg=14))
    d('crab', lambda q: K.blend(q, [(V(0, 0.12, 0.33), (0.18, 0.12, 0.085))], 0.03) and [q.tube([V(k * 0.13, 0.05, 0.33), V(k * 0.22, -0.05, 0.36), V(k * 0.17, -0.12, 0.33)], [0.026, 0.022, 0.03], seg=7).blob(V(k * 0.15, -0.14, 0.33), (0.055, 0.045, 0.035), seg=9, rings=6) for k in (-1, 1)])
    d('white', lambda q: [q.blob(V(k * 0.05, 0.03, 0.43), (0.028,) * 3, seg=8, rings=6) for k in (-1, 1)] + [q.box(V(-0.08, -0.17, 0.276), V(0.05, -0.05, 0.282), 0)])
    d('black', lambda q: [q.blob(V(k * 0.05, 0.006, 0.432), (0.014,) * 3, seg=7, rings=5) for k in (-1, 1)] + [K.torus(q, V(k * 0.05, 0.0, 0.432), 0.036, 0.005, axis=Y, seg=14, ring=4) for k in (-1, 1)] + [q.blob(V(0, 0.11, 0.475), (0.1, 0.09, 0.04), seg=14, rings=6)])
    pr = facing(at_(c, t) @ V(0, -0.205, 0.17), at_(c, t).to_3x3() @ -Y)
    deco(p, 'paper', Shape().box(V(-0.15, -0.075, -0.004), V(0.15, 0.075, 0.006), 0, pr))
    decal(deco(p, 'glow', bulb_sign(Shape(), pr @ Matrix.Translation(V(-0.07, 0.01, 0.007)), 0.045)))
    K.text(B, p, 'navy', '?', pr @ Matrix.Translation(V(0.07, 0, 0.007)), 0.1, 0.004)
    # behind the ship: coral, and an anchor that somebody misses
    s = SAND[1]
    c = V(2.45, 1.95, S1 + 0.007)

    def coral(q):
        q.blob(V(0, 0, 0.05), (0.19, 0.17, 0.12), seg=10, rings=6)
        for k in range(9):
            a = k * 2.4
            e, h = V(math.cos(a), math.sin(a), 0), 0.24 + 0.1 * (k % 3)
            q.tube([e * 0.05 + Z * 0.08, e * 0.12 + Z * h * 0.6, e * 0.16 + Z * h], [0.036, 0.03, 0.022], seg=7).blob(e * 0.16 + Z * h, (0.028,) * 3, seg=7, rings=5)
    p, d = thing('coral', 'coral', c, (0.2, 0.19), 0.44, coral, s, mc=0.1)
    d('cloth_b', lambda q: [K.heart(q, Matrix.Translation(V(0.23, -0.12, 0.03)) @ Matrix.Rotation(0.3, 4, 'Z'), 0.05, 0.03)])
    c = V(1.45, 1.55, S1 + 0.007)
    p, d = thing('anchor', 'iron', c, (0.18, 0.18), 0.3, lambda q: [q.tube([V(-0.05, 0.1, 0.0), V(0.0, 0.02, 0.32), V(0.02, -0.02, 0.48)], [0.034, 0.03, 0.026], seg=8), K.torus(q, V(0.025, -0.03, 0.5), 0.045, 0.014, axis=Y, seg=16, ring=6), q.tube([V(-0.17, -0.02, 0.4), V(0.21, -0.04, 0.43)], [0.022, 0.022], seg=7)] + [q.tube([V(-0.05, 0.1, 0.02), V(-0.05 + k * 0.14, 0.06, 0.05), V(-0.05 + k * 0.23, 0.02, 0.2)], [0.036, 0.032, 0.02], seg=7) for k in (-1, 1)] + [q.box(V(-0.15, -0.14, 0), V(0.15, 0.15, 0.06), 0.02)], s, turn=30)


def bulb_sign(q, fr, r):
    """A light bulb as paint."""
    pts = [fr @ V(r * math.sin(a), r * 0.35 - r * math.cos(a) * 1.0, 0) for a in span(0.5, 2 * PI - 0.5, 18)]
    q.bm.faces.new([q.bm.verts.new(p) for p in pts])
    for k in range(3):
        q.box(V(-r * 0.42, -r * (0.72 + 0.24 * k), -0.001), V(r * 0.42, -r * (0.56 + 0.24 * k), 0.002), 0, fr)
    return q


# ===================================================================== the tower =====================================================================
def curved(name, m, a0, a1, z0, z1, t, n=(24, 6)):
    f = Fine()
    f.look(lambda q: K.shell(q, lambda a, z: P(a, TR(z), z), lambda a, z: P(a, TR(z) - t, z), (a0, a1), (z0, z1), n))
    K.shell(f.px, lambda a, z: P(a, TR(z), z), lambda a, z: P(a, TR(z) - t, z), (a0, a1), (z0, z1), (10, 1))
    return part(name, m, f, bev=0.012, seg=1)


def plinth():
    f = Fine()
    z0 = TZ + 0.007
    f.px.cyl(V(TX, TY, (z0 + T0 - 0.007) / 2), 1.14, T0 - 0.007 - z0, seg=20)
    f.look(lambda q: q.cyl(V(TX, TY, (z0 + T0 - 0.007) / 2), 1.1, T0 - 0.007 - z0, seg=48))
    p = part('plinth', 'plinth', f)
    q = [Shape(), Shape()]
    K.round_slates(q, lambda a, z: (P(a / D2R, 1.1, z), out(a / D2R)), 0, 2 * PI, z0 + 0.005, T0 - 0.02, 0.26, 0.1, 0.016, 0.034, (0.6, 0.4), RND)
    deco(p, 'plinth', q[0])
    deco(p, 'plinth_b', q[1])
    decal(deco(p, 'plinth_b', K.joints(Shape(), TX - 0.62, TX + 0.62, TY - 0.62, TY + 0.62, T0 - 0.007, 0.2, 0.2)))
    for a, mc in ((-105, 0), (28, 0), (150, 0), (90, 0.2), (-155, 0.4)):
        scr(p, P(a, 1.145, 2.215), out(a), not mc, mc)
    for n, x, y in (('left', -1.6, 0.2), ('left', -0.3, 0.2), ('back', -0.95, 1.2)):
        anchor(TURF[n], V(x, y, TZ), Z)
    # the vacancy
    fr = facing(P(-78, 1.142, 2.21), out(-78))
    deco(p, 'paper', Shape().box(V(-0.13, -0.11, 0), V(0.13, 0.12, 0.01), 0.002, fr))
    decal(deco(p, 'glow', bulb_sign(Shape(), fr @ Matrix.Translation(V(-0.055, 0.015, 0.012)), 0.05)))
    K.text(B, p, 'red', '?', fr @ Matrix.Translation(V(0.065, 0, 0.012)), 0.12, 0.004)
    # the steps up to the door
    c = P(DOOR, 1.42, TZ + 0.007)
    s, d = thing('steps', 'plinth', c, (0.32, 0.24), 0.295, lambda q: [q.box(V(-0.32, -0.24 + 0.16 * k, 0), V(0.32, 0.27, 0.098 * (k + 1)), 0.014) for k in range(3)], TURF['front'], turn=DOOR + 90, at=(0.0, 0.08, 0.3))
    d('plinth_b', lambda q: [q.box(V(k * 0.36 - 0.05, -0.27, 0), V(k * 0.36 + 0.05, 0.22, 0.34), 0.014) for k in (-1, 1)])
    return p


DOOR = -50


def window(host, a, z, r=0.175):
    """A brass porthole."""
    n = out(a)
    o = P(a, TR(z), z)
    f = Fine()
    f.px.cyl(o + n * 0.055, r + 0.02, 0.17, axis=n, seg=14)
    f.look(lambda q: K.hoop(q, [(r * 0.72, -0.08), (r + 0.02, -0.08), (r + 0.02, 0.045), (r - 0.005, 0.075), (r * 0.72, 0.07)], o + n * 0.06, n, 28))
    w = part('porthole', 'brass', f)
    deco(w, 'glow', Shape().cyl(o + n * 0.06, r * 0.74, 0.03, axis=n, seg=22))
    q = Shape().cyl(o + n * 0.095, r * 0.3, 0.07, axis=n, seg=16, bev=0.008)
    fr = facing(o + n * 0.09, n)
    for k in range(4):
        q.box(V(-0.014, 0, -0.02), V(0.014, r * 0.78, 0.02), 0, fr @ Matrix.Rotation(k * PI / 2 + PI / 4, 4, 'Z'))
    deco(w, 'brass', q)
    b = Shape()
    for k in range(8):
        t = 2 * PI * (k + 0.5) / 8
        b.cyl(fr @ V(r * 0.93 * math.cos(t), r * 0.93 * math.sin(t), 0.04), 0.014, 0.02, axis=n, seg=6)
    deco(w, 'iron', b)
    scr(w, o + n * 0.14, n, True)
    anchor(host, P(a, TR(z), z), n)
    return w


def tower(floor):
    C = -62
    zs = (T0, T1, T2, T3)
    fl = [floor]
    for k in (1, 2):
        r = TR(zs[k]) - 0.085
        f = Fine()
        f.px.cyl(V(TX, TY, zs[k] + 0.075), r, 0.15, seg=18)
        f.look(lambda q: q.cyl(V(TX, TY, zs[k] + 0.075), r, 0.15, seg=36))  # noqa: B023
        p = part('tower_floor', 'planks', f)
        decal(deco(p, 'wood_b', K.joints(Shape(), TX - r * 0.7, TX + r * 0.7, TY - r * 0.7, TY + r * 0.7, zs[k] + 0.15, 0.6, 0.11, bond=True)))
        fl.append(p)
    for k in range(3):
        z0, z1 = zs[k] + 0.003, zs[k + 1] - 0.003
        m = ('band', 'wall', 'band')[k]
        for j in range(2):
            c = C + 180 * j
            a0, a1 = c - 89.6, c + 89.6
            s = curved('tower_wall', m, a0, a1, z0, z1, 0.07)
            holes = {(0, 0): ((DOOR, 2.86, 0.34, 0.56),), }.get((k, j), ())
            skip = lambda u0, u1, v0, v1: any(abs((u0 + u1) / 2 / D2R - a) * D2R * 1.0 < w and abs((v0 + v1) / 2 - z) < h for a, z, w, h in holes)  # noqa: B023, E731
            q = Shape()
            K.round_slates([q], lambda a, z: (P(a / D2R, TR(z), z), out(a / D2R)), a0 * D2R + 0.004, a1 * D2R - 0.004, z0 + 0.004, z1 - 0.004, 0.23, 0.113, 0.014, 0.009, (1,), RND, skip)
            deco(s, m, q)
            zm = (z0 + z1) / 2
            at = {(0, 0): ((-135, zm + 0.1, 0), (8, zm + 0.12, 0), (-8, zm - 0.36, 0.3)), (0, 1): ((42, zm + 0.1, 0), (176, zm - 0.1, 0), (75, zm - 0.3, 0.2)),
                  (1, 0): ((-130, zm - 0.1, 0), (0, zm + 0.1, 0), (-85, zm + 0.25, 0.3)), (1, 1): ((50, zm, 0), (185, zm + 0.1, 0), (145, zm - 0.25, 0.2)),
                  (2, 0): ((-135, zm + 0.1, 0), (12, zm + 0.25, 0), (-50, zm + 0.2, 0.25)), (2, 1): ((55, zm + 0.1, 0), (178, zm + 0.25, 0), (100, zm - 0.2, 0.35))}[k, j]
            for a, z, mc in at:
                scr(s, P(a, TR(z) + 0.009, z), out(a), not mc, mc)
            for a, z in {(0, 0): ((-108, zm + 0.08),), (0, 1): ((118, zm + 0.14),), (1, 0): ((-46, zm + 0.02),), (1, 1): ((100, zm + 0.06),), (2, 0): ((-92, zm),), (2, 1): ((148, zm + 0.05),)}[k, j]:
                window(s, a, z)
            if k == 0 and j == 0:
                door(s)
    return fl


def door(host):
    n = out(DOOR)
    z0 = T0 + 0.006
    fr = facing(P(DOOR, TR(z0 + 0.4) - 0.05, z0), n)
    f = Fine()
    f.px.box(V(-0.24, 0.0, 0), V(0.24, 0.86, 0.2), 0, fr)
    arch = lambda w, h, z, k=12: [V(-w, 0.0, z)] + [V(-w * math.cos(t * PI / k), h + w * math.sin(t * PI / k), z) for t in range(k + 1)] + [V(w, 0.0, z)]  # noqa: E731
    f.look(lambda q: q.prism([fr @ p for p in arch(0.21, 0.6, 0.0)], n * 0.15))
    d = part('tower_door', 'door', f, bev=0.01, seg=1)
    q = Shape()
    for k in range(4):
        q.box(V(-0.185 + 0.0935 * k, 0.03, 0.15), V(-0.185 + 0.0935 * k + 0.084, 0.6 + 0.12 * (k in (1, 2)), 0.166), 0.004, fr)
    deco(d, 'door', q)
    q = Shape()                                     # stones round it
    for t in span(0, PI, 9):
        q.box(V(-0.05, 0.215, 0.0), V(0.05, 0.3, 0.185), 0.012, fr @ Matrix.Translation(V(0, 0.6, 0)) @ Matrix.Rotation(t - PI / 2, 4, 'Z'))
    for k in (-1, 1):
        for i in range(4):
            q.box(V(k * 0.26 - 0.045, 0.02 + i * 0.145, 0.0), V(k * 0.26 + 0.045, 0.155 + i * 0.145, 0.185), 0.012, fr)
    deco(d, 'plinth', q)
    deco(d, 'iron', Shape().box(V(-0.19, 0.14, 0.16), V(0.06, 0.175, 0.176), 0.003, fr).box(V(-0.19, 0.5, 0.16), V(0.06, 0.535, 0.176), 0.003, fr).cyl(fr @ V(0.13, 0.34, 0.185), 0.022, 0.03, axis=n, seg=12))
    deco(d, 'glow', Shape().cyl(fr @ V(0, 0.66, 0.158), 0.075, 0.02, axis=n, seg=18))
    deco(d, 'door', Shape().cyl(fr @ V(0, 0.36, 0.17), 0.06, 0.05, axis=n, seg=16, bev=0.008))
    scr(d, fr @ V(0, 0.36, 0.201), n, True)
    anchor(host, P(DOOR, TR(z0 + 0.42), z0 + 0.42), n)


def candle(q, w, f, o, h=0.12):
    q.cyl(o + Z * h / 2, 0.02, h, seg=9)
    f.blob(o + Z * (h + 0.028), (0.014, 0.014, 0.028), seg=7, rings=5)


def rooms(fl):
    # ----- the kitchen, by candlelight
    z, s = T0, fl[0]

    def spot(a, r):
        return P(a, r, z)
    p, d = thing('stove', 'iron', spot(110, 0.55), (0.21, 0.17), 0.46, lambda q: q.box(V(-0.21, -0.17, 0.04), V(0.21, 0.17, 0.4), 0.02).box(V(-0.22, -0.18, 0.4), V(0.22, 0.18, 0.43), 0.006).cyl(V(-0.13, 0.08, 0.68), 0.05, 0.52, seg=14), s, turn=20, at=(0.06, -0.02, 0.6))
    d('glow', lambda q: [q.box(V(-0.12 + 0.05 * k, -0.178, 0.13), V(-0.09 + 0.05 * k, -0.17, 0.23), 0) for k in range(5)])
    d('red', lambda q: q.cyl(V(0.06, -0.02, 0.51), 0.14, 0.15, seg=22, bev=0.012).cyl(V(0.06, -0.02, 0.59), 0.13, 0.02, seg=22, bev=0.005))
    c = spot(-95, 0.42)
    p, d = thing('table', 'wood', c, (0.27, 0.19), 0.34, lambda q: q.cyl(V(0, 0, 0.32), 0.25, 0.035, seg=26, bev=0.008).cyl(V(0, 0, 0.16), 0.04, 0.3, seg=10).cyl(V(0, 0, 0.02), 0.13, 0.04, seg=14), s, at=(0, 0, 0.36))
    w, f = Shape(), Shape()
    for a, b, h in ((-0.17, 0.05, 0.13), (-0.12, -0.13, 0.09), (0.15, -0.12, 0.15), (0.17, 0.08, 0.07), (0.03, 0.18, 0.11)):
        candle(w, None, f, c + V(a, b, 0.337), h)
    deco(p, 'white', w)
    deco(p, 'glow', f)
    folk('helper', 'green', 'denim', spot(195, 0.5), 60, 0.62, 'grey', 'bun', ((-0.1, -0.17, 0.4), (0.14, -0.14, 0.44)), lambda p, k: (deco(p, 'white', Shape().cyl(V(-0.1, -0.19, 0.44) * k, 0.03, 0.05, seg=10)), deco(p, 'cloth_b', Shape().blob(V(0, -0.075, 0.27) * k, (0.085, 0.045, 0.14), seg=10, rings=7))))
    anchor(s, spot(195, 0.5) - Z * 0.007, Z)
    stairs(s, spot(15, 0.5), 60, 0.87)
    # ----- the workshop: the new bulb is on its way
    z, s = T1 + 0.157, fl[1]
    p, d = thing('hand_truck', 'red', spot(-70, 0.36), (0.24, 0.22), 0.69, lambda q: [q.tube([V(k * 0.13, 0.16, 0.03), V(k * 0.13, 0.2, 0.7), V(k * 0.13, 0.27, 0.78)], [0.016] * 3, seg=7) for k in (-1, 1)] + [q.box(V(-0.16, -0.12, 0.025), V(0.16, 0.18, 0.045), 0.005)] + [q.tube([V(-0.13, 0.17 + 0.03 * t, 0.05 + 0.6 * t), V(0.13, 0.17 + 0.03 * t, 0.05 + 0.6 * t)], [0.012] * 2, seg=6) for t in (0.2, 0.5, 0.8, 1.0)], s, turn=-24, at=(0, -0.01, 0.69))
    new_bulb(p, at_(spot(-70, 0.36), -24) @ Matrix.Translation(V(0, -0.01, 0.045)) @ Matrix.Scale(0.94, 4), 0.24, 'bulb', 'glass')
    d('black', lambda q: [q.cyl(V(k * 0.17, 0.16, 0.06), 0.06, 0.04, axis=X, seg=16, bev=0.008) for k in (-1, 1)])
    folk('helper', 'cloth_b', 'denim', spot(55, 0.42), -30, 0.62, 'hair_b', 'tails', ((-0.15, -0.16, 0.42), (0.15, -0.16, 0.42)), lambda p, k: deco(p, 'red', Shape().blob(V(0, 0.01, 0.7) * k, (0.09, 0.09, 0.05), seg=12, rings=6).cyl(V(0, -0.07, 0.69) * k, 0.07, 0.012, seg=14)))
    anchor(s, spot(55, 0.42) - Z * 0.007, Z)

    def rack(q):
        for a in (-0.2, 0.2):
            q.box(V(a - 0.015, -0.08, 0), V(a + 0.015, 0.1, 0.66), 0.004)
        for h in (0.02, 0.24, 0.45, 0.64):
            q.box(V(-0.21, -0.09, h), V(0.21, 0.1, h + 0.022), 0.004)
    p, d = thing('shelves', 'wood', spot(155, 0.46), (0.21, 0.17), 0.66, rack, s, turn=65, at=(0, 0.0, 0.665))
    d('bulb', lambda q: [q.blob(V(-0.13 + 0.09 * k, 0.0, 0.31), (0.034, 0.034, 0.04), seg=9, rings=7) for k in range(4)] + [q.blob(V(-0.1, 0, 0.13), (0.065, 0.065, 0.075), seg=12, rings=8), q.cyl(V(0.09, 0.0, 0.14), 0.022, 0.2, seg=10)])
    d('brass', lambda q: [q.cyl(V(-0.13 + 0.09 * k, 0.0, 0.276), 0.017, 0.03, seg=8) for k in range(4)] + [q.cyl(V(-0.1, 0, 0.055), 0.03, 0.04, seg=10)] + [q.cyl(V(0.09, 0.0, h), 0.024, 0.02, seg=10) for h in (0.05, 0.235)])
    for i, m in enumerate(('red', 'glow', 'green', 'spark')):
        d(m, lambda q: [q.blob(V(-0.15 + 0.027 * (i + 4 * k), 0.0 + 0.03 * math.sin((i + 4 * k) * 1.3), 0.49), (0.014, 0.014, 0.02), seg=6, rings=4) for k in range(3)])  # noqa: B023
    p, d = thing('toolbox', 'red', spot(-150, 0.5), (0.18, 0.17), 0.2, lambda q: q.box(V(-0.17, -0.1, 0), V(0.17, 0.1, 0.18), 0.014), s, turn=-60)
    d('steel', lambda q: q.cyl(V(0, 0, 0.185), 0.155, 0.03, seg=20, bev=0.006).box(V(-0.14, 0.12, 0), V(-0.1, 0.15, 0.5), 0.004, Matrix.Rotation(-0.25, 4, 'X')).cyl(V(0.14, -0.13, 0.05), 0.03, 0.1, seg=8))
    # ----- the bedroom: the watch has fallen asleep
    z, s = T2 + 0.157, fl[2]

    def bunk(q):
        for a in (-0.33, 0.33):
            for b in (-0.14, 0.14):
                q.box(V(a - 0.02, b - 0.02, 0), V(a + 0.02, b + 0.02, 0.64), 0.004)
        for h in (0.13, 0.43):
            q.box(V(-0.33, -0.15, h), V(0.33, 0.15, h + 0.035), 0.005)
    p, d = thing('bunk_bed', 'wood', spot(100, 0.32), (0.34, 0.17), 0.66, bunk, s, turn=10, at=(0.02, 0.0, 0.62))
    d('white', lambda q: [q.box(V(-0.3, -0.13, h), V(0.3, 0.13, h + 0.06), 0.02) for h in (0.165, 0.465)] + [q.box(V(-0.3, -0.1, h), V(-0.17, 0.1, h + 0.05), 0.02) for h in (0.215, 0.515)])
    d('cloth', lambda q: K.blend(q, [(V(0.08, 0, 0.545), (0.24, 0.13, 0.075))], 0.03) and q.cyl(V(0.02, 0, 0.595), 0.15, 0.05, seg=20, bev=0.015))
    d('red', lambda q: K.blend(q, [(V(0.08, 0, 0.24), (0.24, 0.13, 0.07))], 0.03))
    d('skin', lambda q: q.blob(V(-0.22, 0, 0.61), (0.07, 0.066, 0.06), seg=12, rings=8).blob(V(-0.22, 0.0, 0.31), (0.07, 0.066, 0.06), seg=12, rings=8))
    d('hair', lambda q: q.blob(V(-0.25, 0.01, 0.62), (0.06, 0.07, 0.06), seg=10, rings=7).blob(V(-0.25, 0.01, 0.32), (0.06, 0.07, 0.06), seg=10, rings=7))
    p, d = thing('radio_desk', 'wood_b', spot(-90, 0.36), (0.23, 0.17), 0.42, lambda q: q.box(V(-0.23, -0.12, 0.25), V(0.23, 0.13, 0.28), 0.006).box(V(-0.22, -0.11, 0), V(-0.1, 0.12, 0.26), 0.006).box(V(0.18, -0.11, 0), V(0.22, 0.12, 0.26), 0.006), s, turn=20, at=(0.05, 0.02, 0.485))
    d('green', lambda q: q.box(V(-0.12, -0.07, 0.28), V(0.21, 0.12, 0.48), 0.012))
    d('glow', lambda q: q.cyl(V(-0.03, -0.075, 0.38), 0.045, 0.014, axis=Y, seg=16))
    d('black', lambda q: [q.cyl(V(0.08 + 0.07 * k, -0.075, 0.34), 0.018, 0.02, axis=Y, seg=10) for k in (0, 1)] + [q.tube([V(-0.18, -0.02, 0.28), V(-0.18, -0.02, 0.4), V(-0.16, -0.06, 0.45)], [0.01, 0.008, 0.02], seg=7)] + [q.box(V(0.06, -0.078, 0.39), V(0.18, -0.07, 0.45), 0.002)])
    p, d = thing('sea_chest', 'cloth', spot(10, 0.42), (0.17, 0.165), 0.24, lambda q: q.box(V(-0.17, -0.11, 0), V(0.17, 0.11, 0.21), 0.012), s, turn=100)
    d('brass', lambda q: [q.box(V(k * 0.12 - 0.014, -0.115, 0), V(k * 0.12 + 0.014, 0.115, 0.216), 0.002) for k in (-1, 1)])
    d('red', lambda q: q.cyl(V(0, 0, 0.225), 0.155, 0.045, seg=20, bev=0.015))
    p, d = thing('laundry', 'wood', spot(200, 0.38), (0.165, 0.165), 0.3, lambda q: q.cyl(V(0, 0, 0.11), 0.13, 0.22, r2=0.155, seg=20), s, mc=0.1)
    d('white', lambda q: q.blob(V(0.0, 0.0, 0.22), (0.14, 0.14, 0.075), seg=14, rings=8))
    d('navy', lambda q: q.tube([V(0.08, -0.02, 0.27), V(0.15, -0.06, 0.22), V(0.18, -0.1, 0.12)], [0.03, 0.028, 0.03], seg=7).blob(V(-0.05, 0.03, 0.27), (0.07, 0.06, 0.03), seg=9, rings=6))


def new_bulb(p, g, r, glass, thread):
    """A giant light bulb standing on its cap, with a bow round it."""
    q = Shape()
    K.turned(q, [(r * 0.45, 0.2), (r * 0.5, 0.26), (r * 0.8, 0.34), (r, 0.45), (r * 0.98, 0.54), (r * 0.75, 0.63), (r * 0.4, 0.67), (0.02, 0.68)], seg=26)
    deco(p, glass, place(q, g))
    q = Shape().cyl(V(0, 0, 0.02), r * 0.2, 0.04, seg=12).cyl(V(0, 0, 0.12), r * 0.46, 0.17, seg=20, bev=0.01)
    for k in range(3):
        K.torus(q, V(0, 0, 0.07 + 0.05 * k), r * 0.47, 0.012, seg=20, ring=5)
    deco(p, 'brass', place(q, g))
    q = Shape().tube([V(-0.03, 0, 0.2), V(-0.06, 0, 0.46), V(-0.02, 0, 0.5), V(0.02, 0, 0.44), V(0.06, 0, 0.46), V(0.03, 0, 0.2)], [0.007] * 6, seg=5)
    deco(p, 'steel', place(q, g))
    deco(p, 'cloth_b', place(K.torus(Shape(), V(0, 0, 0.4), r * 0.95, 0.016, seg=26, ring=6).cyl(V(0, 0, 0.668), 0.155, 0.03, seg=18, bev=0.008), g))


def stairs(host, c, turn, h):
    """A spiral staircase."""
    n = 11
    rise = h / n

    def look(q):
        q.cyl(V(0, 0, h / 2), 0.035, h, seg=10)
        for k in range(n):
            a = (turn + k * 26) * D2R
            pts = [V(r * math.cos(a + t), r * math.sin(a + t), rise * (k + 0.6)) for r, t in ((0.03, -0.4), (0.23, -0.24), (0.23, 0.24), (0.03, 0.4))]
            q.prism(pts, Z * 0.022)
            q.cyl(V(0.21 * math.cos(a), 0.21 * math.sin(a), rise * (k + 0.6) + 0.1), 0.007, 0.2, seg=5)
        q.tube([V(0.21 * math.cos((turn + k * 26) * D2R), 0.21 * math.sin((turn + k * 26) * D2R), min(rise * (k + 0.6) + 0.21, h)) for k in range(n)], [0.012] * n, seg=6)
    p, d = thing('spiral_stairs', 'iron', c, (0.18, 0.18), h, look, host, at=(0, 0, h))
    d('iron', lambda q: q.cyl(V(0, 0, h - 0.012), 0.15, 0.024, seg=18))
    return p


# ===================================================================== the gallery and the lamp room =====================================================================
def moth(name, a, r, turn, sign, m=('moth', 'moth_b', 'moth_c')):
    """A moth with sunglasses it doesn't need tonight."""
    c = P(a, r, P1 + 0.007)

    def body(q):
        K.blend(q, [(V(0, 0.02, 0.24), (0.095, 0.085, 0.19)), (V(0, 0, 0.4), (0.105, 0.095, 0.08)), (V(0, -0.02, 0.54), (0.085, 0.085, 0.08))], 0.03)
        for k in (-1, 1):
            q.tube([V(k * 0.045, 0, 0.12), V(k * 0.05, -0.02, 0.01)], [0.026, 0.024], seg=7)
    p, d = thing(name, m[0], c, (0.17, 0.165), 0.66, body, None, turn=turn, at=(0, 0.0, 0.645))
    d(m[0], lambda q: q.cyl(V(0, 0.0, 0.615), 0.05, 0.05, seg=14))

    def wing(k, up, lift, s):
        w = [(0.02, 0.36), (0.16, 0.62), (0.31, 0.68), (0.36, 0.56), (0.28, 0.4), (0.12, 0.3)] if up else [(0.02, 0.34), (0.14, 0.32), (0.29, 0.36), (0.31, 0.2), (0.22, 0.08), (0.08, 0.12)]
        cx, cz = sum(x for x, _ in w) / 6, sum(z for _, z in w) / 6
        return [V(k * (cx + (x - cx) * s), 0.08 + 0.18 * (cx + (x - cx) * s) + lift, cz + (z - cz) * s) for x, z in w]
    for m2, s, lift in ((m[1], 1.0, 0.0), (m[2], 0.55, -0.006)):
        d(m2, lambda q: [q.prism(wing(k, u, lift, s), V(0, 0.014 - 2 * lift, 0), 0.0) for k in (-1, 1) for u in (0, 1)])  # noqa: B023
    d(m[2], lambda q: [q.tube([V(k * 0.03, -0.04, 0.61), V(k * 0.09, -0.07, 0.7), V(k * 0.15, -0.06, 0.74)], [0.01, 0.014, 0.004], seg=5) for k in (-1, 1)])
    d(m[1], lambda q: q.blob(V(0, -0.055, 0.42), (0.085, 0.05, 0.07), seg=10, rings=7))
    d('black', lambda q: [q.box(V(k * 0.045 - 0.036, -0.115, 0.53), V(k * 0.045 + 0.036, -0.093, 0.583), 0.01) for k in (-1, 1)] + [q.box(V(-0.09, -0.104, 0.567), V(0.09, -0.096, 0.578), 0)])
    if sign:
        d('wood', lambda q: q.tube([V(0.17, -0.14, 0.12), V(0.17, -0.14, 0.62)], [0.012, 0.012], seg=6))
        d(m[0], lambda q: q.tube([V(0.08, -0.04, 0.4), V(0.17, -0.14, 0.36)], [0.02, 0.018], seg=6).tube([V(-0.08, -0.04, 0.4), V(-0.15, -0.08, 0.32)], [0.02, 0.016], seg=6))
        fr = at_(c, turn) @ frame(V(0.17, -0.16, 0.76), X, Z, -Y)
        deco(p, 'white', Shape().box(V(-0.15, -0.12, 0), V(0.15, 0.12, 0.016), 0.004, fr))
        if sign == 'heart':
            decal(deco(p, 'glow', bulb_sign(Shape(), fr @ Matrix.Translation(V(0.065, 0.02, 0.018)), 0.05)))
            decal(deco(p, 'red', K.heart(Shape(), fr @ Matrix.Translation(V(-0.07, 0, 0.018)), 0.05, 0.004)))
        else:
            decal(deco(p, 'glow', bulb_sign(Shape(), fr @ Matrix.Translation(V(-0.03, 0.02, 0.018)), 0.06)))
            K.text(B, p, 'red', '!', fr @ Matrix.Translation(V(0.09, 0, 0.018)), 0.15, 0.004)
    else:                                           # this one brought sun cream
        d('cloth_b', lambda q: q.cyl(V(-0.16, -0.1, 0.33), 0.03, 0.1, seg=10, bev=0.006))
        d(m[0], lambda q: q.tube([V(-0.08, -0.04, 0.4), V(-0.16, -0.09, 0.33)], [0.02, 0.016], seg=6).tube([V(0.08, -0.04, 0.4), V(0.13, -0.09, 0.45)], [0.02, 0.016], seg=6))
        d('red', lambda q: K.torus(q, V(0, 0.01, 0.15), 0.13, 0.036, seg=22, ring=7))
    for q_ in DECKS:
        if q_[0] <= (a + 135) % 360 < q_[1]:
            anchor(q_[2], c - Z * 0.007, Z)
    return p


DECKS = []


def gallery():
    for k in range(4):
        a0, a1 = -135 + 90 * k + 0.25, -45 + 90 * k - 0.25
        am = (a0 + a1) / 2
        f = Fine()
        f.look(lambda q: K.shell(q, lambda a, r: P(a, r, P1), lambda a, r: P(a, r, P1 - 0.09), (a0, a1), (0.06, PR), (16, 6)))  # noqa: B023
        f.look(lambda q: K.shell(q, lambda a, z: P(a, PR + 0.015, z), lambda a, z: P(a, PR - 0.03, z), (a0, a1), (T3 + 0.007, P1 + 0.012), (16, 1)))  # noqa: B023
        K.shell(f.px, lambda a, r: P(a, r, P1), lambda a, r: P(a, r, T3 + 0.007), (a0, a1), (0.06, PR + 0.015), (6, 1))
        d = part('gallery', 'deck', f)
        DECKS.append((90 * k, 90 * k + 90, d))
        g = Shape()
        for i in range(1, 9):
            a = a0 + (a1 - a0) * i / 9
            K.skin(g, lambda s, r: (P(a, r, P1) + V(-math.sin(a * D2R), math.cos(a * D2R), 0) * s, Z), (-0.006, 0.006), (0.62, PR - 0.03), (1, 1), 0.003)  # noqa: B023
        K.skin(g, lambda a, q_: (P(a, 0.92 + q_, P1), Z), (a0 + 1, a1 - 1), (-0.006, 0.006), (12, 1), 0.003)
        decal(deco(d, 'deck_b', g))
        q = Shape()
        for a in (a0 + 9, a0 + 33, a1 - 33, a1 - 9):      # curled brackets underneath
            t = V(-math.sin(a * D2R), math.cos(a * D2R), 0) * 0.05
            r0 = TR(T3)
            q.prism([P(a, r0 - 0.02, T3 + 0.1) - t / 2, P(a, PR - 0.06, T3 + 0.1) - t / 2, P(a, PR - 0.06, T3 + 0.02) - t / 2] + [P(a, r0 + 0.02 + (PR - 0.1 - r0) * (1 - math.sin(b)), T3 - 0.34 + 0.34 * math.cos(b) + 0.02) - t / 2 for b in span(0.1, PI / 2, 6)] + [P(a, r0 - 0.02, T3 - 0.36) - t / 2], t)
        deco(d, 'lantern', q)
        scr(d, P(am - 21, PR + 0.015, P1 - 0.085), out(am - 21), True)
        scr(d, P(am + 21, PR + 0.015, P1 - 0.085), out(am + 21), min_cx=0.15)
        if k % 2:
            anchor(d, P(am, 0.18, P1), Z)
        # the railing
        n = 6
        r0, r1 = a0 + 1, a1 - 1
        pts = [P(r0 + (r1 - r0) * i / n, PR - 0.04, P1 + 0.007) for i in range(n + 1)]
        f = Fine()
        for a, b in zip(pts, pts[1:]):
            e = (b - a).normalized()
            f.px.box(V(0, -0.025, 0), V((b - a).length, 0.025, 0.4), 0, frame(a, e, Z.cross(e), Z))

        def bars(q):
            for h in (0.05, 0.38):
                q.tube([p_ + Z * h for p_ in pts], [0.012 if h < 0.1 else 0.02] * len(pts), seg=7)  # noqa: B023
            for i in range(25):
                t = i / 24 * n
                j = min(int(t), n - 1)
                o = pts[j].lerp(pts[j + 1], t - j)  # noqa: B023
                q.cyl(o + Z * 0.2, 0.014 if i % 4 == 0 else 0.007, 0.4, seg=6)
        f.look(bars)
        r = part('railing', 'rail', f)
        t = out(am)
        fr = facing(P(am, PR - 0.01, P1 + 0.23), t)
        q = K.torus(Shape(), fr @ V(0, 0, 0.0), 0.15, 0.045, axis=t, seg=26, ring=8)
        deco(r, 'white', q)
        q = Shape()
        for i in range(4):
            K.torus(q, fr @ V(0, 0, 0.0), 0.15, 0.048, axis=t, seg=5, ring=8, a0=90 * i - 18, a1=90 * i + 18)
        deco(r, 'band', q)
        deco(r, 'white', Shape().cyl(fr @ V(0, 0, -0.005), 0.11, 0.035, axis=t, seg=18))
        scr(r, fr @ V(0, 0, 0.014), t, True)
    # the keeper, catching the new light
    c = P(-62, 0.94, P1 + 0.007)

    def keeper(p, k):
        deco(p, 'grey', Shape().blob(V(0, -0.055, 0.575) * k, (0.075, 0.055, 0.075), seg=12, rings=8))
        q = Shape().blob(V(0, 0.01, 0.68) * k, (0.092, 0.095, 0.07), seg=14, rings=8)
        q.cyl(V(0, 0.02, 0.655) * k, 0.125, 0.016, axis=V(0, 0.22, 1), seg=18)
        deco(p, 'oilskin', q)
        n0, n1 = V(0.18, -0.12, 0.45) * k, V(0.33, -0.2, 0.85) * k
        deco(p, 'wood', Shape().tube([n0 + (n0 - n1) * 0.35, n1], [0.012, 0.01], seg=6))
        ax = V(0.9, -0.3, 0.25).normalized()
        deco(p, 'steel', K.torus(Shape(), n1 + V(0.03, -0.01, 0.1), 0.1, 0.009, axis=ax, seg=20, ring=5))
        net = Shape()
        K.turned(net, [(0.1, 0.0), (0.09, 0.08), (0.06, 0.16), (0.012, 0.22)], n1 + V(0.03, -0.01, 0.1), -ax, seg=14)
        deco(p, 'glass', net)
        deco(p, 'firefly', Shape().blob(n1 + V(-0.03, 0.01, 0.09), (0.018,) * 3, seg=7, rings=5).blob(n1 + V(-0.08, 0.02, 0.06), (0.016,) * 3, seg=7, rings=5))
    folk('keeper', 'oilskin', 'navy', c, 24, 0.7, 'grey', 'short', ((-0.18, -0.1, 0.52), (0.18, -0.12, 0.45)), keeper)
    anchor(DECKS[0][2], c - Z * 0.007, Z)
    moth('moth', -116, 0.97, -30, 'heart')
    moth('moth', -12, 0.985, 74, 'help')
    moth('moth', 62, 0.97, 150, None)
    c = P(122, 0.94, P1 + 0.007)
    folk('helper', 'plum', 'navy', c, 205, 0.62, 'hair', 'bun', ((-0.13, -0.05, 0.6), (0.17, -0.08, 0.38)), lambda p, k: deco(p, 'black', Shape().box(V(-0.135, -0.05, 0.54) * k, V(-0.105, 0.0, 0.66) * k, 0.006)), min_cx=0.05)
    anchor(DECKS[2][2], c - Z * 0.007, Z, 0.05)
    # the hoist with the old bulb
    c = P(180, 0.9, P1 + 0.007)
    hk = V(c.x - 0.92, c.y, 6.2)
    p, d = thing('hoist', 'iron', c, (0.17, 0.17), 0.8, lambda q: q.cyl(V(0, 0, 0.04), 0.15, 0.08, seg=20, bev=0.01).tube(*K.flowing([V(0, 0, 0.05), V(0, 0, 0.6), V(-0.06, 0, 0.9), V(-0.25, 0, 1.05), V(-0.5, 0, 1.06), V(-0.8, 0, 1.0)], [0.06, 0.052, 0.048, 0.044, 0.04, 0.04], 3), seg=10).cyl(V(-0.79, 0, 1.0), 0.1, 0.1, axis=X, seg=18, bev=0.012), DECKS[3][2], at=(0.0, 0.0, 1.0))
    d('iron', lambda q: q.cyl(V(0, 0, 0.97), 0.1, 0.05, seg=16, bev=0.008).tube([V(0, 0, 0.45), V(-0.4, 0, 1.06)], [0.02, 0.016], seg=6))
    d('steel', lambda q: q.cyl(V(0, -0.09, 0.4), 0.055, 0.12, axis=Y, seg=14))
    anchor(p, c + V(-0.84, 0, 1.0), -X)
    f = Fine()
    r = 0.36
    wh = c + V(-0.922, 0, 1.0)                      # the wheel it hangs from
    f.px.cyl(wh, 0.18, 0.15, axis=X, seg=14)
    f.px.cyl(hk - Z * 0.157, 0.2, 0.3, seg=14)
    f.px.cyl(hk - Z * 0.75, r, 0.88, seg=14)

    def cap(q):
        q.cyl(hk - Z * 0.03, 0.12, 0.045, seg=20, bev=0.01, r2=0.09).cyl(hk - Z * 0.19, 0.19, 0.27, seg=26, bev=0.012)
        for i in range(4):
            K.torus(q, hk - Z * (0.09 + 0.062 * i), 0.192, 0.017, seg=26, ring=6)
    f.look(cap)
    f.look(lambda q: K.hoop(q, [(0.05, -0.05), (0.165, -0.05), (0.13, -0.015), (0.13, 0.015), (0.165, 0.05), (0.05, 0.05)], wh, X, 24).cyl(wh, 0.055, 0.14, axis=X, seg=12))
    o = part('old_bulb', 'brass', f)
    deco(o, 'steel', Shape().tube([wh - Z * 0.12, hk + Z * 0.0], [0.012, 0.012], seg=6).cyl(hk + Z * 0.01, 0.07, 0.05, seg=14, bev=0.008))
    q = Shape()
    K.turned(q, [(0.17, -0.3), (0.19, -0.38), (0.27, -0.5), (r, -0.7), (r, -0.86), (0.29, -1.05), (0.16, -1.16), (0.02, -1.19)], hk, seg=30)
    deco(o, 'soot', q)
    deco(o, 'black', Shape().tube([hk + V(-0.05, 0, -0.3), hk + V(-0.1, 0, -0.66), hk + V(-0.07, 0.02, -0.72), hk + V(-0.09, 0, -0.62)], [0.009] * 4, seg=5).tube([hk + V(0.05, 0, -0.3), hk + V(0.11, 0, -0.68), hk + V(0.05, 0.03, -0.8), hk + V(0.06, 0.03, -0.92)], [0.009] * 4, seg=5))
    q = Shape()                                     # a sad face, somebody has drawn it in the soot
    fr = facing(hk + V(-0.0, -r - 0.004, -0.76), -Y)
    for k in (-1, 1):
        q.blob(fr @ V(k * 0.09, 0.06, 0), (0.022, 0.012, 0.03), seg=8, rings=5)
    K.torus(q, fr @ V(0, -0.12, -0.012), 0.08, 0.011, axis=-Y, seg=12, ring=5, a0=20, a1=160)
    decal(deco(o, 'white', q))
    deco(o, 'brass', Shape().cyl(hk + V(-r, 0, -0.78), 0.05, 0.05, axis=X, seg=16, bev=0.008))
    scr(o, hk + V(-r - 0.027, 0, -0.78), -X, True)


def lamp_room():
    # the pedestal, the lens in two halves, and the jar
    z = P1 + 0.007
    f = Fine()
    f.px.cyl(V(TX, TY, z + 0.2), 0.36, 0.4, seg=16)
    f.look(lambda q: K.turned(q, [(0.36, 0), (0.36, 0.05), (0.2, 0.1), (0.16, 0.2), (0.2, 0.3), (0.36, 0.35), (0.36, 0.4)], V(TX, TY, z), seg=32))
    p = part('pedestal', 'iron', f)
    q = Shape()
    K.gear(q, V(TX, TY, z + 0.2), Z, 0.21, 22, 0.05, 0.03)
    deco(p, 'brass', q)
    zl = z + 0.407
    c = V(TX, TY, zl)
    anchor(p, c - Z * 0.007, Z)
    f = Fine()
    f.px.cyl(c + Z * 0.23, 0.17, 0.46, seg=12)
    f.look(lambda q: q.cyl(c + Z * 0.44, 0.155, 0.05, seg=22, bev=0.01))
    j = part('jar', 'brass', f)
    q = Shape()
    K.turned(q, [(0.15, 0.005), (0.165, 0.03), (0.165, 0.32), (0.14, 0.38), (0.14, 0.42)], c, seg=24)
    deco(j, 'glass', q)
    deco(j, 'firefly', Shape().blob(c + V(0.05, -0.04, 0.12), (0.022,) * 3, seg=8, rings=6))
    q, b = Shape(), Shape()
    for _ in range(17):
        o = c + V(RND.uniform(-0.09, 0.09), RND.uniform(-0.09, 0.09), RND.uniform(0.06, 0.34))
        q.blob(o, (0.02, 0.02, 0.024), seg=7, rings=5)
        b.blob(o + Z * 0.024, (0.012, 0.012, 0.014), seg=6, rings=4)
    for o in (P(-75, 0.78, 6.9), P(-100, 1.0, 6.75), P(-30, 0.95, 7.05), P(-60, 1.35, 6.95), P(-135, 0.95, 6.95), P(20, 1.1, 6.8), P(-85, 1.45, 6.4)):
        q.blob(o, (0.022,) * 3, seg=7, rings=5)
        b.blob(o + Z * 0.026, (0.013,) * 3, seg=6, rings=4)
    deco(j, 'firefly', q)
    deco(j, 'black', b)
    deco(j, 'green', Shape().tube([c + V(-0.03, 0.03, 0.01), c + V(-0.05, 0.02, 0.18), c + V(0.0, 0.05, 0.3)], [0.008, 0.007, 0.004], seg=5))
    scr(j, c + Z * 0.466, Z, True)
    for k, (a0, a1) in enumerate(((-179, -1), (1, 179))):
        f = Fine()
        R = 0.36
        prof = lambda t: R - 0.12 * abs(t) ** 2.2 + 0.0  # noqa: E731
        K.shell(f.px, lambda a, t: P(a, prof(t), zl + 0.3 + 0.28 * t), lambda a, t: P(a, prof(t) - 0.05, zl + 0.3 + 0.28 * t), (a0, a1), (-1, 1), (8, 3))

        def rings(q):
            for i in range(10):                    # the prisms, each a ring of its own
                t = -0.92 + 1.84 * i / 9
                h = 0.021
                rr = prof(t)
                w = 0.02 + 0.022 * (1 - abs(t))
                K.shell(q, lambda a, u: P(a, rr + (w if abs(u) < 0.5 else 0.0) - 0.02, zl + 0.3 + 0.28 * t + h * u), lambda a, u: P(a, rr - 0.045, zl + 0.3 + 0.28 * t + h * u), (a0, a1), (-1, 1), (13, 4))  # noqa: B023
        f.look(rings)
        p = part('lens', 'lens', f)
        q = Shape()
        for a in (a0 + 1, (a0 + a1) / 2, a1 - 1):
            q.tube([P(a, prof(t) + 0.018, zl + 0.3 + 0.28 * t) for t in span(-1, 1, 8)], [0.012] * 9, seg=6)
        am = (a0 + a1) / 2
        for t in (-1, 1):
            K.shell(q, lambda a, u: P(a, prof(t) + 0.02, zl + 0.3 + 0.28 * t + u), lambda a, u: P(a, prof(t) - 0.05, zl + 0.3 + 0.28 * t + u), (a0, a1), (-0.014, 0.014), (18, 1))  # noqa: B023
        q.cyl(P(am, R + 0.03, zl + 0.3), 0.075, 0.03, axis=out(am), seg=18, bev=0.006)
        deco(p, 'brass', q)
        scr(p, P(am, R + 0.046, zl + 0.3), out(am), True)
    # six panels of glass round it
    ap = 0.61
    w = ap * math.tan(PI / 6) - 0.004
    for k in range(6):
        a = -90 + 60 * k
        fr = facing(P(a, ap, z), out(a))
        h = L1 - z
        f = Fine()
        f.px.box(V(-w, 0, -0.05), V(w, h, 0), 0, fr)

        def panel(q):
            q.box(V(-w, 0, -0.05), V(w, 0.32, 0), 0.008, fr)  # noqa: B023
            q.box(V(-w, h - 0.07, -0.05), V(w, h, 0.0), 0.006, fr)  # noqa: B023
            for s in (-1, 1):
                q.box(V(s * (w - 0.02) - 0.02, 0.3, -0.05), V(s * (w - 0.02) + 0.02, h - 0.05, 0), 0.004, fr)  # noqa: B023
        f.look(panel)
        p = part('lamp_room', 'lantern', f)
        q = Shape()
        for s in (-1, 1):                          # diamonds
            q.tube([fr @ V(s * (w - 0.03), 0.32, -0.02), fr @ V(-s * (w - 0.03), h - 0.07, -0.02)], [0.009, 0.009], seg=5)
        deco(p, 'lantern', q)
        deco(p, 'glass', Shape().box(V(-w + 0.03, 0.3, -0.032), V(w - 0.03, h - 0.06, -0.022), 0, fr))
        deco(p, 'band', Shape().box(V(-w + 0.04, 0.05, 0), V(w - 0.04, 0.27, 0.008), 0.004, fr))
        deco(p, 'lantern', Shape().cyl(fr @ V(0, 0.16, 0.012), 0.085, 0.02, axis=out(a), seg=20, bev=0.005))
        scr(p, fr @ V(0, 0.16, 0.024), out(a), True)
    # the dome
    z = L1 + 0.007
    prof = [(0.84, z), (0.84, z + 0.07), (0.79, z + 0.1), (0.73, z + 0.22), (0.6, z + 0.38), (0.4, z + 0.51), (0.2, z + 0.57), (0.02, z + 0.59)]
    inn = [(0.02, z + 0.5), (0.35, z + 0.42), (0.6, z + 0.2), (0.7, z)]
    px = [(0.82, z), (0.74, z + 0.2), (0.6, z + 0.38), (0.4, z + 0.51), (0.02, z + 0.59), (0.02, z + 0.46), (0.35, z + 0.38), (0.6, z + 0.17), (0.7, z)]
    for k in range(4):
        a0, a1 = -135 + 90 * k + 0.3, -45 + 90 * k - 0.3
        am = (a0 + a1) / 2
        f = Fine()
        K.sweep(f, prof + inn, a0 * D2R, a1 * D2R, lambda a, r, z_: V(TX + r * math.cos(a), TY + r * math.sin(a), z_), 0.09, px=px, px_st=0.2)
        d = part('dome', 'dome', f)
        q = Shape()
        for a in (a0 + 0.8, a0 + 22.4, am, a1 - 22.4, a1 - 0.8):
            q.tube([P(a, r + 0.004, z_ + 0.004) for r, z_ in prof[2:]], [0.013] * 6, seg=5)
        K.shell(q, lambda a, u: P(a, 0.865, z + u), lambda a, u: P(a, 0.8, z + u), (a0, a1), (0.0, 0.075), (14, 1))
        deco(d, 'dome_b', q)
        s = (am - 11)
        n = (out(s) * 0.62 + Z * 0.78).normalized()
        scr(d, P(s, 0.6, z + 0.38), n, True)
        if k % 2:
            anchor(d, P(am, 0.19, z + 0.55), Z)
    # the weather vane
    zt = z + 0.55
    f = Fine()
    f.px.cyl(V(TX, TY, zt + 0.16), 0.36, 0.32, seg=14)
    f.look(lambda q: K.turned(q, [(0.36, -0.06), (0.34, 0.0), (0.2, 0.05), (0.17, 0.1), (0.2, 0.17), (0.2, 0.25), (0.12, 0.34), (0.03, 0.38)], V(TX, TY, zt), seg=30).cyl(V(TX, TY, zt + 0.6), 0.016, 0.5, seg=8))
    p = part('weather_vane', 'brass', f)
    q = Shape()
    a = V(math.cos(-0.35), math.sin(-0.35), 0)
    o = V(TX, TY, zt + 0.72)
    fr = frame(o, a, Z, a.cross(Z))
    q.box(V(-0.3, -0.008, -0.008), V(0.32, 0.008, 0.008), 0, fr)
    q.prism([fr @ V(0.4, 0, -0.008), fr @ V(0.29, 0.06, -0.008), fr @ V(0.29, -0.06, -0.008)], fr.to_3x3() @ Z * 0.016)
    q.prism([fr @ V(x, y, -0.01) for x, y in ((-0.17, 0.02), (0.12, 0.02), (0.17, 0.09), (-0.2, 0.09))], fr.to_3x3() @ Z * 0.02)       # a little ship
    q.prism([fr @ V(x, y, -0.008) for x, y in ((-0.02, 0.1), (-0.02, 0.28), (0.13, 0.1))], fr.to_3x3() @ Z * 0.016)
    q.prism([fr @ V(x, y, -0.008) for x, y in ((-0.04, 0.1), (-0.04, 0.25), (-0.15, 0.1))], fr.to_3x3() @ Z * 0.016)
    q.blob(V(TX, TY, zt + 0.86 + 0.18), (0.03,) * 3, seg=8, rings=6)
    q.cyl(V(TX, TY, zt + 0.95), 0.01, 0.3, seg=6)
    q.cyl(V(TX, TY - 0.2, zt + 0.21), 0.075, 0.03, axis=Y, seg=16, bev=0.005)
    deco(p, 'brass', q)
    scr(p, V(TX, TY - 0.361, zt + 0.21), -Y, True)


# ===================================================================== the keeper's house =====================================================================
def house():
    """The keeper's other half sleeps through it all: finally no light through the curtains every eight seconds."""
    x0, x1, y0, y1 = -2.86, -1.42, -2.42, -1.18
    z0 = TZ + 0.007
    zf = z0 + 0.13
    h = 0.78
    ze = zf + 0.007 + h
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    rise = 0.62
    fl = part('house_floor', 'plinth_b', bx(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, z0, zf, 0.4), bev=0.012, seg=1)
    decal(deco(fl, 'planks', Shape().box(V(x0 + 0.09, y0 + 0.09, zf), V(x1 - 0.09, y1 - 0.09, zf + 0.003), 0)))
    decal(deco(fl, 'wood_b', K.joints(Shape(), x0 + 0.1, x1 - 0.1, y0 + 0.1, y1 - 0.1, zf + 0.003, 0.7, 0.11, bond=True)))
    for x, y in ((xm, y0 + 0.25), (xm - 0.3, y1 - 0.3)):
        anchor(TURF['front'], V(x, y, TZ), Z)
    t = 0.085
    zw = zf + 0.007
    walls = {}
    for nm, lo, hi, o, n, ln in (('front', V(x0, y0, zw), V(x1, y0 + t, ze), V(xm, y0, zw), -Y, x1 - x0), ('back', V(x0, y1 - t, zw), V(x1, y1, ze), V(xm, y1, zw), Y, x1 - x0),
                                 ('left', V(x0, y0 + t + G, zw), V(x0 + t, y1 - t - G, ze), V(x0, ym, zw), -X, y1 - y0 - 0.18), ('right', V(x1 - t, y0 + t + G, zw), V(x1, y1 - t - G, ze), V(x1, ym, zw), X, y1 - y0 - 0.18)):
        f = Fine()
        f.box(lo, hi, 0.0, step=0.2)
        fr = facing(o, n)
        gab = nm in ('left', 'right')
        if gab:
            pts = [V(-ln / 2 - 0.08, h - 0.01, 0), V(ln / 2 + 0.08, h - 0.01, 0), V(0, h + rise - 0.06, 0)]
            f.prism([fr @ V(p.x * 0.97, p.y, -t + 0.002) for p in pts], n * (t - 0.004))
        w = part('house_' + nm, 'plaster', f, bev=0.012, seg=1)
        walls[nm] = w, fr
        q = Shape()
        for _ in range(11):                       # bricks where the plaster has come off
            u, v = RND.uniform(-ln / 2 + 0.1, ln / 2 - 0.1), RND.choice((0.06, 0.12, 0.18, h - 0.1))
            q.box(V(u - 0.05, v - 0.022, -0.01), V(u + 0.05, v + 0.022, 0.012), 0.004, fr)
        deco(w, 'brick', q)
        if gab:
            deco(w, 'frame', Shape().cyl(fr @ V(0, h + 0.2, 0.0), 0.11, 0.05, axis=n, seg=20))
            deco(w, 'black', Shape().cyl(fr @ V(0, h + 0.2, 0.014), 0.085, 0.04, axis=n, seg=20))
        anchor(fl, o - n * t / 2 - Z * 0.007, Z) if False else None
    # front: a door and a window with the curtains shut
    w, fr = walls['front']
    f = Fine()
    f.px.box(V(0.13, 0.0, -0.002), V(0.51, 0.62, 0.14), 0, fr)
    f.look(lambda q: q.box(V(0.15, 0.0, 0), V(0.49, 0.6, 0.06), 0.01, fr))
    d = part('house_door', 'frame', f)
    q = Shape()
    for s in (0.155, 0.485):
        q.box(V(s - 0.03, 0, 0), V(s + 0.03, 0.63, 0.085), 0.008, fr)
    q.box(V(0.11, 0.58, 0), V(0.53, 0.65, 0.1), 0.01, fr)
    q.cyl(fr @ V(0.32, 0.32, 0.09), 0.135, 0.08, axis=-Y, seg=22, bev=0.02)       # a wreath
    deco(d, 'wood_b', q)
    deco(d, 'fir', K.torus(Shape(), fr @ V(0.32, 0.32, 0.1), 0.125, 0.036, axis=-Y, seg=22, ring=7))
    deco(d, 'red', Shape().blob(fr @ V(0.32, 0.18, 0.135), (0.05, 0.02, 0.03), seg=9, rings=6).blob(fr @ V(0.2, 0.36, 0.13), (0.018,) * 3, seg=6, rings=4).blob(fr @ V(0.42, 0.4, 0.13), (0.018,) * 3, seg=6, rings=4))
    scr(d, fr @ V(0.32, 0.32, 0.142), -Y, True)
    anchor(w, fr @ V(0.32, 0.32, 0), -Y)
    scr(w, fr @ V(-0.07, 0.4, 0), -Y, True)

    def shut(w, fr, u, mc=0.0):
        f = Fine()
        f.px.box(V(u - 0.21, 0.26, -0.002), V(u + 0.21, 0.66, 0.14), 0, fr)
        f.look(lambda q: [q.box(V(u - 0.2, 0.27, 0), V(u + 0.2, 0.31, 0.12), 0.008, fr), q.box(V(u - 0.2, 0.62, 0), V(u + 0.2, 0.66, 0.09), 0.008, fr), q.box(V(u - 0.2, 0.3, 0), V(u - 0.16, 0.63, 0.08), 0.006, fr), q.box(V(u + 0.16, 0.3, 0), V(u + 0.2, 0.63, 0.08), 0.006, fr)])
        d = part('house_window', 'white', f, mc)
        n = fr.to_3x3() @ Z
        q = Shape()
        for i in range(8):
            q.cyl(fr @ V(u - 0.14 + 0.04 * i, 0.465, 0.03), 0.024, 0.32, seg=8)
        deco(d, 'cloth', q)
        deco(d, 'white', Shape().cyl(fr @ V(u, 0.465, 0.075), 0.1, 0.05, axis=n, seg=20, bev=0.01).box(V(u - 0.17, 0.455, 0.045), V(u + 0.17, 0.475, 0.07), 0, fr).box(V(u - 0.01, 0.3, 0.045), V(u + 0.01, 0.63, 0.07), 0, fr))
        q = Shape()
        q.box(V(u - 0.19, 0.2, 0.06), V(u + 0.19, 0.27, 0.15), 0.008, fr)
        deco(d, 'wood', q)
        fl_ = Shape()
        for i in range(9):
            fl_.blob(fr @ V(u - 0.16 + 0.04 * i, 0.285 + 0.012 * (i % 2), 0.11), (0.026, 0.026, 0.024), seg=6, rings=4)
        deco(d, 'heather', fl_)
        scr(d, fr @ V(u, 0.465, 0.141), n, True, mc)
        anchor(w, fr @ V(u, 0.465, 0), n, mc)
        return d
    shut(w, fr, -0.46)
    w, fr = walls['right']
    shut(w, fr, 0.0)
    scr(w, fr @ V(0.38, 0.2, 0), X, True)
    scr(w, fr @ V(-0.38, 0.2, 0), X, min_cx=0.1)
    w, fr = walls['left']
    scr(w, fr @ V(-0.25, 0.42, 0), -X, True)
    scr(w, fr @ V(0.15, 0.75, 0), -X, True)
    w, fr = walls['back']
    scr(w, fr @ V(-0.12, 0.42, 0), Y, True)
    scr(w, fr @ V(0.42, 0.4, 0), Y)
    # the bed
    c = V(xm - 0.18, ym + 0.13, zf + 0.007)
    p, d = thing('bed', 'wood', c, (0.4, 0.27), 0.46, lambda q: q.box(V(-0.42, -0.27, 0.06), V(0.42, 0.27, 0.16), 0.014).box(V(-0.45, -0.28, 0), V(-0.39, 0.28, 0.5), 0.02).box(V(0.39, -0.28, 0), V(0.45, 0.28, 0.3), 0.02), fl, at=(0.1, 0, 0.47))
    d('white', lambda q: q.box(V(-0.39, -0.25, 0.15), V(0.39, 0.25, 0.24), 0.03).box(V(-0.37, -0.2, 0.23), V(-0.17, 0.2, 0.31), 0.035))
    d('cloth', lambda q: K.blend(q, [(V(0.1, 0, 0.27), (0.33, 0.26, 0.12)), (V(0.08, 0.0, 0.36), (0.2, 0.15, 0.09))], 0.04) and q.cyl(V(0.1, 0, 0.435), 0.155, 0.055, seg=20, bev=0.02))
    d('skin', lambda q: q.blob(V(-0.25, 0, 0.36), (0.085, 0.08, 0.075), seg=14, rings=9).blob(V(-0.25, 0, 0.435), (0.016, 0.02, 0.018), seg=7, rings=5))
    d('hair_b', lambda q: q.blob(V(-0.29, 0, 0.35), (0.08, 0.1, 0.07), seg=12, rings=7).blob(V(-0.3, 0.12, 0.33), (0.06, 0.05, 0.03), seg=9, rings=6))
    d('plum', lambda q: q.box(V(-0.285, -0.082, 0.405), V(-0.225, 0.082, 0.442), 0.014))
    p, d = thing('night_table', 'wood_b', V(x1 - 0.29, y1 - 0.31, zf + 0.007), (0.165, 0.165), 0.3, lambda q: q.box(V(-0.13, -0.13, 0), V(0.13, 0.13, 0.27), 0.01), fl, turn=0, at=(0, 0, 0.295))
    d('wood', lambda q: q.cyl(V(0, 0, 0.28), 0.16, 0.025, seg=22, bev=0.006))
    d('white', lambda q: q.cyl(V(0.1, 0.1, 0.35), 0.035, 0.1, seg=12))
    d('glow', lambda q: q.cyl(V(-0.1, 0.1, 0.35), 0.055, 0.09, seg=14, r2=0.03))
    # the roof
    ov, oy = 0.1, 0.13
    half = (y1 - y0) / 2
    sl = math.atan2(rise, half)
    zr = ze + rise
    for s, nm in ((-1, 'front'), (1, 'back')):
        n = V(0, s * math.sin(sl), math.cos(sl))
        dn = V(0, s * math.cos(sl), -math.sin(sl))
        top = V(xm, ym, zr + 0.012 / math.cos(sl))
        fr = frame(top, X * (-s if False else 1), dn, X.cross(dn))
        if (fr.to_3x3() @ Z).dot(n) < 0:
            fr = frame(top, -X, dn, (-X).cross(dn))
        L = half / math.cos(sl) + oy
        hw = (x1 - x0) / 2 + ov
        f = Fine()
        f.box(V(-hw, 0.075, 0.0), V(hw, L, 0.07), 0, fr, step=0.25)
        r = part('roof_' + nm, 'tile_b', f)
        q = [Shape(), Shape()]
        surf = lambda u, v: (fr @ V(u, L - v, 0.07), n)  # noqa: B023, E731
        K.slates(q, surf, lambda v: hw, 0.0, L - 0.08, 0.14, 0.125, 0.01, 0.02, (0.6, 0.4), RND, lean=0.012)  # noqa: B023
        deco(r, 'tile', q[0])
        deco(r, 'tile_b', q[1])
        deco(r, 'white', Shape().box(V(-hw - 0.012, 0.08, -0.03), V(-hw + 0.03, L + 0.01, 0.085), 0.006, fr).box(V(hw - 0.03, 0.08, -0.03), V(hw + 0.012, L + 0.01, 0.085), 0.006, fr).tube([fr @ V(-hw, L + 0.02, 0.02), fr @ V(hw, L + 0.02, 0.02)], [0.03, 0.03], seg=7))
        for u, mc in ((-0.45, 0), (0.42, 0.05)) if s < 0 else ((-0.45, 0), (0.45, 0.15)):
            scr(r, fr @ V(u, L * 0.52, 0.095), n, not mc, mc)
    f = Fine()
    f.px.box(V(x0 - 0.1, ym - 0.17, zr - 0.05), V(x1 + 0.1, ym + 0.17, zr + 0.16), 0)
    f.look(lambda q: q.tube([V(x0 - 0.1, ym, zr + 0.05), V(xm, ym, zr + 0.052), V(x1 + 0.1, ym, zr + 0.05)], [0.085] * 3, seg=10))
    r = part('ridge', 'tile', f)
    # a chimney with a night cap, on the ridge
    q = Shape().box(V(x0 + 0.22, ym - 0.13, zr - 0.02), V(x0 + 0.5, ym + 0.13, zr + 0.5), 0.012)
    deco(r, 'brick', q)
    deco(r, 'plinth', Shape().box(V(x0 + 0.19, ym - 0.16, zr + 0.44), V(x0 + 0.53, ym + 0.16, zr + 0.5), 0.012).cyl(V(x0 + 0.36, ym, zr + 0.55), 0.07, 0.14, r2=0.055, seg=14))
    deco(r, 'tile_b', Shape().cyl(V(xm + 0.15, ym, zr + 0.13), 0.09, 0.05, seg=16, bev=0.01))
    scr(r, V(xm + 0.15, ym, zr + 0.161), Z, True)


# ===================================================================== the ship =====================================================================
def ship():
    """It was bringing the new bulbs. Built upright round the origin, bow to -y, and then run aground."""
    before = set(bpy.context.scene.objects)
    L, W = 1.12, 0.39

    def wd(a):                                    # half the width along the ship, a from -1 (bow) to 1
        return W * (max(0.0, 1 - abs(a) ** 2.6) ** 0.75 if a < 0 else (1 - 0.22 * a ** 3))

    def side(s, a, b, d=0.0):
        """b from 0 (keel) to 1 (gunwale)."""
        z = -0.17 + 0.6 * b + 0.17 * max(0, -a) ** 2.5 * b
        w = max(0.012, wd(a) * (0.55 + 0.45 * soft(b * 1.6)) - d)
        return V(s * w, a * L + (0.1 * (1 - b) * max(0, -a)), z)
    for s, nm in ((-1, 'port'), (1, 'starboard')):
        f = Fine()
        f.px.box(V(min(s * 0.05, s * W), -0.62, -0.05), V(max(s * 0.05, s * W), 0.8, 0.42), 0)
        f.px.box(V(min(s * 0.05, s * W * 0.55), -0.95, -0.05), V(max(s * 0.05, s * W * 0.55), -0.61, 0.42), 0)
        rng = (-0.985, 1.0)
        f.look(lambda q: K.shell(q, lambda a, b: side(s, a, b), lambda a, b: side(s, a, b, 0.05), rng, (0.0, 1.0), (22, 7)))  # noqa: B023
        h = part('hull_' + nm, 'hull', f)
        srf = lambda a, b: (side(s, a, b), V(s, 0, 0))  # noqa: B023, E731
        q = Shape()
        K.skin(q, srf, rng, (0.02, 0.36), (22, 3), 0.004)
        decal(deco(h, 'keel', q))
        q = Shape()
        K.skin(q, srf, rng, (0.36, 0.4), (22, 1), 0.005)
        decal(deco(h, 'white', q))
        q = Shape().tube([side(s, a, 1.0) + V(0, 0, 0.01) for a in span(-0.985, 1.0, 20)], [0.022] * 21, seg=6)
        deco(h, 'shipwhite', q)
        deco(h, 'hull', Shape().box(V(min(0, s * W * 0.76), L - 0.05, -0.16), V(max(0, s * W * 0.76), L - 0.01, 0.42), 0.006))
        q = Shape()
        for y in (-0.62,):
            K.torus(q, V(s * (wd(y / L) + 0.0), y, 0.32), 0.035, 0.01, axis=X, seg=12, ring=5)
        deco(h, 'steel', q)
        q = Shape()
        for y in (-0.05, 0.62):
            q.cyl(V(s * (W + 0.02), y, 0.2), 0.035, 0.2, seg=10, bev=0.012)
        deco(h, 'black', q)
        scr(h, V(s * W, -0.28, 0.24), X * s, True)
        scr(h, V(s * W, 0.32, 0.24), X * s, True)
    f = Fine()
    f.px.box(V(-0.33, -0.62, 0.427), V(0.33, 1.05, 0.475), 0)
    f.px.box(V(-0.2, -0.92, 0.427), V(0.2, -0.61, 0.475), 0)
    out_ = [side(1, a, 1.0) for a in span(-0.94, 0.98, 20)]
    f.look(lambda q: q.prism([V(max(0.0, p.x - 0.03), p.y, 0.427) for p in out_] + [V(-max(0.0, p.x - 0.03), p.y, 0.427) for p in reversed(out_)], Z * 0.048))
    dk = part('ship_deck', 'planks', f)
    decal(deco(dk, 'wood_b', K.joints(Shape(), -0.27, 0.27, -0.55, 1.0, 0.475, 0.09, 0.5)))
    scr(dk, V(0.0, -0.8, 0.475), Z, True)
    z = 0.482
    # the wheelhouse
    p, d = thing('wheelhouse', 'shipwhite', V(0, 0.42, z), (0.24, 0.2), 0.56, lambda q: q.box(V(-0.24, -0.2, 0), V(0.24, 0.2, 0.26), 0.012).box(V(-0.28, -0.25, 0.5), V(0.28, 0.24, 0.55), 0.014), dk, at=(0, -0.0, 0.565))
    d('shipwhite', lambda q: [q.box(V(a - 0.015, b - 0.015, 0.25), V(a + 0.015, b + 0.015, 0.51), 0) for a in (-0.22, 0, 0.22) for b in (-0.18, 0.18)])
    d('glow', lambda q: q.box(V(-0.215, -0.175, 0.26), V(0.215, 0.175, 0.5), 0))
    d('wood', lambda q: K.torus(q, V(-0.11, -0.186, 0.38), 0.07, 0.01, axis=Y, seg=18, ring=5).box(V(0.06, -0.21, 0.02), V(0.18, -0.195, 0.24), 0.004))
    d('red', lambda q: q.box(V(-0.285, -0.255, 0.5), V(0.285, 0.245, 0.515), 0.0))
    # the funnel
    p, d = thing('funnel', 'funnel', V(0, 0.83, z), (0.17, 0.17), 0.7, lambda q: q.cyl(V(0, 0, 0.36), 0.15, 0.7, seg=24).box(V(-0.2, -0.17, 0), V(0.2, 0.17, 0.1), 0.012), dk, at=(0, 0, 0.72))
    d('black', lambda q: q.cyl(V(0, 0, 0.66), 0.157, 0.11, seg=24, bev=0.006))
    d('shipwhite', lambda q: q.cyl(V(0, 0, 0.5), 0.155, 0.08, seg=24))
    d('funnel', lambda q: q.tube([V(0.22, 0.05, 0.0), V(0.22, 0.05, 0.24), V(0.22, -0.03, 0.3)], [0.03, 0.03, 0.055], seg=9))
    # the cargo
    p, d = thing('cargo', 'wood', V(0, -0.1, z), (0.24, 0.19), 0.34, lambda q: [q.box(V(-0.23, -0.18, 0.03 + 0.085 * k), V(0.23, 0.18, 0.105 + 0.085 * k), 0.006) for k in range(4)], dk, turn=4)
    d('wood_b', lambda q: [q.box(V(a - 0.022, -0.19, 0), V(a + 0.022, 0.19, 0.372), 0.004) for a in (-0.19, 0.19)] + [q.cyl(V(0, 0, 0.362), 0.14, 0.02, seg=18, bev=0.004)])
    g = at_(V(0, -0.1, z), 4)
    for k in (-1, 1):
        fr = facing(g @ V(k * 0.236, 0, 0.19), g.to_3x3() @ (X * k))
        deco(p, 'paper', Shape().box(V(-0.12, -0.1, 0), V(0.12, 0.11, 0.008), 0, fr))
        decal(deco(p, 'red', bulb_sign(Shape(), fr @ Matrix.Translation(V(0, 0.025, 0.01)), 0.055)))
    fr = facing(g @ V(0, -0.19, 0.19), g.to_3x3() @ -Y)
    deco(p, 'paper', Shape().box(V(-0.12, -0.1, 0), V(0.12, 0.11, 0.008), 0, fr))
    decal(deco(p, 'red', bulb_sign(Shape(), fr @ Matrix.Translation(V(0, 0.025, 0.01)), 0.055)))
    # the skipper has found a candle
    def skipper(p, k):
        deco(p, 'white', Shape().cyl(V(0, 0.0, 0.7) * k, 0.082, 0.05, seg=16, bev=0.012, r2=0.095).tube([V(0.16, -0.17, 0.5) * k, V(0.16, -0.17, 0.62) * k], [0.02, 0.02], seg=8))
        deco(p, 'black', Shape().cyl(V(0, -0.055, 0.678) * k, 0.07, 0.012, seg=14).cyl(V(0, 0, 0.678) * k, 0.084, 0.02, seg=16))
        deco(p, 'glow', Shape().blob(V(0.16, -0.17, 0.655) * k, (0.018, 0.018, 0.036), seg=8, rings=6))
        deco(p, 'hair_b', Shape().blob(V(0, -0.05, 0.575) * k, (0.07, 0.05, 0.05), seg=12, rings=7))
        deco(p, 'brass', Shape().cyl(V(0.16, -0.17, 0.49) * k, 0.045, 0.012, seg=12))
    folk('skipper', 'navy', 'denim', V(0.02, -0.5, z), -12, 0.62, 'hair_b', 'short', ((-0.17, -0.05, 0.4), (0.16, -0.17, 0.47)), skipper)
    anchor(dk, V(0.02, -0.5, z - 0.007), Z)
    # aground
    bpy.context.view_layer.update()
    m = Matrix.Translation(V(1.82, 0.28, WT + 0.03)) @ Matrix.Rotation(-36 * D2R, 4, 'Z') @ Matrix.Rotation(-4 * D2R, 4, 'X') @ Matrix.Rotation(-5 * D2R, 4, 'Y')
    for o in [o for o in bpy.context.scene.objects if o not in before and o.parent is None]:
        o.matrix_world = m @ o.matrix_world
    bpy.context.view_layer.update()
    for a, b in ((-0.19, 0.02), (0.19, 0.02)):
        q = m @ V(a, b, 0)
        anchor(SEA[int(q.y > 0)], V(q.x, q.y, WT), Z)


# ===================================================================== round the tower =====================================================================
def puffin(q_, d, look_up=False):
    d('white', lambda q: q.blob(V(0, -0.045, 0.2), (0.085, 0.075, 0.13), seg=14, rings=9).blob(V(0, -0.07, 0.4), (0.07, 0.055, 0.06), seg=12, rings=8))
    d('beak', lambda q: [q.blob(V(0, -0.16, 0.395), (0.022, 0.07, 0.042), seg=10, rings=7)] + [q.blob(V(k * 0.045, -0.05, 0.015), (0.035, 0.055, 0.015), seg=8, rings=5) for k in (-1, 1)])
    d('red', lambda q: q.blob(V(0, -0.2, 0.39), (0.017, 0.035, 0.03), seg=8, rings=6))
    d('black', lambda q: [q.blob(V(k * 0.045, -0.115, 0.42), (0.01, 0.008, 0.013), seg=6, rings=5) for k in (-1, 1)])


def around():
    # a puffin that has waited years for a sky like this
    body = lambda q: K.blend(q, [(V(0, 0.02, 0.2), (0.11, 0.1, 0.17)), (V(0, -0.01, 0.4), (0.085, 0.085, 0.085))], 0.03) and [q.blob(V(k * 0.11, 0.03, 0.22), (0.025, 0.07, 0.12), seg=8, rings=6) for k in (-1, 1)]  # noqa: E731
    p, d = thing('puffin', 'black', V(-0.6, -2.05, TZ + 0.007), (0.17, 0.17), 0.48, body, TURF['front'], turn=72, at=(0, 0, 0.555))
    puffin(p, d)
    d('plum', lambda q: q.cyl(V(0, 0.0, 0.5), 0.09, 0.05, seg=16, bev=0.01, r2=0.075).cyl(V(0, 0.0, 0.54), 0.055, 0.03, seg=14, bev=0.006))
    c = V(-0.05, -1.95, TZ + 0.007)
    t = V(math.cos(0.25), math.sin(0.25), 0.75).normalized()

    def tripod(q):
        for a in (0.4, 2.5, 4.6):
            q.tube([V(0, 0, 0.42), V(0.2 * math.cos(a), 0.2 * math.sin(a), 0)], [0.018, 0.014], seg=6)
        q.cyl(V(0, 0, 0.42), 0.05, 0.06, seg=12)
    p, d = thing('telescope', 'wood', c, (0.17, 0.17), 0.42, tripod, TURF['front'], at=(0.0, 0.0, 0.62))
    d('brass', lambda q: q.cyl(V(0, 0, 0.5) + t * 0.12, 0.066, 0.42, axis=t, seg=18).cyl(V(0, 0, 0.5) - t * 0.2, 0.04, 0.26, axis=t, seg=14).cyl(V(0, 0, 0.5) + t * 0.33, 0.076, 0.03, axis=t, seg=18).cyl(V(0, 0, 0.59), 0.06, 0.05, seg=14))
    d('screen', lambda q: q.cyl(V(0, 0, 0.5) + t * 0.345, 0.06, 0.008, axis=t, seg=16))
    # a signpost
    p, d = thing('landing_lamp', 'iron', V(0.12, -1.25, TZ + 0.007), (0.165, 0.165), 0.86, lambda q: q.cyl(V(0, 0, 0.03), 0.12, 0.06, seg=16, bev=0.01).cyl(V(0, 0, 0.36), 0.026, 0.66, seg=9).cyl(V(0, 0, 0.88), 0.13, 0.05, seg=16, r2=0.06), TURF['front'], at=(0, 0, 0.91))
    d('glass', lambda q: q.cyl(V(0, 0, 0.77), 0.08, 0.18, seg=14, r2=0.1))
    d('white', lambda q: q.cyl(V(0, 0, 0.73), 0.024, 0.09, seg=9))
    d('glow', lambda q: q.blob(V(0, 0, 0.8), (0.017, 0.017, 0.036), seg=8, rings=6))
    # the sheep count themselves
    c = V(-2.58, 0.05, TZ + 0.007)

    def wool(q):
        K.blend(q, [(V(0, 0.05, 0.19), (0.17, 0.25, 0.17))], 0.04)
        rng = random.Random(4)
        for _ in range(38):
            a, b = rng.uniform(0, 6.28), rng.uniform(-0.1, 1.5)
            q.blob(V(0.16 * math.cos(a) * math.cos(b), 0.05 + 0.24 * math.sin(a) * math.cos(b), 0.17 + 0.16 * math.sin(b)), (0.066,) * 3, seg=6, rings=4)
    for (x, y, tn, mc) in ((-2.55, 0.05, -25, 0), (-2.55, 1.75, 40, 0)):
        p, d = thing('sheep', 'sheep', V(x, y, TZ + 0.007), (0.19, 0.27), 0.37, wool, TURF['left' if y < YB else 'back'], turn=tn, mc=mc, at=(0, 0.06, 0.4))
        d('black', lambda q: K.blend(q, [(V(0, -0.26, 0.19), (0.075, 0.11, 0.075))], 0.025) and [q.blob(V(k * 0.09, -0.2, 0.23), (0.05, 0.022, 0.025), seg=8, rings=5) for k in (-1, 1)])
        d('white', lambda q: [K.torus(q, V(k * 0.04, -0.335, 0.215), 0.02, 0.005, axis=V(0, 1, 0.2), seg=10, ring=4, a0=190, a1=350) for k in (-1, 1)], True)
        d('red', lambda q: q.tube([V(0, -0.19, 0.27), V(0.02, -0.14, 0.38), V(0.1, -0.13, 0.43), V(0.17, -0.15, 0.36)], [0.075, 0.05, 0.03, 0.012], seg=10))
        d('white', lambda q: q.blob(V(0.18, -0.15, 0.34), (0.026,) * 3, seg=8, rings=6))
        d('sheep', lambda q: q.cyl(V(0, 0.06, 0.365), 0.13, 0.06, seg=16, bev=0.02))
    # the bottle bank, for bulbs
    c = V(-1.75, 2.16, TZ + 0.007)
    p, d = thing('bulb_bank', 'green', c, (0.24, 0.2), 0.62, lambda q: K.turned(q, [(0.19, 0.0), (0.22, 0.04), (0.23, 0.36), (0.2, 0.5), (0.13, 0.58), (0.03, 0.6)], seg=26), TURF['back'], turn=170, at=(0, 0, 0.615))
    d('black', lambda q: q.cyl(V(0, -0.19, 0.46), 0.075, 0.09, axis=V(0, -1, 0.35), seg=16))
    g = at_(c, 170) @ facing(V(0, -0.232, 0.24), -Y)
    decal(deco(p, 'white', bulb_sign(Shape(), g, 0.075)))
    d('bulb', lambda q: [q.blob(V(0.3 + 0.09 * k, 0.02 - 0.1 * k, 0.06), (0.05, 0.05, 0.055), seg=10, rings=7) for k in range(2)] + [q.blob(V(-0.29, -0.03, 0.055), (0.05, 0.05, 0.055), seg=10, rings=7)])
    d('brass', lambda q: [q.cyl(V(0.3 + 0.09 * k + 0.055, 0.02 - 0.1 * k, 0.045), 0.024, 0.05, axis=X, seg=8) for k in range(2)] + [q.cyl(V(-0.345, -0.03, 0.045), 0.024, 0.05, axis=X, seg=8)])
    # a gull asleep on a post, and the cable that goes the wrong way
    p, d = thing('gull', 'wood_b', V(-0.55, 2.2, TZ + 0.007), (0.165, 0.165), 0.62, lambda q: q.cyl(V(0, 0, 0.17), 0.08, 0.34, seg=12, bev=0.012), TURF['back'], turn=140, at=(0, 0.03, 0.63))
    d('white', lambda q: K.blend(q, [(V(0, 0.02, 0.45), (0.11, 0.18, 0.11)), (V(0, -0.09, 0.56), (0.07, 0.07, 0.065))], 0.03))
    d('steel', lambda q: [q.blob(V(k * 0.085, 0.07, 0.49), (0.05, 0.19, 0.08), seg=12, rings=8) for k in (-1, 1)] + [q.cyl(V(0, 0.03, 0.59), 0.07, 0.06, seg=14, bev=0.015)])
    d('beak', lambda q: q.cyl(V(0, -0.17, 0.545), 0.022, 0.08, axis=-Y, r2=0.006, seg=8))
    d('black', lambda q: [q.box(V(k * 0.045 - 0.014, -0.15, 0.575), V(k * 0.045 + 0.014, -0.13, 0.58), 0) for k in (-1, 1)])
    cx = XS - G - CAVES['back'][0] - 0.95
    q = Shape().tube(*K.flowing([P(84, 1.1, TZ + 0.16), P(82, 1.3, TZ + 0.05), V(cx + 0.3, 2.1, TZ + 0.035), V(cx, 2.4, TZ + 0.035), V(cx, GY1 + 0.02, TZ + 0.0), V(cx, GY1 + 0.035, K1 - 0.06)], 0.036), seg=8)
    deco(TURF['back'], 'black', q)
    deco(ROCK['back'][0], 'black', Shape().tube(*K.flowing([V(cx, GY1 + 0.035, K1 - 0.05), V(cx, GY1 + 0.03, 1.66), V(cx, GY1 - 0.05, 1.54), V(cx, GY1 - 0.3, 1.5)], 0.036), seg=8))


bedrock()
rocks()
turfs()
seabed()
sea()
smugglers()
bats()
mouse_home()
applicants()
rooms(tower(plinth()))
gallery()
lamp_room()
house()
ship()
around()
B.join()
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, edge=0.12, grime=0.08, base=0.96, grain={'wood': ((9, 9, 1.5), 0.12), 'planks': ((14, 3, 3), 0.1)})
B.save(ROOT, 'lighthouse')
