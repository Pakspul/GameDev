"""The cuckoo clock for Unscrew. The cuckoo is on holiday, and everybody in the clock auditions for the job.

A carved chalet of a clock on a piece of farmhouse wall. A cow is stuck in the cuckoo's little door (KOE KOE), the jury sits on the balcony,
the stationmaster hangs from the minute hand so that it won't be seven o'clock yet, and on the shelf below the others queue. Behind the wall
sits the cuckoo itself: it never got further than its own balcony. In the wall live the woodworms, and behind it all is the bird they need.
It hangs, so there is no ground, and nothing is static.

Builds the scene from scratch, saves blender/unscrew/cuckooclock.blend and exports games/unscrew/real/cuckooclock.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/cuckooclock.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, forwards, sideways and away from the middle, or down where nothing is below it:
  * what stands on the shelf under the clock has its screw in front, never on top;
  * nothing in front of the wall points at the wall, and what is behind it points backwards or up;
  * the wall comes apart in three layers: the boards of the room, the logs outside, and the beams with the woodworms last.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
import bmesh  # noqa: E402
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
import unscrew_rooms as R  # noqa: E402
from unscrew_kit import Fine, Shape, at_, bx, decal, facing, into, solid  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1777)
PI, GAP, D2R = math.pi, 0.007, math.pi / 180
V, X, Y, Z = R.V, R.X, R.Y, R.Z
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'wall': ('#6b9c92', 0.8), 'wall_b': ('#557f77', 0.8), 'case': ('#a3603a', 0.75), 'case_b': ('#834826', 0.78), 'case_c': ('#d9a56c', 0.72), 'trim': ('#5d3320', 0.7),
    'roof': ('#b8442f', 0.8), 'roof_b': ('#9f3625', 0.8), 'roof_c': ('#cc5a3f', 0.8), 'carved': ('#5e9a4a', 0.75), 'carved_b': ('#79b45c', 0.75), 'dial': ('#4a2a1c', 0.6), 'dial_b': ('#f7ead0', 0.7), 'shelf': ('#c98d56', 0.75), 'shelf_b': ('#a96f3e', 0.8),
    'log': ('#b07a4e', 0.9), 'log_b': ('#8a5a38', 0.9), 'log_c': ('#c08a5a', 0.9), 'shutter': ('#3f7f5c', 0.75), 'awning': ('#f0a63c', 0.9), 'cloth': ('#c8433a', 0.9),
    'beam': ('#d9ab74', 0.9), 'beam_b': ('#c4935c', 0.9), 'ring': ('#a97a48', 0.9), 'hole': ('#8f6238', 0.95), 'dust': ('#efd7a8', 0.98),
    'brass': ('#e2b04a', 0.32, 0.6), 'steel': ('#c8d0d6', 0.35, 0.5), 'iron': ('#4a4f58', 0.5, 0.2), 'copper': ('#d07a4a', 0.35, 0.5), 'gold': ('#f4c64f', 0.5), 'cone': ('#8a5a38', 0.85), 'cone_b': ('#a9754a', 0.85),
    'black': ('#2a272b', 0.55), 'dark': ('#4d4a52', 0.7), 'white': ('#fbf8ef', 0.7), 'paper': ('#fdf6e3', 0.9), 'cream': ('#f3e3c2', 0.8), 'wood': ('#d6a566', 0.8), 'wood_b': ('#a8723f', 0.85), 'red': ('#d8433f', 0.6), 'yellow': ('#f6c53f', 0.6), 'orange': ('#f08a35', 0.6), 'green': ('#5c9b52', 0.8), 'leaf': ('#6fae55', 0.9), 'blue': ('#3f7fc1', 0.6), 'teal': ('#2f9c95', 0.7), 'plum': ('#87508f', 0.8), 'pink': ('#f3a4ad', 0.7), 'navy': ('#2f3f66', 0.8), 'sand': ('#f0d59a', 0.98), 'terracotta': ('#c8693f', 0.85), 'glass': ('#bfe2e6', 0.1, 0, 0, 0.26), 'lamp': ('#ffe2a0', 0.4, 0, 1.2),
    'skin': ('#f1c09a', 0.75), 'grey': ('#c9c6c0', 0.9), 'cow': ('#fbf3e6', 0.85), 'patch': ('#9a5a38', 0.85), 'muzzle': ('#f1b0a6', 0.7), 'horn': ('#e9dcb8', 0.6), 'cat': ('#e39a4e', 0.9), 'mouse': ('#a9a4a0', 0.9), 'mole': ('#5d5560', 0.95), 'piglet': ('#f4b3ad', 0.8), 'frog': ('#7dbb52', 0.7), 'hedgehog': ('#c99a6c', 0.9), 'spine': ('#6e4f3a', 0.9), 'beaver': ('#8f5f3f', 0.9), 'pale': ('#f3e7d3', 0.9), 'bat': ('#5f5364', 0.9), 'mask': ('#4a4148', 0.9), 'raccoon': ('#9b9aa4', 0.9), 'dog': ('#b87a4b', 0.9), 'rabbit': ('#d9c7b0', 0.9),
    'hen': ('#fbf3e2', 0.9), 'owl': ('#a9784c', 0.9), 'owl_b': ('#e6c89a', 0.9), 'cuckoo': ('#7f93a8', 0.85), 'cuckoo_b': ('#5f7288', 0.85), 'bar': ('#59616c', 0.9), 'chick': ('#b08a63', 0.95), 'wren': ('#a5683d', 0.9), 'pigeon': ('#9fa7b8', 0.85), 'swallow': ('#34466e', 0.8), 'comb': ('#e0403a', 0.6), 'beak': ('#f2a62f', 0.5), 'duck': ('#ffd43c', 0.4), 'snail': ('#e8c79a', 0.8), 'shell': ('#c9774a', 0.7), 'car_b': ('#8a4a2e', 0.8), 'worm': ('#f6dfb4', 0.7), 'worm_b': ('#e9c48a', 0.7), 'mud': ('#8a6a52', 0.98),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def quick_parent(obj, parent):
    """K.link_parent() without a scene update for each piece. Everything here stands loose until it gets its parent."""
    if obj.parent or parent.parent:
        return slow_parent(obj, parent)
    m = obj.matrix_basis.copy()
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_basis.inverted()
    obj.matrix_basis = m
    return obj


def round_as(r):
    """How many sides something round needs at radius r."""
    return 6 if r < 0.025 else 8 if r < 0.06 else 10 if r < 0.1 else 14 if r < 0.2 else 18 if r < 0.35 else 99


def fewer_faces(sh, center, radii, seg=16, rings=8, shape=None):
    """Shape.blob() with no more faces than its size needs: there are a thousand little ones."""
    r = max(radii)
    seg = min(seg, 6 if r < 0.03 else 8 if r < 0.06 else 10 if r < 0.12 else 14 if r < 0.2 else 24)
    return full_blob(sh, center, radii, seg, min(rings, max(4, round(seg * 0.6))), shape)


def fewer_sides(sh, center, r, h, axis=(0, 0, 1), seg=16, r2=None, smooth=True, bev=0.0):
    return full_cyl(sh, center, r, h, axis, min(seg, round_as(max(r, r2 or 0))), r2, smooth, bev if r > 0.12 else 0.0)


def fewer_turns(sh, profile, center=(0, 0, 0), seg=20, smooth=True):
    return full_lathe(sh, profile, center, min(seg, round_as(max(p[0] for p in profile)) + 2), smooth)


def fewer_rings(sh, center, R_, r, axis=(0, 0, 1), seg=28, ring=8, a0=0.0, a1=360.0, wobble=None):
    return full_torus(sh, center, R_, r, axis, min(seg, round_as(R_) + 2), min(ring, 4 if r < 0.018 else 5 if r < 0.028 else 6), a0, a1, wobble)


slow_parent, K.link_parent = K.link_parent, quick_parent
full_cyl, Shape.cyl = Shape.cyl, fewer_sides
full_lathe, Shape.lathe = Shape.lathe, fewer_turns
full_torus, K.torus = K.torus, fewer_rings
full_blob, Shape.blob = Shape.blob, fewer_faces
flat_letters = K.letters
K.letters = lambda sh, text, fr, height, depth=0.03, fat=0.0, spacing=1.0, slant=0.0, curve=2: flat_letters(sh, text, fr, height, depth, fat, spacing, slant, min(curve, 3 if height > 0.19 else 2))


def rope(sh, pts, rad, seg=8, closed=False):
    """A smooth tube through pts that doesn't twist: Shape.tube() turns its rings where the line changes direction. rad: one radius or a list."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    rad = rad if isinstance(rad, (list, tuple)) else [rad] * n
    rings, a = [], None
    for i, p in enumerate(pts):
        t = ((pts[(i + 1) % n] - pts[i - 1]) if closed else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])).normalized()
        a = t.orthogonal() if a is None else a - t * a.dot(t)
        a.normalize()
        b = t.cross(a)
        rings.append([sh.bm.verts.new(p + (a * math.cos(2 * PI * k / seg) + b * math.sin(2 * PI * k / seg)) * rad[i]) for k in range(seg)])
    for i in range(n if closed else n - 1):
        u, v = rings[i], rings[(i + 1) % n]
        o = 0
        if closed and i == n - 1:                 # the last ring meets the first one turned a little: the nearest corners
            o = min(range(seg), key=lambda k: (v[k].co - u[0].co).length)
        for k in range(seg):
            sh.bm.faces.new((u[k], u[(k + 1) % seg], v[(k + 1 + o) % seg], v[(k + o) % seg])).smooth = True
    if not closed:
        sh.bm.faces.new(list(reversed(rings[0])))
        sh.bm.faces.new(rings[-1])
    return sh


# ===================================================================== the plan =====================================================================
# -y is the front: the room. The clock hangs on the wall; behind the wall it is outside. z is up, and there is nothing below.
WX, WZ0, WZM, WZ1 = 4.3, 0.2, 3.3, 6.3                  # the wall: half its width, its bottom, the seam and the top
WY, C0, C1, O0, O1 = 0.9, 1.067, 1.95, 1.957, 2.117     # the face of the wall, the beams in it, and the logs outside
SZ, SY = 0.95, -1.85                                    # the shelf: its top and its front edge
PZ, PX, PY = 3.45, 2.85, -2.4                           # the balcony of the clock: its floor, half its width and its front edge
BX, BY, TOP = 2.0, -1.45, 6.1                           # the case: half its width, its front, and the top of its walls
RP, RE, RY0 = 8.1, 3.05, -2.2                           # the roof: its underside at the ridge, half its width, its front edge
AZ = 6.0                                                # the floor of the attic
DZ, DR = 4.78, 0.94                                     # the dial: the height of its middle, and its radius
QZ, QY = 2.55, 4.2                                      # the balcony outside: its floor and its edge
WALL, SHELF, FLOOR, BEAM, LOG, DECK = {}, {}, {}, {}, {}, {}
PARTS = {}
S2 = math.sqrt(0.5)
# who hides no screw: with too many of those, the ones that point down would never get their turn (and a screw in front would crowd the one below)
LOOSE = {'hen_in_hat', 'singing_pig', 'cat_in_disguise', 'alarm_clock', 'duck_on_wheels', 'frog_with_trumpet', 'desk', 'jury_table', 'wren'}


def on(host, name, m, c, half, h, look, turn=0.0, **k):
    k.setdefault('gap', GAP)
    return K.thing(B, name, m, c, half, h, look, None if name in LOOSE else host, turn, **k)


def boxes(q, *bs, bev=0.0, fr=None):
    for b in bs:
        K.sb(q, *b, bev, fr)
    return q


def words(p, m, s, o, n, h, tilt=0.0, depth=0.012, fat=0.003, spacing=1.05, curve=2):
    return R.words(B, p, m, s, Vector(o), Vector(n), h, depth, fat, spacing, tilt, curve)


def plaque(host, name, m, c, n, w, h, d, look, screws=((0, 0),), at=None, force=True, mc=0.0, tilt=0.0):
    """Something flat that hangs on an upright face through c that looks along n: w wide, h high and d thick, drawn by look(shape) in its own
    frame (x right, y up, z out). screws: their places (x, y) on its front. It hides a screw of host behind its middle, or at at=(x, y)."""
    fr = facing(Vector(c) + Vector(n) * GAP, n) @ Matrix.Rotation(tilt * D2R, 4, 'Z')
    f = Fine()
    f.px.box(V(-w / 2, -h / 2, 0), V(w / 2, h / 2, d), 0, fr)
    f.look(lambda q: into(q, look, fr))
    p = part(name, m, f, mc)
    for i, (x, y) in enumerate(screws):
        scr(p, fr @ V(x, y, d), n, i == 0, mc if i == 0 else mc + 0.2)
    if host is not None and at is not False:
        a = at or (0, 0)
        anchor(host, fr @ V(a[0], a[1], -GAP), n, mc)

    def d2(m2, fn, paint=False):
        o = deco(p, m2, into(Shape(), fn, fr))
        return decal(o) if paint else o
    d2.fr = fr
    return p, d2


# how far a leaf reaches in twenty directions, from its tip round: five pointed lobes, the lower ones smaller, and a notch at the stem
LOBE = [1.0, 0.74, 0.5, 0.72, 0.95, 0.7, 0.47, 0.6, 0.76, 0.52, 0.24, 0.52, 0.76, 0.6, 0.47, 0.7, 0.95, 0.72, 0.5, 0.74]


def leaf_(sh, c, n, up, s, h=0.05):
    """A carved vine leaf on a surface: domed lobes with a hollow middle."""
    fr = Matrix.Translation(Vector(c)) @ K.frame_at(Vector(c), Vector(n), Vector(up))
    N = 20
    rows = []
    for k, z in ((1.0, -0.004), (0.98, h * 0.35), (0.56, h)):
        rows.append([sh.bm.verts.new(fr @ V(-k * s * w * math.sin(t), k * s * w * math.cos(t), z)) for t, w in ((2 * PI * i / N + (0.05 if i % 4 == 1 else -0.05 if i % 4 == 3 else 0), LOBE[i] if k > 0.9 else 0.35 + 0.65 * LOBE[i]) for i in range(N))])
    for a, b in zip(rows, rows[1:]):
        for i in range(N):
            f = sh.bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]))
            f.smooth = a is not rows[0]
    mid = sh.bm.verts.new(fr @ V(0, 0, h * 0.55))
    for i in range(N):
        sh.bm.faces.new((rows[-1][i], rows[-1][(i + 1) % N], mid)).smooth = True
    return sh


def heart_cut(sh, fr, s, d=0.02):
    return K.heart(sh, fr, s, d)


def shingles(p, o, ex, up, n, hw, h0, h1, mats, w=0.24, h=0.2, lift=0.018, lean=0.022):
    """Wooden shingles on a flat slope: o the middle of its lower edge, ex along it, up the slope."""
    qs = [Shape() for _ in mats]
    K.slates(qs, lambda u, v: (o + ex * u + up * v, n), lambda v: hw, h0, h1, w, h, 0.012, lift, (0.55, 0.25, 0.2), RND, lean=lean)
    for m, q in zip(mats, qs):
        deco(p, m, q)


# ===================================================================== the wall =====================================================================
def board_wall():
    """The room's side: painted boards, in two rows. What hangs on it hides some of their screws."""
    xs = (-WX, -2.05, 0.0, 2.05, WX)
    for r, (z0, z1) in enumerate(((WZ0, WZM), (WZM, WZ1))):
        for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
            a, b, c, d = x0 + 0.005 * (i > 0), x1 - 0.005 * (i < 3), z0 + 0.005 * r, z1 - 0.005 * (1 - r)
            f = Fine()
            f.px.box(V(a, WY, c), V(b, C0 - GAP, d), 0)
            n = round((b - a) / 0.33)
            w = (b - a) / n

            def look(q):
                g = Fine()
                for k in range(n):
                    g.box(V(a + k * w + 0.008, WY, c), V(a + (k + 1) * w - 0.008, C0 - GAP, d), 0, step=(None, None, 0.42))  # noqa: B023
                g.box(V(a + 0.02, WY + 0.022, c + 0.004), V(b - 0.02, C0 - 0.02, d - 0.004), 0)  # noqa: B023
                me = bpy.data.meshes.new('tmp')
                g.bm.to_mesh(me)
                g.bm.free()
                g.px.bm.free()
                q.bm.from_mesh(me)
            f.look(look)
            p = part('board_wall', 'wall', f)
            WALL[x0, x1, z0, z1] = p
            s = -1 if i < 2 else 1
            q = Shape()
            if r == 0:                    # a skirting and a rail
                boxes(q, (a, b, WY - 0.05, WY + 0.02, WZ0, WZ0 + 0.16), (a, b, WY - 0.03, WY + 0.02, WZ0 + 0.16, WZ0 + 0.2), (a, b, WY - 0.045, WY + 0.02, WZM - 0.15, WZM - 0.06), bev=0.01)
            else:
                boxes(q, (a, b, WY - 0.07, WY + 0.02, WZ1 - 0.1, WZ1 - 0.0), (a, b, WY - 0.04, WY + 0.02, WZ1 - 0.17, WZ1 - 0.1), bev=0.01)
            deco(p, 'wall_b', q)
            xm = s * (3.85 if i in (0, 3) else 1.6)
            if r == 0:
                scr(p, V(s * (3.95 if i in (0, 3) else 0.7), WY, 1.45), -Y, True)
                scr(p, V(s * (2.35 if i in (0, 3) else 1.6), WY, 2.7), -Y, False, 0.2)
                scr(p, V(s * (3.4 if i in (0, 3) else 1.2), WY, 0.55), -Y, False)
            else:
                scr(p, V(xm, WY, 5.75 if i in (0, 3) else 4.0), -Y, i in (0, 3), 0 if i in (0, 3) else 0.4)
                scr(p, V(s * (2.5 if i in (0, 3) else 0.5), WY, 3.72 if i in (0, 3) else 5.4), -Y, False, 0.1)


COLS = ((-WX, -3.3), (-3.3, -1.1), (-1.1, 1.1), (1.1, 3.3), (3.3, WX))
HOLES = {}


def rings_on(q, c, n, r, k=4, sq=1.0):
    """The year rings of a sawn beam."""
    fr = facing(c, n)
    for j in range(k):
        a = r * (j + 0.6) / k
        for i in range(14):
            t, u = 2 * PI * i / 14, 2 * PI * (i + 1) / 14
            P = [fr @ V(x * math.cos(v) + 0.02, x * sq * math.sin(v) - 0.01, 0.003) for v, x in ((t, a), (u, a), (u, a + 0.012), (t, a + 0.012))]
            R.quad(q, P, Vector(n))


def smooth_burrow(f, fr, hu, hv, depth):
    """The walls of a K.hollow() on one smooth curve, without the steps of its grid (as in dinosaur.py). fr is the frame it returned."""
    inv = fr.inverted()
    at = {v: inv @ v.co for v in f.bm.verts}
    q_of = lambda v: (abs(at[v].x / hu) ** 3 + abs(at[v].y / hv) ** 3) ** (1 / 3)  # noqa: E731
    deep = [v for v, p in at.items() if -0.03 < p.z < depth - 0.01]

    def move(v, p):
        at[v], v.co = p, fr @ p
    for v in deep:                             # where the rim crosses an edge of the grid, the nearest end goes onto it
        for w in [h.other_vert(v) for h in v.link_edges]:
            if q_of(w) > 1.002 and q_of(v) < 0.998:
                o = v if 1 - q_of(v) < q_of(w) - 1 else w
                k = 1 / q_of(o)
                move(o, V(at[o].x * k, at[o].y * k, at[o].z))
    for v in deep:
        move(v, V(at[v].x, at[v].y, depth - depth * 1.01 * (1 - max(0.0, 1 - max(0.0, 1 - q_of(v)) / 0.24) ** 3)))
    rim = lambda v: abs(q_of(v) - 1) < 0.004  # noqa: E731
    for h in {h for v in deep for h in v.link_faces if len(h.verts) == 4}:
        o = list(h.verts)
        for e in (0, 1):                       # folded along the rim, not across it
            if rim(o[e]) and rim(o[e + 2]) and not (rim(o[1 - e]) or rim(o[3 - e])):
                bmesh.utils.face_split(h, o[e], o[e + 2])
                break
    for h in {h for v in deep for h in v.link_faces}:
        h.smooth = True


def beams():
    """What the wall is made of. Every block has a burrow: at the ends of the wall you look into them from outside, the others open into the room, behind the boards."""
    for r, (z0, z1) in enumerate(((WZ0, WZM), (WZM, WZ1))):
        for i, (x0, x1) in enumerate(COLS):
            a, b, c, d = x0 + 0.004 * (i > 0), x1 - 0.004 * (i < 4), z0 + 0.004 * r, z1 - 0.004 * (1 - r)
            f = Fine()
            out = [(a, C0), (b, C0), (b, C1), (a, C1)]
            if i in (0, 4):
                side, u0, u1, v0, v1, dp = 3 if i == 0 else 1, 0.09, C1 - C0 - 0.09, z0 + 1.02, z0 + 2.35, 0.78
            else:
                side, u0, u1, v0, v1, dp = 0, 0.14, b - a - 0.14, (z0 + 0.9 if i != 2 else z0 + 0.62), (z0 + 2.5 if i != 2 else z0 + 2.62), 0.72
            fr = K.hollow(f, out, side, c, d, u0, u1, v0, v1, dp, step=0.082, even=True)
            smooth_burrow(f, fr, (u1 - u0) / 2, (v1 - v0) / 2, dp)
            p = part('beams', 'beam', f)
            BEAM[i, r] = p
            HOLES[i, r] = (fr, v0, (u1 - u0) / 2)
            n = -Y if side == 0 else X * (-1 if side == 3 else 1)
            q, g = Shape(), Shape()
            for k in range(1, 6):          # the joints between the beams
                z = z0 + (z1 - z0) * k / 6
                if side == 0 and v0 - 0.02 < z < v1 + 0.02:
                    for u, v in ((a, a + 0.12), (b - 0.12, b)):
                        R.quad(q, [V(u, C0 - 0.002, z - 0.009), V(v, C0 - 0.002, z - 0.009), V(v, C0 - 0.002, z + 0.009), V(u, C0 - 0.002, z + 0.009)], -Y)
                elif side == 0:
                    R.quad(q, [V(a, C0 - 0.002, z - 0.009), V(b, C0 - 0.002, z - 0.009), V(b, C0 - 0.002, z + 0.009), V(a, C0 - 0.002, z + 0.009)], -Y)
                elif not v0 - 0.02 < z < v1 + 0.02:
                    x = a - 0.002 if i == 0 else b + 0.002
                    R.quad(q, [V(x, C0, z - 0.012), V(x, C1, z - 0.012), V(x, C1, z + 0.012), V(x, C0, z + 0.012)], n)
            if side:
                x = a if i == 0 else b
                for k in range(6):
                    z = z0 + (z1 - z0) * (k + 0.5) / 6
                    if not v0 - 0.2 < z < v1 + 0.2:
                        rings_on(g, V(x, (C0 + C1) / 2 + (0.1 if k % 2 else -0.08), z), n, 0.2, 4, 0.9)
                rr = random.Random(i * 7 + r)
                h = Shape()                # little worm holes
                for _ in range(16):
                    y, z = rr.uniform(C0 + 0.07, C1 - 0.07), rr.uniform(z0 + 0.1, z1 - 0.1)
                    if not v0 - 0.12 < z < v1 + 0.12:
                        s = rr.uniform(0.016, 0.03)
                        R.quad(h, [V(x, y + s * math.cos(2 * PI * j / 8), z + s * math.sin(2 * PI * j / 8)) + n * 0.005 for j in range(8)], n)
                decal(deco(p, 'trim', h))
                decal(deco(p, 'ring', g))
                scr(p, V(x, (C0 + C1) / 2, z0 + 0.42), n, True)
                scr(p, V(x, (C0 + C1) / 2, z1 - 0.32), n, False, 0.15)
            else:
                g.bm.free()
                anchor(p, V((a + b) / 2 + (0.35 if i != 2 else 0.6), C0, z0 + (0.4 if i != 2 else 0.34)), -Y)
            decal(deco(p, 'beam_b' if side else 'ring', q))
            if r == 0:
                xm = (a + b) / 2
                for u, mc in ((-0.6, 0), (0.6, 0.0)) if side == 0 else ((0.0, 0.1),):
                    scr(p, V(xm + u, 1.5, WZ0), -Z, not mc and u < 0, mc)
            anchor(p, V((a + b) / 2, C1, z0 + 1.6), Y)


def wall_cap():
    """The rail on top of the wall."""
    for s in (-1, 1):
        a, b = (-WX - 0.08, -0.004) if s < 0 else (0.004, WX + 0.08)
        f = bx(a, b, WY - 0.1, O1 + 0.08, WZ1 + GAP, WZ1 + 0.16, 0.35)
        p = part('wall_cap', 'wall_b', f, bev=0.02)
        PARTS['cap', s] = p
        scr(p, V(s * 2.2, 1.5, WZ1 + 0.16), Z, False, 0.1)
        for i, x in ((0, 3.75), (1, 2.5), (2, 0.55)):
            anchor(BEAM[{0: 2 + 2 * s, 1: 2 + s, 2: 2}[i], 1], V(s * x, 1.5 if i else 1.25, WZ1), Z, 0.0 if i < 2 else 0.3)


def outside_wall():
    """The outside of the farmhouse: logs, weathered by a hundred winters."""
    xs = (-WX, -1.5, 1.5, WX)
    for r, (z0, z1) in enumerate(((WZ0, WZM), (WZM, WZ1))):
        for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
            a, b, c, d = x0 + 0.005 * (i > 0), x1 - 0.005 * (i < 2), z0 + 0.005 * r, z1 - 0.005 * (1 - r)
            f = Fine()
            f.px.box(V(a, O0, c), V(b, O1, d), 0)
            n = 6
            h = (z1 - z0) / n

            def look(q):
                for k in range(n):
                    za, zb = max(c, z0 + k * h + 0.006), min(d, z0 + (k + 1) * h - 0.006)  # noqa: B023
                    P, Q = [], []
                    nx = max(3, round((b - a) / 0.62))  # noqa: B023
                    for j in range(6):
                        t = j / 5
                        y = O1 - 0.06 + 0.06 * math.sqrt(max(0.0, 1 - (2 * t - 1) ** 2))
                        P.append([V(a + (b - a) * m / nx, y, za + (zb - za) * t) for m in range(nx + 1)])  # noqa: B023
                        Q.append([V(a + (b - a) * m / nx, O0, za + (zb - za) * t) for m in range(nx + 1)])  # noqa: B023
                    K.slab_into(q.bm, P, Q)
            f.look(look)
            p = part('log_wall', 'log', f)
            LOG[i, r] = p
            for k, (u, z, mc) in enumerate(((0.3, 0.5, 0), (-0.3, 0.5, 0.2))):
                x = (a + b) / 2 + u * (b - a)
                zz = 0.75 if r == 0 else 5.98
                scr(p, V(x, O1, zz), Y, k == 0, mc)
            crack = Shape()                # cracks and knots
            rr = random.Random(i + r * 5)
            for _ in range(9):
                x, k = rr.uniform(a + 0.2, b - 0.5), rr.randrange(6)
                z = z0 + (k + rr.uniform(0.35, 0.65)) * h
                w = rr.uniform(0.15, 0.5)
                R.quad(crack, [V(x, O1 + 0.002, z), V(x + w * 0.5, O1 + 0.002, z - 0.012), V(x + w, O1 + 0.002, z), V(x + w * 0.5, O1 + 0.002, z + 0.008)], Y)
            decal(deco(p, 'log_b', crack))


# ===================================================================== the shelf =====================================================================
def shelf():
    xs = (-WX, -1.45, 1.45, WX)
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        a, b = x0 + 0.005 * (i > 0), x1 - 0.005 * (i < 2)
        p = part('shelf', 'shelf', bx(a, b, SY, WY - GAP, SZ - 0.2, SZ, 0.3), bev=0.025)
        SHELF[x0, x1] = p
        g = Shape()                        # the grain: long joints, and a carved edge that hangs down in front
        for y in (-0.95, -0.1):
            R.quad(g, [V(a, y - 0.006, SZ + 0.002), V(b, y - 0.006, SZ + 0.002), V(b, y + 0.006, SZ + 0.002), V(a, y + 0.006, SZ + 0.002)], Z)
        decal(deco(p, 'shelf_b', g))
        n = round((b - a) / 0.36)
        w = (b - a) / n
        e = Shape()
        for k in range(n):
            xm = a + (k + 0.5) * w
            P = [V(xm - w / 2 + 0.004, SY + 0.02, SZ - 0.19)] + [V(xm - w / 2 * math.cos(PI * j / 8) * 0.98, SY + 0.02, SZ - 0.22 - 0.13 * math.sin(PI * j / 8)) for j in range(9)] + [V(xm + w / 2 - 0.004, SY + 0.02, SZ - 0.19)]
            e.prism(P, V(0, 0.06, 0))
        deco(p, 'shelf_b', e)
        h = Shape()
        for k in range(n):
            K.heart(h, facing(V(a + (k + 0.5) * w, SY + 0.018, SZ - 0.255), -Y), 0.035, 0.012)
        deco(p, 'cloth', h)
        for x in ((-3.4, -2.1), (-1.2, 1.2), (2.37, 3.3))[i]:
            scr(p, V(x, SY, SZ - 0.1), -Y, abs(x) > 3 or x == -1.2)
        for u, y, mc in ((0.22, -0.85, 0), (0.78, -0.85, 0.0), (0.5, -0.2, 0.2)):
            scr(p, V(a + (b - a) * u, y, SZ - 0.2), -Z, True)
        if i != 1:
            s = -1 if i == 0 else 1
            scr(p, V(s * WX, -0.6, SZ - 0.1), X * s, False, 0.1)
    for k, x in enumerate((-3.3, 0.0, 3.3)):    # carved brackets
        prof = [(WY - GAP, 0.24), (WY - GAP, SZ - 0.2 - GAP), (SY + 0.35, SZ - 0.2 - GAP), (SY + 0.38, SZ - 0.32), (-0.75, 0.5), (-0.35, 0.52), (0.05, 0.36), (0.45, 0.3)]
        f = Fine()
        f.prism([V(x - 0.12, y, z) for y, z in prof], X * 0.24)
        p = part('bracket', 'shelf_b', f, bev=0.02)
        for s in (-1, 1):
            q = Shape()
            leaf_(q, V(x + s * 0.12, 0.35, 0.52), X * s, V(0, -0.7, 0.35), 0.2, 0.05)
            leaf_(q, V(x + s * 0.12, -0.25, 0.63), X * s, V(0, -1, 0.1), 0.12, 0.04)
            deco(p, 'carved', q)
        scr(p, V(x, 0.42, 0.3 + 0.003), V(0, -0.1, -1), True)
        scr(p, V(x, SY + 0.6, 0.63), V(0, -0.55, -1), False, 0.2)


# ===================================================================== the case of the clock =====================================================================
def balcony():
    for s in (-1, 1):
        a, b = (-PX, -0.004) if s < 0 else (0.004, PX)
        p = part('balcony', 'case_b', bx(a, b, PY, WY - GAP, PZ - 0.2, PZ, 0.35), bev=0.02)
        FLOOR[s] = p
        g = Shape()
        K.joints(g, a, b, PY + 0.02, WY - 0.02, PZ, 9, 0.24, 0.006)
        decal(deco(p, 'trim', g))
        q, c = Shape(), Shape()
        for k in range(8):                 # beam ends in front and beside, and a carved frill
            x = a + (b - a) * (k + 0.5) / 8
            boxes(q, (x - 0.05, x + 0.05, PY - 0.06, PY + 0.4, PZ - 0.31, PZ - 0.19), bev=0.01)
        for k in range(8):
            y = PY + 0.25 + k * 0.42
            boxes(q, (*sorted((s * (PX + 0.06), s * (PX - 0.4))), y - 0.05, y + 0.05, PZ - 0.31, PZ - 0.19), bev=0.01)
        for y in (-1.75, -1.0, -0.2):      # joists underneath
            boxes(q, (*sorted((s * 0.03, s * (PX - 0.42))), y - 0.05, y + 0.05, PZ - 0.27, PZ - 0.19), bev=0.01)
        deco(p, 'case_c', q)
        for x, z, t, w in ((0.35, -0.42, 0.25, 0.26), (0.85, -0.38, 0.6, 0.2), (1.3, -0.36, 0.9, 0.16)):       # carving that hangs below the front
            leaf_(c, V(s * x, PY + 0.06, PZ + z), -Y, V(s * t, 0, -1), w, 0.07)
        deco(p, 'carved', c)
        scr(p, V(s * 2.05, PY, PZ - 0.1), -Y, True)
        scr(p, V(s * 1.2, PY, PZ - 0.1), -Y, False, 0.0)
        scr(p, V(s * PX, -0.9 if s < 0 else -1.45, PZ - 0.1), X * s, True)
        scr(p, V(s * PX, 0.1, PZ - 0.1), X * s, False, 0.2)


def rail(name, a, b, screws, posts=True):
    """A piece of the railing with a row of cut-out boards, from a to b on the edge of the balcony."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    L = (b - a).length
    n = V(d.y, -d.x, 0)
    fr = facing(a, n)
    f = Fine()
    f.px.box(V(0, 0, -0.08), V(L, 0.56, 0.08), 0, fr)

    def look(q):
        q.box(V(0, 0.0, -0.04), V(L, 0.07, 0.04), 0.01, fr).box(V(0, 0.48, -0.06), V(L, 0.56, 0.06), 0.015, fr)
        k = round(L / 0.2)
        w = L / k
        for i in range(k):
            x = w * (i + 0.5)
            P = [(-0.42, 0.05), (-0.42, 0.14), (-0.22, 0.2), (-0.42, 0.27), (-0.3, 0.38), (-0.42, 0.5)]
            P = [(x + u * w, z) for u, z in P] + [(x - u * w, z) for u, z in reversed(P)]
            q.prism([fr @ V(u, z, -0.018) for u, z in P], n * 0.036)
    f.look(look)
    p = part(name, 'case_c', f)
    q = Shape()
    for x in (0.05, L - 0.05) if posts else ():
        q.box(V(x - 0.05, 0, -0.05), V(x + 0.05, 0.64, 0.05), 0.01, fr).blob(fr @ V(x, 0.69, 0), (0.065, 0.065, 0.065), seg=10, rings=7)
    if q.bm.verts:
        deco(p, 'case_b', q)
    for u, z, mc in screws:
        scr(p, fr @ V(u * L, z, 0.08), n, not mc, mc)
        deco(p, 'case_c', Shape().box(V(u * L - 0.13, z - 0.12, -0.03), V(u * L + 0.13, z + 0.12, 0.078), 0.015, fr))
    return p, fr


def case_walls():
    y0, y1 = BY, 0.735
    t = 0.14
    zt = TOP - 0.01
    for s in (-1, 1):                      # the front, in two halves behind the dial
        a, b = (-BX, -0.004) if s < 0 else (0.004, BX)
        p = part('case_front', 'case', bx(a, b, y0, y0 + 0.16, PZ + GAP, zt, 0.24), bev=0.015)
        PARTS['front', s] = p
        q, c, l2 = Shape(), Shape(), Shape()
        xo = s * (BX - 0.1)
        boxes(q, (*sorted((s * (BX + 0.02), s * (BX - 0.2))), y0 - 0.05, y0 + 0.02, PZ + 0.03, zt - 0.01), (a, b, y0 - 0.05, y0 + 0.02, zt - 0.14, zt - 0.01), (a, b, y0 - 0.04, y0 + 0.02, PZ + 0.03, PZ + 0.16), bev=0.012)
        deco(p, 'case_c', q)
        for x, z, t_, w in ((1.42, 5.62, -0.8, 0.27), (1.12, 5.82, -1.4, 0.16), (1.62, 5.22, -0.25, 0.2), (1.5, 3.98, -0.8, 0.25), (1.65, 4.38, -0.1, 0.17)):
            leaf_(c if w > 0.2 else l2, V(s * x, y0, z), -Y, V(s * t_ * -1, 0, 1 if z > 4.7 else -1), w, 0.09)
        deco(p, 'carved', c)
        deco(p, 'carved_b', l2)
        scr(p, V(xo, y0 - 0.05, 4.75), -Y, True)
        scr(p, V(s * 1.2, y0, 4.0 + 0.0), -Y, False, 0.3)
        anchor(p, V(s * 0.45, y0, DZ + 0.1), -Y)
    for s in (-1, 1):                      # the sides, with a window or a door
        for j, (a, b) in enumerate(((y0 + 0.165, -0.35), (-0.342, y1))):
            x0, x1 = sorted((s * BX, s * (BX - t)))
            p = part('case_side', 'case', bx(x0, x1, a, b, PZ + GAP, zt, 0.3), bev=0.012)
            PARTS['side', s, j] = p
            q = Shape()
            xx = sorted((s * (BX - 0.02), s * (BX + 0.04)))
            boxes(q, (*xx, a, b, zt - 0.14, zt - 0.02), (*xx, a, b, PZ + 0.03, PZ + 0.14), bev=0.012)
            for k in range(1, round((b - a) / 0.27)):
                y = a + (b - a) * k / round((b - a) / 0.27)
                boxes(q, (*sorted((s * (BX - 0.02), s * (BX + 0.014))), y - 0.014, y + 0.014, PZ + 0.14, zt - 0.14))
            deco(p, 'case_c', q)
            scr(p, V(s * BX, (a + b) / 2 + (0.32 if j else -0.25), 5.7), X * s, True)
            scr(p, V(s * BX, (a + b) / 2 - (0.32 if j else -0.25), 3.85), X * s, False, 0.15)
    f = Fine()                             # the back: it carries everything, and shows over the wall
    f.prism([V(-BX, 0.745, PZ + GAP), V(BX, 0.745, PZ + GAP), V(BX, 0.745, TOP - 0.02), V(0, 0.745, RP - 0.03), V(-BX, 0.745, TOP - 0.02)], Y * (WY - GAP - 0.745))
    p = part('back_panel', 'case_b', f, bev=0.01)
    PARTS['back'] = p
    q = Shape()
    for z in (3.9, 4.5, 5.1, 5.7, 6.3, 6.9, 7.5):
        w = BX if z < TOP else RP - z - 0.05
        R.quad(q, [V(-w, 0.743, z - 0.008), V(w, 0.743, z - 0.008), V(w, 0.743, z + 0.008), V(-w, 0.743, z + 0.008)], -Y)
    decal(deco(p, 'trim', q))
    for x, z, mc in ((-1.55, 5.45, 0), (1.55, 5.45, 0), (0.0, 7.2, 0)):
        scr(p, V(x, 0.745, z), -Y, not mc, mc)
    for x, z in ((-1.2, 4.3), (1.2, 4.3)):
        anchor(R.host_at(WALL, x, z), V(x, WY, z), -Y)


def gable():
    """The pointed top of the front, with the cuckoo's door in it."""
    y0, y1 = BY, BY + 0.16
    hx, z0, z1 = 0.56, 6.32, 7.2
    zt = lambda x: RP - 0.02 - abs(x)  # noqa: E731
    f = Fine()
    w = zt(0) - TOP
    for s in (-1, 1):
        P = [(s * hx, z0), (s * hx, z1), (s * hx, zt(hx)), (s * w, TOP), (s * hx, TOP)]
        f.look(lambda q: q.prism([V(x, y0, z) for x, z in P], Y * (y1 - y0)))  # noqa: B023
        f.px.prism([V(x, y0, z) for x, z in ((s * hx, TOP), (s * hx, zt(hx)), (s * w, TOP))], Y * (y1 - y0))
    f.look(lambda q: q.prism([V(-hx, y0, TOP), V(hx, y0, TOP), V(hx, y0, z0), V(-hx, y0, z0)], Y * (y1 - y0)).prism([V(-hx, y0, z1), V(hx, y0, z1), V(hx, y0, zt(hx)), V(0, y0, zt(0)), V(-hx, y0, zt(hx))], Y * (y1 - y0)))
    f.px.box(V(-hx - 0.03, y0 + 0.001, TOP + 0.002), V(hx + 0.03, y1 - 0.001, z0), 0)
    f.px.prism([V(-hx - 0.03, y0 + 0.001, z1), V(hx + 0.03, y0 + 0.001, z1), V(hx + 0.03, y0 + 0.001, zt(hx) - 0.05), V(0, y0 + 0.001, zt(0) - 0.01), V(-hx - 0.03, y0 + 0.001, zt(hx) - 0.05)], Y * (y1 - y0 - 0.002))
    p = part('gable', 'case', f)
    PARTS['gable'] = p
    q, c = Shape(), Shape()
    boxes(q, (-hx - 0.09, -hx, y0 - 0.05, y0 + 0.05, z0 - 0.05, z1 + 0.05), (hx, hx + 0.09, y0 - 0.05, y0 + 0.05, z0 - 0.05, z1 + 0.05), (-hx - 0.12, hx + 0.12, y0 - 0.06, y0 + 0.05, z1, z1 + 0.1), bev=0.012)
    deco(p, 'case_c', q)
    for s in (-1, 1):
        leaf_(c, V(s * 1.33, y0, 6.36), -Y, V(s * 1, 0, 0.35), 0.24, 0.09)
        leaf_(c, V(s * 0.86, y0, 6.38), -Y, V(s * 0.3, 0, -1), 0.15, 0.07)
    deco(p, 'carved', c)
    for x, z, mc in ((-0.99, 6.72, 0), (0.99, 6.72, 0)):
        scr(p, V(x, y0, z), -Y, True, mc)
    # the board they perform on
    f = bx(-0.45, 0.45, -2.55, y0 - 0.055, 6.16, 6.3, 0.2)
    p = part('stage', 'case_c', f, bev=0.02)
    PARTS['stage'] = p
    q = Shape()
    for k in range(5):
        for s in (-1, 1):
            y = -1.62 - k * 0.19
            K.bar(q, V(-0.32, y, 6.13), V(0.32, y - 0.19, 6.13), 0.05, 0.03) if s > 0 else K.bar(q, V(0.32, y, 6.1), V(-0.32, y - 0.19, 6.1), 0.05, 0.03)
    deco(p, 'brass', q)
    for s in (-1, 1):
        scr(p, V(s * 0.45, -2.3, 6.23), X * s, s < 0, 0 if s < 0 else 0.1)
    # the doors, wide open
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.6, s * 0.755))
        f = Fine()
        f.px.box(V(x0, -2.02, z0), V(x1, y0 - 0.055, z1), 0)
        f.look(lambda q: boxes(q, (x0 + 0.03, x1 - 0.03, -2.02, y0 - 0.055, z0, z1), bev=0.015))  # noqa: B023
        p = part('hatch_door', 'shutter', f)
        q = Shape()
        for a, b in ((z0 + 0.02, z0 + 0.12), (z1 - 0.12, z1 - 0.02)):
            boxes(q, (x0, x1, -2.0, y0 - 0.07, a, b), bev=0.01)
        deco(p, 'case_c', q)
        h = Shape()
        for e in (-1, 1):
            K.heart(h, facing(V(s * 0.678 + e * 0.045, -1.78, 6.7), X * e), 0.1, 0.012)
        deco(p, 'cloth', h)
        scr(p, V(s * 0.755 - s * 0.03, -1.76, 6.96), X * s, True)
        deco(p, 'shutter', Shape().box(V(min(s * 0.66, s * 0.725), -1.87, 6.85), V(max(s * 0.66, s * 0.725), -1.65, 7.07), 0.01))


def slope(s, y=0.0, d=0.0, o=0.0):
    """A place on the roof: y along the ridge, d down the slope from the ridge, o above its underside. The second value is the way up from the roof."""
    return V(s * (d + o) * S2, y, RP + (o - d) * S2), V(s * S2, 0, S2)


def roof():
    L = (RE + 0.0) / S2
    ys = (RY0, -0.66, WY - GAP)
    for s in (-1, 1):
        n, dn = V(s * S2, 0, S2), V(s * S2, 0, -S2)
        slabs = []
        for j, (a, b) in enumerate(zip(ys, ys[1:])):
            fr = K.frame(V(0, 0, RP), Y, dn, n)
            f = Fine()
            f.box(V(a + 0.004 * j, 0.02, 0.0), V(b - 0.004 * (1 - j), L, 0.115), 0, fr, step=0.35)
            p = part('roof_slab', 'case_b', f, bev=0.01)
            slabs.append(p)
            q = Shape()                    # rafters that you see from below
            for k in range(3):
                y = a + (b - a) * (k + 0.5) / 3
                q.box(V(y - 0.05, 2.35 / S2 * 1.0, -0.09), V(y + 0.05, L - 0.03, 0.01), 0.01, fr)
            deco(p, 'case_c', q)
            for d, mc in ((0.75, 0), (2.2, 0), (3.6, 0.2)):
                anchor(p, slope(s, (a + b) / 2 + 0.25, d, 0.115)[0], n, mc)
        # three courses of shingles, each over the one below it
        cuts = (0.1, 1.5, 2.93, L + 0.07)
        for k, (d0, d1) in enumerate(zip(cuts, cuts[1:])):
            fr = K.frame(V(0, 0, RP), Y, dn, n)
            f = Fine()
            f.box(V(RY0 - 0.02, d0 + 0.004, 0.122), V(WY - GAP + 0.02, d1 - 0.004, 0.265), 0, fr, step=0.35)
            p = part('shingles', 'roof', f, bev=0.01)
            PARTS['shingles', s, k] = p
            o = slope(s, (RY0 + WY) / 2, d1 - 0.004, 0.265)[0]
            shingles(p, o, Y * -s, -dn, n, (WY - RY0) / 2 + 0.02, 0.0, d1 - d0 - 0.01, ('roof', 'roof_b', 'roof_c'))
            for y, u, mc in ((-1.55, 0.62, 0), (0.25, 0.62, 0), (-0.65, 0.35, 0.35)):
                scr(p, slope(s, y, d0 + (d1 - d0) * u, 0.3)[0], n, not mc, mc)
        # the board along the gable, carved like lace
        a, b = 0.0, L + 0.12
        f = Fine()
        fr = K.frame(V(0, RY0 - 0.157, RP), dn, n, -Y)
        zz = (-0.2, 0.3)
        f.px.prism([fr @ V(x, y, 0) for x, y in ((0.0, zz[1]), (b, zz[1]), (b, zz[0]), (abs(zz[0]), zz[0]))], Y * 0.15)

        def look(q):
            P = [(zz[1] * -1.0, zz[1]), (b, zz[1])]  # noqa: B023
            m = 11
            for i in range(m):
                x1, x0 = b - (b - 0.3) * i / m, b - (b - 0.3) * (i + 1) / m  # noqa: B023
                P += [(x1 - 0.01, zz[0] + 0.1)] + [((x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(PI * t / 6) * 0.94, zz[0] + 0.06 - 0.13 * math.sin(PI * t / 6)) for t in range(7)] + [(x0 + 0.01, zz[0] + 0.1)]  # noqa: B023
            P += [(0.12, -0.12)]
            q.prism([fr @ V(x, y, 0) for x, y in P], Y * 0.15)  # noqa: B023
        f.look(look)
        p = part('gable_board', 'case_c', f)
        PARTS['gable_board', s] = p
        q, l2, bd = Shape(), Shape(), Shape()
        for x, w, t in ((0.75, 0.2, 0.6), (1.35, 0.25, 0.4), (2.05, 0.2, 0.7), (2.7, 0.27, 0.35), (3.35, 0.2, 0.6), (3.95, 0.25, 0.3)):
            leaf_(q if w > 0.22 else l2, fr @ V(x, 0.05 + (0.07 if w < 0.22 else -0.03), 0.0), -Y, fr.to_3x3() @ V(1, t * (1 if w < 0.22 else -1), 0), w, 0.09)
        for x in (1.7, 2.38, 3.05, 3.65):
            bd.blob(fr @ V(x, 0.12, 0.02), (0.05, 0.05, 0.05), seg=8, rings=6)
        deco(p, 'carved', q)
        deco(p, 'carved_b', l2)
        deco(p, 'cloth', bd)
        for x, mc in ((1.05, 0), (2.38, 0), (4.22, 0.2)):
            scr(p, fr @ V(x, -0.03 if x == 2.38 else 0.05, 0), -Y, not mc, mc)
        anchor(slabs[0], V(s * 1.6, RY0, RP - 1.6 + 0.08), -Y, 0.5)
    f = Fine()                             # the ridge
    zo = lambda x, o: RP + o / S2 - abs(x)  # noqa: E731
    P = [(-0.42, 0.44), (0, 0.44), (0.42, 0.44), (0.42, 0.29), (0, 0.29), (-0.42, 0.29)]
    f.prism([V(x, RY0 - 0.22, zo(x, o)) for x, o in P], Y * (WY - RY0 + 0.27))
    p = part('ridge', 'roof_b', f, bev=0.02)
    PARTS['ridge'] = p
    q = Shape()
    for k in range(9):
        y = RY0 - 0.05 + k * 0.37
        for s in (-1, 1):
            K.bar(q, V(0, y, zo(0, 0.44)), V(s * 0.43, y, zo(0.43, 0.44)), 0.035, 0.03, side=Y)
    deco(p, 'roof', q)
    for s in (-1, 1):
        for y, mc in ((-1.45, 0), (0.45, 0.1)):
            scr(p, slope(s, y, 0.27, 0.44)[0], V(s * S2, 0, S2), s < 0, mc)
        anchor(PARTS['shingles', s, 0], slope(s, -0.6, 0.33, 0.265)[0], V(s * S2, 0, S2))


def crest():
    """The carving on the point of the roof. There used to be a wooden cuckoo on it."""
    c = V(0, RY0 - 0.19, RP + 0.2)
    f = Fine()
    f.px.box(c + V(-0.5, -0.16, -0.42), c + V(0.5, 0, 0.62), 0)

    def look(q):
        for x, z, t, w in ((0, 0.42, 0, 0.3), (-0.33, 0.2, -0.8, 0.27), (0.33, 0.2, 0.8, 0.27), (-0.2, -0.13, -0.6, 0.22), (0.2, -0.13, 0.6, 0.22), (0, -0.3, 0, 0.2)):
            leaf_(q, c + V(x, -0.03, z), -Y, V(t, 0, 1 if z > 0 else -1), w, 0.12)
        K.blend(q, [(c + V(0, 0.0, 0.1), (0.3, 0.1, 0.34))], 0.06)
    f.look(look)
    p = part('crest', 'carved', f)
    PARTS['crest'] = p
    scr(p, c + V(0, -0.16, 0.1), -Y, True)
    deco(p, 'case_c', Shape().cyl(c + V(0, -0.1, 0.1), 0.17, 0.115, axis=Y, seg=20))


# ===================================================================== the dial =====================================================================
def dial():
    y = BY - GAP
    c = V(0, y, DZ)
    f = Fine()
    K.turned(f, [(DR, 0), (DR, 0.08), (DR - 0.05, 0.135), (DR - 0.3, 0.135)], c, axis=-Y, seg=44, coarse=20)
    p = part('dial', 'dial', f)
    PARTS['dial'] = p
    rg, nm, dt = Shape(), Shape(), Shape()
    K.hoop(rg, [(DR - 0.06, 0.12), (DR + 0.03, 0.09), (DR + 0.03, 0.15), (DR - 0.03, 0.17), (DR - 0.06, 0.155)], c, axis=-Y, seg=44)
    K.hoop(rg, [(0.5, 0.13), (0.55, 0.13), (0.55, 0.155), (0.5, 0.155)], c, axis=-Y, seg=30)
    deco(p, 'case_c', rg)
    for k, s in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        a = PI * k / 6
        K.letters(nm, s, facing(c + V(math.sin(a) * 0.725, -0.135, math.cos(a) * 0.725), -Y) @ Matrix.Rotation(-a, 4, 'Z'), 0.2, 0.03, 0.006, 0.88)
    for k in range(60):
        a = 2 * PI * k / 60
        if k % 5:
            dt.cyl(c + V(math.sin(a) * 0.855, -0.137, math.cos(a) * 0.855), 0.011, 0.012, axis=Y, seg=5)
        else:
            dt.blob(c + V(math.sin(a) * 0.855, -0.137, math.cos(a) * 0.855), (0.022, 0.012, 0.022), seg=6, rings=4)
    deco(p, 'dial_b', nm)
    decal(deco(p, 'dial_b', dt))
    q = Shape()
    q.cyl(c - Y * 0.1, 0.5, 0.075, axis=Y, seg=36)
    decal(deco(p, 'dial_b', q))
    q = Shape()
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 8
        leaf_(q, c + V(math.sin(a) * 0.36, -0.137, math.cos(a) * 0.36), -Y, V(math.sin(a), 0, math.cos(a)), 0.085, 0.02)
    deco(p, 'carved', q)
    for a, mc in ((35, 0), (330, 0.0), (85, 0.3)):
        scr(p, c + V(math.sin(a * D2R) * 0.73, -0.135, math.cos(a * D2R) * 0.73), -Y, not mc, mc)
    anchor(p, c - Y * 0.135, -Y)
    # ten to seven, for as long as he can hold on
    ys = 0.142
    hands = []
    for nm_, ang, ln, w, r in (('hour_hand', 205.0, 0.46, 0.075, 0.18), ('minute_hand', -58.0, 0.84, 0.062, 0.17)):
        fr = facing(c - Y * ys, -Y) @ Matrix.Rotation(-ang * D2R, 4, 'Z')
        f = Fine()
        K.turned(f, [(r, 0), (r, 0.14)], c - Y * ys, axis=-Y, seg=20, coarse=14)
        f.look(lambda q: q.box(V(-w / 2, 0, 0.045), V(w / 2, ln * 0.72, 0.1), 0.012, fr).prism([fr @ V(x, z, 0.045) for x, z in ((-w * 1.5, ln * 0.62), (0, ln * 0.52), (w * 1.5, ln * 0.62), (w * 0.9, ln * 0.8), (0, ln), (-w * 0.9, ln * 0.8))], -Y * 0.055))  # noqa: B023
        f.px.box(V(-w / 2, 0.1, 0.04), V(w / 2, ln, 0.1), 0, fr)
        p = part(nm_, 'cloth', f)
        hands.append(p)
        PARTS[nm_] = p
        ys += 0.147
        if nm_ == 'hour_hand':
            anchor(p, c - Y * (ys - GAP), -Y)
            scr(p, fr @ V(0, 0.36, 0.1), -Y, False, 9)
    scr(hands[1], c - Y * (ys - GAP), -Y, True)
    deco(hands[1], 'gold', Shape().cyl(c - Y * (ys - 0.03), 0.12, 0.05, axis=Y, seg=16))


# ===================================================================== what hangs under it =====================================================================
def chain(q, x, y, z0, z1, r=0.05):
    n = round((z1 - z0) / (r * 1.45))
    for k in range(n):
        z = z0 + (z1 - z0) * (k + 0.5) / n
        K.torus(q, V(x, y, z), r * 0.8, 0.014, axis=X if k % 2 else Y, seg=8, ring=4)


def weights():
    y = -0.72
    for i, (x, z0, name) in enumerate(((-1.2, 1.62, 'sleeping_cone'), (1.3, 1.5, 'pine_cone'))):
        H, w = 1.08, 0.34
        prof = K.Curve([(0.0, 0.05), (0.12, 0.22), (0.4, w), (0.7, 0.23), (0.92, 0.09), (1.0, 0.05)])
        r = lambda t: prof(t)[0]  # noqa: E731, B023

        def surf(a, v):
            t = v / H  # noqa: B023
            p = V(x + r(t) * math.cos(a), y + r(t) * math.sin(a), z0 + v)  # noqa: B023
            dr = (r(min(1, t + 0.02)) - r(max(0, t - 0.02))) / (0.04 * H)  # noqa: B023
            return p, V(math.cos(a), math.sin(a), -dr).normalized()
        f = Fine()
        f.px.cyl(V(x, y, z0 + H * 0.42), 0.3, H * 0.8, seg=12)
        f.look(lambda q: q.lathe([(r(t), t * H) for t in (0, 0.06, 0.15, 0.3, 0.45, 0.6, 0.75, 0.88, 1.0)], V(x, y, z0), seg=16))  # noqa: B023
        p = part(name, 'cone' if name == 'pine_cone' else 'spine', f)
        PARTS['cone', i] = p
        ch = Shape()
        chain(ch, x, y, z0 + H + 0.05, PZ - 0.2)
        K.torus(ch, V(x, y, z0 + H + 0.02), 0.05, 0.016, axis=Y, seg=10)
        deco(p, 'brass', ch)
        if name == 'pine_cone':
            qs = [Shape(), Shape()]
            K.round_slates(qs, surf, 0, 2 * PI, 0.03, H - 0.06, 0.2, 0.125, 0.012, 0.014, (0.7, 0.3), RND, lean=0.05)
            deco(p, 'cone', qs[0])
            deco(p, 'cone_b', qs[1])
            scr(p, V(x, y - 0.33, z0 + 0.46), -Y, True)
            scr(p, V(x, y, z0), -Z, False, 0.0)
            deco(p, 'cone', Shape().cyl(V(x, y - 0.28, z0 + 0.46), 0.13, 0.1, axis=Y, seg=12))


for fn in (board_wall, beams, wall_cap, outside_wall, shelf, balcony, case_walls, gable, roof, crest, dial, weights):
    fn()


# ===================================================================== who lives here =====================================================================
def bird(style, turn=0.0, nod=0.0, eyes='open', wings=None):
    """A bird that stands up straight, about 0.62 high, looking to -y. Returns look(shape) and bits(d), like R.critter().
    wings: where the tips are, for one that waves or holds something."""
    m, belly, beak, head, hr, body = {
        'hen': ('hen', 'hen', 'beak', V(0, -0.1, 0.47), 0.078, [((0, 0.03, 0.22), (0.15, 0.18, 0.15)), ((0, -0.05, 0.32), (0.09, 0.09, 0.12)), ((0, 0.19, 0.34), (0.05, 0.08, 0.11))]),
        'owl': ('owl', 'owl_b', 'beak', V(0, -0.01, 0.46), 0.14, [((0, 0.02, 0.22), (0.15, 0.13, 0.2)), ((0, 0.0, 0.34), (0.14, 0.12, 0.12))]),
        'cuckoo': ('cuckoo', 'white', 'beak', V(0, -0.05, 0.5), 0.088, [((0, 0.02, 0.24), (0.115, 0.12, 0.17)), ((0, -0.02, 0.37), (0.085, 0.085, 0.1))]),
        'pigeon': ('pigeon', 'pigeon', 'pink', V(0, -0.08, 0.43), 0.07, [((0, 0.03, 0.2), (0.12, 0.17, 0.13)), ((0, -0.05, 0.31), (0.08, 0.08, 0.1))]),
        'wren': ('wren', 'pale', 'horn', V(0, -0.07, 0.36), 0.085, [((0, 0.02, 0.2), (0.12, 0.14, 0.12)), ((0, -0.03, 0.29), (0.09, 0.09, 0.08))]),
    }[style]
    H = Matrix.Translation(head) @ Matrix.Rotation(turn * D2R, 4, 'Z') @ Matrix.Rotation(nod * D2R, 4, 'X')
    big = style == 'owl'
    wing = wings or ((-0.17, 0.04, 0.14), (0.17, 0.04, 0.14))

    def look(q):
        K.blend(q, [(V(*o), r) for o, r in body], 0.036)
        into(q, lambda s: s.blob(V(0, 0, 0), (hr * 1.04, hr, hr * 0.98), seg=14, rings=9), H)
        if style == 'owl':
            into(q, lambda s: [s.cyl(V(e * 0.09, 0, 0.13), 0.04, 0.09, axis=V(e * 0.5, 0, 1), r2=0.004, seg=6) for e in (-1, 1)], H)
        for e, t in zip((-1, 1), wing):
            a, t = V(e * 0.1, 0.0, 0.34), Vector(t)
            q.tube([a, a.lerp(t, 0.55), t], [0.05, 0.058, 0.018], seg=7)

    def bits(d):
        h = lambda mm, fn, *a: d(mm, lambda q: into(q, fn, H), *a)  # noqa: E731
        if belly != m:
            d(belly, lambda q: q.blob(V(0, -0.045 if not big else -0.055, 0.22), (0.09, 0.085, 0.14), seg=12, rings=8))
        if style == 'cuckoo':
            d('bar', lambda q: [q.tube([V(math.sin(a) * w, -0.047 - math.cos(a) * w * 0.95, z) for a in (-0.9, -0.45, 0, 0.45, 0.9)], [0.006] * 5, seg=4) for z, w in ((0.15, 0.079), (0.19, 0.086), (0.23, 0.089), (0.27, 0.085), (0.31, 0.072))])
        tl = {'hen': None, 'owl': 'owl', 'cuckoo': 'cuckoo_b', 'pigeon': 'cuckoo_b', 'wren': 'wren'}[style]
        if tl:
            up = {'wren': 0.24, 'owl': -0.08, 'cuckoo': -0.06, 'pigeon': 0.0}[style]
            d(tl, lambda q: q.prism([V(-0.035, 0.1, 0.17), V(0.035, 0.1, 0.17), V(0.055, 0.26, 0.13 + up), V(-0.055, 0.26, 0.13 + up)], V(0, 0.0, 0.028)))
        if big:
            h(belly, lambda q: [q.cyl(V(e * 0.062, -0.115, 0.01), 0.074, 0.03, axis=V(e * 0.25, -1, 0), seg=14) for e in (-1, 1)])
        ex, ey, er = (0.058, -0.137, 0.03) if big else (hr * 0.6, -hr * 0.82, 0.0135)
        if big:
            h('white', lambda q: [q.blob(V(e * ex, ey + 0.003, 0.012), (0.04, 0.012, 0.04), seg=10, rings=6) for e in (-1, 1)])
        if eyes == 'open':
            h('black', lambda q: [q.blob(V(e * ex, ey - (0.012 if big else 0), 0.014), (er * 0.8, 0.008, er), seg=8, rings=5) for e in (-1, 1)])
        elif eyes == 'shades':
            h('black', lambda q: [q.box(V(e * 0.044 - 0.037, -0.112, -0.004), V(e * 0.044 + 0.037, -0.074, 0.044), 0.01) for e in (-1, 1)] and q.box(V(-0.096, -0.09, 0.026), V(0.096, -0.076, 0.038)))
        elif eyes == 'shut':
            h('black', lambda q: [q.tube([V(e * ex - 0.02, ey, 0.02), V(e * ex, ey - 0.004, 0.006), V(e * ex + 0.02, ey, 0.02)], [0.005] * 3, seg=4) for e in (-1, 1)])
        ln = {'hen': 0.075, 'owl': 0.05, 'cuckoo': 0.085, 'pigeon': 0.06, 'wren': 0.07}[style]
        h(beak, lambda q: q.cyl(V(0, -hr * (0.95 if not big else 0.92) - ln * 0.4, -0.018), 0.026 if not big else 0.022, ln, axis=V(0, -1, -0.25 if not big else -1.1), r2=0.003, seg=7))
        if style in ('hen',):
            h('comb', lambda q: [q.blob(V(0, y, z), (0.014, 0.028, 0.034), seg=7, rings=5) for y, z in ((-0.045, 0.08), (0.0, 0.092), (0.04, 0.075))] and q.blob(V(0, -0.085, -0.065), (0.014, 0.016, 0.03), seg=7, rings=5))
        d('beak', lambda q: [q.cyl(V(e * 0.05, 0.0, 0.045), 0.012, 0.09, seg=6).blob(V(e * 0.05, -0.035, 0.01), (0.03, 0.055, 0.011), seg=7, rings=4) for e in (-1, 1)])
    return m, look, bits, H


def birdie(name, style, c, turn=0.0, k=1.0, host=None, at=None, n=Z, base=0.0, mc=0.0, m=None, top=0.6, **kw):
    """A bird() as a part, like R.pet(): d(material, fn) draws around its feet at k = 1, raw=True around its base."""
    bm, body, bits, H = bird(style, **kw)
    M = Matrix.Translation((0, 0, base)) @ Matrix.Scale(k, 4)
    p, d = on(host, name, m or bm, c, (0.17 * k, 0.165 * k), base + top * k, lambda q: into(q, body, M), turn, mc=mc, at=at if at is not None else (0, 0, base + top * k), n=n)

    def dk(m2, fn, paint=False, raw=False):
        return d(m2, fn if raw else (lambda q: into(q, fn, M)), paint)
    bits(dk)
    dk.head = H
    dk.M = M
    return p, dk


def pet(name, kind, c, turn=0.0, k=1.0, host=None, **kw):
    if name in LOOSE:
        host = None
    base = kw.get('base', 0.0)
    p, d = R.pet(B, name, kind, c, turn, k, host, **kw)
    d.M = Matrix.Translation((0, 0, base)) @ Matrix.Scale(k, 4)
    return p, d


def hd(d, m, fn, paint=False):
    """Something on the head of a pet() or a birdie()."""
    return d(m, lambda q: into(q, fn, d.head), paint)


def num(p, c, turn, s, o, h=0.1, m='black', n=-Y):
    """A number or a word on something that stands at c, turned by turn degrees; o is its place there."""
    g = at_(c, turn)
    r = g.to_3x3()
    return words(p, m, s, g @ Vector(o), r @ Vector(n), h)


def feathers(d, m, at, k=1.0, spread=70, raw=False):
    """A pair of paper wings on elastic, held out to both sides."""
    a = V(*at)
    for e in (-1, 1):
        def one(q):
            for j in range(5):
                t = (10 + (spread * j / 4) - 25) * D2R
                L = (0.3 - 0.03 * j) * k
                dr = V(e * math.cos(t), 0.1, -math.sin(t))  # noqa: B023
                sd = V(e * math.sin(t), 0, math.cos(t)) * 0.045 * k  # noqa: B023
                o = a + V(e * 0.08 * k, 0.012 * j, 0)  # noqa: B023
                q.prism([o - sd * 0.6, o + dr * L * 0.75 - sd, o + dr * L, o + dr * L * 0.75 + sd, o + sd * 0.6], V(0, 0.012, 0))
        d(m, one)


def paper_beak(d, m='orange', r=0.045, ln=0.13, y=-0.15, z=-0.02):
    """A beak of cardboard on a string."""
    hd(d, m, lambda q: q.cyl(V(0, y - ln / 2, z), r, ln, axis=V(0, -1, -0.1), r2=0.006, seg=9))
    hd(d, 'black', lambda q: K.torus(q, V(0, 0.0, z + 0.03), 0.112, 0.006, axis=V(0, 0.15, 1), seg=16, ring=4))


# ----- what the queue stands on: things out of a drawer. All of them are 0.33 deep, with room for a screw in front -----
def spool(d, h, m='red'):
    d('wood', lambda q: q.cyl(V(0, 0, 0.03), 0.18, 0.06, seg=20, bev=0.01).cyl(V(0, 0, h - 0.03), 0.18, 0.06, seg=20, bev=0.01), raw=True)
    d(m, lambda q: q.lathe([(0.13, 0.05), (0.155, 0.1), (0.155, h - 0.1), (0.13, h - 0.05)], seg=20), raw=True)
    d(m, lambda q: [K.torus(q, V(0, 0, z), 0.153, 0.013, seg=20, ring=4) for z in K.span(0.09, h - 0.09, max(2, round((h - 0.18) / 0.03)))], raw=True)


def brick_(d, h, m, lines=('trim',), w=0.2):
    d(m, lambda q: q.box(V(-w, -0.165, 0), V(w, 0.165, h), 0.02), raw=True)


def cork(d, h):
    d('wood', lambda q: q.lathe([(0.15, 0), (0.168, 0.02), (0.175, h - 0.03), (0.16, h)], seg=18), raw=True)
    r = random.Random(4)
    d('wood_b', lambda q: [q.blob(V(0.17 * math.cos(a), 0.17 * math.sin(a), z), (0.014, 0.014, 0.02), seg=5, rings=4) for a, z in ((r.uniform(0, 6.3), r.uniform(0.04, h - 0.04)) for _ in range(16))], raw=True)


def dice(d, h):
    d('white', lambda q: q.box(V(-h / 2, -0.166, 0), V(h / 2, h - 0.166, h), 0.035), raw=True)
    d('black', lambda q: [q.cyl(V(sx * h * 0.501, -0.166 + h / 2 + a * h * 0.26, h / 2 + b * h * 0.26), 0.03, 0.012, axis=X, seg=10) for sx in (-1, 1) for a, b in ((-1, -1), (1, 1), (0, 0), (-1, 1), (1, -1))], raw=True)


def matchbox(d, h, m='blue'):
    d(m, lambda q: q.box(V(-0.27, -0.165, 0), V(0.27, 0.165, h), 0.008), raw=True)
    d('yellow', lambda q: q.box(V(-0.21, -0.171, 0.05), V(0.21, -0.16, h - 0.05), 0), raw=True)
    d('trim', lambda q: [q.box(V(s * 0.262 - 0.012, -0.14, 0.03), V(s * 0.262 + 0.012, 0.14, h - 0.03), 0) for s in (-1, 1)], raw=True)


def thimble(d, h):
    d('steel', lambda q: q.lathe([(0.17, 0), (0.178, 0.02), (0.165, 0.05), (0.145, h - 0.04), (0.12, h)], seg=20), raw=True)
    d('iron', lambda q: [q.blob(V((0.166 - 0.02 * z / h) * math.cos(a), (0.166 - 0.02 * z / h) * math.sin(a), z), (0.012,) * 3, seg=5, rings=3) for i, z in enumerate((0.1, 0.16, 0.22, 0.28)) if z < h - 0.04 for a in (2 * PI * (k + 0.5 * (i % 2)) / 14 for k in range(14)) if abs(math.sin(a) + 1) > 0.25], raw=True)


FRONT = dict(at=(0, -0.172, 0.2), n=-Y)


# ===================================================================== the stage =====================================================================
def the_cow():
    """KOE is Dutch for cow, and a cuckoo says KOEKOEK. So she thought she had a good chance."""
    f = Fine()
    f.px.box(V(-0.36, -2.98, 6.307), V(0.36, -0.9, 7.12), 0).box(V(-0.44, -1.1, AZ + GAP), V(0.44, 0.06, 7.1), 0)
    e = lambda o, r, rot=None: (V(*o), r) if rot is None else (V(*o), r, rot)  # noqa: E731
    tip = Matrix.Rotation(-0.5, 4, 'X').to_quaternion()
    f.look(lambda q: K.blend(q, [e((0, -2.42, 6.86), (0.25, 0.27, 0.26)), e((0, -2.62, 6.72), (0.2, 0.2, 0.18), tip), e((0, -2.05, 6.72), (0.25, 0.36, 0.26)), e((0, -1.6, 6.72), (0.3, 0.4, 0.3)), e((0, -0.55, 6.72), (0.42, 0.55, 0.36)), e((0, -1.1, 6.74), (0.36, 0.5, 0.33))], 0.055))

    def limbs(q):
        for s in (-1, 1):
            q.tube([V(s * 0.22, -1.75, 6.62), V(s * 0.27, -1.98, 6.5), V(s * 0.27, -2.2, 6.42)], [0.12, 0.085, 0.07], seg=9)
            q.tube([V(s * 0.25, -0.28, 6.6), V(s * 0.27, -0.2, 6.3), V(s * 0.27, -0.24, 6.1)], [0.13, 0.08, 0.065], seg=9)
            q.blob(V(s * 0.33, -2.33, 6.93), (0.17, 0.045, 0.075), seg=10, rings=6)
        q.tube([V(0, -0.05, 6.95), V(0.05, 0.1, 6.85), V(0.08, 0.12, 6.5)], [0.035, 0.026, 0.022], seg=6)
    f.look(limbs)
    p = part('cow', 'cow', f)
    PARTS['cow'] = p
    scr(p, V(0, -2.665, 7.0), V(0, -0.72, 0.69), True)
    scr(p, V(0, -0.45, 7.1), Z, False)
    anchor(PARTS['stage'], V(0.18, -2.2, 6.3), Z)
    q = Shape()
    K.blend(q, [(V(0, -2.76, 6.63), (0.215, 0.16, 0.14)), (V(0, -2.72, 6.56), (0.17, 0.13, 0.1))], 0.045)
    deco(p, 'muzzle', q)
    q = Shape()
    for s in (-1, 1):
        q.blob(V(s * 0.085, -2.9, 6.67), (0.03, 0.02, 0.04), seg=8, rings=5)
        q.blob(V(s * 0.145, -2.655, 6.87), (0.036, 0.02, 0.048), seg=9, rings=6)
        q.tube([V(s * 0.09, -2.69, 6.985), V(s * 0.14, -2.665, 6.98), V(s * 0.2, -2.62, 6.93)], [0.011] * 3, seg=5)
    q.blob(V(0, -2.86, 6.535), (0.085, 0.035, 0.035), seg=10, rings=6)
    deco(p, 'black', q)
    q = Shape()
    for s in (-1, 1):
        q.blob(V(s * 0.145, -2.645, 6.87), (0.06, 0.025, 0.07), seg=10, rings=7)
        q.blob(V(s * 0.152, -2.675, 6.888), (0.012, 0.008, 0.014), seg=6, rings=4)
        q.blob(V(s * 0.155, -2.69, 6.888), (0.01, 0.006, 0.012), seg=6, rings=4)
    deco(p, 'white', q)
    q = Shape()                               # brown patches
    for o, r in (((0.17, -2.45, 6.93), (0.125, 0.16, 0.14)), ((-0.2, -1.95, 6.8), (0.13, 0.2, 0.15)), ((0.3, -0.6, 6.85), (0.18, 0.24, 0.18)), ((-0.32, -0.35, 6.75), (0.16, 0.2, 0.2)), ((0.12, -0.2, 6.98), (0.2, 0.18, 0.1))):
        q.blob(V(*o), r, seg=16, rings=10)
    for s in (-1, 1):
        q.blob(V(s * 0.36, -2.345, 6.925), (0.12, 0.035, 0.055), seg=9, rings=6)
        q.cyl(V(s * 0.27, -2.23, 6.35), 0.085, 0.085, seg=12, bev=0.01).cyl(V(s * 0.27, -0.24, 6.05), 0.085, 0.085, seg=12, bev=0.01)
    q.blob(V(0.08, 0.12, 6.42), (0.05, 0.05, 0.09), seg=8, rings=6)
    deco(p, 'patch', q)
    q = Shape()
    for s in (-1, 1):
        q.tube([V(s * 0.14, -2.36, 7.03), V(s * 0.23, -2.38, 7.1), V(s * 0.25, -2.4, 7.21)], [0.042, 0.032, 0.008], seg=8)
    deco(p, 'horn', q)
    q = Shape()                               # the collar with her bell
    K.torus(q, V(0, -2.12, 6.73), 0.27, 0.035, axis=V(0, 1, -0.35), seg=22, ring=6)
    deco(p, 'red', q)
    deco(p, 'gold', Shape().lathe([(0.14, 0.0), (0.135, 0.03), (0.1, 0.13), (0.075, 0.18), (0.02, 0.2)], V(0, -2.42, 6.32), seg=18))
    deco(p, 'orange', K.turned(Shape(), [(0.13, 0), (0.09, 0.12), (0.045, 0.22), (0.01, 0.27)], V(0, -2.86, 6.69), axis=V(0, -1, -0.12), seg=12))      # a cardboard beak
    d = lambda m, fn: deco(p, m, into(Shape(), fn, Matrix.Translation(V(0, -1.98, 6.9))))  # noqa: E731
    feathers(d, 'paper', (0, 0.0, 0.05), 1.0)

    # what she says
    o = V(1.42, -2.55, 7.3)
    fr = facing(o, -Y)
    f = Fine()
    f.px.box(V(-0.56, -0.28, -0.08), V(0.72, 0.28, 0.08), 0, fr)

    def balloon(q):
        N = 28
        P = [fr @ V(0.08 + 0.67 * math.copysign(abs(math.cos(t)) ** 0.6, math.cos(t)), 0.3 * math.copysign(abs(math.sin(t)) ** 0.6, math.sin(t)), -0.06) for t in (2 * PI * i / N for i in range(N))]
        q.prism(P, -Y * 0.12, 0.012)
        q.prism([fr @ V(-0.36, -0.2, -0.045), fr @ V(-0.12, -0.22, -0.045), fr @ V(-0.62, -0.5, -0.045)], -Y * 0.09)
    f.look(balloon)
    p = part('koe_koe', 'white', f)
    for dz in (0.13, -0.13):
        words(p, 'black', 'KOE', o + V(-0.14, -0.06, dz), -Y, 0.2, 0, 0.016, 0.01)
    deco(p, 'case_c', Shape().cyl(V(1.42, -2.45, 6.95), 0.022, 0.5, seg=8).cyl(V(1.42, -2.42, 6.72), 0.03, 0.1, axis=Y, seg=8))
    scr(p, fr @ V(0.5, 0.0, 0.08), -Y, True)


def jury():
    z = PZ + GAP
    ty = -2.19
    p, d = on(None, 'jury_table', 'cloth', V(0.0, ty, z), (1.12, 0.18), 0.42, lambda q: q.box(V(-1.12, -0.18, 0.0), V(1.12, 0.18, 0.42), 0.02), at=(-0.82, -0.18, 0.22), n=-Y, more=(((0.82, -0.18, 0.22), -Y, 0.0),))
    for s in (-1, 1):
        anchor(FLOOR[s], V(s * 0.5, ty, PZ), Z)
    d('cream', lambda q: [q.prism([V(-1.12 + k * 0.1867, -0.186, 0.42), V(-1.12 + (k + 1) * 0.1867, -0.186, 0.42), V(-1.12 + (k + 0.5) * 0.1867, -0.186, 0.31)], V(0, 0.012, 0)) for k in range(12)])
    d('wood', lambda q: q.box(V(-1.16, -0.2, 0.415), V(1.16, 0.19, 0.45), 0.01))
    words(p, 'cream', 'JURY', V(0, ty - 0.182, z + 0.17), -Y, 0.19, 0, 0.012, 0.008)
    for x, s, m in ((-0.62, '4', 'paper'), (0.02, '7', 'yellow'), (0.68, '6', 'paper')):            # their marks, on little boards
        d(m, lambda q: q.box(V(x - 0.13, -0.18, 0.45), V(x + 0.13, -0.15, 0.74), 0.008))  # noqa: B023
        d('wood_b', lambda q: q.box(V(x - 0.05, -0.15, 0.45), V(x + 0.05, -0.06, 0.5), 0.006))  # noqa: B023
        words(p, 'black', s, V(x, ty - 0.182, z + 0.597), -Y, 0.2, 0, 0.01, 0.01)
    d('steel', lambda q: q.lathe([(0.075, 0.45), (0.09, 0.47), (0.07, 0.56), (0.03, 0.6)], V(0.36, -0.02, 0), seg=12).cyl(V(0.36, -0.02, 0.62), 0.014, 0.04, seg=6))
    y = -1.825
    p, d = birdie('judge_owl', 'owl', V(-0.64, y, z), 6, 0.95, FLOOR[-1], base=0.26, nod=-14, eyes='open')
    spool(d, 0.27, 'teal')
    hd(d, 'black', lambda q: [K.torus(q, V(e * 0.06, -0.15, 0.012), 0.05, 0.007, axis=Y, seg=14, ring=4) for e in (-1, 1)] and q.box(V(-0.015, -0.157, 0.01), V(0.015, -0.143, 0.022)))
    p, d = pet('judge_mole', 'mole', V(0.07, y, z), 0, 1.0, FLOOR[1], base=0.26, arms=((-0.18, -0.02, 0.5), (0.13, -0.17, 0.3)), eyes='shades')
    spool(d, 0.27, 'plum')
    d('brass', lambda q: K.turned(q, [(0.012, 0), (0.02, 0.1), (0.05, 0.19), (0.095, 0.24), (0.085, 0.245), (0.03, 0.2)], V(-0.12, 0.0, 0.5), axis=V(-0.75, -0.1, 0.7), seg=14))      # he listens
    d('red', lambda q: q.blob(V(-0.035, -0.115, 0.36), (0.035, 0.02, 0.025), seg=7, rings=5).blob(V(0.035, -0.115, 0.36), (0.035, 0.02, 0.025), seg=7, rings=5))
    p, d = pet('judge_mouse', 'mouse', V(0.68, y, z), -8, 1.0, FLOOR[1], base=0.26, arms=((-0.14, -0.17, 0.28), (0.18, -0.1, 0.42)), nod=-12)
    spool(d, 0.27, 'green')
    d('wood', lambda q: q.cyl(V(0.19, -0.13, 0.42), 0.008, 0.14, axis=V(0.2, -0.3, 1), seg=5))
    d('plum', lambda q: q.tube([V(math.sin(a) * 0.1, 0.01 - math.cos(a) * 0.09, 0.35) for a in K.span(-PI, PI, 12)], [0.03] * 13, seg=6))
    hd(d, 'grey', lambda q: q.blob(V(0, 0.03, 0.085), (0.075, 0.06, 0.045), seg=9, rings=6).blob(V(0, 0.05, 0.14), (0.035,) * 3, seg=8, rings=6))


def without_screw(p):
    for o in list(p.children):
        if o.name.startswith('screw'):
            bpy.data.objects.remove(o, do_unlink=True)
    return p


def dressed(d_, k):
    return lambda m, fn: d_(m, into(Shape(), fn, Matrix.Scale(k, 4)))


def on_the_hand():
    """The stationmaster. He knows how to keep a clock from going on."""
    tip = V(math.sin(-58 * D2R) * 0.74, BY - 0.36, DZ + math.cos(58 * D2R) * 0.74)
    h, k = 0.58, 0.58 / 0.72
    c = tip + V(0.0, -0.17, -0.84 * k)

    def extra(p, k):
        d = lambda m, fn: deco(p, m, into(Shape(), fn, Matrix.Scale(k, 4)))  # noqa: E731
        d('orange', lambda q: q.cyl(V(0, 0, 0.725), 0.1, 0.06, seg=18).blob(V(0, -0.075, 0.7), (0.075, 0.05, 0.012), seg=12, rings=5))
        d('gold', lambda q: q.cyl(V(0, 0, 0.703), 0.102, 0.016, seg=18).blob(V(0, -0.105, 0.42), (0.012,) * 3, seg=6, rings=4).blob(V(0, -0.11, 0.34), (0.012,) * 3, seg=6, rings=4))
        d('grey', lambda q: q.blob(V(0, -0.082, 0.59), (0.05, 0.018, 0.014), seg=8, rings=5))
    p = K.folk(B, 'stationmaster', 'navy', 'navy', c, 0, h, 'grey', 'short', ((-0.06, 0.06, 0.86), (0.06, 0.06, 0.86)), extra)
    without_screw(p)
    scr(p, c + V(0, -0.14, 0.2), -Y, True)
    deco(p, 'navy', Shape().cyl(c + V(0, -0.105, 0.2), 0.105, 0.07, axis=Y, seg=12))


# ===================================================================== the balcony =====================================================================
def balcony_life():
    rail('railing', (-PX + 0.08, PY + 0.09, PZ + GAP), (-1.22, PY + 0.09, PZ + GAP), ((0.25, 0.3, 0), (0.78, 0.3, 0.1)))
    rail('railing', (1.22, PY + 0.09, PZ + GAP), (PX - 0.08, PY + 0.09, PZ + GAP), ((0.22, 0.3, 0), (0.75, 0.3, 0.1)))
    rail('railing', (PX - 0.09, PY + 0.19, PZ + GAP), (PX - 0.09, -0.74, PZ + GAP), ((0.25, 0.3, 0), (0.78, 0.3, 0.1)))
    rail('railing', (PX - 0.09, -0.72, PZ + GAP), (PX - 0.09, WY - 0.03, PZ + GAP), ((0.25, 0.3, 0), (0.78, 0.3, 0.1)))
    rail('railing', (-PX + 0.09, WY - 0.03, PZ + GAP), (-PX + 0.09, -0.86, PZ + GAP), ((0.25, 0.3, 0), (0.78, 0.3, 0.1)))
    z = PZ + GAP
    # the wheel. It ought to be driven by a brook
    c = V(BX + GAP, -0.8, 4.08)
    r = 0.56
    f = Fine()
    f.px.cyl(c + X * 0.2, r, 0.4, axis=X, seg=20)

    def look(q):
        for x in (0.05, 0.37):
            K.hoop(q, [(r - 0.075, -0.025), (r, -0.025), (r, 0.025), (r - 0.075, 0.025)], c + X * x, axis=X, seg=26)
            K.spokes(q, c + X * x, X, r - 0.04, 8, 0.05, 0.03)
        q.cyl(c + X * 0.2, 0.11, 0.42, axis=X, seg=14)
    f.look(look)
    p = part('water_wheel', 'case_c', f)
    q = Shape()
    for j in range(12):
        a = 2 * PI * j / 12
        o = V(0, math.cos(a), math.sin(a))
        K.bar(q, c + X * 0.03 + o * (r - 0.07), c + X * 0.39 + o * (r - 0.07), 0.17, 0.022, side=o + V(0, -o.z, o.y) * 0.5)
    deco(p, 'case_b', q)
    scr(p, c + X * 0.41, X, True)
    anchor(PARTS['side', 1, 0], c - X * GAP, X)
    # so somebody helps
    p, d = pet('beaver', 'bear', V(2.42, 0.1, z), 8, 0.95, FLOOR[1], m='beaver', base=0.52, arms=((-0.1, -0.2, 0.36), (0.12, -0.2, 0.33)), nod=8)
    d('wood_b', lambda q: q.cyl(V(0, 0, 0.26), 0.17, 0.52, seg=16, bev=0.012), raw=True)
    d('iron', lambda q: [K.torus(q, V(0, 0, zz), 0.172, 0.012, seg=18, ring=4) for zz in (0.08, 0.44)], raw=True)
    d('dark', lambda q: q.blob(V(0, 0.2, 0.03), (0.09, 0.15, 0.022), seg=12, rings=5))
    hd(d, 'white', lambda q: q.box(V(-0.022, -0.128, -0.085), V(0.022, -0.113, -0.045), 0.003))
    d('red', lambda q: q.lathe([(0.075, 0.27), (0.075, 0.42), (0.065, 0.42), (0.065, 0.29)], V(0, -0.27, 0), seg=14).tube([V(0, -0.33, 0.3), V(0, -0.44, 0.38), V(0, -0.5, 0.4)], [0.02, 0.014, 0.012], seg=6).cyl(V(0, -0.51, 0.4), 0.03, 0.02, axis=V(0, -1, 0.3), seg=10))
    d('blue', lambda q: [q.tube([V(e * 0.02, -0.52, 0.4), V(e * 0.03, -0.57, 0.33), V(e * 0.035, -0.6, 0.14)], [0.007] * 3, seg=4) for e in (-1, 0, 1)])
    d('yellow', lambda q: q.cyl(V(0, 0.0, 0.565), 0.13, 0.012, seg=16).cyl(V(0, 0.0, 0.6), 0.075, 0.08, r2=0.06, seg=14))
    # the stage manager, at the top of the ladder
    p, d = pet('stage_manager', 'raccoon', V(-2.42, -1.5, z), -62, 1.05, FLOOR[-1], arms=((-0.13, -0.18, 0.3), (0.2, -0.12, 0.42)))
    d('wood', lambda q: q.box(V(-0.2, -0.24, 0.22), V(-0.02, -0.222, 0.42), 0.004))
    d('paper', lambda q: q.box(V(-0.188, -0.247, 0.232), V(-0.032, -0.239, 0.4)))
    d('black', lambda q: [q.box(V(-0.17, -0.25, 0.37 - i * 0.03), V(-0.06, -0.246, 0.377 - i * 0.03)) for i in range(4)])
    hd(d, 'black', lambda q: K.torus(q, V(0, 0, 0.0), 0.115, 0.013, axis=Y, seg=16, ring=5, a0=0, a1=180).cyl(V(0.112, 0, 0.0), 0.04, 0.03, axis=X, seg=10).cyl(V(-0.112, 0, 0.0), 0.04, 0.03, axis=X, seg=10).tube([V(0.115, -0.02, -0.02), V(0.09, -0.11, -0.05), V(0.05, -0.14, -0.05)], [0.007] * 3, seg=4))
    d('yellow', lambda q: q.box(V(-0.1, -0.13, 0.2), V(0.1, 0.12, 0.33), 0.02))
    # the door of the dressing room
    o = V(-BX - GAP, 0.17, z + 0.55)
    p, d = plaque(PARTS['side', -1, 1], 'dressing_room', 'shutter', o + Z * 0.02, -X, 0.62, 1.08, 0.15, lambda q: q.box(V(-0.31, -0.54, 0), V(0.31, 0.54, 0.09), 0.01).box(V(-0.31, -0.54, 0.05), V(-0.21, 0.54, 0.15), 0.01).box(V(0.21, -0.54, 0.05), V(0.31, 0.54, 0.15), 0.01).box(V(-0.31, 0.44, 0.05), V(0.31, 0.54, 0.15), 0.01), ((0.12, -0.22),), (0, 0))
    q = Shape()
    R.star(q, d.fr @ V(0, 0.22, 0.094), Y * -1, -X, 0.13)
    decal(deco(p, 'gold', q))
    d('gold', lambda q: q.blob(V(-0.15, -0.05, 0.12), (0.03, 0.03, 0.03), seg=8, rings=6))
    words(p, 'white', 'STER', d.fr @ V(0, 0.02, 0.09), -X, 0.09)
    # a basket for flowers, and a pot of coffee for the third day of auditions
    p, d = on(FLOOR[-1], 'coffee', 'shelf', V(-2.42, 0.45, z), (0.24, 0.2), 0.36, lambda q: q.box(V(-0.24, -0.2, 0.3), V(0.24, 0.2, 0.36), 0.01).box(V(-0.2, -0.16, 0), V(-0.15, 0.16, 0.31), 0.006).box(V(0.15, -0.16, 0), V(0.2, 0.16, 0.31), 0.006))
    d('blue', lambda q: q.lathe([(0.075, 0.36), (0.085, 0.4), (0.06, 0.55), (0.045, 0.6), (0.02, 0.63)], V(-0.13, 0.1, 0), seg=14).tube([V(-0.1, 0.05, 0.46), V(-0.04, 0.0, 0.52), V(-0.02, -0.02, 0.57)], [0.018, 0.013, 0.01], seg=6))
    d('white', lambda q: [q.lathe([(0.025, 0.36), (0.045, 0.43), (0.035, 0.43), (0.0, 0.385)], V(x, y, 0), seg=10) for x, y in ((0.13, 0.11), (0.17, -0.1), (-0.15, -0.12))])


# ===================================================================== the queue =====================================================================
def queue():
    z = SZ + GAP
    h_ = lambda x: R.host_at({(a, b, -9, 9): p for (a, b), p in SHELF.items()}, x, 0)  # noqa: E731
    yq = -1.42
    # the desk where you sign in, with an arrow to the ladder
    x = -2.62
    p, d = pet('clerk', 'hedgehog', V(x, -1.02, z), 0, 1.0, h_(x), arms=((-0.16, -0.17, 0.4), (0.15, -0.17, 0.4)), base=0.12)
    d('wood_b', lambda q: q.cyl(V(0, 0, 0.06), 0.16, 0.12, seg=14), raw=True)
    hd(d, 'black', lambda q: [K.torus(q, V(e * 0.045, -0.105, 0.022), 0.034, 0.006, axis=Y, seg=12, ring=4) for e in (-1, 1)])
    p, d = on(h_(x), 'desk', 'wood', V(x, yq, z), (0.42, 0.17), 0.42, lambda q: q.box(V(-0.42, -0.17, 0.0), V(0.42, 0.17, 0.42), 0.02), at=(-0.33, -0.17, 0.2), n=-Y)
    d('wood_b', lambda q: q.box(V(-0.45, -0.19, 0.41), V(0.45, 0.19, 0.45), 0.01))
    d('paper', lambda q: q.box(V(-0.12, -0.12, 0.45), V(0.12, 0.08, 0.46), 0).box(V(0.2, -0.1, 0.45), V(0.38, 0.06, 0.52), 0.004))
    d('red', lambda q: q.cyl(V(-0.3, 0.0, 0.48), 0.055, 0.06, seg=12))
    num(p, V(x, yq, z), 0, 'AUDITIE', (0.14, -0.17, 0.21), 0.095, 'trim')
    p, d = on(h_(-4.0), 'arrow', 'yellow', V(-4.1, -1.35, z), (0.17, 0.165), 0.3, lambda q: q.box(V(-0.17, -0.165, 0), V(0.17, 0.165, 0.09), 0.015).box(V(-0.02, -0.03, 0.05), V(0.02, 0.01, 0.62), 0.004).prism([V(-0.06, -0.05, 0.5), V(0.06, -0.05, 0.5), V(0.06, -0.05, 0.72), V(0.15, -0.05, 0.72), V(0, -0.05, 0.92), V(-0.15, -0.05, 0.72), V(-0.06, -0.05, 0.72)], V(0, 0.035, 0)), at=(0, 0, 0.92))
    # who is next: from the ladder to the end of the queue
    x = -1.62
    c = V(x, yq, z)
    p, d = birdie('hen_in_hat', 'hen', c, 14, 1.12, h_(x - 0.2), base=0.36, wings=((-0.21, -0.04, 0.4), (0.21, -0.04, 0.4)), nod=-14, **FRONT)
    spool(d, 0.36, 'teal')
    hd(d, 'cream', lambda q: q.cyl(V(0, 0.01, 0.085), 0.17, 0.025, seg=20).cyl(V(0, 0.01, 0.11), 0.09, 0.06, seg=14))
    hd(d, 'red', lambda q: [q.blob(V(math.cos(a) * r, 0.01 + math.sin(a) * r, 0.135 + (0.05 if not r else 0)), (0.052,) * 3, seg=9, rings=7) for r, a in [(0.0, 0)] + [(0.105, PI * j / 3) for j in range(6)]])
    d('black', lambda q: q.blob(V(0, -0.02, 0.24), (0.135, 0.15, 0.09), seg=12, rings=8))
    x = -0.78
    c = V(x, yq - 0.06, z)
    p, d = pet('singing_pig', 'pig', c, 0, 1.08, h_(x), base=0.3, arms=((-0.17, -0.18, 0.33), (0.17, -0.18, 0.33)), nod=-22, eyes='shut', **FRONT)
    brick_(d, 0.31, 'cream', w=0.24)
    d('pink', lambda q: q.box(V(-0.245, -0.13, 0.02), V(0.245, 0.17, 0.1), 0.01), raw=True)
    d('paper', lambda q: q.prism([V(-0.17, -0.2, 0.26), V(0, -0.23, 0.24), V(0, -0.23, 0.42), V(-0.17, -0.2, 0.44)], V(0, 0.012, 0)).prism([V(0.17, -0.2, 0.26), V(0, -0.23, 0.24), V(0, -0.23, 0.42), V(0.17, -0.2, 0.44)], V(0, 0.012, 0)))
    hd(d, 'black', lambda q: q.blob(V(0, -0.098, -0.07), (0.036, 0.02, 0.03), seg=9, rings=6))
    d('red', lambda q: q.tube([V(math.sin(a) * 0.095, -math.cos(a) * 0.085, 0.36) for a in K.span(-PI, PI, 12)], [0.028] * 13, seg=6))
    x = 0.62
    c = V(x, yq + 0.02, z)
    p, d = pet('cat_in_disguise', 'cat', c, -10, 1.12, h_(x), base=0.32, arms=((-0.2, 0.0, 0.3), (0.2, 0.0, 0.3)), **FRONT)
    matchbox(d, 0.33, 'red')
    feathers(d, 'blue', (0, -0.0, 0.33), 1.1)
    paper_beak(d)
    hd(d, 'blue', lambda q: [q.prism([V(-0.02, 0.0, 0.09), V(0.02, 0.0, 0.09), V(0.03 + t * 0.4, 0.02, 0.2), V(t * 0.8, 0.02, 0.26), V(-0.03 + t * 0.4, 0.02, 0.2)], V(0, 0.01, 0)) for t in (-0.12, 0.0, 0.12)])
    x = -0.05                                 # the alarm clock: a professional
    c = V(x, yq + 0.08, z)
    p, d = on(h_(x), 'alarm_clock', 'teal', c, (0.19, 0.17), 0.62, lambda q: K.turned(q, [(0.19, -0.1), (0.22, -0.07), (0.22, 0.07), (0.19, 0.1)], V(0, 0.0, 0.33), axis=Y, seg=24), at=(0, -0.17, 0.33), n=-Y)
    d('white', lambda q: q.cyl(V(0, -0.095, 0.33), 0.18, 0.025, axis=Y, seg=24))
    d('gold', lambda q: [q.blob(V(e * 0.13, 0, 0.58), (0.085, 0.085, 0.06), seg=12, rings=7) for e in (-1, 1)] and [q.tube([V(e * 0.1, 0, 0.16), V(e * 0.14, 0, 0.0)], [0.022, 0.028], seg=7) for e in (-1, 1)])
    d('black', lambda q: q.cyl(V(0, 0, 0.62), 0.03, 0.06, seg=8).cyl(V(0, 0, 0.56), 0.01, 0.1, seg=5) and [q.box(V(math.sin(a) * 0.15 - 0.008, -0.112, 0.33 + math.cos(a) * 0.15 - 0.008), V(math.sin(a) * 0.15 + 0.008, -0.104, 0.33 + math.cos(a) * 0.15 + 0.008)) for a in (PI * j / 6 for j in range(12))])
    feathers(d, 'yellow', (0, 0.1, 0.42), 1.0)
    x = 1.95                                  # the rubber duck, on wheels. Pull the string and it says something
    c = V(x, yq, z)
    p, d = on(h_(x), 'duck_on_wheels', 'red', c, (0.24, 0.17), 0.62, lambda q: q.box(V(-0.26, -0.165, 0.09), V(0.26, 0.165, 0.29), 0.03), -0, at=(0, -0.17, 0.19), n=-Y)
    d('yellow', lambda q: [q.cyl(V(a, b, 0.085), 0.085, 0.05, axis=Y, seg=16) for a in (-0.18, 0.18) for b in (-0.17, 0.17)])
    d('black', lambda q: [q.cyl(V(a, b, 0.085), 0.02, 0.07, axis=Y, seg=8) for a in (-0.18, 0.18) for b in (-0.17, 0.17)])
    K.duck(d, 1.15, (0, 0.0, 0.27), 'duck', -38)
    x = 2.78
    c = V(x, yq - 0.02, z)
    p, d = pet('frog_with_trumpet', 'frog', c, -26, 1.1, h_(x), base=0.3, arms=((-0.05, -0.2, 0.42), (0.06, -0.22, 0.42)), **FRONT)
    thimble(d, 0.31)
    hd(d, 'brass', lambda q: q.cyl(V(0, -0.22, -0.02), 0.013, 0.26, axis=Y, seg=7) and K.turned(q, [(0.013, 0), (0.025, 0.05), (0.075, 0.12), (0.066, 0.12), (0.015, 0.05)], V(0, -0.34, -0.02), axis=-Y, seg=14) and q.tube([V(0, -0.2, -0.02), V(0, -0.21, -0.07), V(0, -0.29, -0.07), V(0, -0.3, -0.02)], [0.011] * 4, seg=5))
    hd(d, 'navy', lambda q: q.cyl(V(0.0, 0.02, 0.115), 0.09, 0.05, seg=14).cyl(V(0, 0.02, 0.09), 0.105, 0.015, seg=16))
    x = 3.72                                  # who left home last year
    c = V(x, yq + 0.02, z)
    p, d = on(h_(x), 'snail', 'snail', c, (0.2, 0.26), 0.36, lambda q: q.blob(V(0, 0.1, 0.04), (0.07, 0.1, 0.035), seg=10, rings=6), 36, at=(0, 0.06, 0.44))
    K.snail(d, 1.15, (0, 0, 0))
    d('red', lambda q: q.box(V(-0.07, 0.2, 0.0), V(0.07, 0.27, 0.13), 0.012))
    d('yellow', lambda q: q.cyl(V(0.0, 0.05, 0.43), 0.055, 0.02, seg=12))
    # the ladder, and who is on it
    a, b = V(-3.86, -1.42, z), V(-2.93, -1.42, PZ + 0.42)
    ax = (b - a).normalized()
    up = V(-ax.z, 0, ax.x)
    fr = K.frame(a, ax, Y, up)
    L = (b - a).length
    f = Fine()
    f.px.box(V(0.1, -0.19, -0.06), V(L, 0.19, 0.06), 0, fr)
    f.look(lambda q: [q.box(V(0, s * 0.165 - 0.028, -0.05), V(L, s * 0.165 + 0.028, 0.05), 0.012, fr) for s in (-1, 1)] and [q.cyl(fr @ V(t, 0, 0), 0.026, 0.33, axis=Y, seg=8) for t in K.span(0.22, L - 0.2, 10)])
    p = part('ladder', 'wood', f)
    for t in (0.62, 2.05):
        scr(p, fr @ V(t, -0.19, 0), -Y, True)
        deco(p, 'wood', Shape().box(V(t - 0.12, -0.195, -0.1), V(t + 0.12, -0.15, 0.1), 0.012, fr))
    c = fr @ V(1.32, 0, 0.1)
    p, d = pet('climber', 'mouse', c + V(-0.1, 0, -0.14), 90, 0.92, None, arms=((-0.12, -0.17, 0.42), (0.12, -0.2, 0.5)), nod=-16, at=(0, 0.17, 0.3), n=Y)
    d('red', lambda q: q.box(V(-0.12, 0.1, 0.14), V(0.12, 0.185, 0.4), 0.03))


# ===================================================================== on the shelf and on the wall =====================================================================
def shelf_things():
    z = SZ + GAP
    h_ = lambda x: R.host_at({(a, b, -9, 9): p for (a, b), p in SHELF.items()}, x, 0)  # noqa: E731
    # a Black Forest gateau, with a mouse at work
    c = V(3.2, 0.1, z)
    p, d = on(h_(3.2), 'cake_stand', 'white', c, (0.62, 0.62), 0.16, lambda q: q.lathe([(0.3, 0), (0.24, 0.03), (0.08, 0.06), (0.1, 0.1), (0.62, 0.13), (0.64, 0.17), (0.6, 0.155), (0.0, 0.14)], seg=34), at=(-0.055, -0.43, 0.16))
    c = V(3.2, 0.1, z + 0.16 + GAP)
    f = Fine()
    a0, a1 = -70 * D2R, 235 * D2R
    N = 26
    at = lambda r, t, zz: c + V(r * math.cos(t), r * math.sin(t), zz)  # noqa: E731
    f.px.prism([at(0.03, (a0 + a1) / 2, 0)] + [at(0.52, a0 + (a1 - a0) * k / 14, 0) for k in range(15)], Z * 0.58)
    f.look(lambda q: q.prism([at(0.0, 0, 0)] + [at(0.52, a0 + (a1 - a0) * k / N, 0) for k in range(N + 1)], Z * 0.56))
    p = part('gateau', 'white', f)
    q = Shape()
    for zz in (0.06, 0.25, 0.44):
        for t in (a0, a1):
            e = V(math.cos(t), math.sin(t), 0)
            nn = V(e.y, -e.x, 0) * (1 if t == a0 else -1)
            R.quad(q, [c + e * u + Z * (zz + w) + nn * 0.004 for u, w in ((0.01, -0.045), (0.5, -0.045), (0.5, 0.045), (0.01, 0.045))], nn)
    decal(deco(p, 'trim', q))
    q, ch, cr = Shape(), Shape(), Shape()
    r = random.Random(3)
    for _ in range(56):
        t, rr = r.uniform(a0 + 0.05, a1 - 0.05), r.uniform(0.02, 0.3)
        o = at(rr, t, 0.565)
        K.bar(q, o - V(0.03, 0, 0), o + V(0.03, r.uniform(-0.03, 0.03), 0.008), 0.018, 0.012)
    for _ in range(44):
        t = r.uniform(a0 + 0.03, a1 - 0.03)
        o = at(0.525, t, r.uniform(0.03, 0.4))
        K.bar(q, o, o + V(0.02 * math.sin(t), -0.02 * math.cos(t), 0.05), 0.02, 0.012)
    for k in range(9):
        t = a0 + (a1 - a0) * (k + 0.5) / 9
        cr.lathe([(0.075, 0.55), (0.06, 0.6), (0.03, 0.65), (0.004, 0.67)], c + V(0.41 * math.cos(t), 0.41 * math.sin(t), 0), seg=10)
        ch.blob(at(0.41, t, 0.69), (0.05, 0.05, 0.048), seg=9, rings=7)
    deco(p, 'trim', q)
    deco(p, 'white', cr)
    deco(p, 'red', ch)
    scr(p, c + V(-0.12, 0.08, 0.58), Z, True)
    anchor(part_of('cake_stand'), c + V(0.1, 0.25, -GAP), Z)
    # its cherry is missing: here it is
    p, d = pet('cherry_thief', 'mouse', V(4.02, -0.58, z), -30, 0.9, h_(4), arms=((-0.12, -0.15, 0.3), (0.12, -0.15, 0.3)))
    d('red', lambda q: q.blob(V(0, -0.2, 0.31), (0.1, 0.1, 0.095), seg=14, rings=10))
    d('green', lambda q: q.tube([V(0, -0.2, 0.4), V(0.03, -0.2, 0.5), V(0.08, -0.18, 0.56)], [0.008, 0.007, 0.007], seg=5))
    # books, with a beer mug for a book-end, and glasses
    c = V(-3.72, 0.42, z)
    p, d = on(h_(-3.7), 'books', 'plum', c, (0.36, 0.3), 0.96, lambda q: q.box(V(-0.36, -0.28, 0), V(-0.17, 0.3, 0.92), 0.02))
    for x0, x1, m, h in ((-0.165, -0.02, 'green', 0.84), (-0.015, 0.17, 'cloth', 0.98), (0.175, 0.36, 'blue', 0.88)):
        d(m, lambda q: q.box(V(x0, -0.28, 0), V(x1, 0.3, h), 0.02))  # noqa: B023
        d('paper', lambda q: q.box(V(x0 + 0.02, -0.26, 0.02), V(x1 - 0.02, 0.28, h + 0.006), 0))  # noqa: B023
    d('gold', lambda q: [q.box(V(x - w, -0.288, zz), V(x + w, -0.278, zz + 0.02), 0) for x, w in ((-0.265, 0.07), (0.077, 0.07), (0.267, 0.07)) for zz in (0.12, 0.17, 0.72, 0.77)])
    c = V(-2.75, 0.36, z)
    p, d = on(h_(-2.75), 'beer_mug', 'cream', c, (0.3, 0.3), 0.8, lambda q: q.lathe([(0.27, 0), (0.29, 0.04), (0.265, 0.1), (0.255, 0.7), (0.27, 0.76), (0.24, 0.76), (0.0, 0.72)], seg=26))
    d('blue', lambda q: [K.torus(q, V(0, 0, zz), 0.262, 0.016, seg=26, ring=5) for zz in (0.13, 0.64)] and K.heart(q, facing(V(0, -0.262, 0.4), -Y), 0.12, 0.014))
    d('steel', lambda q: q.lathe([(0.28, 0.76), (0.28, 0.79), (0.12, 0.84), (0.03, 0.87), (0.02, 0.91), (0.0, 0.92)], seg=24))
    d('cream', lambda q: rope(q, K.flowing([V(0.25, 0, 0.62), V(0.42, 0, 0.6), V(0.44, 0, 0.35), V(0.26, 0, 0.18)], 0.035, 4)[0], 0.035, 7))
    # the screwdriver somebody forgot, as big as a tree
    c = V(1.95, -0.42, z)
    p, d = on(h_(1.95), 'big_driver', 'yellow', c, (0.62, 0.165), 0.34, lambda q: K.turned(q, [(0.05, -0.62), (0.13, -0.6), (0.15, -0.5), (0.15, -0.1), (0.11, -0.02), (0.13, 0.05), (0.06, 0.08)], V(0, 0, 0.155), axis=X, seg=16) , 8, at=(-0.3, 0, 0.31))
    d('steel', lambda q: q.cyl(V(0.36, 0, 0.155), 0.045, 0.62, axis=X, seg=12).prism([V(0.66, -0.045, 0.11), V(0.66, 0.045, 0.11), V(0.66, 0.045, 0.2), V(0.66, -0.045, 0.2)], X * 0.05).box(V(0.7, -0.07, 0.14), V(0.82, 0.07, 0.17), 0.004))
    d('black', lambda q: [q.box(V(-0.5, 0.147 * math.cos(a) - 0.012, 0.155 + 0.147 * math.sin(a) - 0.012), V(-0.12, 0.147 * math.cos(a) + 0.012, 0.155 + 0.147 * math.sin(a) + 0.012)) for a in (PI * j / 5 for j in range(10))])
    # the pendulum, with a passenger
    f = Fine()
    c = V(0.05, -0.72, 1.8)
    f.px.cyl(c, 0.42, 0.18, axis=Y, seg=16)
    f.look(lambda q: K.turned(q, [(0.02, -0.05), (0.4, -0.03), (0.42, 0.0), (0.4, 0.03), (0.02, 0.05)], c, axis=Y, seg=28))
    p = part('pendulum', 'case_c', f)
    deco(p, 'case_b', Shape().box(V(0.02, c.y - 0.02, c.z + 0.1), V(0.08, c.y + 0.02, PZ - 0.2), 0))
    q = Shape()
    for k in range(6):
        a = 2 * PI * k / 6
        leaf_(q, c + V(math.sin(a) * 0.24, -0.04, math.cos(a) * 0.24), -Y, V(math.sin(a), 0, math.cos(a)), 0.16, 0.06)
    deco(p, 'carved', q)
    scr(p, c + V(0, -0.09, 0), -Y, True)
    deco(p, 'gold', Shape().cyl(c + V(0, -0.055, 0), 0.13, 0.07, axis=Y, seg=16))
    p, d = pet('swinger', 'mouse', V(0.05, -0.74, c.z + 0.43), 0, 0.95, None, arms=((-0.04, -0.05, 0.62), (0.18, -0.14, 0.52)), nod=-10, at=(0, -0.165, 0.22), n=-Y)
    d('yellow', lambda q: q.tube([V(math.sin(a) * 0.095, -math.cos(a) * 0.085, 0.37) for a in K.span(-PI, PI, 12)], [0.024] * 13, seg=6))
    d('white', lambda q: q.cyl(V(0, -0.115, 0.22), 0.1, 0.09, axis=Y, seg=14))


def part_of(name):
    return bpy.data.objects[name]


def hedgehog_cone():
    """The third pine cone is a hedgehog. It wanted a quiet place for the winter."""
    p = PARTS['cone', 0]
    x, y, z0 = -1.2, -0.72, 1.62
    q = Shape()
    r = random.Random(9)
    prof = K.Curve([(0.0, 0.08), (0.12, 0.23), (0.4, 0.34), (0.7, 0.24), (0.92, 0.09), (1.0, 0.05)])
    for _ in range(240):
        a, t = r.uniform(0, 2 * PI), r.uniform(0.03, 0.97)
        if abs(t - 0.4) < 0.2 and abs(math.atan2(math.sin(a + PI / 2), math.cos(a + PI / 2))) < 0.62:
            continue
        rr = prof(t)[0]
        o = V(x + rr * math.cos(a), y + rr * math.sin(a), z0 + t * 1.08)
        q.cyl(o, 0.017, 0.13, axis=V(math.cos(a), math.sin(a), -0.75 if t < 0.8 else -0.2), r2=0.001, seg=4, smooth=False)
    deco(p, 'spine', q)
    deco(p, 'hedgehog', K.blend(Shape(), [(V(x, y - 0.24, z0 + 0.43), (0.19, 0.12, 0.2)), (V(x, y - 0.37, z0 + 0.4), (0.06, 0.09, 0.055))], 0.035))
    deco(p, 'black', Shape().blob(V(x, y - 0.465, z0 + 0.41), (0.025, 0.02, 0.022), seg=8, rings=5).tube([V(x - 0.11, y - 0.335, z0 + 0.5), V(x - 0.08, y - 0.35, z0 + 0.48), V(x - 0.05, y - 0.35, z0 + 0.495)], [0.007] * 3, seg=4).tube([V(x + 0.11, y - 0.335, z0 + 0.5), V(x + 0.08, y - 0.35, z0 + 0.48), V(x + 0.05, y - 0.35, z0 + 0.495)], [0.007] * 3, seg=4))
    deco(p, 'pink', Shape().blob(V(x - 0.08, y - 0.33, z0 + 0.24), (0.035, 0.03, 0.05), seg=7, rings=5).blob(V(x + 0.08, y - 0.33, z0 + 0.24), (0.035, 0.03, 0.05), seg=7, rings=5))
    scr(p, V(x, y, z0), -Z, True)
    scr(p, V(x + 0.24, y - 0.24, z0 + 0.78), V(0.6, -0.75, 0.25), False, 0.0)


def on_the_wall():
    # the advertisement
    c = V(3.68, WY, 4.72)
    p, d = plaque(R.host_at(WALL, 3.68, 4.72), 'advertisement', 'paper', c, -Y, 0.98, 1.36, 0.15, lambda q: q.box(V(-0.49, -0.68, 0), V(0.49, 0.68, 0.14), 0.012), ((0.0, -0.52),), (0, 0.1))
    d('cloth', lambda q: K.looped(q, [[V(a * 0.44, b * 0.63, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (0.137, 0.148)] + [[V(a * 0.415, b * 0.605, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (0.148, 0.137)]))
    words(p, 'cloth', 'KOEKOEK', d.fr @ V(0, 0.44, 0.14), -Y, 0.125, 0, 0.012, 0.006)
    words(p, 'black', 'GEVRAAGD', d.fr @ V(0, 0.27, 0.14), -Y, 0.1, 0, 0.012, 0.004)
    d('black', lambda q: q.prism([V(x, y, 0.138) for x, y in ((-0.2, -0.16), (-0.05, -0.2), (0.08, -0.14), (0.16, 0.0), (0.27, 0.0), (0.17, 0.08), (0.08, 0.13), (-0.01, 0.07), (-0.08, 0.0), (-0.28, -0.12), (-0.34, -0.22))], V(0, 0, 0.012)))
    words(p, 'black', 'VRAGEN IN DE KLOK', d.fr @ V(0, -0.32, 0.14), -Y, 0.052, 0, 0.01, 0.002)
    d('red', lambda q: [q.blob(V(a * 0.42, 0.61, 0.15), (0.035, 0.035, 0.025), seg=9, rings=5) for a in (-1, 1)])
    # his postcards
    c = V(3.55, WY, 2.4)
    p, d = plaque(R.host_at(WALL, 3.55, 2.4), 'postcards', 'wood', c, -Y, 1.24, 1.0, 0.15, lambda q: q.box(V(-0.62, -0.5, 0), V(0.62, 0.5, 0.1), 0.012).box(V(-0.62, -0.5, 0.05), V(0.62, -0.43, 0.15), 0.01).box(V(-0.62, 0.43, 0.05), V(0.62, 0.5, 0.15), 0.01).box(V(-0.62, -0.5, 0.05), V(-0.55, 0.5, 0.15), 0.01).box(V(0.55, -0.5, 0.05), V(0.62, 0.5, 0.15), 0.01), ((0.44, 0.3),), (0, 0))
    for i, (x, y, t, m) in enumerate(((-0.26, 0.18, 7, 'orange'), (0.2, -0.1, -8, 'sand'), (-0.28, -0.22, -4, 'teal'))):
        g = Matrix.Translation(V(x, y, 0.1 + 0.006 * i)) @ Matrix.Rotation(t * D2R, 4, 'Z')
        d('paper', lambda q: into(q, lambda s: s.box(V(-0.22, -0.15, 0), V(0.22, 0.15, 0.014)), g))  # noqa: B023
        d(m, lambda q: into(q, lambda s: s.box(V(-0.2, -0.13, 0.01), V(0.2, 0.13, 0.018)), g))  # noqa: B023
        d('yellow', lambda q: into(q, lambda s: s.cyl(V(0.12, 0.07, 0.018), 0.035, 0.008, seg=12), g))  # noqa: B023
        d('trim', lambda q: into(q, lambda s: s.tube([V(-0.1, -0.13, 0.02), V(-0.08, 0.0, 0.02), V(-0.05, 0.07, 0.02)], [0.009] * 3, seg=4), g))  # noqa: B023
        d('green', lambda q: into(q, lambda s: [s.tube([V(-0.05, 0.07, 0.022), V(-0.05 + 0.06 * math.cos(a), 0.085 + 0.04 * math.sin(a), 0.022), V(-0.05 + 0.1 * math.cos(a), 0.05 + 0.05 * math.sin(a), 0.022)], [0.008, 0.012, 0.003], seg=4) for a in (0.2, 1.1, 2.1, 3.0)], g))  # noqa: B023
        d('red', lambda q: into(q, lambda s: s.blob(V(0, 0.13, 0.02), (0.02, 0.02, 0.016), seg=7, rings=4), g))  # noqa: B023
    words(p, 'trim', 'AFRIKA', d.fr @ V(0.2, -0.36, 0.102), -Y, 0.085, 0, 0.01, 0.004)
    # employee of the century, three times running
    for k, (x, z, yr) in enumerate(((-3.95, 5.25, '1777'), (-3.45, 4.45, '1877'), (-3.95, 3.72, '1977'))):
        c = V(x, WY, z)
        p, d = plaque(R.host_at(WALL, x, z), 'portrait', 'gold', c, -Y, 0.56, 0.68, 0.15, lambda q: boxes(q, (-0.28, -0.22, -0.34, 0.34, 0, 0.14), (0.22, 0.28, -0.34, 0.34, 0, 0.14), (-0.27, 0.27, 0.28, 0.34, 0, 0.14), (-0.27, 0.27, -0.34, -0.17, 0, 0.14), bev=0.015), ((0.0, -0.255),), (0, 0.05))
        d('cream', lambda q: q.box(V(-0.23, -0.2, 0), V(0.23, 0.29, 0.075), 0))
        d('cuckoo', lambda q: q.blob(V(0, -0.1, 0.085), (0.12, 0.1, 0.03), seg=12, rings=7).blob(V(0, 0.045, 0.1), (0.075, 0.075, 0.045), seg=12, rings=8))
        d('beak', lambda q: q.cyl(V(0, 0.02, 0.16), 0.022, 0.05, axis=V(0, -0.3, 1), r2=0.003, seg=6))
        d('black', lambda q: [q.blob(V(e * 0.035, 0.06, 0.14), (0.01, 0.012, 0.008), seg=6, rings=4) for e in (-1, 1)])
        if k == 0:
            d('white', lambda q: q.blob(V(0, 0.1, 0.09), (0.09, 0.05, 0.04), seg=10, rings=6).blob(V(-0.08, 0.02, 0.08), (0.03, 0.05, 0.03), seg=8, rings=6).blob(V(0.08, 0.02, 0.08), (0.03, 0.05, 0.03), seg=8, rings=6))
        elif k == 1:
            d('black', lambda q: q.box(V(-0.065, 0.1, 0.07), V(0.065, 0.2, 0.12), 0).box(V(-0.1, 0.09, 0.07), V(0.1, 0.108, 0.13), 0))
        else:
            d('trim', lambda q: q.blob(V(0, 0.08, 0.085), (0.12, 0.095, 0.05), seg=12, rings=8))
        d('trim', lambda q: q.box(V(-0.17, 0.27, 0.1), V(0.17, 0.35, 0.148), 0.006))
        words(p, 'white', yr, d.fr @ V(0, 0.31, 0.148), -Y, 0.062, 0, 0.008, 0.002)


def on_top():
    """The audience on the wall: free seats. And somebody who has had their turn."""
    z = WZ1 + 0.16 + GAP
    for x, t, m in ((-3.95, 28, None), (-3.32, 12, None)):
        p, d = birdie('pigeon', 'pigeon', V(x, 1.35, z), t, 1.05, None, base=0.0)
        if x < -3.7:
            d('red', lambda q: q.lathe([(0.06, 0.1), (0.085, 0.24), (0.075, 0.24), (0.05, 0.12)], V(0.02, -0.21, 0), seg=10))
            d('cream', lambda q: [q.blob(V(0.02 + 0.045 * math.cos(a), -0.21 + 0.045 * math.sin(a), 0.25), (0.03,) * 3, seg=6, rings=4) for a in (0, 1.3, 2.5, 3.8, 5)])
        else:
            hd(d, 'black', lambda q: [q.cyl(V(e * 0.035, -0.1, 0.012), 0.026, 0.05, axis=Y, seg=9) for e in (-1, 1)] and q.cyl(V(0.09, -0.08, -0.05), 0.006, 0.12, seg=5))
        d('teal', lambda q: q.tube([V(math.sin(a) * 0.085, -0.06 - math.cos(a) * 0.085, 0.36) for a in K.span(-PI, PI, 10)], [0.018] * 11, seg=5))
    p, d = birdie('rooster', 'hen', V(3.75, 1.4, z), -18, 1.25, None, m='patch', nod=-30, wings=((-0.24, -0.08, 0.42), (0.24, -0.08, 0.42)))
    hd(d, 'comb', lambda q: [q.blob(V(0, y, zz), (0.018, 0.035, 0.05), seg=7, rings=5) for y, zz in ((-0.05, 0.1), (0.0, 0.12), (0.05, 0.1))])
    for m, k in (('green', 0), ('teal', 1), ('navy', 2)):
        d(m, lambda q: q.tube(*K.flowing([V(0.03 * (k - 1), 0.16, 0.3), V(0.05 * (k - 1), 0.3, 0.5 + 0.05 * k), V(0.06 * (k - 1), 0.44, 0.42 + 0.06 * k), V(0.06 * (k - 1), 0.47, 0.25 + 0.06 * k)], [0.035, 0.04, 0.032, 0.008], 3), seg=6))  # noqa: B023
    p, d = on(PARTS['cap', 1], 'too_early', 'paper', V(3.05, 1.35, z), (0.3, 0.17), 0.52, lambda q: q.box(V(-0.36, -0.1, 0.16), V(0.36, -0.07, 0.52), 0.008), at=(0.0, 0.03, 0.46))
    d('wood', lambda q: q.box(V(-0.17, -0.165, 0), V(0.17, 0.165, 0.05), 0.012).cyl(V(0, -0.04, 0.2), 0.025, 0.4, seg=8).box(V(-0.13, -0.07, 0.35), V(0.13, 0.14, 0.455), 0.012))
    words(p, 'cloth', 'TE', V(3.05, 1.25, z + 0.425), -Y, 0.12, 0, 0.01, 0.005)
    words(p, 'cloth', 'VROEG', V(3.05, 1.25, z + 0.265), -Y, 0.12, 0, 0.01, 0.005)
    # the chimney of the cuckoo's flat
    s = 1
    o = slope(s, -0.62, 0.85, 0.27)[0]
    f = Fine()
    f.px.prism([V(o.x - 0.24, o.y - 0.24, o.z + 0.25), V(o.x + 0.24, o.y - 0.24, o.z - 0.23), V(o.x + 0.24, o.y - 0.24, o.z + 0.72), V(o.x - 0.24, o.y - 0.24, o.z + 0.72)], Y * 0.48)
    f.look(lambda q: q.prism([V(o.x - 0.2, o.y - 0.2, o.z + 0.21), V(o.x + 0.2, o.y - 0.2, o.z - 0.19), V(o.x + 0.2, o.y - 0.2, o.z + 0.62), V(o.x - 0.2, o.y - 0.2, o.z + 0.62)], Y * 0.4))
    p = part('chimney', 'cream', f)
    q = Shape()
    K.sb(q, o.x - 0.25, o.x + 0.25, o.y - 0.25, o.y + 0.25, o.z + 0.6, o.z + 0.7, 0.015)
    q.cyl(V(o.x, o.y, o.z + 0.74), 0.11, 0.12, seg=14)
    deco(p, 'roof_b', q)
    q = Shape()
    rr = random.Random(2)
    for n in (-Y, X, Y):
        for k in range(6):
            u, w = rr.uniform(-0.13, 0.13), rr.uniform(0.1, 0.5)
            c = V(o.x, o.y, o.z + w) + n * 0.2 + Z.cross(n) * u
            q.box(V(-0.05, -0.025, -0.01), V(0.05, 0.025, 0.012), 0.004, facing(c, n))
    deco(p, 'terracotta', q)
    scr(p, V(o.x + 0.24, o.y, o.z + 0.43), X, True)
    anchor(PARTS['shingles', s, 0], slope(s, o.y, 0.85, 0.269)[0], V(S2, 0, S2))


# ===================================================================== inside the clock =====================================================================
def inside():
    z = PZ + GAP
    # the movement
    c = V(0, -0.62, z)
    p, d = on(FLOOR[-1], 'movement', 'gold', c, (0.62, 0.33), 2.0, lambda q: boxes(q, (-0.6, 0.6, -0.3, -0.25, 0.62, 1.95), (-0.6, 0.6, 0.25, 0.3, 0.62, 1.95), bev=0.01), at=(0.42, 0, 2.0), more=(((-0.42, 0, 2.0), Z, 0.2),))
    anchor(FLOOR[1], c + V(0.4, 0, -GAP), Z)
    d('wood_b', lambda q: boxes(q, (-0.66, 0.66, -0.33, 0.33, 0.5, 0.62), (-0.6, -0.46, -0.28, 0.28, 0, 0.51), (0.46, 0.6, -0.28, 0.28, 0, 0.51), bev=0.012))
    d('steel', lambda q: [q.cyl(V(x, 0, zz), 0.03, 0.6, axis=Y, seg=8) for x in (-0.52, 0.52) for zz in (0.72, 1.86)] and q.cyl(V(0, 0, 1.32), 0.035, 0.7, axis=Y, seg=8))
    d('copper', lambda q: [K.gear(q, V(x, y, zz), Y, r, n, 0.07, 0.045) for x, y, zz, r, n in ((-0.22, 0.05, 1.0, 0.26, 18), (0.24, -0.08, 0.98, 0.2, 14), (0.1, 0.12, 1.6, 0.24, 16))])
    d('steel', lambda q: K.torus(q, V(-0.28, -0.33, 1.6), 0.13, 0.02, axis=Y, seg=16, ring=5))
    f = Fine()
    o = c + V(0.0, -0.33 - GAP - 0.075, 1.3)
    f.px.cyl(o, 0.4, 0.15, axis=Y, seg=16)
    f.look(lambda q: K.gear(q, o, Y, 0.37, 24, 0.1, 0.055))
    g = part('great_wheel', 'copper', f)
    deco(g, 'gold', Shape().cyl(o, 0.14, 0.15, axis=Y, seg=16))
    q = Shape()
    for k in range(5):
        a = 2 * PI * k / 5 + 0.3
        q.cyl(o + V(math.sin(a) * 0.25, -0.052, math.cos(a) * 0.25), 0.07, 0.01, axis=Y, seg=12)
    deco(g, 'trim', q)
    scr(g, o + V(0, -0.075, 0), -Y, True)
    anchor(p, V(o.x, c.y - 0.33, o.z), -Y)
    # the mechanic, who said: it only wants a drop of oil
    p, d = pet('mechanic', 'dog', V(-1.22, -0.78, z), 58, 1.12, FLOOR[-1], arms=((-0.14, -0.16, 0.3), (0.16, -0.2, 0.42)))
    d('blue', lambda q: K.blend(q, [(V(0, 0.015, 0.17), (0.13, 0.115, 0.15))], 0.045))
    d('blue', lambda q: [q.box(V(s * 0.06 - 0.02, -0.1, 0.24), V(s * 0.06 + 0.02, -0.075, 0.39), 0.005) for s in (-1, 1)])
    hd(d, 'red', lambda q: q.cyl(V(0, 0.01, 0.1), 0.09, 0.05, seg=16).blob(V(0, -0.08, 0.085), (0.075, 0.06, 0.012), seg=12, rings=5))
    d('steel', lambda q: q.lathe([(0.055, 0.42), (0.06, 0.45), (0.045, 0.52), (0.012, 0.56), (0.008, 0.6)], V(0.16, -0.24, 0), seg=12).tube([V(0.16, -0.24, 0.58), V(0.16, -0.32, 0.68), V(0.16, -0.38, 0.69)], [0.009, 0.007, 0.005], seg=5))
    # two pipes make the voice of the cuckoo: koe is the low one, koek the high one
    for x, h, s, m in ((1.12, 1.62, 'KOE', 'shelf'), (1.56, 1.3, 'KOEK', 'wood')):
        c = V(x, 0.42, z)
        p, d = on(FLOOR[1], 'organ_pipe', m, c, (0.19, 0.19), h + 0.25, lambda q: q.box(V(-0.15, -0.15, 0.0), V(0.15, 0.15, h), 0.012), at=(0, 0, h + 0.25))  # noqa: B023
        d('black', lambda q: q.box(V(-0.1, -0.153, 0.3), V(0.1, -0.1, 0.42), 0))
        d('white', lambda q: q.box(V(-0.15, -0.165, 0.42), V(0.15, -0.14, 0.52), 0.004))
        d('cloth', lambda q: [q.box(V(-0.18 + 0.012 * (k % 2), -0.18 + 0.012 * (k % 2), h + k * 0.045), V(0.18 - 0.012 * (k % 2), 0.18 - 0.012 * (k % 2), h + 0.045 + k * 0.045), 0.01) for k in range(4)])  # noqa: B023
        d('wood_b', lambda q: q.box(V(-0.19, -0.19, h + 0.18), V(0.19, 0.19, h + 0.25), 0.012))  # noqa: B023
        words(p, 'trim', s, c + V(0, -0.152, h * 0.62), -Y, 0.13 if len(s) < 4 else 0.1)
    p, d = pet('bellows_boy', 'rabbit', V(1.4, -0.12, z), 12, 1.1, FLOOR[1], arms=((-0.13, 0.05, 0.66), (0.13, 0.05, 0.66)), nod=-18)
    d('green', lambda q: K.blend(q, [(V(0, 0.0, 0.32), (0.1, 0.09, 0.08))], 0.045))
    d('wood', lambda q: q.tube([V(-0.14, 0.05, 0.66), V(-0.16, 0.2, 0.8), V(-0.2, 0.36, 1.1)], [0.01] * 3, seg=5).tube([V(0.14, 0.05, 0.66), V(0.16, 0.2, 0.8), V(0.16, 0.36, 1.0)], [0.01] * 3, seg=5))
    # the dressing room: a mirror with bulbs, and a star in curlers
    c = V(-1.5, 0.2, z)
    p, d = on(FLOOR[-1], 'dressing_table', 'white', c, (0.46, 0.2), 0.42, lambda q: boxes(q, (-0.46, 0.46, -0.2, 0.2, 0.36, 0.42), (-0.44, -0.2, -0.17, 0.18, 0, 0.37), (0.2, 0.44, -0.17, 0.18, 0, 0.37), bev=0.012), 90, at=(-0.33, -0.05, 0.42))
    d('case_c', lambda q: q.box(V(-0.36, 0.13, 0.42), V(0.36, 0.18, 1.08), 0.02))
    d('steel', lambda q: q.box(V(-0.29, 0.122, 0.48), V(0.29, 0.14, 1.01), 0))
    d('lamp', lambda q: [q.blob(V(x, 0.115, zz), (0.032,) * 3, seg=8, rings=6) for x, zz in [(s * 0.325, 0.52 + 0.13 * k) for s in (-1, 1) for k in range(4)] + [(x, 1.045) for x in (-0.2, 0, 0.2)]])
    d('pink', lambda q: q.cyl(V(0.12, -0.05, 0.45), 0.06, 0.05, seg=14).blob(V(0.12, -0.05, 0.49), (0.045, 0.045, 0.03), seg=8, rings=5))
    d('red', lambda q: q.cyl(V(-0.02, -0.08, 0.45), 0.018, 0.07, seg=8))
    d('gold', lambda q: [q.blob(V(s * 0.32, -0.18, zz), (0.02,) * 3, seg=6, rings=4) for s in (-1, 1) for zz in (0.1, 0.25)])
    p, d = birdie('diva', 'hen', V(-0.98, 0.32, z), -104, 1.1, FLOOR[-1], base=0.3, wings=((-0.2, -0.16, 0.42), (0.17, 0.04, 0.14)), nod=-6)
    d('plum', lambda q: q.cyl(V(0, 0, 0.27), 0.16, 0.06, seg=18, bev=0.02), raw=True)
    d('wood_b', lambda q: [q.cyl(V(0.09 * math.cos(a), 0.09 * math.sin(a), 0.12), 0.015, 0.24, seg=6) for a in (0.8, 2.36, 3.9, 5.5)], raw=True)
    hd(d, 'pink', lambda q: [q.cyl(V(x, y, 0.085 - abs(x) * 0.6), 0.024, 0.075, axis=X, seg=8) for x, y in ((0, -0.03), (0, 0.035), (-0.06, 0.0), (0.06, 0.0))])
    d('teal', lambda q: q.tube([V(math.sin(a) * 0.115, -0.03 - math.cos(a) * 0.115, 0.345) for a in K.span(-PI, PI, 14)], [0.034 + 0.008 * (k % 2) for k in range(15)], seg=6))
    # a rack full of birds to be
    c = V(0.42, 0.42, z)
    p, d = on(FLOOR[1], 'costumes', 'steel', c, (0.44, 0.17), 1.12, lambda q: [q.cyl(V(s * 0.42, 0, 0.56), 0.018, 1.08, seg=7).cyl(V(s * 0.42, 0, 0.03), 0.022, 0.32, axis=Y, seg=7) for s in (-1, 1)] and q.cyl(V(0, 0, 1.09), 0.02, 0.86, axis=X, seg=7), at=(0, 0, 1.12))
    d('steel', lambda q: q.cyl(V(0, 0, 1.08), 0.11, 0.06, seg=12))
    for k, m in enumerate(('blue', 'red', 'yellow', 'green', 'plum')):
        x = -0.31 + 0.155 * k
        d(m, lambda q: [q.prism([V(x + 0.03, y0, 0.98 - 0.13 * j), V(x + 0.03, y0 + 0.1, 0.98 - 0.13 * j), V(x + 0.03, y0 + 0.05, 0.72 - 0.13 * j)], V(0.022, 0, 0)) for j in range(3 + k % 2) for y0 in (-0.14 + 0.02 * j, -0.04, 0.05 - 0.02 * j)])  # noqa: B023


def attic():
    """The cuckoo's own flat. It's tidy, for once: he's away."""
    y0, y1 = BY + 0.16 + GAP, 0.745 - GAP
    fl = {}
    for s in (-1, 1):
        a, b = sorted((s * 0.004, s * 1.845))
        p = part('attic_floor', 'shelf', bx(a, b, y0, y1, AZ - 0.14, AZ, 0.35), bev=0.01)
        fl[s] = p
        g = Shape()
        K.joints(g, a, b, y0 + 0.02, y1 - 0.02, AZ, 9, 0.24, 0.006)
        decal(deco(p, 'trim', g))
        anchor(p, V(s * 0.28, -0.6, AZ), Z)
        scr(p, V(s * 0.75, -0.95, AZ), Z, True)
        scr(p, V(s * 0.72, 0.45, AZ), Z, False, 0.2)
    z = AZ + GAP
    p, d = on(fl[-1], 'bed', 'blue', V(-1.08, 0.12, z), (0.3, 0.5), 0.36, lambda q: K.blend(q, [(V(0, -0.1, 0.27), (0.27, 0.38, 0.1))], 0.05), at=(0, -0.2, 0.37))
    d('wood', lambda q: boxes(q, (-0.3, 0.3, 0.44, 0.5, 0, 0.56), (-0.3, 0.3, -0.5, -0.45, 0, 0.34), (-0.29, 0.29, -0.46, 0.45, 0.08, 0.2), bev=0.015))
    d('white', lambda q: K.blend(q, [(V(0, 0.32, 0.31), (0.2, 0.11, 0.07))], 0.05).box(V(-0.27, 0.14, 0.33), V(0.27, 0.24, 0.375), 0.015))
    d('cloth', lambda q: K.heart(q, facing(V(0, 0.437, 0.44), -Y), 0.07, 0.012))
    p, d = plaque(PARTS['back'], 'note', 'paper', V(0.42, 0.745, 6.9), -Y, 1.1, 0.52, 0.14, lambda q: q.box(V(-0.55, -0.26, 0), V(0.55, 0.26, 0.13), 0.008), ((0.4, 0.0),), (0, 0), tilt=-4)
    for s, zz, m in (('BEN OP', 0.1, 'black'), ('VAKANTIE', -0.09, 'cloth')):
        words(p, m, s, d.fr @ V(-0.14, zz, 0.13), -Y, 0.115, -4, 0.01, 0.005)
    p, d = on(fl[1], 'kitchen', 'teal', V(1.12, 0.4, z), (0.36, 0.2), 0.42, lambda q: q.box(V(-0.36, -0.2, 0), V(0.36, 0.2, 0.38), 0.012), at=(-0.2, 0, 0.42))
    d('white', lambda q: q.box(V(-0.38, -0.215, 0.37), V(0.38, 0.2, 0.42), 0.01))
    d('gold', lambda q: [q.blob(V(x, -0.205, 0.26), (0.02,) * 3, seg=6, rings=4) for x in (-0.06, 0.06)])
    d('red', lambda q: q.lathe([(0.1, 0.42), (0.11, 0.44), (0.11, 0.53), (0.0, 0.535)], V(0.14, 0.0, 0), seg=16).tube([V(0.05, -0.05, 0.51), V(-0.06, -0.17, 0.53)], [0.018, 0.018], seg=6))
    d('yellow', lambda q: q.cyl(V(0.14, 0, 0.54), 0.045, 0.012, seg=10))
    p, d = on(fl[1], 'armchair', 'plum', V(1.12, -0.72, z), (0.24, 0.22), 0.3, lambda q: K.sb(K.sb(K.sb(K.sb(q, -0.2, 0.2, -0.2, 0.12, 0.05, 0.27, 0.05), -0.24, -0.15, -0.2, 0.16, 0.05, 0.38, 0.04), 0.15, 0.24, -0.2, 0.16, 0.05, 0.38, 0.04), -0.22, 0.22, 0.08, 0.2, 0.05, 0.56, 0.05), 40, at=(0, -0.06, 0.3))
    d('orange', lambda q: [q.blob(V(x, -0.36, 0.035), (0.045, 0.08, 0.035), seg=9, rings=6) for x in (-0.07, 0.07)])
    # push!
    for k, (x, t) in enumerate(((-0.27, 8), (0.27, -8))):
        p, d = pet('pusher', 'mouse', V(x, 0.42, z), t, 0.86, fl[-1 if x < 0 else 1], arms=((-0.1, -0.24, 0.38), (0.1, -0.24, 0.38)), eyes='shut' if k else 'open', nod=6)
        d('red' if k else 'yellow', lambda q: K.blend(q, [(V(0, 0.0, 0.31), (0.1, 0.088, 0.085))], 0.045))


# ===================================================================== behind the wall =====================================================================
def deck():
    for s in (-1, 1):
        a, b = sorted((s * 0.004, s * 3.4))
        p = part('deck', 'shelf', bx(a, b, O1 + GAP, QY, QZ - 0.16, QZ, 0.35), bev=0.02)
        DECK[s] = p
        g = Shape()
        K.joints(g, a, b, O1 + 0.02, QY - 0.02, QZ, 7, 0.3, 0.007)
        decal(deco(p, 'shelf_b', g))
        q, h = Shape(), Shape()
        for k in range(9):
            x = a + (b - a) * (k + 0.5) / 9
            q.prism([V(x - 0.17, QY - 0.03, QZ - 0.15), V(x + 0.17, QY - 0.03, QZ - 0.15), V(x + 0.12, QY - 0.03, QZ - 0.3), V(x, QY - 0.03, QZ - 0.38), V(x - 0.12, QY - 0.03, QZ - 0.3)], V(0, 0.045, 0))
            K.heart(h, facing(V(x, QY + 0.013, QZ - 0.25), Y), 0.04, 0.012)
        deco(p, 'shelf_b', q)
        deco(p, 'cloth', h)
        for x, y, mc in ((0.8, 3.92, 0), (2.4, 3.92, 0), (0.9, 2.6, 0.2), (2.3, 2.6, 0.1)):
            scr(p, V(s * x, y, QZ - 0.16), -Z, True)
        scr(p, V(s * 3.4, 3.2, QZ - 0.08), X * s, False, 0.1)
    for x in (-3.0, 0.0, 3.0):
        prof = [(O1 + GAP, 1.2), (O1 + GAP, QZ - 0.16 - GAP), (3.9, QZ - 0.16 - GAP), (3.9, 2.2), (2.42, 1.2)]
        f = Fine()
        f.prism([V(x - 0.1, y, zz) for y, zz in prof], X * 0.2)
        p = part('brace', 'log_c', f, bev=0.02)
        n = V(0, 1.0, -1.48).normalized()
        for t, mc in ((0.25, 0), (0.78, 0.2)):
            scr(p, V(x, 2.42 + 1.48 * t, 1.2 + t), n, True)
        q = Shape()
        for s in (-1, 1):
            K.heart(q, facing(V(x + s * 0.1, 2.55, 1.85), X * s), 0.13, 0.012)
        deco(p, 'log_b', q)
    zz, e = QZ + GAP, 3.31
    rail('fence', (e, QY - 0.09, zz), (1.05, QY - 0.09, zz), ((0.22, 0.3, 0), (0.75, 0.3, 0.0)))
    rail('fence', (-1.05, QY - 0.09, zz), (-e, QY - 0.09, zz), ((0.22, 0.3, 0), (0.75, 0.3, 0.0)))
    rail('fence', (e, O1 + 0.02, zz), (e, QY - 0.19, zz), ((0.22, 0.3, 0), (0.75, 0.3, 0.1)))
    rail('fence', (-e, QY - 0.19, zz), (-e, O1 + 0.02, zz), ((0.22, 0.3, 0), (0.75, 0.3, 0.1)))
    f = Fine()
    f.box(V(-1.0, QY - 0.34, zz), V(1.0, QY, zz + 0.32), 0, step=0.35)
    p = part('sandbox_edge', 'yellow', f, bev=0.02)
    words(p, 'trim', 'STRAND', V(0, QY, zz + 0.16), Y, 0.17)
    scr(p, V(0.86, QY, zz + 0.16), Y, True)
    scr(p, V(-0.86, QY, zz + 0.16), Y, False)
    for s in (-1, 1):
        anchor(DECK[s], V(s * 0.42, QY - 0.17, QZ), Z)


def holiday():
    """He got as far as the back balcony. At home they all get postcards."""
    z = QZ + GAP
    # Africa, on a bed sheet
    c = V(0, O1, 3.72)
    p, d = plaque(LOG[1, 1], 'africa', 'orange', c, Y, 2.96, 2.1, 0.15, lambda q: q.box(V(-1.48, -1.05, 0), V(1.48, 1.05, 0.13), 0.01), ((-1.32, 0.9), (1.32, 0.9), (1.32, -0.75), (-1.32, -0.75)), (0, 0.6))
    d('yellow', lambda q: q.cyl(V(0.5, 0.02, 0.13), 0.46, 0.02, seg=32), True)
    d('sand', lambda q: q.prism([V(-1.46, -1.03, 0.128)] + [V(-1.46 + 2.92 * k / 16, -0.42 + 0.08 * math.sin(k * 0.8), 0.128) for k in range(17)] + [V(1.46, -1.03, 0.128)][:1], V(0, 0, 0.022)), True)

    def acacia(q, x, y, s):
        q.prism([V(x - 0.03 * s, y, 0.15), V(x + 0.03 * s, y, 0.15), V(x + 0.02 * s, y + 0.5 * s, 0.15), V(x - 0.02 * s, y + 0.5 * s, 0.15)], V(0, 0, 0.012))
        for dx, dy, w in ((0, 0.52, 0.42), (-0.12, 0.64, 0.26), (0.15, 0.66, 0.22)):
            q.prism([V(x + dx * s + w * s * math.cos(t), y + dy * s + 0.075 * s * math.sin(t), 0.15) for t in (2 * PI * k / 14 for k in range(14))], V(0, 0, 0.014))

    def animals(q):
        acacia(q, -0.95, -0.42, 1.0)
        acacia(q, 1.08, -0.44, 0.62)
        # an elephant and a giraffe, against the sun
        for fr, P in ((V(0.42, -0.4, 0.15), [(-0.3, 0), (-0.3, 0.3), (-0.2, 0.4), (0.0, 0.42), (0.12, 0.38), (0.2, 0.46), (0.34, 0.44), (0.4, 0.32), (0.4, 0.16), (0.47, 0.06), (0.43, 0.03), (0.34, 0.12), (0.32, 0.22), (0.2, 0.18), (0.2, 0), (0.1, 0), (0.08, 0.14), (-0.12, 0.14), (-0.16, 0), ]),
                      (V(-0.25, -0.42, 0.15), [(-0.2, 0), (-0.17, 0.35), (-0.22, 0.42), (-0.1, 0.48), (0.02, 0.52), (0.1, 0.85), (0.08, 0.92), (0.14, 0.95), (0.27, 0.86), (0.25, 0.83), (0.16, 0.84), (0.14, 0.5), (0.12, 0.35), (0.14, 0), (0.09, 0), (0.05, 0.3), (-0.1, 0.3), (-0.15, 0)])):
            q.prism([fr + V(x, y, 0) for x, y in P], V(0, 0, 0.014))
    d('mask', animals, True)
    words(p, 'cloth', 'AFRIKA', d.fr @ V(0, 0.8, 0.13), Y, 0.27, 0, 0.02, 0.012)
    d('red', lambda q: [q.box(V(x - 0.035, 0.98, 0.0), V(x + 0.035, 1.16, 0.18), 0.012) for x in (-1.0, -0.35, 0.35, 1.0)])
    # sand, from the bag
    c = V(0, 3.22, z)
    f = Fine()
    f.px.box(c + V(-1.1, -0.62, 0), c + V(1.1, 0.62, 0.15), 0)
    f.look(lambda q: q.lathe([(1.15, 0), (1.1, 0.07), (0.95, 0.13), (0.7, 0.15), (0, 0.15)], V(0, 0, 0), seg=30))
    f.bm.transform(Matrix.Translation(c) @ Matrix.Diagonal((1.0, 0.56, 1.0, 1.0)))
    p = part('sand', 'sand', f)
    sand = p
    for s in (-1, 1):
        anchor(DECK[s], V(s * 0.4, 3.2, QZ), Z)
    scr(p, c + V(0.78, 0.2, 0.15), Z, True)
    scr(p, c + V(-0.78, 0.2, 0.15), Z, False)
    q = Shape()
    R.star(q, c + V(0.62, 0.42, 0.155), X, Z, 0.09, 5, 0.45)
    deco(p, 'cloth', q)
    deco(p, 'terracotta', Shape().lathe([(0.1, 0), (0.09, 0.02), (0.06, 0.14), (0.0, 0.14)], c + V(-0.55, 0.42, 0.14), seg=12))
    # the deck chair, and who is in it
    c = V(0.05, 3.12, z + 0.15 + GAP)
    T = 188
    p, d = on(sand, 'deck_chair', 'wood', c, (0.36, 0.3), 0.36, lambda q: [K.bar(q, V(s * 0.34, -0.55, 0.02), V(s * 0.34, 0.52, 0.95), 0.05, 0.05) and K.bar(q, V(s * 0.29, 0.42, 0.02), V(s * 0.29, -0.4, 0.42), 0.045, 0.045) for s in (-1, 1)] and boxes(q, (-0.36, 0.36, 0.38, 0.44, 0.0, 0.05), (-0.36, 0.36, -0.58, -0.52, 0.0, 0.05), (-0.36, 0.36, 0.48, 0.54, 0.9, 0.95), (-0.32, 0.32, -0.42, -0.36, 0.39, 0.44)), T, at=(0.36, 0, 0.27), n=X)
    for k in range(6):
        x = -0.29 + 0.097 * k
        prof = [(-0.4, 0.42), (-0.28, 0.32), (-0.1, 0.27), (0.1, 0.33), (0.3, 0.58), (0.51, 0.93)]
        d(('cloth', 'white')[k % 2], lambda q: K.slab_into(q.bm, [[V(x, y, zz), V(x + 0.097, y, zz)] for y, zz in prof], [[V(x, y + 0.02, zz - 0.02), V(x + 0.097, y + 0.02, zz - 0.02)] for y, zz in prof]))  # noqa: B023
    k = 1.42
    tilt = 46
    u = 0.36 + GAP
    M = Matrix.Translation((0, -0.12, 0.29 - u)) @ Matrix.Rotation(-tilt * D2R, 4, 'X') @ Matrix.Scale(k, 4)
    bm_, body, bits, H = bird('cuckoo', nod=26, eyes='shades', wings=((-0.21, -0.16, 0.24), (0.2, -0.12, 0.3)))
    p, d = on(p, 'cuckoo', bm_, c + Z * u, (0.2, 0.2), 0.62, lambda q: into(q, body, M), T, at=(0, -0.2, 0.41), n=-Y)
    dk = lambda m2, fn, paint=False: d(m2, lambda q: into(q, fn, M), paint)  # noqa: E731
    bits(dk)
    dk.head = H
    d('red', lambda q: q.box(V(-0.14, -0.2, 0.33 - u), V(0.14, -0.08, 0.6 - u), 0.045).cyl(V(0, -0.14, 0.62 - u), 0.035, 0.07, seg=8))        # a hot-water bottle
    dk('teal', lambda q: q.tube([V(math.sin(a) * 0.1, -0.03 - math.cos(a) * 0.1, 0.42) for a in K.span(-PI, PI, 14)], [0.032] * 15, seg=6).box(V(0.05, -0.15, 0.24), V(0.11, -0.12, 0.42), 0.008))
    hd(dk, 'cream', lambda q: q.cyl(V(0, 0.02, 0.075), 0.165, 0.016, seg=20).lathe([(0.09, 0.08), (0.085, 0.14), (0.06, 0.165), (0, 0.17)], V(0, 0.02, 0), seg=16))
    hd(dk, 'red', lambda q: q.cyl(V(0, 0.02, 0.095), 0.092, 0.025, seg=16))
    dk('glass', lambda q: q.cyl(V(0.21, -0.14, 0.36), 0.035, 0.11, seg=12))
    dk('orange', lambda q: q.cyl(V(0.21, -0.14, 0.345), 0.029, 0.07, seg=10).cyl(V(0.23, -0.15, 0.47), 0.06, 0.03, axis=V(0.3, 0, 1), r2=0.004, seg=10))
    # palm trees, cut out of a box
    for x, y, h, t in ((-1.28, 2.72, 1.5, 172), (1.3, 2.74, 1.2, 190)):
        p, d = on(DECK[-1 if x < 0 else 1], 'cardboard_palm', 'wood', V(x, y, z), (0.2, 0.17), 0.14, lambda q: q.box(V(-0.2, -0.17, 0), V(0.2, 0.17, 0.12), 0.012).prism([V(-0.07, -0.02, 0.1), V(0.07, -0.02, 0.1), V(0.09, -0.02, h * 0.5), V(0.04, -0.02, h), V(-0.05, -0.02, h), V(-0.01, -0.02, h * 0.5)], V(0, 0.04, 0)), t, at=(0.11 if x < 0 else -0.11, -0.09, 0.13))  # noqa: B023
        d('trim', lambda q: [q.box(V(-0.055, -0.026, h * u), V(0.075, -0.018, h * u + 0.02)) for u in (0.2, 0.34, 0.48, 0.62, 0.76)])  # noqa: B023

        def fronds(q):
            for k, a in enumerate((-1.95, -1.3, -0.55, 0.2, 0.95, 1.7)):
                e, s_ = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a))
                o = V(0, -0.045 - 0.007 * k, h)  # noqa: B023
                L = 0.5
                q.prism([o, o + e * L * 0.35 + s_ * 0.09, o + e * L * 0.45 + s_ * 0.04, o + e * L * 0.7 + s_ * 0.08 - Z * 0.05, o + e * L - Z * 0.16, o + e * L * 0.65 - s_ * 0.05 - Z * 0.04, o + e * L * 0.4 - s_ * 0.035, o + e * L * 0.3 - s_ * 0.075], V(0, 0.012, 0))
        d('green', fronds)
        d('terracotta', lambda q: [q.blob(V(a, -0.09, h - 0.05), (0.05, 0.03, 0.05), seg=9, rings=6) for a in (-0.05, 0.05)])  # noqa: B023
    # the photographer. The mouse hasn't said a word to anybody
    p, d = pet('photographer', 'mouse', V(1.94, 3.62, z), -76, 1.15, DECK[1], arms=((-0.1, -0.2, 0.4), (0.12, -0.2, 0.42)), base=0.2)
    d('wood_b', lambda q: q.box(V(-0.2, -0.17, 0), V(0.2, 0.17, 0.2), 0.015), raw=True)
    d('plum', lambda q: q.tube([V(math.sin(a) * 0.1, -math.cos(a) * 0.09, 0.365) for a in K.span(-PI, PI, 12)], [0.036] * 13, seg=6))
    hd(d, 'plum', lambda q: q.blob(V(0, 0.02, 0.075), (0.09, 0.08, 0.05), seg=12, rings=7).blob(V(0, 0.02, 0.135), (0.03,) * 3, seg=8, rings=6))
    p, d = on(DECK[1], 'camera', 'black', V(1.32, 3.62, z), (0.17, 0.165), 0.86, lambda q: q.box(V(-0.15, -0.11, 0.56), V(0.15, 0.11, 0.79), 0.02).box(V(-0.06, -0.06, 0.78), V(0.06, 0.06, 0.86), 0.01), -70, at=(0, 0, 0.86))
    d('wood', lambda q: [q.tube([V(0, 0, 0.57), V(0.17 * math.cos(a), 0.17 * math.sin(a), 0.0)], [0.02, 0.016], seg=6) for a in (0.5, 2.6, 4.71)])
    d('steel', lambda q: q.cyl(V(0, -0.15, 0.67), 0.075, 0.09, axis=Y, seg=16))
    d('glass', lambda q: q.cyl(V(0, -0.197, 0.67), 0.055, 0.012, axis=Y, seg=14))
    # the sun
    p, d = on(DECK[-1], 'sun_lamp', 'iron', V(-1.55, 3.6, z), (0.18, 0.18), 1.52, lambda q: q.cyl(V(0, 0, 0.03), 0.17, 0.06, seg=18).cyl(V(0, 0, 0.7), 0.022, 1.3, seg=8), 118, at=(0, 0.02, 1.52))
    d('yellow', lambda q: K.turned(q, [(0.05, 0), (0.1, 0.02), (0.13, 0.14), (0.26, 0.26), (0.24, 0.26), (0.1, 0.15)], V(0, 0.08, 1.42), axis=V(0, -1, -0.35), seg=20).cyl(V(0, 0.02, 1.47), 0.09, 0.1, seg=12))
    d('lamp', lambda q: q.blob(V(0, -0.1, 1.36), (0.11, 0.11, 0.11), seg=12, rings=8))
    # his luggage, and the mail
    p, d = on(DECK[-1], 'suitcase', 'copper', V(-2.55, 3.62, z), (0.42, 0.17), 0.6, lambda q: q.box(V(-0.42, -0.15, 0.0), V(0.42, 0.15, 0.58), 0.05), 170, at=(0.26, 0, 0.585))
    d('trim', lambda q: boxes(q, (-0.27, -0.21, -0.16, 0.16, -0.0, 0.59), (0.05, 0.11, -0.16, 0.16, -0.0, 0.59)) and K.torus(q, V(-0.08, 0, 0.58), 0.09, 0.02, axis=Y, seg=12, ring=5, a0=0, a1=180))
    d('yellow', lambda q: q.cyl(V(0.26, -0.153, 0.38), 0.1, 0.012, axis=Y, seg=18))
    d('teal', lambda q: q.box(V(-0.17, -0.162, 0.12), V(0.02, -0.15, 0.27), 0.003))
    d('white', lambda q: q.prism([V(0.18, -0.15, 0.08), V(0.36, -0.15, 0.08), V(0.27, -0.15, 0.24)], V(0, -0.01, 0)))
    num(p, V(-2.55, 3.62, z), 170, '7', (0.26, -0.159, 0.38), 0.13, 'cloth')
    p, d = on(DECK[1], 'mail', 'wood', V(2.62, 3.6, z), (0.3, 0.22), 0.36, lambda q: q.box(V(-0.3, -0.22, 0), V(0.3, 0.22, 0.34), 0.015), 190, at=(0.18, 0.0, 0.36))
    d('paper', lambda q: [into(q, lambda s: s.box(V(-0.13, -0.09, 0.34 + 0.02 * k), V(0.13, 0.09, 0.355 + 0.02 * k)), Matrix.Translation(V(-0.1, 0, 0)) @ Matrix.Rotation((k * 37 % 19 - 9) * D2R, 4, 'Z')) for k in range(9)])  # noqa: B023
    d('orange', lambda q: into(q, lambda s: s.box(V(-0.115, -0.075, 0.51), V(0.115, 0.075, 0.522)), Matrix.Translation(V(-0.1, 0, 0)) @ Matrix.Rotation(5 * D2R, 4, 'Z')))
    d('blue', lambda q: q.cyl(V(0.2, -0.14, 0.39), 0.04, 0.09, seg=10).tube([V(0.2, -0.14, 0.42), V(0.24, -0.1, 0.56), V(0.3, -0.06, 0.66)], [0.006, 0.022, 0.004], seg=5))
    words(p, 'trim', 'POST', at_(V(2.62, 3.6, z), 190) @ V(0, -0.222, 0.17), at_(V(0, 0, 0), 190).to_3x3() @ -Y, 0.13)
    # it is seven degrees
    p, d = plaque(LOG[2, 1], 'thermometer', 'white', V(1.98, O1, 3.95), Y, 0.46, 1.6, 0.15, lambda q: q.box(V(-0.23, -0.8, 0), V(0.23, 0.8, 0.12), 0.03), ((0, 0.68),), (0, 0.3))
    d('red', lambda q: q.blob(V(-0.08, -0.6, 0.13), (0.09, 0.09, 0.055), seg=14, rings=8).cyl(V(-0.08, -0.35, 0.13), 0.03, 0.44, axis=Y, seg=8))
    d('blue', lambda q: [q.box(V(0.0, -0.5 + 0.13 * k, 0.118), V(0.12 if k % 2 else 0.07, -0.485 + 0.13 * k, 0.128), 0) for k in range(8)] and q.cyl(V(-0.08, 0.02, 0.122), 0.034, 1.1, axis=Y, seg=8))
    words(p, 'black', '7', d.fr @ V(0.13, -0.17, 0.12), Y, 0.16, 0, 0.012, 0.006)
    d('black', lambda q: K.torus(q, V(0.2, -0.11, 0.125), 0.022, 0.006, axis=Z, seg=10, ring=4))


def farmhouse():
    # who lives here has got used to a lot
    c = V(2.95, O1, 5.02)
    p, d = plaque(LOG[2, 1], 'farm_window', 'cream', c, Y, 1.5, 1.1, 0.15, lambda q: boxes(q, (-0.45, 0.45, 0.46, 0.55, 0, 0.13), (-0.45, 0.45, -0.55, -0.42, 0, 0.2), (-0.45, -0.37, -0.5, 0.5, 0, 0.13), (0.37, 0.45, -0.5, 0.5, 0, 0.13), bev=0.01), ((0.6, 0.33), (-0.6, 0.33)), (0.0, -0.1))
    d('lamp', lambda q: q.box(V(-0.38, -0.44, 0), V(0.38, 0.47, 0.03), 0))
    d('shutter', lambda q: boxes(q, (-0.75, -0.46, -0.5, 0.5, 0, 0.145), (0.46, 0.75, -0.5, 0.5, 0, 0.145), bev=0.012))
    d('case_c', lambda q: [K.heart(q, Matrix.Translation(V(s * 0.605, -0.05, 0.145)), 0.09, 0.01) for s in (-1, 1)])
    d('white', lambda q: [q.prism([V(s * 0.36, 0.45, 0.05), V(s * 0.05, 0.45, 0.05), V(s * 0.3, 0.05, 0.05), V(s * 0.36, 0.0, 0.05)], V(0, 0, 0.02)) for s in (-1, 1)])
    hum = at_(c + V(0, 0.04, -0.5), 180, 1.5)
    up = K.human(B, p, hum, 'black', None, 10, hair='grey', style='bun', arms=((-0.16, -0.17, 0.07), (0.05, -0.14, 0.34)))
    q = Shape()
    into(q, lambda s: s.cyl(V(0, 0.0, 0.475), 0.14, 0.02, seg=18), up)
    deco(p, 'cream', q)
    q = Shape()
    into(q, lambda s: [s.blob(V(0.085 * math.cos(a), 0.085 * math.sin(a), 0.505), (0.045,) * 3, seg=8, rings=6) for a in (PI * k / 3 for k in range(6))] and s.blob(V(0, 0, 0.545), (0.05,) * 3, seg=8, rings=6), up)
    deco(p, 'red', q)
    # the back door
    c = V(-2.35, O1, QZ + GAP + 0.87)
    p, d = plaque(LOG[0, 1], 'back_door', 'shutter', c, Y, 0.92, 1.74, 0.15, lambda q: q.box(V(-0.36, -0.87, 0), V(0.36, 0.77, 0.09), 0.01), ((0.2, -0.05),), (0, 0.3))
    d('cream', lambda q: boxes(q, (-0.46, -0.36, -0.87, 0.87, 0, 0.14), (0.36, 0.46, -0.87, 0.87, 0, 0.14), (-0.46, 0.46, 0.77, 0.87, 0, 0.14), bev=0.01))
    d('shutter', lambda q: boxes(q, (-0.28, 0.28, -0.72, -0.2, 0.05, 0.115), (0.08, 0.32, -0.17, 0.07, 0.05, 0.145), bev=0.01))
    d('lamp', lambda q: q.box(V(-0.24, 0.18, 0.06), V(0.24, 0.62, 0.1), 0))
    d('cream', lambda q: boxes(q, (-0.02, 0.02, 0.18, 0.62, 0.09, 0.115), (-0.24, 0.24, 0.38, 0.42, 0.09, 0.115)))
    d('gold', lambda q: q.blob(V(-0.26, -0.05, 0.13), (0.035,) * 3, seg=8, rings=6))
    words(p, 'cream', '7', d.fr @ V(-0.02, 0.695, 0.09), Y, 0.11, 0, 0.012, 0.004)
    p, d = plaque(None, 'anno', 'case_c', V(0, WY - GAP, 7.02), Y, 1.24, 0.72, 0.15, lambda q: q.prism([V(0.62 * math.copysign(abs(math.cos(t)) ** 0.7, math.cos(t)), 0.36 * math.copysign(abs(math.sin(t)) ** 0.7, math.sin(t)), 0) for t in (2 * PI * k / 28 for k in range(28))], V(0, 0, 0.13), 0.015), ((-0.44, 0), (0.44, 0)), (0, 0.0))
    words(p, 'trim', 'ANNO', d.fr @ V(0, 0.15, 0.13), Y, 0.16, 0, 0.014, 0.006)
    words(p, 'cloth', '1777', d.fr @ V(0, -0.11, 0.13), Y, 0.2, 0, 0.014, 0.006)
    # a hotel for small guests. It's always full
    p, d = plaque(LOG[0, 1], 'bee_hotel', 'case_c', V(-3.0, O1, 5.0 + 0.05), Y, 0.86, 0.94, 0.2, lambda q: q.box(V(-0.43, -0.47, 0), V(0.43, -0.4, 0.2), 0.01).box(V(-0.43, -0.47, 0), V(-0.36, 0.3, 0.2), 0.01).box(V(0.36, -0.47, 0), V(0.43, 0.3, 0.2), 0.01).box(V(-0.4, -0.42, 0), V(0.4, 0.3, 0.06), 0).box(V(-0.4, -0.08, 0.02), V(0.4, -0.03, 0.19), 0).prism([V(-0.42, 0.25, 0.02), V(0.42, 0.25, 0.02), V(0, 0.6, 0.02)], V(0, 0, 0.17)), ((0.0, -0.24),), (0, 0))
    d('roof', lambda q: [q.prism([V(s * 0.0, 0.7, -0.0), V(s * 0.56, 0.24, 0.0), V(s * 0.52, 0.18, 0.0), V(0, 0.6, 0.0)], V(0, 0, 0.26)) for s in (-1, 1)])
    d('wood_b', lambda q: q.cyl(V(0, -0.24, 0.1), 0.15, 0.19, seg=16))
    d('beam_b', lambda q: [q.cyl(V(x, y, 0.1), 0.055, 0.16, seg=8) for x, y in [(s * a, b) for s in (-1, 1) for a, b in ((0.22, -0.33), (0.3, -0.2), (0.2, -0.13))] + [(-0.29 + 0.145 * k, 0.06) for k in range(5)] + [(-0.22 + 0.145 * k, 0.18) for k in range(4)]])
    d('trim', lambda q: [q.cyl(V(x, y, 0.182), 0.03, 0.006, seg=7) for x, y in [(s * a, b) for s in (-1, 1) for a, b in ((0.22, -0.33), (0.3, -0.2), (0.2, -0.13))] + [(-0.29 + 0.145 * k, 0.06) for k in range(5)] + [(-0.22 + 0.145 * k, 0.18) for k in range(4)]], True)
    words(p, 'black', 'VOL', d.fr @ V(0, 0.37, 0.19), Y, 0.13)
    bees = ((0.62, 0.05, 0.2), (0.5, 0.42, 0.34), (-0.3, -0.2, 0.32))
    d('yellow', lambda q: [q.blob(V(*b), (0.055, 0.04, 0.04), seg=8, rings=6) for b in bees])
    d('black', lambda q: [q.cyl(V(b[0] + e, b[1], b[2]), 0.041, 0.014, axis=X, seg=8) for b in bees for e in (-0.018, 0.018)])
    d('white', lambda q: [q.blob(V(b[0], b[1] + 0.045, b[2] + e * 0.025), (0.022, 0.03, 0.012), seg=6, rings=4) for b in bees for e in (-1, 1)])
    d('iron', lambda q: [q.tube([V(*b), V(b[0] * 0.8, b[1] * 0.6, 0.12)], [0.004, 0.004], seg=4) for b in bees])
    # a woodpecker makes his rounds
    o = V(0.95, O1 + GAP, 1.62)
    f = Fine()
    f.px.box(o + V(-0.19, 0, -0.35), o + V(0.19, 0.4, 0.35), 0)
    f.look(lambda q: K.blend(q, [(o + V(0, 0.2, 0.02), (0.15, 0.13, 0.24)), (o + V(0, 0.22, 0.32), (0.11, 0.11, 0.11)), (o + V(0, 0.09, -0.3), (0.07, 0.07, 0.16))], 0.036))
    p = part('woodpecker', 'black', f)
    anchor(LOG[1, 0], o - Y * GAP, Y)
    scr(p, o + V(0, 0.4, 0.0), Y, True)
    deco(p, 'white', Shape().cyl(o + V(0, 0.34, 0.0), 0.125, 0.12, axis=Y, seg=16).blob(o + V(-0.09, 0.19, 0.32), (0.04, 0.06, 0.05), seg=8, rings=6).blob(o + V(0.09, 0.19, 0.32), (0.04, 0.06, 0.05), seg=8, rings=6))
    deco(p, 'red', Shape().blob(o + V(0, 0.25, 0.4), (0.09, 0.1, 0.05), seg=12, rings=7).blob(o + V(0, 0.1, -0.12), (0.1, 0.07, 0.09), seg=9, rings=6))
    deco(p, 'horn', Shape().cyl(o + V(0, 0.07, 0.3), 0.03, 0.16, axis=-Y, r2=0.006, seg=8))
    deco(p, 'dark', Shape().blob(o + V(-0.123, 0.17, 0.34), (0.008, 0.014, 0.016), seg=6, rings=4).blob(o + V(0.123, 0.17, 0.34), (0.008, 0.014, 0.016), seg=6, rings=4))
    deco(p, 'steel', Shape().tube([o + V(0.1, 0.12, 0.28), o + V(0.24, 0.14, 0.2), o + V(0.26, 0.08, 0.02), o + V(0.25, 0.03, -0.02)], [0.012] * 4, seg=5).cyl(o + V(0.25, 0.02, -0.02), 0.05, 0.03, axis=Y, seg=12))
    # the swallows. They have really been there
    o = V(-1.0, O1 + GAP, 1.9)
    f = Fine()
    f.px.box(o + V(-0.36, 0, -0.26), o + V(0.36, 0.36, 0.12), 0)

    def nest(q):
        rows = [[o + V(-0.36 * math.cos(PI * j / 10) * r, 0.36 * math.sin(PI * j / 10) * r, zz) for j in range(11)] for r, zz in ((0.12, -0.27), (0.6, -0.2), (0.9, -0.06), (1.0, 0.1))]
        K.slab_into(q.bm, rows, [[V(v.x, v.y, v.z) * 1.0 + (o - v) * 0.16 + Z * 0.02 for v in r] for r in rows])
    f.look(nest)
    p = part('swallow_nest', 'mud', f)
    anchor(LOG[1, 0], o + V(0, -GAP, -0.08), Y)
    scr(p, o + V(0, 0.36, -0.07), Y, True)
    deco(p, 'mud', Shape().cyl(o + V(0, 0.29, -0.07), 0.13, 0.13, axis=Y, seg=12))
    q, w, bk, mo = Shape(), Shape(), Shape(), Shape()
    for x, zz in ((-0.2, 0.17), (0.0, 0.22), (0.2, 0.16)):
        h = o + V(x, 0.16, zz)
        q.blob(h, (0.09, 0.085, 0.085), seg=11, rings=8)
        w.blob(h + V(0, 0.05, -0.06), (0.06, 0.05, 0.05), seg=9, rings=6)
        bk.blob(h + V(-0.04, 0.072, 0.03), (0.012, 0.01, 0.014), seg=6, rings=4).blob(h + V(0.04, 0.072, 0.03), (0.012, 0.01, 0.014), seg=6, rings=4)
        mo.cyl(h + V(0, 0.105, 0.005), 0.045, 0.06, axis=V(0, 1, 0.3), r2=0.02, seg=8)
    deco(p, 'swallow', q)
    deco(p, 'terracotta', w)
    deco(p, 'black', bk)
    deco(p, 'beak', mo)
    # and under the shelf the bat, who has learnt it upside down
    o = V(-0.45, -1.2, SZ - 0.2 - GAP)
    f = Fine()
    f.px.box(o + V(-0.18, -0.165, -0.55), o + V(0.18, 0.165, 0), 0)
    f.look(lambda q: K.blend(q, [(o + V(0, 0, -0.22), (0.11, 0.1, 0.15)), (o + V(0, -0.01, -0.44), (0.1, 0.095, 0.095))], 0.034))
    p = part('bat', 'bat', f)
    anchor(R.host_at({(a, b, -9, 9): h for (a, b), h in SHELF.items()}, 0, 0), o + Z * GAP, -Z)
    scr(p, o + V(0, -0.165, -0.22), -Y, True)
    deco(p, 'pale', Shape().cyl(o + V(0, -0.105, -0.22), 0.1, 0.115, axis=Y, seg=14))
    q = Shape()
    for s in (-1, 1):
        q.cyl(o + V(s * 0.07, 0, -0.56), 0.05, 0.12, axis=V(s * 0.4, 0, -1), r2=0.006, seg=7)
        q.cyl(o + V(s * 0.05, 0, -0.04), 0.012, 0.1, seg=5)
        q.prism([o + V(s * 0.08, 0.02, -0.3), o + V(s * 0.3, 0.03, -0.46), o + V(s * 0.5, 0.04, -0.4), o + V(s * 0.44, 0.04, -0.28), o + V(s * 0.36, 0.03, -0.3), o + V(s * 0.3, 0.03, -0.2), o + V(s * 0.2, 0.02, -0.23), o + V(s * 0.1, 0.02, -0.12)], V(0, 0.015, 0))
    deco(p, 'mask', q)
    deco(p, 'white', Shape().blob(o + V(-0.045, -0.09, -0.47), (0.028, 0.014, 0.03), seg=9, rings=6).blob(o + V(0.045, -0.09, -0.47), (0.028, 0.014, 0.03), seg=9, rings=6))
    deco(p, 'black', Shape().blob(o + V(-0.045, -0.104, -0.475), (0.013, 0.008, 0.015), seg=7, rings=4).blob(o + V(0.045, -0.104, -0.475), (0.013, 0.008, 0.015), seg=7, rings=4))
    deco(p, 'orange', Shape().cyl(o + V(0, -0.15, -0.43), 0.035, 0.12, axis=-Y, r2=0.005, seg=8))


# ===================================================================== in the wall =====================================================================
def nook(i, r, name, m, u, half, h, look, turn=0, deep=0.4, **k):
    """A thing in a burrow of the wall: u along it, deep from its back wall. Its screw is in front."""
    fr, v0, hw = HOLES[i, r]
    c = fr @ V(u, 0, deep)
    c.z = v0 + GAP
    t = {0: -90, 4: 90}.get(i, 0) + turn
    k.setdefault('at', (0, -half[1], 0.18))
    k.setdefault('n', -Y)
    p, d = on(None, name, m, c, half, h, look, t, **k)
    d.w = lambda m2, s, o, sz, **kw: words(p, m2, s, at_(c, t) @ Vector(o), at_(V(0, 0, 0), t).to_3x3() @ -Y, sz, **kw)
    return p, d


def worm(d, pts, r=0.05, look=(0, -1), m='worm', eyes='open', hat=None):
    """A woodworm along a line; the last point is its head, looking along look (x, y)."""
    P, _ = K.flowing([V(*p) for p in pts], r, 5)
    n = len(P)
    d(m, lambda q: q.tube(P, [r * (0.45 if i == 0 else 0.8 if i == 1 else 1.0) * (1.0 if i % 2 else 0.86) for i in range(n)], seg=8).blob(P[-1], (r * 1.35, r * 1.3, r * 1.35), seg=11, rings=8))
    a = math.atan2(look[0], -look[1])
    H = Matrix.Translation(P[-1]) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(r / 0.05, 4)
    if eyes == 'open':
        d('white', lambda q: into(q, lambda s: [s.blob(V(e * 0.025, -0.052, 0.022), (0.021, 0.014, 0.023), seg=8, rings=5) for e in (-1, 1)], H))
        d('black', lambda q: into(q, lambda s: [s.blob(V(e * 0.023, -0.065, 0.02), (0.01, 0.006, 0.012), seg=6, rings=4) for e in (-1, 1)], H))
    else:
        d('black', lambda q: into(q, lambda s: [s.box(V(e * 0.026 - 0.014, -0.066, 0.012), V(e * 0.026 + 0.014, -0.058, 0.019)) for e in (-1, 1)], H))
    d('black', lambda q: into(q, lambda s: s.blob(V(0, -0.062, -0.018), (0.018, 0.008, 0.009), seg=7, rings=4), H))
    return lambda m2, fn: d(m2, lambda q: into(q, fn, H))


def woodworms():
    top_hat = lambda q: q.cyl(V(0, 0, 0.06), 0.065, 0.01, seg=12).cyl(V(0, 0, 0.1), 0.042, 0.08, seg=12)  # noqa: E731
    # right: their church. The tower is a wrist-watch, and at the top lives a cuckoo of their own
    p, d = nook(4, 1, 'watch_tower', 'trim', 0, (0.24, 0.17), 1.0, lambda q: boxes(q, (-0.12, 0.12, -0.05, 0.05, 0, 0.34), (-0.12, 0.12, -0.05, 0.05, 0.62, 0.86), bev=0.015), at=(0, -0.17, 0.18))
    d('sand', lambda q: q.box(V(-0.26, -0.165, 0), V(0.26, 0.17, 0.05), 0.015).cyl(V(0, -0.1, 0.18), 0.12, 0.12, axis=Y, seg=16))
    d('gold', lambda q: K.turned(q, [(0.17, -0.07), (0.215, -0.05), (0.215, 0.05), (0.17, 0.07)], V(0, 0, 0.48), axis=Y, seg=24).cyl(V(0.235, 0, 0.48), 0.028, 0.05, axis=X, seg=8))
    d('white', lambda q: q.cyl(V(0, -0.068, 0.48), 0.168, 0.012, axis=Y, seg=24))
    d('black', lambda q: [q.box(V(math.sin(a) * 0.135 - 0.008, -0.08, 0.48 + math.cos(a) * 0.135 - 0.008), V(math.sin(a) * 0.135 + 0.008, -0.073, 0.48 + math.cos(a) * 0.135 + 0.008)) for a in (PI * k / 6 for k in range(12))] and q.box(V(-0.009, -0.084, 0.47), V(0.009, -0.075, 0.59)).box(V(-0.085, -0.084, 0.472), V(0.01, -0.075, 0.49)))
    d('roof', lambda q: q.prism([V(-0.2, -0.13, 0.84), V(0.2, -0.13, 0.84), V(0, -0.13, 1.08)], V(0, 0.22, 0)))
    wd = worm(d, ((0, 0.03, 0.9), (0, -0.08, 0.91), (0, -0.19, 0.93)), 0.04)
    wd('blue', lambda q: [q.prism([V(-0.015, 0, 0.06), V(0.015, 0, 0.06), V(t * 0.7 + 0.01, 0.01, 0.14), V(t * 0.7 - 0.01, 0.01, 0.14)], V(0, 0.01, 0)) for t in (-0.06, 0, 0.06)])
    wd('orange', lambda q: q.cyl(V(0, -0.095, -0.0), 0.022, 0.07, axis=-Y, r2=0.003, seg=7))
    # right, below: today's special is chips
    p, d = nook(4, 0, 'restaurant', 'wood_b', 0, (0.28, 0.17), 0.36, lambda q: q.cyl(V(0, -0.06, 0.165), 0.13, 0.33, seg=18, bev=0.01), at=(0, -0.17, 0.18))
    d('white', lambda q: q.cyl(V(0, -0.06, 0.335), 0.2, 0.02, seg=20).cyl(V(0, -0.06, 0.29), 0.2, 0.09, r2=0.195, seg=20))
    d('beam_b', lambda q: [q.tube([V(0.05 * math.sin(k * 2.4), -0.06 + 0.05 * math.cos(k * 2.4), 0.36 + 0.012 * k), V(0.05 * math.sin(k * 2.4) + 0.04, -0.06 + 0.05 * math.cos(k * 2.4), 0.39 + 0.012 * k), V(0.05 * math.sin(k * 2.4) + 0.02, -0.03 + 0.05 * math.cos(k * 2.4), 0.41 + 0.012 * k)], [0.012] * 3, seg=4) for k in range(7)])
    worm(d, ((-0.12, 0.12, 0.02), (-0.22, 0.12, 0.1), (-0.24, 0.05, 0.3), (-0.2, 0.0, 0.46)), 0.042, (0.8, -0.6))('red', lambda q: q.blob(V(0, -0.045, -0.055), (0.05, 0.03, 0.03), seg=8, rings=5))
    worm(d, ((0.12, 0.14, 0.02), (0.22, 0.13, 0.1), (0.24, 0.07, 0.34), (0.2, 0.03, 0.55)), 0.042, (-0.7, -0.7))('white', lambda q: q.cyl(V(0, 0, 0.075), 0.045, 0.06, seg=12).blob(V(0, 0, 0.12), (0.065, 0.065, 0.035), seg=10, rings=6))
    d('red', lambda q: q.box(V(-0.29, 0.1, 0.78), V(0.29, 0.13, 0.94), 0.01).box(V(-0.27, 0.1, 0), V(-0.25, 0.12, 0.8)).box(V(0.25, 0.1, 0), V(0.27, 0.12, 0.8)))
    d.w('white', 'DE SPAANDER', (0, 0.099, 0.86), 0.058, spacing=1.0)
    # left: bedtime, in a matchbox
    p, d = nook(0, 1, 'matchbox_bed', 'blue', 0, (0.29, 0.17), 0.24, lambda q: boxes(q, (-0.29, 0.29, -0.17, 0.17, 0, 0.03), (-0.29, 0.29, -0.17, -0.15, 0, 0.24), (-0.29, 0.29, 0.15, 0.17, 0, 0.24), (-0.29, -0.27, -0.17, 0.17, 0, 0.36), (0.27, 0.29, -0.17, 0.17, 0, 0.2)), at=(0.0, -0.17, 0.18))
    d('cloth', lambda q: K.sb(q, -0.13, 0.27, -0.15, 0.15, 0.1, 0.25, 0.04))
    d('yellow', lambda q: q.cyl(V(0, -0.166, 0.16), 0.13, 0.012, axis=Y, seg=16))
    d('white', lambda q: K.sb(q, -0.265, -0.13, -0.13, 0.13, 0.14, 0.24, 0.04))
    for y, z, hat in ((-0.07, 0.3, 'teal'), (0.07, 0.31, 'pink')):
        worm(d, ((0.1, y, 0.2), (-0.05, y, 0.24), (-0.16, y, z)), 0.036, (0.7, -0.7), eyes='shut' if hat == 'teal' else 'open')(hat, lambda q: q.cyl(V(0, 0.01, 0.08), 0.058, 0.09, r2=0.012, seg=10).blob(V(0, 0.01, 0.135), (0.02,) * 3, seg=6, rings=4))
    d('wood', lambda q: q.cyl(V(0.17, 0.13, 0.45), 0.018, 0.9, seg=6))
    d('red', lambda q: q.blob(V(0.17, 0.13, 0.93), (0.035, 0.035, 0.055), seg=9, rings=6))
    d('lamp', lambda q: q.blob(V(0.17, 0.13, 1.0), (0.02, 0.02, 0.04), seg=7, rings=5))
    # left, below: an artist. He made half of the leaves on the clock
    p, d = nook(0, 0, 'sculptor', 'wood_b', 0.1, (0.18, 0.17), 0.3, lambda q: q.box(V(-0.14, -0.165, 0), V(0.14, 0.165, 0.3), 0.012), at=(0, -0.165, 0.18))
    d('case_c', lambda q: K.blend(q, [(V(0, 0, 0.38), (0.1, 0.07, 0.07)), (V(0, 0, 0.53), (0.07, 0.07, 0.08))], 0.04).cyl(V(0, -0.1, 0.53), 0.022, 0.09, axis=-Y, r2=0.004, seg=7))
    worm(d, ((-0.02, 0.1, 0.02), (-0.2, 0.1, 0.05), (-0.3, 0.05, 0.25), (-0.26, -0.02, 0.5)), 0.042, (0.8, -0.6))('plum', lambda q: q.blob(V(0.01, 0, 0.055), (0.07, 0.065, 0.025), seg=10, rings=5).cyl(V(0.01, 0, 0.085), 0.006, 0.03, seg=4))
    r = random.Random(5)
    d('beam_b', lambda q: [K.torus(q, V(r.uniform(-0.3, 0.2), r.uniform(-0.2, -0.17), 0.03), 0.025, 0.008, axis=V(r.uniform(-1, 1), 1, 0.3), seg=8, ring=4, a0=0, a1=270) for _ in range(6)])
    # behind the boards: they hold auditions as well
    p, d = nook(1, 0, 'worm_stage', 'shelf_b', -0.36, (0.32, 0.17), 0.2, lambda q: q.box(V(-0.32, -0.17, 0), V(0.32, 0.17, 0.2), 0.012), at=(-0.19, -0.17, 0.18))
    d('cloth', lambda q: [q.tube([V(s * (0.31 - 0.045 * k), 0.13 - 0.02 * (k % 2), 0.2), V(s * (0.31 - 0.03 * k), 0.13 - 0.02 * (k % 2), 0.55), V(s * (0.3 - 0.07 * k), 0.12, 0.9)], [0.03, 0.026, 0.02], seg=6) for s in (-1, 1) for k in range(4)])
    d('gold', lambda q: q.cyl(V(0, 0.12, 0.92), 0.02, 0.7, axis=X, seg=7).blob(V(-0.36, 0.12, 0.92), (0.035,) * 3, seg=8, rings=6).blob(V(0.36, 0.12, 0.92), (0.035,) * 3, seg=8, rings=6))
    wd = worm(d, ((0.05, 0.03, 0.22), (-0.04, 0.0, 0.32), (0.03, -0.02, 0.45), (0.0, -0.05, 0.6)), 0.055, (0.3, -1), eyes='shut')
    wd('orange', lambda q: q.cyl(V(0, -0.1, -0.005), 0.026, 0.09, axis=-Y, r2=0.003, seg=7))
    d('paper', lambda q: [q.prism([V(s * 0.04, 0.01, 0.42), V(s * 0.26, 0.03, 0.56), V(s * 0.24, 0.03, 0.46), V(s * 0.25, 0.03, 0.38), V(s * 0.17, 0.02, 0.36)], V(0, 0.012, 0)) for s in (-1, 1)])
    d('shelf_b', lambda q: q.cyl(V(-0.19, -0.12, 0.17), 0.1, 0.1, axis=Y, seg=14))
    d.w('white', 'KOEK', (0.13, -0.171, 0.1), 0.09)
    p, d = nook(1, 0, 'worm_jury', 'red', 0.4, (0.34, 0.17), 0.24, lambda q: q.box(V(-0.34, -0.17, 0), V(0.34, 0.0, 0.24), 0.01), turn=-12, deep=0.36, at=(-0.11, -0.17, 0.18))
    d('beam_b', lambda q: q.box(V(-0.35, -0.18, 0.23), V(0.35, 0.01, 0.255), 0.004))
    for k, x in enumerate((-0.22, 0.0, 0.22)):
        wd = worm(d, ((x + 0.04, 0.12, 0.02), (x - 0.02, 0.11, 0.2), (x, 0.08, 0.36 + 0.02 * (k % 2))), 0.042, ((0.2, 0, -0.2)[k], -1))
        wd(('grey', 'black', 'plum')[k], top_hat if k == 1 else (lambda q: q.blob(V(0, 0.01, 0.06), (0.06, 0.055, 0.035), seg=9, rings=6)))
        d(('paper', 'yellow', 'paper')[k], lambda q: q.box(V(x - 0.06, -0.12, 0.255), V(x + 0.06, -0.105, 0.38), 0.003))  # noqa: B023
        d.w('black', '474'[k], (x, -0.121, 0.318), 0.09)
    # the bookworm
    p, d = nook(3, 0, 'bookworm', 'plum', 0.0, (0.5, 0.17), 0.3, lambda q: boxes(q, (-0.5, 0.5, -0.17, 0.17, 0, 0.03), (-0.5, 0.5, -0.17, 0.17, 0.17, 0.2), (-0.5, -0.47, -0.17, 0.17, 0, 0.2)), at=(0.36, -0.17, 0.18))
    d('paper', lambda q: q.box(V(-0.47, -0.15, 0.03), V(0.48, 0.15, 0.17), 0))
    d('gold', lambda q: q.cyl(V(0.36, -0.14, 0.17), 0.1, 0.06, axis=Y, seg=16))
    d('green', lambda q: boxes(q, (-0.52, -0.2, 0.06, 0.12, 0.2, 0.96), (-0.17, -0.0, 0.05, 0.13, 0.2, 0.84), bev=0.01))
    d('cloth', lambda q: boxes(q, (0.02, 0.18, 0.04, 0.14, 0.2, 1.02), bev=0.01) and K.sb(K.sb(q, -0.38, -0.12, -0.14, 0.04, 0.2, 0.32, 0.04), -0.38, -0.12, 0.0, 0.06, 0.2, 0.55, 0.03))
    d('blue', lambda q: boxes(q, (0.2, 0.34, 0.05, 0.13, 0.2, 0.9), bev=0.01))
    wd = worm(d, ((-0.02, -0.1, 0.23), (-0.12, -0.08, 0.35), (-0.25, -0.06, 0.4), (-0.25, -0.07, 0.6)), 0.052, (0.35, -1))
    wd('black', lambda q: [K.torus(q, V(e * 0.027, -0.066, 0.02), 0.026, 0.005, axis=Y, seg=10, ring=4) for e in (-1, 1)])
    d('white', lambda q: q.prism([V(-0.22, -0.16, 0.38), V(-0.1, -0.13, 0.4), V(-0.09, -0.12, 0.52), V(-0.21, -0.15, 0.5)], V(0, 0.02, 0)).prism([V(-0.1, -0.13, 0.4), V(0.02, -0.15, 0.39), V(0.03, -0.14, 0.51), V(-0.09, -0.12, 0.52)], V(0, 0.02, 0)))

    d('lamp', lambda q: q.lathe([(0.1, 0.72), (0.05, 0.82), (0.0, 0.82)], V(0.43, -0.05, 0), seg=12))
    d('gold', lambda q: q.cyl(V(0.43, -0.05, 0.47), 0.012, 0.56, seg=6).cyl(V(0.43, -0.05, 0.21), 0.06, 0.02, seg=12))
    # lost property
    p, d = nook(1, 1, 'lost_property', 'wood', 0.0, (0.52, 0.17), 0.3, lambda q: q.box(V(-0.52, -0.17, 0), V(0.52, 0.0, 0.3), 0.015), at=(-0.4, -0.17, 0.18))
    d.w('trim', 'GEVONDEN', (0.1, -0.171, 0.15), 0.12)
    worm(d, ((-0.2, 0.12, 0.02), (-0.12, 0.1, 0.2), (-0.2, 0.08, 0.4), (-0.18, 0.05, 0.56)), 0.052, (0.2, -1))('navy', lambda q: q.cyl(V(0, 0, 0.065), 0.055, 0.04, seg=12).blob(V(0, -0.05, 0.05), (0.045, 0.035, 0.008), seg=8, rings=4))
    d('red', lambda q: K.turned(q, [(0.02, 0), (0.11, 0.0), (0.13, 0.02), (0.13, 0.04), (0.1, 0.03)], V(0.05, 0.1, 0.42), axis=V(0, -1, 0.2), seg=18))
    d('black', lambda q: [q.cyl(V(0.05 + a, 0.075, 0.42 + b), 0.016, 0.02, axis=Y, seg=7) for a in (-0.035, 0.035) for b in (-0.035, 0.035)])
    d('gold', lambda q: q.cyl(V(0.33, 0.1, 0.44), 0.16, 0.03, axis=V(0.1, -1, 0.2), seg=24))
    d.w('trim', '7', (0.33, 0.082, 0.44), 0.17)
    d('steel', lambda q: q.lathe([(0.075, 0.3), (0.08, 0.31), (0.06, 0.44), (0.0, 0.46)], V(-0.36, -0.06, 0), seg=14))
    d('pink', lambda q: K.torus(q, V(0.17, -0.07, 0.315), 0.045, 0.014, seg=14, ring=5))
    # the doctor sees a worm with a knot in it
    p, d = nook(3, 1, 'doctor', 'white', 0.0, (0.46, 0.17), 0.24, lambda q: K.sb(q, -0.46, 0.16, -0.13, 0.13, 0.14, 0.24, 0.04), at=(-0.15, -0.17, 0.18))
    d('steel', lambda q: [q.cyl(V(x, y, 0.08), 0.016, 0.16, seg=6) for x in (-0.4, 0.1) for y in (-0.1, 0.1)] and q.cyl(V(-0.15, -0.12, 0.18), 0.11, 0.1, axis=Y, seg=14))
    worm(d, ((-0.42, 0.0, 0.3), (-0.3, -0.04, 0.32), (-0.16, 0.05, 0.42), (-0.1, -0.02, 0.54), (-0.22, -0.07, 0.52), (-0.24, 0.03, 0.38), (-0.12, 0.05, 0.31), (0.0, 0.0, 0.36), (0.02, -0.05, 0.5)), 0.05, (-0.2, -1), m='worm_b')
    worm(d, ((0.18, 0.1, 0.02), (0.34, 0.08, 0.06), (0.4, 0.04, 0.3), (0.34, 0.0, 0.56)), 0.055, (-0.7, -0.8))('steel', lambda q: q.cyl(V(0, -0.055, 0.075), 0.03, 0.012, axis=Y, seg=10).cyl(V(0, 0, 0.05), 0.07, 0.015, seg=12))
    d('red', lambda q: boxes(q, (0.2, 0.28, 0.13, 0.15, 0.72, 0.96), (0.12, 0.36, 0.13, 0.15, 0.8, 0.88)))
    # line 7
    p, d = nook(2, 0, 'worm_metro', 'yellow', -0.12, (0.56, 0.17), 0.42, lambda q: [q.box(V(x - 0.26, -0.14, 0.07), V(x + 0.26, 0.14, 0.2), 0.03).box(V(x - 0.26, -0.14, 0.36), V(x + 0.26, 0.14, 0.43), 0.03) for x in (-0.29, 0.29)], at=(0, -0.17, 0.2))
    d('blue', lambda q: [q.box(V(x - 0.255, -0.135, 0.2), V(x + 0.255, 0.135, 0.36), 0) for x in (-0.29, 0.29)] and q.box(V(-0.12, -0.165, 0.08), V(0.12, -0.05, 0.32), 0.02))
    d('lamp', lambda q: [q.box(V(x - 0.07, -0.139, 0.22), V(x + 0.07, -0.13, 0.34), 0) for x in (-0.44, -0.24, 0.2, 0.4)])
    d('black', lambda q: [q.cyl(V(x, y, 0.06), 0.06, 0.04, axis=Y, seg=12) for x in (-0.44, -0.16, 0.16, 0.44) for y in (-0.12, 0.12)])
    d.w('trim', '7', (-0.17, -0.142, 0.135), 0.1)
    d.w('trim', '7', (0.42, -0.142, 0.135), 0.1)
    d('wood_b', lambda q: [q.cyl(V(x, 0.12, 0.5), 0.022, 1.0, seg=7) for x in (-0.4, 0.52)])
    d('blue', lambda q: q.box(V(-0.46, 0.09, 0.78), V(0.58, 0.14, 1.0), 0.015))
    d.w('white', 'LIJN 7 · SPINT', (0.06, 0.089, 0.89), 0.095)
    d('lamp', lambda q: [q.blob(V(x, 0.06, 0.74 - 0.05 * math.sin(PI * (x + 0.46) / 1.04)), (0.026,) * 3, seg=7, rings=5) for x in K.span(-0.4, 0.52, 6)])
    worm(d, ((0.72, 0.1, 0.05), (0.78, 0.08, 0.15), (0.7, 0.05, 0.3), (0.73, 0.0, 0.46)), 0.045, (-0.7, -0.7))('red', top_hat)
    for x in (-0.44, 0.4):
        d('worm', lambda q: q.blob(V(x, -0.14, 0.27), (0.04, 0.02, 0.045), seg=9, rings=6))  # noqa: B023
        d('black', lambda q: q.blob(V(x - 0.014, -0.16, 0.285), (0.006,) * 3, seg=5, rings=4).blob(V(x + 0.014, -0.16, 0.285), (0.006,) * 3, seg=5, rings=4))  # noqa: B023
    # behind it all: the bird they need. The wren found an egg in her nest, and does her best
    p, d = nook(2, 1, 'cuckoo_chick', 'chick', -0.2, (0.42, 0.2), 0.9, lambda q: K.blend(q, [(V(0, 0.02, 0.4), (0.3, 0.24, 0.3)), (V(0, -0.0, 0.78), (0.23, 0.2, 0.2))], 0.05), deep=0.36, at=(0, -0.2, 0.42))
    d('owl_b', lambda q: q.blob(V(0, -0.1, 0.42), (0.21, 0.17, 0.22), seg=14, rings=9).cyl(V(0, -0.2, 0.42), 0.12, 0.12, axis=Y, seg=14))
    d('orange', lambda q: K.turned(q, [(0.02, 0), (0.1, 0.05), (0.17, 0.13), (0.155, 0.13), (0.09, 0.075), (0.02, 0.05)], V(0, -0.12, 0.8), axis=V(0.35, -1, 0.5), seg=18))
    d('red', lambda q: q.cyl(V(0.035, -0.225, 0.852), 0.115, 0.012, axis=V(0.35, -1, 0.5), seg=16))
    d('white', lambda q: [q.blob(V(e * 0.12, -0.1, 0.92), (0.055, 0.04, 0.06), seg=10, rings=7) for e in (-1, 1)])
    d('black', lambda q: [q.blob(V(e * 0.12 + 0.01, -0.137, 0.925), (0.026, 0.012, 0.03), seg=8, rings=5) for e in (-1, 1)] and [q.tube([V(0.02 * t, 0.0, 0.96), V(0.05 * t, 0.02, 1.05), V(0.1 * t, 0.05, 1.08)], [0.014, 0.01, 0.004], seg=5) for t in (-1, 0, 1)])
    rr = random.Random(12)

    def twigs(q):
        for k in range(46):
            a, zz = rr.uniform(0, 2 * PI), rr.uniform(0.02, 0.26)
            e, t = V(math.cos(a), math.sin(a) * 0.68, 0), V(-math.sin(a), math.cos(a) * 0.68, rr.uniform(-0.25, 0.25))
            o = e * (0.32 + zz * 0.4) + Z * zz
            q.tube([o - t * 0.2, o + e * 0.03, o + t * 0.2], [0.014, 0.02, 0.012], seg=4)
    d('wood_b', twigs)
    d('paper', lambda q: q.prism([V(0.72 * math.cos(t), 0.17, 1.4 + 0.17 * math.sin(t)) for t in (2 * PI * k / 24 for k in range(24))], V(0, 0.03, 0)).prism([V(0.05, 0.175, 1.25), V(0.2, 0.175, 1.25), V(0.03, 0.175, 1.1)], V(0, 0.02, 0)))
    d.w('cloth', 'KOEKOEK!', (0, 0.169, 1.4), 0.16, fat=0.006)
    fr, v0, hw = HOLES[2, 1]
    p, d = birdie('wren', 'wren', V((fr @ V(0.56, 0, 0)).x, C0 + 0.36, v0 + GAP), -38, 1.0, BEAM[2, 1], base=0.36, wings=((-0.13, -0.12, 0.3), (0.17, 0.04, 0.14)), nod=-14, at=(0, -0.172, 0.18), n=-Y)
    spool(d, 0.36, 'pink')
    hd(d, 'worm_b', lambda q: q.tube([V(-0.05, -0.17, -0.05), V(0.0, -0.165, -0.02), V(0.05, -0.17, -0.05)], [0.012] * 3, seg=5))


LAYERS = (the_cow, jury, on_the_hand, balcony_life, queue, shelf_things, hedgehog_cone, on_the_wall, on_top, inside, attic, deck, holiday, farmhouse, woodworms)
for fn in LAYERS:
    fn()

def lighter(ratio=0.48, least=420):
    """Animals, burrows and birds have more faces than anybody can see at their size: they lose some of them where it's smoothest."""
    names = {'cow', 'patch', 'chick', 'cat', 'mouse', 'mole', 'piglet', 'frog', 'hedgehog', 'beaver', 'raccoon', 'dog', 'rabbit', 'hen', 'owl', 'cuckoo', 'pigeon', 'bat', 'blue', 'duck', 'worm', 'worm_b', 'muzzle', 'spine', 'mud'}
    n = 0
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or not o.data.materials or o.data.materials[0].name not in names or len(o.data.polygons) * 2 < least:
            continue
        a = len(o.data.polygons)
        m = o.modifiers.new('lighter', 'DECIMATE')
        m.ratio = ratio
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier='lighter')
        n += a - len(o.data.polygons)
    return n


# ===================================================================== put together =====================================================================
K.fewer_shades(K.FAMILIES + (('white', 'paper'), ('mask', 'dark'), ('brass', 'gold')))
B.join()
print('faces nobody sees:', K.cull_hidden(), 'and too many:', lighter())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.64, edge=0.13, grime=0.08, base=0.95, decal_ao=0.35,
                   grain={'case': ((9, 9, 1.2), 0.14), 'case_b': ((1.5, 9, 9), 0.12), 'case_c': ((6, 6, 6), 0.08), 'shelf': ((1.0, 12, 12), 0.16), 'shelf_b': ((3, 9, 9), 0.12), 'log': ((1.0, 9, 14), 0.2), 'beam': ((1.2, 10, 12), 0.14), 'wall': ((14, 14, 0.9), 0.08), 'wood': ((9, 9, 2), 0.12), 'wood_b': ((9, 9, 2), 0.12)})
    print('meshes saved:', K.mix_colours(ROOT, 'cuckooclock'))
B.save(ROOT, 'cuckooclock')
