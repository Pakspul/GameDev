"""The classroom for Unscrew: the papier-mâché volcano for the science fair turns out to work.

A corner of a school, cut out with the ground under it: back wall and left wall, open to the front and the right. Nothing is static.

Builds the scene from scratch, saves blender/unscrew/classroom.blend and exports games/unscrew/real/classroom.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/classroom.py   (docs/UNSCREW-BLENDER.md)

The volcano stands on four school tables, higher than the walls. In it live fire salamanders, who took it for a house with central
heating. Round it: the maker on a ladder, the teacher on her desk, the jury, a potato that had already won, two children on a raft that
was a desk, somebody who toasts marshmallows, somebody asleep, and somebody with a hand up since nine o'clock. On the left is the
corridor, where the fastest pupil of the class goes for water; behind it the yard, where the head counts one child too many. In the soil
the ants have a school of their own, and right under the volcano it's parents' evening: four thousand reports, and one parent.

No deadlocks, because every screw points up, outwards, or down where nothing is below it:
  * the volcano's panels point away from its middle and up, over everybody's heads; those at the back wait for the walls;
  * the walls are screwed on from outside, and what hangs on them points into the room or away from it;
  * whoever stands somewhere has a screw on top, and hides one: smoke > fountain > rim > panels > salamanders > board > tables > floor > ants.
"""
import math
import os
import random
import sys

import bpy
import bmesh  # noqa: I001 (bpy brings it)
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
import unscrew_rooms as R  # noqa: E402
from unscrew_kit import Fine, Shape, at_, bx, decal, facing, into, place, solid  # noqa: E402
from unscrew_rooms import GAP, V, X, Y, Z  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(7)
PI, D2R = math.pi, math.pi / 180

# ----- lighter pieces, as in duckfactory.py: no more cuts than something's size asks for -----
_link, _blob, _torus, _letters = K.link_parent, K.Shape.blob, K.torus, K.letters


def quick_link(obj, parent):
    """link_parent() without a scene update for what hasn't been moved."""
    if obj.matrix_basis != Matrix.Identity(4) or parent.matrix_basis != Matrix.Identity(4):
        return _link(obj, parent)
    obj.parent = parent
    return obj


def light_blob(self, center, radii, seg=16, rings=8, shape=None):
    r = max(radii)
    s, n = (6, 4) if r < 0.035 else (9, 5) if r < 0.06 else (10, 6) if r < 0.1 else (13, 8) if r < 0.16 else (99, 99)
    return _blob(self, center, radii, min(seg, s), min(rings, n), shape)


def light_torus(sh, center, R_, r, axis=(0, 0, 1), seg=28, ring=8, **kw):
    return _torus(sh, center, R_, r, axis, min(seg, 10 if R_ < 0.04 else 16 if R_ < 0.11 else 20 if R_ < 0.24 else 99), min(ring, 4 if r < 0.013 else 6 if r < 0.03 else 99), **kw)


def finish(self, name, material):
    """Shape.finish(), which lets every open sheet (paint) keep the front it was drawn with."""
    bm = self.bm
    bm.normal_update()
    was, seen, sheets = {f: f.normal.copy() for f in bm.faces}, set(), []
    for f0 in bm.faces:
        if f0 in seen:
            continue
        isle, todo = [], [f0]
        seen.add(f0)
        while todo:
            f = todo.pop()
            isle.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen:
                        seen.add(g)
                        todo.append(g)
        if any(len(e.link_faces) == 1 for f in isle for e in f.edges):
            sheets.append(isle)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for isle in sheets:
        for f in isle:
            f.normal_update()
            if f.normal.dot(was[f]) < 0:
                f.normal_flip()
    return K.mesh_obj(name, bm, material, smooth=False)


def light_letters(sh, text, fr, height, depth=0.03, fat=0.0, spacing=1.0, slant=0.0, curve=4):
    """Letters; small ones are paint, only their fronts."""
    if height > 0.09:
        return _letters(sh, text, fr, height, depth, fat, spacing, slant, min(curve, 2))
    t = _letters(Shape(), text, Matrix.Identity(4), height, depth, fat, spacing, slant, 1 if height < 0.06 else 2)
    t.bm.normal_update()
    top = max(v.co.z for v in t.bm.verts)
    bmesh.ops.delete(t.bm, geom=[f for f in t.bm.faces if abs(f.normal.z) < 0.9 or f.calc_center_median().z < top - 1e-5], context='FACES')
    for f in t.bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    K.place(t, fr)
    me = bpy.data.meshes.new('tmp')
    t.bm.to_mesh(me)
    t.bm.free()
    sh.bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return sh


K.link_parent, K.Shape.blob, K.torus, K.Shape.finish, K.letters = quick_link, light_blob, light_torus, finish, light_letters
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    # what the palettes repaint
    'wall': ('#e6efdf', 0.9), 'wall_b': ('#6fae98', 0.75), 'mount': ('#8a6a52', 0.9), 'mount_b': ('#755741', 0.9), 'lava': ('#f8601c', 0.45, 0, 0.32), 'lava_b': ('#ffc23a', 0.45, 0, 0.5), 'crust': ('#b8391a', 0.6, 0, 0.2),
    'lino': ('#b9cfc4', 0.6), 'lino_b': ('#a5bfb3', 0.6), 'hall': ('#f2dfae', 0.9), 'hall_b': ('#5f93b8', 0.7), 'brick': ('#b8614a', 0.9), 'brick_b': ('#a2523d', 0.9), 'brick_c': ('#c97b60', 0.9), 'door': ('#d9553f', 0.5), 'trim': ('#fbf6ea', 0.55),
    # what keeps its colour
    'mortar': ('#d8c9b4', 0.95), 'cream': ('#f6eedd', 0.6), 'white': ('#fdfaf4', 0.55), 'oak': ('#d3a066', 0.65), 'oak_b': ('#a8743f', 0.7), 'board': ('#2f4d43', 0.85), 'chalk': ('#f3f6ee', 0.95), 'chalk_y': ('#ffe58a', 0.95),
    'paper': ('#efe8d6', 0.95), 'ink': ('#55524e', 0.9), 'tape': ('#e6cf8f', 0.7), 'card': ('#cfa877', 0.95), 'grass': ('#7fae55', 0.95), 'grass_b': ('#98c267', 0.95), 'sponge': ('#5f9a4c', 0.95), 'wire': ('#aab0b5', 0.4, 0.5),
    'paving': ('#b9b0a2', 0.95), 'paving_b': ('#a59c8e', 0.95), 'soil': ('#8a6245', 0.95), 'soil_b': ('#744f37', 0.95), 'soil_c': ('#a07a57', 0.95), 'rock': ('#a79c8e', 0.95), 'slab': ('#8e8a84', 0.95), 'sand': ('#ecd59c', 0.95),
    'steel': ('#c5cbd0', 0.3, 0.6), 'brass': ('#e0b04c', 0.3, 0.7), 'iron': ('#3c3f45', 0.5, 0.45), 'black': ('#25262b', 0.5), 'dark': ('#3a3b40', 0.7), 'glass': ('#cfe8ee', 0.05, 0.1, 0, 0.28), 'lamp': ('#ffe9a8', 0.4, 0, 1.0),
    'red': ('#d94a38', 0.45), 'orange': ('#ef8f34', 0.5), 'yellow': ('#f6cb45', 0.5), 'green': ('#58a05a', 0.5), 'blue': ('#4a7fb0', 0.45), 'plum': ('#7b5596', 0.5), 'pink': ('#f4a9b8', 0.7), 'mint': ('#9fd8c0', 0.7), 'smoke': ('#f1eeea', 1.0), 'smoke_b': ('#d5d0cc', 1.0),
    'skin': ('#f2c19b', 0.7), 'skin_b': ('#a9704c', 0.7), 'hair': ('#5b3a26', 0.9), 'hair_b': ('#e2b04e', 0.9), 'hair_c': ('#2c2523', 0.9), 'hair_d': ('#c8602c', 0.9), 'grey': ('#b9bcc0', 0.9), 'denim': ('#4a6a96', 0.9), 'khaki': ('#a48a5c', 0.9),
    'ant': ('#6b3a2c', 0.6), 'sal': ('#2b2a33', 0.45), 'sal_b': ('#ffc62b', 0.5), 'worm': ('#eea394', 0.7), 'mole': ('#4b4650', 0.9), 'duck': ('#ffd12e', 0.35), 'beak': ('#f28a2e', 0.5), 'hide': ('#a9b06a', 0.8), 'shell': ('#8a6a3c', 0.7), 'shell_b': ('#6f5230', 0.7),
    'hamster': ('#e0a55e', 0.9), 'pale': ('#fbf0df', 0.9), 'bone': ('#f4eedd', 0.7), 'soot': ('#4d4a50', 0.95), 'mould': ('#8fb86a', 0.95), 'parrot': ('#e0443a', 0.7),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor

# ===================================================================== the plan =====================================================================
# -y is the front. The room runs from x -3.1 to 3.6 and y -3 to 2.3; the corridor is on the left, the yard behind it.
GX0, GX1, GY0, GY1 = -4.4, 3.6, -3.0, 3.8
G0, G1, GR, FZ = 0.25, 0.5, 1.4, 1.6            # underside and top of the foundation, the top of the soil, the floor
BY, LX, TH = 2.3, -3.1, 0.16                    # the faces of the back wall and the left one, and how thick each layer is
WT, WY0 = 4.2, -2.0                             # the top of the walls, and how far the left one comes to the front
OUT = -(2 * TH + 0.006)                         # the outside of a wall, seen from its face
ZF, ZL = FZ + GAP, 1.58 + GAP                   # what stands on the floor, and in the corridor or the yard
WIN = (-1.55, -0.35, FZ + 1.02, FZ + 2.12)
DOOR = (-1.66, -0.8, FZ + 0.006, FZ + 1.75)
BACK, LEFT = R.Wall('x', BY), R.Wall('y', LX)
FLOOR, YARD, SOIL, SLAB = {}, {}, {}, {}
# the volcano: its middle, the top of the tables, the board it stands on, and how high it is
VX, VY, TT = -1.0, 0.52, ZF + 0.5
VB, VH = TT + GAP + 0.15, 2.6


def on(host, name, m, c, half, h, look, turn=0.0, **k):
    k.setdefault('gap', GAP)
    return K.thing(B, name, m, c, half, h, look, host, turn, **k)


def stand(name, m, x, y, half, h, look, turn=0.0, reg=None, **k):
    """Something on the floor, or on the ground outside (reg=YARD)."""
    return on(R.host_at(reg or FLOOR, x, y), name, m, V(x, y, ZL if reg is YARD else ZF), half, h, look, turn, **k)


def tone(p, to='skin_b'):
    """Another colour of skin for everybody on a part."""
    for o in p.children:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'skin':
            o.data.materials[0] = B.M[to]


def kid(name, coat, legs, c, turn, hair, style, arms, extra=None, host=None, h=0.64, dark=False):
    """Somebody who stands at c: extra(d) adds to them, with d(material, fn) drawn round their feet at h = 0.72."""
    k = h / 0.72

    def more(p, k_):
        if extra:
            extra(lambda m, fn, paint=False: (lambda o: decal(o) if paint else o)(deco(p, m, into(Shape(), fn, Matrix.Scale(k, 4)))))
    p = K.folk(B, name, coat, legs, c, turn, h, hair, style, arms, more)
    anchor(host, c - Z * GAP, Z)
    if dark:
        tone(p)
    return p


def sitter(host, name, m, c, turn, seat, look, coat, k=1.0, half=(0.2, 0.22), dark=False, at=None, n=(0, 0, 1), **kw):
    """Somebody on a seat of their own, as one part with the screw on the head (or at). Returns the part, deco() and the frame of the head."""
    lean, nod = kw.get('lean', 0.0), kw.get('nod', 0.0)
    up = Matrix.Translation(V(0, 0, seat)) @ Matrix.Scale(k, 4) @ Matrix.Rotation(-lean * D2R, 4, 'X')
    top = (up @ Matrix.Translation((0, 0, 0.32)) @ Matrix.Rotation(nod * D2R, 4, 'X') @ Matrix.Translation((0, 0, -0.32))) @ V(0, 0.012, 0.492)
    p, d = on(host, name, m, c, (half[0], max(half[1], abs(top.y) + 0.1)), top.z if at is None or n[2] == 0 else at[2], look, turn, at=at or tuple(top), n=n)
    H = K.human(B, p, at_(c, turn) @ Matrix.Translation(V(0, 0, seat)) @ Matrix.Scale(k, 4), coat, **kw)
    if dark:
        tone(p)
    return p, d, H


def onto(p, m, fn, fr, paint=False):
    """Something more on a part, drawn in the frame fr."""
    o = deco(p, m, into(Shape(), fn, fr))
    return decal(o) if paint else o


def words(p, m, s, fr, h, fat=0.003, depth=0.008, spacing=1.05, fit=None):
    """Lettering on a part, h high, or as much smaller as it takes to be no wider than fit."""
    q = K.letters(Shape(), s, fr, h, depth, fat, spacing, curve=2)
    if fit:
        xs = [(fr.inverted() @ v.co).x for v in q.bm.verts]
        if max(xs) - min(xs) > fit:
            q.bm.free()
            q = K.letters(Shape(), s, fr, h * fit / (max(xs) - min(xs)), depth, fat, spacing, curve=2)
    return decal(deco(p, m, q))


def chair(q, seat=0.24, w=0.13):
    """A school chair: a bent tube and two pieces of plywood."""
    q.box(V(-w, -0.13, seat - 0.035), V(w, 0.13, seat - 0.008), 0.008).box(V(-w, 0.13, seat + 0.12), V(w, 0.155, seat + 0.27), 0.008)


def chair_legs(q, seat=0.24, w=0.13):
    for s in (-1, 1):
        q.tube([V(s * w, 0.15, seat + 0.24), V(s * w, 0.14, seat - 0.02), V(s * w, 0.17, 0.0)], [0.012] * 3, seg=6)
        q.tube([V(s * w, 0.13, seat - 0.03), V(s * w, -0.12, seat - 0.03), V(s * w, -0.14, 0.0)], [0.012] * 3, seg=6)


def table_legs(q, w, d_, h):
    for s in (-1, 1):
        for e in (-1, 1):
            q.tube([V(s * (w - 0.05), e * (d_ - 0.05), h - 0.03), V(s * (w - 0.03), e * (d_ - 0.03), 0.0)], [0.016, 0.014], seg=6)
        q.tube([V(s * (w - 0.04), -d_ + 0.05, h * 0.35), V(s * (w - 0.04), d_ - 0.05, h * 0.35)], [0.01] * 2, seg=5)


# ===================================================================== the ground =====================================================================
def ground():
    SLAB.update(R.slabs(B, 'slab', (GX0, -0.45, GX1), (GY0, 0.4, GY1), G0, G1))
    lo, xm = G1 + 0.006, -0.45
    hole = lambda u0, u1: (u0, u1, 0.62, 1.29)  # noqa: E731
    for x0, x1, y0, y1, den in ((GX0, xm, GY0, -0.9, (0, hole(1.3, 3.5))), (xm, GX1, GY0, -0.9, (0, hole(0.75, 2.95))), (GX0, -2.3, -0.9, 0.9, None), (2.3, GX1, -0.9, 0.9, (1, hole(0.28, 1.52))),
                                (GX0, xm, 0.9, GY1, (2, hole(0.6, 2.8))), (xm, GX1, 0.9, GY1, (2, hole(1.1, 3.3)))):
        a, b = x0 + 0.004 * (x0 > GX0), x1 - 0.004 * (x1 < GX1)
        c, d = y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < GY1)
        f = Fine()
        if den:
            K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], den[0], lo, GR, *den[1], 0.86, step=0.045, even=True)
        else:
            bx(a, b, c, d, lo, GR, 0.3, f)
        p = part('soil', 'soil', f)
        SOIL[x0, x1, y0, y1] = p
        for xo, s in ((GX0, -1), (GX1, 1)):
            if xo in (x0, x1):
                sd = den and den[0] == 1
                K.soil_face(B, p, V(xo, c if s > 0 else d, 0), Y * s, d - c, X * s, lo, GR, RND, skip=(lambda u, z: 0.15 < u < 1.65) if sd else None, stones=('rock',))
                ym = (c + d) / 2
                for off, mc in ((0.8 if sd else 0.55 if d - c > 2 else 0.35, 0), (-0.8 if sd else -0.55 if d - c > 2 else -0.35, 0.2)):
                    if not sd:
                        scr(p, V(xo, ym + off, 0.95), X * s, not mc, mc)
        for yo, s in ((GY0, -1), (GY1, 1)):
            if yo in (y0, y1):
                u0, u1 = den[1][:2]
                o = V(a if s < 0 else b, yo, 0)
                K.soil_face(B, p, o, X * -s, b - a, Y * s, lo, GR, RND, skip=lambda u, z: u0 - 0.15 < u < u1 + 0.15, stones=('rock',))
                scr(p, o + X * -s * (u0 - 0.3 if u0 > 0.7 else 0.3) + Z * 0.95, Y * s, min_cx=0.1)
                scr(p, o + X * -s * (u1 + 0.32) + Z * 0.95, Y * s, min_cx=0.3)
        if x1 - x0 > 2.5:
            for k in (0.25, 0.75):
                anchor(R.host_at(SLAB, x0 + (x1 - x0) * k, (y0 + y1) / 2), V(x0 + (x1 - x0) * k, (y0 + y1) / 2, G1), Z)
    # ----- the floor: linoleum in big squares
    fx0, fy1 = LX - 2 * TH - 0.012, BY + 2 * TH + 0.012
    for y0, y1, xs in ((GY0, -1.0, (fx0, -1.2, 1.3, GX1)), (-1.0, 0.95, (fx0, -1.1, 1.1, GX1)), (0.95, fy1, (fx0, -1.72, 1.55, GX1))):
        for x0, x1 in zip(xs, xs[1:]):
            a, b = x0 + 0.004 * (x0 > fx0), x1 - 0.004 * (x1 < GX1)
            c, d = y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < fy1)
            t = part('floor', 'lino', bx(a, b, c, d, GR + 0.006, FZ, 0.25), bev=0.008)
            FLOOR[x0, x1, y0, y1] = t
            w, q = 0.5, Shape()
            for i in range(-9, 9):
                for j in range(-7, 7):
                    if (i + j) % 2 == 0:
                        r = (max(a + 0.01, i * w), min(b - 0.01, i * w + w), max(c + 0.01, j * w), min(d - 0.01, j * w + w))
                        if r[1] - r[0] > 0.02 and r[3] - r[2] > 0.02:
                            K.skin(q, lambda u, v: (V(u, v, FZ), Z), r[:2], r[2:], (2, 2), 0.0025)
            decal(deco(t, 'lino_b', q))
            if y0 == GY0:
                for u, mc in ((0.3, 0), (0.72, 0.12)):
                    scr(t, V(a + (b - a) * u, GY0, 1.5), -Y, not mc, mc)
            if x1 == GX1:
                scr(t, V(GX1, (c + d) / 2 + 0.3, 1.5), X, True)
                scr(t, V(GX1, (c + d) / 2 - 0.4, 1.5), X, min_cx=0.2)
    for x, y in ((-3.0, -1.7), (-1.9, -1.9), (0.4, -1.9), (2.6, -1.9), (-3.05, 0.3), (2.9, 0.3), (-3.0, 1.9), (-1.4, 1.9), (0.6, 1.9), (2.7, 1.7)):
        anchor(R.host_at(SOIL, x, y), V(x, y, GR), Z)
    # ----- the corridor, in tiles, and the yard, in paving stones
    px1, ly0 = fx0 - 0.006, fy1 + 0.006
    spans = [(GX0, px1, a, b, 'l') for a, b in ((GY0, -1.75), (-1.75, 0.65), (0.65, ly0))] + [(a, b, ly0, GY1, 'b') for a, b in ((GX0, -1.9), (-1.9, 0.4), (0.4, GX1))]
    for x0, x1, y0, y1, side in spans:
        a, b = x0 + 0.004 * (side == 'b' and x0 > GX0), x1 - 0.004 * (side == 'b' and x1 < GX1)
        c, d = y0 + 0.004 * (y0 > GY0 and side == 'l'), y1 - 0.004 * (side == 'l')
        p = part('corridor' if side == 'l' else 'yard', 'cream' if side == 'l' else 'paving', bx(a, b, c, d, GR + 0.006, 1.58, 0.35), bev=0.01)
        YARD[x0, x1 + 0.01 * (side == 'l'), y0 - 0.01 * (side == 'b'), y1] = p
        n = 0.245 if side == 'l' else 0.31
        decal(deco(p, 'dark' if side == 'b' else 'paving', K.joints(Shape(), a, b, c, d, 1.58, n, n, 0.006)))
        nx, ny = max(1, round((b - a) / n)), max(1, round((d - c) / n))
        w, h, t2 = (b - a) / nx, (d - c) / ny, Shape()
        for i in range(nx):
            for j in range(ny):
                if (side == 'l' and (i + j) % 2 == 0) or (side == 'b' and RND.random() < 0.3):
                    R.quad(t2, [V(a + w * (i + e) + s, c + h * (j + f) + r, 1.5815) for e, f, s, r in ((0, 0, 0.008, 0.008), (1, 0, -0.008, 0.008), (1, 1, -0.008, -0.008), (0, 1, 0.008, -0.008))], Z)
        decal(deco(p, 'hall_b' if side == 'l' else 'paving_b', t2))
        if side == 'l':
            ym = (c + d) / 2
            scr(p, V(GX0, ym + 0.45, 1.49), -X, True)
            scr(p, V(GX0, ym - 0.4, 1.49), -X, min_cx=0.2)
            if y0 == GY0:
                scr(p, V((GX0 + px1) / 2, GY0, 1.49), -Y, min_cx=0.1)
        else:
            for u, mc in ((0.27, 0), (0.75, 0.15)):
                scr(p, V(a + (b - a) * u, GY1, 1.49), Y, not mc, mc)
            if x1 == GX1:
                scr(p, V(GX1, 3.2, 1.49), X, min_cx=0.25)
    for x, y in ((-3.9, -2.2), (-3.9, 0.0), (-3.9, 3.2), (-0.8, 3.2), (2.4, 3.2)):
        anchor(R.host_at(SOIL, x, y), V(x, y, GR), Z)


# ===================================================================== the house =====================================================================
def walls():
    z0 = FZ + 0.006
    P, F = {}, {}
    spans = {'a': (BACK, LX + 0.006, -1.754, None), 'b': (BACK, -1.75, 0.546, WIN), 'c': (BACK, 0.55, GX1, None), 'd': (LEFT, WY0, -0.404, DOOR), 'e': (LEFT, -0.4, BY + TH, None)}
    for nm, (w, u0, u1, hole) in spans.items():
        P[nm] = p = w.slab(B, 'wall', 'wall', u0, u1, -TH, 0, z0, WT, hole)
        v0, v1 = max(u0, (LX if w is BACK else WY0)) + 0.014, min(u1, GX1 if w is BACK else BY) - 0.008
        w.stripes(B, p, 'wall_b', v0, v1, z0 + 0.16, FZ + 0.98, 0.156, 0.165, hole)       # tongue and groove up to a rail
        q = Shape()
        for a, b in ([(v0, hole[0] - 0.09), (hole[1] + 0.09, v1)] if hole is DOOR else [(v0, v1)]):
            w.box(q, a, b, -0.01, 0.028, FZ + 0.01, FZ + 0.16, 0.006)
            if hole is not WIN:
                w.box(q, a, b, -0.01, 0.035, FZ + 0.98, FZ + 1.03, 0.006)
        if hole is WIN:
            for a, b in ((v0, hole[0] - 0.08), (hole[1] + 0.08, v1)):
                w.box(q, a, b, -0.01, 0.035, FZ + 0.98, FZ + 1.03, 0.006)
        w.box(q, v0, v1, -0.01, 0.03, WT - 0.07, WT, 0.008)
        deco(p, 'trim', q)
    # ----- outside: bricks to the yard, plaster and tiles to the corridor
    d0, d1 = OUT, -TH - 0.006
    for nm, w, u0, u1, hole in (('a', BACK, LX - TH, -1.95 - 0.004, None), ('b', BACK, -1.95, 0.85, WIN), ('c', BACK, 0.854, GX1, None), ('d', LEFT, WY0, -0.104, DOOR), ('e', LEFT, -0.1, BY - OUT, None)):
        F[nm] = p = w.slab(B, 'outer_wall', 'brick' if w is BACK else 'hall', u0, u1, d0, d1, z0, WT, hole)
        sk = (lambda u, z, u0=u0, h=hole: h[0] - 0.04 < u + u0 < h[1] + 0.04 and h[2] - 0.04 < z < h[3] + 0.04) if hole else None
        if w is BACK:
            R.masonry(B, p, w.at(u0, OUT, 0), w.ex, u1 - u0, -w.n, z0, WT, 0.26, 0.1, ('brick_b', 'brick_c'), 'mortar', 0.35, sk, 0.01, ord(nm))
        else:
            q, t = Shape(), Shape()
            for a, b in ([(u0, hole[0] - 0.09), (hole[1] + 0.09, u1)] if hole else [(u0, u1)]):
                n = max(1, round((b - a) / 0.25))
                for i in range(n):
                    for j in range(3):
                        o = [w.at(a + (b - a) * (i + e) / n + s, OUT - 0.002, z0 + 0.24 * (j + f) + r) for e, f, s, r in ((0, 0, 0.007, 0.007), (1, 0, -0.007, 0.007), (1, 1, -0.007, -0.007), (0, 1, 0.007, -0.007))]
                        R.quad(q if (i + j) % 2 else t, o, -w.n)
            decal(deco(p, 'hall_b', q))
            decal(deco(p, 'cream', t))
    for nm, u, z, mc in (('a', -2.9, 2.2, 0), ('a', -2.35, 3.85, 0.2), ('b', -1.75, 3.9, 0), ('b', 0.2, 2.2, 0.2), ('b', -0.1, 3.95, 0.1), ('c', 3.38, 3.1, 0), ('c', 1.1, 2.3, 0.1), ('d', -1.85, 2.9, 0), ('d', -1.65, 3.72, 0), ('d', -0.35, 3.8, 0.1), ('e', 2.35, 2.3, 0), ('e', 0.7, 3.9, 0.1), ('e', 2.3, 3.9, 0.2)):
        w = BACK if nm in 'abc' else LEFT
        scr(F[nm], w.at(u, OUT, z), -w.n, not mc, mc)
    for nm, u, z in (('a', -2.4, 2.4), ('a', -2.8, 3.5), ('b', -1.62, 2.3), ('b', 0.2, 2.5), ('c', 1.6, 3.6), ('c', 2.9, 2.4), ('d', -1.2, 3.65), ('d', -0.6, 2.4), ('e', 0.62, 2.4), ('e', 1.9, 3.4)):
        w = BACK if nm in 'abc' else LEFT
        anchor(P[nm], w.at(u, -TH, z), -w.n, 0 if z < 2.6 else 0.15)
    # ----- a ledge along the top
    z1 = WT + 0.006
    caps = {}
    for nm, a, b, c, d in (('a', LX + 0.085, 0.2 - 0.004, BY - 0.07, 2.71), ('b', 0.2, GX1 + 0.05, BY - 0.07, 2.71), ('c', LX - 0.42, LX + 0.081, WY0 - 0.06, 2.71)):
        caps[nm] = p = part('ledge', 'trim', Fine().box(V(a, c, z1), V(b, d, z1 + 0.16), 0, step=0.4), bev=0.02)
        for t, mc in ((0.5 if nm == 'a' else 0.1, 0), (0.93, 0.1)):
            scr(p, V(a + (b - a) * t, (c + d) / 2, z1 + 0.16) if nm != 'c' else V((a + b) / 2, c + (d - c) * t, z1 + 0.16), Z, not mc, mc)
    for nm, x in (('b', -0.5), ('a', -2.3), ('c', 2.4)):
        anchor(P[nm], V(x, BY + 0.095, WT), Z)
    for nm, y in (('d', -1.1), ('e', 1.4)):
        anchor(P[nm], V(LX - 0.09, y, WT), Z)
    # ----- the window, open, and the door frame
    R.window(B, BACK, WIN, 2 * TH + 0.006, 'trim', cols=2, rows=1, sash=0.8)
    R.casing(B, P['b'], BACK, WIN, 'trim', 0, 0.08, 'trim')
    R.casing(B, F['b'], BACK, WIN, 'trim', OUT, 0.08, 'paving', side=-1)
    R.casing(B, P['d'], LEFT, DOOR, 'trim', 0)
    R.casing(B, F['d'], LEFT, DOOR, 'trim', OUT, side=-1)
    return P, F, caps


# ===================================================================== the volcano =====================================================================
PROFILE = K.Curve([(0.0, 1.64), (0.25, 1.47), (0.6, 1.27), (1.05, 1.06), (1.6, 0.86), (2.2, 0.67), (2.6, 0.57)])


def slope(a, z, d=0.0):
    """The volcano's outside at an angle (radians) and a height above the board, d further out: point and normal. Its ribs are creases."""
    def pt(a, z):
        t = min(1.0, max(0.0, z / VH))
        r = PROFILE(z)[0] * (1 + (1 - t) * (0.045 * math.sin(5 * a + 0.8) + 0.02 * math.sin(11 * a + 2.0)) + 0.012 * math.sin(7 * a + 6 * z))
        return V(VX + math.cos(a) * r, VY + math.sin(a) * r * (0.86 + 0.14 * t), VB + z)
    p, e = pt(a, z), 0.01
    n = (pt(a + e, z) - pt(a - e, z)).cross(pt(a, z + e) - pt(a, z - e)).normalized()
    return p + n * d, n


def headlines(p, a0, a1, z0, z1, n, rng, avoid=()):
    """Where the paint didn't reach: pieces of newspaper, with a headline and lines of print, and strips of tape."""
    pa, ik, tp = Shape(), Shape(), Shape()
    done = []
    for _ in range(400):
        if len(done) >= n:
            break
        a, z = rng.uniform(a0 + 0.12, a1 - 0.12), rng.uniform(z0 + 0.18, z1 - 0.14)
        o, nr = slope(a, z)
        if any((o - q).length < 0.36 for q in done) or any((o - q).length < 0.3 for q in avoid):
            continue
        done.append(o)
        up = (Z - nr * nr.z).normalized()
        ex = up.cross(nr)
        t = rng.uniform(-0.6, 0.6)
        u, v = ex * math.cos(t) + up * math.sin(t), up * math.cos(t) - ex * math.sin(t)
        w, h = rng.uniform(0.11, 0.17), rng.uniform(0.07, 0.11)

        def at(x, y, lift):
            q = o + u * x + v * y
            aa, zz = math.atan2((q.y - VY) / 0.9, q.x - VX), q.z - VB
            s, m = slope(aa, zz)
            return q + m * ((s - q).dot(m) + lift)
        tape = len(done) % 4 == 3

        def grid(sh, x0, x1, y0, y1, nx, ny, lift):
            for i in range(nx):
                for j in range(ny):
                    c = [at(x0 + (x1 - x0) * (i + e) / nx, y0 + (y1 - y0) * (j + f) / ny, lift) for e, f in ((0, 0), (1, 0), (1, 1), (0, 1))]
                    R.quad(sh, c, nr)
        if tape:
            grid(tp, -w * 1.3, w * 1.3, -0.03, 0.03, 4, 1, 0.006)
            continue
        grid(pa, -w, w, -h, h, 4, 3, 0.006)
        grid(ik, -w * 0.8, w * rng.uniform(0.1, 0.8), h * 0.42, h * 0.75, 3, 1, 0.0085)
        for k in range(3):
            y = h * (0.12 - 0.3 * k)
            grid(ik, -w * 0.8, -w * 0.08, y - 0.006, y + 0.006, 2, 1, 0.0085)
            grid(ik, w * 0.08, w * (0.8 if k < 2 else 0.5), y - 0.006, y + 0.006, 2, 1, 0.0085)
    R.paint(B, p, {'paper': pa, 'ink': ik, 'tape': tp})


STREAMS = ((-1.25, 0.21, 0.0), (-2.55, 0.17, 1.42), (0.12, 0.17, 1.42), (1.62, 0.2, 1.42))     # angle, half its width, where it ends


def volcano():
    rng = random.Random(11)
    zm = 1.42                                                        # where the upper panels begin
    M = {}
    # ----- the tables
    tabs = {}
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        x0, x1 = sorted((VX + sx * 0.004, VX + sx * 1.776))
        y0, y1 = sorted((VY + sy * 0.004, VY + sy * 1.468))
        f = Fine()
        f.box(V(x0, y0, TT - 0.06), V(x1, y1, TT), 0, step=0.35)
        for a in (x0 + 0.09, x1 - 0.09):
            for b in (y0 + 0.09, y1 - 0.09):
                f.box(V(a - 0.025, b - 0.025, ZF), V(a + 0.025, b + 0.025, TT - 0.05), 0, solid=False)
        t = part('table', 'oak', f, bev=0.01)
        q = Shape().box(V(x0 + 0.06, y0 + 0.06, TT - 0.12), V(x1 - 0.06, y1 - 0.06, TT - 0.055), 0.006)
        deco(t, 'steel', q)
        tabs[sx, sy] = t
        for b, mc in ((0.95, 0), (0.33, 0.2)):
            scr(t, V(x0 if sx < 0 else x1, VY + sy * b, TT - 0.03), X * sx, not mc, mc)
    for x, y in ((-0.25, 0.35), (-0.25, -0.3), (-2.15, 1.5), (-1.95, 0.4)):    # in the floor, out of reach until the tables are gone
        scr(R.host_at(FLOOR, x, y), V(x, y, FZ), Z)
    # ----- the board, in two halves, painted as a landscape
    bw, bd = 1.78, 1.47
    boards = {}
    for s in (-1, 1):
        x0, x1 = sorted((VX + s * 0.003, VX + s * bw))
        p = boards[s] = part('board', 'card', bx(x0, x1, VY - bd, VY + bd, TT + GAP, VB, 0.2), bev=0.01)
        q = Shape()
        K.skin(q, lambda u, v: (V(u, v, VB), Z), (x0 + 0.02, x1 - 0.02), (VY - bd + 0.02, VY + bd - 0.02), (8, 14), 0.003)
        decal(deco(p, 'grass', q))
        for y in (-0.6, 0.6):
            anchor(tabs[s, 1 if y > 0 else -1], V(VX + s * 0.75, VY + y, TT), Z)
        scr(p, V(VX + s * 1.62, VY - bd, TT + GAP + 0.075), -Y, min_cx=0.1)
    # ----- the panels: seven below, five above
    def panel(nm, a0, a1, z0, z1, n, spots, anchors, news):
        g = 0.006
        f = Fine()
        K.shell(f, lambda a, z: slope(a, z)[0], lambda a, z: slope(a, z, -0.12)[0], (a0 + g, a1 - g), (z0, z1), n, (max(4, n[0] // 2), max(3, n[1] // 2)))
        p = part(nm, 'mount', f)
        pts = []
        for a, z, force in spots + anchors:
            o, nr = slope(a, z)
            pts.append(o)
            scr(p, o, nr, force)
        q = Shape()                                                  # brush strokes
        for _ in range(9):
            a, z = rng.uniform(a0 + 0.1, a1 - 0.16), rng.uniform(z0 + 0.12, z1 - 0.3)
            K.skin(q, slope, (a, a + rng.uniform(0.05, 0.09)), (z, z + rng.uniform(0.16, 0.3)), (1, 3), 0.004)
        decal(deco(p, 'mount_b', q))
        if z0 < 0.1:                                                 # grass painted up from the foot, with a ragged edge
            q, m = Shape(), 22
            top = lambda a: 0.2 + 0.07 * math.sin(6 * a) + 0.05 * math.sin(17 * a + 1) + 0.04 * math.sin(31 * a)  # noqa: E731
            for k in range(m):
                u, v = a0 + g + (a1 - a0 - 2 * g) * k / m, a0 + g + (a1 - a0 - 2 * g) * (k + 1) / m
                for h0, h1 in ((0.0, 0.5), (0.5, 1.0)):
                    c = [slope(a, max(0.002, top(a) * t), 0.0045)[0] for a, t in ((u, h0), (v, h0), (v, h1), (u, h1))]
                    R.quad(q, c, slope((u + v) / 2, 0.1)[1])
            decal(deco(p, 'grass', q))
        headlines(p, a0, a1, z0 + (0.2 if z0 < 0.1 else 0), z1, news, rng, pts)
        # inside: chicken wire
        q = Shape()
        for k in range(1, 7):
            a = a0 + (a1 - a0) * k / 7
            K.skin(q, lambda u, z: (slope(u, z, -0.12)[0], -slope(u, z)[1]), (a - 0.007, a + 0.007), (z0 + 0.02, z1 - 0.02), (1, 5), 0.004)
        for k in range(1, 6):
            z = z0 + (z1 - z0) * k / 6
            K.skin(q, lambda u, w: (slope(u, w, -0.12)[0], -slope(u, w)[1]), (a0 + 0.02, a1 - 0.02), (z - 0.008, z + 0.008), (6, 1), 0.004)
        decal(deco(p, 'wire', q))
        return p
    w = 2 * PI / 7
    for k in range(7):
        a0 = -1.25 - w / 2 + k * w
        am = a0 + w / 2
        main = k == 0
        M['l', k] = panel('volcano_foot', a0, a0 + w, 0.004, zm - 0.006, (12, 10), {0: [(am - 0.37, 0.95, False), (am + 0.36, 0.4, False)], 3: [(am - 0.36, 0.3, True), (am - 0.34, 0.98, False)], 5: [(am - 0.27, 0.2, True), (am + 0.27, 0.2, False)]}.get(k, [(am + 0.02, 0.5, True), (am, 1.12, False)]),
                          [(am, 0.62, True)] if main else [], 2 if main else 5)
    w, put = 2 * PI / 5, [(a, 2.02) for a, h, e in STREAMS]
    for k in range(5):
        a0 = -1.25 - w / 2 + k * w
        am = a0 + w / 2
        hid = [(a, 2.02, True) for a, h, e in STREAMS if a0 < (a - a0) % (2 * PI) + a0 < a0 + w and abs((a - am + PI) % (2 * PI) - PI) < 0.5]
        far = lambda a, z: min((slope(a, z)[0] - slope(b, z)[0]).length for b, h, e in STREAMS)  # noqa: E731
        spots = [(am + 0.09 * i, z) for i in range(-6, 7) for z in (1.72, 1.85, 2.0, 2.12, 2.25)]
        for _ in range(2):                                          # clear of the lava and of each other
            put.append(max(spots, key=lambda q: min(far(*q), 0.4) + min([0.58] + [(slope(*q)[0] - slope(*o)[0]).length for o in put])))
        s0, s1 = put[-2:]
        p = M['u', k] = panel('volcano_top', a0, a0 + w, zm, VH, (12, 9), [(*s0, True), (*s1, False)], hid, 3)
        o = slope(am, VH - 0.001, -0.06)[0]
        anchor(p, V(o.x, o.y, VB + VH), Z)
    # ----- lava down the slope, thick as porridge
    def stream(nm, a, h, z0, z1, spots, seed):
        def edge(t):
            w = h * (1.0 + 0.2 * math.sin(5 * t + seed)) * (0.72 + 0.28 * (1 - t))
            return w * (0.35 + 0.65 * math.sqrt(max(0.0, 1 - (1 - min(1.0, t / 0.22)) ** 2))) if z0 > 1.5 else w * (1 + 0.6 * (1 - t) ** 3 * (z0 < 0.1))

        def at(u, z, d):
            t = (z - z0) / (z1 - z0)
            aa = a + u * edge(t) + 0.05 * math.sin(4 * z + seed)
            return slope(aa, max(z, 0.03), d)[0]
        f = Fine()
        fat = lambda u: 0.165 if abs(u) < 0.62 else 0.165 - 0.105 * ((abs(u) - 0.62) / 0.38) ** 1.6  # noqa: E731
        wide = lambda u, z, d: slope(a + u * max(0.19 / PROFILE(z)[0], h * 0.9), max(z, 0.03), d)[0]  # noqa: E731
        K.shell(f.px, lambda u, z: wide(u, z, 0.165), lambda u, z: wide(u, z, -0.02), (-1, 1), (z0, z1), (4, 6))
        f.look(lambda q: K.shell(q, lambda u, z: at(u, z, fat(u)), lambda u, z: at(u, z, 0.008), (-1, 1), (z0, z1), (10, 12)))
        p = part(nm, 'lava', f)
        q = Shape()
        K.shell(q, lambda u, z: at(u, z, fat(u) + 0.012), lambda u, z: at(u, z, fat(u) - 0.02), (-0.3, 0.22), (z0 + 0.12, z1 - 0.02), (3, 9))
        deco(p, 'lava_b', q)
        q = Shape()
        r = random.Random(seed)
        for _ in range(7):
            u, z = r.choice((-0.62, 0.6, -0.5, 0.5)), r.uniform(z0 + 0.1, z1 - 0.1)
            o = at(u, z, fat(u))
            q.blob(o, (r.uniform(0.04, 0.07),) * 2 + (0.05,), seg=9, rings=5)
        deco(p, 'crust', q)
        for u, z, force in spots:
            t = (z - z0) / (z1 - z0)
            aa = a + u * edge(t) + 0.05 * math.sin(4 * z + seed)
            scr(p, at(u, z, fat(u)), slope(aa, z)[1], force)
        return p
    stream('lava_stream', *STREAMS[0][:2], 0.02, zm - 0.006, ((0, 1.1, True), (0, 0.42, False)), 3)
    stream('lava_stream', *STREAMS[0][:2], zm, VH - 0.02, ((0, 1.7, True),), 3)
    for i, (a, h, e) in enumerate(STREAMS[1:]):
        stream('lava_stream', a, h, 1.62, VH - 0.02, ((0, 1.8 + 0.05 * i, True),), 5 + i)
    # ----- the rim, the fountain and the smoke
    zt = VB + VH + 0.007
    f = Fine()
    f.px.bm.verts.ensure_lookup_table()
    K.hoop(f.px, [(0.27, 0.0), (0.82, 0.0), (0.74, 0.2), (0.36, 0.2)], V(VX, VY, zt), seg=20)
    f.look(lambda q: K.hoop(q, [(0.27, 0.0), (0.66, 0.0), (0.8, 0.03), (0.82, 0.1), (0.72, 0.19), (0.55, 0.22), (0.4, 0.2), (0.34, 0.1)], V(VX, VY, zt), seg=30))
    rim = part('crater', 'mount', f)
    for v in rim.data.vertices:                                       # crumpled, like everything that dries on a radiator
        a = math.atan2(v.co.y - VY, v.co.x - VX)
        if v.co.z > zt + 0.05:
            v.co.z += 0.022 * math.sin(7 * a) + 0.016 * math.sin(12 * a + 1)
    for a in (-1.88, 0.63):
        scr(rim, V(VX + 0.785 * math.cos(a), VY + 0.785 * math.sin(a), zt + 0.11), V(math.cos(a), math.sin(a), 0.35), a < 0)
    zf = zt + 0.25
    f = Fine()
    f.px.cyl(V(VX, VY, zt + 0.314), 0.62, 0.216, seg=16).cyl(V(VX, VY, zf + 0.37), 0.24, 0.52, seg=12)

    def boil(q):
        q.lathe([(0.55, 0.0), (0.62, 0.05), (0.6, 0.12), (0.42, 0.19), (0.3, 0.26), (0.22, 0.42), (0.2, 0.62)], V(VX, VY, zf), seg=26)
        for k in range(9):
            a = k * 0.7 + 0.2
            q.blob(V(VX + 0.5 * math.cos(a), VY + 0.5 * math.sin(a), zf + 0.12), (0.1 + 0.03 * (k % 3),) * 2 + (0.08,), seg=10, rings=6)
    f.look(boil)
    top = part('fountain', 'lava', f)
    q, q2 = Shape(), Shape()
    for k in range(11):                                               # it squirts
        a = k * 2 * PI / 11 + 0.2
        r1, hh = 0.55 + 0.32 * ((k * 5) % 7) / 6, 0.42 + 0.3 * ((k * 3) % 5) / 4
        e = V(math.cos(a), math.sin(a), 0)
        pts = [V(VX, VY, zf + 0.12) + e * (0.12 + r1 * t) + Z * (hh * 4 * t * (1 - t * 0.92)) for t in (0, 0.25, 0.5, 0.75, 0.95)]
        (q if k % 2 else q2).tube(*K.flowing(pts, [0.07, 0.05, 0.04, 0.035, 0.03], 2), seg=6)
        (q if k % 2 else q2).blob(pts[-1] - Z * 0.02, (0.06, 0.06, 0.075), seg=9, rings=6)
        for t in (0.35, 0.65):
            q2.blob(V(VX, VY, zf + 0.3) + e * (0.2 + r1 * t * 1.35) + Z * (hh * 1.2 * (1.2 - t)), (0.035,) * 3, seg=6, rings=4)
    deco(top, 'lava', q)
    deco(top, 'lava_b', q2)
    for a in (-0.6, 2.4):
        anchor(rim, V(VX + 0.44 * math.cos(a), VY + 0.44 * math.sin(a), zt + 0.2), Z)
    z, x, y = zf + 0.637, VX, VY
    under = top
    anchor(top, V(VX, VY, zf + 0.63), Z)
    lost = (('pencil', 'yellow'), ('ruler', 'oak'), ('shoe', 'red'))
    for k, (r, h, dx, dy) in enumerate(((0.6, 0.62, 0.05, 0.0), (0.72, 0.68, 0.24, 0.04), (0.56, 0.55, 0.24, 0.05))):
        x, y = x + dx, y + dy
        f = Fine()
        f.px.cyl(V(x, y, z + h / 2), r * 0.72, h, seg=14)
        rg = random.Random(20 + k)
        balls = [(V(x, y, z + h * 0.5), (r * 0.72, r * 0.68, h * 0.52))]
        for i in range(7):
            a = i * 0.9 + k
            balls.append((V(x + r * 0.6 * math.cos(a), y + r * 0.55 * math.sin(a), z + h * rg.uniform(0.34, 0.66)), (r * rg.uniform(0.34, 0.48),) * 2 + (h * rg.uniform(0.34, 0.42),)))
        f.look(lambda q: K.blend(q, balls, 0.085))
        p = part('smoke', ('smoke_b', 'smoke', 'smoke')[k], f)
        rng2 = random.Random(5 + k)
        for i in range((3, 4, 2)[k]):                                  # what flew along
            a = -1.1 + (i - 1.2) * 1.05
            o = V(x + r * 0.92 * math.cos(a), y + r * 0.88 * math.sin(a), z + h * rng2.uniform(0.35, 0.7))
            t = V(math.cos(a), math.sin(a), rng2.uniform(-0.4, 0.8)).normalized()
            kind = (i + k) % 4
            if kind == 0:
                deco(p, 'yellow', Shape().cyl(o, 0.024, 0.3, axis=t, seg=6))
                deco(p, 'card', Shape().cyl(o + t * 0.185, 0.024, 0.07, axis=t, r2=0.004, seg=6))
                deco(p, 'pink', Shape().cyl(o - t * 0.16, 0.026, 0.04, axis=t, seg=6))
            elif kind == 1:
                s = t.orthogonal().normalized()
                fr = K.frame(o, t, s, t.cross(s))
                deco(p, 'oak', Shape().box(V(-0.2, -0.035, -0.008), V(0.2, 0.035, 0.008), 0.003, fr))
                deco(p, 'ink', Shape().box(V(-0.18 + 0.0, 0.015, 0.0075), V(0.18, 0.033, 0.0095), 0, fr))
            elif kind == 2:
                fr = at_(o, a / D2R + 90)
                onto(p, 'red', lambda q: K.blend(q, [(V(0, 0, 0), (0.055, 0.13, 0.05)), (V(0, 0.07, 0.05), (0.05, 0.06, 0.06))], 0.03), fr)
                onto(p, 'white', lambda q: q.box(V(-0.055, -0.13, -0.05), V(0.055, 0.12, -0.025), 0.01), fr)
            else:
                fr = at_(o, 40)
                onto(p, 'white', lambda q: q.box(V(-0.12, -0.09, -0.01), V(0.12, 0.09, 0.01), 0.004, Matrix.Rotation(0.5, 4, 'X')), fr)
                onto(p, 'red', lambda q: q.box(V(-0.1, -0.07, 0.01), V(0.02, -0.02, 0.013), 0, Matrix.Rotation(0.5, 4, 'X')), fr)
        a = (-0.9, -0.5, -1.0)[k]
        scr(p, V(x + r * 0.72 * math.cos(a), y + r * 0.72 * math.sin(a), z + h * 0.5), V(math.cos(a), math.sin(a), 0), True)
        if k:
            anchor(under, V(x - dx * 0.5, y, z - GAP), Z)
        under = p
        z += h + GAP
    # a pigeon who was only passing
    p, d = on(under, 'pigeon', 'soot', V(x, y, z), (0.17, 0.17), 0.36, lambda q: K.blend(q, [(V(0, 0.03, 0.13), (0.1, 0.15, 0.1)), (V(0, -0.1, 0.22), (0.06, 0.06, 0.08)), (V(0, -0.12, 0.31), (0.06, 0.06, 0.055)), (V(0, 0.2, 0.14), (0.05, 0.1, 0.03))], 0.032), turn=28)
    d('white', lambda q: [q.blob(V(s * 0.045, -0.155, 0.325), (0.026,) * 3, seg=8, rings=6) for s in (-1, 1)])
    d('black', lambda q: [q.blob(V(s * 0.052, -0.178, 0.325), (0.01,) * 3, seg=6, rings=4) for s in (-1, 1)])
    d('beak', lambda q: q.cyl(V(0, -0.2, 0.3), 0.016, 0.06, axis=-Y, r2=0.003, seg=6) and [q.tube([V(s * 0.04, 0.0, 0.05), V(s * 0.04, -0.01, 0.0), V(s * 0.04, -0.06, 0.0)], [0.009] * 3, seg=5) for s in (-1, 1)])
    return tabs, boards


# ===================================================================== in the volcano =====================================================================
def salamander(d, arms=((-0.17, -0.1, 0.26), (0.17, -0.1, 0.26)), fr=None, legs=True, tail=1, eyes='open', turn=0.0, nod=0.0):
    """A fire salamander on its hind legs, 0.5 high, looking to -y: black with yellow spots, as they are. Returns the frame of its head."""
    fr = fr or Matrix.Identity(4)
    H = fr @ Matrix.Translation(V(0, -0.02, 0.41)) @ Matrix.Rotation(turn * D2R, 4, 'Z') @ Matrix.Rotation(nod * D2R, 4, 'X')
    I = lambda fn, f=fr: (lambda q: into(q, fn, f))  # noqa: E731

    def body(q):
        K.blend(q, [(V(0, 0.02, 0.16), (0.095, 0.085, 0.15)), (V(0, 0, 0.29), (0.075, 0.065, 0.08))], 0.036)
        for s, a in zip((-1, 1), arms):
            q.tube([V(s * 0.065, 0, 0.31), V(s * 0.09, 0, 0.27).lerp(V(*a), 0.45), V(*a)], [0.03, 0.026, 0.022], seg=6).blob(V(*a), (0.03,) * 3, seg=7, rings=4)
        if legs:
            for s in (-1, 1):
                q.tube([V(s * 0.06, 0, 0.1), V(s * 0.075, -0.02, 0.02)], [0.045, 0.035], seg=7).blob(V(s * 0.08, -0.06, 0.018), (0.045, 0.065, 0.02), seg=8, rings=4)
        if tail:
            q.tube(*K.flowing([V(0, 0.07, 0.08), V(0.04 * tail, 0.17, 0.05), V(0.14 * tail, 0.2, 0.06), V(0.2 * tail, 0.15, 0.12)], [0.05, 0.04, 0.026, 0.008], 3), seg=7)
    d('sal', I(body))
    d('sal', I(lambda q: K.blend(q, [(V(0, 0, 0.0), (0.1, 0.085, 0.07)), (V(0, -0.06, -0.015), (0.085, 0.06, 0.045))], 0.032), H))
    d('sal_b', I(lambda q: [q.blob(V(*c), r, seg=8, rings=5) for c, r in (((-0.055, 0.0, 0.055), (0.035, 0.04, 0.025)), ((0.055, 0.0, 0.055), (0.035, 0.04, 0.025)), ((0.0, 0.07, 0.02), (0.035, 0.02, 0.03)))], H))
    d('sal_b', I(lambda q: [q.blob(V(*c), r, seg=8, rings=5) for c, r in (((-0.05, -0.052, 0.27), (0.03, 0.02, 0.04)), ((0.045, -0.07, 0.17), (0.035, 0.02, 0.045)), ((-0.05, -0.075, 0.1), (0.03, 0.02, 0.035)), ((0.085, 0.03, 0.2), (0.016, 0.035, 0.04)), ((-0.085, 0.03, 0.2), (0.016, 0.035, 0.045)), ((0.0, 0.1, 0.2), (0.04, 0.016, 0.06)), ((0.04, 0.075, 0.31), (0.03, 0.02, 0.03)))]))
    if eyes == 'open':
        d('white', I(lambda q: [q.blob(V(s * 0.055, -0.06, 0.045), (0.027,) * 3, seg=9, rings=6) for s in (-1, 1)], H))
        d('black', I(lambda q: [q.blob(V(s * 0.06, -0.083, 0.048), (0.012,) * 3, seg=6, rings=4) for s in (-1, 1)], H))
    else:
        d('sal_b', I(lambda q: [q.tube([V(s * 0.03, -0.088, 0.03), V(s * 0.05, -0.092, 0.02), V(s * 0.07, -0.075, 0.03)], [0.005] * 3, seg=4) for s in (-1, 1)], H))
    d('beak', I(lambda q: q.tube([V(-0.055, -0.098, -0.02), V(0, -0.122, -0.03), V(0.055, -0.098, -0.02)], [0.006] * 3, seg=4), H))
    return H


def lodgers():
    """Who live in it. They pay no rent, and nobody told them it was paper."""
    zb = VB + GAP
    r_, l_ = BOARDS[1], BOARDS[-1]
    # ----- downstairs: a sofa, a lava lamp, the bath, and the boiler
    c = V(VX + 0.52, VY - 0.42, zb)
    p, d = on(r_, 'boiler', 'brass', c, (0.2, 0.2), 0.86, lambda q: q.lathe([(0.17, 0.05), (0.19, 0.09), (0.19, 0.62), (0.14, 0.74), (0.05, 0.8), (0.05, 0.86)], seg=18), turn=28)
    d('iron', lambda q: [K.torus(q, V(0, 0, z), 0.192, 0.014, seg=20, ring=5) for z in (0.14, 0.6)] and [q.cyl(V(0.13 * math.cos(a), 0.13 * math.sin(a), 0.03), 0.025, 0.07, seg=6) for a in (0.8, 2.4, 4.0, 5.6)] and q.box(V(-0.08, -0.205, 0.14), V(0.08, -0.17, 0.27), 0.01))
    d('lava', lambda q: [q.box(V(-0.06 + 0.032 * i, -0.21, 0.155), V(-0.04 + 0.032 * i, -0.2, 0.25)) for i in range(4)])
    d('white', lambda q: q.cyl(V(0, -0.195, 0.45), 0.115, 0.03, axis=Y, seg=20))
    d('red', lambda q: q.box(V(0.0, -0.216, 0.445), V(0.06, -0.211, 0.455), 0, Matrix.Translation(V(0, 0, 0.45)) @ Matrix.Rotation(0.5, 4, 'Y') @ Matrix.Translation(V(0, 0, -0.45))))
    g = at_(c, 28)
    for i, (s, a) in enumerate((('DRUK', 155), ('DRUK', 90), ('DRUK', 25))):                 # pressure, and also: busy, busy, busy
        words(p, 'ink', s, g @ facing(V(0.068 * math.cos(a * D2R), -0.2115, 0.45 + 0.07 * math.sin(a * D2R)), -Y), 0.03, 0.001, fit=0.066)
    p, d = on(l_, 'stoker', 'sal', V(VX - 0.2, VY - 0.66, zb), (0.17, 0.165), 0.5, lambda q: None, turn=55, at=(0, 0, 0.5))
    H = salamander(d, ((-0.13, -0.16, 0.27), (0.14, -0.16, 0.3)))
    d('oak', lambda q: q.cyl(V(0.0, -0.2, 0.27), 0.012, 0.46, axis=V(1, -0.05, 0.12), seg=6))
    d('iron', lambda q: q.box(V(0.2, -0.27, 0.27), V(0.32, -0.15, 0.29), 0.008))
    d('blue', lambda q: into(q, lambda s: s.cyl(V(0, 0.005, 0.085), 0.088, 0.05, seg=14, bev=0.01).box(V(-0.06, -0.14, 0.06), V(0.06, -0.05, 0.072), 0.004), H))
    c = V(VX + 0.12, VY + 0.42, zb)
    p, d = on(r_, 'sofa', 'plum', c, (0.4, 0.22), 0.72, lambda q: q.box(V(-0.38, -0.18, 0.05), V(0.38, 0.18, 0.2), 0.03).box(V(-0.38, 0.1, 0.1), V(0.38, 0.2, 0.48), 0.04).box(V(-0.41, -0.18, 0.05), V(-0.31, 0.19, 0.32), 0.03).box(V(0.31, -0.18, 0.05), V(0.41, 0.19, 0.32), 0.03), at=(-0.14, 0.0, 0.71))
    salamander(d, ((-0.1, -0.2, 0.26), (0.1, -0.2, 0.26)), Matrix.Translation(V(-0.14, 0.0, 0.17)), legs=False, tail=0)
    d('sal', lambda q: [q.tube([V(-0.14 + s * 0.05, -0.03, 0.24), V(-0.14 + s * 0.06, -0.2, 0.24), V(-0.14 + s * 0.06, -0.23, 0.05)], [0.045, 0.035, 0.03], seg=7) for s in (-1, 1)])
    d('paper', lambda q: q.box(V(-0.3, -0.225, 0.36), V(0.02, -0.215, 0.56), 0, Matrix.Translation(V(0, 0, 0.0))))
    words(p, 'ink', 'TE HUUR', at_(c) @ facing(V(-0.14, -0.2255, 0.515), -Y), 0.05, fit=0.28)
    d('ink', lambda q: [q.box(V(-0.28, -0.2275, z), V(0.0, -0.2255, z + 0.008)) for z in (0.38, 0.4, 0.42, 0.44, 0.46)])
    d('mint', lambda q: K.pillow(q, V(0.2, 0.04, 0.29), (0.2, 0.2, 0.1), Matrix.Rotation(1.1, 4, 'X'), n=8))
    c = V(VX - 0.6, VY + 0.34, zb)
    p, d = on(l_, 'lava_lamp', 'oak', c, (0.17, 0.17), 0.78, lambda q: q.cyl(V(0, 0, 0.25), 0.15, 0.03, seg=18).cyl(V(0, 0, 0.12), 0.03, 0.24, seg=8).cyl(V(0, 0, 0.012), 0.1, 0.024, seg=14))
    d('steel', lambda q: q.cyl(V(0, 0, 0.32), 0.085, 0.11, r2=0.055, seg=16).cyl(V(0, 0, 0.74), 0.035, 0.08, r2=0.028, seg=12))
    d('glass', lambda q: q.lathe([(0.052, 0.37), (0.085, 0.47), (0.034, 0.71)], seg=16))
    d('lava', lambda q: q.blob(V(0, 0, 0.42), (0.05, 0.05, 0.05), seg=9, rings=6).blob(V(0.01, 0, 0.53), (0.038, 0.038, 0.05), seg=9, rings=6).blob(V(-0.005, 0, 0.63), (0.022, 0.022, 0.028), seg=8, rings=5))
    c = V(VX - 0.8, VY - 0.16, zb)

    def tub(q):
        K.hoop(q, [(0.2, 0.06), (0.24, 0.3), (0.27, 0.3), (0.23, 0.05)], V(0, 0, 0), seg=22)
        q.cyl(V(0, 0, 0.07), 0.215, 0.03, seg=20)
    p, d = on(l_, 'hot_bath', 'white', c, (0.24, 0.24), 0.62, tub, turn=20, at=(0, 0.02, 0.62))
    d('lava', lambda q: q.cyl(V(0, 0, 0.25), 0.236, 0.02, seg=20))
    d('lava_b', lambda q: [q.blob(V(0.17 * math.cos(a), 0.17 * math.sin(a), 0.265), (0.03, 0.03, 0.02), seg=7, rings=4) for a in (0.4, 1.7, 3.0, 4.4)])
    H = salamander(d, ((-0.21, -0.03, 0.2), (0.21, -0.03, 0.2)), Matrix.Translation(V(0, 0.03, 0.12)), legs=False, tail=0, eyes='shut')
    d('mint', lambda q: into(q, lambda s: s.blob(V(0, 0.01, 0.075), (0.095, 0.09, 0.05), seg=12, rings=6), H))
    # ----- upstairs: the kitchen, on a floor of laths
    zm = VB + 1.33
    f = Fine()
    f.px.cyl(V(VX, VY, zm + 0.07), 0.76, 0.14, seg=16)

    def laths(q):
        for i in range(8):
            y = -0.66 + 0.19 * i
            w = math.sqrt(max(0.05, 0.76 ** 2 - y ** 2))
            q.box(V(VX - w, VY + y - 0.085, zm + 0.09), V(VX + w, VY + y + 0.085, zm + 0.14), 0.006)
        for x in (-0.4, 0.4):
            q.box(V(VX + x - 0.04, VY - 0.6, zm), V(VX + x + 0.04, VY + 0.6, zm + 0.092), 0.006)
    f.look(laths)
    mid = part('attic_floor', 'oak_b', f)
    deco(mid, 'oak_b', Shape().tube([V(VX - 0.1, VY + 0.02, zm + 0.04), V(VX - 0.12, VY + 0.02, zb)], [0.035, 0.04], seg=7))
    scr(mid, V(VX + 0.2, VY - 0.38, zm + 0.14), Z, True)
    zk = zm + 0.14 + GAP
    c = V(VX + 0.3, VY + 0.1, zk)
    p, d = on(mid, 'cauldron', 'iron', c, (0.23, 0.23), 0.36, lambda q: q.lathe([(0.1, 0.05), (0.2, 0.12), (0.23, 0.22), (0.19, 0.32), (0.22, 0.35), (0.17, 0.35), (0.15, 0.3)], seg=20), at=(0.04, -0.12, 0.36))
    d('lava_b', lambda q: q.cyl(V(0, 0, 0.315), 0.185, 0.03, seg=18) and [q.blob(V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.335), (0.045, 0.045, 0.035), seg=8, rings=5) for a in (0.9, 2.6, 5.0)])
    d('lava', lambda q: [q.box(V(-0.04, -0.012, 0), V(0.04, 0.012, 0.09), 0, Matrix.Translation(V(0.12 * math.cos(a), 0.12 * math.sin(a), 0)) @ Matrix.Rotation(a, 4, 'Z')) for a in (0, 1.2, 2.4, 3.6, 4.8)])
    c = V(VX - 0.2, VY - 0.2, zk)
    p, d = on(mid, 'lava_cook', 'sal', c, (0.17, 0.165), 0.52, lambda q: None, turn=60, at=(0, 0, 0.6))
    H = salamander(d, ((-0.13, -0.15, 0.27), (0.13, -0.2, 0.42)))
    d('oak', lambda q: q.cyl(V(0.12, -0.25, 0.4), 0.012, 0.34, axis=V(0.05, -0.55, -0.4), seg=6))
    d('white', lambda q: into(q, lambda s: s.cyl(V(0, 0.01, 0.1), 0.07, 0.08, seg=14).blob(V(0, 0.01, 0.16), (0.1, 0.095, 0.055), seg=14, rings=7), H))
    c = V(VX - 0.1, VY + 0.3, zk)
    p, d = on(mid, 'soda_and_vinegar', 'paper', c, (0.24, 0.17), 0.42, lambda q: K.pillow(q, V(-0.1, 0, 0.2), (0.38, 0.26, 0.24), Matrix.Rotation(PI / 2, 4, 'X'), n=9, plump=0.3), at=(0.0, 0, 0.42), turn=8)
    words(p, 'red', 'SODA', at_(c, 8) @ facing(V(-0.1, -0.126, 0.2), -Y), 0.075, fit=0.3)
    d('green', lambda q: [q.lathe([(0.055, 0), (0.055, 0.22), (0.02, 0.3), (0.02, 0.36), (0, 0.36)], V(0.16, y, 0), seg=10) for y in (-0.07, 0.07)])
    d('cream', lambda q: q.box(V(0.105, -0.132, 0.08), V(0.215, -0.122, 0.17), 0))
    words(p, 'ink', 'AZIJN', at_(c, 8) @ facing(V(0.16, -0.1335, 0.125), -Y), 0.032, fit=0.1)


# ===================================================================== lava on the floor =====================================================================
POOL = {}


def lava_out():
    """Over the edge of the table, across the floor, out of the door and out of the window."""
    x, y0 = VX + math.cos(-1.25) * 1.62, VY - 1.47 - GAP
    zt = VB + 0.012
    f = Fine()
    f.px.box(V(x - 0.3, y0 - 0.17, ZF), V(x + 0.3, y0, zt + 0.02), 0)
    f.px.box(V(x - 0.3, y0 - 0.16, zt + 0.021), V(x + 0.3, y0 - 0.07, zt + 0.08), 0)
    f.look(lambda q: K.blend(q, [(V(x + 0.17 * i + 0.02, y0 - 0.075, z), (0.125, 0.085, h)) for i, z, h in ((-1.25, ZF + 0.5, 0.2), (-0.6, ZF + 0.36, 0.36), (0.1, ZF + 0.33, 0.36), (0.8, ZF + 0.38, 0.33), (1.35, ZF + 0.52, 0.17))] + [(V(x, y0 - 0.03, zt + 0.02), (0.33, 0.11, 0.09))], 0.05))
    p = part('lavafall', 'lava', f)
    deco(p, 'lava_b', Shape().tube(*K.flowing([V(x - 0.02, y0 - 0.1, zt + 0.06), V(x + 0.03, y0 - 0.165, ZF + 0.45), V(x - 0.02, y0 - 0.17, ZF + 0.22), V(x + 0.02, y0 - 0.17, ZF + 0.04)], [0.05, 0.04, 0.05, 0.07], 3), seg=7))
    scr(p, V(x + 0.14, y0 - 0.17, ZF + 0.33), -Y, True)
    anchor(BOARDS[1], V(x, y0 + GAP, TT + GAP + 0.012), -Y)

    def pool(k, pts, spots, seed, hid=()):
        q = Shape()
        f = Fine()
        n = len(pts)
        P_ = [V(a, b, 0) for a, b in pts]
        out = []
        for i in range(n):                                          # a soft outline through the points
            a, b, c, d = P_[i - 1], P_[i], P_[(i + 1) % n], P_[(i + 2) % n]
            for t in (0, 0.25, 0.5, 0.75):
                out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        f.px.prism([v + Z * ZF for v in out], Z * 0.15)
        f.look(lambda s: s.prism([v + Z * ZF for v in out], Z * 0.15))
        p = part('lava_pool', 'lava', f, bev=0.05, seg=3)
        POOL[k] = p
        r = random.Random(seed)
        ctr = sum(out, V(0, 0, 0)) / len(out)
        hi, cr = Shape(), Shape()
        for t0, t1 in ((0.74, 0.8), (0.46, 0.51)):                  # rings, like fat on soup
            for i in range(len(out)):
                if r.random() < 0.2:
                    continue
                u, v = out[i], out[(i + 1) % len(out)]
                R.quad(hi, [ctr.lerp(w, t) + Z * (ZF + 0.153) for w, t in ((u, t0), (v, t0), (v, t1), (u, t1))], Z)
        decal(deco(p, 'lava_b', hi))
        for _ in range(10):
            v = ctr.lerp(r.choice(out), r.uniform(0.3, 0.88))
            cr.blob(v + Z * (ZF + 0.15), (r.uniform(0.03, 0.075),) * 2 + (0.03,), seg=10, rings=5)
        deco(p, 'crust', cr)
        for a, b, mc in spots:
            scr(p, V(a, b, ZF + 0.15), Z, not mc, mc)
        for a, b, mc in hid:
            anchor(R.host_at(FLOOR, a, b), V(a, b, FZ), Z, mc)
        q.bm.free()
        return p
    pool('a', ((-1.13, -1.17), (-0.9, -1.16), (-0.1, -1.16), (0.42, -1.2), (0.6, -1.45), (0.55, -1.8), (0.86, -2.02), (0.72, -2.3), (0.2, -2.22), (-0.2, -2.42), (-0.75, -2.3), (-1.13, -2.0)), ((0.62, -2.08, 0), (0.44, -1.5, 0.2)), 1, ((0.0, -1.4, 0), (-0.7, -2.0, 0)))
    pool('b', ((-1.15, -1.18), (-1.15, -1.6), (-1.15, -1.98), (-1.5, -2.02), (-1.78, -1.85), (-2.2, -1.75), (-2.2, -1.4), (-2.2, -1.12), (-1.85, -1.03), (-1.5, -1.12)), ((-1.95, -1.42, 0),), 2, ((-1.6, -1.7, 0),))
    pool('c', ((-2.215, -1.14), (-2.215, -1.45), (-2.215, -1.72), (-2.6, -1.68), (-3.0, -1.5), (-3.3, -1.5), (-3.62, -1.66), (-3.95, -1.5), (-4.02, -1.15), (-3.7, -0.95), (-3.3, -1.02), (-3.0, -0.98), (-2.6, -1.1)), ((-2.55, -1.4, 0), (-3.72, -1.28, 0.15)), 3, ((-3.05, -1.25, 0),))
    # ----- out of the window, down the wall and into the sandpit
    yo, a, zc = BY - OUT, -1.12, WIN[2]
    f = Fine()
    f.px.box(V(a - 0.24, BY + 0.03, zc + 0.012), V(a + 0.24, yo + 0.13, zc + 0.17), 0)
    f.px.box(V(a - 0.24, yo + 0.12, 1.83), V(a + 0.24, yo + 0.28, zc + 0.165), 0)
    f.look(lambda q: K.blend(q, [(V(a, BY - 0.1, zc + 0.1), (0.24, 0.3, 0.1)), (V(a + 0.02, yo + 0.02, zc + 0.09), (0.25, 0.2, 0.1)), (V(a - 0.12, yo + 0.18, 2.55), (0.13, 0.1, 0.36)), (V(a + 0.1, yo + 0.19, 2.42), (0.15, 0.1, 0.5)), (V(a - 0.02, yo + 0.19, 2.3), (0.12, 0.1, 0.32)), (V(a + 0.05, yo + 0.2, 2.0), (0.13, 0.1, 0.27)), (V(a + 0.05, yo + 0.24, 1.8), (0.2, 0.14, 0.09)), (V(a + 0.19, yo + 0.17, 2.66), (0.08, 0.08, 0.2))], 0.05))
    p = part('lava_from_the_window', 'lava', f)
    deco(p, 'lava_b', Shape().tube(*K.flowing([V(a, BY - 0.1, zc + 0.19), V(a, yo + 0.1, zc + 0.17), V(a + 0.08, yo + 0.285, 2.6), V(a + 0.06, yo + 0.285, 2.2), V(a + 0.07, yo + 0.3, 1.88)], [0.05, 0.05, 0.035, 0.045, 0.05], 3), seg=7))
    scr(p, V(a, yo + 0.28, 2.32), Y, True)


# ===================================================================== the class =====================================================================
def desk(name, c, turn, host, w=0.31, d_=0.2, h=0.36, m='oak', **k):
    p, d = on(host, name, m, c, (w, d_), h, lambda q: q.box(V(-w, -d_, h - 0.035), V(w, d_, h), 0.008), turn, **k)
    d('steel', lambda q: (table_legs(q, w, d_, h - 0.02), q.box(V(-w + 0.04, -d_ + 0.05, h - 0.11), V(w - 0.04, d_ - 0.02, h - 0.1), 0)))
    return p, d


def pupils():
    pa, zl = POOL['a'], ZF + 0.15 + GAP
    # ----- two of them have made a raft of a desk, and row it with rulers of 30 CM
    c, t = V(-0.32, -1.78, zl), 24
    f = Fine()
    f.px.box(V(-0.55, -0.3, 0), V(0.55, 0.3, 0.14), 0, at_(c, t))
    f.look(lambda q: into(q, lambda s: s.box(V(-0.55, -0.3, 0), V(0.55, 0.3, 0.05), 0.01).box(V(-0.51, -0.26, 0.04), V(0.51, 0.26, 0.138), 0.008), at_(c, t)))
    raft = part('raft', 'oak', f)
    onto(raft, 'steel', lambda q: ([q.tube([V(s * 0.5, e * 0.25, 0.04), V(s * 0.52, e * 0.27, 0.46)], [0.016, 0.014], seg=6) for s in (-1, 1) for e in (-1, 1)]), at_(c, t))
    onto(raft, 'white', lambda q: q.prism([V(0.52, 0.27, 0.72), V(0.52, 0.27, 0.46), V(0.33, 0.26, 0.6)], Y * 0.006), at_(c, t))
    onto(raft, 'steel', lambda q: q.cyl(V(0.52, 0.27, 0.58), 0.012, 0.3, seg=5), at_(c, t))
    for s, coat, hair, st, dk, a in ((-1, 'yellow', 'hair_c', 'tails', True, ((-0.3, -0.16, 0.16), (-0.12, -0.2, 0.26))), (1, 'blue', 'hair_b', 'short', False, ((0.12, -0.2, 0.26), (0.3, -0.16, 0.16)))):
        o = at_(c, t) @ V(s * 0.28, 0.04, 0.14 + GAP)
        p, d, H = sitter(raft, 'rower', 'steel', o, t, 0.02, lambda q: q.box(V(-0.12, -0.1, 0), V(0.12, 0.12, 0.012)), coat, 0.95, (0.17, 0.17), dark=dk, legs='out', trousers='denim', hair=hair, style=st, arms=a, nod=-8)
        o1, o2 = V(s * 0.09, -0.21, 0.3), V(s * 0.42, -0.14, 0.02)
        e = (o2 - o1).normalized()
        fr = K.frame(o1, e, e.cross(X).normalized(), e.cross(e.cross(X)).normalized())
        d('chalk_y', lambda q: q.box(V(-0.05, -0.006, -0.03), V(0.42, 0.006, 0.03), 0.002, fr))
        d('ink', lambda q: [q.box(V(-0.03 + i * 0.035, -0.0075, 0.012), V(-0.025 + i * 0.035, 0.0075, 0.03), 0, fr) for i in range(12)])
    anchor(pa, V(-0.32, -1.78, zl - GAP), Z)
    # ----- the duck, and the hamster, who has the best shoes for this
    p, d = on(POOL['b'], 'duck', 'duck', V(-1.55, -1.52, zl), (0.18, 0.2), 0.44, lambda q: None, -28, at=(0, -0.05, 0.42))
    K.duck(d, 1.05)
    p, d = on(POOL['c'], 'hamster', 'hamster', V(-2.98, -1.26, zl), (0.17, 0.17), 0.4, lambda q: K.blend(q, [(V(0, 0.03, 0.15), (0.085, 0.1, 0.08)), (V(0, -0.07, 0.2), (0.07, 0.065, 0.065))], 0.03), 70, at=(0, 0, 0.4))
    d('glass', lambda q: _blob(q, V(0, 0, 0.2), (0.2, 0.2, 0.2), 20, 12))
    d('pale', lambda q: q.blob(V(0, -0.115, 0.185), (0.05, 0.03, 0.04), seg=9, rings=6).blob(V(0, -0.03, 0.115), (0.06, 0.07, 0.05), seg=9, rings=6))
    d('pink', lambda q: [q.blob(V(s * 0.055, -0.04, 0.262), (0.022, 0.012, 0.022), seg=7, rings=5) for s in (-1, 1)] and q.blob(V(0, -0.145, 0.195), (0.01,) * 3, seg=6, rings=4))
    d('black', lambda q: [q.blob(V(s * 0.03, -0.128, 0.22), (0.01,) * 3, seg=6, rings=4) for s in (-1, 1)])
    d('red', lambda q: K.torus(q, V(0, 0, 0.2), 0.202, 0.011, axis=X, seg=24, ring=5))
    # ----- somebody with a bag of marshmallows
    c = V(1.0, -1.42, ZF)
    p, d, H = sitter(R.host_at(FLOOR, c.x, c.y), 'marshmallow_boy', 'red', c, -100, 0.26, lambda q: q.cyl(V(0, 0, 0.245), 0.13, 0.03, seg=18, bev=0.008), 'green', 1.0, legs='down', trousers='khaki', hair='hair_d', arms=((-0.08, -0.25, 0.22), (0.14, -0.2, 0.2)), lean=-5)
    d('steel', lambda q: [q.tube([V(0.09 * a, 0.09 * b, 0.23), V(0.13 * a, 0.13 * b, 0)], [0.012] * 2, seg=5) for a in (-1, 1) for b in (-1, 1)])
    d('oak_b', lambda q: q.tube([V(0.12, -0.12, 0.42), V(-0.08, -0.28, 0.48), V(-0.14, -0.86, 0.6)], [0.011] * 3, seg=5))
    d('white', lambda q: [q.cyl(V(-0.125 - 0.006 * i, -0.7 - 0.075 * i, 0.566 + 0.016 * i), 0.034, 0.055, axis=V(-0.1, -1, 0.2), seg=10) for i in range(3)])
    d('pink', lambda q: K.pillow(q, V(0.26, 0.02, 0.1), (0.17, 0.1, 0.22), n=7))
    # ----- asleep, since the first lesson
    c = V(-2.5, -2.42, ZF)
    p, d, H = sitter(R.host_at(FLOOR, c.x, c.y), 'sleeper', 'oak', c, 8, 0.25, lambda q: (chair(q, 0.25), q.box(V(-0.31, -0.62, 0.345), V(0.31, -0.24, 0.38), 0.008)), 'plum', 1.0, (0.31, 0.24), at=(0.0, 0.0, 0.62), legs='down', trousers='denim', hair='hair', style='long', lean=-52, arms=((-0.13, -0.2, 0.3), (0.13, -0.18, 0.32)), nod=20)
    d('steel', lambda q: (chair_legs(q, 0.25), into(q, lambda s: table_legs(s, 0.31, 0.19, 0.36), Matrix.Translation(V(0, -0.43, 0)))))
    onto(p, 'skin', lambda q: [q.blob(V(e * 0.03, -0.076, 0.416), (0.017, 0.012, 0.015), seg=7, rings=4) for e in (-1, 1)], H)
    for i, (u, w) in enumerate(((0.16, 0.62), (0.23, 0.77), (0.16, 0.94))):
        deco(p, 'chalk', K.letters(Shape(), 'Z', at_(c, 8) @ facing(V(u, -0.2, w), -Y), 0.095 + 0.03 * i, 0.016, 0.006, curve=1))
    # ----- a hand that has been up since nine o'clock
    c = V(1.72, -2.28, ZF)
    p, d, H = sitter(R.host_at(FLOOR, c.x, c.y), 'hand_up', 'oak', c, -6, 0.25, lambda q: (chair(q, 0.25), q.box(V(-0.31, -0.52, 0.345), V(0.31, -0.14, 0.38), 0.008)), 'mint', 1.0, (0.31, 0.22), at=(0.0, 0.012, 0.735), legs='down', trousers='plum', hair='hair_b', style='bun', arms=((-0.17, -0.02, 0.56), (0.12, -0.24, 0.13)))
    d('steel', lambda q: (chair_legs(q, 0.25), into(q, lambda s: table_legs(s, 0.31, 0.19, 0.36), Matrix.Translation(V(0, -0.33, 0)))))
    d('white', lambda q: q.box(V(-0.25, -0.535, 0.13), V(0.25, -0.522, 0.33), 0.003))
    words(p, 'ink', 'MAG IK NAAR', at_(c, -6) @ facing(V(0, -0.536, 0.275), -Y), 0.062, fit=0.45)
    words(p, 'red', 'DE WC?', at_(c, -6) @ facing(V(0, -0.536, 0.185), -Y), 0.075)
    # ----- under the table, where it's safe, for as long as paper holds
    c = V(-2.05, -0.42, ZF)
    p, d, H = sitter(R.host_at(FLOOR, c.x, c.y), 'under_the_table', 'plum', c, 12, 0.03, lambda q: q.box(V(-0.17, -0.16, 0), V(0.17, 0.16, 0.03), 0.01), 'orange', 0.72, (0.18, 0.335), at=(0.0, -0.335, 0.25), n=(0, -1, 0), legs='out', trousers='denim', hair='hair_c', arms=((-0.1, -0.02, 0.4), (0.1, -0.02, 0.4)), nod=6, dark=True)
    d('red', lambda q: q.cyl(V(0, -0.235, 0.17), 0.072, 0.33, seg=14, bev=0.02))
    d('black', lambda q: q.cyl(V(0, -0.235, 0.36), 0.02, 0.06, seg=8).tube([V(0, -0.235, 0.38), V(0.09, -0.235, 0.37), V(0.1, -0.25, 0.22)], [0.011] * 3, seg=5))
    words(p, 'white', 'OP', at_(c, 12) @ facing(V(0, -0.308, 0.13), -Y), 0.08)


def maker():
    # ----- the one who made it, with everything it took
    c = V(1.25, 0.0, ZF)
    h = R.host_at(FLOOR, c.x, c.y)

    def steps(q):
        for i in range(3):
            q.box(V(-0.2, -0.2 + 0.1 * i, 0.16 * (i + 1) - 0.03), V(0.2, -0.05 + 0.1 * i, 0.16 * (i + 1)), 0.006)
        for s in (-1, 1):
            K.bar(q, V(s * 0.2, -0.24, 0), V(s * 0.2, 0.1, 0.47), 0.024, 0.05, side=X)
            K.bar(q, V(s * 0.2, 0.22, 0), V(s * 0.2, 0.12, 0.47), 0.024, 0.04, side=X)
        q.box(V(-0.21, -0.02, 0.45), V(0.21, 0.19, 0.48), 0.006)
    st, d = on(h, 'steps', 'red', c, (0.22, 0.24), 0.48, steps, 24, at=False)
    o = at_(c, 24) @ V(0, 0.06, 0.48 + GAP)

    def goggles(d):
        d('steel', lambda q: [K.torus(q, V(s * 0.034, -0.082, 0.635), 0.027, 0.009, axis=Y, seg=12, ring=5) for s in (-1, 1)])
        d('dark', lambda q: K.torus(q, V(0, 0.0, 0.638), 0.087, 0.009, seg=18, ring=5))
        d('white', lambda q: q.lathe([(0.15, 0.17), (0.14, 0.3), (0.0, 0.3)], seg=14))
        d('smoke_b', lambda q: [q.blob(V(a, b, 0.71 + 0.02 * i), (0.03, 0.03, 0.05), seg=7, rings=4) for i, (a, b) in enumerate(((-0.06, 0.02), (0.05, 0.03), (0.0, 0.07)))])
        d('oak', lambda q: q.cyl(V(0.225, -0.05, 0.82), 0.012, 0.6, seg=6))
        d('white', lambda q: q.box(V(-0.02, -0.075, 1.06), V(0.56, -0.055, 1.4), 0.006))
        d('soot', lambda q: q.blob(V(0.045, -0.07, 0.595), (0.025, 0.02, 0.018), seg=7, rings=4))
    kp = kid('maker', 'white', 'denim', o, 24, 'hair_d', 'tails', ((-0.2, -0.07, 0.72), (0.22, -0.05, 0.7)), goggles, st, 0.68)
    k = 0.68 / 0.72
    g = at_(o, 24, k)
    words(kp, 'red', 'HET', g @ facing(V(0.27, -0.0765, 1.3), -Y), 0.12, 0.006, fit=0.5)
    words(kp, 'red', 'WERKT!', g @ facing(V(0.27, -0.0765, 1.15), -Y), 0.11, 0.006, fit=0.5)
    # paint, paste and yesterday's paper
    c = V(1.1, 1.32, ZF)
    p, d = stand('paste_and_paper', 'steel', c.x, c.y, (0.3, 0.22), 0.29, lambda q: q.lathe([(0.12, 0), (0.15, 0.24), (0.155, 0.25), (0.13, 0.25), (0.12, 0.2), (0, 0.2)], V(-0.12, 0, 0), seg=18), turn=10, at=(0.17, -0.02, 0.2))
    d('white', lambda q: q.cyl(V(-0.12, 0, 0.2), 0.135, 0.02, seg=18).tube([V(-0.24, -0.08, 0.24), V(-0.265, -0.095, 0.14), V(-0.26, -0.095, 0.06)], [0.02, 0.022, 0.012], seg=6))
    d('oak', lambda q: q.cyl(V(-0.08, 0.02, 0.32), 0.014, 0.28, axis=V(0.4, 0.1, 1), seg=6))
    d('paper', lambda q: [q.box(V(0.04, -0.16, 0.03 * i), V(0.3, 0.14, 0.03 * i + 0.026), 0.003, at_((0.0, 0, 0), 5 * (i % 3) - 4)) for i in range(6)])
    words(p, 'ink', 'LIJM', at_(c, 10) @ facing(V(-0.12, -0.142, 0.13), -Y), 0.07)
    for i, (x, y, m) in enumerate(((1.52, 1.76, 'mount'), (1.44, 0.74, 'grass'))):
        p, d = stand('paint_pot', 'white', x, y, (0.165, 0.165), 0.22, lambda q: q.cyl(V(0, 0, 0.1), 0.11, 0.2, seg=18), at=(0.03, 0.03, 0.22), mc=0.1 * i)
        d(m, lambda q: q.cyl(V(0, 0, 0.2), 0.1, 0.016, seg=16).tube([V(-0.05, -0.095, 0.205), V(-0.055, -0.115, 0.17), V(-0.05, -0.114, 0.08)], [0.022, 0.024, 0.014], seg=6))
        d('steel', lambda q: K.torus(q, V(0, 0, 0.2), 0.112, 0.008, seg=20, ring=5))


def village():
    """What lay at its foot: a toy village, and a dinosaur that thinks it knows how this ends."""
    z = VB + GAP
    c = V(VX - 1.42, VY - 1.12, z)
    p, d = on(BOARDS[-1], 'toy_village', 'white', c, (0.24, 0.24), 0.32, lambda q: [q.box(V(a - 0.07, b - 0.06, 0), V(a + 0.07, b + 0.06, 0.12)) for a, b in ((-0.12, -0.11), (0.1, -0.13), (-0.1, 0.12))], at=(0.1, 0.09, 0.32))
    d('red', lambda q: [q.prism([V(a - 0.085, b - 0.07, 0.115), V(a + 0.085, b - 0.07, 0.115), V(a, b - 0.07, 0.19)], Y * 0.14) for a, b in ((-0.12, -0.11), (0.1, -0.13), (-0.1, 0.12))])
    d('cream', lambda q: q.box(V(0.06, 0.05, 0), V(0.14, 0.13, 0.22)))
    d('blue', lambda q: q.cyl(V(0.1, 0.09, 0.27), 0.062, 0.1, r2=0.012, seg=4, smooth=False))
    c = V(VX + 1.42, VY - 1.12, z)
    p, d = on(BOARDS[1], 'toy_dinosaur', 'green', c, (0.24, 0.2), 0.42, lambda q: K.blend(q, [(V(0.02, 0, 0.17), (0.12, 0.07, 0.085)), (V(-0.1, 0, 0.25), (0.045, 0.04, 0.07)), (V(-0.14, 0, 0.35), (0.04, 0.036, 0.06)), (V(-0.18, 0, 0.385), (0.06, 0.036, 0.035)), (V(0.15, 0, 0.12), (0.08, 0.035, 0.035)), (V(0.24, 0, 0.08), (0.06, 0.02, 0.02))], 0.028), 30, at=(0.02, 0, 0.255))
    d('green', lambda q: [q.cyl(V(a, s * 0.045, 0.06), 0.03, 0.12, seg=8) for a in (-0.05, 0.09) for s in (-1, 1)])
    d('black', lambda q: [q.blob(V(-0.19, s * 0.032, 0.4), (0.01,) * 3, seg=6, rings=4) for s in (-1, 1)])
    for (x, y), host in (((1.42, 1.1), 1), ((-1.4, 1.1), -1)):          # trees of sponge on matches
        p, d = on(BOARDS[host], 'sponge_trees', 'sponge', V(VX + x, VY + y, z), (0.2, 0.2), 0.4, lambda q: [q.blob(V(a, b, h), (0.09, 0.09, 0.1), seg=9, rings=6) for a, b, h in ((-0.09, -0.06, 0.25), (0.1, 0.0, 0.3), (0.0, 0.11, 0.22))], mc=0.1)
        d('oak', lambda q: [q.cyl(V(a, b, h / 2), 0.014, h, seg=5) for a, b, h in ((-0.09, -0.06, 0.2), (0.1, 0.0, 0.25), (0.0, 0.11, 0.17))])
    # the label
    x0, y0 = VX - 0.9, VY - 1.47 - GAP
    zc = TT + GAP + 0.03
    f = solid(V(x0 - 0.45, y0 - 0.15, zc - 0.2), V(x0 + 0.45, y0, zc + 0.24), lambda q: q.box(V(x0 - 0.45, y0 - 0.02, zc - 0.2), V(x0 + 0.45, y0, zc + 0.24), 0.006))
    p = part('label', 'white', f)
    words(p, 'red', 'PROEF 7', facing(V(x0, y0 - 0.021, zc + 0.12), -Y), 0.14, 0.006, fit=0.74)
    words(p, 'ink', 'VULKAAN', facing(V(x0 - 0.09, y0 - 0.021, zc - 0.07), -Y), 0.12, 0.004, fit=0.66)
    scr(p, V(x0 + 0.37, y0 - 0.15, zc - 0.07), -Y, True)
    deco(p, 'red', Shape().cyl(V(x0 + 0.37, y0 - 0.08, zc - 0.07), 0.05, 0.14, axis=Y, seg=12))
    anchor(BOARDS[-1], V(x0, y0 + GAP, TT + GAP + 0.075), -Y)


def grown_ups():
    # ----- the blackboard
    x0, x1, z0, z1 = 1.0, 3.3, FZ + 1.17, 4.02
    y = BY - GAP
    p = part('blackboard', 'board', bx(x0, x1, y - 0.15, y, z0, z1, 0.3), bev=0.008)
    q = Shape()
    for a, b, c, d in ((x0 - 0.04, x1 + 0.04, z0 - 0.04, z0 + 0.03), (x0 - 0.04, x1 + 0.04, z1 - 0.03, z1 + 0.04), (x0 - 0.04, x0 + 0.03, z0 - 0.04, z1 + 0.04), (x1 - 0.03, x1 + 0.04, z0 - 0.04, z1 + 0.04)):
        q.box(V(a, y - 0.17, c), V(b, y - 0.002, d), 0.01)
    q.box(V(x0 + 0.2, y - 0.25, z0 - 0.05), V(x1 - 0.2, y - 0.15, z0 - 0.02), 0.008)
    deco(p, 'oak', q)
    deco(p, 'chalk', Shape().box(V(1.3, y - 0.22, z0 - 0.02), V(1.42, y - 0.19, z0 + 0.005), 0.005).box(V(1.5, y - 0.23, z0 - 0.02), V(1.6, y - 0.2, z0 + 0.005), 0.005))
    deco(p, 'red', Shape().box(V(2.7, y - 0.24, z0 - 0.02), V(2.95, y - 0.17, z0 + 0.06), 0.015))
    face = lambda x, z: facing(V(x, y - 0.151, z), -Y)  # noqa: E731
    words(p, 'chalk', 'WAT KAN ER', face(2.15, 3.82), 0.2, 0.004, 0.004)
    words(p, 'chalk', 'MISGAAN?', face(2.15, 3.55), 0.2, 0.004, 0.004)
    words(p, 'chalk_y', '1. NIETS', face(1.72, 3.24), 0.16, 0.004, 0.004)
    for a, b, f in ((1.09, 3.92, True), (3.21, 3.92, True), (1.09, 2.92, False)):
        scr(p, V(a, y - 0.15, b), -Y, f, 0 if f else 0.2)
    anchor(P['c'], V(1.5, BY, 3.4), -Y)
    anchor(P['c'], V(2.9, BY, 3.4), -Y, 0.1)
    # ----- the teacher has gone up in the world
    c = V(2.45, 1.42, ZF)

    def desk_(q):
        q.box(V(-0.62, -0.27, 0.47), V(0.62, 0.27, 0.52), 0.01).box(V(-0.6, -0.24, 0.0), V(-0.24, 0.25, 0.48), 0.01).box(V(0.24, -0.24, 0.0), V(0.6, 0.25, 0.48), 0.01).box(V(-0.26, 0.2, 0.12), V(0.26, 0.24, 0.48))
    dk, d = on(R.host_at(FLOOR, c.x, c.y), 'teachers_desk', 'oak_b', c, (0.62, 0.27), 0.52, desk_, at=(0.45, -0.06, 0.52), more=())
    anchor(R.host_at(FLOOR, 1.95, 1.42), V(2.02, 1.42, FZ), Z)
    d('oak', lambda q: [q.box(V(s * 0.42 - 0.15, -0.255, 0.05 + 0.14 * i), V(s * 0.42 + 0.15, -0.235, 0.17 + 0.14 * i), 0.008) for s in (-1, 1) for i in range(3)])
    d('brass', lambda q: [q.blob(V(s * 0.42, -0.262, 0.11 + 0.14 * i), (0.018,) * 3, seg=6, rings=4) for s in (-1, 1) for i in range(3)])
    d('red', lambda q: q.blob(V(-0.5, -0.12, 0.57), (0.05, 0.05, 0.046), seg=10, rings=7))
    d('sponge', lambda q: q.cyl(V(-0.5, -0.12, 0.62), 0.008, 0.04, seg=5))
    o = c + V(-0.05, 0.02, 0.52 + GAP)

    def juf(d):
        d('plum', lambda q: K.hoop(q, [(0.07, 0.34), (0.19, 0.17), (0.18, 0.165), (0.06, 0.33)], seg=16))
        d('black', lambda q: [K.torus(q, V(s * 0.034, -0.082, 0.635), 0.026, 0.006, axis=Y, seg=12, ring=4) for s in (-1, 1)])
        d('white', lambda q: q.box(V(-0.42, -0.12, 0.42), V(-0.14, -0.105, 0.66), 0.004))
    kp = kid('teacher', 'plum', 'skin', o, 0, 'grey', 'bun', ((-0.2, -0.09, 0.5), (0.13, -0.1, 0.27)), juf, dk, 0.86)
    words(kp, 'red', '10-', at_(o, 0, 0.86 / 0.72) @ facing(V(-0.28, -0.121, 0.54), -Y), 0.17, 0.008)
    # ----- the jury
    c = V(2.45, 0.02, ZF)
    f = Fine()
    p, d = on(R.host_at(FLOOR, c.x, c.y), 'jury_table', 'blue', c, (0.82, 0.19), 0.38, lambda q: q.box(V(-0.82, -0.19, 0.02), V(0.82, 0.19, 0.38), 0.02), at=(0.42, -0.19, 0.25), n=(0, -1, 0))
    d('white', lambda q: [q.box(V(-0.56 + 0.56 * i - 0.11, -0.14, 0.38), V(-0.56 + 0.56 * i + 0.11, 0.1, 0.386)) for i in range(3)])
    d('cream', lambda q: [q.cyl(V(x, -0.08, 0.42), 0.03, 0.08, r2=0.036, seg=10) for x in (-0.24, 0.27, 0.68)])
    words(p, 'cream', 'JURY', at_(c) @ facing(V(-0.4, -0.192, 0.2), -Y), 0.17, 0.006)
    for i, (x, coat, hair, st, dark, s, hat) in enumerate(((-0.56, 'khaki', 'grey', 'short', False, '10', 'bowler'), (0.0, 'red', 'hair_c', 'bun', True, '10', None), (0.56, 'green', 'hair', 'short', False, 'BRAND!', 'helmet'))):
        o = c + V(x, 0.4, 0)
        a = ((-0.1, -0.16, 0.42), (0.1, -0.16, 0.42)) if i < 2 else ((-0.2, -0.13, 0.42), (0.2, -0.13, 0.42))
        p, d, H = sitter(R.host_at(FLOOR, o.x, o.y), 'juror', 'steel', o, 0, 0.3, lambda q: chair_legs(q, 0.28), coat, 1.15, (0.17, 0.19), dark=dark, legs='down', trousers='dark', hair=hair, style=st, arms=a, nod=0)
        d('oak', lambda q: chair(q, 0.28))
        hw = 0.13 if i < 2 else 0.235
        d('white', lambda q: q.box(V(-hw, -0.235, 0.5), V(hw, -0.222, 0.72), 0.004) if i < 2 else q.box(V(-hw, -0.21, 0.71 - 0.24), V(hw, -0.197, 0.68), 0.004))
        words(p, 'red', s, at_(o) @ facing(V(0, -0.2365 if i < 2 else -0.2115, 0.61 if i < 2 else 0.575), -Y), 0.16 if i < 2 else 0.1, 0.007)
    # ----- the potato, first prize until five minutes ago
    c = V(2.75, -1.15, ZF)
    dk, d = desk('potato_table', c, -14, R.host_at(FLOOR, c.x, c.y), 0.42, 0.24, 0.38, at=(-0.32, -0.12, 0.38))
    o = c + Z * (0.38 + GAP)
    g = at_(o, -14)
    p, d = on(dk, 'potato', 'card', g @ V(0.1, 0.0, 0), (0.22, 0.17), 0.3, lambda q: q.blob(V(-0.08, 0, 0.09), (0.13, 0.09, 0.085), seg=14, rings=9, shape=lambda v: v * (1 + 0.09 * math.sin(4 * v.x + 3 * v.y + 5 * v.z))), -14, at=(-0.08, 0, 0.176))
    d('red', lambda q: q.tube(*K.flowing([V(-0.14, 0, 0.17), V(-0.1, -0.05, 0.25), V(0.06, -0.06, 0.2), V(0.15, -0.02, 0.06)], 0.008, 3), seg=5))
    d('blue', lambda q: q.tube(*K.flowing([V(0.0, 0.02, 0.15), V(0.04, 0.05, 0.21), V(0.1, 0.04, 0.14), V(0.16, 0.02, 0.05)], 0.008, 3), seg=5))
    d('black', lambda q: q.cyl(V(0.17, 0, 0.03), 0.04, 0.06, seg=12))
    d('lamp', lambda q: q.blob(V(0.17, 0, 0.1), (0.036, 0.036, 0.045), seg=10, rings=7))
    onto(dk, 'white', lambda q: q.box(V(-0.36, -0.262, 0.14), V(0.36, -0.248, 0.33), 0.004), at_(c, -14))
    words(dk, 'ink', 'AARDAPPEL', at_(c, -14) @ facing(V(0, -0.263, 0.235), -Y), 0.1, 0.004, fit=0.66)

    def sad(d):
        d('blue', lambda q: [q.prism([V(0.0, -0.13, 0.42), V(s * 0.05, -0.13, 0.26), V(s * 0.005, -0.13, 0.28)], -Y * 0.01) for s in (-1, 1)])
        d('blue', lambda q: q.cyl(V(0, -0.125, 0.43), 0.062, 0.02, axis=Y, seg=16))
        d('white', lambda q: q.cyl(V(0, -0.137, 0.43), 0.042, 0.01, axis=Y, seg=14))
        d('black', lambda q: q.tube([V(-0.026, -0.082, 0.575), V(0, -0.086, 0.587), V(0.026, -0.082, 0.575)], [0.005] * 3, seg=4))
        d('glass', lambda q: [q.blob(V(s * 0.05, -0.078, 0.605), (0.012, 0.01, 0.018), seg=6, rings=4) for s in (-1, 1)])
    o = V(3.28, -1.62, ZF)
    kp = kid('potato_boy', 'orange', 'denim', o, 12, 'hair', 'short', ((-0.15, -0.08, 0.26), (0.15, -0.08, 0.26)), sad, R.host_at(FLOOR, o.x, o.y), 0.62)
    words(kp, 'red', '1', at_(o, 12, 0.62 / 0.72) @ facing(V(0, -0.1425, 0.43), -Y), 0.06, 0.004)
    # ----- the map of all the volcanoes there are, plus one
    y0, y1, z0, z1 = -0.7, 0.54, 2.84, 3.97
    f = Fine()
    LEFT.box(f.px, y0, y1, GAP, 0.16, z0, z1)
    f.look(lambda q: LEFT.box(q, y0 + 0.03, y1 - 0.03, 0.03, 0.045, z0 + 0.03, z1 - 0.03))
    p = part('map', 'chalk', f)
    sea = Shape()
    R.quad(sea, [LEFT.at(u, 0.0475, z) for u, z in ((y0 + 0.07, z0 + 0.08), (y1 - 0.07, z0 + 0.08), (y1 - 0.07, z1 - 0.08), (y0 + 0.07, z1 - 0.08))], X)
    decal(deco(p, 'mint', sea))
    land, vol = Shape(), Shape()
    for u, z, a, b, sd in ((-0.33, 3.66, 0.17, 0.12, 1), (-0.22, 3.25, 0.1, 0.18, 2), (0.08, 3.62, 0.13, 0.13, 3), (0.1, 3.3, 0.12, 0.17, 4), (0.36, 3.62, 0.17, 0.13, 5), (0.42, 3.16, 0.1, 0.07, 6)):
        R.quad(land, [LEFT.at(u + a * math.cos(t) * (1 + 0.2 * math.sin(3 * t + sd)), 0.05, z + b * math.sin(t) * (1 + 0.2 * math.sin(2 * t + sd))) for t in (i * 2 * PI / 16 for i in range(16))], X)
        R.quad(vol, [LEFT.at(u + e, 0.052, z + h) for e, h in ((-0.035, -0.03), (0.035, -0.03), (0.0, 0.035))], X)
    decal(deco(p, 'sand', land))
    decal(deco(p, 'red', vol))
    q = Shape()
    for z in (z0 + 0.015, z1 - 0.015):
        q.cyl(LEFT.at((y0 + y1) / 2, 0.05, z), 0.028, y1 - y0, axis=Y, seg=10)
    deco(p, 'oak_b', q)
    K.torus(q2 := Shape(), LEFT.at(-0.1, 0.055, 3.02), 0.05, 0.008, axis=X, seg=16, ring=4)
    deco(p, 'red', q2)
    words(p, 'red', 'HIER', facing(LEFT.at(0.06, 0.049, 3.02), X), 0.065)
    scr(p, LEFT.at(-0.57, 0.16, 3.72), X, True)
    scr(p, LEFT.at(-0.57, 0.16, 3.1), X, min_cx=0.15)
    deco(p, 'oak_b', Shape().cyl(LEFT.at(-0.57, 0.1, 3.72), 0.04, 0.12, axis=X, seg=10).cyl(LEFT.at(-0.57, 0.1, 3.1), 0.04, 0.12, axis=X, seg=10), )
    anchor(P['d'], LEFT.at(-0.545, 0, 3.4), X)


# ===================================================================== the corridor =====================================================================
def corridor():
    xo = LX + OUT                                                    # the wall's face, looking to -x
    # ----- the door, wide open against the wall
    a, b = -0.76, 0.06
    f = Fine()
    f.box(V(xo - 0.16, a, FZ + 0.01), V(xo - GAP, b, DOOR[3] - 0.02), 0, step=0.25)
    p = part('door', 'door', f, bev=0.012)
    q = Shape()
    for z0, z1 in ((1.75, 2.35),):
        q.box(V(xo - 0.175, a + 0.12, z0), V(xo - 0.155, b - 0.12, z1), 0.012)
    deco(p, 'door', q)
    deco(p, 'glass', Shape().box(V(xo - 0.168, a + 0.14, 2.52), V(xo - 0.158, b - 0.14, 3.15)))
    deco(p, 'trim', Shape().box(V(xo - 0.172, a + 0.1, 2.48), V(xo - 0.15, b - 0.1, 2.52), 0.004).box(V(xo - 0.172, a + 0.1, 3.15), V(xo - 0.15, b - 0.1, 3.19), 0.004))
    words(p, 'trim', 'LOKAAL', facing(V(xo - 0.17, (a + b) / 2, 3.03), -X), 0.11, 0.005, fit=0.46)
    words(p, 'trim', '7', facing(V(xo - 0.17, (a + b) / 2, 2.75), -X), 0.3, 0.012)
    deco(p, 'brass', Shape().blob(V(xo - 0.2, a + 0.08, 2.42), (0.03,) * 3, seg=9, rings=6))
    scr(p, V(xo - 0.16, -0.35, 2.43), -X, True)
    scr(p, V(xo - 0.16, -0.35, 1.9), -X, min_cx=0.2)
    anchor(F['d'], V(xo, -0.42, 2.7), -X)
    # ----- hooks with coats and bags
    y0, y1, z = 0.22, 1.18, 3.0
    f = solid(V(xo - 0.2, y0, z - 0.5), V(xo - GAP, y1, z + 0.12), lambda q: q.box(V(xo - 0.04, y0, z - 0.02), V(xo - GAP, y1, z + 0.12), 0.008))
    p = part('coat_hooks', 'oak', f)
    q = Shape()
    for i in range(4):
        yy = y0 + 0.13 + 0.235 * i
        q.tube([V(xo - 0.03, yy, z + 0.05), V(xo - 0.11, yy, z + 0.04), V(xo - 0.13, yy, z + 0.09)], [0.012] * 3, seg=5)
        m = ('red', 'yellow', 'blue', 'green')[i]
        if i % 2 == 0:
            deco(p, m, K.pillow(Shape(), V(xo - 0.115, yy, z - 0.22), (0.23, 0.17, 0.46), n=7, plump=0.3))
            deco(p, 'cream', K.torus(Shape(), V(xo - 0.12, yy, z + 0.02), 0.04, 0.01, axis=X, seg=10, ring=4))
        else:
            deco(p, m, Shape().box(V(xo - 0.2, yy - 0.1, z - 0.34), V(xo - 0.05, yy + 0.1, z - 0.03), 0.04))
            deco(p, 'cream', Shape().box(V(xo - 0.215, yy - 0.075, z - 0.32), V(xo - 0.19, yy + 0.075, z - 0.18), 0.012))
    deco(p, 'steel', q)
    scr(p, V(xo - 0.2, y0 + 0.365, z - 0.1), -X, True)
    anchor(F['e'], V(xo, 0.7, z - 0.1), -X)
    # ----- he said so, and was sent out for it: a hundred lines
    y0, y1, z0, z1 = 1.38, 2.36, 2.62, 3.66
    f = solid(V(xo - 0.15, y0, z0), V(xo - GAP, y1, z1), lambda q: q.box(V(xo - 0.025, y0, z0), V(xo - GAP, y1, z1), 0.004))
    p = part('a_hundred_lines', 'white', f)
    for i in range(8):
        words(p, 'ink', 'IK MAG NIET OVERDRIJVEN', facing(V(xo - 0.026, (y0 + y1) / 2 + 0.012 * math.sin(i * 2), z1 - 0.11 - 0.115 * i), -X), 0.06, fit=0.86)
    scr(p, V(xo - 0.15, (y0 + y1) / 2, z0 + 0.16), -X, True)
    deco(p, 'red', Shape().cyl(V(xo - 0.09, (y0 + y1) / 2, z0 + 0.16), 0.05, 0.12, axis=X, seg=12))
    anchor(F['e'], V(xo, 1.75, 3.3), -X)
    c = V(-3.86, 1.72, ZL)
    p, d, H = sitter(R.host_at(YARD, c.x, c.y), 'told_you_so', 'steel', c, -82, 0.25, lambda q: chair_legs(q, 0.25), 'red', 1.0, (0.17, 0.2), legs='down', trousers='denim', hair='hair_c', arms=((-0.09, -0.12, 0.17), (0.09, -0.12, 0.17)), dark=True)
    d('oak', lambda q: chair(q, 0.25))
    d('white', lambda q: q.box(V(-0.17, -0.215, 0.3), V(0.17, -0.2, 0.47), 0.003))
    words(p, 'ink', 'IK ZEI HET', at_(c, -82) @ facing(V(0, -0.216, 0.42), -Y), 0.048, fit=0.3)
    words(p, 'red', 'TOCH', at_(c, -82) @ facing(V(0, -0.216, 0.345), -Y), 0.062)
    # ----- the fastest of the class has gone for water
    c = V(-3.9, 0.42, ZL)

    def shell_(q):
        q.lathe([(0.29, 0.14), (0.3, 0.18), (0.27, 0.28), (0.19, 0.38), (0.08, 0.43), (0, 0.435)], seg=22)
    p, d = on(R.host_at(YARD, c.x, c.y), 'tortoise', 'shell', c, (0.24, 0.3), 0.44, shell_, 172, at=(0.0, 0.05, 0.435))
    d('shell_b', lambda q: ([K.torus(q, V(0, 0, 0.165), 0.295, 0.03, seg=26, ring=6)], [q.cyl(V(r * math.cos(a), r * math.sin(a), z), 0.07, 0.03, axis=V(math.cos(a) * n, math.sin(a) * n, 1), seg=6, smooth=False) for r, z, n, ks in ((0.21, 0.355, 1.0, 6), (0.0, 0.43, 0.0, 1)) for a in (k * PI / 3 for k in range(ks))]))
    d('hide', lambda q: ([q.tube([V(s * 0.17, y, 0.14), V(s * 0.22, y - 0.02, 0.02)], [0.065, 0.055], seg=8) for s in (-1, 1) for y in (-0.17, 0.17)], K.blend(q, [(V(0, -0.27, 0.2), (0.07, 0.12, 0.07)), (V(0, -0.38, 0.3), (0.075, 0.085, 0.07)), (V(0, -0.44, 0.285), (0.055, 0.05, 0.045))], 0.032), q.cyl(V(0, 0.32, 0.13), 0.03, 0.12, axis=Y, r2=0.005, seg=7)))
    d('white', lambda q: [q.blob(V(s * 0.055, -0.41, 0.335), (0.025,) * 3, seg=8, rings=5) for s in (-1, 1)])
    d('black', lambda q: [q.blob(V(s * 0.064, -0.427, 0.335), (0.013,) * 3, seg=6, rings=4) for s in (-1, 1)])
    d('green', lambda q: [q.blob(V(0.09 * math.cos(a), -0.375 + 0.07 * math.sin(a), 0.372), (0.034, 0.018, 0.014), seg=6, rings=4) for a in (k * PI / 5 for k in range(10))])      # a laurel wreath, from the race
    d('blue', lambda q: q.cyl(V(0, -0.56, 0.12), 0.07, 0.15, r2=0.09, seg=16))
    d('steel', lambda q: K.torus(q, V(0, -0.56, 0.195), 0.088, 0.008, axis=Y, seg=16, ring=4, a0=0, a1=180))
    g = at_(c, 172)
    for s in (-1, 1):
        n = V(s, 0, 0.75).normalized()
        fr = g @ Matrix.Translation(V(s * 0.262, 0.0, 0.29)) @ K.frame_at(V(0, 0, 0), n).to_3x3().to_4x4()
        onto(p, 'white', lambda q: q.cyl(V(0, 0, 0.006), 0.085, 0.014, seg=18), fr)
        words(p, 'red', '1', fr @ Matrix.Translation(V(0, 0, 0.0135)), 0.11, 0.008)
    # ----- the caretaker has just mopped
    def mop(d):
        d('oak', lambda q: q.cyl(V(-0.21, -0.12, 0.42), 0.012, 0.84, seg=6))
        d('white', lambda q: [q.tube([V(-0.21, -0.12, 0.09), V(-0.21 + 0.09 * math.cos(a), -0.12 + 0.09 * math.sin(a), 0.03), V(-0.21 + 0.13 * math.cos(a), -0.12 + 0.13 * math.sin(a), 0.008)], [0.02, 0.022, 0.014], seg=5) for a in (k * 0.9 for k in range(7))])
        d('khaki', lambda q: q.cyl(V(0, 0, 0.715), 0.082, 0.05, seg=16, bev=0.012).box(V(-0.06, -0.14, 0.69), V(0.06, -0.04, 0.703), 0.004))
        d('black', lambda q: q.tube([V(-0.03, -0.09, 0.58), V(0, -0.1, 0.588), V(0.03, -0.09, 0.58)], [0.014, 0.018, 0.014], seg=5))
        d('brass', lambda q: K.torus(q, V(0.1, -0.08, 0.3), 0.03, 0.006, axis=Y, seg=10, ring=4))
    o = V(-3.85, -2.38, ZL)
    kid('caretaker', 'khaki', 'denim', o, -58, 'grey', 'short', ((-0.2, -0.1, 0.44), (-0.12, -0.13, 0.32)), mop, R.host_at(YARD, o.x, o.y), 0.86)
    c = V(-4.05, -0.5, ZL)

    def board(q):
        for s in (-1, 1):
            q.box(V(-0.15, -0.008, 0), V(0.15, 0.008, 0.46), 0.006, Matrix.Translation(V(0, s * 0.1, 0)) @ Matrix.Rotation(s * 0.2, 4, 'X'))
    p, d = on(R.host_at(YARD, c.x, c.y), 'just_mopped', 'yellow', c, (0.17, 0.165), 0.45, board, -78)
    fr = at_(c, -78) @ Matrix.Translation(V(0, -0.1, 0)) @ Matrix.Rotation(-0.2, 4, 'X')
    for s, z, h in (('PAS', 0.36, 0.085), ('GEDWEILD', 0.24, 0.05)):
        words(p, 'ink', s, fr @ facing(V(0, -0.0095, z), -Y), h, 0.003, fit=0.26)


# ===================================================================== the yard =====================================================================
def skeleton(d, arms):
    d('bone', lambda q: (q.blob(V(0, -0.005, 0.63), (0.078, 0.08, 0.085), seg=13, rings=8), q.box(V(-0.045, -0.08, 0.54), V(0.045, -0.01, 0.575), 0.012), q.tube([V(0, 0.02, 0.56), V(0, 0.03, 0.4), V(0, 0.02, 0.26)], [0.018] * 3, seg=6),
                         [K.torus(q, V(0, 0.0, 0.47 - 0.045 * i), 0.085 - 0.006 * i, 0.011, seg=14, ring=4) for i in range(4)], q.blob(V(0, 0.01, 0.265), (0.085, 0.045, 0.035), seg=10, rings=5), q.cyl(V(0, 0, 0.5), 0.014, 0.22, axis=X, seg=6)))
    d('bone', lambda q: [(q.tube([V(s * 0.1, 0, 0.5), V(s * 0.1, 0, 0.5).lerp(V(*a), 0.5) + V(s * 0.02, 0, -0.02), V(*a)], [0.015, 0.012, 0.013], seg=5), q.blob(V(*a), (0.026,) * 3, seg=6, rings=4)) for s, a in zip((-1, 1), arms)])
    d('bone', lambda q: [(q.tube([V(s * 0.05, 0, 0.26), V(s * 0.055, -0.012, 0.14), V(s * 0.055, 0.0, 0.02)], [0.017, 0.013, 0.015], seg=5), q.blob(V(s * 0.056, -0.03, 0.016), (0.03, 0.06, 0.016), seg=7, rings=4)) for s in (-1, 1)])
    d('black', lambda q: ([q.blob(V(s * 0.03, -0.068, 0.64), (0.02, 0.016, 0.022), seg=8, rings=5) for s in (-1, 1)], q.blob(V(0, -0.08, 0.605), (0.009, 0.008, 0.012), seg=5, rings=4), [q.box(V(-0.031 + 0.02 * i, -0.0815, 0.548), V(-0.027 + 0.02 * i, -0.079, 0.57)) for i in range(4)]))


def yard():
    yo = BY - OUT
    # ----- the class, counted, at the place where one gathers: 1, 2, 3, 4 and one that nobody knows
    xs, y = (1.44, 1.97, 2.5), 3.28
    for i, (x, coat, legs, hair, st, dark) in enumerate(((xs[0], 'yellow', 'denim', 'hair_c', 'tails', True), (xs[1], 'red', 'khaki', 'hair_b', 'short', False), (xs[2], 'mint', 'plum', 'hair_d', 'long', False))):
        kid('in_line', coat, legs, V(x, y, ZL), 180, hair, st, ((-0.2, -0.03, 0.3), (0.2, -0.03, 0.3)), None, R.host_at(YARD, x, y), 0.6 + 0.03 * (i % 2), dark)
    c = V(3.03, y, ZL)
    p, d = on(R.host_at(YARD, c.x, c.y), 'one_too_many', 'bone', c, (0.17, 0.165), 0.735, lambda q: None, 180)
    skeleton(d, ((-0.17, -0.08, 0.62), (0.18, -0.03, 0.32)))
    d('red', lambda q: K.pillow(q, V(0, 0.09, 0.4), (0.2, 0.11, 0.24), n=7))

    def clip_(d):
        d('white', lambda q: q.box(V(-0.17, -0.2, 0.36), V(0.0, -0.185, 0.6), 0.004, Matrix.Translation(V(0, 0, 0))))
        d('oak_b', lambda q: q.box(V(-0.18, -0.185, 0.35), V(0.01, -0.175, 0.62), 0.004))
        d('blue', lambda q: q.prism([V(-0.014, -0.115, 0.52), V(0.014, -0.115, 0.52), V(0.02, -0.14, 0.34), V(0, -0.142, 0.31), V(-0.02, -0.14, 0.34)], -Y * 0.01))
        d('grey', lambda q: q.blob(V(0, -0.088, 0.585), (0.05, 0.022, 0.018), seg=8, rings=4))
    o = V(0.86, 3.3, ZL)
    kp = kid('head_teacher', 'dark', 'dark', o, 180 - 62, 'grey', 'short', ((-0.09, -0.17, 0.38), (0.2, -0.2, 0.5)), clip_, R.host_at(YARD, o.x, o.y), 0.88)
    g = at_(o, 180 - 62, 0.88 / 0.72)
    words(kp, 'ink', '1 2 3', g @ facing(V(-0.085, -0.2015, 0.54), -Y), 0.05)
    words(kp, 'red', '4 ?', g @ facing(V(-0.085, -0.2015, 0.45), -Y), 0.07)
    c = V(3.31, 2.935, ZL)
    p, d = on(R.host_at(YARD, c.x, c.y), 'assembly_point', 'steel', c, (0.17, 0.17), 1.0, lambda q: q.cyl(V(0, 0, 0.5), 0.02, 1.0, seg=8).cyl(V(0, 0, 0.015), 0.11, 0.03, seg=16), 180)
    d('green', lambda q: q.box(V(-0.26, -0.035, 0.62), V(0.26, -0.018, 0.98), 0.008))
    words(p, 'white', 'VERZAMEL', at_(c, 180) @ facing(V(0, -0.036, 0.88), -Y), 0.075, 0.004, fit=0.46)
    words(p, 'white', 'PLAATS', at_(c, 180) @ facing(V(0, -0.036, 0.75), -Y), 0.085, 0.004, fit=0.44)
    # ----- the sandpit: warm cakes
    c = V(-0.98, 3.24, ZL)

    def pit(q):
        for a, b, e, f in ((-0.72, 0.72, -0.44, -0.36), (-0.72, 0.72, 0.36, 0.44), (-0.72, -0.64, -0.37, 0.37), (0.64, 0.72, -0.37, 0.37)):
            q.box(V(a, e, 0), V(b, f, 0.19), 0.012)
    p, d = on(R.host_at(YARD, -0.98, 3.24), 'sandpit', 'oak', c, (0.72, 0.44), 0.18, pit, 180, at=(0.0, -0.3, 0.18))
    anchor(R.host_at(YARD, -1.4, 3.2), V(-1.4, 3.2, 1.58), Z)
    pit_ = p
    d('sand', lambda q: q.box(V(-0.66, -0.38, 0.02), V(0.66, 0.38, 0.15)).blob(V(0.02, 0.0, 0.14), (0.16, 0.13, 0.05), seg=12, rings=6))
    d('lava', lambda q: K.blend(q, [(V(0.14, 0.3, 0.15), (0.26, 0.14, 0.055)), (V(-0.04, 0.2, 0.15), (0.16, 0.1, 0.04)), (V(0.3, 0.16, 0.15), (0.1, 0.1, 0.035))], 0.04))
    d('lava', lambda q: [q.cyl(V(x, y, 0.2), 0.05, 0.06, r2=0.04, seg=10) for x, y in ((0.0, -0.2), (0.12, -0.27), (-0.12, -0.26))])
    d('red', lambda q: q.blob(V(0.0, -0.2, 0.235), (0.014,) * 3))
    for s, coat, hair, st, dark, arms in ((-1, 'pink', 'hair_b', 'tails', False, ((-0.12, -0.2, 0.18), (0.1, -0.22, 0.24))), (1, 'green', 'hair_c', 'short', True, ((-0.1, -0.2, 0.3), (0.12, -0.2, 0.32)))):
        o = at_(c, 180) @ V(s * 0.43, 0.02, 0.18 + GAP)
        p, d, H = sitter(pit_, 'toddler', coat, o, 180 + s * 24, 0.0, lambda q: None, coat, 0.82, (0.17, 0.17), dark=dark, legs='out', trousers='denim', hair=hair, style=st, arms=arms)
        if s < 0:
            d('blue', lambda q: q.cyl(V(0.1, -0.24, 0.19), 0.045, 0.07, r2=0.055, seg=10))
        else:
            d('steel', lambda q: q.cyl(V(0, -0.2, 0.26), 0.09, 0.012, seg=16))
            d('lava', lambda q: q.cyl(V(0, -0.2, 0.29), 0.06, 0.05, r2=0.05, seg=12))
            d('white', lambda q: q.cyl(V(0, -0.2, 0.345), 0.01, 0.07, seg=5))
            d('lamp', lambda q: q.blob(V(0, -0.2, 0.39), (0.011, 0.011, 0.018), seg=5, rings=4))
    # ----- a smoke-free yard, under the smoke
    def plate(nm, m, x, z, w, h, lines, host, mc=0.0, dx=0.0):
        f = solid(V(x - w / 2, yo + GAP, z - h / 2), V(x + w / 2, yo + 0.16, z + h / 2), lambda q: q.box(V(x - w / 2, yo + 0.05, z - h / 2), V(x + w / 2, yo + 0.07, z + h / 2), 0.006))
        p = part(nm, m, f, mc)
        for m2, s, dz, hh in lines:
            words(p, m2, s, facing(V(x + dx, yo + 0.0715, z + dz), Y), hh, 0.004, fit=w - 0.3)
        xs_ = -(w / 2 - 0.1)
        deco(p, 'steel', Shape().cyl(V(x + xs_, yo + 0.08, z), 0.045, 0.15, axis=Y, seg=10))
        scr(p, V(x + xs_, yo + 0.16, z), Y, True, mc)
        anchor(host, V(x + dx, yo, z), Y, mc)
        return p
    p = plate('smoke_free', 'white', -2.75, 3.15, 0.98, 0.52, (('ink', 'ROOKVRIJ', 0.12, 0.12), ('ink', 'SCHOOLPLEIN', -0.1, 0.09)), F['a'], dx=0.1)
    p = plate('no_football', 'yellow', 2.3, 2.9, 1.1, 0.5, (('ink', 'HIER NIET', 0.11, 0.12), ('ink', 'VOETBALLEN', -0.11, 0.115)), F['c'], 0.1, dx=0.1)
    q = Shape()                                                      # on a chalked goal
    for a, b, c_, d_ in ((1.42, 1.47, 1.85, 3.5), (3.13, 3.18, 1.85, 3.5), (1.42, 3.18, 3.45, 3.5)):
        n = 6
        for i in range(n):
            u0, u1 = (a, b) if c_ < 3 else (a + (b - a) * i / n, a + (b - a) * (i + 1) / n)
            v0, v1 = (c_ + (d_ - c_) * i / n, c_ + (d_ - c_) * (i + 1) / n) if c_ < 3 else (c_, d_)
            R.quad(q, [V(u0, yo + 0.005, v0), V(u1, yo + 0.005, v0), V(u1, yo + 0.005, v1), V(u0, yo + 0.005, v1)], Y)
    decal(deco(F['c'], 'chalk', q))
    # ----- hopscotch, as far as 7
    host = R.host_at(YARD, -3.2, 3.2)
    q = Shape()
    n = 0
    for k, cells in enumerate(((0,), (0,), (-1, 1), (0,), (-1, 1))):
        for e in cells:
            n += 1
            x, yy = -4.15 + 0.31 * k, 3.33 + e * 0.155
            for a, b, c_, d_ in ((-0.15, 0.15, -0.15, -0.135), (-0.15, 0.15, 0.135, 0.15), (-0.15, -0.135, -0.135, 0.135), (0.135, 0.15, -0.135, 0.135)):
                R.quad(q, [V(x + a, yy + c_, 1.5835), V(x + b, yy + c_, 1.5835), V(x + b, yy + d_, 1.5835), V(x + a, yy + d_, 1.5835)], Z)
            words(host, 'chalk', str(n), K.frame(V(x, yy, 1.582), Y, -X, Z), 0.15, 0.004, 0.002)
    decal(deco(host, 'chalk', q))
    o = V(-2.35, 3.33, ZL)
    kid('hopping', 'blue', 'red', o, 115, 'hair', 'short', ((-0.26, -0.02, 0.52), (0.26, -0.02, 0.52)), None, R.host_at(YARD, o.x, o.y), 0.6)
    # ----- on the ledge: whatever was ever kicked up there, and the bell in its gable
    zt = WT + 0.166 + GAP
    for nm, m, x, host, r, mc in (('football', 'white', -2.35, 'a', 0.17, 0), ('playground_ball', 'orange', -0.35, 'a', 0.17, 0.1)):
        p, d = on(CAPS[host], nm, m, V(x, 2.48, zt), (0.17, 0.17), 0.33, lambda q: _blob(q, V(0, 0, 0.17), (0.17,) * 3, 18, 12), mc=mc)
        if m == 'white':
            d('black', lambda q: [q.cyl(V(math.cos(a) * math.cos(b) * 0.162, math.sin(a) * math.cos(b) * 0.162, 0.17 + math.sin(b) * 0.162), 0.055, 0.02, axis=V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)), seg=5) for b, ks, o_ in ((0.5, 5, 0), (-0.5, 5, 0.6), (1.57, 1, 0)) for a in (o_ + k * 2 * PI / ks for k in range(ks))])
        else:
            d('white', lambda q: [K.torus(q, V(0, 0, 0.17), 0.168, 0.012, axis=V(math.cos(a), math.sin(a), 0), seg=20, ring=4) for a in (0.3, 1.87)])
    x0, x1, y0, y1 = 1.5, 3.1, 2.28, 2.66
    f = Fine()
    f.px.box(V(x0, y0, zt), V(x1, y1, zt + 0.5), 0)
    f.px.box(V(x0 + 0.3, y0 + 0.002, zt + 0.498), V(x1 - 0.3, y1 - 0.002, zt + 0.86), 0)

    def gable(q):
        q.box(V(x0, y0, zt), V(x1, y1, zt + 0.5)).box(V(x0 + 0.3, y0, zt + 0.499), V(x1 - 0.3, y1, zt + 0.86))
    f.look(gable)
    p = gb = part('gable', 'brick', f)
    for yy, n, ex in ((y0, -Y, X), (y1, Y, X)):
        R.masonry(B, p, V(x0, yy, 0), ex, x1 - x0, n, zt, zt + 0.5, 0.24, 0.1, ('brick_b', 'brick_c'), 'mortar', 0.35, None, 0.01, 8)
        R.masonry(B, p, V(x0 + 0.3, yy, 0), ex, x1 - x0 - 0.6, n, zt + 0.5, zt + 0.86, 0.24, 0.1, ('brick_b', 'brick_c'), 'mortar', 0.35, None, 0.01, 9)
    deco(p, 'trim', Shape().box(V(x0 - 0.03, y0 - 0.03, zt + 0.5), V(x0 + 0.3, y1 + 0.03, zt + 0.55), 0.01).box(V(x1 - 0.3, y0 - 0.03, zt + 0.5), V(x1 + 0.03, y1 + 0.03, zt + 0.55), 0.01).box(V(x0 + 0.27, y0 - 0.03, zt + 0.86), V(x1 - 0.27, y1 + 0.03, zt + 0.91), 0.01))
    xm = (x0 + x1) / 2
    o = V(xm, y0 - 0.002, zt + 0.5)
    deco(p, 'trim', K.torus(Shape(), o, 0.26, 0.03, axis=Y, seg=99, ring=8))
    decal(deco(p, 'white', Shape().cyl(o - Y * 0.005, 0.25, 0.02, axis=Y, seg=28)))
    q = Shape()
    for k in range(12):
        a = k * PI / 6
        q.box(V(-0.01, -0.02, 0.19), V(0.01, -0.017, 0.23), 0, Matrix.Translation(o) @ Matrix.Rotation(a, 4, 'Y'))
    q.box(V(-0.014, -0.025, -0.02), V(0.014, -0.02, 0.2), 0, Matrix.Translation(o) @ Matrix.Rotation(-10 * D2R, 4, 'Y')).box(V(-0.018, -0.025, -0.02), V(0.018, -0.02, 0.13), 0, Matrix.Translation(o) @ Matrix.Rotation(-155 * D2R, 4, 'Y'))
    decal(deco(p, 'black', q))
    deco(p, 'trim', Shape().box(V(x0 + 0.05, y1 - 0.01, zt + 0.1), V(x1 - 0.05, y1 + 0.03, zt + 0.42), 0.008))
    words(p, 'door', 'DE PAPEGAAI', facing(V(xm, y1 + 0.031, zt + 0.26), Y), 0.19, 0.007, fit=1.36)
    for x, mc in ((x0 + 0.14, 0), (x1 - 0.14, 0.1)):
        scr(p, V(x, y0, zt + 0.25), -Y, not mc, mc)
    anchor(CAPS['b'], V(xm - 0.28, 2.47, WT + 0.166), Z)
    anchor(CAPS['b'], V(xm + 0.28, 2.47, WT + 0.166), Z, 0.1)
    zb = zt + 0.91 + GAP

    def turret(q):
        for s in (-1, 1):
            q.box(V(s * 0.26 - 0.04, -0.06, 0), V(s * 0.26 + 0.04, 0.06, 0.46), 0.008)
        q.box(V(-0.3, -0.12, 0), V(0.3, 0.12, 0.05), 0.008)
    p, d = on(gb, 'bell_turret', 'trim', V(xm, 2.47, zb), (0.3, 0.17), 0.52, turret, at=False)
    scr(p, V(xm + 0.26, 2.47 - 0.17, zb + 0.31), -Y, True)
    d('trim', lambda q: q.box(V(0.21, -0.17, 0.25), V(0.31, 0.0, 0.37), 0.012))
    d('door', lambda q: q.prism([V(-0.38, -0.18, 0.45), V(0.38, -0.18, 0.45), V(0.12, -0.18, 0.62), V(-0.12, -0.18, 0.62)], Y * 0.36, 0.01))
    d('brass', lambda q: q.lathe([(0.15, 0.12), (0.14, 0.15), (0.1, 0.24), (0.085, 0.34), (0.04, 0.39), (0, 0.39)], seg=18).blob(V(0.02, 0, 0.11), (0.03,) * 3, seg=8, rings=5))
    o = V(xm, 2.47, zb + 0.52 + GAP)
    p, d = on(p, 'parrot', 'parrot', o, (0.17, 0.17), 0.56, lambda q: K.blend(q, [(V(0, 0.02, 0.27), (0.085, 0.09, 0.13)), (V(0, -0.02, 0.43), (0.07, 0.07, 0.07)), (V(0, 0.1, 0.14), (0.04, 0.04, 0.12))], 0.032), -24, at=(0, 0, 0.5))
    d('trim', lambda q: q.box(V(-0.13, -0.1, 0.0), V(0.13, 0.1, 0.11), 0.01))
    d('blue', lambda q: [q.blob(V(s * 0.085, 0.05, 0.25), (0.025, 0.075, 0.12), seg=9, rings=6) for s in (-1, 1)])
    d('yellow', lambda q: [q.blob(V(s * 0.09, 0.02, 0.31), (0.024, 0.05, 0.05), seg=8, rings=5) for s in (-1, 1)])
    d('white', lambda q: [q.blob(V(s * 0.045, -0.055, 0.445), (0.028, 0.025, 0.03), seg=9, rings=6) for s in (-1, 1)])
    d('black', lambda q: ([q.blob(V(s * 0.056, -0.075, 0.45), (0.011,) * 3, seg=6, rings=4) for s in (-1, 1)], q.blob(V(0, -0.1, 0.42), (0.024, 0.04, 0.036), seg=8, rings=5)))
    d('white', lambda q: (q.blob(V(-0.3, -0.06, 0.52), (0.2, 0.02, 0.09), seg=20, rings=8), q.prism([V(-0.16, -0.05, 0.5), V(-0.2, -0.05, 0.44), V(-0.09, -0.06, 0.43)], -Y * 0.015)))
    words(p, 'red', 'VRIJ!', at_(o, -24) @ facing(V(-0.3, -0.082, 0.52), -Y), 0.11, 0.006)
    # a drainpipe
    f = solid(V(0.52, yo + GAP, FZ + 0.1), V(0.86, yo + 0.17, WT - 0.06), lambda q: q.cyl(V(0.69, yo + 0.09, (FZ + WT) / 2), 0.05, WT - FZ - 0.16, seg=12).box(V(0.54, yo + 0.01, WT - 0.32), V(0.84, yo + 0.17, WT - 0.06), 0.02))
    p = part('drainpipe', 'steel', f, 0.1)
    deco(p, 'iron', Shape().box(V(0.6, yo + GAP, 3.4), V(0.78, yo + 0.155, 3.45), 0.004).box(V(0.6, yo + GAP, 2.0), V(0.78, yo + 0.155, 2.05), 0.004))
    scr(p, V(0.69, yo + 0.17, 3.95), Y, True, 0.1)
    anchor(F['b'], V(0.69, yo, 2.95), Y, 0.1)


# ===================================================================== the ants' school =====================================================================
def ant(d, fr=None, arms=((-0.17, -0.12, 0.26), (0.17, -0.12, 0.26)), turn=0.0, nod=0.0, sit=False):
    """An ant on its hind legs, 0.5 high without its feelers, looking to -y. Returns the frame of its head."""
    fr = fr or Matrix.Identity(4)
    H = fr @ Matrix.Translation(V(0, -0.015, 0.41)) @ Matrix.Rotation(turn * D2R, 4, 'Z') @ Matrix.Rotation(nod * D2R, 4, 'X')
    I = lambda fn, f=fr: (lambda q: into(q, fn, f))  # noqa: E731

    def body(q):
        q.blob(V(0, 0.05, 0.14), (0.088, 0.1, 0.12), seg=12, rings=8).blob(V(0, 0.0, 0.29), (0.05, 0.048, 0.065), seg=10, rings=6)
        for s, a in zip((-1, 1), arms):
            q.tube([V(s * 0.04, 0, 0.32), V(s * 0.05, 0, 0.3).lerp(V(*a), 0.5) + V(s * 0.03, 0.02, -0.02), V(*a)], [0.017, 0.014, 0.014], seg=5).blob(V(*a), (0.021,) * 3, seg=6, rings=4)
            q.tube([V(s * 0.04, 0, 0.27), V(s * 0.13, 0.01, 0.23), V(s * 0.085, -0.06, 0.19)], [0.015, 0.012, 0.012], seg=5)
            q.tube([V(s * 0.05, 0.03, 0.1), V(s * 0.085, -0.03 - 0.12 * sit, 0.1), V(s * 0.08, -0.03 - 0.13 * sit, 0.01)], [0.018, 0.015, 0.015], seg=5).blob(V(s * 0.08, -0.05 - 0.13 * sit, 0.012), (0.024, 0.045, 0.014), seg=7, rings=4)
    d('ant', I(body))
    d('ant', I(lambda q: (q.blob(V(0, 0, 0), (0.088, 0.08, 0.08), seg=12, rings=8), [q.tube([V(s * 0.035, -0.03, 0.065), V(s * 0.07, -0.05, 0.14), V(s * 0.11, -0.09, 0.15)], [0.009, 0.008, 0.011], seg=5) for s in (-1, 1)]), H))
    d('white', I(lambda q: [q.blob(V(s * 0.036, -0.066, 0.015), (0.027, 0.02, 0.03), seg=9, rings=6) for s in (-1, 1)], H))
    d('black', I(lambda q: [q.blob(V(s * 0.034, -0.084, 0.015), (0.011,) * 3, seg=6, rings=4) for s in (-1, 1)], H))
    return H


def soil_life():
    den = lambda host, name, m, c, hx, z, look, turn, h=0.52: K.den(B, host, name, m, c, hx, z, look, turn, h, GAP)  # noqa: E731
    zf = 0.632
    fl, fr = R.host_at(SOIL, -2, -2), R.host_at(SOIL, 2, -2)
    y = GY0 + 0.24
    # ----- in front, left: the register
    x0 = GX0 + 1.3
    p, g, d = den(fl, 'register', 'board', V(x0 + 0.36, y + 0.06, zf), 0.26, 0.19, lambda q: q.box(V(-0.24, 0.0, 0.1), V(0.24, 0.03, 0.54), 0.006), 0, 0.55)
    d('oak', lambda q: (q.box(V(-0.26, -0.01, 0.08), V(0.26, 0.035, 0.11), 0.004), [q.tube([V(s * 0.2, 0.02, 0.1), V(s * 0.22, 0.02, 0.0)], [0.014] * 2, seg=5) for s in (-1, 1)], q.cyl(V(0, -0.1, 0.19), 0.045, 0.16, axis=Y, seg=10)))
    for i in range(6):
        words(p, 'chalk', 'MIER', g @ facing(V(-0.115 + 0.225 * (i % 2), -0.001, 0.45 - 0.085 * (i // 2)), -Y), 0.066, 0.003, fit=0.2)
    p, g, d = den(fl, 'ant_teacher', 'ant', V(x0 + 0.94, y, zf), 0.17, 0.2, lambda q: None, -10)
    H = ant(d, None, ((-0.28, -0.05, 0.42), (0.13, -0.15, 0.27)))
    d('oak', lambda q: q.cyl(V(-0.36, -0.05, 0.47), 0.009, 0.26, axis=V(-1, 0.1, 0.5), seg=5))
    d('steel', lambda q: into(q, lambda s: [K.torus(s, V(e * 0.036, -0.09, 0.015), 0.032, 0.005, axis=Y, seg=12, ring=4) for e in (-1, 1)], H))
    d('red', lambda q: q.box(V(0.05, -0.2, 0.2), V(0.19, -0.17, 0.33), 0.006))
    for k, m in enumerate(('pink', 'mint')):
        p, g, d = den(fl, 'ant_pupil', m, V(x0 + 1.455 + 0.53 * k, y, zf), 0.17, 0.18, lambda q: q.box(V(-0.115, -0.24, 0), V(0.115, -0.08, 0.16), 0.01), 10, 0.52)
        d('white', lambda q: q.box(V(-0.08, -0.22, 0.16), V(0.08, -0.12, 0.168)))
        ant(d, Matrix.Translation(V(0, 0.04, 0.0)), ((-0.12, -0.03, 0.55), (0.12, -0.12, 0.2)) if k == 0 else ((-0.12, -0.12, 0.2), (0.12, -0.03, 0.55)))
    # ----- in front, right: lunch, and it isn't theirs
    x0 = -0.45 + 0.75
    p, g, d = den(fr, 'apple_lifter', 'ant', V(x0 + 0.45, y, zf), 0.2, 0.2, lambda q: None, 6, 0.54)
    ant(d, None, ((-0.13, -0.03, 0.5), (0.13, -0.03, 0.5)), nod=-8)
    d('red', lambda q: q.blob(V(0, -0.03, 0.56), (0.13, 0.1, 0.045), seg=12, rings=6))
    d('cream', lambda q: q.cyl(V(0, -0.03, 0.535), 0.09, 0.04, seg=12))

    def crumbs(q):
        q.box(V(-0.33, -0.15, 0.24), V(0.33, 0.12, 0.29), 0.015).box(V(-0.33, -0.14, 0.33), V(0.33, 0.13, 0.38), 0.015)
    p, g, d = den(fr, 'sandwich', 'card', V(x0 + 1.18, y, zf), 0.34, 0.2, crumbs, -2, 0.46)
    d('yellow', lambda q: q.box(V(-0.35, -0.17, 0.288), V(0.34, 0.12, 0.312), 0.004))
    d('sponge', lambda q: q.tube([V(-0.33 + 0.066 * i, -0.17 - 0.015 * (i % 2), 0.32 + 0.014 * (i % 2)) for i in range(11)], [0.018] * 11, seg=5))
    for s in (-1, 1):
        ant(d, Matrix.Translation(V(s * 0.2, -0.08, 0)) @ Matrix.Scale(0.58, 4), ((-0.1, -0.02, 0.4), (0.1, -0.02, 0.4)), nod=0)
    p, g, d = den(fr, 'forbidden', 'white', V(x0 + 1.86, y, zf), 0.2, 0.18, lambda q: q.box(V(-0.2, 0.0, 0.14), V(0.2, 0.02, 0.6), 0.006), 0, 0.6)
    d('oak', lambda q: (q.cyl(V(0, 0.0, 0.08), 0.016, 0.16, seg=6), q.box(V(-0.12, -0.07, 0), V(0.12, 0.07, 0.03), 0.006)))
    d('steel', lambda q: (K.torus(q, V(0.0, -0.003, 0.42), 0.075, 0.014, axis=Y, seg=16, ring=5), K.bar(q, V(0.05, -0.003, 0.36), V(0.12, -0.003, 0.28), 0.02, 0.012)))      # a magnifying glass
    d('red', lambda q: (K.torus(q, V(0, -0.008, 0.385), 0.155, 0.014, axis=Y, seg=20, ring=5), K.bar(q, V(-0.11, -0.012, 0.49), V(0.11, -0.012, 0.28), 0.024, 0.012)))
    words(p, 'ink', 'VERBODEN', g @ facing(V(0, -0.001, 0.19), -Y), 0.058, 0.003, fit=0.36)
    # ----- on the right: a lunchbox from 1997, and what became of it
    hr = R.host_at(SOIL, 3, 0)
    xr = GX1 - 0.24
    p, g, d = den(hr, 'lunchbox', 'blue', V(xr, 0.13, zf), 0.3, 0.17, lambda q: (q.box(V(-0.3, -0.16, 0), V(0.3, 0.14, 0.2), 0.03), q.box(V(-0.3, 0.12, 0.19), V(0.3, 0.16, 0.5), 0.02)), 90, 0.46)
    d('white', lambda q: q.box(V(-0.2, -0.17, 0.05), V(0.08, -0.155, 0.16), 0.003))
    words(p, 'ink', '1997', g @ facing(V(-0.06, -0.171, 0.105), -Y), 0.075, 0.003)
    d('mould', lambda q: K.blend(q, [(V(-0.14, 0, 0.22), (0.1, 0.09, 0.12)), (V(0.02, 0.02, 0.24), (0.1, 0.09, 0.16)), (V(0.17, 0, 0.2), (0.09, 0.08, 0.1))], 0.035))
    d('white', lambda q: [q.blob(V(a, -0.085, z), (0.026,) * 3, seg=8, rings=5) for a, z in ((-0.17, 0.27), (-0.11, 0.27), (-0.01, 0.33), (0.05, 0.33), (0.14, 0.24), (0.2, 0.24))])
    d('black', lambda q: [q.blob(V(a, -0.108, z), (0.011,) * 3, seg=6, rings=4) for a, z in ((-0.165, 0.27), (-0.105, 0.27), (-0.005, 0.33), (0.055, 0.33), (0.145, 0.24), (0.205, 0.24))])
    p, g, d = den(hr, 'mould_mayor', 'mould', V(xr, -0.38, zf), 0.17, 0.19, lambda q: K.blend(q, [(V(0, 0, 0.13), (0.1, 0.09, 0.13)), (V(0, 0, 0.28), (0.075, 0.07, 0.08))], 0.035), 84, 0.42)
    d('white', lambda q: [q.blob(V(s * 0.032, -0.065, 0.3), (0.025,) * 3, seg=8, rings=5) for s in (-1, 1)])
    d('black', lambda q: ([q.blob(V(s * 0.034, -0.087, 0.3), (0.011,) * 3, seg=6, rings=4) for s in (-1, 1)], q.cyl(V(0, 0, 0.365), 0.095, 0.014, seg=16), q.cyl(V(0, 0, 0.41), 0.062, 0.09, seg=14)))
    d('brass', lambda q: (K.torus(q, V(0, -0.02, 0.2), 0.09, 0.009, axis=V(0, 0.55, 1), seg=16, ring=4), q.cyl(V(0, -0.105, 0.15), 0.026, 0.01, axis=Y, seg=10)))
    # ----- behind, left: the library, where they devour books
    y, bl, br = GY1 - 0.24, R.host_at(SOIL, -2, 2), R.host_at(SOIL, 2, 2)
    x1 = -0.454 - 0.6

    def worm(d, c, h, bend, m='worm', glasses=True):
        c = V(*c)
        top = c + V(bend * 0.2, -0.05, h)
        d(m, lambda q: q.tube(*K.flowing([c, c + V(bend * 0.5, 0.03, h * 0.35), c + V(-bend * 0.3, 0.02, h * 0.75), top], [0.045, 0.048, 0.045, 0.05], 4), seg=9).blob(top, (0.055, 0.055, 0.05), seg=10, rings=6))
        d('white', lambda q: [q.blob(top + V(s * 0.024, -0.042, 0.012), (0.018,) * 3, seg=7, rings=5) for s in (-1, 1)])
        d('black', lambda q: [q.blob(top + V(s * 0.024, -0.058, 0.012), (0.008,) * 3, seg=5, rings=4) for s in (-1, 1)])
        if glasses:
            d('dark', lambda q: [K.torus(q, top + V(s * 0.026, -0.055, 0.012), 0.024, 0.004, axis=Y, seg=10, ring=4) for s in (-1, 1)])
        return top

    def shelf(q):
        for z in (0.0, 0.27, 0.54):
            q.box(V(-0.36, -0.1, z), V(0.36, 0.12, z + 0.025), 0.004)
        for a in (-0.36, 0.34):
            q.box(V(a, -0.1, 0), V(a + 0.02, 0.12, 0.56), 0.004)
    p, g, d = den(bl, 'worm_library', 'oak_b', V(x1 - 0.62, y, zf), 0.37, 0.19, shelf, 180, 0.6)
    r = random.Random(4)
    bk = {m: Shape() for m in ('red', 'blue', 'green', 'yellow', 'plum')}
    for z in (0.025, 0.295):
        a = -0.33
        while a < 0.28:
            w, h = r.uniform(0.035, 0.06), r.uniform(0.15, 0.21)
            bk[r.choice(list(bk))].box(V(a, -0.07, z), V(a + w, 0.09, z + h), 0.004)
            a += w + 0.004
    for m, q in bk.items():
        deco(p, m, place(q, g))
    d('dark', lambda q: [q.cyl(V(a, -0.072, z), 0.016, 0.008, axis=Y, seg=8) for a, z in ((-0.26, 0.11), (-0.1, 0.13), (0.07, 0.1), (0.2, 0.12), (-0.2, 0.38), (0.02, 0.4), (0.16, 0.37))])      # read to bits
    d('cream', lambda q: q.box(V(-0.17, -0.105, 0.548), V(0.17, -0.09, 0.625), 0.003))
    words(p, 'ink', 'BIEB', g @ facing(V(0, -0.106, 0.587), -Y), 0.062, 0.004, fit=0.3)
    p, g, d = den(bl, 'bookworm', 'red', V(x1 - 1.33, y, zf), 0.22, 0.17, lambda q: [q.box(V(-0.17 + 0.01 * i, -0.13, 0.06 * i), V(0.17 - 0.012 * i, 0.12, 0.06 * i + 0.055), 0.006, at_((0, 0, 0), 5 * (i % 2))) for i in range(4)], 174, 0.5)
    t = worm(d, (0, 0.04, 0.23), 0.24, 0.08)
    d('white', lambda q: (q.box(V(-0.13, -0.17, 0.27), V(0.0, -0.155, 0.41), 0, Matrix.Rotation(0.12, 4, 'Z')), q.box(V(0.0, -0.17, 0.27), V(0.13, -0.155, 0.41), 0, Matrix.Rotation(-0.12, 4, 'Z'))))
    d('ink', lambda q: [q.box(V(s * 0.065 - 0.045, -0.176, z), V(s * 0.065 + 0.045, -0.172, z + 0.008)) for s in (-1, 1) for z in (0.3, 0.325, 0.35, 0.375)])
    p, g, d = den(bl, 'gourmet', 'plum', V(x1 - 1.865, y, zf), 0.2, 0.17, lambda q: q.box(V(-0.16, -0.14, 0.0), V(0.16, 0.1, 0.09), 0.01), 188, 0.44)
    d('white', lambda q: (q.box(V(-0.15, -0.145, 0.015), V(0.15, 0.09, 0.075), 0), q.cyl(V(0, -0.04, 0.095), 0.1, 0.01, seg=16)))
    worm(d, (0.05, 0.02, 0.09), 0.26, -0.07, glasses=False)
    d('steel', lambda q: q.cyl(V(-0.12, -0.1, 0.17), 0.007, 0.16, seg=5))
    words(p, 'ink', 'LEKKER BOEK', g @ facing(V(0, -0.1465, 0.045), -Y), 0.036, 0.001, fit=0.27)
    # ----- behind, right: what happened to last year's
    x1 = GX1 - 1.1

    def old(q):
        q.lathe([(0.36, 0.0), (0.27, 0.1), (0.2, 0.24), (0.16, 0.34), (0.11, 0.33), (0.0, 0.25)], V(0, 0.02, 0), seg=14, smooth=False)
    p, g, d = den(br, 'last_years_volcano', 'mount_b', V(x1 - 0.5, y, zf), 0.36, 0.19, old, 180, 0.4)
    d('soot', lambda q: q.cyl(V(0.0, 0.02, 0.3), 0.125, 0.04, seg=12))
    d('smoke_b', lambda q: [q.blob(V(0.02 * (-1) ** i, 0.02, 0.36 + 0.07 * i), (0.05 - 0.008 * i,) * 3, seg=8, rings=5) for i in range(3)])
    d('white', lambda q: q.box(V(-0.2, -0.29, 0.09), V(0.2, -0.275, 0.26), 0.004, Matrix.Rotation(0.12, 4, 'Y')))
    words(p, 'red', 'PROEF 6', g @ Matrix.Rotation(0.12, 4, 'Y') @ facing(V(0, -0.291, 0.175), -Y), 0.085, 0.004, fit=0.35)
    p, g, dk = R.in_den(B, br, 'mole_archaeologist', 'mole', V(x1 - 1.2, y, zf), 0.2, 200, 0.86, arms=((-0.16, -0.12, 0.3), (0.12, -0.14, 0.24)), eyes=None, belly='khaki')
    dk('orange', lambda q: into(q, lambda s: s.blob(V(0, 0.01, 0.05), (0.112, 0.105, 0.065), seg=14, rings=7).cyl(V(0, 0, 0.045), 0.135, 0.012, seg=16), Matrix.Translation(V(0, -0.01, 0.47))))
    dk('lamp', lambda q: q.cyl(V(0, -0.12, 0.545), 0.03, 0.03, axis=Y, seg=10))
    dk('oak', lambda q: q.cyl(V(-0.17, -0.14, 0.32), 0.01, 0.22, axis=V(0.2, -0.3, 1), seg=5))
    dk('pale', lambda q: q.cyl(V(-0.15, -0.17, 0.44), 0.022, 0.06, axis=V(0.2, -0.3, 1), r2=0.03, seg=8))
    p, g, d = den(br, 'keep_quiet', 'white', V(x1 - 1.86, y, zf), 0.26, 0.18, lambda q: q.box(V(-0.25, -0.02, 0.26), V(0.25, 0.0, 0.56), 0.006), 180, 0.57)
    d('oak', lambda q: (q.cyl(V(0, 0.0, 0.14), 0.016, 0.28, seg=6), q.box(V(-0.12, -0.07, 0), V(0.12, 0.07, 0.03), 0.006)))
    words(p, 'ink', 'NIET', g @ facing(V(0, -0.021, 0.48), -Y), 0.085, 0.004, fit=0.4)
    words(p, 'ink', 'DOORVERTELLEN', g @ facing(V(0, -0.021, 0.36), -Y), 0.05, 0.003, fit=0.44)


def parents_evening():
    """The deepest room: four thousand children, one parent."""
    z = G1 + GAP
    n = lambda x, y=0: R.host_at(SLAB, x, y)  # noqa: E731
    c = V(0.15, 0.1, z)

    def throne(q):
        q.box(V(-0.22, -0.12, 0), V(0.22, 0.2, 0.12), 0.02).box(V(-0.2, 0.14, 0.1), V(0.2, 0.22, 0.6), 0.03)
    p, d = on(n(0.15), 'queen_ant', 'red', c, (0.24, 0.24), 0.7, throne, at=(0, 0.0, 0.66))
    d('brass', lambda q: ([q.blob(V(s * 0.2, 0.18, 0.62), (0.035,) * 3, seg=8, rings=5) for s in (-1, 1)], q.box(V(-0.235, -0.13, 0.0), V(0.235, 0.21, 0.03), 0.008)))
    H = ant(d, Matrix.Translation(V(0, 0, 0.1)) @ Matrix.Scale(1.12, 4), ((-0.18, -0.1, 0.22), (0.18, -0.1, 0.22)), sit=True)
    d('ant', lambda q: q.blob(V(0, 0.02, 0.24), (0.15, 0.13, 0.15), seg=14, rings=9))
    d('brass', lambda q: into(q, lambda s: (s.cyl(V(0, 0.0, 0.08), 0.06, 0.03, seg=12), [s.cyl(V(0.05 * math.cos(a), 0.05 * math.sin(a), 0.11), 0.014, 0.05, r2=0.002, seg=5) for a in (k * PI / 3 for k in range(6))]), H))
    d('plum', lambda q: K.torus(q, V(0, 0, 0.42), 0.075, 0.022, seg=16, ring=6))
    c = V(-0.62, -0.12, z)
    p, d = on(n(-0.62), 'class_teacher', 'oak', c, (0.24, 0.3), 0.52, lambda q: q.box(V(-0.24, -0.3, 0.17), V(0.24, -0.08, 0.2), 0.006).box(V(-0.22, -0.28, 0), V(-0.18, -0.1, 0.18)).box(V(0.18, -0.28, 0), V(0.22, -0.1, 0.18)), 55, at=(0, 0.12, 0.5))
    ant(d, Matrix.Translation(V(0, 0.12, 0)), ((-0.1, -0.24, 0.24), (0.13, -0.22, 0.27)))
    d('white', lambda q: q.box(V(-0.12, -0.27, 0.2), V(0.1, -0.12, 0.208), 0))
    c = V(1.1, 0.02, z)

    def reports(q):
        r = random.Random(3)
        for a, b, k in ((-0.2, 0.1, 22), (0.05, 0.12, 25), (0.28, 0.08, 17), (-0.12, -0.14, 19), (0.16, -0.13, 23)):
            for i in range(k):
                q.box(V(-0.1, -0.08, 0.028 * i), V(0.1, 0.08, 0.028 * i + 0.024), 0, at_(V(a + r.uniform(-0.012, 0.012), b + r.uniform(-0.012, 0.012), 0), r.uniform(-7, 7)))
    p, d = on(n(1.1), 'four_thousand_reports', 'white', c, (0.4, 0.26), 0.72, reports, at=(0.05, 0.12, 0.715))
    d('yellow', lambda q: [q.box(V(a - 0.06, b - 0.095, zz), V(a + 0.06, b - 0.085, zz + 0.05)) for a, b, zz in ((-0.12, -0.14, 0.4), (0.16, -0.13, 0.5), (0.28, 0.08, 0.3))])
    c = V(-1.45, 0.0, z)
    p, d = on(n(-1.45), 'parents_evening', 'white', c, (0.42, 0.17), 0.66, lambda q: q.box(V(-0.42, -0.01, 0.28), V(0.42, 0.012, 0.64), 0.006), 8)
    d('oak', lambda q: [(q.cyl(V(s * 0.34, 0.02, 0.32), 0.016, 0.64, seg=6), q.box(V(s * 0.34 - 0.05, -0.12, 0), V(s * 0.34 + 0.05, 0.13, 0.025), 0.006)) for s in (-1, 1)])
    g = at_(c, 8)
    words(p, 'red', 'OUDERAVOND', g @ facing(V(0, -0.011, 0.53), -Y), 0.105, 0.005, fit=0.76)
    words(p, 'ink', '4000 KINDEREN', g @ facing(V(0, -0.011, 0.42), -Y), 0.058, 0.003)
    words(p, 'ink', '1 MOEDER', g @ facing(V(0, -0.011, 0.33), -Y), 0.058, 0.003)
    c = V(1.85, 0.0, z)
    p, d = on(n(1.85), 'for_mama', 'oak', c, (0.24, 0.24), 0.42, lambda q: (q.box(V(-0.24, -0.2, 0.1), V(0.24, 0.2, 0.13), 0.006), [q.box(V(s * 0.21 - 0.02, e * 0.17 - 0.02, 0), V(s * 0.21 + 0.02, e * 0.17 + 0.02, 0.11)) for s in (-1, 1) for e in (-1, 1)]), 0, at=(0, 0.03, 0.42))
    d('red', lambda q: [K.heart(q, facing(V(-0.15 + 0.1 * (i % 4), -0.12 + 0.1 * (i // 4), 0.2 + 0.075 * (i // 4)), -Y), 0.05, 0.02, 12) for i in range(12)])
    d('white', lambda q: q.box(V(-0.2, -0.212, 0.0), V(0.2, -0.2, 0.1), 0.003))
    words(p, 'ink', 'VOOR MAMA', at_(c) @ facing(V(0, -0.213, 0.05), -Y), 0.055, 0.003, fit=0.36)


def gum():
    """The underside of every school."""
    r = random.Random(9)
    for (x0, x1, y0, y1), p in SLAB.items():
        q = {m: Shape() for m in ('pink', 'mint', 'yellow')}
        taken = [e.location for e in p.children if e.name.startswith('screw')]
        for i in range(16):
            x, y = r.uniform(x0 + 0.25, x1 - 0.25), r.uniform(y0 + 0.25, y1 - 0.25)
            if any(abs(t.x - x) < 0.24 and abs(t.y - y) < 0.24 for t in taken):
                continue
            a = r.uniform(0.07, 0.13)
            q[r.choice(('pink', 'pink', 'mint', 'yellow'))].blob(V(x, y, G0 - 0.012), (a, a * r.uniform(0.7, 1), 0.05), seg=10, rings=5).blob(V(x + a * 0.6, y + a * 0.3, G0 - 0.02), (a * 0.62, a * 0.62, 0.045), seg=8, rings=4)
        for m, s in q.items():
            if s.bm.faces:
                deco(p, m, s)
            else:
                s.bm.free()
    p = SLAB[GX0, -0.45, GY0, 0.4]
    deco(p, 'white', Shape().box(V(-3.55, -2.86, G0 - 0.075), V(-1.3, -2.38, G0), 0.012))
    words(p, 'red', 'KAUWGOM VERBODEN', K.frame(V(-2.425, -2.62, G0 - 0.076), X, -Y, -Z), 0.2, 0.008, fit=2.05)


ground()
P, F, CAPS = walls()
TABS, BOARDS = volcano()
lodgers()
lava_out()
pupils()
maker()
village()
grown_ups()
corridor()
yard()
soil_life()
parents_evening()
gum()

K.fewer_shades(K.FAMILIES + (('white', 'cream', 'pale', 'bone'), ('iron', 'dark')))
B.join()
if os.environ.get('NOBAKE') is None:
    print('faces nobody sees:', K.cull_hidden())
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.08, base=0.95, decal_ao=0.4, grain={'oak': ((5, 5, 5), 0.18), 'slab': ((1.4, 1.4, 6), 0.2), 'brick': ((3, 3, 3), 0.15), 'mount': ((6, 6, 6), 0.22)})
    print('meshes saved:', K.mix_colours(ROOT, 'classroom'))
B.save(ROOT, 'classroom')
