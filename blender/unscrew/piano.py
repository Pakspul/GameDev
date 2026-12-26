"""The grand piano for Unscrew: the concert starts in seven minutes, and the pianist has stage fright and is hiding in the piano.

A concert grand as big as a house, the NACHTEGAAL (nightingale), on a stage with half an orchestra round it. The spotlight is on an empty stool.
In front the players kill time, behind the red curtain everybody looks for the pianist, on the right two critics are early. In the piano, besides
the pianist: moths who dine on the felt and, under the keys, the band of fleas that is on the programme (Vlooienmars, march of the fleas). Under the
stage a choir of frogs in a flooded cellar, a trap room, and behind a bricked-up door somebody who does dare to play. Nothing is static.

Builds the scene from scratch, saves blender/unscrew/piano.blend and exports games/unscrew/real/piano.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/piano.py   (docs/UNSCREW-BLENDER.md)

No deadlocks, because every screw points up, outwards, or down from the foundation:
  * the piano comes apart from its lid to its legs: a leg hangs from a screw on its top, under the keybed or the case;
  * nothing on the curtain points at the piano: its screws are at the back and on top of the truss;
  * whoever stands on the stage has the screw on the head.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
import unscrew_rooms as R  # noqa: E402
from unscrew_kit import Fine, Shape, at_, bx, decal, facing, into, place, solid  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(707)
PI, GAP, D2R = math.pi, 0.007, math.pi / 180
V, X, Y, Z = R.V, R.X, R.Y, R.Z
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'piano': ('#26242c', 0.15, 0.0), 'veneer': ('#b5613a', 0.42), 'veneer_b': ('#8f4529', 0.5), 'plate': ('#d9a441', 0.36, 0.45), 'spruce': ('#e7c58d', 0.7), 'beam': ('#b98a55', 0.8), 'felt': ('#f3ead9', 0.95), 'felt_b': ('#c8433f', 0.95),
    'ivory': ('#fbf6ea', 0.35), 'ebony': ('#1f1d22', 0.4), 'string': ('#dfe3e6', 0.3, 0.6), 'copper': ('#c9754a', 0.35, 0.55), 'gold': ('#e3b049', 0.32, 0.55), 'gilt': ('#e8bd62', 0.55, 0.1),
    'curtain': ('#b3263a', 0.85), 'curtain_b': ('#8d1b30', 0.9), 'curtain_c': ('#7c5a56', 0.95), 'fringe': ('#e6b450', 0.7), 'stage': ('#c08a55', 0.6), 'stage_b': ('#b07a47', 0.6), 'stage_c': ('#cd9864', 0.6), 'joint': ('#6f4a30', 0.9), 'fascia': ('#6a2438', 0.6),
    'loge': ('#f4ead4', 0.7), 'loge_b': ('#b3263a', 0.85), 'brick': ('#a9614b', 0.95), 'brick_b': ('#964f3d', 0.95), 'brick_c': ('#ba7359', 0.95), 'mortar': ('#d3bba4', 0.95), 'stone': ('#d8ccb8', 0.9),
    'slab': ('#a9a4a0', 0.95), 'soil': ('#7d5a47', 0.95), 'soil_b': ('#6a4a3a', 0.95), 'soil_c': ('#94705a', 0.95), 'pebble': ('#b3aaa0', 0.9), 'water': ('#4fa3a5', 0.12, 0.1), 'water_b': ('#7cc4bf', 0.3), 'pad': ('#5fa04e', 0.7), 'pad_b': ('#7fbb5c', 0.7),
    'black': ('#26252b', 0.5), 'dark': ('#4a4a55', 0.7), 'iron': ('#3b3d47', 0.5, 0.2), 'steel': ('#c4cbd2', 0.32, 0.55), 'white': ('#fbf8f0', 0.7), 'paper': ('#fdf6e3', 0.9), 'wood': ('#c8945c', 0.8), 'wood_b': ('#8f5f3c', 0.8), 'violin': ('#b8622c', 0.4), 'crate': ('#c49460', 0.9), 'leather': ('#8a4632', 0.6),
    'red': ('#d8433f', 0.6), 'yellow': ('#f5c13c', 0.6), 'green': ('#4f9a5a', 0.8), 'leaf': ('#6fae58', 0.9), 'blue': ('#3f7fc1', 0.6), 'teal': ('#2f9c95', 0.7), 'plum': ('#87508f', 0.8), 'pink': ('#f3a9b0', 0.7), 'orange': ('#f08a3c', 0.7), 'navy': ('#35426b', 0.85), 'sky': ('#a9cfe2', 0.8), 'tails': ('#34323c', 0.8),
    'skin': ('#f1c09a', 0.75), 'skin_b': ('#a86e4b', 0.75), 'hair': ('#5d4030', 0.9), 'grey': ('#d2cec6', 0.9), 'ginger': ('#d3743a', 0.9), 'blond': ('#e9c36a', 0.9), 'denim': ('#4f6f96', 0.9),
    'cat': ('#e39a4e', 0.9), 'dog': ('#c58a52', 0.9), 'mouse': ('#a9a4a0', 0.9), 'bear': ('#8a5f42', 0.95), 'mole': ('#5d5560', 0.95), 'pale': ('#f3e7d3', 0.9), 'frog': ('#76b84a', 0.7), 'frog_b': ('#4e9a5c', 0.7), 'moth': ('#cbb79a', 0.95), 'moth_b': ('#a58a6c', 0.95), 'flea': ('#7a4634', 0.6), 'worm': ('#e58f8a', 0.8), 'duck': ('#ffd43c', 0.4), 'beak': ('#f28a2b', 0.5),
    'glass': ('#cfe6ea', 0.08, 0, 0, 0.26), 'beamlight': ('#ffdc7e', 0.8, 0, 1.2, 0.2), 'lamp': ('#ffe7ad', 0.4, 0, 1.5), 'red_l': ('#ff5a46', 0.4, 0, 2.0), 'flame': ('#ffb84a', 0.4, 0, 2.0),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor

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
plain_box = Shape.box


def fewer_bevels(sh, lo, hi, bev=0.0, *a, **k):
    """No bevel on a small box: nobody sees it."""
    d = Vector(hi) - Vector(lo)
    return plain_box(sh, lo, hi, 0.0 if bev and bev < 0.0125 and max(abs(d.x), abs(d.y), abs(d.z)) < 0.75 else bev, *a, **k)


Shape.box = fewer_bevels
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


def lighter(ratio=0.5, face=0.0024):
    """Fewer triangles on small round things (heads, frogs, tubes, cushions): nobody sees them. Per loose piece of a mesh: only the ones
    that are smooth all over and finer than need be. Lettering, boxes and big faces stay as they are."""
    n0 = n1 = 0
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or 'proxy' in o.name:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        seen, fine = set(), []
        for f0 in bm.faces:
            if f0 in seen:
                continue
            seen.add(f0)
            isle, todo = [], [f0]
            while todo:
                f = todo.pop()
                isle.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in seen:
                            seen.add(g)
                            todo.append(g)
            if len(isle) > 22 and sum(f.smooth for f in isle) > 0.8 * len(isle) and sum(f.calc_area() for f in isle) < face * len(isle):
                fine += isle
        if len(fine) > 60:
            bits, tris = bm.copy(), lambda b: sum(len(f.verts) - 2 for f in b.faces)  # noqa: E731
            bm.faces.ensure_lookup_table()
            bits.faces.ensure_lookup_table()
            ids = {f.index for f in fine}
            bmesh.ops.delete(bits, geom=[f for f in bits.faces if f.index not in ids], context='FACES')
            bmesh.ops.delete(bm, geom=fine, context='FACES')
            a = tris(bits)
            me = bpy.data.meshes.new('tmp')
            bits.to_mesh(me)
            t = bpy.data.objects.new('tmp', me)
            bpy.context.scene.collection.objects.link(t)
            m = t.modifiers.new('lighter', 'DECIMATE')
            m.ratio = ratio
            new = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            for f in new.polygons:
                f.use_smooth = True
            n0, n1 = n0 + a, n1 + sum(len(f.vertices) - 2 for f in new.polygons)
            bm.from_mesh(new)
            bm.to_mesh(o.data)
            bpy.data.objects.remove(t)
            bits.free()
        bm.free()
    print('small round things:', n0, '->', n1, 'triangles')


# ===================================================================== the plan =====================================================================
# -y is the front, where the audience would sit. The piano lies along x: its keys on the left, its tail on the right, its lid hinged at the back.
GX0, GX1, GY0, GY1 = -4.7, 4.7, -3.8, 3.9
G0, G1 = 0.25, 0.5                               # the foundation
ZC, FZ = 1.72, 2.1                               # the ceiling of the cellar, and the stage
ZF = FZ + GAP
CW = 0.36                                        # the cellar's walls
CY = 0.3                                         # where the cellar ends and the soil begins
KX, CX, TX = -3.5, -2.3, 2.95                    # the piano: the front of its keybed, where its case begins, its tail
PY0, PY1 = -1.15, 2.35                           # its treble side and its spine
ZB, ZS, ZP, ZT = 3.3, 3.43, 4.15, 4.52            # its underside, the soundboard, the iron frame and the rim's edge
RIM = 0.17
CUR = 2.74                                       # the curtain
ZTR = 6.62                                       # the truss it hangs from
LX0, LY0, LY1, ZL = 3.38, 0.95, 2.34, 4.16       # the box on the right: its corner, and its floor
FLOOR, SOIL, SLAB, WALL = {}, {}, {}, {}
# These hide no screw: with one under everything, the hidden ones push those underneath the ground out of the most difficult levels
LOOSE = set()


def on(host, name, m, c, half, h, look, turn=0.0, **k):
    k.setdefault('gap', GAP)
    return K.thing(B, name, m, c, half, h, look, None if name in LOOSE else host, turn, **k)


def stand(name, m, x, y, half, h, look, turn=0.0, **k):
    return on(R.host_at(FLOOR, x, y), name, m, V(x, y, ZF), half, h, look, turn, **k)


def man(name, coat, legs, c, turn, h, hair, style, arms, extra=None, host=None, mc=0.0):
    """Somebody who stands at c. extra(d, k) dresses them: d(m, fn) draws around their feet at h = 0.72."""
    def more(p, k):
        def d(m, fn, paint=False):
            o = deco(p, m, into(Shape(), fn, Matrix.Scale(k, 4)))
            return decal(o) if paint else o
        extra(d, k)
    if host is not None and name not in LOOSE:
        anchor(host, V(*c) - Z * GAP, Z)
    return K.folk(B, name, coat, legs, V(*c), turn, h, hair, style, arms, more if extra else None, mc)


# ===================================================================== the ground =====================================================================
def arch_wall(name, o, ex, ln, th, hole, screws, m='brick', z0=G1 + 0.006, z1=ZC - 0.004):
    """A brick wall of the cellar with an arch in it: o its outer corner, ex along it as you look at it. hole = (from, to, spring, rise) or None."""
    n = ex.cross(Z)
    fr = K.frame(o, ex, Z, n)
    F = lambda u, z, d=0.0: (o + ex * u + Z * z + n * d, n)  # noqa: E731
    f = Fine()
    if hole:
        a, b, sp, rise = hole
        um, hw = (a + b) / 2, (b - a) / 2
        arc = lambda u: sp + rise * math.sqrt(max(0.0, 1 - ((u - um) / hw) ** 2))  # noqa: E731
        for u0, u1 in ((0.0, a), (b, ln)):
            f.px.box(V(u0, z0, -th), V(u1, z1, 0), 0, fr)
            K.strip(f, F, K.span(u0, u1, 3), lambda u: z0, lambda u: z1, 6, th)
        f.px.box(V(a - 0.01, sp + rise * 0.86, -th), V(b + 0.01, z1, 0), 0, fr)
        K.strip(f, F, [um - hw * math.cos(PI * k / 18) for k in range(19)], arc, lambda u: z1, 3, th)
    else:
        f.px.box(V(0, z0, -th), V(ln, z1, 0), 0, fr)
        K.strip(f, F, K.span(0, ln, max(2, round(ln / 0.4))), lambda u: z0, lambda u: z1, 5, th)
    for q in f.bm.faces:
        q.smooth = False
    p = part(name, m, f)
    inside = (lambda u, z: a - 0.03 < u < b + 0.03 and z < arc(u) + 0.13) if hole else None  # noqa: B023
    if m == 'brick':
        R.masonry(B, p, o, ex, ln, n, z0, z1, 0.3, 0.12, ('brick_b', 'brick_c'), 'mortar', 0.4, inside, 0.012, seed=len(WALL) + 3)
    if hole:                                     # the arch's own stones
        q, k_ = Shape(), 11
        for k in range(k_):
            t0, t1 = PI * (k + 0.06) / k_, PI * (k + 0.94) / k_
            e = 0.16 if k == k_ // 2 else 0.11
            pts = [V(um - hw * math.cos(t) * s, sp + rise * math.sin(t) * s2, 0) for t, s, s2 in ((t0, 1, 1), (t1, 1, 1), (t1, 1 + e / hw, 1 + e / rise), (t0, 1 + e / hw, 1 + e / rise))]
            q.prism([fr @ (v - Z * 0.05) for v in pts], n * 0.075, 0.008)
        for u0, u1 in ((a - 0.13, a + 0.02), (b - 0.02, b + 0.13)):
            q.box(V(u0, sp - 0.1, -th * 0.9), V(u1, sp - 0.005, 0.03), 0.01, fr)
        deco(p, 'stone' if m == 'brick' else 'gilt', q)
    for u, z, mc in screws:
        scr(p, o + ex * u + Z * z, n, not mc, mc)
    return p


def ground():
    SLAB.update(R.slabs(B, 'slab', (GX0, 0.0, GX1), (GY0, 0.1, GY1), G0, G1))
    e = 0.004
    lo = G1 + 0.006
    for (x0, x1, y0, y1), p in SLAB.items():     # flagstones, where there's a cellar to walk in
        q, t = Shape(), Shape()
        flat = lambda sh, a, b, c, d, z: sh.bm.faces.new([sh.bm.verts.new(V(*v, z)) for v in ((a, c), (b, c), (b, d), (a, d))])  # noqa: E731
        for ya, yb in (((GY0 + CW, 0.1),) if y0 < 0 else ((0.1, CY), (CY + 0.35, 2.55))):
            xa, xb = (max(x0, GX0 + CW), min(x1, GX1 - CW)) if yb < 0.5 else (max(x0, -2.1), min(x1, 2.1))
            ny = max(1, round((yb - ya) / 0.47))
            for j in range(ny):
                c, d = ya + (yb - ya) * j / ny, ya + (yb - ya) * (j + 1) / ny
                x = xa - (0.3 if j % 2 else 0.0)
                while x < xb - 0.02:
                    w = RND.uniform(0.5, 0.85)
                    a, b = max(x, xa) + 0.012, min(x + w, xb) - 0.012
                    if b - a > 0.05:
                        flat(q if RND.random() < 0.7 else t, a, b, c + 0.012, d - 0.012, G1 + 0.004)
                    x += w
        R.paint(B, p, {'stone': q, 'mortar': t})
    # ----- the arches of the cellar: three in front, one on each side
    w = (GX1 - GX0) / 3
    for i in range(3):
        x0, x1 = GX0 + w * i + e * (i > 0), GX0 + w * (i + 1) - e * (i < 2)
        p = arch_wall('cellar_arch', V(x0, GY0, 0), X, x1 - x0, CW, (0.42, x1 - x0 - 0.42, 0.98, 0.5), ((0.275, 1.05, 0), (x1 - x0 - 0.275, 1.05, 0.2)))
        WALL[x0, x1, GY0, GY0 + CW] = p
        for x in (x0 + 0.2, x1 - 0.2):
            anchor(R.host_at(SLAB, x, GY0 + 0.18), V(x, GY0 + 0.18, G1), Z)
    y0, y1 = GY0 + CW + 0.005, CY - 0.004
    for s in (-1, 1):
        o, ex = (V(GX0, y1, 0), -Y) if s < 0 else (V(GX1, y0, 0), Y)
        p = arch_wall('cellar_side', o, ex, y1 - y0, CW, (0.6, y1 - y0 - 0.6, 0.98, 0.5), ((0.36, 1.05, 0), (y1 - y0 - 0.36, 1.05, 0.15)))
        xx = (GX0, GX0 + CW) if s < 0 else (GX1 - CW, GX1)
        WALL[xx[0], xx[1], y0, y1] = p
        for y in (y0 + 0.3, y1 - 0.3):
            anchor(R.host_at(SLAB, xx[0] + 0.18, y), V(xx[0] + 0.18, y, G1), Z)
    # ----- soil at the back: a block on each side of the vault, and two along the back edge
    side_den = (0.42, 1.83, 0.66, 1.5)
    for x0, x1, y0, y1, den in ((GX0, -2.1, CY, 2.55, side_den), (2.1, GX1, CY, 2.55, side_den), (GX0, 0.0, 2.55, GY1, (0.5, 3.95, 0.66, 1.56)), (0.0, GX1, 2.55, GY1, None)):
        a, b, c, d = x0 + e * (x0 > GX0), x1 - e * (x1 < GX1), y0 + e, y1 - e * (y1 < GY1)
        f = Fine()
        if den:
            burrow(f, (a, b, c, d), lo, ZC - 0.004, den, 0.88, 'y1' if y1 == GY1 else 'x0' if x0 == GX0 else 'x1')
        else:
            bx(a, b, c, d, lo, ZC - 0.004, 0.32, f)
        p = part('soil', 'soil', f)
        SOIL[x0, x1, y0, y1] = p
        for xo, s in ((GX0, -1), (GX1, 1)):
            if xo in (x0, x1):
                holed = y1 != GY1
                K.soil_face(B, p, V(xo, c if s > 0 else d, 0), Y * s, d - c, X * s, lo, ZC, RND, stones=('pebble',), skip=(lambda u, z: den[0] - 0.14 < u < den[1] + 0.14) if holed else None)  # noqa: B023
                for t, mc in ((0.92, 0), (-0.92, 0.2)) if holed else ((0.35, 0), (-0.35, 0.2)):
                    scr(p, V(xo, (c + d) / 2 + t, 1.1), X * s, not mc, mc)
        if y1 == GY1:
            if den:
                K.soil_face(B, p, V(b, GY1, 0), -X, b - a, Y, lo, ZC, RND, skip=lambda u, z: den[0] - 0.15 < u < den[1] + 0.15, stones=('pebble',))  # noqa: B023
                scr(p, V(b - 0.29, GY1, 1.1), Y, True)
            else:
                tune(p, a, b)
        for x, y in (((x0 + x1) / 2 + 0.4, (y0 + y1) / 2 - 0.3), ((x0 + x1) / 2 - 1.2, (y0 + y1) / 2 - 0.3)) if y1 == GY1 else (((x0 + x1) / 2, (y0 + y1) / 2),):
            anchor(R.host_at(SLAB, x, y), V(x, y, G1), Z)
    # ----- the wall between the cellar and the vault, with a door that somebody bricked up
    p = arch_wall('bricked_up_wall', V(-2.096, CY + e, 0), X, 4.192, 0.34, None, ((1.12, 1.12, 0), (3.7, 1.12, 0)))
    WALL[-2.1, 2.1, CY, CY + 0.35] = p
    for x in (-1.2, 1.2):
        anchor(R.host_at(SLAB, x, CY + 0.18), V(x, CY + 0.18, G1), Z)
    # ----- the stage: nine pieces of boards
    xs, ys = (GX0, -1.6, 1.6, GX1), (GY0, -1.32, 0.95, GY1)
    for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
        for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
            a, b, c, d = x0 + e * (i > 0), x1 - e * (i < 2), y0 + e * (j > 0), y1 - e * (j < 2)
            t = part('stage', 'joint', bx(a, b, c, d, ZC + 0.003, FZ, 0.5), bev=0.012)
            FLOOR[x0, x1, y0, y1] = t
            R.planks(B, t, (a + 0.012, b - 0.012, c + 0.012, d - 0.012), FZ, ('stage', 'stage_b', 'stage', 'stage_c'), 0.19, 0.008, 5)
            q, g = Shape(), Shape()              # the edge, with a gilt moulding along the top and the bottom
            for yo, s, u0, u1 in ((GY0, -1, a, b), (GY1, 1, a, b)):
                if yo in (y0, y1):
                    q.box(V(u0, min(yo, yo + s * 0.012), ZC + 0.012), V(u1, max(yo, yo + s * 0.012), FZ - 0.012))
                    for z0, z1 in ((ZC + 0.01, ZC + 0.045), (FZ - 0.05, FZ - 0.008)):
                        g.box(V(u0, min(yo, yo + s * 0.03), z0), V(u1, max(yo, yo + s * 0.03), z1), 0.006)
                    for k, mc in ((0.17, 0), (0.83, 0.15)):
                        if i != 1 or s > 0:
                            scr(t, V(a + (b - a) * k, yo + s * 0.012, (ZC + FZ) / 2), Y * s, not mc, mc)
            for xo, s in ((GX0, -1), (GX1, 1)):
                if xo in (x0, x1):
                    q.box(V(min(xo, xo + s * 0.012), c, ZC + 0.012), V(max(xo, xo + s * 0.012), d, FZ - 0.012))
                    for z0, z1 in ((ZC + 0.01, ZC + 0.045), (FZ - 0.05, FZ - 0.008)):
                        g.box(V(min(xo, xo + s * 0.03), c, z0), V(max(xo, xo + s * 0.03), d, z1), 0.006)
                    for k, mc in ((0.3, 0), (0.72, 0.2)):
                        scr(t, V(xo + s * 0.012, c + (d - c) * k, (ZC + FZ) / 2), X * s, not mc, mc)
            if j == 0:
                decal(deco(t, 'gold', K.letters(Shape(), ('VANAVOND', 'VLOOIENMARS', 'OM 7 UUR')[i], facing(V((a + b) / 2, GY0 - 0.012, (ZC + FZ) / 2), -Y), 0.196, 0.012, 0.004, 1.12)))
            for sh, m in ((q, 'fascia'), (g, 'gilt')):
                if sh.bm.faces:
                    deco(t, m, sh)
                else:
                    sh.bm.free()
    for reg, x, y in ((WALL, -3.13, GY0 + 0.18), (WALL, -0.9, GY0 + 0.18), (WALL, 3.13, GY0 + 0.18), (WALL, GX0 + 0.18, -0.165), (WALL, GX1 - 0.18, -0.165), (SOIL, -3.2, 1.9), (SOIL, 3.6, 1.9), (SOIL, -2.6, 2.9), (SOIL, 2.6, 2.9), (WALL, -0.6, CY + 0.18)):
        anchor(R.host_at(reg, x, y), V(x, y, ZC - 0.004), Z)


def burrow(f, plan, z0, z1, hole, depth, side='y1'):
    """K.hollow() in the back face of a block (or side 'x0', 'x1'), with its walls on one smooth curve and the faces on its rim split along it."""
    a, b, c, d = plan
    edge, U, D = {'y1': (2, lambda p: b - p.x, lambda p: d - p.y), 'x1': (1, lambda p: p.y - c, lambda p: b - p.x), 'x0': (3, lambda p: d - p.y, lambda p: p.x - a)}[side]

    def move(p, u, w):
        if side == 'y1':
            p.x, p.y = b - u, d - w
        elif side == 'x1':
            p.y, p.x = c + u, b - w
        else:
            p.y, p.x = d - u, a + w
    K.hollow(f, [(a, c), (b, c), (b, d), (a, d)], edge, z0, z1, *hole, depth, step=0.085, even=True)
    u0, u1, v0, v1 = hole
    um, vm, hu, hv = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2
    q_of = lambda v: (abs((U(v.co) - um) / hu) ** 3 + abs((v.co.z - vm) / hv) ** 3) ** (1 / 3)  # noqa: E731
    deep = [v for v in f.bm.verts if 0.01 < D(v.co) < depth + 0.07]
    for v in deep:
        for w in [h.other_vert(v) for h in v.link_edges]:
            if q_of(w) > 1.002 and q_of(v) < 0.998:
                o = v if 1 - q_of(v) < q_of(w) - 1 else w
                k = 1 / q_of(o)
                z = vm + (o.co.z - vm) * k
                move(o.co, um + (U(o.co) - um) * k, D(o.co))
                o.co.z = z
    for v in deep:
        move(v.co, U(v.co), (depth + 0.017) * (1 - max(0.0, 1 - max(0.0, 1 - q_of(v)) / 0.4) ** 3))
    rim = lambda v: abs(q_of(v) - 1) < 0.004  # noqa: E731
    for h in {h for v in deep for h in v.link_faces if len(h.verts) == 4}:
        o = list(h.verts)
        for e_ in (0, 1):
            if rim(o[e_]) and rim(o[e_ + 2]) and not (rim(o[1 - e_]) or rim(o[3 - e_])):
                bmesh.utils.face_split(h, o[e_], o[e_ + 2])
                break
    for h in {h for v in deep for h in v.link_faces}:
        h.smooth = True


def tune(p, a, b):
    """The cut face on the right at the back: five roots are a stave, pebbles are the notes, and an earthworm is the treble clef."""
    y = GY1
    ln = lambda i, x: 0.82 + 0.13 * i + 0.022 * math.sin(x * 2.1 + i * 0.4)  # noqa: E731
    q = Shape()
    for i in range(5):
        xs = K.span(b - 0.35, a + 0.35, 12)
        rope(q, [V(x, y + 0.008, ln(i, x)) for x in xs], [0.02 - 0.012 * k / 12 for k in range(13)], 4)
    deco(p, 'soil_c', q)
    s, t = Shape(), Shape()
    for k, h in enumerate((2, 3, 1, 1, 2, 3, 1, 1, 2, 3, 0)):              # the first bars of the march of the fleas, more or less
        x = b - 1.45 - 0.27 * k
        z = ln(h, x) + 0.065 * (k % 2)
        s.blob(V(x, y + 0.012, z), (0.082, 0.04, 0.062), seg=10, rings=6)
        t.box(V(x - 0.078, y - 0.005, z), V(x - 0.062, y + 0.014, z + 0.34))
        if k % 4 == 1:
            t.box(V(x - 0.34, y - 0.005, z + 0.3), V(x - 0.062, y + 0.014, z + 0.34))
    deco(p, 'pebble', s)
    deco(p, 'soil_b', t)
    c = V(b - 0.86, y + 0.03, 1.05)
    pts = [(-0.02, -0.02), (0.07, 0.03), (0.02, 0.12), (-0.1, 0.07), (-0.11, -0.07), (0.0, -0.16), (0.15, -0.09), (0.17, 0.08), (0.06, 0.24), (-0.05, 0.4), (-0.03, 0.55), (0.05, 0.53), (0.06, 0.4), (0.02, 0.1), (-0.02, -0.25), (-0.06, -0.36), (-0.15, -0.33)]
    P, _ = K.flowing([c + V(-u, 0.0, v * 0.92) for u, v in pts], 0.03, 3)
    P = P[::2] + ([P[-1]] if len(P) % 2 == 0 else [])
    w = rope(Shape(), P, [0.034 * min(1, 0.35 + k / 3, 0.35 + (len(P) - 1 - k) / 3) for k in range(len(P))], 6)
    deco(p, 'worm', w)
    deco(p, 'black', Shape().blob(P[-1] + V(0.006, 0.026, 0.014), (0.008,) * 3, seg=6, rings=4))
    for x, mc in ((b - 0.24, 0), (a + 0.28, 0.1)):
        scr(p, V(x, y, 1.12), Y, not mc, mc)


# ===================================================================== the case of the piano =====================================================================
LINE = [Vector((p.x, p.y)) for p in K.flowing([V(CX, PY0, 0), V(-1.6, PY0, 0), V(-0.85, PY0, 0), V(-0.15, -1.0, 0), V(0.5, -0.52, 0), V(1.15, 0.02, 0), V(1.85, 0.3, 0), V(2.5, 0.62, 0), V(2.9, 1.12, 0), V(TX, 1.62, 0), V(2.75, 2.1, 0), V(2.35, 2.32, 0), V(1.9, PY1, 0), V(1.0, PY1, 0), V(-0.6, PY1, 0), V(CX, PY1, 0)], 0.1, 5)[0]]


def out_at(i):
    """The direction out of the case at point i of its outline."""
    t = (LINE[min(i + 1, len(LINE) - 1)] - LINE[max(i - 1, 0)]).normalized()
    return Vector((t.y, -t.x))


INNER = [p - out_at(i) * (RIM + 0.02) for i, p in enumerate(LINE)]


def across(line, x):
    """The front and the back of an outline at x."""
    ys = [a.y + (b.y - a.y) * (x - a.x) / (b.x - a.x) for a, b in zip(line, line[1:]) if min(a.x, b.x) <= x <= max(a.x, b.x) and abs(b.x - a.x) > 1e-6]
    return (min(ys), max(ys)) if len(ys) > 1 else (line[len(line) // 2].y,) * 2


def between(line, x0, x1):
    """The part of the closed outline between x0 and x1."""
    poly = [(p.x, p.y) for p in line]
    for lim, s in ((x0, 1), (x1, -1)):
        o = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = s * (a[0] - lim), s * (b[0] - lim)
            if da >= 0:
                o.append(a)
            if (da > 0 > db) or (da < 0 < db):
                t = da / (da - db)
                o.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        poly = o
    out = []
    for a in poly:
        if not out or math.hypot(a[0] - out[-1][0], a[1] - out[-1][1]) > 0.02:
            out.append(a)
    return out


THETA = 57 * D2R                                 # how far the lid is open
LD, LN = V(0, -math.cos(THETA), math.sin(THETA)), V(0, math.sin(THETA), math.cos(THETA))
LO = V(0, PY1 - 0.02, ZT + 0.045)
LID = lambda x, s, w=0.0: V(x, 0, 0) + LO + LD * s + LN * w  # noqa: E731


def case():
    """The rim in five pieces, screwed on from outside, with a gilt line."""
    n = len(LINE) - 1
    cut = [0] + [min(range(n), key=lambda i: (LINE[i] - Vector(q)).length) for q in ((-0.25, -1.05), (1.45, 0.17), (2.93, 1.7))] + [min(range(n), key=lambda i: (LINE[i] - Vector((0.2, PY1))).length), n]
    for k, (i0, i1) in enumerate(zip(cut, cut[1:])):
        f = Fine()
        W = lambda i, z, d: V(LINE[i].x, LINE[i].y, z) + V(*out_at(i), 0) * d  # noqa: E731
        idx = list(range(i0, i1 + 1))
        t0, t1 = (0.003 if k else 0), (0.003 if k < 4 else 0)
        sh = lambda i: V(*(LINE[i1] - LINE[i0]).normalized(), 0) * (t0 if i == i0 else -t1 if i == i1 else 0)  # noqa: E731, B023
        zs = (ZB, ZB + 0.06, ZB + 0.35, ZB + 0.75, ZT - 0.05, ZT)
        ed = (0.0, 0.02, 0.02, 0.02, 0.02, 0.0)
        K.slab_into(f.bm, [[W(i, z, d) + sh(i) for z, d in zip(zs, ed)] for i in idx], [[W(i, z, -RIM) + sh(i) for z in zs] for i in idx])
        co = idx[::3] + ([idx[-1]] if idx[-1] not in idx[::3] else [])
        K.slab_into(f.px.bm, [[W(i, z, 0.02) for z in (ZB, ZT)] for i in co], [[W(i, z, -RIM) for z in (ZB, ZT)] for i in co])
        p = part('rim', 'piano', f)
        g, v = Shape(), Shape()
        for z0, z1, d in ((ZB + 0.12, ZB + 0.15, 0.03),):
            K.slab_into(g.bm, [[W(i, z, d) + sh(i) for z in (z0, z1)] for i in idx], [[W(i, z, 0.0) + sh(i) for z in (z0, z1)] for i in idx])
        deco(p, 'gold', g)
        K.slab_into(v.bm, [[W(i, z, -RIM + 0.004) + sh(i) for z in K.span(ZS, ZT - 0.03, 3)] for i in idx], [[W(i, z, -RIM - 0.012) + sh(i) for z in K.span(ZS, ZT - 0.03, 3)] for i in idx])
        deco(p, 'veneer', v)
        if k == 0:
            decal(deco(p, 'gold', K.letters(Shape(), 'NACHTEGAAL', facing(V(-1.5, PY0 - 0.02, ZB + 0.34), -Y), 0.205, 0.014, 0.005, 1.1)))
        for u, mc in ((0.3, 0), (0.72, 0.12)) if k < 3 else ((0.25, 0), (0.75, 0.2)):
            i = idx[round(u * (len(idx) - 1))]
            nn = V(*out_at(i), 0)
            o = W(i, ZB + 0.68, 0.02)
            deco(p, 'gold', Shape().cyl(o + nn * 0.012, 0.145, 0.026, axis=nn, seg=22))
            scr(p, o + nn * 0.025, nn, not mc, mc)


def lid():
    xs0, xs1 = -1.12, TX + 0.07
    yb = lambda x: across(LINE, min(x, TX - 0.012))  # noqa: E731
    over = 0.07
    s0 = lambda x: max(0.0, PY1 - yb(x)[1] - (over if x > 1.9 else 0))  # noqa: E731
    s1 = lambda x: PY1 - yb(x)[0] + over  # noqa: E731
    pieces = []
    for k, (x0, x1) in enumerate(((xs0, 0.86), (0.866, xs1))):
        xs = K.span(x0, x1, 14) if k == 0 else [x0 + (x1 - x0) * math.sin(PI / 2 * i / 16) for i in range(17)]
        f = Fine()
        for bm, gx, m in ((f.bm, xs, 9), (f.px.bm, xs[::4] + ([xs[-1]] if len(xs) % 4 != 1 else []), 1)):
            K.slab_into(bm, [[LID(x, s0(x) + (s1(x) - s0(x)) * j / m, 0.15) for j in range(m + 1)] for x in gx], [[LID(x, s0(x) + (s1(x) - s0(x)) * j / m, 0.0) for j in range(m + 1)] for x in gx])
        for q in f.bm.faces:
            q.smooth = False
        p = part('lid', 'piano', f, bev=0.02)
        pieces.append(p)
        v, b_ = Shape(), Shape()
        G = lambda x, u, w: LID(x, s0(x) + 0.09 + (s1(x) - s0(x) - 0.18) * u, w)  # noqa: E731
        gx = [min(x, x1 - 0.1) if k else max(x, x0 + 0.09) for x in xs]
        gx = sorted(set(gx))
        K.slab_into(v.bm, [[G(x, j / 9, 0.004) for j in range(10)] for x in gx], [[G(x, j / 9, -0.012) for j in range(10)] for x in gx])
        deco(p, 'veneer', v)
        # an inlay: a lighter band along the edge of the veneer
        for a, b in ((0.05, 0.075), (0.925, 0.95)):
            K.slab_into(b_.bm, [[G(x, u, -0.01) for u in (a, b)] for x in gx], [[G(x, u, -0.017) for u in (a, b)] for x in gx])
        deco(p, 'gilt', b_)
        for x, s, mc in (((-0.75, 0.55, 0), (0.35, 2.75, 0), (-0.8, 3.1, 0.3)) if k == 0 else ((1.3, 1.95, 0), (2.4, 1.0, 0))):
            q = LID(x, s, 0.15)
            if k == 0 and x < 0:                 # under the flap
                anchor(p, q, LN)
            else:
                scr(p, q, LN, not mc, mc)
    # ----- the front flap, folded back on top of it
    f = Fine()
    f.px.box(V(xs0 + 0.004, 0.02, 0.157), V(0.06, s1(-1.12) - 0.02, 0.297), 0, K.frame(LO, X, LD, LN))
    f.look(lambda q: q.box(V(xs0 + 0.004, 0.02, 0.157), V(0.06, s1(-1.12) - 0.02, 0.297), 0.02, K.frame(LO, X, LD, LN)))
    p = part('lid_flap', 'piano', f)
    deco(p, 'veneer', Shape().box(V(xs0 + 0.1, 0.12, 0.29), V(-0.04, s1(-1.12) - 0.12, 0.303), 0.004, K.frame(LO, X, LD, LN)))
    deco(p, 'gold', Shape().cyl(LID(xs0 + 0.004, 0.5, 0.157), 0.028, 0.34, axis=LD, seg=10).cyl(LID(xs0 + 0.004, 3.0, 0.157), 0.028, 0.34, axis=LD, seg=10))
    scr(p, LID(-0.5, 2.9, 0.303), LN, True)
    scr(p, LID(-0.5, 1.7, 0.303), LN, False, 0.1)
    # ----- the stick that holds it up
    a, b = V(0.42, across(LINE, 0.42)[0] + 0.09, ZT + 0.03), LID(0.42, 2.45, -0.02)
    d = (b - a).normalized()
    nn = d.cross(X).normalized()
    if nn.y > 0:
        nn = -nn
    f = Fine()
    fr = K.frame(a, X, d, X.cross(d))
    L = (b - a).length
    f.px.box(V(-0.17, 0.0, -0.075), V(0.17, 0.5, 0.075), 0, fr).box(V(-0.05, 0.49, -0.04), V(0.05, L, 0.04), 0, fr)
    f.look(lambda q: q.box(V(-0.055, 0.0, -0.045), V(0.055, L, 0.045), 0.015, fr).cyl(a + d * 0.24, 0.16, 0.13, axis=nn, seg=22, bev=0.012))
    p = part('lid_stick', 'gilt', f)
    deco(p, 'gold', Shape().box(V(-0.08, L - 0.1, -0.06), V(0.08, L - 0.04, 0.06), 0.01, fr).box(V(-0.1, -0.02, -0.08), V(0.1, 0.04, 0.08), 0.01, fr))
    scr(p, a + d * 0.24 + nn * 0.075, nn, True)
    return pieces


def bottom():
    """The soundboard and the beams under it, the keybed, and three legs on brass wheels."""
    e = 0.004
    host = {}
    for k, (x0, x1) in enumerate(((CX + 0.03, 0.3), (0.3, TX - 0.1))):
        pl = between(INNER, x0 + e * k, x1 - e * (1 - k))
        f = Fine()
        f.prism([V(a, b, ZB) for a, b in pl], Z * (ZS - ZB))
        p = part('soundboard', 'spruce', f)
        host[x0, x1] = p
        g, q = Shape(), Shape()
        for y in [PY0 + 0.24 * i for i in range(1, 15)]:                     # its grain runs along the strings
            xx = [a for a in K.span(x0, x1, 24) if across(INNER, a)[0] + 0.03 < y < across(INNER, a)[1] - 0.03]
            if len(xx) > 1:
                g.box(V(min(xx), y - 0.006, ZS - 0.002), V(max(xx), y + 0.006, ZS + 0.003))
        decal(deco(p, 'beam', g))
        for x in K.span(x0 + 0.35, x1 - 0.35, 3):
            a, b = across(INNER, x)
            q.box(V(x - 0.07, a + 0.03, ZB - 0.05), V(x + 0.07, b - 0.03, ZB + 0.05), 0.012)
        deco(p, 'beam', q)
    keybed = part('keybed', 'piano', bx(KX, CX + 0.026, PY0, PY1, ZB, ZB + 0.12, 0.4), bev=0.015)
    for y in (0.05, 1.28):                       # under the fleas
        anchor(keybed, V(-2.92, y, ZB + 0.12), Z)
    legs = (((-2.86, -0.72), keybed), ((-2.86, 1.92), keybed), ((1.95, 1.42), host[0.3, TX - 0.1]))
    for (x, y), top in legs:
        zt = ZB - GAP
        f = Fine()
        f.px.box(V(x - 0.17, y - 0.17, ZF), V(x + 0.17, y + 0.17, zt), 0)
        h = zt - ZF
        f.look(lambda q: q.lathe([(0.1, 0.2), (0.12, 0.24), (0.1, 0.3), (0.13, 0.36), (0.17, h * 0.72), (0.2, h * 0.8), (0.15, h * 0.84), (0.21, h * 0.88), (0.23, h)], V(x, y, ZF), seg=22))  # noqa: B023
        p = part('leg', 'piano', f)
        deco(p, 'gold', Shape().cyl(V(x, y, ZF + 0.1), 0.1, 0.09, axis=X, seg=18).box(V(x - 0.045, y - 0.12, ZF + 0.08), V(x + 0.045, y + 0.12, ZF + 0.2), 0.012).cyl(V(x, y, ZF + h * 0.845), 0.18, 0.035, seg=20).cyl(V(x, y, ZF + 0.22), 0.12, 0.04, seg=18))
        anchor(R.host_at(FLOOR, x, y), V(x, y, FZ), Z)
        anchor(p, V(x, y, zt), Z)
    return keybed, host


def keyboard(keybed):
    y0, y1 = PY0 + 0.2, PY1 - 0.2
    n = 22
    w = (y1 - y0) / n
    zk, zt = ZB + 0.47, ZB + 0.62
    for k, (a, b) in enumerate(((0, 7), (7, 14), (14, 22))):                 # from the treble (in front) to the bass
        ya, yb = y0 + w * a, y0 + w * b
        f = Fine()
        f.px.box(V(KX + 0.13, ya + 0.004, zk), V(CX - 0.17, yb - 0.004, zt), 0)
        f.look(lambda q: [q.box(V(KX + 0.13, y0 + w * i + 0.006, zk), V(CX - 0.17, y0 + w * (i + 1) - 0.006, zt - (0.05 if i == 3 else 0)), 0.01) for i in range(a, b)])  # noqa: B023
        p = part('keys', 'ivory', f)
        q = Shape()
        for i in range(a, b):
            if (n - 1 - i) % 7 not in (6, 2) and i > 0:                      # black keys in twos and threes, counted from the bass
                y = y0 + w * i
                q.box(V(KX + 0.5, y - 0.042, zt - 0.02), V(CX - 0.17, y + 0.042, zt + 0.075), 0.016)
        deco(p, 'ebony', q)
        scr(p, V(KX + 0.31, ya + w * 2.0, zt), Z, True)
        scr(p, V(KX + 0.31, yb - w * 2.0, zt), Z, False, 0.1)
    p = part('key_slip', 'piano', bx(KX - 0.07, KX + 0.1, PY0 + 0.2, PY1 - 0.2, ZB + 0.126, ZB + 0.5, 0.4), bev=0.02)
    deco(p, 'gold', Shape().box(V(KX - 0.078, PY0 + 0.2, ZB + 0.15), V(KX - 0.06, PY1 - 0.2, ZB + 0.18)))
    for y, mc in ((-0.55, 0), (1.75, 0.15)):
        scr(p, V(KX - 0.07, y, ZB + 0.335), -X, not mc, mc)
    for s, ya, yb in ((-1, PY0, PY0 + 0.19), (1, PY1 - 0.19, PY1)):
        f = Fine()
        f.px.box(V(KX - 0.07, ya, ZB + 0.126), V(CX - 0.004, yb, ZT - 0.1), 0)
        zz = [(KX - 0.07, ZB + 0.126), (CX - 0.004, ZB + 0.126), (CX - 0.004, ZT)] + [(CX - 0.004 - 0.75 * t, ZT - 0.34 * K.soft(t)) for t in K.span(0.08, 1, 8)] + [(KX + 0.06, ZT - 0.36), (KX - 0.02, ZT - 0.42), (KX - 0.07, ZT - 0.54)]
        f.look(lambda q: q.prism([V(a, ya, b) for a, b in zz], Y * (yb - ya), 0.015))  # noqa: B023
        p = part('cheek', 'piano', f)
        yo = ya if s < 0 else yb
        o = V(-2.92, yo + s * 0.012, ZB + 0.48)
        deco(p, 'gold', Shape().cyl(o, 0.145, 0.026, axis=Y, seg=22).box(V(KX - 0.07, min(yo, yo + s * 0.01), ZB + 0.126), V(CX, max(yo, yo + s * 0.01), ZB + 0.15)))
        scr(p, o + Y * s * 0.013, Y * s, True)
    # the board behind the keys, with the maker's name
    f = Fine()
    f.px.box(V(CX - 0.16, PY0 + 0.2, ZB + 0.5), V(CX - 0.006, PY1 - 0.2, ZT + 0.02), 0)
    sec = [(CX - 0.16, ZB + 0.5), (CX - 0.006, ZB + 0.5), (CX - 0.006, ZT + 0.02), (CX - 0.05, ZT + 0.02), (CX - 0.09, ZT - 0.03), (CX - 0.14, ZB + 0.72)]
    f.look(lambda q: q.prism([V(a, PY0 + 0.2, b) for a, b in sec], Y * (PY1 - PY0 - 0.4), 0.012))
    p = part('fallboard', 'piano', f)
    ex, up = -Y, V(0.05, 0, 0.42).normalized()
    fr = K.frame(V(CX - 0.118, 0.6, ZB + 0.94), ex, up, ex.cross(up))
    decal(deco(p, 'gold', K.letters(Shape(), 'NACHTEGAAL', fr, 0.2, 0.014, 0.006, 1.25)))
    deco(p, 'felt_b', Shape().box(V(CX - 0.17, PY0 + 0.21, ZB + 0.62), V(CX - 0.13, PY1 - 0.21, ZB + 0.65)))
    for y in (PY0 + 0.42, PY1 - 0.42):
        scr(p, V(CX - 0.16, y, ZB + 0.86), -X, y < 0, 0 if y < 0 else 0.1)
        deco(p, 'piano', Shape().cyl(V(CX - 0.1, y, ZB + 0.86), 0.14, 0.12, axis=X, seg=20))


def frame_of_iron():
    """The gilded frame with its round holes, and the strings over it: steel, and copper for the bass, which cross the others."""
    cuts = (CX + 0.68, -0.35, 1.2, TX - 0.2)
    pl = {}
    holes = {0: ((-0.98, -0.35, 0.2), (-0.98, 0.3, 0.24), (-0.98, 1.0, 0.24), (-0.98, 1.7, 0.2)), 1: ((0.05, 0.35, 0.24), (0.1, 1.1, 0.26), (0.1, 1.82, 0.2), (0.72, 0.75, 0.24), (0.76, 1.5, 0.24)), 2: ((1.68, 0.95, 0.2), (1.7, 1.75, 0.2), (2.3, 1.32, 0.22))}
    e = 0.004
    for k, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
        out = [Vector(p) for p in between(INNER, x0 + e * (k > 0), x1 - e * (k < 2))]
        f = Fine()
        bm = bmesh.new()
        loops = [out] + [[Vector((x + r * math.cos(2 * PI * i / 20), y + r * math.sin(2 * PI * i / 20))) for i in range(20)] for x, y, r in holes[k]]
        rows = [[[bm.verts.new((p.x, p.y, z)) for p in lp] for lp in loops] for z in (ZP, ZP + 0.13)]
        for a, b in zip(*rows):
            for i in range(len(a)):
                bm.faces.new((a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]))
        for r in rows:
            es = [bm.edges.get((lp[i], lp[(i + 1) % len(lp)])) for lp in r for i in range(len(lp))]
            bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=es)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new('tmp')
        bm.to_mesh(me)
        bm.free()
        f.bm.from_mesh(me)
        f.px.prism([V(p.x, p.y, ZP) for p in out], Z * 0.13)
        p = part('iron_frame', 'plate', f)
        pl[k] = p
        q = Shape()
        for x, y, r in holes[k]:
            K.torus(q, V(x, y, ZP + 0.13), r + 0.025, 0.018, seg=20, ring=5)
        for (x, y), mc in zip(((-0.62, -0.62), (-0.62, 2.0)) if k == 0 else ((0.5, 0.02), (0.44, 2.0)) if k == 1 else ((2.02, 0.84), (2.05, 1.98)), (0, 0.1)):
            q.cyl(V(x, y, ZP + 0.2), 0.135, 0.16, seg=18, bev=0.01)
            scr(p, V(x, y, ZP + 0.28), Z, not mc, mc)
        deco(p, 'plate', q)
    # strings: (y at the pins, y at the far end, x at the far end); each is cut where the frame is
    st, cu = {k: Shape() for k in pl}, {k: Shape() for k in pl}

    def string(sh, a, b, r):
        d = b - a
        for k, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
            u0, u1 = max(a.x, x0 + 0.005), min(b.x, x1 - 0.005)
            if u1 - u0 > 0.05:
                p, q = a + d * ((u0 - a.x) / d.x), a + d * ((u1 - a.x) / d.x)
                sh[k].tube([p, q], [r, r], seg=3)
    zs = ZP + 0.18
    px = cuts[0] + 0.12
    for i in range(30):
        y = PY0 + 0.34 + i * 0.076
        xe = max(x for x in K.span(px + 0.6, TX - 0.35, 60) if across(INNER, x)[0] < y + 0.1 * (i / 30) - 0.1)
        string(st, V(px, y, zs), V(xe, y + 0.12 * (xe - px) / 4, zs), 0.009)
    for i in range(11):
        y = 1.32 + i * 0.075
        string(cu, V(px, y, zs + 0.06), V(2.35 - 0.05 * i, y - 0.62 + 0.03 * i, zs + 0.05), 0.017)
    for k in pl:
        for sh, m in ((st[k], 'string'), (cu[k], 'copper')):
            if sh.bm.faces:
                deco(pl[k], m, sh)
    q = Shape()                                   # the pins they're tuned with, on a bar
    r = Shape().box(V(cuts[0] + 0.01, PY0 + 0.24, ZP + 0.1), V(cuts[0] + 0.24, PY1 - 0.24, ZP + 0.16), 0.01)
    for i in range(36):
        q.cyl(V(cuts[0] + 0.07 + 0.09 * (i % 2), PY0 + 0.32 + i * 0.079, ZP + 0.2), 0.017, 0.12, seg=6)
    deco(pl[0], 'steel', q)
    deco(pl[0], 'plate', r)
    return pl, zs


def hammers():
    """The hammers behind the keys, in two halves."""
    ym = (PY0 + PY1) / 2
    for k, (a, b) in enumerate(((PY0 + 0.21, ym - 0.003), (ym + 0.003, PY1 - 0.21))):
        f = Fine()
        f.px.box(V(CX + 0.034, a, ZS + 0.006), V(CX + 0.65, b, ZS + 0.44), 0)
        f.look(lambda q: q.box(V(CX + 0.034, a, ZS + 0.006), V(CX + 0.65, b, ZS + 0.16), 0.01).box(V(CX + 0.05, a, ZS + 0.15), V(CX + 0.2, b, ZS + 0.4), 0.012))  # noqa: B023
        p = part('hammers', 'beam', f)
        w, h, r = Shape(), Shape(), Shape()
        n = 14
        for i in range(n):
            y = a + (b - a) * (i + 0.5) / n
            up = 0.07 if (i * 5 + k) % 7 == 2 else 0.0
            w.tube([V(CX + 0.16, y, ZS + 0.37), V(CX + 0.5, y, ZS + 0.4 + up)], [0.014, 0.014], seg=4)
            h.blob(V(CX + 0.52, y, ZS + 0.5 + up), (0.052, 0.043, 0.1), seg=8, rings=6)
            r.box(V(CX + 0.485, y - 0.036, ZS + 0.4 + up), V(CX + 0.555, y + 0.036, ZS + 0.45 + up), 0.006)
        deco(p, 'wood', w)
        deco(p, 'felt', h)
        deco(p, 'felt_b', r)
        scr(p, V(CX + 0.34, a + 0.62, ZS + 0.44), Z, True)
        deco(p, 'beam', Shape().box(V(CX + 0.2, a + 0.46, ZS + 0.1), V(CX + 0.48, a + 0.78, ZS + 0.44), 0.012))


# ===================================================================== the curtain and the box =====================================================================
def drape(x0, x1, z0, z1, y, k0, amp=0.085, wave=0.34, nz=7, th=0.03):
    """A curtain that hangs in folds: a grid, a little deeper at the hem."""
    n = max(6, round((x1 - x0) / wave * 8))
    rows = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        ph = 2 * PI * (x - k0) / wave
        rows.append([V(x, y - amp * (0.55 + 0.45 * (1 - j / nz)) * (math.sin(ph) + 0.25 * math.sin(2.3 * ph + 1 + 0.4 * j)), z0 + (z1 - z0) * j / nz) for j in range(nz + 1)])
    return K.sheet(Shape(), rows, th)


def curtain():
    ym = CUR
    xs = (GX0 + 0.42, -2.1, 0.0, 2.1, GX1 - 0.42)
    zb = FZ + 0.03
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        f = Fine()
        f.px.box(V(a + 0.004, ym - 0.1, zb), V(b - 0.004, ym + 0.1, ZTR - 0.01), 0)
        s = drape(a + 0.004, b - 0.004, zb, ZTR - 0.02, ym, 0.0, nz=5, th=0.016)
        me = bpy.data.meshes.new('tmp')
        s.bm.to_mesh(me)
        s.bm.free()
        f.bm.from_mesh(me)
        p = part('curtain', 'curtain', f)
        q = drape(a + 0.004, b - 0.004, zb, zb + 0.16, ym - 0.012, 0.0, 0.088, nz=1)
        deco(p, 'fringe', q)
        deco(p, 'curtain_c', drape(a, b, zb, ZTR - 0.02, ym + 0.017, 0.0, nz=5, th=0.016))
        d = Shape()                               # battens and ties at the back
        for z in (3.05, 5.75):
            d.box(V(a + 0.02, ym + 0.07, z - 0.07), V(b - 0.02, ym + 0.15, z + 0.07), 0.01)
        deco(p, 'wood_b', d)
        for x, z, mc in ((a + 0.5, 5.75, 0), (b - 0.5, 5.75, 0.12), ((a + b) / 2, 3.05, 0.25)):
            scr(p, V(x, ym + 0.15, z), Y, not mc, mc)
    # the towers at both ends, and the truss
    for s in (-1, 1):
        x = s * (GX1 - 0.21)
        f = Fine()
        f.px.box(V(x - 0.19, ym - 0.19, ZF), V(x + 0.19, ym + 0.19, ZTR), 0)
        f.look(lambda q: lattice(q, V(x, ym, ZF), V(x, ym, ZTR), 0.15, 9))  # noqa: B023
        p = part('tower', 'iron', f)
        deco(p, 'iron', Shape().box(V(x - 0.19, ym - 0.19, ZF), V(x + 0.19, ym + 0.19, ZF + 0.05), 0.01).box(V(x - 0.13, ym + 0.13, 4.2), V(x + 0.13, ym + 0.19, 4.5), 0.01).box(V(x - 0.19, ym - 0.19, ZTR - 0.04), V(x + 0.19, ym + 0.19, ZTR), 0.01))
        anchor(R.host_at(FLOOR, x, ym), V(x, ym, FZ), Z)
        anchor(p, V(x, ym, ZTR), Z)
        scr(p, V(x, ym + 0.19, 4.35), Y, False, 0.1)
    zt = ZTR + GAP
    for i, (a, b) in enumerate(((GX0, -1.5), (-1.494, 1.494), (1.5, GX1))):
        f = Fine()
        f.px.box(V(a, ym - 0.17, zt), V(b, ym + 0.17, zt + 0.34), 0)
        f.look(lambda q: lattice(q, V(a, ym, zt + 0.17), V(b, ym, zt + 0.17), 0.15, 7))  # noqa: B023
        p = part('truss', 'iron', f)
        q = Shape()
        for x in ((a + b) / 2 - 0.45, (a + b) / 2 + 0.45):
            q.box(V(x - 0.15, ym - 0.17, zt + 0.3), V(x + 0.15, ym + 0.17, zt + 0.34), 0.008)
            scr(p, V(x, ym, zt + 0.34), Z, x < (a + b) / 2, 0.0 if x < (a + b) / 2 else 0.1)
        deco(p, 'iron', q)
        # the pelmet hangs in front of it: swags with a gilt fringe
        f = Fine()
        ya = ym - 0.2
        f.px.box(V(a + 0.02, ya - 0.17, zt - 0.62), V(b - 0.02, ya, zt + 0.36), 0)
        n = 3
        g, t = Shape(), Shape()
        f.look(lambda s_: s_.box(V(a + 0.02, ya - 0.13, zt + 0.22), V(b - 0.02, ya, zt + 0.36), 0.015))  # noqa: B023
        for j in range(n):
            x0, x1 = a + 0.02 + (b - a - 0.04) * j / n, a + 0.02 + (b - a - 0.04) * (j + 1) / n
            low = lambda u: 0.32 + 0.34 * (1 - (2 * u - 1) ** 2) ** 0.8  # noqa: E731
            P = [[V(x0 + (x1 - x0) * u, ya - 0.06 - 0.075 * math.sin(PI * v) * (1 - (2 * u - 1) ** 4) - 0.018 * math.sin(v * 5 * PI), zt + 0.3 - low(u) * v * 1.25) for v in K.span(0, 1, 8)] for u in K.span(0, 1, 10)]
            f.look(lambda s_: K.sheet(s_, P, 0.03))  # noqa: B023
            e_ = [r[-1] + V(0, -0.008, 0.0) for r in P]
            K.sheet(g, [[o - Z * 0.09, o - Z * 0.045, o + Z * 0.012] for o in e_], 0.035)
            if j:
                t.lathe([(0.0, -0.5), (0.05, -0.48), (0.035, -0.28), (0.05, -0.24), (0.02, -0.2), (0.012, 0.0)], V(x0, ya - 0.12, zt + 0.12), seg=10)
        p = part('pelmet', 'curtain_b', f)
        deco(p, 'fringe', g)
        deco(p, 'fringe', t)
        deco(p, 'gilt', Shape().box(V(a + 0.02, ya - 0.17, zt + 0.32), V(b - 0.02, ya + 0.0, zt + 0.37), 0.012).box(V(a + 0.02, ya - 0.15, zt + 0.21), V(b - 0.02, ya - 0.11, zt + 0.24), 0.006))
        for x, mc in zip(((-4.38, -2.0), (-1.1, 1.1), (2.0, 4.38))[i], (0, 0.15)):
            scr(p, V(x, ya - 0.085, zt + 0.37), Z, not mc, mc)


def lattice(q, a, b, r, n, w=0.035):
    """A truss of four tubes with zigzag bracing between a and b."""
    d = (b - a).normalized()
    s = Vector(X if abs(d.x) < 0.5 else Y)
    t = d.cross(s).normalized()
    cs = [s * (r * i) + t * (r * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    L = (b - a).length
    for c in cs:
        K.bar(q, a + c, b + c, w, side=s)
    for c0, c1 in zip(cs, cs[1:] + cs[:1]):
        for k in range(n):
            u, v = L * k / n, L * (k + 1) / n
            p0, p1 = (c0, c1) if k % 2 else (c1, c0)
            K.bar(q, a + d * u + p0, a + d * v + p1, w * 0.55, side=s)


# ===================================================================== things to draw with =====================================================================
hold = R.hold


def txt(d, m, s, o, n, h, depth=0.008, fat=0.003, sp=1.05, tilt=0.0):
    """Lettering on something drawn with a deco(): through o, looking along n."""
    fr = facing(V(*o), n) @ Matrix.Rotation(tilt * D2R, 4, 'Z')
    d(m, lambda q: K.letters(q, s, fr, h, depth, fat, sp), True)


def tb(q, pts, r, n=3, seg=6):
    """A soft line through points."""
    P, rr = K.flowing([V(*p) for p in pts], r, n)
    return rope(q, P, rr, seg)


def bl(q, c, r, seg=10, rings=7):
    return q.blob(V(*c), r if isinstance(r, tuple) else (r,) * 3, seg=seg, rings=rings)


BOUT = [(0.0, 0.0), (0.02, 0.17), (0.09, 0.29), (0.2, 0.335), (0.32, 0.3), (0.42, 0.225), (0.5, 0.2), (0.58, 0.215), (0.68, 0.26), (0.8, 0.27), (0.91, 0.21), (0.98, 0.1), (1.0, 0.0)]


def fiddle(d, fr, L, m='violin', neck=0.62):
    """A violin, a cello or a bass with a body L long: y of fr along it, from its tail to its neck, z out of its belly."""
    th = L * 0.17
    pts = [V(w * L, v * L, -th / 2) for v, w in BOUT] + [V(-w * L, v * L, -th / 2) for v, w in BOUT[-2:0:-1]]
    d(m, lambda q: into(q, lambda s: s.prism(pts, Z * th, L * 0.035), fr))
    top = L * (1 + neck)
    d('ebony', lambda q: into(q, lambda s: (s.box(V(-0.034 * L, 0.62 * L, th / 2), V(0.034 * L, top, th / 2 + 0.055 * L), 0.004), s.box(V(-0.045 * L, 0.03 * L, th / 2), V(0.045 * L, 0.26 * L, th / 2 + 0.05 * L), 0.003),
                                              [s.box(V(e * 0.12 * L - 0.012 * L, 0.36 * L, th / 2), V(e * 0.12 * L + 0.012 * L, 0.56 * L, th / 2 + 0.012 * L)) for e in (-1, 1)]), fr))
    d(m, lambda q: into(q, lambda s: (s.box(V(-0.04 * L, top - 0.01, -0.02 * L), V(0.04 * L, top + 0.17 * L, th / 2 + 0.03 * L), 0.005), s.cyl(V(0, top + 0.2 * L, th * 0.25), 0.065 * L, 0.1 * L, axis=X, seg=12)), fr))
    d('paper', lambda q: into(q, lambda s: s.box(V(-0.09 * L, 0.42 * L, th / 2), V(0.09 * L, 0.45 * L, th / 2 + 0.08 * L)), fr))


def bow(d, a, b, r=0.009):
    a, b = V(*a), V(*b)
    u = (b - a).normalized()
    s = u.cross(Y if abs(u.y) < 0.8 else X).normalized() * 0.03
    d('wood_b', lambda q: tb(q, (a + s * 0.6, a.lerp(b, 0.5) + s * 1.3, b + s * 0.8), r))
    d('paper', lambda q: K.bar(q, a, b, 0.012, 0.004))


def tux(d, tie='white', back=True):
    """A tailcoat on a man(): shirt, tie, lapels and tails."""
    d('white', lambda q: bl(q, (0, -0.058, 0.44), (0.052, 0.048, 0.105)))
    d(tie, lambda q: [q.cyl(V(e * 0.025, -0.1, 0.525), 0.024, 0.042, axis=V(e, 0, 0), r2=0.008, seg=8) for e in (-1, 1)])
    if back:
        d('tails', lambda q: [q.box(V(e * 0.052 - 0.045, 0.045, 0.08), V(e * 0.052 + 0.045, 0.095, 0.38), 0.012) for e in (-1, 1)])


def top_hat(d, m='black', band='red', z=0.7, k=1.0, y=0.01):
    d(m, lambda q: q.cyl(V(0, y, z), 0.125 * k, 0.02, seg=20).cyl(V(0, y, z + 0.08 * k), 0.078 * k, 0.16 * k, r2=0.086 * k, seg=18, bev=0.006))
    d(band, lambda q: q.cyl(V(0, y, z + 0.028 * k), 0.082 * k, 0.034 * k, seg=18))


def chair_look(m2=None):
    """A gilt orchestra chair, looking to -y, with its seat at 0.28."""
    def look(q):
        for x in (-0.13, 0.13):
            q.box(V(x - 0.014, -0.13, 0), V(x + 0.014, -0.1, 0.26)).box(V(x - 0.014, 0.12, 0), V(x + 0.014, 0.148, 0.62))
        q.box(V(-0.15, -0.14, 0.245), V(0.15, 0.15, 0.275), 0.006).box(V(-0.144, 0.12, 0.54), V(0.144, 0.148, 0.62), 0.008).box(V(-0.13, 0.125, 0.4), V(0.13, 0.143, 0.44))
        q.box(V(-0.125, -0.122, 0.1), V(0.125, -0.108, 0.12)).box(V(-0.137, -0.1, 0.14), V(-0.123, 0.12, 0.16)).box(V(0.123, -0.1, 0.14), V(0.137, 0.12, 0.16))
    return look


def sitter(name, m, x, y, turn, coat, z=None, h=0.83, host=None, seat='curtain_b', look=None, sz=0.29, sy=0.02, **kw):
    """Somebody on a chair: one part, with the screw on the head. Returns the part, deco() and the frame of the head."""
    c = V(x, y, ZF if z is None else z)
    fn = look or chair_look()
    p, d = on(host or R.host_at(FLOOR, x, y), name, m, c, (0.2, 0.2), h, fn, turn, at=(0, sy + kw.pop('sx', 0.0), h))
    if seat and not look:
        d(seat, lambda q: q.box(V(-0.135, -0.13, 0.27), V(0.135, 0.12, 0.3), 0.012))
    g = at_(c, turn)
    up = K.human(B, p, g @ Matrix.Translation((0, sy, sz)), coat, **kw)
    return p, d, g.inverted() @ up


def stand_look(q, h=0.6, tilt=0.5):
    """A music stand, its desk towards +y (whoever reads it stands at -y looking to +y)."""
    for a in (90, 210, 330):
        q.tube([V(0, 0, 0.1), V(0.13 * math.cos(a * D2R), 0.13 * math.sin(a * D2R), 0.01)], [0.011, 0.011], seg=5)
    q.cyl(V(0, 0, h * 0.5 + 0.03), 0.013, h * 0.95, seg=7)
    q.box(V(-0.17, -0.012, 0), V(0.17, 0.0, 0.24), 0.003, K.frame(V(0, -0.02, h - 0.02), X, V(0, tilt, 1).normalized(), X.cross(V(0, tilt, 1).normalized())))
    q.box(V(-0.17, -0.055, h - 0.035), V(0.17, 0.0, h - 0.018))


def sheet_music(d, h=0.6, tilt=0.5, o=(0, 0, 0), w=0.29, hh=0.21):
    """Two pages of notes on a stand_look()."""
    up = V(0, tilt, 1).normalized()
    fr = K.frame(V(o[0], o[1] - 0.034, o[2] + h - 0.01), X, up, X.cross(up))
    d('paper', lambda q: q.box(V(-w / 2, 0.0, -0.002), V(-0.004, hh, 0.008), 0, fr).box(V(0.004, 0.0, -0.002), V(w / 2, hh, 0.008), 0, fr))

    def ink(q):
        for s in (-1, 1):
            for i in range(3):
                z = hh * (0.2 + 0.27 * i)
                for k in range(3):
                    q.box(V(s * w / 4 - w * 0.2, z + k * 0.012, 0.008), V(s * w / 4 + w * 0.2, z + k * 0.012 + 0.003, 0.0095), 0, fr)
                for k in range(4):
                    q.box(V(s * w / 4 - w * 0.16 + k * w * 0.095, z + 0.012 * ((k * 5 + i) % 3) - 0.003, 0.0095), V(s * w / 4 - w * 0.16 + k * w * 0.095 + 0.014, z + 0.012 * ((k * 5 + i) % 3) + 0.009, 0.012), 0, fr)
    d('black', ink, True)


# ===================================================================== on the piano =====================================================================
def fittings(keybed, board):
    """The shelf and the desk with the march of the fleas on it, a cat on the keys, the pedals."""
    y0, y1 = PY0 + RIM + 0.03, PY1 - RIM - 0.03
    p = part('music_shelf', 'piano', bx(-2.17, -1.42, y0, y1, ZT - 0.13, ZT - 0.05, 0.4), bev=0.012)
    deco(p, 'gold', Shape().box(V(-2.176, y0, ZT - 0.11), V(-2.16, y1, ZT - 0.07)))
    for y in (-0.72, 1.86):                      # under the metronome and the candlestick
        anchor(p, V(-1.8, y, ZT - 0.05), Z)
    zs = ZT - 0.05
    # the desk: a fretwork of a lyre, and the sheet music as big as a bed
    f = Fine()
    up = V(0.36, 0, 1).normalized()
    fr = K.frame(V(-1.95, 0.6, zs + 0.02), -Y, up, (-Y).cross(up))
    f.px.box(V(-1.02, 0.03, -0.05), V(1.02, 1.0, 0.0), 0, fr)
    f.look(lambda q: q.box(V(-1.02, 0, -0.05), V(1.02, 0.07, 0.0), 0.01, fr).box(V(-1.0, 0.93, -0.05), V(1.0, 1.0, 0.0), 0.012, fr).box(V(-1.02, 0.05, -0.05), V(-0.94, 0.96, 0.0), 0.01, fr).box(V(0.94, 0.05, -0.05), V(1.02, 0.96, 0.0), 0.01, fr)
           .box(V(-1.02, 0.0, -0.03), V(1.02, 0.03, 0.1), 0.01, fr).box(V(-0.72, 0.05, -0.045), V(0.72, 0.95, -0.01), 0.01, fr))
    f.look(lambda q: [K.bar(q, fr @ V(e * 0.83, 0.07, -0.02), fr @ V(e * 0.83, 0.94, -0.02), 0.035) for e in (-1, 1)])
    f.look(lambda q: K.bar(q, V(-1.62, 0.0, zs + 0.01), fr @ V(0.6, 0.8, -0.05), 0.05) and K.bar(q, V(-1.62, 1.2, zs + 0.01), fr @ V(-0.6, 0.8, -0.05), 0.05))
    p = part('music_desk', 'piano', f)
    deco(p, 'gold', K.gear(Shape(), fr @ V(0.83, 0.5, -0.02), fr.to_3x3() @ Z, 0.07, 9, 0.03, 0.02).cyl(fr @ V(-0.83, 0.5, -0.02), 0.08, 0.03, axis=fr.to_3x3() @ Z, seg=16))
    bk = K.frame(fr @ V(0, 0.5, -0.051), Y, up, Y.cross(up))      # its back, which the hall sees: a lyre between two branches
    q = Shape()
    for e in (-1, 1):
        for pts, rr in ((((0.03, -0.26), (0.19, -0.16), (0.16, 0.05), (0.1, 0.16), (0.2, 0.3)), [0.024, 0.032, 0.028, 0.02, 0.012]), (((0.3, -0.26), (0.48, -0.2), (0.62, -0.05), (0.66, 0.16)), [0.02, 0.018, 0.014, 0.008])):
            tb(q, [bk @ V(e * a, b, 0.0) for a, b in pts], rr, 3, 6)
        for a, b, t in ((0.4, -0.18, 60), (0.52, -0.19, -10), (0.52, -0.08, 80), (0.63, -0.08, 5), (0.61, 0.05, 110), (0.7, 0.06, 40)):
            dd = V(math.cos(t * D2R) * e, math.sin(t * D2R), 0)
            q.prism([bk @ (V(e * a, b, 0) + dd * u + V(-dd.y, dd.x, 0) * w) for u, w in ((-0.075, 0), (-0.01, 0.028), (0.075, 0), (-0.01, -0.028))], bk.to_3x3() @ Z * 0.012)
    q.box(V(-0.17, 0.17, -0.005), V(0.17, 0.2, 0.02), 0, bk).box(V(-0.1, -0.31, -0.005), V(0.1, -0.26, 0.025), 0, bk)
    for k in range(-2, 3):
        q.box(V(k * 0.036 - 0.005, -0.25, -0.004), V(k * 0.036 + 0.005, 0.18, 0.012), 0, bk)
    deco(p, 'gold', q)
    bz = fr @ V(0, 0.965, -0.02)
    scr(p, V(bz.x + 0.0, 0.6, bz.z + 0.045), Z, True)
    f = Fine()
    f.px.box(V(-0.66, 0.035, 0.004), V(0.66, 0.9, 0.05), 0, fr)
    f.look(lambda q: [K.sheet(q, [[fr @ V(s * (0.012 + 0.63 * u), 0.04 + 0.84 * v, 0.018 + 0.05 * math.sin(PI * u) * (0.6 + 0.4 * v)) for v in K.span(0, 1, 3)] for u in (K.span(1, 0, 8) if s < 0 else K.span(0, 1, 8))], 0.012) for s in (-1, 1)])
    p = part('sheet_music', 'paper', f)
    q = Shape()
    n = Shape()
    pt = lambda s, u, v, w=0.0: fr @ V(s * (0.012 + 0.63 * u), 0.04 + 0.84 * v, 0.0205 + w + 0.05 * math.sin(PI * u) * (0.6 + 0.4 * v))  # noqa: E731
    for s in (-1, 1):
        for i in range(3):
            v0 = (0.1, 0.36, 0.62)[i] if s > 0 else (0.08, 0.32, 0.56)[i]
            for j in range(4):
                [q.bm.faces.new([q.bm.verts.new(pt(s, u, v, 0.002)) for u, v in ((a, v0 + j * 0.035), (b, v0 + j * 0.035), (b, v0 + j * 0.035 + 0.006), (a, v0 + j * 0.035 + 0.006))][::s]) for a, b in zip(K.span(0.08, 0.92, 6), K.span(0.08, 0.92, 6)[1:])]
            for k in range(8):                    # notes that jump, like fleas
                u, v = 0.14 + 0.1 * k, v0 + 0.035 * ((k * 3 + i + s) % 5) - 0.01
                n.blob(pt(s, u, v, 0.003), (0.013, 0.019, 0.015), seg=6, rings=3)
                n.tube([pt(s, u + 0.024, v, 0.004), pt(s, u + 0.024, v + 0.1, 0.004)], [0.004, 0.004], seg=3)
    decal(deco(p, 'dark', q))
    decal(deco(p, 'black', n))
    decal(deco(p, 'red', K.letters(Shape(), 'VLOOIENMARS', fr @ Matrix.Translation((-0.32, 0.79, 0.062)), 0.058, 0.008, 0.003, 1.05)))
    decal(deco(p, 'red', K.letters(Shape(), 'KRIEBEL KRIEBEL', fr @ Matrix.Translation((0.32, 0.8, 0.064)), 0.04, 0.006, 0.001, 1.05)))
    scr(p, fr @ V(0.42, 0.62, 0.068), fr.to_3x3() @ Z, True)
    scr(p, fr @ V(-0.42, 0.5, 0.068), fr.to_3x3() @ Z, False, 0.1)
    # beside it: a candlestick with four arms, and a metronome with a snail who can't keep up
    p, d = on(None, 'candlestick', 'gold', V(-1.8, 1.86, zs + GAP), (0.17, 0.17), 0.62, lambda q: (q.lathe([(0.13, 0), (0.13, 0.03), (0.05, 0.06), (0.03, 0.12), (0.05, 0.2), (0.025, 0.28), (0.03, 0.44), (0.06, 0.47), (0.06, 0.5)], V(0, 0, 0), seg=16),
                                                                                                        [tb(q, ((0, 0, 0.3), (0, e * 0.1, 0.24), (0, e * 0.17, 0.32), (0, e * 0.17, 0.42)), 0.014) and q.cyl(V(0, e * 0.17, 0.43), 0.045, 0.02, seg=12) for e in (-1, 1)]), at=(0, 0, 0.62))
    d('white', lambda q: [q.cyl(V(0, y, z), 0.028, 0.12, seg=10) for y, z in ((0, 0.56), (-0.17, 0.5), (0.17, 0.5))])
    d('flame', lambda q: [q.blob(V(0, y, z), (0.017, 0.017, 0.036), seg=7, rings=6) for y, z in ((-0.17, 0.6), (0.17, 0.6))])
    p, d = on(None, 'metronome', 'veneer_b', V(-1.8, -0.72, zs + GAP), (0.17, 0.17), 0.5, lambda q: (q.prism([V(-0.16, -0.13, 0.03), V(0.16, -0.13, 0.03), V(0.075, -0.13, 0.48), V(-0.075, -0.13, 0.48)], Y * 0.24, 0.01), q.box(V(-0.18, -0.16, 0), V(0.18, 0.14, 0.04), 0.01)), -90, at=(0, 0, 0.485))
    d('paper', lambda q: q.prism([V(-0.1, -0.137, 0.08), V(0.1, -0.137, 0.08), V(0.05, -0.137, 0.42), V(-0.05, -0.137, 0.42)], Y * 0.01))
    d('gold', lambda q: K.bar(q, V(0.0, -0.15, 0.1), V(0.11, -0.15, 0.44), 0.012) and q.box(V(0.05, -0.165, 0.27), V(0.12, -0.14, 0.33), 0.006))
    d('red', lambda q: [q.box(V(-0.03, -0.142, 0.12 + 0.05 * i), V(0.03, -0.136, 0.128 + 0.05 * i)) for i in range(6)], True)
    # a cat walks over the keys: that's the only piano music tonight
    K.cat(B, 'cat', V(-2.72, 1.585, ZB + 0.62 + 0.08), 215, 'cat', 'white', 'sit', 0.92)
    # the pedals hang under the keybed, in a lyre
    f = Fine()
    x, y = -2.72, 0.6
    zt = ZB - GAP
    f.px.box(V(x - 0.17, y - 0.24, ZF + 0.12), V(x + 0.17, y + 0.24, zt), 0)
    f.look(lambda q: q.box(V(x - 0.1, y - 0.3, ZF + 0.12), V(x + 0.1, y + 0.3, ZF + 0.24), 0.02).box(V(x - 0.12, y - 0.24, zt - 0.08), V(x + 0.12, y + 0.24, zt), 0.015))
    f.look(lambda q: [rope(q, K.flowing([V(x, y + e * 0.12, zt - 0.06), V(x, y + e * 0.1, zt - 0.3), V(x, y + e * 0.24, zt - 0.5), V(x, y + e * 0.24, zt - 0.72), V(x, y + e * 0.1, ZF + 0.22)], 0.035, 4)[0], [0.035] * 17, 8) for e in (-1, 1)])
    p = part('pedals', 'piano', f)
    deco(p, 'gold', Shape().cyl(V(x, y - 0.05, (ZF + zt) / 2 + 0.1), 0.013, zt - ZF - 0.3, seg=6).cyl(V(x, y + 0.05, (ZF + zt) / 2 + 0.1), 0.013, zt - ZF - 0.3, seg=6))
    q = Shape()
    for e in (-1, 0, 1):
        q.box(V(x - 0.36, y + e * 0.17 - 0.045, ZF + 0.14), V(x - 0.08, y + e * 0.17 + 0.045, ZF + 0.175), 0.012)
    deco(p, 'gold', q)
    anchor(p, V(x, y, zt), Z)
    return p


# ===================================================================== in front of the piano =====================================================================
def orchestra():
    # ----- the footlights: shells along the edge
    for i, (a, b) in enumerate(((-4.55, -1.72), (-1.48, 0.62), (1.95, 4.55))):
        f = Fine()
        f.px.box(V(a, GY0 + 0.05, ZF), V(b, GY0 + 0.24, ZF + 0.12), 0)
        f.look(lambda q: q.box(V(a, GY0 + 0.05, ZF), V(b, GY0 + 0.24, ZF + 0.035), 0.008))  # noqa: B023
        p = part('footlights', 'gilt', f)
        n = round((b - a) / 0.42)
        q, l_ = Shape(), Shape()
        for k in range(n):
            x = a + (b - a) * (k + 0.5) / n
            P = [[V(x + 0.17 * r * math.cos(t), GY0 + 0.09 - 0.05 * r * r - 0.01 * math.cos(t * 14), ZF + 0.03 + 0.2 * r * math.sin(t)) for r in (0.08, 0.45, 0.8, 1.0)] for t in K.span(0.0, PI, 14)]
            K.sheet(q, P, 0.012)
            l_.blob(V(x, GY0 + 0.15, ZF + 0.07), (0.045, 0.045, 0.045), seg=9, rings=6)
        deco(p, 'gilt', q)
        deco(p, 'lamp', l_)
        for k, mc in (((0.5, 0),) if n < 6 else ((2.0 / n, 0), (1 - 2.0 / n, 0.1))):
            x = a + (b - a) * k
            scr(p, V(x, GY0 + 0.19, ZF + 0.12), Z, not mc, mc)
            deco(p, 'gilt', Shape().cyl(V(x, GY0 + 0.19, ZF + 0.06), 0.05, 0.12, seg=12))

    # ----- the conductor, on his box
    x, y = -0.42, -2.92
    p, d = stand('podium', 'curtain_b', x, y, (0.46, 0.42), 0.24, lambda q: (q.box(V(-0.46, -0.42, 0), V(0.46, 0.42, 0.05), 0.012), q.box(V(-0.42, -0.38, 0.05), V(0.42, 0.38, 0.2), 0.0), q.box(V(-0.46, -0.42, 0.19), V(0.46, 0.42, 0.24), 0.014)), at=(-0.3, 0.27, 0.24))
    d('gilt', lambda q: [q.box(V(-0.47, -0.43, z), V(0.47, 0.43, z + 0.02)) for z in (0.045, 0.185)])
    d('gold', lambda q: tb(q, ((-0.42, -0.38, 0.22), (-0.42, -0.38, 0.72), (-0.38, -0.38, 0.8), (0.38, -0.38, 0.8), (0.42, -0.38, 0.72), (0.42, -0.38, 0.22)), 0.02) and [q.cyl(V(e, -0.38, 0.5), 0.012, 0.58, seg=7) for e in (-0.2, 0, 0.2)])
    txt(d, 'gold', 'MAAT 1', (0, -0.38, 0.125), -Y, 0.085)

    def maestro(d, k):
        tux(d)
        d('grey', lambda q: [bl(q, (e * 0.09, 0.03, 0.64), (0.05, 0.06, 0.07)) for e in (-1, 1)])
        hold(d, 'white', (0.24, -0.02, 0.62), (0.36, -0.1, 0.94), 0.007)
        d('gold', lambda q: q.cyl(V(-0.15, -0.21, 0.52), 0.05, 0.02, axis=V(0.2, -1, 0.5), seg=16) and tb(q, ((-0.13, -0.19, 0.48), (-0.07, -0.17, 0.36), (0.0, -0.1, 0.36)), 0.006))
        d('paper', lambda q: q.cyl(V(-0.152, -0.221, 0.525), 0.041, 0.012, axis=V(0.2, -1, 0.5), seg=16))
        d('red', lambda q: K.bar(q, V(-0.152, -0.229, 0.527), V(-0.125, -0.227, 0.55), 0.008) and K.bar(q, V(-0.152, -0.229, 0.527), V(-0.152, -0.222, 0.565), 0.008))
    man('conductor', 'tails', 'black', (x + 0.08, y - 0.03, ZF + 0.24 + GAP), -52, 0.86, 'grey', 'short', ((-0.12, -0.17, 0.5), (0.24, -0.02, 0.62)), maestro, host=p)
    p, d = stand('music_stand', 'black', -1.12, -2.55, (0.17, 0.15), 0.86, lambda q: stand_look(q, 0.62), 128, at=(0, 0.095, 0.83))
    sheet_music(d)

    # ----- the violins play table tennis, over a music stand
    p, d = stand('ping_pong_stand', 'black', -3.28, -3.02, (0.17, 0.3), 0.56, lambda q: (stand_look(q, 0.36, 0.0), q.box(V(-0.3, -0.03, 0.33), V(0.3, 0.02, 0.36), 0.004)), 90, at=(0, -0.0, 0.575))
    d('white', lambda q: q.box(V(-0.3, -0.03, 0.36), V(0.3, -0.018, 0.55)))
    d('green', lambda q: [q.box(V(-0.27 + 0.09 * i, -0.036, 0.37), V(-0.262 + 0.09 * i, -0.014, 0.54)) for i in range(7)] and [q.box(V(-0.29, -0.036, 0.4 + 0.05 * i), V(0.29, -0.014, 0.406 + 0.05 * i)) for i in range(3)], True)
    d('orange', lambda q: bl(q, (0.03, 0.42, 0.86), 0.035))
    for name, x, turn, coat, hair, style, arms, hand in (('violinist', -4.05, 90, 'plum', 'ginger', 'bun', ((-0.27, -0.2, 0.46), (0.17, -0.02, 0.36)), (-0.27, -0.2, 0.46)), ('violinist', -2.5, -90, 'tails', 'hair', 'short', ((-0.26, -0.16, 0.62), (0.2, 0.0, 0.42)), (-0.26, -0.16, 0.62))):
        def bat(d, k):
            if coat == 'tails':  # noqa: B023
                tux(d, 'red')
            else:
                d('plum', lambda q: q.lathe([(0.17, 0.06), (0.15, 0.16), (0.1, 0.34)], V(0, 0, 0), seg=16))
                d('gold', lambda q: K.torus(q, V(0, 0, 0.53), 0.05, 0.01, seg=14, ring=5))
            h = V(*hand)  # noqa: B023
            up = V(-0.5, -0.15, 0.85).normalized()
            z = V(0, -1, 0)
            z = (z - up * z.dot(up)).normalized()
            fiddle(d, K.frame(h + up * 0.44, (-up).cross(z), -up, z), 0.27)
        man(name, coat, 'black', (x, -3.02, ZF), turn, 0.82, hair, style, arms, bat, host=R.host_at(FLOOR, x, -3.02))

    # ----- the soprano has a frog in her throat, and the doctor has a look at it
    x, y = -3.35, -1.92
    p, d = stand('soprano', 'teal', x, y, (0.27, 0.27), 1.03, lambda q: q.lathe([(0.32, 0.0), (0.33, 0.03), (0.27, 0.16), (0.2, 0.3), (0.13, 0.44), (0.11, 0.5)], V(0, 0, 0), seg=26), 25, at=(0, 0.03, 1.035))
    d('gold', lambda q: [K.torus(q, V(0, 0, z), r, 0.013, seg=26, ring=5) for z, r in ((0.035, 0.33), (0.17, 0.268))] and [q.blob(V(0.3 * math.cos(a), 0.3 * math.sin(a), 0.1), (0.022,) * 3, seg=6, rings=4) for a in K.span(0, 2 * PI, 14)[:-1]])
    g = at_(V(x, y, ZF), 25)
    up = K.human(B, p, g @ at_((0, 0, 0.42), 0, 1.1), 'teal', None, 4, hair='ginger', style='bun', arms=((-0.24, -0.12, 0.2), (0.24, -0.12, 0.2)))
    hd = g.inverted() @ up
    d('black', lambda q: into(q, lambda s: bl(s, (0, -0.07, 0.36), (0.036, 0.022, 0.033)), hd))
    d('frog', lambda q: into(q, lambda s: bl(s, (0, -0.088, 0.353), (0.026, 0.018, 0.017)) and [bl(s, (e * 0.014, -0.096, 0.37), 0.01, 7, 5) for e in (-1, 1)], hd))
    d('black', lambda q: into(q, lambda s: [bl(s, (e * 0.014, -0.105, 0.371), 0.0045, 5, 4) for e in (-1, 1)], hd))
    d('gold', lambda q: into(q, lambda s: K.torus(s, V(0, 0, 0.47), 0.062, 0.011, seg=14, ring=5) and [s.cyl(V(0.062 * math.cos(a), 0.062 * math.sin(a), 0.495), 0.012, 0.05, r2=0.002, seg=5) for a in K.span(0, 2 * PI, 8)[:-1]], hd))
    d('white', lambda q: into(q, lambda s: [bl(s, (0.075 * math.sin(a), -0.075 * math.cos(a), 0.275), 0.013, 6, 4) for a in K.span(-1.3, 1.3, 8)], hd))
    x, y = -2.62, -2.14
    p, d = stand('doctors_crate', 'crate', x, y, (0.24, 0.22), 0.26, lambda q: q.box(V(-0.24, -0.22, 0), V(0.24, 0.22, 0.26), 0.012), 100, at=(0.0, 0.0, 0.26))
    d('wood', lambda q: [q.box(V(-0.25, -0.232, z), V(0.25, 0.232, z + 0.05)) for z in (0.01, 0.2)])
    txt(d, 'red', 'BREEKBAAR', (0, -0.222, 0.13), -Y, 0.068)

    def doctor(d, k):
        d('white', lambda q: q.lathe([(0.14, 0.14), (0.135, 0.25), (0.115, 0.36)], V(0, 0, 0), seg=16))
        d('steel', lambda q: q.cyl(V(0.0, -0.085, 0.71), 0.034, 0.012, axis=V(0, -1, 0.3), seg=14) and tb(q, ((-0.06, -0.07, 0.52), (-0.03, -0.12, 0.4), (0.03, -0.12, 0.4), (0.06, -0.07, 0.52)), 0.008))
        d('black', lambda q: K.torus(q, V(0, 0.0, 0.69), 0.084, 0.008, seg=16, ring=4))
        hold(d, 'dark', (-0.1, -0.24, 0.5), (-0.07, -0.36, 0.52), 0.02)
        d('lamp', lambda q: q.cyl(V(-0.067, -0.372, 0.522), 0.024, 0.02, axis=V(0.25, -1, 0.17), seg=10))
        hold(d, 'wood', (0.12, -0.24, 0.52), (0.05, -0.38, 0.53), 0.01)
    man('doctor', 'white', 'blue', (x, y, ZF + 0.26 + GAP), -72, 0.76, 'black', 'short', ((-0.1, -0.24, 0.5), (0.12, -0.24, 0.52)), doctor, host=p)

    # ----- the flute is in the bread, so she plays on a baguette
    def flute(d, k):
        d('orange', lambda q: q.lathe([(0.18, 0.05), (0.15, 0.18), (0.1, 0.34)], V(0, 0, 0), seg=16))
        d('crate', lambda q: tb(q, ((0.07, -0.13, 0.592), (-0.16, -0.15, 0.6), (-0.36, -0.13, 0.592)), [0.03, 0.04, 0.026], 4, 9))
        d('pale', lambda q: [K.bar(q, V(-0.02 - 0.075 * i, -0.17, 0.635), V(-0.05 - 0.075 * i, -0.13, 0.64), 0.012) for i in range(4)])
    man('flautist', 'orange', 'black', (-1.62, -2.2, ZF), 20, 0.8, 'blond', 'long', ((-0.24, -0.16, 0.57), (-0.09, -0.17, 0.565)), flute, host=R.host_at(FLOOR, -1.62, -2.2))

    # ----- the trombone just reaches her hat
    def slide(d, k):
        tux(d, 'black')
        a, b = V(-0.03, -0.1, 0.6), V(-0.07, -0.8, 0.9)
        u = (b - a).normalized()
        w = V(0.05, 0, 0)
        d('gold', lambda q: rope(q, [a, a.lerp(b, 0.5), b, b - w, a.lerp(b, 0.4) - w, a - w * 1.0 - u * 0.12], [0.012] * 6, 6))
        d('gold', lambda q: tb(q, (a - w - u * 0.12, a - w * 1.2 - u * 0.32 + Z * 0.06, a - w * 0.4 - u * 0.3 + Z * 0.14, a - w * 0.2 + Z * 0.13, a.lerp(b, 0.3) + Z * 0.13), [0.014, 0.016, 0.018, 0.022, 0.03], 4, 8))
        d('gold', lambda q: K.turned(q, [(0.03, 0), (0.045, 0.1), (0.07, 0.15), (0.12, 0.185)], a.lerp(b, 0.28) + Z * 0.13, u, 18))
        d('dark', lambda q: K.turned(q, [(0.1, 0), (0.02, -0.03)], a.lerp(b, 0.28) + Z * 0.13 + u * 0.187, u, 18))
        hat = b + V(0.02, 0, 0.03)                                             # her hat, with a feather
        d('yellow', lambda q: q.cyl(hat, 0.13, 0.018, axis=V(0.1, -0.2, 1), seg=20) and q.cyl(hat + Z * 0.045, 0.075, 0.08, axis=V(0.1, -0.2, 1), r2=0.06, seg=16))
        d('red', lambda q: tb(q, (hat + V(0.07, 0, 0.03), hat + V(0.1, 0.08, 0.14), hat + V(0.05, 0.16, 0.2)), [0.012, 0.028, 0.004]))
    man('trombonist', 'tails', 'black', (-1.62, -1.48, ZF), 0, 0.84, 'hair', 'short', ((-0.05, -0.24, 0.62), (0.03, -0.13, 0.62)), slide, host=R.host_at(FLOOR, -1.62, -1.48), mc=0)

    # ----- a real nightingale has built her nest in the tuba
    p, d, hd = sitter('tubaist', 'gilt', -0.4, -1.72, 8, 'tails', trousers='black', hair='black', arms=((-0.13, -0.2, 0.17), (0.14, -0.22, 0.1)), nod=-6)
    d('gold', lambda q: (K.turned(q, [(0.05, 0), (0.09, 0.05), (0.1, 0.2), (0.11, 0.32), (0.16, 0.42), (0.23, 0.47)], V(0.09, -0.24, 0.36), V(0.16, -0.05, 1), 22), K.torus(q, V(0.06, -0.24, 0.5), 0.13, 0.03, Y, 18, 7), K.torus(q, V(0.04, -0.27, 0.48), 0.085, 0.022, Y, 16, 6),
                          tb(q, ((0.04, -0.27, 0.58), (-0.03, -0.24, 0.66), (0.0, -0.13, 0.67)), [0.018, 0.014, 0.018]), [q.cyl(V(-0.02 + 0.05 * i, -0.33, 0.55), 0.016, 0.12, seg=8) for i in range(3)]))
    d('wood_b', lambda q: K.torus(q, V(0.165, -0.265, 0.83), 0.13, 0.045, V(0.16, -0.05, 1), 16, 6) and [K.bar(q, V(0.165 + 0.16 * math.cos(a), -0.265 + 0.16 * math.sin(a), 0.82), V(0.165 + 0.13 * math.cos(a + 0.8), -0.265 + 0.13 * math.sin(a + 0.8), 0.875), 0.01) for a in K.span(0, 2 * PI, 11)[:-1]])
    d('wood', lambda q: K.blend(q, [(V(0.17, -0.25, 0.92), (0.055, 0.08, 0.055)), (V(0.17, -0.32, 0.985), (0.04, 0.04, 0.04))], 0.02) and q.box(V(0.15, -0.17, 0.925), V(0.19, -0.09, 0.94), 0.004))
    d('pale', lambda q: bl(q, (0.17, -0.305, 0.915), (0.04, 0.04, 0.045)))
    d('beak', lambda q: [q.cyl(V(0.17, -0.375, 0.99 + e * 0.011), 0.011, 0.04, axis=V(0, -1, e * 0.35), r2=0.002, seg=5) for e in (-1, 1)])
    d('black', lambda q: [bl(q, (0.17 + e * 0.03, -0.345, 1.0), 0.007, 6, 4) for e in (-1, 1)])
    d('sky', lambda q: [bl(q, (0.165 + a, -0.265 + b, 0.875), (0.026, 0.026, 0.034), 8, 6) for a, b in ((-0.085, 0.02), (-0.07, -0.05), (0.09, 0.04))])

    # ----- the cellist is asleep already
    p, d, hd = sitter('cellist', 'gilt', 0.62, -2.05, -14, 'plum', trousers='plum', hair='grey', style='bun', arms=((-0.15, -0.24, 0.3), (0.17, -0.22, 0.16)), nod=24, lean=-8)
    u = V(0.05, 0.28, 1).normalized()
    n = V(0, -1, 0.28).normalized()
    fiddle(d, K.frame(V(-0.05, -0.36, 0.09), u.cross(n), u, n), 0.52, 'veneer_b', 0.5)
    d('steel', lambda q: K.bar(q, V(-0.055, -0.375, 0.1), V(-0.06, -0.41, 0.0), 0.014))
    bow(d, (0.17, -0.24, 0.17), (0.42, -0.4, 0.03))
    d('sky', lambda q: into(q, lambda s: s.cyl(V(0, 0.02, 0.45), 0.084, 0.07, axis=V(0, 0.2, 1), r2=0.05, seg=14) and tb(s, ((0, 0.03, 0.48), (0.05, 0.06, 0.54), (0.12, 0.05, 0.5), (0.15, 0.04, 0.42)), [0.05, 0.04, 0.024, 0.01]), hd))
    d('white', lambda q: into(q, lambda s: K.torus(s, V(0, 0.015, 0.425), 0.082, 0.02, V(0, 0.2, 1), 16, 6) and bl(s, (0.15, 0.04, 0.41), 0.026), hd))
    txt(d, 'paper', 'Zz', (0.2, -0.05, 0.93), -Y, 0.11, 0.014, 0.006, 1.1, 12)

    # ----- the triangle has one note, in bar 412
    x, y = 2.55, -2.95
    p, d = stand('armchair', 'green', x, y, (0.33, 0.3), 0.72, lambda q: (q.box(V(-0.3, -0.26, 0.05), V(0.3, 0.26, 0.24), 0.04), q.box(V(-0.3, 0.13, 0.2), V(0.3, 0.3, 0.72), 0.07), [q.box(V(e * 0.31 - 0.07, -0.27, 0.1), V(e * 0.31 + 0.07, 0.2, 0.42), 0.055) for e in (-1, 1)], q.box(V(-0.21, -0.27, 0.22), V(0.21, 0.13, 0.3), 0.035)), 14, at=(0.0, 0.215, 0.72))
    d('wood_b', lambda q: [q.cyl(V(a, b, 0.03), 0.03, 0.06, seg=8) for a in (-0.25, 0.25) for b in (-0.2, 0.22)])
    d('gold', lambda q: [bl(q, (a, 0.127, 0.5 + b), 0.012, 6, 4) for a in (-0.17, 0, 0.17) for b in (-0.05, 0.09)])
    d('white', lambda q: [q.box(V(e * 0.31 - 0.06, -0.2, 0.415), V(e * 0.31 + 0.06, 0.0, 0.43), 0.004) for e in (-1, 1)])
    g = at_(V(x, y, ZF), 14)
    q_, dq = on(p, 'triangle_player', 'navy', g @ V(0, -0.1, 0.3 + GAP), (0.17, 0.165), 0.52, lambda q: bl(q, (0, 0, 0.12), (0.11, 0.09, 0.12)), 14, at=(0, 0.0, 0.53))
    K.human(B, q_, g @ V_T(0, -0.1, 0.31), 'navy', trousers='black', hair='grey', arms=((-0.18, -0.23, 0.2), (0.18, -0.23, 0.2)), feet='red', nod=12)
    dq('paper', lambda q: K.sheet(q, [[V(-0.23 + 0.046 * i, -0.24 - 0.04 * abs(i - 5) / 5, 0.06 + 0.3 * v) for v in (0, 0.5, 1)] for i in range(11)], 0.006))
    dq('dark', lambda q: [q.box(V(e * 0.12 - 0.08, -0.283 + 0.016, 0.1 + 0.03 * i), V(e * 0.12 + 0.08, -0.276 + 0.016, 0.107 + 0.03 * i), 0, None) for e in (-1, 1) for i in range(5)], True)
    txt(dq, 'black', 'KRANT', (0, -0.262, 0.31), -Y, 0.055)
    dq('steel', lambda q: rope(q, [V(0.27, -0.12, 0.2), V(0.19, -0.18, 0.04), V(0.35, -0.12, 0.04), V(0.29, -0.115, 0.17)], [0.01] * 4, 6))
    p, d = stand('bar_counter', 'white', 3.42, -3.12, (0.24, 0.165), 0.72, lambda q: (q.box(V(-0.24, -0.02, 0.3), V(0.24, 0.03, 0.7), 0.012), [K.bar(q, V(e * 0.18, 0.0, 0.32), V(e * 0.22, 0.12 * f_, 0.0), 0.03) for e in (-1, 1) for f_ in (-1, 1)], q.box(V(-0.05, -0.03, 0.68), V(0.05, 0.05, 0.72), 0.006)), 10, at=(0, 0.01, 0.72))
    d('navy', lambda q: q.box(V(-0.215, -0.027, 0.325), V(0.215, -0.019, 0.675)))
    txt(d, 'yellow', 'MAAT', (0, -0.028, 0.595), -Y, 0.11)
    txt(d, 'white', '412', (0, -0.028, 0.43), -Y, 0.17, 0.01, 0.006)
    # ----- nobody on the chair of the double bass
    p, d = stand('empty_chair', 'gilt', 1.62, -1.95, (0.18, 0.18), 0.63, chair_look(), -20, at=(0, 0.134, 0.622))
    d('curtain_b', lambda q: q.box(V(-0.135, -0.13, 0.27), V(0.135, 0.12, 0.3), 0.012))
    d('paper', lambda q: q.box(V(-0.12, 0.108, 0.36), V(0.12, 0.119, 0.55)))
    txt(d, 'red', 'BAS', (0, 0.108, 0.49), -Y, 0.085)
    txt(d, 'red', '???', (0, 0.108, 0.4), -Y, 0.07)
    # ----- the prompter in his shell, with a card nobody can read from here
    x, y = 1.28, -3.42
    p, d = stand('prompters_box', 'gilt', x, y, (0.33, 0.22), 0.6, lambda q: K.sheet(q, [[V(0.33 * math.cos(t) * math.cos(a), -0.2 * math.sin(a) + 0.12, 0.6 * math.sin(t) * math.cos(a) ** 0.8) for a in (0.0, 0.4, 0.8, 1.15, 1.45)] for t in K.span(PI, 0.0, 18)], 0.03) and q.box(V(-0.33, -0.12, 0), V(0.33, 0.12, 0.03), 0.01), at=(0, 0.0, 0.592))
    d('gold', lambda q: [tb(q, [(0.34 * math.cos(t) * math.cos(a), -0.215 * math.sin(a) + 0.12, 0.615 * math.sin(t) * math.cos(a) ** 0.8) for a in (0.0, 0.4, 0.8, 1.15, 1.4)], [0.016, 0.015, 0.013, 0.01, 0.007], 2, 5) for t in K.span(0.12, PI - 0.12, 8)])
    p, d = stand('prompter', 'mouse', x, y + 0.46, (0.17, 0.165), 0.46, lambda q: into(q, MOUSE[0], Matrix.Scale(0.78, 4)), 180, at=(0, 0, 0.455))
    MOUSE[1](lambda m, fn, paint=False: d(m, lambda q: into(q, fn, Matrix.Scale(0.78, 4)), paint))
    d('paper', lambda q: q.box(V(-0.17, -0.16, 0.13), V(0.17, -0.145, 0.3), 0.004))
    txt(d, 'red', 'DO-RE-MI', (0, -0.16, 0.215), -Y, 0.06)

    # ----- timpani: one is a pan of pea soup
    for i, (x, y) in enumerate(((2.28, -1.02), (3.02, -0.86))):
        timpano(x, y, i)
    # ----- and the harp slices eggs
    x, y, t = 4.02, -1.55, -38
    p, d = stand('harp', 'gold', x, y, (0.42, 0.17), 1.72, lambda q: (tb(q, ((-0.4, 0, 0.14), (-0.42, 0, 0.7), (-0.4, 0, 1.3), (-0.36, 0, 1.52)), 0.035, 4, 10), tb(q, ((-0.37, 0, 1.54), (-0.2, 0, 1.68), (-0.02, 0, 1.52), (0.16, 0, 1.36), (0.33, 0, 1.44), (0.4, 0, 1.36)), [0.05, 0.05, 0.04, 0.04, 0.045, 0.03], 4, 10),
                                                                                             q.box(V(-0.46, -0.13, 0), V(0.42, 0.13, 0.1), 0.03), q.lathe([(0.07, 1.5), (0.09, 1.56), (0.05, 1.6), (0.06, 1.66), (0.02, 1.71)], V(-0.38, 0, 0), seg=14)), t, at=(-0.21, 0, 1.712))
    d('veneer', lambda q: K.bar(q, V(0.32, 0, 0.1), V(0.37, 0, 1.4), 0.17, 0.1) and K.bar(q, V(-0.3, 0, 0.13), V(0.34, 0, 0.13), 0.17, 0.07))
    d('string', lambda q: [K.bar(q, V(-0.3 + 0.055 * i, 0, 0.16), V(-0.3 + 0.055 * i, 0, 1.6 - 0.02 * i if i < 3 else 1.52 - 0.026 * i + 0.012 * max(0, i - 8)), 0.007) for i in range(12)])
    d('white', lambda q: [bl(q, (-0.03 + 0.055 * k, 0.09, 0.66), (0.02, 0.055, 0.075), 10, 7) for k in range(-1, 2)])
    d('yellow', lambda q: [q.cyl(V(-0.03 + 0.055 * k, 0.09, 0.66), 0.032, 0.043, axis=X, seg=10) for k in range(-1, 2)])

    def egg(d, k):
        d('white', lambda q: q.box(V(-0.1, -0.115, 0.14), V(0.1, -0.085, 0.46), 0.02).cyl(V(0, 0.01, 0.73), 0.07, 0.09, r2=0.08, seg=14).blob(V(0, 0.01, 0.79), (0.1, 0.1, 0.05), seg=12, rings=6))
        d('white', lambda q: bl(q, (-0.08, -0.36, 0.56), (0.05, 0.05, 0.066)))
        d('sky', lambda q: q.cyl(V(0.19, -0.14, 0.335), 0.12, 0.018, r2=0.13, seg=18))
        d('white', lambda q: [bl(q, (0.19 + 0.05 * math.cos(a), -0.14 + 0.05 * math.sin(a), 0.35), (0.042, 0.042, 0.01), 10, 5) for a in (0, 2.1, 4.2)])
        d('yellow', lambda q: [bl(q, (0.19 + 0.05 * math.cos(a), -0.14 + 0.05 * math.sin(a), 0.358), (0.02, 0.02, 0.01), 8, 5) for a in (0, 2.1, 4.2)])
    man('harpist', 'red', 'black', (3.72, -2.02, ZF), 142, 0.8, 'black', 'long', ((-0.08, -0.29, 0.54), (0.17, -0.1, 0.33)), egg, host=R.host_at(FLOOR, 3.72, -2.02))

    def soup(d, k):
        d('white', lambda q: q.box(V(-0.1, -0.115, 0.14), V(0.1, -0.085, 0.46), 0.02))
        hold(d, 'wood', (-0.13, -0.22, 0.5), (-0.17, -0.5, 0.62), 0.014)
        d('red', lambda q: q.cyl(V(-0.172, -0.52, 0.63), 0.045, 0.05, axis=V(-0.1, -0.7, 0.3), seg=10))
        hold(d, 'wood', (0.17, -0.18, 0.46), (0.36, -0.44, 0.42), 0.014)
        d('red', lambda q: bl(q, (0.365, -0.45, 0.42), 0.034))
    man('timpanist', 'navy', 'black', (2.62, -0.2, ZF), 0, 0.88, 'blond', 'short', ((-0.13, -0.22, 0.5), (0.17, -0.18, 0.46)), soup, host=R.host_at(FLOOR, 2.62, -0.2))


def timpano(x, y, i):
    zt = 0.6
    p, d = stand('timpani', 'copper', x, y, (0.31, 0.31), zt, lambda q: q.lathe([(0.05, 0.1), (0.17, 0.14), (0.27, 0.26), (0.31, 0.42), (0.315, zt - 0.02)], V(0, 0, 0), seg=24), 15 * i, at=(0.0, 0.0, zt) if i else (0.0, -0.365, 0.36), n=Z if i else (0, -1, 0))
    d('iron', lambda q: [K.bar(q, V(0.3 * math.cos(a), 0.3 * math.sin(a), 0.42), V(0.24 * math.cos(a), 0.24 * math.sin(a), 0.0), 0.03) for a in K.span(0.785, 2 * PI + 0.785, 4)[:-1]] and K.torus(q, V(0, 0, zt - 0.02), 0.325, 0.018, seg=28, ring=6))
    if i:
        d('pale', lambda q: q.cyl(V(0, 0, zt - 0.012), 0.31, 0.022, seg=26))
    else:
        d('iron', lambda q: q.cyl(V(0, -0.33, 0.36), 0.09, 0.07, axis=Y, seg=16))
        d('leaf', lambda q: q.cyl(V(0, 0, zt - 0.05), 0.305, 0.03, seg=26))
        d('orange', lambda q: [q.cyl(V(0.2 * math.cos(a), 0.2 * math.sin(a) * 0.8, zt - 0.03), 0.035, 0.02, axis=V(0.2, 0.1, 1), seg=10) for a in (0.4, 2.2, 3.7, 5.3)])
        d('green', lambda q: [bl(q, (0.13 * math.cos(a), 0.13 * math.sin(a), zt - 0.034), 0.02, 6, 4) for a in K.span(0, 6, 9)])
        d('steel', lambda q: tb(q, ((0.05, 0.05, zt - 0.03), (0.12, 0.13, zt + 0.12), (0.2, 0.22, zt + 0.32), (0.24, 0.24, zt + 0.33)), 0.013))
        d('white', lambda q: [tb(q, ((a, b, zt + 0.05), (a + 0.05, b, zt + 0.17), (a - 0.03, b, zt + 0.29), (a + 0.03, b, zt + 0.42)), [0.012, 0.026, 0.022, 0.004], 4, 7) for a, b in ((-0.12, 0.02), (0.03, -0.1))])
    return p, d


V_T = lambda x, y, z: Matrix.Translation((x, y, z))  # noqa: E731
MOUSE = R.critter('mouse', arms=((-0.17, -0.17, 0.27), (0.17, -0.17, 0.27)))


# ===================================================================== left: the empty stool in the spotlight =====================================================================
def left():
    x, y = -4.12, 0.62
    h = 1.12
    p, d = stand('piano_stool', 'black', x, y, (0.27, 0.36), h, lambda q: ([q.lathe([(0.03, 0.03), (0.045, 0.1), (0.03, 0.2), (0.05, h * 0.6), (0.06, h - 0.16)], V(a * 0.2, b * 0.29, 0), seg=10) for a in (-1, 1) for b in (-1, 1)] and
                                                                         q.box(V(-0.27, -0.37, h - 0.17), V(0.27, 0.37, h - 0.06), 0.02)), at=(0, 0, h - 0.004))
    d('curtain_b', lambda q: K.pillow(q, V(0, 0, h - 0.045), (0.54, 0.74, 0.12), n=8))
    d('gold', lambda q: [q.cyl(V(0, e * 0.39, h - 0.12), 0.06, 0.05, axis=Y, seg=14) for e in (-1, 1)])
    # a ladder up to it, because the piano is a bit on the large side
    lad = V_T(0, -0.6, 0)
    d('wood', lambda q: into(q, lambda s: [K.bar(s, V(e * 0.15, -0.2, 0.0), V(e * 0.15, 0.2, 1.0), 0.035, 0.05) for e in (-1, 1)] and [s.box(V(-0.15, -0.17 + 0.064 * k, 0.1 + 0.16 * k), V(0.15, -0.09 + 0.064 * k, 0.125 + 0.16 * k)) for k in range(6)], lad))

    # the page turner has everything ready
    def hook(d, k):
        d('white', lambda q: bl(q, (0, -0.058, 0.44), (0.052, 0.048, 0.105)))
        d('red', lambda q: q.box(V(-0.014, -0.112, 0.36), V(0.014, -0.098, 0.52), 0.003))
        a, b = V(-0.1, -0.16, 0.3), V(0.02, -1.55, 2.98)
        d('wood', lambda q: q.cyl((a + b) / 2, 0.016, (b - a).length, axis=b - a, seg=7))
        d('steel', lambda q: tb(q, (b, b + V(0, -0.08, 0.1), b + V(0, -0.17, 0.06), b + V(0, -0.15, -0.03)), 0.012))
        d('black', lambda q: [K.torus(q, V(e * 0.033, -0.079, 0.632), 0.024, 0.005, Y, 12, 4) for e in (-1, 1)])
    man('page_turner', 'blue', 'dark', (-4.15, -0.98, ZF), 118, 0.8, 'hair', 'short', ((-0.03, -0.24, 0.45), (-0.07, -0.21, 0.38)), hook, host=R.host_at(FLOOR, -4.15, -0.98))
    # the spotlight, on the truss, and its light on nobody
    for x, to, lit in ((-3.92, V(-4.12, 0.6, ZF + 1.15), True), (0.4, V(0.2, -2.4, ZF), False), (3.7, V(3.4, -2.2, ZF), False)):
        o = V(x, CUR - 0.62, ZTR + 0.42)
        u = (to - o).normalized()
        f = Fine()
        f.px.box(o + V(-0.17, -0.2, 0.0), o + V(0.17, 0.2, 0.36), 0)
        f.look(lambda q: K.turned(q, [(0.13, -0.17), (0.15, -0.14), (0.15, 0.1), (0.19, 0.24), (0.19, 0.28)], o + Z * 0.18, u, 20))  # noqa: B023
        f.look(lambda q: (q.box(o + V(-0.21, -0.03, 0.12), o + V(-0.17, 0.03, 0.4), 0.005), q.box(o + V(0.17, -0.03, 0.12), o + V(0.21, 0.03, 0.4), 0.005), q.box(o + V(-0.21, -0.05, 0.38), o + V(0.21, 0.05, 0.42), 0.006), q.box(o + V(-0.05, 0.0, 0.36), o + V(0.05, 0.62, 0.42), 0.01)))  # noqa: B023
        p = part('spotlight', 'black', f)
        deco(p, 'lamp' if lit else 'glass', Shape().cyl(o + Z * 0.18 + u * 0.285, 0.165, 0.02, axis=u, seg=20))
        q = Shape()
        for a in range(4):                       # its barn doors
            s = u.cross(X if a % 2 else X.cross(u)).normalized() * (1 if a < 2 else -1)
            t = u.cross(s).normalized()
            c = o + Z * 0.18 + u * 0.28 + s * 0.19
            q.prism([c - t * 0.12, c + t * 0.12, c + t * 0.16 + u * 0.17 + s * 0.09, c - t * 0.16 + u * 0.17 + s * 0.09], s * 0.012)
        deco(p, 'black', q)
        scr(p, o + Z * 0.42, Z, True)
        if lit:
            a, b = o + Z * 0.18 + u * 0.3, to + u * 0.05
            decal(deco(p, 'beamlight', K.turned(Shape(), [(0.16, 0), (0.62, (b - a).length)], a, b - a, 28)))


# ===================================================================== right: the box =====================================================================
def loge():
    x0, x1, y0, y1 = LX0, GX1 - 0.05, LY0, LY1
    e = 0.004
    zt = ZL - GAP
    um = (x1 - x0) / 2
    # ----- the tower is the cloakroom: GARDEROBE, behind an arch
    front = arch_wall('loge_front', V(x0, y0, 0), X, x1 - x0, 0.2, (0.3, x1 - x0 - 0.3, FZ + 0.92, 0.3), ((0.15, FZ + 1.75, 0), (x1 - x0 - 0.15, FZ + 1.75, 0.1)), 'loge', ZF, zt)
    side = part('loge_side', 'loge', bx(x1 - 0.2, x1, y0 + 0.206, y1, ZF, zt, 0.35), bev=0.01)
    left_ = part('loge_side', 'loge', bx(x0, x0 + 0.2, y0 + 0.206, y1, ZF, zt, 0.35), bev=0.01)
    decal(deco(front, 'gold', K.letters(Shape(), 'GARDEROBE', facing(V((x0 + x1) / 2, y0 - 0.002, FZ + 1.72), -Y), 0.115, 0.012, 0.004, 1.08)))
    q, r = Shape(), Shape()
    for z in (ZF + 0.1, FZ + 1.55, zt - 0.12):
        if z > FZ + 1:
            q.box(V(x0 - 0.02, y0 - 0.025, z), V(x1 + 0.02, y0 + 0.0, z + 0.05), 0.008)
    deco(front, 'gilt', q)
    for p, xo, s in ((side, x1, 1), (left_, x0, -1)):
        q, r = Shape(), Shape()
        for z in (ZF + 0.1, FZ + 1.55, zt - 0.12):
            q.box(V(min(xo, xo + s * 0.025), y0 + 0.21, z), V(max(xo, xo + s * 0.025), y1, z + 0.05), 0.008)
        for z0, z1 in ((ZF + 0.28, FZ + 1.4),):    # a panel with a lyre
            for a, b, c, d in ((y0 + 0.36, y1 - 0.15, z0, z0 + 0.04), (y0 + 0.36, y1 - 0.15, z1 - 0.04, z1), (y0 + 0.36, y0 + 0.4, z0, z1), (y1 - 0.19, y1 - 0.15, z0, z1)):
                q.box(V(min(xo, xo + s * 0.02), a, c), V(max(xo, xo + s * 0.02), b, d), 0.005)
        c = V(xo + s * 0.018, (y0 + y1) / 2 + 0.1, FZ + 0.72)
        for k in (-1, 1):
            tb(r, [c + V(0, k * a, b) for a, b in ((0.03, -0.24), (0.17, -0.14), (0.15, 0.06), (0.1, 0.16), (0.19, 0.3))], [0.022, 0.03, 0.026, 0.02, 0.014], 4, 6)
        r.box(c + V(-0.015, -0.17, 0.19), c + V(0.015, 0.17, 0.22), 0.004).box(c + V(-0.02, -0.1, -0.3), c + V(0.02, 0.1, -0.24), 0.006)
        for k in range(-2, 3):
            r.box(c + V(-0.01, k * 0.035 - 0.004, -0.22), c + V(0.01, k * 0.035 + 0.004, 0.2))
        deco(p, 'gilt', q)
        deco(p, 'gold', r)
        scr(p, V(xo, y0 + 0.42, FZ + 1.75), X * s, True)
        scr(p, V(xo, y1 - 0.25, FZ + 1.75), X * s, False, 0.1)
    # inside: coats, umbrellas, and the attendant with a ticket too few
    zc = ZF
    p, d = stand('coat_rack', 'wood_b', (x0 + x1) / 2, y1 - 0.32, (0.38, 0.17), 1.42, lambda q: (q.box(V(-0.38, -0.03, 1.36), V(0.38, 0.03, 1.42), 0.008), [q.box(V(s * 0.38 - 0.03, -0.15, 0), V(s * 0.38 + 0.03, 0.15, 0.04), 0.006).box(V(s * 0.38 - 0.02, -0.02, 0), V(s * 0.38 + 0.02, 0.02, 1.38)) for s in (-1, 1)]), at=(0, 0, 1.42))
    for i, m in enumerate(('red', 'navy', 'yellow', 'green', 'plum')):
        xx = -0.28 + 0.14 * i
        d(m, lambda q: K.blend(q, [(V(xx, -0.02, 1.05), (0.06, 0.13, 0.12)), (V(xx, 0.0, 0.8), (0.06, 0.14, 0.24))], 0.05))  # noqa: B023
    d('paper', lambda q: [q.box(V(-0.31 + 0.14 * i, -0.17, 1.0), V(-0.25 + 0.14 * i, -0.155, 1.08)) for i in range(5)])
    txt(d, 'red', '3 4 5 6 8', (0, -0.17, 1.04), -Y, 0.052, 0.006, 0.002, 1.62)

    def ticket(d, k):
        d('gold', lambda q: [bl(q, (0, -0.1, z), 0.012, 6, 4) for z in (0.32, 0.38, 0.44, 0.5)])
        d('red', lambda q: q.cyl(V(0, 0.0, 0.725), 0.075, 0.06, seg=16))
        d('paper', lambda q: q.box(V(-0.21, -0.2, 0.5), V(-0.07, -0.19, 0.64), 0.003))
        txt(d, 'red', '7', (-0.14, -0.2, 0.57), -Y, 0.1)
        d('sky', lambda q: K.sheet(q, [[V(0.17 + 0.05 * i, -0.09, 0.42 - 0.03 * abs(i - 1) - 0.14 * j) for j in range(4)] for i in range(3)], 0.03))
    man('cloakroom_lady', 'curtain_b', 'black', ((x0 + x1) / 2, y0 + 0.48, ZF), 0, 0.84, 'blond', 'bun', ((-0.15, -0.18, 0.49), (0.21, -0.09, 0.42)), ticket, host=R.host_at(FLOOR, 4.0, y0 + 0.48))
    # ----- the box itself: LOGE 7
    fx0, fy0 = x0 - 0.13, y0 - 0.13
    floor = part('loge_floor', 'loge', bx(fx0, x1, fy0, y1, ZL, ZL + 0.16, 0.35), bev=0.02)
    deco(floor, 'loge_b', Shape().box(V(fx0 + 0.12, fy0 + 0.12, ZL + 0.155), V(x1 - 0.12, y1 - 0.1, ZL + 0.17)))
    q = Shape()
    for a, b, c, d in ((fx0 - 0.02, x1 + 0.02, fy0 - 0.02, fy0 + 0.01), (fx0 - 0.02, fx0 + 0.01, fy0, y1), (x1 - 0.01, x1 + 0.02, fy0, y1)):
        q.box(V(a, c, ZL + 0.05), V(b, d, ZL + 0.11), 0.01)
    deco(floor, 'gilt', q)
    zf = ZL + 0.17
    prof = [(0.0, 0.0), (-0.07, 0.05), (-0.1, 0.15), (-0.08, 0.27), (-0.01, 0.38), (0.01, 0.44), (0.12, 0.44), (0.12, 0.0)]

    def rail(name, a, b, n, screws):
        d = (b - a).normalized()
        ln = (b - a).length
        f = Fine()
        fr = K.frame(a, d, Z, -n)
        f.px.box(V(0, 0.0, 0.0), V(ln, 0.44, 0.12), 0, fr)
        f.look(lambda q: K.slab_into(q.bm, [[a + d * u + Z * h - n * w for w, h in prof[:6]] for u in K.span(0, ln, max(2, round(ln / 0.2)))], [[a + d * u + Z * h - n * 0.12 for w, h in prof[:6]] for u in K.span(0, ln, max(2, round(ln / 0.2)))]))
        p = part(name, 'loge', f)
        deco(p, 'curtain_b', Shape().box(V(-0.0, 0.42, -0.03), V(ln, 0.5, 0.14), 0.025, fr))
        w_ = Shape()
        k_ = max(3, round(ln / 0.3))
        for k in range(k_):
            c = a + d * (ln * (k + 0.5) / k_) + n * 0.09 + Z * 0.31
            tb(w_, [c + d * u + Z * v + n * (0.02 if abs(u) < 0.05 else 0.0) for u, v in ((-ln / k_ / 2, 0.06), (-0.07, 0.0), (0.0, -0.02), (0.07, 0.0), (ln / k_ / 2, 0.06))], [0.012, 0.022, 0.028, 0.022, 0.012], 2, 6)
        deco(p, 'gold', w_)
        for u, mc in screws:
            scr(p, a + d * u + n * 0.1 + Z * 0.14, n, not mc, mc)
            deco(p, 'loge', Shape().cyl(a + d * u + n * 0.05 + Z * 0.14, 0.135, 0.1, axis=n, seg=18))
        return p
    z = Z * (zf + GAP)
    fr_ = rail('loge_rail', V(fx0, fy0, 0) + z, V(x1, fy0, 0) + z, -Y, ((0.16, 0), (x1 - fx0 - 0.16, 0.1)))
    decal(deco(fr_, 'curtain_b', K.letters(Shape(), 'LOGE 7', facing(V((fx0 + x1) / 2, fy0 - 0.104, zf + 0.145), -Y), 0.13, 0.02, 0.005, 1.02)))
    rail('loge_rail', V(fx0, y1, 0) + z, V(fx0, fy0 + 0.126, 0) + z, -X, ((0.5, 0),))
    rail('loge_rail', V(x1, fy0 + 0.126, 0) + z, V(x1, y1, 0) + z, X, ((1.2, 0),))
    # curtains at the back, two gilt posts, and a canopy with a crown
    zr = 5.98
    f = Fine()
    f.px.box(V(x0 + 0.02, y1 - 0.17, zf + GAP), V(x1 - 0.02, y1 - 0.0, zr - GAP), 0)
    s = drape(x0 + 0.02, x1 - 0.02, zf + GAP, zr - GAP, y1 - 0.08, 0.1, 0.06, 0.24, 5)
    me = bpy.data.meshes.new('tmp')
    s.bm.to_mesh(me)
    s.bm.free()
    f.bm.from_mesh(me)
    p = part('loge_curtain', 'loge_b', f)
    for s in (-1, 1):
        x = x1 - 0.13 if s > 0 else x0 + 0.13
        deco(p, 'gold', Shape().cyl(V(x, y1 - 0.2, zf + 0.75), 0.05, 0.05, axis=X, seg=10))
    scr(p, V((x0 + x1) / 2, y1 - 0.17, 5.72), -Y, True)
    deco(p, 'gold', Shape().cyl(V((x0 + x1) / 2, y1 - 0.12, 5.72), 0.14, 0.1, axis=Y, seg=18))
    f = Fine()
    f.px.box(V(fx0, fy0 + 0.05, zr), V(x1, y1, zr + 0.2), 0)
    f.look(lambda q: q.box(V(fx0, fy0 + 0.05, zr), V(x1, y1, zr + 0.14), 0.02).box(V(fx0 + 0.1, fy0 + 0.15, zr + 0.1), V(x1 - 0.1, y1 - 0.05, zr + 0.2), 0.03))
    p = part('loge_roof', 'loge', f)
    h = zr - GAP - zf - GAP
    q = Shape()
    for x in (fx0 + 0.1, x1 - 0.1):
        q.lathe([(0.075, 0), (0.075, 0.05), (0.045, 0.09), (0.05, 0.5), (0.07, 0.55), (0.045, 0.6), (0.04, h - 0.18), (0.07, h - 0.1), (0.09, h)], V(x, fy0 + 0.23, zf + GAP), seg=12)
    deco(p, 'gold', q)
    P = []
    pts = [V(fx0 - 0.02, y1, 0), V(fx0 - 0.02, fy0 + 0.03, 0), V(x1 + 0.02, fy0 + 0.03, 0), V(x1 + 0.02, y1, 0)]
    v, t = Shape(), Shape()
    for a, b in zip(pts, pts[1:]):
        n_ = round((b - a).length / 0.22)
        g_ = []
        for i in range(n_ * 5 + 1):
            u = i / (n_ * 5)
            c = a.lerp(b, u)
            dz = 0.2 + 0.09 * abs(math.sin(PI * u * n_))
            g_.append([c + Z * (zr + 0.13), c + Z * (zr + 0.13 - dz * 0.5), c + Z * (zr + 0.13 - dz)])
        K.sheet(v, g_, 0.025)
        rope(t, [r_[-1] for r_ in g_], [0.014] * len(g_), 5)
    deco(p, 'curtain_b', v)
    deco(p, 'fringe', t)
    deco(p, 'gilt', Shape().box(V(fx0 - 0.03, fy0 + 0.02, zr + 0.12), V(x1 + 0.03, y1, zr + 0.155), 0.01))
    for x, mc in ((fx0 + 0.3, 0), (x1 - 0.3, 0.1)):
        scr(p, V(x, y1 - 0.4, zr + 0.2), Z, not mc, mc)
    p, d = on(p, 'crown', 'gold', V((fx0 + x1) / 2, fy0 + 0.55, zr + 0.2 + GAP), (0.24, 0.24), 0.46, lambda q: (q.cyl(V(0, 0, 0.05), 0.24, 0.1, seg=24, bev=0.012), [tb(q, ((0.23 * math.cos(a), 0.23 * math.sin(a), 0.08), (0.25 * math.cos(a), 0.25 * math.sin(a), 0.26), (0.1 * math.cos(a), 0.1 * math.sin(a), 0.37), (0, 0, 0.35)), 0.026, 4, 7) for a in K.span(0.39, 2 * PI + 0.39, 8)[:-1]],
                                                                                                                  bl(q, (0, 0, 0.4), 0.062, 12, 8)), at=(0, 0, 0.455))
    d('curtain_b', lambda q: bl(q, (0, 0, 0.12), (0.2, 0.2, 0.2), 16, 8))
    d('red', lambda q: [bl(q, (0.243 * math.cos(a), 0.243 * math.sin(a), 0.055), (0.025,) * 3, 7, 5) for a in K.span(0, 2 * PI, 8)[:-1]])
    # ----- two critics, and somebody who only came to sleep
    zs = zf + GAP
    p, d, hd = sitter('critic', 'gilt', 3.74, 1.3, -14, 'tails', z=zs, host=floor, trousers='tails', hair='grey', arms=((-0.12, -0.24, 0.2), (0.13, -0.22, 0.14)), h=0.83)
    d('paper', lambda q: q.box(V(-0.12, -0.3, 0.42), V(0.1, -0.12, 0.44), 0.003, None))
    d('white', lambda q: q.box(V(-0.17, -0.315, 0.44), V(0.17, -0.3, 0.68), 0.004))
    txt(d, 'red', 'SAAI!', (0, -0.315, 0.56), -Y, 0.115, 0.008, 0.005)
    d('black', lambda q: into(q, lambda s: K.torus(s, V(-0.03, -0.082, 0.41), 0.025, 0.006, Y, 12, 4), hd))
    p, d, hd = sitter('critic', 'gilt', 4.34, 1.3, 14, 'plum', z=zs, host=floor, trousers='plum', hair='black', style='long', arms=((-0.05, -0.19, 0.4), (0.05, -0.19, 0.4)), h=0.83)
    d('gold', lambda q: into(q, lambda s: [s.cyl(V(e * 0.032, -0.13, 0.41), 0.028, 0.1, axis=Y, r2=0.02, seg=12) for e in (-1, 1)], hd))
    d('black', lambda q: into(q, lambda s: [s.cyl(V(e * 0.032, -0.182, 0.41), 0.023, 0.008, axis=Y, seg=12) for e in (-1, 1)], hd))
    d('red', lambda q: into(q, lambda s: bl(s, (0.07, 0.0, 0.48), (0.045, 0.04, 0.03)), hd))
    p, d, hd = sitter('sleeper', 'loge_b', 4.02, 1.94, 0, 'green', z=zs, host=floor, trousers='wood_b', hair='grey', arms=((-0.06, -0.15, 0.14), (0.06, -0.15, 0.14)), nod=-28, lean=8)
    d('black', lambda q: into(q, lambda s: bl(s, (0, -0.078, 0.352), (0.02, 0.012, 0.024)), hd))
    txt(d, 'gold', 'ZZZ', (0.18, 0.0, 0.94), -Y, 0.12, 0.014, 0.006, 1.1, 14)
    return front


# ===================================================================== behind the curtain =====================================================================
def backstage():
    H = lambda x, y=3.4: R.host_at(FLOOR, x, y)  # noqa: E731
    # ----- the dressing room; he left by the window, on three knotted sheets
    x0, x1, y0, y1 = -4.2, -2.45, 2.96, 3.72
    zt = FZ + 1.52
    f = Fine()
    wa, wb, wc, wd = -4.0, -3.46, FZ + 0.62, FZ + 1.22                      # the window (as you see it from the back: on the right)
    for a, b, c, d in ((x0, wa, ZF, zt), (wb, x1, ZF, zt), (wa, wb, ZF, wc), (wa, wb, wd, zt)):
        bx(a, b, y1 - 0.17, y1, c, d, 0.3, f)
    wall = part('dressing_room', 'loge', f)
    q = Shape()
    for a, b, c, d in ((x0, x1, ZF, ZF + 0.12), (wa - 0.06, wa, wc - 0.04, wd + 0.06), (wb, wb + 0.06, wc - 0.04, wd + 0.06), (wa - 0.09, wb + 0.09, wc - 0.05, wc), (wa - 0.06, wb + 0.06, wd, wd + 0.06)):
        q.box(V(a, y1 - 0.01, c), V(b, y1 + 0.03, d), 0.006)
    da, db = -3.27, -2.69
    for a, b, c, d in ((da - 0.07, da, ZF, FZ + 1.2), (db, db + 0.07, ZF, FZ + 1.2), (da - 0.07, db + 0.07, FZ + 1.2, FZ + 1.27)):
        q.box(V(a, y1 - 0.01, c), V(b, y1 + 0.035, d), 0.006)
    deco(wall, 'wood_b', q)
    deco(wall, 'curtain_b', Shape().box(V(da, y1 - 0.01, ZF), V(db, y1 + 0.016, FZ + 1.2)))
    q = Shape()
    for c, d in ((FZ + 0.12, FZ + 0.42), (FZ + 0.5, FZ + 0.68)):
        for a, b, c_, d_ in ((da + 0.08, db - 0.08, c, c + 0.02), (da + 0.08, db - 0.08, d - 0.02, d), (da + 0.08, da + 0.1, c, d), (db - 0.1, db - 0.08, c, d)):
            q.box(V(a, y1 + 0.01, c_), V(b, y1 + 0.024, d_))
    star = [((0.13 if k % 2 == 0 else 0.055) * math.sin(PI * k / 5), (0.13 if k % 2 == 0 else 0.055) * math.cos(PI * k / 5)) for k in range(10)]
    q.prism([V((da + db) / 2 + a, y1 + 0.014, FZ + 0.84 + b) for a, b in star], Y * 0.02)
    q.blob(V(da + 0.07, y1 + 0.045, FZ + 0.6), (0.03, 0.03, 0.03), seg=8, rings=6)
    deco(wall, 'gold', q)
    decal(deco(wall, 'gold', K.letters(Shape(), 'PIANIST', facing(V((da + db) / 2, y1 + 0.014, FZ + 1.07), Y), 0.095, 0.012, 0.004, 1.05)))
    s = Shape()                                  # the sheets, tied to the bed and out of the window
    xs = (wa + wb) / 2 + 0.05
    P = [V(xs, y1 - 0.1, wc + 0.04), V(xs, y1 + 0.03, wc + 0.035), V(xs + 0.01, y1 + 0.07, wc - 0.08), V(xs - 0.01, y1 + 0.065, FZ + 0.32), V(xs + 0.02, y1 + 0.07, FZ + 0.12), V(xs + 0.05, y1 + 0.12, ZF + 0.02)]
    for m, a, b in (('white', 0, 2), ('pink', 2, 3), ('sky', 3, 5)):
        PP, rr = K.flowing(P[a:b + 1], 0.045, 4)
        deco(wall, m, rope(Shape(), PP, [r_ * (0.75 + 0.25 * math.sin(i * 1.3)) for i, r_ in enumerate(rr)], 7))
    s.blob(P[2], (0.062, 0.05, 0.05), seg=8, rings=6).blob(P[3], (0.062, 0.05, 0.05), seg=8, rings=6)
    deco(wall, 'white', s)
    for x, z, mc in ((x0 + 0.11, FZ + 1.33, 0), (x1 - 0.13, FZ + 1.33, 0.0), (x1 - 0.13, FZ + 0.3, 0.2)):
        scr(wall, V(x, y1, z), Y, not mc, mc)
    for x, s in ((x0, -1), (x1 - 0.17, 1)):
        p = part('dressing_side', 'loge', bx(x, x + 0.17, y0, y1 - 0.176, ZF, zt, 0.3), bev=0.008)
        xo = x if s < 0 else x + 0.17
        deco(p, 'wood_b', Shape().box(V(min(xo, xo + s * 0.03), y0, ZF), V(max(xo, xo + s * 0.03), y1, ZF + 0.12), 0.006))
        if s > 0:                                # a poster for tonight
            deco(p, 'paper', Shape().box(V(xo, y0 + 0.06, FZ + 0.42), V(xo + 0.012, y1 - 0.12, FZ + 1.3)))
            for t, z, h, m in (('VANAVOND', FZ + 1.2, 0.07, 'black'), ('7 UUR', FZ + 0.52, 0.11, 'red')):
                decal(deco(p, m, K.letters(Shape(), t, facing(V(xo + 0.013, (y0 + y1) / 2 - 0.03, z), X), h, 0.006, 0.003, 1.02)))
            q = Shape()
            c = V(xo + 0.013, (y0 + y1) / 2 - 0.03, FZ + 0.86)
            q.prism([c + V(0, a, b) for a, b in ((-0.2, -0.06), (0.2, -0.06), (0.22, 0.0), (0.05, 0.05), (-0.06, 0.06), (-0.2, 0.06))], X * 0.008).prism([c + V(0, a, b) for a, b in ((-0.18, 0.07), (0.17, 0.05), (0.05, 0.2), (-0.12, 0.23))], X * 0.008)
            for a in (-0.16, 0.13):
                q.box(c + V(0, a, -0.2), c + V(0.008, a + 0.025, -0.05))
            decal(deco(p, 'black', q))
        scr(p, V(xo, (y0 + y1) / 2 - 0.05, FZ + 0.3), X * s, True)
        anchor(p, V(x + 0.085, (y0 + y1) / 2 - 0.1, zt), Z)
    f = Fine()
    f.px.box(V(x0 - 0.1, y0 - 0.02, zt + GAP), V(x1 + 0.1, y1 + 0.16, zt + 0.16), 0)
    f.look(lambda q: q.box(V(x0 - 0.1, y0 - 0.02, zt + GAP), V(x1 + 0.1, y1 + 0.16, zt + 0.16), 0.02))
    roof = part('dressing_roof', 'fascia', f)
    q = Shape()
    for k in range(7):
        q.blob(V(x0 + 0.1 + (x1 - x0 - 0.2) * k / 6, y1 + 0.17, zt + 0.085), (0.045, 0.045, 0.045), seg=9, rings=6)
    deco(roof, 'lamp', q)
    for x, mc in ((x0 + 0.35, 0), (x1 - 0.35, 0)):
        scr(roof, V(x, 3.3, zt + 0.16), Z, not mc, mc)
    hb = V(-3.35, 3.3, zt + 0.16)                # hat boxes on the roof
    deco(roof, 'pink', Shape().cyl(hb + V(0, 0, 0.09), 0.19, 0.18, seg=20, bev=0.01).cyl(hb + V(0.02, 0.01, 0.3), 0.15, 0.16, seg=18, bev=0.01))
    deco(roof, 'red', Shape().cyl(hb + V(0, 0, 0.17), 0.2, 0.045, seg=20).cyl(hb + V(0.02, 0.01, 0.38), 0.16, 0.05, seg=18))
    p, d = on(H(-3.75, 3.3), 'dressing_table', 'wood', V(-3.62, 3.2, ZF), (0.26, 0.18), 1.2, lambda q: (q.box(V(-0.26, -0.18, 0.5), V(0.26, 0.18, 0.56), 0.01), [q.box(V(a - 0.02, b - 0.02, 0), V(a + 0.02, b + 0.02, 0.5)) for a in (-0.23, 0.23) for b in (-0.15, 0.15)], q.box(V(-0.25, 0.1, 0.56), V(0.25, 0.17, 1.2), 0.012)), 180, at=(0, 0.1, 1.2))
    d('glass', lambda q: q.box(V(-0.17, 0.09, 0.64), V(0.17, 0.1, 1.12)))
    d('lamp', lambda q: [bl(q, (a, 0.09, b), 0.03, 8, 6) for a in (-0.21, 0.21) for b in (0.66, 0.8, 0.94, 1.08)] and [bl(q, (a, 0.09, 1.16), 0.03, 8, 6) for a in (-0.1, 0.1)])
    d('red', lambda q: q.lathe([(0.03, 0), (0.05, 0.05), (0.025, 0.13), (0.035, 0.16)], V(0.13, -0.03, 0.56), seg=12))
    d('leaf', lambda q: [bl(q, (0.13 + a, -0.03 + b, 0.79), (0.035, 0.035, 0.05), 7, 5) for a, b in ((-0.04, 0), (0.04, 0.02), (0, -0.04))])
    d('paper', lambda q: q.box(V(-0.2, -0.12, 0.56), V(-0.03, 0.02, 0.57)))
    # ----- the manager knocks: seven minutes!
    x, y = -2.05, 3.42

    def manager(d, k):
        d('white', lambda q: bl(q, (0, -0.058, 0.44), (0.052, 0.048, 0.105)))
        d('yellow', lambda q: q.box(V(-0.014, -0.112, 0.36), V(0.014, -0.098, 0.52), 0.003))
        d('black', lambda q: K.torus(q, V(0, 0.0, 0.66), 0.09, 0.009, Y, 14, 5, 0, 180) and [bl(q, (e * 0.09, 0, 0.62), (0.02, 0.032, 0.035), 8, 6) for e in (-1, 1)] and tb(q, ((-0.09, -0.02, 0.6), (-0.08, -0.08, 0.57), (-0.03, -0.1, 0.575)), 0.007))
        d('paper', lambda q: q.box(V(0.05, -0.28, 0.24), V(0.42, -0.262, 0.52), 0.004))
        txt(d, 'red', 'NOG 7', (0.235, -0.28, 0.43), -Y, 0.085, 0.007, 0.003)
        txt(d, 'red', 'MIN!', (0.235, -0.28, 0.32), -Y, 0.085, 0.007, 0.003)
    man('manager', 'red', 'navy', (x, y, ZF), 176, 0.86, 'black', 'short', ((-0.2, -0.16, 0.68), (0.22, -0.23, 0.38)), manager, host=H(x, y))
    # ----- the pantomime horse has a tea break
    x, y = -1.12, 3.4
    p, d = stand('panto_horse', 'dog', x, y, (0.46, 0.17), 0.72, lambda q: K.blend(q, [(V(-0.3, 0, 0.45), (0.17, 0.14, 0.15)), (V(0.02, 0, 0.44), (0.18, 0.12, 0.13)), (V(0.3, 0, 0.46), (0.17, 0.14, 0.15))], 0.06), 180, at=(0.02, 0, 0.575))
    d('denim', lambda q: [q.tube([V(-0.3, e * 0.06, 0.4), V(-0.3 + 0.03 * e, e * 0.06, 0.0)], [0.07, 0.055], seg=9) for e in (-1, 1)])
    d('plum', lambda q: [q.tube([V(0.3, e * 0.06, 0.4), V(0.3 + 0.05 * e, e * 0.06, 0.0)], [0.07, 0.055], seg=9) for e in (-1, 1)])
    d('black', lambda q: [bl(q, (a + b * e - 0.035, e * 0.06, 0.025), (0.08, 0.05, 0.03), 8, 5) for a, b in ((-0.3, 0.03), (0.3, 0.05)) for e in (-1, 1)])
    d('wood_b', lambda q: [bl(q, (a, -0.12, b), (0.05, 0.03, 0.045), 9, 6) for a, b in ((-0.1, 0.5), (0.12, 0.46), (0.33, 0.52))] and tb(q, ((0.45, 0, 0.5), (0.55, 0, 0.42), (0.56, 0, 0.22)), [0.03, 0.05, 0.015], 4, 7))
    d('skin', lambda q: bl(q, (-0.36, -0.02, 0.69), (0.078, 0.08, 0.088), 14, 9) and [q.tube([V(-0.4, -0.1, 0.5), V(-0.5, -0.19, 0.52)], [0.03, 0.028], seg=7)])
    d('blond', lambda q: bl(q, (-0.35, 0.0, 0.725), (0.085, 0.078, 0.07), 12, 7))
    d('black', lambda q: [bl(q, (-0.36 + e * 0.03, -0.094, 0.705), (0.009, 0.008, 0.012), 6, 4) for e in (-1, 1)])
    d('white', lambda q: q.cyl(V(-0.5, -0.215, 0.545), 0.036, 0.06, r2=0.042, seg=12))
    p, d = stand('horse_head', 'dog', -0.42, 3.36, (0.18, 0.2), 0.62, lambda q: K.blend(q, [(V(0, 0.08, 0.3), (0.1, 0.12, 0.13)), (V(0, -0.02, 0.45), (0.09, 0.11, 0.1)), (V(0, -0.17, 0.35), (0.075, 0.1, 0.07))], 0.05) and [q.cyl(V(e * 0.055, 0.03, 0.57), 0.035, 0.1, r2=0.004, seg=7) for e in (-1, 1)], 160, at=(0, 0.01, 0.57))
    d('crate', lambda q: q.box(V(-0.17, -0.17, 0), V(0.17, 0.19, 0.19), 0.01))
    d('wood_b', lambda q: [bl(q, (0, 0.1 + 0.05 * i, 0.54 - 0.07 * i), (0.035, 0.05, 0.06), 8, 6) for i in range(4)] and [bl(q, (0, -0.02, 0.55), (0.04, 0.06, 0.03), 8, 5)])
    d('white', lambda q: [bl(q, (e * 0.077, -0.06, 0.48), (0.022, 0.03, 0.032), 9, 7) for e in (-1, 1)])
    d('black', lambda q: [bl(q, (e * 0.093, -0.066, 0.48), (0.01, 0.016, 0.018), 7, 5) for e in (-1, 1)] and [bl(q, (e * 0.03, -0.262, 0.37), 0.012, 6, 4) for e in (-1, 1)])
    # ----- the sandbag weighs more than the stagehand
    x = 0.28
    p, d = stand('sandbag', 'felt', x, 3.42, (0.25, 0.21), 0.52, lambda q: K.blend(q, [(V(0, 0, 0.19), (0.24, 0.2, 0.19)), (V(0, 0, 0.38), (0.12, 0.1, 0.12))], 0.07), 180, at=(0.0, -0.13, 0.43), n=V(0, -0.6, 0.8))
    txt(d, 'red', '100 KG', (0, -0.206, 0.17), -Y, 0.09)
    d('wood', lambda q: K.torus(q, V(0, 0, 0.46), 0.07, 0.022, seg=12, ring=5) and q.cyl(V(0, 0, (ZTR - ZF) / 2 + 0.24), 0.014, ZTR - ZF - 0.48, seg=6))
    x = 0.92
    zh = 4.1

    def hang(d, k):
        d('wood', lambda q: q.cyl(V(0, -0.1, 0.5 + (ZTR - zh) / 2 / k), 0.014, (ZTR - zh) / k - 0.9, seg=6) and tb(q, ((0, -0.1, 0.52), (0.03, -0.11, 0.3), (-0.02, -0.12, 0.1), (0.05, -0.1, -0.3), (0.0, -0.08, -0.55)), 0.014))
        d('yellow', lambda q: bl(q, (0, 0.012, 0.67), (0.095, 0.095, 0.07), 14, 7) and q.cyl(V(0, -0.02, 0.665), 0.105, 0.014, seg=18))
        d('wood_b', lambda q: q.box(V(-0.12, -0.09, 0.27), V(0.12, 0.09, 0.31), 0.01))
    man('stagehand', 'dark', 'denim', (x, 3.42, zh), 172, 0.84, 'ginger', 'short', ((-0.03, -0.12, 0.86), (0.03, -0.12, 0.74)), hang, host=None)
    f = Fine()                                    # the pulley they both hang from
    f.px.box(V(0.06, 3.2, ZTR + 0.05), V(1.14, 3.58, ZTR + 0.3), 0)
    f.look(lambda q: (q.box(V(0.1, CUR + 0.16, ZTR + 0.12), V(0.22, 3.55, ZTR + 0.28), 0.01), q.box(V(0.98, CUR + 0.16, ZTR + 0.12), V(1.1, 3.55, ZTR + 0.28), 0.01), q.box(V(0.1, 3.36, ZTR + 0.18), V(1.1, 3.48, ZTR + 0.28), 0.01)))
    p = part('pulley', 'wood_b', f)
    deco(p, 'steel', Shape().cyl(V(0.28, 3.42, ZTR + 0.06), 0.1, 0.05, axis=Y, seg=18).cyl(V(0.92, 3.42, ZTR + 0.06), 0.1, 0.05, axis=Y, seg=18))
    deco(p, 'wood', Shape().tube([V(0.28, 3.42, ZTR + 0.16), V(0.92, 3.42, ZTR + 0.16)], [0.014, 0.014], seg=6))
    scr(p, V(0.6, 3.42, ZTR + 0.28), Z, True)
    # ----- STILTE
    x, y = 1.62, 3.5
    p, d = stand('silence_sign', 'iron', x, y, (0.3, 0.17), 1.55, lambda q: (q.cyl(V(0, 0, 0.03), 0.17, 0.06, seg=18, bev=0.01), q.cyl(V(0, 0, 0.6), 0.025, 1.2, seg=8), q.box(V(-0.33, -0.05, 1.18), V(0.33, 0.05, 1.5), 0.02), q.cyl(V(0, 0, 1.5), 0.1, 0.09, seg=14)), 180, at=(0, 0, 1.55))
    d('red_l', lambda q: q.box(V(-0.3, -0.06, 1.21), V(0.3, -0.045, 1.47), 0.004))
    txt(d, 'white', 'STILTE', (0, -0.062, 1.34), -Y, 0.13, 0.014, 0.006)
    # a costume rack; somebody has been playing the ghost, and there's a dragon that doesn't fit
    x, y = 2.4, 3.34
    p, d = stand('costumes', 'steel', x, y, (0.42, 0.17), 1.18, lambda q: ([q.cyl(V(e * 0.42, 0, 0.6), 0.018, 1.1, seg=8) for e in (-1, 1)], q.cyl(V(0, 0, 1.15), 0.02, 0.88, axis=X, seg=8), [q.box(V(e * 0.42 - 0.025, -0.16, 0.04), V(e * 0.42 + 0.025, 0.16, 0.07), 0.006) for e in (-1, 1)], [bl(q, (e * 0.42, f_ * 0.14, 0.025), 0.025, 8, 5) for e in (-1, 1) for f_ in (-1, 1)]), 180, at=(0, 0, 1.17))
    d('pink', lambda q: q.lathe([(0.05, 0.86), (0.07, 0.95), (0.03, 1.08)], V(-0.28, 0, 0), seg=12) and K.sheet(q, [[V(-0.28 + (0.05 + 0.13 * r_) * math.cos(a), (0.05 + 0.13 * r_) * math.sin(a), 0.86 - 0.05 * r_ + 0.022 * math.sin(a * 9) * r_) for r_ in (0, 0.5, 1)] for a in K.span(0, 2 * PI, 30)], 0.012))
    d('green', lambda q: K.blend(q, [(V(-0.03, 0, 0.98), (0.1, 0.09, 0.1)), (V(-0.03, 0, 0.72), (0.12, 0.1, 0.24))], 0.05) and tb(q, ((-0.03, -0.02, 0.5), (-0.02, -0.08, 0.3), (0.1, -0.14, 0.12), (0.24, -0.1, 0.05)), [0.08, 0.06, 0.04, 0.01], 4, 8))
    d('yellow', lambda q: [q.cyl(V(-0.03, -0.1, 1.03 - 0.09 * i), 0.035, 0.05, axis=V(0, -1, 0.4), r2=0.004, seg=5) for i in range(5)])
    d('navy', lambda q: K.blend(q, [(V(0.25, 0, 0.98), (0.12, 0.07, 0.08)), (V(0.25, 0, 0.68), (0.13, 0.08, 0.3))], 0.05))
    d('gold', lambda q: [bl(q, (0.25, -0.082, 0.95 - 0.1 * i), 0.014, 6, 4) for i in range(5)] and [bl(q, (0.25 + e * 0.12, 0, 1.03), (0.05, 0.05, 0.02), 8, 5) for e in (-1, 1)])
    d('steel', lambda q: [tb(q, ((a, 0, 1.06), (a, 0, 1.12), (a, 0.03, 1.17), (a, 0.0, 1.19)), 0.008, 3, 4) for a in (-0.28, -0.03, 0.25)])
    # ----- the double bass player of the station: he missed the band, but not this
    x, y = 3.42, 3.36

    def bass(d, k):
        d('blue', lambda q: q.cyl(V(0, 0.005, 0.735), 0.095, 0.06, seg=18, bev=0.01) and q.box(V(-0.075, -0.13, 0.7), V(0.075, -0.05, 0.715), 0.006))
        d('gold', lambda q: q.cyl(V(0, 0.005, 0.712), 0.097, 0.022, seg=18))
        up = V(0.1, 0.12, 1).normalized()
        n = V(0.35, 1, -0.1)
        n = (n - up * n.dot(up)).normalized()
        fiddle(d, K.frame(V(0.05, 0.2, 0.2), up.cross(n), up, n), 0.6, 'leather', 0.55)
        d('wood_b', lambda q: tb(q, ((0.12, 0.12, 0.62), (0.1, -0.06, 0.55), (-0.04, -0.12, 0.42), (-0.13, 0.02, 0.3)), 0.016))
        d('yellow', lambda q: q.box(V(-0.29, -0.27, 0.5), V(-0.17, -0.262, 0.57), 0.003))
        d('sky', lambda q: [bl(q, (a, -0.09, b), (0.012, 0.012, 0.022), 6, 5) for a, b in ((0.1, 0.72), (-0.11, 0.74), (0.13, 0.63))])
        # his suitcase
        d('leather', lambda q: q.box(V(0.17, -0.36, 0.05), V(0.29, 0.04, 0.32), 0.025))
        d('gold', lambda q: [q.box(V(0.16, b - 0.015, 0.045), V(0.3, b + 0.015, 0.325), 0.004) for b in (-0.3, -0.02)] and tb(q, ((0.23, -0.24, 0.32), (0.23, -0.22, 0.37), (0.23, -0.1, 0.37), (0.23, -0.08, 0.32)), 0.01))
        d('paper', lambda q: q.box(V(0.287, -0.27, 0.11), V(0.297, -0.05, 0.27)))
        txt(d, 'blue', 'SPOOR', (0.297, -0.16, 0.225), X, 0.05)
        txt(d, 'red', '7', (0.297, -0.16, 0.155), X, 0.06)
    man('bass_player', 'blue', 'navy', (x, y, ZF), -118, 0.88, 'blond', 'long', ((-0.22, -0.22, 0.5), (0.2, -0.2, 0.36)), bass, host=H(x, y))
    gallery()


def gallery():
    """High behind the curtain: a gallery with the lighting man, who fries an egg on a lamp, and a cloud with a pigeon from the last opera."""
    x0, x1, y0, y1, z = 1.85, 4.68, 2.96, 3.62, 4.72
    f = bx(x0, x1, y0, y1, z, z + 0.1, 0.4)
    p = part('gallery', 'wood', f, bev=0.008)
    for x in K.span(x0 + 0.24, x1 - 0.24, 9):
        deco(p, 'wood_b', Shape().box(V(x - 0.006, y0, z + 0.098), V(x + 0.006, y1, z + 0.104)))
    q = Shape()
    q.box(V(x0 - 0.02, y1 - 0.02, z - 0.03), V(x1 + 0.02, y1 + 0.03, z + 0.13), 0.008)
    for x in K.span(x0 + 0.03, x1 - 0.03, 5):
        q.cyl(V(x, y1 - 0.0, z + 0.32), 0.018, 0.55, seg=7)
    q.cyl(V((x0 + x1) / 2, y1, z + 0.6), 0.022, x1 - x0, axis=X, seg=8).cyl(V((x0 + x1) / 2, y1, z + 0.36), 0.014, x1 - x0, axis=X, seg=6)
    for x in (x0 + 0.2, x1 - 0.2):                # it hangs from the truss
        q.tube([V(x, CUR + 0.12, ZTR + 0.05), V(x, 3.3, z + 0.9), V(x, y1, z + 0.12)], [0.02, 0.02, 0.02], seg=6)
    deco(p, 'iron', q)
    decal(deco(p, 'yellow', K.letters(Shape(), 'LICHT', facing(V(3.25, y1 + 0.031, z + 0.05), Y), 0.1, 0.01, 0.003, 1.2)))
    for x, mc in ((x0 + 0.42, 0), (x1 - 0.42, 0)):
        scr(p, V(x, y1 + 0.03, z + 0.05), Y, not mc, mc)
        deco(p, 'iron', Shape().cyl(V(x, y1 + 0.0, z + 0.05), 0.13, 0.055, axis=Y, seg=18))
    zt = z + 0.105 + GAP

    def egg(d, k):
        d('black', lambda q: q.cyl(V(-0.21, -0.36, 0.42), 0.12, 0.03, r2=0.135, seg=18) and K.bar(q, V(-0.15, -0.24, 0.42), V(-0.1, -0.12, 0.42), 0.022))
        d('white', lambda q: bl(q, (-0.21, -0.36, 0.44), (0.085, 0.07, 0.012), 12, 5))
        d('yellow', lambda q: bl(q, (-0.2, -0.37, 0.452), (0.032, 0.032, 0.016), 8, 5))
        d('navy', lambda q: q.cyl(V(0, 0.005, 0.7), 0.09, 0.06, seg=16) and q.box(V(-0.07, 0.05, 0.675), V(0.07, 0.15, 0.69), 0.005))
        d('denim', lambda q: q.box(V(-0.08, -0.115, 0.2), V(0.08, -0.09, 0.44), 0.01))
    man('lighting_man', 'green', 'denim', (3.5, 3.3, zt), 150, 0.82, 'hair', 'short', ((-0.12, -0.17, 0.43), (0.2, -0.06, 0.4)), egg, host=p)
    p, d = on(p, 'hot_lamp', 'black', V(3.9, 3.26, zt), (0.17, 0.17), 0.36, lambda q: K.turned(q, [(0.11, 0), (0.14, 0.04), (0.14, 0.24), (0.17, 0.32)], V(0, 0, 0), Z, 20), 0, at=(0.0, 0.12, 0.33))
    d('lamp', lambda q: q.cyl(V(0, 0, 0.318), 0.15, 0.02, seg=18))
    d('steel', lambda q: tb(q, ((-0.17, 0, 0.18), (-0.2, 0, 0.05), (-0.1, 0, 0.012), (0.1, 0, 0.012), (0.2, 0, 0.05), (0.17, 0, 0.18)), 0.012, 3, 5))
    x, y, zc = -1.45, 3.34, 4.75
    p, d = on(None, 'stage_cloud', 'white', V(x, y, zc), (0.62, 0.17), 0.52, lambda q: K.blend(q, [(V(-0.42, 0, 0.17), (0.2, 0.12, 0.17)), (V(-0.1, 0, 0.27), (0.26, 0.13, 0.25)), (V(0.27, 0, 0.21), (0.24, 0.12, 0.2)), (V(0.52, 0, 0.13), (0.13, 0.1, 0.12))], 0.07), 180, at=(-0.1, 0.0, 0.525))
    d('wood', lambda q: [q.tube([V(e * 0.36, 0, 0.3), V(e * 0.36, 0.44, ZTR - zc + 0.05)], [0.013, 0.013], seg=5) for e in (-1, 1)])
    d('grey', lambda q: K.blend(q, [(V(0.28, -0.02, 0.48), (0.1, 0.07, 0.07)), (V(0.2, -0.02, 0.57), (0.045, 0.045, 0.05))], 0.03) and q.box(V(0.34, -0.05, 0.47), V(0.47, 0.01, 0.49), 0.006))
    d('beak', lambda q: q.cyl(V(0.145, -0.02, 0.57), 0.014, 0.045, axis=-X, r2=0.002, seg=6))
    d('black', lambda q: bl(q, (0.185, -0.062, 0.585), 0.008, 6, 4))

# ===================================================================== under the piano =====================================================================
def under_piano():
    x, y = -0.35, 0.72                             # the tuner lies on his trolley, like under a car
    p, d = stand('tuner', 'red', x, y, (0.22, 0.42), 0.34, lambda q: q.box(V(-0.17, -0.42, 0.07), V(0.17, 0.42, 0.11), 0.02), -28, at=(0, -0.02, 0.335))
    d('black', lambda q: [q.cyl(V(a, b, 0.035), 0.035, 0.03, axis=X, seg=10) for a in (-0.14, 0.14) for b in (-0.34, 0.34)])
    g = at_(V(x, y, ZF), -28)
    K.human(B, p, g @ V_T(0, 0.02, 0.13), 'denim', 'out', 82, trousers='denim', hair='grey', arms=((-0.06, -0.27, 0.27), (0.14, -0.25, 0.22)))
    d('denim', lambda q: bl(q, (0, 0.05, 0.25), (0.1, 0.09, 0.08)))
    d('steel', lambda q: K.bar(q, V(-0.06, -0.0, 0.42), V(-0.06, -0.02, 0.78), 0.022) and [K.bar(q, V(-0.06 + e * 0.03, -0.02, 0.78), V(-0.06 + e * 0.03, -0.03, 0.95), 0.014) for e in (-1, 1)])
    x, y = 0.72, 0.42
    p, d = stand('toolbox', 'red', x, y, (0.25, 0.165), 0.34, lambda q: q.box(V(-0.25, -0.15, 0), V(0.25, 0.15, 0.24), 0.014), -20, at=(-0.0, 0, 0.33))
    d('steel', lambda q: [q.box(V(e * 0.23 - 0.012, -0.012, 0.2), V(e * 0.23 + 0.012, 0.012, 0.34)) for e in (-1, 1)] and q.cyl(V(0, 0, 0.33), 0.02, 0.48, axis=X, seg=8))
    d('paper', lambda q: q.box(V(-0.2, -0.158, 0.06), V(0.2, -0.149, 0.18)))
    txt(d, 'black', 'STEMMER', (0, -0.158, 0.12), -Y, 0.07)


# ===================================================================== in the piano =====================================================================
def inside(board, hosts):
    a_, b_ = hosts[CX + 0.03, 0.3], hosts[0.3, TX - 0.1]
    zi = ZS + GAP
    H = lambda x: a_ if x < 0.3 else b_  # noqa: E731
    # ----- here he is: under a blanket with a torch, a cocoa and his duck, and the mouse knows all about stage fright
    x, y = 0.62, 1.02
    p, d = on(H(x), 'pianist', 'plum', V(x, y, zi), (0.3, 0.28), 0.56, lambda q: K.pillow(q, V(0, 0.0, 0.05), (0.62, 0.62, 0.12), n=9), -30, at=(0, 0.04, 0.56))
    g = at_(V(x, y, zi), -30)
    up = K.human(B, p, g @ V_T(0, 0.05, 0.08), 'tails', 'out', 0, 'black', 'hair', arms=((-0.12, -0.2, 0.14), (0.13, -0.2, 0.15)))
    hd = g.inverted() @ up
    d('white', lambda q: bl(q, (0, -0.02, 0.27), (0.052, 0.05, 0.07)))
    d('red', lambda q: [q.cyl(V(e * 0.025, -0.045, 0.345), 0.022, 0.04, axis=V(e, 0, 0), r2=0.008, seg=8) for e in (-1, 1)])
    # the blanket over his head and shoulders, open in front
    P = [[V((0.1 + 0.2 * v ** 0.8) * math.sin(t) * (1 + 0.05 * math.sin(5 * t) * v), 0.06 - (0.09 + 0.17 * v ** 0.8) * math.cos(t), 0.555 - 0.49 * v ** 1.15 - 0.02 * (1 - v)) for v in (0.0, 0.12, 0.3, 0.55, 0.8, 1.0)] for t in K.span(0.75, 2 * PI - 0.75, 20)]
    d('sky', lambda q: K.sheet(q, P, 0.022) and bl(q, (0, 0.055, 0.535), (0.112, 0.108, 0.05), 16, 6))
    d('white', lambda q: [bl(q, P[i][j] + V(0, 0, 0.004), 0.02, 6, 4) for i in range(2, 20, 3) for j in (2, 4)])
    d('yellow', lambda q: q.cyl(V(-0.12, -0.235, 0.19), 0.022, 0.12, axis=V(0.25, -0.2, 1), seg=10))
    d('lamp', lambda q: q.cyl(V(-0.105, -0.247, 0.258), 0.034, 0.03, axis=V(0.25, -0.2, 1), seg=12))
    K.duck(d, 0.5, (0.13, -0.24, 0.14), turn=20)
    p, d = on(H(x), 'therapist', 'mouse', V(1.02, 0.42, zi), (0.165, 0.165), 0.46, lambda q: into(q, SHRINK[0], V_T(0, 0, 0.1) @ Matrix.Scale(0.6, 4)), 128, at=(0, 0, 0.45))
    SHRINK[1](lambda m, fn, paint=False: d(m, lambda q: into(q, fn, V_T(0, 0, 0.1) @ Matrix.Scale(0.6, 4)), paint))
    d('felt_b', lambda q: q.cyl(V(0, 0.01, 0.05), 0.13, 0.1, seg=18, bev=0.01))
    d('paper', lambda q: q.box(V(-0.1, -0.14, 0.24), V(0.05, -0.125, 0.36), 0.003))
    d('black', lambda q: [K.torus(q, V(e * 0.027, -0.062, 0.398), 0.02, 0.0045, Y, 10, 4) for e in (-1, 1)])
    d('yellow', lambda q: K.bar(q, V(0.05, -0.11, 0.26), V(0.02, -0.15, 0.36), 0.012))
    d('red', lambda q: q.lathe([(0.05, 0.13), (0.065, 0.15), (0.068, 0.25)], V(-0.3, -0.16, 0), seg=14) and K.torus(q, V(-0.375, -0.16, 0.2), 0.03, 0.01, Y, 10, 5))
    d('wood_b', lambda q: q.cyl(V(-0.3, -0.16, 0.247), 0.062, 0.012, seg=14) and q.cyl(V(-0.3, -0.16, 0.06), 0.09, 0.13, seg=14))
    d('white', lambda q: [bl(q, (-0.3 + a, -0.16 + b, 0.253), 0.018, 6, 4) for a, b in ((0.02, 0.02), (-0.03, 0.0))])
    # ----- the moths dine on felt
    x, y = 1.92, 1.42
    p, d = on(H(x), 'moth_table', 'felt', V(x, y, zi), (0.24, 0.24), 0.36, lambda q: K.sheet(q, [[V((0.05 + 0.2 * v) * math.cos(t), (0.05 + 0.2 * v) * math.sin(t), 0.27 if v < 0.95 else 0.15 + 0.03 * math.sin(6 * t)) for v in (0, 0.5, 0.9, 1.0)] for t in K.span(0, 2 * PI, 24)], 0.014) and q.cyl(V(0, 0, 0.14), 0.04, 0.27, seg=10) and q.cyl(V(0, 0, 0.268), 0.06, 0.012, seg=14), at=(0, 0.1, 0.36))
    d('white', lambda q: q.cyl(V(0, 0.1, 0.31), 0.03, 0.085, seg=10) and [q.cyl(V(e * 0.12, -0.04, 0.278), 0.06, 0.012, r2=0.07, seg=14) for e in (-1, 1)])
    d('felt_b', lambda q: [q.box(V(e * 0.12 - 0.03, -0.07, 0.284), V(e * 0.12 + 0.03, -0.01, 0.31), 0.006) for e in (-1, 1)])
    d('black', lambda q: q.box(V(-0.13, 0.27, 0.0), V(0.13, 0.3, 0.5), 0.01))   # the menu
    txt(d, 'white', 'MENU', (0, 0.27, 0.43), -Y, 0.06)
    txt(d, 'yellow', 'VILT', (0, 0.27, 0.33), -Y, 0.065)
    txt(d, 'yellow', 'VILT', (0, 0.27, 0.24), -Y, 0.065)
    for i, (dx, dy, t, m) in enumerate(((-0.54, -0.1, 80, 'moth'), (0.54, -0.1, -80, 'moth_b'))):
        p, d = on(H(x), 'moth', m, V(x + dx, y + dy, zi), (0.165, 0.165), 0.45, lambda q: K.blend(q, [(V(0, 0, 0.17), (0.07, 0.065, 0.13)), (V(0, -0.01, 0.34), (0.07, 0.065, 0.06))], 0.03), t, at=(0, 0, 0.415))
        d('moth_b' if m == 'moth' else 'moth', lambda q: [K.sheet(q, [[V(e * (0.03 + 0.14 * u), 0.06 + 0.05 * u, 0.33 - 0.27 * v * (1 - 0.15 * u) + 0.05 * u) for v in (0, 0.5, 1)] for u in (0, 0.5, 1)], 0.012) for e in (-1, 1)])
        d('pale', lambda q: [q.cyl(V(e * 0.12, 0.09, 0.26), 0.032, 0.01, axis=V(0, 1, 0), seg=10) for e in (-1, 1)] and [bl(q, (e * 0.045, 0.0, 0.265), 0.035, 7, 5) for e in (-1, 0, 1)])
        d('black', lambda q: [bl(q, (e * 0.032, -0.063, 0.355), (0.016, 0.012, 0.02), 7, 5) for e in (-1, 1)] and [tb(q, ((e * 0.03, -0.02, 0.39), (e * 0.06, -0.05, 0.45), (e * 0.1, -0.05, 0.47)), 0.006, 3, 4) for e in (-1, 1)])
        d('white', lambda q: q.box(V(-0.04, -0.075, 0.15), V(0.04, -0.062, 0.28), 0.004))
        d('steel', lambda q: K.bar(q, V(-0.1, -0.1, 0.2), V(-0.08, -0.14, 0.35), 0.01) and K.bar(q, V(0.1, -0.1, 0.2), V(0.1, -0.13, 0.33), 0.01))
        d(m, lambda q: [q.tube([V(e * 0.06, -0.02, 0.24), V(e * 0.1, -0.1, 0.21)], [0.018, 0.016], seg=6) for e in (-1, 1)])  # noqa: B023
    # ----- woodworms at work: hard hats on
    x, y = -1.0, 0.72
    p, d = on(H(x), 'woodworms', 'beam', V(x, y, zi), (0.32, 0.2), 0.36, lambda q: K.blend(q, [(V(0.17, 0.05, 0.04), (0.14, 0.12, 0.09)), (V(0.05, 0.08, 0.03), (0.12, 0.1, 0.05))], 0.04), 12, at=(0.17, 0.05, 0.135))
    d('dark', lambda q: q.cyl(V(-0.05, -0.04, 0.004), 0.1, 0.012, seg=18))
    for a, b, h, m in ((-0.05, -0.04, 0.3, 'pink'), (-0.24, 0.05, 0.24, 'pale')):
        d(m, lambda q: tb(q, ((a, b, 0.0), (a + 0.02, b + 0.02, h * 0.4), (a - 0.03, b - 0.02, h * 0.75), (a, b - 0.05, h)), [0.05, 0.052, 0.052, 0.045], 4, 9))  # noqa: B023
        d('black', lambda q: [bl(q, (a + e * 0.022, b - 0.09, h + 0.0), 0.009, 6, 4) for e in (-1, 1)])  # noqa: B023
        d('yellow', lambda q: bl(q, (a, b - 0.045, h + 0.025), (0.055, 0.055, 0.04), 10, 6) and q.cyl(V(a, b - 0.055, h + 0.022), 0.066, 0.01, seg=14))  # noqa: B023
    d('steel', lambda q: K.bar(q, V(-0.28, -0.13, 0.22), V(-0.14, -0.11, 0.26), 0.02))
    d('wood', lambda q: K.bar(q, V(-0.21, -0.05, 0.1), V(-0.21, -0.12, 0.24), 0.014))
    # ----- the band of the evening: the fleas, under the keys
    fleas(board)


def fleas(keybed):
    z = ZB + 0.12 + GAP
    x = -2.92
    for y, name, n in ((0.05, 'flea_band', 4), (1.28, 'flea_band', 3)):
        p, d = on(None, name, 'felt_b', V(x, y, z), (0.165, 0.48), 0.2, lambda q: q.box(V(-0.17, -0.48, 0), V(0.17, 0.48, 0.03), 0.008), 0, at=(0.0, 0.0, 0.2))
        for k in range(n):
            yy = -0.36 + 0.24 * k + (0.12 if n == 3 else 0)
            xx = -0.06 if k % 2 else 0.0
            if n == 4 and k in (1, 2):
                xx = -0.08
            d('flea', lambda q: bl(q, (xx + 0.02, yy, 0.085), (0.05, 0.038, 0.045), 9, 6) and bl(q, (xx - 0.025, yy, 0.125), (0.03, 0.027, 0.028), 8, 6) and [q.tube([V(xx + 0.03, yy + e * 0.03, 0.07), V(xx + 0.08, yy + e * 0.04, 0.09), V(xx + 0.05, yy + e * 0.045, 0.03)], [0.011, 0.01, 0.007], seg=5) for e in (-1, 1)])  # noqa: B023
            d('white', lambda q: [bl(q, (xx - 0.047, yy + e * 0.013, 0.132), 0.011, 6, 5) for e in (-1, 1)])  # noqa: B023
            d('black', lambda q: [bl(q, (xx - 0.056, yy + e * 0.013, 0.132), 0.005, 5, 4) for e in (-1, 1)])  # noqa: B023
            d('red', lambda q: q.cyl(V(xx - 0.02, yy, 0.158), 0.022, 0.035, seg=10))  # noqa: B023
            d('gold', lambda q: K.turned(q, [(0.007, 0), (0.008, 0.05), (0.026, 0.075)], V(xx - 0.05, yy, 0.115), V(-1, 0, 0.15), 10) if k % 2 == 0 else q.cyl(V(xx - 0.075, yy, 0.085), 0.034, 0.045, axis=X, seg=14))  # noqa: B023
        d('felt_b', lambda q: q.cyl(V(0.0, 0.0, 0.115), 0.022, 0.17, seg=9))
        d('gold', lambda q: K.torus(q, V(0, 0, 0.19), 0.026, 0.006, seg=12, ring=4))


SHRINK = R.critter('mouse', arms=((-0.12, -0.19, 0.27), (0.1, -0.18, 0.3)))


# ===================================================================== under the stage =====================================================================
def cellar():
    zc = G1 + GAP
    S = lambda x, y: R.host_at(SLAB, x, y)  # noqa: E731
    ix, iy = GX0 + CW + 0.004, GY0 + CW + 0.004
    # ----- the flood, and the choir of frogs
    zw = zc + 0.13
    WATER = {}
    for y0, y1 in ((iy, -1.0), (-0.994, CY - 0.004)):
        p = part('water', 'water', bx(ix, -0.86, y0, y1, zc, zw, 0.3))
        WATER[ix, -0.86, y0, y1] = p
        q = Shape()
        for a, b, r in ((-2.85, -2.92, 0.36), (-3.95, -2.92, 0.24), (-1.45, -2.9, 0.26), (-3.5, -0.4, 0.3)):
            if y0 + r * 1.5 < b < y1 - r * 1.5:
                K.torus(q, V(a, b, zw), r, 0.009, seg=26, ring=4)
                K.torus(q, V(a, b, zw), r * 1.4, 0.006, seg=28, ring=4)
        if q.bm.faces:
            decal(deco(p, 'water_b', q))
        else:
            q.bm.free()
        for a in (-3.4, -1.7):
            anchor(S(a, (y0 + y1) / 2), V(a, (y0 + y1) / 2, G1), Z)
    W = lambda x, y: R.host_at(WATER, x, y)  # noqa: E731
    p = part('kerb', 'stone', bx(-0.85, -0.52, iy, CY - 0.004, zc, zc + 0.2, 0.35), bev=0.012)
    for y in (-2.9, -0.4):
        scr(p, V(-0.685, y, zc + 0.2), Z, y < -1, 0 if y < -1 else 0.15)
    zz = zw + GAP
    tiers = []
    for y0, y1, h in ((-2.3, -1.75, 0.2), (-1.744, -1.05, 0.4)):
        p = part('choir_steps', 'crate', bx(-4.15, -1.25, y0, y1, zz, zz + h, 0.35), bev=0.01)
        tiers.append((p, zz + h))
        for a in (-3.4, -1.9):
            anchor(W(a, (y0 + y1) / 2), V(a, (y0 + y1) / 2, zw), Z)
        deco(p, 'wood', Shape().box(V(-4.16, y0 - 0.02, zz + h - 0.04), V(-1.24, y1, zz + h + 0.004), 0.004))
        if h < 0.3:
            decal(deco(p, 'red', K.letters(Shape(), 'KIKKERKOOR', facing(V(-2.7, y0 - 0.004, zz + 0.082), -Y), 0.13, 0.014, 0.005, 1.3)))
        for a in (-4.02, -1.38):
            scr(p, V(a, (y0 + y1) / 2 - 0.1, zz + h + 0.004), Z, a < -3, 0 if a < -3 else 0.1)
    n = 0
    for row, xs in enumerate(((-3.62, -3.06, -2.34, -1.78), (-3.34, -2.7, -2.06))):
        for x in xs:
            t, z = tiers[row]
            y = -2.0 if row == 0 else -1.4
            n += 1
            k = (0.62, 0.68, 0.57, 0.66)[n % 4]
            p, d = R.pet(B, 'frog_singer', 'frog', V(x, y, z + 0.004 + GAP), (-2.75 - x) * -12, k, t, 'frog' if n % 2 else 'frog_b', arms=((-0.1, -0.19, 0.2), (0.1, -0.19, 0.2)), eyes=None, belly='leaf' if n % 2 else 'pale', nod=-10)
            h = d.head
            d('black', lambda q: into(q, lambda s: bl(s, (0, -0.1, -0.028), (0.045, 0.02, 0.026 + 0.008 * (n % 3))), h))  # noqa: B023
            d('pink', lambda q: into(q, lambda s: bl(s, (0, -0.108, -0.043), (0.028, 0.016, 0.01)), h))  # noqa: B023
            d('red', lambda q: [q.cyl(V(e * 0.035, -0.085, 0.36), 0.034, 0.06, axis=V(e, 0, 0), r2=0.01, seg=8) for e in (-1, 1)])
            d('paper', lambda q: [q.box(V(min(0, e * 0.11), -0.225, 0.13), V(max(0, e * 0.11), -0.21, 0.27), 0.002) for e in (-1, 1)])
    x, y = -2.85, -2.95                             # the conductor, on a lily pad, with a dragonfly for a baton
    p, d = R.pet(B, 'frog_conductor', 'frog', V(x, y, zz), 180 - 42, 0.8, W(x, y), 'frog_b', arms=((-0.2, -0.12, 0.42), (0.21, -0.12, 0.4)), belly='white', base=0.03)
    d('pad', lambda q: pad(q, V(0, 0, 0.016), 0.3, 0.03), raw=True)
    d('black', lambda q: [q.box(V(e * 0.05 - 0.035, 0.08, 0.05), V(e * 0.05 + 0.035, 0.13, 0.36), 0.012) for e in (-1, 1)])
    hold(d, 'wood', (-0.2, -0.13, 0.42), (-0.33, -0.2, 0.62), 0.01)
    x, y = -1.4, -2.95                             # one place is still open
    p, d = on(W(x, y), 'soloist_spot', 'pad', V(x, y, zz), (0.24, 0.17), 0.4, lambda q: pad(q, V(0, 0, 0.016), 0.27, 0.03), at=(0, 0.02, 0.4))
    d('wood', lambda q: q.cyl(V(0, 0.02, 0.2), 0.018, 0.38, seg=7))
    d('white', lambda q: q.box(V(-0.23, 0.0, 0.2), V(0.23, 0.035, 0.37), 0.008))
    txt(d, 'red', 'SOLIST?', (0, -0.001, 0.285), -Y, 0.085)
    d('pink', lambda q: [K.leaf(q, V(0.14 + 0.03 * math.cos(a), -0.1 + 0.03 * math.sin(a), 0.07), V(math.cos(a), math.sin(a), 0.9) * 0.05, V(-math.sin(a), math.cos(a), 0) * 0.025) for a in K.span(0, 2 * PI, 7)[:-1]])
    # a heron with a season ticket, and a bib just in case
    x, y = -3.92, -2.85
    p, d = on(W(x, y), 'heron', 'grey', V(x, y, zz), (0.17, 0.17), 0.98, lambda q: (K.blend(q, [(V(0, 0.05, 0.5), (0.1, 0.16, 0.1)), (V(0, 0.18, 0.46), (0.05, 0.12, 0.05))], 0.04), tb(q, ((0, -0.05, 0.54), (0, -0.14, 0.64), (0, -0.04, 0.76), (0, -0.05, 0.9)), [0.055, 0.035, 0.03, 0.035], 5, 9), bl(q, (0, -0.08, 0.92), (0.045, 0.065, 0.042))), 152, at=(0, 0.06, 0.59))
    d('beak', lambda q: q.cyl(V(0, -0.21, 0.915), 0.022, 0.2, axis=V(0, -1, -0.05), r2=0.002, seg=7) and [q.cyl(V(e * 0.04, 0.03, 0.21), 0.012, 0.42, seg=6) for e in (-1, 1)])
    d('navy', lambda q: tb(q, ((0, -0.07, 0.955), (0, 0.02, 0.95), (0, 0.13, 0.9)), [0.03, 0.022, 0.004]) and [bl(q, (e * 0.09, 0.1, 0.5), (0.02, 0.14, 0.06)) for e in (-1, 1)])
    d('black', lambda q: [bl(q, (e * 0.043, -0.1, 0.93), 0.01, 6, 4) for e in (-1, 1)])
    d('white', lambda q: K.sheet(q, [[V(0.075 * u, -0.17 - 0.02 * v + 0.03 * abs(u), 0.68 - 0.2 * v * (1 - 0.3 * abs(u))) for v in (0, 0.5, 1)] for u in (-1, -0.5, 0, 0.5, 1)], 0.012))
    d('red', lambda q: bl(q, (0, -0.19, 0.58), (0.025, 0.008, 0.025)), True)
    # behind them somebody bails out the cellar, in a washtub, with a spoon
    x, y = -2.6, -0.32
    T = V_T(0, 0.02, 0.06) @ Matrix.Scale(0.85, 4)
    BAIL = R.critter('mouse', arms=((-0.2, -0.16, 0.3), (0.13, -0.18, 0.3)))
    p, d = on(W(x, y), 'bailer', 'mouse', V(x, y, zz), (0.32, 0.3), 0.6, lambda q: into(q, BAIL[0], T), 24, at=(0, 0.02, 0.565))
    BAIL[1](lambda m, fn, paint=False: d(m, lambda q: into(q, fn, T), paint))
    d('steel', lambda q: q.lathe([(0.24, 0.0), (0.27, 0.05), (0.31, 0.2), (0.325, 0.21), (0.3, 0.2), (0.25, 0.07)], V(0, 0, 0), seg=24) and [tb(q, ((e * 0.31, -0.06, 0.16), (e * 0.37, -0.03, 0.2), (e * 0.37, 0.03, 0.2), (e * 0.31, 0.06, 0.16)), 0.012, 3, 5) for e in (-1, 1)])
    d('gold', lambda q: K.bar(q, V(-0.17, -0.12, 0.31), V(-0.34, -0.3, 0.4), 0.02) and bl(q, (-0.37, -0.33, 0.41), (0.05, 0.05, 0.02)))
    d('water_b', lambda q: [bl(q, (-0.4 - 0.05 * i, -0.36 - 0.05 * i, 0.44 - 0.03 * i * i), (0.02, 0.02, 0.03), 7, 5) for i in range(3)])
    d('yellow', lambda q: into(q, lambda s: s.lathe([(0.125, 0.12), (0.13, 0.25), (0.09, 0.35)], V(0, 0.0, 0), seg=14), T))
    # ----- the trap room: a lift with a ghost who waits for his cue
    x, y = 0.3, -2.5
    p, d = on(S(x, y), 'trap_lift', 'steel', V(x, y, zc), (0.42, 0.38), 0.3, lambda q: (q.box(V(-0.42, -0.38, 0), V(0.42, 0.38, 0.05), 0.008), [K.bar(q, V(-0.36, e * 0.3, 0.05 if f_ else 0.25), V(0.36, e * 0.3, 0.25 if f_ else 0.05), 0.03) for e in (-1, 1) for f_ in (0, 1)]), at=(-0.3, 0.24, 0.3))
    d('wood', lambda q: [q.box(V(-0.42 + 0.168 * i + 0.004, -0.38, 0.24), V(-0.42 + 0.168 * (i + 1) - 0.004, 0.38, 0.3), 0.005) for i in range(5)])
    d('yellow', lambda q: [q.prism([V(-0.42 + 0.14 * i, -0.386, 0.24), V(-0.35 + 0.14 * i, -0.386, 0.24), V(-0.31 + 0.14 * i, -0.386, 0.3), V(-0.38 + 0.14 * i, -0.386, 0.3)], Y * 0.008) for i in range(6)], True)
    q_, d = on(p, 'ghost', 'white', V(x + 0.06, y - 0.04, zc + 0.3 + GAP), (0.19, 0.17), 0.7, lambda q: q.lathe([(0.21, 0.015), (0.2, 0.05), (0.15, 0.22), (0.115, 0.4), (0.1, 0.55), (0.07, 0.65), (0.02, 0.695)], V(0, 0, 0), seg=18), 12, at=(0, 0, 0.695))
    d('black', lambda q: [bl(q, (e * 0.04, -0.092, 0.56), (0.02, 0.018, 0.028), 8, 6) for e in (-1, 1)] and [bl(q, (e * 0.06, -0.2, 0.015), (0.045, 0.07, 0.028), 8, 5) for e in (-1, 1)])
    d('white', lambda q: [q.tube([V(e * 0.1, -0.03, 0.4), V(e * 0.12, -0.17, 0.36)], [0.05, 0.035], seg=7) for e in (-1, 1)])
    d('yellow', lambda q: q.box(V(-0.12, -0.24, 0.27), V(0.12, -0.215, 0.44), 0.004))
    txt(d, 'black', 'TEKST:', (0, -0.24, 0.395), -Y, 0.045, 0.005, 0.001)
    txt(d, 'red', 'BOE', (0, -0.24, 0.325), -Y, 0.07, 0.006, 0.003)
    # ----- thunder and wind
    x, y = 3.62, -2.72
    p, d = on(S(x, y), 'thunder_sheet', 'wood_b', V(x, y, zc), (0.46, 0.17), 1.06, lambda q: ([q.box(V(e * 0.44 - 0.03, -0.03, 0), V(e * 0.44 + 0.03, 0.03, 1.04), 0.006).box(V(e * 0.44 - 0.03, -0.17, 0), V(e * 0.44 + 0.03, 0.17, 0.05), 0.006) for e in (-1, 1)], q.box(V(-0.47, -0.035, 1.0), V(0.47, 0.035, 1.06), 0.006)), 8, at=(0, 0, 1.06))
    d('steel', lambda q: K.sheet(q, [[V(-0.36 + 0.09 * i, 0.03 * math.sin(i * 1.3 + j * 0.8) * j / 5, 0.95 - 0.165 * j) for j in range(6)] for i in range(9)], 0.01))
    txt(d, 'red', 'DONDER', (0, -0.036, 1.032), -Y, 0.05, 0.006, 0.002)

    def ears(d, k):
        d('red', lambda q: K.torus(q, V(0, 0.0, 0.67), 0.09, 0.011, Y, 14, 5, 0, 180) and [bl(q, (e * 0.09, 0, 0.62), (0.026, 0.04, 0.045), 9, 7) for e in (-1, 1)])
        d('dark', lambda q: q.box(V(-0.09, -0.115, 0.14), V(0.09, -0.09, 0.42), 0.012))
    man('thunder_man', 'yellow', 'dark', (2.82, -2.98, zc), 62, 0.76, 'hair', 'short', ((-0.1, -0.24, 0.42), (0.14, -0.23, 0.3)), ears, host=S(2.82, -2.98))
    x, y = 1.72, -2.9
    p, d = on(S(x, y), 'wind_machine', 'wood', V(x, y, zc), (0.36, 0.26), 0.82, lambda q: ([K.bar(q, V(e * 0.32, f_ * 0.24, 0), V(e * 0.32, 0, 0.5), 0.05) for e in (-1, 1) for f_ in (-1, 1)], q.box(V(-0.36, -0.24, 0.08), V(0.36, -0.2, 0.13), 0.004), q.box(V(-0.36, 0.2, 0.08), V(0.36, 0.24, 0.13), 0.004), [q.box(V(-0.26, 0.25 * math.cos(a) - 0.02, 0.5 + 0.25 * math.sin(a) - 0.02), V(0.26, 0.25 * math.cos(a) + 0.02, 0.5 + 0.25 * math.sin(a) + 0.02)) for a in K.span(0, 2 * PI, 12)[:-1]]), 0, at=(0, 0, 0.8))
    d('wood_b', lambda q: [q.cyl(V(e * 0.25, 0, 0.5), 0.24, 0.03, axis=X, seg=22) for e in (-1, 1)] and q.cyl(V(0, 0, 0.5), 0.03, 0.84, axis=X, seg=8))
    d('paper', lambda q: K.sheet(q, [[V(-0.2 + 0.1 * i, -0.285 * math.cos(t), 0.5 + 0.285 * math.sin(t)) for t in K.span(-0.75, PI + 0.3, 14)] for i in range(5)], -0.012))
    d('steel', lambda q: tb(q, ((0.41, 0, 0.5), (0.44, 0, 0.5), (0.45, -0.12, 0.6), (0.53, -0.12, 0.6)), 0.015, 2, 6))
    d('blue', lambda q: [tb(q, [(-0.15 + 0.3 * u, -0.287 * math.cos(v) - 0.006, 0.5 + 0.287 * math.sin(v)) for u, v in ((0, a), (0.3, a + 0.12), (0.6, a - 0.02), (0.9, a + 0.14), (1.0, a + 0.02))], 0.012, 3, 5) for a in (-0.25, 0.05, 0.35)])
    # props: a moon who has seen it all, a wave, and a crate of thunderbolts
    x, y = 3.3, -1.62
    p, d = on(S(x, y), 'paper_moon', 'yellow', V(x, y, zc), (0.36, 0.17), 1.05, lambda q: q.prism(moon(0.45), Y * 0.05, 0.01) and q.box(V(-0.2, -0.13, 0), V(0.25, 0.17, 0.05), 0.008), 22, at=(0.02, 0.035, 1.045))
    d('wood_b', lambda q: K.bar(q, V(0.1, 0.14, 0.02), V(0.12, 0.04, 0.6), 0.04))
    d('black', lambda q: q.tube([V(0.02, -0.01, 0.62), V(0.07, -0.012, 0.6), V(0.12, -0.01, 0.62)], [0.012] * 3, seg=5) and q.tube([V(-0.0, -0.01, 0.42), V(0.05, -0.012, 0.39), V(0.11, -0.01, 0.4)], [0.011] * 3, seg=5))
    d('orange', lambda q: bl(q, (0.2, 0.0, 0.44), (0.05, 0.012, 0.05)))
    x, y = 1.55, -1.5
    p, d = on(S(x, y), 'cloud_crate', 'crate', V(x, y, zc), (0.34, 0.26), 0.62, lambda q: q.box(V(-0.34, -0.26, 0), V(0.34, 0.26, 0.4), 0.012), -10, at=(0.05, 0.05, 0.61))
    d('wood', lambda q: [q.box(V(-0.35, -0.27, z), V(0.35, 0.27, z + 0.05), 0.004) for z in (0.02, 0.35)])
    d('white', lambda q: K.blend(q, [(V(-0.17, 0.02, 0.45), (0.14, 0.14, 0.11)), (V(0.05, 0.04, 0.49), (0.17, 0.16, 0.13)), (V(0.21, 0.0, 0.44), (0.12, 0.13, 0.1))], 0.05))
    txt(d, 'blue', 'WOLKEN', (0, -0.262, 0.21), -Y, 0.1, 0.01, 0.004)
    d('yellow', lambda q: q.prism([V(a * 0.9 - 0.25, -0.2, 0.42 + b) for a, b in ((0.0, 0.0), (0.05, 0.16), (-0.01, 0.15), (0.06, 0.36), (0.14, 0.34), (0.08, 0.2), (0.15, 0.2), (0.04, 0.0))], Y * 0.03, 0.003))


def moon(r):
    out = [V(0.02 + r * math.cos(a), 0, 0.57 + r * math.sin(a)) for a in K.span(-PI * 0.62, PI * 0.38, 18)]
    a0, a1 = -PI * 0.62, PI * 0.38
    p, q = V(0.02 + r * math.cos(a0), 0, 0.57 + r * math.sin(a0)), V(0.02 + r * math.cos(a1), 0, 0.57 + r * math.sin(a1))
    m, n = (p + q) / 2, V(math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2))
    return out + [q.lerp(p, t) + n * (0.62 * r * (1 - (2 * t - 1) ** 2)) for t in K.span(0, 1, 12)[1:-1]]


def pad(q, c, r, h, gap=0.5):
    """A lily pad."""
    pts = [c + V(0, 0, -h / 2)] + [c + V(r * math.cos(a), r * math.sin(a), -h / 2) for a in K.span(gap, 2 * PI - gap * 0.2, 20)]
    return q.prism(pts, Z * h, 0.006)


# ===================================================================== behind the wall =====================================================================
def vault():
    zc = G1 + GAP
    S = lambda x, y: R.host_at(SLAB, x, y)  # noqa: E731
    for x0, x1, p in ((-0.55, 0.0, S(-0.3, 1.5)), (0.0, 0.85, S(0.3, 1.5))):      # a rug, and the pages he threw away
        for m, i, z in (('fascia', 0.0, 0.007), ('gilt', 0.05, 0.0085), ('curtain_b', 0.08, 0.01)):
            sh = Shape()
            a, b = x0 + i * (x0 < 0) + 0.004 * (x0 == 0), x1 - i * (x1 > 0) - 0.004 * (x1 == 0)
            sh.bm.faces.new([sh.bm.verts.new(V(*v, G1 + z)) for v in ((a, 0.95 + i), (b, 0.95 + i), (b, 2.0 - i), (a, 2.0 - i))])
            decal(deco(p, m, sh))
    sh = Shape()
    for a, b, t in ((-0.3, 0.88, 20), (0.45, 1.75, -35), (-0.4, 1.35, 70), (0.9, 0.9, 10)):
        fr = at_((a, b, G1 + 0.014), t)
        sh.bm.faces.new([sh.bm.verts.new(fr @ V(*v)) for v in ((-0.07, -0.1, 0), (0.07, -0.1, 0), (0.07, 0.1, 0.02), (-0.07, 0.1, 0))])
    decal(deco(S(0.4, 1.2), 'paper', sh))
    # ----- the phantom of the concert hall does dare: he plays every night, for one fan
    x, y = -1.32, 1.66
    p, d = on(S(x, y), 'organ', 'veneer_b', V(x, y, zc), (0.72, 0.42), 1.02, lambda q: (q.box(V(-0.72, 0.0, 0), V(0.72, 0.42, 0.5), 0.015), q.box(V(-0.5, -0.4, 0.34), V(0.5, 0.05, 0.42), 0.012), [q.box(V(e * 0.5 - 0.04, -0.4, 0), V(e * 0.5 + 0.04, 0.05, 0.42), 0.01) for e in (-1, 1)], [q.box(V(e * 0.68 - 0.05, 0.02, 0.45), V(e * 0.68 + 0.05, 0.4, 0.92), 0.012) for e in (-1, 1)], q.box(V(-0.12, 0.05, 0.5), V(0.12, 0.35, 0.6), 0.01)), 62, at=(0.0, 0.33, 1.02))
    d('gold', lambda q: [q.cyl(V(-0.54 + 0.12 * i, 0.12, 0.5 + (0.13 + 0.36 * abs(math.cos(i * PI / 9))) / 2), 0.046, 0.13 + 0.36 * abs(math.cos(i * PI / 9)), seg=12) for i in range(10)] and [q.cyl(V(-0.48 + 0.12 * i, 0.25, 0.75), 0.05, 0.5, seg=12) for i in range(9)])
    d('dark', lambda q: [q.box(V(-0.565 + 0.12 * i, 0.066, 0.56), V(-0.515 + 0.12 * i, 0.085, 0.59)) for i in range(10)])
    d('ivory', lambda q: [q.box(V(-0.44 + 0.055 * i, -0.38, 0.42), V(-0.39 + 0.055 * i, -0.22, 0.445)) for i in range(16)] and [q.box(V(-0.44 + 0.055 * i, -0.2, 0.47), V(-0.39 + 0.055 * i, -0.06, 0.495)) for i in range(16)])
    d('ebony', lambda q: q.box(V(-0.46, -0.21, 0.42), V(0.46, 0.0, 0.47)) and [q.box(V(-0.4 + 0.055 * i, -0.31, 0.44), V(-0.375 + 0.055 * i, -0.22, 0.46)) for i in range(15) if i % 7 not in (2, 6)])
    d('paper', lambda q: q.box(V(-0.2, -0.005, 0.5), V(0.2, 0.01, 0.74), 0.002))
    g = at_(V(x, y, zc), 62)
    M_ = R.critter('mole', arms=((-0.05, -0.23, 0.27), (0.21, -0.13, 0.27)), turn=74, eyes=None)
    c = g @ V(0, -0.72, 0)
    T = V_T(0, 0, 0.17) @ Matrix.Scale(0.98, 4)
    p, d = on(S(c.x, c.y), 'phantom', 'mole', c, (0.18, 0.18), 0.78, lambda q: into(q, M_[0], T), 62 + 180 + 30, at=(0, 0, 0.745))
    D = lambda m, fn, paint=False: d(m, lambda q: into(q, fn, T), paint)  # noqa: E731
    M_[1](D)
    hh = M_[2]
    D('white', lambda q: into(q, lambda s: bl(s, (0.052, -0.06, 0.03), (0.055, 0.05, 0.062)), hh))
    D('black', lambda q: into(q, lambda s: [bl(s, (e * 0.045, -0.092 - 0.02 * (e > 0), 0.03), (0.014, 0.012, 0.017)) for e in (-1, 1)], hh))
    D('black', lambda q: K.sheet(q, [[V((0.09 + 0.12 * v) * math.sin(t), (0.075 + 0.13 * v) * -math.cos(t) + 0.02, 0.4 - 0.36 * v) for v in (0, 0.3, 0.65, 1.0)] for t in K.span(1.25, 2 * PI - 1.25, 14)], 0.018))
    D('red', lambda q: [bl(q, (e * 0.05, -0.075, 0.385), (0.05, 0.03, 0.022), 8, 5) for e in (-1, 1)])
    D('white', lambda q: q.box(V(-0.03, -0.1, 0.25), V(0.03, -0.085, 0.36), 0.004))
    d('veneer', lambda q: q.box(V(-0.17, -0.13, 0.12), V(0.17, 0.14, 0.18), 0.015) and [q.box(V(a - 0.02, b - 0.02, 0), V(a + 0.02, b + 0.02, 0.13)) for a in (-0.13, 0.13) for b in (-0.09, 0.1)])
    # candles, a hundred of them in his head, five in the vault
    x, y = 0.28, 2.1
    p, d = on(S(x, y), 'candelabra', 'gold', V(x, y, zc), (0.2, 0.17), 0.82, lambda q: (q.lathe([(0.14, 0), (0.14, 0.03), (0.04, 0.07), (0.03, 0.2), (0.05, 0.3), (0.025, 0.4), (0.025, 0.62), (0.05, 0.65)], V(0, 0, 0), seg=14), [tb(q, ((0, 0, 0.4), (e * r_ * 0.6, 0, 0.36), (e * r_, 0, 0.46), (e * r_, 0, 0.56)), 0.014, 4, 6) and q.cyl(V(e * r_, 0, 0.57), 0.04, 0.02, seg=10) for e in (-1, 1) for r_ in (0.12, 0.24)]), 10, at=(0, 0, 0.8))
    d('white', lambda q: [q.cyl(V(a, 0, z), 0.025, 0.12, seg=9) for a, z in ((0, 0.72), (-0.12, 0.64), (0.12, 0.64), (-0.24, 0.64), (0.24, 0.64))])
    d('flame', lambda q: [q.blob(V(a, 0, 0.735), (0.017, 0.017, 0.036), seg=7, rings=6) for a in (-0.12, 0.12, -0.24, 0.24)])
    # his fan: a bat on a velvet chair, with a scarf and a foam hand
    x, y = 1.12, 1.4
    p, d = on(S(x, y), 'fan', 'curtain_b', V(x, y, zc), (0.22, 0.2), 0.86, lambda q: (q.box(V(-0.2, -0.17, 0.05), V(0.2, 0.17, 0.24), 0.03), q.box(V(-0.2, 0.1, 0.2), V(0.2, 0.2, 0.66), 0.05)), -48, at=(0, -0.02, 0.8))
    BAT = R.critter('mouse', arms=((-0.2, -0.05, 0.5), (0.15, -0.12, 0.2)))
    T2 = V_T(0, -0.02, 0.24) @ Matrix.Scale(0.95, 4)
    d('dark', lambda q: into(q, BAT[0], T2))
    BAT[1](lambda m, fn, paint=False: d(m, lambda q: into(q, fn, T2), paint))
    d('gold', lambda q: [q.box(V(e * 0.2 - 0.02, -0.18, 0), V(e * 0.2 + 0.02, 0.2, 0.06), 0.006) for e in (-1, 1)])
    d('red', lambda q: into(q, lambda s: K.torus(s, V(0, 0, 0.385), 0.085, 0.026, seg=16, ring=6), T2) and into(q, lambda s: s.box(V(0.03, -0.12, 0.16), V(0.085, -0.095, 0.37), 0.006), T2))
    d('yellow', lambda q: into(q, lambda s: s.box(V(-0.3, -0.07, 0.52), V(-0.12, -0.035, 0.68), 0.02) and s.box(V(-0.26, -0.07, 0.66), V(-0.21, -0.035, 0.82), 0.015), T2))
    sg = at_((0.52, 0.1, 0), 10)
    d('wood_b', lambda q: into(q, lambda s: [s.box(V(e * 0.2 - 0.02, -0.02, 0), V(e * 0.2 + 0.02, 0.02, 0.45)) for e in (-1, 1)] and s.box(V(-0.3, -0.035, 0.42), V(0.3, 0.02, 0.8), 0.01) and [s.box(V(e * 0.2 - 0.03, -0.14, 0), V(e * 0.2 + 0.03, 0.14, 0.04), 0.005) for e in (-1, 1)], sg))
    d('paper', lambda q: into(q, lambda s: s.box(V(-0.27, -0.045, 0.45), V(0.27, -0.034, 0.77)), sg))
    d('red', lambda q: K.letters(q, 'BIS!', sg @ facing(V(0, -0.045, 0.67), -Y), 0.14, 0.01, 0.006, 1.05), True)
    d('black', lambda q: K.letters(q, 'BIS! BIS!', sg @ facing(V(0, -0.045, 0.53), -Y), 0.075, 0.008, 0.003, 1.05), True)


# ===================================================================== in the soil =====================================================================
def dens():
    floor_of = lambda x, y: R.host_at(SOIL, x, y)  # noqa: E731
    zf = 0.66 + 0.012
    # ----- the children's choir: tadpoles, in jars, are the notes on the stave
    h = floor_of(-2.0, 3.6)
    y = GY1 - 0.24
    p, g, d = R.in_den(B, h, 'music_teacher', 'frog', V(-0.98, y, zf), 0.2, 180 - 24, 1.05, 'frog_b', h=0.62, arms=((-0.21, -0.12, 0.4), (0.15, -0.12, 0.24)), belly='yellow')
    d('red', lambda q: q.lathe([(0.17, 0.05), (0.13, 0.16), (0.11, 0.2)], V(0, 0, 0), seg=14))
    d('black', lambda q: into(q, lambda s: [K.torus(s, V(e * 0.057, -0.07, 0.09), 0.032, 0.006, Y, 12, 4) for e in (-1, 1)], MH))
    hold(d, 'wood', (-0.21, -0.12, 0.4), (-0.4, -0.12, 0.6), 0.009)
    p, g, d = K.den(B, h, 'tadpole_stave', 'crate', V(-1.92, y, zf), 0.46, 0.17, lambda q: (q.box(V(-0.46, -0.1, 0.0), V(0.46, 0.1, 0.05), 0.01), [q.box(V(e * 0.44 - 0.02, -0.02, 0), V(e * 0.44 + 0.02, 0.02, 0.62), 0.004) for e in (-1, 1)]), 180, 0.66)
    d('dark', lambda q: [q.box(V(-0.44, -0.012, 0.26 + 0.075 * i), V(0.44, 0.0, 0.272 + 0.075 * i)) for i in range(5)])
    d('glass', lambda q: [q.cyl(V(a, -0.05, b), 0.058, 0.1, seg=12) for a, b in TAD])
    d('black', lambda q: [bl(q, (a - 0.012, -0.05, b), (0.026, 0.022, 0.022), 8, 6) and tb(q, ((a, -0.05, b), (a + 0.025, -0.05, b + 0.012), (a + 0.048, -0.05, b - 0.004)), [0.014, 0.01, 0.003], 3, 5) for a, b in TAD])
    d('gold', lambda q: [q.cyl(V(a, -0.05, b + 0.055), 0.05, 0.02, seg=12) for a, b in TAD])
    d('paper', lambda q: q.box(V(0.13, -0.12, 0.05), V(0.44, -0.1, 0.17), 0.003))
    txt(d, 'red', 'DO RE', (0.285, -0.12, 0.11), -Y, 0.056, 0.006, 0.002)
    for x, t, k, m in ((-2.72, 14, 0.72, 'frog'), (-3.24, 30, 0.62, 'frog_b')):
        p, g, d = R.in_den(B, h, 'froglet', 'frog', V(x, y, zf), 0.2, 180 + t, k, m, 0.17, h=0.44, arms=((-0.1, -0.17, 0.24), (0.1, -0.17, 0.24)), eyes=None, belly='pale')
        d('black', lambda q: into(q, lambda s: bl(s, (0, -0.1, -0.028), (0.04, 0.02, 0.034)), MH))
        d('yellow', lambda q: q.cyl(V(0, -0.2, 0.24), 0.045, 0.06, axis=V(0, -1, 0.3), r2=0.055, seg=10))
        d('red' if k > 0.7 else 'blue', lambda q: into(q, lambda s: bl(s, (0, 0.02, 0.095), (0.075, 0.07, 0.03)) and bl(s, (0, 0.02, 0.13), 0.02, 6, 5), MH))
    # ----- on the left: two mice have found the gramophone
    x = GX0 + 0.24
    h = floor_of(GX0 + 0.3, 1.5)
    p, g, d = K.den(B, h, 'gramophone', 'wood_b', V(x, 1.85, zf), 0.2, 0.2, lambda q: q.box(V(-0.17, -0.17, 0.0), V(0.17, 0.17, 0.27), 0.012), -90, 0.66)
    d('black', lambda q: q.cyl(V(0, 0, 0.282), 0.15, 0.014, seg=20))
    d('red', lambda q: q.cyl(V(0, 0, 0.291), 0.05, 0.006, seg=12))
    d('gold', lambda q: K.turned(q, [(0.02, 0), (0.03, 0.1), (0.07, 0.2), (0.17, 0.28)], V(0.03, 0.12, 0.33), V(-0.25, -0.75, 0.8), 16))
    d('dark', lambda q: K.turned(q, [(0.15, 0.0), (0.02, -0.08)], V(0.03, 0.12, 0.33) + V(-0.25, -0.75, 0.8).normalized() * 0.283, V(-0.25, -0.75, 0.8), 16))
    da, db = (R.critter('mouse', arms=((-0.2, -0.06, 0.42), (0.2, -0.06, 0.42)), turn=t) for t in (18, -18))
    ta, tb_ = (V_T(e * 0.19, 0.02, 0) @ Matrix.Rotation(-e * 0.85, 4, 'Z') @ Matrix.Scale(0.95, 4) for e in (-1, 1))
    p, g, d = K.den(B, h, 'dancing_mice', 'mouse', V(x, 1.24, zf), 0.36, 0.2, lambda q: (into(q, da[0], ta), into(q, db[0], tb_)), -90, 0.6)
    for (_, bits, _h), t in ((da, ta), (db, tb_)):
        bits(lambda m, fn, paint=False: d(m, lambda q: into(q, fn, t), paint))  # noqa: B023
    d('pink', lambda q: into(q, lambda s: K.sheet(s, [[V((0.1 + 0.13 * r_) * math.cos(a), (0.1 + 0.13 * r_) * math.sin(a), 0.2 - 0.05 * r_ + 0.025 * math.sin(a * 8) * r_) for r_ in (0, 0.5, 1)] for a in K.span(0, 2 * PI, 28)], 0.014), ta))
    d('navy', lambda q: into(q, lambda s: s.lathe([(0.12, 0.13), (0.125, 0.22), (0.09, 0.34)], V(0, 0.012, 0), seg=14), tb_))
    d('wood_b', lambda q: q.box(V(-0.09, -0.19, 0.13), V(0.09, -0.15, 0.27), 0.01))
    # ----- on the right somebody tries to sleep: NIET STOREN
    x = GX1 - 0.24
    h = floor_of(GX1 - 0.3, 1.5)
    p, g, d = K.den(B, h, 'sleeping_bear', 'wood', V(x, 1.18, zf), 0.4, 0.17, lambda q: q.box(V(-0.42, -0.1, 0.0), V(0.42, 0.2, 0.1), 0.012).box(V(-0.46, -0.1, 0), V(-0.4, 0.2, 0.42), 0.012).box(V(0.38, -0.1, 0), V(0.44, 0.2, 0.26), 0.012), 90, 0.5)
    d('white', lambda q: K.pillow(q, V(-0.28, 0.05, 0.16), (0.26, 0.28, 0.13), n=7))
    d('bear', lambda q: bl(q, (-0.23, 0.04, 0.27), (0.12, 0.11, 0.11), 14, 9) and bl(q, (-0.18, -0.06, 0.26), (0.06, 0.05, 0.045)) and [q.cyl(V(-0.3 + 0.1 * e, 0.06, 0.375 - 0.03 * abs(e)), 0.045, 0.03, axis=Y, seg=12) for e in (-0.4, 1.4)])
    d('teal', lambda q: K.blend(q, [(V(0.0, 0.05, 0.17), (0.14, 0.17, 0.12)), (V(0.2, 0.05, 0.17), (0.18, 0.16, 0.11))], 0.05))
    d('black', lambda q: bl(q, (-0.17, -0.112, 0.27), (0.018, 0.012, 0.014)) and [tb(q, ((-0.265 + 0.1 * e, -0.065, 0.31), (-0.245 + 0.1 * e, -0.075, 0.298), (-0.225 + 0.1 * e, -0.068, 0.31)), 0.006, 3, 4) for e in (0, 1)])
    d('red', lambda q: [bl(q, (-0.35 + 0.24 * e, 0.0, 0.29), (0.035, 0.05, 0.05), 9, 6) for e in (0, 1)] and K.torus(q, V(-0.23, 0.03, 0.29), 0.125, 0.012, Y, 14, 5, 0, 180))
    p, g, d = K.den(B, h, 'do_not_disturb', 'wood_b', V(x, 1.8, zf), 0.2, 0.19, lambda q: (q.box(V(-0.03, -0.02, 0), V(0.03, 0.02, 0.66), 0.006), q.box(V(-0.17, -0.13, 0), V(0.17, 0.1, 0.05), 0.01)), 90, 0.68)
    d('paper', lambda q: q.box(V(-0.22, -0.045, 0.32), V(0.22, -0.022, 0.6), 0.008))
    txt(d, 'red', 'NIET', (0, -0.045, 0.52), -Y, 0.088, 0.009, 0.004)
    txt(d, 'red', 'STOREN', (0, -0.045, 0.4), -Y, 0.078, 0.009, 0.004)
    d('yellow', lambda q: q.cyl(V(0.12, -0.08, 0.13), 0.08, 0.05, axis=Y, seg=18) and [bl(q, (0.12 + e * 0.05, -0.08, 0.215), (0.03, 0.03, 0.022), 8, 5) for e in (-1, 1)])
    d('paper', lambda q: q.cyl(V(0.12, -0.108, 0.13), 0.064, 0.008, axis=Y, seg=16))
    d('black', lambda q: K.bar(q, V(0.12, -0.114, 0.13), V(0.12, -0.114, 0.18), 0.008) and K.bar(q, V(0.12, -0.114, 0.13), V(0.15, -0.114, 0.12), 0.008))


TAD = ((-0.33, 0.37), (-0.12, 0.45), (0.1, 0.52), (0.31, 0.59))
MH = V_T(0, -0.01, 0.47)


if __name__ == '__main__':
    ground()
    case()
    LIDS = lid()
    BED, BOARD = bottom()
    keyboard(BED)
    PLATE, ZSTR = frame_of_iron()
    hammers()
    curtain()
    fittings(BED, BOARD)
    orchestra()
    left()
    loge()
    backstage()
    under_piano()
    inside(BED, BOARD)
    cellar()
    vault()
    dens()

    K.fewer_shades(K.FAMILIES + (('white', 'paper'),))
    B.join()
    print('faces nobody sees:', K.cull_hidden())
    lighter()
    if os.environ.get('NOBAKE') is None:
        K.bake_shading(ao_dist=0.36, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.14, grime=0.09, base=0.95, decal_ao=0.35,
                       grain={'wood': ((2, 14, 14), 0.1), 'wood_b': ((2, 14, 14), 0.1), 'crate': ((14, 2, 14), 0.1), 'veneer': ((0.8, 9, 9), 0.28), 'spruce': ((1.5, 16, 16), 0.12), 'curtain': ((3, 3, 0.6), 0.1), 'stone': ((8, 8, 8), 0.06)})
        print('meshes saved:', K.mix_colours(ROOT, 'piano'))
    B.save(ROOT, 'piano')
