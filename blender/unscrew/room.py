"""The bedroom for Unscrew's realism mode: the pastel room of the 3D view (models/rooms.js), remade in Blender. An open
corner of a room on an oak floor: a bed with a quilted duvet, a desk under a curtained window, a wardrobe with
clothes in it, a dresser, a bookcase and a cat asleep on the rug. The outside of its two walls is finished too.

Builds the scene from scratch, saves blender/unscrew/room.blend and exports games/unscrew/real/room.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/room.py   (docs/UNSCREW-BLENDER.md)

How it comes apart: what stands on something hides its screws, so the bed goes from the cushion down to the frame, the
desk from the mug down to the drawers. Furniture against a wall hides the screws of the wall panels, the panels hide the
wall's own, the floor boards the subfloor's. Outside, a window and a flower box hide screws of the siding.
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
RND = random.Random(77)


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow
B = K.Build({
    'base': ('#c5b5da', 0.8), 'subfloor': ('#b08c66', 0.85), 'oak': ('#d3a877', 0.5), 'wall': ('#fad9dc', 0.9),
    'stripe': ('#f4c6cd', 0.9), 'panel': ('#f7f1ea', 0.6), 'core': ('#cdbfae', 0.9), 'siding': ('#b9a7d6', 0.7),
    'trim': ('#fbf8f3', 0.5), 'wood_white': ('#f4ece2', 0.5), 'wood': ('#c58f5c', 0.5), 'wood_dark': ('#8a5f3d', 0.55),
    'brass': ('#d9a441', 0.3, 0.8), 'duvet': ('#c3a5e2', 0.95), 'duvet_in': ('#fbf3f6', 0.95), 'linen': ('#fffaf3', 0.95),
    'throw': ('#f0c65a', 0.98), 'cushion': ('#ee8fae', 0.95), 'headboard': ('#a98bd0', 0.95), 'curtain': ('#b795dd', 0.95),
    'rug_a': ('#f3b2c6', 1.0), 'rug_b': ('#fff4ee', 1.0), 'glass': ('#a9d6ee', 0.06, 0.0, 0.25), 'cloud': ('#ffffff', 0.9, 0.0, 0.5),
    'hill': ('#93c98a', 0.9, 0.0, 0.2), 'bulb': ('#ffe2a0', 0.5, 0.0, 1.0), 'shade': ('#fff0cf', 0.8, 0.0, 0.45),
    'plastic': ('#f4ddd6', 0.4), 'plastic_dark': ('#5b5266', 0.45), 'key': ('#ffffff', 0.5), 'mirror': ('#e8f3f8', 0.04, 0.95, 0.12), 'screen': ('#3b3357', 0.2, 0.0, 0.8),
    'pixel': ('#ff9ec4', 0.4, 0.0, 1.0), 'pixel_b': ('#9ff0e0', 0.4, 0.0, 1.0),
    'book_a': ('#e0708f', 0.7), 'book_b': ('#6f86c9', 0.7), 'book_c': ('#f0bd4e', 0.7), 'book_d': ('#6fb5a2', 0.7), 'paper': ('#f8efdc', 0.9),
    'wicker': ('#cfa266', 0.85), 'cat': ('#e09a52', 0.95), 'cat_b': ('#fff3e2', 0.95), 'cat_c': ('#b56f31', 0.95), 'ink': ('#33293a', 0.4),
    'teddy': ('#b98458', 1.0), 'teddy_b': ('#ecd0a6', 1.0), 'pot': ('#e8a07e', 0.8), 'soil': ('#5b4031', 1.0),
    'leaf': ('#4f9a5c', 0.5), 'leaf_b': ('#7fbf72', 0.5), 'petal': ('#f27c9b', 0.7), 'petal_b': ('#ffd45e', 0.7),
    'ceramic': ('#fbfbf6', 0.18), 'pig': ('#f29db4', 0.2), 'suitcase': ('#c8714f', 0.65), 'hatbox': ('#8fc7bd', 0.7), 'iron': ('#4a4754', 0.45, 0.6),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor

# ----- the plan -----
R = 3.3                 # half the room
G = 0.3                 # top of the base
FZ = 0.66               # top of the floor boards
TOP = 3.5               # top of the walls
RAIL = 1.72             # where the panelling ends and the wallpaper starts
BW = 2.92               # the back wall's face is at y = BW, the left wall's at x = -BW
UPP = V(0, 0, 1)
FRONT, LEFT, RIGHT, BACK = V(0, -1, 0), V(-1, 0, 0), V(1, 0, 0), V(0, 1, 0)


def rounded(cx, cy, w, d, r, z, n=6):
    """The outline of a rectangle with rounded corners at height z."""
    pts = []
    for sx, sy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append(V(cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (d / 2 - r) + r * math.sin(a), z))
    return pts


# ===================================================================== the shell =====================================================================
def shell():
    part('base', 'base', Shape().prism(rounded(0, 0, 7.7, 7.7, 0.3, 0), (0, 0, G)), static=True, bev=0.05, seg=3)
    sub = part('subfloor', 'subfloor', Fine().box((-R, -R, G - 0.005), (R, R, 0.5), step=(0.4, 0.4, 0)), bev=0.02)
    # oak boards: each part is three planks wide, with staggered joints
    boards = []
    w = (R + BW) / 8
    for i in range(8):
        x0 = -BW + i * w
        sh = Fine()
        sh.px.box((x0 + 0.003, -R, 0.5), (x0 + w - 0.003, BW, FZ), 0)
        for k in range(3):
            a, b = x0 + k * w / 3 + 0.005, x0 + (k + 1) * w / 3 - 0.005
            cut = -R + 1.1 + ((i * 3 + k) * 2.3) % 3.9
            for y0, y1 in ((-R - 0.02, cut - 0.004), (cut + 0.004, BW)):
                sh.box((a, y0, 0.5), (b, y1, FZ), step=(0.13, 0.36, 0), solid=False)
        p = part('board', 'oak', sh, bev=0.008, seg=1)
        boards.append((p, x0 + w / 2))
        scr(p, V(x0 + w / 2, -2.95, FZ))
        scr(p, V(x0 + w / 2, -0.35 - 0.6 * (i % 2), FZ))
        anchor(sub, V(x0 + w / 2, -2.2 + 0.7 * (i % 3), 0.5))
        anchor(sub, V(x0 + w / 2, 1.1 + 0.7 * (i % 2), 0.5))
    # the walls: a core between panels inside and siding outside
    back = part('wall_back', 'core', Fine().box((-R, 3.08, 0.5), (R, R, TOP), step=0.4))
    left = part('wall_left', 'core', Fine().box((-R, -R, 0.5), (-3.08, 3.08, TOP), step=0.4))
    # a wall seen from its face: f(a along the wall, height, out from the face)
    fb = frame(V(0, BW, 0), X, Z, FRONT)
    fl = frame(V(-BW, 0, 0), Y, Z, RIGHT)
    walls = {}
    for wn, core, fr, spans in (('back', back, fb, ((-3.08, -1.5), (-1.5, 0.55), (0.55, 3.3))),
                                ('left', left, fl, ((-3.3, -1.25), (-1.25, 0.75), (0.75, 2.92)))):
        n = fr.to_3x3() @ Z
        for i, (a0, a1) in enumerate(spans):
            lo = Fine()
            lo.px.box((a0 + 0.002, FZ, -0.16), (a1 - 0.002, RAIL, 0), 0, fr)
            m = round((a1 - a0) / 0.17)  # tongue and groove
            for k in range(m):
                b0, b1 = a0 + (a1 - a0) * k / m, a0 + (a1 - a0) * (k + 1) / m
                lo.box((b0 + 0.003, FZ, -0.16), (b1 - 0.003, RAIL, 0), frame=fr, step=(0, 0.27, 0), solid=False)
            pl = part(f'panel_{wn}', 'panel', lo, bev=0.012, seg=1)
            rail = Shape().box((a0 + 0.002, RAIL - 0.12, -0.02), (a1 - 0.002, RAIL - 0.02, 0.035), 0, fr)
            rail.box((a0 + 0.002, RAIL - 0.03, -0.02), (a1 - 0.002, RAIL + 0.012, 0.075), 0, fr)
            rail.box((a0 + 0.002, FZ, -0.02), (a1 - 0.002, FZ + 0.17, 0.03), 0, fr)
            deco(pl, 'trim', rail, bev=0.012)
            up = part(f'paper_{wn}', 'wall', Fine().box((a0 + 0.002, RAIL, -0.16), (a1 - 0.002, TOP, 0), frame=fr, step=(0.16, 0.16, 0)), bev=0.006, seg=1)
            st = Shape()
            m = max(1, round((a1 - a0) / 0.26))
            for k in range(m):
                c = a0 + (a1 - a0) * (k + 0.5) / m
                for z0 in (RAIL + 0.015, RAIL + 0.6, RAIL + 1.18):
                    st.box((c - 0.05, z0, -0.01), (c + 0.05, min(TOP - 0.1, z0 + 0.585), 0.003), 0, fr)
            deco(up, 'stripe', st)
            cr = Shape().box((a0 + 0.002, TOP - 0.13, -0.02), (a1 - 0.002, TOP, 0.05), 0, fr).box((a0 + 0.002, TOP - 0.06, -0.02), (a1 - 0.002, TOP, 0.1), 0, fr)
            deco(up, 'trim', cr, bev=0.02)
            walls[wn, 'lo', i], walls[wn, 'up', i] = pl, up
            for a, z in ((a0 + 0.45, 1.2), (a1 - 0.45, 1.2), ((a0 + a1) / 2, 2.2), ((a0 + a1) / 2, 3.05)):
                anchor(core, fr @ V(a, z, -0.16), n)
    # siding outside: three courses per wall, four laps each
    side = {}
    for wn, core, fr, a0, a1 in (('back', back, frame(V(0, R, 0), -X, Z, BACK), -3.3, 3.44), ('left', left, frame(V(-R, 0, 0), -Y, Z, LEFT), -3.3, 3.3)):
        n = fr.to_3x3() @ Z
        for i in range(3):
            z0 = 0.5 + i
            sh = Fine()
            sh.px.box((a0, z0 + 0.001, 0), (a1, z0 + 0.999, 0.14), 0, fr)
            for k in range(4):
                b = z0 + k * 0.25
                sh.look(lambda s, b=b: s.prism([fr @ V(a0, b + 0.003, 0), fr @ V(a0, b + 0.003, 0.155), fr @ V(a0, b + 0.249, 0.115), fr @ V(a0, b + 0.249, 0)],
                                               fr.to_3x3() @ V(a1 - a0, 0, 0)))
            p = side[wn, i] = part(f'siding_{wn}', 'siding', sh, bev=0.01, seg=1)
            for a in (-2.7, -0.9, 0.9, 2.7):
                anchor(core, fr @ V(a + 0.3 * (i % 2), z0 + 0.5, 0), n)
            for a in (-2.2, 0.0, 2.2):
                scr(p, fr @ V(a + 0.35 * (1 - i % 2), z0 + 0.42, 0.135), n)
    # the caps on top
    for nm, lo, hi, pts in (('cap_back', (-3.5, 2.86, TOP), (3.36, 3.5, TOP + 0.15), ((-2.6, 3.18), (-0.9, 3.18), (0.9, 3.18), (2.6, 3.18))),
                            ('cap_left', (-3.5, -3.36, TOP), (-2.86, 2.855, TOP + 0.15), ((-3.18, -2.6), (-3.18, -0.9), (-3.18, 0.9)))):
        c = part(nm, 'trim', Fine().box(lo, hi, step=(0.3, 0.3, 0)), bev=0.03)
        for i, (x, y) in enumerate(pts):
            anchor(back if nm == 'cap_back' else left, V(x, y, TOP))
            scr(c, V(x + (0.6 if nm == 'cap_back' else 0) * (i < 3), y + (0.85 if nm == 'cap_left' else 0), TOP + 0.15))
    return sub, boards, walls, side


def board_at(x):
    return min(BOARDS, key=lambda b: abs(b[1] - x))[0]


def floor_anchor(x, y, mc=0.0):
    b, c = min(BOARDS, key=lambda b: abs(b[1] - x))
    anchor(b, V(min(max(x, c - 0.16), c + 0.16), y, FZ), min_cx=mc)


def knob(sh, p, n, r=0.045):
    q = Vector(p)
    sh.cyl(q + n * 0.02, r * 0.45, 0.06, axis=n, seg=10)
    sh.blob(q + n * 0.065, (r, r, r), seg=12, rings=7)
    return sh


# ===================================================================== the back wall =====================================================================
def wardrobe():
    x0, x1, yf, yb, z1 = -2.9, -1.62, 2.32, BW - 0.002, 3.0
    zb = FZ + 0.16
    sh = Fine()  # a plinth, two sides, a top, a back; open in front
    sh.box((x0, yf, FZ), (x1, yb, zb), step=(0.3, 0.3, 0))
    sh.box((x0, yf, zb - 0.01), (x0 + 0.07, yb, z1), step=(0, 0.3, 0.3)).box((x1 - 0.07, yf, zb - 0.01), (x1, yb, z1), step=(0, 0.3, 0.3))
    sh.box((x0 + 0.06, yb - 0.16, zb - 0.01), (x1 - 0.06, yb, z1), step=0.3)
    sh.box((x0 + 0.06, yf, z1 - 0.2), (x1 - 0.06, yb - 0.15, z1), step=0.3)
    w = part('wardrobe', 'wood_white', sh, bev=0.015)
    deco(w, 'wood_white', Shape().box((x0 - 0.0, yf - 0.05, z1 - 0.05), (x1 + 0.04, yb, z1 + 0.012), 0), bev=0.02)
    # the inside: a rail with clothes on hangers
    deco(w, 'brass', Shape().cyl(V((x0 + x1) / 2, 2.55, 2.68), 0.022, x1 - x0 - 0.12, axis=X, seg=10))
    for i, m in enumerate(('petal', 'book_b', 'linen', 'throw', 'book_d', 'curtain')):
        x = x0 + 0.2 + i * 0.176
        cl = Shape()
        L = (1.1, 0.85, 1.0, 0.8, 1.15, 0.9)[i]
        cl.lathe([(0.02, -L), (0.2, -L + 0.01), (0.15, -L * 0.45), (0.17, -0.12), (0.05, 0.0), (0.02, 0.03)], seg=14)
        for v in cl.bm.verts:
            a = math.atan2(v.co.y, v.co.x)
            f = 1 + 0.1 * math.sin(6 * a) * min(1, -v.co.z / L)
            v.co = V(x + v.co.x * 0.36 * f, 2.56 + v.co.y * f * 0.92, 2.62 + v.co.z)
        deco(w, m, cl)
    dr = part('wardrobe_drawer', 'wood', Fine().box((x0 + 0.08, yf + 0.002, zb + 0.005), (x1 - 0.08, yb - 0.17, zb + 0.5), step=(0.3, 0.3, 0.2)), bev=0.012)
    scr(dr, V((x0 + x1) / 2 - 0.3, yf + 0.002, zb + 0.26), FRONT, force=True)
    scr(dr, V((x0 + x1) / 2 + 0.3, yf + 0.002, zb + 0.26), FRONT, force=True)
    xm = (x0 + x1) / 2
    for s, a0, a1 in ((-1, x0 + 0.005, xm - 0.004), (1, xm + 0.004, x1 - 0.005)):
        d = part('wardrobe_door', 'wood_white', Fine().box((a0, yf - 0.16, zb + 0.004), (a1, yf, z1 - 0.055), step=(0.2, 0, 0.2)), bev=0.015)
        m = Shape()  # raised frames
        for z0, z2 in ((zb + 0.09, zb + 0.72), (zb + 0.8, z1 - 0.14)):
            for lo, hi in (((a0 + 0.07, z0), (a0 + 0.115, z2)), ((a1 - 0.115, z0), (a1 - 0.07, z2)), ((a0 + 0.07, z0), (a1 - 0.07, z0 + 0.045)), ((a0 + 0.07, z2 - 0.045), (a1 - 0.07, z2))):
                m.box((lo[0], yf - 0.18, lo[1]), (hi[0], yf - 0.15, hi[1]), 0)
        deco(d, 'wood_white', m, bev=0.012)
        deco(d, 'brass', knob(Shape(), V(xm - 0.0 + s * 0.06, yf - 0.16, 1.62), FRONT, 0.04))
        for z in (zb + 0.4, 2.1):
            scr(d, V((a0 + a1) / 2, yf - 0.16, z), FRONT)
    for z in (1.2,):
        anchor(WALLS['back', 'lo', 0], V(-2.55, BW, z), FRONT)
        anchor(WALLS['back', 'lo', 0], V(-1.95, BW, z), FRONT)
    anchor(WALLS['back', 'up', 0], V(-2.27, BW, 2.35), FRONT)
    scr(WALLS['back', 'up', 0], V(-1.95, BW, 3.27), FRONT)
    scr(w, V(x1, 2.4, 2.75), RIGHT)
    floor_anchor(-2.5, 2.62)
    floor_anchor(-1.8, 2.62)
    # on top: a suitcase and a hat box
    c = V(-2.47, 2.6, z1 + 0.012)
    s = part('suitcase', 'suitcase', Fine().box(c + V(-0.4, -0.24, 0), c + V(0.4, 0.24, 0.3), step=0.15), min_cx=0.2, bev=0.05, seg=3)
    b = Shape()
    for x in (-0.24, 0.24):
        b.box(c + V(x - 0.035, -0.252, -0.004), c + V(x + 0.035, 0.252, 0.312), 0.004)
    b.tube([c + V(-0.1, -0.24, 0.17), c + V(-0.09, -0.29, 0.17), c + V(0.09, -0.29, 0.17), c + V(0.1, -0.24, 0.17)], [0.02] * 4, seg=8)
    deco(s, 'wood_dark', b)
    deco(s, 'brass', Shape().box(c + V(-0.28, -0.265, 0.12), c + V(-0.2, -0.25, 0.2), 0.005).box(c + V(0.2, -0.265, 0.12), c + V(0.28, -0.25, 0.2), 0.005))
    scr(s, c + V(0, 0.02, 0.3), min_cx=0.2)
    anchor(w, c - V(0, 0, 0.012))
    c = V(-1.83, 2.62, z1 + 0.012)
    h = part('hatbox', 'hatbox', Fine().cyl(c + V(0, 0, 0.14), 0.24, 0.28, seg=32), min_cx=0.5)
    deco(h, 'trim', Shape().cyl(c + V(0, 0, 0.25), 0.252, 0.075, seg=32, bev=0.01).cyl(c + V(0, 0, 0.1), 0.244, 0.04, seg=32))
    scr(h, c + V(0, 0, 0.29), min_cx=0.5)


def window():
    up = WALLS['back', 'up', 1]
    x, w, z0, z1, y = -0.52, 1.24, 1.98, 3.12, BW
    fr = frame(V(x, y, 0), X, Z, FRONT)
    sh = Fine()
    sh.px.box((-w / 2, z0, -0.002), (w / 2, z1, 0.15), 0, fr)
    for lo, hi, d in (((-w / 2, z0), (-w / 2 + 0.1, z1), 0.15), ((w / 2 - 0.1, z0), (w / 2, z1), 0.15), ((-w / 2, z1 - 0.1), (w / 2, z1), 0.15), ((-w / 2, z0), (w / 2, z0 + 0.1), 0.15),
                      ((-0.035, z0), (0.035, z1), 0.13), ((-w / 2, 2.6), (w / 2, 2.66), 0.125)):
        sh.box((*lo, -0.002), (*hi, d), frame=fr, step=0.2, solid=False)
    f = part('window', 'trim', sh, min_cx=0, bev=0.015)
    deco(f, 'glass', Shape().box((-w / 2 + 0.05, z0 + 0.05, 0.0), (w / 2 - 0.05, z1 - 0.05, 0.05), 0, fr))
    hills = Shape()
    pts = [fr @ V(-w / 2 + 0.06 + (w - 0.12) * i / 16, z0 + 0.34 + 0.1 * math.sin(i * 0.55) + 0.05 * math.sin(i * 1.1 + 1), 0.052) for i in range(17)]
    hills.prism([fr @ V(-w / 2 + 0.06, z0 + 0.06, 0.052)] + pts + [fr @ V(w / 2 - 0.06, z0 + 0.06, 0.052)], FRONT * 0.004)
    deco(f, 'hill', hills)
    cl = Shape()
    for cx, cz, k in ((-0.3, 2.84, 1.0), (0.27, 2.52, 0.8)):
        for dx, dz, r in ((0, 0, 0.09), (0.1, -0.02, 0.07), (-0.1, -0.025, 0.065), (0.04, 0.05, 0.07)):
            cl.cyl(fr @ V(cx + dx * k, cz + dz * k, 0.054), r * k, 0.006, axis=FRONT, seg=18)
    deco(f, 'cloud', cl)
    ro = Shape()  # the sill
    ro.box((-w / 2 - 0.04, z0 - 0.02, 0.0), (w / 2 + 0.04, z0 + 0.035, 0.2), 0, fr)
    deco(f, 'trim', ro, bev=0.015)
    # both screws sit on the bars, where the panes meet the frame
    scr(f, fr @ V(-0.29, 2.63, 0.13), FRONT)
    scr(f, fr @ V(0.29, 2.63, 0.13), FRONT)
    anchor(up, fr @ V(-0.25, 2.3, 0), FRONT)
    anchor(up, fr @ V(0.25, 2.85, 0), FRONT)
    # curtains: pleated, tied back a little above the sill
    for s, mc in ((-1, 0.0), (1, 0.0)):
        cx = x + s * 0.82
        P = []
        n, m = 40, 14
        for i in range(n + 1):
            row = []
            for j in range(m + 1):
                v = j / m
                z = 3.28 - v * 1.62
                tie = math.exp(-((v - 0.61) / 0.16) ** 2)
                wd = 0.5 * (1 - 0.34 * tie) * (1 + 0.1 * v)
                u = i / n - 0.5
                fold = math.sin(u * 2 * math.pi * 5.5 + 0.6 * math.sin(3 * v)) * (0.045 - 0.02 * tie)
                row.append(V(cx + u * wd + s * 0.07 * tie, y - 0.235 + fold - 0.02 * tie, z))
            P.append(row)
        c = Fine()
        c.px.box((cx - 0.24, y - 0.31, 1.68), (cx + 0.24, y - 0.16, 3.26), 0)
        K.sheet(c, list(reversed(P)), -0.02)
        cu = part('curtain', 'curtain', c, min_cx=mc)
        tb = Shape()
        K.torus(tb, V(cx + s * 0.07, y - 0.235, 2.29), 0.17, 0.028, seg=24)
        for v in tb.bm.verts:
            v.co.y = y - 0.235 + (v.co.y - (y - 0.235)) * 0.55
        deco(cu, 'brass', tb)
        scr(cu, V(cx - s * 0.1, y - 0.29, 2.75), FRONT)
        scr(cu, V(cx + s * 0.07, y - 0.335, 2.29), FRONT)
    # the pelmet over them
    pm = Fine()
    pm.box((-1.6, y - 0.42, 2.98), (0.56, y - 0.33, 3.44), step=(0.2, 0, 0.2))
    pm.box((-1.6, y - 0.34, 3.32), (0.56, y + 0.002, 3.44), step=(0.2, 0.2, 0))
    p = part('pelmet', 'headboard', pm, bev=0.02)
    fringe = Shape()
    for i in range(24):
        fringe.blob(V(-1.55 + i * 0.0896, y - 0.375, 2.965), (0.032, 0.032, 0.04), seg=8, rings=5)
    deco(p, 'brass', fringe)
    scr(p, V(-1.15, y - 0.42, 3.21), FRONT)
    scr(p, V(0.11, y - 0.42, 3.21), FRONT)


def book(c, w, d, t, m, turn=0.0, name='book', mc=0.0):
    fr = Matrix.Translation(Vector(c)) @ Matrix.Rotation(turn, 4, 'Z')
    sh = Fine()
    sh.px.box((-w / 2, -d / 2, 0), (w / 2, d / 2, t), 0, fr)
    sh.box((-w / 2, -d / 2, 0), (w / 2, d / 2, 0.022), frame=fr, solid=False).box((-w / 2, -d / 2, t - 0.022), (w / 2, d / 2, t), frame=fr, step=0.15, solid=False)
    sh.box((-w / 2, -d / 2, 0), (-w / 2 + 0.03, d / 2, t), frame=fr, solid=False)
    b = part(name, m, sh, min_cx=mc, bev=0.007)
    deco(b, 'paper', Shape().box((-w / 2 + 0.02, -d / 2 + 0.02, 0.015), (w / 2 - 0.02, d / 2 - 0.02, t - 0.015), 0, fr), min_cx=mc)
    deco(b, 'brass', Shape().box((-w / 2 - 0.004, -d * 0.36, t * 0.25), (-w / 2 + 0.01, -d * 0.32, t * 0.75), 0, fr).box((-w / 2 - 0.004, d * 0.32, t * 0.25), (-w / 2 + 0.01, d * 0.36, t * 0.75), 0, fr))
    return b, fr


def desk():
    x0, x1, yf, yb, zt = -1.5, 0.45, 1.93, BW - 0.08, 1.56
    # drawers under the right end
    ux0, ux1 = -0.18, 0.4
    un = part('desk_drawers', 'wood_white', Fine().box((ux0, yf + 0.18, FZ + 0.07), (ux1, BW - 0.002, zt - 0.15), step=0.2), bev=0.015)
    deco(un, 'wood_white', Shape().box((ux0 + 0.04, yf + 0.22, FZ), (ux1 - 0.04, BW - 0.04, FZ + 0.08), 0))
    df = part('desk_drawer', 'cushion', Fine().box((ux0 + 0.03, yf + 0.04, FZ + 0.1), (ux1 - 0.03, yf + 0.182, zt - 0.18), step=0.15), bev=0.02)
    deco(df, 'cushion', Shape().box((ux0 + 0.05, yf + 0.03, 1.07), (ux1 - 0.05, yf + 0.05, 1.085), 0))
    deco(df, 'brass', Shape().cyl(V(ux0 + 0.29, yf + 0.0, 1.29), 0.016, 0.24, axis=X, seg=10).cyl(V(ux0 + 0.19, yf + 0.02, 1.29), 0.012, 0.05, axis=Y, seg=8).cyl(V(ux0 + 0.39, yf + 0.02, 1.29), 0.012, 0.05, axis=Y, seg=8))
    scr(df, V(ux0 + 0.29, yf + 0.04, 0.99), FRONT)
    anchor(un, V(ux0 + 0.29, yf + 0.18, 1.05), FRONT)
    scr(un, V(ux1, 2.4, 1.05), RIGHT)
    anchor(WALLS['back', 'lo', 1], V(0.11, BW, 1.12), FRONT)
    scr(WALLS['back', 'lo', 1], V(-1.0, BW, 1.15), FRONT)
    top = part('desk', 'wood', Fine().box((x0, yf, zt - 0.15), (x1, yb, zt), step=(0.14, 0.14, 0)), bev=0.025, seg=3)
    leg = Shape()
    for y in (yf + 0.1, yb - 0.1):
        leg.lathe([(0.03, FZ), (0.038, FZ + 0.1), (0.055, zt - 0.16), (0.055, zt - 0.14)], center=V(x0 + 0.13, y, 0), seg=14)
    leg.box((x0 + 0.1, yf + 0.1, zt - 0.27), (x0 + 0.15, yb - 0.1, zt - 0.14), 0.005)
    deco(top, 'wood_white', leg)
    anchor(un, V(0.11, 2.5, zt - 0.15))
    # the computer: a little all-in-one with bunny ears
    cx, cy = -0.52, 2.46
    c = Fine()
    c.px.box((cx - 0.36, cy - 0.26, zt), (cx + 0.36, cy + 0.26, zt + 0.78), 0)
    c.box((cx - 0.36, cy - 0.26, zt + 0.06), (cx + 0.36, cy + 0.1, zt + 0.78), step=0.12, solid=False)
    c.box((cx - 0.3, cy, zt + 0.08), (cx + 0.3, cy + 0.26, zt + 0.7), step=0.15, solid=False)
    c.box((cx - 0.3, cy - 0.2, zt), (cx + 0.3, cy + 0.2, zt + 0.08), solid=False)
    pc = part('computer', 'plastic', c, bev=0.045, seg=3)
    ys = cy - 0.262
    bez = Shape().box((cx - 0.29, ys - 0.012, zt + 0.24), (cx + 0.29, ys + 0.02, zt + 0.7), 0)
    bez.box((cx + 0.04, ys - 0.008, zt + 0.13), (cx + 0.28, ys + 0.01, zt + 0.155), 0)
    deco(pc, 'plastic_dark', bez, bev=0.02)
    deco(pc, 'screen', Shape().box((cx - 0.25, ys - 0.02, zt + 0.28), (cx + 0.25, ys, zt + 0.66), 0))
    HEART = ('.xx.xx.', 'xxxxxxx', 'xxxxxxx', '.xxxxx.', '..xxx..', '...x...')
    px = Shape()
    for r, row in enumerate(HEART):
        for k, ch in enumerate(row):
            if ch == 'x':
                px.box((cx - 0.105 + k * 0.03, ys - 0.026, zt + 0.565 - r * 0.03), (cx - 0.105 + k * 0.03 + 0.027, ys - 0.018, zt + 0.592 - r * 0.03), 0)
    deco(pc, 'pixel', px)
    deco(pc, 'pixel_b', Shape().box((cx - 0.2, ys - 0.026, zt + 0.33), (cx + 0.1, ys - 0.018, zt + 0.345), 0).box((cx - 0.2, ys - 0.026, zt + 0.36), (cx + 0.02, ys - 0.018, zt + 0.375), 0))
    ears, inner = Shape(), Shape()
    for s in (-1, 1):
        q = Matrix.Rotation(s * 0.2, 3, 'Y')
        ears.blob((0, 0, 0), (0.075, 0.04, 0.2), seg=16, rings=12)
        inner.blob((0, 0, 0), (0.045, 0.012, 0.145), seg=14, rings=10)
        for sh, dy in ((ears, 0.0), (inner, -0.036)):
            for v in sh.bm.verts:
                if abs(v.co.x) < 0.3 and v.co.z < 1:
                    v.co = q @ v.co + V(cx + s * 0.24, cy - 0.08 + dy, zt + 0.93)
    deco(pc, 'plastic', ears)
    deco(pc, 'petal', inner)
    scr(pc, V(cx, cy - 0.06, zt + 0.78))
    anchor(top, V(cx, cy, zt))
    kb = Shape().box((cx - 0.31, 2.0, zt - 0.003), (cx + 0.31, 2.17, zt + 0.035), 0.012)
    deco(top, 'plastic', kb)
    ks = Shape()
    for r in range(4):
        for k in range(12):
            if r == 0 and 3 <= k <= 8:
                continue
            ks.box((cx - 0.29 + k * 0.0487, 2.012 + r * 0.037, zt + 0.03), (cx - 0.29 + k * 0.0487 + 0.04, 2.012 + r * 0.037 + 0.03, zt + 0.05), 0)
    ks.box((cx - 0.14, 2.012, zt + 0.03), (cx + 0.14, 2.042, zt + 0.05), 0)
    deco(top, 'key', ks)
    # books with a mug, and a lamp
    b1, _ = book((-1.14, 2.36, zt), 0.56, 0.44, 0.15, 'book_b', 0.12)
    anchor(top, V(-1.14, 2.36, zt))
    b2, _ = book((-1.13, 2.36, zt + 0.15), 0.5, 0.4, 0.15, 'book_a', -0.18)
    anchor(b1, V(-1.13, 2.36, zt + 0.15))
    b3, _ = book((-1.13, 2.36, zt + 0.3), 0.46, 0.38, 0.14, 'book_c', 0.3, mc=0.4)
    anchor(b2, V(-1.13, 2.36, zt + 0.3))
    scr(b3, V(-1.13, 2.36, zt + 0.44), min_cx=0.4)
    lx, ly = 0.17, 2.38
    lb = Fine()
    lb.px.cyl(V(lx, ly, zt + 0.08), 0.21, 0.16, seg=16)
    lb.look(lambda s: s.lathe([(0.21, zt), (0.21, zt + 0.05), (0.17, zt + 0.15), (0.05, zt + 0.16), (0.0, zt + 0.16)], center=V(lx, ly, 0), seg=28))
    la = part('desk_lamp', 'cushion', lb, min_cx=0.3)
    arm = Shape().tube([V(lx + 0.14, ly + 0.14, zt + 0.06), V(lx + 0.14, ly + 0.2, zt + 0.5), V(lx + 0.13, ly + 0.16, zt + 0.72), V(lx + 0.02, ly - 0.02, zt + 0.86)], [0.02] * 4, seg=10)
    deco(la, 'brass', arm)
    ax = V(-0.35, -0.75, -0.7).normalized()
    q = ax.to_track_quat('Z', 'Y')
    hd = Shape().lathe([(0.03, -0.12), (0.06, -0.08), (0.17, 0.12), (0.155, 0.12), (0.05, -0.05), (0.02, -0.06)], seg=24)
    bl = Shape().blob((0, 0, 0.05), (0.06, 0.06, 0.07), seg=12, rings=8)
    for s in (hd, bl):
        for v in s.bm.verts:
            v.co = q @ v.co + V(lx + 0.0, ly - 0.06, zt + 0.84)
    deco(la, 'cushion', hd)
    deco(la, 'bulb', bl)
    scr(la, V(lx - 0.02, ly - 0.03, zt + 0.16), min_cx=0.3)
    anchor(top, V(lx - 0.02, ly - 0.03, zt))


def chair():
    cx, cy, zs = -0.62, 1.2, 1.12
    sh = Fine()
    sh.px.box((cx - 0.34, cy - 0.32, zs - 0.09), (cx + 0.34, cy + 0.32, zs), 0)
    sh.look(lambda s: s.prism(rounded(cx, cy, 0.68, 0.64, 0.12, zs - 0.08), (0, 0, 0.08)))
    c = part('chair', 'wood', sh, bev=0.02)
    lg = Shape()
    for sx in (-1, 1):
        for sy in (-1, 1):
            lg.tube([V(cx + sx * 0.26, cy + sy * 0.24, zs - 0.04), V(cx + sx * 0.31, cy + sy * 0.29, FZ)], [0.034, 0.024], seg=10)
        lg.tube([V(cx + sx * 0.285, cy - 0.265, 0.85), V(cx + sx * 0.285, cy + 0.265, 0.85)], [0.018, 0.018], seg=8)
        lg.tube([V(cx + sx * 0.29, cy - 0.27, zs - 0.05), V(cx + sx * 0.3, cy - 0.35, zs + 0.72)], [0.03, 0.022], seg=10)
    for z in (0.2, 0.42, 0.64):
        n = 8
        pts = [V(cx - 0.3 + 0.6 * i / n, cy - 0.27 - 0.08 * z / 0.64 - 0.05 * math.sin(math.pi * i / n), zs + z) for i in range(n + 1)]
        for a, b in zip(pts, pts[1:]):
            lg.box((-0.005, -0.012, -0.05), ((b - a).length + 0.005, 0.012, 0.05), 0.004, frame(a, (b - a).normalized(), Z.cross((b - a).normalized()), Z))
    deco(c, 'wood', lg)
    cu = Fine()
    cu.px.box((cx - 0.31, cy - 0.27, zs - 0.004), (cx + 0.31, cy + 0.29, zs + 0.16), 0)
    K.pillow(cu, V(cx, cy + 0.01, zs + 0.075), (0.68, 0.62, 0.18), n=16, plump=0.3, tuck=0.03)
    p = part('chair_cushion', 'cushion', cu, min_cx=0.3)
    scr(p, V(cx, cy + 0.01, zs + 0.16), min_cx=0.3)
    anchor(c, V(cx, cy, zs))
    scr(c, V(cx + 0.0, cy, zs - 0.09), -Z)


# ===================================================================== the bed =====================================================================
def bed():
    x0, x1, yf, yb = 0.72, 2.6, -0.12, 2.74
    cx = (x0 + x1) / 2
    # an upholstered headboard with an arched top and buttons
    hz = 2.42
    hb = Fine()
    hb.px.box((x0 - 0.04, yb, FZ), (x1 + 0.04, BW - 0.002, hz - 0.12), 0)
    def top_z(x):
        return hz - 0.24 * abs((x - cx) / (x1 - cx + 0.04)) ** 2.4
    nx, nz = 30, 22
    P = []
    btn = [(cx + (i - (1.5 if r % 2 else 2)) * 0.42, 1.62 + r * 0.24) for r in range(3) for i in range(4 if r % 2 else 5)]
    btn = [b for b in btn if x0 + 0.12 < b[0] < x1 - 0.12]
    for i in range(nx + 1):
        x = x0 - 0.04 + (x1 - x0 + 0.08) * i / nx
        row = []
        for j in range(nz + 1):
            z = FZ + (top_z(x) - FZ) * j / nz
            e = min(1, min(x - x0 + 0.04, x1 + 0.04 - x, top_z(x) - z) / 0.09)
            d = sum(math.exp(-((x - bx) ** 2 + (z - bz) ** 2) / 0.006) for bx, bz in btn)
            row.append(V(x, yb - 0.02 * 0 + 0.07 * (1 - math.sqrt(max(0, 1 - (1 - max(0, e)) ** 2))) - 0.03 + 0.045 * d, z))
        P.append(row)
    K.sheet(hb, P, 0.1)
    h = part('headboard', 'headboard', hb)
    deco(h, 'headboard', Shape().box((x0 - 0.02, yb + 0.03, FZ), (x1 + 0.02, BW - 0.002, hz - 0.28), 0.01))
    bs = Shape()
    for bx, bz in btn:
        bs.blob(V(bx, yb + 0.012, bz), (0.028, 0.016, 0.028), seg=10, rings=6)
    deco(h, 'brass', bs)
    scr(h, V(cx - 0.42, yb - 0.028, 2.1 + 0.02), FRONT)
    scr(h, V(cx + 0.42, yb - 0.028, 2.1 + 0.02), FRONT)
    for x in (1.15, 2.15):
        anchor(WALLS['back', 'lo', 2], V(x, BW, 1.2), FRONT)
    anchor(WALLS['back', 'up', 2], V(1.65, BW, 1.98), FRONT)
    # the frame
    zf0, zf1 = 0.82, 1.27
    f = part('bed_frame', 'wood', Fine().box((x0, yf, zf0), (x1, yb - 0.002, zf1), step=(0.24, 0.24, 0.23)), bev=0.03, seg=3)
    lg = Shape()
    for x in (x0 + 0.12, x1 - 0.12):
        for y in (yf + 0.12, yb - 0.2):
            lg.lathe([(0.045, FZ), (0.05, FZ + 0.02), (0.075, zf0 + 0.02)], center=V(x, y, 0), seg=16)
    deco(f, 'wood_dark', lg)
    for x in (1.15, 2.17):
        scr(f, V(x, yf, 1.03), FRONT)
    for y in (0.6, 1.7):
        scr(f, V(x1, y, 1.03), RIGHT)
        scr(f, V(x0, y - 0.2, 1.03), LEFT)
    # mattress, pillows, duvet, a throw
    zm = 1.58
    ma = part('mattress', 'linen', Fine().box((x0 + 0.05, yf + 0.05, zf1 - 0.01), (x1 - 0.05, yb - 0.01, zm), step=0.24), bev=0.07, seg=3)
    pi = Shape()
    for z in (zf1 + 0.05, zm - 0.03):
        pi.tube([V(x0 + 0.045, yf + 0.045, z), V(x1 - 0.045, yf + 0.045, z), V(x1 - 0.045, yb - 0.05, z)], [0.012] * 3, seg=6)
    for x in (1.15, 2.17):
        for y in (0.5, 1.6):
            anchor(f, V(x, y, zf1 - 0.01))
    # the duvet hangs over three sides; quilted in squares, with loose folds where it hangs
    W, H, r, th = x1 - x0 + 0.1, 0.4, 0.09, 0.1
    yd0, yd1 = yf - 0.05, 1.86
    def path(s):   # along the surface from the flat top over the rounded edge: (out, down)
        if s <= 0:
            return s, 0.0
        q = r * math.pi / 2
        if s < q:
            return r * math.sin(s / r), r * (1 - math.cos(s / r))
        return r, r + (s - q)
    flat = W / 2 - r
    Ls = flat + r * math.pi / 2 + H - r
    Lf = (yd1 - yd0 - r) + r * math.pi / 2 + H - r
    nS, nT = 44, 34
    flat_t = yd1 - yd0 - r
    P = []
    for i in range(nS + 1):
        s = -Ls + 2 * Ls * i / nS
        row = []
        for j in range(nT + 1):
            t = Lf * j / nT              # from the pillow end to the foot
            es, et = max(0.0, abs(s) - flat), max(0.0, t - flat_t)
            rho = max(es, et)            # over a corner both hang: one round skirt instead of a crumpled point
            th_a = math.atan2(et, es) if rho > 0 else 0.0
            dx, dy = math.copysign(math.cos(th_a), s), -math.sin(th_a)
            out, down = path(rho)
            phi = min(rho / r, math.pi / 2)
            n = V(dx * math.sin(phi), dy * math.sin(phi), math.cos(phi))
            hang = min(1.0, down / H)
            wave = 0.03 * hang * math.sin(t * 7.3 + s * 7.9)
            q = (abs(math.sin(math.pi * (s / 0.4 + 0.5))) * abs(math.sin(math.pi * (t / 0.4)))) ** 0.45
            p = V(cx + math.copysign(min(abs(s), flat), s) + dx * out, yd1 - min(t, flat_t) + dy * out, zm + th * 0.55 - down)
            row.append(p + n * (0.012 + wave + 0.075 * q))
        P.append(row)
    du = Fine()
    zt = zm + 0.14
    du.px.box((x0 - 0.02, yd0 + 0.02, zm - 0.012), (x1 + 0.02, yd1, zt), 0)
    for lo, hi in (((x0 - 0.05, yd0, 1.29), (x0 + 0.045, yd1, zt - 0.03)), ((x1 - 0.045, yd0, 1.29), (x1 + 0.05, yd1, zt - 0.03)), ((x0 + 0.02, yd0 - 0.01, 1.29), (x1 - 0.02, yf + 0.045, zt - 0.035))):
        du.px.box(lo, hi, 0)
    K.sheet(du, [list(reversed(q)) for q in P], 0.09)
    d = part('duvet', 'duvet', du)
    # turned back at the pillow end
    F = []
    for i in range(27):
        s = -(flat + 0.05) + 2 * (flat + 0.05) * i / 26
        row = []
        for j in range(13):
            a = math.pi * 0.9 * (1 - min(1, j / 5))
            y = 1.88 - (0 if j < 5 else (j - 5) * 0.05) - 0.0 + 0.06 * math.sin(a) * (j < 5)
            z = zt + 0.045 - 0.06 * (1 - math.cos(a)) * (j < 5) + 0.012 * math.sin(s * 9 + j)
            row.append(V(cx + s * (1.0 + 0.02 * math.sin(j)), y, z + (0.02 if j < 11 else 0)))
        F.append(row)
    fo = Shape()
    K.sheet(fo, [list(reversed(q)) for q in F], 0.05)
    deco(d, 'duvet_in', fo)
    for x in (1.15, 2.17):
        for y in (0.3, 1.0):
            anchor(ma, V(x, y, zm))
    sx = [cx + k * 0.4 for k in (-1.5, -0.5, 0.5, 1.5)]
    for x, y in ((sx[0], 1.26), (sx[3], 1.26), (sx[1], 0.86), (sx[2], 0.86)):
        scr(d, V(x, y, zt + 0.005))
    # a knitted throw across the foot end
    T = []
    ty0, ty1 = -0.02, 0.62
    for i in range(31):
        s = -(Ls - 0.16) + 2 * (Ls - 0.16) * i / 30
        ox, dz = path(abs(s) - flat - 0.03)
        x = math.copysign(flat + 0.03 + ox, s) if abs(s) > flat + 0.03 else s
        row = []
        for j in range(21):
            y = ty0 + (ty1 - ty0) * j / 20 + 0.02 * math.sin(s * 3)
            rib = 0.014 * math.sin(j * math.pi / 2) * (1 if (i // 1) % 2 else 0.6)
            out = V(math.copysign(1, s) if dz > r else 0, 0, 0 if dz > r else 1)
            row.append(V(cx + x * 1.045, y, zt + 0.12 - dz) + out * rib)
        T.append(row)
    tw = Fine()
    tw.px.box((x0 - 0.05, ty0 + 0.02, zt - 0.012), (x1 + 0.05, ty1 - 0.02, zt + 0.14), 0)
    K.sheet(tw, T, 0.07)
    th_ = part('throw', 'throw', tw, min_cx=0.2)
    fr = Shape()
    for s in (-1, 1):
        for k in range(16):
            y = ty0 + 0.03 + k * (ty1 - ty0 - 0.05) / 15
            fr.tube([V(cx + s * (W / 2 + 0.05), y, zt - 0.16), V(cx + s * (W / 2 + 0.06), y + 0.01, zt - 0.3)], [0.012, 0.009], seg=5)
    deco(th_, 'throw', fr)
    for x in (sx[0] - 0.05, sx[3] + 0.05):
        scr(th_, V(x, 0.3, zt + 0.13), min_cx=0.2)
    for x in (sx[1] - 0.05, sx[2] + 0.05):
        anchor(d, V(x, 0.3, zt))
    # pillows, a heart cushion and a teddy bear
    for s, m in ((-1, 'linen'), (1, 'duvet_in')):
        px, py = cx + s * 0.46, 2.3
        sh = Fine()
        sh.px.box((px - 0.39, py - 0.24, zm - 0.008), (px + 0.39, py + 0.24, zm + 0.27), 0)
        K.pillow(sh, V(px, py, zm + 0.12), (0.9, 0.62, 0.32), Matrix.Rotation(0.05 * s, 4, 'Z') @ Matrix.Rotation(0.1, 4, 'X'), n=22, plump=0.36, tuck=0.07)
        p = part('pillow', m, sh)
        st = Shape()  # piping round the seam
        q = Matrix.Rotation(0.05 * s, 4, 'Z') @ Matrix.Rotation(0.1, 4, 'X')
        ed = []
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            for k in range(8):
                u, v = a[0] + (b[0] - a[0]) * k / 8, a[1] + (b[1] - a[1]) * k / 8
                ed.append(V(px, py, zm + 0.12) + q @ V(u * 0.45 * (1 - 0.07 * (1 - v * v)), v * 0.31 * (1 - 0.07 * (1 - u * u)), 0))
        st.tube(ed + [ed[0]], [0.013] * (len(ed) + 1), seg=6)
        deco(p, 'headboard' if s < 0 else 'cushion', st)
        scr(p, V(px, py + 0.02, zm + 0.275))
        anchor(ma, V(px, py, zm))
    hx, hy = cx + 0.42, 1.02
    def heart(k, z):
        out = []
        for i in range(40):
            a = 2 * math.pi * i / 40
            out.append(V(hx + k * 0.0188 * 16 * math.sin(a) ** 3, hy + k * 0.0188 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)), z))
        return out
    he = Fine()
    he.px.box((hx - 0.22, hy - 0.2, zt - 0.01), (hx + 0.22, hy + 0.2, zt + 0.17), 0)
    rings = [(0.05, 0.0), (0.75, 0.0), (0.93, 0.03), (1.0, 0.08), (0.95, 0.125), (0.8, 0.16), (0.55, 0.18), (0.28, 0.188), (0.03, 0.19)]
    def heart_look(s):
        rr = [[s.bm.verts.new(p) for p in heart(k, zt + z)] for k, z in rings]
        for a, b in zip(rr, rr[1:]):
            for i in range(40):
                s.bm.faces.new((a[i], a[(i + 1) % 40], b[(i + 1) % 40], b[i])).smooth = True
        s.bm.faces.new(rr[-1])
        s.bm.faces.new(list(reversed(rr[0])))
        import bmesh
        bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces)
    he.look(heart_look)
    hp = part('heart_cushion', 'cushion', he, min_cx=0.6)
    scr(hp, V(hx, hy, zt + 0.185), min_cx=0.6)
    anchor(d, V(hx, hy, zt))
    teddy(V(cx - 0.42, 1.62, zt + 0.02), d)


def teddy(c, host):
    """A teddy bear sitting against the pillows, facing the foot end."""
    def W(x, y, z):
        return V(x, y, z) * 1.3
    sh = Fine()
    sh.px.box(c + V(-0.25, -0.26, -0.03), c + V(0.25, 0.25, 0.55), 0)
    sh.px.box(c + V(-0.22, -0.16, 0.54), c + V(0.22, 0.23, 0.96), 0)
    body = [(c + W(0, 0, 0.2), W(0.19, 0.16, 0.22)), (c + W(0, -0.02, 0.55), W(0.185, 0.165, 0.165))]
    for s in (-1, 1):
        body += [(c + W(s * 0.145, 0.02, 0.7), W(0.065, 0.045, 0.065)), (c + W(s * 0.13, -0.2, 0.07), W(0.075, 0.16, 0.075), Matrix.Rotation(-s * 0.35, 4, 'Z').to_quaternion()),
                 (c + W(s * 0.2, -0.05, 0.27), W(0.06, 0.07, 0.14), Matrix.Rotation(s * -0.6, 4, 'Y').to_quaternion())]
    K.blend(sh, body, 0.05)
    t = part('teddy', 'teddy', sh, min_cx=0.4)
    pale = Shape().blob(c + W(0, -0.165, 0.5), W(0.075, 0.06, 0.06), seg=14, rings=8).blob(c + W(0, -0.1, 0.2), W(0.13, 0.08, 0.15), seg=16, rings=10)
    for s in (-1, 1):
        pale.blob(c + W(s * 0.185, -0.345, 0.075), W(0.052, 0.022, 0.056), seg=12, rings=7)
        pale.blob(c + W(s * 0.147, -0.02, 0.7), W(0.038, 0.02, 0.04), seg=10, rings=6)
    deco(t, 'teddy_b', pale)
    ink = Shape().blob(c + W(0, -0.222, 0.525), W(0.03, 0.02, 0.022), seg=10, rings=6)
    for s in (-1, 1):
        ink.blob(c + W(s * 0.068, -0.17, 0.59), W(0.018, 0.014, 0.02), seg=8, rings=6)
    deco(t, 'ink', ink)
    bow = Shape()
    for s in (-1, 1):
        bow.blob(c + W(s * 0.06, -0.165, 0.395), W(0.06, 0.025, 0.04), seg=10, rings=6)
    bow.blob(c + W(0, -0.18, 0.395), W(0.022, 0.02, 0.022), seg=8, rings=5)
    deco(t, 'cushion', bow)
    scr(t, c + V(0, -0.235, 0.31), V(0, -1, 0.15), min_cx=0.4)
    anchor(host, c + V(0, 0.09, -0.02))


def nightstand():
    x0, x1, yf, yb, zt = 2.7, 3.27, 2.4, BW - 0.002, 1.38
    n = part('nightstand', 'wood_white', Fine().box((x0, yf, FZ + 0.12), (x1, yb, zt), step=0.15), min_cx=0.2, bev=0.02)
    lg = Shape()
    for x in (x0 + 0.07, x1 - 0.07):
        for y in (yf + 0.07, yb - 0.07):
            lg.lathe([(0.022, FZ), (0.035, FZ + 0.13)], center=V(x, y, 0), seg=12)
    deco(n, 'wood', lg)
    dr = part('nightstand_drawer', 'headboard', Fine().box((x0 + 0.04, yf - 0.14, FZ + 0.17), (x1 - 0.04, yf + 0.002, zt - 0.05), step=0.15), min_cx=0.2, bev=0.02)
    xm = (x0 + x1) / 2
    deco(dr, 'brass', knob(Shape(), V(xm, yf - 0.14, 1.24), FRONT, 0.04))
    scr(dr, V(xm, yf - 0.14, 0.99), FRONT, min_cx=0.2)
    anchor(n, V(xm, yf, 1.05), FRONT, min_cx=0.2)
    scr(n, V(x1, 2.66, 1.05), RIGHT, min_cx=0.2)
    anchor(WALLS['back', 'lo', 2], V(xm, BW, 1.12), FRONT, min_cx=0.2)
    # the lamp: a ceramic foot and a linen shade
    ly = 2.67
    l = Fine()
    l.px.cyl(V(xm, ly, zt + 0.09), 0.19, 0.18, seg=16)
    l.px.cyl(V(xm, ly, zt + 0.42), 0.17, 0.6, seg=16)
    l.look(lambda s: s.lathe([(0.17, zt), (0.18, zt + 0.02), (0.175, zt + 0.06), (0.19, zt + 0.12), (0.17, zt + 0.22), (0.09, zt + 0.3), (0.04, zt + 0.34), (0.035, zt + 0.7), (0.0, zt + 0.71)], center=V(xm, ly, 0), seg=28))
    la = part('table_lamp', 'ceramic', l, min_cx=0.2)
    sd = Shape().lathe([(0.24, zt + 0.36), (0.17, zt + 0.7), (0.0, zt + 0.72), (0.0, zt + 0.7), (0.15, zt + 0.68), (0.22, zt + 0.36)], center=V(xm, ly, 0), seg=32)
    deco(la, 'shade', sd)
    deco(la, 'headboard', K.torus(K.torus(Shape(), V(xm, ly, zt + 0.365), 0.236, 0.012, seg=32, ring=6), V(xm, ly, zt + 0.7), 0.168, 0.01, seg=32, ring=6))
    scr(la, V(xm, ly, zt + 0.722), min_cx=0.2)
    anchor(n, V(xm, ly, zt), min_cx=0.2)


def picture(c, w, h, n, art, host, mc=0.0, m='wood'):
    """A framed picture on a wall, facing n; art(sh by material, frame, w, h) draws it."""
    ex = Z.cross(n)
    fr = frame(c, ex, Z, n)
    sh = Fine()
    sh.px.box((-w / 2, -h / 2, -0.002), (w / 2, h / 2, 0.14), 0, fr)
    t = 0.055
    for lo, hi in (((-w / 2, -h / 2), (-w / 2 + t, h / 2)), ((w / 2 - t, -h / 2), (w / 2, h / 2)), ((-w / 2, -h / 2), (w / 2, -h / 2 + t)), ((-w / 2, h / 2 - t), (w / 2, h / 2))):
        sh.box((*lo, -0.002), (*hi, 0.15), frame=fr, solid=False)
    p = part('picture', m, sh, min_cx=mc, bev=0.012)
    deco(p, 'linen', Shape().box((-w / 2 + 0.03, -h / 2 + 0.03, 0), (w / 2 - 0.03, h / 2 - 0.03, 0.125), 0, fr))
    layers = {}
    art(lambda k: layers.setdefault(k, Shape()), fr, w - 2 * t - 0.1, h - 2 * t - 0.1)
    for k, s in layers.items():
        deco(p, k, s)
    scr(p, fr @ V(0, 0, 0.132), n, min_cx=mc)
    anchor(host, Vector(c), n)
    return p


def art_moon(L, fr, w, h):
    n = fr.to_3x3() @ Z
    L('book_b').box((-w / 2, -h / 2, 0.12), (w / 2, h / 2, 0.127), 0, fr)
    L('petal_b').cyl(fr @ V(w * 0.2, h * 0.3, 0.128), h * 0.1, 0.006, axis=n, seg=24)
    for x, y in ((-0.35, 0.38), (-0.1, 0.25), (-0.38, 0.1), (0.4, 0.05), (0.02, 0.42)):
        L('petal_b').cyl(fr @ V(w * x, h * y, 0.128), 0.011, 0.006, axis=n, seg=6)
    for z, m, k in ((0.13, 'headboard', 0.0), (0.132, 'duvet', 1.7)):
        pts = [fr @ V(-w / 2 + w * i / 12, -h * (0.12 + 0.1 * k) + h * 0.09 * math.sin(i * 0.9 + k * 2), z) for i in range(13)]
        L(m).prism([fr @ V(-w / 2, -h / 2, z)] + pts + [fr @ V(w / 2, -h / 2, z)], n * 0.003)


def art_leaf(L, fr, w, h):
    n = fr.to_3x3() @ Z
    L('leaf').tube([fr @ V(0, -h * 0.42, 0.13), fr @ V(0.01, h * 0.38, 0.13)], [0.007, 0.004], seg=5)
    for i in range(5):
        for s in (-1, 1):
            z = -h * 0.28 + i * h * 0.14
            a = [V(0, 0, 0), V(0.5, 0.12, 0), V(1, 0.75, 0), V(0.35, 0.55, 0)]
            L('leaf' if i % 2 else 'leaf_b').prism([fr @ V(s * p.x * w * (0.42 - 0.05 * i), z + p.y * h * 0.17, 0.127) for p in a], n * 0.005)


def art_rainbow(L, fr, w, h):
    n = fr.to_3x3() @ Z
    for i, m in enumerate(('petal', 'petal_b', 'leaf_b', 'book_b')):
        r = w * (0.44 - i * 0.075)
        out = [fr @ V(r * math.cos(a), -h * 0.25 + r * math.sin(a), 0.127) for a in (math.pi * k / 20 for k in range(21))]
        r2 = r - w * 0.055
        inn = [fr @ V(r2 * math.cos(a), -h * 0.25 + r2 * math.sin(a), 0.127) for a in (math.pi * (20 - k) / 20 for k in range(21))]
        L(m).prism(out + inn, n * 0.005)


def pictures():
    up = WALLS['back', 'up', 2]
    picture(V(1.12, BW, 2.94), 0.62, 0.74, FRONT, art_moon, up, 0.0)
    picture(V(1.86, BW, 2.94), 0.56, 0.56, FRONT, art_rainbow, up, 0.3, 'brass')
    picture(V(2.62, BW, 2.9), 0.62, 0.8, FRONT, art_leaf, up, 0.5)


# ===================================================================== the left wall =====================================================================
def dresser():
    y0, y1, xb, xf, zt = 0.42, 1.88, -BW + 0.002, -2.32, 1.72
    d = part('dresser', 'wood_white', Fine().box((xb, y0, FZ + 0.1), (xf, y1, zt - 0.05), step=0.2), min_cx=0, bev=0.02)
    deco(d, 'wood', Shape().box((xb, y0 - 0.03, zt - 0.06), (xf + 0.04, y1 + 0.03, zt), 0), bev=0.018, seg=2)
    lg = Shape()
    for x in (xb + 0.08, xf - 0.06):
        for y in (y0 + 0.08, y1 - 0.08):
            lg.lathe([(0.025, FZ), (0.045, FZ + 0.11)], center=V(x, y, 0), seg=12)
    deco(d, 'wood', lg)
    ym = (y0 + y1) / 2
    for z0, z1 in ((FZ + 0.13, FZ + 0.545), (FZ + 0.555, zt - 0.075)):
        r = part('dresser_drawer', 'cushion', Fine().box((xf - 0.002, y0 + 0.03, z0), (xf + 0.14, y1 - 0.03, z1), step=0.2), bev=0.02)
        kn = Shape()
        # the lower drawer has its screw between the two of the upper one: screws on one plane stay 0.52 apart
        low = z0 < 1
        for y in ((ym - 0.42, ym + 0.42) if low else (ym,)):
            knob(kn, V(xf + 0.14, y, (z0 + z1) / 2), RIGHT, 0.045)
        deco(r, 'brass', kn)
        for y in ((ym,) if low else (ym - 0.46, ym + 0.46)):
            scr(r, V(xf + 0.14, y, (z0 + z1) / 2), RIGHT)
        anchor(d, V(xf, ym + (0.3 if z0 < 1 else -0.3), (z0 + z1) / 2), RIGHT)
    up = WALLS['left', 'up', 2]
    for y in (1.0, 1.62):
        anchor(WALLS['left', 'lo', 2], V(-BW, y, 1.2), RIGHT)
    scr(up, V(-BW, 1.86, 3.05), RIGHT)
    # a round brass mirror above it
    mc = V(-BW, ym, 2.55)
    mi = Fine()
    mi.px.cyl(mc + V(0.075, 0, 0), 0.5, 0.154, axis=X, seg=24)
    mi.look(lambda s: K.torus(s, mc + V(0.085, 0, 0), 0.47, 0.06, axis=X, seg=48, ring=10))
    mi.look(lambda s: s.cyl(mc + V(0.06, 0, 0), 0.47, 0.12, axis=X, seg=40))
    m = part('mirror', 'brass', mi)
    deco(m, 'mirror', Shape().cyl(mc + V(0.122, 0, 0), 0.425, 0.008, axis=X, seg=40))
    scr(m, mc + V(0.126, 0, 0), RIGHT)
    anchor(up, mc + V(0, 0.0, 0), RIGHT)
    # on top: a jewellery box and a vase of tulips
    c = V(-2.62, 0.78, zt)
    j = part('jewel_box', 'curtain', Fine().box(c + V(-0.2, -0.24, 0), c + V(0.2, 0.24, 0.26), step=0.12), min_cx=0.35, bev=0.025)
    jb = Shape().box(c + V(-0.206, -0.246, 0.155), c + V(0.206, 0.246, 0.175), 0).box(c + V(0.195, -0.04, 0.12), c + V(0.215, 0.04, 0.2), 0.005)
    deco(j, 'brass', jb)
    scr(j, c + V(0, 0, 0.26), min_cx=0.35)
    anchor(d, c, min_cx=0.35)
    c = V(-2.62, 1.52, zt)
    v = Fine()
    v.px.cyl(c + V(0, 0, 0.27), 0.2, 0.54, seg=14)
    v.look(lambda s: s.lathe([(0.13, 0), (0.15, 0.02), (0.19, 0.18), (0.215, 0.36), (0.17, 0.47), (0.12, 0.52), (0.135, 0.58), (0.115, 0.58), (0.1, 0.52)], center=c, seg=28))
    vs = part('vase', 'ceramic', v)
    st, l2, pa, pb = Shape(), Shape(), Shape(), Shape()
    for i in range(7):
        a = i * 2.4
        r = 0.0 if i == 0 else 0.13 + 0.04 * (i % 2)
        top = c + V(r * math.cos(a), r * math.sin(a), 0.88 + 0.06 * ((i * 5) % 3))
        st.tube([c + V(0.02 * math.cos(a), 0.02 * math.sin(a), 0.46), c + V(r * 0.5 * math.cos(a), r * 0.5 * math.sin(a), 0.72), top], [0.012, 0.011, 0.01], seg=6)
        (pa if i % 2 else pb).lathe([(0.012, -0.02), (0.055, 0.02), (0.06, 0.07), (0.035, 0.13), (0.012, 0.13)], center=top, seg=10)
        l2.tube([c + V(0.05 * math.cos(a + 1), 0.05 * math.sin(a + 1), 0.54), c + V(0.13 * math.cos(a + 1), 0.13 * math.sin(a + 1), 0.69), c + V(0.2 * math.cos(a + 1), 0.2 * math.sin(a + 1), 0.75)], [0.018, 0.03, 0.004], seg=5)
    for k, s in (('leaf', st), ('leaf_b', l2), ('petal', pa), ('petal_b', pb)):
        deco(vs, k, s)
    scr(vs, c + V(0.212, 0, 0.385), RIGHT)
    anchor(d, c)


def bookcase():
    y0, y1, xb, xf, zt = -1.86, -0.4, -BW + 0.002, -2.4, 2.62
    zb = FZ + 0.16
    sh = Fine()
    sh.box((xb, y0, FZ), (xf, y1, zb), step=0.25)
    sh.box((xb, y0, zb - 0.01), (xf, y0 + 0.07, zt), step=(0.25, 0, 0.25)).box((xb, y1 - 0.07, zb - 0.01), (xf, y1, zt), step=(0.25, 0, 0.25))
    sh.box((xb, y0 + 0.06, zb - 0.01), (xb + 0.16, y1 - 0.06, zt), step=0.25)
    sh.box((xb + 0.15, y0 + 0.06, zt - 0.08), (xf, y1 - 0.06, zt), step=0.25)
    shelves = (1.36, 1.98)
    for z in shelves:
        sh.box((xb + 0.15, y0 + 0.06, z - 0.06), (xf - 0.01, y1 - 0.06, z), step=0.25)
    b = part('bookcase', 'wood_white', sh, bev=0.014)
    ym = (y0 + y1) / 2
    # books on the two upper shelves, a few of them leaning
    cols = ('book_a', 'book_b', 'book_c', 'book_d', 'duvet', 'linen')
    sets = {c: Shape() for c in cols}
    gold = Shape()
    for z, a, e in ((1.36, y0 + 0.1, y1 - 0.12), (1.98, y0 + 0.1, y1 - 0.62)):
        y, i = a, 0
        while y < e - 0.05:
            t, h, dp = RND.uniform(0.055, 0.1), RND.uniform(0.32, 0.47), RND.uniform(0.24, 0.31)
            c = cols[(i * 5 + int(z * 10)) % 6] if RND.random() < 0.7 else RND.choice(cols)
            sets[c].box((xf - 0.05 - dp, y, z), (xf - 0.05, y + t, z + h), 0.008)
            for zz in (0.06, h - 0.075):
                gold.box((xf - 0.051, y + 0.008, z + zz), (xf - 0.047, y + t - 0.008, z + zz + 0.012), 0)
            y += t + 0.004
            i += 1
    for c, s in sets.items():
        deco(b, c, s)
    deco(b, 'brass', gold)
    # a globe beside the books on the top shelf
    c = V(xf - 0.24, y1 - 0.33, 1.98)
    deco(b, 'book_b', Shape().blob(c + V(0, 0, 0.27), (0.17, 0.17, 0.17), seg=22, rings=14))
    land = Shape()
    for a, z, r in ((0.2, 0.06, 0.07), (-0.5, -0.03, 0.06), (0.9, -0.06, 0.05), (-1.1, 0.07, 0.06), (0.4, -0.11, 0.05)):
        d = V(math.cos(a), math.sin(a), z / 0.17).normalized()
        land.blob(c + V(0, 0, 0.27) + d * 0.135, (r, r, r * 0.8), seg=10, rings=6)
    deco(b, 'leaf_b', land)
    deco(b, 'brass', K.torus(Shape().cyl(c + V(0, 0, 0.012), 0.1, 0.024, seg=20).cyl(c + V(0, 0, 0.06), 0.015, 0.09, seg=8), c + V(0, 0, 0.27), 0.19, 0.01, axis=(0.3, 1, 0.1), seg=30, ring=6, a0=-100, a1=80))
    # wicker baskets on the lowest shelf
    for s in (-1, 1):
        by = ym + s * 0.335
        bk = Fine()
        lo, hi = V(xb + 0.18, by - 0.31, zb), V(xf - 0.02, by + 0.31, zb + 0.44)
        bk.px.box(lo, hi, 0)
        for k in range(6):  # woven bands that bulge in turn
            z0 = zb + 0.005 + k * 0.066
            n = 9
            for i in range(n):
                a, c = lo.y + 0.62 * i / n, lo.y + 0.62 * (i + 1) / n
                o = 0.014 if (i + k) % 2 else 0.0
                bk.look(lambda q, a=a, c=c, o=o, z0=z0: q.box((hi.x - 0.03, a, z0), (hi.x - 0.012 + o, c, z0 + 0.06), 0.008))
        bk.look(lambda q: q.box(lo + V(0, 0.005, 0), hi - V(0.02, 0.005, 0.04), 0.01).box((lo.x, lo.y, hi.z - 0.05), (hi.x + 0.012, hi.y, hi.z), 0.015))
        p = part('basket', 'wicker', bk, min_cx=0.0 if s < 0 else 0.3)
        scr(p, V(hi.x + 0.004, by, zb + 0.2), RIGHT, min_cx=0.0 if s < 0 else 0.3)
    scr(b, V(-2.65, y0, 2.1), FRONT)
    scr(b, V(-2.65, y0, 1.1), FRONT)
    scr(b, V(-2.6, ym + 0.02, zt))
    for y in (-1.55, -0.72):
        floor_anchor(-2.76, y)
    lo0, lo1, up0, up1 = WALLS['left', 'lo', 0], WALLS['left', 'lo', 1], WALLS['left', 'up', 0], WALLS['left', 'up', 1]
    anchor(lo0, V(-BW, -1.6, 1.2), RIGHT)
    anchor(lo1, V(-BW, -0.75, 1.2), RIGHT)
    anchor(up0, V(-BW, -1.6, 2.2), RIGHT)
    anchor(up1, V(-BW, -0.75, 2.2), RIGHT)
    scr(lo0, V(-BW, -2.95, 1.2), RIGHT)
    scr(lo1, V(-BW, 0.0, 1.2), RIGHT)
    scr(up0, V(-BW, -2.6, 2.9), RIGHT)
    scr(up1, V(-BW, 0.15, 3.0), RIGHT)
    scr(up1, V(-BW, 0.15, 2.1), RIGHT)
    # on top: a piggy bank and a trailing plant
    c = V(-2.62, -1.5, zt)
    pg = Fine()
    pg.px.box(c + V(-0.2, -0.17, -0.001), c + V(0.2, 0.17, 0.4), 0)
    legs = [(c + V(sx * 0.12, sy * 0.09, 0.07), (0.05, 0.05, 0.085)) for sx in (-1, 1) for sy in (-1, 1)]
    K.blend(pg, [(c + V(0, 0, 0.23), (0.24, 0.18, 0.175)), (c + V(0.2, 0, 0.25), (0.11, 0.11, 0.11))] + legs
            + [(c + V(0.12, s * 0.09, 0.4), (0.04, 0.035, 0.06), Matrix.Rotation(s * -0.4, 4, 'X').to_quaternion()) for s in (-1, 1)], 0.032)
    p = part('piggy_bank', 'pig', pg, min_cx=0.4)
    deco(p, 'petal', Shape().cyl(c + V(0.3, 0, 0.25), 0.062, 0.05, axis=X, seg=18, bev=0.012))
    ink = Shape()
    for s in (-1, 1):
        ink.cyl(c + V(0.327, s * 0.024, 0.25), 0.012, 0.005, axis=X, seg=8).blob(c + V(0.25, s * 0.085, 0.31), (0.016, 0.013, 0.016), seg=8, rings=5)
    deco(p, 'ink', ink)
    deco(p, 'pig', K.torus(Shape(), c + V(-0.255, 0, 0.27), 0.03, 0.011, axis=X, seg=16, ring=6))
    scr(p, c + V(-0.03, 0, 0.403), min_cx=0.4)
    anchor(b, c)
    c = V(-2.62, -0.7, zt)
    po = Fine()
    po.px.cyl(c + V(0, 0, 0.15), 0.19, 0.3, seg=14)
    po.look(lambda s: s.lathe([(0.13, 0), (0.18, 0.24), (0.2, 0.24), (0.205, 0.3), (0.17, 0.3), (0.165, 0.27)], center=c, seg=26))
    q = part('ivy_pot', 'pot', po, min_cx=0.6)
    lv, lw = Shape(), Shape()
    for i in range(9):
        a = -1.9 + i * 0.47
        d = V(math.cos(a), math.sin(a), 0)
        L = 0.45 + 0.35 * ((i * 7) % 4) / 3 if d.x > 0.1 else 0.12
        pts = [c + V(0, 0, 0.27) + d * 0.08, c + V(0, 0, 0.36) + d * 0.18, c + V(0, 0, 0.26) + d * 0.29, c + V(0, 0, 0.26 - L) + d * 0.33]
        lv.tube(pts, [0.01, 0.009, 0.008, 0.005], seg=5)
        for k in range(8):
            t = k / 7 * 3
            u = min(2, int(t))
            pt = pts[u].lerp(pts[u + 1], t - u)
            s = 0.055 * (1 - 0.35 * k / 7)
            (lv if (i + k) % 3 else lw).blob(pt + d * 0.03 + V(0, 0, 0.015) + d.cross(Z) * (0.045 if k % 2 else -0.045), (s, s, s * 0.45), seg=8, rings=4)
    deco(q, 'leaf', lv)
    deco(q, 'leaf_b', lw)
    deco(q, 'soil', Shape().cyl(c + V(0, 0, 0.27), 0.165, 0.02, seg=20))
    scr(q, c + V(0, 0, 0.285), min_cx=0.6)
    anchor(b, c)


# ===================================================================== on the floor =====================================================================
def rug_and_cat():
    cx, cy, r = -0.75, -1.45, 1.22
    sh = Fine()
    sh.px.cyl(V(cx, cy, FZ + 0.075), r, 0.152, seg=40)
    rings = 11
    sh.look(lambda s: s.cyl(V(cx, cy, FZ + 0.05), r - 0.05, 0.1, seg=48))
    alt = Shape()
    for k in range(rings):  # a braided rug: rings of plaited wool
        rr = r - 0.055 - k * 0.11
        tgt = alt if k % 4 in (1, 2) else sh
        seg = max(12, int(rr * 46))
        f = (lambda s, rr=rr, seg=seg: K.torus(s, V(cx, cy, FZ + 0.085), rr, 0.066, seg=seg, ring=8, wobble=lambda a, n=seg // 2: 0.009 * math.sin(n * a)))
        if tgt is sh:
            sh.look(f)
        else:
            f(alt)
    rug = part('rug', 'rug_a', sh)
    deco(rug, 'rug_b', alt)
    zr = FZ + 0.15
    for a in (100, 190, 280):
        scr(rug, V(cx + 0.85 * math.cos(math.radians(a)), cy + 0.85 * math.sin(math.radians(a)), zr))
    for x, y in ((-1.35, -1.6), (-0.2, -1.3), (-0.95, -1.0), (-1.7, -1.4)):
        floor_anchor(x, y)
    # the basket
    bx, by = cx + 0.42, cy + 0.12
    bk = Fine()
    bk.px.cyl(V(bx, by, zr + 0.13), 0.5, 0.26, seg=24)
    def wicker(s):
        for k in range(5):
            K.torus(s, V(bx, by, zr + 0.035 + k * 0.05), 0.43 + 0.012 * k, 0.034, seg=42, ring=6, wobble=lambda a, k=k: 0.011 * math.sin(10 * a + math.pi * k))
        K.torus(s, V(bx, by, zr + 0.285), 0.485, 0.044, seg=42, ring=7, wobble=lambda a: 0.008 * math.sin(14 * a))
        s.cyl(V(bx, by, zr + 0.06), 0.42, 0.12, seg=36)
    bk.look(wicker)
    b = part('cat_basket', 'wicker', bk, min_cx=0.0)
    cu = Shape()
    cu.blob(V(bx, by, zr + 0.17), (0.43, 0.43, 0.085), seg=28, rings=10)
    deco(b, 'cushion', cu)
    anchor(rug, V(bx, by, zr))
    # the cat, curled up
    zc = zr + 0.24
    c = Fine()
    c.px.box((bx - 0.3, by - 0.26, zc - 0.002), (bx + 0.3, by + 0.26, zc + 0.24), 0)
    el = []
    for i in range(9):  # the back, a fat curve from the rump round to the shoulders
        a = math.radians(-60 + i * 28)
        w = 0.135 + 0.035 * math.sin(math.pi * i / 8)
        el.append((V(bx + 0.17 * math.cos(a), by + 0.15 * math.sin(a), zc + 0.06), (w, w, w * 0.95)))
    hd = V(bx - 0.04, by - 0.2, zc + 0.1)
    el += [(hd, (0.125, 0.115, 0.105)), (hd + V(0, -0.09, -0.025), (0.055, 0.045, 0.045))]
    for s in (-1, 1):
        el.append((hd + V(s * 0.075, 0.03, 0.105), (0.038, 0.022, 0.055)))
    for i in range(8):  # the tail wraps round the front to the nose
        a = math.radians(-58 - i * 7)
        el.append((V(bx + (0.3 + 0.004 * i) * math.cos(a), by + 0.31 * math.sin(a), zc - 0.0), (0.05, 0.05, 0.046)))
    K.blend(c, el, 0.036)
    ct = part('cat', 'cat', c, min_cx=0.0)
    deco(ct, 'cat_b', Shape().blob(hd + V(0, -0.1, -0.03), (0.06, 0.04, 0.042), seg=14, rings=8).blob(V(bx + 0.3 * math.cos(-1.99), by + 0.31 * math.sin(-1.99), zc), (0.054, 0.052, 0.05), seg=12, rings=8))
    st = Shape()
    for i in range(6):  # tabby stripes over the back
        a = math.radians(-22 + i * 32)
        w = 0.138 + 0.037 * math.sin(math.pi * (i * 32 + 38) / 224)
        K.torus(st, V(bx + 0.17 * math.cos(a), by + 0.15 * math.sin(a), zc + 0.06), w * 0.985, 0.012, axis=(-math.sin(a), math.cos(a), 0), seg=18, ring=6)
    for k in (-1, 0, 1):
        st.tube([hd + V(k * 0.035, -0.055, 0.092), hd + V(k * 0.042, 0.03, 0.108)], [0.009, 0.006], seg=5)
    deco(ct, 'cat_c', st)
    ink = Shape().blob(hd + V(0, -0.142, -0.008), (0.014, 0.01, 0.01), seg=8, rings=5)
    for s in (-1, 1):
        K.torus(ink, hd + V(s * 0.052, -0.108, 0.025), 0.022, 0.0055, axis=(s * 0.35, -1, 0), seg=10, ring=5, a0=200, a1=340)
    deco(ct, 'ink', ink)
    scr(ct, V(bx + 0.03, by + 0.14, zc + 0.23))
    anchor(b, V(bx, by, zc))


def bench():
    """An upholstered chest at the foot of the bed."""
    x0, x1, y0, y1 = 0.98, 2.42, -1.3, -0.72
    b = part('bench', 'wood_white', Fine().box((x0, y0, FZ + 0.03), (x1, y1, FZ + 0.52), step=0.2), min_cx=0.5, bev=0.02)
    deco(b, 'wood', Shape().box((x0 - 0.02, y0 - 0.02, FZ), (x1 + 0.02, y1 + 0.02, FZ + 0.06), 0), min_cx=0.5, bev=0.012)
    zt = FZ + 0.52
    c = Fine()
    c.px.box((x0 + 0.01, y0 + 0.01, zt - 0.004), (x1 - 0.01, y1 - 0.01, zt + 0.17), 0)
    tuft = [(x0 + 0.24 + k * 0.32, (y0 + y1) / 2) for k in range(4)]
    def dents(u, v):
        x, y = (x0 + x1) / 2 + u * 0.74, (y0 + y1) / 2 + v * 0.31
        return sum(math.exp(-((x - a) ** 2 + (y - q) ** 2) / 0.008) for a, q in tuft)
    K.pillow(c, V((x0 + x1) / 2, (y0 + y1) / 2, zt + 0.075), (x1 - x0 + 0.06, y1 - y0 + 0.05, 0.2), n=22, plump=0.16, tuck=0.0, dents=dents)
    p = part('bench_seat', 'headboard', c, min_cx=0.5)
    bs = Shape()
    for a, q in tuft[1:3]:
        bs.blob(V(a, q, zt + 0.142), (0.032, 0.032, 0.02), seg=10, rings=6)
    deco(p, 'brass', bs, min_cx=0.5)
    for a, q in (tuft[0], tuft[3]):
        scr(p, V(a, q, zt + 0.125), min_cx=0.5)
    anchor(b, V((x0 + x1) / 2, (y0 + y1) / 2, zt), min_cx=0.5)
    for x in (x0 + 0.35, x1 - 0.35):
        scr(b, V(x, y0, FZ + 0.29), FRONT, min_cx=0.5)
    floor_anchor(1.2, -1.0, 0.5)
    floor_anchor(2.0, -1.0, 0.5)


def plant():
    """A rubber plant in a big pot, in the front corner by the left wall."""
    c = V(-2.38, -2.62, FZ)
    p = Fine()
    p.px.cyl(c + V(0, 0, 0.27), 0.3, 0.542, seg=18)
    p.look(lambda s: s.lathe([(0.22, 0), (0.24, 0.02), (0.31, 0.46), (0.335, 0.46), (0.335, 0.55), (0.29, 0.55), (0.28, 0.49)], center=c, seg=32))
    po = part('plant_pot', 'pot', p, min_cx=0.3)
    deco(po, 'soil', Shape().cyl(c + V(0, 0, 0.48), 0.285, 0.03, seg=24))
    stem, la, lb = Shape(), Shape(), Shape()
    K_ = 15
    for j, (dx, dy, h) in enumerate(((0.0, 0.0, 1.5), (0.08, -0.06, 1.05))):
        top = c + V(dx * 1.8, dy * 1.8, h)
        stem.tube([c + V(dx, dy, 0.46), c + V(dx * 1.4, dy * 1.4, 0.46 + (h - 0.46) / 2), top], [0.028, 0.022, 0.014], seg=8)
        for i in range(K_ if j == 0 else 9):
            t = (i + 1) / (K_ if j == 0 else 9)
            a = i * 2.4 + j
            o = c + V(dx * (1 + 0.8 * t), dy * (1 + 0.8 * t), 0.62 + (h - 0.62) * t)
            d = V(math.cos(a), math.sin(a), 0)
            if o.x + d.x * 0.5 < -BW + 0.08:
                d.x *= 0.25
            up = 0.25 + 0.75 * t
            L = 0.36 - 0.1 * t
            ax = (d * (1.1 - 0.7 * t) + V(0, 0, up)).normalized()
            sd = ax.cross(Z).normalized()
            nn = sd.cross(ax)
            sh = la if i % 3 else lb
            P = []
            for u in range(7):
                f = u / 6
                w = 0.105 * math.sin(math.pi * min(1, f * 0.96 + 0.03)) ** 0.7
                cc = o + ax * (0.05 + L * f) - Z * 0.16 * f * f * (1 - 0.5 * t)
                P.append([cc + sd * w * k + nn * 0.035 * abs(k) * (w / 0.1) for k in (-1, -0.5, 0, 0.5, 1)])
            K.sheet(sh, P, 0.01)
    deco(po, 'wood_dark', stem)
    deco(po, 'leaf', la)
    deco(po, 'leaf_b', lb)
    for a in (-80, 10):
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        scr(po, c + d * 0.285 + V(0, 0, 0.24), d + V(0, 0, -0.17), min_cx=0.3)


def lights():
    """A string of warm lights along the top of both walls, hung from the wallpaper."""
    for wn, i, a0, a1 in (('back', 2, 0.62, 3.25), ('left', 1, -1.2, 0.7), ('left', 0, -3.25, -1.3), ('left', 2, 0.8, 2.1)):
        fr = frame(V(0, BW, 0), X, Z, FRONT) if wn == 'back' else frame(V(-BW, 0, 0), Y, Z, RIGHT)
        wire, bulbs = Shape(), Shape()
        n = max(2, round((a1 - a0) / 0.95))
        for k in range(n):
            b0, b1 = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n
            pts = [fr @ V(b0 + (b1 - b0) * t / 8, 3.36 - 0.17 * (1 - (t / 4 - 1) ** 2), 0.07) for t in range(9)]
            wire.tube(pts, [0.006] * 9, seg=5)
            for t in (1, 3, 5, 7):
                bulbs.blob(pts[t] - Z * 0.045, (0.026, 0.026, 0.038), seg=10, rings=6)
        host = WALLS[wn, 'up', i]
        deco(host, 'iron', wire)
        deco(host, 'bulb', bulbs)


# ===================================================================== outside =====================================================================
def outside():
    fr = frame(V(-0.52, R + 0.14, 0), -X, Z, BACK)
    w, z0, z1 = 1.24, 1.98, 3.12
    sh = Fine()
    sh.px.box((-w / 2, z0, -0.03), (w / 2, z1, 0.13), 0, fr)
    for lo, hi, d in (((-w / 2, z0), (-w / 2 + 0.12, z1), 0.13), ((w / 2 - 0.12, z0), (w / 2, z1), 0.13), ((-w / 2, z1 - 0.12), (w / 2, z1), 0.13), ((-w / 2, z0), (w / 2, z0 + 0.12), 0.13),
                      ((-0.035, z0), (0.035, z1), 0.115), ((-w / 2, 2.6), (w / 2, 2.66), 0.11)):
        sh.box((*lo, -0.03), (*hi, d), frame=fr, step=0.25, solid=False)
    f = part('window_outside', 'trim', sh, bev=0.015)
    deco(f, 'glass', Shape().box((-w / 2 + 0.05, z0 + 0.05, 0.0), (w / 2 - 0.05, z1 - 0.05, 0.05), 0, fr))
    cu = Shape()
    for s in (-1, 1):
        P = [[fr @ V(s * (0.5 - 0.22 * i / 14 * (1 - 0.35 * math.sin(math.pi * j / 10))), z0 + 0.1 + (z1 - z0 - 0.2) * j / 10, 0.056 + 0.008 * math.sin(i * 1.7)) for j in range(11)] for i in range(15)]
        K.sheet(cu, P, 0.004)
    deco(f, 'curtain', cu)
    shut, slat = Shape(), Shape()
    for s in (-1, 1):
        a0, a1 = sorted((s * (w / 2 + 0.03), s * (w / 2 + 0.47)))
        for lo, hi in (((a0, z0), (a0 + 0.06, z1)), ((a1 - 0.06, z0), (a1, z1)), ((a0, z0), (a1, z0 + 0.08)), ((a0, z1 - 0.08), (a1, z1)), ((a0, 2.52), (a1, 2.6))):
            shut.box((*lo, -0.02), (*hi, 0.075), 0, fr)
        for k in range(15):
            zz = z0 + 0.1 + k * 0.066
            slat.box((a0 + 0.05, zz, 0.0), (a1 - 0.05, zz + 0.045, 0.05), 0.004, fr)
    deco(f, 'headboard', shut, bev=0.01)
    deco(f, 'headboard', slat)
    for a in (-0.29, 0.29):
        scr(f, fr @ V(a, 2.63, 0.115), BACK)
    for (i, z), a in zip(((1, 2.25), (2, 2.88)), (0.0, 0.0)):
        anchor(SIDE['back', i], V(-0.52, R + 0.135, z), BACK)
    # the flower box
    c = V(-0.52, R + 0.13, 1.5)
    b = part('flower_box', 'wood', Fine().box(c + V(-0.7, 0, 0), c + V(0.7, 0.36, 0.34), step=0.2), min_cx=0.2, bev=0.02)
    deco(b, 'soil', Shape().box(c + V(-0.66, 0.04, 0.3), c + V(0.66, 0.32, 0.348), 0), min_cx=0.2)
    gr, fa, fb = Shape(), Shape(), Shape()
    for i in range(22):
        p = c + V(-0.6 + i * 0.057, 0.1 + 0.16 * ((i * 7) % 5) / 4, 0.33)
        h = 0.12 + 0.12 * ((i * 3) % 4) / 3
        gr.tube([p, p + V(0.02 * math.sin(i), 0.03, h)], [0.01, 0.007], seg=5)
        gr.blob(p + V(0, 0, 0.04), (0.055, 0.055, 0.045), seg=8, rings=5)
        s = fa if i % 3 else fb
        q = p + V(0.02 * math.sin(i), 0.03, h)
        s.blob(q, (0.045, 0.03, 0.045), seg=10, rings=4, shape=lambda v: v * (1 + 0.25 * math.cos(5 * math.atan2(v.z, v.x))))
    deco(b, 'leaf', gr, min_cx=0.2)
    deco(b, 'petal', fa, min_cx=0.2)
    deco(b, 'petal_b', fb, min_cx=0.2)
    for x in (-0.42, 0.42):
        scr(b, c + V(x, 0.36, 0.17), BACK, min_cx=0.2)
    anchor(SIDE['back', 1], V(-0.52, R + 0.13, 1.67), BACK)
    # a downpipe on the back wall's corner, and a lantern on the left wall
    x, y = 2.95, R + 0.3
    pi = Fine()
    pi.px.cyl(V(x, y, 1.98), 0.13, 3.0, seg=12)
    pi.look(lambda s: s.cyl(V(x, y, 1.98), 0.12, 3.02, seg=22))
    d = part('downpipe', 'trim', pi, min_cx=0.7)
    br = Shape()
    for z in (0.95, 1.98, 3.0):
        br.cyl(V(x, y, z), 0.145, 0.1, seg=22, bev=0.012)
        br.box((x - 0.23, R + 0.12, z - 0.05), (x + 0.23, R + 0.17, z + 0.05), 0.008)
    deco(d, 'iron', br, min_cx=0.7)
    for z in (1.45, 2.5):
        scr(d, V(x, y + 0.122, z), BACK, min_cx=0.7)
    c = V(-R - 0.13, -1.1, 2.62)
    l = part('lantern', 'iron', Fine().cyl(c + V(-0.08, 0, 0), 0.24, 0.16, axis=X, seg=28, bev=0.02), min_cx=0.4)
    a = Shape().tube([c + V(-0.12, 0, 0.13), c + V(-0.3, 0, 0.24), c + V(-0.4, 0, 0.16)], [0.02, 0.018, 0.016], seg=8)
    q = c + V(-0.4, 0, -0.1)
    a.lathe([(0.02, 0.27), (0.13, 0.16), (0.14, 0.14), (0.0, 0.14)][::-1], center=q, seg=4).box(q + V(-0.09, -0.09, -0.17), q + V(0.09, 0.09, -0.13), 0.005)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a.box(q + V(sx * 0.08 - 0.01, sy * 0.08 - 0.01, -0.15), q + V(sx * 0.08 + 0.01, sy * 0.08 + 0.01, 0.15), 0)
    deco(l, 'iron', a, min_cx=0.4)
    deco(l, 'bulb', Shape().box(q + V(-0.065, -0.065, -0.13), q + V(0.065, 0.065, 0.13), 0.01), min_cx=0.4)
    scr(l, c + V(-0.16, 0, -0.0), LEFT, min_cx=0.4)
    anchor(SIDE['left', 2], c, LEFT)


SUB, BOARDS, WALLS, SIDE = shell()
wardrobe()
window()
desk()
chair()
bed()
nightstand()
pictures()
dresser()
bookcase()
rug_and_cat()
bench()
plant()
lights()
outside()

K.bake_shading(ao_dist=0.45, ao=0.7, edge=0.07, grime=0.06, base=0.96, grain={
    'oak': ((9, 0.9, 1), 0.22), 'wood': ((1.2, 8, 8), 0.14), 'wood_dark': ((8, 8, 1), 0.14), 'throw': ((14, 14, 14), 0.12), 'wicker': ((16, 16, 16), 0.2),
    'rug_a': ((13, 13, 13), 0.13), 'rug_b': ((13, 13, 13), 0.13), 'cat': ((9, 9, 9), 0.12), 'teddy': ((18, 18, 18), 0.16)})
B.save(ROOT, 'room')
