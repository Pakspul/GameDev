"""The arcade cabinet for Unscrew's realism mode: the cabinet of the 3D view (models/machines.js), remade in Blender. An
upright machine from the early eighties on a patterned carpet, with its own game, Nova Run, on the screen. Inside is
what's inside a real one: a picture tube, a circuit board, a power supply, a transformer and a box full of coins.

Builds the scene from scratch, saves blender/unscrew/arcade.blend and exports games/unscrew/real/arcade.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/arcade.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: the front is a chain of covers. The coin plates hide the coin door's screws, the door the front
panel's, the glass the bezel's, the bezel the picture tube's; the joystick and the buttons hide those of the control
panel. The sides and the back hide the wooden frame, and once they're off you can get at the electronics.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, frame  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1982)


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
FRONT, LEFT, RIGHT, BACK = V(0, -1, 0), V(-1, 0, 0), V(1, 0, 0), V(0, 1, 0)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow
B = K.Build({
    'carpet': ('#3a2f78', 1.0), 'neon_a': ('#ff4fa3', 0.9, 0.0, 0.35), 'neon_b': ('#35d6e8', 0.9, 0.0, 0.35), 'neon_c': ('#ffc93c', 0.9, 0.0, 0.35),
    'side': ('#3a45b8', 0.45), 'art_a': ('#ff7a3d', 0.5), 'art_b': ('#ffc93c', 0.5), 'art_c': ('#ff4f8b', 0.5), 'art_d': ('#1d1f57', 0.5), 'white': ('#fff6e6', 0.5),
    'molding': ('#ffc93c', 0.35), 'black': ('#2a2b38', 0.55), 'panel': ('#383a4d', 0.6), 'steel': ('#b4bac8', 0.4, 0.35), 'chrome': ('#e8ebf2', 0.22, 0.45),
    'marquee': ('#ff5a4a', 0.4, 0.0, 0.85), 'marquee_b': ('#ffd84f', 0.4, 0.0, 1.0), 'letters': ('#fffbe8', 0.4, 0.0, 1.0), 'tube': ('#fff3d0', 0.4, 0.0, 1.0),
    'glass': ('#0e1230', 0.08, 0.0, 0.3), 'pix_a': ('#4fe3ff', 0.4, 0.0, 1.0), 'pix_b': ('#ff5fb0', 0.4, 0.0, 1.0), 'pix_c': ('#ffe04f', 0.4, 0.0, 1.0), 'pix_d': ('#7dff8a', 0.4, 0.0, 1.0),
    'red': ('#e8383d', 0.25), 'yellow': ('#ffc82e', 0.25), 'blue': ('#2f8cff', 0.25), 'green': ('#3ccf6a', 0.25), 'coin_lit': ('#ff5a3c', 0.4, 0.0, 0.8),
    'wood': ('#c79a68', 0.7), 'ply': ('#a97d50', 0.8), 'pcb': ('#1f8a55', 0.45), 'chip': ('#23252e', 0.4), 'gold': ('#f0b93c', 0.3, 0.45), 'copper': ('#c8743c', 0.35, 0.7),
    'crt': ('#39404f', 0.2, 0.2), 'cone': ('#565d6e', 0.4), 'vinyl': ('#d8323f', 0.4), 'gum': ('#cfe9f5', 0.15), 'paper': ('#fff3e0', 0.7), 'popcorn': ('#ffe9a8', 0.95),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor

# ----- the plan -----
G = 0.3                  # top of the carpet
W = 1.2                  # half the width between the sides
T = 0.22                 # thickness of a side
# the side panel's outline as (y, z), from the back foot over the top to the front foot
SIDE = [(1.62, G), (1.62, 6.62), (1.35, 6.92), (-0.95, 6.92), (-1.22, 6.7), (-1.06, 5.85), (-0.17, 5.3), (-0.76, 3.68),
        (-1.78, 3.32), (-1.96, 3.12), (-1.9, 2.86), (-1.16, 2.5), (-1.16, G)]


def fillet(pts, r, n=5):
    """Round the corners of a flat outline of 2D points."""
    out = []
    m = len(pts)
    for i, p in enumerate(pts):
        p = Vector(p)
        a, b = Vector(pts[i - 1]) - p, Vector(pts[(i + 1) % m]) - p
        k = min(r, a.length * 0.4, b.length * 0.4)
        if p.y <= G + 1e-6:
            k = 0.02
        a, b = p + a.normalized() * k, p + b.normalized() * k
        for t in range(n + 1):
            u = t / n
            out.append((1 - u) ** 2 * a + 2 * u * (1 - u) * p + u * u * b)
    return out


def curve(P, n=5):
    """A smooth line through the points P (Catmull-Rom), n steps from each to the next."""
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]


def offset(pts, d):
    """Move a closed outline outwards by d (the outline runs back foot, top, front foot)."""
    out = []
    m = len(pts)
    for i, p in enumerate(pts):
        t = (pts[(i + 1) % m] - pts[i - 1]).normalized()
        out.append(p + Vector((t.y, -t.x)) * d)
    return out


def plane(y0, z0, y1, z1, inset):
    """A frame on the slope between two points of the outline: x across, y from the first to the second point, z out of the
    cabinet, set inset deep. Returns it with the slope's length; the origin is its middle."""
    e = V(0, y1 - y0, z1 - z0)
    n = X.cross(e.normalized())
    return frame(V(0, (y0 + y1) / 2, (z0 + z1) / 2) - n * inset, X, e.normalized(), n), e.length


F_MARQ, L_MARQ = plane(-1.06, 5.85, -1.22, 6.7, 0.06)
# steep enough that a screw in it doesn't look straight down at the carpet: the game drops those
F_SPK, L_SPK = plane(-0.17, 5.3, -1.06, 5.85, 0.05)
F_SCR, L_SCR = plane(-0.76, 3.68, -0.17, 5.3, 0.12)
F_DECK, L_DECK = plane(-1.78, 3.32, -0.76, 3.68, 0.03)


def nrm(fr):
    return fr.to_3x3() @ Z


def bolts(host, fr, pts):
    for x, y in pts:
        scr(host, fr @ V(x, y, 0), nrm(fr))


def bitmap(sh, rows, fr, x, y, px, z0, z1):
    """Pixel art: rows of characters, anything but a dot is a pixel; (x, y) is its top left corner."""
    for r, row in enumerate(rows):
        k = 0
        while k < len(row):
            if row[k] == '.':
                k += 1
                continue
            e = k
            while e < len(row) and row[e] != '.':
                e += 1
            sh.box((x + k * px, y - (r + 1) * px + px * 0.1, z0), (x + e * px - px * 0.1, y - r * px, z1), 0, fr)
            k = e


SHIP = ('....x....', '...xxx...', '...xxx...', '..xx.xx..', '.xxxxxxx.', 'xxxxxxxxx', 'xx.xxx.xx', 'x...x...x')
UFO = ('...xxxx...', '..x.xx.x..', '.xxxxxxxx.', 'x.xx..xx.x', '..x....x..')
ROCK = ('.xxx.', 'xxxxx', 'xx.xx', 'xxxxx', '.xxx.')


# ===================================================================== the carpet =====================================================================
def carpet():
    pts = []
    for sx, sy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for i in range(8):
            a = math.radians(a0 + 90 * i / 7)
            pts.append(V(sx * 2.8 + 0.5 * math.cos(a), sy * 2.8 + 0.5 * math.sin(a), 0))
    g = part('carpet', 'carpet', Shape().prism(pts, (0, 0, G)), static=True, bev=0.06, seg=3)
    # the carpet every arcade had: squiggles, triangles and rings
    sh = {k: Shape() for k in ('neon_a', 'neon_b', 'neon_c')}
    keys, spots = list(sh), []
    for _ in range(900):
        x, y = RND.uniform(-2.95, 2.95), RND.uniform(-2.95, 2.95)
        if any((x - a) ** 2 + (y - b) ** 2 < 0.5 for a, b in spots) or (abs(x) < 1.35 and -1.0 < y < 1.5):
            continue
        spots.append((x, y))
        s, a = sh[keys[len(spots) % 3]], RND.uniform(0, 6.28)
        d, e = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        c, kind = V(x, y, G + 0.003), len(spots) * 7 % 4
        if kind == 0:
            P = [c + d * (0.42 * (i / 14 - 0.5)) + e * 0.06 * math.sin(i * 0.95) for i in range(15)]
            for p, q in zip(P, P[1:]):
                u = (q - p).normalized()
                s.box((-0.008, -0.02, -0.004), ((q - p).length + 0.008, 0.02, 0.004), 0, frame(p, u, Z.cross(u), Z))
        elif kind == 1:
            tri = [c + (d * math.cos(k * 2.094) + e * math.sin(k * 2.094)) * 0.15 for k in range(3)]
            for p, q in zip(tri, tri[1:] + tri[:1]):
                u = (q - p).normalized()
                s.box((-0.01, -0.017, -0.004), ((q - p).length + 0.01, 0.017, 0.004), 0, frame(p, u, Z.cross(u), Z))
        elif kind == 2:
            K.torus(s, c - Z * 0.012, 0.11, 0.018, seg=20, ring=5)
        else:
            for k in range(3):
                s.cyl(c + d * (k - 1) * 0.14, 0.035, 0.008, seg=10)
    for k, s in sh.items():
        deco(g, k, s)['decal'] = 1


# ===================================================================== the cabinet =====================================================================
def skeleton():
    fl = part('floor_board', 'ply', Fine().box((-W + 0.01, -0.88, G + 0.02), (W - 0.01, 1.44, G + 0.2), step=0.3), bev=0.012, seg=1)
    f = Fine()
    for s in (-1, 1):
        a, b = sorted((s * 0.98, s * W))
        f.box((a, 1.1, G + 0.19), (b, 1.48, 6.76), step=0.35).box((a, -0.86, G + 0.19), (b, -0.5, 2.9), step=0.35)
        f.box((a + 0.01, -0.6, 2.7), (b - 0.002, 1.2, 3.05), step=0.35).box((a + 0.01, -0.62, 6.35), (b - 0.002, 1.2, 6.74), step=0.35)
    f.box((-1.0, 1.12, 6.4), (1.0, 1.47, 6.755), step=0.35).box((-1.0, 1.2, 0.6), (1.0, 1.46, 0.9), step=0.35).box((-1.0, -0.6, 6.4), (1.0, -0.4, 6.735), step=0.35)
    fr = part('frame', 'wood', f, bev=0.02, seg=1)
    for s, n in ((-1, LEFT), (1, RIGHT)):
        for y, z in ((1.29, 1.5), (1.29, 4.9), (0.3, 2.88), (-0.68, 1.6), (0.2, 6.55), (1.29, 3.4), (1.29, 6.0)):
            anchor(fr, V(s * W, y, z), n)
    return fl, fr


def sides():
    out = {}
    pts = fillet(SIDE, 0.14)
    for s, nm, n in ((-1, 'left', LEFT), (1, 'right', RIGHT)):
        x0, x1 = s * (W + 0.002), s * (W + T)
        sh = Fine()
        sh.px.prism([V(x0, *p) for p in pts], X * (x1 - x0))
        sh.look(lambda q: q.prism([V(x0, *p) for p in pts], X * (x1 - x0)))
        # cut the big flat face up, so the baked shading has something to hold on to
        import bmesh
        for ax, lo, hi in ((1, -1.9, 1.6), (2, G, 6.9)):
            m = int((hi - lo) / 0.3)
            for k in range(1, m):
                c, no = V(0, 0, 0), V(0, 0, 0)
                c[ax], no[ax] = lo + (hi - lo) * k / m, 1
                bmesh.ops.bisect_plane(sh.bm, geom=list(sh.bm.verts) + list(sh.bm.edges) + list(sh.bm.faces), dist=1e-6, plane_co=c, plane_no=no)
        p = out[nm] = part(f'side_{nm}', 'side', sh, bev=0.02)
        # the yellow edge strip
        big = offset(pts, 0.028)
        xm0, xm1 = s * (W + 0.05), s * (W + T - 0.05)
        ed = Shape().prism([V(xm0, *q) for q in big], X * (xm1 - xm0))
        deco(p, 'molding', ed)
        side_art(p, s, n)
        for y, z in ((1.2, 0.95), (-0.72, 0.95), (1.2, 2.55), (-0.95, 3.1), (1.2, 4.35), (1.2, 6.45), (-0.6, 6.45), (0.32, 5.3), (1.3, 5.5), (0.25, 0.75), (0.3, 6.45)):
            scr(p, V(x1, y, z), n)
    return out


def side_art(p, s, n):
    """The painted side: a rocket tearing out of a sunset, over a grid of hills. Flat pieces in layers, each a hair higher."""
    x = s * (W + T)
    lay = {}

    def poly(m, pts, k):
        lay.setdefault(m, Shape()).prism([V(x + s * 0.002 * k, *q) for q in pts], X * s * 0.004)
    sun = (0.42, 3.55)
    for i, (r, m) in enumerate(((1.02, 'art_c'), (0.82, 'art_a'), (0.6, 'art_b'))):
        # a sun in slats: thinner towards the bottom, as on every poster of its time
        z = -r
        k = 0
        while z < r - 0.01:
            h = 0.045 + 0.11 * max(0, (z + r) / (2 * r))
            gap = max(0.0, 0.05 * (1 - (z + r) / (1.1 * r)))
            z1 = min(r, z + h)
            pts = []
            for t in range(5):
                zz = z + (z1 - z) * t / 4
                pts.append((sun[0] + math.sqrt(max(0, r * r - zz * zz)), sun[1] + zz))
            for t in range(4, -1, -1):
                zz = z + (z1 - z) * t / 4
                pts.append((sun[0] - math.sqrt(max(0, r * r - zz * zz)), sun[1] + zz))
            if z1 - z > 0.012:
                poly(m, pts, i * 2)
            z = z1 + gap
            k += 1
    # hills below, and stripes that sweep up to the marquee
    hills = [(1.5, G + 0.12)] + [(1.5 - 2.52 * t / 18, 1.75 + 0.42 * math.sin(t * 0.8 + 0.6) * (0.4 + t / 30)) for t in range(19)] + [(-1.02, G + 0.12)]
    poly('art_d', hills, 1)
    for k, m in enumerate(('art_c', 'art_a', 'art_b')):
        a, b = [], []
        for t in range(17):
            u = t / 16
            y, z = 1.5 - 2.5 * u, 0.62 + k * 0.17 + 0.75 * u ** 2.2
            a.append((y, z))
            b.append((y, z + 0.11))
        poly(m, a + b[::-1], 3)
    # the rocket, flying up and to the front
    c, a = Vector((0.3, 4.1)), math.radians(118)
    d, e = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))

    def R(u, v):
        return tuple(c + d * u + e * v)
    poly('art_b', [R(-0.62, -0.13), R(-1.35, 0.0), R(-0.62, 0.13)], 7)
    poly('art_a', [R(-0.62, -0.07), R(-1.05, 0.0), R(-0.62, 0.07)], 9)
    for v in (-1, 1):
        poly('art_c', [R(-0.2, v * 0.16), R(-0.72, v * 0.44), R(-0.66, v * 0.12)], 7)
    body = [R(u, 0.22 * math.sin(math.pi * min(1, (0.95 - u) / 1.55 * 0.92 + 0.0)) ** 0.75) for u in [0.95 - 1.55 * t / 14 for t in range(15)]]
    body += [R(u, -0.22 * math.sin(math.pi * min(1, (0.95 - u) / 1.55 * 0.92)) ** 0.75) for u in [0.95 - 1.55 * t / 14 for t in range(14, 0, -1)]]
    poly('white', body, 9)
    poly('art_c', [q for q in [R(0.95, 0), R(0.72, 0.125), R(0.62, 0.16), R(0.62, -0.16), R(0.72, -0.125)]], 11)
    poly('side', [R(0.25 + 0.12 * math.cos(t * math.pi / 9), 0.12 * math.sin(t * math.pi / 9)) for t in range(18)], 11)
    poly('art_b', [R(0.25 + 0.075 * math.cos(t * math.pi / 9), 0.075 * math.sin(t * math.pi / 9)) for t in range(18)], 13)
    for y, z, r in ((-0.35, 5.9, 0.13), (0.85, 5.8, 0.17), (0.75, 6.5, 0.1), (-0.05, 6.35, 0.08), (1.3, 5.15, 0.09), (-0.15, 2.5, 0.08), (0.2, 5.75, 0.06)):
        poly('white', [(y + (r if t % 2 == 0 else r * 0.38) * math.sin(t * math.pi / 5), z + (r if t % 2 == 0 else r * 0.38) * math.cos(t * math.pi / 5)) for t in range(10)], 5)
    for m, sh in lay.items():
        deco(p, m, sh)['decal'] = 1


def back_and_top(fr):
    lo = part('back_lower', 'panel', Fine().box((-W + 0.03, 1.48, G + 0.06), (W - 0.03, 1.63, 3.28), step=0.3), bev=0.02)
    hi = part('back_upper', 'panel', Fine().box((-W + 0.03, 1.48, 3.3), (W - 0.03, 1.63, 6.74), step=0.3), bev=0.02)
    v = Shape()
    for z0, k in ((2.2, 7), (5.05, 9)):
        for i in range(k):
            v.box((-0.62, 1.6, z0 + i * 0.095), (0.62, 1.67, z0 + i * 0.095 + 0.05), 0.012)
    sl = Shape()
    for z0, k in ((2.16, 7), (5.01, 9)):
        sl.box((-0.7, 1.6, z0), (0.7, 1.638, z0 + k * 0.095 + 0.04), 0.01)
    deco(lo, 'black', sl)
    deco(lo, 'panel', v)
    # a lock, a serial plate and a warning triangle
    deco(lo, 'chrome', Shape().cyl(V(0, 1.645, 3.0), 0.075, 0.04, axis=Y, seg=18, bev=0.008).box((-0.012, 1.66, 2.96), (0.012, 1.672, 3.04), 0))
    deco(lo, 'steel', Shape().box((-0.95, 1.62, 1.35), (-0.4, 1.642, 1.7), 0.006))
    lt = Shape()
    for i, w in enumerate((0.42, 0.3, 0.36)):
        lt.box((-0.9, 1.64, 1.6 - i * 0.09), (-0.9 + w, 1.646, 1.63 - i * 0.09), 0)
    deco(lo, 'black', lt)
    deco(lo, 'yellow', Shape().prism([V(0.72 + 0.24 * math.sin(a), 1.628, 1.5 + 0.24 * math.cos(a)) for a in (0, 2.094, 4.189)], Y * 0.012, 0.0))
    deco(lo, 'black', Shape().prism([V(0.745, 1.64, 1.64), V(0.69, 1.64, 1.49), V(0.725, 1.64, 1.49), V(0.7, 1.64, 1.38), V(0.77, 1.64, 1.53), V(0.735, 1.64, 1.53)], Y * 0.006))
    for x in (-0.85, 0.85):
        for z in (0.85, 1.75, 2.75):
            scr(lo, V(x, 1.63, z), BACK)
        for z in (3.75, 4.85, 6.1):
            scr(hi, V(x, 1.63, z), BACK)
    for x in (-1.0, 1.0):
        for z in (1.3, 2.3, 4.3, 5.6):
            anchor(fr, V(x, 1.48, z), BACK)
    # the cable, out of the back
    deco(lo, 'black', Shape().tube(curve([V(-0.8, 1.6, 0.62), V(-0.82, 1.82, 0.56), V(-0.95, 2.05, 0.36), V(-1.4, 2.3, 0.345), V(-2.0, 2.05, 0.345), V(-2.4, 2.35, 0.345)]), [0.035] * 26, seg=8)
         .box((-2.62, 2.28, 0.31), (-2.38, 2.44, 0.43), 0.02))
    tp = part('top', 'black', Fine().box((-W + 0.02, -0.85, 6.76), (W - 0.02, 1.47, 6.9), step=0.3), bev=0.015)
    for x in (-0.85, 0.85):
        for y in (-0.45, 1.1):
            scr(tp, V(x, y, 6.9))
    anchor(fr, V(0, 1.3, 6.755))
    # a neon star on top
    c = V(0, 0.3, 6.9)
    st = Fine()
    st.box(c + V(-0.42, -0.2, 0), c + V(0.42, 0.2, 0.16))
    zc = 0.78
    star = [c + V((0.62 if k % 2 == 0 else 0.31) * math.sin(k * math.pi / 5), -0.07, zc + (0.62 if k % 2 == 0 else 0.31) * math.cos(k * math.pi / 5)) for k in range(10)]
    st.prism(star, V(0, 0.14, 0))
    p = part('topper', 'art_d', st, min_cx=0.15, bev=0.012)
    for m, k, rr in (('marquee_b', 1.0, 0.026), ('neon_a', 0.72, 0.02)):
        t = Shape()
        q = [c + V(0, -0.085, zc) + (V(v.x - c.x, 0, v.z - c.z - zc)) * k * 0.93 for v in star]
        for a, b in zip(q, q[1:] + q[:1]):
            t.tube([a, b], [rr, rr], seg=8)
            t.blob(a, (rr, rr, rr), seg=8, rings=5)
        deco(p, m, t)
    scr(p, c + V(0, -0.07, zc), FRONT, min_cx=0.15)
    scr(p, c + V(0, 0.07, zc), BACK, min_cx=0.15)
    anchor(tp, c)


def marquee():
    f, n, h = F_MARQ, nrm(F_MARQ), L_MARQ / 2
    bx = part('light_box', 'steel', Fine().box((-W + 0.02, -h + 0.04, -0.4), (W - 0.02, h - 0.05, -0.15), frame=f, step=0.25), bev=0.012, seg=1)
    tb = Shape()
    for y in (-0.16, 0.16):
        tb.cyl(f @ V(0, y, -0.13), 0.045, 1.2, axis=X, seg=12)
    deco(bx, 'tube', tb)
    deco(bx, 'black', Shape().box((-0.66, -0.23, -0.16), (-0.59, 0.23, -0.09), 0.01, f).box((0.59, -0.23, -0.16), (0.66, 0.23, -0.09), 0.01, f))
    m = part('marquee', 'marquee', Fine().box((-W + 0.01, -h + 0.02, -0.15), (W - 0.01, h - 0.02, 0), frame=f), bev=0.012, seg=1)
    # sun rays behind the name
    ray = Shape()
    for k in range(11):
        a0, a1 = math.radians(6 + k * 16), math.radians(6 + k * 16 + 8)

        def edge(a):
            c, s = math.cos(a), math.sin(a)
            r = min((W - 0.05) / max(1e-6, abs(c)), (2 * h - 0.1) / max(1e-6, s))
            return f @ V(c * r, -h + 0.05 + s * r, 0.001)
        ray.prism([f @ V(0, -h + 0.05, 0.001), edge(a0), edge(a1)], n * 0.005)
    deco(m, 'marquee_b', ray)
    base = Matrix.Translation(n * 0.006) @ f
    deco(m, 'art_d', K.letters(Shape(), 'NOVA RUN', base @ Matrix.Translation((0.02, -0.135, 0)), 0.27, 0.012, 0.028, 0.98, 0.12))
    deco(m, 'letters', K.letters(Shape(), 'NOVA RUN', base @ Matrix.Translation((0, -0.11, 0.012)), 0.27, 0.03, 0.012, 1.05, 0.12))
    st = Shape().box((-W + 0.01, -h + 0.0, -0.02), (W - 0.01, -h + 0.06, 0.03), 0.008, f).box((-W + 0.01, h - 0.06, -0.02), (W - 0.01, h, 0.03), 0.008, f)
    deco(m, 'black', st)
    al = Shape()
    for k in (-1, 0, 1):
        bitmap(al, UFO, f, k * 0.42 - 0.15, 0.3 - 0.02 * (k == 0), 0.03, 0.004, 0.03)
    deco(m, 'art_d', al)
    bolts(m, f, ((-0.97, 0.19), (0.97, 0.19)))
    for x in (-0.85, 0.85):
        anchor(bx, f @ V(x, 0, -0.15), n)


def speakers():
    f, n = F_SPK, nrm(F_SPK)
    sp = part('speaker_panel', 'black', Fine().box((-W + 0.02, -L_SPK / 2 - 0.03, -0.15), (W - 0.02, L_SPK / 2 - 0.06, 0), frame=f, step=0.2), bev=0.012)
    for x in (-0.62, 0.62):
        g = part('speaker', 'steel', Fine().cyl(f @ V(x, -0.02, 0.07), 0.28, 0.15, axis=n, seg=28), min_cx=0.1)
        rg = Shape()
        for r in (0.26, 0.2, 0.14):
            K.torus(rg, f @ V(x, -0.02, 0.147), r, 0.014, axis=n, seg=28, ring=6)
        deco(g, 'black', rg)
        scr(g, f @ V(x, -0.02, 0.146), n, min_cx=0.1)
        anchor(sp, f @ V(x, -0.02, 0), n)
    scr(sp, f @ V(0, -0.02, 0), n)


def screen():
    f, n, h = F_SCR, nrm(F_SCR), L_SCR / 2
    w = W - 0.02
    # the bezel: a dark frame that slopes in towards the picture
    bz = Fine()
    bz.px.box((-w, -h + 0.03, -0.18), (w, h - 0.02, 0), 0, f)
    ox, oy = 0.78, 0.56
    for lo, hi in (((-w, -h + 0.03), (w, -oy)), ((-w, oy), (w, h - 0.02)), ((-w, -oy - 0.01), (-ox, oy + 0.01)), ((ox, -oy - 0.01), (w, oy + 0.01))):
        bz.box((*lo, -0.18), (*hi, 0), frame=f, step=0.2, solid=False)
    b = part('bezel', 'black', bz, bev=0.014)
    for x, y in ((-0.97, 0.0), (0.97, 0.0), (-0.3, -0.7), (0.3, -0.7)):
        anchor(b, f @ V(x, y, 0), n)
    # the glass with the game behind it
    gl = part('screen_glass', 'glass', Fine().box((-w + 0.03, -h + 0.06, -0.001), (w - 0.03, h - 0.13, 0.14), frame=f), bev=0.02)
    d = {k: Shape() for k in ('pix_a', 'pix_b', 'pix_c', 'pix_d', 'art_a')}
    z0, z1, px = 0.1395, 0.144, 0.036
    for r, (m, y) in enumerate((('pix_b', 0.42), ('pix_d', 0.18))):
        for k in range(3):
            bitmap(d[m], UFO, f, -0.6 + k * 0.42 + 0.1 * r, y, px, z0, z1)
    bitmap(d['pix_a'], SHIP, f, -0.24, -0.26, px, z0, z1)
    bitmap(d['art_a'], ('.x.', 'xxx', '.x.'), f, -0.13, -0.57, px, z0, z1)
    for x, y, m in ((0.52, -0.05, 'pix_c'), (-0.62, -0.18, 'pix_c')):
        bitmap(d[m], ROCK, f, x, y, px, z0, z1)
    for x, y in ((-0.08, -0.04), (-0.08, -0.16), (0.34, -0.3), (-0.45, 0.0)):
        d['pix_c'].box((x, y, z0), (x + 0.03, y + 0.075, z1), 0, f)
    for i in range(26):
        x, y = RND.uniform(-0.8, 0.8), RND.uniform(-0.62, 0.55)
        d['pix_a'].box((x, y, z0), (x + 0.014, y + 0.014, z1), 0, f)
    K.letters(d['pix_c'], 'HI 99990', f @ Matrix.Translation((0.0, 0.55, z0)), 0.085, 0.004, 0.004)
    K.letters(d['pix_a'], '04200', f @ Matrix.Translation((-0.62, 0.55, z0)), 0.085, 0.004, 0.004)
    for k, s in d.items():
        deco(gl, k, s)
    fr = Shape()  # painted border on the glass
    for lo, hi in (((-0.93, -0.72), (0.93, -0.69)), ((-0.93, 0.65), (0.93, 0.68)), ((-0.93, -0.72), (-0.9, 0.68)), ((0.9, -0.72), (0.93, 0.68))):
        fr.box((*lo, z0), (*hi, z1), 0, f)
    deco(gl, 'neon_a', fr)
    bolts(gl, Matrix.Translation(n * 0.14) @ f, ((-0.88, 0.5), (0.88, 0.5), (-0.88, -0.52), (0.88, -0.52)))
    # the picture tube, on a steel chassis behind the bezel
    c = Fine()
    c.box((-0.97, -0.72, -0.34), (0.97, 0.66, -0.182), frame=f)
    c.cyl(f @ V(0, -0.02, -0.68), 0.26, 0.74, axis=n, r2=0.76, seg=24)
    t = part('picture_tube', 'steel', c, bev=0.012, seg=1)
    deco(t, 'crt', K.pillow(Shape(), f @ V(0, 0, -0.19), (1.5, 1.08, 0.14), f, n=14, plump=0.2, tuck=-0.03))
    deco(t, 'cone', Shape().cyl(f @ V(0, -0.02, -0.67), 0.27, 0.72, axis=n, r2=0.775, seg=28))
    deco(t, 'copper', K.torus(K.torus(Shape(), f @ V(0, -0.02, -0.9), 0.36, 0.09, axis=n, seg=28, ring=8), f @ V(0, -0.02, -0.8), 0.45, 0.05, axis=n, seg=28, ring=8))
    deco(t, 'pcb', Shape().box((-0.28, -0.3, -1.24), (0.28, 0.26, -1.2), 0.004, f))
    deco(t, 'crt', Shape().cyl(f @ V(0, -0.02, -1.12), 0.1, 0.26, axis=n, seg=16))
    deco(t, 'red', Shape().tube([f @ V(0.5, 0.3, -0.5), f @ V(0.8, 0.5, -0.7), f @ V(0.6, 0.3, -1.0), f @ V(0.2, 0.1, -1.22)], [0.03] * 4, seg=7))
    for x in (-0.86, 0.86):
        for y in (-0.55, 0.5):
            anchor(t, f @ V(x, y, -0.182), n)


def controls(fr):
    f, n = F_DECK, nrm(F_DECK)
    h = L_DECK / 2
    d = part('control_panel', 'side', Fine().box((-W + 0.02, -h + 0.05, -0.16), (W - 0.02, h + 0.05, 0), frame=f, step=0.16), bev=0.02)
    ar = Shape()
    for k, m in enumerate(('art_c', 'art_a', 'art_b')):
        s = Shape()
        for a, b in (((-W + 0.03), W - 0.03),):
            s.box((a, -h + 0.09 + k * 0.05, -0.002), (b, -h + 0.125 + k * 0.05, 0.004), 0, f)
        deco(d, m, s)
    ar.bm.free()
    # the joystick
    jx, jy = -0.68, 0.04
    j = Fine()
    j.cyl(f @ V(jx, jy, 0.074), 0.29, 0.15, axis=n, seg=32, bev=0.02)
    j.cyl(f @ V(jx, jy, 0.36), 0.05, 0.46, axis=n, seg=14)
    j.blob(f @ V(jx, jy, 0.68), (0.23, 0.23, 0.23), seg=24, rings=14)
    st = part('joystick', 'red', j)
    deco(st, 'black', Shape().cyl(f @ V(jx, jy, 0.075), 0.296, 0.1, axis=n, seg=32).cyl(f @ V(jx, jy, 0.17), 0.15, 0.09, axis=n, r2=0.07, seg=20))
    deco(st, 'chrome', Shape().cyl(f @ V(jx, jy, 0.33), 0.055, 0.36, axis=n, seg=14))
    scr(st, f @ V(jx, jy, 0.9), n)
    anchor(d, f @ V(jx, jy, 0), n)
    # six buttons on a plate
    x0, x1, y0, y1 = -0.2, 1.08, -0.28, 0.4
    pl = part('button_plate', 'black', Fine().box((x0, y0, -0.002), (x1, y1, 0.15), frame=f, step=0.17), bev=0.035, seg=3)
    ring = Shape()
    for i in range(3):
        for r in range(2):
            c = V(x0 + 0.17 + i * 0.24, 0.17 - r * 0.25 + 0.03 * (i == 1), 0.15)
            m = ('red', 'yellow', 'blue', 'green', 'red', 'yellow')[(i + r * 3) % 6]
            deco(pl, m, Shape().cyl(f @ (c + V(0, 0, 0.03)), 0.075, 0.06, axis=n, seg=20, bev=0.014))
            K.torus(ring, f @ (c + V(0, 0, 0.004)), 0.09, 0.018, axis=n, seg=24, ring=6)
    deco(pl, 'chrome', ring)
    scr(pl, f @ V(x1 - 0.27, 0.06, 0.15), n)
    for x in (0.1, 0.72):
        anchor(d, f @ V(x, 0.06, 0), n)
    # the apron under it, with the start buttons
    a = Fine()
    a.box((-W + 0.02, -1.9, 2.92), (W - 0.02, -1.72, 3.28), step=0.2)
    a.prism([V(-W + 0.02, -1.86, 2.95), V(-W + 0.02, -1.75, 3.1), V(-W + 0.02, -1.1, 2.75), V(-W + 0.02, -1.12, 2.6)], X * (2 * W - 0.04))
    ap = part('apron', 'black', a, bev=0.02)
    for s, m in ((-1, 'coin_lit'), (1, 'pix_a')):
        deco(ap, m, Shape().cyl(V(s * 0.2, -1.915, 3.1), 0.085, 0.05, axis=Y, seg=20, bev=0.012))
        deco(ap, 'chrome', K.torus(Shape(), V(s * 0.2, -1.902, 3.1), 0.1, 0.018, axis=Y, seg=24, ring=6))
        scr(ap, V(s * 0.8, -1.9, 3.1), FRONT)


def coin_front(fr):
    y = -1.06
    p = part('front_panel', 'panel', Fine().box((-W + 0.02, y, G + 0.06), (W - 0.02, -0.862, 2.62), step=0.25), bev=0.015)
    deco(p, 'steel', Shape().box((-W + 0.03, y - 0.02, G + 0.07), (W - 0.03, y + 0.01, G + 0.38), 0.008))
    for x in (-0.92, 0.92):
        scr(p, V(x, y, 2.2), FRONT)
        scr(p, V(x, y, 0.75), FRONT)
        anchor(fr, V(x * 1.12, -0.86, 1.55), FRONT)
    z0, z1 = 0.86, 2.06
    d = part('coin_door', 'steel', Fine().box((-0.7, y - 0.16, z0), (0.7, y + 0.002, z1), step=0.17), bev=0.03, seg=3)
    rim = Shape()
    for lo, hi in (((-0.7, z0), (0.7, z0 + 0.05)), ((-0.7, z1 - 0.05), (0.7, z1)), ((-0.7, z0), (-0.65, z1)), ((0.65, z0), (0.7, z1))):
        rim.box((lo[0], y - 0.185, lo[1]), (hi[0], y - 0.14, hi[1]), 0.012)
    deco(d, 'chrome', rim)
    deco(d, 'black', Shape().box((-0.2, y - 0.17, 0.96), (0.2, y - 0.15, 1.17), 0.01))
    deco(d, 'steel', Shape().box((-0.17, y - 0.185, 1.03), (0.17, y - 0.165, 1.16), 0.01))
    deco(d, 'chrome', Shape().cyl(V(0, y - 0.175, 1.33), 0.055, 0.05, axis=Y, seg=16, bev=0.008))
    for s in (-1, 1):
        scr(d, V(s * 0.45, y - 0.16, 1.08), FRONT)
        c = V(s * 0.33, y - 0.16, 1.7)
        cp = part('coin_plate', 'black', Fine().box(c + V(-0.29, -0.15, -0.27), c + V(0.29, 0.002, 0.27), step=0.15), min_cx=0.0 if s < 0 else 0.1, bev=0.025)
        deco(cp, 'coin_lit', Shape().box(c + V(-0.23, -0.162, -0.23), c + V(0.23, -0.148, 0.23), 0.008))
        deco(cp, 'chrome', Shape().box(c + V(-0.19 * s - 0.045, -0.185, 0.0), c + V(-0.19 * s + 0.045, -0.155, 0.21), 0.008))
        deco(cp, 'black', Shape().box(c + V(-0.19 * s - 0.012, -0.19, 0.03), c + V(-0.19 * s + 0.012, -0.18, 0.18), 0))
        deco(cp, 'letters', K.letters(Shape(), '1 COIN', frame(c + V(0.0, -0.162, -0.17), X, Z, FRONT), 0.07, 0.006, 0.004))
        scr(cp, c + V(0.06 * s, -0.162, 0.05), FRONT, min_cx=0.0 if s < 0 else 0.1)
        anchor(d, c, FRONT)
        anchor(p, V(s * 0.3, y, 1.42), FRONT)


# ===================================================================== inside =====================================================================
def electronics(fl):
    zf = G + 0.2
    # the coin box under the coin door
    b = Fine()
    b.px.box((-0.45, -0.6, zf), (0.45, 0.0, zf + 0.42), 0)
    for lo, hi in (((-0.45, -0.6, 0), (0.45, 0.0, 0.05)), ((-0.45, -0.6, 0), (-0.4, 0.0, 0.42)), ((0.4, -0.6, 0), (0.45, 0.0, 0.42)), ((-0.45, -0.6, 0), (0.45, -0.55, 0.42)), ((-0.45, -0.05, 0), (0.45, 0.0, 0.42))):
        b.box(V(*lo) + Z * zf, V(*hi) + Z * zf, solid=False)
    cb = part('coin_box', 'ply', b, bev=0.01, seg=1)
    co = Shape()
    for i in range(46):
        x, y = RND.uniform(-0.32, 0.32), RND.uniform(-0.48, -0.12)
        t = V(RND.uniform(-0.5, 0.5), RND.uniform(-0.5, 0.5), 1)
        co.cyl(V(x, y, zf + 0.24 + 0.14 * (1 - (x / 0.4) ** 2) * RND.uniform(0.5, 1)), 0.075, 0.018, axis=t, seg=12)
    co.box((-0.41, -0.56, zf + 0.04), (0.41, -0.04, zf + 0.28), 0)
    deco(cb, 'gold', co)
    for x in (-0.27, 0.27):
        scr(cb, V(x, -0.3, zf + 0.42))
    anchor(fl, V(0, -0.3, zf))
    # the power supply: a perforated steel box
    x0, x1, y0, y1 = 0.12, 0.88, 0.38, 1.12
    ps = part('power_supply', 'steel', Fine().box((x0, y0, zf), (x1, y1, zf + 0.5), step=0.2), min_cx=0.1, bev=0.015)
    ho = Shape()
    for i in range(6):
        for k in range(3):
            ho.box((x0 + 0.08 + i * 0.105, y1 - 0.004, zf + 0.09 + k * 0.12), (x0 + 0.08 + i * 0.105 + 0.07, y1 + 0.004, zf + 0.09 + k * 0.12 + 0.07), 0)
            ho.box((x0 + 0.08 + i * 0.105, y0 + 0.1 + k * 0.08, zf + 0.496), (x0 + 0.08 + i * 0.105 + 0.07, y0 + 0.1 + k * 0.08 + 0.045, zf + 0.504), 0)
    deco(ps, 'black', ho)
    wires = {k: Shape() for k in ('red', 'yellow', 'blue')}
    for i, k in enumerate(wires):
        wires[k].tube([V(0.2 + i * 0.07, y0 + 0.02, zf + 0.4), V(0.1 + i * 0.05, y0 - 0.12, zf + 0.62), V(0.2 + i * 0.05, 0.3, 1.4), V(0.3 + i * 0.06, 0.31, 1.62)], [0.02] * 4, seg=7)
        deco(ps, k, wires[k])
    scr(ps, V(0.5, 0.9, zf + 0.5), min_cx=0.1)
    anchor(fl, V(0.5, 0.78, zf))
    # the transformer: iron plates round two copper coils
    x0, x1, y0, y1 = -0.86, -0.28, 0.45, 1.05
    tr = Fine()
    tr.px.box((x0, y0, zf), (x1, y1, zf + 0.54), 0)
    for i in range(9):
        tr.box((x0 + 0.09 + i * 0.045, y0 + 0.02, zf + 0.02), (x0 + 0.09 + i * 0.045 + 0.036, y1 - 0.02, zf + 0.54), solid=False)
    tr.box((x0, y0 + 0.05, zf), (x1, y1 - 0.05, zf + 0.06), solid=False)
    tf = part('transformer', 'black', tr, min_cx=0.3, bev=0.006, seg=1)
    cu = Shape()
    for s in (-1, 1):
        for k in range(5):
            cu.box(((x0 + x1) / 2 - 0.27, (y0 + y1) / 2 + s * 0.13 - 0.09, zf + 0.1 + k * 0.07), ((x0 + x1) / 2 + 0.27, (y0 + y1) / 2 + s * 0.13 + 0.09, zf + 0.16 + k * 0.07), 0.02)
    deco(tf, 'copper', cu)
    scr(tf, V((x0 + x1) / 2, (y0 + y1) / 2, zf + 0.54), min_cx=0.3)
    anchor(fl, V((x0 + x1) / 2, (y0 + y1) / 2, zf))
    # the game board on its bulkhead, facing the back door
    bh = part('bulkhead', 'ply', Fine().box((-0.95, 0.04, 1.15), (0.95, 0.2, 3.1), step=0.3), bev=0.012, seg=1)
    pb = part('game_board', 'pcb', Fine().box((-0.85, 0.198, 1.3), (0.85, 0.34, 2.95), step=0.25), bev=0.008, seg=1)
    ch, pin, gd, cap, cream = Shape(), Shape(), Shape(), Shape(), Shape()
    for r in range(5):
        for k in range(5):
            x, z = -0.62 + k * 0.28, 1.72 + r * 0.24
            if (r * 5 + k) % 7 == 3 or (k == 4 and r in (0, 4)) or (k == 0 and r in (0, 4)):
                continue
            ch.box((x - 0.1, 0.338, z - 0.05), (x + 0.1, 0.385, z + 0.05), 0.006)
            for q in range(6):
                for s in (-1, 1):
                    pin.box((x - 0.085 + q * 0.032, 0.338, z + s * 0.062 - 0.012), (x - 0.073 + q * 0.032, 0.36, z + s * 0.062 + 0.012), 0)
    ch.box((0.02, 0.338, 1.42), (0.36, 0.4, 1.58), 0.01)
    deco(pb, 'chip', ch)
    deco(pb, 'steel', pin)
    for i in range(16):
        gd.box((-0.62 + i * 0.035, 0.338, 1.3), (-0.6 + i * 0.035, 0.346, 1.42), 0)
    deco(pb, 'gold', gd)
    for x, z in ((0.55, 1.5), (0.68, 1.62), (0.55, 1.68)):
        cap.cyl(V(x, 0.41, z), 0.045, 0.15, axis=Y, seg=14)
    deco(pb, 'blue', cap)
    for k in range(3):
        cream.box((-0.34 + k * 0.28, 0.384, 2.18), (-0.22 + k * 0.28, 0.389, 2.22), 0)
    deco(pb, 'paper', cream)
    for x in (-0.65, 0.65):
        for z in (1.5 if x < 0 else 1.95, 2.76):
            scr(pb, V(x, 0.34, z), BACK)
    for z in (1.75, 2.45):
        anchor(bh, V(-0.1, 0.2, z), BACK)


# ===================================================================== around it =====================================================================
def stool():
    x, y = -0.35, -2.62
    b = Fine()
    b.cyl(V(x, y, G + 0.075), 0.46, 0.17, seg=36, bev=0.025)
    b.cyl(V(x, y, 0.95), 0.07, 1.0, seg=18)
    b.cyl(V(x, y, 1.5), 0.26, 0.12, seg=24)
    st = part('stool', 'chrome', b)
    deco(st, 'chrome', K.torus(Shape(), V(x, y, 0.85), 0.28, 0.026, seg=32, ring=8))
    deco(st, 'black', Shape().cyl(V(x, y, G + 0.17), 0.13, 0.05, seg=20, bev=0.01))
    sp = Shape()
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        sp.tube([V(x, y, 0.85), V(x + 0.28 * math.cos(a), y + 0.28 * math.sin(a), 0.85)], [0.018, 0.018], seg=7)
    deco(st, 'chrome', sp)
    s = Fine()
    s.px.cyl(V(x, y, 1.675), 0.5, 0.232, seg=24)
    s.look(lambda q: q.lathe([(0.44, 1.56), (0.5, 1.6), (0.52, 1.68), (0.5, 1.75), (0.42, 1.79), (0.2, 1.8), (0.0, 1.795)], center=V(x, y, 0), seg=40))
    se = part('stool_seat', 'vinyl', s)
    deco(se, 'chrome', Shape().cyl(V(x, y, 1.6), 0.515, 0.055, seg=40, bev=0.01))
    pp = Shape()
    K.torus(pp, V(x, y, 1.79), 0.37, 0.012, seg=36, ring=6)
    deco(se, 'white', pp)
    scr(se, V(x, y, 1.795))
    anchor(st, V(x, y, 1.56))
    scr(st, V(x + 0.26, y - 0.18, G + 0.16))


def gumballs():
    x, y = 2.35, -0.75
    f = Fine()
    f.cyl(V(x, y, G + 0.07), 0.62, 0.16, seg=40, bev=0.025)
    f.cyl(V(x, y, 0.95), 0.1, 1.05, seg=20)
    st = part('gum_stand', 'chrome', f, min_cx=0.0)
    deco(st, 'red', Shape().lathe([(0.21, G + 0.15), (0.15, G + 0.22), (0.12, G + 0.4), (0.1, G + 0.42)], center=V(x, y, 0), seg=28).cyl(V(x, y, 0.95), 0.13, 0.07, seg=20, bev=0.01))
    for a in (-0.7, 2.4):
        scr(st, V(x + 0.4 * math.cos(a), y + 0.4 * math.sin(a), G + 0.15))
    # the body with its crank
    b = Fine()
    b.px.cyl(V(x, y, 1.78), 0.34, 0.64, seg=20)
    b.look(lambda q: q.lathe([(0.24, 1.455), (0.36, 1.5), (0.37, 1.58), (0.3, 1.66), (0.29, 1.9), (0.36, 1.98), (0.4, 2.02), (0.4, 2.1)], center=V(x, y, 0), seg=36))
    bo = part('gum_body', 'red', b)
    fr = frame(V(x, y - 0.29, 1.79), X, Z, FRONT)
    deco(bo, 'chrome', Shape().cyl(fr @ V(0, 0.02, 0.02), 0.13, 0.1, axis=FRONT, seg=24, bev=0.012).box((-0.13, 0.005, 0.07), (0.13, 0.045, 0.1), 0.01, fr).box((-0.09, -0.24, -0.01), (0.09, -0.11, 0.09), 0.012, fr))
    scr(bo, V(x + 0.3, y, 1.78), RIGHT)
    scr(bo, V(x, y + 0.3, 1.78), BACK)   # not on the left: it and the cabinet's side would hold each other
    # the globe, full to the brim
    c = V(x, y, 2.55)
    g = Fine()
    g.px.cyl(c, 0.42, 0.9, seg=20)
    g.look(lambda q: q.blob(c, (0.45, 0.45, 0.47), seg=28, rings=18))
    gl = part('gum_globe', 'gum', g)
    balls = {k: Shape() for k in ('red', 'yellow', 'blue', 'green', 'white', 'neon_a')}
    n, ks = 120, list(balls)
    for i in range(n):
        z = 0.72 - 1.62 * (i + 0.5) / n
        a = i * 2.39996
        r = math.sqrt(max(0, 1 - z * z))
        balls[ks[(i * 5 + i // 7) % 6]].blob(c + V(r * math.cos(a) * 0.405, r * math.sin(a) * 0.405, z * 0.425), (0.068,) * 3, seg=9, rings=6)
    for k, s in balls.items():
        deco(gl, k, s)
    scr(gl, c + V(0, -0.47, 0.0), FRONT)
    li = Fine()
    li.px.cyl(V(x, y, 3.09), 0.3, 0.2, seg=20)
    li.look(lambda q: q.lathe([(0.33, 2.97), (0.34, 3.0), (0.32, 3.06), (0.24, 3.13), (0.1, 3.18), (0.0, 3.19)], center=V(x, y, 0), seg=32))
    l = part('gum_lid', 'red', li)
    deco(l, 'chrome', Shape().cyl(V(x, y, 2.985), 0.345, 0.045, seg=32, bev=0.01))
    scr(l, V(x, y, 3.188))
    anchor(gl, V(x, y, 2.99))


def snacks():
    # a cup of cola with a lid and a straw
    c = V(1.55, -2.55, G)
    cu = Fine()
    cu.px.cyl(c + V(0, 0, 0.35), 0.24, 0.704, seg=16)
    cu.look(lambda q: q.lathe([(0.19, 0), (0.2, 0.01), (0.275, 0.7)], center=c, seg=32))
    cp = part('cup', 'paper', cu, min_cx=0.3)
    st = Shape()
    for k in range(10):
        a0, a1 = k * math.pi / 5, k * math.pi / 5 + math.pi / 10
        st.prism([c + V(r * math.cos(a), r * math.sin(a), z) for r, z, a in ((0.2, 0.02, a0), (0.2, 0.02, a1), (0.278, 0.69, a1), (0.278, 0.69, a0))], V(math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0) * 0.006)
    deco(cp, 'blue', st)
    scr(cp, c + V(0, -0.238, 0.37), V(0, -1, -0.12), min_cx=0.3)
    li = Fine()
    li.px.cyl(c + V(0, 0, 0.77), 0.27, 0.15, seg=16)
    li.look(lambda q: q.cyl(c + V(0, 0, 0.715), 0.31, 0.05, seg=32, bev=0.012).cyl(c + V(0, 0, 0.79), 0.26, 0.11, seg=32, bev=0.015))
    l = part('cup_lid', 'gum', li, min_cx=0.3)
    deco(l, 'neon_a', Shape().tube([c + V(0.17, 0.12, 0.8), c + V(0.2, 0.16, 1.15), c + V(0.36, 0.2, 1.25)], [0.028] * 3, seg=10))
    scr(l, c + V(-0.03, -0.03, 0.848), min_cx=0.3)
    anchor(cp, c + V(0, 0, 0.7), min_cx=0.3)
    # a box of popcorn
    c = V(-2.3, -1.75, G)
    a = 0.35
    fr = frame(c, V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0), Z)
    lo = [(-0.27, -0.2), (0.27, -0.2), (0.27, 0.2), (-0.27, 0.2)]

    def wall(q, k0, k1, z0, z1, out):
        pts = []
        for z in (z0, z1):
            s = 1 + 0.32 * z / 0.9
            pts.append([fr @ V(x * s, y * s, z) for x, y in lo])
        return pts
    bx = Fine()
    bx.px.box((-0.3, -0.23, 0), (0.3, 0.23, 0.92), 0, fr)

    def tub(q):
        r0 = [q.bm.verts.new(fr @ V(x, y, 0)) for x, y in lo]
        r1 = [q.bm.verts.new(fr @ V(x * 1.32, y * 1.32, 0.9)) for x, y in lo]
        q.bm.faces.new(r0[::-1])
        q.bm.faces.new(r1)
        for i in range(4):
            q.bm.faces.new((r0[i], r0[(i + 1) % 4], r1[(i + 1) % 4], r1[i]))
    bx.look(tub)
    p = part('popcorn', 'paper', bx, min_cx=0.2, bev=0.015)
    sp = Shape()
    for i in range(4):
        p0, p1 = Vector((*lo[i], 0)), Vector((*lo[(i + 1) % 4], 0))
        m = 5
        for k in range(0, m, 2):
            u0, u1 = k / m, (k + 1) / m
            q = [p0.lerp(p1, u0), p0.lerp(p1, u1)]
            out = V((p0 + p1).x, (p0 + p1).y, -0.05).normalized()
            sp.prism([fr @ (q[0] + Z * 0.01), fr @ (q[1] + Z * 0.01), fr @ V(q[1].x * 1.32, q[1].y * 1.32, 0.89), fr @ V(q[0].x * 1.32, q[0].y * 1.32, 0.89)], fr.to_3x3() @ out * 0.006)
    deco(p, 'red', sp)
    pc = Shape()
    for i in range(46):
        x, y = RND.uniform(-0.31, 0.31), RND.uniform(-0.22, 0.22)
        z = 0.9 + 0.17 * (1 - (x / 0.36) ** 2) * (1 - (y / 0.3) ** 2) * RND.uniform(0.6, 1)
        for k in range(3):
            pc.blob(fr @ V(x + RND.uniform(-0.035, 0.035), y + RND.uniform(-0.035, 0.035), z + RND.uniform(-0.02, 0.03)), (0.05, 0.05, 0.045), seg=7, rings=5)
    for x, y in ((0.5, -0.3), (0.62, 0.05), (-0.5, -0.35), (0.35, -0.5)):
        for k in range(3):
            pc.blob(fr @ V(x + 0.03 * k, y + 0.03 * (k % 2), 0.04), (0.045, 0.045, 0.04), seg=7, rings=5)
    deco(p, 'popcorn', pc)
    nf = fr.to_3x3() @ V(0, -1, -0.07)
    scr(p, fr @ V(0, -0.236, 0.5), nf, min_cx=0.2)
    # tokens lost on the carpet
    for i, (x, y, mc) in enumerate(((0.75, -2.2, 0.0), (-1.55, -2.55, 0.5), (2.2, 1.9, 0.8))):
        t = part('token', 'gold', Fine().cyl(V(x, y, G + 0.045), 0.3, 0.1, seg=36, bev=0.012), min_cx=mc)
        rm = Shape()
        K.torus(rm, V(x, y, G + 0.093), 0.265, 0.016, seg=36, ring=6)
        for k in range(12):
            a = k * math.pi / 6
            rm.cyl(V(x + 0.232 * math.cos(a), y + 0.232 * math.sin(a), G + 0.095), 0.011, 0.012, seg=6)
        deco(t, 'gold', rm, min_cx=mc)
        scr(t, V(x, y, G + 0.095), min_cx=mc)


carpet()
FL, FR = skeleton()
sides()
back_and_top(FR)
marquee()
speakers()
screen()
controls(FR)
coin_front(FR)
electronics(FL)
stool()
gumballs()
snacks()

K.bake_shading(ao_dist=0.45, ao=0.7, edge=0.12, grime=0.09, base=0.95, grain={'wood': ((7, 7, 0.8), 0.18), 'ply': ((8, 1, 8), 0.16), 'carpet': ((20, 20, 20), 0.12)})
B.save(ROOT, 'arcade')
