"""The harbour crane for Unscrew's realism mode. It takes the place of the 3D view's harbour crane (genHarbourCrane): a slice of
harbour with a ship-to-shore container crane that is unloading a small feeder ship, the Zwaluw (Dutch for swallow).

Nothing is static: quay, water and sea bed come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/harbourcrane.blend and exports games/unscrew/real/harbourcrane.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/harbourcrane.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: from the top down and from the outside in. Under the roof of the machinery house are the winches, under the
hatches of the ship lie more containers, the wheelhouse has a captain, and the container on the lorry has a surprise in it.

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * what stands on something hides its anchors, so crane > rails > deck > quay blocks, and ship > water > sea bed;
  * between the crane's legs, screws only point to the left (-x): seaward sill > lorry > landward sill;
  * nothing on the ship points at the quay, and nothing on the crane points down at the ship or the quay.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, frame  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(7)
D2R = math.pi / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow
B = K.Build({
    'crane': ('#d9482f', 0.45), 'crane_b': ('#b93a26', 0.5), 'house': ('#f1ece0', 0.55), 'house_b': ('#cfc9bb', 0.6), 'yellow': ('#f2b632', 0.5), 'ink': ('#23262d', 0.6),
    'metal': ('#aeb4bc', 0.35, 0.5), 'steel': ('#7a818c', 0.45, 0.4), 'dark': ('#3a3f49', 0.55, 0.2), 'grate': ('#5b626d', 0.6, 0.3), 'rope': ('#4a4d55', 0.6, 0.2), 'copper': ('#c27a45', 0.35, 0.6),
    'concrete': ('#b9b4a8', 0.9), 'concrete_b': ('#a39d90', 0.9), 'asphalt': ('#777a80', 0.95), 'asphalt_b': ('#6b6e75', 0.95), 'paint': ('#f4efe2', 0.7), 'rubber': ('#282a30', 0.9),
    'sea': ('#2f8fa8', 0.16, 0.05), 'sea_b': ('#5cb9c9', 0.16), 'foam': ('#e9f6f6', 0.6), 'sand': ('#d8bd8a', 0.95), 'rock': ('#8f8a80', 0.95), 'coral': ('#ef7f62', 0.8), 'weed': ('#5e9a5c', 0.9),
    'hull': ('#23508a', 0.45), 'boot': ('#a93a35', 0.6), 'deck': ('#5f8f7c', 0.8), 'hatch': ('#d98b3a', 0.6), 'ship': ('#f5f2ea', 0.5), 'glass': ('#1d3145', 0.08, 0.3), 'funnel': ('#f2b632', 0.5),
    'c_red': ('#c8433a', 0.6), 'c_blue': ('#2f6cb3', 0.6), 'c_green': ('#3f9364', 0.6), 'c_orange': ('#e8832f', 0.6), 'c_grey': ('#8f98a3', 0.6), 'c_teal': ('#2b98a3', 0.6), 'c_cream': ('#e9dfc6', 0.6), 'c_plum': ('#8a4a86', 0.6),
    'truck': ('#2f7fd0', 0.35), 'fork': ('#f0a024', 0.45), 'wood': ('#b98a55', 0.85), 'wood_b': ('#96693b', 0.85), 'duck': ('#ffd43c', 0.4), 'beak': ('#f28a2b', 0.5), 'boat': ('#f0702a', 0.5),
    'suit': ('#f0742a', 0.8), 'navy': ('#27375c', 0.8), 'skin': ('#e3ab84', 0.7), 'helmet': ('#fbfaf5', 0.4),
    'lamp': ('#fff2c4', 0.4, 0.0, 2.0), 'red_l': ('#ff5a46', 0.4, 0.0, 2.2), 'green_l': ('#59eb95', 0.4, 0.0, 2.0),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
BEV = 0.018

# ===================================================================== the plan =====================================================================
# x: from the land (left) to the sea (right); the boom lies along x. y: along the quay, the ship and the rails; z: up.
QX0, QX1, QY = -4.0, 1.2, 3.3   # the quay, and half the depth of the whole slice
QT = 1.25                       # its top
SX1, WL = 4.9, 0.75             # the sea's outer edge; the water line
RL, RS, LY = -2.5, 0.55, 1.5    # the crane's rails (land, sea) and its legs' distance from the middle
SC = 2.9                        # the ship's middle, and where the trolley stands
ZP, ZB, ZG = 3.75, 6.1, 6.45    # undersides of the portal beams, the top beams and the girders
GT = 6.95                       # top of the girders
GY = 0.5                        # the two girders lie at y = -GY and GY


def bx(x0, x1, y0, y1, z0, z1, step=0.4, sh=None, bev=0.0):
    return (sh or Fine()).box(V(x0, y0, z0), V(x1, y1, z1), bev, step=step)


def sb(sh, x0, x1, y0, y1, z0, z1, bev=0.0):
    """A plain box for decoration."""
    return Shape.box(sh, V(x0, y0, z0), V(x1, y1, z1), bev)


def bar(sh, p0, p1, w, h=None, side=Y):
    """A straight bar from p0 to p1: w along side, h across it."""
    d = (p1 - p0)
    n = d.length
    d = d / n
    s = (side - d * side.dot(d)).normalized()
    return Shape.box(sh, V(0, -w / 2, -(h or w) / 2), V(n, w / 2, (h or w) / 2), 0, frame(p0, d, s, d.cross(s)))


def railing(sh, pts, h=0.2, gap=0.42, w=0.014):
    """Handrails along a line of points: posts, a top rail and a middle rail."""
    for a, b in zip(pts, pts[1:]):
        n = max(1, round((b - a).length / gap))
        for k in range(n + 1):
            p = a.lerp(b, k / n)
            sb(sh, p.x - w / 2, p.x + w / 2, p.y - w / 2, p.y + w / 2, p.z, p.z + h)
        side = Y if abs((b - a).y) < abs((b - a).x) else X
        for q in (0.55, 1.0):
            bar(sh, a + Z * h * q, b + Z * h * q, w, side=side)
    return sh


def bolts(sh, pts, n, r=0.022, h=0.014):
    for p in pts:
        sh.cyl(p + n * (h / 2 - 0.002), r, h, axis=n, seg=6)
    return sh


def stripes(host, m, o, ex, ey, w, h, n=6, lean=0.5):
    """Diagonal warning stripes on a flat face: o is a corner, ex and ey span w by h."""
    sh = Shape()
    s = w / n
    nn = ex.cross(ey)
    for k in range(n):
        a, b, ln = k * s, (k + 0.5) * s, lean * s
        q = [(a, 0), (b, 0), (min(b + ln, w), h), (min(a + ln, w), h)]
        f = sh.bm.faces.new([sh.bm.verts.new(o + ex * u + ey * v + nn * 0.005) for u, v in q])
        f.normal_update()
    d = deco(host, m, sh)
    d['decal'] = 1
    return d


def text(host, m, s, at, ex, ey, h, fat=0.0, spacing=1.0, min_cx=0.0):
    ez = ex.cross(ey)
    return deco(host, m, K.letters(Shape(), s, frame(at, ex, ey, ez), h, 0.012, fat, spacing), min_cx)


# ===================================================================== containers =====================================================================
CL, CW, CH = 1.7, 0.75, 0.75
LOW = -0.19                     # screws on the long sides sit under the lettering


def corrugated(sh, o, ex, ez, n, w, h, depth=0.028, ribs=11):
    """The pressed steel wall of a container: a zigzag sheet from o, w along ex and h along ez, its ribs reaching out along n."""
    s = w / ribs
    prof = [(0, 0)]
    for k in range(ribs):
        a = k * s
        prof += [(a + s * 0.12, 0), (a + s * 0.27, 1), (a + s * 0.73, 1), (a + s * 0.88, 0)]
    prof.append((w, 0))
    rows = [[sh.bm.verts.new(o + ex * u + ez * z + n * (d * depth)) for u, d in prof] for z in (0, h)]
    for i in range(len(prof) - 1):
        f = sh.bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
        f.normal_update()
        if f.normal.dot(n) < 0:
            f.normal_flip()


def box_look(host, m, c, z, doors=-1, logo=None, logo_m='paint', roof=True):
    """What makes a box a container: ribbed walls, a frame, corner castings and doors with their locking bars."""
    x0, x1, y0, y1 = c.x - CW / 2, c.x + CW / 2, c.y - CL / 2, c.y + CL / 2
    rb = Shape()
    for s in (-1, 1):
        corrugated(rb, V(c.x + s * (CW / 2 - 0.03), y0 + 0.06, z + 0.09), Y, Z, X * s, CL - 0.12, CH - 0.16)
    if roof:
        corrugated(rb, V(x0 + 0.05, y0 + 0.06, z + CH - 0.02), Y, X, Z, CL - 0.12, CW - 0.1, 0.016)
    ye = y1 if doors < 0 else y0
    corrugated(rb, V(x0 + 0.06, ye + doors * 0.03, z + 0.09), X, Z, Y * -doors, CW - 0.12, CH - 0.16, ribs=5)
    r = deco(host, m, rb)
    r['decal'] = 1
    cs = Shape()
    for sx in (-1, 1):
        for sy in (-1, 1):
            for zz in (z, z + CH - 0.075):
                a, b = c.x + sx * (CW / 2 - 0.03), c.y + sy * (CL / 2 - 0.04)
                sb(cs, a - 0.034, a + 0.034, b - 0.044, b + 0.044, zz - 0.002, zz + 0.077)
    deco(host, 'dark', cs)
    yd = y0 if doors < 0 else y1
    br, sm = Shape(), Shape()
    for k in (-0.27, -0.1, 0.1, 0.27):
        sb(br, c.x + k - 0.011, c.x + k + 0.011, yd + doors * 0.012 - 0.012, yd + doors * 0.012 + 0.012, z + 0.07, z + CH - 0.06)
        sb(br, c.x + k - 0.05, c.x + k + 0.01, yd + doors * 0.02 - 0.01, yd + doors * 0.02 + 0.01, z + 0.26, z + 0.285)
    sb(sm, c.x - 0.006, c.x + 0.006, yd - 0.004, yd + 0.004, z + 0.05, z + CH - 0.05)
    deco(host, 'metal', br)
    deco(host, 'ink', sm)
    if logo:
        for s in (-1, 1):
            text(host, logo_m, logo, V(c.x + s * (CW / 2 - 0.004), c.y, z + 0.51), Y * s, Z, 0.19, 0.004)


def container(name, m, x, y, z, screws, anchors=(), doors=-1, logo=None, logo_m='paint', min_cx=0.0):
    """screws: (face, offset along it, height, minCx); a face is one of +x -x +y -y +z. anchors: y offsets on the roof."""
    sh = Fine()
    sh.px.box(V(x - CW / 2, y - CL / 2, z), V(x + CW / 2, y + CL / 2, z + CH), 0)
    # the look: the frame's posts and rails, with walls set back between them
    g = 0.03

    def look(q):
        q.box(V(x - CW / 2 + g, y - CL / 2 + g * 0.5, z + 0.01), V(x + CW / 2 - g, y + CL / 2 - g * 0.5, z + CH - 0.02), 0)
        for sx in (-1, 1):
            for sy in (-1, 1):
                a, b = x + sx * (CW / 2 - 0.03), y + sy * (CL / 2 - 0.035)
                q.box(V(a - 0.03, b - 0.035, z), V(a + 0.03, b + 0.035, z + CH), 0)
            for zz in (z, z + CH - 0.06):
                q.box(V(x + sx * (CW / 2 - 0.028) - 0.028, y - CL / 2, zz), V(x + sx * (CW / 2 - 0.028) + 0.028, y + CL / 2, zz + 0.06), 0)
        for sy in (-1, 1):
            for zz in (z, z + CH - 0.06):
                q.box(V(x - CW / 2, y + sy * (CL / 2 - 0.028) - 0.028, zz), V(x + CW / 2, y + sy * (CL / 2 - 0.028) + 0.028, zz + 0.06), 0)
    sh.look(look)
    p = part(name, m, sh, min_cx=min_cx, bev=0.008, seg=1)
    box_look(p, m, V(x, y, 0), z, doors, logo, logo_m)
    face_screws(p, V(x, y, z + CH / 2), (CW / 2, CL / 2, CH / 2), screws, min_cx)
    for a in anchors:
        anchor(p, V(x, y + a, z + CH), Z, min_cx=min_cx)
    return p


def face_screws(p, c, half, screws, min_cx=0.0):
    for i, (f, a, h, *mc) in enumerate(screws):
        keep = i == 0 and f[1] != 'z' and not mc     # always one on its side
        s = 1 if f[0] == '+' else -1
        mc = max(min_cx, mc[0] if mc else 0)
        if f[1] == 'x':
            scr(p, V(c.x + s * half[0], c.y + a, c.z + h), X * s, keep, mc)
        elif f[1] == 'y':
            scr(p, V(c.x + a, c.y + s * half[1], c.z + h), Y * s, keep, mc)
        else:
            scr(p, V(c.x + a, c.y + h, c.z + s * half[2]), Z * s, min_cx=mc)


# ===================================================================== the quay =====================================================================
QS = (QX0, -1.85, -0.1, QX1)
G = 0.006


def quay():
    for i, (x0, x1) in enumerate(zip(QS, QS[1:])):
        for s, y0, y1 in ((-1, -QY, 0), (1, 0, QY)):
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            a, b, c, d = x0 + (G if i else 0), x1 - (G if i < 2 else 0), y0 + (G if s > 0 else 0), y1 - (G if s < 0 else 0)
            # a block of the quay wall, with ribs and a drain underneath
            q = part('quay_block', 'concrete', bx(a, b, c, d, 0.25, 0.89), bev=0.03)
            rb = Shape()
            for k in range(1, 6):
                yy = y0 + (y1 - y0) * k / 6
                if k in (2, 4):
                    continue
                sb(rb, a + 0.1, b - 0.1, yy - 0.05, yy + 0.05, 0.19, 0.27, 0.01)
            deco(q, 'concrete_b', rb)
            pi = Shape()
            Shape.cyl(pi, V(a + 0.28, ym, 0.215), 0.045, y1 - y0 - 0.1, axis=Y, seg=12)
            for yy in (y0 + 0.3, y1 - 0.3):
                Shape.cyl(pi, V(a + 0.28, yy, 0.215), 0.062, 0.06, axis=Y, seg=12)
            deco(q, 'copper' if i == 1 else 'steel', pi)
            for yy, mc in ((y0 + (y1 - y0) / 3, 0), (y0 + (y1 - y0) * 2 / 3, 0.2)):
                scr(q, V(xm + 0.15, yy, 0.25), -Z, True, mc)
            scr(q, V(xm, s * QY, 0.54), Y * s, True)
            if i == 0:
                scr(q, V(QX0, ym - 0.7, 0.54), -X, True)
                scr(q, V(QX0, ym + 0.7, 0.54), -X, min_cx=0.4)
            anchor(q, V(xm - 0.1, ym + 0.3 * s, 0.89), Z)
            jn = Shape()
            if i == 0:
                for zz in (0.42, 0.74):
                    sb(jn, QX0 - 0.004, QX0 + 0.004, c, d, zz - 0.005, zz + 0.005)
            for zz in (0.42, 0.74):
                sb(jn, a, b, s * QY - 0.004, s * QY + 0.004, zz - 0.005, zz + 0.005)
            deco(q, 'concrete_b', jn)
            # the deck on top of it
            t = part('deck', 'asphalt' if i == 1 else 'concrete', bx(a, b, c, d, 0.9, QT), bev=0.02)
            scr(t, V(xm + (0.3 if i == 0 else 0), s * QY, 1.075), Y * s)
            if i == 0:
                scr(t, V(QX0, s * 0.8, 1.075), -X)
                scr(t, V(QX0, s * 2.4, 1.075), -X, min_cx=0.5)
                anchor(t, V(-3.4, s * 2.1, QT), Z)
                anchor(t, V(RL, s * 1.0, QT), Z)
            elif i == 1:
                scr(t, V(-0.55, s * 2.7, QT), Z)
                scr(t, V(-1.4, s * 2.7, QT), Z, min_cx=0.3)
                ln = Shape()
                for xx in (-1.68, -0.32):
                    sb(ln, xx - 0.025, xx + 0.025, c + 0.03, d - 0.03, QT - 0.004, QT + 0.004)
                for k in range(5):
                    yy = s * (0.35 + k * 0.62)
                    sb(ln, -1.02, -0.98, yy - 0.16, yy + 0.16, QT - 0.004, QT + 0.004)
                deco(t, 'paint', ln)
                pt = Shape()
                for _ in range(5):
                    u, v = RND.uniform(a + 0.3, b - 0.6), RND.uniform(c + 0.1, d - 0.7)
                    sb(pt, u, u + RND.uniform(0.15, 0.4), v, v + RND.uniform(0.2, 0.6), QT - 0.004, QT + 0.003)
                deco(t, 'asphalt_b', pt)
            else:
                anchor(t, V(RS, s * 1.0, QT), Z)
                anchor(t, V(QX1, s * 0.75, 1.04), X)
                anchor(t, V(QX1, s * 2.25, 1.04), X)
            # joints between the concrete slabs, and a kerb with stripes along the water
            if i != 1:
                jt = Shape()
                for k in range(1, 4):
                    yy = y0 + (y1 - y0) * k / 4
                    sb(jt, a, b, yy - 0.006, yy + 0.006, QT - 0.004, QT + 0.003)
                deco(t, 'concrete_b', jt)
            if i == 2:
                kb = Shape()
                for k in range(8):
                    yy = c + (d - c) * (k + 0.5) / 8
                    sb(kb, 1.1, 1.196, yy - 0.09, yy + 0.09, QT - 0.004, QT + 0.012)
                deco(t, 'yellow', kb)
                dr = Shape()
                sb(dr, 0.03, 0.11, c + 0.05, d - 0.05, QT - 0.004, QT + 0.004)
                deco(t, 'dark', dr)
                # a ladder down to the water
                ld = Shape()
                for yy in (s * 1.5 - 0.11, s * 1.5 + 0.11):
                    sb(ld, 1.2, 1.23, yy - 0.014, yy + 0.014, 0.78, 1.33)
                for k in range(5):
                    sb(ld, 1.205, 1.235, s * 1.5 - 0.11, s * 1.5 + 0.11, 0.82 + k * 0.1, 0.84 + k * 0.1)
                deco(t, 'yellow', ld)
    # tyres to moor against, and bollards with ropes to the ship
    for y in (-2.25, -0.75, 0.75, 2.25):
        fd = Fine()
        fd.px.box(V(1.207, y - 0.21, 0.8), V(1.42, y + 0.21, 1.25), 0)
        fd.look(lambda q: q.box(V(1.207, y - 0.2, 0.8), V(1.275, y + 0.2, 1.24), 0.01))
        fd.look(lambda q: K.hoop(q, [(0.085, -0.055), (0.16, -0.07), (0.2, -0.04), (0.2, 0.04), (0.16, 0.07), (0.085, 0.055)], V(1.345, y, 1.02), axis=X, seg=22))
        f = part('fender', 'rubber', fd)
        deco(f, 'steel', Shape().cyl(V(1.35, y, 1.02), 0.09, 0.13, axis=X, seg=16))
        ch = Shape()
        for s in (-1, 1):
            for k in range(3):
                K.torus(ch, V(1.24, y + s * 0.16, 1.24 - k * 0.05), 0.026, 0.008, axis=X if k % 2 else Y, seg=8, ring=5)
        deco(f, 'metal', ch)
        scr(f, V(1.42, y, 1.02), X)
    for y in (-2.65, 2.65):
        bo = part('bollard', 'yellow', K.turned(Fine(), [(0.21, 0), (0.21, 0.05), (0.13, 0.07), (0.115, 0.2), (0.175, 0.26), (0.17, 0.32), (0.1, 0.345)], V(0.82, y, QT + 0.004), seg=24, coarse=16), bev=0.006, seg=1)
        scr(bo, V(0.82, y, QT + 0.349), Z)
        rp = Shape()
        K.torus(rp, V(0.82, y, QT + 0.16), 0.13, 0.02, seg=18, ring=6)
        e = V(1.95, y * 1.05, 1.9)
        pts = [V(0.94, y, QT + 0.17).lerp(e, k / 7) - Z * 0.16 * math.sin(math.pi * k / 7) for k in range(8)]
        rp.tube(pts, [0.017] * 8, seg=6)
        deco(bo, 'c_cream', rp)


def seabed():
    ys = (-QY, -1.1, 1.1, QY)
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        a, b = y0 + (G if i else 0), y1 - (G if i < 2 else 0)
        sd = part('sea_bed', 'sand', bx(QX1 + 0.01, SX1, a, b, 0.17, 0.44), bev=0.03)
        ym = (y0 + y1) / 2
        for x, y, mc in ((2.0, ym - 0.5, 0), (4.1, ym + 0.5, 0), (3.0, ym, 0.3)):
            scr(sd, V(x, y, 0.17), -Z, True, mc)
        anchor(sd, V(2.43, ym - 0.47, 0.44), Z)
        anchor(sd, V(3.87, ym + 0.53, 0.44), Z, min_cx=0.4)
        rk, wd, co = Shape(), Shape(), Shape()
        for _ in range(16):
            x, y = RND.uniform(1.5, 4.7), RND.uniform(a + 0.2, b - 0.2)
            if any((V(x, y, 0) - V(u, v, 0)).length < 0.36 for u, v in ((2.0, ym - 0.5), (4.1, ym + 0.5), (3.0, ym))):
                continue
            r = RND.uniform(0.05, 0.15)
            j = [RND.uniform(0.75, 1.15) for _ in range(9)]
            (rk if RND.random() < 0.75 else co).blob(V(x, y, 0.175), (r, r * RND.uniform(0.7, 1.2), r * 0.45), seg=8, rings=5, shape=lambda v: v * j[int((v.x + v.y * 2 + v.z * 3 + 6) * 1.4) % 9])
        deco(sd, 'rock', rk)
        deco(sd, 'coral', co)
        # shells and weed on the outer face, where the water ends
        for k in range(7):
            y = a + 0.15 + (b - a - 0.3) * k / 6
            wd.tube([V(SX1 - 0.01, y, 0.42), V(SX1 + 0.012, y + 0.02, 0.5), V(SX1 + 0.006, y - 0.02, 0.56 + 0.05 * (k % 3))], [0.016, 0.014, 0.004], seg=5)
        deco(sd, 'weed', wd)
    # the water: four pieces with a rippled top; the waves are flat where the hull lies on them
    for i, (x0, x1) in enumerate(((QX1 + 0.01, SC), (SC, SX1))):
        for s, y0, y1 in ((-1, -QY, 0), (1, 0, QY)):
            a, b, c, d = x0 + (G if i else 0), x1 - (0 if i else G), y0 + (G if s > 0 else 0), y1 - (G if s < 0 else 0)
            sh = Fine()
            sh.px.box(V(a, c, 0.45), V(b, d, WL), 0)

            def wave(u, v):
                e = max(abs(u - SC) - 1.13, -3.18 - v, 0)
                k = min(1, e / 0.25)
                return WL + k * 0.022 * (math.sin(u * 7 + v * 3.1) + math.sin(v * 8.3 - u * 2.2) * 0.8) * min(1, (SX1 - u) / 0.1 + 0.4)
            K.shell(sh, lambda u, v: V(u, v, wave(u, v)), lambda u, v: V(u, v, 0.45), (a, b), (c, d), (14, 22), (1, 1))
            w = part('water', 'sea', sh, bev=0.012, seg=1)
            ym = (y0 + y1) / 2
            anchor(w, V(2.35 if i == 0 else 3.45, s * 1.9, WL), Z)
            scr(w, V((x0 + x1) / 2, s * QY, 0.6), Y * s, True)
            if i:
                scr(w, V(SX1, ym - 0.75, 0.6), X, True)
                scr(w, V(SX1, ym + 0.75, 0.6), X, min_cx=0.2)
            fo = Shape()
            srf = lambda u, v: (V(u, v, wave(u, v)), Z)  # noqa: E731
            for _ in range(9):
                u, v = RND.uniform(a + 0.05, b - 0.35), RND.uniform(c + 0.05, d - 0.4)
                if abs(u + 0.12 - SC) < 1.25:
                    u = SX1 - 0.75 + RND.uniform(0, 0.4) if i else 1.3 + RND.uniform(0, 0.15)
                K.skin(fo, srf, (u, u + RND.uniform(0.08, 0.25)), (v, v + RND.uniform(0.12, 0.35)), (2, 3), 0.007)
            o = deco(w, 'sea_b', fo)
            o['decal'] = 1


# ===================================================================== the crane =====================================================================
def beam_trim(host, m, p0, p1, w, h, n):
    """Flanges and bolted splices along a box beam along x or y."""
    ax = (p1 - p0).normalized()
    sd = Z.cross(ax)
    sh, bo = Shape(), Shape()
    L = (p1 - p0).length
    for k in range(1, n):
        c = p0 + ax * L * k / n
        for s in (-1, 1):
            q = c + sd * s * (w / 2)
            fr = frame(q, ax, sd * s, ax.cross(sd * s))
            Shape.box(sh, V(-0.055, -0.004, -h / 2 + 0.03), V(0.055, 0.012, h / 2 - 0.03), 0, fr)
            bolts(bo, [q + sd * s * 0.012 + ax * u + Z * v * (h / 2 - 0.08) for u in (-0.03, 0.03) for v in (-1, 0, 1)], sd * s, 0.012, 0.01)
    deco(host, m, sh)
    deco(host, 'dark', bo)


def crane_base():
    for x, nm in ((RL, 'land'), (RS, 'sea')):
        for s in (-1, 1):
            y0, y1 = (-QY + 0.05, -0.006) if s < 0 else (0.006, QY - 0.05)
            r = part(f'rail_{nm}', 'steel', bx(x - 0.19, x + 0.19, y0, y1, QT + 0.004, QT + 0.14, step=0.5), bev=0.012)
            deco(r, 'metal', sb(Shape(), x - 0.035, x + 0.035, y0, y1, QT + 0.13, QT + 0.18, 0.008))
            cl = Shape()
            for k in range(8):
                yy = y0 + (y1 - y0) * (k + 0.5) / 8
                for q in (-1, 1):
                    sb(cl, x + q * 0.09 - 0.035, x + q * 0.09 + 0.035, yy - 0.03, yy + 0.03, QT + 0.135, QT + 0.155)
            deco(r, 'dark', cl)
            scr(r, V(x, s * 2.85, QT + 0.14), Z)
            scr(r, V(x, s * 0.35, QT + 0.14), Z, min_cx=0.35)
            anchor(r, V(x, s * 1.5, QT + 0.14), Z)
            # the bogie: a yoke over four wheels
            y = s * LY
            zt = QT + 0.15
            bg = Fine()
            bg.px.box(V(x - 0.22, y - 0.56, zt), V(x + 0.22, y + 0.56, 1.95), 0)
            bg.look(lambda q: q.box(V(x - 0.2, y - 0.54, zt + 0.2), V(x + 0.2, y + 0.54, 1.95), 0).box(V(x - 0.13, y - 0.1, zt + 0.02), V(x + 0.13, y + 0.1, zt + 0.25), 0))
            b = part(f'bogie_{nm}', 'dark', bg, bev=BEV)
            wh, hb = Shape(), Shape()
            for k in (-0.4, -0.18, 0.18, 0.4):
                K.turned(wh, [(0.1, -0.09), (0.1, 0.09)], V(x, y + k, zt + 0.12), axis=X, seg=16)
                K.turned(wh, [(0.125, 0.06), (0.125, 0.1)], V(x, y + k, zt + 0.12), axis=X, seg=16)
                K.turned(hb, [(0.045, -0.23), (0.045, 0.23)], V(x, y + k, zt + 0.15), axis=X, seg=10)
            deco(b, 'metal', wh)
            deco(b, 'steel', hb)
            scr(b, V(x, y + s * 0.56, 1.72), Y * s)
            if nm == 'land':
                scr(b, V(x - 0.22, y, 1.78), -X, min_cx=0.25)
            anchor(b, V(x, y, 1.95), Z)
            mt = Shape().cyl(V(x + (0.33 if nm == 'land' else -0.33), y + 0.3, 1.72), 0.085, 0.22, axis=X, seg=14)
            deco(b, 'crane_b', mt)
        # the sill beam across both bogies
        si = part(f'sill_{nm}', 'crane', bx(x - 0.2, x + 0.2, -2.0, 2.0, 1.96, 2.36), bev=BEV)
        beam_trim(si, 'crane_b', V(x, -2, 2.16), V(x, 2, 2.16), 0.4, 0.4, 5)
        for y, mc in ((-0.35, 0), (0.35, 0.2), (0.95, 0.6), (-0.95, 0.6)):
            scr(si, V(x - 0.2, y, 2.16), -X, not mc, mc)
        for s in (-1, 1):
            scr(si, V(x, s * 2.0, 2.16), Y * s)
            anchor(si, V(x, s * LY, 2.36), Z)
            stripes(si, 'yellow', V(x + 0.2, s * 1.62 + (0.0 if s > 0 else -0.34), 1.98), Y, Z, 0.34, 0.36, 3)


def legs():
    for x, nm in ((RL, 'land'), (RS, 'sea')):
        for s, sd in ((-1, 'front'), (1, 'back')):
            y = s * LY
            lo = part(f'leg_{nm}_{sd}', 'crane', bx(x - 0.19, x + 0.19, y - 0.19, y + 0.19, 2.37, ZP - 0.01), bev=BEV)
            up = part(f'upper_leg_{nm}_{sd}', 'crane', bx(x - 0.19, x + 0.19, y - 0.19, y + 0.19, ZP + 0.42, ZB - 0.01), bev=BEV)
            for p, z0, z1 in ((lo, 2.37, ZP - 0.01), (up, ZP + 0.42, ZB - 0.01)):
                fl, bo = Shape(), Shape()
                for zz in (z0 + 0.03, z1 - 0.03):
                    sb(fl, x - 0.235, x + 0.235, y - 0.235, y + 0.235, zz - 0.025, zz + 0.025, 0.006)
                    for a in (-1, 1):
                        for b in (-1, 1):
                            bolts(bo, [V(x + a * 0.21, y + b * 0.21, zz + 0.025)], Z, 0.014, 0.016)
                deco(p, 'crane_b', fl)
                deco(p, 'dark', bo)
                anchor(p, V(x, y, z1), Z)
            ox = -1 if nm == 'land' else 1
            reel = nm == 'land' and s < 0
            if reel:
                anchor(lo, V(x, y - 0.19, 3.08), -Y)
            elif not (nm == 'land' and s > 0):
                scr(lo, V(x, y + s * 0.19, 2.85), Y * s, True)
                scr(lo, V(x, y + s * 0.19, 3.4), Y * s, min_cx=0.6)
            scr(lo, V(x + ox * 0.19, y, 3.15), X * ox, min_cx=0 if ox < 0 else 0.5)
            if not (nm == 'land' and s > 0):
                scr(up, V(x, y + s * 0.19, 4.65), Y * s, True)
                scr(up, V(x, y + s * 0.19, 5.65), Y * s, min_cx=0.3)
            scr(up, V(x + ox * 0.19, y, 5.15), X * ox, True)
            # a ladder with hoops inside the seaward front leg
            if nm == 'sea' and s < 0:
                for p, z0, z1 in ((lo, 2.45, 3.68), (up, 4.25, 6.0)):
                    ld = Shape()
                    for k in (-0.08, 0.08):
                        sb(ld, x - 0.26, x - 0.24, y + k - 0.008, y + k + 0.008, z0, z1)
                    for k in range(int((z1 - z0) / 0.11)):
                        sb(ld, x - 0.26, x - 0.24, y - 0.08, y + 0.08, z0 + 0.05 + k * 0.11, z0 + 0.065 + k * 0.11)
                    for k in range(int((z1 - z0) / 0.33)):
                        K.torus(ld, V(x - 0.3, y, z0 + 0.2 + k * 0.33), 0.11, 0.007, seg=12, ring=4, a0=60, a1=300)
                    deco(p, 'yellow', ld)
            # stairs zigzag up the back of the landward leg
            if nm == 'land' and s > 0:
                for p, fl in ((lo, ((2.42, 3.05, 1), (3.05, 3.7, -1))), (up, ((4.2, 4.8, 1), (4.8, 5.4, -1), (5.4, 6.02, 1)))):
                    st, hr = Shape(), Shape()
                    for z0, z1, dr in fl:
                        xa, xb = (x - 0.3, x + 0.5) if dr > 0 else (x + 0.5, x - 0.3)
                        for yy in (y + 0.24, y + 0.48):
                            bar(st, V(xa, yy, z0), V(xb, yy, z1), 0.014, 0.05)
                            bar(hr, V(xa, yy, z0 + 0.22), V(xb, yy, z1 + 0.22), 0.012)
                            for k in (0.05, 0.5, 0.95):
                                q = V(xa, yy, z0).lerp(V(xb, yy, z1), k)
                                sb(hr, q.x - 0.006, q.x + 0.006, yy - 0.006, yy + 0.006, q.z, q.z + 0.22)
                        for k in range(8):
                            q = V(xa, 0, z0).lerp(V(xb, 0, z1), (k + 0.5) / 8)
                            sb(st, q.x - 0.05, q.x + 0.05, y + 0.24, y + 0.48, q.z - 0.006, q.z + 0.008)
                        pe = xb + (0.14 if dr > 0 else -0.14)
                        sb(st, min(xb, pe) - 0.02, max(xb, pe) + 0.02, y + 0.19, y + 0.5, z1 - 0.02, z1)
                        railing(hr, [V(pe, y + 0.22, z1), V(pe, y + 0.48, z1)], 0.22, 0.26)
                    deco(p, 'grate', st)
                    deco(p, 'yellow', hr)
    # the drum that winds up the crane's power cable
    c = V(RL, -LY - 0.19, 3.08)
    rl = Fine()
    rl.px.cyl(c - Y * 0.125, 0.5, 0.23, axis=Y, seg=16)
    rl.look(lambda q: K.hoop(q, [(0.3, -0.05), (0.42, -0.05), (0.42, 0.05), (0.3, 0.05)], c - Y * 0.125, axis=Y, seg=32))
    rl.look(lambda q: q.cyl(c - Y * 0.125, 0.2, 0.23, axis=Y, seg=20))
    p = part('cable_reel', 'ink', rl, min_cx=0.0, bev=0.008, seg=1)
    sp = Shape()
    for yy in (0.045, 0.205):
        K.torus(sp, c - Y * yy, 0.49, 0.014, axis=Y, seg=32, ring=6)
        for k in range(8):
            a = k * 45 * D2R + 0.2
            d = V(math.cos(a), 0, math.sin(a))
            bar(sp, c - Y * yy + d * 0.18, c - Y * yy + d * 0.49, 0.02, 0.03)
    deco(p, 'yellow', sp)
    scr(p, c - Y * 0.24, -Y)
    cb = Shape()
    cb.tube([c + V(-0.43, -0.125, 0), c + V(-0.44, -0.125, -0.8), c + V(-0.38, -0.125, -1.6), c + V(-0.3, -0.125, -1.81)], [0.022] * 4, seg=6)
    deco(p, 'ink', cb)


def portal():
    for s, sd in ((-1, 'front'), (1, 'back')):
        y = s * LY
        p = part(f'portal_{sd}', 'crane', bx(RL - 0.24, RS + 0.24, y - 0.2, y + 0.2, ZP, ZP + 0.41), bev=BEV)
        beam_trim(p, 'crane_b', V(RL - 0.24, y, ZP + 0.205), V(RS + 0.24, y, ZP + 0.205), 0.4, 0.41, 3)
        for x in (RL, RS):
            anchor(p, V(x, y, ZP + 0.41), Z)
            scr(p, V(x + (0.42 if x == RL else -0.42), y + s * 0.2, ZP + 0.205), Y * s, x == RL, 0 if x == RL else 0.2)
        rr = railing(Shape(), [V(RL + 0.24, y + s * 0.17, ZP + 0.41), V(RS - 0.24, y + s * 0.17, ZP + 0.41)], 0.24)
        deco(p, 'yellow', rr)
        text(p, 'paint', 'HAVEN 7', V(-0.975, y + s * 0.2, ZP + 0.205), X * -s, Z, 0.17, 0.005, 1.05)
        # the brace between the upper legs
        a, b = V(RL + 0.2, y, ZP + 0.62), V(RS - 0.2, y, ZB - 0.2)
        w = 0.13
        br = Fine().prism([V(a.x, y - 0.12, a.z - w), V(b.x, y - 0.12, b.z - w), V(b.x, y - 0.12, b.z + w), V(a.x, y - 0.12, a.z + w)], Y * 0.24)
        q = part(f'brace_{sd}', 'crane_b', br, bev=BEV)
        gs = Shape()
        for e, k in ((a, 1), (b, -1)):
            sb(gs, min(e.x, e.x + k * 0.3), max(e.x, e.x + k * 0.3), y + s * 0.12 - 0.012, y + s * 0.12 + 0.012, e.z - 0.17 + k * 0.05, e.z + 0.17 + k * 0.05, 0.004)
        deco(q, 'steel', gs)
        m = (a + b) / 2
        d = (b - a) / 4
        scr(q, m + V(0, s * 0.12, 0) - d, Y * s)
        scr(q, m + V(0, s * 0.12, 0) + d, Y * s)
        fl, lm = Shape(), Shape()
        for x in (-1.7, -0.25):
            sb(fl, x - 0.09, x + 0.09, y + s * 0.22 - 0.03, y + s * 0.22 + 0.03, ZP - 0.12, ZP + 0.005, 0.01)
            sb(lm, x - 0.07, x + 0.07, y + s * 0.255 - 0.004, y + s * 0.255 + 0.004, ZP - 0.105, ZP - 0.01)
        deco(p, 'dark', fl)
        deco(p, 'lamp', lm)
    for x, nm in ((RL, 'land'), (RS, 'sea')):
        t = part(f'top_beam_{nm}', 'crane', bx(x - 0.21, x + 0.21, -1.95, 1.95, ZB, ZG - 0.01), bev=BEV)
        ox = -1 if nm == 'land' else 1
        beam_trim(t, 'crane_b', V(x, -1.95, 6.27), V(x, 1.95, 6.27), 0.42, 0.34, 5)
        for s in (-1, 1):
            scr(t, V(x, s * 1.95, 6.27), Y * s)
            scr(t, V(x + ox * 0.21, s * 1.0, 6.27), X * ox, min_cx=0.3)
            anchor(t, V(x, s * GY, ZG - 0.01), Z)
            if nm == 'sea':
                anchor(t, V(x, s * 1.225, ZG - 0.01), Z)


def girder(name, s, x0, x1, screws, tops=(), downs=(), ends=(), walk=True):
    y = s * GY
    p = part(name, 'crane', bx(x0, x1, y - 0.18, y + 0.18, ZG, GT, step=0.45), bev=BEV)
    st, rl, gr, hr = Shape(), Shape(), Shape(), Shape()
    n = max(2, round((x1 - x0) / 0.55))
    for k in range(n + 1):      # stiffeners on the outside, clear of the screws
        x = x0 + 0.03 + (x1 - x0 - 0.06) * k / n
        if all(abs(x - u) > 0.2 for u, *_ in screws):
            sb(st, x - 0.014, x + 0.014, y + s * 0.175 - 0.02, y + s * 0.175 + 0.035, ZG + 0.02, GT - 0.02)
    for zz in (ZG + 0.012, GT - 0.012):
        sb(st, x0, x1, y - 0.205, y + 0.205, zz - 0.012, zz + 0.012)
    deco(p, 'crane_b', st)
    sb(rl, x0, x1, y - 0.03, y + 0.03, GT, GT + 0.03)
    deco(p, 'metal', rl)
    if walk:
        ya, yb = y + s * 0.2, y + s * 0.42
        sb(gr, x0, x1, min(ya, yb), max(ya, yb), GT - 0.03, GT - 0.012)
        m = round((x1 - x0) / 0.7)
        for k in range(m + 1):
            x = x0 + 0.05 + (x1 - x0 - 0.1) * k / m
            bar(gr, V(x, y + s * 0.2, GT - 0.2), V(x, yb, GT - 0.03), 0.02, side=X)
        deco(p, 'grate', gr)
        railing(hr, [V(x0 + 0.02, yb - s * 0.01, GT - 0.012), V(x1 - 0.02, yb - s * 0.01, GT - 0.012)], 0.2, 0.45)
        deco(p, 'yellow', hr)
    for x, *mc in screws:
        scr(p, V(x, y + s * 0.18, ZG + 0.17), Y * s, not mc, mc[0] if mc else 0)
    for x in tops:
        anchor(p, V(x, y, GT), Z)
    for x in downs:
        scr(p, V(x, y, ZG), -Z, True)
    for sx in ends:
        anchor(p, V(x0 if sx < 0 else x1, y, (ZG + GT) / 2), X * sx)
    return p


def girders():
    for s, sd in ((-1, 'front'), (1, 'back')):
        g = girder(f'girder_{sd}', s, -4.55, 1.02, [(-3.6,), (-3.02, 0.3), (-1.65,), (-0.55, 0.2)], tops=(-4.0, -2.1), downs=(-4.17,), ends=(-1,))
        b1 = girder(f'boom_{sd}', s, 1.05, 2.89, [(1.4,), (2.15, 0.3)], tops=(2.62,))
        b2 = girder(f'boom_tip_{sd}', s, 2.91, 5.42, [(3.08,), (4.3,), (4.85, 0.2)], tops=(3.31,), downs=(5.08,), ends=(1,))
        hg = Shape()        # the hinge the boom swings up on
        for yy in (-0.23, 0.23):
            hg.cyl(V(1.035, s * GY + yy, GT - 0.02), 0.11, 0.05, axis=Y, seg=18)
        deco(g, 'steel', hg)
        lm, fl = Shape(), Shape()
        for x in (1.25, 2.1):
            sb(fl, x - 0.08, x + 0.08, s * GY - 0.06, s * GY + 0.06, ZG - 0.09, ZG + 0.005, 0.01)
            sb(lm, x - 0.065, x + 0.065, s * GY - 0.045, s * GY + 0.045, ZG - 0.1, ZG - 0.088)
        if s > 0:
            deco(b1, 'dark', fl)
            deco(b1, 'lamp', lm)
        fl, lm = Shape(), Shape()
        for x in (3.6, 4.5):
            sb(fl, x - 0.08, x + 0.08, s * GY - 0.06, s * GY + 0.06, ZG - 0.09, ZG + 0.005, 0.01)
            sb(lm, x - 0.065, x + 0.065, s * GY - 0.045, s * GY + 0.045, ZG - 0.1, ZG - 0.088)
        deco(b2, 'dark', fl)
        deco(b2, 'lamp', lm)
        text(b2, 'paint', 'HAVEN', V(3.69, s * (GY + 0.185), ZG + 0.24), X * -s, Z, 0.17, 0.004, 1.05)
    for x0, x1, o, nm in ((-4.72, -4.56, -1, 'girder_end'), (5.43, 5.59, 1, 'boom_end')):
        e = part(nm, 'yellow', bx(x0, x1, -0.72, 0.72, ZG, GT), bev=BEV)
        xo = x0 if o < 0 else x1
        for y in (-0.42, 0.42):
            scr(e, V(xo, y, ZG + 0.25), X * o)
        k0 = V(xo, 0.15 * o * -1, ZG + 0.02)
        stripes(e, 'ink', k0, Y * o, Z, 0.3, 0.46, 2)
        rl = Shape()
        railing(rl, [V((x0 + x1) / 2, -0.7, GT), V((x0 + x1) / 2, 0.7, GT)], 0.21, 0.35)
        deco(e, 'dark', rl)
        lp = Shape().cyl(V((x0 + x1) / 2, 0, GT + 0.25), 0.035, 0.07, seg=12)
        deco(e, 'red_l', lp)


def tower():
    AZ = 9.12
    for s, sd in ((-1, 'front'), (1, 'back')):
        q = [V(0.38, s * 1.07, ZG), V(0.38, s * 1.43, ZG), V(0.38, s * 0.67, AZ), V(0.38, s * 0.33, AZ)]
        m = part(f'mast_{sd}', 'crane', Fine().prism(q, X * 0.34), bev=BEV)
        at = lambda z: s * (1.25 - 0.75 * (z - ZG) / (AZ - ZG))  # noqa: E731
        scr(m, V(0.38, at(7.3), 7.3), -X)
        scr(m, V(0.72, at(7.15), 7.15), X, min_cx=0.2)
        scr(m, V(0.38, at(8.45), 8.45), -X, min_cx=0.45)
        anchor(m, V(0.72, at(7.93), 7.93), X)
        anchor(m, V(0.55, s * 0.5, AZ), Z)
        pl, ld = Shape(), Shape()
        sb(pl, 0.33, 0.77, s * 1.25 - 0.23, s * 1.25 + 0.23, ZG - 0.004, ZG + 0.04, 0.006)
        deco(m, 'crane_b', pl)
        if s > 0:
            for k in range(20):
                z = 6.65 + k * 0.12
                sb(ld, 0.47, 0.63, at(z) + 0.2, at(z) + 0.215, z, z + 0.014)
            for xx in (0.47, 0.63):
                bar(ld, V(xx, at(6.6) + 0.207, 6.6), V(xx, at(9.0) + 0.207, 9.0), 0.014, side=X)
            deco(m, 'yellow', ld)
    t = part('mast_tie', 'crane_b', bx(0.727, 0.88, -1.02, 1.02, 7.74, 8.12), bev=BEV)
    scr(t, V(0.88, -0.27, 7.93), X)
    scr(t, V(0.88, 0.27, 7.93), X)
    stripes(t, 'yellow', V(0.88, 0.55, 7.76), Y, Z, 0.42, 0.34, 3)
    stripes(t, 'yellow', V(0.88, -0.97, 7.76), Y, Z, 0.42, 0.34, 3)
    h = part('mast_head', 'crane', bx(0.3, 0.8, -0.92, 0.92, AZ + 0.008, 9.5), bev=BEV)
    for y in (-0.5, 0.5):
        scr(h, V(0.55, y, 9.5), Z)
    scr(h, V(0.55, -0.92, 9.31), -Y)
    scr(h, V(0.55, 0.92, 9.31), Y)
    sv, rm, rl = Shape(), Shape(), Shape()
    for y in (-0.12, 0.12):
        K.hoop(sv, [(0.03, -0.03), (0.17, -0.03), (0.2, -0.045), (0.2, -0.02), (0.175, 0), (0.2, 0.02), (0.2, 0.045), (0.17, 0.03), (0.03, 0.03)], V(0.55, y, 9.62), axis=Y, seg=24)
    deco(h, 'yellow', sv)
    rm.cyl(V(0.55, 0, 9.62), 0.03, 0.42, axis=Y, seg=10)
    for y in (-0.2, 0.2):
        sb(rm, 0.47, 0.63, y - 0.012, y + 0.012, 9.49, 9.68)
    rm.cyl(V(0.36, -0.2, 9.75), 0.01, 0.5, seg=6)
    for k in range(3):
        a = k * 120 * D2R
        bar(rm, V(0.36, -0.2, 9.98), V(0.36 + 0.09 * math.cos(a), -0.2 + 0.09 * math.sin(a), 9.98), 0.007)
        rm.blob(V(0.36 + 0.1 * math.cos(a), -0.2 + 0.1 * math.sin(a), 9.98), (0.024, 0.024, 0.024), seg=8, rings=5)
    deco(h, 'dark', rm)
    railing(rl, [V(0.33, -0.89, 9.5), V(0.33, 0.89, 9.5)], 0.18, 0.4)
    deco(h, 'yellow', rl)
    deco(h, 'red_l', Shape().cyl(V(0.72, -0.2, 9.54), 0.04, 0.09, seg=12).cyl(V(0.72, 0.2, 9.54), 0.04, 0.09, seg=12))
    # the stays that carry the boom, and those that hold the mast back
    for s, sd in ((-1, 'front'), (1, 'back')):
        y = s * GY
        for nm, a, b, two in (('forestay', V(0.83, y, 9.34), V(4.65, y, 7.17), True), ('short_stay', V(0.83, y, 9.2), V(1.95, y, 7.17), False), ('backstay', V(0.27, y, 9.3), V(-1.3, y, 7.17), True)):
            st = Fine()
            d = (b - a).normalized()
            e = b - d * 0.1
            sd_ = Y
            bar(st, a, e, 0.05, 0.085, sd_)
            bar(st.px, a, e, 0.05, 0.085, sd_)
            st.prism([V(b.x + u, y - 0.07, z) for u, z in ((-0.2, GT + 0.015), (0.2, GT + 0.015), (0.2, 7.08), (0.09, 7.34), (-0.09, 7.34), (-0.2, 7.08))], Y * 0.14)
            f = part(f'{nm}_{sd}', 'steel', st, min_cx=0.0 if two else 0.2, bev=0.008, seg=1)
            scr(f, V(b.x, y + s * 0.07, 7.18), Y * s, min_cx=0.0 if two else 0.2)
            jn = Shape()
            for k in ((0.35, 0.7) if two else (0.5,)):
                q = a.lerp(b, k)
                fr = frame(q, d, Y, d.cross(Y))
                jn.box(V(-0.09, -0.045, -0.06), V(0.09, 0.045, 0.06), 0.006, fr)
            deco(f, 'yellow', jn)


def machinery_house():
    x0, x1, y1, z0, z1 = -4.36, -1.74, 0.9, 7.1, 7.96
    xm = -3.05
    fl = part('winch_floor', 'house_b', bx(x0, x1, -y1, y1, GT + 0.005, z0 - 0.005), bev=0.012)
    scr(fl, V(-4.18, 0, GT + 0.005), -Z, True)
    for s, sd in ((-1, 'front'), (1, 'back')):
        for a, b in ((x0, xm - 0.004), (xm + 0.004, x1)):
            w = part(f'winch_wall_{sd}', 'house', bx(a, b, min(s * (y1 - 0.13), s * y1), max(s * (y1 - 0.13), s * y1), z0, z1 - 0.005), bev=0.014)
            m = (a + b) / 2
            scr(w, V(a + 0.3, s * y1, 7.29), Y * s)
            scr(w, V(b - 0.3, s * y1, 7.29), Y * s, min_cx=0.3)
            ri, wi, fr_ = Shape(), Shape(), Shape()
            for k in range(1, 9):
                x = a + (b - a) * k / 9
                sb(ri, x - 0.006, x + 0.006, s * y1 - 0.006, s * y1 + 0.006, z0 + 0.4, z1 - 0.05)
            deco(w, 'house_b', ri)
            if (a == x0) == (s < 0):
                text(w, 'crane', 'HAVEN', V(m, s * (y1 + 0.004), 7.7), X * -s, Z, 0.24, 0.008, 1.05)
            else:
                for k in (-0.3, 0.3):
                    sb(fr_, m + k - 0.17, m + k + 0.17, s * y1 - 0.01, s * y1 + 0.01, 7.56, 7.86)
                    sb(wi, m + k - 0.145, m + k + 0.145, s * y1 - 0.014, s * y1 + 0.014, 7.585, 7.835)
                deco(w, 'dark', fr_)
                deco(w, 'glass', wi)
    for o, x, nm in ((-1, x0, 'end'), (1, x1, 'front')):
        w = part(f'winch_wall_{nm}', 'house', bx(min(x, x - o * 0.13), max(x, x - o * 0.13), -y1 + 0.135, y1 - 0.135, z0, z1 - 0.005), bev=0.014)
        scr(w, V(x, 0.5, 7.4), X * o)
        scr(w, V(x, -0.5, 7.4), X * o, min_cx=0.4)
        dr, h = Shape(), Shape()
        sb(dr, x - 0.01, x + 0.01, -0.18, 0.18, z0 + 0.03, 7.78, 0.004)
        deco(w, 'crane', dr)
        sb(h, x + o * 0.02 - 0.012, x + o * 0.02 + 0.012, 0.1, 0.13, 7.38, 7.48)
        sb(h, x - 0.014, x + 0.014, -0.11, 0.05, 7.56, 7.7)
        deco(w, 'dark', h)
    for a, b, k in ((x0 - 0.05, xm - 0.004, 0), (xm + 0.004, x1 + 0.05, 1)):
        r = part('winch_roof', 'house_b', bx(a, b, -y1 - 0.05, y1 + 0.05, z1, z1 + 0.15), min_cx=0, bev=0.02)
        m = (a + b) / 2
        for y, mc in ((-0.62, 0), (0.62, 0)):
            scr(r, V(m - 0.35 + 0.7 * (y > 0), y, z1 + 0.15), Z, min_cx=mc)
        scr(r, V(m + 0.35, -0.62, z1 + 0.15), Z, min_cx=0.55)
        ac, sl = Shape(), Shape()
        sb(ac, m - 0.3, m + 0.3, -0.24, 0.24, z1 + 0.15, z1 + 0.36, 0.02)
        for i in range(2):
            K.hoop(sl, [(0.03, 0), (0.12, 0), (0.12, 0.03), (0.03, 0.03)], V(m - 0.15 + i * 0.3, 0, z1 + 0.35), seg=18)
            for q in range(5):
                an = q * 72 * D2R
                bar(sl, V(m - 0.15 + i * 0.3, 0, z1 + 0.375), V(m - 0.15 + i * 0.3 + 0.11 * math.cos(an), 0.11 * math.sin(an), z1 + 0.375), 0.03, 0.006)
        deco(r, 'metal', ac)
        deco(r, 'dark', sl)
        rl = railing(Shape(), [V(a + 0.03, -y1 - 0.02, z1 + 0.15), V(b - 0.03, -y1 - 0.02, z1 + 0.15)], 0.16, 0.45)
        railing(rl, [V(a + 0.03, y1 + 0.02, z1 + 0.15), V(b - 0.03, y1 + 0.02, z1 + 0.15)], 0.16, 0.45)
        deco(r, 'yellow', rl)
    # inside: two winches with their ropes, a motor and the switchgear
    for i, x in enumerate((-3.85, -2.2)):
        dm = Fine()
        dm.px.box(V(x - 0.2, -0.68, z0), V(x + 0.2, 0.68, z0 + 0.13), 0).cyl(V(x, 0, 7.46), 0.22, 1.2, axis=Y, seg=16)
        prof = []
        for k in range(17):
            yy = -0.48 + k * 0.06
            prof += [(0.2, yy - 0.03), (0.232, yy)]
        prof.append((0.2, 0.51))
        dm.look(lambda q: K.turned(q, prof, V(x, 0, 7.46), axis=Y, seg=26))
        d = part('winch', 'rope', dm)
        fr_, cp = Shape(), Shape()
        for yy in (-0.55, 0.55):
            fr_.cyl(V(x, yy, 7.46), 0.28, 0.04, axis=Y, seg=26)
            sb(fr_, x - 0.12, x + 0.12, yy + (0.05 if yy > 0 else -0.09), yy + (0.09 if yy > 0 else -0.05), z0 + 0.02, 7.49)
        sb(fr_, x - 0.2, x + 0.2, -0.68, 0.68, z0 + 0.002, z0 + 0.06)
        deco(d, 'yellow', fr_)
        cp.cyl(V(x, 0, 7.46), 0.06, 1.32, axis=Y, seg=12)
        deco(d, 'metal', cp)
        scr(d, V(x, 0, 7.68), Z)
        anchor(fl, V(x, 0.35, z0 - 0.005), Z)
    mo = Fine()
    mo.px.box(V(-3.36, -0.62, z0), V(-2.72, -0.06, 7.55), 0)
    mo.look(lambda q: q.cyl(V(-3.1, -0.34, 7.33), 0.2, 0.5, axis=X, seg=24).box(V(-2.86, -0.6, z0), V(-2.72, -0.08, 7.55), 0).box(V(-3.36, -0.52, z0), V(-2.72, -0.16, 7.18), 0))
    m = part('winch_motor', 'c_teal', mo, bev=0.01)
    fn = Shape()
    for k in range(7):
        K.hoop(fn, [(0.19, -0.008), (0.222, -0.008), (0.222, 0.008), (0.19, 0.008)], V(-3.3 + k * 0.06, -0.34, 7.33), axis=X, seg=20)
    deco(m, 'steel', fn)
    scr(m, V(-3.05, -0.34, 7.55), Z)
    ca = part('switchgear', 'c_grey', bx(-3.4, -2.68, 0.12, 0.62, z0, 7.72), min_cx=0.15, bev=0.012)
    sw, lt, lr = Shape(), Shape(), Shape()
    for k in range(3):
        sb(sw, -3.38 + k * 0.235, -3.17 + k * 0.235, 0.112, 0.125, z0 + 0.05, 7.68)
        sb(lt, -3.35 + k * 0.235, -3.32 + k * 0.235, 0.105, 0.115, 7.6, 7.63)
        sb(lr, -3.29 + k * 0.235, -3.26 + k * 0.235, 0.105, 0.115, 7.6, 7.63)
    deco(ca, 'steel', sw)
    deco(ca, 'green_l', lt)
    deco(ca, 'red_l', lr)
    scr(ca, V(-3.04, 0.37, 7.72), Z, min_cx=0.15)


def trolley():
    f = part('trolley', 'yellow', bx(SC - 0.6, SC + 0.6, -0.78, 0.78, GT + 0.005, 7.13), bev=0.016)
    for x, y, mc in ((-0.4, -0.58, 0), (0.4, 0.58, 0), (0.4, -0.58, 0.4), (-0.4, 0.58, 0.4)):
        scr(f, V(SC + x, y, 7.13), Z, min_cx=mc)
    anchor(f, V(SC, 0, 7.13), Z)
    w = Shape()
    for sx in (-1, 1):
        for sy in (-1, 1):
            w.cyl(V(SC + sx * 0.62, sy * GY, GT + 0.09), 0.085, 0.09, axis=Y, seg=16)
    deco(f, 'dark', w)
    h = part('trolley_house', 'house', bx(SC - 0.36, SC + 0.36, -0.3, 0.3, 7.14, 7.55), bev=0.02)
    scr(h, V(SC, 0, 7.55), Z)
    scr(h, V(SC + 0.36, 0, 7.36), X)
    scr(h, V(SC - 0.36, 0, 7.36), -X, min_cx=0.4)
    vt = Shape()
    for s in (-1, 1):
        for k in range(5):
            sb(vt, SC - 0.25, SC + 0.25, s * 0.3 - 0.006, s * 0.3 + 0.006, 7.2 + k * 0.055, 7.225 + k * 0.055)
    deco(h, 'dark', vt)
    rp = Shape()
    for x in (-0.3, 0.3):
        for y in (-0.2, 0.2):
            rp.cyl(V(SC + x, y, 6.02), 0.013, 1.98, seg=6)
    deco(f, 'rope', rp)
    # what hangs from it: the head block with its sheaves, the spreader and a container
    ZC = 4.1
    c = container('hanging_container', 'c_teal', SC, 0, ZC, [('+x', -0.5, LOW), ('+x', 0.5, LOW, 0.3), ('-x', -0.5, LOW, 0.5), ('-x', 0.5, LOW), ('-y', 0, 0), ('+y', 0, 0)], (-0.62, 0.62), logo='NOORD')
    zs = ZC + CH + 0.008
    s = Fine()
    s.px.box(V(SC - 0.33, -0.86, zs), V(SC + 0.33, 0.86, zs + 0.17), 0)
    s.look(lambda q: q.box(V(SC - 0.13, -0.8, zs + 0.02), V(SC + 0.13, 0.8, zs + 0.17), 0).box(V(SC - 0.33, -0.86, zs), V(SC + 0.33, -0.7, zs + 0.15), 0).box(V(SC - 0.33, 0.7, zs), V(SC + 0.33, 0.86, zs + 0.15), 0)
           .box(V(SC - 0.29, -0.42, zs + 0.01), V(SC + 0.29, 0.42, zs + 0.17), 0))
    sp = part('spreader', 'yellow', s, bev=0.012)
    fp = Shape()
    for sx in (-1, 1):
        for sy in (-1, 1):
            sb(fp, SC + sx * 0.355 - 0.03, SC + sx * 0.355 + 0.03, sy * 0.78 - 0.06, sy * 0.78 + 0.06, zs - 0.09, zs + 0.13, 0.008)
    deco(sp, 'dark', fp)
    scr(sp, V(SC, -0.63, zs + 0.17), Z)
    scr(sp, V(SC, 0.63, zs + 0.17), Z)
    anchor(sp, V(SC, 0, zs + 0.17), Z)
    zh = zs + 0.178
    hb = part('head_block', 'crane', bx(SC - 0.4, SC + 0.4, -0.27, 0.27, zh, zh + 0.18), bev=0.016)
    scr(hb, V(SC, 0, zh + 0.18), Z)
    sv = Shape()
    for x in (-0.3, 0.3):
        for y in (-0.2, 0.2):
            K.hoop(sv, [(0.02, -0.025), (0.09, -0.025), (0.09, 0.025), (0.02, 0.025)], V(SC + x, y, zh + 0.2), axis=X, seg=16)
    deco(hb, 'metal', sv)
    return c


def cab():
    x0, x1, y0, y1, z0, z1 = 1.32, 2.06, -0.98, -0.24, 5.45, 6.42
    sh = Fine()
    bx(x0, x1, y0 + 0.1, y1, z0, z0 + 0.1, sh=sh)
    bx(x0, x1, y0 + 0.1, y1, z1 - 0.1, z1, sh=sh)
    bx(x0, x1, y1 - 0.08, y1 - 0.003, z0 + 0.05, z1 - 0.05, sh=sh)
    bx(x0 + 0.003, x0 + 0.08, y0 + 0.1, y1, z0 + 0.05, z1 - 0.05, sh=sh)
    bx(x1 - 0.08, x1 - 0.003, y0 + 0.1, y1, z0 + 0.05, z0 + 0.36, sh=sh)
    bx(x1 - 0.08, x1 - 0.003, y0 + 0.1, y0 + 0.17, z0 + 0.05, z1 - 0.05, sh=sh)
    c = part('cab', 'house', sh, bev=0.012)
    gl = Shape()
    sb(gl, x1 - 0.05, x1 - 0.03, y0 + 0.16, y1 - 0.07, z0 + 0.35, z1 - 0.09)
    sb(gl, x0 - 0.006, x0 + 0.01, y0 + 0.22, y1 - 0.42, z0 + 0.42, z1 - 0.2)
    deco(c, 'glass', gl)
    scr(c, V(x0, y1 - 0.2, 5.8), -X)
    scr(c, V((x0 + x1) / 2, y1, 6.12), Y)
    hg = Shape()
    for x in (x0 + 0.1, x1 - 0.1):
        sb(hg, x - 0.04, x + 0.04, -0.6, -0.4, z1 - 0.005, ZG + 0.01)
    deco(c, 'steel', hg)
    f = part('cab_window', 'house', bx(x0, x1, y0, y0 + 0.095, z0, z1), bev=0.012)
    gl, wp = Shape(), Shape()
    sb(gl, x0 + 0.05, x1 - 0.05, y0 - 0.006, y0 + 0.02, z0 + 0.36, z1 - 0.1)
    deco(f, 'glass', gl)
    bar(wp, V(1.55, y0 - 0.012, z0 + 0.4), V(1.72, y0 - 0.012, z0 + 0.7), 0.01, 0.016)
    deco(f, 'ink', wp)
    sb(vi := Shape(), x0 - 0.02, x1 + 0.02, y0 - 0.08, y0 + 0.02, z1 - 0.07, z1 - 0.04)
    deco(f, 'crane', vi)
    scr(f, V((x0 + x1) / 2, y0, z0 + 0.18), -Y)
    # the operator
    m = V((x0 + x1) / 2, -0.55, z0 + 0.1)
    a = Fine()
    a.px.box(m + V(-0.17, -0.15, 0.01), m + V(0.17, 0.17, 0.62), 0)
    a.look(lambda q: K.blend(q, [(m + V(0, 0.02, 0.33), (0.13, 0.1, 0.16)), (m + V(-0.08, -0.1, 0.2), (0.055, 0.13, 0.055)), (m + V(0.08, -0.1, 0.2), (0.055, 0.13, 0.055)),
                                     (m + V(-0.14, -0.07, 0.32), (0.04, 0.12, 0.045)), (m + V(0.14, -0.07, 0.32), (0.04, 0.12, 0.045))], 0.05))
    o = part('operator', 'suit', a)
    deco(o, 'skin', Shape().blob(m + V(0, 0, 0.55), (0.085, 0.09, 0.1), seg=14, rings=9))
    deco(o, 'helmet', Shape().blob(m + V(0, 0.005, 0.6), (0.1, 0.105, 0.075), seg=14, rings=8))
    st = Shape()
    sb(st, m.x - 0.17, m.x + 0.17, m.y - 0.13, m.y + 0.17, m.z - 0.005, m.z + 0.12, 0.02)
    sb(st, m.x - 0.15, m.x + 0.15, m.y + 0.1, m.y + 0.17, m.z + 0.1, m.z + 0.5, 0.02)
    deco(o, 'dark', st)
    scr(o, m + V(0, -0.1, 0.35), -Y)


# ===================================================================== the ship =====================================================================
DK, S0, S1 = 1.85, -3.2, 3.15   # her deck, bow and stern


def half(y, z):
    """Half her width at y and z: a full bow with some flare, and a stern that narrows a little."""
    w = 1.1
    if y < -1.5:
        t = min(0.985, (-1.5 - y) / 1.72)
        w *= (1 - t ** 2.5) ** 0.55
        w -= 0.16 * t * (DK - z) / (DK - WL)
    if y > 2.5:
        w -= 0.14 * ((y - 2.5) / 0.65) ** 2
    return max(0.05, w)


def hull_piece(name, m, y0, y1, zs, n, bev=0.016):
    """A solid slice of the hull between y0 and y1, through the heights zs."""
    sh = Fine()
    for bm, nn in ((sh.bm, n), (sh.px.bm, max(1, n // 2) if y0 > -1.5 and y1 < 2.5 else n)):
        ys = [y0 + (y1 - y0) * k / nn for k in range(nn + 1)]
        if y0 < -2:             # finer towards the round of the bow
            ys = [y0 + (y1 - y0) * (k / nn) ** 1.5 for k in range(nn + 1)]
        rows = [[bm.verts.new(V(SC + half(y, z), y, z)) for y in ys] + [bm.verts.new(V(SC - half(y, z), y, z)) for y in reversed(ys)] for z in zs]
        L = len(rows[0])
        for a, b in zip(rows, rows[1:]):
            for i in range(L):
                f = bm.faces.new((a[i], a[(i + 1) % L], b[(i + 1) % L], b[i]))
                f.smooth = i not in (nn, L - 1)
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
    return part(name, m, sh, bev=bev)


def hull_at(y, z, s):
    p = V(SC + s * half(y, z), y, z)
    a = V(SC + s * half(y + 0.01, z), y + 0.01, z) - V(SC + s * half(y - 0.01, z), y - 0.01, z)
    b = V(SC + s * half(y, z + 0.01), y, z + 0.01) - V(SC + s * half(y, z - 0.01), y, z - 0.01)
    n = a.cross(b).normalized()
    return p, n if n.x * s > 0 else -n


def ship():
    base = hull_piece('ship_bottom', 'boot', S0, S1, (WL + 0.006, 0.93), 26, bev=0.012)
    bow = hull_piece('ship_bow', 'hull', S0, -1.03, (0.936, 1.25, 1.55, DK), 14)
    stern = hull_piece('ship_stern', 'hull', 1.05, S1, (0.936, DK), 10)
    for x, y in ((2.5, -0.45), (3.3, 0.45), (2.9, -1.9), (2.9, 2.1)):
        anchor(base, V(x, y, 0.93), Z)
    for p, r, sc in ((bow, (-3.0, -1.1), ((-2.5, 1.45, 1), (-1.4, 1.35, 1))), (stern, (1.1, 3.1), ((1.45, 1.4, 1), (2.75, 1.4, 1)))):
        for y, z, s in sc:
            q, n = hull_at(y, z, s)
            scr(p, q, n)
        wb = Shape()
        for s in (-1, 1):
            K.skin(wb, lambda y, z: hull_at(y, z, s), r, (1.7, 1.75), (12, 1), 0.005)
            K.skin(wb, lambda y, z: hull_at(y, z, s), r, (0.95, 0.985), (12, 1), 0.005)
        o = deco(p, 'ship', wb)
        o['decal'] = 1
    scr(stern, V(SC - 0.5, S1, 1.4), Y)
    scr(stern, V(SC + 0.5, S1, 1.4), Y, min_cx=0.3)
    text(stern, 'ship', 'ZWALUW', V(SC, S1 + 0.002, 1.66), -X, Z, 0.13, 0.003, 1.1)
    text(stern, 'ship', 'DELFZIJL', V(SC, S1 + 0.002, 1.12), -X, Z, 0.075, 0.0, 1.1)
    # bow: the anchors, portholes, her name
    an, hw = Shape(), Shape()
    for s in (-1, 1):
        q, n = hull_at(-2.86, 1.5, s)
        hw.cyl(q, 0.07, 0.03, axis=n, seg=14)
        q2 = q + n * 0.03
        sb(an, q2.x - 0.014, q2.x + 0.014, q2.y - 0.014, q2.y + 0.014, q2.z - 0.24, q2.z)
        t = Z.cross(n).normalized()
        for k in (-1, 1):
            bar(an, q2 - Z * 0.23, q2 - Z * 0.13 + t * k * 0.09, 0.022, side=n)
    deco(bow, 'metal', an)
    deco(bow, 'dark', hw)
    nm = Shape()
    for s in (-1, 1):
        q, n = hull_at(-1.95, 1.5, s)
        ex = Z.cross(n).normalized()
        K.letters(nm, 'ZWALUW', frame(q + n * 0.012, ex, n.cross(ex), n), 0.15, 0.03, 0.004, 1.15)
    deco(bow, 'ship', nm)
    ph, pr = Shape(), Shape()
    for y in (1.85, 2.1, 2.35):
        for s in (-1, 1):
            q, n = hull_at(y, 1.45, s)
            ph.cyl(q, 0.045, 0.012, axis=n, seg=12)
            K.torus(pr, q, 0.05, 0.01, axis=n, seg=14, ring=5)
    deco(stern, 'glass', ph)
    deco(stern, 'metal', pr)
    for p, yy in ((bow, (S0 + 0.04, -1.05)), (stern, (1.07, S1 - 0.03))):       # deck paint
        dk = Shape()
        K.skin(dk, lambda y, u: (V(SC + u * (half(y, DK) - 0.05), y, DK), Z), yy, (-1, 1), (14, 2), 0.004)
        o = deco(p, 'deck', dk)
        o['decal'] = 1
        wr = Shape()
        for s in (-1, 1):
            ps = [V(SC + s * (half(y, DK) - 0.03), y, DK) for y in [yy[0] + (yy[1] - yy[0]) * k / 8 for k in range(9)]]
            if p is stern:
                ps = [q for q in ps if q.y > 1.0]
            railing(wr, ps, 0.17, 0.3, 0.012)
        deco(p, 'ship', wr)
    # amidships: two side walls round a hold with two more containers
    for s, sd in ((-1, 'port'), (1, 'starboard')):
        xo, xi, xl = SC + s * 1.1, SC + s * 0.94, SC + s * 0.72
        w = Fine()
        bx(min(xo, xi), max(xo, xi), -1.022, 1.042, 0.936, DK, sh=w, step=0.35)
        bx(min(xo - s * 0.004, xl), max(xo - s * 0.004, xl), -1.02, 1.04, DK - 0.1, DK - 0.002, sh=w, step=0.35)
        p = part(f'ship_side_{sd}', 'hull', w, bev=0.012)
        for y in (-0.55, 0.55):
            anchor(p, V(SC + s * 0.87, y, DK - 0.002), Z, min_cx=0 if y < 0 else 0.4)
        ln = Shape()
        for z0, z1 in ((1.7, 1.75), (0.95, 0.985)):
            sb(ln, xo - 0.004, xo + 0.004, -1.02, 1.04, z0, z1)
        deco(p, 'ship', ln)
        if s > 0:
            for y in (-0.72, 0.72):
                scr(p, V(xo, y, 1.33), X)
            text(p, 'ship', 'ZWALUW', V(xo + 0.002, 0, 1.33), Y, Z, 0.2, 0.006)
        container('hold_container', 'c_orange' if s < 0 else 'c_green', SC + s * 0.4, 0, 0.936, [('+z', 0, -0.45), ('+z', 0, 0.45, 0.4)], logo=None)
    for s, sd in ((-1, 'fore'), (1, 'aft')):
        y0, y1 = (-1.0, 0.006) if s < 0 else (0.014, 1.02)
        h = part(f'hatch_{sd}', 'hatch', bx(SC - 1.05, SC + 1.05, y0, y1, DK + 0.006, DK + 0.18), bev=0.014)
        for q, mc in ((-0.85, 0), (0.85, 0)):
            scr(h, V(SC + q, (y0 + y1) / 2, DK + 0.18), Z, min_cx=mc)
        rb = Shape()
        for k in range(1, 7):
            x = SC - 0.62 + k * 0.18 - 0.01
            sb(rb, x - 0.02, x + 0.02, y0 + 0.05, y1 - 0.05, DK + 0.175, DK + 0.2, 0.004)
        deco(h, 'c_cream', rb)
    # the boxes she still carries on her foredeck
    for i, (s, z, m, lg) in enumerate(((-1, 0, 'c_blue', 'ZEE'), (1, 0, 'c_red', 'NOORD'), (-1, 1, 'c_cream', None), (1, 1, 'c_plum', 'ZEE'))):
        zz = DK + 0.012 + z * (CH + 0.008)
        sc = [('-y', 0, 0.06, 0 if z else 0.2)] + ([('+x', -0.45, LOW), ('+x', 0.45, LOW, 0.35)] if s > 0 else [('+y', 0, 0)])
        if z:
            sc.append(('+z', 0, -0.4))
            sc.append(('+z', 0, 0.4, 0.5))
        container('deck_container', m, SC + s * 0.4, -1.92, zz, sc, () if z else (0.2,), logo=lg, logo_m='crane' if m == 'c_cream' else 'paint')
        anchor(bow, V(SC + s * 0.4, -1.75, DK), Z)
    # forecastle: a raised bow with the anchor winch and a light mast
    fc = Fine()
    for bm, nn in ((fc.bm, 12), (fc.px.bm, 6)):
        ys = [S0 + (-2.82 - S0) * (k / nn) ** 1.5 for k in range(nn + 1)]
        rows = [[bm.verts.new(V(SC + half(y, DK) - 0.02, y, z)) for y in ys] + [bm.verts.new(V(SC - half(y, DK) + 0.02, y, z)) for y in reversed(ys)] for z in (DK + 0.006, DK + 0.2)]
        L = len(rows[0])
        for i in range(L):
            bm.faces.new((rows[0][i], rows[0][(i + 1) % L], rows[1][(i + 1) % L], rows[1][i]))
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[1])
    f = part('forecastle', 'ship', fc, bev=0.012)
    scr(f, V(SC, -2.97, DK + 0.2), Z)
    ms = Shape().cyl(V(SC, -3.15, DK + 0.5), 0.018, 0.62, seg=8)
    bar(ms, V(SC - 0.12, -3.15, DK + 0.62), V(SC + 0.12, -3.15, DK + 0.62), 0.014)
    ms.cyl(V(SC - 0.33, -2.93, DK + 0.25), 0.07, 0.16, axis=X, seg=12)
    deco(f, 'dark', ms)
    deco(f, 'lamp', Shape().blob(V(SC, -3.15, DK + 0.83), (0.03, 0.03, 0.035), seg=10, rings=6))
    bridge(stern)


def windows(host, y_or_x, axis, at, z, n, w=0.12, h=0.12, gap=0.2, mid=0.0):
    g, r = Shape(), Shape()
    for k in range(n):
        c = mid + (k - (n - 1) / 2) * gap
        if axis == 'x':
            sb(r, at - 0.006, at + 0.006, c - w / 2 - 0.014, c + w / 2 + 0.014, z - h / 2 - 0.014, z + h / 2 + 0.014)
            sb(g, at - 0.01, at + 0.01, c - w / 2, c + w / 2, z - h / 2, z + h / 2)
        else:
            sb(r, c - w / 2 - 0.014, c + w / 2 + 0.014, at - 0.006, at + 0.006, z - h / 2 - 0.014, z + h / 2 + 0.014)
            sb(g, c - w / 2, c + w / 2, at - 0.01, at + 0.01, z - h / 2, z + h / 2)
    deco(host, 'metal', r)
    deco(host, 'glass', g)


def bridge(stern):
    y0, y1 = 1.14, 2.1
    a = part('ship_cabins', 'ship', bx(SC - 0.95, SC + 0.95, y0, y1, DK + 0.006, 2.5), bev=0.018)
    b = part('ship_cabins_top', 'ship', bx(SC - 0.86, SC + 0.86, y0 + 0.02, y1 - 0.08, 2.508, 3.12), bev=0.018)
    for x in (-0.5, 0.5):
        anchor(stern, V(SC + x, 1.62, DK), Z)
        anchor(a, V(SC + x, 1.6, 2.5), Z)
    scr(a, V(SC + 0.95, 1.35, 2.18), X)
    scr(a, V(SC - 0.62, y1, 2.18), Y)
    scr(a, V(SC + 0.62, y1, 2.18), Y, min_cx=0.3)
    scr(b, V(SC + 0.86, 1.58, 2.7), X)
    scr(b, V(SC - 0.5, y1 - 0.08, 2.7), Y)
    scr(b, V(SC + 0.5, y1 - 0.08, 2.7), Y, min_cx=0.3)
    windows(a, None, 'x', SC + 0.95, 2.22, 2, mid=1.8)
    windows(a, None, 'x', SC - 0.95, 2.22, 4, mid=1.62)
    windows(a, None, 'y', y0, 2.26, 7, gap=0.24, mid=SC)
    windows(b, None, 'x', SC + 0.86, 2.96, 3, mid=1.58)
    windows(b, None, 'x', SC - 0.86, 2.9, 3, mid=1.58)
    windows(b, None, 'y', y0 + 0.02, 2.88, 6, gap=0.24, mid=SC)
    rl = railing(Shape(), [V(SC - 0.92, y1 - 0.03, 2.5), V(SC + 0.92, y1 - 0.03, 2.5)], 0.16, 0.3, 0.012)
    railing(rl, [V(SC + 0.92, y1 - 0.03, 2.5), V(SC + 0.92, y0 + 0.03, 2.5)], 0.16, 0.3, 0.012)
    deco(a, 'metal', rl)
    # the wheelhouse: four walls, a roof, and the captain at the helm
    x0, x1, z0, z1, t = SC - 0.98, SC + 0.98, 3.128, 3.81, 0.13
    w = Fine()
    bx(x0, x1, y0, y0 + t, z0, z1, sh=w)
    bx(x0, x1, y1 - t, y1, z0, z1, sh=w)
    bx(x0 + 0.003, x0 + t, y0 + 0.01, y1 - 0.01, z0 + 0.003, z1 - 0.003, sh=w)
    bx(x1 - t, x1 - 0.003, y0 + 0.01, y1 - 0.01, z0 + 0.003, z1 - 0.003, sh=w)
    c = part('wheelhouse', 'ship', w, bev=0.014)
    windows(c, None, 'y', y0, 3.5, 7, 0.2, 0.22, 0.262, SC)
    windows(c, None, 'x', x1, 3.5, 2, 0.2, 0.22, 0.262, 1.42)
    windows(c, None, 'x', x0, 3.5, 3, 0.2, 0.22, 0.262, 1.62)
    windows(c, None, 'y', y1, 3.5, 3, 0.2, 0.2, 0.262, SC)
    scr(c, V(x1, 1.87, 3.38), X)
    scr(c, V(SC - 0.7, y1, 3.42), Y)
    scr(c, V(SC + 0.7, y1, 3.42), Y, min_cx=0.25)
    r = part('wheelhouse_roof', 'hatch', bx(x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.04, z1 + 0.006, z1 + 0.15), bev=0.02)
    scr(r, V(SC - 0.65, 1.6, z1 + 0.15), Z)
    scr(r, V(SC + 0.65, 1.6, z1 + 0.15), Z)
    mz = z1 + 0.15
    m = Fine().cyl(V(SC, 1.62, mz + 0.08), 0.2, 0.15, seg=20)
    m.look(lambda q: q.cyl(V(SC, 1.62, mz + 0.35), 0.035, 0.6, seg=10))
    q = part('radar_mast', 'metal', m, bev=0.006, seg=1)
    rd = Shape()
    sb(rd, SC - 0.27, SC + 0.27, 1.585, 1.655, mz + 0.42, mz + 0.48, 0.01)
    sb(rd, SC - 0.16, SC + 0.16, 1.605, 1.635, mz + 0.6, mz + 0.62)
    deco(q, 'ship', rd)
    deco(q, 'dark', Shape().cyl(V(SC - 0.13, 1.62, mz + 0.72), 0.006, 0.24, seg=5).cyl(V(SC + 0.13, 1.62, mz + 0.72), 0.006, 0.24, seg=5))
    deco(q, 'red_l', Shape().blob(V(SC, 1.62, mz + 0.67), (0.03, 0.03, 0.03), seg=10, rings=6))
    anchor(r, V(SC, 1.62, mz), Z)
    scr(q, V(SC, 1.62, mz + 0.65), Z)
    h = part('helm', 'wood', bx(SC - 0.5, SC + 0.5, y0 + t + 0.004, y0 + t + 0.325, z0 - 0.004, z0 + 0.3), min_cx=0.1, bev=0.012)
    scr(h, V(SC + 0.28, y0 + t + 0.17, z0 + 0.3), Z, min_cx=0.1)
    wl = Shape()
    K.torus(wl, V(SC, y0 + t + 0.35, z0 + 0.3), 0.1, 0.012, axis=Y, seg=18, ring=6)
    for k in range(4):
        an = k * 45 * D2R
        d = V(math.cos(an), 0, math.sin(an)) * 0.13
        bar(wl, V(SC, y0 + t + 0.35, z0 + 0.3) - d, V(SC, y0 + t + 0.35, z0 + 0.3) + d, 0.012)
    deco(h, 'wood_b', wl)
    lg, lr = Shape(), Shape()
    for k in range(5):
        (lg if k % 2 else lr).cyl(V(SC - 0.42 + k * 0.09, y0 + t + 0.08, z0 + 0.303), 0.02, 0.012, seg=8)
    deco(h, 'green_l', lg)
    deco(h, 'red_l', lr)
    m = V(SC, 1.79, z0)
    cp = Fine()
    cp.px.box(m + V(-0.17, -0.175, -0.004), m + V(0.17, 0.165, 0.5), 0)
    cp.look(lambda q: K.blend(q, [(m + V(0, 0.02, 0.24), (0.125, 0.1, 0.15)), (m + V(-0.05, 0.02, 0.08), (0.05, 0.05, 0.1)), (m + V(0.05, 0.02, 0.08), (0.05, 0.05, 0.1)),
                                      (m + V(-0.12, -0.07, 0.27), (0.04, 0.12, 0.04)), (m + V(0.12, -0.07, 0.27), (0.04, 0.12, 0.04))], 0.05))
    p = part('captain', 'navy', cp)
    deco(p, 'skin', Shape().blob(m + V(0, 0, 0.43), (0.075, 0.08, 0.085), seg=14, rings=9))
    deco(p, 'helmet', Shape().blob(m + V(0, -0.055, 0.39), (0.06, 0.045, 0.05), seg=12, rings=7).cyl(m + V(0, 0, 0.5), 0.09, 0.04, seg=18))
    scr(p, m + V(0, 0, 0.52), Z)
    anchor(b, V(SC, 1.785, 3.12), Z)
    # aft: the funnel, a lifeboat and a mooring winch
    fn = part('funnel', 'funnel', bx(SC - 0.62, SC - 0.12, 2.32, 2.86, DK + 0.006, 2.8), bev=0.05)
    bd = Shape()
    sb(bd, SC - 0.627, SC - 0.113, 2.313, 2.867, 2.42, 2.56, 0.04)
    deco(fn, 'hull', bd)
    tp = Fine().box(V(SC - 0.6, 2.34, 2.808), V(SC - 0.14, 2.84, 2.96), 0)
    tp = part('funnel_top', 'ink', tp, bev=0.02)
    ex = Shape()
    for x, y in ((-0.5, 2.44), (-0.24, 2.44), (-0.24, 2.74)):
        ex.cyl(V(SC + x, y, 3.0), 0.045, 0.16, seg=12)
    deco(tp, 'steel', ex)
    scr(tp, V(SC - 0.42, 2.65, 2.96), Z)
    anchor(fn, V(SC - 0.37, 2.59, 2.8), Z)
    scr(fn, V(SC - 0.37, 2.86, 2.27), Y)
    anchor(stern, V(SC - 0.37, 2.59, DK), Z)
    lb = Fine()
    c = V(SC + 0.55, 2.63, 2.16)
    lb.px.box(c + V(-0.2, -0.36, -0.29), c + V(0.2, 0.36, 0.16), 0)
    lb.look(lambda q: q.blob(c, (0.19, 0.38, 0.16), seg=22, rings=12, shape=lambda v: V(v.x, v.y, v.z * (0.95 if v.z < 0 else 0.95))))
    lb.look(lambda q: q.box(c + V(-0.12, -0.2, -0.29), c + V(0.12, -0.12, -0.1), 0).box(c + V(-0.12, 0.12, -0.29), c + V(0.12, 0.2, -0.1), 0))
    p = part('lifeboat', 'boat', lb)
    rm = Shape()
    K.torus(rm, V(0, 0, 0), 1, 0.05, seg=26, ring=5)
    for v in rm.bm.verts:
        v.co = V(c.x + v.co.x * 0.192, c.y + v.co.y * 0.385, c.z + v.co.z * 0.4)
    deco(p, 'ship', rm)
    gw = Shape()
    for y in (-0.16, 0, 0.16):
        for s in (-1, 1):
            gw.blob(c + V(s * 0.15, y, 0.075), (0.03, 0.045, 0.03), seg=8, rings=5)
    deco(p, 'glass', gw)
    scr(p, c + V(0, 0, 0.16), Z)


# ===================================================================== on the quay =====================================================================
def lorry():
    x = -1.0
    # the tractor unit, facing the camera
    t = Fine()
    t.px.box(V(x - 0.4, -2.16, QT + 0.02), V(x + 0.4, -1.12, 1.62), 0).box(V(x - 0.4, -2.12, 1.6), V(x + 0.4, -1.45, 2.4), 0)
    t.look(lambda q: q.box(V(x - 0.4, -2.12, 1.5), V(x + 0.4, -1.45, 2.4), 0).box(V(x - 0.4, -2.16, 1.36), V(x + 0.4, -1.5, 1.52), 0).box(V(x - 0.2, -1.5, 1.42), V(x + 0.2, -1.12, 1.56), 0))
    c = part('lorry_cab', 'truck', t, bev=0.035)
    gl, dk, lp, mt = Shape(), Shape(), Shape(), Shape()
    sb(gl, x - 0.34, x + 0.34, -2.132, -2.1, 1.98, 2.3, 0.004)
    for s in (-1, 1):
        sb(gl, x + s * 0.4 - 0.012, x + s * 0.4 + 0.012, -2.02, -1.72, 1.98, 2.28, 0.004)
        sb(dk, x + s * 0.47 - 0.02, x + s * 0.47 + 0.02, -2.14, -2.08, 1.95, 2.2, 0.008)
        sb(lp, x + s * 0.29 - 0.07, x + s * 0.29 + 0.07, -2.17, -2.15, 1.4, 1.47)
        mt.cyl(V(x + s * 0.33, -1.38, 1.95), 0.03, 0.95, seg=10)
    for k in range(5):
        sb(dk, x - 0.22, x + 0.22, -2.13, -2.11, 1.57 + k * 0.05, 1.595 + k * 0.05)
    deco(c, 'glass', gl)
    deco(c, 'ink', dk)
    deco(c, 'lamp', lp)
    deco(c, 'metal', mt)
    text(c, 'paint', '7', V(x + 0.402, -1.6, 1.78), Y, Z, 0.2, 0.008)
    scr(c, V(x, -1.8, 2.4), Z)
    scr(c, V(x, -2.16, 1.44), -Y, min_cx=0.4)

    def wheels(host, ys):
        ty, hb = Shape(), Shape()
        for y in ys:
            for s in (-1, 1):
                K.turned(ty, [(0.13, -0.075), (0.17, -0.07), (0.185, -0.05), (0.185, 0.05), (0.17, 0.07), (0.13, 0.075)], V(x + s * 0.34, y, QT + 0.187), axis=X, seg=20)
                hb.cyl(V(x + s * 0.34, y, QT + 0.187), 0.1, 0.165, axis=X, seg=14)
        deco(host, 'rubber', ty)
        deco(host, 'metal', hb)
    wheels(c, (-1.86, -1.28))
    tr = Fine()
    tr.px.box(V(x - 0.38, -1.02, QT + 0.004), V(x + 0.38, 1.02, 1.58), 0)
    tr.look(lambda q: q.box(V(x - 0.36, -1.0, 1.49), V(x + 0.36, 1.02, 1.58), 0).box(V(x - 0.14, -1.0, 1.4), V(x + 0.14, 1.0, 1.5), 0))
    p = part('lorry_trailer', 'dark', tr, bev=0.012)
    wheels(p, (0.4, 0.8))
    lp = Shape()
    for s in (-1, 1):
        sb(lp, x + s * 0.3 - 0.05, x + s * 0.3 + 0.05, 1.015, 1.03, 1.51, 1.56)
        sb(mt2 := Shape(), x + s * 0.24 - 0.02, x + s * 0.24 + 0.02, -0.72, -0.66, QT, 1.5)
        deco(p, 'metal', mt2)
    deco(p, 'red_l', lp)
    scr(p, V(x, 1.02, 1.42), Y)
    anchor(p, V(x, -0.3, 1.58), Z)
    for s in (-1, 1):
        anchor(DECK[s], V(x, s * 0.6, QT), Z)
    # the box on it: open at the top once its roof is off
    z = 1.588
    w = 0.07
    b = Fine()
    b.px.box(V(x - CW / 2, -CL / 2, z), V(x + CW / 2, CL / 2, z + 0.14), 0)
    for s in (-1, 1):
        b.px.box(V(x + s * (CW / 2 - w / 2) - w / 2, -CL / 2 + 0.002, z + 0.1), V(x + s * (CW / 2 - w / 2) + w / 2, CL / 2 - 0.002, z + CH - 0.07), 0)
        b.px.box(V(x - CW / 2 + 0.002, s * (CL / 2 - w / 2) - w / 2, z + 0.1), V(x + CW / 2 - 0.002, s * (CL / 2 - w / 2) + w / 2, z + CH - 0.073), 0)

    def look(q):
        g = 0.03
        q.box(V(x - CW / 2, -CL / 2, z), V(x + CW / 2, CL / 2, z + 0.1), 0)
        for s in (-1, 1):
            q.box(V(x + s * (CW / 2 - 0.05) - 0.02, -CL / 2 + g, z + 0.05), V(x + s * (CW / 2 - 0.05) + 0.02, CL / 2 - g, z + CH - 0.075), 0)
            q.box(V(x - CW / 2 + g, s * (CL / 2 - 0.035) - 0.02, z + 0.05), V(x + CW / 2 - g, s * (CL / 2 - 0.035) + 0.02, z + CH - 0.075), 0)
            for sy in (-1, 1):
                q.box(V(x + s * (CW / 2 - 0.035) - 0.035, sy * (CL / 2 - 0.035) - 0.035, z + 0.05), V(x + s * (CW / 2 - 0.035) + 0.035, sy * (CL / 2 - 0.035) + 0.035, z + CH - 0.07), 0)
    b.look(look)
    bo = part('duck_box', 'c_red', b, bev=0.008, seg=1)
    box_look(bo, 'c_red', V(x, 0, 0), z, 1, 'BADEEND', roof=False)
    scr(bo, V(x - CW / 2, -0.5, z + 0.23), -X)
    scr(bo, V(x - CW / 2, 0.5, z + 0.23), -X, min_cx=0.4)
    scr(bo, V(x, CL / 2, z + 0.3), Y)
    r = part('duck_box_roof', 'c_red', bx(x - CW / 2, x + CW / 2, -CL / 2, CL / 2, z + CH - 0.065, z + CH), bev=0.01, seg=1)
    rb = Shape()
    corrugated(rb, V(x - CW / 2 + 0.05, -CL / 2 + 0.06, z + CH + 0.001), Y, X, Z, CL - 0.12, CW - 0.1, 0.012)
    o = deco(r, 'c_red', rb)
    o['decal'] = 1
    scr(r, V(x, -0.6, z + CH + 0.008), Z)
    scr(r, V(x, 0.6, z + CH + 0.008), Z)
    zd = z + 0.145
    for i, y in enumerate((-0.535, 0.0, 0.535)):
        d = Fine()
        c = V(x, y, zd)
        d.px.box(c + V(-0.2, -0.22, 0) * 0.88, c + V(0.2, 0.22, 0.44) * 0.88, 0)
        d.look(lambda q: K.blend(q, [(c + V(0, 0.03, 0.13) * 0.88, (0.15, 0.176, 0.114)), (c + V(0, -0.07, 0.32) * 0.88, (0.097, 0.101, 0.097)), (c + V(0, 0.19, 0.22) * 0.88, (0.062, 0.062, 0.053)),
                                         (c + V(-0.14, 0.05, 0.17) * 0.88, (0.04, 0.106, 0.062)), (c + V(0.14, 0.05, 0.17) * 0.88, (0.04, 0.106, 0.062))], 0.04))
        k = part('duck', 'duck', d)
        deco(k, 'beak', Shape().blob(c + V(0, -0.19, 0.3) * 0.88, (0.05, 0.06, 0.022), seg=12, rings=7))
        deco(k, 'ink', Shape().blob(c + V(-0.05, -0.155, 0.36) * 0.88, (0.017, 0.014, 0.022), seg=8, rings=5).blob(c + V(0.05, -0.155, 0.36) * 0.88, (0.017, 0.014, 0.022), seg=8, rings=5))
        scr(k, c + V(0, -0.04, 0.44) * 0.88, Z)
        if i != 1:
            anchor(bo, V(x, y, z + 0.14), Z)


DECK = {}


def stacks():
    x = -3.4
    z = QT + 0.008
    st = CH + 0.008
    s1 = [('-x', 0.45, LOW), ('-x', -0.45, LOW, 0.3)]
    container('stack', 'c_green', x, -2.1, z, s1 + [('-y', 0, 0)], (0.2,), logo='ZEE')
    container('stack', 'c_orange', x, -2.1, z + st, s1 + [('-y', 0, 0, 0.3), ('+z', 0, -0.4), ('+z', 0, 0.4)], logo='NOORD')
    container('stack', 'c_blue', x, 2.1, z, s1 + [('+y', 0, 0)], (0.2,), doors=1, logo='NOORD')
    container('stack', 'c_grey', x, 2.1, z + st, s1 + [('+y', 0, 0, 0.3)], (0.2,), doors=1, logo='HAVEN')
    container('stack', 'c_red', x, 2.1, z + 2 * st, s1 + [('+y', 0, 0), ('-y', 0, 0), ('+z', 0, -0.4), ('+z', 0, 0.4)], doors=1, logo='ZEE')


def forklift():
    x, y = -3.35, 0.42
    f = Fine()
    f.px.box(V(x - 0.28, y - 0.42, QT + 0.01), V(x + 0.28, y + 0.45, 1.75), 0)
    f.look(lambda q: q.box(V(x - 0.27, y - 0.4, QT + 0.09), V(x + 0.27, y + 0.4, 1.56), 0).box(V(x - 0.25, y + 0.1, 1.5), V(x + 0.25, y + 0.45, 1.75), 0))
    p = part('forklift', 'fork', f, bev=0.03)
    ty, cg, st = Shape(), Shape(), Shape()
    for yy, r in ((y - 0.27, 0.14), (y + 0.3, 0.12)):
        for s in (-1, 1):
            ty.cyl(V(x + s * 0.25, yy, QT + r), r, 0.12, axis=X, seg=18)
            cg.cyl(V(x + s * 0.25, yy, QT + r), r * 0.5, 0.13, axis=X, seg=12)
    deco(p, 'rubber', ty)
    for s in (-1, 1):
        bar(cg, V(x + s * 0.23, y - 0.34, 1.54), V(x + s * 0.21, y - 0.22, 2.22), 0.03, side=X)
        bar(cg, V(x + s * 0.23, y + 0.4, 1.74), V(x + s * 0.21, y + 0.3, 2.22), 0.03, side=X)
    for k in range(6):
        yy = y - 0.22 + 0.104 * k
        sb(cg, x - 0.225, x + 0.225, yy - 0.012, yy + 0.012, 2.21, 2.235)
    for s in (-1, 1):
        sb(cg, x + s * 0.215 - 0.015, x + s * 0.215 + 0.015, y - 0.23, y + 0.31, 2.21, 2.24)
    deco(p, 'dark', cg)
    sb(st, x - 0.15, x + 0.15, y - 0.12, y + 0.12, 1.55, 1.64, 0.02)
    sb(st, x - 0.15, x + 0.15, y + 0.06, y + 0.14, 1.6, 1.92, 0.02)
    deco(p, 'ink', st)
    deco(p, 'red_l', Shape().cyl(V(x, y + 0.2, 2.27), 0.03, 0.07, seg=10))
    scr(p, V(x - 0.28, y + 0.02, 1.42), -X)
    scr(p, V(x, y + 0.3, 1.75), Z, min_cx=0.3)
    m = Fine()
    m.px.box(V(x - 0.2, y - 0.57, QT + 0.02), V(x + 0.2, y - 0.44, 2.0), 0)
    m.look(lambda q: q.box(V(x - 0.19, y - 0.56, QT + 0.04), V(x - 0.13, y - 0.45, 2.0), 0).box(V(x + 0.13, y - 0.56, QT + 0.04), V(x + 0.19, y - 0.45, 2.0), 0)
           .box(V(x - 0.19, y - 0.57, 1.36), V(x + 0.19, y - 0.45, 1.68), 0).box(V(x - 0.19, y - 0.55, 1.93), V(x + 0.19, y - 0.46, 2.0), 0))
    k = part('forklift_mast', 'steel', m, min_cx=0.15, bev=0.008, seg=1)
    fk = Shape()
    for s in (-1, 1):
        sb(fk, x + s * 0.12 - 0.03, x + s * 0.12 + 0.03, y - 1.05, y - 0.55, 1.33, 1.355)
    deco(k, 'metal', fk)
    scr(k, V(x, y - 0.505, 2.0), Z, min_cx=0.15)
    c = V(x, y - 0.84, 0)
    cr = Fine()
    cr.px.box(V(x - 0.27, c.y - 0.25, QT + 0.01), V(x + 0.27, c.y + 0.25, 1.86), 0)
    cr.look(lambda q: q.box(V(x - 0.25, c.y - 0.23, 1.38), V(x + 0.25, c.y + 0.23, 1.85), 0))
    q = part('crate', 'wood', cr, bev=0.01)
    sl = Shape()
    for zz in (1.4, 1.79):
        sb(sl, x - 0.262, x + 0.262, c.y - 0.242, c.y + 0.242, zz, zz + 0.06)
    for s in (-1, 1):
        for sy in (-1, 1):
            sb(sl, x + s * 0.235 - 0.03, x + s * 0.235 + 0.03, c.y + sy * 0.22 - 0.025, c.y + sy * 0.22 + 0.025, 1.38, 1.855)
    for k in (-0.2, 0, 0.2):
        sb(sl, x + k - 0.035, x + k + 0.035, c.y - 0.25, c.y + 0.25, QT + 0.005, 1.33)
    sb(sl, x - 0.27, x + 0.27, c.y - 0.25, c.y + 0.25, 1.355, 1.38)
    deco(q, 'wood_b', sl)
    scr(q, V(x, c.y, 1.86), Z)
    scr(q, V(x - 0.27, c.y, 1.6), -X, min_cx=0.4)


def people():
    # the signalman, in a hard hat
    m = V(0.12, -2.28, QT + 0.004)
    a = Fine()
    a.px.box(m + V(-0.17, -0.13, 0), m + V(0.17, 0.13, 0.74), 0)
    a.look(lambda q: K.blend(q, [(m + V(0, 0, 0.42), (0.12, 0.095, 0.16)), (m + V(-0.06, 0, 0.16), (0.055, 0.06, 0.19)), (m + V(0.06, 0, 0.16), (0.055, 0.06, 0.19)),
                                     (m + V(-0.15, 0.0, 0.42), (0.042, 0.045, 0.14)), (m + V(0.17, 0.0, 0.62), (0.042, 0.045, 0.15))], 0.05))
    p = part('signalman', 'suit', a)
    deco(p, 'skin', Shape().blob(m + V(0, -0.01, 0.65), (0.075, 0.08, 0.085), seg=14, rings=9).blob(m + V(0.18, 0, 0.78), (0.035, 0.035, 0.045), seg=10, rings=6))
    deco(p, 'helmet', Shape().blob(m + V(0, 0, 0.7), (0.095, 0.1, 0.07), seg=14, rings=8).cyl(m + V(0, -0.02, 0.69), 0.115, 0.014, seg=18))
    st = Shape()
    K.hoop(st, [(0.1, -0.02), (0.112, -0.02), (0.112, 0.02), (0.1, 0.02)], m + V(0, 0, 0.5), seg=16)
    deco(p, 'lamp', st)
    scr(p, m + V(0, -0.13, 0.42), -Y)


def gull(host, p, turn=0.0):
    c, s = math.cos(turn), math.sin(turn)
    at = lambda x, y, z: p + V(x * c - y * s, x * s + y * c, z)  # noqa: E731
    w, g, b = Shape(), Shape(), Shape()
    K.blend(w, [(at(0, 0, 0.1), (0.05, 0.05, 0.05)), (at(0, 0.05, 0.09), (0.042, 0.042, 0.042)), (at(0, -0.06, 0.16), (0.035, 0.035, 0.035))], 0.025)
    for q in (-1, 1):
        g.blob(at(q * 0.042, 0.04, 0.11), (0.018 + 0.05 * abs(s), 0.018 + 0.05 * abs(c), 0.028), seg=8, rings=5)
        b.tube([at(q * 0.02, 0, 0.0), at(q * 0.02, 0, 0.07)], [0.006, 0.006], seg=5)
    b.tube([at(0, -0.09, 0.158), at(0, -0.135, 0.15)], [0.012, 0.004], seg=6)
    deco(host, 'paint', w)
    deco(host, 'steel', g)
    deco(host, 'beak', b)


def details():
    by = {}
    for o in bpy.context.scene.objects:
        if o.parent is None:
            by[o.name] = o
    gull(by['mast_head'], V(0.55, 0.66, 9.5), 0.6)
    gull(by['boom_end'], V(5.51, 0.6, GT + 0.21), 2.2)
    gull(by['stack2'], V(-3.62, -1.4, QT + 0.008 + 2 * CH + 0.016), -0.5)
    # cones and a life ring on the quay
    dk = by['deck5']
    cn, wh = Shape(), Shape()
    for x, y in ((0.18, -3.05), (0.18, -1.0)):
        cn.box(V(x - 0.07, y - 0.07, QT), V(x + 0.07, y + 0.07, QT + 0.02), 0).cyl(V(x, y, QT + 0.11), 0.05, 0.19, r2=0.012, seg=14)
        wh.cyl(V(x, y, QT + 0.12), 0.0375, 0.045, r2=0.029, seg=14)
    deco(dk, 'suit', cn)
    deco(dk, 'paint', wh)
    d6 = by['deck6']
    ps, rg = Shape(), Shape()
    sb(ps, 0.98, 1.02, 1.93, 1.97, QT, QT + 0.62)
    K.torus(rg, V(0.965, 1.95, QT + 0.5), 0.1, 0.028, axis=X, seg=20, ring=8)
    deco(d6, 'dark', ps)
    deco(d6, 'boat', rg)


quay()
for _o in bpy.context.scene.objects:
    if _o.name == 'deck3':
        DECK[-1] = _o
    elif _o.name == 'deck4':
        DECK[1] = _o
seabed()
crane_base()
legs()
portal()
girders()
tower()
machinery_house()
trolley()
cab()
ship()
lorry()
stacks()
forklift()
people()
details()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.4, ao=0.65, edge=0.15, grime=0.16, base=0.92, grain={'concrete': ((1.4, 1.4, 1.4), 0.14), 'sand': ((3, 3, 3), 0.12)})
B.save(ROOT, 'harbourcrane')
