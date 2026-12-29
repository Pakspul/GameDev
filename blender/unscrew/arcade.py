"""The arcade cabinet for Unscrew: a game costs one coin, so the characters of Nova Run have walked off the screen for a tea break.

An upright machine from the early eighties on a cut-out piece of the arcade's floor. Nothing is static.

Builds the scene from scratch, saves blender/unscrew/arcade.blend and exports games/unscrew/real/arcade.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/arcade.py   (docs/UNSCREW-BLENDER.md)

On the glass only their outlines are left, with the trainee. In front of it they have tea on the coin they earned, with Snelle Henk, who
came over from the racing game; on the left the queue, with a granny in front since 1982, and a
piece of the building; on the right a gumball machine with a duck in it;
behind it the plug that somebody pulled for the kettle. In the machine a mouse winds the stars past by hand. Under the boards the
woodlice play pinball, and are the ball, and in the deepest room waits the final boss, whom nobody ever reached.

The cabinet itself is from the first version (it stood alone, with 42 parts). It's drawn in units of its own: cpart(), cdeco(), cscr() and
canchor() put it in the world, S times as big. How it comes apart: the coin plates hide the coin door's screws, the door the front
panel's, the glass the bezel's, the bezel the roll of stars; the joystick and the buttons hide those of the control panel. The sides
and the back hide the wooden frame, and what stands on something has a screw on top and hides one: people > cabinet > carpet > boards > soil.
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
from unscrew_kit import Fine, Shape, at_, bx, decal, facing, frame, into, place, solid  # noqa: E402
from unscrew_rooms import GAP, V, X, Y, Z  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1982)
PI, D2R = math.pi, math.pi / 180
FRONT, LEFT, RIGHT, BACK = -Y, -X, X, Y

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
    s, n = (6, 4) if r < 0.035 else (8, 5) if r < 0.06 else (9, 6) if r < 0.1 else (12, 7) if r < 0.16 else (99, 99)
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
    'carpet': ('#3a2f78', 1.0), 'side': ('#3a45b8', 0.45), 'art_a': ('#ff7a3d', 0.5), 'art_b': ('#ffc93c', 0.5), 'art_c': ('#ff4f8b', 0.5), 'art_d': ('#1d1f57', 0.5), 'molding': ('#ffc93c', 0.35),
    'marquee': ('#ff5a4a', 0.4, 0.0, 0.75), 'vinyl': ('#d8323f', 0.4), 'boards': ('#8a6a5c', 0.8), 'boards_b': ('#775a4e', 0.8), 'soil': ('#5a4668', 0.95), 'soil_b': ('#4b3a58', 0.95), 'soil_c': ('#6b567a', 0.95),
    # what keeps its colour
    'neon_a': ('#ff4fa3', 0.9, 0.0, 0.35), 'neon_b': ('#35d6e8', 0.9, 0.0, 0.35), 'neon_c': ('#ffc93c', 0.9, 0.0, 0.35), 'white': ('#fff6e6', 0.55), 'black': ('#2a2b38', 0.55), 'panel': ('#4a4c64', 0.6), 'steel': ('#b4bac8', 0.4, 0.35), 'chrome': ('#e8ebf2', 0.22, 0.45),
    'marquee_b': ('#ffd84f', 0.4, 0.0, 1.0), 'letters': ('#fffbe8', 0.4, 0.0, 1.0), 'tube': ('#fff3d0', 0.4, 0.0, 1.0), 'glass': ('#0e1230', 0.08, 0.0, 0.3),
    'pix_a': ('#4fe3ff', 0.4, 0.0, 1.0), 'pix_b': ('#ff5fb0', 0.4, 0.0, 1.0), 'pix_c': ('#ffe04f', 0.4, 0.0, 1.0), 'pix_d': ('#7dff8a', 0.4, 0.0, 1.0),
    # the characters: the same colours, but off the screen they glow only a little
    'al_a': ('#3fc8ea', 0.55, 0.0, 0.22), 'al_b': ('#ff5aa8', 0.55, 0.0, 0.22), 'al_c': ('#ffd23c', 0.55, 0.0, 0.2), 'al_d': ('#62dd74', 0.55, 0.0, 0.2), 'al_e': ('#ff8a35', 0.55, 0.0, 0.25), 'boss': ('#a35be0', 0.55, 0.0, 0.25),
    'red': ('#e8383d', 0.3), 'yellow': ('#ffc82e', 0.3), 'blue': ('#2f8cff', 0.3), 'green': ('#3ccf6a', 0.3), 'coin_lit': ('#ff5a3c', 0.4, 0.0, 0.8), 'lamp': ('#ffe9a8', 0.4, 0.0, 1.0),
    'wood': ('#c79a68', 0.7), 'ply': ('#a97d50', 0.8), 'pcb': ('#1f8a55', 0.45), 'chip': ('#23252e', 0.4), 'gold': ('#f0b93c', 0.3, 0.45), 'copper': ('#c8743c', 0.35, 0.7), 'cream': ('#fff3e0', 0.7), 'popcorn': ('#ffe9a8', 0.95),
    'clear': ('#cfe9f5', 0.05, 0.0, 0.0, 0.3), 'tea': ('#b5612a', 0.3), 'slab': ('#8c8798', 0.95), 'rock': ('#a59cb4', 0.95), 'ink': ('#4a4658', 0.9), 'space': ('#1a1d4a', 0.8),
    'skin': ('#f2c19b', 0.7), 'grey': ('#c3c6cc', 0.9), 'plum': ('#8a5ab0', 0.6), 'denim': ('#4a6a96', 0.9), 'fluff': ('#b3abbd', 1.0), 'cat': ('#e39a4c', 0.9), 'mouse': ('#b9b0b8', 0.85), 'mole': ('#5a5262', 0.9), 'frog': ('#6fae4a', 0.6), 'hedgehog': ('#8a6a4c', 0.9),
    'pale': ('#fbf0df', 0.9), 'spine': ('#5c4636', 0.95), 'pink': ('#f4a9b8', 0.7), 'louse': ('#8f93ad', 0.55), 'louse_b': ('#737791', 0.55), 'duck': ('#ffd12e', 0.35), 'beak': ('#f28a2e', 0.5), 'snail': ('#d9b48c', 0.8), 'shell': ('#a8743f', 0.7),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor

# ===================================================================== the plan =====================================================================
GX0, GX1, GY0, GY1 = -3.9, 3.9, -3.9, 3.1       # -y is the front
G0, G1, GR = 0.25, 0.5, 1.4                     # underside and top of the foundation, the top of the soil
BZ, FZ = 1.536, 1.68                            # the top of the boards and of the carpet
ZF = FZ + GAP
CARPET, BOARD, SOIL, SLAB = {}, {}, {}, {}
# the cabinet: where its middle stands, and how big one of its own units is
CX, CY, S = -0.6, 0.45, 0.9
G = 0.3                                         # its floor, in its own units, as is everything down to TOP
CAB = Matrix.Translation(V(CX, CY, FZ - G * S + 0.002)) @ Matrix.Scale(S, 4)
W = 1.2                  # half the width between the sides
T = 0.22                 # thickness of a side
# the side panel's outline as (y, z), from the back foot over the top to the front foot
SIDE = [(1.62, G), (1.62, 6.62), (1.35, 6.92), (-0.95, 6.92), (-1.22, 6.7), (-1.06, 5.85), (-0.17, 5.3), (-0.76, 3.68),
        (-1.78, 3.32), (-1.96, 3.12), (-1.9, 2.86), (-1.16, 2.5), (-1.16, G)]


def cpart(name, m, sh, **k):
    """A part of the cabinet, or anything else drawn in its units."""
    if getattr(sh, 'px', None) is not None:
        place(sh.px, CAB)
    return part(name, m, place(sh, CAB), **k)


def cdeco(p, m, sh, min_cx=0.0):
    return deco(p, m, place(sh, CAB), min_cx)


def cscr(p, at, n=Z, force=False, min_cx=0.0):
    return scr(p, CAB @ V(*at), n, force, min_cx)


def canchor(p, at, n=Z, min_cx=0.0):
    return anchor(p, CAB @ V(*at), n, min_cx)


def on(host, name, m, c, half, h, look, turn=0.0, **k):
    k.setdefault('gap', GAP)
    return K.thing(B, name, m, c, half, h, look, host, turn, **k)


def sitter(host, name, m, c, turn, seat, look, coat, k=1.0, half=(0.2, 0.22), at=None, n=(0, 0, 1), **kw):
    """Somebody on a seat of their own, as one part with the screw on the head (or at). Returns the part, deco() and the frame of the head."""
    lean, nod = kw.get('lean', 0.0), kw.get('nod', 0.0)
    up = Matrix.Translation(V(0, 0, seat)) @ Matrix.Scale(k, 4) @ Matrix.Rotation(-lean * D2R, 4, 'X')
    top = (up @ Matrix.Translation((0, 0, 0.32)) @ Matrix.Rotation(nod * D2R, 4, 'X') @ Matrix.Translation((0, 0, -0.32))) @ V(0, 0.012, 0.492)
    p, d = on(host, name, m, c, (half[0], max(half[1], abs(top.y) + 0.1)), top.z if at is None or n[2] == 0 else at[2], look, turn, at=at or tuple(top), n=n)
    H = K.human(B, p, at_(c, turn) @ Matrix.Translation(V(0, 0, seat)) @ Matrix.Scale(k, 4), coat, **kw)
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


def stand(name, m, x, y, half, h, look, turn=0.0, reg=None, **k):
    """Something on the carpet."""
    return on(R.host_at(CARPET, x, y), name, m, V(x, y, ZF), half, h, look, turn, **k)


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
        cscr(host, fr @ V(x, y, 0), nrm(fr))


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


UFO_B = ('x........x', 'xx......xx', '.xxxxxxxx.', '.x.xxxx.x.', '.xxxxxxxx.', '..xx..xx..')
BOOM = ('x...x...x', '.x.xxx.x.', '..xxxxx..', 'xxxxxxxxx', '..xxxxx..', '.x.xxx.x.', 'x...x...x')
STONE = ('.xxxx.', 'xxxxxx', 'xxxxxx', 'xxxxxx', '.xxxx.')
DIGIT = {'0': ('.xxx.', 'xx.xx', 'xx.xx', 'xx.xx', '.xxx.'), '2': ('xxxx.', '...xx', '.xxx.', 'xx...', 'xxxxx'), '4': ('xx.x.', 'xx.x.', 'xxxxx', '...x.', '...x.'), '7': ('xxxxx', '...xx', '..xx.', '.xx..', '.xx..')}
BOSS = ('x..x......x..x', 'xx.xxxxxxxx.xx', '.xxxxxxxxxxxx.', '.xx..xxxx..xx.', '.xxxxxxxxxxxx.', '..xxxxxxxxxx..', '.xx.xx..xx.xx.')


# ===================================================================== the ground =====================================================================
def ground():
    SLAB.update(R.slabs(B, 'slab', (GX0, 0, GX1), (GY0, -0.4, GY1), G0, G1))
    lo = G1 + 0.006
    hole = lambda u0, u1: (u0, u1, 0.62, 1.29)  # noqa: E731
    for x0, x1, y0, y1, den in ((GX0, 0, GY0, -1.2, (0, hole(0.85, 3.05))), (0, GX1, GY0, -1.2, (0, hole(0.85, 3.05))), (GX0, -2.3, -1.2, 0.6, (3, hole(0.28, 1.52))), (2.3, GX1, -1.2, 0.6, (1, hole(0.28, 1.52))),
                                (GX0, 0, 0.6, GY1, (2, hole(0.85, 3.05))), (0, GX1, 0.6, GY1, (2, hole(0.85, 3.05)))):
        a, b = x0 + 0.004 * (x0 > GX0), x1 - 0.004 * (x1 < GX1)
        c, d = y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < GY1)
        f = Fine()
        if den:
            K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], den[0], lo, GR, *den[1], 0.86, step=0.056, even=True)
        else:
            bx(a, b, c, d, lo, GR, 0.3, f)
        p = part('soil', 'soil', f)
        SOIL[x0, x1, y0, y1] = p
        for xo, s in ((GX0, -1), (GX1, 1)):
            if xo in (x0, x1):
                sd = den and den[0] in (1, 3)
                K.soil_face(B, p, V(xo, c if s > 0 else d, 0), Y * s, d - c, X * s, lo, GR, RND, skip=(lambda u, z: 0.15 < u < 1.65) if sd else None, stones=('rock',))
                ym = (c + d) / 2
                for off, mc in ((0.6, 0), (-0.6, 0.2)):
                    if not sd:
                        scr(p, V(xo, ym + off, 0.95), X * s, not mc, mc)
        for yo, s in ((GY0, -1), (GY1, 1)):
            if yo in (y0, y1):
                u0, u1 = den[1][:2]
                o = V(a if s < 0 else b, yo, 0)
                K.soil_face(B, p, o, X * -s, b - a, Y * s, lo, GR, RND, skip=lambda u, z: u0 - 0.15 < u < u1 + 0.15, stones=('rock',))
                scr(p, o + X * -s * (u0 - 0.42) + Z * 0.95, Y * s, min_cx=0.1)
                scr(p, o + X * -s * (u1 + 0.42) + Z * 0.95, Y * s, min_cx=0.3)
        if x1 - x0 > 2.5:
            for k in (0.25, 0.75):
                anchor(R.host_at(SLAB, x0 + (x1 - x0) * k, (y0 + y1) / 2), V(x0 + (x1 - x0) * k, (y0 + y1) / 2, G1), Z)
    for x, y in ((-2.6, -2.7), (-0.7, -2.7), (0.7, -2.7), (2.6, -2.7), (-3.1, -0.35), (3.1, -0.35), (-2.6, 2.2), (-0.7, 2.2), (0.7, 2.2), (2.6, 2.2)):
        anchor(R.host_at(SOIL, x, y), V(x, y, GR), Z)
    # ----- the floorboards, with whatever went missing between them and the carpet
    xs, ys = (GX0, -1.3, 1.3, GX1), (GY0, -1.5, 0.8, GY1)
    r = random.Random(8)

    def edges(p, z, at):
        """Screws along the outside."""
        x0, x1, y0, y1 = at
        us, vs = ((-3.35, -1.32, -0.65, 1.32, 3.35), (-3.4, -1.95, 0.25, 1.3, 2.65)) if z > BZ else ((-2.6, 0, 2.6), (-2.7, -0.35, 1.95))
        k = 0
        for q, lo, hi, e, ns in ((us, x0, x1, (y0, y1), ((GY0, -Y), (GY1, Y))), (vs, y0, y1, (x0, x1), ((GX0, -X), (GX1, X)))):
            for o, n in ns:
                for u in q:
                    if o in e and lo < u < hi:
                        scr(p, V(u, o, z) if n.x == 0 else V(o, u, z), n, k == 0, 0 if k < 2 else 0.15)
                        k += 1
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            a, b, c, d = x0 + 0.004 * (x0 > GX0), x1 - 0.004 * (x1 < GX1), y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < GY1)
            p = BOARD[x0, x1, y0, y1] = part('floorboards', 'boards', bx(a, b, c, d, GR + 0.006, BZ, 0.3), bev=0.008)
            q, n = Shape(), max(1, round((d - c) / 0.29))
            for k in range(n):
                if (k + round(x0 * 3)) % 2:
                    K.skin(q, lambda u, v: (V(u, v, BZ), Z), (a + 0.012, b - 0.012), (c + (d - c) * k / n + 0.012, c + (d - c) * (k + 1) / n - 0.012), (8, 1), 0.002)
            decal(deco(p, 'boards_b', q))
            g, w, k2 = Shape(), Shape(), Shape()
            for _ in range(7):                                       # coins, tickets, a comb
                u, v, t = r.uniform(a + 0.2, b - 0.2), r.uniform(c + 0.2, d - 0.2), r.uniform(0, 360)
                fr = at_(V(u, v, BZ + 0.004), t)
                kind = r.randrange(4)
                if kind < 2:
                    R.quad(g, [fr @ V(0.075 * math.cos(i * PI / 7), 0.075 * math.sin(i * PI / 7), 0) for i in range(14)], Z)
                elif kind == 2:
                    R.quad(w, [fr @ V(e * 0.12, h * 0.05, 0) for e, h in ((-1, -1), (1, -1), (1, 1), (-1, 1))], Z)
                else:
                    R.quad(k2, [fr @ V(e * 0.1, h * 0.02 + 0.03, 0) for e, h in ((-1, -1), (1, -1), (1, 1), (-1, 1))], Z)
                    for i in range(9):
                        R.quad(k2, [fr @ V(-0.1 + 0.023 * i + e, h, 0) for e, h in ((0, -0.05), (0.01, -0.05), (0.01, 0.02), (0, 0.02))], Z)
            for m, s in (('gold', g), ('cream', w), ('red', k2)):
                if s.bm.faces:
                    decal(deco(p, m, s))
                else:
                    s.bm.free()
            edges(p, (GR + BZ) / 2, (x0, x1, y0, y1))
    p = R.host_at(BOARD, 0, -2.4)
    decal(words(p, 'cream', 'HIER NIET KIJKEN', K.frame(V(0, -2.3, BZ), X, Y, Z), 0.2, 0.008, 0.003, fit=2.2))
    # ----- the carpet every arcade had, in nine pieces
    xs, ys = (GX0, -1.95, 0.75, GX1), (GY0, -1.2, 1.95, GY1)
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            a, b, c, d = x0 + 0.004 * (x0 > GX0), x1 - 0.004 * (x1 < GX1), y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < GY1)
            p = CARPET[x0, x1, y0, y1] = part('carpet', 'carpet', bx(a, b, c, d, BZ + 0.006, FZ, 0.25), bev=0.025)
            edges(p, (BZ + FZ) / 2 + 0.006, (x0, x1, y0, y1))
    for x in (-2.6, 0.0, 2.6):
        for y in (-2.7, -0.35, 2.5):
            anchor(R.host_at(BOARD, x, y), V(x, y, BZ), Z)
    sh = {(h, k): Shape() for h in CARPET for k in ('neon_a', 'neon_b', 'neon_c')}
    spots, r = [], random.Random(1982)
    for _ in range(2600):
        x, y = r.uniform(GX0 + 0.2, GX1 - 0.2), r.uniform(GY0 + 0.2, GY1 - 0.2)
        if any((x - a) ** 2 + (y - b) ** 2 < 0.23 for a, b in spots) or (-1.7 < x < 0.5 and -0.6 < y < 1.8) or min(abs(x + 1.95), abs(x - 0.75), abs(y + 1.2), abs(y - 1.95)) < 0.17:
            continue
        spots.append((x, y))
        h = next(h for h in CARPET if h[0] <= x <= h[1] and h[2] <= y <= h[3])
        s, a, kind = sh[h, ('neon_a', 'neon_b', 'neon_c')[len(spots) % 3]], r.uniform(0, 6.28), len(spots) * 7 % 4
        o, d, e = V(x, y, FZ + 0.003), V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)

        def line(P, w, shut=False):
            for p0, p1 in zip(P, P[1:] + (P[:1] if shut else [])):
                u = (p1 - p0).normalized()
                v = V(-u.y, u.x, 0)
                R.quad(s, [p0 - u * w * 0.4 - v * w, p1 + u * w * 0.4 - v * w, p1 + u * w * 0.4 + v * w, p0 - u * w * 0.4 + v * w], Z)
        if kind == 0:
            line([o + d * (0.34 * (i / 9 - 0.5)) + e * 0.05 * math.sin(i * 1.5) for i in range(10)], 0.016)
        elif kind == 1:
            line([o + d * math.cos(k * 2.094) * 0.12 + e * math.sin(k * 2.094) * 0.12 for k in range(3)], 0.014, True)
        elif kind == 2:
            line([o + d * math.cos(k * PI / 6) * 0.09 + e * math.sin(k * PI / 6) * 0.09 for k in range(12)], 0.014, True)
        else:
            for k in range(3):
                R.quad(s, [o + d * ((k - 1) * 0.11 + 0.03 * math.cos(i * PI / 4)) + e * 0.03 * math.sin(i * PI / 4) for i in range(8)], Z)
    for (h, k), s in sh.items():
        decal(deco(CARPET[h], k, s))
    # the cabinet stands on two of them
    for x, y in ((-1.1, 0.6), (-0.1, 0.6)):
        anchor(R.host_at(CARPET, x, y), V(x, y, FZ), Z)


# ===================================================================== the cabinet =====================================================================
def skeleton():
    fl = cpart('floor_board', 'ply', Fine().box((-W + 0.01, -0.88, G + 0.003), (W - 0.01, 1.44, G + 0.2), step=0.3), bev=0.012, seg=1)
    f = Fine()
    for s in (-1, 1):
        a, b = sorted((s * 0.98, s * W))
        f.box((a, 1.1, G + 0.19), (b, 1.48, 6.76), step=0.35).box((a, -0.86, G + 0.19), (b, -0.5, 2.9), step=0.35)
        f.box((a + 0.01, -0.6, 2.7), (b - 0.002, 1.2, 3.05), step=0.35).box((a + 0.01, -0.62, 6.35), (b - 0.002, 1.2, 6.74), step=0.35)
    f.box((-1.0, 1.12, 6.4), (1.0, 1.47, 6.755), step=0.35).box((-1.0, 1.2, 0.6), (1.0, 1.46, 0.9), step=0.35).box((-1.0, -0.6, 6.4), (1.0, -0.4, 6.735), step=0.35)
    fr = cpart('frame', 'wood', f, bev=0.02, seg=1)
    for s, n in ((-1, LEFT), (1, RIGHT)):
        for y, z in ((1.29, 1.5), (1.29, 4.9), (0.3, 2.88), (-0.68, 1.6), (0.2, 6.55), (1.29, 3.4), (1.29, 6.0)):
            canchor(fr, V(s * W, y, z), n)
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
        for ax, lo, hi in ((1, -1.9, 1.6), (2, G, 6.9)):
            m = int((hi - lo) / 0.42)
            for k in range(1, m):
                c, no = V(0, 0, 0), V(0, 0, 0)
                c[ax], no[ax] = lo + (hi - lo) * k / m, 1
                bmesh.ops.bisect_plane(sh.bm, geom=list(sh.bm.verts) + list(sh.bm.edges) + list(sh.bm.faces), dist=1e-6, plane_co=c, plane_no=no)
        p = out[nm] = cpart(f'side_{nm}', 'side', sh, bev=0.02)
        # the yellow edge strip
        big = offset(pts, 0.028)
        xm0, xm1 = s * (W + 0.05), s * (W + T - 0.05)
        ed = Shape().prism([V(xm0, *q) for q in big], X * (xm1 - xm0))
        cdeco(p, 'molding', ed)
        side_art(p, s, n)
        for y, z in ((1.2, 0.95), (-0.72, 0.95), (1.2, 2.55), (-0.95, 3.1), (1.2, 4.35), (1.2, 6.45), (-0.6, 6.45), (0.32, 5.3), (1.3, 5.5), (0.25, 0.75), (0.3, 6.45)):
            cscr(p, V(x1, y, z), n)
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

    def Q(u, v):
        return tuple(c + d * u + e * v)
    poly('art_b', [Q(-0.62, -0.13), Q(-1.35, 0.0), Q(-0.62, 0.13)], 7)
    poly('art_a', [Q(-0.62, -0.07), Q(-1.05, 0.0), Q(-0.62, 0.07)], 9)
    for v in (-1, 1):
        poly('art_c', [Q(-0.2, v * 0.16), Q(-0.72, v * 0.44), Q(-0.66, v * 0.12)], 7)
    body = [Q(u, 0.22 * math.sin(math.pi * min(1, (0.95 - u) / 1.55 * 0.92 + 0.0)) ** 0.75) for u in [0.95 - 1.55 * t / 14 for t in range(15)]]
    body += [Q(u, -0.22 * math.sin(math.pi * min(1, (0.95 - u) / 1.55 * 0.92)) ** 0.75) for u in [0.95 - 1.55 * t / 14 for t in range(14, 0, -1)]]
    poly('white', body, 9)
    poly('art_c', [q for q in [Q(0.95, 0), Q(0.72, 0.125), Q(0.62, 0.16), Q(0.62, -0.16), Q(0.72, -0.125)]], 11)
    poly('side', [Q(0.25 + 0.12 * math.cos(t * math.pi / 9), 0.12 * math.sin(t * math.pi / 9)) for t in range(18)], 11)
    poly('art_b', [Q(0.25 + 0.075 * math.cos(t * math.pi / 9), 0.075 * math.sin(t * math.pi / 9)) for t in range(18)], 13)
    for y, z, r in ((-0.35, 5.9, 0.13), (0.85, 5.8, 0.17), (0.75, 6.5, 0.1), (-0.05, 6.35, 0.08), (1.3, 5.15, 0.09), (-0.15, 2.5, 0.08), (0.2, 5.75, 0.06)):
        poly('white', [(y + (r if t % 2 == 0 else r * 0.38) * math.sin(t * math.pi / 5), z + (r if t % 2 == 0 else r * 0.38) * math.cos(t * math.pi / 5)) for t in range(10)], 5)
    for m, sh in lay.items():
        cdeco(p, m, sh)['decal'] = 1


def back_and_top(fr):
    lo = cpart('back_lower', 'panel', Fine().box((-W + 0.03, 1.48, G + 0.06), (W - 0.03, 1.63, 3.28), step=0.3), bev=0.02)
    hi = cpart('back_upper', 'panel', Fine().box((-W + 0.03, 1.48, 3.3), (W - 0.03, 1.63, 6.74), step=0.3), bev=0.02)
    v = Shape()
    for z0, k in ((2.2, 7), (5.05, 9)):
        for i in range(k):
            v.box((-0.62, 1.6, z0 + i * 0.095), (0.62, 1.67, z0 + i * 0.095 + 0.05), 0.012)
    sl = Shape()
    for z0, k in ((2.16, 7), (5.01, 9)):
        sl.box((-0.7, 1.6, z0), (0.7, 1.638, z0 + k * 0.095 + 0.04), 0.01)
    cdeco(lo, 'black', sl)
    cdeco(lo, 'panel', v)
    # a lock, a serial plate and a warning triangle
    cdeco(lo, 'chrome', Shape().cyl(V(0, 1.645, 3.0), 0.075, 0.04, axis=Y, seg=18, bev=0.008).box((-0.012, 1.66, 2.96), (0.012, 1.672, 3.04), 0))
    cdeco(lo, 'steel', Shape().box((-0.95, 1.62, 1.35), (-0.4, 1.642, 1.7), 0.006))
    lt = Shape()
    for i, w in enumerate((0.42, 0.3, 0.36)):
        lt.box((-0.9, 1.64, 1.6 - i * 0.09), (-0.9 + w, 1.646, 1.63 - i * 0.09), 0)
    cdeco(lo, 'black', lt)
    cdeco(lo, 'yellow', Shape().prism([V(0.72 + 0.24 * math.sin(a), 1.628, 1.5 + 0.24 * math.cos(a)) for a in (0, 2.094, 4.189)], Y * 0.012, 0.0))
    cdeco(lo, 'black', Shape().prism([V(0.745, 1.64, 1.64), V(0.69, 1.64, 1.49), V(0.725, 1.64, 1.49), V(0.7, 1.64, 1.38), V(0.77, 1.64, 1.53), V(0.735, 1.64, 1.53)], Y * 0.006))
    for x in (-0.85, 0.85):
        for z in (0.85, 1.75, 2.75):
            cscr(lo, V(x, 1.63, z), BACK)
        for z in (3.75, 4.85, 6.1):
            cscr(hi, V(x, 1.63, z), BACK)
    for x in (-0.97, 0.97):
        for z in (1.3, 2.25, 4.3, 5.5):
            canchor(fr, V(x, 1.48, z), BACK)
    tp = cpart('top', 'black', Fine().box((-W + 0.02, -0.85, 6.758), (W - 0.02, 1.47, 6.91), step=0.3), bev=0.015)
    for x in (-0.85, 0.85):
        for y in (-0.45, 1.1):
            cscr(tp, V(x, y, 6.91))
    canchor(fr, V(0, 1.3, 6.755))
    # a neon star on top
    c = V(0, 0.3, 6.91)
    st = Fine()
    st.box(c + V(-0.42, -0.2, 0), c + V(0.42, 0.2, 0.16))
    zc = 0.78
    star = [c + V((0.62 if k % 2 == 0 else 0.31) * math.sin(k * math.pi / 5), -0.07, zc + (0.62 if k % 2 == 0 else 0.31) * math.cos(k * math.pi / 5)) for k in range(10)]
    st.prism(star, V(0, 0.14, 0))
    p = cpart('topper', 'art_d', st, min_cx=0.15, bev=0.012)
    for m, k, rr in (('marquee_b', 1.0, 0.026), ('neon_a', 0.72, 0.02)):
        t = Shape()
        q = [c + V(0, -0.085, zc) + (V(v.x - c.x, 0, v.z - c.z - zc)) * k * 0.93 for v in star]
        for a, b in zip(q, q[1:] + q[:1]):
            t.tube([a, b], [rr, rr], seg=8)
            t.blob(a, (rr, rr, rr), seg=8, rings=5)
            if k == 1.0:                                                  # and on the back
                t.tube([a + V(0, 0.17, 0), b + V(0, 0.17, 0)], [rr, rr], seg=6)
        cdeco(p, m, t)
    cscr(p, c + V(0, -0.07, zc), FRONT, min_cx=0.15)
    cscr(p, c + V(0, 0.07, zc), BACK, min_cx=0.15)
    canchor(tp, c)


def marquee():
    f, n, h = F_MARQ, nrm(F_MARQ), L_MARQ / 2
    bx_ = cpart('light_box', 'steel', Fine().box((-W + 0.02, -h + 0.04, -0.4), (W - 0.02, h - 0.05, -0.15), frame=f, step=0.25), bev=0.012, seg=1)
    tb = Shape()
    for y in (-0.16, 0.16):
        tb.cyl(f @ V(0, y, -0.13), 0.045, 1.2, axis=X, seg=12)
    cdeco(bx_, 'tube', tb)
    cdeco(bx_, 'black', Shape().box((-0.66, -0.23, -0.16), (-0.59, 0.23, -0.09), 0.01, f).box((0.59, -0.23, -0.16), (0.66, 0.23, -0.09), 0.01, f))
    m = cpart('marquee', 'marquee', Fine().box((-W + 0.01, -h + 0.02, -0.15), (W - 0.01, h - 0.02, 0), frame=f), bev=0.012, seg=1)
    # sun rays behind the name
    ray = Shape()
    for k in range(11):
        a0, a1 = math.radians(6 + k * 16), math.radians(6 + k * 16 + 8)

        def edge(a):
            c, s = math.cos(a), math.sin(a)
            r = min((W - 0.05) / max(1e-6, abs(c)), (2 * h - 0.1) / max(1e-6, s))
            return f @ V(c * r, -h + 0.05 + s * r, 0.001)
        ray.prism([f @ V(0, -h + 0.05, 0.001), edge(a0), edge(a1)], n * 0.005)
    cdeco(m, 'marquee_b', ray)
    base = Matrix.Translation(n * 0.006) @ f
    cdeco(m, 'art_d', K.letters(Shape(), 'NOVA RUN', base @ Matrix.Translation((0.02, -0.135, 0)), 0.27, 0.012, 0.028, 0.98, 0.12))
    cdeco(m, 'letters', K.letters(Shape(), 'NOVA RUN', base @ Matrix.Translation((0, -0.11, 0.012)), 0.27, 0.03, 0.012, 1.05, 0.12))
    st = Shape().box((-W + 0.01, -h + 0.0, -0.02), (W - 0.01, -h + 0.06, 0.03), 0.008, f).box((-W + 0.01, h - 0.06, -0.02), (W - 0.01, h, 0.03), 0.008, f)
    cdeco(m, 'black', st)
    al = Shape()
    for k in (-1, 0, 1):
        bitmap(al, UFO, f, k * 0.42 - 0.15, 0.3 - 0.02 * (k == 0), 0.03, 0.004, 0.03)
    cdeco(m, 'art_d', al)
    bolts(m, f, ((-0.97, 0.19), (0.97, 0.19)))
    for x in (-0.85, 0.85):
        canchor(bx_, f @ V(x, 0, -0.15), n)
    # two moths have booked a week in the sun
    for x, a in ((-0.3, 12), (0.32, -14)):
        g = f @ Matrix.Translation((x, 0, -0.145)) @ Matrix.Rotation(a * D2R, 4, 'Z')
        cdeco(bx_, 'white', into(Shape(), lambda q: q.box((-0.14, -0.08, 0), (0.14, 0.08, 0.006)), g))
        cdeco(bx_, 'fluff', into(Shape(), lambda q: [q.blob((s * 0.07, 0.0, 0.02), (0.07, 0.055, 0.01), seg=9, rings=5) for s in (-1, 1)] and q.blob((0, 0, 0.03), (0.024, 0.065, 0.024), seg=8, rings=5), g))
        cdeco(bx_, 'black', into(Shape(), lambda q: q.box((-0.026, 0.035, 0.05), (-0.003, 0.05, 0.06)).box((0.003, 0.035, 0.05), (0.026, 0.05, 0.06)), g))


def speakers():
    f, n = F_SPK, nrm(F_SPK)
    sp = cpart('speaker_panel', 'black', Fine().box((-W + 0.02, -L_SPK / 2 - 0.03, -0.15), (W - 0.02, L_SPK / 2 - 0.06, 0), frame=f, step=0.2), bev=0.012)
    for x in (-0.62, 0.62):
        g = cpart('speaker', 'steel', Fine().cyl(f @ V(x, -0.02, 0.07), 0.28, 0.15, axis=n, seg=28), min_cx=0.1)
        rg = Shape()
        for r in (0.26, 0.2, 0.14):
            K.torus(rg, f @ V(x, -0.02, 0.147), r, 0.014, axis=n, seg=28, ring=6)
        cdeco(g, 'black', rg)
        cscr(g, f @ V(x, -0.02, 0.146), n, min_cx=0.1)
        canchor(sp, f @ V(x, -0.02, 0), n)
    cscr(sp, f @ V(0, -0.02, 0), n)


def screen():
    f, n, h = F_SCR, nrm(F_SCR), L_SCR / 2
    w = W - 0.02
    # the bezel: a dark frame that slopes in towards the picture
    bz = Fine()
    bz.px.box((-w, -h + 0.03, -0.18), (w, h - 0.02, 0), 0, f)
    ox, oy = 0.78, 0.56
    for lo, hi in (((-w, -h + 0.03), (w, -oy)), ((-w, oy), (w, h - 0.02)), ((-w, -oy - 0.01), (-ox, oy + 0.01)), ((ox, -oy - 0.01), (w, oy + 0.01))):
        bz.box((*lo, -0.18), (*hi, 0), frame=f, step=0.2, solid=False)
    b = cpart('bezel', 'black', bz, bev=0.014)
    for x, y in ((-0.97, 0.0), (0.97, 0.0), (0.0, -0.6)):
        canchor(b, f @ V(x, y, 0), n)
    # the glass with the game behind it
    gl = cpart('screen_glass', 'glass', Fine().box((-w + 0.03, -h + 0.06, -0.001), (w - 0.03, h - 0.13, 0.15), frame=f), bev=0.02)
    d = {k: Shape() for k in ('pix_a', 'pix_b', 'pix_c', 'pix_d', 'art_a')}
    z0, z1, px = 0.1495, 0.154, 0.036

    def gone(sh, rows, x, y):
        """Where somebody was: the outline, in dots."""
        g = lambda r, c: 0 <= r < len(rows) and 0 <= c < len(rows[0]) and rows[r][c] != '.'  # noqa: E731
        for r in range(len(rows)):
            for c in range(len(rows[0])):
                if g(r, c) and (r + c) % 2 == 0 and not (g(r - 1, c) and g(r + 1, c) and g(r, c - 1) and g(r, c + 1)):
                    sh.box((x + c * px, y - (r + 1) * px, z0), (x + (c + 0.6) * px, y - (r + 0.4) * px, z1), 0, f)
    for r, (m, y) in enumerate((('pix_b', 0.42), ('pix_d', 0.18))):
        for k in range(3):
            if (r, k) == (1, 2):                                      # the trainee minds the shop
                bitmap(d['pix_c'], UFO, f, -0.6 + k * 0.42 + 0.1 * r, y, px, z0, z1)
            else:
                gone(d[m], UFO, -0.6 + k * 0.42 + 0.1 * r, y)
    gone(d['pix_a'], SHIP, -0.16, -0.3)
    for x, y in ((0.62, -0.46), (-0.74, -0.1)):
        gone(d['pix_c'], ROCK, x, y)
    K.letters(d['pix_c'], '?', f @ Matrix.Translation((0.68, 0.16, z0)), 0.1, 0.004, 0.006)
    for i in range(26):
        x, y = RND.uniform(-0.8, 0.8), RND.uniform(-0.62, 0.55)
        d['pix_a'].box((x, y, z0), (x + 0.014, y + 0.014, z1), 0, f)
    K.letters(d['pix_c'], 'HI 99990 OMA', f @ Matrix.Translation((0.3, 0.55, z0)), 0.085, 0.004, 0.004)
    for k, s in d.items():
        cdeco(gl, k, s)
    cd_ = f @ Matrix.Translation((0.3, -0.22, 0.15)) @ Matrix.Rotation(-0.07, 4, 'Z')
    cdeco(gl, 'cream', Shape().box((-0.4, -0.18, 0), (0.4, 0.18, 0.012), 0.003, cd_))
    cdeco(gl, 'red', K.letters(Shape(), 'THEEPAUZE', cd_ @ Matrix.Translation((0, 0.065, 0.0125)), 0.105, 0.004, 0.006))
    cdeco(gl, 'ink', K.letters(Shape(), 'ZO TERUG', cd_ @ Matrix.Translation((0, -0.085, 0.0125)), 0.08, 0.004, 0.003))
    fr = Shape()  # painted border on the glass
    for lo, hi in (((-0.93, -0.72), (0.93, -0.69)), ((-0.93, 0.65), (0.93, 0.68)), ((-0.93, -0.72), (-0.9, 0.68)), ((0.9, -0.72), (0.93, 0.68))):
        fr.box((*lo, z0), (*hi, z1), 0, f)
    cdeco(gl, 'neon_a', fr)
    bolts(gl, Matrix.Translation(n * 0.15) @ f, ((-0.88, 0.5), (0.88, 0.5), (-0.88, -0.52), (0.88, -0.52)))
    # behind it: a roll of night sky
    c = Fine()
    c.px.box((-0.95, -0.68, -0.44), (0.95, 0.62, -0.182), 0, f)
    c.look(lambda q: [q.box((s * 0.95 - 0.04, -0.68, -0.42), (s * 0.95 + 0.04, 0.62, -0.19), 0.01, f) for s in (-1, 1)] and [q.cyl(f @ V(0, y, -0.31), 0.11, 1.86, axis=X, seg=18) for y in (-0.55, 0.5)])
    t = cpart('roll_of_stars', 'wood', c)
    cdeco(t, 'space', Shape().box((-0.86, -0.55, -0.2), (0.86, 0.5, -0.194), 0, f).box((-0.86, -0.55, -0.426), (0.86, 0.5, -0.42), 0, f))
    st = {k: Shape() for k in ('pix_c', 'pix_a', 'al_b')}
    rs = random.Random(3)
    for i in range(46):
        x, y, r = rs.uniform(-0.8, 0.8), rs.uniform(-0.5, 0.45), rs.choice((0.008, 0.012, 0.02))
        for z in (-0.194, -0.43):
            st['pix_c' if i % 3 else 'pix_a'].box((x - r, y - r, z), (x + r, y + r, z + 0.004), 0, f)
    st['al_b'].cyl(f @ V(0.5, 0.2, -0.193), 0.14, 0.006, axis=n, seg=20)
    st['pix_a'].cyl(f @ V(-0.45, -0.25, -0.193), 0.09, 0.006, axis=n, seg=16)
    for k, s in st.items():
        cdeco(t, k, s)['decal'] = 1
    cdeco(t, 'pix_c', K.torus(Shape(), f @ V(0.5, 0.2, -0.185), 0.2, 0.012, axis=n + X * 0.4, seg=20, ring=4))
    for x in (-0.7, 0.7):
        for y in (-0.5, 0.45):
            canchor(t, f @ V(x, y, -0.182), n)


def controls():
    f, n = F_DECK, nrm(F_DECK)
    h = L_DECK / 2
    d = cpart('control_panel', 'side', Fine().box((-W + 0.02, -h + 0.05, -0.16), (W - 0.02, h + 0.05, 0), frame=f, step=0.16), bev=0.02)
    ar = Shape()
    for k, m in enumerate(('art_c', 'art_a', 'art_b')):
        s = Shape()
        for a, b in (((-W + 0.03), W - 0.03),):
            s.box((a, -h + 0.09 + k * 0.05, -0.002), (b, -h + 0.125 + k * 0.05, 0.004), 0, f)
        cdeco(d, m, s)
    ar.bm.free()
    # the joystick
    jx, jy = -0.68, 0.04
    j = Fine()
    j.cyl(f @ V(jx, jy, 0.079), 0.29, 0.16, axis=n, seg=32, bev=0.02)
    j.cyl(f @ V(jx, jy, 0.37), 0.05, 0.44, axis=n, seg=14)
    j.blob(f @ V(jx, jy, 0.68), (0.23, 0.23, 0.23), seg=24, rings=14)
    st = cpart('joystick', 'red', j)
    cdeco(st, 'black', Shape().cyl(f @ V(jx, jy, 0.075), 0.296, 0.1, axis=n, seg=32).cyl(f @ V(jx, jy, 0.17), 0.15, 0.09, axis=n, r2=0.07, seg=20))
    cdeco(st, 'chrome', Shape().cyl(f @ V(jx, jy, 0.33), 0.055, 0.36, axis=n, seg=14))
    canchor(d, f @ V(jx, jy, 0), n)
    # six buttons on a plate
    x0, x1, y0, y1 = -0.2, 1.08, -0.28, 0.4
    pl = cpart('button_plate', 'black', Fine().box((x0, y0, -0.002), (x1, y1, 0.15), frame=f, step=0.17), bev=0.035, seg=3)
    ring = Shape()
    for i in range(3):
        for r in range(2):
            c = V(x0 + 0.17 + i * 0.24, 0.17 - r * 0.25 + 0.03 * (i == 1), 0.15)
            m = ('red', 'yellow', 'blue', 'green', 'red', 'yellow')[(i + r * 3) % 6]
            cdeco(pl, m, Shape().cyl(f @ (c + V(0, 0, 0.03)), 0.075, 0.06, axis=n, seg=20, bev=0.014))
            K.torus(ring, f @ (c + V(0, 0, 0.004)), 0.09, 0.018, axis=n, seg=24, ring=6)
    cdeco(pl, 'chrome', ring)
    cscr(pl, f @ V(x1 - 0.2, 0.06, 0.15), n)
    for x in (0.02, 0.6):
        canchor(d, f @ V(x, 0.06, 0), n)
    # the apron under it, with the start buttons
    a = Fine()
    a.box((-W + 0.02, -1.9, 2.92), (W - 0.02, -1.72, 3.28), step=0.2)
    a.prism([V(-W + 0.02, -1.86, 2.95), V(-W + 0.02, -1.75, 3.1), V(-W + 0.02, -1.1, 2.75), V(-W + 0.02, -1.12, 2.6)], X * (2 * W - 0.04))
    ap = cpart('apron', 'black', a, bev=0.02)
    for s, m in ((-1, 'coin_lit'), (1, 'pix_a')):
        cdeco(ap, m, Shape().cyl(V(s * 0.2, -1.915, 3.1), 0.085, 0.05, axis=Y, seg=20, bev=0.012))
        cdeco(ap, 'chrome', K.torus(Shape(), V(s * 0.2, -1.902, 3.1), 0.1, 0.018, axis=Y, seg=24, ring=6))
        cscr(ap, V(s * 0.8, -1.9, 3.1), FRONT)
    return d, st, pl, ap


def coin_front(fr):
    y = -1.06
    p = cpart('front_panel', 'panel', Fine().box((-W + 0.02, y, G + 0.06), (W - 0.02, -0.862, 2.62), step=0.25), bev=0.015)
    cdeco(p, 'steel', Shape().box((-W + 0.03, y - 0.02, G + 0.07), (W - 0.03, y + 0.01, G + 0.38), 0.008))
    for x in (-0.92, 0.92):
        cscr(p, V(x, y, 2.2), FRONT)
        cscr(p, V(x, y, 0.75), FRONT)
        canchor(fr, V(x * 1.05, -0.86, 1.5), FRONT)
    z0, z1 = 0.86, 2.06
    d = cpart('coin_door', 'steel', Fine().box((-0.7, y - 0.16, z0), (0.7, y + 0.002, z1), step=0.17), bev=0.03, seg=3)
    rim = Shape()
    for lo, hi in (((-0.7, z0), (0.7, z0 + 0.05)), ((-0.7, z1 - 0.05), (0.7, z1)), ((-0.7, z0), (-0.65, z1)), ((0.65, z0), (0.7, z1))):
        rim.box((lo[0], y - 0.185, lo[1]), (hi[0], y - 0.14, hi[1]), 0.012)
    cdeco(d, 'chrome', rim)
    cdeco(d, 'black', Shape().box((-0.2, y - 0.17, 0.96), (0.2, y - 0.15, 1.17), 0.01))
    cdeco(d, 'steel', Shape().box((-0.17, y - 0.185, 1.03), (0.17, y - 0.165, 1.16), 0.01))
    cdeco(d, 'chrome', Shape().cyl(V(0, y - 0.175, 1.33), 0.055, 0.05, axis=Y, seg=16, bev=0.008))
    for s in (-1, 1):
        cscr(d, V(s * 0.45, y - 0.16, 1.08), FRONT)
        c = V(s * 0.33, y - 0.16, 1.7)
        cp = cpart('coin_plate', 'black', Fine().box(c + V(-0.29, -0.15, -0.27), c + V(0.29, 0.002, 0.27), step=0.15), min_cx=0.0 if s < 0 else 0.1, bev=0.025)
        cdeco(cp, 'coin_lit', Shape().box(c + V(-0.23, -0.162, -0.23), c + V(0.23, -0.148, 0.23), 0.008))
        cdeco(cp, 'chrome', Shape().box(c + V(-0.19 * s - 0.045, -0.185, 0.0), c + V(-0.19 * s + 0.045, -0.155, 0.21), 0.008))
        cdeco(cp, 'black', Shape().box(c + V(-0.19 * s - 0.012, -0.19, 0.03), c + V(-0.19 * s + 0.012, -0.18, 0.18), 0))
        cdeco(cp, 'letters', K.letters(Shape(), 'MUNT', frame(c + V(0.0, -0.162, -0.17), X, Z, FRONT), 0.085, 0.006, 0.004))
        cscr(cp, c + V(0.06 * s, -0.162, 0.05), FRONT, min_cx=0.0 if s < 0 else 0.1)
        canchor(d, c, FRONT)
        canchor(p, V(s * 0.3, y, 1.42), FRONT)


def electronics(fl):
    zf = G + 0.2
    # the coin box under the coin door
    b = Fine()
    b.px.box((-0.45, -0.6, zf), (0.45, 0.0, zf + 0.42), 0)
    for lo, hi in (((-0.45, -0.6, 0), (0.45, 0.0, 0.05)), ((-0.45, -0.6, 0), (-0.4, 0.0, 0.42)), ((0.4, -0.6, 0), (0.45, 0.0, 0.42)), ((-0.45, -0.6, 0), (0.45, -0.55, 0.42)), ((-0.45, -0.05, 0), (0.45, 0.0, 0.42))):
        b.box(V(*lo) + Z * zf, V(*hi) + Z * zf, solid=False)
    cb = cpart('coin_box', 'ply', b, bev=0.01, seg=1)
    co = Shape()
    for i in range(38):
        x, y = RND.uniform(-0.32, 0.32), RND.uniform(-0.48, -0.12)
        t = V(RND.uniform(-0.5, 0.5), RND.uniform(-0.5, 0.5), 1)
        co.cyl(V(x, y, zf + 0.24 + 0.14 * (1 - (x / 0.4) ** 2) * RND.uniform(0.5, 1)), 0.075, 0.018, axis=t, seg=12)
    co.box((-0.41, -0.56, zf + 0.04), (0.41, -0.04, zf + 0.28), 0)
    cdeco(cb, 'gold', co)
    for x in (-0.3, 0.3):
        cscr(cb, V(x, -0.6, zf + 0.21), FRONT)
    canchor(fl, V(0, -0.24, zf))
    # the power supply: a perforated steel box
    x0, x1, y0, y1 = 0.12, 0.88, 0.38, 1.12
    ps = cpart('power_supply', 'steel', Fine().box((x0, y0, zf), (x1, y1, zf + 0.5), step=0.2), min_cx=0.1, bev=0.015)
    ho = Shape()
    for i in range(6):
        for k in range(3):
            ho.box((x0 + 0.08 + i * 0.105, y1 - 0.004, zf + 0.09 + k * 0.12), (x0 + 0.08 + i * 0.105 + 0.07, y1 + 0.004, zf + 0.09 + k * 0.12 + 0.07), 0)
            ho.box((x0 + 0.08 + i * 0.105, y0 + 0.1 + k * 0.08, zf + 0.496), (x0 + 0.08 + i * 0.105 + 0.07, y0 + 0.1 + k * 0.08 + 0.045, zf + 0.504), 0)
    cdeco(ps, 'black', ho)
    wires = {k: Shape() for k in ('red', 'yellow', 'blue')}
    for i, k in enumerate(wires):
        wires[k].tube([V(0.2 + i * 0.07, y0 + 0.02, zf + 0.4), V(0.1 + i * 0.05, y0 - 0.12, zf + 0.62), V(0.2 + i * 0.05, 0.3, 1.4), V(0.3 + i * 0.06, 0.31, 1.62)], [0.02] * 4, seg=7)
        cdeco(ps, k, wires[k])
    cscr(ps, V(0.5, 0.9, zf + 0.5), min_cx=0.1)
    canchor(fl, V(0.5, 0.78, zf))
    # the transformer: iron plates round two copper coils
    x0, x1, y0, y1 = -0.86, -0.28, 0.45, 1.05
    tr = Fine()
    tr.px.box((x0, y0, zf), (x1, y1, zf + 0.54), 0)
    for i in range(9):
        tr.box((x0 + 0.09 + i * 0.045, y0 + 0.02, zf + 0.02), (x0 + 0.09 + i * 0.045 + 0.036, y1 - 0.02, zf + 0.54), solid=False)
    tr.box((x0, y0 + 0.05, zf), (x1, y1 - 0.05, zf + 0.06), solid=False)
    tf = cpart('transformer', 'black', tr, min_cx=0.3, bev=0.006, seg=1)
    cu = Shape()
    for s in (-1, 1):
        for k in range(5):
            cu.box(((x0 + x1) / 2 - 0.27, (y0 + y1) / 2 + s * 0.13 - 0.09, zf + 0.1 + k * 0.07), ((x0 + x1) / 2 + 0.27, (y0 + y1) / 2 + s * 0.13 + 0.09, zf + 0.16 + k * 0.07), 0.02)
    cdeco(tf, 'copper', cu)
    cscr(tf, V((x0 + x1) / 2, (y0 + y1) / 2, zf + 0.54), min_cx=0.3)
    canchor(fl, V((x0 + x1) / 2, (y0 + y1) / 2, zf))
    # the game board on its bulkhead, facing the back door
    bh = cpart('bulkhead', 'ply', Fine().box((-0.95, 0.04, 1.15), (0.95, 0.19, 3.1), step=0.3), bev=0.012, seg=1)
    pb = cpart('game_board', 'pcb', Fine().box((-0.85, 0.188, 1.3), (0.85, 0.34, 2.95), step=0.25), bev=0.008, seg=1)
    ch, pin, gd, cap, cream = Shape(), Shape(), Shape(), Shape(), Shape()
    for r in range(5):
        for k in range(5):
            x, z = -0.62 + k * 0.28, 1.72 + r * 0.24
            if (r * 5 + k) % 7 == 3 or (k == 4 and r in (0, 4)) or (k == 0 and r in (0, 4)):
                continue
            ch.box((x - 0.1, 0.338, z - 0.05), (x + 0.1, 0.385, z + 0.05), 0.006)
            for q in range(4):
                for s in (-1, 1):
                    pin.box((x - 0.085 + q * 0.05, 0.338, z + s * 0.062 - 0.012), (x - 0.067 + q * 0.05, 0.36, z + s * 0.062 + 0.012), 0)
    ch.box((0.02, 0.338, 1.42), (0.36, 0.4, 1.58), 0.01)
    cdeco(pb, 'chip', ch)
    cdeco(pb, 'steel', pin)
    for i in range(16):
        gd.box((-0.62 + i * 0.035, 0.338, 1.3), (-0.6 + i * 0.035, 0.346, 1.42), 0)
    cdeco(pb, 'gold', gd)
    for x, z in ((0.55, 1.5), (0.68, 1.62), (0.55, 1.68)):
        cap.cyl(V(x, 0.41, z), 0.045, 0.15, axis=Y, seg=14)
    cdeco(pb, 'blue', cap)
    for k in range(3):
        cream.box((-0.34 + k * 0.28, 0.384, 2.18), (-0.22 + k * 0.28, 0.389, 2.22), 0)
    cdeco(pb, 'cream', cream)
    for x in (-0.65, 0.65):
        for z in (1.5 if x < 0 else 1.95, 2.76):
            cscr(pb, V(x, 0.34, z), BACK)
    for z in (1.75, 2.45):
        canchor(bh, V(-0.1, 0.19, z), BACK)
    # somebody has put windows in the chips, and it looks like a city
    li, r = Shape(), random.Random(5)
    for x in (-0.62, -0.34, -0.06, 0.22, 0.5):
        for z in (1.72, 1.96, 2.2, 2.44, 2.68):
            for q in range(4):
                if r.random() < 0.45:
                    li.box((x - 0.075 + q * 0.04, 0.384, z - 0.02), (x - 0.055 + q * 0.04, 0.3875, z + 0.02), 0)
    cdeco(pb, 'lamp', li)
    return cb


def stool():
    x, y = (-2.72 - CX) / S, (-1.3 - CY) / S
    b = Fine()
    b.cyl(V(x, y, G + 0.075), 0.46, 0.17, seg=36, bev=0.025)
    b.cyl(V(x, y, 0.95), 0.07, 1.0, seg=18)
    b.cyl(V(x, y, 1.5), 0.26, 0.12, seg=24)
    st = cpart('stool', 'chrome', b)
    cdeco(st, 'chrome', K.torus(Shape(), V(x, y, 0.85), 0.28, 0.026, seg=32, ring=8))
    cdeco(st, 'black', Shape().cyl(V(x, y, G + 0.17), 0.13, 0.05, seg=20, bev=0.01))
    sp = Shape()
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        sp.tube([V(x, y, 0.85), V(x + 0.28 * math.cos(a), y + 0.28 * math.sin(a), 0.85)], [0.018, 0.018], seg=7)
    cdeco(st, 'chrome', sp)
    s = Fine()
    s.px.cyl(V(x, y, 1.675), 0.5, 0.232, seg=24)
    s.look(lambda q: q.lathe([(0.44, 1.56), (0.5, 1.6), (0.52, 1.68), (0.5, 1.75), (0.42, 1.79), (0.2, 1.8), (0.0, 1.795)], center=V(x, y, 0), seg=40))
    se = cpart('stool_seat', 'vinyl', s)
    cdeco(se, 'chrome', Shape().cyl(V(x, y, 1.6), 0.515, 0.055, seg=40, bev=0.01))
    pp = Shape()
    K.torus(pp, V(x, y, 1.79), 0.37, 0.012, seg=36, ring=6)
    cdeco(se, 'white', pp)
    canchor(st, V(x, y, 1.56))
    cscr(st, V(x + 0.26, y - 0.18, G + 0.16))
    canchor(R.host_at(CARPET, -2.72, -1.3), V(x, y, G))
    return se, CAB @ V(x, y, 1.8)


def gumballs():
    x, y = (2.35 - CX) / S, (1.25 - CY) / S
    f = Fine()
    f.cyl(V(x, y, G + 0.082), 0.62, 0.17, seg=40, bev=0.025)
    f.cyl(V(x, y, 0.965), 0.1, 1.02, seg=20)
    st = cpart('gum_stand', 'chrome', f, min_cx=0.0)
    cdeco(st, 'red', Shape().lathe([(0.21, G + 0.15), (0.15, G + 0.22), (0.12, G + 0.4), (0.1, G + 0.42)], center=V(x, y, 0), seg=28).cyl(V(x, y, 0.95), 0.13, 0.07, seg=20, bev=0.01))
    for a in (-0.7, 2.4):
        cscr(st, V(x + 0.4 * math.cos(a), y + 0.4 * math.sin(a), G + 0.167))
    # the body with its crank
    b = Fine()
    b.px.cyl(V(x, y, 1.78), 0.34, 0.64, seg=20)
    b.look(lambda q: q.lathe([(0.24, 1.455), (0.36, 1.5), (0.37, 1.58), (0.3, 1.66), (0.29, 1.9), (0.36, 1.98), (0.4, 2.02), (0.4, 2.1)], center=V(x, y, 0), seg=36))
    bo = cpart('gum_body', 'red', b)
    fr = frame(V(x, y - 0.29, 1.79), X, Z, FRONT)
    cdeco(bo, 'chrome', Shape().cyl(fr @ V(0, 0.02, 0.02), 0.13, 0.1, axis=FRONT, seg=24, bev=0.012).box((-0.13, 0.005, 0.07), (0.13, 0.045, 0.1), 0.01, fr).box((-0.09, -0.24, -0.01), (0.09, -0.11, 0.09), 0.012, fr))
    cscr(bo, V(x + 0.3, y, 1.78), RIGHT)
    cscr(bo, V(x, y + 0.3, 1.78), BACK)   # not on the left: it and the cabinet's side would hold each other
    # the globe, full to the brim
    c = V(x, y, 2.55)
    g = Fine()
    g.px.cyl(c, 0.42, 0.9, seg=20)
    g.look(lambda q: q.blob(c, (0.45, 0.45, 0.47), seg=28, rings=18))
    gl = cpart('gum_globe', 'clear', g)
    balls = {k: Shape() for k in ('red', 'yellow', 'blue', 'green', 'white', 'neon_a')}
    n, ks = 62, list(balls)
    for i in range(n):
        z = 0.12 - 1.05 * (i + 0.5) / n
        a = i * 2.39996
        r = math.sqrt(max(0, 1 - z * z))
        balls[ks[(i * 5 + i // 7) % 6]].blob(c + V(r * math.cos(a) * 0.405, r * math.sin(a) * 0.405, z * 0.425), (0.072,) * 3, seg=8, rings=5)
    for k, s in balls.items():
        cdeco(gl, k, s)
    # the duck is in charge of quality
    K.duck(lambda m, fn_: cdeco(gl, m, into(Shape(), fn_, at_(c + V(0, 0, -0.03), 25, 1.0))), 0.95)
    cscr(gl, c + V(0, -0.47, 0.0), FRONT)
    li = Fine()
    li.px.cyl(V(x, y, 3.09), 0.3, 0.2, seg=20)
    li.look(lambda q: q.lathe([(0.33, 2.97), (0.34, 3.0), (0.32, 3.06), (0.24, 3.13), (0.1, 3.18), (0.0, 3.19)], center=V(x, y, 0), seg=32))
    l = cpart('gum_lid', 'red', li)
    cdeco(l, 'chrome', Shape().cyl(V(x, y, 2.985), 0.345, 0.045, seg=32, bev=0.01))
    cscr(l, V(x, y, 3.188))
    canchor(gl, V(x, y, 2.99))
    canchor(R.host_at(CARPET, 2.35, 1.25), V(x, y, G))
    return st


def snacks():
    # a cup of cola with a lid and a straw
    c = V((3.3 - CX) / S, (-0.72 - CY) / S, G)
    cu = Fine()
    cu.px.cyl(c + V(0, 0, 0.35), 0.24, 0.704, seg=16)
    cu.look(lambda q: q.lathe([(0.19, 0), (0.2, 0.01), (0.275, 0.7)], center=c, seg=32))
    cp = cpart('cup', 'cream', cu, min_cx=0.0)
    st = Shape()
    for k in range(10):
        a0, a1 = k * math.pi / 5, k * math.pi / 5 + math.pi / 10
        st.prism([c + V(r * math.cos(a), r * math.sin(a), z) for r, z, a in ((0.2, 0.02, a0), (0.2, 0.02, a1), (0.278, 0.69, a1), (0.278, 0.69, a0))], V(math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0) * 0.006)
    cdeco(cp, 'blue', st)
    cscr(cp, c + V(0, -0.243, 0.45), V(0, -1, -0.12), min_cx=0.0)
    li = Fine()
    li.px.cyl(c + V(0, 0, 0.785), 0.27, 0.175, seg=16)
    li.look(lambda q: q.cyl(c + V(0, 0, 0.715), 0.31, 0.05, seg=32, bev=0.012).cyl(c + V(0, 0, 0.802), 0.26, 0.14, seg=32, bev=0.015))
    l = cpart('cup_lid', 'white', li, min_cx=0.0)
    cdeco(l, 'neon_a', Shape().tube([c + V(0.17, 0.12, 0.8), c + V(0.2, 0.16, 1.15), c + V(0.36, 0.2, 1.25)], [0.028] * 3, seg=10))
    cscr(l, c + V(-0.03, -0.03, 0.872), min_cx=0.0)
    canchor(cp, c + V(0, 0, 0.7), min_cx=0.0)
    # a box of popcorn
    c = V((3.2 - CX) / S, (-3.2 - CY) / S, G)
    a = -0.5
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
    p = cpart('popcorn', 'cream', bx, min_cx=0.0, bev=0.015)
    sp = Shape()
    for i in range(4):
        p0, p1 = Vector((*lo[i], 0)), Vector((*lo[(i + 1) % 4], 0))
        m = 5
        for k in range(0, m, 2):
            u0, u1 = k / m, (k + 1) / m
            q = [p0.lerp(p1, u0), p0.lerp(p1, u1)]
            out = V((p0 + p1).x, (p0 + p1).y, -0.05).normalized()
            sp.prism([fr @ (q[0] + Z * 0.01), fr @ (q[1] + Z * 0.01), fr @ V(q[1].x * 1.32, q[1].y * 1.32, 0.89), fr @ V(q[0].x * 1.32, q[0].y * 1.32, 0.89)], fr.to_3x3() @ out * 0.006)
    cdeco(p, 'red', sp)
    pc = Shape()
    for i in range(38):
        x, y = RND.uniform(-0.31, 0.31), RND.uniform(-0.22, 0.22)
        z = 0.9 + 0.17 * (1 - (x / 0.36) ** 2) * (1 - (y / 0.3) ** 2) * RND.uniform(0.6, 1)
        for k in range(3):
            pc.blob(fr @ V(x + RND.uniform(-0.035, 0.035), y + RND.uniform(-0.035, 0.035), z + RND.uniform(-0.02, 0.03)), (0.05, 0.05, 0.045), seg=6, rings=4)
    for x, y in ((0.5, -0.3), (0.62, 0.05), (-0.5, -0.35), (0.35, -0.5)):
        for k in range(3):
            pc.blob(fr @ V(x + 0.03 * k, y + 0.03 * (k % 2), 0.04), (0.045, 0.045, 0.04), seg=7, rings=5)
    cdeco(p, 'popcorn', pc)
    nf = fr.to_3x3() @ V(0, -1, -0.07)
    cscr(p, fr @ V(0, -0.236, 0.5), nf, min_cx=0.0)
    for x, y in ((3.3, -0.72), (3.2, -3.2)):
        anchor(R.host_at(CARPET, x, y), V(x, y, FZ))
    return l, CAB @ (V((3.3 - CX) / S, (-0.72 - CY) / S, G) + V(0, 0, 0.872)), p, CAB @ fr


# ===================================================================== the characters =====================================================================
def sprite(q, rows, px, z0=0.0, d=0.2):
    """Pixels you can walk round: rows as in bitmap(), middle at x 0, feet at z0, d thick. One body, so that only its outline is rounded."""
    n, w, at = len(rows), len(rows[0]), {}
    on_ = lambda r, c: 0 <= r < n and 0 <= c < w and rows[r][c] != '.'  # noqa: E731

    def v(r, c, y):
        if (r, c, y) not in at:
            at[r, c, y] = q.bm.verts.new(((c - w / 2) * px, y * d / 2, z0 + (n - r) * px))
        return at[r, c, y]
    for r in range(n):
        for c in range(w):
            if not on_(r, c):
                continue
            sq = ((r, c), (r + 1, c), (r + 1, c + 1), (r, c + 1))
            q.bm.faces.new([v(*k, -1) for k in sq])
            q.bm.faces.new([v(*k, 1) for k in reversed(sq)])
            for k, (dr, dc) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                if not on_(r + dr, c + dc):
                    a, b = sq[k], sq[(k + 1) % 4]
                    q.bm.faces.new([v(*b, -1), v(*a, -1), v(*a, 1), v(*b, 1)])
    return q


def alien(host, name, m, rows, px, c, turn=0.0, seat=0.0, leg=0.14, eyes=((-0.15, 0.6), (0.15, 0.6)), arms=((-1, -0.12, 0.3), (1, -0.12, 0.3)), d=0.2, shut=False, look=(0, 0), at=None, n=Z, h=None, feet=True, mouth='smile', **k):
    """Somebody out of the game, looking to -y. It stands on two legs, or sits seat high. eyes: x and height in parts of its size;
    arms: a side (-1, 1) and where the hand is, in front and up, in units; look moves the pupils. Returns the part and its deco()."""
    w, H = len(rows[0]) * px, len(rows) * px
    z0 = seat + 0.02 if seat else leg
    p, dd = on(host, name, m, c, (w / 2 if k.pop('wide', True) else 0.17, max(d / 2, 0.165)), h or z0 + H, lambda q: sprite(q, rows, px, z0, d), turn, at=at, n=n, **k)
    if feet:
        for s in (-1, 1):
            if seat:
                dd(m, lambda q: q.box(V(s * w * 0.2 - 0.03, -0.24, z0), V(s * w * 0.2 + 0.03, -0.05, z0 + 0.06)).box(V(s * w * 0.2 - 0.03, -0.24, 0.0), V(s * w * 0.2 + 0.03, -0.18, z0)))
                dd('black', lambda q: q.box(V(s * w * 0.2 - 0.04, -0.29, 0.0), V(s * w * 0.2 + 0.04, -0.17, 0.05)))
            else:
                dd(m, lambda q: q.box(V(s * w * 0.2 - 0.03, -0.03, 0.0), V(s * w * 0.2 + 0.03, 0.03, z0 + 0.01)))
                dd('black', lambda q: q.box(V(s * w * 0.2 - 0.04, -0.08, 0.0), V(s * w * 0.2 + 0.04, 0.04, 0.045)))
    y = -d / 2
    e = max(0.03, px * 0.62)
    for ex, ez in eyes:
        x, z = ex * w, z0 + ez * H
        if shut:
            dd('black', lambda q: q.box(V(x - e, y - 0.008, z - 0.012), V(x + e, y + 0.004, z + 0.008)))
        else:
            dd('white', lambda q: q.box(V(x - e, y - 0.012, z - e), V(x + e, y + 0.004, z + e)))
            dd('black', lambda q: q.box(V(x - e * 0.5 + look[0] * e * 0.5, y - 0.02, z - e * 0.5 + look[1] * e * 0.5), V(x + e * 0.5 + look[0] * e * 0.5, y - 0.01, z + e * 0.5 + look[1] * e * 0.5)))
    if mouth:
        zm = z0 + (sum(q[1] for q in eyes) / len(eyes)) * H - e * 2.2
        u = 0.012 if mouth == 'smile' else -0.012
        dd('black', lambda q: q.box(V(-0.035, y - 0.01, zm - 0.008), V(0.035, y + 0.004, zm + 0.008)).box(V(-0.055, y - 0.01, zm - 0.008 + u), V(-0.035, y + 0.004, zm + 0.008 + u)).box(V(0.035, y - 0.01, zm - 0.008 + u), V(0.055, y + 0.004, zm + 0.008 + u)))
    for s, ay, az in arms:
        o = V(s * w * 0.4, 0, z0 + H * 0.35)
        t = V(s * w * 0.42, ay - d / 2, az)
        dd(m, lambda q: q.tube([o, V(s * (w * 0.5 + 0.05), (ay - d / 2) * 0.4, (o.z + az) / 2), t], [0.026, 0.024, 0.024], seg=4).box(t - V(0.032, 0.032, 0.032), t + V(0.032, 0.032, 0.032)))
    return p, dd


def cup(d, x, y, z, m='white', k=1.0):
    d(m, lambda q: (q.cyl(V(x, y, z + 0.035 * k), 0.034 * k, 0.07 * k, r2=0.042 * k, seg=10), K.torus(q, V(x + 0.05 * k, y, z + 0.037 * k), 0.022 * k, 0.007 * k, axis=Y, seg=8, ring=4)))
    d('tea', lambda q: q.cyl(V(x, y, z + 0.069 * k), 0.034 * k, 0.006, seg=10))


def steam(d, c, m='white', k=1.0):
    """Four little clouds, one above the other."""
    d(m, lambda q: [q.blob(V(*c) + V(x, 0, z) * k, (r * k, r * 0.9 * k, r * 0.8 * k), seg=8, rings=5) for x, z, r in ((0, 0.02, 0.022), (0.03, 0.08, 0.034), (0.07, 0.1, 0.026), (0.0, 0.17, 0.042), (-0.045, 0.16, 0.028), (0.04, 0.265, 0.03))])


def tea_break():
    """In front: they have tea on the coin that they earned."""
    c = V(1.8, -2.42, 0)

    def coin(q):
        q.cyl(V(0, 0, 0.46), 0.66, 0.1, seg=36, bev=0.018).cyl(V(0, 0, 0.2), 0.3, 0.09, seg=22, bev=0.015).cyl(V(0.03, 0.01, 0.1), 0.3, 0.09, seg=22, bev=0.015).cyl(V(-0.02, 0.02, 0.3), 0.3, 0.09, seg=22, bev=0.015).cyl(V(0.02, 0.0, 0.375), 0.3, 0.06, seg=22)
        q.cyl(V(0, 0, 0.03), 0.3, 0.06, seg=22)
    f = Fine()
    f.px.cyl(V(c.x, c.y, ZF + 0.255), 0.66, 0.51, seg=20)
    f.look(lambda q: into(q, coin, at_(c + Z * ZF)))
    tb = part('coin_table', 'gold', f)
    z = ZF + 0.51
    g = at_(V(c.x, c.y, z), 24)
    onto(tb, 'gold', lambda q: K.torus(q, V(0, 0, 0.0), 0.6, 0.02, seg=36, ring=5), g)
    words(tb, 'copper', 'MUNT', g @ Matrix.Translation(V(0, -0.33, 0.001)), 0.17, 0.008, 0.004)
    scr(tb, V(c.x, c.y, z) + V(0.36, -0.36, 0), Z, True)
    anchor(R.host_at(CARPET, c.x, c.y), V(c.x, c.y, FZ), Z)
    # the pot
    o = V(c.x + 0.24, c.y + 0.14, z + GAP)
    p, d = on(tb, 'teapot', 'blue', o, (0.24, 0.24), 0.52, lambda q: q.lathe([(0.12, 0.0), (0.2, 0.05), (0.255, 0.16), (0.24, 0.28), (0.15, 0.38), (0.13, 0.39)], seg=26), -30)
    d('white', lambda q: q.lathe([(0.256, 0.13), (0.262, 0.16), (0.256, 0.2)], seg=26))
    d('blue', lambda q: (q.lathe([(0.15, 0.39), (0.13, 0.42), (0.05, 0.45), (0.04, 0.45)], seg=20), q.tube(*K.flowing([V(-0.2, 0, 0.12), V(-0.33, 0, 0.18), V(-0.36, 0, 0.3), V(-0.43, 0, 0.37)], [0.065, 0.05, 0.036, 0.034], 3), seg=9), q.tube(*K.flowing([V(0.2, 0, 0.3), V(0.36, 0, 0.32), V(0.36, 0, 0.14), V(0.22, 0, 0.1)], 0.026, 3), seg=7)))
    d('red', lambda q: q.blob(V(0, 0, 0.485), (0.045, 0.045, 0.04), seg=10, rings=6))
    d('white', lambda q: [q.box(V(-0.105 + 0.03 * i, -0.262, 0.13 + 0.03 * k), V(-0.08 + 0.03 * i, -0.235, 0.155 + 0.03 * k)) for i, k in ((0, 2), (1, 3), (2, 2), (3, 1), (4, 2), (5, 3), (6, 2))])
    steam(d, (-0.45, 0, 0.42), k=1.1)
    # sugar, in pixels
    o = V(c.x - 0.42, c.y - 0.2, z + GAP)
    p, d = on(tb, 'sugar_pixels', 'chrome', o, (0.165, 0.165), 0.24, lambda q: q.lathe([(0.06, 0), (0.1, 0.02), (0.13, 0.1), (0.125, 0.11), (0.0, 0.07)], seg=18), 10, at=(0, 0, 0.24))
    r = random.Random(2)
    for m, n in (('white', 7), ('pink', 3)):
        d(m, lambda q: [q.box(V(-0.026, -0.026, -0.026), V(0.026, 0.026, 0.026), 0, at_(V(r.uniform(-0.06, 0.06), r.uniform(-0.06, 0.06), 0.1 + 0.028 * i), r.uniform(0, 80)))for i in range(5 if n > 5 else 3)])
    for a, b, m in ((-0.2, 0.36, 'white'), (-0.05, -0.12, 'pink'), (0.02, -0.55, 'white')):
        w = lambda mm, fn_: onto(tb, mm, fn_, at_(V(c.x, c.y, z)))  # noqa: E731
        cup(w, a, b, 0.0, m)
    # ----- who sits round it, on gumballs
    seats = {}
    for nm, x, y, m in (('left', 0.7, -2.42, 'red'), ('back', 1.3, -1.5, 'yellow'), ('right', 2.42, -1.42, 'green')):
        p, d = stand('gumball_seat', m, x, y, (0.18, 0.18), 0.3, lambda q: q.blob(V(0, 0, 0.16), (0.18, 0.18, 0.16), seg=18, rings=10), at=False)
        seats[nm] = p, V(x, y, ZF + 0.3 + GAP)
        d('white', lambda q: q.blob(V(-0.06, -0.1, 0.25), (0.035, 0.03, 0.02), seg=7, rings=4))
    h, o = seats['left']
    p, d = alien(h, 'pink_invader', 'al_b', UFO, 0.07, o, 78, arms=((-1, -0.12, 0.28), (1, -0.1, 0.22)), leg=0.04, feet=False, look=(0, 0.5))
    d('al_b', lambda q: [q.box(V(s * 0.14 - 0.03, -0.2, 0.02), V(s * 0.14 + 0.03, -0.05, 0.08)).box(V(s * 0.14 - 0.03, -0.24, -0.27), V(s * 0.14 + 0.03, -0.18, 0.08)) for s in (-1, 1)])
    d('black', lambda q: [q.box(V(s * 0.14 - 0.04, -0.29, -0.29), V(s * 0.14 + 0.04, -0.17, -0.24)) for s in (-1, 1)])
    cup(d, -0.29, -0.24, 0.31, 'yellow')
    # Snelle Henk is from the racing game next door, and knows more about tea breaks than anybody
    h, o = seats['back']
    p, d, H = sitter(h, 'snelle_henk', 'red', o, 14, 0.0, lambda q: q.box(V(-0.12, -0.1, 0), V(0.12, 0.12, 0.012)), 'red', 1.12, (0.2, 0.2), legs='down', trousers='red', hair=None, arms=((-0.1, -0.2, 0.3), (0.2, -0.17, 0.2)), nod=4)
    onto(p, 'white', lambda q: (q.blob(V(0, 0.018, 0.425), (0.1, 0.098, 0.095), seg=16, rings=10), q.cyl(V(0, -0.092, 0.225), 0.05, 0.012, axis=Y, seg=16)), H)
    onto(p, 'red', lambda q: (q.box(V(-0.02, -0.07, 0.505), V(0.02, 0.1, 0.527), 0.006), q.tube([V(-0.093, -0.04, 0.44), V(-0.055, -0.1, 0.475), V(0.055, -0.1, 0.475), V(0.093, -0.04, 0.44)], [0.014] * 4, seg=5)), H)
    words(p, 'black', '7', H @ facing(V(0, -0.0985, 0.225), -Y), 0.065, 0.005)
    onto(p, 'skin', lambda q: q.blob(V(0, -0.075, 0.395), (0.062, 0.03, 0.05), seg=10, rings=6), H)
    onto(p, 'black', lambda q: ([q.blob(V(s * 0.026, -0.104, 0.405), (0.009, 0.006, 0.012), seg=6, rings=4) for s in (-1, 1)], q.tube([V(-0.03, -0.1, 0.372), V(0, -0.108, 0.364), V(0.03, -0.1, 0.372)], [0.005] * 3, seg=4)), H)
    cup(d, -0.12, -0.24, 0.32, 'white', 1.2)
    h, o = seats['right']
    p, d = alien(h, 'green_invader', 'al_d', UFO_B, 0.062, o, -34, arms=((-1, -0.14, 0.2), (1, -0.02, 0.5)), leg=0.04, feet=False, eyes=((-0.2, 0.55), (0.2, 0.55)), look=(-0.6, 0))
    d('al_d', lambda q: [q.box(V(s * 0.12 - 0.03, -0.2, 0.02), V(s * 0.12 + 0.03, -0.05, 0.08)).box(V(s * 0.12 - 0.03, -0.24, -0.27), V(s * 0.12 + 0.03, -0.18, 0.08)) for s in (-1, 1)])
    d('black', lambda q: [q.box(V(s * 0.12 - 0.04, -0.29, -0.29), V(s * 0.12 + 0.04, -0.17, -0.24)) for s in (-1, 1)])
    d('copper', lambda q: q.cyl(V(0.27, -0.13, 0.57), 0.05, 0.02, axis=Y, seg=12))                   # a biscuit
    # ----- the hero of the game has been on its feet since 1982
    c = V(3.12, -2.05, ZF)
    p, d = alien(R.host_at(CARPET, c.x, c.y), 'hero_ship', 'al_a', SHIP, 0.085, c, -66, leg=0.24, eyes=((-0.17, 0.36), (0.17, 0.36)), arms=((-1, -0.1, 0.45), (1, -0.1, 0.45)), at=(0, 0, 0.92), shut=True, feet=False)
    d('al_a', lambda q: [q.box(V(s * 0.1 - 0.035, -0.18, 0.05), V(s * 0.1 + 0.035, 0.0, 0.25)) for s in (-1, 1)])
    d('white', lambda q: (K.hoop(q, [(0.24, 0.0), (0.29, 0.2), (0.32, 0.2), (0.27, 0.0)], V(0, -0.14, 0), seg=22), q.cyl(V(0, -0.14, 0.02), 0.25, 0.03, seg=20)))
    d('blue', lambda q: q.cyl(V(0, -0.14, 0.14), 0.27, 0.02, seg=20))
    d('white', lambda q: [q.blob(V(-0.14 + 0.28 * math.cos(a) * 0.6 + 0.1, -0.14 + 0.18 * math.sin(a), 0.16), (0.035, 0.035, 0.025), seg=7, rings=4) for a in (0.3, 1.4, 2.6, 3.9, 5.2)])
    d('red', lambda q: q.box(V(-0.36, -0.13, 0.5), V(0.36, -0.1, 0.555), 0.004).box(V(0.16, -0.14, 0.32), V(0.24, -0.11, 0.52), 0.004))      # a towel
    d('white', lambda q: q.box(V(-0.1, -0.135, 0.73), V(0.1, -0.1, 0.79), 0.01))                                                               # a cold flannel
    words(p, 'red', 'HELD', at_(c, -66) @ facing(V(0, -0.432, 0.1), -Y), 0.08, 0.003)
    # ----- rock, paper, scissors, for asteroids
    for x, t, m in ((-0.62, 78, 'al_c'), (0.32, -78, 'al_e')):
        o = V(x - 0.2, -3.2, ZF)
        p, d = alien(R.host_at(CARPET, o.x, o.y), 'asteroid', m, STONE, 0.09, o, t, arms=((-1, -0.02, 0.2), (1, -0.24, 0.32)), d=0.3, eyes=((-0.2, 0.62), (0.2, 0.62)), mouth='smile' if x < 0 else 'sad')
        d('art_a' if x < 0 else 'copper', lambda q: [q.box(V(a - 0.045, -0.158, b - 0.045), V(a + 0.045, -0.145, b + 0.045)) for a, b in ((-0.17, 0.22), (0.18, 0.5), (0.06, 0.2))])
    o = V(-0.36, -2.5, ZF)
    p, d = on(R.host_at(CARPET, o.x, o.y), 'scoreboard', 'panel', o, (0.36, 0.165), 0.74, lambda q: q.box(V(-0.36, -0.02, 0.2), V(0.36, 0.01, 0.74), 0.008), 14)
    d('wood', lambda q: [(K.bar(q, V(s * 0.3, -0.05, 0), V(s * 0.24, 0.0, 0.74), 0.03, 0.03), K.bar(q, V(s * 0.3, 0.15, 0), V(s * 0.24, 0.02, 0.7), 0.026, 0.026)) for s in (-1, 1)])
    g = at_(o, 14)
    for z, a, b in ((0.62, 'STEEN', 'STEEN'), (0.49, 'STEEN', 'STEEN'), (0.36, 'STEEN', 'STEEN')):
        for x, s in ((-0.17, a), (0.17, b)):
            words(p, 'cream', s, g @ facing(V(x, -0.0205, z), -Y), 0.07, 0.002, fit=0.27)
    words(p, 'pix_c', '0 - 0', g @ facing(V(0, -0.0205, 0.26), -Y), 0.075, 0.003)
    # ----- the explosion is working on itself
    o = V(0.7, -3.42, ZF)
    p, d = alien(R.host_at(CARPET, o.x, o.y), 'explosion', 'al_e', BOOM, 0.075, o, 8, leg=0.07, shut=True, feet=False, eyes=((-0.13, 0.52), (0.13, 0.52)), arms=(), at=(0, 0, 0.6), h=0.6)
    d('al_c', lambda q: q.box(V(-0.12, -0.108, 0.22), V(0.12, -0.099, 0.44)))
    d('black', lambda q: ([q.box(V(s * 0.06 - 0.03, -0.114, 0.35), V(s * 0.06 + 0.03, -0.106, 0.366)) for s in (-1, 1)], q.box(V(-0.03, -0.114, 0.285), V(0.03, -0.106, 0.3))))
    d('al_e', lambda q: [q.tube([V(s * 0.1, -0.02, 0.09), V(s * 0.27, -0.14, 0.05), V(-s * 0.06, -0.24, 0.05)], [0.045, 0.04, 0.035], seg=6) for s in (-1, 1)] and [q.tube([V(s * 0.2, 0, 0.32), V(s * 0.33, -0.08, 0.24), V(s * 0.27, -0.17, 0.13)], [0.028, 0.026, 0.026], seg=5) for s in (-1, 1)])
    d('plum', lambda q: q.box(V(-0.42, -0.33, 0.0), V(0.42, 0.16, 0.018), 0.006))
    d('white', lambda q: (q.blob(V(0.36, -0.03, 0.69), (0.21, 0.02, 0.1), seg=16, rings=7), q.prism([V(0.2, -0.03, 0.67), V(0.14, -0.03, 0.57), V(0.28, -0.03, 0.62)], Y * 0.012)))
    words(p, 'al_b', 'OMMM', at_(o, 8) @ facing(V(0.36, -0.0505, 0.69), -Y), 0.13, 0.005, fit=0.33)


def parking():
    """The racing car of Snelle Henk, where only pixels may park."""
    c = V(-2.55, -2.95, ZF)

    def hull(q):
        K.blend(q, [(V(0, 0.05, 0.15), (0.17, 0.4, 0.075)), (V(0, -0.38, 0.12), (0.1, 0.28, 0.05)), (V(0, 0.22, 0.2), (0.11, 0.22, 0.1))], 0.045)
    p, d = on(R.host_at(CARPET, c.x, c.y), 'racing_car', 'red', c, (0.32, 0.6), 0.34, hull, -52, at=(0, 0.3, 0.34))
    d('white', lambda q: (q.box(V(-0.3, -0.62, 0.06), V(0.3, -0.5, 0.09), 0.008), q.box(V(-0.28, 0.44, 0.31), V(0.28, 0.58, 0.34), 0.008), [q.box(V(s * 0.27 - 0.012, 0.42, 0.18), V(s * 0.27 + 0.012, 0.6, 0.36), 0.004) for s in (-1, 1)]))
    d('white', lambda q: q.box(V(-0.025, -0.42, 0.165), V(0.025, -0.1, 0.215), 0.01).cyl(V(0, -0.38, 0.172), 0.075, 0.01, axis=V(0, -0.18, 1), seg=16))
    d('black', lambda q: ([(q.cyl(V(s * 0.27, y, 0.115), r, 0.12, axis=X, seg=18, bev=0.015)) for s in (-1, 1) for y, r in ((-0.36, 0.105), (0.36, 0.125))], q.blob(V(0, 0.02, 0.23), (0.09, 0.13, 0.05), seg=12, rings=6), [K.bar(q, V(s * 0.25, y, 0.12), V(s * 0.06, y + 0.04, 0.16), 0.014, 0.014) for s in (-1, 1) for y in (-0.36, 0.3)]))
    d('chrome', lambda q: [q.cyl(V(s * 0.335, y, 0.115), 0.05, 0.012, axis=X, seg=12) for s in (-1, 1) for y in (-0.36, 0.36)])
    words(p, 'black', '7', at_(c, -52) @ Matrix.Translation(V(0, -0.38, 0.186)) @ Matrix.Rotation(0.18, 4, 'X'), 0.11, 0.008)
    d('cream', lambda q: q.box(V(-0.06, -0.14, 0.0), V(0.06, -0.135, 0.16), 0, Matrix.Translation(V(0.0, -0.02, 0.2)) @ Matrix.Rotation(-0.5, 4, 'X')))                      # a ticket
    c = V(-3.55, -3.45, ZF)
    p, d = on(R.host_at(CARPET, c.x, c.y), 'parking_sign', 'steel', c, (0.17, 0.17), 1.0, lambda q: q.cyl(V(0, 0, 0.5), 0.02, 1.0, seg=8).cyl(V(0, 0, 0.015), 0.12, 0.03, seg=16), 20)
    d('blue', lambda q: q.box(V(-0.22, -0.035, 0.45), V(0.22, -0.018, 0.96), 0.01))
    g = at_(c, 20)
    words(p, 'white', 'P', g @ facing(V(0, -0.036, 0.8), -Y), 0.23, 0.012)
    words(p, 'white', 'ALLEEN', g @ facing(V(0, -0.036, 0.61), -Y), 0.07, 0.003)
    words(p, 'white', 'PIXELS', g @ facing(V(0, -0.036, 0.52), -Y), 0.07, 0.003)


def ladder_and_mice(st, pl, ap, seat, top_of_seat):
    """How they came down, and whose coin it was."""
    x, y1 = CX - 0.69 * S, CY - 1.9 * S - GAP
    zt = (CAB @ V(0, 0, 3.3)).z
    f = Fine()
    f.px.box(V(x - 0.25, y1 - 0.15, ZF), V(x + 0.25, y1, zt), 0)

    def rope(q):
        for s in (-1, 1):
            q.tube(*K.flowing([V(x + s * 0.2, y1 - 0.02, zt + 0.02), V(x + s * 0.21, y1 - 0.08, zt - 0.5), V(x + s * 0.19, y1 - 0.09, zt - 1.6), V(x + s * 0.22, y1 - 0.09, ZF + 0.02)], 0.02, 4), seg=6)
        for k in range(11):
            z = ZF + 0.12 + 0.235 * k
            if z < zt:
                q.cyl(V(x, y1 - 0.085, z), 0.022, 0.46, axis=X, seg=7)
        for s in (-1, 1):                                             # its hooks
            q.tube([V(x + s * 0.2, y1 - 0.03, zt - 0.05), V(x + s * 0.2, y1 - 0.02, zt + 0.06), V(x + s * 0.2, y1 + 0.1, zt + 0.07)], [0.022] * 3, seg=6)
    f.look(rope)
    ld = part('rope_ladder', 'wood', f)
    scr(ld, V(x, y1 - 0.15, ZF + 0.33), -Y, True)
    deco(ld, 'steel', Shape().box(V(x - 0.09, y1 - 0.15, ZF + 0.24), V(x + 0.09, y1 - 0.06, ZF + 0.42), 0.01))
    # the score is coming down as well
    for s, z, m in (('4', ZF + 1.72, 'al_a'), ('2', ZF + 0.92, 'al_a')):
        anchor(ld, V(x, y1 - 0.15, z + 0.3), -Y)
        p, d = alien(None, 'digit', m, DIGIT[s], 0.09, V(x, y1 - 0.15 - 0.17, z), 0, leg=0.1, eyes=((-0.1, 0.72), (0.18, 0.72)) if s == '2' else ((-0.2, 0.6), (0.2, 0.6)), arms=(), d=0.16, at=(0, -0.17, 0.3), n=(0, -1, 0), mouth=None)
        d(m, lambda q: [q.tube([V(e * 0.2, 0, 0.35), V(e * 0.26, 0.05, 0.5), V(e * 0.2, 0.14, 0.6)], [0.024] * 3, seg=4) for e in (-1, 1)])
        d('chrome', lambda q: q.box(V(-0.07, -0.17, 0.23), V(0.07, -0.05, 0.37), 0.01))
    # the players: it was their coin
    c = CAB @ (F_DECK @ V(-0.68, 0.04, 0.9))
    p, d = R.pet(B, 'mouse_on_the_joystick', 'mouse', c + Z * GAP, 178, 0.95, st, arms=((-0.2, -0.1, 0.5), (0.2, -0.1, 0.5)))
    d('red', lambda q: K.hoop(q, [(0.112, 0.35), (0.145, 0.19), (0.135, 0.19), (0.1, 0.35)], seg=16))
    c = CAB @ (F_DECK @ V(0.24, 0.06, 0.15))
    p, d = R.pet(B, 'mouse_on_the_buttons', 'mouse', c + Z * GAP, 176, 0.98, None, arms=((-0.2, -0.05, 0.52), (0.2, -0.05, 0.52)))
    anchor(pl, c, Z)
    d('blue', lambda q: K.hoop(q, [(0.112, 0.35), (0.145, 0.19), (0.135, 0.19), (0.1, 0.35)], seg=16))
    p, d = R.pet(B, 'mouse_with_a_megaphone', 'mouse', top_of_seat + Z * GAP, 128, 1.0, seat, arms=((-0.12, -0.2, 0.42), (0.2, -0.05, 0.24)))
    d('yellow', lambda q: q.cyl(V(-0.05, -0.27, 0.45), 0.03, 0.22, axis=V(0, -1, 0.35), r2=0.1, seg=16))
    d('white', lambda q: (q.box(V(0.06, 0.05, 0.62), V(0.8, 0.075, 0.98), 0.02), q.cyl(V(0.2, 0.06, 0.4), 0.012, 0.6, seg=6)))
    g = at_(top_of_seat + Z * GAP, 128)
    for a, b in ((Y, 0.0765), (-Y, 0.0485)):
        words(p, 'red', 'MIJN', g @ facing(V(0.43, b, 0.88), a), 0.12, 0.006)
        words(p, 'red', 'MUNT!', g @ facing(V(0.43, b, 0.72), a), 0.12, 0.006)


def on_top():
    """The warmest place in the building."""
    p0 = next(o for o in bpy.context.scene.objects if o.name == 'top')
    c = CAB @ V(-0.1, -0.46, 6.91)
    p, d = on(p0, 'cat', 'cat', c + Z * GAP, (0.36, 0.2), 0.3, lambda q: K.blend(q, [(V(0.06, 0, 0.13), (0.27, 0.17, 0.13)), (V(0.2, 0.03, 0.15), (0.15, 0.15, 0.13)), (V(-0.24, -0.05, 0.12), (0.115, 0.11, 0.095))], 0.04), 0, at=(0.08, 0, 0.27))
    d('cat', lambda q: ([q.cyl(V(-0.24 + s * 0.065, -0.03, 0.225), 0.035, 0.07, r2=0.004, seg=6) for s in (-1, 1)], q.tube(*K.flowing([V(0.28, 0.02, 0.08), V(0.38, -0.12, 0.07), V(0.32, -0.3, 0.05), V(0.33, -0.36, -0.22), V(0.27, -0.36, -0.36)], [0.045, 0.045, 0.042, 0.04, 0.03], 4), seg=8)))
    d('white', lambda q: q.blob(V(-0.27, -0.145, 0.085), (0.05, 0.03, 0.035), seg=9, rings=5))
    d('black', lambda q: [q.tube([V(-0.26 + s * 0.05 - 0.022, -0.147, 0.135), V(-0.26 + s * 0.05, -0.152, 0.125), V(-0.26 + s * 0.05 + 0.022, -0.147, 0.135)], [0.006] * 3, seg=4) for s in (-1, 1)])
    d('pink', lambda q: q.blob(V(-0.27, -0.175, 0.1), (0.012,) * 3, seg=6, rings=4))
    d('copper', lambda q: [q.tube([V(0.02 + 0.09 * i, -0.13, 0.2), V(0.02 + 0.09 * i, -0.02, 0.264), V(0.02 + 0.09 * i, 0.12, 0.215)], [0.014, 0.016, 0.014], seg=4) for i in range(4)])


# ===================================================================== on the right =====================================================================
def right_side(gum, lid, top_of_lid, tub, tub_fr):
    # ----- a coin on a string: it works, that's the trouble
    c = V(2.3, 0.32, ZF)
    p, d = alien(R.host_at(CARPET, c.x, c.y), 'coin_on_a_string', 'al_d', UFO, 0.066, c, 168, leg=0.2, arms=((-1, -0.12, 0.62), (1, -0.02, 0.28)), look=(0.6, 0.3))
    d('white', lambda q: q.tube([V(-0.28, -0.22, 0.62), V(-0.16, -0.36, 0.75), V(-0.02, -0.45, 0.6), V(-0.02, -0.45, 0.42)], [0.007] * 4, seg=4))
    d('gold', lambda q: q.cyl(V(-0.02, -0.45, 0.36), 0.07, 0.022, axis=Y, seg=16))
    # what it has won so far
    c = V(3.3, 0.6, ZF)
    p, d = stand('winnings', 'red', c.x, c.y, (0.2, 0.2), 0.4, lambda q: q.blob(V(-0.08, -0.05, 0.1), (0.1,) * 3, seg=12, rings=7), 0)
    for m, a, b, z in (('yellow', 0.11, -0.06, 0.1), ('blue', 0.02, 0.12, 0.1), ('green', 0.02, 0.0, 0.25), ('neon_a', -0.14, 0.1, 0.1), ('white', 0.12, 0.1, 0.1)):
        d(m, lambda q: q.blob(V(a, b, z), (0.1,) * 3, seg=12, rings=7))
    d('red', lambda q: q.blob(V(0.01, 0.01, 0.31), (0.09,) * 3, seg=12, rings=7))
    # ----- a deckchair in the light of the machine
    c = V(1.5, 0.35, ZF)
    p, d = on(R.host_at(CARPET, c.x, c.y), 'deckchair', 'wood', c, (0.24, 0.34), 0.62, lambda q: [(K.bar(q, V(s * 0.21, -0.32, 0.18), V(s * 0.21, 0.34, 0.6), 0.03, 0.03), K.bar(q, V(s * 0.21, 0.24, 0.0), V(s * 0.21, -0.18, 0.28), 0.03, 0.03), K.bar(q, V(s * 0.21, -0.3, 0.0), V(s * 0.21, -0.3, 0.2), 0.03, 0.03)) for s in (-1, 1)], -38, at=(0, 0.02, 0.6))
    for i in range(5):
        d(('neon_b', 'white')[i % 2], lambda q: q.prism([V(-0.19 + 0.076 * i, -0.3, 0.2), V(-0.19 + 0.076 * i, 0.0, 0.24), V(-0.19 + 0.076 * i, 0.32, 0.57), V(-0.19 + 0.076 * i, 0.3, 0.59), V(-0.19 + 0.076 * i, -0.01, 0.26), V(-0.19 + 0.076 * i, -0.3, 0.22)], X * 0.076))
    tilt = Matrix.Translation(V(0, 0.02, 0.26)) @ Matrix.Rotation(-0.75, 4, 'X')
    d('al_b', lambda q: into(q, lambda s: sprite(s, UFO_B, 0.05, 0.0, 0.12), tilt))
    d('black', lambda q: into(q, lambda s: s.box(V(-0.16, -0.085, 0.13), V(-0.02, -0.06, 0.2)).box(V(0.02, -0.085, 0.13), V(0.16, -0.06, 0.2)).box(V(-0.17, -0.08, 0.18), V(0.17, -0.062, 0.2)), tilt))
    d('al_b', lambda q: [q.box(V(s * 0.09 - 0.025, -0.42, 0.21), V(s * 0.09 + 0.025, 0.0, 0.26)) for s in (-1, 1)])
    d('al_c', lambda q: q.cyl(V(0, 0.03, 0.57), 0.08, 0.07, seg=14).cyl(V(0, 0.03, 0.53), 0.15, 0.02, seg=18))
    # ----- the nought has found the straw
    p, d = on(lid, 'nought', 'al_a', top_of_lid + Z * GAP + V(-0.03, -0.03, 0), (0.17, 0.17), 0.3, lambda q: sprite(q, DIGIT['0'], 0.075, 0.0, 0.16), 28, at=(0, 0, 0.375), n=(0, 0, 1))
    # ----- the bullets are the smallest, and it's a ball pit to them
    g = tub_fr
    k = S
    zz = (tub_fr @ V(0, 0, 0)).z + 0.92 * k
    cc = tub_fr @ V(0, 0, 0)
    fr = Matrix.Translation(V(cc.x, cc.y, zz)) @ Matrix.Rotation(-0.5, 4, 'Z')
    f = Fine()
    f.px.box(V(-0.3, -0.2, 0.01), V(0.3, 0.2, 0.44), 0, fr)
    ys = ((-0.19, -0.02, 0.12), (0.0, 0.07, 0.2), (0.19, -0.05, 0.1))
    f.look(lambda q: into(q, lambda s: [s.box(V(a - 0.05, b - 0.05, h - 0.02), V(a + 0.05, b + 0.05, h + 0.22), 0.01) for a, b, h in ys], fr))
    p = part('ball_pit', 'al_c', f)
    onto(p, 'white', lambda q: [q.box(V(a + e * 0.024 - 0.018, b - 0.058, h + 0.12), V(a + e * 0.024 + 0.018, b - 0.048, h + 0.17)) for a, b, h in ys for e in (-1, 1)], fr)
    onto(p, 'black', lambda q: ([q.box(V(a + e * 0.024 - 0.008, b - 0.062, h + 0.13), V(a + e * 0.024 + 0.01, b - 0.056, h + 0.155)) for a, b, h in ys for e in (-1, 1)], [q.box(V(a - 0.022, b - 0.056, h + 0.06), V(a + 0.022, b - 0.049, h + 0.085)) for a, b, h in ys]), fr)
    onto(p, 'al_c', lambda q: [q.tube([V(a + e * 0.05, b, h + 0.06), V(a + e * 0.1, b - 0.02, h + 0.12), V(a + e * 0.1, b - 0.02, h + 0.23)], [0.016] * 3, seg=4) for a, b, h in ys for e in (-1, 1)], fr)
    scr(p, fr @ V(0.0, 0.07, 0.44), Z, True)
    anchor(tub, fr @ V(0, 0, 0), Z)


# ===================================================================== on the left =====================================================================
def queue():
    # ----- Granny, first in line since 1982. The high scores are all hers
    c = V(-2.95, 0.15, ZF)
    p, d, H = sitter(R.host_at(CARPET, c.x, c.y), 'granny', 'steel', c, -62, 0.34, lambda q: ([(q.tube([V(s * 0.17, 0.17, 0.72), V(s * 0.17, -0.18, 0.0)], [0.014] * 2, seg=5), q.tube([V(s * 0.17, -0.18, 0.34), V(s * 0.17, 0.2, 0.0)], [0.014] * 2, seg=5)) for s in (-1, 1)]), 'plum', 1.18, (0.2, 0.24), legs='down', trousers='grey', hair='grey', style='bun', arms=((-0.07, -0.17, 0.17), (0.07, -0.17, 0.17)), nod=8)
    d('red', lambda q: (q.box(V(-0.17, -0.16, 0.31), V(0.17, 0.15, 0.335), 0.006), q.box(V(-0.17, 0.13, 0.5), V(0.17, 0.155, 0.7), 0.006)))
    onto(p, 'black', lambda q: [K.torus(q, V(s * 0.03, -0.085, 0.405), 0.022, 0.004, axis=Y, seg=10, ring=4) for s in (-1, 1)], H)
    d('chrome', lambda q: [q.cyl(V(s * 0.03, -0.24, 0.58), 0.006, 0.26, axis=V(s * 0.8, -0.2, 0.7), seg=5) for s in (-1, 1)])
    d('neon_b', lambda q: q.tube(*K.flowing([V(0, -0.25, 0.55), V(-0.02, -0.27, 0.4), V(0.02, -0.3, 0.22), V(-0.08, -0.33, 0.03), V(-0.25, -0.38, 0.02), V(-0.3, -0.24, 0.02)], [0.05, 0.055, 0.05, 0.045, 0.045, 0.03], 3), seg=4))
    d('gold', lambda q: [q.cyl(V(0.29, 0.02, 0.012 + 0.024 * i), 0.055, 0.022, seg=14) for i in range(13)])
    d('cream', lambda q: q.box(V(-0.2, 0.158, 0.46), V(0.2, 0.168, 0.72), 0.004))
    g = at_(c, -62)
    words(p, 'red', 'EERSTE', g @ facing(V(0, 0.169, 0.645), Y), 0.085, 0.004, fit=0.34)
    words(p, 'ink', 'SINDS 1982', g @ facing(V(0, 0.169, 0.53), Y), 0.06, 0.003, fit=0.34)
    # ----- behind her
    c = V(-3.05, 1.02, ZF)
    p, d = on(R.host_at(CARPET, c.x, c.y), 'snail', 'snail', c, (0.17, 0.3), 0.42, lambda q: None, -14, at=(0, 0.06, 0.4))
    K.snail(lambda m, fn_: d(m, fn_), 1.1, line='pale')
    d('red', lambda q: q.blob(V(0, -0.21, 0.225), (0.075, 0.075, 0.05), seg=10, rings=6))
    c = V(-2.98, 1.62, ZF)
    p, d = R.pet(B, 'frog_with_a_book', 'frog', c, -30, 0.85, R.host_at(CARPET, c.x, c.y), arms=((-0.1, -0.2, 0.3), (0.1, -0.2, 0.3)), nod=12)
    d('cream', lambda q: (q.box(V(-0.13, -0.24, 0.27), V(0.0, -0.225, 0.43), 0, Matrix.Rotation(0.15, 4, 'Z')), q.box(V(0.0, -0.24, 0.27), V(0.13, -0.225, 0.43), 0, Matrix.Rotation(-0.15, 4, 'Z'))))
    d('red', lambda q: (q.box(V(-0.14, -0.252, 0.26), V(0.0, -0.241, 0.44), 0, Matrix.Rotation(0.15, 4, 'Z')), q.box(V(0.0, -0.252, 0.26), V(0.14, -0.241, 0.44), 0, Matrix.Rotation(-0.15, 4, 'Z'))))
    c = V(-2.9, 2.3, ZF)
    p, d = R.pet(B, 'hedgehog_with_flask', 'hedgehog', c, -20, 0.85, R.host_at(CARPET, c.x, c.y), arms=((-0.16, -0.12, 0.3), (0.1, -0.18, 0.3)))
    d('plum', lambda q: q.cyl(V(-0.16, -0.17, 0.3), 0.04, 0.2, seg=12).cyl(V(-0.16, -0.17, 0.425), 0.03, 0.05, seg=10))
    cup(d, 0.1, -0.22, 0.3, 'red')
    # ----- the ropes and the sign
    for i, (a, b) in enumerate(((-0.45, 0.62), (1.0, 1.86))):
        f = Fine()
        x = -2.38
        f.px.box(V(x - 0.165, a, ZF), V(x + 0.165, b, ZF + 0.62), 0)
        f.look(lambda q: [(q.cyl(V(x, y, ZF + 0.3), 0.022, 0.6, seg=10), q.cyl(V(x, y, ZF + 0.02), 0.11, 0.04, seg=18, bev=0.01), q.blob(V(x, y, ZF + 0.61), (0.045,) * 3, seg=9, rings=6)) for y in (a + 0.12, b - 0.12)])
        p = part('rope_barrier', 'gold', f)
        deco(p, 'red', Shape().tube(*K.flowing([V(x, a + 0.12, ZF + 0.54), V(x, a * 0.75 + b * 0.25 + 0.03, ZF + 0.42), V(x, (a + b) / 2, ZF + 0.38), V(x, a * 0.25 + b * 0.75 - 0.03, ZF + 0.42), V(x, b - 0.12, ZF + 0.54)], 0.03, 3), seg=7))
        ys = a + 0.17 if i == 0 else (a + b) / 2 - 0.02
        scr(p, V(x - 0.165, ys, ZF + 0.44), -X, True)
        deco(p, 'gold', Shape().cyl(V(x - 0.085, ys, ZF + 0.44), 0.075, 0.16, axis=X, seg=16, bev=0.012))
        anchor(R.host_at(CARPET, x, (a + b) / 2), V(x, (a + b) / 2, FZ), Z)
    c = V(-3.45, -0.62, ZF)
    p, d = on(R.host_at(CARPET, c.x, c.y), 'waiting_sign', 'steel', c, (0.17, 0.17), 1.04, lambda q: q.cyl(V(0, 0, 0.5), 0.02, 1.0, seg=8).cyl(V(0, 0, 0.015), 0.12, 0.03, seg=16), -62)
    d('neon_c', lambda q: q.box(V(-0.33, -0.035, 0.53), V(0.33, -0.018, 1.03), 0.008))
    g = at_(c, -62)
    for s, z, h in (('WACHTTIJD', 0.93, 0.085), ('VANAF HIER:', 0.82, 0.06), ('2 KOPJES', 0.71, 0.085), ('THEE', 0.61, 0.075)):
        words(p, 'ink', s, g @ facing(V(0, -0.036, z), -Y), h, 0.004, fit=0.58)


def wall():
    """A piece of the building, behind the queue."""
    x0, x1, y0, y1, z1 = -3.85, -2.0, 2.86, 3.02, FZ + 2.72
    xm = (x0 + x1) / 2
    f = Fine()
    f.px.box(V(x0, y0 - 0.17, ZF), V(x1, y1, ZF + 0.2), 0).box(V(x0, y0, ZF + 0.21), V(x1, y1, z1), 0)
    f.box(V(x0, y0, ZF), V(x1, y1, z1), step=0.3, solid=False)
    f.look(lambda q: [q.box(V(x0, y0 - 0.17, ZF), V(x1, y0 + 0.02, ZF + 0.2), 0.02), q.box(V(x0 - 0.03, y0 - 0.05, z1 - 0.12), V(x1 + 0.03, y1 + 0.04, z1), 0.015)])
    p = part('wall', 'side', f)
    deco(p, 'wood', Shape().box(V(x0 + 0.01, y0 - 0.03, ZF + 0.2), V(x1 - 0.01, y0 + 0.01, ZF + 0.86), 0.006).box(V(x0 + 0.01, y1 - 0.01, ZF + 0.02), V(x1 - 0.01, y1 + 0.03, ZF + 0.86), 0.006))
    deco(p, 'boards', Shape().box(V(x0 - 0.01, y0 - 0.06, ZF + 0.84), V(x1 + 0.01, y1 + 0.06, ZF + 0.92), 0.012))
    g = Shape()
    for k in range(1, 9):
        u = x0 + (x1 - x0) * k / 9
        g.box(V(u - 0.008, y0 - 0.034, ZF + 0.22), V(u + 0.008, y0 - 0.02, ZF + 0.84), 0).box(V(u - 0.008, y1 + 0.02, ZF + 0.04), V(u + 0.008, y1 + 0.034, ZF + 0.84), 0)
    deco(p, 'boards_b', g)
    for y, n in ((y0 - 0.003, -Y), (y1 + 0.003, Y)):                       # rockets went up in this wallpaper as well
        q = Shape()
        for i in range(7):
            for k in range(5):
                u, z = x0 + 0.17 + 0.25 * i, ZF + 1.12 + 0.3 * k + 0.15 * (i % 2)
                R.quad(q, [V(u + a * 0.045, y, z + b * 0.045) for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0))], n)
        decal(deco(p, 'art_b', q))
    for x in (x0 + 0.2, x1 - 0.2):
        scr(p, V(x, y1, ZF + 1.1), Y, x > xm, 0 if x > xm else 0.15)
        scr(p, V(x, y0, ZF + 2.53), -Y, min_cx=0.1)
    for x in (-2.95, -2.2):
        anchor(R.host_at(CARPET, x, y0), V(x, y0 - 0.005, FZ), Z)
    # the sign
    zs = ZF + 1.95
    f = solid(V(xm - 0.8, y0 - 0.16, zs - 0.4), V(xm + 0.8, y0 - GAP, zs + 0.4), lambda q: q.box(V(xm - 0.8, y0 - 0.12, zs - 0.4), V(xm + 0.8, y0 - GAP, zs + 0.4), 0.03))
    a = part('neon_sign', 'art_d', f)
    fr = facing(V(xm, y0 - 0.12, zs), -Y)
    deco(a, 'marquee_b', K.letters(Shape(), 'SPEEL', fr @ Matrix.Translation(V(-0.1, 0.17, 0)), 0.29, 0.03, 0.006, 1.05))
    deco(a, 'pix_b', K.letters(Shape(), 'HAL', fr @ Matrix.Translation(V(0.22, -0.17, 0)), 0.29, 0.03, 0.006, 1.05))
    n_ = Shape()
    q = [fr @ V(*c, 0.012) for c in ((-0.74, -0.34), (0.74, -0.34), (0.74, 0.34), (-0.74, 0.34))]
    for u, v in zip(q, q[1:] + q[:1]):
        n_.tube([u, v], [0.017] * 2, seg=6)
    deco(a, 'pix_a', n_)
    deco(a, 'pix_d', into(Shape(), lambda s: bitmap(s, UFO, Matrix.Identity(4), -0.62, -0.04, 0.046, 0, 0.03), fr))
    scr(a, V(xm - 0.6, y0 - 0.12, zs + 0.18), -Y, True)
    scr(a, V(xm + 0.62, y0 - 0.12, zs + 0.18), -Y, min_cx=0.1)
    anchor(p, V(xm, y0, zs), -Y)
    # the rules of the house
    f = solid(V(xm - 0.36, y0 - 0.16, ZF + 0.42), V(xm + 0.36, y0 - GAP, ZF + 1.4), lambda q: q.box(V(xm - 0.36, y0 - 0.085, ZF + 0.62), V(xm + 0.36, y0 - GAP, ZF + 1.4), 0.006))
    a = part('house_rules', 'cream', f)
    for i, (t, m) in enumerate((('REGELS', 'red'), ('NIET SLAAN', 'ink'), ('NIET DUWEN', 'ink'), ('WEL THEE', 'ink'))):
        words(a, m, t, facing(V(xm, y0 - 0.086, ZF + 1.23 - 0.15 * i), -Y), 0.12 if i == 0 else 0.088, 0.004, fit=0.62)
    deco(a, 'red', Shape().cyl(V(xm, y0 - 0.09, ZF + 1.34), 0.04, 0.14, axis=Y, seg=12))
    scr(a, V(xm, y0 - 0.16, ZF + 1.34), -Y, True)
    anchor(p, V(xm, y0, ZF + 1.12), -Y)
    # and round the back: nobody has ever met him
    f = solid(V(xm - 0.46, y1 + GAP, ZF + 1.2), V(xm + 0.46, y1 + 0.16, ZF + 2.5), lambda q: q.box(V(xm - 0.46, y1 + GAP, ZF + 1.2), V(xm + 0.46, y1 + 0.03, ZF + 2.5), 0.006))
    a = part('missing_poster', 'cream', f)
    F = lambda z: facing(V(xm, y1 + 0.031, z), Y)  # noqa: E731
    words(a, 'red', 'VERMIST', F(ZF + 2.3), 0.17, 0.004, 0.006, fit=0.8)
    deco(a, 'boss', into(Shape(), lambda s: bitmap(s, BOSS, Matrix.Identity(4), -0.35, 0.175, 0.05, 0, 0.012), F(ZF + 1.95)))
    deco(a, 'cream', into(Shape(), lambda s: s.box(V(-0.17, -0.03, 0.01), V(-0.08, 0.04, 0.018)).box(V(0.08, -0.03, 0.01), V(0.17, 0.04, 0.018)), F(ZF + 1.95)))
    deco(a, 'ink', into(Shape(), lambda s: s.box(V(-0.14, -0.03, 0.016), V(-0.1, 0.01, 0.022)).box(V(0.1, -0.03, 0.016), V(0.14, 0.01, 0.022)), F(ZF + 1.95)))
    for i, t in enumerate(('EINDBAAS', 'LAATST GEZIEN:', 'NOOIT')):
        words(a, 'ink', t, F(ZF + 1.62 - 0.13 * i), 0.085, 0.004, fit=0.78)
    deco(a, 'red', Shape().cyl(V(xm, y1 + 0.09, ZF + 2.43), 0.04, 0.14, axis=Y, seg=12))
    scr(a, V(xm, y1 + 0.16, ZF + 2.43), Y, True)
    anchor(p, V(xm, y1, ZF + 1.9), Y)


# ===================================================================== behind it =====================================================================
def backstage():
    yb = CY + 1.63 * S                                                # the back of the cabinet
    # ----- six sockets, and seven plugs
    c = V(1.05, 2.42, ZF)

    def strip(q):
        q.box(V(-0.55, -0.12, 0), V(0.55, 0.12, 0.14), 0.02)
    p, d = on(R.host_at(CARPET, c.x, c.y), 'power_strip', 'white', c, (0.55, 0.17), 0.16, strip, 180, at=(0.4, 0, 0.15))
    d('black', lambda q: [q.cyl(V(x, 0, 0.141), 0.075, 0.006, seg=16) for x in (-0.4, -0.14, 0.13)])
    d('red', lambda q: q.box(V(0.24, -0.05, 0.13), V(0.29, 0.05, 0.155), 0.005))
    d('black', lambda q: (q.box(V(-0.2, -0.05, 0.14), V(-0.08, 0.05, 0.22), 0.012), q.tube(*K.flowing([V(-0.14, 0, 0.2), V(-0.14, 0, 0.3), V(-0.3, 0.05, 0.28), V(-0.42, 0.1, 0.1), V(-0.72, 0.02, 0.03)], 0.02, 3), seg=6),
                          q.box(V(0.07, -0.05, 0.14), V(0.19, 0.05, 0.22), 0.012), q.tube(*K.flowing([V(0.13, 0, 0.2), V(0.13, 0.05, 0.32), V(0.13, 0.3, 0.2), V(0.2, 0.42, 0.05)], 0.02, 3), seg=6)))
    for x, s in ((-0.4, 'SPEL'), (-0.14, 'THEE'), (0.13, 'LICHT')):
        words(p, 'ink', s, at_(c, 180) @ facing(V(x, -0.1215, 0.07), -Y), 0.055, 0.002, fit=0.2)
    # the kettle, and who's minding it
    c = V(1.98, 2.42, ZF)
    p, d = on(R.host_at(CARPET, c.x, c.y), 'kettle', 'chrome', c, (0.24, 0.24), 0.56, lambda q: q.lathe([(0.2, 0.0), (0.21, 0.02), (0.2, 0.3), (0.14, 0.4), (0.06, 0.43), (0.0, 0.43)], seg=24), 200, at=(0, 0, 0.5))
    d('black', lambda q: (q.cyl(V(0, 0, 0.015), 0.225, 0.03, seg=24), q.tube(*K.flowing([V(0.19, 0, 0.32), V(0.31, 0, 0.36), V(0.33, 0, 0.16), V(0.2, 0, 0.08)], 0.025, 3), seg=7), q.blob(V(0, 0, 0.455), (0.05, 0.05, 0.045), seg=10, rings=6)))
    d('chrome', lambda q: q.prism([V(-0.17, -0.05, 0.36), V(-0.17, 0.05, 0.36), V(-0.28, 0.0, 0.38)], Z * 0.03))
    d('coin_lit', lambda q: q.box(V(-0.03, -0.215, 0.06), V(0.03, -0.195, 0.1), 0.004))
    steam(d, (-0.28, 0, 0.44), k=1.5)
    c = V(2.72, 2.5, ZF)
    p, d = alien(R.host_at(CARPET, c.x, c.y), 'tea_lady', 'al_b', UFO, 0.068, c, 158, leg=0.18, arms=((-1, -0.08, 0.27), (1, -0.08, 0.27)), look=(0.6, -0.3))
    d('white', lambda q: q.box(V(-0.13, -0.115, 0.19), V(0.13, -0.102, 0.34), 0.004))
    d('chrome', lambda q: q.box(V(-0.34, -0.36, 0.27), V(0.34, -0.12, 0.285), 0.006))
    for x, m in ((-0.24, 'white'), (-0.08, 'yellow'), (0.08, 'pink'), (0.24, 'blue')):
        cup(d, x, -0.24, 0.285, m)
    # ----- the plug of the game
    c = V(0.12, 2.62, ZF)
    p, d = on(R.host_at(CARPET, c.x, c.y), 'plug', 'black', c, (0.2, 0.17), 0.2, lambda q: q.box(V(-0.14, -0.075, 0.02), V(0.08, 0.075, 0.17), 0.03).box(V(-0.17, -0.06, 0.04), V(-0.13, 0.06, 0.15), 0.01), 164, at=(-0.02, 0, 0.18))
    d('chrome', lambda q: [q.cyl(V(-0.23, s * 0.035, 0.095), 0.012, 0.14, axis=X, seg=7) for s in (-1, 1)])
    d('cream', lambda q: q.box(V(0.12, -0.12, 0.012), V(0.34, 0.0, 0.02), 0, at_((0, 0, 0), 14)))
    d('black', lambda q: q.tube(*K.flowing([V(0.06, 0, 0.09), V(0.2, 0.05, 0.04), V(0.42, 0.2, 0.025), V(0.45, 0.45, 0.03), V(0.3, 0.58, 0.05)], 0.022, 3), seg=6))
    # ----- the engineer: have you tried turning it off and on again
    c = V(-1.5, 2.5, ZF)
    p, d = R.pet(B, 'engineer', 'mole', c, 170, 1.0, R.host_at(CARPET, c.x, c.y), arms=((-0.12, -0.22, 0.34), (0.12, -0.22, 0.34)), nod=10)
    d('coin_lit', lambda q: q.blob(V(0, -0.01, 0.52), (0.125, 0.12, 0.07), seg=14, rings=7))
    d('cream', lambda q: q.box(V(-0.17, -0.29, 0.26), V(0.17, -0.278, 0.5), 0, Matrix.Identity(4)))
    g = at_(c, 170)
    for s, z in (('HOE', 0.44), ('WERKT', 0.37), ('STROOM', 0.3)):
        words(p, 'red', s, g @ facing(V(0, -0.2785, z), -Y), 0.055, 0.003, fit=0.28)
    d('white', lambda q: (q.box(V(-0.34, 0.12, 0.0), V(-0.3, 0.14, 1.1)), q.box(V(-0.62, 0.1, 0.72), V(0.0, 0.125, 1.12), 0.008)))
    for s, z, m in (('STORING?', 1.02, 'red'), ('1. UIT', 0.91, 'ink'), ('2. AAN', 0.8, 'ink')):
        words(p, m, s, g @ facing(V(-0.31, 0.0985, z), -Y), 0.09, 0.004, fit=0.5)
    c = V(-0.44, 2.5, ZF)
    p, d = stand('toolbox', 'red', c.x, c.y, (0.26, 0.17), 0.3, lambda q: q.box(V(-0.25, -0.12, 0), V(0.25, 0.12, 0.17), 0.012), 188, at=(0.0, 0, 0.27))
    d('chrome', lambda q: (q.tube([V(-0.18, 0, 0.16), V(-0.18, 0, 0.26), V(0.18, 0, 0.26), V(0.18, 0, 0.16)], [0.014] * 4, seg=6), q.cyl(V(0.05, -0.05, 0.2), 0.012, 0.36, axis=V(1, 0.1, 0.3), seg=6)))
    d('yellow', lambda q: q.cyl(V(-0.15, -0.06, 0.2), 0.026, 0.14, axis=V(1, 0.1, 0.3), seg=8))
    # ----- the dust bunnies. They come with every cabinet
    for x, y, k, t in ((-2.08, 2.5, 1.0, 172), (-2.05, 1.98, 0.8, 150)):
        c = V(x, y, ZF)
        r = random.Random(int(k * 100))

        def fluffy(q):
            K.blend(q, [(V(0, 0, 0.15) * k, (0.15 * k, 0.15 * k, 0.13 * k))] + [(V(0.12 * math.cos(a), 0.12 * math.sin(a), 0.14 + 0.07 * math.sin(3 * a)) * k, (0.06 * k,) * 3) for a in (i * PI / 5 for i in range(10))] + [(V(0, -0.05, 0.27) * k, (0.09 * k,) * 3)], 0.032)
        p, d = on(R.host_at(CARPET, x, y), 'dust_bunny', 'fluff', c, (0.17, 0.17), 0.52 * k, fluffy, t)
        d('fluff', lambda q: [q.tube([V(s * 0.04, -0.04, 0.33) * k, V(s * 0.06, -0.02, 0.44) * k, V(s * 0.055, -0.0, 0.52) * k], [0.03 * k, 0.034 * k, 0.014 * k], seg=7) for s in (-1, 1)])
        d('black', lambda q: [q.blob(V(s * 0.035, -0.13, 0.29) * k, (0.013 * k,) * 3, seg=6, rings=4) for s in (-1, 1)])
        d('pink', lambda q: q.blob(V(0, -0.142, 0.26) * k, (0.013 * k,) * 3, seg=6, rings=4))
        d('gold', lambda q: q.cyl(V(0.13, -0.12, 0.05) * k, 0.045, 0.012, axis=V(0.3, -1, 0.3), seg=12))
    # ----- on the back: the hall of fame
    f = solid(V(CX - 0.5, yb + GAP, 4.75), V(CX + 0.5, yb + 0.155, 5.85), lambda q: q.box(V(CX - 0.5, yb + GAP, 4.75), V(CX + 0.5, yb + 0.03, 5.85), 0.006))
    host = next(o for o in bpy.context.scene.objects if o.name == 'back_upper')
    p = part('hall_of_fame', 'cream', f)
    for i, (s, m) in enumerate((('DE BESTEN', 'red'), ('1. OMA 99990', 'ink'), ('2. OMA 99980', 'ink'), ('3. OMA 99970', 'ink'), ('4. OMA 99960', 'ink'), ('5. KEES 40', 'ink'))):
        words(p, m, s, facing(V(CX, yb + 0.031, 5.7 - 0.165 * i), Y), 0.13 if i == 0 else 0.09, 0.004, fit=0.86)
    for x in (-0.42, 0.42):
        deco(p, 'red', Shape().cyl(V(CX + x, yb + 0.09, 5.77), 0.045, 0.13, axis=Y, seg=12))
    scr(p, V(CX + 0.42, yb + 0.155, 5.77), Y, True)
    anchor(host, V(CX, yb, 5.3), Y)
    # and the front door of whoever turns the stars
    f = solid(V(CX - 0.42, yb + GAP, FZ + 0.12), V(CX + 0.42, yb + 0.155, FZ + 0.92), lambda q: q.box(V(CX - 0.26, yb + GAP, FZ + 0.12), V(CX + 0.26, yb + 0.05, FZ + 0.72), 0.01))
    p = part('mouse_door', 'green', f)
    deco(p, 'green', Shape().cyl(V(CX, yb + 0.028, FZ + 0.68), 0.26, 0.043, axis=Y, seg=26))
    deco(p, 'cream', Shape().box(V(CX - 0.38, yb + GAP, FZ + 0.06), V(CX + 0.38, yb + 0.15, FZ + 0.12), 0.01).box(V(CX - 0.2, yb + 0.05, FZ + 0.62), V(CX + 0.2, yb + 0.06, FZ + 0.8), 0.004))
    words(p, 'ink', 'NIVEAU 2', facing(V(CX, yb + 0.0605, FZ + 0.71), Y), 0.08, 0.003, fit=0.34)
    deco(p, 'gold', Shape().blob(V(CX - 0.18, yb + 0.07, FZ + 0.42), (0.03,) * 3, seg=8, rings=5).cyl(V(CX, yb + 0.1, FZ + 0.42), 0.05, 0.11, axis=Y, seg=12))
    scr(p, V(CX, yb + 0.155, FZ + 0.42), Y, True)
    anchor(next(o for o in bpy.context.scene.objects if o.name == 'back_lower'), V(CX, yb, FZ + 0.5), Y)


# ===================================================================== in the machine =====================================================================
def staff(cb):
    """Who really makes it run."""
    C = lambda x, y, z: CAB @ V(x, y, z)  # noqa: E731
    mid = cpart('second_floor', 'ply', Fine().box((-0.94, 0.34, 3.1), (0.94, 1.42, 3.27), step=0.3), bev=0.01)
    cscr(mid, (0.0, 0.58, 3.27), Z, True)
    cscr(mid, (0.72, 0.53, 3.27), Z, min_cx=0.1)
    fr = next(o for o in bpy.context.scene.objects if o.name == 'frame')
    cdeco(mid, 'red', Shape().box((-0.6, 0.6, 3.27), (0.6, 1.3, 3.282), 0.004))
    # the mouse who winds the stars past
    c = C(-0.38, 0.98, 3.27) + Z * GAP
    p, d = R.pet(B, 'star_winder', 'mouse', c, 150, 0.88, mid, arms=((-0.17, -0.2, 0.34), (-0.05, -0.2, 0.3)))
    d('blue', lambda q: q.cyl(V(0, 0.0, 0.585), 0.07, 0.05, seg=12).box(V(-0.05, -0.13, 0.565), V(0.05, -0.03, 0.575), 0.004))
    d('chrome', lambda q: (K.torus(q, V(-0.2, -0.24, 0.32), 0.1, 0.012, axis=X, seg=16, ring=5), q.tube([V(-0.2, -0.24, 0.42), V(-0.12, -0.24, 0.42)], [0.012] * 2, seg=5)))
    d('wood', lambda q: q.box(V(-0.24, -0.27, 0), V(-0.16, -0.21, 0.32), 0.006))
    # the understudy, in case the trainee can't cope
    c = C(0.42, 0.98, 3.27) + Z * GAP
    p, d = on(mid, 'understudy', 'wood', c, (0.36, 0.2), 0.36, lambda q: q.box(V(-0.36, -0.19, 0.04), V(0.36, 0.19, 0.12), 0.012).box(V(-0.38, -0.2, 0), V(-0.34, 0.2, 0.36), 0.01).box(V(0.34, -0.2, 0), V(0.38, 0.2, 0.2), 0.01), 180, at=(0.02, 0, 0.34))
    d('white', lambda q: K.pillow(q, V(-0.23, 0, 0.16), (0.2, 0.32, 0.09), n=8))
    d('al_c', lambda q: into(q, lambda s: sprite(s, UFO_B, 0.036, 0.0, 0.12), Matrix.Translation(V(-0.28, 0, 0.26)) @ Matrix.Rotation(PI / 2, 4, 'Z') @ Matrix.Rotation(-PI / 2, 4, 'X')))
    d('neon_a', lambda q: K.pillow(q, V(0.12, 0, 0.19), (0.46, 0.4, 0.17), n=9))
    # ----- a floor up: the sound department
    sh = cpart('third_floor', 'ply', Fine().box((-0.94, 0.42, 5.02), (0.94, 1.42, 5.19), step=0.3), bev=0.01)
    cscr(sh, (0.0, 0.66, 5.19), Z, True)
    c = C(-0.42, 0.98, 5.19) + Z * GAP
    p, d = R.pet(B, 'sound_frog', 'frog', c, 160, 0.9, sh, arms=((-0.12, -0.2, 0.36), (0.22, -0.1, 0.3)))
    d('chrome', lambda q: q.cyl(V(-0.12, -0.24, 0.42), 0.022, 0.06, axis=V(0, -1, 0.4), r2=0.04, seg=10).cyl(V(-0.12, -0.2, 0.2), 0.008, 0.4, seg=5))
    d('white', lambda q: q.box(V(0.05, -0.17, 0.2), V(0.38, -0.155, 0.42), 0.004))
    words(p, 'al_b', 'PIEUW', at_(c, 160, 0.9) @ facing(V(0.215, -0.1705, 0.31), -Y), 0.085, 0.004, fit=0.28)
    c = C(0.42, 0.98, 5.19) + Z * GAP
    p, d = R.pet(B, 'sound_pig', 'pig', c, 196, 0.9, sh, m='pink', arms=((-0.18, -0.14, 0.42), (0.14, -0.2, 0.3)))
    d('copper', lambda q: K.pillow(q, V(0.0, -0.24, 0.3), (0.22, 0.14, 0.26), n=7))
    d('white', lambda q: q.box(V(-0.38, -0.17, 0.32), V(-0.08, -0.155, 0.54), 0.004))
    words(p, 'coin_lit', 'BOEM', at_(c, 196, 0.9) @ facing(V(-0.23, -0.1705, 0.43), -Y), 0.085, 0.004, fit=0.25)
    # ----- the takings, and the magpie who sits on them
    c = C(0, -0.3, 0.92) + Z * GAP
    anchor(cb, c - Z * GAP, Z)

    def bird(q):
        K.blend(q, [(V(0, 0.02, 0.17), (0.12, 0.15, 0.12)), (V(0, -0.1, 0.32), (0.08, 0.085, 0.08))], 0.034)
    p, d = on(None, 'magpie', 'black', c, (0.18, 0.18), 0.42, bird, -14)
    d('white', lambda q: (q.blob(V(0, -0.06, 0.15), (0.1, 0.1, 0.09), seg=12, rings=7), [q.blob(V(s * 0.115, 0.05, 0.2), (0.025, 0.08, 0.05), seg=9, rings=5) for s in (-1, 1)], [q.blob(V(s * 0.045, -0.165, 0.345), (0.022,) * 3, seg=7, rings=5) for s in (-1, 1)]))
    d('black', lambda q: ([q.blob(V(s * 0.047, -0.183, 0.347), (0.01,) * 3, seg=6, rings=4) for s in (-1, 1)], q.cyl(V(0, -0.21, 0.31), 0.03, 0.12, axis=-Y, r2=0.004, seg=8), q.box(V(-0.04, 0.12, 0.19), V(0.04, 0.42, 0.21), 0.006, Matrix.Rotation(0.4, 4, 'X'))))
    d('gold', lambda q: (q.cyl(V(0, -0.27, 0.3), 0.06, 0.016, axis=X, seg=14), K.torus(q, V(0, -0.11, 0.4), 0.05, 0.016, seg=12, ring=5), [q.cyl(V(0.05 * math.cos(a), -0.11 + 0.05 * math.sin(a), 0.43), 0.012, 0.05, r2=0.002, seg=5) for a in (0, 1.26, 2.5, 3.77, 5.0)]))


    # ----- and this is how the score is kept
    ab = Fine()
    ab.px.box((-0.62, -0.115, 1.52), (0.62, 0.037, 2.56), 0)
    ab.look(lambda q: q.box((-0.62, -0.115, 1.52), (-0.53, 0.037, 2.56), 0.01).box((0.53, -0.115, 1.52), (0.62, 0.037, 2.56), 0.01).box((-0.62, -0.115, 2.20), (0.62, 0.037, 2.56), 0.01).box((-0.62, -0.115, 1.52), (0.62, 0.037, 1.60), 0.01))
    p = cpart('abacus', 'art_c', ab)
    z = [1.69, 1.81, 1.93, 2.05, 2.15]
    cdeco(p, 'chrome', into(Shape(), lambda q: [q.cyl(V(0, -0.04, a), 0.01, 1.1, axis=X, seg=5) for a in z], Matrix.Identity(4)))
    for i, m in enumerate(('red', 'yellow', 'blue', 'green', 'red')):
        left = (9, 9, 9, 9, 0)[4 - i] if i else 0
        cdeco(p, m, into(Shape(), lambda q: [q.cyl(V((-0.5 + 0.058 * k) if k < left else (0.5 - 0.058 * (8 - k)), -0.04, z[i]), 0.045, 0.05, axis=X, seg=7) for k in range(9)], Matrix.Identity(4)))
    cdeco(p, 'white', K.letters(Shape(), 'SCORE', frame(V(0, -0.117, 2.36), X, Z, FRONT), 0.17, 0.008, 0.006))
    for x in (-0.48, 0.48):
        cscr(p, (x, -0.115, 2.42), FRONT, x < 0)
    canchor(next(o for o in bpy.context.scene.objects if o.name == 'bulkhead'), (0, 0.04, 1.95), FRONT)


# ===================================================================== under the floor =====================================================================
def louse(d, fr=None, arms=((-0.17, -0.1, 0.24), (0.17, -0.1, 0.24)), legs=True, m='louse', dizzy=False, hx=0.0):
    """A woodlouse on its hind legs, 0.46 high without its feelers, looking to -y, with its armour down its back."""
    fr = fr or Matrix.Identity(4)
    I = lambda fn_: (lambda q: into(q, fn_, fr))  # noqa: E731
    H = V(hx, -0.03, 0.4)
    d(m, I(lambda q: [q.blob(V(0, 0.045 + 0.03 * math.sin(i * 0.5), 0.08 + 0.055 * i), (0.105 + 0.02 * math.sin(i * 0.55), 0.075, 0.045), seg=10, rings=6) for i in range(6)]))
    d('louse_b', I(lambda q: [K.torus(q, V(0, 0.045 + 0.03 * math.sin((i + 0.5) * 0.5), 0.107 + 0.055 * i), 0.09, 0.012, seg=12, ring=4) for i in range(5)]))
    d('pale', I(lambda q: q.blob(V(0, -0.015, 0.21), (0.08, 0.055, 0.15), seg=11, rings=7)))
    d(m, I(lambda q: (q.blob(H, (0.09, 0.075, 0.07), seg=12, rings=7), [q.tube([H + V(s * 0.04, -0.04, 0.05), H + V(s * 0.09, -0.07, 0.12), H + V(s * 0.15, -0.09, 0.1)], [0.011, 0.009, 0.007], seg=5) for s in (-1, 1)])))
    d('white', I(lambda q: [q.blob(H + V(s * 0.036, -0.062, 0.015), (0.025, 0.02, 0.027), seg=8, rings=5) for s in (-1, 1)]))
    if dizzy:
        d('black', I(lambda q: [K.bar(q, H + V(s * 0.036 - 0.015, -0.085, 0.015 - e * 0.015), H + V(s * 0.036 + 0.015, -0.085, 0.015 + e * 0.015), 0.006, 0.006) for s in (-1, 1) for e in (-1, 1)]))
    else:
        d('black', I(lambda q: [q.blob(H + V(s * 0.034, -0.08, 0.015), (0.011,) * 3, seg=6, rings=4) for s in (-1, 1)]))
    d('louse_b', I(lambda q: ([q.tube([V(s * 0.07, 0, 0.3), V(s * 0.09, 0, 0.29).lerp(V(*a), 0.5) + V(s * 0.02, 0, -0.02), V(*a)], [0.018, 0.015, 0.015], seg=5) for s, a in zip((-1, 1), arms)],
                              [q.tube([V(s * 0.08, -0.02, z), V(s * 0.14, -0.06, z - 0.03)], [0.013, 0.008], seg=5) for s in (-1, 1) for z in (0.24, 0.18, 0.13)],
                              [q.tube([V(s * 0.05, 0.0, 0.08), V(s * 0.055, -0.02, 0.01)], [0.02, 0.018], seg=5) for s in (-1, 1)] if legs else [])))
    return fr @ H


def rolled(d, c, r, turn=0.0):
    """One that's the ball."""
    fr = at_(c, turn)
    I = lambda fn_: (lambda q: into(q, fn_, fr))  # noqa: E731
    d('louse', I(lambda q: q.blob(V(0, 0, 0), (r,) * 3, seg=16, rings=10)))
    d('louse_b', I(lambda q: [K.torus(q, V(0, 0, 0), r * 1.0, r * 0.07, axis=V(0, math.sin(a), math.cos(a)), seg=18, ring=4) for a in (i * PI / 6 for i in range(6))]))
    d('white', I(lambda q: [q.blob(V(s * r * 0.35, -r * 0.88, r * 0.2), (r * 0.24,) * 3, seg=8, rings=5) for s in (-1, 1)]))
    d('black', I(lambda q: [q.blob(V(s * r * 0.35 + r * 0.05, -r * 1.08, r * 0.2), (r * 0.1,) * 3, seg=6, rings=4) for s in (-1, 1)]))


def pinball():
    den = lambda host, name, m, c, hx, z, look, turn, h=0.52: K.den(B, host, name, m, c, hx, z, look, turn, h, GAP)  # noqa: E731
    zf = 0.632
    fl, fr = R.host_at(SOIL, -2, -2), R.host_at(SOIL, 2, -2)
    y = GY0 + 0.24
    # ----- in front, right: the machine
    x0 = 0.85
    p, g, d = den(fr, 'pinball_machine', 'red', V(x0 + 0.8, y, zf), 0.56, 0.2, lambda q: q.prism([V(-0.55, -0.27, 0.14), V(-0.55, -0.27, 0.23), V(-0.55, 0.16, 0.37), V(-0.55, 0.16, 0.14)], X * 1.1), 0, 0.64)
    d('chrome', lambda q: ([q.cyl(V(s * 0.48, e, 0.07), 0.025, 0.14, seg=8) for s in (-1, 1) for e in (-0.22, 0.12)], q.box(V(-0.56, -0.285, 0.225), V(0.56, -0.265, 0.25), 0.004)))
    sl = Matrix.Translation(V(0, -0.27, 0.232)) @ Matrix.Rotation(math.atan2(0.14, 0.43), 4, 'X')
    d('space', lambda q: into(q, lambda s: s.box(V(-0.52, 0.02, 0), V(0.52, 0.44, 0.006)), sl))
    d('pix_c', lambda q: into(q, lambda s: [s.cyl(V(a, b, 0.025), 0.045, 0.04, seg=12) for a, b in ((-0.3, 0.3), (0.12, 0.33))], sl))
    d('pix_b', lambda q: into(q, lambda s: [s.cyl(V(a, b, 0.025), 0.045, 0.04, seg=12) for a, b in ((-0.08, 0.22), (0.34, 0.24))], sl))
    d('white', lambda q: into(q, lambda s: [K.bar(s, V(e * 0.2, 0.08, 0.025), V(e * 0.06, 0.05, 0.025), 0.03, 0.03) for e in (-1, 1)], sl))
    d('art_d', lambda q: q.box(V(-0.5, 0.13, 0.37), V(0.5, 0.18, 0.64), 0.01))
    words(p, 'pix_c', 'ROL!', g @ facing(V(-0.2, 0.129, 0.52), -Y), 0.13, 0.008)
    words(p, 'pix_a', '000.007', g @ facing(V(0.22, 0.129, 0.52), -Y), 0.08, 0.004, fit=0.38)
    b = sl @ V(-0.22, 0.13, 0.085)
    rolled(d, b, 0.075, 20)
    p, g, d = den(fr, 'flipper_player', 'louse', V(x0 + 1.72, y, zf), 0.19, 0.2, lambda q: None, -34, 0.52)
    louse(d, None, ((-0.18, -0.06, 0.42), (0.18, -0.06, 0.42)))
    # ----- in front, left: who wants to be the ball
    x0 = GX0 + 0.85
    p, g, d = den(fl, 'next_ball', 'yellow', V(x0 + 0.42, y, zf), 0.26, 0.2, lambda q: q.box(V(-0.26, 0.0, 0.24), V(0.26, 0.02, 0.54), 0.006), 0, 0.56)
    d('wood', lambda q: (q.cyl(V(0, 0.01, 0.13), 0.016, 0.26, seg=6), q.box(V(-0.1, -0.1, 0), V(0.1, 0.1, 0.03), 0.006)))
    words(p, 'ink', 'VOLGENDE', g @ facing(V(0, -0.001, 0.46), -Y), 0.075, 0.003, fit=0.44)
    words(p, 'ink', 'BAL', g @ facing(V(0, -0.001, 0.34), -Y), 0.11, 0.005)
    for k in range(2):
        p, g, d = den(fl, 'louse_in_line', 'louse', V(x0 + 0.98 + 0.54 * k, y, zf), 0.17, 0.2, lambda q: None, 30 - 10 * k, 0.5)
        louse(d, None, ((-0.12, -0.12, 0.2), (0.12, -0.12, 0.2)) if k else ((-0.18, -0.04, 0.44), (0.15, -0.12, 0.22)))
        if k == 0:
            d('red', lambda q: q.blob(V(0, -0.02, 0.45), (0.1, 0.09, 0.055), seg=12, rings=6))                              # a helmet: his first time
        else:
            d('cream', lambda q: q.box(V(-0.06, -0.16, 0.17), V(0.06, -0.15, 0.25)))
    # ----- on the right: first aid, after the game
    hr = R.host_at(SOIL, 3, -0.2)
    xr = GX1 - 0.24
    p, g, d = den(hr, 'first_aid', 'white', V(xr, -0.02, zf), 0.3, 0.2, lambda q: q.box(V(-0.3, -0.18, 0.05), V(0.3, 0.12, 0.12), 0.012).box(V(-0.31, -0.18, 0.0), V(-0.28, 0.12, 0.26), 0.006).box(V(0.28, -0.18, 0.0), V(0.31, 0.12, 0.2), 0.006), 90, 0.46)
    d('blue', lambda q: K.pillow(q, V(0.08, -0.03, 0.16), (0.4, 0.32, 0.12), n=8))
    rolled(d, V(-0.18, -0.04, 0.2), 0.085, 8)
    d('white', lambda q: K.torus(q, V(-0.18, -0.04, 0.245), 0.076, 0.02, axis=V(0.3, 0, 1), seg=14, ring=5))
    d('pix_c', lambda q: [q.box(V(-0.18 + 0.12 * math.cos(a) - 0.012, -0.04 + 0.12 * math.sin(a) - 0.012, 0.345), V(-0.18 + 0.12 * math.cos(a) + 0.012, -0.04 + 0.12 * math.sin(a) + 0.012, 0.37)) for a in (i * PI / 2.5 for i in range(5))])
    p, g, d = den(hr, 'nurse', 'louse', V(xr, -0.6, zf), 0.18, 0.2, lambda q: None, 78, 0.52)
    louse(d, None, ((-0.14, -0.14, 0.24), (0.14, -0.14, 0.24)))
    d('white', lambda q: (q.box(V(-0.06, -0.06, 0.46), V(0.06, 0.02, 0.52), 0.01), q.box(V(-0.1, -0.2, 0.15), V(0.1, -0.12, 0.29), 0.01)))
    d('red', lambda q: (q.box(V(-0.045, -0.206, 0.205), V(0.045, -0.2, 0.235)), q.box(V(-0.015, -0.206, 0.175), V(0.015, -0.2, 0.265)), q.box(V(-0.025, -0.066, 0.482), V(0.025, -0.06, 0.498))))
    # ----- on the left: the earth wire. It says so in the manual
    hl = R.host_at(SOIL, -3, -0.2)
    xl = GX0 + 0.24
    p, g, d = den(hl, 'earth_worm', 'pink', V(xl, -0.62, zf), 0.26, 0.2, lambda q: q.tube(*K.flowing([V(0.24, 0.08, 0.05), V(0.06, 0.12, 0.05), V(-0.14, 0.08, 0.05), V(-0.17, -0.06, 0.06), V(0.0, -0.08, 0.1), V(0.03, -0.02, 0.25), V(0.0, -0.05, 0.38), V(0.0, -0.08, 0.43)], [0.02, 0.05, 0.06, 0.064, 0.066, 0.064, 0.07, 0.05], 4), seg=11), -90, 0.52)
    d('neon_a', lambda q: [K.torus(q, V(0.027, -0.025, 0.22), 0.062, 0.01, axis=V(0, 0.1, 1), seg=14, ring=4)])
    d('white', lambda q: [q.blob(V(s * 0.03, -0.1, 0.42), (0.022,) * 3, seg=8, rings=5) for s in (-1, 1)])
    d('black', lambda q: ([q.blob(V(s * 0.03, -0.119, 0.422), (0.01,) * 3, seg=6, rings=4) for s in (-1, 1)], q.box(V(-0.03, -0.125, 0.365), V(0.03, -0.11, 0.373))))
    wire = K.flowing([V(0.2, 0.2, 0.6), V(0.2, 0.0, 0.5), V(0.17, -0.12, 0.3), V(0.05, -0.14, 0.27), V(-0.07, -0.06, 0.29), V(0.03, 0.05, 0.3)], 0.018, 5)
    d('green', lambda q: [q.tube(wire[0][i:i + 2], wire[1][i:i + 2], seg=6) for i in range(0, len(wire[0]) - 1, 2)])
    d('yellow', lambda q: [q.tube(wire[0][i:i + 2], wire[1][i:i + 2], seg=6) for i in range(1, len(wire[0]) - 1, 2)])
    p, g, d = den(hl, 'earth_sign', 'white', V(xl, 0.02, zf), 0.26, 0.2, lambda q: q.box(V(-0.26, 0.0, 0.22), V(0.26, 0.02, 0.5), 0.006), -90, 0.54)
    d('wood', lambda q: (q.cyl(V(0, 0.01, 0.13), 0.016, 0.26, seg=6), q.box(V(-0.1, -0.1, 0), V(0.1, 0.1, 0.03), 0.006)))
    words(p, 'ink', 'AARDE', g @ facing(V(-0.07, -0.001, 0.36), -Y), 0.1, 0.004, fit=0.32)
    d('green', lambda q: (q.box(V(0.17, -0.006, 0.36), V(0.182, 0.001, 0.44)), [q.box(V(0.176 - w, -0.006, z), V(0.176 + w, 0.001, z + 0.012)) for w, z in ((0.055, 0.35), (0.036, 0.322), (0.017, 0.294))]))
    # ----- behind, left: where everything goes that rolls under a machine
    y, bl, br = GY1 - 0.24, R.host_at(SOIL, -2, 2), R.host_at(SOIL, 2, 2)
    x1 = -0.85

    def heap(q):
        r = random.Random(6)
        for i in range(44):
            a, b = r.uniform(-1, 1), r.uniform(-1, 1)
            hh = 0.26 * max(0.0, 1 - a * a) * (0.6 + 0.4 * r.random()) * (1 - 0.4 * abs(b))
            q.cyl(V(a * 0.44, -0.03 + b * 0.18, 0.02 + hh), 0.055, 0.016, axis=V(r.uniform(-0.5, 0.5), r.uniform(-0.7, 0.2), 1), seg=9)
        q.blob(V(0, 0.0, 0.05), (0.42, 0.17, 0.18), seg=16, rings=7)
    p, g, d = den(bl, 'lost_coins', 'gold', V(x1 - 0.62, y, zf), 0.46, 0.2, heap, 180, 0.4)
    d('blue', lambda q: q.tube([V(-0.28, -0.2, 0.05), V(-0.22, -0.2, 0.16), V(-0.13, -0.22, 0.17), V(-0.06, -0.22, 0.14)], [0.035, 0.037, 0.035, 0.03], seg=8))      # a sock
    d('hedgehog', lambda q: q.blob(V(0.1, -0.06, 0.3), (0.075, 0.07, 0.07), seg=11, rings=7).blob(V(0.1, -0.125, 0.285), (0.035, 0.05, 0.028), seg=8, rings=5))
    d('red', lambda q: q.blob(V(0.1, -0.045, 0.335), (0.08, 0.075, 0.05), seg=12, rings=6))                                                                       # in a bathing cap
    d('black', lambda q: ([q.blob(V(0.1 + s * 0.035, -0.122, 0.315), (0.011,) * 3, seg=6, rings=4) for s in (-1, 1)], q.blob(V(0.1, -0.175, 0.29), (0.013,) * 3, seg=6, rings=4)))
    d('hedgehog', lambda q: [q.tube([V(0.1 + s * 0.08, -0.05, 0.24), V(0.1 + s * 0.18, -0.12, 0.27), V(0.1 + s * 0.22, -0.18, 0.2)], [0.024, 0.02, 0.018], seg=5) for s in (-1, 1)])
    p, g, d = den(bl, 'dive_sign', 'white', V(x1 - 1.34, y, zf), 0.23, 0.2, lambda q: q.box(V(-0.23, 0.0, 0.24), V(0.23, 0.02, 0.52), 0.006), 184, 0.55)
    d('wood', lambda q: (q.cyl(V(0, 0.01, 0.13), 0.016, 0.26, seg=6), q.box(V(-0.1, -0.1, 0), V(0.1, 0.1, 0.03), 0.006)))
    words(p, 'ink', 'NIET', g @ facing(V(0, -0.001, 0.45), -Y), 0.075, 0.003)
    words(p, 'ink', 'DUIKEN', g @ facing(V(0, -0.001, 0.33), -Y), 0.075, 0.003, fit=0.38)
    p, g, d = R.in_den(B, bl, 'lifeguard', 'mole', V(x1 - 1.97, y, zf), 0.2, 160, 0.82, arms=((-0.12, -0.12, 0.42), (0.14, -0.14, 0.24)))
    d('yellow', lambda q: K.hoop(q, [(0.1, 0.36), (0.13, 0.2), (0.12, 0.2), (0.09, 0.36)], seg=14))
    d('red', lambda q: q.box(V(-0.035, -0.19, 0.43), V(0.03, -0.14, 0.48), 0.01))
    # ----- behind, right: where it all began
    x1 = GX1 - 0.85
    p, g, d = den(br, 'first_game', 'wood', V(x1 - 0.42, y, zf), 0.32, 0.2, lambda q: q.box(V(-0.3, -0.2, 0.06), V(0.3, 0.12, 0.46), 0.03), 180, 0.5)
    d('space', lambda q: q.box(V(-0.24, -0.208, 0.12), V(0.16, -0.196, 0.4), 0.01))
    d('letters', lambda q: (q.box(V(-0.2, -0.214, 0.2), V(-0.185, -0.207, 0.29)), q.box(V(0.1, -0.214, 0.26), V(0.115, -0.207, 0.35)), q.box(V(-0.02, -0.214, 0.29), V(0.0, -0.207, 0.31)), [q.box(V(-0.045, -0.212, 0.13 + 0.05 * i), V(-0.037, -0.207, 0.155 + 0.05 * i)) for i in range(5)]))
    d('chrome', lambda q: [q.cyl(V(0.23, -0.2, z), 0.028, 0.03, axis=Y, seg=10) for z in (0.2, 0.32)])
    d('black', lambda q: [q.box(V(s * 0.22 - 0.03, -0.1, 0.0), V(s * 0.22 + 0.03, 0.06, 0.07)) for s in (-1, 1)])
    for k, m in enumerate(('rock', 'copper')):
        p, g, d = den(br, 'trilobite', 'rock', V(x1 - 1.08 - 0.56 * k, y, zf), 0.18, 0.2, lambda q: q.blob(V(0, 0.03, 0.03), (0.16, 0.16, 0.04), seg=12, rings=5), 180 + (28, 40)[k], 0.5)
        louse(d, None, ((-0.05, -0.15, 0.22), (0.05, -0.15, 0.22)), m='rock')
        d('white', lambda q: q.cyl(V(0, -0.11, 0.345), 0.05, 0.12, axis=V(0, -0.35, -1), r2=0.006, seg=8))                     # older than anybody, so: a beard
        d('black', lambda q: q.box(V(-0.05, -0.2, 0.19), V(0.05, -0.15, 0.225), 0.006))


def last_level():
    """The deepest room: whom nobody ever reached."""
    z = G1 + GAP
    n = lambda x, y=0: R.host_at(SLAB, x, y)  # noqa: E731
    c = V(0.62, -0.1, z)
    px = 0.082
    p, d = on(n(0.62), 'final_boss', 'boss', c, (0.58, 0.22), 0.7, lambda q: sprite(q, BOSS, px, 0.1, 0.26), 0, at=(0, 0, 0.674))
    for s in (-1, 1):
        d('white', lambda q: q.box(V(s * 0.205 - 0.075, -0.142, 0.36), V(s * 0.205 + 0.075, -0.12, 0.46)))
        d('black', lambda q: (q.box(V(s * 0.205 - 0.03, -0.15, 0.36), V(s * 0.205 + 0.03, -0.14, 0.41)), q.box(V(s * 0.205 - 0.08, -0.156, 0.42), V(s * 0.205 + 0.08, -0.14, 0.47))))
        d('red', lambda q: q.box(V(s * 0.2 - 0.09, -0.27, 0.0), V(s * 0.2 + 0.09, 0.02, 0.09), 0.02))                         # slippers
        d('boss', lambda q: q.box(V(s * 0.44 - 0.05, -0.3, 0.2), V(s * 0.44 + 0.05, -0.1, 0.29)).box(V(s * 0.3 - 0.13 * s - 0.09, -0.32, 0.2), V(s * 0.3 - 0.13 * s + 0.12, -0.22, 0.29)))
        d('chrome', lambda q: q.cyl(V(s * 0.07, -0.33, 0.3), 0.007, 0.32, axis=V(s * 0.8, -0.1, 0.8), seg=5))
    d('black', lambda q: q.box(V(-0.07, -0.138, 0.3), V(0.07, -0.128, 0.315)))
    d('gold', lambda q: (q.box(V(-0.15, -0.1, 0.6), V(0.15, 0.1, 0.63)), [q.box(V(a - 0.03, -0.1, 0.62), V(a + 0.03, 0.1, 0.672)) for a in (-0.12, 0.0, 0.12)]))
    # the scarf is on its third kilometre
    q = [V(0, -0.33, 0.26), V(0, -0.36, 0.14), V(-0.1, -0.4, 0.03), V(-0.35, -0.42, 0.03), V(-0.55, -0.3, 0.03), V(-0.72, -0.38, 0.03)]
    for i, m in enumerate(('neon_b', 'neon_a')):
        d(m, lambda s: [s.box(V(-0.035, -0.08, -0.012), V(0.035, 0.08, 0.012), 0, K.frame(a.lerp(b, t), (b - a).normalized(), (b - a).normalized().cross(Z if abs((b - a).normalized().z) < 0.8 else Y).normalized(), (b - a).normalized().cross((b - a).normalized().cross(Z if abs((b - a).normalized().z) < 0.8 else Y).normalized()))) for k, (a, b) in enumerate(zip(q, q[1:])) for j, t in enumerate((0.15, 0.45, 0.75)) if (k * 3 + j) % 2 == i])
    c = V(-0.62, 0.1, z)

    def pile(q):
        for i in range(5):
            q.box(V(-0.21 + 0.01 * i, -0.17, 0.095 * i), V(0.21 - 0.008 * i, 0.17, 0.095 * i + 0.045), 0.012, at_((0, 0, 0), 4 * (i % 3) - 4))
    p, d = on(n(-0.62), 'scarf_pile', 'neon_a', c, (0.23, 0.19), 0.5, pile, 8)
    d('neon_b', lambda q: [q.box(V(-0.205 + 0.01 * i, -0.165, 0.095 * i + 0.047), V(0.205 - 0.008 * i, 0.165, 0.095 * i + 0.092), 0.012, at_((0, 0, 0), 4 * ((i + 1) % 3) - 4)) for i in range(5)])
    c = V(-1.38, -0.12, z)
    p, d = on(n(-1.38), 'boss_sign', 'white', c, (0.36, 0.17), 0.66, lambda q: q.box(V(-0.36, -0.01, 0.24), V(0.36, 0.012, 0.65), 0.006), 14)
    d('wood', lambda q: [(q.cyl(V(s * 0.28, 0.02, 0.32), 0.016, 0.64, seg=6), q.box(V(s * 0.28 - 0.05, -0.12, 0), V(s * 0.28 + 0.05, 0.13, 0.025), 0.006)) for s in (-1, 1)])
    g = at_(c, 14)
    words(p, 'red', 'EINDBAAS', g @ facing(V(0, -0.011, 0.54), -Y), 0.12, 0.006, fit=0.64)
    words(p, 'ink', 'KOMT U BINNEN', g @ facing(V(0, -0.011, 0.41), -Y), 0.06, 0.003, fit=0.62)
    words(p, 'ink', 'EINDELIJK', g @ facing(V(0, -0.011, 0.32), -Y), 0.06, 0.003, fit=0.5)
    c = V(1.62, 0.16, z)

    def table(q):
        q.cyl(V(0, 0, 0.25), 0.2, 0.03, seg=20).cyl(V(0, 0, 0.12), 0.03, 0.24, seg=8).cyl(V(0, 0, 0.012), 0.12, 0.024, seg=16)
    p, d = on(n(1.62), 'cake', 'wood', c, (0.21, 0.21), 0.52, table, at=(0, 0, 0.5))
    d('white', lambda q: q.cyl(V(0, 0, 0.27), 0.17, 0.012, seg=18))
    d('pink', lambda q: q.cyl(V(0, 0, 0.33), 0.14, 0.11, seg=18, bev=0.02))
    d('cream', lambda q: [q.blob(V(0.12 * math.cos(a), 0.12 * math.sin(a), 0.39), (0.024,) * 3, seg=6, rings=4) for a in (i * PI / 5 for i in range(10))])
    d('white', lambda q: [q.cyl(V(0.05 * math.cos(a), 0.05 * math.sin(a), 0.42), 0.008, 0.08, seg=5) for a in (0.5, 2.6, 4.7)])
    d('lamp', lambda q: [q.blob(V(0.05 * math.cos(a), 0.05 * math.sin(a), 0.475), (0.01, 0.01, 0.018), seg=5, rings=4) for a in (0.5, 2.6, 4.7)])
    d('red', lambda q: [q.box(V(-0.07 + 0.05 * i, -0.146, 0.31), V(-0.035 + 0.05 * i, -0.14, 0.345)) for i in range(4)])
    c = V(2.0, -0.42, z)
    p, d = on(n(2.0), 'extra_life', 'clear', c, (0.17, 0.17), 0.5, lambda q: q.lathe([(0.15, 0.05), (0.16, 0.08), (0.16, 0.36), (0.1, 0.43)], seg=22))
    d('wood', lambda q: (q.cyl(V(0, 0, 0.025), 0.17, 0.05, seg=20), q.cyl(V(0, 0, 0.455), 0.1, 0.07, seg=16)))
    d('coin_lit', lambda q: sprite(q, ('.xx.xx.', 'xxxxxxx', 'xxxxxxx', '.xxxxx.', '..xxx..', '...x...'), 0.034, 0.12, 0.07))
    d('cream', lambda q: q.box(V(-0.09, -0.178, 0.0), V(0.09, -0.168, 0.06)))


def last_floor():
    """What's on the slabs under the last level: big square pixels, and the round that the boss walks every evening."""
    q, r = {}, random.Random(9)
    m = 0.42
    for i in range(int((GX1 - GX0) / m)):
        for j in range(int((GY1 - GY0) / m)):
            x, y = GX0 + 0.12 + m * i, GY0 + 0.05 + m * j
            if (i + j) % 2 or min(abs(x + m / 2), abs(y + m / 2 + 0.4)) < m / 2 + 0.02 or x + m > GX1 - 0.05 or y + m > GY1 - 0.05:
                continue
            h = R.host_at(SLAB, x + m / 2, y + m / 2)
            t = 'soil_c' if r.random() < 0.88 else 'boss'
            R.quad(q.setdefault((h, t), Shape()), [V(x + a * m, y + b * m, G1 + 0.003) for a, b in ((0.03, 0.03), (0.97, 0.03), (0.97, 0.97), (0.03, 0.97))], Z)
    n = 46
    for i in range(n):
        a = 2 * PI * i / n
        x, y, s = 2.5 * math.cos(a), -0.4 + 1.75 * math.sin(a), 1 if i % 2 else -1
        if min(abs(x), abs(y + 0.4)) < 0.1:
            continue
        d = V(-2.5 * math.sin(a), 1.75 * math.cos(a), 0).normalized()
        o = V(x, y, G1 + 0.006) + V(-d.y, d.x, 0) * 0.08 * s
        e = V(-d.y, d.x, 0)
        R.quad(q.setdefault((R.host_at(SLAB, x, y), 'cream'), Shape()), [o + d * u * 0.075 + e * v * 0.045 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], Z)
    for (h, t), sh in q.items():
        decal(deco(h, t, sh))
    words(R.host_at(SLAB, -2, -2), 'pix_c', 'LEVEL 99', K.frame(V(-1.9, -1.35, G1 + 0.007), X, Y, Z), 0.3, 0.006, 0.006)
    words(R.host_at(SLAB, 2, -2), 'pix_b', 'WELKOM', K.frame(V(1.9, -1.35, G1 + 0.007), X, Y, Z), 0.3, 0.006, 0.006)


def underneath():
    """It says so, so it must be true."""
    for (x0, x1, y0, y1), p in SLAB.items():
        xm = (x0 + x1) / 2
        if y0 == GY0:
            y = y0 + 0.42
            deco(p, 'space', Shape().box(V(xm - 1.55, y - 0.24, G0 - 0.075), V(xm + 1.55, y + 0.24, G0), 0.012))
            words(p, 'pix_c', 'HIER ZITTEN' if x0 < 0 else 'GEEN SCHROEVEN', K.frame(V(xm, y, G0 - 0.076), X, -Y, -Z), 0.26, 0.012, fit=2.8)
        else:
            y = y1 - 0.55
            rows = UFO if x0 < 0 else SHIP
            f = K.frame(V(xm, y, G0), X, -Y, -Z)
            q = Shape()
            bitmap(q, rows, f, -0.045 * len(rows[0]), 0.045 * len(rows), 0.09, -0.01, 0.07)
            deco(p, 'al_b' if x0 < 0 else 'al_a', q)


ground()
FL, FR = skeleton()
sides()
back_and_top(FR)
marquee()
speakers()
screen()
DECK, STICK, PLATE, APRON = controls()
coin_front(FR)
COINS = electronics(FL)
SEAT, SEAT_TOP = stool()
GUM = gumballs()
LID, LID_TOP, TUB, TUB_FR = snacks()
tea_break()
parking()
ladder_and_mice(STICK, PLATE, APRON, SEAT, SEAT_TOP)
on_top()
right_side(GUM, LID, LID_TOP, TUB, TUB_FR)
queue()
wall()
backstage()
staff(COINS)
pinball()
last_level()
last_floor()
underneath()

K.fewer_shades(K.FAMILIES + (('white', 'cream', 'pale'),))
B.join()
if os.environ.get('NOBAKE') is None:
    print('faces nobody sees:', K.cull_hidden())
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.08, base=0.97, decal_ao=0.4, grain={'wood': ((7, 7, 0.8), 0.18), 'ply': ((8, 1, 8), 0.16), 'boards': ((0.8, 7, 7), 0.2), 'boards_b': ((0.8, 7, 7), 0.2), 'carpet': ((20, 20, 20), 0.12), 'slab': ((1.4, 1.4, 6), 0.2)})
    print('meshes saved:', K.mix_colours(ROOT, 'arcade'))
B.save(ROOT, 'arcade')
