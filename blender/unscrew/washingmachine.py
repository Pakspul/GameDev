"""The washing machine for Unscrew's realism mode. The odd socks were never lost: they live in the washing machine, and today the other half
of a pair comes looking.

A front-loader as high as a house, in a slice of a bright utility room. In its drum a village of knitted houses, in its sides flats with
balconies, under its lid an attic, and behind it what nobody has hoovered since it was put there. Nothing is static: the floor and the
ground under it come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/washingmachine.blend and exports games/unscrew/real/washingmachine.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/washingmachine.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, outwards, or down from the foundation:
  * the machine comes off from the outside in: panels, what lives behind them, the tub, the drum, and then the village;
  * the drum's shells have their screws outwards, under the tub's, and the tub's look at the side panels;
  * what stands on the drum's streets looks out through the porthole, or up.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
import unscrew_rooms as R  # noqa: E402
from unscrew_kit import Fine, Shape, at_, bx, decal, facing, into, place, solid  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(7702)
PI, GAP = math.pi, 0.007
V, X, Y, Z = R.V, R.X, R.Y, R.Z
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'shell': ('#f3efe6', 0.5), 'shell_b': ('#d9d5cb', 0.5), 'dash': ('#3f5f70', 0.55), 'port': ('#d3dade', 0.32, 0.55), 'glass': ('#a9dbe6', 0.12, 0, 0, 0.3), 'gasket': ('#59636b', 0.85), 'tub': ('#b7c7cc', 0.6), 'drum': ('#c5ced2', 0.38, 0.45), 'hole': ('#7b888f', 0.7), 'knob': ('#ef7d3c', 0.5),
    'tile_a': ('#f6efdc', 0.5), 'tile_b': ('#7fc0b4', 0.5), 'joint': ('#b9b3a4', 0.9), 'plaster': ('#fbe3b4', 0.95), 'wtile': ('#8fcdbf', 0.45), 'wtile_b': ('#a6dacd', 0.45), 'grout': ('#eef4ee', 0.9), 'brick': ('#cf6f4e', 0.95), 'brick_b': ('#bb5d3f', 0.95), 'brick_c': ('#e0886a', 0.95), 'mortar': ('#ecd9c2', 0.95), 'paving': ('#c9c2b4', 0.95), 'paving_b': ('#b5ad9d', 0.95),
    'board': ('#f2c14e', 0.9), 'board_b': ('#fbeec8', 0.9), 'iron': ('#e2574c', 0.45), 'iron_b': ('#b93d38', 0.5), 'towel': ('#6db3d9', 0.95), 'towel_b': ('#f7f4ea', 0.95), 'carpet': ('#d8433f', 0.95),
    'slab': ('#cfc8bb', 0.95), 'soil': ('#a9764c', 0.95), 'soil_b': ('#93643f', 0.95), 'soil_c': ('#c08f62', 0.95), 'rock': ('#b3aaa0', 0.9), 'pipe': ('#c9774a', 0.45, 0.4), 'pipe_b': ('#8fa3ab', 0.45, 0.4), 'water': ('#5db4d4', 0.12), 'foam': ('#fdfdfb', 0.8), 'steam': ('#ffffff', 0.95),
    's_red': ('#e0483e', 0.95), 's_white': ('#fbf5e8', 0.95), 's_blue': ('#3f7fc1', 0.95), 's_yellow': ('#f5c13c', 0.95), 's_green': ('#5fa858', 0.95), 's_pink': ('#f08fa8', 0.95), 's_teal': ('#2f9c95', 0.95), 's_grey': ('#8c9096', 0.95), 's_orange': ('#f08a3c', 0.95), 's_plum': ('#87508f', 0.95), 's_navy': ('#39476b', 0.95),
    'black': ('#2b2a2e', 0.5), 'rubber': ('#4d4a4c', 0.8), 'dark': ('#4a4f55', 0.7), 'white': ('#fbf8f0', 0.7), 'wood': ('#d7a565', 0.8), 'wood_b': ('#a9743f', 0.85), 'wicker': ('#d9ab6a', 0.9), 'steel': ('#cdd5d9', 0.3, 0.6), 'brass': ('#e0b04c', 0.32, 0.65), 'red': ('#d8433f', 0.5), 'yellow': ('#f5c13c', 0.55), 'green': ('#5c9b52', 0.85), 'leaf': ('#79b45c', 0.9), 'blue': ('#3f7fc1', 0.55), 'paper': ('#fdf8ea', 0.9), 'card': ('#cfa06c', 0.95), 'leather': ('#9a5a3a', 0.6),
    'lamp': ('#ffe2a0', 0.4, 0, 1.0), 'digit': ('#7dffc4', 0.4, 0, 1.0), 'window': ('#ffd98a', 0.5, 0, 0.55), 'duck': ('#ffd23f', 0.45), 'beak': ('#f07f2e', 0.5), 'shark': ('#6d8aa3', 0.9), 'pale': ('#eef0ea', 0.9), 'pink': ('#f3a9b0', 0.7), 'vole': ('#a8794f', 0.9), 'vole_b': ('#8a5f3d', 0.9), 'belly': ('#efdcbc', 0.9), 'dust': ('#b9b2ab', 1.0), 'dust_b': ('#d6d0c8', 1.0), 'cork': ('#d0a06a', 0.95), 'circuit': ('#3f8a5c', 0.6), 'concrete': ('#a8a59c', 0.95),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
R.KINDS['vole'] = ('vole', 'small', (0.044, 0.038, 0.036), 'thin')


def quick_parent(obj, parent):
    """K.link_parent() without a scene update for each piece: that took two thirds of the build. Everything here stands loose until it gets its parent."""
    if obj.parent or parent.parent:
        return slow_parent(obj, parent)
    m = obj.matrix_basis.copy()
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_basis.inverted()
    obj.matrix_basis = m
    return obj


def fewer_faces(sh, center, radii, seg=16, rings=8, shape=None):
    """Shape.blob() with no more faces than its size needs: there are a thousand little ones."""
    r = max(radii)
    seg = min(seg, 6 if r < 0.03 else 8 if r < 0.06 else 10 if r < 0.12 else 14 if r < 0.2 else 24)
    return full_blob(sh, center, radii, seg, min(rings, max(4, round(seg * 0.6))), shape)


def round_as(r):
    """How many sides something round needs at radius r."""
    return 6 if r < 0.025 else 8 if r < 0.06 else 10 if r < 0.1 else 14 if r < 0.2 else 18 if r < 0.35 else 99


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


# ===================================================================== the plan =====================================================================
# -y is the front. The machine stands in the middle, the wall of the room on the left, the ironing board in front.
GX0, GX1, GY0, GY1 = -4.5, 4.4, -3.5, 3.4
G0, G1, GR, FZ = 0.25, 0.5, 1.4, 1.6
ZF = FZ + GAP
LX, WT, TH = -3.35, 4.7, 0.16                    # the wall: its face, its top, and how thick a layer is
OUT = -2 * TH - 0.006
CX, CZ, HX = 0.2, 3.95, 2.1                      # the machine: the middle of its drum, half its width
Y0, Y1 = -0.7, 2.1                               # its front and its back
Z0, Z1, ZT = 1.956, 6.4, 6.6                     # its panels, and its top
ZA = 5.847                                       # the attic
FLOOR, SOIL, SLAB, TOP, ATTIC, WALLS = {}, {}, {}, {}, {}, {}
LEFT = R.Wall('y', LX)


# These hide no screw: with one under everything, the hidden ones push those underneath the ground out of the most difficult levels
LOOSE = {'knitting_granny', 'yarn', 'dial_operator', 'button_stack', 'banker', 'counterweight', 'drummer', 'mayor', 'street_lamp', 'shock_absorber', 'motor', 'pump', 'lint_sheep', 'lint_shepherd', 'shop_counter', 'darner', 'softener',
         'lookout', 'line_prop', 'measured_sock', 'clerk', 'stilt_walker', 'sweeper', 'plug', 'dust_bunny', 'lost_comb', 'queue_second', 'iron_hull', 'peg_basket', 'dustbin', 'newcomer', 'captain', 'window_cleaner', 'mitten', 'first_yarn'}


def mesh_(q):
    me = bpy.data.meshes.new('tmp')
    q.bm.to_mesh(me)
    q.bm.free()
    return me


def on(host, name, m, c, half, h, look, turn=0.0, **k):
    k.setdefault('gap', GAP)
    return K.thing(B, name, m, c, half, h, look, None if name in LOOSE else host, turn, **k)


def stand(name, m, x, y, half, h, look, turn=0.0, **k):
    return on(R.host_at(FLOOR, x, y), name, m, V(x, y, ZF), half, h, look, turn, **k)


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


def badge(host, fr, k=1.0):
    """The maker's: a raccoon, who washes everything he eats."""
    P = lambda m, *b: deco(host, m, into(Shape(), lambda q: [q.blob(V(*c), v, seg=sg, rings=6) for c, v, sg in b], fr @ Matrix.Scale(k, 4)))  # noqa: E731
    deco(host, 'dash', into(Shape(), lambda q: q.cyl(V(0, 0, 0.012), 0.6, 0.03, seg=36, bev=0.008), fr @ Matrix.Scale(k, 4)))
    P('pipe_b', ((0, -0.04, 0.03), (0.38, 0.33, 0.05), 24), ((-0.33, -0.12, 0.03), (0.12, 0.1, 0.04), 10), ((0.33, -0.12, 0.03), (0.12, 0.1, 0.04), 10))
    deco(host, 'pipe_b', into(Shape(), lambda q: [q.prism([V(e * 0.36, 0.44, 0.02), V(e * 0.34, 0.08, 0.02), V(e * 0.1, 0.24, 0.02)], Z * 0.035, 0.01) for e in (-1, 1)], fr @ Matrix.Scale(k, 4)))
    P('white', ((0, -0.18, 0.05), (0.18, 0.14, 0.05), 16), ((-0.16, 0.13, 0.05), (0.13, 0.05, 0.03), 12), ((0.16, 0.13, 0.05), (0.13, 0.05, 0.03), 12))
    P('black', ((-0.19, 0.0, 0.05), (0.17, 0.115, 0.04), 14), ((0.19, 0.0, 0.05), (0.17, 0.115, 0.04), 14), ((0, -0.13, 0.09), (0.055, 0.04, 0.03), 10))
    P('white', ((-0.14, 0.03, 0.08), (0.05, 0.055, 0.025), 10), ((0.14, 0.03, 0.08), (0.05, 0.055, 0.025), 10))
    P('black', ((-0.13, 0.025, 0.1), (0.024, 0.03, 0.015), 7), ((0.13, 0.025, 0.1), (0.024, 0.03, 0.015), 7))


def circ(r, a, y):
    """A point of the drum: r from its axis, a degrees up from the right."""
    return V(CX + r * math.cos(a * PI / 180), y, CZ + r * math.sin(a * PI / 180))


def button(d, m, o, n, r=0.15, h=0.05, thread='black'):
    """A button: what a sock wears, and what holds a screw."""
    o, n = V(*o), V(*n)
    d(m, lambda q: q.cyl(o - n * (h / 2), r, h, axis=n, seg=20, bev=0.012))


# ===================================================================== the socks =====================================================================
# main colour, cuff with heel and toe, stripes (or None)
STYLE = {
    'twin': ('s_red', 's_white', 's_white'), 'gent': ('s_grey', 's_navy', None), 'sport': ('s_white', 's_white', 's_blue'), 'bee': ('s_yellow', 's_navy', 's_navy'), 'mint': ('s_teal', 's_pink', None),
    'candy': ('s_pink', 's_white', 's_plum'), 'frog': ('s_green', 's_yellow', None), 'plum': ('s_plum', 's_yellow', 's_pink'), 'sea': ('s_blue', 's_white', 's_white'), 'carrot': ('s_orange', 's_green', None), 'granny': ('s_plum', 's_grey', 's_grey'), 'school': ('s_navy', 's_red', 's_yellow'),
}


def tube_at(path, u):
    """The middle and the radius of a body [(point, r)] at height share u."""
    k = u * (len(path) - 1)
    i = min(int(k), len(path) - 2)
    return path[i][0].lerp(path[i + 1][0], k - i), path[i][1] + (path[i + 1][1] - path[i][1]) * (k - i)


def sock(style, arms=((-0.2, -0.08, 0.3), (0.2, -0.08, 0.3)), eyes='open', turn=0.0, nod=0.0, smile=True):
    """A sock that stands on its cuff, 0.72 high to the top of its heel, looking to -y with its toe. Returns look(shape) for the body and
    bits(d) for the rest, like R.critter(). turn and nod move the head, in degrees."""
    main, trim, band = STYLE[style]
    neck = V(0, 0.03, 0.5)
    H = Matrix.Translation(neck) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(nod), 4, 'X') @ Matrix.Translation(-neck)

    def look(q):
        q.lathe([(0.13, 0.05), (0.122, 0.16), (0.118, 0.3), (0.128, 0.48), (0.1, 0.57)], V(0, 0.03, 0), seg=12)
        into(q, lambda s: rope(s, *K.flowing([V(0, 0.09, 0.58), V(0, -0.02, 0.6), V(0, -0.14, 0.59), V(0, -0.235, 0.57)], [0.12, 0.133, 0.122, 0.105], 2), seg=12), H)
        for s, a in zip((-1, 1), arms):
            u, v = V(s * 0.1, 0.02, 0.38), Vector(a)
            rope(q, [u, u.lerp(v, 0.55) - Z * 0.02, v], [0.035, 0.03, 0.028], seg=6)

    def bits(d):
        d(trim, lambda q: q.lathe([(0.146, 0.0), (0.15, 0.09), (0.13, 0.115)], V(0, 0.03, 0), seg=12))
        d(trim, lambda q: into(q, lambda s: s.blob(V(0, 0.1, 0.59), (0.128, 0.09, 0.135), seg=12, rings=6).blob(V(0, -0.225, 0.568), (0.113, 0.115, 0.108), seg=12, rings=7), H))
        d(trim, lambda q: [q.blob(V(*a), (0.036,) * 3, seg=6, rings=4) for a in arms])
        if band:
            d(band, lambda q: [q.lathe([(r, z - 0.027), (r, z + 0.027)], V(0, 0.03, 0), seg=12) for z, r in ((0.2, 0.1265), (0.31, 0.1255), (0.42, 0.1295))])
        if eyes == 'open':
            d('white', lambda q: into(q, lambda s: [s.blob(V(e * 0.057, -0.105, 0.715), (0.05, 0.042, 0.05), seg=9, rings=6) for e in (-1, 1)], H))
            d('black', lambda q: into(q, lambda s: [s.blob(V(e * 0.055, -0.14, 0.722), (0.024, 0.016, 0.027), seg=6, rings=4) for e in (-1, 1)], H))
        elif eyes == 'shut':
            d('black', lambda q: into(q, lambda s: [s.tube([V(e * 0.055 + t, -0.115 - 0.02 * (t == 0), 0.7 - 0.012 * (t == 0)) for t in (-0.035, 0, 0.035)], [0.008] * 3, seg=4) for e in (-1, 1)], H))
        if smile:
            d('black', lambda q: into(q, lambda s: rope(s, [V(0.117 * math.sin(a), -0.225 - 0.118 * math.cos(a), 0.555 + 0.03 * a * a) for a in (-1.1, -0.55, 0, 0.55, 1.1)], 0.007, seg=3), H))
    return look, bits, H


def folk(name, style, c, turn=0.0, k=1.0, host=None, at=None, n=Z, mc=0.0, base=0.0, screw='wood', look_=0.0, **kw):
    """A sock as a part, standing at c. Its screw is on its heel, or on a button on its front (at='front')."""
    body, bits, H = sock(style, turn=look_, **kw)
    M = Matrix.Translation((0, 0, base)) @ Matrix.Scale(k, 4)
    h = base + 0.725 * k
    f = at == 'front'
    p, d = on(host, name, STYLE[style][0], c, (0.17 * k, (0.2 if f else 0.17) * k), h, lambda q: into(q, body, M), turn, mc=mc, at=(0, -0.2 * k, base + 0.32 * k) if f else (at or (0, 0.04 * k, h)), n=-Y if f else n)

    def dk(m2, fn, paint_=False, raw=False):
        return d(m2, fn if raw else (lambda q: into(q, fn, M)), paint_)
    bits(dk)
    if f:
        dk(screw, lambda q: q.cyl(V(0, -0.15, 0.32), 0.15 / max(k, 0.8), 0.1, axis=Y, seg=16, bev=0.012))
    dk.head = H
    return p, dk


def floor_folk(name, style, x, y, turn=0.0, k=1.0, **kw):
    return folk(name, style, V(x, y, ZF), turn, k, R.host_at(FLOOR, x, y), **kw)


def suitcase(d, m, c, k=1.0, turn=0.0):
    g = at_(V(*c), turn, k)
    d(m, lambda q: into(q, lambda s: s.box(V(-0.13, -0.05, 0.0), V(0.13, 0.05, 0.18), 0.018), g))
    d('brass', lambda q: into(q, lambda s: [s.box(V(a - 0.012, -0.056, 0.0), V(a + 0.012, 0.056, 0.184), 0.003) for a in (-0.08, 0.08)] and s.tube([V(-0.04, 0, 0.18), V(-0.035, 0, 0.215), V(0.035, 0, 0.215), V(0.04, 0, 0.18)], [0.01] * 4, seg=5), g))


# ===================================================================== the ground =====================================================================
def ground():
    xm, ym = -0.2, -0.05
    SLAB.update(R.slabs(B, 'slab', (GX0, xm, GX1), (GY0, ym, GY1), G0, G1))
    lo = G1 + 0.006
    hole = lambda u0, u1: (u0, u1, 0.62, 1.29)  # noqa: E731
    for x0, x1, y0, y1, den in ((GX0, xm, GY0, -0.95, (0, hole(1.3, 3.9))), (xm, GX1, GY0, -0.95, (0, hole(0.7, 3.4))), (GX0, -2.3, -0.95, 1.0, None), (2.7, GX1, -0.95, 1.0, None),
                                (GX0, xm, 1.0, GY1, (2, hole(0.6, 3.1))), (xm, GX1, 1.0, GY1, (2, hole(1.1, 3.7)))):
        a, b = x0 + 0.004 * (x0 > GX0), x1 - 0.004 * (x1 < GX1)
        c, d = y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < GY1)
        f = Fine()
        if den:
            K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], den[0], lo, GR, *den[1], 0.86, step=0.062, even=True)
        else:
            bx(a, b, c, d, lo, GR, 0.3, f)
        p = part('soil', 'soil', f)
        SOIL[x0, x1, y0, y1] = p
        for xo, s in ((GX0, -1), (GX1, 1)):
            if xo in (x0, x1):
                K.soil_face(B, p, V(xo, c if s > 0 else d, 0), Y * s, d - c, X * s, lo, GR, RND, stones=('rock',))
                for t, mc in ((0.55, 0), (-0.55, 0.2)):
                    scr(p, V(xo, (c + d) / 2 + t, 0.95), X * s, not mc, mc)
        for yo, s in ((GY0, -1), (GY1, 1)):
            if yo in (y0, y1):
                u0, u1 = den[1][:2]
                o = V(a if s < 0 else b, yo, 0)
                K.soil_face(B, p, o, X * -s, b - a, Y * s, lo, GR, RND, skip=lambda u, z: u0 - 0.15 < u < u1 + 0.15, stones=('rock',))  # noqa: B023
                scr(p, o + X * -s * (u0 - 0.35) + Z * 0.95, Y * s, min_cx=0.1)
                scr(p, o + X * -s * (b - a - 0.25) + Z * 0.95, Y * s, min_cx=0.3)
        if x1 - x0 > 2.5:
            for k in (0.25, 0.75):
                anchor(R.host_at(SLAB, x0 + (x1 - x0) * k, (y0 + y1) / 2), V(x0 + (x1 - x0) * k, (y0 + y1) / 2, G1), Z)
    # ----- the tiled floor, in nine pieces, and the path outside
    fx0 = LX + OUT - 0.012
    for y0, y1, xs in ((GY0, -1.25, (fx0, -1.35, 1.6, GX1)), (-1.25, 1.1, (fx0, -1.1, 1.5, GX1)), (1.1, GY1, (fx0, -1.35, 1.6, GX1))):
        for x0, x1 in zip(xs, xs[1:]):
            a, b = x0 + 0.004 * (x0 > fx0), x1 - 0.004 * (x1 < GX1)
            c, d = y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < GY1)
            t = part('floor', 'joint', bx(a, b, c, d, GR + 0.006, FZ, 0.5), bev=0.01)
            FLOOR[x0, x1, y0, y1] = t
            q = {'tile_a': Shape(), 'tile_b': Shape()}
            w = 0.52
            for i in range(-10, 10):
                for j in range(-10, 10):
                    r = R.clip([(i * w + 0.007, j * w + 0.007), (i * w + w - 0.007, j * w + 0.007), (i * w + w - 0.007, j * w + w - 0.007), (i * w + 0.007, j * w + w - 0.007)], a + 0.012, b - 0.012, c + 0.012, d - 0.012)
                    if len(r) > 2:
                        u0, u1, v0, v1 = min(e[0] for e in r), max(e[0] for e in r), min(e[1] for e in r), max(e[1] for e in r)
                        for g in range(2):
                            for h in range(2):
                                R.quad(q[('tile_a', 'tile_b')[(i + j) % 2]], [V(u0 + (u1 - u0) * (g + s) / 2, v0 + (v1 - v0) * (h + e) / 2, FZ + 0.003) for s, e in ((0, 0), (1, 0), (1, 1), (0, 1))], Z)
            R.paint(B, t, q)
            for yo, s in ((GY0, -1), (GY1, 1)):
                if yo in (y0, y1):
                    for u, mc in ((0.3, 0), (0.72, 0.12)):
                        scr(t, V(a + (b - a) * u, yo, 1.5), Y * s, not mc, mc)
            if x1 == GX1:
                scr(t, V(GX1, (c + d) / 2 + 0.35, 1.5), X, True)
                scr(t, V(GX1, (c + d) / 2 - 0.4, 1.5), X, min_cx=0.2)
    for x, y in ((-3.4, -1.9), (-1.9, -1.9), (0.5, -1.9), (3.0, -1.9), (-3.2, 0.3), (3.4, 0.3), (-2.9, 2.2), (-1.75, 1.9), (0.9, 1.9), (3.0, 1.7)):
        anchor(R.host_at(SOIL, x, y), V(x, y, GR), Z)
    px1 = fx0 - 0.006
    for y0, y1 in ((GY0, -1.2), (-1.2, 1.1), (1.1, GY1)):
        p = part('path', 'paving', bx(GX0, px1, y0 + 0.004 * (y0 > GY0), y1 - 0.004 * (y1 < GY1), GR + 0.006, 1.58, 0.4), bev=0.01)
        FLOOR[GX0, px1 + 0.01, y0, y1] = p
        decal(deco(p, 'dark', K.joints(Shape(), GX0, px1, y0 + 0.004, y1 - 0.004, 1.58, 0.29, 0.34, 0.008)))
        g = Shape()
        K.tufts(g, [V(px1 - 0.03, RND.uniform(y0 + 0.1, y1 - 0.1), 1.58) for _ in range(9)], RND, (0.05, 0.13), 5, 0.012)
        deco(p, 'leaf', g)
        for t, mc in ((0.45, 0), (-0.45, 0.2)):
            scr(p, V(GX0, (y0 + y1) / 2 + t, 1.49), -X, not mc, mc)
    for y in (-2.4, 0.0, 2.3):
        anchor(R.host_at(SOIL, -4.1, y), V(-4.1, y, GR), Z)


# ===================================================================== the machine: outside =====================================================================
FRONT = lambda u, z, d=0.0: (V(u, Y0 - d, z), -Y)  # noqa: E731
BACK = lambda u, z, d=0.0: (V(u, Y1 + d, z), Y)  # noqa: E731
SIDE = {s: (lambda u, z, d=0.0, s=s: (V(CX + s * (HX + d), u, z), X * s)) for s in (-1, 1)}


def pane(name, F, cells, m='shell', bev=0.012, th=TH):
    """A panel of the machine in rectangles (u0, u1, z0, z1, hole or None) that share no face; hole = (u, z, half width, half height, power)."""
    f, e = Fine(), 0.0012
    for i, (u0, u1, z0, z1, h) in enumerate(cells):
        if h:
            r = (u0 + e, u1 - e, z0 + e, z1 - e)
            big = h[2] > 0.8
            K.ringed(f, F, r, h[:4], th, 64 if big else 24, 3 if big else 2, h[4])
            K.ringed(f.px, F, r, h[:4], th, 32 if big else 16, 1, h[4])
        else:
            a, b = F(u0 + e, z0 + e)[0], F(u1 - e, z1 - e, -th)[0]
            f.box(V(min(a.x, b.x), min(a.y, b.y), z0 + e), V(max(a.x, b.x), max(a.y, b.y), z1 - e), 0, step=0.4)
    return part(name, m, f, bev=bev)


def edge(q, F, u, z0, z1, r=0.05):
    """A rounded upright edge on a panel."""
    q.tube([F(u, z0, -r * 0.8)[0], F(u, z1, -r * 0.8)[0]], [r, r], seg=12)


def machine():
    # ----- the base on its four feet
    for i, (x0, x1) in enumerate(((CX - HX - 0.02, CX - 0.004), (CX + 0.004, CX + HX + 0.02))):
        s = (-1, 1)[i]
        f = bx(x0, x1, Y0 - 0.02, Y1 + 0.02, 1.757, 1.95, 0.4)
        a, b = sorted((CX + s * 0.2, CX + s * 0.75))    # a beam in the middle, on the middle of the floor
        f.box(V(a, 0.15, ZF), V(b, 0.75, 1.7555), 0, step=0.4)
        p = part('base', 'dark', f, bev=0.02)
        anchor(R.host_at(FLOOR, CX + s * 0.48, 0.45), V(CX + s * 0.48, 0.45, FZ), Z)
        for y in (Y0 + 0.35, Y1 - 0.35):
            x = CX + s * 1.6
            deco(p, 'black', Shape().cyl(V(x, y, 1.68), 0.2, 0.146, seg=20, bev=0.02))
        scr(p, V(x1 if s > 0 else x0, 0.2, 1.853), X * s, True)
        scr(p, V(x1 if s > 0 else x0, 1.3, 1.853), X * s, min_cx=0.15)
        WALLS['base', s] = p
    # ----- the plinth with the filter's hatch
    p = pane('plinth', FRONT, ((CX - HX, CX + 0.6, Z0, 2.493, None), (CX + 0.6, CX + HX, Z0, 2.493, (CX + 1.32, 2.24, 0.46, 0.19, 5))))
    scr(p, FRONT(CX - 1.95, 2.24)[0], -Y, min_cx=0.1)
    scr(p, FRONT(CX - 0.1, 2.13)[0], -Y, True)
    R.words(B, p, 'dash', 'WASBEER 7', FRONT(CX - 1.16, 2.22, 0.002)[0], -Y, 0.2, 0.014, 0.004)
    f = solid(V(CX + 0.72, Y0 - 0.17, 1.99), V(CX + 1.92, Y0 - 0.007, 2.487), lambda q: q.box(V(CX + 0.8, Y0 - 0.1, 2.0), V(CX + 1.84, Y0 - 0.007, 2.478), 0.035))
    h = part('filter_hatch', 'shell_b', f)
    deco(h, 'knob', Shape().cyl(V(CX + 1.32, Y0 - 0.12, 2.24), 0.17, 0.1, axis=Y, seg=24, bev=0.02))
    scr(h, V(CX + 1.32, Y0 - 0.17, 2.24), -Y, True)
    decal(deco(h, 'dash', K.letters(Shape(), 'PLUIS', facing(V(CX + 1.0, Y0 - 0.101, 2.36), -Y), 0.075, 0.008, 0.002)))
    # ----- the front with the porthole
    p = pane('front', FRONT, ((CX - HX, CX + HX, 2.5, 5.44, (CX, CZ, 1.28, 1.28, 2)),))
    for u, z, mc in ((-1.8, 5.1, 0), (1.8, 5.1, 0), (-1.8, 2.8, 0.05), (1.8, 2.8, 0.1)):
        scr(p, FRONT(CX + u, z)[0], -Y, not mc, mc)
    ring = [(1.3, -0.853), (1.36, -0.885), (1.5, -0.885), (1.6, -0.82), (1.62, -0.708), (1.3, -0.708)]
    for s in (-1, 1):
        a = (-89.7, 89.7) if s > 0 else (90.3, 269.7)
        f = Fine()
        for bm, na in ((f.bm, 30), (f.px.bm, 12)):
            K.slab_into(bm, [[circ(r, a[0] + (a[1] - a[0]) * i / na, y) for r, y in (ring[1:5] if bm is f.bm else ((1.32, -0.885), (1.6, -0.885)))] for i in range(na + 1)],
                        [[circ(r, a[0] + (a[1] - a[0]) * i / na, y) for r, y in ((((1.3, -0.853), (1.3, -0.8), (1.3, -0.75), (1.3, -0.708)) if bm is f.bm else ((1.32, -0.708), (1.6, -0.708))))] for i in range(na + 1)])
        r_ = part('porthole_ring', 'port', f)
        for k, t in enumerate((35, -40)):
            scr(r_, circ(1.46, t if s > 0 else 180 - t, -0.885), -Y, not k, 0.1 * k)
    # ----- the control strip: drawer, dial, display
    p = pane('control_strip', FRONT, ((CX - HX, CX + HX, 5.447, Z1, None),), 'dash')
    DASH = p
    scr(p, FRONT(CX - 0.4, 5.675)[0], -Y, True)
    scr(p, FRONT(CX + 1.12, 5.62)[0], -Y, min_cx=0.1)
    dx, dz = CX + 0.42, 5.95
    for s, u, z in (('WOL', -0.62, 0.26), ('WIT', -0.68, -0.05), ('BONT', 0.62, 0.26), ('KWIJT', 0.7, -0.05)):
        R.words(B, p, 'lamp' if s == 'KWIJT' else 'white', s, FRONT(dx + u, dz + z, 0.002)[0], -Y, 0.15, 0.012, 0.004)
    q = Shape()
    for a in range(-150, 151, 25):
        t = math.radians(a)
        q.box(V(-0.012, 0.36, 0), V(0.012, 0.42, 0.01), 0, facing(FRONT(dx, dz)[0], -Y) @ Matrix.Rotation(t, 4, 'Z'))
    decal(deco(p, 'white', q))
    f = Fine()
    f.px.cyl(V(dx, Y0 - 0.12, dz), 0.31, 0.226, axis=Y, seg=20)
    K.turned(f, [(0, 0.0), (0.33, 0.0), (0.325, 0.1), (0.29, 0.12), (0.27, 0.22), (0.25, 0.226), (0, 0.226)], V(dx, Y0 - 0.007, dz), -Y, 32)
    f.px = Shape()
    f.px.cyl(V(dx, Y0 - 0.12, dz), 0.31, 0.226, axis=Y, seg=20)
    d_ = part('programme_dial', 'white', f)
    t = math.radians(-98)                         # it points at KWIJT: lost
    deco(d_, 'knob', Shape().box(V(-0.035, 0.1, 0), V(0.035, 0.27, 0.018), 0.008, facing(V(dx, Y0 - 0.233, dz), -Y) @ Matrix.Rotation(t, 4, 'Z')))
    scr(d_, V(dx, Y0 - 0.233, dz), -Y, True)
    anchor(p, FRONT(dx, dz)[0], -Y)
    f = solid(V(CX + 1.42, Y0 - 0.14, 5.8), V(CX + 2.0, Y0 - 0.007, 6.24), lambda q: q.box(V(CX + 1.42, Y0 - 0.07, 5.8), V(CX + 2.0, Y0 - 0.007, 6.24), 0.03))
    s_ = part('display', 'black', f)
    decal(deco(s_, 'digit', K.letters(Shape(), '0:07', facing(V(CX + 1.71, Y0 - 0.071, 6.08), -Y), 0.17, 0.008, 0.003)))
    deco(s_, 'knob', Shape().cyl(V(CX + 1.71, Y0 - 0.1, 5.9), 0.1, 0.08, axis=Y, seg=18, bev=0.01))
    scr(s_, V(CX + 1.71, Y0 - 0.141, 5.9), -Y, True)
    drawer(DASH)
    # ----- the sides: a block of flats on the right, a shop and a fire escape on the left
    for s in (1, -1):
        F = SIDE[s]
        y0, y1, ym = Y0 + TH + 0.007, Y1 - TH - 0.007, 0.7
        if s > 0:
            lower = ((y0, ym, Z0, 3.0, (0.08, 2.42, 0.36, 0.27, 4)), (ym, y1, Z0, 3.0, (1.33, 2.42, 0.32, 0.27, 4)), (y0, y1, 3.0, 4.35, None))
        else:
            lower = ((y0, 0.0, Z0, 3.1, None), (0.0, y1, Z0, 3.1, (0.95, 2.6, 0.66, 0.36, 6)), (y0, y1, 3.1, 4.35, None))
        p = pane('side_panel', F, lower, bev=0)
        for u, z, mc in ((y0 + 0.2, 3.25, 0), (y1 - 0.25, 3.95, 0), (y0 + 0.2, 4.1, 0.1)) if s > 0 else ((-0.38, 2.6, 0), (y1 - 0.25, 3.95, 0), (-0.38, 3.4, 0.1)):
            scr(p, F(u, z)[0], X * s, not mc, mc)
        if s > 0:
            badge(p, facing(F(ym, 3.68, 0.0)[0], X))
        q = pane('side_panel', F, ((y0, ym, 4.357, 5.72, (0.08, 5.2, 0.3, 0.33, 4)), (ym, y1, 4.357, 5.72, (1.33, 5.2, 0.3, 0.33, 4)), (y0, ym, 5.72, Z1, (0.08, 6.08, 0.21, 0.21, 2)), (ym, y1, 5.72, Z1, (1.33, 6.08, 0.21, 0.21, 2))), bev=0)
        for u, z, mc in ((ym, 5.95, 0), (ym, 5.25, 0.05), (y1 - 0.2, 5.7, 0.15), (y0 + 0.2, 5.8, 0.2)):
            scr(q, F(u, z)[0], X * s, not mc, mc)
        WALLS['side', s] = p, q
        frames = Shape()                          # window frames
        for y in (0.08, 1.33):
            for z, a, b, m_ in ((5.2, 0.3, 0.33, 4), (6.08, 0.21, 0.21, 2)):
                rim = lambda k: [F(y + (a + k) * math.copysign(abs(math.cos(t)) ** (2 / m_), math.cos(t)), z + (b + k) * math.copysign(abs(math.sin(t)) ** (2 / m_), math.sin(t)), 0.012)[0] for t in (2 * PI * i / 24 for i in range(25))]  # noqa: E731, B023
                rope(frames, rim(0.02)[:-1], 0.032, seg=6, closed=True)
        deco(q, 'knob', frames)
    # ----- the back, with a hole for the belt
    a, b = CX - HX, CX + HX
    p = pane('back', BACK, ((a, b, Z0, 2.7, None),), 'shell_b')
    scr(p, BACK(CX - 1.5, 2.3)[0], Y, True)
    scr(p, BACK(CX + 1.5, 2.3)[0], Y, min_cx=0.1)
    p = pane('back', BACK, ((a, b, 2.707, 5.2, (CX, CZ, 1.05, 1.05, 2)),), 'shell_b')
    for u, z, mc in ((-1.75, 4.9, 0), (1.75, 3.0, 0), (1.75, 4.9, 0.1), (-1.75, 3.0, 0.2)):
        scr(p, BACK(CX + u, z)[0], Y, not mc, mc)
    WALLS['back'] = p
    p = pane('back', BACK, ((a, b, 5.207, Z1, None),), 'shell_b')
    scr(p, BACK(CX - 0.2, 5.6)[0], Y, True)
    scr(p, BACK(CX - 1.8, 5.9)[0], Y, min_cx=0.1)
    q = Shape()
    for k in range(6):
        q.box(V(CX + 0.7, Y1 - 0.01, 5.5 + 0.11 * k), V(CX + 1.7, Y1 + 0.02, 5.55 + 0.11 * k), 0.008)
    deco(p, 'dark', q)
    decal(deco(p, 'red', K.letters(Shape(), 'NIET SCHUDDEN', facing(V(CX - 0.55, Y1 + 0.002, 6.1), Y), 0.13, 0.01, 0.003)))
    q = WALLS['back']
    deco(q, 'steel', Shape().box(V(CX - 1.95, Y1 - 0.004, 3.45), V(CX - 1.2, Y1 + 0.016, 3.95), 0.006))
    for i, t in enumerate(('TYPE 7', 'MAX 220', 'SOKKEN')):
        decal(deco(q, 'black', K.letters(Shape(), t, facing(V(CX - 1.575, Y1 + 0.017, 3.84 - 0.14 * i), Y), 0.095, 0.006, 0.002)))
    # ----- the lid
    for i, (x0, x1) in enumerate(((CX - HX - 0.05, CX - 0.004), (CX + 0.004, CX + HX + 0.05))):
        p = part('lid', 'shell', Fine().box(V(x0, Y0 - 0.06, Z1 + 0.006), V(x1, Y1 + 0.05, ZT), 0, step=0.35), bev=0.035)
        TOP[i] = p
        s = (-1, 1)[i]
        for x, y, mc in ((CX + s * 1.9, Y0 + 0.22, 0), (CX + s * 0.3, Y1 - 0.25, 0), (CX + s * 1.9, Y1 - 0.3, 0.1)):
            scr(p, V(x, y, ZT), Z, not mc, mc)


def drawer(strip):
    """The soap drawer is the swimming pool."""
    x0, x1, y0, y1, z0, z1 = CX - 1.95, CX - 0.72, Y0 - 1.05, Y0 - 0.008, 5.6, 6.2
    f, e, t = Fine(), 0.0015, 0.1
    f.box(V(x0, y0, z0), V(x1, y1, z0 + t), 0, step=0.4)
    f.box(V(x0, y0, z0 + t + e), V(x1, y0 + 0.16, z1), 0, step=0.4)
    for a, b in ((x0, x0 + t), (x1 - t, x1)):
        f.box(V(a, y0 + 0.16 + e, z0 + t + e), V(b, y1, z1 - 0.02), 0, step=0.4)
    p = part('soap_drawer', 'white', f, bev=0.02)
    scr(p, V((x0 + x1) / 2 + 0.36, y0, 5.88), -Y, True)
    decal(deco(p, 'dash', K.letters(Shape(), 'BAD', facing(V((x0 + x1) / 2 - 0.2, y0 - 0.001, 5.9), -Y), 0.24, 0.014, 0.006)))
    w = Shape().box(V(x0 + t - 0.01, y0 + 0.15, z0 + 0.05), V(x1 - t + 0.01, y1 - 0.01, 6.06), 0)
    deco(p, 'water', w)
    q = Shape()
    r = random.Random(4)
    for _ in range(34):
        a, b = r.uniform(x0 + 0.17, x1 - 0.17), r.uniform(y0 + 0.22, y1 - 0.07)
        if min(a - x0, x1 - a, b - y0, y1 - b) < 0.3 or r.random() < 0.2:
            s = r.uniform(0.04, 0.085)
            q.blob(V(a, b, 6.07), (s, s, s * 0.8), seg=8, rings=5)
    deco(p, 'foam', q)
    # two bathers and the duck
    c = V((x0 + x1) / 2, (y0 + y1) / 2, 6.0)
    for k, (st, o, t_, ar) in enumerate((('frog', V(-0.3, 0.02, -0.3), 30, ((-0.2, -0.1, 0.42), (0.22, 0.0, 0.62))), ('candy', V(0.28, 0.16, -0.3), -40, ((-0.2, -0.05, 0.6), (0.2, -0.05, 0.6))))):
        body, bits, H = sock(st, ar)
        g = at_(c + o, t_, 0.85)
        deco(p, STYLE[st][0], into(Shape(), body, g))
        bits(lambda m, fn, g=g: deco(p, m, into(Shape(), fn, g)))
    u = c + V(0.0, -0.2, 0.0)
    K.duck(lambda m, fn: deco(p, m, into(Shape(), fn, at_(u, 24))), 0.8)
    # the diving board, with the next one on it
    q = part('diving_board', 'blue', solid(V(x0 + 0.0, y1 - 0.5, 6.27), V(x0 + 0.62, y1 - 0.16, 6.43), lambda s: s.box(V(x0 + 0.0, y1 - 0.48, 6.36), V(x0 + 0.66, y1 - 0.18, 6.42), 0.015).box(V(x0 + 0.03, y1 - 0.44, 6.18), V(x0 + 0.1, y1 - 0.22, 6.38), 0.01)))
    scr(q, V(x0 + 0.2, y1 - 0.33, 6.43), Z, True)
    return p


def lid_things():
    """On top: washing powder, softener, and the lookout in his basket."""
    z = ZT + GAP
    p, d = on(TOP[1], 'soap_box', 'blue', V(CX + 1.28, 0.75, z), (0.5, 0.26), 1.25, lambda q: q.box(V(-0.5, -0.26, 0), V(0.5, 0.26, 1.2), 0.012), turn=-14, at=(0.28, 0, 1.25))
    d('white', lambda q: q.cyl(V(0, -0.262, 0.76), 0.34, 0.012, axis=Y, seg=30).cyl(V(0.28, 0, 1.22), 0.17, 0.06, seg=20))
    g = at_(V(CX + 1.28, 0.75, z), -14)
    decal(deco(p, 'red', K.letters(Shape(), 'SCHUIM', g @ facing(V(0, -0.27, 0.76), -Y), 0.122, 0.014, 0.005)))
    decal(deco(p, 'yellow', K.letters(Shape(), 'NU 7 KG', g @ facing(V(0, -0.262, 0.24), -Y), 0.14, 0.014, 0.005)))
    decal(deco(p, 'white', K.letters(Shape(), 'SCHUIM', g @ facing(V(0, 0.262, 0.7), Y), 0.18, 0.014, 0.006)))
    d('foam', lambda q: [q.blob(V(-0.3 + 0.11 * i, 0.02 * (i % 3), 1.22 + 0.05 * (i % 2)), (0.09, 0.09, 0.08), seg=9, rings=6) for i in range(5)])
    p, d = on(TOP[1], 'softener', 's_pink', V(CX + 0.42, 1.05, z), (0.24, 0.2), 1.05, lambda q: into(q, lambda s: s.lathe([(0.22, 0), (0.24, 0.05), (0.24, 0.5), (0.2, 0.68), (0.1, 0.78), (0.09, 0.86)], seg=22), Matrix.Diagonal((1, 0.8, 1, 1))))
    d('blue', lambda q: q.lathe([(0.15, 0.82), (0.17, 0.84), (0.165, 1.03), (0.15, 1.05)], seg=20))
    d('white', lambda q: q.cyl(V(0, -0.19, 0.33), 0.14, 0.02, axis=Y, seg=22))
    d('s_plum', lambda q: q.blob(V(0, -0.2, 0.33), (0.07, 0.02, 0.07), seg=12, rings=6))
    # the crow's nest: a basket with somebody who sees them coming
    p, d = on(TOP[0], 'peg_basket', 'wicker', V(CX - 1.05, -0.05, z), (0.34, 0.34), 0.42, lambda q: q.lathe([(0.27, 0), (0.33, 0.4), (0.3, 0.42), (0.26, 0.4), (0.24, 0.12), (0, 0.1)], seg=24), at=(0, -0.345, 0.2), n=(0, -1, 0))
    d('wood_b', lambda q: [K.torus(q, V(0, 0, z_), r_, 0.026, seg=26, ring=6) for z_, r_ in ((0.04, 0.28), (0.41, 0.33))] and q.cyl(V(0, -0.31, 0.2), 0.16, 0.07, axis=Y, seg=18))
    r = random.Random(3)
    d('wood', lambda q: [q.box(V(-0.02, -0.03, 0), V(0.02, 0.03, 0.3), 0.004, at_(V(0.2 * math.cos(a), 0.2 * math.sin(a), 0.24), math.degrees(a) + 90) @ Matrix.Rotation(r.uniform(-0.3, 0.3), 4, 'X')) for a in (k * 2 * PI / 11 for k in range(11))])
    p, d = folk('lookout', 'sport', V(CX - 1.05, -0.05, z + 0.43), 25, 0.9, p, arms=((-0.05, -0.33, 0.66), (0.1, -0.42, 0.66)))
    d('brass', lambda q: q.cyl(V(0.055, -0.36, 0.7), 0.04, 0.2, axis=Y, seg=12).cyl(V(0.055, -0.52, 0.7), 0.052, 0.16, axis=Y, seg=12))
    # the washing line to the wall: single socks who take the sun
    p, d = on(TOP[0], 'line_prop', 'wood', V(CX - 1.78, 0.95, z), (0.17, 0.17), 1.0, lambda q: K.bar(q, V(0, 0, 0), V(0, 0, 1.0), 0.09).box(V(-0.15, -0.15, 0), V(0.15, 0.15, 0.06), 0.015).box(V(-0.12, -0.06, 0.92), V(0.12, 0.06, 1.0), 0.012))
    a, b = V(CX - 1.78, 0.95, z + 0.94), V(LX - 0.1, 0.95, WT + 1.0)
    pt = lambda t: a.lerp(b, t) - Z * 0.5 * t * (1 - t) * 4 * 0.45  # noqa: E731
    deco(p, 'white', Shape().tube([pt(k / 12) for k in range(13)], [0.012] * 13, seg=5))
    for k, (m1, m2) in enumerate((('s_yellow', 's_navy'), ('s_teal', 's_white'), ('s_orange', 's_plum'), ('s_blue', 's_red'))):
        o = pt(0.16 + 0.23 * k)
        q, t = Shape(), Shape()
        rope(q, *K.flowing([o, o - Z * 0.2, o - Z * 0.42 - Y * 0.01, o - Z * 0.52 - Y * 0.1, o - Z * 0.55 - Y * 0.24], [0.07, 0.066, 0.07, 0.072, 0.056], 3), seg=9)
        t.lathe([(0.08, -0.11), (0.084, 0.0)], o, seg=10).blob(o - Z * 0.55 - Y * 0.25, (0.062, 0.07, 0.062), seg=8, rings=6)
        deco(p, m1, q)
        deco(p, m2, t)
        deco(p, 'wood', Shape().box(o - V(0.02, 0.015, 0.05), o + V(0.02, 0.015, 0.09), 0.004))
    return p


# ===================================================================== the machine: inside =====================================================================
def arc(f, r0, r1, a, y, n=None, m=2):
    """A shell round the drum's axis: from r0 to r1, over a degrees and y."""
    k = max(2, round((a[1] - a[0]) / 10))
    K.shell(f, lambda t, v: circ(r1, t, v), lambda t, v: circ(r0, t, v), a, y, (n or k * 2, m), (k, 1))
    return f


def inside():
    # ----- the rubber seal
    f = Fine()
    K.hoop(f, [(1.14, -0.5), (1.18, -0.533), (1.66, -0.533), (1.66, -0.387), (1.14, -0.387)], V(CX, 0, CZ), Y, 56, 28)
    f.px = Shape()
    K.hoop(f.px, [(1.14, -0.533), (1.66, -0.533), (1.66, -0.387), (1.14, -0.387)], V(CX, 0, CZ), Y, 28)
    # hoop's own axis runs along +y, so its z is y here
    p = part('door_seal', 'gasket', f)
    deco(p, 'gasket', K.torus(Shape(), V(CX, -0.55, CZ), 1.2, 0.055, Y, 56, 8))
    for t, mc in ((45, 0), (165, 0), (-60, 0.1)):
        scr(p, circ(1.47, t, -0.533), -Y, not mc, mc)
    # bunting across the top of the opening
    q = [Shape(), Shape()]
    L = 'WELKOM'
    pts = [V(CX + 1.02 * (t / 6 - 1), -0.62, CZ + 0.86 - 0.22 * (1 - (t / 6 - 1) ** 2)) for t in range(13)]
    deco(p, 'white', Shape().tube(pts, [0.012] * 13, seg=5))
    for i, ch in enumerate(L):
        u = (i + 0.5) / 6 * 2 - 1
        o = V(CX + 0.98 * u, -0.635, CZ + 0.86 - 0.22 * (1 - u * u))
        q[i % 2].prism([o + V(-0.145, 0, 0.01), o + V(0.145, 0, 0.01), o + V(0.145, 0, -0.27), o + V(0, 0, -0.36), o + V(-0.145, 0, -0.27)], Y * 0.02, 0)
        decal(deco(p, 'white' if i % 2 == 0 else 'dash', K.letters(Shape(), ch, facing(o + V(0, -0.001, -0.14), -Y), 0.19, 0.012, 0.008)))
    deco(p, 'red', q[0])
    deco(p, 'yellow', q[1])
    # ----- the tub
    ye = (-0.38, 0.62, 1.553)
    for s in (1, -1):
        a = (-89.7, 89.7) if s > 0 else (90.3, 269.7)
        for k in range(2):
            y0, y1 = ye[k] + 0.004 * k, ye[k + 1] - 0.004 * (1 - k)
            ym = (y0 + y1) / 2
            p = part('tub', 'tub', arc(Fine(), 1.56, 1.72, a, (y0, y1), 28))
            q = Shape()
            for t in range(-75, 80, 30):          # ribs
                r0 = a[0] + 89.7 + 0.0 + (t + 90 if s > 0 else t + 90)
                if abs(math.sin(math.radians(r0))) < 0.3 or math.sin(math.radians(r0)) > 0.94:
                    continue
                q.box(V(-0.03, y0 + 0.05, 1.7), V(0.03, y1 - 0.05, 1.78), 0.01, Matrix.Translation(V(CX, 0, CZ)) @ Matrix.Rotation(math.radians(90 - r0), 4, 'Y'))
            deco(p, 'tub', q)
            for t, y, mc in ((0, ym - 0.2, 0), (-20, ym + 0.2, 0.1)):
                g = a[0] + 89.7 + t if s > 0 else 180 - t
                scr(p, circ(1.72, g, y), circ(1, g, 0) - circ(0, 0, 0), not mc, mc)
            # ----- the drum: thin steel, full of holes
            y0, y1 = (y0 + 0.05, y1 - 0.02) if k == 0 else (y0 + 0.02, 1.386)
            if k:
                y0 = 0.606
            else:
                y1 = 0.598
            ym = (y0 + y1) / 2
            p = part('drum', 'drum', arc(Fine(), 1.4, 1.553, a, (y0, y1), 28))
            q = Shape()
            for i in range(16):
                for j in range(5):
                    t = a[0] + 6 + (a[1] - a[0] - 12) * (i + 0.5 * (j % 2)) / 16
                    y = y0 + (y1 - y0) * (j + 0.5) / 5
                    if t > 200 and t < 340 or t < -20:
                        continue
                    o, n = circ(1.396, t, y), circ(0, 0, 0) - circ(1, t, 0)
                    ax = V(0, 1, 0)
                    b = n.cross(ax)
                    R.quad(q, [o + (ax * math.cos(w * PI / 4) + b * math.sin(w * PI / 4)) * 0.036 for w in range(8)], n)
            if q.bm.faces:
                decal(deco(p, 'hole', q))
            scr(p, circ(1.553, a[0] + 89.7, ym) if s > 0 else circ(1.553, 180, ym), X * s, True)
            scr(p, circ(1.553, 58 if s > 0 else 122, ym), circ(1, 58 if s > 0 else 122, 0) - circ(0, 0, 0), min_cx=0.15)
    # ----- their backs
    f = Fine()
    K.turned(f, [(0, 0), (1.55, 0), (1.55, 0.16), (0, 0.16)], V(CX, 1.392, CZ), Y, 48, 24)
    p = part('drum_back', 'drum', f)
    q = Shape()
    for r, n in ((0.5, 10), (0.8, 16), (1.1, 22), (1.32, 26)):
        for k in range(n):
            o = circ(r, 360 * k / n, 1.389)
            if o.z > 3.7:
                R.quad(q, [o + V(0.036 * math.cos(w * PI / 4), 0, 0.036 * math.sin(w * PI / 4)) for w in range(8)], -Y)
    decal(deco(p, 'hole', q))
    q, w = Shape(), Shape()                       # a paper sun on the horizon
    q.cyl(V(CX + 0.55, 1.37, 4.55), 0.3, 0.03, axis=Y, seg=28)
    deco(p, 'lamp', q)
    w.bm.free()
    for t, mc in ((90, 0), (210, 0.05), (330, 0.1)):
        scr(p, circ(1.2, t, 1.552), Y, not mc, mc)
    f = Fine()
    K.turned(f, [(0, 0), (1.72, 0), (1.72, 0.16), (0, 0.16)], V(CX, 1.56, CZ), Y, 48, 24)
    p = part('tub_back', 'tub', f)
    q = Shape()
    for k in range(8):
        g = Matrix.Translation(V(CX, 1.72, CZ)) @ Matrix.Rotation(k * PI / 4, 4, 'Y')
        q.box(V(0.35, -0.01, -0.03), V(1.6, 0.05, 0.03), 0.01, g)
    deco(p, 'tub', q)
    for t, mc in ((22, 0), (158, 0), (270 - 22, 0.1), (292, 0.2)):
        scr(p, circ(1.42, t, 1.72), Y, not mc, mc)
    # ----- the wheel outside, driven by a bicycle
    f = Fine()
    f.px.cyl(V(CX, 2.28, CZ), 0.93, 0.16, axis=Y, seg=28)
    f.px.cyl(V(CX, 1.96, CZ), 0.2, 0.47, axis=Y, seg=14)
    f.look(lambda q: K.torus(q, V(CX, 2.28, CZ), 0.87, 0.06, Y, 48, 8).cyl(V(CX, 2.05, CZ), 0.14, 0.62, axis=Y, seg=20, bev=0.02))
    f.look(lambda q: [K.bar(q, V(CX, 2.28, CZ) + V(math.cos(k * PI / 3), 0, math.sin(k * PI / 3)) * 0.1, V(CX, 2.28, CZ) + V(math.cos(k * PI / 3), 0, math.sin(k * PI / 3)) * 0.86, 0.07, 0.1) for k in range(6)])
    p = part('belt_wheel', 'yellow', f)
    deco(p, 'red', Shape().cyl(V(CX, 2.34, CZ), 0.24, 0.07, axis=Y, seg=26, bev=0.015))
    scr(p, V(CX, 2.376, CZ), Y, True)
    # ----- dampers, motor and pump under it
    for s in (-1, 1):
        p, d = on(WALLS['base', s], 'shock_absorber', 'steel', V(CX + s * 0.75, 0.55, 1.957), (0.17, 0.17), 0.22, lambda q: q.cyl(V(0, 0, 0.07), 0.13, 0.14, seg=18, bev=0.01).cyl(V(0, 0, 0.17), 0.08, 0.1, seg=14))
        d('black', lambda q: q.cyl(V(0, 0, 0.02), 0.16, 0.04, seg=18))
    bz = 1.957
    p, d = on(WALLS['base', 1], 'motor', 'pipe', V(CX + 1.5, 1.32, bz), (0.3, 0.42), 0.6, lambda q: q.cyl(V(0, 0, 0.32), 0.26, 0.7, axis=Y, seg=26, bev=0.03).box(V(-0.26, -0.3, 0), V(0.26, 0.3, 0.12), 0.02), at=(0, -0.1, 0.6))
    d('dark', lambda q: [K.torus(q, V(0, a, 0.32), 0.262, 0.016, Y, 26, 5) for a in (-0.2, -0.1, 0.0, 0.1, 0.2)] and q.cyl(V(0, 0.38, 0.32), 0.1, 0.08, axis=Y, seg=16))
    d('steel', lambda q: q.cyl(V(0, -0.1, 0.58), 0.16, 0.04, seg=18))
    p, d = on(WALLS['base', -1], 'pump', 'green', V(CX - 1.5, -0.2, bz), (0.24, 0.24), 0.52, lambda q: q.cyl(V(0, 0, 0.2), 0.2, 0.4, seg=22, bev=0.03).cyl(V(0.0, 0.2, 0.2), 0.08, 0.2, axis=Y, seg=12))
    d('brass', lambda q: q.cyl(V(0, 0, 0.46), 0.17, 0.12, seg=20, bev=0.01))
    d('white', lambda q: q.cyl(V(-0.1, -0.2, 0.2), 0.09, 0.03, axis=V(-0.4, -1, 0), seg=16))


def attic():
    """Right under the lid: two bedrooms, the button bank, and somebody who keeps the dial on KWIJT."""
    for i, (x0, x1) in enumerate(((CX - 1.93, CX - 0.004), (CX + 0.004, CX + 1.93))):
        p = part('attic_floor', 'wood', bx(x0, x1, Y0 + TH + 0.012, Y1 - TH - 0.012, 5.68, 5.84, 0.4), bev=0.008)
        ATTIC[i] = p
        R.planks(B, p, (x0 + 0.01, x1 - 0.01, Y0 + TH + 0.02, Y1 - TH - 0.02), 5.84, ('wood', 'wicker'), 0.16, 0.01, 3 + i)
        s = (-1, 1)[i]
        scr(p, V(x1 if s > 0 else x0, 0.48, 5.76), X * s, min_cx=0.1)
    z = ZA
    A, C = ATTIC[1], ATTIC[0]
    # a pair that found each other sleeps the way pairs sleep: rolled up in a ball
    p, d = on(A, 'pair_in_bed', 'wood_b', V(CX + 1.42, 0.1, z), (0.42, 0.34), 0.55, lambda q: q.box(V(-0.42, -0.3, 0.05), V(0.42, 0.3, 0.13), 0.015).box(V(0.38, -0.34, 0), V(0.44, 0.34, 0.5), 0.02).box(V(-0.42, -0.32, 0), V(-0.38, 0.32, 0.22), 0.015), at=(0.25, 0, 0.55))
    d('towel_b', lambda q: K.pillow(q, V(0, 0, 0.16), (0.76, 0.56, 0.12), n=10))
    d('s_blue', lambda q: q.blob(V(-0.02, 0, 0.32), (0.2, 0.22, 0.16), seg=16, rings=10))
    d('s_white', lambda q: [K.torus(q, V(-0.02 + a, 0, 0.32), r, 0.018, X, 20, 6) for a, r in ((-0.12, 0.155), (-0.04, 0.19), (0.05, 0.185))] and q.blob(V(0.17, 0, 0.32), (0.05, 0.1, 0.09), seg=10, rings=7))
    d('black', lambda q: [q.tube([V(0.1, y + a, 0.45 - 0.01 * (a == 0)) for a in (-0.03, 0, 0.03)], [0.008] * 3, seg=4) for y in (-0.08, 0.08)])
    d('wood_b', lambda q: q.cyl(V(0.25, 0, 0.525), 0.15, 0.05, seg=18).cyl(V(0.25, 0, 0.3), 0.03, 0.44, seg=8))
    p, d = on(A, 'wardrobe', 'towel', V(CX + 1.5, 1.6, z), (0.34, 0.24), 0.55, lambda q: q.box(V(-0.34, -0.22, 0), V(0.34, 0.24, 0.55), 0.012), turn=-90)
    d('white', lambda q: [q.box(V(a, -0.235, 0.05), V(a + 0.29, -0.215, 0.49), 0.008) for a in (-0.305, 0.015)])
    d('brass', lambda q: [q.blob(V(a, -0.25, 0.28), (0.02,) * 3, seg=7, rings=5) for a in (-0.05, 0.05)])
    folk('knitting_granny', 'granny', V(CX + 1.4, 0.88, z), -70, 0.55, A, arms=((-0.1, -0.24, 0.34), (0.1, -0.24, 0.34)), nod=12)
    p, d = on(A, 'yarn', 's_red', V(CX + 0.75, 0.75, z), (0.17, 0.17), 0.34, lambda q: q.blob(V(0, 0, 0.17), (0.17, 0.17, 0.17), seg=16, rings=10))
    d('s_red', lambda q: [K.torus(q, V(0, 0, 0.17), 0.168, 0.014, V(*a), 22, 5) for a in ((0, 0.3, 1), (1, 0.2, 0.4), (0.4, 1, 0.1), (-0.6, 0.5, 0.8))])
    d('steel', lambda q: q.cyl(V(0, 0, 0.23), 0.012, 0.5, axis=V(1, 0.2, 0.5), seg=6).cyl(V(0, 0, 0.23), 0.012, 0.5, axis=V(-1, 0.4, 0.5), seg=6))
    decal(deco(A, 's_plum', Shape().cyl(V(CX + 0.75, 0.8, ZA - 0.004), 0.5, 0.012, seg=30)))
    decal(deco(A, 's_yellow', Shape().cyl(V(CX + 0.75, 0.8, ZA - 0.002), 0.4, 0.014, seg=30)))
    decal(deco(A, 's_teal', Shape().cyl(V(CX + 0.75, 0.8, ZA), 0.27, 0.016, seg=26)))
    # behind the dial
    p, d = folk('dial_operator', 'gent', V(CX + 0.42, -0.1, z), 0, 0.759, A, arms=((-0.14, -0.28, 0.42), (0.14, -0.28, 0.42)), nod=6)
    d('steel', lambda q: K.torus(q, V(0, -0.33, 0.42), 0.16, 0.022, Y, 20, 6))
    p, d = on(C, 'circuit_board', 'circuit', V(CX - 0.55, -0.32, z), (0.42, 0.17), 0.55, lambda q: q.box(V(-0.42, 0.05, 0.0), V(0.42, 0.09, 0.5), 0.004), at=(0, 0, 0.55))
    d('black', lambda q: [q.box(V(a, 0.0, c), V(a + 0.13, 0.06, c + 0.1), 0.006) for a, c in ((-0.36, 0.33), (-0.16, 0.1), (0.2, 0.3))] and q.box(V(-0.15, -0.12, 0.5), V(0.15, 0.12, 0.55), 0.01))
    d('brass', lambda q: [q.box(V(-0.38 + 0.09 * i, 0.04, 0.02), V(-0.34 + 0.09 * i, 0.048, 0.08)) for i in range(9)] and [q.cyl(V(a, 0.03, c), 0.03, 0.06, axis=Y, seg=10) for a, c in ((0.05, 0.38), (0.08, 0.15), (0.3, 0.14))])
    d('red', lambda q: [q.blob(V(a, 0.03, 0.22), (0.025,) * 3, seg=8, rings=5) for a in (-0.3, 0.0, 0.18)])
    # the button bank
    p, d = on(C, 'button_bank', 'dash', V(CX - 1.4, 1.45, z), (0.42, 0.34), 0.55, lambda q: q.box(V(-0.42, -0.28, 0), V(0.42, 0.34, 0.55), 0.015), turn=90)
    d('white', lambda q: [q.cyl(V(a, -0.3, 0.2), 0.035, 0.34, seg=10) for a in (-0.32, -0.16, 0.16, 0.32)] and q.box(V(-0.4, -0.34, 0.37), V(0.4, -0.27, 0.53), 0.01).box(V(-0.4, -0.36, 0.0), V(0.4, -0.27, 0.03), 0.006))
    g = at_(V(CX - 1.4, 1.45, z), 90)
    decal(deco(p, 'dash', K.letters(Shape(), 'KNOPENBANK', g @ facing(V(0, -0.341, 0.45), -Y), 0.085, 0.008, 0.003)))
    p, d = on(C, 'button_stack', 'yellow', V(CX - 1.45, 0.62, z), (0.2, 0.2), 0.36, lambda q: [q.cyl(V(0.015 * math.sin(i * 2), 0.012 * math.cos(i), 0.03 + 0.06 * i), 0.18, 0.054, seg=20) for i in range(6)])
    d('red', lambda q: [q.cyl(V(0.015 * math.sin(i * 2), 0.012 * math.cos(i), 0.03 + 0.06 * i), 0.183, 0.02, seg=20) for i in (1, 4)])
    d('blue', lambda q: [q.cyl(V(0.33, 0.05 + 0.02 * i, 0.03 + 0.05 * i), 0.14, 0.045, seg=18) for i in range(3)])
    p, d = folk('banker', 'bee', V(CX - 0.85, 0.95, z), 75, 0.759, C, arms=((-0.17, -0.18, 0.4), (0.17, -0.18, 0.4)))
    d('s_red', lambda q: q.cyl(V(0, -0.23, 0.42), 0.12, 0.035, axis=V(0, -1, 0.5), seg=18, bev=0.008))
    # what keeps it from walking away
    p, d = on(C, 'counterweight', 'concrete', V(CX - 0.42, 1.62, z), (0.5, 0.24), 0.55, lambda q: q.box(V(-0.5, -0.24, 0), V(0.5, 0.24, 0.55), 0.04))
    decal(deco(p, 'dark', K.letters(Shape(), 'ZWAAR', facing(V(CX - 0.42, 1.379, z + 0.28), -Y), 0.2, 0.012, 0.005)))


def flats():
    """Between the tub and the sides: rooms with a balcony, seen through the windows."""
    # ----- the first floor, right and left: a landing with somebody at each window
    who = {(1, 0): ('waving_neighbour', 'mint', ((-0.24, -0.1, 0.62), (0.2, -0.12, 0.3))), (1, 1): ('phoning_neighbour', 'plum', ((-0.14, -0.1, 0.56), (0.2, -0.1, 0.3))), (-1, 0): ('sleepy_neighbour', 'candy', ((-0.17, -0.1, 0.25), (0.17, -0.1, 0.25))), (-1, 1): ('window_gardener', 'carrot', ((-0.15, -0.2, 0.35), (0.15, -0.2, 0.35)))}
    for s in (1, -1):
        for k, y in enumerate((0.08, 1.33)):
            f = Fine().box(V(min(CX + s * 1.56, CX + s * 1.933), y - 0.55, 4.72), V(max(CX + s * 1.56, CX + s * 1.933), y + 0.55, 4.88), 0, step=0.3)
            p = part('landing', 'wood', f)
            q = Shape()                           # wallpaper and a lamp behind them
            q.box(V(min(CX + s * 1.44, CX + s * 1.48), y - 0.5, 4.88), V(max(CX + s * 1.44, CX + s * 1.48), y + 0.5, 5.62), 0)
            deco(p, 'window', q)
            scr(p, V(CX + s * 1.933, y - 0.43, 4.8), X * s, True)
            nm, st, ar = who[s, k]
            t = 90 if s > 0 else -90
            folk(nm, st, V(CX + s * 1.72, y, 4.887), t, 0.88, None, arms=ar, at='front', eyes='shut' if nm.startswith('sleepy') else 'open')
    # ----- the balconies
    for y, m in ((0.08, 's_red'), (1.33, 's_yellow')):
        x0 = CX + HX + 0.007
        f = Fine()
        f.box(V(x0, y - 0.5, 4.62), V(x0 + 0.42, y + 0.5, 4.72), 0, step=0.3)
        f.px.box(V(x0 + 0.27, y - 0.5, 4.7215), V(x0 + 0.42, y + 0.5, 4.98), 0)
        p = part('balcony', 'dash', f, bev=0.01)
        q = Shape()
        for k in range(9):
            q.cyl(V(x0 + 0.39, y - 0.46 + 0.115 * k, 4.84), 0.012, 0.26, seg=6)
        q.tube([V(x0 + 0.02, y - 0.47, 4.98), V(x0 + 0.39, y - 0.47, 4.98), V(x0 + 0.39, y + 0.47, 4.98), V(x0 + 0.02, y + 0.47, 4.98)], [0.02] * 4, seg=6)
        for a in (0.12, 0.26):
            for e in (-0.47, 0.47):
                q.cyl(V(x0 + a, y + e, 4.84), 0.012, 0.26, seg=6)
        deco(p, 'dash', q)
        deco(p, 'wood_b', Shape().box(V(x0 + 0.42, y - 0.34, 4.74), V(x0 + 0.56, y + 0.34, 4.9), 0.015))
        q, r_ = Shape(), Shape()
        for k in range(13):
            o = V(x0 + 0.49 + 0.03 * math.sin(k * 5), y - 0.3 + 0.05 * k, 4.93 + 0.02 * math.cos(k * 3))
            q.blob(o, (0.05, 0.05, 0.04), seg=7, rings=5)
            if k % 2 == 0:
                r_.blob(o + V(0.03, 0, 0.05), (0.036, 0.036, 0.032), seg=7, rings=5)
        deco(p, 'leaf', q)
        deco(p, m, r_)
        scr(p, V(x0 + 0.2, y + 0.3, 4.72), Z, True)
        scr(p, V(x0 + 0.24, y - 0.2, 4.72), Z, min_cx=0.15)
    # ----- lint sheep in the bottom, behind the filter's hatch: they are shorn once a week
    bz, b = 1.957, WALLS['base', 1]

    def sheep(q):
        r = random.Random(6)
        for _ in range(26):
            n = V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0.2, 1)).normalized()
            q.blob(V(0, 0.04, 0.2) + V(n.x * 0.1, n.y * 0.15, n.z * 0.09), (0.066, 0.066, 0.06), seg=7, rings=5)
    q = Shape()                                   # their meadow
    r2 = random.Random(12)
    K.tufts(q, [V(CX + r2.uniform(0.3, 1.85), r2.uniform(-0.45, 0.8), 1.95) for _ in range(30)], r2, (0.04, 0.09), 5, 0.012)
    deco(b, 'leaf', q)
    for k, (x, y, t) in enumerate(((1.22, -0.25, 15), (1.62, 0.25, 70), (1.24, 0.66, -10))):
        p, d = on(b, 'lint_sheep', 'dust_b', V(CX + x, y, bz), (0.17, 0.2), 0.37, sheep, t, at=(0, 0.04, 0.37))
        d('dark', lambda q: q.blob(V(0, -0.16, 0.25), (0.055, 0.07, 0.06), seg=9, rings=6) and [q.cyl(V(a, 0.04 + c, 0.06), 0.02, 0.12, seg=6) for a in (-0.07, 0.07) for c in (-0.08, 0.09)] and [q.blob(V(a * 0.07, -0.13, 0.28), (0.04, 0.015, 0.02), seg=6, rings=4) for a in (-1, 1)])
        d('white', lambda q: [q.blob(V(a * 0.028, -0.21, 0.27), (0.015, 0.012, 0.017), seg=6, rings=4) for a in (-1, 1)] and q.cyl(V(0, 0.04, 0.35), 0.13, 0.04, seg=16))
    p, d = folk('lint_shepherd', 'frog', V(CX + 1.68, -0.22, bz), 35, 0.75, b, arms=((-0.22, -0.12, 0.4), (0.16, -0.12, 0.3)))
    R.hold(d, 'wood_b', (-0.22, -0.12, 0.0), (-0.22, -0.12, 0.62), 0.014)
    d('wood_b', lambda q: K.torus(q, V(-0.17, -0.12, 0.62), 0.05, 0.014, Y, 12, 5, 0, 200))
    # ----- the darning shop on the left
    b = WALLS['base', -1]
    p, d = on(b, 'shop_counter', 'wood_b', V(CX - 1.68, 0.95, bz), (0.6, 0.17), 0.4, lambda q: q.box(V(-0.6, -0.16, 0), V(0.6, 0.16, 0.36), 0.012).box(V(-0.63, -0.19, 0.36), V(0.63, 0.17, 0.4), 0.01), turn=-90)
    for i, m in enumerate(('s_red', 's_teal', 's_yellow')):
        d(m, lambda q, i=i: q.blob(V(-0.42 + 0.2 * i, 0, 0.47), (0.08,) * 3, seg=11, rings=7) and [K.torus(q, V(-0.42 + 0.2 * i, 0, 0.47), 0.079, 0.008, V(*a), 14, 4) for a in ((0, 0.3, 1), (1, 0.2, 0.4))])
    d('white', lambda q: q.cyl(V(0.0, 0, 0.402), 0.15, 0.01, seg=16))
    folk('darner', 'mint', V(CX - 1.33, 1.3, bz), -90, 0.76, b, arms=((-0.2, -0.16, 0.42), (0.18, -0.2, 0.4)))
    # its awning, and the fire escape
    pl, pu = WALLS['side', -1]
    x0 = CX - HX - 0.007
    f = solid(V(x0 - 0.5, 0.2, 3.02), V(x0, 1.7, 3.2), lambda q: q.prism([V(x0 + 0.0, 0.2, 3.2), V(x0, 0.2, 3.14), V(x0 - 0.5, 0.2, 2.98), V(x0 - 0.5, 0.2, 3.03)], Y * 1.5, 0.004))
    p = part('awning', 's_white', f)
    q = Shape()
    for k in range(5):
        y = 0.2 + 0.3 * k
        q.prism([V(x0 + 0.0, y, 3.205), V(x0, y, 3.13), V(x0 - 0.506, y, 2.97), V(x0 - 0.506, y, 3.035)], Y * 0.15, 0.002).cyl(V(x0 - 0.5, y + 0.075, 2.98), 0.075, 0.012, axis=X, seg=14)
    deco(p, 's_red', q)
    scr(p, V(x0 - 0.2, 0.42, 3.2), Z, True)
    scr(p, V(x0 - 0.2, 1.45, 3.2), Z, min_cx=0.1)
    decal(deco(pl, 'dash', K.letters(Shape(), 'STOPHOEKJE', facing(V(x0 + 0.004, 0.95, 3.42), -X), 0.15, 0.012, 0.005)))
    f = Fine()
    f.px.box(V(x0 - 0.36, 0.2, 4.46), V(x0, 1.2, 4.62), 0)
    f.px.box(V(x0 - 0.36, -0.38, 5.4), V(x0, 0.4, 5.56), 0)
    f.look(lambda q: q.box(V(x0 - 0.36, 0.2, 4.56), V(x0, 1.2, 4.62), 0.008).box(V(x0 - 0.36, -0.38, 5.5), V(x0, 0.4, 5.56), 0.008))

    def flight(q, a, b, n):
        for e in (0.03, 0.33):
            K.bar(q, a - X * e, b - X * e, 0.03, 0.06, X)
        for i in range(1, n):
            o = a.lerp(b, i / n)
            q.box(o - V(0.33, 0.06, 0.012), o + V(-0.03, 0.06, 0.012), 0.003)
    f.look(lambda q: [flight(q, V(x0, 1.95, 3.45), V(x0, 1.18, 4.6), 8), flight(q, V(x0, 1.1, 4.62), V(x0, 0.38, 5.52), 7)])
    p = part('fire_escape', 'knob', f)
    q = Shape()
    q.tube([V(x0 - 0.35, 1.95, 3.8), V(x0 - 0.35, 1.18, 4.92), V(x0 - 0.35, 0.2, 4.92)], [0.014] * 3, seg=5).tube([V(x0 - 0.35, 0.4, 5.86), V(x0 - 0.35, -0.37, 5.86)], [0.014] * 2, seg=5)
    for y, z in ((0.2, 4.62), (0.5, 4.62), (0.85, 4.62), (1.18, 4.62), (-0.37, 5.56), (0.0, 5.56), (0.4, 5.56)):
        q.cyl(V(x0 - 0.35, y, z + 0.15), 0.011, 0.3, seg=5)
    deco(p, 'knob', q)
    scr(p, V(x0 - 0.18, 0.72, 4.62), Z, True)
    scr(p, V(x0 - 0.18, 0.02, 5.56), Z, min_cx=0.1)


# ===================================================================== the village =====================================================================
def village():
    ri = 1.392
    T = []
    for k, (y0, y1, zt) in enumerate(((-0.375, 0.2, 2.98), (0.207, 0.74, 3.3), (0.747, 1.384, 3.72))):
        a = math.asin((zt - CZ) / ri)
        n = 16
        ang = [PI - a + (PI + 2 * a) * i / n for i in range(n + 1)]
        ol = lambda y: [V(CX + ri * math.cos(t), y, CZ + ri * math.sin(t)) for t in ang]  # noqa: E731, B023
        f = Fine()
        for s in (f, f.px):
            Shape.prism(s, ol(y0), Y * (y1 - y0), 0)
        p = part('street', 'shell_b', f)
        T.append(p)
        w = ri * math.cos(a)
        q = {'paving': Shape(), 'paving_b': Shape()}      # cobbles
        r = random.Random(k)
        for i in range(-8, 9):
            for j in range(round((y1 - y0) / 0.13)):
                x, y = CX + i * 0.17 + 0.085 * (j % 2), y0 + 0.065 + 0.13 * j
                if abs(x - CX) < w - 0.08:
                    q[r.choice(('paving', 'paving', 'paving_b'))].blob(V(x, y, zt), (0.077, 0.058, 0.016), seg=6, rings=3)
        for m, s in q.items():
            deco(p, m, s)
        if k:
            scr(p, V(CX + (-0.335, 0.3)[k - 1], y0, zt - 0.17), -Y, min_cx=0.0)
        else:
            scr(p, V(CX, y0, 2.63), -Y, True)
    steps = Shape()
    for i in range(3):
        steps.box(V(CX + 0.0, 0.207 - 0.09 * (3 - i), 2.98), V(CX + 0.36, 0.21, 3.08 + 0.1 * i), 0.008)
    deco(T[1], 'paving_b', steps)

    def house(name, st, x, k_, c_y, turn=0.0, k=1.0, flop=1, tall=0.0):
        main, trim, band = STYLE[st]
        zt = (2.98, 3.3, 3.72)[k_] + GAP
        h = 0.52 + tall

        def look(q):
            q.lathe([(0.25, 0.0), (0.265, 0.1), (0.27, h * 0.6), (0.262, h)], seg=20)

        def bits(d):
            d(trim, lambda q: q.lathe([(0.285, h - 0.05), (0.3, h), (0.26, h + 0.09), (0.19, h + 0.19), (0.1, h + 0.28), (0.02, h + 0.31)], seg=20).tube(*K.flowing([V(0, 0, h + 0.2), V(0.03 * flop, 0, h + 0.3), V(0.13 * flop, 0, h + 0.36), V(0.22 * flop, 0, h + 0.31)], [0.12, 0.09, 0.065, 0.045], 3), seg=10))
            d('foam', lambda q: q.blob(V(0.24 * flop, 0, h + 0.28), (0.06,) * 3, seg=9, rings=6).lathe([(0.27, 0), (0.29, 0.02), (0.29, 0.07), (0.27, 0.08)], seg=20))
            if band:
                d(band, lambda q: [q.lathe([(0.27, z - 0.025), (0.276, z), (0.27, z + 0.025)], seg=20) for z in ((0.16, 0.27, 0.38) if not tall else (0.16, 0.29, 0.42, 0.55, 0.68))])
            d('wood_b', lambda q: q.box(V(-0.17, -0.29, 0.0), V(-0.02, -0.21, 0.25), 0.012).cyl(V(-0.095, -0.25, 0.25), 0.075, 0.08, axis=Y, seg=14))
            d('window', lambda q: q.cyl(V(0.12, -0.24, 0.19), 0.06, 0.05, axis=Y, seg=14))
            d('white', lambda q: K.torus(q, V(0.12, -0.262, 0.19), 0.062, 0.014, Y, 14, 5).box(V(0.112, -0.272, 0.13), V(0.128, -0.262, 0.25)).box(V(0.06, -0.272, 0.182), V(0.18, -0.262, 0.198)))
            d('white', lambda q: q.cyl(V(0, -0.27, h - 0.13), 0.14, 0.1, axis=Y, seg=18, bev=0.012))
        p, d = on(T[k_], name, main, V(CX + x, c_y, zt), (0.24, 0.24), h + 0.2, look, turn, at=(0, -0.32, h - 0.13), n=-Y)
        bits(d)
        return p, d
    house('knitted_house', 'bee', -0.86, 1, 0.48, 14, flop=-1, tall=0.1)
    house('knitted_house', 'sea', 0.9, 1, 0.48, -14, tall=0.18)
    house('knitted_house', 'candy', -0.82, 2, 1.08, 8, flop=-1, tall=0.2)
    house('knitted_house', 'mint', 0.84, 2, 1.08, -8, tall=0.3)
    p, d = house('knitted_tower', 'school', 0.0, 2, 1.1, 0, tall=0.5)
    q, w = Shape(), Shape()                       # bushes, and lights from roof to roof
    for x, y, zt, k in ((-1.02, 0.02, 2.98, 1.0), (1.02, 0.05, 2.98, 0.9), (-0.42, 0.3, 3.3, 0.8), (0.62, 0.62, 3.3, 0.9), (-0.45, 0.86, 3.72, 1.0), (0.42, 0.84, 3.72, 0.9)):
        if abs(x) > 0.95:
            x *= 0.86
        for a, b in ((0, 0), (0.07, 0.03), (-0.06, 0.04)):
            q.blob(V(CX + x + a, y + b, zt + 0.05), (0.08 * k, 0.07 * k, 0.075 * k), seg=8, rings=5)
    deco(T[2], 'leaf', q)
    ln = [V(CX - 1.15 + 2.3 * t / 14, 0.62, 4.62 - 0.12 * math.sin(t / 14 * PI) - 0.07 * math.sin(t / 7 * PI) ** 2) for t in range(15)]
    deco(T[2], 'dark', rope(Shape(), ln, 0.008, 4))
    for i in range(1, 14, 2):
        w.blob(ln[i] - Z * 0.045, (0.04, 0.04, 0.05), seg=8, rings=5)
    deco(T[2], 'lamp', w)
    # who lives there
    p, d = folk('other_half', 'twin', V(CX + 0.02, -0.15, 2.987), 8, 1.0, None, arms=((-0.3, -0.16, 0.52), (0.3, -0.16, 0.52)), at='front')
    p, d = folk('trumpeter', 'plum', V(CX - 0.67, -0.05, 2.987), 16, 0.82, None, arms=((-0.06, -0.38, 0.6), (0.08, -0.42, 0.6)), at='front', smile=False)
    d('brass', lambda q: q.cyl(V(0.02, -0.42, 0.63), 0.016, 0.26, axis=Y, seg=8).cyl(V(0.02, -0.56, 0.63), 0.07, 0.08, axis=Y, r2=0.02, seg=14))
    p, d = folk('drummer', 'frog', V(CX + 0.67, -0.12, 2.987), -14, 0.76, T[0], arms=((-0.2, -0.26, 0.42), (0.2, -0.26, 0.42)), at=None)
    d('s_red', lambda q: q.cyl(V(0, -0.27, 0.26), 0.13, 0.16, seg=16))
    d('white', lambda q: q.cyl(V(0, -0.27, 0.345), 0.135, 0.02, seg=16).cyl(V(0, -0.27, 0.175), 0.135, 0.02, seg=16))
    d('wood', lambda q: q.cyl(V(-0.1, -0.27, 0.4), 0.01, 0.2, axis=V(1, 0, -0.5), seg=5).cyl(V(0.1, -0.27, 0.4), 0.01, 0.2, axis=V(-1, 0, -0.5), seg=5))
    p, d = folk('mayor', 'gent', V(CX - 0.32, 0.5, 3.307), 14, 0.86, T[1], arms=((-0.22, -0.2, 0.55), (0.2, -0.14, 0.3)))
    d('brass', lambda q: K.torus(q, V(0, 0.0, 0.4), 0.15, 0.016, V(0, -0.5, 1), 18, 5).blob(V(0, -0.17, 0.32), (0.045, 0.02, 0.05), seg=9, rings=6))
    d('black', lambda q: q.cyl(V(0, 0.05, 0.715), 0.15, 0.02, seg=18).cyl(V(0, 0.05, 0.78), 0.1, 0.13, seg=16))
    p, d = on(T[1], 'street_lamp', 'dash', V(CX + 0.38, 0.4, 3.307), (0.17, 0.17), 0.88, lambda q: q.cyl(V(0, 0, 0.35), 0.022, 0.7, seg=8).cyl(V(0, 0, 0.03), 0.08, 0.06, r2=0.04, seg=12).cyl(V(0, 0, 0.84), 0.15, 0.07, r2=0.12, seg=14))
    d('lamp', lambda q: q.blob(V(0, 0, 0.75), (0.09, 0.09, 0.09), seg=12, rings=8))


# ===================================================================== the door =====================================================================
def door():
    """Wide open, on the left. The window cleaner is at it: today everything has to shine."""
    hinge, t = V(CX - 1.44, Y0 - 0.26, CZ), math.radians(-118)
    ex = V(math.cos(t), math.sin(t), 0)           # from the hinge to the far side
    n = Z.cross(ex)                               # the side that was inside, where the glass bulges
    if n.y > 0:
        n = -n
    c = hinge + ex * 1.46
    fr = K.frame(c, ex, Z, ex.cross(Z))
    if ex.cross(Z).dot(n) < 0:
        fr = K.frame(c, -ex, Z, n)
    P = lambda r, a, w: fr @ V(r * math.cos(a), r * math.sin(a), w)  # noqa: E731
    prof = ((1.02, -0.08), (1.02, 0.06), (1.1, 0.1), (1.3, 0.1), (1.38, 0.03), (1.38, -0.05), (1.32, -0.08))
    q3 = fr.to_3x3()
    for k in range(2):
        f = Fine()
        a0, a1 = (-PI / 2 + 0.003, PI / 2 - 0.003) if k == 0 else (PI / 2 + 0.003, 3 * PI / 2 - 0.003)
        for bm, m, pr in ((f.bm, 28, prof), (f.px.bm, 10, ((1.03, -0.08), (1.03, 0.1), (1.37, 0.1), (1.37, -0.08)))):
            rows = [[bm.verts.new(P(r, a0 + (a1 - a0) * i / m, w)) for r, w in pr] for i in range(m + 1)]
            fs = [bm.faces.new(rows[0]), bm.faces.new(list(reversed(rows[-1])))]
            for u, v in zip(rows, rows[1:]):
                for j in range(len(pr)):
                    fs.append(bm.faces.new((u[j], v[j], v[(j + 1) % len(pr)], u[(j + 1) % len(pr)])))
                    fs[-1].smooth = bm is f.bm
            K.bmesh.ops.recalc_face_normals(bm, faces=fs)
        p = part('door_ring', 'shell', f)
        for j, a in enumerate((a0 + 0.75, a1 - 0.75)):
            scr(p, P(1.2, a, 0.1), q3 @ Z, not j, 0.1 * j)
        if (q3 @ X).dot(ex) * (1 if k == 0 else -1) > 0:   # the handle on the far side
            s = 1 if k == 0 else -1
            deco(p, 'knob', Shape().box(V(s * 1.24 - 0.09, -0.3, -0.16), V(s * 1.24 + 0.09, 0.3, -0.06), 0.03, fr))
        else:
            H = p
    f = Fine()
    q = Matrix.Translation(c) @ q3.to_4x4()
    f.px.cyl(c - n * 0.0, 1.01, 0.16, axis=n, seg=24)
    ro = [(1.012, -0.07), (1.012, 0.07), (0.98, 0.16), (0.94, 0.36), (0.82, 0.52), (0.6, 0.62), (0.3, 0.67), (0, 0.68)]
    K.turned(f, ro, c, n, 40)
    f.px = Shape()
    f.px.cyl(c, 1.005, 0.14, axis=n, seg=24)
    f.px.cyl(c + n * 0.33, 0.8, 0.5, axis=n, r2=0.6, seg=16)
    g = part('door_glass', 'glass', f)
    q = Shape()                                   # a light rim, with the screws in it
    K.torus(q, c + n * 0.1, 0.965, 0.035, n, 44, 6)
    deco(g, 'port', q)
    for j, a in enumerate((0.35, 2.8)):
        o = P(0.0, a, 0) + (q3 @ V(math.cos(a), math.sin(a), 0)) * 0.7 + n * 0.55
        w = (q3 @ V(math.cos(a), math.sin(a), 0) * 0.35 + n).normalized()
        o, w = K.hit(g, c + n * 2 + (q3 @ V(math.cos(a), math.sin(a), 0)) * 0.55, -n)
        deco(g, 'port', Shape().cyl(o + w * 0.012, 0.15, 0.04, axis=w, seg=18, bev=0.008))
        scr(g, o + w * 0.034, w, not j, 0.1 * j)
    # the hinge
    f = solid(V(CX - 1.93, Y0 - 0.24, CZ - 0.36), V(CX - 1.64, Y0 - 0.007, CZ + 0.36), lambda s: s.box(V(CX - 1.93, Y0 - 0.12, CZ - 0.36), V(CX - 1.64, Y0 - 0.007, CZ + 0.36), 0.03).cyl(V(CX - 1.7, Y0 - 0.17, CZ), 0.085, 0.66, seg=16, bev=0.02))
    p = part('hinge', 'port', f)
    scr(p, V(CX - 1.79, Y0 - 0.24, CZ), -Y, True)
    # the window cleaner's cradle hangs from the rim
    o = c + n * 0.98 - Z * 0.62
    ang = math.degrees(math.atan2(n.y, n.x)) + 90
    g_ = at_(o, ang + 180)
    f = Fine()
    f.px.box(V(-0.42, -0.2, 0), V(0.42, 0.2, 0.17), 0, g_)
    f.look(lambda s: into(s, lambda u: u.box(V(-0.42, -0.2, 0), V(0.42, 0.2, 0.05), 0.01).box(V(-0.42, -0.2, 0.0), V(0.42, -0.17, 0.14), 0.008).box(V(-0.42, 0.17, 0.0), V(0.42, 0.2, 0.14), 0.008), g_))
    p = part('cradle', 'wood', f)
    top = c + Z * 1.34
    q = Shape()
    for e in (-0.38, 0.38):
        a = g_ @ V(e, 0, 0.1)
        q.tube([a, V(a.x, a.y, top.z + 0.02), V(a.x, a.y, 0) - V(n.x, n.y, 0) * 0.95 + Z * (top.z + 0.02)], [0.011] * 3, seg=5)
    deco(p, 'dark', q)
    scr(p, g_ @ V(-0.26, 0, 0.17), Z, True)
    p, d = folk('window_cleaner', 'carrot', g_ @ V(0.12, 0.0, 0.18), ang + 180, 0.95, p, arms=((-0.2, -0.36, 0.62), (0.2, -0.14, 0.34)))
    d('yellow', lambda q: q.box(V(-0.29, -0.42, 0.58), V(-0.11, -0.34, 0.68), 0.02))
    d('blue', lambda q: q.lathe([(0.07, 0.12), (0.09, 0.28), (0.075, 0.27), (0.0, 0.26)], V(0.24, -0.14, 0), seg=12))
    d('foam', lambda q: [q.blob(V(0.24 + a, -0.14 + b_, 0.29), (0.045, 0.045, 0.04), seg=7, rings=5) for a, b_ in ((-0.03, 0), (0.03, 0.02), (0, -0.04))])


# ===================================================================== the ironing board =====================================================================
BZ = 2.76


def ironing_board():
    x0, x1, y0, y1 = CX - 0.85, 4.25, -2.2, -1.06
    ym, hw = (y0 + y1) / 2, (y1 - y0) / 2
    f = Fine()
    xs = 1.55
    for k, (a, b) in enumerate(((x0, xs - 0.004), (xs + 0.004, x1))):
        f = Fine()
        if k == 0:                                # the nose
            ol = [V(b, y0, 2.6), V(a + 0.9, y0, 2.6), V(a + 0.4, y0 + 0.13, 2.6), V(a + 0.08, ym - 0.24, 2.6), V(a, ym, 2.6), V(a + 0.08, ym + 0.24, 2.6), V(a + 0.4, y1 - 0.13, 2.6), V(a + 0.9, y1, 2.6), V(b, y1, 2.6)]
            for s in (f, f.px):
                Shape.prism(s, ol, Z * (BZ - 2.6), 0)
        else:
            bx(a, b, y0, y1, 2.6, BZ, 0.4, f)
        p = part('ironing_board', 'board', f, bev=0.03)
        FLOOR['board', k] = p
        q = Shape()
        for i in range(14):                       # a striped cover
            u = x0 + 0.35 + 0.4 * i
            if a + 0.3 < u < b - 0.15:
                R.quad(q, [V(u, y0 + 0.05, BZ + 0.003), V(u + 0.16, y0 + 0.05, BZ + 0.003), V(u + 0.16, y1 - 0.05, BZ + 0.003), V(u, y1 - 0.05, BZ + 0.003)], Z) if u > a + 0.8 or k else None
        if q.bm.faces:
            decal(deco(p, 'board_b', q))
        else:
            q.bm.free()
        scr(p, V((a + b) / 2 + (0.35 if k else 0.25), y0, 2.68), -Y, True)
        scr(p, V(a + 0.35 if k else a + 1.0, y0 + 0.2, BZ), Z, min_cx=0.1)
    del FLOOR['board', 0], FLOOR['board', 1]
    # two pairs of legs
    zt = 2.593
    for x in (0.45, 3.1):
        f = Fine()
        f.px.box(V(x - 0.5, ym - 0.42, ZF), V(x + 0.5, ym + 0.42, ZF + 0.17), 0)
        f.px.box(V(x - 0.2, ym - 0.2, ZF + 0.1715), V(x + 0.2, ym + 0.2, zt), 0)
        for e in (-1, 1):
            f.look(lambda q: q.tube([V(x - e * 0.5, ym - 0.42, ZF + 0.03), V(x - e * 0.5, ym + 0.42, ZF + 0.03)], [0.035] * 2, seg=8) and [q.tube([V(x - e * 0.5, ym + s * (0.3 if e > 0 else 0.24), ZF + 0.03), V(x + e * 0.42, ym + s * (0.3 if e > 0 else 0.24), zt - 0.03)], [0.03] * 2, seg=8) for s in (-1, 1)] and q.tube([V(x + e * 0.42, ym - 0.3, zt - 0.03), V(x + e * 0.42, ym + 0.3, zt - 0.03)], [0.03] * 2, seg=8))
        p = part('board_legs', 'dash', f)
        q = Shape()
        for e in (-1, 1):
            for s in (-1, 1):
                q.cyl(V(x + e * 0.5, ym + s * 0.42, ZF + 0.036), 0.05, 0.1, axis=Y, seg=10)
        deco(p, 'black', q)
        deco(p, 'dash', Shape().cyl(V(x, ym - 0.32, ZF + 0.49), 0.16, 0.06, axis=Y, seg=18))
        scr(p, V(x, ym - 0.36, ZF + 0.49), -Y, True)
        anchor(R.host_at(FLOOR, x, ym), V(x, ym, FZ), Z)


def steam_iron(host_l, host_r):
    """The FUUT, line 7: from the ironing basket, by way of the sleeve, to the porthole."""
    z = BZ + GAP
    c = V(3.15, -1.63, z)
    k = 1.0

    def outline(sx, sy, zz, tip=1.0):
        P = [(0.85, 0.42), (0.85, -0.42), (-0.1, -0.44), (-0.6, -0.27), (-0.98 * tip, 0.0), (-0.6, 0.27), (-0.1, 0.44)]
        pts = [(x, y) for x, y in P]
        for _ in range(2):                        # rounder
            pts = [((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25) if h == 0 else (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)) for a, b in zip(pts, pts[1:] + pts[:1]) for h in (0, 1)]
        return [V(x * sx, y * sy, zz) for x, y in pts]
    f = Fine()
    f.px.box(c + V(-0.8, -0.4, 0), c + V(0.8, 0.4, 0.16), 0)
    f.px.box(c + V(0.801, -0.36, 0), c + V(1.06, 0.36, 0.12), 0)
    f.look(lambda q: place(q.prism(outline(1, 1, 0), Z * 0.09, 0.012).box(V(0.6, -0.36, 0.0), V(1.06, 0.36, 0.09), 0.02), Matrix.Translation(c)))
    p = part('iron_sole', 'steel', f)
    d = lambda m, fn: deco(p, m, into(Shape(), fn, Matrix.Translation(c)))  # noqa: E731
    anchor(host_r, c - Z * GAP, Z)
    d('dash', lambda q: q.prism(outline(0.94, 0.92, 0.09), Z * 0.07, 0.006))
    d('wood', lambda q: q.box(V(0.78, -0.34, 0.09), V(1.02, 0.34, 0.12), 0.006))
    scr(p, c + V(0.9, 0.17, 0.12), Z, True)
    o = c + V(0, 0, 0.167)

    def hull(q):
        K.loft(q, [outline(0.9 * a, 0.88 * a, w, 1.0) for a, w in ((1.0, 0.0), (1.0, 0.12), (0.93, 0.26), (0.78, 0.36), (0.6, 0.4))])
    b, d = on(p, 'iron_hull', 'iron', o, (0.62, 0.32), 0.4, hull, at=False)
    scr(b, o + V(0.0, -0.32, 0.18), -Y, True)
    scr(b, o + V(0.0, 0.32, 0.18), Y, min_cx=0.1)
    d('white', lambda q: q.cyl(V(0.0, -0.345, 0.17), 0.17, 0.08, axis=Y, seg=22, bev=0.01).cyl(V(0.0, 0.345, 0.17), 0.17, 0.08, axis=Y, seg=22, bev=0.01))
    for s in (-1, 1):
        fr = facing(o + V(0.47, s * 0.395, 0.14), Y * s)
        decal(deco(b, 'white', K.letters(Shape(), 'FUUT', fr, 0.16, 0.05, 0.005)))
    decal(deco(b, 'yellow', K.letters(Shape(), '7', facing(o + V(0.77, 0, 0.17), X), 0.22, 0.03, 0.006)))
    # the handle is the wheelhouse roof
    u = o + V(0.16, 0, 0.407)
    f = Fine()
    f.px.box(V(-0.5, -0.17, 0.0), V(0.5, 0.17, 0.12), 0, at_(u, 0))
    f.px.box(V(-0.5, -0.17, 0.1215), V(-0.36, 0.17, 0.62), 0, at_(u, 0))
    f.px.box(V(0.36, -0.17, 0.1215), V(0.5, 0.17, 0.62), 0, at_(u, 0))
    f.px.box(V(-0.5, -0.17, 0.6215), V(0.5, 0.17, 0.78), 0, at_(u, 0))
    f.look(lambda q: into(q, lambda s: rope(s, *K.flowing([V(-0.42, 0, 0.0), V(-0.44, 0, 0.3), V(-0.4, 0, 0.62), V(-0.1, 0, 0.7), V(0.3, 0, 0.68), V(0.44, 0, 0.5), V(0.42, 0, 0.0)], [0.1, 0.085, 0.09, 0.095, 0.095, 0.085, 0.1], 4), seg=12).box(V(-0.5, -0.15, 0), V(0.5, 0.15, 0.05), 0.015), at_(u, 0)))
    h = part('iron_handle', 'iron_b', f)
    deco(h, 'yellow', Shape().cyl(u + V(0.1, 0, 0.755), 0.16, 0.05, seg=20, bev=0.01))
    scr(h, u + V(0.1, 0, 0.78), Z, True)
    for i, (st, dx) in enumerate((('sea', -0.19), ('bee', 0.13))):     # passengers
        body, bits, H = sock(st, ((-0.2, -0.05, 0.62), (0.18, -0.1, 0.3)) if i == 0 else ((-0.18, -0.1, 0.3), (0.2, -0.05, 0.6)))
        g = at_(u + V(dx, 0.0, -0.04), -14 + 20 * i, 0.68)
        deco(h, STYLE[st][0], into(Shape(), body, g))
        bits(lambda m, fn, g=g: deco(h, m, into(Shape(), fn, g)))
    # the captain at the bow
    p, d = folk('captain', 'gent', o + V(-0.53, 0, 0.407), -78, 0.78, b, arms=((-0.05, -0.2, 0.6), (0.2, -0.08, 0.3)), at=(0, 0.04, 0.68))
    d('white', lambda q: q.cyl(V(0, 0.03, 0.75), 0.15, 0.08, r2=0.17, seg=18))
    d('black', lambda q: q.cyl(V(0, 0.03, 0.71), 0.14, 0.05, seg=18).box(V(-0.09, -0.16, 0.69), V(0.09, -0.08, 0.705), 0.004))
    # its steam, and the flex
    s = Shape()
    for x, y, zz, r in ((0.98, -0.14, 0.32, 0.12), (1.04, -0.1, 0.52, 0.16), (0.96, -0.16, 0.78, 0.19), (1.06, 0.0, 1.04, 0.16), (0.98, -0.06, 1.25, 0.1)):
        s.blob(c + V(x - 0.02, y, zz), (r, r, r * 0.9), seg=11, rings=7)
    deco(b, 'steam', s)
    # who comes looking, and the photograph
    p, d = folk('newcomer', 'twin', V(1.12, -1.56, z), -22, 1.0, host_l, arms=((-0.12, -0.36, 0.42), (0.23, -0.02, 0.24)), look_=-24)
    d('paper', lambda q: q.box(V(-0.2, -0.4, 0.36), V(0.0, -0.385, 0.6), 0.003))
    d('s_red', lambda q: q.tube([V(-0.1, -0.41, 0.4), V(-0.1, -0.41, 0.51), V(-0.15, -0.41, 0.54)], [0.022, 0.024, 0.02], seg=6))
    suitcase(d, 'leather', (0.26, 0.0, 0.02), 1.1, 80)
    # a red carpet up to the door
    f = Fine()
    f.px.box(V(CX - 0.24, -1.4, BZ + GAP), V(CX + 0.24, -0.95, BZ + 0.17), 0)
    f.look(lambda q: q.box(V(CX - 0.3, -1.45, BZ + GAP), V(CX + 0.3, -1.2, BZ + 0.09), 0.012).box(V(CX - 0.3, -1.2, BZ + GAP), V(CX + 0.3, -0.93, BZ + 0.17), 0.012))
    p = part('carpet_steps', 'wood', f)
    q = Shape()
    path = [V(0, -1.75, BZ + 0.012), V(0, -1.46, BZ + 0.014), V(0, -1.455, BZ + 0.1), V(0, -1.21, BZ + 0.1), V(0, -1.205, BZ + 0.18), V(0, -0.9, BZ + 0.18), V(0, -0.72, BZ + 0.2)]
    K.sheet(q, [[pt + X * (CX + w) for w in (-0.2, 0.0, 0.2)] for pt in path], 0.014)
    deco(p, 'carpet', q)
    scr(p, V(CX, -1.07, BZ + 0.185), Z, True)


# ===================================================================== the room =====================================================================
def room():
    z0 = FZ + 0.006
    d0, d1 = OUT, -TH - 0.006
    FLAP = (-2.45, -1.65, z0, z0 + 0.95)
    WIN = (1.5, 2.6, 3.05, 4.15)
    P, F = {}, {}
    cuts_i, cuts_o = (GY0 + 0.05, -1.2, 1.25, GY1 - 0.05), (GY0 + 0.05, -1.05, 1.45, GY1 - 0.05)
    holes = (FLAP, None, WIN)
    for k in range(3):
        a, b = cuts_i[k] + 0.002, cuts_i[k + 1] - 0.002
        P[k] = p = LEFT.slab(B, 'wall', 'plaster', a, b, -TH, 0, z0, WT, holes[k])
        sk = (lambda u, z, a=a, h=holes[k]: h[0] - 0.02 < u + a < h[1] + 0.02 and h[2] - 0.02 < z < h[3] + 0.02) if holes[k] else None
        # tiles up to shoulder height, with a coloured border
        q = {'wtile': Shape(), 'wtile_b': Shape(), 'grout': Shape()}
        lo, hi = z0 + 0.02, 3.0
        R.quad(q['grout'], [LEFT.at(u, 0.002, z) for u, z in ((a + 0.005, lo), (b - 0.005, lo), (b - 0.005, hi), (a + 0.005, hi))], X) if not (holes[k] is FLAP) else [R.quad(q['grout'], [LEFT.at(u, 0.002, z) for u, z in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], X) for u0, u1, v0, v1 in ((a + 0.005, FLAP[0], lo, hi), (FLAP[1], b - 0.005, lo, hi), (FLAP[0], FLAP[1], FLAP[3], hi))]
        w = 0.232
        r = random.Random(k)
        for i in range(-20, 20):
            for j in range(6):
                e = R.clip([(i * w + 0.006, lo + j * w + 0.006), (i * w + w - 0.006, lo + j * w + 0.006), (i * w + w - 0.006, lo + j * w + w - 0.006), (i * w + 0.006, lo + j * w + w - 0.006)], a + 0.01, b - 0.01, lo, hi)
                if len(e) > 2:
                    um, zm = sum(t[0] for t in e) / len(e), sum(t[1] for t in e) / len(e)
                    if sk and sk(um - a, zm):
                        continue
                    R.quad(q['wtile_b' if r.random() < 0.3 else 'wtile'], [LEFT.at(u, 0.004, z) for u, z in e], X)
        R.paint(B, p, q)
        q = Shape()
        LEFT.box(q, a + 0.004, b - 0.004, -0.01, 0.045, 3.0, 3.07, 0.012)
        LEFT.box(q, a + 0.004, b - 0.004, -0.01, 0.035, WT - 0.09, WT - 0.002, 0.01)
        deco(p, 'white', q)
        a, b = cuts_o[k] + 0.002, cuts_o[k + 1] - 0.002
        h = holes[k]
        F[k] = p = LEFT.slab(B, 'brick_wall', 'brick', a, b, d0, d1, z0, WT, h)
        sk = (lambda u, z, a=a, h=h: h[0] - 0.04 < u + a < h[1] + 0.04 and h[2] - 0.04 < z < h[3] + 0.04) if h else None
        R.masonry(B, p, LEFT.at(a, OUT, 0), Y, b - a, -X, z0, WT, 0.27, 0.105, ('brick_b', 'brick_c'), 'mortar', 0.35, sk, 0.01, k)
    for k, u, z, mc in ((0, -3.1, 2.6, 0), (0, -1.5, 4.2, 0), (0, -3.1, 4.2, 0.15), (1, -0.75, 4.3, 0), (1, 1.2, 2.4, 0), (1, -0.75, 2.5, 0.2), (2, 1.75, 2.5, 0), (2, 3.0, 2.3, 0), (2, 3.0, 4.2, 0.15)):
        scr(F[k], LEFT.at(u, OUT, z), -X, not mc, mc)
    for k, u, z in ((0, -2.9, 3.6), (0, -1.45, 2.4), (1, -0.6, 3.6), (1, 1.1, 2.7), (2, 2.4, 2.4), (2, 3.0, 3.6)):
        anchor(P[k], LEFT.at(u, -TH, z), -X, 0 if z < 3 else 0.1)
    z1 = WT + 0.006
    for a, b in ((GY0 + 0.0, -0.05), (-0.042, GY1)):
        p = part('ledge', 'white', Fine().box(V(LX + OUT - 0.09, a, z1), V(LX + 0.09, b, z1 + 0.16), 0, step=0.4), bev=0.025)
        for t, mc in ((0.2, 0), (0.8, 0.1)):
            scr(p, V(LX + OUT / 2, a + (b - a) * t, z1 + 0.16), Z, not mc, mc)
    for k, u in ((0, -2.0), (1, 0.6), (2, 2.4)):
        anchor(P[k], V(LX - 0.09, u, WT), Z)
    R.window(B, LEFT, WIN, 2 * TH + 0.006, 'white', cols=2, rows=2)
    R.casing(B, P[2], LEFT, WIN, 'white', 0, 0.08, 'white')
    R.casing(B, F[2], LEFT, WIN, 'white', OUT, 0.08, 'paving', side=-1)
    # ----- the cat flap: the newcomers' entrance. One is halfway
    R.casing(B, P[0], LEFT, FLAP, 'dash', 0, 0.07)
    R.casing(B, F[0], LEFT, FLAP, 'dash', OUT, 0.07, side=-1)
    f = Fine()
    LEFT.box(f, FLAP[0] + 0.02, FLAP[1] - 0.02, -0.26, -0.08, FLAP[3] - 0.33, FLAP[3] - 0.01, step=0.2)
    p = part('cat_flap', 'knob', f, bev=0.01)
    g = Shape()
    a, b = LEFT.at(FLAP[0] + 0.05, -0.1, FLAP[3] - 0.31), LEFT.at(FLAP[1] - 0.05, -0.1, FLAP[3] - 0.31)
    g.prism([a, b, b + V(0.42, 0, -0.22), a + V(0.42, 0, -0.22)], V(0.02, 0, 0.04), 0.004)
    deco(p, 'knob', g)
    scr(p, LEFT.at((FLAP[0] + FLAP[1]) / 2, -0.08, FLAP[3] - 0.17), X, True)
    scr(p, LEFT.at((FLAP[0] + FLAP[1]) / 2, -0.26, FLAP[3] - 0.17), -X, min_cx=0.1)
    R.words(B, F[0], 'white', 'INGANG', LEFT.at(-2.05, OUT - 0.032, FLAP[3] + 0.22), -X, 0.16, 0.02, 0.004)
    deco(F[0], 'dash', LEFT.box(Shape(), -2.55, -1.55, OUT - 0.03, OUT + 0.01, FLAP[3] + 0.1, FLAP[3] + 0.34, 0.015))
    # an enamel sign on the bricks: no stockings
    deco(F[0], 'dash', LEFT.box(Shape(), -0.75, 0.35, OUT - 0.03, OUT + 0.01, 3.1, 3.72, 0.015))
    for t, z_ in (('GEEN', 3.55), ('KOUSEN', 3.28)):
        R.words(B, F[0], 'white', t, LEFT.at(-0.2, OUT - 0.032, z_), -X, 0.19, 0.02, 0.004)
    folk('halfway_in', 'carrot', V(LX - 0.15, -2.05, ZF), 90, 0.8, None, at='front', arms=((-0.2, -0.2, 0.45), (0.2, -0.2, 0.45)))
    # ----- the notice board: missing
    f = Fine()
    LEFT.box(f, -3.35, -1.55, 0.007, 0.075, 3.3, 4.35, step=0.4)
    p = part('notice_board', 'cork', f, bev=0.008)
    q = Shape()
    for u0, u1, v0, v1 in ((-3.4, -1.5, 3.25, 3.31), (-3.4, -1.5, 4.34, 4.4), (-3.4, -3.34, 3.31, 4.34), (-1.56, -1.5, 3.31, 4.34)):
        LEFT.box(q, u0, u1, 0.007, 0.1, v0, v1, 0.012)
    deco(p, 'wood_b', q)
    for i, (u, m1, m2) in enumerate(((-3.02, 's_red', 's_white'), (-2.44, 's_yellow', 's_navy'), (-1.87, 's_green', 's_yellow'))):
        g = facing(LEFT.at(u, 0.076, 3.83), X) @ Matrix.Rotation((0.05, -0.04, 0.06)[i], 4, 'Z')
        decal(deco(p, 'paper', Shape().box(V(-0.25, -0.36, 0), V(0.25, 0.36, 0.008), 0, g)))
        decal(deco(p, 'red', K.letters(Shape(), 'VERMIST', g @ Matrix.Translation(V(0, 0.27, 0.009)), 0.09, 0.006, 0.003)))
        s = lambda k_, w, q_: q_.prism([g @ V(a * k_ - 0.02, b_ * k_ - 0.02, 0.008) for a, b_ in ((-0.02, 0.2), (0.12, 0.2), (0.12, -0.02), (0.08, -0.12), (-0.1, -0.16), (-0.17, -0.1), (-0.14, -0.04), (-0.02, 0.0))], g.to_3x3() @ Z * w, 0)  # noqa: E731, B023
        decal(deco(p, m1, s(1.0, 0.008, Shape())))
        decal(deco(p, m2, Shape().prism([g @ V(a, b_, 0.012) for a, b_ in ((-0.045, 0.13), (0.105, 0.13), (0.105, 0.185), (-0.045, 0.185))], g.to_3x3() @ Z * 0.008, 0)))
        decal(deco(p, 'black', K.letters(Shape(), ('LINKS', 'RECHTS', 'LINKS')[i], g @ Matrix.Translation(V(0, -0.28, 0.009)), 0.065, 0.006, 0.002)))
    for u, mc in ((-2.73, 0), (-2.155, 0.1)):
        scr(p, LEFT.at(u, 0.075, 4.22 if mc == 0 else 3.42), X, not mc, mc)


def desk():
    """Where every newcomer is measured and written down."""
    x, y = -2.2, -2.75
    p, d = stand('counter', 'wood', x, y, (0.52, 0.24), 0.52, lambda q: q.box(V(-0.5, -0.2, 0), V(0.5, 0.2, 0.46), 0.012).box(V(-0.55, -0.25, 0.46), V(0.55, 0.24, 0.52), 0.012), turn=0, at=(-0.34, 0, 0.52))
    R.sign(d, B, p, at_(V(x, y, ZF)), 'LOKET 7', 'dash', 'white', (0, -0.222, 0.26), 0.84, 0.24, 0.14)
    d('paper', lambda q: q.box(V(-0.08, -0.17, 0.52), V(0.2, 0.05, 0.56), 0.006).box(V(-0.05, -0.15, 0.56), V(0.17, 0.03, 0.566), 0.0))
    d('red', lambda q: q.cyl(V(0.38, 0.02, 0.55), 0.07, 0.05, seg=16).blob(V(0.38, 0.02, 0.585), (0.02, 0.02, 0.02), seg=6, rings=4))
    p, d = floor_folk('clerk', 'granny', x, y + 0.52, 0, 1.0, arms=((-0.2, -0.24, 0.52), (0.12, -0.28, 0.56)), nod=10)
    d('brass', lambda q: [K.torus(q, V(e * 0.057, -0.155, 0.712), 0.05, 0.008, Y, 14, 4) for e in (-1, 1)])
    # a very long one gets measured
    x, y = -3.0, -2.95
    p, d = floor_folk('measured_sock', 'school', x + 0.0, y - 0.0, 30, 0.95, arms=((-0.17, -0.06, 0.2), (0.17, -0.06, 0.2)))
    d('yellow', lambda q: q.box(V(-0.3, 0.02, 0.0), V(-0.24, 0.05, 0.95), 0.003))
    d('black', lambda q: [q.box(V(-0.3, 0.012, 0.08 * i), V(-0.27 + 0.015 * (i % 2), 0.018, 0.08 * i + 0.012)) for i in range(1, 12)])


def crowd():
    # ----- front: the welcoming committee under the ironing board
    p, d = floor_folk('flag_waver', 'sea', -0.55, -2.75, 24, 0.95, arms=((-0.24, -0.12, 0.62), (0.2, -0.12, 0.35)))
    R.hold(d, 'wood', (-0.24, -0.12, 0.45), (-0.24, -0.12, 1.15), 0.012)
    d('s_red', lambda q: K.sheet(q, [[V(-0.24 + 0.36 * a / 4, -0.12 + 0.03 * math.sin(a * 1.5), 0.92 + 0.22 * b_ / 2) for b_ in range(3)] for a in range(5)], 0.012))
    d('s_white', lambda q: K.sheet(q, [[V(-0.24 + 0.362 * a / 4, -0.122 + 0.03 * math.sin(a * 1.5), 1.0 + 0.07 * b_ / 2) for b_ in range(3)] for a in range(5)], 0.017))
    p, d = floor_folk('stilt_walker', 'candy', 0.45, -2.85, -8, 0.85, base=0.5, arms=((-0.2, -0.06, 0.14), (0.2, -0.06, 0.14)))
    d('wood', lambda q: [q.box(V(s * 0.2 - 0.03, -0.1, 0.0), V(s * 0.2 + 0.03, -0.02, 0.72), 0.006).box(V(s * 0.1 - 0.06, -0.1, 0.44), V(s * 0.1 + 0.06, 0.12, 0.5), 0.006) for s in (-1, 1)], raw=True)
    d('steel', lambda q: [K.torus(q, V(s * 0.2, -0.06, 0.3), 0.045, 0.012, X, 12, 5) for s in (-1, 1)], raw=True)
    p, d = floor_folk('sweeper', 'mint', 1.55, -2.65, 35, 0.95, arms=((-0.06, -0.24, 0.42), (0.1, -0.24, 0.26)))
    R.hold(d, 'wood', (-0.12, -0.24, 0.75), (0.16, -0.24, 0.04), 0.014)
    d('yellow', lambda q: q.box(V(0.02, -0.29, 0.0), V(0.3, -0.19, 0.07), 0.01))
    d('dust', lambda q: [q.blob(V(0.4 + 0.07 * i, -0.24 + 0.05 * (i % 2), 0.04), (0.06, 0.05, 0.045), seg=7, rings=5) for i in range(3)])
    # ----- the shark slippers: a pair that has never been apart
    def slipper(q):
        q.box(V(-0.16, -0.33, 0), V(0.16, 0.33, 0.05), 0.018)
        K.blend(q, [(V(0, 0.16, 0.12), (0.17, 0.2, 0.12)), (V(0, -0.13, 0.17), (0.17, 0.22, 0.17))], 0.05)
        q.prism([V(-0.016, 0.13, 0.2), V(-0.016, -0.1, 0.32), V(-0.016, 0.12, 0.53), V(-0.016, 0.18, 0.5)], X * 0.032, 0.008)
        q.prism([V(-0.016, 0.29, 0.08), V(-0.016, 0.47, 0.26), V(-0.016, 0.44, 0.08)], X * 0.032, 0.008)
        for s in (-1, 1):
            q.prism([V(s * 0.13, -0.13, 0.08), V(s * 0.3, 0.03, 0.07), V(s * 0.13, 0.03, 0.08)], Z * 0.026, 0.005)
    for k, (x, y, t) in enumerate(((3.05, -2.75, -28), (3.62, -2.6, -34))):
        p, d = stand('shark_slipper', 'shark', x, y, (0.18, 0.34), 0.35, slipper, t, at=(0, -0.13, 0.35))
        d('red', lambda q: q.blob(V(0, -0.3, 0.12), (0.125, 0.06, 0.055), seg=14, rings=7))
        d('white', lambda q: [q.cyl(V(-0.1 + 0.033 * i, -0.35 + 0.008 * abs(i - 3), 0.15), 0.016, 0.047, axis=-Z, r2=0.002, seg=4, smooth=False) for i in range(7)] and [q.blob(V(s * 0.1, -0.265, 0.265), (0.04, 0.035, 0.04), seg=9, rings=6) for s in (-1, 1)])
        d('black', lambda q: [q.blob(V(s * 0.108, -0.297, 0.265), (0.019, 0.016, 0.022), seg=7, rings=5) for s in (-1, 1)])
        if k == 0:                                # a present, on a string
            d('s_pink', lambda q: q.box(V(-0.15, -0.78, 0.0), V(0.15, -0.5, 0.24), 0.012))
            d('yellow', lambda q: q.box(V(-0.156, -0.665, -0.0), V(0.156, -0.615, 0.247), 0.003).box(V(-0.025, -0.786, 0.0), V(0.025, -0.494, 0.247), 0.003) and [K.torus(q, V(s * 0.06, -0.64, 0.27), 0.05, 0.014, V(0.3 * s, 1, 0), 12, 5) for s in (-1, 1)] and q.tube([V(0, -0.5, 0.2), V(0.0, -0.4, 0.12), V(0, -0.33, 0.1)], [0.01] * 3, seg=5))
    # ----- right: two fold a towel as big as a sail
    x, y0, y1 = 3.0, 0.1, 1.45
    a, d = floor_folk('towel_folder', 'bee', x, y0, 180, 1.0, arms=((-0.2, -0.26, 0.6), (0.2, -0.26, 0.6)), nod=-8)
    b, e = floor_folk('towel_folder', 'sea', x + 0.05, y1, 0, 1.0, arms=((-0.2, -0.26, 0.6), (0.2, -0.26, 0.6)), nod=-8)
    rows = []
    for i in range(13):
        t = i / 12
        rows.append([V(x + 0.05 * t + w, y0 + 0.26 + (y1 - y0 - 0.52) * t, ZF + 0.62 - 0.34 * 4 * t * (1 - t) + 0.02 * math.sin(w * 20)) for w in (-0.42, -0.21, 0, 0.21, 0.42)])
    deco(a, 'towel', K.sheet(Shape(), rows, 0.03))
    for i in (2, 9):
        q = [[p_ + Z * 0.006 for p_ in r_] for r_ in rows[i:i + 2]]
        deco(a, 'towel_b', K.sheet(Shape(), q, 0.042))
    # the laundry basket behind them
    p, d = stand('laundry_basket', 'wicker', 3.55, 2.55, (0.62, 0.46), 0.95, lambda q: into(q, lambda s: s.lathe([(0.5, 0), (0.6, 0.6), (0.62, 0.66), (0.56, 0.66), (0.5, 0.4), (0, 0.38)], seg=30), Matrix.Diagonal((1, 0.74, 1, 1))), at=(0, 0, 0.95))
    d('wood_b', lambda q: [into(q, lambda s, z_=z_, r_=r_: K.torus(s, V(0, 0, z_), r_, 0.03, seg=30, ring=6), Matrix.Diagonal((1, 0.74, 1, 1))) for z_, r_ in ((0.06, 0.515), (0.3, 0.56), (0.62, 0.615))])
    for i, (m, o, w) in enumerate((('towel', (-0.2, 0.05, 0.68), (0.62, 0.6, 0.3)), ('s_pink', (0.22, -0.08, 0.7), (0.56, 0.5, 0.3)), ('s_yellow', (0.0, 0.1, 0.8), (0.52, 0.42, 0.26)))):
        d(m, lambda q, o=o, w=w, i=i: K.pillow(q, V(*o), w, Matrix.Rotation(0.5 * i - 0.3, 4, 'Z'), n=9))
    # the plug is out
    p, d = stand('plug', 'white', 3.75, 0.55, (0.17, 0.17), 0.3, lambda q: q.cyl(V(0, 0, 0.14), 0.14, 0.26, axis=V(0, 0.2, 1), seg=18, bev=0.03), turn=20)
    d('steel', lambda q: [q.cyl(V(a_, 0.03, 0.33), 0.022, 0.14, seg=8) for a_ in (-0.06, 0.06)])
    d('dark', lambda q: rope(q, *K.flowing([V(0, -0.05, 0.03), V(-0.2, -0.3, 0.025), V(0.1, -0.62, 0.025), V(-0.35, -0.8, 0.03), V(-1.3, -0.6, 0.03)], [0.022] * 5, 5), seg=6))


def behind():
    """Nobody has hoovered here since the machine was put down."""
    # ----- the drive: one sock, one bicycle
    cx, cy = CX + 0.36, 2.28
    f = Fine()
    host = R.host_at(FLOOR, cx, cy + 0.3)
    p = K.bicycle(B, 'drive_bicycle', V(cx, cy + 0.02, ZF), X, 'iron', crate='wicker')
    deco(p, 'dash', Shape().box(V(cx - 0.62, cy - 0.16, ZF), V(cx + 0.66, cy + 0.2, ZF + 0.05), 0.01))
    anchor(host, V(cx, cy + 0.02, FZ), Z)
    # the belt: from the back wheel up to the big one
    q = Shape()
    r, w = 0.93, 0.24
    a, b = V(cx - 0.36, cy, ZF + 0.24), V(CX, cy, CZ)
    u = (b - a).normalized()
    s = V(u.z, 0, -u.x)
    for e in (-1, 1):
        q.tube([a + s * e * w, b + s * e * r], [0.022] * 2, seg=6)
    t0 = math.atan2(s.z, s.x)
    q.tube([b + V(math.cos(t0 + PI * i / 20), 0, math.sin(t0 + PI * i / 20)) * r for i in range(21)], [0.022] * 21, seg=6)
    deco(p, 'black', q)
    p, d = folk('cyclist', 'twin' if False else 'sport', V(cx - 0.12, cy + 0.02, ZF + 0.507), 90, 0.92, None, arms=((-0.16, -0.3, 0.2), (0.16, -0.3, 0.2)), nod=10)
    d('s_red', lambda q: K.torus(q, V(0, 0.0, 0.63), 0.145, 0.026, V(0, -0.1, 1), 18, 6))
    d('water', lambda q: [q.blob(V(a_, 0.2, z_), (0.018, 0.018, 0.03), seg=6, rings=4) for a_, z_ in ((-0.1, 0.8), (0.1, 0.86), (0.0, 0.93))])
    # somebody on a rope, with a feather duster
    x, z = CX + 1.52, 3.75
    p, d = folk('duster', 'carrot', V(x, Y1 + 0.24, z), 172, 0.95, None, arms=((-0.24, 0.0, 0.66), (0.24, -0.08, 0.56)), at='front')
    deco(p, 'wood_b', rope(Shape(), [V(x + 0.24, Y1 + 0.24, z + 0.55), V(x + 0.22, Y1 + 0.16, 5.2), V(x + 0.2, Y1 + 0.085, ZT + 0.02), V(x + 0.2, Y1 - 0.25, ZT + 0.03)], 0.016, 6))
    R.hold(d, 'wood', (0.24, -0.08, 0.5), (0.34, 0.05, 0.78), 0.012)
    d('s_pink', lambda q: [q.blob(V(0.36 + 0.05 * math.sin(i * 2.2), 0.08 + 0.04 * math.cos(i * 2.2), 0.84 + 0.02 * i), (0.055, 0.05, 0.06), seg=8, rings=5) for i in range(5)])
    d('dust', lambda q: [q.blob(V(0.46 + 0.06 * i, 0.08, 0.7 - 0.09 * i), (0.035, 0.03, 0.03), seg=6, rings=4) for i in range(3)])
    # ----- dust bunnies
    def bunny(q):
        r_ = random.Random(9)
        for c_, ra, n in ((V(0, 0.04, 0.16), 0.13, 20), (V(0, -0.1, 0.32), 0.085, 12)):
            for _ in range(n):
                v = V(r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0, 1)).normalized()
                q.blob(c_ + v * ra * 0.7, (ra * 0.55,) * 3, seg=7, rings=5)
        for s_ in (-1, 1):
            q.tube([V(s_ * 0.04, -0.08, 0.38), V(s_ * 0.07, -0.05, 0.5), V(s_ * 0.1, -0.03, 0.6)], [0.035, 0.042, 0.02], seg=7)
    for k, (x, y, t, z_) in enumerate(((-0.98, 2.85, 150, 1.0), (-2.2, 2.95, 205, 0.85), (1.75, 2.9, 205, 1.1))):
        p, d = stand('dust_bunny', 'dust', x, y, (0.17 * z_, 0.19 * z_), 0.4 * z_, lambda q: into(q, bunny, Matrix.Scale(z_, 4)), t, at=(0, 0.05 * z_, 0.4 * z_))
        d('pink', lambda q: into(q, lambda s_: s_.blob(V(0, -0.2, 0.31), (0.018, 0.014, 0.014), seg=6, rings=4), Matrix.Scale(z_, 4)))
        d('black', lambda q: into(q, lambda s_: [s_.blob(V(e * 0.045, -0.18, 0.35), (0.016, 0.013, 0.02), seg=6, rings=4) for e in (-1, 1)], Matrix.Scale(z_, 4)))
        d('dust_b', lambda q: into(q, lambda s_: s_.cyl(V(0, 0.05, 0.36), 0.14, 0.08, seg=14).blob(V(0, 0.2, 0.12), (0.05,) * 3, seg=8, rings=6), Matrix.Scale(z_, 4)))
    # ----- taps and hoses
    x, y = CX - 1.75, 3.0
    p, d = stand('tap_pipe', 'pipe', x, y, (0.17, 0.17), 3.9, lambda q: q.cyl(V(0, 0, 1.95), 0.055, 3.9, seg=14).cyl(V(0, 0, 0.03), 0.15, 0.06, seg=18), at=(0, 0, 3.92))
    d('pipe', lambda q: q.cyl(V(0, 0, 3.86), 0.15, 0.1, seg=18, bev=0.02))
    d('brass', lambda q: [q.cyl(V(0, -0.09, z_), 0.045, 0.26, axis=Y, seg=12).cyl(V(0, -0.14, z_ + 0.09), 0.02, 0.14, seg=8) for z_ in (3.2, 3.6)])
    d('red', lambda q: K.torus(q, V(0, -0.14, 3.77), 0.07, 0.02, Z, 16, 6))
    d('blue', lambda q: K.torus(q, V(0, -0.14, 3.37), 0.07, 0.02, Z, 16, 6))
    for m, z_, e, zz in (('red', 3.6, 0.55, 5.75), ('blue', 3.2, 0.95, 5.6)):
        o = V(x, y - 0.22, ZF + z_)
        t = V(CX - 1.75 + e, Y1 + 0.02, zz)
        d(m, lambda q, o=o, t=t: into(q, lambda s_: rope(s_, *K.flowing([o, o - Y * 0.12 - Z * 0.15, (o + t) / 2 + V(0.15, 0.15, -0.7), t + Y * 0.25 - Z * 0.12, t], [0.05] * 5, 7), seg=9), Matrix.Translation(-V(x, y, ZF))))
    # the waste, hooked into a standpipe that drips: somebody showers under it
    x, y = CX + 2.35, 3.0
    p, d = stand('standpipe', 'pipe_b', x, y, (0.17, 0.17), 1.72, lambda q: q.cyl(V(0, 0, 0.86), 0.08, 1.72, seg=16).cyl(V(0, 0, 0.04), 0.15, 0.08, seg=18), at=(0, 0, 1.75))
    d('pipe_b', lambda q: q.cyl(V(0, 0, 1.68), 0.16, 0.12, seg=18, bev=0.02))
    d('gasket', lambda q: rope(q, *K.flowing([V(-0.02, -0.03, 1.7), V(-0.02, -0.05, 2.0), V(-0.2, -0.2, 2.25), V(-0.55, -0.6, 1.9), V(-0.7, -0.95, 1.2)], [0.055] * 5, 6), seg=9))
    # what fell down there: a comb and a coin
    p, d = stand('lost_comb', 's_teal', -3.0, 1.75, (0.17, 0.42), 0.17, lambda q: q.box(V(-0.17, -0.42, 0.05), V(-0.06, 0.42, 0.13), 0.02) and [q.box(V(-0.08, -0.4 + 0.075 * i, 0.06), V(0.17, -0.365 + 0.075 * i, 0.12), 0.004) for i in range(11)], turn=24, at=(-0.1, 0, 0.17))
    d('s_teal', lambda q: q.cyl(V(-0.1, 0, 0.13), 0.15, 0.08, seg=16))
    # ----- customers in the alley
    p, d = floor_folk('customer', 'school', -2.55, 0.75, 90, 0.95, arms=((-0.2, -0.2, 0.42), (0.17, -0.08, 0.25)))
    d('black', lambda q: q.blob(V(-0.03, -0.09, 0.27), (0.06, 0.05, 0.07), seg=10, rings=6))
    d('paper', lambda q: q.box(V(-0.26, -0.25, 0.36), V(-0.14, -0.235, 0.5), 0.002))


def queue():
    """Outside: word has got round."""
    xq = -4.1
    zq = 1.58 + GAP
    for k, (nm, st, y, t, kk, m) in enumerate((('queue_first', 'sport', -1.25, 20, 0.92, 'blue'), ('queue_second', 'bee', -0.35, -15, 0.98, 'red'), ('queue_long', 'plum', 0.65, 8, 1.15, 'green'))):
        p, d = folk(nm, st, V(xq, y, zq), t, kk, R.host_at(FLOOR, xq, y), arms=((-0.2, -0.05, 0.26), (0.2, -0.16, 0.5 if k == 1 else 0.26)))
        suitcase(d, m, (-0.21, 0.02, 0.0), 1.0, 90)
        if k == 1:
            d('dark', lambda q: q.cyl(V(0.2, -0.16, 0.78), 0.01, 0.62, seg=6))
            d('s_teal', lambda q: q.lathe([(0.36, 0.98), (0.3, 1.08), (0.16, 1.15), (0.01, 1.18)], V(0.2, -0.16, 0), seg=12))
    p, d = on(R.host_at(FLOOR, xq, 1.65), 'porch_lamp', 'dash', V(xq, 1.75, zq), (0.17, 0.17), 1.7, lambda q: q.cyl(V(0, 0, 0.75), 0.03, 1.5, seg=10).cyl(V(0, 0, 0.05), 0.12, 0.1, r2=0.06, seg=14).cyl(V(0, 0, 1.66), 0.17, 0.08, r2=0.14, seg=16))
    d('lamp', lambda q: q.lathe([(0.08, 1.42), (0.13, 1.5), (0.13, 1.6), (0.1, 1.63)], seg=14))
    p, d = on(R.host_at(FLOOR, xq, 2.8), 'dustbin', 'pipe_b', V(xq + 0.02, 2.75, zq), (0.26, 0.26), 0.8, lambda q: q.lathe([(0.21, 0), (0.25, 0.66), (0.0, 0.66)], seg=22))
    d('pipe_b', lambda q: q.lathe([(0.28, 0.64), (0.28, 0.69), (0.2, 0.76), (0.15, 0.8)], seg=22) and [q.box(V(0.225 * math.cos(a), 0.225 * math.sin(a), 0.1) - V(0.012, 0.012, 0), V(0.235 * math.cos(a), 0.235 * math.sin(a), 0.6) + V(0.012, 0.012, 0), 0.004) for a in (k * PI / 5 for k in range(10))])


# ===================================================================== underneath =====================================================================
def vole(host, name, c, z=0.2, turn=0.0, k=0.86, **kw):
    kw.setdefault('belly', 'belly')
    return R.in_den(B, host, name, 'vole', c, z, turn, k, **kw)


def dens():
    zf = 0.632
    fl, fr, bl, br = (R.host_at(SOIL, *p) for p in ((-2, -2), (2, -2), (-2, 2), (2, 2)))
    y = GY0 + 0.24
    # ----- front left: the voles are the plumbers
    x0 = GX0 + 1.3
    p, g, d = K.den(B, fl, 'leaking_pipe', 'pipe', V(x0 + 0.5, y, zf), 0.36, 0.2, lambda q: rope(q, *K.flowing([V(-0.36, 0.05, 0.1), V(-0.1, 0.05, 0.1), V(0.0, 0.05, 0.2), V(0.0, 0.05, 0.5), V(0.0, 0.05, 0.62)], [0.075] * 5, 4), seg=14), 0, 0.5, GAP)
    d('brass', lambda q: q.cyl(V(-0.18, 0.05, 0.1), 0.1, 0.07, axis=X, seg=8).cyl(V(0, 0.05, 0.42), 0.1, 0.07, seg=8))
    d('water', lambda q: [q.blob(V(0.1 + 0.035 * i, -0.03 * i, 0.4 - 0.03 * i * i), (0.022, 0.022, 0.028), seg=7, rings=5) for i in range(4)] and q.blob(V(0.24, -0.1, 0.01), (0.13, 0.1, 0.014), seg=14, rings=5))
    p, g, d = vole(fl, 'plumber_vole', V(x0 + 1.12, y, zf), 0.2, -24, arms=((-0.19, -0.13, 0.38), (0.12, -0.13, 0.24)))
    d('red', lambda q: K.torus(q, V(-0.19, -0.13, 0.52), 0.055, 0.02, Y, 12, 6, -50, 230).cyl(V(-0.19, -0.13, 0.36), 0.018, 0.24, seg=7))
    d('blue', lambda q: q.cyl(V(0, 0.0, 0.565), 0.098, 0.05, seg=14).box(V(-0.07, -0.18, 0.545), V(0.07, -0.08, 0.56), 0.004))
    p, g, d = K.den(B, fl, 'tool_chest', 'red', V(x0 + 1.72, y, zf), 0.24, 0.2, lambda q: q.box(V(-0.24, -0.13, 0), V(0.24, 0.12, 0.24), 0.015), 0, 0.42, GAP)
    d('steel', lambda q: q.box(V(-0.24, -0.136, 0.12), V(0.24, -0.128, 0.135)).tube([V(-0.12, 0, 0.24), V(-0.12, 0, 0.33), V(0.12, 0, 0.33), V(0.12, 0, 0.24)], [0.013] * 4, seg=5))
    p, g, d = vole(fl, 'apprentice_vole', V(x0 + 2.2, y, zf), 0.18, 14, 0.7, arms=((-0.14, -0.13, 0.42), (0.14, -0.13, 0.42)))
    d('yellow', lambda q: q.lathe([(0.1, 0.5), (0.13, 0.66), (0.12, 0.66), (0.0, 0.62)], V(0, -0.02, 0.05), seg=14))
    # ----- front right: the voles' own launderette, in a tin
    x0 = -0.2 + 0.7
    p, g, d = K.den(B, fr, 'tin_machine', 'port', V(x0 + 0.52, y, zf), 0.27, 0.22, lambda q: q.cyl(V(0, 0.03, 0.27), 0.26, 0.54, seg=28, bev=0.012), 0, 0.57, GAP)
    d('port', lambda q: [K.torus(q, V(0, 0.03, z_), 0.262, 0.012, seg=28, ring=5) for z_ in (0.06, 0.48)])
    d('dark', lambda q: q.cyl(V(0, -0.21, 0.25), 0.15, 0.06, axis=Y, seg=22))
    d('knob', lambda q: K.torus(q, V(0, -0.24, 0.25), 0.155, 0.022, Y, 24, 6).cyl(V(0.1, -0.215, 0.46), 0.03, 0.05, axis=Y, seg=10))
    p, g, d = vole(fr, 'laundress_vole', V(x0 + 1.12, y, zf), 0.2, 12, arms=((-0.15, -0.14, 0.3), (0.15, -0.14, 0.3)))
    d('wicker', lambda q: q.lathe([(0.11, 0.24), (0.15, 0.36), (0.13, 0.36), (0.0, 0.32)], V(0, -0.19, 0), seg=14))
    d('foam', lambda q: [q.blob(V(-0.05 + 0.05 * i, -0.19, 0.37), (0.05, 0.05, 0.035), seg=7, rings=5) for i in range(3)])
    d('s_red', lambda q: q.blob(V(0, 0.02, 0.555), (0.1, 0.095, 0.06), seg=12, rings=7))

    def poles(q):
        for s in (-1, 1):
            q.cyl(V(s * 0.4, 0, 0.27), 0.018, 0.54, seg=7).cyl(V(s * 0.4, 0, 0.015), 0.06, 0.03, seg=10)
    p, g, d = K.den(B, fr, 'little_line', 'wood', V(x0 + 2.05, y, zf), 0.44, 0.2, poles, 0, 0.56, GAP)
    d('white', lambda q: q.tube([V(-0.4, 0, 0.52), V(0, 0, 0.47), V(0.4, 0, 0.52)], [0.007] * 3, seg=4))
    for i, m in enumerate(('s_yellow', 's_blue', 's_pink', 's_green')):
        d(m, lambda q, i=i: q.tube([V(-0.28 + 0.19 * i, 0, 0.5), V(-0.28 + 0.19 * i, 0, 0.36), V(-0.27 + 0.19 * i, -0.02, 0.32), V(-0.22 + 0.19 * i, -0.04, 0.31)], [0.035, 0.033, 0.036, 0.028], seg=8))
    # ----- back left: the night boat through the sewer
    y, x1 = GY1 - 0.24, -0.204 - 0.6
    p, g, d = K.den(B, bl, 'sewer_boat', 'wood', V(x1 - 1.25, y, zf), 0.62, 0.2, lambda q: K.loft(q, [[V(0.6 * a * math.cos(t) * (1.0 if abs(math.cos(t)) < 0.8 else 1.06), 0.19 * a * math.sin(t), z_) for t in (2 * PI * i / 22 for i in range(22))] for a, z_ in ((0.78, 0.06), (0.94, 0.16), (1.0, 0.27), (0.93, 0.27), (0.85, 0.16))]), 180, 0.6, GAP)
    d('water', lambda q: q.box(V(-1.12, -0.21, 0.0), V(1.12, 0.36, 0.09), 0.0))
    d('foam', lambda q: [q.blob(V(a, -0.2, 0.09), (0.09, 0.02, 0.014), seg=8, rings=4) for a in (-0.9, -0.72, 0.78, 0.95)])
    for nm, a, t, k_ in (('row', -0.12, 60, 0.72), ('pas', 0.27, -40, 0.62)):
        body, bits, H = R.critter('vole', ((-0.2, -0.14, 0.3), (0.2, -0.14, 0.3)), False, 'open', 'belly')
        M = at_(V(a, 0.0, 0.14), t, k_)
        d('vole', lambda q: into(q, body, M))
        bits(lambda m, fn, M=M: d(m, lambda q: into(q, fn, M)))
    d('wood_b', lambda q: q.cyl(V(-0.3, -0.16, 0.3), 0.014, 0.6, axis=V(-0.6, -0.35, -0.5), seg=6))
    d('lamp', lambda q: q.blob(V(-0.55, 0, 0.4), (0.045, 0.045, 0.055), seg=9, rings=6))
    d('dark', lambda q: q.cyl(V(-0.55, 0, 0.32), 0.012, 0.16, seg=6))
    p, g, d = K.den(B, bl, 'sewer_pipe', 'pipe_b', V(x1 - 2.2, y + 0.0, zf), 0.26, 0.2, lambda q: K.hoop(q, [(0.19, -0.16), (0.25, -0.16), (0.25, 0.16), (0.19, 0.16)], V(0, 0, 0.28), Y, 24), 180, 0.55, GAP)
    d('dark', lambda q: q.cyl(V(0, 0.1, 0.28), 0.2, 0.02, axis=Y, seg=24))
    d('water', lambda q: q.box(V(-0.15, -0.17, 0.04), V(0.15, 0.1, 0.15), 0.01))
    # ----- back right: the meter, and a vole who reads it every quarter of an hour
    x1 = GX1 - 1.1
    p, g, d = K.den(B, br, 'water_meter', 'blue', V(x1 - 0.5, y, zf), 0.3, 0.2, lambda q: q.cyl(V(0, -0.02, 0.3), 0.22, 0.2, axis=Y, seg=28, bev=0.02).cyl(V(0, 0.0, 0.3), 0.07, 0.86, axis=X, seg=14), 180, 0.56, GAP)
    d('white', lambda q: q.cyl(V(0, -0.13, 0.3), 0.18, 0.02, axis=Y, seg=26))
    d('red', lambda q: q.box(V(-0.008, -0.146, 0.3), V(0.008, -0.14, 0.44), 0.0, Matrix.Translation(V(0, 0, 0))))
    decal(deco(p, 'black', K.letters(Shape(), '0007', g @ facing(V(0, -0.262, 0.23), -Y), 0.055, 0.006, 0.002)))
    p, g, d = vole(br, 'meter_vole', V(x1 - 1.2, y, zf), 0.2, 160, arms=((-0.1, -0.17, 0.34), (0.14, -0.16, 0.36)))
    d('paper', lambda q: q.box(V(-0.15, -0.2, 0.3), V(0.03, -0.185, 0.46), 0.003, Matrix.Rotation(0.0, 4, 'X')))
    d('red', lambda q: q.cyl(V(0.12, -0.19, 0.4), 0.01, 0.14, axis=V(-0.6, -0.2, 0.7), seg=6))
    p, g, d = K.den(B, br, 'vole_bathtub', 'white', V(x1 - 2.05, y, zf), 0.4, 0.18, lambda q: K.loft(q, [[V(0.4 * a * math.cos(t), 0.19 * a * math.sin(t), z_) for t in (2 * PI * i / 24 for i in range(24))] for a, z_ in ((0.75, 0.04), (0.92, 0.14), (1.0, 0.3), (0.92, 0.3))]), 180, 0.5, GAP)
    d('foam', lambda q: [q.blob(V(-0.26 + 0.1 * i, 0.05 * math.sin(i * 2), 0.3), (0.075, 0.07, 0.05), seg=8, rings=5) for i in range(6)])
    body, bits, H = R.critter('vole', ((-0.16, -0.12, 0.36), (0.16, -0.12, 0.36)), False, 'shut', None)
    M = at_(V(0.1, 0.0, 0.06), 20, 0.8)
    d('vole', lambda q: into(q, body, M))
    bits(lambda m, fn: d(m, lambda q: into(q, fn, M)))


def vault():
    """Deepest of all: the only pair that never lost each other. They are on a string."""
    z = G1 + GAP
    n = lambda x, y=0.0: R.host_at(SLAB, x, y)  # noqa: E731

    def mitten(q):
        q.lathe([(0.12, 0.0), (0.13, 0.09), (0.105, 0.12)], seg=14)
        K.blend(q, [(V(0, 0, 0.26), (0.14, 0.09, 0.15)), (V(0, 0, 0.4), (0.13, 0.085, 0.13)), (V(0.14, -0.02, 0.28), (0.055, 0.05, 0.09))], 0.04)
    for k, (x, t, m1, m2) in enumerate(((-0.45, 40, 's_teal', 's_white'), (0.95, -40, 's_teal', 's_white'))):
        s = 1 if k == 0 else -1
        p, d = on(n(x), 'mitten', m1, V(x, 0.02, z), (0.18, 0.17), 0.55, lambda q: into(q, mitten, Matrix.Diagonal((s, 1, 1, 1))), t)
        d(m2, lambda q: q.lathe([(0.135, 0.0), (0.142, 0.05), (0.135, 0.1)], seg=14) and [q.box(V(-0.07 + 0.045 * i, -0.108, 0.2 + 0.03 * (i % 2)), V(-0.045 + 0.045 * i, -0.09, 0.225 + 0.03 * (i % 2))) for i in range(4)])
        d('black', lambda q: [q.blob(V(e * 0.045, -0.09, 0.42), (0.014, 0.012, 0.018), seg=6, rings=4) for e in (-1, 1)] and q.tube([V(-0.045, -0.098, 0.35), V(0, -0.105, 0.335), V(0.045, -0.098, 0.35)], [0.006] * 3, seg=4))
        if k == 0:                                # the string, in a heart on the ground
            d('s_red', lambda q: into(q, lambda s_: rope(s_, *K.flowing([V(-0.45, 0.15, 0.04), V(-0.2, 0.42, 0.02), V(0.05, 0.5, 0.02), V(0.25, 0.36, 0.02), V(0.45, 0.5, 0.02), V(0.72, 0.42, 0.02), V(0.95, 0.15, 0.04)], [0.018] * 7, 5), seg=6), at_(V(0, 0, 0), -t) @ Matrix.Translation(V(0.45, -0.02, 0))))
    p, d = on(n(0.25, -0.2), 'tea_table', 'wood', V(0.25, -0.2, z), (0.26, 0.26), 0.34, lambda q: q.cyl(V(0, 0, 0.3), 0.26, 0.05, seg=26, bev=0.01).cyl(V(0, 0, 0.15), 0.04, 0.28, seg=10).cyl(V(0, 0, 0.02), 0.14, 0.04, seg=18))
    d('white', lambda q: [q.lathe([(0.03, 0.325), (0.055, 0.385), (0.045, 0.385), (0, 0.34)], V(e * 0.17, 0.02, 0), seg=12) for e in (-1, 1)])
    p, d = on(n(-1.45), 'golden_wedding', 's_yellow', V(-1.4, 0.05, z), (0.42, 0.17), 0.72, lambda q: q.box(V(-0.42, -0.03, 0.34), V(0.42, 0.03, 0.7), 0.012), at=(0, 0, 0.72))
    d('wood_b', lambda q: [q.cyl(V(e * 0.34, 0, 0.34), 0.025, 0.68, seg=8).cyl(V(e * 0.34, 0, 0.02), 0.1, 0.04, seg=12) for e in (-1, 1)] and q.box(V(-0.16, -0.12, 0.68), V(0.16, 0.12, 0.72), 0.01))
    decal(deco(p, 'carpet', K.letters(Shape(), '50 JAAR', facing(V(-1.4, 0.018, z + 0.58), -Y), 0.13, 0.01, 0.004)))
    decal(deco(p, 'carpet', K.letters(Shape(), 'SAMEN', facing(V(-1.4, 0.018, z + 0.42), -Y), 0.12, 0.01, 0.004)))
    p, d = on(n(1.8), 'first_yarn', 's_teal', V(1.8, 0.05, z), (0.3, 0.3), 0.6, lambda q: q.blob(V(0, 0, 0.3), (0.3, 0.3, 0.3), seg=22, rings=14))
    d('s_teal', lambda q: [K.torus(q, V(0, 0, 0.3), 0.297, 0.018, V(*a), 28, 5) for a in ((0, 0.3, 1), (1, 0.2, 0.4), (0.4, 1, 0.1), (-0.6, 0.5, 0.8), (0.8, -0.7, 0.3))])
    d('wood', lambda q: q.cyl(V(0, 0, 0.4), 0.02, 0.9, axis=V(1, 0.3, 0.3), seg=7).cyl(V(0, 0, 0.4), 0.02, 0.9, axis=V(-1, 0.3, 0.3), seg=7))


# ===================================================================== put together =====================================================================
ground()
machine()
lid_things()
inside()
attic()
flats()
village()
door()
ironing_board()
B_ = [o for o in bpy.context.scene.objects if o.name.startswith('ironing_board') and not o.parent and 'proxy' not in o.name and '-' not in o.name]
B_.sort(key=lambda o: o.name)
steam_iron(B_[0], B_[1])
room()
desk()
crowd()
behind()
queue()
dens()
vault()

K.fewer_shades(K.FAMILIES + (('white', 'paper', 'foam'),))
B.join()
print('faces nobody sees:', K.cull_hidden())
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.12, grime=0.07, base=0.95, decal_ao=0.4,
                   grain={'wood': ((2, 14, 14), 0.1), 'wood_b': ((2, 14, 14), 0.1), 'wicker': ((22, 22, 40), 0.22), 'board': ((30, 30, 30), 0.08), 'towel': ((40, 40, 40), 0.12)} | {m: ((30, 30, 60), 0.14) for m in ('s_red', 's_white', 's_blue', 's_yellow', 's_green', 's_pink', 's_teal', 's_grey', 's_orange', 's_plum', 's_navy')})
    print('meshes saved:', K.mix_colours(ROOT, 'washingmachine'))
B.save(ROOT, 'washingmachine')
