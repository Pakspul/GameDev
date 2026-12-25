"""The tortoise for Unscrew. It takes the place of the old turtle that was built in code (genTurtle): the tortoise and the hare, the rematch.

The tortoise has just walked through the finish, number 1 on its side and the ribbon round its neck. The hare is fast asleep again, in a deck
chair with number 2, and wonders where its alarm clock has gone: on the little table beside it is only a note with a clock and a question mark.
The clock is in the tortoise's shell. That is a home, with a stove, a reading chair, a hundred and fifty years of diaries and two dormice
to let to, and on the table ticks a clock with two long ears on its label.

A sloth keeps the time, a hedgehog takes the picture, a snail comes third and another one rode along on the shell. Under the ground a mole
takes the bets, two others are digging a short cut, the worms have a race of their own, and the hare's family is asleep as well.

Nothing is static: the turf and the soil come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/turtle.blend and exports games/unscrew/real/turtle.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/turtle.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, outwards, or down where nothing below waits for it:
  * the shell comes apart from the outside: snail > scutes > ribs > the furniture > the floor;
  * the legs, the tail and the neck point outwards; the plates of its belly point down, and wait until the turf under them is gone;
  * what stands on the turf points up or outwards and holds the turf down; the turf holds the soil down;
  * whoever is in a burrow points out of its mouth, never up.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, frame, bx, decal, place, at_, facing, soft, span, loft  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1865)
PI = math.pi
D2R = PI / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'scute': ('#6d4a2f', 0.5), 'star': ('#f2cf63', 0.55), 'rim': ('#7d5836', 0.55), 'hide': ('#a7a565', 0.8), 'hide_b': ('#84864c', 0.85), 'hide_c': ('#c9c78a', 0.8), 'claw': ('#4c4030', 0.6), 'plate': ('#e3c98a', 0.65), 'plate_b': ('#c2a262', 0.7), 'bone': ('#f0e6cf', 0.75),
    'ribbon': ('#e2433b', 0.65), 'bib': ('#fdfbf4', 0.8), 'ink': ('#2a2f3a', 0.7), 'banner': ('#e2433b', 0.7), 'post': ('#fbf7ec', 0.6), 'gold': ('#f2bd3e', 0.3, 0.6), 'steel': ('#b9c0c6', 0.35, 0.55), 'iron': ('#474c55', 0.5, 0.4), 'white': ('#fcfaf4', 0.6), 'black': ('#24262b', 0.6), 'red': ('#d8433a', 0.65), 'glass': ('#d5ecf0', 0.05, 0.1, 0, 0.3), 'fire': ('#ffa63a', 0.5, 0, 1.0), 'lamp': ('#ffe9a8', 0.4, 0, 0.9), 'drop': ('#8fd4f0', 0.1, 0, 0, 0.7),
    'turf': ('#7db554', 0.95), 'turf_b': ('#9bcb69', 0.95), 'track': ('#d9a267', 0.95), 'chalk': ('#fbf8ee', 0.9), 'soil': ('#8a5f3f', 0.95), 'soil_b': ('#754e33', 0.95), 'soil_c': ('#a3764f', 0.95), 'rock': ('#9d968c', 0.95), 'rock_b': ('#bbb3a6', 0.95), 'petal': ('#ffffff', 0.8), 'petal_b': ('#f6b7d2', 0.8), 'yolk': ('#f7c843', 0.8), 'lettuce': ('#8ecb4f', 0.85), 'lettuce_b': ('#c9e88a', 0.85), 'stalk': ('#f2eadb', 0.85), 'cap': ('#e0483e', 0.5),
    'wood': ('#c08f59', 0.8), 'wood_b': ('#8f6540', 0.85), 'cloth': ('#4f94c9', 0.9), 'cloth_b': ('#f3e7cd', 0.9), 'plush': ('#c25a7c', 0.9), 'green': ('#4f9a62', 0.85), 'paper': ('#f8f0da', 0.85), 'book': ('#b0503c', 0.8), 'book_b': ('#3f7a8c', 0.8), 'book_c': ('#d9a441', 0.8),
    'board': ('#2f4a44', 0.9), 'hare': ('#c79a6b', 0.95), 'hare_b': ('#f3e6cf', 0.95), 'ear': ('#efaeb0', 0.85), 'mole': ('#5c5560', 0.95), 'mole_b': ('#f0a8a4', 0.7), 'mouse': ('#b5a89c', 0.95), 'dormouse': ('#dba260', 0.95), 'spine': ('#7a5f48', 0.9), 'sloth': ('#a89478', 0.95), 'sloth_b': ('#e9dcc2', 0.95), 'snail': ('#e6c69a', 0.6), 'snail_b': ('#d97f4a', 0.5), 'snail_c': ('#8a5ab0', 0.5), 'worm': ('#ea9a90', 0.6), 'bug': ('#e2392f', 0.4), 'frog': ('#6fbf58', 0.5),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def thing(*a, **k):
    k.setdefault('gap', 0.007)
    return K.thing(B, *a, **k)


def den(*a, **k):
    return K.den(B, *a, **k)


# ===================================================================== the plan =====================================================================
# -y is the front; the tortoise walks to the right (+x), so the camera sees its right side.
GX0, GX1, GY0, GY1 = -3.35, 3.35, -2.4, 2.3
SX, SY = 0.0, -0.05                             # where the four blocks of soil meet
S0, S1, U0, TZ = 0.2, 1.42, 1.427, 1.55         # soil, turf
CX, CY = -0.62, 0.12                            # the middle of the shell
ZF = 2.52                                       # the floor in it
ZB, SA, SB, SH = 2.56, 1.72, 1.38, 1.72         # the dome: its foot, its half length and width, its height
TH = 0.11                                       # how thick the scutes are
G = 0.004
SOIL, TURF = {}, {}


def turf_at(x, y):
    return TURF[int(x > SX), int(y > SY)]


def stand(name, m, x, y, half, h, look, **k):
    """Something on the turf."""
    return thing(name, m, V(x, y, TZ + 0.007), half, h, look, turf_at(x, y), **k)


# ===================================================================== the ground =====================================================================
# burrows: where along the face (from its left as you look at it), and how high
BETS, MOLES, HARES, WORMS = (0.3, 3.05, 0.44, 1.16), (0.3, 3.05, 0.44, 1.16), (0.35, 3.0, 0.44, 1.14), (0.33, 2.02, 0.48, 1.12)


def ground():
    for i, (x0, x1) in enumerate(((GX0, SX - G), (SX + G, GX1))):
        for j, (y0, y1) in enumerate(((GY0, SY - G), (SY + G, GY1))):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            yo, xo = (y0, y1)[j], (x0, x1)[i]
            hole, side = {(0, 0): (BETS, 0), (1, 0): (MOLES, 0), (0, 1): (HARES, 2), (1, 1): (WORMS, 1)}[i, j]
            f = Fine()
            bw = K.hollow(f, out, side, S0, S1, *hole, 0.78, step=0.05 if side == 1 else 0.055, even=True)
            s = part('soil', 'soil', f)
            SOIL[i, j] = s, bw
            u0, u1, v0, v1 = hole
            faces = [(V(x0, yo, 0), X, x1 - x0, Y * sy, side in (0, 2)), (V(xo, y0, 0), Y, y1 - y0, X * sx, side == 1)]
            if j:
                faces[0] = (V(x1, yo, 0), -X, x1 - x0, Y, side == 2)
            for o, ex, ln, n, open_ in faces:
                skip = (lambda u, z: u0 - 0.12 < u < u1 + 0.12 and v0 - 0.1 < z < v1 + 0.1) if open_ else None  # noqa: B023
                K.soil_face(B, s, o, ex, ln, n, S0, S1, RND, skip)
                if open_:
                    scr(s, o + ex * 0.27 + Z * 1.24, n, True) if ln > 3 else scr(s, o + ex * 0.2 + Z * 0.31, n, True)
                    scr(s, o + ex * (ln - (0.27 if ln > 3 else 0.2)) + Z * (1.24 if ln > 3 else 0.31), n, min_cx=0.15)
                else:
                    scr(s, o + ex * ln * 0.3 + Z * 0.55, n, True)
                    scr(s, o + ex * ln * 0.75 + Z * 1.05, n, min_cx=0.2)
                    scr(s, o + ex * ln * 0.18 + Z * 1.12, n, min_cx=0.35)
                    scr(s, o + ex * ln * 0.82 + Z * 0.48, n, min_cx=0.5)
            for a, b, mc in ((xm + 0.8, ym + 0.55, 0), (xm - 0.8, ym - 0.5, 0), (xm + 0.75, ym - 0.6, 0.5), (xm - 0.75, ym + 0.6, 0.35), (xm, ym, 0.6)):
                scr(s, V(a, b, S0), -Z, not mc, mc)
            anchor(s, V(xm + sx * 0.7, ym + sy * 0.45, S1), Z)
            anchor(s, V(xm - sx * 0.7, ym + (0.4 if (i, j) == (0, 1) else 0.2 if (i, j) == (1, 0) else -sy * 0.45), S1), Z, 0.2)   # not under the plates of its belly, which wait for the soil
            # the turf, a little ragged along its lower edge
            f = Fine()
            f.px.box(V(x0, y0, U0), V(x1, y1, TZ), 0)
            f.look(lambda q: K.shell(q, lambda u, v: V(u, v, TZ), lambda u, v: V(u, v, U0 - 0.012), (x0, x1), (y0, y1), (16, 11)))  # noqa: B023
            t = part('turf', 'turf', f, bev=0.02)
            TURF[i, j] = t
            fr = Shape()
            for o, ex, ln, n in ((V(x0, yo, 0), X, x1 - x0, Y * sy), (V(xo, y0, 0), Y, y1 - y0, X * sx)):
                k = 0.0
                while k < ln - 0.04:
                    w, h = RND.uniform(0.05, 0.1), RND.uniform(0.04, 0.12)
                    w = min(w, ln - k)
                    fr.bm.faces.new([fr.bm.verts.new(o + ex * (k + a) + n * 0.006 + Z * z) for a, z in ((0, U0 + 0.02), (w / 2, U0 - h), (w, U0 + 0.02))])
                    k += w * 0.8
            decal(deco(t, 'turf_b', fr))
    # the track, with its lines and the finish
    for (i, j), t in TURF.items():
        x0, x1 = (GX0 + 0.02, SX - G) if i == 0 else (SX + G, GX1 - 0.02)
        y0, y1 = (max(-1.42, GY0), SY - G) if j == 0 else (SY + G, 1.62)
        q = Shape()
        K.skin(q, lambda u, v: (V(u, v, TZ), Z), (x0, x1), (y0, y1), (12, 6), 0.003)  # noqa: B023
        decal(deco(t, 'track', q))
        q = Shape()
        yy = -1.42 if j == 0 else 1.62
        K.skin(q, lambda u, v: (V(u, yy + v + 0.008 * math.sin(u * 7), TZ), Z), (x0, x1), (-0.035, 0.035), (20, 1), 0.006)  # noqa: B023
        decal(deco(t, 'chalk', q))
        if i:
            a, b = Shape(), Shape()
            n = 16
            for r in range(3):
                for k in range(n):
                    ya, yb = -1.38 + 2.96 * k / n, -1.38 + 2.96 * (k + 1) / n
                    if (yb <= SY) != (j == 0) and not (ya < SY < yb):
                        continue
                    ya, yb = (ya, min(yb, SY - G)) if j == 0 else (max(ya, SY + G), yb)
                    if yb - ya > 0.01:
                        K.skin((a, b)[(r + k) % 2], lambda u, v: (V(u, v, TZ), Z), (FX - 0.21 + 0.14 * r, FX - 0.07 + 0.14 * r), (ya, yb), (1, 1), 0.007)
            decal(deco(t, 'chalk', a))
            decal(deco(t, 'ink', b))
        # grass and daisies beside it
        sp = [V(RND.uniform(x0 + 0.05, x1 - 0.05), RND.choice((RND.uniform(GY0 + 0.05, -1.5), RND.uniform(1.72, GY1 - 0.05))), TZ) for _ in range(120)]
        sp = [p for p in sp if (p.y < SY) == (j == 0)]
        decal(deco(t, 'turf_b', K.tufts(Shape(), sp[:26], RND)))
        w, ylw, pk = Shape(), Shape(), Shape()
        for k, p in enumerate(sp[26:40]):
            h = RND.uniform(0.04, 0.1)
            for m in range(7):
                e = V(math.cos(m * 0.9), math.sin(m * 0.9), 0)
                K.leaf((w, w, pk)[k % 3], p + Z * h + e * 0.026, e * 0.02, V(-e.y, e.x, 0) * 0.011)
            ylw.blob(p + Z * (h + 0.003), (0.013, 0.013, 0.008), seg=6, rings=4)
        for m, q in (('petal', w), ('yolk', ylw), ('petal_b', pk)):
            if q.bm.faces:
                decal(deco(t, m, q))
    scr(TURF[0, 0], V(-1.62, -2.18, TZ), Z, True)
    scr(TURF[1, 0], V(1.35, -1.75, TZ), Z, True)
    scr(TURF[0, 1], V(-1.35, 1.98, TZ), Z, True)
    scr(TURF[1, 1], V(0.95, 1.95, TZ), Z, True)
    for k, x, y, mc in (((0, 0), -2.95, -1.12, 0.3), ((0, 1), -0.45, 1.98, 0.25), ((1, 0), 2.45, -1.1, 0.2), ((1, 0), 3.0, -0.35, 0.55), ((1, 1), 2.3, 0.95, 0.3), ((1, 1), 3.1, 0.45, 0.5)):
        scr(TURF[k], V(x, y, TZ + 0.003), Z, min_cx=mc)


FX = 1.72                                       # the finish


# ===================================================================== the shell =====================================================================
def S(p, d=0.0):
    """The dome. p is a place on its map, a disc with the top in the middle and the rim at 1; d is how far it stands off. -> (point, normal)"""
    def at(x, y):
        r = min(1.0, math.hypot(x, y))
        a = math.atan2(y, x)
        t = r * 1.45
        s = math.sin(t) ** 0.88 if r > 1e-6 else 0.0
        fl = 0.17 * max(0.0, (r - 0.84) / 0.16) ** 2
        return V(CX + (SA * s + fl) * math.cos(a), CY + (SB * s + fl) * math.sin(a), ZB + SH * max(0.0, math.cos(t)) ** 0.94)
    x, y = p[0], p[1]
    e = 0.012
    o = at(x, y)
    if x * x + y * y > (1 - 2 * e) ** 2:
        x, y = x * (1 - 2 * e), y * (1 - 2 * e)
    n = (at(x + e, y) - at(x - e, y)).cross(at(x, y + e) - at(x, y - e)).normalized()
    if n.z < -0.2:
        n = -n
    return o + n * d, n


def pol(r, a):
    return Vector((r * math.cos(a * D2R), r * math.sin(a * D2R)))


def arc(r, a0, a1, n):
    return [pol(r, a0 + (a1 - a0) * k / n) for k in range(n + 1)]


def scutes():
    """The scutes' outlines on the map: five along the back, four on each flank, twelve round the rim."""
    m, i, o = 0.77, 0.2, 0.28                     # the rim's inner edge; the back's scutes, narrow and wide
    e = pol(m, 17)
    P2 = lambda x, y: Vector((x, y))  # noqa: E731
    out = {'back': [], 'flank': [], 'edge': []}
    out['back'].append(arc(m, -17, 17, 4) + [P2(0.46, i), P2(0.46, -i)])
    for a in (0.46, 0.155, -0.155):
        b = a - 0.305
        c = (a + b) / 2
        out['back'].append([P2(a, -i), P2(a, i), P2(c, o), P2(b, i), P2(b, -i), P2(c, -o)])
    out['back'].append(arc(m, 163, 197, 4) + [P2(-0.46, -i), P2(-0.46, i)])
    rim = (17, 58, 90, 122, 163)
    inner = [[e, P2(0.46, i), P2(0.3075, o)], [P2(0.3075, o), P2(0.155, i), P2(0.0, o)], [P2(0.0, o), P2(-0.155, i), P2(-0.3075, o)], [P2(-0.3075, o), P2(-0.46, i), P2(-e.x, e.y)]]
    for k in range(4):
        poly = arc(m, rim[k], rim[k + 1], 5) + list(reversed(inner[k]))
        if (poly[-1] - poly[0]).length < 1e-4:
            poly.pop()
        if (poly[5] - poly[6]).length < 1e-4:
            poly.pop(6)
        out['flank'].append(poly)
        out['flank'].append([Vector((p.x, -p.y)) for p in reversed(poly)])
    ed = (-18, 18, 48, 76, 104, 134, 162, 198, 226, 256, 284, 312, 342)
    for a0, a1 in zip(ed, ed[1:]):
        lo = 0.9 if a0 == -18 else 1.0
        out['edge'].append(arc(lo, a0, a1, 6) + arc(m, a1, a0, 6))
    return out


def scute(name, m, poly, step=0.13, screws=None, mid=None, levels=((1.0, 0.0), (0.955, 0.045), (0.8, 0.048), (0.77, 0.066), (0.6, 0.068), (0.57, 0.086), (0.4, 0.088), (0.37, 0.104), (0.2, 0.106)), rays=8, rim=False):
    """One horn plate: a closed slab with the rings it grew by, and the rays of a star."""
    pts = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        n = max(1, math.ceil((S(q)[0] - S(p)[0]).length / step))
        pts += [p + (q - p) * i / n for i in range(n)]
    c = mid or sum(pts, Vector((0, 0))) / len(pts)
    # a joint of the same width everywhere, whatever the map does
    w = sum((S(p)[0] - S(c)[0]).length for p in pts) / len(pts)
    pts = [p + (c - p) * min(0.2, 0.012 / max(0.05, (S(p)[0] - S(c)[0]).length)) for p in pts]

    def slab(bm, ps, lv, th):
        top = [[bm.verts.new(S(c + (p - c) * k, d)[0]) for p in ps] for k, d in lv]
        bot = [[bm.verts.new(S(c + (p - c) * k, -th)[0]) for p in ps] for k in (1.0, 0.5)]
        ct, cb = bm.verts.new(S(c, lv[-1][1])[0]), bm.verts.new(S(c, -th)[0])
        j = len(ps)
        for rows, mid, flip in ((top, ct, False), (bot, cb, True)):
            for a, b in zip(rows, rows[1:]):
                for i in range(j):
                    q = (a[i], a[(i + 1) % j], b[(i + 1) % j], b[i])
                    bm.faces.new(tuple(reversed(q)) if flip else q).smooth = True
            for i in range(j):
                q = (rows[-1][i], rows[-1][(i + 1) % j], mid)
                bm.faces.new(tuple(reversed(q)) if flip else q).smooth = True
        for i in range(j):
            bm.faces.new((bot[0][i], bot[0][(i + 1) % j], top[0][(i + 1) % j], top[0][i]))
    f = Fine()
    slab(f.bm, pts, levels, TH)
    slab(f.px.bm, pts[::2] if len(pts) > 15 else pts, ((1.0, 0.02), (0.6, 0.068), (0.25, 0.1)), TH)
    p = part(name, m, f)
    q = Shape()                                     # the star
    lv = list(levels)
    j = len(pts)
    a0 = (0.5 if rim else 0.0)
    for r in range(rays):
        i = int(round((r + a0) * j / rays)) % j
        t = pts[i]
        d = (pts[(i + 1) % j] - pts[i - 1]).normalized() * 0.02
        prev = None
        for k, h in lv[1:] + [(0.1, lv[-1][1])]:
            e = d * (0.45 + 1.3 * k)
            o = c + (t - c) * k
            row = [q.bm.verts.new(S(o + e * s, h + 0.007)[0]) for s in (-1, 1)]
            if prev:
                fc = q.bm.faces.new((prev[0], prev[1], row[1], row[0]))
                fc.normal_update()
                fc.smooth = True
                if fc.normal.dot(S(c)[1]) < -0.3:
                    fc.normal_flip()
            prev = row
    decal(deco(p, 'star', q))
    q = Shape()
    o, n = S(c, lv[-1][1])
    fr = Matrix.Translation(o) @ K.frame_at(o, n).to_3x3().to_4x4()
    q.cyl(o + n * 0.004, 0.062, 0.02, axis=n, seg=14, bev=0.004)
    deco(p, 'star', q)
    for k, (u, h, mc) in enumerate(screws if screws is not None else ((c, 0.115, 0),)):
        o, n = S(u, h)
        scr(p, o, n, not mc, mc)
    return p, c, fr


def shell():
    sc = scutes()
    tops = []
    for k, poly in enumerate(sc['back']):
        p, c, _ = scute('scute_back', 'scute', poly, screws=() if k == 2 else None, mid=Vector((0.572, -0.05)) if k == 0 else None)
        tops.append((p, c))
    for poly in sc['flank']:
        scute('scute_flank', 'scute', poly)
    for k, poly in enumerate(sc['edge']):
        scute('scute_edge', 'rim', poly, rays=5, rim=True, mid=pol(0.835, 10) if k == 0 else None, levels=((1.0, 0.0), (0.93, 0.04), (0.72, 0.044), (0.68, 0.062), (0.42, 0.064), (0.38, 0.08)))
    # the ribs, which hold it up
    for i, x in enumerate((0.31, 0.0, -0.31)):
        pts = [S((x, y), -TH - 0.062)[0] for y in span(-0.9 if x == 0 else -0.84, 0.9 if x == 0 else 0.84, 16)]
        f = Fine()
        for a, b in zip(pts[::4], pts[4::4]):
            bar(f.px, a, b, 0.05, 0.05, side=X)
        o, n = S((x, 0.0), -TH - 0.007)
        f.px.cyl(o - n * 0.03, 0.15, 0.06, axis=n, seg=12)
        f.look(lambda q: q.tube(pts, [0.03 + 0.022 * math.sin(PI * k / 16) for k in range(17)], seg=8).cyl(o - n * 0.03, 0.15, 0.06, axis=n, seg=20, bev=0.012))  # noqa: B023
        p = part('rib', 'bone', f)
        scr(p, o, n, True)
    # somebody who rode along
    p, c = tops[2]
    o, n = S(c, 0.1)
    anchor(p, o, n)
    snail('stowaway', o + Z * 0.007, None, -25, 'snail_c', 'flag', 1.0)


def snail(name, c, host, turn, m, extra, k=1.0):
    s, d = thing(name, m, c, (0.17 * k, 0.2 * k), 0.5 * k, lambda q: [K.torus(q, V(0, 0.05, 0.27) * k, 0.1 * k, 0.095 * k, axis=X, seg=20, ring=10), q.blob(V(0, 0.05, 0.27) * k, (0.12 * k, 0.12 * k, 0.12 * k), seg=14, rings=9)], host, turn=turn, at=(0, 0.05 * k, 0.468 * k))
    d('snail', lambda q: K.blend(q, [(V(0, 0.03, 0.05) * k, (0.09 * k, 0.32 * k, 0.055 * k)), (V(0, -0.24, 0.1) * k, (0.075 * k, 0.09 * k, 0.09 * k)), (V(0, -0.27, 0.2) * k, (0.065 * k, 0.07 * k, 0.07 * k))], 0.03 * k) and [q.tube([V(s_ * 0.03, -0.29, 0.24) * k, V(s_ * 0.05, -0.32, 0.37) * k], [0.014 * k, 0.01 * k], seg=6) for s_ in (-1, 1)])
    d('white', lambda q: [q.blob(V(s_ * 0.05, -0.325, 0.385) * k, (0.032 * k,) * 3, seg=9, rings=7) for s_ in (-1, 1)])
    d('black', lambda q: [q.blob(V(s_ * 0.052, -0.35, 0.388) * k, (0.015 * k,) * 3, seg=7, rings=5) for s_ in (-1, 1)])
    d('star', lambda q: [K.torus(q, V(s_ * 0.1, 0.05, 0.27) * k, r * k, 0.012 * k, axis=X, seg=18, ring=5) for s_ in (-1, 1) for r in (0.06, 0.11)] + [q.cyl(V(0, 0.05, 0.455) * k, 0.07 * k, 0.03 * k, seg=14, bev=0.005)])
    if extra == 'flag':
        d('wood', lambda q: q.tube([V(0.0, 0.2, 0.3), V(0.0, 0.3, 0.98)], [0.012, 0.01], seg=6))
        d('ribbon', lambda q: K.sheet(q, [[V(0.03 * math.sin(u * 5), 0.31 + 0.36 * u + 0.0 * w, 0.95 - 0.2 * w + 0.03 * math.sin(u * 6)) for w in (0, 0.5, 1)] for u in span(0, 1, 8)], 0.01))
    if extra == 'three':
        d('bib', lambda q: [q.box(V(s_ * 0.19 - 0.008, -0.08, 0.14), V(s_ * 0.19 + 0.008, 0.18, 0.4), 0.004) for s_ in (-1, 1)])
        for s_ in (-1, 1):
            K.text(B, s, 'ink', '3', at_(c, turn) @ facing(V(s_ * 0.198, 0.05, 0.27), X * s_), 0.17, 0.006, 0.006)
        d('ribbon', lambda q: K.torus(q, V(0, -0.27, 0.27), 0.07, 0.012, seg=16, ring=5))
        d('drop', lambda q: [q.blob(V(s_ * 0.11, -0.3, 0.32 + 0.03 * s_), (0.016, 0.016, 0.026), seg=7, rings=5) for s_ in (-1, 1)])
    return s


def home():
    """It has always said that slow and steady wins the race."""
    f = Fine()
    n = 40
    el = lambda k, w=0.0: [V(CX + (SA * k + w) * math.cos(2 * PI * i / n), CY + (SB * k + w) * math.sin(2 * PI * i / n), 0) for i in range(n)]  # noqa: E731
    f.px.prism([p + Z * (ZF - 0.13) for p in el(0.86)[::2]], Z * 0.13)
    f.look(lambda q: q.prism([p + Z * (ZF - 0.13) for p in el(0.86)], Z * 0.13))
    fl = part('home_floor', 'wood', f, bev=0.015, seg=1)
    decal(deco(fl, 'wood_b', K.joints(Shape(), CX - 1.05, CX + 1.05, CY - 0.82, CY + 0.82, ZF, 0.8, 0.11, bond=True)))
    decal(deco(fl, 'plush', Shape().cyl(V(CX + 0.3, CY - 0.1, ZF + 0.006), 0.5, 0.012, seg=30)))
    decal(deco(fl, 'cloth_b', K.torus(Shape(), V(CX + 0.3, CY - 0.1, ZF + 0.012), 0.42, 0.01, seg=30, ring=4)))
    z = ZF + 0.007
    # the reading chair
    p, d = thing('reading_chair', 'green', V(CX + 0.72, CY - 0.38, z), (0.25, 0.23), 0.62, lambda q: q.box(V(-0.22, -0.18, 0.05), V(0.22, 0.2, 0.25), 0.05).box(V(-0.21, 0.1, 0.2), V(0.21, 0.24, 0.62), 0.07).box(V(-0.27, -0.2, 0.06), V(-0.16, 0.18, 0.36), 0.045).box(V(0.16, -0.2, 0.06), V(0.27, 0.18, 0.36), 0.045), fl, turn=-24, at=(0, 0.17, 0.63))
    d('cloth_b', lambda q: q.box(V(-0.15, 0.08, 0.6), V(0.15, 0.255, 0.627), 0.01))
    d('book_b', lambda q: q.box(V(-0.12, -0.12, 0.255), V(0.1, 0.04, 0.285), 0.006))
    d('red', lambda q: [q.blob(V(a, -0.32, 0.03), (0.045, 0.085, 0.03), seg=9, rings=6) for a in (-0.06, 0.07)])
    # the stove
    p, d = thing('stove', 'iron', V(CX + 0.72, CY + 0.42, z), (0.2, 0.18), 0.55, lambda q: q.cyl(V(0, 0, 0.27), 0.17, 0.42, seg=20, bev=0.02).cyl(V(0, 0, 0.49), 0.19, 0.03, seg=20, bev=0.008).cyl(V(0.1, 0.06, 0.66), 0.04, 0.34, seg=10), fl, turn=-60, at=(-0.03, -0.02, 0.64))
    d('fire', lambda q: q.box(V(-0.08, -0.178, 0.17), V(0.08, -0.16, 0.32), 0.01))
    d('red', lambda q: q.blob(V(-0.03, -0.02, 0.56), (0.1, 0.1, 0.075), seg=14, rings=9).cyl(V(-0.03, -0.02, 0.62), 0.075, 0.035, seg=16, bev=0.006).tube([V(-0.1, -0.04, 0.56), V(-0.2, -0.06, 0.63)], [0.025, 0.014], seg=7))
    # a hundred and fifty years of diaries
    def case_(q):
        for a in (-0.29, 0.27):
            q.box(V(a, -0.1, 0), V(a + 0.02, 0.1, 0.86), 0.003)
        for h in (0.02, 0.23, 0.44, 0.65, 0.84):
            q.box(V(-0.28, -0.1, h), V(0.28, 0.1, h + 0.02), 0.003)
        q.box(V(-0.28, 0.085, 0.02), V(0.28, 0.1, 0.85), 0)
    p, d = thing('diaries', 'wood_b', V(CX - 0.05, CY + 0.76, z), (0.29, 0.17), 0.86, case_, fl, turn=0, at=(0, 0, 0.867))
    qs = {m: Shape() for m in ('book', 'book_b', 'book_c', 'paper')}
    for h in (0.04, 0.25, 0.46, 0.67):
        a = -0.265
        while a < 0.24:
            w, t = RND.uniform(0.02, 0.036), RND.uniform(0.12, 0.165)
            RND.choice(list(qs.values())).box(V(a, -0.075, h), V(a + w - 0.003, 0.06, h + t), 0.003)
            a += w
    g = at_(V(CX - 0.05, CY + 0.76, z), 0)
    for m, q in qs.items():
        deco(p, m, place(q, g))
    # two lodgers
    p, d = thing('lodgers', 'wood', V(CX - 0.9, CY + 0.3, z), (0.27, 0.4), 0.4, lambda q: q.box(V(-0.27, -0.4, 0.06), V(0.27, 0.4, 0.16), 0.012).box(V(-0.28, 0.38, 0), V(0.28, 0.43, 0.44), 0.02).box(V(-0.28, -0.43, 0), V(0.28, -0.38, 0.26), 0.02), fl, turn=8, at=(0, -0.08, 0.4))
    d('white', lambda q: q.box(V(-0.25, -0.37, 0.15), V(0.25, 0.37, 0.22), 0.025).box(V(-0.22, 0.14, 0.21), V(0.22, 0.35, 0.28), 0.03))
    d('cloth', lambda q: K.blend(q, [(V(-0.1, -0.08, 0.26), (0.15, 0.28, 0.11)), (V(0.11, -0.08, 0.26), (0.14, 0.28, 0.1))], 0.035) and q.cyl(V(0, -0.08, 0.355), 0.155, 0.06, seg=20, bev=0.02))
    d('dormouse', lambda q: [q.blob(V(s_ * 0.11, 0.23, 0.32), (0.075, 0.08, 0.065), seg=12, rings=8) for s_ in (-1, 1)] + [q.blob(V(s_ * 0.11 + t * 0.055, 0.27, 0.375), (0.034, 0.014, 0.034), seg=9, rings=6) for s_ in (-1, 1) for t in (-1, 1)])
    d('ear', lambda q: [q.blob(V(s_ * 0.11, 0.15, 0.33), (0.016,) * 3, seg=6, rings=5) for s_ in (-1, 1)])
    d('red', lambda q: q.cyl(V(0.11, 0.29, 0.4), 0.055, 0.14, axis=V(0.1, 0.5, 1), r2=0.006, seg=12))
    # ... and what it needed for it: an alarm clock with long ears on the label
    c = V(CX - 0.1, CY - 0.68, z)
    p, d = thing('borrowed_clock', 'wood', c, (0.24, 0.2), 0.72, lambda q: q.cyl(V(0, 0, 0.3), 0.24, 0.035, seg=24, bev=0.008).cyl(V(0, 0, 0.15), 0.035, 0.28, seg=10).cyl(V(0, 0, 0.02), 0.13, 0.035, seg=14), fl, at=(0, 0, 0.755), turn=6)
    d('red', lambda q: q.cyl(V(0, 0, 0.5), 0.155, 0.13, axis=Y, seg=26, bev=0.02).cyl(V(0, 0, 0.74), 0.05, 0.02, seg=12))
    d('white', lambda q: q.cyl(V(0, -0.066, 0.5), 0.128, 0.008, axis=Y, seg=26))
    d('gold', lambda q: [q.blob(V(s_ * 0.09, 0, 0.67), (0.062, 0.055, 0.045), seg=12, rings=7) for s_ in (-1, 1)] + [q.tube([V(s_ * 0.08, 0, 0.38), V(s_ * 0.13, 0, 0.32)], [0.018, 0.012], seg=6) for s_ in (-1, 1)] + [q.tube([V(-0.05, 0, 0.7), V(0, 0, 0.745), V(0.05, 0, 0.7)], [0.01] * 3, seg=6)])
    d('black', lambda q: q.box(V(-0.006, -0.078, 0.495), V(0.006, -0.071, 0.6), 0).box(V(-0.075, -0.078, 0.494), V(0.004, -0.071, 0.506), 0))
    fr = at_(c, 6) @ facing(V(0.17, -0.16, 0.4), -Y) @ Matrix.Rotation(-0.25, 4, 'Z')
    deco(p, 'paper', Shape().box(V(-0.075, -0.05, 0), V(0.075, 0.09, 0.006), 0.0, fr))
    decal(deco(p, 'hare', hare_sign(Shape(), fr @ Matrix.Translation(V(0, 0, 0.007)), 0.036)))
    return fl


def hare_sign(q, fr, r):
    """The head of a hare, as paint."""
    q.bm.faces.new([q.bm.verts.new(fr @ V(r * math.cos(a), r * 0.9 * math.sin(a), 0)) for a in span(0, 2 * PI, 14)[:-1]])
    for s in (-1, 1):
        q.bm.faces.new([q.bm.verts.new(fr @ V(s * r * 0.45 + r * 0.26 * math.cos(a), r * 1.5 + r * 0.95 * math.sin(a), 0.0004)) for a in span(0, 2 * PI, 10)[:-1]])
    return q


def tortoise_sign(q, w, fr, r):
    """A tortoise from the side, as paint: q its shell, w the rest."""
    q.bm.faces.new([q.bm.verts.new(fr @ V(r * math.cos(a), r * 0.85 * math.sin(a), 0.0006)) for a in span(0, PI, 12)])
    w.bm.faces.new([w.bm.verts.new(fr @ V(r * 1.35 + r * 0.3 * math.cos(a), r * 0.25 + r * 0.25 * math.sin(a), 0)) for a in span(0, 2 * PI, 10)[:-1]])
    for x in (-0.6, 0.5):
        w.bm.faces.new([w.bm.verts.new(fr @ V(r * x_, r * y_, 0)) for x_, y_ in ((x - 0.2, -0.35), (x + 0.2, -0.35), (x + 0.2, 0.02), (x - 0.2, 0.02))])
    w.bm.faces.new([w.bm.verts.new(fr @ V(r * x_, r * y_, 0)) for x_, y_ in ((0.9, 0.0), (1.4, 0.1), (1.4, 0.35), (0.85, 0.3))])


def belly():
    """The plates underneath, the bridges to the shell, and the number."""
    z1 = ZF - 0.137
    for i, (x0, x1) in enumerate(((-1.12, -0.004), (0.004, 1.12))):
        for j, (y0, y1) in enumerate(((-0.62, -0.004), (0.004, 0.62))):
            def edge(x, y):
                k = 1 - 0.32 * max(0, (abs(x) - 0.5) / 0.62) ** 2
                return V(CX + x, CY + y * k, 0)
            f = Fine()
            f.px.prism([edge(*p) + Z * (z1 - 0.12) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], Z * 0.12)
            f.look(lambda q: K.shell(q, lambda u, v: edge(u, v) + Z * (z1 - 0.12 + 0.05 * soft((abs(v) - 0.35) / 0.27) + 0.04 * soft((abs(u) - 0.75) / 0.37)), lambda u, v: edge(u, v) + Z * z1, (x0, x1), (y0, y1), (12, 7)))  # noqa: B023
            p = part('belly_plate', 'plate', f, bev=0.012, seg=1)
            q = Shape()
            for k in (0.35, 0.6, 0.82):                # growth rings
                cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, 0.54 * k, 0.29 * k
                lp = [edge(cx + a * hx, cy + b * hy) + Z * (z1 - 0.122 + 0.05 * soft((abs(cy + b * hy) - 0.35) / 0.27) + 0.04 * soft((abs(cx + a * hx) - 0.75) / 0.37)) for a, b in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))]
                q.tube(lp, [0.011] * 9, seg=5)
            deco(p, 'plate_b', q)
            c = edge((-0.5, 0.38)[i], (-0.28, 0.28)[j])
            scr(p, c + Z * (z1 - 0.122), -Z, True)
    for s in (-1, 1):
        f = Fine()
        y0, y1 = CY + s * 0.9, CY + s * 1.2
        lo, hi = V(CX - 0.5, min(y0, y1), 2.17), V(CX + 0.5, max(y0, y1), ZF + 0.0)
        f.px.box(V(lo.x, min(CY + s * 1.05, y1), 2.17), V(hi.x, max(CY + s * 1.05, y1), 2.38), 0)
        f.look(lambda q: K.shell(q, lambda u, v: V(CX + u, CY + s * (1.2 - 0.32 * v ** 2), 2.5 - 0.26 * v - 0.08 * v ** 3), lambda u, v: V(CX + u, CY + s * (1.12 - 0.32 * v ** 2), 2.5 - 0.2 * v - 0.08 * v ** 3), (-0.5, 0.5), (0, 1), (12, 7)))  # noqa: B023
        p = part('bridge', 'plate', f)
        n = Y * s
        if s < 0:
            anchor(p, V(CX, CY - 1.2, 2.27), n)
        else:
            scr(p, V(CX, CY + 1.2, 2.27), n, True)
    # number one
    yb = CY - 1.207
    f = Fine()
    f.px.box(V(CX - 0.42, yb - 0.135, 1.92), V(CX + 0.42, yb, 2.48), 0)
    f.look(lambda q: K.shell(q, lambda u, v: V(CX + u, yb - 0.12 - 0.018 * math.sin(u * 14) * (1 - v), 1.86 + 0.6 * v - 0.02 * math.cos(u * 9) * (1 - v)), lambda u, v: V(CX + u, yb - 0.09 - 0.018 * math.sin(u * 14) * (1 - v), 1.86 + 0.6 * v), (-0.42, 0.42), (0, 1), (20, 6)))
    b = part('number_one', 'bib', f)
    fr = facing(V(CX, yb - 0.136, 2.16), -Y)
    K.text(B, b, 'ink', '1', fr @ Matrix.Translation(V(-0.23, 0, 0)), 0.36, 0.008, 0.012)
    deco(b, 'ink', Shape().box(V(-0.075, -0.03, 0), V(0.075, 0.03, 0.02), 0.004, fr @ Matrix.Translation(V(-0.285, 0.115, 0)) @ Matrix.Rotation(0.75, 4, 'Z')))
    q, w = Shape(), Shape()
    tortoise_sign(q, w, fr @ Matrix.Translation(V(0.2, -0.02, 0.002)), 0.1)
    decal(deco(b, 'scute', q))
    decal(deco(b, 'hide', w))
    deco(b, 'ribbon', Shape().box(V(CX - 0.43, yb - 0.137, 2.4), V(CX + 0.43, yb - 0.085, 2.46), 0.01).box(V(CX - 0.43, yb - 0.15, 1.875), V(CX + 0.43, yb - 0.085, 1.915), 0.01))
    scr(b, V(CX + 0.0, yb - 0.137, 2.18), -Y, True)


# ===================================================================== legs, neck and head =====================================================================
def scales(host, L, u0, u1, t0, t1, seed, size=0.13, m='hide_b', lift=0.02):
    rng = random.Random(seed)
    a = sum(L.c((u0 + u1) / 2)[3:5]) / 2 * D2R
    ps = []
    for _ in range(2500):
        q = (rng.uniform(u0, u1), rng.uniform(t0, t1))
        if all(((q[0] - o[0]) ** 2 + ((q[1] - o[1]) * a) ** 2) ** 0.5 > size for o in ps):
            ps.append(q)
    deco(host, m, K.spots(Shape(), L, K.cells(ps, (u0, u1, t0, t1), (1, a), 0.022, 0.22), lift, 0.2, rings=(0.62,)))


def legs():
    for front in (True, False):
        for s in (-1, 1):
            step = {(True, -1): 0.3, (True, 1): -0.08, (False, -1): -0.12, (False, 1): 0.14}[front, s]
            x, y = CX + (1.12 if front else -1.12), CY + s * 0.95
            fx = x + step                                # where the foot is
            zt, zk = 2.44, 2.0
            sd = X if front else -X
            hip, knee, foot = V(x, y - s * 0.04, zt), V((x + fx) / 2, y + s * 0.03, zk), V(fx, y + s * 0.03, TZ + 0.007)
            f = Fine()
            f.px.cyl((knee + foot) / 2, 0.25, zk - TZ - 0.007, seg=14)
            f.px.cyl(V((max if front else min)(foot.x, knee.x), foot.y, (foot.z + knee.z) / 2) + sd * 0.26, 0.12, 0.2, axis=sd, seg=12)
            f.look(lambda q: loft(q, [[c + V(r * math.cos(a), r * math.sin(a), 0) for a in span(0, 2 * PI, 26)[:-1]] for c, r in ((foot, 0.27), (foot + Z * 0.05, 0.3), (foot + Z * 0.14, 0.285), (foot.lerp(knee, 0.55), 0.255), (knee, 0.27))]))  # noqa: B023
            p = part('foot', 'hide', f)
            L = K.Limb([(foot + Z * 0.03, 0.29, 0.29), (foot + Z * 0.14, 0.285, 0.285), (foot.lerp(knee, 0.55), 0.255, 0.255), (knee - Z * 0.01, 0.268, 0.268)], sd)
            scales(p, L, 0.09, L.length - 0.02, -172, 172, 5 + s + 3 * front, 0.125)
            q = Shape()
            for k in range(4):                          # claws
                a = (-51 + 34 * k) * D2R
                e = V(math.cos(a), math.sin(a), 0)
                q.blob(foot + e * 0.285 + Z * 0.045, (0.065, 0.05, 0.05), seg=8, rings=6)
            deco(p, 'claw', q)
            o = V((max if front else min)(foot.x, knee.x), foot.y, (foot.z + knee.z) / 2) + sd * 0.29
            deco(p, 'ribbon', Shape().cyl(o - sd * 0.035, 0.13, 0.22, axis=sd, seg=18, bev=0.03))       # a knee pad
            scr(p, o + sd * 0.076, sd, True)
            anchor(turf_at(foot.x, foot.y), V(foot.x, foot.y, TZ), Z)
            f = Fine()
            k0 = knee + Z * 0.007
            f.px.cyl((k0 + hip) / 2, 0.26, hip.z - k0.z, seg=14)
            f.look(lambda q: loft(q, [[c + V(r * math.cos(a), r * 0.95 * math.sin(a), 0) for a in span(0, 2 * PI, 26)[:-1]] for c, r in ((k0, 0.275), (k0 + Z * 0.05, 0.3), (k0.lerp(hip, 0.5), 0.32), (hip, 0.3), (hip + Z * 0.1, 0.22))]))  # noqa: B023
            t = part('leg', 'hide', f)
            L = K.Limb([(k0 + Z * 0.02, 0.285, 0.285), (k0.lerp(hip, 0.5), 0.305, 0.32), (hip, 0.285, 0.3)], Y * s)
            scales(t, L, 0.02, L.length - 0.02, -120, 120, 15 + s + 3 * front, 0.14, 'hide_b')
            anchor(p, knee, Z)
            o = k0.lerp(hip, 0.68) + Y * s * 0.32
            deco(t, 'hide', Shape().cyl(o, 0.13, 0.1, axis=Y, seg=18, bev=0.015))
            scr(t, o + Y * s * 0.051, Y * s, True)
    # the tail
    f = Fine()
    o = V(CX - 1.68, CY, 2.42)
    f.px.box(o + V(-0.16, -0.12, -0.12), o + V(0.1, 0.12, 0.12), 0)
    f.look(lambda q: q.tube(*K.flowing([o + V(0.16, 0, 0.06), o, o + V(-0.14, 0, -0.03), o + V(-0.3, 0.02, -0.14), o + V(-0.36, 0.05, -0.24)], [0.16, 0.14, 0.1, 0.055, 0.015], 3), seg=12))
    p = part('tail', 'hide', f)
    deco(p, 'hide_b', Shape().cyl(o + V(-0.15, 0, 0.02), 0.115, 0.07, axis=X, seg=18, bev=0.015))
    scr(p, o + V(-0.187, 0, 0.02), -X, True)


NECK = K.Limb([(V(0.72, CY, 2.6), 0.36, 0.33), (V(1.05, CY, 2.64), 0.35, 0.33), (V(1.4, CY - 0.02, 2.78), 0.29, 0.29), (V(1.75, CY - 0.06, 2.98), 0.24, 0.235), (V(1.98, CY - 0.09, 3.16), 0.215, 0.205), (V(2.09, CY - 0.11, 3.26), 0.19, 0.18)], -Y)
HD = V(2.36, CY - 0.155, 3.4)                   # the head, which looks a little to the camera
HT = 12


def neck():
    L = NECK.length
    um = 0.62
    for k, (u0, u1, nm) in enumerate(((0.0, um - 0.004, 'neck_folds'), (um + 0.004, L, 'neck'))):
        f = Fine()
        n = 24
        rows = lambda st, w: [[NECK.point(u, 360 * i / n, w(u)) for i in range(n)] for u in span(u0, u1, st)]  # noqa: B023, E731
        f.look(lambda q: loft(q, rows(16, lambda u: (0.03 if k == 0 else 0.014) * math.sin(u * (34 if k == 0 else 52)))))  # noqa: B023
        px = f.px
        vs = [[px.bm.verts.new(p) for p in r[::2]] for r in rows(4, lambda u: 0.0)]
        for a, b in zip(vs, vs[1:]):
            for i in range(12):
                px.bm.faces.new((a[i], a[(i + 1) % 12], b[(i + 1) % 12], b[i]))
        px.bm.faces.new(list(reversed(vs[0])))
        px.bm.faces.new(vs[-1])
        p = part(nm, 'hide', f)
        if k:
            scales(p, NECK, u0 + 0.05, u1 - 0.05, -160, -20, 31, 0.11, 'hide_b', 0.016)
        u = (0.42, 1.0)[k]
        o, nn = NECK(u, -8 if k else 4)
        if k == 0:
            deco(p, 'hide_b', Shape().cyl(o, 0.13, 0.08, axis=nn, seg=18, bev=0.015))
            scr(p, o + nn * 0.041, nn, True)
        else:
            anchor(p, o, nn)
            anchor(p, NECK.point(L, 0) * 0 + V(*NECK.c(L)[:3]), NECK.frame(L - 0.03)[1])
    # the ribbon, round its neck, with a rosette
    u = 1.0
    o, nn = NECK(u, -8)
    f = Fine()
    f.px.cyl(o + nn * 0.077, 0.17, 0.14, axis=nn, seg=14)

    def rosette(q):
        for r, h, m in ((0.17, 0.05, 22), (0.125, 0.09, 18)):
            c = o + nn * h
            fr = Matrix.Translation(c) @ K.frame_at(c, nn).to_3x3().to_4x4()
            pts = [fr @ V(r * (1 + 0.07 * (-1) ** i) * math.cos(2 * PI * i / (2 * m)), r * (1 + 0.07 * (-1) ** i) * math.sin(2 * PI * i / (2 * m)), -0.02) for i in range(2 * m)]
            q.prism(pts, nn * 0.04)
    f.look(rosette)
    p = part('finish_ribbon', 'ribbon', f)
    q = Shape()
    K.shell(q, lambda w, t: NECK.point(u + w + 0.03 * math.sin(t * D2R * 3), t, 0.045), lambda w, t: NECK.point(u + w + 0.03 * math.sin(t * D2R * 3), t, 0.022), (-0.065, 0.065), (0, 359), (2, 40))
    for y0, a in ((-0.02, 0.0), (0.05, 0.9)):               # its ends stream behind
        base = NECK.point(u, 0, 0.06) - Z * 0.05
        K.sheet(q, [[base + V(-0.1 * t - 0.62 * t * (1 + 0.1 * a), -0.14 * math.sin(t * 2.2) - 0.04 - 0.05 * math.sin(t * 9 + a), -0.12 * t - 0.16 * a * t + 0.05 * math.sin(t * 7 + a) + w) for w in (-0.06, 0, 0.06)] for t in span(0, 1, 12)], 0.012)
    deco(p, 'ribbon', q)
    c = o + nn * 0.115
    deco(p, 'gold', Shape().cyl(c, 0.085, 0.03, axis=nn, seg=20, bev=0.008))
    K.text(B, p, 'ink', '1', Matrix.Translation(c + nn * 0.016) @ K.frame_at(c, nn).to_3x3().to_4x4(), 0.1, 0.004, 0.004)
    scr(p, o + nn * 0.147, nn, True)


def head():
    g = Matrix.Translation(HD) @ Matrix.Rotation((90 - HT) * D2R, 4, 'Z') @ Matrix.Scale(1.22, 4)   # -y looks along +x and a little to the camera
    f = Fine()
    f.px.box(V(-0.21, -0.3, -0.06), V(0.21, 0.13, 0.2), 0, g)
    e, en = V(*NECK.c(NECK.length)[:3]), NECK.frame(NECK.length - 0.03)[1]
    f.px.cyl(e + en * 0.092, 0.17, 0.17, axis=en, seg=12)
    f.look(lambda q: K.into(q, lambda w: K.blend(w, [(V(0, 0.07, 0.05), (0.23, 0.24, 0.19)), (V(0, -0.15, 0.03), (0.19, 0.19, 0.145)), (V(0, -0.29, 0.0), (0.13, 0.1, 0.1)), (V(0, 0.16, -0.075), (0.19, 0.16, 0.14))], 0.03), g))
    h = part('head', 'hide', f)
    d = lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(h, m, place(fn(Shape()), g)))  # noqa: E731

    def each(fn):
        def go(q):
            for s in (-1, 1):
                fn(q, s)
            return q
        return go
    d('white', each(lambda q, s: q.blob(V(s * 0.175, -0.135, 0.1), (0.062, 0.075, 0.075), seg=14, rings=10)))
    d('black', each(lambda q, s: q.blob(V(s * 0.205, -0.17, 0.105), (0.038, 0.042, 0.046), seg=12, rings=8)))
    d('hide_b', each(lambda q, s: q.blob(V(s * 0.17, -0.125, 0.15), (0.075, 0.09, 0.045), seg=12, rings=7)))       # eyelids: satisfied
    d('white', each(lambda q, s: q.blob(V(s * 0.23, -0.19, 0.122), (0.011,) * 3, seg=6, rings=5)))
    d('claw', each(lambda q, s: q.blob(V(s * 0.04, -0.378, 0.035), (0.013, 0.012, 0.011), seg=7, rings=5)))

    def lip(q):                                        # a smile, from cheek to cheek
        ps = []
        r3 = g.to_3x3().normalized()
        for a in span(-1.45, 1.45, 18):
            e_ = V(math.sin(a), -math.cos(a), 0)
            o_, n_ = K.hit(h, g @ (V(0, -0.13, -0.045 + 0.07 * abs(math.sin(a)) ** 3) + e_), r3 @ -e_)
            ps.append(g.inverted() @ (o_ + n_ * 0.002))
        return q.tube(ps, [0.006] + [0.012] * 17 + [0.006], seg=6)
    d('claw', lip)
    q = Shape()                                        # small scales on its crown
    rng = random.Random(3)
    for _ in range(26):
        a, b = rng.uniform(-0.14, 0.14), rng.uniform(-0.32, -0.02)
        t = K.hit(h, g @ V(a, b, 1), -Z)
        if t:
            q.blob(t[0], (0.026, 0.026, 0.012), seg=7, rings=4)
    deco(h, 'hide_b', q)
    d('drop', lambda q: [q.blob(V(a, b, c), (0.022, 0.022, 0.036), seg=8, rings=6) for a, b, c in ((0.27, 0.0, 0.3), (-0.25, 0.1, 0.33), (0.31, 0.17, 0.16))] and q)
    anchor(h, g @ V(0, 0.08, 0.2), Z)
    # the jaw
    f = Fine()
    f.px.box(V(-0.16, -0.3, -0.21), V(0.16, 0.06, -0.067), 0, g)
    f.look(lambda q: K.into(q, lambda w: K.blend(w, [(V(0, -0.06, -0.1), (0.17, 0.19, 0.08)), (V(0, -0.23, -0.085), (0.12, 0.11, 0.055))], 0.028), g))
    j = part('jaw', 'hide_c', f)
    deco(j, 'hide_c', place(Shape().cyl(V(0, -0.17, -0.165), 0.115, 0.08, seg=18, bev=0.02), g))
    scr(j, g @ V(0, -0.17, -0.206), -Z, True)
    # the hat
    f = Fine()
    f.px.box(V(-0.18, -0.09, 0.207), V(0.18, 0.25, 0.345), 0, g)
    f.look(lambda q: K.into(q, lambda w: K.hoop(w, [(0.232, -0.055), (0.268, -0.05), (0.275, 0.0), (0.268, 0.05), (0.232, 0.055)], V(0, 0.075, 0.13), V(0, 0.32, 1), 30), g))
    b = part('hat', 'ribbon', f)
    deco(b, 'ribbon', place(Shape().cyl(V(0, 0.08, 0.27), 0.155, 0.15, seg=24, bev=0.03), g))
    deco(b, 'white', place(Shape().cyl(V(0, 0.08, 0.27), 0.159, 0.045, seg=24), g))
    scr(b, g @ V(0, 0.08, 0.347), Z, True)


# ===================================================================== round the finish =====================================================================
def arch():
    y0, y1 = -1.78, 1.86
    zt = 4.28
    for y in (y0, y1):
        s = 1 if y > 0 else -1
        c = V(FX, y, TZ + 0.007)
        f = Fine()
        f.px.box(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.3), 0)
        f.px.box(c + V(-0.075, -0.075, 0.29), V(c.x + 0.075, c.y + 0.075, zt), 0)
        f.look(lambda q: q.box(c + V(-0.18, -0.18, 0), c + V(0.18, 0.18, 0.3), 0.03).cyl(V(c.x, c.y, (c.z + zt) / 2 + 0.1), 0.07, zt - c.z - 0.2, seg=16))  # noqa: B023
        p = part('finish_post', 'post', f)
        q = Shape()
        n = 20
        for k in range(26):                         # a red stripe winds up it
            a0, a1 = k * 0.62, (k + 1) * 0.62
            z0 = c.z + 0.36 + (zt - c.z - 0.42) * k / 26
            z1 = c.z + 0.36 + (zt - c.z - 0.42) * (k + 1) / 26
            K.skin(q, lambda t, w: (V(c.x + 0.07 * math.cos(a0 + (a1 - a0) * t), c.y + 0.07 * math.sin(a0 + (a1 - a0) * t), z0 + (z1 - z0) * t + w), V(math.cos(a0 + (a1 - a0) * t), math.sin(a0 + (a1 - a0) * t), 0)), (0, 1), (-0.035, 0.035), (3, 1), 0.003)  # noqa: B023
        decal(deco(p, 'banner', q))
        # what is left of the ribbon
        q = Shape()
        K.sheet(q, [[V(FX + 0.05 + 0.3 * t + 0.03 * math.sin(t * 8), y - s * (0.07 + 0.34 * t), 2.75 - 0.45 * t * t + w + 0.04 * math.sin(t * 9)) for w in (-0.06, 0.06)] for t in span(0, 1, 10)], 0.012)
        deco(p, 'ribbon', q)
        deco(p, 'banner', Shape().cyl(c + V(0, s * 0.07, 0.5), 0.12, 0.06, axis=Y, seg=20, bev=0.012))
        scr(p, c + V(0, s * 0.101, 0.5), Y * s, True)
        anchor(turf_at(c.x, c.y), V(c.x, c.y, TZ), Z)
        anchor(p, V(FX, y, zt), Z)
    f = Fine()
    zb = zt + 0.007
    f.px.box(V(FX - 0.17, y0 - 0.2, zb), V(FX + 0.17, y1 + 0.2, zb + 0.6), 0)
    f.look(lambda q: q.box(V(FX - 0.1, y0 - 0.2, zb), V(FX + 0.1, y1 + 0.2, zb + 0.6), 0.03))
    p = part('finish_banner', 'banner', f)
    ym = (y0 + y1) / 2
    for s in (-1, 1):
        fr = facing(V(FX + s * 0.1, ym, zb + 0.3), X * s)
        K.text(B, p, 'white', 'FINISH', fr @ Matrix.Translation(V(0, 0, 0.001)), 0.36, 0.02, 0.008, 1.08)
        a, b = Shape(), Shape()
        for k in range(28):
            for r in range(2):
                for v in (-0.27, 0.21):
                    (a, b)[(k + r) % 2].box(V(-2.0 + k * 4.0 / 28, v + r * 0.03, 0), V(-2.0 + (k + 1) * 4.0 / 28, v + 0.03 + r * 0.03, 0.004), 0, fr)
        decal(deco(p, 'white', a))
        decal(deco(p, 'ink', b))
    q = [Shape(), Shape(), Shape()]
    for k in range(15):                                # bunting
        y = y0 + 0.1 + (y1 - y0 - 0.2) * (k + 0.5) / 15
        dz = -0.13 * math.sin(PI * ((k + 0.5) / 15 * 3 % 1))
        q[k % 3].prism([V(FX - 0.005, y - 0.09, zb + dz), V(FX - 0.005, y + 0.09, zb + dz), V(FX - 0.005 + 0.03, y, zb + dz - 0.18)], X * 0.01)
    for m, w in zip(('yolk', 'cloth', 'white'), q):
        deco(p, m, w)
    deco(p, 'gold', Shape().cyl(V(FX, y0, zb + 0.62), 0.12, 0.05, seg=18, bev=0.01).cyl(V(FX, y1, zb + 0.62), 0.12, 0.05, seg=18, bev=0.01))
    for y, mc in ((y0, 0), (y1, 0), (ym, 0.2)):
        scr(p, V(FX, y, zb + 0.646 - (0.046 if mc else 0)), Z, not mc, mc)


def hare_head(d, g_, m='hare', closed=True, k=1.0):
    """The head of a hare round the frame g_, looking along -y."""
    w = lambda fn: (lambda q: K.into(q, fn, g_ @ Matrix.Scale(k, 4)))  # noqa: E731
    d(m, w(lambda q: K.blend(q, [(V(0, 0, 0), (0.1, 0.105, 0.105)), (V(0, -0.08, -0.025), (0.07, 0.06, 0.055))], 0.025)))
    d(m, w(lambda q: [q.tube(*K.flowing([V(s * 0.045, 0.02, 0.08), V(s * 0.07, 0.04, 0.24), V(s * 0.1 + 0.03, 0.03 + 0.03 * s, 0.42), V(s * 0.12 + 0.05, 0.0 + 0.05 * s, 0.5)], [0.028, 0.042, 0.034, 0.008], 3), seg=8) for s in (-1, 1)]))
    d('ear', w(lambda q: [q.tube(*K.flowing([V(s * 0.05, -0.012, 0.13), V(s * 0.07, 0.008, 0.24), V(s * 0.095 + 0.025, 0.0 + 0.03 * s, 0.38)], [0.01, 0.026, 0.012], 3), seg=6) for s in (-1, 1)] + [q.blob(V(0, -0.137, 0.0), (0.018, 0.012, 0.014), seg=7, rings=5)]))
    d('hare_b', w(lambda q: [q.blob(V(s * 0.03, -0.105, -0.04), (0.04, 0.035, 0.034), seg=9, rings=6) for s in (-1, 1)]))
    d('white', w(lambda q: q.box(V(-0.016, -0.135, -0.085), V(0.016, -0.12, -0.05), 0.003)))
    if closed:
        eye = lambda s, a: (s * 0.05 + 0.024 * math.cos(a), 0.05 + 0.022 * math.sin(a))  # noqa: E731
        d('black', w(lambda q: [q.tube([V(x, -0.105 * math.sqrt(1 - (x / 0.1) ** 2 - (z / 0.105) ** 2) - 0.004, z) for x, z in (eye(s, a) for a in span(3.4, 6.0, 8))], [0.005] * 9, seg=5) for s in (-1, 1)]), True)


def hare():
    """Number two, as always."""
    x, y, t = -2.55, -1.85, 38

    def chair(q):
        for s in (-1, 1):
            q.tube([V(s * 0.27, 0.42, 0.0), V(s * 0.27, -0.42, 0.42)], [0.02, 0.02], seg=7).tube([V(s * 0.24, -0.42, 0.0), V(s * 0.24, 0.5, 0.78)], [0.02, 0.02], seg=7)
        for a, b in ((0.42, 0.0), (-0.42, 0.42), (-0.42, 0.0), (0.5, 0.78)):
            q.tube([V(-0.27, a, b + 0.01), V(0.27, a, b + 0.01)], [0.02, 0.02], seg=7)
    p, d = stand('deck_chair', 'wood', x, y, (0.25, 0.3), 0.24, chair, turn=t, at=False)
    st = [Shape(), Shape()]
    line = K.flowing([V(0, -0.42, 0.43), V(0, -0.15, 0.27), V(0, 0.15, 0.36), V(0, 0.5, 0.79)], 0.01, 5)[0]
    for k in range(7):
        a, b = -0.225 + 0.45 * k / 7, -0.225 + 0.45 * (k + 1) / 7
        K.sheet(st[k % 2], [[p_ + X * a, p_ + X * b] for p_ in line], 0.012, False)
    g = at_(V(x, y, TZ + 0.007), t)
    deco(p, 'cloth', place(st[0], g))
    deco(p, 'cloth_b', place(st[1], g))
    d('wood_b', lambda q: q.cyl(V(0, 0.12, 0.17), 0.02, 0.5, axis=X, seg=8))
    # the hare in it: to the screws a box on the chair's box, with the number on its chest
    c = g @ V(0, 0, 0.247)
    h, d = thing('hare', 'hare', c, (0.18, 0.28), 0.42, lambda q: K.blend(q, [(V(0, 0.0, 0.14), (0.14, 0.17, 0.11)), (V(0, 0.2, 0.28), (0.125, 0.14, 0.12))], 0.03), p, turn=t, at=(0, 0.1, 0.44))
    d('hare', lambda q: [q.tube(*K.flowing([V(s * 0.08, -0.05, 0.12), V(s * 0.11, -0.3, 0.27), V(s * 0.1, -0.5, 0.22)], [0.075, 0.055, 0.04], 3), seg=9) for s in (-1, 1)] + [q.blob(V(s * 0.1, -0.56, 0.3), (0.045, 0.05, 0.13), seg=10, rings=7) for s in (-1, 1)] + [q.tube(*K.flowing([V(s * 0.12, 0.2, 0.32), V(s * 0.2, 0.05, 0.3), V(s * 0.27, -0.1, 0.12), V(s * 0.27, -0.14, -0.03)] if s < 0 else [V(s * 0.12, 0.2, 0.32), V(s * 0.22, 0.28, 0.42), V(s * 0.16, 0.42, 0.55)], [0.045, 0.038, 0.034, 0.03][:4 if s < 0 else 3], 3), seg=8) for s in (-1, 1)])
    d('hare_b', lambda q: [q.blob(V(s * 0.1, -0.6, 0.29), (0.032, 0.022, 0.09), seg=9, rings=6) for s in (-1, 1)])
    hare_head(d, Matrix.Translation(V(0.0, 0.33, 0.52)) @ Matrix.Rotation(-0.5, 4, 'X') @ Matrix.Rotation(0.25, 4, 'Y'))
    d('bib', lambda q: q.box(V(-0.165, -0.17, -0.02), V(0.165, 0.17, 0.0), 0.006, Matrix.Translation(V(0, 0.1, 0.425)) @ Matrix.Rotation(0.12, 4, 'X')) and q.box(V(-0.12, -0.1, 0.25), V(0.12, 0.2, 0.41), 0.03))
    K.text(B, h, 'ink', '2', at_(c, t) @ Matrix.Translation(V(0, 0.1, 0.426)) @ Matrix.Rotation(0.12, 4, 'X') @ Matrix.Translation(V(-0.0, 0.0, 0.0)), 0.24, 0.005, 0.008)
    for k, r in ((0, 0.035), (1, 0.05), (2, 0.068)):           # snoring
        K.text(B, h, 'white', 'z', at_(c, t) @ frame(V(0.14 + 0.1 * k, 0.32, 0.86 + 0.14 * k), X, Z, -Y), r * 2, 0.02, 0.004)
    # the little table, without a clock
    x2, y2 = -1.98, -1.72
    p, d = stand('empty_table', 'wood', x2, y2, (0.18, 0.18), 0.36, lambda q: q.cyl(V(0, 0, 0.34), 0.18, 0.03, seg=22, bev=0.006).cyl(V(0, 0, 0.17), 0.03, 0.32, seg=8).cyl(V(0, 0, 0.015), 0.12, 0.03, seg=14), turn=20, at=(0, 0, 0.362))
    d('lettuce', lambda q: q.cyl(V(0.13, 0.1, 0.42), 0.04, 0.13, seg=12, r2=0.05))
    d('red', lambda q: q.tube([V(0.13, 0.1, 0.42), V(0.17, 0.12, 0.58)], [0.008, 0.008], seg=5))
    fr = at_(V(x2, y2, TZ + 0.007), 20) @ facing(V(-0.0, -0.19, 0.2), -Y)
    deco(p, 'paper', Shape().box(V(-0.15, -0.09, 0), V(0.15, 0.09, 0.01), 0, fr))
    decal(deco(p, 'red', K.torus(Shape(), fr @ V(-0.06, 0, 0.01), 0.05, 0.007, axis=fr.to_3x3() @ Z, seg=18, ring=4).box(V(-0.063, 0, 0.01), V(-0.057, 0.035, 0.014), 0, fr).box(V(-0.06, -0.003, 0.01), V(-0.035, 0.003, 0.014), 0, fr)))
    K.text(B, p, 'ink', '?', fr @ Matrix.Translation(V(0.075, 0, 0.01)), 0.12, 0.004, 0.004)


def officials():
    # ----- the timekeeper: nobody is better at watching something slow
    x, y, t = 2.85, 1.55, 62

    def chair(q):
        for a in (-1, 1):
            for b in (-1, 1):
                q.tube([V(a * 0.27, b * 0.25, 0), V(a * 0.19, b * 0.17, 1.12)], [0.028, 0.024], seg=8)
        for k in range(4):
            r = 0.26 - 0.017 * k
            q.box(V(-r, -r + 0.02, 0.2 + 0.22 * k), V(r, -r + 0.06, 0.235 + 0.22 * k), 0.006)
        q.box(V(-0.24, -0.22, 1.1), V(0.24, 0.22, 1.15), 0.01).box(V(-0.22, 0.17, 1.14), V(0.22, 0.21, 1.62), 0.015)
        for a in (-1, 1):
            q.box(V(a * 0.22 - 0.02, -0.2, 1.36), V(a * 0.22 + 0.02, 0.2, 1.39), 0.005).box(V(a * 0.22 - 0.015, -0.18, 1.14), V(a * 0.22 + 0.015, -0.15, 1.37), 0)
    p, d = stand('umpire_chair', 'white', x, y, (0.27, 0.25), 1.15, chair, turn=t, at=False)
    d('banner', lambda q: q.cyl(V(0, -0.27, 0.62), 0.13, 0.03, axis=Y, seg=20, bev=0.006))
    fr = at_(V(x, y, TZ + 0.007), t)
    scr(p, fr @ V(0, -0.287, 0.62), fr.to_3x3() @ -Y, True)
    c = fr @ V(0, 0, 1.157)
    s, d = thing('sloth', 'sloth', c, (0.19, 0.17), 0.7, lambda q: K.blend(q, [(V(0, 0.02, 0.18), (0.16, 0.13, 0.19)), (V(0, 0.0, 0.42), (0.11, 0.1, 0.1)), (V(0, -0.03, 0.55), (0.115, 0.11, 0.1))], 0.03) and [q.tube(*K.flowing([V(-0.12, 0, 0.36), V(-0.22, -0.12, 0.3), V(-0.1, -0.24, 0.36)], [0.05, 0.042, 0.036], 3), seg=8), q.tube(*K.flowing([V(0.12, 0, 0.36), V(0.25, 0.0, 0.42), V(0.27, -0.06, 0.62)], [0.05, 0.042, 0.036], 3), seg=8)] + [q.tube([V(k * 0.08, -0.06, 0.08), V(k * 0.1, -0.25, 0.09), V(k * 0.1, -0.28, -0.12)], [0.06, 0.052, 0.045], seg=8) for k in (-1, 1)], p, turn=t, at=(0, -0.01, 0.725))
    d('sloth_b', lambda q: q.blob(V(0, -0.1, 0.55), (0.085, 0.045, 0.075), seg=12, rings=8).blob(V(0, -0.1, 0.22), (0.1, 0.06, 0.12), seg=10, rings=7))
    d('spine', lambda q: [q.blob(V(k * 0.045, -0.135, 0.56), (0.028, 0.012, 0.02), seg=8, rings=5) for k in (-1, 1)] + [q.blob(V(0, -0.148, 0.53), (0.02, 0.014, 0.014), seg=7, rings=5)])
    d('black', lambda q: [q.box(V(k * 0.045 - 0.014, -0.15, 0.557), V(k * 0.045 + 0.014, -0.143, 0.563), 0) for k in (-1, 1)])
    d('cloth_b', lambda q: q.cyl(V(0, -0.02, 0.655), 0.155, 0.02, seg=22, bev=0.004).cyl(V(0, -0.02, 0.69), 0.1, 0.07, seg=20, bev=0.015))
    d('banner', lambda q: q.cyl(V(0, -0.02, 0.672), 0.103, 0.025, seg=20))
    d('gold', lambda q: q.cyl(V(-0.08, -0.29, 0.4), 0.065, 0.03, axis=V(0.2, -1, 0.5), seg=20, bev=0.005).cyl(V(-0.08, -0.27, 0.475), 0.012, 0.03, seg=8))
    d('white', lambda q: q.cyl(V(-0.077, -0.306, 0.408), 0.052, 0.006, axis=V(0.2, -1, 0.5), seg=20))
    # ----- the press
    x, y, t = 3.08, -1.62, 148 - 360
    p, d = stand('camera', 'black', x, y, (0.17, 0.17), 0.62, lambda q: q.box(V(-0.13, -0.1, 0.52), V(0.13, 0.1, 0.7), 0.02).cyl(V(0, -0.15, 0.61), 0.065, 0.14, axis=Y, seg=18, bev=0.006).box(V(-0.05, -0.05, 0.69), V(0.05, 0.05, 0.74), 0.008), turn=t, at=(0, 0, 0.765))
    d('steel', lambda q: q.cyl(V(0, 0, 0.75), 0.06, 0.02, seg=14).cyl(V(0, 0, 0.5), 0.05, 0.05, seg=12).cyl(V(0, -0.22, 0.61), 0.068, 0.012, axis=Y, seg=18))
    d('wood', lambda q: [q.tube([V(0, 0, 0.5), V(0.2 * math.cos(a), 0.2 * math.sin(a), 0)], [0.017, 0.013], seg=6) for a in (0.5, 2.6, 4.7)])
    d('glass', lambda q: q.cyl(V(0, -0.223, 0.61), 0.05, 0.01, axis=Y, seg=16))
    g = at_(V(x, y, 0), t)
    c = g @ V(0, 0.42, 0)
    p, d = stand('hedgehog', 'sloth_b', c.x, c.y, (0.17, 0.17), 0.58, lambda q: K.blend(q, [(V(0, -0.02, 0.2), (0.12, 0.11, 0.17)), (V(0, -0.05, 0.44), (0.095, 0.095, 0.09)), (V(0, -0.15, 0.43), (0.04, 0.06, 0.035))], 0.028) and [q.tube([V(k * 0.1, -0.06, 0.28), V(k * 0.15, -0.16, 0.34)], [0.032, 0.026], seg=7) for k in (-1, 1)], turn=t, at=(0, 0.0, 0.625))

    def spines(q):
        rng = random.Random(8)
        for _ in range(150):
            a, b = rng.uniform(-0.1, PI + 0.1), rng.uniform(-1.0, 1.35)
            n = V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
            o = V(n.x * 0.13, 0.02 + n.y * 0.13, 0.3 + n.z * 0.24)
            q.cyl(o + n * 0.05, 0.017, 0.12, axis=(n + V(0, 0.25, 0.25)), r2=0.002, seg=4)
    d('spine', lambda q: q.blob(V(0, 0.04, 0.3), (0.14, 0.12, 0.25), seg=12, rings=8))
    d('spine', spines)
    d('black', lambda q: [q.blob(V(k * 0.045, -0.125, 0.475), (0.014,) * 3, seg=7, rings=5) for k in (-1, 1)] + [q.blob(V(0, -0.215, 0.435), (0.02,) * 3, seg=8, rings=6)])
    d('cloth', lambda q: q.cyl(V(0, -0.01, 0.55), 0.13, 0.025, seg=20, bev=0.005).cyl(V(0, 0, 0.59), 0.095, 0.075, seg=18, bev=0.015))
    d('paper', lambda q: q.box(V(0.07, -0.115, 0.56), V(0.12, -0.1, 0.65), 0.002))
    # ----- the board
    x, y = -2.62, 1.72
    f = Fine()
    f.px.box(V(x - 0.62, y - 0.17, TZ + 0.007), V(x + 0.62, y + 0.17, TZ + 0.2), 0)
    f.px.box(V(x - 0.62, y - 0.05, TZ + 0.19), V(x + 0.62, y + 0.07, TZ + 1.95), 0)
    f.look(lambda q: [q.box(V(x + a - 0.045, y - 0.03, TZ + 0.007), V(x + a + 0.045, y + 0.06, TZ + 1.98), 0.012) for a in (-0.55, 0.55)] + [q.box(V(x + a - 0.09, y - 0.18, TZ + 0.007), V(x + a + 0.09, y + 0.18, TZ + 0.1), 0.012) for a in (-0.55, 0.55)] + [q.box(V(x - 0.62, y - 0.045, TZ + 0.8), V(x + 0.62, y + 0.06, TZ + 1.9), 0.015)])
    p = part('score_board', 'wood', f)
    for a in (-0.42, 0.42):
        anchor(turf_at(x, y), V(x + a, y, TZ), Z)
    for s in (-1, 1):
        fr = facing(V(x, y + (-0.045 if s < 0 else 0.06), TZ + 1.35), Y * s)
        deco(p, 'board', Shape().box(V(-0.57, -0.5, 0), V(0.57, 0.5, 0.012), 0.004, fr))
        if s < 0:
            q, w, h, k_ = Shape(), Shape(), Shape(), Shape()
            tortoise_sign(q, w, fr @ Matrix.Translation(V(-0.2, 0.25, 0.014)), 0.1)
            hare_sign(h, fr @ Matrix.Translation(V(-0.18, -0.06, 0.014)), 0.07)
            K.torus(k_, fr @ V(-0.18, -0.34, 0.014), 0.045, 0.022, axis=-Y, seg=16, ring=5).box(V(-0.3, -0.42, 0.012), V(-0.08, -0.4, 0.018), 0, fr)
            for m, o in (('star', q), ('hide_c', w), ('hare', h), ('snail_b', k_)):
                decal(deco(p, m, o))
            K.text(B, p, 'white', '1\n2\n3', fr @ Matrix.Translation(V(-0.45, 0.0, 0.013)), 0.17, 0.014)
            K.text(B, p, 'white', '9:41', fr @ Matrix.Translation(V(0.25, 0.29, 0.013)), 0.15, 0.014)
            K.text(B, p, 'white', 'zzz', fr @ Matrix.Translation(V(0.25, -0.0, 0.013)), 0.13, 0.014)
            K.text(B, p, 'white', '...', fr @ Matrix.Translation(V(0.25, -0.3, 0.013)), 0.15, 0.014)
        else:                                       # last year's result is still on the back
            K.text(B, p, 'white', '1 : 0', fr @ Matrix.Translation(V(0, 0.05, 0.013)), 0.32, 0.014)
            deco(p, 'wood', Shape().cyl(fr @ V(0, -0.33, 0.02), 0.13, 0.03, axis=Y, seg=20, bev=0.006))
            scr(p, fr @ V(0, -0.33, 0.036), Y, True)


def public():
    # ----- toadstools, with ladybirds on them
    for k, (x, y, h, r, m) in enumerate(((-1.12, -1.95, 0.42, 0.26, 'cap'), (-0.52, -2.1, 0.3, 0.21, 'cap'), (-3.0, 0.6, 0.34, 0.22, 'cap'))):
        p, d = stand('toadstool', 'stalk', x, y, (0.17, 0.17), h + 0.14, lambda q: K.turned(q, [(0.1, 0), (0.085, 0.05), (0.06, h * 0.6), (0.07, h)], seg=16), at=(0, 0, h + 0.145), mc=0.0)  # noqa: B023
        d(m, lambda q: K.turned(q, [(0.06, h - 0.03), (r, h - 0.02), (r * 1.02, h + 0.02), (r * 0.88, h + 0.08), (r * 0.55, h + 0.125), (0.02, h + 0.14)], seg=24))  # noqa: B023
        d('white', lambda q: [q.blob(V(r * 0.8 * math.cos(a), r * 0.8 * math.sin(a), h + 0.085), (0.028, 0.028, 0.016), seg=8, rings=5) for a in span(0.3, 0.3 + 2 * PI, 7)[:-1]] + [q.cyl(V(0, 0, h + 0.138), 0.07, 0.012, seg=14)])  # noqa: B023
        bugs = [(a, 0.72) for a in ((-2.2, -1.3, -0.4), (-1.9, -0.9), (-0.6, 0.6))[k]]
        rr = lambda a: V(r * 0.72 * math.cos(a), r * 0.72 * math.sin(a), h + 0.115)  # noqa: B023, E731
        d('bug', lambda q: [q.blob(rr(a), (0.05, 0.05, 0.04), seg=10, rings=7) for a, _ in bugs])  # noqa: B023
        d('black', lambda q: [q.blob(rr(a) + V(0.012, -0.04, 0.008), (0.026, 0.024, 0.024), seg=8, rings=6) for a, _ in bugs] + [q.blob(rr(a) + V(u, v, 0.034), (0.011, 0.011, 0.006), seg=6, rings=4) for a, _ in bugs for u, v in ((-0.022, 0.01), (0.022, 0.012), (0, 0.03))] + [q.tube([rr(a) + V(0.05, 0, 0), rr(a) + V(0.075, -0.02, 0.08)], [0.005, 0.005], seg=4) for a, _ in bugs])  # noqa: B023
        d('yolk', lambda q: [q.prism([rr(a) + V(0.075, -0.02, 0.09), rr(a) + V(0.075, -0.02, 0.04), rr(a) + V(0.13, -0.02, 0.065)], Y * 0.005) for a, _ in bugs])  # noqa: B023
    # ----- the grandchildren
    for k, (x, y, t, s) in enumerate(((0.55, -1.88, 60, 1.0), (1.02, -2.12, 78, 0.8))):
        def small(q):
            K.turned(q, [(0.2 * s, 0.13 * s), (0.215 * s, 0.17 * s), (0.18 * s, 0.27 * s), (0.11 * s, 0.35 * s), (0.02, 0.385 * s)], seg=10)  # noqa: B023
            for f in q.bm.faces:
                f.smooth = False
        p, d = stand('grandchild', 'scute', x, y, (0.2 * s, 0.2 * s), 0.4 * s, small, turn=t)
        d('star', lambda q: [q.blob(V(0.15 * s * math.cos(a), 0.15 * s * math.sin(a), 0.285 * s), (0.034 * s, 0.034 * s, 0.02 * s), seg=7, rings=5) for a in span(0, 2 * PI, 6)[:-1]] + [q.cyl(V(0, 0, 0.385 * s), 0.06 * s, 0.02, seg=12)])  # noqa: B023
        d('hide', lambda q: [q.tube([V(a * 0.13 * s, b * 0.13 * s, 0.17 * s), V(a * 0.16 * s, b * 0.16 * s, 0.0)], [0.05 * s, 0.055 * s], seg=8) for a in (-1, 1) for b in (-1, 1)] + [q.tube([V(0, -0.15 * s, 0.18 * s), V(0, -0.27 * s, 0.32 * s)], [0.055 * s, 0.045 * s], seg=8), q.blob(V(0, -0.3 * s, 0.37 * s), (0.075 * s, 0.09 * s, 0.07 * s), seg=12, rings=8)])  # noqa: B023
        d('white', lambda q: [q.blob(V(e * 0.045 * s, -0.355 * s, 0.4 * s), (0.026 * s,) * 3, seg=8, rings=6) for e in (-1, 1)])  # noqa: B023
        d('black', lambda q: [q.blob(V(e * 0.047 * s, -0.377 * s, 0.402 * s), (0.013 * s,) * 3, seg=7, rings=5) for e in (-1, 1)])  # noqa: B023
        if k == 0:
            d('wood', lambda q: q.tube([V(-0.2, -0.2, 0.05), V(-0.24, -0.24, 0.72)], [0.011, 0.011], seg=6))
            fr = at_(V(x, y, TZ + 0.007), t) @ Matrix.Translation(V(-0.24, -0.25, 0.82)) @ Matrix.Rotation(-t * D2R + 0.3, 4, 'Z') @ frame(V(0, 0, 0), X, Z, -Y)
            deco(p, 'white', Shape().box(V(-0.2, -0.12, 0), V(0.2, 0.12, 0.016), 0.004, fr))
            q, w = Shape(), Shape()
            tortoise_sign(q, w, fr @ Matrix.Translation(V(-0.1, -0.03, 0.018)), 0.065)
            decal(deco(p, 'scute', q))
            decal(deco(p, 'hide', w))
            decal(deco(p, 'red', K.heart(Shape(), fr @ Matrix.Translation(V(0.115, 0.0, 0.017)), 0.05, 0.004)))
    # ----- third
    snail('third', V(-2.95, -0.35, TZ + 0.007), turf_at(-2.95, -0.35), 82, 'snail_b', 'three', 1.0)
    # ----- first prize: a lettuce
    x, y = 2.22, -2.08
    p, d = stand('podium', 'white', x, y, (0.3, 0.22), 0.3, lambda q: q.box(V(-0.3, -0.22, 0), V(0.3, 0.22, 0.3), 0.02), turn=0, at=False)
    fr = at_(V(x, y, TZ + 0.007), 0) @ facing(V(0, -0.221, 0.155), -Y)
    d('gold', lambda q: q.cyl(V(0, -0.22, 0.155), 0.12, 0.024, axis=Y, seg=22, bev=0.005))
    scr(p, fr @ V(0, 0, 0.013), -Y, True)

    def lettuce(q):
        q.blob(V(0, 0, 0.19), (0.15, 0.15, 0.16), seg=14, rings=9)
    c = at_(V(x, y, TZ + 0.007), 0) @ V(0, 0, 0.307)
    l_, d = thing('prize', 'lettuce_b', c, (0.18, 0.18), 0.4, lettuce, p, turn=0, at=(0, 0, 0.415))

    def leaves(q, n, r0, zz, lean, w, ph):
        for k in range(n):
            a = 2 * PI * k / n + ph
            e, t_ = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
            K.sheet(q, [[V(0, 0, 0.03) + e * (r0 * (0.35 + lean * v)) + Z * (zz * v ** 0.8 - 0.05 * v * v) + t_ * u * w * math.sin(0.5 + v * 2.2) + e * (0.025 * math.sin(u * 9 + k) * v - 0.05 * u * u) for u in span(-1, 1, 6)] for v in span(0, 1, 5)], 0.008)
    d('lettuce', lambda q: leaves(q, 7, 0.2, 0.3, 0.95, 0.12, 0.2))
    d('lettuce_b', lambda q: leaves(q, 6, 0.16, 0.36, 0.7, 0.1, 0.7))
    d('ribbon', lambda q: q.cyl(V(0, 0, 0.385), 0.155, 0.035, seg=20, bev=0.01) and [q.blob(V(k * 0.08, -0.13, 0.4), (0.075, 0.03, 0.045), seg=10, rings=7) for k in (-1, 1)])


# ===================================================================== under the ground =====================================================================
def mole(d, k=1.0, hat=None):
    d('mole_b', lambda q: [q.blob(V(0, -0.19, 0.4) * k, (0.026 * k,) * 3, seg=8, rings=6)] + [q.blob(V(s * 0.16, -0.14, 0.24) * k, (0.06 * k, 0.035 * k, 0.05 * k), seg=9, rings=6) for s in (-1, 1)] + [q.blob(V(s * 0.06, -0.06, 0.02) * k, (0.045 * k, 0.08 * k, 0.025 * k), seg=8, rings=5) for s in (-1, 1)])
    d('black', lambda q: [K.torus(q, V(s * 0.042, -0.115, 0.46) * k, 0.032 * k, 0.006 * k, axis=Y, seg=14, ring=4) for s in (-1, 1)])
    d('glass', lambda q: [q.cyl(V(s * 0.042, -0.115, 0.46) * k, 0.03 * k, 0.006, axis=Y, seg=12) for s in (-1, 1)])


MOLE = lambda q: K.blend(q, [(V(0, 0.02, 0.18), (0.135, 0.12, 0.18)), (V(0, 0.0, 0.42), (0.1, 0.1, 0.1)), (V(0, -0.11, 0.4), (0.05, 0.075, 0.045))], 0.03)  # noqa: E731


def underground():
    # ----- the bookmaker
    s, _ = SOIL[0, 0]
    u0, _u1, v0, _v1 = BETS
    zf, y = v0 + 0.007, GY0 + 0.24
    x = lambda u: GX0 + u0 + u  # noqa: E731
    def board(q):
        q.box(V(-0.26, 0.1, 0.0), V(-0.22, 0.14, 0.62), 0.004).box(V(0.22, 0.1, 0.0), V(0.26, 0.14, 0.62), 0.004).box(V(-0.26, 0.06, 0.2), V(0.26, 0.11, 0.62), 0.01).box(V(-0.27, -0.06, 0), V(0.27, 0.2, 0.04), 0.01)
    p, g, d = den(s, 'odds', 'wood_b', V(x(0.48), y, zf), 0.26, 0.17, board, 6, 0.62)
    d('black', lambda q: q.box(V(-0.235, 0.05, 0.225), V(0.235, 0.065, 0.6), 0.004))
    d('gold', lambda q: q.cyl(V(0, -0.1, 0.17), 0.135, 0.06, axis=Y, seg=22, bev=0.01).cyl(V(0, 0.0, 0.17), 0.05, 0.2, axis=Y, seg=10))
    fr = g @ facing(V(0, 0.05, 0.41), -Y)
    q, w = Shape(), Shape()
    tortoise_sign(q, w, fr @ Matrix.Translation(V(-0.165, -0.12, 0.002)), 0.045)
    decal(deco(p, 'star', q))
    decal(deco(p, 'hide_c', w))
    decal(deco(p, 'hare', hare_sign(Shape(), fr @ Matrix.Translation(V(-0.16, 0.06, 0.002)), 0.042)))
    K.text(B, p, 'white', '1:1', fr @ Matrix.Translation(V(0.07, 0.09, 0.001)), 0.09, 0.004)
    K.text(B, p, 'white', '99:1', fr @ Matrix.Translation(V(0.075, -0.1, 0.001)), 0.09, 0.004)
    p, g, d = den(s, 'bookmaker', 'mole', V(x(1.18), y, zf), 0.24, 0.17, MOLE, 0, 0.62)
    mole(d)
    d('wood', lambda q: q.box(V(-0.25, -0.16, 0.0), V(0.25, -0.1, 0.29), 0.01).box(V(-0.27, -0.18, 0.28), V(0.27, -0.03, 0.31), 0.008).cyl(V(0, -0.165, 0.17), 0.135, 0.03, axis=Y, seg=20, bev=0.006))
    d('green', lambda q: q.cyl(V(0, -0.0, 0.5), 0.125, 0.012, seg=20).cyl(V(0, 0.01, 0.54), 0.09, 0.09, seg=18, bev=0.012))
    d('gold', lambda q: [q.cyl(V(0.15 + 0.004 * (k % 3), -0.1, 0.318 + 0.013 * k), 0.032, 0.011, seg=12) for k in range(7)] + [q.cyl(V(-0.17, -0.1, 0.318 + 0.013 * k), 0.032, 0.011, seg=12) for k in range(3)])
    # the only one who put money on the tortoise
    p, g, d = den(s, 'winner', 'gold', V(x(1.82), y, zf), 0.2, 0.17, lambda q: [q.cyl(V(RND.uniform(-0.15, 0.15), RND.uniform(-0.05, 0.2), 0.012 + 0.016 * k), 0.05, 0.014, seg=12, axis=V(RND.uniform(-0.2, 0.2), RND.uniform(-0.2, 0.2), 1)) for k in range(18)] + [q.cyl(V(0, -0.12, 0.17), 0.145, 0.06, axis=Y, seg=22, bev=0.01)], -6, 0.62)
    mm = lambda q: K.blend(q, [(V(0, 0.05, 0.36), (0.075, 0.07, 0.09)), (V(0, 0.03, 0.5), (0.065, 0.065, 0.06)), (V(0, -0.03, 0.49), (0.03, 0.045, 0.028))], 0.025) and [q.tube([V(k * 0.06, 0.03, 0.4), V(k * 0.13, 0.0, 0.52)], [0.022, 0.018], seg=7) for k in (-1, 1)] + [q.blob(V(k * 0.06, 0.05, 0.565), (0.045, 0.014, 0.045), seg=10, rings=6) for k in (-1, 1)]  # noqa: E731
    d('mouse', mm)
    d('ear', lambda q: [q.blob(V(k * 0.06, 0.04, 0.565), (0.032, 0.012, 0.032), seg=9, rings=6) for k in (-1, 1)] + [q.blob(V(0, -0.075, 0.495), (0.012,) * 3, seg=6, rings=5)])
    d('black', lambda q: [q.blob(V(k * 0.028, -0.025, 0.52), (0.009,) * 3, seg=6, rings=5) for k in (-1, 1)])
    # those who are less happy
    p, g, d = den(s, 'losers', 'mouse', V(x(2.38), y, zf), 0.22, 0.17, lambda q: [K.blend(q, [(V(a, 0.05, 0.14), (0.085, 0.08, 0.13)), (V(a, 0.0, 0.32), (0.07, 0.07, 0.065)), (V(a, -0.06, 0.3), (0.032, 0.045, 0.03))], 0.025) for a in (-0.11, 0.12)] and [q.blob(V(a + k * 0.06, 0.02, 0.375), (0.045, 0.014, 0.045), seg=10, rings=6) for a in (-0.11, 0.12) for k in (-1, 1)], -12, 0.46)
    d('paper', lambda q: q.cyl(V(0.0, -0.13, 0.17), 0.135, 0.02, axis=Y, seg=20))
    d('hare', lambda q: hare_sign(q, facing(V(0.0, -0.143, 0.15), -Y), 0.055), True)
    d('black', lambda q: [q.blob(V(a + k * 0.03, -0.055, 0.34), (0.009,) * 3, seg=6, rings=5) for a in (-0.11, 0.12) for k in (-1, 1)])
    d('drop', lambda q: [q.blob(V(a + k * 0.045, -0.08, 0.27), (0.012, 0.012, 0.02), seg=6, rings=5) for a in (-0.11, 0.12) for k in (-1, 1)])
    # ----- two moles and a short cut (they are digging the wrong way)
    s, _ = SOIL[1, 0]
    x = lambda u: SX + G + MOLES[0] + u  # noqa: E731
    p, g, d = den(s, 'digger', 'mole', V(x(0.42), y, zf), 0.22, 0.19, MOLE, -28, 0.62)
    mole(d)
    d('yolk', lambda q: q.blob(V(0, 0.0, 0.5), (0.11, 0.115, 0.075), seg=14, rings=8).cyl(V(0, -0.13, 0.19), 0.135, 0.05, axis=Y, seg=18, bev=0.02))
    d('lamp', lambda q: q.cyl(V(0, -0.11, 0.53), 0.03, 0.03, axis=Y, seg=12))
    d('wood', lambda q: q.tube([V(-0.05, -0.18, 0.32), V(-0.27, -0.12, 0.55)], [0.014, 0.014], seg=6))
    d('steel', lambda q: q.tube(*K.flowing([V(-0.33, -0.2, 0.46), V(-0.27, -0.12, 0.56), V(-0.2, 0.0, 0.56)], [0.008, 0.024, 0.008], 3), seg=6))

    def cart(q):
        q.prism([V(-0.23, -0.14, 0.13), V(0.23, -0.14, 0.13), V(0.27, -0.14, 0.38), V(-0.27, -0.14, 0.38)], Y * 0.34, 0.012)
    p, g, d = den(s, 'cart', 'iron', V(x(1.05), y, zf), 0.25, 0.25, cart, 4, 0.5)
    d('steel', lambda q: [q.cyl(V(a, b, 0.08), 0.075, 0.03, axis=Y, seg=16, bev=0.006) for a in (-0.14, 0.14) for b in (-0.13, 0.18)] + [q.box(V(-0.33, b - 0.012, 0), V(0.33, b + 0.012, 0.012), 0) for b in (-0.13, 0.18)])
    d('red', lambda q: q.cyl(V(0, -0.145, 0.25), 0.12, 0.024, axis=Y, seg=20, bev=0.006))
    d('soil_c', lambda q: [q.blob(V(RND.uniform(-0.18, 0.18), RND.uniform(-0.06, 0.13), RND.uniform(0.36, 0.44)), (RND.uniform(0.06, 0.1),) * 3, seg=7, rings=5) for _ in range(13)])
    p, g, d = den(s, 'map_reader', 'mole', V(x(1.72), y, zf), 0.22, 0.24, MOLE, 10, 0.62)
    mole(d)
    d('cloth', lambda q: q.blob(V(0, 0.0, 0.5), (0.11, 0.115, 0.075), seg=14, rings=8))
    d('lamp', lambda q: q.cyl(V(0, -0.11, 0.53), 0.03, 0.03, axis=Y, seg=12))
    fr = g @ facing(V(0, -0.15, 0.24), -Y)
    deco(p, 'paper', Shape().box(V(-0.2, -0.13, 0), V(0.2, 0.13, 0.012), 0, fr))
    q = Shape()
    for k in range(8):
        a, b = -0.15 + 0.035 * k, -0.05 + 0.05 * math.sin(k * 0.8)
        q.box(V(a, b, 0.012), V(a + 0.02, b + 0.01, 0.015), 0, fr)
    for r in (0.7, -0.7):
        q.box(V(-0.035, -0.007, 0.012), V(0.035, 0.007, 0.0155), 0, fr @ Matrix.Translation(V(0.15, 0.045, 0)) @ Matrix.Rotation(r, 4, 'Z'))
    decal(deco(p, 'red', q))
    def sign(q):
        q.cyl(V(0, 0.05, 0.3), 0.025, 0.6, seg=8).box(V(-0.16, -0.06, 0), V(0.16, 0.18, 0.05), 0.01)
        q.prism([V(-0.17, 0.0, 0.34), V(0.12, 0.0, 0.34), V(0.2, 0.0, 0.43), V(0.12, 0.0, 0.52), V(-0.17, 0.0, 0.52)], Y * 0.03, 0.006)
    p, g, d = den(s, 'signpost', 'wood', V(x(2.32), y, zf), 0.19, 0.17, sign, -6, 0.6)
    d('wood_b', lambda q: q.cyl(V(0, -0.1, 0.17), 0.14, 0.1, axis=Y, seg=20, bev=0.01))
    fr = g @ facing(V(-0.02, -0.001, 0.43), -Y)
    a, b = Shape(), Shape()
    for i in range(6):
        for j in range(3):
            (a, b)[(i + j) % 2].box(V(-0.12 + 0.036 * i, -0.054 + 0.036 * j, 0), V(-0.084 + 0.036 * i, -0.018 + 0.036 * j, 0.003), 0, fr)
    decal(deco(p, 'white', a))
    decal(deco(p, 'black', b))
    # ----- it runs in the family
    s, _ = SOIL[0, 1]
    yb = GY1 - 0.24
    x = lambda u: SX - G - HARES[0] - u  # noqa: E731
    for k, (u, m, sz) in enumerate(((0.45, 'red', 0.92), (1.18, 'cloth', 0.8), (1.86, 'green', 0.7))):
        def bed(q):
            q.box(V(-0.29, -0.12, 0.05), V(0.29, 0.22, 0.13), 0.01).box(V(-0.32, -0.13, 0), V(-0.28, 0.23, 0.36), 0.015).box(V(0.28, -0.13, 0), V(0.32, 0.23, 0.22), 0.015)
        p, g, d = den(s, 'bed', 'wood_b', V(x(u), yb, zf), 0.3, 0.2, bed, 180, 0.42)
        d('white', lambda q: q.box(V(-0.27, -0.11, 0.12), V(0.27, 0.21, 0.18), 0.02).box(V(-0.26, -0.06, 0.17), V(-0.1, 0.18, 0.23), 0.025))
        d(m, lambda q: K.blend(q, [(V(0.08, 0.05, 0.2), (0.2, 0.15, 0.1))], 0.03) and q.cyl(V(0.06, -0.13, 0.2), 0.135, 0.05, axis=Y, seg=20, bev=0.02))
        hare_head(d, Matrix.Translation(V(-0.17, 0.05, 0.3)) @ Matrix.Rotation(-0.55, 4, 'Y'), k=sz)
    p, g, d = den(s, 'night_table', 'wood', V(x(2.4), yb, zf), 0.18, 0.17, lambda q: q.box(V(-0.17, -0.1, 0), V(0.17, 0.18, 0.31), 0.012), 176, 0.36)
    d('wood_b', lambda q: q.cyl(V(0, -0.105, 0.17), 0.13, 0.03, axis=Y, seg=20, bev=0.006))
    d('gold', lambda q: [q.cyl(V(a, 0.05, 0.36), 0.05, 0.1, seg=14, bev=0.008) for a in (-0.09, 0.08)])
    # ----- the worms have a race as well
    s, _ = SOIL[1, 1]
    ym = lambda u: SY + G + WORMS[0] + u  # noqa: E731
    zf = WORMS[2] + 0.007
    xb = GX1 - 0.24
    for k, (u, m) in enumerate(((0.33, 'ribbon'), (0.86, 'cloth'))):
        pts = [V(-0.2, 0.12, 0.035), V(-0.12, 0.05, 0.05), V(-0.03, -0.02, 0.17), V(0.04, -0.03, 0.05), V(0.12, -0.05, 0.05), V(0.16, -0.08, 0.2), V(0.12, -0.1, 0.32)]
        p, g, d = den(s, 'worm', 'worm', V(xb, ym(u), zf), 0.2, 0.17, lambda q: q.tube(*K.flowing(pts, [0.02, 0.04, 0.046, 0.046, 0.046, 0.045, 0.045], 4), seg=10).blob(V(0.12, -0.11, 0.345), (0.05, 0.055, 0.052), seg=12, rings=8), 90, 0.42)  # noqa: B023
        d(m, lambda q: K.torus(q, V(0.12, -0.105, 0.37), 0.045, 0.014, axis=V(0, 0.2, 1), seg=16, ring=6))
        d('bib', lambda q: q.cyl(V(-0.02, -0.12, 0.17), 0.14, 0.03, axis=Y, seg=20, bev=0.006))
        K.text(B, p, 'ink', 'AB'[k], g @ facing(V(-0.02, -0.136, 0.17), -Y), 0.14, 0.004, 0.005)
        d('white', lambda q: [q.blob(V(0.12 + e * 0.022, -0.155, 0.36), (0.017,) * 3, seg=7, rings=5) for e in (-1, 1)])
        d('black', lambda q: [q.blob(V(0.12 + e * 0.022, -0.17, 0.361), (0.008,) * 3, seg=6, rings=4) for e in (-1, 1)])

    # their finish is a match with a flag
    p, g, d = den(s, 'worm_finish', 'wood', V(xb, ym(1.39), zf), 0.15, 0.17, lambda q: q.box(V(-0.012, 0.03, 0), V(0.012, 0.054, 0.46), 0.003).box(V(-0.12, -0.05, 0), V(0.12, 0.15, 0.03), 0.008).cyl(V(0, -0.1, 0.17), 0.135, 0.1, axis=Y, seg=20, bev=0.01), 90, 0.46)
    fr = g @ facing(V(0.012, 0.03, 0.37), -Y)
    a, b = Shape(), Shape()
    for i in range(4):
        for j in range(3):
            (a, b)[(i + j) % 2].box(V(0.04 * i, -0.02 + 0.04 * j, 0.004 * math.sin(i * 2)), V(0.04 * i + 0.04, 0.02 + 0.04 * j, 0.008 + 0.004 * math.sin(i * 2)), 0, fr)
    deco(p, 'white', a)
    deco(p, 'black', b)


ground()
legs()
belly()
home()
shell()
neck()
head()
arch()
hare()
officials()
public()
underground()
B.join()
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.34, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, edge=0.12, grime=0.08, base=0.96, grain={'wood': ((9, 9, 1.5), 0.12)})
B.save(ROOT, 'turtle')
