"""The corvette for Unscrew's realism mode: the Kolibrie (hummingbird), the fastest ship in the galaxy, on holiday with a caravan behind it. It
does 80, because its engine is on holiday too. It floats: there's no ground, and screws sit on every side, the bottom too.

The ship is a hummingbird: a needle of a beak, a glass head, a ruby throat, two broad wings and a forked tail. Its left wing is a beach, its right
wing a campsite. The caravan, 't Nestje, is the egg it drags along, a bit out of line because they take a bend.

Builds the scene from scratch, saves blender/unscrew/corvette.blend and exports games/unscrew/real/corvette.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/corvette.py   (docs/UNSCREW-BLENDER.md)
NOBAKE=1 leaves out the shading (for a quick look at the shapes); UNSCREW_DRAFT=1 bakes it roughly.

How it comes apart (no screw waits for something that waits for it):
  * luggage > roof rack > top plates > upper rooms > their floor > lower rooms > their floor > what's in the bilge;
  * the side plates go outwards, the wings plate by plate, from their feathers inwards; the belly plates go down;
  * the plates hide the screws of the bulkheads; the furniture hides those of the floors;
  * the caravan: roof > sides > furniture > the chest > its drawers from the top down.
"""
import math
import os
import random
import sys

import bpy  # noqa: F401 (first: it brings mathutils)
import bmesh
from mathutils import Matrix, Vector, noise  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bx, sb, decal, facing, at_, span  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(80)
PI = math.pi


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, opacity
B = K.Build({
    'hull': ('#1fa38c', 0.45, 0.2), 'hull_b': ('#3cc0a2', 0.45, 0.2), 'belly': ('#f3ecdc', 0.5, 0.1), 'throat': ('#d9335c', 0.38, 0.25), 'feather': ('#1c6f86', 0.45, 0.2), 'feather_b': ('#f08a3c', 0.5, 0.1), 'beak_m': ('#2f3a4c', 0.35, 0.4),
    'frame': ('#8b98a8', 0.55, 0.3), 'frame_b': ('#66738a', 0.55, 0.3), 'floor': ('#b9c0c9', 0.7, 0.1), 'floor_b': ('#98a2b0', 0.7, 0.1), 'engine': ('#dfe3e8', 0.35, 0.4), 'trim': ('#e5b040', 0.32, 0.6),
    'van': ('#fbf1dc', 0.5), 'van_b': ('#7fcdbb', 0.5), 'canvas': ('#f2a65a', 0.85), 'awning': ('#e2574c', 0.8), 'curtain': ('#e2574c', 0.9), 'lino': ('#d9b98a', 0.8), 'lino_b': ('#c29d6c', 0.8), 'cab': ('#c98f58', 0.75), 'cab_b': ('#a8723f', 0.75),
    'sand': ('#f0d595', 0.95), 'sand_b': ('#ddbb74', 0.95), 'turf': ('#79b356', 0.95), 'turf_b': ('#619a45', 0.95), 'tent': ('#ef7f3a', 0.85), 'tent_b': ('#fbd9a0', 0.85), 'water': ('#58c4e6', 0.08, 0.1),
    'rock': ('#8a8494', 0.95), 'rock_b': ('#6f6a7a', 0.95), 'saucer': ('#c4cbe0', 0.25, 0.6), 'saucer_b': ('#8f6fc4', 0.4, 0.2),
    'metal': ('#b4bbc6', 0.35, 0.5), 'steel': ('#7a8494', 0.45, 0.4), 'dark': ('#39404e', 0.55, 0.2), 'black': ('#20242d', 0.55), 'rubber': ('#2c3038', 0.9), 'paint': ('#fbf6ea', 0.6), 'wood': ('#c0915c', 0.8), 'wood_b': ('#8f633d', 0.85),
    'rope': ('#dcc9a0', 0.9), 'red': ('#dc4438', 0.5), 'yellow': ('#f7c234', 0.5), 'orange': ('#f08a34', 0.55), 'blue': ('#3a7fc8', 0.55), 'green': ('#4a9e58', 0.6), 'teal': ('#2c9aa6', 0.55), 'plum': ('#8a4f96', 0.6), 'pink': ('#f284aa', 0.55), 'cream': ('#ece2c8', 0.65),
    'denim': ('#4d6d9a', 0.9), 'khaki': ('#c2ab78', 0.85), 'navy': ('#2b3c66', 0.8), 'grey': ('#8f95a0', 0.85), 'skin': ('#e8b18b', 0.7), 'skin_b': ('#8a5a3c', 0.7), 'burnt': ('#f0604c', 0.6), 'hair': ('#4a3020', 0.85), 'hair_b': ('#d9a94e', 0.85), 'hair_c': ('#d0ccc4', 0.85), 'hair_d': ('#b5532e', 0.85),
    'mars': ('#8ccc4a', 0.42), 'mars_b': ('#45b79c', 0.42), 'mars_c': ('#d4ee9a', 0.5), 'mouse': ('#b3aca8', 0.9), 'bird': ('#28b07a', 0.35, 0.25), 'bird_b': ('#e0365e', 0.35, 0.25), 'potato': ('#c79a5c', 0.9), 'jute': ('#cdb283', 0.95), 'ice': ('#c6ebf5', 0.15, 0.1),
    'duck': ('#ffd43c', 0.4), 'beak': ('#f28a2b', 0.5), 'snail': ('#d9a878', 0.7), 'shell': ('#a8623f', 0.6), 'leaf': ('#58a84e', 0.8), 'cat': ('#e8934a', 0.85), 'white': ('#fffdf7', 0.6),
    'glass': ('#bfeaf4', 0.05, 0.1, 0, 0.22), 'glass_d': ('#24425e', 0.1, 0.3), 'lamp': ('#fff2c4', 0.4, 0.0, 2.0), 'fire': ('#ffb13c', 0.4, 0.0, 2.2), 'glow': ('#6fe3ff', 0.4, 0.0, 2.4), 'screen': ('#5be0c0', 0.35, 0.0, 1.2), 'g_red': ('#ff5548', 0.4, 0.0, 1.6),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
GAP = 0.007   # what stands on something stands this far above it
S2 = (-1, 1)

# ===================================================================== the plan =====================================================================
# The ship flies to the right (+x); y: from the front to the back, z: up. Inside: a bulkhead at every XB, an upper and a lower room between them.
CZ = 2.95                                   # the middle of the hull, and the level where its upper and lower side plates meet
TH = 0.155                                  # how thick its plates are: enough to hide a screw
XB = (-1.6, -0.2, 1.2, 2.6)                 # the bulkheads
XS = (-1.87, -0.45, 0.95, 2.36)             # the seams of the plates, so that a plate covers a bulkhead whole
F0, F1, FT = 2.02, 3.01, 0.13               # the floors of the lower and the upper rooms, and how thick they are
HF = 2.5                                    # the floor of the bridge
WZ = 1.99                                   # the top of the wings: you walk out of the hangar onto the beach
RZ = 4.47                                   # the roof rack
#               x     half   up    down  how square
PROF = K.Curve([(-2.5, 0.5, 0.5, 0.45, 2.3), (-1.87, 1.02, 1.0, 1.05, 2.5), (-1.0, 1.42, 1.38, 1.6, 2.7), (0.2, 1.56, 1.46, 1.68, 2.8), (1.3, 1.5, 1.44, 1.66, 2.7), (2.36, 1.14, 1.2, 1.34, 2.4), (3.0, 1.2, 1.2, 1.3, 2.2), (3.6, 0.98, 0.98, 1.08, 2.1), (4.2, 0.4, 0.42, 0.44, 2.0), (4.3, 0.24, 0.24, 0.24, 2.0)])


def hull(x, a, lift=0.0):
    """A point of the hull: a degrees from the top, positive to the front (-y)."""
    w, up, dn, n = PROF(x)
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    h = (up if c > 0 else dn) + lift
    r = ((abs(s) / (w + lift)) ** n + (abs(c) / h) ** n) ** (-1 / n)
    return V(x, -r * s, CZ + r * c)


def normal(surf, u, a, e=0.02, ea=1.0):
    n = (surf(u + e, a) - surf(u - e, a)).cross(surf(u, a + ea) - surf(u, a - ea)).normalized()
    out = surf(u, a, 0.1) - surf(u, a)
    return n if n.dot(out) > 0 else -n


def half_at(x, z, lift=-TH - 0.012):
    """How far the inside reaches to the front and back at x and height z."""
    w, up, dn, n = PROF(x)
    d = abs(z - CZ) / ((up if z > CZ else dn) + lift)
    return (w + lift) * max(0.0, 1 - d ** n) ** (1 / n)


# ----- curved plates -----
def lines(a, b, n, cuts=()):
    """n steps from a to b, that also stop at cuts."""
    p = [a + (b - a) * k / n for k in range(n + 1)]
    for c in cuts:
        k = min(range(len(p)), key=lambda i: abs(p[i] - c))
        if abs(p[k] - c) < 0.35 * abs(b - a) / n and 0 < k < len(p) - 1:
            p[k] = c
        elif min(abs(q - c) for q in p) > 1e-6:
            p.append(c)
            p.sort(reverse=b < a)
    return p


def grid(bm, O, I, hole=None, smooth=True, wrap=False):
    """A closed slab between two grids of points, with holes where hole(i, j) says so. wrap: the last column meets the first."""
    na, nb = len(O) - 1, len(O[0]) - 1
    mk = lambda P: [[bm.verts.new(p) for p in (row[:-1] if wrap else row)] for row in P]  # noqa: E731
    o, n = mk(O), mk(I)
    at = lambda P, i, j: P[i][j % nb if wrap else j]  # noqa: E731
    there = lambda i, j: 0 <= i < na and (wrap or 0 <= j < nb) and not (hole and hole(i, j % nb if wrap else j))  # noqa: E731
    fs = []
    for i in range(na):
        for j in range(nb):
            if not there(i, j):
                continue
            c = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            for P, order in ((o, c), (n, c[::-1])):
                f = bm.faces.new([at(P, *k) for k in order])
                f.smooth = smooth
                fs.append(f)
            for (di, dj), (p, q) in (((-1, 0), (c[0], c[3])), ((1, 0), (c[2], c[1])), ((0, -1), (c[1], c[0])), ((0, 1), (c[3], c[2]))):
                if not there(i + di, j + dj):
                    fs.append(bm.faces.new((at(o, *p), at(o, *q), at(n, *q), at(n, *p))))
    bmesh.ops.recalc_face_normals(bm, faces=fs)


def curved(name, m, surf, u, a, n, holes=(), th=TH, wrap=False, step=11.0, un=3, mc=0.0, edge=0.006):
    """A plate of a hull: surf over u = (u0, u1) and a = (a0, a1) degrees, n = (nu, na) cuts, holes as (u0, u1, a0, a1)."""
    (u0, u1), (a0, a1) = u, a
    ea = 0 if wrap else math.degrees(edge / max(0.3, (surf((u0 + u1) / 2, a0) - surf((u0 + u1) / 2, a0 + 90)).length / 1.4))
    f = Fine()
    for bm, (nu, na) in ((f.bm, n), (f.px.bm, (un, max(1, math.ceil(abs(a1 - a0) / step))))):
        U = lines(u0 + edge, u1 - edge, nu, [c for h in holes for c in h[:2]])
        A = lines(a0 + ea, a1 - ea, na, [c for h in holes for c in h[2:]])
        cut = lambda i, j: any(h[0] < (U[i] + U[i + 1]) / 2 < h[1] and h[2] < (A[j] + A[j + 1]) / 2 < h[3] for h in holes)  # noqa: B023, E731
        grid(bm, [[surf(x, w) for w in A] for x in U], [[surf(x, w, -th) for w in A] for x in U], cut, True, wrap)
    return part(name, m, f, mc)


def on(p, surf, u, a, force=False, mc=0.0, lift=0.0):
    """A screw on a curved plate."""
    return scr(p, surf(u, a, lift), normal(surf, u, a), force, mc)


def rim(q, surf, u0, u1, a0, a1, w=0.035, h=0.03, power=3.5, n=28, lift=0.0):
    """A frame round a window or a hatch, lying on the surface."""
    um, am, hu, ha = (u0 + u1) / 2, (a0 + a1) / 2, (u1 - u0) / 2, (a1 - a0) / 2
    r = (surf(um, am + 1) - surf(um, am - 1)).length / 2         # how much one degree is
    loops = []
    for k in range(n):
        t = 2 * PI * k / n
        c, s = math.cos(t), math.sin(t)
        e = (abs(c) ** power + abs(s) ** power) ** (-1 / power)
        row = []
        for d, l in ((-w * 0.4, -0.01), (-w * 0.4, h), (w * 0.6, h), (w * 0.6, -0.01)):
            row.append(surf(um + (hu + d) * e * c, am + (ha + d / r) * e * s, lift + l))
        loops.append(row)
    return K.looped(q, loops, False)


def pane(q, surf, u0, u1, a0, a1, lift=-0.05, n=(3, 3)):
    """A thin curved sheet: glass, or paint on the surface."""
    U, A = lines(u0, u1, n[0]), lines(a0, a1, n[1])
    vs = [[q.bm.verts.new(surf(x, w, lift)) for w in A] for x in U]
    out = surf((u0 + u1) / 2, (a0 + a1) / 2, 0.1) - surf((u0 + u1) / 2, (a0 + a1) / 2)
    for i in range(n[0]):
        for j in range(n[1]):
            f = q.bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
            f.normal_update()
            if f.normal.dot(out) < 0:
                f.normal_flip()
            f.smooth = True
    return q


def scales(q, surf, u, a, nu, na, size, lift=0.007, skip=None, pick=lambda i, j: True):
    """Rows of feathers like roof tiles, each a round flap that points to the tail."""
    for i in range(nu):
        for j in range(na):
            if not pick(i, j):
                continue
            uu = u[0] + (u[1] - u[0]) * (i + 0.5) / nu
            aa = a[0] + (a[1] - a[0]) * (j + (0.5 if i % 2 else 0.0) + 0.25) / na
            if skip and skip(uu, aa):
                continue
            hw = abs(a[1] - a[0]) / na * 0.46
            c = q.bm.verts.new(surf(uu, aa, lift))
            ring = [q.bm.verts.new(surf(uu + size * (0.35 - 1.0 * math.sin(PI * k / 6)) if 0 < k < 6 else uu + size * 0.35, aa + hw * math.cos(PI * k / 6), lift + (0.007 if 0 < k < 6 else -0.004))) for k in range(7)]
            for k in range(6):
                f = q.bm.faces.new((c, ring[k], ring[k + 1]))
                f.normal_update()
                if f.normal.dot(surf(uu, aa, 0.1) - surf(uu, aa)) < 0:
                    f.normal_flip()
    return q


def sheet_text(host, m, s, surf, u, a, h, depth=0.02, fat=0.004, spacing=1.05, flip=False):
    """Lettering that follows a curved plate: along u, upright. flip: for the side where u runs to the left."""
    q = K.letters(Shape(), s, Matrix.Identity(4), h, depth, fat, spacing, curve=1)
    r = (surf(u, a + 1) - surf(u, a - 1)).length / 2
    for v in q.bm.verts:
        x, y, z = v.co
        v.co = surf(u + (-x if flip else x), a + (y / r if flip else -y / r), z)
    return decal(deco(host, m, q))


# ----- flat things -----
def named(name):
    return bpy.data.objects[name]


def text(host, m, s, at, d, h, depth=0.012, fat=0.003, spacing=1.05, mc=0.0, fit=None):
    """Lettering on an upright face, or on any frame at; as much smaller as it takes to be no wider than fit."""
    fr = at if isinstance(at, Matrix) else facing(at, d)
    q = K.letters(Shape(), s, Matrix.Identity(4), h, depth, fat, spacing, curve=1 if h < 0.16 else 2)
    if fit:
        xs = [v.co.x for v in q.bm.verts]
        k = min(1.0, fit / max(1e-3, max(xs) - min(xs)))
        K.place(q, Matrix.Diagonal((k, k, 1, 1)))
    return decal(deco(host, m, K.place(q, fr), mc))


def stand(name, m, c, half, h, look, host=None, turn=0.0, mc=0.0, at=None, n=Z, more=()):
    """thing() that stands on something: c is the spot on its surface."""
    return K.thing(B, name, m, Vector(c) + Z * GAP, half, h, look, host, turn, mc, at, n, GAP, more)


def pipe(sh, pts, r, seg=8):
    """A long bent tube without the twists that Shape.tube() gets where a line turns past the vertical. r: one radius, or one per point."""
    rows, a = [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.orthogonal().normalized() if a is None else (a - t * a.dot(t)).normalized()
        b = t.cross(a)
        rr = r if isinstance(r, (int, float)) else r[i]
        rows.append([p + (a * math.cos(2 * PI * k / seg) + b * math.sin(2 * PI * k / seg)) * rr for k in range(seg)])
    return K.loft(sh, rows)


def tilt(o, a, ax='X'):
    """A turn of a degrees round a point."""
    return Matrix.Translation(o) @ Matrix.Rotation(math.radians(a), 4, ax) @ Matrix.Translation(-Vector(o))


def slab(name, m, outline, z0, z1, bev=0.012, step=None):
    """A flat plate on a plan outline [(x, y), ...]; step: cut into strips, for the baked shading."""
    f = Fine()
    f.px.prism([V(x, y, z0) for x, y in outline], Z * (z1 - z0))
    f.look(lambda q: q.prism([V(x, y, z0) for x, y in outline], Z * (z1 - z0), bev))
    if step:
        xs, ys = [p[0] for p in outline], [p[1] for p in outline]
        for ax, lo, hi in ((0, min(xs), max(xs)), (1, min(ys), max(ys))):
            for k in range(1, max(1, round((hi - lo) / step))):
                co = V(0, 0, 0)
                co[ax] = lo + (hi - lo) * k / max(1, round((hi - lo) / step))
                no = V(0, 0, 0)
                no[ax] = 1
                bmesh.ops.bisect_plane(f.bm, geom=list(f.bm.verts) + list(f.bm.edges) + list(f.bm.faces), dist=1e-5, plane_co=co, plane_no=no)
    return part(name, m, f)


def flat(q, outline, z):
    """Paint: one thin polygon that faces up."""
    f = q.bm.faces.new([q.bm.verts.new(V(x, y, z)) for x, y in outline])
    f.normal_update()
    if f.normal.z < 0:
        f.normal_flip()
    return q


# ===================================================================== who is there =====================================================================
DOWN = ((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4))


class Who:
    """What dress functions draw with: the part, its scale and the frames of its body and its head."""

    def __init__(self, p, g, body, head):
        self.p, self.g, self.body, self.head = p, g, body, head

    def on(self, m, fn, fr=None, paint=False, mc=0.0):
        q = Shape()
        fn(q)
        o = deco(self.p, m, K.place(q, self.g @ (fr or self.body)), mc)
        return decal(o) if paint else o

    def hat(self, m, fn):
        return self.on(m, fn, self.head)


def body(p, g, coat, legs='denim', skin='skin', hair='hair', style='short', arms=DOWN, nod=0.0, tip=0.0, lean=0.0, eyes='open', mouth=None, pose='stand', feet='black', dress=None):
    """Somebody 0.72 high, drawn on part p in the frame g (feet on the ground, or hips on the seat at z 0.2 when sitting), looking to -y. nod: the head
    forward, tip: to the side, lean: the whole upper body back, in degrees; eyes: 'open' or 'shut'; mouth: None, 'o' or 'smile'; pose: 'stand', 'sit' or
    'float' (nothing below the hips)."""
    up = tilt(V(0, 0, 0.22), -lean)
    head = up @ tilt(V(0, 0.01, 0.53), nod) @ tilt(V(0, 0.01, 0.53), tip, 'Y')
    w = Who(p, g, up, head)
    S = (-1, 1)
    w.on(coat, lambda q: K.blend(q, [(V(0, 0, 0.36), (0.125, 0.1, 0.17)), (V(0, 0, 0.47), (0.12, 0.085, 0.07))], 0.058))

    def sleeves(q):
        for s, a in zip(S, arms):
            u, v = V(s * 0.105, 0, 0.485), V(*a)
            e = (u + v) / 2 + V(s * 0.035, 0.03, -0.035)
            q.tube(*K.flowing([u, e, u * 0.1 + v * 0.9], [0.046, 0.041, 0.035], 2), seg=6)
    w.on(coat, sleeves)
    w.on(skin, lambda q: [q.blob(V(*a), (0.032,) * 3, seg=7, rings=5) for a in arms])
    w.on(skin, lambda q: q.blob(V(0, -0.005, 0.62), (0.08, 0.082, 0.09), seg=12, rings=8).blob(V(0, -0.088, 0.61), (0.018, 0.02, 0.02), seg=7, rings=5).cyl(V(0, 0, 0.53), 0.034, 0.06, seg=7), head)
    if eyes == 'open':
        w.on('black', lambda q: [q.blob(V(s * 0.03, -0.079, 0.637), (0.0095, 0.008, 0.013), seg=6, rings=4) for s in S], head)
    else:
        w.on('black', lambda q: [q.box(V(s * 0.03 - 0.015, -0.086, 0.627), V(s * 0.03 + 0.015, -0.076, 0.633), 0) for s in S], head)
    if mouth == 'o':
        w.on('black', lambda q: q.blob(V(0, -0.078, 0.572), (0.019, 0.01, 0.017), seg=9, rings=5), head)
    elif mouth == 'smile':
        w.on('black', lambda q: q.tube([V(-0.022, -0.078, 0.583), V(0, -0.08, 0.574), V(0.022, -0.078, 0.583)], [0.004] * 3, seg=4), head)
    if hair:
        def locks(q):
            q.blob(V(0, 0.018, 0.655), (0.087, 0.081, 0.073), seg=10, rings=6)
            if style == 'tails':
                for s in S:
                    q.tube([V(s * 0.08, 0.03, 0.66), V(s * 0.125, 0.04, 0.62), V(s * 0.12, 0.05, 0.53)], [0.022, 0.03, 0.008], seg=7)
            if style == 'long':
                q.blob(V(0, 0.05, 0.57), (0.081, 0.05, 0.12), seg=10, rings=7)
            if style == 'bun':
                q.blob(V(0, 0.05, 0.735), (0.042, 0.042, 0.038), seg=9, rings=6)
        w.on(hair, locks, head)
    if pose == 'stand':
        w.on(legs, lambda q: [q.tube([V(s * 0.055, 0, 0.0), V(s * 0.06, 0, 0.27)], [0.052, 0.062], seg=9) for s in S], Matrix.Identity(4))
        w.on(feet, lambda q: [q.blob(V(s * 0.056, -0.025, 0.022), (0.05, 0.08, 0.03), seg=8, rings=5) for s in S], Matrix.Identity(4))
    elif pose == 'sit':
        w.on(legs, lambda q: [q.tube([V(s * 0.055, 0.02, 0.25), V(s * 0.062, -0.2, 0.26), V(s * 0.062, -0.235, 0.22), V(s * 0.06, -0.235, 0.03)], [0.064, 0.057, 0.054, 0.046], seg=8) for s in S], Matrix.Identity(4))
        w.on(feet, lambda q: [q.blob(V(s * 0.06, -0.265, 0.02), (0.045, 0.075, 0.03), seg=8, rings=5) for s in S], Matrix.Identity(4))
    if dress:
        dress(w)
    return w


def folk(name, coat, c, turn, h=0.66, host=None, mc=0.0, force=True, hide=True, half=0.17, screw=True, **k):
    """Somebody: a part with a screw on the head, and a hidden one under the feet in host. c is the spot on the floor."""
    s = h / 0.72
    c = Vector(c) + Z * GAP
    g = at_(c, turn, s)
    f = Fine()
    f.px.box(V(-half, -half, 0), V(half, half, 0.735 * s), 0, at_(c, turn))
    f.look(lambda q: K.into(q, lambda t: t.blob(V(0, 0, 0.3), (0.08, 0.07, 0.08), seg=8, rings=5), g))
    p = part(name, coat, f, mc)
    w = body(p, g, coat, **k)
    if screw:
        top = w.g @ w.head @ V(0, 0.012, 0.736)
        top.z = max(top.z, c.z + 0.736 * s)
        scr(p, top, Z, force, mc)
    if hide and host is not None:
        anchor(host, c - Z * GAP, Z, mc)
    return p, w


def cap(m, band=None, peak=True):
    def go(w):
        w.hat(m, lambda q: q.cyl(V(0, 0.005, 0.712), 0.1, 0.055, seg=18) and (q.blob(V(0, -0.075, 0.69), (0.075, 0.05, 0.012), seg=12, rings=5) if peak else q))
        if band:
            w.hat(band, lambda q: q.cyl(V(0, 0.005, 0.692), 0.102, 0.016, seg=18))
    return go


def brim(m, band=None, r=0.14, hh=0.055):
    """A hat with a brim."""
    def go(w):
        w.hat(m, lambda q: q.cyl(V(0, 0.005, 0.688), r, 0.014, seg=20).cyl(V(0, 0.005, 0.69 + hh / 2), 0.084, hh, seg=18, r2=0.076))
        if band:
            w.hat(band, lambda q: q.cyl(V(0, 0.005, 0.704), 0.0865, 0.018, seg=18))
    return go


def nightcap(m='c_blue', tip='paint'):
    def go(w):
        w.hat(m, lambda q: q.tube(*K.flowing([V(0, 0.01, 0.665), V(0, 0.02, 0.73), V(0.06, 0.04, 0.755), V(0.14, 0.05, 0.69)], [0.092, 0.07, 0.042, 0.014], 3), seg=10))
        w.hat(tip, lambda q: q.blob(V(0.145, 0.05, 0.675), (0.028,) * 3, seg=8, rings=6))
    return go


def both(*fns):
    def go(w):
        for f in fns:
            f(w)
    return go


# ----- small animals, drawn round the origin, looking to -y; d is a deco() of thing() or den(), fr a place in its frame -----
def draw(d, fr):
    return lambda m, fn, paint=False: d(m, lambda q: K.into(q, fn, fr), paint)


def mouse(d, fr, m='mouse', arms=((-0.06, -0.06, 0.09), (0.06, -0.06, 0.09)), eyes=True):
    """0.25 high, sitting up."""
    t = draw(d, fr)
    t(m, lambda q: K.blend(q, [(V(0, 0.01, 0.065), (0.056, 0.05, 0.068)), (V(0, -0.02, 0.165), (0.045, 0.052, 0.042))], 0.032).tube(*K.flowing([V(0, 0.05, 0.03), V(0.06, 0.09, 0.02), V(0.11, 0.05, 0.02)], [0.01, 0.008, 0.003], 3), seg=5))
    t(m, lambda q: [q.tube([V(s * 0.035, -0.01, 0.105), V(*a)], [0.017, 0.013], seg=6) for s, a in zip((-1, 1), arms)])
    t('pink', lambda q: [q.cyl(V(e * 0.047, 0.005, 0.215), 0.034, 0.012, axis=Y, seg=12) for e in (-1, 1)] and q.blob(V(0, -0.074, 0.165), (0.01,) * 3, seg=6, rings=4))
    t('black', lambda q: [q.blob(V(e * 0.019, -0.062, 0.18), (0.0075,) * 3, seg=6, rings=4) if eyes else q.box(V(e * 0.019 - 0.01, -0.07, 0.176), V(e * 0.019 + 0.01, -0.06, 0.18), 0) for e in (-1, 1)])
    return t


# ----- the Martians from the rover (rover.py) -----
HANDS = ((-0.24, -0.12, 0.2), (0.24, -0.12, 0.2))
SKIN = [(0.0, 0.03), (0.1, 0.03), (0.15, 0.075), (0.168, 0.16), (0.158, 0.26), (0.138, 0.36), (0.12, 0.44), (0.085, 0.505), (0.04, 0.533), (0.0, 0.54)]


def ears(q, s):
    q.tube([V(s * 0.07, 0, 0.49), V(s * 0.12, -0.01, 0.58), V(s * 0.17, -0.03, 0.63)], [0.016, 0.013, 0.011], seg=5).blob(V(s * 0.178, -0.033, 0.638), (0.032,) * 3, seg=8, rings=6)


def martian_body(q, hands=HANDS, legs=True):
    """A pear with two feelers, two arms and two flat feet, looking to -y: 0.54 high."""
    q.lathe(SKIN, seg=18)
    for s, h in zip((-1, 1), hands):
        ears(q, s)
        h = V(*h)
        o = V(s * 0.13, -0.01, 0.29)
        q.tube([o, (o + h) / 2 + V(s * 0.035, 0.015, -0.025), h], [0.028, 0.024, 0.021], seg=6).blob(h, (0.033,) * 3, seg=7, rings=5)
        if legs:
            q.blob(V(s * 0.08, -0.045, 0.022), (0.06, 0.09, 0.024), seg=9, rings=5)


def martian_face(d, eyes=1, mouth='smile', lid=None):
    """eyes: one big one, two on the feelers' side, or three in a row. lid: material of a half-shut eyelid."""
    at = {1: ((0, 0.37, 0.092),), 2: ((-0.062, 0.385, 0.062), (0.062, 0.385, 0.062)), 3: ((-0.082, 0.365, 0.046), (0, 0.4, 0.056), (0.082, 0.365, 0.046))}[eyes]
    y = lambda x, z: -math.sqrt(max(0.0, 0.135 ** 2 - x * x))  # noqa: E731
    d('white', lambda q: [q.blob(V(x, y(x, z) + 0.012, z), (r, r * 0.6, r), seg=12, rings=8) for x, z, r in at])
    d('black', lambda q: [q.blob(V(x * 0.9, y(x, z) + 0.012 - r * 0.52, z - r * 0.05), (r * 0.46, r * 0.16, r * 0.52), seg=8, rings=6) for x, z, r in at])
    if lid:
        d(lid, lambda q: [q.blob(V(x, y(x, z) + 0.01, z + r * 0.5), (r * 1.08, r * 0.7, r * 0.66), seg=10, rings=6) for x, z, r in at])
    zm = 0.262
    if mouth == 'smile':
        d('black', lambda q: q.tube([V(-0.05, -0.147, zm), V(0, -0.162, zm - 0.022), V(0.05, -0.147, zm)], [0.007] * 3, seg=4))
    elif mouth == 'o':
        d('black', lambda q: q.blob(V(0, -0.148, zm - 0.01), (0.024, 0.014, 0.03), seg=8, rings=6))
    elif mouth == 'angry':
        d('black', lambda q: q.blob(V(0, -0.147, zm - 0.012), (0.06, 0.016, 0.034), seg=10, rings=6))
        d('white', lambda q: q.box(V(-0.036, -0.166, zm - 0.004), V(0.036, -0.15, zm + 0.01), 0.002))
        d('black', lambda q: [K.bar(q, V(s * 0.095, -0.15, 0.49), V(s * 0.02, -0.165, 0.455), 0.016, 0.02) for s in (-1, 1)])
    elif mouth == 'flat':
        d('black', lambda q: q.tube([V(-0.04, -0.152, zm - 0.01), V(0.04, -0.152, zm - 0.01)], [0.007] * 2, seg=4))


TOP = {None: 0.54, 'cap': 0.6, 'chef': 0.7, 'beret': 0.585, 'helmet': 0.6, 'hair': 0.575, 'bow': 0.54}


def hat(d, kind, m='red'):
    if kind == 'cap':
        d(m, lambda q: q.lathe([(0.112, 0.47), (0.118, 0.52), (0.09, 0.585), (0.0, 0.6)], seg=14).box(V(-0.075, -0.21, 0.47), V(0.075, -0.09, 0.487), 0.006))
    elif kind == 'chef':
        d('white', lambda q: q.cyl(V(0, 0, 0.54), 0.092, 0.11, seg=14).blob(V(0, 0, 0.64), (0.14, 0.14, 0.062), seg=14, rings=7))
    elif kind == 'beret':
        d(m, lambda q: q.blob(V(0.02, 0, 0.53), (0.15, 0.14, 0.055), seg=14, rings=7))
    elif kind == 'helmet':
        d(m, lambda q: q.lathe([(0.15, 0.462), (0.15, 0.474), (0.12, 0.48), (0.11, 0.55), (0.06, 0.595), (0.0, 0.6)], seg=16))
    elif kind == 'hair':
        d(m, lambda q: [q.blob(V(0.07 * math.cos(a), 0.02 + 0.07 * math.sin(a), 0.5), (0.055,) * 3, seg=8, rings=6) for a in span(0, 2 * PI, 6)[:-1]] + [q.blob(V(0, 0.02, 0.535), (0.055, 0.055, 0.045), seg=8, rings=6)])


def martian(name, c, turn=0.0, m='mars', eyes=1, mouth='smile', kind=None, hm='red', hands=HANDS, host=None, mc=0.0, size=1.0, extra=None, lid=None, top=None, legs=True, spots=True, hide=True):
    """A Martian as a part, with its screw on top of its head or hat."""
    k = Matrix.Scale(size, 4)
    p, d0 = stand(name, m, c, (0.168, 0.168), (top or TOP[kind]) * size, lambda q: K.into(q, lambda s: martian_body(s, hands, legs), k), host if hide else None, turn, mc)
    d = lambda m2, fn, paint=False: d0(m2, lambda q: K.into(q, fn, k), paint)  # noqa: E731
    dress(d, eyes, mouth, kind, hm, lid, spots, extra)
    return p, d


def dress(d, eyes, mouth, kind, hm, lid, spots, extra):
    martian_face(d, eyes, mouth, lid)
    hat(d, kind, hm)
    if spots:
        d('mars_c', lambda q: [q.blob(V(math.sin(a) * r, math.cos(a) * r, z), (0.03, 0.03, 0.026), seg=7, rings=5) for a, r, z in ((0.5, 0.15, 0.2), (-0.7, 0.14, 0.27), (0.1, 0.125, 0.36), (1.25, 0.147, 0.28), (-1.4, 0.15, 0.17))])
    if extra:
        extra(d)


# ===================================================================== the ship: its hull =====================================================================
LA = 128                                    # degrees from the top where the belly begins
FLOOR = {}                                  # (level, room) -> part; rooms 0 aft, 1 middle, 2 fore
BELLY, TOPS, HEAD = [], [], {}
ROOM = [(XB[i] + 0.075, XB[i + 1] - 0.075) for i in range(3)]


def side_plates():
    wins = ((-1.3, -0.68), (0.06, 0.76), (1.42, 2.04))
    for i in range(3):
        x0, x1 = XS[i], XS[i + 1]
        p = curved('top_plate', 'hull', hull, (x0, x1), (-34, 34), (6, 6))
        TOPS.append(p)
        on(p, hull, x0 + (0.25 if i else 0.5), 25, True)
        on(p, hull, x1 - 0.36, -25, False, 0.2)
        q = Shape()
        scales(q, hull, (x0 + 0.1, x1 - 0.12), (-34, 34), 5, 5, 0.17, skip=lambda x, a: abs(a) < 13)
        deco(p, 'hull_b', q)
        for s in (1, -1):
            w = wins[i]
            hole = (w[0], w[1], *sorted((s * 52, s * 77)))
            p = curved('upper_plate', 'hull', hull, (x0, x1), tuple(sorted((s * 34, s * 90))), (6, 7), [hole], un=5 if not i else 3)
            on(p, hull, x0 + (0.18 if i else 0.32), s * (81 if i else 79), True)
            on(p, hull, x1 - 0.1, s * 46, False, 0.1)
            q = Shape()
            rim(q, hull, *hole, 0.065, 0.035, 6)
            deco(p, 'trim', q)
            q = Shape()
            pane(q, hull, *hole, -0.08, (2, 3))
            deco(p, 'glass', q)
            q = Shape()
            scales(q, hull, (x0 + 0.1, x1 - 0.12), (s * 34, s * 48), 5, 1, 0.17)
            deco(p, 'hull_b', q)
            gate = i == 1
            hole = (-0.03, 0.8, *sorted((s * 97, s * 124.5)))
            p = curved('gate' if gate else 'lower_plate', 'belly', hull, (x0, x1), tuple(sorted((s * 90, s * LA))), (6, 5), [hole] if gate else ())
            for x, a, mc in (((-1.7, 104, 0.0), (-1.1, 121, 0.15)), ((-0.28, 103, 0.0),), ((2.16, 122, 0.0), (1.1, 100, 0.15)))[i]:
                on(p, hull, x, s * a, not mc, mc)
            q = Shape()
            for a in (92.0, 93.6):
                pane(q, hull, x0 + 0.01, x1 - 0.01, s * a, s * (a + (1.0 if a < 93 else 0.5)), 0.006, (6, 1))
            deco(p, 'feather_b', q)
            if gate:
                q = Shape()
                rim(q, hull, *hole, 0.06, 0.05, 7)
                deco(p, 'trim', q)
            else:
                q, g = Shape(), Shape()
                for x in ((-1.32, -0.86) if i == 0 else (1.4, 1.7, 2.0)):
                    h = (x - 0.1, x + 0.1, *sorted((s * 108, s * 115.5)))
                    rim(q, hull, *h, 0.035, 0.03, 2, 14)
                    pane(g, hull, h[0] + 0.02, h[1] - 0.02, h[2] + 0.8, h[3] - 0.8, 0.012, (1, 1))
                deco(p, 'trim', q)
                deco(p, 'glass_d', g)
                if i == 2:
                    sheet_text(p, 'throat', 'KOLIBRIE', hull, 1.52, s * 100, 0.15, 0.018, 0.006, 1.05, s < 0)
        bay = (-0.02, 0.72, 160, 200)
        p = curved('belly_plate', 'belly', hull, (x0, x1), (LA, 360 - LA), (5, 8), [bay] if i == 1 else ())
        BELLY.append(p)
        for x, a, mc in ((x0 + 0.2, 143, 0.0), (x1 - 0.2, 217, 0.0), (x0 + 0.42, 215, 0.3), (x1 - 0.42, 145, 0.5)):
            on(p, hull, x, a, not mc and a < 200, mc)
        q = Shape()
        for x in (x0 + 0.05, x1 - 0.05):
            pane(q, hull, x - 0.018, x + 0.018, LA + 3, 357 - LA, 0.008, (1, 10))
        for k in range(3):
            if i != 1:
                pane(q, hull, x0 + 0.42 + 0.2 * k, x0 + 0.5 + 0.2 * k, 172, 188, 0.008, (1, 2))
        deco(p, 'frame', q)
        if i == 1:
            q = Shape()
            rim(q, hull, *bay, 0.05, 0.045, 8)
            deco(p, 'trim', q)
            q = Shape()                 # its doors hang open
            for s in S2:
                e = [hull(x, 180 + s * 20, 0.02) for x in (bay[0], bay[1])]
                q.prism([e[0], e[1], e[1] + V(0, -s * 0.12, -0.3), e[0] + V(0, -s * 0.12, -0.3)], V(0, -s * 0.03, 0))
            deco(p, 'belly', q)


def bulkheads():
    for i, x in enumerate(XB):
        z0, z1 = 1.52 if i in (1, 2) else 1.8, 4.2 if i in (1, 2) else 3.86
        zs = [F0 + 0.005, 2.7, F1 + 0.005, 3.75]
        while half_at(x, z0) < 0.36:
            z0 += 0.02
        while half_at(x, z1) < 0.36:
            z1 -= 0.02
        zs = sorted([z for z in zs + [2.3, 3.4] if z0 + 0.03 < z < z1 - 0.03] + [z0, z1])
        doors = {0: (), 1: ((F0, 2.7), (F1, 3.75)), 2: ((F0, 2.7), (F1, 3.75)), 3: ((F1, 3.75),)}[i]
        row = lambda z: [-half_at(x, z), -0.24, 0.24, half_at(x, z)]  # noqa: B023, E731
        f = Fine()
        for bm in (f.bm, f.px.bm):
            grid(bm, [[V(x + 0.065, y, z) for y in row(z)] for z in zs], [[V(x - 0.065, y, z) for y in row(z)] for z in zs], lambda a, b: b == 1 and any(lo < (zs[a] + zs[a + 1]) / 2 < hi for lo, hi in doors), False)  # noqa: B023
        p = part('bulkhead', 'frame', f)
        for a, mc in ((48, 0.0), (-60, 0.0), (112, 0.25), (-112, 0.4)):
            at = hull(x, a, -TH - (0.013 if i < 3 else 0.002))
            anchor(p, at, normal(hull, x, a), mc)
        q = Shape()
        for lo, hi in doors:
            for s in (-1, 1):
                for dx in S2:
                    sb(q, *sorted((x + dx * 0.055, x + dx * 0.078)), *sorted((s * 0.24, s * 0.29)), lo + 0.01, hi + 0.05)
            for dx in S2:
                sb(q, *sorted((x + dx * 0.055, x + dx * 0.078)), -0.24, 0.24, hi, hi + 0.05)
        if doors:
            deco(p, 'trim', q)


def floors():
    for lv, z in ((0, F0), (1, F1)):
        for r in range(3):
            if lv and not r:
                continue
            a, b = ROOM[r]
            xs = span(a, b, 6)
            h = [half_at(x, z - (FT if not lv else 0)) - 0.004 for x in xs]
            p = slab(('lower', 'upper')[lv] + '_floor', 'floor', [(x, -k) for x, k in zip(xs, h)] + [(x, k) for x, k in zip(reversed(xs), reversed(h))], z - FT, z, 0.008, 0.42)
            FLOOR[lv, r] = p
            q = Shape()
            K.joints(q, a + 0.01, b - 0.01, -min(h) + 0.02, min(h) - 0.02, z, 0.4, 0.4, 0.006)
            decal(deco(p, 'floor_b', q))


def head():
    a0, a1 = 2.36, 2.9
    for nm, (b0, b1) in (('collar', (-90, 90)), ('collar_low', (90, 270))):
        p = curved(nm, 'hull' if nm == 'collar' else 'throat', hull, (a0, a1), (b0, b1), (3, 14))
        for a, mc in (((b0 + 26), 0.0), ((b1 - 26), 0.0)):
            on(p, hull, 2.76, a, a < b0 + 30, mc)
        q = Shape()
        if nm == 'collar':
            scales(q, hull, (a0 + 0.08, a1 - 0.08), (-90, 90), 2, 13, 0.17, skip=lambda x, a: abs(abs(a) - 64) < 9 and x > 2.6)
            deco(p, 'hull_b', q)
        else:
            scales(q, hull, (a0 + 0.08, a1 - 0.08), (90, 270), 2, 13, 0.17, skip=lambda x, a: abs(abs(a - 180) - 64) < 9 and x > 2.6)
            deco(p, 'feather_b', q)
        HEAD[nm] = p
    p = HEAD['canopy'] = curved('canopy', 'glass', hull, (2.9, 4.02), (-70, 70), (6, 12), step=17, un=3)
    q = Shape()
    for x in (2.93, 3.42, 3.99):
        K.loft(q, [[hull(x + dx, a, dl) for dx, dl in ((-0.028, 0.02), (0.028, 0.02), (0.028, -TH - 0.004), (-0.028, -TH - 0.004))] for a in span(-69.5, 69.5, 16)])
    for a in (-67.5, 0, 67.5):
        d = 2.2
        K.loft(q, [[hull(x, a + da, dl) for da, dl in ((-d, 0.02), (d, 0.02), (d, -TH - 0.004), (-d, -TH - 0.004))] for x in span(2.91, 4.01, 7)])
    deco(p, 'hull', q)
    on(p, hull, 3.42, 0, True, lift=0.02)
    on(p, hull, 3.97, 44, False, 0.2, lift=0.02)
    on(p, hull, 3.97, -44, False, 0.4, lift=0.02)
    for s in (1, -1):
        p = curved('throat', 'throat', hull, (2.9, 4.02), tuple(sorted((s * 70, s * 180))), (6, 10), un=3)
        HEAD['throat', s] = p
        on(p, hull, 3.3, s * 114, True)
        on(p, hull, 3.78, s * 130, False, 0.2)
        on(p, hull, 3.05, s * 160, False, 0.4)
        q = Shape()
        scales(q, hull, (3.02, 3.95), (s * 104, s * 178), 4, 6, 0.17, skip=lambda x, a: any(math.hypot(x - u, (a - s * w) / 60) < 0.16 for u, w in ((3.3, 114), (3.78, 130), (3.05, 160))))
        deco(p, 'feather_b', q)
        # an eye, with a holiday lid
        o, n = hull(3.52, s * 84), normal(hull, 3.52, s * 84)
        fr = K.frame(o, X * s, n.cross(X * s) if n.cross(X * s).z > 0 else -n.cross(X * s), n)
        w, k, h = Shape(), Shape(), Shape()
        w.cyl(V(0, 0, 0.0), 0.235, 0.06, seg=24, bev=0.01)
        k.cyl(V(0.03 * s, -0.035, 0.035), 0.13, 0.02, seg=20)
        h.prism([V(0.25 * math.cos(t), 0.25 * math.sin(t), -0.02) for t in span(math.radians(8), math.radians(172), 12)], V(0, 0, 0.085))
        for q, m in ((w, 'white'), (k, 'black'), (h, 'hull')):
            deco(p, m, K.place(q, fr))
        q = Shape()
        q.cyl(V(0.075 * s, 0.0, 0.05), 0.032, 0.012, seg=10)
        deco(p, 'white', K.place(q, fr))
    f = Fine()
    K.turned(f, [(PROF(4.035)[0] - 0.02, 4.035), (0.36, 4.12), (0.25, 4.3), (0.16, 4.34)], V(0, 0, CZ), axis=X, seg=24, coarse=16)
    p = HEAD['nose'] = part('nose', 'beak_m', f)
    scr(p, V(4.14, -0.34, CZ), V(0.55, -1, 0), True)
    scr(p, V(4.14, 0.34, CZ), V(0.55, 1, 0), False, 0.3)
    anchor(p, V(4.34, 0, CZ), X)
    # the beak, with a beach ball it met on the way
    f = Fine()
    K.turned(f, [(0.17, 4.347), (0.18, 4.4), (0.115, 4.62), (0.08, 4.95), (0.055, 5.35), (0.012, 5.72)], V(0, 0, CZ), axis=X, seg=16, coarse=10)
    p = part('beak', 'beak_m', f)
    q = Shape()
    q.tube([V(4.4, -0.17, CZ), V(4.6, -0.115, CZ), V(4.85, -0.07, CZ)], [0.012, 0.01, 0.006], seg=5)
    q.tube([V(4.4, 0.17, CZ), V(4.6, 0.115, CZ), V(4.85, 0.07, CZ)], [0.012, 0.01, 0.006], seg=5)
    deco(p, 'steel', q)
    scr(p, V(4.78, 0, CZ + 0.1), V(0.35, 0, 1), True)
    scr(p, V(4.78, 0, CZ - 0.1), V(0.35, 0, -1), False, 0.3)
    bc, br = V(5.27, 0, CZ), 0.33
    for f in (Fine(),):
        f.px.blob(bc, (br,) * 3, 12, 8)
        ax = tilt(bc, 24, 'Y') @ tilt(bc, 30)
        f.look(lambda q: ball(q, bc, br, ax, 0))
        p = part('beach_ball', 'white', f)
        for j, m in enumerate(('red', 'yellow', 'blue')):
            q = Shape()
            ball(q, bc, br, ax, j + 1)
            deco(p, m, q)
        q = Shape()
        q.blob(ax @ (bc + Z * br), (0.05, 0.05, 0.02), seg=10, rings=5)
        for t in span(0, 2 * PI, 7)[:-1]:          # it's losing air
            u = V(0, math.cos(t), math.sin(t))
            q.tube([bc + X * (br - 0.02) + u * 0.09, bc + X * (br + 0.07) + u * 0.14], [0.012, 0.004], seg=4)
        deco(p, 'white', q)
        scr(p, bc + V(0, -0.6, 0.8) * br, V(0, -0.6, 0.8), True)
        scr(p, bc + V(0, 0.8, -0.6) * br, V(0, 0.8, -0.6), False, 0.35)
    # the floor of the bridge
    xs = span(2.68, 3.74, 6)
    h = [half_at(x, HF - FT) - 0.02 for x in xs]
    p = slab('bridge_floor', 'floor', [(x, -k) for x, k in zip(xs, h)] + [(x, k) for x, k in zip(reversed(xs), reversed(h))], HF - FT, HF, 0.008, 0.42)
    HEAD['floor'] = p


def ball(q, c, r, fr, k, n=8):
    """A quarter of the stripes of a beach ball: k 0 is the whole ball, 1 to 3 a coloured slice that lies over it."""
    if k == 0:
        q.blob(c, (r,) * 3, seg=18, rings=10)
        return q
    a0 = 2 * PI * (k - 1) / 3
    rows = [[fr @ (c + V(math.cos(a0 + PI / 3 * j / 3) * math.cos(b), math.sin(a0 + PI / 3 * j / 3) * math.cos(b), math.sin(b)) * (r + 0.006)) for b in span(-1.4, 1.4, n)] for j in range(4)]
    vs = [[q.bm.verts.new(p) for p in row] for row in rows]
    for j in range(3):
        for i in range(n):
            f = q.bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]))
            f.smooth = True
            f.normal_update()
            if f.normal.dot(vs[j][i].co - c) < 0:
                f.normal_flip()
    return q


# ===================================================================== the tail and the engines =====================================================================
def blade(name, m, fr, L, w, th=0.13, tip='feather_b', bars=True):
    """A tail feather: its root at fr's origin, fr's x along it, y across, z out of its face."""
    pts = [(0.0, -0.5), (0.35, -0.72), (0.8, -0.98), (0.93, -0.8), (1.0, -0.35), (1.0, 0.1), (0.93, 0.6), (0.8, 0.88), (0.35, 0.72), (0.0, 0.5)]
    out = [fr @ V(x * L, y * w / 2, -th / 2) for x, y in pts]
    n = fr.to_3x3() @ Z
    f = Fine()
    f.px.prism(out, n * th)
    f.look(lambda q: q.prism(out, n * th, 0.025))
    p = part(name, m, f)
    for s in S2:
        q = Shape()
        g = fr @ Matrix.Translation(V(0, 0, s * (th / 2 + 0.004)))
        q.prism([g @ V(x * L, y * w / 2 * 0.86, -0.004) for x, y in ((0.74, -0.93), (0.82, -0.98), (0.93, -0.82), (0.99, -0.35), (0.99, 0.1), (0.93, 0.62), (0.82, 0.9), (0.74, 0.85))], n * 0.01)
        deco(p, tip, q)
        q = Shape()
        q.box(V(0.02, -0.02, -0.004), V(L * 0.72, 0.02, 0.012), 0, g)
        for k in range(5):
            for e in S2:
                q.prism([g @ V(L * (0.12 + 0.12 * k), e * 0.02, 0.0), g @ V(L * (0.15 + 0.12 * k), e * 0.02, 0.0), g @ V(L * (0.235 + 0.12 * k), e * w * 0.36, 0.0), g @ V(L * (0.205 + 0.12 * k), e * w * 0.36, 0.0)], n * 0.008)
        deco(p, 'hull_b', q)
    return p


TAILCAP = []


def tail():
    x0, x1 = -2.5, -1.87
    for nm, (b0, b1) in (('tail_top', (-90, 90)), ('tail_low', (90, 270))):
        p = curved(nm, 'hull' if nm == 'tail_top' else 'belly', hull, (x0, x1), (b0, b1), (4, 14), un=2)
        HEAD[nm] = p
        for a, mc in ((b0 + 35, 0.0), (b1 - 35, 0.1)):
            on(p, hull, -2.04, a, not mc, mc)
        if nm == 'tail_top':
            q = Shape()
            scales(q, hull, (x0 + 0.1, x1 - 0.1), (-90, 90), 2, 11, 0.17, skip=lambda x, a: abs(abs(a) - 55) < 9 or abs(a) < 40)
            deco(p, 'hull_b', q)
    f = Fine()
    K.turned(f, [(0.3, -2.8), (0.44, -2.75), (0.505, -2.6), (0.49, -2.51)], V(0, 0, CZ), axis=X, seg=24, coarse=14)
    p = part('tail_cap', 'throat', f)
    TAILCAP.append(p)
    scr(p, V(-2.8, 0, CZ + 0.14), -X, True)
    q = Shape()
    K.torus(q, V(-2.62, 0, CZ), 0.505, 0.03, axis=X, seg=24, ring=6)
    deco(p, 'trim', q)
    text(p, 'white', '80', V(-2.802, 0, CZ - 0.08), -X, 0.22, 0.01, 0.004)
    # a forked tail, as a hummingbird has
    for s, root, d, L in ((-1, V(-1.86, -0.34, 3.93), V(-1, -0.42, 0.62), 1.75), (1, V(-1.86, 0.34, 3.93), V(-1, 0.42, 0.62), 1.75), (0, V(-1.78, 0, 4.1), V(-1, 0, 0.95), 1.15)):
        ex = d.normalized()
        n = V(ex.z * 0.9, -s * 0.5 if s else 0, -ex.x)
        n = (n - ex * n.dot(ex)).normalized() if s else (Z - ex * ex.z).normalized()
        fr = K.frame(root, ex, n.cross(ex), n)
        p = blade('tail_feather', 'feather' if s else 'hull', fr, L, 0.62 if s else 0.5)
        scr(p, fr @ V(0.3 if s else 0.5, 0.12, 0.065), n, True)
        scr(p, fr @ V(L * (0.66 if s else 0.92), -0.1, 0.065), n, False, 0.2)
        if s:
            scr(p, fr @ V(L * 0.5, 0.1, -0.065), -n, False, 0.35)
    # the engines: their pilot light is on
    for s in S2:
        c = V(-1.62, s * 1.72, 4.08)
        f = Fine()
        K.turned(f, [(0.3, -0.62), (0.36, -0.5), (0.4, 0.0), (0.4, 0.3), (0.36, 0.45)], c, axis=X, seg=24, coarse=14)
        f.look(lambda q: q.prism([V(-1.84, s * 0.93, 3.62), V(-1.3, s * 1.12, 3.62), V(-1.4, s * 1.5, 3.88), V(-1.84, s * 1.5, 3.88)], Z * 0.12, 0.01))  # noqa: B023
        p = part('engine', 'engine', f)
        q = Shape()
        for x in (-0.38, 0.32):
            K.hoop(q, [(0.385, x - 0.03), (0.41, x - 0.025), (0.41, x + 0.025), (0.385, x + 0.03)], c, axis=X, seg=24)
        deco(p, 'feather_b', q)
        text(p, 'dark', 'WAAKVLAM', K.frame(c + V(-0.03, s * 0.397, -0.06), X * -s, Z, Y * s), None, 0.14, 0.03, 0.004, fit=0.6)
        scr(p, c + V(0, 0, 0.41), Z, True)
        scr(p, c + V(0.02, s * 0.3, 0.28), V(0, 1 * s, 0.93), False, 0.3)
        f = Fine()
        K.hoop(f, [(0.18, -0.95), (0.3, -0.97), (0.37, -0.68), (0.36, -0.628), (0.15, -0.63)], c, axis=X, seg=22, coarse=12)
        p = part('nozzle', 'beak_m', f)
        q = Shape()
        q.cyl(c + X * -0.7, 0.17, 0.02, axis=X, seg=16)
        deco(p, 'dark', q)
        q = Shape()
        q.blob(c + X * -0.92, (0.24, 0.085, 0.085), seg=12, rings=9, shape=lambda v: V(v.x, v.y * (1.1 + v.x) * 0.65, v.z * (1.1 + v.x) * 0.65))
        deco(p, 'glow', q)
        scr(p, c + V(-0.82, 0, 0.345), V(-0.24, 0, 1), True)
        scr(p, c + V(-0.82, s * 0.345, 0), V(-0.24, s, 0), False, 0.25)
        f = Fine()
        K.hoop(f, [(0.355, 0.457), (0.41, 0.46), (0.43, 0.56), (0.38, 0.66), (0.3, 0.6), (0.29, 0.457)], c, axis=X, seg=24, coarse=14)
        f.px.cyl(c + X * 0.5, 0.31, 0.08, axis=X, seg=12)
        p = part('intake', 'trim', f)
        q = Shape()
        q.cyl(c + X * 0.49, 0.31, 0.03, axis=X, seg=20)
        for k in range(9):
            fr = K.frame(c + X * 0.53, V(0, math.cos(k * 2 * PI / 9), math.sin(k * 2 * PI / 9)), V(-0.5, -math.sin(k * 2 * PI / 9), math.cos(k * 2 * PI / 9)).normalized(), X)
            q.box(V(0.05, -0.04, -0.01), V(0.29, 0.04, 0.01), 0, fr)
        deco(p, 'steel', q)
        q = Shape()
        q.cyl(c + X * 0.58, 0.075, 0.13, axis=X, r2=0.02, seg=12)
        deco(p, 'throat', q)
        scr(p, c + V(0.55, 0, 0.43), Z, True)
        scr(p, c + V(0.55, s * 0.43, 0), Y * s, False, 0.4)


# ===================================================================== the wings =====================================================================
LEAD = K.Curve([(1.3, 1.78), (2.2, 1.55), (3.0, 1.0), (3.6, 0.3), (3.9, -0.3), (4.0, -0.62), (4.05, -1.08)])
TRAIL = K.Curve([(1.3, -0.92), (2.2, -1.02), (3.1, -1.1), (4.05, -1.12)])
WY = (1.36, 2.28, 3.16, 4.0)
WING = {}                                   # (side, strip) -> its top plate; (side, 'low', k): the plates underneath


def wing_part(y0, y1, inset=0.0, n=5):
    ys = span(y0, y1, n)
    return [(max(LEAD(y)[0] - inset, TRAIL(y)[0] + inset + 0.05), y) for y in ys], [(TRAIL(y)[0] + inset, y) for y in ys]


def wings():
    for s in S2:
        M = lambda pts: [(x, s * y) for x, y in pts]  # noqa: B023, E731
        for k in range(3):
            le, te = wing_part(WY[k] + 0.006, WY[k + 1] - 0.006, 0.07)
            p = slab('beach' if s < 0 else 'camp_ground', 'hull' if s < 0 else 'turf', M(le + te[::-1]), WZ - TH, WZ, 0.012, 0.45)
            WING[s, k] = p
        for k, (y0, y1) in enumerate(((WY[0], 2.72), (2.72, WY[3]))):
            le, te = wing_part(y0 + 0.006, y1 - 0.006, 0.07)
            p = slab('wing_low', 'belly', M(le + te[::-1]), 1.42, 1.42 + TH, 0.02)
            WING[s, 'low', k] = p
            ym = (y0 + y1) / 2
            a, b = LEAD(ym)[0], TRAIL(ym)[0]
            for x, y, mc in ((a - 0.4, ym, 0.0), (b + 0.35, ym - 0.2, 0.0), ((a + b) / 2, ym + (0.5, 0.3)[k], 0.45)):
                scr(p, V(x, s * y, 1.42), -Z, not mc and x > 0, mc)
            q = Shape()
            for j in range(4):
                u = (j + 0.5) / 4
                xx = b + (a - b) * u
                ye = max([y for y in span(y0 + 0.1, y1 - 0.1, 12) if LEAD(y)[0] - 0.15 > xx] or [y0 + 0.12])
                q.box(V(xx - 0.02, min(s * (y0 + 0.1), s * ye), 1.405), V(xx + 0.02, max(s * (y0 + 0.1), s * ye), 1.425), 0)
            deco(p, 'frame', q)
        # the frame inside: a wall along the back, ribs, and the wall along the hull
        z0, z1 = 1.42 + TH + 0.008, WZ - TH - 0.009
        f = Fine()
        for y in (WY[0] + 0.07, 1.86, 2.72, 3.55, WY[3] - 0.06):
            f.box(V(TRAIL(y)[0] + 0.1, min(s * (y - 0.05), s * (y + 0.05)), z0), V(LEAD(y)[0] - 0.12, max(s * (y - 0.05), s * (y + 0.05)), z1), 0, step=0.5)
        f.box(V(-0.95, *sorted((s * (WY[0] + 0.03), s * (WY[3] - 0.02)))[:1], z0 + 0.004), V(-0.86, sorted((s * (WY[0] + 0.03), s * (WY[3] - 0.02)))[1], z1 - 0.004), 0, step=0.5)
        p = WING[s, 'frame'] = part('wing_frame', 'frame_b', f)
        for x, y, mc in ((0.3, 1.86, 0.0), (-0.3, 2.72, 0.0), (-0.5, 3.55, 0.3)):
            anchor(p, V(x, s * y, z1), Z, mc)
        # the leading edge
        for k, (y0, y1) in enumerate(((WY[0], 2.72), (2.72, 4.04))):
            f = Fine()
            ys = span(y0 + 0.006, y1 - 0.006, 6) if not k else [y0 + 0.006 + (y1 - y0 - 0.012) * math.sin(t) for t in span(0, PI / 2, 10)]

            def sec(y, c):
                d = V(LEAD(min(y + 0.012, 4.05))[0] - LEAD(y - 0.012)[0], s * (min(y + 0.012, 4.05) - y + 0.012), 0).normalized()  # noqa: B023
                n = V(abs(d.y), -d.x * s, 0)  # noqa: B023
                o = V(LEAD(y)[0], s * y, 0)  # noqa: B023
                return [o + n * u + Z * w for u, w in c]
            C = [(-0.055, 1.43), (0.02, 1.42), (0.13, 1.5), (0.19, 1.66), (0.18, 1.8), (0.11, 1.95), (0.02, WZ + 0.02), (-0.055, WZ + 0.01)]
            K.loft(f, [sec(y, C) for y in ys], False)
            K.loft(f.px, [sec(y, C) for y in ys[::2]], False)
            p = part('wing_edge', 'hull', f)
            for y, mc in ((y0 + 0.28, 0.0), (y1 - (0.3 if not k else 0.2), 0.15)):
                a, b = sec(y, [(0.187, 1.72), (1.187, 1.72)])
                scr(p, a, b - a, not mc, mc)
            q = Shape()
            K.loft(q, [sec(y, [(0.18, 1.58), (0.2, 1.6), (0.205, 1.66), (0.2, 1.7), (0.18, 1.7)]) for y in ys], False)
            deco(p, 'trim', q)
        # the feathers behind
        for k in range(3):
            y = (WY[k] + WY[k + 1]) / 2
            fr = K.frame(V(TRAIL(y)[0] + 0.045, s * y, 1.7), V(-1, s * 0.12 * k, 0).normalized(), V(s * 0.12 * k, 1, 0).normalized() * -1, Z)
            L = 0.72 + 0.12 * k
            p = blade('wing_feather', 'feather', fr, L, 0.78, 0.2)
            scr(p, fr @ V(L * 0.45, 0.2, 0.1), Z, True)
            scr(p, fr @ V(L * 0.55, -0.2, -0.1), -Z, False, 0.2)
    # what lies on them
    for k in range(3):
        p = WING[-1, k]
        q = Shape()
        le, te = wing_part(WY[k] + 0.012, WY[k + 1] - 0.012, 0.16, 8)
        sand = [(x + 0.03 * math.sin(7 * y), -y) for x, y in le] + [(x + 0.04 * math.sin(9 * y + 2), -y) for x, y in reversed(te)]
        q.prism([V(x, y, WZ - 0.01) for x, y in sand], Z * 0.014)
        deco(p, 'sand', q)


# ===================================================================== underneath =====================================================================
def legs():
    for x, y, t in ((1.72, 0.0, 90), (-1.15, -0.52, 62), (-1.15, 0.52, 118)):
        a = 180 + math.degrees(math.atan2(y, 1.4))
        top = hull(x, a, 0.012)
        zf = 0.62
        f = Fine()
        f.px.cyl(V(x, y, (top.z - 0.17 + zf) / 2), 0.07, top.z - 0.28 - zf, seg=10)
        f.px.cyl(V(x, y, top.z - 0.06), 0.22, 0.3, seg=12)
        f.look(lambda q: q.cyl(V(x, y, (top.z + zf) / 2 + 0.1), 0.07, top.z - zf - 0.2, seg=12).cyl(V(x, y, zf + 0.2), 0.045, 0.36, seg=10).cyl(V(x, y, top.z - 0.07), 0.19, 0.12, seg=18, r2=0.14, bev=0.015))  # noqa: B023
        p = part('leg', 'metal', f)
        anchor(BELLY[2 if x > 0 else 0], hull(x, a), normal(hull, x, a))
        q = Shape()
        for k in range(4):
            K.torus(q, V(x, y, zf + 0.12 + 0.07 * k), 0.06, 0.016, seg=12, ring=5)
        deco(p, 'yellow', q)
        scr(p, V(x, y, zf + 0.29) + at_(V(0, 0, 0), t).to_3x3() @ V(0, -0.071, 0), at_(V(0, 0, 0), t).to_3x3() @ V(0, -1, 0), True)
        g = at_(V(x, y, 0.4), t)
        f = Fine()
        f.px.box(V(-0.17, -0.5, 0), V(0.17, 0.17, 0.2), 0, g)
        f.look(lambda q: q.prism([g @ V(u, v, 0.02) for u, v in ((-0.09, 0.14), (0.09, 0.14), (0.11, -0.1), (0.25, -0.5), (0.13, -0.46), (0.07, -0.52), (0.0, -0.47), (-0.07, -0.52), (-0.13, -0.46), (-0.25, -0.5), (-0.11, -0.1))], Z * 0.05, 0.012))  # noqa: B023
        f.look(lambda q: K.into(q, lambda r: r.blob(V(0, 0.0, 0.11), (0.115, 0.16, 0.1), seg=12, rings=7), g))  # noqa: B023
        p = part('flipper', 'orange', f)
        q = Shape()
        for u in (-0.09, 0.0, 0.09):
            K.bar(q, g @ V(u * 0.7, -0.14, 0.075), g @ V(u * 1.8, -0.46, 0.075), 0.022, 0.02)
        K.torus(q, g @ V(0, 0.02, 0.15), 0.1, 0.022, seg=12, ring=5)
        deco(p, 'dark', q)
        scr(p, g @ V(0, -0.02, 0.0), -Z, True)


# ===================================================================== the caravan's shell =====================================================================
YAW = 28
CV = V(-4.2, -1.0, 0)
CF = at_(CV, YAW)
VL, VW, VZ = 1.42, 0.86, 2.42              # half its length, half its width, and its middle
VU, VD = 0.93, 1.1                         # up, and down
VF = 1.72                                   # its floor
VAN = {}


def van(u, a, lift=0.0):
    """A point of the egg: u along it (forward is +), a degrees from the top, positive to the side with the door."""
    e = max(0.0, 1 - (abs(u) / VL) ** 2.7) ** (1 / 2.7)
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    n = 3.0 if c > 0 else 3.6
    r = ((abs(s) / (VW * e + lift)) ** n + (abs(c) / ((VU if c > 0 else VD) * e + lift)) ** n) ** (-1 / n)
    return CF @ V(u, -r * s, VZ + r * c)


def caravan():
    U0, U1 = -1.08, 1.08
    door = (0.12, 0.66, 52, 133)
    wins = {1: ((-0.86, -0.3, 62, 90),), -1: ((-0.86, -0.3, -90, -62), (0.2, 0.8, -90, -62))}
    for s in (1, -1):
        for j, (a0, a1) in enumerate(((36, 93), (93, 140))):
            hs = [h for h in wins[s]] if j == 0 else []
            hs = [(h[0], h[1], *sorted((h[2], h[3]))) for h in hs]
            if s > 0:
                hs.append((door[0], door[1], max(door[2], a0 - 1), min(door[3], a1 + 1)))
            p = curved('van_side' if j == 0 else 'van_skirt', 'van' if j == 0 else 'van_b', van, (U0, U1), tuple(sorted((s * a0, s * a1))), (8, 5), hs, un=4)
            VAN['side' if j == 0 else 'skirt', s] = p
            for u, a, mc in (((-0.58, 47, 0.0), (0.93 if s > 0 else 0.5, 62 if s > 0 else 47, 0.1)) if j == 0 else ((-0.8, 116, 0.0), (0.9, 116, 0.15))):
                on(p, van, u, s * a, not mc, mc)
            t, g = Shape(), Shape()
            for h in hs[:1 if s > 0 else 2] if j == 0 else ():
                rim(t, van, *h, 0.055, 0.03, 6, 24)
                pane(g, van, *h, -0.06, (2, 2))
            if j == 0:
                deco(p, 'trim', t)
                deco(p, 'glass', g)
                c = Shape()
                for h in hs[:1 if s > 0 else 2]:
                    for e in S2:            # curtains, held open
                        um, hu = (h[0] + h[1]) / 2, (h[1] - h[0]) / 2
                        rows = []
                        for i in range(6):
                            v = i / 5
                            w = 0.17 - 0.09 * math.sin(PI * min(1, v * 1.15))
                            at = h[2] + (h[3] - h[2]) * v if s > 0 else h[3] - (h[3] - h[2]) * v
                            rows.append([van(um + e * (hu - w * k / 4), at, -0.1 - 0.018 * (k % 2)) for k in range(5)])
                        vs = [[c.bm.verts.new(q) for q in row] for row in rows]
                        for i in range(5):
                            for k in range(4):
                                c.bm.faces.new((vs[i][k], vs[i + 1][k], vs[i + 1][k + 1], vs[i][k + 1]))
                deco(p, 'curtain', c)
            else:
                q = Shape()
                for u0, u1 in (((U0 + 0.01, door[0] - 0.02), (door[1] + 0.02, U1 - 0.01)) if s > 0 else ((U0 + 0.01, U1 - 0.01),)):
                    pane(q, van, u0, u1, s * 93.6, s * 97, 0.01, (4, 1))
                deco(p, 'trim', q)
    q = Shape()
    um, hu = (door[0] + door[1]) / 2, (door[1] - door[0]) / 2
    for a0, a1, j in ((door[2], 92.4, 'side'), (93.6, door[3], 'skirt')):
        q = Shape()
        for e in S2:
            K.loft(q, [[van(um + e * (hu + d), a, l) for d, l in ((0.0, 0.03), (0.05, 0.03), (0.05, -0.01), (0.0, -0.01))] for a in span(a0, a1, 4)], False)
        if j == 'side':
            K.loft(q, [[van(u, a0 + d, l) for d, l in ((0.0, 0.03), (-3.4, 0.03), (-3.4, -0.01), (0.0, -0.01))] for u in span(door[0] - 0.05, door[1] + 0.05, 3)], False)
        deco(VAN[j, 1], 'trim', q)
    for k, (u0, u1) in enumerate(((U0, 0.0), (0.0, U1))):
        p = VAN['belly', k] = curved('van_belly', 'van_b', van, (u0, u1), (140, 220), (3, 6))
        um = (u0 + u1) / 2
        for u, a, mc in ((um - 0.2, 149, 0.0), (um + (0.2 if k else -0.2), 211, 0.2)):
            on(p, van, u, a, not mc, mc)
    # nose and stern, each a bowl with a hole that something covers
    for e, nm in ((1, 'van_nose'), (-1, 'van_stern')):
        us = [1.08, 1.2, 1.29, 1.35, 1.39, 1.41]
        S = lambda t, a, lift=0.0: van(e * us[0] + 0 if t < 0 else e * (us[int(min(t, 4.999))] + (us[int(min(t, 4.999)) + 1] - us[int(min(t, 4.999))]) * (min(t, 5) - int(min(t, 4.999)))), a, lift)  # noqa: B023, E731
        f = Fine()
        for bm, na, ts in ((f.bm, 28, span(0.08, 5, 6)), (f.px.bm, 16, span(0.08, 5, 5))):
            A = [360 * j / na for j in range(na + 1)]
            pin = [[inner(e, t, a, S) for a in A] for t in ts]
            grid(bm, [[S(t, a) for a in A] for t in ts], pin, None, True, True)
        p = VAN[nm] = part(nm, 'van', f)
        for a, mc in ((112 if e > 0 else 62, 0.0), (-62, 0.0), (140, 0.2), (228, 0.4)):
            sf = lambda u, w, lift=0.0: van(u, w, lift)  # noqa: E731
            on(p, sf, e * 1.2, a, not mc and a > 0, mc)
    # its roof is up: canvas, and a lid on top
    f = Fine()
    for bm, n in ((f.bm, (8, 6)), (f.px.bm, (3, 4))):
        U, A = span(U0 + 0.006, U1 - 0.006, n[0]), span(-35.4, 35.4, n[1])
        hole = lambda i, j: -0.8 < (U[i] + U[i + 1]) / 2 < 0.8 and abs(A[j] + A[j + 1]) / 2 < 24  # noqa: B023, E731
        U, A = lines(U[0], U[-1], n[0], (-0.8, 0.8)), lines(A[0], A[-1], n[1], (-24, 24))
        grid(bm, [[van(u, a) for a in A] for u in U], [[van(u, a, -TH) for a in A] for u in U], hole)
    p = VAN['roof'] = part('van_roof', 'van', f)
    for u, a, mc in ((-0.94, 0, 0.0), (0.94, 0, 0.0)):
        on(p, van, u, a, u > 0, mc)
    zt = VZ + VU
    f = Fine()
    # canvas walls that lean outwards
    ring = lambda k, d, z: [CF @ V(u * (0.72 + d), v * (0.4 + d), z) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E731
    loops = [ring(0, 0.0, zt + 0.012), ring(0, 0.06, zt + 0.42), ring(0, 0.0, zt + 0.42), ring(0, -0.06, zt + 0.012)]
    for sh in (f, f.px):
        K.looped(sh, list(zip(*loops)), False)
    p = VAN['canvas'] = part('pop_up', 'canvas', f)
    q = Shape()
    for k in range(4):
        a, b, c, d = loops[0][k], loops[0][(k + 1) % 4], loops[1][(k + 1) % 4], loops[1][k]
        n = (b - a).cross(d - a).normalized()
        n = n if n.dot((a + b) / 2 - CF @ V(0, 0, zt)) > 0 else -n
        m = max(2, round((b - a).length / 0.16))
        for j in range(m):
            if j % 2:
                q.prism([a.lerp(b, j / m) + n * 0.001, a.lerp(b, (j + 1) / m) + n * 0.001, d.lerp(c, (j + 1) / m) + n * 0.001, d.lerp(c, j / m) + n * 0.001], n * 0.006)
    deco(p, 'tent_b', q)
    scr(p, (loops[0][0] + loops[0][1] + loops[1][0] + loops[1][1]) / 4 + (CF.to_3x3() @ V(0.36, -0.004, 0)), CF.to_3x3() @ V(0, -1, -0.1), True)
    f = Fine()
    g = CF @ Matrix.Translation(V(0, 0, zt + 0.428))
    f.px.box(V(-0.92, -0.6, 0), V(0.92, 0.6, 0.14), 0, g)
    f.look(lambda q: K.into(q, lambda t: t.box(V(-0.88, -0.56, 0), V(0.88, 0.56, 0.14), 0.05), g))
    p = VAN['lid'] = part('van_lid', 'van', f)
    anchor(VAN['canvas'], (loops[1][2] + loops[2][2]) / 2 * 0.4 + (loops[1][3] + loops[2][3]) / 2 * 0.6, Z)
    q = Shape()
    q.box(V(-0.92, -0.6, 0.045), V(0.92, 0.6, 0.085), 0.012, g)
    deco(p, 'van_b', q)
    scr(p, g @ V(0.68, -0.4, 0.14), Z, True)
    scr(p, g @ V(-0.7, 0.4, 0.14), Z, False, 0.2)
    # the floor, and wheels that never touch anything
    f = Fine()

    def hh(u, z):
        """How far the inside reaches to the sides, at u and height z."""
        e = max(0.05, 1 - (abs(u) / VL) ** 2.7) ** (1 / 2.7)
        d = min(0.999, abs(z - VZ) / ((VU if z > VZ else VD) * e - TH - 0.012))
        n = 3.0 if z > VZ else 3.6
        return max(0.05, (VW * e - TH - 0.014) * (1 - d ** n) ** (1 / n))
    us = span(-1.06, 1.06, 8)
    pts = [(u, -hh(u, VF - 0.12)) for u in us] + [(u, hh(u, VF - 0.12)) for u in reversed(us)]
    VAN['half'] = hh
    f.px.prism([CF @ V(u, v, VF - 0.12) for u, v in pts], Z * 0.12)
    f.look(lambda q: q.prism([CF @ V(u, v, VF - 0.12) for u, v in pts], Z * 0.12, 0.006))
    p = VAN['floor'] = part('van_floor', 'lino', f)
    q = Shape()
    for i in range(10):
        for j in range(-3, 3):
            if (i + j) % 2:
                u, v = -1.0 + 0.2 * i, 0.2 * j
                m = lambda a, b: V(a, max(-hh(a, VF - 0.12) + 0.01, min(hh(a, VF - 0.12) - 0.01, b)), VF + 0.004)  # noqa: E731
                c = [m(u, v), m(u + 0.2, v), m(u + 0.2, v + 0.2), m(u, v + 0.2)]
                if abs(c[0].y - c[3].y) > 0.004 and abs(c[1].y - c[2].y) > 0.004:
                    q.bm.faces.new([q.bm.verts.new(CF @ p_) for p_ in c])
    decal(deco(p, 'lino_b', q))


def inner(e, t, a, S):
    """The inside of the caravan's nose: the same bowl, a plate's thickness further in."""
    p = CF.inverted() @ S(t, a)
    c = V(0, 0, VZ)
    d = p - c
    n = V(d.x / VL ** 2, d.y / VW ** 2, d.z / 0.95 ** 2).normalized()
    flat_ = V(0, d.y, d.z).normalized()
    k = min(1.0, t / 2.0)
    return CF @ (p - (flat_ * (1 - k) + n * k).normalized() * TH)


# ===================================================================== things that come back =====================================================================
def rag(q, c, w, d, h, n=5, amp=0.012):
    """A sack: a soft block with a tied top."""
    K.blend(q, [(V(c[0], c[1], c[2] + h * 0.42), (w, d, h * 0.45)), (V(c[0], c[1], c[2] + h * 0.8), (w * 0.55, d * 0.55, h * 0.22))], 0.06)


def lounger(q, L=0.92, w=0.17, z=0.13, back=38):
    """A folding sunbed along y: the head at the back (+y), tipped up."""
    y0, y1 = -L / 2, L / 2 - 0.36
    q.box(V(-w, y0, z), V(w, y1, z + 0.03), 0.008)
    q.box(V(-w, 0, 0), V(w, 0.38, 0.03), 0.008, Matrix.Translation(V(0, y1, z)) @ Matrix.Rotation(math.radians(back), 4, 'X'))
    for s in S2:
        for y in (y0 + 0.1, y1 - 0.05):
            q.box(V(s * w - 0.015, y - 0.015, 0), V(s * w + 0.015, y + 0.015, z), 0)
    return q


def lying(p, g, coat, legs='denim', skin='skin', hair='hair', back=0, hat=None):
    """Somebody on their back along y, the head at +y: for beds and towels; drawn in g with the mattress at z 0."""
    k = lambda m, fn: deco(p, m, K.into(Shape(), fn, g))  # noqa: E731
    H = Matrix.Translation(V(0, 0.1, 0)) @ Matrix.Rotation(math.radians(back), 4, 'X')
    k(coat, lambda q: K.into(q, lambda t: K.blend(t, [(V(0, 0.02, 0.085), (0.12, 0.16, 0.085)), (V(0, 0.16, 0.09), (0.12, 0.09, 0.07))], 0.055), H))
    k(skin, lambda q: K.into(q, lambda t: t.blob(V(0, 0.33, 0.1), (0.085, 0.09, 0.082), seg=12, rings=8).blob(V(0, 0.32, 0.185), (0.018, 0.02, 0.018), seg=7, rings=5), H))
    if hair:
        k(hair, lambda q: K.into(q, lambda t: t.blob(V(0, 0.375, 0.09), (0.09, 0.07, 0.085), seg=10, rings=6), H))
    k(legs, lambda q: [q.tube([V(s * 0.055, 0.04, 0.075), V(s * 0.065, -0.16, 0.07), V(s * 0.07, -0.33, 0.055)], [0.06, 0.05, 0.036], seg=8) for s in S2])
    k(skin, lambda q: [q.blob(V(s * 0.075, -0.36, 0.085), (0.032, 0.03, 0.05), seg=7, rings=5) for s in S2])
    return lambda m, fn: deco(p, m, K.into(Shape(), lambda q: K.into(q, fn, H), g))


def parasol(name, c, m1, m2, host, h=1.12, r=0.52, turn=0.0, mc=0.0):
    c = Vector(c)
    f = Fine()
    f.px.box(c + V(-0.165, -0.165, GAP), c + V(0.165, 0.165, 0.17))
    f.px.cyl(c + Z * (h / 2 + 0.08), 0.03, h - 0.2, seg=6)
    f.px.cyl(c + Z * (h - 0.02), r * 0.92, 0.12, r2=0.1, seg=10)
    f.look(lambda q: q.cyl(c + Z * 0.045, 0.13, 0.07, seg=14, r2=0.09).cyl(c + Z * (h / 2), 0.018, h, seg=8))
    p = part(name, 'paint', f, mc)
    for j, m in enumerate((m1, m2)):
        q = Shape()
        for k in range(12):
            if k % 2 != j:
                continue
            a, b = math.radians(turn + 30 * k), math.radians(turn + 30 * k + 30)
            rows = [(0.02, h + 0.05), (r * 0.5, h), (r, h - 0.13), (r, h - 0.175)]
            up = [[c + V(rr * math.cos(t), rr * math.sin(t), z) for rr, z in rows] for t in (a, b)]
            lo = [[c + V(rr * math.cos(t) * 0.97, rr * math.sin(t) * 0.97, z - 0.012) for rr, z in rows] for t in (a, b)]
            K.slab_into(q.bm, up, lo, False)
        deco(p, m, q, mc)
    q = Shape()
    q.blob(c + Z * (h + 0.06), (0.03, 0.03, 0.04), seg=8, rings=6)
    deco(p, 'paint', q, mc)
    scr(p, c + Z * (h + 0.055), Z, True, mc)
    if host:
        anchor(host, c, Z, mc)
    return p


def trunk(name, m, c, half, h, turn=0.0, host=None, trims='wood_b', mc=0.0, at=None, sticker=True, n=Z):
    """A suitcase with corners, straps, locks and stickers of other galaxies."""
    hx, hy = half
    p, d = stand(name, m, c, half, h, lambda q: q.box(V(-hx, -hy, 0), V(hx, hy, h), 0.02), host, turn, mc, at, n)
    d(trims, lambda q: [q.box(V(x - 0.03, -hy - 0.008, -0.002), V(x + 0.03, hy + 0.008, h + 0.008), 0.004) for x in (-hx * 0.55, hx * 0.55)] and [q.box(V(sx * hx - 0.05 if sx > 0 else sx * hx - 0.01, sy * hy - 0.05 if sy > 0 else sy * hy - 0.01, z), V(sx * hx + 0.01 if sx > 0 else sx * hx + 0.05, sy * hy + 0.01 if sy > 0 else sy * hy + 0.05, z + 0.05), 0.006) for sx in S2 for sy in S2 for z in (-0.003, h - 0.045)])
    d('trim', lambda q: [q.box(V(x - 0.02, -hy - 0.02, h * 0.55), V(x + 0.02, -hy - 0.005, h * 0.55 + 0.06), 0.003) for x in (-hx * 0.55, hx * 0.55)] and q.tube([V(-0.07, -hy - 0.005, h * 0.62), V(-0.05, -hy - 0.035, h * 0.62), V(0.05, -hy - 0.035, h * 0.62), V(0.07, -hy - 0.005, h * 0.62)], [0.011] * 4, seg=5))
    if sticker:
        d('white', lambda q: q.cyl(V(-hx * 0.05, -hy - 0.004, h * 0.28), h * 0.2, 0.008, axis=Y, seg=14), True)
        d('pink', lambda q: K.torus(q, V(-hx * 0.05, -hy - 0.012, h * 0.28), h * 0.15, 0.006, axis=V(0.3, -1, 0.2), seg=12, ring=3), True)
    return p, d


# ===================================================================== on the roof =====================================================================
def luggage():
    """Everything that didn't fit, and grandpa."""
    f = Fine()
    z0 = RZ + 0.03
    f.px.box(V(-1.12, -0.53, z0), V(1.62, 0.53, z0 + 0.07))
    f.look(lambda q: [q.box(V(-1.12, y - 0.03, z0), V(1.62, y + 0.03, z0 + 0.05), 0.008) for y in (-0.5, -0.17, 0.17, 0.5)] and [q.box(V(x - 0.03, -0.53, z0 + 0.03), V(x + 0.03, 0.53, z0 + 0.07), 0.008) for x in span(-1.08, 1.58, 8)])
    p = part('roof_rack', 'metal', f)
    q = Shape()
    for x in (-0.75, 0.25, 1.25):
        for s in S2:
            b = hull(x, -s * 18, -0.01)
            q.tube([b, V(x, s * 0.5, z0 + 0.02)], [0.035, 0.028], seg=7)
    deco(p, 'steel', q)
    q = Shape()
    for s in S2:
        q.tube([V(-1.1, s * 0.52, z0 + 0.17), V(1.6, s * 0.52, z0 + 0.17)], [0.018] * 2, seg=6)
        for x in span(-1.08, 1.58, 4):
            q.cyl(V(x, s * 0.52, z0 + 0.11), 0.014, 0.12, seg=6)
    deco(p, 'metal', q)
    for x, y, mc in ((-1.12, 0.0, 0.0), (1.62, 0.0, 0.0)):
        scr(p, V(x, y, z0 + 0.035), V(1 if x > 0 else -1, 0, 0), x > 0, mc)
    z = z0 + 0.07
    a, _ = trunk('big_trunk', 'plum', V(-0.68, -0.04, z), (0.4, 0.44), 0.36, 0, p, 'trim', at=(0.0, -0.44, 0.18), n=-Y)
    b, _ = trunk('small_trunk', 'yellow', V(-0.7, 0.0, z + 0.367), (0.31, 0.34), 0.26, -8, a, 'wood_b', at=(0.0, -0.34, 0.175), n=-Y)
    c, d = stand('mattress', 'blue', V(-0.72, 0.0, z + 0.367 + 0.267), (0.42, 0.18), 0.32, lambda q: q.cyl(V(0, 0, 0.16), 0.155, 0.8, axis=X, seg=20, bev=0.02), b, 4)
    d('cream', lambda q: [K.torus(q, V(s * 0.402, 0, 0.16), r, 0.012, axis=X, seg=16, ring=4) for s in S2 for r in (0.05, 0.1)])
    d('rope', lambda q: [K.torus(q, V(x, 0, 0.16), 0.157, 0.014, axis=X, seg=18, ring=4) for x in (-0.22, 0.22)])
    # the cool box, and what lies on it
    c, d = stand('cool_box', 'blue', V(0.13, -0.3, z), (0.27, 0.2), 0.36, lambda q: q.box(V(-0.27, -0.2, 0), V(0.27, 0.2, 0.27), 0.025), None, 0, at=(0.17, -0.2, 0.19), n=-Y)
    d('white', lambda q: q.box(V(-0.285, -0.215, 0.27), V(0.285, 0.215, 0.36), 0.03))
    d('white', lambda q: K.into(q, lambda t: K.letters(t, 'IJS', facing(V(-0.08, -0.2005, 0.13), -Y), 0.09, 0.01, 0.003, curve=1), Matrix.Identity(4)), True)
    e, d = stand('kite_box', 'red', V(0.13, 0.33, z), (0.25, 0.19), 0.38, lambda q: q.box(V(-0.25, -0.19, 0), V(0.25, 0.19, 0.38), 0.02), None, 0, at=(0, 0.19, 0.2), n=Y)
    d('yellow', lambda q: [q.box(V(-0.256, -0.196, zz), V(0.256, 0.196, zz + 0.03), 0.004) for zz in (0.07, 0.28)])
    # a crocodile, blown up and tied down
    def croc(q):
        K.blend(q, [(V(-0.1, 0, 0.13), (0.42, 0.2, 0.13)), (V(0.36, 0, 0.14), (0.24, 0.13, 0.11)), (V(0.62, 0, 0.1), (0.2, 0.09, 0.07)), (V(-0.52, 0.03, 0.11), (0.24, 0.1, 0.09)), (V(-0.76, 0.1, 0.1), (0.14, 0.06, 0.06))], 0.05)
        for x in (-0.3, 0.16):
            for s in S2:
                q.blob(V(x, s * 0.22, 0.05), (0.09, 0.1, 0.05), seg=9, rings=6)
        for s in S2:
            q.blob(V(0.38, s * 0.07, 0.25), (0.05, 0.045, 0.05), seg=9, rings=6)
        for k in range(8):
            q.cyl(V(-0.62 + 0.12 * k, 0.02 if k < 2 else 0, 0.25 - (0.08 if k < 2 else 0) - (0.02 if k > 6 else 0)), 0.035, 0.09, r2=0.004, seg=5)
    c, d = stand('crocodile', 'green', V(0.24, 0.15, z + 0.388), (0.5, 0.21), 0.27, croc, None, -14, at=(-0.12, -0.1, 0.245))
    anchor(e, V(0.12, 0.2, z + 0.38 + GAP), Z)
    d('white', lambda q: [q.blob(V(0.4, s * 0.085, 0.275), (0.026, 0.024, 0.026), seg=8, rings=6) for s in S2] and [q.cyl(V(0.52 + 0.06 * k, s * (0.085 - 0.008 * k), 0.08), 0.014, 0.05, axis=-Z, r2=0.002, seg=4) for s in S2 for k in range(4)])
    d('black', lambda q: [q.blob(V(0.422, s * 0.09, 0.28), (0.011, 0.012, 0.014), seg=6, rings=4) for s in S2])
    # grandpa, in his own chair, with his own lamp
    def chair(q):
        q.box(V(-0.27, -0.24, 0.05), V(0.27, 0.24, 0.22), 0.04)
        q.box(V(-0.25, 0.12, 0.1), V(0.25, 0.28, 0.66), 0.06, tilt(V(0, 0.2, 0.2), -8))
        for s in S2:
            q.box(V(s * 0.26 - 0.055, -0.25, 0.05), V(s * 0.26 + 0.055, 0.2, 0.36), 0.045)
    p2, d = stand('armchair', 'red', V(1.12, -0.02, z), (0.32, 0.29), 0.7, chair, p, 32, at=(0.0, 0.32, 0.44), n=Y)
    d('wood_b', lambda q: [q.cyl(V(x, y, 0.025), 0.03, 0.05, seg=8) for x in (-0.22, 0.22) for y in (-0.18, 0.18)])
    d('cream', lambda q: [q.box(V(s * 0.26 - 0.06, -0.15, 0.355), V(s * 0.26 + 0.06, 0.02, 0.366), 0.002) for s in S2] and q.box(V(-0.14, 0.09, 0.5), V(0.14, 0.13, 0.7), 0.004, tilt(V(0, 0.2, 0.2), -8)))
    g = at_(V(1.12, -0.02, z + GAP), 32)
    f = Fine()
    f.px.box(V(-0.17, -0.2, 0.232), V(0.17, 0.1, 0.9), 0, g)
    f.look(lambda q: K.into(q, lambda t: t.blob(V(0, 0, 0.4), (0.07, 0.06, 0.07), seg=8, rings=5), g))
    o = part('grandpa', 'cream', f)
    w = body(o, g @ Matrix.Translation(V(0, 0.0, 0.035)), 'cream', 'khaki', 'skin', 'hair_c', pose='sit', arms=((-0.2, -0.12, 0.36), (0.2, -0.12, 0.36)), eyes='shut', nod=14, tip=8, feet='orange')
    w.hat('hair_c', lambda q: q.blob(V(0, -0.08, 0.58), (0.05, 0.02, 0.016), seg=8, rings=5))
    w.hat('white', lambda q: q.blob(V(0, 0.01, 0.72), (0.09, 0.088, 0.03), seg=10, rings=5) and [q.blob(V(sx * 0.075, 0.01 + sy * 0.07, 0.715), (0.022, 0.022, 0.03), seg=6, rings=4) for sx in S2 for sy in S2])      # a knotted handkerchief
    t = g @ V(0.03, -0.02, 0.9)
    scr(o, t, Z, True)
    lp, d = stand('floor_lamp', 'trim', V(1.46, 0.34, z), (0.165, 0.165), 1.12, lambda q: q.cyl(V(0, 0, 0.02), 0.12, 0.04, seg=16).cyl(V(0, 0, 0.5), 0.015, 1.0, seg=8), p, 0)
    d('canvas', lambda q: q.cyl(V(0, 0, 0.98), 0.19, 0.24, r2=0.1, seg=16))
    d('lamp', lambda q: q.cyl(V(0, 0, 0.856), 0.15, 0.012, seg=14))
    d('cream', lambda q: [q.tube([V(0.185 * math.cos(a), 0.185 * math.sin(a), 0.865), V(0.187 * math.cos(a), 0.187 * math.sin(a), 0.83)], [0.007, 0.004], seg=3) for a in span(0, 2 * PI, 12)[:-1]])
    # ropes round it all
    q = Shape()
    for x, zz in ((-0.95, 0.42), (-0.42, 0.42)):
        q.tube([V(x, -0.53, z + 0.0), V(x, -0.5, z + zz - 0.04), V(x, -0.36, z + zz)], [0.012] * 3, seg=5)
        q.tube([V(x, 0.53, z + 0.0), V(x, 0.42, z + zz - 0.04), V(x, 0.36, z + zz)], [0.012] * 3, seg=5)
    deco(a, 'rope', q)


# ===================================================================== the left wing: the beach =====================================================================
def shades(w):
    w.hat('black', lambda q: [q.blob(V(s * 0.032, -0.083, 0.637), (0.027, 0.012, 0.021), seg=9, rings=5) for s in S2] and q.tube([V(-0.08, -0.02, 0.645), V(-0.03, -0.092, 0.645), V(0.03, -0.092, 0.645), V(0.08, -0.02, 0.645)], [0.006] * 4, seg=4))


def trunks(m, skin='skin'):
    """Only swimming trunks: call with coat=skin and legs=skin."""
    return lambda w: w.on(m, lambda q: K.blend(q, [(V(0, 0, 0.27), (0.13, 0.105, 0.075))], 0.05) and [q.tube([V(s * 0.06, 0, 0.25), V(s * 0.06, 0, 0.16)], [0.07, 0.074], seg=9) for s in S2])


def flowers(m='white', n=11, seed=3):
    def go(w):
        rr = random.Random(seed)

        def f(q):
            for k in range(n):
                a, z = 2.4 * k + rr.uniform(-0.3, 0.3), rr.uniform(0.27, 0.48)
                r = 0.128 * math.sqrt(max(0.1, 1 - ((z - 0.36) / 0.2) ** 2))
                o = V(r * math.sin(a), -r * 0.84 * math.cos(a), z)
                nn = V(math.sin(a), -math.cos(a), 0.1).normalized()
                q.cyl(o, 0.022, 0.012, axis=nn, seg=5)
        w.on(m, f, None, True)
    return go


def beach():
    h = lambda y: WING[-1, 0 if y > -WY[1] else 1 if y > -WY[2] else 2]  # noqa: E731
    # done on one side
    c = V(1.02, -1.92, WZ)
    p, d = stand('sunbather', 'wood', c, (0.2, 0.48), 0.36, lounger, h(c.y), 64, at=(0.0, -0.44, 0.145))
    d('awning', lambda q: q.box(V(-0.15, -0.44, 0.16), V(0.15, 0.1, 0.168), 0.002) and q.box(V(-0.15, 0, 0.03), V(0.15, 0.37, 0.038), 0.002, Matrix.Translation(V(0, 0.1, 0.13)) @ Matrix.Rotation(math.radians(38), 4, 'X')))
    k = lying(p, at_(c + Z * (GAP + 0.168), 64) @ Matrix.Translation(V(0, 0.02, 0)), 'burnt', 'burnt', 'burnt', None, 38)
    k('white', lambda q: q.blob(V(0, 0.34, 0.165), (0.07, 0.05, 0.025), seg=9, rings=5))       # a newspaper, small, was on the face
    k('black', lambda q: [q.blob(V(s * 0.03, 0.355, 0.178), (0.026, 0.02, 0.012), seg=8, rings=5) for s in S2])
    d('blue', lambda q: K.blend(q, [(V(0, 0.06, 0.245), (0.13, 0.1, 0.08))], 0.05))
    parasol('parasol', V(1.1, -2.48, WZ), 'red', 'white', h(-2.32), 1.2, 0.52, 8)
    # a castle like a spaceship
    c = V(0.16, -2.92, WZ)

    def castle(q):
        q.lathe([(0.34, 0.0), (0.3, 0.05), (0.27, 0.06), (0.26, 0.1)], seg=18)
        q.lathe([(0.12, 0.08), (0.135, 0.3), (0.125, 0.5), (0.08, 0.66), (0.01, 0.78)], seg=14)
        for a in span(0, 2 * PI, 3)[:-1]:
            fr = Matrix.Rotation(a + 0.4, 4, 'Z')
            q.prism([fr @ V(0.1, -0.025, 0.08), fr @ V(0.3, -0.025, 0.06), fr @ V(0.27, -0.025, 0.2), fr @ V(0.12, -0.025, 0.42)], fr.to_3x3() @ V(0, 0.05, 0))
        for a in span(0, 2 * PI, 9)[:-1]:
            q.box(V(0.215, -0.03, 0.09), V(0.255, 0.03, 0.14), 0, Matrix.Rotation(a, 4, 'Z'))
    p, d = stand('sandcastle', 'sand_b', c, (0.27, 0.27), 0.5, castle, h(c.y), 0, at=(-0.22, 0.1, 0.11))
    d('shell', lambda q: [q.blob(V(0.13 * math.sin(a), -0.13 * math.cos(a), 0.42), (0.03, 0.03, 0.03), seg=7, rings=5) for a in (0, 0.9, -0.9)])
    d('red', lambda q: q.tube([V(0, 0, 0.74), V(0, 0, 0.92)], [0.008, 0.006], seg=5).prism([V(0, 0, 0.91), V(0.13, 0, 0.865), V(0, 0, 0.82)], V(0, 0.008, 0)))
    c = V(0.66, -2.86, WZ)
    folk('builder', 'yellow', c, -62, 0.5, h(c.y), legs='skin', hair='hair_d', style='tails', arms=((-0.14, -0.2, 0.42), (0.16, -0.18, 0.3)), feet='skin', mouth='smile',
         dress=lambda w: (trunks('yellow')(w), w.on('blue', lambda q: q.cyl(V(0.17, -0.2, 0.2), 0.06, 0.12, r2=0.075, seg=12)), w.on('red', lambda q: q.tube([V(-0.14, -0.2, 0.62), V(-0.14, -0.21, 0.36)], [0.013, 0.013], seg=5).box(V(-0.19, -0.225, 0.22), V(-0.09, -0.205, 0.37), 0.004))))
    # the lifeguard, and what's missing
    c = V(-0.62, -2.06, WZ)

    def tower(q):
        for sx in S2:
            for sy in S2:
                q.tube([V(sx * 0.2, sy * 0.2, 0), V(sx * 0.14, sy * 0.14, 0.62)], [0.02, 0.02], seg=6)
        for z in (0.14, 0.3, 0.46):
            w = 0.2 - 0.06 * z / 0.62
            q.box(V(-w, -w - 0.02, z), V(w, -w + 0.02, z + 0.03), 0.004)
        q.box(V(-0.18, -0.17, 0.62), V(0.18, 0.18, 0.66), 0.008)
        q.box(V(-0.18, 0.15, 0.66), V(0.18, 0.19, 1.0), 0.008)
    p, d = stand('lifeguard', 'paint', c, (0.2, 0.2), 1.2, tower, h(c.y), 24)
    g = at_(c + Z * GAP, 24) @ Matrix.Translation(V(0, 0.02, 0.53)) @ Matrix.Scale(0.85, 4)
    w = body(p, g, 'red', 'skin_b', 'skin_b', 'hair', pose='sit', arms=((-0.07, -0.15, 0.62), (0.07, -0.15, 0.62)), eyes='shut', feet='skin_b')
    w.hat('black', lambda q: [q.cyl(V(s * 0.03, -0.12, 0.637), 0.026, 0.08, axis=Y, r2=0.02, seg=10) for s in S2])
    cap('red')(w)
    d('white', lambda q: q.box(V(-0.3, -0.215, 0.33), V(0.3, -0.19, 0.55), 0.006))
    d('red', lambda q: K.letters(q, 'GEEN ZEE', facing(V(0, -0.2155, 0.44), -Y), 0.105, 0.01, 0.003, curve=1), True)
    d('red', lambda q: K.torus(q, V(-0.215, 0.05, 0.4), 0.11, 0.035, axis=X, seg=18, ring=7))
    d('white', lambda q: [q.box(V(-0.252, 0.05 + 0.11 * math.cos(a) - 0.024, 0.4 + 0.11 * math.sin(a) - 0.024), V(-0.178, 0.05 + 0.11 * math.cos(a) + 0.024, 0.4 + 0.11 * math.sin(a) + 0.024), 0.006) for a in span(0.8, 0.8 + 2 * PI, 4)[:-1]])
    c = V(-0.72, -2.72, WZ)
    p, d = stand('beach_sign', 'wood', c, (0.165, 0.165), 0.72, lambda q: q.box(V(-0.025, -0.02, 0), V(0.025, 0.02, 0.66), 0.004) and q.box(V(-0.29, -0.04, 0.42), V(0.24, -0.015, 0.58), 0.006, tilt(V(0, 0, 0.5), -4, 'Y')) and q.prism([V(-0.22, -0.04, 0.24), V(0.2, -0.04, 0.24), V(0.29, -0.04, 0.31), V(0.2, -0.04, 0.38), V(-0.22, -0.04, 0.38)], V(0, 0.025, 0)), h(c.y), 22, at=(0, 0, 0.66))
    d('blue', lambda q: K.letters(q, 'STRAND', facing(V(-0.03, -0.0405, 0.5), -Y) @ Matrix.Rotation(math.radians(4), 4, 'Z'), 0.1, 0.008, 0.003, curve=1), True)
    d('blue', lambda q: K.letters(q, 'ZEE VOLGT', facing(V(0.0, -0.0405, 0.31), -Y), 0.068, 0.008, 0.002, curve=1), True)
    # suncream for a big back
    c = V(0.42, -2.02, WZ)
    folk('big_back', 'skin', c, 205, 0.72, h(c.y), legs='skin', hair='hair_b', feet='skin', mouth='smile', arms=((-0.2, -0.03, 0.3), (0.2, -0.03, 0.3)),
         dress=lambda w: (trunks('green')(w), w.on('white', lambda q: q.box(V(-0.075, 0.088, 0.3), V(0.0, 0.105, 0.5), 0.006))))
    c = V(0.05, -2.4, WZ)
    folk('roller', 'pink', c, 118, 0.66, h(c.y), legs='skin', hair='hair_d', style='bun', feet='skin', arms=((-0.17, -0.06, 0.32), (0.12, -0.24, 0.5)),
         dress=lambda w: (w.on('steel', lambda q: q.tube([V(0.12, -0.24, 0.48), V(0.12, -0.27, 0.6), V(0.06, -0.33, 0.62)], [0.011] * 3, seg=5)), w.on('white', lambda q: q.cyl(V(0.0, -0.34, 0.62), 0.036, 0.15, axis=X, seg=12)), w.on('orange', lambda q: q.cyl(V(-0.17, -0.09, 0.2), 0.055, 0.17, seg=10)), brim('cream', 'pink', 0.16)(w)))
    # buried in more sand than there is
    c = V(-0.42, -3.42, WZ)

    def mound(q):
        K.blend(q, [(V(0, -0.02, 0.0), (0.27, 0.3, 0.13)), (V(0.04, -0.12, 0.02), (0.18, 0.18, 0.12))], 0.05)
    p, d = stand('buried', 'sand_b', c, (0.24, 0.26), 0.33, mound, h(c.y), 18, at=(0, -0.13, 0.135))
    H = Matrix.Translation(V(0, 0.13, -0.41))
    d('skin', lambda q: K.into(q, lambda t: t.blob(V(0, -0.005, 0.62), (0.08, 0.082, 0.09), seg=12, rings=8).blob(V(0, -0.088, 0.61), (0.018, 0.02, 0.02), seg=7, rings=5), H))
    d('hair', lambda q: K.into(q, lambda t: t.blob(V(0, 0.018, 0.655), (0.087, 0.081, 0.073), seg=10, rings=6).blob(V(0, -0.075, 0.585), (0.04, 0.016, 0.012), seg=8, rings=5), H))
    d('black', lambda q: K.into(q, lambda t: [t.blob(V(s * 0.03, -0.079, 0.637), (0.0095, 0.008, 0.013), seg=6, rings=4) for s in S2], H))
    d('blue', lambda q: q.cyl(V(-0.2, -0.22, 0.12), 0.05, 0.12, r2=0.065, seg=10, axis=V(0.3, 0, 1)))
    z = 1.42
    f = Fine()
    f.px.box(V(c.x - 0.17, c.y - 0.17, z - 0.46), V(c.x + 0.17, c.y + 0.17, z - GAP))
    f.look(lambda q: [q.tube([V(c.x + s * 0.07, c.y, z - GAP - 0.002), V(c.x + s * 0.075, c.y, z - 0.2), V(c.x + s * 0.075, c.y - 0.03 - 0.03 * s, z - 0.36)], [0.055, 0.045, 0.036], seg=9).blob(V(c.x + s * 0.075, c.y - 0.075 - 0.03 * s, z - 0.4), (0.04, 0.085, 0.035), seg=9, rings=6) for s in S2])
    p = part('his_legs', 'skin', f)
    q = Shape()
    for s in S2:
        q.tube([V(c.x + s * 0.068, c.y, z - GAP - 0.001), V(c.x + s * 0.072, c.y, z - 0.13)], [0.066, 0.07], seg=10)
    deco(p, 'blue', q)
    scr(p, V(c.x, c.y - 0.06, z - 0.44), -Z, True)
    anchor(WING[-1, 'low', 1], V(c.x, c.y, z), -Z)
    # a crab with a parking ticket
    c = V(0.12, -3.44, WZ)
    p, d = stand('crab', 'red', c, (0.165, 0.165), 0.18, lambda q: q.blob(V(0, 0, 0.1), (0.14, 0.1, 0.065), seg=14, rings=8) and [q.tube([V(s * 0.1, 0.02 + y, 0.08), V(s * 0.18, 0.02 + 1.6 * y, 0.1), V(s * 0.21, 0.02 + 1.8 * y, 0.01)], [0.014, 0.012, 0.005], seg=5) for s in S2 for y in (-0.03, 0.02, 0.07)] and [q.tube([V(s * 0.1, -0.05, 0.1), V(s * 0.17, -0.12, 0.12), V(s * 0.13, -0.17, 0.16)], [0.018, 0.016, 0.02], seg=6).blob(V(s * 0.12, -0.18, 0.19), (0.04, 0.025, 0.05), seg=8, rings=6) for s in S2], h(c.y), -28, at=(0, 0.02, 0.165))
    d('white', lambda q: [q.blob(V(s * 0.04, -0.075, 0.2), (0.024,) * 3, seg=8, rings=6) for s in S2] and [q.tube([V(s * 0.035, -0.06, 0.13), V(s * 0.04, -0.07, 0.19)], [0.009] * 2, seg=5) for s in S2])
    d('black', lambda q: [q.blob(V(s * 0.04, -0.094, 0.203), (0.01, 0.008, 0.012), seg=6, rings=4) for s in S2])


# ===================================================================== the right wing: the campsite =====================================================================
def camp():
    h = lambda y: WING[1, 0 if y < WY[1] else 1 if y < WY[2] else 2]  # noqa: E731
    for k in range(3):
        q = Shape()
        ys = span(WY[k] + 0.1, WY[k + 1] - 0.1, 5)
        rr = random.Random(k)
        spots = [V(rr.uniform(TRAIL(y)[0] + 0.2, LEAD(y)[0] - 0.25), y, WZ) for y in ys for _ in range(4)]
        K.tufts(q, spots, rr, (0.05, 0.1), 4)
        deco(WING[1, k], 'turf_b', q)
    # a tent, with feet
    c = V(0.62, 2.78, WZ)

    def tunnel(q, k0=0.0, k1=1.0, r=0.34, d=0.0):
        rows = []
        for i in range(7):
            v = k0 + (k1 - k0) * i / 6
            y = -0.44 + 0.88 * v
            s = 0.86 + 0.14 * math.sin(PI * v) - 0.035 * abs(math.sin(3 * PI * v))
            rows.append([V((r + d) * s * math.cos(a) * 1.2, y, max(0.0, (r + d) * s * 1.45 * math.sin(a))) for a in span(0, PI, 10)])
        inner_ = [[V(p.x * 0.95, p.y, max(0.0, p.z - 0.02)) for p in row] for row in rows]
        K.slab_into(q.bm, rows, inner_, True)
    p, d = stand('tent', 'tent', c, (0.4, 0.44), 0.5, tunnel, h(c.y), 168, at=(0, 0.02, 0.485))
    d('tent_b', lambda q: [K.loft(q, [[V(0.345 * s * math.cos(a) * 1.2, y + dy, 0.345 * s * 1.45 * math.sin(a) + 0.002) for dy in (-0.02, 0.02)] + [V(0.33 * s * math.cos(a) * 1.2, y + dy, 0.33 * s * 1.45 * math.sin(a)) for dy in (0.02, -0.02)] for a in span(0.02, PI - 0.02, 10)]) for y, s in ((-0.42, 0.9), (-0.15, 1.0), (0.15, 1.0), (0.42, 0.9))])
    d('dark', lambda q: q.prism([V(0.33 * 0.86 * 1.2 * math.cos(a), 0.4, 0.33 * 0.86 * 1.45 * math.sin(a)) for a in span(0, PI, 10)], V(0, 0.01, 0)) and q.prism([V(0.4 * x, y, 0.012) for x, y in ((-0.8, -0.4), (0.8, -0.4), (0.8, 0.4), (-0.8, 0.4))], Z * 0.004))
    d('blue', lambda q: K.blend(q, [(V(-0.13, 0.0, 0.08), (0.12, 0.36, 0.08)), (V(0.14, 0.02, 0.08), (0.12, 0.34, 0.08))], 0.06))
    d('skin', lambda q: [q.blob(V(x, -0.46, 0.1), (0.03, 0.035, 0.055), seg=8, rings=6) for x in (-0.19, -0.1, 0.1, 0.19)] and [q.tube([V(x, -0.3, 0.07), V(x, -0.45, 0.06)], [0.035, 0.03], seg=7) for x in (-0.19, -0.1, 0.1, 0.19)])
    d('rope', lambda q: [q.tube([V(s * 0.3, y, 0.36), V(s * 0.56, y * 1.25, 0.0)], [0.006] * 2, seg=4) for s in S2 for y in (-0.42, 0.42)])
    # the barbecue: a little too well done
    c = V(-0.8, 2.3, WZ)
    p, d = stand('barbecue', 'dark', c, (0.2, 0.2), 0.5, lambda q: [q.tube([V(0.17 * math.cos(a), 0.17 * math.sin(a), 0), V(0.1 * math.cos(a), 0.1 * math.sin(a), 0.32)], [0.014, 0.014], seg=5) for a in span(0.5, 0.5 + 2 * PI, 3)[:-1]] and q.lathe([(0.02, 0.28), (0.14, 0.31), (0.2, 0.39), (0.205, 0.43)], seg=18), h(c.y), 0, at=(0, 0, 0.5), more=())
    d('metal', lambda q: K.torus(q, V(0, 0, 0.43), 0.205, 0.012, seg=20, ring=5) and [q.box(V(-math.sqrt(0.2 ** 2 - y * y), y - 0.006, 0.43), V(math.sqrt(0.2 ** 2 - y * y), y + 0.006, 0.44), 0) for y in span(-0.16, 0.16, 6)])
    d('fire', lambda q: q.cyl(V(0, 0, 0.405), 0.18, 0.03, seg=14) and [q.blob(V(0.09 * math.cos(a), 0.09 * math.sin(a) - 0.02, 0.5), (0.03, 0.03, 0.1 + 0.03 * math.sin(3 * a)), seg=6, rings=5) for a in (0.4, 2.2, 4.0)])
    d('black', lambda q: [K.blend(q, [(V(x - 0.02, y, 0.455), (0.04, 0.03, 0.02)), (V(x + 0.03, y + 0.01, 0.455), (0.035, 0.035, 0.02))], 0.02) for x, y in ((-0.08, 0.06), (0.05, -0.09), (-0.05, -0.05))])
    c = V(-0.38, 2.06, WZ)
    folk('cook', 'white', c, -108, 0.7, h(c.y), hair='hair_d', arms=((-0.14, -0.2, 0.42), (0.19, -0.1, 0.36)), eyes='open', mouth='o', half=0.17,
         dress=lambda w: (w.on('red', lambda q: q.box(V(-0.1, -0.118, 0.14), V(0.1, -0.095, 0.46), 0.01)), w.hat('white', lambda q: q.cyl(V(0, 0.005, 0.72), 0.08, 0.06, seg=12) and q.blob(V(0, 0.005, 0.77), (0.1, 0.1, 0.045), seg=12, rings=6)),
                          w.on('red', lambda q: q.cyl(V(0.2, -0.13, 0.26), 0.05, 0.2, seg=10)), w.on('black', lambda q: q.tube([V(0.2, -0.13, 0.36), V(0.2, -0.2, 0.41), V(0.2, -0.27, 0.36)], [0.014, 0.014, 0.022], seg=6)), w.on('steel', lambda q: q.tube([V(-0.14, -0.2, 0.42), V(-0.13, -0.34, 0.5)], [0.01, 0.01], seg=5).box(V(-0.17, -0.42, 0.485), V(-0.09, -0.33, 0.5), 0.003))))
    # one toilet
    c = V(1.27, 2.02, WZ)
    p, d = stand('toilet', 'teal', c, (0.24, 0.24), 1.02, lambda q: q.box(V(-0.24, -0.24, 0.03), V(0.24, 0.24, 0.92), 0.02), h(c.y), 250)
    d('white', lambda q: q.box(V(-0.27, -0.27, 0.0), V(0.27, 0.27, 0.05), 0.012) and q.prism([V(-0.28, -0.28, 0.92), V(0.28, -0.28, 0.92), V(0.24, -0.28, 0.99), V(0, -0.28, 1.02), V(-0.24, -0.28, 0.99)], V(0, 0.56, 0)))
    d('hull_b', lambda q: q.box(V(-0.17, -0.256, 0.08), V(0.17, -0.236, 0.84), 0.006))
    d('trim', lambda q: K.heart(q, facing(V(0, -0.262, 0.68), -Y), 0.07, 0.008) and q.box(V(0.11, -0.28, 0.42), V(0.145, -0.25, 0.5), 0.004))
    d('g_red', lambda q: q.box(V(-0.13, -0.262, 0.5), V(0.02, -0.255, 0.56), 0))
    d('white', lambda q: K.letters(q, 'BEZET', facing(V(-0.055, -0.2625, 0.53), -Y), 0.036, 0.006, 0.001, curve=1), True)
    d('white', lambda q: K.letters(q, 'WC', facing(V(0, -0.2565, 0.3), -Y), 0.11, 0.008, 0.003, curve=1), True)
    c = V(0.72, 1.93, WZ)
    folk('in_a_hurry', 'orange', c, 96, 0.68, h(c.y), legs='skin', hair='hair', arms=((-0.05, -0.12, 0.27), (0.06, -0.12, 0.27)), mouth='o', eyes='shut', feet='blue', nod=8,
         dress=lambda w: (trunks('denim')(w), w.on('white', lambda q: K.hoop(q, [(0.018, -0.045), (0.05, -0.045), (0.05, 0.045), (0.018, 0.045)], V(0.17, 0.02, 0.42), axis=Y, seg=12))))
    c = V(0.23, 2.2, WZ)
    folk('next_in_line', 'plum', c, 78, 0.62, h(c.y), legs='skin_b', skin='skin_b', hair='hair', style='bun', arms=((-0.15, -0.13, 0.4), (0.13, -0.17, 0.42)), feet='pink',
         dress=lambda w: (w.on('white', lambda q: [K.hoop(q, [(0.018, -0.045), (0.05, -0.045), (0.05, 0.045), (0.018, 0.045)], V(0.0, -0.2, 0.36 + 0.095 * k), axis=Z, seg=12) for k in range(4)])))
    # the only song he knows
    c = V(-0.62, 3.0, WZ)
    g = at_(c + Z * GAP, 128)
    f = Fine()
    f.px.box(V(-0.2, -0.2, 0), V(0.2, 0.18, 0.74), 0, g)
    f.look(lambda q: K.into(q, lambda t: t.cyl(V(0, 0.03, 0.09), 0.09, 0.44, axis=X, seg=12, bev=0.01), g))
    p = part('guitarist', 'wood_b', f)
    w = body(p, g @ Matrix.Translation(V(0, 0.02, -0.02)), 'green', 'denim', hair='hair_b', style='long', pose='sit', arms=((-0.1, -0.15, 0.34), (0.24, -0.13, 0.46)), eyes='shut', mouth='o', nod=-10, tip=8)
    gt = K.frame(V(-0.06, -0.165, 0.34), V(0.93, 0.03, 0.36).normalized(), V(-0.36, 0, 0.93).normalized(), -Y)
    w.on('orange', lambda q: q.cyl(gt @ V(-0.04, 0, 0), 0.095, 0.05, axis=Y, seg=14).cyl(gt @ V(0.09, 0, 0), 0.07, 0.05, axis=Y, seg=12))
    w.on('wood_b', lambda q: q.cyl(gt @ V(0.0, 0, 0.026), 0.035, 0.006, axis=Y, seg=12).box(V(0.1, -0.016, 0.0), V(0.4, 0.016, 0.034), 0.003, gt).box(V(0.4, -0.028, 0.0), V(0.47, 0.028, 0.03), 0.004, gt))
    scr(p, w.g @ w.head @ V(0, 0.012, 0.736), Z, True)
    anchor(h(c.y), c, Z)
    c = V(-0.24, 3.42, WZ)
    p, d = stand('campfire', 'rock', c, (0.2, 0.2), 0.3, lambda q: [q.blob(V(0.17 * math.cos(a), 0.17 * math.sin(a), 0.03), (0.055, 0.045, 0.045), seg=7, rings=5) for a in span(0, 2 * PI, 8)[:-1]], None, 0, at=(0.0, 0.0, 0.3))
    d('wood_b', lambda q: [q.tube([V(0.12 * math.cos(a), 0.12 * math.sin(a), 0.03), V(-0.02 * math.cos(a), -0.02 * math.sin(a), 0.2)], [0.025, 0.018], seg=6) for a in span(0.3, 0.3 + 2 * PI, 5)[:-1]])
    d('fire', lambda q: [q.blob(V(0.05 * math.cos(a), 0.05 * math.sin(a), 0.15), (0.035, 0.035, 0.12 + 0.03 * math.sin(2 * a)), seg=7, rings=6) for a in (0.2, 2.3, 4.4)])
    c = V(0.2, 3.36, WZ)
    folk('marshmallow', 'red', c, -88, 0.5, h(c.y), hair='hair_c', skin='skin_b', arms=((-0.13, -0.2, 0.42), (0.13, -0.18, 0.4)), mouth='smile',
         dress=lambda w: (w.on('wood', lambda q: q.tube([V(0.0, -0.14, 0.4), V(0.0, -0.42, 0.44)], [0.009, 0.006], seg=5)), w.on('white', lambda q: q.cyl(V(0, -0.45, 0.445), 0.035, 0.06, axis=Y, seg=10))))
    c = V(-0.02, 2.74, WZ)
    folk('washing_up', 'blue', c, 160, 0.66, h(c.y), hair='hair', legs='khaki', arms=((-0.16, -0.2, 0.36), (0.16, -0.2, 0.36)), nod=6,
         dress=lambda w: (w.on('red', lambda q: q.cyl(V(0, -0.23, 0.36), 0.14, 0.1, r2=0.17, seg=16)), w.on('white', lambda q: [q.cyl(V(-0.05 + 0.045 * k, -0.24 + 0.01 * k, 0.45 + 0.012 * k), 0.085, 0.012, axis=V(1, 0.1 * k, 0.4), seg=14) for k in range(4)]), brim('khaki', 'black', 0.15)(w)))


# ===================================================================== who else is on the road =====================================================================
def safari():
    """The Martians from the rover are on holiday as well. They're watching people."""
    c = V(2.98, -2.95, 2.42)
    f = Fine()
    prof = [(0.3, -0.34), (0.62, -0.22), (0.98, -0.07), (1.0, -0.02), (0.96, -0.006)]
    K.turned(f, prof, c, seg=36, coarse=18)
    p = part('saucer_low', 'saucer_b', f)
    q = Shape()
    for a in span(0, 2 * PI, 9)[:-1]:
        q.blob(c + V(0.8 * math.cos(a), 0.8 * math.sin(a), -0.145), (0.05, 0.05, 0.035), seg=8, rings=5)
    deco(p, 'lamp', q)
    q = Shape()
    q.cyl(c + V(0, 0, -0.36), 0.24, 0.06, r2=0.2, seg=20, axis=-Z)
    deco(p, 'glow', q)
    for a, mc in ((2.0, 0.0), (5.0, 0.3)):
        scr(p, c + V(0.46 * math.cos(a), 0.46 * math.sin(a), -0.28), V(0.35 * math.cos(a), 0.35 * math.sin(a), -1), not mc, mc)
    f = Fine()
    K.turned(f, [(0.93, 0.004), (1.0, 0.012), (0.98, 0.05), (0.86, 0.12), (0.8, 0.15)], c, seg=36, coarse=18)
    dk = part('saucer', 'saucer', f)
    anchor(p, c + V(0.3, 0.3, -0.006), Z)
    q = Shape()
    for a in span(0, 2 * PI, 12)[:-1]:
        q.cyl(c + V(0.86 * math.cos(a), 0.86 * math.sin(a), 0.24), 0.012, 0.26, seg=5)
    K.torus(q, c + Z * 0.37, 0.86, 0.02, seg=40, ring=6)
    deco(dk, 'trim', q)
    q = Shape()
    K.torus(q, c + Z * 0.02, 1.0, 0.03, seg=40, ring=6)
    deco(dk, 'saucer_b', q)
    th = -0.42                          # the sign bends along with the rail
    for s_, a0, a1 in (('MENSENSAFARI', -1.98, -0.62),):
        q = Shape()
        K.slab_into(q.bm, [[c + V(0.89 * math.cos(a), 0.89 * math.sin(a), z) for z in (0.12, 0.33)] for a in span(a0, a1, 12)], [[c + V(0.875 * math.cos(a), 0.875 * math.sin(a), z) for z in (0.12, 0.33)] for a in span(a0, a1, 12)], True)
        deco(dk, 'yellow', q)
        q = K.letters(Shape(), s_, Matrix.Identity(4), 0.115, 0.012, 0.004, 1.06, curve=1)
        for v in q.bm.verts:
            x, y, z = v.co
            a = (a0 + a1) / 2 + x / 0.892
            v.co = c + V((0.892 + z) * math.cos(a), (0.892 + z) * math.sin(a), 0.225 + y)
        decal(deco(dk, 'dark', q))
    del th
    for a, mc in ((0.3, 0.0), (2.6, 0.2)):
        scr(dk, c + V(0.91 * math.cos(a), 0.91 * math.sin(a), 0.093), V(0.55 * math.cos(a), 0.55 * math.sin(a), 0.9), not mc, mc)
    z = 0.15
    pith = lambda d: (d('khaki', lambda q: q.lathe([(0.2, 0.468), (0.2, 0.48), (0.125, 0.5), (0.115, 0.56), (0.06, 0.61), (0.0, 0.62)], seg=16)), d('wood_b', lambda q: K.torus(q, V(0, 0, 0.507), 0.123, 0.012, seg=16, ring=4)))  # noqa: E731
    martian('guide', c + V(0.38, 0.12, z), -62, 'mars', 1, None, None, hands=((-0.08, -0.24, 0.3), (0.3, -0.12, 0.5)), host=dk, top=0.62, extra=lambda d: (pith(d), d('white', lambda q: q.cyl(V(-0.06, -0.3, 0.29), 0.035, 0.2, axis=-Y, r2=0.1, seg=14)), d('red', lambda q: q.cyl(V(-0.06, -0.4, 0.29), 0.102, 0.012, axis=-Y, seg=14))))
    martian('photographer', c + V(-0.42, -0.08, z), -40, 'mars_b', 2, 'smile', None, hands=((-0.12, -0.24, 0.4), (0.12, -0.24, 0.4)), host=dk, top=0.62, extra=lambda d: (pith(d), d('black', lambda q: q.box(V(-0.1, -0.27, 0.33), V(0.1, -0.18, 0.45), 0.01).cyl(V(0, -0.3, 0.39), 0.045, 0.1, axis=Y, seg=12)), d('glass_d', lambda q: q.cyl(V(0, -0.352, 0.39), 0.036, 0.006, axis=Y, seg=12))))
    martian('first_time', c + V(0.0, 0.48, z), -48, 'mars', 3, 'o', None, hands=((-0.26, -0.14, 0.44), (0.26, -0.14, 0.44)), host=dk, top=0.62, size=0.85, extra=lambda d: (pith(d), d('paint', lambda q: q.box(V(-0.12, -0.2, 0.1), V(0.12, -0.18, 0.22), 0.004)), d('red', lambda q: K.letters(q, 'AAH', facing(V(0, -0.2005, 0.16), -Y), 0.07, 0.006, 0.002, curve=1), True)))


def speed_trap():
    """The police have been here since nine o'clock. Nothing has come by yet that was too fast."""
    c = V(2.7, 2.95, 2.0)
    rr = random.Random(4)
    pits = [(V(rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(-0.35, 0.6)).normalized(), rr.uniform(0.2, 0.42)) for _ in range(16)]

    def rough(v):
        v = v.normalized()
        d = 1.0 + 0.1 * noise.noise(v * 1.7) + 0.05 * noise.noise(v * 4.1)
        for n, w in pits:
            u = (v - n).length / w
            if u < 1.25:
                d += (-0.13 * (1 - u * u) if u < 1 else 0.0) + 0.045 * math.exp(-((u - 1) / 0.16) ** 2)
        p_ = v * d
        return V(p_.x, p_.y, min(p_.z, 0.42))
    f = Fine()
    f.look(lambda q: q.blob(c, (0.88, 0.7, 0.62), seg=34, rings=22, shape=rough))
    f.px.blob(c, (0.86, 0.68, 0.61), 12, 8, shape=lambda v: V(v.x, v.y, min(v.z, 0.425)))
    p = part('asteroid', 'rock', f)
    q = Shape()
    for x, y, r_ in ((-0.02, -0.34, 0.07), (0.5, -0.2, 0.05), (-0.6, 0.2, 0.06)):
        q.blob(c + V(x, y, 0.62 * 0.42 + 0.02), (r_, r_ * 0.8, r_ * 0.7), seg=7, rings=5)
    deco(p, 'rock_b', q)
    scr(p, c + V(0, -0.0, -0.58), -Z, True)
    scr(p, c + V(0.8, 0.02, 0.0), X, False, 0.25)
    z = c.z + 0.62 * 0.42 - 0.003
    o = V(c.x + 0.26, c.y + 0.05, z)
    # asleep on a folding chair
    g = at_(o + Z * GAP, 196)
    f = Fine()
    f.px.box(V(-0.2, -0.2, 0), V(0.2, 0.2, 0.72), 0, g)
    f.look(lambda q: K.into(q, lambda t: t.box(V(-0.16, -0.14, 0.17), V(0.16, 0.14, 0.19), 0.004).box(V(-0.16, 0.13, 0.17), V(0.16, 0.15, 0.48), 0.004) and [t.tube([V(s * 0.16, y, 0), V(s * 0.16, -y, 0.36 if y > 0 else 0.18)], [0.011] * 2, seg=5) for s in S2 for y in (-0.15, 0.15)], g))
    s_ = part('officer', 'yellow', f)
    w = body(s_, g @ Matrix.Translation(V(0, 0.02, -0.01)), 'navy', 'navy', hair='hair_d', pose='sit', arms=((-0.05, -0.12, 0.34), (0.06, -0.13, 0.32)), eyes='shut', mouth='o', nod=-16, tip=12)
    cap('navy', 'yellow')(w)
    w.on('yellow', lambda q: q.box(V(-0.09, -0.125, 0.4), V(0.09, -0.08, 0.43), 0.004))
    scr(s_, w.g @ w.head @ V(0, 0.012, 0.745), w.g.to_3x3() @ w.head.to_3x3() @ Z, True)
    anchor(p, o, Z)
    o = V(c.x - 0.32, c.y - 0.08, z)
    t_, d = stand('speed_camera', 'blue', o, (0.17, 0.17), 0.86, lambda q: q.box(V(-0.13, -0.12, 0.44), V(0.13, 0.12, 0.8), 0.015).cyl(V(0, 0, 0.22), 0.03, 0.44, seg=8).cyl(V(0, 0, 0.02), 0.14, 0.04, seg=14), p, 196, at=(0, 0, 0.8))
    d('white', lambda q: q.box(V(-0.137, -0.13, 0.66), V(0.137, 0.13, 0.7), 0.004))
    d('glass_d', lambda q: q.cyl(V(-0.045, -0.125, 0.745), 0.035, 0.03, axis=Y, seg=12).cyl(V(0.05, -0.125, 0.745), 0.02, 0.03, axis=Y, seg=8))
    d('dark', lambda q: q.box(V(-0.105, -0.126, 0.48), V(0.105, -0.118, 0.62), 0.003))
    d('g_red', lambda q: K.letters(q, '80', facing(V(0, -0.1265, 0.55), -Y), 0.09, 0.008, 0.003, curve=1), True)
    d('rope', lambda q: [q.tube([V(0.13 * math.cos(a), -0.13 + 0.0, 0.45), V(0.19 * math.cos(a), -0.15, 0.3), V(0.13 * math.cos(a), -0.12, 0.2)], [0.003] * 3, seg=3) for a in (0.2, 0.9, 1.6)])


def behind_them():
    """Somebody has been behind the caravan since Mars."""
    c = V(-4.72, 1.22, 1.62)
    t = 90 + YAW - 6
    g = at_(c, t)
    f = Fine()
    f.px.box(V(-0.36, -0.6, 0.02), V(0.36, 0.56, 0.42), 0, g)
    f.look(lambda q: K.into(q, lambda s: K.blend(s, [(V(0, -0.24, 0.17), (0.37, 0.36, 0.17)), (V(0, 0.22, 0.19), (0.4, 0.38, 0.2))], 0.055), g))
    p = part('hothead', 'orange', f)
    k = lambda m, fn: deco(p, m, K.into(Shape(), fn, g))  # noqa: E731
    k('metal', lambda q: q.box(V(-0.3, -0.64, 0.05), V(0.3, -0.56, 0.12), 0.02) and [q.cyl(V(s * 0.26, 0.6, 0.18), 0.1, 0.14, axis=Y, seg=14, r2=0.075) for s in S2])
    k('lamp', lambda q: [q.blob(V(s * 0.21, -0.53, 0.22), (0.07, 0.05, 0.07), seg=10, rings=7) for s in S2])
    k('fire', lambda q: [q.blob(V(s * 0.26, 0.74, 0.18), (0.05, 0.11, 0.05), seg=8, rings=6) for s in S2])
    k('dark', lambda q: q.box(V(-0.2, -0.05, 0.33), V(0.2, 0.3, 0.386), 0.02) and [q.box(V(-0.14, -0.6, 0.14 + 0.03 * j), V(0.14, -0.565, 0.155 + 0.03 * j), 0) for j in range(3)])
    k('glass', lambda q: q.prism([V(-0.26, -0.12, 0.34), V(0.26, -0.12, 0.34), V(0.2, -0.06, 0.6), V(-0.2, -0.06, 0.6)], V(0, 0.015, 0)))
    k('dark', lambda q: K.torus(q, V(-0.02, 0.02, 0.44), 0.07, 0.012, axis=V(0, -1, 0.6), seg=14, ring=5))
    scr(p, g @ V(0, -0.38, 0.335), Z, True)
    scr(p, g @ V(0, 0.1, 0.02), -Z, False, 0.3)
    f = Fine()
    b = g @ Matrix.Translation(V(0, 0.16, 0.21)) @ Matrix.Scale(0.92, 4)
    f.px.box(V(-0.17, 0.0, 0.427), V(0.17, 0.34, 0.9), 0, g)
    f.look(lambda q: K.into(q, lambda s: s.blob(V(0, 0, 0.33), (0.08, 0.07, 0.08), seg=8, rings=5), b))
    o = part('honker', 'plum', f)
    w = body(o, b, 'plum', hair='hair', pose='float', arms=((-0.03, -0.14, 0.3), (0.2, -0.14, 0.68)), mouth='o', nod=-4)
    w.hat('black', lambda q: [K.bar(q, V(s * 0.055, -0.08, 0.68), V(s * 0.012, -0.088, 0.655), 0.012, 0.012) for s in S2] and q.blob(V(0, -0.082, 0.57), (0.03, 0.012, 0.026), seg=9, rings=6))
    w.hat('burnt', lambda q: q.blob(V(0, -0.005, 0.615), (0.0815, 0.083, 0.085), seg=12, rings=8))
    scr(o, w.g @ w.head @ V(0, 0.012, 0.736), Z, True)
    anchor(p, g @ V(0, 0.17, 0.42), Z)
    # and this one overtakes them all
    c = V(-1.9, -3.35, 2.2)
    p, d = stand('snail', 'snail', c, (0.2, 0.32), 0.44, lambda q: q.blob(V(0, 0, 0.05), (0.02,) * 3, seg=6, rings=4), None, 78, at=(0, 0.08, 0.42), more=((V(0, 0.05, 0.0), -Z, 0.2),))
    K.snail(d, 1.15, line='trim')
    d('red', lambda q: q.blob(V(0, -0.22, 0.205), (0.07, 0.075, 0.055), seg=12, rings=7))
    d('white', lambda q: [q.cyl(V(s * 0.125, 0.07, 0.24), 0.085, 0.012, axis=X, seg=14) for s in S2])
    d('dark', lambda q: [K.letters(q, '7', facing(V(s * 0.131, 0.07, 0.24), X * s), 0.1, 0.008, 0.004, curve=1) for s in S2], True)
    d('metal', lambda q: [q.cyl(V(s * 0.09, 0.3, 0.1), 0.045, 0.16, axis=Y, seg=10, r2=0.035) for s in S2])
    d('fire', lambda q: [q.blob(V(s * 0.09, 0.45, 0.1), (0.035, 0.1, 0.035), seg=8, rings=6) for s in S2])


# ===================================================================== inside the ship =====================================================================
def bench(q, w, d, h, back=0.3):
    q.box(V(-w, -d, 0.05), V(w, d, h), 0.025)
    q.box(V(-w, d - 0.03, 0.05), V(w, d + 0.05, h + back), 0.025)


def sitter(name, coat, c, turn, seat, h, host, mc=0.0, half=0.165, **k):
    """Somebody on a seat: c is a spot on the seat (its top), seat how far that is above the floor. One screw on the head, a hidden one under them."""
    s = h / 0.72
    c = Vector(c)
    f = Fine()
    top = 0.73 * s - 0.2 * s
    f.px.box(V(-half, -half, GAP), V(half, half, top), 0, at_(c, turn))
    g = at_(c + Z * GAP, turn, s) @ Matrix.Translation(V(0, 0.02, -0.187))
    f.look(lambda q: K.into(q, lambda t: t.blob(V(0, 0, 0.32), (0.08, 0.07, 0.07), seg=8, rings=5), g))
    p = part(name, coat, f, mc)
    w = body(p, g, coat, pose='sit', **k)
    t = w.g @ w.head @ V(0, 0.012, 0.736)
    t.z = max(t.z, c.z + top)
    scr(p, t, Z, True, mc)
    if host is not None:
        anchor(host, c, Z, mc)
    return p, w


def sign_in_hands(w, s, m='red', fit=0.24, at=V(0, -0.23, 0.44), size=(0.15, 0.08), h=0.075):
    w.on('paint', lambda q: q.box(at + V(-size[0], -0.008, -size[1]), at + V(size[0], 0.008, size[1]), 0.004))
    q = K.letters(Shape(), s, Matrix.Identity(4), h, 0.008, 0.003, 1.05, curve=1)
    xs = [v.co.x for v in q.bm.verts]
    k = min(1.0, fit / (max(xs) - min(xs)))
    K.place(q, w.g @ w.body @ facing(at + V(0, -0.0085, 0), -Y) @ Matrix.Diagonal((k, k, 1, 1)))
    decal(deco(w.p, m, q))


def bridge():
    fl = HEAD['floor']
    # the console, and the speed

    def desk(q):
        q.box(V(-0.55, -0.12, 0.0), V(0.55, 0.14, 0.3), 0.02)
        q.box(V(-0.57, -0.15, 0.27), V(0.57, 0.15, 0.31), 0.012, tilt(V(0, 0.15, 0.3), -14))
    p, d = stand('console', 'frame_b', V(3.56, 0, HF), (0.55, 0.165), 0.36, desk, fl, -90, at=(-0.02, 0.13, 0.36))
    dial = tilt(V(0, 0.15, 0.3), -14)
    d('white', lambda q: q.cyl(dial @ V(0.27, 0.0, 0.32), 0.12, 0.02, seg=22), False)
    d('trim', lambda q: K.torus(q, dial @ V(0.27, 0.0, 0.325), 0.122, 0.014, axis=dial.to_3x3() @ Z, seg=22, ring=5))
    d('red', lambda q: K.bar(q, dial @ V(0.27, 0.0, 0.336), dial @ V(0.195, -0.055, 0.336), 0.016, 0.006))
    d('screen', lambda q: [q.box(dial @ V(x - 0.09, -0.08, 0.31), dial @ V(x + 0.09, 0.08, 0.316), 0) for x in (-0.42, -0.2)], False)
    d('g_red', lambda q: [q.blob(dial @ V(0.44 + 0.05 * (k % 2), -0.07 + 0.045 * k, 0.32), (0.014,) * 3, seg=6, rings=4) for k in range(4)])
    # a hula girl that used to stand still at any speed
    d('skin', lambda q: q.tube([V(0.03, 0.08, 0.35), V(0.045, 0.08, 0.42), V(0.03, 0.08, 0.48)], [0.018, 0.024, 0.014], seg=7).blob(V(0.03, 0.08, 0.51), (0.022,) * 3, seg=8, rings=6))
    d('leaf', lambda q: q.cyl(V(0.035, 0.08, 0.385), 0.045, 0.06, r2=0.022, seg=9))

    def chair(q):
        q.cyl(V(0, 0, 0.05), 0.12, 0.05, seg=14)
        q.cyl(V(0, 0, 0.09), 0.04, 0.1, seg=8)
        q.box(V(-0.16, -0.15, 0.12), V(0.16, 0.15, 0.17), 0.02)
        q.box(V(-0.15, 0.12, 0.16), V(0.15, 0.17, 0.52), 0.025, tilt(V(0, 0.15, 0.17), -6))
    seats = []
    for y in (-0.38, 0.38):
        s_, d = stand('pilot_seat', 'throat', V(3.04, y, HF), (0.17, 0.17), 0.18, chair, None, 90, at=False)
        scr(s_, V(3.04 - 0.18, y, HF + 0.24), -X, True)
        seats.append(s_)
    p, w = sitter('captain', 'red', V(3.06, -0.38, HF + 0.18), 90, 0.18, 0.66, seats[0], legs='khaki', hair='hair_c', arms=((-0.13, -0.26, 0.42), (0.23, 0.02, 0.36)), mouth='smile', feet='orange',
                  dress=both(flowers('yellow'), cap('white', 'navy'), shades))
    w.on('dark', lambda q: K.torus(q, V(0, -0.29, 0.42), 0.115, 0.016, axis=V(0, -1, 0.7), seg=18, ring=6))
    w.on('hair_c', lambda q: K.into(q, lambda t: t.blob(V(0, -0.07, 0.575), (0.06, 0.03, 0.04), seg=10, rings=6), w.head @ w.body.inverted()))

    def map_(w):
        rows = [[V(-0.33 + 0.66 * i / 8, -0.25 - 0.045 * (i % 2) - 0.04 * abs(i - 4) / 4 * -1, 0.24 + 0.3 * j / 3 - 0.02 * (i % 2)) for j in range(4)] for i in range(9)]
        w.on('paint', lambda q: K.sheet(q, rows, 0.008, False))
        up = lambda i, j: rows[i][j] + V(0, -0.008, 0)  # noqa: E731
        w.on('red', lambda q: q.tube([up(1, 1), up(2, 2), up(3, 1), up(4, 2), up(5, 2), up(6, 1), up(4, 1), up(2, 1)], [0.007] * 8, seg=3))
        w.on('blue', lambda q: [q.blob(up(i, j), (0.03, 0.008, 0.03), seg=7, rings=4) for i, j in ((1, 2), (3, 2), (6, 2), (7, 1))])
    sitter('navigator', 'blue', V(3.06, 0.38, HF + 0.18), 90, 0.18, 0.64, seats[1], hair='hair_d', style='bun', arms=((-0.24, -0.2, 0.42), (0.24, -0.2, 0.42)), mouth='o', nod=6, tip=-10, dress=map_)
    # a frog in its throat
    c = V(3.3, 0.0, 1.98)
    p, d = stand('frog', 'leaf', c, (0.17, 0.17), 0.27, lambda q: K.blend(q, [(V(0, 0.03, 0.1), (0.13, 0.13, 0.09)), (V(0, -0.05, 0.17), (0.11, 0.09, 0.07))], 0.04) and [q.tube([V(s * 0.1, 0.08, 0.06), V(s * 0.17, -0.02, 0.09), V(s * 0.15, -0.09, 0.012)], [0.045, 0.035, 0.022], seg=7).blob(V(s * 0.055, -0.075, 0.235), (0.035, 0.035, 0.035), seg=9, rings=6) for s in S2], None, 0, at=(0, -0.17, 0.17), n=-Y)
    d('yellow', lambda q: q.blob(V(0, -0.09, 0.09), (0.09, 0.08, 0.075), seg=12, rings=8))
    d('white', lambda q: [q.blob(V(s * 0.058, -0.1, 0.24), (0.023, 0.02, 0.024), seg=8, rings=6) for s in S2])
    d('black', lambda q: [q.blob(V(s * 0.06, -0.117, 0.24), (0.012, 0.008, 0.013), seg=6, rings=4) for s in S2] and q.tube([V(-0.07, -0.128, 0.165), V(0, -0.142, 0.155), V(0.07, -0.128, 0.165)], [0.005] * 3, seg=4))
    d('red', lambda q: K.torus(q, V(0, -0.045, 0.135), 0.108, 0.022, axis=V(0, -0.35, 1), seg=18, ring=6))


def lounge():
    """Upstairs, at the front: the back seat."""
    fl = FLOOR[1, 2]
    z = F1
    b, d = stand('back_seat', 'plum', V(1.56, 0, z), (1.0, 0.18), 0.2, lambda q: bench(q, 1.0, 0.16, 0.2, 0.32), fl, 90, at=False, more=())
    scr(b, V(1.57, -0.865, z + 0.2 + GAP), Z, True)
    scr(b, V(1.57, 0.865, z + 0.2 + GAP), Z, False, 0.3)
    d('pink', lambda q: [q.box(V(x - 0.19, -0.16, 0.195), V(x + 0.19, 0.13, 0.215), 0.008) for x in (-0.55, 0, 0.55)])
    for y, nm, coat, s_, kw in ((0.55, 'first_child', 'yellow', 'ZIJN', dict(hair='hair_d', style='tails', mouth='o')), (0.0, 'middle_child', 'teal', 'WE ER', dict(hair='hair', skin='skin_b', mouth='o', nod=-6)), (-0.55, 'last_child', 'orange', 'AL?', dict(hair='hair_b', mouth='o', tip=8))):
        p, w = sitter(nm, coat, V(1.6, y, z + 0.215), 90, 0.21, 0.52, b, half=0.155, arms=((-0.14, -0.2, 0.44), (0.14, -0.2, 0.44)), legs='denim', **kw)
        sign_in_hands(w, s_)
    # the ship's computer has an answer

    def robot(q):
        q.cyl(V(0, 0, 0.3), 0.15, 0.4, seg=18, bev=0.02)
        q.blob(V(0, 0, 0.5), (0.145, 0.145, 0.1), seg=16, rings=8)
        q.cyl(V(0, 0, 0.06), 0.1, 0.08, seg=12)
    p, d = stand('robot', 'white', V(2.2, -0.42, z), (0.17, 0.17), 0.62, robot, fl, -64)
    d('dark', lambda q: q.box(V(-0.1, -0.165, 0.24), V(0.1, -0.12, 0.4), 0.012) and [q.cyl(V(x, 0, 0.03), 0.035, 0.05, axis=X, seg=10) for x in (-0.08, 0.08)] and q.box(V(-0.075, -0.142, 0.48), V(0.075, -0.09, 0.55), 0.02))
    d('screen', lambda q: K.letters(q, 'NEE', facing(V(0, -0.1655, 0.335), -Y), 0.07, 0.006, 0.003, curve=1), True)
    d('g_red', lambda q: K.letters(q, '7777x', facing(V(0, -0.1655, 0.27), -Y), 0.036, 0.006, 0.001, curve=1), True)
    d('screen', lambda q: [q.box(V(s * 0.035 - 0.018, -0.146, 0.51), V(s * 0.035 + 0.018, -0.14, 0.518), 0) for s in S2])
    d('orange', lambda q: q.tube([V(0, 0, 0.58), V(0.02, 0, 0.62)], [0.012, 0.008], seg=5) and [q.tube([V(s * 0.14, 0, 0.42), V(s * 0.21, -0.03, 0.32), V(s * 0.17, -0.13, 0.27)], [0.018] * 3, seg=6) for s in S2])
    # what they brought for the journey
    p, d = stand('toy_chest', 'yellow', V(2.14, 0.52, z), (0.24, 0.18), 0.36, lambda q: q.box(V(-0.24, -0.18, 0), V(0.24, 0.18, 0.26), 0.02), fl, -100, at=(0.0, 0.0, 0.36))
    d('red', lambda q: q.box(V(-0.25, -0.19, 0.22), V(0.25, 0.19, 0.27), 0.012) and q.blob(V(-0.1, 0.02, 0.33), (0.08,) * 3, seg=14, rings=9))
    d('blue', lambda q: q.cyl(V(0.11, -0.03, 0.31), 0.05, 0.1, seg=10).box(V(0.02, 0.05, 0.25), V(0.12, 0.13, 0.4), 0.01, tilt(V(0.07, 0.1, 0.3), 14, 'Y')))
    d('cream', lambda q: K.blend(q, [(V(0.03, -0.09, 0.32), (0.05, 0.045, 0.06)), (V(0.03, -0.1, 0.4), (0.045, 0.042, 0.042)), (V(-0.005, -0.1, 0.445), (0.017,) * 3), (V(0.065, -0.1, 0.445), (0.017,) * 3)], 0.022))
    d('black', lambda q: [q.blob(V(0.03 + s * 0.016, -0.139, 0.408), (0.006,) * 3, seg=5, rings=4) for s in S2])


def sickbay():
    """Upstairs, in the middle: everybody has been outside."""
    fl = FLOOR[1, 1]
    z = F1
    beds = []
    for nm, c, t in (('sick_bed', V(0.5, -0.84, z), 90), ('sick_bed', V(0.5, 0.84, z), -90)):
        p, d = stand(nm, 'white', c, (0.2, 0.46), 0.27, lambda q: q.box(V(-0.2, -0.46, 0.13), V(0.2, 0.46, 0.2), 0.02).box(V(-0.185, -0.445, 0.19), V(0.185, 0.445, 0.265), 0.03), None, t, at=(0.0, -0.46, 0.17) if t > 0 else (0.2, -0.3, 0.18), n=-Y if t > 0 else X)
        d('steel', lambda q: [q.tube([V(sx * 0.17, sy * 0.4, 0), V(sx * 0.17, sy * 0.4, 0.14)], [0.018] * 2, seg=6) for sx in S2 for sy in S2] and [q.tube([V(-0.19, 0.46, 0.15), V(-0.19, 0.47, 0.46), V(0.19, 0.47, 0.46), V(0.19, 0.46, 0.15)], [0.015] * 4, seg=6)])
        d('white', lambda q: K.pillow(q, V(0, 0.36, 0.295), (0.32, 0.2, 0.08), n=6))
        beds.append((p, c, t))
    # one is a patient, the other a lobster: the doctor hasn't noticed
    p0, c, t = beds[0]
    g = at_(c + Z * (0.27 + GAP), t)
    f = Fine()
    f.px.box(V(-0.17, -0.4, 0), V(0.17, 0.4, 0.2), 0, g)
    f.look(lambda q: K.into(q, lambda s: s.blob(V(0, 0.1, 0.1), (0.05, 0.05, 0.04), seg=8, rings=5), g))
    p = part('patient', 'burnt', f)
    k = lying(p, g @ Matrix.Translation(V(0, 0.02, 0.0)), 'burnt', 'burnt', 'burnt', 'hair_b')
    k('leaf', lambda q: [q.cyl(V(s * 0.035, 0.345, 0.186), 0.027, 0.012, seg=12) for s in S2])
    k('white', lambda q: K.blend(q, [(V(0, -0.06, 0.08), (0.14, 0.18, 0.085)), (V(0, -0.24, 0.07), (0.13, 0.14, 0.07))], 0.05))
    scr(p, g @ V(0, -0.02, 0.17), Z, True)
    anchor(p0, c + Z * 0.27, Z)
    p1, c, t = beds[1]
    g = at_(c + Z * (0.27 + GAP), t)
    f = Fine()
    f.px.box(V(-0.17, -0.4, 0), V(0.17, 0.4, 0.2), 0, g)

    def lobster(q):
        for k_ in range(6):
            q.blob(V(0, 0.12 - 0.075 * k_, 0.09), (0.1 - 0.011 * k_, 0.055, 0.075 - 0.006 * k_), seg=12, rings=7)
        q.blob(V(0, 0.22, 0.095), (0.1, 0.15, 0.08), seg=14, rings=8)
        for a in (-0.7, -0.35, 0, 0.35, 0.7):
            q.blob(V(0.09 * math.sin(a), -0.32 - 0.05 * math.cos(a), 0.06), (0.03, 0.065, 0.014), seg=7, rings=5)
        for s in S2:
            q.tube([V(s * 0.08, 0.26, 0.1), V(s * 0.16, 0.18, 0.1), V(s * 0.13, 0.05, 0.16)], [0.024, 0.022, 0.03], seg=7)
            q.blob(V(s * 0.12, -0.03, 0.17), (0.05, 0.085, 0.032), seg=9, rings=6)
            q.tube([V(s * 0.04, 0.34, 0.14), V(s * 0.09, 0.42, 0.2), V(s * 0.17, 0.36, 0.26)], [0.007, 0.005, 0.003], seg=4)
    f.look(lambda q: K.into(q, lobster, g))
    p = part('lobster', 'burnt', f)
    k = lambda m, fn: deco(p, m, K.into(Shape(), fn, g))  # noqa: E731
    k('white', lambda q: [q.blob(V(s * 0.045, 0.33, 0.165), (0.026,) * 3, seg=8, rings=6) for s in S2] and K.pillow(q, V(0, -0.1, 0.115), (0.29, 0.26, 0.1), n=6))
    k('black', lambda q: [q.blob(V(s * 0.047, 0.325, 0.188), (0.012,) * 3, seg=6, rings=4) for s in S2])
    k('wood', lambda q: q.cyl(V(0.0, 0.3, 0.18), 0.007, 0.12, axis=V(0.4, -1, 0.5), seg=5))
    scr(p, g @ V(0, 0.16, 0.175), Z, True)
    anchor(p1, c + Z * 0.27, Z)
    folk('doctor', 'white', V(0.36, 0.02, z), -12, 0.7, fl, legs='teal', hair='hair', skin='skin_b', style='bun', arms=((-0.12, -0.2, 0.4), (0.15, -0.16, 0.4)), nod=8,
         dress=lambda w: (w.on('paint', lambda q: q.box(V(-0.08, -0.24, 0.36), V(0.12, -0.225, 0.52), 0.004, tilt(V(0, -0.23, 0.4), 20))), w.on('dark', lambda q: K.torus(q, V(0, -0.02, 0.47), 0.09, 0.009, axis=V(0, -0.8, 1), seg=14, ring=4)), w.hat('metal', lambda q: q.cyl(V(0, -0.085, 0.69), 0.035, 0.014, axis=Y, seg=12))))
    p, d = stand('sun_cream', 'orange', V(0.93, 0.02, z), (0.17, 0.165), 0.78, lambda q: K.loft(q, [[V(0.17 * math.cos(a) * (1.0 if zz < 0.6 else 1.0), w_ * math.sin(a), zz) for a in span(0, 2 * PI, 14)[:-1]] for zz, w_ in ((0.12, 0.12), (0.2, 0.125), (0.5, 0.09), (0.74, 0.02), (0.78, 0.015))]), fl, 20, at=(0, 0, 0.78))
    d('white', lambda q: q.cyl(V(0, 0, 0.06), 0.09, 0.12, seg=14, r2=0.1))
    d('white', lambda q: K.letters(q, 'FACTOR', K.frame(V(0, -0.108, 0.45), X, V(0, 0.12, 1).normalized(), V(0, -1, 0.12).normalized()), 0.055, 0.012, 0.002, curve=1), True)
    d('red', lambda q: K.letters(q, '5000', K.frame(V(0, -0.122, 0.33), X, V(0, 0.12, 1).normalized(), V(0, -1, 0.12).normalized()), 0.1, 0.012, 0.004, curve=1), True)


def hangar():
    """Downstairs, in the middle: the fighters stayed at home."""
    fl = FLOOR[0, 1]
    c = V(0.5, -0.5, F0)
    p, d = stand('pool', 'blue', c, (0.46, 0.46), 0.2, lambda q: [K.torus(q, V(0, 0, 0.045 + 0.07 * k), 0.43, 0.045, seg=26, ring=8) for k in range(3)] and q.cyl(V(0, 0, 0.015), 0.42, 0.03, seg=24), fl, 0, at=(0.3, 0.3, 0.215))
    d('water', lambda q: q.cyl(V(0, 0, 0.09), 0.41, 0.13, seg=24))
    d('yellow', lambda q: [q.blob(V(0.476 * math.sin(a), -0.476 * math.cos(a), 0.115), (0.03, 0.03, 0.025), seg=7, rings=4) for a in span(0.5, 2 * PI - 0.5, 9)])
    w_, d = c + Z * 0.2, None
    f = Fine()
    g = at_(w_ + V(-0.24, 0.1, GAP), 14, 0.9)
    f.px.box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.56), 0, at_(w_ + V(-0.24, 0.1, GAP), 14))
    f.look(lambda q: K.into(q, lambda t: t.blob(V(0, 0, 0.14), (0.08, 0.07, 0.07), seg=8, rings=5), g))
    p2 = part('fighter_pilot', 'skin', f)
    w = body(p2, g @ Matrix.Translation(V(0, 0, -0.2)), 'skin', hair=None, pose='float', arms=((-0.24, -0.1, 0.36), (0.24, -0.1, 0.36)), mouth='smile')
    w.on('pink', lambda q: K.torus(q, V(0, 0, 0.25), 0.15, 0.06, seg=20, ring=8))
    w.hat('white', lambda q: q.blob(V(0, 0.015, 0.65), (0.1, 0.1, 0.1), seg=14, rings=9, shape=lambda v: V(v.x, max(v.y, -0.55), max(v.z, -0.6))))
    w.hat('red', lambda q: q.box(V(-0.02, -0.06, 0.735), V(0.02, 0.09, 0.756), 0.006))
    w.hat('glass_d', lambda q: q.blob(V(0, -0.055, 0.645), (0.08, 0.05, 0.035), seg=12, rings=6))
    w.on('orange', lambda q: [K.torus(q, V(s * 0.175, -0.04, 0.42), 0.04, 0.025, axis=V(s, -0.5, -0.6), seg=12, ring=6) for s in S2])
    scr(p2, w.g @ w.head @ V(0, 0.012, 0.75), Z, True)
    anchor(p, w_ + V(-0.24, 0.1, 0), Z)
    dk, d = stand('duck', 'duck', w_ + V(0.22, -0.2, 0), (0.165, 0.165), 0.42, lambda q: q.blob(V(0, 0, 0.1), (0.05,) * 3, seg=6, rings=4), p, 38, at=(0, -0.05, 0.4))
    K.duck(d, 1.0)
    d('dark', lambda q: K.torus(q, V(0, -0.07, 0.335), 0.098, 0.012, axis=Z, seg=18, ring=4))
    d('glass_d', lambda q: [q.cyl(V(s * 0.05, -0.155, 0.335), 0.036, 0.03, axis=Y, seg=12) for s in S2])
    d('red', lambda q: [K.torus(q, V(s * 0.05, -0.17, 0.335), 0.036, 0.009, axis=Y, seg=12, ring=4) for s in S2] and q.tube([V(0.09, -0.12, 0.27), V(0.13, -0.1, 0.33), V(0.12, -0.08, 0.46)], [0.012] * 3, seg=6))
    # the flamingo that wants a turn
    p, d = stand('flamingo', 'pink', V(0.68, 0.66, F0), (0.29, 0.29), 0.3, lambda q: K.torus(q, V(0, 0, 0.09), 0.2, 0.09, seg=22, ring=9) and q.tube(*K.flowing([V(0, -0.2, 0.12), V(0, -0.31, 0.3), V(0, -0.24, 0.46), V(0, -0.26, 0.58), V(0, -0.35, 0.56)], [0.075, 0.06, 0.045, 0.055, 0.04], 4), seg=10) and q.blob(V(0, 0.27, 0.2), (0.09, 0.08, 0.1), seg=9, rings=6), fl, 180, at=(0.2, 0.0, 0.19))
    d('black', lambda q: q.cyl(V(0, -0.41, 0.53), 0.026, 0.08, axis=V(0, -0.7, -0.8), r2=0.006, seg=8) and [q.blob(V(s * 0.05, -0.29, 0.6), (0.011,) * 3, seg=6, rings=4) for s in S2])
    # the missiles made way for something useful
    p, d = stand('rack', 'steel', V(0.07, 0.4, F0), (0.165, 0.3), 0.62, lambda q: [q.box(V(-0.06, y - 0.02, 0), V(0.0, y + 0.02, 0.6), 0.004) for y in (-0.27, 0.27)] and [q.box(V(-0.1, -0.29, zz), V(0.09, 0.29, zz + 0.025), 0.004) for zz in (0.1, 0.32, 0.54)], fl, 0, at=(0.0, 0.0, 0.62))
    d('red', lambda q: q.cyl(V(0, 0, 0.19), 0.06, 0.54, axis=Y, seg=10).cyl(V(0, -0.31, 0.19), 0.06, 0.08, axis=-Y, r2=0.005, seg=10))
    d('yellow', lambda q: q.cyl(V(0, 0, 0.41), 0.06, 0.54, axis=Y, seg=10).cyl(V(0, -0.31, 0.41), 0.06, 0.08, axis=-Y, r2=0.005, seg=10))
    d('white', lambda q: [K.torus(q, V(0, y, zz), 0.061, 0.007, axis=Y, seg=12, ring=4) for zz in (0.19, 0.41) for y in (-0.18, 0.0, 0.18)])


def hold():
    """Downstairs, at the front: you never know whether they have potatoes there."""
    fl = FLOOR[0, 2]
    z = F0

    def sack(q):
        K.blend(q, [(V(0, 0, 0.2), (0.2, 0.17, 0.2)), (V(0, 0, 0.4), (0.12, 0.1, 0.09))], 0.05)
    p, d = stand('potatoes', 'jute', V(1.54, -0.66, z), (0.2, 0.18), 0.46, sack, fl, -8, at=(0, 0.0, 0.5))
    d('potato', lambda q: [q.blob(V(0.08 * math.cos(a), 0.07 * math.sin(a), 0.47 + 0.02 * math.sin(3 * a)), (0.05, 0.042, 0.038), seg=8, rings=6) for a in span(0, 2 * PI, 5)[:-1]] and [q.blob(V(*v), (0.05, 0.04, 0.036), seg=8, rings=6) for v in ((0.23, -0.12, 0.035), (0.14, -0.2, 0.035), (-0.18, -0.18, 0.035))])
    d('paint', lambda q: q.box(V(-0.17, -0.182, 0.15), V(0.17, -0.1, 0.25), 0.004))
    d('wood_b', lambda q: K.letters(q, 'AARDAPPELS', facing(V(0, -0.182, 0.2), -Y), 0.045, 0.012, 0.002, curve=1), True)
    p, d = stand('toilet_paper', 'white', V(2.06, -0.55, z), (0.2, 0.19), 0.66, lambda q: [K.hoop(q, [(0.022, -0.045), (0.066, -0.045), (0.066, 0.045), (0.022, 0.045)], V(x, y, 0.05 + 0.094 * k), axis=Z, seg=12) for k in range(6) for x in (-0.135, 0, 0.135) for y in (-0.1,)] and q.box(V(-0.2, -0.03, 0), V(0.2, 0.17, 0.56), 0.02), fl, 6, at=(0, 0.07, 0.56))
    d('pink', lambda q: q.box(V(-0.204, -0.172, 0.24), V(0.204, 0.174, 0.33), 0.004))
    d('white', lambda q: K.letters(q, 'WC-PAPIER', facing(V(0, -0.1725, 0.285), -Y), 0.05, 0.008, 0.002, curve=1), True)
    p, d = stand('peanut_butter', 'wood', V(1.5, 0.6, z), (0.2, 0.2), 0.36, lambda q: [q.box(V(-0.2, -0.2, zz), V(0.2, 0.2, zz + 0.08), 0.006) for zz in (0.02, 0.13)] and q.box(V(-0.18, -0.18, 0.0), V(0.18, 0.18, 0.2), 0.004), fl, 190, at=(0, 0, 0.36))
    d('snail', lambda q: [q.cyl(V(x, y, 0.27), 0.055, 0.14, seg=12) for x in (-0.115, 0.115) for y in (-0.115, 0.115)])
    d('red', lambda q: [q.cyl(V(x, y, 0.35), 0.058, 0.03, seg=12) for x in (-0.115, 0.115) for y in (-0.115, 0.115)])
    d('wood_b', lambda q: K.letters(q, 'PINDAKAAS', facing(V(0, -0.2005, 0.17), -Y), 0.05, 0.008, 0.002, curve=1), True)
    folk('quartermaster', 'green', V(2.04, 0.36, z), -118, 0.66, fl, hair='hair_d', arms=((-0.1, -0.2, 0.42), (0.13, -0.19, 0.38)), nod=10, mouth='o',
         dress=both(cap('green'), lambda w: (w.on('paint', lambda q: q.box(V(-0.02, -0.25, 0.33), V(0.16, -0.235, 0.53), 0.004, tilt(V(0, -0.24, 0.42), 24))), w.on('potato', lambda q: q.blob(V(-0.1, -0.23, 0.45), (0.04, 0.035, 0.045), seg=8, rings=6)))))


def engine_room():
    """At the back, through both floors: the fastest engine in the galaxy."""
    fl = FLOOR[0, 0]
    c = V(-0.86, 0, F0)
    f = Fine()
    f.px.cyl(c + Z * (0.22 + GAP), 0.52, 0.44, seg=16)
    f.look(lambda q: q.lathe([(0.52, GAP), (0.54, 0.05), (0.5, 0.09), (0.47, 0.12), (0.47, 0.33), (0.52, 0.37), (0.52, 0.44 + GAP)], c, seg=30))
    p = part('reactor_foot', 'frame_b', f)
    anchor(fl, c + V(0, 0.1, 0), Z)
    q = Shape()
    for a in span(0, 2 * PI, 16)[:-1]:
        q.cyl(c + V(0.525 * math.cos(a), 0.525 * math.sin(a), 0.41), 0.018, 0.03, axis=V(math.cos(a), math.sin(a), 0), seg=6)
    deco(p, 'trim', q)
    q = K.letters(Shape(), 'TURBO 7', Matrix.Identity(4), 0.13, 0.014, 0.004, 1.08, curve=1)
    for v in q.bm.verts:
        x, y, zz = v.co
        a = -PI / 2 - 0.3 + x / 0.475
        v.co = c + V((0.472 + zz) * math.cos(a), (0.472 + zz) * math.sin(a), 0.225 + y)
    decal(deco(p, 'glow', q))
    scr(p, c + V(-0.36, -0.36, 0.23) * 0.93, V(-1, -1, 0), True)
    scr(p, c + V(0.33, 0.34, 0.23), V(1, 1, 0), False, 0.3)
    zb = F0 + 0.45 + GAP
    # what's in it: seven hummingbirds, on the beach

    def bird(q_, fr, m, pose=0):
        """m: collects (material, shape) pairs."""
        I = lambda k, fn: K.into(q_[k], fn, fr)  # noqa: E731
        I('bird', lambda q: q.blob(V(0, 0.01, 0.075), (0.042, 0.046, 0.06), seg=9, rings=7).blob(V(0, -0.005, 0.15), (0.036, 0.038, 0.035), seg=9, rings=7).prism([V(-0.02, 0.03, 0.03), V(0.02, 0.03, 0.03), V(0.035, 0.12, 0.0), V(-0.035, 0.12, 0.0)], Z * 0.012))
        I('bird_b', lambda q: q.blob(V(0, -0.024, 0.115), (0.032, 0.026, 0.03), seg=8, rings=6))
        I('bird', lambda q: [q.tube([V(s * 0.04, 0.0, 0.1), V(s * 0.085, -0.01 - 0.03 * pose, 0.07 + 0.09 * pose)], [0.018, 0.006], seg=5) for s in S2])
        I('black', lambda q: q.tube([V(0, -0.035, 0.15), V(0, -0.12, 0.155)], [0.007, 0.002], seg=5) and [q.blob(V(s * 0.017, -0.033, 0.16), (0.013, 0.008, 0.009), seg=6, rings=4) for s in S2])
    f = Fine()
    f.px.cyl(V(c.x, c.y, zb + 0.13), 0.4, 0.26, seg=14)
    f.look(lambda q: q.lathe([(0.4, 0.0), (0.41, 0.03), (0.38, 0.055), (0.2, 0.07), (0.0, 0.06)], V(c.x, c.y, zb), seg=26))
    p = part('bird_beach', 'sand', f)
    sh = {k: Shape() for k in ('bird', 'bird_b', 'black')}
    chairs = Shape()
    for a, pose in ((-2.35, 1), (-1.15, 0), (0.6, 1), (2.6, 0)):
        o = V(c.x + 0.24 * math.cos(a), c.y + 0.24 * math.sin(a), zb + 0.06)
        fr = at_(o, math.degrees(a) + 90)
        L = fr @ Matrix.Translation(V(0, 0.0, 0.035)) @ Matrix.Rotation(math.radians(-34), 4, 'X')
        bird(sh, L, None, pose)
        chairs.box(V(-0.045, -0.09, 0.02), V(0.045, 0.05, 0.03), 0, fr)
        chairs.box(V(-0.045, 0.045, 0.02), V(0.045, 0.16, 0.03), 0, fr @ tilt(V(0, 0.045, 0.02), 50))
        for s in S2:
            chairs.box(V(s * 0.04 - 0.006, -0.08, 0), V(s * 0.04 + 0.006, -0.065, 0.02), 0, fr)
            chairs.box(V(s * 0.04 - 0.006, 0.03, 0), V(s * 0.04 + 0.006, 0.045, 0.02), 0, fr)
    for k, q in sh.items():
        deco(p, k, q)
    deco(p, 'yellow', chairs)
    q = Shape()
    for a in span(0, 2 * PI, 6)[:-1]:
        o = V(c.x, c.y, zb + 0.44)
        u, v = V(math.cos(a), math.sin(a), 0), V(math.cos(a + PI / 3), math.sin(a + PI / 3), 0)
        fc = q.bm.faces.new([q.bm.verts.new(w_) for w_ in (o, o + u * 0.24 - Z * 0.09, o + v * 0.24 - Z * 0.09)])
        fc.smooth = False
    K.torus(q, V(c.x, c.y, zb + 0.35), 0.225, 0.008, seg=18, ring=4)
    deco(p, 'red', q)
    q = Shape()
    q.cyl(V(c.x, c.y, zb + 0.25), 0.01, 0.4, seg=6)
    deco(p, 'white', q)
    scr(p, V(c.x - 0.2, c.y, zb + 0.26), Z, True)
    anchor(named('reactor_foot'), V(c.x - 0.05, c.y, zb - GAP), Z)
    # upstairs: a bath with a view
    z2 = zb + 0.47
    f = Fine()
    f.px.cyl(V(c.x, c.y, z2 + 0.14), 0.36, 0.28, seg=14)
    f.look(lambda q: q.lathe([(0.12, 0.0), (0.34, 0.02), (0.36, 0.06), (0.36, 0.17), (0.31, 0.19), (0.29, 0.12), (0.0, 0.11)], V(c.x, c.y, z2), seg=26))
    p = part('bird_bath', 'white', f)
    q = Shape()
    q.cyl(V(c.x, c.y, z2 + 0.12), 0.305, 0.05, seg=22)
    deco(p, 'water', q)
    sh = {k: Shape() for k in ('bird', 'bird_b', 'black')}
    for a in (-2.2, -0.85, 1.4):
        o = V(c.x + 0.19 * math.cos(a), c.y + 0.19 * math.sin(a), z2 + 0.09)
        bird(sh, at_(o, math.degrees(a) + 90), None, 1)
    for k, q in sh.items():
        deco(p, k, q)
    q = Shape()
    for a in (-1.5, 0.3, 2.6):
        o = V(c.x + 0.33 * math.cos(a), c.y + 0.33 * math.sin(a), z2 + 0.2)
        q.cyl(o + Z * 0.02, 0.016, 0.05, r2=0.026, seg=8)
        q.tube([o + Z * 0.02, o + V(0.02, 0, 0.09)], [0.004, 0.004], seg=4)
    deco(p, 'orange', q)
    scr(p, V(c.x, c.y, z2 + 0.28), Z, True)
    # the glass round it
    zg0, zg1 = zb - 0.0, 3.62
    for s in S2:
        f = Fine()
        K.shell(f, lambda a, z: V(c.x + 0.5 * math.cos(math.radians(a)), c.y + 0.5 * math.sin(math.radians(a)), z), lambda a, z: V(c.x + 0.43 * math.cos(math.radians(a)), c.y + 0.43 * math.sin(math.radians(a)), z), (180 + 0.6, 360 - 0.6) if s < 0 else (0.6, 180 - 0.6), (zg0, zg1), (18, 1), (9, 1))  # noqa: B023
        p = part('reactor_glass', 'glass', f)
        for a, z, mc in ((60, zg0 + 0.35, 0.0), (120, zg1 - 0.3, 0.2)):
            u = V(math.cos(math.radians(a * s)), math.sin(math.radians(a * s)), 0)
            scr(p, V(c.x, c.y, z) + u * 0.5, u, not mc, mc)
        q = Shape()
        for z in (zg0 + 0.03, zg1 - 0.03):
            K.shell(q, lambda a, w_: V(c.x + 0.515 * math.cos(math.radians(a)), c.y + 0.515 * math.sin(math.radians(a)), w_), lambda a, w_: V(c.x + 0.42 * math.cos(math.radians(a)), c.y + 0.42 * math.sin(math.radians(a)), w_), (180 + 0.6, 360 - 0.6) if s < 0 else (0.6, 180 - 0.6), (z - 0.028, z + 0.028), (18, 1))
        deco(p, 'trim', q)
    f = Fine()
    f.px.cyl(V(c.x, c.y, zg1 + GAP + 0.11), 0.65, 0.22, seg=16)
    f.look(lambda q: q.lathe([(0.62, GAP), (0.65, 0.04), (0.62, 0.09), (0.44, 0.14), (0.32, 0.22), (0.0, 0.23)], V(c.x, c.y, zg1), seg=30))
    p = part('reactor_lid', 'frame_b', f)
    anchor(named('reactor_glass'), V(c.x - 0.1, c.y - 0.465, zg1), Z)
    anchor(named('reactor_glass2'), V(c.x + 0.1, c.y + 0.465, zg1), Z)
    scr(p, V(c.x, c.y, zg1 + 0.232), Z, True)
    q = Shape()
    for a in (0.8, 2.3, 4.0, 5.4):
        u = V(math.cos(a), math.sin(a), 0)
        pipe(q, K.flowing([V(c.x, c.y, zg1 + 0.13) + u * 0.42, V(c.x, c.y, zg1 + 0.3) + u * 0.46, V(c.x, c.y, zg1 + 0.32) + u * 0.6], 0.04, 4)[0], 0.035, 8)
    deco(p, 'trim', q)
    q = Shape()
    q.box(V(c.x - 0.3, c.y - 0.7, zg1 - 0.16), V(c.x + 0.3, c.y - 0.685, zg1 + 0.05), 0.004)
    q.tube([V(c.x - 0.25, c.y - 0.69, zg1 + 0.04), V(c.x, c.y - 0.6, zg1 + 0.11), V(c.x + 0.25, c.y - 0.69, zg1 + 0.04)], [0.006] * 3, seg=4)
    deco(p, 'paint', q)
    text(p, 'red', 'DICHT T/M', V(c.x, c.y - 0.7005, zg1 - 0.015), -Y, 0.065, 0.008, 0.002)
    text(p, 'red', '31 AUGUSTUS', V(c.x, c.y - 0.7005, zg1 - 0.105), -Y, 0.065, 0.008, 0.002, fit=0.54)
    # nothing to do for the engineer
    folk('engineer', 'orange', V(-0.48, -0.84, F0), 0, 0.68, fl, legs='orange', hair='hair_c', arms=((-0.16, -0.2, 0.42), (0.16, -0.2, 0.42)), nod=8,
         dress=both(cap('yellow'), lambda w: (w.on('paint', lambda q: K.sheet(q, [[V(-0.2 + 0.1 * i, -0.22 - (0.03 if i in (0, 4) else 0.0) + 0.02 * (i == 2), 0.3 + 0.24 * j) for j in range(2)] for i in range(5)], 0.008, False)), w.on('dark', lambda q: [q.box(V(x, -0.2275 - 0.01, 0.34 + 0.035 * k), V(x + 0.1, -0.222 - 0.004, 0.348 + 0.035 * k), 0) for x in (-0.14, 0.04) for k in range(5)]))))
    # the only switch that matters

    def panel(q):
        q.box(V(-0.26, -0.03, 0), V(0.26, 0.14, 0.62), 0.02)
    p, d = stand('holiday_switch', 'frame', V(-0.86, 0.84, F0), (0.26, 0.165), 0.62, panel, fl, 180, at=(0.0, 0.06, 0.62))
    d('white', lambda q: q.box(V(-0.22, -0.04, 0.2), V(0.22, -0.03, 0.56), 0.004))
    d('dark', lambda q: K.letters(q, 'LICHTSNEL', facing(V(0, -0.0405, 0.51), -Y), 0.045, 0.006, 0.001, curve=1) and q.box(V(-0.02, -0.044, 0.3), V(0.02, -0.035, 0.46), 0), True)
    d('red', lambda q: K.letters(q, 'VAKANTIE', facing(V(0, -0.0405, 0.245), -Y), 0.052, 0.006, 0.002, curve=1), True)
    d('red', lambda q: q.tube([V(0, -0.03, 0.38), V(0, -0.13, 0.31)], [0.014, 0.014], seg=6).blob(V(0, -0.15, 0.3), (0.035,) * 3, seg=9, rings=6))


def bilge():
    """Under the floors: who else is coming along."""
    zb = lambda x: hull(x, 180, -TH).z  # noqa: E731
    x = -0.9
    z = zb(x) + 0.02
    g = at_(V(x + 0.02, 0, z), 90)
    f = Fine()
    f.px.box(V(-0.19, -0.42, 0), V(0.19, 0.42, 0.2), 0, g)
    f.look(lambda q: K.into(q, lambda t: K.blend(t, [(V(0, -0.24, 0.09), (0.14, 0.18, 0.08)), (V(0, 0.0, 0.1), (0.16, 0.2, 0.09)), (V(0, 0.2, 0.09), (0.16, 0.16, 0.08))], 0.05), g))
    p = part('stowaway', 'orange', f)
    k = lambda m, fn: deco(p, m, K.into(Shape(), fn, g))  # noqa: E731
    k('mars', lambda q: q.blob(V(0, 0.34, 0.1), (0.13, 0.12, 0.1), seg=12, rings=8) and [q.tube([V(s * 0.05, 0.42, 0.12), V(s * 0.1, 0.5, 0.14)], [0.014, 0.011], seg=5).blob(V(s * 0.11, 0.51, 0.145), (0.028,) * 3, seg=8, rings=6) for s in S2])
    k('mars_c', lambda q: q.blob(V(0, 0.315, 0.165), (0.06, 0.055, 0.045), seg=10, rings=7))
    k('black', lambda q: q.tube([V(-0.045, 0.31, 0.21), V(0, 0.302, 0.21), V(0.045, 0.31, 0.21)], [0.006] * 3, seg=4))
    k('yellow', lambda q: [K.torus(q, V(0, y, 0.09), 0.13, 0.014, axis=Y, seg=16, ring=4) for y in (-0.1, 0.08)])
    scr(p, g @ V(0, -0.14, 0.185), Z, True)
    x = 1.72
    z = zb(x) + 0.02
    p, d = stand('emergency_ration', 'wood', V(x, 0, z), (0.34, 0.24), 0.14, lambda q: q.box(V(-0.34, -0.24, 0), V(0.34, 0.24, 0.13), 0.012), None, 0, at=(0.28, 0.17, 0.135))
    d('wood_b', lambda q: [q.box(V(x_ - 0.03, -0.246, -0.002), V(x_ + 0.03, 0.246, 0.136), 0.004) for x_ in (-0.26, 0.26)])
    d('red', lambda q: K.letters(q, 'NOG MEER', K.frame(V(0, 0.13, 0.1305), X, Y, Z), 0.065, 0.008, 0.002, curve=1) and K.letters(q, 'AARDAPPELS', K.frame(V(0, -0.13, 0.1305), X, Y, Z), 0.055, 0.008, 0.002, curve=1), True)
    # the bomb bay
    c = V(0.35, 0.0, 0.0)
    f = Fine()
    z0, z1 = 0.72, 1.44
    f.px.box(V(c.x - 0.27, -0.27, z0), V(c.x + 0.27, 0.27, z1))
    balls = ((0.1, -0.1, 0.92, 'red'), (-0.12, 0.05, 0.9, 'yellow'), (0.08, 0.12, 1.08, 'blue'), (-0.08, -0.12, 1.14, 'green'), (0.0, 0.05, 1.3, 'pink'))
    f.look(lambda q: [q.blob(V(c.x + x, y, z), (0.135,) * 3, seg=14, rings=9) for x, y, z, _ in balls])
    p = part('beach_balls', 'white', f)
    for i, (x, y, z, m) in enumerate(balls):
        q = Shape()
        fr = Matrix.Translation(V(c.x + x, y, z)) @ Matrix.Rotation(1.1 * i, 4, V(1, 0.6 * i, 0.4).normalized()) @ Matrix.Translation(-V(c.x + x, y, z))
        ball(q, V(c.x + x, y, z), 0.135, fr, 1, 6)
        ball(q, V(c.x + x, y, z), 0.135, fr, 2, 6)
        deco(p, m, q)
    q = Shape()
    n = 9
    rad = lambda t: 0.06 + 0.23 * math.sin(PI * min(1, t * 1.15 + 0.03)) ** 0.7 if t < 0.8 else 0.12  # noqa: E731
    for s in S2:
        for k in range(n):
            pts = [V(c.x + rad(j / 7) * math.cos(2 * PI * (k + s * j * 0.5) / n), rad(j / 7) * math.sin(2 * PI * (k + s * j * 0.5) / n), z0 + 0.02 + (z1 - z0 - 0.03) * j / 7) for j in range(8)]
            q.tube(pts, [0.007] * 8, seg=3)
    deco(p, 'rope', q)
    scr(p, V(c.x, -0.27, 1.1), -Y, True)
    scr(p, V(c.x, 0.0, z0), -Z, False, 0.2)


def in_the_wings():
    """Wing nuts."""
    z = 1.42 + TH + 0.005
    for s, (x, y) in ((-1, (0.32, 2.29)), (1, (0.2, 2.29))):
        o = V(x, s * y, z)
        if s < 0:
            p, d = stand('wing_nuts', 'wood', o - Z * GAP, (0.34, 0.26), 0.1, lambda q: q.box(V(-0.34, -0.26, 0), V(0.34, 0.26, 0.02), 0.004) and [q.box(V(*a), V(*b), 0.004) for a, b in (((-0.34, -0.26, 0), (0.34, -0.235, 0.09)), ((-0.34, 0.235, 0), (0.34, 0.26, 0.09)), ((-0.34, -0.24, 0), (-0.315, 0.24, 0.09)), ((0.315, -0.24, 0), (0.34, 0.24, 0.09)))], None, 0, at=(0.0, 0.18, 0.1))
            d('trim', lambda q: [q.cyl(V(u, v, 0.05), 0.045, 0.05, seg=10) and [q.blob(V(u + e * 0.07 * math.cos(t), v + e * 0.07 * math.sin(t), 0.075), (0.045, 0.03, 0.03), seg=7, rings=5) for e in S2] for u, v, t in ((-0.19, 0.08, 0.3), (0.2, 0.07, -0.5), (-0.14, -0.13, 1.2), (0.16, -0.12, 0.2))])
            d('dark', lambda q: K.letters(q, 'VLEUGELMOEREN', facing(V(0, -0.2605, 0.045), -Y), 0.055, 0.006, 0.002, curve=1), True)
        else:
            p, d = stand('flat_fish', 'snail', o - Z * GAP, (0.4, 0.26), 0.09, lambda q: q.blob(V(0, 0, 0.035), (0.3, 0.2, 0.032), seg=20, rings=8).prism([V(-0.27, 0, 0.02), V(-0.42, 0.13, 0.02), V(-0.38, 0, 0.02), V(-0.42, -0.13, 0.02)], Z * 0.02), None, 0, at=(0.02, -0.18, 0.08))
            d('shell', lambda q: [q.cyl(V(u, v, 0.062), r_, 0.012, seg=8) for u, v, r_ in ((-0.1, 0.07, 0.03), (0.05, -0.1, 0.024), (-0.12, -0.06, 0.02), (0.08, 0.1, 0.02))])
            d('white', lambda q: [q.blob(V(0.21, v, 0.065), (0.026, 0.026, 0.02), seg=8, rings=6) for v in (-0.035, 0.05)])
            d('black', lambda q: [q.box(V(0.19, v - 0.022, 0.083), V(0.2, v + 0.022, 0.087), 0) for v in (-0.035, 0.05)])


def walls():
    """What hangs on the bulkheads: a wainscot, a rail, and advice."""
    for i, sides, lvs in ((0, (1,), (0, 1)), (1, (-1, 1), (0, 1)), (2, (-1, 1), (0, 1)), (3, (-1,), (0, 1))):
        p = named('bulkhead' + (str(i + 1) if i else ''))
        x = XB[i]
        w, t = Shape(), Shape()
        for dx in sides:
            for lv in lvs:
                z0 = (F0, F1)[lv]
                if i == 0 and lv:
                    continue
                gap = 0.31 if i in (1, 2) or (i == 3 and lv) else 0.0
                for s in S2:
                    lo, hi = z0 + 0.02, z0 + 0.34
                    a, b = half_at(x, lo) - 0.03, half_at(x, hi) - 0.03
                    if min(a, b) < gap + 0.1:
                        continue
                    X0 = x + dx * 0.064
                    w.prism([V(X0, s * gap, lo), V(X0, s * a, lo), V(X0, s * b, hi), V(X0, s * gap, hi)], X * (dx * 0.012))
                    sb(t, *sorted((X0, X0 + dx * 0.022)), *sorted((s * gap, s * b)), hi, hi + 0.03)
        deco(p, 'hull_b', w)
        deco(p, 'trim', t)
    # (bulkhead, side, y, z, width, height, sheet, ink, lines)
    for i, dx, y, z, w, h, m, ink, lines_ in (
            (0, 1, 0.0, 3.3, 0.9, 0.5, 'paint', 'red', ('SSST', 'MOTOR SLAAPT')), (1, -1, -0.8, 2.66, 0.44, 0.34, 'yellow', 'dark', ('NIET', 'PORREN')),
            (1, -1, 0.72, 3.5, 0.5, 0.36, 'paint', 'blue', ('VEEL', 'GROETEN')), (1, 1, 0.82, 2.66, 0.46, 0.3, 'white', 'blue', ('NIET', 'DUIKEN')),
            (1, 1, -0.75, 3.66, 0.46, 0.3, 'yellow', 'red', ('SMEREN', 'SMEREN')), (2, -1, 0.75, 3.66, 0.46, 0.3, 'white', 'leaf', ('KOMKOMMER', 'HELPT')),
            (2, -1, -0.8, 2.66, 0.42, 0.3, 'white', 'red', ('EEND', 'EERST')), (2, 1, 0.72, 3.68, 0.5, 0.3, 'paint', 'navy', ('RUSTIG', 'ACHTERIN')),
            (2, 1, -0.72, 2.68, 0.44, 0.32, 'paint', 'dark', ('PIEPERS', '777 KILO')), (3, -1, 0.66, 3.62, 0.44, 0.3, 'yellow', 'navy', ('NOG 7', 'LICHTJAAR')),
            (3, -1, -0.62, 3.62, 0.36, 0.3, 'paint', 'red', ('WIE', 'IS HET?'))):
        p = named('bulkhead' + (str(i + 1) if i else ''))
        d = X * dx
        fr = facing(V(XB[i] + dx * 0.066, y, z), d)
        q = Shape()
        q.box(V(-w / 2, -h / 2, 0), V(w / 2, h / 2, 0.01), 0, fr)
        deco(p, m, q)
        q = Shape()
        for u in (-1, 1):
            q.box(V(-w / 2 - 0.012, u * h / 2 - 0.012, 0), V(w / 2 + 0.012, u * h / 2 + 0.012, 0.016), 0, fr)
            q.box(V(u * w / 2 - 0.012, -h / 2, 0), V(u * w / 2 + 0.012, h / 2, 0.016), 0, fr)
        deco(p, 'trim', q)
        for k, s in enumerate(lines_):
            text(p, ink, s, fr @ Matrix.Translation(V(0, h * (0.2 - 0.42 * k), 0.01)), None, h * 0.3, 0.006, 0.002, fit=w * 0.86)


def wing_pipes():
    """Between the ribs: something has to run through a wing."""
    for s in S2:
        for x, m, r_ in ((-0.6, 'red', 0.03), (-0.5, 'yellow', 0.022)):
            q = Shape()
            pipe(q, [V(x, s * 1.45, 1.66), V(x, s * 2.6, 1.66), V(x, s * 3.35, 1.66)], r_, 8)
            deco(WING[s, 'frame'], m, q)


# ===================================================================== the caravan, 't Nestje =====================================================================
def W(u, v, z=0.0):
    """A spot in the caravan: u forward, v to the back, z in the world."""
    return CF @ V(u, v, z)


def dirv(u, v, z=0.0):
    return CF.to_3x3() @ V(u, v, z)


def towing():
    # the hook under the tail
    f = Fine()
    a = V(-2.2, 0, 2.2)
    zt = hull(-2.15, 180, 0.02).z
    f.px.box(V(-2.32, -0.17, zt - 0.12), V(-2.0, 0.17, zt - 0.02))
    f.px.box(V(-2.24, -0.07, 1.74), V(-2.03, 0.07, zt - 0.11))
    f.look(lambda q: q.box(V(-2.3, -0.12, zt - 0.12), V(-2.02, 0.12, zt - 0.03), 0.015) and pipe(q, K.flowing([V(-2.1, 0, zt - 0.1), V(-2.12, 0, 1.9), V(-2.28, 0, 1.78), V(-2.4, 0, 1.86)], 0.05, 5)[0], 0.045, 10) and q.box(V(-2.24, -0.07, zt - 0.26), V(-2.03, 0.07, zt - 0.1), 0.02) and q.blob(V(-2.4, 0, 1.92), (0.07,) * 3, seg=12, rings=8))
    p = part('tow_hook', 'steel', f)
    scr(p, V(-2.09, -0.071, zt - 0.19), -Y, True)
    del a
    # the drawbar, with the gas bottles nobody checks
    o, e = V(-2.4, 0, 1.92), W(1.5, 0, 1.92)
    n = (e - o).normalized()
    fr = K.frame(o, n, Z.cross(n), Z)
    L = (e - o).length
    f = Fine()
    f.px.box(V(-0.06, -0.17, 0.02), V(L + 0.02, 0.17, 0.16), 0, fr)
    f.look(lambda q: q.cyl(o + Z * 0.05, 0.1, 0.14, seg=14, bev=0.015))
    f.look(lambda q: [K.bar(q, fr @ V(0.03, s * 0.02, 0.08), fr @ V(L + 0.03, s * 0.2, 0.08), 0.05, 0.05) for s in S2])
    p = part('drawbar', 'metal', f)
    scr(p, fr @ V(0.24, 0, 0.02), -Z, True)
    q = Shape()
    q.cyl(fr @ V(0.16, 0.0, -0.16), 0.09, 0.07, axis=fr.to_3x3() @ Y, seg=16)
    deco(p, 'rubber', q)
    q = Shape()
    q.cyl(fr @ V(0.16, 0.0, 0.06), 0.022, 0.42, seg=8)
    deco(p, 'steel', q)
    f = Fine()
    f.px.box(V(L - 0.24, -0.2, 0.17), V(L + 0.08, 0.2, 0.46), 0, fr)
    f.look(lambda q: [q.lathe([(0.075, 0.0), (0.085, 0.02), (0.085, 0.16), (0.06, 0.21), (0.03, 0.22)], fr @ V(L - 0.08, s * 0.1, 0.17), seg=14).cyl(fr @ V(L - 0.08, s * 0.1, 0.41), 0.025, 0.05, seg=8) for s in S2])
    g_ = part('gas_bottles', 'yellow', f)
    q = Shape()
    pipe(q, K.flowing([fr @ V(L - 0.08, -0.1, 0.43), fr @ V(L - 0.18, 0, 0.45), fr @ V(L - 0.08, 0.1, 0.43)], 0.012, 4)[0], 0.012, 6)
    K.torus(q, fr @ V(L - 0.08, 0, 0.28), 0.19, 0.012, seg=20, ring=4)
    deco(g_, 'red', q)
    scr(g_, fr @ V(L - 0.08, 0.2, 0.33), fr.to_3x3() @ Y, True)


def van_outside():
    # the wheel on the back covers the hole in it
    c = W(-VL - 0.03, 0, VZ - 0.02)
    ax = dirv(-1, 0)
    f = Fine()
    f.px.cyl(c + ax * 0.09, 0.4, 0.16, axis=ax, seg=18)
    f.look(lambda q: K.turned(q, [(0.36, 0.01), (0.4, 0.03), (0.4, 0.13), (0.35, 0.17), (0.0, 0.18)], c, axis=ax, seg=30))
    p = part('spare_wheel', 'van_b', f)
    fr = facing(c + ax * 0.181, ax)
    q = Shape()
    # a nest, with an egg that has wheels
    K.torus(q, fr @ V(0, 0, 0.0), 0.3, 0.012, axis=ax, seg=28, ring=4)
    deco(p, 'trim', q)
    text(p, 'dark', "'T NESTJE", fr @ Matrix.Translation(V(0, 0.1, 0)), None, 0.1, 0.012, 0.003, fit=0.5)
    q = Shape()
    q.cyl(fr @ V(0, -0.09, 0.0), 0.1, 0.012, axis=ax, seg=20)
    deco(p, 'white', q)
    text(p, 'red', '80', fr @ Matrix.Translation(V(0, -0.09, 0.006)), None, 0.1, 0.01, 0.004)
    q = Shape()
    K.torus(q, fr @ V(0, -0.09, 0.006), 0.095, 0.014, axis=ax, seg=20, ring=4)
    deco(p, 'red', q)
    scr(p, fr @ V(0.0, 0.25, 0.0), ax, True)
    st = VAN['van_stern']
    # stickers, lights and a number plate
    q, r = Shape(), Shape()
    for s in S2:
        o = van(-1.16, s * 100, 0.0)
        n = normal(van, -1.16, s * 100)
        q.blob(o + n * 0.0, (0.05, 0.05, 0.08), seg=10, rings=7)
        r.blob(o + n * 0.0 - Z * 0.14, (0.045, 0.045, 0.045), seg=9, rings=6)
    deco(st, 'g_red', q)
    deco(st, 'orange', r)
    for k, s_ in enumerate(('IK REM VOOR', 'KOMETEN')):
        sheet_text(VAN['skirt', 1], 'throat', s_, van, -0.77, 102.5 + 7 * k, 0.068, 0.012, 0.004, 1.05)
    # wheels, fat ones, for a road that isn't there
    for s in S2:
        c = W(-0.12, s * (VW - 0.02), 1.4)
        ax = dirv(0, s)
        f = Fine()
        f.px.cyl(c, 0.3, 0.2, axis=ax, seg=16)
        hub = Shape()
        f.look(lambda q: K.tyre(q, hub, c, 0.3, 0.2, axis=ax, seg=24))  # noqa: B023
        p = part('van_wheel', 'rubber', f)
        deco(p, 'metal', hub)
        q = Shape()
        q.cyl(c + ax * 0.108, 0.06, 0.02, axis=ax, seg=12)
        deco(p, 'throat', q)
        scr(p, c + ax * 0.101, ax, True)
        q = Shape()
        for lift, w0 in ((0.02, 0.0),):
            pts = [W(-0.12 + 0.36 * math.cos(t), s * (VW + 0.02), 1.4 + 0.36 * math.sin(t)) for t in span(0.15, PI - 0.15, 12)]
            K.loft(q, [[p_ + ax * d + (p_ - c).normalized() * e_ for d, e_ in ((-0.1, 0.0), (0.09, 0.0), (0.09, 0.025), (-0.1, 0.025))] for p_ in pts])
        deco(VAN['skirt', 1 if s < 0 else -1], 'van', q)
    # under the floor: the axle and the waste water
    f = Fine()
    g = CF @ Matrix.Translation(V(0, 0, 0))
    f.px.box(V(-0.72, -0.2, 1.19), V(0.0, 0.2, 1.298), 0, g)
    f.px.box(V(0.001, -0.24, 1.12), V(0.5, 0.24, 1.298), 0, g)
    f.look(lambda q: q.box(V(-0.72, -0.2, 1.19), V(0.5, -0.12, 1.298), 0.01, g).box(V(-0.72, 0.12, 1.19), V(0.5, 0.2, 1.298), 0.01, g).box(V(0.05, -0.24, 1.12), V(0.45, 0.24, 1.29), 0.03, g))
    p = part('waste_tank', 'steel', f)
    text(p, 'yellow', 'NIET OPENEN', K.frame(g @ V(0.25, 0, 1.1195), g.to_3x3() @ -Y, g.to_3x3() @ X, -Z), None, 0.05, 0.008, 0.002, fit=0.42)
    scr(p, g @ V(0.25, 0.17, 1.12), -Z, True)
    scr(p, g @ V(-0.6, -0.16, 1.19), -Z, False, 0.4)
    # an awning with bunting
    f = Fine()
    o = van(0.39, 40, 0.02)
    nn = dirv(0, -1)
    a, b = dirv(1, 0) * 0.56, nn * 0.72
    P = lambda i, j, l=0.0: W(0.34, 0, 0) - W(0, 0, 0) + V(CV.x, CV.y, 0) + a * i + nn * (VW * 0.86 + 0.0) + b * j + Z * (3.12 - 0.34 * j + 0.05 * math.sin(PI * j) + l)  # noqa: E731
    del o
    for sh, nj in ((f, 6), (f.px, 2)):
        K.slab_into(sh.bm, [[P(i, j, 0.012) for j in span(0, 1, nj)] for i in span(-1, 1, 2)], [[P(i, j, -0.012) for j in span(0, 1, nj)] for i in span(-1, 1, 2)], False)
    p = part('awning', 'awning', f)
    q = Shape()
    for k in range(9):
        if k % 2:
            i0, i1 = -1 + 2 * k / 9, -1 + 2 * (k + 1) / 9
            K.slab_into(q.bm, [[P(i, j, 0.018) for j in span(0, 1, 6)] for i in (i0, i1)], [[P(i, j, 0.01) for j in span(0, 1, 6)] for i in (i0, i1)], False)
    for k in range(9):
        i0, i1 = -1 + 2 * k / 9, -1 + 2 * (k + 1) / 9
        if k % 2:
            q.prism([P(i0, 1), P(i1, 1), P(i1, 1, -0.1), P((i0 + i1) / 2, 1, -0.13), P(i0, 1, -0.1)], nn * 0.012)
    deco(p, 'white', q)
    q = Shape()
    for k in range(0, 9, 2):
        i0, i1 = -1 + 2 * k / 9, -1 + 2 * (k + 1) / 9
        q.prism([P(i0, 1), P(i1, 1), P(i1, 1, -0.1), P((i0 + i1) / 2, 1, -0.13), P(i0, 1, -0.1)], nn * 0.012)
    deco(p, 'awning', q)
    q = Shape()
    for i in (-0.97, 0.97):
        q.tube([P(i, 0.98, -0.01), P(i, 0.0, -0.62)], [0.013, 0.013], seg=6)
    deco(p, 'metal', q)
    n = (P(0, 0.6) - P(0, 0.3)).cross(a).normalized()
    n = n if n.z > 0 else -n
    scr(p, P(-0.45, 0.55, 0.02), n, True)
    scr(p, P(0.55, 0.35, 0.02), n, False, 0.3)
    # on the lid: a dish, and somebody who tries to get a picture
    lid = VAN['lid']
    z = VZ + VU + 0.428 + 0.14
    c = W(-0.36, -0.22, z)
    p, d = stand('tv_dish', 'white', c, (0.18, 0.18), 0.15, lambda q: K.turned(q, [(0.02, 0.0), (0.16, 0.035), (0.27, 0.11), (0.262, 0.115), (0.15, 0.05), (0.02, 0.02)], V(0, 0, 0.32), axis=V(0.45, -0.6, 0.75), seg=22), lid, YAW, at=(-0.09, 0.09, 0.15))
    d('steel', lambda q: q.cyl(V(0, 0, 0.16), 0.025, 0.32, seg=8).box(V(-0.17, -0.17, 0), V(0.17, 0.17, 0.148), 0.012).tube([V(0.03, -0.03, 0.33), V(0.17, -0.24, 0.6)], [0.008, 0.008], seg=4))
    d('red', lambda q: q.blob(V(0.17, -0.24, 0.6), (0.03,) * 3, seg=7, rings=5))
    c = W(0.3, 0.12, z)
    folk('son_in_law', 'yellow', c, YAW - 52, 0.64, lid, legs='denim', hair='hair', arms=((-0.24, -0.06, 0.66), (0.17, -0.15, 0.4)), mouth='o', nod=-8,
         dress=lambda w: (w.on('steel', lambda q: q.tube([V(-0.24, -0.06, 0.66), V(-0.3, -0.06, 0.95)], [0.007, 0.004], seg=4).tube([V(-0.24, -0.06, 0.66), V(-0.16, -0.06, 0.93)], [0.007, 0.004], seg=4)), w.on('dark', lambda q: q.box(V(-0.29, -0.09, 0.62), V(-0.19, -0.03, 0.68), 0.008))))
    on(st, van, -1.16, 180, False, 0.5)


def van_inside():
    fl = VAN['floor']
    z = VF
    # a kitchen along the back

    def units(q):
        q.box(V(-0.36, -0.12, 0.0), V(0.36, 0.16, 0.42), 0.012)
    p, d = stand('kitchen', 'cab', W(0.18, 0.36, z), (0.36, 0.165), 0.46, units, None, YAW, at=(0.05, -0.13, 0.22), n=-Y)
    d('cream', lambda q: q.box(V(-0.38, -0.15, 0.42), V(0.38, 0.165, 0.455), 0.008))
    d('cab_b', lambda q: [q.box(V(x - 0.15, -0.13, 0.05), V(x + 0.15, -0.12, 0.38), 0.006) for x in (-0.18,)] and q.box(V(0.03, -0.13, 0.22), V(0.33, -0.12, 0.38), 0.006))
    d('red', lambda q: q.cyl(V(-0.18, 0.0, 0.52), 0.1, 0.12, seg=16).cyl(V(-0.18, 0.0, 0.59), 0.104, 0.016, seg=16) and [q.box(V(-0.18 + s * 0.12 - 0.03, -0.015, 0.55), V(-0.18 + s * 0.12 + 0.03, 0.015, 0.565), 0.004) for s in S2])
    d('white', lambda q: [q.blob(V(-0.18 + 0.05 * k, 0.02 * k, 0.68 + 0.08 * k), (0.05 + 0.012 * k, 0.045 + 0.01 * k, 0.045), seg=8, rings=6) for k in range(3)] and [q.cyl(V(0.2, 0.03, 0.462 + 0.014 * k), 0.08, 0.01, seg=14) for k in range(4)])
    # grandma has made enough for everybody
    folk('grandma', 'plum', W(0.34, -0.14, z), YAW - 4, 0.62, fl, legs='plum', hair='hair_c', style='bun', arms=((-0.15, -0.2, 0.42), (0.15, -0.2, 0.42)), mouth='smile', feet='red',
         dress=lambda w: (w.on('white', lambda q: q.box(V(-0.09, -0.115, 0.12), V(0.09, -0.09, 0.44), 0.01)), w.on('metal', lambda q: q.cyl(V(0, -0.25, 0.43), 0.15, 0.014, seg=18)), w.on('snail', lambda q: [q.blob(V(0.06 * math.cos(a), -0.25 + 0.06 * math.sin(a), 0.46), (0.036,) * 3, seg=8, rings=6) for a in span(0, 2 * PI, 5)[:-1]] and q.blob(V(0, -0.25, 0.5), (0.036,) * 3, seg=8, rings=6)), w.on('plum', lambda q: q.cyl(V(0, 0, 0.17), 0.14, 0.26, r2=0.11, seg=14)), w.hat('dark', lambda q: [K.torus(q, V(s * 0.034, -0.086, 0.635), 0.024, 0.005, axis=Y, seg=12, ring=4) for s in S2])))
    # a guest from very far away, in disguise
    s_, d = stand('dinette', 'curtain', W(0.86, 0.1, z), (0.36, 0.165), 0.2, lambda q: bench(q, 0.36, 0.14, 0.2, 0.26), fl, YAW - 90, at=False)
    scr(s_, W(0.86, 0.29, z + 0.2 + GAP), Z, True)
    martian('nobody_special', W(0.86, -0.055, z + 0.207), YAW - 90, 'mars', 2, None, None, hands=((-0.12, -0.24, 0.24), (0.2, -0.16, 0.3)), host=s_, top=0.62, legs=False, extra=lambda d: (
        d('khaki', lambda q: q.lathe([(0.17, 0.468), (0.17, 0.48), (0.1, 0.49), (0.1, 0.58), (0.0, 0.62)], seg=16)), d('black', lambda q: q.cyl(V(0, 0, 0.505), 0.103, 0.026, seg=16) and q.blob(V(-0.045, -0.162, 0.285), (0.055, 0.02, 0.022), seg=8, rings=5) and q.blob(V(0.045, -0.162, 0.285), (0.055, 0.02, 0.022), seg=8, rings=5)),
        d('white', lambda q: q.cyl(V(-0.12, -0.27, 0.29), 0.035, 0.06, seg=10, r2=0.042)), d('skin', lambda q: q.blob(V(0, -0.165, 0.325), (0.026, 0.035, 0.026), seg=8, rings=6))))
    # the chest of drawers
    x0, x1, hw, ht = -0.98, -0.42, 0.42, 0.78
    f = Fine()
    for a, b in ((V(x0, -hw, z + GAP), V(x0 + 0.05, hw, z + ht)), (V(x0 + 0.051, -hw, z + GAP), V(x1, -hw + 0.05, z + ht)), (V(x0 + 0.051, hw - 0.05, z + GAP), V(x1, hw, z + ht))):
        f.box(a, b, 0.006, CF, step=0.3)
    f.px.box(V(x0 + 0.02, -hw + 0.02, z + ht - 0.028), V(x1 + 0.02, hw - 0.02, z + ht + 0.13), 0, CF)
    f.look(lambda q: q.box(V(x0, -hw, z + ht), V(x1 + 0.01, hw, z + ht + 0.08), 0, CF).box(V(x0, -hw - 0.02, z + ht + 0.08), V(x1 + 0.03, hw + 0.02, z + ht + 0.13), 0.01, CF))
    ch = part('chest', 'cab', f)
    scr(ch, W(-0.6, -hw, z + 0.62), dirv(0, -1), True)
    # a dog that finds all of this quite normal
    zd = z + ht + 0.13
    p, d = stand('dog_basket', 'wood', W(-0.71, 0.02, zd), (0.24, 0.3), 0.26, lambda q: [K.torus(q, V(0, 0, 0.03 + 0.035 * k), 0.2, 0.026, seg=20, ring=6) for k in range(3)] and q.cyl(V(0, 0, 0.015), 0.2, 0.03, seg=18), None, YAW + 90, at=(0.0, 0.03, 0.25))
    d('cat', lambda q: K.blend(q, [(V(0.02, 0.04, 0.13), (0.14, 0.12, 0.09)), (V(-0.06, -0.1, 0.18), (0.07, 0.07, 0.06)), (V(-0.07, -0.17, 0.165), (0.035, 0.05, 0.03))], 0.035) and [q.blob(V(-0.06 + s * 0.07, -0.09, 0.17), (0.02, 0.035, 0.055), seg=7, rings=5) for s in S2])
    d('black', lambda q: q.blob(V(-0.075, -0.222, 0.172), (0.014,) * 3, seg=6, rings=4) and [q.box(V(-0.066 + s * 0.028 - 0.012, -0.162, 0.2), V(-0.066 + s * 0.028 + 0.012, -0.152, 0.205), 0) for s in S2])
    trays = []
    z0, dh = z + 0.055, (ht - 0.085) / 3
    for k in range(3):
        a, b = V(x0 + 0.06, -hw + 0.058, z0 + dh * k), V(x1 + 0.02, hw - 0.058, z0 + dh * (k + 1) - 0.006)
        f = Fine()
        f.px.box(a, b, 0, CF)
        f.look(lambda q: q.box(a, V(b.x - 0.01, b.y, a.z + 0.025), 0, CF).box(V(b.x - 0.03, a.y, a.z), V(b.x, b.y, b.z), 0.006, CF).box(V(a.x, a.y, a.z + 0.02), V(b.x - 0.03, a.y + 0.02, b.z - 0.05), 0, CF).box(V(a.x, b.y - 0.02, a.z + 0.02), V(b.x - 0.03, b.y, b.z - 0.05), 0, CF).box(V(a.x, a.y, a.z + 0.02), V(a.x + 0.02, b.y, b.z - 0.05), 0, CF))  # noqa: B023
        p = part(('bottom_drawer', 'middle_drawer', 'top_drawer')[k], 'cab_b', f)
        trays.append((p, a, b))
        zm = (a.z + b.z) / 2
        if k < 2:
            scr(p, W(b.x, (-0.235, 0.235)[k], zm), dirv(1, 0), True)
        else:                       # the top one goes nowhere while the chest is round it
            anchor(p, W(-0.57, 0.0, b.z), Z)
        q = Shape()
        for y0, y1 in ((a.y + 0.03, -0.09), (0.09, b.y - 0.03)):
            q.box(V(b.x - 0.002, y0, a.z + 0.04), V(b.x + 0.008, y1, b.z - 0.04), 0.004, CF)
        deco(p, 'cab', q)
        if not k:
            anchor(fl, W(-0.75, 0.15, z0 - GAP), Z)
        else:
            anchor(trays[k - 1][0], W((a.x + trays[k - 1][2].x) / 2 - 0.06, 0.1, trays[k - 1][2].z), Z)
    # socks above, liquorice in the middle
    rr = random.Random(9)
    p, a, b = trays[2]
    for m, n0 in (('red', 0), ('yellow', 1), ('blue', 2)):
        q = Shape()
        for i in range(4):
            for j in range(3):
                if (i + 2 * j) % 3 == n0:
                    q.blob(W(a.x + 0.09 + 0.11 * j, a.y + 0.1 + 0.17 * i, a.z + 0.09 + rr.uniform(0, 0.02)), (0.055, 0.055, 0.045), seg=8, rings=6)
        deco(p, m, q)
    p, a, b = trays[1]
    q, r = Shape(), Shape()
    for i in range(26):
        o = W(rr.uniform(a.x + 0.06, b.x - 0.08), rr.uniform(a.y + 0.06, b.y - 0.06), a.z + 0.045 + rr.uniform(0, 0.05))
        q.cyl(o, 0.036, 0.026, axis=V(rr.uniform(-0.6, 0.6), rr.uniform(-0.6, 0.6), 1), seg=8)
    deco(p, 'black', q)
    r.box(V(a.x + 0.12, -0.2, a.z + 0.12), V(a.x + 0.3, 0.2, a.z + 0.13), 0.002, CF)
    deco(p, 'paint', r)
    text(p, 'red', 'AFBLIJVEN', K.frame(W(a.x + 0.21, 0, a.z + 0.1305), dirv(0, 1), dirv(-1, 0), Z), None, 0.065, 0.006, 0.002, fit=0.36)
    tiny_campsite(*trays[0])


def tiny_campsite(p, a, b):
    """The bottom drawer: a campsite, full since 1987. The caravan on it has a bottom drawer as well."""
    z = a.z + 0.025
    q = Shape()
    q.box(V(a.x + 0.02, a.y + 0.02, z - 0.002), V(b.x - 0.032, b.y - 0.02, z + 0.012), 0, CF)
    deco(p, 'turf', q)
    z += 0.012
    k = lambda m, fn, fr: deco(p, m, K.into(Shape(), fn, fr))  # noqa: E731
    at = lambda u, v, t=0.0, s=1.0: CF @ at_(V(a.x + u, v, z), t, s)  # noqa: E731
    # the tiny ship with its tiny caravan
    g = at(0.17, -0.12, 0)
    k('hull', lambda q: q.blob(V(0, 0, 0.055), (0.045, 0.1, 0.042), seg=12, rings=8).prism([V(-0.13, 0.05, 0.035), V(-0.03, -0.045, 0.035), V(0.03, -0.045, 0.035), V(0.13, 0.05, 0.035)], Z * 0.01), g)
    k('throat', lambda q: q.blob(V(0, -0.075, 0.05), (0.034, 0.045, 0.032), seg=10, rings=7), g)
    k('dark', lambda q: q.cyl(V(0, -0.145, 0.055), 0.008, 0.08, axis=-Y, r2=0.002, seg=5), g)
    k('van', lambda q: q.blob(V(0, 0.19, 0.055), (0.045, 0.062, 0.045), seg=12, rings=8), g)
    k('van_b', lambda q: q.box(V(-0.04, 0.165, 0.096), V(0.04, 0.215, 0.108), 0.003).box(V(-0.049, 0.17, 0.03), V(-0.043, 0.2, 0.07), 0), g)
    # tents, a fire, and the mice who were here first
    for u, v, t, m in ((0.11, 0.26, 40, 'tent'), (0.42, 0.26, -60, 'blue'), (0.27, 0.25, 8, 'yellow')):
        k(m, lambda q: q.prism([V(-0.055, -0.06, 0), V(0.055, -0.06, 0), V(0, -0.06, 0.085)], V(0, 0.12, 0)), at(u, v, t))
        k('dark', lambda q: q.prism([V(-0.022, -0.0615, 0), V(0.022, -0.0615, 0), V(0, -0.0615, 0.055)], V(0, 0.001, 0)), at(u, v, t))
    k('fire', lambda q: q.blob(V(0, 0, 0.022), (0.014, 0.014, 0.028), seg=6, rings=5), at(0.37, 0.07))
    k('wood_b', lambda q: [K.bar(q, V(0.03 * math.cos(t), 0.03 * math.sin(t), 0.004), V(-0.03 * math.cos(t), -0.03 * math.sin(t), 0.008), 0.009) for t in (0.3, 1.4, 2.5)], at(0.37, 0.07))
    d = lambda m, fn, paint=False: deco(p, m, fn_shape(fn))  # noqa: E731

    def fn_shape(fn):
        q = Shape()
        fn(q)
        return q
    for u, v, t in ((0.45, 0.08, 80), (0.37, -0.03, 10), (0.31, 0.13, -130)):
        mouse(d, at(u, v, t, 0.42), arms=((-0.07, -0.07, 0.13), (0.07, -0.07, 0.13)))
    k('wood', lambda q: q.cyl(V(-0.06, 0, 0.05), 0.005, 0.1, seg=5).cyl(V(0.06, 0, 0.05), 0.005, 0.1, seg=5).box(V(-0.085, -0.008, 0.075), V(0.085, 0.004, 0.125), 0.002), at(0.42, -0.21, 90, 1.3))
    q = K.letters(Shape(), 'VOL', facing(V(0, -0.0085, 0.1), -Y), 0.034, 0.004, 0.001, curve=1)
    decal(deco(p, 'red', K.place(q, at(0.42, -0.21, 90, 1.3))))


side_plates()
bulkheads()
floors()
head()
tail()
wings()
in_the_wings()
legs()
caravan()
towing()
van_outside()
van_inside()
luggage()
beach()
camp()
safari()
speed_trap()
behind_them()
bridge()
lounge()
sickbay()
hangar()
hold()
engine_room()
bilge()
walls()
wing_pipes()

K.fewer_shades(K.FAMILIES)
B.join()
if os.environ.get('NOBAKE') is None:      # NOBAKE=1: a look at the shapes, in seconds
    print('faces nobody sees:', K.cull_hidden())
    K.bake_shading(ao_dist=0.38, ao_rays=10 if os.environ.get('UNSCREW_DRAFT') else 20, ao=0.62, edge=0.13, grime=0.08, base=0.95, decal_ao=0.25)
    print('meshes saved:', K.mix_colours(ROOT, 'corvette'))
B.save(ROOT, 'corvette')
